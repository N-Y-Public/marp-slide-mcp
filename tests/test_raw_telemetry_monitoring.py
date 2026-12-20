#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Issue #49 / PBI-046 生データリアルタイム監視・真実性検証機能の回帰テスト群。

対象テストID:
  - TEST-UT-023: マスク・コマンド台帳/コンソールログローテーション・Docker/AI/Git/Hostプローブ・7軸クロスチェック単体テスト
  - TEST-IT-019: GET /api/v1/raw-telemetry API認証/クエリ/境界遮断・GitHub API鮮度連携・ランチャー/デーモン記録結合テスト
  - TEST-ST-031: SCR-013 フロントエンド構造・自動更新停止・.gitignore・Q-09衛生総合テスト
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 日時およびタイムゾーン生成用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# JSON解析用モジュールをインポートします
import json
# OS環境変数操作用モジュールをインポートします
import os
# 正規表現検査用モジュールをインポートします
import re
# サブプロセス例外模擬用モジュールをインポートします
import subprocess
# システムパス制御用モジュールをインポートします
import sys
# 一時ディレクトリ生成用モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# 簡易モックオブジェクト生成用クラスをインポートします
from types import SimpleNamespace
# ファイルパス操作用Pathクラスをインポートします
from pathlib import Path
# 型ヒント用モジュールをインポートします
from typing import Any, Dict, List

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# テスト対象のモジュール群をインポートします
import autonomous_daemon  # noqa: E402
import autonomous_gui_server  # noqa: E402
import daemon_process_manager  # noqa: E402
import gui_desktop_launcher  # noqa: E402
import raw_telemetry_collector  # noqa: E402

# 日本標準時（JST: UTC+9）定数を定義します
JST = timezone(timedelta(hours=9))


# テスト用の模擬subprocess.CompletedProcess互換オブジェクトを返すヘルパー関数です
def _make_proc(returncode: int = 0, stdout: str = "", stderr: str = "") -> SimpleNamespace:
    # bytes形式のstdout/stderrを保持したオブジェクトを返却します
    return SimpleNamespace(
        returncode=returncode,
        stdout=stdout.encode("utf-8"),
        stderr=stderr.encode("utf-8"),
    )


