"""
PBI-052（Issue #57）Stage B最終段階の独立セッション品質レビューゲート（TEST-UT-029 / TEST-IT-025 / TEST-ST-037）テスト群。
"""

# 日時生成モジュールをインポートします
from datetime import datetime
# JSON読み書きモジュールをインポートします
import json
# パス操作クラスをインポートします
from pathlib import Path
# 正規表現モジュールをインポートします
import re
# サブプロセス実行モジュールをインポートします
import subprocess
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ作成モジュールをインポートします
import tempfile
# 型ヒント用モジュールをインポートします
from typing import Any, Dict, List
# 単体テストフレームワークをインポートします
import unittest
import unittest.mock

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scripts ディレクトリパスを算出します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# インポート検索パス先頭に scripts ディレクトリを追加します
if str(SCRIPTS_DIR) not in sys.path:
    # 検索パスへ登録します
    sys.path.insert(0, str(SCRIPTS_DIR))

# デーモン制御モジュールをインポートします
import autonomous_daemon
# オーケストレーターモジュールをインポートします
import autonomous_dev_loop
# 監視GUIサーバーモジュールをインポートします
import autonomous_gui_server
# 日報・週報生成モジュールをインポートします
import generate_reports

# Stage A→B 6観点合格チェックリストの共通サンプルを定義します
STAGE_A_CHECKLIST: List[Dict[str, Any]] = [
    {"perspective_id": 1, "perspective_name": "元Issue網羅性", "evidence": "PBI-052.md L15-L60 と Issue #57 要件を突合", "judgment": "PASS"},
    {"perspective_id": 2, "perspective_name": "既存コードベース実態整合性", "evidence": "scripts/autonomous_daemon.py L3600 と整合確認", "judgment": "PASS"},
    {"perspective_id": 3, "perspective_name": "境界値・異常系定義", "evidence": "ERR-VAL-008 と max_stage_b_review_retry=2 を確認", "judgment": "PASS"},
    {"perspective_id": 4, "perspective_name": "セキュリティ・規約適合", "evidence": "Q-09 パス/PII混入0件を確認", "judgment": "PASS"},
    {"perspective_id": 5, "perspective_name": "曖昧さ4分類排除とHUMAN-CHECK妥当性", "evidence": "禁止曖昧語0件を確認", "judgment": "PASS"},
    {"perspective_id": 6, "perspective_name": "ACの機械的テスト可能性", "evidence": "AC-1〜AC-11 全件GWT確認", "judgment": "PASS"},
]

# Stage B 最終7観点合格チェックリストの共通サンプルを定義します
STAGE_B_CHECKLIST: List[Dict[str, Any]] = STAGE_A_CHECKLIST + [
    {"perspective_id": 7, "perspective_name": "SHOULD/NITS仕分け・未決事項ゼロ確認", "evidence": "docs/backlog/in_progress/PBI-052.md 未決0件を確認", "judgment": "PASS"},
]


# Stage B 最終独立レビューテスト用の一時リポジトリ雛形を準備する補助関数です
def _setup_stage_b_review_repo(
    tmp_root: Path,
    enable_stage_a_ai: bool = False,
    enable_stage_b_ai: bool = True,
    max_stage_b_retry: int = 2,
    stage_b_reviewer_role: str = "ROLE-QA",
) -> None:
    # テスト用ディレクトリ一覧を定義します
    rel_dirs = (
        "scripts",
        "docs/templates",
        "docs/backlog/todo",
        "docs/backlog/in_progress",
        "docs/backlog/done",
        "docs/reports/daily",
        "docs/reports/weekly",
        "docs/reports/pr_drafts",
    )
    # 必要なディレクトリ群を作成します
    for rel in rel_dirs:
        # ディレクトリを作成します
        (tmp_root / rel).mkdir(parents=True, exist_ok=True)
    # 正本設定ファイルを読み込みます
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # Stage A AIレビュー有効フラグを設定します
    cfg["multi_agent_gate"]["enable_ai_stage_a_review"] = enable_stage_a_ai
    # Stage B 最終AIレビュー有効フラグを設定します
    cfg["multi_agent_gate"]["enable_ai_stage_b_review"] = enable_stage_b_ai
    # Stage B 最終レビューのリトライ上限を設定します
    cfg["multi_agent_gate"]["max_stage_b_review_retry"] = max_stage_b_retry
    # Stage B 最終レビュー専用審査ロールを設定します
    cfg["multi_agent_gate"]["stage_b_reviewer_role"] = stage_b_reviewer_role
    # DoD外部コマンドを空にしてモックDoDへ委譲します
    cfg["daemon"]["dod_commands"] = []
    cfg["daemon"]["branch_strategy"] = "local_stacked"
    # 設定ファイル出力先パスを構築します
    cfg_out_path = tmp_root / "scripts" / "autonomous_config.json"
    # 設定ファイルを一時リポジトリへ書き込みます
    cfg_out_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    # 日報・週報テンプレートを実リポジトリから複製します
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
        # テンプレート元パスを構築します
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        # テンプレート複製先パスを構築します
        dst_tpl = tmp_root / "docs" / "templates" / tpl_name
        # 存在する場合は一時リポジトリへ複製します
        if src_tpl.is_file():
            # UTF-8で書き出します
            dst_tpl.write_text(src_tpl.read_text(encoding="utf-8"), encoding="utf-8")
    # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import ensure_test_git_repo
    ensure_test_git_repo(tmp_root)


# テスト用DoD実測結果配列を返す補助関数です
def _sample_dod() -> list[dict]:
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import sample_dod_command_results
    return sample_dod_command_results(total_tests=5, passed=True)


# テスト用の有効なPBI Markdownファイルを生成する補助関数です
def _write_pbi_markdown(pbi_path: Path, pbi_id: str, issue_num: int, status: str = "todo", ac_done: bool = False) -> None:
    # ACチェックボックス記号を決定します
    mark = "x" if ac_done else " "
    # PBI本文文字列を構築します
    body = f"""---
pbi_id: "{pbi_id}"
title: "Issue {issue_num} stage b final review test"
type: "feature"
status: "{status}"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: []
---

# [{pbi_id}] Issue {issue_num} stage b final review test

> 関連 GitHub Issue: [#{issue_num}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
Issue #{issue_num} の完了前独立レビュー動作を検証する必要がある。

### 作業内容
設計と実装の終了後に別セッションによる最終品質審査を実施する。

### 未対応時の影響・実害
問題のある成果物が完了扱いとなり公開される恐れがある。

### 実施による効果
完了前に不備を検知し差し戻しまたは人間確認へ回せる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 開発者
- **〜したい (I want to):** Issue #{issue_num} の品質を保証したい
- **なぜなら (So that):** 安全に公開するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- Stage B 完了前の最終独立審査

### 2.2 やらないこと (Out of Scope)
- 既存他機能の破壊

## 3. 受け入れ基準 (Acceptance Criteria)
- [{mark}] **AC-1:** Given 前提において, When 処理を実行したとき, Then 終了コード0で完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- 対象: `scripts/autonomous_daemon.py`

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
"""
    # 親ディレクトリを作成します
    pbi_path.parent.mkdir(parents=True, exist_ok=True)
    # UTF-8で保存します
    pbi_path.write_text(body, encoding="utf-8")


