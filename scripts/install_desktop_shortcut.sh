#!/usr/bin/env bash
# ==============================================================================
# macOS / Linux デスクトップ上へ監視GUI起動ショートカットを配置するスクリプト
# ==============================================================================
# エラー発生時に即時終了します
set -e

# スクリプト配置ディレクトリからリポジトリルートを解決します
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# リポジトリルートパスを取得します
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# 利用可能なPython 3インタプリタを選択します
if command -v python3 >/dev/null 2>&1; then
    # python3コマンドを採用します
    PYTHON_BIN="python3"
else
    # pythonコマンドへフォールバックします
    PYTHON_BIN="python"
fi

# デスクトップショートカット配置サブコマンドを実行します
exec "${PYTHON_BIN}" "${REPO_ROOT}/scripts/gui_desktop_launcher.py" install-shortcut --repo-root "${REPO_ROOT}" "$@"
