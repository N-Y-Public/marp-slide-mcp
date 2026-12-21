"""Issue #58: 24H365Dデーモンにおけるローカル完結Stacked Branch連鎖管理とスタック台帳の単体・結合・総合テストモジュールです。"""

# JSON操作モジュールをインポートします
import json
# 正規表現モジュールをインポートします
import re
# サブプロセス実行モジュールをインポートします
import subprocess
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ作成モジュールをインポートします
import tempfile
# 日時およびタイムゾーンモジュールをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 単体テストフレームワークをインポートします
import unittest

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parents[1]
# スクリプトディレクトリを解決します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# スクリプトディレクトリが検索パス未登録の場合のみ先頭へ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # モジュール検索パスへスクリプトディレクトリを追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象のデーモンモジュールをインポートします
import autonomous_daemon  # noqa: E402

# 日本標準時（JST）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))
# 承認用サンプルチェックリスト（6観点）を定義します
SAMPLE_A_CHECKLIST = [
    {"perspective_id": 1, "perspective_name": "元Issue網羅性", "evidence": "PBI準拠を確認済み", "judgment": "PASS"},
    {"perspective_id": 2, "perspective_name": "既存コード整合性", "evidence": "scripts/autonomous_daemon.py と整合確認", "judgment": "PASS"},
    {"perspective_id": 3, "perspective_name": "境界値・異常系", "evidence": "ERR-VAL-006 / ERR-ENV-005 を確認", "judgment": "PASS"},
    {"perspective_id": 4, "perspective_name": "セキュリティ・規約", "evidence": "Q-09 パス/PII混入0件を確認", "judgment": "PASS"},
    {"perspective_id": 5, "perspective_name": "曖昧さ排除", "evidence": "未承認仮定0件を確認", "judgment": "PASS"},
    {"perspective_id": 6, "perspective_name": "ACテスト可能性", "evidence": "全ACがGWT形式でテスト可能であることを確認", "judgment": "PASS"},
]
# Stage B最終レビュー承認用サンプルチェックリスト（7観点）を定義します
SAMPLE_B_CHECKLIST = SAMPLE_A_CHECKLIST + [
    {"perspective_id": 7, "perspective_name": "SHOULD/NITS仕分け・完了要件", "evidence": "全テスト・RTM断絶0件を確認", "judgment": "PASS"},
]


# テスト用の一時Gitリポジトリ（-b main 初期コミット済み）を構築する補助関数です
# テスト用DoD実測結果配列を返す補助関数です
def _sample_dod_stack() -> list[dict]:
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import sample_dod_command_results
    return sample_dod_command_results(total_tests=5, passed=True)


def _init_temp_git_repo(tmp_root: Path, branch_strategy: str = "local_stacked", sync_origin_main: bool = True) -> None:
    # 必須ディレクトリを作成します
    for rel_dir in (
        "scripts",
        "docs/templates",
        "docs/backlog/todo",
        "docs/backlog/in_progress",
        "docs/backlog/done",
        "docs/reports/daily",
        "docs/reports/weekly",
        "docs/reports/pr_drafts",
        "docs/reports/handoff",
    ):
        # ディレクトリを再帰作成します
        (tmp_root / rel_dir).mkdir(parents=True, exist_ok=True)
    # 実リポジトリの .gitignore を複製します
    (tmp_root / ".gitignore").write_text((REPO_ROOT / ".gitignore").read_text(encoding="utf-8"), encoding="utf-8")
    # 必須テンプレートファイルを複製します
    for tpl_name in (
        "tpl_87_handoff_a_plan_to_b1.md",
        "tpl_88_handoff_b1_to_b2.md",
        "tpl_89_handoff_b2_to_b3.md",
        "tpl_90_handoff_b3_to_b4.md",
        "tpl_91_handoff_b4_to_b5.md",
        "tpl_92_handoff_b5_to_b6.md",
        "tpl_93_handoff_b6_review_report.md",
        "tpl_96_daily_report.md",
        "tpl_97_weekly_report.md",
    ):
        # 元テンプレートパスを構築します
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        # 存在する場合のみ書き込みます
        if src_tpl.is_file():
            # UTF-8で複製します
            (tmp_root / "docs" / "templates" / tpl_name).write_text(src_tpl.read_text(encoding="utf-8"), encoding="utf-8")
    # 実リポジトリの autonomous_config.json を読み込みます
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # 指定されたスタック戦略と同期設定を上書きします
    cfg.setdefault("daemon", {})["branch_strategy"] = branch_strategy
    # origin/main 同期設定を更新します
    cfg["daemon"]["sync_origin_main"] = sync_origin_main
    # 設定JSONを一時リポジトリへ保存します
    (tmp_root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    # 追跡用 .gitkeep ファイルを配置します
    (tmp_root / "docs" / "reports" / "pr_drafts" / ".gitkeep").write_text("", encoding="utf-8")
    # 一時Gitリポジトリを main ブランチで初期化します
    subprocess.run(["git", "init", "-b", "main"], cwd=str(tmp_root), check=True, capture_output=True)
    # 公開用Gitユーザー名を設定します
    subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(tmp_root), check=True, capture_output=True)
    # 公開用Gitメールアドレスを設定します
    subprocess.run(
        ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
        cwd=str(tmp_root),
        check=True,
        capture_output=True,
    )
    # 全初期ファイルをステージングします
    subprocess.run(["git", "add", "."], cwd=str(tmp_root), check=True, capture_output=True)
    # 初期コミットを作成します
    subprocess.run(["git", "commit", "-m", "init"], cwd=str(tmp_root), check=True, capture_output=True)


