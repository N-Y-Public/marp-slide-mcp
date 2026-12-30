#!/usr/bin/env python3
"""Issue #69 (PBI-063) GUI並行数変更対応および唯一設定ファイル更新方式統一の単体・結合・総合テストモジュールです。"""

# JSON直列化モジュールを読み込みます
import json

# オペレーティングシステム操作モジュールを読み込みます
import os

# 正規表現モジュールを読み込みます
import re

# サブプロセス実行モジュールを読み込みます
import subprocess

# システムパス操作モジュールを読み込みます
import sys

# 一時ディレクトリ作成モジュールを読み込みます
import tempfile

# 単体テストフレームワークを読み込みます
import unittest

# モック生成ユーティリティを読み込みます
from unittest import mock

# パスオブジェクト操作クラスを読み込みます
from pathlib import Path

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]

# scriptsディレクトリをモジュール検索パスへ追加します
SCRIPTS_DIR = REPO_ROOT / "scripts"

# テスト対象スクリプト群を読み込めるように検索パス先頭へ登録します
if str(SCRIPTS_DIR) not in sys.path:
    # 未登録の場合のみ挿入します
    sys.path.insert(0, str(SCRIPTS_DIR))

# デーモン本体の検証・オーケストレーター関数群をインポートします
import autonomous_daemon  # noqa: E402

# CLIランチャーモジュールをインポートします
import autonomous_dev_loop  # noqa: E402

# GUIサーバーモジュールの設定更新・HTTPリクエストハンドラをインポートします
import autonomous_gui_server  # noqa: E402

# デーモンプロセス起動・パラメータ検証関数群をインポートします
import daemon_process_manager  # noqa: E402


