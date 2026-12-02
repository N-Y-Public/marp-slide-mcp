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
    default {
        Write-Host "Available commands:" -ForegroundColor Green
        Write-Host "  .\dev.ps1 start            - Start container in background"
        Write-Host "  .\dev.ps1 stop             - Stop container"
        Write-Host "  .\dev.ps1 status           - Check container status"
        Write-Host "  .\dev.ps1 run <cmd>        - Run command inside container"
        Write-Host "  .\dev.ps1 daemon [args]    - Run 24H365D autonomous orchestrator daemon with host CLI agent"
        Write-Host "  .\dev.ps1 gui-app          - Launch 24H365D Ops GUI in desktop app mode"
        Write-Host "  .\dev.ps1 install-shortcut - Create desktop shortcut icon for 24H365D Ops GUI"
        Write-Host "  .\dev.ps1 unlock-worktrees - Release branch locks across worktrees for IDE checkout"
    }
}
