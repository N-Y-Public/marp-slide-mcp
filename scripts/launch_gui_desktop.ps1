<#
.SYNOPSIS
  24H365D 自律開発監視GUI デスクトップアプリ風ワンクリック起動スクリプト
.DESCRIPTION
  GUIサーバーが未起動ならバックグラウンド起動してヘルスチェック待機し、
  Chrome/Edge の --app モード（未導入時は既定ブラウザ）で監視GUIを開きます。
#>
[CmdletBinding()]
param(
    # 起動モード（既定: host ハイブリッド / docker: コンテナ起動）
    [ValidateSet("host", "docker")]
    [string]$Mode = "host",

    # GUIサーバーホストアドレス（未指定時はautonomous_config.jsonのgui_server.host正本を参照）
    [string]$HostAddress = "",

    # GUIサーバーポート番号（0は未指定扱いとしautonomous_config.jsonのgui_server.port正本を参照）
    [int]$Port = 0,

    # 稼働中GUIサーバーを安全停止してから再起動するスイッチ
    [switch]$Restart
)

# エラー発生時にダイアログ表示するため停止動作を設定します
$ErrorActionPreference = "Stop"

# スクリプト自身の配置場所からリポジトリルートを解決します
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

# ランチャースクリプトの相対パスを結合します
$LauncherPy = Join-Path $RepoRoot "scripts\gui_desktop_launcher.py"

# 起動処理を実行し失敗時はGUIダイアログで通知します
try {
    # PythonサブプロセスのUTF-8出力を強制しCP932環境での文字コード例外を防止します
    $env:PYTHONUTF8 = "1"
    # 標準入出力のエンコーディングをUTF-8に固定します
    $env:PYTHONIOENCODING = "utf-8"

    # 利用するPython実行ファイルパスを初期化します
    $PythonExe = ""
    # Pythonランチャーへ渡す前置引数配列を初期化します
    $PythonPrefixArgs = @()

    # まず PATH 上の python コマンドを検索します
    $pyCmd = Get-Command python -ErrorAction SilentlyContinue
    # Microsoft Store の WindowsApps スタブ以外で実在すれば採用します
    if ($null -ne $pyCmd -and $pyCmd.Source -and ($pyCmd.Source -notlike "*\WindowsApps\python*.exe")) {
        # 検出された python 実行パスを設定します
        $PythonExe = $pyCmd.Source
    } else {
        # python が見つからない場合は Windows Python Launcher (py -3) を検索します
        $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
        # py コマンドが実在すれば Python 3 指定で採用します
        if ($null -ne $pyLauncher -and $pyLauncher.Source) {
            # py 実行パスを設定します
            $PythonExe = $pyLauncher.Source
            # Python 3 指定オプションを設定します
            $PythonPrefixArgs = @("-3")
        } else {
            # さらに python3 コマンドを検索します
            $py3Cmd = Get-Command python3 -ErrorAction SilentlyContinue
            # WindowsApps スタブ以外の python3 が見つかれば採用します
            if ($null -ne $py3Cmd -and $py3Cmd.Source -and ($py3Cmd.Source -notlike "*\WindowsApps\python*.exe")) {
                # python3 実行パスを設定します
                $PythonExe = $py3Cmd.Source
            }
        }
    }

    # 有効な Python 3 実行環境が見つからない場合は明示エラーを送出します
    if ([string]::IsNullOrWhiteSpace($PythonExe)) {
        # 導入案内付きエラーメッセージを送出します
        throw "Python 3 実行環境（python / py -3 / python3）が見つかりませんでした（WindowsApps スタブ除外）。"
    }

    # 外部プロセス実行中のエラー動作退避用変数を準備します
    $prevErrorAction = $ErrorActionPreference
    # 標準出力・エラー出力文字列を初期化します
    $cmdOutput = ""
    # サブプロセス終了コードを失敗値で初期化します
    $exitCode = 1
    # 外部コマンドの標準エラー出力で即時中断せず終了コードと出力を捕捉します
    $ErrorActionPreference = "Continue"
    try {
        # ランチャーへ渡す共通引数配列を構築します（ホスト・ポートは明示指定時のみ渡し未指定時は正本設定を参照）
        $launcherArgs = @($LauncherPy, "launch", "--repo-root", $RepoRoot, "--mode", $Mode)
        # ホストアドレスが明示指定された場合のみ --host オプションを付与します
        if (-not [string]::IsNullOrWhiteSpace($HostAddress)) {
            # --host オプションを追加します
            $launcherArgs += @("--host", $HostAddress)
        }
        # ポート番号が明示指定された場合のみ --port オプションを付与します
        if ($Port -gt 0) {
            # --port オプションを追加します
            $launcherArgs += @("--port", $Port)
        }
        # 再起動スイッチ指定時は --restart オプションを付与します
        if ($Restart) {
            # --restart オプションを追加します
            $launcherArgs += "--restart"
        }
        # 前置引数の有無に応じてスプラッティング空配列問題を回避しながらランチャーを実行します
        if ($PythonPrefixArgs.Count -gt 0) {
            # 前置引数（-3 等）付きで Python ランチャーを実行し出力を捕捉します
            $cmdOutput = (& $PythonExe @PythonPrefixArgs @launcherArgs 2>&1 | Out-String).Trim()
        } else {
            # 単一バイナリで Python ランチャーを実行し出力を捕捉します
            $cmdOutput = (& $PythonExe @launcherArgs 2>&1 | Out-String).Trim()
        }
        # 終了コードを直ちに退避します
        $exitCode = $LASTEXITCODE
    }
    finally {
        # 元のエラー停止設定を必ず復元します
        $ErrorActionPreference = $prevErrorAction
    }

    # 終了コードが非ゼロの場合は捕捉した詳細エラー出力を添えて例外を送出します
    if ($exitCode -ne 0) {
        # 詳細出力がある場合はダイアログ表示用に連結します
        if ([string]::IsNullOrWhiteSpace($cmdOutput)) {
            # 終了コードのみを含むエラーを送出します
            throw "GUIランチャーが終了コード $exitCode で終了しました。"
        } else {
            # 実エラー出力を含むエラーを送出します
            throw "GUIランチャーが終了コード $exitCode で終了しました。`n$cmdOutput"
        }
    }
}
catch {
    # Windows Forms ダイアログまたはWScriptポップアップでエラーを通知します
    $ErrMsg = "24H365D 監視GUIの起動に失敗しました。`nPython 3 が導入されているか確認してください。`n詳細: $($_.Exception.Message)"
    # WScript.Shell でメッセージダイアログを表示します
    $WshShell = New-Object -ComObject WScript.Shell
    # 警告アイコン付きダイアログ（10秒自動クローズなし）を表示します
    $null = $WshShell.Popup($ErrMsg, 0, "24H365D 自律開発コックピット", 16)
    # 異常終了コード1で終了します
    exit 1
}