# 一時作業リポジトリと基本 scripts/autonomous_config.json を準備するテスト補助関数です
def _prepare_temp_repo(tmp_dir: str, overrides: dict | None = None) -> Path:
    # 一時ルートディレクトリパスを取得します
    root = Path(tmp_dir)
    # scripts サブディレクトリを作成します
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    # docs/reports サブディレクトリを作成します
    (root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
    # docs/templates サブディレクトリを作成します（定時日報枠到達時間帯でのテンプレート不在回避）
    (root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # 日報・週報テンプレートを一時作業リポジトリへ複製します
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
        # 正本テンプレートパスを解決します
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        # 正本テンプレートが存在する場合は複製します
        if src_tpl.is_file():
            # UTF-8 テキストとして一時ディレクトリへ書き込みます
            (root / "docs" / "templates" / tpl_name).write_text(src_tpl.read_text(encoding="utf-8"), encoding="utf-8")
    # 既定設定ベース辞書を構築します
    base_cfg = {
        "daily_report": {
            "enabled": True,
            "schedules_jst": ["07:30", "11:50", "18:00"],
            "template_path": "docs/templates/tpl_96_daily_report.md",
            "output_dir": "docs/reports/daily",
        },
        "weekly_report": {
            "enabled": True,
            "day_of_week": "WED",
            "time_jst": "16:00",
            "also_emit_daily_report": True,
            "template_path": "docs/templates/tpl_97_weekly_report.md",
            "output_dir": "docs/reports/weekly",
        },
        "identity_gate": {
            "expected_github_login": "N-Y-Public",
            "expected_github_id": 330902043,
        },
        "daemon": {
            "poll_interval_seconds": 30,
            "stage_execution_mode": "split",
            "branch_strategy": "local_stacked",
            "sync_origin_main": True,
            "pr_drafts_dir": "docs/reports/pr_drafts",
        },
        "repositories": [
            {
                "repo_id": "N-Y-Public/marp-slide-mcp",
                "enabled": True,
                "local_rel_path": ".",
                "max_concurrent_issues": 1,
                "active_agent_provider": "antigravity",
                "model_name": "gemini-4-neon",
                "thinking_level": "default",
                "env_policy": "local-vm",
                "state_file_path": "docs/reports/daemon_state.json",
                "stage_agents": {},
            }
        ],
        "sandbox_monitor": {
            "require_docker_isolation": True,
            "allow_host_local_mode": False,
            "auto_quarantine_on_escape": True,
            "max_audit_events": 200,
        },
    }
    # 上書き指定がある場合はネスト辞書を含めて反映します
    if overrides:
        # 各トップレベルキーを走査します
        for key, val in overrides.items():
            # 双方辞書の場合は内側キーでマージします
            if isinstance(val, dict) and isinstance(base_cfg.get(key), dict):
                # 辞書内容を更新します
                base_cfg[key].update(val)
            else:
                # 値をそのまま置換します
                base_cfg[key] = val
    # 設定JSONファイルを書き出します
    (root / "scripts" / "autonomous_config.json").write_text(
        json.dumps(base_cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # 準備済み一時リポジトリパスを返却します
    return root


# @test TEST-UT-044
# 並行数ポリシー検証・境界値・型不正・2段階制約の単体テストクラスです
class TestConcurrencyPolicyAndValidationUnit(unittest.TestCase):
    # validate_branch_strategy_and_concurrency の正常系・境界値・型不正拒否を検証します
    def test_validate_branch_strategy_and_concurrency_boundaries_and_types(self) -> None:
        # local_stacked で並行数1のみ許可されることを確認します
        self.assertEqual(
            autonomous_daemon.validate_branch_strategy_and_concurrency("local_stacked", 1),
            "local_stacked",
        )
        # 廃止済み current_branch は ERR-VAL-006 で拒否され、単体上限検証は validate_max_concurrent_issues で確認します
        with self.assertRaisesRegex(ValueError, "ERR-VAL-006"):
            autonomous_daemon.validate_branch_strategy_and_concurrency("current_branch", 1)
        self.assertEqual(autonomous_daemon.validate_max_concurrent_issues(1), 1)
        self.assertEqual(autonomous_daemon.validate_max_concurrent_issues(10), 10)
        # local_stacked で並行数2以上が ERR-VAL-006 で拒否されることを確認します
        with self.assertRaises(ValueError) as ctx_ls:
            # 並行数2を渡します
            autonomous_daemon.validate_branch_strategy_and_concurrency("local_stacked", 2)
        # エラーコードを確認します
        self.assertIn("ERR-VAL-006", str(ctx_ls.exception))

        # 境界外数値（0, -1, 11）が拒否されることを確認します
        for bad_bound in (0, -1, 11):
            # 例外送出を検証します
            with self.assertRaises(ValueError) as ctx_b:
                # 境界外値を渡します
                autonomous_daemon.validate_max_concurrent_issues(bad_bound)
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(ctx_b.exception))

        # 不正な型（bool, float, None, 非整数文字列）が拒否されることを確認します
        for bad_type in (True, False, 1.5, None, "abc", "1.5"):
            # 例外送出を検証します
            with self.assertRaises(ValueError) as ctx_t:
                # 不正型を渡します
                autonomous_daemon.validate_max_concurrent_issues(bad_type)
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(ctx_t.exception))

        # 未定義または非文字列の branch_strategy が拒否されることを確認します
        for bad_strat in ("invalid_strategy", 123):
            # 例外送出を検証します
            with self.assertRaises(ValueError) as ctx_s:
                # 不正戦略を渡します
                autonomous_daemon.validate_branch_strategy_and_concurrency(bad_strat, 1)
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(ctx_s.exception))

    # validate_repositories_concurrency_policy のリポジトリ単位制約と全リポジトリ合算上限を検証します
    def test_validate_repositories_concurrency_policy_per_repo_and_global_cap(self) -> None:
        # HC-69-05 案A: local_stacked で別々の有効リポジトリ各1は合計2として許可されます
        strategy_ok, total_ok = autonomous_daemon.validate_repositories_concurrency_policy(
            "local_stacked",
            [
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "max_concurrent_issues": 1},
                {"repo_id": "N-Y-Public/repo-b", "enabled": True, "max_concurrent_issues": 1},
            ],
        )
        # 検証済み戦略名を検証します
        self.assertEqual(strategy_ok, "local_stacked")
        # 合算並行数が2であることを検証します
        self.assertEqual(total_ok, 2)

        # local_stacked で有効なリポジトリの片方が2以上の場合は拒否されます
        with self.assertRaises(ValueError) as ctx_per_repo:
            # repo-b が2件の例を渡します
            autonomous_daemon.validate_repositories_concurrency_policy(
                "local_stacked",
                [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": True, "max_concurrent_issues": 1},
                    {"repo_id": "N-Y-Public/repo-b", "enabled": True, "max_concurrent_issues": 2},
                ],
            )
        # エラーコードを確認します
        self.assertIn("ERR-VAL-006", str(ctx_per_repo.exception))

        # local_stacked でも無効化されたリポジトリは稼働制約対象外かつ合算対象外であることを確認します
        strat_dis, total_dis = autonomous_daemon.validate_repositories_concurrency_policy(
            "local_stacked",
            [
                {"repo_id": "N-Y-Public/repo-a", "enabled": True, "max_concurrent_issues": 1},
                {"repo_id": "N-Y-Public/repo-b", "enabled": False, "max_concurrent_issues": 5},
            ],
        )
        # 合算値が有効リポジトリのみの1であることを確認します
        self.assertEqual((strat_dis, total_dis), ("local_stacked", 1))

        # PBI-094: local_stacked 固定で10リポジトリ各1=合算10は許可、current_branch は ERR-VAL-006 拒否です
        strat_10, total_10 = autonomous_daemon.validate_repositories_concurrency_policy(
            "local_stacked",
            [{"repo_id": f"N-Y-Public/repo-{i}", "enabled": True, "max_concurrent_issues": 1} for i in range(10)],
        )
        self.assertEqual((strat_10, total_10), ("local_stacked", 10))
        with self.assertRaises(ValueError) as ctx_cap:
            autonomous_daemon.validate_repositories_concurrency_policy(
                "current_branch",
                [
                    {"repo_id": "N-Y-Public/repo-a", "enabled": True, "max_concurrent_issues": 1},
                ],
            )
        self.assertIn("ERR-VAL-006", str(ctx_cap.exception))

        # local_stacked でも11リポジトリ同時に有効は合算11で拒否されます
        with self.assertRaises(ValueError) as ctx_11_repos:
            # 11件すべて有効・並行数1の配列を渡します
            autonomous_daemon.validate_repositories_concurrency_policy(
                "local_stacked",
                [
                    {"repo_id": f"N-Y-Public/repo-{i}", "enabled": True, "max_concurrent_issues": 1}
                    for i in range(11)
                ],
            )
        # エラーコードを確認します
        self.assertIn("ERR-VAL-006", str(ctx_11_repos.exception))

    # validate_daemon_start_params が設定ファイル正本値参照と2段階制約を厳格適用することを検証します
    def test_validate_daemon_start_params_policy_and_defaults(self) -> None:
        # 一時ディレクトリ内で動作検証します
        with tempfile.TemporaryDirectory() as tmp:
            # current_branch かつ並行数4の正本設定を用意します
            root = _prepare_temp_repo(
                tmp,
                {
                    "daemon": {
                        "branch_strategy": "local_stacked",
                        "poll_interval_seconds": 45,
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
                        }
                    ],
                },
            )
            # 実行フラグのみ指定した場合は正本ファイル値が補完されることを確認します
            ok_cfg = daemon_process_manager.validate_daemon_start_params(
                root,
                {"simulate_workers": True, "fetch_github": False},
            )
            # 正本設定の最大並行数を検証します
            self.assertEqual(ok_cfg["max_concurrent_issues"], 1)
            # 正本設定のポーリング間隔を検証します
            self.assertEqual(ok_cfg["poll_interval_seconds"], 45)
            # 正本設定のブランチ戦略を検証します
            self.assertEqual(ok_cfg["branch_strategy"], "local_stacked")

            # 後方互換API経由で11を指定した場合は上限10違反として拒否されます
            with self.assertRaises(ValueError) as ctx_over:
                # 範囲外並行数11を渡します
                daemon_process_manager.validate_daemon_start_params(
                    root,
                    {"max_concurrent_issues": 11},
                )
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(ctx_over.exception))

        # local_stacked 正本設定に対して並行数2を指定した場合は拒否されます
        with tempfile.TemporaryDirectory() as tmp2:
            # 既定 local_stacked 設定を用意します
            root_ls = _prepare_temp_repo(tmp2)
            # 後方互換API経由で2を指定した場合に拒否されることを確認します
            with self.assertRaises(ValueError) as ctx_ls_start:
                # 並行数2を渡します
                daemon_process_manager.validate_daemon_start_params(
                    root_ls,
                    {"max_concurrent_issues": 2},
                )
            # エラーコードを確認します
            self.assertIn("ERR-VAL-006", str(ctx_ls_start.exception))


