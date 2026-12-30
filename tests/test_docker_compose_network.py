#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Docker Compose既定アドレスプール枯渇防止およびprune-networks回帰テスト (TEST-UT-024 / TEST-IT-020 / TEST-ST-032)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_docker_compose_network -v
"""

# JSONパース用モジュールをインポートします
import json
# OS環境変数・ファイル権限操作モジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# 一時ディレクトリ・ファイル操作モジュールをインポートします
import shutil
# サブプロセス実行モジュールをインポートします
import subprocess
# 一時ディレクトリ生成モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# パス操作用モジュールをインポートします
from pathlib import Path

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# ホスト固有絶対パスを検出する正規表現を構築します（直書き回避のため文字列結合します）
HOST_PATH_PATTERN = re.compile(
    "(?:/Us" + "ers/|/ho" + "me/[A-Za-z]|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[A-Za-z0-9_.-]{2,}\\" + ")"
)
# ハングル文字混入を検出する正規表現を定義します
HANGUL_PATTERN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")


# docker-compose.ymlのservices配下からサービス単位の行ブロックを抽出する補助関数です
def _extract_service_blocks(compose_text: str) -> dict:
    # サービス名ごとの行リストを格納する辞書を初期化します
    blocks = {}
    # servicesセクション内を走査中か示すフラグを初期化します
    in_services = False
    # 現在追跡中のサービス名を初期化します
    current_service = None
    # Composeテキストを1行ずつ走査します
    for line in compose_text.splitlines():
        # トップレベルのservices見出しを検出します
        if line == "services:":
            # servicesセクションの開始を記録します
            in_services = True
            # 次の行へ進みます
            continue
        # 別のトップレベルキーへ到達した場合はservicesセクションを終了します
        if in_services and line and not line.startswith(" ") and not line.startswith("#"):
            # servicesセクションの終了を記録します
            in_services = False
            # 追跡中サービス名をリセットします
            current_service = None
            # 次の行へ進みます
            continue
        # servicesセクション内である場合のみサービス定義を解析します
        if in_services:
            # 2スペースインデントのサービス名定義行を照合します
            m_svc = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
            # サービス名行に一致した場合
            if m_svc:
                # 現在のサービス名を更新します
                current_service = m_svc.group(1)
                # 当該サービスの行リストを初期化します
                blocks[current_service] = []
                # 次の行へ進みます
                continue
            # サービスブロック内の行であれば収集します
            if current_service is not None:
                # 当該サービスの行リストへ追加します
                blocks[current_service].append(line)
    # 抽出したサービスブロック辞書を返却します
    return blocks


# Docker Compose非消費ネットワーク構成とprune-networks整理補助の検証テストクラスです
class DockerComposeNetworkPoolTest(unittest.TestCase):
    # @test TEST-UT-024 全3サービスのnetwork_mode: bridge定義、トップレベルnetworks非定義、およびdevスクリプト構造・LF検証
    def test_compose_bridge_mode_and_dev_scripts_structure(self):
        # docker-compose.ymlのパスを取得します
        compose_path = REPO_ROOT / "docker-compose.yml"
        # dev.ps1のパスを取得します
        dev_ps1_path = REPO_ROOT / "dev.ps1"
        # dev.shのパスを取得します
        dev_sh_path = REPO_ROOT / "dev.sh"

        # 3ファイルすべてが存在することを検証します
        self.assertTrue(compose_path.is_file(), "docker-compose.yml must exist")
        # dev.ps1の存在を検証します
        self.assertTrue(dev_ps1_path.is_file(), "dev.ps1 must exist")
        # dev.shの存在を検証します
        self.assertTrue(dev_sh_path.is_file(), "dev.sh must exist")

        # docker-compose.yml本文を読み込みます
        compose_text = compose_path.read_text(encoding="utf-8")
        # トップレベルnetworks:が定義されていないことを検証します
        self.assertIsNone(
            re.search(r"^networks:\s*(?:#.*)?$", compose_text, re.MULTILINE),
            "Top-level networks: must not be defined",
        )

        # サービスごとの行ブロックを抽出します
        svc_blocks = _extract_service_blocks(compose_text)
        # 対象全3サービスが存在しnetwork_mode: bridgeを持つことを検証します
        for svc_name in ("app", "github-mcp", "autonomous-gui"):
            # サービス定義が存在することを確認します
            self.assertIn(svc_name, svc_blocks, f"Missing service: {svc_name}")
            # サービスブロック全文を結合します
            svc_body = "\n".join(svc_blocks[svc_name])
            # network_mode: bridgeが設定されていることを検証します
            self.assertRegex(svc_body, r"(?m)^\s{4}network_mode:\s*bridge\s*$")

        # autonomous-guiのループバックポート公開定義が維持されていることを検証します
        gui_body = "\n".join(svc_blocks["autonomous-gui"])
        # 127.0.0.1:8787:8787が含まれることを確認します
        self.assertIn("127.0.0.1:8787:8787", gui_body)
        # appのvolumes・environment設定が維持され、env_file一括注入が廃止されていることを検証します（PBI-094）
        app_body = "\n".join(svc_blocks["app"])
        # volumes設定の維持を確認します
        self.assertIn("volumes:", app_body)
        # environment設定の維持を確認します
        self.assertIn("environment:", app_body)
        # env_fileによる一括機密注入が削除されていることを確認します
        self.assertNotIn("env_file:", app_body)

        # dev.ps1およびdev.shの本文を読み込みます
        ps1_text = dev_ps1_path.read_text(encoding="utf-8")
        # dev.shをUTF-8で読み込みます
        sh_text = dev_sh_path.read_text(encoding="utf-8")
        # 両スクリプトに必要なキーワードが含まれることを検証します
        for script_name, script_text in (("dev.ps1", ps1_text), ("dev.sh", sh_text)):
            # prune-networksサブコマンドが含まれることを確認します
            self.assertIn("prune-networks", script_text, f"{script_name} missing prune-networks")
            # Compose既定ネットワークラベルフィルタが含まれることを確認します
            self.assertIn("label=com.docker.compose.network=default", script_text, f"{script_name} missing label filter")
            # 接続コンテナ数検査書式が含まれることを確認します
            self.assertIn("{{len .Containers}}", script_text, f"{script_name} missing container count inspect")
            # 未対応オプション時のエラーメッセージが含まれることを確認します
            self.assertIn("Unsupported option for prune-networks:", script_text, f"{script_name} missing unsupported option check")
            # ヘルプ出力内にprune-networksが記載されていることを確認します
            self.assertRegex(script_text, r"prune-networks\s+-\s+Prune unused Compose default networks")

        # dev.ps1に-DryRunおよび--dry-run受理パターンが含まれることを検証します
        self.assertIn("dry-?run", ps1_text)
        # dev.shに--dry-run判定が含まれることを検証します
        self.assertIn("--dry-run", sh_text)

        # dev.shがLF改行のみであることをバイト列で検証します
        sh_bytes = dev_sh_path.read_bytes()
        # CR文字（\r）が0件であることを確認します
        self.assertNotIn(b"\r", sh_bytes, "dev.sh must use LF line endings only")

        # bash -n によるdev.sh構文検証が利用可能であれば実行します
        if shutil.which("bash"):
            # bash構文チェックを実行します
            syntax_res = subprocess.run(["bash", "-n", str(dev_sh_path)], capture_output=True, text=True, check=False)
            # 構文エラーが0件であることを検証します
            self.assertEqual(syntax_res.returncode, 0, f"bash -n failed: {syntax_res.stderr}")

    # @test TEST-IT-020 dev.sh prune-networksのdry-run・通常実行・エラー伝搬・未対応オプション・ヘルプ検証
    def test_dev_sh_prune_networks_with_mock_docker(self):
        # bashが利用できない環境ではスキップします
        if not shutil.which("bash"):
            # bash未導入環境のためスキップします
            self.skipTest("bash is not available")

        # dev.shの絶対パスを取得します
        dev_sh_path = REPO_ROOT / "dev.sh"
        # 一時ディレクトリを作成してモックdocker CLIを配置します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを作成します
            tmp_root = Path(tmp_dir)
            # モックバイナリ配置ディレクトリを作成します
            bin_dir = tmp_root / "bin"
            # ディレクトリを作成します
            bin_dir.mkdir(parents=True)
            # モックdockerログファイルのパスを定義します
            log_path = tmp_root / "docker_calls.log"
            # モックdocker実行スクリプトのパスを定義します
            mock_docker = bin_dir / "docker"
            # モックdockerシェルスクリプト本体を記述します
            mock_script = (
                "#!/usr/bin/env bash\n"
                "echo \"$*\" >> \"$MOCK_DOCKER_LOG\"\n"
                "if [ \"$1\" = \"network\" ] && [ \"$2\" = \"ls\" ]; then\n"
                "  printf 'id_unused\\nid_active\\nid_bridge\\n'\n"
                "  exit 0\n"
                "fi\n"
                "if [ \"$1\" = \"network\" ] && [ \"$2\" = \"inspect\" ]; then\n"
                "  NET_ID=\"${@: -1}\"\n"
                "  case \"$NET_ID\" in\n"
                "    id_unused) echo 'issue99_fix_default|0' ;;\n"
                "    id_active) echo 'active_wt_default|2' ;;\n"
                "    id_bridge) echo 'bridge|0' ;;\n"
                "  esac\n"
                "  exit 0\n"
                "fi\n"
                "if [ \"$1\" = \"network\" ] && [ \"$2\" = \"prune\" ]; then\n"
                "  if [ \"${MOCK_PRUNE_RC:-0}\" != \"0\" ]; then\n"
                "    exit \"${MOCK_PRUNE_RC}\"\n"
                "  fi\n"
                "  exit 0\n"
                "fi\n"
                "exit 0\n"
            )
            # モックdockerスクリプトを書き込みます
            mock_docker.write_text(mock_script, encoding="utf-8")
            # 実行権限を付与します
            os.chmod(mock_docker, 0o755)

            # モックPATHを先頭に付与したサブプロセス環境を構築します
            base_env = os.environ.copy()
            # PATH先頭へモックディレクトリを追加します
            base_env["PATH"] = f"{bin_dir}:{base_env.get('PATH', '')}"
            # ログ出力先環境変数を設定します
            base_env["MOCK_DOCKER_LOG"] = str(log_path)

            # 1. --dry-run の動作検証（未使用ネットワークのみ1件表示、prune未実行）
            dry_res = subprocess.run(
                ["bash", str(dev_sh_path), "prune-networks", "--dry-run"],
                cwd=tmp_root,
                env=base_env,
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード0で終了することを検証します
            self.assertEqual(dry_res.returncode, 0, dry_res.stderr)
            # 未使用件数1件が表示されることを検証します
            self.assertIn("1 found", dry_res.stdout)
            # 未使用ネットワーク名が表示されることを検証します
            self.assertIn("issue99_fix_default", dry_res.stdout)
            # 接続中ネットワークが除外されることを検証します
            self.assertNotIn("active_wt_default", dry_res.stdout)
            # 組み込みbridgeが除外されることを検証します
            self.assertNotIn("- bridge", dry_res.stdout)
            # dry-run時にnetwork pruneが呼ばれていないことを検証します
            dry_log = log_path.read_text(encoding="utf-8")
            # pruneコマンドが記録されていないことを確認します
            self.assertNotIn("network prune", dry_log)

            # ログをリセットして通常実行を検証します
            log_path.unlink()
            # 2. 通常実行の動作検証（ラベル限定でpruneが呼び出される）
            prune_res = subprocess.run(
                ["bash", str(dev_sh_path), "prune-networks"],
                cwd=tmp_root,
                env=base_env,
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード0で終了することを検証します
            self.assertEqual(prune_res.returncode, 0, prune_res.stderr)
            # 対象ネットワーク名が標準出力に含まれることを検証します
            self.assertIn("issue99_fix_default", prune_res.stdout)
            # network pruneが対象ラベル付きで呼び出されたことを検証します
            prune_log = log_path.read_text(encoding="utf-8")
            # 正確なprune引数が記録されていることを確認します
            self.assertIn("network prune -f --filter label=com.docker.compose.network=default", prune_log)

            # 3. network prune 失敗時の終了コード伝搬を検証します
            fail_env = base_env.copy()
            # モックpruneコマンドに終了コード42を返させます
            fail_env["MOCK_PRUNE_RC"] = "42"
            # 通常実行してエラー伝搬を確認します
            fail_res = subprocess.run(
                ["bash", str(dev_sh_path), "prune-networks"],
                cwd=tmp_root,
                env=fail_env,
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード42がそのまま伝搬することを検証します
            self.assertEqual(fail_res.returncode, 42)

            # 4. 未対応オプション指定時の拒否動作を検証します
            log_path.unlink()
            # 未対応オプション --unknown を指定して実行します
            bad_res = subprocess.run(
                ["bash", str(dev_sh_path), "prune-networks", "--unknown"],
                cwd=tmp_root,
                env=base_env,
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード1で失敗することを検証します
            self.assertEqual(bad_res.returncode, 1)
            # サポートオプション案内が標準エラー出力に含まれることを検証します
            self.assertIn("Supported options: --dry-run", bad_res.stderr)
            # 未対応オプション時にdockerコマンドが呼ばれていないことを検証します
            self.assertFalse(log_path.exists())

            # 5. help出力にprune-networksが含まれることを検証します
            help_res = subprocess.run(
                ["bash", str(dev_sh_path), "help"],
                cwd=tmp_root,
                env=base_env,
                capture_output=True,
                text=True,
                check=False,
            )
            # helpコマンドが終了コード0であることを検証します
            self.assertEqual(help_res.returncode, 0)
            # prune-networksがヘルプ出力に含まれることを検証します
            self.assertIn("prune-networks", help_res.stdout)

    # @test TEST-ST-032 MCP設定・autonomous_config.json不変性および変更全ファイルのQ-09衛生検証
    def test_mcp_dod_compatibility_and_q09_hygiene(self):
        # 検査対象のMCP設定ファイル群を定義します
        mcp_files = [
            REPO_ROOT / ".mcp.json",
            REPO_ROOT / ".agents" / "plugins" / "marp-slide-mcp-tools" / "mcp_config.json",
            REPO_ROOT / ".agents" / "mcp_config.json",
        ]
        # 各MCP設定ファイルがdocker compose run --rm -Tを維持していることを検証します
        for mcp_path in mcp_files:
            # JSONを読み込みます
            data = json.loads(mcp_path.read_text(encoding="utf-8"))
            # mcpServers辞書を取得します
            servers = data.get("mcpServers", {})
            # marp-slide-mcpの引数先頭を検証します
            self.assertEqual(servers["marp-slide-mcp"]["args"][:5], ["compose", "run", "--rm", "-T", "app"])
            # github-mcp-serverの引数を検証します
            self.assertEqual(servers["github-mcp-server"]["args"], ["compose", "run", "--rm", "-T", "github-mcp"])

        # autonomous_config.jsonのdod_commandsが不変であることを検証します
        cfg_data = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # DoD 3コマンドの配列一致を確認します
        self.assertEqual(
            cfg_data.get("daemon", {}).get("dod_commands"),
            [
                "npm run build",
                'python3 -m unittest discover -s tests -p "test_*.py"',
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )

        # 変更・新規作成対象ファイルのQ-09（ホスト絶対パス・ハングル文字0件）を検証します
        target_files = [
            REPO_ROOT / "docker-compose.yml",
            REPO_ROOT / "dev.ps1",
            REPO_ROOT / "dev.sh",
            REPO_ROOT / "tests" / "test_docker_compose_network.py",
        ]
        # 各ファイルを走査して禁止パターンが含まれないことを確認します
        for target_path in target_files:
            # ファイル本文をUTF-8で読み込みます
            content = target_path.read_text(encoding="utf-8")
            # ホスト固有絶対パスが含まれないことを検証します
            self.assertIsNone(HOST_PATH_PATTERN.search(content), f"Host path leaked in {target_path.name}")
            # ハングル文字が含まれないことを検証します
            self.assertIsNone(HANGUL_PATTERN.search(content), f"Hangul leaked in {target_path.name}")


# 単体テストモジュール直接実行時のエントリーポイントです
if __name__ == "__main__":
    # テストランナーを起動します
    unittest.main()
