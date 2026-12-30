"""
PBI-051（Issue #56）独立レビュー4区分基準・tpl_94多観点チェックリスト・24H365D独立AIレビュー併用テスト群。
"""

from datetime import datetime
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import unittest.mock
from typing import Any, Dict, List

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scripts ディレクトリをインポートパス先頭に追加します
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象モジュールをインポートします
import autonomous_daemon
import autonomous_dev_loop
import generate_reports

# 定型の一言通過テスト用定数リストを定義します
SAMPLE_STAGE_A_PASS_CHECKLIST: List[Dict[str, Any]] = [
    {"perspective_id": 1, "perspective_name": "元Issue網羅性", "evidence": "PBI-051.md L30-L80 と Issue #56 要件を突合済み", "judgment": "PASS"},
    {"perspective_id": 2, "perspective_name": "既存コードベース実態整合性", "evidence": "scripts/autonomous_daemon.py L2400 と矛盾なし", "judgment": "PASS"},
    {"perspective_id": 3, "perspective_name": "境界値・異常系定義", "evidence": "ERR-VAL-008 とリトライ上限時の挙動を確認", "judgment": "PASS"},
    {"perspective_id": 4, "perspective_name": "セキュリティ・規約適合", "evidence": "Q-09 パストラバーサル・PII混入0件を確認", "judgment": "PASS"},
    {"perspective_id": 5, "perspective_name": "曖昧さ4分類排除とHUMAN-CHECK妥当性", "evidence": "禁止曖昧語0件・未承認仮定なしを確認", "judgment": "PASS"},
    {"perspective_id": 6, "perspective_name": "ACの機械的テスト可能性", "evidence": "AC-1〜AC-7 全件に検証コマンドあり", "judgment": "PASS"},
]


