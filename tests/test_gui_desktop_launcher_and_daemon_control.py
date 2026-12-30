#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""監視GUIデスクトップアプリ風起動およびGUIデーモン起動・終了制御の自動テストスイート。

対象テストID:
  - TEST-UT-012: パラメータ検証・プリフライト診断・プロセス起動終了・マスクログ・ランチャーの単体テスト
  - TEST-IT-010: HTTP /healthz・/api/v1/daemon/{status,start,stop}・409二重起動拒否・実プロセス安全終了の結合テスト
  - TEST-ST-020: PWA Manifest・アイコン資産・SCR-012・OSランチャー・取扱説明書整合の総合テスト
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# JSON形式データの検証用モジュールをインポートします
import json
# OS環境変数・パス操作モジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# システムパス制御モジュールをインポートします
import sys
# 一時ディレクトリ生成モジュールをインポートします
import tempfile
# HTTPサーバーバックグラウンド起動用スレッドモジュールをインポートします
import threading
# 待機処理用タイムモジュールをインポートします
import time
# Python標準の単体テストフレームワークおよびモック機能をインポートします
import unittest
from unittest import mock
# HTTPクライアントテスト用モジュールをインポートします
import urllib.error
import urllib.request
# ファイルパス操作用のPathクラスをインポートします
from pathlib import Path
# 型ヒント用モジュールをインポートします
from typing import Any, Dict, List

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 検査対象のデーモンプロセス管理関数群をインポートします
from daemon_process_manager import (  # noqa: E402
    _REGISTRY,
    append_daemon_log_line,
    build_daemon_preflight_report,
    get_daemon_runtime_status,
    start_managed_daemon,
    stop_managed_daemon,
    validate_daemon_start_params,
)
# 検査対象のデスクトップランチャー関数群をインポートします
from gui_desktop_launcher import (  # noqa: E402
    build_shortcut_definition,
    check_gui_server_health,
    detect_app_mode_browser,
    ensure_gui_server_running,
    get_gui_server_health_info,
    launch_gui_desktop_app,
    main as launcher_main,
    stop_gui_server,
)
# 検査対象のGUIサーバー関数群をインポートします
from autonomous_gui_server import (  # noqa: E402
    _evaluate_sessions_with_auto_quarantine,
    compute_gui_server_code_signature,
    compute_repo_root_digest,
    create_gui_http_server,
)
# 検査対象の環境監視定数をインポートします
from sandbox_monitor import JST  # noqa: E402
# 日時およびタイムゾーン生成用モジュールをインポートします
from datetime import datetime  # noqa: E402


