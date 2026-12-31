#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PBI-055: Stage A・Stage B 各工程ごとの使用エージェント選択・ローカルLLMハーネス・GUI設定機能の検証テスト群。"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# IOストリームモック用モジュールをインポートします
import io
# JSON処理用モジュールをインポートします
import json
# OS環境変数操作用モジュールをインポートします
import os
# 正規表現用モジュールをインポートします
import re
# サブプロセス実行用モジュールをインポートします
import subprocess
# Python検索パス操作用モジュールをインポートします
import sys
# 一時ディレクトリ作成用モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
from unittest import mock
# ファイルパス操作用クラスをインポートします
from pathlib import Path
# 型ヒント用コレクションをインポートします
from typing import Any, Dict, List

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scripts ディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# テスト対象のデーモン・工程別エージェント関数群をインポートします
from autonomous_daemon import (  # noqa: E402
    STANDARD_WORKFLOW_STAGES,
    execute_stateless_worker_stage,
    get_default_agent_providers,
    get_provider_model_catalog,
    get_recommended_hybrid_stage_agents_preset,
    invoke_http_chat_completion_worker,
    resolve_agent_cli_executable,
    resolve_stage_agent_config,
    resolve_worker_command_templates,
    validate_safe_endpoint_url,
    validate_stage_agents_config,
)
# テスト対象のGUIサーバー関数群をインポートします
from autonomous_gui_server import (  # noqa: E402
    _update_repositories_config,
    handle_gui_http_request,
    load_gui_config,
)


# ---------------------------------------------------------------------------
# テスト補助モッククラス・関数
# ---------------------------------------------------------------------------
# urllib.request.urlopen 互換のモックHTTPレスポンスクラスです
class _FakeHttpResponse:
    # 応答バイト列を保持してコンテキストマネージャとして初期化します
    def __init__(self, body_obj: Dict[str, Any]) -> None:
        # JSON文字列をUTF-8バイト列として保持します
        self._raw = json.dumps(body_obj, ensure_ascii=False).encode("utf-8")

    # バイト列を返却します
    def read(self) -> bytes:
        # 保持済みバイト列を返します
        return self._raw

    # with 句の開始処理です
    def __enter__(self) -> "_FakeHttpResponse":
        # 自身を返却します
        return self

    # with 句の終了処理です
    def __exit__(self, _exc_type: Any, _exc_val: Any, _exc_tb: Any) -> bool:
        # 例外を抑制せず False を返却します
        return False


