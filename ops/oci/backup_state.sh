#!/usr/bin/env bash
# 状態ディレクトリとリポジトリGitバンドルをflock静止点下でage公開鍵暗号化バックアップするスクリプトです
# 厳格モード（未定義変数・コマンド失敗・パイプ失敗で即時停止）を有効にします
set -euo pipefail

# 必須環境変数（状態ルート・リポジトリルート・age公開鍵・出力先）を取得します
STATE_DIR="${MARP_HARNESS_STATE_DIR:-}"
# 対象Gitリポジトリのルートディレクトリです
REPO_DIR="${MARP_HARNESS_REPO_DIR:-$(pwd)}"
# age公開鍵ファイル（暗号化専用、サーバー上に秘密鍵は置かない）または公開鍵文字列です
AGE_RECIPIENT_FILE="${MARP_AGE_RECIPIENT_FILE:-}"
# 暗号化バックアップの出力先ディレクトリです
OUT_DIR="${MARP_BACKUP_OUT_DIR:-}"
# ロック取得タイムアウト秒数（既定30秒）です
LOCK_TIMEOUT="${MARP_LOCK_TIMEOUT_SECONDS:-30}"
# 汚れ作業ツリー時に差分パッチ同梱を許可するか（既定0=Fail-Closed拒否）です
INCLUDE_DIRTY="${MARP_BACKUP_INCLUDE_DIRTY:-0}"

# 必須パラメータの存在を検証します
if [ -z "$STATE_DIR" ] || [ -z "$OUT_DIR" ] || [ -z "$AGE_RECIPIENT_FILE" ]; then
    # 必須変数欠落を標準エラー出力へ通知して停止します
    echo "[ERROR] MARP_HARNESS_STATE_DIR, MARP_BACKUP_OUT_DIR, MARP_AGE_RECIPIENT_FILE は必須です。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 必須コマンド（age, flock, git, tar, sha256sum）の存在を検証します
for REQ_CMD in age flock git tar sha256sum; do
    # 未導入コマンドがあれば即座にFail-Closed停止します
    if ! command -v "$REQ_CMD" >/dev/null 2>&1; then
        # 不足コマンド名を明示して停止します
        echo "[ERROR] 必須コマンドが見つかりません: ${REQ_CMD}" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
done

# 状態ディレクトリとage公開鍵ファイルの実在を確認します
if [ ! -d "$STATE_DIR" ]; then
    # 状態ディレクトリ不在を通知します
    echo "[ERROR] 状態ディレクトリが存在しません: MARP_HARNESS_STATE_DIR" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi
# 公開鍵ファイル不在を確認します
if [ ! -f "$AGE_RECIPIENT_FILE" ]; then
    # 公開鍵不在を通知します
    echo "[ERROR] age公開鍵ファイルが存在しません。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi
# 対象リポジトリがGit管理下か確認します
if ! git -C "$REPO_DIR" rev-parse --git-dir >/dev/null 2>&1; then
    # Gitリポジトリ不在を通知します
    echo "[ERROR] MARP_HARNESS_REPO_DIR が有効なGitリポジトリではありません。" >&2
    # 非ゼロ終了コードを返します
    exit 1
fi

# 汚れ作業ツリー・git stash・linked worktreeの残存を事前検査します
DIRTY_STATUS="$(git -C "$REPO_DIR" status --porcelain)"
# stashエントリの有無を確認します
STASH_LIST="$(git -C "$REPO_DIR" stash list)"
# linked worktree件数を確認します（先頭1行のmain worktreeを除く）
WORKTREE_COUNT="$(git -C "$REPO_DIR" worktree list --porcelain | grep -c '^worktree ' || true)"
# 汚れ・stash・追加worktreeが存在し明示同梱フラグが無効な場合はFail-Closed拒否します
if [ "$INCLUDE_DIRTY" != "1" ]; then
    # 未コミット・未追跡ファイルがある場合は拒否します
    if [ -n "$DIRTY_STATUS" ]; then
        # 汚れ作業ツリー拒否メッセージを出力します
        echo "[ERROR] 作業ツリーに未コミットまたは未追跡の変更があります。解消後に再実行するか MARP_BACKUP_INCLUDE_DIRTY=1 を指定してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
    # git stashが残っている場合は拒否します
    if [ -n "$STASH_LIST" ]; then
        # stash残存拒否メッセージを出力します
        echo "[ERROR] git stash が残存しています。未保全オブジェクト漏洩防止のため退避解消後に再実行してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
    # linked worktreeが残っている場合は拒否します
    if [ "$WORKTREE_COUNT" -gt 1 ]; then
        # worktree残存拒否メッセージを出力します
        echo "[ERROR] linked worktree が残存しています（件数: ${WORKTREE_COUNT}）。整理後に再実行してください。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
fi

# すべての新規作成ファイルを所有者限定権限にします
umask 077
# 出力先ディレクトリを権限0700で準備します
install -d -m 0700 "$OUT_DIR"
# 一時作業ディレクトリを作成します
TMP_WORK="$(mktemp -d)"
# 暗号化出力用の一時ファイルパスを準備します（中断時の破損成果物残留防止）
TMP_ENC="${OUT_DIR}/.tmp_backup_${$}.tar.gz.age"
# 異常・正常終了のいずれでも一時作業ディレクトリと未完了アーカイブを確実に削除します
trap 'rm -rf "$TMP_WORK" "$TMP_ENC"' EXIT

