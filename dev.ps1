<#
.SYNOPSIS
  Helper script to manage and run the Docker development container.
.DESCRIPTION
  Usage:
    .\dev.ps1 start            # Start container in background and verify readiness
    .\dev.ps1 stop             # Stop container
    .\dev.ps1 restart          # Restart container
    .\dev.ps1 status           # Check container status
    .\dev.ps1 run <command>    # Run command in container via exec
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0, Mandatory = $false)]
    [string]$Command = "start",

    [Parameter(Position = 1, ValueFromRemainingArguments = $true)]
    [string[]]$RemainingArgs
)

switch ($Command.ToLower()) {
    "start" {
        Write-Host "🚀 Starting dev container in background..." -ForegroundColor Cyan
        docker compose up -d
        Write-Host "✅ Container 'marp-slide-mcp-app' is running." -ForegroundColor Green
        Write-Host "👉 In Antigravity IDE: Press Ctrl+Shift+P -> 'Dev Containers: Attach to Running Container' -> select 'marp-slide-mcp-app'" -ForegroundColor Yellow
    }
    "up" {
        docker compose up -d
    }
    "stop" {
        Write-Host "🛑 Stopping dev container..." -ForegroundColor Yellow
        docker compose down
    }
    "down" {
        docker compose down
    }
    "restart" {
        docker compose restart
    }
    "status" {
        docker ps --filter "name=marp-slide-mcp-app"
    }
    "run" {
        docker compose exec -T app @RemainingArgs
    }
    "exec" {
        docker compose exec app @RemainingArgs
    }
    "daemon" {
        Write-Host "🤖 Starting 24H365D Autonomous Orchestrator Daemon (Host CLI Agent + Docker DoD Bridge)..." -ForegroundColor Cyan
        python scripts/autonomous_daemon.py @RemainingArgs
    }
    "gui-app" {
        # デスクトップアプリ風ワンクリックランチャーで監視GUIを起動します
        Write-Host "🖥️ Launching 24H365D Autonomous Ops GUI Desktop App..." -ForegroundColor Cyan
        # 起動スクリプトへ渡す名前付きパラメーター用ハッシュテーブルを初期化します
        $guiParams = @{}
        # 追加引数が指定されている場合のみオプションを解析します（$null スプラッティング防止）
        if ($null -ne $RemainingArgs -and $RemainingArgs.Count -gt 0) {
            # 引数配列を順番に走査します
            for ($i = 0; $i -lt $RemainingArgs.Count; $i++) {
                # 現在の引数を取得します
                $arg = $RemainingArgs[$i]
                # -Mode / --mode オプションを判定します
                if ($arg -match "^-{1,2}mode$") {
                    # 後続の値引数が存在するか確認します
                    if ($i + 1 -ge $RemainingArgs.Count) {
                        # 値欠落時はエラーを送出します
                        throw "Option '$arg' requires a value (<host|docker>)."
                    }
                    # インデックスを進めてモード値を取得します
                    $i++
                    # ハッシュテーブルへ Mode を登録します
                    $guiParams["Mode"] = $RemainingArgs[$i]
                } elseif ($arg -match "^-{1,2}host(-?address)?$") {
                    # 後続の値引数が存在するか確認します
                    if ($i + 1 -ge $RemainingArgs.Count) {
                        # 値欠落時はエラーを送出します
                        throw "Option '$arg' requires a value (<host-address>)."
                    }
                    # インデックスを進めてホストアドレス値を取得します
                    $i++
                    # ハッシュテーブルへ HostAddress を登録します
                    $guiParams["HostAddress"] = $RemainingArgs[$i]
                } elseif ($arg -match "^-{1,2}port$") {
                    # 後続の値引数が存在するか確認します
                    if ($i + 1 -ge $RemainingArgs.Count) {
                        # 値欠落時はエラーを送出します
                        throw "Option '$arg' requires a value (<port>)."
                    }
                    # インデックスを進めてポート番号を整数として取得します
                    $i++
                    # ハッシュテーブルへ Port を登録します
                    $guiParams["Port"] = [int]$RemainingArgs[$i]
                } elseif ($arg -match "^(host|docker)$") {
                    # 位置指定されたモード名を Mode として登録します
                    $guiParams["Mode"] = $arg.ToLower()
                } else {
                    # 未対応オプション時はサポート一覧を案内してエラー終了します
                    throw "Unsupported option for gui-app: '$arg'. Supported options: -Mode <host|docker>, -HostAddress <ip>, -Port <int>"
                }
            }
        }
        # パラメーターが指定された場合のみハッシュテーブルスプラッティングで起動します
        if ($guiParams.Count -gt 0) {
            # 名前付きパラメーターを転送してGUIランチャーを実行します
            & (Join-Path $PSScriptRoot "scripts\launch_gui_desktop.ps1") @guiParams
        } else {
            # 引数なしでGUIランチャーを実行します（$null 位置指定エラー回避）
            & (Join-Path $PSScriptRoot "scripts\launch_gui_desktop.ps1")
        }
    }
    "gui-restart" {
        # 稼働中の監視GUIサーバーを安全停止してから最新コードで再起動します
        Write-Host "🔄 Restarting 24H365D Autonomous Ops GUI Server & Desktop App..." -ForegroundColor Cyan
        # 再起動スイッチを有効化したパラメーターハッシュテーブルを初期化します
        $guiRestartParams = @{ Restart = $true }
        # 追加引数が指定されている場合のみオプションを解析します
        if ($null -ne $RemainingArgs -and $RemainingArgs.Count -gt 0) {
            # 引数配列を順番に走査します
            for ($i = 0; $i -lt $RemainingArgs.Count; $i++) {
                # 現在の引数を取得します
                $arg = $RemainingArgs[$i]
                # -Mode / --mode オプションを判定します
                if ($arg -match "^-{1,2}mode$") {
                    # 後続の値引数が存在するか確認します
                    if ($i + 1 -ge $RemainingArgs.Count) {
                        # 値欠落時はエラーを送出します
                        throw "Option '$arg' requires a value (<host|docker>)."
                    }
                    # インデックスを進めてモード値を取得します
                    $i++
                    # ハッシュテーブルへ Mode を登録します
                    $guiRestartParams["Mode"] = $RemainingArgs[$i]
                } elseif ($arg -match "^-{1,2}host(-?address)?$") {
                    # 後続の値引数が存在するか確認します
                    if ($i + 1 -ge $RemainingArgs.Count) {
                        # 値欠落時はエラーを送出します
                        throw "Option '$arg' requires a value (<host-address>)."
                    }
                    # インデックスを進めてホストアドレス値を取得します
                    $i++
                    # ハッシュテーブルへ HostAddress を登録します
                    $guiRestartParams["HostAddress"] = $RemainingArgs[$i]
                } elseif ($arg -match "^-{1,2}port$") {
                    # 後続の値引数が存在するか確認します
                    if ($i + 1 -ge $RemainingArgs.Count) {
                        # 値欠落時はエラーを送出します
                        throw "Option '$arg' requires a value (<port>)."
                    }
                    # インデックスを進めてポート番号を整数として取得します
                    $i++
                    # ハッシュテーブルへ Port を登録します
                    $guiRestartParams["Port"] = [int]$RemainingArgs[$i]
                } elseif ($arg -match "^(host|docker)$") {
                    # 位置指定されたモード名を Mode として登録します
                    $guiRestartParams["Mode"] = $arg.ToLower()
                } else {
                    # 未対応オプション時はサポート一覧を案内してエラー終了します
                    throw "Unsupported option for gui-restart: '$arg'. Supported options: -Mode <host|docker>, -HostAddress <ip>, -Port <int>"
                }
            }
        }
        # 再起動スイッチ付きでGUIランチャーを実行します
        & (Join-Path $PSScriptRoot "scripts\launch_gui_desktop.ps1") @guiRestartParams
    }
    "gui-stop" {
        # 常駐中の監視GUIサーバー本体を安全に停止します
        Write-Host "🛑 Stopping 24H365D Autonomous Ops GUI Server..." -ForegroundColor Yellow
        # Pythonランチャーへ渡す停止引数配列を初期化します
        $stopArgs = @((Join-Path $PSScriptRoot "scripts\gui_desktop_launcher.py"), "stop", "--repo-root", $PSScriptRoot)
        # 追加引数が指定されている場合のみオプションを転送します
        if ($null -ne $RemainingArgs -and $RemainingArgs.Count -gt 0) {
            # 引数配列を順番に走査します
            for ($i = 0; $i -lt $RemainingArgs.Count; $i++) {
                # 現在の引数を取得します
                $arg = $RemainingArgs[$i]
                # -Mode / --mode オプションを判定します
                if ($arg -match "^-{1,2}mode$") {
                    # 値欠落時はエラーを送出します
                    if ($i + 1 -ge $RemainingArgs.Count) { throw "Option '$arg' requires a value (<host|docker>)." }
                    # インデックスを進めてモード値を追加します
                    $i++; $stopArgs += @("--mode", $RemainingArgs[$i])
                } elseif ($arg -match "^-{1,2}host(-?address)?$") {
                    # 値欠落時はエラーを送出します
                    if ($i + 1 -ge $RemainingArgs.Count) { throw "Option '$arg' requires a value (<host-address>)." }
                    # インデックスを進めてホスト値を追加します
                    $i++; $stopArgs += @("--host", $RemainingArgs[$i])
                } elseif ($arg -match "^-{1,2}port$") {
                    # 値欠落時はエラーを送出します
                    if ($i + 1 -ge $RemainingArgs.Count) { throw "Option '$arg' requires a value (<port>)." }
                    # インデックスを進めてポート値を追加します
                    $i++; $stopArgs += @("--port", $RemainingArgs[$i])
                } elseif ($arg -match "^-{1,2}confirmed$") {
                    # 確認フラグを追加します
                    $stopArgs += "--confirmed"
                } elseif ($arg -match "^-{1,2}stop-daemon$") {
                    # デーモン先行停止フラグを追加します
                    $stopArgs += "--stop-daemon"
                } else {
                    # 未対応オプション時はエラー終了します
                    throw "Unsupported option for gui-stop: '$arg'. Supported options: -Mode <host|docker>, -HostAddress <ip>, -Port <int>, -Confirmed, -StopDaemon"
                }
            }
        }
        # UTF-8モードを有効化してPython停止CLIを実行します
        $env:PYTHONUTF8 = "1"
        # 標準入出力をUTF-8へ固定します
        $env:PYTHONIOENCODING = "utf-8"
        # ランチャーのstopサブコマンドを実行します
        python @stopArgs
        # 非ゼロ終了時は終了コードを伝搬します
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    "install-shortcut" {
        # デスクトップ上に監視GUIショートカットを作成します
        Write-Host "🔗 Installing 24H365D Autonomous Ops GUI Desktop Shortcut..." -ForegroundColor Cyan
        # ショートカット作成スクリプトへ渡す名前付きスイッチ用ハッシュテーブルを初期化します
        $shortcutParams = @{}
        # 追加引数が指定されている場合のみスイッチを解析します（$null スプラッティング防止）
        if ($null -ne $RemainingArgs -and $RemainingArgs.Count -gt 0) {
            # 引数配列を1件ずつ走査します
            foreach ($arg in $RemainingArgs) {
                # -Uninstall / --uninstall スイッチを判定します
                if ($arg -match "^-{1,2}uninstall$") {
                    # Uninstall スイッチを有効化します
                    $shortcutParams["Uninstall"] = $true
                } elseif ($arg -match "^-{1,2}dry-?run$") {
                    # DryRun スイッチを有効化します
                    $shortcutParams["DryRun"] = $true
                } else {
                    # 未対応オプション時はサポート一覧を案内してエラー終了します
                    throw "Unsupported option for install-shortcut: '$arg'. Supported options: -Uninstall, -DryRun"
                }
            }
        }
        # スイッチが指定された場合のみハッシュテーブルスプラッティングで呼び出します
        if ($shortcutParams.Count -gt 0) {
            # 名前付きスイッチを転送してショートカット作成スクリプトを実行します
            & (Join-Path $PSScriptRoot "scripts\install_desktop_shortcut.ps1") @shortcutParams
        } else {
            # 引数なしでショートカット作成スクリプトを実行します（$null 位置指定エラー回避）
            & (Join-Path $PSScriptRoot "scripts\install_desktop_shortcut.ps1")
        }
    }
    "unlock-worktrees" {
        Write-Host "🔓 Releasing branch locks on all secondary worktrees (detaching HEAD)..." -ForegroundColor Cyan
        $wtLines = git worktree list --porcelain
        $currentPath = ""
        $count = 0
        $isFirst = $true
        foreach ($line in $wtLines) {
            if ($line -match "^worktree (.+)$") {
                $currentPath = $matches[1]
                if ($isFirst) {
                    $isFirst = $false
                    continue
                }
                Write-Host "  -> Detaching HEAD in: $currentPath" -ForegroundColor Yellow
                git -C $currentPath checkout --detach --quiet
                $count++
            }
        }
        Write-Host "✅ $count worktree(s) detached. All branch locks are now released for Antigravity IDE." -ForegroundColor Green
    }
    "prune-networks" {
        # 未使用Compose既定ネットワーク整理のドライラン判定フラグを初期化します
        $isDryRun = $false
        # 追加引数が指定されている場合のみオプションを解析します
        if ($null -ne $RemainingArgs -and $RemainingArgs.Count -gt 0) {
            # 引数配列を順番に走査してオプションを検証します
            foreach ($arg in $RemainingArgs) {
                # -DryRun または --dry-run オプションか判定します
                if ($arg -match "^-{1,2}dry-?run$") {
                    # ドライランモードを有効化します
                    $isDryRun = $true
                } else {
                    # 未対応オプション時はサポート一覧を出力します
                    Write-Error "Unsupported option for prune-networks: '$arg'. Supported options: -DryRun, --dry-run"
                    # 非ゼロ終了コードで処理を中断します
                    exit 1
                }
            }
        }
        # Compose既定ネットワークラベルを持つネットワークID一覧を取得します
        $candidateIds = @(docker network ls -q --filter "label=com.docker.compose.network=default")
        # ネットワーク一覧取得の終了コードが非ゼロの場合はエラー伝搬します
        if ($LASTEXITCODE -ne 0) {
            # Dockerコマンドの終了コードで終了します
            exit $LASTEXITCODE
        }
        # 接続コンテナ0件の削除対象ネットワーク名リストを初期化します
        $unusedNames = @()
        # 取得した各ネットワークIDの接続コンテナ数を検査します
        foreach ($netId in $candidateIds) {
            # 空行や空白のみの要素はスキップします
            if ([string]::IsNullOrWhiteSpace($netId)) {
                # 次のネットワークIDへ進みます
                continue
            }
            # ネットワーク名と接続コンテナ数をパイプ区切りで取得します
            $inspectLine = docker network inspect --format "{{.Name}}|{{len .Containers}}" $netId.Trim()
            # 検査コマンド失敗時は終了コードをそのまま伝搬します
            if ($LASTEXITCODE -ne 0) {
                # Dockerコマンドの終了コードで終了します
                exit $LASTEXITCODE
            }
            # 返却行をパイプ記号で分割して名前と接続数を抽出します
            $parts = "$inspectLine".Trim().Split("|", 2)
            # 2要素に分解できた場合のみ判定対象とします
            if ($parts.Length -eq 2) {
                # ネットワーク名を取得します
                $netName = $parts[0].Trim()
                # 接続コンテナ数文字列を取得します
                $connCount = $parts[1].Trim()
                # 接続数が0かつDocker組み込みネットワーク以外のみ候補へ追加します
                if ($connCount -eq "0" -and @("bridge", "host", "none") -notcontains $netName) {
                    # 未使用の削除対象ネットワーク名を追加します
                    $unusedNames += $netName
                }
            }
        }
        # 対象ネットワークの件数を算出します
        $unusedCount = $unusedNames.Count
        # ドライラン指定時は削除せず候補一覧と件数のみ表示します
        if ($isDryRun) {
            # ドライラン時の検出件数を標準出力へ表示します
            Write-Host "Unused Compose default networks (dry-run): $unusedCount found" -ForegroundColor Cyan
            # 検出された各ネットワーク名を列挙します
            foreach ($uName in $unusedNames) {
                # 候補ネットワーク名を1行ずつ表示します
                Write-Host "  - $uName" -ForegroundColor Yellow
            }
            # 削除を実行せず正常終了します
            exit 0
        }
        # 通常実行時の検出件数を標準出力へ表示します
        Write-Host "Pruning unused Compose default networks: $unusedCount found" -ForegroundColor Cyan
        # 削除対象ネットワーク名を列挙します
        foreach ($uName in $unusedNames) {
            # 削除対象ネットワーク名を1行ずつ表示します
            Write-Host "  - $uName" -ForegroundColor Yellow
        }
        # ラベル限定で未使用のCompose既定ネットワークのみを強制削除します
        docker network prune -f --filter "label=com.docker.compose.network=default"
        # 削除コマンド失敗時は終了コードをそのまま伝搬します
        if ($LASTEXITCODE -ne 0) {
            # Dockerコマンドの終了コードで終了します
            exit $LASTEXITCODE
        }
        # ネットワーク整理完了メッセージを表示します
        Write-Host "✅ Unused Compose default networks pruned." -ForegroundColor Green
    }
    default {
        Write-Host "Available commands:" -ForegroundColor Green
        Write-Host "  .\dev.ps1 start            - Start container in background"
        Write-Host "  .\dev.ps1 stop             - Stop container"
        Write-Host "  .\dev.ps1 status           - Check container status"
        Write-Host "  .\dev.ps1 run <cmd>        - Run command inside container"
        Write-Host "  .\dev.ps1 daemon [args]    - Run 24H365D autonomous orchestrator daemon with host CLI agent"
        Write-Host "  .\dev.ps1 gui-app          - Launch 24H365D Ops GUI in desktop app mode"
        Write-Host "  .\dev.ps1 gui-restart      - Stop stale GUI server and relaunch desktop app"
        Write-Host "  .\dev.ps1 gui-stop         - Gracefully stop the background GUI server"
        Write-Host "  .\dev.ps1 install-shortcut - Create desktop shortcut icon for 24H365D Ops GUI"
        Write-Host "  .\dev.ps1 unlock-worktrees - Release branch locks across worktrees for IDE checkout"
        # 未使用Compose既定ネットワーク整理サブコマンドのヘルプ行を表示します
        Write-Host "  .\dev.ps1 prune-networks   - Prune unused Compose default networks (supports -DryRun / --dry-run)"
    }
}
