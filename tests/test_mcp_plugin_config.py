#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AntigravityプラグインおよびClaude互換Docker MCP設定の検証テスト (TEST-IT-007 / TEST-ST-016)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_mcp_plugin_config -v
"""

# 動的モジュール読み込み用ライブラリをインポートします
import importlib.util
# JSONパース用モジュールをインポートします
import json
# 一時ディレクトリ作成用モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# パス操作用モジュールをインポートします
from pathlib import Path

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# RTM検証スクリプトのパスを定義します
RTM_SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"
# RTM検証モジュールのロード仕様を作成します
RTM_SPEC = importlib.util.spec_from_file_location("verify_rtm", RTM_SCRIPT_PATH)
# RTM検証モジュールオブジェクトを生成します
RTM_MODULE = importlib.util.module_from_spec(RTM_SPEC)
# RTM検証モジュールを実行して読み込みます
RTM_SPEC.loader.exec_module(RTM_MODULE)


# AntigravityプラグインおよびClaude MCP設定の整合性テストクラスを定義します
class McpPluginConfigTest(unittest.TestCase):
    # @test TEST-IT-007 AntigravityプラグインとClaude用.mcp.jsonがDocker経由設定でenv罠を持たないこと
    def test_plugin_and_claude_mcp_configs_use_docker_without_env_trap(self):
        # プラグインマニフェストのパスを定義します
        manifest_path = REPO_ROOT / ".agents" / "plugins" / "marp-slide-mcp-tools" / "plugin.json"
        # プラグインMCP設定のパスを定義します
        plugin_mcp_path = REPO_ROOT / ".agents" / "plugins" / "marp-slide-mcp-tools" / "mcp_config.json"
        # レガシー互換MCP設定のパスを定義します
        legacy_mcp_path = REPO_ROOT / ".agents" / "mcp_config.json"
        # Claude Code用MCP設定のパスを定義します
        claude_mcp_path = REPO_ROOT / ".mcp.json"

        # プラグインマニフェストが存在することを検証します
        self.assertTrue(manifest_path.is_file(), "plugin.json must exist")
        # マニフェストJSONを読み込みます
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        # マニフェストのnameがディレクトリ名と一致することを検証します
        self.assertEqual(manifest.get("name"), "marp-slide-mcp-tools")

        # すべてのMCP設定ファイルを順に検証します
        for cfg_path in [plugin_mcp_path, legacy_mcp_path, claude_mcp_path]:
            # 設定ファイルが存在することを検証します
            self.assertTrue(cfg_path.is_file(), f"Missing MCP config: {cfg_path}")
            # 設定JSONを読み込みます
            cfg_data = json.loads(cfg_path.read_text(encoding="utf-8"))
            # mcpServers辞書を取得します
            servers = cfg_data.get("mcpServers", {})
            # marp-slide-mcpとgithub-mcp-serverの双方が定義されていることを検証します
            self.assertIn("marp-slide-mcp", servers)
            # github-mcp-serverの定義存在を検証します
            self.assertIn("github-mcp-server", servers)

            # marp-slide-mcpがdocker compose経由であることを検証します
            marp_srv = servers["marp-slide-mcp"]
            # commandがdockerであることを検証します
            self.assertEqual(marp_srv.get("command"), "docker")
            # args先頭がcompose run --rm -T appであることを検証します
            self.assertEqual(marp_srv.get("args")[:5], ["compose", "run", "--rm", "-T", "app"])

            # github-mcp-serverがdocker compose経由であることを検証します
            gh_srv = servers["github-mcp-server"]
            # commandがdockerであることを検証します
            self.assertEqual(gh_srv.get("command"), "docker")
            # argsがcompose run --rm -T github-mcpであることを検証します
            self.assertEqual(gh_srv.get("args"), ["compose", "run", "--rm", "-T", "github-mcp"])
            # envに${env:...}リテラル罠が含まれないことを検証します
            gh_env = gh_srv.get("env", {})
            # 環境変数辞書内の各値を検査します
            for val in gh_env.values():
                # 展開されない${env:プレースホルダーが存在しないことを検証します
                self.assertNotIn("${env:", str(val))

    # @test TEST-ST-016 verify_antigravity_configsがプラグインと${env:...}罠を正しく検証すること
    def test_verify_antigravity_configs_detects_env_trap_and_passes_repo(self):
        # 実リポジトリに対してAntigravity設定検査を実行します
        errors, checked = RTM_MODULE.verify_antigravity_configs(REPO_ROOT)
        # 実リポジトリでエラーが0件であることを検証します
        self.assertEqual(errors, [], f"Unexpected errors: {errors}")
        # プラグインおよび.mcp.jsonを含め13件以上検査されることを検証します
        self.assertGreaterEqual(checked, 13)

        # 一時ディレクトリで意図的な${env:...}罠を検出しうるか検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 一時リポジトリルートを設定します
            tmp_root = Path(tmp)
            # ルールファイル配置ディレクトリを作成します
            (tmp_root / ".agents" / "rules").mkdir(parents=True)
            # 最小のゲートロールファイルを配置します
            (tmp_root / ".agents" / "rules" / "ipa-process-gate.md").write_text("# gate\n", encoding="utf-8")
            # 必須6スキルのダミー配置を作成します
            for sk in ["ipa-pbi-orchestrator", "ipa-requirements-analyst", "ipa-system-architect", "ipa-detail-designer", "ipa-qa-engineer", "ipa-traceability-validator"]:
                # スキルディレクトリを作成します
                sk_dir = tmp_root / ".agents" / "skills" / sk
                # 親ディレクトリを含め作成します
                sk_dir.mkdir(parents=True)
                # 最小のSKILL.mdを配置します
                (sk_dir / "SKILL.md").write_text(f"---\nname: {sk}\ndescription: test\n---\n", encoding="utf-8")
            # レガシーmcp_config.jsonを配置します
            (tmp_root / ".agents" / "mcp_config.json").write_text('{"mcpServers":{}}', encoding="utf-8")
            # 不正な${env:...}を含むプラグインディレクトリを作成します
            bad_plug = tmp_root / ".agents" / "plugins" / "bad-plugin"
            # ディレクトリを作成します
            bad_plug.mkdir(parents=True)
            # plugin.jsonを配置します
            (bad_plug / "plugin.json").write_text('{"name":"bad-plugin"}', encoding="utf-8")
            # 罠を含むmcp_config.jsonを配置します
            (bad_plug / "mcp_config.json").write_text('{"mcpServers":{"github-mcp-server":{"command":"docker","args":["compose","run","--rm","-T","github-mcp"],"env":{"GITHUB_PAT":"${env:GITHUB_PAT}"}}}}', encoding="utf-8")

            # 一時ディレクトリに対して検査を実行します
            bad_errors, _ = RTM_MODULE.verify_antigravity_configs(tmp_root)
            # AGY-PLUGIN-ENVエラーが検出されることを検証します
            self.assertTrue(any("[AGY-PLUGIN-ENV]" in e for e in bad_errors), bad_errors)


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # テストランナーを実行します
    unittest.main()