# ---------------------------------------------------------------------------
# @test TEST-UT-032
# ---------------------------------------------------------------------------
# 工程別エージェント設定検証・解決・推奨プリセット・ローカルLLMカタログおよびHTTPチャット呼出の単体テストクラスです
class TestPerStageAgentConfigAndHttpWorkerUnit(unittest.TestCase):
    # TEST-UT-032: hermes/pi/llama-server カタログ同期、validate_stage_agents_config 境界/異常、resolve_stage_agent_config フォールバック、および invoke_http_chat_completion_worker を検証します
    def test_catalog_validation_resolution_preset_and_http_worker(self) -> None:
        # 1. 実リポジトリの JSON と Python の全9プロバイダ定義が完全一致することを確認します
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # JSON のプロバイダ定義を取得します
        json_providers = real_cfg["daemon"]["agent_providers"]
        # Python の組み込みプロバイダ定義を取得します
        py_providers = get_default_agent_providers()
        # 1文字の差異もなく一致することを検証します
        self.assertEqual(json_providers, py_providers)

        # カタログ関数から実行モードとモデル一覧を取得します
        catalog = get_provider_model_catalog(REPO_ROOT)
        # hermes, pi, mistral-vibe, llama-server を含む全9プロバイダが含まれることを確認します
        self.assertEqual(
            set(catalog.keys()),
            {"antigravity", "hermes", "pi", "mistral-vibe", "llama-server", "claude-code", "github-copilot", "local-llm", "custom"},
        )
        # hermes が CLI モードかつ ternary-bonsai-2.5-27b 既定であることを確認します
        self.assertEqual(catalog["hermes"]["execution_mode"], "cli")
        # hermes 既定モデルを検証します
        self.assertEqual(catalog["hermes"]["default_model"], "ternary-bonsai-2.5-27b")
        # pi が CLI モードかつ thinking_levels を持つことを確認します
        self.assertEqual(catalog["pi"]["execution_mode"], "cli")
        # pi のモデル思考レベルを確認します
        self.assertIn("high", catalog["pi"]["models"][0]["thinking_levels"])
        # llama-server が HTTP モードかつ OpenAI 互換エンドポイントを持つことを確認します
        self.assertEqual(catalog["llama-server"]["execution_mode"], "http")
        # llama-server の API 種別を検証します
        self.assertEqual(catalog["llama-server"]["api_type"], "openai-compatible")
        # llama-server の既定エンドポイントを確認します
        self.assertEqual(catalog["llama-server"]["endpoint_url"], "http://127.0.0.1:8080/v1")

        # 2. 推奨ハイブリッドプリセット（HC-55-02 案A準拠）が全9工程を網羅し検証を通過することを確認します
        preset = get_recommended_hybrid_stage_agents_preset()
        # 全9工程が含まれることを確認します
        self.assertEqual(tuple(preset.keys()), STANDARD_WORKFLOW_STAGES)
        # HC-55-02 案Aの確定値（A-Plan=medium, B2-Arch=high）を確認します
        self.assertEqual(preset["A-Plan"]["thinking_level"], "medium")
        # B2-Arch 思考レベルを確認します
        self.assertEqual(preset["B2-Arch"]["thinking_level"], "high")
        # プリセット全体が validate_stage_agents_config を通過することを確認します
        validated_preset = validate_stage_agents_config(REPO_ROOT, preset, default_provider="antigravity")
        # B3-Detail の 64K 枠を確認します
        self.assertEqual(validated_preset["B3-Detail"]["execution_options"]["context_window_tokens"], 65536)
        # B5-Test のエスカレーション先を確認します
        self.assertEqual(validated_preset["B5-Test"]["execution_options"]["escalation_agent_provider"], "antigravity")

        # 3. 境界値（最小・最大）と空・None の正常処理を検証します
        self.assertEqual(validate_stage_agents_config(REPO_ROOT, None), {})
        # 空辞書が許容されることを確認します
        self.assertEqual(validate_stage_agents_config(REPO_ROOT, {}), {})
        # 境界値ちょうど（1024 / 2097152, 1 / 10, https://）が通過することを確認します
        boundary_ok = validate_stage_agents_config(
            REPO_ROOT,
            {
                "B3-Detail": {
                    "agent_provider": "llama-server",
                    "model_name": "ternary-bonsai-2.5-27b",
                    "thinking_level": "default",
                    "execution_options": {
                        "context_window_tokens": 1024,
                        "require_docker_isolation": False,
                        "endpoint_url": "https://127.0.0.1:8443/v1",
                        "escalation_retry_threshold": 1,
                    },
                },
                "B5-Test": {
                    "agent_provider": "pi",
                    "model_name": "qwen2.5-coder",
                    "thinking_level": "high",
                    "execution_options": {
                        "context_window_tokens": 2097152,
                        "require_docker_isolation": True,
                        "escalation_model_name": "ternary-bonsai-2.5-27b",
                        "escalation_thinking_level": "low",
                        "escalation_retry_threshold": 10,
                    },
                },
            },
        )
        # 正規化された B5-Test エスカレーション先プロバイダが工程プロバイダ pi を継承していることを確認します
        self.assertEqual(boundary_ok["B5-Test"]["execution_options"]["escalation_agent_provider"], "pi")

        # 4. 未知工程キー・未知オプションキー・境界外・型不正・URL不正・危険文字がすべて ERR-VAL-006 で拒否されることを確認します
        invalid_payloads: List[Any] = [
            "not-a-dict",
            {"UNKNOWN-STAGE": {"agent_provider": "hermes"}},
            {"A-Plan": "not-a-dict"},
            {"A-Plan": {"agent_provider": "unknown-provider"}},
            {"A-Plan": {"agent_provider": "hermes", "model_name": "forbidden-model"}},
            {"A-Plan": {"agent_provider": "hermes", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "high"}},
            {"A-Plan": {"agent_provider": "antigravity", "model_name": ";rm -rf /"}},
            {"B3-Detail": {"agent_provider": "hermes", "execution_options": {"unknown_key": 1}}},
            {"B3-Detail": {"agent_provider": "hermes", "execution_options": {"context_window_tokens": 1023}}},
            {"B3-Detail": {"agent_provider": "hermes", "execution_options": {"context_window_tokens": 2097153}}},
            {"B3-Detail": {"agent_provider": "hermes", "execution_options": {"context_window_tokens": True}}},
            {"B4-Impl": {"agent_provider": "hermes", "execution_options": {"require_docker_isolation": "true"}}},
            {"B5-Test": {"agent_provider": "hermes", "execution_options": {"escalation_retry_threshold": 0}}},
            {"B5-Test": {"agent_provider": "hermes", "execution_options": {"escalation_retry_threshold": 11}}},
            {"B5-Test": {"agent_provider": "hermes", "execution_options": {"escalation_retry_threshold": False}}},
            {"B4-Impl": {"agent_provider": "llama-server", "execution_options": {"endpoint_url": "ftp://127.0.0.1:8080"}}},
            {"B4-Impl": {"agent_provider": "llama-server", "execution_options": {"endpoint_url": "http://127.0.0.1:8080;id"}}},
            {"B5-Test": {"agent_provider": "hermes", "execution_options": {"escalation_agent_provider": "antigravity", "escalation_model_name": "non-existent"}}},
        ]
        # 各不正ケースで ERR-VAL-006 を含む ValueError 送出を検証します
        for bad_item in invalid_payloads:
            with self.assertRaises(ValueError, msg=f"Should reject: {bad_item}") as ctx:
                validate_stage_agents_config(REPO_ROOT, bad_item)
            # エラーコード ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # 5. 一時リポジトリで resolve_stage_agent_config の上書き解決・フォールバック・優先順位を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ディレクトリパスを作成します
            tmp_root = Path(tmp_dir)
            # scripts ディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # カスタム工程設定を含む設定ファイルを生成します
            tmp_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # リポジトリ既定を claude-code / opus / medium に設定し、一部工程のみ上書きします
            tmp_cfg["repositories"][0]["active_agent_provider"] = "claude-code"
            # リポジトリ既定モデルを設定します
            tmp_cfg["repositories"][0]["model_name"] = "opus"
            # リポジトリ既定思考レベルを設定します
            tmp_cfg["repositories"][0]["thinking_level"] = "medium"
            # 工程上書きを設定します
            tmp_cfg["repositories"][0]["stage_agents"] = {
                "B4-Impl": {
                    "agent_provider": "llama-server",
                    "model_name": "ternary-bonsai-2.5-27b",
                    "thinking_level": "default",
                    "execution_options": {
                        "endpoint_url": "http://127.0.0.1:18080/v1",
                    },
                },
            }
            # 一時設定ファイルを書き出します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(tmp_cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # B4-Impl は個別上書きされた llama-server とカスタムURLへ解決されることを確認します
            b4_res = resolve_stage_agent_config(tmp_root, "B4-Impl")
            # 解決プロバイダを確認します
            self.assertEqual(b4_res["agent_provider"], "llama-server")
            # 解決モードが http であることを確認します
            self.assertEqual(b4_res["execution_mode"], "http")
            # 解決エンドポイントURLを確認します
            self.assertEqual(b4_res["endpoint_url"], "http://127.0.0.1:18080/v1")
            # 解決ソースラベルを確認します
            self.assertEqual(b4_res["source"], "stage_override")

            # 未上書きの B1-Req はリポジトリ既定（claude-code / opus / medium）へフォールバックすることを確認します
            b1_res = resolve_stage_agent_config(tmp_root, "B1-Req")
            # フォールバックプロバイダを確認します
            self.assertEqual(b1_res["agent_provider"], "claude-code")
            # フォールバックモデルを確認します
            self.assertEqual(b1_res["model_name"], "opus")
            # フォールバック思考レベルを確認します
            self.assertEqual(b1_res["thinking_level"], "medium")
            # フォールバックソースラベルを確認します
            self.assertEqual(b1_res["source"], "repository_default")

            # repositories が空の場合は新SSOTスキーマにより ERR-VAL-006 で拒否されることを確認します
            tmp_cfg["repositories"] = []
            # 設定ファイルを上書きします
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(tmp_cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # ERR-VAL-006 送出を検証します
            with self.assertRaises(ValueError) as empty_repo_ctx:
                resolve_stage_agent_config(tmp_root, "A-Plan")
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(empty_repo_ctx.exception))

            # 未知工程キーでは ERR-VAL-006 が送出されることを確認します
            with self.assertRaises(ValueError) as bad_stage_ctx:
                resolve_stage_agent_config(tmp_root, "INVALID-STAGE")
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(bad_stage_ctx.exception))

        # 6. invoke_http_chat_completion_worker の正常系・異常系をモックオープナーで検証します
        captured_reqs: List[Dict[str, Any]] = []

        # 成功応答を返すモックオープナー関数です
        def _ok_opener(req: Any, timeout: int) -> _FakeHttpResponse:
            # 送信内容とヘッダを記録します
            captured_reqs.append(
                {
                    "url": req.full_url,
                    "timeout": timeout,
                    "body": json.loads(req.data.decode("utf-8")),
                }
            )
            # OpenAI 互換チャット応答を返却します
            return _FakeHttpResponse({"choices": [{"message": {"content": "HTTP_WORKER_OK"}}]})

        # /v1 終端 URL で呼び出します
        http_ok = invoke_http_chat_completion_worker(
            endpoint_url="http://127.0.0.1:8080/v1",
            model_name="ternary-bonsai-2.5-27b",
            prompt="hello llama-server",
            http_opener=_ok_opener,
        )
        # 成功終了コードと標準出力を確認します
        self.assertEqual(http_ok["returncode"], 0)
        # 応答テキストを確認します
        self.assertEqual(http_ok["stdout"], "HTTP_WORKER_OK")
        # 正規化された /v1/chat/completions URL へ送信されたことを確認します
        self.assertEqual(captured_reqs[0]["url"], "http://127.0.0.1:8080/v1/chat/completions")
        # モデル名が送信JSONに含まれることを確認します
        self.assertEqual(captured_reqs[0]["body"]["model"], "ternary-bonsai-2.5-27b")

        # 通信例外時はプロセスを落とさず ERR-ENV-004 で returncode=1 となることを確認します
        def _fail_opener(_req: Any, _timeout: int) -> Any:
            # 接続拒否例外を送出します
            raise ConnectionRefusedError("connection refused")

        # 失敗モックで呼び出します
        http_fail = invoke_http_chat_completion_worker(
            endpoint_url="http://127.0.0.1:8080",
            model_name="ternary-bonsai-2.5-27b",
            prompt="hello",
            http_opener=_fail_opener,
        )
        # 失敗コードと ERR-ENV-004 を確認します
        self.assertEqual(http_fail["returncode"], 1)
        # エラーコード文字列を確認します
        self.assertIn("ERR-ENV-004", http_fail["stderr"])

        # 不正 URL は ERR-VAL-006 を送出することを確認します
        with self.assertRaises(ValueError) as bad_url_ctx:
            validate_safe_endpoint_url("http://127.0.0.1:8080 bad")
        # エラーコードを確認します
        self.assertIn("ERR-VAL-006", str(bad_url_ctx.exception))


