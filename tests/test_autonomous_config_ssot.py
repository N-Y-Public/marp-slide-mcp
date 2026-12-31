#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests/test_autonomous_config_ssot.py

Issue #75 (PBI-070): autonomous_config.json 責務分離型SSOT化・廃止重複キーFail-Fast拒否・
マルチリポジトリ横断監視/集計・gui_server.{host,port,allowed_origins}統一・
9プロバイダ単一導出・run-daemon --no-sync-origin-main パリティの単体・結合・総合テストです。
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
    resolve_active_state_file_path,
    resolve_gui_allowed_origins,
    resolve_gui_server_bind_config,
    resolve_safe_repo_rel_path,
    resolve_unique_state_file_paths,
    validate_autonomous_config_schema,
    validate_repositories_state_isolation,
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

            # 対象リポジトリ解決規則（明示一致[casefold含む]→先頭enabled→先頭要素）と状態分離SSOT強制を検証します
            multi_cfg = _make_base_ssot_cfg()
            # 先頭を無効、2件目以降を固有状態パスで構成します
            multi_cfg["repositories"] = [
                {"repo_id": "N-Y-Public/disabled-1", "enabled": False, "state_file_path": "docs/reports/disabled.json"},
                {"repo_id": "N-Y-Public/enabled-a", "enabled": True, "state_file_path": "docs/reports/enabled_a.json"},
                {"repo_id": "N-Y-Public/enabled-b", "enabled": True, "state_file_path": "docs/reports/enabled_b.json"},
            ]
            # 未指定時は先頭enabledが選ばれることを確認します
            self.assertEqual(resolve_active_repository_config(multi_cfg)["repo_id"], "N-Y-Public/enabled-a")
            # 明示指定時は無効かつ大小文字差でも一致エントリが選ばれることを確認します
            self.assertEqual(resolve_active_repository_config(multi_cfg, repo_id="n-y-public/DISABLED-1")["repo_id"], "N-Y-Public/disabled-1")
            # 固有設定時の有効状態パスが順序保持で2件返ることを確認します
            uniq_paths = resolve_unique_state_file_paths(root, multi_cfg, enabled_only=True)
            self.assertEqual([p.name for p in uniq_paths], ["enabled_a.json", "enabled_b.json"])
            # 共有設定は黙認重複排除されずERR-VAL-006でFail-Fast拒否されることを確認します
            shared_cfg = _make_base_ssot_cfg()
            shared_cfg["repositories"] = [
                {"repo_id": "N-Y-Public/enabled-a", "enabled": True, "state_file_path": "docs/reports/shared.json"},
                {"repo_id": "N-Y-Public/enabled-b", "enabled": True, "state_file_path": "./docs/reports/shared.json"},
            ]
            with self.assertRaises(ValueError) as shared_ctx:
                resolve_unique_state_file_paths(root, shared_cfg, enabled_only=True)
            self.assertIn("ERR-VAL-006", str(shared_ctx.exception))

    # TEST-UT-057: gui_serverバインド境界・allowed_origins導出/尊重・9プロバイダ導出・CLI引数解析を検証します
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

        # daemon_process_managerがagent_providers空でも全9プロバイダ（hermes/pi/mistral-vibe/llama-server含む）を有効判定することを確認します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時ルートを構築します
            root = Path(tmp)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 9プロバイダ全件でvalidate_daemon_start_paramsが通過することを検証します
            expected_providers = set(autonomous_daemon.get_default_agent_providers().keys())
            # 9種存在することを確認します
            self.assertEqual(len(expected_providers), 9)
            for prov in sorted(expected_providers):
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
                    ["run-daemon", "--repo-root", str(root), "--once", "--branch-strategy", "local_stacked", "--no-sync-origin-main", "--quiet"]
                )
                # 正常終了と引数一致を確認します
                self.assertEqual(rc, 0)
                self.assertEqual(mock_run.call_args.kwargs["branch_strategy"], "local_stacked")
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
        _p1 = patch.dict("os.environ", {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ssot"}, clear=False)
        _p1.start()
        self.addCleanup(_p1.stop)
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
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ssot"},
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


# PBI-078 (Issue #88): マルチリポジトリ状態ファイル分離SSOT強制と横断保護撤廃のテスト群です
class TestPerRepoStateIsolationSsot(unittest.TestCase):
    # @test TEST-UT-069
    # FN-AUT-216・FN-AUT-199〜202 の分離一意性・必須性・境界検証・黙認廃止を検証します
    def test_state_isolation_validation_and_strict_resolution(self) -> None:
        # 一時ディレクトリで実体パスとシンボリックリンク別名を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時リポジトリルートを正規化します
            root = Path(tmp).resolve()
            # 状態ディレクトリを作成します
            reports_dir = root / "docs" / "reports"
            # ディレクトリを実作成します
            reports_dir.mkdir(parents=True, exist_ok=True)
            # 正本状態ファイルを作成します
            real_state = reports_dir / "state_a.json"
            # ダミーJSONを書き込みます
            real_state.write_text("{}", encoding="utf-8")
            # シンボリックリンク別名作成を試行します（権限非対応環境はスキップ）
            link_state = reports_dir / "state_a_link.json"
            # リンク作成成功フラグを初期化します
            symlink_created = False
            try:
                # 同一実体ファイルへのシンボリックリンクを作成します
                link_state.symlink_to(real_state)
                # 作成成功フラグを立てます
                symlink_created = True
            except OSError:
                # 非対応環境ではリンク検証をスキップします
                symlink_created = False

            # 1. repo_id重複（前後空白・大小文字差・disabled含む）がERR-VAL-006で拒否されることを確認します
            dup_repo_cases = [
                [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "docs/reports/a.json"},
                    {"repo_id": " n-y-public/REPO-A ", "enabled": False, "state_file_path": "docs/reports/b.json"},
                ],
                [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "docs/reports/a.json"},
                    "not-a-dict",
                ],
            ]
            # 全重複・非辞書ケースを検査します
            for bad_repos in dup_repo_cases:
                # 例外送出を確認します
                with self.assertRaises(ValueError) as ctx:
                    # repo_root=None で検証を実行します
                    validate_repositories_state_isolation(bad_repos, repo_root=None)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(ctx.exception))

            # 2. state_file_path 欠落/None/非文字列/空/空白/NUL/絶対パス/先頭..脱出が拒否されることを確認します
            bad_state_entries = [
                {"repo_id": "N-Y-Public/repo-a", "enabled": True},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": None},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": 123},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": ""},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "   "},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "/etc/passwd"},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "C:\\outside\\a.json"},
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "../outside.json"},
            ]
            # 各不正エントリを検証します
            for bad_entry in bad_state_entries:
                # 例外送出を確認します
                with self.assertRaises(ValueError) as ctx:
                    # repo_root=None で検証を実行します
                    validate_repositories_state_isolation([bad_entry], repo_root=None)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(ctx.exception))

            # NUL制御文字はHTTP 403写像対象文言「制御文字(NUL)」を含むことを確認します
            with self.assertRaises(ValueError) as nul_ctx:
                # 境界検証を直接呼び出します
                resolve_safe_repo_rel_path(root, "docs/reports/bad\x00.json", "docs/reports/daemon_state.json", allow_default=False)
            # NUL文言一致を確認します
            self.assertIn("制御文字(NUL)", str(nul_ctx.exception))
            # allow_default=False でNone/空白が拒否されることを確認します
            for empty_val in (None, "", "  "):
                # 例外送出を確認します
                with self.assertRaises(ValueError) as emp_ctx:
                    # 黙認補完禁止で呼び出します
                    resolve_safe_repo_rel_path(root, empty_val, "docs/reports/daemon_state.json", allow_default=False)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(emp_ctx.exception))

            # 3. 共有衝突（./, \\, ..正規化, 大小文字差, disabled含む）が拒否されることを確認します
            collision_pairs = [
                ("docs/reports/a.json", "./docs/reports/a.json"),
                ("docs/reports/a.json", "docs\\reports\\a.json"),
                ("docs/reports/a.json", "docs/reports/../reports/a.json"),
                ("docs/reports/a.json", "docs/reports/A.json"),
            ]
            # 各衝突パターンを検証します
            for path1, path2 in collision_pairs:
                # 無効リポジトリとの衝突も拒否されることを確認します
                pair_repos = [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": path1},
                    {"repo_id": "N-Y-Public/repo-b", "enabled": False, "state_file_path": path2},
                ]
                # スキーマ検証での拒否を確認します
                with self.assertRaises(ValueError) as col_ctx:
                    # repo_root=None で検証を実行します
                    validate_repositories_state_isolation(pair_repos, repo_root=None)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(col_ctx.exception))
                # enabled_only=True でもフィルタ前に拒否されることを確認します
                with self.assertRaises(ValueError) as uniq_ctx:
                    # 状態パス解決を呼び出します
                    resolve_unique_state_file_paths(root, {"repositories": pair_repos}, enabled_only=True)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(uniq_ctx.exception))

            # シンボリックリンク別名による実体衝突を検証します
            if symlink_created:
                # 別名リンクを別リポジトリに指定します
                link_repos = [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": "docs/reports/state_a.json"},
                    {"repo_id": "N-Y-Public/repo-b", "enabled": True, "state_file_path": "docs/reports/state_a_link.json"},
                ]
                # repo_root指定で実体衝突が拒否されることを確認します
                with self.assertRaises(ValueError) as sym_ctx:
                    # 実体パス衝突検査を実行します
                    validate_repositories_state_isolation(link_repos, repo_root=root)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(sym_ctx.exception))

            # 4. 全件disabled時は暗黙フォールバックせず空リストを返すことを確認します
            disabled_cfg = {
                "repositories": [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": False, "state_file_path": "docs/reports/state_a.json"},
                ]
            }
            # 有効0件で空配列を確認します
            self.assertEqual(resolve_unique_state_file_paths(root, disabled_cfg, enabled_only=True), [])
            # state_file_path 欠落時は resolve_active_state_file_path も拒否することを確認します
            with self.assertRaises(ValueError) as act_ctx:
                # 欠落エントリで解決を試行します
                resolve_active_state_file_path(root, {"repositories": [{"repo_id": "N-Y-Public/repo-a", "enabled": True}]})
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(act_ctx.exception))

    # @test TEST-UT-070
    # reconcile_closed_in_progress_issues と build_dashboard_snapshot の横断保護撤廃・casefold一致を検証します
    def test_cross_repo_protection_removed_and_casefold_self_match(self) -> None:
        # 一時ディレクトリで単体状態ファイルを検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを生成します
            root = Path(tmp).resolve()
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 正本設定を書き込みます
            cfg_obj = _make_base_ssot_cfg()
            # テスト対象リポジトリIDを一致させます
            cfg_obj["repositories"][0]["repo_id"] = "N-Y-Public/marp-slide-mcp"
            # 設定JSONを保存します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg_obj, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # Issue 42(異repo生存), 43(自repo大小文字差生存), 44(隔離) を混在させます
            state_data = {
                "in_progress_issues": [42, 43, 44],
                "completed_issues": [],
                "escalated_issues": [],
                "active_sessions": [
                    {"session_id": "s-42-other", "repo_id": "other/repo", "issue_number": 42, "runtime_state": "RUNNING", "worker_pid": 7001, "pid": 7001, "env_type": "local-vm"},
                    {"session_id": "s-43-self-case", "repo_id": "n-y-public/MARP-SLIDE-MCP", "issue_number": 43, "runtime_state": "RUNNING", "worker_pid": 7002, "pid": 7002, "env_type": "local-vm"},
                    {"session_id": "s-44-quar", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 44, "runtime_state": "QUARANTINED", "worker_pid": 99999, "pid": 99999, "env_type": "local-vm"},
                ],
                "sandbox_events": [],
            }
            # 状態JSONを書き出します
            state_path.write_text(json.dumps(state_data, ensure_ascii=False, indent=2), encoding="utf-8")

            # デーモン側: 42は異repo横断保護撤廃で解放、44は非生存のためin_progress解放（両セッション記録は監査保持）、43(casefold一致生存)は保護されることを確認します
            rec_res = autonomous_daemon.reconcile_closed_in_progress_issues(
                state=state_data,
                open_issue_numbers=set(),
                open_issues_authoritative=True,
                pid_alive_fn=lambda p: p in {7001, 7002},
                verbose=False,
                default_repo_id="N-Y-Public/marp-slide-mcp",
            )
            # Issue 42と44がin_progressから解放されることを確認します
            self.assertEqual(rec_res["released_issues"], [42, 44])
            # casefold一致生存の43のみ保持されることを確認します
            self.assertEqual(rec_res["state"]["in_progress_issues"], [43])
            # 異repoセッションおよび隔離済みセッション記録自体は監査保護で残ることを確認します
            kept_ids = {s["session_id"] for s in rec_res["state"]["active_sessions"]}
            self.assertIn("s-42-other", kept_ids)
            self.assertIn("s-43-self-case", kept_ids)
            self.assertIn("s-44-quar", kept_ids)

            # GUI側: 42は保護されず非表示、43(casefold一致)と44(隔離)は表示されることを確認します
            with patch("autonomous_gui_server.is_pid_alive", side_effect=lambda p: p in {7001, 7002}):
                # スナップショットを構築します
                snap = autonomous_gui_server.build_dashboard_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=True,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                    github_closed_issues_fetcher=lambda _rid: [],
                    github_closed_pulls_fetcher=lambda _rid: [],
                )
            # 表示カード番号集合を取得します
            card_nums = {int(c["issue_number"]) for c in snap["issue_cards"]}
            # 異repo生存のみの42は除外されることを確認します
            self.assertNotIn(42, card_nums)
            # casefold一致自repo生存の43と隔離44は保持されることを確認します
            self.assertIn(43, card_nums)
            self.assertIn(44, card_nums)

    # @test TEST-IT-053
    # @test TEST-ST-066
    # PUT /api/v1/config/repositories の生入力検証（400/403/200）と DEPRECATED_DAEMON_KEYS 追従を検証します
    def test_gui_put_config_raw_isolation_and_deprecated_keys_ssot(self) -> None:
        _p2 = patch.dict("os.environ", {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ssot"}, clear=False)
        _p2.start()
        self.addCleanup(_p2.stop)
        # 一時ディレクトリでGUI設定更新APIを結合検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを正規化します
            root = Path(tmp).resolve()
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 初期設定ファイルを保存します
            cfg_path = root / "scripts" / "autonomous_config.json"
            # 初期設定辞書を生成します
            init_cfg = _make_base_ssot_cfg()
            # UTF-8で書き出します
            cfg_path.write_text(json.dumps(init_cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            # 比較用の保存前テキストを保持します
            before_text = cfg_path.read_text(encoding="utf-8")
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 同一オリジンヘッダを準備します
            hdrs = {"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ssot"}

            # 1. HTTP 400（重複・欠落・None・非文字列・空・空白・共有衝突）を確認します
            cases_400 = [
                [{"repo_id": "N-Y-Public/a", "enabled": True, "state_file_path": "docs/reports/a.json"}, {"repo_id": "n-y-public/A", "enabled": True, "state_file_path": "docs/reports/b.json"}],
                [{"repo_id": "N-Y-Public/a", "enabled": True, "state_file_path": "docs/reports/a.json"}, {"repo_id": "N-Y-Public/b", "enabled": False, "state_file_path": "./docs/reports/a.json"}],
                [{"repo_id": "N-Y-Public/a", "enabled": True}],
                [{"repo_id": "N-Y-Public/a", "enabled": True, "state_file_path": None}],
                [{"repo_id": "N-Y-Public/a", "enabled": True, "state_file_path": 999}],
                [{"repo_id": "N-Y-Public/a", "enabled": True, "state_file_path": "   "}],
            ]
            # 全400ケースを送信します
            for repos_payload in cases_400:
                # PUTリクエストを実行します
                st, _ct, body, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers=hdrs,
                    body_bytes=json.dumps({"repositories": repos_payload}).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # HTTP 400 および ERR-VAL-006 を確認します
                self.assertEqual(st, 400, msg=body.decode("utf-8"))
                self.assertEqual(json.loads(body.decode("utf-8"))["error_code"], "ERR-VAL-006")
                # 設定ファイルが上書きされていないことを確認します
                self.assertEqual(cfg_path.read_text(encoding="utf-8"), before_text)

            # 2. HTTP 403（NUL制御文字・絶対パス・ルート外脱出）を確認します
            cases_403 = [
                "docs/reports/bad\x00.json",
                "/tmp/outside.json",
                "../outside.json",
            ]
            # 全403ケースを送信します
            for bad_path in cases_403:
                # PUTリクエストを実行します
                st, _ct, body, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers=hdrs,
                    body_bytes=json.dumps({"repositories": [{"repo_id": "N-Y-Public/a", "enabled": True, "state_file_path": bad_path}]}).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # HTTP 403 および ERR-VAL-006 を確認します
                self.assertEqual(st, 403, msg=body.decode("utf-8"))
                self.assertEqual(json.loads(body.decode("utf-8"))["error_code"], "ERR-VAL-006")
                # 設定ファイルが上書きされていないことを確認します
                self.assertEqual(cfg_path.read_text(encoding="utf-8"), before_text)

            # 3. 固有マルチリポジトリ設定で HTTP 200 および DEPRECATED_DAEMON_KEYS 差し替え追従を確認します
            dirty_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            # テスト用の仮廃止キーを daemon セクションへ注入します
            dirty_cfg["daemon"]["legacy_probe_key"] = "must_be_stripped"
            # 保存します
            cfg_path.write_text(json.dumps(dirty_cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            # DEPRECATED_DAEMON_KEYS を差し替えて PUT 除去追従を確認します
            with patch.object(autonomous_gui_server, "DEPRECATED_DAEMON_KEYS", (*DEPRECATED_DAEMON_KEYS, "legacy_probe_key")):
                # 正常固有2リポジトリ設定を送信します
                st_ok, _ct, body_ok, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers=hdrs,
                    body_bytes=json.dumps(
                        {
                            "repositories": [
                                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/state_a.json"},
                                {"repo_id": "N-Y-Public/repo-b", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/state_b.json"},
                            ]
                        }
                    ).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
            # HTTP 200 を確認します
            self.assertEqual(st_ok, 200, msg=body_ok.decode("utf-8"))
            # 保存結果JSONを読み込みます
            saved_after = json.loads(cfg_path.read_text(encoding="utf-8"))
            # 差し替えた廃止キーが除去されていることを確認します
            self.assertNotIn("legacy_probe_key", saved_after["daemon"])
            # 両リポジトリ固有パスが保持されていることを確認します
            self.assertEqual(
                [r["state_file_path"] for r in saved_after["repositories"]],
                ["docs/reports/state_a.json", "docs/reports/state_b.json"],
            )


# PBI-079 (Issue #89): 二次設定読込SSOT統一・ルート自身パス拒否・403判定共通化・repositories_state撤廃のテスト群です
class TestPbi079StateIsolationCleanup(unittest.TestCase):
    # @test TEST-UT-071
    # ルート自身パス拒否・local_rel_path='.'許容・repositories_state撤廃を単体検証します
    def test_root_self_state_path_rejected_and_repositories_state_removed(self) -> None:
        # 一時ディレクトリでパス検証を行います
        with tempfile.TemporaryDirectory() as tmp:
            # リポジトリルートを絶対正規化します
            root = Path(tmp).resolve()
            # 403写像対象キーワードを定義します
            forbidden_kws = ("許可ディレクトリ外", "絶対パス", "リポジトリルート外", "制御文字(NUL)")
            # ルート自身を指す5パターンを検証します
            for root_self in (".", "./", "./.", ".\\", "docs/..", "docs\\.."):
                # validate_repositories_state_isolation での拒否を確認します
                with self.assertRaises(ValueError) as ctx_iso:
                    # 検証関数を実行します
                    validate_repositories_state_isolation(
                        [{"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": root_self}],
                        repo_root=root,
                    )
                # メッセージ文字列を取得します
                msg_iso = str(ctx_iso.exception)
                # ERR-VAL-006 含有を確認します
                self.assertIn("ERR-VAL-006", msg_iso)
                # HTTP 403 誤写像を防ぐため4キーワード非含有を確認します
                for kw in forbidden_kws:
                    # キーワード非混入を検証します
                    self.assertNotIn(kw, msg_iso)
                # resolve_active_state_file_path 直接呼出での拒否を確認します
                with self.assertRaises(ValueError) as ctx_act:
                    # 直接解決を実行します
                    resolve_active_state_file_path(
                        root,
                        {"repositories": [{"repo_id": "N-Y-Public/repo-a", "enabled": True, "state_file_path": root_self}]},
                    )
                # メッセージ文字列を取得します
                msg_act = str(ctx_act.exception)
                # ERR-VAL-006 含有を確認します
                self.assertIn("ERR-VAL-006", msg_act)
                # 4キーワード非含有を確認します
                for kw in forbidden_kws:
                    # キーワード非混入を検証します
                    self.assertNotIn(kw, msg_act)

            # local_rel_path='.' かつ固有 state_file_path の正常設定が引き続き許容されることを確認します
            ok_entries = validate_repositories_state_isolation(
                [{"repo_id": "N-Y-Public/repo-a", "enabled": True, "local_rel_path": ".", "state_file_path": "docs/reports/state_a.json"}],
                repo_root=root,
            )
            # 1件通過することを確認します
            self.assertEqual(len(ok_entries), 1)
            # resolve_safe_repo_rel_path 単体でも '.' が許容されることを確認します
            self.assertEqual(resolve_safe_repo_rel_path(root, ".", "."), root)

            # normalize_daemon_state が旧キー repositories_state を pop 除去することを確認します
            norm_st = autonomous_daemon.normalize_daemon_state({"repositories_state": {"N-Y-Public/old": {}}, "completed_issues": [1]})
            # repositories_state が存在しないことを確認します
            self.assertNotIn("repositories_state", norm_st)
            # 他の正常キーが保持されることを確認します
            self.assertEqual(norm_st["completed_issues"], [1])

            # 05_file_format_specification.md から DAT-FIL-007-F01 が削除されていることを確認します
            fmt_doc = (REPO_ROOT / "docs" / "03_detail_design" / "05_file_format_specification.md").read_text(encoding="utf-8")
            # 削除済みフィールド定義行が存在しないことを確認します
            self.assertNotIn("| `DAT-FIL-007-F01` |", fmt_doc)

    # @test TEST-UT-072
    # _resolve_err_val_006_http_status の HTTP 403/400 判定を単体検証します
    def test_resolve_err_val_006_http_status_helper(self) -> None:
        # 4種の境界違反メッセージが403になることを確認します
        for msg_403 in (
            "[ERR-VAL-006] 指定パスが許可ディレクトリ外です。",
            "[ERR-VAL-006] 設定パスに絶対パスは指定できません。",
            "[ERR-VAL-006] 設定パスがリポジトリルート外を参照しています。",
            "[ERR-VAL-006] 設定パスに不正な制御文字(NUL)は指定できません。",
        ):
            # HTTP 403 返却を確認します
            self.assertEqual(autonomous_gui_server._resolve_err_val_006_http_status(msg_403), 403)
        # 一般入力検証違反メッセージが400になることを確認します
        for msg_400 in (
            "[ERR-VAL-006] repositories[0].state_file_path にリポジトリルート自身は指定できません。",
            "[ERR-VAL-006] repositories[1].repo_id が重複しています。",
            "[ERR-VAL-006] repositories[0].state_file_path は必須です。",
        ):
            # HTTP 400 返却を確認します
            self.assertEqual(autonomous_gui_server._resolve_err_val_006_http_status(msg_400), 400)

    # @test TEST-IT-054
    # generate_reports.py と raw_telemetry_collector.py の二次設定読込SSOT統一を結合検証します
    def test_secondary_config_loaders_ssot_and_fallbacks(self) -> None:
        # generate_reports をインポートします
        import generate_reports
        # raw_telemetry_collector をインポートします
        import raw_telemetry_collector
        # 一時ディレクトリで正常/不正/不在の各パターンを検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを解決します
            root = Path(tmp).resolve()
            # テンプレートディレクトリを複製します
            tpl_dir = root / "docs" / "templates"
            # ディレクトリを作成します
            tpl_dir.mkdir(parents=True, exist_ok=True)
            # 日報・週報テンプレートを配置します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                # リポジトリ正本からコピーします
                (tpl_dir / tpl_name).write_text((REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"), encoding="utf-8")

            # 1. 設定不在時は default_factory 経由で日週報を正常生成できることを確認します
            emitted_default = generate_reports.generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-23",
                time_jst="07:30",
                report_mode="daily",
            )
            # 日報が1件生成されることを確認します
            self.assertEqual(len(emitted_default["generated_files"]), 1)

            # raw_telemetry_collector も設定不在時は空設定のまま落ちないことを確認します
            tel_absent = raw_telemetry_collector.collect_ai_and_git_raw_telemetry(repo_root=root)
            # config_raw が空辞書であることを確認します
            self.assertEqual(tel_absent["config_raw"], {})

            # 2. 不正設定（state_file_path 欠落）は generate_reports で ERR-VAL-006 拒否されることを確認します
            cfg_path = root / "scripts" / "autonomous_config.json"
            # scripts ディレクトリを作成します
            cfg_path.parent.mkdir(parents=True, exist_ok=True)
            # 欠落設定を書き込みます
            cfg_path.write_text(json.dumps({"repositories": [{"repo_id": "N-Y-Public/a", "enabled": True}]}), encoding="utf-8")
            # generate_daily_and_weekly_reports の拒否を確認します
            with self.assertRaises(ValueError) as gen_ctx:
                # 不正設定で実行します
                generate_reports.generate_daily_and_weekly_reports(
                    repo_root=root,
                    target_date="2026-12-23",
                    time_jst="07:30",
                    report_mode="daily",
                )
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(gen_ctx.exception))
            # _load_report_state の直接呼出でも欠落が拒否されることを確認します
            with self.assertRaises(ValueError) as load_ctx:
                # 欠落辞書を渡します
                generate_reports._load_report_state(root, {"repositories": [{"repo_id": "N-Y-Public/a", "enabled": True}]}, None)
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(load_ctx.exception))

            # raw_telemetry_collector は parse_error を保持したまま例外なく返却することを確認します
            tel_bad = raw_telemetry_collector.collect_ai_and_git_raw_telemetry(repo_root=root)
            # parse_error 記録を確認します
            self.assertIn("parse_error", tel_bad["config_raw"])

            # 3. 正常設定時は raw_telemetry_collector が resolve_active_state_file_path を経由することを確認します
            ok_cfg = _make_base_ssot_cfg()
            # カスタム固有パスを設定します
            ok_cfg["repositories"][0]["state_file_path"] = "docs/reports/custom_tel_state.json"
            # 設定を保存します
            cfg_path.write_text(json.dumps(ok_cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            # モックではなく実状態ファイルへデータを書き込んで鮮度取得を確認します
            custom_st = root / "docs" / "reports" / "custom_tel_state.json"
            # 親ディレクトリを作成します
            custom_st.parent.mkdir(parents=True, exist_ok=True)
            # 状態JSONを書き出します
            custom_st.write_text(json.dumps({"completed_issues": [89]}), encoding="utf-8")
            # テレメトリ収集を実行します
            tel_ok = raw_telemetry_collector.collect_ai_and_git_raw_telemetry(repo_root=root)
            # カスタム状態ファイルが存在検知されていることを確認します
            self.assertTrue(tel_ok["state_freshness"]["exists"])

    # @test TEST-ST-067
    # REST/SSE 双方での HTTP 403/400 一致返却と判定キーワード二重定義排除を総合検証します
    def test_rest_and_sse_err_val_006_status_parity_and_ssot_source(self) -> None:
        _p3 = patch.dict("os.environ", {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ssot"}, clear=False)
        _p3.start()
        self.addCleanup(_p3.stop)
        # ソースコード上で4キーワードタプル定義が1箇所のみであることを静的検証します
        gui_src = (REPO_ROOT / "scripts" / "autonomous_gui_server.py").read_text(encoding="utf-8")
        # キーワード4種を連結した旧インライン条件が0件であることを確認します
        self.assertEqual(gui_src.count('"許可ディレクトリ外" in msg'), 0)
        # 正本タプル定義が存在することを確認します
        self.assertEqual(gui_src.count("_ERR_VAL_006_FORBIDDEN_KEYWORDS"), 2)

        # スレッドおよびHTTPクライアントをインポートします
        import threading
        # urllib.error をインポートします
        import urllib.error
        # urllib.request をインポートします
        import urllib.request
        # 一時ディレクトリで REST/SSE 一致応答を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを正規化します
            root = Path(tmp).resolve()
            # scripts ディレクトリを作成します
            cfg_path = root / "scripts" / "autonomous_config.json"
            # 親ディレクトリを作成します
            cfg_path.parent.mkdir(parents=True, exist_ok=True)
            # 同一オリジンヘッダを準備します
            hdrs = {"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ssot"}
            # 期待ステータス対（ルート自身=400, ルート外=403）を検証します
            for bad_state, expected_code in ((".", 400), ("../outside.json", 403)):
                # 検証対象設定を構築します
                cfg = _make_base_ssot_cfg()
                # 不正状態パスを設定します
                cfg["repositories"][0]["state_file_path"] = bad_state
                # 設定ファイルを保存します
                cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
                # REST応答を取得します
                rest_st, _ct, rest_body, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/overview",
                    headers=hdrs,
                    body_bytes=b"",
                    repo_root=root,
                    fetch_github=False,
                )
                # RESTステータス一致を確認します
                self.assertEqual(rest_st, expected_code, msg=rest_body.decode("utf-8"))
                # SSE応答を取得するため一時HTTPサーバーを起動します
                httpd = autonomous_gui_server.create_gui_http_server(repo_root=root, host="127.0.0.1", port=0, fetch_github=False)
                # 割当ポートを取得します
                port = httpd.server_address[1]
                # サーバースレッドを準備します
                srv_thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
                # スレッドを開始します
                srv_thread.start()
                # 終了時に必ずサーバー停止します
                try:
                    # SSEエンドポイントのHTTPエラーを捕捉します
                    with self.assertRaises(urllib.error.HTTPError) as sse_ctx:
                        # 接続を発行します
                        urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/events?once=1", timeout=5)
                    # SSEステータス一致を確認します
                    self.assertEqual(sse_ctx.exception.code, expected_code)
                finally:
                    # サーバーを停止します
                    httpd.shutdown()
                    # ソケットを解放します
                    httpd.server_close()


if __name__ == "__main__":
    unittest.main()
