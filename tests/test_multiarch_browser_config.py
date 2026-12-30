# @test TEST-UT-079, TEST-IT-060, TEST-ST-073
# JSON解析モジュールをインポートします
import json
# OS環境変数操作モジュールをインポートします
import os
# パス操作モジュールをインポートします
from pathlib import Path
# 正規表現モジュールをインポートします
import re
# サブプロセス実行モジュールをインポートします
import subprocess
# 一時ディレクトリ操作モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest

# PBI配置パス動的解決SSOTヘルパーをインポートします
from scripts.validation_rules_ssot import resolve_pbi_path

# リポジトリルートパスを相対基準で解決します
REPO_ROOT = Path(__file__).resolve().parent.parent
# 単一SSOTブラウザ解決モジュールのパスです
RESOLVER_PATH = REPO_ROOT / "scripts" / "resolve_browser.js"
# 統一管理する5環境変数の期待値マップです
EXPECTED_BROWSER_ENV = {
    # Marp CLI向けブラウザパスです
    "CHROME_PATH": "/usr/bin/chromium",
    # コンテナ内サンドボックス無効化フラグです
    "CHROME_NO_SANDBOX": "1",
    # Puppeteerによる外部ブラウザダウンロード抑止フラグです
    "PUPPETEER_SKIP_DOWNLOAD": "true",
    # Puppeteer向けブラウザ実行パスです
    "PUPPETEER_EXECUTABLE_PATH": "/usr/bin/chromium",
    # ヘッドレス起動時の共通引数です
    "PUPPETEER_ARGS": "--no-sandbox --disable-setuid-sandbox",
}


# DockerfileからENV定義を辞書として抽出する補助関数です
def _parse_dockerfile_env(text: str) -> dict[str, str]:
    # 抽出した環境変数マップを初期化します
    result: dict[str, str] = {}
    # バックスラッシュ継続行を連結した論理行リストを構築します
    logical_lines: list[str] = []
    # 継続行バッファを初期化します
    buf = ""
    # テキストを行ごとに走査します
    for raw in text.splitlines():
        # 行末空白を除去します
        stripped = raw.rstrip()
        # コメント行および空行は継続中でなければスキップします
        if not buf and (not stripped or stripped.lstrip().startswith("#")):
            # 次の行へ進みます
            continue
        # 行末がバックスラッシュの場合は継続行として連結します
        if stripped.endswith("\\"):
            # バックスラッシュを除いてバッファへ追加します
            buf += stripped[:-1] + " "
        else:
            # 論理行を確定してリストへ追加します
            logical_lines.append((buf + stripped).strip())
            # バッファを初期化します
            buf = ""
    # ENV命令からキーと値のペアを抽出します
    for line in logical_lines:
        # ENVで始まる論理行のみを対象とします
        if not line.startswith("ENV "):
            # 対象外のためスキップします
            continue
        # ENV接頭辞を除いた本体文字列を取得します
        body = line[4:]
        # KEY=VALUEまたはKEY="VALUE"形式を順に抽出します
        for match in re.finditer(r'([A-Z0-9_]+)=("([^"]*)"|([^\s]+))', body):
            # 環境変数キーを取得します
            key = match.group(1)
            # クォートありまたはなしの値を取得します
            val = match.group(3) if match.group(3) is not None else match.group(4)
            # 結果辞書へ格納します
            result[key] = val
    # 抽出した辞書を返却します
    return result


# docker-compose.ymlのappサービスenvironment節を辞書として抽出する補助関数です
def _parse_compose_app_env(text: str) -> dict[str, str]:
    # 抽出した環境変数マップを初期化します
    result: dict[str, str] = {}
    # appサービス内フラグを初期化します
    in_app = False
    # appのenvironment節内フラグを初期化します
    in_env = False
    # テキストを行ごとに走査します
    for raw in text.splitlines():
        # appサービスの開始行を検知します
        if re.match(r"^  app:\s*$", raw):
            # appサービス内フラグを有効化します
            in_app = True
            # environment節フラグをリセットします
            in_env = False
            # 次行へ進みます
            continue
        # 別サービスの開始行を検知したらapp節を終了します
        if in_app and re.match(r"^  [a-zA-Z0-9_-]+:\s*$", raw):
            # appサービス内フラグを無効化します
            in_app = False
            # environment節フラグを無効化します
            in_env = False
            # 次行へ進みます
            continue
        # appサービス内のenvironment開始行を検知します
        if in_app and re.match(r"^    environment:\s*$", raw):
            # environment節フラグを有効化します
            in_env = True
            # 次行へ進みます
            continue
        # environment節の終了（同階層キー出現）を検知します
        if in_env and re.match(r"^    [a-zA-Z0-9_-]+:", raw):
            # environment節フラグを無効化します
            in_env = False
            # 次行へ進みます
            continue
        # リスト形式の環境変数定義（- KEY=VALUE）を抽出します
        if in_env:
            # キーと値に分割する正規表現を適用します
            m = re.match(r"^\s*-\s+([A-Z0-9_]+)=(.*)$", raw)
            # 一致した場合は辞書へ保存します
            if m:
                # 値の前後空白を除去して格納します
                result[m.group(1)] = m.group(2).strip()
    # 抽出した辞書を返却します
    return result


