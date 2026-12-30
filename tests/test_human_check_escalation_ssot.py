#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PBI-068 REQ-FNC-013-AC34 REQ-FNC-014-AC23 REQ-FNC-015-AC12
# HUMAN-CHECKとエスカレーション状態の徹底SSOT化（Issue #74 / PBI-068）を検証する単体・結合・総合テスト群です

# JSON入出力用の標準ライブラリをインポートします
import json
# サブプロセス実行（Node.jsによるgui/app.js検証）用ライブラリをインポートします
import subprocess
# 一時ディレクトリ作成用の標準ライブラリをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
from unittest import mock
# 基準JST日時生成用の標準ライブラリをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパス操作用の標準ライブラリをインポートします
from pathlib import Path
# 型ヒント用の標準ライブラリをインポートします
from typing import Any, Dict, List
# システムパス操作用の標準ライブラリをインポートします
import sys

# リポジトリルートと scripts ディレクトリを解決します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scripts ディレクトリパスを構築します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# scripts ディレクトリを検索パスへ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # 先頭へ追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象のSSOTヘルパー・ゲート審査・フィードバック反映関数をインポートします
from autonomous_dev_loop import (  # noqa: E402
    NON_RELEASABLE_ESCALATION_STATUSES,
    apply_maintainer_feedback,
    evaluate_stage_a_to_b_gate,
    get_live_pending_decisions,
    get_pending_human_checks,
    reconcile_escalated_issues,
    resolve_human_checks_in_state,
)
# テスト対象のデーモン正規化・スタック解消・サイクル実行関数をインポートします
from autonomous_daemon import (  # noqa: E402
    execute_master_daemon_cycle,
    normalize_daemon_state,
    resolve_stacked_branch_human_checks,
)
# テスト対象のGUIサーバー・HTTPハンドラ・日報解析関数をインポートします
from autonomous_gui_server import (  # noqa: E402
    _parse_report_file,
    append_report_reply_and_sync_state,
    build_dashboard_snapshot,
    execute_local_stack_gui_action,
    handle_gui_http_request,
)
# テスト対象の日報生成関数をインポートします
from generate_reports import generate_daily_and_weekly_reports  # noqa: E402

# 日本標準時タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))
# テスト用の固定基準日時（JST）を定義します
FIXED_NOW = datetime(2026, 12, 20, 10, 0, 0, tzinfo=JST)