# 規約準拠の有効なPBIテキストを構築してファイルへ書き込む補助関数です
def _write_pbi_markdown(target_path: Path, pbi_id: str, issue_num: int, status: str = "todo", ac_done: bool = False) -> None:
    # 親ディレクトリを作成します
    target_path.parent.mkdir(parents=True, exist_ok=True)
    # ACチェック記号を決定します
    mark = "x" if ac_done else " "
    # PBI本文を構築して書き込みます
    target_path.write_text(
        f"""---
pbi_id: "{pbi_id}"
title: "Stacked branch task {issue_num}"
type: "feature"
status: "{status}"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-038"]
---

# [{pbi_id}] Stacked branch task {issue_num}

> 関連 GitHub Issue: [#{issue_num} - Stacked branch task {issue_num}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
手元の作業枝分かれを安全に管理する必要がある。

### 作業内容
作業単位ごとに枝分かれを積み上げて台帳へ記録する。

### 未対応時の影響・実害
複数の変更が競合するおそれがある。

### 実施による効果
手元で整然と積み上げられる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** Issue #{issue_num} を手元スタックで処理したい
- **なぜなら (So that):** 衝突を防ぐため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- Issue #{issue_num} の処理

### 2.2 やらないこと (Out of Scope)
- リモートプッシュ

## 3. 受け入れ基準 (Acceptance Criteria)
- [{mark}] **AC-1:** Given スタック環境, When 実行, Then 正常終了する

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `MOD-AUT-001`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`
- **追加・更新したテストID:** `TEST-UT-038`
""",
        encoding="utf-8",
    )


# 独立AIレビュー（A-Review / B-Review）の合格JSONモックを生成する補助関数です
def _pass_review_stdout(phase: str) -> str:
    # 対象フェーズに応じたチェックリストを選択します
    checklist = SAMPLE_B_CHECKLIST if phase == "stage_b_review" else SAMPLE_A_CHECKLIST
    # 構造化JSON文字列を返却します
    return json.dumps(
        {
            "decision": "PASS",
            "checklist": checklist,
            "must_items": [],
            "human_check_items": [],
            "should_items": [],
            "nits_items": [],
        },
        ensure_ascii=False,
    )


