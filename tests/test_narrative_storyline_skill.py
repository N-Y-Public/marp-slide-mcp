#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立てスキル・プロンプトの自動検証テスト。

対象テストID:
  - TEST-IT-008: SKILL.md、slide_patterns.md、および mcp_slide_generator.md におけるマクロ・ナラティブ章立て規則とミクロQ&A連鎖・Bad/Good対比表定義の結合テスト
  - TEST-ST-018: sample_deck_payload.json におけるナラティブQ&A連鎖構成および generate_slide_deck 入力スキーマ適合性の総合テスト
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# JSONデータのパースおよびシリアライズ用モジュールをインポートします
import json
# OS環境変数操作用モジュールをインポートします
import os
# 外部プロセス実行モジュールをインポートします
import subprocess
# 単体テストフレームワークをインポートします
import unittest
# ファイルパス操作クラスをインポートします
from pathlib import Path

# リポジトリのルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]


# @test TEST-IT-008
# スキルおよびプロンプトにおけるナラティブ章立て・ページ間Q&A連鎖規則の結合テストクラスです
class TestNarrativeStorylineSkillIntegration(unittest.TestCase):
    """PBI-026 AC-1: SKILL.md、slide_patterns.md、mcp_slide_generator.md のナラティブ規則を検証する結合テスト。"""

    # AC-1: マクロ・ナラティブ構成規則（全体結論起点＋Why/What/How/Impact展開）が明記されていることを検証します
    def test_macro_narrative_outline_rules_in_skill_and_prompt(self) -> None:
        """SKILL.md および mcp_slide_generator.md に全体結論起点とWhy/What/How/Impact章立て規則が存在することを検証します。"""
        # SKILL.md のファイルパスを定義します
        skill_path = REPO_ROOT / ".agents" / "skills" / "marp-slides" / "SKILL.md"
        # プロンプトテンプレートのファイルパスを定義します
        prompt_path = REPO_ROOT / "prompts" / "mcp_slide_generator.md"
        # SKILL.md が存在することを検証します
        self.assertTrue(skill_path.is_file(), "SKILL.md must exist")
        # プロンプトテンプレートが存在することを検証します
        self.assertTrue(prompt_path.is_file(), "mcp_slide_generator.md must exist")

        # SKILL.md の全文をUTF-8で読み込みます
        skill_text = skill_path.read_text(encoding="utf-8")
        # プロンプトテンプレートの全文をUTF-8で読み込みます
        prompt_text = prompt_path.read_text(encoding="utf-8")

        # SKILL.md に全体結論（Governing Thought / Core Message）の提示規則が含まれることを検証します
        self.assertIn("Governing Thought", skill_text)
        # SKILL.md に書き手都合（作業順・苦労順）の排除が明記されていることを検証します
        self.assertIn("作業順・苦労順", skill_text)
        # SKILL.md の Step 1 に聴衆の大局的疑問（Why / What / How / Impact）が含まれることを検証します
        for phase_keyword in ("Why", "What", "How", "Impact"):
            # 各フェーズキーワードが存在することを検証します
            self.assertIn(phase_keyword, skill_text)

        # プロンプトテンプレートにも全体結論（Governing Thought）の提示規則が含まれることを検証します
        self.assertIn("Governing Thought", prompt_text)
        # プロンプトテンプレートに書き手都合の羅列禁止が明記されていることを検証します
        self.assertIn("作業時系列順", prompt_text)
        # プロンプトテンプレートの # Steps に Why → What → How → Impact の展開規則が含まれることを検証します
        for phase_keyword in ("Why", "What", "How", "Impact"):
            # 各フェーズキーワードが存在することを検証します
            self.assertIn(phase_keyword, prompt_text)
        # 小説調・情緒的な文体を排しビジネス・コンサルティング標準を維持する旨が明記されていることを検証します
        self.assertIn("小説調", prompt_text)

    # AC-2: ミクロ視点のページ間Q&A連鎖規則および書き手目線（Bad例）対聴衆疑問駆動（Good例）対比表を検証します
    def test_micro_qa_chaining_and_comparison_reference(self) -> None:
        """SKILL.md、slide_patterns.md、mcp_slide_generator.md にページ間Q&A連鎖とBad/Good対比表が定義されていることを検証します。"""
        # SKILL.md のパスを定義します
        skill_path = REPO_ROOT / ".agents" / "skills" / "marp-slides" / "SKILL.md"
        # slide_patterns.md のパスを定義します
        patterns_path = REPO_ROOT / ".agents" / "skills" / "marp-slides" / "references" / "slide_patterns.md"
        # プロンプトテンプレートのパスを定義します
        prompt_path = REPO_ROOT / "prompts" / "mcp_slide_generator.md"

        # slide_patterns.md が存在することを検証します
        self.assertTrue(patterns_path.is_file(), "slide_patterns.md must exist")

        # 各ファイルのテキストをUTF-8で読み込みます
        skill_text = skill_path.read_text(encoding="utf-8")
        # パターンリファレンスのテキストを読み込みます
        patterns_text = patterns_path.read_text(encoding="utf-8")
        # プロンプトのテキストを読み込みます
        prompt_text = prompt_path.read_text(encoding="utf-8")

        # SKILL.md に Implicit Listener Question と Answer の連鎖が定義されていることを検証します
        self.assertIn("Implicit Listener Question", skill_text)
        # SKILL.md に Question-Answer Chaining が定義されていることを検証します
        self.assertIn("Question-Answer Chaining", skill_text)

        # プロンプトテンプレートにページ間Q&A連鎖（Question-Answer Chaining）が定義されていることを検証します
        self.assertIn("Question-Answer Chaining", prompt_text)
        # プロンプトテンプレートに Implicit Listener Question が定義されていることを検証します
        self.assertIn("Implicit Listener Question", prompt_text)

        # slide_patterns.md に書き手目線（Bad例）と聴衆疑問駆動（Good例）の対比表が含まれることを検証します
        self.assertIn("Bad例", patterns_text)
        # Good例が含まれることを検証します
        self.assertIn("Good例", patterns_text)
        # 具体的なマルチスライドQ&A連鎖例（Q1〜Q4）が含まれることを検証します
        self.assertIn("Q1 (Why)", patterns_text)
        # Q2が含まれることを検証します
        self.assertIn("Q2 (What)", patterns_text)
        # Q3が含まれることを検証します
        self.assertIn("Q3 (Why this option?)", patterns_text)
        # Q4が含まれることを検証します
        self.assertIn("Q4 (How & Risk)", patterns_text)