# ---------------------------------------------------------------------------
# @test TEST-IT-028
# ---------------------------------------------------------------------------
# ステートレスワーカーの工程別解決・hermes/pi CLI解決・llama-server HTTP直接呼出の結合テストクラスです
class TestStatelessWorkerPerStageExecutionIntegration(unittest.TestCase):
    # TEST-IT-028: execute_stateless_worker_stage における stage_agents 解決、hermes/pi CLI解決、および llama-server HTTP実行連携を検証します
    def test_stateless_worker_per_stage_cli_and_http_execution(self) -> None:
        # 一時作業リポジトリを作成して設定します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # scripts ディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 設定テンプレートを読み込みます
            cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # 工程別に異なるプロバイダを割り当てます（A-Plan=pi, A-Review=llama-server, B-Review=hermes）
            cfg["repositories"][0]["active_agent_provider"] = "antigravity"
            # リポジトリ既定モデルを設定します
            cfg["repositories"][0]["model_name"] = "gemini-4-neon"
            # リポジトリ既定思考レベルを設定します
            cfg["repositories"][0]["thinking_level"] = "low"
            # 工程上書きを設定します
            cfg["repositories"][0]["stage_agents"] = {
                "A-Plan": {
                    "agent_provider": "pi",
                    "model_name": "qwen2.5-coder",
                    "thinking_level": "medium",
                },
                "A-Review": {
                    "agent_provider": "llama-server",
                    "model_name": "ternary-bonsai-2.5-27b",
                    "thinking_level": "default",
                    "execution_options": {"endpoint_url": "http://127.0.0.1:19090/v1"},
                },
                "B-Review": {
                    "agent_provider": "hermes",
                    "model_name": "ternary-bonsai-2.5-27b",
                    "thinking_level": "default",
                },
            }
            # 設定ファイルを保存します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

            # 1. resolve_agent_cli_executable で hermes・pi・llama-server の解決結果を確認します
            hermes_cli = resolve_agent_cli_executable(
                repo_root=tmp_root,
                agent_provider="hermes",
                which_fn=lambda name: "/mock/bin/hermes" if name == "hermes" else None,
            )
            # hermes 利用可能状態を確認します
            self.assertTrue(hermes_cli["available"])
            # 解決パスを確認します
            self.assertEqual(hermes_cli["executable_path"], "/mock/bin/hermes")

            # pi の解決を確認します
            pi_cli = resolve_agent_cli_executable(
                repo_root=tmp_root,
                agent_provider="pi",
                which_fn=lambda name: "/mock/bin/pi" if name == "pi" else None,
            )
            # pi 利用可能状態を確認します
            self.assertTrue(pi_cli["available"])

            # llama-server の HTTP エンドポイント解決を確認します
            llama_info = resolve_agent_cli_executable(
                repo_root=tmp_root,
                agent_provider="llama-server",
                which_fn=lambda _n: None,
            )
            # which が見つからなくても HTTP モードとして利用可能であることを確認します
            self.assertTrue(llama_info["available"])
            # エンドポイントURLが返却されることを確認します
            self.assertEqual(llama_info["executable_path"], "http://127.0.0.1:8080/v1")

            # 2. stage_a 実行時に A-Plan（pi / qwen2.5-coder / medium）へ解決されることを検証します
            res_stage_a = execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info={"issue_number": 66, "title": "Stage agent test"},
                repo_root=tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-055",
                allow_builtin_fallback=True,
            )
            # A-Plan に設定されたモデルと思考レベルが使われたことを確認します
            self.assertEqual(res_stage_a["model_name"], "qwen2.5-coder")
            # 思考レベルを確認します
            self.assertEqual(res_stage_a["thinking_level"], "medium")

            # 3. 汎用 stage_b 実行時はリポジトリ既定（antigravity / gemini-4-neon / low）へフォールバックすることを検証します
            res_stage_b = execute_stateless_worker_stage(
                stage_name="stage_b",
                issue_info={"issue_number": 66, "title": "Stage agent test"},
                repo_root=tmp_root,
                agent_role="ROLE-DEV",
                pbi_id="PBI-055",
                allow_builtin_fallback=True,
            )
            # 既定モデルが使われたことを確認します
            self.assertEqual(res_stage_b["model_name"], "gemini-4-neon")
            # 既定思考レベルを確認します
            self.assertEqual(res_stage_b["thinking_level"], "low")

            # 4. review_ai 実行時に A-Review（llama-server / httpモード）が HTTP POST 直接実行されることを検証します
            http_calls: List[str] = []

            # モック独立レビューJSONを返すオープナー関数です
            def _review_http_opener(req: Any, _timeout: int) -> _FakeHttpResponse:
                # 呼び出しURLを記録します
                http_calls.append(req.full_url)
                # 構造化 JSON 応答を返却します
                return _FakeHttpResponse({"choices": [{"message": {"content": '{"decision": "PASS"}'}}]})

            # review_ai を実モード（http_opener注入）で実行します
            res_review_http = execute_stateless_worker_stage(
                stage_name="review_ai",
                issue_info={"issue_number": 66, "title": "Stage agent test"},
                repo_root=tmp_root,
                agent_role="ROLE-ARCH",
                pbi_path=tmp_root / "docs" / "backlog" / "todo" / "PBI-055_test.md",
                pbi_id="PBI-055",
                http_opener=_review_http_opener,
            )
            # 正常終了と HTTP 実行モード・プロバイダ・カスタムURL呼び出しを検証します
            self.assertEqual(res_review_http["returncode"], 0)
            # プロバイダ名を確認します
            self.assertEqual(res_review_http["agent_provider"], "llama-server")
            # 実行モードを確認します
            self.assertEqual(res_review_http["execution_mode"], "http")
            # 応答内容を確認します
            self.assertIn('"PASS"', res_review_http["stdout"])
            # 工程上書きされたエンドポイントへ送信されたことを確認します
            self.assertEqual(http_calls, ["http://127.0.0.1:19090/v1/chat/completions"])

            # 5. stage_b_review 実行時に B-Review（hermes）解決と CLI 展開が行われることを確認します
            templates_hermes = resolve_worker_command_templates(tmp_root, "hermes")
            # hermes の stage_b_review に review_phase=stage_b_final が含まれることを確認します
            self.assertIn("stage_b_final", templates_hermes["stage_b_review"])


