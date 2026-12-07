#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MCPサーバーパストラバーサル防御回帰テストランナー (TEST-UT-021 / TEST-IT-017 / TEST-ST-029)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_mcp_path_traversal -v
"""

# サブプロセス実行モジュールをインポートします
import subprocess
# 単体テストフレームワークをインポートします
import unittest
# パス操作モジュールをインポートします
from pathlib import Path

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# Node.js回帰検証スクリプトのパスを定義します
VERIFY_SCRIPT_PATH = REPO_ROOT / "tests" / "verify_mcp_path_traversal.js"
# ビルド済みMCPサーバー成果物のパスを定義します
BUILD_INDEX_PATH = REPO_ROOT / "build" / "index.js"


# MCPサーバーパストラバーサル防御のPython unittest統合ラッパークラスを定義します
class McpPathTraversalTest(unittest.TestCase):
    # @test TEST-UT-021 TEST-IT-017 TEST-ST-029 MCPサーバーパストラバーサル防御検証スクリプトが全件PASSすること
    def test_mcp_server_path_traversal_defense_and_q09_hygiene(self):
        # ビルド済みMCPサーバーが存在しない場合はTypeScriptビルドを実行します
        if not BUILD_INDEX_PATH.is_file():
            # コンテナ内でnpm run buildを実行します
            build_proc = subprocess.run(
                # npmコマンドを実行します
                ["npm", "run", "build"],
                # リポジトリルートを作業ディレクトリとします
                cwd=str(REPO_ROOT),
                # 標準出力と標準エラー出力をキャプチャします
                capture_output=True,
                # UTF-8テキストとして受け取ります
                text=True,
                # タイムアウトを設定します
                timeout=120,
            )
            # ビルドが成功したことを検証します
            self.assertEqual(build_proc.returncode, 0, build_proc.stderr)

        # Node.js回帰検証スクリプトを実行します
        proc = subprocess.run(
            # nodeコマンドで回帰検証スクリプトを実行します
            ["node", str(VERIFY_SCRIPT_PATH)],
            # リポジトリルートを作業ディレクトリとします
            cwd=str(REPO_ROOT),
            # 標準出力と標準エラー出力をキャプチャします
            capture_output=True,
            # UTF-8テキストとして受け取ります
            text=True,
            # タイムアウトを設定します
            timeout=120,
        )
        # 終了コード0で完了したことを検証します
        self.assertEqual(proc.returncode, 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
        # MCPサーバー本体はconsole.logをstderrへリダイレクトするためstdoutとstderrを結合して検査します
        combined_output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        # 単体テストマーカーの合格出力が含まれることを検証します
        self.assertIn("TEST-UT-021 PASS", combined_output)
        # 結合テストマーカーの合格出力が含まれることを検証します
        self.assertIn("TEST-IT-017 PASS", combined_output)
        # 総合テストマーカーの合格出力が含まれることを検証します
        self.assertIn("TEST-ST-029 PASS", combined_output)


# 直接実行時はunittestランナーを起動します
if __name__ == "__main__":
    # テストを実行します
    unittest.main()