# @test TEST-ST-018
# サンプルスライドデッキ定義のナラティブQ&A連鎖およびスキーマ適合性の総合テストクラスです
class TestNarrativeSamplePayloadSystem(unittest.TestCase):
    """PBI-026 AC-2: sample_deck_payload.json のナラティブQ&A連鎖構造およびMCP生成スキーマ適合性を検証する総合テスト。"""

    # AC-3: sample_deck_payload.json の構造・Q&A連鎖・generateSlideDeck互換性を検証します
    def test_sample_deck_payload_narrative_flow_and_schema(self) -> None:
        """sample_deck_payload.json が全体結論→Why→What→比較評価→How&ImpactのQ&A連鎖を持ちスキーマに適合することを検証します。"""
        # サンプルペイロードJSONのパスを定義します
        sample_path = REPO_ROOT / ".agents" / "skills" / "marp-slides" / "examples" / "sample_deck_payload.json"
        # ファイルが存在することを検証します
        self.assertTrue(sample_path.is_file(), "sample_deck_payload.json must exist")

        # JSONファイルをパースします
        payload = json.loads(sample_path.read_text(encoding="utf-8"))
        # normalSlides 配列を取得します
        slides = payload.get("normalSlides", [])
        # 5枚以上のストーリーラインスライドで構成されていることを検証します
        self.assertGreaterEqual(len(slides), 5, "Sample deck must contain at least 5 narrative slides")

        # 1枚目（冒頭スライド）に全体結論（エグゼクティブサマリ）が配置されていることを検証します
        self.assertIn("エグゼクティブサマリ", slides[0]["pageTitle"])
        # 1枚目に次ページへの聴衆疑問（なぜ現行体制のままでは達成できないのか）が明示されていることを検証します
        self.assertIn("次頁への聴衆疑問", slides[0]["source"])

        # 2枚目が1枚目の疑問に対する回答（Why: 現状の構造的課題）となっていることを検証します
        self.assertIn("Why", slides[1]["pageTitle"])
        # 2枚目の claim が根本原因を回答していることを検証します
        self.assertIn("根本原因", slides[1]["claim"])
        # 2枚目に次ページへの聴衆疑問が明示されていることを検証します
        self.assertIn("次頁への聴衆疑問", slides[1]["source"])

        # 3枚目が2枚目の疑問に対する回答（What: ターゲットアーキテクチャ）となっていることを検証します
        self.assertIn("What", slides[2]["pageTitle"])
        # 3枚目に次ページへの聴衆疑問が明示されていることを検証します
        self.assertIn("次頁への聴衆疑問", slides[2]["source"])

        # 4枚目が3枚目の疑問に対する回答（Why This Option: ソリューション比較評価）となっていることを検証します
        self.assertIn("Why This Option", slides[3]["pageTitle"])
        # 4枚目に次ページへの聴衆疑問が明示されていることを検証します
        self.assertIn("次頁への聴衆疑問", slides[3]["source"])

        # 5枚目が4枚目の疑問に対する回答（How & Impact: 段階的移行ロードマップとリスク統制）となっていることを検証します
        self.assertIn("How & Impact", slides[4]["pageTitle"])
        # 5枚目の claim に業務停止ゼロ・段階的移行の回答が含まれることを検証します
        self.assertIn("段階的移行", slides[4]["claim"])

        # Node.js 経由でビルド済みMCPサーバーのスライド生成検証を実行し、スキーマ適合性を確認します
        json_input = json.dumps(payload, ensure_ascii=False)
        # Node検証スクリプトを構築します
        node_code = f"""
import fs from 'fs';
import './build/index.js';
const payload = {json_input};
if (!payload.titleSlide || !Array.isArray(payload.normalSlides)) {{
  process.exit(1);
}}
for (const s of payload.normalSlides) {{
  if (!s.pageTitle || !s.claim) {{
    process.exit(2);
  }}
  const hasBody = Boolean(s.bodyContent || s.twoColumns || s.imageGrid || s.sectionDivider);
  if (!hasBody) {{
    process.exit(3);
  }}
}}
process.stdout.write('SCHEMA_OK\\n');
"""
        # 環境変数をコピーします
        env = os.environ.copy()
        # Chromiumパスを設定します
        env["CHROME_PATH"] = "/usr/bin/chromium"
        # Nodeプロセスを起動して検証します
        proc = subprocess.run(
            # 実行コマンド引数です
            ["node", "--input-type=module", "-e", node_code],
            # 作業ディレクトリです
            cwd=str(REPO_ROOT),
            # 標準出力・エラーをキャプチャします
            capture_output=True,
            # テキストモードで取得します
            text=True,
            # 環境変数を渡します
            env=env,
        )
        # 終了コードが0であることを検証します
        self.assertEqual(proc.returncode, 0, f"Schema validation failed: {proc.stderr}")
        # SCHEMA_OK が出力されていることを検証します
        self.assertIn("SCHEMA_OK", proc.stdout)


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # 単体・総合テストを実行します
    unittest.main()
