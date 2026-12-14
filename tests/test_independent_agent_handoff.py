# @spec REQ-FNC-009-AC11
# @test TEST-UT-031, TEST-IT-027, TEST-ST-039
# 正規表現モジュールを読み込みます
import re
# 一時ディレクトリとファイルコピー用モジュールを読み込みます
import shutil
# サブプロセス実行モジュールを読み込みます
import subprocess
# 一時ディレクトリ生成モジュールを読み込みます
import tempfile
# 単体テストフレームワークを読み込みます
import unittest
# パス操作クラスを読み込みます
from pathlib import Path

# リポジトリルートディレクトリを解決します
REPO_ROOT = Path(__file__).resolve().parent.parent

# 7種の工程間「成果報告・作業依頼書」テンプレート仕様を定義します
HANDOFF_TEMPLATE_SPECS = [
    # 1. A-Plan -> B1-Req テンプレート仕様です
    ("tpl_87_handoff_a_plan_to_b1.md", "TPL-GOV-087", "A-Plan", "B1-Req", "01_a_plan_to_b1.md"),
    # 2. B1-Req -> B2-Arch テンプレート仕様です
    ("tpl_88_handoff_b1_to_b2.md", "TPL-GOV-088", "B1-Req", "B2-Arch", "02_b1_to_b2.md"),
    # 3. B2-Arch -> B3-Detail テンプレート仕様です
    ("tpl_89_handoff_b2_to_b3.md", "TPL-GOV-089", "B2-Arch", "B3-Detail", "03_b2_to_b3.md"),
    # 4. B3-Detail -> B4-Impl テンプレート仕様です
    ("tpl_90_handoff_b3_to_b4.md", "TPL-GOV-090", "B3-Detail", "B4-Impl", "04_b3_to_b4.md"),
    # 5. B4-Impl -> B5-Test テンプレート仕様です
    ("tpl_91_handoff_b4_to_b5.md", "TPL-GOV-091", "B4-Impl", "B5-Test", "05_b4_to_b5.md"),
    # 6. B5-Test -> B6-RTM / 最終独立レビュー テンプレート仕様です
    ("tpl_92_handoff_b5_to_b6.md", "TPL-GOV-092", "B5-Test", "B6-RTM", "06_b5_to_b6.md"),
    # 7. B6-RTM / 最終独立レビュー完了報告・差し戻し依頼書テンプレート仕様です
    ("tpl_93_handoff_b6_review_report.md", "TPL-GOV-093", "Stage-B-Review", "{{NEXT_OR_REWORK_STAGE}}", "07_b6_review_report.md"),
]


