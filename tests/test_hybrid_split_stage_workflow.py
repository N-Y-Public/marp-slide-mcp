"""Issue #67: 工程分割ハイブリッド開発ワークフローの単体・結合・総合テストモジュールです。"""

# JSON処理モジュールをインポートします
import json
# OS環境変数・標準ライブラリをインポートします
import os
# サブプロセス実行モジュールをインポートします
import subprocess
# システム実行パス取得モジュールをインポートします
import sys
# 一時ディレクトリ作成モジュールをインポートします
import tempfile
# 日時・タイムゾーンモジュールをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパスモジュールをインポートします
from pathlib import Path
# モック・パッチモジュールをインポートします
from unittest import mock
# ユニットテストモジュールをインポートします
import unittest
import unittest.mock

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parents[1]
# スクリプトディレクトリを解決します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# スクリプトディレクトリが検索パス未登録の場合のみ先頭へ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # モジュール検索パスへスクリプトディレクトリを追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テストディレクトリをインポートパスへ追加します
TESTS_DIR = REPO_ROOT / "tests"
# 未登録の場合のみ先頭へ追加します
if str(TESTS_DIR) not in sys.path:
    # 追加します
    sys.path.insert(0, str(TESTS_DIR))

# テスト対象のデーモンモジュールをインポートします
import autonomous_daemon  # noqa: E402
from _handoff_test_support import (  # noqa: E402
    build_complete_handoff_context,
    ensure_test_git_repo,
    explicit_simulated_split_metrics,
    sample_build_metrics,
    sample_dod_command_results,
)
# テスト対象のゲート検証モジュールをインポートします
import autonomous_dev_loop  # noqa: E402
# テスト対象のGUIサーバーモジュールをインポートします
import autonomous_gui_server  # noqa: E402
# テスト対象の境界監視モジュールをインポートします
import sandbox_monitor  # noqa: E402

# 日本標準時（JST）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))
# 承認用サンプルチェックリスト（6観点）を定義します
SAMPLE_A_CHECKLIST = [
    {"perspective_id": 1, "perspective_name": "元Issue網羅性", "evidence": "PBI-058準拠を確認済み", "judgment": "PASS"},
    {"perspective_id": 2, "perspective_name": "既存コード整合性", "evidence": "scripts/autonomous_daemon.py と整合確認", "judgment": "PASS"},
    {"perspective_id": 3, "perspective_name": "境界値・異常系", "evidence": "ERR-VAL-006 および再試行上限を確認", "judgment": "PASS"},
    {"perspective_id": 4, "perspective_name": "セキュリティ・規約", "evidence": "Q-09 パス/PII混入0件を確認", "judgment": "PASS"},
    {"perspective_id": 5, "perspective_name": "曖昧さ排除", "evidence": "未承認仮定0件を確認", "judgment": "PASS"},
    {"perspective_id": 6, "perspective_name": "ACテスト可能性", "evidence": "全ACがGWT形式でテスト可能であることを確認", "judgment": "PASS"},
]
# Stage B最終レビュー承認用サンプルチェックリスト（7観点）を定義します
SAMPLE_B_CHECKLIST = SAMPLE_A_CHECKLIST + [
    {"perspective_id": 7, "perspective_name": "SHOULD/NITS仕分け・完了要件", "evidence": "全テスト・RTM断絶0件を確認", "judgment": "PASS"},
]


