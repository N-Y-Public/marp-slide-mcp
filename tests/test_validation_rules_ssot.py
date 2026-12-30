#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""検証ルールSSOT共通モジュール (PRG-DOC-002 / PBI-074 / Issue #78) の単体・結合・総合テスト。"""

# 標準ライブラリのインポート
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

# リポジトリルートおよび scripts/ を検索パスへ追加します
REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
VALIDATOR_DIR = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# SSOTおよび各統合対象モジュールを読み込みます
import autonomous_daemon  # noqa: E402
import autonomous_dev_loop  # noqa: E402
import generate_reports  # noqa: E402
import sandbox_monitor  # noqa: E402
import validation_rules_ssot as ssot  # noqa: E402


# 指定パスのPythonモジュールを動的読み込みするテスト補助関数です
def _load_module(name: str, path: Path):
    # モジュール仕様を生成します
    spec = importlib.util.spec_from_file_location(name, path)
    # モジュール実体を生成します
    mod = importlib.util.module_from_spec(spec)
    # モジュールを実行してロードします
    spec.loader.exec_module(mod)
    # ロード済みモジュールを返却します
    return mod


# 構文検査器およびRTM検査器を読み込みます
DOC_SYNTAX_MOD = _load_module("verify_doc_syntax_ssot_test", VALIDATOR_DIR / "verify_doc_syntax.py")
RTM_MOD = _load_module("verify_rtm_ssot_test", VALIDATOR_DIR / "verify_rtm.py")


# テストファイル自身のQ-09自己抵触を避けて違反サンプル辞書を動的生成する補助関数です
def _build_q09_samples():
    # Unix Users領域サンプルを構築します
    unix_users = "/Us" + "ers/alice/work/secret.py"
    # Unix home領域サンプルを構築します
    unix_home = "/ho" + "me/dev/project/app.py"
    # Unix root領域サンプルを構築します
    unix_root = "/ro" + "ot/tmp/dump.txt"
    # Windows 別ドライブ バックスラッシュ形式サンプルを構築します
    win_bs = "D:" + "\\repo\\secret\\data.txt"
    # Windows 別ドライブ スラッシュ形式サンプルを構築します
    win_sl = "D:" + "/repo/secret/data.txt"
    # PEM秘密鍵ヘッダサンプルを構築します
    pem_key = "-----BE" + "GIN RSA PRI" + "VATE KEY-----"
    # ハングル文字（音節先頭 U+AC00 および終端 U+D7AF 近傍）サンプルを構築します
    hangul_sample = "\uac00\ud7a3\ud7af"
    # GitHub PATサンプルを構築します
    gh_pat = "gh" + "p_" + "A" * 24
    # 8種辞書として返却します
    return {
        "unix_users": (unix_users, "secret.py"),
        "unix_home": (unix_home, "app.py"),
        "unix_root": (unix_root, "dump.txt"),
        "win_bs": (win_bs, "data.txt"),
        "win_sl": (win_sl, "data.txt"),
        "pem_key": (pem_key, "KEY-----"),
        "hangul": (hangul_sample, "\uac00"),
        "gh_pat": (gh_pat, "A" * 10),
    }


# 有効なPBI Markdownテキストを組み立てるテスト補助関数です
def _make_pbi_md(
    pbi_id="PBI-099",
    status="todo",
    pbi_type="bugfix",
    priority="high",
    issue_nums="[78]",
    quote="> 関連 GitHub Issue: [#78 - テスト](https://github.com/N-Y-Public/marp-slide-mcp/issues/78)",
    ac_block="- [ ] **AC-1:** Given 前提条件, When 操作を実行する, Then 終了コード0となること。",
    extra_body="",
):
    # 標準PBI構造のMarkdown文字列を返却します
    return (
        "---\n"
        f'pbi_id: "{pbi_id}"\n'
        'title: "SSOTテスト"\n'
        f'type: "{pbi_type}"\n'
        f'status: "{status}"\n'
        f'priority: "{priority}"\n'
        f"related_issue_numbers: {issue_nums}\n"
        "related_req_ids: []\n"
        "related_mod_ids: []\n"
        "related_test_ids: []\n"
        "---\n\n"
        f"# [{pbi_id}] SSOTテスト\n\n"
        f"{quote}\n\n"
        "## 0. 解説\n\n"
        "### 背景\n- 検証のための背景説明である。\n\n"
        "### 作業内容\n- 検証のための作業説明である。\n\n"
        "### 未対応時の影響・実害\n- 検証のための影響説明である。\n\n"
        "### 実施による効果\n- 検証のための効果説明である。\n\n"
        "## 1. ユーザーストーリー / 背景 (Why & Who)\n- テスト目的。\n\n"
        "## 2. スコープと仕様概要 (What)\n"
        "### 2.1 やること (In Scope)\n- 対象。\n\n"
        "### 2.2 やらないこと (Out of Scope)\n- 対象外。\n\n"
        "## 3. 受け入れ基準 (Acceptance Criteria)\n"
        f"{ac_block}\n\n"
        "## 4. 影響範囲・技術的メモ (Impact & Notes)\n"
        f"- 影響確認。{extra_body}\n\n"
        "## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)\n- 記録。\n"
    )