# 工程別独立エージェント実行仕様とハンドオフテンプレート群を検証するテストクラスです
class TestIndependentAgentHandoff(unittest.TestCase):
    # TEST-UT-031: 7種ハンドオフテンプレート構造・共通必須セクション・ガバナンス文書同期を検証します
    def test_handoff_templates_structure_and_governance_sync(self) -> None:
        # テンプレート配置ディレクトリを取得します
        templates_dir = REPO_ROOT / "docs" / "templates"
        # 全7種テンプレートの必須項目を検査します
        for filename, template_id, from_stage, to_stage, _ in HANDOFF_TEMPLATE_SPECS:
            # 対象テンプレートファイルのパスを構築します
            tpl_path = templates_dir / filename
            # ファイルが存在することを確認します
            self.assertTrue(tpl_path.is_file(), f"テンプレートが存在しません: {filename}")
            # UTF-8でテンプレート本文を読み込みます
            content = tpl_path.read_text(encoding="utf-8")
            # 統一YAML Frontmatterキーが含まれることを確認します
            for fm_marker in (
                f'template_id: "{template_id}"',
                'doc_type: "handoff_report"',
                'pbi_id: "{{PBI_ID}}"',
                f'from_stage: "{from_stage}"',
                f'to_stage: "{to_stage}"',
                "author_role:",
                "target_role:",
                "status:",
                "created_at_jst:",
            ):
                # Frontmatter必須記述があることを検証します
                self.assertIn(fm_marker, content, f"{filename} に {fm_marker} が不足しています")

            # 共通必須4セクションの見出しが含まれることを確認します
            for section in (
                "## 1. 前工程の完了証跡",
                "## 2. 次工程の入力ファイル一覧（局所化対象）",
                "## 3. 実施依頼内容・完了条件（Exit Criteria）",
                "## 4. 制約事項・引き継ぎ注意事項",
            ):
                # セクション見出しが存在することを検証します
                self.assertIn(section, content, f"{filename} に {section} が不足しています")

            # Q-09（ホスト絶対パス・PII禁止）の制約記載を確認します
            self.assertIn("Q-09", content, f"{filename} に Q-09 制約が不足しています")
            # docs/reports/handoff/ 配下の非汚染配置注記を確認します
            self.assertIn("docs/reports/handoff/", content, f"{filename} に保存先パス案内が不足しています")

        # tpl_91 に自己デバッグ反復・エスカレーション条件が含まれることを確認します
        tpl91 = (templates_dir / "tpl_91_handoff_b4_to_b5.md").read_text(encoding="utf-8")
        # 自己デバッグ反復文言を検証します
        self.assertIn("自己デバッグ反復", tpl91)
        # エスカレーション文言を検証します
        self.assertIn("エスカレーション", tpl91)

        # tpl_92 にエスカレーション有無と最終独立レビュー引き継ぎが含まれることを確認します
        tpl92 = (templates_dir / "tpl_92_handoff_b5_to_b6.md").read_text(encoding="utf-8")
        # エスカレーション有無を検証します
        self.assertIn("エスカレーション有無", tpl92)
        # 7観点レビュー引き継ぎを検証します
        self.assertIn("tpl_93_handoff_b6_review_report.md", tpl92)

        # tpl_93 に PASS / REJECT / ESCALATE と差し戻し修正工程への引き継ぎが含まれることを確認します
        tpl93 = (templates_dir / "tpl_93_handoff_b6_review_report.md").read_text(encoding="utf-8")
        # 3分岐および差し戻し文言を検証します
        for token in ("PASS", "REJECT", "ESCALATE", "差し戻し先工程", "是正必須事項"):
            # 必須文言が含まれることを確認します
            self.assertIn(token, tpl93, f"tpl_93 に {token} が不足しています")

        # .gitignore にハンドオフ文書除外設定が含まれることを確認します
        gitignore_text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
        # docs/reports/handoff/ 除外行を検証します
        self.assertIn("docs/reports/handoff/", gitignore_text)

        # AGENTS.md と GEMINI.md の完全一致を確認します
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # GEMINI.md を読み込みます
        gemini_text = (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8")
        # 両ファイルの完全一致を検証します
        self.assertEqual(agents_text, gemini_text)

        # ipa-process-gate.md が 24,000 バイト以下であることを確認します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        # バイト長上限を検証します
        self.assertLessEqual(len(gate_path.read_bytes()), 24000)

        # 全関連ガバナンス文書および全6スキルに独立実行・ハンドオフ仕様が記載されていることを確認します
        doc_checks = {
            ".agents/rules/ipa-process-gate.md": ["tpl_87_handoff_a_plan_to_b1.md", "docs/reports/handoff/PBI-xxx/", "工程別独立実行"],
            "AGENTS.md": ["tpl_87_handoff_a_plan_to_b1.md", "docs/reports/handoff/PBI-xxx/", "工程別独立エージェント実行"],
            "GEMINI.md": ["tpl_87_handoff_a_plan_to_b1.md", "docs/reports/handoff/PBI-xxx/", "工程別独立エージェント実行"],
            "IPA_FRAMEWORK_SETUP.md": ["tpl_87_handoff_a_plan_to_b1.md", "tpl_93_handoff_b6_review_report.md", "docs/reports/handoff/PBI-xxx/"],
            ".agents/skills/ipa-pbi-orchestrator/SKILL.md": ["tpl_87_handoff_a_plan_to_b1.md", "tpl_93_handoff_b6_review_report.md", "docs/reports/handoff/PBI-xxx/"],
            ".agents/skills/ipa-requirements-analyst/SKILL.md": ["01_a_plan_to_b1.md", "02_b1_to_b2.md"],
            ".agents/skills/ipa-system-architect/SKILL.md": ["02_b1_to_b2.md", "03_b2_to_b3.md"],
            ".agents/skills/ipa-detail-designer/SKILL.md": ["03_b2_to_b3.md", "04_b3_to_b4.md", "05_b4_to_b5.md"],
            ".agents/skills/ipa-qa-engineer/SKILL.md": ["05_b4_to_b5.md", "06_b5_to_b6.md", "07_b6_review_report.md"],
            ".agents/skills/ipa-traceability-validator/SKILL.md": ["06_b5_to_b6.md", "07_b6_review_report.md"],
        }
        # 各文書の必須トークンを検査します
        for rel_path, tokens in doc_checks.items():
            # 対象ファイルを読み込みます
            text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # 全必須トークンが含まれることを検証します
            for token in tokens:
                # トークン存在を検証します
                self.assertIn(token, text, f"{rel_path} に {token} が不足しています")

    # TEST-IT-027: 工程間ハンドオフ連鎖と一時Gitリポジトリでの .gitignore 非汚染を検証します
    def test_handoff_stage_chain_and_gitignore_non_pollution(self) -> None:
        # テンプレートディレクトリを取得します
        templates_dir = REPO_ROOT / "docs" / "templates"
        # A-Plan から B6-RTM までの段階遷移を検証します
        expected_chain = [
            ("tpl_87_handoff_a_plan_to_b1.md", "A-Plan", "B1-Req"),
            ("tpl_88_handoff_b1_to_b2.md", "B1-Req", "B2-Arch"),
            ("tpl_89_handoff_b2_to_b3.md", "B2-Arch", "B3-Detail"),
            ("tpl_90_handoff_b3_to_b4.md", "B3-Detail", "B4-Impl"),
            ("tpl_91_handoff_b4_to_b5.md", "B4-Impl", "B5-Test"),
            ("tpl_92_handoff_b5_to_b6.md", "B5-Test", "B6-RTM"),
        ]
        # 連続する工程が隙間なく接続されていることを確認します
        for idx, (fname, expected_from, expected_to) in enumerate(expected_chain):
            # テンプレート本文を読み込みます
            text = (templates_dir / fname).read_text(encoding="utf-8")
            # from_stage と to_stage を確認します
            self.assertIn(f'from_stage: "{expected_from}"', text)
            # to_stage を確認します
            self.assertIn(f'to_stage: "{expected_to}"', text)
            # 次のテンプレートの from_stage と連結することを検証します
            if idx + 1 < len(expected_chain):
                # 次工程のテンプレート情報を取得します
                _, next_from, _ = expected_chain[idx + 1]
                # 連結一致を確認します
                self.assertEqual(expected_to, next_from)

        # 一時ディレクトリ上で .gitignore 非汚染を実測検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時リポジトリルートを初期化します
            tmp_repo = Path(tmpdir)
            # git init を実行します
            subprocess.run(["git", "init"], cwd=tmp_repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # 実リポジトリの .gitignore をコピーします
            shutil.copy2(REPO_ROOT / ".gitignore", tmp_repo / ".gitignore")
            # .gitignore を初期コミットするためユーザー情報を一時設定します
            subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=tmp_repo, check=True)
            # メールアドレスを一時設定します
            subprocess.run(["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"], cwd=tmp_repo, check=True)
            # .gitignore をステージします
            subprocess.run(["git", "add", ".gitignore"], cwd=tmp_repo, check=True)
            # 初期コミットを作成します
            subprocess.run(["git", "commit", "--no-verify", "-m", "init"], cwd=tmp_repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            # docs/reports/handoff/PBI-054/ 配下に全7種のハンドオフ実体ファイルを出力します
            handoff_dir = tmp_repo / "docs" / "reports" / "handoff" / "PBI-054"
            # ディレクトリを作成します
            handoff_dir.mkdir(parents=True, exist_ok=True)
            # 全7種テンプレートから一時出力ファイルを生成します
            for filename, _, _, _, out_name in HANDOFF_TEMPLATE_SPECS:
                # テンプレート内容をコピーします
                (handoff_dir / out_name).write_text((templates_dir / filename).read_text(encoding="utf-8"), encoding="utf-8")

            # git status --porcelain を実行して未追跡ファイルが出ないことを確認します
            res = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=tmp_repo,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            # 作業ツリーが完全にクリーン（非汚染）であることを検証します
            self.assertEqual(res.stdout.strip(), "", f"handoff文書がGit未追跡として露出しています: {res.stdout}")

    # TEST-ST-039: 全テンプレートおよび変更ファイル群の Q-09 衛生を検証します
    def test_q09_hygiene_across_all_handoff_templates_and_changed_files(self) -> None:
        # 検査対象ファイル一覧を定義します
        target_files = [
            ".gitignore",
            ".agents/rules/ipa-process-gate.md",
            "AGENTS.md",
            "GEMINI.md",
            "IPA_FRAMEWORK_SETUP.md",
            ".agents/skills/ipa-pbi-orchestrator/SKILL.md",
            ".agents/skills/ipa-requirements-analyst/SKILL.md",
            ".agents/skills/ipa-system-architect/SKILL.md",
            ".agents/skills/ipa-detail-designer/SKILL.md",
            ".agents/skills/ipa-qa-engineer/SKILL.md",
            ".agents/skills/ipa-traceability-validator/SKILL.md",
            "docs/01_requirements/01_requirements_specification.md",
            "docs/02_basic_design/01_system_architecture.md",
            "docs/02_basic_design/02_functional_specification.md",
            "docs/03_detail_design/01_software_structure_design.md",
            "docs/03_detail_design/03_program_specification.md",
            "docs/03_detail_design/05_file_format_specification.md",
            "docs/04_test/01_test_specification.md",
            "docs/04_test/02_test_report.md",
            "docs/05_traceability/01_traceability_matrix.md",
            "tests/test_independent_agent_handoff.py",
        ]
        # 新設の7種テンプレートを検査対象へ追加します
        for filename, _, _, _, _ in HANDOFF_TEMPLATE_SPECS:
            # テンプレート相対パスを追加します
            target_files.append(f"docs/templates/{filename}")

        # ホスト絶対パス検出用正規表現（例示プレースホルダ除外）を定義します
        abs_path_re = re.compile("(" + "/Users" + r"/(?!\.\.\.)|" + "/home" + r"/(?!\.\.\.)|C:\\\\(?!path\\\\to\\\\|\\\.\.\.)[A-Za-z0-9_.-]+)")
        # ハングル文字検出用正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7af]")

        # 全対象ファイルの Q-09 衛生を検査します
        for rel_path in target_files:
            # 対象ファイルパスを解決します
            fpath = REPO_ROOT / rel_path
            # ファイルが存在することを確認します
            self.assertTrue(fpath.is_file(), f"検査対象ファイルが見つかりません: {rel_path}")
            # 本文を読み込みます
            text = fpath.read_text(encoding="utf-8")
            # ホスト絶対パスが混入していないことを確認します
            self.assertIsNone(abs_path_re.search(text), f"{rel_path} にホスト絶対パスが混入しています")
            # ハングル文字が混入していないことを確認します
            self.assertIsNone(hangul_re.search(text), f"{rel_path} にハングル文字が混入しています")


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # unittest を実行します
    unittest.main()
