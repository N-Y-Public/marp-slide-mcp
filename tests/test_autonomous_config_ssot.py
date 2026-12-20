#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests/test_autonomous_config_ssot.py

Issue #75 (PBI-070): autonomous_config.json 責務分離型SSOT化・廃止重複キーFail-Fast拒否・
マルチリポジトリ横断監視/集計・gui_server.{host,port,allowed_origins}統一・
8プロバイダ単一導出・run-daemon --no-sync-origin-main パリティの単体・結合・総合テストです。
"""

# 標準ライブラリのJSONモジュールをインポートします
import json
# 標準ライブラリのパス操作モジュールをインポートします
from pathlib import Path
# 標準ライブラリの正規表現モジュールをインポートします
import re
# 標準ライブラリのサブプロセスモジュールをインポートします
import subprocess
# 標準ライブラリのシステムモジュールをインポートします
import sys
# 標準ライブラリの一時ディレクトリモジュールをインポートします
import tempfile
# 標準ライブラリの単体テストフレームワークをインポートします
import unittest
# 標準ライブラリのモックモジュールをインポートします
from unittest.mock import patch

# リポジトリルート絶対パスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 検証対象のSSOT共通モジュール関数群をインポートします
from autonomous_config_ssot import (  # noqa: E402
    DEPRECATED_DAEMON_KEYS,
    load_validated_autonomous_config,
    resolve_active_repository_config,
    resolve_gui_allowed_origins,
    resolve_gui_server_bind_config,
    resolve_unique_state_file_paths,
    validate_autonomous_config_schema,
)
# デーモン本体とプロバイダ正本取得関数をインポートします
import autonomous_daemon  # noqa: E402
# CLIオーケストレーター本体をインポートします
import autonomous_dev_loop  # noqa: E402
# GUIサーバー本体をインポートします
import autonomous_gui_server  # noqa: E402
# デーモンプロセスマネージャーをインポートします
import daemon_process_manager  # noqa: E402
# レポート生成モジュールをインポートします
import generate_reports  # noqa: E402
# GUIランチャーモジュールをインポートします
import gui_desktop_launcher  # noqa: E402
# 生テレメトリ収集モジュールをインポートします
import raw_telemetry_collector  # noqa: E402
# サンドボックス監視・PIDロックSSOTモジュールをインポートします
import sandbox_monitor  # noqa: E402


# 有効な最小SSOT設定辞書を構築するテスト用ヘルパー関数です
def _make_base_ssot_cfg() -> dict:
    # 重複6キーを含まない責務分離型SSOT辞書を返却します
    return {
        "daily_report": {
            "enabled": True,
            "schedules_jst": ["07:30", "11:50", "18:00"],
            "template_path": "docs/templates/tpl_96_daily_report.md",
            "output_dir": "docs/reports/daily",
        },
        "weekly_report": {
            "enabled": True,
            "day_of_week": "WED",
            "time_jst": "16:00",
            "also_emit_daily_report": True,
            "template_path": "docs/templates/tpl_97_weekly_report.md",
            "output_dir": "docs/reports/weekly",
        },
        "daemon": {
            "poll_interval_seconds": 30,
            "stage_execution_mode": "split",
            "branch_strategy": "local_stacked",
            "sync_origin_main": True,
            "pr_drafts_dir": "docs/reports/pr_drafts",
            "agent_providers": {},
            "worker_commands": {},
            "dod_commands": [],
        },
        "gui_server": {
            "host": "127.0.0.1",
            "port": 8787,
        },
        "repositories": [
            {
                "repo_id": "N-Y-Public/repo-primary",
                "enabled": True,
                "local_rel_path": ".",
                "max_concurrent_issues": 1,
                "active_agent_provider": "antigravity",
                "model_name": "",
                "thinking_level": "default",
                "env_policy": "local-vm",
                "state_file_path": "docs/reports/daemon_state.json",
                "stage_agents": {},
            }
        ],
        "sandbox_monitor": {
            "require_docker_isolation": True,
            "allow_host_local_mode": False,
            "auto_quarantine_on_escape": True,
            "max_audit_events": 200,
        },
    }


# @test TEST-UT-056 TEST-UT-057
# 責務分離型SSOT設定モジュールの単体テストクラスです
class TestAutonomousConfigSsotUnit(unittest.TestCase):
    # TEST-UT-056: 廃止重複キー混入拒否・空repositories拒否・poll境界・破損JSON・解決規則を検証します
    def test_schema_validation_and_repository_state_resolution(self) -> None:
        # 正常SSOT辞書は検証を通過することを確認します
        valid_cfg = _make_base_ssot_cfg()
        # 検証呼出を実行します
        self.assertIs(validate_autonomous_config_schema(valid_cfg), valid_cfg)

        # 廃止済み重複7キーそれぞれがdaemon配下に混入した場合ERR-VAL-006で拒否されることを検証します
        for dep_key in DEPRECATED_DAEMON_KEYS:
            # テスト用コピーを作成します
            bad_cfg = _make_base_ssot_cfg()
            # 廃止キーを1件混入させます
            bad_cfg["daemon"][dep_key] = "legacy-value"
            # ValueError送出とERR-VAL-006含有一致を確認します
            with self.assertRaises(ValueError) as ctx:
                validate_autonomous_config_schema(bad_cfg)
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # 空repositories配列・非配列・不正repo_idがERR-VAL-006で拒否されることを検証します
        for bad_repos in ([], "not-a-list", [{"repo_id": "invalid-format"}]):
            # テスト用コピーを作成します
            bad_cfg = _make_base_ssot_cfg()
            # 不正repositoriesを設定します
            bad_cfg["repositories"] = bad_repos
            # 拒否エラーを確認します
            with self.assertRaises(ValueError) as ctx:
                validate_autonomous_config_schema(bad_cfg)
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # poll_interval_seconds異常値（範囲外・bool・非数値）がERR-VAL-006で拒否されることを検証します
        for bad_poll in (4, 3601, True, False, "30"):
            # テスト用コピーを作成します
            bad_cfg = _make_base_ssot_cfg()
            # 不正ポーリング値を設定します
            bad_cfg["daemon"]["poll_interval_seconds"] = bad_poll
            # 拒否エラーを確認します
            with self.assertRaises(ValueError) as ctx:
                validate_autonomous_config_schema(bad_cfg)
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # 破損JSON読込時はERR-VAL-006で拒否されることを検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 壊れたJSONを書き込みます
            (root / "scripts" / "autonomous_config.json").write_text("{broken", encoding="utf-8")
            # ValueError送出を確認します
            with self.assertRaises(ValueError) as ctx:
                load_validated_autonomous_config(root)
            self.assertIn("ERR-VAL-006", str(ctx.exception))

            # 対象リポジトリ解決規則（明示一致→先頭enabled→先頭要素）と状態パス重複排除を検証します
            multi_cfg = _make_base_ssot_cfg()
            # 先頭を無効、2・3件目を同一状態パス、4件目を別パスで構成します
            multi_cfg["repositories"] = [
                {"repo_id": "N-Y-Public/disabled-1", "enabled": False, "state_file_path": "docs/reports/disabled.json"},
                {"repo_id": "N-Y-Public/enabled-a", "enabled": True, "state_file_path": "docs/reports/shared.json"},
                {"repo_id": "N-Y-Public/enabled-b", "enabled": True, "state_file_path": "docs/reports/shared.json"},
                {"repo_id": "N-Y-Public/enabled-c", "enabled": True, "state_file_path": "docs/reports/second.json"},
            ]
            # 未指定時は先頭enabledが選ばれることを確認します
            self.assertEqual(resolve_active_repository_config(multi_cfg)["repo_id"], "N-Y-Public/enabled-a")
            # 明示指定時は無効でも一致エントリが選ばれることを確認します
            self.assertEqual(resolve_active_repository_config(multi_cfg, repo_id="N-Y-Public/disabled-1")["repo_id"], "N-Y-Public/disabled-1")
            # 重複排除済み有効状態パスが2件になることを確認します
            uniq_paths = resolve_unique_state_file_paths(root, multi_cfg, enabled_only=True)
            self.assertEqual(len(uniq_paths), 2)
            # パス順序が保持されていることを確認します
            self.assertEqual([p.name for p in uniq_paths], ["shared.json", "second.json"])

    # TEST-UT-057: gui_serverバインド境界・allowed_origins導出/尊重・8プロバイダ導出・CLI引数解析を検証します
    def test_gui_bind_origins_providers_and_cli_args(self) -> None:
        # 正常境界値ポート（1, 8999, 65535）が通過することを確認します
        for ok_port in (1, 8999, 65535):
            # テスト用コピーを作成します
            cfg = _make_base_ssot_cfg()
            # ポート値を設定します
            cfg["gui_server"]["port"] = ok_port
            # バインド解決を実行します
            host, port = resolve_gui_server_bind_config(cfg)
            # ホストとポートが一致することを確認します
            self.assertEqual((host, port), ("127.0.0.1", ok_port))

        # 異常ポート値（0, -1, 65536, bool, 文字列）がERR-VAL-006で拒否されることを検証します
        for bad_port in (0, -1, 65536, True, False, "8787"):
            # テスト用コピーを作成します
            cfg = _make_base_ssot_cfg()
            # 不正ポートを設定します
            cfg["gui_server"]["port"] = bad_port
            # 拒否エラーを確認します
            with self.assertRaises(ValueError) as ctx:
                resolve_gui_server_bind_config(cfg)
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # 異常ホスト値（空文字, 空白, 非文字列, スキーム混入）がERR-VAL-006で拒否されることを検証します
        for bad_host in ("", "   ", 123, "http://127.0.0.1", "127.0.0.1;id"):
            # テスト用コピーを作成します
            cfg = _make_base_ssot_cfg()
            # 不正ホストを設定します
            cfg["gui_server"]["host"] = bad_host
            # 拒否エラーを確認します
            with self.assertRaises(ValueError) as ctx:
                resolve_gui_server_bind_config(cfg)
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # allowed_origins未指定時はhost/portから127.0.0.1↔localhost対が自動導出されることを確認します
        cfg_auto = _make_base_ssot_cfg()
        # ポートを変更して未指定にします
        cfg_auto["gui_server"] = {"host": "127.0.0.1", "port": 8999}
        # 自動導出オリジンを検証します
        self.assertEqual(
            resolve_gui_allowed_origins(cfg_auto),
            ["http://127.0.0.1:8999", "http://localhost:8999"],
        )

        # allowed_origins明示指定時はそのリストがそのまま尊重されることを確認します
        cfg_explicit = _make_base_ssot_cfg()
        # 明示オリジンを設定します
        cfg_explicit["gui_server"] = {"host": "127.0.0.1", "port": 8999, "allowed_origins": ["http://custom.local:8999"]}
        # 明示オリジン維持を検証します
        self.assertEqual(resolve_gui_allowed_origins(cfg_explicit), ["http://custom.local:8999"])

        # daemon_process_managerがagent_providers空でも全8プロバイダ（hermes/pi/llama-server含む）を有効判定することを確認します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 8プロバイダ全件でvalidate_daemon_start_paramsが通過することを検証します
            expected_8 = set(autonomous_daemon.get_default_agent_providers().keys())
            # 8種存在することを確認します
            self.assertEqual(len(expected_8), 8)
            for prov in sorted(expected_8):
                # 空agent_providersかつ各プロバイダ設定で検証します
                cfg_p = _make_base_ssot_cfg()
                # agent_providersを空にしてフォールバック経路を通します
                cfg_p["daemon"]["agent_providers"] = {}
                # 対象プロバイダを設定します
                cfg_p["repositories"][0]["active_agent_provider"] = prov
                # 設定を書き出します
                (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg_p), encoding="utf-8")
                # 検証結果を取得します
                res_p = daemon_process_manager.validate_daemon_start_params(root, {})
                # 指定プロバイダが誤フォールバックされずそのまま採用されることを確認します
                self.assertEqual(res_p["agent_provider"], prov)

        # autonomous_dev_loop.py run-daemon に --no-sync-origin-main が存在し正しく伝播することを検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 正本設定を配置します
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(_make_base_ssot_cfg()), encoding="utf-8")
            # 呼び出し引数を捕捉して確認します
            with patch.object(autonomous_daemon, "run_master_orchestrator_daemon", return_value={"status": "OK"}) as mock_run:
                # 明示指定時の伝播を検証します
                rc = autonomous_dev_loop.main(
                    ["run-daemon", "--repo-root", str(root), "--once", "--branch-strategy", "current_branch", "--no-sync-origin-main", "--quiet"]
                )
                # 正常終了と引数一致を確認します
                self.assertEqual(rc, 0)
                self.assertEqual(mock_run.call_args.kwargs["branch_strategy"], "current_branch")
                self.assertIs(mock_run.call_args.kwargs["sync_origin_main"], False)
                # 未指定時はNoneが渡されることを検証します
                rc2 = autonomous_dev_loop.main(["run-daemon", "--repo-root", str(root), "--once", "--quiet"])
                # 正常終了とNone渡しを確認します
                self.assertEqual(rc2, 0)
                self.assertIsNone(mock_run.call_args.kwargs["sync_origin_main"])


# @test TEST-IT-044 TEST-IT-045 TEST-IT-046
# マルチリポジトリ横断監視/集計・API契約完全SSOT化・gui_server全起動経路結合テストクラスです
class TestAutonomousConfigSsotIntegration(unittest.TestCase):
    # TEST-IT-044: カスタムrepositories[]値が全モジュールで一貫参照されることを検証します
    def test_all_modules_resolve_same_repository_ssot(self) -> None:
        # 一時ルートで全モジュールの参照整合を確認します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp).resolve()
            # ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # カスタム設定を準備します
            cfg = _make_base_ssot_cfg()
            # カスタムリポジトリ値へ変更します
            cfg["repositories"][0].update(
                {
                    "repo_id": "N-Y-Public/custom-ssot-repo",
                    "state_file_path": "docs/reports/custom_ssot_state.json",
                    "active_agent_provider": "claude-code",
                    "model_name": "opus",
                    "thinking_level": "high",
                }
            )
            # 設定JSONを書き出します
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg), encoding="utf-8")
            # 期待状態ファイルパスを算出します
            expected_state = (root / "docs" / "reports" / "custom_ssot_state.json").resolve()
            # 状態ファイルを作成します
            expected_state.parent.mkdir(parents=True, exist_ok=True)
            expected_state.write_text(json.dumps({"last_cycle_number": 9}), encoding="utf-8")
            # validate_daemon_start_params の参照値を検証します
            started = daemon_process_manager.validate_daemon_start_params(root, {})
            self.assertEqual(started["github_repo"], "N-Y-Public/custom-ssot-repo")
            self.assertEqual(started["agent_provider"], "claude-code")
            self.assertEqual(started["model_name"], "opus")
            self.assertEqual(started["thinking_level"], "high")
            # PIDロックSSOTパスの解決先を検証します
            self.assertEqual(sandbox_monitor.resolve_daemon_pid_lock_path(root), expected_state.parent / "daemon.pid.json")
            # generate_reports._load_report_state の読込元を検証します
            loaded_st = generate_reports._load_report_state(root, cfg, None)
            self.assertEqual(loaded_st["last_cycle_number"], 9)
            # raw_telemetry_collector の設定抽出とCHK-03参照を検証します
            tel = raw_telemetry_collector.collect_ai_and_git_raw_telemetry(repo_root=root)
            # 状態ファイル参照先がcustom_ssot_state.jsonであることを確認します
            self.assertEqual(tel["state_raw"]["last_cycle_number"], 9)
            # 抽出設定のdaemonに廃止重複キーが含まれないことを確認します
            self.assertNotIn("active_model_name", tel["config_raw"].get("daemon", {}))

    # TEST-IT-045: 2件目リポジトリ更新のSSE検知・横断集計・API重複6キー非存在・2件目稼働中案内を検証します
    def test_multi_repo_sse_snapshot_and_ssot_api_contract(self) -> None:
        # 一時ルートでマルチリポジトリ動作を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp).resolve()
            # ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # 異なる状態ファイルを持つ2件の有効リポジトリを設定します
            cfg = _make_base_ssot_cfg()
            cfg["repositories"].append(
                {
                    "repo_id": "N-Y-Public/repo-second",
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 1,
                    "active_agent_provider": "claude-code",
                    "model_name": "sonnet",
                    "thinking_level": "default",
                    "env_policy": "local-vm",
                    "state_file_path": "docs/reports/second_state.json",
                    "stage_agents": {},
                }
            )
            # 設定を保存します
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg), encoding="utf-8")
            # 1件目は空状態、2件目は未解消HC・スタック・イベント・公開履歴付きで作成します
            first_state = root / "docs" / "reports" / "daemon_state.json"
            second_state = root / "docs" / "reports" / "second_state.json"
            first_state.write_text(json.dumps({"last_cycle_number": 1}), encoding="utf-8")
            sig_before = autonomous_gui_server._get_state_file_signature(root)
            second_payload = {
                "last_cycle_number": 2,
                "human_check_items": [
                    {
                        "id": "HC-75-99",
                        "issue_number": 75,
                        "pbi_id": "PBI-070",
                        "topic": "2件目確認事項",
                        "recommendation": "案A",
                        "status": "pending",
                    }
                ],
                "sandbox_events": [{"event_id": "ev-2", "action": "TEST_EVENT"}],
                "stack_head_branch": "fix/ai/issue-75/second-head",
                "local_stack": [
                    {
                        "stack_index": 0,
                        "issue_number": 75,
                        "pbi_id": "PBI-070",
                        "head_branch": "fix/ai/issue-75/second-head",
                        "base_branch": "main",
                        "status": "ready_to_publish",
                        "human_checks": [],
                    }
                ],
                "published_stack_history": [{"issue_number": 70}],
            }
            second_state.write_text(json.dumps(second_payload), encoding="utf-8")
            # 2件目作成でSSE署名が変化することを確認します
            sig_after = autonomous_gui_server._get_state_file_signature(root)
            self.assertNotEqual(sig_before, sig_after)
            # ALL表示のスナップショットが2件目の全項目を集計反映していることを確認します
            snap_all = autonomous_gui_server.build_dashboard_snapshot(
                repo_root=root,
                selected_repo_id="ALL",
                fetch_github=False,
                github_issues_fetcher=lambda _r: [],
                github_prs_fetcher=lambda _r: [],
            )
            self.assertEqual([hc["id"] for hc in snap_all["pending_human_checks"]], ["HC-75-99"])
            self.assertEqual(snap_all["kpi_summary"]["pending_decisions_count"], 1)
            self.assertEqual(snap_all["sandbox_summary"]["recent_events_count"], 1)
            self.assertEqual(snap_all["stack_head_branch"], "fix/ai/issue-75/second-head")
            self.assertEqual(len(snap_all["local_stack"]), 1)
            self.assertEqual(snap_all["published_stack_history_count"], 1)
            # GET /api/v1/config の daemon セクションに重複6キーが存在しないことを確認します
            sc_get, _ct, body_get, _hdr = autonomous_gui_server.handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/config",
                headers={"Host": "127.0.0.1:8787"},
                body_bytes=b"",
                repo_root=root,
            )
            self.assertEqual(sc_get, 200)
            cfg_resp = json.loads(body_get.decode("utf-8"))
            for dep_key in DEPRECATED_DAEMON_KEYS:
                self.assertNotIn(dep_key, cfg_resp["daemon"])

            # 2件目のみ稼働中でも PUT /api/v1/config/repositories が restart_required=True を返すことを検証します
            def _fake_runtime(repo_root: Path, state_json_path=None, **_kw):
                is_second = state_json_path is not None and Path(state_json_path).name == "second_state.json"
                return {"running": is_second}

            with patch.object(autonomous_gui_server, "get_daemon_runtime_status", side_effect=_fake_runtime):
                put_res = autonomous_gui_server._update_repositories_config(root, {"repositories": cfg["repositories"]})
            self.assertTrue(put_res["daemon_running"])
            self.assertTrue(put_res["restart_required"])
            for dep_key in DEPRECATED_DAEMON_KEYS:
                self.assertNotIn(dep_key, put_res["daemon"])

    # TEST-IT-046: gui_server.port=8999変更時の全起動経路整合とhealth --repo-root解析を検証します
    def test_gui_server_port_ssot_across_launchers(self) -> None:
        # 一時ルートでカスタムポート8999の解決を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp).resolve()
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # ポート8999のSSOT設定を書き出します
            cfg = _make_base_ssot_cfg()
            cfg["gui_server"] = {"host": "127.0.0.1", "port": 8999}
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg), encoding="utf-8")
            # gui_desktop_launcher.py health --repo-root が8999を参照することを確認します
            with patch.object(gui_desktop_launcher, "get_gui_server_health_info", return_value=None) as mock_health:
                rc_h = gui_desktop_launcher.main(["health", "--repo-root", str(root)])
                self.assertEqual(rc_h, 1)
                self.assertEqual(mock_health.call_args.kwargs["host"], "127.0.0.1")
                self.assertEqual(mock_health.call_args.kwargs["port"], 8999)
            # 起動スクリプト群に固定既定値8787が残っていないことを確認します
            for rel_script in ("scripts/launch_gui_desktop.ps1", "scripts/launch_gui_desktop.sh", "dev.sh"):
                txt = (REPO_ROOT / rel_script).read_text(encoding="utf-8")
                self.assertNotIn('8787', txt, msg=f"Hardcoded 8787 found in {rel_script}")


# @test TEST-ST-057 TEST-ST-058
# 実リポジトリ設定・循環インポート・Q-09衛生・フロントエンド非誤認表示の総合テストクラスです
class TestAutonomousConfigSsotSystem(unittest.TestCase):
    # TEST-ST-057 / TEST-ST-058: 実config検証・循環import非発生・Q-09衛生・app.js非誤認表示を検証します
    def test_real_config_no_circular_imports_and_q09_hygiene(self) -> None:
        # 実リポジトリのscripts/autonomous_config.jsonが新SSOT検証をエラー0件で通過することを確認します
        real_cfg = load_validated_autonomous_config(REPO_ROOT)
        # daemonセクションに廃止重複キーが1件も含まれないことを確認します
        for dep_key in DEPRECATED_DAEMON_KEYS:
            self.assertNotIn(dep_key, real_cfg["daemon"])
        # 循環インポートが一切発生しないことを別プロセスで検証します
        for import_order in (
            "import sys; sys.path.insert(0, 'scripts'); import autonomous_config_ssot, sandbox_monitor, autonomous_daemon, autonomous_gui_server, gui_desktop_launcher",
            "import sys; sys.path.insert(0, 'scripts'); import gui_desktop_launcher, autonomous_gui_server, generate_reports, raw_telemetry_collector, daemon_process_manager",
        ):
            proc = subprocess.run([sys.executable, "-c", import_order], cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=15)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        # gui/app.js に旧ハードコード既定値フォールバックが残っていないことを確認します
        app_js = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn('gCfg.host || "127.0.0.1"', app_js)
        self.assertNotIn('gCfg.port || 8787', app_js)
        self.assertNotIn("cfgDaemon.github_repo", app_js)
        self.assertNotIn("cfgDaemon.active_model_name", app_js)
        # Q-09静的衛生（ホスト固有絶対パス・ハングル文字混入0件）を検査します（自身にヒットしないよう文字列結合します）
        abs_re = re.compile(r"(/" + r"Users/|/" + r"home/|C:\\" + r"Users\\)")
        hangul_re = re.compile(r"[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]")
        for rel_path in (
            "scripts/autonomous_config_ssot.py",
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_gui_server.py",
            "scripts/daemon_process_manager.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/generate_reports.py",
            "scripts/raw_telemetry_collector.py",
            "scripts/sandbox_monitor.py",
            "scripts/gui_desktop_launcher.py",
            "scripts/launch_gui_desktop.ps1",
            "scripts/launch_gui_desktop.sh",
            "dev.sh",
            "gui/app.js",
            "tests/test_autonomous_config_ssot.py",
        ):
            body = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            self.assertIsNone(abs_re.search(body), msg=f"Host path in {rel_path}")
            self.assertIsNone(hangul_re.search(body), msg=f"Hangul in {rel_path}")


if __name__ == "__main__":
    unittest.main()