# テスト用の一時リポジトリ構造（設定・テンプレート群）を初期化する補助関数です
def _prepare_test_repo(tmp_root: Path, cfg_override: dict | None = None) -> None:
    # 必要ディレクトリをすべて作成します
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
    # 必須テンプレートファイル群を実リポジトリから一時環境へ複製します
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
        # テンプレート読み込み元パスを構築します
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        # 存在する場合のみ書き込みます
        if src_tpl.is_file():
            # UTF-8でテンプレートを複製します
            (tmp_root / "docs" / "templates" / tpl_name).write_text(
                src_tpl.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
    # 実リポジトリの設定JSONを読み込みます
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # 非スタック系テスト互換コメントを更新し、PBI-094で固定された local_stacked を既定にします
    cfg["daemon"]["branch_strategy"] = "local_stacked"
    # 上書き辞書が渡された場合はマージ適用します
    if cfg_override:
        # トップレベルキーごとにマージします
        for key, val in cfg_override.items():
            # 既存キーも辞書かつ新規値も辞書の場合はネスト更新します
            if isinstance(val, dict) and isinstance(cfg.get(key), dict):
                # 辞書内容を更新します
                cfg[key].update(val)
            else:
                # 値を上書き設定します
                cfg[key] = val
    # 一時リポジトリの設定ファイルへ保存します
    (tmp_root / "scripts" / "autonomous_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
    ensure_test_git_repo(tmp_root)


# 規約準拠の最小有効PBIファイルを作成する補助関数です
def _write_valid_pbi(target_path: Path, pbi_id: str, issue_num: int, status: str = "todo", ac_done: bool = False) -> None:
    # 親ディレクトリを作成します
    target_path.parent.mkdir(parents=True, exist_ok=True)
    # ACチェックマークを決定します
    mark = "x" if ac_done else " "
    # PBI本文を構築して書き込みます
    target_path.write_text(
        "\n".join(
            [
                "---",
                f'pbi_id: "{pbi_id}"',
                f'title: "Hybrid test task #{issue_num}"',
                'type: "enhancement"',
                f'status: "{status}"',
                'priority: "high"',
                f"related_issue_numbers: [{issue_num}]",
                'related_req_ids: ["REQ-FNC-013"]',
                'related_mod_ids: ["MOD-AUT-001"]',
                'related_test_ids: ["TEST-UT-034"]',
                "---",
                "",
                f"# [{pbi_id}] Hybrid test task #{issue_num}",
                "",
                f"> 関連 GitHub Issue: [#{issue_num} - Hybrid test](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})",
                "",
                "## 0. 解説",
                "",
                "### 背景",
                "工程分割ワークフローの検証を実施する必要がある。",
                "",
                "### 作業内容",
                "分割実行とエスカレーション制御の動作を確認する。",
                "",
                "### 未対応時の影響・実害",
                "品質低下と検証漏れの恐れがある。",
                "",
                "### 実施による効果",
                "ハイブリッド運用の信頼性を担保できる。",
                "",
                "## 1. ユーザーストーリー / 背景 (Why & Who)",
                "- **として (As a):** 開発管理者",
                "- **〜したい (I want to):** 工程分割で自動開発を回したい",
                "- **なぜなら (So that):** コストと品質を両立するため",
                "",
                "## 2. スコープと仕様概要 (What)",
                "### 2.1 やること (In Scope)",
                "- 分割実行検証",
                "",
                "### 2.2 やらないこと (Out of Scope)",
                "- なし",
                "",
                "## 3. 受け入れ基準 (Acceptance Criteria)",
                f"- [{mark}] **AC-1:** Given 分割設定において, When サイクルを実行したとき, Then 正常完了すること。",
                "",
                "## 4. 影響範囲・技術的メモ (Impact & Notes)",
                "- なし",
                "",
                "## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)",
                "- なし",
            ]
        ),
        encoding="utf-8",
    )


# @test TEST-UT-034
# @spec FN-AUT-162 INT-AUT-162 validateStageExecutionMode
# stage_execution_mode 検証、既定 split 設定同期、および CLI オプション整合性の単体テストクラスです
class TestStageExecutionModeAndConfigSyncUnit(unittest.TestCase):
    # AC-1, HC-67-01: validate_stage_execution_mode の正常値・既定値・不正値拒否と設定/カタログ同期を検証します
    def test_validate_stage_execution_mode_and_provider_sync(self) -> None:
        # None および空文字列は既定値 split を返すことを検証します
        self.assertEqual(autonomous_daemon.validate_stage_execution_mode(None), "split")
        # 空白のみ文字列も split を返すことを検証します
        self.assertEqual(autonomous_daemon.validate_stage_execution_mode("   "), "split")
        # 明示 split 指定を検証します
        self.assertEqual(autonomous_daemon.validate_stage_execution_mode("split"), "split")
        # 廃止済み legacy_single 指定は ERR-VAL-006 拒否されることを検証します
        with self.assertRaisesRegex(ValueError, "ERR-VAL-006"):
            autonomous_daemon.validate_stage_execution_mode("legacy_single")
        # 未許可モード文字列が ERR-VAL-006 ValueError を送出することを検証します
        with self.assertRaises(ValueError) as ctx_invalid:
            # 不正モード値を渡して例外を検証します
            autonomous_daemon.validate_stage_execution_mode("parallel_invalid")
        # エラーコード ERR-VAL-006 が含まれることを検証します
        self.assertIn("ERR-VAL-006", str(ctx_invalid.exception))
        # 型不正入力も ERR-VAL-006 ValueError を送出することを検証します
        with self.assertRaises(ValueError) as ctx_type:
            # 整数型を渡して型エラーを検証します
            autonomous_daemon.validate_stage_execution_mode(123)  # type: ignore[arg-type]
        # エラーコード ERR-VAL-006 が含まれることを検証します
        self.assertIn("ERR-VAL-006", str(ctx_type.exception))

        # 実設定ファイルと Python 既定値の split / require_human_pbi_approval 一致を検証します
        real_cfg = autonomous_daemon.load_autonomous_config(REPO_ROOT)
        # daemon.stage_execution_mode 既定値が split であることを確認します
        self.assertEqual(real_cfg["daemon"]["stage_execution_mode"], "split")
        # multi_agent_gate.require_human_pbi_approval 既定値が False であることを確認します
        self.assertIs(real_cfg["multi_agent_gate"]["require_human_pbi_approval"], False)

        # 全8非customプロバイダの worker_commands に分割6工程キーが含まれ、JSONとPython定義が同期していることを検証します
        py_providers = autonomous_daemon.get_default_agent_providers()
        # JSONとPython辞書の完全一致を確認します
        self.assertEqual(real_cfg["daemon"]["agent_providers"], py_providers)
        # 各プロバイダの分割工程キー存在を確認します
        for prov_key in ("antigravity", "claude-code", "github-copilot", "hermes", "pi", "mistral-vibe", "llama-server", "local-llm"):
            # custom 以外は全6工程キーを持つことを検証します
            w_cmds = py_providers[prov_key]["worker_commands"]
            # 分割6工程すべてのキー存在を確認します
            for split_cmd_key in ("stage_b1_req", "stage_b2_arch", "stage_b3_detail", "stage_b4_impl", "stage_b5_test", "stage_b6_rtm"):
                # 非空コマンドテンプレートが定義されていることを確認します
                self.assertIn(split_cmd_key, w_cmds)
                # 空白でないことを確認します
                self.assertTrue(str(w_cmds[split_cmd_key]).strip())

        # CLI main で不正 --stage-execution-mode 指定時に終了コード 2 を返すことを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ディレクトリを初期化します
            tmp_root = Path(tmp_dir)
            # テストリポジトリを準備します
            _prepare_test_repo(tmp_root)
            # 不正モード指定で main を実行します
            rc_bad = autonomous_daemon.main(
                [
                    "--repo-root",
                    str(tmp_root),
                    "--no-github-fetch",
                    "--simulate-workers",
                    "--once",
                    "--quiet",
                    "--stage-execution-mode",
                    "invalid_mode_value",
                ]
            )
            # 入力検証失敗終了コード 2 が返ることを確認します
            self.assertEqual(rc_bad, 2)


# @test TEST-UT-035
# @spec FN-AUT-163 FN-AUT-164 INT-AUT-163 INT-AUT-164 generateStageHandoffReport validateHandoffReportFile
# ハンドオフ生成(tpl_87〜tpl_93)・コンテキスト局所化丸め・Q-09マスク・構造検証の単体テストクラスです
class TestHandoffReportGenerationAndValidationUnit(unittest.TestCase):
    # AC-2, SHOULD-1: 全7遷移のハンドオフ生成・検証と異常入力(ERR-NOT-002 / ERR-VAL-006 / ERR-VAL-008)を検証します
    def test_generate_and_validate_all_handoff_transitions(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレート込みテストリポジトリを準備します
            _prepare_test_repo(tmp_root)
            # テスト基準日時（JST）を定義します
            now_dt = datetime(2026, 12, 15, 9, 0, tzinfo=JST)

            # 全7種類の工程遷移を生成・自己検証します
            expected_transitions = [
                ("A-Plan", "B1-Req", "01_a_plan_to_b1.md"),
                ("B1-Req", "B2-Arch", "02_b1_to_b2.md"),
                ("B2-Arch", "B3-Detail", "03_b2_to_b3.md"),
                ("B3-Detail", "B4-Impl", "04_b3_to_b4.md"),
                ("B4-Impl", "B5-Test", "05_b4_to_b5.md"),
                ("B5-Test", "B6-RTM", "06_b5_to_b6.md"),
                ("Stage-B-Review", "B5-Test", "07_b6_review_report.md"),
            ]
            # 長大な変更ファイルリストおよびQ-09禁止文字列を含む入力を準備します
            many_files = [f"src/module_{idx}.ts" for idx in range(12)]
            # 各遷移について生成と検証をループ確認します
            for from_st, to_st, expected_name in expected_transitions:
                # ハンドオフファイルを生成します
                hf_path = autonomous_daemon.generate_stage_handoff_report(
                    repo_root=tmp_root,
                    pbi_id="PBI-777",
                    issue_number=67,
                    from_stage=from_st,
                    to_stage=to_st,
                    context=build_complete_handoff_context(
                        from_st,
                        all_changed_files=many_files,
                        impl_changed_files=many_files,
                        target_impl_files=many_files,
                        req_diff_summary="ホストパス混入テスト C:\\Users\\alice\\secret.key",
                        context_window_tokens=4096,
                        review_decision="REJECT" if from_st == "Stage-B-Review" else "PASS",
                        rework_target_stage=to_st,
                        next_or_rework_stage=to_st,
                        target_role="ROLE-QA" if to_st == "B5-Test" else "ROLE-ARCH",
                    ),
                    now_jst=now_dt,
                )
                # ファイル名が設計書通りであることを確認します
                self.assertEqual(hf_path.name, expected_name)
                # 生成ファイルに対して構造・Q-09検証を実行します
                val_res = autonomous_daemon.validate_handoff_report_file(
                    handoff_path=hf_path,
                    expected_pbi_id="PBI-777",
                    expected_from_stage=from_st,
                    expected_to_stage=to_st,
                )
                # 検証判定が PASS であることを確認します
                self.assertEqual(val_res["decision"], "PASS", msg=f"{from_st}: {val_res}")
                # 生成テキストを読み込みます
                rendered_txt = hf_path.read_text(encoding="utf-8")
                # 軽量モデル向け（4096トークン）に12件が5件＋省略表示へ局所化されていることを確認します
                if from_st in ("B3-Detail", "B4-Impl", "B5-Test"):
                    # 省略サマリー表記が含まれることを確認します
                    self.assertIn("省略 7件", rendered_txt)
                # Q-09 マスクにより生のホストパスが残っていないことを確認します
                self.assertNotIn("C:\\Users\\alice", rendered_txt)

            # 不在ファイルに対して ERR-NOT-002 で FAIL を返すことを検証します
            missing_val = autonomous_daemon.validate_handoff_report_file(tmp_root / "docs" / "reports" / "handoff" / "none.md")
            # 不合格判定を確認します
            self.assertEqual(missing_val["decision"], "FAIL")
            # エラーコードを確認します
            self.assertTrue(any("ERR-NOT-002" in v for v in missing_val["violations"]))

            # 未置換プレースホルダとホストパスが手動混入された不正ファイルに対して ERR-VAL-008 を返すことを検証します
            bad_hf = tmp_root / "docs" / "reports" / "handoff" / "PBI-777" / "bad_handoff.md"
            # 違反要素を含む不正ファイルを書き込みます
            bad_hf.write_text(
                "---\npbi_id: \"PBI-777\"\nfrom_stage: \"B4-Impl\"\nto_stage: \"B5-Test\"\n---\n## 1. 前工程の完了証跡\n{{UNREPLACED_VAR}}\n/Users/secret/path\n",
                encoding="utf-8",
            )
            # 検証を実行します
            bad_val = autonomous_daemon.validate_handoff_report_file(bad_hf)
            # FAIL判定を確認します
            self.assertEqual(bad_val["decision"], "FAIL")
            # 必須エラーコードが含まれることを確認します
            self.assertTrue(any("ERR-VAL-008" in v for v in bad_val["violations"]))

            # パストラバーサルを含む pbi_id が ERR-VAL-006 で拒否されることを検証します
            with self.assertRaises(ValueError):
                # 不正 PBI ID で呼び出します
                autonomous_daemon.generate_stage_handoff_report(
                    repo_root=tmp_root,
                    pbi_id="../escape",
                    issue_number=67,
                    from_stage="A-Plan",
                )


# @test TEST-IT-030
# @spec FN-AUT-165 INT-AUT-165 executeB5TestSelfDebugLoop
# B5-Test 自己デバッグ・閾値エスカレーション、工程分割リレー、および legacy_single 退避経路の結合テストクラスです
class TestSplitRelayAndB5SelfDebugEscalationIntegration(unittest.TestCase):
    # AC-2, AC-3, AC-4: B5-Test の自己デバッグ内合格経路・閾値到達時クラウドエスカレーション経路・CLI未導入中断を検証します
    def test_b5_test_self_debug_within_threshold_and_cloud_escalation(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テストリポジトリを準備します
            _prepare_test_repo(tmp_root)
            # テスト用PBIを作成します
            pbi_path = tmp_root / "docs" / "backlog" / "in_progress" / "PBI-501_test.md"
            # 有効PBIを書き出します
            _write_valid_pbi(pbi_path, "PBI-501", 501, status="implementing")

            # B5-Test 工程設定辞書を定義します（閾値=2、エスカレーション先=claude-code）
            b5_stage_cfg = {
                "stage_key": "B5-Test",
                "agent_provider": "llama-server",
                "model_name": "ternary-bonsai-2.5-27b",
                "thinking_level": "default",
                "execution_options": {
                    "context_window_tokens": 8192,
                    "require_docker_isolation": True,
                    "escalation_agent_provider": "claude-code",
                    "escalation_model_name": "sonnet",
                    "escalation_thinking_level": "high",
                    "escalation_retry_threshold": 2,
                },
            }

            # ケース1: 2回目の自己デバッグで合格する場合はクラウドエスカレーションが発火しないことを検証します
            calls_case1: list[dict] = []
            # テストチェッカー試行回数を初期化します
            check_idx_1 = {"n": 0}

            # ワーカーモック関数を定義します
            def _worker_case1(st_name: str, iss: dict, _r: Path, role: str, _p: Path | None) -> dict:
                # 呼び出し記録を追加します
                calls_case1.append({"stage": st_name, "feedback": iss.get("review_feedback", ""), "escalated_from": iss.get("escalated_from", "")})
                # 正常終了を返却します
                return {"returncode": 0, "pbi_path": str(pbi_path)}

            # 1回目失敗・2回目合格するチェッカーを定義します
            def _checker_case1(_r: Path, _i: dict) -> tuple[bool, str]:
                # 回数を進めます
                check_idx_1["n"] += 1
                # 2回目で合格を返します
                return (check_idx_1["n"] >= 2, "AssertionError in mock" if check_idx_1["n"] < 2 else "ALL PASS")

            # B5ループを実行します
            res1 = autonomous_daemon.execute_b5_test_self_debug_loop(
                repo_root=tmp_root,
                issue_info={"issue_number": 501},
                pbi_path=pbi_path,
                pbi_id="PBI-501",
                handoff_path=None,
                stage_cfg=b5_stage_cfg,
                worker_runner=_worker_case1,
                b5_test_checker=_checker_case1,
            )
            # 合格かつエスカレーション未発生であることを確認します
            self.assertTrue(res1["passed"])
            # エスカレーションフラグがFalseであることを確認します
            self.assertFalse(res1["escalated"])
            # 試行回数が2回であることを確認します
            self.assertEqual(res1["attempts_used"], 2)
            # 2回目に失敗トレースが引き継がれたことを確認します
            self.assertIn("AssertionError", calls_case1[1]["feedback"])

            # ケース2: 2回連続失敗後に claude-code へ1回エスカレーションして合格することを検証します
            calls_case2: list[dict] = []
            # チェッカー呼び出し回数を初期化します
            check_idx_2 = {"n": 0}

            # エスカレーション用ワーカーモック関数を定義します
            def _worker_case2(st_name: str, iss: dict, _r: Path, role: str, _p: Path | None) -> dict:
                # 呼び出し記録を追加します
                calls_case2.append({"stage": st_name, "escalated_from": iss.get("escalated_from", "")})
                # 正常終了を返却します
                return {"returncode": 0, "pbi_path": str(pbi_path)}

            # 3回目（エスカレーション後）で合格するチェッカーを定義します
            def _checker_case2(_r: Path, _i: dict) -> tuple[bool, str]:
                # 回数を進めます
                check_idx_2["n"] += 1
                # 3回目でのみ合格を返します
                return (check_idx_2["n"] >= 3, "Persistent failure" if check_idx_2["n"] < 3 else "Cloud fix OK")

            # B5ループを実行します
            res2 = autonomous_daemon.execute_b5_test_self_debug_loop(
                repo_root=tmp_root,
                issue_info={"issue_number": 501},
                pbi_path=pbi_path,
                pbi_id="PBI-501",
                handoff_path=None,
                stage_cfg=b5_stage_cfg,
                worker_runner=_worker_case2,
                b5_test_checker=_checker_case2,
            )
            # エスカレーション後に合格したことを検証します
            self.assertTrue(res2["passed"])
            # エスカレーション発生フラグがTrueであることを確認します
            self.assertTrue(res2["escalated"])
            # 合計試行回数が 閾値2 + エスカレーション1 = 3回であることを確認します
            self.assertEqual(res2["attempts_used"], 3)
            # 3回目のワーカー記録がクラウドプロバイダ・モデルへ切り替わっていることを確認します
            self.assertEqual(res2["attempts"][2]["result"]["agent_provider"], "claude-code")
            # エスカレーション先モデル名が反映されていることを確認します
            self.assertEqual(res2["attempts"][2]["result"]["model_name"], "sonnet")
            # エスカレーション元メタデータが渡されたことを確認します
            self.assertIn("llama-server", calls_case2[2]["escalated_from"])

    # AC-1, HC-67-01, SHOULD-2: ハイブリッド stage_agents 設定での分割リレー完走・中間失敗隔離・legacy_single 退避経路を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_branch_sha": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_hybrid_split_relay_and_legacy_single_escape_hatch(self) -> None:
        # 一時ディレクトリでハイブリッド構成を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # ハイブリッド stage_agents 設定（クラウド+ローカル併用）で初期化します
            _prepare_test_repo(
                tmp_root,
                cfg_override={
                    "repositories": [
                        {
                            "repo_id": "N-Y-Public/marp-slide-mcp",
                            "active_agent_provider": "antigravity",
                            "model_name": "gemini-4-neon",
                            "thinking_level": "high",
                            "state_file_path": "docs/reports/daemon_state.json",
                            "stage_agents": {
                                "B4-Impl": {"agent_provider": "llama-server", "model_name": "qwen2.5-coder"},
                                "B5-Test": {
                                    "agent_provider": "local-llm",
                                    "model_name": "qwen2.5-coder",
                                    "execution_options": {
                                        "escalation_agent_provider": "claude-code",
                                        "escalation_model_name": "sonnet",
                                        "escalation_retry_threshold": 2,
                                        "require_docker_isolation": True,
                                    },
                                },
                            },
                        }
                    ]
                },
            )
            # 起動された工程履歴を収集します
            executed_stages: list[str] = []

            # 分割工程リレー用ワーカーランナーを定義します
            def _hybrid_worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # 実行工程を記録します
                executed_stages.append(st_name)
                # Stage A 時は PBI を作成します
                if st_name == "stage_a":
                    # PBIパスを構築します
                    p_file = repo_r / "docs" / "backlog" / "todo" / "PBI-601_hybrid.md"
                    # PBIファイルを書き出します
                    _write_valid_pbi(p_file, "PBI-601", 601, status="todo", ac_done=False)
                    # 成功を返却します
                    return {"returncode": 0, "pbi_path": str(p_file)}
                # B1-Req 時は in_progress/ へ移動します
                if st_name == "stage_b1_req":
                    # 移動元・移動先パスを準備します
                    src = repo_r / "docs" / "backlog" / "todo" / "PBI-601_hybrid.md"
                    # 進行中パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-601_hybrid.md"
                    # 設計状態へ更新します
                    _write_valid_pbi(dst, "PBI-601", 601, status="designing", ac_done=False)
                    # 旧ファイルを削除します
                    src.unlink(missing_ok=True)
                    # 更新後パスを返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # B4-Impl 時は実測ビルドメトリクスを返却します
                if st_name == "stage_b4_impl":
                    # ビルドメトリクス付きで返却します
                    return {"returncode": 0, "pbi_path": str(pbi_p or ""), "build_metrics": sample_build_metrics(0, 0)}
                # B5-Test 時は testing / AC完了状態へ更新します
                if st_name == "stage_b5_test":
                    # 進行中パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-601_hybrid.md"
                    # testing 状態で更新します
                    _write_valid_pbi(dst, "PBI-601", 601, status="testing", ac_done=True)
                    # 成功を返却します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # その他工程はそのまま成功を返却します
                return {"returncode": 0, "pbi_path": str(pbi_p or "")}

            # 既定 split モードで 1 サイクルを実行します
            res_split = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 601, "title": "feat: hybrid relay", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state={},
                now_jst=datetime(2026, 12, 15, 10, 0, tzinfo=JST),
                worker_runner=_hybrid_worker,
                b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                verbose=False,
            )
            # 完了ステータスと実行モードを検証します
            self.assertEqual(res_split["status"], "ISSUE_COMPLETED")
            # 実行モードが既定 split であることを確認します
            self.assertEqual(res_split["stage_execution_mode"], "split")
            # 期待工程順序（stage_a -> 6分割工程）で実行されたことを検証します
            self.assertEqual(
                executed_stages,
                ["stage_a", "stage_b1_req", "stage_b2_arch", "stage_b3_detail", "stage_b4_impl", "stage_b5_test", "stage_b6_rtm"],
            )
            # worker_history に実プロバイダが記録されていることを確認します（B4-Impl=llama-server, B5-Test=local-llm）
            hist = res_split["state"]["worker_history"]
            # B4-Impl 履歴エントリを抽出します
            b4_hist = next(h for h in hist if h.get("stage") == "stage_b4_impl")
            # プロバイダが llama-server であることを確認します
            self.assertEqual(b4_hist["agent_provider"], "llama-server")
            # B5-Test 履歴エントリを抽出します
            b5_hist = next(h for h in hist if h.get("stage") == "stage_b5_test")
            # プロバイダが local-llm であることを確認します
            self.assertEqual(b5_hist["agent_provider"], "local-llm")
            # 6本の引き継ぎハンドオフ文書が docs/reports/handoff/PBI-601/ に生成されていることを確認します
            self.assertEqual(len(res_split["handoff_reports"]), 6)

            # legacy_single 明示退避経路を検証します
            legacy_stages: list[str] = []

            # legacy用ワーカーランナーを定義します
            def _legacy_worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # 実行工程を記録します
                legacy_stages.append(st_name)
                # Stage A 時は PBI を作成します
                if st_name == "stage_a":
                    # todo PBIパスを構築します
                    p_f = repo_r / "docs" / "backlog" / "todo" / "PBI-602_legacy.md"
                    # PBIを作成します
                    _write_valid_pbi(p_f, "PBI-602", 602, status="todo", ac_done=False)
                    # パスを返却します
                    return {"returncode": 0, "pbi_path": str(p_f)}
                # Stage B 時はレビュー前の正規状態（in_progress / testing）へ更新します
                p_in_prog = repo_r / "docs" / "backlog" / "in_progress" / "PBI-602_legacy.md"
                # 審査待ち完了候補状態で保存します
                _write_valid_pbi(p_in_prog, "PBI-602", 602, status="testing", ac_done=True)
                # 旧ファイルを削除します
                (repo_r / "docs" / "backlog" / "todo" / "PBI-602_legacy.md").unlink(missing_ok=True)
                # パスを返却します
                return {"returncode": 0, "pbi_path": str(p_in_prog)}

            # 廃止済み legacy_single を明示指定した場合は ERR-VAL-006 で拒否されることを検証します
            with self.assertRaisesRegex(ValueError, "ERR-VAL-006"):
                autonomous_daemon.execute_master_daemon_cycle(
                    repo_root=tmp_root,
                    issues=[{"number": 602, "title": "feat: legacy fallback", "state": "open", "labels": ["feature"], "blocked_by": []}],
                    state=res_split["state"],
                    now_jst=datetime(2026, 12, 15, 10, 5, tzinfo=JST),
                    worker_runner=_legacy_worker,
                    dod_checker=lambda _r, _i: (True, "ok"),
                    stage_execution_mode="legacy_single",
                    verbose=False,
                )
            # 廃止モードでワーカーが一度も起動されないことを確認します
            self.assertEqual(legacy_stages, [])

            # B3-Detail 中間工程失敗時の STAGE_B_SPLIT_FAILED_SKIPPED 隔離を検証します
            def _fail_b3_worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # Stage A 時は PBI を作成します
                if st_name == "stage_a":
                    # PBIパスを構築します
                    p_f = repo_r / "docs" / "backlog" / "todo" / "PBI-603_fail.md"
                    # PBIを作成します
                    _write_valid_pbi(p_f, "PBI-603", 603, status="todo", ac_done=False)
                    # 成功を返します
                    return {"returncode": 0, "pbi_path": str(p_f)}
                # B3-Detail で常に非ゼロエラーを返します
                if st_name == "stage_b3_detail":
                    # 異常終了を返却します
                    return {"returncode": 1, "stderr": "B3 detail mock error"}
                # それ以外は成功を返します
                return {"returncode": 0, "pbi_path": str(pbi_p or "")}

            # B3-Detail で失敗するサイクルを実行します
            res_b3_fail = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 603, "title": "feat: fail intermediate", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=res_split["state"],
                now_jst=datetime(2026, 12, 15, 10, 10, tzinfo=JST),
                worker_runner=_fail_b3_worker,
                dod_checker=lambda _r, _i: (True, "ok"),
                verbose=False,
            )
            # STAGE_B_SPLIT_FAILED_SKIPPED として隔離されることを検証します
            self.assertEqual(res_b3_fail["status"], "STAGE_B_SPLIT_FAILED_SKIPPED")
            # 隔離Issue集合に 603 が登録されていることを確認します
            self.assertIn(603, res_b3_fail["state"]["escalated_issues"])


# @test TEST-IT-031
# @spec FN-AUT-166 INT-AUT-166 resolveDockerIsolatedCommand
# 二層Docker隔離ルーティングと sandbox_monitor の誤検出防止の結合テストクラスです
class TestTwoLayerDockerIsolationIntegration(unittest.TestCase):
    # AC-5, HC-67-03: docker compose run 委譲解決と sandbox_monitor の二層Docker隔離認識を検証します
    def test_docker_isolated_command_resolution_and_sandbox_monitor(self) -> None:
        # 一時リポジトリを作成して二層隔離コマンド解決を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # docker-compose.yml を配置します
            (tmp_root / "docker-compose.yml").write_text("services:\n  app:\n    image: node:22\n", encoding="utf-8")
            # 非コンテナ環境・dockerコマンド利用可能条件をモックします
            with mock.patch.object(autonomous_daemon, "is_running_in_container", return_value=False):
                # shutil.which をモックします
                with mock.patch("shutil.which", return_value="/usr/bin/docker"):
                    # python3 コマンドが docker compose run --rm app へ変換されることを確認します
                    cmd_py, delegated_py = autonomous_daemon.resolve_docker_isolated_command(
                        repo_root=tmp_root,
                        raw_cmd="python3 -m unittest discover -s tests",
                        force_docker=True,
                    )
                    # 変換後コマンドと委譲フラグを検証します
                    self.assertTrue(delegated_py)
                    # docker compose run プレフィックスを検証します
                    self.assertEqual(cmd_py, "docker compose run --rm app python3 -m unittest discover -s tests")

            # sandbox_monitor で docker_isolation=True + docker compose run 証跡ありなら OK となることを検証します
            ok_rep = sandbox_monitor.inspect_worker_environment(
                session_id="test-two-layer-ok",
                repo_root=tmp_root,
                executed_commands=["docker compose run --rm app python3 -m unittest"],
                policy={"require_docker_isolation": True},
                env_override="local",
                dockerenv_exists=False,
                env_vars={},
            )
            # 二層隔離が OK 判定されることを確認します
            self.assertEqual(ok_rep["health_status"], "OK")
            # docker_isolation 層が OK であることを確認します
            self.assertEqual(ok_rep["boundary_checks"]["docker_isolation"]["status"], "OK")

            # 一方、ホスト実行かつ docker compose run 証跡がない場合は厳格に ESCAPE_DETECTED となることを検証します
            bad_rep = sandbox_monitor.inspect_worker_environment(
                session_id="test-two-layer-bad",
                repo_root=tmp_root,
                executed_commands=["npm run build"],
                policy={"require_docker_isolation": True},
                env_override="local",
                dockerenv_exists=False,
                env_vars={},
            )
            # 境界逸脱として ESCAPE_DETECTED が維持されることを確認します
            self.assertEqual(bad_rep["health_status"], "ESCAPE_DETECTED")
            # エラーコード ERR-ENV-005 を確認します
            self.assertEqual(bad_rep["escape_events"][0]["error_code"], "ERR-ENV-005")


# @test TEST-ST-042
# @spec FN-AUT-039 INT-AUT-003 executeMasterDaemonCycle
# 人間PBI承認ゲート（PBI_APPROVAL_PENDING -> [APPROVE: PBI-xxx] -> B1-Req再開）の総合テストクラスです
class TestHumanPbiApprovalGatePauseAndResumeSystem(unittest.TestCase):
    # HC-67-02 案A: Stage A後の承認待ち停止と日報承認コメント後の B1-Req 自動再開を検証します
    def test_require_human_pbi_approval_pause_and_resume(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # require_human_pbi_approval=True で設定を初期化します
            _prepare_test_repo(
                tmp_root,
                cfg_override={
                    "multi_agent_gate": {
                        "enable_ai_stage_a_review": False,
                        "enable_ai_stage_b_review": False,
                        "require_human_pbi_approval": True,
                    }
                },
            )
            # 対象Issueリストを定義します
            issues = [{"number": 701, "title": "feat: human gate check", "state": "open", "labels": ["feature"], "blocked_by": []}]
            # GUIカンバン判定でも PBI_APPROVAL_PENDING が design_review に写像されることを確認します
            self.assertEqual(autonomous_gui_server._map_stage_to_kanban("PBI_APPROVAL_PENDING", "waiting_human"), ("design_review", 50))

            # サイクル1: Stage A 完了・A-Review 後に B1-Req へ進まず PBI_APPROVAL_PENDING で停止することを検証します
            cyc1_stages: list[str] = []

            # テスト用ワーカーランナーを定義します
            def _gate_worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # 実行工程を記録します
                cyc1_stages.append(st_name)
                # Stage A の場合は PBI を起票します
                if st_name == "stage_a":
                    # PBIパスを構築します
                    p_f = repo_r / "docs" / "backlog" / "todo" / "PBI-701_gate.md"
                    # すでに存在しない場合のみ作成します
                    if not p_f.is_file():
                        # 有効PBIを書き出します
                        _write_valid_pbi(p_f, "PBI-701", 701, status="todo", ac_done=False)
                    # 成功を返します
                    return {"returncode": 0, "pbi_path": str(p_f)}
                # B1-Req 時は in_progress へ移動します
                if st_name == "stage_b1_req":
                    # 移動元・移動先を構築します
                    src = repo_r / "docs" / "backlog" / "todo" / "PBI-701_gate.md"
                    # 移動先パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-701_gate.md"
                    # designing で保存します
                    _write_valid_pbi(dst, "PBI-701", 701, status="designing", ac_done=False)
                    # 旧ファイルを削除します
                    src.unlink(missing_ok=True)
                    # パスを返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # B4-Impl 時は実測ビルドメトリクスを返却します
                if st_name == "stage_b4_impl":
                    # ビルドメトリクス付きで返却します
                    return {"returncode": 0, "pbi_path": str(pbi_p or ""), "build_metrics": sample_build_metrics(0, 0)}
                # B5-Test 時は testing / AC完了状態へ更新します
                if st_name == "stage_b5_test":
                    # 進行中パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-701_gate.md"
                    # testing で保存します
                    _write_valid_pbi(dst, "PBI-701", 701, status="testing", ac_done=True)
                    # パスを返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # その他工程は成功を返します
                return {"returncode": 0, "pbi_path": str(pbi_p or "")}

            # サイクル1を実行します
            res1 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=issues,
                state={},
                now_jst=datetime(2026, 12, 15, 7, 30, tzinfo=JST),
                worker_runner=_gate_worker,
                dod_checker=lambda _r, _i: (True, "ok"),
                verbose=False,
            )
            # PBI_APPROVAL_PENDING で停止していることを確認します
            self.assertEqual(res1["status"], "PBI_APPROVAL_PENDING")
            # stage_b1_req がまだ実行されていないことを確認します
            self.assertEqual(cyc1_stages, ["stage_a"])
            # pending_pbi_approvals に PBI-701 が記録されていることを確認します
            self.assertIn("701", res1["state"]["pending_pbi_approvals"])
            # 日報ファイルにメンテナー承認コメント [APPROVE: PBI-701] を追記します
            daily_report = tmp_root / "docs" / "reports" / "daily" / "2026-12-15_morning.md"
            # 日報本文を追記更新します
            daily_report.write_text(
                daily_report.read_text(encoding="utf-8") + "\n- 承認指示: [APPROVE: PBI-701]\n",
                encoding="utf-8",
            )

            # サイクル2: 日報スキャンで承認が反映され、B1-Req〜B6-RTM が自動完走することを検証します
            cyc1_stages.clear()
            # サイクル2を実行します
            res2 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=issues,
                state=res1["state"],
                now_jst=datetime(2026, 12, 15, 11, 50, tzinfo=JST),
                worker_runner=_gate_worker,
                b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                verbose=False,
            )
            # Issue完了ステータスを確認します
            self.assertEqual(res2["status"], "ISSUE_COMPLETED")
            # 分割工程リレーが全実行されたことを確認します
            self.assertEqual(
                cyc1_stages,
                ["stage_a", "stage_b1_req", "stage_b2_arch", "stage_b3_detail", "stage_b4_impl", "stage_b5_test", "stage_b6_rtm"],
            )
            # pending_pbi_approvals から解除されていることを確認します
            self.assertNotIn("701", res2["state"]["pending_pbi_approvals"])


# @test TEST-ST-043
# @spec FN-AUT-007 INT-AUT-038 runMasterOrchestratorDaemon
# --simulate-workers 全工程リレー E2E と Stage-B-Review 差し戻し再開の総合テストクラスです
class TestSimulateWorkersE2EAndStageBReworkRoutingSystem(unittest.TestCase):
    # AC-1, AC-6: CLI main(--simulate-workers) の既定 split E2E 完走と 07_b6_review_report 経由 B5-Test 差し戻し再開を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_simulate_workers_cli_split_e2e_and_rework_routing(self) -> None:
        # 1. CLI main 経由で --simulate-workers を既定 split モードとして E2E 完走させます
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テストリポジトリを準備します
            _prepare_test_repo(tmp_root)
            # Issue配列JSONファイルを作成します
            issues_json = tmp_root / "issues.json"
            # サンプルIssueを書き出します
            issues_json.write_text(
                json.dumps([{"number": 801, "title": "feat: split cli e2e", "state": "open", "labels": ["feature"], "blocked_by": []}], ensure_ascii=False),
                encoding="utf-8",
            )
            # 状態JSON出力先を定義します
            state_json = tmp_root / "docs" / "reports" / "daemon_state.json"
            # HC-77-04案A準拠でテスト側から明示モック実測値を供給しCLIエントリポイントを既定 split モードで実行します
            with explicit_simulated_split_metrics(autonomous_daemon, total_tests=3, passed=True):
                # CLI実行を行います
                rc = autonomous_daemon.main(
                    [
                        "--repo-root",
                        str(tmp_root),
                        "--issues-json",
                        str(issues_json),
                        "--state-json",
                        str(state_json),
                        "--no-github-fetch",
                        "--simulate-workers",
                        "--once",
                        "--quiet",
                    ]
                )
            # 正常終了コード 0 を確認します
            self.assertEqual(rc, 0)
            # 状態JSONを読み込んで全分割工程の実行と Issue #801 完了を確認します
            saved_state = json.loads(state_json.read_text(encoding="utf-8"))
            # 完了済みリストに含まれていることを確認します
            self.assertIn(801, saved_state["completed_issues"])
            # 履歴に分割6工程がすべて含まれることを確認します
            recorded_stages = {h.get("stage") for h in saved_state["worker_history"]}
            # 分割工程群の全存在を検証します
            for req_stage in ("stage_a", "review_ai", "stage_b1_req", "stage_b2_arch", "stage_b3_detail", "stage_b4_impl", "stage_b5_test", "stage_b6_rtm", "stage_b_review"):
                # 当該工程が実行されたことを確認します
                self.assertIn(req_stage, recorded_stages)
            # 01〜07の全ハンドオフ報告書が生成・検証通過していることを確認します
            handoff_dir = tmp_root / "docs" / "reports" / "handoff" / "PBI-801"
            # 全7ファイルの存在を確認します
            for expected_hf in (
                "01_a_plan_to_b1.md",
                "02_b1_to_b2.md",
                "03_b2_to_b3.md",
                "04_b3_to_b4.md",
                "05_b4_to_b5.md",
                "06_b5_to_b6.md",
                "07_b6_review_report.md",
            ):
                # 検証通過を確認します
                self.assertEqual(
                    autonomous_daemon.validate_handoff_report_file(handoff_dir / expected_hf)["decision"],
                    "PASS",
                    msg=f"Failed handoff file: {expected_hf}",
                )

        # 2. Stage-B-Review が REJECT (rework_target_stage="B5-Test") を返した場合、B5-Test から部分再開することを検証します
        with tempfile.TemporaryDirectory() as tmp_dir2:
            # 一時ルートパスを取得します
            tmp_root2 = Path(tmp_dir2)
            # テストリポジトリを準備します
            _prepare_test_repo(tmp_root2, cfg_override={"multi_agent_gate": {"enable_ai_stage_a_review": False, "enable_ai_stage_b_review": True}})
            # B-Review の呼び出し回数を追跡します
            rev_calls = {"n": 0}
            # 各工程へ渡されたハンドオフパスを記録します
            rework_inputs: list[tuple[str, str]] = []

            # ハンドオフ引き継ぎを追跡するワーカーモックです
            def _rework_worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # ハンドオフパスと工程名を記録します
                rework_inputs.append((st_name, str(iss.get("handoff_path") or "")))
                # Stage A は PBI 作成を実行します
                if st_name == "stage_a":
                    # PBIパスを構築します
                    pf = repo_r / "docs" / "backlog" / "todo" / "PBI-802_rework.md"
                    # PBIを書き出します
                    _write_valid_pbi(pf, "PBI-802", 802, status="todo", ac_done=False)
                    # 成功を返します
                    return {"returncode": 0, "pbi_path": str(pf)}
                # B1-Req 時は in_progress/ へ移動します
                if st_name == "stage_b1_req":
                    # 移動先パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-802_rework.md"
                    # designing 状態へ更新します
                    _write_valid_pbi(dst, "PBI-802", 802, status="designing", ac_done=False)
                    # 旧ファイルを削除します
                    (repo_r / "docs" / "backlog" / "todo" / "PBI-802_rework.md").unlink(missing_ok=True)
                    # パスを返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # B4-Impl 時は実測ビルドメトリクスを返却します
                if st_name == "stage_b4_impl":
                    # ビルドメトリクス付きで返却します
                    return {"returncode": 0, "pbi_path": str(pbi_p or ""), "build_metrics": sample_build_metrics(0, 0)}
                # B5-Test 時は testing / AC完了状態へ更新します
                if st_name == "stage_b5_test":
                    # 進行中パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-802_rework.md"
                    # testing 状態へ更新します
                    _write_valid_pbi(dst, "PBI-802", 802, status="testing", ac_done=True)
                    # パスを返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # その他工程は成功を返します
                return {"returncode": 0, "pbi_path": str(pbi_p or "")}

            # 1回目は B5-Test 差し戻し、2回目は PASS を返す AI レビューモックを定義します
            def _rework_ai_review(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # 回数を進めます
                rev_calls["n"] += 1
                # 1回目は REJECT を返却します
                if rev_calls["n"] == 1:
                    # B5-Test 差し戻し指示を含む JSON を構築します
                    payload = {
                        "decision": "REJECT",
                        "rework_target_stage": "B5-Test",
                        "checklist": SAMPLE_B_CHECKLIST,
                        "must_items": [{"id": "MUST-T1", "title": "テスト追加不足"}],
                        "human_check_items": [],
                        "should_items": [],
                        "nits_items": [],
                    }
                else:
                    # 2回目は PASS を返却します
                    payload = {
                        "decision": "PASS",
                        "checklist": SAMPLE_B_CHECKLIST,
                        "must_items": [],
                        "human_check_items": [],
                        "should_items": [],
                        "nits_items": [],
                    }
                # レビュー結果を返却します
                return {"returncode": 0, "stdout": json.dumps(payload, ensure_ascii=False), "stderr": ""}

            # 差し戻しサイクルを実行します
            res_rw = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root2,
                issues=[{"number": 802, "title": "feat: rework test routing", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state={},
                now_jst=datetime(2026, 12, 15, 11, 0, tzinfo=JST),
                worker_runner=_rework_worker,
                ai_review_runner=_rework_ai_review,
                b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                verbose=False,
            )
            # 最終完了を確認します
            self.assertEqual(res_rw["status"], "ISSUE_COMPLETED")
            # 初回6分割工程 ＋ 差し戻し再開後の B5-Test, B6-RTM = 8回（stage_a含め計9回）であることを検証します
            executed_stage_seq = [item[0] for item in rework_inputs]
            # 実行シーケンスが期待通り部分再開されていることを確認します
            self.assertEqual(
                executed_stage_seq,
                [
                    "stage_a",
                    "stage_b1_req",
                    "stage_b2_arch",
                    "stage_b3_detail",
                    "stage_b4_impl",
                    "stage_b5_test",
                    "stage_b6_rtm",
                    "stage_b5_test",
                    "stage_b6_rtm",
                ],
            )
            # 1回目の実行で 07_b6_review_report.md が生成された事実を最終ハンドオフ一覧で検証します
            self.assertIn("docs/reports/handoff/PBI-802/07_b6_review_report.md", res_rw["handoff_reports"])


# 直接スクリプトとして実行された場合はテストランナーを起動します
if __name__ == "__main__":
    # unittest の標準実行を呼び出します
    unittest.main()
