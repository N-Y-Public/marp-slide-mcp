#!/usr/bin/env bash
# age暗号化バックアップを整合検証付きで安全復元するFail-Closedスクリプトです
# 厳格モード（未定義変数・コマンド失敗・パイプ失敗で即時停止）を有効にします
set -euo pipefail

# 入力引数（暗号化アーカイブ・SHA-256マニフェスト・復号秘密鍵・状態復元先・リポジトリ復元先）を環境変数から取得します
ENC_PATH="${1:-${MARP_RESTORE_ARCHIVE:-}}"
# SHA-256マニフェストファイルパスです
SHA_PATH="${2:-${MARP_RESTORE_SHA256:-}}"
# 復号専用のage秘密鍵ファイル（オフサーバーから復元時のみ一時投入）です
AGE_IDENTITY_FILE="${MARP_AGE_IDENTITY_FILE:-}"
# 状態データの復元先ディレクトリです
TARGET_STATE_DIR="${MARP_RESTORE_STATE_DIR:-}"
# Gitバンドルの復元先ディレクトリです
TARGET_REPO_DIR="${MARP_RESTORE_REPO_DIR:-}"
# 非空復元先の上書き許可フラグ（既定0=拒否）です
ALLOW_NONEMPTY="${MARP_RESTORE_ALLOW_NONEMPTY:-0}"

# 必須引数・環境変数の存在を確認します
if [ -z "$ENC_PATH" ] || [ -z "$SHA_PATH" ] || [ -z "$AGE_IDENTITY_FILE" ] || [ -z "$TARGET_STATE_DIR" ] || [ -z "$TARGET_REPO_DIR" ]; then
    # 必須指定不足を通知して非ゼロ終了します
    echo "[ERROR] 使用法: $0 <archive.tar.gz.age> <archive.sha256> および MARP_AGE_IDENTITY_FILE / MARP_RESTORE_STATE_DIR / MARP_RESTORE_REPO_DIR が必須です。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 必須コマンド（age, git, tar, sha256sum, df, stat）の存在を検証します
for REQ_CMD in age git tar sha256sum df stat; do
    # 未導入コマンドがあれば即座にFail-Closed停止します
    if ! command -v "$REQ_CMD" >/dev/null 2>&1; then
        # 不足コマンド名を明示して停止します
        echo "[ERROR] 必須コマンドが見つかりません: ${REQ_CMD}" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
done

# 必須入力ファイルの存在を確認します
if [ ! -f "$ENC_PATH" ] || [ ! -f "$SHA_PATH" ] || [ ! -f "$AGE_IDENTITY_FILE" ]; then
    # 入力ファイル不在を通知して停止します
    echo "[ERROR] アーカイブ・マニフェスト・復号鍵のいずれかが存在しません。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 復元先に稼働中デーモンのPIDロックが生存していないか検証します
PID_LOCK_FILE="${TARGET_STATE_DIR}/daemon.pid.json"
# PIDロックファイル存在時に中身を確認します
if [ -f "$PID_LOCK_FILE" ]; then
    # PID数値を安全抽出します
    EXISTING_PID="$(python3 -c 'import json,sys; print(int(json.load(open(sys.argv[1])).get("pid", 0)))' "$PID_LOCK_FILE" 2>/dev/null || echo 0)"
    # 正のPIDが生存している場合は復元を拒否します
    if [ "$EXISTING_PID" -gt 0 ] && kill -0 "$EXISTING_PID" 2>/dev/null; then
        # 稼働中プロセス衝突エラーを通知します
        echo "[ERROR] 復元先でデーモン(PID=${EXISTING_PID})が稼働中です。停止後に復元してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
fi

# 非空復元先を既定で拒否し既存データ破壊を防ぎます
if [ "$ALLOW_NONEMPTY" != "1" ]; then
    # 状態復元先が非空なら拒否します
    if [ -d "$TARGET_STATE_DIR" ] && [ -n "$(ls -A "$TARGET_STATE_DIR" 2>/dev/null)" ]; then
        # 非空拒否エラーを通知します
        echo "[ERROR] 状態復元先が空ではありません。新規ディレクトリを指定するか MARP_RESTORE_ALLOW_NONEMPTY=1 を明示してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
    # リポジトリ復元先が非空なら拒否します
    if [ -d "$TARGET_REPO_DIR" ] && [ -n "$(ls -A "$TARGET_REPO_DIR" 2>/dev/null)" ]; then
        # 非空拒否エラーを通知します
        echo "[ERROR] リポジトリ復元先が空ではありません。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