# @test TEST-UT-029
# Stage B 最終独立レビュー規定・設定同期・7観点解析・done/移動後置関数の単体テストクラスです
class TestStageBFinalReviewUnit(unittest.TestCase):
    # AC-1: ルール・スキル・AGENTS/GEMINI・IPA_FRAMEWORK_SETUP・tpl_94 の統一規定とサイズ制約を検証します
    def test_stage_b_final_review_rules_and_no_legacy_contradiction(self) -> None:
        # プロセスゲートルールパスを定義します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        # オーケストレータースキルパスを定義します
        orch_path = REPO_ROOT / ".agents" / "skills" / "ipa-pbi-orchestrator" / "SKILL.md"
        # QAエンジニアスキルパスを定義します
        qa_path = REPO_ROOT / ".agents" / "skills" / "ipa-qa-engineer" / "SKILL.md"
        # AGENTS.md パスを定義します
        agents_path = REPO_ROOT / "AGENTS.md"
        # GEMINI.md パスを定義します
        gemini_path = REPO_ROOT / "GEMINI.md"
        # セットアップガイドパスを定義します
        setup_path = REPO_ROOT / "IPA_FRAMEWORK_SETUP.md"
        # 独立レビューひな型パスを定義します
        tpl_path = REPO_ROOT / "docs" / "templates" / "tpl_94_independent_review.md"

        # ipa-process-gate.md が 24,000 バイト以下であることを検証します
        self.assertLessEqual(len(gate_path.read_bytes()), 24000)
        # AGENTS.md と GEMINI.md が完全一致することを検証します
        self.assertEqual(agents_path.read_text(encoding="utf-8"), gemini_path.read_text(encoding="utf-8"))

        # プロセスゲートルール本文を読み込みます
        gate_text = gate_path.read_text(encoding="utf-8")
        # オーケストレータースキル本文を読み込みます
        orch_text = orch_path.read_text(encoding="utf-8")
        # QAエンジニアスキル本文を読み込みます
        qa_text = qa_path.read_text(encoding="utf-8")
        # AGENTS.md 本文を読み込みます
        agents_text = agents_path.read_text(encoding="utf-8")
        # セットアップガイド本文を読み込みます
        setup_text = setup_path.read_text(encoding="utf-8")
        # 独立レビューひな型本文を読み込みます
        tpl_text = tpl_path.read_text(encoding="utf-8")

        # オーケストレータースキルに旧記述の併存が無いことを検証します
        self.assertNotIn("[B6-RTM]` コミット作成前に", orch_text)
        # 独立レビューひな型に旧タイミング記述が残存しないことを検証します
        self.assertNotIn("Phase 5/6 完了時", tpl_text)

        # 検証対象文書ペアのタプルを構築します
        doc_pairs = (
            ("ipa-process-gate.md", gate_text),
            ("ipa-pbi-orchestrator", orch_text),
            ("ipa-qa-engineer", qa_text),
            ("AGENTS.md", agents_text),
            ("IPA_FRAMEWORK_SETUP.md", setup_text),
        )
        # 全対象文書に Stage B 最終レビューと done/ 移動後置・別ロール分離が含まれることを検証します
        for name, txt in doc_pairs:
            # 独立セッション記載を確認します
            self.assertIn("独立セッション", txt, f"{name} に独立セッション記載なし")
            # 7観点記載を確認します
            self.assertIn("7観点", txt, f"{name} に7観点記載なし")
            # done/ 移動タイミングを確認します
            self.assertIn("done/", txt, f"{name} に done/ 記載なし")
            # 役割分離 ROLE-QA を確認します
            self.assertIn("ROLE-QA", txt, f"{name} に ROLE-QA 記載なし")

        # ルール文書にリトライ上限キーが記載されていることを検証します
        self.assertIn("max_stage_b_review_retry", gate_text)
        # ルール文書に差し戻し超過隔離状態名が記載されていることを検証します
        self.assertIn("STAGE_B_REVIEW_REJECTED_SKIPPED", gate_text)
        # ルール文書に要判断保留状態名が記載されていることを検証します
        self.assertIn("STAGE_B_REVIEW_ESCALATED", gate_text)
        # tpl_94 に stage_b_final 契機例があることを確認します
        self.assertIn("stage_b_final", tpl_text)
        # tpl_94 に 観点7 の JSON 例があることを確認します
        self.assertIn('"perspective_id": 7', tpl_text)

    # AC-2: 4プロバイダの stage_b_review（{issue_title} 非含有）と multi_agent_gate 設定同期を検証します
    def test_stage_b_review_provider_and_config_sync(self) -> None:
        # 正本JSON設定ファイルを読み込みます
        config_json = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # Python既定プロバイダ定義辞書を取得します
        py_providers = autonomous_daemon.get_default_agent_providers()
        # 一時ディレクトリを作成して設定不在時フォールバック辞書を読み込みます
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 空ディレクトリに対するフォールバック辞書を読み込みます
            fallback_cfg = autonomous_daemon.load_autonomous_config(Path(tmp_dir))

        # 検証すべき multi_agent_gate 新設設定項目一覧を定義します
        gate_checks = (
            ("enable_ai_stage_b_review", True),
            ("max_stage_b_review_retry", 2),
            ("stage_b_reviewer_role", "ROLE-QA"),
        )
        # multi_agent_gate の新規設定3項目が双方で完全一致することを検証します
        for key, expected in gate_checks:
            # JSON側設定値を確認します
            self.assertEqual(config_json["multi_agent_gate"].get(key), expected)
            # Pythonフォールバック側設定値を確認します
            self.assertEqual(fallback_cfg["multi_agent_gate"].get(key), expected)

        # 全4プロバイダで stage_b_review が同期され Q-09 安全であることを検証します
        for pname in ("antigravity", "claude-code", "github-copilot", "local-llm"):
            # JSON側プロバイダのコマンド辞書を取得します
            j_cmds = config_json["daemon"]["agent_providers"][pname]["worker_commands"]
            # Python側プロバイダのコマンド辞書を取得します
            p_cmds = py_providers[pname]["worker_commands"]
            # 完全一致を検証します
            self.assertEqual(j_cmds, p_cmds)
            # 既存 review_gate キーの存在を確認します
            self.assertIn("review_gate", j_cmds)
            # 既存 review_ai キーの存在を確認します
            self.assertIn("review_ai", j_cmds)
            # 新設 stage_b_review キーの存在を確認します
            self.assertIn("stage_b_review", j_cmds)
            # Q-09: {issue_title} が含まれないことを確認します
            self.assertNotIn("{issue_title}", j_cmds["stage_b_review"])
            # reviewer_role プレースホルダの存在を確認します
            self.assertIn("{reviewer_role}", j_cmds["stage_b_review"])
            # pbi_path プレースホルダの存在を確認します
            self.assertIn("{pbi_path}", j_cmds["stage_b_review"])
            # issue_number プレースホルダの存在を確認します
            self.assertIn("{issue_number}", j_cmds["stage_b_review"])
            # pbi_id プレースホルダの存在を確認します
            self.assertIn("{pbi_id}", j_cmds["stage_b_review"])

        # build_independent_review_prompt の未知フェーズが ERR-VAL-006 を送出することを確認します
        with self.assertRaises(ValueError) as ctx:
            # 未知フェーズで呼び出します
            autonomous_dev_loop.build_independent_review_prompt("unknown_phase")
        # エラーコードを確認します
        self.assertIn("ERR-VAL-006", str(ctx.exception))

    # AC-8: parse_independent_review_output の6/7観点切替・後方互換・ERR-VAL-008 検証を行います
    def test_parse_independent_review_output_stage_b_seven_perspectives(self) -> None:
        # 1. Stage A 既定（stage_a_to_b）用サンプルJSON辞書を構築します
        a_payload = {
            "decision": "PASS",
            "checklist": STAGE_A_CHECKLIST,
            "must_items": [],
            "human_check_items": [],
            "should_items": [],
            "nits_items": [],
        }
        # 既定フェーズで解析を実行します
        res_a = autonomous_dev_loop.parse_independent_review_output(json.dumps(a_payload, ensure_ascii=False))
        # Stage A の6観点出力が従来どおり PASS となることを確認します
        self.assertEqual(res_a["decision"], "PASS")

        # 2. stage_b_final で観点1..6のみ（観点7欠落）を渡して解析を実行します
        res_b_missing = autonomous_dev_loop.parse_independent_review_output(
            json.dumps(a_payload, ensure_ascii=False),
            review_phase="stage_b_final",
        )
        # 観点7欠落時は REJECT へフェイルクローズすることを確認します
        self.assertEqual(res_b_missing["decision"], "REJECT")
        # ERR-VAL-008 かつ観点7不足メッセージが含まれることを確認します
        self.assertTrue(any("ERR-VAL-008" in v and "[7]" in v for v in res_b_missing["violations"]))

        # 3. stage_b_final 用の7観点付きペイロード辞書を構築します
        b_payload = dict(a_payload, checklist=STAGE_B_CHECKLIST)
        # コードフェンス付きJSON文字列で解析を実行します
        res_b_pass = autonomous_dev_loop.parse_independent_review_output(
            "```json\n" + json.dumps(b_payload, ensure_ascii=False) + "\n```",
            review_phase="stage_b_final",
        )
        # 7観点完備時は PASS となることを確認します
        self.assertEqual(res_b_pass["decision"], "PASS")
        # 解析済みチェックリスト件数が7件であることを確認します
        self.assertEqual(len(res_b_pass["checklist"]), 7)

    # AC-10（単位）: verify_stage_b_completion の in_progress/testing 受理と finalize_pbi_to_done を検証します
    def test_verify_stage_b_in_progress_testing_and_finalize_pbi_to_done(self) -> None:
        # 一時作業ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # テスト用リポジトリ雛形を初期化します
            _setup_stage_b_review_repo(tmp_root)
            # in_progress/ 配下のPBIファイルパスを構築します
            in_prog = tmp_root / "docs" / "backlog" / "in_progress" / "PBI-081_issue_81.md"
            # status=testing かつ全AC完了のPBIを書き出します
            _write_pbi_markdown(in_prog, "PBI-081", 81, status="testing", ac_done=True)

            # in_progress/ の testing 状態に対して完了検証を実行します
            ok_ip, msg_ip = autonomous_daemon.verify_stage_b_completion(tmp_root, "PBI-081", 81)
            # 受理されることを確認します
            self.assertTrue(ok_ip, msg_ip)

            # finalize_pbi_to_done で done/ へ移動します
            moved = autonomous_daemon.finalize_pbi_to_done(tmp_root, "PBI-081", 81)
            # 返却パスが None でないことを確認します
            self.assertIsNotNone(moved)
            # 型絞り込みを行います
            assert moved is not None
            # 移動先ファイルが存在することを確認します
            self.assertTrue(moved.is_file())
            # 移動先親ディレクトリが done であることを確認します
            self.assertEqual(moved.parent.name, "done")
            # 移動元ファイルが消滅していることを確認します
            self.assertFalse(in_prog.exists())
            # 移動先ファイル内の status が done に更新されていることを確認します
            self.assertIn('status: "done"', moved.read_text(encoding="utf-8"))

            # done/ に既に存在する状態に対して再度完了検証を実行します（旧後方互換廃止により拒否）
            ok_done, msg_done = autonomous_daemon.verify_stage_b_completion(tmp_root, "PBI-081", 81)
            # done/ 事前配置は ERR-VAL-005 で拒否されることを確認します
            self.assertFalse(ok_done, msg_done)
            # エラーコード ERR-VAL-005 を確認します
            self.assertIn("ERR-VAL-005", msg_done)

            # in_progress/ に同名PBIを再作成します
            _write_pbi_markdown(in_prog, "PBI-081", 81, status="testing", ac_done=True)
            # 重複状態で finalize_pbi_to_done を呼ぶと ValueError を送出することを確認します
            with self.assertRaises(ValueError) as dup_ctx:
                # 重複移動を実行します
                autonomous_daemon.finalize_pbi_to_done(tmp_root, "PBI-081", 81)
            # エラーコード ERR-VAL-005 を確認します
            self.assertIn("ERR-VAL-005", str(dup_ctx.exception))