# @test TEST-UT-028
# 独立レビュー4区分定義・tpl_94チェックリスト構造・プロバイダ同期・パーサー検証単体テストクラスです
class TestIndependentReviewCriteriaUnit(unittest.TestCase):
    # AC-1, AC-3: 4区分（MUST/HUMAN-CHECK/SHOULD/NITS）の統一・24KB上限制約・AGENTS/GEMINI完全一致を検証します
    def test_four_category_rules_and_governance_sync(self) -> None:
        # 検査対象の各ガバナンス文書パスを定義します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        orchestrator_path = REPO_ROOT / ".agents" / "skills" / "ipa-pbi-orchestrator" / "SKILL.md"
        qa_path = REPO_ROOT / ".agents" / "skills" / "ipa-qa-engineer" / "SKILL.md"
        agents_path = REPO_ROOT / "AGENTS.md"
        gemini_path = REPO_ROOT / "GEMINI.md"
        setup_path = REPO_ROOT / "IPA_FRAMEWORK_SETUP.md"

        # ipa-process-gate.md のバイト長が 24,000 バイト以下であることを検証します
        self.assertLessEqual(len(gate_path.read_bytes()), 24000)
        # AGENTS.md と GEMINI.md が完全一致していることを検証します
        self.assertEqual(agents_path.read_text(encoding="utf-8"), gemini_path.read_text(encoding="utf-8"))

        # ipa-process-gate.md に旧表記 Must / Should / Nits の太字見出しが残っていないことを検証します
        gate_text = gate_path.read_text(encoding="utf-8")
        self.assertNotIn("**`Must", gate_text)
        self.assertNotIn("**`Should", gate_text)
        self.assertNotIn("**`Nits", gate_text)

        # 全ガバナンス・スキル・セットアップ文書に4区分および4点セット・tpl_94が明記されていることを検証します
        for doc_path in (gate_path, orchestrator_path, qa_path, agents_path, gemini_path, setup_path):
            content = doc_path.read_text(encoding="utf-8")
            self.assertIn("MUST", content, f"{doc_path.name} に MUST が不足")
            self.assertIn("HUMAN-CHECK", content, f"{doc_path.name} に HUMAN-CHECK が不足")
            self.assertIn("SHOULD", content, f"{doc_path.name} に SHOULD が不足")
            self.assertIn("NITS", content, f"{doc_path.name} に NITS が不足")
            self.assertIn("tpl_94_independent_review.md", content, f"{doc_path.name} に tpl_94 参照が不足")
        # 4点セット定義文言がルールとスキルに含まれることを検証します
        self.assertIn("論点", gate_text)
        self.assertIn("未決定時の影響", gate_text)

    # AC-2: tpl_94_independent_review.md の6観点・7観点・一言通過禁止・JSONスキーマ契約を検証します
    def test_tpl94_independent_review_structure(self) -> None:
        # テンプレートファイルを読み込みます
        tpl_path = REPO_ROOT / "docs" / "templates" / "tpl_94_independent_review.md"
        self.assertTrue(tpl_path.is_file())
        tpl_text = tpl_path.read_text(encoding="utf-8")

        # 設計図書構文検査の対象外（doc_standard キー非付与）であることを検証します
        self.assertNotIn("doc_standard:", tpl_text)
        # Stage A→B 6観点および Stage B 7観点見出しが含まれることを検証します
        self.assertIn("Stage A→B 移行レビュー（6観点）", tpl_text)
        self.assertIn("Stage B 最終レビュー（7観点）", tpl_text)
        # 確認根拠＋判定の表形式と一言通過禁止ルールが含まれることを検証します
        self.assertIn("確認根拠", tpl_text)
        self.assertIn("問題なし", tpl_text)
        # 4区分サマリーおよび構造化JSON契約セクションが含まれることを検証します
        self.assertIn("HUMAN-CHECK", tpl_text)
        self.assertIn("impact_if_undecided", tpl_text)
        self.assertIn("```json", tpl_text)

    # AC-4: autonomous_config.json / get_default_agent_providers / load_autonomous_config の完全同期とQ-09安全性を検証します
    def test_autonomous_config_and_provider_ssot_sync(self) -> None:
        # 正本JSONファイルを読み込みます
        config_json = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # Python側デフォルトプロバイダ辞書を取得します
        py_providers = autonomous_daemon.get_default_agent_providers()
        # 一時空ディレクトリに対してフォールバック設定読み込みを実行します
        with tempfile.TemporaryDirectory() as tmp_dir:
            fallback_cfg = autonomous_daemon.load_autonomous_config(Path(tmp_dir))

        # multi_agent_gate.enable_ai_stage_a_review が双方で True であることを検証します
        self.assertTrue(config_json["multi_agent_gate"]["enable_ai_stage_a_review"])
        self.assertTrue(fallback_cfg["multi_agent_gate"]["enable_ai_stage_a_review"])

        # 組み込み4プロバイダの review_ai / review_gate が完全一致し、{issue_title} を含まないことを検証します
        json_providers = config_json["daemon"]["agent_providers"]
        self.assertEqual(set(json_providers.keys()), set(py_providers.keys()))
        for provider_name in ("antigravity", "claude-code", "github-copilot", "local-llm"):
            json_cmds = json_providers[provider_name]["worker_commands"]
            py_cmds = py_providers[provider_name]["worker_commands"]
            self.assertEqual(json_cmds, py_cmds, f"{provider_name} の worker_commands がJSONとPythonで不一致")
            self.assertIn("review_gate", json_cmds)
            self.assertIn("review_ai", json_cmds)
            # Q-09: 未信頼文字列 {issue_title} をコマンドテンプレートに含まないことを検証します
            self.assertNotIn("{issue_title}", json_cmds["review_ai"])
            self.assertIn("{pbi_path}", json_cmds["review_ai"])
            self.assertIn("{issue_number}", json_cmds["review_ai"])
            self.assertIn("{pbi_id}", json_cmds["review_ai"])
            self.assertIn("{reviewer_role}", json_cmds["review_ai"])

    # AC-5, AC-7: parse_independent_review_output の正常・異常・一言通過拒否・4点セット検証を網羅します
    def test_parse_independent_review_output_cases(self) -> None:
        # 1. 正常なフェンスドJSON PASS出力が受理されることを検証します
        valid_payload = {
            "decision": "PASS",
            "checklist": SAMPLE_STAGE_A_PASS_CHECKLIST,
            "must_items": [],
            "human_check_items": [],
            "should_items": [{"id": "SHOULD-1", "title": "将来ログ分割を検討", "action": "バックログ切り出し"}],
            "nits_items": ["誤字微修正"],
        }
        res_pass = autonomous_dev_loop.parse_independent_review_output(
            "前置きログ\n```json\n" + json.dumps(valid_payload, ensure_ascii=False) + "\n```\n後続ログ"
        )
        self.assertEqual(res_pass["decision"], "PASS")
        self.assertEqual(res_pass["violations"], [])

        # 2. 生JSON形式かつ MUST 指摘が存在する場合は生 decision=PASS でも REJECT へ強制されることを検証します
        must_payload = dict(valid_payload)
        must_payload["must_items"] = ["AC-3の異常系仕様が未定義"]
        res_must = autonomous_dev_loop.parse_independent_review_output(json.dumps(must_payload, ensure_ascii=False))
        self.assertEqual(res_must["decision"], "REJECT")
        self.assertTrue(any(item.get("title") == "AC-3の異常系仕様が未定義" for item in res_must["must_items"]))

        # 3. MUST 0件かつ HUMAN-CHECK 4点セット揃いなら ESCALATE へ正規化されることを検証します
        hc_payload = dict(valid_payload)
        hc_payload["human_check_items"] = [
            {
                "topic": "リトライ上限回数の既定値",
                "options": ["1回", "2回"],
                "recommendation": "2回を推奨",
                "impact_if_undecided": "運用停止基準が定まらない",
            }
        ]
        res_hc = autonomous_dev_loop.parse_independent_review_output(json.dumps(hc_payload, ensure_ascii=False))
        self.assertEqual(res_hc["decision"], "ESCALATE")
        self.assertEqual(len(res_hc["human_check_items"]), 1)

        # 4. 観点が6件未満のチェックリストは ERR-VAL-008 で REJECT になることを検証します
        short_payload = dict(valid_payload)
        short_payload["checklist"] = SAMPLE_STAGE_A_PASS_CHECKLIST[:5]
        res_short = autonomous_dev_loop.parse_independent_review_output(json.dumps(short_payload, ensure_ascii=False))
        self.assertEqual(res_short["decision"], "REJECT")
        self.assertTrue(any("ERR-VAL-008" in v for v in res_short["violations"]))

        # 5. 一言通過の定型句はすべて ERR-VAL-008 で機械的 REJECT になることを検証します
        for trivial_phrase in ("問題なし", "異常なし", "OK", "LGTM", "確認済み", "-", "N/A", ""):
            trivial_checklist = [dict(row) for row in SAMPLE_STAGE_A_PASS_CHECKLIST]
            trivial_checklist[2]["evidence"] = trivial_phrase
            bad_payload = dict(valid_payload)
            bad_payload["checklist"] = trivial_checklist
            res_trivial = autonomous_dev_loop.parse_independent_review_output(json.dumps(bad_payload, ensure_ascii=False))
            self.assertEqual(res_trivial["decision"], "REJECT", f"定型句 '{trivial_phrase}' が通過しました")
            self.assertTrue(any("ERR-VAL-008" in v for v in res_trivial["violations"]))

        # 6. HUMAN-CHECK 4点セットの一部欠落時は ERR-VAL-008 で REJECT になることを検証します
        incomplete_hc_payload = dict(valid_payload)
        incomplete_hc_payload["decision"] = "ESCALATE"
        incomplete_hc_payload["human_check_items"] = [
            {"topic": "論点のみ", "options": ["A", "B"], "recommendation": "A"}
        ]
        res_bad_hc = autonomous_dev_loop.parse_independent_review_output(json.dumps(incomplete_hc_payload, ensure_ascii=False))
        self.assertEqual(res_bad_hc["decision"], "REJECT")
        self.assertTrue(any("ERR-VAL-008" in v for v in res_bad_hc["violations"]))

        # 7. SHOULD項目で後続アクション（action）が欠落している場合は ERR-VAL-008 で REJECT になることを検証します
        bad_should_payload = dict(valid_payload)
        bad_should_payload["should_items"] = [{"id": "SHOULD-2", "title": "後続アクションなし項目"}]
        res_bad_should = autonomous_dev_loop.parse_independent_review_output(json.dumps(bad_should_payload, ensure_ascii=False))
        self.assertEqual(res_bad_should["decision"], "REJECT")
        self.assertTrue(any("ERR-VAL-008" in v for v in res_bad_should["violations"]))

        # 8. 壊れたJSON出力や空出力はフェイルクローズで ERR-VAL-008 REJECT になることを検証します
        for broken in ("", "{invalid json", "レビュー完了しましたがJSONなし"):
            res_broken = autonomous_dev_loop.parse_independent_review_output(broken)
            self.assertEqual(res_broken["decision"], "REJECT")
            self.assertTrue(any("ERR-VAL-008" in v for v in res_broken["violations"]))


