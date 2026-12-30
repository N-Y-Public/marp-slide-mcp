#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PBI-066 (Issue #72): GUI(SCR-012)からのデーモン起動時における9工程ハイブリッド設定(stage_agents)保持・SSOT保護・統合プリフライト回帰テスト群。"""

# JSON入出力モジュールをインポートします
import json
# OS環境変数操作モジュールをインポートします
import os
# 正規表現モジュールをインポートします
import re
# ファイル・ディレクトリ複製モジュールをインポートします
import shutil
# サブプロセス実行モジュールをインポートします
import subprocess
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ生成モジュールをインポートします
import tempfile
# スレッド同期モジュールをインポートします
import threading
# 単体テストフレームワークをインポートします
import unittest
import unittest.mock
# 日時およびタイムゾーン計算モジュールをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 型ヒント定義をインポートします
from typing import Any, Dict, List, Optional
# モック差し替えモジュールをインポートします
from unittest import mock

# リポジトリルートおよびscriptsディレクトリへのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scripts検索パスを先頭へ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# デーモン本体・プロセス管理・GUIサーバーのテスト対象をインポートします
import autonomous_daemon  # noqa: E402
if str(REPO_ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tests"))
from _handoff_test_support import sample_dod_command_results  # noqa: E402
import autonomous_gui_server  # noqa: E402
import daemon_process_manager  # noqa: E402

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))


# HTTP OpenAI互換チャット応答を模擬する軽量レスポンスクラスです
class _FakeHttpResponse:
    # 応答JSON辞書を受け取って初期化します
    def __init__(self, payload: Dict[str, Any]) -> None:
        # UTF-8バイト列として応答本文を保持します
        self._raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    # HTTP応答ボディを読み取るメソッドです
    def read(self) -> bytes:
        # バイト列を返却します
        return self._raw

    # コンテキストマネージャ開始メソッドです
    def __enter__(self) -> "_FakeHttpResponse":
        # 自インスタンスを返します
        return self

    # コンテキストマネージャ終了メソッドです
    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> bool:
        # 例外を再送出させるためFalseを返します
        return False