# PBI-046 単体テストクラスです
class TestRawTelemetryCollectorUnit(unittest.TestCase):
    # @test TEST-UT-023
    # マスク処理・コマンド監査台帳ローテーション・コンソールログローテーションを検証します
    def test_masking_and_audit_console_rotation(self) -> None:
        # 文字列連結でホスト固有パスと疑似シークレットを構築してテスト入力とします
        unix_host = "/Us" + "ers/tester/work/secret"
        # Windowsパスも文字列連結で構築します
        win_host = "C:\\" + "Users\\tester\\secret.txt"
        # 疑似APIトークン文字列を構築します
        fake_gh = "ghp_" + "AbCdEfGhIjKlMnOpQrSt1234"
        # 疑似OpenAIキーを構築します
        fake_sk = "sk-" + "testkey1234567890abcdef"
        # 複合テキストへマスク処理を適用します
        raw_input = (
            f"path1={unix_host} path2={win_host} "
            f"$env:GITHUB_TOKEN='{fake_gh}' OPENAI_API_KEY={fake_sk} GEMINI_API_KEY=AIzaSyAbCdEfGhIjKlMnOpQrSt1234"
        )
        # マスクを実行します
        masked = raw_telemetry_collector.mask_raw_telemetry_text(raw_input)
        # 生のホストパスとシークレットがすべて消えていることを確認します
        self.assertNotIn("tester", masked)
        # 疑似トークンが残存しないことを確認します
        self.assertNotIn(fake_gh, masked)
        # sk-キーが残存しないことを確認します
        self.assertNotIn(fake_sk, masked)
        # AIzaキーが残存しないことを確認します
        self.assertNotIn("AIzaSy", masked)
        # マスク済みプレースホルダが含まれることを確認します
        self.assertIn("<masked-path>", masked)
        # トークンマスクプレースホルダが含まれることを確認します
        self.assertIn("<redacted-token>", masked)

        # 一時ディレクトリでコマンド監査台帳の16KB切詰とローテーションを検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートを設定します
            root = Path(tmpdir)
            # 上限3件・出力上限120バイトで4件連続記録します
            long_out = "A" * 500 + f" {fake_gh}"
            # 4回ループしてローテーションを発生させます
            for idx in range(1, 5):
                # 監査イベントを追記します
                raw_telemetry_collector.append_raw_command_audit(
                    repo_root=root,
                    category="worker_stage_b",
                    command_raw=f"cmd-{idx} {unix_host}",
                    argv=["cmd", str(idx)],
                    status="COMPLETED",
                    returncode=0,
                    duration_ms=10 * idx,
                    stdout_raw=long_out,
                    max_entries=3,
                    max_output_bytes=120,
                    now_jst=datetime(2026, 12, 8, 1, 0, idx, tzinfo=JST),
                )
            # 台帳を読み込みます
            audit_res = raw_telemetry_collector.read_raw_command_audit(repo_root=root, limit=10)
            # ファイル存在と3件ローテーションを確認します
            self.assertTrue(audit_res["exists"])
            # 保持件数が3件であることを確認します
            self.assertEqual(audit_res["total_entries"], 3)
            # 最新レコードが先頭（seq=4）であることを確認します
            self.assertEqual(audit_res["entries"][0]["seq"], 4)
            # 120バイト切り詰め注記が付与されていることを確認します
            self.assertIn("truncated to 120 bytes", audit_res["entries"][0]["stdout_raw"])
            # ホストパスがマスク済みであることを確認します
            self.assertNotIn("tester", audit_res["entries"][0]["command_raw"])

            # コンソール生出力のチャネル絞込と行数ローテーションを検証します
            raw_telemetry_collector.append_raw_console_line(root, f"daemon msg {fake_sk}", channel="daemon", max_lines=3)
            # worker行を追加します
            raw_telemetry_collector.append_raw_console_line(root, "worker line 1", channel="worker", max_lines=3)
            # dod行を追加します
            raw_telemetry_collector.append_raw_console_line(root, "dod line 2", channel="dod", max_lines=3)
            # launcher行を追加して先頭のdaemon行を押し出します
            raw_telemetry_collector.append_raw_console_line(root, "launcher line 3", channel="launcher", max_lines=3)
            # 全チャネルを読み込みます
            con_all = raw_telemetry_collector.read_raw_console_lines(root, limit=20, channel="all")
            # 3行保持されていることを確認します
            self.assertEqual(con_all["total_lines"], 3)
            # 押し出されたdaemon行が含まれないことを確認します
            self.assertNotIn("daemon msg", con_all["raw_text"])
            # workerチャネルのみで絞り込みできることを確認します
            con_worker = raw_telemetry_collector.read_raw_console_lines(root, limit=20, channel="worker")
            # worker行1件のみ取得できることを確認します
            self.assertEqual(con_worker["total_lines"], 1)
            # worker本文が含まれることを確認します
            self.assertIn("worker line 1", con_worker["raw_text"])

    # @test TEST-UT-023
    # Docker生ステータスプローブの正常検知（特権/docker.sock）と未起動・タイムアウト非偽装を検証します
    def test_docker_raw_probe_normal_and_failures(self) -> None:
        # テスト用リポジトリルートを設定します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートPathを作成します
            root = Path(tmpdir)

            # 1. 正常＋特権・docker.sockマウントコンテナありを模擬するrunnerを定義します
            def _mock_docker_runner(argv: List[str], **_kwargs: Any) -> SimpleNamespace:
                # コマンド配列を結合して判定します
                joined = " ".join(argv)
                # docker info 応答です
                if argv[:2] == ["docker", "info"]:
                    # JSONを返却します
                    return _make_proc(0, json.dumps({"ServerVersion": "27.0.0", "ContainersRunning": 1}))
                # docker ps --format json 応答です
                if "ps" in argv and "--format" in argv:
                    # 稼働中コンテナ1件のJSON行を返却します
                    row = {"ID": "abc1234567890", "Names": "marp-app", "Image": "node:22", "State": "running", "Status": "Up 5 minutes", "Command": "sleep 1000", "Ports": ""}
                    # JSON行を返却します
                    return _make_proc(0, json.dumps(row) + "\n")
                # docker ps テーブル応答です
                if argv[:2] == ["docker", "ps"]:
                    # 生テーブル文字列を返却します
                    return _make_proc(0, "CONTAINER ID   IMAGE     COMMAND   STATUS\nabc1234567890   node:22   sleep     Up 5m\n")
                # docker stats 応答です
                if argv[:2] == ["docker", "stats"]:
                    # stats JSON行を返却します
                    return _make_proc(0, json.dumps({"ID": "abc1234567890", "Name": "marp-app", "CPUPerc": "1.25%", "MemUsage": "120MiB / 8GiB"}) + "\n")
                # docker top 応答です
                if argv[:2] == ["docker", "top"]:
                    # プロセステーブルを返却します
                    return _make_proc(0, "UID PID PPID CMD\nnode 42 1 python3 daemon.py\n")
                # docker inspect 応答（Privileged=True + docker.sockマウント + シークレット環境変数）です
                if argv[:2] == ["docker", "inspect"]:
                    # inspect詳細JSON配列を返却します
                    insp = [
                        {
                            "Id": "abc1234567890",
                            "HostConfig": {
                                "Privileged": True,
                                "NetworkMode": "bridge",
                                "PidMode": "",
                                "CapAdd": ["SYS_ADMIN"],
                                "CapDrop": [],
                                "ReadonlyRootfs": False,
                                "Memory": 0,
                                "NanoCpus": 0,
                                "SecurityOpt": [],
                            },
                            "Config": {
                                "WorkingDir": "/workspaces/marp-slide-mcp",
                                "User": "node",
                                "Cmd": ["sleep", "1000"],
                                "Entrypoint": [],
                                "Env": ["GITHUB_TOKEN=ghp_supersecret123456", "NODE_ENV=development"],
                            },
                            "Mounts": [
                                {"Type": "bind", "Source": "/var/run/docker.sock", "Destination": "/var/run/docker.sock", "RW": True}
                            ],
                        }
                    ]
                    # JSONを返却します
                    return _make_proc(0, json.dumps(insp))
                # その他はエラー終了します
                return _make_proc(1, "", f"unexpected: {joined}")

            # 正常・特権検出結果を検証します
            d_ok = raw_telemetry_collector.collect_docker_raw_telemetry(root, runner=_mock_docker_runner)
            # 利用可能フラグを確認します
            self.assertTrue(d_ok["available"])
            # 特権コンテナ1件・docker.sock1件を検出することを確認します
            self.assertEqual(d_ok["privileged_count"], 1)
            # docker.sockマウント検出数を確認します
            self.assertEqual(d_ok["docker_sock_count"], 1)
            # 環境変数シークレットがマスクされていることを確認します
            env_masked = d_ok["containers"][0]["conditions"]["env_masked"]
            # 生トークンが消えていることを確認します
            self.assertNotIn("ghp_supersecret123456", "\n".join(env_masked))

            # 2. Docker未導入（FileNotFoundError）およびタイムアウト時を検証します
            def _mock_unavail(argv: List[str], **_kwargs: Any) -> SimpleNamespace:
                # バイナリ未存在を模擬します
                raise FileNotFoundError("docker not found")

            # UNAVAILABLEが偽装なく返ることを確認します
            d_unavail = raw_telemetry_collector.collect_docker_raw_telemetry(root, runner=_mock_unavail)
            # 利用不可であることを確認します
            self.assertFalse(d_unavail["available"])
            # ステータスがUNAVAILABLEであることを確認します
            self.assertEqual(d_unavail["probes"]["docker_info"]["status"], "UNAVAILABLE")

            # タイムアウトを模擬するrunnerです
            def _mock_timeout(argv: List[str], **_kwargs: Any) -> SimpleNamespace:
                # TimeoutExpiredを送出します
                raise subprocess.TimeoutExpired(cmd=argv, timeout=5.0)

            # TIMEOUTが偽装なく返ることを確認します
            d_to = raw_telemetry_collector.collect_docker_raw_telemetry(root, runner=_mock_timeout)
            # ステータスがTIMEOUTであることを確認します
            self.assertEqual(d_to["probes"]["docker_info"]["status"], "TIMEOUT")

    # @test TEST-UT-023
    # 生成AI・Git・GitHub APIプローブ、ホストPC3環境プローブ、および7軸真実性クロスチェックを検証します
    def test_ai_git_host_probes_and_7_truth_checks(self) -> None:
        # 一時リポジトリ構造を作成します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートを設定します
            root = Path(tmpdir)
            # scripts/autonomous_config.json と docs/reports/daemon_state.json, daemon.pid.json を準備します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # docs/reportsディレクトリを作成します
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # 設定JSONを書き込みます
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "repositories": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "enabled": True,
                                "state_file_path": "docs/reports/daemon_state.json",
                                "active_agent_provider": "antigravity",
                                "model_name": "gemini-4-neon",
                                "thinking_level": "high",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            # 状態JSONを書き込みます
            (root / "docs" / "reports" / "daemon_state.json").write_text(
                json.dumps(
                    {
                        "last_cycle_number": 5,
                        "last_updated_at_jst": "2026-12-08T01:00:00+09:00",
                        "in_progress_issues": [49],
                        "completed_issues": [46],
                        "active_sessions": [],
                    }
                ),
                encoding="utf-8",
            )
            # PIDロックJSONを書き込みます
            (root / "docs" / "reports" / "daemon.pid.json").write_text(
                json.dumps(
                    {
                        "pid": 9999,
                        "options": {
                            "agent_provider": "antigravity",
                            "model_name": "gemini-4-neon",
                            "thinking_level": "high",
                            "simulate_workers": False,
                        },
                    }
                ),
                encoding="utf-8",
            )

            # 1. Windowsホスト模擬プローブを検証します（CommandLine取得制限区別 + Get-NetTCPConnection）
            def _mock_win_host(argv: List[str], **_kwargs: Any) -> SimpleNamespace:
                # PowerShell一括プローブの場合
                if argv[0] == "powershell.exe":
                    # OS・CPU・プロセス（うち1件はCommandLine=Noneで権限制限）・ネットワークを返却します
                    payload = {
                        "os": {"TotalVisibleMemorySize": 16777216, "FreePhysicalMemory": 8388608, "LastBootUpTime": "2026-12-07T00:00:00+09:00"},
                        "cpu_percent": 22.5,
                        "processes": [
                            {"ProcessId": 9999, "ParentProcessId": 1, "Name": "python.exe", "WorkingSetSize": 52428800, "CommandLine": "python.exe scripts/autonomous_daemon.py --model-name gemini-4-neon"},
                            {"ProcessId": 4, "ParentProcessId": 0, "Name": "System", "WorkingSetSize": 10485760, "CommandLine": None},
                        ],
                        "connections": [
                            {"State": "Listen", "LocalAddress": "127.0.0.1", "LocalPort": 8787, "RemoteAddress": "0.0.0.0", "RemotePort": 0, "OwningProcess": 100},
                            {"State": "Established", "LocalAddress": "192.168.1.10", "LocalPort": 54321, "RemoteAddress": "140.82.114.6", "RemotePort": 443, "OwningProcess": 9999},
                        ],
                    }
                    # JSON出力を返却します
                    return _make_proc(0, json.dumps(payload))
                # その他コマンドは空成功とします
                return _make_proc(0, "")

            # Windowsスコープでホストプローブを実行します
            h_win = raw_telemetry_collector.collect_host_raw_telemetry(
                root,
                runner=_mock_win_host,
                os_name="nt",
                dockerenv_exists=False,
            )
            # スコープと指標・CommandLine権限制限区別・LISTEN/外部接続分類を確認します
            self.assertEqual(h_win["execution_scope"], "host-windows")
            # CPU使用率を確認します
            self.assertEqual(h_win["cpu_memory"]["cpu_percent"], 22.5)
            # CommandLine=NoneのSystemプロセスが取得制限として区別されていることを確認します
            self.assertTrue(h_win["processes"][1]["command_line_restricted"])
            # 権限制限メッセージが含まれることを確認します
            self.assertIn("取得不可", h_win["processes"][1]["command"])
            # LISTEN 1件・外部接続 1件に分類されることを確認します
            self.assertEqual(len(h_win["listen_ports"]), 1)
            # 外部接続数を確認します
            self.assertEqual(len(h_win["external_connections"]), 1)

            # 2. Dockerコンテナスコープ警告およびLinux ps/ssプローブを検証します
            def _mock_linux_host(argv: List[str], **_kwargs: Any) -> SimpleNamespace:
                # psコマンド模擬です
                if argv[0] == "ps":
                    # ヘッダーと1行を返却します
                    return _make_proc(0, "  PID  PPID USER     %CPU %MEM ELAPSED COMMAND\n  123     1 node      1.0  0.5   00:10 python3 autonomous_gui_server.py\n")
                # ssコマンド模擬です
                if argv[0] == "ss":
                    # LISTENと外部ESTABを返却します
                    return _make_proc(0, "Netid State Recv-Q Send-Q Local Address:Port Peer Address:Port Process\ntcp LISTEN 0 128 127.0.0.1:8787 0.0.0.0:* users:((\"python3\",pid=123,fd=3))\ntcp ESTAB 0 0 172.17.0.2:41000 140.82.114.6:443 users:((\"python3\",pid=123,fd=4))\n")
                # その他は空成功です
                return _make_proc(0, "")

            # Dockerコンテナスコープで実行します
            h_docker = raw_telemetry_collector.collect_host_raw_telemetry(
                root,
                runner=_mock_linux_host,
                os_name="posix",
                dockerenv_exists=True,
            )
            # スコープがdocker-containerかつ案内警告ありであることを確認します
            self.assertEqual(h_docker["execution_scope"], "docker-container")
            # -Mode host 案内が含まれることを確認します
            self.assertIn("-Mode host", h_docker["scope_warning"])
            # プロセス一覧と接続一覧が取得できたことを確認します
            self.assertEqual(len(h_docker["processes"]), 1)
            # 外部接続が1件分類されていることを確認します
            self.assertEqual(len(h_docker["external_connections"]), 1)

            # 3. AI・Gitプローブと7軸真実性クロスチェック（乖離ケース含む）を検証します
            def _mock_ai_git_runner(argv: List[str], **_kwargs: Any) -> SimpleNamespace:
                # OS PIDコマンドライン照合で --simulate-workers と異なるモデル --model-name opus を返します
                if argv[0] == "ps":
                    # 意図的乖離を仕込んだコマンドラインを返却します
                    return _make_proc(0, "9999 python3 scripts/autonomous_daemon.py --simulate-workers --model-name opus\n")
                # git rev-parse 応答です
                if argv[:2] == ["git", "rev-parse"]:
                    # ブランチ名を返却します
                    return _make_proc(0, "feat/antigravity-2.0/issue-49/gui-raw-telemetry-monitoring-screen\n")
                # git status 応答です
                if argv[:2] == ["git", "status"]:
                    # クリーン出力を返却します
                    return _make_proc(0, "")
                # git worktree list 応答です
                if argv[:2] == ["git", "worktree"]:
                    # worktree情報を返却します
                    return _make_proc(0, "worktree /workspaces/marp-slide-mcp\nHEAD abcdef12\n")
                # git log 応答です
                if argv[:2] == ["git", "log"]:
                    # 49以外の別コミットを返却してCHK-06の乖離警告も誘発させます
                    return _make_proc(0, "abcdef123456\x1fabcdef1\x1f2026-12-08T01:00:00+09:00\x1fN-Y-Public\x1f[B4-Impl]feat: Issue #10 対応\n")
                # その他です
                return _make_proc(0, "")

            # AI・Git・GitHub APIデータを収集します
            ai_git = raw_telemetry_collector.collect_ai_and_git_raw_telemetry(
                repo_root=root,
                runner=_mock_ai_git_runner,
                daemon_status={"running": True, "pid": 9999, "started_options": {"model_name": "gemini-4-neon", "thinking_level": "high", "simulate_workers": False}},
                github_api_telemetry={
                    "latest_fetched_at_jst": "2026-12-08T01:05:00+09:00",
                    "latest_age_seconds": 5,
                    "has_error": False,
                    "entries": {"issues:N-Y-Public/marp-slide-mcp": {"last_fetched_at_jst": "2026-12-08T01:05:00+09:00", "age_seconds": 5}},
                },
            )
            # git log パース結果を確認します
            self.assertEqual(ai_git["git"]["latest_commit"]["short_hash"], "abcdef1")
            # 7軸クロスチェックを構築します
            checks = raw_telemetry_collector.build_truth_verification_checks(
                docker_data={"available": False, "probes": {"docker_info": {"status": "UNAVAILABLE", "error_detail": "no docker"}}},
                ai_git_data=ai_git,
                host_data=h_docker,
                command_data={"entries": []},
                console_data={"lines": []},
            )
            # 7軸すべて（CHK-01〜CHK-07）が存在することを確認します
            check_map = {c["check_id"]: c for c in checks}
            # 7件揃っていることを確認します
            self.assertEqual(len(checks), 7)
            # CHK-01は--simulate-workers検知でWARNになることを確認します
            self.assertEqual(check_map["CHK-01"]["status"], "WARN")
            # CHK-03はモデル不一致（gemini-4-neon vs opus）でMISMATCHになることを確認します
            self.assertEqual(check_map["CHK-03"]["status"], "MISMATCH")
            # CHK-04はDocker未稼働でUNAVAILABLEになることを確認します
            self.assertEqual(check_map["CHK-04"]["status"], "UNAVAILABLE")
            # CHK-05はdocker-containerスコープでWARNになることを確認します
            self.assertEqual(check_map["CHK-05"]["status"], "WARN")
            # CHK-06はin_progress=[49]なのに作業ツリー差分0＆コミット不一致でWARNになることを確認します
            self.assertEqual(check_map["CHK-06"]["status"], "WARN")
            # CHK-07は5秒前取得実績ありでMATCHになることを確認します
            self.assertEqual(check_map["CHK-07"]["status"], "MATCH")