# テスト用の一時リポジトリ構成（テンプレート・設定ファイル）を初期化する補助関数です
def _setup_temp_repo(root: Path) -> Path:
    # 必要なディレクトリを作成します
    (root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # 日報・週報ディレクトリを作成します
    (root / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
    # 週報ディレクトリを作成します
    (root / "docs" / "reports" / "weekly").mkdir(parents=True, exist_ok=True)
    # バックログディレクトリを作成します
    (root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
    # 進行中ディレクトリを作成します
    (root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
    # 完了ディレクトリを作成します
    (root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
    # スクリプトディレクトリを作成します
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    # 実テンプレートをコピーします
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md", "tpl_98_pbi_template.md"):
        # コピー元テンプレートを読み込んで配置します
        (root / "docs" / "templates" / tpl_name).write_text(
            (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    # 最小構成のSSOT設定JSONを配置します
    cfg = {
        "daemon": {
            "poll_interval_seconds": 30,
            "branch_strategy": "local_stacked",
        },
        "daily_report": {
            "output_dir": "docs/reports/daily",
            "schedule_times_jst": ["07:30", "11:50", "18:00"],
        },
        "weekly_report": {
            "output_dir": "docs/reports/weekly",
            "day_of_week": "Wednesday",
            "schedule_time_jst": "16:00",
            "also_emit_daily_report": True,
        },
        "repositories": [
            {
                "repo_id": "N-Y-Public/marp-slide-mcp",
                "enabled": True,
                "max_concurrent_issues": 1,
                "active_agent_provider": "antigravity",
                "state_file_path": "docs/reports/daemon_state.json",
            }
        ],
    }
    # 設定ファイルを書き出します
    (root / "scripts" / "autonomous_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # 状態ファイルパスを返却します
    return root / "docs" / "reports" / "daemon_state.json"


# @test TEST-UT-054
# autonomous_dev_loop.py SSOT共通ヘルパー群（FN-AUT-194〜198・FN-AUT-002/003）の単体テストクラスです
class TestHumanCheckAndEscalationSsotUnit(unittest.TestCase):
    # AC-1: 即時HC解消・resolved_at_jst決定論付与・conflict安全スキップ・直接呼出ValueError維持を検証します
    def test_apply_maintainer_feedback_immediate_hc_resolve_and_conflict_boundary(self) -> None:
        # テスト用状態辞書を組み立てます
        state: Dict[str, Any] = {
            "human_check_items": [
                {"id": "HC-74-01", "issue_number": 74, "pbi_id": "PBI-068", "topic": "確認1", "status": "pending"},
                {"id": "HC-74-09", "issue_number": 75, "pbi_id": "PBI-069", "topic": "競合確認", "status": "pending"},
            ],
            "local_stack": [
                {
                    "issue_number": 74,
                    "pbi_id": "PBI-068",
                    "head_branch": "fix/ai/issue-74/test",
                    "base_branch": "main",
                    "stack_index": 0,
                    "status": "needs_review",
                    "human_checks": [{"id": "HC-74-01", "topic": "確認1", "status": "pending"}],
                    "resolved_human_checks": [],
                },
                {
                    "issue_number": 75,
                    "pbi_id": "PBI-069",
                    "head_branch": "fix/ai/issue-75/conflict",
                    "base_branch": "fix/ai/issue-74/test",
                    "stack_index": 1,
                    "status": "conflict",
                    "human_checks": [{"id": "HC-74-09", "topic": "競合確認", "status": "pending"}],
                    "resolved_human_checks": [],
                },
            ],
            "escalated_issues": [74],
            "pending_escalations": {
                "74": {"reason_type": "human_check", "required_ids": ["HC-74-01"], "outcome_status": "GATE_ESCALATED"}
            },
        }
        # 即時解消（[RESOLVE: HC-74-01] と conflict 対象 HC-74-09 の混在）を時刻固定で実行します
        updated = apply_maintainer_feedback(
            "[RESOLVE: HC-74-01] [APPROVE: HC-74-09]",
            state,
            source_id="test_report.md",
            now_jst=FIXED_NOW,
        )
        # resolved_hc_ids へ追加されていることを確認します
        self.assertIn("HC-74-01", updated["resolved_hc_ids"])
        # トップレベル human_check_items が即座に resolved かつ時刻付きであることを確認します
        hc_74 = next(x for x in updated["human_check_items"] if x["id"] == "HC-74-01")
        # ステータス値を確認します
        self.assertEqual(hc_74["status"], "resolved")
        # 決定論的な resolved_at_jst を確認します
        self.assertEqual(hc_74["resolved_at_jst"], FIXED_NOW.isoformat(timespec="seconds"))
        # local_stack[0] が履歴分離遷移して ready_to_publish になっていることを確認します
        self.assertEqual(updated["local_stack"][0]["human_checks"], [])
        # 履歴件数が1件であることを確認します
        self.assertEqual(len(updated["local_stack"][0]["resolved_human_checks"]), 1)
        # ステータスが ready_to_publish であることを確認します
        self.assertEqual(updated["local_stack"][0]["status"], "ready_to_publish")
        # conflict エントリ（#75）は例外中断せず conflict を維持していることを確認します
        self.assertEqual(updated["local_stack"][1]["status"], "conflict")
        # escalated_issues から #74 が即時解除され pending_escalations も pop されていることを確認します
        self.assertNotIn(74, updated["escalated_issues"])
        # pending_escalations からも削除済みです
        self.assertNotIn("74", updated["pending_escalations"])
        # 直接 API / CLI 委譲（resolve_stacked_branch_human_checks）は conflict 時 ValueError 契約を維持します
        with self.assertRaises(ValueError):
            # conflict エントリの直接解消を試行します
            resolve_stacked_branch_human_checks(updated, issue_number=75, now_jst=FIXED_NOW)

    # AC-2 & AC-4: get_pending_human_checks と get_live_pending_decisions の統合・重複排除を検証します
    def test_get_pending_human_checks_and_live_pending_decisions_dedup(self) -> None:
        # 重複・補完・既承認が混在する状態辞書を構築します
        state: Dict[str, Any] = {
            "approved_ids": ["HC-APPROVED", "ASM-DONE", "PBI-DONE"],
            "resolved_hc_ids": ["HC-RESOLVED"],
            "human_check_items": [
                {"id": "HC-1", "issue_number": 10, "pbi_id": "PBI-010", "topic": "重複HC", "status": "pending"},
                {"id": "HC-APPROVED", "issue_number": 11, "pbi_id": "PBI-011", "topic": "承認済", "status": "pending"},
                {"id": "HC-RESOLVED", "issue_number": 12, "pbi_id": "PBI-012", "topic": "解消済", "status": "pending"},
            ],
            "local_stack": [
                {
                    "issue_number": 10,
                    "pbi_id": "PBI-010",
                    "human_checks": [
                        {"id": "HC-1", "topic": "重複HC", "status": "pending"},
                        {"id": "HC-2", "topic": "親補完HC", "status": "pending"},
                    ],
                }
            ],
            "pending_escalations": {
                "20": {"reason_type": "assumption", "required_ids": ["ASM-001", "ASM-DONE"], "pbi_id": "PBI-020"},
                "21": {"reason_type": "mixed", "required_ids": ["ASM-001", "ASM-002"], "pbi_id": "PBI-021"},
                "22": {"reason_type": "non_releasable", "required_ids": ["ASM-BLOCKED"], "pbi_id": "PBI-022"},
            },
            "pending_pbi_approvals": {
                "30": {"pbi_id": "PBI-030", "approved": False},
                "31": {"pbi_id": "PBI-DONE", "approved": False},
                "22": {"pbi_id": "PBI-022", "approved": False},
            },
        }
        # 未解消 HC を取得します
        pending_hcs = get_pending_human_checks(state)
        # 重複排除と親スタック補完の結果（HC-1, HC-2 の2件）を確認します
        self.assertEqual([x["id"] for x in pending_hcs], ["HC-1", "HC-2"])
        # HC-2 へ親スタックの issue_number / pbi_id が補完されていることを確認します
        self.assertEqual(pending_hcs[1]["issue_number"], 10)
        # PBI ID 補完を確認します
        self.assertEqual(pending_hcs[1]["pbi_id"], "PBI-010")
        # ライブ未決ユニーク集合を取得します
        live = get_live_pending_decisions(state)
        # HC-1, HC-2, ASM-001, ASM-002, PBI-030 のちょうど5件（重複・既承認・non_releasable除外）を確認します
        self.assertEqual([x["id"] for x in live], ["HC-1", "HC-2", "ASM-001", "ASM-002", "PBI-030"])

    # AC-5 & AC-6: reconcile_escalated_issues の優先評価・PBI承認後残留・全10種非対象隔離を検証します
    def test_reconcile_escalated_issues_priority_and_fail_closed(self) -> None:
        # 多様な保留パターンを含む状態辞書を作成します
        state: Dict[str, Any] = {
            "approved_ids": ["ASM-001", "PBI-040", "HC-42-01", "HC-99-01"],
            "resolved_hc_ids": ["HC-41-01"],
            "escalated_issues": [40, 41, 42, 43, 44, 45],
            "human_check_items": [
                {"id": "HC-41-01", "issue_number": 41, "status": "resolved"},
                {"id": "HC-42-01", "issue_number": 42, "status": "resolved"},
                {"id": "HC-40-01", "issue_number": 40, "status": "pending"},
                {"id": "HC-43-01", "issue_number": 43, "status": "resolved"},
            ],
            "pending_pbi_approvals": {
                # #40: PBI承認済み残留だが後続で STAGE_B_REVIEW_ESCALATED(HC-40-01未解消) が入ったケース
                "40": {"pbi_id": "PBI-040", "approved": True},
            },
            "pending_escalations": {
                # #40: pending_escalations 最優先評価により HC-40-01 未解消のため残留必須
                "40": {"reason_type": "human_check", "required_ids": ["HC-40-01"], "outcome_status": "STAGE_B_REVIEW_ESCALATED"},
                # #41: mixed で ASM-001 と HC-41-01 の双方が解消済みのため解除可
                "41": {"reason_type": "mixed", "required_ids": ["ASM-001", "HC-41-01"], "outcome_status": "GATE_ESCALATED"},
                # #44: ASM-001 と ASM-002 のうち ASM-002 未承認のため残留必須
                "44": {"reason_type": "assumption", "required_ids": ["ASM-001", "ASM-002"], "outcome_status": "GATE_ESCALATED"},
                # #45: non_releasable 隔離のため残留必須
                "45": {"reason_type": "non_releasable", "required_ids": [], "outcome_status": "STAGE_B_REVIEW_REJECTED_SKIPPED"},
            },
            # #43: 後方互換条件3で escalated_stack_branches に STACK_BRANCH_FAILED_SKIPPED を持つため残留必須
            "escalated_stack_branches": [
                {"issue_number": 43, "reason": "STACK_BRANCH_FAILED_SKIPPED: rebase fail"}
            ],
        }
        # 保留解除一元判定を実行します
        released = reconcile_escalated_issues(state)
        # #41（mixed全解消）と #42（後方互換HC全解消）のみ解除されることを確認します
        self.assertEqual(released, [41, 42])
        # #40（PBI承認残留+HC未解消）・#43（スタック隔離）・#44（ASM未解消）・#45（non_releasable）は残留します
        self.assertEqual(state["escalated_issues"], [40, 43, 44, 45])
        # 解除された #41 は pending_escalations から pop されています
        self.assertNotIn("41", state["pending_escalations"])
        # 全10種非対象隔離コードが定数に定義されていることも確認します
        self.assertEqual(len(NON_RELEASABLE_ESCALATION_STATUSES), 10)

    # AC-10 & evaluate_stage_a_to_b_gate unapproved_assumptions 返却を検証します
    def test_malformed_state_resilience_and_gate_unapproved_assumptions(self) -> None:
        # 壊れた要素や旧形式データを含む状態辞書を準備します
        bad_state: Dict[str, Any] = {
            "escalated_issues": ["not_int", True, 50],
            "human_check_items": ["bad", None, {"id": "", "issue_number": "x", "topic": "t"}],
            "local_stack": ["bad", {"issue_number": "y", "human_checks": ["bad"]}],
            "pending_escalations": {"50": "bad"},
        }
        # いずれのSSOT関数も例外を送出しないことを確認します
        _ = get_pending_human_checks(bad_state)
        _ = get_live_pending_decisions(bad_state)
        _ = resolve_human_checks_in_state(bad_state, target_ids={"HC-X"})
        _ = reconcile_escalated_issues(bad_state)
        # normalize_daemon_state で pending_escalations が {} へ正規化されることを確認します
        norm = normalize_daemon_state({})
        # 空辞書が既定値であることを確認します
        self.assertEqual(norm["pending_escalations"], {})
        # evaluate_stage_a_to_b_gate が unapproved_assumptions キーを返却することを確認します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 仮定マーカーを含むPBIファイルを作成します
            pbi_path = Path(tmp_dir) / "PBI-099_test.md"
            # 必須章構成と仮定マーカーを書き込みます
            pbi_path.write_text(
                "---\n"
                'pbi_id: "PBI-099"\n'
                'title: "仮定テスト"\n'
                'type: "bugfix"\n'
                'status: "todo"\n'
                'priority: "high"\n'
                "related_issue_numbers: [99]\n"
                "related_req_ids: []\n"
                "related_mod_ids: []\n"
                "related_test_ids: []\n"
                "---\n"
                "# [PBI-099] 仮定テスト\n\n"
                "> 関連 GitHub Issue: [#99 - 仮定テスト](https://github.com/N-Y-Public/marp-slide-mcp/issues/99)\n\n"
                "## 0. 解説\n"
                "### 背景\n- 確認待ち項目と保留状態が分かれて管理されており、画面表示と実態が食い違う問題が発生していました。\n"
                "### 作業内容\n- 状態管理と画面表示の基準を1つに統一し、承認や解消の結果が即座に反映されるよう修正します。\n"
                "### 未対応時の影響・実害\n- 承認後も警告や古い件数が残り続け、保留中の課題が再開されず運用が停滞します。\n"
                "### 実施による効果\n- 返答直後に管理画面の表示と保留状態が矛盾なく更新され、誤認や停滞を防止できます。\n"
                "## 1. ユーザーストーリー / 背景 (Why & Who)\n- メンテナーとして、保留解除の挙動を確認したい。\n"
                "## 2. スコープと仕様概要 (What)\n"
                "### 2.1 やること (In Scope)\n- 【仮定: ASM-777】を検証します。\n"
                "### 2.2 やらないこと (Out of Scope)\n- なし。\n"
                "## 3. 受け入れ基準 (Acceptance Criteria)\n- [ ] **AC-1:** Given 仮定が未承認の状態, When ゲート審査を実行する, Then 保留として扱われること\n"
                "## 4. 影響範囲・技術的メモ (Impact & Notes)\n- なし\n"
                "## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)\n- なし\n",
                encoding="utf-8",
            )
            # 未承認時のゲート結果を取得します
            res_esc = evaluate_stage_a_to_b_gate(pbi_path, "ROLE-PM", "ROLE-ARCH", approved_assumptions=set())
            # ESCALATE と unapproved_assumptions=["ASM-777"] を確認します
            self.assertEqual(res_esc["decision"], "ESCALATE")
            self.assertEqual(res_esc["unapproved_assumptions"], ["ASM-777"])
            # 承認後は PASS かつ unapproved_assumptions=[] となり再保留ループしないことを確認します
            res_pass = evaluate_stage_a_to_b_gate(pbi_path, "ROLE-PM", "ROLE-ARCH", approved_assumptions={"ASM-777"})
            self.assertEqual(res_pass["decision"], "PASS")
            self.assertEqual(res_pass["unapproved_assumptions"], [])


# @test TEST-UT-055
# GUI徹底SSOT導出・6キー契約・Node.jsプレビュー状態維持＆6タグ解析の単体テストクラスです
class TestGuiReportSsotAndPreviewUnit(unittest.TestCase):
    # AC-3 & AC-4 & AC-8: 3通再掲=1・未登録テキスト=0/ALL_CLEAR・別経路解消後acknowledged/resolved_elsewhere・6キー契約を検証します
    def test_pure_derivation_dedup_and_six_key_api_contract(self) -> None:
        # 一時リポジトリを構築します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを作成します
            root = Path(tmp_dir)
            # テンプレートと設定を準備します
            state_path = _setup_temp_repo(root)
            # 同一 ASM-001 を朝・昼・夕の3通の日報へ再掲します
            for t_jst in ("07:30", "11:50", "18:00"):
                # 日報を生成します
                generate_daily_and_weekly_reports(
                    repo_root=root,
                    target_date="2026-12-20",
                    time_jst=t_jst,
                    report_mode="daily",
                    custom_context={"escalation_rows": "| `ASM-001` | Issue #74 | 仮定 | 確認待ち | 案A | 要判断 |"},
                )
            # 1. daemon_state.json が空（未登録テキストのみ）の場合: 0件 & ALL_CLEAR & resolved_elsewhere=True
            state_path.write_text(json.dumps(normalize_daemon_state({}), ensure_ascii=False), encoding="utf-8")
            snap_empty = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                now_jst=FIXED_NOW,
            )
            # 未登録テキストのみは KPI 0件・ALL_CLEAR となります
            self.assertEqual(snap_empty["kpi_summary"]["pending_decisions_count"], 0)
            self.assertEqual(snap_empty["global_signal_level"], "ALL_CLEAR")

            # 2. ASM-001 が pending_escalations に登録されている場合: 3通再掲でも KPI は 1件
            ssot_state = normalize_daemon_state(
                {
                    "escalated_issues": [74],
                    "pending_escalations": {
                        "74": {"reason_type": "assumption", "required_ids": ["ASM-001"], "outcome_status": "GATE_ESCALATED", "pbi_id": "PBI-068"}
                    },
                    "restack_requests": ["#11"],
                    "drop_stack_targets": ["#12"],
                    "resolved_hc_ids": ["HC-10-01"],
                }
            )
            # 状態ファイルを書き込みます
            state_path.write_text(json.dumps(ssot_state, ensure_ascii=False, indent=2), encoding="utf-8")
            snap_active = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                now_jst=FIXED_NOW,
            )
            # 3通再掲でもユニーク1件です
            self.assertEqual(snap_active["kpi_summary"]["pending_decisions_count"], 1)
            self.assertEqual(snap_active["global_signal_level"], "ACTION_REQUIRED")

            # 3. GET /api/v1/reports が POST /reply と同一の6キー契約を返すことを確認します（fail-closed認証付き）
            with mock.patch.dict("os.environ", {"AUTONOMOUS_GUI_TOKEN": "test-gui-token-rep"}, clear=False):
                # Bearer認証ヘッダ付きでリクエストを実行します
                status_code, _ctype, body_bytes, _hdrs = handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/reports?type=all",
                    headers={"Authorization": "Bearer test-gui-token-rep"},
                    body_bytes=b"",
                    repo_root=root,
                    state_json_path=state_path,
                )
            # 200 OK を確認します
            self.assertEqual(status_code, 200)
            # 応答JSONを解析します
            rep_resp = json.loads(body_bytes.decode("utf-8"))
            # synced_state が全6キーを持つことを確認します
            expected_keys = {
                "approved_ids",
                "rejected_ids",
                "priority_order",
                "restack_requests",
                "drop_stack_targets",
                "resolved_hc_ids",
            }
            self.assertEqual(set(rep_resp["synced_state"].keys()), expected_keys)
            self.assertEqual(rep_resp["synced_state"]["resolved_hc_ids"], ["HC-10-01"])

            # 4. 1通目（夕刊）で [APPROVE: ASM-001] を返答すると、未返答の朝刊・昼刊が acknowledged & resolved_elsewhere=True になります
            append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261220-PM",
                comment_text="[APPROVE: ASM-001] 承認済み",
                state_json_path=state_path,
                now_jst=FIXED_NOW,
            )
            # 最新状態を読み直します
            after_state = json.loads(state_path.read_text(encoding="utf-8"))
            # 朝刊を解析します
            morning_parsed = _parse_report_file(root / "docs" / "reports" / "daily" / "2026-12-20_morning.md", root, "daily", after_state)
            # 別経路解消済みとして acknowledged かつ resolved_elsewhere=True になります
            self.assertEqual(morning_parsed["reply_status"], "acknowledged")
            self.assertTrue(morning_parsed["resolved_elsewhere"])
            # 全体スナップショットも 0件 / ALL_CLEAR へ収束します
            snap_after = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                now_jst=FIXED_NOW,
            )
            self.assertEqual(snap_after["kpi_summary"]["pending_decisions_count"], 0)
            self.assertEqual(snap_after["global_signal_level"], "ALL_CLEAR")

    # AC-9 & AC-3(GUI): Node.js 上で updateReplySyncPreview の状態維持・6タグ解析・0件表示を検証します
    def test_gui_app_js_preview_state_preservation_and_zero_kpi(self) -> None:
        # gui/app.js のパスを取得します
        app_js_path = REPO_ROOT / "gui" / "app.js"
        # Node.js VM検証スクリプトを組み立てます
        node_script = (
            "const fs = require('fs'); const vm = require('vm');\n"
            "const src = fs.readFileSync(process.argv[1], 'utf8');\n"
            "const els = { 'scr-009-c05': { textContent: '' }, 'reply-comment-input': { value: '' } };\n"
            "const ctx = { console, document: { getElementById: (id) => els[id] || null }, appState: { lastSyncedState: {"
            " approved_ids: ['PBI-020'], rejected_ids: [], priority_order: [5], restack_requests: ['#11'], drop_stack_targets: ['#12'], resolved_hc_ids: ['HC-10-01'] } } };\n"
            "vm.createContext(ctx);\n"
            "const fnMatch = src.match(/function updateReplySyncPreview\\([\\s\\S]*?\\n\\}/);\n"
            "vm.runInContext(fnMatch[0], ctx);\n"
            "els['reply-comment-input'].value = "
            "'[APPROVE: HC-74-05] [RESOLVE: HC-74-06] [DROP: #74] [RESTACK: #75] [RESTACK] [RESOLVE: HC-xx-01]\\n"
            "> [DROP: #99] [APPROVE: HC-99-01]';\n"
            "ctx.updateReplySyncPreview(ctx.appState.lastSyncedState);\n"
            "console.log(els['scr-009-c05'].textContent);\n"
        )
        # Docker内Node.jsで実行します
        proc = subprocess.run(
            ["node", "-e", node_script, str(app_js_path)],
            capture_output=True,
            text=True,
            check=True,
        )
        # 出力JSONを解析します
        preview = json.loads(proc.stdout)
        # 既存状態が保持され、実指示のみが6キー＋comment_persists_to_markdownへ反映されていることを確認します
        self.assertEqual(preview["approved_ids"], ["HC-74-05", "PBI-020"])
        self.assertEqual(preview["priority_order"], [5])
        self.assertEqual(preview["resolved_hc_ids"], ["HC-10-01", "HC-74-05", "HC-74-06"])
        self.assertEqual(preview["drop_stack_targets"], ["#12", "#74"])
        self.assertEqual(preview["restack_requests"], ["#11", "#75", "ALL"])
        self.assertTrue(preview["comment_persists_to_markdown"])
        # 引用行例示やプレースホルダが混入していないことを確認します
        self.assertNotIn("#99", preview["drop_stack_targets"])
        self.assertNotIn("HC-99-01", preview["approved_ids"])
        self.assertNotIn("HC-xx-01", preview["resolved_hc_ids"])
        # gui/app.js ソース上に空オブジェクトリセット updateReplySyncPreview({}) が0件であることを確認します
        app_js_text = app_js_path.read_text(encoding="utf-8")
        # 0件を確認します
        self.assertNotIn("updateReplySyncPreview({})", app_js_text)
        # L215 相当の falsy バグが修正されていることを確認します
        self.assertIn('typeof kpi.pending_decisions_count === "number"', app_js_text)


# @test TEST-IT-043
# @test TEST-ST-056
# GUI操作・日報生成・デーモンサイクル貫通の結合・総合テストクラスです
class TestHumanCheckAndEscalationSsotIntegration(unittest.TestCase):
    # AC-7 & AC-2 & AC-3: resolve-review -> dashboard -> 日報の貫通整合を検証します
    def test_resolve_review_gui_action_syncs_dashboard_and_daily_report(self) -> None:
        # 一時リポジトリを構築します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを作成します
            root = Path(tmp_dir)
            # テンプレートと設定を準備します
            state_path = _setup_temp_repo(root)
            # 保留HCを持つ状態ファイルを作成します
            init_state = normalize_daemon_state(
                {
                    "approved_ids": ["PBI-001", "PBI-001"],
                    "human_check_items": [
                        {"id": "HC-74-04", "issue_number": 74, "pbi_id": "PBI-068", "topic": "最終確認", "status": "pending"}
                    ],
                    "local_stack": [
                        {
                            "issue_number": 74,
                            "pbi_id": "PBI-068",
                            "head_branch": "fix/ai/issue-74/ssot",
                            "base_branch": "main",
                            "stack_index": 0,
                            "status": "needs_review",
                            "human_checks": [{"id": "HC-74-04", "topic": "最終確認", "status": "pending"}],
                            "resolved_human_checks": [],
                        }
                    ],
                }
            )
            # 状態ファイルを保存します
            state_path.write_text(json.dumps(init_state, ensure_ascii=False, indent=2), encoding="utf-8")
            # resolve-review GUI アクションを実行します
            res = execute_local_stack_gui_action(
                repo_root=root,
                action="resolve-review",
                body_obj={"hc_ids": ["HC-74-04"], "resolution_note": "GUI承認"},
                issue_number=74,
                state_json_path=state_path,
                now_jst=FIXED_NOW,
            )
            # 解消ステータスを確認します
            self.assertEqual(res["status"], "RESOLVED")
            # 永続化された最新状態を読み込みます
            persisted = json.loads(state_path.read_text(encoding="utf-8"))
            # approved_ids（重複排除ソート済み）と resolved_hc_ids に反映済みであることを確認します
            self.assertEqual(persisted["approved_ids"], ["HC-74-04", "PBI-001"])
            self.assertIn("HC-74-04", persisted["resolved_hc_ids"])
            self.assertEqual(persisted["human_check_items"][0]["status"], "resolved")
            self.assertEqual(persisted["human_check_items"][0]["resolved_at_jst"], FIXED_NOW.isoformat(timespec="seconds"))
            # 直後のスナップショットと日報生成で保留中 HC が 0 件であることを確認します
            snap = build_dashboard_snapshot(
                repo_root=root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [],
                github_prs_fetcher=lambda _rid: [],
                now_jst=FIXED_NOW,
            )
            self.assertEqual(snap["pending_human_checks"], [])
            self.assertEqual(snap["kpi_summary"]["pending_decisions_count"], 0)
            self.assertEqual(snap["global_signal_level"], "ALL_CLEAR")
            # 日報生成でも HC-74-04 が保留行に出ないことを確認します
            rep = generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-20",
                time_jst="18:00",
                report_mode="daily",
                state_dict=persisted,
            )
            daily_md = (root / rep["generated_files"][0]).read_text(encoding="utf-8")
            self.assertNotIn("HC-74-04", daily_md)

    # AC-5: 日報フィードバック反映後の execute_master_daemon_cycle による保留解除とASM承認後再着手検証です
    def test_daemon_cycle_reconciles_asm_and_hc_escalations(self) -> None:
        # 一時リポジトリを構築します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを作成します
            root = Path(tmp_dir)
            # テンプレートと設定を準備します
            state_path = _setup_temp_repo(root)
            # ASM-001 保留中の日報を作成し返答欄へ承認指示を書きます
            gen = generate_daily_and_weekly_reports(
                repo_root=root,
                target_date="2026-12-20",
                time_jst="07:30",
                report_mode="daily",
                state_dict={
                    "escalated_issues": [74],
                    "pending_escalations": {
                        "74": {"reason_type": "assumption", "required_ids": ["ASM-001"], "outcome_status": "GATE_ESCALATED", "pbi_id": "PBI-068"}
                    },
                },
            )
            # 日報に ASM-001 が自動出力されていることを確認します
            daily_path = root / gen["generated_files"][0]
            self.assertIn("ASM-001", daily_path.read_text(encoding="utf-8"))
            # 状態ファイルを準備します（#74 は ASM-001 保留、#99 は non_releasable 隔離）
            state = normalize_daemon_state(
                {
                    "escalated_issues": [74, 99],
                    "pending_escalations": {
                        "74": {"reason_type": "assumption", "required_ids": ["ASM-001"], "outcome_status": "GATE_ESCALATED", "pbi_id": "PBI-068"},
                        "99": {"reason_type": "non_releasable", "required_ids": [], "outcome_status": "CLI_AGENT_MISSING_SKIPPED", "pbi_id": "PBI-099"},
                    },
                    "approved_ids": ["ASM-001"],
                }
            )
            # 1サイクル実行します（Issueは空のためIDLE終了しますが、冒頭でreconcileが走ります）
            cycle_res = execute_master_daemon_cycle(
                repo_root=root,
                state=state,
                issues=[],
                now_jst=FIXED_NOW,
                state_json_path=state_path,
                verbose=False,
            )
            # #74 は解除され、#99（non_releasable）は維持されることを確認します
            self.assertEqual(cycle_res["state"]["escalated_issues"], [99])
            self.assertNotIn("74", cycle_res["state"]["pending_escalations"])
            self.assertIn("99", cycle_res["state"]["pending_escalations"])


if __name__ == "__main__":
    unittest.main()