# 一時テストリポジトリに最小限の設計・テンプレート・設定ファイルを準備する補助関数です
def _prepare_stage_agents_repo(
    root: Path,
    cfg_override: Optional[Dict[str, Any]] = None,
) -> Path:
    # scriptsディレクトリとdocsディレクトリを作成します
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    # テンプレートディレクトリを作成します
    (root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # レポートディレクトリを作成します
    (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
    # バックログディレクトリを作成します
    (root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
    (root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
    (root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
    # 日報・週報・完了コメント・レビューひな型を複製します
    for tpl_name in (
        "tpl_94_independent_review.md",
        "tpl_95_issue_completion_comment.md",
        "tpl_96_daily_report.md",
        "tpl_97_weekly_report.md",
        "tpl_98_pbi_template.md",
    ):
        # テンプレートファイルをコピーします
        shutil.copy2(REPO_ROOT / "docs" / "templates" / tpl_name, root / "docs" / "templates" / tpl_name)
    # 最小PRテンプレートを配置します
    (root / ".github").mkdir(parents=True, exist_ok=True)
    # 既存のPRテンプレートをコピーします
    shutil.copy2(REPO_ROOT / ".github" / "pull_request_template.md", root / ".github" / "pull_request_template.md")

    # 実リポジトリの設定をひな型として読み込みます
    base_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # 上書き辞書がある場合はdaemonおよびrepositoriesを反映します
    if cfg_override:
        # daemon設定のマージを行います
        if isinstance(cfg_override.get("daemon"), dict):
            # daemon辞書を更新します
            base_cfg["daemon"].update(cfg_override["daemon"])
        # repositories配列の上書きを行います
        if "repositories" in cfg_override:
            # repositoriesリストを設定します
            base_cfg["repositories"] = cfg_override["repositories"]

    # 設定ファイルを書き出します
    base_cfg["daemon"]["branch_strategy"] = "local_stacked"
    cfg_path = root / "scripts" / "autonomous_config.json"
    # UTF-8で保存します
    cfg_path.write_text(json.dumps(base_cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import ensure_test_git_repo
    ensure_test_git_repo(root)
    # 状態ファイルパスを返却します
    return root / "docs" / "reports" / "daemon_state.json"


# 静的ゲートを通過するPBIファイルを生成する補助関数です
def _write_valid_pbi_file(pbi_path: Path, pbi_id: str, issue_num: int, status: str = "todo", ac_done: bool = False) -> None:
    # 親ディレクトリを作成します
    pbi_path.parent.mkdir(parents=True, exist_ok=True)
    # ACチェックマークを決定します
    chk = "x" if ac_done else " "
    # PBI本文を構築します
    body = f"""---
pbi_id: "{pbi_id}"
title: "ハイブリッド起動検証テスト"
type: "bugfix"
status: "{status}"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-050"]
---

# [{pbi_id}] ハイブリッド起動検証テスト

> 関連 GitHub Issue: [#{issue_num} - ハイブリッド起動検証テスト](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
- 各作業工程で最適な担当者を使い分ける設定が正しく引き継がれるかを確認する必要がある。
### 作業内容
- 設定された工程ごとの割り当て内容がそのまま使われることを自動確認する。
### 未対応時の影響・実害
- 工程ごとの割り当てが意図せず上書きされ、期待どおりの品質と速度が出なくなる。
### 実施による効果
- すべての工程で意図どおりの割り当てが維持され、安定した運用を継続できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** ハイブリッド設定で各工程を動作させたい
- **なぜなら (So that):** 効率と品質を両立するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- 工程別設定の適用確認

### 2.2 やらないこと (Out of Scope)
- 本番データ変更

## 3. 受け入れ基準 (Acceptance Criteria)
- [{chk}] **AC-1:** Given 設定が保存された状態, When デーモンを起動したとき, Then 工程別設定が維持されること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`
- **追加・更新したテストID:** `TEST-UT-050`
"""
    # ファイルへ書き込みます
    pbi_path.write_text(body, encoding="utf-8")


# @test TEST-UT-050
# PBI-066: validate_daemon_start_params・start_managed_daemon・build_daemon_preflight_report の単体テストクラスです
class TestDaemonStartSsotAndIntegratedPreflightUnit(unittest.TestCase):
    # 各テスト実行前にプロセス管理レジストリを初期化します
    def setUp(self) -> None:
        # レジストリロックを取得します
        with daemon_process_manager._REGISTRY.lock:
            # 既存プロセスハンドルを初期化します
            daemon_process_manager._REGISTRY.process = None
            # リポジトリルートを初期化します
            daemon_process_manager._REGISTRY.repo_root = None
            # 起動オプションを初期化します
            daemon_process_manager._REGISTRY.options = {}
            # 停止要求時刻をクリアします
            daemon_process_manager._REGISTRY.stop_requested_monotonic = None
            # 停止要求JST文字列をクリアします
            daemon_process_manager._REGISTRY.stop_requested_at_jst = ""
            # ログバッファを空にします
            daemon_process_manager._REGISTRY.log_buffer.clear()

    # 上書き3キーのERR-VAL-006拒否、CLI非付与SSOT起動、および標準9工程実使用プロバイダ統合プリフライト判定を検証します
    def test_reject_override_keys_ssot_spawn_and_integrated_preflight(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            root = Path(tmp_dir)
            # 複数プロバイダの stage_agents を設定した一時リポジトリを構築します
            state_path = _prepare_stage_agents_repo(
                root,
                cfg_override={
                    "daemon": {
                        "branch_strategy": "local_stacked",
                    },
                    "repositories": [
                        {
                            "repo_id": "N-Y-Public/marp-slide-mcp",
                            "enabled": True,
                            "max_concurrent_issues": 1,
                            "active_agent_provider": "antigravity",
                            "model_name": "gemini-4-neon",
                            "thinking_level": "default",
                            "state_file_path": "docs/reports/daemon_state.json",
                            "stage_agents": {
                                "A-Plan": {"agent_provider": "pi", "model_name": "qwen2.5-coder", "thinking_level": "medium"},
                                "A-Review": {"agent_provider": "llama-server", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"},
                                "B4-Impl": {"agent_provider": "hermes", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"},
                            },
                        }
                    ],
                },
            )

            # 1. validate_daemon_start_params が廃止済みAI上書き3キー（null/空文字/文字列）を ERR-VAL-006 で拒否することを検証します
            for forbidden_params in (
                {"agent_provider": "antigravity"},
                {"agent_provider": None},
                {"agent_provider": ""},
                {"agent_provider": "   "},
                {"model_name": "gemini-4-neon"},
                {"model_name": ""},
                {"model_name": None},
                {"thinking_level": "high"},
                {"thinking_level": None},
            ):
                # ValueError送出を確認します
                with self.assertRaises(ValueError) as val_ctx:
                    # 廃止キーを渡します
                    daemon_process_manager.validate_daemon_start_params(root, forbidden_params)
                # エラーコードが ERR-VAL-006 であることを検証します
                self.assertIn("ERR-VAL-006", str(val_ctx.exception))

            # 2. 通常起動（simulate_workers, fetch_githubのみ）では stage_agents メタ情報が返却され、CLI引数が非付与であることを確認します
            validated = daemon_process_manager.validate_daemon_start_params(
                root,
                {"simulate_workers": True, "fetch_github": False},
            )
            # 正本継承メタデータを検証します
            self.assertEqual(validated["override_mode"], "ssot_config")
            self.assertTrue(validated["stage_agents_enabled"])
            self.assertEqual(validated["stage_agents_count"], 3)
            self.assertEqual(validated["stage_providers"], ["pi", "llama-server", "hermes"])

            # モックPopenで実際に生成されるコマンド引数を捕捉します
            captured_cmd: List[str] = []
            # テスト終了待機イベントです
            done_evt = threading.Event()

            # 稼働中モックプロセスを生成するファクトリ関数です
            def _fake_popen(cmd: List[str], **_kwargs: Any) -> Any:
                # 起動引数を記録します
                captured_cmd.extend(cmd)
                # モックオブジェクトを返却します
                proc = mock.MagicMock()
                # PIDを設定します
                proc.pid = 72001
                # 未終了状態を模擬します
                proc.poll.return_value = None
                # 標準出力をNoneにします
                proc.stdout = None
                # 解放イベントまで待機します
                proc.wait.side_effect = lambda: (done_evt.wait(timeout=2.0), 0)[1]
                # 返却します
                return proc

            # 後始末を確実に実行します
            try:
                # デーモンを起動します
                start_res = daemon_process_manager.start_managed_daemon(
                    repo_root=root,
                    raw_params={"simulate_workers": True, "fetch_github": False},
                    state_json_path=state_path,
                    popen_fn=_fake_popen,
                    which_fn=lambda name: f"/mock/{name}" if name in ("pi", "hermes", "docker") else None,
                )
                # 上書き3引数がコマンドラインに1回も含まれないことを検証します
                self.assertNotIn("--agent-provider", captured_cmd)
                self.assertNotIn("--model-name", captured_cmd)
                self.assertNotIn("--thinking-level", captured_cmd)
                # started_options に正本継承メタデータとプロバイダ一覧が記録されることを確認します
                self.assertEqual(start_res["started_options"]["override_mode"], "ssot_config")
                self.assertTrue(start_res["started_options"]["stage_agents_enabled"])
                self.assertEqual(start_res["started_options"]["stage_providers"], ["pi", "llama-server", "hermes"])
            finally:
                # 待機イベントを解放します
                done_evt.set()
                # レジストリとロックファイルを掃除します
                daemon_process_manager._REGISTRY.process = None
                daemon_process_manager._REGISTRY.cleanup_stale_files(
                    daemon_process_manager._REGISTRY.pid_lock_path(root.resolve(), state_path),
                    daemon_process_manager._REGISTRY.stop_signal_path(root.resolve(), state_path),
                )

            # 3. HC-72-03 案B: 実使用ユニークプロバイダ集合統合プリフライト判定を検証します
            # 3-a. 既定 antigravity (agy) が不在でも、実使用される antigravity(他工程継承), pi, llama-server, hermes すべて揃うケースは True、他工程で antigravity が使われる場合は False となるため、まず全9工程をローカル導入済みにした状態で確認します
            full_cfg = json.loads((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # 9工程すべてを pi / hermes / llama-server のみに割り当てます（既定 antigravity は使われない状態）
            for st_key in autonomous_daemon.STANDARD_WORKFLOW_STAGES:
                # 偶数・奇数工程で割り当てます
                if st_key in ("A-Review", "B-Review"):
                    # HTTPモードプロバイダを割り当てます
                    full_cfg["repositories"][0]["stage_agents"][st_key] = {"agent_provider": "llama-server", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"}
                elif st_key.startswith("B"):
                    # hermes を割り当てます
                    full_cfg["repositories"][0]["stage_agents"][st_key] = {"agent_provider": "hermes", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"}
                else:
                    # pi を割り当てます
                    full_cfg["repositories"][0]["stage_agents"][st_key] = {"agent_provider": "pi", "model_name": "qwen2.5-coder", "thinking_level": "medium"}
            # 更新設定を保存します
            (root / "scripts" / "autonomous_config.json").write_text(json.dumps(full_cfg, ensure_ascii=False, indent=2), encoding="utf-8")

            # agy が未導入でも、実使用される pi/hermes/llama-server がすべて利用可能なら cli_available=True となることを確認します
            pre_all_ok = daemon_process_manager.build_daemon_preflight_report(
                repo_root=root,
                agent_provider=None,
                which_fn=lambda name: f"/mock/{name}" if name in ("pi", "hermes", "docker") else None,
            )
            # 統合判定が True、シミュレーション推奨が False であることを確認します
            self.assertTrue(pre_all_ok["cli_available"])
            self.assertFalse(pre_all_ok["simulate_recommended"])
            # 3プロバイダすべての内訳が含まれることを確認します
            self.assertEqual([x["provider"] for x in pre_all_ok["stage_agents_preflight"]], ["pi", "llama-server", "hermes"])

            # 3-b. 逆に agy は導入済みでも、実使用される pi だけ未検出なら cli_available=False・simulate_recommended=True となることを確認します
            pre_missing_pi = daemon_process_manager.build_daemon_preflight_report(
                repo_root=root,
                agent_provider=None,
                which_fn=lambda name: f"/mock/{name}" if name in ("agy", "hermes", "docker") else None,
            )
            # 不足ありのため False / True かつ案内文言へ pi と工程名が記載されることを確認します
            self.assertFalse(pre_missing_pi["cli_available"])
            self.assertTrue(pre_missing_pi["simulate_recommended"])
            self.assertIn("pi", pre_missing_pi["cli_guidance"])
            self.assertIn("A-Plan", pre_missing_pi["cli_guidance"])

            # 3-c. ?provider=claude-code 明示プレビュー時は単一プロバイダ検査として動作し、不正値は ERR-VAL-006 で拒否されます
            pre_preview = daemon_process_manager.build_daemon_preflight_report(
                repo_root=root,
                agent_provider="claude-code",
                which_fn=lambda name: "/mock/claude" if name == "claude" else None,
            )
            # 単一プレビュー結果を検証します
            self.assertTrue(pre_preview["cli_available"])
            self.assertEqual(pre_preview["agent_provider"], "claude-code")
            # get_daemon_runtime_status の不正プロバイダ拒否も検証します
            with self.assertRaises(ValueError):
                # 不正プロバイダを渡します
                daemon_process_manager.get_daemon_runtime_status(repo_root=root, agent_provider="bad;provider")


# @test TEST-UT-051
# PBI-066: split本番経路 worker_cmd_template 非上書き、legacy_single 互換、repo_id 伝播、環境変数整合、および SCR-012 DOM/JS 単体テストクラスです
class TestSplitWorkerTemplateDispatchAndScr012UiUnit(unittest.TestCase):
    # split 経路(worker_commands=None)での異種CLI/HTTPディスパッチ、legacy_single互換、複数リポジトリ解決、および環境変数整合を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_split_worker_dispatch_without_template_override_and_env_sync(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを設定します
            root = Path(tmp_dir)
            # 複数リポジトリを登録し、対象リポジトリ(2件目)へ異種CLI/HTTPの stage_agents を設定します
            state_path = _prepare_stage_agents_repo(
                root,
                cfg_override={
                    "daemon": {
                        "branch_strategy": "local_stacked",
                        "stage_execution_mode": "split",
                    },
                    "multi_agent_gate": {"enable_ai_stage_a_review": True, "enable_ai_stage_b_review": False},
                    "repositories": [
                        {
                            "repo_id": "N-Y-Public/other-repo",
                            "enabled": False,
                            "max_concurrent_issues": 1,
                            "active_agent_provider": "antigravity",
                            "model_name": "gemini-4-neon",
                            "thinking_level": "default",
                            "state_file_path": "docs/reports/daemon_state.json",
                            "stage_agents": {},
                        },
                        {
                            "repo_id": "N-Y-Public/target-repo",
                            "enabled": True,
                            "max_concurrent_issues": 1,
                            "active_agent_provider": "antigravity",
                            "model_name": "gemini-4-neon",
                            "thinking_level": "default",
                            "state_file_path": "docs/reports/target_repo_state.json",
                            "stage_agents": {
                                "A-Plan": {"agent_provider": "pi", "model_name": "qwen2.5-coder", "thinking_level": "medium"},
                                "A-Review": {"agent_provider": "llama-server", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default", "execution_options": {"endpoint_url": "http://127.0.0.1:19999/v1"}},
                                "B4-Impl": {"agent_provider": "hermes", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"},
                            },
                        },
                    ],
                },
            )
            # Popen実行されたコマンド一覧とHTTP呼出URLを記録します
            popen_cmds: List[List[str]] = []
            # HTTP送信URL記録用リストです
            http_urls: List[str] = []

            # 実Popenを退避してgitコマンドはそのまま実実行へパススルーします
            import subprocess as _sp_orig
            orig_popen = _sp_orig.Popen

            # 外部ワーカーサブプロセス実行を模擬するフェイクPopenです
            def _fake_worker_popen(cmd: Any, **_kwargs: Any) -> Any:
                # git証跡収集コマンドは実プロセスへパススルーします
                if isinstance(cmd, (list, tuple)) and cmd and str(cmd[0]) == "git":
                    # 実Gitコマンドを実行します
                    return orig_popen(cmd, **_kwargs)
                # 実行コマンド文字列を記録します
                cmd_str = cmd if isinstance(cmd, str) else " ".join(cmd)
                # コマンド文字列リストへ追加します
                popen_cmds.append([cmd_str])
                # コマンド文字列を結合して実行工程を判別します
                joined = cmd_str
                # モックプロセスを生成します
                proc = mock.MagicMock()
                # PIDを設定します
                proc.pid = 81000 + len(popen_cmds)
                # Stage A 時は PBI を作成します
                if "Stage A" in joined or "A-Plan" in joined:
                    # PBIパスを構築します
                    pbi_p = root / "docs" / "backlog" / "todo" / "PBI-720_split_dispatch.md"
                    # PBIを書き出します
                    _write_valid_pbi_file(pbi_p, "PBI-720", 720, status="todo", ac_done=False)
                elif "B1-Req" in joined:
                    # in_progress へ移動します
                    src = root / "docs" / "backlog" / "todo" / "PBI-720_split_dispatch.md"
                    # 移動先パスを構築します
                    dst = root / "docs" / "backlog" / "in_progress" / "PBI-720_split_dispatch.md"
                    # 設計状態へ更新します
                    _write_valid_pbi_file(dst, "PBI-720", 720, status="designing", ac_done=False)
                    # 旧ファイルを除去します
                    src.unlink(missing_ok=True)
                elif "B4-Impl" in joined:
                    # 成果物変更差分を作成します（verify_stage_b_completion検証用）
                    (root / "impl_marker.txt").write_text("ok\n", encoding="utf-8")
                elif "B5-Test" in joined:
                    # testing / AC完了状態へ更新します
                    dst = root / "docs" / "backlog" / "in_progress" / "PBI-720_split_dispatch.md"
                    # 更新します
                    _write_valid_pbi_file(dst, "PBI-720", 720, status="testing", ac_done=True)
                # 環境変数から現在の工程キーを取得します
                stage_key_env = str((_kwargs.get("env") or {}).get("AUTONOMOUS_STAGE_KEY", ""))
                # B-Review 時は7観点根拠付きPASSの独立レビューJSONを標準出力へ返却します
                if stage_key_env == "B-Review" or "Stage B最終独立レビュー" in joined or "stage_b_final" in joined:
                    # 7観点PASS JSONを構築します
                    sb_json = {
                        "decision": "PASS",
                        "checklist": [
                            {"perspective_id": 1, "perspective_name": "PBI・要件・AC完全充足性", "evidence": "docs/backlog/in_progress/PBI-720_split_dispatch.md 全AC達成を確認", "judgment": "PASS"},
                            {"perspective_id": 2, "perspective_name": "設計書差分・記述規約整合性", "evidence": "docs/01_requirements〜docs/05_traceability 整合を確認", "judgment": "PASS"},
                            {"perspective_id": 3, "perspective_name": "実装・コーディング規約準拠", "evidence": "02_coding_standards.md 準拠を確認", "judgment": "PASS"},
                            {"perspective_id": 4, "perspective_name": "境界値・エラー空間閉鎖・回帰影響", "evidence": "回帰0件を確認", "judgment": "PASS"},
                            {"perspective_id": 5, "perspective_name": "セキュリティ・PII・絶対パス非混入", "evidence": "Q-09違反0件を確認", "judgment": "PASS"},
                            {"perspective_id": 6, "perspective_name": "DoD実測エビデンス完全性", "evidence": "DoD合格を確認", "judgment": "PASS"},
                            {"perspective_id": 7, "perspective_name": "SHOULD/NITS仕分け・未決事項ゼロ確認", "evidence": "未解決事項0件を確認", "judgment": "PASS"},
                        ],
                        "must_items": [],
                        "human_check_items": [],
                        "should_items": [],
                        "nits_items": [],
                    }
                    # JSON文字列を標準出力へ設定します
                    proc.communicate.return_value = (json.dumps(sb_json, ensure_ascii=False).encode("utf-8"), b"")
                else:
                    # 標準出力・エラー出力を返却します
                    proc.communicate.return_value = (b"ok\n", b"")
                # 終了コード0を設定します
                proc.returncode = 0
                # 返却します
                return proc

            # llama-server HTTP呼出を捕捉するモックオープナーです
            def _fake_urlopen(req: Any, timeout: int = 10) -> _FakeHttpResponse:
                # 呼出URLを記録します
                http_urls.append(str(req.full_url))
                # 6観点根拠付きPASSの独立レビューJSON応答を返却します
                review_json = {
                    "decision": "PASS",
                    "checklist": [
                        {"perspective_id": 1, "perspective_name": "元Issue網羅性", "evidence": "docs/backlog/todo/PBI-001_split_dispatch.md L1-60 を確認", "judgment": "PASS"},
                        {"perspective_id": 2, "perspective_name": "既存コードベース実態整合性", "evidence": "scripts/daemon_process_manager.py L150-260 を確認", "judgment": "PASS"},
                        {"perspective_id": 3, "perspective_name": "境界値・異常系定義", "evidence": "docs/backlog/todo/PBI-001_split_dispatch.md L30-50 を確認", "judgment": "PASS"},
                        {"perspective_id": 4, "perspective_name": "セキュリティ・規約適合", "evidence": "docs/backlog/todo/PBI-001_split_dispatch.md Q-09 を確認", "judgment": "PASS"},
                        {"perspective_id": 5, "perspective_name": "曖昧さ4分類排除と HUMAN-CHECK 妥当性", "evidence": "docs/backlog/todo/PBI-001_split_dispatch.md L35-45 を確認", "judgment": "PASS"},
                        {"perspective_id": 6, "perspective_name": "ACの機械的テスト可能性", "evidence": "docs/backlog/todo/PBI-001_split_dispatch.md L42-48 を確認", "judgment": "PASS"},
                    ],
                    "must_items": [],
                    "human_check_items": [],
                    "should_items": [],
                    "nits_items": [],
                }
                # OpenAI互換応答を返却します
                return _FakeHttpResponse({"choices": [{"message": {"content": json.dumps(review_json, ensure_ascii=False)}}]})

            # CLIバイナリ検出・Popen・HTTPオープナーを差し替えて worker_commands=None かつ CLI上書きなしでサイクルを実行します
            with mock.patch("autonomous_daemon.subprocess.Popen", side_effect=_fake_worker_popen), \
                 mock.patch("autonomous_daemon.urllib.request.urlopen", side_effect=_fake_urlopen), \
                 mock.patch("autonomous_daemon.run_configured_dod_commands", return_value=(True, "ok", sample_dod_command_results(total_tests=5, passed=True))):
                # 1サイクルを実行します
                res = autonomous_daemon.execute_master_daemon_cycle(
                    repo_root=root,
                    issues=[{"number": 720, "title": "fix: hybrid dispatch", "state": "open", "labels": ["bug"], "blocked_by": []}],
                    state={},
                    state_json_path=state_path,
                    now_jst=datetime(2026, 12, 19, 10, 0, tzinfo=JST),
                    agent_provider=None,
                    model_name=None,
                    thinking_level=None,
                    worker_commands=None,
                    allow_builtin_fallback=False,
                    which_fn=lambda name: f"/mock/bin/{name}" if name in ("agy", "pi", "hermes") else None,
                    b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                    dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                    verbose=False,
                )

            # サイクル完走を検証します
            self.assertEqual(res["status"], "ISSUE_COMPLETED")
            # 実行コマンド群の先頭に /mock/bin/pi (A-Plan) および /mock/bin/hermes (B4-Impl) が現れ、agy で上書きされていないことを検証します
            flat_cmds = [" ".join(c) for c in popen_cmds]
            self.assertTrue(any("/mock/bin/pi" in cmd and "qwen2.5-coder" in cmd for cmd in flat_cmds), msg=f"pi未実行: {flat_cmds}")
            self.assertTrue(any("/mock/bin/hermes" in cmd for cmd in flat_cmds), msg=f"hermes未実行: {flat_cmds}")
            # A-Review が llama-server HTTP エンドポイントへ直接送信されたことを検証します
            self.assertTrue(any("127.0.0.1:19999/v1/chat/completions" in u for u in http_urls), msg=f"HTTP未実行: {http_urls}")
            # worker_history に複数リポジトリ(2件目)の工程別プロバイダが記録されていることを検証します
            hist = res["state"]["worker_history"]
            # A-Plan / A-Review / B4-Impl / B1-Req の履歴を検証します
            self.assertEqual(next(h for h in hist if h.get("stage") == "stage_a")["agent_provider"], "pi")
            self.assertEqual(next(h for h in hist if h.get("stage") == "review_ai")["agent_provider"], "llama-server")
            self.assertEqual(next(h for h in hist if h.get("stage") == "stage_b4_impl")["agent_provider"], "hermes")
            self.assertEqual(next(h for h in hist if h.get("stage") == "stage_b1_req")["agent_provider"], "antigravity")

            # 2. legacy_single 互換: 汎用 stage_b は引き続きリポジトリ既定値へフォールバックすることを確認します
            res_legacy_sb = autonomous_daemon.execute_stateless_worker_stage(
                stage_name="stage_b",
                issue_info={"issue_number": 720, "title": "legacy fallback"},
                repo_root=root,
                agent_role="ROLE-DEV",
                pbi_id="PBI-001",
                allow_builtin_fallback=True,
                repo_id="N-Y-Public/target-repo",
            )
            # リポジトリ既定(antigravity / gemini-4-neon)が使われることを確認します
            self.assertEqual(res_legacy_sb["agent_provider"], "antigravity")
            self.assertEqual(res_legacy_sb["model_name"], "gemini-4-neon")

            # 3. SHOULD-2: AUTONOMOUS_AGENT_PROVIDER 設定時に _resolve_cycle_stage_context が環境変数上書きと一致することを検証します
            with mock.patch.dict(os.environ, {"AUTONOMOUS_AGENT_PROVIDER": "claude-code"}, clear=False):
                # コンテキスト解決を実行します
                tel_ctx = autonomous_daemon._resolve_cycle_stage_context(
                    repo_root=root,
                    stage_key="B4-Impl",
                    default_provider="antigravity",
                    default_model="gemini-4-neon",
                    default_thinking="default",
                    default_env_type="local",
                    explicit_provider=None,
                    explicit_model=None,
                    explicit_thinking=None,
                    telemetry_repo_id="N-Y-Public/target-repo",
                )
                # 環境変数 claude-code がテレメトリと provider_arg 双方へ反映されることを確認します
                self.assertEqual(tel_ctx["agent_provider"], "claude-code")
                self.assertEqual(tel_ctx["provider_arg"], "claude-code")

    # Node.js上で SCR-012 サマリー(stage_agents有効/空時)・統合プリフライト表示・送信ペイロードを検証します
    def test_scr012_js_hybrid_summary_and_submit_payload(self) -> None:
        # Node.js VM 上で gui/app.js の描画および送信関数を実行します
        node_script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

function makeEl(id, init = {}) {
  return Object.assign({ id, textContent: "", value: "", checked: false, disabled: false, hidden: false, className: "", innerHTML: "" }, init);
}

const els = {
  "gui-server-pid": makeEl("gui-server-pid"),
  "gui-server-code-sig": makeEl("gui-server-code-sig"),
  "gui-server-exec-mode": makeEl("gui-server-exec-mode"),
  "daemon-drawer-state-pill": makeEl("daemon-drawer-state-pill"),
  "daemon-drawer-state-led": makeEl("daemon-drawer-state-led"),
  "daemon-drawer-state-label": makeEl("daemon-drawer-state-label"),
  "daemon-drawer-pid-badge": makeEl("daemon-drawer-pid-badge"),
  "preflight-exec-mode": makeEl("preflight-exec-mode"),
  "preflight-identity-gate": makeEl("preflight-identity-gate"),
  "preflight-cli-status": makeEl("preflight-cli-status"),
  "preflight-docker-status": makeEl("preflight-docker-status"),
  "preflight-token-status": makeEl("preflight-token-status"),
  "preflight-safety-limit": makeEl("preflight-safety-limit"),
  "preflight-guidance-banner": makeEl("preflight-guidance-banner"),
  "btn-daemon-start": makeEl("btn-daemon-start"),
  "btn-daemon-stop": makeEl("btn-daemon-stop"),
  "daemon-force-confirm-wrap": makeEl("daemon-force-confirm-wrap"),
  "btn-daemon-force-stop": makeEl("btn-daemon-force-stop"),
  "daemon-summary-repo": makeEl("daemon-summary-repo"),
  "daemon-summary-branch-strategy": makeEl("daemon-summary-branch-strategy"),
  "daemon-summary-conc": makeEl("daemon-summary-conc"),
  "daemon-summary-poll": makeEl("daemon-summary-poll"),
  "daemon-summary-provider": makeEl("daemon-summary-provider"),
  "daemon-summary-model": makeEl("daemon-summary-model"),
  "daemon-summary-thinking": makeEl("daemon-summary-thinking"),
  "daemon-opt-simulate": makeEl("daemon-opt-simulate", { checked: false }),
  "daemon-opt-fetch-github": makeEl("daemon-opt-fetch-github", { checked: true }),
  "daemon-logs-pre": makeEl("daemon-logs-pre"),
  "daemon-control-feedback": makeEl("daemon-control-feedback"),
};

const sandbox = {
  console, Number, String, Boolean, Array, Object, Math, JSON, Promise, Set, encodeURIComponent,
  setInterval: () => 1, clearInterval: () => {}, setTimeout: () => 1, clearTimeout: () => {},
  window: { sessionStorage: { setItem() {}, getItem() { return null; } } },
  document: {
    getElementById(id) { if (!els[id]) els[id] = makeEl(id); return els[id]; },
    querySelectorAll() { return []; },
    addEventListener() {},
    createElement(t) { return makeEl(t); },
    body: { appendChild() {}, removeChild() {} },
  },
  EventSource: function () {},
  fetch: async () => ({ ok: true, json: async () => ({}) }),
};
sandbox.globalThis = sandbox;
const ctx = vm.createContext(sandbox);
vm.runInContext(fs.readFileSync("gui/app.js", "utf8"), ctx);

vm.runInContext(`
  refreshOverview = async () => {};
  renderDaemonControlStatus = () => {};
  globalThis.__mockMode = "hybrid";
  globalThis.__apiCalls = [];
  apiFetchJson = async (url, opts = {}) => {
    globalThis.__apiCalls.push({ url, opts });
    if (url.startsWith("/api/v1/daemon/status")) {
      return {
        state: "STOPPED",
        running: false,
        pid: null,
        preflight: {
          execution_mode: "host-hybrid",
          agent_provider: "hybrid",
          cli_available: globalThis.__mockMode === "hybrid",
          simulate_recommended: globalThis.__mockMode !== "hybrid",
          stage_agents_preflight: [
            { provider: "pi", available: true },
            { provider: "llama-server", available: globalThis.__mockMode === "hybrid" },
            { provider: "hermes", available: true }
          ],
          identity_gate: { expected_github_login: "N-Y-Public" },
          provider_catalog: {}
        },
        started_options: {},
        recent_logs: []
      };
    }
    if (url === "/api/v1/config") {
      return {
        daemon: {
          branch_strategy: "local_stacked",
          poll_interval_seconds: 30,
          total_enabled_concurrency: 1,
          max_total_concurrent_issues: 10
        },
        repositories: [
          { repo_id: "N-Y-Public/repo-1", enabled: false, max_concurrent_issues: 1, active_agent_provider: "antigravity", model_name: "gemini-4-neon", thinking_level: "default", stage_agents: {} },
          {
            repo_id: "N-Y-Public/repo-2",
            enabled: true,
            max_concurrent_issues: 1,
            active_agent_provider: "antigravity",
            model_name: "gemini-4-neon",
            thinking_level: "default",
            stage_agents: globalThis.__mockMode === "empty" ? {} : {
              "A-Plan": { agent_provider: "pi", model_name: "qwen2.5-coder", thinking_level: "medium" },
              "B4-Impl": { agent_provider: "hermes", model_name: "ternary-bonsai-2.5-27b", thinking_level: "default" }
            }
          }
        ]
      };
    }
    if (url === "/healthz") return { pid: 111, code_signature: "s", execution_mode: "host-hybrid" };
    if (url === "/api/v1/daemon/start") return { pid: 9001 };
    return {};
  };
`, ctx);

(async () => {
  // 1. ハイブリッド有効時かつ複数リポジトリ一致時: ハイブリッドサマリーと複数プロバイダ検出状態が表示されます
  await ctx.loadAndRenderDaemonDrawer();
  assert.ok(els["daemon-summary-provider"].textContent.includes("9工程ハイブリッド (2工程有効: pi, hermes)"), els["daemon-summary-provider"].textContent);
  assert.ok(els["daemon-summary-model"].textContent.includes("既定継承: antigravity / gemini-4-neon"));
  assert.ok(els["preflight-cli-status"].textContent.includes("全利用可能 (pi, llama-server, hermes)"));

  // 2. 一部プロバイダ未検出時: 未検出プロバイダ名が明示されます
  ctx.__mockMode = "missing";
  await ctx.loadAndRenderDaemonDrawer();
  assert.strictEqual(els["preflight-cli-status"].textContent, "未検出 (llama-server)");

  // 3. stage_agents 空({})時: 単一既定表示になります
  ctx.__mockMode = "empty";
  await ctx.loadAndRenderDaemonDrawer();
  assert.strictEqual(els["daemon-summary-provider"].textContent, "antigravity");
  assert.strictEqual(els["daemon-summary-model"].textContent, "gemini-4-neon");

  // 4. 起動送信は simulate_workers / fetch_github のみ送信します
  els["daemon-opt-simulate"].checked = true;
  els["daemon-opt-fetch-github"].checked = false;
  await ctx.handleDaemonStartSubmit({ preventDefault() {} });
  const startReq = ctx.__apiCalls.find((c) => c.url === "/api/v1/daemon/start");
  assert.deepStrictEqual(JSON.parse(startReq.opts.body), { simulate_workers: true, fetch_github: false });
})().catch((err) => { console.error(err); process.exit(1); });
"""
        # Node.js サブプロセスで実行します
        proc = subprocess.run(
            ["node", "-e", node_script],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=20,
        )
        # 終了コード0を検証します
        self.assertEqual(proc.returncode, 0, msg=f"stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}")


# @test TEST-IT-041
# PBI-066: HTTP API (PUT repositories -> GET daemon/status -> POST daemon/start) とエラー受け皿・ERR-ENV-004 結合テストクラスです
class TestGuiDaemonStartPreserveStageAgentsIntegration(unittest.TestCase):
    # API経路・異常系受け皿(400/409/500)・CLI非付与・ERR-ENV-004を検証します
    def test_http_api_lifecycle_and_error_space(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを設定します
            root = Path(tmp_dir)
            # 初期ワークスペースを構築します
            state_path = _prepare_stage_agents_repo(root)

            # 1. PUT /api/v1/config/repositories で stage_agents を保存します
            put_payload = {
                "branch_strategy": "local_stacked",
                "poll_interval_seconds": 30,
                "repositories": [
                    {
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "enabled": True,
                        "max_concurrent_issues": 1,
                        "active_agent_provider": "antigravity",
                        "model_name": "gemini-4-neon",
                        "thinking_level": "default",
                        "state_file_path": "docs/reports/daemon_state.json",
                        "stage_agents": {
                            "A-Plan": {"agent_provider": "pi", "model_name": "qwen2.5-coder", "thinking_level": "medium"},
                            "A-Review": {"agent_provider": "llama-server", "model_name": "ternary-bonsai-2.5-27b", "thinking_level": "default"},
                        },
                    }
                ],
            }
            # fail-closed認証用テストトークンを注入します
            _tok_patch = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-prs"}, clear=False)
            _tok_patch.start()
            self.addCleanup(_tok_patch.stop)
            # PUT リクエストを実行します
            put_st, _put_ct, _put_body, _put_hdr = autonomous_gui_server.handle_gui_http_request(
                repo_root=root,
                state_json_path=state_path,
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers={"Authorization": "Bearer test-gui-tok-prs"},
                body_bytes=json.dumps(put_payload).encode("utf-8"),
                fetch_github=False,
            )
            # 保存成功を確認します
            self.assertEqual(put_st, 200)

            # 2. POST /api/v1/daemon/start へ上書きキーを送ると HTTP 400 [ERR-VAL-006] 拒否となることを確認します
            bad_st, _bad_ct, bad_body, _bad_hdr = autonomous_gui_server.handle_gui_http_request(
                repo_root=root,
                state_json_path=state_path,
                method="POST",
                raw_path="/api/v1/daemon/start",
                headers={"Authorization": "Bearer test-gui-tok-prs"},
                body_bytes=json.dumps({"agent_provider": "antigravity", "simulate_workers": True}).encode("utf-8"),
                fetch_github=False,
            )
            # HTTP 400 および ERR-VAL-006 を確認します
            self.assertEqual(bad_st, 400)
            self.assertEqual(json.loads(bad_body.decode("utf-8"))["error_code"], "ERR-VAL-006")

            # 3. 想定外内部例外時は HTTP 500 [ERR-SYS-999] で受け止められることを確認します
            with mock.patch("autonomous_gui_server.start_managed_daemon", side_effect=OSError("unexpected internal boom")):
                # POST を実行します
                err500_st, _ct500, err500_body, _hdr500 = autonomous_gui_server.handle_gui_http_request(
                    repo_root=root,
                    state_json_path=state_path,
                    method="POST",
                    raw_path="/api/v1/daemon/start",
                    headers={"Authorization": "Bearer test-gui-tok-prs"},
                    body_bytes=json.dumps({"simulate_workers": True, "fetch_github": False}).encode("utf-8"),
                    fetch_github=False,
                )
                # HTTP 500 および ERR-SYS-999 を確認します
                self.assertEqual(err500_st, 500)
                self.assertEqual(json.loads(err500_body.decode("utf-8"))["error_code"], "ERR-SYS-999")

            # 4. 工程別プロバイダの CLI 未導入時は [ERR-ENV-004] (returncode=127 / CLI_AGENT_MISSING_SKIPPED) で安全隔離されることを確認します
            # 直前のPUT設定反映と日報自動生成の未コミット衝突を避けるため .gitignore を配置しコミットします
            import subprocess as _sp
            (root / ".gitignore").write_text(
                "docs/reports/daily/*.md\ndocs/reports/weekly/*.md\ndocs/reports/handoff/\ndocs/reports/daemon_state.json\ndocs/reports/harness_state.lock\ndocs/reports/daemon.heartbeat.json\n",
                encoding="utf-8",
            )
            _sp.run(["git", "add", "."], cwd=str(root), check=True, capture_output=True)
            _sp.run(["git", "commit", "-m", "[A-Plan]docs: PUT設定反映"], cwd=str(root), check=True, capture_output=True)
            res_missing_cli = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=root,
                issues=[{"number": 721, "title": "fix: missing cli", "state": "open", "labels": ["bug"], "blocked_by": []}],
                state={},
                state_json_path=state_path,
                now_jst=datetime(2026, 12, 19, 11, 0, tzinfo=JST),
                worker_commands=None,
                allow_builtin_fallback=False,
                which_fn=lambda _name: None,
                verbose=False,
            )
            # CLI未導入隔離ステータスを確認します
            self.assertEqual(res_missing_cli["status"], "CLI_AGENT_MISSING_SKIPPED")
            self.assertIn(721, res_missing_cli["state"]["escalated_issues"])


# @test TEST-ST-054
# PBI-066: GUI起動経路→stage_agents保持→Q-09衛生・DoD不変検証の総合テストクラスです
class TestIssue72EndToEndAndSecuritySystem(unittest.TestCase):
    # PBI-066 変更対象ファイル群の Q-09（ホスト絶対パス・ハングル文字非混入）および DoD コマンド不変を検証します
    def test_q09_hygiene_and_dod_immutability(self) -> None:
        # DoDコマンドの不変性を検証します
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # 既定DoDコマンド配列を確認します
        self.assertEqual(
            real_cfg["daemon"]["dod_commands"],
            [
                "npm run build",
                "python3 -m unittest discover -s tests -p \"test_*.py\"",
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )
        # PBI-066 の所在パスを SSOT ヘルパーで動的に解決します
        from validation_rules_ssot import resolve_pbi_path
        pbi_rel = resolve_pbi_path(REPO_ROOT, "PBI-066").relative_to(REPO_ROOT).as_posix()
        # ホスト絶対パス検出用正規表現を定義します
        host_path_re = re.compile(r"(?:/Us" + r"ers/|/ho" + r"me/[A-Za-z]|[A-Za-z]:\\Users\\)")
        # ハングル文字検出用正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # PBI-066 で変更・追加した全対象ファイルを走査します
        for rel_path in (
            "scripts/daemon_process_manager.py",
            "scripts/autonomous_daemon.py",
            "gui/app.js",
            "tests/test_gui_desktop_launcher_and_daemon_control.py",
            "tests/test_preserve_stage_agents_on_gui_daemon_start.py",
            pbi_rel,
        ):
            # ファイル内容をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を検証します
            self.assertIsNone(host_path_re.search(content), msg=f"Host path detected in {rel_path}")
            # ハングル文字非混入を検証します
            self.assertIsNone(hangul_re.search(content), msg=f"Hangul detected in {rel_path}")


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # 全テストを実行します
    unittest.main()
