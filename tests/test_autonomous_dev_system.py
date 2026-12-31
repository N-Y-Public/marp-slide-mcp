#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""24H365D自律開発統制・日報（1日3回）・週報（毎週水曜16:00）テンプレート生成および常駐マスターデーモンの自動検証テスト。

対象テストID:
  - TEST-UT-005: Issue優先度選定、Stage A→B別エージェント審査ゲート、非同期フィードバック解析の単体テスト
  - TEST-ST-011: 日報3枠（07:30/11:50/18:00）および毎週水曜16:00週報テンプレート生成・異文字混入ゼロの総合テスト
  - TEST-UT-008: 常駐マスターオーケストレーターの時計監視レポート、日報指示スキャン、独立ワーカー・審査、最大リトライ超過スキップの単体テスト
  - TEST-ST-014: 常駐マスターオーケストレーターによる複数Issue連続消化・PR生成・取扱説明書スライドPDF整合の総合テスト
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 標準出力の抑制用モジュールをインポートします
import contextlib
# 文字列ストリーム用モジュールをインポートします
import io
# 日時およびタイムゾーン生成用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# 動的モジュールロード用標準ライブラリをインポートします
import importlib.util
# JSON形式データの検証用モジュールをインポートします
import json
# OS操作および作業ディレクトリ変更検証用モジュールをインポートします
import os
# 正規表現モジュールをインポートします
import re
# サブプロセス実行モジュールをインポートします
import subprocess
# モジュール検索パス追加用のsysモジュールをインポートします
import sys
# 一時ディレクトリ生成モジュールをインポートします
import tempfile
# Python標準の単体テストフレームワークをインポートします
import unittest
import unittest.mock
# テスト用モック・パッチ機能をインポートします
from unittest import mock
# パッチ関数をインポートします
from unittest.mock import patch
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 型ヒント用モジュールをインポートします
from typing import Any, Dict, Optional

# リポジトリルートパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# 常駐マスターオーケストレーターデーモンの検査対象関数群をインポートします
from autonomous_daemon import (  # noqa: E402
    # 日本標準時タイムゾーン定数です
    JST,
    # PBIとIssue番号の厳密一致判定関数です
    _pbi_matches_issue,
    # 衝突回避付きPBI採番関数です
    allocate_pbi_id_for_issue,
    # 時計監視による定時レポート自動生成関数です
    check_and_emit_scheduled_reports,
    # PBIファイルパス探索関数です
    discover_generated_pbi_path,
    # デーモン1サイクル実行関数です
    execute_master_daemon_cycle,
    # ステートレスワーカー単一工程実行関数です
    execute_stateless_worker_stage,
    # PBI関連Issue番号抽出関数です
    extract_pbi_issue_numbers,
    # ワーカーCLI用モデル・思考レベル引数展開関数です
    build_worker_cli_model_args,
    # GitHub REST APIからのOpen Issue自動取得関数です
    fetch_open_issues_from_github,
    # 外部クローズ済み進行中Issue自動解放関数です
    reconcile_closed_in_progress_issues,
    # セッション隔離・非稼働SSOT判定関数です
    is_session_quarantined_or_inactive,
    # セッション生存確認PID解決SSOT関数です
    resolve_session_liveness_pid,
    # セッション生存稼働SSOT判定関数です
    is_running_session_alive,
    # PRドラフト生成関数です
    generate_pr_draft_file,
    # 組み込みCLIエージェントプロバイダ定義取得関数です
    get_default_agent_providers,
    # プロバイダ別モデルカタログ取得関数です
    get_provider_model_catalog,
    # 自律開発設定JSON読み込み関数です
    load_autonomous_config,
    # 汎用CLIエージェント実行ファイル解決関数です
    resolve_agent_cli_executable,
    # 孤立セッション自動回収関数です
    recover_stale_active_sessions,
    # Antigravity CLI実行ファイル解決関数です
    resolve_agy_executable,
    # リポジトリ内設定パス安全解決関数です
    resolve_configured_repo_path,
    # プロバイダ別ワーカーコマンド解決関数です
    resolve_worker_command_templates,
    # 設定DoDコマンド順次実行関数です
    run_configured_dod_commands,
    # 常駐オーケストレーターデーモンメインループ関数です
    run_master_orchestrator_daemon,
    # 日報・週報ディレクトリのメンテナー指示スキャン関数です
    scan_and_apply_daily_feedbacks,
    # 常駐デーモンCLIエントリポイントです
    main as autonomous_daemon_main,
    # 本番モードStage B完了検証関数です
    verify_stage_b_completion,
    # モデル・思考レベルホワイトリスト検証関数です
    validate_provider_model_and_thinking,
)
# 自律開発オーケストレーターの検査対象関数群をインポートします
from autonomous_dev_loop import (  # noqa: E402
    # メンテナーフィードバック反映関数です
    apply_maintainer_feedback,
    # Stage A→Bゲート審査関数です
    evaluate_stage_a_to_b_gate,
    # ハングル文字検出パターン定数です
    HANGUL_PATTERN,
    # ホスト固有絶対パス検出パターン定数です
    HOST_PATH_PATTERN,
    # 自律開発オーケストレーターCLIエントリポイントです
    main as autonomous_dev_loop_main,
    # 優先Issue選定関数です
    select_next_priority_issue,
    # GitHub事前アカウント検証ゲート関数です
    verify_github_identity_gate,
)
# 監視GUIバックエンドのレポート解析・スナップショット・HTTPハンドラー関数をインポートします
from autonomous_gui_server import _parse_report_file, build_dashboard_snapshot, handle_gui_http_request  # noqa: E402
# デーモンプロセスマネージャーのレジストリをインポートします
import daemon_process_manager  # noqa: E402
# 日報・週報テンプレート生成関数をインポートします
from generate_reports import generate_daily_and_weekly_reports  # noqa: E402
# 下層共通モジュールのPID生存確認関数をインポートします
from sandbox_monitor import is_pid_alive  # noqa: E402


# @test TEST-UT-005
# 24H365D自律開発オーケストレーターの単体テストクラスです
class TestAutonomousDevOrchestratorUnit(unittest.TestCase):
    # AC-1: 依存関係と優先度ラベルに基づくIssue選定の検証メソッドです
    def test_select_next_priority_issue_and_branch_naming(self) -> None:
        # テスト用の未対応Issue配列を定義します
        issues = [
            # 高優先だがIssue #20にブロックされているIssue #15です
            {
                "number": 15,
                "title": "Blocked high priority task",
                "state": "open",
                "labels": ["priority:high", "feature"],
                "blocked_by": [20],
            },
            # 通常の機能追加Issue #22です
            {
                "number": 22,
                "title": "feat: 24H365D自律開発が行えるようになりたい。",
                "state": "open",
                "labels": ["feature"],
                "blocked_by": [],
            },
            # ブロックされていない高優先バグ修正Issue #25です
            {
                "number": 25,
                "title": "fix: urgent layout bug",
                "state": "open",
                "labels": ["priority:high", "bugfix"],
                "blocked_by": [],
            },
        ]
        # 優先Issue選定を実行します
        selected = select_next_priority_issue(issues)
        # 選定結果がNoneでないことを確認します
        self.assertIsNotNone(selected)
        # ブロックされていない最高優先のIssue #25が選ばれることを確認します
        self.assertEqual(selected["issue_number"], 25)
        # 規約準拠ブランチ名（fix/antigravity-2.0/issue-25/...）が生成されることを確認します
        self.assertRegex(
            selected["compliant_branch_name"],
            r"^(feat|fix|docs|refactor|test|chore)/[^/]+/issue-\d+/[a-z0-9-]+$",
        )

    # AC-1: Stage A→B移行ゲートにおける同一エージェント自己承認の拒否と別エージェント審査の検証メソッドです
    def test_stage_a_to_b_multi_agent_gate_enforcement(self) -> None:
        # 新形式（## 0. 解説付き）準拠のPBI-050ファイルのパスを SSOT ヘルパーで解決します
        from validation_rules_ssot import resolve_pbi_path
        pbi_path = resolve_pbi_path(REPO_ROOT, "PBI-050")
        # PBI-050が実在することを検証します
        self.assertTrue(pbi_path.is_file())

        # 1. 同一エージェントIDによる自己承認を試みた場合（必ずREJECTになること）
        self_review = evaluate_stage_a_to_b_gate(
            pbi_path=pbi_path,
            drafter_agent_id="pbi-drafter-agent",
            reviewer_agent_id="pbi-drafter-agent",
        )
        # 判定結果がREJECTであることを確認します
        self.assertEqual(self_review["decision"], "REJECT")
        # エラーコード ERR-VAL-005 が含まれることを確認します
        self.assertTrue(any("ERR-VAL-005" in v for v in self_review["violations"]))

        # 2. 異なる独立レビュアーエージェントIDで審査した場合（PASSになること）
        distinct_review = evaluate_stage_a_to_b_gate(
            pbi_path=pbi_path,
            drafter_agent_id="pbi-drafter-agent",
            reviewer_agent_id="stage-gate-reviewer-agent",
        )
        # 判定結果がPASSであることを確認します
        self.assertEqual(distinct_review["decision"], "PASS")
        # 違反件数が0件であることを確認します
        self.assertEqual(len(distinct_review["violations"]), 0)

    # AC-3 & AC-4: メンテナーコメント解析および事前アカウント検証ゲートの検証メソッドです
    def test_apply_maintainer_feedback_and_identity_gate(self) -> None:
        # 日報内のメンテナーコメント記入テキストを模擬します
        sample_report_text = """
<!-- 例: [APPROVE: PBI-999] コメント行は無視されること -->
- **メンテナー指示:** [APPROVE: ASM-001, PBI-019] [REJECT: PBI-020] [PRIORITY: #22, #15]
"""
        # フィードバック解析を実行します
        state = apply_maintainer_feedback(sample_report_text, {"approved_ids": ["PBI-020"]})
        # HTMLコメント内のPBI-999は含まれず、ASM-001とPBI-019が承認されていることを確認します
        self.assertEqual(state["approved_ids"], ["ASM-001", "PBI-019"])
        # PBI-020が差し戻しリストへ移動していることを確認します
        self.assertEqual(state["rejected_ids"], ["PBI-020"])
        # 優先順序が [22, 15] に更新されていることを確認します
        self.assertEqual(state["priority_order"], [22, 15])

        # 正当なメンテナーアカウント（N-Y-Public / 330902043）の検証がPASSすることを確認します
        ok, _ = verify_github_identity_gate("N-Y-Public", 330902043, "N-Y-Public", 330902043)
        # 検証結果がTrueであることを確認します
        self.assertTrue(ok)
        # 不正な別アカウントの場合は即座にFalse（ABORT）になることを確認します
        ng, msg = verify_github_identity_gate("unverified-user", 12345, "N-Y-Public", 330902043)
        # 検証結果がFalseであることを確認します
        self.assertFalse(ng)
        # ABORTメッセージが含まれることを確認します
        self.assertIn("IDENTITY-GATE-ABORT", msg)


# @test TEST-ST-011
# 日報（1日3回: 07:30/11:50/18:00）・週報（毎週水曜16:00）テンプレート生成の総合テストクラスです
class TestAutonomousReportingSystem(unittest.TestCase):
    # AC-2 & AC-3: 日報3回と水曜16:00週報のテンプレート生成および韓国語混入ゼロの検証メソッドです
    def test_daily_three_slots_and_wednesday_weekly_report_generation(self) -> None:
        # ハングル文字検出用の正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")

        # 1. 正本テンプレート自体の存在とハングル文字ゼロを確認します
        daily_tpl = REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md"
        # 週報テンプレートのパスを取得します
        weekly_tpl = REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md"
        # 日報テンプレートが存在することを確認します
        self.assertTrue(daily_tpl.is_file())
        # 週報テンプレートが存在することを確認します
        self.assertTrue(weekly_tpl.is_file())
        # 週報テンプレートに韓国語が1文字も含まれず正しい日本語見出しであることを確認します
        weekly_tpl_text = weekly_tpl.read_text(encoding="utf-8")
        # ハングル文字が0件であることを確認します
        self.assertIsNone(hangul_re.search(weekly_tpl_text))
        # 正しい見出し「## 5. 上位マネジメントへの相談・エスカレーション事項 (Escalations to Management)」が含まれることを確認します
        self.assertIn("## 5. 上位マネジメントへの相談・エスカレーション事項 (Escalations to Management)", weekly_tpl_text)

        # 2. 設定ファイル（scripts/autonomous_config.json）のスケジュール値を検証します
        cfg_path = REPO_ROOT / "scripts" / "autonomous_config.json"
        # 設定ファイルを読み込みます
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        # 日報スケジュールが 07:30, 11:50, 18:00 の3回であることを確認します
        self.assertEqual(cfg["daily_report"]["schedules_jst"], ["07:30", "11:50", "18:00"])
        # 週報スケジュールが毎週水曜（WED）の 16:00 であることを確認します
        self.assertEqual(cfg["weekly_report"]["day_of_week"], "WED")
        # 週報時刻が 16:00 であることを確認します
        self.assertEqual(cfg["weekly_report"]["time_jst"], "16:00")

        # 3. 一時出力環境で1日3回（07:30 / 11:50 / 18:00）の日報と水曜16:00の週報生成を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時リポジトリルートを構築します
            tmp_root = Path(tmp_dir)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # バックログディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
            # スクリプト設定ディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 正本の日報テンプレートをコピーします
            (tmp_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
                daily_tpl.read_text(encoding="utf-8"), encoding="utf-8"
            )
            # 正本の週報テンプレートをコピーします
            (tmp_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
                weekly_tpl.read_text(encoding="utf-8"), encoding="utf-8"
            )
            # 設定ファイルをコピーします
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                cfg_path.read_text(encoding="utf-8"), encoding="utf-8"
            )

            # 1日3回の各スロット（07:30=morning, 11:50=midday, 18:00=evening）を生成します
            expected_slots = [("07:30", "morning"), ("11:50", "midday"), ("18:00", "evening")]
            # 各スロットを走査します
            for slot_time, slot_name in expected_slots:
                # 木曜日（2026-11-05）の各時刻でauto生成を実行します
                res = generate_daily_and_weekly_reports(
                    repo_root=tmp_root,
                    target_date="2026-11-05",
                    time_jst=slot_time,
                    report_mode="auto",
                )
                # 日報が生成され、週報（水曜以外）は生成されないことを確認します
                self.assertTrue(res["daily_emitted"])
                # 週報がFalseであることを確認します
                self.assertFalse(res["weekly_emitted"])
                # 生成された日報ファイルを確認します
                daily_file = tmp_root / "docs" / "reports" / "daily" / f"2026-11-05_{slot_name}.md"
                # ファイルが実在することを確認します
                self.assertTrue(daily_file.is_file())
                # 日報の中身を読み込みます
                daily_content = daily_file.read_text(encoding="utf-8")
                # 対象読者が ROLE-MAINTAINER であることを確認します
                self.assertIn('target_audience: "ROLE-MAINTAINER"', daily_content)
                # 未置換のプレースホルダ（{{...}}）が残っていないことを確認します
                self.assertNotRegex(daily_content, r"\{\{[A-Z_]+\}\}")
                # ハングル文字が混入していないことを確認します
                self.assertIsNone(hangul_re.search(daily_content))

            # 水曜日（2026-11-04）の 16:00 で auto 生成を実行します（日報＋週報の双方が生成されること）
            wed_res = generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-11-04",
                time_jst="16:00",
                report_mode="auto",
            )
            # 日報が生成されたことを確認します
            self.assertTrue(wed_res["daily_emitted"])
            # 水曜16:00のため週報も同時に生成されたことを確認します
            self.assertTrue(wed_res["weekly_emitted"])
            # 週報ファイルの存在を確認します
            weekly_file = tmp_root / "docs" / "reports" / "weekly" / "2026-W45_weekly_report.md"
            # ファイルが実在することを確認します
            self.assertTrue(weekly_file.is_file())
            # 週報の中身を読み込みます
            weekly_content = weekly_file.read_text(encoding="utf-8")
            # 対象読者がプロジェクトとりまとめ（ROLE-PROJECT-DIRECTOR）であることを確認します
            self.assertIn('target_audience: "ROLE-PROJECT-DIRECTOR"', weekly_content)
            # 上司向け4要素（課題または先週からの宿題・解決策・結果・新たな宿題事項と完了期限）が含まれることを確認します
            self.assertIn("課題または先週からの宿題", weekly_content)
            self.assertIn("実施した解決策・アプローチ", weekly_content)
            self.assertIn("結果・定量的効果", weekly_content)
            self.assertIn("新たな宿題事項・次週の取組内容", weekly_content)
            self.assertIn("完了期限 (Deadline)", weekly_content)
            # 未置換のプレースホルダが残っていないことを確認します
            self.assertNotRegex(weekly_content, r"\{\{[A-Z_]+\}\}")
            # ハングル文字が混入していないことを確認します
            self.assertIsNone(hangul_re.search(weekly_content))


