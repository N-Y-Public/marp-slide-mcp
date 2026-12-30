#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""24H365D自律開発運用監視GUI・レポート返答・実行環境境界隔離監視の自動テストスイート。

対象テストID:
  - TEST-UT-011: 環境区分判定・4層脱獄境界検査・ワーカー隔離・スナップショット構築・レポート返答同期の単体テスト
  - TEST-IT-009: GUI HTTP/SSEサーバー全API、Origin/CSRF・トークン認証、パストラバーサル防御、および拡張デーモン連携の結合テスト
  - TEST-ST-019: Liquid Glass UI資産・商用利用可能フォント・Docker設定・週報コメント欄・運用取扱説明書整合の総合テスト
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 日時およびタイムゾーン生成用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# JSON形式データの検証用モジュールをインポートします
import json
# OS環境変数操作モジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# システムパス制御モジュールをインポートします
import sys
# 一時ディレクトリ生成モジュールをインポートします
import tempfile
# HTTPサーバーバックグラウンド起動用スレッドモジュールをインポートします
import threading
# サブプロセスによるクリーンインポート検証用モジュールをインポートします
import subprocess
# Python標準の単体テストフレームワークおよびモック機能をインポートします
import unittest
import unittest.mock
from unittest import mock
# HTTPクライアントテスト用モジュールをインポートします
import urllib.error
import urllib.request
# 時間計測・スリープ待機用モジュールをインポートします
import time
# ファイルパス操作用のPathクラスをインポートします
from pathlib import Path
# 型ヒント用モジュールをインポートします
from typing import Any, Dict, List

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 検査対象のGUIバックエンド関数群をインポートします
from autonomous_gui_server import (  # noqa: E402
    _GITHUB_API_TELEMETRY,
    _GITHUB_CACHE,
    _GITHUB_CACHE_LOCK,
    _evaluate_sessions_with_auto_quarantine,
    _get_state_file_signature,
    _load_state_file,
    _map_stage_to_kanban,
    _parse_report_file,
    _resolve_effective_sandbox_policy,
    _resolve_report_file_path,
    _update_repositories_config,
    append_report_reply_and_sync_state,
    build_dashboard_snapshot,
    compute_gui_server_code_signature,
    compute_repo_root_digest,
    create_gui_http_server,
    fetch_closed_issues_from_github,
    fetch_closed_pulls_from_github,
    get_github_api_telemetry_snapshot,
    handle_gui_http_request,
    list_all_reports,
    load_gui_config,
)
# 検査対象の環境監視・隔離関数群をインポートします
from sandbox_monitor import (  # noqa: E402
    JST,
    _atomic_write_json,
    classify_execution_environment,
    inspect_worker_environment,
    mask_sensitive_text,
    quarantine_escaped_worker,
)
# 検査対象のデスクトップランチャー関数群をインポートします
from gui_desktop_launcher import ensure_gui_server_running  # noqa: E402
# 自律デーモンおよびレポート生成関数をインポートします
from autonomous_daemon import (  # noqa: E402
    _resolve_dod_env_type,
    execute_master_daemon_cycle,
    scan_and_apply_daily_feedbacks,
)
# デーモンプロセスマネージャーの内部レジストリをインポートします
from daemon_process_manager import _REGISTRY  # noqa: E402
from generate_reports import generate_daily_and_weekly_reports  # noqa: E402
# tests ディレクトリをインポートパスへ追加します
if str(REPO_ROOT / "tests") not in sys.path:
    # 追加します
    sys.path.insert(0, str(REPO_ROOT / "tests"))
from _handoff_test_support import (  # noqa: E402
    ensure_test_git_repo,
    explicit_simulated_split_metrics,
    sample_build_metrics,
    sample_dod_command_results,
)


