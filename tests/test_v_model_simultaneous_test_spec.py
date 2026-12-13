# @spec REQ-FNC-009-AC10, REQ-FNC-013-AC19
# @test TEST-UT-030, TEST-IT-026, TEST-ST-038
# unittest モジュールを読み込みます
import json
# 正規表現モジュールを読み込みます
import re
# システムパス操作モジュールを読み込みます
import sys
# 単体テストフレームワークを読み込みます
import unittest
# パス操作クラスを読み込みます
from pathlib import Path

# リポジトリルートディレクトリを解決します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scripts ディレクトリをモジュール検索パスへ追加します
if str(REPO_ROOT / "scripts") not in sys.path:
    # scripts パスを先頭へ挿入します
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

# デーモン設定およびワーカーテンプレート解決関数を読み込みます
import autonomous_daemon


# Stage B V字モデル同時編集統制を検証するテストクラスを定義します
class TestVModelSimultaneousTestSpec(unittest.TestCase):
    # TEST-UT-030: ガバナンス文書およびスキル群のV字モデル同時編集規定・同期を検証します
    def test_v_model_simultaneous_editing_rules_and_governance_sync(self) -> None:
        # AGENTS.md の本文を読み込みます
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # GEMINI.md の本文を読み込みます
        gemini_text = (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8")
        # AGENTS.md と GEMINI.md が完全一致することを確認します
        self.assertEqual(agents_text, gemini_text)

        # ipa-process-gate.md のバイト長を取得します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        # 24,000バイト上限以内であることを確認します
        self.assertLessEqual(len(gate_path.read_bytes()), 24000)

        # 工程統制ルール本文を読み込みます
        gate_text = gate_path.read_text(encoding="utf-8")
        # V字モデル同時編集の必須フレーズを検証します
        for required in (
            "TEST-ST-*",
            "TEST-IT-*",
            "TEST-UT-*",
            "同時編集",
            "設計図書・対応テスト仕様書",
            "双方",
            "テスト実装・実行",
        ):
            # 必須文言が工程統制ルールに含まれることを確認します
            self.assertIn(required, gate_text)

        # 全関連スキルおよびセットアップガイドの存在と記述を検証します
        doc_expectations = {
            "AGENTS.md": ["TEST-ST-*", "TEST-IT-*", "TEST-UT-*", "同時編集"],
            "GEMINI.md": ["TEST-ST-*", "TEST-IT-*", "TEST-UT-*", "同時編集"],
            "IPA_FRAMEWORK_SETUP.md": ["TEST-ST-*", "TEST-IT-*", "TEST-UT-*", "同時編集"],
            ".agents/skills/ipa-pbi-orchestrator/SKILL.md": ["TEST-ST-*", "TEST-IT-*", "TEST-UT-*", "同時編集", "双方"],
            ".agents/skills/ipa-requirements-analyst/SKILL.md": ["[B1-Req]", "TEST-ST-*", "同時編集"],
            ".agents/skills/ipa-system-architect/SKILL.md": ["[B2-Arch]", "TEST-IT-*", "同時編集"],
            ".agents/skills/ipa-detail-designer/SKILL.md": ["[B3-Detail]", "TEST-UT-*", "同時編集"],
            ".agents/skills/ipa-qa-engineer/SKILL.md": ["[B1-Req]", "[B2-Arch]", "[B3-Detail]", "[B5-Test]", "同時編集"],
        }
        # 各対象ファイルについて必須文言を確認します
        for rel_path, tokens in doc_expectations.items():
            # 対象ファイルを読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # 各必須トークンが含まれることを検証します
            for token in tokens:
                # トークンが存在することを確認します
                self.assertIn(token, content, f"{rel_path} に {token} が不足しています")

    # TEST-IT-026: 全4プロバイダの stage_b テンプレート同期とV字モデル指示反映を検証します
    def test_four_provider_stage_b_templates_v_model_sync(self) -> None:
        # autonomous_config.json を読み込みます
        cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # Python 側の既定プロバイダ定義を取得します
        py_providers = autonomous_daemon.get_default_agent_providers()
        # JSON と Python のプロバイダ定義が完全一致することを確認します
        self.assertEqual(cfg["daemon"]["agent_providers"], py_providers)

        # 全4プロバイダについてテンプレート解決を検証します
        for provider in ("antigravity", "claude-code", "github-copilot", "local-llm"):
            # ワーカーコマンドテンプレートを解決します
            cmds = autonomous_daemon.resolve_worker_command_templates(REPO_ROOT, provider)
            # stage_b コマンド文字列を取り出します
            stage_b_cmd = cmds["stage_b"]
            # V字モデル同時編集の必須指示が含まれることを確認します
            for phrase in (
                "[B1-Req]=要件+総合テスト仕様",
                "[B2-Arch]=方式設計+結合テスト仕様",
                "[B3-Detail]=詳細設計+単体テスト仕様",
                "[B5-Test]=テスト実装・実行・成績書",
            ):
                # 必須指示が含まれることを検証します
                self.assertIn(phrase, stage_b_cmd, f"{provider} の stage_b に {phrase} が不足しています")

    # TEST-ST-038: 旧矛盾記述の非残存および全変更ファイルの Q-09 衛生を検証します
    def test_no_legacy_b5_only_contradiction_and_q09_hygiene(self) -> None:
        # ipa-qa-engineer/SKILL.md から旧来の後置タイミング表現が除去されていることを確認します
        qa_skill = (REPO_ROOT / ".agents" / "skills" / "ipa-qa-engineer" / "SKILL.md").read_text(encoding="utf-8")
        # 旧表現が残っていないことを検証します
        for legacy_phrase in ("詳細設計の完了前", "方式設計の完了前", "要件定義の完了前"):
            # 旧表現が除去されていることを確認します
            self.assertNotIn(legacy_phrase, qa_skill)

        # Q-09 検査対象の変更ファイルを列挙します
        target_files = [
            ".agents/rules/ipa-process-gate.md",
            "AGENTS.md",
            "GEMINI.md",
            "IPA_FRAMEWORK_SETUP.md",
            ".agents/skills/ipa-pbi-orchestrator/SKILL.md",
            ".agents/skills/ipa-requirements-analyst/SKILL.md",
            ".agents/skills/ipa-system-architect/SKILL.md",
            ".agents/skills/ipa-detail-designer/SKILL.md",
            ".agents/skills/ipa-qa-engineer/SKILL.md",
            "scripts/autonomous_config.json",
            "scripts/autonomous_daemon.py",
            "docs/01_requirements/01_requirements_specification.md",
            "docs/03_detail_design/03_program_specification.md",
            "docs/04_test/01_test_specification.md",
            "docs/04_test/02_test_report.md",
            "docs/05_traceability/01_traceability_matrix.md",
            "tests/test_v_model_simultaneous_test_spec.py",
        ]
        # ホスト絶対パス（例示プレースホルダ除外）およびハングル文字の検出正規表現を定義します
        abs_path_re = re.compile("(" + "/Users" + r"/(?!\.\.\.)|" + "/home" + r"/(?!\.\.\.)|C:\\\\(?!path\\\\to\\\\)[A-Za-z0-9_.-]+)")
        # ハングル文字範囲の正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7af]")
        # 全対象ファイルを走査して違反が0件であることを確認します
        for rel_path in target_files:
            # ファイルパスを解決します
            fpath = REPO_ROOT / rel_path
            # ファイルが存在する場合のみ検査します
            if fpath.exists():
                # テキストを読み込みます
                text = fpath.read_text(encoding="utf-8")
                # ホスト絶対パスが含まれないことを確認します
                self.assertIsNone(abs_path_re.search(text), f"{rel_path} にホスト絶対パスが混入しています")
                # ハングル文字が含まれないことを確認します
                self.assertIsNone(hangul_re.search(text), f"{rel_path} にハングル文字が混入しています")


# スクリプト直接実行時のエントリーポイントを定義します
if __name__ == "__main__":
    # テストスイートを実行します
    unittest.main()