# 一時テストリポジトリに最小限のPBI雛形・設定・テンプレートを作成する補助関数です
def _prepare_minimal_review_repo(
    tmp_root: Path,
    enable_ai_review: bool = True,
    enable_stage_b_review: bool = False,
) -> None:
    # 必要なディレクトリ群を作成します
    (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "reports" / "weekly").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "reports" / "pr_drafts").mkdir(parents=True, exist_ok=True)
    # 正本設定を複製し review_ai テスト用に調整します
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    cfg["multi_agent_gate"]["enable_ai_stage_a_review"] = enable_ai_review
    cfg["multi_agent_gate"]["enable_ai_stage_b_review"] = enable_stage_b_review
    cfg["multi_agent_gate"]["max_stage_a_retry"] = 2
    cfg["daemon"]["dod_commands"] = []
    cfg["daemon"]["branch_strategy"] = "local_stacked"
    (tmp_root / "scripts" / "autonomous_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import ensure_test_git_repo
    ensure_test_git_repo(tmp_root)
    # 日報・週報テンプレートを実リポジトリから複製します
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        if src_tpl.is_file():
            (tmp_root / "docs" / "templates" / tpl_name).write_text(
                src_tpl.read_text(encoding="utf-8"),
                encoding="utf-8",
            )


# テスト用DoD実測結果配列を返す補助関数です
def _sample_dod() -> list[dict]:
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import sample_dod_command_results
    return sample_dod_command_results(total_tests=5, passed=True)


# 静的レビュー（review-gate）を確実に通過するPBI Markdownを生成する補助関数です
def _write_valid_stage_a_pbi(pbi_path: Path, pbi_id: str, issue_num: int) -> None:
    # PBI本文を構築します
    body = f"""---
pbi_id: "{pbi_id}"
title: "Issue {issue_num} independent review test"
type: "feature"
status: "todo"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: []
---

# [{pbi_id}] Issue {issue_num} independent review test

> 関連 GitHub Issue: [#{issue_num}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
Issue #{issue_num} の品質審査検証を行う必要がある。

### 作業内容
PBI計画を作成し独立審査を経て実装まで完了する。

### 未対応時の影響・実害
検証不足のまま処理が進行する恐れがある。

### 実施による効果
独立レビューの差し戻し・エスカレーション挙動を確認できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 開発者
- **〜したい (I want to):** Issue #{issue_num} を解決したい
- **なぜなら (So that):** 品質を維持するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- 機能追加とテスト実装

### 2.2 やらないこと (Out of Scope)
- 既存他機能の破壊的変更

## 3. 受け入れ基準 (Acceptance Criteria)
- [ ] **AC-1:** Given 前提条件において, When 処理を実行したとき, Then 終了コード0で完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- 対象: `scripts/autonomous_daemon.py`

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
"""
    # UTF-8 でファイル出力します
    pbi_path.write_text(body, encoding="utf-8")


# @test TEST-IT-024
# 24H365Dデーモンの Stage A→B 独立AIレビュー連携・フィードバック再試行・CLI不在中断・HUMAN-CHECK日報計上結合テストクラスです
class TestIndependentAiReviewIntegration(unittest.TestCase):
    # AC-5: MUST差し戻し時の review_feedback 引継と2回目PASSでの完了・worker_history記録を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_review_ai_retry_with_feedback_and_pass(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_root = Path(tmp_dir)
            _prepare_minimal_review_repo(tmp_root, enable_ai_review=True)
            norm_state = autonomous_daemon.normalize_daemon_state({})
            received_feedbacks: List[str] = []
            review_calls: List[int] = []

            # stage_a と stage_b のモックランナーを定義します
            def mock_worker_runner(
                stage_name: str,
                issue_info: Dict[str, Any],
                repo_root: Path,
                agent_role: str,
                pbi_path: Path | None,
            ) -> Dict[str, Any]:
                if stage_name == "stage_a":
                    received_feedbacks.append(str(issue_info.get("review_feedback", "")))
                    target = repo_root / "docs" / "backlog" / "todo" / "PBI-056_issue_56.md"
                    _write_valid_stage_a_pbi(target, "PBI-056", 56)
                    return {
                        "session_id": f"sim-{stage_name}-{len(received_feedbacks)}",
                        "stage": stage_name,
                        "agent_role": agent_role,
                        "returncode": 0,
                        "pbi_path": str(target),
                        "session_destroyed": True,
                    }
                # split工程・Stage B 完了を模擬します
                todo_pbi = repo_root / "docs" / "backlog" / "todo" / "PBI-056_issue_56.md"
                in_prog_pbi = repo_root / "docs" / "backlog" / "in_progress" / "PBI-056_issue_56.md"
                if stage_name == "stage_b1_req" and todo_pbi.is_file():
                    in_prog_pbi.parent.mkdir(parents=True, exist_ok=True)
                    in_prog_pbi.write_text(
                        todo_pbi.read_text(encoding="utf-8").replace('status: "todo"', 'status: "designing"'),
                        encoding="utf-8",
                    )
                    todo_pbi.unlink()
                    return {
                        "session_id": f"sim-{stage_name}",
                        "stage": stage_name,
                        "agent_role": agent_role,
                        "returncode": 0,
                        "pbi_path": str(in_prog_pbi),
                        "session_destroyed": True,
                    }
                if stage_name in ("stage_b5_test", "stage_b6_rtm", "stage_b"):
                    src_p = todo_pbi if todo_pbi.is_file() else in_prog_pbi
                    in_prog_pbi.parent.mkdir(parents=True, exist_ok=True)
                    if src_p.is_file():
                        in_prog_pbi.write_text(
                            src_p.read_text(encoding="utf-8").replace('status: "todo"', 'status: "testing"').replace('status: "designing"', 'status: "testing"').replace("- [ ] **AC-1:**", "- [x] **AC-1:**"),
                            encoding="utf-8",
                        )
                        if src_p != in_prog_pbi:
                            src_p.unlink()
                    (repo_root / "impl_marker.txt").write_text("ok\n", encoding="utf-8")
                    return {
                        "session_id": f"sim-{stage_name}",
                        "stage": stage_name,
                        "agent_role": agent_role,
                        "returncode": 0,
                        "pbi_path": str(in_prog_pbi),
                        "session_destroyed": True,
                    }
                return {
                    "session_id": f"sim-{stage_name}",
                    "stage": stage_name,
                    "agent_role": agent_role,
                    "returncode": 0,
                    "pbi_path": str(in_prog_pbi if in_prog_pbi.is_file() else todo_pbi),
                    "build_metrics": {"build_exit_code": 0, "build_error_count": 0},
                    "session_destroyed": True,
                }

            # 1回目は MUST で差し戻し、2回目は PASS を返す独立AIレビューランナーを定義します
            def mock_ai_review_runner(
                stage_name: str,
                issue_info: Dict[str, Any],
                repo_root: Path,
                agent_role: str,
                pbi_path: Path | None,
            ) -> Dict[str, Any]:
                review_calls.append(len(review_calls) + 1)
                if len(review_calls) == 1:
                    payload = {
                        "decision": "REJECT",
                        "checklist": SAMPLE_STAGE_A_PASS_CHECKLIST,
                        "must_items": ["AC-2の境界値が未定義です"],
                        "human_check_items": [],
                        "should_items": [],
                        "nits_items": [],
                    }
                else:
                    payload = {
                        "decision": "PASS",
                        "checklist": SAMPLE_STAGE_A_PASS_CHECKLIST,
                        "must_items": [],
                        "human_check_items": [],
                        "should_items": [],
                        "nits_items": [],
                    }
                return {
                    "session_id": f"sim-review-ai-{len(review_calls)}",
                    "stage": stage_name,
                    "agent_role": agent_role,
                    "returncode": 0,
                    "stdout": "```json\n" + json.dumps(payload, ensure_ascii=False) + "\n```",
                    "stderr": "",
                    "session_destroyed": True,
                }

            # デーモン1サイクルを実行します
            result = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 56, "title": "feat: test retry", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-10T07:30:00+09:00"),
                worker_runner=mock_worker_runner,
                ai_review_runner=mock_ai_review_runner,
                b5_test_checker=lambda r, i: (True, "dod ok", _sample_dod()),
                dod_checker=lambda r, i: (True, "dod ok", _sample_dod()),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )

            # 2回目の stage_a に前回の MUST 指摘が渡され、最終的に完了することを検証します
            self.assertEqual(result["status"], "ISSUE_COMPLETED")
            self.assertEqual(len(received_feedbacks), 2)
            self.assertEqual(received_feedbacks[0], "")
            self.assertIn("AC-2の境界値が未定義です", received_feedbacks[1])
            # worker_history に review_ai・ROLE-ARCH・session_destroyed=True が記録されることを検証します
            review_entries = [item for item in result["state"]["worker_history"] if item.get("stage") == "review_ai"]
            self.assertEqual(len(review_entries), 2)
            self.assertTrue(all(item.get("agent_role") == "ROLE-ARCH" and item.get("session_destroyed") is True for item in review_entries))

    # AC-5: cli_missing / exit 127 でリトライせず CLI_AGENT_MISSING_SKIPPED へ隔離され、非ゼロ終了コードは ERR-VAL-008 リトライ対象となることを検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_review_ai_cli_missing_and_nonzero_exit(self) -> None:
        # 1. cli_missing=True / returncode=127 の即中断を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_root = Path(tmp_dir)
            _prepare_minimal_review_repo(tmp_root, enable_ai_review=True)
            norm_state = autonomous_daemon.normalize_daemon_state({})
            stage_a_count = 0

            def mock_worker_cli_missing(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                nonlocal stage_a_count
                stage_a_count += 1
                target = repo_root / "docs" / "backlog" / "todo" / "PBI-092_issue_57.md"
                _write_valid_stage_a_pbi(target, "PBI-092", 57)
                return {"session_id": "s1", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(target), "session_destroyed": True}

            def mock_ai_cli_missing(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                return {"session_id": "r1", "stage": stage_name, "agent_role": agent_role, "returncode": 127, "cli_missing": True, "stdout": "", "stderr": "agy not found", "session_destroyed": True}

            res_missing = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 57, "title": "feat: cli missing", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-10T07:30:00+09:00"),
                worker_runner=mock_worker_cli_missing,
                ai_review_runner=mock_ai_cli_missing,
                dod_checker=lambda r, i: (True, "ok"),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )
            self.assertEqual(res_missing["status"], "CLI_AGENT_MISSING_SKIPPED")
            self.assertEqual(stage_a_count, 1)
            self.assertIn(57, res_missing["state"]["escalated_issues"])

        # 2. returncode=1（CLI存在下での異常終了）は ERR-VAL-008 として max_stage_a_retry 回リトライ後に GATE_REJECTED_SKIPPED になることを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_root = Path(tmp_dir)
            _prepare_minimal_review_repo(tmp_root, enable_ai_review=True)
            norm_state = autonomous_daemon.normalize_daemon_state({})
            stage_a_attempts = 0

            def mock_worker_retry(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                nonlocal stage_a_attempts
                stage_a_attempts += 1
                target = repo_root / "docs" / "backlog" / "todo" / "PBI-093_issue_58.md"
                _write_valid_stage_a_pbi(target, "PBI-093", 58)
                return {"session_id": f"s-{stage_a_attempts}", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(target), "session_destroyed": True}

            def mock_ai_error(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                return {"session_id": "r-err", "stage": stage_name, "agent_role": agent_role, "returncode": 1, "cli_missing": False, "stdout": "error", "stderr": "boom", "session_destroyed": True}

            res_err = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 58, "title": "feat: ai err", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-10T07:30:00+09:00"),
                worker_runner=mock_worker_retry,
                ai_review_runner=mock_ai_error,
                dod_checker=lambda r, i: (True, "ok"),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )
            self.assertEqual(res_err["status"], "GATE_REJECTED_SKIPPED")
            self.assertEqual(stage_a_attempts, 2)

    # AC-6: HUMAN-CHECK 指摘時に ESCALATE 遷移・human_check_items 保存・日報セクション2計上・不在状態フォールバックを検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_review_ai_human_check_escalates_and_renders_daily_report(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_root = Path(tmp_dir)
            _prepare_minimal_review_repo(tmp_root, enable_ai_review=True)
            norm_state = autonomous_daemon.normalize_daemon_state({})

            def mock_worker_hc(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                target = repo_root / "docs" / "backlog" / "todo" / "PBI-094_issue_59.md"
                _write_valid_stage_a_pbi(target, "PBI-094", 59)
                return {"session_id": "s-hc", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(target), "session_destroyed": True}

            def mock_ai_hc(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                payload = {
                    "decision": "ESCALATE",
                    "checklist": SAMPLE_STAGE_A_PASS_CHECKLIST,
                    "must_items": [],
                    "human_check_items": [
                        {
                            "topic": "エラー通知先の運用方針",
                            "options": ["日報のみ記載", "GitHub Issueコメントも投稿"],
                            "recommendation": "日報のみ記載を推奨",
                            "impact_if_undecided": "通知先重複の可能性がある",
                        }
                    ],
                    "should_items": [],
                    "nits_items": [],
                }
                return {"session_id": "r-hc", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "stdout": json.dumps(payload, ensure_ascii=False), "stderr": "", "session_destroyed": True}

            # デーモン実行で ESCALATE させる前に保存動作を確認します
            res_hc = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 59, "title": "feat: human check item", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-10T07:30:00+09:00"),
                worker_runner=mock_worker_hc,
                ai_review_runner=mock_ai_hc,
                dod_checker=lambda r, i: (True, "ok"),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )
            self.assertEqual(res_hc["status"], "GATE_ESCALATED")
            hc_state = res_hc["state"]
            self.assertIn(59, hc_state["escalated_issues"])
            self.assertEqual(len(hc_state["human_check_items"]), 1)
            hc_entry = hc_state["human_check_items"][0]
            self.assertEqual(hc_entry["id"], "HC-59-01")
            self.assertEqual(hc_entry["status"], "pending")
            self.assertEqual(hc_entry["topic"], "エラー通知先の運用方針")

            # state_dict 明示渡しにより日報セクション2へ「要判断（承認待ち）」が自動計上されることを検証します
            report_out = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-10",
                time_jst="11:50",
                report_mode="daily",
                state_dict=hc_state,
            )
            daily_text = (tmp_root / report_out["generated_files"][0]).read_text(encoding="utf-8")
            self.assertIn("HC-59-01", daily_text)
            self.assertIn("要判断（承認待ち）", daily_text)
            self.assertIn("エラー通知先の運用方針", daily_text)

            # state_dict 省略かつ daemon_state.json 不在時でもエラーにならず空状態フォールバックで日報生成できることを検証します
            fallback_out = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-10",
                time_jst="18:00",
                report_mode="daily",
            )
            self.assertTrue((tmp_root / fallback_out["generated_files"][0]).is_file())


# @test TEST-ST-036
# 独立AIレビュー併用シミュレーション総合実行とPBI-051変更全ファイルQ-09衛生検証テストクラスです
class TestIndependentReviewEndToEndAndHygieneSystem(unittest.TestCase):
    # AC-1〜AC-7: シミュレーションモードでの review_ai 統合動作および全成果物のQ-09静的走査を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_end_to_end_simulation_review_ai_and_q09_hygiene(self) -> None:
        # 1. シミュレーションモードでデーモンを実行し、review_ai ステップを含む全サイクルが完走することを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_root = Path(tmp_dir)
            _prepare_minimal_review_repo(tmp_root, enable_ai_review=True, enable_stage_b_review=True)
            # HC-77-04案A準拠でテスト側から明示モック実測値を供給します
            from _handoff_test_support import explicit_simulated_split_metrics
            # 明示注入下でシミュレーションデーモンを実行します
            with explicit_simulated_split_metrics(autonomous_daemon, total_tests=3, passed=True):
                # 1サイクル実行します
                summary = autonomous_daemon.run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=[
                        {
                            "number": 99,
                            "title": "feat: verify simulation independent review flow",
                            "state": "open",
                            "labels": ["feature"],
                            "blocked_by": [],
                        }
                    ],
                    max_iterations=1,
                    allow_builtin_fallback=True,
                    verbose=False,
                )
            self.assertEqual(summary["completed_issues"], [99])
            review_records = [item for item in summary["state"]["worker_history"] if item.get("stage") == "review_ai"]
            self.assertEqual(len(review_records), 1)
            self.assertEqual(review_records[0]["agent_role"], "ROLE-ARCH")
            self.assertTrue(review_records[0]["session_destroyed"])

        # 2. PBI-051 で追加・変更した全成果物に Q-09 違反（ホスト絶対パス・ハングル文字）が存在しないことを検証します
        target_rel_paths = [
            ".agents/rules/ipa-process-gate.md",
            ".agents/skills/ipa-pbi-orchestrator/SKILL.md",
            ".agents/skills/ipa-qa-engineer/SKILL.md",
            "AGENTS.md",
            "GEMINI.md",
            "IPA_FRAMEWORK_SETUP.md",
            "docs/templates/tpl_94_independent_review.md",
            "docs/01_requirements/01_requirements_specification.md",
            "docs/02_basic_design/02_functional_specification.md",
            "docs/02_basic_design/03_external_interface_specification.md",
            "docs/03_detail_design/01_software_structure_design.md",
            "docs/03_detail_design/02_internal_interface_specification.md",
            "docs/03_detail_design/03_program_specification.md",
            "docs/03_detail_design/05_file_format_specification.md",
            "docs/03_detail_design/06_data_structure_specification.md",
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/generate_reports.py",
            "tests/test_verify_doc_syntax.py",
            "tests/test_autonomous_dev_system.py",
            "tests/test_independent_review_gate.py",
        ]
        # 実ユーザー名を含むホストOS固有絶対パス（規則例示プレースホルダ除く）およびハングル検出正規表現をコンパイルします
        abs_path_re = re.compile(r"(?:[A-Za-z]:\\Users\\(?!path\\\b)[^\s`'\"]+|[A-Za-z]:\\home\\[^\s`'\"]+|/(?:Users|home)/(?!\.\.\.)[^\s`'\"]+)")
        hangul_re = re.compile(r"[\uAC00-\uD7A3]")
        for rel in target_rel_paths:
            file_path = REPO_ROOT / rel
            self.assertTrue(file_path.is_file(), f"対象ファイルが存在しません: {rel}")
            text = file_path.read_text(encoding="utf-8")
            self.assertIsNone(abs_path_re.search(text), f"ホスト絶対パスが混入しています: {rel}")
            self.assertIsNone(hangul_re.search(text), f"ハングル文字が混入しています: {rel}")


if __name__ == "__main__":
    unittest.main()