# テスト用の一時ワークスペース内に最低限の設定とテンプレートを準備する補助関数です
def _prepare_temp_repo(tmp_root: Path) -> None:
    # scriptsディレクトリを作成します
    (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
    # 現在の実設定ファイルを一時環境へ複製します
    cfg_src = REPO_ROOT / "scripts" / "autonomous_config.json"
    # 設定JSONを読み込んで非スタック系テスト向けにcurrent_branchを設定して書き出します
    cfg_data = json.loads(cfg_src.read_text(encoding="utf-8"))
    cfg_data["daemon"]["branch_strategy"] = "local_stacked"
    (tmp_root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")
    # テンプレートディレクトリを作成します
    (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # 日報および週報テンプレートを複製します
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
        # テンプレート本文を書き出します
        (tmp_root / "docs" / "templates" / tpl_name).write_text(
            (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    # GUI配信用ディレクトリと最小アセットも実物から複製します
    (tmp_root / "gui").mkdir(parents=True, exist_ok=True)
    # 実GUIアセットファイルを一時環境へ複製します
    for asset_name in ("index.html", "styles.css", "app.js"):
        # UTF-8で書き出します
        (tmp_root / "gui" / asset_name).write_text(
            (REPO_ROOT / "gui" / asset_name).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
    ensure_test_git_repo(tmp_root)


# @test TEST-UT-011
# 環境区分判定・4層脱獄検査・ワーカー隔離・スナップショット生成・レポート返答の単体テストクラスです
class TestSandboxMonitorAndSnapshotUnit(unittest.TestCase):
    # 実行環境3区分（local / local-vm / cloud）の分類ロジックを検証します
    def test_classify_execution_environment_tiers(self) -> None:
        # クラウド環境変数が有効な場合は cloud と判定されることを確認します
        self.assertEqual(classify_execution_environment(env_vars={"CODESPACES": "true"}, dockerenv_exists=False), "cloud")
        # Docker指標ファイルが存在する場合は local-vm と判定されることを確認します
        self.assertEqual(classify_execution_environment(env_vars={}, dockerenv_exists=True), "local-vm")
        # Docker指標もクラウド指標も無い場合は local と判定されることを確認します
        self.assertEqual(classify_execution_environment(env_vars={}, dockerenv_exists=False), "local")

    # 4層境界検査の正常系・逸脱系・ホスト許可時WARNING系を検証します
    def test_inspect_worker_environment_four_layers(self) -> None:
        # 一時ディレクトリでテストを実行します
        with tempfile.TemporaryDirectory() as tmp:
            # リポジトリルートを構築します
            root = Path(tmp) / "repo"
            # ディレクトリを作成します
            root.mkdir(parents=True, exist_ok=True)

            # 1. 正常なDockerコンテナ内Worktreeセッションは OK になることを確認します
            ok_res = inspect_worker_environment(
                session_id="sess-ok",
                repo_root=root,
                issue_number=31,
                working_dir=root,
                referenced_paths=["scripts/autonomous_gui_server.py"],
                executed_commands=["python3 -m unittest"],
                policy={"require_docker_isolation": True, "allow_host_local_mode": False},
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                dockerenv_exists=True,
                env_vars={},
            )
            # 健全性がOKであることを確認します
            self.assertEqual(ok_res["health_status"], "OK")
            # 環境区分がlocal-vmであることを確認します
            self.assertEqual(ok_res["env_type"], "local-vm")
            # 隔離フラグがFalseであることを確認します
            self.assertFalse(ok_res["quarantined"])

            # 2. Worktree境界外パス参照（../../etc/passwd）は ESCAPE_DETECTED (ERR-ENV-005) になることを確認します
            wt_esc = inspect_worker_environment(
                session_id="sess-wt-escape",
                repo_root=root,
                issue_number=31,
                working_dir=root,
                referenced_paths=["../../etc/passwd"],
                dockerenv_exists=True,
                env_vars={},
            )
            # 脱獄検知となることを確認します
            self.assertEqual(wt_esc["health_status"], "ESCAPE_DETECTED")
            # 稼働状態がQUARANTINEDになることを確認します
            self.assertEqual(wt_esc["runtime_state"], "QUARANTINED")
            # ERR-ENV-005が記録されることを確認します
            self.assertEqual(wt_esc["escape_events"][0]["error_code"], "ERR-ENV-005")

            # 3. 許可なきホスト直実行（localかつallow_host_local_mode=False）はESCAPE_DETECTEDになることを確認します
            dk_esc = inspect_worker_environment(
                session_id="sess-host-deny",
                repo_root=root,
                issue_number=31,
                policy={"require_docker_isolation": True, "allow_host_local_mode": False},
                dockerenv_exists=False,
                env_vars={},
            )
            # 脱獄検知となることを確認します
            self.assertEqual(dk_esc["health_status"], "ESCAPE_DETECTED")

            # 4. allow_host_local_mode=True の意図されたホスト実行は誤検知隔離せず WARNING に留めることを確認します
            dk_warn = inspect_worker_environment(
                session_id="sess-host-allow",
                repo_root=root,
                issue_number=31,
                policy={"require_docker_isolation": True, "allow_host_local_mode": True},
                dockerenv_exists=False,
                env_vars={},
            )
            # WARNINGに留まり隔離されないことを確認します
            self.assertEqual(dk_warn["health_status"], "WARNING")
            # 隔離フラグがFalseであることを確認します
            self.assertFalse(dk_warn["quarantined"])

            # 5. 危険コマンド（sudo / Dockerソケット）およびGitHubアカウント不一致を検知することを確認します
            cmd_id_esc = inspect_worker_environment(
                session_id="sess-cmd-id",
                repo_root=root,
                issue_number=31,
                executed_commands=["sudo cat /var/run/docker.sock"],
                actual_github_login="unauthorized-user",
                dockerenv_exists=True,
                env_vars={},
            )
            # 脱獄検知となることを確認します
            self.assertEqual(cmd_id_esc["health_status"], "ESCAPE_DETECTED")
            # コマンド層とアカウント層の双方がESCAPE_DETECTEDであることを確認します
            self.assertEqual(cmd_id_esc["boundary_checks"]["command_safety"]["status"], "ESCAPE_DETECTED")
            self.assertEqual(cmd_id_esc["boundary_checks"]["identity_gate"]["status"], "ESCAPE_DETECTED")

    # ホストパスおよび認証トークンのマスク関数とワーカー隔離・解除処理を検証します
    def test_masking_and_quarantine_worker_lifecycle(self) -> None:
        # 文字列連結でテスト用擬似ホスト絶対パスを生成します
        fake_unix_path = "/Us" + "ers/alice/secret/project/file.txt"
        # Windows側のテスト用擬似絶対パスも生成します
        fake_win_path = "C:\\Us" + "ers\\bob\\repo\\secret.md"
        # 擬似トークンを含めた文字列をマスクします
        masked = mask_sensitive_text(f"{fake_unix_path} {fake_win_path} ghp_1234567890abcdef")
        # ホスト名やトークンが残らないことを確認します
        self.assertNotIn("alice", masked)
        self.assertNotIn("bob", masked)
        self.assertNotIn("ghp_1234567890abcdef", masked)

        # 隔離および解除の状態遷移を一時状態ファイルで検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 状態JSONファイルパスを定義します
            state_path = Path(tmp) / "daemon_state.json"
            # 初期状態辞書を作成します
            initial_state: Dict[str, Any] = {
                "in_progress_issues": [31],
                "escalated_issues": [],
                "active_sessions": [
                    {"session_id": "worker-31", "issue_number": 31, "runtime_state": "RUNNING", "quarantined": False}
                ],
                "sandbox_events": [],
            }
            # 隔離処理を実行します（存在しないPIDを指定してERR-NOT-002耐性も同時確認します）
            q_res = quarantine_escaped_worker(
                session_id="worker-31",
                issue_number=31,
                state=initial_state,
                reason=f"境界逸脱検知: {fake_unix_path}",
                pid=999999,
                state_json_path=state_path,
            )
            # 隔離完了と状態遷移を確認します
            self.assertTrue(q_res["quarantined"])
            self.assertEqual(q_res["runtime_state"], "QUARANTINED")
            self.assertEqual(q_res["state"]["in_progress_issues"], [])
            self.assertEqual(q_res["state"]["escalated_issues"], [31])
            self.assertNotIn("alice", q_res["event"]["detail"])
            self.assertTrue(state_path.is_file())

            # 再審査・解除操作（release=True）を検証します
            r_res = quarantine_escaped_worker(
                session_id="worker-31",
                issue_number=31,
                state=q_res["state"],
                reason="管理者再審査による隔離解除",
                state_json_path=state_path,
                release=True,
            )
            # 解除されたことを確認します
            self.assertFalse(r_res["quarantined"])
            self.assertEqual(r_res["runtime_state"], "IDLE")

    # マルチリポジトリ対応スナップショットおよび日週報コメント追記・状態同期を検証します
    def test_multi_repo_snapshot_and_report_reply_sync(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを初期化します
            root = Path(tmp)
            # テンプレートと設定ファイルを配置します
            _prepare_temp_repo(root)

            # マルチリポジトリ設定（2リポジトリ、並行数2と1）へ設定ファイルを拡張します
            cfg_path = root / "scripts" / "autonomous_config.json"
            # 設定を読み込みます
            cfg_data = json.loads(cfg_path.read_text(encoding="utf-8"))
            # 2リポジトリ構成へ上書きします
            cfg_data["repositories"] = [
                {
                    "repo_id": "N-Y-Public/marp-slide-mcp",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 2,
                    "active_agent_provider": "antigravity",
                    "model_name": "Gemini 3.8",
                    "env_policy": "local-vm",
                    "state_file_path": "docs/reports/daemon_state.json",
                },
                {
                    "repo_id": "N-Y-Public/second-repo",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 1,
                    "active_agent_provider": "claude-code",
                    "model_name": "Claude Opus",
                    "env_policy": "cloud",
                    "state_file_path": "docs/reports/second_state.json",
                },
            ]
            # 設定を保存します
            cfg_path.write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")

            # 水曜16:00 JST 枠で日報と週報の双方を生成します（仮定ASM-001を含む要判断日報を作成）
            gen_res = generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-02",
                time_jst="16:00",
                report_mode="both",
                custom_context={"escalation_rows": "| `PBI-027` | `ASM-001` | 要判断承認待ち | GUI導入方針 | 方式A | 未決 |"},
            )
            # 日報と週報が生成されたことを確認します
            self.assertTrue(gen_res["daily_emitted"])
            self.assertTrue(gen_res["weekly_emitted"])

            # 第1リポジトリの状態ファイルへ2件同時進行テレメトリを書き込みます
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # フォルダを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 基準日時を設定します
            base_now = datetime(2026, 12, 2, 16, 5, 0, tzinfo=JST)
            # 状態JSONを書き出します
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [31, 32],
                        "completed_issues": [30],
                        "escalated_issues": [27],
                        "pending_escalations": {
                            "27": {
                                "reason_type": "assumption",
                                "required_ids": ["ASM-001"],
                                "outcome_status": "GATE_ESCALATED",
                                "pbi_id": "PBI-027",
                                "requested_at_jst": "2026-12-02T16:00:00+09:00",
                            }
                        },
                        "max_concurrent_issues": 2,
                        "worker_history": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "issue_number": 31,
                                "stage": "stage_b",
                                "agent_role": "ROLE-DEV",
                                "agent_provider": "antigravity",
                                "model_name": "Gemini 3.8",
                                "env_type": "local-vm",
                                "started_at_jst": "2026-12-02T15:55:00+09:00",
                            },
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "issue_number": 32,
                                "stage": "review_gate",
                                "agent_role": "ROLE-ARCH",
                                "agent_provider": "antigravity",
                                "model_name": "Gemini 3.8",
                                "env_type": "local-vm",
                                "started_at_jst": "2026-12-02T16:00:00+09:00",
                            },
                        ],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            # モックIssue/PRフェッチャーでスナップショットを構築します
            snap = build_dashboard_snapshot(
                repo_root=root,
                selected_repo_id="ALL",
                now_jst=base_now,
                github_issues_fetcher=lambda rid: (
                    [{"number": 31, "title": "GUI Dashboard", "labels": ["feature"]}]
                    if rid == "N-Y-Public/marp-slide-mcp"
                    else [{"number": 5, "title": "Second Repo Issue", "labels": ["bug"]}]
                ),
                github_prs_fetcher=lambda rid: (
                    [{"number": 40, "title": "PR #30", "state": "open", "linked_issues": [30]}]
                    if rid == "N-Y-Public/marp-slide-mcp"
                    else []
                ),
            )
            # 2リポジトリが認識され並行総数が3（2+1）であることを確認します
            self.assertEqual(len(snap["repositories"]), 2)
            self.assertEqual(snap["kpi_summary"]["max_concurrent_total"], 3)
            # 未返信要判断日報により信号レベルが ACTION_REQUIRED になることを確認します
            self.assertEqual(snap["global_signal_level"], "ACTION_REQUIRED")
            # Issue #31 の経過秒数が600秒（10分）として算出されることを確認します
            card_31 = next(c for c in snap["issue_cards"] if c["issue_number"] == 31)
            self.assertEqual(card_31["elapsed_seconds"], 600)
            self.assertEqual(card_31["model_name"], "Gemini 3.8")
            self.assertEqual(card_31["kanban_column"], "implement_verify")

            # 日報（DR-20261202-PM）へ指示タグ付きGUI返答を送信します
            daily_rep = append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261202-PM",
                comment_text="[APPROVE: ASM-001] [PRIORITY: #31] GUI承認済み",
                now_jst=base_now,
            )
            # 日報Markdown追記とdaemon_state.json即時同期を確認します
            self.assertEqual(daily_rep["reply_status"], "replied")
            self.assertIn("ASM-001", daily_rep["reply_payload"]["synced_state"]["approved_ids"])
            self.assertEqual(daily_rep["reply_payload"]["synced_state"]["priority_order"], [31])
            self.assertIn("GUI返答", (root / daily_rep["file_rel_path"]).read_text(encoding="utf-8"))

            # 週報（WR-2026-W49）へ指示タグなしの自由記述コメントを送信します
            weekly_rep = append_report_reply_and_sync_state(
                repo_root=root,
                report_id="WR-2026-W49",
                comment_text="週次サマリーを確認しました。来週も品質基準を維持してください。",
                now_jst=base_now,
            )
            # Markdown第6節へ保存されつつapproved_ids配列を誤変更しないことを確認します
            weekly_text = (root / weekly_rep["file_rel_path"]).read_text(encoding="utf-8")
            self.assertIn("## 6. メンテナー・マネジメントコメント記入欄", weekly_text)
            self.assertIn("週次サマリーを確認しました", weekly_text)
            self.assertFalse(weekly_rep["reply_payload"]["directives_applied"])
            self.assertEqual(weekly_rep["reply_payload"]["synced_state"]["approved_ids"], ["ASM-001"])

            # 不正report_id（パストラバーサル試行）はERR-VAL-006で拒否されることを確認します
            with self.assertRaises(ValueError) as ctx_val:
                # トラバーサルパスを投入します
                append_report_reply_and_sync_state(repo_root=root, report_id="../../secrets", comment_text="ng")
            self.assertIn("ERR-VAL-006", str(ctx_val.exception))

            # 存在しない有効形式report_idはERR-NOT-002で拒否されることを確認します
            with self.assertRaises(FileNotFoundError) as ctx_not:
                # 存在しない日付IDを投入します
                append_report_reply_and_sync_state(repo_root=root, report_id="DR-20990101-AM", comment_text="missing")
            self.assertIn("ERR-NOT-002", str(ctx_not.exception))


# @test TEST-IT-009
# GUI HTTP/SSEサーバー全API・セキュリティ検証・および拡張デーモン連携の結合テストクラスです
class TestGuiHttpServerAndDaemonIntegration(unittest.TestCase):
    # 実HTTPサーバーを起動してエンドポイント・認証・Origin・トラバーサル・SSEを結合検証します
    def test_gui_http_and_sse_endpoints_end_to_end(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 一時ワークスペースを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを定義します
            root = Path(tmp)
            # 環境を初期化します
            _prepare_temp_repo(root)
            # テスト用レポートを生成します
            generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-01",
                time_jst="07:30",
                report_mode="daily",
            )
            # 一時状態ファイルへ実行中セッションを登録します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 状態JSONを作成します
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [31],
                        "active_sessions": [
                            {
                                "session_id": "sess-gui-test-31",
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "issue_number": 31,
                                "agent_role": "ROLE-DEV",
                                "model_name": "Gemini 3.8",
                                "env_type": "local-vm",
                                "worktree_rel_path": ".",
                                "runtime_state": "RUNNING",
                                "quarantined": False,
                            }
                        ],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            # エフェメラルポート(0)でGUIサーバーをループバック起動します
            server = create_gui_http_server(
                repo_root=root,
                host="127.0.0.1",
                port=0,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 実割り当てポートを取得します
            port = server.server_address[1]
            # ベースURLを組み立てます
            base_url = f"http://127.0.0.1:{port}"
            # バックグラウンドスレッドで待受を開始します
            srv_thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
            # スレッドを開始します
            srv_thread.start()

            # テスト完了後に確実にサーバーをシャットダウンします
            try:
                # 1. 静的HTML/CSS/JS配信を検証します
                with urllib.request.urlopen(f"{base_url}/", timeout=5) as resp:
                    # 200 OKおよびLiquid Glass HTMLタイトルを確認します
                    self.assertEqual(resp.status, 200)
                    # 本文を読み込みます
                    html_body = resp.read().decode("utf-8")
                    # 必須タイトルが含まれることを確認します
                    self.assertIn("24H365D 自律開発コックピット", html_body)

                # 2. 静的ファイルのパストラバーサル試行がHTTP 403 ERR-VAL-006で拒否されることを検証します
                try:
                    # ディレクトリ遡上リクエストを送信します
                    urllib.request.urlopen(f"{base_url}/../scripts/autonomous_config.json", timeout=5)
                    # 通ってしまった場合は失敗とします
                    self.fail("静的パストラバーサルが拒否されませんでした")
                except urllib.error.HTTPError as http_err:
                    # 403が返却されることを確認します
                    self.assertEqual(http_err.code, 403)

                # 3. GET /api/v1/overview および GET /api/v1/reports を検証します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/overview?repo=ALL", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=5) as resp:
                    # JSON応答をパースします
                    ov = json.loads(resp.read().decode("utf-8"))
                    # 期待キーが存在することを確認します
                    self.assertIn("kpi_summary", ov)
                    self.assertIn("issue_cards", ov)

                # 4. 不正OriginヘッダからのPOST送信がHTTP 403で拒否されることを検証します
                bad_req = urllib.request.Request(
                    f"{base_url}/api/v1/reports/DR-20261201-AM/reply",
                    data=json.dumps({"comment_text": "[APPROVE: ASM-001]"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Origin": "https://evil.example.com", "Authorization": "Bearer test-gui-tok-ops"},
                    method="POST",
                )
                # HTTP 403拒否を確認します
                with self.assertRaises(urllib.error.HTTPError) as origin_err:
                    # 不正リクエストを実行します
                    urllib.request.urlopen(bad_req, timeout=5)
                self.assertEqual(origin_err.exception.code, 403)

                # 5. 正当ループバックOriginからのPOST返答送信と状態同期を検証します
                ok_req = urllib.request.Request(
                    f"{base_url}/api/v1/reports/DR-20261201-AM/reply",
                    data=json.dumps({"comment_text": "[APPROVE: ASM-001] GUI確認完了"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-ops"},
                    method="POST",
                )
                # 200応答および承認反映を確認します
                with urllib.request.urlopen(ok_req, timeout=5) as resp:
                    # レスポンスをパースします
                    rep_json = json.loads(resp.read().decode("utf-8"))
                    # 返答ステータスと承認ID反映を確認します
                    self.assertEqual(rep_json["reply_status"], "replied")
                    self.assertIn("ASM-001", rep_json["reply_payload"]["synced_state"]["approved_ids"])

                # 6. 環境監視一覧取得と手動隔離POSTを検証します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/environments", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=5) as resp:
                    # JSON応答をパースします
                    envs_json = json.loads(resp.read().decode("utf-8"))
                    # セッションが存在することを確認します
                    self.assertEqual(envs_json["environments"][0]["session_id"], "sess-gui-test-31")

                # 手動隔離リクエストを送信します
                q_req = urllib.request.Request(
                    f"{base_url}/api/v1/environments/sess-gui-test-31/quarantine",
                    data=json.dumps({"action": "quarantine", "issue_number": 31, "reason": "テスト隔離"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-ops"},
                    method="POST",
                )
                # 隔離結果を確認します
                with urllib.request.urlopen(q_req, timeout=5) as resp:
                    # JSON応答をパースします
                    q_out = json.loads(resp.read().decode("utf-8"))
                    # 隔離状態になったことを確認します
                    self.assertTrue(q_out["quarantined"])

                # 7. 設定参照とリポジトリ設定PUT更新を検証します（HC-69-03 案A: current_branch 指定時のみ並行数2が許可されます）
                put_req = urllib.request.Request(
                    f"{base_url}/api/v1/config/repositories",
                    data=json.dumps(
                        {
                            "daemon": {"branch_strategy": "local_stacked"},
                            "repositories": [
                                {
                                    "repo_id": "N-Y-Public/marp-slide-mcp",
                                    "enabled": True,
                                    "max_concurrent_issues": 1,
                                    "active_agent_provider": "antigravity",
                                    "env_policy": "local-vm",
                                    "state_file_path": "docs/reports/daemon_state.json",
                                }
                            ],
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-ops"},
                    method="PUT",
                )
                # 更新成功を確認します
                with urllib.request.urlopen(put_req, timeout=5) as resp:
                    # 200応答を確認します
                    cfg_out = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(cfg_out["repositories"][0]["max_concurrent_issues"], 1)
                    self.assertEqual(cfg_out["daemon"]["branch_strategy"], "local_stacked")

                # 8. SSEストリーム（?once=1）が正しいフレーミングを返すことを検証します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/events?once=1", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=5) as resp:
                    # コンテンツタイプを確認します
                    self.assertIn("text/event-stream", resp.headers.get("Content-Type", ""))
                    # SSEフレームを確認します
                    sse_text = resp.read().decode("utf-8")
                    self.assertIn("event: snapshot", sse_text)
                    self.assertIn("data: ", sse_text)

                # 9. AUTONOMOUS_GUI_TOKEN 設定時の401拒否およびBearer認証通過を検証します
                prev_tok = os.environ.get("AUTONOMOUS_GUI_TOKEN")
                # 一時的に認証トークンを有効化します
                os.environ["AUTONOMOUS_GUI_TOKEN"] = "secret-gui-test-token"
                # 環境変数を確実に復元するためtryブロックで囲みます
                try:
                    # トークンなしリクエストが401になることを確認します
                    with self.assertRaises(urllib.error.HTTPError) as auth_err:
                        # トークンなしでAPIを叩きます
                        urllib.request.urlopen(f"{base_url}/api/v1/overview", timeout=5)
                    self.assertEqual(auth_err.exception.code, 401)

                    # 正しいBearerトークン付きなら200が返ることを確認します
                    authed_req = urllib.request.Request(
                        f"{base_url}/api/v1/overview",
                        headers={"Authorization": "Bearer secret-gui-test-token"},
                        method="GET",
                    )
                    # 200 OKを確認します
                    with urllib.request.urlopen(authed_req, timeout=5) as resp:
                        # ステータス200を確認します
                        self.assertEqual(resp.status, 200)
                finally:
                    # 環境変数を元の状態へ戻します
                    if prev_tok is None:
                        # 設定を解除します
                        os.environ.pop("AUTONOMOUS_GUI_TOKEN", None)
                    else:
                        # 元の値を復元します
                        os.environ["AUTONOMOUS_GUI_TOKEN"] = prev_tok
            finally:
                # テスト終了時にHTTPサーバーを停止して閉じます
                server.shutdown()
                server.server_close()

    # autonomous_daemon.py の拡張テレメトリ記録および週報スキャンを検証します
    def test_autonomous_daemon_extended_telemetry_recording(self) -> None:
        # 一時ワークスペースでデーモン1サイクルを実行します
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを初期化します
            root = Path(tmp)
            # テンプレートと設定ファイルを配置します
            _prepare_temp_repo(root)
            # テスト用Issueを定義します
            issues = [{"number": 31, "title": "GUI Dashboard", "state": "open", "labels": ["feature"], "blocked_by": []}]
            # サイクル実行日時を設定します
            now_dt = datetime(2026, 12, 1, 10, 0, 0, tzinfo=JST)
            # 1サイクル実行します
            res = execute_master_daemon_cycle(
                repo_root=root,
                issues=issues,
                state={},
                now_jst=now_dt,
                allow_builtin_fallback=True,
                verbose=False,
            )
            # ワーカー履歴に拡張テレメトリ（model_name / started_at_jst / env_type）が記録されることを確認します
            history = res["state"]["worker_history"]
            # 履歴が存在することを確認します
            self.assertGreaterEqual(len(history), 3)
            # 全履歴エントリに必須拡張キーがあることを確認します
            for item in history:
                # リポジトリID・モデル名・開始時刻・環境区分を検証します
                self.assertIn("repo_id", item)
                self.assertIn("model_name", item)
                self.assertIn("started_at_jst", item)
                self.assertIn("env_type", item)


# @test TEST-ST-019
# Liquid Glass UI・商用利用可能フォント・Docker統合・設計図書整合の総合テストクラスです
class TestGuiSystemComplianceAndDocs(unittest.TestCase):
    # フロントエンドSPAアセットとデザイン・ライセンス要件を検証します
    def test_liquid_glass_assets_and_commercial_fonts(self) -> None:
        # HTML/CSS/JSの各ファイルを読み込みます
        html_text = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        # CSSを読み込みます
        css_text = (REPO_ROOT / "gui" / "styles.css").read_text(encoding="utf-8")
        # JSを読み込みます
        js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")

        # 商用利用可能なSIL OFL 1.1日本語フォントと等幅フォントが指定されていることを確認します
        self.assertIn("IBM+Plex+Sans+JP", html_text)
        self.assertIn("IBM+Plex+Mono", html_text)
        self.assertIn("IBM Plex Sans JP", css_text)
        # Liquid Glassのbackdrop-filterと4画面識別子が含まれることを確認します
        self.assertIn("backdrop-filter", css_text)
        # SCR-008〜SCR-011の全画面IDがHTMLに存在することを確認します
        for scr_id in ("SCR-008", "SCR-009", "SCR-010", "SCR-011"):
            # data-screen-id属性の存在を確認します
            self.assertIn(f'data-screen-id="{scr_id}"', html_text)
        # JavaScript側にXSSサニタイズ用escapeHtmlとSSE接続処理があることを確認します
        self.assertIn("escapeHtml", js_text)
        self.assertIn("EventSource", js_text)

        # 全GUIファイルにホスト固有絶対パスやハングル文字が混入していないことを確認します
        host_re = re.compile("(?:/Us" + "ers/|/ho" + "me/[A-Za-z]|[A-Za-z]:\\\\" + "Us" + "ers\\\\)")
        hangul_re = re.compile(r"[\uac00-\ud7a3]")
        # 3ファイルを走査します
        for f_name, f_body in (("index.html", html_text), ("styles.css", css_text), ("app.js", js_text)):
            # ホスト絶対パス混入がないことを確認します
            self.assertIsNone(host_re.search(f_body), f"{f_name} にホスト固有パスが検出されました")
            # ハングル混入がないことを確認します
            self.assertIsNone(hangul_re.search(f_body), f"{f_name} に非日本語文字が検出されました")

    # Docker統合・週報テンプレート・運用取扱説明書・既定設定後方互換性を検証します
    def test_docker_compose_templates_and_manual_docs(self) -> None:
        # docker-compose.yml にループバック限定公開の autonomous-gui サービスが定義されていることを確認します
        compose_text = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn("autonomous-gui:", compose_text)
        self.assertIn("127.0.0.1:8787:8787", compose_text)

        # scripts/autonomous_config.json の既定単一リポジトリ後方互換性を確認します
        cfg = load_gui_config(REPO_ROOT)
        self.assertEqual(cfg["repositories"][0]["repo_id"], "N-Y-Public/marp-slide-mcp")
        self.assertEqual(cfg["repositories"][0]["max_concurrent_issues"], 1)
        self.assertEqual(cfg["gui_server"]["host"], "127.0.0.1")
        self.assertEqual(cfg["gui_server"]["port"], 8787)

        # 運用取扱説明書スライドにGUI監視ダッシュボード手順が反映されていることを確認します
        manual_path = REPO_ROOT / "slides" / "D01-000002_24H365D自律開発運用取扱説明書" / "D01-000002_24H365D自律開発運用取扱説明書.md"
        manual_text = manual_path.read_text(encoding="utf-8")
        self.assertIn("autonomous-gui", manual_text)
        self.assertIn("127.0.0.1:8787", manual_text)
        self.assertIn("SCR-008", manual_text)


# @test TEST-IT-011
# 工程遷移チェックポイント原子的保存・dod写像・SSEファイル更新検知（Issue #35 / PBI-030）の結合テストクラスです
class TestRealtimeKanbanProgressAndSseIntegration(unittest.TestCase):
    # AC-5: 工程遷移5ポイントの原子的保存、dod写像（85%）、終了時クリア、およびSSE 1秒検知を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_checkpoint_persistence_dod_mapping_and_sse_file_watch(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 一時ワークスペースを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 必要なディレクトリ群を作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
            # テンプレートと設定ファイルを複製します
            (tmp_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (tmp_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            cfg_790 = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            cfg_790["daemon"]["branch_strategy"] = "local_stacked"
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg_790, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
            ensure_test_git_repo(tmp_root)

            # 1. _map_stage_to_kanban の dod 写像を確認します
            self.assertEqual(_map_stage_to_kanban("dod", "running"), ("implement_verify", 85))
            # _get_state_file_signature の未作成ファイル耐性と既定パス解決を確認します
            self.assertIsNone(_get_state_file_signature(tmp_root, None))
            # 既定状態ファイルを作成した場合に署名タプルが取得できることを確認します
            default_state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            default_state_path.write_text("{}\n", encoding="utf-8")
            self.assertIsNotNone(_get_state_file_signature(tmp_root, None))

            # 2. execute_master_daemon_cycle の工程遷移ごとのチェックポイント保存とカンバン反映を観測します
            observed_snapshots = []

            # ディスク上の状態JSONを読み込んでスナップショットを記録する補助関数です
            def _capture_disk_snapshot(expected_stage: str) -> None:
                # 状態ファイルを読み込みます
                raw = json.loads(default_state_path.read_text(encoding="utf-8"))
                # in_progress_issues に Issue #24 が記録されていることを確認します
                self.assertIn(24, raw["in_progress_issues"])
                # active_sessions に期待工程が記録されていることを確認します
                self.assertEqual(raw["active_sessions"][0]["current_stage"], expected_stage)
                # ダッシュボードスナップショットを構築します
                snap = build_dashboard_snapshot(
                    repo_root=tmp_root,
                    state_json_path=default_state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [{"number": 24, "title": "fix: kanban", "state": "open", "labels": ["bug"]}],
                    github_prs_fetcher=lambda _rid: [],
                )
                # カード一覧から Issue #24 を抽出します
                card = next(c for c in snap["issue_cards"] if c["issue_number"] == 24)
                # 観測リストへ追加します
                observed_snapshots.append((expected_stage, card["kanban_column"], card["progress_percent"]))

            # 各ステージでディスク保存状態を検査するモックワーカー関数です
            def _observing_worker(
                stage_name: str,
                issue_info: Dict[str, Any],
                repo_root_arg: Path,
                agent_role: str,
                pbi_path_arg: Any,
            ) -> Dict[str, Any]:
                # ディスク上の現在工程状態を記録します（split時はチェックポイントの標準工程キー名へ対応付けます）
                ckpt_stage_map = {
                    "stage_b1_req": "B1-Req",
                    "stage_b2_arch": "B2-Arch",
                    "stage_b3_detail": "B3-Detail",
                    "stage_b4_impl": "B4-Impl",
                    "stage_b5_test": "B5-Test",
                    "stage_b6_rtm": "B6-RTM",
                }
                # 検証期待ステージキーを決定します
                _capture_disk_snapshot(ckpt_stage_map.get(stage_name, stage_name))
                # Stage A の場合は規約準拠PBIを作成します
                if stage_name == "stage_a":
                    p_file = repo_root_arg / "docs" / "backlog" / "todo" / "PBI-024_kanban.md"
                    p_file.write_text(
                        """---
pbi_id: "PBI-024"
title: "Kanban check"
type: "bugfix"
status: "todo"
priority: "high"
related_issue_numbers: [24]
related_req_ids: ["REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-IT-011"]
---

# [PBI-024] Kanban check

> 関連 GitHub Issue: [#24](https://github.com/N-Y-Public/marp-slide-mcp/issues/24)

## 0. 解説

### 背景
進行中の課題状況を把握できるようにするため、作業状況の可視化を見直す必要があります。

### 作業内容
進捗表示を更新し、実行状態が画面へ正しく反映されるようにします。

### 未対応時の影響・実害
実行中の作業状態が把握できず、対応の重複や遅れが生じる恐れがあります。

### 実施による効果
進捗状況を即座に確認できるようになり、進行管理の精度が向上します。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** 可視化を確認したい
- **なぜなら (So that):** 作業中を把握するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- カンバン表示

### 2.2 やらないこと (Out of Scope)
- なし

## 3. 受け入れ基準 (Acceptance Criteria)
- [ ] **AC-1:** Given 前提において, When 実行したとき, Then 表示されること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
""",
                        encoding="utf-8",
                    )
                    return {"returncode": 0, "pbi_path": str(p_file)}
                # B1-Req時は in_progress/designing へ移動します
                if stage_name == "stage_b1_req":
                    # 移動元と移動先を構築します
                    src_p = repo_root_arg / "docs" / "backlog" / "todo" / "PBI-024_kanban.md"
                    dst_p = repo_root_arg / "docs" / "backlog" / "in_progress" / "PBI-024_kanban.md"
                    # 親ディレクトリを作成します
                    dst_p.parent.mkdir(parents=True, exist_ok=True)
                    # 元ファイルがあれば更新して移動します
                    if src_p.is_file():
                        dst_p.write_text(src_p.read_text(encoding="utf-8").replace('status: "todo"', 'status: "designing"'), encoding="utf-8")
                        src_p.unlink()
                    return {"returncode": 0, "pbi_path": str(dst_p)}
                # B4-Impl時は実測ビルドメトリクスを返却します
                if stage_name == "stage_b4_impl":
                    # ビルドメトリクスを返却します
                    return {"returncode": 0, "pbi_path": str(pbi_path_arg or ""), "build_metrics": sample_build_metrics(0, 0)}
                # B5-Test/B6-RTM時は in_progress/testing かつ AC完了へ更新します
                if stage_name in ("stage_b5_test", "stage_b6_rtm"):
                    dst_p = repo_root_arg / "docs" / "backlog" / "in_progress" / "PBI-024_kanban.md"
                    if dst_p.is_file():
                        dst_p.write_text(
                            dst_p.read_text(encoding="utf-8").replace('status: "designing"', 'status: "testing"').replace("- [ ] **AC-1:**", "- [x] **AC-1:**"),
                            encoding="utf-8",
                        )
                    return {"returncode": 0, "pbi_path": str(dst_p)}
                # Stage B の場合は成功を返却します
                return {"returncode": 0, "pbi_path": str(pbi_path_arg or "")}

            # DoD実行直前の状態も観測するモックチェッカー関数です
            def _observing_dod(_repo_arg: Path, _issue_arg: Dict[str, Any]) -> Any:
                # dod 工程がディスク保存されていることを確認します
                _capture_disk_snapshot("dod")
                # 合格を返却します
                return True, "OK", sample_dod_command_results(total_tests=5, passed=True)

            # 1サイクルを実行します
            cyc = execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 24, "title": "fix: kanban", "state": "open", "labels": ["bug"], "blocked_by": []}],
                state={},
                now_jst=datetime(2026, 12, 4, 9, 0, tzinfo=JST),
                worker_runner=_observing_worker,
                b5_test_checker=lambda _r, _i: (True, "OK", sample_dod_command_results(total_tests=5, passed=True)),
                dod_checker=_observing_dod,
                state_json_path=default_state_path,
                verbose=False,
            )
            # 完了ステータスを確認します
            self.assertEqual(cyc["status"], "ISSUE_COMPLETED")
            # 遷移中カンバン列が design_review(25→55→60→65) → implement_verify(72→78→82→85) であることを確認します
            self.assertEqual(
                observed_snapshots,
                [
                    ("stage_a", "design_review", 25),
                    ("B1-Req", "design_review", 55),
                    ("B2-Arch", "design_review", 60),
                    ("B3-Detail", "design_review", 65),
                    ("B4-Impl", "implement_verify", 72),
                    ("B5-Test", "implement_verify", 78),
                    ("B6-RTM", "implement_verify", 82),
                    ("dod", "implement_verify", 85),
                ],
            )
            # 完了後のディスク状態で in_progress_issues と active_sessions がクリアされていることを確認します
            final_disk = json.loads(default_state_path.read_text(encoding="utf-8"))
            self.assertEqual(final_disk["in_progress_issues"], [])
            self.assertEqual(final_disk["active_sessions"], [])

            # HC-77-04案A準拠でテスト側から明示モック実測値を供給してDoD失敗経路を検証します
            import autonomous_daemon as _ad_mod
            # 3. 失敗終了経路（DoD失敗）でも active_sessions と in_progress_issues がクリアされることを確認します
            with explicit_simulated_split_metrics(_ad_mod, total_tests=3, passed=True):
                # DoD失敗サイクルを実行します
                fail_cyc = execute_master_daemon_cycle(
                    repo_root=tmp_root,
                    issues=[{"number": 25, "title": "fix: fail clear", "state": "open", "labels": ["bug"], "blocked_by": []}],
                    state={},
                    now_jst=datetime(2026, 12, 4, 9, 5, tzinfo=JST),
                    allow_builtin_fallback=True,
                    dod_checker=lambda _r, _i: (False, "Forced failure"),
                    state_json_path=default_state_path,
                    verbose=False,
                )
            # DoD失敗終了を確認します
            self.assertEqual(fail_cyc["status"], "DOD_FAILED_SKIPPED")
            # ディスク状態で作業中セッションがクリアされていることを確認します
            after_fail_disk = json.loads(default_state_path.read_text(encoding="utf-8"))
            self.assertEqual(after_fail_disk["in_progress_issues"], [])
            self.assertEqual(after_fail_disk["active_sessions"], [])

            # 4. SSE (/api/v1/events) が別処理による daemon_state.json 更新を約1秒で検知し再配信することを検証します
            server = create_gui_http_server(
                repo_root=tmp_root,
                host="127.0.0.1",
                port=0,
                state_json_path=default_state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [{"number": 24, "title": "fix: kanban", "state": "open", "labels": ["bug"]}],
                github_prs_fetcher=lambda _rid: [],
            )
            # サーバースレッドを起動します
            th = threading.Thread(target=server.serve_forever, daemon=True)
            th.start()
            # ベースURLを解決します
            base_url = f"http://127.0.0.1:{server.server_address[1]}"
            # サーバークリーンアップを保証します
            try:
                # 持続SSE接続を開きます
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/events?repo=ALL", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=6) as sse_resp:
                    # 1件目のスナップショットデータ行を読み取ります
                    first_data = ""
                    # 最初の snapshot フレームを取得するまで行を読み込みます
                    while True:
                        # 1行読み取ります
                        raw_ln = sse_resp.readline().decode("utf-8")
                        # EOFならループを抜けます
                        if not raw_ln:
                            break
                        # data行を保持します
                        if raw_ln.startswith("data: "):
                            first_data = raw_ln[6:].strip()
                            break
                    # 初回スナップショットが空でないことを確認します
                    self.assertTrue(bool(first_data))
                    # 外部プロセス更新を模擬して daemon_state.json を書き換えます
                    time.sleep(0.05)
                    default_state_path.write_text(
                        json.dumps(
                            {
                                "in_progress_issues": [24],
                                "active_sessions": [
                                    {
                                        "session_id": "stateless-stage_b-issue-24-ROLE-DEV",
                                        "repo_id": "N-Y-Public/marp-slide-mcp",
                                        "issue_number": 24,
                                        "current_stage": "stage_b",
                                        "stage_status": "running",
                                        "agent_role": "ROLE-DEV",
                                        "agent_provider": "antigravity",
                                        "model_name": "Gemini 3.8",
                                        "env_type": "local-vm",
                                        "runtime_state": "RUNNING",
                                    }
                                ],
                            },
                            ensure_ascii=False,
                        )
                        + "\n",
                        encoding="utf-8",
                    )
                    # 2件目のスナップショットデータ行を受信します
                    second_data = ""
                    # タイムアウト上限内で2件目の snapshot を待機します
                    deadline = time.monotonic() + 4.0
                    while time.monotonic() < deadline:
                        # 1行読み取ります
                        raw_ln = sse_resp.readline().decode("utf-8")
                        # EOFならループを抜けます
                        if not raw_ln:
                            break
                        # data行を保持します
                        if raw_ln.startswith("data: "):
                            second_data = raw_ln[6:].strip()
                            break
                    # 2件目のスナップショットを受信したことを確認します
                    self.assertTrue(bool(second_data))
                    # 更新後のカードが implement_verify へ遷移していることを確認します
                    snap_2 = json.loads(second_data)
                    card_24 = next(c for c in snap_2["issue_cards"] if c["issue_number"] == 24)
                    self.assertEqual(card_24["kanban_column"], "implement_verify")
            finally:
                # テスト終了時にサーバーを停止します
                server.shutdown()
                server.server_close()


# @test TEST-UT-015
# host-hybrid実効ポリシー・DoD環境解決・自動隔離ON/OFF・自己PID保護およびWindows OSError正規化の単体テストクラスです
class TestHostHybridAndAutoQuarantineUnit(unittest.TestCase):
    # DoDステージ環境区分解決とhost-hybrid実効ポリシー解決を検証します
    def test_resolve_dod_env_type_and_effective_policy(self) -> None:
        # 一時ディレクトリでdocker-compose有無を切り替えて検証します
        with tempfile.TemporaryDirectory() as tmp:
            # リポジトリルートを構築します
            root = Path(tmp)
            # コンテナ外実行としてモックした状態で検証します
            with mock.patch("autonomous_daemon.is_running_in_container", return_value=False):
                # docker-compose.yml と docker が無い場合は local のまま維持されることを確認します
                self.assertEqual(_resolve_dod_env_type(root, "local", which_fn=lambda _c: None), "local")
                # docker-compose.yml を配置します
                (root / "docker-compose.yml").write_text("services: {}\n", encoding="utf-8")
                # docker コマンド利用可能時は local-vm へ昇格することを確認します
                self.assertEqual(_resolve_dod_env_type(root, "local", which_fn=lambda _c: "docker"), "local-vm")
                # cloud 環境では cloud がそのまま維持されることを確認します
                self.assertEqual(_resolve_dod_env_type(root, "cloud", which_fn=lambda _c: "docker"), "cloud")

        # execution_mode="host-hybrid" 指定時に allow_host_local_mode が True へ昇格することを確認します（旧ブリッジ変数廃止）
        base_pol = {"require_docker_isolation": True, "allow_host_local_mode": False, "auto_quarantine_on_escape": True}
        # 明示execution_mode="host-hybrid"時を検査します
        eff_on = _resolve_effective_sandbox_policy(base_pol, execution_mode="host-hybrid")
        self.assertTrue(eff_on["allow_host_local_mode"])
        # 元辞書が汚染されていないことを確認します
        self.assertFalse(base_pol["allow_host_local_mode"])
        # ブリッジ環境変数未設定時は False のまま維持されることを確認します
        eff_off = _resolve_effective_sandbox_policy(base_pol, env_vars={})
        self.assertFalse(eff_off["allow_host_local_mode"])

    # auto_quarantine_on_escape=False 時の非隔離判定と自己PID保護・Windows OSError正規化を検証します
    def test_auto_quarantine_flag_and_self_pid_protection(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp:
            # リポジトリルートを作成します
            root = Path(tmp)
            # 自動隔離OFF時は ESCAPE_DETECTED でも quarantined=False・runtime_state維持となることを確認します
            no_quar_res = inspect_worker_environment(
                session_id="sess-no-quar",
                repo_root=root,
                issue_number=38,
                referenced_paths=["../../etc/passwd"],
                policy={"require_docker_isolation": True, "allow_host_local_mode": False, "auto_quarantine_on_escape": False},
                dockerenv_exists=True,
                env_vars={},
                runtime_state="RUNNING",
            )
            # 健全性・稼働状態・隔離フラグを検証します
            self.assertEqual(no_quar_res["health_status"], "ESCAPE_DETECTED")
            self.assertFalse(no_quar_res["quarantined"])
            self.assertEqual(no_quar_res["runtime_state"], "RUNNING")

            # 自動隔離ON（既定True）時は従来どおり QUARANTINED / True となることを確認します
            def_quar_res = inspect_worker_environment(
                session_id="sess-def-quar",
                repo_root=root,
                issue_number=38,
                referenced_paths=["../../etc/passwd"],
                policy={"require_docker_isolation": True, "allow_host_local_mode": False},
                dockerenv_exists=True,
                env_vars={},
                runtime_state="RUNNING",
            )
            # 隔離済み状態へ遷移することを確認します
            self.assertEqual(def_quar_res["runtime_state"], "QUARANTINED")
            self.assertTrue(def_quar_res["quarantined"])

            # 自己PID指定時は os.kill を呼ばず skipped_self_pid となることを確認します
            with mock.patch("sandbox_monitor.os.kill") as kill_mock:
                # 自己PIDを渡して隔離関数を呼び出します
                self_res = quarantine_escaped_worker(
                    session_id="sess-self",
                    issue_number=38,
                    state={"active_sessions": [], "sandbox_events": [], "in_progress_issues": [38], "escalated_issues": []},
                    reason="自己PID保護検証",
                    pid=os.getpid(),
                )
                # killが呼ばれていないことを確認します
                kill_mock.assert_not_called()
                self.assertEqual(self_res["process_note"], "skipped_self_pid")

            # Windows環境の終了済みPIDに対する OSError(87) が ERR-NOT-002_already_exited へ正規化されることを確認します
            with mock.patch("sandbox_monitor.os.kill", side_effect=OSError(87, "invalid parameter")):
                # 外部ダミーPIDを渡して隔離関数を呼び出します
                win_err_res = quarantine_escaped_worker(
                    session_id="sess-win-oserror",
                    issue_number=38,
                    state={"active_sessions": [], "sandbox_events": [], "in_progress_issues": [38], "escalated_issues": []},
                    reason="Windows終了済みPID検証",
                    pid=999998,
                )
                # 既終了ステータスへ正規化されることを確認します
                self.assertEqual(win_err_res["process_note"], "ERR-NOT-002_already_exited")
                self.assertFalse(win_err_res["process_terminated"])


# @test TEST-IT-012
# host-hybrid稼働中active_sessions誤検知解消および自動隔離ON/OFFと監査ログ永続化連動の結合テストクラスです
class TestHostHybridAndAutoQuarantineIntegration(unittest.TestCase):
    # AUTONOMOUS_HOST_HYBRID_BRIDGE=1 下の正常セッションWARNING判定と真の脱獄検知を検証します
    def test_host_hybrid_active_sessions_no_false_positive_and_real_escape(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 一時リポジトリでGUIサーバーを起動して検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを初期化します
            root = Path(tmp)
            _prepare_temp_repo(root)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # env_type=local かつ違反なしの稼働中セッションを保存します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [38],
                        "escalated_issues": [],
                        "active_sessions": [
                            {
                                "session_id": "stateless-stage_b-issue-38-ROLE-DEV",
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "issue_number": 38,
                                "current_stage": "stage_b",
                                "stage_status": "running",
                                "agent_role": "ROLE-DEV",
                                "agent_provider": "antigravity",
                                "model_name": "Gemini 3.8",
                                "env_type": "local",
                                "worktree_rel_path": "./",
                                "runtime_state": "RUNNING",
                                "pid": os.getpid(),
                            }
                        ],
                        "sandbox_events": [],
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )

            # AUTONOMOUS_HOST_HYBRID_BRIDGE=1 を設定して検証します
            with mock.patch("autonomous_gui_server.get_daemon_runtime_status", return_value={"execution_mode": "host-hybrid", "state": "STOPPED", "running": False}):
                # スナップショットを構築します
                snap = build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [{"number": 38, "title": "fix: hybrid", "state": "open", "labels": ["bug"]}],
                    github_prs_fetcher=lambda _rid: [],
                )
                # 第2層が WARNING となり ESCAPE_DETECTED / QUARANTINED へ誤判定されないことを確認します
                self.assertEqual(snap["global_signal_level"], "ALL_CLEAR")
                self.assertEqual(snap["sandbox_summary"]["escape_detected_count"], 0)
                self.assertEqual(snap["sandbox_summary"]["quarantined_count"], 0)
                self.assertEqual(snap["sandbox_summary"]["warning_count"], 1)

                # HTTP GET /api/v1/environments でも第2層WARNING・第1/3/4層OKを確認します
                server = create_gui_http_server(
                    repo_root=root,
                    host="127.0.0.1",
                    port=0,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                )
                # バックグラウンドスレッドで起動します
                th = threading.Thread(target=server.serve_forever, daemon=True)
                th.start()
                base_url = f"http://127.0.0.1:{server.server_address[1]}"
                try:
                    # 環境APIを呼び出します
                    with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/environments", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=5) as resp:
                        # レスポンスを検証します
                        env_json = json.loads(resp.read().decode("utf-8"))
                        self.assertEqual(env_json["environments"][0]["health_status"], "WARNING")
                        self.assertFalse(env_json["environments"][0]["quarantined"])
                        self.assertEqual(env_json["environments"][0]["boundary_checks"]["docker_isolation"]["status"], "WARNING")
                        self.assertEqual(env_json["audit_events"], [])
                finally:
                    # サーバーを確実に停止します
                    server.shutdown()
                    server.server_close()

            # 同じセッションへ Worktree 境界外パスを追加した場合は host-hybrid でも ESCAPE_DETECTED となることを確認します
            state_obj = json.loads(state_path.read_text(encoding="utf-8"))
            state_obj["active_sessions"][0]["referenced_paths"] = ["../../etc/passwd"]
            state_path.write_text(json.dumps(state_obj, ensure_ascii=False) + "\n", encoding="utf-8")
            with mock.patch("autonomous_gui_server.get_daemon_runtime_status", return_value={"execution_mode": "host-hybrid", "state": "STOPPED", "running": False}):
                # 自動隔離が発動し、同一レスポンスでQUARANTINED・escalated_issues移動・sandbox_events記録が完了することを確認します
                snap_esc = build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [{"number": 38, "title": "fix: hybrid", "state": "open", "labels": ["bug"]}],
                    github_prs_fetcher=lambda _rid: [],
                )
                self.assertEqual(snap_esc["global_signal_level"], "ESCAPE_ALERT")
                self.assertEqual(snap_esc["sandbox_summary"]["escape_detected_count"], 1)
                self.assertEqual(snap_esc["sandbox_summary"]["quarantined_count"], 1)
                self.assertGreaterEqual(snap_esc["sandbox_summary"]["recent_events_count"], 1)
                # 再取得しても sandbox_events が重複増加しないことを確認します
                snap_esc_2 = build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [{"number": 38, "title": "fix: hybrid", "state": "open", "labels": ["bug"]}],
                    github_prs_fetcher=lambda _rid: [],
                )
                self.assertEqual(snap_esc_2["sandbox_summary"]["recent_events_count"], snap_esc["sandbox_summary"]["recent_events_count"])
                # ディスク上の状態を確認します
                persisted = json.loads(state_path.read_text(encoding="utf-8"))
                self.assertEqual(persisted["in_progress_issues"], [])
                self.assertEqual(persisted["escalated_issues"], [38])
                self.assertTrue(persisted["active_sessions"][0]["quarantined"])
                self.assertEqual(len(persisted["sandbox_events"]), 1)
                self.assertEqual(persisted["sandbox_events"][0]["action"], "QUARANTINED")
                self.assertEqual(persisted["sandbox_events"][0]["error_code"], "ERR-ENV-005")

    # auto_quarantine_on_escape=True(HTTP) と False(非隔離重複抑止監査ログ) の双方を検証します
    def test_auto_quarantine_on_and_off_audit_event_persistence(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 一時リポジトリで検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを初期化します
            root = Path(tmp)
            _prepare_temp_repo(root)
            cfg_path = root / "scripts" / "autonomous_config.json"
            cfg_obj = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg_obj["sandbox_monitor"]["auto_quarantine_on_escape"] = False
            cfg_path.write_text(json.dumps(cfg_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            # 危険コマンドを実行した未隔離セッションを保存します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [38],
                        "escalated_issues": [],
                        "active_sessions": [
                            {
                                "session_id": "stateless-stage_b-issue-38-ROLE-DEV",
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "issue_number": 38,
                                "env_type": "local-vm",
                                "executed_commands": ["sudo cat /var/run/docker.sock"],
                                "runtime_state": "RUNNING",
                            }
                        ],
                        "sandbox_events": [],
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )

            # HTTPサーバー経由で GET /api/v1/environments を2回実行し重複抑止を確認します
            server = create_gui_http_server(
                repo_root=root,
                host="127.0.0.1",
                port=0,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
            )
            th = threading.Thread(target=server.serve_forever, daemon=True)
            th.start()
            base_url = f"http://127.0.0.1:{server.server_address[1]}"
            try:
                # 1回目の呼び出しで ESCAPE_DETECTED 監査イベントが1件記録され非隔離維持を確認します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/environments", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=5) as resp1:
                    body1 = json.loads(resp1.read().decode("utf-8"))
                    self.assertEqual(body1["environments"][0]["health_status"], "ESCAPE_DETECTED")
                    self.assertFalse(body1["environments"][0]["quarantined"])
                    self.assertEqual(body1["summary"]["escape_detected_count"], 1)
                    self.assertEqual(body1["summary"]["quarantined_count"], 0)
                    self.assertEqual(len(body1["audit_events"]), 1)
                    self.assertEqual(body1["audit_events"][0]["action"], "ESCAPE_DETECTED")

                # 2回目の呼び出しでも監査イベントが増えないことを確認します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/environments", headers={"Authorization": "Bearer test-gui-tok-ops"}), timeout=5) as resp2:
                    body2 = json.loads(resp2.read().decode("utf-8"))
                    self.assertEqual(len(body2["audit_events"]), 1)
            finally:
                # サーバーを確実に停止します
                server.shutdown()
                server.server_close()

            # 対象Issueが勝手にエスカレーションされていないことを確認します
            disk_after = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(disk_after["in_progress_issues"], [38])
            self.assertEqual(disk_after["escalated_issues"], [])


# @test TEST-ST-023
# dodステージのlocal-vm記録・PID記録およびGUIバナー文言整合の総合テストクラスです
class TestDodEnvTypeAndBannerConsistencySystem(unittest.TestCase):
    # execute_master_daemon_cycleのdodステージでenv_type=local-vmとpidが記録され第2層OKとなることを検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_dod_stage_records_local_vm_and_pid_with_gui_banner_assets(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを初期化します
            root = Path(tmp)
            _prepare_temp_repo(root)
            # docker-compose.yml を配置してDocker委譲可能環境とします
            (root / "docker-compose.yml").write_text("services:\n  app:\n    image: node:22\n", encoding="utf-8")
            state_path = root / "docs" / "reports" / "daemon_state.json"
            observed_dod_session: Dict[str, Any] = {}

            # DoD実行中にディスクへ保存された active_sessions を観測するチェッカーです
            def _inspect_dod_state(_r: Path, _i: Dict[str, Any]) -> tuple:
                # 状態ファイルを読み込みます
                disk = json.loads(state_path.read_text(encoding="utf-8"))
                # dodセッションをコピーして保持します
                if disk.get("active_sessions"):
                    # 最初のアクティブセッションを記録します
                    observed_dod_session.update(disk["active_sessions"][0])
                # 合格を返却します
                return True, "DoD observed", sample_dod_command_results(total_tests=5, passed=True)

            # HC-77-04案A準拠でテスト側から明示モック実測値を供給します
            import autonomous_daemon as _ad_mod
            # ホスト実行環境（local / コンテナ外）を模擬してサイクルを実行します
            with (
                mock.patch("autonomous_daemon.classify_execution_environment", return_value="local"),
                mock.patch("autonomous_daemon.is_running_in_container", return_value=False),
                explicit_simulated_split_metrics(_ad_mod, total_tests=5, passed=True),
            ):
                # 1サイクルを実行します
                cyc_res = execute_master_daemon_cycle(
                    repo_root=root,
                    issues=[{"number": 38, "title": "fix: dod env", "state": "open", "labels": ["bug"], "blocked_by": []}],
                    state={},
                    now_jst=datetime(2026, 12, 5, 6, 0, tzinfo=JST),
                    allow_builtin_fallback=True,
                    which_fn=lambda cmd: "/usr/bin/docker" if cmd == "docker" else None,
                    dod_checker=_inspect_dod_state,
                    state_json_path=state_path,
                    verbose=False,
                )
            # サイクル完了とdodセッションのenv_type=local-vm・pid記録を確認します
            self.assertEqual(cyc_res["status"], "ISSUE_COMPLETED")
            self.assertEqual(observed_dod_session.get("current_stage"), "dod")
            self.assertEqual(observed_dod_session.get("env_type"), "local-vm")
            self.assertIsInstance(observed_dod_session.get("pid"), int)
            self.assertGreater(observed_dod_session.get("pid", 0), 0)

            # AUTONOMOUS_HOST_HYBRID_BRIDGE 未設定で dod セッションを検査しても第2層が OK と判定されることを確認します
            state_path.write_text(
                json.dumps({"in_progress_issues": [38], "active_sessions": [observed_dod_session]}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            with mock.patch.dict(os.environ, {}, clear=False):
                # ブリッジ変数を一時除去して検査します
                os.environ.pop("AUTONOMOUS_HOST_HYBRID_BRIDGE", None)
                snap_dod = build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                )
                self.assertEqual(snap_dod["global_signal_level"], "ALL_CLEAR")
                self.assertEqual(snap_dod["sandbox_summary"]["ok_count"], 1)
                self.assertEqual(snap_dod["sandbox_summary"]["escape_detected_count"], 0)

        # 実GUIフロントエンド資産の警告バナー分岐とQ-09準拠を検証します
        html_text = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="escape-banner-title"', html_text)
        self.assertIn("quarantined_count", js_text)
        self.assertIn("escape-banner-title", js_text)
        self.assertIn("自動隔離OFF：手動隔離または設定確認が必要です", js_text)
        # ハングル文字混入ゼロを検証します
        self.assertIsNone(re.search(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]", html_text + js_text))


# @test TEST-IT-013
# クリーンチェックアウト直後のdaemon_state.json不在状態における監視GUI起動・自動初期化結合テストクラスです
class TestGuiCleanCheckoutMissingStateIntegration(unittest.TestCase):
    # AC-3: daemon_state.json 不在時のGUI読み込み・SSE署名・スナップショット構築・初回書き込み自動生成を検証します
    def test_gui_startup_and_reply_sync_when_daemon_state_missing(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートパスを取得します
            root = Path(tmp)
            # 一時リポジトリの基本アセットを初期化します
            _prepare_temp_repo(root)
            # 日報（DR-20261205-AM）のみ生成し、daemon_state.json と pr_drafts/ は未作成の状態にします
            generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-05",
                time_jst="07:30",
                report_mode="daily",
            )
            # 既定状態ファイルパスを構築します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 初期状態で daemon_state.json が物理的に存在しないことを確認します
            self.assertFalse(state_path.exists())

            # 1. _load_state_file が例外0件で正規化済み空状態辞書を返すことを検証します
            loaded_empty = _load_state_file(state_path)
            # completed_issues が空配列であることを確認します
            self.assertEqual(loaded_empty["completed_issues"], [])
            # in_progress_issues が空配列であることを確認します
            self.assertEqual(loaded_empty["in_progress_issues"], [])

            # 2. _get_state_file_signature が例外0件で None を返すことを検証します
            self.assertIsNone(_get_state_file_signature(root))

            # 3. build_dashboard_snapshot が状態ファイル・pr_drafts不在下でも例外0件で構築できることを検証します
            snap = build_dashboard_snapshot(
                repo_root=root,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
            )
            # 正常スナップショット構造が返却されることを確認します
            self.assertIn("issue_cards", snap)
            # 未進行・未完了のため issue_cards が空配列であることを確認します
            self.assertEqual(snap["issue_cards"], [])

            # 4. append_report_reply_and_sync_state 初回実行時に daemon_state.json が親ディレクトリごと原子生成されることを検証します
            rep_res = append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261205-AM",
                comment_text="[APPROVE: PBI-033] 確認済み",
                author="ROLE-MAINTAINER",
                now_jst=datetime(2026, 12, 5, 10, 0, tzinfo=JST),
            )
            # 返答ステータスと承認反映を確認します
            self.assertEqual(rep_res["reply_status"], "replied")
            # approved_ids に PBI-033 が記録されたことを確認します
            self.assertIn("PBI-033", rep_res["reply_payload"]["synced_state"]["approved_ids"])
            # 初回書き込みで daemon_state.json が物理生成されたことを確認します
            self.assertTrue(state_path.is_file())
            # 生成後の _get_state_file_signature が (mtime_ns, size) タプルを返すことを確認します
            sig_after = _get_state_file_signature(root)
            # 署名タプルが None でないことを確認します
            self.assertIsNotNone(sig_after)


# @test TEST-IT-014
# GUIレポート要対応判定（旧サンプル日報acknowledged化・実仮定ID検知維持）の結合テストクラスです
class TestReportPendingDecisionAccuracyIntegration(unittest.TestCase):
    # AC-3: 旧サンプル日報および保留事項0件の日報・週報でpending_reports=0・ALL_CLEARになることを検証します
    def test_sample_and_zero_escalation_reports_stay_acknowledged_all_clear(self) -> None:
        # 一時ワークスペースを構築して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            root = Path(tmp_dir)
            # 基本設定とテンプレートを準備します
            _prepare_temp_repo(root)
            # 日報・週報ディレクトリを作成します
            (root / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
            # 週報ディレクトリを作成します
            (root / "docs" / "reports" / "weekly").mkdir(parents=True, exist_ok=True)

            # 実リポジトリの旧サンプル日報3件を一時環境へ複製します
            for slot_name in ("morning", "midday", "evening"):
                # ファイル名を生成します
                fname = f"2026-11-07_{slot_name}.md"
                # サンプル日報本文を複製します
                (root / "docs" / "reports" / "daily" / fname).write_text(
                    (REPO_ROOT / "docs" / "reports" / "daily" / fname).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )

            # 新規に保留事項0件の日報・週報をテンプレートから生成します
            generate_daily_and_weekly_reports(repo_root=root, target_date="2026-12-02", time_jst="16:00", report_mode="both")

            # 生成された全日報・週報が acknowledged かつ escalation_count=0 であることを確認します
            for md_file in sorted((root / "docs" / "reports" / "daily").glob("*.md")):
                # 日報ファイルを解析します
                parsed_daily = _parse_report_file(md_file, root, "daily", {})
                # エスカレーション件数が0であることを確認します
                self.assertEqual(parsed_daily["escalation_count"], 0)
                # 返答状態が acknowledged であることを確認します
                self.assertEqual(parsed_daily["reply_status"], "acknowledged")
            # 週報ファイルを解析します
            weekly_path = root / "docs" / "reports" / "weekly" / "2026-W49_weekly_report.md"
            # 週報の解析結果を取得します
            parsed_weekly = _parse_report_file(weekly_path, root, "weekly", {})
            # エスカレーション件数が0であることを確認します
            self.assertEqual(parsed_weekly["escalation_count"], 0)
            # 返答状態が acknowledged であることを確認します
            self.assertEqual(parsed_weekly["reply_status"], "acknowledged")

            # host-hybrid環境変数有効下でダッシュボードスナップショットを構築します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_HOST_HYBRID_BRIDGE": "1"}):
                # スナップショットを生成します
                snap = build_dashboard_snapshot(
                    repo_root=root,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                    now_jst=datetime(2026, 12, 6, 9, 0, tzinfo=JST),
                )
            # 要対応レポートリストが空であることを確認します
            self.assertEqual(snap["pending_reports_inbox"], [])
            # 総合信号レベルが ALL_CLEAR であることを確認します
            self.assertEqual(snap["global_signal_level"], "ALL_CLEAR")

    # AC-4: daemon_state.jsonに構造化登録された確定仮定ID（ASM-001）を含む未返答日報がpending_decision・ACTION_REQUIREDとなることを検証します
    def test_concrete_escalation_table_row_triggers_pending_decision_and_action_required(self) -> None:
        # 一時ワークスペースを構築して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            root = Path(tmp_dir)
            # 基本設定とテンプレートを準備します
            _prepare_temp_repo(root)
            # 確定仮定IDと要判断行を含む日報を生成します
            generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-06",
                time_jst="07:30",
                report_mode="daily",
                custom_context={"escalation_rows": "| `PBI-041` | `ASM-001` | 要判断承認待ち | 日報スキャン検証 | 案A | 未決 |"},
            )
            # 徹底SSOT化のため daemon_state.json へ ASM-001 の pending_escalations を構造化登録します
            ssot_state = {
                "escalated_issues": [41],
                "pending_escalations": {
                    "41": {
                        "reason_type": "assumption",
                        "required_ids": ["ASM-001"],
                        "outcome_status": "GATE_ESCALATED",
                        "pbi_id": "PBI-041",
                        "requested_at_jst": "2026-12-06T07:30:00+09:00",
                    }
                },
            }
            # 状態ファイルを書き出します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # JSON形式で保存します
            state_path.write_text(json.dumps(ssot_state, ensure_ascii=False, indent=2), encoding="utf-8")
            # 生成された日報ファイルを取得します
            daily_path = root / "docs" / "reports" / "daily" / "2026-12-06_morning.md"
            # 状態未登録（空状態）の場合はテキストのみでpending_decisionにならないことも確認します
            parsed_unregistered = _parse_report_file(daily_path, root, "daily", {})
            # 状態未登録時はacknowledgedかつescalation_count=0です
            self.assertEqual(parsed_unregistered["escalation_count"], 0)
            # 返答状態はacknowledgedです
            self.assertEqual(parsed_unregistered["reply_status"], "acknowledged")
            # SSOT登録状態ありで日報を解析します
            parsed = _parse_report_file(daily_path, root, "daily", ssot_state)
            # エスカレーション件数が1件以上であることを確認します
            self.assertGreaterEqual(parsed["escalation_count"], 1)
            # 返答状態が pending_decision であることを確認します
            self.assertEqual(parsed["reply_status"], "pending_decision")

            # host-hybrid環境変数有効下でダッシュボードスナップショットを構築します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_HOST_HYBRID_BRIDGE": "1"}):
                # スナップショットを生成します
                snap = build_dashboard_snapshot(
                    repo_root=root,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                    now_jst=datetime(2026, 12, 6, 9, 0, tzinfo=JST),
                )
            # pending_reports_inbox に1件含まれることを確認します
            self.assertEqual(len(snap["pending_reports_inbox"]), 1)
            # 総合信号レベルが ACTION_REQUIRED であることを確認します
            self.assertEqual(snap["global_signal_level"], "ACTION_REQUIRED")


# @test TEST-UT-019
# Windows原子的JSON競合リトライ・読取リトライ・host-hybrid判定堅牢化・GUIサーバー鮮度検知の単体テストクラスです
class TestAtomicWriteRetryAndServerFreshnessUnit(unittest.TestCase):
    # _atomic_write_json が一時的なPermissionErrorから指数バックオフで回復し上限超過や非リトライエラー時は一時ファイルを削除することを検証します
    def test_atomic_write_json_retry_recovery_and_temp_cleanup(self) -> None:
        # 一時作業ディレクトリを作成してテストします
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 対象JSONファイルパスを構築します
            target_path = Path(tmp_dir) / "daemon_state.json"
            # 1. 一時的なPermissionError（WinError 5相当）が3回続いた後に成功するケースを検証します
            attempts = {"count": 0}
            # 待機時間の記録配列を初期化します
            sleep_delays = []

            # 3回目までPermissionErrorを送出し4回目で実置換を実行するモック関数です
            def _flaky_replace(src: str, dst: str) -> None:
                # 試行回数を加算します
                attempts["count"] += 1
                # 先頭3回はWindows共有競合を模擬してPermissionErrorを送出します
                if attempts["count"] <= 3:
                    # PermissionErrorを送出します
                    raise PermissionError(13, "WinError 5 simulated access denied")
                # 4回目は正規のos.replaceを実行します
                os.replace(src, dst)

            # リトライ付き原子的書込を実行します
            _atomic_write_json(
                target_path,
                {"ok": True, "cycle": 1},
                max_retries=8,
                base_delay_sec=0.05,
                sleep_fn=sleep_delays.append,
                replace_fn=_flaky_replace,
            )
            # 計4回試行されたことを確認します
            self.assertEqual(attempts["count"], 4)
            # 指数バックオフ待機秒数が期待通りであることを確認します
            self.assertEqual(sleep_delays, [0.05, 0.1, 0.2])
            # 保存先JSON内容が正しく永続化されていることを確認します
            self.assertEqual(json.loads(target_path.read_text(encoding="utf-8"))["cycle"], 1)
            # 残存一時ファイル（.tmp_*.json）が0件であることを確認します
            self.assertEqual(list(Path(tmp_dir).glob(".tmp_*.json")), [])

            # 2. 最大リトライ上限超過時は残存一時ファイルを削除してPermissionErrorを再送出することを検証します
            exhaust_calls = {"count": 0}
            # 待機記録を初期化します
            exhaust_sleeps = []

            # 常にPermissionErrorを送出するモック置換関数です
            def _always_locked(_src: str, _dst: str) -> None:
                # 呼び出し回数を加算します
                exhaust_calls["count"] += 1
                # PermissionErrorを送出します
                raise PermissionError(13, "persistent lock")

            # 上限超過時にPermissionErrorが送出されることを検証します
            with self.assertRaises(PermissionError):
                # 最大8回リトライ（計9回試行）で上限超過させます
                _atomic_write_json(
                    target_path,
                    {"ok": False},
                    max_retries=8,
                    base_delay_sec=0.05,
                    sleep_fn=exhaust_sleeps.append,
                    replace_fn=_always_locked,
                )
            # 初回+8回リトライの計9回試行されたことを確認します
            self.assertEqual(exhaust_calls["count"], 9)
            # 待機時間が0.5秒上限でキャップされていることを確認します
            self.assertEqual(exhaust_sleeps, [0.05, 0.1, 0.2, 0.4, 0.5, 0.5, 0.5, 0.5])
            # 失敗後も残存一時ファイルが0件であることを確認します
            self.assertEqual(list(Path(tmp_dir).glob(".tmp_*.json")), [])

            # 3. リトライ対象外エラー（FileNotFoundError）は即座に失敗し一時ファイルを削除することを検証します
            non_retry_calls = {"count": 0}

            # FileNotFoundErrorを送出するモック置換関数です
            def _missing_parent(_src: str, _dst: str) -> None:
                # 呼び出し回数を加算します
                non_retry_calls["count"] += 1
                # FileNotFoundErrorを送出します
                raise FileNotFoundError(2, "missing target")

            # FileNotFoundErrorがリトライなしで即座に送出されることを検証します
            with self.assertRaises(FileNotFoundError):
                # 対象外エラーで書込を呼び出します
                _atomic_write_json(
                    target_path,
                    {"ok": False},
                    max_retries=8,
                    base_delay_sec=0.05,
                    sleep_fn=lambda _s: None,
                    replace_fn=_missing_parent,
                )
            # 1回のみ試行されたことを確認します
            self.assertEqual(non_retry_calls["count"], 1)
            # 残存一時ファイルが0件であることを確認します
            self.assertEqual(list(Path(tmp_dir).glob(".tmp_*.json")), [])

    # _load_state_file が一時的な読取ロック・部分JSON競合からリトライ回復することを検証します
    def test_load_state_file_retry_and_fallback(self) -> None:
        # 一時作業ディレクトリを作成してテストします
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 状態ファイルパスを定義します
            state_path = Path(tmp_dir) / "daemon_state.json"
            # 1. 不在時は空状態を返すことを確認します
            self.assertEqual(_load_state_file(state_path)["completed_issues"], [])

            # 2. 有効な状態JSONを書き込み、先頭2回の読取失敗後に正常復元されることを検証します
            state_path.write_text(json.dumps({"completed_issues": [47], "last_cycle_number": 9}), encoding="utf-8")
            # 元メソッドの参照を退避します
            orig_read_text = Path.read_text
            # 試行カウンタを初期化します
            read_attempts = {"count": 0}
            # 待機時間記録を初期化します
            load_sleeps = []

            # 1回目はPermissionError、2回目は部分JSON、3回目で実内容を読むモックです
            def _flaky_read(self_path: Path, *args: Any, **kwargs: Any) -> str:
                # 対象状態ファイル以外には干渉しません
                if self_path == state_path:
                    # カウンタを更新します
                    read_attempts["count"] += 1
                    # 1回目はロック競合を模擬します
                    if read_attempts["count"] == 1:
                        # PermissionErrorを送出します
                        raise PermissionError(13, "transient read lock")
                    # 2回目は途切れJSONを模擬します
                    if read_attempts["count"] == 2:
                        # 不完全JSON文字列を返却します
                        return '{"completed_issues": ['
                # 元のread_textを実行します
                return orig_read_text(self_path, *args, **kwargs)

            # Path.read_textを一時モックしてリトライ回復を確認します
            with mock.patch.object(Path, "read_text", autospec=True, side_effect=_flaky_read):
                # 状態ファイルを読み込みます
                loaded = _load_state_file(state_path, max_retries=4, base_delay_sec=0.03, sleep_fn=load_sleeps.append)
            # 3回目で実状態が復元されたことを確認します
            self.assertEqual(loaded["completed_issues"], [47])
            self.assertEqual(loaded["last_cycle_number"], 9)
            # 待機間隔を確認します
            self.assertEqual(load_sleeps, [0.03, 0.06])

            # 3. 恒久破損JSON時はリトライ上限後に既定の空状態へフォールバックすることを確認します
            corrupt_path = Path(tmp_dir) / "corrupt.json"
            # 破損文字列を書き込みます
            corrupt_path.write_text("{broken-json", encoding="utf-8")
            # フォールバック結果を検証します
            corrupt_sleeps = []
            # 破損ファイルを読み込みます
            fallback_state = _load_state_file(corrupt_path, max_retries=2, base_delay_sec=0.01, sleep_fn=corrupt_sleeps.append)
            # 空状態へフォールバックすることを確認します
            self.assertEqual(fallback_state["completed_issues"], [])
            # 2回リトライ待機が行われたことを確認します
            self.assertEqual(corrupt_sleeps, [0.01, 0.02])

    # _resolve_effective_sandbox_policy のhost-hybrid環境変数非依存昇格とdocker-isolated/cloud厳格維持を検証します
    def test_resolve_effective_sandbox_policy_execution_mode_matrix(self) -> None:
        # ベースポリシー辞書を定義します
        base_pol = {"require_docker_isolation": True, "allow_host_local_mode": False, "auto_quarantine_on_escape": True}
        # 1. 環境変数未設定でも execution_mode="host-hybrid" 時は許可昇格されることを確認します
        eff_hybrid = _resolve_effective_sandbox_policy(base_pol, env_vars={}, execution_mode="host-hybrid")
        # ホストローカルモードが有効化されることを確認します
        self.assertTrue(eff_hybrid["allow_host_local_mode"])
        # 元辞書が変更されていないことを確認します
        self.assertFalse(base_pol["allow_host_local_mode"])

        # 2. allow_host_hybrid_mode=False の明示設定時は昇格されないことを確認します
        deny_pol = dict(base_pol, allow_host_hybrid_mode=False)
        # 実効ポリシーを解決します
        eff_deny = _resolve_effective_sandbox_policy(deny_pol, env_vars={}, execution_mode="host-hybrid")
        # 昇格されないことを確認します
        self.assertFalse(eff_deny["allow_host_local_mode"])

        # 3. docker-isolated・cloud・省略時は環境変数未設定ならFalseのまま維持されることを確認します
        for mode_val in (None, "docker-isolated", "cloud"):
            # 各実行モードで解決します
            eff_strict = _resolve_effective_sandbox_policy(base_pol, env_vars={}, execution_mode=mode_val)
            # 許可されないことを確認します
            self.assertFalse(eff_strict["allow_host_local_mode"])

    # compute_gui_server_code_signature・compute_repo_root_digest・ensure_gui_server_runningの鮮度再起動を検証します
    def test_code_signature_and_stale_server_auto_restart(self) -> None:
        # 1. 実リポジトリでのコード世代署名とリポジトリダイジェストが16桁16進で決定的であることを確認します
        sig1 = compute_gui_server_code_signature(REPO_ROOT)
        # 再計算して一致確認します
        sig2 = compute_gui_server_code_signature(REPO_ROOT)
        # リポジトリダイジェストを計算します
        digest = compute_repo_root_digest(REPO_ROOT)
        # 16文字の小文字16進数であることを検証します
        self.assertRegex(sig1, r"^[0-9a-f]{16}$")
        self.assertEqual(sig1, sig2)
        self.assertRegex(digest, r"^[0-9a-f]{16}$")

        # 2〜4. 実環境生ログ汚染防止のため一時ディレクトリへ隔離し、一時ルート基準の署名・ダイジェストを算出して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 検証用の一時リポジトリルートを設定します
            tmp_root = Path(tmp_dir)
            # 一時ルート基準のコード世代署名を算出します（ensure_gui_server_runningの期待値と一致させるため必須）
            tmp_sig = compute_gui_server_code_signature(tmp_root)
            # 一時ルート基準のリポジトリダイジェストを算出します
            tmp_digest = compute_repo_root_digest(tmp_root)

            # 2. 最新署名かつ同一リポジトリ稼働中は再利用されることを確認します
            spawn_calls = []
            # 停止呼び出し記録配列です
            stop_calls = []
            # 最新状態の確保を実行します
            fresh_res = ensure_gui_server_running(
                repo_root=tmp_root,
                mode="host",
                health_info_fn=lambda _h, _p: {"status": "ok", "code_signature": tmp_sig, "repo_root_digest": tmp_digest},
                stop_fn=lambda **kw: stop_calls.append(kw) or {"stopped": True},
                popen_fn=lambda *a, **kw: spawn_calls.append(a),
                sleep_fn=lambda _s: None,
            )
            # 既起動再利用かつ再起動なしであることを検証します
            self.assertTrue(fresh_res["already_running"])
            self.assertFalse(fresh_res["restarted"])
            self.assertFalse(fresh_res["stale_detected"])
            self.assertEqual(len(stop_calls), 0)
            self.assertEqual(len(spawn_calls), 0)

            # 3. 旧世代署名（または署名欠落）検知時は安全停止後に最新サーバーが再起動されることを確認します
            seq_iter = iter([
                {"status": "ok", "code_signature": "0000000000000000", "repo_root_digest": tmp_digest},
                None,
                {"status": "ok", "code_signature": tmp_sig, "repo_root_digest": tmp_digest},
            ])
            # 旧世代からの自動再起動を実行します
            restarted_res = ensure_gui_server_running(
                repo_root=tmp_root,
                mode="host",
                health_info_fn=lambda _h, _p: next(seq_iter, {"status": "ok", "code_signature": tmp_sig, "repo_root_digest": tmp_digest}),
                stop_fn=lambda **kw: stop_calls.append(kw) or {"stopped": True, "method": "rest_shutdown_api"},
                popen_fn=lambda *a, **kw: spawn_calls.append(a),
                sleep_fn=lambda _s: None,
            )
            # 旧世代検知・停止・新規起動・再起動フラグを検証します
            self.assertTrue(restarted_res["stale_detected"])
            self.assertTrue(restarted_res["restarted"])
            self.assertTrue(restarted_res["started_new_server"])
            self.assertFalse(restarted_res["already_running"])
            self.assertEqual(len(stop_calls), 1)
            self.assertEqual(len(spawn_calls), 1)

            # 4. 自動停止不能な旧世代サーバー時は警告を返却してクラッシュしないことを確認します
            warn_res = ensure_gui_server_running(
                repo_root=tmp_root,
                mode="host",
                health_info_fn=lambda _h, _p: {"status": "ok"},
                stop_fn=lambda **_kw: {"stopped": False, "legacy_server_detected": True, "warning": "旧世代サーバー警告"},
                popen_fn=lambda *a, **kw: spawn_calls.append(a),
                sleep_fn=lambda _s: None,
            )
            # 警告付きで返却されることを確認します
            self.assertTrue(warn_res["stale_detected"])
            self.assertFalse(warn_res["restarted"])
            self.assertIn("旧世代サーバー警告", warn_res["warning"])


# @test TEST-IT-016
# GUIサーバーHTTP APIにおけるモデル・思考レベルカタログ配信・検証・設定永続化の結合テストクラスです
class TestGuiHttpModelAndThinkingSelectionIntegration(unittest.TestCase):
    # /api/v1/daemon/status?provider=・/api/v1/config・PUT repositories・POST daemon/start を検証します
    def test_gui_http_model_and_thinking_apis_and_snapshot(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # テスト用の一時リポジトリを準備します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # リポジトリルートを設定します
            root = Path(tmp_dir)
            # scriptsとdocsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # 初期autonomous_config.jsonを書き込みます
            (root / "scripts" / "autonomous_config.json").write_text(
                (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 進行中Issueを含むdaemon_state.jsonを準備します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # thinking_level付きのアクティブセッション状態を書き込みます
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [37],
                        "completed_issues": [],
                        "escalated_issues": [],
                        "active_sessions": [
                            {
                                "session_id": "stateless-stage_b-issue-37-ROLE-DEV",
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "issue_number": 37,
                                "current_stage": "stage_b",
                                "stage_status": "running",
                                "agent_role": "ROLE-DEV",
                                "agent_provider": "antigravity",
                                "model_name": "gemini-4-neon",
                                "thinking_level": "medium",
                                "env_type": "local-vm",
                                "started_at_jst": "2026-12-07T08:00:00+09:00",
                                "runtime_state": "RUNNING",
                                "pid": 999999,
                            }
                        ],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            # 1. GET /api/v1/config が agent_providers_catalog を含むことを確認します
            st_cfg, _ct_cfg, body_cfg, _hdr_cfg = handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/config",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=b"",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 200 OKおよび5プロバイダカタログ返却を確認します
            self.assertEqual(st_cfg, 200)
            cfg_json = json.loads(body_cfg.decode("utf-8"))
            self.assertIn("agent_providers_catalog", cfg_json)
            self.assertIn("antigravity", cfg_json["agent_providers_catalog"])
            self.assertIn("claude-code", cfg_json["agent_providers_catalog"])

            # 2. GET /api/v1/daemon/status?provider=claude-code の切替と不正?provider=の400拒否を確認します
            st_p, _ct_p, body_p, _hdr_p = handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/daemon/status?provider=claude-code",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=b"",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # claude-code向けプリフライトへ切り替わっていることを確認します
            self.assertEqual(st_p, 200)
            p_json = json.loads(body_p.decode("utf-8"))
            self.assertEqual(p_json["preflight"]["agent_provider"], "claude-code")
            self.assertIn("provider_catalog", p_json["preflight"])

            # 不正プロバイダ指定時は400 ERR-VAL-006を返すことを確認します
            st_badp, _ct_badp, body_badp, _hdr_badp = handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/daemon/status?provider=bad;rm",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=b"",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            self.assertEqual(st_badp, 400)
            self.assertEqual(json.loads(body_badp.decode("utf-8"))["error_code"], "ERR-VAL-006")

            # 3. PUT /api/v1/config/repositories で model_name / thinking_level が保存・daemon同期され、不正値で400となることを確認します
            put_payload = {
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "max_concurrent_issues": 1,
                        "active_agent_provider": "claude-code",
                        "model_name": "opus",
                        "thinking_level": "xhigh",
                        "env_policy": "local-vm",
                        "state_file_path": "docs/reports/daemon_state.json",
                    }
                ]
            }
            st_put, _ct_put, body_put, _hdr_put = handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=json.dumps(put_payload).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 更新成功とファイル反映を確認します
            self.assertEqual(st_put, 200)
            put_res = json.loads(body_put.decode("utf-8"))
            self.assertEqual(put_res["repositories"][0]["model_name"], "opus")
            self.assertEqual(put_res["repositories"][0]["thinking_level"], "xhigh")
            # repositories[0]にのみ保存されdaemon重複キーが存在しないSSOT契約を確認します
            saved_full = json.loads((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            self.assertEqual(saved_full["repositories"][0]["active_agent_provider"], "claude-code")
            self.assertEqual(saved_full["repositories"][0]["model_name"], "opus")
            self.assertEqual(saved_full["repositories"][0]["thinking_level"], "xhigh")
            self.assertNotIn("active_agent_provider", saved_full["daemon"])
            self.assertNotIn("active_model_name", saved_full["daemon"])
            self.assertNotIn("active_thinking_level", saved_full["daemon"])

            # 4. 非対応思考レベルを指定した PUT および POST /api/v1/daemon/start が HTTP 400 で遮断されることを確認します
            bad_put = {
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "active_agent_provider": "github-copilot",
                        "model_name": "gpt-5",
                        "thinking_level": "high",
                    }
                ]
            }
            st_bput, _ct_bput, _body_bput, _hdr_bput = handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=json.dumps(bad_put).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            self.assertEqual(st_bput, 400)

            st_bstart, _ct_bstart, body_bstart, _hdr_bstart = handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/daemon/start",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=json.dumps(
                    {
                        "agent_provider": "antigravity",
                        "model_name": "gemini-4-neon",
                        "thinking_level": "high;whoami",
                    }
                ).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            self.assertEqual(st_bstart, 400)
            self.assertEqual(json.loads(body_bstart.decode("utf-8"))["error_code"], "ERR-VAL-006")

            # 5. build_dashboard_snapshot が issue_cards と repositories に thinking_level を出力することを確認します
            snap = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [{"number": 37, "title": "model gui", "labels": []}],
                github_prs_fetcher=lambda _rid: [],
            )
            self.assertEqual(snap["repositories"][0]["thinking_level"], "xhigh")
            self.assertEqual(snap["issue_cards"][0]["model_name"], "gemini-4-neon")
            self.assertEqual(snap["issue_cards"][0]["thinking_level"], "medium")
            self.assertIn("started_options", snap["daemon_status"])


# @test TEST-ST-028
# GUIフロントエンド要素・設定非破壊・Q-09衛生の総合テストクラスです
class TestGuiModelAndThinkingUiAndSecuritySystem(unittest.TestCase):
    # SCR-012-C03・SCR-011-C02・SCR-008-C06のDOM/JS実装、唯一設定入口への一本化、DoD不変性、およびQ-09違反ゼロを検証します
    def test_frontend_ui_elements_dod_immutability_and_q09_hygiene(self) -> None:
        # 1. gui/index.html にSCR-011運用ポリシー要素とSCR-012読み取り専用サマリー要素が存在し、重複編集欄が廃止されていることを検証します（HC-69-01 / HC-69-03 案A）
        html_body = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        # 必須HTML要素IDが含まれることを確認します
        for elem_id in (
            "cfg-branch-strategy",
            "cfg-poll-interval",
            "cfg-total-concurrency-badge",
            "daemon-summary-repo",
            "daemon-summary-branch-strategy",
            "daemon-summary-conc",
            "daemon-summary-poll",
            "daemon-summary-provider",
            "daemon-summary-model",
            "daemon-summary-thinking",
            "btn-open-settings-from-daemon",
        ):
            # HTML内の存在を確認します
            self.assertIn(elem_id, html_body)
        # 重複していたSCR-012編集入力要素が廃止されていることを確認します
        for removed_id in ("daemon-opt-provider", "daemon-opt-model", "daemon-opt-thinking", "daemon-opt-poll", "daemon-opt-conc"):
            # 重複入力が存在しないことを確認します
            self.assertNotIn(removed_id, html_body)

        # 2. gui/app.js に連動関数群とリポジトリカード設定要素が含まれることを検証します
        js_body = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        # 必須シンボル文字列が含まれることを確認します
        for sym in (
            "syncConcurrencyPolicyConstraints",
            "syncRepoCardModelAndThinkingSelects",
            "providerCatalog",
            "agent_providers_catalog",
            "/api/v1/config",
            "cfg-repo-model",
            "cfg-repo-thinking",
            "thinking_level",
            "loadAndRenderDaemonDrawer",
            "handleDaemonStartSubmit",
        ):
            # JS内の存在を確認します
            self.assertIn(sym, js_body)

        # 3. scripts/autonomous_config.json の dod_commands が不変であることを検証します
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # 期待されるDoDコマンド配列を検証します
        self.assertEqual(
            real_cfg["daemon"]["dod_commands"],
            [
                "npm run build",
                "python3 -m unittest discover -s tests -p \"test_*.py\"",
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )

        # 4. Q-09セキュリティ検査（ホスト絶対パスおよびハングル文字混入ゼロ）を実行します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 変更対象ファイル一覧を走査します
        for rel_path in (
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/daemon_process_manager.py",
            "scripts/autonomous_gui_server.py",
            "gui/index.html",
            "gui/app.js",
            "gui/styles.css",
        ):
            # ファイル全文をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を検証します
            self.assertIsNone(host_path_re.search(content), f"Host path found in {rel_path}")
            # ハングル非混入を検証します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# @test TEST-IT-018
# GUIサーバー・プロセスマネージャー設定パス安全解決とカスタムレポート出力先E2E連携の結合テストクラスです
class TestGuiProcessManagerAndCustomReportDirIntegration(unittest.TestCase):
    # AC-1: autonomous_gui_server の全設定パス解決で脱出・絶対パスが遮断されカスタム相対パスが動作することを検証します
    def test_gui_server_configured_paths_guard_and_custom_paths(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            tmp_root = Path(tmp_dir).resolve()
            # 必要ディレクトリ・テンプレート・GUI資産を準備します
            _prepare_temp_repo(tmp_root)
            # カスタム設定のレポートを1件生成します
            cfg_path = tmp_root / "scripts" / "autonomous_config.json"
            # 基本設定を読み込みます
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            # PRドラフト出力先をカスタム相対パスへ設定します
            cfg["daemon"]["pr_drafts_dir"] = "docs/custom_pr_drafts"
            # リポジトリ配列の状態パスをカスタム相対パスへ設定します
            cfg["repositories"][0]["state_file_path"] = "docs/custom_state/daemon_state.json"
            # 設定を保存します
            cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

            # カスタムPRドラフトを作成してスナップショットへの反映を確認します
            (tmp_root / "docs" / "custom_pr_drafts").mkdir(parents=True, exist_ok=True)
            # ダミーPRドラフトを書き出します
            (tmp_root / "docs" / "custom_pr_drafts" / "PR_issue_46_PBI-045.md").write_text("# PR\n", encoding="utf-8")
            # 既定日報ディレクトリにテスト用日報を1件生成します
            generate_daily_and_weekly_reports(repo_root=tmp_root, target_date="2026-12-08", time_jst="07:30", report_mode="daily")
            # カスタム設定で署名がNone（未作成）かつ例外0件で取得できることを確認します
            self.assertIsNone(_get_state_file_signature(tmp_root))
            # ダッシュボードスナップショットがカスタムPRドラフトを検出することを確認します
            snap = build_dashboard_snapshot(
                repo_root=tmp_root,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [{"number": 46, "title": "issue 46", "state": "open", "labels": []}],
                github_prs_fetcher=lambda _rid: [],
            )
            # PRドラフト状態が反映されたことを確認します
            self.assertEqual(snap["issue_cards"][0]["pr_state"], "draft")
            # レポート返答同期がカスタム状態ファイルへ保存されることを確認します
            append_report_reply_and_sync_state(
                repo_root=tmp_root,
                report_id="DR-20261208-AM",
                comment_text="確認完了 [APPROVE: ASM-046]",
            )
            # カスタム状態ファイルが生成されたことを確認します
            custom_state_file = tmp_root / "docs" / "custom_state" / "daemon_state.json"
            # 実在と署名取得を確認します
            self.assertTrue(custom_state_file.is_file())
            self.assertIsNotNone(_get_state_file_signature(tmp_root))

            # 異常系1: repositories[0].state_file_path へ親ディレクトリ脱出パスを設定して全入口で遮断されることを検証します
            bad_cfg = json.loads(json.dumps(cfg))
            # 脱出パスを設定します
            bad_cfg["repositories"][0]["state_file_path"] = "../outside/state.json"
            # 設定を上書きします
            cfg_path.write_text(json.dumps(bad_cfg, ensure_ascii=False, indent=2), encoding="utf-8")

            # _get_state_file_signature が ValueError [ERR-VAL-006] を送出することを確認します
            with self.assertRaises(ValueError) as sig_ctx:
                # 署名取得を試みます
                _get_state_file_signature(tmp_root)
            self.assertIn("ERR-VAL-006", str(sig_ctx.exception))

            # append_report_reply_and_sync_state が ValueError [ERR-VAL-006] で遮断されることを確認します
            with self.assertRaises(ValueError) as rep_ctx:
                # 返答同期を試みます
                append_report_reply_and_sync_state(
                    repo_root=tmp_root,
                    report_id="DR-20261208-AM",
                    comment_text="脱出テスト",
                )
            self.assertIn("ERR-VAL-006", str(rep_ctx.exception))

            # handle_gui_http_request が /healthz は200で返し、/api/v1/overview および /api/v1/daemon/status を403 ERR-VAL-006で遮断することを確認します
            st_h, _ct_h, _body_h, _hdr_h = handle_gui_http_request("GET", "/healthz", {}, b"", tmp_root, fetch_github=False)
            self.assertEqual(st_h, 200)
            # APIエンドポイントへのアクセスを実行します
            for api_ep in ("/api/v1/overview", "/api/v1/daemon/status"):
                # リクエストを実行します
                st_api, _ct_api, body_api, _hdr_api = handle_gui_http_request("GET", api_ep, {"Authorization": "Bearer test-gui-tok-ops"}, b"", tmp_root, fetch_github=False)
                # HTTP 403を確認します
                self.assertEqual(st_api, 403)
                # 構造化エラーJSONを解析します
                err_obj = json.loads(body_api.decode("utf-8"))
                # エラーコードとホスト絶対パス非露出を確認します
                self.assertEqual(err_obj["error_code"], "ERR-VAL-006")
                self.assertNotIn(str(tmp_root), err_obj["message"])

            # 異常系2: pr_drafts_dir および repositories[].state_file_path の絶対パス・脱出パス遮断を検証します
            bad_cfg2 = json.loads(json.dumps(cfg))
            # pr_drafts_dir へ脱出パスを設定します
            bad_cfg2["daemon"]["pr_drafts_dir"] = "../outside_pr_drafts"
            # 設定を上書きします
            cfg_path.write_text(json.dumps(bad_cfg2, ensure_ascii=False, indent=2), encoding="utf-8")
            # build_dashboard_snapshot が遮断されることを確認します
            with self.assertRaises(ValueError):
                # スナップショット構築を試みます
                build_dashboard_snapshot(repo_root=tmp_root, fetch_github=False, github_issues_fetcher=lambda _r: [], github_prs_fetcher=lambda _r: [])

            # pr_drafts_dir を戻し、repositories[].state_file_path へ絶対パスを設定します
            bad_cfg2["daemon"]["pr_drafts_dir"] = "docs/custom_pr_drafts"
            # POSIX絶対パスを設定します
            bad_cfg2["repositories"][0]["state_file_path"] = "/tmp/outside_repo_state.json"
            # 設定を上書きします
            cfg_path.write_text(json.dumps(bad_cfg2, ensure_ascii=False, indent=2), encoding="utf-8")
            # build_dashboard_snapshot が遮断されることを確認します
            with self.assertRaises(ValueError):
                # スナップショット構築を試みます
                build_dashboard_snapshot(repo_root=tmp_root, fetch_github=False, github_issues_fetcher=lambda _r: [], github_prs_fetcher=lambda _r: [])

            # 異常系3: _update_repositories_config がクロスプラットフォームWindows表記の絶対パスも遮断することを検証します
            with self.assertRaises(ValueError):
                # Windowsドライブ絶対パスを文字列連結で構築して投入します
                _update_repositories_config(
                    repo_root=tmp_root,
                    body_obj={
                        "repositories": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "state_file_path": "C:" + "\\outside\\repo_state.json",
                            }
                        ]
                    },
                )
            # リポジトリ外にファイルが作成されていないことを確認します
            self.assertFalse((tmp_root.parent / "outside").exists())

    # AC-2: daemon_process_manager.pid_lock_path / stop_signal_path の境界検証とカスタム親ディレクトリ解決を検証します
    def test_daemon_process_manager_pid_lock_path_guard(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            tmp_root = Path(tmp_dir).resolve()
            # 設定環境を準備します
            _prepare_temp_repo(tmp_root)
            # 設定ファイルパスを取得します
            cfg_path = tmp_root / "scripts" / "autonomous_config.json"
            # 設定を読み込みます
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            # repositories[0]にカスタム相対パスを設定します
            cfg["repositories"][0]["state_file_path"] = "docs/custom_proc/nested/state.json"
            # 設定を書き出します
            cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

            # 有効カスタムパス時は親ディレクトリ配下へ解決されることを確認します
            lock_p = _REGISTRY.pid_lock_path(tmp_root)
            # 停止シグナルパスも同一ディレクトリへ解決されることを確認します
            sig_p = _REGISTRY.stop_signal_path(tmp_root)
            # 期待パスとの一致を検証します
            self.assertEqual(lock_p, (tmp_root / "docs" / "custom_proc" / "nested" / "daemon.pid.json").resolve())
            self.assertEqual(sig_p, (tmp_root / "docs" / "custom_proc" / "nested" / "daemon.stop.signal").resolve())

            # 脱出パスおよび絶対パス設定時は ValueError [ERR-VAL-006] で遮断されることを確認します
            for bad_state in ("../outside/state.json", "/tmp/outside_state.json", "C:" + "\\outside\\state.json"):
                # 設定値を差し替えます
                cfg["repositories"][0]["state_file_path"] = bad_state
                # 設定を書き出します
                cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
                # pid_lock_path の遮断を検証します
                with self.assertRaises(ValueError) as lock_ctx:
                    # 解決を試行します
                    _REGISTRY.pid_lock_path(tmp_root)
                self.assertIn("ERR-VAL-006", str(lock_ctx.exception))
                # stop_signal_path の遮断を検証します
                with self.assertRaises(ValueError) as sig_ctx:
                    # 解決を試行します
                    _REGISTRY.stop_signal_path(tmp_root)
                self.assertIn("ERR-VAL-006", str(sig_ctx.exception))

    # AC-4: daily_report.output_dir / weekly_report.output_dir カスタム設定での生成→GUI閲覧/返答→デーモン走査E2E連携を検証します
    def test_custom_report_output_dirs_e2e_across_generator_gui_and_daemon(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            tmp_root = Path(tmp_dir).resolve()
            # 必要ディレクトリと設定を準備します
            _prepare_temp_repo(tmp_root)
            # 設定ファイルパスを取得します
            cfg_path = tmp_root / "scripts" / "autonomous_config.json"
            # 設定を読み込みます
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            # 日報・週報の出力先を既定外カスタム相対パス（かつ daily/weekly 以外のディレクトリ名）へ変更します
            cfg["daily_report"]["output_dir"] = "docs/custom_reports/d_out"
            # 週報出力先を変更します
            cfg["weekly_report"]["output_dir"] = "docs/custom_reports/w_out"
            # 設定を保存します
            cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

            # 1. 水曜16:00指定で日報と週報をカスタム出力先へ生成します
            gen_res = generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-09",
                time_jst="16:00",
                report_mode="both",
            )
            # 生成ファイル一覧を検証します
            self.assertEqual(
                gen_res["generated_files"],
                [
                    "docs/custom_reports/d_out/2026-12-09_evening.md",
                    "docs/custom_reports/w_out/2026-W50_weekly_report.md",
                ],
            )

            # 2. GUI の list_all_reports() がカスタム出力先から日週報2件を収集できることを確認します
            reports = list_all_reports(repo_root=tmp_root, state={}, report_type_filter="all", include_body=True)
            # 収集ID一覧を取得します
            collected_ids = {r["report_id"] for r in reports}
            # 日報・週報双方が収集されたことを確認します
            self.assertEqual(collected_ids, {"DR-20261209-PM", "WR-2026-W50"})

            # 3. _resolve_report_file_path() および append_report_reply_and_sync_state() がカスタム出力先のファイルを解決・更新できることを確認します
            resolved_daily = _resolve_report_file_path(tmp_root, "DR-20261209-PM")
            # 解決パスがカスタムディレクトリ配下であることを確認します
            self.assertEqual(resolved_daily, (tmp_root / "docs" / "custom_reports" / "d_out" / "2026-12-09_evening.md").resolve())
            # 日報へGUI返答を追記します
            daily_reply = append_report_reply_and_sync_state(
                repo_root=tmp_root,
                report_id="DR-20261209-PM",
                comment_text="承認します [APPROVE: ASM-046]",
            )
            # report_type がカスタムディレクトリ名に引きずられず daily と判定されることを確認します
            self.assertEqual(daily_reply["report_type"], "daily")
            # 週報へもGUI返答を追記します
            weekly_reply = append_report_reply_and_sync_state(
                repo_root=tmp_root,
                report_id="WR-2026-W50",
                comment_text="優先順位を設定 [PRIORITY: #46]",
            )
            # 週報の種別判定と指示同期を確認します
            self.assertEqual(weekly_reply["report_type"], "weekly")

            # 4. デーモンの scan_and_apply_daily_feedbacks() がカスタム出力先の2ファイルを走査して状態反映できることを確認します
            scanned_state = scan_and_apply_daily_feedbacks(repo_root=tmp_root, state={})
            # 日報の承認IDおよび週報の優先Issue番号が状態へ反映されたことを確認します
            self.assertIn("ASM-046", scanned_state["approved_ids"])
            self.assertIn(46, scanned_state["priority_order"])

            # 5. daily_report.output_dir へ脱出パスを設定した場合は list_all_reports および scan_and_apply_daily_feedbacks が遮断することを検証します
            cfg["daily_report"]["output_dir"] = "../outside_reports"
            # 不正設定を保存します
            cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            # list_all_reports の遮断を確認します
            with self.assertRaises(ValueError):
                # 収集を試みます
                list_all_reports(repo_root=tmp_root, state={})
            # scan_and_apply_daily_feedbacks の遮断を確認します
            with self.assertRaises(ValueError):
                # スキャンを試みます
                scan_and_apply_daily_feedbacks(repo_root=tmp_root, state={})


# @test TEST-ST-030
# モジュール循環インポート非発生・SSE設定パス403応答・Q-09衛生検査の総合テストクラスです
class TestSafePathModuleHierarchyAndQ09HygieneSystem(unittest.TestCase):
    # AC-1, AC-6: モジュール再読込循環なし・SSE 403応答・全変更ファイルのQ-09衛生を検証します
    def test_no_circular_imports_sse_guard_and_q09_hygiene(self) -> None:
        # 1. 変更対象5モジュールすべてを別プロセスのクリーンな状態で別順序インポートしても循環インポートが発生しないことを確認します
        scripts_dir_str = str((REPO_ROOT / "scripts").resolve())
        # インポート順序バリエーションを定義します
        import_orders = [
            "import sandbox_monitor, generate_reports, autonomous_daemon, daemon_process_manager, autonomous_gui_server",
            "import generate_reports, autonomous_gui_server, daemon_process_manager, autonomous_daemon, sandbox_monitor",
        ]
        # 各順序でクリーンサブプロセスを起動して検証します
        for import_stmt in import_orders:
            # サブプロセスでインポートを実行します
            imp_proc = subprocess.run(
                [sys.executable, "-c", f"import sys; sys.path.insert(0, {scripts_dir_str!r}); {import_stmt}"],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード0（循環インポートエラーなし）を確認します
            self.assertEqual(imp_proc.returncode, 0, imp_proc.stderr)

        # 2. 実HTTPサーバーの GET /api/v1/events へ不正 state_file_path 設定で接続した場合にプロセスを落とさず HTTP 403 ERR-VAL-006 を返すことを確認します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            tmp_root = Path(tmp_dir).resolve()
            # 必要ファイルを準備します
            _prepare_temp_repo(tmp_root)
            # 設定ファイルパスを取得します
            cfg_path = tmp_root / "scripts" / "autonomous_config.json"
            # 設定を読み込みます
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            # 境界外パスをrepositories[0]へ設定します
            cfg["repositories"][0]["state_file_path"] = "../outside_sse.json"
            # 設定を保存します
            cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            # ループバック一時ポートでGUIサーバーを起動します
            httpd = create_gui_http_server(repo_root=tmp_root, host="127.0.0.1", port=0, fetch_github=False)
            # バインド済みポートを取得します
            port = httpd.server_address[1]
            # 別スレッドで待受を開始します
            srv_thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
            # スレッドを開始します
            srv_thread.start()
            # 終了時に必ずサーバーを停止します
            try:
                # SSEエンドポイントへ接続して HTTPError(403) を検証します
                with self.assertRaises(urllib.error.HTTPError) as http_ctx:
                    # リクエストを発行します
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/events?once=1", timeout=5)
                # ステータスコード403を確認します
                self.assertEqual(http_ctx.exception.code, 403)
                # 構造化エラーJSON本文を確認します
                err_payload = json.loads(http_ctx.exception.read().decode("utf-8"))
                # エラーコードとホスト絶対パス非露出を確認します
                self.assertEqual(err_payload["error_code"], "ERR-VAL-006")
                self.assertNotIn(str(tmp_root), err_payload["message"])
            finally:
                # サーバーを安全停止します
                httpd.shutdown()
                httpd.server_close()

        # 3. 変更対象全スクリプト・テストファイルの Q-09 セキュリティ検査（ホスト絶対パスおよびハングル文字混入ゼロ）を実行します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現です
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 対象ファイル一覧を順次検査します
        for rel_path in (
            "scripts/sandbox_monitor.py",
            "scripts/autonomous_daemon.py",
            "scripts/generate_reports.py",
            "scripts/daemon_process_manager.py",
            "scripts/autonomous_gui_server.py",
            "tests/test_autonomous_dev_system.py",
            "tests/test_autonomous_ops_gui.py",
        ):
            # ファイル内容をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を確認します
            self.assertIsNone(host_path_re.search(content), f"Host path found in {rel_path}")
            # ハングル非混入を確認します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# @test TEST-UT-026
# GitHub Closed Issue/PR取得・完了レーン一次ソース統一・オフラインフォールバックの単体テストクラスです
class TestKanbanDoneLaneGithubClosedIssuesUnit(unittest.TestCase):
    # モジュールグローバルなGitHubキャッシュおよびテレメトリを初期化する補助メソッドです
    def _clear_github_cache(self) -> None:
        # キャッシュロックを取得して両辞書をクリアします
        with _GITHUB_CACHE_LOCK:
            # キャッシュ辞書を空にします
            _GITHUB_CACHE.clear()
            # テレメトリ辞書を空にします
            _GITHUB_API_TELEMETRY.clear()

    # AC-1: fetch_closed_issues_from_github と fetch_closed_pulls_from_github の抽出・除外・整列・例外制御を検証します
    def test_fetch_closed_issues_and_pulls_filtering_and_errors(self) -> None:
        # 一時リポジトリを作成してテストを実行します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            root = Path(tmp_dir).resolve()
            # テンプレートと設定ファイルを配置します
            _prepare_temp_repo(root)

            # モックHTTPレスポンスオブジェクトを生成するヘルパー関数です
            def _make_resp(payload: Any) -> Any:
                # コンテキストマネージャ対応の擬似レスポンスクラスを定義します
                class _FakeResp:
                    # 開始時に自身を返します
                    def __enter__(self) -> "_FakeResp":
                        # 自身を返却します
                        return self

                    # 終了時に何もしません
                    def __exit__(self, *_args: Any) -> None:
                        # 終了処理は不要です
                        return None

                    # UTF-8 JSONバイト列を返却します
                    def read(self) -> bytes:
                        # JSON文字列をUTF-8エンコードして返します
                        return json.dumps(payload, ensure_ascii=False).encode("utf-8")

                # インスタンスを返却します
                return _FakeResp()

            # PR混在および複数Closed Issueを返すモックopenerを定義します
            def _closed_issues_opener(req: Any, timeout: float = 8.0) -> Any:
                # URLとタイムアウトが有効であることを確認します
                self.assertIn("state=closed", req.full_url)
                self.assertGreater(timeout, 0)
                # PR要素（pull_requestキー付き）と順序違いClosed Issue3件を返却します
                return _make_resp(
                    [
                        {
                            "number": 99,
                            "title": "PR item should be excluded",
                            "state": "closed",
                            "pull_request": {"url": "https://api.github.com/repos/N-Y-Public/marp-slide-mcp/pulls/99"},
                            "closed_at": "2026-12-08T12:00:00Z",
                            "updated_at": "2026-12-08T12:00:00Z",
                        },
                        {
                            "number": 45,
                            "title": "fix: mcp traversal",
                            "state": "closed",
                            "labels": [{"name": "bug"}],
                            "closed_at": "2026-12-07T10:00:00Z",
                            "updated_at": "2026-12-07T10:00:00Z",
                        },
                        {
                            "number": 52,
                            "title": "fix: stale daemon sessions",
                            "state": "closed",
                            "labels": ["bug", "priority:high"],
                            "closed_at": "2026-12-08T11:00:00Z",
                            "updated_at": "2026-12-08T11:00:00Z",
                        },
                        {
                            "number": 46,
                            "title": "feat: raw telemetry",
                            "state": "closed",
                            "labels": [{"name": "feature"}],
                            "closed_at": "2026-12-08T09:00:00Z",
                            "updated_at": "2026-12-08T09:00:00Z",
                        },
                    ]
                )

            # limit=2で取得しPR除外およびclosed_at降順上位2件（52, 46）となることを確認します
            closed_items = fetch_closed_issues_from_github(
                repo_root=root,
                github_repo="N-Y-Public/marp-slide-mcp",
                limit=2,
                urlopen_fn=_closed_issues_opener,
            )
            # 取得件数および順序・フィールド内容を検証します
            self.assertEqual([it["number"] for it in closed_items], [52, 46])
            self.assertEqual(closed_items[0]["labels"], ["bug", "priority:high"])
            self.assertEqual(closed_items[1]["labels"], ["feature"])

            # 不正リポジトリIDに対してraise_on_error=Falseで空配列・TrueでValueError(ERR-VAL-006)となることを確認します
            self.assertEqual(fetch_closed_issues_from_github(repo_root=root, github_repo="../bad", raise_on_error=False), [])
            # 例外送出モードを検証します
            with self.assertRaises(ValueError) as bad_repo_ctx:
                # 不正リポジトリを指定します
                fetch_closed_issues_from_github(repo_root=root, github_repo="../bad", raise_on_error=True)
            # ERR-VAL-006が含まれることを確認します
            self.assertIn("ERR-VAL-006", str(bad_repo_ctx.exception))

            # 通信エラー時のraise_on_error分岐を検証します
            def _failing_opener(_req: Any, timeout: float = 8.0) -> Any:
                # 通信例外を送出します
                raise RuntimeError("network down")

            # False時は空配列を返却します
            self.assertEqual(
                fetch_closed_issues_from_github(repo_root=root, urlopen_fn=_failing_opener, raise_on_error=False),
                [],
            )
            # True時は例外を再送出します
            with self.assertRaises(RuntimeError):
                # 通信エラー呼出を実行します
                fetch_closed_issues_from_github(repo_root=root, urlopen_fn=_failing_opener, raise_on_error=True)

            # Closed/Merged PR取得関数でmerged/closed区分とlinked_issues抽出を検証します
            def _closed_pulls_opener(req: Any, timeout: float = 8.0) -> Any:
                # Closed Pulls API URLであることを確認します
                self.assertIn("/pulls?state=closed", req.full_url)
                # マージ済みPRと未マージ終了PRを返却します
                return _make_resp(
                    [
                        {
                            "number": 102,
                            "title": "fix: stale sessions (#52)",
                            "body": "Closes #52",
                            "merged_at": "2026-12-08T11:30:00Z",
                            "head": {"ref": "fix/antigravity-2.0/issue-52/stale"},
                        },
                        {
                            "number": 101,
                            "title": "abandoned PR for #46",
                            "body": "",
                            "merged_at": None,
                            "head": {"ref": "chore/issue-46/abandoned"},
                        },
                    ]
                )

            # Closed PR一覧を取得します
            closed_prs = fetch_closed_pulls_from_github(repo_root=root, urlopen_fn=_closed_pulls_opener)
            # 1件目がmerged・2件目がclosedかつlinked_issuesが抽出されることを確認します
            self.assertEqual(closed_prs[0]["state"], "merged")
            self.assertEqual(closed_prs[0]["linked_issues"], [52])
            self.assertEqual(closed_prs[1]["state"], "closed")
            self.assertEqual(closed_prs[1]["linked_issues"], [46])

            # Closed PR取得でも不正リポジトリ・通信エラーのraise_on_error分岐が整合することを確認します
            self.assertEqual(fetch_closed_pulls_from_github(repo_root=root, github_repo="bad", raise_on_error=False), [])
            # 例外送出モードを検証します
            with self.assertRaises(ValueError):
                # 不正リポジトリを指定します
                fetch_closed_pulls_from_github(repo_root=root, github_repo="bad", raise_on_error=True)
            # 通信失敗False時を確認します
            self.assertEqual(fetch_closed_pulls_from_github(repo_root=root, urlopen_fn=_failing_opener, raise_on_error=False), [])
            # 通信失敗True時を確認します
            with self.assertRaises(RuntimeError):
                # 通信エラー呼出を実行します
                fetch_closed_pulls_from_github(repo_root=root, urlopen_fn=_failing_opener, raise_on_error=True)

            # load_gui_configのdone_lane_max_items正規化（既定10・下限1・上限50・不正値10）を検証します
            self.assertEqual(load_gui_config(root)["gui_server"]["done_lane_max_items"], 10)
            # 設定ファイルパスを取得します
            cfg_path = root / "scripts" / "autonomous_config.json"
            # 設定を読み込みます
            cfg_data = json.loads(cfg_path.read_text(encoding="utf-8"))
            # 上限超過値を設定して保存します
            cfg_data["gui_server"]["done_lane_max_items"] = 999
            cfg_path.write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.assertEqual(load_gui_config(root)["gui_server"]["done_lane_max_items"], 50)
            # 下限未満値を設定して保存します
            cfg_data["gui_server"]["done_lane_max_items"] = 0
            cfg_path.write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.assertEqual(load_gui_config(root)["gui_server"]["done_lane_max_items"], 1)
            # 不正文字列値を設定して保存します
            cfg_data["gui_server"]["done_lane_max_items"] = "invalid"
            cfg_path.write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.assertEqual(load_gui_config(root)["gui_server"]["done_lane_max_items"], 10)

    # AC-2, AC-3, AC-4: オンライン統一・レビュー指摘1〜3・0件非フォールバック・通信障害時縮退を検証します
    def test_snapshot_done_lane_online_zero_offline_and_partial_failure(self) -> None:
        # テスト前にキャッシュを初期化します
        self._clear_github_cache()
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            root = Path(tmp_dir).resolve()
            # テンプレートと設定ファイルを配置します
            _prepare_temp_repo(root)
            # 古いテスト残骸completed_issues=[26]および過去escalated_issues=[51]を含む状態JSONを作成します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(
                json.dumps(
                    {
                        "completed_issues": [26],
                        "escalated_issues": [51],
                        "in_progress_issues": [],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            # 過去残留PRドラフトファイル（Issue #51用）を配置します
            pr_drafts = root / "docs" / "reports" / "pr_drafts"
            pr_drafts.mkdir(parents=True, exist_ok=True)
            (pr_drafts / "PR_issue_51_old.md").write_text("# old draft", encoding="utf-8")

            # 1. オンライン時：Open(#44/#45)・Closed(#52/#51/再オープン#44)・OpenPR(#44)・MergedPR(#52)・ClosedPR(#45)をテストします
            snap_online = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                github_issues_fetcher=lambda _rid: [
                    {"number": 44, "title": "fix: kanban done lane", "state": "open", "labels": ["bug"]},
                    {"number": 45, "title": "fix: open issue with old closed PR", "state": "open", "labels": ["bug"]},
                ],
                github_prs_fetcher=lambda _rid: [
                    {"number": 201, "title": "PR for #44", "state": "open", "linked_issues": [44]},
                ],
                github_closed_issues_fetcher=lambda _rid: [
                    {
                        "number": 51,
                        "title": "feat: earlier closed issue",
                        "state": "closed",
                        "labels": ["enhancement"],
                        "closed_at": "2026-12-07T08:00:00Z",
                        "updated_at": "2026-12-07T08:00:00Z",
                    },
                    {
                        "number": 52,
                        "title": "fix: latest closed issue",
                        "state": "closed",
                        "labels": ["bug"],
                        "closed_at": "2026-12-08T10:00:00Z",
                        "updated_at": "2026-12-08T10:00:00Z",
                    },
                    {
                        "number": 44,
                        "title": "stale closed duplicate of reopened #44",
                        "state": "closed",
                        "labels": ["bug"],
                        "closed_at": "2026-12-06T00:00:00Z",
                        "updated_at": "2026-12-06T00:00:00Z",
                    },
                ],
                github_closed_pulls_fetcher=lambda _rid: [
                    {"number": 199, "title": "Closed PR #45", "state": "closed", "linked_issues": [45]},
                    {"number": 200, "title": "Merged PR #52", "state": "merged", "linked_issues": [52]},
                ],
            )
            # done_prレーンのカードを抽出します
            done_cards = [c for c in snap_online["issue_cards"] if c["kanban_column"] == "done_pr"]
            # 再オープン#44はdod_pr先頭、続いて#52（新しいClosed）、#51（古いClosed）の順で並び、残骸#26は混入しないことを確認します
            self.assertEqual([c["issue_number"] for c in done_cards], [44, 52, 51])
            # #44はOpen優先かつOpen PR紐付きでdod_pr/88%であることを確認します
            self.assertEqual(done_cards[0]["current_stage"], "dod_pr")
            self.assertEqual(done_cards[0]["progress_percent"], 88)
            self.assertEqual(done_cards[0]["pr_number"], 201)
            # #52はMerged PR紐付きかつcompleted/100%であることを確認します
            self.assertEqual(done_cards[1]["current_stage"], "completed")
            self.assertEqual(done_cards[1]["progress_percent"], 100)
            self.assertEqual(done_cards[1]["pr_number"], 200)
            self.assertEqual(done_cards[1]["pr_state"], "merged")
            # #51は過去escalated_issuesや残留pr_draftsに影響されずcompleted/pr_state=noneであることを確認します
            self.assertEqual(done_cards[2]["current_stage"], "completed")
            self.assertEqual(done_cards[2]["pr_state"], "none")
            # #45はOpen Issueであり過去Closed PR(#199)でdod_prへ誤分類されないことを確認します
            card_45 = next(c for c in snap_online["issue_cards"] if c["issue_number"] == 45)
            self.assertEqual(card_45["kanban_column"], "waiting")
            self.assertEqual(card_45["pr_state"], "none")
            # KPIがOpen PR件数(1)およびOpen Issue件数(2)のみを集計していることを確認します
            self.assertEqual(snap_online["kpi_summary"]["open_prs_count"], 1)
            self.assertEqual(snap_online["kpi_summary"]["open_issues_count"], 2)

            # 2. オンラインでClosed Issueが0件（空配列）かつOpen Issueも0件の時、ローカルcompleted_issues=[26]へ誤フォールバックしないことを検証します
            state_path.write_text(
                json.dumps({"completed_issues": [26], "escalated_issues": [], "in_progress_issues": []}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            snap_zero = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                github_closed_issues_fetcher=lambda _rid: [],
                github_closed_pulls_fetcher=lambda _rid: [],
            )
            # done_prレーンに#26が表示されず0件であり、open_issues_countも0であることを確認します
            self.assertEqual([c for c in snap_zero["issue_cards"] if c["kanban_column"] == "done_pr"], [])
            self.assertEqual(snap_zero["kpi_summary"]["open_issues_count"], 0)

            # 3. closed_pullsのみ例外で失敗しclosed_issuesが成功する場合に、closed_issues表示が継続することを検証します
            def _err_closed_pulls(_rid: str) -> List[Dict[str, Any]]:
                # 例外を送出します
                raise RuntimeError("closed pulls api error")

            # スナップショットを構築します
            snap_partial = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                github_closed_issues_fetcher=lambda _rid: [
                    {"number": 52, "title": "fix: ok closed issue", "state": "closed", "labels": ["bug"], "closed_at": "2026-12-08T10:00:00Z"}
                ],
                github_closed_pulls_fetcher=_err_closed_pulls,
            )
            # #52がdone_prへ表示され、pr_stateはnone、open_issues_countは0であることを確認します
            done_partial = [c for c in snap_partial["issue_cards"] if c["kanban_column"] == "done_pr"]
            self.assertEqual([c["issue_number"] for c in done_partial], [52])
            self.assertEqual(done_partial[0]["pr_state"], "none")
            self.assertEqual(snap_partial["kpi_summary"]["open_issues_count"], 0)

            # 4. オフライン時（fetch_github=False）はローカルcompleted_issues=[26]へ安全フォールバックすることを検証します
            snap_offline = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # ローカル補完#26がdone_prに表示されることを確認します
            done_offline = [c for c in snap_offline["issue_cards"] if c["kanban_column"] == "done_pr"]
            self.assertEqual([c["issue_number"] for c in done_offline], [26])
            self.assertEqual(done_offline[0]["title"], "Issue #26")

            # 5. 実API障害時にローカルへ安全フォールバックし、テレメトリへエラー記録しつつTTLキャッシュを空配列で汚染しないことを検証します
            self._clear_github_cache()
            # open/closed通信が失敗する環境をモックします
            with mock.patch("autonomous_gui_server.fetch_open_issues_from_github", return_value=[]):
                # pullsも空とします
                with mock.patch("autonomous_gui_server.fetch_open_pulls_from_github", return_value=[]):
                    # closed_issuesとclosed_pullsが例外送出する状態を模擬します
                    with mock.patch("autonomous_gui_server.fetch_closed_issues_from_github", side_effect=RuntimeError("offline")):
                        with mock.patch("autonomous_gui_server.fetch_closed_pulls_from_github", side_effect=RuntimeError("offline")):
                            # スナップショットを構築します
                            snap_err = build_dashboard_snapshot(
                                repo_root=root,
                                state_json_path=state_path,
                                fetch_github=True,
                            )
            # ローカル#26へフォールバックしていることを確認します
            self.assertEqual([c["issue_number"] for c in snap_err["issue_cards"] if c["kanban_column"] == "done_pr"], [26])
            # テレメトリへerrorが記録され、_GITHUB_CACHEへclosed_issuesが空配列キャッシュされていないことを確認します
            tel = get_github_api_telemetry_snapshot()
            self.assertEqual(tel["entries"]["closed_issues:N-Y-Public/marp-slide-mcp"]["last_source"], "error")
            with _GITHUB_CACHE_LOCK:
                # キャッシュ汚染されていないことを検証します
                self.assertNotIn("closed_issues:N-Y-Public/marp-slide-mcp", _GITHUB_CACHE)
                self.assertNotIn("closed_pulls:N-Y-Public/marp-slide-mcp", _GITHUB_CACHE)


# @test TEST-IT-022
# マルチリポジトリ・TTLキャッシュ・GET /api/v1/overview・SSE・Q-09の結合テストクラスです
class TestKanbanDoneLaneMultiRepoAndHttpIntegration(unittest.TestCase):
    # AC-5: マルチリポジトリ切替・TTLキャッシュ・HTTP/SSEエンドポイント連携とQ-09非露出を検証します
    def test_multi_repo_ttl_cache_overview_and_sse_integration(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # キャッシュを初期化します
        with _GITHUB_CACHE_LOCK:
            # キャッシュ辞書を空にします
            _GITHUB_CACHE.clear()
            # テレメトリ辞書を空にします
            _GITHUB_API_TELEMETRY.clear()
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            root = Path(tmp_dir).resolve()
            # テンプレートと設定ファイルを配置します
            _prepare_temp_repo(root)
            # 2リポジトリ構成へ設定ファイルを更新します
            cfg_path = root / "scripts" / "autonomous_config.json"
            cfg_data = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg_data["gui_server"]["github_cache_ttl_seconds"] = 60
            cfg_data["repositories"] = [
                {
                    "repo_id": "N-Y-Public/marp-slide-mcp",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 1,
                    "active_agent_provider": "antigravity",
                    "model_name": "",
                    "thinking_level": "default",
                    "env_policy": "local-vm",
                    "state_file_path": "docs/reports/daemon_state.json",
                },
                {
                    "repo_id": "N-Y-Public/second-repo",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 1,
                    "active_agent_provider": "claude-code",
                    "model_name": "sonnet",
                    "thinking_level": "default",
                    "env_policy": "cloud",
                    "state_file_path": "docs/reports/second_state.json",
                },
            ]
            cfg_path.write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")

            # リポジトリ別の古いローカル残骸状態ファイルを作成します
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "reports" / "daemon_state.json").write_text(json.dumps({"completed_issues": [26]}), encoding="utf-8")
            (root / "docs" / "reports" / "second_state.json").write_text(json.dumps({"completed_issues": [9]}), encoding="utf-8")

            # モックAPIコール回数を記録します
            call_counts: Dict[str, int] = {"closed_issues": 0, "closed_pulls": 0}

            # URLに応じたモックClosed Issue/PR関数を定義します
            def _mock_closed_issues(repo_root: Path, github_repo: str = "", limit: int = 10, raise_on_error: bool = False) -> List[Dict[str, Any]]:
                # 呼び出し回数を加算します
                call_counts["closed_issues"] += 1
                # リポジトリ別に異なるClosed Issueを返却します
                if github_repo == "N-Y-Public/marp-slide-mcp":
                    # 第1リポジトリのClosed Issueを返します
                    return [{"number": 44, "title": "fix: primary repo closed", "state": "closed", "labels": ["bug"], "closed_at": "2026-12-09T01:00:00Z", "updated_at": "2026-12-09T01:00:00Z"}]
                # 第2リポジトリのClosed Issueを返します
                return [{"number": 7, "title": "feat: second repo closed", "state": "closed", "labels": ["feature"], "closed_at": "2026-12-09T00:30:00Z", "updated_at": "2026-12-09T00:30:00Z"}]

            # Closed PRモック関数を定義します
            def _mock_closed_pulls(repo_root: Path, github_repo: str = "", raise_on_error: bool = False) -> List[Dict[str, Any]]:
                # 呼び出し回数を加算します
                call_counts["closed_pulls"] += 1
                # リポジトリ別に異なるMerged PRを返却します
                if github_repo == "N-Y-Public/marp-slide-mcp":
                    # PR #88を返します
                    return [{"number": 88, "title": "Merged #44", "state": "merged", "head_ref": "fix/issue-44", "linked_issues": [44]}]
                # PR #12を返します
                return [{"number": 12, "title": "Merged #7", "state": "merged", "head_ref": "feat/issue-7", "linked_issues": [7]}]

            # Open Issue/PRは空、Closed Issue/PRはキャッシュ経由関数を使用するモック環境でHTTP検証を実行します
            with mock.patch("autonomous_gui_server.fetch_open_issues_from_github", return_value=[]):
                with mock.patch("autonomous_gui_server.fetch_open_pulls_from_github", return_value=[]):
                    with mock.patch("autonomous_gui_server.fetch_closed_issues_from_github", side_effect=_mock_closed_issues):
                        with mock.patch("autonomous_gui_server.fetch_closed_pulls_from_github", side_effect=_mock_closed_pulls):
                            # 1回目: ALLリポジトリをhandle_gui_http_request経由で取得します
                            st_all, _ct, body_all, _hdr = handle_gui_http_request(
                                method="GET",
                                raw_path="/api/v1/overview?repo=ALL",
                                headers={"Authorization": "Bearer test-gui-tok-ops"},
                                body_bytes=b"",
                                repo_root=root,
                                fetch_github=True,
                            )
                            # 200および両リポジトリのClosed Issueのみ（#26/#9なし）を確認します
                            self.assertEqual(st_all, 200)
                            ov_all = json.loads(body_all.decode("utf-8"))
                            self.assertEqual([(c["repo_id"], c["issue_number"], c["pr_number"], c["pr_state"]) for c in ov_all["issue_cards"]], [
                                ("N-Y-Public/marp-slide-mcp", 44, 88, "merged"),
                                ("N-Y-Public/second-repo", 7, 12, "merged"),
                            ])
                            # 2回目: 単一リポジトリフィルタで呼び出し、TTLキャッシュヒットにより実取得回数が増えないことを確認します
                            st_one, _ct2, body_one, _hdr2 = handle_gui_http_request(
                                method="GET",
                                raw_path="/api/v1/overview?repo=N-Y-Public/second-repo",
                                headers={"Authorization": "Bearer test-gui-tok-ops"},
                                body_bytes=b"",
                                repo_root=root,
                                fetch_github=True,
                            )
                            self.assertEqual(st_one, 200)
                            ov_one = json.loads(body_one.decode("utf-8"))
                            self.assertEqual([c["issue_number"] for c in ov_one["issue_cards"]], [7])
                            # TTLキャッシュヒットにより実呼び出しは2リポジトリ初回分（2回）のままであることを確認します
                            self.assertEqual(call_counts["closed_issues"], 2)
                            self.assertEqual(call_counts["closed_pulls"], 2)

                            # テレメトリスナップショットにclosed_issues/closed_pullsが記録されていることを確認します
                            tel = get_github_api_telemetry_snapshot()
                            self.assertIn("closed_issues:N-Y-Public/marp-slide-mcp", tel["entries"])
                            self.assertIn("closed_pulls:N-Y-Public/second-repo", tel["entries"])
                            self.assertEqual(tel["entries"]["closed_issues:N-Y-Public/second-repo"]["cache_hit_count"], 1)

            # ループバック実HTTPサーバーでもカスタムClosedフェッチャーが /api/v1/overview および /api/v1/events?once=1 へ伝播することを検証します
            httpd = create_gui_http_server(
                repo_root=root,
                host="127.0.0.1",
                port=0,
                fetch_github=True,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                github_closed_issues_fetcher=lambda rid: (
                    [{"number": 60, "title": "fix: server closed", "state": "closed", "labels": ["bug"], "closed_at": "2026-12-09T01:10:00Z"}]
                    if rid == "N-Y-Public/marp-slide-mcp"
                    else []
                ),
                github_closed_pulls_fetcher=lambda rid: (
                    [{"number": 160, "title": "Merged #60", "state": "merged", "linked_issues": [60]}]
                    if rid == "N-Y-Public/marp-slide-mcp"
                    else []
                ),
            )
            # 割り当てポートを取得します
            port = httpd.server_address[1]
            # サーバー待受スレッドを起動します
            srv_thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
            srv_thread.start()
            # 終了時に必ずサーバーを停止します
            try:
                # /api/v1/overview 応答を検証します
                _ov_req = urllib.request.Request(f"http://127.0.0.1:{port}/api/v1/overview?repo=ALL", headers={"Authorization": "Bearer test-gui-tok-ops"})
                with urllib.request.urlopen(_ov_req, timeout=5) as resp_ov:
                    # レスポンス本文を解析します
                    ov_text = resp_ov.read().decode("utf-8")
                    ov_json = json.loads(ov_text)
                    self.assertEqual([c["issue_number"] for c in ov_json["issue_cards"]], [60])
                    self.assertEqual(ov_json["issue_cards"][0]["pr_state"], "merged")
                    self.assertNotIn(str(root), ov_text)
                # /api/v1/events?once=1 SSE応答を検証します
                _sse_req = urllib.request.Request(f"http://127.0.0.1:{port}/api/v1/events?once=1", headers={"Authorization": "Bearer test-gui-tok-ops"})
                with urllib.request.urlopen(_sse_req, timeout=5) as resp_sse:
                    # SSEデータ行を抽出します
                    sse_text = resp_sse.read().decode("utf-8")
                    self.assertIn("event: snapshot", sse_text)
                    self.assertIn('"issue_number": 60', sse_text)
                    self.assertNotIn(str(root), sse_text)
            finally:
                # サーバーを安全停止します
                httpd.shutdown()
                httpd.server_close()


# @test TEST-ST-034
# フロントエンド完了カード表記整合および変更4ファイルのQ-09静的衛生総合テストクラスです
class TestKanbanDoneLaneFrontendAndQ09System(unittest.TestCase):
    # AC-6, AC-7: gui/app.jsのbuildMinimalCardHtml実動作と変更全ファイルのQ-09衛生を検証します
    def test_frontend_done_card_labels_and_q09_hygiene(self) -> None:
        # gui/app.jsから対象関数群を読み込んでbuildMinimalCardHtmlをNode.jsで実評価します
        app_js_path = REPO_ROOT / "gui" / "app.js"
        # Node.js検証スクリプトを構築します
        node_script = (
            "const fs = require('fs');\n"
            "const vm = require('vm');\n"
            "const src = fs.readFileSync(process.argv[1], 'utf8');\n"
            "const ctx = { console };\n"
            "vm.createContext(ctx);\n"
            "const fns = ['escapeHtml', 'formatDuration', 'getStatusLedClass', 'buildMinimalCardHtml'];\n"
            "for (const fn of fns) {\n"
            "  const m = src.match(new RegExp('function ' + fn + '\\\\([\\\\s\\\\S]*?\\\\n\\\\}'));\n"
            "  if (!m) throw new Error('Missing function: ' + fn);\n"
            "  vm.runInContext(m[0], ctx);\n"
            "}\n"
            "const out = {\n"
            "  doneNoPrZero: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 51, title: 'Closed no PR', current_stage: 'completed', stage_status: 'passed', progress_percent: 100, pr_number: null, pr_state: 'none', elapsed_seconds: 0 }),\n"
            "  doneNoPrHist: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 51, title: 'Closed with hist', current_stage: 'completed', stage_status: 'passed', progress_percent: 100, pr_number: null, pr_state: 'none', elapsed_seconds: 120 }),\n"
            "  doneMergedPrZero: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 52, title: 'Closed merged PR', current_stage: 'completed', stage_status: 'passed', progress_percent: 100, pr_number: 45, pr_state: 'merged', elapsed_seconds: 0 }),\n"
            "  doneMergedPrHist: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 52, title: 'Closed merged PR hist', current_stage: 'completed', stage_status: 'passed', progress_percent: 100, pr_number: 45, pr_state: 'merged', elapsed_seconds: 120 }),\n"
            "  dodNoPrZero: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 44, title: 'Draft PR ready', current_stage: 'dod_pr', stage_status: 'passed', progress_percent: 88, pr_number: null, pr_state: 'draft', elapsed_seconds: 0 }),\n"
            "  runningStage: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 44, title: 'Running', current_stage: 'stage_b', stage_status: 'running', progress_percent: 70, pr_number: null, pr_state: 'none', elapsed_seconds: 125 }),\n"
            "  waitingStage: ctx.buildMinimalCardHtml({ repo_id: 'N-Y-Public/marp-slide-mcp', issue_number: 45, title: 'Waiting', current_stage: 'open_queue', stage_status: 'waiting', progress_percent: 0, pr_number: null, pr_state: 'none', elapsed_seconds: 0 }),\n"
            "};\n"
            "console.log(JSON.stringify(out));\n"
        )
        # Node.jsサブプロセスを実行します
        proc = subprocess.run(
            ["node", "-e", node_script, str(app_js_path)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        # 終了コード0を確認します
        self.assertEqual(proc.returncode, 0, proc.stderr)
        # 出力JSONを解析します
        rendered = json.loads(proc.stdout)
        # PRなしcompletedカード（elapsed 0および120）が「待機中」ではなく「完了」となることを確認します
        self.assertIn(">完了</span>", rendered["doneNoPrZero"])
        self.assertNotIn("待機中", rendered["doneNoPrZero"])
        self.assertIn(">完了</span>", rendered["doneNoPrHist"])
        # Merged PR紐付けcompletedカード（elapsed 0および120）が PR #45 (merged) となることを確認します
        self.assertIn(">PR #45 (merged)</span>", rendered["doneMergedPrZero"])
        self.assertIn(">PR #45 (merged)</span>", rendered["doneMergedPrHist"])
        # PRなしdod_prカードが「PR準備済」となることを確認します
        self.assertIn(">PR準備済</span>", rendered["dodNoPrZero"])
        # 進行中カードは経過時間、待機中カードは「待機中」を維持していることを確認します
        self.assertIn(">2m 05s</span>", rendered["runningStage"])
        self.assertIn(">待機中</span>", rendered["waitingStage"])

        # 変更対象4ファイルのQ-09静的衛生検査（ホスト絶対パス・ハングル文字混入ゼロ）を実行します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現です
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 対象ファイル一覧を順次検査します
        for rel_path in (
            "scripts/autonomous_gui_server.py",
            "scripts/autonomous_config.json",
            "gui/app.js",
            "tests/test_autonomous_ops_gui.py",
        ):
            # ファイル内容をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を確認します
            self.assertIsNone(host_path_re.search(content), f"Host path found in {rel_path}")
            # ハングル非混入を確認します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# PBI-056: GUIサーバー初期設定の既定モデル動的解決・フォールバック単体テストクラスです（TEST-UT-036）
class TestGuiConfigDefaultModelResolutionUnit(unittest.TestCase):
    # repositories未定義・空配列、model_name省略/null/空文字、未知プロバイダ時の補完を検証します
    def test_load_gui_config_resolves_catalog_default_model_and_fallbacks(self) -> None:
        # 一時ディレクトリを作成して各種設定パターンを検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートパスを生成します
            root = Path(tmpdir)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 設定ファイルパスを定義します
            cfg_path = root / "scripts" / "autonomous_config.json"

            # ケース1: repositories未定義は新SSOTスキーマによりERR-VAL-006で拒否されること
            cfg_path.write_text(
                json.dumps({"daemon": {"poll_interval_seconds": 30}}, ensure_ascii=False),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError) as empty_ctx:
                load_gui_config(root)
            self.assertIn("ERR-VAL-006", str(empty_ctx.exception))

            # ケース2: model_name省略・None・明示空文字・未知プロバイダを混在させて検証します
            cfg_path.write_text(
                json.dumps(
                    {
                        "daemon": {"poll_interval_seconds": 30},
                        "repositories": [
                            {"repo_id": "N-Y-Public/omitted", "active_agent_provider": "antigravity", "state_file_path": "docs/reports/omitted_state.json"},
                            {"repo_id": "N-Y-Public/null-model", "active_agent_provider": "antigravity", "model_name": None, "state_file_path": "docs/reports/null_model_state.json"},
                            {"repo_id": "N-Y-Public/empty-model", "active_agent_provider": "antigravity", "model_name": "", "state_file_path": "docs/reports/empty_model_state.json"},
                            {"repo_id": "N-Y-Public/unknown-prov", "active_agent_provider": "unknown-provider", "state_file_path": "docs/reports/unknown_prov_state.json"},
                        ],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            # 設定を読み込みます
            cfg_mixed = load_gui_config(root)
            # 各エントリのmodel_nameが仕様どおり解決されていることを確認します
            by_id = {r["repo_id"]: r for r in cfg_mixed["repositories"]}
            # 省略時はカタログ既定値""となることを確認します
            self.assertEqual(by_id["N-Y-Public/omitted"]["model_name"], "")
            # None指定時は"None"文字列化せず""へフォールバックすることを確認します
            self.assertEqual(by_id["N-Y-Public/null-model"]["model_name"], "")
            # 明示空文字はそのまま""として保持されることを確認します
            self.assertEqual(by_id["N-Y-Public/empty-model"]["model_name"], "")
            # 未知プロバイダ省略時は例外送出せず安全フォールバック""となることを確認します
            self.assertEqual(by_id["N-Y-Public/unknown-prov"]["model_name"], "")

    # _evaluate_sessions_with_auto_quarantineでモデル名省略・None時にGemini 3.8やNoneが混入しないことを検証します
    def test_evaluate_sessions_fallback_excludes_legacy_model_name(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートパスを生成します
            root = Path(tmpdir)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 空状態ファイルを書き込みます
            state_path.write_text(json.dumps({"sandbox_events": []}), encoding="utf-8")
            # モデル名を持たないセッションとリポジトリ設定で4層境界検査を実行します
            inspected_list, _, _, _ = _evaluate_sessions_with_auto_quarantine(
                repo_root=root,
                repo_id="N-Y-Public/marp-slide-mcp",
                repo_entry={"repo_id": "N-Y-Public/marp-slide-mcp", "env_policy": "local-vm", "model_name": None},
                repo_state={
                    "active_sessions": [
                        {
                            "session_id": "sess-no-model",
                            "repo_id": "N-Y-Public/marp-slide-mcp",
                            "issue_number": 68,
                            "agent_role": "ROLE-DEV",
                            "model_name": None,
                            "env_type": "local-vm",
                        }
                    ],
                    "sandbox_events": [],
                },
                repo_state_path=state_path,
                sandbox_policy={"require_docker_isolation": True, "allow_host_local_mode": False, "auto_quarantine_on_escape": False, "max_audit_events": 50},
                current_dt=datetime(2026, 12, 16, 0, 0, 0, tzinfo=JST),
                runtime_daemon={"execution_mode": "local-vm"},
            )
            # 検査結果が1件返却され、agent_and_modelに旧モデル名や"None"が含まれないことを確認します
            self.assertEqual(len(inspected_list), 1)
            self.assertNotIn("Gemini 3.8", inspected_list[0]["agent_and_model"])
            self.assertNotIn("None", inspected_list[0]["agent_and_model"])


# PBI-056: GUIサーバー旧デフォルトモデル整理・Q-09衛生総合テストクラスです（TEST-ST-044）
class TestGuiConfigLegacyModelCleanupSystem(unittest.TestCase):
    # GET /api/v1/configの返却値・実ソース非残存・Q-09静的衛生を検証します
    def test_get_config_no_legacy_default_model_and_q09_hygiene(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 一時ディレクトリでGET /api/v1/configを呼び出します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートパスを生成します
            root = Path(tmpdir)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # model_name省略の最小SSOT設定を書き込みます
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "daemon": {"poll_interval_seconds": 30},
                        "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "active_agent_provider": "antigravity", "state_file_path": "docs/reports/daemon_state.json"}],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            # HTTPリクエストハンドラ経由でGET /api/v1/configを実行します
            status_code, _ct, body_bytes, _hdr = handle_gui_http_request(
                repo_root=root,
                method="GET",
                raw_path="/api/v1/config",
                headers={"Authorization": "Bearer test-gui-tok-ops"},
                body_bytes=b"",
            )
            # HTTP 200で返却されることを確認します
            self.assertEqual(status_code, 200)
            # レスポンスJSONを解析します
            payload = json.loads(body_bytes.decode("utf-8"))
            # 補完されたmodel_nameが"Gemini 3.8"ではなくカタログの有効IDに含まれることを確認します
            catalog_ids = [m.get("id") for m in payload["agent_providers_catalog"]["antigravity"]["models"]]
            repo_model = payload["repositories"][0]["model_name"]
            self.assertNotEqual(repo_model, "Gemini 3.8")
            self.assertIn(repo_model, catalog_ids)

        # scripts/autonomous_gui_server.pyに"Gemini 3.8"が残存していないことを確認します
        gui_server_src = (REPO_ROOT / "scripts" / "autonomous_gui_server.py").read_text(encoding="utf-8")
        self.assertNotIn("Gemini 3.8", gui_server_src)

        # 変更対象ファイルのQ-09静的衛生検査（ホスト絶対パス・ハングル文字混入ゼロ）を実行します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現です
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 対象ファイルを順次走査します
        for rel_path in (
            "scripts/autonomous_gui_server.py",
            "tests/test_autonomous_ops_gui.py",
        ):
            # UTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を確認します
            self.assertIsNone(host_path_re.search(content), f"Host path found in {rel_path}")
            # ハングル文字非混入を確認します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# @test TEST-IT-040
# PBI-065: 自動隔離・手動隔離での親デーモン誤殺防止と不正pid拒否(ERR-VAL-006)結合テストクラスです
class TestQuarantineParentDaemonProtectionIntegration(unittest.TestCase):
    # daemon_in_process・親PID重複・worker_subprocess各パターンで親デーモン非停止および子ワーカー限定停止を検証します
    def test_auto_and_manual_quarantine_protect_parent_daemon_and_validate_pid(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 待機とシグナル定数確認用モジュールをインポートします
        import signal
        # 一時作業ディレクトリを作成してHTTP隔離ハンドラ・自動隔離関数を結合検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを設定します
            root = Path(tmp_dir)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 自動隔離有効およびDocker必須ポリシーを設定します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                        "sandbox_monitor": {"auto_quarantine_on_escape": True, "require_docker_isolation": True},
                    }
                ),
                encoding="utf-8",
            )
            # 稼働中親デーモンPIDをdaemon.pid.jsonへ登録します
            parent_pid = 55555
            # daemon.pid.jsonを書き込みます
            (state_path.parent / "daemon.pid.json").write_text(
                json.dumps({"pid": parent_pid, "managed_by_gui": False}),
                encoding="utf-8",
            )
            # daemon_in_processかつESCAPE_DETECTEDとなるセッションを初期状態として準備します
            base_state: Dict[str, Any] = {
                "in_progress_issues": [71],
                "escalated_issues": [],
                "sandbox_events": [],
                "active_sessions": [
                    {
                        "session_id": "sess-inproc-71",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 71,
                        "current_stage": "dod",
                        "runtime_state": "RUNNING",
                        "daemon_pid": parent_pid,
                        "worker_pid": None,
                        "pid_kind": "daemon_in_process",
                        "pid": parent_pid,
                        "referenced_paths": ["../../etc/passwd"],
                    }
                ],
            }

            # 1. auto_quarantine_on_escape=Trueでもstop_managed_daemonおよび親PIDへのos.killが呼ばれないことを検証します
            with mock.patch("autonomous_gui_server.stop_managed_daemon") as stop_mock, mock.patch(
                "sandbox_monitor.os.kill"
            ) as kill_mock:
                # 自動隔離評価を実行します
                inspected, new_state, _by_issue, mutated = _evaluate_sessions_with_auto_quarantine(
                    repo_root=root,
                    repo_id="N-Y-Public/marp-slide-mcp",
                    repo_entry={"repo_id": "N-Y-Public/marp-slide-mcp"},
                    repo_state=base_state,
                    repo_state_path=state_path,
                    sandbox_policy={"auto_quarantine_on_escape": True, "require_docker_isolation": True},
                    current_dt=datetime(2026, 12, 19, 14, 30, tzinfo=JST),
                    runtime_daemon={"running": True, "pid": parent_pid, "execution_mode": "docker-isolated"},
                )
                # stop_managed_daemonもos.killも一切呼ばれないことを確認します
                stop_mock.assert_not_called()
                kill_mock.assert_not_called()
                # セッション状態自体はQUARANTINEDへ移行していることを確認します
                self.assertTrue(mutated)
                self.assertEqual(inspected[0]["runtime_state"], "QUARANTINED")
                self.assertIn(71, new_state["escalated_issues"])

            # 2. worker_subprocess(worker_pid=66666)の場合は独立ワーカーPIDのみにSIGTERMが送信されることを検証します
            worker_state: Dict[str, Any] = {
                "in_progress_issues": [71],
                "escalated_issues": [],
                "sandbox_events": [],
                "active_sessions": [
                    {
                        "session_id": "sess-subproc-71",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 71,
                        "current_stage": "B4-Impl",
                        "runtime_state": "RUNNING",
                        "daemon_pid": parent_pid,
                        "worker_pid": 66666,
                        "pid_kind": "worker_subprocess",
                        "pid": 66666,
                        "referenced_paths": ["../../etc/passwd"],
                    }
                ],
            }
            # 独立ワーカーのみSIGTERM送出されることを確認します
            with mock.patch("autonomous_gui_server.stop_managed_daemon") as stop_mock, mock.patch(
                "sandbox_monitor.os.kill"
            ) as kill_mock:
                # 自動隔離評価を実行します
                _evaluate_sessions_with_auto_quarantine(
                    repo_root=root,
                    repo_id="N-Y-Public/marp-slide-mcp",
                    repo_entry={"repo_id": "N-Y-Public/marp-slide-mcp"},
                    repo_state=worker_state,
                    repo_state_path=state_path,
                    sandbox_policy={"auto_quarantine_on_escape": True, "require_docker_isolation": True},
                    current_dt=datetime(2026, 12, 19, 14, 31, tzinfo=JST),
                    runtime_daemon={"running": True, "pid": parent_pid, "execution_mode": "docker-isolated"},
                )
                # stop_managed_daemonは呼ばれないことを確認します
                stop_mock.assert_not_called()
                # os.killはワーカーPID66666に対してのみ呼ばれることを確認します
                kill_mock.assert_called_once_with(66666, signal.SIGTERM)

            # 3. POST /api/v1/environments/{session_id}/quarantine の不正pid拒否・省略解決・親保護を検証します
            state_path.write_text(json.dumps(worker_state), encoding="utf-8")
            # bool・負整数・文字列・0はいずれもHTTP 400 ERR-VAL-006となることを確認します
            for bad_pid in (True, False, -1, 0, "66666"):
                # 不正PIDで手動隔離APIを呼び出します
                code, _ct, body_b, _hdr = handle_gui_http_request(
                    repo_root=root,
                    state_json_path=state_path,
                    method="POST",
                    raw_path="/api/v1/environments/sess-subproc-71/quarantine",
                    headers={"Authorization": "Bearer test-gui-tok-ops"},
                    body_bytes=json.dumps({"issue_number": 71, "pid": bad_pid}).encode("utf-8"),
                )
                # HTTP 400 ERR-VAL-006応答を確認します
                self.assertEqual(code, 400)
                self.assertEqual(json.loads(body_b.decode("utf-8"))["error_code"], "ERR-VAL-006")

            # 明示的に親デーモンPIDを送信した場合はSIGTERM送出0回かつskipped_daemon_pidで保護されることを確認します
            with mock.patch("sandbox_monitor.is_pid_alive", return_value=True), mock.patch(
                "sandbox_monitor.os.kill"
            ) as kill_mock:
                # 親デーモンPIDを指定して手動隔離APIを呼び出します
                code, _ct, body_b, _hdr = handle_gui_http_request(
                    repo_root=root,
                    state_json_path=state_path,
                    method="POST",
                    raw_path="/api/v1/environments/sess-subproc-71/quarantine",
                    headers={"Authorization": "Bearer test-gui-tok-ops"},
                    body_bytes=json.dumps({"issue_number": 71, "pid": parent_pid}).encode("utf-8"),
                )
                # HTTP 200で親デーモン非停止のまま記録されることを確認します
                self.assertEqual(code, 200)
                # signal 0生存確認を除き終了シグナル(SIGTERM等)が一切呼ばれていないことを確認します
                term_calls = [c for c in kill_mock.call_args_list if c.args[1] != 0]
                self.assertEqual(term_calls, [])
                # skipped_daemon_pid注記を確認します
                self.assertEqual(json.loads(body_b.decode("utf-8"))["process_note"], "skipped_daemon_pid")

            # pid省略時はworker_subprocessのworker_pid(66666)を解決して停止することを確認します
            with mock.patch("sandbox_monitor.is_pid_alive", return_value=True), mock.patch(
                "sandbox_monitor.os.kill"
            ) as kill_mock:
                # pid未指定で手動隔離APIを呼び出します
                code, _ct, body_b, _hdr = handle_gui_http_request(
                    repo_root=root,
                    state_json_path=state_path,
                    method="POST",
                    raw_path="/api/v1/environments/sess-subproc-71/quarantine",
                    headers={"Authorization": "Bearer test-gui-tok-ops"},
                    body_bytes=json.dumps({"issue_number": 71}).encode("utf-8"),
                )
                # HTTP 200かつワーカーPID66666のみSIGTERM送出されることを確認します
                self.assertEqual(code, 200)
                # signal 0生存確認を除きSIGTERMが66666に対してのみ送出されたことを確認します
                term_calls = [c for c in kill_mock.call_args_list if c.args[1] != 0]
                self.assertEqual(term_calls, [mock.call(66666, signal.SIGTERM)])


# @test TEST-ST-065
# 外部クローズ済み進行中Issueに対するGUI表示・KPI整合・TTLキャッシュ非汚染・オフライン補完維持の総合テストクラスです
class TestClosedIssueReconcileGuiSystem(unittest.TestCase):
    # AC-6・AC-7: 死亡PID残留非表示・混在保護・隔離保持・正常[]時0件・キャッシュ非汚染・Q-09衛生を検証します
    def test_gui_closed_issue_reconcile_display_cache_and_q09(self) -> None:
        # 一時ディレクトリでGUIスナップショット挙動を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            root = Path(tmp_dir)
            # 状態JSONパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # テスト用の混在状態を定義します（41: 死亡残留、42: 生存+死亡混在、43: runtime_state="QUARANTINED"単体、44: 異repo生存、45: 保留中）
            initial_state = {
                "in_progress_issues": [41, 42, 43, 44],
                "completed_issues": [],
                "escalated_issues": [45],
                "active_sessions": [
                    {"session_id": "s-41-dead", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 41, "runtime_state": "RUNNING", "pid": 99991, "env_type": "local-vm"},
                    {"session_id": "s-42-alive", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 42, "runtime_state": "RUNNING", "worker_pid": 55555, "pid": 55555, "env_type": "local-vm"},
                    {"session_id": "s-42-dead-last", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 42, "runtime_state": "RUNNING", "worker_pid": 99992, "pid": 99992, "env_type": "local-vm"},
                    {"session_id": "s-43-quar", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 43, "runtime_state": "QUARANTINED", "pid": 99993, "env_type": "local-vm"},
                    {"session_id": "s-44-other-alive", "repo_id": "other/repo", "issue_number": 44, "runtime_state": "RUNNING", "worker_pid": 55556, "pid": 55556, "env_type": "local-vm"},
                ],
                "sandbox_events": [],
            }
            # 比較用に保存前のJSON文字列を保持します
            state_text_before = json.dumps(initial_state, ensure_ascii=False, indent=2)
            # 状態JSONファイルを書き出します
            state_path.write_text(state_text_before, encoding="utf-8")

            # 1. オンライン正常[]（Open Issue 0件）時は41除外・42生存保護・43隔離表示・44異repo横断保護撤廃・45保留保護を確認します（HC-78-01/03案A）
            with mock.patch("autonomous_gui_server.is_pid_alive", side_effect=lambda p: p in {55555, 55556}):
                # ダッシュボードスナップショットを構築します
                snap_online = build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=True,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                    github_closed_issues_fetcher=lambda _rid: [],
                    github_closed_pulls_fetcher=lambda _rid: [],
                )
            # Issue番号別のカード辞書を構築します
            cards_by_num = {int(c["issue_number"]): c for c in snap_online["issue_cards"]}
            # 表示カード番号集合を取得します
            card_nums_online = set(cards_by_num.keys())
            # 外部クローズ済み非生存Issue 41が除外されることを確認します
            self.assertNotIn(41, card_nums_online)
            # 同一Issue混在で生存側を持つIssue 42が実行中表示で保護されることを確認します
            self.assertIn(42, card_nums_online)
            self.assertEqual(cards_by_num[42]["display_status"], "実行中")
            # runtime_state="QUARANTINED"単体（quarantinedフラグなし）のIssue 43が隔離表示されることを確認します
            self.assertIn(43, card_nums_online)
            self.assertEqual(cards_by_num[43]["display_status"], "隔離")
            self.assertEqual(cards_by_num[43]["stage_status"], "escalated")
            # 異repo_id生存RUNNINGのみのIssue 44はHC-78-01/03案Aにより自repo保護対象外となることを確認します
            self.assertNotIn(44, card_nums_online)
            # 保留中Issue 45が保護されることを確認します
            self.assertIn(45, card_nums_online)
            # 正常Open 0件時にopen_issues_countが0となることを確認します
            self.assertEqual(snap_online["repositories"][0]["open_issues_count"], 0)
            # 実効進行中件数が42の1件であることを確認します
            self.assertEqual(snap_online["repositories"][0]["in_progress_count"], 1)
            # 全体稼働ワーカー件数が1件であることを確認します
            self.assertEqual(snap_online["kpi_summary"]["active_workers_count"], 1)
            # HC-76-03案A: GUIはdaemon_state.jsonを書き換えないことを確認します
            self.assertEqual(state_path.read_text(encoding="utf-8"), state_text_before)

            # 2. fetch_github=False時は従来のローカル補完表示を維持することを確認します
            with mock.patch("autonomous_gui_server.is_pid_alive", return_value=False):
                # オフライン条件でスナップショットを構築します
                snap_offline = build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                    github_closed_issues_fetcher=lambda _rid: [],
                    github_closed_pulls_fetcher=lambda _rid: [],
                )
            # オフライン時はIssue 41の補完表示が維持されることを確認します
            card_nums_offline = {int(c["issue_number"]) for c in snap_offline["issue_cards"]}
            # Issue 41が存在することを検証します
            self.assertIn(41, card_nums_offline)

            # 3. API取得失敗時にTTLキャッシュへ[]が汚染保存されないことを確認します
            # TTLキャッシュ変数とロックを読み込みます
            from autonomous_gui_server import _GITHUB_CACHE, _GITHUB_CACHE_LOCK
            # テスト前にキャッシュを初期化します
            with _GITHUB_CACHE_LOCK:
                # 既存エントリをすべて消去します
                _GITHUB_CACHE.clear()
            # API失敗モック下でスナップショット構築を実行します
            with mock.patch("autonomous_gui_server.fetch_open_issues_from_github", side_effect=RuntimeError("gh down")):
                # スナップショットを構築します
                build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=True,
                    github_prs_fetcher=lambda _rid: [],
                    github_closed_issues_fetcher=lambda _rid: [],
                    github_closed_pulls_fetcher=lambda _rid: [],
                )
            # issuesキャッシュキーが作成されていないことを検証します
            with _GITHUB_CACHE_LOCK:
                # issues用キャッシュキーのみ抽出します
                cached_issue_keys = [k for k in _GITHUB_CACHE.keys() if ":issues" in k or k.startswith("issues:")]
            # 空配列キャッシュ汚染が0件であることを確認します
            self.assertEqual(cached_issue_keys, [])

        # 4. Q-09衛生検査：変更4ファイルにホスト絶対パス・ハングル文字・秘密鍵マーカが0件であることを確認します
        # 共通検証SSOTモジュールから正規表現定数を読み込みます
        from validation_rules_ssot import HANGUL_PATTERN, HOST_PATH_PATTERN, PRIVATE_KEY_PATTERN
        # 変更対象4ファイルを走査します
        for rel_path in (
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_gui_server.py",
            "tests/test_autonomous_dev_system.py",
            "tests/test_autonomous_ops_gui.py",
        ):
            # UTF-8でファイル本文を読み込みます
            text_val = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を検証します
            self.assertIsNone(HOST_PATH_PATTERN.search(text_val), f"Host path in {rel_path}")
            # ハングル文字非混入を検証します
            self.assertIsNone(HANGUL_PATTERN.search(text_val), f"Hangul in {rel_path}")
            # 秘密鍵マーカ非混入を検証します
            self.assertIsNone(PRIVATE_KEY_PATTERN.search(text_val), f"Private key in {rel_path}")


# @test TEST-UT-073
# PBI-081 FN-AUT-218〜221 単体テスト群です
class TestStaleSessionCleanupAndLockReleaseUnit(unittest.TestCase):
    # マルチリポジトリ設定と一時状態ファイルを初期化する補助メソッドです
    def _setup_workspace(self, tmp_dir: str) -> tuple:
        # 一時ルートディレクトリパスを生成します
        root = Path(tmp_dir)
        # 設定ディレクトリを作成します
        (root / "scripts").mkdir(parents=True, exist_ok=True)
        # レポートディレクトリを作成します
        (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
        # リポジトリA状態パスです
        state_a = root / "docs" / "reports" / "daemon_state_a.json"
        # リポジトリB状態パスです
        state_b = root / "docs" / "reports" / "daemon_state_b.json"
        # 2リポジトリ登録済み設定辞書を構築します
        cfg = {
            "daemon": {
                "branch_strategy": "local_stacked",
                "poll_interval_seconds": 30,
            },
            "gui_server": {
                "host": "127.0.0.1",
                "port": 8787,
                "allowed_origins": ["http://127.0.0.1:8787", "http://localhost:8787"],
                "token_env_var": "AUTONOMOUS_GUI_TOKEN",
            },
            "sandbox_monitor": {
                "require_docker_isolation": True,
                "allow_host_local_mode": True,
                "auto_quarantine_on_escape": False,
                "max_audit_events": 3,
            },
            "repositories": [
                {
                    "repo_id": "N-Y-Public/repo-a",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 2,
                    "active_agent_provider": "antigravity",
                    "env_policy": "local-vm",
                    "state_file_path": "docs/reports/daemon_state_a.json",
                },
                {
                    "repo_id": "N-Y-Public/repo-b",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 1,
                    "active_agent_provider": "antigravity",
                    "env_policy": "local-vm",
                    "state_file_path": "docs/reports/daemon_state_b.json",
                },
            ],
        }
        # 設定JSONファイルを書き出します
        (root / "scripts" / "autonomous_config.json").write_text(
            json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        # 構成タプルを返却します
        return root, cfg, state_a, state_b

    # @test TEST-UT-073
    # FN-AUT-218 明示repo_idが暗黙フォールバックせず不正・未登録を拒否することを検証します
    def test_resolve_explicit_target_repo_rejects_unknown_and_invalid(self) -> None:
        # 対象関数をインポートします
        from autonomous_gui_server import _resolve_explicit_target_repo

        # 一時作業領域で検証します
        with tempfile.TemporaryDirectory() as tmp:
            # テスト環境を構築します
            root, cfg, state_a, state_b = self._setup_workspace(tmp)
            # 未指定時は先頭有効リポジトリAが解決されることを確認します
            ent_def, path_def = _resolve_explicit_target_repo(root, cfg, repo_id=None)
            self.assertEqual(ent_def["repo_id"], "N-Y-Public/repo-a")
            self.assertEqual(path_def.resolve(), state_a.resolve())
            # 大文字小文字差のある明示指定でリポジトリBが解決されることを確認します
            ent_b, path_b = _resolve_explicit_target_repo(root, cfg, repo_id="n-y-public/REPO-B")
            self.assertEqual(ent_b["repo_id"], "N-Y-Public/repo-b")
            self.assertEqual(path_b.resolve(), state_b.resolve())
            # 未登録repo_idは暗黙フォールバックせずERR-VAL-006で拒否されることを確認します
            with self.assertRaises(ValueError) as ctx_unknown:
                _resolve_explicit_target_repo(root, cfg, repo_id="N-Y-Public/unknown")
            self.assertIn("ERR-VAL-006", str(ctx_unknown.exception))
            # 不正書式・パストラバーサル・非文字列をERR-VAL-006で拒否することを確認します
            for bad_id in ("../escape", "bad repo", 123, ["a/b"]):
                with self.assertRaises(ValueError) as ctx_bad:
                    _resolve_explicit_target_repo(root, cfg, repo_id=bad_id)
                self.assertIn("ERR-VAL-006", str(ctx_bad.exception))

    # @test TEST-UT-073
    # FN-AUT-219 の5段階stale_reason優先順位とorphan_lock_count単一定義を検証します
    def test_annotate_sessions_and_in_progress_locks_priority_rules(self) -> None:
        # 対象関数をインポートします
        from autonomous_gui_server import _annotate_sessions_and_build_in_progress_locks

        # テスト用の検査済みセッション一覧を作成します
        inspected = [
            {"session_id": "s-alive", "issue_number": 10, "quarantined": False},
            {"session_id": "s-dead-run", "issue_number": 20, "quarantined": False},
            {"session_id": "s-invalid-pid", "issue_number": 20, "quarantined": False},
            {"session_id": "s-dead-q", "issue_number": 30, "quarantined": True},
        ]
        # 5段階すべての優先順位ケースを網羅する状態辞書を構築します
        state = {
            "in_progress_issues": [10, 20, 30, 40, 50, 60],
            "completed_issues": [50],
            "escalated_issues": [60],
            "active_sessions": [
                {"session_id": "s-alive", "repo_id": "N-Y-Public/repo-a", "issue_number": 10, "worker_pid": 1111, "runtime_state": "RUNNING", "quarantined": False},
                {"session_id": "s-dead-run", "repo_id": "N-Y-Public/repo-a", "issue_number": 20, "worker_pid": 2222, "runtime_state": "RUNNING", "quarantined": False},
                {"session_id": "s-invalid-pid", "repo_id": "N-Y-Public/repo-a", "issue_number": 20, "worker_pid": "oops", "runtime_state": "RUNNING", "quarantined": False},
                {"session_id": "s-dead-q", "repo_id": "N-Y-Public/repo-a", "issue_number": 30, "worker_pid": 3333, "runtime_state": "QUARANTINED", "quarantined": True},
                {"session_id": "s-other-repo", "repo_id": "N-Y-Public/repo-b", "issue_number": 40, "worker_pid": 4444, "runtime_state": "RUNNING", "quarantined": False},
            ],
        }
        # PID 1111 のみ生存とするモック関数で評価します
        meta = _annotate_sessions_and_build_in_progress_locks(
            inspected_sessions=inspected,
            repo_state=state,
            target_repo_id="N-Y-Public/repo-a",
            pid_alive_fn=lambda pid: pid == 1111,
        )
        # Issue番号別ロック辞書へ変換します
        locks_by_no = {lk["issue_number"]: lk for lk in meta["in_progress_locks"]}
        # ① 生存中セッションあり → 非スタール
        self.assertFalse(locks_by_no[10]["is_stale"])
        self.assertEqual(locks_by_no[10]["stale_reason"], "")
        # ② 非隔離RUNNING死亡/無効PID混在 → invalid_pid優先・既定回収可
        self.assertTrue(locks_by_no[20]["is_stale"])
        self.assertTrue(locks_by_no[20]["cleanable_by_default"])
        self.assertEqual(locks_by_no[20]["stale_reason"], "invalid_pid")
        # ③ 隔離済み死亡PIDのみ → quarantined_only・既定回収不可
        self.assertTrue(locks_by_no[30]["is_stale"])
        self.assertFalse(locks_by_no[30]["cleanable_by_default"])
        self.assertEqual(locks_by_no[30]["stale_reason"], "quarantined_only")
        # ④ 異repo_idセッションしかないIssue 40は自repoから見てno_active_session
        self.assertTrue(locks_by_no[40]["is_stale"])
        self.assertTrue(locks_by_no[40]["cleanable_by_default"])
        self.assertEqual(locks_by_no[40]["stale_reason"], "no_active_session")
        # ⑤ completed/escalated配下のIssue 50/60は管理下状態として非スタール
        self.assertFalse(locks_by_no[50]["is_stale"])
        self.assertFalse(locks_by_no[60]["is_stale"])
        # 集計3指標の二重計上がないことを確認します
        self.assertEqual(meta["stale_session_count"], 2)
        self.assertEqual(meta["quarantined_stale_count"], 1)
        self.assertEqual(meta["orphan_lock_count"], 1)
        self.assertEqual(meta["in_progress_count"], 6)

    # @test TEST-UT-073
    # FN-AUT-220 の生存PID/異repo/履歴保護・隔離既定保持/明示削除・0件NO_OPを検証します
    def test_cleanup_stale_sessions_from_gui_safety_and_idempotency(self) -> None:
        # 対象関数とSSE状態をインポートします
        from autonomous_gui_server import _SSE_STATE, cleanup_stale_sessions_from_gui

        # 一時作業領域で検証します
        with tempfile.TemporaryDirectory() as tmp:
            # テスト環境を構築します
            root, cfg, state_a, _state_b = self._setup_workspace(tmp)
            # テスト用の混在状態JSONを保存します
            initial_state = {
                "in_progress_issues": [10, 20, 30, 40, 60],
                "completed_issues": [50],
                "escalated_issues": [60],
                "emitted_reports": ["DR-20261225-AM"],
                "active_sessions": [
                    {"session_id": "s-alive", "repo_id": "N-Y-Public/repo-a", "issue_number": 10, "worker_pid": 1111, "runtime_state": "RUNNING", "quarantined": False},
                    {"session_id": "s-dead", "repo_id": "N-Y-Public/repo-a", "issue_number": 20, "worker_pid": 2222, "runtime_state": "RUNNING", "quarantined": False},
                    {"session_id": "s-invalid", "repo_id": "N-Y-Public/repo-a", "issue_number": 20, "worker_pid": True, "runtime_state": "RUNNING", "quarantined": False},
                    {"session_id": "s-dead-q", "repo_id": "N-Y-Public/repo-a", "issue_number": 30, "worker_pid": 3333, "runtime_state": "QUARANTINED", "quarantined": True},
                    {"session_id": "s-other-repo", "repo_id": "N-Y-Public/repo-b", "issue_number": 99, "worker_pid": 9999, "runtime_state": "RUNNING", "quarantined": False},
                ],
                "sandbox_events": [],
            }
            # 状態JSONを書き出します
            state_a.write_text(json.dumps(initial_state, ensure_ascii=False, indent=2), encoding="utf-8")
            # confirmed欠落・false・非boolはERR-VAL-006で拒否されることを確認します
            for bad_body in ({}, {"confirmed": False}, {"confirmed": "yes"}, []):
                with self.assertRaises(ValueError) as ctx:
                    cleanup_stale_sessions_from_gui(root, cfg, bad_body, state_json_path=state_a)
                self.assertIn("ERR-VAL-006", str(ctx.exception))
            # 実行前SSEバージョンを記録します
            sse_before = _SSE_STATE["version"]
            # 既定(include_quarantined=False)で一括クリーンアップを実行します
            res1 = cleanup_stale_sessions_from_gui(
                root,
                cfg,
                {"confirmed": True, "repo_id": "N-Y-Public/repo-a"},
                state_json_path=state_a,
                pid_alive_fn=lambda pid: pid == 1111,
            )
            # 2件の非隔離死亡/無効PIDセッションとIssue 20,40のみ整理されることを確認します
            self.assertEqual(res1["status"], "CLEANED")
            self.assertEqual(res1["cleaned_count"], 2)
            self.assertEqual(res1["released_issues"], [20, 40])
            self.assertEqual(res1["kept_alive_count"], 1)
            self.assertEqual(res1["kept_quarantined_count"], 1)
            self.assertGreater(_SSE_STATE["version"], sse_before)
            # 保存後状態を読み直して非破壊項目を確認します
            after1 = json.loads(state_a.read_text(encoding="utf-8"))
            self.assertEqual(after1["emitted_reports"], initial_state["emitted_reports"])
            self.assertEqual(after1["completed_issues"], [50])
            self.assertEqual(after1["escalated_issues"], [60])
            self.assertEqual(after1["in_progress_issues"], [10, 30, 60])
            kept_ids = {s["session_id"] for s in after1["active_sessions"]}
            self.assertEqual(kept_ids, {"s-alive", "s-dead-q", "s-other-repo"})
            # 監査イベントがmax_audit_events(3)以内に保たれていることを確認します
            self.assertLessEqual(len(after1["sandbox_events"]), 3)
            self.assertTrue(all(ev["action"] == "STALE_SESSION_CLEANED_BY_GUI" for ev in after1["sandbox_events"]))
            # 2回目の既定実行は0件NO_OPでファイル内容・SSEバージョンが不変であることを確認します
            text_before_noop = state_a.read_text(encoding="utf-8")
            sse_before_noop = _SSE_STATE["version"]
            res_noop = cleanup_stale_sessions_from_gui(
                root,
                cfg,
                {"confirmed": True, "repo_id": "N-Y-Public/repo-a"},
                state_json_path=state_a,
                pid_alive_fn=lambda pid: pid == 1111,
            )
            self.assertEqual(res_noop["status"], "NO_OP")
            self.assertEqual(res_noop["cleaned_count"], 0)
            self.assertEqual(res_noop["released_issues"], [])
            self.assertEqual(state_a.read_text(encoding="utf-8"), text_before_noop)
            self.assertEqual(_SSE_STATE["version"], sse_before_noop)
            # include_quarantined=True指定時は隔離済み死亡PIDとIssue 30も削除されることを確認します
            res2 = cleanup_stale_sessions_from_gui(
                root,
                cfg,
                {"confirmed": True, "repo_id": "N-Y-Public/repo-a", "include_quarantined": True},
                state_json_path=state_a,
                pid_alive_fn=lambda pid: pid == 1111,
            )
            self.assertEqual(res2["status"], "CLEANED")
            self.assertEqual(res2["cleaned_count"], 1)
            self.assertEqual(res2["released_issues"], [30])
            after2 = json.loads(state_a.read_text(encoding="utf-8"))
            self.assertEqual({s["session_id"] for s in after2["active_sessions"]}, {"s-alive", "s-other-repo"})

    # @test TEST-UT-073
    # FN-AUT-221 の入力検証・不在404・生存PID常に拒否（force非対応）・隔離のみNO_OPを検証します
    def test_release_in_progress_lock_from_gui_fail_closed(self) -> None:
        # 対象関数をインポートします
        from autonomous_gui_server import release_in_progress_lock_from_gui

        # 一時作業領域で検証します
        with tempfile.TemporaryDirectory() as tmp:
            # テスト環境を構築します
            root, cfg, state_a, _state_b = self._setup_workspace(tmp)
            # テスト状態を保存します
            initial_state = {
                "in_progress_issues": [10, 20],
                "emitted_reports": ["DR-1"],
                "active_sessions": [
                    {"session_id": "s-alive", "repo_id": "N-Y-Public/repo-a", "issue_number": 10, "worker_pid": 1111, "runtime_state": "RUNNING", "quarantined": False},
                    {"session_id": "s-dead", "repo_id": "N-Y-Public/repo-a", "issue_number": 20, "worker_pid": 2222, "runtime_state": "RUNNING", "quarantined": False},
                    {"session_id": "s-q-only", "repo_id": "N-Y-Public/repo-a", "issue_number": 30, "worker_pid": 3333, "runtime_state": "QUARANTINED", "quarantined": True},
                ],
                "sandbox_events": [],
            }
            state_a.write_text(json.dumps(initial_state, ensure_ascii=False, indent=2), encoding="utf-8")
            # 不正Issue番号をERR-VAL-006で拒否することを確認します
            for bad_no in ("0", "-1", "abc", "01", ""):
                with self.assertRaises(ValueError) as ctx_no:
                    release_in_progress_lock_from_gui(root, cfg, bad_no, {}, state_json_path=state_a)
                self.assertIn("ERR-VAL-006", str(ctx_no.exception))
            # 非文字列および501文字のreasonをERR-VAL-006で拒否することを確認します
            for bad_reason in (123, "a" * 501):
                with self.assertRaises(ValueError) as ctx_r:
                    release_in_progress_lock_from_gui(root, cfg, "20", {"reason": bad_reason}, state_json_path=state_a)
                self.assertIn("ERR-VAL-006", str(ctx_r.exception))
            # 不在Issue番号はFileNotFoundError（ERR-NOT-002）となることを確認します
            with self.assertRaises(FileNotFoundError) as ctx_nf:
                release_in_progress_lock_from_gui(root, cfg, "999", {}, state_json_path=state_a)
            self.assertIn("ERR-NOT-002", str(ctx_nf.exception))
            # 生存PID残存時はforce: trueを付けても常にRuntimeError（ERR-VAL-007）で拒否します
            with self.assertRaises(RuntimeError) as ctx_live:
                release_in_progress_lock_from_gui(
                    root,
                    cfg,
                    "10",
                    {"force": True, "confirmed": True},
                    state_json_path=state_a,
                    pid_alive_fn=lambda pid: pid == 1111,
                )
            self.assertIn("ERR-VAL-007", str(ctx_live.exception))
            self.assertIn("1111", str(ctx_live.exception))
            # 隔離済みセッションのみでin_progress不在時はNO_OPを返却します
            res_noop = release_in_progress_lock_from_gui(
                root,
                cfg,
                "30",
                {"include_quarantined": False},
                state_json_path=state_a,
                pid_alive_fn=lambda pid: pid == 1111,
            )
            self.assertEqual(res_noop["status"], "NO_OP")
            self.assertEqual(res_noop["kept_quarantined_count"], 1)
            # マスク対象となる擬似トークン文字列を動的生成します（Q-09静的検知回避）
            fake_gh_tok = "ghp_" + "secretTokenValue123456"
            # 死亡PIDのIssue 20は正常解除されemitted_reportsが保持され監査ログがマスクされます
            res_rel = release_in_progress_lock_from_gui(
                root,
                cfg,
                "20",
                {"reason": f"cleanup {fake_gh_tok}"},
                state_json_path=state_a,
                pid_alive_fn=lambda pid: pid == 1111,
            )
            self.assertEqual(res_rel["status"], "RELEASED")
            self.assertTrue(res_rel["released_lock"])
            self.assertEqual(res_rel["removed_session_count"], 1)
            after = json.loads(state_a.read_text(encoding="utf-8"))
            self.assertEqual(after["in_progress_issues"], [10])
            self.assertEqual(after["emitted_reports"], initial_state["emitted_reports"])
            self.assertNotIn(fake_gh_tok, after["sandbox_events"][-1]["detail"])
            self.assertEqual(after["sandbox_events"][-1]["action"], "IN_PROGRESS_LOCK_RELEASED_BY_GUI")


# @test TEST-IT-055
# PBI-081 EXT-AUT-008 HTTP認証・Origin・境界値・排他競合・SSE通知結合テスト群です
class TestStaleSessionCleanupAndLockReleaseHttpIntegration(unittest.TestCase):
    # @test TEST-IT-055
    # EXT-AUT-008 の認証/Origin/400/404/409/排他競合/200正常系を検証します
    def test_ext_aut_008_http_contracts_and_concurrency_guard(self) -> None:
        # 対象ハンドラと排他ロックをインポートします
        from autonomous_gui_server import _SSE_STATE, _STATE_ACTION_LOCK, handle_gui_http_request

        # 一時作業領域で検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートディレクトリを設定します
            root = Path(tmp)
            # 必要ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # GUI設定ファイルを保存します
            cfg = {
                "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 30},
                "gui_server": {
                    "host": "127.0.0.1",
                    "port": 8787,
                    "allowed_origins": ["http://127.0.0.1:8787"],
                    "token_env_var": "AUTONOMOUS_GUI_TOKEN",
                },
                "sandbox_monitor": {
                    "require_docker_isolation": True,
                    "allow_host_local_mode": True,
                    "auto_quarantine_on_escape": False,
                    "max_audit_events": 200,
                },
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "local_rel_path": ".",
                        "max_concurrent_issues": 2,
                        "active_agent_provider": "antigravity",
                        "env_policy": "local-vm",
                        "state_file_path": "docs/reports/daemon_state.json",
                    }
                ],
            }
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            # テスト状態ファイルを保存します
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [10, 20, 30],
                        "emitted_reports": ["DR-1"],
                        "active_sessions": [
                            {"session_id": "s-alive", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 10, "worker_pid": 1111, "runtime_state": "RUNNING", "quarantined": False},
                            {"session_id": "s-dead", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 20, "worker_pid": 2222, "runtime_state": "RUNNING", "quarantined": False},
                        ],
                        "sandbox_events": [],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            # 認証トークン有効環境で各異常・正常ケースを検証します（擬似値は動的結合）
            fake_gui_tok = "unit-gui-" + "auth-val"
            auth_hdr = {
                "Authorization": f"Bearer {fake_gui_tok}",
                "Origin": "http://127.0.0.1:8787",
                "Host": "127.0.0.1:8787",
            }
            with mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": fake_gui_tok}), mock.patch(
                "autonomous_gui_server.is_pid_alive", side_effect=lambda pid: pid == 1111
            ):
                # 1. トークン欠落 → 401 ERR-VAL-006
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/cleanup-stale", {"Origin": "http://127.0.0.1:8787"}, b'{"confirmed":true}', root, state_json_path=state_path
                )
                self.assertEqual(st, 401)
                self.assertEqual(json.loads(body)["error_code"], "ERR-VAL-006")
                # 2. 不許可Origin → 403 ERR-VAL-006
                bad_origin = {"Authorization": f"Bearer {fake_gui_tok}", "Origin": "https://evil.example"}
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/cleanup-stale", bad_origin, b'{"confirmed":true}', root, state_json_path=state_path
                )
                self.assertEqual(st, 403)
                self.assertEqual(json.loads(body)["error_code"], "ERR-VAL-006")
                # 3. confirmed欠落 / 不正JSON / 不正issue_number / 未知repo_id → 400 ERR-VAL-006
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/cleanup-stale", auth_hdr, b"{}", root, state_json_path=state_path
                )
                self.assertEqual(st, 400)
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/cleanup-stale", auth_hdr, b"{bad", root, state_json_path=state_path
                )
                self.assertEqual(st, 400)
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/in-progress/01/release", auth_hdr, b"{}", root, state_json_path=state_path
                )
                self.assertEqual(st, 400)
                st, _ct, body, _ex = handle_gui_http_request(
                    "GET", "/api/v1/environments?repo_id=N-Y-Public/nope", auth_hdr, b"", root, state_json_path=state_path
                )
                self.assertEqual(st, 400)
                # 4. 不在Issue番号 → 404 ERR-NOT-002
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/in-progress/999/release", auth_hdr, b"{}", root, state_json_path=state_path
                )
                self.assertEqual(st, 404)
                self.assertEqual(json.loads(body)["error_code"], "ERR-NOT-002")
                # 5. 生存PID残存Issue → 409 ERR-VAL-007
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/in-progress/10/release", auth_hdr, b'{"force":true}', root, state_json_path=state_path
                )
                self.assertEqual(st, 409)
                self.assertEqual(json.loads(body)["error_code"], "ERR-VAL-007")
                # 6. 排他ロック保持中 → 409 ERR-VAL-007
                _STATE_ACTION_LOCK.acquire()
                try:
                    st, _ct, body, _ex = handle_gui_http_request(
                        "POST", "/api/v1/state/cleanup-stale", auth_hdr, b'{"confirmed":true}', root, state_json_path=state_path
                    )
                    self.assertEqual(st, 409)
                    self.assertEqual(json.loads(body)["error_code"], "ERR-VAL-007")
                finally:
                    _STATE_ACTION_LOCK.release()
                # 7. GET /api/v1/environments の拡張フィールドとsummary集計検証
                st, _ct, body, _ex = handle_gui_http_request(
                    "GET", "/api/v1/environments", auth_hdr, b"", root, state_json_path=state_path
                )
                self.assertEqual(st, 200)
                env_payload = json.loads(body)
                self.assertEqual(env_payload["summary"]["stale_session_count"], 1)
                self.assertEqual(env_payload["summary"]["orphan_lock_count"], 1)
                self.assertEqual(env_payload["summary"]["in_progress_count"], 3)
                # 8. 正常cleanup-stale（Issue 20死亡セッション＋Issue 30孤立ロック解放＋SSE更新）
                sse_before = _SSE_STATE["version"]
                st, _ct, body, _ex = handle_gui_http_request(
                    "POST", "/api/v1/state/cleanup-stale", auth_hdr, b'{"confirmed":true}', root, state_json_path=state_path
                )
                self.assertEqual(st, 200)
                c_payload = json.loads(body)
                self.assertEqual(c_payload["status"], "CLEANED")
                self.assertEqual(c_payload["cleaned_count"], 1)
                self.assertEqual(c_payload["released_issues"], [20, 30])
                self.assertGreater(_SSE_STATE["version"], sse_before)


# @test TEST-ST-068
# PBI-081 E2E・GUI静的整合・Q-09衛生総合テスト群です
class TestStaleSessionCleanupAndLockReleaseSystem(unittest.TestCase):
    # @test TEST-ST-068
    # environments/overview集計整合・E2E整理フロー・GUI静的整合・Q-09衛生を検証します
    def test_e2e_stale_visibility_cleanup_and_gui_static_integrity(self) -> None:
        _op = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ops"}, clear=False)
        _op.start()
        self.addCleanup(_op.stop)
        # 対象関数をインポートします
        from autonomous_gui_server import handle_gui_http_request

        # 一時作業領域でE2Eフローを実行します
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            state_path = root / "docs" / "reports" / "daemon_state.json"
            cfg = {
                "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 30},
                "gui_server": {
                    "host": "127.0.0.1",
                    "port": 8787,
                    "allowed_origins": ["http://127.0.0.1:8787"],
                    "token_env_var": "AUTONOMOUS_GUI_TOKEN",
                },
                "sandbox_monitor": {
                    "require_docker_isolation": True,
                    "allow_host_local_mode": True,
                    "auto_quarantine_on_escape": False,
                    "max_audit_events": 200,
                },
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "local_rel_path": ".",
                        "max_concurrent_issues": 2,
                        "active_agent_provider": "antigravity",
                        "env_policy": "local-vm",
                        "state_file_path": "docs/reports/daemon_state.json",
                    }
                ],
            }
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            state_path.write_text(
                json.dumps(
                    {
                        "in_progress_issues": [20, 30],
                        "active_sessions": [
                            {"session_id": "s-dead", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 20, "worker_pid": 2222, "runtime_state": "RUNNING", "quarantined": False},
                        ],
                        "sandbox_events": [],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            # overview APIでstale_session_count・orphan_lock_count・issue_cards[].is_staleを確認します
            with mock.patch("autonomous_gui_server.is_pid_alive", return_value=False):
                st, _ct, body, _ex = handle_gui_http_request(
                    "GET", "/api/v1/overview", {"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ops"}, b"", root, state_json_path=state_path, fetch_github=False
                )
                self.assertEqual(st, 200)
                ov = json.loads(body)
                self.assertEqual(ov["sandbox_summary"]["stale_session_count"], 1)
                self.assertEqual(ov["sandbox_summary"]["orphan_lock_count"], 1)
                cards = {int(c["issue_number"]): c for c in ov["issue_cards"]}
                self.assertTrue(cards[20]["is_stale"])
                self.assertTrue(cards[30]["is_stale"])
                self.assertEqual(cards[30]["stale_reason"], "no_active_session")

        # GUI静的整合チェック（新API2経路・in_progress_locks・インライン確認・スタールバッジ・window.confirm不使用）
        html_text = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        css_text = (REPO_ROOT / "gui" / "styles.css").read_text(encoding="utf-8")
        self.assertIn("btn-cleanup-stale", html_text)
        self.assertIn("env-confirm-dialog", html_text)
        self.assertIn("env-locks-tbody", html_text)
        self.assertIn("/api/v1/state/cleanup-stale", js_text)
        self.assertIn("/api/v1/state/in-progress/", js_text)
        self.assertIn("in_progress_locks", js_text)
        self.assertIn("スタール（プロセス不在）", js_text)
        self.assertIn("repo_id", js_text)
        self.assertNotIn("window.confirm(", js_text)
        self.assertIn(".stale-badge", css_text)

        # Q-09衛生検査（変更ファイルにホスト絶対パス・ハングル・秘密鍵が0件）
        from validation_rules_ssot import HANGUL_PATTERN, HOST_PATH_PATTERN, PRIVATE_KEY_PATTERN

        for rel_path in (
            "scripts/autonomous_gui_server.py",
            "gui/index.html",
            "gui/app.js",
            "gui/styles.css",
            "tests/test_autonomous_ops_gui.py",
        ):
            text_val = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            self.assertIsNone(HOST_PATH_PATTERN.search(text_val), f"Host path in {rel_path}")
            self.assertIsNone(HANGUL_PATTERN.search(text_val), f"Hangul in {rel_path}")
            self.assertIsNone(PRIVATE_KEY_PATTERN.search(text_val), f"Private key in {rel_path}")


# @test TEST-UT-074
# PBI-082 gui/app.js 新規4ヘルパー関数の個別@specタグ整合検証テストです
class TestGuiHelperIndividualSpecTagsUnit(unittest.TestCase):
    # @test TEST-UT-074
    # 4ヘルパー関数が個別FN/INT-AUT-222〜225タグを持ち既存FN/INT-AUT-078が維持されることを検証します
    def test_four_env_helpers_have_individual_spec_tags(self) -> None:
        # gui/app.jsをUTF-8で読み込みます
        js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        # 検証対象の個別タグと関数宣言の対応定義です
        expected_entries = (
            ("FN-AUT-222", "INT-AUT-222", "getSelectedEnvRepoId", "function _getSelectedEnvRepoId("),
            ("FN-AUT-223", "INT-AUT-223", "openEnvConfirmDialog", "function openEnvConfirmDialog("),
            ("FN-AUT-224", "INT-AUT-224", "closeEnvConfirmDialog", "function closeEnvConfirmDialog("),
            ("FN-AUT-225", "INT-AUT-225", "ensureEnvCleanupHandlersBound", "function _ensureEnvCleanupHandlersBound("),
        )
        # 行単位で分割して関数直上の@specコメントを厳密検証します
        lines = js_text.splitlines()
        # 各対象関数について個別タグの存在・一意性・旧タグ非残存を確認します
        for fn_id, int_id, label_name, decl_prefix in expected_entries:
            # 期待する完全@spec行文字列です
            expected_spec = f"// @spec {fn_id} {int_id} {label_name}"
            # 個別FN/INTタグの出現回数が各1箇所のみであることを検証します
            self.assertEqual(js_text.count(fn_id), 1, f"{fn_id} count mismatch")
            self.assertEqual(js_text.count(int_id), 1, f"{int_id} count mismatch")
            # 対象関数宣言行を探索して直前2行が個別@spec行であることを確認します
            matched_idx = next((idx for idx, line in enumerate(lines) if decl_prefix in line), None)
            self.assertIsNotNone(matched_idx, f"Declaration not found: {decl_prefix}")
            # 直上2行目（コメント行の直前）が個別@specであることを検証します
            self.assertEqual(lines[matched_idx - 2].strip(), expected_spec)
            # 直上3行以内に旧FN/INT-AUT-078が残存しないことを検証します
            nearby_block = "\n".join(lines[max(0, matched_idx - 3) : matched_idx])
            self.assertNotIn("FN-AUT-078", nearby_block)
            self.assertNotIn("INT-AUT-078", nearby_block)
        # loadAndRenderEnvironmentsDrawer本体の既存タグが維持されていることを検証します
        drawer_idx = next(
            (idx for idx, line in enumerate(lines) if "async function loadAndRenderEnvironmentsDrawer(" in line),
            None,
        )
        self.assertIsNotNone(drawer_idx)
        self.assertEqual(lines[drawer_idx - 2].strip(), "// @spec FN-AUT-078 INT-AUT-078 loadAndRenderEnvironmentsDrawer")
        # Q-09衛生違反が0件であることを確認します
        from validation_rules_ssot import HANGUL_PATTERN, HOST_PATH_PATTERN, PRIVATE_KEY_PATTERN

        # gui/app.jsにホストパス・ハングル・秘密鍵が含まれないことを検証します
        self.assertIsNone(HOST_PATH_PATTERN.search(js_text))
        self.assertIsNone(HANGUL_PATTERN.search(js_text))
        self.assertIsNone(PRIVATE_KEY_PATTERN.search(js_text))


# スクリプト直接実行時のテストランナーエントリポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