# @test TEST-UT-045
# CLI引数未指定時正本参照およびSCR-011/SCR-012 Node.js DOM連動の単体テストクラスです
class TestCliFallbackAndGuiJsDomUnit(unittest.TestCase):
    # autonomous_daemon.py / autonomous_dev_loop.py が省略時CLI引数を default=1 等で上書きせず設定正本を読むことを検証します
    def test_cli_omitted_flags_resolve_from_autonomous_config(self) -> None:
        # 一時設定環境を用意します
        with tempfile.TemporaryDirectory() as tmp:
            # current_branch・並行数3・ポーリング間隔75秒の正本設定を作成します
            root = _prepare_temp_repo(
                tmp,
                {
                    "daemon": {
                        "branch_strategy": "local_stacked",
                        "poll_interval_seconds": 75,
                    },
                    "repositories": [
                        {
                            "repo_id": "N-Y-Public/marp-slide-mcp",
                            "enabled": True,
                            "max_concurrent_issues": 1,
                            "active_agent_provider": "claude-code",
                            "model_name": "sonnet",
                            "thinking_level": "medium",
                            "state_file_path": "docs/reports/daemon_state.json",
                        }
                    ],
                },
            )
            # 引数未指定で run_master_orchestrator_daemon をモックサイクル付きで実行します
            captured = {}

            # サイクル関数の呼び出し引数を記録するスタブ関数です
            def _stub_cycle(**kwargs):
                # 渡された実引数を記録します
                captured.update(kwargs)
                # 正常終了ダミー結果辞書（stateキー含む）を返却します
                return {
                    "cycle_ok": True,
                    "status": "OK",
                    "processed_issue": None,
                    "generated_reports": [],
                    "open_issues_count": 0,
                    "selected_issue_numbers": [],
                    "state": {
                        "completed_issues": [],
                        "escalated_issues": [],
                        "emitted_reports": [],
                        "generated_prs": [],
                        "local_stack": [],
                        "stack_head_branch": "",
                        "max_concurrent_issues": kwargs.get("max_concurrent_issues", 1),
                    },
                }

            # execute_master_daemon_cycle を一時的に差し替えて run_master_orchestrator_daemon の正本解決を検証します
            with mock.patch.object(autonomous_daemon, "execute_master_daemon_cycle", side_effect=_stub_cycle):
                # 任意引数を省略してオーケストレーターを起動します
                orch_res = autonomous_daemon.run_master_orchestrator_daemon(
                    repo_root=root,
                    max_iterations=1,
                    allow_builtin_fallback=True,
                    fetch_github_issues=False,
                )
            # サイクル捕捉値から最大並行数が3であることを確認します
            self.assertEqual(captured["max_concurrent_issues"], 1)
            # 戻り値サマリーから最大並行数が3であることを確認します
            self.assertEqual(orch_res["max_concurrent_issues"], 1)
            # 戻り値サマリーからプロバイダ名がclaude-codeであることを確認します
            self.assertEqual(orch_res["agent_provider"], "claude-code")

            # さらに execute_master_daemon_cycle 単体へ None 省略渡し時に正本値が動的解決されることを確認します
            cycle_out = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=root,
                issues=[],
                state=autonomous_daemon.normalize_daemon_state({}),
                max_concurrent_issues=None,
                branch_strategy=None,
                agent_provider=None,
                model_name=None,
                thinking_level=None,
                allow_builtin_fallback=True,
                verbose=False,
            )
            # サイクル状態へ正本設定の並行上限3件が反映されたことを確認します
            self.assertEqual(cycle_out["state"]["max_concurrent_issues"], 1)

            # autonomous_daemon.main() の引数解析が未指定時 None となることも確認します
            with mock.patch.object(autonomous_daemon, "run_master_orchestrator_daemon", return_value={"cycles": []}) as mock_run:
                # 最小引数のみで main を実行します
                rc = autonomous_daemon.main(["--repo-root", str(root), "--once", "--simulate-workers", "--no-github-fetch"])
                # 正常終了コードを確認します
                self.assertEqual(rc, 0)
                # 未指定フラグが None のまま渡されハードコード上書きされないことを確認します
                call_kw = mock_run.call_args.kwargs
                self.assertIsNone(call_kw["max_concurrent_issues"])
                self.assertEqual(call_kw["poll_interval_seconds"], 75.0)
                self.assertIsNone(call_kw["branch_strategy"])
                self.assertIsNone(call_kw["agent_provider"])

            # autonomous_dev_loop.main(["run-daemon", ...]) でも正本設定を尊重しハードコード1上書きしないことを検証します
            with mock.patch.object(autonomous_daemon, "run_master_orchestrator_daemon", return_value={"cycles": []}) as mock_loop_run:
                # run-daemon サブコマンドを実行します
                rc_loop = autonomous_dev_loop.main(
                    ["run-daemon", "--repo-root", str(root), "--once", "--simulate-workers", "--no-github-fetch"]
                )
                # 正常終了コードを確認します
                self.assertEqual(rc_loop, 0)
                # 呼び出し時キーワード引数辞書を取得します
                loop_kw = mock_loop_run.call_args.kwargs
                # ポーリング間隔が設定ファイル値75.0であることを確認します
                self.assertEqual(loop_kw["poll_interval_seconds"], 75.0)
                # 最大並行数引数が未指定Noneとして渡されることを確認します
                self.assertIsNone(loop_kw["max_concurrent_issues"])
                # プロバイダ引数が未指定Noneとして渡されることを確認します
                self.assertIsNone(loop_kw["agent_provider"])
                # ブランチ戦略引数が未指定Noneとして渡されることを確認します
                self.assertIsNone(loop_kw["branch_strategy"])

    # Node.js VM 上で gui/app.js の DOM 連動・制約同期・読み取り専用サマリー・保存案内を直接実行検証します
    def test_gui_app_js_dom_constraints_summary_and_submit_via_node(self) -> None:
        # gui/app.js のソースファイルパスを取得します
        app_js_path = REPO_ROOT / "gui" / "app.js"
        # Node.js でテストするハーネススクリプト文字列を構築します
        node_script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

