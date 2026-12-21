#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests/test_env_type_and_chk03_ssot.py

Issue #76 (PBI-072): 環境区分(env_type/env_policy)の3値SSOT統一・非正規値Fail-Fast拒否・
env_policy偽装と監視側上書きの完全撤廃・生テレメトリ検証(CHK-03)の正本参照化の単体・結合・総合テストです。
"""

# 標準ライブラリのJSONモジュールを読み込みます
import json
# 標準ライブラリのパス操作モジュールを読み込みます
from pathlib import Path
# 標準ライブラリのサブプロセスモジュールを読み込みます
import subprocess
# 標準ライブラリのシステムモジュールを読み込みます
import sys
# 標準ライブラリの一時ディレクトリモジュールを読み込みます
import tempfile
# 標準ライブラリの型変換用モジュールを読み込みます
from types import SimpleNamespace
# 標準ライブラリの単体テストフレームワークを読み込みます
import unittest
# 標準ライブラリのモックモジュールを読み込みます
from unittest.mock import patch

# リポジトリルート絶対パスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 検証対象のSSOT共通ヘルパー群を読み込みます
from autonomous_config_ssot import (  # noqa: E402
    VALID_ENV_TYPES,
    WORKER_STAGE_TO_WORKFLOW_STAGE,
    WORKFLOW_STAGE_TO_WORKER_STAGE,
    build_provider_cli_spec,
    extract_worker_cli_model_and_thinking,
    resolve_expected_stage_agent,
    validate_autonomous_config_schema,
    validate_env_type,
)
# デーモン本体モジュールを読み込みます
import autonomous_daemon  # noqa: E402
# GUIサーバー本体モジュールを読み込みます
import autonomous_gui_server  # noqa: E402
# 生テレメトリ収集モジュールを読み込みます
import raw_telemetry_collector  # noqa: E402
# サンドボックス監視モジュールを読み込みます
import sandbox_monitor  # noqa: E402


# テスト用プロバイダカタログ（autonomous_config.json準拠＋カスタム）を返す補助関数です
def _make_provider_catalog() -> dict:
    # 各プロバイダの最小定義辞書を返却します
    return {
        "antigravity": {
            "execution_mode": "cli",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": '--effort "{thinking_level}"',
            "default_model": "",
            "worker_commands": {"stage_a": '"{cli_bin}"{model_args}{thinking_args} --print "p"'},
        },
        "pi": {
            "execution_mode": "cli",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": '--thinking "{thinking_level}"',
            "default_model": "ternary-bonsai-2.5-27b",
            "worker_commands": {
                "stage_b3_detail": '"{cli_bin}"{model_args}{thinking_args} -p "p"',
                "stage_b4_impl": '"{cli_bin}"{model_args}{thinking_args} -p "p"',
            },
        },
        "local-llm": {
            "execution_mode": "cli",
            "model_flag_template": "",
            "thinking_level_flag_template": "",
            "default_model": "codellama",
            "worker_commands": {"stage_b4_impl": '"{cli_bin}" run {local_model_name} "p"'},
        },
        "llama-server": {
            "execution_mode": "http",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": "",
            "default_model": "ternary-bonsai-2.5-27b",
            "worker_commands": {"stage_b1_req": "p"},
        },
        "custom-tpl": {
            "execution_mode": "cli",
            "model_flag_template": '--llm-model "{model_name}"',
            "thinking_level_flag_template": "--reason={thinking_level}",
            "default_model": "custom-default",
            "worker_commands": {"stage_b4_impl": '"{cli_bin}"{model_args}{thinking_args}'},
        },
    }


# テスト用の最小SSOT設定辞書を作成する補助関数です
def _make_ssot_config(repositories: list | None = None, providers: dict | None = None) -> dict:
    # 責務分離型SSOT設定辞書を返却します
    return {
        "daemon": {
            "poll_interval_seconds": 30,
            "stage_execution_mode": "split",
            "branch_strategy": "local_stacked",
            "sync_origin_main": True,
            "pr_drafts_dir": "docs/reports/pr_drafts",
            "agent_providers": _make_provider_catalog() if providers is None else providers,
            "worker_commands": {},
            "dod_commands": [],
        },
        "gui_server": {
            "host": "127.0.0.1",
            "port": 8787,
            "allowed_origins": ["http://127.0.0.1:8787", "http://localhost:8787"],
            "token_env_var": "AUTONOMOUS_GUI_TOKEN",
            "sse_heartbeat_seconds": 15,
            "github_cache_ttl_seconds": 30,
            "done_lane_max_items": 10,
        },
        "repositories": repositories
        if repositories is not None
        else [
            {
                "repo_id": "N-Y-Public/marp-slide-mcp",
                "enabled": True,
                "local_rel_path": ".",
                "max_concurrent_issues": 1,
                "active_agent_provider": "antigravity",
                "model_name": "gemini-4-neon",
                "thinking_level": "high",
                "env_policy": "local-vm",
                "state_file_path": "docs/reports/daemon_state.json",
                "stage_agents": {},
            }
        ],
    }


# PBI-072 単体テストクラスです
class TestEnvTypeAndChk03SsotUnit(unittest.TestCase):
    # @test TEST-UT-058
    # validate_env_type・classify_execution_environment・_resolve_cycle_stage_context のSSOT境界を検証します
    def test_env_type_validation_and_cycle_stage_context_separation(self) -> None:
        # 正規3値が一致定義されていることを確認します
        self.assertEqual(VALID_ENV_TYPES, ("local", "local-vm", "cloud"))
        # 前後空白付き正規値はstripされて通過することを確認します
        self.assertEqual(validate_env_type(" local-vm "), "local-vm")
        # 正常3値すべてがclassify_execution_environmentをそのまま通過することを確認します
        for ok_env in VALID_ENV_TYPES:
            # 明示指定した正規値がそのまま返却されることを確認します
            self.assertEqual(sandbox_monitor.classify_execution_environment(env_override=ok_env), ok_env)
        # env_override=None時は自動判定が機能することを確認します
        self.assertEqual(
            sandbox_monitor.classify_execution_environment(env_override=None, env_vars={}, dockerenv_exists=True),
            "local-vm",
        )
        # 非正規値・空・大文字・None・非文字列はすべてERR-VAL-006で拒否されることを確認します
        for bad_val in (None, "", "   ", "LOCAL-VM", "docker-container", "local-http", "invalid", 123, True):
            # validate_env_type が Fail-Fast 拒否することを検証します
            with self.assertRaisesRegex(ValueError, r"ERR-VAL-006"):
                validate_env_type(bad_val, field_name="env_policy")
            # None以外の不正値がclassify_execution_environmentで再プローブされず拒否されることを検証します
            if bad_val is not None:
                # 例外が送出されることを確認します
                with self.assertRaisesRegex(ValueError, r"ERR-VAL-006"):
                    sandbox_monitor.classify_execution_environment(env_override=bad_val)  # type: ignore[arg-type]

        # スキーマ検証でenv_policy省略は許可・明示不正は拒否されることを確認します
        cfg_omit = _make_ssot_config()
        # キーを削除します
        del cfg_omit["repositories"][0]["env_policy"]
        # 省略時は例外なく通過することを確認します
        validate_autonomous_config_schema(cfg_omit, require_repositories=True)
        # 明示null/大文字/非正規値はスキーマ検証で拒否されることを確認します
        for bad_policy in (None, "", "LOCAL-VM", "docker-container", "local-http", 99):
            # テスト用設定辞書を複製します
            cfg_bad = _make_ssot_config()
            # 不正値を代入します
            cfg_bad["repositories"][0]["env_policy"] = bad_policy
            # ERR-VAL-006 が送出されることを確認します
            with self.assertRaisesRegex(ValueError, r"ERR-VAL-006"):
                validate_autonomous_config_schema(cfg_bad, require_repositories=True)

        # _resolve_cycle_stage_context が local-http / docker-container を生成せず分離返却することを検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時リポジトリルートを解決します
            root = Path(tmpdir)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # B1-ReqにHTTPプロバイダ（llama-server）を設定します
            cfg = _make_ssot_config()
            # HTTPプロバイダ上書きを設定します
            cfg["repositories"][0]["stage_agents"] = {
                "B1-Req": {"agent_provider": "llama-server", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"}
            }
            # 設定ファイルを保存します
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg), encoding="utf-8")
            # HTTP工程のテレメトリコンテキストを解決します
            ctx_http = autonomous_daemon._resolve_cycle_stage_context(
                repo_root=root,
                stage_key="B1-Req",
                default_provider="antigravity",
                default_model="gemini-4-neon",
                default_thinking="high",
                default_env_type="local-vm",
                explicit_provider=None,
                explicit_model=None,
                explicit_thinking=None,
                telemetry_repo_id="N-Y-Public/marp-slide-mcp",
            )
            # env_typeが正規値local-vmのまま（local-httpにならない）であることを確認します
            self.assertEqual(ctx_http["env_type"], "local-vm")
            # execution_modeがhttpとして別キー保持されることを確認します
            self.assertEqual(ctx_http["execution_mode"], "http")
            # コンテナ内CLI工程でもdocker-containerにならず正規値local-vmであることを確認します
            with patch.object(autonomous_daemon, "is_running_in_container", return_value=True):
                # B2-Arch（CLI工程）のコンテキストを解決します
                ctx_cli = autonomous_daemon._resolve_cycle_stage_context(
                    repo_root=root,
                    stage_key="B2-Arch",
                    default_provider="antigravity",
                    default_model="gemini-4-neon",
                    default_thinking="high",
                    default_env_type="local-vm",
                    explicit_provider=None,
                    explicit_model=None,
                    explicit_thinking=None,
                    telemetry_repo_id="N-Y-Public/marp-slide-mcp",
                )
            # env_typeが正規値local-vmであることを確認します
            self.assertEqual(ctx_cli["env_type"], "local-vm")
            # execution_modeがcliであることを確認します
            self.assertEqual(ctx_cli["execution_mode"], "cli")
            # 非正規default_env_typeはERR-VAL-006で即拒否されることを確認します
            with self.assertRaisesRegex(ValueError, r"ERR-VAL-006"):
                autonomous_daemon._resolve_cycle_stage_context(
                    repo_root=root,
                    stage_key="B2-Arch",
                    default_provider="antigravity",
                    default_model="gemini-4-neon",
                    default_thinking="high",
                    default_env_type="docker-container",
                    explicit_provider=None,
                    explicit_model=None,
                    explicit_thinking=None,
                    telemetry_repo_id="N-Y-Public/marp-slide-mcp",
                )

    # @test TEST-UT-059
    # SSOT工程マップ・build_provider_cli_spec・extract_worker_cli_model_and_thinking・resolve_expected_stage_agent を検証します
    def test_provider_cli_spec_extraction_and_expected_stage_agent(self) -> None:
        # 標準9工程正本マップと逆引きマップが完全一致することを確認します
        self.assertEqual(len(WORKFLOW_STAGE_TO_WORKER_STAGE), 9)
        # 逆引きマップがdaemon側インポートと同一参照であることを確認します
        self.assertIs(autonomous_daemon.WORKER_STAGE_TO_WORKFLOW_STAGE, WORKER_STAGE_TO_WORKFLOW_STAGE)
        # カタログから軽量仕様を生成します
        catalog = _make_provider_catalog()
        # local-llmのuses_positional_local_modelがTrueになることを確認します
        llm_spec = build_provider_cli_spec(catalog["local-llm"])
        # 位置引数フラグを確認します
        self.assertTrue(llm_spec["uses_positional_local_model"])
        # antigravityは位置引数方式でないことを確認します
        self.assertFalse(build_provider_cli_spec(catalog["antigravity"])["uses_positional_local_model"])

        # pi の --model と --thinking を抽出できることを確認します
        ext_pi = extract_worker_cli_model_and_thinking(
            '"pi" --model "ternary-bonsai-2.5-27b" --thinking "medium" -p "hi"',
            catalog["pi"],
        )
        # 抽出結果が一致することを確認します
        self.assertEqual(ext_pi, {"model_name": "ternary-bonsai-2.5-27b", "thinking_level": "medium", "model_extractable": True, "thinking_extractable": True})

        # スペース含むモデル名・イコール区切り・クォートなしカスタムテンプレートを抽出できることを確認します
        ext_space = extract_worker_cli_model_and_thinking(
            '"agy" --model="Orchestrator (Gemini 4 Neon)" --effort xhigh --print "p"',
            catalog["antigravity"],
        )
        # モデル名内の空白・括弧が欠損せず抽出されることを確認します
        self.assertEqual(ext_space["model_name"], "Orchestrator (Gemini 4 Neon)")
        # 思考レベルが抽出されることを確認します
        self.assertEqual(ext_space["thinking_level"], "xhigh")

        # カスタムテンプレート（--llm-model / --reason=）を抽出できることを確認します
        ext_custom = extract_worker_cli_model_and_thinking(
            '"mycli" --llm-model custom-x --reason=high',
            catalog["custom-tpl"],
        )
        # カスタムモデル抽出結果を確認します
        self.assertEqual(ext_custom["model_name"], "custom-x")
        # カスタム思考レベル抽出結果を確認します
        self.assertEqual(ext_custom["thinking_level"], "high")

        # local-llm の位置引数 run <model> を抽出できることを確認します
        ext_local = extract_worker_cli_model_and_thinking('"ollama" run qwen2.5-coder "prompt"', llm_spec)
        # モデル名が抽出されることを確認します
        self.assertEqual(ext_local["model_name"], "qwen2.5-coder")
        # 抽出可能フラグを確認します
        self.assertTrue(ext_local["model_extractable"])

        # llama-server の HTTP表記（明示モデルおよび空モデル()）とCLIフォールスルーを検証します
        ext_http = extract_worker_cli_model_and_thinking(
            "HTTP POST http://127.0.0.1:8080/v1 (ternary-bonsai-2.5-27b)",
            build_provider_cli_spec(catalog["llama-server"]),
        )
        # HTTP明示モデルが抽出されることを確認します
        self.assertEqual(ext_http["model_name"], "ternary-bonsai-2.5-27b")
        # 空モデル()のHTTP表記はmodel_name=""かつmodel_extractable=Trueとなることを確認します
        ext_http_empty = extract_worker_cli_model_and_thinking(
            "HTTP POST http://127.0.0.1:8080/v1 ()",
            build_provider_cli_spec(catalog["llama-server"]),
        )
        # 空モデル名を確認します
        self.assertEqual(ext_http_empty["model_name"], "")
        # 抽出可能フラグを確認します
        self.assertTrue(ext_http_empty["model_extractable"])
        # HTTPプロバイダがCLIテンプレートで呼ばれた場合はCLIフラグ抽出へフォールスルーすることを確認します
        ext_http_cli = extract_worker_cli_model_and_thinking(
            '"llama-cli" --model "override-m"',
            build_provider_cli_spec(catalog["llama-server"]),
        )
        # CLIフラグ由来モデルが抽出されることを確認します
        self.assertEqual(ext_http_cli["model_name"], "override-m")

        # provider_cfg=None時は例外を出さず抽出不可Falseを返すことを確認します
        self.assertEqual(
            extract_worker_cli_model_and_thinking('"x" --model "a"', None),
            {"model_name": "", "thinking_level": "", "model_extractable": False, "thinking_extractable": False},
        )

        # resolve_expected_stage_agent: stage_agents定義時はstartup_optsを継承しないことを確認します
        repo_cfg = {
            "active_agent_provider": "antigravity",
            "model_name": "gemini-4-neon",
            "thinking_level": "high",
            "stage_agents": {
                "B3-Detail": {"agent_provider": "pi", "model_name": "ternary-bonsai-2.5-27b"},
            },
        }
        # startup_optsに別プロバイダ・思考レベル高を渡します
        startup_opts = {"agent_provider": "antigravity", "model_name": "gemini-4-neon", "thinking_level": "high"}
        # B3-Detailの期待値を解決します
        exp_b3 = resolve_expected_stage_agent(repo_cfg, catalog, startup_opts, "B3-Detail")
        # stage_override由来であることを確認します
        self.assertEqual(exp_b3["source"], "stage_override")
        # プロバイダがpiであることを確認します
        self.assertEqual(exp_b3["agent_provider"], "pi")
        # 思考レベルがstartup_opts(high)を継承せずdefaultであることを確認します
        self.assertEqual(exp_b3["thinking_level"], "default")
        # 汎用stage_b時はstartup_opts→repo_cfg既定値となることを確認します
        exp_sb = resolve_expected_stage_agent(repo_cfg, catalog, startup_opts, "stage_b")
        # 解決元を確認します
        self.assertEqual(exp_sb["source"], "startup_or_repository_default")
        # モデル名がgemini-4-neonであることを確認します
        self.assertEqual(exp_sb["model_name"], "gemini-4-neon")

    # @test TEST-UT-060
    # inspect_worker_environment の Fail-Closed（unknown＋ESCAPE_DETECTED）と CHK-03 境界異常系を検証します
    def test_inspect_env_fail_closed_and_chk03_edge_cases(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmpdir:
            # ルートパスを解決します
            root = Path(tmpdir)
            # invalid_env_type_reason指定時は監視側環境で上書きせずenv_type="unknown"かつESCAPE_DETECTEDとなることを検証します
            res_bad_env = sandbox_monitor.inspect_worker_environment(
                session_id="sess-bad",
                repo_root=root,
                env_override=None,
                dockerenv_exists=True,
                invalid_env_type_reason="env_type is missing",
            )
            # 監視側local-vmに上書きされないことを確認します
            self.assertEqual(res_bad_env["env_type"], "unknown")
            # 健全性がESCAPE_DETECTEDであることを確認します
            self.assertEqual(res_bad_env["health_status"], "ESCAPE_DETECTED")
            # 既存docker_isolation層がESCAPE_DETECTEDであることを確認します
            self.assertEqual(res_bad_env["boundary_checks"]["docker_isolation"]["status"], "ESCAPE_DETECTED")
            # エラーコードERR-ENV-005が含まれることを確認します
            self.assertIn("ERR-ENV-005", res_bad_env["boundary_checks"]["docker_isolation"]["detail"])

        # CHK-03: parse_error時は無言MATCHにせずMISMATCHとなることを検証します
        checks_err = raw_telemetry_collector.build_truth_verification_checks(
            docker_data={"available": False, "probes": {"docker_info": {"status": "UNAVAILABLE"}}},
            ai_git_data={"config_raw": {"parse_error": "[ERR-VAL-006] bad env_policy"}, "live_pid": {"alive": False}, "pid_lock": {}},
            host_data={"execution_scope": "host-windows", "external_connections": []},
            command_data={"entries": []},
            console_data={"lines": []},
        )
        # CHK-03結果を取り出します
        chk03_err = {c["check_id"]: c for c in checks_err}["CHK-03"]
        # MISMATCHになることを確認します
        self.assertEqual(chk03_err["status"], "MISMATCH")

        # CHK-03: 抽出可能方式でモデル欠落（未抽出）時はMISMATCH（HC-76-02案A）となることを検証します
        cfg_chk = _make_ssot_config()
        # 投影済みカタログに変換します
        cfg_chk["daemon"]["agent_providers"] = {k: build_provider_cli_spec(v) for k, v in cfg_chk["daemon"]["agent_providers"].items()}
        # モデルフラグなしの改竄コマンドを渡します
        checks_missing = raw_telemetry_collector.build_truth_verification_checks(
            docker_data={"available": False, "probes": {"docker_info": {"status": "UNAVAILABLE"}}},
            ai_git_data={
                "config_raw": cfg_chk,
                "live_pid": {"alive": False},
                "pid_lock": {},
                "latest_worker_command": {"category": "worker_stage_a", "stage_key": "A-Plan", "agent_provider": "antigravity", "command_raw": '"agy" --print "no model flag"'},
            },
            host_data={"execution_scope": "host-windows", "external_connections": []},
            command_data={"entries": []},
            console_data={"lines": []},
        )
        # CHK-03結果を取り出します
        chk03_missing = {c["check_id"]: c for c in checks_missing}["CHK-03"]
        # 未検査スルーせずMISMATCHになることを確認します
        self.assertEqual(chk03_missing["status"], "MISMATCH")


# PBI-072 結合・総合テストクラスです
class TestEnvTypeAndChk03SsotIntegrationAndSystem(unittest.TestCase):
    # @test TEST-IT-047
    # @test TEST-ST-059
    # env_policy検証・?env=検証・欠損/非正規env_type Fail-Closed隔離・SCR-010/カンバン非誤認表示を貫通検証します
    def test_gui_env_policy_fail_fast_and_missing_env_type_fail_closed(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmpdir:
            # ルートパスを解決します
            root = Path(tmpdir)
            # 必要ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # reportsディレクトリを作成します
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # SSOT設定ファイルを保存します
            cfg = _make_ssot_config()
            # 設定を書き込みます
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg), encoding="utf-8")
            # 欠損・非正規env_typeを持つactive_sessionsを含む状態を保存します
            state_obj = {
                "active_sessions": [
                    {"session_id": "s-missing", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 76, "runtime_state": "RUNNING"},
                    {"session_id": "s-legacy", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 77, "env_type": "local-http", "runtime_state": "RUNNING"},
                ],
                "in_progress_issues": [76],
            }
            # 状態ファイルを書き込みます
            (root / "docs" / "reports" / "daemon_state.json").write_text(json.dumps(state_obj), encoding="utf-8")
            # トークン環境変数を一時設定してGUI APIを直接テストします
            with patch.dict("os.environ", {"AUTONOMOUS_GUI_TOKEN": "tok-test"}):
                # 不正env_policy送信時はHTTP 400 ERR-VAL-006で拒否されることを検証します
                bad_cfg = _make_ssot_config()
                # 非正規env_policyを代入します
                bad_cfg["repositories"][0]["env_policy"] = "docker-container"
                # PUTリクエストを実行します
                st_bad_put, _ct1, body_bad_put, _hdr = autonomous_gui_server.handle_gui_http_request(
                    repo_root=root,
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers={"Authorization": "Bearer tok-test", "Origin": "http://127.0.0.1:8787"},
                    body_bytes=json.dumps({"repositories": bad_cfg["repositories"]}).encode("utf-8"),
                )
                # HTTP 400を検証します
                self.assertEqual(st_bad_put, 400)
                # ERR-VAL-006コードを確認します
                self.assertIn("ERR-VAL-006", body_bad_put.decode("utf-8"))

                # 不正?env=クエリ送信時はHTTP 400 ERR-VAL-006で拒否されることを検証します
                st_bad_env_q, _ct2, body_bad_env_q, _hdr2 = autonomous_gui_server.handle_gui_http_request(
                    repo_root=root,
                    method="GET",
                    raw_path="/api/v1/environments?env=docker-container",
                    headers={"Authorization": "Bearer tok-test"},
                    body_bytes=b"",
                )
                # HTTP 400を検証します
                self.assertEqual(st_bad_env_q, 400)
                # ERR-VAL-006コードを確認します
                self.assertIn("ERR-VAL-006", body_bad_env_q.decode("utf-8"))

                # 正常?env=unknown取得で欠損・非正規2件がenv_policy偽装なくunknown/ESCAPE_DETECTEDになることを検証します
                st_env_ok, _ct3, body_env_ok, _hdr3 = autonomous_gui_server.handle_gui_http_request(
                    repo_root=root,
                    method="GET",
                    raw_path="/api/v1/environments?env=unknown",
                    headers={"Authorization": "Bearer tok-test"},
                    body_bytes=b"",
                )
                # HTTP 200を確認します
                self.assertEqual(st_env_ok, 200)
                # 応答JSONを解析します
                env_payload = json.loads(body_env_ok.decode("utf-8"))
                # unknown件数が2件であることを確認します
                self.assertEqual(env_payload["summary"]["by_env_type"]["unknown"], 2)
                # 2件ともenv_type="unknown"かつESCAPE_DETECTEDであることを確認します
                for sess in env_payload["environments"]:
                    # 環境区分を確認します
                    self.assertEqual(sess["env_type"], "unknown")
                    # 健全性を確認します
                    self.assertEqual(sess["health_status"], "ESCAPE_DETECTED")
                    # docker_isolation層の異常を確認します
                    self.assertEqual(sess["boundary_checks"]["docker_isolation"]["status"], "ESCAPE_DETECTED")

            # カンバンカードでもenv_policy("local-vm")偽装されずenv_type="unknown"になることを検証します
            snap = autonomous_gui_server.build_dashboard_snapshot(repo_root=root, fetch_github=False)
            # 対象Issue #76カードを抽出します
            card_76 = [c for c in snap["issue_cards"] if c.get("issue_number") == 76][0]
            # カードのenv_typeがunknownであることを確認します
            self.assertEqual(card_76["env_type"], "unknown")
            # サンドボックス集計にもunknown=2が計上されることを確認します
            self.assertEqual(snap["sandbox_summary"]["by_env_type"]["unknown"], 2)

            # gui/app.js に誤認フォールバック "local-vm" が残っていないこと、gui/index.html にunknownフィルタがあることを確認します
            app_js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
            # カンバンカードが非誤認表示"-"になっていることを確認します
            self.assertIn('card.env_type || "-"', app_js_text)
            # 環境監視テーブルがunknown表示になっていることを確認します
            self.assertIn('sess.env_type || "unknown"', app_js_text)
            # HTML側にunknownフィルタオプションがあることを確認します
            index_html_text = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
            # option value="unknown" の存在を確認します
            self.assertIn('option value="unknown"', index_html_text)

    # @test TEST-IT-048
    # @test TEST-ST-060
    # 監査台帳記録→worker_review_gate除外→CHK-03全プロバイダ/工程別正本照合を一気通貫検証します
    def test_audit_record_to_chk03_stage_agents_and_all_providers(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmpdir:
            # ルートパスを解決します
            root = Path(tmpdir)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # reportsディレクトリを作成します
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # stage_agentsで異種プロバイダを設定したSSOT設定を作成します
            cfg = _make_ssot_config()
            # B3-Detail=pi(thinking省略→default), B4-Impl=pi(medium), B5-Test=local-llm(空→codellama), B1-Req=llama-server(空→())
            cfg["repositories"][0]["stage_agents"] = {
                "B1-Req": {"agent_provider": "llama-server", "model_name": "", "thinking_level": "default"},
                "B3-Detail": {"agent_provider": "pi", "model_name": "ternary-bonsai-2.5-27b"},
                "B4-Impl": {"agent_provider": "pi", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "medium"},
                "B5-Test": {"agent_provider": "local-llm", "model_name": "", "thinking_level": "default"},
            }
            # 設定ファイルを書き込みます
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg), encoding="utf-8")

            # 1. execute_stateless_worker_stage() が stage_key と agent_provider を監査台帳へ記録することを検証します
            with patch.object(autonomous_daemon, "resolve_agent_cli_executable", return_value={"available": True, "executable_path": "pi"}), patch.object(
                autonomous_daemon.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"ok", stderr=b"", pid=1234)
            ):
                # B4-Implをモック実行します
                autonomous_daemon.execute_stateless_worker_stage(
                    stage_name="stage_b4_impl",
                    issue_info={"issue_number": 76, "title": "test"},
                    repo_root=root,
                    agent_role="ROLE-DEV",
                    agent_provider="pi",
                    model_name="ternary-bonsai-2.5-27b",
                    thinking_level="medium",
                )
            # 監査台帳を読み込みます
            audit_lines = (root / "docs" / "reports" / "raw_command_audit.jsonl").read_text(encoding="utf-8").splitlines()
            # 最新レコードをJSON解析します
            last_rec = json.loads(audit_lines[-1])
            # stage_keyがB4-Implで記録されていることを確認します
            self.assertEqual(last_rec["stage_key"], "B4-Impl")
            # agent_providerがpiで記録されていることを確認します
            self.assertEqual(last_rec["agent_provider"], "pi")

            # 2. worker_review_gate が latest_worker_command から除外されることを確認します
            def _noop_runner(_argv: list, **_kwargs: object) -> SimpleNamespace:
                # 空成功を返却します
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            # review_gate を先頭に置いたコマンド配列を渡します
            ai_git = raw_telemetry_collector.collect_ai_and_git_raw_telemetry(
                repo_root=root,
                runner=_noop_runner,
                command_entries=[
                    {"category": "worker_review_gate", "command_raw": "python3 scripts/autonomous_dev_loop.py review-gate"},
                    last_rec,
                ],
                daemon_status={"running": False},
            )
            # review_gateではなくB4-Implのレコードが採用されることを確認します
            self.assertEqual(ai_git["latest_worker_command"]["category"], "worker_stage_b4_impl")
            # config_raw.daemon.agent_providers に軽量CLI仕様が投影されていることを確認します
            self.assertIn("pi", ai_git["config_raw"]["daemon"]["agent_providers"])
            # プロンプト本文(worker_commands)が含まれないことを確認します
            self.assertNotIn("worker_commands", ai_git["config_raw"]["daemon"]["agent_providers"]["pi"])

            # ヘルパー: 特定ワーカーレコードでCHK-03のstatusを返します
            def _run_chk03(entry: dict) -> str:
                # ai_git辞書を複製差し替えして評価します
                payload = dict(ai_git)
                # 最新ワーカーレコードを差し替えます
                payload["latest_worker_command"] = entry
                # クロスチェックを実行します
                checks = raw_telemetry_collector.build_truth_verification_checks(
                    docker_data={"available": False, "probes": {"docker_info": {"status": "UNAVAILABLE"}}},
                    ai_git_data=payload,
                    host_data={"execution_scope": "host-windows", "external_connections": []},
                    command_data={"entries": [entry]},
                    console_data={"lines": []},
                )
                # CHK-03のstatusを返却します
                return {c["check_id"]: c["status"] for c in checks}["CHK-03"]

            # B4-Impl 実レコード（pi / medium）はMATCHになることを確認します
            self.assertEqual(_run_chk03(last_rec), "MATCH")
            # B4-Impl で --thinking "low" に改変した場合はMISMATCHになることを確認します
            self.assertEqual(
                _run_chk03({"category": "worker_stage_b4_impl", "stage_key": "B4-Impl", "agent_provider": "pi", "command_raw": '"pi" --model "ternary-bonsai-2.5-27b" --thinking "low" -p "p"'}),
                "MISMATCH",
            )
            # B3-Detail（thinking省略→default）で --thinking なしはMATCHになることを確認します
            self.assertEqual(
                _run_chk03({"category": "worker_stage_b3_detail", "stage_key": "B3-Detail", "agent_provider": "pi", "command_raw": '"pi" --model "ternary-bonsai-2.5-27b" -p "p"'}),
                "MATCH",
            )
            # B5-Test（local-llm空→codellama展開）はrun codellamaでMATCH・deepseek-r1でMISMATCHになることを確認します
            self.assertEqual(
                _run_chk03({"category": "worker_stage_b5_test", "stage_key": "B5-Test", "agent_provider": "local-llm", "command_raw": '"ollama" run codellama "p"'}),
                "MATCH",
            )
            # 不一致ローカルモデルを検出します
            self.assertEqual(
                _run_chk03({"category": "worker_stage_b5_test", "stage_key": "B5-Test", "agent_provider": "local-llm", "command_raw": '"ollama" run deepseek-r1 "p"'}),
                "MISMATCH",
            )
            # B1-Req（llama-server空モデル）は()でMATCH・想定外モデル指定でMISMATCHになることを確認します
            self.assertEqual(
                _run_chk03({"category": "worker_stage_b1_req", "stage_key": "B1-Req", "agent_provider": "llama-server", "command_raw": "HTTP POST http://127.0.0.1:8080/v1 ()"}),
                "MATCH",
            )
            # 想定外HTTPモデル送信を検出します
            self.assertEqual(
                _run_chk03({"category": "worker_stage_b1_req", "stage_key": "B1-Req", "agent_provider": "llama-server", "command_raw": "HTTP POST http://127.0.0.1:8080/v1 (unexpected-model)"}),
                "MISMATCH",
            )


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
