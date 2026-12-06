#!/usr/bin/env bash
# ==============================================================================
# 24H365D 自律開発監視GUI デスクトップアプリ風ワンクリック起動スクリプト (macOS / Linux)
# ==============================================================================
# エラー発生時に即時終了します
set -e

# スクリプト配置ディレクトリからリポジトリルートを解決します
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# リポジトリルートパスを取得します
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# 起動モード引数（既定: host / docker）を取得します
MODE="${1:-host}"
# ホストアドレス（既定: 127.0.0.1）を取得します
HOST="${2:-127.0.0.1}"
# ポート番号（既定: 8787）を取得します
PORT="${3:-8787}"
# 第4引数以降の追加フラグ（例: --restart）を安全に保持します
EXTRA_FLAGS=()
# 第4引数が指定されている場合のみ追加フラグへ登録します
if [ "${#}" -ge 4 ]; then
    # 第4引数以降を配列へ展開します
    EXTRA_FLAGS=("${@:4}")
fi

# 利用可能なPython 3インタプリタを選択します
if command -v python3 >/dev/null 2>&1; then
    # python3コマンドを採用します
    PYTHON_BIN="python3"
else
    # pythonコマンドへフォールバックします
    PYTHON_BIN="python"
fi

# GUIランチャーCLIを実行してサーバー自動起動とアプリウィンドウ表示を行います
exec "${PYTHON_BIN}" "${REPO_ROOT}/scripts/gui_desktop_launcher.py" launch \
    --repo-root "${REPO_ROOT}" \
    --mode "${MODE}" \
    --host "${HOST}" \
    --port "${PORT}" \
    "${EXTRA_FLAGS[@]}"