# PBI-046 結合テストクラスです
class TestRawTelemetryIntegration(unittest.TestCase):
    # @test TEST-IT-019
    # GET /api/v1/raw-telemetry の認証・クエリ検証・GitHub API鮮度連携・パス境界遮断を検証します
    def test_raw_telemetry_http_api_and_github_cache_sync(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmpdir:
            # ルートPathを作成します
            root = Path(tmpdir)
            # 必要ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # docs/reportsディレクトリを作成します
            (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # 設定ファイルを書き込みます
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "gui_server": {"token_env_var": "AUTONOMOUS_GUI_TOKEN", "allowed_origins": ["http://127.0.0.1:8787"]},
                        "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "docs/reports/daemon_state.json"}],
                    }
                ),
                encoding="utf-8",
            )
            # 状態ファイルを書き込みます
            (root / "docs" / "reports" / "daemon_state.json").write_text(json.dumps({"last_cycle_number": 1}), encoding="utf-8")
            # コマンド台帳へ1件記録します
            fake_secret = "ghp_" + "IntegrationSecret123456"
            # コマンドイベントを追記します
            raw_telemetry_collector.append_raw_command_audit(
                repo_root=root,
                category="worker_stage_a",
                command_raw=f"agy --token {fake_secret}",
                status="COMPLETED",
                returncode=0,
            )
            # コンソールログへ1行追記します
            raw_telemetry_collector.append_raw_console_line(root, "integration test console line", channel="daemon")

            # _get_cached_github_items経由でGitHub APIテレメトリが記録されることを検証します
            with autonomous_gui_server._GITHUB_CACHE_LOCK:
                # テスト前にプロセス内キャッシュを初期化します
                autonomous_gui_server._GITHUB_CACHE.clear()
                # テレメトリ辞書も初期化します
                autonomous_gui_server._GITHUB_API_TELEMETRY.clear()
            # 1回目（ライブ取得）を実行します
            autonomous_gui_server._get_cached_github_items(
                kind="issues",
                repo_root=root,
                repo_id="N-Y-Public/marp-slide-mcp",
                ttl_seconds=30,
                fetcher_fn=lambda: [{"number": 49, "title": "Issue 49"}],
                use_cache=True,
            )
            # 2回目（キャッシュヒット）を実行します
            autonomous_gui_server._get_cached_github_items(
                kind="issues",
                repo_root=root,
                repo_id="N-Y-Public/marp-slide-mcp",
                ttl_seconds=30,
                fetcher_fn=lambda: [{"number": 49, "title": "Issue 49"}],
                use_cache=True,
            )
            # テレメトリスナップショットにlive=1, cache=1, latest_fetched_at_jst が記録されたことを確認します
            gh_snap = autonomous_gui_server.get_github_api_telemetry_snapshot()
            # エントリキーを確認します
            gh_entry = gh_snap["entries"]["issues:N-Y-Public/marp-slide-mcp"]
            # ライブ取得回数を確認します
            self.assertEqual(gh_entry["live_fetch_count"], 1)
            # キャッシュヒット回数を確認します
            self.assertEqual(gh_entry["cache_hit_count"], 1)
            # 実取得時刻が記録されていることを確認します
            self.assertTrue(bool(gh_snap["latest_fetched_at_jst"]))

            # トークン認証有効下での401拒否・200成功・400不正クエリ拒否を検証します
            prev_tok = os.environ.get("AUTONOMOUS_GUI_TOKEN")
            # テスト用GUIトークンを設定します
            os.environ["AUTONOMOUS_GUI_TOKEN"] = "raw-test-token"
            # 必ず環境変数を復元します
            try:
                # 1. 認証なしはHTTP 401になることを確認します
                sc_401, _, body_401, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/raw-telemetry",
                    headers={},
                    body_bytes=b"",
                    repo_root=root,
                )
                # 401ステータスを確認します
                self.assertEqual(sc_401, 401)
                # ERR-VAL-006を確認します
                self.assertEqual(json.loads(body_401)["error_code"], "ERR-VAL-006")

                # 2. 不正sectionsクエリはHTTP 400になることを確認します
                sc_400, _, body_400, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/raw-telemetry?sections=invalid_sec",
                    headers={"Authorization": "Bearer raw-test-token"},
                    body_bytes=b"",
                    repo_root=root,
                )
                # 400ステータスを確認します
                self.assertEqual(sc_400, 400)
                # ERR-VAL-006を確認します
                self.assertEqual(json.loads(body_400)["error_code"], "ERR-VAL-006")

                # 3. 範囲外console_linesはHTTP 400になることを確認します
                sc_rng, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/raw-telemetry?console_lines=9999",
                    headers={"Authorization": "Bearer raw-test-token"},
                    body_bytes=b"",
                    repo_root=root,
                )
                # 400ステータスを確認します
                self.assertEqual(sc_rng, 400)

                # 4. 正常取得（HTTP 200）で7軸クロスチェック・コマンド・コンソール・GitHub API時刻が含まれシークレット非露出であることを確認します
                sc_200, _, body_200, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/raw-telemetry?sections=all&console_lines=50&command_limit=10",
                    headers={"Authorization": "Bearer raw-test-token"},
                    body_bytes=b"",
                    repo_root=root,
                )
                # 200ステータスを確認します
                self.assertEqual(sc_200, 200)
                # レスポンス文字列にシークレットが含まれないことを確認します
                resp_text = body_200.decode("utf-8")
                # トークン非露出を確認します
                self.assertNotIn(fake_secret, resp_text)
                # JSON構造を検証します
                payload = json.loads(resp_text)
                # 7軸チェックが含まれることを確認します
                self.assertEqual(len(payload["truth_checks"]), 7)
                # GitHub APIテレメトリがCHK-07へ反映されていることを確認します
                chk07 = [c for c in payload["truth_checks"] if c["check_id"] == "CHK-07"][0]
                # MATCH判定であることを確認します
                self.assertEqual(chk07["status"], "MATCH")
                # コマンド台帳1件・コンソール1行が含まれることを確認します
                self.assertEqual(payload["commands"]["total_entries"], 1)
                # コンソール行を確認します
                self.assertIn("integration test console line", payload["console"]["raw_text"])

                # 5. 設定パス境界逸脱時はHTTP 403 ERR-VAL-006になることを確認します
                (root / "scripts" / "autonomous_config.json").write_text(
                    json.dumps({"repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "../outside_secret.json"}]}),
                    encoding="utf-8",
                )
                # リクエストを実行します
                sc_403, _, body_403, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/raw-telemetry",
                    headers={"Authorization": "Bearer raw-test-token"},
                    body_bytes=b"",
                    repo_root=root,
                )
                # 403拒否を確認します
                self.assertEqual(sc_403, 403)
                # エラーコードを確認します
                self.assertEqual(json.loads(body_403)["error_code"], "ERR-VAL-006")
            finally:
                # 環境変数を元に戻します
                if prev_tok is None:
                    # 削除します
                    os.environ.pop("AUTONOMOUS_GUI_TOKEN", None)
                else:
                    # 元の値を復元します
                    os.environ["AUTONOMOUS_GUI_TOKEN"] = prev_tok

    # @test TEST-IT-019
    # daemon_process_manager と autonomous_daemon のコマンド台帳・コンソールログ自動記録連携を検証します
    def test_daemon_and_dod_audit_wiring(self) -> None:
        # 一時リポジトリでDoDコマンド実行とデーモンログ追記を検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # ルートPathを作成します
            root = Path(tmpdir)
            # 設定ディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # 最小設定ファイルを配置します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps({"daemon": {"dod_commands": ["echo dod-ok"]}, "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "docs/reports/daemon_state.json"}]}),
                encoding="utf-8",
            )
            # run_configured_dod_commands を実行します
            ok, _msg = autonomous_daemon.run_configured_dod_commands(
                repo_root=root,
                issue_info={"issue_number": 49},
                dod_commands=["python3 -c \"print('dod-raw-line')\""],
            )
            # 成功することを確認します
            self.assertTrue(ok)
            # コマンド監査台帳へdod_commandが記録されていることを確認します
            audit_data = raw_telemetry_collector.read_raw_command_audit(repo_root=root, limit=10)
            # 完了レコードの存在を確認します
            self.assertTrue(any(e["category"] == "dod_command" and e["status"] == "COMPLETED" for e in audit_data["entries"]))
            # コンソール生ログへdodチャネル行が記録されていることを確認します
            con_data = raw_telemetry_collector.read_raw_console_lines(repo_root=root, limit=20, channel="dod")
            # 出力文字列が含まれることを確認します
            self.assertIn("dod-raw-line", con_data["raw_text"])

            # append_daemon_log_line 経由でdaemonチャネルへ永続記録されることを確認します
            daemon_process_manager.append_daemon_log_line("daemon wiring test line", repo_root=root)
            # daemonチャネルを読み込みます
            con_daemon = raw_telemetry_collector.read_raw_console_lines(repo_root=root, limit=20, channel="daemon")
            # 追記行が含まれることを確認します
            self.assertIn("daemon wiring test line", con_daemon["raw_text"])


