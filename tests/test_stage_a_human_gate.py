#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手動開発モードStage A人間承認ゲート・独立補助レビュー・24H365D工程整合テスト (TEST-UT-010 / TEST-ST-017)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_stage_a_human_gate -v
"""

# 動的モジュール読み込み用ライブラリをインポートします
import importlib.util
# JSONパース用モジュールをインポートします
import json
# システムパス操作用モジュールをインポートします
import sys
# 単体テストフレームワークをインポートします
import unittest
# パス操作用モジュールをインポートします
from pathlib import Path

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをインポート検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))
# 自律開発オーケストレーターモジュールをインポートします
import autonomous_dev_loop  # noqa: E402

# RTM検証スクリプトのパスを定義します
RTM_SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"
# RTM検証モジュールのロード仕様を作成します
RTM_SPEC = importlib.util.spec_from_file_location("verify_rtm", RTM_SCRIPT_PATH)
# RTM検証モジュールオブジェクトを生成します
RTM_MODULE = importlib.util.module_from_spec(RTM_SPEC)
# RTM検証モジュールを実行して読み込みます
RTM_SPEC.loader.exec_module(RTM_MODULE)


# 手動開発モードStage A人間承認ゲートおよび24H365D運用整合性テストクラスを定義します
class StageAHumanGateTest(unittest.TestCase):
    # @test TEST-UT-010 手動開発時の独立セッション補助レビューと人間承認ゲート強制がルール・スキル・同期憲法に明記されていること
    def test_manual_stage_a_human_gate_and_sync_rules(self):
        # AGENTS.mdを読み込みます
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # GEMINI.mdを読み込みます
        gemini_text = (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8")
        # ipa-process-gate.mdのパスを定義します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        # ipa-process-gate.mdを読み込みます
        gate_text = gate_path.read_text(encoding="utf-8")
        # ipa-pbi-orchestrator/SKILL.mdを読み込みます
        orch_text = (REPO_ROOT / ".agents" / "skills" / "ipa-pbi-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
        # IPA_FRAMEWORK_SETUP.mdを読み込みます
        setup_text = (REPO_ROOT / "IPA_FRAMEWORK_SETUP.md").read_text(encoding="utf-8")

        # AGENTS.mdとGEMINI.mdが完全同期していることを検証します
        self.assertEqual(agents_text, gemini_text)
        # ipa-process-gate.mdのサイズがAntigravity上限24,000バイト以下であることを検証します
        self.assertLessEqual(gate_path.stat().st_size, 24000)

        # 各統制ドキュメントに手動モードと24H365Dモードの分岐規定が含まれることを検証します
        for doc_name, text in [
            ("AGENTS.md", agents_text),
            ("ipa-process-gate.md", gate_text),
            ("ipa-pbi-orchestrator/SKILL.md", orch_text),
        ]:
            # 手動開発モードの記載が存在することを検証します
            self.assertIn("手動開発モード", text, f"Missing manual mode rule in {doc_name}")
            # 24H365D自律デーモンモードの記載が存在することを検証します
            self.assertIn("24H365D", text, f"Missing 24H365D mode rule in {doc_name}")
            # 独立セッション補助レビュー規定が存在することを検証します
            self.assertIn("独立セッション", text, f"Missing independent session review rule in {doc_name}")
            # review-gate補助レビューの記載が存在することを検証します
            self.assertIn("review-gate", text, f"Missing review-gate reference in {doc_name}")
            # 人間の明示的承認なしにStage Bへ進まない旨が存在することを検証します
            self.assertIn("Stage B", text, f"Missing Stage B gate in {doc_name}")
            # mainマージは人間判断である旨が存在することを検証します
            self.assertIn("main", text, f"Missing main merge human boundary in {doc_name}")

        # 強制停止（ツール実行停止）の文言がルール・スキル・AGENTSに存在することを検証します
        self.assertIn("必ずツール実行を停止", agents_text)
        # ipa-process-gate.mdにStage B着手禁止の文言が存在することを検証します
        self.assertIn("Stage B着手禁止", gate_text)
        # オーケストレータースキルに人間の承認待ちで停止する規定が存在することを検証します
        self.assertIn("必ずツール実行を停止", orch_text)

        # IPA_FRAMEWORK_SETUP.mdに手動vs24H365Dの工程表・合否判定基準が含まれることを検証します
        self.assertIn("手動開発時 vs 24H365D自律デーモン開発時の工程表・合否判定基準", setup_text)
        # 合否判定手段の記載が含まれることを検証します
        self.assertIn("evaluate_stage_a_to_b_gate", setup_text)

    # @test TEST-ST-017 24H365DのDoD不変性とreview-gate独立審査およびRTM完全整合が維持されていること
    def test_24h_dod_unchanged_and_gate_rtm_audit_passes(self):
        # autonomous_config.jsonを読み込みます
        cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # 24H365D運用時のDoDコマンド配列が変更されていないことを検証します
        self.assertEqual(
            cfg.get("daemon", {}).get("dod_commands"),
            [
                "npm run build",
                "python3 -m unittest discover -s tests -p \"test_*.py\"",
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )

        # PBI-025のファイルパスが存在することを確認します（過去資産の所在検証）
        pbi_025_candidates = list((REPO_ROOT / "docs" / "backlog").glob("**/PBI-025_*.md"))
        # PBI-025が1件存在することを検証します
        self.assertEqual(len(pbi_025_candidates), 1, f"Expected single PBI-025 file, found: {pbi_025_candidates}")
        # 新形式（## 0. 解説付き）準拠PBIであるPBI-050のファイルパスを解決します
        pbi_candidates = list((REPO_ROOT / "docs" / "backlog").glob("**/PBI-050_*.md"))
        # PBI-050が1件存在することを検証します
        self.assertEqual(len(pbi_candidates), 1, f"Expected single PBI-050 file, found: {pbi_candidates}")
        # ゲート検証対象PBIパスを取得します
        pbi_path = pbi_candidates[0]

        # 同一エージェントIDによる自己承認がERR-VAL-005でREJECTされることを検証します
        self.assert_res = autonomous_dev_loop.evaluate_stage_a_to_b_gate(
            pbi_path=pbi_path,
            drafter_agent_id="ROLE-PM",
            reviewer_agent_id="ROLE-PM",
        )
        # 自己承認がREJECTになることを検証します
        self.assertEqual(self.assert_res["decision"], "REJECT")
        # ERR-VAL-005が含まれることを検証します
        self.assertTrue(any("ERR-VAL-005" in v for v in self.assert_res["violations"]))

        # 起票者と異なる独立エージェントIDでの審査がPASSになることを検証します
        pass_res = autonomous_dev_loop.evaluate_stage_a_to_b_gate(
            pbi_path=pbi_path,
            drafter_agent_id="ROLE-PM",
            reviewer_agent_id="ROLE-ARCH",
        )
        # 判定がPASSであることを検証します
        self.assertEqual(pass_res["decision"], "PASS", pass_res)

        # Antigravity構成ファイル群の検証エラーが0件であることを検証します
        agy_errors, checked_count = RTM_MODULE.verify_antigravity_configs(REPO_ROOT)
        # エラー0件を検証します
        self.assertEqual(agy_errors, [], f"Unexpected agy config errors: {agy_errors}")
        # 13件以上検査されることを検証します
        self.assertGreaterEqual(checked_count, 13)


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # テストランナーを実行します
    unittest.main()