# @test TEST-UT-008
# 常駐マスターオーケストレーターデーモン（PRG-AUT-003）の単体テストクラスです
class TestMasterOrchestratorDaemonUnit(unittest.TestCase):
    # テスト用の一時リポジトリ構造をセットアップする補助メソッドです
    def _setup_temp_repo(self, tmp_root: Path) -> None:
        # テンプレートディレクトリを作成します
        (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
        # バックログの各状態ディレクトリを作成します
        (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
        # in_progressディレクトリを作成します
        (tmp_root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
        # doneディレクトリを作成します
        (tmp_root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
        # スクリプト設定ディレクトリを作成します
        (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
        # 正本の日報テンプレートをコピーします
        (tmp_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
            (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        # 正本の週報テンプレートをコピーします
        (tmp_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
            (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        # 設定ファイルをコピーします
        (tmp_root / "scripts" / "autonomous_config.json").write_text(
            (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    # AC-1: 時計監視（FN-AUT-005）による定時レポート自動生成および二重出力防止の検証メソッドです
    def test_clock_driven_scheduled_reports_and_deduplication(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)
            # 初期状態辞書を定義します
            state: Dict[str, Any] = {}

            # 1. 木曜日 07:29（朝枠未到達）では何も出力されないことを確認します
            dt_before = datetime(2026, 11, 5, 7, 29, tzinfo=JST)
            # 07:29時点でチェックを実行します
            res_before = check_and_emit_scheduled_reports(tmp_root, state, now_jst=dt_before)
            # 生成ファイルが0件であることを確認します
            self.assertEqual(res_before["generated_files"], [])
            # 状態を更新します
            state = res_before["state"]

            # 2. 木曜日 07:30（朝枠到達）で朝の日報が1件生成されることを確認します
            dt_morning = datetime(2026, 11, 5, 7, 30, tzinfo=JST)
            # 07:30時点でチェックを実行します
            res_morning = check_and_emit_scheduled_reports(tmp_root, state, now_jst=dt_morning)
            # 朝の日報が生成されたことを確認します
            self.assertEqual(res_morning["generated_files"], ["docs/reports/daily/2026-11-05_morning.md"])
            # 状態を更新します
            state = res_morning["state"]

            # 3. 同じ 07:35 に再度チェックしても二重出力されないことを確認します
            dt_morning_retry = datetime(2026, 11, 5, 7, 35, tzinfo=JST)
            # 再チェックを実行します
            res_dup = check_and_emit_scheduled_reports(tmp_root, state, now_jst=dt_morning_retry)
            # 新規生成ファイルが空であることを確認します
            self.assertEqual(res_dup["generated_files"], [])
            # 状態を更新します
            state = res_dup["state"]

            # 4. 水曜日 16:00（週報枠到達）では朝・昼の日報と16:00週報（＋付随日報）が一括生成されることを確認します
            dt_wed = datetime(2026, 11, 4, 16, 0, tzinfo=JST)
            # 水曜16:00時点でチェックを実行します
            res_wed = check_and_emit_scheduled_reports(tmp_root, state, now_jst=dt_wed)
            # 週報ファイルが生成リストに含まれることを確認します
            self.assertIn("docs/reports/weekly/2026-W45_weekly_report.md", res_wed["generated_files"])
            # 発行済み識別子に 2026-11-04_16:00_weekly が記録されていることを確認します
            self.assertIn("2026-11-04_16:00_weekly", res_wed["state"]["emitted_reports"])

    # AC-2 & AC-4: ステートレスワーカー実行、自己承認拒否（ERR-VAL-005）、および最大リトライ超過時の安全スキップ検証メソッドです
    def test_stateless_worker_self_approval_block_and_max_retry_skip(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)

            # 1. ステートレスワーカー単一工程（FN-AUT-006）が独立セッションIDを持ち完了後に破棄されることを確認します
            sample_issue = {
                "issue_number": 30,
                "title": "feat: stateless worker check",
                "branch_type": "feat",
                "compliant_branch_name": "feat/antigravity-2.0/issue-30/stateless-worker-check",
            }
            # stage_a ワーカーを実行します（オフライン単体検証のため allow_builtin_fallback=True を明示）
            w_res = execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info=sample_issue,
                repo_root=tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-030",
                allow_builtin_fallback=True,
            )
            # 終了コードが0であることを確認します
            self.assertEqual(w_res["returncode"], 0)
            # セッション破棄フラグがTrueであることを確認します
            self.assertTrue(w_res["session_destroyed"])
            # 生成されたPBIファイルが実在することを確認します
            self.assertTrue(Path(w_res["pbi_path"]).is_file())

            # 2. 同一ロール（ROLE-PM == ROLE-PM）で審査させた場合、ERR-VAL-005 で即座に拒絶・スキップされることを確認します
            issues_list = [
                {
                    "number": 31,
                    "title": "feat: test self approval block",
                    "state": "open",
                    "labels": ["feature"],
                    "blocked_by": [],
                }
            ]
            # 同一ロールを指定して1サイクル実行します
            self_cycle = execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=issues_list,
                state={},
                now_jst=datetime(2026, 11, 5, 6, 0, tzinfo=JST),
                drafter_role="ROLE-PM",
                reviewer_role="ROLE-PM",
                allow_builtin_fallback=True,
            )
            # ステータスが GATE_REJECTED_SKIPPED であることを確認します
            self.assertEqual(self_cycle["status"], "GATE_REJECTED_SKIPPED")
            # 違反理由に ERR-VAL-005 が含まれることを確認します
            self.assertTrue(any("ERR-VAL-005" in v for v in self_cycle["violations"]))
            # Issue #31 が escalated_issues に退避されていることを確認します
            self.assertIn(31, self_cycle["state"]["escalated_issues"])

            # 3. 不正なPBI（禁止曖昧語を含む）を返すワーカーにより最大リトライ回数（2回）を超過した場合、安全にスキップされることを確認します
            bad_issues = [
                {
                    "number": 32,
                    "title": "feat: bad pbi retry limit check",
                    "state": "open",
                    "labels": ["feature"],
                    "blocked_by": [],
                }
            ]
            # 呼び出し回数を記録するカウンタです
            call_counter = {"stage_a_calls": 0}

            # 常に禁止語を含む不完全なPBIを生成するモックワーカー関数です
            def _bad_stage_a_worker(
                stage_name: str,
                issue_info: Dict[str, Any],
                repo_root: Path,
                agent_role: str,
                pbi_path: Optional[Path],
            ) -> Dict[str, Any]:
                # stage_a の呼び出し回数を加算します
                if stage_name == "stage_a":
                    # カウンタをインクリメントします
                    call_counter["stage_a_calls"] += 1
                # 不正なPBIパスを作成します
                bad_pbi = repo_root / "docs" / "backlog" / "todo" / "PBI-032_bad.md"
                # 親ディレクトリを作成します
                bad_pbi.parent.mkdir(parents=True, exist_ok=True)
                # Given/When/Then を欠いた不正なPBIを書き出します
                bad_pbi.write_text("# Invalid PBI without frontmatter or AC\n", encoding="utf-8")
                # 結果辞書を返却します
                return {
                    "returncode": 0,
                    "pbi_path": str(bad_pbi),
                }

            # 最大リトライ2回で1サイクル実行します
            retry_cycle = execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=bad_issues,
                state={},
                now_jst=datetime(2026, 11, 5, 6, 0, tzinfo=JST),
                drafter_role="ROLE-PM",
                reviewer_role="ROLE-ARCH",
                max_stage_a_retry=2,
                worker_runner=_bad_stage_a_worker,
            )
            # Stage A ワーカーがちょうど2回試行されたことを確認します
            self.assertEqual(call_counter["stage_a_calls"], 2)
            # ステータスが GATE_REJECTED_SKIPPED であることを確認します
            self.assertEqual(retry_cycle["status"], "GATE_REJECTED_SKIPPED")
            # Issue #32 が保留リストへ記録されたことを確認します
            self.assertIn(32, retry_cycle["state"]["escalated_issues"])

    # AC-3: GitHub REST API からの Open Issue 自動取得（PR除外・依存関係抽出）および同時並行上限1件の検証メソッドです
    def test_github_open_issues_auto_fetch_and_single_concurrency_limit(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)

            # 1. GitHub Issues API のレスポンスモック（Issue 2件 + Pull Request 1件）を定義します
            mock_api_payload = [
                {
                    "number": 51,
                    "title": "feat: auto fetched issue from github",
                    "state": "open",
                    "labels": [{"name": "feature"}, {"name": "priority:high"}],
                    "body": " Summary\nBlocked by #50\nDepends on #49",
                },
                {
                    "number": 52,
                    "title": "chore: pull request item returned by issues endpoint",
                    "state": "open",
                    "labels": [],
                    "pull_request": {"url": "https://api.github.com/repos/N-Y-Public/marp-slide-mcp/pulls/52"},
                },
            ]

            # urlopen のモックレスポンスクラスを定義します
            class _MockHttpResponse:
                # コンテキストマネージャ開始メソッドです
                def __enter__(self) -> "_MockHttpResponse":
                    # 自身を返却します
                    return self

                # コンテキストマネージャ終了メソッドです
                def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
                    # 何もしません
                    return None

                # レスポンスボディのバイト列を返すメソッドです
                def read(self) -> bytes:
                    # JSON文字列をUTF-8バイト列として返却します
                    return json.dumps(mock_api_payload).encode("utf-8")

            # モック urlopen 関数を定義します
            def _mock_urlopen(req: Any, timeout: float = 10.0) -> _MockHttpResponse:
                # 要求先URLにリポジトリパスが含まれることを確認します
                self.assertIn("N-Y-Public/marp-slide-mcp/issues", req.full_url)
                # モックレスポンスを返却します
                return _MockHttpResponse()

            # GitHub Open Issue 自動取得関数を実行します
            fetched = fetch_open_issues_from_github(
                repo_root=tmp_root,
                urlopen_fn=_mock_urlopen,
            )
            # Pull Request (#52) が除外され、純粋な Issue (#51) の1件のみが取得されることを確認します
            self.assertEqual(len(fetched), 1)
            # Issue番号が 51 であることを確認します
            self.assertEqual(fetched[0]["number"], 51)
            # 本文からブロック元 Issue 番号 [49, 50] が自動抽出されていることを確認します
            self.assertEqual(fetched[0]["blocked_by"], [49, 50])

            # 2. 1度に並行して取り組むIssue数の上限（デフォルト max_concurrent_issues=1）の強制を確認します
            # 既に別の Issue (#99) が in_progress_issues に存在する場合、新規 Issue (#53) に並行着手しないことを確認します
            busy_state = {"in_progress_issues": [99]}
            # 未着手の Issue #53 のみがキューにある状態を定義します
            new_issues = [
                {
                    "number": 53,
                    "title": "feat: should wait while issue 99 is in progress",
                    "state": "open",
                    "labels": ["feature"],
                    "blocked_by": [],
                }
            ]
            # デフォルト並行上限（max_concurrent_issues=1）で1サイクル実行します
            busy_cycle = execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=new_issues,
                state=busy_state,
                now_jst=datetime(2026, 11, 5, 6, 0, tzinfo=JST),
                max_concurrent_issues=1,
            )
            # 並行上限到達（CONCURRENCY_LIMIT_REACHED）となり、Issue #53 に着手しないことを確認します
            self.assertEqual(busy_cycle["status"], "CONCURRENCY_LIMIT_REACHED")
            # 処理されたIssueがNoneであることを確認します
            self.assertIsNone(busy_cycle["processed_issue"])


# @test TEST-ST-014
# 常駐マスターオーケストレーターデーモンによる複数Issue連続消化・PR生成・取扱説明書スライドPDF整合の総合テストクラスです
class TestMasterOrchestratorDaemonSystem(unittest.TestCase):
    # AC-3 & AC-5: 複数Issueのノンストップ連続消化、日報フィードバック反映、PR生成、および取扱説明書PDF出力の検証メソッドです
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_continuous_multi_issue_daemon_loop_and_manual_pdf(self) -> None:
        # 一時ディレクトリを作成して複数Issue連続消化を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # 日報ディレクトリを作成します
            (tmp_root / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
            # バックログディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
            # スクリプトディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 正本の日報テンプレートをコピーします
            (tmp_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 正本の週報テンプレートをコピーします
            (tmp_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 設定ファイルをコピーします（非スタック系テスト向けにcurrent_branch）
            cfg_658 = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            cfg_658["daemon"]["branch_strategy"] = "local_stacked"
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg_658, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
            if str(REPO_ROOT / "tests") not in sys.path:
                sys.path.insert(0, str(REPO_ROOT / "tests"))
            from _handoff_test_support import ensure_test_git_repo
            ensure_test_git_repo(tmp_root)

            # 日報にメンテナーからの優先度変更指示（#42 を #41 より優先）と仮定承認を配置します
            feedback_file = tmp_root / "docs" / "reports" / "daily" / "2026-11-04_evening.md"
            # メンテナー指示付きの日報を書き出します
            feedback_file.write_text(
                "- **メンテナー指示:** [APPROVE: ASM-001] [PRIORITY: #42, #41]\n",
                encoding="utf-8",
            )

            # 2件の未対応Issue（#41 と #42）を用意します
            issues = [
                {
                    "number": 41,
                    "title": "feat: first task",
                    "state": "open",
                    "labels": ["feature"],
                    "blocked_by": [],
                },
                {
                    "number": 42,
                    "title": "feat: second task prioritized by maintainer",
                    "state": "open",
                    "labels": ["feature"],
                    "blocked_by": [],
                },
            ]
            # 状態永続化JSONのパスを定義します
            state_json = tmp_root / "docs" / "reports" / "daemon_state.json"

            # 3サイクル分の疑似JST時刻を提供する関数です（07:30 → 11:50 → 18:00）
            def _clock_provider(iteration: int) -> datetime:
                # サイクル番号に応じた時刻マップを定義します
                times = {
                    1: datetime(2026, 11, 5, 7, 30, tzinfo=JST),
                    2: datetime(2026, 11, 5, 11, 50, tzinfo=JST),
                    3: datetime(2026, 11, 5, 18, 0, tzinfo=JST),
                }
                # 該当時刻を返却します
                return times.get(iteration, datetime(2026, 11, 5, 18, 0, tzinfo=JST))

            # HC-77-04案A準拠でテスト側から明示モック実測値を供給します
            import autonomous_daemon as _ad_mod
            # 明示注入ヘルパーをインポートします
            from _handoff_test_support import explicit_simulated_split_metrics
            # 常駐オーケストレーターデーモン（FN-AUT-007）を --issues-json 省略（github_fetcher経由の自動取得・並行上限1件・シミュレーション明示）で3サイクル連続実行します
            with explicit_simulated_split_metrics(_ad_mod, total_tests=3, passed=True):
                # 3サイクル連続実行を行います
                summary = run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=None,
                    github_fetcher=lambda: issues,
                    max_concurrent_issues=1,
                    state_json_path=state_json,
                    max_iterations=3,
                    poll_interval_seconds=0.0,
                    now_jst_provider=_clock_provider,
                    drafter_role="ROLE-PM",
                    reviewer_role="ROLE-ARCH",
                    developer_role="ROLE-DEV",
                    allow_builtin_fallback=True,
                )

            # 3サイクル実行されたことを確認します
            self.assertEqual(summary["iterations"], 3)
            # 最大同時並行Issue数がデフォルトの 1 であることを確認します
            self.assertEqual(summary["max_concurrent_issues"], 1)
            # 1サイクル目でメンテナー優先指定された Issue #42 が1件だけ消化されたことを確認します
            self.assertEqual(summary["cycle_logs"][0]["processed_issue"], 42)
            # 1サイクル目のステータスが ISSUE_COMPLETED であることを確認します
            self.assertEqual(summary["cycle_logs"][0]["status"], "ISSUE_COMPLETED")
            # 停止せず自動的に2サイクル目で次の Issue #41 へ遷移・完了したことを確認します
            self.assertEqual(summary["cycle_logs"][1]["processed_issue"], 41)
            # 2サイクル目のステータスが ISSUE_COMPLETED であることを確認します
            self.assertEqual(summary["cycle_logs"][1]["status"], "ISSUE_COMPLETED")
            # 3サイクル目は全Issue完了につき IDLE 待機となることを確認します
            self.assertEqual(summary["cycle_logs"][2]["status"], "IDLE")
            # 完了済みIssueが [41, 42] であることを確認します
            self.assertEqual(summary["completed_issues"], [41, 42])
            # 2件分のPRドラフトが生成されていることを確認します
            self.assertEqual(len(summary["generated_prs"]), 2)
            # 状態JSONファイルがディスクへ永続化されていることを確認します
            self.assertTrue(state_json.is_file())
            # 各ステージのワーカーセッションがすべて session_destroyed=True で破棄されていることを確認します
            for hist in summary["state"]["worker_history"]:
                # セッション破棄フラグがTrueであることを確認します
                self.assertTrue(hist["session_destroyed"])

        # 2. CLIサブコマンド（autonomous_dev_loop.py run-daemon --once）の動作を一時ディレクトリ環境で確認します
        with tempfile.TemporaryDirectory() as cli_tmp:
            # 一時パスを取得します
            cli_root = Path(cli_tmp)
            # テンプレートディレクトリを作成します
            (cli_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # スクリプトディレクトリを作成します
            (cli_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 日報テンプレートをコピーします
            (cli_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 週報テンプレートをコピーします
            (cli_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 設定ファイルをコピーします
            (cli_root / "scripts" / "autonomous_config.json").write_text(
                (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 状態ファイルパスを設定します
            cli_state = cli_root / "state.json"
            # サブプロセスで run-daemon --once --no-github-fetch --simulate-workers を実行します
            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "autonomous_dev_loop.py"),
                    "run-daemon",
                    "--repo-root",
                    str(cli_root),
                    "--state-json",
                    str(cli_state),
                    "--no-github-fetch",
                    "--max-concurrent-issues",
                    "1",
                    "--simulate-workers",
                    "--once",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コードが0であることを確認します
            self.assertEqual(proc.returncode, 0)
            # 標準出力のJSONがパース可能であることを確認します
            cli_out = json.loads(proc.stdout)
            # 反復回数が1であることを確認します
            self.assertEqual(cli_out["iterations"], 1)
            # 同時並行Issue数が1であることを確認します
            self.assertEqual(cli_out["max_concurrent_issues"], 1)
            # 標準エラー出力にリアルタイム進捗ログ（起動・サイクル・各Step・終了）が出力されていることを確認します
            self.assertIn("[DAEMON START]", proc.stderr)
            # サイクル番号ログが出力されていることを確認します
            self.assertIn("[Cycle #1]", proc.stderr)
            # Step 4/9 の着手Issue選定ログが出力されていることを確認します
            self.assertIn("Step 4/9: 着手Issue選定", proc.stderr)
            # デーモン停止ログが出力されていることを確認します
            self.assertIn("[DAEMON STOP]", proc.stderr)

        # 3. 取扱説明書スライドMarkdownおよびPDFが常駐マスターオーケストレーター仕様で更新・出力されていることを確認します
        manual_md = (
            REPO_ROOT
            / "slides"
            / "D01-000002_24H365D自律開発運用取扱説明書"
            / "D01-000002_24H365D自律開発運用取扱説明書.md"
        )
        # 取扱説明書PDFのパスを取得します
        manual_pdf = (
            REPO_ROOT
            / "slides"
            / "D01-000002_24H365D自律開発運用取扱説明書"
            / "D01-000002_24H365D自律開発運用取扱説明書.pdf"
        )
        # Markdownファイルが存在することを確認します
        self.assertTrue(manual_md.is_file())
        # Markdown本文を読み込みます
        md_text = manual_md.read_text(encoding="utf-8")
        # 常駐マスターオーケストレーターデーモン（autonomous_daemon.py）の記載が含まれることを確認します
        self.assertIn("autonomous_daemon.py", md_text)
        # PDFファイルが存在し、サイズが0より大きい有効なPDF（%PDF-ヘッダ）であることを確認します
        self.assertTrue(manual_pdf.is_file())
        # PDFサイズが空でないことを確認します
        self.assertGreater(manual_pdf.stat().st_size, 1000)
        # PDFバイナリ先頭が %PDF- であることを確認します
        with manual_pdf.open("rb") as f:
            # 先頭5バイトを読み込みます
            header = f.read(5)
        # PDFヘッダを確認します
        self.assertEqual(header, b"%PDF-")


# @test TEST-UT-009
# 汎用CLIエージェントプロバイダ解決・ワーカーコマンド配線・フェイルファスト統制（Issue #26 / PBI-023）の単体テストクラスです
class TestCliAgentProviderAndFailFastUnit(unittest.TestCase):
    # テスト用の一時リポジトリ構造をセットアップする補助メソッドです
    def _setup_temp_repo(self, tmp_root: Path) -> None:
        # テンプレートディレクトリを作成します
        (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
        # バックログディレクトリを作成します
        (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
        # スクリプトディレクトリを作成します
        (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
        # 日報テンプレートをコピーします
        (tmp_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
            (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        # 週報テンプレートをコピーします
        (tmp_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
            (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        # 設定ファイルをコピーします
        (tmp_root / "scripts" / "autonomous_config.json").write_text(
            (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    # AC-1 & AC-3: 複数CLIエージェントプロバイダ（antigravity, claude-code, github-copilot, local-llm）の解決とテンプレート取得の検証メソッドです
    def test_multi_provider_resolution_and_command_templates(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)

            # 1. 各プロバイダのバイナリが PATH 上で見つかる場合（which_fn モック）の解決結果を検証します
            for prov, expected_bin in [
                ("antigravity", "/mock/bin/agy"),
                ("claude-code", "/mock/bin/claude"),
                ("github-copilot", "/mock/bin/copilot"),
                ("local-llm", "/mock/bin/ollama"),
            ]:
                # which_fn にモック関数を渡して解決を実行します
                info = resolve_agent_cli_executable(
                    repo_root=tmp_root,
                    agent_provider=prov,
                    which_fn=lambda cmd, eb=expected_bin: eb,
                )
                # 利用可能フラグがTrueであることを確認します
                self.assertTrue(info["available"])
                # プロバイダ名が一致することを確認します
                self.assertEqual(info["provider"], prov)
                # 解決された実行ファイルパスが一致することを確認します
                self.assertEqual(info["executable_path"], expected_bin)
                # ワーカーコマンドテンプレートが stage_a と stage_b の両方を含むことを確認します
                tpls = resolve_worker_command_templates(repo_root=tmp_root, agent_provider=prov)
                # stage_a テンプレートが存在することを確認します
                self.assertIn("stage_a", tpls)
                # stage_b テンプレートが存在することを確認します
                self.assertIn("stage_b", tpls)
                # {cli_bin} プレースホルダが含まれることを確認します
                self.assertIn("{cli_bin}", tpls["stage_a"])

            # 2. Antigravityエイリアス関数（resolve_agy_executable）の動作を確認します
            agy_info = resolve_agy_executable(
                repo_root=tmp_root,
                which_fn=lambda _cmd: "/mock/bin/agy.exe",
            )
            # available が True であることを確認します
            self.assertTrue(agy_info["available"])
            # パスが一致することを確認します
            self.assertEqual(agy_info["executable_path"], "/mock/bin/agy.exe")

    # AC-2: 本番モード（allow_builtin_fallback=False）でCLI未導入時・コマンド未設定時に空振り成功せずフェイルファストする検証メソッドです
    def test_fail_fast_when_cli_missing_or_unconfigured_in_production_mode(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)

            # テスト対象Issue情報を定義します
            sample_issue = {
                "issue_number": 60,
                "title": "fix: test fail fast on missing cli",
                "branch_type": "fix",
                "compliant_branch_name": "fix/antigravity-2.0/issue-60/test-fail-fast",
            }

            # 1. CLIバイナリが存在しない環境（which_fn が常に None を返す）で本番モード実行したとき
            missing_res = execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info=sample_issue,
                repo_root=tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-060",
                agent_provider="antigravity",
                allow_builtin_fallback=False,
                which_fn=lambda _cmd: None,
            )
            # 空の成功（returncode=0）にならず、returncode=127 で失敗することを確認します
            self.assertEqual(missing_res["returncode"], 127)
            # cli_missing フラグが True であることを確認します
            self.assertTrue(missing_res.get("cli_missing"))
            # エラーメッセージに [ERR-ENV-004] と導入案内が含まれることを確認します
            self.assertIn("ERR-ENV-004", missing_res["stderr"])
            self.assertIn("CLI-AGENT-MISSING", missing_res["stderr"])
            # 勝手にモックPBIファイルが生成されていないことを確認します
            self.assertEqual(list((tmp_root / "docs" / "backlog" / "todo").glob("PBI-060*.md")), [])

            # 2. ワーカーコマンド自体が空（未設定）の場合も returncode=127 でフェイルファストすることを確認します
            unconf_res = execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info=sample_issue,
                repo_root=tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-060",
                worker_cmd_template="",
                allow_builtin_fallback=False,
            )
            # 終了コードが127であることを確認します
            self.assertEqual(unconf_res["returncode"], 127)
            # ERR-ENV-004 が含まれることを確認します
            self.assertIn("ERR-ENV-004", unconf_res["stderr"])

            # 3. デーモン1サイクル実行時、CLI未導入の場合は空のPRドラフトを作らず CLI_AGENT_MISSING_SKIPPED として escalated_issues に隔離されることを確認します
            cycle_res = execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[
                    {
                        "number": 60,
                        "title": "fix: test fail fast on missing cli",
                        "state": "open",
                        "labels": ["bug"],
                        "blocked_by": [],
                    }
                ],
                state={},
                now_jst=datetime(2026, 11, 5, 7, 30, tzinfo=JST),
                allow_builtin_fallback=False,
                which_fn=lambda _cmd: None,
                verbose=False,
            )
            # ステータスが CLI_AGENT_MISSING_SKIPPED であることを確認します
            self.assertEqual(cycle_res["status"], "CLI_AGENT_MISSING_SKIPPED")
            # Issue #60 が completed_issues ではなく escalated_issues に登録されていることを確認します
            self.assertEqual(cycle_res["state"]["completed_issues"], [])
            self.assertIn(60, cycle_res["state"]["escalated_issues"])
            # 空のPRドラフトが1件も生成されていないことを確認します
            self.assertEqual(cycle_res["state"]["generated_prs"], [])
            # 4. Unicode文字（byte 0xefを含む日本語等）を出力するサブプロセスがWindows等でUnicodeDecodeErrorを起こさず正常にUTF-8デコードされることを確認します
            utf8_res = execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info={"issue_number": 88, "title": "テスト課題（マルチバイト文字列）"},
                repo_root=tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-088",
                worker_cmd_template=f'"{sys.executable}" -c "import sys; sys.stdout.write(\'日本語UTF-8出力テスト: OK\\n\'); sys.stderr.write(\'日本語警告: \\u26a0\\n\')"',
                allow_builtin_fallback=False,
            )
            # 終了コード0であることを確認します
            self.assertEqual(utf8_res["returncode"], 0)
            # 標準出力が文字化け・クラッシュせず取得できていることを確認します
            self.assertIn("日本語UTF-8出力テスト: OK", utf8_res["stdout"])
            # 標準エラー出力が正常に取得できていることを確認します
            self.assertIn("日本語警告", utf8_res["stderr"])

    # AC-1 & AC-3: 同番号PBI重複時のIssue番号識別および完了済みステージの冪等レジュームの検証メソッドです
    def test_pbi_issue_matching_and_idempotent_stage_resume(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)
            # 完了済みPBI格納ディレクトリを作成します
            done_dir = tmp_root / "docs" / "backlog" / "done"
            # ディレクトリを作成します
            done_dir.mkdir(parents=True, exist_ok=True)

            # 1. 同一PBI番号（PBI-023）が複数Issue向けに存在する場合の識別を確認します
            pbi_issue_26 = done_dir / "PBI-023_fix_autonomous_daemon_worker_wiring.md"
            # Issue #26向けのPBIファイルを書き出します
            pbi_issue_26.write_text(
                "# [PBI-023] Fix wiring (Issue #26)\n",
                encoding="utf-8",
            )
            # Issue #23向けの規約準拠・完了済みPBIファイルを作成します
            pbi_issue_23 = done_dir / "PBI-023_narrative_slide_storyline_skill.md"
            # Issue #23向けの完了済みPBI本文を書き出します
            pbi_issue_23.write_text(
                """---
pbi_id: "PBI-023"
title: "Narrative storyline skill"
type: "feature"
status: "done"
priority: "high"
related_issue_numbers: [23]
related_req_ids: ["REQ-FNC-001"]
related_mod_ids: ["MOD-SRV-001"]
related_test_ids: ["TEST-UT-009"]
---

# [{pbi_id}] Narrative storyline skill

> 関連 GitHub Issue: [#23 - Narrative storyline skill](https://github.com/N-Y-Public/marp-slide-mcp/issues/23)

## 0. 解説

### 背景
提案資料の構成づくりを標準化し、誰でも論理的なストーリーを組み立てられるようにする必要があるため対応します。

### 作業内容
構成設計向けのガイドと運用手順を整備し、関連設計書とテストへ反映します。

### 未対応時の影響・実害
担当者ごとに資料構成の品質がばらつき、手戻りや確認負荷が増える恐れがあります。

### 実施による効果
提案構成の品質が均一化され、資料作成とレビューの効率が向上します。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** Issue #23 を完了させたい
- **なぜなら (So that):** ナラティブ品質を向上するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- スキル改善

### 2.2 やらないこと (Out of Scope)
- なし

## 3. 受け入れ基準 (Acceptance Criteria)
- [x] **AC-1:** Given 前提条件において, When 処理を実行したとき, Then 終了コード0で完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
""",
                encoding="utf-8",
            )

            # issue_number=23 を指定すると Issue #23 のPBIが選ばれることを確認します
            matched_23 = discover_generated_pbi_path(tmp_root, "PBI-023", issue_number=23)
            # パスが Issue #23 用と一致することを確認します
            self.assertEqual(matched_23, pbi_issue_23)
            # issue_number=26 を指定すると Issue #26 のPBIが選ばれることを確認します
            matched_26 = discover_generated_pbi_path(tmp_root, "PBI-023", issue_number=26)
            # パスが Issue #26 用と一致することを確認します
            self.assertEqual(matched_26, pbi_issue_26)

            # 2. 既に done/ 配下に全AC完了済みのPBIがある場合、Stage Aは冪等レジュームされるが Stage B は旧後方互換廃止により done/ レジュームされないことを確認します
            failing_cmd = f'"{sys.executable}" -c "import sys; sys.exit(9)"'
            # Stage A は subprocess.run を呼ばずレジュームされることを確認します
            with patch("autonomous_daemon.subprocess.run") as mock_run_a:
                # Stage A を本番モードで実行します
                res_a = execute_stateless_worker_stage(
                    stage_name="stage_a",
                    issue_info={"issue_number": 23, "title": "Narrative storyline skill"},
                    repo_root=tmp_root,
                    agent_role="ROLE-PM",
                    pbi_id="PBI-023",
                    worker_cmd_template=failing_cmd,
                    allow_builtin_fallback=False,
                )
                # Stage A はサブプロセスが1回も起動されていないことを確認します
                mock_run_a.assert_not_called()
            # Stage A が終了コード0でレジューム完了していることを確認します
            self.assertEqual(res_a["returncode"], 0)
            # Stage A の対象PBIが正しく解決されていることを確認します
            self.assertEqual(Path(res_a["pbi_path"]), pbi_issue_23)
            # Stage B は旧 done/ レジューム廃止のため失敗コマンドがそのまま実行され resumed にならないことを確認します
            res_b = execute_stateless_worker_stage(
                stage_name="stage_b",
                issue_info={"issue_number": 23, "title": "Narrative storyline skill"},
                repo_root=tmp_root,
                agent_role="ROLE-DEV",
                pbi_path=pbi_issue_23,
                pbi_id="PBI-023",
                worker_cmd_template=failing_cmd,
                allow_builtin_fallback=False,
            )
            self.assertFalse(res_b.get("resumed"))
            self.assertEqual(res_b["returncode"], 9)

    # AC-1 & AC-3: DoD検証コマンドのDockerルーティング、Pythonパス置換、およびUTF-8 BOM状態ファイル読み込みの検証メソッドです
    def test_dod_docker_routing_and_bom_state_loading(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定を配置します
            self._setup_temp_repo(tmp_root)

            # 1. docker-compose.yml が存在するホスト環境では npm / python3 DoDコマンドが docker compose run --rm app 経由に変換されることを確認します
            compose_file = tmp_root / "docker-compose.yml"
            # ダミーの compose ファイルを配置します
            compose_file.write_text("services:\n  app:\n    image: node:22\n", encoding="utf-8")
            # 実行されたコマンド文字列を収集するリストです
            captured_cmds = []

            # subprocess.run の代わりにコマンド文字列を記録して成功を返すダミー関数です
            def _fake_subproc_run(cmd: str, **_kwargs: Any) -> subprocess.CompletedProcess:
                # 渡されたコマンド文字列を記録します
                captured_cmds.append(cmd)
                # 正常終了レスポンスを返します
                return subprocess.CompletedProcess(args=cmd, returncode=0, stdout=b"ok", stderr=b"")

            # コンテナ外・docker利用可能状態をモック化して実行します
            with (
                patch("autonomous_daemon.is_running_in_container", return_value=False),
                patch("autonomous_daemon.shutil.which", return_value="/usr/bin/docker"),
                patch("autonomous_daemon.subprocess.run", side_effect=_fake_subproc_run),
            ):
                # DoDコマンドを実行します
                ok_docker, _ = run_configured_dod_commands(
                    repo_root=tmp_root,
                    issue_info={"issue_number": 26},
                    dod_commands=[
                        "npm run build",
                        "python3 -m unittest discover -s tests",
                    ],
                )
            # DoD検証が成功することを確認します
            self.assertTrue(ok_docker)
            # 2件のコマンドがすべて docker compose run --rm app 経由へ変換されていることを確認します
            self.assertEqual(
                captured_cmds,
                [
                    "docker compose run --rm app npm run build",
                    "docker compose run --rm app python3 -m unittest discover -s tests",
                ],
            )

            # 2. docker-compose.yml が無いホスト環境では python3 が現在の実行インタプリタへ置換されることを確認します
            compose_file.unlink()
            # 収集リストをクリアします
            captured_cmds.clear()
            # コンテナ外状態をモック化して実行します
            with (
                patch("autonomous_daemon.is_running_in_container", return_value=False),
                patch("autonomous_daemon.subprocess.run", side_effect=_fake_subproc_run),
            ):
                # python3 コマンドを実行します
                ok_local, _ = run_configured_dod_commands(
                    repo_root=tmp_root,
                    issue_info={"issue_number": 26},
                    dod_commands=["python3 -c 'print(1)'"],
                )
            # DoD検証が成功することを確認します
            self.assertTrue(ok_local)
            # 先頭が現在の sys.executable に置換されていることを確認します
            self.assertTrue(captured_cmds[0].startswith(f'"{sys.executable}" '))

            # 3. UTF-8 BOM（\ufeff）付きで保存された daemon_state.json でもクラッシュせず読み込めることを確認します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # BOM付きUTF-8（utf-8-sig）で状態ファイルを書き込みます
            state_path.write_text(
                json.dumps({"completed_issues": [26], "escalated_issues": []}, ensure_ascii=False, indent=2),
                encoding="utf-8-sig",
            )
            # デーモンを1サイクル実行してBOM付きJSONの読み込みが成功することを確認します
            bom_summary = run_master_orchestrator_daemon(
                repo_root=tmp_root,
                issues=[],
                state_json_path=state_path,
                max_iterations=1,
                fetch_github_issues=False,
                allow_builtin_fallback=True,
                verbose=False,
            )
            # 読み込まれた completed_issues が保持されていることを確認します
            self.assertEqual(bom_summary["completed_issues"], [26])


# @test TEST-ST-015
# カスタムCLIワーカーコマンドの実プロセス配線・PBI自動探索・DoD検証コマンド順次実行の総合テストクラスです
class TestEndToEndWorkerWiringAndDodSystem(unittest.TestCase):
    # AC-1 & AC-3: 外部CLIワーカーサブプロセスによるPBI生成・Stage B実行・DoD検証コマンド実行の一気通貫テストです
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_real_subprocess_worker_commands_and_dod_commands_wiring(self) -> None:
        # 一時ディレクトリを作成して検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # バックログディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
            # スクリプトディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 日報テンプレートをコピーします
            (tmp_root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 週報テンプレートをコピーします
            (tmp_root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )

            # 実際の外部CLIエージェントの動作を模倣するPythonワーカークリプトを作成します
            mock_cli_script = tmp_root / "scripts" / "mock_cli_agent.py"
            # Stage A では規約準拠のPBIファイルを生成し、Stage B ではマーカーファイルを書き出すスクリプトを保存します
            mock_cli_script.write_text(
                """#!/usr/bin/env python3
import sys
from pathlib import Path

stage = sys.argv[1]
issue_num = int(sys.argv[2])
pbi_id = sys.argv[3]
repo = Path.cwd()

if stage == "stage_a":
    pbi_file = repo / "docs" / "backlog" / "todo" / f"{pbi_id}_wired_task.md"
    pbi_file.parent.mkdir(parents=True, exist_ok=True)
    pbi_file.write_text(f'''---
pbi_id: "{pbi_id}"
title: "Wired CLI Task #{issue_num}"
type: "bugfix"
status: "todo"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-009"]
---

# [{pbi_id}] Wired CLI Task #{issue_num}

> 関連 GitHub Issue: [#{issue_num} - Wired CLI Task](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
実サブプロセス呼び出しの動作確認を行う必要がある。

### 作業内容
対象課題の計画書作成から完了確認までの連携動作を確認する。

### 未対応時の影響・実害
実行時の不整合に気づくのが遅れるおそれがある。

### 実施による効果
一連の自動処理が正しく連動することを確認できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** Issue #{issue_num} を解決したい
- **なぜなら (So that):** 品質を担保するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- ワーカー配線の検証

### 2.2 やらないこと (Out of Scope)
- なし

## 3. 受け入れ基準 (Acceptance Criteria)
- [ ] **AC-1:** Given 前提条件において, When 処理を実行したとき, Then 終了コード0で完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
''', encoding="utf-8")
elif stage == "stage_b1_req":
    todo_pbi = repo / "docs" / "backlog" / "todo" / f"{pbi_id}_wired_task.md"
    in_prog_pbi = repo / "docs" / "backlog" / "in_progress" / f"{pbi_id}_wired_task.md"
    in_prog_pbi.parent.mkdir(parents=True, exist_ok=True)
    if todo_pbi.is_file():
        updated = todo_pbi.read_text(encoding="utf-8").replace('status: "todo"', 'status: "designing"')
        in_prog_pbi.write_text(updated, encoding="utf-8")
        todo_pbi.unlink()
elif stage in ("stage_b5_test", "stage_b"):
    in_prog_pbi = repo / "docs" / "backlog" / "in_progress" / f"{pbi_id}_wired_task.md"
    todo_pbi = repo / "docs" / "backlog" / "todo" / f"{pbi_id}_wired_task.md"
    src_pbi = in_prog_pbi if in_prog_pbi.is_file() else todo_pbi
    in_prog_pbi.parent.mkdir(parents=True, exist_ok=True)
    if src_pbi.is_file():
        updated = src_pbi.read_text(encoding="utf-8").replace('status: "todo"', 'status: "testing"').replace('status: "designing"', 'status: "testing"').replace("- [ ] **AC-1:**", "- [x] **AC-1:**")
        in_prog_pbi.write_text(updated, encoding="utf-8")
        if src_pbi != in_prog_pbi:
            src_pbi.unlink()
    marker = repo / "stage_b_executed.txt"
    marker.write_text(f"Stage B completed for {pbi_id}\\n", encoding="utf-8")
elif stage in ("stage_b2_arch", "stage_b3_detail", "stage_b4_impl", "stage_b6_rtm"):
    pass
""",
                encoding="utf-8",
            )

            # 設定ファイルにサブプロセスワーカーコマンドとDoD検証コマンドを設定します
            cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # テスト用の python 実行パスを取得します
            py_exe = Path(sys.executable).as_posix()
            # stage_a と split Stage B (stage_b1_req〜stage_b6_rtm) のコマンドテンプレートを設定します
            cfg["daemon"]["worker_commands"] = {
                "stage_a": f'"{py_exe}" scripts/mock_cli_agent.py stage_a {{issue_number}} {{pbi_id}}',
                "stage_b": f'"{py_exe}" scripts/mock_cli_agent.py stage_b {{issue_number}} {{pbi_id}}',
                "stage_b1_req": f'"{py_exe}" scripts/mock_cli_agent.py stage_b1_req {{issue_number}} {{pbi_id}}',
                "stage_b2_arch": f'"{py_exe}" scripts/mock_cli_agent.py stage_b2_arch {{issue_number}} {{pbi_id}}',
                "stage_b3_detail": f'"{py_exe}" scripts/mock_cli_agent.py stage_b3_detail {{issue_number}} {{pbi_id}}',
                "stage_b4_impl": f'"{py_exe}" scripts/mock_cli_agent.py stage_b4_impl {{issue_number}} {{pbi_id}}',
                "stage_b5_test": f'"{py_exe}" scripts/mock_cli_agent.py stage_b5_test {{issue_number}} {{pbi_id}}',
                "stage_b6_rtm": f'"{py_exe}" scripts/mock_cli_agent.py stage_b6_rtm {{issue_number}} {{pbi_id}}',
            }
            # 旧構成テストのため独立AIレビュー併用は無効化して配線検証のみを行います
            cfg.setdefault("multi_agent_gate", {})["enable_ai_stage_a_review"] = False
            cfg["multi_agent_gate"]["enable_ai_stage_b_review"] = False
            # Stage B で生成された stage_b_executed.txt の存在を検証する DoD コマンド（実測stdout出力付き）を設定します
            cfg["daemon"]["branch_strategy"] = "local_stacked"
            cfg["daemon"]["dod_commands"] = [
                f'"{py_exe}" -c "import pathlib, sys; print(\'npm run build ok\'); sys.exit(0 if pathlib.Path(\'stage_b_executed.txt\').is_file() else 1)"'
            ]
            # 設定ファイルを一時リポジトリへ保存します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # 実Gitリポジトリを初期化し、split経路の実証跡検証を通過させます
            if str(REPO_ROOT / "tests") not in sys.path:
                sys.path.insert(0, str(REPO_ROOT / "tests"))
            from _handoff_test_support import ensure_test_git_repo
            ensure_test_git_repo(tmp_root)
            # 本テストはワーカー/DoD配線検証のため legacy_single 退避経路を使用します
            cfg["daemon"]["stage_execution_mode"] = "split"
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

            # 本番モード（allow_builtin_fallback=False, worker_runner=None）でsplitモード1サイクルを実行します
            from _handoff_test_support import explicit_simulated_split_metrics
            import autonomous_daemon as _ad_mod
            with explicit_simulated_split_metrics(_ad_mod, total_tests=1, passed=True):
                summary = run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=[
                        {
                            "number": 77,
                            "title": "fix: verify real worker and dod command wiring",
                            "state": "open",
                            "labels": ["bug"],
                            "blocked_by": [],
                        }
                    ],
                    max_iterations=1,
                    allow_builtin_fallback=False,
                    verbose=False,
                )
            # Issue #77 が完了していることを確認します
            self.assertEqual(summary["completed_issues"], [77])
            # Stage B のサブプロセスが実際に実行されてマーカーファイルが生成されたことを確認します
            self.assertTrue((tmp_root / "stage_b_executed.txt").is_file())
            # PRドラフトが生成されたことを確認します
            self.assertEqual(len(summary["generated_prs"]), 1)

            # DoDコマンドが失敗した場合に DOD_FAILED_SKIPPED になることも確認します
            ok_dod, _ = run_configured_dod_commands(
                repo_root=tmp_root,
                issue_info={"issue_number": 77},
                dod_commands=[f'"{py_exe}" -c "import sys; sys.exit(1)"'],
            )
            # DoD判定がFalseとなることを確認します
            self.assertFalse(ok_dod)


# @test TEST-UT-014
# PBI related_issue_numbers 検証・3段階厳密一致・B案衝突回避採番（Issue #35 / PBI-030）の単体テストクラスです
class TestPbiIssueMatchingAndCollisionAllocation(unittest.TestCase):
    # AC-1 & AC-2 & AC-3: related_issue_numbers検証、3段階優先厳密一致、およびB案採番を検証します
    def test_related_issue_numbers_gate_strict_matching_and_b_plan_allocation(self) -> None:
        # verify_rtm モジュールを動的ロードします
        rtm_path = REPO_ROOT / ".agents" / "skills" / "ipa-traceability-validator" / "scripts" / "verify_rtm.py"
        rtm_spec = importlib.util.spec_from_file_location("verify_rtm_ut014", rtm_path)
        rtm_mod = importlib.util.module_from_spec(rtm_spec)
        rtm_spec.loader.exec_module(rtm_mod)

        # 一時ディレクトリで検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # バックログ3ディレクトリを作成します
            todo_dir = tmp_root / "docs" / "backlog" / "todo"
            in_prog_dir = tmp_root / "docs" / "backlog" / "in_progress"
            done_dir = tmp_root / "docs" / "backlog" / "done"
            todo_dir.mkdir(parents=True, exist_ok=True)
            in_prog_dir.mkdir(parents=True, exist_ok=True)
            done_dir.mkdir(parents=True, exist_ok=True)

            # 1. evaluate_stage_a_to_b_gate による related_issue_numbers 必須・整数配列検査を確認します
            valid_pbi = todo_dir / "PBI-040_valid.md"
            valid_pbi.write_text(
                """---
pbi_id: "PBI-040"
title: "Valid PBI"
type: "bugfix"
status: "todo"
priority: "high"
related_issue_numbers: [40]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: []
---

# [PBI-040] Valid PBI

> 関連 GitHub Issue: [#40 - Valid](https://github.com/N-Y-Public/marp-slide-mcp/issues/40)

## 0. 解説
### 背景
関連番号の整合確認を行う必要がある。

### 作業内容
計画書の記載内容と関連情報の整合性を点検する。

### 未対応時の影響・実害
異なる課題番号が誤って紐づくおそれがある。

### 実施による効果
課題と計画書の対応関係を正確に保てる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** 検証したい
- **なぜなら (So that):** 正確性を担保するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- 検査

### 2.2 やらないこと (Out of Scope)
- なし

## 3. 受け入れ基準 (Acceptance Criteria)
- [ ] **AC-1:** Given 前提において, When 検査したとき, Then 合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
""",
                encoding="utf-8",
            )
            pass_gate = evaluate_stage_a_to_b_gate(valid_pbi, "ROLE-PM", "ROLE-ARCH")
            self.assertEqual(pass_gate["decision"], "PASS")

            # related_issue_numbers 欠落および不正書式がそれぞれ拒絶されることを確認します
            missing_pbi = todo_dir / "PBI-041_missing.md"
            missing_pbi.write_text(
                valid_pbi.read_text(encoding="utf-8").replace("related_issue_numbers: [40]\n", ""),
                encoding="utf-8",
            )
            missing_gate = evaluate_stage_a_to_b_gate(missing_pbi, "ROLE-PM", "ROLE-ARCH")
            self.assertEqual(missing_gate["decision"], "REJECT")
            self.assertTrue(any("PBI-FM-KEY" in v for v in missing_gate["violations"]))

            bad_fmt_pbi = todo_dir / "PBI-042_badfmt.md"
            bad_fmt_pbi.write_text(
                valid_pbi.read_text(encoding="utf-8").replace("related_issue_numbers: [40]", 'related_issue_numbers: ["abc"]'),
                encoding="utf-8",
            )
            bad_fmt_gate = evaluate_stage_a_to_b_gate(bad_fmt_pbi, "ROLE-PM", "ROLE-ARCH")
            self.assertEqual(bad_fmt_gate["decision"], "REJECT")
            self.assertTrue(any("PBI-FM-ISSUE" in v for v in bad_fmt_gate["violations"]))

            # verify_pbi_backlog でも欠落・書式不正が SSOT 統一コード（[PBI-FM-KEY] / [PBI-FM-ISSUE]）で検出されることを確認します
            rtm_errs, _ = rtm_mod.verify_pbi_backlog(
                tmp_root,
                "",
                {"REQ": {"REQ-FNC-013"}, "MOD": {"MOD-AUT-001"}, "TEST": set()},
            )
            issue_errs = [e for e in rtm_errs if "[PBI-FM-KEY]" in e or "[PBI-FM-ISSUE]" in e]
            self.assertEqual(len(issue_errs), 2)

            # 1.5 > 関連 GitHub Issue: 引用ブロックの欠落・空内容・不整合および空配列サンプル許容を検証します
            with tempfile.TemporaryDirectory() as quote_tmp:
                # 引用ブロック検証用の一時ルートを作成します
                quote_root = Path(quote_tmp)
                # バックログ配下ディレクトリを作成します
                q_todo = quote_root / "docs" / "backlog" / "todo"
                # 進行中ディレクトリパスを構築します
                q_prog = quote_root / "docs" / "backlog" / "in_progress"
                # 完了ディレクトリパスを構築します
                q_done = quote_root / "docs" / "backlog" / "done"
                # テンプレートディレクトリパスを構築します
                q_tpl_dir = quote_root / "docs" / "templates"
                # 各ディレクトリを作成します
                q_todo.mkdir(parents=True, exist_ok=True)
                # 進行中ディレクトリを作成します
                q_prog.mkdir(parents=True, exist_ok=True)
                # 完了ディレクトリを作成します
                q_done.mkdir(parents=True, exist_ok=True)
                # テンプレートディレクトリを作成します
                q_tpl_dir.mkdir(parents=True, exist_ok=True)
                # 正当PBI本文を取得します
                base_valid_text = valid_pbi.read_text(encoding="utf-8")
                # 元の引用行文字列を定義します
                orig_quote_line = "> 関連 GitHub Issue: [#40 - Valid](https://github.com/N-Y-Public/marp-slide-mcp/issues/40)"
                # 引用ブロック欠落PBIを作成します
                no_quote_pbi = q_todo / "PBI-040_noquote.md"
                # 引用行を除去して書き出します
                no_quote_pbi.write_text(base_valid_text.replace(orig_quote_line + "\n\n", ""), encoding="utf-8")
                # ゲート審査で [PBI-ISSUE-QUOTE] REJECT となることを確認します
                no_quote_gate = evaluate_stage_a_to_b_gate(no_quote_pbi, "ROLE-PM", "ROLE-ARCH")
                # REJECT 判定を検証します
                self.assertEqual(no_quote_gate["decision"], "REJECT")
                # PBI-ISSUE-QUOTE 違反が含まれることを検証します
                self.assertTrue(any("PBI-ISSUE-QUOTE" in v for v in no_quote_gate["violations"]))
                # 引用ブロック内容空のPBIを作成します
                empty_quote_pbi = q_todo / "PBI-041_emptyquote.md"
                # 引用内容を空にして書き出します
                empty_quote_pbi.write_text(base_valid_text.replace(orig_quote_line, "> 関連 GitHub Issue:"), encoding="utf-8")
                # ゲート審査で [PBI-ISSUE-QUOTE] REJECT となることを確認します
                empty_quote_gate = evaluate_stage_a_to_b_gate(empty_quote_pbi, "ROLE-PM", "ROLE-ARCH")
                # REJECT 判定を検証します
                self.assertEqual(empty_quote_gate["decision"], "REJECT")
                # PBI-ISSUE-QUOTE 違反が含まれることを検証します
                self.assertTrue(any("PBI-ISSUE-QUOTE" in v for v in empty_quote_gate["violations"]))
                # Frontmatter と異なるIssue番号を持つ引用不整合PBIを作成します
                mismatch_quote_pbi = q_todo / "PBI-042_mismatch.md"
                # 別Issueリンクに置換して書き出します
                mismatch_quote_pbi.write_text(base_valid_text.replace(orig_quote_line, "> 関連 GitHub Issue: [#99 - Other](https://github.com/N-Y-Public/marp-slide-mcp/issues/99)"), encoding="utf-8")
                # ゲート審査で [PBI-ISSUE-QUOTE] REJECT となることを確認します
                mismatch_gate = evaluate_stage_a_to_b_gate(mismatch_quote_pbi, "ROLE-PM", "ROLE-ARCH")
                # REJECT 判定を検証します
                self.assertEqual(mismatch_gate["decision"], "REJECT")
                # PBI-ISSUE-QUOTE 違反が含まれることを検証します
                self.assertTrue(any("PBI-ISSUE-QUOTE" in v for v in mismatch_gate["violations"]))
                # 関連Issue空配列かつサンプル注記付き引用を持つ正当PBIを作成します
                sample_ok_pbi = q_todo / "PBI-043_sample_ok.md"
                # 空配列とサンプル引用を設定します
                sample_text = base_valid_text.replace("related_issue_numbers: [40]", "related_issue_numbers: []").replace(orig_quote_line, "> 関連 GitHub Issue: なし（サンプルPBI）")
                # サンプルPBIを書き出します
                sample_ok_pbi.write_text(sample_text, encoding="utf-8")
                # ゲート審査で PASS となることを確認します
                sample_gate = evaluate_stage_a_to_b_gate(sample_ok_pbi, "ROLE-PM", "ROLE-ARCH")
                # PASS 判定を検証します
                self.assertEqual(sample_gate["decision"], "PASS")
                # 引用ブロック未記載のテンプレートを配置して検査対象に含めます
                (q_tpl_dir / "tpl_98_pbi_template.md").write_text("---\nrelated_issue_numbers: []\n---\n\n# [PBI-001] Title\n", encoding="utf-8")
                # verify_pbi_backlog 用の参照ID集合を構築します
                q_defined_sets = {"REQ": {"REQ-FNC-013"}, "MOD": {"MOD-AUT-001"}, "TEST": set()}
                # verify_pbi_backlog を実行してエラー一覧を取得します
                q_rtm_errs, _ = rtm_mod.verify_pbi_backlog(quote_root, "", q_defined_sets)
                # SSOT統一コード [PBI-ISSUE-QUOTE]（およびテンプレート検査 [PBI-ISSUE-QUOTE-ERR]）を抽出します
                q_quote_errs = [e for e in q_rtm_errs if "[PBI-ISSUE-QUOTE" in e]
                # 欠落・空内容・不整合・テンプレートの計4件が検出されることを確認します
                self.assertEqual(len(q_quote_errs), 4)

            # 2. _pbi_matches_issue の 3 段階優先厳密一致判定を確認します
            # 2a. Markdownリンク形式の別Issue完了済みPBI（done/PBI-024 for Issue #27）が Issue #24 と誤一致しないこと
            pbi_024 = done_dir / "PBI-024_antigravity_plugin_mcp_docker_unification.md"
            pbi_024.write_text(
                """---
pbi_id: "PBI-024"
title: "Docker unification"
type: "enhancement"
status: "done"
priority: "high"
related_issue_numbers: [27]
related_req_ids: ["REQ-FNC-008"]
related_mod_ids: ["MOD-INF-001"]
related_test_ids: ["TEST-IT-007"]
---

# [PBI-024] Docker unification

> 関連 GitHub Issue: [#27 - fix: mcp](https://github.com/N-Y-Public/marp-slide-mcp/issues/27)
""",
                encoding="utf-8",
            )
            self.assertFalse(_pbi_matches_issue(pbi_024, 24, require_explicit_match=True))
            self.assertTrue(_pbi_matches_issue(pbi_024, 27, require_explicit_match=True))

            # 2b. Frontmatterなし・複数行引用ブロック（PBI-011形式）で #11/#14/#15 全件に一致すること
            pbi_011 = done_dir / "PBI-011_docs.md"
            pbi_011.write_text(
                """# [PBI-011] Onboarding

> 関連 GitHub Issue:
> - [#11 - docs](https://github.com/N-Y-Public/marp-slide-mcp/issues/11)
> - [#14 - docs](https://github.com/N-Y-Public/marp-slide-mcp/issues/14)
> - [#15 - docs](https://github.com/N-Y-Public/marp-slide-mcp/issues/15)

本文に Issue #999 の記述があってもヘッダー優先により #999 とは不一致。
""",
                encoding="utf-8",
            )
            self.assertTrue(_pbi_matches_issue(pbi_011, 14, require_explicit_match=True))
            self.assertFalse(_pbi_matches_issue(pbi_011, 999, require_explicit_match=True))

            # 2c. 本文中の背景言及（#24）があっても Frontmatter / 引用ヘッダー（#35）が優先されること
            pbi_030_like = todo_dir / "PBI-030_bg.md"
            pbi_030_like.write_text(
                """---
pbi_id: "PBI-030"
related_issue_numbers: [35]
---

> 関連 GitHub Issue: [#35 - fix](https://github.com/N-Y-Public/marp-slide-mcp/issues/35)

背景: Issue #24 処理時に発生。
""",
                encoding="utf-8",
            )
            self.assertFalse(_pbi_matches_issue(pbi_030_like, 24, require_explicit_match=True))
            self.assertTrue(_pbi_matches_issue(pbi_030_like, 35, require_explicit_match=True))

            # 2d. Issue番号未記載の汎用PBI（PBI-001_sample.md形式）は厳密モードで False になること
            generic_pbi = todo_dir / "PBI-001_sample.md"
            generic_pbi.write_text("# [PBI-001] Sample\n\nIssue記載なし。\n", encoding="utf-8")
            self.assertFalse(_pbi_matches_issue(generic_pbi, 24, require_explicit_match=True))
            self.assertTrue(_pbi_matches_issue(generic_pbi, 24, require_explicit_match=False))

            # 3. allocate_pbi_id_for_issue の B案 3 分岐を検証します
            # 3a. 衝突時（Issue #24 に対し PBI-024 が別 Issue #27 で使用済み、最大連番は PBI-042）→ PBI-043
            self.assertEqual(allocate_pbi_id_for_issue(tmp_root, 24), "PBI-043")
            # 3b. 非衝突時（Issue #50 に対し PBI-050 未使用）→ PBI-050
            self.assertEqual(allocate_pbi_id_for_issue(tmp_root, 50), "PBI-050")
            # 3c. 既存再利用および優先順（in_progress > todo > done、同一ディレクトリ連番降順）を確認します
            dup_todo = todo_dir / "PBI-044_issue60_todo.md"
            dup_todo.write_text("---\nrelated_issue_numbers: [60]\n---\n", encoding="utf-8")
            dup_prog_low = in_prog_dir / "PBI-045_issue60_prog1.md"
            dup_prog_low.write_text("---\nrelated_issue_numbers: [60]\n---\n", encoding="utf-8")
            dup_prog_high = in_prog_dir / "PBI-046_issue60_prog2.md"
            dup_prog_high.write_text("---\nrelated_issue_numbers: [60]\n---\n", encoding="utf-8")
            self.assertEqual(allocate_pbi_id_for_issue(tmp_root, 60), "PBI-046")


# @test TEST-ST-022
# 既存PBI衝突時の誤レジューム防止・本番モード空完了遮断・実リポジトリ全PBI整備（Issue #35 / PBI-030）の総合テストクラスです
class TestPbiCollisionEmptyCompletionPreventionSystem(unittest.TestCase):
    # AC-2 & AC-3 & AC-4: 衝突回避・空完了遮断・全PBIのrelated_issue_numbers完備を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_collision_avoidance_empty_completion_block_and_repo_pbis(self) -> None:
        # 1. 実リポジトリ配下の全PBI（PBI-001〜PBI-030）とテンプレートに related_issue_numbers と > 関連 GitHub Issue: 引用ブロックが定義されていることを確認します
        tpl_pbi_text = (REPO_ROOT / "docs" / "templates" / "tpl_98_pbi_template.md").read_text(encoding="utf-8")
        # テンプレートに > 関連 GitHub Issue: 引用ブロックが存在することを検証します
        self.assertRegex(tpl_pbi_text, r"(?m)^>\s*関連\s*GitHub\s*Issue:\s*\S+")
        repo_pbis = sorted((REPO_ROOT / "docs" / "backlog").rglob("PBI-*.md"))
        # 30件以上のPBIが存在することを確認します
        self.assertGreaterEqual(len(repo_pbis), 30)
        # 各PBIのFrontmatterと引用ブロックが整備されていることを検証します
        for pbi_file in repo_pbis:
            # PBI全文を読み込みます
            pbi_text = pbi_file.read_text(encoding="utf-8")
            # 抽出元区分を取得します
            src_kind, _nums = extract_pbi_issue_numbers(pbi_text)
            # すべて frontmatter から抽出されることを確認します
            self.assertEqual(src_kind, "frontmatter", f"Missing related_issue_numbers frontmatter in {pbi_file.name}")
            # すべて > 関連 GitHub Issue: 引用ブロックを持つことを確認します
            self.assertRegex(pbi_text, r"(?m)^>\s*関連\s*GitHub\s*Issue:\s*.*$", f"Missing quote block in {pbi_file.name}")

        # 実リポジトリの PBI-024 が Issue #24 に誤一致せず Issue #27 にのみ一致することを確認します
        from validation_rules_ssot import resolve_pbi_path
        real_pbi_024 = resolve_pbi_path(REPO_ROOT, "PBI-024")
        self.assertFalse(_pbi_matches_issue(real_pbi_024, 24, require_explicit_match=True))
        self.assertTrue(_pbi_matches_issue(real_pbi_024, 27, require_explicit_match=True))

        # 2. 一時GitリポジトリでIssue #24の衝突回避と本番モード空完了遮断を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # ディレクトリを準備します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # テンプレート・設定をコピーします
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            # 過去の別Issue (#27) 用 PBI-024 および PBI-029 を配置します
            (tmp_root / "docs" / "backlog" / "done" / "PBI-024_other.md").write_text(
                real_pbi_024.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (tmp_root / "docs" / "backlog" / "done" / "PBI-029_other.md").write_text(
                resolve_pbi_path(REPO_ROOT, "PBI-029").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 一時Gitリポジトリを初期化して初期コミットを作成します
            subprocess.run(["git", "init"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"], cwd=str(tmp_root), check=True, capture_output=True)

            # Stage A で PBI-030 を todo/ に作成し、Stage B は何も変更せず終了コード0で終わる空ワーカーを用意します
            py_exe = Path(sys.executable).as_posix()
            noop_agent = tmp_root / "scripts" / "noop_stage_b_agent.py"
            noop_agent.write_text(
                """#!/usr/bin/env python3
import sys
from pathlib import Path

stage = sys.argv[1]
issue_num = int(sys.argv[2])
pbi_id = sys.argv[3]
repo = Path.cwd()
if stage == "stage_a":
    p = repo / "docs" / "backlog" / "todo" / f"{pbi_id}_issue_{issue_num}.md"
    p.write_text(f'''---
pbi_id: "{pbi_id}"
title: "Issue {issue_num} task"
type: "bugfix"
status: "todo"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: []
---

# [{pbi_id}] Issue {issue_num} task

> 関連 GitHub Issue: [#{issue_num}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
対象課題の修正方針を整理する必要がある。

### 作業内容
修正計画を作成して品質点検までを実施する。

### 未対応時の影響・実害
未実施の修正が誤って完了扱いになるおそれがある。

### 実施による効果
修正漏れを防ぎ品質を担保できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** Issue #{issue_num} を修正したい
- **なぜなら (So that):** 空完了を防ぐため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- 修正

### 2.2 やらないこと (Out of Scope)
- なし

## 3. 受け入れ基準 (Acceptance Criteria)
- [ ] **AC-1:** Given 前提において, When 実行したとき, Then 完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- なし
''', encoding="utf-8")
""",
                encoding="utf-8",
            )
            # 設定を書き込んで初期コミットします
            cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            cfg["daemon"]["worker_commands"] = {
                "stage_a": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_a {{issue_number}} {{pbi_id}}',
                "stage_b": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b {{issue_number}} {{pbi_id}}',
                "stage_b1_req": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b1_req {{issue_number}} {{pbi_id}}',
                "stage_b2_arch": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b2_arch {{issue_number}} {{pbi_id}}',
                "stage_b3_detail": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b3_detail {{issue_number}} {{pbi_id}}',
                "stage_b4_impl": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b4_impl {{issue_number}} {{pbi_id}}',
                "stage_b5_test": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b5_test {{issue_number}} {{pbi_id}}',
                "stage_b6_rtm": f'"{py_exe}" scripts/noop_stage_b_agent.py stage_b6_rtm {{issue_number}} {{pbi_id}}',
            }
            # 旧構成テストのため独立AIレビュー併用およびローカルスタック分岐を無効化して空完了遮断を検証します
            cfg.setdefault("multi_agent_gate", {})["enable_ai_stage_a_review"] = False
            cfg["multi_agent_gate"]["enable_ai_stage_b_review"] = False
            cfg.setdefault("daemon", {})["branch_strategy"] = "local_stacked"
            # 空完了遮断の直接検証のため legacy_single 退避経路を使用します
            cfg["daemon"]["stage_execution_mode"] = "split"
            cfg["daemon"]["dod_commands"] = [f'"{py_exe}" -c "import sys; sys.exit(0)"']
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(tmp_root), check=True, capture_output=True)

            # 本番モードで Issue #24 を処理させると、PBI-030 として起票され Stage B 空完了が遮断されることを確認します
            summary = run_master_orchestrator_daemon(
                repo_root=tmp_root,
                issues=[{"number": 24, "title": "fix: test issue 24", "state": "open", "labels": ["bug"], "blocked_by": []}],
                max_iterations=1,
                allow_builtin_fallback=False,
                verbose=False,
            )
            # 空完了が遮断されて escalated_issues へ隔離され、PRドラフトが生成されないことを確認します
            self.assertEqual(summary["completed_issues"], [])
            self.assertEqual(summary["escalated_issues"], [24])
            self.assertEqual(summary["generated_prs"], [])
            self.assertEqual(summary["cycle_logs"][0]["status"], "STAGE_B_SPLIT_FAILED_SKIPPED")
            # PBI-024 と衝突せず PBI-030 として生成されたことを確認します
            self.assertTrue((tmp_root / "docs" / "backlog" / "todo" / "PBI-030_issue_24.md").is_file())

            # 3. Git環境で PBI を独立レビュー前に done/ へ移動すると ERR-VAL-005 で遮断され、in_progress/testing でも成果物差分0件なら空完了として遮断されることを検証します
            head_hash = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(tmp_root), capture_output=True, text=True).stdout.strip()
            todo_30_text = (tmp_root / "docs" / "backlog" / "todo" / "PBI-030_issue_24.md").read_text(encoding="utf-8")
            done_30 = tmp_root / "docs" / "backlog" / "done" / "PBI-030_issue_24.md"
            done_30.write_text(
                todo_30_text.replace('status: "todo"', 'status: "done"').replace("- [ ] **AC-1:**", "- [x] **AC-1:**"),
                encoding="utf-8",
            )
            (tmp_root / "docs" / "backlog" / "todo" / "PBI-030_issue_24.md").unlink()
            st_done = subprocess.run(["git", "status", "--porcelain"], cwd=str(tmp_root), capture_output=True, text=True).stdout.strip()
            ok_done, msg_done = verify_stage_b_completion(
                repo_root=tmp_root,
                pbi_id="PBI-030",
                issue_number=24,
                git_before=(head_hash, st_done),
                resumed_completed=False,
            )
            self.assertFalse(ok_done)
            self.assertIn("ERR-VAL-005", msg_done)
            # in_progress/testing 状態へ戻し、差分0件なら空完了として遮断されることも検証します
            done_30.unlink()
            ip_30 = tmp_root / "docs" / "backlog" / "in_progress" / "PBI-030_issue_24.md"
            ip_30.write_text(
                todo_30_text.replace('status: "todo"', 'status: "testing"').replace("- [ ] **AC-1:**", "- [x] **AC-1:**"),
                encoding="utf-8",
            )
            st_now = subprocess.run(["git", "status", "--porcelain"], cwd=str(tmp_root), capture_output=True, text=True).stdout.strip()
            ok_diff, msg_diff = verify_stage_b_completion(
                repo_root=tmp_root,
                pbi_id="PBI-030",
                issue_number=24,
                git_before=(head_hash, st_now),
                resumed_completed=False,
            )
            # 差分0件のため遮断されることを確認します
            self.assertFalse(ok_diff)
            self.assertIn("空完了", msg_diff)


# @test TEST-UT-016
# プロバイダ別worker_commands正本化・トップレベルカスタム上書き互換・不在時フォールバックの単体テストクラスです
class TestWorkerCommandsSsotAndOverride(unittest.TestCase):
    # AC-1, AC-3, AC-4: 既定解決時のSSOT参照、カスタム上書き補完、および設定不在時フォールバックを検証します
    def test_worker_commands_ssot_custom_override_and_fallback(self) -> None:
        # 実リポジトリのautonomous_config.jsonを読み込みます
        real_cfg = load_autonomous_config(REPO_ROOT)
        # トップレベルdaemon.worker_commandsの既定値が空辞書であることを確認します
        self.assertEqual(real_cfg["daemon"].get("worker_commands"), {})
        # プロバイダ未指定（デフォルトantigravity）でのテンプレート解決を実行します
        default_tpls = resolve_worker_command_templates(REPO_ROOT)
        # antigravity明示指定でのテンプレート解決を実行します
        agy_tpls = resolve_worker_command_templates(REPO_ROOT, "antigravity")
        # 正本であるagent_providers.antigravity.worker_commandsを取得します
        expected_agy = real_cfg["daemon"]["agent_providers"]["antigravity"]["worker_commands"]
        # デフォルト解決結果が正本と完全一致することを確認します
        self.assertEqual(default_tpls, expected_agy)
        # antigravity明示指定結果も正本と完全一致することを確認します
        self.assertEqual(agy_tpls, expected_agy)
        # stage_aに必要なPBIパス指定が含まれることを確認します
        self.assertIn("docs/backlog/todo/{pbi_id}_*.md", agy_tpls["stage_a"])
        # stage_aにFrontmatterのrelated_issue_numbers付与指示が含まれることを確認します
        self.assertIn("related_issue_numbers: [{issue_number}]", agy_tpls["stage_a"])
        # stage_aに引用ブロック付与指示が含まれることを確認します
        self.assertIn("'> 関連 GitHub Issue:'", agy_tpls["stage_a"])
        # stage_aに[A-Plan]コミット指示が含まれることを確認します
        self.assertIn("[A-Plan]", agy_tpls["stage_a"])

        # 一時ディレクトリを作成してトップレベルカスタム上書きと設定不在時フォールバックを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # scriptsディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)

            # 設定ファイル不在時のフォールバック辞書を取得します
            fallback_cfg = load_autonomous_config(tmp_root)
            # フォールバック設定のトップレベルworker_commandsが空辞書であることを確認します
            self.assertEqual(fallback_cfg["daemon"].get("worker_commands"), {})
            # 設定ファイル不在時の解決結果がantigravity既定定義と完全一致することを確認します
            self.assertEqual(
                resolve_worker_command_templates(tmp_root),
                get_default_agent_providers()["antigravity"]["worker_commands"],
            )

            # 部分上書き（stage_aのみトップレベル指定）用の設定を準備します
            partial_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # トップレベルworker_commandsにstage_aのみカスタム値を設定します
            partial_cfg["daemon"]["worker_commands"] = {"stage_a": "custom_stage_a_cmd"}
            # 一時リポジトリへ設定ファイルを保存します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(partial_cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # デフォルトプロバイダで解決すると明示キーのみ上書きされreview_gate/stage_bは補完されることを確認します
            partial_agy = resolve_worker_command_templates(tmp_root, "antigravity")
            # stage_aがカスタム値で上書きされていることを確認します
            self.assertEqual(partial_agy["stage_a"], "custom_stage_a_cmd")
            # 未指定のreview_gateがantigravity既定値から補完されていることを確認します
            self.assertEqual(partial_agy["review_gate"], expected_agy["review_gate"])
            # 未指定のstage_bがantigravity既定値から補完されていることを確認します
            self.assertEqual(partial_agy["stage_b"], expected_agy["stage_b"])

            # customプロバイダ指定時はトップレベル指定キーのみが返却されることを確認します
            custom_only = resolve_worker_command_templates(tmp_root, "custom")
            # customプロバイダのstage_aがトップレベル値であることを確認します
            self.assertEqual(custom_only, {"stage_a": "custom_stage_a_cmd"})

            # 非既定プロバイダ（claude-code）指定時はプロバイダ固有定義が優先維持されることを確認します
            non_default_claude = resolve_worker_command_templates(tmp_root, "claude-code")
            # claude-codeのstage_aがプロバイダ固有定義のままであることを確認します
            self.assertEqual(
                non_default_claude["stage_a"],
                real_cfg["daemon"]["agent_providers"]["claude-code"]["worker_commands"]["stage_a"],
            )

            # stage_aとstage_b双方のカスタム上書きを設定します
            both_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # トップレベルworker_commandsにstage_aとstage_bを設定します
            both_cfg["daemon"]["worker_commands"] = {
                "stage_a": "custom_a_both",
                "stage_b": "custom_b_both",
            }
            # 一時リポジトリへ保存します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(both_cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # デフォルトプロバイダで双方上書きされreview_gateは補完されることを確認します
            both_agy = resolve_worker_command_templates(tmp_root, "antigravity")
            # stage_aがカスタム値であることを確認します
            self.assertEqual(both_agy["stage_a"], "custom_a_both")
            # stage_bがカスタム値であることを確認します
            self.assertEqual(both_agy["stage_b"], "custom_b_both")
            # review_gateが既定値から補完されることを確認します
            self.assertEqual(both_agy["review_gate"], expected_agy["review_gate"])


# @test TEST-ST-024
# autonomous_config.jsonとautonomous_daemon.pyの全プロバイダ定義完全同期およびQ-09準拠の総合テストクラスです
class TestProviderConfigExactSyncAndCompliance(unittest.TestCase):
    # AC-2, AC-5: JSONとPythonのプロバイダ定義完全一致、全4プロバイダ必須指示包含、およびQ-09準拠を検証します
    def test_real_config_and_daemon_provider_definitions_exact_sync(self) -> None:
        # 実リポジトリのautonomous_config.jsonを読み込みます
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # JSON内のagent_providers辞書を取得します
        json_providers = real_cfg["daemon"]["agent_providers"]
        # Python内の組み込みプロバイダ定義辞書を取得します
        py_providers = get_default_agent_providers()
        # JSONとPythonのプロバイダ定義が1文字の差異もなく完全一致することを検証します
        self.assertEqual(json_providers, py_providers)

        # 全組み込み非カスタムプロバイダ（8種）の展開結果を順次検証します
        from scripts.autonomous_daemon import _build_worker_stage_prompts
        # --prompt-file 方式用の標準プロンプト本文辞書を取得します
        stage_prompts = _build_worker_stage_prompts()
        # custom 以外の全プロバイダを網羅検証します
        for provider_name in [k for k in py_providers.keys() if k != "custom"]:
            # 解決済みテンプレートを取得します
            tpls = resolve_worker_command_templates(REPO_ROOT, provider_name)
            # --prompt-file 方式は共通プロンプト本文を検証対象とします
            stage_a_target = stage_prompts["stage_a"] if "{prompt_file}" in tpls["stage_a"] else tpls["stage_a"]
            # Stage B も同様に検証対象文字列を決定します
            stage_b_target = stage_prompts["stage_b"] if "{prompt_file}" in tpls["stage_b"] else tpls["stage_b"]
            # stage_aにPBI保存先パターンが含まれることを検証します
            self.assertIn("docs/backlog/todo/{pbi_id}_*.md", stage_a_target)
            # stage_aにrelated_issue_numbers付与指示が含まれることを検証します
            self.assertIn("related_issue_numbers: [{issue_number}]", stage_a_target)
            # stage_aに引用ブロック付与指示が含まれることを検証します
            self.assertIn("'> 関連 GitHub Issue:'", stage_a_target)
            # stage_aに[A-Plan]コミット指示が含まれることを検証します
            self.assertIn("[A-Plan]", stage_a_target)
            # stage_bに7区分コミット指示が含まれることを検証します
            self.assertIn("[B1-Req]〜[B6-RTM]", stage_b_target)

        # ハングル文字混入を検出する正規表現を定義します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 検査対象の設定・デーモンファイルを走査します
        for rel_path in ("scripts/autonomous_config.json", "scripts/autonomous_daemon.py"):
            # ファイル内容をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パスパターンが混入していないことを検証します
            self.assertIsNone(
                re.search("(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+)", content),
                f"Host path found in {rel_path}",
            )
            # ハングル文字が混入していないことを検証します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# @test TEST-UT-017
# 設定ファイル由来のパス安全解決・カスタム出力先反映・リポジトリ外脱出遮断の単体テストクラスです
class TestConfiguredRuntimePathResolutionAndGuard(unittest.TestCase):
    # AC-4: resolve_configured_repo_path、generate_pr_draft_file、およびCLIエントリポイントのパス解決と脱出遮断を検証します
    def test_configured_path_resolution_custom_output_and_traversal_guard(self) -> None:
        # 一時リポジトリを作成してカスタム設定と脱出設定の双方を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # scriptsディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # 日報・週報テンプレートを複製します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                # テンプレート本文を書き出します
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )

            # 1. resolve_configured_repo_path の既定値フォールバックとカスタム相対パス解決を検証します
            default_resolved = resolve_configured_repo_path(tmp_root, None, "docs/reports/daemon_state.json")
            # 既定相対パスがリポジトリルート配下へ解決されることを確認します
            self.assertEqual(default_resolved, (tmp_root / "docs" / "reports" / "daemon_state.json").resolve())
            # カスタム相対パスの解決結果を取得します
            custom_resolved = resolve_configured_repo_path(tmp_root, "custom_out/state.json", "docs/reports/daemon_state.json")
            # カスタム相対パスが期待通りに解決されることを確認します
            self.assertEqual(custom_resolved, (tmp_root / "custom_out" / "state.json").resolve())

            # 2. 絶対パス指定およびリポジトリ外脱出パスが ValueError で遮断されることを検証します
            abs_probe = str((tmp_root / "abs_state.json").resolve())
            # 絶対パス投入時に ValueError が送出されることを確認します
            with self.assertRaises(ValueError):
                # 絶対パスを投入します
                resolve_configured_repo_path(tmp_root, abs_probe, "docs/reports/daemon_state.json")
            # 相対パストラバーサル投入時に ValueError が送出されることを確認します
            with self.assertRaises(ValueError):
                # 親ディレクトリ脱出パスを投入します
                resolve_configured_repo_path(tmp_root, "../outside_state.json", "docs/reports/daemon_state.json")

            # 3. 有効なカスタム相対パス設定で PR ドラフトと状態ファイルが設定先へ生成されることを検証します
            cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # PRドラフト出力先をカスタム相対パスへ設定します
            cfg["daemon"]["pr_drafts_dir"] = "custom_out/pr_drafts"
            # 状態ファイル出力先をrepositories[0]正本へカスタム相対パス設定します
            cfg["repositories"][0]["state_file_path"] = "custom_out/state.json"
            # 設定JSONを書き出します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # generate_pr_draft_file がカスタム出力先へ生成することを検証します
            pr_rel = generate_pr_draft_file(
                repo_root=tmp_root,
                issue_info={"issue_number": 40, "title": "fix: custom path"},
                pbi_id="PBI-033",
                pbi_rel_path="docs/backlog/done/PBI-033_prevent_daemon_runtime_git_pollution.md",
            )
            # 返却相対パスがカスタムディレクトリ配下であることを確認します
            self.assertEqual(pr_rel, "custom_out/pr_drafts/PR_issue_40_PBI-033.md")
            # 実ファイルが存在することを確認します
            self.assertTrue((tmp_root / pr_rel).is_file())

            # autonomous_daemon.main が --state-json 省略時に設定パスへ出力することを検証します
            with contextlib.redirect_stdout(io.StringIO()):
                # 1サイクルのみオフライン実行します
                rc_daemon = autonomous_daemon_main(["--repo-root", str(tmp_root), "--no-github-fetch", "--once", "--quiet"])
            # 正常終了コードを確認します
            self.assertEqual(rc_daemon, 0)
            # カスタム状態ファイルが生成されたことを確認します
            custom_state_file = tmp_root / "custom_out" / "state.json"
            # ファイル実在を確認します
            self.assertTrue(custom_state_file.is_file())
            # run-daemon 側の検証用に一旦削除します
            custom_state_file.unlink()

            # autonomous_dev_loop.main (run-daemon) も --state-json 省略時に設定パスへ出力することを検証します
            with contextlib.redirect_stdout(io.StringIO()):
                # run-daemon サブコマンドを実行します
                rc_loop = autonomous_dev_loop_main(
                    ["run-daemon", "--repo-root", str(tmp_root), "--no-github-fetch", "--once", "--quiet"]
                )
            # 正常終了コードを確認します
            self.assertEqual(rc_loop, 0)
            # カスタム状態ファイルが再生成されたことを確認します
            self.assertTrue(custom_state_file.is_file())

            # 4. リポジトリ外脱出パス設定時は全関数・CLIが ValueError で遮断し外部へ書き込まないことを検証します
            cfg["daemon"]["pr_drafts_dir"] = "../outside_pr_drafts"
            # 状態ファイルにもrepositories[0]正本へ脱出パスを設定します
            cfg["repositories"][0]["state_file_path"] = "../outside_state.json"
            # 異常設定JSONを書き出します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # generate_pr_draft_file の脱出遮断を検証します
            with self.assertRaises(ValueError):
                # 脱出設定でPRドラフト生成を試みます
                generate_pr_draft_file(
                    repo_root=tmp_root,
                    issue_info={"issue_number": 40, "title": "fix: escape"},
                    pbi_id="PBI-033",
                    pbi_rel_path="docs/backlog/done/PBI-033_prevent_daemon_runtime_git_pollution.md",
                )
            # autonomous_daemon.main の脱出遮断を検証します
            with self.assertRaises(ValueError):
                # 脱出設定でデーモンCLI起動を試みます
                autonomous_daemon_main(["--repo-root", str(tmp_root), "--no-github-fetch", "--once", "--quiet"])
            # autonomous_dev_loop.main (run-daemon) の脱出遮断を検証します
            with self.assertRaises(ValueError):
                # 脱出設定で run-daemon CLI起動を試みます
                autonomous_dev_loop_main(
                    ["run-daemon", "--repo-root", str(tmp_root), "--no-github-fetch", "--once", "--quiet"]
                )
            # リポジトリ親ディレクトリに脱出ファイルが生成されていないことを確認します
            self.assertFalse((tmp_root.parent / "outside_state.json").exists())
            # リポジトリ親ディレクトリに脱出PRディレクトリが生成されていないことを確認します
            self.assertFalse((tmp_root.parent / "outside_pr_drafts").exists())


# Dockerコンテナ内のGit worktreeで .git ファイルの gitdir が到達不能かを判定するヘルパー関数です
def _is_unreachable_worktree_git_file(repo_root: Path) -> bool:
    # リポジトリ直下の .git パスを取得します
    dot_git = repo_root / ".git"
    # .git が通常ファイル（worktreeポインタ）でない場合は対象外として False を返します
    if not dot_git.is_file():
        # 通常ディレクトリまたは不在のため False を返します
        return False
    # .git ファイルの内容をUTF-8で読み込みます
    content = dot_git.read_text(encoding="utf-8", errors="replace")
    # 各行を走査して gitdir: プレフィックス行を探します
    for raw_line in content.splitlines():
        # 前後の空白を除去した行文字列を取得します
        line = raw_line.strip()
        # gitdir: で始まる行が見つかった場合に参照先を解決します
        if line.startswith("gitdir:"):
            # コロン以降の参照先パス文字列を抽出します
            raw_gitdir = line.split(":", 1)[1].strip()
            # 参照先が空文字の場合は破損扱いとして False を返します
            if not raw_gitdir:
                # フォールバック対象外のため False を返します
                return False
            # 抽出したパス文字列を Path オブジェクトへ変換します
            gitdir_path = Path(raw_gitdir)
            # 相対パスの場合は repo_root 基準で絶対パスへ解決します
            if not gitdir_path.is_absolute():
                # repo_root と結合して正規化パスを取得します
                gitdir_path = (repo_root / gitdir_path).resolve()
            # 参照先ディレクトリが存在しない（コンテナ内から到達不能）場合に True を返します
            return not gitdir_path.exists()
    # gitdir: プレフィックスが見つからない破損ファイルはフォールバック対象外とします
    return False


# 実リポジトリのランタイム生成物非追跡状態（および到達不能worktree時のフォールバック）を検証するヘルパー関数です
def _verify_repo_runtime_tracking(repo_root: Path, test_case: unittest.TestCase) -> None:
    # check=False で git ls-files を実行し終了コードと出力を取得します
    ls_proc = subprocess.run(
        ["git", "-c", "safe.directory=*", "ls-files", "docs/reports/daemon_state.json", "docs/reports/pr_drafts"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        check=False,
    )
    # 終了コード 0 の場合は追跡ファイル一覧を通常どおり検証します
    if ls_proc.returncode == 0:
        # 追跡ファイル一覧を行配列として取得します
        tracked_files = [line.strip() for line in ls_proc.stdout.splitlines() if line.strip()]
        # daemon_state.json が追跡対象に含まれないことを確認します
        test_case.assertNotIn("docs/reports/daemon_state.json", tracked_files)
        # PR_issue_*.md が追跡対象に含まれないことを確認します
        test_case.assertFalse(any("PR_issue_" in item for item in tracked_files))
        # .gitkeep が追跡されていることを確認します
        test_case.assertIn("docs/reports/pr_drafts/.gitkeep", tracked_files)
        # 検証完了のため早期リターンします
        return
    # 終了コード 128 かつ到達不能な worktree .git 環境の場合のみフォールバック検証を行います
    if ls_proc.returncode == 128 and _is_unreachable_worktree_git_file(repo_root):
        # .gitkeep ファイルが実在することを確認します
        test_case.assertTrue((repo_root / "docs" / "reports" / "pr_drafts" / ".gitkeep").is_file())
        # フォールバック検証完了のためリターンします
        return
    # 上記以外のエラーはサイレントに握り潰さず CalledProcessError を送出します
    raise subprocess.CalledProcessError(
        ls_proc.returncode,
        ls_proc.args,
        output=ls_proc.stdout,
        stderr=ls_proc.stderr,
    )


# @test TEST-UT-037
# Git worktree到達不能環境判定ヘルパーおよび異常系CalledProcessError送出の単体テストクラスです
class TestWorktreeGitFallbackUnit(unittest.TestCase):
    # AC-1, AC-2, AC-3: 通常/到達可能/到達不能/破損の各種 .git 構成における判定と例外送出を検証します
    def test_worktree_git_file_detection_and_error_handling(self) -> None:
        # 一時ディレクトリを作成して各種 .git 構成を模擬します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 1. 通常 .git ディレクトリの場合は False となり非ゼロ終了時に CalledProcessError を送出します
            normal_repo = tmp_root / "normal_repo"
            # .git ディレクトリを作成します
            (normal_repo / ".git").mkdir(parents=True, exist_ok=True)
            # 通常リポジトリでは到達不能 worktree と判定されないことを確認します
            self.assertFalse(_is_unreachable_worktree_git_file(normal_repo))
            # 非ゼロ終了を返すモックで CalledProcessError が送出されることを確認します
            with patch(
                "tests.test_autonomous_dev_system.subprocess.run",
                return_value=subprocess.CompletedProcess(args=["git"], returncode=128, stdout="", stderr="fatal"),
            ):
                # 例外送出を検証します
                with self.assertRaises(subprocess.CalledProcessError):
                    # 検証ヘルパーを実行します
                    _verify_repo_runtime_tracking(normal_repo, self)

            # 2. 到達可能な相対 gitdir を持つ worktree .git ファイルの場合は False となります
            reachable_repo = tmp_root / "reachable_repo"
            # リポジトリディレクトリを作成します
            reachable_repo.mkdir(parents=True, exist_ok=True)
            # 実在する相対 gitdir 先ディレクトリを作成します
            (tmp_root / "shared_gitdir" / "worktrees" / "wt1").mkdir(parents=True, exist_ok=True)
            # 相対パスの gitdir ポインタを書き込みます
            (reachable_repo / ".git").write_text("gitdir: ../shared_gitdir/worktrees/wt1\n", encoding="utf-8")
            # 到達可能な worktree は False となることを確認します
            self.assertFalse(_is_unreachable_worktree_git_file(reachable_repo))

            # 3. 到達不能な絶対/相対 gitdir を持つ worktree .git ファイルは True となり exit 128 でフォールバック成功します
            unreachable_repo = tmp_root / "unreachable_repo"
            # フォールバック検証対象の .gitkeep 配置ディレクトリを作成します
            (unreachable_repo / "docs" / "reports" / "pr_drafts").mkdir(parents=True, exist_ok=True)
            # .gitkeep ファイルを配置します
            (unreachable_repo / "docs" / "reports" / "pr_drafts" / ".gitkeep").write_text("", encoding="utf-8")
            # 存在しない相対 gitdir ポインタを書き込みます
            (unreachable_repo / ".git").write_text("gitdir: ../missing_parent/.git/worktrees/wt_none\n", encoding="utf-8")
            # 相対パスの到達不能判定が True となることを確認します
            self.assertTrue(_is_unreachable_worktree_git_file(unreachable_repo))
            # 存在しない絶対 gitdir ポインタへ書き換えます
            (unreachable_repo / ".git").write_text("gitdir: /nonexistent_host_mount/repo/.git/worktrees/wt_none\n", encoding="utf-8")
            # 絶対パスの到達不能判定も True となることを確認します
            self.assertTrue(_is_unreachable_worktree_git_file(unreachable_repo))
            # exit 128 時にフォールバック成功することを検証します
            with patch(
                "tests.test_autonomous_dev_system.subprocess.run",
                return_value=subprocess.CompletedProcess(args=["git"], returncode=128, stdout="", stderr="fatal"),
            ):
                # 例外なく .gitkeep 確認で通過することを確認します
                _verify_repo_runtime_tracking(unreachable_repo, self)
            # 到達不能 worktree でも exit 128 以外の終了コード（例: 1）は CalledProcessError となることを確認します
            with patch(
                "tests.test_autonomous_dev_system.subprocess.run",
                return_value=subprocess.CompletedProcess(args=["git"], returncode=1, stdout="", stderr="error"),
            ):
                # 例外送出を検証します
                with self.assertRaises(subprocess.CalledProcessError):
                    # 検証ヘルパーを実行します
                    _verify_repo_runtime_tracking(unreachable_repo, self)

            # 4. gitdir: プレフィックスが欠落した破損 .git ファイルは False となり CalledProcessError を送出します
            broken_repo = tmp_root / "broken_repo"
            # 破損リポジトリディレクトリを作成します
            broken_repo.mkdir(parents=True, exist_ok=True)
            # gitdir: を含まない不正文字列を書き込みます
            (broken_repo / ".git").write_text("invalid pointer content\n", encoding="utf-8")
            # 破損ファイルがフォールバック対象外であることを確認します
            self.assertFalse(_is_unreachable_worktree_git_file(broken_repo))
            # exit 128 時に CalledProcessError が送出されることを確認します
            with patch(
                "tests.test_autonomous_dev_system.subprocess.run",
                return_value=subprocess.CompletedProcess(args=["git"], returncode=128, stdout="", stderr="fatal"),
            ):
                # 例外送出を検証します
                with self.assertRaises(subprocess.CalledProcessError):
                    # 検証ヘルパーを実行します
                    _verify_repo_runtime_tracking(broken_repo, self)


# @test TEST-ST-025
# デーモン実行時生成物のGit非汚染化・追跡除外状態・Q-09準拠の総合テストクラスです
class TestRuntimeArtifactsGitNonPollutionSystem(unittest.TestCase):
    # AC-1, AC-2, AC-5: 実リポジトリの除外設定・追跡状態と一時Gitリポジトリでの作業ツリー非汚染を検証します
    def test_runtime_artifacts_excluded_and_git_working_tree_stays_clean(self) -> None:
        # 1. 実リポジトリの .gitignore に必須のランタイム除外ルールが含まれることを検証します
        gitignore_text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
        # 状態ファイル除外ルールを確認します
        self.assertIn("docs/reports/daemon_state.json", gitignore_text)
        # 一時JSON除外ルールを確認します
        self.assertIn("docs/reports/.tmp_*.json", gitignore_text)
        # PRドラフト除外ルールを確認します
        self.assertIn("docs/reports/pr_drafts/*.md", gitignore_text)
        # .gitkeep 保持ルールを確認します
        self.assertIn("!docs/reports/pr_drafts/.gitkeep", gitignore_text)

        # 2. 実リポジトリでランタイム生成物が未追跡であり、.gitkeep のみが追跡されていることを検証します
        _verify_repo_runtime_tracking(REPO_ROOT, self)

        # 3. 本リポジトリの .gitignore を適用した一時Gitリポジトリでデーモン1サイクル実行後の非汚染を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 必要ディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # バックログディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
            # 進行中バックログディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "in_progress").mkdir(parents=True, exist_ok=True)
            # 完了バックログディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
            # PRドラフトディレクトリを作成します
            (tmp_root / "docs" / "reports" / "pr_drafts").mkdir(parents=True, exist_ok=True)

            # 実リポジトリの .gitignore をそのまま複製します
            (tmp_root / ".gitignore").write_text(gitignore_text, encoding="utf-8")
            # 実リポジトリの autonomous_config.json を複製します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 日報・週報テンプレートを複製します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                # テンプレート本文を書き出します
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            # .gitkeep のみを配置し、daemon_state.json と PR_issue_*.md は不在の初期状態にします
            (tmp_root / "docs" / "reports" / "pr_drafts" / ".gitkeep").write_text("", encoding="utf-8")

            # 一時Gitリポジトリを初期化して初期コミットを作成します
            subprocess.run(["git", "init"], cwd=str(tmp_root), check=True, capture_output=True)
            # Gitユーザー名を設定します
            subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(tmp_root), check=True, capture_output=True)
            # Gitメールアドレスを設定します
            subprocess.run(
                ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
                cwd=str(tmp_root),
                check=True,
                capture_output=True,
            )
            # 初期ファイルをステージングします
            subprocess.run(["git", "add", "."], cwd=str(tmp_root), check=True, capture_output=True)
            # 初期コミットを作成します
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(tmp_root), check=True, capture_output=True)

            # 状態ファイル出力先を定義します
            state_json = tmp_root / "docs" / "reports" / "daemon_state.json"
            # HC-77-04案A準拠でテスト側から明示モック実測値を供給します
            import autonomous_daemon as _ad_mod
            # 明示注入ヘルパーをインポートします
            from _handoff_test_support import explicit_simulated_split_metrics
            # 非定刻の疑似JST時刻（10:00）を指定して1サイクル実行します
            with explicit_simulated_split_metrics(_ad_mod, total_tests=3, passed=True):
                # 1サイクル実行します
                summary = run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=[{"number": 40, "title": "fix: runtime cleanup", "state": "open", "labels": ["bug"], "blocked_by": []}],
                    state_json_path=state_json,
                    max_iterations=1,
                    now_jst_provider=lambda _idx: datetime(2026, 12, 5, 10, 0, tzinfo=JST),
                    fetch_github_issues=False,
                    allow_builtin_fallback=True,
                    verbose=False,
                )
            # 1サイクルが正常完了したことを確認します
            self.assertEqual(summary["completed_issues"], [40])
            # ローカルへ daemon_state.json が生成されていることを確認します
            self.assertTrue(state_json.is_file())
            # ローカルへ PR_issue_40_*.md が生成されていることを確認します
            pr_files = list((tmp_root / "docs" / "reports" / "pr_drafts").glob("PR_issue_40_*.md"))
            # PRドラフトファイルが1件生成されたことを確認します
            self.assertEqual(len(pr_files), 1)
            # 原子的書き込み一時ファイルも除外対象であることを検証するため一時ファイルを配置します
            (tmp_root / "docs" / "reports" / ".tmp_atomic_probe.json").write_text("{}\n", encoding="utf-8")

            # git status --porcelain を実行してランタイム生成物が1件も含まれないことを検証します
            st_proc = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(tmp_root),
                capture_output=True,
                text=True,
                check=True,
            )
            # ステータス出力テキストを取得します
            status_text = st_proc.stdout
            # daemon_state.json が作業ツリー差分に現れないことを確認します
            self.assertNotIn("daemon_state.json", status_text)
            # .tmp_*.json が作業ツリー差分に現れないことを確認します
            self.assertNotIn(".tmp_", status_text)
            # PR_issue_*.md が作業ツリー差分に現れないことを確認します
            self.assertNotIn("PR_issue_", status_text)

        # 4. Q-09 セキュリティチェック（ホスト絶対パスおよびハングル文字混入ゼロ）を実行します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 変更対象の関連ファイルを順次検査します
        for rel_path in (".gitignore", "scripts/autonomous_daemon.py", "scripts/autonomous_dev_loop.py"):
            # ファイル内容をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パスパターンが含まれないことを確認します
            self.assertIsNone(
                re.search("(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+)", content),
                f"Host path found in {rel_path}",
            )
            # ハングル文字が含まれないことを確認します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# @test TEST-UT-018
# 日報・週報指示スキャンのテンプレート例示およびプレースホルダ除外の単体テストクラスです
class TestDailyReportPlaceholderExclusionUnit(unittest.TestCase):
    # AC-1: テンプレート引用行・HTMLコメント・コードブロックおよび未記入生成レポートで誤検出0件となることを検証します
    def test_template_quotes_and_unfilled_reports_emit_no_directives(self) -> None:
        # 日報テンプレート21行目の引用説明文とHTMLコメントを含む入力本文を構築します
        daily_tpl_text = (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8")
        # 週報テンプレート44行目の引用説明文（[APPROVE: ASM-001]例示含む）を含む入力本文を構築します
        weekly_tpl_text = (REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md").read_text(encoding="utf-8")
        # 複数行HTMLコメントおよびフェンスコードブロック例示を含む本文を構築します
        multiline_sample = """
<!--
  複数行説明コメント内の例示:
  [APPROVE: ASM-111] [REJECT: PBI-111] [PRIORITY: #99]
-->
```markdown
[APPROVE: ASM-222] [REJECT: PBI-222] [PRIORITY: #88]
```
<!-- 閉じタグ欠落コメント行 [APPROVE: ASM-333]
> 引用行内の例示: `[APPROVE: ASM-001]`, `[REJECT: PBI-xxx]`, `[PRIORITY: #xx]`
- **メンテナー指示:** 【未記入】
"""
        # 日報テンプレート本文で指示スキャンを実行します
        daily_state = apply_maintainer_feedback(daily_tpl_text, {})
        # 承認済みIDが空配列であることを確認します
        self.assertEqual(daily_state["approved_ids"], [])
        # 差し戻しIDが空配列であることを確認します
        self.assertEqual(daily_state["rejected_ids"], [])
        # 優先順序が空配列であることを確認します
        self.assertEqual(daily_state["priority_order"], [])

        # 週報テンプレート本文で指示スキャンを実行します
        weekly_state = apply_maintainer_feedback(weekly_tpl_text, {})
        # 承認済みIDが空配列であることを確認します
        self.assertEqual(weekly_state["approved_ids"], [])
        # 差し戻しIDが空配列であることを確認します
        self.assertEqual(weekly_state["rejected_ids"], [])
        # 優先順序が空配列であることを確認します
        self.assertEqual(weekly_state["priority_order"], [])

        # 複数行コメント・コードフェンス・引用行を含むテキストで指示スキャンを実行します
        multi_state = apply_maintainer_feedback(multiline_sample, {})
        # 誤抽出が0件であることを確認します
        self.assertEqual(multi_state["approved_ids"], [])
        # 差し戻しIDが空配列であることを確認します
        self.assertEqual(multi_state["rejected_ids"], [])
        # 優先順序が空配列であることを確認します
        self.assertEqual(multi_state["priority_order"], [])

        # 一時リポジトリで生成した未記入の日報・週報を scan_and_apply_daily_feedbacks で走査します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # 日報・週報テンプレートを一時環境へ複製します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                # テンプレート本文を書き出します
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            # 水曜16:00枠で日報および週報を生成します
            generate_daily_and_weekly_reports(repo_root=tmp_root, target_date="2026-12-02", time_jst="16:00", report_mode="both")
            # デーモンの定期スキャン関数を実行します
            scanned = scan_and_apply_daily_feedbacks(tmp_root, {})
            # 承認済みIDが空配列であることを確認します
            self.assertEqual(scanned["approved_ids"], [])
            # 差し戻しIDが空配列であることを確認します
            self.assertEqual(scanned["rejected_ids"], [])
            # 優先順序が空配列であることを確認します
            self.assertEqual(scanned["priority_order"], [])

    # AC-2: プレースホルダやインラインコード例示と実指示が混在する場合に実指示のみが反映されることを検証します
    def test_mixed_placeholders_inline_code_and_real_directives(self) -> None:
        # 引用行・プレースホルダ・インラインコード・実指示・GUI返答行が混在するテキストを構築します
        mixed_text = """
> 引用案内: `[APPROVE: ASM-xxx]`, `[REJECT: PBI-xxx]`, `[PRIORITY: #99]`
非引用行での未置換プレースホルダ: [APPROVE: ASM-xxx, issue-XXX, ASM-NNN] [REJECT: PBI-xxx]
インラインコード内の例示: `[APPROVE: PBI-999]` と `[REJECT: PBI-888]`
- **メンテナー指示:** [APPROVE: ASM-001, PBI-019] [REJECT: PBI-020] [PRIORITY: #22, #15]
- **[2026-12-06 09:00 JST | GUI返答 (ROLE-MAINTAINER)]:** [APPROVE: ASM-002]
"""
        # フィードバック解析を実行します
        state = apply_maintainer_feedback(mixed_text, {})
        # 実指示の具体IDのみが承認済みへ反映されることを確認します
        self.assertEqual(state["approved_ids"], ["ASM-001", "ASM-002", "PBI-019"])
        # 実指示の具体IDのみが差し戻しへ反映されることを確認します
        self.assertEqual(state["rejected_ids"], ["PBI-020"])
        # 実指示の優先順序のみが反映されることを確認します
        self.assertEqual(state["priority_order"], [22, 15])


# @test TEST-ST-026
# 実リポジトリ旧サンプル日報の誤検出解消およびQ-09衛生検証の総合テストクラスです
class TestRealRepoDailyReportScanAndHygieneSystem(unittest.TestCase):
    # AC-1 & AC-3: 実リポジトリの日報・週報に対する誤検出0件およびacknowledged判定を検証します
    def test_real_repo_reports_scan_and_q09_hygiene(self) -> None:
        # 実リポジトリの docs/reports 配下を scan_and_apply_daily_feedbacks で走査します
        scanned = scan_and_apply_daily_feedbacks(REPO_ROOT, {})
        # 誤検出の承認済みIDが0件であることを確認します
        self.assertEqual(scanned["approved_ids"], [])
        # 誤検出の差し戻しIDが0件であることを確認します
        self.assertEqual(scanned["rejected_ids"], [])
        # 誤検出の優先順序が0件であることを確認します
        self.assertEqual(scanned["priority_order"], [])

        # 旧サンプル日報3件すべてが escalation_count=0 かつ acknowledged となることを検証します
        for slot_name in ("morning", "midday", "evening"):
            # サンプル日報ファイルパスを構築します
            sample_path = REPO_ROOT / "docs" / "reports" / "daily" / f"2026-11-07_{slot_name}.md"
            # サンプル日報が存在することを確認します
            self.assertTrue(sample_path.is_file())
            # レポート解析を実行します
            parsed = _parse_report_file(sample_path, REPO_ROOT, "daily", {})
            # エスカレーション件数が0件であることを確認します
            self.assertEqual(parsed["escalation_count"], 0)
            # 返答状態が acknowledged であることを確認します
            self.assertEqual(parsed["reply_status"], "acknowledged")

        # 週報サンプルファイルパスを構築します
        weekly_sample = REPO_ROOT / "docs" / "reports" / "weekly" / "2026-W46_weekly_report.md"
        # 週報サンプルが存在することを確認します
        self.assertTrue(weekly_sample.is_file())
        # 週報解析を実行します
        parsed_weekly = _parse_report_file(weekly_sample, REPO_ROOT, "weekly", {})
        # エスカレーション件数が0件であることを確認します
        self.assertEqual(parsed_weekly["escalation_count"], 0)
        # 返答状態が acknowledged であることを確認します
        self.assertEqual(parsed_weekly["reply_status"], "acknowledged")

        # Q-09セキュリティ検査（ホスト絶対パスおよびハングル文字混入ゼロ）を実行します
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 変更対象スクリプト2ファイルを検査します
        for rel_path in ("scripts/autonomous_dev_loop.py", "scripts/autonomous_gui_server.py"):
            # ファイル内容をUTF-8で読み込みます
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パスパターンが含まれないことを確認します
            self.assertIsNone(
                re.search("(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+)", content),
                f"Host path found in {rel_path}",
            )
            # ハングル文字が含まれないことを確認します
            self.assertIsNone(hangul_re.search(content), f"Hangul found in {rel_path}")


# @test TEST-UT-020
# モデル・思考レベルカタログ検証・CLI引数展開・デーモン伝播の単体テストクラスです
class TestModelAndThinkingCatalogAndCliPropagationUnit(unittest.TestCase):
    # カタログ同期、ホワイトリスト・危険文字検証、およびCLIフラグ展開を検証します
    def test_catalog_sync_whitelist_validation_and_flag_expansion(self) -> None:
        # 1. 実リポジトリのJSON定義とget_default_agent_providers()が全プロバイダのモデルカタログを含め一致することを確認します
        cfg_data = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # JSON内のプロバイダ辞書を取得します
        json_providers = cfg_data["daemon"]["agent_providers"]
        # Python側組み込みプロバイダ辞書と比較します
        self.assertEqual(json_providers, get_default_agent_providers())
        # カタログ関数が全9プロバイダを返すことを確認します
        catalog = get_provider_model_catalog(REPO_ROOT)
        # 9つの標準プロバイダが含まれることを確認します
        self.assertEqual(
            set(catalog.keys()),
            {"antigravity", "hermes", "pi", "mistral-vibe", "llama-server", "claude-code", "github-copilot", "local-llm", "custom"},
        )

        # 2. 正常なモデル・思考レベルの組み合わせが検証を通過することを検証します
        self.assertEqual(
            validate_provider_model_and_thinking(REPO_ROOT, "antigravity", "gemini-4-neon", "medium"),
            ("gemini-4-neon", "medium"),
        )
        # オーケストレーター名を含むモデルも通過することを確認します
        self.assertEqual(
            validate_provider_model_and_thinking(REPO_ROOT, "antigravity", "Orchestrator (Gemini 4 Carbon)", "high"),
            ("Orchestrator (Gemini 4 Carbon)", "high"),
        )
        # Claude Codeのxhighおよびlocal-llm空思考レベルの正規化を確認します
        self.assertEqual(
            validate_provider_model_and_thinking(REPO_ROOT, "claude-code", "opus", "xhigh"),
            ("opus", "xhigh"),
        )
        # local-llmの空文字思考レベルがdefaultへ正規化されることを確認します
        self.assertEqual(
            validate_provider_model_and_thinking(REPO_ROOT, "local-llm", "qwen2.5-coder", ""),
            ("qwen2.5-coder", "default"),
        )

        # 3. 不正モデル、非対応思考レベル、およびシェルメタ文字がERR-VAL-006で拒否されることを検証します
        bad_cases = [
            ("antigravity", "unknown-model", "default"),
            ("github-copilot", "gpt-5", "high"),
            ("antigravity", "gemini-4-hydrogen", "xhigh"),
            ("antigravity", "'; rm -rf /", "default"),
            ("claude-code", "$(whoami)", "low"),
            ("custom", "", "low;cat"),
            ("unknown-provider", "", "default"),
        ]
        # 各不正入力でValueError送出を確認します
        for prov, mod_val, think_val in bad_cases:
            # ERR-VAL-006が送出されることを検証します
            with self.assertRaises(ValueError) as ctx:
                # 検証関数を実行します
                validate_provider_model_and_thinking(REPO_ROOT, prov, mod_val, think_val)
            # エラーコードが含まれることを確認します
            self.assertIn("ERR-VAL-006", str(ctx.exception))

        # 4. build_worker_cli_model_argsのフラグ生成と余分な空白ゼロを検証します
        default_args = build_worker_cli_model_args(REPO_ROOT, "antigravity", "", "default")
        # 既定値時はモデル・思考フラグとも空文字列であることを確認します
        self.assertEqual(default_args["model_args"], "")
        self.assertEqual(default_args["thinking_args"], "")
        # 指定あり時は先頭スペース付きで--modelおよび--effortが展開されることを確認します
        neon_args = build_worker_cli_model_args(REPO_ROOT, "antigravity", "gemini-4-neon", "medium")
        self.assertEqual(neon_args["model_args"], ' --model "gemini-4-neon"')
        self.assertEqual(neon_args["thinking_args"], ' --effort "medium"')
        # github-copilotはモデル指定のみ生成し思考フラグが空であることを確認します
        copilot_args = build_worker_cli_model_args(REPO_ROOT, "github-copilot", "gpt-5", "default")
        self.assertEqual(copilot_args["model_args"], ' --model "gpt-5"')
        self.assertEqual(copilot_args["thinking_args"], "")
        # local-llmは位置引数用モデル名を返すことを確認します
        local_args = build_worker_cli_model_args(REPO_ROOT, "local-llm", "qwen2.5-coder", "default")
        self.assertEqual(local_args["local_model_name"], "qwen2.5-coder")

    # execute_stateless_worker_stage・デーモンサイクル・CLI引数の伝播を検証します
    def test_worker_stage_daemon_cycle_and_cli_model_propagation(self) -> None:
        # 実行されたコマンド文字列と環境変数を記録するリストです
        captured_calls = []

        # subprocess.runを代替するモック関数です
        def _fake_run(cmd, **kwargs):
            # 呼び出し履歴へコマンドとモデル環境変数を保存します
            captured_calls.append(
                {
                    "cmd": cmd,
                    "env_model": kwargs["env"].get("AUTONOMOUS_MODEL_NAME"),
                    "env_thinking": kwargs["env"].get("AUTONOMOUS_THINKING_LEVEL"),
                }
            )
            # 成功終了オブジェクトを生成して返却します
            res_obj = unittest.mock.MagicMock()
            # 終了コード0を設定します
            res_obj.returncode = 0
            # 標準出力バイト列を設定します
            res_obj.stdout = b"ok"
            # 標準エラーバイト列を設定します
            res_obj.stderr = b""
            # 返却します
            return res_obj

        # テスト対象Issueメタデータを準備します（実リポジトリPBIと衝突しない番号を指定します）
        sample_issue = {"issue_number": 937, "title": "model and thinking selection"}
        # CLIバイナリ検出関数モックを定義します
        fake_which = lambda name: f"/usr/local/bin/{name}"

        # subprocess.runを差し替え、一時ディレクトリへ隔離してワーカーコマンド展開を検証します
        with tempfile.TemporaryDirectory() as worker_tmp_dir, patch("autonomous_daemon.subprocess.run", side_effect=_fake_run):
            # ワーカーコマンド展開用の一時リポジトリルートを作成します（実環境生ログ汚染を防止）
            worker_tmp_root = Path(worker_tmp_dir)
            # 1. antigravity + gemini-4-carbon + high 指定時に両フラグと環境変数が設定されることを確認します
            execute_stateless_worker_stage(
                stage_name="stage_b",
                issue_info=sample_issue,
                repo_root=worker_tmp_root,
                agent_role="ROLE-DEV",
                pbi_id="PBI-937",
                agent_provider="antigravity",
                model_name="gemini-4-carbon",
                thinking_level="high",
                allow_builtin_fallback=False,
                which_fn=fake_which,
            )
            # 2. antigravity既定時は不要フラグと余分連続空白が出ないことを確認します
            execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info=sample_issue,
                repo_root=worker_tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-937",
                agent_provider="antigravity",
                model_name="",
                thinking_level="default",
                allow_builtin_fallback=False,
                which_fn=fake_which,
            )
            # 3. local-llm + qwen2.5-coder 指定時に run qwen2.5-coder が展開されることを確認します
            execute_stateless_worker_stage(
                stage_name="stage_a",
                issue_info=sample_issue,
                repo_root=worker_tmp_root,
                agent_role="ROLE-PM",
                pbi_id="PBI-937",
                agent_provider="local-llm",
                model_name="qwen2.5-coder",
                thinking_level="default",
                allow_builtin_fallback=False,
                which_fn=fake_which,
            )

        # 1件目の展開コマンドと環境変数を検証します
        self.assertIn('--model "gemini-4-carbon" --effort "high"', captured_calls[0]["cmd"])
        self.assertEqual(captured_calls[0]["env_model"], "gemini-4-carbon")
        self.assertEqual(captured_calls[0]["env_thinking"], "high")
        # 2件目の既定展開に余分スペース・フラグが含まれないことを確認します
        self.assertNotIn("--model", captured_calls[1]["cmd"])
        self.assertNotIn("--effort", captured_calls[1]["cmd"])
        self.assertIn('agy" --dangerously-skip-permissions', captured_calls[1]["cmd"])
        # 3件目のローカルLLMモデル展開を確認します
        self.assertIn('run qwen2.5-coder ', captured_calls[2]["cmd"])

        # 4. デーモン1サイクルおよびCLIエントリポイントでのテレメトリ記録・不正値遮断を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを作成します
            tmp_root = Path(tmp_dir)
            # 最小テンプレートとディレクトリを作成します
            (tmp_root / "docs" / "backlog" / "todo").mkdir(parents=True, exist_ok=True)
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # レポートおよびPR生成用テンプレートを実リポジトリから複製します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md", "tpl_99_pr_template.md"):
                # テンプレートファイルが存在すれば一時ワークスペースへコピーします
                if (REPO_ROOT / "docs" / "templates" / tpl_name).is_file():
                    # UTF-8で複製します
                    (tmp_root / "docs" / "templates" / tpl_name).write_text(
                        (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                        encoding="utf-8",
                    )
            # 状態JSON保存先パスを決定します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # チェックポイント途中のセッションを捕捉するリストです
            seen_sessions = []

            # 工程実行に合わせて状態を検査するワーカーランナーです
            def _inspecting_runner(stage_name, issue_info, r_root, role, pbi_p):
                # ディスク上のチェックポイント状態を読み取ります
                if state_path.is_file():
                    # JSON読み込みを行います
                    snap = json.loads(state_path.read_text(encoding="utf-8"))
                    # active_sessionsを複製記録します
                    seen_sessions.extend(snap.get("active_sessions", []))
                # 擬似Stage A PBIを作成します
                target_pbi = r_root / "docs" / "backlog" / "todo" / "PBI-037_test.md"
                # Stage A時のみ最小PBIファイルを生成します
                if stage_name == "stage_a" and not target_pbi.is_file():
                    # 有効PBI本文を書き込みます
                    target_pbi.write_text(
                        "---\npbi_id: \"PBI-037\"\ntitle: \"test\"\ntype: \"feature\"\nstatus: \"todo\"\npriority: \"high\"\nrelated_issue_numbers: [37]\n---\n\n# [PBI-037] test\n\n> 関連 GitHub Issue: [#37](https://github.com/N-Y-Public/marp-slide-mcp/issues/37)\n\n## 0. 解説\n### 背景\n確認用の計画を作成する。\n\n### 作業内容\n対象設定の反映動作を確認する。\n\n### 未対応時の影響・実害\n設定の不整合が残るおそれがある。\n\n### 実施による効果\n安定した設定反映を確認できる。\n\n## 1. ユーザーストーリー / 背景 (Why & Who)\n- UI\n\n## 2. スコープと仕様概要 (What)\n### 2.1 やること (In Scope)\n- a\n### 2.2 やらないこと (Out of Scope)\n- b\n## 3. 受け入れ基準 (Acceptance Criteria)\n- [ ] **AC-1:** Given x, When y, Then z\n\n## 4. 影響範囲・技術的メモ (Impact & Notes)\n- m\n\n## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)\n- log\n",
                        encoding="utf-8",
                    )
                # 正常終了辞書を返却します
                return {"returncode": 0, "pbi_path": str(target_pbi)}

            # デーモンをモデル・思考レベル指定で1サイクル実行します
            cycle_summary = run_master_orchestrator_daemon(
                repo_root=tmp_root,
                issues=[{"number": 37, "title": "test", "labels": ["enhancement"]}],
                state_json_path=state_path,
                max_iterations=1,
                agent_provider="claude-code",
                model_name="sonnet",
                thinking_level="xhigh",
                worker_runner=_inspecting_runner,
                dod_checker=lambda _r, _i: (True, "ok"),
                verbose=False,
            )
            # worker_historyにモデル名と思考レベルが記録されたことを確認します
            hist_entries = cycle_summary["state"]["worker_history"]
            # 全履歴がclaude-code / sonnet / xhighを記録していることを確認します
            self.assertGreaterEqual(len(hist_entries), 3)
            self.assertEqual(hist_entries[0]["agent_provider"], "claude-code")
            self.assertEqual(hist_entries[0]["model_name"], "sonnet")
            self.assertEqual(hist_entries[0]["thinking_level"], "xhigh")
            # active_sessionsチェックポイントにもthinking_levelが含まれたことを確認します
            self.assertTrue(any(s.get("thinking_level") == "xhigh" and s.get("model_name") == "sonnet" for s in seen_sessions))

            # CLI main() に未許可モデルを渡した場合は終了コード2で拒否されることを確認します
            err_buf = io.StringIO()
            # stderrを差し替えてCLIを実行します
            with contextlib.redirect_stderr(err_buf):
                # 不正モデルでmain()を実行します
                rc = autonomous_daemon_main(
                    [
                        "--repo-root",
                        str(tmp_root),
                        "--once",
                        "--no-github-fetch",
                        "--agent-provider",
                        "antigravity",
                        "--model-name",
                        "forbidden-model",
                        "--quiet",
                    ]
                )
            # 終了コード2とERR-VAL-006メッセージを確認します
            self.assertEqual(rc, 2)
            self.assertIn("ERR-VAL-006", err_buf.getvalue())


# @test TEST-UT-022
# 共通設定パス安全解決のクロスプラットフォーム堅牢化、generate_reports、および相対repo_root正規化比較の単体テストクラスです
class TestSafePathResolutionAndRelativeRepoRootUnit(unittest.TestCase):
    # AC-3, AC-5: resolve_configured_repo_path の再エクスポート互換・各種不正パス遮断を検証します
    def test_resolve_configured_repo_path_cross_platform_and_symlink_guards(self) -> None:
        # 循環インポート回避のため sandbox_monitor と autonomous_daemon の双方から同一関数が参照できることを確認します
        from sandbox_monitor import resolve_configured_repo_path as monitor_resolver
        # 同一オブジェクトであることを確認します
        self.assertIs(resolve_configured_repo_path, monitor_resolver)

        # 一時リポジトリを作成して境界検査を実施します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 正規化済みリポジトリルートを取得します
            tmp_root = Path(tmp_dir).resolve()
            # 不正入力パターン一覧を構築します（Windowsドライブ表記は文字列連結で静的パス検出を回避します）
            invalid_inputs = [
                # NUL文字混入です
                "docs/reports/daem\x00on.json",
                # POSIX絶対パスです
                "/tmp/outside_state.json",
                # Windowsドライブ絶対パス（バックスラッシュ）です
                "C:" + "\\outside\\state.json",
                # Windowsドライブ絶対パス（スラッシュ）です
                "D:" + "/outside/state.json",
                # Windowsドライブ相対パス表記です
                "C:relative_escape.json",
                # Windows UNCパスです
                "\\\\server\\share\\state.json",
                # 親ディレクトリ脱出パスです
                "../outside_state.json",
                # バックスラッシュ親ディレクトリ脱出パスです
                "..\\outside_state.json",
            ]
            # すべての不正パターンが ERR-VAL-006 付きの ValueError で遮断されることを確認します
            for bad_val in invalid_inputs:
                # 例外送出を検証します
                with self.assertRaises(ValueError) as ctx:
                    # 不正パスを投入します
                    resolve_configured_repo_path(tmp_root, bad_val, "docs/reports/daemon_state.json")
                # エラーコード ERR-VAL-006 が含まれることを確認します
                self.assertIn("ERR-VAL-006", str(ctx.exception))
                # ホストの一時ディレクトリ実パスがエラーメッセージへ露出していないことを確認します
                self.assertNotIn(str(tmp_root), str(ctx.exception))

            # リポジトリ外を指すシンボリックリンク脱出も遮断されることを検証します
            outside_file = tmp_root.parent / "outside_symlink_target.json"
            # 外部ダミーファイルを作成します
            outside_file.write_text("{}", encoding="utf-8")
            # シンボリックリンク作成を試行します
            symlink_path = tmp_root / "escape_link.json"
            # 環境でシンボリックリンクが許可されている場合のみ検証します
            try:
                # 外部ファイルを指すシンボリックリンクを作成します
                os.symlink(str(outside_file), str(symlink_path))
                # シンボリックリンク経由のリポジトリ外脱出が拒否されることを確認します
                with self.assertRaises(ValueError) as sym_ctx:
                    # シンボリックリンク相対パスを投入します
                    resolve_configured_repo_path(tmp_root, "escape_link.json", "docs/reports/daemon_state.json")
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(sym_ctx.exception))
            except OSError:
                # シンボリックリンク未許可環境ではスキップします
                pass
            finally:
                # 外部ダミーファイルを後片付けします
                if outside_file.exists():
                    # ファイルを削除します
                    outside_file.unlink(missing_ok=True)

    # AC-3: generate_daily_and_weekly_reports の全4設定パス境界検証および相対repo_root時POSIX返却を検証します
    def test_generate_reports_path_guard_and_relative_repo_root(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを正規化します
            tmp_root = Path(tmp_dir).resolve()
            # 必要ディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # テンプレートディレクトリを作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # テンプレートファイルを複製します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                # テンプレート本文を書き出します
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            # 正常設定でカスタム出力先と相対 repo_root の動作を検証します
            base_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # 日報・週報の出力先をカスタム相対パスへ変更します
            base_cfg["daily_report"]["output_dir"] = "docs/custom_reports/d_out"
            # 週報出力先をカスタム相対パスへ変更します
            base_cfg["weekly_report"]["output_dir"] = "docs/custom_reports/w_out"
            # 設定ファイルを書き出します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(base_cfg, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # 元のカレントディレクトリを退避します
            orig_cwd = os.getcwd()
            # 親ディレクトリへ移動して相対パス Path(tmp_root.name) で呼び出します
            try:
                # 作業ディレクトリを一時ルートの親へ変更します
                os.chdir(str(tmp_root.parent))
                # 相対パスオブジェクトを生成します
                rel_root = Path(tmp_root.name)
                # 水曜16:00を指定して日報と週報の双方を生成します
                res = generate_daily_and_weekly_reports(
                    repo_root=rel_root,
                    target_date="2026-12-09",
                    time_jst="16:00",
                    report_mode="both",
                )
            finally:
                # カレントディレクトリを元に戻します
                os.chdir(orig_cwd)
            # 日報・週報双方が生成されたことを確認します
            self.assertTrue(res["daily_emitted"])
            self.assertTrue(res["weekly_emitted"])
            # 返却パスがカスタム出力先基準のPOSIX相対パスであることを確認します
            self.assertEqual(
                res["generated_files"],
                [
                    "docs/custom_reports/d_out/2026-12-09_evening.md",
                    "docs/custom_reports/w_out/2026-W50_weekly_report.md",
                ],
            )
            # 実ファイルが生成されていることを確認します
            for gen_rel in res["generated_files"]:
                # 実在確認を行います
                self.assertTrue((tmp_root / gen_rel).is_file())

            # 全4設定項目（daily/weekly の template_path/output_dir）へ脱出・絶対パスを設定して遮断されることを検証します
            escape_cases = [
                ("daily_report", "template_path", "../outside_tpl.md"),
                ("daily_report", "output_dir", "../outside_daily_out"),
                ("weekly_report", "template_path", "/tmp/outside_weekly_tpl.md"),
                ("weekly_report", "output_dir", "../outside_weekly_out"),
            ]
            # 各異常パターンを順次検証します
            for section, key, bad_path in escape_cases:
                # 設定辞書を複製します
                bad_cfg = json.loads(json.dumps(base_cfg))
                # 対象キーへ不正パスを設定します
                bad_cfg[section][key] = bad_path
                # 設定ファイルを上書きします
                (tmp_root / "scripts" / "autonomous_config.json").write_text(
                    json.dumps(bad_cfg, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
                # ValueError [ERR-VAL-006] で遮断されることを確認します
                with self.assertRaises(ValueError) as err_ctx:
                    # レポート生成を試行します
                    generate_daily_and_weekly_reports(
                        repo_root=tmp_root,
                        target_date="2026-12-09",
                        time_jst="16:00",
                        report_mode="both",
                    )
                # エラーコードを確認します
                self.assertIn("ERR-VAL-006", str(err_ctx.exception))
            # 親ディレクトリへ外部ディレクトリが作成されていないことを確認します
            self.assertFalse((tmp_root.parent / "outside_daily_out").exists())
            self.assertFalse((tmp_root.parent / "outside_weekly_out").exists())

    # AC-5: execute_master_daemon_cycle へ相対 repo_root を渡した場合の is_relative_to / relative_to 正規化を検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_execute_master_daemon_cycle_with_relative_repo_root(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 正規化済みリポジトリルートを取得します
            tmp_root = Path(tmp_dir).resolve()
            # 必要ディレクトリを作成します
            for rel_d in (
                "scripts",
                "docs/templates",
                "docs/backlog/todo",
                "docs/backlog/in_progress",
                "docs/backlog/done",
                "docs/reports/pr_drafts",
            ):
                # ディレクトリを作成します
                (tmp_root / rel_d).mkdir(parents=True, exist_ok=True)
            # 設定ファイルとテンプレートを複製します（非スタック系テスト向けにcurrent_branch）
            cfg_2972 = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            cfg_2972["daemon"]["branch_strategy"] = "local_stacked"
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg_2972, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # テンプレートファイルを複製します
            for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md"):
                # テンプレート本文を書き出します
                (tmp_root / "docs" / "templates" / tpl_name).write_text(
                    (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
            if str(REPO_ROOT / "tests") not in sys.path:
                sys.path.insert(0, str(REPO_ROOT / "tests"))
            from _handoff_test_support import ensure_test_git_repo, sample_build_metrics, sample_dod_command_results
            ensure_test_git_repo(tmp_root)
            # 絶対パスでPBIを返し、かつ done/ へも配置するモックワーカーランナーを定義します
            def _abs_path_worker(stage: str, cmd: str, cwd: Path, timeout_sec: int, env_vars: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
                # Stage A時は絶対パスを返すPBIを作成します
                if stage == "stage_a":
                    # todo配下へPBIを作成します
                    pbi_f = tmp_root / "docs" / "backlog" / "todo" / "PBI-046_rel_root_probe.md"
                    # 最小有効PBI内容を書き出します
                    pbi_f.write_text(
                        "---\npbi_id: \"PBI-046\"\ntitle: \"probe\"\ntype: \"bugfix\"\nstatus: \"todo\"\n"
                        "priority: \"high\"\nrelated_issue_numbers: [46]\nrelated_req_ids: []\nrelated_mod_ids: []\nrelated_test_ids: []\n---\n\n"
                        "# [PBI-046] probe\n\n> 関連 GitHub Issue: [#46 - probe](https://github.com/N-Y-Public/marp-slide-mcp/issues/46)\n\n"
                        "## 0. 解説\n### 背景\n確認用の計画を作成する。\n\n### 作業内容\n相対経路の基準合わせを確認する。\n\n### 未対応時の影響・実害\n比較結果がずれるおそれがある。\n\n### 実施による効果\n一貫した経路判定を確認できる。\n\n"
                        "## 1. ユーザーストーリー / 背景 (Why & Who)\n- ok\n\n## 2. スコープと仕様概要 (What)\n### 2.1 やること (In Scope)\n- ok\n\n"
                        "### 2.2 やらないこと (Out of Scope)\n- ok\n\n## 3. 受け入れ基準 (Acceptance Criteria)\n"
                        "- [ ] **AC-1:** Given A, When B, Then C\n\n## 4. 影響範囲・技術的メモ (Impact & Notes)\n- ok\n\n"
                        "## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)\n- ok\n",
                        encoding="utf-8",
                    )
                    # 解決済み絶対パスを文字列で返却します（相対repo_rootと異なる形式でも安全に正規化比較されることを検証）
                    return {"returncode": 0, "pbi_path": str(pbi_f)}
                # Stage B / split最終工程時は in_progress/testing かつ AC完了へ更新して審査待ちを模擬します
                if stage in ("stage_b", "stage_b6_rtm"):
                    # todoからin_progressへ移動します
                    src_pbi = tmp_root / "docs" / "backlog" / "todo" / "PBI-046_rel_root_probe.md"
                    # in_progress先パスです
                    dst_pbi = tmp_root / "docs" / "backlog" / "in_progress" / "PBI-046_rel_root_probe.md"
                    # 移動元が存在する場合のみ書き換えます
                    if src_pbi.is_file():
                        # 移動先へ審査待ち状態で保存します
                        dst_pbi.write_text(
                            src_pbi.read_text(encoding="utf-8")
                            .replace('status: "todo"', 'status: "testing"')
                            .replace("- [ ] **AC-1:**", "- [x] **AC-1:**"),
                            encoding="utf-8",
                        )
                        # 元ファイルを削除します
                        src_pbi.unlink()
                    # 正常終了を返却します
                    return {"returncode": 0, "pbi_path": str(dst_pbi)}
                # review_gate等は空成功返却とします（B4-Impl時はビルド実測メトリクスを返却）
                if stage == "stage_b4_impl":
                    return {"returncode": 0, "build_metrics": sample_build_metrics(0, 0)}
                return {"returncode": 0}

            # 親ディレクトリへ移動して相対 Path(tmp_root.name) で 1 サイクル実行します
            orig_cwd = os.getcwd()
            # 標準出力ログをキャプチャしてホスト絶対パス非露出も併せて検証します
            out_buf = io.StringIO()
            # 相対repo_rootでデーモンサイクルを実行します
            try:
                # カレントディレクトリを親へ変更します
                os.chdir(str(tmp_root.parent))
                # 相対repo_rootを作成します
                rel_root = Path(tmp_root.name)
                # 標準エラー出力ログをキャプチャしながら実行します
                with contextlib.redirect_stderr(out_buf):
                    # 1サイクルを実行します
                    cycle_res = execute_master_daemon_cycle(
                        repo_root=rel_root,
                        issues=[{"number": 46, "title": "fix: relative root", "state": "open", "labels": ["bug"], "blocked_by": []}],
                        state={},
                        now_jst=datetime(2026, 12, 9, 10, 0, tzinfo=JST),
                        worker_runner=_abs_path_worker,
                        b5_test_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                        dod_checker=lambda _r, _i: (True, "ok", sample_dod_command_results(total_tests=5, passed=True)),
                        verbose=True,
                        state_json_path=rel_root / "docs" / "reports" / "daemon_state.json",
                    )
            finally:
                # カレントディレクトリを元に戻します
                os.chdir(orig_cwd)

            # Issue #46 が完了扱いになっていることを確認します
            self.assertIn(46, cycle_res["state"]["completed_issues"])
            # PRドラフト相対パスが生成されたことを確認します
            self.assertIn("docs/reports/pr_drafts/PR_issue_46_PBI-046.md", cycle_res["state"]["generated_prs"])
            # PRドラフト本文にdone/配下のPOSIX相対パスが含まれ、ホスト一時ルート絶対パスが含まれないことを確認します
            pr_text = (tmp_root / "docs" / "reports" / "pr_drafts" / "PR_issue_46_PBI-046.md").read_text(encoding="utf-8")
            # 相対パス記載を確認します
            self.assertIn("docs/backlog/done/PBI-046_rel_root_probe.md", pr_text)
            # ホスト絶対パス非露出を確認します
            self.assertNotIn(str(tmp_root), pr_text)
            # コンソールログにもPBIの相対パスが出力され、ホスト一時ルート絶対パスが露出していないことを確認します
            log_text = out_buf.getvalue()
            # 相対パス表記を確認します
            self.assertIn("PBI=docs/backlog/todo/PBI-046_rel_root_probe.md", log_text)
            # ホスト絶対パス非露出を確認します
            self.assertNotIn(str(tmp_root), log_text)


# @test TEST-UT-025
# 共通PID生存確認および孤立セッション自動回収の単体テストクラスです
class TestStaleDaemonSessionRecoveryUnit(unittest.TestCase):
    # AC-1: 共通is_pid_aliveと_REGISTRY.is_pid_aliveの通常判定およびWindows/POSIX分岐検証メソッドです
    def test_is_pid_alive_common_and_platform_branches(self) -> None:
        # 1. 実プロセスの自PIDに対して両関数ともTrueを返すことを確認します
        self.assertTrue(is_pid_alive(os.getpid()))
        # プロセスマネージャー側委譲メソッドもTrueを返すことを確認します
        self.assertTrue(daemon_process_manager._REGISTRY.is_pid_alive(os.getpid()))

        # 2. 不正値・0以下・真偽値に対して両関数ともFalseを返すことを確認します
        for invalid_pid in (0, -1, -999, None, True, False, "not-a-pid"):
            # sandbox_monitor側の判定を確認します
            self.assertFalse(is_pid_alive(invalid_pid))
            # daemon_process_manager側の委譲結果もFalseであることを確認します
            self.assertFalse(daemon_process_manager._REGISTRY.is_pid_alive(invalid_pid))

        # 3. 存在しない十分大きな終了済みPIDに対してFalseを返すことを確認します
        self.assertFalse(is_pid_alive(99999999))
        # プロセスマネージャー側もFalseを返すことを確認します
        self.assertFalse(daemon_process_manager._REGISTRY.is_pid_alive(99999999))

        # 4. POSIX分岐（os.kill正常・PermissionError・ProcessLookupError・OSError）をモック検証します
        with patch("sandbox_monitor.os.name", "posix"):
            # os.killが例外なく完了する場合はTrueを返します
            with patch("sandbox_monitor.os.kill", return_value=None):
                # 生存判定を確認します
                self.assertTrue(is_pid_alive(12345))
            # 別ユーザー権限のPermissionError時は生存中としてTrueを返します
            with patch("sandbox_monitor.os.kill", side_effect=PermissionError()):
                # 生存判定を確認します
                self.assertTrue(is_pid_alive(12345))
            # ProcessLookupError時は不在としてFalseを返します
            with patch("sandbox_monitor.os.kill", side_effect=ProcessLookupError()):
                # 不在判定を確認します
                self.assertFalse(is_pid_alive(12345))
            # その他のOSError時は不在としてFalseを返します
            with patch("sandbox_monitor.os.kill", side_effect=OSError("generic")):
                # 不在判定を確認します
                self.assertFalse(is_pid_alive(12345))

        # 5. Windows分岐（Win32 OpenProcess・GetExitCodeProcess・CloseHandle）をモック検証します
        class _FakeDword:
            # テスト用DWORD値を初期化します
            def __init__(self, value: int = 0) -> None:
                # 値を保持します
                self.value = value

        # kernel32呼び出しを模擬するダミーオブジェクトを構築します
        class _FakeKernel32:
            # ダミー状態を初期化します
            def __init__(self, handle_val: int, exit_ok: bool, exit_code_val: int) -> None:
                # 返却ハンドル値を保持します
                self.handle_val = handle_val
                # GetExitCodeProcess成否を保持します
                self.exit_ok = exit_ok
                # 終了コードを保持します
                self.exit_code_val = exit_code_val
                # CloseHandleされたハンドル一覧を記録します
                self.closed_handles = []

            # OpenProcess模擬メソッドです
            def OpenProcess(self, _access: int, _inherit: bool, _pid: int) -> int:
                # 設定されたハンドル値を返します
                return self.handle_val

            # GetExitCodeProcess模擬メソッドです
            def GetExitCodeProcess(self, _handle: int, ref_obj: Any) -> bool:
                # 参照オブジェクトへ終了コードを設定します
                ref_obj.value = self.exit_code_val
                # 成否フラグを返します
                return self.exit_ok

            # CloseHandle模擬メソッドです
            def CloseHandle(self, handle: int) -> bool:
                # クローズされたハンドルを記録します
                self.closed_handles.append(handle)
                # Trueを返します
                return True

        # STILL_ACTIVE(259)時はTrueとなりCloseHandleが呼ばれることを検証します
        fake_alive_k32 = _FakeKernel32(handle_val=42, exit_ok=True, exit_code_val=259)
        # ダミーctypes名前空間を組み立てます
        fake_ctypes_alive = type(
            "_FakeCtypes",
            (),
            {
                "c_ulong": _FakeDword,
                "byref": staticmethod(lambda obj: obj),
                "windll": type("_W", (), {"kernel32": fake_alive_k32})(),
            },
        )
        # Windows環境としてSTILL_ACTIVEケースを検証します
        with patch("sandbox_monitor.os.name", "nt"), patch("sandbox_monitor.ctypes", fake_ctypes_alive):
            # 生存判定Trueを確認します
            self.assertTrue(is_pid_alive(2001))
            # カーネルハンドルが必ず閉じられたことを確認します
            self.assertEqual(fake_alive_k32.closed_handles, [42])

        # 終了コード0（終了済み）時はFalseとなりCloseHandleが呼ばれることを検証します
        fake_dead_k32 = _FakeKernel32(handle_val=55, exit_ok=True, exit_code_val=0)
        # ダミーctypes名前空間を組み立てます
        fake_ctypes_dead = type(
            "_FakeCtypes",
            (),
            {
                "c_ulong": _FakeDword,
                "byref": staticmethod(lambda obj: obj),
                "windll": type("_W", (), {"kernel32": fake_dead_k32})(),
            },
        )
        # Windows環境として終了済みケースを検証します
        with patch("sandbox_monitor.os.name", "nt"), patch("sandbox_monitor.ctypes", fake_ctypes_dead):
            # 不在判定Falseを確認します
            self.assertFalse(is_pid_alive(2002))
            # カーネルハンドルが必ず閉じられたことを確認します
            self.assertEqual(fake_dead_k32.closed_handles, [55])

        # ハンドル取得失敗(0)時はFalseを返すことを検証します
        fake_null_k32 = _FakeKernel32(handle_val=0, exit_ok=True, exit_code_val=259)
        # ダミーctypes名前空間を組み立てます
        fake_ctypes_null = type(
            "_FakeCtypes",
            (),
            {
                "c_ulong": _FakeDword,
                "byref": staticmethod(lambda obj: obj),
                "windll": type("_W", (), {"kernel32": fake_null_k32})(),
            },
        )
        # Windows環境としてハンドル無効ケースを検証します
        with patch("sandbox_monitor.os.name", "nt"), patch("sandbox_monitor.ctypes", fake_ctypes_null):
            # 不在判定Falseを確認します
            self.assertFalse(is_pid_alive(2003))
            # ハンドル未取得のためCloseHandleされないことを確認します
            self.assertEqual(fake_null_k32.closed_handles, [])

    # AC-3・AC-4・AC-5: 孤立セッション回収・保護・冪等性・同一Issue併存・破損データ安全処理の検証メソッドです
    def test_recover_stale_active_sessions_rules_and_idempotency(self) -> None:
        # 一時ディレクトリを作成して状態ファイル永続化と冪等性を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 状態ファイルパスを準備します
            state_path = Path(tmp_dir) / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 固定テスト時刻を定義します
            fixed_now = datetime(2026, 12, 9, 10, 30, 0, tzinfo=JST)
            # 混在テスト用の状態辞書を構築します
            mixed_state: Dict[str, Any] = {
                "in_progress_issues": [41, 42, 43, 44, 45, 99],
                "active_sessions": [
                    # 死亡PIDのRUNNINGセッション（Issue 41: 解放されるべき対象）
                    {
                        "session_id": "stateless-stage_a-issue-41-ROLE-PM",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 41,
                        "runtime_state": "RUNNING",
                        "pid": 77001,
                    },
                    # 不正PID(None)のRUNNINGセッション（Issue 42: 解放されるべき対象）
                    {
                        "session_id": "stateless-stage_b-issue-42-ROLE-DEV",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 42,
                        "runtime_state": "RUNNING",
                        "pid": None,
                    },
                    # 生存PIDのRUNNINGセッション（Issue 43: 保持されるべき対象）
                    {
                        "session_id": "stateless-stage_b-issue-43-ROLE-DEV",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 43,
                        "runtime_state": "RUNNING",
                        "pid": 88001,
                    },
                    # 同一Issue 44に対する死亡PIDと生存PIDの併存ケース（死亡側のみ除去しIssue 44は保持）
                    {
                        "session_id": "stateless-stage_a-issue-44-dead",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 44,
                        "runtime_state": "RUNNING",
                        "pid": -5,
                    },
                    {
                        "session_id": "stateless-stage_b-issue-44-alive",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 44,
                        "runtime_state": "RUNNING",
                        "pid": 88002,
                    },
                    # QUARANTINED隔離済みセッション（死亡PIDでも保護保持）
                    {
                        "session_id": "stateless-stage_a-issue-45-quarantined",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 45,
                        "runtime_state": "QUARANTINED",
                        "quarantined": True,
                        "pid": 77002,
                    },
                    # IDLE状態セッション（死亡PIDでも保護保持）
                    {
                        "session_id": "stateless-idle-issue-45",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 45,
                        "runtime_state": "IDLE",
                        "pid": 77003,
                    },
                    # issue_number破損値かつ真偽値PIDの異常セッション（例外停止せず回収）
                    {
                        "session_id": "corrupted-session-no-issue",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": "not-an-int",
                        "runtime_state": "RUNNING",
                        "pid": True,
                    },
                ],
                "sandbox_events": [{"action": "EXISTING_EVENT", "issue_number": 1} for _ in range(199)],
            }
            # 生存PID集合を定義します
            alive_pids = {88001, 88002}
            # 標準エラー出力のログを捕捉するためのストリームを準備します
            err_buf = io.StringIO()
            # 孤立セッション回収を実行します
            with contextlib.redirect_stderr(err_buf):
                # 最大監査件数200件指定で回収関数を実行します
                res = recover_stale_active_sessions(
                    state=mixed_state,
                    state_json_path=state_path,
                    trigger="cycle_start",
                    now_jst=fixed_now,
                    pid_alive_fn=lambda p: p in alive_pids,
                    verbose=True,
                    cycle_number=3,
                    max_audit_events=200,
                )

            # 4件（Issue41死亡、Issue42 None、Issue44片割れ-5、破損True）が回収されたことを確認します
            self.assertEqual(res["recovered_count"], 4)
            # 解放されたIssue番号が [41, 42] のみであることを確認します（Issue44は生存併存のため保持）
            self.assertEqual(res["released_issues"], [41, 42])
            # 状態辞書のin_progress_issuesに生存中・併存中・隔離・未紐付け(99)が維持されていることを確認します
            self.assertEqual(res["state"]["in_progress_issues"], [43, 44, 45, 99])
            # 保持されたセッションID一覧を確認します
            kept_ids = [s["session_id"] for s in res["state"]["active_sessions"]]
            # 生存中2件・QUARANTINED1件・IDLE1件がすべて維持されていることを確認します
            self.assertEqual(
                kept_ids,
                [
                    "stateless-stage_b-issue-43-ROLE-DEV",
                    "stateless-stage_b-issue-44-alive",
                    "stateless-stage_a-issue-45-quarantined",
                    "stateless-idle-issue-45",
                ],
            )
            # sandbox_eventsが上限200件に維持されていることを確認します
            self.assertEqual(len(res["state"]["sandbox_events"]), 200)
            # 末尾4件がすべてSTALE_SESSION_RECOVEREDイベントであることを確認します
            tail_events = res["state"]["sandbox_events"][-4:]
            # 各イベントのaction・error_code・process_note・ホストパス非露出を確認します
            self.assertEqual([ev["action"] for ev in tail_events], ["STALE_SESSION_RECOVERED"] * 4)
            # 最初のイベントはpid_not_aliveであることを確認します
            self.assertEqual(tail_events[0]["process_note"], "pid_not_alive")
            # 2番目以降はinvalid_pidであることを確認します
            self.assertEqual([ev["process_note"] for ev in tail_events[1:]], ["invalid_pid", "invalid_pid", "invalid_pid"])
            # 破損issue_numberは0へ安全フォールバックされたことを確認します
            self.assertEqual(tail_events[3]["issue_number"], 0)
            # 監査イベントにホスト一時パスが露出していないことを確認します
            self.assertIsNone(HOST_PATH_PATTERN.search(json.dumps(tail_events, ensure_ascii=False)))

            # リアルタイムログ出力にセッションID・PID・解放Issueが含まれることを確認します
            log_text = err_buf.getvalue()
            # サイクル番号とステップ表記が含まれることを確認します
            self.assertIn("[Cycle #3] [Step 3.5/9: 孤立セッション回収]", log_text)
            # 回収セッションIDと解放Issueが含まれることを確認します
            self.assertIn("stateless-stage_a-issue-41-ROLE-PM", log_text)
            # 解放Issueリスト表記を確認します
            self.assertIn("解放Issue=[41, 42]", log_text)
            # ログへホスト絶対パスが露出していないことを確認します
            self.assertNotIn(str(tmp_dir), log_text)

            # ディスクへ原子的保存された内容が状態辞書と一致することを確認します
            persisted = json.loads(state_path.read_text(encoding="utf-8"))
            # 進行中Issueの永続化内容を確認します
            self.assertEqual(persisted["in_progress_issues"], [43, 44, 45, 99])

            # 回収0件時の冪等性を検証します（タイムスタンプ・監査イベント・ファイルを変更しない）
            mtime_before = state_path.stat().st_mtime_ns
            # 更新時刻を一時的に別時刻へ設定した上で0件回収を実行します
            res["state"]["last_updated_at_jst"] = "2026-12-09T09:00:00+09:00"
            # 空ストリームでログが出ないことも確認します
            idle_buf = io.StringIO()
            # 0件ケースを実行します
            with contextlib.redirect_stderr(idle_buf):
                # 残存セッションはすべて生存/保護対象のため0件回収となります
                noop_res = recover_stale_active_sessions(
                    state=res["state"],
                    state_json_path=state_path,
                    trigger="startup",
                    now_jst=datetime(2026, 12, 9, 12, 0, 0, tzinfo=JST),
                    pid_alive_fn=lambda p: p in alive_pids,
                    verbose=True,
                )
            # 回収件数0件を確認します
            self.assertEqual(noop_res["recovered_count"], 0)
            # 解放Issueが空であることを確認します
            self.assertEqual(noop_res["released_issues"], [])
            # last_updated_at_jstが上書きされていないことを確認します
            self.assertEqual(noop_res["state"]["last_updated_at_jst"], "2026-12-09T09:00:00+09:00")
            # ログ出力が行われないことを確認します
            self.assertEqual(idle_buf.getvalue(), "")
            # 状態ファイルが書き換えられていないことを確認します
            self.assertEqual(state_path.stat().st_mtime_ns, mtime_before)


# @test TEST-IT-021
# デーモン起動時・サイクル開始時の孤立セッション自動回収と次Issue進行の結合テストクラスです
class TestStaleDaemonSessionRecoveryIntegration(unittest.TestCase):
    # 結合テスト用の一時リポジトリ雛形を初期化する内部補助メソッドです
    def _setup_minimal_repo(self, tmp_root: Path) -> None:
        # テンプレートディレクトリを作成します
        (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
        # 日報ディレクトリを作成します
        (tmp_root / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
        # PRドラフトディレクトリを作成します
        (tmp_root / "docs" / "reports" / "pr_drafts").mkdir(parents=True, exist_ok=True)
        # バックログディレクトリ群を作成します
        for sub in ("todo", "in_progress", "done"):
            # バックログサブディレクトリを作成します
            (tmp_root / "docs" / "backlog" / sub).mkdir(parents=True, exist_ok=True)
        # PRテンプレートファイルを配置します
        (tmp_root / ".github").mkdir(parents=True, exist_ok=True)
        # 最小PRテンプレートを書き込みます
        (tmp_root / ".github" / "pull_request_template.md").write_text("# PR Template\n", encoding="utf-8")
        # 日報・週報テンプレートを実リポジトリからコピーします
        for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md", "tpl_98_pbi_template.md"):
            # テンプレート内容を複製します
            (tmp_root / "docs" / "templates" / tpl_name).write_text(
                (REPO_ROOT / "docs" / "templates" / tpl_name).read_text(encoding="utf-8"),
                encoding="utf-8",
            )
        # Fail-Fastハンドオフ実証跡抽出用にGitリポジトリを初期化します
        if str(REPO_ROOT / "tests") not in sys.path:
            sys.path.insert(0, str(REPO_ROOT / "tests"))
        from _handoff_test_support import ensure_test_git_repo
        ensure_test_git_repo(tmp_root)


# テスト用DoD実測結果配列を返す補助関数です
def _sample_dod_ads() -> list[dict]:
    if str(REPO_ROOT / "tests") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tests"))
    from _handoff_test_support import sample_dod_command_results
    return sample_dod_command_results(total_tests=5, passed=True)

    # AC-2: 死亡PIDの孤立セッション残留状態でrun_master_orchestrator_daemonを起動し次Issueへ進む検証メソッドです
    def test_daemon_startup_recovers_stale_session_and_proceeds_to_next_issue(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 最小リポジトリ構成を準備します
            self._setup_minimal_repo(tmp_root)
            # 状態JSONファイルパスを定義します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # 死亡PID(888888)のIssue #41孤立セッションが残留した状態ファイルを書き込みます
            stale_disk_state = {
                "in_progress_issues": [41],
                "active_sessions": [
                    {
                        "session_id": "stateless-stage_a-issue-41-ROLE-PM",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 41,
                        "current_stage": "stage_a",
                        "stage_status": "running",
                        "agent_role": "ROLE-PM",
                        "runtime_state": "RUNNING",
                        "pid": 888888,
                    }
                ],
                "max_concurrent_issues": 1,
            }
            # 状態JSONをディスクへ保存します
            state_path.write_text(json.dumps(stale_disk_state, ensure_ascii=False, indent=2), encoding="utf-8")

            # オープンIssue #52 のみをキューとして与えます
            issues_queue = [
                {
                    "number": 52,
                    "title": "fix: recover stale sessions on daemon startup",
                    "state": "open",
                    "labels": ["bug"],
                    "blocked_by": [],
                }
            ]
            # 標準エラー出力ログを捕捉します
            err_buf = io.StringIO()
            # 1サイクルだけシミュレーション起動して起動時自動回収→Issue #52着手を検証します
            with contextlib.redirect_stderr(err_buf):
                # マスターデーモンを起動します
                daemon_res = run_master_orchestrator_daemon(
                    repo_root=tmp_root,
                    issues=issues_queue,
                    state_json_path=state_path,
                    max_iterations=1,
                    poll_interval_seconds=0.0,
                    now_jst_provider=lambda _i: datetime(2026, 12, 9, 9, 0, tzinfo=JST),
                    max_concurrent_issues=1,
                    allow_builtin_fallback=True,
                    dod_checker=lambda _r, _i: (True, "ok", _sample_dod_ads()),
                    verbose=True,
                    pid_alive_fn=lambda _pid: False,
                )

            # CONCURRENCY_LIMIT_REACHEDにならずIssue #52が完了したことを確認します
            self.assertEqual(daemon_res["cycle_logs"][0]["status"], "ISSUE_COMPLETED")
            # 処理済みIssue番号が52であることを確認します
            self.assertEqual(daemon_res["cycle_logs"][0]["processed_issue"], 52)
            # 完了済みIssueに52が含まれることを確認します
            self.assertIn(52, daemon_res["completed_issues"])
            # 起動時回収ログが出力されたことを確認します
            self.assertIn("[DAEMON RECOVERY] (startup)", err_buf.getvalue())
            # 監査イベントに起動時回収記録が残っていることを確認します
            recovered_evs = [
                ev for ev in daemon_res["state"]["sandbox_events"] if ev.get("action") == "STALE_SESSION_RECOVERED"
            ]
            # Issue 41 の回収イベントが1件記録されていることを確認します
            self.assertEqual(len(recovered_evs), 1)
            # 対象Issue番号を確認します
            self.assertEqual(recovered_evs[0]["issue_number"], 41)
            # ディスク状態ファイルからIssue 41が解放されていることを確認します
            disk_after = json.loads(state_path.read_text(encoding="utf-8"))
            # 進行中Issueが空であることを確認します
            self.assertEqual(disk_after["in_progress_issues"], [])

    # AC-3・AC-4: execute_master_daemon_cycle開始時の死亡PID自動回収と生存PID維持の検証メソッドです
    def test_cycle_start_recovers_dead_pid_and_preserves_alive_or_unlinked_busy(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 最小リポジトリ構成を準備します
            self._setup_minimal_repo(tmp_root)
            # 状態ファイルパスを定義します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"

            # 1. 死亡PID(99111)が残留した状態でexecute_master_daemon_cycleを実行します
            dead_cycle_state: Dict[str, Any] = {
                "in_progress_issues": [41],
                "active_sessions": [
                    {
                        "session_id": "stateless-stage_b-issue-41-ROLE-DEV",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 41,
                        "runtime_state": "RUNNING",
                        "pid": 99111,
                    }
                ],
            }
            # サイクルログ捕捉用ストリームを準備します
            err_buf = io.StringIO()
            # 死亡PID判定モックで1サイクルを実行します
            with contextlib.redirect_stderr(err_buf):
                # 1サイクル実行します
                res_dead = execute_master_daemon_cycle(
                    repo_root=tmp_root,
                    issues=[{"number": 52, "title": "fix: cycle recovery", "state": "open", "labels": ["bug"], "blocked_by": []}],
                    state=dead_cycle_state,
                    now_jst=datetime(2026, 12, 9, 10, 0, tzinfo=JST),
                    max_concurrent_issues=1,
                    allow_builtin_fallback=True,
                    dod_checker=lambda _r, _i: (True, "ok", _sample_dod_ads()),
                    verbose=True,
                    cycle_number=2,
                    state_json_path=state_path,
                    pid_alive_fn=lambda pid: pid != 99111,
                )
            # 孤立セッションが自動回収され、Issue #52 が完了したことを確認します
            self.assertEqual(res_dead["status"], "ISSUE_COMPLETED")
            # 処理済みIssue番号が52であることを確認します
            self.assertEqual(res_dead["processed_issue"], 52)
            # サイクル開始時回収ログが出力されたことを確認します
            self.assertIn("[Cycle #2] [Step 3.5/9: 孤立セッション回収]", err_buf.getvalue())

            # 2. 生存中PID(os.getpid())のRUNNINGセッションがある場合はCONCURRENCY_LIMIT_REACHEDとなることを確認します
            alive_cycle_state: Dict[str, Any] = {
                "in_progress_issues": [41],
                "active_sessions": [
                    {
                        "session_id": "stateless-stage_b-issue-41-alive",
                        "repo_id": "N-Y-Public/marp-slide-mcp",
                        "issue_number": 41,
                        "runtime_state": "RUNNING",
                        "pid": os.getpid(),
                    }
                ],
            }
            # 生存PIDで1サイクル実行します
            res_alive = execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[{"number": 53, "title": "feat: blocked by alive", "state": "open", "labels": ["feature"], "blocked_by": []}],
                state=alive_cycle_state,
                now_jst=datetime(2026, 12, 9, 10, 5, tzinfo=JST),
                max_concurrent_issues=1,
                allow_builtin_fallback=True,
                verbose=False,
                cycle_number=3,
                pid_alive_fn=lambda pid: pid == os.getpid(),
            )
            # 生存セッションは誤回収されずCONCURRENCY_LIMIT_REACHEDになることを確認します
            self.assertEqual(res_alive["status"], "CONCURRENCY_LIMIT_REACHED")
            # Issue 41 が保持されていることを確認します
            self.assertEqual(res_alive["state"]["in_progress_issues"], [41])
            # 生存セッションが保持されていることを確認します
            self.assertEqual(len(res_alive["state"]["active_sessions"]), 1)


# @test TEST-ST-033
# 孤立セッション自動回収の循環インポート非発生・GUI監査連携・Q-09衛生総合テストクラスです
class TestStaleDaemonSessionRecoverySystem(unittest.TestCase):
    # AC-1・AC-3・AC-6: 循環インポート非発生、GUIスナップショット監査連携、およびQ-09衛生検証メソッドです
    def test_no_circular_imports_gui_audit_integration_and_q09_hygiene(self) -> None:
        # 1. 別プロセスで複数インポート順序を検証し循環インポートが発生しないことを確認します
        import_orders = [
            "import sys; sys.path.insert(0, 'scripts'); import sandbox_monitor, autonomous_daemon, daemon_process_manager, autonomous_gui_server",
            "import sys; sys.path.insert(0, 'scripts'); import daemon_process_manager, autonomous_daemon, sandbox_monitor, autonomous_gui_server",
            "import sys; sys.path.insert(0, 'scripts'); import autonomous_daemon, daemon_process_manager, autonomous_gui_server, sandbox_monitor",
        ]
        # 各インポート順序を独立サブプロセスで実行します
        for code in import_orders:
            # Pythonサブプロセスを実行します
            proc = subprocess.run(
                [sys.executable, "-c", code],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード0で循環インポートエラーがないことを確認します
            self.assertEqual(proc.returncode, 0, f"Import failed: {proc.stderr}")

        # 2. 回収後の状態ファイルをGUIスナップショットへ読み込ませて監査イベント整合性を確認します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 設定ディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 状態出力先ディレクトリを作成します
            (tmp_root / "docs" / "reports").mkdir(parents=True, exist_ok=True)
            # 設定JSONを最小構成で複製します
            cfg_data = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # 一時ルートへ設定JSONを書き出します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(cfg_data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # 状態ファイルパスを定義します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # 死亡PIDの孤立セッションを回収して状態ファイルを保存します
            recover_stale_active_sessions(
                state={
                    "in_progress_issues": [41],
                    "active_sessions": [
                        {
                            "session_id": "stateless-stage_a-issue-41-ROLE-PM",
                            "repo_id": "N-Y-Public/marp-slide-mcp",
                            "issue_number": 41,
                            "runtime_state": "RUNNING",
                            "pid": 999888,
                        }
                    ],
                },
                state_json_path=state_path,
                trigger="startup",
                now_jst=datetime(2026, 12, 9, 11, 0, tzinfo=JST),
                pid_alive_fn=lambda _pid: False,
                verbose=False,
            )
            # GUIスナップショットを構築して監査ログ件数と稼働ワーカー0件を確認します
            snapshot = build_dashboard_snapshot(
                repo_root=tmp_root,
                state_json_path=state_path,
                fetch_github=False,
                now_jst=datetime(2026, 12, 9, 11, 1, tzinfo=JST),
            )
            # 稼働ワーカーが0件へ解放されていることを確認します
            self.assertEqual(snapshot["kpi_summary"]["active_workers_count"], 0)
            # 監査イベント件数が1件以上反映されていることを確認します
            self.assertGreaterEqual(snapshot["sandbox_summary"]["recent_events_count"], 1)
            # スナップショットJSONにホスト絶対パスが露出していないことを確認します
            self.assertNotIn(str(tmp_root), json.dumps(snapshot, ensure_ascii=False))

            # GET /api/v1/environments 経由でSTALE_SESSION_RECOVERED監査イベントが取得できることを確認します（fail-closed認証付き）
            with mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-token-env"}, clear=False):
                # Bearer認証ヘッダ付きでリクエストを実行します
                status_code, _content_type, resp_body, _resp_headers = handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/environments",
                    headers={"Authorization": "Bearer test-gui-token-env"},
                    body_bytes=b"",
                    repo_root=tmp_root,
                    state_json_path=state_path,
                    fetch_github=False,
                    now_jst=datetime(2026, 12, 9, 11, 1, tzinfo=JST),
                )
            # HTTP 200応答を確認します
            self.assertEqual(status_code, 200)
            # レスポンスJSONをパースします
            env_payload = json.loads(resp_body.decode("utf-8"))
            # STALE_SESSION_RECOVEREDイベントが監査イベント一覧に含まれることを確認します
            self.assertTrue(
                any(ev.get("action") == "STALE_SESSION_RECOVERED" for ev in env_payload.get("audit_events", []))
            )
            # レスポンスにホスト絶対パスが露出していないことを確認します
            self.assertNotIn(str(tmp_root), json.dumps(env_payload, ensure_ascii=False))

        # 3. 変更・新規作成対象4ファイルのQ-09（ホスト固有絶対パス・ハングル文字混入0件）を検査します
        target_files = [
            "scripts/sandbox_monitor.py",
            "scripts/daemon_process_manager.py",
            "scripts/autonomous_daemon.py",
            "tests/test_autonomous_dev_system.py",
        ]
        # 各対象ファイルを行単位で静的走査します
        for rel_path in target_files:
            # ファイル全文を読み込みます
            text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト固有絶対パス混入がないことを確認します
            self.assertIsNone(HOST_PATH_PATTERN.search(text), f"Host path found in {rel_path}")
            # ハングル文字混入がないことを確認します
            self.assertIsNone(HANGUL_PATTERN.search(text), f"Hangul found in {rel_path}")


# @test TEST-UT-048 TEST-UT-049 TEST-ST-053
# Issue #71 / PBI-065: daemon.pid.json SSOT統一・CLI重複拒否・親子PID分離・親デーモン誤殺防止の回帰テスト群です
class TestDaemonPidLockSsotAndParentProtection(unittest.TestCase):
    # @test TEST-UT-048
    # daemon.pid.json SSOTヘルパー4種（FN-AUT-185〜188）とCLI二重起動拒否・自己PID継続を検証します
    def test_daemon_pid_lock_ssot_helpers_and_cli_rejection(self) -> None:
        # テスト対象モジュールを遅延インポートして循環インポート非発生も併せて検証します
        import signal
        # 常駐デーモン本体をインポートします
        import autonomous_daemon
        # CLI統合エントリポイントをインポートします
        import autonomous_dev_loop
        # GUIプロセス管理モジュールをインポートします
        import daemon_process_manager
        # サンドボックス監視SSOT関数群をインポートします
        from sandbox_monitor import (
            acquire_daemon_pid_lock,
            read_daemon_pid_lock,
            release_daemon_pid_lock,
            resolve_daemon_pid_lock_path,
        )

        # 一時作業ディレクトリを作成してSSOTパス・読込・排他・解放を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートパスを生成します
            root = Path(tmp_dir)
            # scriptsディレクトリを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            # カスタムstate_file_pathを持つSSOT設定ファイルを配置します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps({"repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "docs/reports/daemon_state.json"}]}),
                encoding="utf-8",
            )
            # state_json_path省略時に設定ファイル基準でdaemon.pid.jsonパスが解決されることを確認します
            cfg_lock_path = resolve_daemon_pid_lock_path(root)
            # 期待どおりのロックパスであることを検証します
            self.assertEqual(cfg_lock_path, (root / "docs" / "reports" / "daemon.pid.json").resolve())
            # explicit state_json_path指定時はその親ディレクトリ配下が選ばれることを確認します
            explicit_state = root / "custom_dir" / "daemon_state.json"
            # 明示パスの親ディレクトリへ解決されることを検証します
            self.assertEqual(resolve_daemon_pid_lock_path(root, state_json_path=explicit_state), root / "custom_dir" / "daemon.pid.json")

            # 不正設定パス（パストラバーサル）時にERR-VAL-006 ValueErrorが送出されることを確認します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps({"repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "../outside/state.json"}]}),
                encoding="utf-8",
            )
            # ValueError送出を検証します
            with self.assertRaises(ValueError):
                # 不正パスの解決を試行します
                resolve_daemon_pid_lock_path(root)
            # 設定を正常パスへ戻します
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps({"repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "docs/reports/daemon_state.json"}]}),
                encoding="utf-8",
            )

            # 不在時はNoneが返ることを確認します
            self.assertIsNone(read_daemon_pid_lock(cfg_lock_path))
            # ロック親ディレクトリを作成します
            cfg_lock_path.parent.mkdir(parents=True, exist_ok=True)
            # 破損JSON時はNoneが返ることを確認します
            cfg_lock_path.write_text("{broken-json", encoding="utf-8")
            # 破損時はNoneであることを検証します
            self.assertIsNone(read_daemon_pid_lock(cfg_lock_path))
            # bool値・0・負数PIDはいずれも無効ロックとして除外されることを確認します
            for invalid_pid in (True, False, 0, -42, "123"):
                # 不正PIDペイロードを書き込みます
                cfg_lock_path.write_text(json.dumps({"pid": invalid_pid}), encoding="utf-8")
                # Noneとして弾かれることを検証します
                self.assertIsNone(read_daemon_pid_lock(cfg_lock_path))
            # UTF-8 BOM付き正整数PIDロックは正常に読み込めることを確認します
            cfg_lock_path.write_text("\ufeff" + json.dumps({"pid": 12345, "managed_by_gui": False}), encoding="utf-8")
            # BOM付き読込結果を検証します
            bom_lock = read_daemon_pid_lock(cfg_lock_path)
            # 正しく辞書取得できることを確認します
            self.assertIsNotNone(bom_lock)
            # PID一致を確認します
            self.assertEqual(bom_lock["pid"], 12345)

            # 停止シグナルファイルパスを定義します
            sig_path = cfg_lock_path.parent / "daemon.stop.signal"
            # 死滅PIDの残骸ロックと停止シグナルを準備します
            cfg_lock_path.write_text(json.dumps({"pid": 88881}), encoding="utf-8")
            # 古い停止シグナルを配置します
            sig_path.write_text("stale", encoding="utf-8")
            # 別生存PIDが存在する場合はERR-VAL-007で既存ファイル非破壊のまま拒否されることを確認します
            cfg_lock_path.write_text(json.dumps({"pid": 77771, "marker": "keep"}), encoding="utf-8")
            # RuntimeError送出を検証します
            with self.assertRaises(RuntimeError) as dup_ctx:
                # 生存別PIDに対してロック獲得を試行します
                acquire_daemon_pid_lock(
                    lock_path=cfg_lock_path,
                    pid=99991,
                    stop_signal_path=sig_path,
                    pid_alive_fn=lambda p: p == 77771,
                )
            # ERR-VAL-007エラーコードが含まれることを確認します
            self.assertIn("ERR-VAL-007", str(dup_ctx.exception))
            # 既存ロックが上書きされていないことを確認します
            self.assertEqual(read_daemon_pid_lock(cfg_lock_path)["pid"], 77771)

            # 死滅PIDの場合は古いロックと停止シグナルを掃除して新規ロックを獲得できることを確認します
            acquired = acquire_daemon_pid_lock(
                lock_path=cfg_lock_path,
                pid=os.getpid(),
                execution_mode="docker-isolated",
                options={"agent_provider": "antigravity", "branch_strategy": "local_stacked"},
                stop_signal_path=sig_path,
                pid_alive_fn=lambda _p: False,
            )
            # 獲得PIDと管理フラグを確認します
            self.assertEqual(acquired["pid"], os.getpid())
            # 停止シグナルが掃除されていることを確認します
            self.assertFalse(sig_path.exists())

            # GUI先行登録を模倣した自己PID一致時はmanaged_by_gui=TrueとGUIオプションが継承されることを確認します
            cfg_lock_path.write_text(
                json.dumps(
                    {
                        "pid": os.getpid(),
                        "managed_by_gui": True,
                        "options": {"model_name": "gemini-4-carbon", "branch_strategy": "local_stacked"},
                        "stop_requested_at_jst": "2026-12-19T14:00:00+09:00",
                    }
                ),
                encoding="utf-8",
            )
            # 自己PIDで再獲得します
            inherited = acquire_daemon_pid_lock(
                lock_path=cfg_lock_path,
                pid=os.getpid(),
                managed_by_gui=False,
                options={"agent_provider": "antigravity", "model_name": ""},
            )
            # managed_by_gui=Trueが維持されることを確認します
            self.assertTrue(inherited["managed_by_gui"])
            # GUI指定オプションが維持されることを確認します
            self.assertEqual(inherited["options"]["model_name"], "gemini-4-carbon")
            # stop_requested_at_jstが引き継がれることを確認します
            self.assertEqual(inherited["stop_requested_at_jst"], "2026-12-19T14:00:00+09:00")

            # release_daemon_pid_lockは他PID所有者では削除せずFalseを返すことを確認します
            self.assertFalse(release_daemon_pid_lock(cfg_lock_path, owner_pid=os.getpid() + 1, stop_signal_path=sig_path))
            # ロックが残存していることを確認します
            self.assertTrue(cfg_lock_path.exists())
            # 所有者PID一致時はロックとシグナルが解放されTrueが返ることを確認します
            sig_path.write_text("stop", encoding="utf-8")
            # 所有者一致解放を実行します
            self.assertTrue(release_daemon_pid_lock(cfg_lock_path, owner_pid=os.getpid(), stop_signal_path=sig_path))
            # ファイル双方の削除を確認します
            self.assertFalse(cfg_lock_path.exists())
            self.assertFalse(sig_path.exists())

            # daemon_process_manager._REGISTRYがsandbox_monitor SSOTへ委譲していることを確認します
            self.assertEqual(daemon_process_manager._REGISTRY.pid_lock_path(root), cfg_lock_path)

            # 別生存PIDロック中にautonomous_daemon.mainおよびautonomous_dev_loop run-daemonが終了コード2で拒否することを確認します
            other_live_pid = 99992
            # 既存状態ファイルを準備します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 別PIDロックを書き込みます
            cfg_lock_path.write_text(json.dumps({"pid": other_live_pid, "managed_by_gui": False}), encoding="utf-8")
            # is_pid_aliveを別PID生存応答へパッチしてCLI 2経路の終了コード2を検証します
            with patch("sandbox_monitor.is_pid_alive", return_value=True), patch(
                "autonomous_daemon.is_pid_alive", return_value=True
            ):
                # autonomous_daemon.main の二重起動拒否を検証します
                rc_daemon = autonomous_daemon.main(
                    [
                        "--repo-root",
                        str(root),
                        "--state-json",
                        str(state_path),
                        "--once",
                        "--no-github-fetch",
                        "--quiet",
                    ]
                )
                # 終了コード2であることを確認します
                self.assertEqual(rc_daemon, 2)
                # autonomous_dev_loop.main run-daemon の二重起動拒否を検証します（サブコマンド後に--repo-rootを指定）
                rc_loop = autonomous_dev_loop.main(
                    [
                        "run-daemon",
                        "--repo-root",
                        str(root),
                        "--state-json",
                        str(state_path),
                        "--once",
                        "--no-github-fetch",
                        "--quiet",
                    ]
                )
                # 終了コード2であることを確認します
                self.assertEqual(rc_loop, 2)
                # 既存ロックファイルが破壊されず保持されていることを確認します
                self.assertEqual(read_daemon_pid_lock(cfg_lock_path)["pid"], other_live_pid)
            # signalモジュールの未使用警告回避のためダミー参照を置きます
            self.assertIsNotNone(signal.SIGTERM)

    # @test TEST-UT-049
    # active_sessions[]親子PID分離・Popen/on_process_started例外保護・B5-Test伝播・protected_pids防御を検証します
    def test_parent_child_pid_separation_popen_and_quarantine_protection(self) -> None:
        # 対象モジュールをインポートします
        import signal
        import autonomous_daemon
        from sandbox_monitor import quarantine_escaped_worker

        # 一時ディレクトリでチェックポイント・Popen・隔離保護を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを設定します
            root = Path(tmp_dir)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # 状態ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 共通設定ファイルを配置します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps({"repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "docs/reports/daemon_state.json"}]}),
                encoding="utf-8",
            )

            # 1. daemon_in_process (pid=None / pid=os.getpid()) の記録内容を検証します
            curr_state: Dict[str, Any] = {"in_progress_issues": [], "active_sessions": []}
            # DoD等の親プロセス内実行ステージ相当で保存します
            autonomous_daemon.save_daemon_state_checkpoint(
                curr_state=curr_state,
                state_json_path=state_path,
                repo_id="N-Y-Public/marp-slide-mcp",
                issue_number=71,
                current_stage="dod",
                stage_status="verifying",
                agent_role="ROLE-QA",
                agent_provider="antigravity",
                model_name="gemini-4-carbon",
                thinking_level="default",
            )
            # 保存されたセッション辞書を取得します
            inproc_sess = curr_state["active_sessions"][0]
            # 親PIDが記録されworker_pidがNoneであることを確認します
            self.assertEqual(inproc_sess["daemon_pid"], os.getpid())
            self.assertIsNone(inproc_sess["worker_pid"])
            self.assertEqual(inproc_sess["pid_kind"], "daemon_in_process")
            self.assertEqual(inproc_sess["pid"], os.getpid())

            # 2. 外部子プロセスPID指定時にworker_subprocessとして分離記録されることを検証します
            autonomous_daemon.save_daemon_state_checkpoint(
                curr_state=curr_state,
                state_json_path=state_path,
                repo_id="N-Y-Public/marp-slide-mcp",
                issue_number=71,
                current_stage="B4-Impl",
                stage_status="running",
                agent_role="ROLE-DEV",
                agent_provider="antigravity",
                model_name="gemini-4-carbon",
                thinking_level="default",
                pid=43210,
                pid_kind="worker_subprocess",
            )
            # 更新後セッションを検証します
            sub_sess = curr_state["active_sessions"][0]
            self.assertEqual(sub_sess["daemon_pid"], os.getpid())
            self.assertEqual(sub_sess["worker_pid"], 43210)
            self.assertEqual(sub_sess["pid_kind"], "worker_subprocess")
            self.assertEqual(sub_sess["pid"], 43210)

            # 3. execute_stateless_worker_stage がPopenで子PID捕捉しon_process_started例外時もcommunicate()を完遂することを検証します
            started_callbacks: list = []
            # communicate実行フラグを初期化します
            comm_called = {"count": 0}

            # テスト用ダミーPopenクラスを定義します
            class _FakePopen:
                # 擬似子プロセス属性を初期化します
                def __init__(self, *args: Any, **kwargs: Any) -> None:
                    # ダミーの子ワーカーPIDを設定します
                    self.pid = 54321
                    # 終了コード初期値を設定します
                    self.returncode = 0

                # communicate完了時に呼び出し記録と空出力を返却します
                def communicate(self, timeout: Any = None) -> tuple:
                    # 呼び出し回数を加算します
                    comm_called["count"] += 1
                    # 標準出力・エラー出力を返却します
                    return (b"worker ok\n", b"")

                # 生存確認時は終了済み0を返却します
                def poll(self) -> int:
                    # 終了コード0を返却します
                    return 0

            # on_process_startedが例外を送出してもsubprocess処理が壊れずcommunicateが走ることを検証します
            def _failing_on_started(child_pid: int) -> None:
                # 捕捉されたPIDを記録します
                started_callbacks.append(child_pid)
                # ディスク満杯等を模した例外を送出します
                raise RuntimeError("simulated checkpoint failure")

            # subprocess.PopenとCLI検出をモックして呼び出します
            with patch("autonomous_daemon.subprocess.Popen", _FakePopen):
                # モックPopen経由でexecute_stateless_worker_stageを実行します
                st_res = autonomous_daemon.execute_stateless_worker_stage(
                    stage_name="stage_b4_impl",
                    issue_info={"issue_number": 71, "title": "fix: pid ssot"},
                    repo_root=root,
                    agent_role="ROLE-DEV",
                    pbi_id="PBI-065",
                    worker_cmd_template="echo test",
                    allow_builtin_fallback=False,
                    which_fn=lambda _bin: "/usr/bin/echo",
                    on_process_started=_failing_on_started,
                )
            # 開始コールバックとcommunicate双方が実行されworker_pidが返却されたことを確認します
            self.assertEqual(started_callbacks, [54321])
            self.assertEqual(comm_called["count"], 1)
            self.assertEqual(st_res["worker_pid"], 54321)
            self.assertEqual(st_res["returncode"], 0)

            # 4. execute_b5_test_self_debug_loop が on_process_started を内部ワーカーへ伝播することを検証します
            b5_pids: list = []
            # Popen経由でB5デバッグループを1回実行します
            with patch("autonomous_daemon.subprocess.Popen", _FakePopen):
                # B5-Testループを実行します
                autonomous_daemon.execute_b5_test_self_debug_loop(
                    repo_root=root,
                    issue_info={"issue_number": 71, "title": "fix: pid ssot"},
                    pbi_path=None,
                    pbi_id="PBI-065",
                    handoff_path=None,
                    stage_cfg={"agent_provider": "antigravity", "execution_options": {"escalation_retry_threshold": 1}},
                    worker_cmd_template="echo b5",
                    allow_builtin_fallback=False,
                    which_fn=lambda _bin: "/usr/bin/echo",
                    b5_test_checker=lambda _r, _i: (True, "passed"),
                    on_process_started=lambda pid_v: b5_pids.append(pid_v),
                )
            # B5-Test側へ子プロセスPID通知が伝播したことを確認します
            self.assertEqual(b5_pids, [54321])

            # 5. quarantine_escaped_worker の protected_pids および隣接daemon.pid.json防御を検証します
            lock_path = state_path.parent / "daemon.pid.json"
            # 隣接daemon.pid.jsonへ別PID88888を登録します
            lock_path.write_text(json.dumps({"pid": 88888}), encoding="utf-8")
            # os.killが一切呼ばれないことを検証します
            with patch("sandbox_monitor.os.kill") as kill_mock:
                # 隣接daemon.pid.json一致PIDに対する隔離はos.killを抑止することを検証します
                adj_res = quarantine_escaped_worker(
                    session_id="sess-daemon-protect",
                    issue_number=71,
                    state=curr_state,
                    reason="親デーモン保護テスト",
                    pid=88888,
                    state_json_path=state_path,
                    protected_pids={77777},
                )
                # killが未呼出であることを確認します
                kill_mock.assert_not_called()
                # process_noteがskipped_daemon_pidかつ非終了であることを確認します
                self.assertEqual(adj_res["process_note"], "skipped_daemon_pid")
                self.assertFalse(adj_res["process_terminated"])

                # 明示protected_pids={77777}でも同様に保護されることを確認します
                prot_res = quarantine_escaped_worker(
                    session_id="sess-prot-param",
                    issue_number=71,
                    state=curr_state,
                    reason="protected_pidsテスト",
                    pid=77777,
                    protected_pids={77777},
                )
                # killが未呼出であることを確認します
                kill_mock.assert_not_called()
                # skipped_daemon_pidであることを確認します
                self.assertEqual(prot_res["process_note"], "skipped_daemon_pid")

    # @test TEST-ST-053
    # 再現パターンA（実サブプロセス起動中の自動隔離で親生存・子のみ停止）とQ-09衛生基準を一気通貫検証します
    def test_end_to_end_cli_ssot_quarantine_no_parent_kill_and_q09(self) -> None:
        # 必要モジュールをインポートします
        import signal
        import time
        import autonomous_daemon
        import autonomous_gui_server

        # 一時リポジトリで実サブプロセスを用いた自動隔離エンドツーエンド試験を実施します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを設定します
            root = Path(tmp_dir)
            # 状態ファイルパスを定義します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            # ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # scriptsとconfigを作成します
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            (root / "scripts" / "autonomous_config.json").write_text(
                json.dumps(
                    {
                        "repositories": [{"repo_id": "N-Y-Public/marp-slide-mcp", "enabled": True, "state_file_path": "docs/reports/daemon_state.json"}],
                        "sandbox_monitor": {"auto_quarantine_on_escape": True, "require_docker_isolation": True},
                    }
                ),
                encoding="utf-8",
            )
            # 実子プロセスを起動してon_process_started経由でdaemon_state.jsonへ子PIDを記録します
            curr_state: Dict[str, Any] = {"in_progress_issues": [71], "active_sessions": [], "sandbox_events": [], "escalated_issues": []}
            # 子プロセス開始通知時に生存中に自動隔離できるよう十分な待機時間を持つサブプロセスを起動します
            child_code = "import time; time.sleep(4.0)"
            # POSIX環境ではexecでシェルを介さず子プロセス自身へproc.pidを一致させてコマンドテンプレートを構築します
            cmd_tpl = (
                f'exec "{sys.executable}" -c "{child_code}"'
                if os.name != "nt"
                else f'"{sys.executable}" -c "{child_code}"'
            )
            # 子PID捕捉時の観察結果を保持します
            observed: Dict[str, Any] = {}

            # 子プロセスが生きている最中に自動隔離を実行するコールバックを定義します
            def _on_child_started_and_quarantine(child_pid: int) -> None:
                # まずdaemon_state.jsonへ実子PIDを保存します
                autonomous_daemon.save_daemon_state_checkpoint(
                    curr_state=curr_state,
                    state_json_path=state_path,
                    repo_id="N-Y-Public/marp-slide-mcp",
                    issue_number=71,
                    current_stage="B4-Impl",
                    stage_status="running",
                    agent_role="ROLE-DEV",
                    agent_provider="antigravity",
                    model_name="gemini-4-carbon",
                    thinking_level="default",
                    pid=child_pid,
                    pid_kind="worker_subprocess",
                )
                # 脱獄違反イベントが存在するセッションを自動隔離評価します
                curr_state["active_sessions"][0]["referenced_paths"] = ["../../etc/passwd"]
                # runtime_daemonとして親デーモン稼働情報を渡します
                _, new_state, _, mutated = autonomous_gui_server._evaluate_sessions_with_auto_quarantine(
                    repo_root=root,
                    repo_id="N-Y-Public/marp-slide-mcp",
                    repo_entry={"repo_id": "N-Y-Public/marp-slide-mcp"},
                    repo_state=curr_state,
                    repo_state_path=state_path,
                    sandbox_policy={"auto_quarantine_on_escape": True, "require_docker_isolation": True},
                    current_dt=datetime(2026, 12, 19, 14, 30, tzinfo=JST),
                    runtime_daemon={"running": True, "pid": os.getpid(), "execution_mode": "docker-isolated"},
                )
                # 観察結果を保存します
                observed["child_pid"] = child_pid
                observed["mutated"] = mutated
                observed["quarantined_state"] = new_state

            # 実サブプロセスを起動します（自動隔離により待機せず早期終了します）
            t0 = time.monotonic()
            # Popen経由で実ワーカーを実行します
            res = autonomous_daemon.execute_stateless_worker_stage(
                stage_name="stage_b4_impl",
                issue_info={"issue_number": 71, "title": "fix: quarantine parent kill"},
                repo_root=root,
                agent_role="ROLE-DEV",
                pbi_id="PBI-065",
                worker_cmd_template=cmd_tpl,
                allow_builtin_fallback=False,
                which_fn=lambda _b: sys.executable,
                on_process_started=_on_child_started_and_quarantine,
            )
            # 実行時間を算出します
            elapsed = time.monotonic() - t0
            # 子プロセスPIDが親PIDと異なり捕捉されていたことを確認します
            self.assertIn("child_pid", observed)
            self.assertNotEqual(observed["child_pid"], os.getpid())
            # 子プロセスは4.0秒待機を完了せずSIGTERMにより早期中断終了（非0終了）かつ親自身が生存していることを確認します
            self.assertTrue(observed["mutated"])
            self.assertNotEqual(res["returncode"], 0)
            self.assertLess(elapsed, 2.5)

        # Q-09静的検査：変更全Pythonファイルにホスト固有絶対パス・ハングル文字が0件であることを確認します
        for rel_path in (
            "scripts/sandbox_monitor.py",
            "scripts/daemon_process_manager.py",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/autonomous_gui_server.py",
            "tests/test_autonomous_dev_system.py",
            "tests/test_autonomous_ops_gui.py",
            "tests/test_gui_desktop_launcher_and_daemon_control.py",
            "tests/test_raw_telemetry_monitoring.py",
        ):
            # UTF-8で読み込みます
            file_text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # ホスト絶対パス非混入を検証します
            self.assertIsNone(HOST_PATH_PATTERN.search(file_text), f"Host path found in {rel_path}")
            # ハングル文字非混入を検証します
            self.assertIsNone(HANGUL_PATTERN.search(file_text), f"Hangul found in {rel_path}")


# @test TEST-UT-067
# fetch_open_issues_from_github のFail-Loud・入力検証・ページネーション・切り詰め検出の単体テストクラスです
class TestFetchOpenIssuesHardeningUnit(unittest.TestCase):
    # AC-1: 不正入力・HTTP例外・非配列・ページ上限超過・複数ページ結合・正常空配列を検証します
    def test_fetch_open_issues_fail_loud_pagination_and_validation(self) -> None:
        # 一時リポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            tmp_root = Path(tmp_dir)
            # 応答本文を返す最小モックレスポンスクラスを定義します
            class _Resp:
                # 応答ペイロードを保持します
                def __init__(self, payload: Any) -> None:
                    # ペイロードを格納します
                    self._payload = payload

                # コンテキストマネージャ開始処理です
                def __enter__(self) -> "_Resp":
                    # 自身を返却します
                    return self

                # コンテキストマネージャ終了処理です
                def __exit__(self, _t: Any, _v: Any, _tb: Any) -> None:
                    # 何もしません
                    return None

                # UTF-8 JSONバイト列を返却します
                def read(self) -> bytes:
                    # JSONバイト列を返します
                    return json.dumps(self._payload).encode("utf-8")

            # 1. 不正リポジトリIDおよび不正max_pagesはERR-VAL-006を送出します
            for bad_repo in ("invalid-repo", "../evil/repo", "owner/repo/extra"):
                # 例外送出を検証します
                with self.assertRaises(ValueError) as ctx_repo:
                    # 不正リポジトリIDで呼び出します
                    fetch_open_issues_from_github(repo_root=tmp_root, github_repo=bad_repo)
                # エラーコードERR-VAL-006を含むことを確認します
                self.assertIn("ERR-VAL-006", str(ctx_repo.exception))
            for bad_pages in (0, -1, True):
                # 例外送出を検証します
                with self.assertRaises(ValueError) as ctx_pages:
                    # 不正max_pagesで呼び出します
                    fetch_open_issues_from_github(repo_root=tmp_root, github_repo="N-Y-Public/marp-slide-mcp", max_pages=bad_pages)
                # エラーコードERR-VAL-006を含むことを確認します
                self.assertIn("ERR-VAL-006", str(ctx_pages.exception))

            # 2. HTTP/通信例外は既定raise_on_error=Trueで再送出され、False時は空配列を返します
            def _boom(_req: Any, timeout: float = 10.0) -> Any:
                # 模擬通信例外を送出します
                raise RuntimeError("network down")

            # 既定値で例外送出を確認します
            with self.assertRaises(RuntimeError):
                # 通信失敗モックで呼び出します
                fetch_open_issues_from_github(repo_root=tmp_root, github_repo="N-Y-Public/marp-slide-mcp", urlopen_fn=_boom)
            # 非例外モードで空配列返却を確認します
            self.assertEqual(
                fetch_open_issues_from_github(
                    repo_root=tmp_root,
                    github_repo="N-Y-Public/marp-slide-mcp",
                    urlopen_fn=_boom,
                    raise_on_error=False,
                ),
                [],
            )

            # 3. 非配列JSON応答はERR-SYS-999を送出します
            with self.assertRaises(ValueError) as ctx_dict:
                # 辞書応答モックで呼び出します
                fetch_open_issues_from_github(
                    repo_root=tmp_root,
                    github_repo="N-Y-Public/marp-slide-mcp",
                    urlopen_fn=lambda _r, timeout=10.0: _Resp({"message": "rate limit"}),
                )
            # エラーコードERR-SYS-999を含むことを確認します
            self.assertIn("ERR-SYS-999", str(ctx_dict.exception))

            # 4. 2ページ応答（100件+PR+不正number+2ページ目1件）を全結合しPR/不正numberを除外します
            page1 = [{"number": i, "title": f"Issue {i}", "state": "open", "labels": []} for i in range(1, 98)]
            # PR要素・bool番号・非正数番号を混ぜて計100件にします
            page1.append({"number": 900, "title": "PR item", "state": "open", "pull_request": {}})
            # bool番号要素を追加します
            page1.append({"number": True, "title": "Bool number", "state": "open"})
            # 0番号要素を追加します
            page1.append({"number": 0, "title": "Zero number", "state": "open"})
            # 2ページ目に1件を配置します
            page2 = [{"number": 101, "title": "Page 2 issue", "state": "open", "labels": [{"name": "bug"}]}]
            # 要求URL履歴を記録します
            seen_urls: List[str] = []

            # ページ番号に応じて応答を返すモック関数です
            def _paged_opener(req: Any, timeout: float = 10.0) -> _Resp:
                # URLを記録します
                seen_urls.append(req.full_url)
                # 1ページ目と2ページ目を末尾一致で切り替えます
                return _Resp(page1 if req.full_url.endswith("page=1") else page2)

            # ページネーション取得を実行します
            merged = fetch_open_issues_from_github(
                repo_root=tmp_root,
                github_repo="N-Y-Public/marp-slide-mcp",
                urlopen_fn=_paged_opener,
            )
            # 2回リクエストされ97+1=98件のみ返却されることを確認します
            self.assertEqual(len(seen_urls), 2)
            self.assertEqual(len(merged), 98)
            self.assertEqual(merged[-1]["number"], 101)

            # 5. max_pages到達時も100件返る切り詰め状態はERR-SYS-999を送出します
            full_page = [{"number": i, "title": f"Issue {i}", "state": "open", "labels": []} for i in range(1, 101)]
            # max_pages=2で切り詰めエラーを確認します
            with self.assertRaises(ValueError) as ctx_trunc:
                # 毎回100件返すモックで呼び出します
                fetch_open_issues_from_github(
                    repo_root=tmp_root,
                    github_repo="N-Y-Public/marp-slide-mcp",
                    urlopen_fn=lambda _r, timeout=10.0: _Resp(full_page),
                    max_pages=2,
                )
            # エラーコードERR-SYS-999を含むことを確認します
            self.assertIn("ERR-SYS-999", str(ctx_trunc.exception))

            # 6. HTTP 200正常空リストは例外なく[]を返却します
            self.assertEqual(
                fetch_open_issues_from_github(
                    repo_root=tmp_root,
                    github_repo="N-Y-Public/marp-slide-mcp",
                    urlopen_fn=lambda _r, timeout=10.0: _Resp([]),
                ),
                [],
            )


# @test TEST-UT-068
# セッション生存・隔離保護SSOT判定および外部クローズ済み進行中Issue自動解放の単体テストクラスです
class TestReconcileClosedInProgressIssuesUnit(unittest.TestCase):
    # AC-2・AC-3: SSOTヘルパーとreconcile_closed_in_progress_issuesの全保護・解放・冪等性を検証します
    def test_ssot_helpers_and_reconcile_rules(self) -> None:
        # 1. 隔離・非稼働判定SSOTを検証します
        self.assertFalse(is_session_quarantined_or_inactive({"runtime_state": "RUNNING", "quarantined": False}))
        self.assertTrue(is_session_quarantined_or_inactive({"runtime_state": "QUARANTINED"}))
        self.assertTrue(is_session_quarantined_or_inactive({"runtime_state": "RUNNING", "quarantined": True}))
        self.assertTrue(is_session_quarantined_or_inactive({"runtime_state": "IDLE"}))
        self.assertFalse(is_session_quarantined_or_inactive("not-a-dict"))

        # 2. PID解決規則（daemon_in_process時はpid、他はworker_pid優先・未設定時pid、異常値None）を検証します
        self.assertEqual(resolve_session_liveness_pid({"pid_kind": "daemon_in_process", "worker_pid": 999, "pid": 123}), 123)
        self.assertEqual(resolve_session_liveness_pid({"pid_kind": "worker_subprocess", "worker_pid": 456, "pid": 123}), 456)
        self.assertEqual(resolve_session_liveness_pid({"worker_pid": None, "pid": 789}), 789)
        self.assertIsNone(resolve_session_liveness_pid({"worker_pid": True, "pid": 123}))
        self.assertIsNone(resolve_session_liveness_pid({"pid": -1}))

        # 3. is_running_session_aliveの判定整合を検証します
        alive_pids = {5001, 5002, 5003}
        self.assertTrue(is_running_session_alive({"runtime_state": "RUNNING", "worker_pid": 5001, "pid": 99999}, pid_alive_fn=lambda p: p in alive_pids))
        self.assertFalse(is_running_session_alive({"runtime_state": "QUARANTINED", "pid": 5001}, pid_alive_fn=lambda p: p in alive_pids))
        self.assertFalse(is_running_session_alive({"runtime_state": "RUNNING", "worker_pid": 99999, "pid": 5001}, pid_alive_fn=lambda p: p in alive_pids))

        # 4. reconcile_closed_in_progress_issuesの解放・保護・監査上限・冪等性を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 状態ファイルパスを準備します
            state_path = Path(tmp_dir) / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 固定時刻を定義します
            fixed_now = datetime(2026, 12, 22, 8, 30, 0, tzinfo=JST)
            # 混在状態辞書を構築します
            mixed_state: Dict[str, Any] = {
                "in_progress_issues": [41, 42, 43, 44, 45, 46, 52],
                "completed_issues": [45],
                "escalated_issues": [46],
                "active_sessions": [
                    # Issue 41: 自repo死亡RUNNING（解放＋除去対象）
                    {"session_id": "s-41-dead", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 41, "runtime_state": "RUNNING", "pid": 99001},
                    # Issue 41: 隔離済み（runtime_state="QUARANTINED"、監査保護で保持）
                    {"session_id": "s-41-quar", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 41, "runtime_state": "QUARANTINED", "pid": 99002},
                    # Issue 41: 隔離フラグ付きRUNNING（quarantined=True、監査保護で保持）
                    {"session_id": "s-41-quar-flag", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 41, "runtime_state": "RUNNING", "quarantined": True, "pid": 99004},
                    # Issue 41: IDLE状態（監査保護で保持）
                    {"session_id": "s-41-idle", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 41, "runtime_state": "IDLE", "pid": 99003},
                    # Issue 42: 異repo生存RUNNING（HC-78-01/03案A: 横断保護撤廃によりin_progress解放、記録自体は監査保護で保持）
                    {"session_id": "s-42-other-alive", "repo_id": "other/repo", "issue_number": 42, "runtime_state": "RUNNING", "worker_pid": 5002, "pid": 999},
                    # Issue 43: daemon_in_process生存RUNNING（保護）
                    {"session_id": "s-43-inproc-alive", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 43, "runtime_state": "RUNNING", "pid_kind": "daemon_in_process", "worker_pid": None, "pid": 5003},
                    # Issue 44: 孤立in_progress（セッション不在→解放対象）
                ],
                "sandbox_events": [{"action": "EXISTING", "issue_number": 1} for _ in range(199)],
            }
            # 非権威時は一切変更せずログも書込も発生しないことを確認します
            noauth_buf = io.StringIO()
            # 非権威呼出を実行します
            with contextlib.redirect_stderr(noauth_buf):
                noauth_res = reconcile_closed_in_progress_issues(
                    state=mixed_state,
                    open_issue_numbers={52},
                    state_json_path=state_path,
                    open_issues_authoritative=False,
                    now_jst=fixed_now,
                    pid_alive_fn=lambda p: p in alive_pids,
                    verbose=True,
                    cycle_number=1,
                )
            # 変更なし・ログなし・ファイル未作成を確認します
            self.assertEqual(noauth_res["released_count"], 0)
            self.assertEqual(noauth_buf.getvalue(), "")
            self.assertFalse(state_path.exists())

            # 権威あり呼出で41・42・44が解放され、43/45/46/52が保護されることを確認します（HC-78-03案A: 異repoセッション記録自体は保持）
            err_buf = io.StringIO()
            # 権威あり呼出を実行します
            with contextlib.redirect_stderr(err_buf):
                rel_res = reconcile_closed_in_progress_issues(
                    state=mixed_state,
                    open_issue_numbers={52},
                    state_json_path=state_path,
                    open_issues_authoritative=True,
                    now_jst=fixed_now,
                    pid_alive_fn=lambda p: p in alive_pids,
                    verbose=True,
                    cycle_number=4,
                    max_audit_events=200,
                )
            # 解放Issueと維持Issueを確認します
            self.assertEqual(rel_res["released_issues"], [41, 42, 44])
            self.assertEqual(rel_res["state"]["in_progress_issues"], [43, 45, 46, 52])
            # s-41-deadのみ除去され、隔離済み2種・IDLE・異repo生存・in_process生存が保持されることを確認します
            kept_ids = [s["session_id"] for s in rel_res["state"]["active_sessions"]]
            # 保持セッションID一覧が期待どおりであることを確認します
            self.assertEqual(kept_ids, ["s-41-quar", "s-41-quar-flag", "s-41-idle", "s-42-other-alive", "s-43-inproc-alive"])
            # 監査イベント上限200件と末尾3件のactionを確認します（41, 42, 44解放）
            self.assertEqual(len(rel_res["state"]["sandbox_events"]), 200)
            self.assertEqual([ev["action"] for ev in rel_res["state"]["sandbox_events"][-3:]], ["EXTERNALLY_CLOSED_ISSUE_RELEASED", "EXTERNALLY_CLOSED_ISSUE_RELEASED", "EXTERNALLY_CLOSED_ISSUE_RELEASED"])
            # ログ出力にステップ表記が含まれホスト絶対パスが露出しないことを確認します
            self.assertIn("[Cycle #4] [Step 3.6/9: 外部クローズ突合]", err_buf.getvalue())
            self.assertNotIn(str(tmp_dir), err_buf.getvalue())
            # 原子的保存を確認します
            persisted = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(persisted["in_progress_issues"], [43, 45, 46, 52])

            # 再実行（解放0件）で冪等動作（タイムスタンプ・ログ・mtime不変）を確認します
            mtime_before = state_path.stat().st_mtime_ns
            rel_res["state"]["last_updated_at_jst"] = "2026-12-22T01:00:00+09:00"
            idle_buf = io.StringIO()
            # 0件再実行を行います
            with contextlib.redirect_stderr(idle_buf):
                noop_res = reconcile_closed_in_progress_issues(
                    state=rel_res["state"],
                    open_issue_numbers={52},
                    state_json_path=state_path,
                    open_issues_authoritative=True,
                    now_jst=datetime(2026, 12, 22, 9, 0, 0, tzinfo=JST),
                    pid_alive_fn=lambda p: p in alive_pids,
                    verbose=True,
                )
            # 無変更・無ログ・mtime不変を確認します
            self.assertEqual(noop_res["released_count"], 0)
            self.assertEqual(noop_res["state"]["last_updated_at_jst"], "2026-12-22T01:00:00+09:00")
            self.assertEqual(idle_buf.getvalue(), "")
            self.assertEqual(state_path.stat().st_mtime_ns, mtime_before)


# @test TEST-IT-052
# run_master_orchestrator_daemonにおける外部クローズ突合自動解放・次Issue着手・非解放条件の結合テストクラスです
class TestClosedIssueReconcileIntegration(unittest.TestCase):
    # AC-4・AC-5: 正常突合での同一サイクル次Issue進行および全非解放ガード条件を結合検証します
    @unittest.mock.patch("autonomous_daemon.prepare_local_stacked_branch", new=lambda *_a, **_kw: {"active": False, "branch_strategy": "local_stacked", "head_branch": "", "base_branch": "", "base_sha": "", "rollback_branch": "", "rollback_sha": "", "sync_warning": ""})
    def test_daemon_reconciles_closed_issue_and_guards_failures(self) -> None:
        # 最小リポジトリ雛形を作成する内部補助関数です
        def _init_repo(root: Path) -> Path:
            # 既存結合テストの最小リポジトリ構成（テンプレート・backlog・Git初期化）を再利用します
            TestStaleDaemonSessionRecoveryIntegration()._setup_minimal_repo(root)
            # 状態JSONパスを返却します
            return root / "docs" / "reports" / "daemon_state.json"

        # 1. APIが[#52]を正常返却するとIssue 41が同一サイクルで解放されIssue 52が完了することを確認します
        # シミュレーション用分割メトリクス注入対象としてデーモンモジュールを読み込みます
        import autonomous_daemon as _daemon_mod
        # 明示シミュレーションコンテキストを読み込みます
        from _handoff_test_support import explicit_simulated_split_metrics
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            root = Path(tmp_dir)
            # 最小リポジトリ構成を初期化します
            state_path = _init_repo(root)
            # 進行中Issue 41のみが残留した状態JSONを保存します
            state_path.write_text(json.dumps({"in_progress_issues": [41], "active_sessions": []}, ensure_ascii=False), encoding="utf-8")
            # 標準エラー出力捕捉用ストリームを作成します
            err_buf = io.StringIO()
            # 明示シミュレーションおよびGitHub APIモック下でログを捕捉します
            with explicit_simulated_split_metrics(_daemon_mod), mock.patch("autonomous_daemon.fetch_open_issues_from_github", return_value=[{"number": 52, "title": "fix: next issue", "state": "open", "labels": ["bug"], "blocked_by": []}]), contextlib.redirect_stderr(err_buf):
                # 1サイクルだけマスターデーモンを実行します
                res = run_master_orchestrator_daemon(
                    repo_root=root,
                    state_json_path=state_path,
                    max_iterations=1,
                    poll_interval_seconds=0.0,
                    now_jst_provider=lambda _i: datetime(2026, 12, 22, 10, 0, tzinfo=JST),
                    max_concurrent_issues=1,
                    fetch_github_issues=True,
                    allow_builtin_fallback=True,
                    dod_checker=lambda _r, _i: (True, "ok", _sample_dod_ads()),
                    branch_strategy="local_stacked",
                    verbose=True,
                )
            # Issue 52が完了ステータスとなったことを確認します
            self.assertEqual(res["cycle_logs"][0]["status"], "ISSUE_COMPLETED")
            # 処理対象Issue番号が52であることを確認します
            self.assertEqual(res["cycle_logs"][0]["processed_issue"], 52)
            # 外部クローズ突合ログが出力されたことを確認します
            self.assertIn("[Step 3.6/9: 外部クローズ突合]", err_buf.getvalue())

        # 2. HTTP 200正常[]（fetch_open_issues_from_github正常返却）時はHC-76-01案Aで解放されIDLEになります
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートパスを取得します
            root = Path(tmp_dir)
            # 最小リポジトリ構成を初期化します
            state_path = _init_repo(root)
            # 進行中Issue 41のみが残留した状態JSONを保存します
            state_path.write_text(json.dumps({"in_progress_issues": [41], "active_sessions": []}, ensure_ascii=False), encoding="utf-8")
            # HTTP 200正常空リストを返すモック下で実行します
            with mock.patch("autonomous_daemon.fetch_open_issues_from_github", return_value=[]):
                # 1サイクルだけマスターデーモンを実行します
                res_empty_ok = run_master_orchestrator_daemon(
                    repo_root=root,
                    state_json_path=state_path,
                    max_iterations=1,
                    poll_interval_seconds=0.0,
                    now_jst_provider=lambda _i: datetime(2026, 12, 22, 10, 5, tzinfo=JST),
                    max_concurrent_issues=1,
                    fetch_github_issues=True,
                    allow_builtin_fallback=True,
                    verbose=False,
                )
            # 解放後にIDLEステータスとなったことを確認します
            self.assertEqual(res_empty_ok["cycle_logs"][0]["status"], "IDLE")
            # in_progress_issuesが空になったことを確認します
            self.assertEqual(res_empty_ok["state"]["in_progress_issues"], [])

        # 3. API例外・ページ切り詰め例外時は誤解放せずIssue 41を保持します
        for exc_obj in (RuntimeError("api down"), ValueError("[ERR-SYS-999] truncated")):
            # 一時ディレクトリを作成します
            with tempfile.TemporaryDirectory() as tmp_dir:
                # ルートパスを取得します
                root = Path(tmp_dir)
                # 最小リポジトリ構成を初期化します
                state_path = _init_repo(root)
                # 進行中Issue 41が残留した状態JSONを保存します
                state_path.write_text(json.dumps({"in_progress_issues": [41], "active_sessions": []}, ensure_ascii=False), encoding="utf-8")
                # 例外を送出するモック下で実行します
                with mock.patch("autonomous_daemon.fetch_open_issues_from_github", side_effect=exc_obj):
                    # 1サイクルだけマスターデーモンを実行します
                    res_err = run_master_orchestrator_daemon(
                        repo_root=root,
                        state_json_path=state_path,
                        max_iterations=1,
                        poll_interval_seconds=0.0,
                        now_jst_provider=lambda _i: datetime(2026, 12, 22, 10, 10, tzinfo=JST),
                        max_concurrent_issues=1,
                        fetch_github_issues=True,
                        allow_builtin_fallback=True,
                        verbose=False,
                    )
                # 並行上限待機ステータスが維持されることを確認します
                self.assertEqual(res_err["cycle_logs"][0]["status"], "CONCURRENCY_LIMIT_REACHED")
                # Issue 41が誤解放されずに保持されることを確認します
                self.assertEqual(res_err["state"]["in_progress_issues"], [41])

        # 4. --no-github-fetch・ローカルissues=[]・github_fetcher=[]・生存PIDあり時は誤解放しません
        for mode_name in ("no_fetch", "local_empty", "custom_empty", "alive_pid"):
            # 一時ディレクトリを作成します
            with tempfile.TemporaryDirectory() as tmp_dir:
                # ルートパスを取得します
                root = Path(tmp_dir)
                # 最小リポジトリ構成を初期化します
                state_path = _init_repo(root)
                # alive_pidモード時のみ生存中RUNNINGセッションを配置します
                sess_list = (
                    [{"session_id": "alive-41", "repo_id": "N-Y-Public/marp-slide-mcp", "issue_number": 41, "runtime_state": "RUNNING", "pid": os.getpid()}]
                    if mode_name == "alive_pid"
                    else []
                )
                # 進行中Issue 41が残留した状態JSONを保存します
                state_path.write_text(json.dumps({"in_progress_issues": [41], "active_sessions": sess_list}, ensure_ascii=False), encoding="utf-8")
                # GitHub Open Issue APIモック下で各ガード条件を実行します
                with mock.patch("autonomous_daemon.fetch_open_issues_from_github", return_value=[{"number": 52, "title": "other", "state": "open", "labels": [], "blocked_by": []}]):
                    # 1サイクルだけマスターデーモンを実行します
                    res_guard = run_master_orchestrator_daemon(
                        repo_root=root,
                        state_json_path=state_path,
                        issues=[] if mode_name == "local_empty" else None,
                        github_fetcher=(lambda: []) if mode_name == "custom_empty" else None,
                        max_iterations=1,
                        poll_interval_seconds=0.0,
                        now_jst_provider=lambda _i: datetime(2026, 12, 22, 10, 15, tzinfo=JST),
                        max_concurrent_issues=1,
                        fetch_github_issues=(mode_name != "no_fetch"),
                        allow_builtin_fallback=True,
                        pid_alive_fn=lambda p: p == os.getpid(),
                        verbose=False,
                    )
                # 並行上限待機ステータスが維持されることを確認します
                self.assertEqual(res_guard["cycle_logs"][0]["status"], "CONCURRENCY_LIMIT_REACHED", mode_name)
                # Issue 41が誤解放されずに保持されることを確認します
                self.assertEqual(res_guard["state"]["in_progress_issues"], [41], mode_name)


# テストスクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    # unittestメインランナーを実行します
    unittest.main()