# PBI-046 総合テストクラスです
class TestRawTelemetrySystemAndHygiene(unittest.TestCase):
    # @test TEST-ST-031
    # SCR-013フロントエンドDOM・JS制御・.gitignore除外・Q-09衛生基準を総合検証します
    def test_scr013_assets_gitignore_and_q09_hygiene(self) -> None:
        # 1. gui/index.html に SCR-013-C01〜C07 および導線ボタンが存在することを検証します
        html_text = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        # 必須要素ID一覧を定義します
        required_html_ids = [
            "btn-open-raw-telemetry",
            "btn-open-raw-from-env",
            "btn-open-raw-from-daemon",
            "scr-013",
            "scr-013-c01",
            "scr-013-c02",
            "scr-013-c03",
            "scr-013-c04",
            "scr-013-c05",
            "scr-013-c06",
            "scr-013-c07",
            "raw-truth-checks-grid",
            "raw-auto-refresh-select",
            "btn-raw-refresh",
            "btn-raw-export",
            "btn-raw-fullscreen",
            "raw-search-input",
            "raw-commands-tbody",
            "raw-console-channel",
            "raw-console-pre",
            "raw-docker-view",
            "raw-ai-view",
            "raw-host-view",
        ]
        # すべてのIDがHTML内に存在することを確認します
        for elem_id in required_html_ids:
            # id属性として含まれるか確認します
            self.assertIn(f'id="{elem_id}"', html_text)

        # 2. gui/app.js にFN-AUT-135〜140および閉鎖時タイマー停止が含まれることを検証します
        js_text = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        # 必須関数名とAPIパスを確認します
        for token in (
            "openRawTelemetryDrawer",
            "stopRawTelemetryAutoRefresh",
            "loadAndRenderRawTelemetry",
            "renderRawTelemetryView",
            "exportRawTelemetryJson",
            "switchRawTelemetryTab",
            "/api/v1/raw-telemetry",
        ):
            # JSコード内に含まれることを確認します
            self.assertIn(token, js_text)

        # 3. .gitignore に永続生ログ2ファイルが除外登録されていることを検証します
        gitignore_text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
        # コマンド台帳除外ルールを確認します
        self.assertIn("docs/reports/raw_command_audit.jsonl", gitignore_text)
        # コンソール生ログ除外ルールを確認します
        self.assertIn("docs/reports/raw_console_output.log", gitignore_text)

        # 4. 全変更対象ファイルに対して Q-09（ホスト固有絶対パス・ハングル文字混入0件）を検証します
        host_path_re = re.compile("(?:/Us" + "ers/|/ho" + "me/[A-Za-z]|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[A-Za-z0-9_.-]{2,}\\" + ")")
        # ハングル文字検出正規表現です
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 検査対象ファイル一覧を定義します
        target_files = [
            REPO_ROOT / "scripts" / "raw_telemetry_collector.py",
            REPO_ROOT / "scripts" / "autonomous_gui_server.py",
            REPO_ROOT / "scripts" / "daemon_process_manager.py",
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "gui_desktop_launcher.py",
            REPO_ROOT / "gui" / "index.html",
            REPO_ROOT / "gui" / "app.js",
            REPO_ROOT / "gui" / "styles.css",
            REPO_ROOT / "tests" / "test_raw_telemetry_monitoring.py",
        ]
        # 各ファイルを走査して違反が0件であることを確認します
        for fpath in target_files:
            # ファイルテキストを読み込みます
            txt = fpath.read_text(encoding="utf-8")
            # ホスト絶対パス非混入を確認します
            self.assertIsNone(host_path_re.search(txt), f"Host path detected in {fpath.name}")
            # ハングル文字非混入を確認します
            self.assertIsNone(hangul_re.search(txt), f"Hangul detected in {fpath.name}")