# @test TEST-IT-025
# 24H365Dデーモンの Stage B 最終独立レビュー・差し戻し・隔離・ESCALATE・done/後置・GUI表示結合テストクラスです
class TestStageBFinalReviewIntegration(unittest.TestCase):
    # AC-3, AC-5, AC-10, AC-11: MUST差し戻し時の再実行と2回目PASS後の done/ 移動・ロール分離・サマリー記録を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_stage_b_review_reject_retry_then_pass_and_finalize_done(self) -> None:
        # 一時作業ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # Stage A/B 両方のAIレビューを有効化したテスト環境を準備します
            _setup_stage_b_review_repo(
                tmp_root,
                enable_stage_a_ai=True,
                enable_stage_b_ai=True,
                max_stage_b_retry=2,
                stage_b_reviewer_role="ROLE-QA",
            )
            # 正規化済み初期状態辞書を作成します
            norm_state = autonomous_daemon.normalize_daemon_state({})
            # Stage B 呼び出し時に渡された差し戻しフィードバック履歴リストを初期化します
            stage_b_feedbacks: List[str] = []
            # Stage B 最終レビュー呼び出し回数カウンタを初期化します
            sb_review_calls = 0

            # モックワーカーランナーを定義します（Stage B は in_progress/ の testing のまま完了します）
            def mock_worker(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # Stage A 時は todo/ に新規PBIを作成します
                if stage_name == "stage_a":
                    # todo/ パスを構築します
                    p = repo_root / "docs" / "backlog" / "todo" / "PBI-082_issue_82.md"
                    # todo 状態のPBIを書き出します
                    _write_pbi_markdown(p, "PBI-082", 82, status="todo", ac_done=False)
                    # Stage A 成功辞書を返却します
                    return {"session_id": "sa-1", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(p), "session_destroyed": True}
                # Stage B 時に受け取った差し戻しフィードバックを記録します
                stage_b_feedbacks.append(str(issue_info.get("review_feedback", "")))
                # todo/ PBIパスを構築します
                todo_p = repo_root / "docs" / "backlog" / "todo" / "PBI-082_issue_82.md"
                # in_progress/ PBIパスを構築します
                in_prog_p = repo_root / "docs" / "backlog" / "in_progress" / "PBI-082_issue_82.md"
                # todo/ にPBIが残っていれば削除します
                if todo_p.is_file():
                    # todo から削除します
                    todo_p.unlink()
                # in_progress/ に testing 状態で配置します
                _write_pbi_markdown(in_prog_p, "PBI-082", 82, status="testing", ac_done=True)
                # 1回目の時点では done/ に移動されていないことを検証します
                self.assertFalse((repo_root / "docs" / "backlog" / "done" / "PBI-082_issue_82.md").exists())
                # Stage B 成功辞書を返却します
                return {"session_id": f"sb-{len(stage_b_feedbacks)}", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(in_prog_p), "build_metrics": {"build_exit_code": 0, "build_error_count": 0}, "session_destroyed": True}

            # モック独立レビューランナーを定義します（review_ai は PASS、stage_b_review は1回目 MUST→2回目 PASS）
            def mock_ai_review(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # 外側呼び出し回数カウンタを参照します
                nonlocal sb_review_calls
                # Stage A→B の review_ai は ROLE-ARCH で PASS を返します
                if stage_name == "review_ai":
                    # Stage A PASS ペイロードを構築します
                    payload = {"decision": "PASS", "checklist": STAGE_A_CHECKLIST, "must_items": [], "human_check_items": [], "should_items": [], "nits_items": []}
                    # review_ai 結果を返却します
                    return {"session_id": "ra-1", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "stdout": json.dumps(payload, ensure_ascii=False), "stderr": "", "session_destroyed": True}
                # Stage B 最終レビュー呼び出し回数を加算します
                sb_review_calls += 1
                # 審査ロールが ROLE-QA であることを検証します
                self.assertEqual(agent_role, "ROLE-QA")
                # PBIパスが渡されていることを検証します
                self.assertIsNotNone(pbi_path)
                # 型絞り込みを行います
                assert pbi_path is not None
                # done/ ではなく in_progress/ のまま渡されていることを検証します
                self.assertEqual(pbi_path.parent.name, "in_progress")
                # 呼び出し回数に応じて1回目は REJECT、2回目は PASS を返却します
                if sb_review_calls == 1:
                    # 1回目は MUST 指摘で差し戻します
                    payload = {
                        "decision": "REJECT",
                        "checklist": STAGE_B_CHECKLIST,
                        "must_items": [{"id": "MUST-1", "title": "異常系テストが不足", "reason": "テストケース追加必須"}],
                        "human_check_items": [],
                        "should_items": [],
                        "nits_items": [],
                    }
                else:
                    # 2回目は SHOULD 1件・NITS 1件付きの PASS を返します
                    payload = {
                        "decision": "PASS",
                        "checklist": STAGE_B_CHECKLIST,
                        "must_items": [],
                        "human_check_items": [],
                        "should_items": [{"id": "SHOULD-1", "title": "将来ログ改善", "action": "バックログ切り出し"}],
                        "nits_items": ["軽微な表記揺れ"],
                    }
                # stage_b_review 結果を返却します
                return {"session_id": f"sbr-{sb_review_calls}", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "stdout": "```json\n" + json.dumps(payload, ensure_ascii=False) + "\n```", "stderr": "", "session_destroyed": True}

            # デーモン1サイクルを実行します
            res = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 82, "title": "feat: stage b review retry", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-13T10:00:00+09:00"),
                worker_runner=mock_worker,
                ai_review_runner=mock_ai_review,
                b5_test_checker=lambda r, i: (True, "dod ok", _sample_dod()),
                dod_checker=lambda r, i: (True, "dod ok", _sample_dod()),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )

            # 最終的に ISSUE_COMPLETED となることを確認します
            self.assertEqual(res["status"], "ISSUE_COMPLETED")
            # split モード（初回6工程 + MUST「テスト」判定に伴う B5-Test/B6-RTM 再実行2工程 = 8回）で完了したことを確認します
            self.assertEqual(len(stage_b_feedbacks), 8)
            # 初回6工程にはフィードバックが空であることを確認します
            self.assertEqual(stage_b_feedbacks[0], "")
            # B5-Test 差し戻し再実行時に前回の MUST 指摘が渡されたことを確認します
            self.assertIn("異常系テストが不足", stage_b_feedbacks[6])
            # PASS 後の done/ 配下PBIパスを構築します
            done_pbi = tmp_root / "docs" / "backlog" / "done" / "PBI-082_issue_82.md"
            # done/ へ移動されていることを確認します
            self.assertTrue(done_pbi.is_file())
            # status が done になっていることを確認します
            self.assertIn('status: "done"', done_pbi.read_text(encoding="utf-8"))
            # in_progress/ 側が削除されていることを確認します
            self.assertFalse((tmp_root / "docs" / "backlog" / "in_progress" / "PBI-082_issue_82.md").exists())
            # PRドラフト本文を読み込みます
            pr_text = (tmp_root / res["pr_draft_path"]).read_text(encoding="utf-8")
            # PRドラフトが done/ パスを参照していることを確認します
            self.assertIn("docs/backlog/done/PBI-082_issue_82.md", pr_text)

            # review_ai 履歴を抽出します
            ra_hist = [h for h in res["state"]["worker_history"] if h.get("stage") == "review_ai"]
            # stage_b_review 履歴を抽出します
            sb_hist = [h for h in res["state"]["worker_history"] if h.get("stage") == "stage_b_review"]
            # review_ai が1回記録されていることを確認します
            self.assertEqual(len(ra_hist), 1)
            # review_ai のロールが ROLE-ARCH であることを確認します
            self.assertEqual(ra_hist[0]["agent_role"], "ROLE-ARCH")
            # stage_b_review が2回記録されていることを確認します
            self.assertEqual(len(sb_hist), 2)
            # stage_b_review の全履歴で ROLE-QA かつセッション破棄済みであることを確認します
            self.assertTrue(all(h["agent_role"] == "ROLE-QA" and h["session_destroyed"] is True for h in sb_hist))
            # 2回目履歴の判定が PASS であることを確認します
            self.assertEqual(sb_hist[-1]["review_decision"], "PASS")
            # SHOULD 件数が記録されていることを確認します
            self.assertEqual(sb_hist[-1]["should_count"], 1)
            # NITS 件数が記録されていることを確認します
            self.assertEqual(sb_hist[-1]["nits_count"], 1)
            # stage_b_review_results に2回分記録されていることを確認します
            self.assertEqual(len(res["state"]["stage_b_review_results"]), 2)

    # AC-3, AC-9: 上限超過隔離（STAGE_B_REVIEW_REJECTED_SKIPPED）と cli_missing 即隔離、および GUI 識別表示を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_stage_b_review_limit_exceeded_cli_missing_and_gui_status(self) -> None:
        # 1. 上限超過時は STAGE_B_REVIEW_REJECTED_SKIPPED となり PBI が in_progress/ に留まり GUI が「隔離」識別することを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # リトライ上限2で環境を初期化します
            _setup_stage_b_review_repo(tmp_root, enable_stage_a_ai=False, enable_stage_b_ai=True, max_stage_b_retry=2)
            # 状態ファイルパスを定義します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # 正規化済み初期状態を作成します
            norm_state = autonomous_daemon.normalize_daemon_state({})
            # Stage B 実行回数カウンタを初期化します
            sb_count = 0

            # 上限検証用モックワーカーを定義します
            def mock_worker_limit(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # 外側カウンタを参照します
                nonlocal sb_count
                # Stage A 時は todo/ にPBIを作成します
                if stage_name == "stage_a":
                    # todo/ パスを構築します
                    p = repo_root / "docs" / "backlog" / "todo" / "PBI-083_issue_83.md"
                    # PBIを書き出します
                    _write_pbi_markdown(p, "PBI-083", 83, status="todo", ac_done=False)
                    # Stage A 結果を返します
                    return {"session_id": "sa-83", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(p), "session_destroyed": True}
                # Stage B 実行回数を加算します
                sb_count += 1
                # in_progress/ パスを構築します
                in_prog_p = repo_root / "docs" / "backlog" / "in_progress" / "PBI-083_issue_83.md"
                # todo/ パスを構築します
                todo_p = repo_root / "docs" / "backlog" / "todo" / "PBI-083_issue_83.md"
                # todo/ が残っていれば削除します
                if todo_p.is_file():
                    # todo ファイルを削除します
                    todo_p.unlink()
                # in_progress/ に testing 状態で書き出します
                _write_pbi_markdown(in_prog_p, "PBI-083", 83, status="testing", ac_done=True)
                # Stage B 結果を返します
                return {"session_id": f"sb-83-{sb_count}", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(in_prog_p), "build_metrics": {"build_exit_code": 0, "build_error_count": 0}, "session_destroyed": True}

            # 常に観点7欠落で失敗するモックAIレビュアーを定義します
            def mock_ai_always_reject(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # 観点7欠落の一言通過を返して ERR-VAL-008 での差し戻し・上限超過を検証します
                bad_payload = {"decision": "PASS", "checklist": STAGE_A_CHECKLIST, "must_items": [], "human_check_items": [], "should_items": [], "nits_items": []}
                # レビュー結果を返却します
                return {"session_id": "sbr-bad", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "stdout": json.dumps(bad_payload, ensure_ascii=False), "stderr": "", "session_destroyed": True}

            # デーモン1サイクルを実行します
            res_lim = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 83, "title": "feat: limit exceed", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-13T10:00:00+09:00"),
                worker_runner=mock_worker_limit,
                ai_review_runner=mock_ai_always_reject,
                b5_test_checker=lambda r, i: (True, "ok", _sample_dod()),
                dod_checker=lambda r, i: (True, "ok", _sample_dod()),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
                state_json_path=state_path,
            )
            # 上限超過隔離ステータスを確認します
            self.assertEqual(res_lim["status"], "STAGE_B_REVIEW_REJECTED_SKIPPED")
            # split モード（初回6工程 + 差し戻し B4-Impl〜B6-RTM の3工程 = 計9ワーカー実行）で max_stage_b_review_retry=2 に達したことを確認します
            self.assertEqual(sb_count, 9)
            # escalated_issues への登録を確認します
            self.assertIn(83, res_lim["state"]["escalated_issues"])
            # PBIが in_progress/ に残留していることを確認します
            self.assertTrue((tmp_root / "docs" / "backlog" / "in_progress" / "PBI-083_issue_83.md").is_file())
            # done/ に移動されていないことを確認します
            self.assertFalse((tmp_root / "docs" / "backlog" / "done" / "PBI-083_issue_83.md").exists())

            # GUI スナップショットが STAGE_B_REVIEW_REJECTED_SKIPPED を隔離として識別することを検証します
            snap_lim = autonomous_gui_server.build_dashboard_snapshot(
                repo_root=tmp_root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [{"number": 83, "title": "feat: limit exceed", "state": "open", "labels": ["feature"]}],
                github_prs_fetcher=lambda _rid: [],
            )
            # Issue #83 カードを抽出します
            card_83 = next(c for c in snap_lim["issue_cards"] if c["issue_number"] == 83)
            # stage_b_review_status を確認します
            self.assertEqual(card_83["stage_b_review_status"], "STAGE_B_REVIEW_REJECTED_SKIPPED")
            # display_status が隔離であることを確認します
            self.assertEqual(card_83["display_status"], "隔離")

        # 2. cli_missing=True / returncode=127 時は即座に CLI_AGENT_MISSING_SKIPPED へ隔離されることを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # 環境を初期化します
            _setup_stage_b_review_repo(tmp_root, enable_stage_a_ai=False, enable_stage_b_ai=True)
            # 正規化済み初期状態を作成します
            norm_state = autonomous_daemon.normalize_daemon_state({})
            # Stage B 呼び出し回数を初期化します
            sb_calls = 0

            # CLI未導入試験用モックワーカーを定義します
            def mock_worker_cli(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # 外側カウンタを参照します
                nonlocal sb_calls
                # Stage A 時は todo/ にPBIを作成します
                if stage_name == "stage_a":
                    # todo/ パスを構築します
                    p = repo_root / "docs" / "backlog" / "todo" / "PBI-084_issue_84.md"
                    # PBIを書き出します
                    _write_pbi_markdown(p, "PBI-084", 84, status="todo", ac_done=False)
                    # Stage A 結果を返します
                    return {"session_id": "sa-84", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(p), "session_destroyed": True}
                # Stage B 呼び出し回数を加算します
                sb_calls += 1
                # in_progress/ パスを構築します
                in_prog_p = repo_root / "docs" / "backlog" / "in_progress" / "PBI-084_issue_84.md"
                # PBIを書き出します
                _write_pbi_markdown(in_prog_p, "PBI-084", 84, status="testing", ac_done=True)
                # Stage B 結果を返します
                return {"session_id": "sb-84", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(in_prog_p), "build_metrics": {"build_exit_code": 0, "build_error_count": 0}, "session_destroyed": True}

            # cli_missing=True / returncode=127 を返すモックレビュアーを定義します
            def mock_ai_cli_missing(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # 127 終了辞書を返します
                return {"session_id": "sbr-missing", "stage": stage_name, "agent_role": agent_role, "returncode": 127, "cli_missing": True, "stdout": "", "stderr": "cli missing", "session_destroyed": True}

            # デーモン1サイクルを実行します
            res_cli = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 84, "title": "feat: cli missing", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-13T10:00:00+09:00"),
                worker_runner=mock_worker_cli,
                ai_review_runner=mock_ai_cli_missing,
                b5_test_checker=lambda r, i: (True, "ok", _sample_dod()),
                dod_checker=lambda r, i: (True, "ok", _sample_dod()),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )
            # 即時隔離ステータスを確認します
            self.assertEqual(res_cli["status"], "CLI_AGENT_MISSING_SKIPPED")
            # CLI未導入検知時にリトライせず初回レビューで即隔離終了（split 6工程の1巡分のみ実行）していることを確認します
            self.assertEqual(sb_calls, 6)
            # escalated_issues 登録を確認します
            self.assertIn(84, res_cli["state"]["escalated_issues"])

    # AC-4, AC-9: HUMAN-CHECK時の STAGE_B_REVIEW_ESCALATED・日報計上・GUI「要判断」・stage_b_review進行表示・互換構成を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_stage_b_review_human_check_daily_report_gui_and_legacy_compat(self) -> None:
        # 1. HUMAN-CHECK 発生時の日報セクション2計上と GUI 要判断表示を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # 環境を初期化します
            _setup_stage_b_review_repo(tmp_root, enable_stage_a_ai=False, enable_stage_b_ai=True)
            # 状態ファイルパスを定義します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # 正規化済み初期状態を作成します
            norm_state = autonomous_daemon.normalize_daemon_state({})

            # HUMAN-CHECK検証用モックワーカーを定義します
            def mock_worker_hc(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # Stage A 時は todo/ にPBIを作成します
                if stage_name == "stage_a":
                    # todo/ パスを構築します
                    p = repo_root / "docs" / "backlog" / "todo" / "PBI-085_issue_85.md"
                    # PBIを書き出します
                    _write_pbi_markdown(p, "PBI-085", 85, status="todo", ac_done=False)
                    # Stage A 結果を返します
                    return {"session_id": "sa-85", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(p), "session_destroyed": True}
                # in_progress/ パスを構築します
                in_prog_p = repo_root / "docs" / "backlog" / "in_progress" / "PBI-085_issue_85.md"
                # PBIを書き出します
                _write_pbi_markdown(in_prog_p, "PBI-085", 85, status="testing", ac_done=True)
                # Stage B 結果を返します
                return {"session_id": "sb-85", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(in_prog_p), "build_metrics": {"build_exit_code": 0, "build_error_count": 0}, "session_destroyed": True}

            # 進行中GUI確認と ESCALATE 返却を行うモックAIレビュアーを定義します
            def mock_ai_hc(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # stage_b_review 進行中に GUI が独立工程として識別できることも同時に検査します
                snap_mid = autonomous_gui_server.build_dashboard_snapshot(
                    repo_root=repo_root,
                    state_json_path=state_path,
                    fetch_github=False,
                    github_issues_fetcher=lambda _rid: [{"number": 85, "title": "feat: hc gui", "state": "open", "labels": ["feature"]}],
                    github_prs_fetcher=lambda _rid: [],
                )
                # Issue #85 カードを抽出します
                mid_card = next(c for c in snap_mid["issue_cards"] if c["issue_number"] == 85)
                # current_stage が stage_b_review であることを確認します
                self.assertEqual(mid_card["current_stage"], "stage_b_review")
                # stage_status が reviewing であることを確認します
                self.assertEqual(mid_card["stage_status"], "reviewing")
                # kanban_column が implement_verify であることを確認します
                self.assertEqual(mid_card["kanban_column"], "implement_verify")
                # progress_percent が 87 であることを確認します
                self.assertEqual(mid_card["progress_percent"], 87)

                # ESCALATE ペイロードを構築します
                payload = {
                    "decision": "ESCALATE",
                    "checklist": STAGE_B_CHECKLIST,
                    "must_items": [],
                    "human_check_items": [
                        {
                            "topic": "最終リリースノートの公開範囲",
                            "options": ["CHANGELOG記載のみ", "Releaseドラフト併設"],
                            "recommendation": "CHANGELOG記載のみを推奨",
                            "impact_if_undecided": "公開手順の基準が定まらない",
                        }
                    ],
                    "should_items": [],
                    "nits_items": [],
                }
                # ESCALATE 結果を返却します
                return {"session_id": "sbr-85", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "stdout": json.dumps(payload, ensure_ascii=False), "stderr": "", "session_destroyed": True}

            # デーモン1サイクルを実行します
            res_hc = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 85, "title": "feat: hc gui", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-13T11:50:00+09:00"),
                worker_runner=mock_worker_hc,
                ai_review_runner=mock_ai_hc,
                b5_test_checker=lambda r, i: (True, "ok", _sample_dod()),
                dod_checker=lambda r, i: (True, "ok", _sample_dod()),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
                state_json_path=state_path,
            )
            # STAGE_B_REVIEW_ESCALATED となることを確認します
            self.assertEqual(res_hc["status"], "STAGE_B_REVIEW_ESCALATED")
            # escalated_issues 登録を確認します
            self.assertIn(85, res_hc["state"]["escalated_issues"])
            # HUMAN-CHECK ID 採番を確認します
            self.assertEqual(res_hc["state"]["human_check_items"][0]["id"], "HC-85-01")
            # done/ に移動されていないことを確認します
            self.assertFalse((tmp_root / "docs" / "backlog" / "done" / "PBI-085_issue_85.md").exists())

            # 日報を生成します
            rep_out = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-13",
                time_jst="18:00",
                report_mode="daily",
                state_dict=res_hc["state"],
            )
            # 日報本文を読み込みます
            daily_md = (tmp_root / rep_out["generated_files"][0]).read_text(encoding="utf-8")
            # HUMAN-CHECK ID が計上されていることを確認します
            self.assertIn("HC-85-01", daily_md)
            # 要判断（承認待ち）セクション表記を確認します
            self.assertIn("要判断（承認待ち）", daily_md)

            # Stage A 由来の保留 HUMAN-CHECK（#87）を追加して誤分類防止（SHOULD-2）も併せて確認します
            res_hc["state"]["escalated_issues"].append(87)
            # Stage A 側 HUMAN-CHECK 項目を追加します
            res_hc["state"]["human_check_items"].append(
                {
                    "id": "HC-87-01",
                    "issue_number": 87,
                    "pbi_id": "PBI-087",
                    "topic": "Stage A 仕様境界",
                    "status": "pending",
                    "reviewer_role": "ROLE-ARCH",
                    "created_at_jst": "2026-12-13T11:55:00+09:00",
                }
            )
            # 更新済み状態ファイルを書き出します
            state_path.write_text(json.dumps(res_hc["state"], ensure_ascii=False, indent=2), encoding="utf-8")

            # GUI スナップショットを取得します
            snap_hc = autonomous_gui_server.build_dashboard_snapshot(
                repo_root=tmp_root,
                state_json_path=state_path,
                fetch_github=False,
                github_issues_fetcher=lambda _rid: [
                    {"number": 85, "title": "feat: hc gui", "state": "open", "labels": ["feature"]},
                    {"number": 87, "title": "feat: stage a hc", "state": "open", "labels": ["feature"]},
                ],
                github_prs_fetcher=lambda _rid: [],
            )
            # Issue #85 カードを抽出します
            card_85 = next(c for c in snap_hc["issue_cards"] if c["issue_number"] == 85)
            # Issue #85 の stage_b_review_status が STAGE_B_REVIEW_ESCALATED であることを確認します
            self.assertEqual(card_85["stage_b_review_status"], "STAGE_B_REVIEW_ESCALATED")
            # Issue #85 の display_status が 要判断 であることを確認します
            self.assertEqual(card_85["display_status"], "要判断")
            # Issue #87 カードを抽出します
            card_87 = next(c for c in snap_hc["issue_cards"] if c["issue_number"] == 87)
            # Stage A 由来保留は stage_b_review_status が空のままであることを確認します
            self.assertEqual(card_87["stage_b_review_status"], "")
            # Stage A 由来保留でも display_status は 要判断 となることを確認します
            self.assertEqual(card_87["display_status"], "要判断")
            # 全体信号レベルが ACTION_REQUIRED であることを確認します
            self.assertEqual(snap_hc["global_signal_level"], "ACTION_REQUIRED")
            # 要判断件数カウンタが計上されていることを確認します
            self.assertGreaterEqual(snap_hc["kpi_summary"]["pending_decisions_count"], 2)

            # Node.js で gui/app.js の buildMinimalCardHtml 実動作を検証するためのスクリプトを構築します
            node_script = (
                "const fs = require('fs'); const vm = require('vm');\n"
                "const src = fs.readFileSync(process.argv[1], 'utf8');\n"
                "const ctx = { console }; vm.createContext(ctx);\n"
                "for (const fn of ['escapeHtml', 'formatDuration', 'getStatusLedClass', 'buildMinimalCardHtml']) {\n"
                "  const m = src.match(new RegExp('function ' + fn + '\\\\([\\\\s\\\\S]*?\\\\n\\\\}'));\n"
                "  vm.runInContext(m[0], ctx);\n"
                "}\n"
                "const cards = JSON.parse(process.argv[2]);\n"
                "console.log(JSON.stringify({\n"
                "  rev: ctx.buildMinimalCardHtml(cards.rev),\n"
                "  esc: ctx.buildMinimalCardHtml(cards.esc),\n"
                "  rej: ctx.buildMinimalCardHtml(cards.rej),\n"
                "}));\n"
            )
            # 検証用カードJSON文字列を構築します
            payload_cards = json.dumps(
                {
                    "rev": {"repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 85, "title": "rev", "current_stage": "stage_b_review", "stage_status": "reviewing", "display_status": "最終審査中", "agent_role": "ROLE-QA", "progress_percent": 87, "elapsed_seconds": 0},
                    "esc": {"repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 85, "title": "esc", "current_stage": "escalated", "stage_status": "escalated", "stage_b_review_status": "STAGE_B_REVIEW_ESCALATED", "display_status": "要判断", "agent_role": "ROLE-QA", "progress_percent": 15, "elapsed_seconds": 0},
                    "rej": {"repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 83, "title": "rej", "current_stage": "escalated", "stage_status": "escalated", "stage_b_review_status": "STAGE_B_REVIEW_REJECTED_SKIPPED", "display_status": "隔離", "agent_role": "ROLE-QA", "progress_percent": 15, "elapsed_seconds": 0},
                },
                ensure_ascii=False,
            )
            # Node.js サブプロセスで描画結果を評価します
            proc = subprocess.run(
                ["node", "-e", node_script, str(REPO_ROOT / "gui" / "app.js"), payload_cards],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                check=True,
            )
            # 描画結果JSONを解析します
            rendered = json.loads(proc.stdout)
            # 最終審査中ラベルの描画を確認します
            self.assertIn(">最終審査中</span>", rendered["rev"])
            # 要判断ラベルの描画を確認します
            self.assertIn(">要判断</span>", rendered["esc"])
            # 隔離ラベルの描画を確認します
            self.assertIn(">隔離</span>", rendered["rej"])

        # 2. AC-6: worker_runner のみ注入（ai_review_runner=None）時は既存どおり完走することを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # AI審査有効設定でも従来互換で動作するリポジトリを準備します
            _setup_stage_b_review_repo(tmp_root, enable_stage_a_ai=True, enable_stage_b_ai=True)
            # 正規化済み初期状態を作成します
            norm_state = autonomous_daemon.normalize_daemon_state({})

            # 従来互換のモックワーカーを定義します
            def mock_legacy_worker(stage_name: str, issue_info: Dict[str, Any], repo_root: Path, agent_role: str, pbi_path: Path | None) -> Dict[str, Any]:
                # Stage A 時は todo/ にPBIを作成します
                if stage_name == "stage_a":
                    # todo/ パスを構築します
                    p = repo_root / "docs" / "backlog" / "todo" / "PBI-086_issue_86.md"
                    # PBIを書き出します
                    _write_pbi_markdown(p, "PBI-086", 86, status="todo", ac_done=False)
                    # Stage A 結果を返します
                    return {"session_id": "sa-86", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(p), "session_destroyed": True}
                # in_progress/ パスを構築します（独立審査PASS後にデーモンがdone/へ移動する正規経路）
                in_prog_p = repo_root / "docs" / "backlog" / "in_progress" / "PBI-086_issue_86.md"
                # 審査待ち完了候補状態で書き出します
                _write_pbi_markdown(in_prog_p, "PBI-086", 86, status="testing", ac_done=True)
                # 旧todoファイルを削除します
                (repo_root / "docs" / "backlog" / "todo" / "PBI-086_issue_86.md").unlink(missing_ok=True)
                # Stage B 結果を返します
                return {"session_id": "sb-86", "stage": stage_name, "agent_role": agent_role, "returncode": 0, "pbi_path": str(in_prog_p), "build_metrics": {"build_exit_code": 0, "build_error_count": 0}, "session_destroyed": True}

            # ai_review_runner を渡さずに1サイクルを実行します
            res_leg = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 86, "title": "feat: legacy compat", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=norm_state,
                now_jst=datetime.fromisoformat("2026-12-13T10:00:00+09:00"),
                worker_runner=mock_legacy_worker,
                b5_test_checker=lambda r, i: (True, "ok", _sample_dod()),
                dod_checker=lambda r, i: (True, "ok", _sample_dod()),
                actual_github_login="N-Y-Public",
                actual_github_id=330902043,
                allow_builtin_fallback=False,
                verbose=False,
            )
            # 従来どおり ISSUE_COMPLETED となることを確認します
            self.assertEqual(res_leg["status"], "ISSUE_COMPLETED")


# @test TEST-ST-037
# シミュレーション総合実行での stage_b_review（ROLE-QA）と変更全ファイルの Q-09 衛生総合テストクラスです
class TestStageBFinalReviewSystem(unittest.TestCase):
    # AC-5, AC-7: シミュレーション統合完走と PBI-052 全成果物の Q-09 静的衛生検査を実行します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_simulation_e2e_with_stage_b_review_and_q09_hygiene(self) -> None:
        # 1. allow_builtin_fallback=True で review_ai と stage_b_review の双方が別ロールで実行され完走することを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # AIレビュー両対応のテストリポジトリを準備します
            _setup_stage_b_review_repo(tmp_root, enable_stage_a_ai=True, enable_stage_b_ai=True, stage_b_reviewer_role="ROLE-QA")
            # HC-77-04案A準拠でテスト側から明示モック実測値を供給します
            from _handoff_test_support import explicit_simulated_split_metrics
            # シミュレーションモードでデーモンを実行します
            with explicit_simulated_split_metrics(autonomous_daemon, total_tests=3, passed=True):
                # 1サイクル実行します
                summary = autonomous_daemon.run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=[{"number": 98, "title": "feat: full sim with stage b review", "state": "open", "labels": ["feature"], "blocked_by": []}],
                    max_iterations=1,
                    allow_builtin_fallback=True,
                    verbose=False,
                )
            # Issue #98 が完了済みになることを確認します
            self.assertEqual(summary["completed_issues"], [98])
            # ワーカー履歴一覧を取得します
            hist = summary["state"]["worker_history"]
            # review_ai 履歴を抽出します
            ra = [h for h in hist if h.get("stage") == "review_ai"]
            # stage_b_review 履歴を抽出します
            sbr = [h for h in hist if h.get("stage") == "stage_b_review"]
            # review_ai が1回実行されていることを確認します
            self.assertEqual(len(ra), 1)
            # review_ai ロールが ROLE-ARCH であることを確認します
            self.assertEqual(ra[0]["agent_role"], "ROLE-ARCH")
            # stage_b_review が1回実行されていることを確認します
            self.assertEqual(len(sbr), 1)
            # stage_b_review ロールが ROLE-QA であることを確認します
            self.assertEqual(sbr[0]["agent_role"], "ROLE-QA")
            # セッションが破棄済みであることを確認します
            self.assertTrue(sbr[0]["session_destroyed"])
            # レビュー判定が PASS であることを確認します
            self.assertEqual(sbr[0]["review_decision"], "PASS")
            # stage_b_review_results サマリーが1件記録されていることを確認します
            self.assertEqual(len(summary["state"]["stage_b_review_results"]), 1)

        # 2. PBI-052 で追加・変更した全成果物に Q-09 違反（ホスト絶対パス・ハングル文字）が存在しないことを検証します
        target_files = [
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
            "docs/04_test/01_test_specification.md",
            "docs/04_test/02_test_report.md",
            "docs/05_traceability/01_traceability_matrix.md",
            "gui/app.js",
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/autonomous_gui_server.py",
            "tests/test_autonomous_dev_system.py",
            "tests/test_independent_review_gate.py",
            "tests/test_stage_b_final_review_gate.py",
        ]
        # ホスト絶対パス検出用正規表現を定義します
        abs_path_re = re.compile(r"(?:[A-Za-z]:\\Users\\(?!path\\\b)[^\s`'\"]+|[A-Za-z]:\\home\\[^\s`'\"]+|/(?:Users|home)/(?!\.\.\.)[^\s`'\"]+)")
        # ハングル文字検出用正規表現を定義します
        hangul_re = re.compile(r"[\uAC00-\uD7A3]")
        # 全対象ファイルを検査します
        for rel in target_files:
            # 対象ファイルパスを構築します
            fp = REPO_ROOT / rel
            # ファイルの存在を検証します
            self.assertTrue(fp.is_file(), f"対象ファイルが存在しません: {rel}")
            # 本文を読み込みます
            content = fp.read_text(encoding="utf-8")
            # ホスト固有絶対パス非混入を検証します
            self.assertIsNone(abs_path_re.search(content), f"ホスト絶対パスが混入しています: {rel}")
            # ハングル文字非混入を検証します
            self.assertIsNone(hangul_re.search(content), f"ハングル文字が混入しています: {rel}")


# 直接実行された場合は unittest を起動します
if __name__ == "__main__":
    # テストスイートを実行します
    unittest.main()
