<#
.SYNOPSIS
  24H365D 自律開発監視GUI 極薄クライアントランチャー（PBI-094 / 案A-Unified）
.DESCRIPTION
  ローカルWSL2またはOCI（Tailscale URL）上の marp-gui.service に対し
  /healthz 疎通を確認し、Chrome/Edge の --app モード（未導入時は既定ブラウザ）で開きます。
  裏プロセス起動や自己再起動は systemd 側へ一元化し、本スクリプトは URL 起動のみを行います。
#>
[CmdletBinding()]
param(
    # 接続先GUIサーバーURL（未指定時は autonomous_config.json の gui_server.port を参照します）
    [string]$Url = ""
)

# エラー時に即時停止して分かりやすいエラーを表示します
$ErrorActionPreference = "Stop"

# 接続先URLが未指定の場合は単一設定SSOTからポート番号を解決します
if ([string]::IsNullOrWhiteSpace($Url)) {
    # 設定ファイルの相対位置を解決します
    $ConfigPath = Join-Path $PSScriptRoot "autonomous_config.json"
    # 既定ポート変数を初期化します
    $GuiPort = $null
    # 設定ファイルが存在すればgui_server.portを読み取ります
    if (Test-Path $ConfigPath) {
        # JSONを読み込みます
        $Cfg = Get-Content -Path $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
        # gui_server.portを取得します
        $GuiPort = $Cfg.gui_server.port
    }
    # ポート番号を解決できない場合は明示エラーで停止します
    if (-not $GuiPort) {
        # ポート解決失敗を通知します
        throw "接続先URL (-Url) を指定するか、scripts/autonomous_config.json の gui_server.port を設定してください。"
    }
    # ループバック接続先URLを組み立てます
    $Url = "http://127.0.0.1:$GuiPort"
}

# 接続先URLのスキームがhttpまたはhttpsであることを検査します
if ($Url -notmatch "^https?://") {
    # 不正なURLスキームを拒否します
    throw "接続先URLは http:// または https:// で指定してください: $Url"
}

# 末尾スラッシュを正規化します
$BaseUrl = $Url.TrimEnd("/")
# ヘルスチェック対象URLを組み立てます
$HealthUrl = "$BaseUrl/healthz"

# 対象GUIサーバーの生存確認を実施します
try {
    # タイムアウト5秒でGET /healthzを確認します
    $resp = Invoke-WebRequest -Uri $HealthUrl -TimeoutSec 5 -UseBasicParsing
    # HTTP 200以外は異常として中断します
    if ($resp.StatusCode -ne 200) {
        # 非200応答をエラー通知します
        throw "ヘルスチェック応答が異常です (HTTP $($resp.StatusCode)): $HealthUrl"
    }
} catch {
    # systemdサービス起動案内を添えて中断します
    throw "GUIサーバーへ接続できませんでした ($HealthUrl)。WSL2またはOCI上で 'sudo systemctl start marp-gui' を確認してください。"
}

# ChromeまたはEdgeの実行ファイル候補を順に探索します
$BrowserCandidates = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "$env:ProgramFiles(x86)\Google\Chrome\Application\chrome.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles(x86)\Microsoft\Edge\Application\msedge.exe"
)
# 最初に見つかった実在ブラウザパスを採用します
$BrowserExe = $BrowserCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1

# アプリモード起動に対応したブラウザが見つかれば --app で開きます
if ($BrowserExe) {
    # 単独アプリウィンドウとしてGUIを開きます
    Start-Process -FilePath $BrowserExe -ArgumentList "--app=$BaseUrl" | Out-Null
} else {
    # 見つからない場合はOS既定ブラウザで開きます
    Start-Process $BaseUrl | Out-Null
}
