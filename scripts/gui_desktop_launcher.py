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
# 旧世代プロセス安全停止シグナル用モジュールをインポートします
import signal
# サブプロセス起動モジュールをインポートします
import subprocess
# システム終了コード・インタプリタ解決モジュールをインポートします
import sys
# 待機処理用タイムモジュールをインポートします
import time
# HTTP例外判定用エラーモジュールをインポートします
import urllib.error
# HTTPヘルスチェックリクエスト用モジュールをインポートします
import urllib.request
# 既定ブラウザフォールバック起動用モジュールをインポートします
import webbrowser
# ファイルパス操作用Pathクラスをインポートします
from pathlib import Path
# 型ヒント定義用のコレクション型をインポートします
from typing import Any, Callable, Dict, List, Optional

# 同一スクリプトディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(Path(__file__).resolve().parent))

# GUIサーバーのコード世代署名およびリポジトリ識別ダイジェスト算出関数をインポートします
from autonomous_gui_server import (  # noqa: E402
    compute_gui_server_code_signature,
    compute_repo_root_digest,
)
# 生データコマンド監査・コンソールログ追記関数をインポートします
from raw_telemetry_collector import (  # noqa: E402
    append_raw_command_audit,
    append_raw_console_line,
)
# 責務分離型SSOT設定検証・GUIバインド解決ヘルパーをインポートします
from autonomous_config_ssot import (  # noqa: E402
    load_validated_autonomous_config,
    resolve_gui_server_bind_config,
)


# @spec FN-AUT-115 INT-AUT-115 getGuiServerHealthInfo
# 指定ホスト・ポートの /healthz から鮮度メタデータを含む詳細ヘルス辞書を取得する関数です
def get_gui_server_health_info(
    host: str = "127.0.0.1",
    port: int = 8787,
    timeout_sec: float = 1.5,
    urlopen_fn: Optional[Callable[..., Any]] = None,
) -> Optional[Dict[str, Any]]:
    # ヘルスチェック対象URLを構築します
    health_url = f"http://{host}:{int(port)}/healthz"
    # GETリクエストオブジェクトを生成します
    req = urllib.request.Request(health_url, method="GET")
    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 接続失敗やタイムアウト時は例外を出さずNoneを返却します
    try:
        # ヘルスチェックエンドポイントへ問い合わせます
        with opener(req, timeout=timeout_sec) as resp:
            # ステータス200以外なら未準備とみなします
            if getattr(resp, "status", 200) != 200:
                # Noneを返却します
                return None
            # JSONレスポンスをデコードして状態値を確認します
            payload = json.loads(resp.read().decode("utf-8"))
            # status が ok の辞書であればそのまま返却します
            if isinstance(payload, dict) and payload.get("status") == "ok":
                # 詳細ヘルス辞書を返却します
                return payload
            # 条件不一致時はNoneを返却します
            return None
    except Exception:
        # 未起動または接続不能のためNoneを返却します
        return None


# @spec FN-AUT-093 INT-AUT-093 checkGuiServerHealth
# 指定ホスト・ポートの /healthz を照会してGUIサーバーの応答可否を判定する関数です
def check_gui_server_health(
    host: str = "127.0.0.1",
    port: int = 8787,
    timeout_sec: float = 1.5,
    urlopen_fn: Optional[Callable[..., Any]] = None,
) -> bool:
    # 詳細ヘルス情報取得結果の有無を真偽値で返却します
    return (
        get_gui_server_health_info(
            host=host,
            port=port,
            timeout_sec=timeout_sec,
            urlopen_fn=urlopen_fn,
        )
        is not None
    )


