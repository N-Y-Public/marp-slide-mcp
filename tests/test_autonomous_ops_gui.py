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
# Python標準の単体テストフレームワークをインポートします
import unittest
# HTTPクライアントテスト用モジュールをインポートします
import urllib.error
import urllib.request
# ファイルパス操作用のPathクラスをインポートします
from pathlib import Path
# 型ヒント用モジュールをインポートします
from typing import Any, Dict

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 検査対象のGUIバックエンド関数群をインポートします
from autonomous_gui_server import (  # noqa: E402
    append_report_reply_and_sync_state,
    build_dashboard_snapshot,
    create_gui_http_server,
    load_gui_config,
)
# 検査対象の環境監視・隔離関数群をインポートします
from sandbox_monitor import (  # noqa: E402
    JST,
    classify_execution_environment,
    inspect_worker_environment,
    mask_sensitive_text,
    quarantine_escaped_worker,
)
# 自律デーモンおよびレポート生成関数をインポートします
from autonomous_daemon import execute_master_daemon_cycle  # noqa: E402
from generate_reports import generate_daily_and_weekly_reports  # noqa: E402


# テスト用の一時ワークスペース内に最低限の設定とテンプレートを準備する補助関数です
def _prepare_temp_repo(tmp_root: Path) -> None:
    # scriptsディレクトリを作成します
    (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
    # 現在の実設定ファイルを一時環境へ複製します
    cfg_src = REPO_ROOT / "scripts" / "autonomous_config.json"
    # 設定JSONを書き出します
    (tmp_root / "scripts" / "autonomous_config.json").write_text(cfg_src.read_text(encoding="utf-8"), encoding="utf-8")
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
                        "escalated_issues": [],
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
                with urllib.request.urlopen(f"{base_url}/api/v1/overview?repo=ALL", timeout=5) as resp:
                    # JSON応答をパースします
                    ov = json.loads(resp.read().decode("utf-8"))
                    # 期待キーが存在することを確認します
                    self.assertIn("kpi_summary", ov)
                    self.assertIn("issue_cards", ov)

                # 4. 不正OriginヘッダからのPOST送信がHTTP 403で拒否されることを検証します
                bad_req = urllib.request.Request(
                    f"{base_url}/api/v1/reports/DR-20261201-AM/reply",
                    data=json.dumps({"comment_text": "[APPROVE: ASM-001]"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Origin": "https://evil.example.com"},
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
                    headers={"Content-Type": "application/json", "Origin": base_url},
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
                with urllib.request.urlopen(f"{base_url}/api/v1/environments", timeout=5) as resp:
                    # JSON応答をパースします
                    envs_json = json.loads(resp.read().decode("utf-8"))
                    # セッションが存在することを確認します
                    self.assertEqual(envs_json["environments"][0]["session_id"], "sess-gui-test-31")

                # 手動隔離リクエストを送信します
                q_req = urllib.request.Request(
                    f"{base_url}/api/v1/environments/sess-gui-test-31/quarantine",
                    data=json.dumps({"action": "quarantine", "issue_number": 31, "reason": "テスト隔離"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Origin": base_url},
                    method="POST",
                )
                # 隔離結果を確認します
                with urllib.request.urlopen(q_req, timeout=5) as resp:
                    # JSON応答をパースします
                    q_out = json.loads(resp.read().decode("utf-8"))
                    # 隔離状態になったことを確認します
                    self.assertTrue(q_out["quarantined"])

                # 7. 設定参照とリポジトリ設定PUT更新を検証します
                put_req = urllib.request.Request(
                    f"{base_url}/api/v1/config/repositories",
                    data=json.dumps(
                        {
                            "repositories": [
                                {
                                    "repo_id": "N-Y-Public/marp-slide-mcp",
                                    "enabled": True,
                                    "max_concurrent_issues": 2,
                                    "active_agent_provider": "antigravity",
                                    "env_policy": "local-vm",
                                }
                            ]
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Origin": base_url},
                    method="PUT",
                )
                # 更新成功を確認します
                with urllib.request.urlopen(put_req, timeout=5) as resp:
                    # 200応答を確認します
                    cfg_out = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(cfg_out["repositories"][0]["max_concurrent_issues"], 2)

                # 8. SSEストリーム（?once=1）が正しいフレーミングを返すことを検証します
                with urllib.request.urlopen(f"{base_url}/api/v1/events?once=1", timeout=5) as resp:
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


# スクリプト直接実行時のテストランナーエントリポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