fi

# 復元先親ディレクトリの空き容量がアーカイブサイズの2倍以上あるか確認します
ENC_BYTES="$(stat -c%s "$ENC_PATH")"
# チェック対象ディレクトリを決定します
CHECK_DIR="$(dirname "$TARGET_STATE_DIR")"
# 既存親ディレクトリが存在する場合のみ空き容量を比較します
if [ -d "$CHECK_DIR" ]; then
    # 利用可能バイト数を取得します
    AVAIL_BYTES="$(df -PB1 "$CHECK_DIR" | awk 'NR==2 {print $4}')"
    # 最低必要容量（アーカイブの2倍）を計算します
    MIN_REQUIRED=$((ENC_BYTES * 2))
    # 空き容量不足時はFail-Closed停止します
    if [ "$AVAIL_BYTES" -lt "$MIN_REQUIRED" ]; then
        # 容量不足エラーを通知します
        echo "[ERROR] 空き容量不足です（必要見積: ${MIN_REQUIRED} bytes）。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
fi

# 復号前にSHA-256マニフェストとの一致を厳密検証します（別ディレクトリ配置にも対応）
EXPECTED_SHA="$(awk 'NR==1 {print $1}' "$SHA_PATH")"
# 実ファイルのSHA-256ダイジェストを算出します
ACTUAL_SHA="$(sha256sum "$ENC_PATH" | awk '{print $1}')"
# 形式不正またはダイジェスト不一致時は復号せず即時Fail-Closed停止します
if [ -z "$EXPECTED_SHA" ] || [ "$EXPECTED_SHA" != "$ACTUAL_SHA" ]; then
    # ハッシュ不一致時は復号せず即時Fail-Closed停止します
    echo "[ERROR] SHA-256チェックサム検証に失敗しました。アーカイブ破損または改ざんの可能性があります。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 一時展開ディレクトリを作成します
TMP_EXTRACT="$(mktemp -d)"
# 正常・異常いずれの終了時も一時展開領域を必ず削除します
trap 'rm -rf "$TMP_EXTRACT"' EXIT

# age秘密鍵で復号し一時展開ディレクトリへ展開します
if ! age -d -i "$AGE_IDENTITY_FILE" "$ENC_PATH" | tar -C "$TMP_EXTRACT" -xzf -; then
    # 復号鍵誤りまたは展開失敗を通知します
    echo "[ERROR] 復号または展開に失敗しました（復号鍵不一致またはアーカイブ破損）。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 展開後の必須成果物（repo.bundleとstateディレクトリ）を確認します
if [ ! -f "$TMP_EXTRACT/repo.bundle" ] || [ ! -d "$TMP_EXTRACT/state" ]; then
    # 必須構造欠落エラーを通知します
    echo "[ERROR] バックアップ内部構造が不正です（repo.bundle または state 欠落）。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 本番反映前にgit bundle整合性を再検証します
if ! git bundle verify "$TMP_EXTRACT/repo.bundle" >/dev/null 2>&1; then
    # バンドル破損を通知します
    echo "[ERROR] git bundle verify に失敗しました。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# すべての検証通過後にのみ復元先を作成して反映します
install -d -m 0700 "$TARGET_STATE_DIR"
# リポジトリ復元先を作成してbundleから復元します
mkdir -p "$TARGET_REPO_DIR"
# state配下を復元先へ展開複製します
tar -C "$TMP_EXTRACT/state" -cf - . | tar -C "$TARGET_STATE_DIR" -xf -
# git bundleからクローン復元します
git clone "$TMP_EXTRACT/repo.bundle" "$TARGET_REPO_DIR/repo" >/dev/null 2>&1
# 完了メッセージを出力します（ホストパス非露出）
echo "[INFO] 復元完了: ハッシュ検証・復号・バンドル検証すべて成功しました。"