# @test TEST-UT-038
# ブランチ戦略・並行制約検証、状態正規化、およびローカルスタック分岐・同期フォールバックの単体テストクラスです
class TestLocalStackedBranchUnitConfigAndPrepare(unittest.TestCase):
    # 設定JSON/フォールバック定義、制約拒否（ERR-VAL-006）、および状態正規化を検証します
    def test_branch_strategy_config_validation_and_state_normalization(self) -> None:
        # 実リポジトリの設定JSONを読み込みます
        real_cfg = autonomous_daemon.load_autonomous_config(REPO_ROOT)
        # 既定の branch_strategy が local_stacked であることを確認します
        self.assertEqual(real_cfg["daemon"].get("branch_strategy"), "local_stacked")
        # 既定の sync_origin_main が True であることを確認します
        self.assertTrue(real_cfg["daemon"].get("sync_origin_main"))

        # 設定ファイル不在時のフォールバック辞書にも同値が設定されることを確認します
        with tempfile.TemporaryDirectory() as empty_dir:
            # フォールバック設定を取得します
            fb_cfg = autonomous_daemon.load_autonomous_config(Path(empty_dir))
            # branch_strategy 既定値を確認します
            self.assertEqual(fb_cfg["daemon"].get("branch_strategy"), "local_stacked")
            # sync_origin_main 既定値を確認します
            self.assertTrue(fb_cfg["daemon"].get("sync_origin_main"))

        # 正常入力（local_stacked + 1 / current_branch + 3 / None / 空文字）が通過することを確認します
        self.assertEqual(autonomous_daemon.validate_branch_strategy_and_concurrency("local_stacked", 1), "local_stacked")
        self.assertEqual(autonomous_daemon.validate_branch_strategy_and_concurrency("current_branch", 3), "current_branch")
        self.assertEqual(autonomous_daemon.validate_branch_strategy_and_concurrency(None, 1), "local_stacked")
        self.assertEqual(autonomous_daemon.validate_branch_strategy_and_concurrency("", 1), "local_stacked")

        # local_stacked かつ max_concurrent_issues > 1 は ERR-VAL-006 で拒否されることを確認します
        with self.assertRaises(ValueError) as ctx_conc:
            # 並行数2で検証を呼び出します
            autonomous_daemon.validate_branch_strategy_and_concurrency("local_stacked", 2)
        # エラーコードが ERR-VAL-006 であることを確認します
        self.assertIn("ERR-VAL-006", str(ctx_conc.exception))

        # 未知の branch_strategy および非文字列指定は ERR-VAL-006 で拒否されることを確認します
        for bad_val in ("remote_stacked", 123):
            # 異常系送出を検証します
            with self.assertRaises(ValueError) as ctx_bad:
                # 不正値で検証を呼び出します
                autonomous_daemon.validate_branch_strategy_and_concurrency(bad_val, 1)  # type: ignore[arg-type]
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(ctx_bad.exception))

        # normalize_daemon_state が新設スタック台帳フィールドを初期正規化することを確認します
        norm_empty = autonomous_daemon.normalize_daemon_state({})
        # local_stack が空リストであることを確認します
        self.assertEqual(norm_empty["local_stack"], [])
        # stack_head_branch が空文字であることを確認します
        self.assertEqual(norm_empty["stack_head_branch"], "")
        # escalated_stack_branches が空リストであることを確認します
        self.assertEqual(norm_empty["escalated_stack_branches"], [])

    # 非Git環境スキップ、未コミット汚染拒否、sync_origin_main安全フォールバック、push物理遮断を検証します
    def test_prepare_branch_boundaries_fallback_and_push_guard(self) -> None:
        # 1. 非Git一時ディレクトリでは安全スキップ（active=False）されることを確認します
        with tempfile.TemporaryDirectory() as non_git_dir:
            # 非アクティブ状態が返ることを検証します
            skip_ctx = autonomous_daemon.prepare_local_stacked_branch(
                repo_root=Path(non_git_dir),
                state=autonomous_daemon.normalize_daemon_state({}),
                issue_info={"issue_number": 58, "branch_type": "feat", "compliant_branch_name": "feat/antigravity-2.0/issue-58/demo"},
                branch_strategy="local_stacked",
                verbose=False,
            )
            # active=False であることを確認します
            self.assertFalse(skip_ctx["active"])

        # 2. _run_local_git_cmd が git push 呼び出しを物理遮断することを確認します
        with tempfile.TemporaryDirectory() as tmp_push:
            # push コマンドで ERR-ENV-005 が送出されることを検証します
            with self.assertRaises(ValueError) as ctx_push:
                # push 引数を渡して呼び出します
                autonomous_daemon._run_local_git_cmd(Path(tmp_push), ["push", "origin", "main"])
            # ERR-ENV-005 を確認します
            self.assertIn("ERR-ENV-005", str(ctx_push.exception))

        # 3. Git環境で未コミット変更汚染時、到達不能originフォールバック時、および同名重複ブランチ回避を検証します
        with tempfile.TemporaryDirectory() as tmp_git_str:
            # パスオブジェクト化します
            tmp_git = Path(tmp_git_str)
            # 初期Gitリポジトリを構築します
            _init_temp_git_repo(tmp_git)
            # 退避戦略 current_branch 指定時は active=False スキップとなることを確認します
            cur_ctx = autonomous_daemon.prepare_local_stacked_branch(
                repo_root=tmp_git,
                state=autonomous_daemon.normalize_daemon_state({}),
                issue_info={"issue_number": 10, "branch_type": "feat", "compliant_branch_name": "feat/antigravity-2.0/issue-10/test"},
                branch_strategy="current_branch",
                verbose=False,
            )
            # 非アクティブを確認します
            self.assertFalse(cur_ctx["active"])

            # 作業ツリーへ未コミットファイルを残した状態では ERR-ENV-005 で拒否されることを確認します
            dirty_file = tmp_git / "dirty_probe.txt"
            # 追跡対象外の未追跡ファイルを書き込みます
            dirty_file.write_text("uncommitted", encoding="utf-8")
            # 分岐呼び出しが ERR-ENV-005 で拒否されることを確認します
            with self.assertRaises(ValueError) as ctx_dirty:
                # 分岐を実行します
                autonomous_daemon.prepare_local_stacked_branch(
                    repo_root=tmp_git,
                    state=autonomous_daemon.normalize_daemon_state({}),
                    issue_info={"issue_number": 11, "branch_type": "feat", "compliant_branch_name": "feat/antigravity-2.0/issue-11/test"},
                    verbose=False,
                )
            # ERR-ENV-005 を確認します
            self.assertIn("ERR-ENV-005", str(ctx_dirty.exception))
            # テスト用未追跡ファイルを削除してクリーン化します
            dirty_file.unlink()

            # 到達不能なローカル無効originを登録して sync_origin_main=True フォールバックを検証します
            subprocess.run(["git", "remote", "add", "origin", "./nonexistent_origin.git"], cwd=str(tmp_git), check=True, capture_output=True)
            # 既存同名ブランチを事前に作成して衝突回避（-r2 付与）も同時に検証します
            subprocess.run(["git", "branch", "feat/antigravity-2.0/issue-12/sample"], cwd=str(tmp_git), check=True, capture_output=True)
            # 分岐関数を実行します
            ok_ctx = autonomous_daemon.prepare_local_stacked_branch(
                repo_root=tmp_git,
                state=autonomous_daemon.normalize_daemon_state({}),
                issue_info={"issue_number": 12, "branch_type": "feat", "compliant_branch_name": "feat/antigravity-2.0/issue-12/sample"},
                branch_strategy="local_stacked",
                sync_origin_main=True,
                verbose=False,
            )
            # アクティブかつ main から -r2 サフィックス付きで分岐されたことを確認します
            self.assertTrue(ok_ctx["active"])
            self.assertEqual(ok_ctx["base_branch"], "main")
            self.assertEqual(ok_ctx["head_branch"], "feat/antigravity-2.0/issue-12/sample-r2")
            self.assertIn("フォールバック", ok_ctx["sync_warning"])
            self.assertEqual(len(ok_ctx["base_sha"]), 40)


