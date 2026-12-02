<#
.SYNOPSIS
  Windows デスクトップ上へ 24H365D 自律開発監視GUI ショートカットを作成・削除するスクリプト
#>
[CmdletBinding()]
param(
    # 配置済みデスクトップショートカットを削除するフラグです
    [switch]$Uninstall,

    # 実ファイルを作成せず作成先と設定内容のみを確認するフラグです
    [switch]$DryRun
)

# エラー時に処理を停止します
$ErrorActionPreference = "Stop"

# リポジトリルートパスをスクリプト位置から解決します
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

# ユーザーのデスクトップディレクトリパスを取得します
$DesktopDir = [Environment]::GetFolderPath("Desktop")

# ショートカットファイル名を定義します
$ShortcutName = "24H365D 自律開発コックピット.lnk"

# ショートカット出力先フルパスを組み立てます
$ShortcutPath = Join-Path $DesktopDir $ShortcutName

# アンインストール指定時は既存ショートカットを削除して終了します
if ($Uninstall) {
    # ショートカットが存在する場合のみ削除します
    if (Test-Path $ShortcutPath) {
        # ドライラン時はログのみ表示します
        if ($DryRun) {
            # 削除予定通知を出力します
            Write-Host "[DryRun] 削除対象ショートカット: $ShortcutName" -ForegroundColor Yellow
        } else {
            # ショートカットファイルを削除します
            Remove-Item -Path $ShortcutPath -Force
            # 削除完了メッセージを表示します
            Write-Host "✅ デスクトップショートカットを削除しました: $ShortcutName" -ForegroundColor Green
        }
    } else {
        # 既に存在しない旨を案内します
        Write-Host "ℹ️ 削除対象のショートカットは存在しませんでした。" -ForegroundColor Cyan
    }
    # 正常終了します
    exit 0
}

# 起動ターゲット（wscript.exe）と引数（サイレントVBSランチャー）を定義します
$LauncherVbs = Join-Path $RepoRoot "scripts\launch_gui_desktop.vbs"
# カスタムアイコンファイルパスを定義します
$IconPath = Join-Path $RepoRoot "gui\icons\app-icon.ico"

# ドライラン時は実ファイルを作らず確認メッセージを出力して終了します
if ($DryRun) {
    # 作成予定サマリーを表示します
    Write-Host "[DryRun] ショートカット名: $ShortcutName | アイコン: gui/icons/app-icon.ico" -ForegroundColor Cyan
    # 正常終了します
    exit 0
}

# WScript.Shell COMオブジェクト経由で .lnk ショートカットを作成します
$WshShell = New-Object -ComObject WScript.Shell
# ショートカットオブジェクトを生成します
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
# 実行プログラムを wscript.exe に設定します
$Shortcut.TargetPath = "wscript.exe"
# サイレントVBSランチャーのパスを引数に設定します
$Shortcut.Arguments = "`"$LauncherVbs`""
# 作業ディレクトリをリポジトリルートに設定します
$Shortcut.WorkingDirectory = $RepoRoot
# 説明文を設定します
$Shortcut.Description = "24時間365日自律開発監視GUIコックピットを起動します"
# カスタムアイコンが存在する場合は設定します
if (Test-Path $IconPath) {
    # アイコンパスを設定します
    $Shortcut.IconLocation = $IconPath
}
# ショートカットファイルを保存します
$Shortcut.Save()

# 完了メッセージを出力します
Write-Host "✅ デスクトップに「$ShortcutName」を作成しました。" -ForegroundColor Green
Write-Host "👉 デスクトップアイコンをダブルクリックするだけで監視GUIが起動します。" -ForegroundColor Yellow
