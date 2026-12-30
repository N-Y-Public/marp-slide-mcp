#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @test TEST-UT-080 TEST-UT-081 TEST-UT-082 TEST-UT-083 TEST-UT-084 TEST-IT-061 TEST-IT-062 TEST-IT-063 TEST-IT-064 TEST-ST-075 TEST-ST-076 TEST-ST-077 TEST-ST-078
"""PBI-094 Oracle Cloud Always Free 自律開発運用基盤・堅牢化機能の自動検証テストです。"""

# JSON直列化および検証用モジュールを読み込みます
import json
# 複数プロセス並行検証用モジュールを読み込みます
import multiprocessing
# OS環境・権限・シグナル制御モジュールを読み込みます
import os
# 正規表現検査モジュールを読み込みます
import re
# コマンド探索用モジュールを読み込みます
import shutil
# シグナル定数モジュールを読み込みます
import signal
# 既存設定ファイルおよびテスト用サブプロセス実行モジュールを読み込みます
import stat
# サブプロセス起動・構文検査用モジュールを読み込みます
import subprocess
# パス操作用モジュールを読み込みます
import sys
# 一時ディレクトリ作成用モジュールを読み込みます
import tempfile
# スレッド実行用モジュールを読み込みます
import threading
# 時刻計測および待機用モジュールを読み込みます
import time
# 標準ユニットテストフレームワークを読み込みます
import unittest
# HTTP実通信検証用モジュールを読み込みます
import urllib.error
# HTTP実リクエスト送信用モジュールを読み込みます
import urllib.request
# モック差し替え用モジュールを読み込みます
from unittest import mock
# パスオブジェクト型を読み込みます
from pathlib import Path
# 型注釈を読み込みます
from typing import Any, Dict, List

# リポジトリルート相対パスを解決します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 検証対象の設定SSOTを読み込みます
import autonomous_config_ssot as acs  # noqa: E402
# 検証対象の共通ランタイムSSOTを読み込みます
import harness_runtime_ssot as hrs  # noqa: E402
# 検証対象のサンドボックス監視・PIDロックを読み込みます
import sandbox_monitor as sm  # noqa: E402
# 検証対象の自律開発デーモンを読み込みます
import autonomous_daemon as ad  # noqa: E402
# 検証対象のGUIサーバーを読み込みます
import autonomous_gui_server as gui  # noqa: E402


# 2プロセス並行テストでJSON更新・ログ追記を行うワーカー関数です
def _concurrent_state_and_log_worker(state_dir_str: str, worker_id: int, iterations: int, barrier: Any, result_queue: Any) -> None:
    # 状態ディレクトリPathを復元します
    state_dir = Path(state_dir_str)
    # 共有カウンターJSONファイルパスです
    counter_path = state_dir / "shared_counter.json"
    # 共有ログファイルパスです
    log_path = state_dir / "shared.log"
    # PIDロック取得成否を記録します
    pid_acquired = False
    # 2プロセス間で同時PIDロック取得競合を確認します
    pid_lock_path = state_dir / "daemon.pid.json"
    # 両プロセスが揃うまで待機してから同時取得を試行します
    barrier.wait(timeout=10)
    # 例外時は未取得として扱います
    try:
        # 一瞬保持できるようロックを試行します
        sm.acquire_daemon_pid_lock(pid_lock_path, pid=os.getpid())
        # 取得成功を記録します
        pid_acquired = True
    except RuntimeError:
        # 他プロセス保持中は期待通り失敗します
        pid_acquired = False
    # 勝者PIDが生存したまま敗者の試行が完了するまで同期待機します
    barrier.wait(timeout=10)
    # 各プロセスが指定回数ずつ更新と追記を行います
    for idx in range(iterations):
        # 排他ロック下でread-modify-writeを実行しLost Updateが発生しないことを確認します
        with hrs.harness_file_lock(state_dir, timeout_seconds=30.0):
            # 既存JSONを読み込みます
            current = json.loads(counter_path.read_text(encoding="utf-8")) if counter_path.is_file() else {"count": 0}
            # カウンターを1加算します
            current["count"] = int(current.get("count", 0)) + 1
            # 原子的置換で書き戻します
            sm._atomic_write_json(counter_path, current)
        # 世代ローテーション付きログ追記を実行します
        hrs.append_rotating_log_line(
            # 状態ルートです
            state_dir=state_dir,
            # ログ出力先です
            log_path=log_path,
            # 追記1行です
            line=f"worker={worker_id} seq={idx}",
            # 行上限を十分大きくして欠落件数を数えます
            max_lines=1000,
            # バイト上限を十分大きくします
            max_bytes=1024 * 1024,
        )
    # 結果を親プロセスへ返却します
    result_queue.put({"worker_id": worker_id, "pid_acquired": pid_acquired})