# @test TEST-UT-039
# PBI完了コミット確定、12フィールド台帳昇格＆4値status判定、および残置隔離ロールバックの単体テストクラスです
class TestLocalStackedBranchUnitCommitPromoteIsolate(unittest.TestCase):
    # commit_finalized_pbi_changes・promote_stacked_branch_to_ledger・isolate_and_rollback_stacked_branchを検証します
    def test_commit_promote_status_transitions_and_isolate_rollback(self) -> None:
        # 一時Gitリポジトリを構築します
        with tempfile.TemporaryDirectory() as tmp_str:
            # パスオブジェクト化します
            tmp_root = Path(tmp_str)
            # main ブランチ付きGitリポジトリを初期化します
            _init_temp_git_repo(tmp_root)
            # 状態辞書を初期化します
            state = autonomous_daemon.normalize_daemon_state({})
            # Issue #21 用の作業ブランチを作成します
            ctx_21 = autonomous_daemon.prepare_local_stacked_branch(
                repo_root=tmp_root,
                state=state,
                issue_info={"issue_number": 21, "branch_type": "feat", "compliant_branch_name": "feat/antigravity-2.0/issue-21/first"},
                sync_origin_main=False,
                verbose=False,
            )
            # PBIをin_progressに書いてfinalize_pbi_to_doneでdone/へ移動します
            in_prog_21 = tmp_root / "docs" / "backlog" / "in_progress" / "PBI-021_first.md"
            # PBIファイルを書き込みます
            _write_pbi_markdown(in_prog_21, "PBI-021", 21, status="testing", ac_done=True)
            # done/へ移動します
            autonomous_daemon.finalize_pbi_to_done(tmp_root, "PBI-021", 21)
            # 移動差分をローカルコミット確定して最新SHAを取得します
            sha_21 = autonomous_daemon.commit_finalized_pbi_changes(tmp_root, "PBI-021", 21, ctx_21)
            # 40桁SHAが得られ作業ツリーが完全にクリーンであることを確認します
            self.assertEqual(len(sha_21), 40)
            # git status が空であることを確認します
            st_clean = subprocess.run(["git", "status", "--porcelain"], cwd=str(tmp_root), capture_output=True, text=True, check=True)
            # 差分0件を確認します
            self.assertEqual(st_clean.stdout.strip(), "")

            # 先頭（stack_index=0, human_checks 0件）を台帳昇格すると ready_to_publish となることを確認します
            ent_0 = autonomous_daemon.promote_stacked_branch_to_ledger(
                state=state,
                branch_ctx=ctx_21,
                issue_number=21,
                pbi_id="PBI-021",
                pr_draft_path="docs/reports/pr_drafts/PR_issue_21_PBI-021.md",
                stage_b_review_summary={"decision": "PASS", "must_count": 0},
                human_checks=[],
                head_sha=sha_21,
            )
            # 12フィールドすべてが揃っていることを確認します
            expected_keys = {
                "stack_index",
                "issue_number",
                "pbi_id",
                "head_branch",
                "base_branch",
                "base_sha",
                "head_sha",
                "status",
                "stage_b_review_summary",
                "human_checks",
                "pr_draft_path",
                "created_at_jst",
            }
            # キー集合の一致を確認します
            self.assertEqual(set(ent_0.keys()), expected_keys)
            # ステータスとstack_indexを確認します
            self.assertEqual(ent_0["stack_index"], 0)
            self.assertEqual(ent_0["status"], "ready_to_publish")
            self.assertEqual(state["stack_head_branch"], ctx_21["head_branch"])

            # 2件目（waiting_parent）、human_checks あり（needs_review）、競合あり（conflict）の4値分岐を検証します
            ctx_22 = {"head_branch": "feat/antigravity-2.0/issue-22/second", "base_branch": ctx_21["head_branch"], "base_sha": sha_21}
            ent_1 = autonomous_daemon.promote_stacked_branch_to_ledger(
                state=state,
                branch_ctx=ctx_22,
                issue_number=22,
                pbi_id="PBI-022",
                pr_draft_path="docs/reports/pr_drafts/PR_issue_22_PBI-022.md",
                human_checks=[],
                head_sha="b" * 40,
            )
            # 2件目は waiting_parent となることを確認します
            self.assertEqual(ent_1["status"], "waiting_parent")

            # human_checks ありは needs_review となることを確認します
            ent_2 = autonomous_daemon.promote_stacked_branch_to_ledger(
                state=state,
                branch_ctx={"head_branch": "feat/antigravity-2.0/issue-23/third", "base_branch": ctx_22["head_branch"], "base_sha": "b" * 40},
                issue_number=23,
                pbi_id="PBI-023",
                pr_draft_path="docs/reports/pr_drafts/PR_issue_23_PBI-023.md",
                human_checks=[{"id": "HC-23-01", "topic": "確認"}],
                head_sha="c" * 40,
            )
            # needs_review を確認します
            self.assertEqual(ent_2["status"], "needs_review")

            # has_conflict=True は conflict となることを確認します
            ent_3 = autonomous_daemon.promote_stacked_branch_to_ledger(
                state=state,
                branch_ctx={"head_branch": "feat/antigravity-2.0/issue-24/fourth", "base_branch": "main", "base_sha": "a" * 40},
                issue_number=24,
                pbi_id="PBI-024",
                pr_draft_path="docs/reports/pr_drafts/PR_issue_24_PBI-024.md",
                has_conflict=True,
                head_sha="d" * 40,
            )
            # conflict を確認します
            self.assertEqual(ent_3["status"], "conflict")

            # 必須項目欠落時は ERR-VAL-006 が送出されることを確認します
            with self.assertRaises(ValueError) as ctx_err:
                # 空の branch_ctx で昇格を試みます
                autonomous_daemon.promote_stacked_branch_to_ledger(state, {}, 25, "PBI-025", "pr.md")
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(ctx_err.exception))

            # 失敗・保留時の残置隔離ロールバックを検証します
            state_iso = autonomous_daemon.normalize_daemon_state({"local_stack": [ent_0], "stack_head_branch": ctx_21["head_branch"]})
            # 正常先端（ctx_21）から失敗対象ブランチを作成します
            ctx_fail = autonomous_daemon.prepare_local_stacked_branch(
                repo_root=tmp_root,
                state=state_iso,
                issue_info={"issue_number": 99, "branch_type": "fix", "compliant_branch_name": "fix/antigravity-2.0/issue-99/broken"},
                sync_origin_main=False,
                verbose=False,
            )
            # 未コミット変更と未追跡ファイルを作業ツリーへ残します
            (tmp_root / "broken_untracked.txt").write_text("broken", encoding="utf-8")
            # 隔離ロールバックを実行します
            iso_res = autonomous_daemon.isolate_and_rollback_stacked_branch(
                repo_root=tmp_root,
                state=state_iso,
                branch_ctx=ctx_fail,
                issue_number=99,
                reason="DOD_FAILED_SKIPPED",
                verbose=False,
            )
            # 隔離成功・作業ツリークリーン化・正常先端復帰を確認します
            self.assertTrue(iso_res["isolated"])
            self.assertTrue(iso_res["cleaned_worktree"])
            self.assertEqual(iso_res["restored_branch"], ctx_21["head_branch"])
            # 現在のブランチが ctx_21["head_branch"] に戻っていることを確認します
            cur_br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(tmp_root), capture_output=True, text=True, check=True).stdout.strip()
            # 復帰先ブランチ名を確認します
            self.assertEqual(cur_br, ctx_21["head_branch"])
            # 失敗ブランチが調査用としてローカルに残置されていることを確認します
            br_chk = subprocess.run(["git", "show-ref", "--verify", "--quiet", f"refs/heads/{ctx_fail['head_branch']}"], cwd=str(tmp_root))
            # ローカル残置を確認します
            self.assertEqual(br_chk.returncode, 0)
            # 未追跡ファイルが作業ツリーから除去されクリーンであることを確認します
            self.assertFalse((tmp_root / "broken_untracked.txt").exists())
            # local_stack は増えず、escalated_stack_branches へ記録されたことを確認します
            self.assertEqual(len(state_iso["local_stack"]), 1)
            self.assertEqual(len(state_iso["escalated_stack_branches"]), 1)
            self.assertEqual(state_iso["escalated_stack_branches"][0]["issue_number"], 99)