# バックアップ世代タイムスタンプ（UTC）を生成します
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
# アーカイブ基底ファイル名を確定します
BASE_NAME="marp_harness_backup_${STAMP}"
# 暗号化後出力ファイルパスを決定します
ENC_PATH="${OUT_DIR}/${BASE_NAME}.tar.gz.age"
# SHA-256マニフェスト出力パスを決定します
SHA_PATH="${OUT_DIR}/${BASE_NAME}.sha256"
# Python側と共有する単一ロックファイルパスです
LOCK_FILE="${STATE_DIR}/harness_state.lock"
# ロックファイルを事前に所有者限定権限で確保します
touch "$LOCK_FILE"
# ロックファイル権限を0600へ固定します
chmod 0600 "$LOCK_FILE"

# 単一ロックファイルへ排他ロック(flock -x -w)を掛けて静止点バックアップを取得します
flock -x -w "$LOCK_TIMEOUT" "$LOCK_FILE" bash -c '
    set -euo pipefail
    state_dir="$1"
    repo_dir="$2"
    tmp_work="$3"
    include_dirty="$4"
    # リポジトリの全参照を単一git bundleへ書き出します
    git -C "$repo_dir" bundle create "$tmp_work/repo.bundle" --all
    # 生成直後にバンドル整合性を検証します
    git -C "$repo_dir" bundle verify "$tmp_work/repo.bundle" >/dev/null
    # 状態ディレクトリ一式（ロックファイル自身を除く）をステージングへ複製します
    mkdir -p "$tmp_work/state"
    tar -C "$state_dir" --exclude="harness_state.lock" --exclude="backups" -cf - . | tar -C "$tmp_work/state" -xf -
    # 汚れ同梱モード時は作業差分・ステージ済み差分・未追跡ファイル一覧および本文を添付します
    if [ "$include_dirty" = "1" ]; then
        git -C "$repo_dir" diff > "$tmp_work/working_tree.patch" || true
        git -C "$repo_dir" diff --cached > "$tmp_work/staged.patch" || true
        git -C "$repo_dir" status --porcelain > "$tmp_work/working_tree_status.txt" || true
        # 未追跡ファイルをNUL区切りで収集し存在する場合のみアーカイブへ同梱します
        if [ -n "$(git -C "$repo_dir" ls-files --others --exclude-standard)" ]; then
            git -C "$repo_dir" ls-files -z --others --exclude-standard | tar -C "$repo_dir" --null -T - -czf "$tmp_work/untracked_files.tar.gz"
        fi
    fi
' _ "$STATE_DIR" "$REPO_DIR" "$TMP_WORK" "$INCLUDE_DIRTY"

# 一時アーカイブを作成しつつage公開鍵暗号化を一時ファイルへ実行します
tar -C "$TMP_WORK" -czf - . | age -R "$AGE_RECIPIENT_FILE" -o "$TMP_ENC"
# 暗号化一時アーカイブの権限を所有者限定(0600)に設定します
chmod 0600 "$TMP_ENC"
# 原子的リネームで正式ファイルへ確定します
mv -f "$TMP_ENC" "$ENC_PATH"
# SHA-256チェックサムマニフェストを生成します（相対ファイル名のみ記載しホストパスを含めません）
(cd "$OUT_DIR" && sha256sum "${BASE_NAME}.tar.gz.age" > "${BASE_NAME}.sha256")
# マニフェストの権限を所有者限定(0600)に設定します
chmod 0600 "$SHA_PATH"

# 任意で外部Object Storageまたは自宅NAS複製コマンドを実行します（eval禁止・引数配列固定）
if [ -n "${MARP_BACKUP_OFFSITE_CMD:-}" ]; then
    # 空白区切りで実行ファイルと固定引数を配列分解します
    IFS=' ' read -r -a OFFSITE_ARGV <<< "$MARP_BACKUP_OFFSITE_CMD"
    # 実行コマンドが空または未導入の場合はFail-Closed停止します
    if [ "${#OFFSITE_ARGV[@]}" -eq 0 ] || ! command -v "${OFFSITE_ARGV[0]}" >/dev/null 2>&1; then
        # コマンド不正エラーを通知します
        echo "[ERROR] MARP_BACKUP_OFFSITE_CMD の実行ファイルが見つかりません。" >&2
        # 非ゼロ終了コードを返します
        exit 1
    fi
    # 暗号化アーカイブとSHA-256マニフェストを引数として直接実行します（失敗時はset -eで非ゼロ停止）
    "${OFFSITE_ARGV[@]}" "$ENC_PATH" "$SHA_PATH"
    # 外部複製完了を記録します
    echo "[INFO] 外部複製完了: ${BASE_NAME}"
fi

# 完了メッセージ（ホストパス非露出）を出力します
echo "[INFO] バックアップ完了: ${BASE_NAME}.tar.gz.age"
