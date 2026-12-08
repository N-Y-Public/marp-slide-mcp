#!/usr/bin/env bash
# ==============================================================================
# Helper script to run development commands inside Docker container (Linux / Mac / WSL)
# ==============================================================================
set -e

COMMAND="${1:-help}"
shift || true

case "$COMMAND" in
    build)
        echo "🔨 Building Docker image..."
        docker compose build
        ;;
    up)
        echo "🚀 Starting dev container in background..."
        docker compose up -d
        ;;
    down)
        echo "🛑 Stopping containers..."
        docker compose down
        ;;
    run)
        docker compose run --rm app "$@"
        ;;
    exec)
        docker compose exec app "$@"
        ;;
    npm)
        docker compose run --rm app npm "$@"
        ;;
    npx)
        docker compose run --rm app npx "$@"
        ;;
    marp)
        docker compose run --rm app npx @marp-team/marp-cli "$@"
        ;;
    daemon)
        echo "🤖 Starting 24H365D Autonomous Orchestrator Daemon (Host CLI Agent + Docker DoD Bridge)..."
        python3 scripts/autonomous_daemon.py "$@"
        ;;
    gui-app)
        # デスクトップアプリ風ワンクリックランチャーで監視GUIを起動します
        echo "🖥️ Launching 24H365D Autonomous Ops GUI Desktop App..."
        bash scripts/launch_gui_desktop.sh "$@"
        ;;
    gui-restart)
        # 稼働中の監視GUIサーバーを安全停止してから最新コードで再起動します
        echo "🔄 Restarting 24H365D Autonomous Ops GUI Server & Desktop App..."
        MODE="${1:-host}"
        HOST="${2:-127.0.0.1}"
        PORT="${3:-8787}"
        bash scripts/launch_gui_desktop.sh "${MODE}" "${HOST}" "${PORT}" --restart
        ;;
    gui-stop)
        # 常駐中の監視GUIサーバー本体を安全に停止します
        echo "🛑 Stopping 24H365D Autonomous Ops GUI Server..."
        python3 scripts/gui_desktop_launcher.py stop "$@"
        ;;
    install-shortcut)
        # デスクトップ上に監視GUIショートカットを作成します
        echo "🔗 Installing 24H365D Autonomous Ops GUI Desktop Shortcut..."
        bash scripts/install_desktop_shortcut.sh "$@"
        ;;
    unlock-worktrees)
        echo "🔓 Releasing branch locks on all secondary worktrees (detaching HEAD)..."
        git worktree list --porcelain | grep '^worktree ' | cut -d' ' -f2- | tail -n +2 | while read -r wt; do
            echo "  -> Detaching HEAD in: $wt"
            git -C "$wt" checkout --detach --quiet 2>/dev/null || true
        done
        echo "✅ All secondary worktree branch locks released for Antigravity IDE."
        ;;
    prune-networks)
        # 未使用Compose既定ネットワーク整理のドライラン判定フラグを初期化します
        DRY_RUN=0
        # 残余引数を順番に走査してオプションを検証します
        while [ $# -gt 0 ]; do
            # 指定オプション文字列に応じて分岐します
            case "$1" in
                --dry-run|-DryRun)
                    # ドライランモードを有効化します
                    DRY_RUN=1
                    ;;
                *)
                    # 未対応オプション時はサポート一覧を標準エラー出力へ表示します
                    echo "Unsupported option for prune-networks: '$1'. Supported options: --dry-run" >&2
                    # 非ゼロ終了コードで処理を中断します
                    exit 1
                    ;;
            esac
            # 次の引数へ進みます
            shift
        done
        # Compose既定ネットワークラベルを持つネットワークID一覧を取得します
        CANDIDATE_IDS="$(docker network ls -q --filter "label=com.docker.compose.network=default")"
        # 削除対象ネットワーク名の改行区切り文字列を初期化します
        UNUSED_NAMES=""
        # 削除対象ネットワーク件数カウンタを初期化します
        UNUSED_COUNT=0
        # 取得した各ネットワークIDを順番に検査します
        for NET_ID in $CANDIDATE_IDS; do
            # 空要素の場合は次へ進みます
            if [ -z "$NET_ID" ]; then
                # 後続処理をスキップして次のIDへ進みます
                continue
            fi
            # ネットワーク名と接続コンテナ数をパイプ区切りで取得します
            INSPECT_OUT="$(docker network inspect --format '{{.Name}}|{{len .Containers}}' "$NET_ID")"
            # パイプ記号の前側をネットワーク名として抽出します
            NET_NAME="${INSPECT_OUT%|*}"
            # パイプ記号の後ろ側を接続コンテナ数として抽出します
            CONN_COUNT="${INSPECT_OUT##*|}"
            # 接続数が0かつDocker組み込みネットワーク以外のみ候補へ追加します
            if [ "$CONN_COUNT" = "0" ] && [ "$NET_NAME" != "bridge" ] && [ "$NET_NAME" != "host" ] && [ "$NET_NAME" != "none" ]; then
                # 対象件数を1加算します
                UNUSED_COUNT=$((UNUSED_COUNT + 1))
                # 初回要素か判定して改行区切り文字列へ連結します
                if [ -z "$UNUSED_NAMES" ]; then
                    # 最初のネットワーク名を格納します
                    UNUSED_NAMES="$NET_NAME"
                else
                    # 2件目以降のネットワーク名を改行付きで連結します
                    UNUSED_NAMES="${UNUSED_NAMES}
