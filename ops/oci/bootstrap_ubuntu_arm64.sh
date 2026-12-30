#!/usr/bin/env bash
# Oracle Cloud Always Free (Ubuntu 24.04 aarch64) および WSL2 Ubuntu 24.04 共通の冪等セットアップスクリプトです
# 厳格モード（未定義変数・コマンド失敗・パイプ失敗で即時停止）を有効にします
set -euo pipefail

# 動作モード（oci または wsl2）を引数または既定値ociで確定します
TARGET_ENV="${1:-oci}"
# 状態ディレクトリを環境変数または既定相対説明変数から取得します
STATE_DIR="${MARP_HARNESS_STATE_DIR:-}"
# 運用ユーザー名（非root必須）を現在ユーザーから取得します
OPS_USER="${SUDO_USER:-$(id -un)}"

# 対象環境引数が許可値か検証します
if [ "$TARGET_ENV" != "oci" ] && [ "$TARGET_ENV" != "wsl2" ]; then
    # 不正なモード指定時は明示エラーを出して非ゼロ終了します
    echo "[ERROR] 使用法: $0 [oci|wsl2]" >&2
    # 引数エラー終了コード2を返します
    exit 2
fi

# 状態ディレクトリ環境変数が指定されているか検証します
if [ -z "$STATE_DIR" ]; then
    # 未指定時はFail-Closedで終了します
    echo "[ERROR] 環境変数 MARP_HARNESS_STATE_DIR を絶対パスで指定してください。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 状態ディレクトリが絶対パスかつ親参照を含まないか検証します
case "$STATE_DIR" in
    /*) ;;
    *)
        # 相対パス指定を拒否します
        echo "[ERROR] MARP_HARNESS_STATE_DIR は絶対パスで指定してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
        ;;
esac
# 親ディレクトリ参照(..)パスセグメントの混入を拒否します
case "/${STATE_DIR}/" in
    *"/../"*)
        # トラバーサル疑いパスを拒否します
        echo "[ERROR] MARP_HARNESS_STATE_DIR に '..' セグメントは含められません。" >&2
        # 非ゼロ終了コードを返します
        exit 1
        ;;
esac

# root権限での直接実行を想定外として拒否します（sudoは内部の必要箇所のみ使用します）
if [ "$(id -u)" -eq 0 ]; then
    # 非root運用原則違反を通知して中断します
    echo "[ERROR] rootではなく非root運用ユーザーで実行してください（必要箇所のみsudoを使用します）。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# CPUアーキテクチャを表示して記録します
ARCH_NAME="$(uname -m)"
# 実行環境サマリーを出力します
echo "[INFO] セットアップ開始: env=${TARGET_ENV}, arch=${ARCH_NAME}, user=${OPS_USER}"

# OSパッケージ索引を更新します
sudo apt-get update -y
# 必須基盤パッケージ（Docker支援・age暗号化・flock・時刻同期・UFW・curl・jq）を冪等導入します
sudo apt-get install -y ca-certificates curl gnupg jq age util-linux ufw tzdata systemd-timesyncd python3 git

# タイムゾーンをAsia/Tokyo(JST)へ統一設定します
sudo timedatectl set-timezone Asia/Tokyo
# NTP時刻同期を有効化します
sudo timedatectl set-ntp true || true

# Dockerが未導入の場合のみ公式インストール手順で導入します
if ! command -v docker >/dev/null 2>&1; then
    # Docker公式インストールスクリプトを案内します（安全のため自動curlパイプ実行はせず手順表示）
    echo "[INFO] Docker未導入です。Docker公式Ubuntuリポジトリまたはget.docker.comを検証の上で導入してください。" >&2
fi

# 状態ディレクトリ群を最小権限(0700)で作成します
install -d -m 0700 "$STATE_DIR" "$STATE_DIR/handoff" "$STATE_DIR/pr_drafts" "$STATE_DIR/backups" "$STATE_DIR/repos"

# OCI環境専用の閉域セキュリティ設定を実施します
if [ "$TARGET_ENV" = "oci" ]; then
    # Tailscaleが未導入の場合は導入確認を促します
    if ! command -v tailscale >/dev/null 2>&1; then
        # Tailscale導入の案内メッセージを出力します
        echo "[INFO] Tailscale未導入です。公式パッケージを導入し tailscale up を実行してください。" >&2
    fi
    # SSH設定のパスワード認証無効化を検査します
    if [ -f /etc/ssh/sshd_config ] && grep -Eq '^[[:space:]]*PasswordAuthentication[[:space:]]+yes' /etc/ssh/sshd_config; then
        # 鍵認証専用原則への違反を警告しFail-Closed停止します
        echo "[ERROR] SSH PasswordAuthentication が yes です。no に変更してから再実行してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
    # UFW既定ポリシーを全受信拒否・全送信許可に設定します
    sudo ufw default deny incoming
    # 送信通信は許可します
    sudo ufw default allow outgoing
    # Tailscaleインターフェース経由のみSSH(22)とGUI(8787)を許可します
    sudo ufw allow in on tailscale0 to any port 22 proto tcp
    # Tailscaleインターフェース経由のみGUI(8787)を許可します
    sudo ufw allow in on tailscale0 to any port 8787 proto tcp
    # UFWを非対話で有効化します
    sudo ufw --force enable
fi

# marp-gui用の最小権限sudoers雛形を検証可能パスへ出力します
SUDOERS_TEMPLATE="/etc/sudoers.d/marp-gui-start-daemon"
# 実行環境ごとのsystemctl絶対パスを動的に解決します
SYSTEMCTL_BIN="$(command -v systemctl || echo /usr/bin/systemctl)"
# 許可する固定コマンド文字列（systemctl start marp-daemonのみ）を生成します
SUDOERS_LINE="${OPS_USER} ALL=(root) NOPASSWD: ${SYSTEMCTL_BIN} start marp-daemon"
# 既存設定と異なる場合のみ一時ファイル経由でvisudo検査後に配置します
TMP_SUDOERS="$(mktemp)"
# 終了時に一時ファイルを必ず削除するtrapを設定します
trap 'rm -f "$TMP_SUDOERS"' EXIT
# 許可ルール1行を一時ファイルへ書き出します
printf '%s\n' "$SUDOERS_LINE" > "$TMP_SUDOERS"
# 構文をvisudoで事前検証します
sudo visudo -cf "$TMP_SUDOERS"
# 権限0440でsudoers.dへ配置します
sudo install -m 0440 "$TMP_SUDOERS" "$SUDOERS_TEMPLATE"

# 完了メッセージを出力します
echo "[INFO] セットアップ完了: env=${TARGET_ENV}, state_dir=configured"
