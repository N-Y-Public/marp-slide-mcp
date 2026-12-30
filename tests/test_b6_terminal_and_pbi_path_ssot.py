#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PBI配置パス動的解決SSOT化および[B6-RTM]終端・再審査鮮度ゲート総合テスト。

@test TEST-UT-078
@test TEST-IT-059
@test TEST-ST-072
"""

# 終了コードやモジュールパス制御モジュールをインポートします
import json
# サブプロセス実行モジュールをインポートします
import subprocess
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ生成モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# オブジェクト指向パス操作モジュールをインポートします
from pathlib import Path

# リポジトリルートディレクトリパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリを検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# デーモン本体から対象検証関数群を読み込みます
import autonomous_daemon  # noqa: E402
# CLIオーケストレーターからエントリポイントを読み込みます
import autonomous_dev_loop  # noqa: E402
# SSOT共通モジュールから新設ヘルパー群を読み込みます
from validation_rules_ssot import (  # noqa: E402
    HANGUL_PATTERN,
    HOST_PATH_PATTERN,
    evaluate_stage_terminal_state,
    find_hardcoded_live_pbi_paths,
    resolve_pbi_path,
    verify_branch_terminal_state,
)

# verify_rtm.py の絶対パスを定義します
VERIFY_RTM_SCRIPT = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"
# commit-msgフックの絶対パスを定義します
COMMIT_MSG_HOOK = REPO_ROOT / ".githooks" / "commit-msg"


# 最小限の規約準拠PBI Markdown文字列を生成する補助関数です
def _make_pbi(pbi_id: str, issue_num: int, status: str = "done", ac_done: bool = True) -> str:
    # ACチェックマークを決定します
    mark = "x" if ac_done else " "
    # PBI全文文字列を構築して返却します
    return (
        f'---\n'
        f'pbi_id: "{pbi_id}"\n'
        f'title: "Test {pbi_id}"\n'
        f'type: "bugfix"\n'
        f'status: "{status}"\n'
        f'priority: "high"\n'
        f'related_issue_numbers: [{issue_num}]\n'
        f'related_req_ids: ["REQ-FNC-009"]\n'
        f'related_mod_ids: ["MOD-DOC-001"]\n'
        f'related_test_ids: []\n'
        f'---\n\n'
        f'# [{pbi_id}] Test {pbi_id}\n\n'
        f'> 関連 GitHub Issue: #{issue_num}\n\n'
        f'## 3. 受け入れ基準 (Acceptance Criteria)\n\n'
        f'- [{mark}] **AC-1:** Given a, When b, Then c\n'
    )


# テスト用Gitリポジトリをmainブランチ初期コミット付きで初期化する補助関数です
def _init_git_repo(repo_dir: Path) -> str:
    # 必須ディレクトリを作成します
    for sub in ("todo", "in_progress", "done"):
        # バックログサブディレクトリを作成します
        (repo_dir / "docs" / "backlog" / sub).mkdir(parents=True, exist_ok=True)
    # git init を main 既定ブランチで実行します
    subprocess.run(["git", "init", "-b", "main"], cwd=str(repo_dir), check=True, capture_output=True)
    # テスト用公開ボットAuthorを設定します
    subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(repo_dir), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"], cwd=str(repo_dir), check=True, capture_output=True)
    # 初期READMEを作成してコミットします
    (repo_dir / "README.md").write_text("# test repo\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "[Squash]chore: init (#1)"], cwd=str(repo_dir), check=True, capture_output=True)
    # main先端SHAを返却します
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()


# ステージング＆コミットを実行して最新40桁SHAを返す補助関数です
def _git_commit(repo_dir: Path, message: str, allow_empty: bool = False) -> str:
    # 全変更をステージングします
    subprocess.run(["git", "add", "-A"], cwd=str(repo_dir), check=True, capture_output=True)
    # コミットコマンド引数リストを構築します
    cmd = ["git", "commit", *(["--allow-empty"] if allow_empty else []), "-m", message]
    # コミットを実行します
    subprocess.run(cmd, cwd=str(repo_dir), check=True, capture_output=True)
    # 最新SHAを返却します
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()


# @test TEST-UT-078
# FN-DOC-035〜038 および旧後方互換廃止の単体テストクラスです
class TestB6TerminalAndPbiPathSsotUnit(unittest.TestCase):
    # AC-1 & AC-2: resolve_pbi_path() の厳密一致・前方一致非衝突・0件/重複/不正ID拒否を検証します
    def test_resolve_pbi_path_strict_and_fail_closed(self) -> None:
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを構築します
            root = Path(tmp_dir)
            # 3ディレクトリを作成します
            for sub in ("todo", "in_progress", "done"):
                # サブディレクトリを作成します
                (root / "docs" / "backlog" / sub).mkdir(parents=True, exist_ok=True)
            # PBI-060 と PBI-0600 を別ディレクトリへ配置します
            p60 = root / "docs" / "backlog" / "done" / "PBI-060_target.md"
            p600 = root / "docs" / "backlog" / "todo" / "PBI-0600_other.md"
            p60.write_text(_make_pbi("PBI-060", 60), encoding="utf-8")
            p600.write_text(_make_pbi("PBI-0600", 600, status="todo", ac_done=False), encoding="utf-8")
            # PBI-060 が PBI-0600 と誤一致せず解決されることを確認します
            self.assertEqual(resolve_pbi_path(root, "PBI-060"), p60)
            # 不在IDは FileNotFoundError([PBI-NOT-FOUND]) となることを確認します
            with self.assertRaises(FileNotFoundError) as nf_ctx:
                resolve_pbi_path(root, "PBI-999")
            self.assertIn("[PBI-NOT-FOUND]", str(nf_ctx.exception))
            # 不正形式IDは ValueError([ERR-VAL-006]) となることを確認します
            for bad_id in ("PBI-1", "../PBI-060", "PBI-12345", ""):
                with self.assertRaises(ValueError) as bad_ctx:
                    resolve_pbi_path(root, bad_id)
                self.assertIn("[ERR-VAL-006]", str(bad_ctx.exception))
            # 別ディレクトリに同一IDを追加して [PBI-DUP] を確認します
            dup_p60 = root / "docs" / "backlog" / "in_progress" / "PBI-060_dup.md"
            dup_p60.write_text(_make_pbi("PBI-060", 60, status="testing"), encoding="utf-8")
            with self.assertRaises(ValueError) as dup_ctx:
                resolve_pbi_path(root, "PBI-060")
            self.assertIn("[PBI-DUP]", str(dup_ctx.exception))

    # AC-2（SHOULD-7）: discover_generated_pbi_path() の3ディレクトリ横断重複判定を検証します
    def test_discover_generated_pbi_path_cross_dir_dup_and_issue_filter(self) -> None:
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを構築します
            root = Path(tmp_dir)
            for sub in ("todo", "in_progress", "done"):
                (root / "docs" / "backlog" / sub).mkdir(parents=True, exist_ok=True)
            # 別IssueのPBI-023共存は問題なく判別できることを確認します
            p23_a = root / "docs" / "backlog" / "done" / "PBI-023_a.md"
            p23_b = root / "docs" / "backlog" / "todo" / "PBI-023_b.md"
            p23_a.write_text(_make_pbi("PBI-023", 23), encoding="utf-8")
            p23_b.write_text(_make_pbi("PBI-023", 26, status="todo", ac_done=False), encoding="utf-8")
            self.assertEqual(autonomous_daemon.discover_generated_pbi_path(root, "PBI-023", issue_number=23, require_explicit_match=True), p23_a)
            self.assertEqual(autonomous_daemon.discover_generated_pbi_path(root, "PBI-023", issue_number=26, require_explicit_match=True), p23_b)
            # 同一Issue（#23）がtodoとdoneを跨いで重複する場合は [PBI-DUP] を送出することを確認します
            p23_dup = root / "docs" / "backlog" / "in_progress" / "PBI-023_dup.md"
            p23_dup.write_text(_make_pbi("PBI-023", 23, status="testing"), encoding="utf-8")
            with self.assertRaises(ValueError) as dup_ctx:
                autonomous_daemon.discover_generated_pbi_path(root, "PBI-023", issue_number=23, require_explicit_match=True)
            self.assertIn("[PBI-DUP]", str(dup_ctx.exception))

    # AC-3: find_hardcoded_live_pbi_paths() の検出と非誤検知境界を検証します
    def test_find_hardcoded_live_pbi_paths_ast_detection(self) -> None:
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを構築します
            root = Path(tmp_dir)
            tests_dir = root / "tests"
            tests_dir.mkdir(parents=True, exist_ok=True)
            # REPO_ROOT 固定参照を含むテストを作成します
            (tests_dir / "test_bad.py").write_text(
                'p = REPO_ROOT / "docs/backlog/in_progress/PBI-099_bad.md"\n',
                encoding="utf-8",
            )
            # tmp_root 参照および文字列フィクスチャのみの安全なテストを作成します
            (tests_dir / "test_ok.py").write_text(
                'p = tmp_root / "docs/backlog/in_progress/PBI-099_mock.md"\n'
                'ev = {"evidence": "docs/backlog/in_progress/PBI-052.md"}\n',
                encoding="utf-8",
            )
            # 検出結果を確認します
            errs = find_hardcoded_live_pbi_paths(root)
            self.assertEqual(len(errs), 1)
            self.assertIn("[TEST-HARDCODED-PBI-PATH]", errs[0])
            self.assertIn("test_bad.py", errs[0])

    # AC-4 & AC-5: done/ 事前受理および finalize_pbi_to_done() 無言 None 返却の完全廃止を検証します
    def test_done_legacy_bypass_removed(self) -> None:
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            (root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
            # in_progress/ 不在時の finalize_pbi_to_done は無言 None ではなく ValueError([ERR-VAL-005])
            with self.assertRaises(ValueError) as nf_ctx:
                autonomous_daemon.finalize_pbi_to_done(root, "PBI-091", 91)
            self.assertIn("ERR-VAL-005", str(nf_ctx.exception))
            # done/ に事前配置されている場合も verify / finalize 双方で拒否されます
            done_pbi = root / "docs" / "backlog" / "done" / "PBI-091_x.md"
            done_pbi.write_text(_make_pbi("PBI-091", 91, status="done", ac_done=True), encoding="utf-8")
            ok, msg = autonomous_daemon.verify_stage_b_completion(root, "PBI-091", 91)
            self.assertFalse(ok)
            self.assertIn("ERR-VAL-005", msg)
            with self.assertRaises(ValueError) as dup_ctx:
                autonomous_daemon.finalize_pbi_to_done(root, "PBI-091", 91)
            self.assertIn("ERR-VAL-005", str(dup_ctx.exception))

    # AC-6〜AC-9: evaluate_stage_terminal_state() の全境界・エラーコードを検証します
    def test_evaluate_stage_terminal_state_all_rules(self) -> None:
        sha1 = "1" * 40
        sha2 = "2" * 40
        sha3 = "3" * 40
        sha4 = "4" * 40
        sha5 = "5" * 40
        done_pbi = [{"path": "docs/backlog/done/PBI-089_x.md", "dir_name": "done", "content": _make_pbi("PBI-089", 89)}]
        # 1. 空コミット列
        r_empty = evaluate_stage_terminal_state([], require_terminal=True)
        self.assertEqual(r_empty["decision"], "FAIL")
        self.assertTrue(any("[STAGE-EMPTY]" in v for v in r_empty["violations"]))
        # 2. 途中工程（B6/done未出現）は通常モード通過
        mid_commits = [{"sha": sha1, "subject": "[B4-Impl]feat: impl", "changed_paths": ["a.py"], "review_sha": ""}]
        self.assertEqual(evaluate_stage_terminal_state(mid_commits, require_terminal=False)["decision"], "PASS")
        # 3. Issue #70 再現履歴（B6-RTM後にB5-Test）は通常・厳格双方で [STAGE-NOT-TERMINATED]
        rev_commits = [
            {"sha": sha1, "subject": "[B6-RTM]docs: done", "changed_paths": ["docs/backlog/done/PBI-089_x.md"], "review_sha": ""},
            {"sha": sha2, "subject": "[B5-Test]fix: path", "changed_paths": ["tests/t.py"], "review_sha": ""},
        ]
        r_rev = evaluate_stage_terminal_state(rev_commits, require_terminal=False)
        self.assertEqual(r_rev["decision"], "FAIL")
        self.assertTrue(any("[STAGE-NOT-TERMINATED]" in v for v in r_rev["violations"]))
        # 4. 回復B6-RTM直後（トレーラーなし）は通常モード通過・厳格モード拒否
        rec_commits = rev_commits + [{"sha": sha3, "subject": "[B6-RTM]docs: recover", "changed_paths": [], "review_sha": ""}]
        self.assertEqual(evaluate_stage_terminal_state(rec_commits, require_terminal=False)["decision"], "PASS")
        r_unrev = evaluate_stage_terminal_state(rec_commits, require_terminal=True, target_pbi_files=done_pbi, active_pbi_id="PBI-089")
        self.assertTrue(any("[STAGE-REVERSAL-UNREVIEWED]" in v for v in r_unrev["violations"]))
        # 5. 古いSHA・自己SHA・範囲外SHAはすべて拒否
        for bad_sha in (sha1, sha4, "9" * 40):
            bad_final = rec_commits + [{"sha": sha4, "subject": "[B6-RTM]docs: close", "changed_paths": [], "review_sha": bad_sha}]
            r_bad = evaluate_stage_terminal_state(bad_final, require_terminal=True, target_pbi_files=done_pbi, active_pbi_id="PBI-089")
            self.assertEqual(r_bad["decision"], "FAIL")
        # 6. 正しいトレーラー（sha3: 回復B6-RTM）＋done/PBI完了＋作業ツリークリーンは PASS
        ok_final = rec_commits + [{"sha": sha4, "subject": "[B6-RTM]docs: close", "changed_paths": [], "review_sha": sha3}]
        r_ok = evaluate_stage_terminal_state(ok_final, require_terminal=True, target_pbi_files=done_pbi, active_pbi_id="PBI-089", worktree_dirty_lines=[])
        self.assertEqual(r_ok["decision"], "PASS", r_ok["violations"])
        # 7. 作業ツリー汚れは [STAGE-WORKTREE-DIRTY]
        r_dirty = evaluate_stage_terminal_state(ok_final, require_terminal=True, target_pbi_files=done_pbi, active_pbi_id="PBI-089", worktree_dirty_lines=[" M foo.py"])
        self.assertTrue(any("[STAGE-WORKTREE-DIRTY]" in v for v in r_dirty["violations"]))
        # 8. Merge コミットはタグ判定から除外
        merge_commits = ok_final + [{"sha": sha5, "subject": "Merge branch 'main'", "changed_paths": [], "review_sha": ""}]
        self.assertEqual(evaluate_stage_terminal_state(merge_commits, require_terminal=False)["decision"], "PASS")
        # 9. target_ref 内 done/ PBI 未完了は [STAGE-DONE-PBI-INVALID]
        undone_pbi = [{"path": "docs/backlog/done/PBI-089_x.md", "dir_name": "done", "content": _make_pbi("PBI-089", 89, status="testing", ac_done=False)}]
        r_undone = evaluate_stage_terminal_state(ok_final, require_terminal=True, target_pbi_files=undone_pbi, active_pbi_id="PBI-089")
        self.assertTrue(any("[STAGE-DONE-PBI-INVALID]" in v for v in r_undone["violations"]))


# @test TEST-IT-059
# verify-terminal CLI・commit_finalized_pbi_changes空差分トレーラー・commit-msg警告・main上検証の結合テストクラスです
class TestB6TerminalIntegration(unittest.TestCase):
    # AC-6〜AC-8, AC-10, AC-12: 実Gitリポジトリ上でIssue #70再現→回復→合格および空差分トレーラー付与を検証します
    def test_git_rework_recovery_empty_commit_trailer_and_hook_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            repo = Path(tmp_dir)
            _init_git_repo(repo)
            branch = "fix/antigravity-2.0/issue-70/rework-demo"
            subprocess.run(["git", "checkout", "-b", branch], cwd=str(repo), check=True, capture_output=True)
            # B4-Impl と B6-RTM（done移動）を作成します
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            _git_commit(repo, "[B4-Impl]feat: impl")
            done_pbi = repo / "docs" / "backlog" / "done" / "PBI-070_demo.md"
            done_pbi.write_text(_make_pbi("PBI-070", 70), encoding="utf-8")
            _git_commit(repo, "[B6-RTM]docs: move done")
            # commit-msg が [B6-RTM] 直後の [B5-Test]fix を許可しつつ警告を出すことを確認します
            msg_file = repo / "tmp_msg.txt"
            msg_file.write_text("[B5-Test]fix: dynamic path\n", encoding="utf-8")
            hook_res = subprocess.run(["bash", str(COMMIT_MSG_HOOK), str(msg_file)], cwd=str(repo), capture_output=True, text=True)
            msg_file.unlink()
            self.assertEqual(hook_res.returncode, 0)
            self.assertIn("Commit-Msg Warning", hook_res.stderr)
            # 実際に [B5-Test]fix を追加コミットして Issue #70 再現状態を作ります
            (repo / "test_app.py").write_text("assert True\n", encoding="utf-8")
            _git_commit(repo, "[B5-Test]fix: dynamic path")
            # verify-terminal CLI が終了コード 1 ([STAGE-NOT-TERMINATED]) で拒否することを確認します
            rc_fail = autonomous_dev_loop.main(["verify-terminal", "--repo-root", str(repo), "--pbi-id", "PBI-070", "--require-clean"])
            self.assertEqual(rc_fail, 1)
            # 回復 [B6-RTM] コミットを作成して SHA を捕捉します
            rec_sha = _git_commit(repo, "[B6-RTM]docs: recover before re-review", allow_empty=True)
            # docs/backlog 差分 0 件でも commit_finalized_pbi_changes が --allow-empty でトレーラー付きコミットを作成することを確認します
            branch_ctx = {"active": True, "head_branch": branch, "base_branch": "main"}
            final_sha = autonomous_daemon.commit_finalized_pbi_changes(repo, "PBI-070", 70, branch_ctx, reviewed_head_sha=rec_sha)
            self.assertEqual(len(final_sha), 40)
            # main チェックアウト状態から target_ref=branch で検証しても偽 [PBI-NOT-FOUND] なく PASS することを確認します
            subprocess.run(["git", "checkout", "main"], cwd=str(repo), check=True, capture_output=True)
            res_main = verify_branch_terminal_state(repo, base_ref="main", target_ref=branch, require_terminal=True, pbi_id="PBI-070")
            self.assertEqual(res_main["decision"], "PASS", res_main["violations"])
            self.assertEqual(res_main["reviewed_sha"], rec_sha)


# @test TEST-ST-072
# 実リポジトリのAST固定参照ゼロ・ルールサイズ・AGENTS/GEMINI完全一致・Q-09衛生の総合テストクラスです
class TestB6TerminalSystemHygiene(unittest.TestCase):
    # AC-3 & AC-13: 実リポジトリでの固定PBI参照0件・ルール24,000B以下・同期・Q-09衛生を検証します
    def test_repo_hygiene_sync_and_no_hardcoded_pbi_paths(self) -> None:
        # 1. 実リポジトリの tests/*.py に固定 PBI パス参照が 0 件であること
        self.assertEqual(find_hardcoded_live_pbi_paths(REPO_ROOT), [])
        # 2. ipa-process-gate.md が 24,000 bytes 以下であること
        gate_bytes = (REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md").stat().st_size
        self.assertLessEqual(gate_bytes, 24000, f"ipa-process-gate.md too large: {gate_bytes}")
        # 3. AGENTS.md と GEMINI.md が完全一致すること
        self.assertEqual(
            (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8"),
            (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8"),
        )
        # 4. 本PBIで変更した主要Python・テストファイルにホスト絶対パス・ハングル文字が0件であること
        pbi_89_rel = resolve_pbi_path(REPO_ROOT, "PBI-089").relative_to(REPO_ROOT).as_posix()
        for rel in (
            "scripts/validation_rules_ssot.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/autonomous_daemon.py",
            ".agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            "tests/test_b6_terminal_and_pbi_path_ssot.py",
            pbi_89_rel,
        ):
            body = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(HOST_PATH_PATTERN.search(body), f"Host path detected in {rel}")
            self.assertIsNone(HANGUL_PATTERN.search(body), f"Hangul detected in {rel}")


# 直接実行エントリポイントです
if __name__ == "__main__":
    # ユニットテストを実行します
    unittest.main()