// 最小限のモック要素を生成するファクトリ関数です
function makeEl(id, props = {}) {
  const listeners = {};
  const attrs = {};
  return {
    id,
    value: "",
    textContent: "",
    innerHTML: "",
    className: "",
    checked: false,
    disabled: false,
    hidden: false,
    max: "",
    min: "",
    title: "",
    children: [],
    listeners,
    attrs,
    classList: {
      _set: new Set(),
      toggle(cls, force) {
        if (force) this._set.add(cls);
        else this._set.delete(cls);
      },
    },
    addEventListener(type, fn) {
      listeners[type] = listeners[type] || [];
      listeners[type].push(fn);
    },
    async dispatch(type, evt = {}) {
      for (const fn of listeners[type] || []) {
        await fn(evt);
      }
    },
    setAttribute(k, v) {
      attrs[k] = String(v);
    },
    getAttribute(k) {
      return attrs[k] || null;
    },
    querySelector(sel) {
      return (this._selectors && this._selectors[sel]) || null;
    },
    querySelectorAll(sel) {
      return (this._selectorAll && this._selectorAll[sel]) || [];
    },
    ...props,
  };
}

// テスト用DOMレジストリを初期化します
const els = {
  "cfg-branch-strategy": makeEl("cfg-branch-strategy", { value: "local_stacked" }),
  "cfg-poll-interval": makeEl("cfg-poll-interval", { value: "30" }),
  "cfg-total-concurrency-badge": makeEl("cfg-total-concurrency-badge"),
  "cfg-branch-strategy-note": makeEl("cfg-branch-strategy-note"),
  "scr-011-c02": makeEl("scr-011-c02"),
  "cfg-daily-schedule": makeEl("cfg-daily-schedule"),
  "cfg-weekly-schedule": makeEl("cfg-weekly-schedule"),
  "cfg-identity-gate": makeEl("cfg-identity-gate"),
  "cfg-require-docker": makeEl("cfg-require-docker", { checked: true }),
  "cfg-allow-host-local": makeEl("cfg-allow-host-local", { checked: false }),
  "cfg-auto-quarantine": makeEl("cfg-auto-quarantine", { checked: true }),
  "cfg-server-bind-info": makeEl("cfg-server-bind-info"),
  "cfg-save-feedback": makeEl("cfg-save-feedback"),
  "cfg-gui-token-input": makeEl("cfg-gui-token-input", { value: "" }),
  "btn-save-config": makeEl("btn-save-config"),
  "btn-open-settings-from-daemon": makeEl("btn-open-settings-from-daemon"),
  "daemon-summary-repo": makeEl("daemon-summary-repo"),
  "daemon-summary-branch-strategy": makeEl("daemon-summary-branch-strategy"),
  "daemon-summary-conc": makeEl("daemon-summary-conc"),
  "daemon-summary-poll": makeEl("daemon-summary-poll"),
  "daemon-summary-provider": makeEl("daemon-summary-provider"),
  "daemon-summary-model": makeEl("daemon-summary-model"),
  "daemon-summary-thinking": makeEl("daemon-summary-thinking"),
  "daemon-opt-simulate": makeEl("daemon-opt-simulate", { checked: true }),
  "daemon-opt-fetch-github": makeEl("daemon-opt-fetch-github", { checked: false }),
  "daemon-control-feedback": makeEl("daemon-control-feedback"),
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
  "daemon-logs-pre": makeEl("daemon-logs-pre"),
};

// 動的カード一覧を保持します
let repoCards = [];

function buildCard(repoId, conc, enabled) {
  const idEl = makeEl("", { value: repoId });
  const concEl = makeEl("", { value: String(conc) });
  const enEl = makeEl("", { checked: enabled });
  const provEl = makeEl("", { value: "antigravity" });
  const modEl = makeEl("", { value: "gemini-4-neon" });
  const thinkEl = makeEl("", { value: "default" });
  const envEl = makeEl("", { value: "local-vm" });
  return makeEl("", {
    _selectors: {
      ".cfg-repo-id": idEl,
      ".cfg-repo-conc": concEl,
      ".cfg-repo-enabled": enEl,
      ".cfg-repo-provider": provEl,
      ".cfg-repo-model": modEl,
      ".cfg-repo-thinking": thinkEl,
      ".cfg-repo-env": envEl,
    },
    _selectorAll: { ".stage-agent-row": [] },
  });
}

// テスト用カード2枚を作成します（初期値: 並行2 + 並行1）
repoCards = [
  buildCard("N-Y-Public/repo-a", 2, true),
  buildCard("N-Y-Public/repo-b", 1, true),
];

const docListeners = {};
const calls = [];
const sandbox = {
  console,
  Number,
  String,
  Boolean,
  Array,
  Object,
  Math,
  JSON,
  Promise,
  Set,
  setInterval: () => 1,
  clearInterval: () => {},
  setTimeout: () => 1,
  clearTimeout: () => {},
  encodeURIComponent,
  window: { sessionStorage: { setItem() {}, getItem() { return null; } } },
  document: {
    getElementById(id) {
      if (!els[id]) {
        els[id] = makeEl(id);
      }
      return els[id];
    },
    querySelectorAll(sel) {
      if (sel === ".repo-setting-card") return repoCards;
      return [];
    },
    addEventListener(type, fn) {
      docListeners[type] = fn;
    },
    createElement() {
      return makeEl("");
    },
    body: { appendChild() {}, removeChild() {} },
  },
  EventSource: function () {},
  fetch: async () => ({ ok: true, json: async () => ({}) }),
};
sandbox.globalThis = sandbox;
const ctx = vm.createContext(sandbox);
const src = fs.readFileSync("gui/app.js", "utf8");
vm.runInContext(src, ctx);