# ---------------------------------------------------------------------------
# @test TEST-UT-033 / @test TEST-IT-029
# ---------------------------------------------------------------------------
# GUI設定APIおよびフロントエンドSPA動的プロバイダ一覧・9工程編集・推奨プリセット適用の単体・結合テストクラスです
class TestGuiPerStageConfigApiAndFrontend(unittest.TestCase):
    # TEST-UT-033 / TEST-IT-029: GET/PUT /api/v1/config* の検証保存・後方互換・HTTP 400拒否と Node.js UI描画を検証します
    def test_gui_config_api_per_stage_persistence_and_frontend_ui(self) -> None:
        # fail-closed認証用テストトークンを注入します
        _tok_p = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-ps"}, clear=False)
        _tok_p.start()
        self.addCleanup(_tok_p.stop)
        # 一時作業ディレクトリを作成して GUI API をテストします
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを作成します
            root = Path(tmp_dir)
            # scripts ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # reports ディレクトリを作成します
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # 初期設定ファイルから stage_agents を意図的に削除して後方互換入力を作ります
            base_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # stage_agents キーを除去します
            base_cfg["repositories"][0].pop("stage_agents", None)
            # 設定ファイルを保存します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(base_cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"

            # 1. 後方互換状態（stage_agents なし）での load_gui_config と GET /api/v1/config を確認します
            loaded = load_gui_config(root)
            # stage_agents が空辞書へ正規化されていることを確認します
            self.assertEqual(loaded["repositories"][0]["stage_agents"], {})
            # GET /api/v1/config を実行します
            st_get, _ct, body_get, _hdr = handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/config",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ps"},
                body_bytes=b"",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 200 OK と新規カタログ・工程一覧・推奨プリセットの配信を確認します
            self.assertEqual(st_get, 200)
            # JSON パースします
            get_json = json.loads(body_get.decode("utf-8"))
            # カタログに hermes, pi, llama-server が含まれることを確認します
            for p_key in ("hermes", "pi", "llama-server"):
                # 存在を検証します
                self.assertIn(p_key, get_json["agent_providers_catalog"])
            # 標準9工程配列が配信されることを確認します
            self.assertEqual(tuple(get_json["standard_workflow_stages"]), STANDARD_WORKFLOW_STAGES)
            # 推奨プリセットが配信されることを確認します
            self.assertEqual(get_json["recommended_hybrid_preset"]["A-Plan"]["thinking_level"], "medium")

            # 2. PUT /api/v1/config/repositories で stage_agents を省略した既存形式リクエストも正常保存できることを確認します
            legacy_put = {
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "max_concurrent_issues": 1,
                        "active_agent_provider": "antigravity",
                        "model_name": "gemini-4-neon",
                        "thinking_level": "medium",
                        "env_policy": "local-vm",
                        "state_file_path": "docs/reports/daemon_state.json",
                    }
                ]
            }
            # PUT API を呼び出します
            st_leg, _ct_l, _body_l, _hdr_l = handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ps"},
                body_bytes=json.dumps(legacy_put).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 後方互換 PUT が 200 で成功することを確認します
            self.assertEqual(st_leg, 200)

            # 3. 推奨プリセット＋llama-server＋pi を含む stage_agents を PUT で保存し GET で再読込保持を確認します
            preset_payload = get_recommended_hybrid_stage_agents_preset()
            # B4-Impl を llama-server に変更して HTTP URL も保存します
            preset_payload["B4-Impl"] = {
                "agent_provider": "llama-server",
                "model_name": "ternary-bonsai-2.5-27b",
                "thinking_level": "default",
                "execution_options": {
                    "require_docker_isolation": True,
                    "endpoint_url": "http://127.0.0.1:8088/v1",
                },
            }
            # B5-Test を pi に変更します
            preset_payload["B5-Test"]["agent_provider"] = "pi"
            # 保存用ペイロードを構築します（PBI-094: local_stacked 固定・有効リポジトリ並行数1）
            put_body = {
                "daemon": {"branch_strategy": "local_stacked"},
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "max_concurrent_issues": 1,
                        "active_agent_provider": "antigravity",
                        "model_name": "gemini-4-neon",
                        "thinking_level": "medium",
                        "env_policy": "local-vm",
                        "state_file_path": "docs/reports/daemon_state.json",
                        "stage_agents": preset_payload,
                    }
                ],
            }
            # PUT API を実行します
            st_put, _ct_p, body_put, _hdr_p = handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ps"},
                body_bytes=json.dumps(put_body).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 保存成功を確認します
            self.assertEqual(st_put, 200)
            # 応答JSON内の保存値を確認します
            put_res = json.loads(body_put.decode("utf-8"))
            # B4-Impl の llama-server URL を検証します
            self.assertEqual(
                put_res["repositories"][0]["stage_agents"]["B4-Impl"]["execution_options"]["endpoint_url"],
                "http://127.0.0.1:8088/v1",
            )

            # GET /api/v1/config 再読込で永続化保持を確認します
            st_re, _ct_r, body_re, _hdr_r = handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/config",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ps"},
                body_bytes=b"",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 再読込ステータスを確認します
            self.assertEqual(st_re, 200)
            # 再読込JSONを解析します
            re_json = json.loads(body_re.decode("utf-8"))
            # B5-Test の pi 保存値が維持されていることを確認します
            self.assertEqual(re_json["repositories"][0]["stage_agents"]["B5-Test"]["agent_provider"], "pi")

            # 4. 不正な stage_agents 送信時に HTTP 400 ERR-VAL-006 で保存拒否されることを検証します
            bad_put = {
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "max_concurrent_issues": 1,
                        "active_agent_provider": "antigravity",
                        "model_name": "gemini-4-neon",
                        "thinking_level": "medium",
                        "env_policy": "local-vm",
                        "state_file_path": "docs/reports/daemon_state.json",
                        "stage_agents": {
                            "BAD-STAGE": {"agent_provider": "hermes"},
                        },
                    }
                ]
            }
            # 不正リクエストを送信します
            st_bad, _ct_b, body_bad, _hdr_b = handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-ps"},
                body_bytes=json.dumps(bad_put).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # HTTP 400 と ERR-VAL-006 を検証します
            self.assertEqual(st_bad, 400)
            # エラーコードを検証します
            self.assertEqual(json.loads(body_bad.decode("utf-8"))["error_code"], "ERR-VAL-006")
            # _update_repositories_config 直接呼出でも例外送出を確認します
            with self.assertRaises(ValueError):
                _update_repositories_config(root, bad_put)

        # 5. Node.js サブプロセスで gui/app.js の動的プロバイダ生成・9工程描画・プリセット関数を実実行検証します
        app_js_path = REPO_ROOT / "gui" / "app.js"
        # 軽量DOMモック上で gui/app.js の関数を実行する Node.js スクリプトを構築します
        node_script = (
            "const fs = require('fs');\n"
            "const vm = require('vm');\n"
            "const src = fs.readFileSync(process.argv[1], 'utf8');\n"
            "const sandbox = {\n"
            "  console,\n"
            "  window: { sessionStorage: { getItem: () => '', setItem: () => {} }, addEventListener: () => {} },\n"
            "  document: {\n"
            "    addEventListener: () => {},\n"
            "    getElementById: () => null,\n"
            "    querySelectorAll: () => [],\n"
            "    createElement: () => ({ value: '', textContent: '', appendChild: () => {} }),\n"
            "  },\n"
            "  fetch: async () => ({ ok: true, json: async () => ({}) }),\n"
            "  setInterval: () => 0,\n"
            "  clearInterval: () => {},\n"
            "};\n"
            "vm.runInNewContext(src + '\\nglobalThis.__testExports = { appState, buildProviderOptionsHtml, getFallbackRecommendedHybridPreset };', sandbox);\n"
            "const exp = sandbox.__testExports;\n"
            "const cfgJson = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));\n"
            "exp.appState.providerCatalog = cfgJson.daemon.agent_providers;\n"
            "const optsHtml = exp.buildProviderOptionsHtml('llama-server', false);\n"
            "if (!optsHtml.includes('value=\"hermes\"') || !optsHtml.includes('value=\"pi\"') || !optsHtml.includes('value=\"llama-server\"')) {\n"
            "  throw new Error('Missing dynamic provider options: ' + optsHtml);\n"
            "}\n"
            "const preset = exp.getFallbackRecommendedHybridPreset();\n"
            "if (preset['A-Plan'].thinking_level !== 'medium' || preset['B2-Arch'].thinking_level !== 'high') {\n"
            "  throw new Error('Preset mismatch');\n"
            "}\n"
            "console.log('FRONTEND_STAGE_OK');\n"
        )
        # Node.js サブプロセスを実行します
        proc = subprocess.run(
            ["node", "-e", node_script, str(app_js_path), str(REPO_ROOT / "scripts" / "autonomous_config.json")],
            capture_output=True,
            text=True,
            check=False,
        )
        # Node.js 検証が正常終了することを確認します
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        # 期待マーカー出力を確認します
        self.assertIn("FRONTEND_STAGE_OK", proc.stdout)