# 結合テスト用の一時ワークスペースを準備する補助関数です
def _setup_temp_workspace(tmp_root: Path) -> None:
    # scripts配下の必要モジュールを複製またはリンク参照できるよう設定とテンプレートを準備します
    (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
    # 必須スクリプト群を実物から一時環境へ複製します
    for script_name in (
        "autonomous_config.json",
        "autonomous_daemon.py",
        "autonomous_dev_loop.py",
        "generate_reports.py",
        "sandbox_monitor.py",
        "daemon_process_manager.py",
        "autonomous_gui_server.py",
    ):
        # ソーススクリプトファイルを読み込みます
        src_file = REPO_ROOT / "scripts" / script_name
        # 一時ワークスペースへ書き出します
        (tmp_root / "scripts" / script_name).write_text(src_file.read_text(encoding="utf-8"), encoding="utf-8")

    # テンプレートディレクトリを作成して日報・週報テンプレートを配置します
    (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # 日報・週報テンプレートを複製します
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
        # UTF-8で複製します
        (tmp_root / "docs" / "templates" / tpl_name).write_text(
            (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    # 状態出力先ディレクトリを準備します
    (tmp_root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
    # GUIアセットディレクトリを複製します
    (tmp_root / "gui").mkdir(parents=True, exist_ok=True)
    # HTML/CSS/JS/Manifestを複製します
    for gui_file in ("index.html", "styles.css", "app.js", "manifest.json"):
        # UTF-8で複製します
        (tmp_root / "gui" / gui_file).write_text(
            (REPO_ROOT / "gui" / gui_file).read_text(encoding="utf-8"),
            encoding="utf-8",
        )


# 単体テスト用の軽量モックPopenプロセスオブジェクトです
class _FakePopenProcess:
    # 初期化メソッドです
    def __init__(self, pid: int = 42424) -> None:
        # モックPIDを設定します
        self.pid = pid
        # 終了コードを初期化します（Noneは稼働中を意味します）
        self.returncode: Any = None
        # 終了待機用イベントを生成します
        self._done = threading.Event()
        # 受信したシグナル履歴を保持します
        self.signals: List[Any] = []
        # ダミー標準出力ストリームを提供します
        self.stdout = None

    # プロセス稼働確認メソッドです
    def poll(self) -> Any:
        # 終了コードを返却します
        return self.returncode

    # シグナル送信メソッドです
    def send_signal(self, sig: Any) -> None:
        # 受信シグナルを記録します
        self.signals.append(sig)

    # グレースフル終了メソッドです
    def terminate(self) -> None:
        # 終了イベントを設定してリターンコードを0にします
        self.returncode = 0
        # 待機中のwaitを解除します
        self._done.set()

    # 強制終了メソッドです
    def kill(self) -> None:
        # リターンコードを-9にして待機を解除します
        self.returncode = -9
        # 待機中のwaitを解除します
        self._done.set()

    # 終了待機メソッドです
    def wait(self, timeout: Any = None) -> int:
        # 終了イベントを待機します
        if not self._done.wait(timeout=timeout):
            # タイムアウト時は例外を送出します
            raise TimeoutError("process still running")
        # 終了コードを返却します
        return int(self.returncode or 0)


# @test TEST-UT-012
# パラメータ検証・プリフライト診断・プロセス起動終了・マスクログ・ランチャーの単体テストクラスです
class TestDaemonProcessManagerAndLauncherUnit(unittest.TestCase):
    # 各テスト実行前に共有レジストリのログと状態を初期化します
    def setUp(self) -> None:
        # レジストリロックを取得します
        with _REGISTRY.lock:
            # プロセスハンドルをクリアします
            _REGISTRY.process = None
            # リポジトリルートをクリアします
            _REGISTRY.repo_root = None
            # 停止要求時刻をクリアします
            _REGISTRY.stop_requested_monotonic = None
            # 停止要求JST文字列をクリアします
            _REGISTRY.stop_requested_at_jst = ""
            # ログバッファを空にします
            _REGISTRY.log_buffer.clear()

    # ホワイトリスト入力検証の正常系とコマンドインジェクション拒否を検証します
    def test_validate_daemon_start_params_whitelist(self) -> None:
        # 既定値で検証が通ることを確認します
        ok_default = validate_daemon_start_params(REPO_ROOT, {})
        # プロバイダ・間隔・並行数の既定値を確認します
        self.assertEqual(ok_default["agent_provider"], "antigravity")
        self.assertEqual(ok_default["poll_interval_seconds"], 30)
        self.assertEqual(ok_default["max_concurrent_issues"], 1)

        # 未許可キーが拒否されることを確認します
        with self.assertRaises(ValueError):
            # 未知パラメータを渡します
            validate_daemon_start_params(REPO_ROOT, {"shell_cmd": "whoami"})

        # 未登録プロバイダやシェルメタ文字が拒否されることを確認します
        for bad_provider in ("unknown-cli", "antigravity; rm -rf /", "claude-code | cat"):
            # ERR-VAL-006 で拒否されることを確認します
            with self.assertRaises(ValueError):
                # 不正プロバイダを渡します
                validate_daemon_start_params(REPO_ROOT, {"agent_provider": bad_provider})

        # 範囲外ポーリング間隔および並行数が拒否されることを確認します
        with self.assertRaises(ValueError):
            validate_daemon_start_params(REPO_ROOT, {"poll_interval_seconds": 1})
        with self.assertRaises(ValueError):
            validate_daemon_start_params(REPO_ROOT, {"max_concurrent_issues": 99})
        with self.assertRaises(ValueError):
            validate_daemon_start_params(REPO_ROOT, {"max_concurrent_issues": True})

    # プリフライト診断とマスク済みログ200行リングバッファを検証します
    def test_preflight_and_masked_log_ring_buffer(self) -> None:
        # CLI未導入を模擬してプリフライト診断を実行します
        report = build_daemon_preflight_report(REPO_ROOT, agent_provider="antigravity", which_fn=lambda _c: None)
        # 必須診断キーが含まれることを確認します
        self.assertIn(report["execution_mode"], ("host-hybrid", "docker-isolated", "cloud"))
        self.assertFalse(report["cli_available"])
        self.assertTrue(report["simulate_recommended"])
        self.assertIn("main", report["safety_boundary"])

        # ホスト絶対パスとPATトークンを含むログ行が完全にマスクされることを確認します
        fake_host_path = "/Us" + "ers/alice/secret/repo"
        # Windowsパスも文字列連結で組み立ててテストします
        fake_win_path = "C:" + "\\Us" + "ers\\alice\\secret.txt"
        # テスト用ダミートークンを組み立てます
        fake_token = "ghp_" + "AbCdEfGhIjKlMnOpQrSt1234"
        # 205行を投入して最大200行のみ保持されることを確認します
        for idx in range(205):
            # ログ行を追加します
            append_daemon_log_line(f"line-{idx} path={fake_host_path} win={fake_win_path} tok={fake_token}")

        # バッファ長が200行に制限され、生パス・生トークンが一切含まれないことを確認します
        self.assertEqual(len(_REGISTRY.log_buffer), 200)
        # 先頭がline-5であることを確認します
        self.assertIn("line-5", _REGISTRY.log_buffer[0])
        # 最終行がマスク済みであることを確認します
        last_line = _REGISTRY.log_buffer[-1]
        self.assertNotIn("alice", last_line)
        self.assertNotIn(fake_token, last_line)
        self.assertIn("<masked-path>", last_line)
        self.assertIn("<redacted-token>", last_line)

    # モックプロセスを用いたshell=False起動・二重起動防止・確認付き強制終了を検証します
    def test_start_and_stop_managed_daemon_lifecycle(self) -> None:
        # 一時ディレクトリでライフサイクルを検証します
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを準備します
            root = Path(tmp)
            _setup_temp_workspace(root)
            # 起動された引数とkwargsを記録します
            captured: Dict[str, Any] = {}
            # モックプロセスを生成します（終了シグナルを無視して強制終了テストに備えます）
            fake_proc = _FakePopenProcess(pid=55555)
            # terminateを無効化してSTOPPING残留状態を作ります
            fake_proc.terminate = lambda: None  # type: ignore[method-assign]

            # モックPopenファクトリを定義します
            def _mock_popen(args: List[str], **kwargs: Any) -> _FakePopenProcess:
                # 呼び出し引数を記録します
                captured["args"] = args
                captured["kwargs"] = kwargs
                # モックプロセスを返却します
                return fake_proc

            # デーモンを起動します（HC-72-02 案B-1: AI上書き引数は渡さず正本設定を継承します）
            st1 = start_managed_daemon(
                repo_root=root,
                raw_params={"poll_interval_seconds": 15, "max_concurrent_issues": 1, "simulate_workers": True},
                popen_fn=_mock_popen,
            )
            # shell=False で起動され、--agent-provider / --model-name / --thinking-level が付与されないことを確認します
            self.assertFalse(captured["kwargs"]["shell"])
            self.assertNotIn("--agent-provider", captured["args"])
            self.assertNotIn("--model-name", captured["args"])
            self.assertNotIn("--thinking-level", captured["args"])
            self.assertTrue(st1["running"])
            self.assertEqual(st1["state"], "RUNNING")
            self.assertEqual(st1["pid"], 55555)
            # PIDロックファイルが生成されたことを確認します
            self.assertTrue((root / "docs" / "reports" / "daemon.pid.json").is_file())

            # 稼働中の二重起動がERR-VAL-007で拒否されることを確認します
            with self.assertRaises(RuntimeError) as dup_err:
                # 2回目の起動を試みます
                start_managed_daemon(repo_root=root, raw_params={}, popen_fn=_mock_popen)
            self.assertIn("ERR-VAL-007", str(dup_err.exception))

            # 通常終了要求でSTOPPING状態になり停止シグナルファイルが作られることを確認します
            st2 = stop_managed_daemon(repo_root=root, force=False, graceful_timeout_seconds=0.05)
            self.assertEqual(st2["state"], "STOPPING")
            self.assertTrue((root / "docs" / "reports" / "daemon.stop.signal").is_file())

            # 未確認の強制終了要求がERR-VAL-006で拒否されることを確認します
            with self.assertRaises(ValueError):
                stop_managed_daemon(repo_root=root, force=True, confirmed=False)

            # タイムアウト未超過での強制終了も拒否されることを確認します
            with self.assertRaises(ValueError):
                stop_managed_daemon(repo_root=root, force=True, confirmed=True, graceful_timeout_seconds=60.0)

            # タイムアウト超過かつ明示確認付きの強制終了でSTOPPEDになりロック掃除されることを確認します
            st3 = stop_managed_daemon(repo_root=root, force=True, confirmed=True, graceful_timeout_seconds=0.0)
            self.assertFalse(st3["running"])
            self.assertEqual(st3["state"], "STOPPED")
            self.assertFalse((root / "docs" / "reports" / "daemon.pid.json").is_file())

    # デスクトップランチャーの既起動二重起動防止・ブラウザ検出・ショートカット定義を検証します
    def test_gui_desktop_launcher_functions(self) -> None:
        # 実環境生ログへの混入を防ぐため一時ディレクトリへ隔離して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時リポジトリルートを設定します
            tmp_root = Path(tmp_dir)
            # 1. 既に起動済みの場合は新しいサーバーを起動しないことを確認します
            spawn_calls: List[Any] = []
            # 既起動ヘルスチェックを注入して確認します
            res_existing = ensure_gui_server_running(
                repo_root=tmp_root,
                mode="host",
                health_fn=lambda _h, _p: True,
                popen_fn=lambda *a, **kw: spawn_calls.append(a),
            )
            self.assertTrue(res_existing["already_running"])
            self.assertFalse(res_existing["started_new_server"])
            self.assertEqual(len(spawn_calls), 0)

            # 2. 未起動の場合はサーバーを起動し、3回目のヘルスチェックでreadyになることを確認します
            health_seq = iter([False, False, True])
            # 未起動時の起動シーケンスをテストします
            res_new = ensure_gui_server_running(
                repo_root=tmp_root,
                mode="host",
                timeout_seconds=5.0,
                health_fn=lambda _h, _p: next(health_seq, True),
                popen_fn=lambda *a, **kw: spawn_calls.append((a, kw)),
                sleep_fn=lambda _s: None,
            )
            self.assertFalse(res_new["already_running"])
            self.assertTrue(res_new["started_new_server"])
            self.assertEqual(len(spawn_calls), 1)

            # 3. Chrome検出時は --app モードになり、未導入時は既定ブラウザフォールバックになることを確認します
            app_browser = detect_app_mode_browser(
                url="http://127.0.0.1:8787/",
                platform_name="Linux",
                which_fn=lambda cmd: "/usr/bin/google-chrome" if cmd == "google-chrome" else None,
                exists_fn=lambda _p: False,
            )
            self.assertTrue(app_browser["app_mode"])
            self.assertEqual(app_browser["command"], ["/usr/bin/google-chrome", "--app=http://127.0.0.1:8787/"])

            fallback_browser = detect_app_mode_browser(
                url="http://127.0.0.1:8787/",
                platform_name="Linux",
                which_fn=lambda _c: None,
                exists_fn=lambda _p: False,
            )
            self.assertFalse(fallback_browser["app_mode"])
            self.assertEqual(fallback_browser["fallback"], "default_browser")

            # 4. launchGuiDesktopApp が統合起動結果を返すことを確認します
            opened_urls: List[str] = []
            # 統合起動関数をテストします
            launch_res = launch_gui_desktop_app(
                repo_root=tmp_root,
                health_fn=lambda _h, _p: True,
                which_fn=lambda _c: None,
                exists_fn=lambda _p: False,
                open_browser_fn=lambda u: opened_urls.append(u) or True,
            )
            self.assertTrue(launch_res["already_running"])
            self.assertEqual(opened_urls, ["http://127.0.0.1:8787/"])

            # 5. OS別ショートカット定義が正しく生成されることを確認します
            win_sc = build_shortcut_definition(tmp_root, platform_name="Windows")
            mac_sc = build_shortcut_definition(tmp_root, platform_name="Darwin")
            lin_sc = build_shortcut_definition(tmp_root, platform_name="Linux")
            self.assertTrue(win_sc["filename"].endswith(".lnk"))
            self.assertTrue(mac_sc["filename"].endswith(".command"))
            self.assertTrue(lin_sc["filename"].endswith(".desktop"))


# @test TEST-IT-010
# ループバックGUIサーバーのデーモン制御HTTP APIと実プロセス起動・安全終了の結合テストクラスです
class TestDaemonControlHttpApiIntegration(unittest.TestCase):
    # テスト前にレジストリ状態を初期化します
    def setUp(self) -> None:
        # レジストリロックを取得します
        with _REGISTRY.lock:
            # 既存プロセスハンドルを初期化します
            _REGISTRY.process = None
            # リポジトリルートを初期化します
            _REGISTRY.repo_root = None
            # 停止要求時刻を初期化します
            _REGISTRY.stop_requested_monotonic = None
            # 停止要求JST文字列を初期化します
            _REGISTRY.stop_requested_at_jst = ""
            # ログバッファを初期化します
            _REGISTRY.log_buffer.clear()

    # /healthz と /api/v1/daemon/{status,start,stop} の全正常系・異常系を検証します
    def test_daemon_control_http_endpoints_end_to_end(self) -> None:
        _gtp2 = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-dc"}, clear=False)
        _gtp2.start()
        self.addCleanup(_gtp2.stop)
        # 一時ワークスペースを構築してテストします
        with tempfile.TemporaryDirectory() as tmp:
            # ワークスペースを初期化します
            root = Path(tmp)
            _setup_temp_workspace(root)
            # 状態JSONパスを設定します
            state_path = root / "docs" / "reports" / "daemon_state.json"

            # エフェメラルポートでGUIサーバーを起動します
            server = create_gui_http_server(
                repo_root=root,
                host="127.0.0.1",
                port=0,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 実バインドポートを取得します
            bound_port = server.server_address[1]
            # ベースURLを構築します
            base_url = f"http://127.0.0.1:{bound_port}"
            # サーバースレッドをデーモン起動します
            srv_thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
            srv_thread.start()

            # 確実にサーバーとサブプロセスを後始末するためtryブロックで囲みます
            try:
                # 1. GET /healthz が200を返し、check_gui_server_health もTrueを返すことを確認します
                self.assertTrue(check_gui_server_health(host="127.0.0.1", port=bound_port))

                # 2. GET /api/v1/daemon/status が初期状態STOPPEDを返すことを確認します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/daemon/status", headers={"Authorization": "Bearer test-gui-tok-dc"}), timeout=5) as resp:
                    # JSONを解析します
                    st_init = json.loads(resp.read().decode("utf-8"))
                    self.assertFalse(st_init["running"])
                    self.assertEqual(st_init["state"], "STOPPED")
                    self.assertTrue(st_init["background_persists_on_window_close"])

                # 3. 不正Originからの POST /api/v1/daemon/start が403で拒否されることを確認します
                bad_origin_req = urllib.request.Request(
                    f"{base_url}/api/v1/daemon/start",
                    data=b"{}",
                    headers={"Content-Type": "application/json", "Origin": "https://evil.example.com", "Authorization": "Bearer test-gui-tok-dc"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as err_403:
                    urllib.request.urlopen(bad_origin_req, timeout=5)
                self.assertEqual(err_403.exception.code, 403)

                # 4. 不正パラメータを含む POST /api/v1/daemon/start が400(ERR-VAL-006)で拒否されることを確認します
                bad_param_req = urllib.request.Request(
                    f"{base_url}/api/v1/daemon/start",
                    data=json.dumps({"agent_provider": "antigravity; echo pwn"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-dc"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as err_400:
                    urllib.request.urlopen(bad_param_req, timeout=5)
                self.assertEqual(err_400.exception.code, 400)

                # 5. 正常パラメータで実サブプロセスデーモンを起動（シミュレーション・正本設定継承）します
                start_req = urllib.request.Request(
                    f"{base_url}/api/v1/daemon/start",
                    data=json.dumps(
                        {
                            "poll_interval_seconds": 5,
                            "max_concurrent_issues": 1,
                            "simulate_workers": True,
                            "fetch_github": False,
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-dc"},
                    method="POST",
                )
                with urllib.request.urlopen(start_req, timeout=5) as resp:
                    # 200応答と稼働状態を確認します
                    self.assertEqual(resp.status, 200)
                    started = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(started["running"])
                    self.assertEqual(started["state"], "RUNNING")
                    self.assertIsInstance(started["pid"], int)

                # 6. 稼働中の二重起動リクエストが409(ERR-VAL-007)で拒否されることを確認します
                dup_req = urllib.request.Request(
                    f"{base_url}/api/v1/daemon/start",
                    data=b"{}",
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-dc"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as err_409:
                    urllib.request.urlopen(dup_req, timeout=5)
                self.assertEqual(err_409.exception.code, 409)

                # 少し待機して標準出力ログがリングバッファへ収集されることを確認します
                time.sleep(0.6)
                # status取得でマスク済みログが含まれることを確認します
                with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/daemon/status", headers={"Authorization": "Bearer test-gui-tok-dc"}), timeout=5) as resp:
                    mid_stat = json.loads(resp.read().decode("utf-8"))
                    self.assertGreaterEqual(len(mid_stat["recent_logs"]), 1)

                # 7. POST /api/v1/daemon/stop でグレースフル安全終了を要求し、STOPPEDへ戻ることを確認します
                stop_req = urllib.request.Request(
                    f"{base_url}/api/v1/daemon/stop",
                    data=json.dumps({"force": False, "confirmed": False}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer test-gui-tok-dc"},
                    method="POST",
                )
                with urllib.request.urlopen(stop_req, timeout=5) as resp:
                    self.assertEqual(resp.status, 200)

                # 最大5秒間ポロリングしてプロセスが安全終了完了したことを確認します
                stopped_ok = False
                for _ in range(25):
                    # 状態を再確認します
                    with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/v1/daemon/status", headers={"Authorization": "Bearer test-gui-tok-dc"}), timeout=5) as resp:
                        curr_stat = json.loads(resp.read().decode("utf-8"))
                        if not curr_stat["running"] and curr_stat["state"] == "STOPPED":
                            # 停止完了を記録してループを抜けます
                            stopped_ok = True
                            break
                    # 短時間待機します
                    time.sleep(0.2)
                self.assertTrue(stopped_ok, "デーモンが安全終了しませんでした")
            finally:
                # 万一サブプロセスが残存していた場合は確実に停止します
                try:
                    stop_managed_daemon(repo_root=root, state_json_path=state_path, force=True, confirmed=True, graceful_timeout_seconds=0.0)
                except Exception:
                    pass
                # HTTPサーバーを停止して閉じます
                server.shutdown()
                server.server_close()


# @test TEST-ST-020
# PWA Manifest・アイコン・SCR-012・OS別ランチャー・セキュリティ禁止事項の総合テストクラスです
class TestDesktopLauncherAndDaemonControlSystem(unittest.TestCase):
    # PWA ManifestとアイコンファイルおよびSCR-012 SPA要素を検証します
    def test_manifest_icons_and_scr012_assets(self) -> None:
        # manifest.json の構文とstandalone表示設定を確認します
        manifest_path = REPO_ROOT / "gui" / "manifest.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest.get("display"), "standalone")
        self.assertEqual(manifest.get("start_url"), "/")

        # SVG/PNG/ICOアイコンがすべて実在することを確認します
        for icon_name in ("app-icon.svg", "app-icon.png", "app-icon.ico"):
            # ファイルサイズ0より大きいことを確認します
            icon_file = REPO_ROOT / "gui" / "icons" / icon_name
            self.assertTrue(icon_file.is_file(), f"{icon_name} が存在しません")
            self.assertGreater(icon_file.stat().st_size, 0)

        # HTML/JSにSCR-012とmanifestリンクおよびデーモン制御関数が存在することを確認します
        html_text = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        self.assertIn('href="/manifest.json"', html_text)
        self.assertIn('data-screen-id="SCR-012"', html_text)
        self.assertIn("btn-daemon-start", html_text)
        self.assertIn("btn-daemon-stop", html_text)
        for fn_tag in ("FN-AUT-099", "FN-AUT-100", "FN-AUT-101", "FN-AUT-102"):
            # JS内追跡タグ存在を確認します
            self.assertIn(fn_tag, js_text)

    # OS別ランチャー・dev.ps1/dev.sh・取扱説明書およびPII/パス非混入を検証します
    def test_launchers_dev_scripts_manual_and_security_scan(self) -> None:
        # ランチャーおよびショートカット作成スクリプトがすべて存在することを確認します
        rel_files = [
            "scripts/daemon_process_manager.py",
            "scripts/gui_desktop_launcher.py",
            "scripts/launch_gui_desktop.ps1",
            "scripts/launch_gui_desktop.vbs",
            "scripts/install_desktop_shortcut.ps1",
            "scripts/launch_gui_desktop.sh",
            "scripts/install_desktop_shortcut.sh",
            "dev.ps1",
            "dev.sh",
        ]
        # ホスト固有パス・ハングル文字禁止パターンを構築します
        host_re = re.compile("(?:/Us" + "ers/|/ho" + "me/[A-Za-z]|[A-Za-z]:\\\\" + "Us" + "ers\\\\)")
        hangul_re = re.compile(r"[\uac00-\ud7a3]")

        # 全対象ファイルを走査して存在とセキュリティ準拠を確認します
        for rel_p in rel_files:
            # ファイルパスを取得します
            f_path = REPO_ROOT / rel_p
            self.assertTrue(f_path.is_file(), f"{rel_p} が存在しません")
            body = f_path.read_text(encoding="utf-8")
            self.assertIsNone(host_re.search(body), f"{rel_p} にホスト絶対パスが検出されました")
            self.assertIsNone(hangul_re.search(body), f"{rel_p} にハングル文字が検出されました")

        # dev.ps1 / dev.sh に gui-app および install-shortcut サブコマンドがあることを確認します
        for dev_file in ("dev.ps1", "dev.sh"):
            # スクリプト全文をUTF-8として読み込みます
            dev_body = (REPO_ROOT / dev_file).read_text(encoding="utf-8")
            # gui-appサブコマンド定義の存在を検証します
            self.assertIn("gui-app", dev_body)
            # install-shortcutサブコマンド定義の存在を検証します
            self.assertIn("install-shortcut", dev_body)

        # dev.ps1がPowerShell子スクリプトへ@RemainingArgsを直接スプラッティングしないことを検証します
        dev_ps1_body = (REPO_ROOT / "dev.ps1").read_text(encoding="utf-8")
        # install_desktop_shortcut.ps1への@RemainingArgs直渡し禁止を確認します
        self.assertIsNone(re.search(r"install_desktop_shortcut\.ps1[^\r\n]*@RemainingArgs", dev_ps1_body))
        # launch_gui_desktop.ps1への@RemainingArgs直渡し禁止を確認します
        self.assertIsNone(re.search(r"launch_gui_desktop\.ps1[^\r\n]*@RemainingArgs", dev_ps1_body))
        # ハッシュテーブルスプラッティング(@shortcutParams / @guiParams)の利用を検証します
        self.assertIn("@shortcutParams", dev_ps1_body)
        self.assertIn("@guiParams", dev_ps1_body)

        # Windows PowerShell 5.1日本語文字化け防止のため対象3ファイルがUTF-8 BOM付きであることを検証します
        for ps1_rel in ("dev.ps1", "scripts/install_desktop_shortcut.ps1", "scripts/launch_gui_desktop.ps1"):
            # 対象PS1ファイルをバイナリとして読み込み先頭BOMバイトを検査します
            self.assertTrue((REPO_ROOT / ps1_rel).read_bytes().startswith(b"\xef\xbb\xbf"), f"{ps1_rel} にUTF-8 BOMがありません")

        # 日本語WindowsのCP932 wscript.exeで改行飲み込みを防ぐためVBSが純粋ASCIIであることを検証します
        vbs_bytes = (REPO_ROOT / "scripts" / "launch_gui_desktop.vbs").read_bytes()
        # すべてのバイトがASCII範囲(128未満)であることを検証します
        self.assertTrue(all(b < 128 for b in vbs_bytes), "launch_gui_desktop.vbs に非ASCIIバイトが含まれています")
        # VBS内に起動先存在確認とPS1呼び出しが含まれることを検証します
        vbs_text = vbs_bytes.decode("ascii")
        # FileExistsによる未存在時のエラー通知有無を確認します
        self.assertIn("FileExists", vbs_text)
        # launch_gui_desktop.ps1呼び出し有無を確認します
        self.assertIn("launch_gui_desktop.ps1", vbs_text)

        # PS1極薄ランチャー（案A-Unified）がPythonを起動せずSSOTポートと/healthzのみ参照することを検証します
        launch_ps1_body = (REPO_ROOT / "scripts" / "launch_gui_desktop.ps1").read_text(encoding="utf-8-sig")
        # 単一設定SSOT参照の存在を確認します
        self.assertIn("autonomous_config.json", launch_ps1_body)
        # /healthz疎通確認の存在を確認します
        self.assertIn("/healthz", launch_ps1_body)
        # 裏プロセス起動（gui_desktop_launcher.py）が撤去済みであることを確認します
        self.assertNotIn("gui_desktop_launcher.py", launch_ps1_body)

        # 運用取扱説明書スライドへ反映されていることを確認します
        manual_text = (
            REPO_ROOT / "slides" / "D01-000002_24H365D自律開発運用取扱説明書" / "D01-000002_24H365D自律開発運用取扱説明書.md"
        ).read_text(encoding="utf-8")
        self.assertIn("【運用GUI③】", manual_text)
        self.assertIn("SCR-012", manual_text)


# @test TEST-IT-015
# GUIサーバー鮮度/healthz・停止再起動API保護・ランチャーstop統合・host-hybrid実効ポリシー連動の結合テストクラスです
class TestGuiServerLifecycleAndHostHybridIntegration(unittest.TestCase):
    # テスト前にレジストリ状態を初期化します
    def setUp(self) -> None:
        # レジストリロックを取得します
        with _REGISTRY.lock:
            # 既存プロセスハンドルを初期化します
            _REGISTRY.process = None
            # リポジトリルートを初期化します
            _REGISTRY.repo_root = None
            # 起動オプションを初期化します
            _REGISTRY.options = {}
            # 停止要求状態をクリアします
            _REGISTRY.stop_requested_monotonic = None

    # /healthz 鮮度メタデータ非PII応答、停止/再起動APIの認証・Origin・409保護、およびランチャーstop統合を検証します
    def test_healthz_freshness_and_server_shutdown_restart_api_and_cli(self) -> None:
        # 一時ワークスペースを構築して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを作成します
            root = Path(tmp_dir)
            # 最小設定ファイルを配置します
            _setup_temp_workspace(root)

            # トークン認証有効状態でループバックGUIサーバーを起動します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-token-47"}, clear=False):
                # サーバーインスタンスを生成します
                server = create_gui_http_server(
                    repo_root=root,
                    host="127.0.0.1",
                    port=0,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [],
                    github_prs_fetcher=lambda _rid: [],
                )
                # 割り当てポートを取得します
                port_num = int(server.server_address[1])
                # ベースURLを構築します
                base_url = f"http://127.0.0.1:{port_num}"
                # バックグラウンドスレッドで待受を開始します
                srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
                # スレッドを開始します
                srv_thread.start()
                try:
                    # 1. GET /healthz が鮮度署名と非PIIダイジェストを返しホスト絶対パスを含まないことを検証します
                    health_info = get_gui_server_health_info(host="127.0.0.1", port=port_num)
                    # 非None辞書であることを確認します
                    self.assertIsNotNone(health_info)
                    # 必須フィールドと鮮度署名を検証します
                    self.assertEqual(health_info["status"], "ok")
                    self.assertTrue(health_info["token_auth_enabled"])
                    self.assertTrue(health_info["shutdown_supported"])
                    self.assertEqual(health_info["code_signature"], compute_gui_server_code_signature(root))
                    self.assertEqual(health_info["repo_root_digest"], compute_repo_root_digest(root))
                    # 生のワークスペースパスが露出していないことを確認します
                    self.assertNotIn(str(root), json.dumps(health_info, ensure_ascii=False))

                    # 2. 未認証POST /api/v1/server/shutdown が HTTP 401 (ERR-VAL-006) で拒否されることを検証します
                    unauth_req = urllib.request.Request(
                        f"{base_url}/api/v1/server/shutdown",
                        data=b'{"confirmed": true}',
                        headers={"Content-Type": "application/json", "Origin": base_url},
                        method="POST",
                    )
                    # 401エラー送出を確認します
                    with self.assertRaises(urllib.error.HTTPError) as ctx_401:
                        # リクエストを送信します
                        urllib.request.urlopen(unauth_req, timeout=3)
                    # ステータス401を検証します
                    self.assertEqual(ctx_401.exception.code, 401)

                    # 3. 不正Origin POST /api/v1/server/restart が HTTP 403 (ERR-VAL-006) で拒否されることを検証します
                    bad_origin_req = urllib.request.Request(
                        f"{base_url}/api/v1/server/restart",
                        data=b'{"confirmed": true}',
                        headers={
                            "Content-Type": "application/json",
                            "Authorization": "Bearer test-gui-token-47",
                            "Origin": "https://evil.example.com",
                        },
                        method="POST",
                    )
                    # 403エラー送出を確認します
                    with self.assertRaises(urllib.error.HTTPError) as ctx_403:
                        # リクエストを送信します
                        urllib.request.urlopen(bad_origin_req, timeout=3)
                    # ステータス403を検証します
                    self.assertEqual(ctx_403.exception.code, 403)

                    # 4. デーモン稼働中かつ confirmed=False の停止・再起動が HTTP 409 (ERR-VAL-007) で遮断されることを検証します
                    with mock.patch(
                        "autonomous_gui_server.get_daemon_runtime_status",
                        return_value={"running": True, "state": "RUNNING", "pid": 424242, "execution_mode": "host-hybrid"},
                    ):
                        # 未確認停止リクエストを構築します
                        conflict_req = urllib.request.Request(
                            f"{base_url}/api/v1/server/shutdown",
                            data=b'{"confirmed": false}',
                            headers={
                                "Content-Type": "application/json",
                                "Authorization": "Bearer test-gui-token-47",
                            },
                            method="POST",
                        )
                        # 409衝突エラーを検証します
                        with self.assertRaises(urllib.error.HTTPError) as ctx_409:
                            # リクエストを送信します
                            urllib.request.urlopen(conflict_req, timeout=3)
                        # ステータス409とエラーコードERR-VAL-007を確認します
                        self.assertEqual(ctx_409.exception.code, 409)
                        # 応答本文のJSONを解析します
                        err_body = json.loads(ctx_409.exception.read().decode("utf-8"))
                        # ERR-VAL-007であることを検証します
                        self.assertEqual(err_body["error_code"], "ERR-VAL-007")

                    # 5. gui_desktop_launcher CLIの stop サブコマンドが稼働中GUIサーバーを安全停止することを検証します
                    rc = launcher_main(["stop", "--repo-root", str(root), "--host", "127.0.0.1", "--port", str(port_num), "--confirmed", "--timeout", "5"])
                    # 終了コード0で停止完了することを確認します
                    self.assertEqual(rc, 0)
                    # /healthz が応答停止していることを確認します
                    self.assertIsNone(get_gui_server_health_info(host="127.0.0.1", port=port_num, timeout_sec=0.5))
                finally:
                    # サーバーが万一稼働中なら確実に停止します
                    server.shutdown()
                    # ソケットを解放します
                    server.server_close()

    # runtime_daemonのexecution_mode=="host-hybrid"連動による誤隔離防止と厳格検査維持を検証します
    def test_evaluate_sessions_uses_runtime_execution_mode_for_host_hybrid(self) -> None:
        # 一時ワークスペースを構築して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを作成します
            root = Path(tmp_dir)
            # 設定を初期化します
            _setup_temp_workspace(root)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 正常localセッション定義を準備します
            base_state = {
                "active_sessions": [
                    {
                        "session_id": "stateless-stage_a-issue-47-ROLE-PM",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 47,
                        "env_type": "local",
                        "worktree_rel_path": "./",
                        "runtime_state": "RUNNING",
                        "pid": os.getpid(),
                    }
                ],
                "in_progress_issues": [47],
                "escalated_issues": [],
                "sandbox_events": [],
            }
            # サンドボックスポリシーを定義します
            policy = {"require_docker_isolation": True, "allow_host_local_mode": False, "auto_quarantine_on_escape": True}
            # リポジトリエントリを定義します
            repo_entry = {"repo_id": "N-Y-Public/marp-slide-mcp", "model_name": "Gemini 3.8"}

            # 1. ブリッジ変数未設定でも runtime_daemon.execution_mode=="host-hybrid" 時は第2層WARNINGとなり誤隔離しないことを検証します
            with mock.patch.dict(os.environ, {}, clear=False):
                # ブリッジ変数を一時除去します
                os.environ.pop("AUTONOMOUS_HOST_HYBRID_BRIDGE", None)
                # セッションを評価します
                inspected_hybrid, _st1, _act1, mutated1 = _evaluate_sessions_with_auto_quarantine(
                    repo_root=root,
                    repo_id="N-Y-Public/marp-slide-mcp",
                    repo_entry=repo_entry,
                    repo_state=base_state,
                    repo_state_path=state_path,
                    sandbox_policy=policy,
                    current_dt=datetime(2026, 12, 7, 1, 0, tzinfo=JST),
                    runtime_daemon={"execution_mode": "host-hybrid", "running": False},
                )
                # 第2層がWARNINGとなり非隔離であることを確認します
                self.assertEqual(inspected_hybrid[0]["health_status"], "WARNING")
                self.assertFalse(inspected_hybrid[0]["quarantined"])
                self.assertFalse(mutated1)

                # 2. docker-isolated 実行モード時は無許可localが引き続きERR-ENV-005で隔離されることを検証します
                inspected_docker, updated_docker, _act2, mutated2 = _evaluate_sessions_with_auto_quarantine(
                    repo_root=root,
                    repo_id="N-Y-Public/marp-slide-mcp",
                    repo_entry=repo_entry,
                    repo_state=base_state,
                    repo_state_path=state_path,
                    sandbox_policy=policy,
                    current_dt=datetime(2026, 12, 7, 1, 0, tzinfo=JST),
                    runtime_daemon={"execution_mode": "docker-isolated", "running": False},
                )
                # 脱獄検知および隔離されることを確認します
                self.assertEqual(inspected_docker[0]["health_status"], "ESCAPE_DETECTED")
                self.assertTrue(inspected_docker[0]["quarantined"])
                self.assertTrue(mutated2)
                self.assertEqual(updated_docker["sandbox_events"][0]["error_code"], "ERR-ENV-005")


# @test TEST-ST-027
# SCR-012-C07・dev.ps1/dev.sh・ランチャー再起動オプション・Q-09衛生の総合テストクラスです
class TestGuiServerControlUiAndScriptsSystem(unittest.TestCase):
    # SCR-012-C07 UI要素、dev.ps1/dev.shのgui-stop/gui-restart、および全変更対象ファイルのQ-09準拠を検証します
    def test_scr012_gui_server_controls_helper_scripts_and_q09_compliance(self) -> None:
        # 1. gui/index.html と gui/app.js と gui/styles.css に SCR-012-C07 の全UI要素・制御関数が存在することを検証します
        html_body = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        # JS全文を読み込みます
        js_body = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        # CSS全文を読み込みます
        css_body = (REPO_ROOT / "gui" / "styles.css").read_text(encoding="utf-8")
        # 必須HTML要素IDの存在を検査します
        for elem_id in (
            "scr-012-c07",
            "gui-server-pid",
            "gui-server-code-sig",
            "gui-server-exec-mode",
            "chk-gui-server-confirm",
            "chk-gui-server-stop-daemon",
            "btn-gui-server-restart",
            "btn-gui-server-shutdown",
            "gui-server-control-feedback",
        ):
            # HTML内に要素IDが含まれることを確認します
            self.assertIn(elem_id, html_body)
        # JSに専用制御関数と両APIエンドポイントが含まれることを確認します
        self.assertIn("handleGuiServerControlClick", js_body)
        self.assertIn("/api/v1/server/", js_body)
        # CSSにレイアウトクラスが含まれることを確認します
        self.assertIn(".gui-server-meta-grid", css_body)

        # 2. dev.ps1 と dev.sh に gui-stop / gui-restart、launch_gui_desktop.ps1 / .sh に再起動オプションが存在することを検証します
        for dev_rel in ("dev.ps1", "dev.sh"):
            # スクリプト本文を読み込みます
            dev_text = (REPO_ROOT / dev_rel).read_text(encoding="utf-8")
            # gui-stop と gui-restart が定義されていることを確認します
            self.assertIn("gui-stop", dev_text)
            self.assertIn("gui-restart", dev_text)
        # PowerShell極薄ランチャー（案A-Unified）の接続先URL引数・/healthz確認・--app起動を確認します
        thin_ps1 = (REPO_ROOT / "scripts" / "launch_gui_desktop.ps1").read_text(encoding="utf-8")
        self.assertIn("$Url", thin_ps1)
        self.assertIn("/healthz", thin_ps1)
        self.assertIn("--app=", thin_ps1)
        # BashランチャーのEXTRA_FLAGS引き継ぎを確認します
        self.assertIn("EXTRA_FLAGS", (REPO_ROOT / "scripts" / "launch_gui_desktop.sh").read_text(encoding="utf-8"))

        # 3. 変更対象全ファイルにホスト絶対パスおよびハングル文字が混入していないことを検証します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 検査対象ファイル相対パス一覧を定義します
        checked_files = (
            "scripts/sandbox_monitor.py",
            "scripts/autonomous_gui_server.py",
            "scripts/gui_desktop_launcher.py",
            "scripts/launch_gui_desktop.ps1",
            "scripts/launch_gui_desktop.sh",
            "dev.ps1",
            "dev.sh",
            "gui/index.html",
            "gui/app.js",
            "gui/styles.css",
        )
        # 各ファイルのQ-09違反ゼロを検証します
        for rel_path in checked_files:
            # ファイル全文をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を検証します
            self.assertIsNone(host_path_re.search(content), f"{rel_path} にホスト絶対パスが検出されました")
            # ハングル非混入を検証します
            self.assertIsNone(hangul_re.search(content), f"{rel_path} にハングル文字が検出されました")


# @test TEST-IT-016
# デーモン起動パラメータの正本設定参照・上書き拒否・SSOT起動・ステータス照会結合テストクラスです
class TestDaemonProcessManagerModelAndThinkingIntegration(unittest.TestCase):
    # パラメータ検証・上書きキー拒否・preflightカタログ・?provider=切替・shell=False引数非付与を検証します
    def test_validate_preflight_status_and_start_managed_daemon_model_args(self) -> None:
        # 一時リポジトリディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # リポジトリルートを設定します
            root = Path(tmp_dir)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 正本SSOT設定ファイル（gemini-4-carbon / xhigh）を配置します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "daemon": {
                            "poll_interval_seconds": 15,
                            "branch_strategy": "local_stacked",
                        },
                        "repositories": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "enabled": True,
                                "max_concurrent_issues": 1,
                                "active_agent_provider": "antigravity",
                                "model_name": "gemini-4-carbon",
                                "thinking_level": "xhigh",
                                "state_file_path": "docs/reports/daemon_state.json",
                                "stage_agents": {},
                            }
                        ],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            # 実行フラグのみの起動パラメータが正本設定を参照して検証通過することを確認します
            validated = validate_daemon_start_params(
                repo_root=root,
                raw_params={
                    "poll_interval_seconds": 15,
                    "max_concurrent_issues": 1,
                    "simulate_workers": True,
                    "fetch_github": False,
                },
            )
            # 正本参照のモデル・思考レベル・継承モードを確認します
            self.assertEqual(validated["model_name"], "gemini-4-carbon")
            self.assertEqual(validated["thinking_level"], "xhigh")
            self.assertEqual(validated["override_mode"], "ssot_config")

            # HC-72-02 案B-1: 起動API側への agent_provider / model_name / thinking_level 上書き指定が ERR-VAL-006 で拒否されることを確認します
            for bad_payload in (
                {"agent_provider": "antigravity"},
                {"model_name": "gemini-4-neon"},
                {"thinking_level": "high"},
                {"agent_provider": "claude-code", "model_name": "sonnet;rm", "thinking_level": "default"},
            ):
                # ValueError送出を検証します
                with self.assertRaises(ValueError) as exc_ctx:
                    # 検証を呼び出します
                    validate_daemon_start_params(repo_root=root, raw_params=bad_payload)
                self.assertIn("ERR-VAL-006", str(exc_ctx.exception))

            # build_daemon_preflight_reportにprovider_catalogが含まれることを確認します
            preflight = build_daemon_preflight_report(repo_root=root, agent_provider="claude-code")
            # カタログ構造を検証します
            self.assertIn("provider_catalog", preflight)
            self.assertIn("claude-code", preflight["provider_catalog"])
            self.assertEqual(preflight["agent_provider"], "claude-code")

            # get_daemon_runtime_statusがagent_provider切替照会に対応し不正プロバイダを拒否することを確認します
            status_claude = get_daemon_runtime_status(repo_root=root, agent_provider="claude-code")
            self.assertEqual(status_claude["preflight"]["agent_provider"], "claude-code")
            with self.assertRaises(ValueError):
                # 不正プロバイダを拒否します
                get_daemon_runtime_status(repo_root=root, agent_provider="bad;provider")

            # start_managed_daemonがshell=Falseかつ--agent-provider/--model-name/--thinking-level非付与で起動し正本値をstarted_optionsへ記録することを確認します
            captured_cmd: List[str] = []
            # shellフラグ記録用変数です
            captured_kwargs: Dict[str, Any] = {}
            # テスト中のプロセス継続を模擬するイベントです
            proc_done_evt = threading.Event()

            # 稼働中モックプロセスオブジェクトを生成する関数です
            def _fake_popen(cmd: List[str], **kwargs: Any) -> Any:
                # コマンド配列を保持します
                captured_cmd.extend(cmd)
                # Popen引数を保持します
                captured_kwargs.update(kwargs)
                # モックプロセスを返却します
                proc = mock.MagicMock()
                # PIDを設定します
                proc.pid = 43210
                # 終了していない状態を模擬します
                proc.poll.return_value = None
                # 標準出力をNoneとします
                proc.stdout = None
                # 解放イベントまで待機させて稼働中状態を維持します
                proc.wait.side_effect = lambda: (proc_done_evt.wait(timeout=2.0), 0)[1]
                # 返却します
                return proc

            # レジストリ状態をクリアしてから起動テストを行います
            _REGISTRY.process = None
            _REGISTRY.options = {}
            _REGISTRY.log_buffer.clear()
            # テスト用の状態JSONパスを準備します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 後始末を確実に実行します
            try:
                # デーモン起動を実行します
                start_res = start_managed_daemon(
                    repo_root=root,
                    raw_params={
                        "poll_interval_seconds": 15,
                        "max_concurrent_issues": 1,
                        "simulate_workers": True,
                        "fetch_github": False,
                    },
                    state_json_path=state_path,
                    popen_fn=_fake_popen,
                )
                # shell=Falseおよび上書き3引数が非付与であることを検証します
                self.assertFalse(captured_kwargs.get("shell", True))
                self.assertNotIn("--agent-provider", captured_cmd)
                self.assertNotIn("--model-name", captured_cmd)
                self.assertNotIn("--thinking-level", captured_cmd)
                self.assertEqual(start_res["started_options"]["override_mode"], "ssot_config")
                self.assertEqual(start_res["started_options"]["model_name"], "gemini-4-carbon")
                self.assertEqual(start_res["started_options"]["thinking_level"], "xhigh")
                # ログバッファにも正本モデル・思考レベルが出力されたことを確認します
                after_status = get_daemon_runtime_status(repo_root=root, state_json_path=state_path)
                self.assertTrue(any("model=gemini-4-carbon" in line and "thinking=xhigh" in line for line in after_status["recent_logs"]))
            finally:
                # 待機中のモック待機スレッドを解放します
                proc_done_evt.set()
                # 後始末としてレジストリとロックを掃除します
                _REGISTRY.process = None
                _REGISTRY.cleanup_stale_files(
                    _REGISTRY.pid_lock_path(root.resolve(), state_path),
                    _REGISTRY.stop_signal_path(root.resolve(), state_path),
                )


# @test TEST-IT-040
# PBI-065: CLI直接起動デーモンによるdaemon.pid.json登録・GUI可視化(RUNNING)・409重複拒否・終了解放の結合テストクラスです
class TestCliDaemonSsotVisibilityAndLockIntegration(unittest.TestCase):
    # CLI起動中にGUIがRUNNING/managed_by_gui=Falseを認識し、GUI起動要求を409 ERR-VAL-007で拒否し、終了後に解放されることを検証します
    def test_cli_daemon_registers_ssot_lock_visible_to_gui_blocks_duplicate_and_releases(self) -> None:
        _gtp1 = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-dl"}, clear=False)
        _gtp1.start()
        self.addCleanup(_gtp1.stop)
        # テンプレート複製用標準ライブラリと日時タイムゾーンライブラリをインポートします
        import shutil
        from datetime import datetime, timedelta, timezone
        # デーモン本体とGUI HTTPハンドラをインポートします
        import autonomous_daemon
        # GUIサーバーHTTPリクエストハンドラをインポートします
        from autonomous_gui_server import handle_gui_http_request
        # 日本標準時タイムゾーンを定義します
        tz_jst = timezone(timedelta(hours=9))

        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを生成します
            root = Path(tmp_dir)
            # テンプレートディレクトリを作成して定時日報・週報テンプレートを配置します
            (root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md", root / "docs" / "templates" / "tpl_96_daily_report.md")
            shutil.copy2(REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md", root / "docs" / "templates" / "tpl_97_weekly_report.md")
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 最小設定ファイルを配置します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                        "daemon": {"branch_strategy": "local_stacked"},
                    }
                ),
                encoding="utf-8",
            )
            # 状態ファイルとロックファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # ロックファイルパスを定義します
            lock_path = root / "docs" / "reports" / "daemon.pid.json"
            # デーモン稼働中を捕捉・開放するための同期イベントを準備します
            entered_evt = threading.Event()
            # テスト検証完了を通知する解放イベントを準備します
            release_evt = threading.Event()
            # バックグラウンド実行エラー保持用リストです
            bg_errors: List[Exception] = []

            # 1サイクル目のIssue取得フックでデーモン稼働中の外部観測タイミングを作ります
            def _sync_github_fetcher() -> List[Dict[str, Any]]:
                # GUI側の検査開始を許可します
                entered_evt.set()
                # テスト検証が完了するまで待機します
                release_evt.wait(timeout=10.0)
                # Issueなしとして安全にサイクルを完了させます
                return []

            # CLI直接起動相当のrun_master_orchestrator_daemonを別スレッドで実行します
            def _run_cli_daemon() -> None:
                # 実行中例外を捕捉して記録します
                try:
                    # CLI経由で1サイクル実行します（定時生成枠外時刻10:00 JSTを固定指定します）
                    autonomous_daemon.run_master_orchestrator_daemon(
                        repo_root=root,
                        issues=None,
                        state_json_path=state_path,
                        max_iterations=1,
                        poll_interval_seconds=0.0,
                        now_jst_provider=lambda _i: datetime(2026, 12, 19, 10, 0, tzinfo=tz_jst),
                        github_fetcher=_sync_github_fetcher,
                        allow_builtin_fallback=True,
                        verbose=False,
                        branch_strategy="local_stacked",
                    )
                except Exception as exc:
                    # 例外を記録します
                    bg_errors.append(exc)

            # デーモンスレッドを開始します
            worker_thread = threading.Thread(target=_run_cli_daemon, daemon=True)
            # スレッドを起動します
            worker_thread.start()
            # デーモンがSSOTロック獲得済みサイクルに入ったことを待機します
            self.assertTrue(entered_evt.wait(timeout=5.0))
            # ロックファイル解放待機中のクリーンアップをfinallyで保証します
            try:
                # 1. daemon.pid.jsonが生成されmanaged_by_gui=Falseおよび現在PIDが記録されていることを確認します
                self.assertTrue(lock_path.is_file())
                # ロックJSONを読み込みます
                lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
                # PID・管理フラグ・オプションを検証します
                self.assertEqual(lock_data["pid"], os.getpid())
                self.assertFalse(lock_data["managed_by_gui"])
                self.assertEqual(lock_data["options"]["branch_strategy"], "local_stacked")

                # 2. GUI /api/v1/daemon/status が CLI起動中デーモンを RUNNING / managed_by_gui=False として認識することを確認します
                st_code, _st_ct, st_body, _st_hdr = handle_gui_http_request(
                    repo_root=root,
                    state_json_path=state_path,
                    method="GET",
                    raw_path="/api/v1/daemon/status",
                    headers={"Authorization": "Bearer test-gui-tok-dl"},
                    body_bytes=b"",
                )
                # HTTP 200およびRUNNING・managed_by_gui=Falseを検証します
                self.assertEqual(st_code, 200)
                # ステータス辞書をパースします
                st_json = json.loads(st_body.decode("utf-8"))
                # running=Trueおよびstate=RUNNING・PID一致・managed_by_gui=Falseを確認します
                self.assertTrue(st_json["running"])
                self.assertEqual(st_json["state"], "RUNNING")
                self.assertEqual(st_json["pid"], os.getpid())
                self.assertFalse(st_json["managed_by_gui"])

                # 3. CLI稼働中にGUI POST /api/v1/daemon/start を行うと 409 ERR-VAL-007 で二重起動拒否されることを確認します
                dup_code, _dup_ct, dup_body, _dup_hdr = handle_gui_http_request(
                    repo_root=root,
                    state_json_path=state_path,
                    method="POST",
                    raw_path="/api/v1/daemon/start",
                    headers={"Authorization": "Bearer test-gui-tok-dl"},
                    body_bytes=json.dumps({"simulate_workers": True, "fetch_github": False}).encode("utf-8"),
                )
                # HTTP 409およびERR-VAL-007を検証します
                self.assertEqual(dup_code, 409)
                self.assertEqual(json.loads(dup_body.decode("utf-8"))["error_code"], "ERR-VAL-007")
            finally:
                # バックグラウンドデーモンへ完了進行を許可します
                release_evt.set()
                # スレッド終了を待機します
                worker_thread.join(timeout=5.0)

            # 背景例外がなく、終了後にdaemon.pid.jsonが自動解放されていることを確認します
            self.assertEqual(bg_errors, [])
            self.assertFalse(lock_path.is_file())


# スクリプト直接実行時のテストランナーエントリポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
