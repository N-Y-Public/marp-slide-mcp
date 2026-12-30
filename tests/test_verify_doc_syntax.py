#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""設計図書構文検査器 (verify_doc_syntax.py) の単体・体系検査テスト (TEST-UT-004 / TEST-ST-010)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_verify_doc_syntax -v
"""

# 標準ライブラリのインポートです
import importlib.util
# 一時ディレクトリ作成用モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# 出現回数集計用クラスをインポートします
from collections import Counter
# パス操作用クラスをインポートします
from pathlib import Path

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# 検査器スクリプトのパスを組み立てます
SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_doc_syntax.py"
# RTM検査スクリプトのパスを組み立てます
RTM_SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"
# 検査器をモジュールとして読み込む仕様を作成します
SPEC = importlib.util.spec_from_file_location("verify_doc_syntax", SCRIPT_PATH)
# モジュールオブジェクトを生成します
MODULE = importlib.util.module_from_spec(SPEC)
# 検査器モジュールを実行して読み込みます
SPEC.loader.exec_module(MODULE)
# RTM検査器をモジュールとして読み込む仕様を作成します
RTM_SPEC = importlib.util.spec_from_file_location("verify_rtm", RTM_SCRIPT_PATH)
# RTMモジュールオブジェクトを生成します
RTM_MODULE = importlib.util.module_from_spec(RTM_SPEC)
# RTMモジュールを実行して読み込みます
RTM_SPEC.loader.exec_module(RTM_MODULE)

# 規約適合のFrontmatterを返す文字列を定義します
FRONT = "---\nid: DOC-REQ-001\ntitle: 検査用\ndoc_type: requirements\nversion: 1.0.0\nstatus: Draft\ndate: 2026-11-04\nauthor: N-Y-Public\ndoc_standard: DOC-GOV-003@1.0.0\ntags:\n  - test\n---\n\n"
# 第1章の固定構造を返す文字列を定義します
CHAPTER1 = "# 1 本書の位置づけ\n\n## 1.1 目的\n\nx\n## 1.2 記述対象\n\nx\n## 1.3 記述対象外と参照先\n\nx\n## 1.4 改版履歴\n\nx\n"
# ホスト絶対パスの文字列を、ソース内に直書きせず連結で作ります
HOST_PATH = "/Us" + "ers/someone/work"


# 検査用図書を一時ディレクトリへ書き出して検査結果を返す補助関数です
def run_check(files):
    # 一時ディレクトリを作成します
    with tempfile.TemporaryDirectory() as tmp:
        # docsルートのパスを組み立てます
        root = Path(tmp)
        # 各図書を書き出します
        for rel, text in files.items():
            # 出力先パスを組み立てます
            target = root / rel
            # 親ディレクトリを作成します
            target.parent.mkdir(parents=True, exist_ok=True)
            # 図書をUTF-8で書き出します
            target.write_text(text, encoding="utf-8")
        # 規約図書は実リポジトリのものを使って検査します
        return MODULE.check_docs(root, REPO_ROOT / "docs")


# 検査器のテストケースクラスを定義します
class VerifyDocSyntaxTest(unittest.TestCase):
    # @test TEST-UT-004 AC-4: 9種の違反が固有コードで1件ずつ検出されること
    def test_nine_violations_detected(self):
        # 違反を1種類ずつ含む図書本文を組み立てます
        body = (
            # 第2章の見出しと、各見出し違反を並べます
            "# 2 違反集\n\n## 2.1 番号なし違反\n\n## 番号なしの見出し\n\n## 2.3 重複番号違反\n\n## 2.3 重複番号の二重\n\n"
            # 階層飛ばしの見出しを並べます
            "## 2.5 階層飛ばし\n\n#### 2.5.1.1 飛ばし見出し\n\n## 2.6 その他の違反\n\n"
            # 未登録ID接頭辞と、ID二重定義を並べます
            "ZZZ-001 は未登録の接頭辞である。\n| REQ-FNC-001 | a |\n| REQ-FNC-001 | b |\n"
            # 解決不能リンクと相対Markdownリンクを並べます
            "[[no_such_file#1 x|y]]\n[bad](../other.md)\n"
            # 禁止語とホスト絶対パスを並べます
            "適宜 調整する。\n" + HOST_PATH + "\n"
        )
        # 検査を実行します
        errors, _ = run_check({"01_requirements/01_requirements_specification.md": FRONT + CHAPTER1 + body})
        # エラーコードの出現回数を集計します
        counts = Counter(e[1 : e.index("]")] for e in errors)
        # 期待する9種のコードを1件ずつ定義します
        expected = {c: 1 for c in ["HDG-FORMAT", "HDG-SKIP", "HDG-SEQ", "ID-PREFIX", "ID-DUP", "LNK-UNRESOLVED", "LNK-MDREL", "WRD-FORBIDDEN", "PII-PATH"]}
        # 期待どおりであることを検証します
        self.assertEqual(dict(counts), expected, errors)

    # @test TEST-UT-004 AC-5: コードブロック内は検査対象外であること
    def test_fenced_code_is_ignored(self):
        # コードブロック内に違反に見える行を含む図書本文を組み立てます
        body = "# 2 コード例\n\n```text\n# comment\n[[no_such_file]]\n適宜\nZZZ-001\n```\n"
        # 検査を実行します
        errors, stats = run_check({"01_requirements/01_requirements_specification.md": FRONT + CHAPTER1 + body})
        # 違反が0件で、対象図書が1件であることを検証します
        self.assertEqual((errors, stats["doc_syntax_files"]), ([], 1))

    # @test TEST-UT-004 段階適用: doc_standard を持たない図書は対象外であること
    def test_document_without_doc_standard_is_skipped(self):
        # 規約に適合しない図書を作成します
        text = "---\nid: DOC-REQ-001\n---\n\n## 番号なし\n適宜\n"
        # 検査を実行します
        errors, stats = run_check({"01_requirements/01_requirements_specification.md": text})
        # 違反0件・対象図書0件であることを検証します
        self.assertEqual((errors, stats["doc_syntax_files"]), ([], 0))

    # @test TEST-UT-004 定義元図書の違反が検出されること
    def test_id_owner_violation(self):
        # 要件IDを基本設計の図書で定義する本文を組み立てます
        text = FRONT.replace("DOC-REQ-001", "DOC-BD-002") + CHAPTER1 + "# 2 定義\n\n| REQ-FNC-002 | a |\n"
        # 検査を実行します
        errors, _ = run_check({"02_basic_design/02_functional_specification.md": text})
        # ID-OWNERのみが1件検出されることを検証します
        self.assertEqual([e[1 : e.index("]")] for e in errors], ["ID-OWNER"])

    # @test TEST-ST-010 AC-3: 実リポジトリの対象図書（標準2件+雛形19件）が違反0件であること
    def test_repository_docs_conform(self):
        # 実リポジトリのdocsを検査します
        errors, stats = MODULE.check_docs(REPO_ROOT / "docs", REPO_ROOT / "docs")
        # 違反0件であることを検証します
        self.assertEqual(errors, [])
        # 雛形19件、標準2件、正本設計図書16件の計37件が対象であることを検証します
        self.assertEqual(stats["doc_syntax_files"], 38)

    # @test TEST-ST-010 AC-3: 雛形が全19図書分+PBIテンプレートそろい、画面仕様書雛形が必須構造を持つこと
    def test_templates_complete(self):
        # 雛形ファイルの一覧を取得します
        templates = sorted((REPO_ROOT / "docs" / "templates").glob("tpl_*.md"))
        # 雛形が設計図書19件+PBIテンプレート1件+独立レビューテンプレート1件+日報・週報テンプレート2件+Issue完了コメントテンプレート1件+工程間ハンドオフテンプレート7件の計31件であることを検証します
        self.assertEqual(len(templates), 31)
        # 工程間ハンドオフテンプレート7種が存在することを検証します
        for handoff_tpl in (
            "tpl_87_handoff_a_plan_to_b1.md",
            "tpl_88_handoff_b1_to_b2.md",
            "tpl_89_handoff_b2_to_b3.md",
            "tpl_90_handoff_b3_to_b4.md",
            "tpl_91_handoff_b4_to_b5.md",
            "tpl_92_handoff_b5_to_b6.md",
            "tpl_93_handoff_b6_review_report.md",
        ):
            # ハンドオフテンプレートファイルが存在することを検証します
            self.assertTrue((REPO_ROOT / "docs" / "templates" / handoff_tpl).is_file())
        # 独立レビュー結果シートテンプレートが存在することを検証します
        self.assertTrue((REPO_ROOT / "docs" / "templates" / "tpl_94_independent_review.md").is_file())
        # Issue完了コメントテンプレートが存在することを検証します
        self.assertTrue((REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md").is_file())
        # PBIテンプレートが存在することを検証します
        self.assertTrue((REPO_ROOT / "docs" / "templates" / "tpl_98_pbi_template.md").is_file())
        # 日報テンプレートが存在することを検証します
        self.assertTrue((REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").is_file())
        # 週報テンプレートが存在することを検証します
        self.assertTrue((REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").is_file())
        # 画面仕様書雛形の見出し一覧を取得します
        headings = MODULE.list_headings(REPO_ROOT / "docs" / "templates" / "tpl_07_screen_specification.md")
        # 画面遷移図・遷移定義・見た目・ワイヤーフレーム・画面部品・表示状態・画面別遷移図の見出しが存在することを検証します
        for needed in [
            "2.1 画面遷移図",
            "2.2 画面遷移定義",
            "3.1.1 画面の見た目",
            "3.1.1.1 寸法と余白",
            "3.1.1.2 ワイヤーフレーム",
            "3.1.2 画面部品",
            "3.1.3 表示状態",
            "3.1.4 画面遷移図",
        ]:
            # 必須見出しの存在を検証します
            self.assertIn(needed, [h for h in headings if h.startswith(needed.split(" ")[0] + " ")])
        # 廃止済みの旧見出し「配置図」がテンプレートから除去されていることを検証します
        self.assertFalse(any(h.endswith(" 配置図") for h in headings))
        # 新7列ヘッダがテンプレートに定義されていることを検証します
        tpl_text = (REPO_ROOT / "docs" / "templates" / "tpl_07_screen_specification.md").read_text(encoding="utf-8")
        # 7列遷移定義ヘッダの存在を検証します
        self.assertIn("| 遷移ID | 遷移元画面 | 対象部品ID | 操作 | 遷移先画面 | 条件 | 上位ID |", tpl_text)

    # @test TEST-ST-010 AC-1/AC-2: 規約図書に必須の章とID種別28種が記載されていること
    def test_standard_contents(self):
        # 設計図書記述標準の見出し一覧を取得します
        std = MODULE.list_headings(REPO_ROOT / "docs" / "00_project_charter" / "03_documentation_standard.md")
        # 必須の章が存在することを検証します
        for needed in ["2.1 図書一覧", "3.1 Frontmatter", "3.2 見出しと章節項番号", "3.3 第1章の固定構造", "3.4 ID定義の記法", "3.5 文体規約", "3.6 禁止語リスト", "4.1 Obsidianリンクの書式", "5.1 意味仕様", "5.2 形式仕様", "5.3 画面仕様との関係"]:
            # 必須見出しの存在を検証します
            self.assertIn(needed, std)
        # ID附番規則の本文を読み込みます
        rules = (REPO_ROOT / "docs" / "00_project_charter" / "04_id_numbering_rules.md").read_text(encoding="utf-8").splitlines()
        # 「ID種別と定義元図書」章の表の行数を数えます
        rows = 0
        # 章の内部かどうかを初期化します
        inside = False
        # 本文を走査します
        for line in rules:
            # 見出し行では章の内外を更新します
            if line.startswith("#"):
                # 対象章の見出しかを判定します
                inside = "ID種別と定義元図書" in line
            # 対象章の表のデータ行を数えます（ヘッダーと区切り行を除く）
            elif inside and line.startswith("|") and not line.startswith("| 対象") and not line.startswith("| :"):
                # 行数を加算します
                rows += 1
        # ID種別が28種であることを検証します
        self.assertEqual(rows, 28)

    # @test TEST-ST-010 AC-7: 追加ファイルにホスト絶対パスが含まれないこと
    def test_no_host_path_in_added_files(self):
        # 検査対象の追加ファイル群（静的SVGワイヤーフレーム含む）を列挙します
        targets = (
            list((REPO_ROOT / "docs" / "templates").glob("tpl_*.md"))
            + sorted((REPO_ROOT / "docs" / "03_detail_design" / "assets" / "wireframes").glob("*.svg"))
            + [
                # 規約図書2件を追加します
                REPO_ROOT / "docs" / "00_project_charter" / "03_documentation_standard.md",
                REPO_ROOT / "docs" / "00_project_charter" / "04_id_numbering_rules.md",
                # 検査器とテストを追加します
                SCRIPT_PATH,
                RTM_SCRIPT_PATH,
                Path(__file__),
            ]
        )
        # 各ファイルを検査します
        for target in targets:
            # ホスト絶対パスの出現がないことを検証します
            self.assertIsNone(MODULE.PATH_PATTERN.search(target.read_text(encoding="utf-8")), target.name)

    # @test TEST-UT-004 終了コード: 違反なしで0、違反ありで1であること
    def test_exit_codes(self):
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # 適合図書を書き出します
            (Path(tmp) / "a.md").write_text(FRONT + CHAPTER1, encoding="utf-8")
            # 違反なしの終了コードを検証します
            self.assertEqual(MODULE.main(["--docs-root", tmp, "--rules-root", str(REPO_ROOT / "docs")]), 0)
            # 違反図書を書き出します
            (Path(tmp) / "b.md").write_text(FRONT + CHAPTER1 + "## 番号なし\n", encoding="utf-8")
            # 違反ありの終了コードを検証します
            self.assertEqual(MODULE.main(["--docs-root", tmp, "--rules-root", str(REPO_ROOT / "docs")]), 1)

    # @test TEST-ST-010 AC-1/AC-2: verify_rtm が終了コード0・全関数実装検証合格であること
    def test_verify_rtm_full(self):
        # verify_rtm の main 関数を実行します
        code = RTM_MODULE.main(["--mode", "all", "--format", "json"])
        # 終了コード0であることを検証します
        self.assertEqual(code, 0)

    # @test TEST-UT-004 AC-1/AC-2/AC-3: 双方向コード追跡・Deprecated除外・逆方向未記載検知の検証
    def test_verify_rtm_bidirectional_forward_and_reverse(self):
        # 廃止状態を含む仮想内部IF定義テキストを構築します
        sample_doc = "\n".join([
            "## 2.1 INT-SRV-901 activeSample",
            "| 状態 | Approved |",
            "## 2.2 INT-SRV-902 deprecatedSample",
            "| 状態 | Deprecated |",
        ])
        # 全定義集合と有効集合の抽出結果を検証します
        all_ids, active_ids = RTM_MODULE.extract_active_and_all_ids(sample_doc, RTM_MODULE.PAT_INT)
        # 有効ID集合からDeprecatedが除外されることを確認します
        self.assertEqual(active_ids, {"INT-SRV-901"})
        # 全ID集合には両方が保持されることを確認します
        self.assertEqual(all_ids, {"INT-SRV-901", "INT-SRV-902"})

        # 一時ディレクトリ上で順方向・逆方向検査の異常系と正常系を検証します
        with tempfile.TemporaryDirectory() as tmpdir:
            # 一時ルートパスを取得します
            root = Path(tmpdir)
            # スクリプト配置用ディレクトリを作成します
            (root / "scripts").mkdir(parents=True)
            # GUIスクリプト配置用ディレクトリを作成します
            (root / "gui").mkdir(parents=True)
            # タグ未付与のPython関数を書き込みます
            (root / "scripts" / "sample.py").write_text("def py_helper():\n    return 1\n", encoding="utf-8")
            # タグ未付与のJS関数を書き込みます
            (root / "gui" / "sample.js").write_text("function jsHelper() {\n  return 1;\n}\n", encoding="utf-8")

            # 定義済みID集合（FN-SRV-901と有効INT-SRV-901・廃止INT-SRV-902）を組み立てます
            defined_sets = {
                "fns": {"FN-SRV-901"},
                "ints": {"INT-SRV-901", "INT-SRV-902"},
                "active_fns": {"FN-SRV-901"},
                "active_ints": {"INT-SRV-901"},
                "tests": set(),
            }
            # 順方向・逆方向タグ検証を実行します
            errors, _ = RTM_MODULE.verify_code_trace_tags(root, defined_sets)
            # エラー文字列を連結して検索しやすくします
            joined = "\n".join(errors)
            # 逆方向のFN未付与エラーを検知できることを確認します
            self.assertIn("[TAG-UNDOCUMENTED-FN]", joined)
            # 逆方向のINT未付与エラーを検知できることを確認します
            self.assertIn("[TAG-UNDOCUMENTED-INT]", joined)
            # 順方向の未実装FNエラーを検知できることを確認します
            self.assertIn("[TAG-UNIMPLEMENTED-FN]", joined)
            # 順方向の未実装INTエラーを検知できることを確認します
            self.assertIn("[TAG-UNIMPLEMENTED-INT]", joined)
            # 廃止済みのINT-SRV-902は未実装エラーにならないことを確認します
            self.assertNotIn("INT-SRV-902", joined)

            # テスト自身の静的スキャン誤検知を避けるためタグ文字を組み立てます
            tag_prefix = "@" + "spec"
            # 両方の関数へ適切な仕様タグを付与した状態へ更新します
            (root / "scripts" / "sample.py").write_text(
                f"# {tag_prefix} FN-SRV-901 INT-SRV-901\ndef py_helper():\n    return 1\n",
                encoding="utf-8",
            )
            # JS関数側にも仕様タグを付与して順方向・逆方向ともに解消します
            (root / "gui" / "sample.js").write_text(
                f"// {tag_prefix} FN-SRV-901 INT-SRV-901\nfunction jsHelper() {{\n  return 1;\n}}\n",
                encoding="utf-8",
            )
            # タグ付与後の順方向・逆方向検査を再実行します
            ok_errors, ok_stats = RTM_MODULE.verify_code_trace_tags(root, defined_sets)
            # エラーが0件になり全宣言関数が逆方向検証を通過することを確認します
            self.assertEqual(ok_errors, [])
            # 宣言関数数が2件であることを確認します
            self.assertEqual(ok_stats["code_functions"], 2)
            # FNタグ付き関数数が2件であることを確認します
            self.assertEqual(ok_stats["documented_code_fns"], 2)
            # INTタグ付き関数数が2件であることを確認します
            self.assertEqual(ok_stats["documented_code_ints"], 2)

    # 画面仕様書検証テスト用の最小正常ドキュメントとSVG群を構築する補助関数です
    def _build_valid_screen_spec(self, root: Path, svg_001: str = None, svg_002: str = None) -> Path:
        # 詳細設計およびワイヤーフレーム保存ディレクトリを作成します
        wf_dir = root / "docs" / "03_detail_design" / "assets" / "wireframes"
        # ディレクトリを再帰的に生成します
        wf_dir.mkdir(parents=True, exist_ok=True)
        # 既定SVG1（部品C01を含む安全なSVG）を定義します
        default_svg_1 = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<g data-component-id="SCR-001-C01"><rect x="0" y="0" width="50" height="50"/></g>'
            "</svg>"
        )
        # 既定SVG2（部品C01を含む安全なSVG）を定義します
        default_svg_2 = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<g data-component-id="SCR-002-C01"><rect x="0" y="0" width="50" height="50"/></g>'
            "</svg>"
        )
        # SVGファイル2件を書き込みます
        (wf_dir / "scr-001.svg").write_text(default_svg_1 if svg_001 is None else svg_001, encoding="utf-8")
        # 2画面目SVGを書き込みます
        (wf_dir / "scr-002.svg").write_text(default_svg_2 if svg_002 is None else svg_002, encoding="utf-8")
        # 画面仕様書本文を組み立てます
        fm = (
            "---\nid: DOC-DD-007\ntitle: 画面仕様書\ndoc_type: detail_design\n"
            "version: 2.0.0\nstatus: Approved\ndate: 2026-12-29\nauthor: N-Y-Public\n"
            "doc_standard: DOC-GOV-003@1.0.0\ntags:\n  - test\n---\n\n"
        )
        # 本文テキストを定義します
        body = "\n".join([
            CHAPTER1.strip(),
            "# 2 画面遷移",
            "",
            "## 2.1 画面遷移図",
            "",
            "```mermaid",
            "stateDiagram-v2",
            "    [*] --> SCR_001",
            "    SCR_001 --> SCR_002 : TRN-001 遷移",
            "    SCR_002 --> [*] : TRN-002 終了",
            "```",
            "## 2.2 画面遷移定義",
            "",
            "| 遷移ID | 遷移元画面 | 対象部品ID | 操作 | 遷移先画面 | 条件 | 上位ID |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            "| `TRN-001` | `SCR-001` | `SCR-001-C01` | 押下 | `SCR-002` | 常時 | `FNC-001` |",
            "| `TRN-002` | `SCR-002` | `KEY:PageNext` | 終了 | `END` | 最終 | `FNC-001` |",
            "# 3 画面仕様",
            "",
            "## 3.1 SCR-001 画面1",
            "",
            "| 項目 | 内容 |",
            "| :--- | :--- |",
            "| 上位ID | `FNC-001` |",
            "| 状態 | Approved |",
            "| 後継ID | なし |",
            "| 目的 | 試験 |",
            "| 表示条件 | 初期 |",
            "### 3.1.1 画面の見た目",
            "",
            "#### 3.1.1.1 寸法と余白",
            "",
            "| 項目 | 値 |",
            "| :--- | :--- |",
            "| 画面サイズ | 100px x 100px |",
            "| 余白 | 0px |",
            "| 配色・フォント | 白 |",
            "#### 3.1.1.2 ワイヤーフレーム",
            "",
            "![SCR-001](./assets/wireframes/scr-001.svg)",
            "### 3.1.2 画面部品",
            "",
            "| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
            "| `SCR-001-C01` | ボタン | ボタン | 次へ | なし | 左上 |",
            "### 3.1.3 表示状態",
            "",
            "| 状態 | 表示条件 | 見た目の差分 |",
            "| :--- | :--- | :--- |",
            "| 通常 | 既定 | なし |",
            "### 3.1.4 画面遷移図",
            "",
            "```mermaid",
            "stateDiagram-v2",
            "    SCR_001 --> SCR_002 : TRN-001 遷移",
            "```",
            "## 3.2 SCR-002 画面2",
            "",
            "| 項目 | 内容 |",
            "| :--- | :--- |",
            "| 上位ID | `FNC-001` |",
            "| 状態 | Approved |",
            "| 後継ID | なし |",
            "| 目的 | 試験2 |",
            "| 表示条件 | 次画面 |",
            "### 3.2.1 画面の見た目",
            "",
            "#### 3.2.1.1 寸法と余白",
            "",
            "| 項目 | 値 |",
            "| :--- | :--- |",
            "| 画面サイズ | 100px x 100px |",
            "| 余白 | 0px |",
            "| 配色・フォント | 白 |",
            "#### 3.2.1.2 ワイヤーフレーム",
            "",
            "![SCR-002](./assets/wireframes/scr-002.svg)",
            "### 3.2.2 画面部品",
            "",
            "| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
            "| `SCR-002-C01` | ラベル | テキスト | 終了 | なし | 中央 |",
            "### 3.2.3 表示状態",
            "",
            "| 状態 | 表示条件 | 見た目の差分 |",
            "| :--- | :--- | :--- |",
            "| 通常 | 既定 | なし |",
            "### 3.2.4 画面遷移図",
            "",
            "```mermaid",
            "stateDiagram-v2",
            "    SCR_001 --> SCR_002 : TRN-001 遷移",
            "    SCR_002 --> [*] : TRN-002 終了",
            "```",
        ])
        # 画面仕様書ファイルのパスを組み立てます
        spec_path = root / "docs" / "03_detail_design" / "07_screen_specification.md"
        # ファイルへ書き込みます
        spec_path.write_text(fm + body + "\n", encoding="utf-8")
        # 画面仕様書パスを返却します
        return spec_path

    # @test TEST-UT-076 AC-5: テンプレート駆動見出し・表・TBD・廃止見出し・0件・UTF-8不正・tpl不在検証
    def test_screen_spec_template_and_rule_errors(self):
        # 一時ディレクトリ上で各異常系を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 基準パスを取得します
            root = Path(tmp)
            # 正常系が違反0件・終了コード0であることを確認します
            spec_path = self._build_valid_screen_spec(root)
            # 検査を実行します
            errs, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            # 正常系違反0件を検証します
            self.assertEqual(errs, [])
            # 廃止見出し「配置図」残存・【TBD】残存・必須行欠落を検証します
            orig = spec_path.read_text(encoding="utf-8")
            # 廃止見出しとTBDと表ヘッダ不一致を注入します
            bad = orig.replace("#### 3.1.1.2 ワイヤーフレーム", "#### 3.1.1.2 配置図")
            bad = bad.replace("| 余白 | 0px |", "", 1)
            bad = bad.replace("| 表示条件 | 初期 |", "| 表示条件 | 【TBD】 |")
            bad = bad.replace("| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |", "| 部品ID | 名称 |", 1)
            spec_path.write_text(bad, encoding="utf-8")
            # 検査を実行します
            errs_bad, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            # 連結文字列を取得します
            joined = "\n".join(errs_bad)
            # 期待エラーコードを検証します
            self.assertIn("[TPL-HEADING-MISSING]", joined)
            self.assertIn("[TPL-TABLE-MISMATCH]", joined)
            # 画面パート0件を検証します
            empty_spec = orig.split("# 3 画面仕様")[0] + "# 3 画面仕様\n"
            spec_path.write_text(empty_spec, encoding="utf-8")
            errs_zero, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            self.assertIn("[TPL-HEADING-MISSING]", "\n".join(errs_zero))
            # UTF-8不正バイト列を書き込んで [DOC-READ-ERR] を検証します
            spec_path.write_bytes(b"\xff\xfe\x00\x01")
            errs_utf8, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            self.assertIn("[DOC-READ-ERR]", "\n".join(errs_utf8))
            # tpl_07 不在時に終了コード2と [RULE-MISSING] を返すことを検証します
            empty_rules = root / "empty_rules"
            empty_rules.mkdir()
            self.assertEqual(MODULE.main(["--docs-root", str(root / "docs"), "--rules-root", str(empty_rules)]), 2)
            # AC-1: 規約・tpl_07自己検証のFail-Closed遮断を検証します
            rules_root = root / "rules_copy"
            # 規約用プロジェクト憲章ディレクトリを作成します
            (rules_root / "00_project_charter").mkdir(parents=True)
            # 規約用テンプレートディレクトリを作成します
            (rules_root / "templates").mkdir(parents=True)
            # 実リポジトリの設計図書記述標準を読み込みます
            std_src = (REPO_ROOT / "docs" / "00_project_charter" / "03_documentation_standard.md").read_text(encoding="utf-8")
            # 実リポジトリのID附番規則を読み込みます
            id_src = (REPO_ROOT / "docs" / "00_project_charter" / "04_id_numbering_rules.md").read_text(encoding="utf-8")
            # 実リポジトリの画面仕様書雛形を読み込みます
            tpl_src = (REPO_ROOT / "docs" / "templates" / "tpl_07_screen_specification.md").read_text(encoding="utf-8")
            # ID附番規則をコピーします
            (rules_root / "00_project_charter" / "04_id_numbering_rules.md").write_text(id_src, encoding="utf-8")
            # 正常コピーを復元して正常基準仕様書を再生成します
            self._build_valid_screen_spec(root)
            # 自己検証異常となるtpl_07改変パターン6種を組み立てます
            bad_tpl_variants = [
                # SVGプレースホルダ別パス変更
                tpl_src.replace("./assets/wireframes/scr-nnn.svg", "./assets/wireframes/other.svg"),
                # SVGプレースホルダ削除
                tpl_src.replace("![SCR-NNN ワイヤーフレーム](./assets/wireframes/scr-nnn.svg)", ""),
                # 2.1 先頭宣言変更
                tpl_src.replace("stateDiagram-v2", "flowchart TD", 1),
                # 3.1.4 先頭宣言変更
                tpl_src.replace("```mermaid\nstateDiagram-v2\n    SCR_NNN", "```mermaid\nflowchart TD\n    SCR_NNN"),
                # 3.1.4 異種フェンス終了
                tpl_src.replace("    SCR_MMM --> SCR_NNN : TRN-MMM 【TBD】操作要約\n```", "    SCR_MMM --> SCR_NNN : TRN-MMM 【TBD】操作要約\n~~~"),
                # 2.1 複数Mermaidブロック混在
                tpl_src.replace(
                    "## 2.2 画面遷移定義",
                    "```mermaid\nstateDiagram-v2\n    SCR_001 --> SCR_002 : TRN-001 x\n```\n\n## 2.2 画面遷移定義",
                ),
            ]
            # 全tpl_07自己検証異常が None かつ [RULE-MISSING] 終了コード2となることを確認します
            for variant in bad_tpl_variants:
                # 正常規約文書を復元します
                (rules_root / "00_project_charter" / "03_documentation_standard.md").write_text(std_src, encoding="utf-8")
                # 異常テンプレートの出力先パスを取得します
                tpl_path = rules_root / "templates" / "tpl_07_screen_specification.md"
                # 異常テンプレートを書き込みます
                tpl_path.write_text(variant, encoding="utf-8")
                # スキーマ解析が None を返すことを検証します
                self.assertIsNone(MODULE.load_screen_spec_schema(tpl_path))
                # CLIが終了コード2を返すことを検証します
                self.assertEqual(MODULE.main(["--docs-root", str(root / "docs"), "--rules-root", str(rules_root)]), 2)
            # 禁止SVG要素表の削除および空表化が [RULE-MISSING] 終了コード2で遮断されることを確認します
            (rules_root / "templates" / "tpl_07_screen_specification.md").write_text(tpl_src, encoding="utf-8")
            # 節見出し名を変更した表欠落規約を作成します
            std_no_svg_table = std_src.replace("## 3.7 静的SVG禁止要素リスト", "## 3.7 旧リスト")
            # 表欠落規約を書き込みます
            (rules_root / "00_project_charter" / "03_documentation_standard.md").write_text(std_no_svg_table, encoding="utf-8")
            # 終了コード2で遮断されることを確認します
            self.assertEqual(MODULE.main(["--docs-root", str(root / "docs"), "--rules-root", str(rules_root)]), 2)
            # ヘッダのみの空表規約を作成します
            std_empty_svg_table = std_src.split("## 3.7 静的SVG禁止要素リスト")[0] + "## 3.7 静的SVG禁止要素リスト\n| 要素名 | 理由 |\n| :--- | :--- |\n\n## 3.8 未確定事項のマーカー\n"
            # 空表規約を書き込みます
            (rules_root / "00_project_charter" / "03_documentation_standard.md").write_text(std_empty_svg_table, encoding="utf-8")
            # 終了コード2で遮断されることを確認します
            self.assertEqual(MODULE.main(["--docs-root", str(root / "docs"), "--rules-root", str(rules_root)]), 2)

    # @test TEST-UT-076 AC-5: SVG安全性（DTD/危険要素/CSS/URI/サイズ/パス脱出）および部品ID双方向検証
    def test_wireframe_svg_security_and_component_sync(self):
        # 一時ディレクトリ上でSVG異常系を網羅検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 基準パスを取得します
            root = Path(tmp)
            # 正常雛形を作成します
            spec_path = self._build_valid_screen_spec(root)
            # SVG格納ディレクトリを取得します
            wf_dir = root / "docs" / "03_detail_design" / "assets" / "wireframes"
            # 正本規約表から動的読込した静的SVG禁止要素集合を取得します
            forbidden_svg_tags = MODULE.read_rule_table(
                REPO_ROOT / "docs" / "00_project_charter" / "03_documentation_standard.md",
                "静的SVG禁止要素リスト",
            )
            # 9種の禁止要素が正本規約表から正しく読み込まれることを確認します
            self.assertEqual(
                forbidden_svg_tags,
                {"script", "foreignobject", "animate", "animatetransform", "animatemotion", "set", "iframe", "embed", "object"},
            )
            # 各種危険SVGサンプルを検証します（set / animateTransform / animateMotion / xlink:href 個別含む）
            unsafe_samples = [
                '<!DOCTYPE svg [<!ENTITY xxe "bad">]><svg xmlns="http://www.w3.org/2000/svg"><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><animate/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><animateTransform attributeName="transform" type="rotate"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><animateMotion path="M0,0 L10,10"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><set attributeName="x" to="10"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><iframe/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><embed/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><object/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg" onload="x()"><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><a href="https://example.com"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><a xlink:href="https://example.com"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><style>@import url(https://x);</style><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><rect style="fill:url(https://x)"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><rect fill="data:image/png;base64,AA"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><a href="javascript:alert(1)"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><a href="vbscript:msg"/><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg"><text>' + HOST_PATH + '</text><g data-component-id="SCR-001-C01"/></svg>',
                '<svg xmlns="http://www.w3.org/2000/svg" unclosed',
                '<html xmlns="http://www.w3.org/1999/xhtml"><g data-component-id="SCR-001-C01"/></html>',
            ]
            # 全危険サンプルが [SCR-SVG-UNSAFE] で遮断されることを確認します
            for sample in unsafe_samples:
                # 1画面目SVGを上書きします
                (wf_dir / "scr-001.svg").write_text(sample, encoding="utf-8")
                # 検証を実行します
                errs, _ = MODULE.validate_wireframe_svg("SCR-001", "./assets/wireframes/scr-001.svg", spec_path.parent, forbidden_svg_tags)
                # [SCR-SVG-UNSAFE] 検出を確認します
                self.assertTrue(any("[SCR-SVG-UNSAFE]" in e for e in errs), sample[:60])
            # 0バイトおよび524,289バイト境界を検証します
            (wf_dir / "scr-001.svg").write_bytes(b"")
            # 0バイトSVGを検証します
            errs_0, _ = MODULE.validate_wireframe_svg("SCR-001", "./assets/wireframes/scr-001.svg", spec_path.parent, forbidden_svg_tags)
            # [SCR-SVG-UNSAFE] 検出を確認します
            self.assertTrue(any("[SCR-SVG-UNSAFE]" in e for e in errs_0))
            # 上限超過サイズ（524,289バイト）SVGを書き込みます
            (wf_dir / "scr-001.svg").write_bytes(b"a" * 524289)
            # サイズ上限超過SVGを検証します
            errs_big, _ = MODULE.validate_wireframe_svg("SCR-001", "./assets/wireframes/scr-001.svg", spec_path.parent, forbidden_svg_tags)
            # [SCR-SVG-UNSAFE] 検出を確認します
            self.assertTrue(any("[SCR-SVG-UNSAFE]" in e for e in errs_big))
            # AC-3: XML構文エラー・0バイト・禁止要素(<script>)時に [SCR-SVG-COMP-MISSING] 二次ノイズが0件であることを検証します
            for noisy_svg in (
                '<svg xmlns="http://www.w3.org/2000/svg" unclosed',
                "",
                '<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
            ):
                # 1画面目SVGを異常SVGへ差し替えます
                self._build_valid_screen_spec(root, svg_001=noisy_svg)
                # 全体検証を実行します
                errs_noisy, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
                # [SCR-SVG-UNSAFE] 検出と二次ノイズ0件を確認します
                self.assertTrue(any(e.startswith("[SCR-SVG-UNSAFE]") for e in errs_noisy), errs_noisy)
                # 部品不足エラーの二次ノイズが0件であることを確認します
                self.assertFalse(any("[SCR-SVG-COMP-MISSING]" in e for e in errs_noisy), errs_noisy)
            # パストラバーサル（%2e%2e）・別画面SVGリンクを検証します
            errs_trav, _ = MODULE.validate_wireframe_svg("SCR-001", "./assets/wireframes/%2e%2e/scr-001.svg", spec_path.parent, forbidden_svg_tags)
            # パストラバーサル遮断を確認します
            self.assertTrue(any("[SCR-SVG-MISSING]" in e for e in errs_trav))
            # 別画面SVGリンクを検証します
            errs_wrong, _ = MODULE.validate_wireframe_svg("SCR-001", "./assets/wireframes/scr-002.svg", spec_path.parent, forbidden_svg_tags)
            # 別画面リンク遮断を確認します
            self.assertTrue(any("[SCR-SVG-MISSING]" in e for e in errs_wrong))
            # シンボリックリンクによる基準ディレクトリ外脱出を検証します
            outside_svg = root / "outside.svg"
            # 基準ディレクトリ外へダミーSVGを作成します
            outside_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><g data-component-id="SCR-001-C01"/></svg>', encoding="utf-8")
            # 差し替え対象リンクパスを取得します
            link_svg = wf_dir / "scr-001.svg"
            # 既存SVGを削除します
            link_svg.unlink()
            # OS権限に応じてシンボリックリンク脱出テストを試行します
            try:
                # 基準外へのシンボリックリンクを作成します
                link_svg.symlink_to(outside_svg)
                # シンボリックリンクSVGを検証します
                errs_sym, _ = MODULE.validate_wireframe_svg("SCR-001", "./assets/wireframes/scr-001.svg", spec_path.parent, forbidden_svg_tags)
                # [SCR-SVG-MISSING] 遮断を確認します
                self.assertTrue(any("[SCR-SVG-MISSING]" in e for e in errs_sym))
            except OSError:
                pass
            finally:
                # 検証用シンボリックリンクを後片付けして後続テストの通常ファイル書き込みへ影響させません
                if link_svg.is_symlink() or link_svg.exists():
                    link_svg.unlink()
            # 部品ID欠落・余剰・規約外・重複を検証します
            self._build_valid_screen_spec(
                root,
                svg_001='<svg xmlns="http://www.w3.org/2000/svg"><g data-component-id="SCR-001-C99"/><g data-component-id="SCR-001-C99"/><g data-component-id="BAD"/></svg>',
            )
            errs_comp, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            joined_comp = "\n".join(errs_comp)
            self.assertIn("[SCR-SVG-COMP-MISSING]", joined_comp)
            self.assertIn("[SCR-SVG-COMP-EXTRA]", joined_comp)

    # @test TEST-UT-076 TEST-IT-057 AC-4/AC-5: 遷移定義アトミック性・方向付きタプル双方向一致・GUIクロスチェック
    def test_screen_transitions_and_gui_cross_ref(self):
        # 一時ディレクトリ上で遷移違反とGUI乖離を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 基準パスを取得します
            root = Path(tmp)
            # 正常雛形を作成します
            spec_path = self._build_valid_screen_spec(root)
            # 遷移違反（不正予約語・複数混在・逆向き矢印・欠落）を注入します
            orig = spec_path.read_text(encoding="utf-8")
            broken = orig.replace("`KEY:PageNext`", "`BAD_TOKEN`")
            broken = broken.replace("    SCR_001 --> SCR_002 : TRN-001 遷移\n", "    SCR_002 --> SCR_001 : TRN-001 遷移\n", 1)
            broken = broken.replace("    SCR_002 --> [*] : TRN-002 終了\n", "")
            spec_path.write_text(broken, encoding="utf-8")
            errs, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            joined = "\n".join(errs)
            self.assertIn("[SCR-TRN-INVALID]", joined)
            self.assertIn("[SCR-TRN-MISSING]", joined)
            self.assertIn("[SCR-TRN-EXTRA]", joined)
            # GUIクロスチェック（正常およびドリフト注入）を検証します
            gui_dir = root / "gui"
            # 一時guiディレクトリを作成します
            gui_dir.mkdir()
            # 正常IDと未定義IDを含むHTMLを書き出します
            (gui_dir / "index.html").write_text('<div data-screen-id="SCR-001"></div><div data-screen-id="SCR-099"></div>', encoding="utf-8")
            # 正常遷移と未定義遷移を含むJSを書き出します
            (gui_dir / "app.js").write_text('openDrawer("scr-002"); openDrawer("scr-099");', encoding="utf-8")
            # 正常仕様書を再生成します
            self._build_valid_screen_spec(root)
            # 全体検証を実行します
            errs_gui, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            # エラー一覧を連結します
            joined_gui = "\n".join(errs_gui)
            # 未定義data-screen-idの検出を確認します
            self.assertIn("[SCR-TRN-INVALID]", joined_gui)
            # 未記載openDrawer遷移先の検出を確認します
            self.assertIn("[SCR-TRN-MISSING]", joined_gui)
            # AC-5: 正規表現リテラル内クォート耐性・コメント/文字列除外・openDrawer単一経路を検証します
            js_non_call = "\n".join([
                # 正規表現内クォートを含むHTMLエスケープ行です
                'const esc = s => s.replace(/"/g, "&quot;").replace(/\'/g, "&#39;");',
                # ダブルスラッシュを含むURL文字列です
                'const url = "https://example.com";',
                # 除算演算子を含む数値式です
                'const ratio = 10 / 2;',
                # 単一行コメント内の擬似呼び出しです
                '// openDrawer("scr-013");',
                # ブロックコメント内の擬似呼び出しです
                '/* openDrawer("scr-013"); */',
                # 文字列リテラル内の擬似呼び出しです
                'const label = "openDrawer(\'scr-013\')";',
                # 未呼出の旧固有関数定義です
                'async function openRawTelemetryDrawer(tab) { return tab; }',
            ])
            # 非実呼出ケースのJSファイルを書き込みます
            (gui_dir / "app.js").write_text(js_non_call, encoding="utf-8")
            # クロスチェックを実行します
            errs_no_call = MODULE.check_gui_screen_cross_ref(root, {"screens": {"SCR-001", "SCR-099"}, "dest_screens": {"SCR-002"}})
            # 非実呼出では [SCR-TRN-MISSING] が0件であることを確認します
            self.assertEqual(errs_no_call, [])
            # 通常モードのコメント除去を実行します
            stripped_js = MODULE.strip_js_comments(js_non_call)
            # 文字列内URLが破壊されないことを確認します
            self.assertIn('"https://example.com"', stripped_js)
            # 除算演算子が破壊されないことを確認します
            self.assertIn("10 / 2", stripped_js)
            # 実呼出を追加したJSファイルを書き込みます
            (gui_dir / "app.js").write_text(js_non_call + '\nawait openDrawer("scr-013");\n', encoding="utf-8")
            # クロスチェックを再実行します
            errs_with_call = MODULE.check_gui_screen_cross_ref(root, {"screens": {"SCR-001", "SCR-099"}, "dest_screens": {"SCR-002"}})
            # 検出件数がちょうど1件であることを確認します
            self.assertEqual(len(errs_with_call), 1)
            # [SCR-TRN-MISSING] であることを確認します
            self.assertIn("[SCR-TRN-MISSING]", errs_with_call[0])
            # SCR-013 が指摘されていることを確認します
            self.assertIn("SCR-013", errs_with_call[0])

    # @test TEST-UT-076 AC-2: Mermaid4境界（flowchart TD/空/未閉じ・異種/複数）と二次ノイズ抑止
    def test_mermaid_boundaries_and_noise_suppression(self):
        # 一時ディレクトリ上で2.1および3.1.4の各境界異常を検証します
        with tempfile.TemporaryDirectory() as tmp:
            # 基準パスを取得します
            root = Path(tmp)
            # 正常仕様書を構築します
            spec_path = self._build_valid_screen_spec(root)
            # 正常本文を控えます
            orig = spec_path.read_text(encoding="utf-8")
            # 2.1 の置換対象ブロックを定義します
            target_21 = "```mermaid\nstateDiagram-v2\n    [*] --> SCR_001\n    SCR_001 --> SCR_002 : TRN-001 遷移\n    SCR_002 --> [*] : TRN-002 終了\n```"
            # 3.1.4 の置換対象ブロックを定義します
            target_314 = "```mermaid\nstateDiagram-v2\n    SCR_001 --> SCR_002 : TRN-001 遷移\n```"
            # 4境界異常パターンを定義します
            bad_blocks = [
                # 別記法（flowchart TD）開始
                "```mermaid\nflowchart TD\n    SCR_001 --> SCR_002\n```",
                # 空白行のみの空ブロック
                "```mermaid\n   \n```",
                # 異種フェンス終了
                "```mermaid\nstateDiagram-v2\n    SCR_001 --> SCR_002 : TRN-001 遷移\n~~~",
                # 複数Mermaidブロック混在
                "```mermaid\nstateDiagram-v2\n    SCR_001 --> SCR_002 : TRN-001 遷移\n```\n```mermaid\nstateDiagram-v2\n    SCR_002 --> [*] : TRN-002 終了\n```",
            ]
            # 2.1 と 3.1.4 の双方で全4境界異常が連鎖抑止されることを確認します
            for target_block in (target_21, target_314):
                # 各異常パターンを差し替えて実行します
                for bad_block in bad_blocks:
                    # 異常ブロックへ差し替えます
                    spec_path.write_text(orig.replace(target_block, bad_block, 1), encoding="utf-8")
                    # CLI終了コードが1であることを確認します
                    self.assertEqual(MODULE.main(["--docs-root", str(root / "docs"), "--rules-root", str(REPO_ROOT / "docs")]), 1)
                    # エラー詳細を取得します
                    errs, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
                    # 連結文字列を作成します
                    joined = "\n".join(errs)
                    # [SCR-TRN-INVALID] 検出を確認します
                    self.assertIn("[SCR-TRN-INVALID]", joined, bad_block)
                    # エッジ構文不正の二次ノイズが0件であることを確認します
                    self.assertNotIn("エッジ構文不正", joined, bad_block)
                    # [SCR-TRN-MISSING] の二次ノイズが0件であることを確認します
                    self.assertNotIn("[SCR-TRN-MISSING]", joined, bad_block)
                    # [SCR-TRN-EXTRA] の二次ノイズが0件であることを確認します
                    self.assertNotIn("[SCR-TRN-EXTRA]", joined, bad_block)
            # 真のEOF未閉じMermaidブロックの挙動（二次遷移エラー0件）を検証します
            eof_unclosed = orig.split("### 3.2.4 画面遷移図")[0] + "### 3.2.4 画面遷移図\n```mermaid\nstateDiagram-v2\n    SCR_001 --> SCR_002 : TRN-001 遷移\n"
            # EOF未閉じ仕様書を書き込みます
            spec_path.write_text(eof_unclosed, encoding="utf-8")
            # 検査を実行します
            errs_eof, _ = MODULE.check_docs(root / "docs", REPO_ROOT / "docs")
            # エラー文字列を連結します
            joined_eof = "\n".join(errs_eof)
            # [SCR-TRN-INVALID] 検出を確認します
            self.assertIn("[SCR-TRN-INVALID]", joined_eof)
            # エッジ構文不正の二次ノイズが0件であることを確認します
            self.assertNotIn("エッジ構文不正", joined_eof)
            # [SCR-TRN-MISSING] の二次ノイズが0件であることを確認します
            self.assertNotIn("[SCR-TRN-MISSING]", joined_eof)
            # [SCR-TRN-EXTRA] の二次ノイズが0件であることを確認します
            self.assertNotIn("[SCR-TRN-EXTRA]", joined_eof)

    # @test TEST-ST-070 AC-3/AC-4: 実リポジトリ全13画面SVG・遷移定義・実GUIクロスチェック総合合格
    def test_repository_screen_wireframes_complete(self):
        # ワイヤーフレーム格納ディレクトリを確認します
        wf_dir = REPO_ROOT / "docs" / "03_detail_design" / "assets" / "wireframes"
        # scr-001.svg〜scr-013.svg の全13件が存在することを検証します
        expected = [f"scr-{i:03d}.svg" for i in range(1, 14)]
        actual = sorted(p.name for p in wf_dir.glob("*.svg"))
        self.assertEqual(actual, expected)
        # 実リポジトリ全体で構文検査（SVG・遷移タプル・GUIクロスチェック含む）が終了コード0であることを確認します
        self.assertEqual(MODULE.main(["--docs-root", str(REPO_ROOT / "docs"), "--rules-root", str(REPO_ROOT / "docs")]), 0)

    # @test TEST-UT-077 AC-2/AC-3: 見出し直後の厳密な空行1行規則の正常・異常・境界検証
    def test_heading_blank_line_unit(self):
        # 0行（密着）・2行以上・1行正常・連続見出し・コードブロック・Frontmatter・EOF を含む本文を組み立てます
        lines = [
            "---",
            "# frontmatter comment",
            "title: sample",
            "---",
            "",
            "# 1 正常章",
            "",
            "## 1.1 正常節",
            "",
            "本文",
            "### 1.1.1 密着本文",
            "密着している",
            "#### 1.1.1.1 密着表",
            "| a | b |",
            "##### 1.1.1.1.1 過剰空行",
            "",
            "",
            "空行2行の後ろ",
            "```markdown",
            "# code comment",
            "## no blank needed",
            "```",
            "###### 1.1.1.1.1.1 EOF末尾見出し",
        ]
        # Frontmatter 終了位置とフェンスフラグを算出します
        _, start = MODULE.parse_frontmatter(lines)
        flags = MODULE.compute_fence_flags(lines, start)
        # 空行規則検査を実行します
        errs = MODULE.check_heading_blank_lines(lines, start, flags, "sample.md")
        # 密着2件＋過剰空行1件の計3件のみが [HDG-BLANKLINE] として検出されることを検証します
        self.assertEqual(len(errs), 3, errs)
        self.assertTrue(all(e.startswith("[HDG-BLANKLINE] sample.md:") for e in errs), errs)
        self.assertIn(":11 ", errs[0])
        self.assertIn(":13 ", errs[1])
        self.assertIn(":15 ", errs[2])

    # @test TEST-IT-058 AC-2/AC-4: check_docs が運用テンプレートへ空行規則のみ単独適用すること
    def test_operational_templates_blank_line_only(self):
        # 正常な運用テンプレート・空行欠落の運用テンプレート・対象外バックログを用意します
        files = {
            "templates/tpl_95_issue_completion_comment.md": "## 1. 解説\n\n### 背景\n\n{{EXPLANATION_BACKGROUND}}\n",
            "templates/tpl_98_pbi_template.md": "---\npbi_id: \"PBI-001\"\n---\n\n# タイトル\n本文密着\n",
            "backlog/done/PBI-001.md": "# 過去記録\n密着でも対象外\n",
        }
        # 検査を実行します
        errors, _ = run_check(files)
        # 運用テンプレートの密着1件のみが検出され、FM/CH1/HDG-FORMAT や backlog/done の誤検出がないことを検証します
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("[HDG-BLANKLINE] templates/tpl_98_pbi_template.md:5", errors[0])

    # @test TEST-ST-071 AC-4/AC-5: 実リポジトリ対象49ファイルで見出し直後空行違反が0件であること
    def test_repository_heading_blank_lines_complete(self):
        # 実リポジトリで check_docs を実行します
        errors, stats = MODULE.check_docs(REPO_ROOT / "docs", REPO_ROOT / "docs")
        # 違反0件かつ対象図書37件であることを検証します
        self.assertEqual((errors, stats["doc_syntax_files"]), ([], 38), errors)
        # 運用テンプレート12ファイルが実在することも確認します
        op_templates = sorted(
            p.relative_to(REPO_ROOT / "docs").as_posix()
            for p in (REPO_ROOT / "docs" / "templates").glob("tpl_*.md")
            if MODULE.OP_TEMPLATE_RE.match(p.relative_to(REPO_ROOT / "docs").as_posix())
        )
        self.assertEqual(len(op_templates), 12, op_templates)


# スクリプトとして実行された場合にテストを開始します
if __name__ == "__main__":
    # テストを実行します
    unittest.main()