# ---------------------------------------------------------------------------
# @test TEST-ST-040 / @test TEST-ST-041
# ---------------------------------------------------------------------------
# 変更全ファイルのQ-09衛生・DoD不変性・実構成整合の総合テストクラスです
class TestPerStageAgentSystemAndQ09Compliance(unittest.TestCase):
    # TEST-ST-040 / TEST-ST-041: 実リポジトリ設定の9工程解決・DoDコマンド不変・変更全ファイルのQ-09衛生を検証します
    def test_real_repo_stage_resolution_dod_immutability_and_q09_hygiene(self) -> None:
        # 1. 実リポジトリの設定で全9工程が例外なく解決できることを確認します
        for stage_key in STANDARD_WORKFLOW_STAGES:
            # 工程設定を解決します
            resolved = resolve_stage_agent_config(REPO_ROOT, stage_key)
            # プロバイダが設定されていることを確認します
            self.assertTrue(resolved["agent_provider"])

        # 2. 実リポジトリ設定の dod_commands が不変であることを検証します
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # DoD コマンド配列を検証します
        self.assertEqual(
            real_cfg["daemon"]["dod_commands"],
            [
                "npm run build",
                "python3 -m unittest discover -s tests -p \"test_*.py\"",
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )

        # 3. 変更・新規作成した全ファイルの Q-09（ホスト固有絶対パス・ハングル文字混入ゼロ）を検証します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現です
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # PBI-055 の配置先パスを SSOT ヘルパーで動的に解決します
        from validation_rules_ssot import resolve_pbi_path
        pbi_rel_path = resolve_pbi_path(REPO_ROOT, "PBI-055").relative_to(REPO_ROOT).as_posix()
        # 対象ファイル一覧を走査します
        target_files = (
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_gui_server.py",
            "gui/index.html",
            "gui/app.js",
            "gui/styles.css",
            "tests/test_per_stage_agent_selection.py",
            "tests/test_autonomous_dev_system.py",
            pbi_rel_path,
        )
        # 各ファイルを検査します
        for rel_path in target_files:
            # UTF-8 で本文を読み込みます
            text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス混入がないことを検証します
            self.assertIsNone(host_path_re.search(text), msg=f"Host path detected in {rel_path}")
            # ハングル文字混入がないことを検証します
            self.assertIsNone(hangul_re.search(text), msg=f"Hangul detected in {rel_path}")


if __name__ == "__main__":
    unittest.main()