# @test TEST-IT-032
# execute_master_daemon_cycle における連鎖積上げ、全失敗/保留経路ロールバック、およびpush/PR遮断の結合テストクラスです
class TestLocalStackedBranchIntegrationCycle(unittest.TestCase):
    # 連続完了・途中失敗隔離（Stage A/DoD/B-Review/Step 8-9異常）・非Git互換・push/PR0回を検証します
    def test_cycle_stacked_chain_and_all_failure_rollback_paths(self) -> None:
        # 1. 一時Gitリポジトリで1件目正常完了→2件目異常系各パターン→3件目正常連鎖を検証します
        with tempfile.TemporaryDirectory() as tmp_str:
            # パスオブジェクト化します
            tmp_root = Path(tmp_str)
            # mainブランチ付き一時リポジトリを初期化します
            _init_temp_git_repo(tmp_root, branch_strategy="local_stacked", sync_origin_main=False)
            # 状態辞書を初期化します
            state = autonomous_daemon.normalize_daemon_state({})
            # 分割工程で7区分コミットを模擬実行するワーカーランナーを定義します
            def _git_worker_runner(stage_name: str, issue_info: dict, repo_root: Path, agent_role: str, pbi_path: Path | None) -> dict:
                # Issue番号とPBI IDを取得します
                inum = int(issue_info["issue_number"])
                # PBI IDを算出します
                pid = f"PBI-{inum:03d}"
                # Stage A: PBIをtodoへ作成してコミットします
                if stage_name == "stage_a":
                    # PBIパスを構築します
                    p_todo = repo_root / "docs" / "backlog" / "todo" / f"{pid}_task.md"
                    # todoディレクトリ不在時は作成します
                    p_todo.parent.mkdir(parents=True, exist_ok=True)
                    # PBIを書き込みます
                    _write_pbi_markdown(p_todo, pid, inum, status="todo", ac_done=False)
                    # Issue #201 では未コミット変更を残したまま Stage A 失敗させるシナリオとします
                    if inum == 201:
                        # 失敗コードを返却します
                        return {"returncode": 1, "stdout": "", "stderr": "simulated stage_a failure"}
                    # ステージングして [A-Plan] コミットを作成します
                    subprocess.run(["git", "add", "."], cwd=str(repo_root), check=True, capture_output=True)
                    # コミット実行します
                    subprocess.run(["git", "commit", "-m", f"[A-Plan]docs: {pid}"], cwd=str(repo_root), check=True, capture_output=True)
                    # 正常終了とPBIパスを返却します
                    return {"returncode": 0, "stdout": "ok", "stderr": "", "pbi_path": str(p_todo)}
                # B1-Req: in_progressへ移動してコミットします
                if stage_name == "stage_b1_req":
                    # todoからin_progressへ移動します
                    p_todo = repo_root / "docs" / "backlog" / "todo" / f"{pid}_task.md"
                    # 移動先パスを構築します
                    p_in = repo_root / "docs" / "backlog" / "in_progress" / f"{pid}_task.md"
                    # in_progressディレクトリ不在時は作成します
                    p_in.parent.mkdir(parents=True, exist_ok=True)
                    # ファイルを書き換えて移動します
                    p_in.write_text(p_todo.read_text(encoding="utf-8").replace('status: "todo"', 'status: "designing"'), encoding="utf-8")
                    # 元ファイルを削除します
                    p_todo.unlink()
                    # コミットを作成します
                    subprocess.run(["git", "add", "."], cwd=str(repo_root), check=True, capture_output=True)
                    # [B1-Req] コミットします
                    subprocess.run(["git", "commit", "-m", f"[B1-Req]docs: {pid}"], cwd=str(repo_root), check=True, capture_output=True)
                    # 正常終了を返却します
                    return {"returncode": 0, "stdout": "ok", "stderr": "", "pbi_path": str(p_in)}
                # B4-Impl: 成果物ファイルを追記してコミットします
                if stage_name == "stage_b4_impl":
                    # 変更成果物を作成します
                    (repo_root / f"feature_{inum}.txt").write_text(f"impl {inum}\n", encoding="utf-8")
                    # コミットを作成します
                    subprocess.run(["git", "add", "."], cwd=str(repo_root), check=True, capture_output=True)
                    # [B4-Impl] コミットします
                    subprocess.run(["git", "commit", "-m", f"[B4-Impl]feat: impl {inum}"], cwd=str(repo_root), check=True, capture_output=True)
                    # 正常終了を返却します
                    return {"returncode": 0, "stdout": "ok", "stderr": "", "build_metrics": {"build_exit_code": 0, "build_error_count": 0}}
                # B5-Test: ACを[x]に更新してコミットします
                if stage_name == "stage_b5_test":
                    # in_progressのPBIパスを取得します
                    p_in = repo_root / "docs" / "backlog" / "in_progress" / f"{pid}_task.md"
                    # ACを完了マークに更新します
                    p_in.write_text(
                        p_in.read_text(encoding="utf-8").replace('status: "designing"', 'status: "testing"').replace("- [ ] **AC-1:**", "- [x] **AC-1:**"),
                        encoding="utf-8",
                    )
                    # コミットを作成します
                    subprocess.run(["git", "add", "."], cwd=str(repo_root), check=True, capture_output=True)
                    # [B5-Test] コミットします
                    subprocess.run(["git", "commit", "-m", f"[B5-Test]test: test {inum}"], cwd=str(repo_root), check=True, capture_output=True)
                    # 正常終了を返却します
                    return {"returncode": 0, "stdout": "ok", "stderr": "", "build_metrics": {"build_exit_code": 0, "build_error_count": 0}}
                # その他の工程（B2/B3/B6）は空コミットで7区分記録を進めます
                return {"returncode": 0, "stdout": "ok", "stderr": ""}

            # 独立AIレビューモックを定義します（Issue #202 では Stage B 最終レビューで ESCALATE を返します）
            def _review_runner(stage_name: str, issue_info: dict, repo_root: Path, agent_role: str, pbi_path: Path | None) -> dict:
                # Issue番号を取得します
                inum = int(issue_info["issue_number"])
                # Issue #202 の Stage B 最終レビューでは HUMAN-CHECK エスカレーションを発生させます
                if inum == 202 and stage_name == "stage_b_review":
                    # ESCALATE JSONを返却します
                    return {
                        "returncode": 0,
                        "stdout": json.dumps(
                            {
                                "decision": "ESCALATE",
                                "checklist": SAMPLE_B_CHECKLIST,
                                "must_items": [],
                                "human_check_items": [
                                    {
                                        "id": f"HC-{inum}-01",
                                        "topic": "運用判断事項",
                                        "options": ["案A", "案B"],
                                        "recommendation": "案A",
                                        "impact_if_undecided": "保留",
                                    }
                                ],
                                "should_items": [],
                                "nits_items": [],
                            },
                            ensure_ascii=False,
                        ),
                        "stderr": "",
                    }
                # それ以外は具体根拠付き PASS JSON を返却します
                return {"returncode": 0, "stdout": _pass_review_stdout(stage_name), "stderr": ""}

            # サイクル1: Issue #200 正常完了（main -> stack_index 0, ready_to_publish）を実行します
            c1 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 200, "title": "feat: stack base item", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=state,
                now_jst=datetime(2026, 12, 16, 10, 0, tzinfo=JST),
                worker_runner=_git_worker_runner,
                ai_review_runner=_review_runner,
                dod_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                b5_test_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                verbose=False,
                cycle_number=1,
            )
            # 完了状態とスタック先頭登録を確認します（返却状態辞書を後続サイクルへ引き継ぎます）
            state = c1["state"]
            # サイクル完了ステータスを確認します
            self.assertEqual(c1["status"], "ISSUE_COMPLETED")
            self.assertEqual(len(state["local_stack"]), 1)
            self.assertEqual(state["local_stack"][0]["stack_index"], 0)
            self.assertEqual(state["local_stack"][0]["base_branch"], "main")
            self.assertEqual(state["local_stack"][0]["status"], "ready_to_publish")
            # done/移動がコミット済みで定時レポート以外の作業ツリーがクリーンであることを確認します
            self.assertEqual(subprocess.run(["git", "status", "--porcelain", "--", ".", ":(exclude)docs/reports/daily", ":(exclude)docs/reports/weekly"], cwd=str(tmp_root), capture_output=True, text=True, check=True).stdout.strip(), "")
            # Issue #200 の先端ブランチ名を控えます
            head_200 = state["stack_head_branch"]

            # サイクル2: Issue #201（Stage A 失敗＋未コミット残留）を実行して隔離ロールバックを検証します
            c2 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 201, "title": "fix: stage a fail", "state": "open", "labels": ["bug"], "blocked_by": []}],
                state=state,
                now_jst=datetime(2026, 12, 16, 10, 5, tzinfo=JST),
                worker_runner=_git_worker_runner,
                ai_review_runner=_review_runner,
                dod_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                b5_test_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                verbose=False,
                cycle_number=2,
            )
            # 隔離終了し、作業ツリーが head_200 にクリーン復帰して stack が増えていないことを確認します
            state = c2["state"]
            # 隔離ステータスを確認します
            self.assertEqual(c2["status"], "STAGE_A_FAILED_SKIPPED")
            self.assertEqual(state["stack_head_branch"], head_200)
            self.assertEqual(len(state["local_stack"]), 1)
            self.assertEqual(subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(tmp_root), capture_output=True, text=True, check=True).stdout.strip(), head_200)
            # 定時レポート以外の未コミット変更がクリーン化され、かつ発行済み日報自体は消失していないことを確認します
            self.assertEqual(subprocess.run(["git", "status", "--porcelain", "--", ".", ":(exclude)docs/reports/daily", ":(exclude)docs/reports/weekly"], cwd=str(tmp_root), capture_output=True, text=True, check=True).stdout.strip(), "")
            # 日報ファイルが残存していることを確認します
            self.assertTrue((tmp_root / "docs" / "reports" / "daily" / "2026-12-16_morning.md").is_file())

            # サイクル3: Issue #202（Stage B 最終レビュー ESCALATE）を実行して非昇格隔離を検証します
            c3 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 202, "title": "feat: review escalate", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=state,
                now_jst=datetime(2026, 12, 16, 10, 10, tzinfo=JST),
                worker_runner=_git_worker_runner,
                ai_review_runner=_review_runner,
                dod_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                b5_test_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                verbose=False,
                cycle_number=3,
            )
            # ESCALATE隔離し、正常先端 head_200 へ復帰して stack が増えないことを確認します
            state = c3["state"]
            # 保留ステータスを確認します
            self.assertEqual(c3["status"], "STAGE_B_REVIEW_ESCALATED")
            self.assertEqual(state["stack_head_branch"], head_200)
            self.assertEqual(len(state["local_stack"]), 1)
            self.assertEqual(subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(tmp_root), capture_output=True, text=True, check=True).stdout.strip(), head_200)

            # サイクル4: Issue #203（Step 8 IDENTITY_GATE_ABORTED）での隔離ロールバックを検証します
            c4 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 203, "title": "feat: identity abort", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=state,
                now_jst=datetime(2026, 12, 16, 10, 15, tzinfo=JST),
                actual_github_login="WrongAccount",
                worker_runner=_git_worker_runner,
                ai_review_runner=_review_runner,
                dod_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                b5_test_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                verbose=False,
                cycle_number=4,
            )
            # アカウント検証遮断後も head_200 へ復帰して非昇格であることを確認します
            state = c4["state"]
            # 遮断ステータスを確認します
            self.assertEqual(c4["status"], "IDENTITY_GATE_ABORTED")
            self.assertEqual(state["stack_head_branch"], head_200)
            self.assertEqual(len(state["local_stack"]), 1)

            # サイクル5: Issue #204（正常完了）が壊れた #201〜#203 ではなく head_200 から連鎖分岐することを検証します
            c5 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 204, "title": "feat: second stacked item", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=state,
                now_jst=datetime(2026, 12, 16, 10, 20, tzinfo=JST),
                worker_runner=_git_worker_runner,
                ai_review_runner=_review_runner,
                dod_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                b5_test_checker=lambda _r, _i: (True, "ok", _sample_dod_stack()),
                verbose=False,
                cycle_number=5,
            )
            # 2件目として head_200 を親にスタック連鎖（waiting_parent）することを確認します
            state = c5["state"]
            # 完了ステータスを確認します
            self.assertEqual(c5["status"], "ISSUE_COMPLETED")
            self.assertEqual(len(state["local_stack"]), 2)
            self.assertEqual(state["local_stack"][1]["stack_index"], 1)
            self.assertEqual(state["local_stack"][1]["base_branch"], head_200)
            self.assertEqual(state["local_stack"][1]["base_sha"], state["local_stack"][0]["head_sha"])
            self.assertEqual(state["local_stack"][1]["status"], "waiting_parent")
            # 隔離履歴に #201, #202, #203 の3件が記録されていることを確認します
            self.assertEqual([x["issue_number"] for x in state["escalated_stack_branches"]], [201, 202, 203])


