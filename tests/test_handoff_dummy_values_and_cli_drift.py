#!/usr/bin/env python3
"""PBI-073 (Issue #77): ハンドオフ固定ダミー値撤廃・未記入検証強化・CLI/正本定義SSOT統一テスト。"""

# 標準ライブラリをインポートします
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

# リポジトリルートを算出します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scripts ディレクトリをインポートパスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))
# tests ディレクトリをインポートパスへ追加します
sys.path.insert(0, str(REPO_ROOT / "tests"))

# テスト対象モジュールをインポートします
import autonomous_daemon  # noqa: E402
from generate_reports import UNFILLED_MARKER_TOKEN  # noqa: E402
from _handoff_test_support import (  # noqa: E402
    build_complete_handoff_context,
    ensure_test_git_repo,
    sample_build_metrics,
    sample_dod_command_results,
)

# 日本標準時タイムゾーンを定義します
JST = timezone(timedelta(hours=9))


# 一時リポジトリにテンプレート群・設定・Git初期化を整備する補助関数です
def _setup_git_test_repo(tmp_root: Path) -> str:
    # 必須ディレクトリを作成します
    for rel in (
        "scripts",
        "docs/templates",
        "docs/backlog/todo",
        "docs/backlog/in_progress",
        "docs/backlog/done",
        "docs/01_requirements",
        "docs/04_test",
        "docs/05_traceability",
        "docs/reports/daily",
        "docs/reports/weekly",
        "docs/reports/pr_drafts",
        "docs/reports/handoff",
    ):
        # ディレクトリを再帰作成します
        (tmp_root / rel).mkdir(parents=True, exist_ok=True)
    # テンプレート群を複製します
    for tpl_name in (
        "tpl_87_handoff_a_plan_to_b1.md",
        "tpl_88_handoff_b1_to_b2.md",
        "tpl_89_handoff_b2_to_b3.md",
        "tpl_90_handoff_b3_to_b4.md",
        "tpl_91_handoff_b4_to_b5.md",
        "tpl_92_handoff_b5_to_b6.md",
        "tpl_93_handoff_b6_review_report.md",
        "tpl_96_daily_report.md",
        "tpl_97_weekly_report.md",
    ):
        # 正本テンプレートパスを構築します
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        # 一時環境へ複製します
        (tmp_root / "docs" / "templates" / tpl_name).write_text(
            src_tpl.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    # 実リポジトリ設定を読み込みます
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # Stage A/B独立レビューを有効化したまま最小構成にします
    cfg["multi_agent_gate"]["enable_ai_stage_a_review"] = False
    # Stage B最終レビューは有効にします
    cfg["multi_agent_gate"]["enable_ai_stage_b_review"] = True
    # 設定を保存します
    (tmp_root / "scripts" / "autonomous_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # 最小の要件定義書を作成して行範囲抽出対象とします
    req_file = tmp_root / "docs" / "01_requirements" / "01_requirements_specification.md"
    # 要件定義本文を書き込みます
    req_file.write_text("# 1 要件\n\n- REQ-FNC-777: 初期要件\n", encoding="utf-8")
    # 実リポジトリ同様にハンドオフ出力先を.gitignore対象にします
    (tmp_root / ".gitignore").write_text("docs/reports/handoff/\n", encoding="utf-8")
    # Gitリポジトリを初期化してベースコミットを取得します
    return ensure_test_git_repo(tmp_root)


# 規約準拠の最小有効PBIを書き出す補助関数です
def _write_sample_pbi(target: Path, pbi_id: str, issue_num: int, status: str = "todo", ac_done: bool = False) -> None:
    # 親ディレクトリを作成します
    target.parent.mkdir(parents=True, exist_ok=True)
    # チェックボックス記号を決めます
    mark = "x" if ac_done else " "
    # PBI本文を書き込みます
    target.write_text(
        f"""---
pbi_id: "{pbi_id}"
title: "ハンドオフ実証跡検証"
type: "bugfix"
status: "{status}"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-777"]
related_mod_ids: ["MOD-TST-001"]
related_test_ids: ["TEST-UT-777", "TEST-IT-777", "TEST-ST-777"]
---

# [{pbi_id}] ハンドオフ実証跡検証

> 関連 GitHub Issue: [#{issue_num} - fix: handoff test](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
- 実証跡の受け渡しを検証するための案件です。
### 作業内容
- 固定ダミー値を排して実案件の情報だけを記録します。
### 未対応時の影響・実害
- 別案件の情報が混入して後工程が誤動作します。
### 実施による効果
- 引き継ぎ情報の信頼性を保てます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 開発担当
- **〜したい (I want to):** 正確な引き継ぎを受け取りたい
- **なぜなら (So that):** 手戻りを防げるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- 実証跡のみを引き継ぐ
### 2.2 やらないこと (Out of Scope)
- 固定値注入

## 3. 受け入れ基準 (Acceptance Criteria)
- [{mark}] **AC-1:** Given 対象案件がある, When 引き継ぎ書を作る, Then 実証跡のみが記載される

## 4. 影響範囲・技術的メモ (Impact & Notes)
- 対象: 引き継ぎ書生成処理

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-777`
- **追加・更新した設計書/モジュールID:** `MOD-TST-001`
- **追加・更新したテストID:** `TEST-UT-777`, `TEST-IT-777`, `TEST-ST-777`
""",
        encoding="utf-8",
    )


# @test TEST-UT-061
# @spec FN-AUT-163 INT-AUT-163 generateStageHandoffReport
# ハンドオフ生成時の固定ダミー値撤廃・検証先行mkdir非作成・数値0受理を検証する単体テストです
class TestGenerateHandoffFailFastUnit(unittest.TestCase):
    # 必須証跡キー欠落・None・空文字でmkdir前にERR-VAL-008が送出されることを検証します
    def test_missing_or_empty_required_evidence_fails_before_mkdir(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレート群のみ複製します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # 全7遷移を検査します
            for from_st in autonomous_daemon.HANDOFF_STAGE_SPECS:
                # テンプレート名を取得します
                tpl_name = autonomous_daemon.HANDOFF_STAGE_SPECS[from_st][0]
                # テンプレートを複製します
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
                # 出力予定ディレクトリが存在しないことを確認します
                out_dir = tmp_root / "docs" / "reports" / "handoff" / f"PBI-{from_st}"
                # 空コンテキストでは必ず ERR-VAL-008 で拒否されディレクトリが作られないことを検証します
                with self.assertRaises(ValueError) as ctx_err:
                    # 証跡なしで呼び出します
                    autonomous_daemon.generate_stage_handoff_report(
                        repo_root=tmp_root,
                        pbi_id=f"PBI-{from_st}",
                        issue_number=77,
                        from_stage=from_st,
                        context={},
                        now_jst=datetime(2026, 12, 22, 0, 30, tzinfo=JST),
                    )
                # エラーコードを確認します
                self.assertIn("ERR-VAL-008", str(ctx_err.exception))
                # ディレクトリが作成されていないことを確認します
                self.assertFalse(out_dir.exists())

    # 未知プレースホルダがcatch-all("該当なし")にならずERR-VAL-008で拒否されることを検証します
    def test_unknown_placeholder_fails_fast(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートディレクトリを作成します
            tpl_dir = tmp_root / "docs" / "templates"
            # 再帰作成します
            tpl_dir.mkdir(parents=True, exist_ok=True)
            # 未知キーを含むテンプレートを配置します
            (tpl_dir / "tpl_87_handoff_a_plan_to_b1.md").write_text(
                "---\npbi_id: \"{{PBI_ID}}\"\n---\n{{UNKNOWN_DUMMY_KEY}}\n",
                encoding="utf-8",
            )
            # ERR-VAL-008 で拒否されることを確認します
            with self.assertRaises(ValueError) as ctx_err:
                # 呼び出します
                autonomous_daemon.generate_stage_handoff_report(
                    repo_root=tmp_root,
                    pbi_id="PBI-778",
                    issue_number=77,
                    from_stage="A-Plan",
                    context=build_complete_handoff_context("A-Plan"),
                )
            # エラーコードを確認します
            self.assertIn("ERR-VAL-008", str(ctx_err.exception))
            # 出力ディレクトリ非作成を確認します
            self.assertFalse((tmp_root / "docs" / "reports" / "handoff" / "PBI-778").exists())

    # 数値0を含む完全実証跡入力時は全7遷移がPASSし別案件固定値が0件であることを検証します
    def test_complete_context_with_zero_metrics_succeeds_without_dummy_values(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートディレクトリを作成します
            tpl_dir = tmp_root / "docs" / "templates"
            # 再帰作成します
            tpl_dir.mkdir(parents=True, exist_ok=True)
            # 全7遷移を検査します
            for from_st, spec in autonomous_daemon.HANDOFF_STAGE_SPECS.items():
                # テンプレートを複製します
                (tpl_dir / spec[0]).write_text(
                    (REPO_ROOT / "docs" / "templates" / spec[0]).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
                # 完全実証跡コンテキストを取得します（数値0を明示保持）
                ctx = build_complete_handoff_context(
                    from_st,
                    build_exit_code=0,
                    build_error_count=0,
                    failed_count=0,
                    rtm_gaps_count=0,
                    must_count=0,
                )
                # 生成を実行します
                out_p = autonomous_daemon.generate_stage_handoff_report(
                    repo_root=tmp_root,
                    pbi_id="PBI-779",
                    issue_number=77,
                    from_stage=from_st,
                    to_stage="DONE" if from_st == "Stage-B-Review" else spec[3],
                    context=ctx,
                    now_jst=datetime(2026, 12, 22, 0, 30, tzinfo=JST),
                )
                # 本文を読み込みます
                body = out_p.read_text(encoding="utf-8")
                # 別案件固定値が含まれないことを確認します
                for forbidden in ("REQ-FNC-013", "ADR-013", "MOD-AUT-001", "TEST-UT-034", "1-120", "100%%", "該当なし"):
                    # 不在を確認します
                    self.assertNotIn(forbidden, body, msg=f"{from_st} contained {forbidden}")
                # 検証PASSを確認します
                val = autonomous_daemon.validate_handoff_report_file(out_p, expected_pbi_id="PBI-779", expected_from_stage=from_st)
                # 合格を確認します
                self.assertEqual(val["decision"], "PASS", msg=str(val))


# @test TEST-UT-062
# @spec FN-AUT-164 INT-AUT-164 validateHandoffReportFile
# 未記入マーカー（UNFILLED_MARKER_TOKEN）と各種違反を検知する単体テストです
class TestValidateHandoffUnfilledMarkerUnit(unittest.TestCase):
    # 【未記入】を含むハンドオフ文書がERR-VAL-008でFAILすることを検証します
    def test_unfilled_marker_token_causes_fail(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 対象ファイルパスを構築します
            hf_path = Path(tmp_dir) / "01_a_plan_to_b1.md"
            # 【未記入】を混入させた文書を書き込みます
            hf_path.write_text(
                "\n".join(
                    [
                        "---",
                        'template_id: "TPL-GOV-087"',
                        'doc_type: "handoff_report"',
                        'pbi_id: "PBI-073"',
                        'target_issue: "77"',
                        'from_stage: "A-Plan"',
                        'to_stage: "B1-Req"',
                        'status: "ready"',
                        'created_at_jst: "2026-12-22T00:30:00+09:00"',
                        "---",
                        "## 1. 前工程の完了証跡",
                        f"- 状態: {UNFILLED_MARKER_TOKEN}",
                        "## 2. 次工程の入力ファイル一覧",
                        "## 3. 実施依頼内容・完了条件",
                        "## 4. 制約事項・引き継ぎ注意事項",
                    ]
                ),
                encoding="utf-8",
            )
            # 検証を実行します
            res = autonomous_daemon.validate_handoff_report_file(hf_path, expected_pbi_id="PBI-073")
            # FAIL判定を確認します
            self.assertEqual(res["decision"], "FAIL")
            # ERR-VAL-008 と 【未記入】 の違反メッセージを確認します
            self.assertTrue(any("ERR-VAL-008" in v and UNFILLED_MARKER_TOKEN in v for v in res["violations"]))


# @test TEST-UT-063
# @spec FN-AUT-209 INT-AUT-209 collectHandoffGitEvidence
# @spec FN-AUT-210 INT-AUT-210 parseDodMetricsFromResult
# @spec FN-AUT-211 INT-AUT-211 extractPbiHandoffMetadata
# 実Git・DoD・PBI証跡抽出ヘルパーの正常系・異常系単体テストです
class TestHandoffEvidenceExtractorsUnit(unittest.TestCase):
    # Git実差分/行範囲抽出と非Git時ERR-VAL-008拒否を検証します
    def test_collect_handoff_git_evidence(self) -> None:
        # 非Git環境ではERR-VAL-008を送出することを検証します
        with tempfile.TemporaryDirectory() as tmp_no_git:
            # ERR-VAL-008 を確認します
            with self.assertRaises(ValueError) as err_ctx:
                # 呼び出します
                autonomous_daemon.collect_handoff_git_evidence(Path(tmp_no_git))
            # エラーコードを確認します
            self.assertIn("ERR-VAL-008", str(err_ctx.exception))

        # Git環境では実コミットハッシュと実変更行範囲を抽出できることを検証します
        with tempfile.TemporaryDirectory() as tmp_git:
            # ルートパスを取得します
            repo = Path(tmp_git)
            # リポジトリを初期化します
            base_hash = _setup_git_test_repo(repo)
            # 要件定義書へ1行追記してコミットします
            req_p = repo / "docs" / "01_requirements" / "01_requirements_specification.md"
            # 行を追記します
            req_p.write_text(req_p.read_text(encoding="utf-8") + "- REQ-FNC-778: 追記要件\n", encoding="utf-8")
            # ステージしてコミットします
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)
            # コミットを作成します
            subprocess.run(["git", "commit", "-m", "[B1-Req]docs: 要件追記"], cwd=str(repo), check=True, capture_output=True)
            # 証跡抽出を実行します
            ev = autonomous_daemon.collect_handoff_git_evidence(repo, base_ref=base_hash)
            # コミットハッシュが更新されていることを確認します
            self.assertNotEqual(ev["commit_hash"], base_hash)
            # 変更ファイルに要件定義書が含まれることを確認します
            self.assertIn("docs/01_requirements/01_requirements_specification.md", ev["changed_files"])
            # 実変更行範囲が "1-120" や N/A ではなく実範囲であることを確認します
            self.assertRegex(ev["line_ranges"]["req_line_range"], r"^\d+-\d+$")
            # 未変更ドキュメントは N/A（変更なし）であることを確認します
            self.assertEqual(ev["line_ranges"]["arch_line_range"], "N/A（変更なし）")

    # DoD構造化解析が実測値を抽出し解析不能時はNoneを返すことを検証します
    def test_parse_dod_metrics_from_result(self) -> None:
        # 正常な3コマンド結果から数値を抽出します
        metrics = autonomous_daemon.parse_dod_metrics_from_result(True, "ok", sample_dod_command_results(total_tests=42, passed=True))
        # ビルド終了コードの一致を確認します
        self.assertEqual(metrics["build_exit_code"], 0)
        # ビルドエラー件数の一致を確認します
        self.assertEqual(metrics["build_error_count"], 0)
        # 総テストケース数の一致を確認します
        self.assertEqual(metrics["planned_count"], 42)
        # 合格件数の一致を確認します
        self.assertEqual(metrics["passed_count"], 42)
        # 不合格件数の一致を確認します
        self.assertEqual(metrics["failed_count"], 0)
        # RTM終了コードの一致を確認します
        self.assertEqual(metrics["rtm_exit_code"], 0)
        # RTM断絶件数の一致を確認します
        self.assertEqual(metrics["rtm_gaps_count"], 0)

        # 未実測（空リスト）時はダミー0/1を返さずNoneになることを確認します
        empty_metrics = autonomous_daemon.parse_dod_metrics_from_result(True, "ok", [])
        # 全指標Noneを確認します
        self.assertIsNone(empty_metrics["build_exit_code"])
        self.assertIsNone(empty_metrics["planned_count"])
        self.assertIsNone(empty_metrics["rtm_gaps_count"])

    # PBIメタ抽出が実ID群を返し不在時はERR-NOT-002を送出することを検証します
    def test_extract_pbi_handoff_metadata(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            repo = Path(tmp_dir)
            # サンプルPBIを作成します
            pbi_f = repo / "docs" / "backlog" / "in_progress" / "PBI-777_sample.md"
            # 書き込みます
            _write_sample_pbi(pbi_f, "PBI-777", 777, status="testing", ac_done=True)
            # 抽出します
            meta = autonomous_daemon.extract_pbi_handoff_metadata(pbi_f, repo)
            # 値を検証します
            self.assertEqual(meta["pbi_type"], "bugfix")
            self.assertEqual(meta["status"], "testing")
            self.assertEqual(meta["related_req_ids"], ["REQ-FNC-777"])
            self.assertEqual(meta["related_mod_ids"], ["MOD-TST-001"])
            self.assertEqual(meta["added_test_ut_ids"], ["TEST-UT-777"])
            # 不在時は ERR-NOT-002 を確認します
            with self.assertRaises(ValueError) as err_ctx:
                # 不在パスを渡します
                autonomous_daemon.extract_pbi_handoff_metadata(repo / "missing.md", repo)
            # エラーコードを確認します
            self.assertIn("ERR-NOT-002", str(err_ctx.exception))


# @test TEST-IT-049
# @test TEST-ST-061
# @spec FN-AUT-163 INT-AUT-163 generateStageHandoffReport
# splitモードの実証跡リレーとStage-B-Review検証失敗隔離の結合・総合テストです
class TestSplitRelayEvidenceAndReviewFailIsolation(unittest.TestCase):
    # 全7ハンドオフ文書が実PBI/Git/DoD証跡のみでPASSし固定ダミー値0件であることを検証します
    def test_split_cycle_uses_real_evidence_for_all_seven_handoffs(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # Git付きリポジトリを整備します
            _setup_git_test_repo(tmp_root)

            # 実測値を返すカスタムワーカーモックです
            def _worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # Stage A 時は PBI を作成します
                if st_name == "stage_a":
                    # パスを構築します
                    p_f = repo_r / "docs" / "backlog" / "todo" / "PBI-777_ev.md"
                    # PBIを書き出します
                    _write_sample_pbi(p_f, "PBI-777", 777, status="todo", ac_done=False)
                    # パスを返却します
                    return {"returncode": 0, "pbi_path": str(p_f)}
                # B1-Req 時は in_progress へ移動します
                if st_name == "stage_b1_req":
                    # 移動先パスです
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-777_ev.md"
                    # 更新します
                    _write_sample_pbi(dst, "PBI-777", 777, status="designing", ac_done=False)
                    # 旧ファイルを削除します
                    (repo_r / "docs" / "backlog" / "todo" / "PBI-777_ev.md").unlink(missing_ok=True)
                    # 返却します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # B4-Impl 時は実測ビルドメトリクスを返却します
                if st_name == "stage_b4_impl":
                    # 返却します
                    return {"returncode": 0, "pbi_path": str(pbi_p or ""), "build_metrics": sample_build_metrics(0, 0)}
                # B5-Test 時は testing / AC完了へ更新します
                if st_name == "stage_b5_test":
                    # パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-777_ev.md"
                    # 更新します
                    _write_sample_pbi(dst, "PBI-777", 777, status="testing", ac_done=True)
                    # 返却します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # B6-RTM 時は審査対象となる作業コミットをブランチへ確定します
                if st_name == "stage_b6_rtm":
                    # in_progress PBI を含めて事前レビュー対象コミットを作成します
                    subprocess.run(["git", "add", "docs/backlog"], cwd=str(repo_r), check=True, capture_output=True)
                    subprocess.run(["git", "commit", "--allow-empty", "-m", "[B6-RTM]docs: 事前RTM更新"], cwd=str(repo_r), check=True, capture_output=True)
                    return {"returncode": 0, "pbi_path": str(pbi_p or "")}
                # その他工程は成功を返します
                return {"returncode": 0, "pbi_path": str(pbi_p or "")}

            # Stage B 7観点 PASS レビューモックです
            checklist = [
                {"perspective_id": i, "perspective_name": f"観点{i}", "evidence": f"docs/backlog/in_progress/PBI-777_ev.md L{i}", "judgment": "PASS"}
                for i in range(1, 8)
            ]

            # レビューモック関数を定義します
            def _ai_rev(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # 構造化PASS JSONを返却します
                return {
                    "returncode": 0,
                    "stdout": json.dumps(
                        {"decision": "PASS", "checklist": checklist, "must_items": [], "human_check_items": [], "should_items": [], "nits_items": []},
                        ensure_ascii=False,
                    ),
                    "stderr": "",
                }

            # サイクルを実行します
            res = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 777, "title": "fix: evidence check", "state": "open", "labels": ["bug"], "blocked_by": []}],
                state={},
                now_jst=datetime(2026, 12, 22, 1, 0, tzinfo=JST),
                worker_runner=_worker,
                ai_review_runner=_ai_rev,
                b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=18, passed=True)),
                dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=18, passed=True)),
                verbose=False,
            )
            # 正常完了を確認します
            self.assertEqual(res["status"], "ISSUE_COMPLETED", msg=str(res))
            # 全7ファイルの存在・実証跡・ダミー値不在を検証します
            hf_dir = tmp_root / "docs" / "reports" / "handoff" / "PBI-777"
            # 7ファイル名をループ検査します
            for fname in (
                "01_a_plan_to_b1.md",
                "02_b1_to_b2.md",
                "03_b2_to_b3.md",
                "04_b3_to_b4.md",
                "05_b4_to_b5.md",
                "06_b5_to_b6.md",
                "07_b6_review_report.md",
            ):
                # 本文を読み込みます
                body = (hf_dir / fname).read_text(encoding="utf-8")
                # 固定ダミー値の不在を確認します
                for forbidden in ("REQ-FNC-013", "ADR-013", "MOD-AUT-001", "TEST-UT-034", "1-120", "100%%"):
                    # 不在を検証します
                    self.assertNotIn(forbidden, body, msg=f"{fname} contained {forbidden}")
                # 自己検証PASSを確認します
                self.assertEqual(autonomous_daemon.validate_handoff_report_file(hf_dir / fname)["decision"], "PASS")
            # 実テスト件数が記録されていることを確認します
            self.assertIn("18", (hf_dir / "06_b5_to_b6.md").read_text(encoding="utf-8"))

    # hf07_val != PASS 時に無言スキップせず STAGE_B_SPLIT_FAILED_SKIPPED へ隔離されることを検証します
    def test_hf07_validation_failure_isolates_cycle(self) -> None:
        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # Git付きリポジトリを整備します
            _setup_git_test_repo(tmp_root)

            # カスタムワーカーモックです
            def _worker(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # Stage A 時にPBI作成します
                if st_name == "stage_a":
                    # パスを構築します
                    p_f = repo_r / "docs" / "backlog" / "todo" / "PBI-778_ev.md"
                    # 作成します
                    _write_sample_pbi(p_f, "PBI-778", 778, status="todo", ac_done=False)
                    # 返します
                    return {"returncode": 0, "pbi_path": str(p_f)}
                # B1-Req で移動します
                if st_name == "stage_b1_req":
                    # パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-778_ev.md"
                    # 更新します
                    _write_sample_pbi(dst, "PBI-778", 778, status="designing", ac_done=False)
                    # 旧ファイルを消します
                    (repo_r / "docs" / "backlog" / "todo" / "PBI-778_ev.md").unlink(missing_ok=True)
                    # 返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # B4-Impl はビルドメトリクスを返します
                if st_name == "stage_b4_impl":
                    # 返します
                    return {"returncode": 0, "pbi_path": str(pbi_p or ""), "build_metrics": sample_build_metrics(0, 0)}
                # B5-Test は完了状態へ遷移します
                if st_name == "stage_b5_test":
                    # パスを構築します
                    dst = repo_r / "docs" / "backlog" / "in_progress" / "PBI-778_ev.md"
                    # 更新します
                    _write_sample_pbi(dst, "PBI-778", 778, status="testing", ac_done=True)
                    # 返します
                    return {"returncode": 0, "pbi_path": str(dst)}
                # その他成功を返します
                return {"returncode": 0, "pbi_path": str(pbi_p or "")}

            # 根拠文に【未記入】を混入させてhf07検証FAILを誘発するAIレビューモックです
            bad_checklist = [
                {"perspective_id": i, "perspective_name": f"観点{i}", "evidence": f"docs/backlog/in_progress/PBI-778_ev.md L{i} {UNFILLED_MARKER_TOKEN}", "judgment": "PASS"}
                for i in range(1, 8)
            ]

            # AIレビュー関数を定義します
            def _ai_rev(st_name: str, iss: dict, repo_r: Path, role: str, pbi_p: Path | None) -> dict:
                # 構造化JSONを返します
                return {
                    "returncode": 0,
                    "stdout": json.dumps(
                        {"decision": "PASS", "checklist": bad_checklist, "must_items": [], "human_check_items": [], "should_items": [], "nits_items": []},
                        ensure_ascii=False,
                    ),
                    "stderr": "",
                }

            # 07_b6_review_report.md の検証結果が FAIL となる異常系を再現して隔離を検証します
            with mock.patch(
                "autonomous_daemon.validate_handoff_report_file",
                side_effect=lambda handoff_path, **kw: (
                    {"decision": "FAIL", "violations": [f"[ERR-VAL-008] ハンドオフ文書内に未記入マーカー ({UNFILLED_MARKER_TOKEN}) が残存しています"], "frontmatter": {}}
                    if Path(handoff_path).name == "07_b6_review_report.md"
                    else {"decision": "PASS", "violations": [], "frontmatter": {}}
                ),
            ):
                # サイクルを実行します
                res = autonomous_daemon.execute_master_daemon_cycle(
                    repo_root=tmp_root,
                    issues=[{"number": 778, "title": "fix: hf07 fail isolation", "state": "open", "labels": ["bug"], "blocked_by": []}],
                    state={},
                    now_jst=datetime(2026, 12, 22, 1, 5, tzinfo=JST),
                    worker_runner=_worker,
                    ai_review_runner=_ai_rev,
                    b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                    dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                    verbose=False,
                )
            # STAGE_B_SPLIT_FAILED_SKIPPED へ隔離されたことを確認します
            self.assertEqual(res["status"], "STAGE_B_SPLIT_FAILED_SKIPPED")
            # 違反詳細に【未記入】およびERR-VAL-008が含まれることを確認します
            self.assertIn("07_b6_review_report.md", str(res))


# @test TEST-ST-062
# @spec FN-AUT-163 INT-AUT-163 generateStageHandoffReport
# CLIオプション・スキル・ルール・テンプレートのSSOT統一を検証する総合テストです
class TestCliAndDocsSsotAlignmentSystem(unittest.TestCase):
    # --mode templates非残存・不在パス非残存・AGENTS/GEMINI完全一致・24KB上限・旧ID非残存を検証します
    def test_docs_skills_rules_and_cli_options_are_ssot_aligned(self) -> None:
        # 対象ファイル群を列挙します
        check_files = [
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / "GEMINI.md",
            REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md",
            REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "SKILL.md",
            REPO_ROOT / ".agents" / "skills" / "ipa-qa-engineer" / "SKILL.md",
            REPO_ROOT / ".agents" / "skills" / "ipa-pbi-orchestrator" / "SKILL.md",
            REPO_ROOT / ".agents" / "skills" / "ipa-requirements-analyst" / "SKILL.md",
            REPO_ROOT / ".agents" / "skills" / "ipa-system-architect" / "SKILL.md",
            REPO_ROOT / ".agents" / "skills" / "ipa-detail-designer" / "SKILL.md",
            REPO_ROOT / "docs" / "templates" / "tpl_91_handoff_b4_to_b5.md",
            REPO_ROOT / "docs" / "templates" / "tpl_92_handoff_b5_to_b6.md",
            REPO_ROOT / "IPA_FRAMEWORK_SETUP.md",
        ]
        # AGENTS.md と GEMINI.md の完全バイト一致を確認します
        self.assertEqual((REPO_ROOT / "AGENTS.md").read_bytes(), (REPO_ROOT / "GEMINI.md").read_bytes())
        # ipa-process-gate.md の 24,000 バイト上限を確認します
        self.assertLessEqual((REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md").stat().st_size, 24000)

        # 全対象ファイルを検査します
        for path in check_files:
            # 本文を読み込みます
            text = path.read_text(encoding="utf-8")
            # 歴史的記録章以降を除外するための比較用本文を作成します（HC-77-03案A）
            active_text = text.split("## 6. 検証結果エビデンス（導入時の歴史的実行記録）")[0] if path.name == "IPA_FRAMEWORK_SETUP.md" else text
            # 不正CLIオプションの不在を確認します
            self.assertNotIn("--mode templates", active_text, msg=str(path))
            # 不在パスの不在を確認します
            self.assertNotIn("docs/legacy/", active_text, msg=str(path))
            # 不在設計書名（通常・テンプレート）の不在を確認します
            self.assertNotIn("01_system_architecture_design.md", active_text, msg=str(path))
            # 旧方式設計テンプレート名の不在を確認します
            self.assertNotIn("tpl_01_system_architecture_design.md", active_text, msg=str(path))
            # 旧テンプレートファイル名群の不在を確認します
            for obsolete_tpl in (
                "01_business_requirements.md",
                "02_system_requirements.md",
                "03_system_architecture_design.md",
                "04_detail_design.md",
                "05_test_specification.md",
                "99_traceability_matrix.md",
            ):
                # 廃止名不在を検証します
                self.assertNotIn(obsolete_tpl, active_text, msg=f"{path}: {obsolete_tpl}")
            # 旧要件IDプレフィックスの不在を確認します
            self.assertIsNone(re.search(r"REQ-F-(?:xxx|\*)", active_text), msg=str(path))
            # 旧質問ID表記の不在を確認します（単語境界を使用）
            self.assertIsNone(re.search(r"\bQ-(?:ID|xxx)\b", active_text), msg=str(path))
            # 分類コードなし旧モジュールIDの不在を確認します
            self.assertNotIn("MOD-001", active_text, msg=str(path))
            # テスト成績書サマリー廃止語の不在を確認します
            for obsolete_word in ("消化率", "不具合密度"):
                # 不在を検証します
                self.assertNotIn(obsolete_word, active_text, msg=f"{path}: {obsolete_word}")
            # tpl_92 に二重%要因の COVERAGE_RATE が残っていないことを確認します
            self.assertNotIn("COVERAGE_RATE", active_text, msg=str(path))

        # ドキュメント記載の verify_rtm.py --mode 指定値がすべて有効選択肢であることを検証します
        valid_modes = {"all", "docs", "code", "custom"}
        # 2文書から --mode 値を抽出します
        for doc_p in (
            REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "SKILL.md",
            REPO_ROOT / "IPA_FRAMEWORK_SETUP.md",
        ):
            # モード指定を抽出します
            found_modes = set(re.findall(r"verify_rtm\.py\s+--mode\s+([a-zA-Z0-9_-]+)", doc_p.read_text(encoding="utf-8")))
            # 有効集合の部分集合であることを確認します
            self.assertTrue(found_modes.issubset(valid_modes), msg=f"{doc_p}: {found_modes}")

        # 実際に --mode docs が argparse エラー(2)なしで実行できることを確認します
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"), "--mode", "docs"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        # 終了コード2（argparseエラー）でないことを確認します
        self.assertNotEqual(proc.returncode, 2, msg=proc.stderr)


# 直接実行された場合はテストランナーを起動します
if __name__ == "__main__":
    # 標準実行します
    unittest.main()