# @test TEST-ST-053
# PBI-065: CLI直接起動デーモン稼働中の生データクロスチェック(CHK-01)整合検証クラスです
class TestCliDaemonTelemetryChk01Integration(unittest.TestCase):
    # CLI起動中daemon.pid.jsonとcollect_raw_telemetry_snapshotのCHK-01真実性検証が一致することを検証します
    def test_cli_started_daemon_matches_chk01_running_telemetry(self) -> None:
        # テンプレート複製用ライブラリと同期用スレッドモジュールをインポートします
        import shutil
        import threading
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを設定します
            root = Path(tmp_dir)
            # 定時日報・週報テンプレートを一時リポジトリへ配置します
            (root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md", root / "docs" / "templates" / "tpl_96_daily_report.md")
            shutil.copy2(REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md", root / "docs" / "templates" / "tpl_97_weekly_report.md")
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # daemon状態パス設定を含む設定ファイルを配置します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                    }
                ),
                encoding="utf-8",
            )
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 同期用イベントを初期化します
            entered_evt = threading.Event()
            # 解放用イベントを初期化します
            release_evt = threading.Event()
            # テレメトリスナップショット保持用辞書を初期化します
            captured: Dict[str, Any] = {}

            # Issue取得フック内でdaemon稼働中のテレメトリ収集を実行します
            def _fetch_hook() -> List[Dict[str, Any]]:
                # GUI側の現在ステータスをSSOT経由で取得します
                curr_daemon_stat = daemon_process_manager.get_daemon_runtime_status(
                    repo_root=root,
                    state_json_path=state_path,
                    now_jst=datetime(2026, 12, 19, 10, 0, tzinfo=JST),
                )
                # 生データ監視スナップショットを収集します
                captured["snapshot"] = raw_telemetry_collector.collect_raw_telemetry_snapshot(
                    repo_root=root,
                    state_json_path=state_path,
                    sections="summary,ai",
                    daemon_status=curr_daemon_stat,
                    now_jst=datetime(2026, 12, 19, 10, 0, tzinfo=JST),
                )
                # スナップショット保存完了後に開始通知します
                entered_evt.set()
                # テスト本体からの続行合図を待ちます
                release_evt.wait(timeout=5.0)
                # 空キューを返却します
                return []

            # スレッドでCLI起動相当デーモンを実行します（定時生成枠外10:00 JSTを固定指定します）
            t = threading.Thread(
                target=lambda: autonomous_daemon.run_master_orchestrator_daemon(
                    repo_root=root,
                    issues=None,
                    state_json_path=state_path,
                    max_iterations=1,
                    poll_interval_seconds=0.0,
                    now_jst_provider=lambda _i: datetime(2026, 12, 19, 10, 0, tzinfo=JST),
                    github_fetcher=_fetch_hook,
                    allow_builtin_fallback=False,
                    verbose=False,
                ),
                daemon=True,
            )
            # デーモンスレッドを起動します
            t.start()
            # フック到達を待機します
            self.assertTrue(entered_evt.wait(timeout=5.0))
            # 進行合図を出して完了待機します
            release_evt.set()
            t.join(timeout=5.0)

            # CHK-01がMATCHかつデーモンPID一致を観測していることを検証します
            snap = captured["snapshot"]
            # PIDロック情報・OS実PID生存・GUI状態一致を確認します
            self.assertEqual(snap["ai_and_git"]["pid_lock"]["pid"], os.getpid())
            self.assertTrue(snap["ai_and_git"]["live_pid"]["alive"])
            self.assertTrue(snap["ai_and_git"]["daemon_status_snapshot"]["running"])
            # truth_checksからCHK-01を抽出します
            chk01 = next(c for c in snap["truth_checks"] if c["check_id"] == "CHK-01")
            # MATCH判定を確認します
            self.assertEqual(chk01["status"], "MATCH")


# 単体実行エントリポイントです
if __name__ == "__main__":
    # unittestランナーを実行します
    unittest.main()