# @test TEST-ST-045
# run_master_orchestrator_daemon による3サイクル連続スタック積上げ・CLI制約拒否・push/PR0回・Q-09衛生の総合テストクラスです
class TestLocalStackedBranchSystemE2E(unittest.TestCase):
    # シミュレーションE2E連続実行、CLI入力制約拒否（rc=2）、git push非発生、およびQ-09衛生を検証します
    def test_e2e_multi_cycle_stacked_daemon_and_q09_hygiene(self) -> None:
        # 一時Gitリポジトリ（無効originあり・sync_origin_main=True）を構築します
        with tempfile.TemporaryDirectory() as tmp_str:
            # パスオブジェクト化します
            tmp_root = Path(tmp_str)
            # mainブランチ付き一時Gitリポジトリを初期化します
            _init_temp_git_repo(tmp_root, branch_strategy="local_stacked", sync_origin_main=True)
            # 無効originリモートを登録してオフライン安全フォールバックを試験します
            subprocess.run(["git", "remote", "add", "origin", "./offline_origin.git"], cwd=str(tmp_root), check=True, capture_output=True)
            # 状態ファイルパスを定義します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"

            # 2件目のIssue #302のみ DoD失敗させる判定関数を定義します
            def _dod_fn(_root: Path, issue_dict: dict) -> tuple[bool, str]:
                # Issue #302 は DoD 失敗を返却します
                if int(issue_dict["issue_number"]) == 302:
                    # DoD 失敗を返します
                    return (False, "simulated dod failure on #302")
                # その他は合格を返します
                return (True, "ok", _sample_dod_stack())

            # 3件のIssueリストを定義します
            issues_list = [
                {"number": 301, "title": "feat: first stack e2e", "state": "open", "labels": ["feature"], "blocked_by": []},
                {"number": 302, "title": "fix: failing middle item", "state": "open", "labels": ["bug"], "blocked_by": []},
                {"number": 303, "title": "feat: third stack e2e", "state": "open", "labels": ["feature"], "blocked_by": []},
            ]
            # 実行されたGit引数をすべて記録するスパイラッパーを定義します
            recorded_git_cmds: list[list[str]] = []

            # スパイラッパー関数を定義します
            def _spy_git_runner(root_p: Path, args_list: list[str]) -> subprocess.CompletedProcess:
                # 実行コマンドを記録します
                recorded_git_cmds.append(list(args_list))
                # 実ローカルGitプロセスを実行して返却します
                return subprocess.run(["git", *args_list], cwd=str(root_p), capture_output=True, text=False, check=False)

            # HC-77-04案A準拠でテスト側から明示モック実測値を供給します
            from _handoff_test_support import explicit_simulated_split_metrics
            # 3サイクル連続実行（allow_builtin_fallback=True）を行います
            with explicit_simulated_split_metrics(autonomous_daemon, total_tests=3, passed=True):
                # デーモンを実行します
                summary = autonomous_daemon.run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=issues_list,
                    state_json_path=state_path,
                    max_iterations=3,
                    now_jst_provider=lambda idx: datetime(2026, 12, 16, 11, idx, tzinfo=JST),
                    fetch_github_issues=False,
                    allow_builtin_fallback=True,
                    dod_checker=_dod_fn,
                    verbose=False,
                    git_runner=_spy_git_runner,
                )
            # #301と#303が完了し、#302が隔離されたことを確認します
            self.assertEqual(summary["completed_issues"], [301, 303])
            self.assertEqual(summary["escalated_issues"], [302])
            # local_stack に2件積まれ、#303が#301のhead_branchを親として連鎖していることを確認します
            stack = summary["local_stack"]
            # スタック件数を確認します
            self.assertEqual(len(stack), 2)
            # 1件目の状態を確認します
            self.assertEqual(stack[0]["issue_number"], 301)
            self.assertEqual(stack[0]["base_branch"], "main")
            self.assertEqual(stack[0]["status"], "ready_to_publish")
            # 2件目の連鎖関係を確認します
            self.assertEqual(stack[1]["issue_number"], 303)
            self.assertEqual(stack[1]["base_branch"], stack[0]["head_branch"])
            self.assertEqual(stack[1]["base_sha"], stack[0]["head_sha"])
            self.assertEqual(stack[1]["status"], "waiting_parent")
            # 記録された全Gitコマンド中に push が1回も存在しないことを確認します
            self.assertFalse(any(cmd and cmd[0] == "push" for cmd in recorded_git_cmds))

            # daemon_state.json にも local_stack と stack_head_branch が永続化されていることを確認します
            persisted = json.loads(state_path.read_text(encoding="utf-8"))
            # 永続化内容を確認します
            self.assertEqual(len(persisted["local_stack"]), 2)
            self.assertEqual(persisted["stack_head_branch"], stack[1]["head_branch"])

            # CLIから local_stacked + max_concurrent_issues=2 を渡すと終了コード 2 で拒否されることを確認します
            rc_invalid = autonomous_daemon.main(
                [
                    "--repo-root",
                    str(tmp_root),
                    "--no-github-fetch",
                    "--once",
                    "--max-concurrent-issues",
                    "2",
                    "--quiet",
                ]
            )
            # 検証違反終了コード 2 を確認します
            self.assertEqual(rc_invalid, 2)

        # Q-09衛生検査：変更・新規作成対象ファイルにホスト絶対パスおよびハングル文字が0件であることを確認します
        host_abs_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[A-Za-z0-9_.-]{2,}\\)")
        # ハングル文字検出パターンを定義します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # PBI-060 の現在配置先（done または in_progress / todo）を動的に解決します
        pbi_candidates = [
            f"docs/backlog/{sub}/PBI-060_local_stacked_branch_management.md"
            for sub in ("done", "in_progress", "todo")
            if (REPO_ROOT / "docs" / "backlog" / sub / "PBI-060_local_stacked_branch_management.md").is_file()
        ]
        # PBI-060 ファイルが実在することを確認します
        self.assertTrue(pbi_candidates, "PBI-060 ファイルが見つかりません。")
        # 検査対象ファイル群を走査します
        for rel_path in (
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "tests/test_local_stacked_branch.py",
            pbi_candidates[0],
        ):
            # ファイル全文を読み込みます
            body = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を確認します
            self.assertIsNone(host_abs_re.search(body), f"ホスト絶対パスが検出されました: {rel_path}")
            # ハングル非混入を確認します
            self.assertIsNone(hangul_re.search(body), f"ハングル文字が検出されました: {rel_path}")


# 直接実行時のテストランナー起動エントリポイントです
if __name__ == "__main__":
    # ユニットテストを実行します
    unittest.main()