${NET_NAME}"
                fi
            fi
        done
        # ドライラン指定時は削除を実行せず候補一覧と件数のみ表示します
        if [ "$DRY_RUN" -eq 1 ]; then
            # ドライラン時の検出件数を標準出力へ表示します
            echo "Unused Compose default networks (dry-run): ${UNUSED_COUNT} found"
            # 対象ネットワークが1件以上ある場合のみ一覧を表示します
            if [ -n "$UNUSED_NAMES" ]; then
                # 候補ネットワーク名を1行ずつ列挙します
                printf '%s\n' "$UNUSED_NAMES" | while IFS= read -r U_NAME; do
                    # 候補ネットワーク名をインデント付きで表示します
                    echo "  - $U_NAME"
                done
            fi
            # 削除を実行せず正常終了します
            exit 0
        fi
        # 通常実行時の検出件数を標準出力へ表示します
        echo "Pruning unused Compose default networks: ${UNUSED_COUNT} found"
        # 対象ネットワークが1件以上ある場合のみ一覧を表示します
        if [ -n "$UNUSED_NAMES" ]; then
            # 削除対象ネットワーク名を1行ずつ列挙します
            printf '%s\n' "$UNUSED_NAMES" | while IFS= read -r U_NAME; do
                # 削除対象ネットワーク名をインデント付きで表示します
                echo "  - $U_NAME"
            done
        fi
        # ラベル限定で未使用のCompose既定ネットワークのみを強制削除します
        docker network prune -f --filter "label=com.docker.compose.network=default"
        # ネットワーク整理完了メッセージを表示します
        echo "✅ Unused Compose default networks pruned."
        ;;
    *)
        echo "Available commands:"
        echo "  ./dev.sh build            - Build Docker image"
        echo "  ./dev.sh up               - Start container in background"
        echo "  ./dev.sh down             - Stop container"
        echo "  ./dev.sh run <cmd>        - Run command in container"
        echo "  ./dev.sh npm <args>       - Run npm inside container"
        echo "  ./dev.sh marp <args>      - Run marp inside container"
        echo "  ./dev.sh daemon [args]    - Run 24H365D autonomous orchestrator daemon with host CLI agent"
        echo "  ./dev.sh gui-app          - Launch 24H365D Ops GUI in desktop app mode"
        echo "  ./dev.sh gui-restart      - Stop stale GUI server and relaunch desktop app"
        echo "  ./dev.sh gui-stop         - Gracefully stop the background GUI server"
        echo "  ./dev.sh install-shortcut - Create desktop shortcut icon for 24H365D Ops GUI"
        echo "  ./dev.sh unlock-worktrees - Release branch locks across worktrees for IDE checkout"
        # 未使用Compose既定ネットワーク整理サブコマンドのヘルプ行を表示します
        echo "  ./dev.sh prune-networks   - Prune unused Compose default networks (supports --dry-run)"
        ;;
esac