# @spec FN-AUT-116 INT-AUT-116 stopGuiServer
# 稼働中の常駐GUIサーバーを安全停止し停止完了まで待機する関数です
def stop_gui_server(
    repo_root: Path,
    host: Optional[str] = None,
    port: Optional[int] = None,
    mode: str = "host",
    confirmed: bool = False,
    stop_daemon_first: bool = False,
    timeout_seconds: float = 15.0,
    health_info_fn: Optional[Callable[[str, int], Optional[Dict[str, Any]]]] = None,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    run_fn: Optional[Callable[..., Any]] = None,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> Dict[str, Any]:
    # リポジトリルートを正規化します
    resolved_root = repo_root.resolve()
    # 未指定時はautonomous_config.jsonのgui_server.{host,port}正本から解決します
    host, port = resolve_gui_server_bind_config(load_validated_autonomous_config(resolved_root), host=host, port=port)
    # 対象GUI URLを構築します
    target_url = f"http://{host}:{int(port)}/"
    # 詳細ヘルス情報取得関数を決定します
    info_checker = health_info_fn or (lambda h, p: get_gui_server_health_info(host=h, port=p, urlopen_fn=urlopen_fn))
    # スリープ関数を決定します
    sleeper = sleep_fn or time.sleep

    # 停止前に現在のサーバー稼働状態を確認します
    current_info = info_checker(host, int(port))
    # 既に未起動の場合はその旨を返却します
    if current_info is None:
        # 既停止結果を返却します
        return {
            "url": target_url,
            "mode": mode,
            "stopped": True,
            "already_stopped": True,
            "legacy_server_detected": False,
            "method": "already_stopped",
        }

    # Dockerモード時は docker compose stop でコンテナサービスを安全停止します
    if mode == "docker":
        # サブプロセス実行関数を決定します
        runner = run_fn or subprocess.run
        # autonomous-gui サービスを停止します
        proc_res = runner(
            ["docker", "compose", "stop", "autonomous-gui"],
            cwd=str(resolved_root),
            capture_output=True,
            text=True,
            shell=False,
        )
        # 停止コマンド失敗時は例外を送出します
        if getattr(proc_res, "returncode", 1) != 0:
            # 標準エラー出力を取得します
            err_msg = str(getattr(proc_res, "stderr", "") or "docker compose stop failed").strip()
            # 停止失敗エラーを送出します
            raise RuntimeError(f"[ERR-ENV-004] Docker GUIサーバーの停止に失敗しました: {err_msg}")
        # 停止確認結果を返却します
        return {
            "url": target_url,
            "mode": mode,
            "stopped": True,
            "already_stopped": False,
            "legacy_server_detected": False,
            "method": "docker_compose_stop",
        }

    # ホストモード以外は入力エラーとして拒否します
    if mode != "host":
        # 未対応モードエラーを送出します
        raise ValueError(f"[ERR-VAL-006] 未対応のGUI起動モードです: {mode}")

    # ホストモード時は POST /api/v1/server/shutdown へ安全停止を要求します
    shutdown_url = f"http://{host}:{int(port)}/api/v1/server/shutdown"
    # リクエストペイロードJSONをシリアライズします
    req_body = json.dumps(
        {"confirmed": bool(confirmed), "stop_daemon_first": bool(stop_daemon_first)},
        ensure_ascii=False,
    ).encode("utf-8")
    # 許可Originヘッダを含むPOSTヘッダ辞書を構築します
    req_headers: Dict[str, str] = {
        "Content-Type": "application/json; charset=utf-8",
        "Origin": f"http://{host}:{int(port)}",
    }
    # 認証トークンが環境変数に設定されている場合はBearerヘッダを付与します
    gui_token = (os.environ.get("AUTONOMOUS_GUI_TOKEN") or "").strip()
    # トークンが存在する場合のみヘッダ追加します
    if gui_token:
        # Authorizationヘッダを設定します
        req_headers["Authorization"] = f"Bearer {gui_token}"
    # HTTP POSTリクエストを構築します
    req = urllib.request.Request(shutdown_url, data=req_body, headers=req_headers, method="POST")
    # HTTPクライアント関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 使用した停止手段名を初期化します
    stop_method = "rest_shutdown_api"
    # 旧世代サーバー検知フラグを初期化します
    legacy_detected = False
    # API応答辞書を初期化します
    api_resp: Dict[str, Any] = {}

    # 停止API呼び出しを実行します
    try:
        # REST停止APIへ問い合わせます
        with opener(req, timeout=3.0) as resp:
            # 応答JSONを読み込んでパースします
            raw_resp = resp.read().decode("utf-8") or "{}"
            # 辞書形式として保持します
            parsed_resp = json.loads(raw_resp)
            # 辞書型なら応答として格納します
            if isinstance(parsed_resp, dict):
                # API応答を保存します
                api_resp = parsed_resp
    except urllib.error.HTTPError as exc:
        # HTTPエラー応答本文を読み取ります
        err_raw = exc.read().decode("utf-8", errors="replace") if hasattr(exc, "read") else "{}"
        # JSONパースを試みます
        try:
            # エラーJSON辞書を抽出します
            err_obj = json.loads(err_raw) if err_raw else {}
        except Exception:
            # パース不能時は空辞書とします
            err_obj = {}
        # HTTP 409（デーモン稼働中未確認）はそのまま明示エラーとして送出します
        if exc.code == 409:
            # エラーメッセージを取得します
            conflict_msg = str(err_obj.get("message") or "24H365Dデーモンが稼働中のため --confirmed 指定が必要です。")
            # ERR-VAL-007 送出します
            raise RuntimeError(f"[ERR-VAL-007] {conflict_msg}") from exc
        # HTTP 401/403 は認証・Origin拒否として明示エラー送出します
        if exc.code in (401, 403):
            # エラーメッセージを取得します
            auth_msg = str(err_obj.get("message") or f"HTTP {exc.code} 認証またはOrigin検証で拒否されました。")
            # ERR-VAL-006 送出します
            raise RuntimeError(f"[ERR-VAL-006] {auth_msg}") from exc
        # HTTP 404/405 は停止API未実装の旧世代サーバーと判定します
        if exc.code in (404, 405):
            # 旧世代サーバー検知フラグを立てます
            legacy_detected = True
            # ループバック上のPIDが判明している場合のみ安全シグナル停止を試みます
            legacy_pid = current_info.get("pid") if isinstance(current_info, dict) else None
            # ループバックかつ有効な外部PIDであるか検証します
            if host in ("127.0.0.1", "localhost", "::1") and isinstance(legacy_pid, int) and legacy_pid > 0 and legacy_pid != os.getpid():
                # SIGTERM送信を試行します
                try:
                    # 旧世代プロセスへ終了シグナルを送信します
                    os.kill(legacy_pid, signal.SIGTERM)
                    # シグナル停止手段を記録します
                    stop_method = "legacy_sigterm"
                except OSError:
                    # シグナル送信不可時は手動再起動案内を返却します
                    return {
                        "url": target_url,
                        "mode": mode,
                        "stopped": False,
                        "already_stopped": False,
                        "legacy_server_detected": True,
                        "method": "manual_restart_required",
                        "warning": "旧世代のGUIサーバーを検出しましたが自動停止できないため、既存のGUIサーバープロセスを手動停止してから再起動してください。",
                    }
            else:
                # PID情報がない旧世代サーバーの場合は手動再起動案内を返却します
                return {
                    "url": target_url,
                    "mode": mode,
                    "stopped": False,
                    "already_stopped": False,
                    "legacy_server_detected": True,
                    "method": "manual_restart_required",
                    "warning": "旧世代のGUIサーバー（/api/v1/server/shutdown 未対応）が稼働中です。手動で停止してから再起動してください。",
                }
        else:
            # その他HTTPエラー時は例外送出します
            raise RuntimeError(f"[ERR-ENV-004] GUIサーバー停止APIが HTTP {exc.code} を返しました。") from exc

    # ヘルスチェックが応答しなくなるまで待機します
    deadline = time.monotonic() + max(0.5, float(timeout_seconds))
    # 0.25秒間隔で停止完了を確認します
    while True:
        # サーバーが停止していれば成功結果を返却します
        if info_checker(host, int(port)) is None:
            # 停止成功レスポンスを返却します
            return {
                "url": target_url,
                "mode": mode,
                "stopped": True,
                "already_stopped": False,
                "legacy_server_detected": legacy_detected,
                "method": stop_method,
                "stopped_daemon": bool(api_resp.get("stopped_daemon", False)),
            }
        # タイムアウト超過時はエラーを送出します
        if time.monotonic() >= deadline:
            # 停止タイムアウトエラーを送出します
            raise RuntimeError(f"[ERR-ENV-004] GUIサーバーが {timeout_seconds} 秒以内に停止しませんでした: {target_url}")
        # 次の確認まで待機します
        sleeper(0.25)


# @spec FN-AUT-094 INT-AUT-094 ensureGuiServerRunning
# GUIサーバーが未起動なら起動して待機し、既起動時は鮮度検証を行い旧世代なら安全再起動する関数です
def ensure_gui_server_running(
    repo_root: Path,
    host: Optional[str] = None,
    port: Optional[int] = None,
    mode: str = "host",
    timeout_seconds: float = 30.0,
    restart: bool = False,
    health_fn: Optional[Callable[[str, int], bool]] = None,
    health_info_fn: Optional[Callable[[str, int], Optional[Dict[str, Any]]]] = None,
    stop_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    popen_fn: Optional[Callable[..., Any]] = None,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> Dict[str, Any]:
    # リポジトリルートを正規化します
    resolved_root = repo_root.resolve()
    # 未指定時はautonomous_config.jsonのgui_server.{host,port}正本から解決します
    host, port = resolve_gui_server_bind_config(load_validated_autonomous_config(resolved_root), host=host, port=port)
    # 対象GUI URLを構築します
    target_url = f"http://{host}:{int(port)}/"
    # スリープ関数を決定します
    sleeper = sleep_fn or time.sleep
    # 使用するPopen関数を決定します
    spawner = popen_fn or subprocess.Popen
    # 期待される最新コード世代署名とリポジトリ識別ダイジェストを算出します
    expected_code_sig = compute_gui_server_code_signature(resolved_root)
    # 期待されるリポジトリ識別ダイジェストを算出します
    expected_repo_digest = compute_repo_root_digest(resolved_root)

    # bool返却型 health_fn のみ注入された場合は既存テスト（TEST-UT-012）との100%後方互換を優先します
    use_bool_compat = health_fn is not None and health_info_fn is None
    # 詳細ヘルス情報取得関数を解決します
    info_checker = health_info_fn or (lambda h, p: get_gui_server_health_info(host=h, port=p))
    # 後方互換bool判定関数を解決します
    bool_checker = health_fn or (lambda h, p: info_checker(h, p) is not None)

    # 再起動実行フラグと旧世代検知フラグを初期化します
    stale_detected = False
    # 再起動実施フラグを初期化します
    did_restart = False
    # 既存稼働中サーバーの有無および鮮度を判定します
    if use_bool_compat:
        # 既存boolヘルスチェックを実行します
        is_running = bool(bool_checker(host, int(port)))
        # 既起動かつ強制再起動でない場合はそのまま再利用します
        if is_running and not restart:
            # 既起動結果を返却します
            return {
                "url": target_url,
                "mode": mode,
                "already_running": True,
                "started_new_server": False,
                "restarted": False,
                "stale_detected": False,
                "ready": True,
            }
        # 既起動かつ強制再起動指定時は停止コールバックで停止します
        if is_running and restart:
            # 停止関数を実行します
            stopper = stop_fn or stop_gui_server
            # 既存サーバーを停止します
            stopper(repo_root=resolved_root, host=host, port=port, mode=mode, confirmed=True)
            # 再起動実施フラグを立てます
            did_restart = True
    else:
        # 詳細ヘルス情報を取得して世代とリポジトリ整合性を検査します
        curr_info = info_checker(host, int(port))
        # 既にGUIサーバーが稼働している場合の鮮度・再起動判定を行います
        if curr_info is not None:
            # 稼働中サーバーのコード世代署名を取得します
            running_sig = str(curr_info.get("code_signature") or "").strip()
            # 稼働中サーバーのリポジトリ識別ダイジェストを取得します
            running_digest = str(curr_info.get("repo_root_digest") or "").strip()
            # 署名欠落・署名不一致・別リポジトリ不一致のいずれかに該当すれば旧世代/不一致と判定します
            stale_detected = (
                (not running_sig)
                or (running_sig != expected_code_sig)
                or (bool(running_digest) and running_digest != expected_repo_digest)
            )
            # 最新世代かつ同一リポジトリであり再起動指示もなければ再利用します
            if not stale_detected and not restart:
                # 既起動結果を返却します
                return {
                    "url": target_url,
                    "mode": mode,
                    "already_running": True,
                    "started_new_server": False,
                    "restarted": False,
                    "stale_detected": False,
                    "ready": True,
                    "code_signature": running_sig,
                    "repo_root_digest": running_digest,
                }
            # 旧世代検知時または明示再起動指示時は安全停止後に再起動を行います
            if mode == "docker":
                # Docker環境では強制再作成コマンドで最新コンテナを起動します
                recreate_args = ["docker", "compose", "up", "-d", "--force-recreate", "autonomous-gui"]
                # コンテナ再作成を実行します
                spawner(
                    recreate_args,
                    cwd=str(resolved_root),
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    shell=False,
                )
                # 再起動実施フラグを立てます
                did_restart = True
            else:
                # ホスト起動モードでは既存サーバーを安全停止します
                stopper = stop_fn or stop_gui_server
                # 既存サーバーへ停止を要求します
                stop_res = stopper(
                    repo_root=resolved_root,
                    host=host,
                    port=port,
                    mode=mode,
                    confirmed=True,
                    stop_daemon_first=False,
                    timeout_seconds=min(10.0, float(timeout_seconds)),
                )
                # 自動停止不能な旧世代サーバーだった場合は警告付きで既存接続情報を返却します
                if not bool(stop_res.get("stopped", True)):
                    # 警告付き結果を返却します
                    return {
                        "url": target_url,
                        "mode": mode,
                        "already_running": True,
                        "started_new_server": False,
                        "restarted": False,
                        "stale_detected": True,
                        "ready": True,
                        "warning": str(stop_res.get("warning") or "旧世代GUIサーバーの自動停止に失敗したため手動再起動してください。"),
                    }
                # 再起動実施フラグを立てます
                did_restart = True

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

    # Docker再作成で既に起動コマンドを発行済みでない場合のみ新規起動を実行します
    if not (did_restart and mode == "docker"):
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

        # GUIサーバーまたはDockerサービスを起動します
        proc_spawn = spawner(cmd_args, **popen_kwargs)
        # ランチャー起動コマンドと出力を監査台帳・コンソール生ログへ記録します
        try:
            # 起動プロセスPIDを取得します
            spawned_pid = getattr(proc_spawn, "pid", None)
            # コマンド台帳へlauncher_spawnを記録します
            append_raw_command_audit(
                repo_root=resolved_root,
                category="launcher_spawn",
                command_raw=" ".join(str(x) for x in cmd_args),
                argv=[str(x) for x in cmd_args],
                shell_mode=False,
                pid=int(spawned_pid) if spawned_pid is not None else None,
                status="COMPLETED",
                returncode=0,
            )
            # launcherチャネルへ起動メッセージを記録します
            append_raw_console_line(
                repo_root=resolved_root,
                line=f"GUIサーバー起動コマンドを実行しました (mode={mode}, pid={spawned_pid})",
                channel="launcher",
            )
        except Exception:
            # ログ記録失敗でランチャー起動を阻害しないよう保護します
            pass

    # 最大 timeout_seconds 秒間ヘルスチェック通過を待機します
    deadline = time.monotonic() + max(0.5, float(timeout_seconds))
    # 準備完了になるまで0.5秒間隔でポーリングします
    while True:
        # bool互換モードの場合はbool判定のみ確認します
        if use_bool_compat:
            # ヘルスチェック合格時は起動成功結果を返却します
            if bool_checker(host, int(port)):
                # 起動成功レスポンスを返却します
                return {
                    "url": target_url,
                    "mode": mode,
                    "already_running": False,
                    "started_new_server": True,
                    "restarted": did_restart,
                    "stale_detected": stale_detected,
                    "ready": True,
                }
        else:
            # 詳細ヘルス情報を取得して新サーバーの起動と鮮度一致を確認します
            ready_info = info_checker(host, int(port))
            # 起動応答が取得できた場合
            if ready_info is not None:
                # 起動した新サーバーの署名が一致するか確認します（再起動時は古いサーバーへの誤接続を防ぎます）
                ready_sig = str(ready_info.get("code_signature") or "").strip()
                # 再起動中でない、または新署名が一致した場合に準備完了とします
                if (not did_restart) or (not ready_sig) or (ready_sig == expected_code_sig):
                    # 起動成功レスポンスを返却します
                    return {
                        "url": target_url,
                        "mode": mode,
                        "already_running": False,
                        "started_new_server": True,
                        "restarted": did_restart,
                        "stale_detected": stale_detected,
                        "ready": True,
                        "code_signature": ready_sig or expected_code_sig,
                        "repo_root_digest": str(ready_info.get("repo_root_digest") or expected_repo_digest),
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
    host: Optional[str] = None,
    port: Optional[int] = None,
    mode: str = "host",
    timeout_seconds: float = 30.0,
    restart: bool = False,
    health_fn: Optional[Callable[[str, int], bool]] = None,
    health_info_fn: Optional[Callable[[str, int], Optional[Dict[str, Any]]]] = None,
    stop_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    popen_fn: Optional[Callable[..., Any]] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    exists_fn: Optional[Callable[[str], bool]] = None,
    open_browser_fn: Optional[Callable[[str], bool]] = None,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> Dict[str, Any]:
    # 1. GUIサーバーの起動・鮮度確認・必要時再起動を実行し準備完了を待ちます
    server_res = ensure_gui_server_running(
        repo_root=repo_root,
        host=host,
        port=port,
        mode=mode,
        timeout_seconds=timeout_seconds,
        restart=restart,
        health_fn=health_fn,
        health_info_fn=health_info_fn,
        stop_fn=stop_fn,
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
    result: Dict[str, Any] = {
        "url": target_url,
        "mode": mode,
        "already_running": server_res["already_running"],
        "started_new_server": server_res["started_new_server"],
        "restarted": bool(server_res.get("restarted", False)),
        "stale_detected": bool(server_res.get("stale_detected", False)),
        "browser": browser_info["browser"],
        "app_mode": browser_info["app_mode"],
    }
    # 警告メッセージが含まれる場合は結果へ引き継ぎます
    if server_res.get("warning"):
        # 警告文言を追加します
        result["warning"] = server_res["warning"]
    # 統合起動結果を返却します
    return result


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
    # ホスト引数です（未指定時はgui_server.host正本参照）
    p_launch.add_argument("--host", type=str, default=None, help="GUIサーバーホスト（省略時は設定ファイル gui_server.host 参照）")
    # ポート引数です（未指定時はgui_server.port正本参照）
    p_launch.add_argument("--port", type=int, default=None, help="GUIサーバーポート（省略時は設定ファイル gui_server.port 参照）")
    # 起動モード引数です
    p_launch.add_argument("--mode", type=str, choices=["host", "docker"], default="host", help="起動モード (host | docker)")
    # 待機タイムアウト秒数引数です
    p_launch.add_argument("--timeout", type=float, default=30.0, help="ヘルスチェック待機秒数")
    # 既存常駐GUIサーバーの強制再起動フラグ引数です
    p_launch.add_argument("--restart", action="store_true", help="稼働中のGUIサーバーを安全停止してから再起動します")

    # 2. health サブコマンドを定義します
    p_health = subparsers.add_parser("health", help="GUIサーバーの稼働状態を確認します")
    # リポジトリルート引数です（未指定時はスクリプト配置元リポジトリルートを解決）
    p_health.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # ホスト引数です（未指定時はgui_server.host正本参照）
    p_health.add_argument("--host", type=str, default=None, help="GUIサーバーホスト（省略時は設定ファイル gui_server.host 参照）")
    # ポート引数です（未指定時はgui_server.port正本参照）
    p_health.add_argument("--port", type=int, default=None, help="GUIサーバーポート（省略時は設定ファイル gui_server.port 参照）")

    # 3. stop サブコマンドを定義します
    p_stop = subparsers.add_parser("stop", help="常駐中の監視GUIサーバー本体を安全に停止します")
    # リポジトリルート引数です
    p_stop.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # ホスト引数です（未指定時はgui_server.host正本参照）
    p_stop.add_argument("--host", type=str, default=None, help="GUIサーバーホスト（省略時は設定ファイル gui_server.host 参照）")
    # ポート引数です（未指定時はgui_server.port正本参照）
    p_stop.add_argument("--port", type=int, default=None, help="GUIサーバーポート（省略時は設定ファイル gui_server.port 参照）")
    # 起動モード引数です
    p_stop.add_argument("--mode", type=str, choices=["host", "docker"], default="host", help="停止対象モード (host | docker)")
    # デーモン稼働中の確認フラグ引数です
    p_stop.add_argument("--confirmed", action="store_true", help="24H365Dデーモン稼働中のGUIサーバー停止を明示確認します")
    # 停止前に稼働中デーモンも安全終了するフラグ引数です
    p_stop.add_argument("--stop-daemon", action="store_true", help="GUIサーバー停止前に稼働中の24H365Dデーモンも安全終了します")
    # 停止待機タイムアウト秒数引数です
    p_stop.add_argument("--timeout", type=float, default=15.0, help="停止完了待機秒数")

    # 4. install-shortcut サブコマンドを定義します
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
                restart=bool(args.restart),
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
        # 未指定時はautonomous_config.jsonのgui_server.{host,port}正本から解決します
        try:
            # 対象リポジトリのSSOT設定を読み込んでバインド先を検証解決します
            health_host, health_port = resolve_gui_server_bind_config(
                load_validated_autonomous_config(args.repo_root.resolve()),
                host=args.host,
                port=args.port,
            )
        except ValueError as val_exc:
            # 不正設定時は標準エラー出力へ通知して終了コード2を返却します
            print(str(val_exc), file=sys.stderr)
            # 検証エラー終了コード2を返却します
            return 2
        # 詳細ヘルスチェックを実行します
        info = get_gui_server_health_info(host=health_host, port=health_port)
        # 応答辞書が取得できたか判定します
        ok = info is not None
        # 出力ペイロードを構築します
        out_payload: Dict[str, Any] = {"healthy": ok, "url": f"http://{health_host}:{int(health_port)}/healthz"}
        # 詳細ヘルス情報が取得できていれば追記します
        if info is not None:
            # ヘルス詳細をマージします
            out_payload["health"] = info
        # 判定結果をJSON出力します
        print(json.dumps(out_payload, ensure_ascii=False))
        # 健全なら0、未起動なら1を返却します
        return 0 if ok else 1

    # stop コマンドを実行します
    if args.command == "stop":
        # 停止処理を実行しエラー時は終了コード1を返します
        try:
            # 稼働中GUIサーバーを安全停止します
            stop_res = stop_gui_server(
                repo_root=args.repo_root.resolve(),
                host=args.host,
                port=args.port,
                mode=args.mode,
                confirmed=bool(args.confirmed or args.stop_daemon),
                stop_daemon_first=bool(args.stop_daemon),
                timeout_seconds=args.timeout,
            )
            # 停止結果をJSON出力します
            print(json.dumps(stop_res, ensure_ascii=False, indent=2))
            # 停止成功なら0、未停止警告時は1を返却します
            return 0 if bool(stop_res.get("stopped", False)) else 1
        except Exception as exc:
            # エラー詳細を標準エラー出力へ書き出します
            print(str(exc), file=sys.stderr)
            # 異常終了コード1を返却します
            return 1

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
