#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-008
"""デスクトップアプリ風ワンクリックGUI起動ランチャー・ショートカット導入モジュール (PRG-AUT-008)。

機能概要:
  1. FN-AUT-093 checkGuiServerHealth: /healthz エンドポイントによるGUIサーバー疎通確認
  2. FN-AUT-094 ensureGuiServerRunning: 未起動時自動起動・最大30秒待機・既起動時二重起動抑止
  3. FN-AUT-095 detectAppModeBrowser: Chrome/Edge --app モード検出と既定ブラウザフォールバック
  4. FN-AUT-096 launchGuiDesktopApp: サーバー確保からアプリウィンドウ表示までの統合起動
  5. FN-AUT-097 buildShortcutDefinition: Windows/macOS/Linux向けデスクトップショートカット定義生成
  6. FN-AUT-098 guiDesktopLauncherMain: CLIエントリポイント（launch / health / install-shortcut）
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# JSON入出力モジュールをインポートします
import json
# OS環境変数・パス情報モジュールをインポートします
import os
# OSプラットフォーム判定モジュールをインポートします
import platform
# 実行バイナリ検索用モジュールをインポートします
import shutil
# サブプロセス起動モジュールをインポートします
import subprocess
# システム終了コード・インタプリタ解決モジュールをインポートします
import sys
# 待機処理用タイムモジュールをインポートします
import time
# HTTPヘルスチェックリクエスト用モジュールをインポートします
import urllib.request
# 既定ブラウザフォールバック起動用モジュールをインポートします
import webbrowser
# ファイルパス操作用Pathクラスをインポートします
from pathlib import Path
# 型ヒント定義用のコレクション型をインポートします
from typing import Any, Callable, Dict, List, Optional


# @spec FN-AUT-093 INT-AUT-093 checkGuiServerHealth
# 指定ホスト・ポートの /healthz を照会してGUIサーバーの応答可否を判定する関数です
def check_gui_server_health(
    host: str = "127.0.0.1",
    port: int = 8787,
    timeout_sec: float = 1.5,
    urlopen_fn: Optional[Callable[..., Any]] = None,
) -> bool:
    # ヘルスチェック対象URLを構築します
    health_url = f"http://{host}:{int(port)}/healthz"
    # GETリクエストオブジェクトを生成します
    req = urllib.request.Request(health_url, method="GET")
    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 接続失敗やタイムアウト時は例外を出さずFalseを返却します
    try:
        # ヘルスチェックエンドポイントへ問い合わせます
        with opener(req, timeout=timeout_sec) as resp:
            # ステータス200以外なら未準備とみなします
            if getattr(resp, "status", 200) != 200:
                # Falseを返却します
                return False
            # JSONレスポンスをデコードして状態値を確認します
            payload = json.loads(resp.read().decode("utf-8"))
            # status が ok であるかを返却します
            return isinstance(payload, dict) and payload.get("status") == "ok"
    except Exception:
        # 未起動または接続不能のためFalseを返却します
        return False


# @spec FN-AUT-094 INT-AUT-094 ensureGuiServerRunning
# GUIサーバーが未起動なら起動して待機し、既起動なら二重起動せず接続情報を返す関数です
def ensure_gui_server_running(
    repo_root: Path,
    host: str = "127.0.0.1",
    port: int = 8787,
    mode: str = "host",
    timeout_seconds: float = 30.0,
    health_fn: Optional[Callable[[str, int], bool]] = None,
    popen_fn: Optional[Callable[..., Any]] = None,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> Dict[str, Any]:
    # リポジトリルートを正規化します
    resolved_root = repo_root.resolve()
    # 対象GUI URLを構築します
    target_url = f"http://{host}:{int(port)}/"
    # ヘルスチェック関数を決定します
    checker = health_fn or (lambda h, p: check_gui_server_health(host=h, port=p))
    # スリープ関数を決定します
    sleeper = sleep_fn or time.sleep

    # 既にGUIサーバーが稼働している場合は二重起動せず即座に接続情報を返却します
    if checker(host, int(port)):
        # 既起動結果を返却します
        return {
            "url": target_url,
            "mode": mode,
            "already_running": True,
            "started_new_server": False,
            "ready": True,
        }

    # 起動モードに応じたサブプロセス引数と環境変数を構築します
    sub_env = dict(os.environ)
    # 共通のPopenオプション辞書を初期化します
    popen_kwargs: Dict[str, Any] = {
        "cwd": str(resolved_root),
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "shell": False,
        "env": sub_env,
    }
    # Windows環境ではコンソールウィンドウを表示せず独立グループで起動します
    if os.name == "nt":
        # 新規プロセスグループおよびウィンドウ非表示フラグを設定します
        popen_kwargs["creationflags"] = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        )
    else:
        # POSIX環境では呼び出し元端末からセッション分離します
        popen_kwargs["start_new_session"] = True

    # 起動モードに応じてコマンドを組み立てます
    if mode == "docker":
        # Docker Compose の autonomous-gui サービスをバックグラウンド起動します
        cmd_args = ["docker", "compose", "up", "-d", "autonomous-gui"]
    elif mode == "host":
        # ハイブリッドホスト起動（ASM-006 案1）環境変数を付与します
        sub_env["AUTONOMOUS_HOST_HYBRID_BRIDGE"] = "1"
        # UTF-8入出力を強制します
        sub_env["PYTHONIOENCODING"] = "utf-8"
        # Python UTF-8モードを有効化します
        sub_env["PYTHONUTF8"] = "1"
        # ホストPythonでGUIサーバーを直接起動する引数リストを構築します
        cmd_args = [
            sys.executable,
            str(resolved_root / "scripts" / "autonomous_gui_server.py"),
            "--repo-root",
            str(resolved_root),
            "--host",
            str(host),
            "--port",
            str(int(port)),
        ]
    else:
        # 不明な起動モードは入力検証エラーとして拒否します
        raise ValueError(f"[ERR-VAL-006] 未対応のGUI起動モードです: {mode}")

    # サブプロセスを起動します
    spawner = popen_fn or subprocess.Popen
    # GUIサーバーまたはDockerサービスを起動します
    spawner(cmd_args, **popen_kwargs)

    # 最大 timeout_seconds 秒間ヘルスチェック通過を待機します
    deadline = time.monotonic() + max(0.5, float(timeout_seconds))
    # 準備完了になるまで0.5秒間隔でポーリングします
    while True:
        # ヘルスチェックに合格した場合は成功結果を返却します
        if checker(host, int(port)):
            # 起動成功レスポンスを返却します
            return {
                "url": target_url,
                "mode": mode,
                "already_running": False,
                "started_new_server": True,
                "ready": True,
            }
        # タイムアウト超過時はエラーを送出します
        if time.monotonic() >= deadline:
            # 起動タイムアウトエラーを送出します
            raise RuntimeError(f"[ERR-ENV-004] GUIサーバーが {timeout_seconds} 秒以内に起動しませんでした: {target_url}")
        # 次の確認まで待機します
        sleeper(0.5)


# @spec FN-AUT-095 INT-AUT-095 detectAppModeBrowser
# OS上のChromeまたはEdgeを探索して --app モード起動コマンドを構築する関数です
def detect_app_mode_browser(
    url: str,
    platform_name: Optional[str] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    exists_fn: Optional[Callable[[str], bool]] = None,
) -> Dict[str, Any]:
    # 対象OS名を小文字で正規化します
    plat = (platform_name or platform.system()).lower()
    # バイナリ検索関数を決定します
    finder = which_fn or shutil.which
    # ファイル存在確認関数を決定します
    exists_checker = exists_fn or (lambda p: Path(p).is_file())

    # 候補リストを（ブラウザ種別, バイナリパス候補一覧）として構築します
    candidates: List[tuple] = []
    # Windows環境向けの探索候補を追加します
    if plat.startswith("win"):
        # 環境変数から標準インストールディレクトリを取得します
        prog_files = os.environ.get("ProgramFiles", "")
        # x86プログラムディレクトリを取得します
        prog_x86 = os.environ.get("ProgramFiles(x86)", "")
        # ユーザーローカルアプリディレクトリを取得します
        local_app = os.environ.get("LOCALAPPDATA", "")
        # Chrome候補パスを組み立てます
        chrome_paths = [
            p
            for p in (
                str(Path(prog_files) / "Google" / "Chrome" / "Application" / "chrome.exe") if prog_files else "",
                str(Path(prog_x86) / "Google" / "Chrome" / "Application" / "chrome.exe") if prog_x86 else "",
                str(Path(local_app) / "Google" / "Chrome" / "Application" / "chrome.exe") if local_app else "",
            )
            if p
        ]
        # Edge候補パスを組み立てます
        edge_paths = [
            p
            for p in (
                str(Path(prog_files) / "Microsoft" / "Edge" / "Application" / "msedge.exe") if prog_files else "",
                str(Path(prog_x86) / "Microsoft" / "Edge" / "Application" / "msedge.exe") if prog_x86 else "",
            )
            if p
        ]
        # PATH上の候補も追加します
        candidates.append(("chrome", chrome_paths + ["chrome.exe", "chrome"]))
        candidates.append(("edge", edge_paths + ["msedge.exe", "msedge"]))
    # macOS環境向けの探索候補を追加します
    elif plat.startswith("darwin") or plat == "mac":
        # macOS標準アプリケーションバンドルパスを登録します
        candidates.append(
            (
                "chrome",
                [
                    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                    "google-chrome",
                ],
            )
        )
        candidates.append(
            (
                "edge",
                [
                    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                    "microsoft-edge",
                ],
            )
        )
    # Linuxその他POSIX環境向けの探索候補を追加します
    else:
        # PATH上のChromium系ブラウザを探索します
        candidates.append(("chrome", ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]))
        candidates.append(("edge", ["microsoft-edge", "microsoft-edge-stable"]))

    # 候補を優先順に走査して実在するブラウザを採用します
    for browser_kind, path_list in candidates:
        # 各パス候補を確認します
        for cand in path_list:
            # パス区切り文字を含む場合は実ファイル存在を確認します
            if os.sep in cand or "/" in cand or "\\" in cand:
                # 実在すればアプリモードコマンドを返却します
                if exists_checker(cand):
                    # アプリモードコマンド定義を返却します
                    return {
                        "browser": browser_kind,
                        "app_mode": True,
                        "command": [cand, f"--app={url}"],
                        "fallback": None,
                    }
            else:
                # コマンド名の場合はPATH検索します
                resolved = finder(cand)
                # 見つかった場合はアプリモードコマンドを返却します
                if resolved:
                    # アプリモードコマンド定義を返却します
                    return {
                        "browser": browser_kind,
                        "app_mode": True,
                        "command": [resolved, f"--app={url}"],
                        "fallback": None,
                    }

    # Chrome/Edgeが未導入の場合は既定ブラウザフォールバックを返却します
    return {
        "browser": "default",
        "app_mode": False,
        "command": None,
        "fallback": "default_browser",
    }


# @spec FN-AUT-096 INT-AUT-096 launchGuiDesktopApp
# サーバー確保とアプリモードブラウザ起動を一括実行する関数です
def launch_gui_desktop_app(
    repo_root: Path,
    host: str = "127.0.0.1",
    port: int = 8787,
    mode: str = "host",
    timeout_seconds: float = 30.0,
    health_fn: Optional[Callable[[str, int], bool]] = None,
    popen_fn: Optional[Callable[..., Any]] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    exists_fn: Optional[Callable[[str], bool]] = None,
    open_browser_fn: Optional[Callable[[str], bool]] = None,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> Dict[str, Any]:
    # 1. GUIサーバーの起動を確保しヘルスチェック通過を待ちます
    server_res = ensure_gui_server_running(
        repo_root=repo_root,
        host=host,
        port=port,
        mode=mode,
        timeout_seconds=timeout_seconds,
        health_fn=health_fn,
        popen_fn=popen_fn,
        sleep_fn=sleep_fn,
    )
    # 接続対象URLを取得します
    target_url = str(server_res["url"])

    # 2. アプリモード対応ブラウザを検出します
    browser_info = detect_app_mode_browser(
        url=target_url,
        which_fn=which_fn,
        exists_fn=exists_fn,
    )

    # 3. 検出結果に応じてアプリウィンドウまたは既定ブラウザを起動します
    if browser_info["app_mode"] and browser_info["command"]:
        # サブプロセスでChrome/Edgeの独立アプリウィンドウを開きます
        spawner = popen_fn or subprocess.Popen
        # 起動時オプションを構築します
        b_kwargs: Dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "shell": False,
        }
        # POSIX環境では端末分離します
        if os.name != "nt":
            # 新セッションで起動します
            b_kwargs["start_new_session"] = True
        # アプリモードウィンドウを起動します
        spawner(list(browser_info["command"]), **b_kwargs)
    else:
        # 既定ブラウザフォールバックでURLを開きます
        opener = open_browser_fn or webbrowser.open
        # ブラウザを開きます
        opener(target_url)

    # 統合起動結果を返却します
    return {
        "url": target_url,
        "mode": mode,
        "already_running": server_res["already_running"],
        "started_new_server": server_res["started_new_server"],
        "browser": browser_info["browser"],
        "app_mode": browser_info["app_mode"],
    }


# @spec FN-AUT-097 INT-AUT-097 buildShortcutDefinition
# OS別のデスクトップショートカット定義を生成する関数です
def build_shortcut_definition(
    repo_root: Path,
    platform_name: Optional[str] = None,
    app_name: str = "24H365D 自律開発コックピット",
) -> Dict[str, Any]:
    # 対象OS名を小文字で正規化します
    plat = (platform_name or platform.system()).lower()
    # リポジトリ相対パスでランチャーとアイコンを参照します
    rel_icon_ico = "gui/icons/app-icon.ico"
    # SVGアイコン相対パスです
    rel_icon_svg = "gui/icons/app-icon.svg"
    # 相対パス表記のリポジトリ参照です
    resolved_root = repo_root.resolve()

    # Windows向け .lnk ショートカット定義を生成します
    if plat.startswith("win"):
        # ショートカットファイル名とサイレントVBS相対パスを返却します
        return {
            "platform": "windows",
            "filename": f"{app_name}.lnk",
            "launcher_rel_path": "scripts/launch_gui_desktop.vbs",
            "icon_rel_path": rel_icon_ico,
            "working_dir_rel": ".",
            "description": "24時間365日自律開発監視GUIコックピットを起動します",
        }
    # macOS向け .command スクリプト定義を生成します
    if plat.startswith("darwin") or plat == "mac":
        # ダブルクリック起動用シェルスクリプト本文を組み立てます
        cmd_content = (
            "#!/usr/bin/env bash\n"
            f"# {app_name} 起動ランチャー\n"
            f"cd \"{resolved_root}\" || exit 1\n"
            "exec bash \"./scripts/launch_gui_desktop.sh\" \"$@\"\n"
        )
        # macOS向け定義を返却します
        return {
            "platform": "macos",
            "filename": "24H365D-GUI-Cockpit.command",
            "launcher_rel_path": "scripts/launch_gui_desktop.sh",
            "icon_rel_path": rel_icon_svg,
            "content": cmd_content,
        }
    # Linux向け .desktop エントリ定義を生成します
    if plat.startswith("linux"):
        # XDG Desktop Entry本文を組み立てます
        desktop_content = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Version=1.0\n"
            f"Name={app_name}\n"
            "Comment=24時間365日自律開発監視GUIコックピットを起動します\n"
            f"Exec=bash \"{resolved_root}/scripts/launch_gui_desktop.sh\"\n"
            f"Icon={resolved_root}/{rel_icon_svg}\n"
            f"Path={resolved_root}\n"
            "Terminal=false\n"
            "Categories=Development;\n"
        )
        # Linux向け定義を返却します
        return {
            "platform": "linux",
            "filename": "marp-slide-mcp-autonomous-gui.desktop",
            "launcher_rel_path": "scripts/launch_gui_desktop.sh",
            "icon_rel_path": rel_icon_svg,
            "content": desktop_content,
        }

    # 非対応プラットフォームの場合はエラーを送出します
    raise ValueError(f"[ERR-VAL-006] 非対応のプラットフォームです: {plat}")


# @spec FN-AUT-098 INT-AUT-098 guiDesktopLauncherMain
# デスクトップランチャーCLIのエントリポイント関数です
def main(argv: Optional[List[str]] = None) -> int:
    # 引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="24H365D運用監視GUIデスクトップアプリ風起動ランチャー")
    # サブコマンドパーサーを追加します
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. launch サブコマンドを定義します
    p_launch = subparsers.add_parser("launch", help="GUIサーバーを確保してアプリウィンドウで開きます")
    # リポジトリルート引数です
    p_launch.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # ホスト引数です
    p_launch.add_argument("--host", type=str, default="127.0.0.1", help="GUIサーバーホスト")
    # ポート引数です
    p_launch.add_argument("--port", type=int, default=8787, help="GUIサーバーポート")
    # 起動モード引数です
    p_launch.add_argument("--mode", type=str, choices=["host", "docker"], default="host", help="起動モード (host | docker)")
    # 待機タイムアウト秒数引数です
    p_launch.add_argument("--timeout", type=float, default=30.0, help="ヘルスチェック待機秒数")

    # 2. health サブコマンドを定義します
    p_health = subparsers.add_parser("health", help="GUIサーバーの稼働状態を確認します")
    # ホスト引数です
    p_health.add_argument("--host", type=str, default="127.0.0.1", help="GUIサーバーホスト")
    # ポート引数です
    p_health.add_argument("--port", type=int, default=8787, help="GUIサーバーポート")

    # 3. install-shortcut サブコマンドを定義します
    p_sc = subparsers.add_parser("install-shortcut", help="デスクトップショートカットを生成・出力します")
    # リポジトリルート引数です
    p_sc.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # 出力先ディレクトリ引数です（省略時はOSデスクトップ）
    p_sc.add_argument("--desktop-dir", type=Path, default=None, help="出力先デスクトップディレクトリ")
    # ドライランフラグです
    p_sc.add_argument("--dry-run", action="store_true", help="実ファイルを書き込まず定義のみ出力します")

    # 引数を解析します
    args = parser.parse_args(argv)

    # launch コマンドを実行します
    if args.command == "launch":
        # 起動処理を実行しエラー時は終了コード1を返します
        try:
            # アプリモード起動を実行します
            res = launch_gui_desktop_app(
                repo_root=args.repo_root.resolve(),
                host=args.host,
                port=args.port,
                mode=args.mode,
                timeout_seconds=args.timeout,
            )
            # 起動結果をJSON出力します
            print(json.dumps(res, ensure_ascii=False, indent=2))
            # 正常終了コード0を返却します
            return 0
        except Exception as exc:
            # エラー詳細を標準エラー出力へ書き出します
            print(str(exc), file=sys.stderr)
            # 異常終了コード1を返却します
            return 1

    # health コマンドを実行します
    if args.command == "health":
        # ヘルスチェックを実行します
        ok = check_gui_server_health(host=args.host, port=args.port)
        # 判定結果をJSON出力します
        print(json.dumps({"healthy": ok, "url": f"http://{args.host}:{int(args.port)}/healthz"}, ensure_ascii=False))
        # 健全なら0、未起動なら1を返却します
        return 0 if ok else 1

    # install-shortcut コマンドを実行します
    if args.command == "install-shortcut":
        # 現在のプラットフォーム定義を生成します
        try:
            # 定義辞書を構築します
            sc_def = build_shortcut_definition(repo_root=args.repo_root.resolve())
            # ドライランまたはWindows（PowerShellスクリプト委譲）の場合は定義出力のみ行います
            if args.dry_run or sc_def["platform"] == "windows":
                # 定義JSONを出力します
                print(json.dumps(sc_def, ensure_ascii=False, indent=2))
                # 正常終了コード0を返却します
                return 0
            # macOS/Linuxでは指定先またはユーザーデスクトップへファイルを書き込みます
            dest_dir = (args.desktop_dir or (Path.home() / "Desktop")).resolve()
            # 出力先ディレクトリを作成します
            dest_dir.mkdir(parents=True, exist_ok=True)
            # ショートカットファイルパスを構築します
            target_file = dest_dir / str(sc_def["filename"])
            # 本文をUTF-8で書き込みます
            target_file.write_text(str(sc_def["content"]), encoding="utf-8")
            # 実行権限（0755）を付与します
            os.chmod(target_file, 0o755)
            # 配置結果をJSON出力します
            print(json.dumps({"installed": True, "filename": sc_def["filename"], "platform": sc_def["platform"]}, ensure_ascii=False))
            # 正常終了コード0を返却します
            return 0
        except Exception as exc:
            # エラー詳細を標準エラー出力へ書き出します
            print(str(exc), file=sys.stderr)
            # 異常終了コード1を返却します
            return 1

    # 未知サブコマンド時は1を返却します
    return 1


# スクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    # メイン関数を実行して終了コードを返却します
    sys.exit(main())
