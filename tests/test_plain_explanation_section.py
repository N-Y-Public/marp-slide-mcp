#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""5種ドキュメント（PBI・PR・Issue完了コメント・日報・週報）平易「解説」章の単体・結合・総合テスト (TEST-UT-027 / TEST-IT-023 / TEST-ST-035)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_plain_explanation_section -v
"""

# 標準ライブラリをインポートします
import importlib.util
# JSON解析モジュールをインポートします
import json
# 正規表現モジュールをインポートします
import re
# 標準出力キャプチャ用モジュールをインポートします
import io
# コンテキストマネージャ補助モジュールをインポートします
from contextlib import redirect_stdout
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ作成モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# パス操作クラスをインポートします
from pathlib import Path

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 自律開発オーケストレーターモジュールをインポートします
import autonomous_dev_loop  # noqa: E402
# デーモンモジュールをインポートします
import autonomous_daemon  # noqa: E402
# 日報・週報生成モジュールをインポートします
import generate_reports  # noqa: E402

# RTM検証スクリプトのパスを定義します
RTM_SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"
# RTM検証モジュール仕様を作成します
RTM_SPEC = importlib.util.spec_from_file_location("verify_rtm_exp_test", RTM_SCRIPT_PATH)
# RTM検証モジュールオブジェクトを生成します
RTM_MODULE = importlib.util.module_from_spec(RTM_SPEC)
# RTM検証モジュールを読み込みます
RTM_SPEC.loader.exec_module(RTM_MODULE)


# テスト用の平易な「解説」章テキストを生成する補助関数です
def _build_plain_explanation(heading: str = "## 0. 解説") -> str:
    # 4項目を含む平易な解説章を返却します
    return (
        f"{heading}\n"
        "> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する。\n\n"
        "### 背景\n"
        "Issue #48 および PBI-050 に基づき、管理職が変更内容を即座に把握できる案内を整える必要がある。\n\n"
        "### 作業内容\n"
        "対象文書に平易な解説欄を設け、記述漏れや難解な表現を自動点検で防ぐ。\n\n"
        "### 未対応時の影響・実害\n"
        "承認判断に時間がかかり、保守担当者の確認負担が増大する。\n\n"
        "### 実施による効果\n"
        "管理職が専門詳細を追わずに承認可否を判断でき、文書品質を均一に保てる。\n"
    )


# テスト用の規約準拠PBIテキストを生成する補助関数です
def _build_valid_pbi_text(pbi_id: str = "PBI-050", issue_num: int = 48, explanation_block: str = "") -> str:
    # 解説ブロックが未指定の場合は標準の平易解説章を使用します
    exp = explanation_block if explanation_block is not None else _build_plain_explanation("## 0. 解説")
    # PBI全体のMarkdownテキストを返却します
    return (
        f"---\n"
        f'pbi_id: "{pbi_id}"\n'
        f'title: "テスト用PBI"\n'
        f'type: "enhancement"\n'
        f'status: "todo"\n'
        f'priority: "high"\n'
        f"related_issue_numbers: [{issue_num}]\n"
        f'related_req_ids: ["REQ-FNC-009"]\n'
        f'related_mod_ids: ["MOD-DOC-001"]\n'
        f"related_test_ids: []\n"
        f"---\n\n"
        f"# [{pbi_id}] テスト用PBI\n\n"
        f"> 関連 GitHub Issue: [#{issue_num} - テスト](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})\n\n"
        f"{exp}\n"
        f"## 1. ユーザーストーリー / 背景 (Why & Who)\n"
        f"- **として (As a):** 管理職\n"
        f"- **〜したい (I want to):** 平易な説明を確認したい\n"
        f"- **なぜなら (So that):** 承認判断を迅速に行うため\n\n"
        f"## 2. スコープと仕様概要 (What)\n"
        f"### 2.1 やること (In Scope)\n"
        f"- 解説章を追加する\n\n"
        f"### 2.2 やらないこと (Out of Scope)\n"
        f"- 過去資産の遡及編集\n\n"
        f"## 3. 受け入れ基準 (Acceptance Criteria)\n"
        f"- [ ] **AC-1:** Given 前提条件において, When 検証を実行したとき, Then 合格すること。\n\n"
        f"## 4. 影響範囲・技術的メモ (Impact & Notes)\n"
        f"- 影響範囲なし\n\n"
        f"## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)\n"
        f"- 記録予定\n"
    )


# 5種ドキュメント平易「解説」章の単体・結合・総合テストクラスです
class TestPlainExplanationSection(unittest.TestCase):
    # @test TEST-UT-027 単体テスト: 解説章の正常・欠落・空欄・プレースホルダ・低水準実装詳細・禁止曖昧語・経過措置を検証します
    def test_unit_explanation_validation_and_backlog_grandfathering(self) -> None:
        # 1. 適合PBI（管理ID Issue #48 / PBI-050 許容を含む）は違反0件となることを確認します
        ok_pbi = _build_valid_pbi_text(explanation_block=_build_plain_explanation("## 0. 解説"))
        # 検査を実行します
        ok_errs = autonomous_dev_loop.validate_plain_explanation_section(ok_pbi, doc_type="pbi", is_template=False)
        # 違反0件を検証します
        self.assertEqual(ok_errs, [])

        # 2. 解説章自体が欠落している場合は [EXP-SEC-MISSING] が返却されることを確認します
        missing_sec = _build_valid_pbi_text(explanation_block="")
        # 検査を実行します
        sec_errs = autonomous_dev_loop.validate_plain_explanation_section(missing_sec, doc_type="pbi", is_template=False)
        # [EXP-SEC-MISSING] 検出を検証します
        self.assertTrue(any("[EXP-SEC-MISSING]" in e for e in sec_errs), sec_errs)

        # 3. 必須4項目のうち1つが欠落している場合は [EXP-ITEM-MISSING] が返却されることを確認します
        missing_item = _build_plain_explanation("## 0. 解説").replace("### 未対応時の影響・実害\n承認判断に時間がかかり、保守担当者の確認負担が増大する。\n\n", "")
        # 検査を実行します
        item_errs = autonomous_dev_loop.validate_plain_explanation_section(missing_item, doc_type="pbi", is_template=False)
        # [EXP-ITEM-MISSING] 検出を検証します
        self.assertTrue(any("[EXP-ITEM-MISSING]" in e for e in item_errs), item_errs)

        # 4. 項目内容が空欄の場合は [EXP-ITEM-EMPTY] が返却されることを確認します
        empty_item = _build_plain_explanation("## 0. 解説").replace("承認判断に時間がかかり、保守担当者の確認負担が増大する。", "- ")
        # 検査を実行します
        empty_errs = autonomous_dev_loop.validate_plain_explanation_section(empty_item, doc_type="pbi", is_template=False)
        # [EXP-ITEM-EMPTY] 検出を検証します
        self.assertTrue(any("[EXP-ITEM-EMPTY]" in e for e in empty_errs), empty_errs)

        # 5. 未置換プレースホルダが残存している場合は [EXP-PLACEHOLDER] が返却されることを確認します
        placeholder_item = _build_plain_explanation("## 0. 解説").replace("承認判断に時間がかかり、保守担当者の確認負担が増大する。", "【TBD】後で記載する")
        # 検査を実行します
        ph_errs = autonomous_dev_loop.validate_plain_explanation_section(placeholder_item, doc_type="pbi", is_template=False)
        # [EXP-PLACEHOLDER] 検出を検証します
        self.assertTrue(any("[EXP-PLACEHOLDER]" in e for e in ph_errs), ph_errs)

        # 6. 低水準実装詳細（コードブロック・関数呼出・ソースコードパス・実装用語）混入時は [EXP-TOO-TECHNICAL] が返却されることを確認します
        tech_block = (
            "## 0. 解説\n"
            "### 背景\n"
            "```python\nx = 1\n```\n"
            "### 作業内容\n"
            "処理関数 fooBar(x) を修正する。\n"
            "### 未対応時の影響・実害\n"
            "対象ファイル scripts/autonomous_dev_loop.py に問題がある。\n"
            "### 実施による効果\n"
            "関数の引数 と 戻り値 の取り扱いが改善する。\n"
        )
        # 検査を実行します
        tech_errs = autonomous_dev_loop.validate_plain_explanation_section(tech_block, doc_type="pbi", is_template=False)
        # 各低水準パターンが [EXP-TOO-TECHNICAL] として検出されることを検証します
        tech_count = sum(1 for e in tech_errs if "[EXP-TOO-TECHNICAL]" in e)
        # 4種類以上検出されることを確認します
        self.assertGreaterEqual(tech_count, 4, tech_errs)

        # 7. 解説章内に禁止曖昧語が含まれる場合は [EXP-FORBIDDEN-WORD] が返却されることを確認します
        forbidden_block = _build_plain_explanation("## 0. 解説").replace("承認判断に時間がかかり、保守担当者の確認負担が増大する。", "適宜対応が必要となる。")
        # 検査を実行します
        fb_errs = autonomous_dev_loop.validate_plain_explanation_section(forbidden_block, doc_type="pbi", is_template=False)
        # [EXP-FORBIDDEN-WORD] 検出を検証します
        self.assertTrue(any("[EXP-FORBIDDEN-WORD]" in e for e in fb_errs), fb_errs)

        # 8. validate_document_file の未対応doc_type・不在ファイル・review-gate のREJECTを確認します
        bad_type_res = autonomous_dev_loop.validate_document_file(REPO_ROOT / "README.md", doc_type="unknown")
        # ERR-VAL-006 を検証します
        self.assertEqual(bad_type_res["decision"], "FAIL")
        # エラーコードを確認します
        self.assertTrue(any("[ERR-VAL-006]" in v for v in bad_type_res["violations"]))

        # 不在ファイル指定時の ERR-NOT-002 を確認します
        missing_file_res = autonomous_dev_loop.validate_document_file(REPO_ROOT / "no_such_doc_999.md", doc_type="pr")
        # FAIL判定を検証します
        self.assertEqual(missing_file_res["decision"], "FAIL")
        # ERR-NOT-002 を検証します
        self.assertTrue(any("[ERR-NOT-002]" in v for v in missing_file_res["violations"]))

        # 9. 一時バックログ上で done/PBI-049 経過措置免除 vs done/PBI-050・todo/ 厳格検査、および evaluate_stage_a_to_b_gate を検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートを作成します
            tmp_root = Path(tmpdir)
            # バックログディレクトリ群を作成します
            todo_dir = tmp_root / "docs" / "backlog" / "todo"
            in_prog_dir = tmp_root / "docs" / "backlog" / "in_progress"
            done_dir = tmp_root / "docs" / "backlog" / "done"
            # ディレクトリを実作成します
            todo_dir.mkdir(parents=True, exist_ok=True)
            in_prog_dir.mkdir(parents=True, exist_ok=True)
            done_dir.mkdir(parents=True, exist_ok=True)

            # 解説章なしの過去完了PBI（PBI-049）を配置します
            pbi_049_legacy = done_dir / "PBI-049_legacy.md"
            # 解説章なしで書き出します
            pbi_049_legacy.write_text(_build_valid_pbi_text("PBI-049", 44, explanation_block="").replace('status: "todo"', 'status: "done"'), encoding="utf-8")

            # 解説章ありの正当PBI（PBI-050）をtodoへ配置します
            pbi_050_ok = todo_dir / "PBI-050_ok.md"
            # 解説章付きで書き出します
            pbi_050_ok.write_text(_build_valid_pbi_text("PBI-050", 48, explanation_block=_build_plain_explanation("## 0. 解説")), encoding="utf-8")

            # 技術用語混入の違反PBI（PBI-051）をdoneへ配置します
            pbi_051_bad = done_dir / "PBI-051_bad.md"
            # 技術用語混入で書き出します
            pbi_051_bad.write_text(_build_valid_pbi_text("PBI-051", 49, explanation_block=tech_block).replace('status: "todo"', 'status: "done"'), encoding="utf-8")

            # review-gate で正当PBIがPASS、技術用語混入PBIがREJECTになることを検証します
            pass_gate = autonomous_dev_loop.evaluate_stage_a_to_b_gate(pbi_050_ok, "ROLE-PM", "ROLE-ARCH")
            # PASS判定を確認します
            self.assertEqual(pass_gate["decision"], "PASS", pass_gate)
            # 違反PBIのゲート審査を実行します
            rej_gate = autonomous_dev_loop.evaluate_stage_a_to_b_gate(pbi_051_bad, "ROLE-PM", "ROLE-ARCH")
            # REJECT判定を確認します
            self.assertEqual(rej_gate["decision"], "REJECT")
            # [EXP-TOO-TECHNICAL] が含まれることを確認します
            self.assertTrue(any("[EXP-TOO-TECHNICAL]" in v for v in rej_gate["violations"]), rej_gate)

            # HC-78-02 案B（経過措置撤廃）に基づき、PBI-049 も PBI-051 も例外なく検査・検出されることを確認します
            defined_sets = {"reqs": {"REQ-FNC-009"}, "mods": {"MOD-DOC-001"}, "tests": set()}
            # RTMテキストはPBI-049/051を含めて渡します
            rtm_errs, _ = RTM_MODULE.verify_pbi_backlog(tmp_root, "PBI-049 PBI-051", defined_sets)
            # PBI-049 に対する [EXP-SEC-MISSING] が検出されることを確認します
            self.assertTrue(any("PBI-049" in e and "[EXP-SEC-MISSING]" in e for e in rtm_errs), rtm_errs)
            # PBI-051 に対する [EXP-TOO-TECHNICAL] が検出されることを確認します
            self.assertTrue(any("PBI-051" in e and "[EXP-TOO-TECHNICAL]" in e for e in rtm_errs), rtm_errs)

    # @test TEST-IT-023 結合テスト: CLI validate-doc 全5種および日報/週報/PBI/PR/完了コメント自動生成の整合を検証します
    def test_integration_validate_doc_cli_and_generators(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートを設定します
            tmp_root = Path(tmpdir)
            # テンプレート群を一時環境へ複製します
            tpl_dir = tmp_root / "docs" / "templates"
            # テンプレートディレクトリを作成します
            tpl_dir.mkdir(parents=True, exist_ok=True)
            # 必要テンプレートをすべて複製します
            for tpl_name in (
                "tpl_95_issue_completion_comment.md",
                "tpl_96_daily_report.md",
                "tpl_97_weekly_report.md",
                "tpl_98_pbi_template.md",
            ):
                # 実テンプレートをコピーします
                (tpl_dir / tpl_name).write_text((REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"), encoding="utf-8")
            # 設定ファイルもコピーします
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # autonomous_config.json を配置します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )

            # 1. generate_daily_and_weekly_reports で水曜16:00の両レポートを生成します
            rep_res = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-09",
                time_jst="16:00",
                report_mode="both",
            )
            # 日報・週報の双方が生成されたことを確認します
            self.assertEqual(len(rep_res["generated_files"]), 2, rep_res)

            # 生成された日報・週報が validate-doc を通過し、apply_maintainer_feedback で誤抽出0件であることを確認します
            for rel_f in rep_res["generated_files"]:
                # 実ファイルパスを解決します
                abs_f = tmp_root / rel_f
                # 文書種別を判定します
                dtype = "weekly-report" if "weekly" in rel_f else "daily-report"
                # CLI validate-doc で終了コード0を検証します
                buf = io.StringIO()
                # 標準出力を捕捉して実行します
                with redirect_stdout(buf):
                    # validate-doc を呼び出します
                    rc = autonomous_dev_loop.main(["validate-doc", "--doc-type", dtype, "--file", str(abs_f)])
                # 終了コード0を確認します
                self.assertEqual(rc, 0, buf.getvalue())
                # フィードバック解析の誤抽出が0件であることを確認します
                fb = autonomous_dev_loop.apply_maintainer_feedback(abs_f.read_text(encoding="utf-8"))
                # 承認・却下・優先順位すべて空であることを確認します
                self.assertEqual(fb["approved_ids"], [])
                self.assertEqual(fb["rejected_ids"], [])
                self.assertEqual(fb["priority_order"], [])

            # 2. _default_stage_a_drafter / generate_pr_draft_file / generate_issue_completion_comment_file を実行します
            issue_info = {"issue_number": 48, "title": "docs: 平易な解説章を追加", "branch_type": "feat"}
            # Stage A ドラフターでPBIを生成します
            pbi_path = autonomous_daemon._default_stage_a_drafter(tmp_root, issue_info, "PBI-050")
            # 相対パスを算出します
            pbi_rel = pbi_path.relative_to(tmp_root).as_posix()
            # PRドラフトを生成します
            pr_rel = autonomous_daemon.generate_pr_draft_file(tmp_root, issue_info, "PBI-050", pbi_rel)
            # Issue完了コメントドラフトを生成します
            cmt_rel = autonomous_daemon.generate_issue_completion_comment_file(tmp_root, issue_info, "PBI-050", pbi_rel, pr_number="55")

            # 生成されたPBI・PR・Issue完了コメントのすべてが validate-doc CLI で終了コード0となることを確認します
            for dtype, fpath in [
                ("pbi", pbi_path),
                ("pr", tmp_root / pr_rel),
                ("issue-comment", tmp_root / cmt_rel),
            ]:
                # 出力バッファを初期化します
                buf = io.StringIO()
                # 標準出力を捕捉して実行します
                with redirect_stdout(buf):
                    # CLIを呼び出します
                    rc = autonomous_dev_loop.main(["validate-doc", "--doc-type", dtype, "--file", str(fpath)])
                # 終了コード0を確認します
                self.assertEqual(rc, 0, f"{dtype}: {buf.getvalue()}")

            # 3. 違反文書を渡した場合は validate-doc CLI が非ゼロ終了コード1を返すことを確認します
            bad_cmt = tmp_root / "bad_comment.md"
            # 解説章欠落の完了コメントを作成します
            bad_cmt.write_text("## 2. 関連成果物\n- Issue #48\n", encoding="utf-8")
            # 出力バッファを初期化します
            bad_buf = io.StringIO()
            # 標準出力を捕捉して実行します
            with redirect_stdout(bad_buf):
                # CLIを呼び出します
                bad_rc = autonomous_dev_loop.main(["validate-doc", "--doc-type", "issue-comment", "--file", str(bad_cmt)])
            # 終了コード1を確認します
            self.assertEqual(bad_rc, 1, bad_buf.getvalue())
            # JSON結果に [EXP-SEC-MISSING] が含まれることを確認します
            bad_json = json.loads(bad_buf.getvalue())
            # 違反一覧を確認します
            self.assertTrue(any("[EXP-SEC-MISSING]" in v for v in bad_json["violations"]))

    # @test TEST-ST-035 総合テスト: 実リポジトリ全5種ひな型・サンプル・統制文書同期・Q-09衛生を検証します
    def test_system_templates_samples_governance_sync_and_q09_hygiene(self) -> None:
        # 1. 実リポジトリの全5種ひな型とサンプル文書が verify_explanation_documents をエラー0件で通過することを確認します
        exp_errors, exp_count = RTM_MODULE.verify_explanation_documents(REPO_ROOT)
        # エラー0件を検証します
        self.assertEqual(exp_errors, [], exp_errors)
        # ひな型5件＋実サンプル4件以上の計9件以上が検査されることを確認します
        self.assertGreaterEqual(exp_count, 9)

        # 2. サンプルPBI（PBI-001_sample.md）が validate_document_file を通過することを確認します
        from validation_rules_ssot import resolve_pbi_path
        sample_pbi_res = autonomous_dev_loop.validate_document_file(resolve_pbi_path(REPO_ROOT, "PBI-001"), doc_type="pbi")
        # PASS判定を確認します
        self.assertEqual(sample_pbi_res["decision"], "PASS", sample_pbi_res)

        # 3. AGENTS.md と GEMINI.md の完全一致および ipa-process-gate.md の24,000バイト以下を確認します
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # GEMINI.md を読み込みます
        gemini_text = (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8")
        # 完全一致を確認します
        self.assertEqual(agents_text, gemini_text)
        # ルールファイルサイズを確認します
        gate_size = (REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md").stat().st_size
        # 24,000バイト以下を確認します
        self.assertLessEqual(gate_size, 24000)

        # 4. autonomous_config.json と get_default_agent_providers() の完全一致および全4プロバイダ stage_a 解説章指示を確認します
        cfg_data = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # Python側の既定プロバイダ辞書を取得します
        py_providers = autonomous_daemon.get_default_agent_providers()
        # JSON側と完全一致することを検証します
        self.assertEqual(cfg_data["daemon"]["agent_providers"], py_providers)
        # 全4組み込みプロバイダの stage_a に '## 0. 解説' 指示が含まれることを確認します
        for prov_key in ("antigravity", "claude-code", "github-copilot", "local-llm"):
            # stage_a コマンドを取得します
            stage_a_cmd = py_providers[prov_key]["worker_commands"]["stage_a"]
            # 解説章記載指示が含まれることを検証します
            self.assertIn("## 0. 解説", stage_a_cmd, prov_key)

        # 5. 本PBIで新規追加・変更した主要ファイルにホスト絶対パスおよびハングル文字が0件であることを確認します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 検査対象ファイルリストを構築します
        check_files = [
            REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md",
            REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md",
            REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md",
            REPO_ROOT / "docs" / "templates" / "tpl_98_pbi_template.md",
            REPO_ROOT / ".github" / "pull_request_template.md",
            REPO_ROOT / "scripts" / "autonomous_dev_loop.py",
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "generate_reports.py",
            REPO_ROOT / "scripts" / "autonomous_config.json",
            RTM_SCRIPT_PATH,
            Path(__file__),
        ]
        # 各ファイルを走査してQ-09違反を検査します
        for target in check_files:
            # テキストを読み込みます
            raw = target.read_text(encoding="utf-8")
            # ホスト絶対パス非存在を確認します
            self.assertIsNone(autonomous_dev_loop.HOST_PATH_PATTERN.search(raw), target.name)
            # ハングル文字非存在を確認します
            self.assertIsNone(hangul_re.search(raw), target.name)


# スクリプト直接実行時のテスト起動エントリポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