# PBI-094 の全受け入れ基準を検証するテストケースクラスです
class TestOracleCloudHarnessHardening(unittest.TestCase):
    # @test TEST-UT-080
    # MARP_HARNESS_STATE_DIR の境界検証（相対・..・NUL・非ディレクトリ拒否）を確認します
    def test_resolve_harness_state_dir_validation(self) -> None:
        # 一時作業ルートを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            root = Path(tmp)
            # 未設定時はrepo_root/docs/reportsへ解決されます
            default_dir = hrs.resolve_harness_state_dir(root, env={})
            # 既定パス一致を検証します
            self.assertEqual(default_dir, (root.resolve() / "docs" / "reports").resolve())
            # 正当な絶対ディレクトリは許可されます
            ext_dir = root / "external_state"
            # ディレクトリを作成します
            ext_dir.mkdir()
            # 解決結果を検証します
            self.assertEqual(hrs.resolve_harness_state_dir(root, env={"MARP_HARNESS_STATE_DIR": str(ext_dir)}), ext_dir.resolve())
            # 不正指定4パターンはすべてERR-VAL-006で拒否されます
            for bad_val in ("relative/path", f"{ext_dir}/../escape", "   ", f"{ext_dir}\x00bad"):
                # 例外送出を検証します
                with self.assertRaises(ValueError) as ctx:
                    # 検証呼び出しです
                    hrs.resolve_harness_state_dir(root, env={"MARP_HARNESS_STATE_DIR": bad_val})
                # エラーコード含有を検証します
                self.assertIn("ERR-VAL-006", str(ctx.exception))
            # ファイルパス指定時は拒否されます
            not_dir = root / "plain.txt"
            # ダミーファイルを作成します
            not_dir.write_text("x", encoding="utf-8")
            # 例外送出を検証します
            with self.assertRaises(ValueError) as ctx:
                # 検証呼び出しです
                hrs.resolve_harness_state_dir(root, env={"MARP_HARNESS_STATE_DIR": str(not_dir)})
            # エラーコード含有を検証します
            self.assertIn("ERR-VAL-006", str(ctx.exception))

    # @test TEST-UT-080 TEST-IT-061 TEST-ST-075
    # 2プロセス並行での排他ロック・PID競合・Lost Updateゼロ・ログ欠落ゼロ・ローテーションを確認します
    def test_cross_process_lock_and_rotation(self) -> None:
        # 一時状態ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            state_dir = Path(tmp) / "state"
            # ディレクトリを作成します
            state_dir.mkdir()
            # 結果受信用キューを生成します
            queue: Any = multiprocessing.Queue()
            # 2プロセス同時開始用バリアを生成します
            barrier: Any = multiprocessing.Barrier(2)
            # 各プロセスの反復回数です
            iters = 20
            # 2プロセスを生成して同時に開始します
            procs = [
                multiprocessing.Process(target=_concurrent_state_and_log_worker, args=(str(state_dir), i, iters, barrier, queue))
                for i in (1, 2)
            ]
            # 両プロセスを開始します
            for p in procs:
                # 起動します
                p.start()
            # 両プロセスの終了を待機します
            for p in procs:
                # 終了待機します
                p.join(timeout=30)
                # 正常終了コード0を確認します
                self.assertEqual(p.exitcode, 0)
            # 結果辞書を回収します
            results = [queue.get(timeout=5) for _ in procs]
            # 同時PIDロック取得成功は必ず1プロセスのみであることを検証します
            self.assertEqual(sum(1 for r in results if r["pid_acquired"]), 1)
            # カウンターが20*2=40でLost Updateゼロであることを検証します
            counter_data = json.loads((state_dir / "shared_counter.json").read_text(encoding="utf-8"))
            # 合計値一致を検証します
            self.assertEqual(counter_data["count"], iters * 2)
            # ログ行数が40行で欠落ゼロであることを検証します
            log_lines = (state_dir / "shared.log").read_text(encoding="utf-8").splitlines()
            # 行数一致を検証します
            self.assertEqual(len(log_lines), iters * 2)
            # ローテーション（行数上限・最大3世代）を検証します
            rot_log = state_dir / "rot.log"
            # 10行をmax_lines=2・max_generations=3で書き込みます
            for n in range(10):
                # 追記します
                hrs.append_rotating_log_line(state_dir, rot_log, f"entry-{n}", max_lines=2, max_bytes=1024, max_generations=3)
            # 現行および.1..3世代のみ存在し.4が存在しないことを確認します
            self.assertTrue(rot_log.is_file())
            # 世代1確認です
            self.assertTrue(rot_log.with_name("rot.log.1").is_file())
            # 世代2確認です
            self.assertTrue(rot_log.with_name("rot.log.2").is_file())
            # 世代3確認です
            self.assertTrue(rot_log.with_name("rot.log.3").is_file())
            # 世代4非存在確認です
            self.assertFalse(rot_log.with_name("rot.log.4").exists())

    # @test TEST-IT-061
    # ロック保持中のタイムアウトがERR-VAL-007でFail-Closedすることを確認します
    def test_harness_file_lock_timeout_fail_closed(self) -> None:
        # 一時状態ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            state_dir = Path(tmp) / "state"
            # ディレクトリを作成します
            state_dir.mkdir()
            # 別プロセスで1.5秒間ロックを保持させます
            holder = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    "import fcntl, sys, time; f=open(sys.argv[1],'a+'); fcntl.flock(f, fcntl.LOCK_EX); print('LOCKED', flush=True); time.sleep(1.5)",
                    str(state_dir / "harness_state.lock"),
                ],
                stdout=subprocess.PIPE,
                text=True,
            )
            try:
                # 保持開始通知を待ちます
                line = holder.stdout.readline().strip() if holder.stdout else ""
                # ロック取得済みを確認します
                self.assertEqual(line, "LOCKED")
                # 短タイムアウトでERR-VAL-007例外を検証します
                with self.assertRaises(RuntimeError) as ctx:
                    # 0.2秒待機でタイムアウトさせます
                    with hrs.harness_file_lock(state_dir, timeout_seconds=0.2, poll_interval_seconds=0.05):
                        # 到達不可です
                        pass
                # エラーコード含有を検証します
                self.assertIn("ERR-VAL-007", str(ctx.exception))
            finally:
                # 標準出力パイプを確実に閉じます
                if holder.stdout is not None:
                    # パイプクローズです
                    holder.stdout.close()
                # 保持プロセスを確実に終了回収します
                holder.terminate()
                # 回収待機します
                holder.wait(timeout=5)

    # @test TEST-IT-061 TEST-ST-075
    # execute_master_daemon_cycle内で例外が発生してもtry...finallyでロック解放されることを確認します（#54）
    def test_daemon_cycle_releases_locks_on_exception(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            repo = Path(tmp)
            # 状態JSONパスです
            state_path = repo / "state" / "daemon_state.json"
            # 状態親ディレクトリを作成します
            state_path.parent.mkdir(parents=True)
            # チェックポイント登録後に例外を送出するモックを用意します
            def _boom(*args: Any, **kwargs: Any) -> Any:
                # ラッパーが注入したトラッカー辞書を取得します
                tracker = kwargs["_cycle_tracker"]
                # 進行中状態辞書を準備します
                curr_state: Dict[str, Any] = {"in_progress_issues": [], "active_sessions": []}
                # トラッカーへIssue番号・状態参照・リポジトリIDを登録します
                tracker["issue_num"] = 54
                # 状態参照を設定します
                tracker["curr_state"] = curr_state
                # リポジトリIDを設定します
                tracker["repo_id"] = "N-Y-Public/marp-slide-mcp"
                # 実チェックポイント保存関数で進行中Issue/セッションを登録します
                ad.save_daemon_state_checkpoint(
                    curr_state,
                    state_path,
                    "N-Y-Public/marp-slide-mcp",
                    54,
                    current_stage="stage_a",
                    stage_status="RUNNING",
                )
                # 想定外例外を送出します
                raise RuntimeError("injected cycle crash")
            # 内部実装関数をモック差し替えしてtry...finally保護を検証します
            with mock.patch.object(ad, "_execute_master_daemon_cycle_impl", side_effect=_boom):
                # 例外がそのまま上位へ伝播することを確認します
                with self.assertRaises(RuntimeError):
                    # サイクルラッパーを呼び出します
                    ad.execute_master_daemon_cycle(
                        repo_root=repo,
                        issues=[{"number": 54, "title": "crash test", "body": ""}],
                        state_json_path=state_path,
                    )
            # 事後の状態JSONが読み込めてin_progress_issuesとactive_sessionsが空であることを確認します
            saved = json.loads(state_path.read_text(encoding="utf-8"))
            # 進行中Issue残留ゼロ確認です
            self.assertEqual(saved.get("in_progress_issues", []), [])
            # アクティブセッション残留ゼロ確認です
            self.assertEqual(saved.get("active_sessions", []), [])

    # @test TEST-UT-081 TEST-IT-062 TEST-ST-076
    # ワーカー／DoDサブプロセス環境変数に機密4変数が一切含まれないことを確認します（AC-3）
    def test_minimal_worker_env_strips_secrets(self) -> None:
        # 親環境変数に機密4変数と一般許可変数を設定します
        parent_env = {
            "PATH": "/usr/bin:/bin",
            "HOME": "/tmp/fakehome",
            "LANG": "C.UTF-8",
            "TZ": "Asia/Tokyo",
            "GITHUB_DAEMON_TOKEN": "ghp_daemon_secret",
            "GITHUB_PUBLISH_TOKEN": "ghp_publish_secret",
            "AUTONOMOUS_GUI_TOKEN": "gui_secret",
            "TEST_HOST_SECRET": "host_secret_value",
        }
        # 最小ホワイトリスト環境辞書を構築します
        filtered = hrs.build_minimal_worker_env(parent_env)
        # 機密4変数が0件であることを検証します
        for secret_key in ("GITHUB_DAEMON_TOKEN", "GITHUB_PUBLISH_TOKEN", "AUTONOMOUS_GUI_TOKEN", "TEST_HOST_SECRET"):
            # 非存在確認です
            self.assertNotIn(secret_key, filtered)
        # 必須ホワイトリスト変数が保持されることを確認します
        self.assertEqual(filtered.get("PATH"), "/usr/bin:/bin")
        # TZ保持確認です
        self.assertEqual(filtered.get("TZ"), "Asia/Tokyo")

    # @test TEST-UT-081 TEST-IT-062 TEST-ST-076
    # 役割別2トークン分離・旧名単体拒否・Compose/CI構成検査を行います（AC-4）
    def test_role_tokens_compose_and_ci(self) -> None:
        # (a) 旧GITHUB_PERSONAL_ACCESS_TOKEN単体はERR-ENV-005で拒否されます
        with self.assertRaises(RuntimeError) as ctx_legacy:
            # 解決を試みます
            hrs.resolve_role_github_token("daemon", env={"GITHUB_PERSONAL_ACCESS_TOKEN": "legacy"})
        # エラーコード含有を検証します
        self.assertIn("ERR-ENV-005", str(ctx_legacy.exception))
        # (b) GITHUB_DAEMON_TOKEN単体はdaemon成功・publish拒否となります
        daemon_env = {"GITHUB_DAEMON_TOKEN": "daemon-only-token"}
        # daemon役割は取得成功します
        self.assertEqual(hrs.resolve_role_github_token("daemon", env=daemon_env), "daemon-only-token")
        # publish役割はERR-ENV-005で拒否されます
        with self.assertRaises(RuntimeError) as ctx_pub:
            # publish解決を試みます
            hrs.resolve_role_github_token("publish", env=daemon_env)
        # エラーコード含有を検証します
        self.assertIn("ERR-ENV-005", str(ctx_pub.exception))
        # (c) docker-compose.yml の必須項目を検証します
        compose_text = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        # TZ設定確認です
        self.assertIn("TZ=Asia/Tokyo", compose_text)
        # logging上限確認です
        self.assertIn('max-size: "10m"', compose_text)
        # ローテーションファイル数確認です
        self.assertIn('max-file: "5"', compose_text)
        # github-mcp写像確認です
        self.assertIn("GITHUB_PERSONAL_ACCESS_TOKEN=${GITHUB_DAEMON_TOKEN:-}", compose_text)
        # autonomous-guiプロファイル隔離確認です
        self.assertIn('profiles: ["local-gui"]', compose_text)
        # healthcheck確認です
        self.assertIn("healthcheck:", compose_text)
        # appセクション内にGITHUBトークン注入が無いことを確認します
        app_section = compose_text.split("  github-mcp:")[0]
        # 非注入検証です
        self.assertNotIn("GITHUB_PERSONAL_ACCESS_TOKEN", app_section)
        # 非注入検証です
        self.assertNotIn("GITHUB_PUBLISH_TOKEN", app_section)
        # ci-multiarch.yml item 7 がBearerヘッダ付きになっていることを確認します
        ci_text = (REPO_ROOT / ".github" / "workflows" / "ci-multiarch.yml").read_text(encoding="utf-8")
        # 一時トークン注入確認です
        self.assertIn("AUTONOMOUS_GUI_TOKEN", ci_text)
        # Bearerヘッダ送信確認です
        self.assertIn('headers={"Authorization": f"Bearer {token}"}', ci_text)

    # @test TEST-UT-082 TEST-IT-063 TEST-ST-077
    # GUI認証fail-closed・?token=廃止・URLデコード正規化・CSRF・fetch SSE・systemd起動固定呼出を検証します
    def test_gui_security_and_systemd_control(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            repo = Path(tmp)
            # 1. トークン未設定時はserve_guiが起動拒否（非ゼロ終了）します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": ""}, clear=False):
                # 起動拒否を検証します
                rc_unset = gui.serve_gui(repo_root=repo, host="127.0.0.1", port=0)
                # 非ゼロ終了を確認します
                self.assertNotEqual(rc_unset, 0)
            # 検証用トークンを定義します
            valid_token = "unit-test-gui-token-123"
            # 環境変数へGUIトークンを注入して全経路を検証します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": valid_token}, clear=False):
                # (a) トークンなしAPIは401拒否されます
                st_noauth, _, _, _ = gui.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/daemon/status",
                    headers={},
                    body_bytes=b"",
                    repo_root=repo,
                )
                # 401検証です
                self.assertEqual(st_noauth, 401)
                # (b) クエリ?token=認証は401拒否されます（#91）
                st_query, _, _, _ = gui.handle_gui_http_request(
                    method="GET",
                    raw_path=f"/api/v1/overview?token={valid_token}",
                    headers={},
                    body_bytes=b"",
                    repo_root=repo,
                )
                # 401検証です
                self.assertEqual(st_query, 401)
                # (c) URLエンコードされた/%61pi/...と/api/%761/...は401拒否されます（#91）
                for enc_path in ("/%61pi/v1/daemon/status", "/api/%761/daemon/status"):
                    # リクエストを実行します
                    st_enc, _, _, _ = gui.handle_gui_http_request(
                        method="GET",
                        raw_path=enc_path,
                        headers={},
                        body_bytes=b"",
                        repo_root=repo,
                    )
                    # 401検証です
                    self.assertEqual(st_enc, 401)
                # (d) 認証なしpublish-bottomは401拒否されます
                st_pub_noauth, _, _, _ = gui.handle_gui_http_request(
                    method="POST",
                    raw_path="/api/v1/stack/publish-bottom",
                    headers={},
                    body_bytes=b"{}",
                    repo_root=repo,
                )
                # 401検証です
                self.assertEqual(st_pub_noauth, 401)
                # (d2) 認証あり・GITHUB_PUBLISH_TOKEN不在のpublish-bottomは403 ERR-ENV-005拒否されます
                with mock.patch.dict(os.environ, {"GITHUB_PUBLISH_TOKEN": ""}, clear=False):
                    # 公開リクエストを送信します
                    st_pub_notok, _, body_pub_notok, _ = gui.handle_gui_http_request(
                        method="POST",
                        raw_path="/api/v1/stack/publish-bottom",
                        headers={"Authorization": f"Bearer {valid_token}"},
                        body_bytes=b"{}",
                        repo_root=repo,
                    )
                    # 403検証です
                    self.assertEqual(st_pub_notok, 403)
                    # ERR-ENV-005含有検証です
                    self.assertIn(b"ERR-ENV-005", body_pub_notok)
                # (e) 未許可Origin付きPOSTは403拒否されます
                st_origin, _, _, _ = gui.handle_gui_http_request(
                    method="POST",
                    raw_path="/api/v1/daemon/stop",
                    headers={"Authorization": f"Bearer {valid_token}", "Origin": "https://evil.example"},
                    body_bytes=b"{}",
                    repo_root=repo,
                )
                # 403検証です
                self.assertEqual(st_origin, 403)
                # (g) GET /healthz は無認証200応答します
                st_hz, _, _, _ = gui.handle_gui_http_request(
                    method="GET",
                    raw_path="/healthz",
                    headers={},
                    body_bytes=b"",
                    repo_root=repo,
                )
                # 200検証です
                self.assertEqual(st_hz, 200)
                # GUI daemon/startがMARP_DAEMON_USE_SYSTEMD=1時にsystemd委譲することを検証します
                with mock.patch.dict(os.environ, {"MARP_DAEMON_USE_SYSTEMD": "1"}, clear=False):
                    # 起動関数をモックします
                    with mock.patch.object(gui, "request_systemd_daemon_start", return_value=(0, "ok")) as mock_start:
                        # 起動APIを呼び出します
                        st_ds, _, _, _ = gui.handle_gui_http_request(
                            method="POST",
                            raw_path="/api/v1/daemon/start",
                            headers={"Authorization": f"Bearer {valid_token}"},
                            body_bytes=b"{}",
                            repo_root=repo,
                        )
                        # 200応答検証です
                        self.assertEqual(st_ds, 200)
                        # 固定サービス名呼び出し検証です
                        mock_start.assert_called_once_with("marp-daemon")
            # gui/app.js が EventSource を使わず fetch + Authorization: Bearer を使うことを確認します
            app_js = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
            # EventSource廃止確認です
            self.assertNotIn("new EventSource(", app_js)
            # Bearerヘッダ送信確認です
            self.assertIn("Authorization", app_js)
            # Bearerスキーム確認です
            self.assertIn("Bearer ", app_js)
            # systemd起動関数がshell=False固定配列のみ呼び出すことを確認します
            captured: Dict[str, Any] = {}
            # モック実行関数を定義します
            def _fake_run(cmd: List[str], **kwargs: Any) -> Any:
                # 引数を記録します
                captured["cmd"] = cmd
                # kwargsを記録します
                captured["kwargs"] = kwargs
                # 擬似成功オブジェクトを返します
                return subprocess.CompletedProcess(cmd, 0, stdout="started", stderr="")
            # 固定呼出を検証します
            rc_start, _ = hrs.request_systemd_daemon_start("marp-daemon", runner=_fake_run)
            # 終了コード0確認です
            self.assertEqual(rc_start, 0)
            # shell=False確認です
            self.assertFalse(captured["kwargs"].get("shell", True))
            # 固定末尾引数確認です
            self.assertEqual(captured["cmd"][-3:], ["systemctl", "start", "marp-daemon"])
            # 未許可サービス名はERR-VAL-006拒否されます
            with self.assertRaises(ValueError):
                # 拒否対象呼び出しです
                hrs.request_systemd_daemon_start("evil-service", runner=_fake_run)
            # RESTART_EXIT_CODEが42であることを検証します
            self.assertEqual(hrs.RESTART_EXIT_CODE, 42)

    # @test TEST-UT-083 TEST-ST-078
    # os.killpgによる孫プロセス含む安全停止とハートビートJSON更新を検証します（AC-8）
    def test_process_group_termination_and_heartbeat(self) -> None:
        # 一時状態ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            state_dir = Path(tmp) / "state"
            # ディレクトリ作成です
            state_dir.mkdir()
            # ハートビート出力を検証します
            hb_path = hrs.write_daemon_heartbeat(state_dir, state="RUNNING", active_issue=101)
            # JSONを読み込みます
            hb_data = json.loads(hb_path.read_text(encoding="utf-8"))
            # 必須4フィールド確認です
            self.assertEqual(hb_data["pid"], os.getpid())
            # 状態確認です
            self.assertEqual(hb_data["state"], "RUNNING")
            # 対象Issue確認です
            self.assertEqual(hb_data["active_issue"], 101)
            # 鮮度30秒以内確認です
            self.assertLessEqual(abs(int(time.time()) - int(hb_data["updated_at_epoch"])), 30)
            # 孫プロセスPIDファイルを書き出す独立プロセスグループを起動します
            grand_pid_file = state_dir / "grandchild.pid"
            # 子シェルが孫sleepを起動します
            proc = subprocess.Popen(
                ["bash", "-c", "sleep 60 & echo $! > \"$1\"; wait", "_", str(grand_pid_file)],
                start_new_session=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            # 孫PID書き出しを最大3秒待ちます
            grand_pid = 0
            # ポーリング待機します
            for _ in range(30):
                # ファイル出現を確認します
                if grand_pid_file.is_file() and grand_pid_file.read_text(encoding="utf-8").strip().isdigit():
                    # 整数化します
                    grand_pid = int(grand_pid_file.read_text(encoding="utf-8").strip())
                    # 待機終了します
                    break
                # 短時間待機します
                time.sleep(0.1)
            # 孫PID捕捉確認です
            self.assertGreater(grand_pid, 0)
            # プロセスグループ停止を実行します
            hrs.terminate_process_group(proc, grace_seconds=5.0)
            # 子プロセス終了確認です
            self.assertIsNotNone(proc.poll())
            # 孫プロセスが消滅していることを確認します
            alive = True
            # kill(0)で生存確認します
            try:
                # 生存検査シグナル0です
                os.kill(grand_pid, 0)
            except ProcessLookupError:
                # 消滅済みです
                alive = False
            # 残存0件を検証します
            self.assertFalse(alive)

    # @test TEST-UT-084 TEST-IT-064
    # backup_state.sh / restore_state.sh の正常系および異常系Fail-Closedを検証します（AC-9, AC-10）
    def test_backup_and_restore_scripts(self) -> None:
        # 一時作業領域を作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            root = Path(tmp)
            # 状態ディレクトリを作成します
            state_dir = root / "state"
            # handoff/pr_draftsサブディレクトリを作成します
            (state_dir / "handoff").mkdir(parents=True)
            # pr_drafts作成です
            (state_dir / "pr_drafts").mkdir(parents=True)
            # テスト状態ファイルを配置します
            (state_dir / "daemon_state.json").write_text('{"issue": 101}\n', encoding="utf-8")
            # handoffファイルを配置します
            (state_dir / "handoff" / "note.md").write_text("handoff-data\n", encoding="utf-8")
            # ダミーGitリポジトリを初期化します
            repo_dir = root / "origin_repo"
            # 作成します
            repo_dir.mkdir()
            # Git環境変数を最小設定します
            git_env = {**os.environ, "GIT_AUTHOR_NAME": "N-Y-Public", "GIT_AUTHOR_EMAIL": "330902043+N-Y-Public@users.noreply.github.com", "GIT_COMMITTER_NAME": "N-Y-Public", "GIT_COMMITTER_EMAIL": "330902043+N-Y-Public@users.noreply.github.com"}
            # git init実行です
            subprocess.run(["git", "init", "-b", "main", str(repo_dir)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # 初期ファイルをコミットします
            (repo_dir / "README.md").write_text("hello\n", encoding="utf-8")
            # add実行です
            subprocess.run(["git", "-C", str(repo_dir), "add", "README.md"], check=True)
            # commit実行です
            subprocess.run(["git", "-C", str(repo_dir), "commit", "-m", "init"], check=True, env=git_env, stdout=subprocess.DEVNULL)
            # 未公開ブランチを1本作成します
            subprocess.run(["git", "-C", str(repo_dir), "checkout", "-b", "feat/unpublished"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # 差分ファイルコミットです
            (repo_dir / "unpub.txt").write_text("keep-me\n", encoding="utf-8")
            # add実行です
            subprocess.run(["git", "-C", str(repo_dir), "add", "unpub.txt"], check=True)
            # commit実行です
            subprocess.run(["git", "-C", str(repo_dir), "commit", "-m", "unpub"], check=True, env=git_env, stdout=subprocess.DEVNULL)
            # mainへ戻します
            subprocess.run(["git", "-C", str(repo_dir), "checkout", "main"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # 出力先およびage鍵ファイルを用意します
            out_dir = root / "backups"
            # 公開鍵ファイルです
            pub_key = root / "pub.txt"
            # 秘密鍵ファイルです
            priv_key = root / "priv.txt"
            # 誤った秘密鍵ファイルです
            wrong_key = root / "wrong.txt"
            # PATH上にageが存在するか確認し、未導入時はXORベース検証用スタブageを用意します
            stub_bin = root / "stub_bin"
            # 実age利用フラグです
            using_real_age = shutil.which("age") is not None and shutil.which("age-keygen") is not None
            # 環境辞書を初期化します
            run_env = dict(os.environ)
            # 実ageがある場合は実鍵ペア生成、未導入時は再現スタブを生成します
            if using_real_age:
                # 実age鍵ペアを生成します
                subprocess.run(["age-keygen", "-o", str(priv_key)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                # 公開鍵行を抽出します
                pub_line = [ln.split("public key: ")[1].strip() for ln in priv_key.read_text(encoding="utf-8").splitlines() if "public key:" in ln][0]
                # 公開鍵を書き出します
                pub_key.write_text(pub_line + "\n", encoding="utf-8")
                # 誤鍵も生成します
                subprocess.run(["age-keygen", "-o", str(wrong_key)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                # スタブディレクトリを作成します
                stub_bin.mkdir()
                # 簡易暗号化/復号（鍵一致検証付き）を行うスタブageスクリプトを作成します
                stub_age = stub_bin / "age"
                # スクリプト本文です
                stub_age.write_text(
                    "#!/usr/bin/env python3\n"
                    "import sys\n"
                    "args=sys.argv[1:]\n"
                    "if '-d' in args:\n"
                    "    id_path=args[args.index('-i')+1]\n"
                    "    arc_path=args[-1]\n"
                    "    raw=open(arc_path,'rb').read()\n"
                    "    key=open(id_path,'r',encoding='utf-8').read().strip().encode()\n"
                    "    prefix=b'STUBAGE:'+key+b':'\n"
                    "    if not raw.startswith(prefix): sys.exit(1)\n"
                    "    sys.stdout.buffer.write(raw[len(prefix):])\n"
                    "else:\n"
                    "    out_path=args[args.index('-o')+1]\n"
                    "    key=open(args[args.index('-R')+1],'r',encoding='utf-8').read().strip().encode()\n"
                    "    data=sys.stdin.buffer.read()\n"
                    "    open(out_path,'wb').write(b'STUBAGE:'+key+b':'+data)\n",
                    encoding="utf-8",
                )
                # 実行権限を付与します
                stub_age.chmod(stub_age.stat().st_mode | stat.S_IEXEC)
                # 鍵文字列を書き込みます
                pub_key.write_text("KEY-OK\n", encoding="utf-8")
                # 同一鍵です
                priv_key.write_text("KEY-OK\n", encoding="utf-8")
                # 不一致鍵です
                wrong_key.write_text("KEY-WRONG\n", encoding="utf-8")
                # PATH先頭へスタブを追加します
                run_env["PATH"] = f"{stub_bin}:{run_env.get('PATH', '')}"
            # 1. 正常系バックアップ実行です
            bk_env = {
                **run_env,
                "MARP_HARNESS_STATE_DIR": str(state_dir),
                "MARP_HARNESS_REPO_DIR": str(repo_dir),
                "MARP_AGE_RECIPIENT_FILE": str(pub_key),
                "MARP_BACKUP_OUT_DIR": str(out_dir),
            }
            # バックアップスクリプトを呼び出します
            res_bk = subprocess.run([str(REPO_ROOT / "ops/oci/backup_state.sh")], env=bk_env, capture_output=True, text=True)
            # 正常終了0を検証します
            self.assertEqual(res_bk.returncode, 0, msg=res_bk.stderr)
            # 暗号化ファイルとSHA-256マニフェストを取得します
            enc_files = list(out_dir.glob("*.tar.gz.age"))
            # マニフェスト一覧です
            sha_files = list(out_dir.glob("*.sha256"))
            # 1件ずつ生成確認です
            self.assertEqual(len(enc_files), 1)
            # マニフェスト確認です
            self.assertEqual(len(sha_files), 1)
            # 2. 正常系復元実行です
            rest_state = root / "restored_state"
            # リポジトリ復元先です
            rest_repo = root / "restored_repo"
            # 復元環境変数です
            rs_env = {
                **run_env,
                "MARP_AGE_IDENTITY_FILE": str(priv_key),
                "MARP_RESTORE_STATE_DIR": str(rest_state),
                "MARP_RESTORE_REPO_DIR": str(rest_repo),
            }
            # 復元スクリプトを呼び出します
            res_rs = subprocess.run([str(REPO_ROOT / "ops/oci/restore_state.sh"), str(enc_files[0]), str(sha_files[0])], env=rs_env, capture_output=True, text=True)
            # 正常終了0を検証します
            self.assertEqual(res_rs.returncode, 0, msg=res_rs.stderr)
            # 状態ファイル一致確認です
            self.assertEqual((rest_state / "daemon_state.json").read_text(encoding="utf-8"), '{"issue": 101}\n')
            # 未公開ブランチ復元確認です
            refs = subprocess.run(["git", "-C", str(rest_repo / "repo"), "branch", "-a"], capture_output=True, text=True, check=True)
            # feat/unpublished存在確認です
            self.assertIn("feat/unpublished", refs.stdout)
            # 3. 異常系Fail-Closed群（AC-10）を検証します
            # (a) age未導入時は非ゼロ終了します
            res_noage = subprocess.run([str(REPO_ROOT / "ops/oci/backup_state.sh")], env={**bk_env, "PATH": "/nonexistent"}, capture_output=True, text=True)
            # 非ゼロ終了検証です
            self.assertNotEqual(res_noage.returncode, 0)
            # (b) 非空復元先は拒否されます
            res_nonempty = subprocess.run([str(REPO_ROOT / "ops/oci/restore_state.sh"), str(enc_files[0]), str(sha_files[0])], env=rs_env, capture_output=True, text=True)
            # 非ゼロ終了検証です
            self.assertNotEqual(res_nonempty.returncode, 0)
            # (c) 誤った復号鍵は非ゼロ終了かつ復元先を作成しません
            bad_state = root / "bad_state"
            # リポジトリ復元先です
            bad_repo = root / "bad_repo"
            # 誤鍵で復元します
            res_badkey = subprocess.run(
                [str(REPO_ROOT / "ops/oci/restore_state.sh"), str(enc_files[0]), str(sha_files[0])],
                env={**rs_env, "MARP_AGE_IDENTITY_FILE": str(wrong_key), "MARP_RESTORE_STATE_DIR": str(bad_state), "MARP_RESTORE_REPO_DIR": str(bad_repo)},
                capture_output=True,
                text=True,
            )
            # 非ゼロ終了検証です
            self.assertNotEqual(res_badkey.returncode, 0)
            # 非破壊確認です
            self.assertFalse(bad_state.exists())
            # (d) SHA-256マニフェスト不一致は非ゼロ終了します
            bad_sha = root / "bad.sha256"
            # 改ざんハッシュを書き込みます
            bad_sha.write_text(f"{'0' * 64}  {enc_files[0].name}\n", encoding="utf-8")
            # 不正ハッシュ復元を実行します
            res_badsha = subprocess.run(
                [str(REPO_ROOT / "ops/oci/restore_state.sh"), str(enc_files[0]), str(bad_sha)],
                env={**rs_env, "MARP_RESTORE_STATE_DIR": str(root / "s2"), "MARP_RESTORE_REPO_DIR": str(root / "r2")},
                capture_output=True,
                text=True,
            )
            # 非ゼロ終了検証です
            self.assertNotEqual(res_badsha.returncode, 0)
            # (e) 未コミット変更がある場合はバックアップ拒否されます
            (repo_dir / "dirty.txt").write_text("dirty\n", encoding="utf-8")
            # 汚れリポジトリで実行します
            res_dirty = subprocess.run([str(REPO_ROOT / "ops/oci/backup_state.sh")], env=bk_env, capture_output=True, text=True)
            # 非ゼロ終了検証です
            self.assertNotEqual(res_dirty.returncode, 0)
            # (f) 稼働中PIDロックがある復元先は拒否されます
            run_state = root / "running_state"
            # 作成します
            run_state.mkdir()
            # 自プロセス生存PIDを記録します
            (run_state / "daemon.pid.json").write_text(json.dumps({"pid": os.getpid()}), encoding="utf-8")
            # 実行します
            res_running = subprocess.run(
                [str(REPO_ROOT / "ops/oci/restore_state.sh"), str(enc_files[0]), str(sha_files[0])],
                env={**rs_env, "MARP_RESTORE_STATE_DIR": str(run_state), "MARP_RESTORE_REPO_DIR": str(root / "r3"), "MARP_RESTORE_ALLOW_NONEMPTY": "1"},
                capture_output=True,
                text=True,
            )
            # 非ゼロ終了検証です
            self.assertNotEqual(res_running.returncode, 0)

    # @test TEST-IT-064 TEST-ST-078
    # preflight_check.sh・systemdユニット・bash構文・Q-09衛生・Runbook必須11領域を検証します（AC-11, AC-12）
    def test_preflight_systemd_hygiene_and_runbook(self) -> None:
        # 1. preflight_check.sh 引数不正時は終了コード2を返します
        res_bad_arg = subprocess.run([str(REPO_ROOT / "ops/oci/preflight_check.sh"), "--format", "xml"], capture_output=True, text=True)
        # 終了コード2確認です
        self.assertEqual(res_bad_arg.returncode, 2)
        # 2. クリーン環境でのJSON出力スキーマと終了コード0を確認します
        clean_env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_PUBLISH_TOKEN", "GITHUB_PERSONAL_ACCESS_TOKEN", "GITHUB_PAT_MARP_SLIDE_MCP", "GITHUB_TOKEN")}
        # JSON形式で実行します
        res_ok = subprocess.run([str(REPO_ROOT / "ops/oci/preflight_check.sh"), "--format", "json"], env=clean_env, capture_output=True, text=True)
        # 終了コード0確認です
        self.assertEqual(res_ok.returncode, 0, msg=res_ok.stderr)
        # JSON構文解析します
        payload = json.loads(res_ok.stdout)
        # 必須キー検証です
        for req_key in ("overall_status", "checked_at_jst", "checks"):
            # キー存在確認です
            self.assertIn(req_key, payload)
        # checks配列の要素スキーマを検証します
        for item in payload["checks"]:
            # 3要素存在とステータス集合検証です
            self.assertIn(item["status"], ("PASS", "WARN", "FAIL"))
            # id存在確認です
            self.assertTrue(bool(item["id"]))
        # 3. GITHUB_PUBLISH_TOKEN混入時はFAIL（終了コード1）となります
        res_fail = subprocess.run([str(REPO_ROOT / "ops/oci/preflight_check.sh"), "--format", "json"], env={**clean_env, "GITHUB_PUBLISH_TOKEN": "leaked"}, capture_output=True, text=True)
        # 終了コード1確認です
        self.assertEqual(res_fail.returncode, 1)
        # overall_statusがFAILであることを確認します
        self.assertEqual(json.loads(res_fail.stdout)["overall_status"], "FAIL")
        # 4. bash -n 構文検査を全スクリプトへ実行します
        for sh_path in sorted((REPO_ROOT / "ops/oci").glob("*.sh")):
            # 構文チェックします
            res_sh = subprocess.run(["bash", "-n", str(sh_path)], capture_output=True, text=True)
            # エラー0件を確認します
            self.assertEqual(res_sh.returncode, 0, msg=f"{sh_path.name}: {res_sh.stderr}")
        # 5. systemdユニット設定とQ-09衛生を検証します
        daemon_unit = (REPO_ROOT / "ops/systemd/marp-daemon.service").read_text(encoding="utf-8")
        # GUIユニット読み込みです
        gui_unit = (REPO_ROOT / "ops/systemd/marp-gui.service").read_text(encoding="utf-8")
        # 両ユニットにRestartForceExitStatus=42が必要です
        self.assertIn("RestartForceExitStatus=42", daemon_unit)
        # GUI側確認です
        self.assertIn("RestartForceExitStatus=42", gui_unit)
        # GUI側にsystemd委譲フラグが必要です
        self.assertIn("MARP_DAEMON_USE_SYSTEMD=1", gui_unit)
        # Runbookの必須11領域と禁止語・Q-09検査を行います
        runbook_text = (REPO_ROOT / "docs/00_project_charter/05_oracle_cloud_always_free_runbook.md").read_text(encoding="utf-8")
        # 必須キーワード一覧です
        required_keywords = [
            "ap-tokyo-1",
            "out of host capacity",
            "Tailscale",
            "切り戻し",
            "raw_command_audit.jsonl",
            "意図的な負荷生成",
            "月次",
            "復元訓練",
            "VPS",
            "compartment quota",
            "PoC",
        ]
        # 全11領域の網羅を確認します
        for kw in required_keywords:
            # キーワード存在確認です
            self.assertIn(kw, runbook_text)
        # 禁止曖昧語0件を確認します
        for banned in ("適宜", "原則として", "速やかに", "適切な", "十分な", "など", "極めて", "比類なき", "美しく"):
            # 禁止語非存在確認です
            self.assertNotIn(banned, runbook_text)
        # ホスト絶対パス・OCIDパターン非混入を全opsファイル・Runbookで検査します
        ocid_pat = re.compile(r"ocid1\.[a-z]+\.[a-z0-9-]+\.[a-z0-9-]*\.[a-z0-9]+")
        # 検査対象パス一覧です
        targets = list((REPO_ROOT / "ops/oci").glob("*.sh")) + list((REPO_ROOT / "ops/systemd").glob("*")) + [REPO_ROOT / "docs/00_project_charter/05_oracle_cloud_always_free_runbook.md"]
        # 全対象ファイルを検査します
        for target in targets:
            # 本文を読み込みます
            text = target.read_text(encoding="utf-8")
            # OCID非存在確認です
            self.assertIsNone(ocid_pat.search(text), msg=f"OCID detected in {target.name}")
            # ホストホーム絶対パス非存在確認です
            self.assertNotIn("/Users/", text, msg=f"Host path in {target.name}")
            # Linux個人ホーム絶対パス非存在確認です
            self.assertIsNone(re.search(r"/home/[a-zA-Z0-9_-]+/", text), msg=f"Home path in {target.name}")


    # @test TEST-UT-080 TEST-IT-061
    # MARP_HARNESS_STATE_DIR設定時にresolve_active_state_file_pathとresolve_unique_state_file_pathsが外部直下へ統一写像することを確認します（MUST-2）
    def test_state_file_path_redirects_to_external_state_dir(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # リポジトリルートを構築します
            repo = Path(tmp) / "repo"
            # 外部永続状態ディレクトリを構築します
            ext_dir = Path(tmp) / "ext_state"
            # ディレクトリを作成します
            repo.mkdir()
            # 外部ディレクトリを作成します
            ext_dir.mkdir()
            # 最小設定辞書を定義します
            cfg = {"repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "state_file_path": "docs/reports/daemon_state.json", "enabled": True}]}
            # 未設定時はリポジトリ相対配下に解決されます
            with mock.patch.dict(os.environ, {"MARP_HARNESS_STATE_DIR": ""}, clear=False):
                # 既定解決パスを取得します
                default_path = acs.resolve_active_state_file_path(repo, cfg)
                # リポジトリ配下であることを検証します
                self.assertEqual(default_path, (repo / "docs/reports/daemon_state.json").resolve())
                # 複数解決APIも同一パスを返します
                self.assertEqual(acs.resolve_unique_state_file_paths(repo, cfg), [default_path])
            # 明示設定時はロック・ハートビート・PIDと同一親ディレクトリの外部状態ルート直下へ写像されます
            with mock.patch.dict(os.environ, {"MARP_HARNESS_STATE_DIR": str(ext_dir)}, clear=False):
                # 写像先パスを取得します
                ext_path = acs.resolve_active_state_file_path(repo, cfg)
                # 外部ディレクトリ直下daemon_state.json一致を検証します
                self.assertEqual(ext_path, ext_dir.resolve() / "daemon_state.json")
                # 親ディレクトリ一致（backup_state.sh / preflight_check.sh / restore_state.shと同一）を確認します
                self.assertEqual(ext_path.parent, ext_dir.resolve())
                # SSE監視向けresolve_unique_state_file_pathsも同じ外部直下パスへ揃うことを確認します
                self.assertEqual(acs.resolve_unique_state_file_paths(repo, cfg), [ext_path])
                # 異なる相対パスでもベースネーム重複時はERR-VAL-006でFail-Closed拒否します
                dup_cfg = {
                    "repositories": [
                        {"repo_id": "N-Y-Public/repo-a", "state_file_path": "docs/reports/a/state.json", "enabled": True},
                        {"repo_id": "N-Y-Public/repo-b", "state_file_path": "docs/reports/b/state.json", "enabled": True},
                    ]
                }
                # 重複衝突例外を検証します
                with self.assertRaises(ValueError) as ctx_dup:
                    # 検証呼び出しです
                    acs.resolve_unique_state_file_paths(repo, dup_cfg)
                # エラーコード含有を確認します
                self.assertIn("ERR-VAL-006", str(ctx_dup.exception))
            # 相対指定・空白のみの不正値はERR-VAL-006で拒否されます
            for bad_dir in ("relative/bad", "   "):
                # 環境変数を設定して拒否を検証します
                with mock.patch.dict(os.environ, {"MARP_HARNESS_STATE_DIR": bad_dir}, clear=False):
                    # resolve_active_state_file_pathの拒否検証です
                    with self.assertRaises(ValueError):
                        # 検証呼び出しです
                        acs.resolve_active_state_file_path(repo, cfg)
                    # resolve_unique_state_file_pathsの拒否検証です
                    with self.assertRaises(ValueError):
                        # 検証呼び出しです
                        acs.resolve_unique_state_file_paths(repo, cfg)
            # allow_daemon_token=TrueはGITHUB_DAEMON_TOKENとEXPECTED_GITHUB_*のみ通し、公開/GUIトークンを常時遮断します（MUST-1）
            full_env = {
                "PATH": "/usr/bin:/bin",
                "GITHUB_DAEMON_TOKEN": "daemon-tok",
                "EXPECTED_GITHUB_LOGIN": "N-Y-Public",
                "EXPECTED_GITHUB_ID": "330902043",
                "GITHUB_PUBLISH_TOKEN": "pub-tok",
                "AUTONOMOUS_GUI_TOKEN": "gui-tok",
            }
            # デーモン本体向け環境を構築します
            daemon_sub_env = hrs.build_minimal_worker_env(
                full_env,
                extra_allowed_keys=("GITHUB_DAEMON_TOKEN", "EXPECTED_GITHUB_LOGIN", "EXPECTED_GITHUB_ID"),
                allow_daemon_token=True,
            )
            # デーモントークンと検証期待値が保持されることを確認します
            self.assertEqual(daemon_sub_env.get("GITHUB_DAEMON_TOKEN"), "daemon-tok")
            # ログイン期待値確認です
            self.assertEqual(daemon_sub_env.get("EXPECTED_GITHUB_LOGIN"), "N-Y-Public")
            # ID期待値確認です
            self.assertEqual(daemon_sub_env.get("EXPECTED_GITHUB_ID"), "330902043")
            # 公開トークンは常時遮断されます
            self.assertNotIn("GITHUB_PUBLISH_TOKEN", daemon_sub_env)
            # GUIトークンは常時遮断されます
            self.assertNotIn("AUTONOMOUS_GUI_TOKEN", daemon_sub_env)
            # 既定allow_daemon_token=Falseではextra_allowed_keys指定でもGITHUB_DAEMON_TOKENが遮断されます
            worker_sub_env = hrs.build_minimal_worker_env(full_env, extra_allowed_keys=("GITHUB_DAEMON_TOKEN",))
            # ワーカーからの遮断確認です
            self.assertNotIn("GITHUB_DAEMON_TOKEN", worker_sub_env)

    # @test TEST-UT-082 TEST-IT-063
    # gui/app.jsのトークンキー統一・Composeのenv_file廃止・廃止モード拒否を検証します（MUST-2, MUST-3, MUST-6）
    def test_gui_token_key_compose_env_file_and_retired_modes(self) -> None:
        # gui/app.js本文を読み込みます
        app_js = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        # 誤った大文字キーでのsessionStorage読取が無いことを検証します（MUST-2）
        self.assertNotIn('sessionStorage.getItem("AUTONOMOUS_GUI_TOKEN")', app_js)
        # SSE接続関数がgetStoredGuiToken()を使用していることを確認します
        self.assertIn("getStoredGuiToken()", app_js)
        # docker-compose.ymlを読み込みます
        compose_text = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        # env_file: による一括機密注入がゼロ件であることを検証します（MUST-3）
        self.assertNotIn("env_file:", compose_text)
        # daemon_process_manager.pyがdict(os.environ)丸ごと継承を行わないことを確認します（MUST-7）
        dpm_text = (REPO_ROOT / "scripts" / "daemon_process_manager.py").read_text(encoding="utf-8")
        # 全面環境変数継承が残っていないことを検証します
        self.assertNotIn("dict(os.environ)", dpm_text)
        # gui/index.htmlから廃止済みcurrent_branch選択肢が除去されていることを確認します
        index_html = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        # 選択肢非存在確認です
        self.assertNotIn('value="current_branch"', index_html)
        # legacy_single指定はERR-VAL-006で拒否されます
        with self.assertRaises(ValueError) as ctx_mode:
            # 検証呼び出しです
            ad.validate_stage_execution_mode("legacy_single")
        # エラーコード含有を検証します
        self.assertIn("ERR-VAL-006", str(ctx_mode.exception))
        # current_branch指定はERR-VAL-006で拒否されます
        with self.assertRaises(ValueError) as ctx_br:
            # 検証呼び出しです
            ad.validate_branch_strategy_and_concurrency("current_branch", 1)
        # エラーコード含有を検証します
        self.assertIn("ERR-VAL-006", str(ctx_br.exception))
        # validate_max_concurrent_issuesは厳密整数1..10のみ許可します
        self.assertEqual(ad.validate_max_concurrent_issues(1), 1)
        # 上限境界値10は許可されます
        self.assertEqual(ad.validate_max_concurrent_issues(10), 10)
        # 不正型・範囲外はすべてERR-VAL-006拒否されます
        for bad_conc in (True, 1.5, None, 0, 11, "abc"):
            # 例外送出を検証します
            with self.assertRaises(ValueError):
                # 検証呼び出しです
                ad.validate_max_concurrent_issues(bad_conc)

    # @test TEST-UT-081 TEST-IT-061
    # _resolve_github_tokenの旧名単体拒否・完全未設定空文字・_atomic_write_jsonロックタイムアウト非リークを検証します（AC-4, MUST-5）
    def test_daemon_token_helper_and_atomic_write_lock_cleanup(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            root = Path(tmp)
            # 関連環境変数を完全にクリアした環境辞書を構築します
            clean_vars = {
                "GITHUB_DAEMON_TOKEN": "",
                "GITHUB_PUBLISH_TOKEN": "",
                "GITHUB_PERSONAL_ACCESS_TOKEN": "",
                "GITHUB_PAT_MARP_SLIDE_MCP": "",
                "GITHUB_TOKEN": "",
            }
            # 完全未設定時は空文字返却を確認します
            with mock.patch.dict(os.environ, clean_vars, clear=False):
                # 解決結果が空文字であることを検証します
                self.assertEqual(ad._resolve_github_token(root), "")
            # 旧変数名単体設定時はERR-ENV-005でFail-Closed拒否されます
            with mock.patch.dict(os.environ, {**clean_vars, "GITHUB_PERSONAL_ACCESS_TOKEN": "legacy-only"}, clear=False):
                # 例外送出を検証します
                with self.assertRaises(RuntimeError) as ctx_leg:
                    # 解決呼び出しです
                    ad._resolve_github_token(root)
                # エラーコード含有を検証します
                self.assertIn("ERR-ENV-005", str(ctx_leg.exception))
            # 正本変数設定時はその値を返却します
            with mock.patch.dict(os.environ, {**clean_vars, "GITHUB_DAEMON_TOKEN": "daemon-ok"}, clear=False):
                # 一致確認です
                self.assertEqual(ad._resolve_github_token(root), "daemon-ok")
            # ロック保持中の_atomic_write_json失敗時に.tmp_*.jsonが残らないことを確認します（MUST-5）
            state_dir = root / "locked"
            # ディレクトリを作成します
            state_dir.mkdir()
            # タイムアウトを発生させるモック差し替えを行います
            with mock.patch.object(sm, "harness_file_lock", side_effect=RuntimeError("[ERR-VAL-007] timeout")):
                # 例外送出を検証します
                with self.assertRaises(RuntimeError):
                    # 原子的書き込みを呼び出します
                    sm._atomic_write_json(state_dir / "daemon_state.json", {"ok": True})
            # 一時ファイル残留0件を確認します
            self.assertEqual(list(state_dir.glob(".tmp_*.json")), [])

    # @test TEST-IT-063 TEST-ST-077
    # 実HTTPサーバー経由で/api/v1/eventsの?token=401拒否とBearer 200応答およびdaemon再起動終了コード42を検証します（AC-6, AC-7）
    def test_live_sse_auth_and_daemon_restart_exit_code(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            repo = Path(tmp)
            # 検証用GUIトークンです
            token = "live-sse-test-token-456"
            # GUIトークンを設定して実ThreadingHTTPServerを起動します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": token}, clear=False):
                # エフェメラルポートでサーバーを生成します
                srv = gui.create_gui_http_server(repo_root=repo, host="127.0.0.1", port=0, fetch_github=False)
                # 割当ポート番号を取得します
                port = srv.server_address[1]
                # バックグラウンドスレッドで配信します
                th = threading.Thread(target=srv.serve_forever, daemon=True)
                # スレッドを開始します
                th.start()
                try:
                    # ?token= クエリ認証は401拒否されることを確認します
                    with self.assertRaises(urllib.error.HTTPError) as ctx_q:
                        # SSEクエリ認証リクエストです
                        urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/events?token={token}", timeout=3)
                    # 401検証です
                    self.assertEqual(ctx_q.exception.code, 401)
                    # 例外レスポンスボディを閉じます
                    ctx_q.exception.close()
                    # Authorization: Bearer 認証は200 text/event-streamで応答します
                    req = urllib.request.Request(
                        f"http://127.0.0.1:{port}/api/v1/events",
                        headers={"Authorization": f"Bearer {token}"},
                    )
                    # 実HTTP接続を開いてヘッダのみ確認後に即時クローズします
                    with urllib.request.urlopen(req, timeout=3) as resp:
                        # 200応答検証です
                        self.assertEqual(resp.status, 200)
                        # SSE Content-Type検証です
                        self.assertIn("text/event-stream", resp.headers.get("Content-Type", ""))
                finally:
                    # サーバーをグレースフル停止します
                    srv.shutdown()
                    # ソケットを解放します
                    srv.server_close()
                    # サーバースレッド終了を待機します
                    th.join(timeout=3)
            # daemon.main() が restart_requested=True で42、False で0を返すことを検証します（AC-7）
            with mock.patch.object(ad, "run_master_orchestrator_daemon", return_value={"restart_requested": True}):
                # 再起動要求時は終了コード42です
                self.assertEqual(ad.main(["--repo-root", str(repo), "--once"]), hrs.RESTART_EXIT_CODE)
            # 通常停止時は終了コード0です
            with mock.patch.object(ad, "run_master_orchestrator_daemon", return_value={"restart_requested": False}):
                # 通常終了時は終了コード0です
                self.assertEqual(ad.main(["--repo-root", str(repo), "--once"]), 0)

    # @test TEST-UT-084 TEST-IT-064
    # backup_state.sh外部複製実行・失敗Fail-Closed・dirty同梱・restore_state.sh別ディレクトリSHA検証を行います（MUST-4, SHOULD-1, SHOULD-2）
    def test_backup_offsite_exec_dirty_bundle_and_cross_dir_sha(self) -> None:
        # 一時作業領域を作成します
        with tempfile.TemporaryDirectory() as tmp:
            # Path化します
            root = Path(tmp)
            # 状態ディレクトリとリポジトリを初期化します
            state_dir = root / "state"
            # 状態ディレクトリを作成します
            state_dir.mkdir()
            # 状態JSONを作成します
            (state_dir / "daemon_state.json").write_text('{"issue": 101}\n', encoding="utf-8")
            # Gitリポジトリを作成します
            repo_dir = root / "repo"
            # 作成します
            repo_dir.mkdir()
            # Git作成者情報です
            git_env = {**os.environ, "GIT_AUTHOR_NAME": "N-Y-Public", "GIT_AUTHOR_EMAIL": "330902043+N-Y-Public@users.noreply.github.com", "GIT_COMMITTER_NAME": "N-Y-Public", "GIT_COMMITTER_EMAIL": "330902043+N-Y-Public@users.noreply.github.com"}
            # git init実行です
            subprocess.run(["git", "init", "-b", "main", str(repo_dir)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # 初期ファイルをコミットします
            (repo_dir / "README.md").write_text("init\n", encoding="utf-8")
            # add実行です
            subprocess.run(["git", "-C", str(repo_dir), "add", "README.md"], check=True)
            # commit実行です
            subprocess.run(["git", "-C", str(repo_dir), "commit", "-m", "init"], check=True, env=git_env, stdout=subprocess.DEVNULL)
            # ステージ済み差分と未追跡ファイルを作成します
            (repo_dir / "staged.txt").write_text("staged-content\n", encoding="utf-8")
            # ステージへ追加します
            subprocess.run(["git", "-C", str(repo_dir), "add", "staged.txt"], check=True)
            # 未追跡ファイルを作成します
            (repo_dir / "untracked.txt").write_text("untracked-content\n", encoding="utf-8")
            # スタブageと鍵を準備します
            stub_bin = root / "stub_bin"
            # 作成します
            stub_bin.mkdir()
            # スタブageスクリプトです
            stub_age = stub_bin / "age"
            # 鍵検証付きスタブを書き出します
            stub_age.write_text(
                "#!/usr/bin/env python3\n"
                "import sys\n"
                "args=sys.argv[1:]\n"
                "if '-d' in args:\n"
                "    key=open(args[args.index('-i')+1],'r',encoding='utf-8').read().strip().encode()\n"
                "    raw=open(args[-1],'rb').read()\n"
                "    p=b'STUBAGE:'+key+b':'\n"
                "    if not raw.startswith(p): sys.exit(1)\n"
                "    sys.stdout.buffer.write(raw[len(p):])\n"
                "else:\n"
                "    key=open(args[args.index('-R')+1],'r',encoding='utf-8').read().strip().encode()\n"
                "    open(args[args.index('-o')+1],'wb').write(b'STUBAGE:'+key+b':'+sys.stdin.buffer.read())\n",
                encoding="utf-8",
            )
            # 実行権限付与です
            stub_age.chmod(stub_age.stat().st_mode | stat.S_IEXEC)
            # 外部複製フック記録先ファイルです
            hook_log = root / "offsite_called.txt"
            # 外部複製フックスクリプトを作成します
            offsite_ok = stub_bin / "offsite_ok.sh"
            # 引数を記録するフックです
            offsite_ok.write_text(f"#!/usr/bin/env bash\nprintf '%s\\n%s\\n' \"$1\" \"$2\" > \"{hook_log}\"\n", encoding="utf-8")
            # 実行権限付与です
            offsite_ok.chmod(offsite_ok.stat().st_mode | stat.S_IEXEC)
            # 失敗フックスクリプトを作成します
            offsite_fail = stub_bin / "offsite_fail.sh"
            # 非ゼロ終了フックです
            offsite_fail.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
            # 実行権限付与です
            offsite_fail.chmod(offsite_fail.stat().st_mode | stat.S_IEXEC)
            # 鍵ファイルを作成します
            pub_key = root / "pub.txt"
            # 公開鍵書き込みです
            pub_key.write_text("KEY-OK\n", encoding="utf-8")
            # 秘密鍵ファイルです
            priv_key = root / "priv.txt"
            # 秘密鍵書き込みです
            priv_key.write_text("KEY-OK\n", encoding="utf-8")
            # 出力ディレクトリです
            out_dir = root / "backups"
            # 共通実行環境です
            bk_env = {
                **os.environ,
                "PATH": f"{stub_bin}:{os.environ.get('PATH', '')}",
                "MARP_HARNESS_STATE_DIR": str(state_dir),
                "MARP_HARNESS_REPO_DIR": str(repo_dir),
                "MARP_AGE_RECIPIENT_FILE": str(pub_key),
                "MARP_BACKUP_OUT_DIR": str(out_dir),
                "MARP_BACKUP_INCLUDE_DIRTY": "1",
                "MARP_BACKUP_OFFSITE_CMD": str(offsite_ok),
            }
            # 1. 外部複製フック付きdirtyバックアップを実行します
            res_ok = subprocess.run([str(REPO_ROOT / "ops/oci/backup_state.sh")], env=bk_env, capture_output=True, text=True)
            # 正常終了確認です
            self.assertEqual(res_ok.returncode, 0, msg=res_ok.stderr)
            # フック実行と2引数渡しを確認します
            hook_lines = hook_log.read_text(encoding="utf-8").splitlines()
            # 2行（enc, sha）一致確認です
            self.assertEqual(len(hook_lines), 2)
            # 暗号化ファイルとSHA-256ファイルを取得します
            enc_file = Path(hook_lines[0])
            # SHA-256ファイルパスです
            sha_file = Path(hook_lines[1])
            # アーカイブ内にstaged.patchとuntracked_files.tar.gzが含まれることを確認します
            dec = subprocess.run([str(stub_age), "-d", "-i", str(priv_key), str(enc_file)], capture_output=True, check=True)
            # tar一覧を取得します
            tar_list = subprocess.run(["tar", "-tzf", "-"], input=dec.stdout, capture_output=True, check=True)
            # tar一覧文字列化です
            tar_text = tar_list.stdout.decode("utf-8")
            # ステージ済みパッチ同梱確認です
            self.assertIn("staged.patch", tar_text)
            # 未追跡アーカイブ同梱確認です
            self.assertIn("untracked_files.tar.gz", tar_text)
            # 2. 別ディレクトリにコピーしたSHAマニフェストでもrestore_state.shが成功します（SHOULD-2）
            sha_copy_dir = root / "other_sha_dir"
            # ディレクトリ作成です
            sha_copy_dir.mkdir()
            # 別ディレクトリへコピーします
            sha_copy = sha_copy_dir / sha_file.name
            # 複写実行です
            shutil.copy2(sha_file, sha_copy)
            # 復元環境変数です
            rs_env = {
                **os.environ,
                "PATH": f"{stub_bin}:{os.environ.get('PATH', '')}",
                "MARP_AGE_IDENTITY_FILE": str(priv_key),
                "MARP_RESTORE_STATE_DIR": str(root / "rs_state"),
                "MARP_RESTORE_REPO_DIR": str(root / "rs_repo"),
            }
            # 別ディレクトリSHAでの復元実行です
            res_rs = subprocess.run([str(REPO_ROOT / "ops/oci/restore_state.sh"), str(enc_file), str(sha_copy)], env=rs_env, capture_output=True, text=True)
            # 正常終了確認です
            self.assertEqual(res_rs.returncode, 0, msg=res_rs.stderr)
            # 3. 外部複製フック失敗時は非ゼロ終了します（MUST-4 Fail-Closed）
            res_fail = subprocess.run([str(REPO_ROOT / "ops/oci/backup_state.sh")], env={**bk_env, "MARP_BACKUP_OFFSITE_CMD": str(offsite_fail)}, capture_output=True, text=True)
            # 非ゼロ終了確認です
            self.assertNotEqual(res_fail.returncode, 0)
            # 4. 未存在フック指定時は非ゼロ終了します
            res_missing = subprocess.run([str(REPO_ROOT / "ops/oci/backup_state.sh")], env={**bk_env, "MARP_BACKUP_OFFSITE_CMD": "nonexistent_offsite_bin_xyz"}, capture_output=True, text=True)
            # 非ゼロ終了確認です
            self.assertNotEqual(res_missing.returncode, 0)


# 単体実行エントリポイントです
if __name__ == "__main__":
    # ユニットテストを実行します
    unittest.main()