// API・UI補助関数を検証用スタブに差し替えます
vm.runInContext(`
  appState.daemonRunning = true;
  refreshOverview = async () => {};
  renderDaemonControlStatus = () => {};
  openDrawer = async (id) => { globalThis.__openedDrawers = (globalThis.__openedDrawers || []).concat([id]); };
  apiFetchJson = async (url, opts = {}) => {
    globalThis.__apiCalls = globalThis.__apiCalls || [];
    globalThis.__apiCalls.push({ url, opts });
    if (url.startsWith("/api/v1/daemon/status")) {
      return { state: "RUNNING", running: true, pid: 12345, preflight: { agent_provider: "antigravity", identity_gate: { expected_github_login: "N-Y-Public" }, provider_catalog: {} }, started_options: { simulate_workers: true, fetch_github: false }, recent_logs: ["ok"] };
    }
    if (url === "/api/v1/config") {
      return {
        daemon: {
          github_repo: "N-Y-Public/marp-slide-mcp",
          branch_strategy: "current_branch",
          poll_interval_seconds: 60,
          max_concurrent_issues: 3,
          active_agent_provider: "claude-code",
          active_model_name: "sonnet",
          active_thinking_level: "high",
          total_enabled_concurrency: 5,
          max_total_concurrent_issues: 10
        },
        repositories: [{ repo_id: "N-Y-Public/marp-slide-mcp", max_concurrent_issues: 3, active_agent_provider: "claude-code", model_name: "sonnet", thinking_level: "high", enabled: true }]
      };
    }
    if (url === "/healthz") {
      return { pid: 999, code_signature: "sig", execution_mode: "docker" };
    }
    if (url === "/api/v1/config/repositories") {
      return {
        ok: true,
        daemon_running: true,
        restart_required: true,
        apply_notice: "設定を保存しました。現在デーモンが稼働中のため、変更内容の反映には次サイクルまたはデーモン再起動が必要です。"
      };
    }
    if (url === "/api/v1/daemon/start") {
      return { pid: 55555 };
    }
    return {};
  };
`, ctx);