# NodeサブプロセスでresolveChromiumPath()を実行する補助関数です
def _run_resolver(env_overrides: dict[str, str], options_json: str = "{}") -> subprocess.CompletedProcess[str]:
    # 最小限の環境変数をベースに構築します
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin")}
    # テスト用の環境変数上書きを適用します
    for key, val in env_overrides.items():
        # キーごとに上書き設定します
        env[key] = val
    # モジュールimport URLを安全に組み立てます
    resolver_uri = RESOLVER_PATH.as_uri()
    # Nodeで単一SSOT関数を実行するスクリプトです
    script = (
        f"import {{ resolveChromiumPath }} from {json.dumps(resolver_uri)};"
        f"const out = resolveChromiumPath({options_json});"
        "console.log(out);"
    )
    # Nodeサブプロセスを同期実行して結果を返却します
    return subprocess.run(
        ["node", "--input-type=module", "-e", script],
        cwd=str(REPO_ROOT),
        env=env,
        text=True,
        capture_output=True,
        timeout=15,
    )


# マルチアーキテクチャ対応・単一ブラウザSSOT設定の検証テストクラスです
class TestMultiarchBrowserConfig(unittest.TestCase):
    # @test TEST-IT-060
    # Dockerfile・docker-compose.yml・devcontainer.jsonの5環境変数一致と旧変数削除を検証します
    def test_three_config_files_sync_five_env_vars_and_no_legacy(self) -> None:
        # Dockerfile全文を読み込みます
        dockerfile_text = (REPO_ROOT / ".devcontainer" / "Dockerfile").read_text(encoding="utf-8")
        # docker-compose.yml全文を読み込みます
        compose_text = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        # devcontainer.jsonをパースしてcontainerEnvを取得します
        devcontainer_env = json.loads(
            (REPO_ROOT / ".devcontainer" / "devcontainer.json").read_text(encoding="utf-8")
        )["containerEnv"]
        # DockerfileのENV定義を抽出します
        dockerfile_env = _parse_dockerfile_env(dockerfile_text)
        # docker-compose.ymlのapp環境変数を抽出します
        compose_env = _parse_compose_app_env(compose_text)
        # 5環境変数すべてが3ファイルで完全一致することを検証します
        for key, expected in EXPECTED_BROWSER_ENV.items():
            # Dockerfile内の定義値を検証します
            self.assertEqual(dockerfile_env.get(key), expected, f"Dockerfile {key} 不一致")
            # docker-compose.yml内の定義値を検証します
            self.assertEqual(compose_env.get(key), expected, f"docker-compose.yml {key} 不一致")
            # devcontainer.json内の定義値を検証します
            self.assertEqual(devcontainer_env.get(key), expected, f"devcontainer.json {key} 不一致")
        # 非推奨PUPPETEER_SKIP_CHROMIUM_DOWNLOADが3ファイルに残存しないことを検証します
        for rel, content in (
            (".devcontainer/Dockerfile", dockerfile_text),
            ("docker-compose.yml", compose_text),
            (".devcontainer/devcontainer.json", json.dumps(devcontainer_env)),
        ):
            # 旧環境変数名の出現件数が0件であることを確認します
            self.assertNotIn("PUPPETEER_SKIP_CHROMIUM_DOWNLOAD", content, f"{rel} に旧変数残存")
        # Dockerfileとdocker-compose.ymlにマルチアーキ維持注記があることを検証します
        self.assertIn("linux/arm64", dockerfile_text)
        # docker-compose.yml側にもlinux/arm64維持注記があることを確認します
        self.assertIn("linux/arm64", compose_text)

    # @test TEST-IT-060
    # 旧キャッシュ固定走査およびQ-09除外規定が完全削除され、3テストがSSOTヘルパーを使用することを検証します
    def test_no_legacy_cache_scan_and_all_puppeteer_tests_use_ssot(self) -> None:
        # 検査対象の本番・テストファイル一覧です
        legacy_check_targets = [
            "src/index.ts",
            "pptx_converter/convert.js",
            "tests/verify_mcp_path_traversal.js",
        ]
        # 各ファイルに旧固定キャッシュ文字列が残存しないことを確認します
        for rel in legacy_check_targets:
            # 対象ファイル全文を読み込みます
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            # .cache/puppeteer/chrome の残存0件を検証します
            self.assertNotIn(".cache/puppeteer/chrome", text, f"{rel} に旧キャッシュ参照残存")
            # chrome-linux64 の残存0件を検証します
            self.assertNotIn("chrome-linux64", text, f"{rel} にx64固定ディレクトリ参照残存")
        # src/index.tsから不要なpuppeteer importが削除されていることを検証します
        src_index_text = (REPO_ROOT / "src" / "index.ts").read_text(encoding="utf-8")
        # puppeteerパッケージのimport文が残っていないことを確認します
        self.assertNotIn('from "puppeteer"', src_index_text)
        # Puppeteer直接起動テスト3件がresolve_browser.js経由でexecutablePathを渡すことを検証します
        for rel in (
            "tests/verify_toc_wrap.js",
            "tests/verify_cover_title_overflow.js",
            "tests/verify_element_sizing.js",
        ):
            # テストファイル全文を読み込みます
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            # 単一SSOTモジュールのimportを確認します
            self.assertIn("../scripts/resolve_browser.js", text, f"{rel} がSSOT未参照")
            # executablePathの明示指定を確認します
            self.assertIn("executablePath:", text, f"{rel} がexecutablePath未指定")
        # package.jsonにtest:element-sizingが定義されていることを確認します
        pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
        # スクリプト定義内容を検証します
        self.assertEqual(pkg["scripts"].get("test:element-sizing"), "node tests/verify_element_sizing.js")

    # @test TEST-UT-079
    # scripts/resolve_browser.jsの正常系・境界・Fail-Closed異常系を検証します
    def test_resolve_browser_ssot_unit_cases(self) -> None:
        # 一時ディレクトリを作成して実行可能・非実行ダミーファイルを準備します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathオブジェクトです
            tmp_path = Path(tmp_dir)
            # 実行可能なダミーバイナリパスです
            exec_bin = tmp_path / "fake_chrome_exec"
            # 最小シェルスクリプト内容を書き込みます
            exec_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            # 実行権限を付与します
            os.chmod(exec_bin, 0o755)
            # 実行権限なしのダミーファイルパスです
            non_exec = tmp_path / "fake_chrome_noexec"
            # 内容を書き込みます
            non_exec.write_text("not executable\n", encoding="utf-8")
            # 読み取り専用権限に設定します
            os.chmod(non_exec, 0o644)
            # 非実在パスです
            missing_path = str(tmp_path / "nonexistent_chromium")

            # ① CHROME_PATHが有効ファイルの場合はそのまま返却します
            res_ok = _run_resolver({"CHROME_PATH": str(exec_bin)})
            # 正常終了を検証します
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
            # 返却パス一致を検証します
            self.assertEqual(res_ok.stdout.strip(), str(exec_bin))

            # ② CHROME_PATHが非実在・ディレクトリ・実行不可時は即時ERR-ENV-004で失敗します
            for label, bad_path in (
                ("missing", missing_path),
                ("directory", str(tmp_path)),
                ("non-exec", str(non_exec)),
            ):
                # 不正CHROME_PATHと有効PUPPETEER_EXECUTABLE_PATHを同時に渡してフォールバック抑止を確認します
                res_bad = _run_resolver(
                    {"CHROME_PATH": bad_path, "PUPPETEER_EXECUTABLE_PATH": str(exec_bin)}
                )
                # 非ゼロ終了を検証します
                self.assertNotEqual(res_bad.returncode, 0, f"{label} が誤って通過しました")
                # ERR-ENV-004エラーコード出力を検証します
                self.assertIn("[ERR-ENV-004]", res_bad.stderr)

            # ③ CHROME_PATH空＋PUPPETEER_EXECUTABLE_PATH有効の場合はそのパスを返却します
            res_pup_ok = _run_resolver({"CHROME_PATH": "", "PUPPETEER_EXECUTABLE_PATH": str(exec_bin)})
            # 正常終了を検証します
            self.assertEqual(res_pup_ok.returncode, 0, res_pup_ok.stderr)
            # 返却パス一致を検証します
            self.assertEqual(res_pup_ok.stdout.strip(), str(exec_bin))

            # ④ CHROME_PATH空＋PUPPETEER_EXECUTABLE_PATH無効時は即時ERR-ENV-004で失敗します
            res_pup_bad = _run_resolver({"CHROME_PATH": "", "PUPPETEER_EXECUTABLE_PATH": missing_path})
            # 非ゼロ終了を検証します
            self.assertNotEqual(res_pup_bad.returncode, 0)
            # ERR-ENV-004出力を検証します
            self.assertIn("[ERR-ENV-004]", res_pup_bad.stderr)

            # ⑤ 両環境変数空のLinux実コンテナ環境では/usr/bin/chromiumへ解決されます
            if Path("/usr/bin/chromium").is_file():
                # 環境変数未指定で実行します
                res_def = _run_resolver({})
                # 正常終了を検証します
                self.assertEqual(res_def.returncode, 0, res_def.stderr)
                # 標準Chromiumパス返却を検証します
                self.assertEqual(res_def.stdout.strip(), "/usr/bin/chromium")

            # ⑥ 両環境変数空かつ既定パス不在シミュレーション時は即時ERR-ENV-004で失敗します
            opts = json.dumps({"platform": "linux", "defaultLinuxPath": missing_path})
            # 不在既定パスを注入して実行します
            res_def_missing = _run_resolver({}, options_json=opts)
            # 非ゼロ終了を検証します
            self.assertNotEqual(res_def_missing.returncode, 0)
            # ERR-ENV-004出力を検証します
            self.assertIn("[ERR-ENV-004]", res_def_missing.stderr)

    # @test TEST-IT-060
    # build/index.jsがCHROME_PATH無効時でも遅延評価によりimportでクラッシュしないことを検証します
    def test_build_index_lazy_import_and_js_tests_fail_closed(self) -> None:
        # build/index.jsが存在する場合のみ遅延評価検証を実行します
        build_index = REPO_ROOT / "build" / "index.js"
        # ビルド成果物の存在を前提確認します
        self.assertTrue(build_index.is_file(), "build/index.js が未生成です")
        # 無効CHROME_PATH設定でbuild/index.jsをimportする確認スクリプトです
        env = dict(os.environ)
        # 実在しないパスをCHROME_PATHへ設定します
        env["CHROME_PATH"] = "/nonexistent/chromium"
        # import自体は非クラッシュで完了し、遅延評価によりERR-ENV-004が発生しないことを確認します
        proc = subprocess.run(
            [
                "node",
                "-e",
                (
                    f"import({json.dumps(build_index.as_uri())})"
                    ".then(() => { process.stderr.write('ASYNC_IMPORT_OK\\n'); process.exit(0); })"
                    ".catch((e) => { process.stderr.write('ERR:' + String(e) + '\\n'); process.exit(1); });"
                ),
            ],
            cwd=str(REPO_ROOT),
            env=env,
            text=True,
            capture_output=True,
            timeout=15,
        )
        # 正常終了を検証します
        self.assertEqual(proc.returncode, 0, proc.stderr)
        # import完了マーカーを検証します
        self.assertIn("ASYNC_IMPORT_OK", proc.stderr)
        # ERR-ENV-004がimport時に出ていないことを確認します
        self.assertNotIn("[ERR-ENV-004]", proc.stderr)

        # Puppeteer直接起動テスト3件がCHROME_PATH無効時にERR-ENV-004で即時非ゼロ終了することを確認します
        for rel in (
            "tests/verify_toc_wrap.js",
            "tests/verify_cover_title_overflow.js",
            "tests/verify_element_sizing.js",
        ):
            # 無効CHROME_PATH環境で各テストを実行します
            t_proc = subprocess.run(
                ["node", rel],
                cwd=str(REPO_ROOT),
                env=env,
                text=True,
                capture_output=True,
                timeout=15,
            )
            # 非ゼロ終了を検証します
            self.assertNotEqual(t_proc.returncode, 0, f"{rel} が無効CHROME_PATHで通過しました")
            # ERR-ENV-004出力を検証します
            self.assertIn("[ERR-ENV-004]", t_proc.stderr + t_proc.stdout, f"{rel} がERR-ENV-004未出力")

        # pptx_converter/convert.jsもCHROME_PATH無効時にERR-ENV-004で失敗することを確認します
        sample_md = REPO_ROOT / "slides" / "D01-000001_Marpの使い方" / "D01-000001_Marpの使い方.md"
        # 一時出力先ディレクトリを用意します
        with tempfile.TemporaryDirectory() as tmp_out:
            # 無効CHROME_PATH環境でPPTX変換CLIを実行します
            c_proc = subprocess.run(
                ["node", "pptx_converter/convert.js", str(sample_md), str(Path(tmp_out) / "out.pptx")],
                cwd=str(REPO_ROOT),
                env=env,
                text=True,
                capture_output=True,
                timeout=60,
            )
            # 非ゼロ終了を検証します
            self.assertNotEqual(c_proc.returncode, 0, "convert.js が無効CHROME_PATHで通過しました")
            # ERR-ENV-004出力を検証します
            self.assertIn("[ERR-ENV-004]", c_proc.stderr + c_proc.stdout, "convert.js がERR-ENV-004未出力")

        # CHROME_PATH空・PUPPETEER_EXECUTABLE_PATH無効時にも即時ERR-ENV-004終了することを確認します
        env_pup = dict(os.environ)
        # CHROME_PATHを空文字にします
        env_pup["CHROME_PATH"] = ""
        # PUPPETEER_EXECUTABLE_PATHを非実在パスにします
        env_pup["PUPPETEER_EXECUTABLE_PATH"] = "/nonexistent/chromium"
        # 代表してverify_toc_wrap.jsで確認します
        t_pup = subprocess.run(
            ["node", "tests/verify_toc_wrap.js"],
            cwd=str(REPO_ROOT),
            env=env_pup,
            text=True,
            capture_output=True,
            timeout=15,
        )
        # 非ゼロ終了を検証します
        self.assertNotEqual(t_pup.returncode, 0)
        # ERR-ENV-004出力を検証します
        self.assertIn("[ERR-ENV-004]", t_pup.stderr + t_pup.stdout)

    # @test TEST-ST-073
    # 対応プラットフォーム表・フォローアップPBI切り出し・CIワークフローの整備状況を検証します
    def test_docs_ci_and_followup_pbis_present(self) -> None:
        # README.md全文を読み込みます
        readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        # 対応プラットフォーム3区分と管理外CLI観点の存在を検証します
        self.assertIn("## 対応プラットフォーム", readme_text)
        # Linux ARM64が未検証表記であることを検証します
        self.assertIn("動く見込みだが未検証", readme_text)
        # 検証済み区分が存在することを検証します
        self.assertIn("検証済み", readme_text)
        # 非対応区分が存在することを検証します
        self.assertIn("非対応", readme_text)
        # 環境別npm ci注意書きが存在することを検証します
        self.assertIn("npm ci", readme_text)
        # マルチアーキCIワークフローの存在とマトリクス定義を検証します
        ci_text = (REPO_ROOT / ".github" / "workflows" / "ci-multiarch.yml").read_text(encoding="utf-8")
        # x86_64ランナー定義を検証します
        self.assertIn("ubuntu-latest", ci_text)
        # ARM64ランナー定義を検証します
        self.assertIn("ubuntu-24.04-arm", ci_text)
        # PBI-091とPBI-092が動的解決SSOT経由で実在することを検証します
        pbi_091 = resolve_pbi_path(REPO_ROOT, "PBI-091")
        # PBI-092のパスを動的解決します
        pbi_092 = resolve_pbi_path(REPO_ROOT, "PBI-092")
        # 両ファイルが実在することを確認します
        self.assertTrue(pbi_091.is_file())
        # PBI-092ファイル実在を確認します
        self.assertTrue(pbi_092.is_file())


# 単体テストエントリーポイントです
if __name__ == "__main__":
    # テストスイートを実行します
    unittest.main()