# 一時規約ルールルートディレクトリを作成するテスト補助関数です
def _create_tmp_rules_root(base_dir: Path, forbidden_words):
    # 規約ディレクトリを作成します
    charter = base_dir / "00_project_charter"
    charter.mkdir(parents=True, exist_ok=True)
    # 禁止語表行を構築します
    rows = "\n".join(f"| `{w}` | テスト用 |" for w in forbidden_words)
    # 03_documentation_standard.md を作成します
    (charter / "03_documentation_standard.md").write_text(
        "# 3 記述標準\n\n## 3.6 禁止語リスト\n| 禁止語 | 理由 |\n| :--- | :--- |\n" + rows + "\n",
        encoding="utf-8",
    )
    # 04_id_numbering_rules.md を作成します
    (charter / "04_id_numbering_rules.md").write_text(
        "# 4 台帳\n\n## 4.1 分類コード台帳\n| コード | 意味 | 使用できるID種別 |\n| :--- | :--- | :--- |\n"
        "| `DOC` | 文書 | `MOD` |\n| `AUT` | 自律 | `FN` |\n| `AB` | 二字 | `PRG` |\n| `ABCD` | 四字 | `INT` |\n",
        encoding="utf-8",
    )
    # ルールルートを返却します
    return base_dir


class TestValidationRulesSsot(unittest.TestCase):
    """検証ルールSSOT共通モジュールの単体・結合・総合テスト群です。"""

    # @test TEST-UT-064
    def test_id_regex_ssot_and_strict_rule_loader(self):
        # 8種の正当なIDを含むテキストを作成します
        valid_ids = [
            "REQ-BIZ-001",
            "REQ-CON-001",
            "REQ-FNC-1000",
            "PRG-AB-001",
            "INT-ABCD-1000",
            "FN-AUT-1000",
            "TEST-UT-1000",
            "PBI-1000",
        ]
        # 旧形式IDも含めたテキストを構築します
        sample_text = " ".join(valid_ids + ["REQ-F-001", "MOD-001"])
        # SSOTおよびRTMモジュールが同一オブジェクトを参照していることを確認します
        self.assertIs(RTM_MOD.PAT_REQ, ssot.PAT_REQ)
        self.assertIs(RTM_MOD.PAT_MOD, ssot.PAT_MOD)
        self.assertIs(RTM_MOD.PAT_PRG, ssot.PAT_PRG)
        self.assertIs(RTM_MOD.PAT_INT, ssot.PAT_INT)
        self.assertIs(RTM_MOD.PAT_FN, ssot.PAT_FN)
        self.assertIs(RTM_MOD.PAT_TEST, ssot.PAT_TEST)
        self.assertIs(RTM_MOD.PAT_PBI, ssot.PAT_PBI)
        self.assertIs(DOC_SYNTAX_MOD.ID_PATTERN, ssot.ID_PATTERN)
        # 8種正当IDすべてが漏れなく抽出されることを確認します
        self.assertEqual(set(ssot.PAT_REQ.findall(sample_text)), {"REQ-BIZ-001", "REQ-CON-001", "REQ-FNC-1000"})
        self.assertEqual(set(ssot.PAT_PRG.findall(sample_text)), {"PRG-AB-001"})
        self.assertEqual(set(ssot.PAT_INT.findall(sample_text)), {"INT-ABCD-1000"})
        self.assertEqual(set(ssot.PAT_FN.findall(sample_text)), {"FN-AUT-1000"})
        self.assertEqual(set(ssot.PAT_TEST.findall(sample_text)), {"TEST-UT-1000"})
        self.assertEqual(set(ssot.PAT_PBI.findall(sample_text)), {"PBI-1000"})
        # 旧形式 REQ-F-001 / MOD-001 は受理されないことを確認します
        self.assertNotIn("REQ-F-001", ssot.PAT_REQ.findall(sample_text))
        self.assertNotIn("MOD-001", ssot.PAT_MOD.findall(sample_text))
        # verify_doc_syntax.judge_id でも MOD-001 は不適合エラーとなることを確認します
        mod_old_match = ssot.ID_PATTERN.search("MOD-001")
        self.assertIsNotNone(mod_old_match)
        self.assertIsNotNone(DOC_SYNTAX_MOD.judge_id(mod_old_match, {"DOC", "AUT", "AB", "ABCD"}))
        # ハードコードFORBIDDEN_WORDS・旧valid_mods・過去PBI免除分岐が残存しないことを確認します
        self.assertFalse(hasattr(autonomous_dev_loop, "FORBIDDEN_WORDS"))
        rtm_src = (VALIDATOR_DIR / "verify_rtm.py").read_text(encoding="utf-8")
        self.assertNotIn("MOD-THEME-001", rtm_src)
        self.assertNotIn("pbi_num_val >= 50", rtm_src)
        # 規約文書不在・空表時は [RULE-MISSING] ValueError で Fail-Closed します
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with self.assertRaisesRegex(ValueError, r"\[RULE-MISSING\]"):
                ssot.load_forbidden_words(rules_root=tmp_path)
            empty_doc = tmp_path / "00_project_charter" / "03_documentation_standard.md"
            empty_doc.parent.mkdir(parents=True, exist_ok=True)
            empty_doc.write_text("# 3\n## 3.6 禁止語リスト\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"\[RULE-MISSING\]"):
                ssot.load_forbidden_words(rules_root=tmp_path)

    # @test TEST-UT-065
    def test_q09_detection_mask_separation_and_cli(self):
        # 自己SSOTモジュール自体にQ-09違反が0件であることを確認します
        ssot_src = (SCRIPTS_DIR / "validation_rules_ssot.py").read_text(encoding="utf-8")
        self.assertEqual(ssot.scan_q09_violations(ssot_src, check_tokens=True), [])
        # 通常URLに対して誤検知が0件であることを確認します
        normal_url = "https://github.com/N-Y-Public/marp-slide-mcp/issues/78"
        self.assertEqual(ssot.scan_q09_violations(normal_url, check_tokens=True), [])
        # 8種違反すべてが検出され、マスク処理で後半パス断片が残らないことを確認します
        samples = _build_q09_samples()
        for label, (val, tail_fragment) in samples.items():
            findings = ssot.scan_q09_violations(val, check_tokens=True)
            self.assertGreaterEqual(len(findings), 1, msg=f"Failed to detect {label}")
            # sandbox_monitor.mask_sensitive_text で全体消費マスク確認
            if label in ("unix_users", "unix_home", "unix_root", "win_bs", "win_sl", "gh_pat"):
                masked = sandbox_monitor.mask_sensitive_text(f"path={val} done")
                self.assertNotIn(tail_fragment, masked, msg=f"Mask leaked tail for {label}: {masked}")
            # generate_reports._sanitize_report_cell で秘密鍵・ハングル含む完全除去確認
            sanitized = generate_reports._sanitize_report_cell(val, for_table=True)
            self.assertNotIn(tail_fragment, sanitized, msg=f"Report sanitize leaked {label}: {sanitized}")
        # 日本語ディレクトリを含むWindowsパスも全体消費マスクされることを確認します
        jp_path = "D:" + "\\開発プロジェクト\\秘密資料\\report.md"
        self.assertNotIn("report.md", sandbox_monitor.mask_sensitive_text(jp_path))
        self.assertNotIn("秘密資料", sandbox_monitor.mask_sensitive_text(jp_path))
        # CLI --check-added-lines が違反時1・秘密値非露出、適合時0を返すことを確認します
        bad_val, bad_tail = samples["win_bs"]
        diff_bad = f"+++ b/test.txt\n+{bad_val}\n".encode("utf-8")
        stderr_buf = io.StringIO()
        with patch.object(sys, "stdin", type("S", (), {"buffer": io.BytesIO(diff_bad)})()), redirect_stderr(stderr_buf):
            rc = ssot.main(["--check-added-lines"])
        self.assertEqual(rc, 1)
        self.assertNotIn(bad_tail, stderr_buf.getvalue())
        diff_ok = f"+++ b/test.txt\n+relative/path.md {normal_url}\n".encode("utf-8")
        with patch.object(sys, "stdin", type("S", (), {"buffer": io.BytesIO(diff_ok)})()):
            self.assertEqual(ssot.main(["--check-added-lines"]), 0)

    # @test TEST-UT-066
    def test_pbi_frontmatter_ac_completion_and_4digit_pbi_refs(self):
        # 本文のみ偽 status: "done" を持つ未完了PBIは拒否されることを確認します
        fake_done = _make_pbi_md(
            pbi_id="PBI-1000",
            status="implementing",
            ac_block="- [x] **AC-1:** Given a, When b, Then c",
            extra_body='\nstatus: "done"\n',
        )
        ok_fake, detail_fake = ssot.evaluate_pbi_ac_completion(fake_done, expected_statuses={"done"})
        self.assertFalse(ok_fake)
        self.assertEqual(detail_fake["status"], "implementing")
        # 大文字 [X] かつ AC-2 先頭（AC-1 不在）の完了PBIは正常採用されることを確認します
        valid_done = _make_pbi_md(
            pbi_id="PBI-1000",
            status="done",
            ac_block="- [X] **AC-2:** Given a, When b, Then c",
        )
        ok_valid, detail_valid = ssot.evaluate_pbi_ac_completion(valid_done, expected_statuses={"done"})
        self.assertTrue(ok_valid)
        self.assertEqual(detail_valid["checked_count"], 1)
        # 複数行AC（PBI-053形式）が受理されることを確認します
        multiline_ac = "- [x] **AC-1:**\n  Given 前提条件, When 操作を実行, Then 結果を確認できる。"
        ml_res = ssot.validate_pbi_content(_make_pbi_md(pbi_id="PBI-1000", status="done", ac_block=multiline_ac), dir_name="done")
        self.assertEqual(ml_res["violations"], [])
        # 逆順AC（Then -> When -> Given）と配置/status不整合と不正enumが拒否されることを確認します
        bad_pbi = _make_pbi_md(
            pbi_id="PBI-999",
            status="done",
            pbi_type="invalid_type",
            priority="urgent",
            ac_block="- [ ] **AC-1:** Then 先, When 中, Given 後",
        )
        bad_res = ssot.validate_pbi_content(bad_pbi, dir_name="todo")
        joined = "\n".join(bad_res["violations"])
        self.assertIn("[PBI-AC-GWT]", joined)
        self.assertIn("[PBI-STATUS-ERR]", joined)
        self.assertIn("[PBI-META-ERR]", joined)
        # 4箇所すべてが PBI-1000 を抽出できることを確認します
        self.assertIn("PBI-1000", ssot.PAT_PBI.findall("feat: update PBI-1000 ref"))
        with tempfile.TemporaryDirectory() as tmp:
            pbi_file = Path(tmp) / "PBI-1000_test.md"
            pbi_file.write_text(valid_done, encoding="utf-8")
            # autonomous_dev_loop.evaluate_stage_a_to_b_gate 経由で PBI-1000 抽出確認
            gate_res = autonomous_dev_loop.evaluate_stage_a_to_b_gate(pbi_file, "ROLE-PM", "ROLE-ARCH")
            self.assertEqual(gate_res["pbi_id"], "PBI-1000")
            # generate_reports._collect_pbi_summary 経由で PBI-1000 抽出確認
            done_dir = Path(tmp) / "docs" / "backlog" / "done"
            done_dir.mkdir(parents=True, exist_ok=True)
            (done_dir / "PBI-1000_test.md").write_text(valid_done, encoding="utf-8")
            summary = generate_reports.collect_backlog_summary(Path(tmp))
            self.assertEqual(summary["done"][0]["pbi_id"], "PBI-1000")
        # autonomous_gui_server / raw_telemetry_collector が PAT_PBI を利用していることを確認します
        gui_src = (SCRIPTS_DIR / "autonomous_gui_server.py").read_text(encoding="utf-8")
        raw_src = (SCRIPTS_DIR / "raw_telemetry_collector.py").read_text(encoding="utf-8")
        self.assertIn("PAT_PBI.findall", gui_src)
        self.assertIn("PAT_PBI.findall", raw_src)

    # @test TEST-IT-050
    def test_pre_commit_hook_ssot_delegation_and_fail_closed(self):
        # 一時Gitリポジトリで .githooks/pre-commit を結合検証します
        samples = _build_q09_samples()
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=repo, check=True)
            subprocess.run(
                ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
                cwd=repo,
                check=True,
            )
            hook_dst = repo / ".githooks" / "pre-commit"
            hook_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / ".githooks" / "pre-commit", hook_dst)
            os.chmod(hook_dst, 0o755)
            ssot_dst = repo / "scripts" / "validation_rules_ssot.py"
            ssot_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SCRIPTS_DIR / "validation_rules_ssot.py", ssot_dst)
            # 違反8種がすべて終了コード1で遮断されることを確認します
            target_file = repo / "sample.txt"
            for label, (val, _) in samples.items():
                target_file.write_text(val + "\n", encoding="utf-8")
                subprocess.run(["git", "add", "sample.txt"], cwd=repo, check=True)
                res = subprocess.run(["bash", str(hook_dst)], cwd=repo, capture_output=True, text=True)
                self.assertEqual(res.returncode, 1, msg=f"pre-commit failed to block {label}")
            # Python (python3/python) 両不在の PATH では終了コード1で Fail-Closed します
            target_file.write_text("docs/relative.md\n", encoding="utf-8")
            subprocess.run(["git", "add", "sample.txt"], cwd=repo, check=True)
            empty_bin = repo / "empty_bin"
            empty_bin.mkdir()
            # git と bash のみシンボリックリンクし python3/python を排除します
            for cmd in ("git", "bash"):
                found = shutil.which(cmd)
                if found:
                    (empty_bin / cmd).symlink_to(found)
            env_no_py = dict(os.environ)
            env_no_py["PATH"] = str(empty_bin)
            res_nopy = subprocess.run(["bash", str(hook_dst)], cwd=repo, env=env_no_py, capture_output=True, text=True)
            self.assertEqual(res_nopy.returncode, 1)
            # python3 不在かつ python のみ存在する環境ではフォールバックで検査実行されます
            py_only_bin = repo / "py_only_bin"
            py_only_bin.mkdir()
            for cmd in ("git", "bash"):
                found = shutil.which(cmd)
                if found:
                    (py_only_bin / cmd).symlink_to(found)
            (py_only_bin / "python").symlink_to(sys.executable)
            env_py_only = dict(os.environ)
            env_py_only["PATH"] = str(py_only_bin)
            res_ok = subprocess.run(["bash", str(hook_dst)], cwd=repo, env=env_py_only, capture_output=True, text=True)
            self.assertEqual(res_ok.returncode, 0)

    # @test TEST-IT-051
    def test_gate_backlog_custom_rtm_and_stage_b_resume_consistency(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            # 一時ルールディレクトリへ独自禁止語を追加します
            rules_root = _create_tmp_rules_root(tmp_path / "rules", ["禁句テスト語"])
            pbi_path = tmp_path / "todo" / "PBI-200_sample.md"
            pbi_path.parent.mkdir(parents=True, exist_ok=True)
            pbi_path.write_text(
                _make_pbi_md(
                    pbi_id="PBI-200",
                    status="todo",
                    ac_block="- [ ] **AC-1:** Given 禁句テスト語がある, When 実行, Then 合格",
                ),
                encoding="utf-8",
            )
            # evaluate_stage_a_to_b_gate と validate_pbi_content が同一基準で拒否することを確認します
            gate_res = autonomous_dev_loop.evaluate_stage_a_to_b_gate(
                pbi_path, "ROLE-PM", "ROLE-ARCH", rules_root=rules_root
            )
            self.assertEqual(gate_res["decision"], "REJECT")
            self.assertTrue(any("禁句テスト語" in v for v in gate_res["violations"]))
            direct_res = ssot.validate_pbi_content(
                pbi_path.read_text(encoding="utf-8"), dir_name="todo", rules_root=rules_root
            )
            self.assertTrue(any("禁句テスト語" in v for v in direct_res["violations"]))
            # 規約文書欠落時は [RULE-MISSING] で Fail-Closed します
            missing_gate = autonomous_dev_loop.evaluate_stage_a_to_b_gate(
                pbi_path, "ROLE-PM", "ROLE-ARCH", rules_root=tmp_path / "empty_rules"
            )
            self.assertEqual(missing_gate["decision"], "REJECT")
            self.assertTrue(any("[RULE-MISSING]" in v for v in missing_gate["violations"]))
            # verify_custom_files の前方・後方追跡検証と正当ID対応を確認します
            req_f = tmp_path / "req.md"
            mod_f = tmp_path / "mod.md"
            tst_f = tmp_path / "tst.md"
            rtm_f = tmp_path / "rtm.md"
            req_f.write_text("REQ-BIZ-001 REQ-CON-001 REQ-F-001", encoding="utf-8")
            mod_f.write_text("MOD-AB-001 MOD-001", encoding="utf-8")
            tst_f.write_text("TEST-UT-1000", encoding="utf-8")
            rtm_f.write_text(
                "| REQ-BIZ-001 | MOD-AB-001 | TEST-UT-1000 |\n"
                "| REQ-CON-001 | MOD-ZZ-999 | TEST-UT-9999 |\n"
                "| REQ-NFR-999 | MOD-AB-001 | TEST-UT-1000 |\n",
                encoding="utf-8",
            )
            c_errs, c_stats = RTM_MOD.verify_custom_files(req_f, mod_f, tst_f, rtm_f)
            self.assertEqual(c_stats["req_count"], 2)  # REQ-F-001 は除外
            self.assertEqual(c_stats["mod_count"], 1)  # MOD-001 は除外
            joined_c = "\n".join(c_errs)
            self.assertIn("REQ-NFR-999", joined_c)
            self.assertIn("MOD-ZZ-999", joined_c)
            self.assertIn("TEST-UT-9999", joined_c)
            # 旧後方互換の done/ 事前受理・done/ 冪等レジュームは廃止され、双方とも拒否することを確認します
            done_dir = tmp_path / "docs" / "backlog" / "done"
            done_dir.mkdir(parents=True, exist_ok=True)
            valid_done = done_dir / "PBI-078_ok.md"
            valid_done.write_text(
                _make_pbi_md(
                    pbi_id="PBI-078",
                    status="done",
                    ac_block="- [X] **AC-2:** Given a, When b, Then c",
                ),
                encoding="utf-8",
            )
            ok_comp, msg_done = autonomous_daemon.verify_stage_b_completion(tmp_path, "PBI-078", 78)
            self.assertFalse(ok_comp)
            self.assertIn("ERR-VAL-005", msg_done)
            res_no_done_resume = autonomous_daemon.execute_stateless_worker_stage(
                stage_name="stage_b",
                agent_role="ROLE-DEV",
                worker_cmd_template="python3 -c \"import sys; sys.exit(9)\"",
                issue_info={"issue_number": 78, "pbi_id": "PBI-078"},
                pbi_path=valid_done,
                repo_root=tmp_path,
                pbi_id="PBI-078",
                allow_builtin_fallback=False,
            )
            self.assertFalse(res_no_done_resume.get("resumed"))
            # in_progress/ かつ status: "testing" かつ全AC達成のみ受理されることを確認します
            valid_done.unlink()
            ip_dir = tmp_path / "docs" / "backlog" / "in_progress"
            ip_dir.mkdir(parents=True, exist_ok=True)
            valid_ip = ip_dir / "PBI-078_ok.md"
            valid_ip.write_text(
                _make_pbi_md(
                    pbi_id="PBI-078",
                    status="testing",
                    ac_block="- [X] **AC-2:** Given a, When b, Then c",
                ),
                encoding="utf-8",
            )
            ok_ip, _msg_ip = autonomous_daemon.verify_stage_b_completion(tmp_path, "PBI-078", 78)
            self.assertTrue(ok_ip)
            # 本文のみ偽 status: "testing" の場合は拒否することを確認します
            valid_ip.write_text(
                _make_pbi_md(
                    pbi_id="PBI-078",
                    status="implementing",
                    ac_block="- [x] **AC-1:** Given a, When b, Then c",
                    extra_body='\nstatus: "testing"\n',
                ),
                encoding="utf-8",
            )
            ok_fake, _msg_fake = autonomous_daemon.verify_stage_b_completion(tmp_path, "PBI-078", 78)
            self.assertFalse(ok_fake)
            res_no_resume = autonomous_daemon.execute_stateless_worker_stage(
                stage_name="stage_b",
                agent_role="ROLE-DEV",
                worker_cmd_template="python3 -c \"import sys; sys.exit(9)\"",
                issue_info={"issue_number": 78, "pbi_id": "PBI-078"},
                pbi_path=valid_ip,
                repo_root=tmp_path,
                pbi_id="PBI-078",
                allow_builtin_fallback=False,
            )
            self.assertFalse(res_no_resume.get("resumed", False))

    # @test TEST-ST-063
    # @test TEST-ST-064
    def test_all_q09_enforcement_points_end_to_end(self):
        samples = _build_q09_samples()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            # 1. validate_handoff_report_file() が違反8種すべてを拒否することを確認します
            for label, (val, _) in samples.items():
                hf = tmp_path / f"hf_{label}.md"
                hf.write_text(
                    "---\n"
                    'template_id: "TPL-GOV-087"\n'
                    'doc_type: "handoff_report"\n'
                    'pbi_id: "PBI-074"\n'
                    'target_issue: "#78"\n'
                    'from_stage: "A-Plan"\n'
                    'to_stage: "B1-Req"\n'
                    'status: "ready"\n'
                    'created_at_jst: "2026-12-22 01:00:00"\n'
                    "---\n\n"
                    "## 1. 前工程の完了証跡\n" + val + "\n"
                    "## 2. 次工程の入力ファイル一覧\nok\n"
                    "## 3. 実施依頼内容・完了条件\nok\n"
                    "## 4. 制約事項・引き継ぎ注意事項\nok\n",
                    encoding="utf-8",
                )
                hf_res = autonomous_daemon.validate_handoff_report_file(hf)
                self.assertEqual(hf_res["decision"], "FAIL", msg=f"handoff missed {label}")
            # 2. validate_document_file() が違反8種すべてを拒否することを確認します
            for label, (val, _) in samples.items():
                doc_p = tmp_path / f"doc_{label}.md"
                doc_p.write_text(
                    _make_pbi_md(extra_body=val),
                    encoding="utf-8",
                )
                doc_res = autonomous_dev_loop.validate_document_file(doc_p, doc_type="pbi")
                self.assertEqual(doc_res["decision"], "FAIL", msg=f"validate_document_file missed {label}")
            # 3. _scan_publish_safety() が違反8種すべてを ValueError で遮断することを確認します
            def _fake_git_runner(_root, args):
                if args == ["config", "user.email"]:
                    return {"returncode": 0, "stdout": "330902043+N-Y-Public@users.noreply.github.com", "stderr": ""}
                return {"returncode": 0, "stdout": "+ok\n", "stderr": ""}
            for label, (val, _) in samples.items():
                with self.assertRaises(ValueError, msg=f"_scan_publish_safety missed {label}"):
                    autonomous_daemon._scan_publish_safety(
                        tmp_path,
                        "fix/test/issue-78/x",
                        val,
                        "clean",
                        git_runner=_fake_git_runner,
                    )
            # 4. verify_doc_syntax.PATH_PATTERN がパス系5種すべてを検出することを確認します
            for label in ("unix_users", "unix_home", "unix_root", "win_bs", "win_sl"):
                val, _ = samples[label]
                self.assertIsNotNone(DOC_SYNTAX_MOD.PATH_PATTERN.search(val), msg=f"doc_syntax missed {label}")
            # 通常URLの誤検知が0件であることを確認します
            self.assertIsNone(DOC_SYNTAX_MOD.PATH_PATTERN.search("https://github.com/N-Y-Public/marp-slide-mcp"))


if __name__ == "__main__":
    unittest.main()