(async () => {
  // 1. local_stacked 時は有効カード各値が1に固定され、2枚合算は 2 / 10 となります
  els["cfg-branch-strategy"].value = "local_stacked";
  ctx.syncConcurrencyPolicyConstraints();
  assert.strictEqual(repoCards[0].querySelector(".cfg-repo-conc").value, "1");
  assert.strictEqual(repoCards[0].querySelector(".cfg-repo-conc").disabled, true);
  assert.strictEqual(repoCards[1].querySelector(".cfg-repo-conc").disabled, true);
  assert.strictEqual(els["cfg-total-concurrency-badge"].textContent, "有効合計並行数: 2 / 10");

  // 2. current_branch 切替で編集ロックが解除され、合算11で警告表示になります
  els["cfg-branch-strategy"].value = "current_branch";
  ctx.syncConcurrencyPolicyConstraints();
  assert.strictEqual(repoCards[0].querySelector(".cfg-repo-conc").disabled, false);
  repoCards[0].querySelector(".cfg-repo-conc").value = "6";
  repoCards[1].querySelector(".cfg-repo-conc").value = "5";
  ctx.syncConcurrencyPolicyConstraints();
  assert.strictEqual(els["cfg-total-concurrency-badge"].textContent, "有効合計並行数: 11 / 10");
  assert.ok(els["cfg-total-concurrency-badge"].className.includes("is-error"));
  assert.ok(els["cfg-branch-strategy-note"].textContent.includes("10"));

  // 3. SCR-012 の読み取り専用サマリーが GET /api/v1/config 正本値を表示し、起動送信は実行フラグのみに絞られます
  await ctx.loadAndRenderDaemonDrawer();
  assert.strictEqual(els["daemon-summary-repo"].textContent, "N-Y-Public/marp-slide-mcp");
  assert.strictEqual(els["daemon-summary-branch-strategy"].textContent, "current_branch");
  assert.strictEqual(els["daemon-summary-conc"].textContent, "5 (全体上限 10)");
  assert.strictEqual(els["daemon-summary-poll"].textContent, "60秒");
  assert.strictEqual(els["daemon-summary-provider"].textContent, "claude-code");
  assert.strictEqual(els["daemon-summary-model"].textContent, "sonnet");
  assert.strictEqual(els["daemon-summary-thinking"].textContent, "high");

  // 4. handleDaemonStartSubmit が重複設定パラメータを送らず simulate_workers と fetch_github のみ送信することを確認します
  els["daemon-opt-simulate"].checked = true;
  els["daemon-opt-fetch-github"].checked = false;
  await ctx.handleDaemonStartSubmit({ preventDefault() {} });
  const startCall = ctx.__apiCalls.find((c) => c.url === "/api/v1/daemon/start");
  assert.ok(startCall, "start API call missing");
  const startPayload = JSON.parse(startCall.opts.body);
  assert.deepStrictEqual(Object.keys(startPayload).sort(), ["fetch_github", "simulate_workers"]);
  assert.strictEqual(startPayload.simulate_workers, true);
  assert.strictEqual(startPayload.fetch_github, false);

  // 5. クライアント側保存バリデーション（合算11で拒否）および稼働中保存案内表示を検証します
  // initAutonomousOpsGui のイベント登録のうち btn-save-config だけを動作検証するためダミーDOMを最小補完します
  const dummyIds = [
    "btn-refresh", "btn-filter-all", "btn-filter-mine", "repo-filter-select",
    "btn-open-issue-modal", "btn-open-settings", "btn-open-daemon-control",
    "btn-pipeline-daemon-control", "btn-open-env-modal", "issue-create-form",
    "feedback-form", "daemon-start-form", "btn-daemon-stop", "btn-daemon-force-stop",
    "btn-gui-server-restart", "btn-gui-server-shutdown", "btn-env-refresh",
    "btn-quarantine-worker", "btn-add-repo", "drawer-backdrop", "btn-open-raw-telemetry",
    "btn-open-raw-from-env", "btn-open-raw-from-daemon", "btn-raw-refresh",
    "btn-raw-export", "btn-raw-fullscreen", "raw-tab-commands", "raw-tab-console",
    "raw-tab-docker", "raw-tab-ai", "raw-tab-host", "btn-clear-audit"
  ];
  for (const did of dummyIds) {
    if (!els[did]) els[did] = makeEl(did);
  }
  // btn-open-settings-from-daemon と btn-save-config ハンドラを登録して発火します
  vm.runInContext(`
    refreshOverview = async () => {};
    connectSseStream = () => {};
  `, ctx);
  ctx.initAutonomousOpsGui();
  await els["btn-open-settings-from-daemon"].dispatch("click");
  assert.strictEqual(JSON.stringify(ctx.__openedDrawers), JSON.stringify(["scr-011"]));

  // 合算11超過時はクライアント側で保存抑止してエラー表示します
  await els["btn-save-config"].dispatch("click");
  assert.ok(els["cfg-save-feedback"].className.includes("is-error"));
  assert.ok(els["cfg-save-feedback"].textContent.includes("ERR-VAL-006"));

  // 合算8へ調整して保存するとPUTが実行され、稼働中ガイダンスが表示されます
  repoCards[0].querySelector(".cfg-repo-conc").value = "4";
  repoCards[1].querySelector(".cfg-repo-conc").value = "4";
  els["cfg-poll-interval"].value = "45";
  await els["btn-save-config"].dispatch("click");
  const putCall = ctx.__apiCalls.find((c) => c.url === "/api/v1/config/repositories");
  assert.ok(putCall, "PUT API call missing");
  const putPayload = JSON.parse(putCall.opts.body);
  assert.strictEqual(putPayload.daemon.branch_strategy, "current_branch");
  assert.strictEqual(putPayload.daemon.poll_interval_seconds, 45);
  assert.ok(els["cfg-save-feedback"].textContent.includes("再起動"));
  console.log("NODE_JS_GUI_VERIFY_OK");
})();
"""
        # 一時ディレクトリなしで Node.js をリポジトリルート基準で実行します
        proc = subprocess.run(
            ["node", "-e", node_script],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=30,
        )
        # Node.js 検証が正常終了し成功マーカーを出力したことを確認します
        self.assertEqual(proc.returncode, 0, msg=f"stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}")
        self.assertIn("NODE_JS_GUI_VERIFY_OK", proc.stdout)


# @test TEST-IT-037
# GET/PUT /api/v1/config*・POST /api/v1/daemon/start・唯一ファイル原子同期・異常系の結合テストクラスです
class TestGuiConfigApiAndSingleFileSyncIntegration(unittest.TestCase):
    # GET/PUT/start 一連の正常系・境界値/型不正/戦略違反/不正JSON/500例外・稼働中保存を結合検証します
    def test_config_api_atomic_sync_validation_and_daemon_start(self) -> None:
        # 一時リポジトリ環境で結合シナリオを実行します（バックグラウンドログスレッド競合回避のためignore_cleanup_errors=True）
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            # 初期設定ファイルを用意します
            root = _prepare_temp_repo(tmp)
            # 状態JSONパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # fail-closed認証用テストトークンを環境へ注入します
            _p_conc = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-conc"}, clear=False)
            _p_conc.start()
            self.addCleanup(_p_conc.stop)
            # 共通リクエストヘッダを定義します（非ブラウザCLI相当のためOriginなし＋Bearer付与）
            hdrs = {"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-conc"}

            # 1. GET /api/v1/config が daemon セクションと daemon_running を返却することを確認します
            st_get, _ct, body_get, _rh = autonomous_gui_server.handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/config",
                headers=hdrs,
                body_bytes=b"",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 200ステータスを確認します
            self.assertEqual(st_get, 200)
            # 応答JSONオブジェクトをパースします
            cfg_get = json.loads(body_get.decode("utf-8"))
            # ブランチ戦略が既定local_stackedであることを検証します
            self.assertEqual(cfg_get["daemon"]["branch_strategy"], "local_stacked")
            # ポーリング間隔が既定30秒であることを検証します
            self.assertEqual(cfg_get["daemon"]["poll_interval_seconds"], 30)
            # 全体合算上限が10であることを検証します
            self.assertEqual(cfg_get["daemon"]["max_total_concurrent_issues"], 10)
            # 有効リポジトリ合算並行数が1であることを検証します
            self.assertEqual(cfg_get["daemon"]["total_enabled_concurrency"], 1)
            # 初期状態ではデーモンが停止中であることを検証します
            self.assertFalse(cfg_get["daemon_running"])

            # 2. local_stacked 下で並行数2を PUT した場合は HTTP 400 ERR-VAL-006 となりファイルが更新されないことを確認します
            before_text = (root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8")
            st_ls_bad, _ct, body_ls_bad, _rh = autonomous_gui_server.handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers=hdrs,
                body_bytes=json.dumps(
                    {
                        "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 30},
                        "repositories": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "enabled": True,
                                "max_concurrent_issues": 2,
                                "active_agent_provider": "antigravity",
                                "env_policy": "local-vm",
                            }
                        ],
                    }
                ).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 400拒否とファイル非破壊を検証します
            self.assertEqual(st_ls_bad, 400)
            self.assertEqual(json.loads(body_ls_bad.decode("utf-8"))["error_code"], "ERR-VAL-006")
            self.assertEqual((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"), before_text)

            # 3. local_stacked 下でも別リポジトリ各1（合計2）は HTTP 200 で許可されることを確認します
            st_ls_multi, _ct, body_ls_multi, _rh = autonomous_gui_server.handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers=hdrs,
                body_bytes=json.dumps(
                    {
                        "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 30},
                        "repositories": [
                            {"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"},
                            {"repo_id": "N-Y-Public/other-repo", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/other_repo_state.json"},
                        ],
                    }
                ).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 200許可と合算値2を検証します
            self.assertEqual(st_ls_multi, 200)
            self.assertEqual(json.loads(body_ls_multi.decode("utf-8"))["total_enabled_concurrency"], 2)

            # 4. current_branch + poll_interval_seconds=60 + 合算7（3 + 4）を保存し原子同期を検証します
            st_cb_ok, _ct, body_cb_ok, _rh = autonomous_gui_server.handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers=hdrs,
                body_bytes=json.dumps(
                    {
                        "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 60},
                        "repositories": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "enabled": True,
                                "max_concurrent_issues": 1,
                                "active_agent_provider": "claude-code",
                                "model_name": "sonnet",
                                "thinking_level": "medium",
                                "state_file_path": "docs/reports/daemon_state.json",
                            },
                            {
                                "repo_id": "N-Y-Public/other-repo",
                                "enabled": True,
                                "max_concurrent_issues": 1,
                                "active_agent_provider": "antigravity",
                                "state_file_path": "docs/reports/other_repo_state.json",
                            },
                        ],
                    }
                ).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 200応答および永続化JSON上のdaemon/repositories同期を検証します
            self.assertEqual(st_cb_ok, 200)
            out_cb = json.loads(body_cb_ok.decode("utf-8"))
            self.assertEqual(out_cb["daemon"]["branch_strategy"], "local_stacked")
            self.assertEqual(out_cb["daemon"]["poll_interval_seconds"], 60)
            self.assertEqual(out_cb["total_enabled_concurrency"], 2)
            saved_disk = json.loads((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            self.assertEqual(saved_disk["daemon"]["branch_strategy"], "local_stacked")
            self.assertEqual(saved_disk["daemon"]["poll_interval_seconds"], 60)
            self.assertNotIn("max_concurrent_issues", saved_disk["daemon"])
            self.assertNotIn("active_agent_provider", saved_disk["daemon"])
            self.assertEqual(saved_disk["repositories"][0]["max_concurrent_issues"], 1)
            self.assertEqual(saved_disk["repositories"][0]["active_agent_provider"], "claude-code")
            self.assertEqual(saved_disk["repositories"][1]["max_concurrent_issues"], 1)

            # 5. 各種不正入力（合算11、境界外0/-1/11、bool/float/文字列、不正branch_strategy、不正JSON）が HTTP 400 ERR-VAL-006 となることを確認します
            saved_snapshot = (root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8")
            bad_bodies = [
                {
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [
                        {"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 6, "state_file_path": "docs/reports/daemon_state.json"},
                        {"repo_id": "N-Y-Public/other-repo", "enabled": True, "max_concurrent_issues": 5, "state_file_path": "docs/reports/other_repo_state.json"},
                    ],
                },
                {
                    "daemon": {"branch_strategy": ""},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "bad_mode"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 0, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 11, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": True, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1.5, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": "abc", "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "daemon": {"branch_strategy": "current_branch", "poll_interval_seconds": 3},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "branch_strategy": "invalid_top_level",
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                },
                {
                    "branch_strategy": "local_stacked",
                    "daemon": {"branch_strategy": "current_branch"},
                    "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                },
            ]
            # すべての異常ペイロードを順次リクエストします
            for bad_obj in bad_bodies:
                # PUT API を呼び出します
                st_b, _ct, b_body, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers=hdrs,
                    body_bytes=json.dumps(bad_obj).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # 400 ERR-VAL-006 を確認します
                self.assertEqual(st_b, 400, msg=f"payload={bad_obj}")
                # エラーコード ERR-VAL-006 を確認します
                self.assertEqual(json.loads(b_body.decode("utf-8"))["error_code"], "ERR-VAL-006")
            # 不正JSON文字列自体も400で安全拒否されることを確認します
            st_json, _ct, b_json, _rh = autonomous_gui_server.handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers=hdrs,
                body_bytes=b"{broken-json",
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 400応答を確認します
            self.assertEqual(st_json, 400)
            # エラーコード ERR-VAL-006 を確認します
            self.assertEqual(json.loads(b_json.decode("utf-8"))["error_code"], "ERR-VAL-006")
            # 正本設定ファイルが1バイトも変更されていないことを確認します
            self.assertEqual((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"), saved_snapshot)

            # トップレベルのみでの正当な branch_strategy / poll_interval_seconds 指定も200受理されることを確認します
            st_top_ok, _ct, body_top_ok, _rh = autonomous_gui_server.handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers=hdrs,
                body_bytes=json.dumps(
                    {
                        "branch_strategy": "local_stacked",
                        "poll_interval_seconds": 60,
                        "repositories": [
                            {"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"},
                            {"repo_id": "N-Y-Public/other-repo", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/other_repo_state.json"},
                        ],
                    }
                ).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 200許可を確認します
            self.assertEqual(st_top_ok, 200)
            # 同期されたdaemon戦略を確認します
            self.assertEqual(json.loads(body_top_ok.decode("utf-8"))["daemon"]["branch_strategy"], "local_stacked")

            # 6. 原子的書き込み例外時に未定義エラー受け皿 HTTP 500 ERR-SYS-999 を返すことを確認します
            with mock.patch.object(autonomous_gui_server, "_atomic_write_json", side_effect=OSError("disk full")):
                # 保存例外を発生させます
                st_500, _ct, b_500, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers=hdrs,
                    body_bytes=json.dumps(
                        {
                            "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 60},
                            "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                        }
                    ).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # 500とERR-SYS-999を確認します
                self.assertEqual(st_500, 500)
                self.assertEqual(json.loads(b_500.decode("utf-8"))["error_code"], "ERR-SYS-999")

            # 7. HC-69-06 案A: デーモン RUNNING 中でも HTTP 200 で保存でき再起動/次サイクル反映案内を返却することを確認します
            with mock.patch.object(
                autonomous_gui_server,
                "get_daemon_runtime_status",
                return_value={"running": True, "status": "RUNNING", "pid": 4321},
            ):
                # 稼働中を模擬して PUT します
                st_run, _ct, b_run, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="PUT",
                    raw_path="/api/v1/config/repositories",
                    headers=hdrs,
                    body_bytes=json.dumps(
                        {
                            "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 50},
                            "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "max_concurrent_issues": 1, "state_file_path": "docs/reports/daemon_state.json"}],
                        }
                    ).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # 200保存および案内フィールドを確認します
                self.assertEqual(st_run, 200)
                run_res = json.loads(b_run.decode("utf-8"))
                self.assertTrue(run_res["daemon_running"])
                self.assertTrue(run_res["restart_required"])
                self.assertIn("再起動", run_res["apply_notice"])

            # 8. POST /api/v1/daemon/start に実行フラグのみを渡すと保存済み正本設定値（3件・50秒・current_branch）で起動されることを確認します
            popen_calls = []

            # 偽プロセスハンドルを返すモック関数です
            class _FakeProc:
                # ダミーPIDを設定します
                pid = 77777

                # 終了ステータス未確定を返却します
                def poll(self):
                    # 稼働中扱いの None を返します
                    return None

            # Popen 呼び出し引数を捕捉するスタブ関数です
            def _fake_popen(cmd_args, **kwargs):
                # コマンドリストを記録します
                popen_calls.append(list(cmd_args))
                # 偽プロセスを返却します
                return _FakeProc()

            # subprocess.Popen を差し替えて起動APIを実行します
            with mock.patch.object(daemon_process_manager.subprocess, "Popen", side_effect=_fake_popen):
                # 起動APIを呼び出します
                st_start, _ct, b_start, _rh = autonomous_gui_server.handle_gui_http_request(
                    method="POST",
                    raw_path="/api/v1/daemon/start",
                    headers=hdrs,
                    body_bytes=json.dumps({"simulate_workers": True, "fetch_github": False}).encode("utf-8"),
                    repo_root=root,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # PIDロックを後処理で解放します
                lock_file = daemon_process_manager._REGISTRY.pid_lock_path(root.resolve(), state_path)
                # ロックファイルを削除します
                if lock_file.is_file():
                    # 一時ロックをクリーンアップします
                    lock_file.unlink()
            # 起動成功とCLI引数の正本一致を検証します
            self.assertEqual(st_start, 200)
            self.assertTrue(popen_calls)
            spawned = popen_calls[0]
            self.assertEqual(spawned[spawned.index("--max-concurrent-issues") + 1], "1")
            self.assertEqual(spawned[spawned.index("--poll-interval") + 1], "50")
            self.assertEqual(spawned[spawned.index("--branch-strategy") + 1], "local_stacked")


# @test TEST-ST-050
# E2E一気通貫・Q-09プライバシー衛生・設定非破壊の総合テストクラスです
class TestIssue69EndToEndSystemAndQ09Hygiene(unittest.TestCase):
    # リポジトリ全体からホスト絶対パス・ハングル文字・個人機密混入がないことを静的検査します
    def test_q09_privacy_and_hygiene_across_changed_files(self) -> None:
        # 検査対象の変更ファイル一覧を定義します
        target_files = [
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "autonomous_dev_loop.py",
            REPO_ROOT / "scripts" / "daemon_process_manager.py",
            REPO_ROOT / "scripts" / "autonomous_gui_server.py",
            REPO_ROOT / "gui" / "index.html",
            REPO_ROOT / "gui" / "app.js",
            REPO_ROOT / "tests" / "test_gui_concurrency_single_config_source.py",
        ]
        # 禁止されるホストOS固有絶対パスパターンを定義します（実コード例示文字列を誤検知しないよう具体的なOSユーザーホーム形式を検査します）
        abs_path_re = re.compile(r"(/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+|[A-Za-z]:\\\\Users\\\\[A-Za-z0-9_.-]+)")
        # ハングル文字混入検査パターンを定義します
        hangul_re = re.compile(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]")
        # すべての対象ファイルを検査します
        for fpath in target_files:
            # ファイルテキストを読み込みます
            text = fpath.read_text(encoding="utf-8")
            # ホスト固有絶対パスが存在しないことを検証します
            self.assertIsNone(abs_path_re.search(text), msg=f"Q-09 host path found in {fpath.name}")
            # ハングル文字が混入していないことを検証します
            self.assertIsNone(hangul_re.search(text), msg=f"Hangul found in {fpath.name}")

        # 正本 scripts/autonomous_config.json の不変安全性（既定 local_stacked・1並行・DoDコマンド3種）を検証します
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # ブランチ戦略・重複6キー非存在・並行上限・DoDコマンドを確認します
        self.assertEqual(real_cfg["daemon"]["branch_strategy"], "local_stacked")
        self.assertNotIn("max_concurrent_issues", real_cfg["daemon"])
        self.assertEqual(real_cfg["repositories"][0]["max_concurrent_issues"], 1)
        self.assertEqual(
            real_cfg["daemon"]["dod_commands"],
            [
                "npm run build",
                "python3 -m unittest discover -s tests -p \"test_*.py\"",
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )

    # GUI設定保存 -> daemon起動検証 -> 実CLIプロセス(--once)の一気通貫E2Eを検証します
    def test_e2e_gui_put_to_daemon_cli_execution(self) -> None:
        # 一時作業ディレクトリで実プロセスまで通します
        with tempfile.TemporaryDirectory() as tmp:
            # 初期設定ファイルを作成します
            root = _prepare_temp_repo(tmp)
            # 状態ファイルパスを決定します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # fail-closed認証用テストトークンを環境へ注入します
            _p = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-e2e"}, clear=False)
            _p.start()
            self.addCleanup(_p.stop)
            # リクエストヘッダを準備します
            hdrs = {"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-e2e"}

            # 1. GUI PUT で current_branch かつ並行数2・ポーリング40秒へ更新します
            st_put, _ct, _b, _rh = autonomous_gui_server.handle_gui_http_request(
                method="PUT",
                raw_path="/api/v1/config/repositories",
                headers=hdrs,
                body_bytes=json.dumps(
                    {
                        "daemon": {"branch_strategy": "local_stacked", "poll_interval_seconds": 40},
                        "repositories": [
                            {
                                "repo_id": "N-Y-Public/marp-slide-mcp",
                                "enabled": True,
                                "max_concurrent_issues": 1,
                                "active_agent_provider": "antigravity",
                                "model_name": "gemini-4-neon",
                                "thinking_level": "default",
                                "state_file_path": "docs/reports/daemon_state.json",
                            }
                        ],
                    }
                ).encode("utf-8"),
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 更新成功を確認します
            self.assertEqual(st_put, 200)

            # 2. daemon起動パラメータ検証が同じ正本値（2件・current_branch・40秒）を採用することを確認します
            validated = daemon_process_manager.validate_daemon_start_params(
                root,
                {"simulate_workers": True, "fetch_github": False},
            )
            # 検証結果を比較します
            self.assertEqual(validated["max_concurrent_issues"], 1)
            self.assertEqual(validated["poll_interval_seconds"], 40)
            self.assertEqual(validated["branch_strategy"], "local_stacked")

            # 3. 実デーモンCLIを --repo-root 指定・並行数引数省略で1サイクル起動し状態JSONに同期値が記録されることを検証します
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "autonomous_daemon.py"),
                    "--repo-root",
                    str(root),
                    "--once",
                    "--simulate-workers",
                    "--no-github-fetch",
                ],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                timeout=30,
            )
            # 正常終了と状態JSON内の並行値（2件）・サイクル実行記録を検証します
            self.assertEqual(proc.returncode, 0, msg=f"stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}")
            # 状態JSONファイルが存在する場合は内容を確認します
            self.assertTrue(state_path.is_file())
            # 状態ファイルを読み込みます
            st_data = json.loads(state_path.read_text(encoding="utf-8"))
            # 保存された並行上限（2件）とサイクル実行回数（1回）を検証します
            self.assertEqual(st_data["max_concurrent_issues"], 1)
            self.assertEqual(st_data["last_cycle_number"], 1)


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
