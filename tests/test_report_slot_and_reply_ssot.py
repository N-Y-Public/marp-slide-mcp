#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec REQ-FNC-013-AC33 REQ-FNC-014-AC22
"""PBI-067 日報・週報スロット衝突解消および未記入マーカー・slotキーSSOT統一の回帰テスト。

対象テストID:
  - TEST-UT-052: generate_reports.py SSOTヘルパー群・resolve_daily_slot 境界検証
  - TEST-UT-053: _parse_report_file(slot正本)・append_report_reply_and_sync_state・check_and_emit_scheduled_reports 単体検証
  - TEST-IT-042: 水曜16:00/18:00スロット統合・過去状態保護・GUI返答反映連携結合検証
  - TEST-ST-055: 循環インポート非発生・Q-09衛生総合検証
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 日時およびタイムゾーン計算モジュールをインポートします
from datetime import datetime, timedelta, timezone
# JSON設定ファイル読み書きモジュールをインポートします
import json
# OS操作（シンボリックリンク等）モジュールをインポートします
import os
# 正規表現モジュールをインポートします
import re
# 別プロセスインポート検査用のサブプロセスモジュールをインポートします
import subprocess
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ作成モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# ファイルパス操作モジュールをインポートします
from pathlib import Path

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scripts ディレクトリをモジュール検索パスへ追加します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# 検索パスへ未登録の場合のみ先頭へ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # scripts ディレクトリを追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象モジュールをインポートします
import autonomous_daemon  # noqa: E402
import autonomous_gui_server  # noqa: E402
import generate_reports  # noqa: E402

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))


# 一時リポジトリにテンプレートと設定ファイルを配置する共通補助関数です
def _prepare_temp_repo(root: Path, also_emit_daily_report: bool = True) -> dict:
    # テンプレートディレクトリを作成します
    (root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # バックログdoneディレクトリを作成します
    (root / "docs" / "backlog" / "done").mkdir(parents=True, exist_ok=True)
    # スクリプト設定ディレクトリを作成します
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    # 正本の日報テンプレートをコピーします
    daily_tpl = REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md"
    # 一時環境へ書き込みます
    (root / "docs" / "templates" / "tpl_96_daily_report.md").write_text(
        daily_tpl.read_text(encoding="utf-8"), encoding="utf-8"
    )
    # 正本の週報テンプレートをコピーします
    weekly_tpl = REPO_ROOT / "docs" / "templates" / "tpl_97_weekly_report.md"
    # 一時環境へ書き込みます
    (root / "docs" / "templates" / "tpl_97_weekly_report.md").write_text(
        weekly_tpl.read_text(encoding="utf-8"), encoding="utf-8"
    )
    # 実設定ファイルを読み込んで複製します
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # 週報付随日報生成フラグを指定値へ設定します
    cfg.setdefault("weekly_report", {})["also_emit_daily_report"] = also_emit_daily_report
    # 一時環境の設定ファイルとして書き出します
    (root / "scripts" / "autonomous_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # 適用した設定辞書を返却します
    return cfg


# @test TEST-UT-052
# generate_reports.py のSSOTヘルパー群と resolve_daily_slot 境界異常系を検証するテストクラスです
class TestReportSsotHelpersAndSlotResolution(unittest.TestCase):
    # 種別別マーカー取得と未知種別 ERR-VAL-006 拒否を検証します
    def test_feedback_marker_helpers_and_invalid_report_type(self) -> None:
        # 日報の未記入マーカー正本文字列を確認します
        self.assertEqual(
            generate_reports.get_unfilled_feedback_marker("daily"),
            "- **メンテナー指示:** 【未記入】",
        )
        # 週報の未記入マーカー正本文字列を確認します
        self.assertEqual(
            generate_reports.get_unfilled_feedback_marker("weekly"),
            "- **返答・指示メモ:** 【未記入】",
        )
        # 日報の記録済み見出し行を確認します
        self.assertEqual(
            generate_reports.get_filled_feedback_marker("daily"),
            "- **メンテナー指示:** GUI経由で記録済み",
        )
        # 週報の記録済み見出し行を確認します
        self.assertEqual(
            generate_reports.get_filled_feedback_marker("weekly"),
            "- **返答・指示メモ:** GUI経由で記録済み",
        )
        # 未知種別はすべてのSSOTヘルパーで ERR-VAL-006 を送出することを確認します
        for bad_type in ("monthly", "", "unknown"):
            # get_unfilled_feedback_marker の拒否を確認します
            with self.assertRaises(ValueError) as ctx_u:
                generate_reports.get_unfilled_feedback_marker(bad_type)
            self.assertIn("ERR-VAL-006", str(ctx_u.exception))
            # get_filled_feedback_marker の拒否を確認します
            with self.assertRaises(ValueError) as ctx_f:
                generate_reports.get_filled_feedback_marker(bad_type)
            self.assertIn("ERR-VAL-006", str(ctx_f.exception))
            # report_has_reply の拒否を確認します
            with self.assertRaises(ValueError) as ctx_r:
                generate_reports.report_has_reply("", bad_type)
            self.assertIn("ERR-VAL-006", str(ctx_r.exception))

    # find_feedback_section_span と extract_feedback_section の各境界条件を検証します
    def test_feedback_section_span_and_extraction_boundaries(self) -> None:
        # 空文字・見出し不在時は None / 空文字となることを確認します
        self.assertIsNone(generate_reports.find_feedback_section_span(""))
        self.assertEqual(generate_reports.extract_feedback_section("# タイトルのみ\n本文\n"), "")
        # コードフェンス・HTMLコメント内の偽見出しを無視し後続見出し手前で終端することを確認します
        doc = (
            "# レポート\n"
            "```markdown\n"
            "## 5. メンテナーコメント記入欄 (偽)\n"
            "fake\n"
            "```\n"
            "<!--\n"
            "## 5. メンテナーコメント記入欄 (コメントアウト)\n"
            "-->\n"
            "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
            "<!-- 例: [APPROVE: PBI-001] -->\n"
            "> ※引用ガイド行\n"
            "- **メンテナー指示:** 【未記入】\n"
            "## 7. 付録\n"
            "後続本文\n"
        )
        # 文字オフセット範囲を算出します
        span = generate_reports.find_feedback_section_span(doc)
        # 範囲が検出されることを確認します
        self.assertIsNotNone(span)
        # 実セクション本体をスライス取得します
        raw_sec = doc[span[0]:span[1]]
        # 偽見出しや後続章が含まれないことを確認します
        self.assertNotIn("fake", raw_sec)
        self.assertNotIn("後続本文", raw_sec)
        self.assertIn("- **メンテナー指示:** 【未記入】", raw_sec)
        # 抽出済み本文からコメントと引用ガイド行が除外されることを確認します
        cleaned = generate_reports.extract_feedback_section(doc)
        self.assertNotIn("APPROVE: PBI-001", cleaned)
        self.assertNotIn("引用ガイド行", cleaned)
        self.assertIn("- **メンテナー指示:** 【未記入】", cleaned)
        # 同一行に閉じたコメントと2つ目の未閉じコメントが続く場合でも次行の偽見出しを無視することを確認します
        multi_comment_doc = (
            "# レポート\n"
            "<!-- c1 --> 本文 <!-- c2未閉じ\n"
            "## 5. メンテナーコメント記入欄 (偽)\n"
            "fake\n"
            "-->\n"
            "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
            "- **メンテナー指示:** 【未記入】\n"
        )
        # 文字オフセット範囲を算出します
        multi_span = generate_reports.find_feedback_section_span(multi_comment_doc)
        # 正しい見出し側が選ばれ偽見出しの本文を含まないことを確認します
        self.assertIsNotNone(multi_span)
        multi_sec = multi_comment_doc[multi_span[0]:multi_span[1]]
        self.assertNotIn("fake", multi_sec)
        self.assertIn("- **メンテナー指示:** 【未記入】", multi_sec)

    # report_has_reply の未返答/返答あり各境界ケースを検証します
    def test_report_has_reply_boundary_cases(self) -> None:
        # 引用ガイド行と未記入マーカー行のみの週報は未返答 False を確認します
        unfilled_weekly = (
            "## 6. メンテナー・マネジメントコメント記入欄 (Maintainer Feedback)\n"
            "> ※GUIダッシュボードまたは直接編集で、承認できます。\n"
            "<!-- ガイド -->\n"
            "- **返答・指示メモ:** 【未記入】\n"
        )
        self.assertFalse(generate_reports.report_has_reply(unfilled_weekly, "weekly"))
        # 空ラベル行のみの日報は未返答 False を確認します
        empty_label_daily = (
            "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
            "- **メンテナー指示:**\n"
        )
        self.assertFalse(generate_reports.report_has_reply(empty_label_daily, "daily"))
        # 未記入行の外（本文）に「GUI返答」の文字があっても未返答 False を確認します
        gui_word_outside = (
            "## 1. サマリー\n"
            "GUI返答機能の修正を実施しました。\n"
            "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
            "- **メンテナー指示:** 【未記入】\n"
        )
        self.assertFalse(generate_reports.report_has_reply(gui_word_outside, "daily"))
        # 未記入行を残したまま末尾へ手動指示行が追記されていれば保護対象 True を確認します
        manual_appended = (
            "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
            "- **メンテナー指示:** 【未記入】\n"
            "- **メンテナー指示:** [APPROVE: HC-001]\n"
        )
        self.assertTrue(generate_reports.report_has_reply(manual_appended, "daily"))
        # 返答本文中に「【未記入】」語句が含まれていても解消済みなら True を確認します
        token_in_reply = (
            "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
            "- **メンテナー指示:** GUI経由で記録済み\n"
            "- **[2026-12-20 16:30 JST | GUI返答 (ROLE-MAINTAINER)]:** 【未記入】の表記問題を確認済み\n"
        )
        self.assertTrue(generate_reports.report_has_reply(token_in_reply, "daily"))

    # resolve_daily_slot の正常系・カスタム設定・異常系 ERR-VAL-006 を検証します
    def test_resolve_daily_slot_validation_and_custom_mapping(self) -> None:
        # 標準設定での解決を確認します
        cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        self.assertEqual(generate_reports.resolve_daily_slot("07:30", cfg), ("morning", "AM", "朝刊", "07:30"))
        self.assertEqual(generate_reports.resolve_daily_slot("11:50", cfg), ("midday", "MD", "昼刊", "11:50"))
        self.assertEqual(generate_reports.resolve_daily_slot("16:00", cfg), ("evening", "PM", "夕刊", "18:00"))
        self.assertEqual(generate_reports.resolve_daily_slot("18:00", cfg), ("evening", "PM", "夕刊", "18:00"))
        self.assertEqual(generate_reports.resolve_daily_slot("09:59", cfg), ("morning", "AM", "朝刊", "07:30"))
        self.assertEqual(generate_reports.resolve_daily_slot("14:59", cfg), ("midday", "MD", "昼刊", "11:50"))
        self.assertEqual(generate_reports.resolve_daily_slot("23:59", cfg), ("evening", "PM", "夕刊", "18:00"))
        # カスタム slot_mapping の正常解決を確認します
        custom_cfg = {"daily_report": {"slot_mapping": {"08:15": {"slot": "morning", "code": "AM", "label": "早朝"}}}}
        self.assertEqual(generate_reports.resolve_daily_slot(" 08:15 ", custom_cfg), ("morning", "AM", "早朝", "08:15"))
        # 不正な時刻文字列・非文字列はすべて ERR-VAL-006 を送出することを確認します
        for bad_time in ("99:99", "24:00", "12:60", "invalid", "", "   ", None, 123):
            with self.assertRaises(ValueError) as ctx:
                generate_reports.resolve_daily_slot(bad_time, cfg)  # type: ignore[arg-type]
            self.assertIn("ERR-VAL-006", str(ctx.exception))
        # 不正な slot_mapping エントリは ERR-VAL-006 を送出することを確認します
        bad_cfg_non_dict = {"daily_report": {"slot_mapping": {"08:15": "invalid"}}}
        with self.assertRaises(ValueError) as ctx_b1:
            generate_reports.resolve_daily_slot("08:15", bad_cfg_non_dict)
        self.assertIn("ERR-VAL-006", str(ctx_b1.exception))
        bad_cfg_missing = {"daily_report": {"slot_mapping": {"08:15": {"slot": "morning", "code": ""}}}}
        with self.assertRaises(ValueError) as ctx_b2:
            generate_reports.resolve_daily_slot("08:15", bad_cfg_missing)
        self.assertIn("ERR-VAL-006", str(ctx_b2.exception))


# @test TEST-UT-053
# @test TEST-IT-042
# 水曜16:00/18:00衝突解消・GUI返答セクション内限定置換・slotキー正本化の結合・単体テストクラスです
class TestReportSlotIntegrationAndGuiReplySync(unittest.TestCase):
    # 水曜16:00発行→GUI返答→18:00再実行で上書き消失せず状態と完全一致することを検証します
    def test_wednesday_1600_reply_survives_1800_and_ssot_keys_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _prepare_temp_repo(root, also_emit_daily_report=True)
            state = autonomous_daemon.normalize_daemon_state({})
            # 水曜 2026-11-04 16:00 JST で定時レポートを発行します
            res_1600 = autonomous_daemon.check_and_emit_scheduled_reports(
                repo_root=root, state=state, now_jst=datetime(2026, 11, 4, 16, 0, tzinfo=JST)
            )
            state = res_1600["state"]
            # 16:00 時点で週報キーと正規夕刊キー 18:00 の双方が記録されることを確認します
            self.assertIn("2026-11-04_16:00_weekly", state["emitted_reports"])
            self.assertIn("2026-11-04_18:00_daily", state["emitted_reports"])
            self.assertIn("docs/reports/weekly/2026-W45_weekly_report.md", res_1600["generated_files"])
            self.assertIn("docs/reports/daily/2026-11-04_evening.md", res_1600["generated_files"])
            # 生成された夕刊の schedule_time_jst が正規化値 18:00 であることを確認します
            evening_path = root / "docs" / "reports" / "daily" / "2026-11-04_evening.md"
            self.assertIn('schedule_time_jst: "18:00"', evening_path.read_text(encoding="utf-8"))
            # 16:30 に GUI から夕刊へ返答コメントを保存します
            reply_res = autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261104-PM",
                comment_text="[APPROVE: HC-073-01] 水曜夕刊の指示を確認",
                now_jst=datetime(2026, 11, 4, 16, 30, tzinfo=JST),
            )
            self.assertEqual(reply_res["reply_status"], "replied")
            # 返答後の state を読み込み直して 18:00 JST サイクルを実行します
            state_path = root / "docs" / "reports" / "daemon_state.json"
            state_after_reply = json.loads(state_path.read_text(encoding="utf-8"))
            state_after_reply["emitted_reports"] = state["emitted_reports"]
            res_1800 = autonomous_daemon.check_and_emit_scheduled_reports(
                repo_root=root, state=state_after_reply, now_jst=datetime(2026, 11, 4, 18, 0, tzinfo=JST)
            )
            # 18:00 での新規生成が0件であり、夕刊の返答コメントと未記入解消が保持されることを確認します
            self.assertEqual(res_1800["generated_files"], [])
            evening_after = evening_path.read_text(encoding="utf-8")
            self.assertIn("水曜夕刊の指示を確認", evening_after)
            self.assertIn("- **メンテナー指示:** GUI経由で記録済み", evening_after)
            self.assertNotIn("- **メンテナー指示:** 【未記入】", evening_after)
            self.assertEqual(res_1800["state"]["report_replies"]["DR-20261104-PM"]["reply_status"], "replied")

    # 水曜18:05初回起動・過去状態移行時の既返答保護・also_emit_daily_report=false を検証します
    def test_first_boot_after_1800_legacy_state_protection_and_flag_false(self) -> None:
        # 1. 水曜 18:05 初回起動で週報処理が直前生成の夕刊を上書きしないことを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _prepare_temp_repo(root, also_emit_daily_report=True)
            # 既存 evening.md を上書きしない確認のため generate_daily_and_weekly_reports の呼出履歴を記録します
            calls = []
            orig_fn = autonomous_daemon.generate_daily_and_weekly_reports

            def _spy_generate(*args, **kwargs):
                calls.append((kwargs.get("time_jst"), kwargs.get("report_mode")))
                return orig_fn(*args, **kwargs)

            autonomous_daemon.generate_daily_and_weekly_reports = _spy_generate
            try:
                res = autonomous_daemon.check_and_emit_scheduled_reports(
                    repo_root=root,
                    state=autonomous_daemon.normalize_daemon_state({}),
                    now_jst=datetime(2026, 11, 4, 18, 5, tzinfo=JST),
                )
            finally:
                autonomous_daemon.generate_daily_and_weekly_reports = orig_fn
            # 18:00 日報は1回だけ、16:00 週報は mode="weekly" で呼ばれることを確認します
            self.assertIn(("18:00", "daily"), calls)
            self.assertIn(("16:00", "weekly"), calls)
            self.assertNotIn(("16:00", "both"), calls)
            self.assertIn("2026-11-04_18:00_daily", res["state"]["emitted_reports"])
            self.assertIn("2026-11-04_16:00_weekly", res["state"]["emitted_reports"])

        # 2. 過去状態（16:00_weekly のみ記録・18:00_daily 未記録・既返答 evening.md 存在）での保護を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _prepare_temp_repo(root, also_emit_daily_report=True)
            generate_reports.generate_daily_and_weekly_reports(root, "2026-11-04", "16:00", "both")
            autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261104-PM",
                comment_text="旧状態からの保護対象コメント",
                now_jst=datetime(2026, 11, 4, 16, 45, tzinfo=JST),
            )
            legacy_state = autonomous_daemon.normalize_daemon_state(
                {"emitted_reports": ["2026-11-04_07:30_daily", "2026-11-04_11:50_daily", "2026-11-04_16:00_weekly"]}
            )
            res_legacy = autonomous_daemon.check_and_emit_scheduled_reports(
                repo_root=root, state=legacy_state, now_jst=datetime(2026, 11, 4, 18, 0, tzinfo=JST)
            )
            # 上書きされず 18:00_daily が補完登録されることを確認します
            self.assertEqual(res_legacy["generated_files"], [])
            self.assertIn("2026-11-04_18:00_daily", res_legacy["state"]["emitted_reports"])
            self.assertIn(
                "旧状態からの保護対象コメント",
                (root / "docs" / "reports" / "daily" / "2026-11-04_evening.md").read_text(encoding="utf-8"),
            )

        # 3. also_emit_daily_report: false 時は16:00で週報のみ、18:00で夕刊1回のみ発行されることを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _prepare_temp_repo(root, also_emit_daily_report=False)
            auto_res = generate_reports.generate_daily_and_weekly_reports(root, "2026-11-04", "16:00", "auto")
            self.assertFalse(auto_res["daily_emitted"])
            self.assertTrue(auto_res["weekly_emitted"])
            self.assertIsNone(auto_res["daily_schedule_time_jst"])
            st_flag = autonomous_daemon.normalize_daemon_state({})
            r16 = autonomous_daemon.check_and_emit_scheduled_reports(
                repo_root=root, state=st_flag, now_jst=datetime(2026, 11, 4, 16, 0, tzinfo=JST)
            )
            self.assertIn("docs/reports/weekly/2026-W45_weekly_report.md", r16["generated_files"])
            self.assertNotIn("docs/reports/daily/2026-11-04_evening.md", r16["generated_files"])
            self.assertNotIn("2026-11-04_18:00_daily", r16["state"]["emitted_reports"])
            r18 = autonomous_daemon.check_and_emit_scheduled_reports(
                repo_root=root, state=r16["state"], now_jst=datetime(2026, 11, 4, 18, 0, tzinfo=JST)
            )
            self.assertIn("docs/reports/daily/2026-11-04_evening.md", r18["generated_files"])
            self.assertIn("2026-11-04_18:00_daily", r18["state"]["emitted_reports"])

    # 日報・週報の未返答/返答後判定、slot正本解決、セクション内限定置換、他種別元ラベル保持を検証します
    def test_gui_parse_slot_and_section_scoped_reply_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _prepare_temp_repo(root, also_emit_daily_report=True)
            generate_reports.generate_daily_and_weekly_reports(root, "2026-12-20", "07:30", "daily")
            generate_reports.generate_daily_and_weekly_reports(root, "2026-12-16", "16:00", "weekly")
            daily_path = root / "docs" / "reports" / "daily" / "2026-12-20_morning.md"
            weekly_path = root / "docs" / "reports" / "weekly" / "2026-W51_weekly_report.md"

            # 1. 返答前は日報・週報ともに replied でないことを確認します（週報の引用ガイド行に惑わされないこと）
            parsed_d_before = autonomous_gui_server._parse_report_file(daily_path, root, "daily", {})
            parsed_w_before = autonomous_gui_server._parse_report_file(weekly_path, root, "weekly", {})
            self.assertNotEqual(parsed_d_before["reply_status"], "replied")
            self.assertNotEqual(parsed_w_before["reply_status"], "replied")
            self.assertEqual(parsed_d_before["slot_label"], "朝刊 07:30 JST")

            # 2. 日報本文へ引用マーカーを仕込み、GUI返答が本文側を破壊せずコメント欄内のみ置換することを確認します
            daily_with_quote = daily_path.read_text(encoding="utf-8").replace(
                "## 1. ハイライト・サマリー",
                "引用例: `- **メンテナー指示:** 【未記入】`\n\n## 1. ハイライト・サマリー",
                1,
            )
            daily_path.write_text(daily_with_quote, encoding="utf-8")
            autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261220-AM",
                comment_text="本文に【未記入】の語句が残っていても返答済み判定されること",
                now_jst=datetime(2026, 12, 20, 8, 0, tzinfo=JST),
            )
            after_daily_text = daily_path.read_text(encoding="utf-8")
            self.assertIn("引用例: `- **メンテナー指示:** 【未記入】`", after_daily_text)
            sec_span = generate_reports.find_feedback_section_span(after_daily_text)
            self.assertIsNotNone(sec_span)
            self.assertNotIn("- **メンテナー指示:** 【未記入】", after_daily_text[sec_span[0]:sec_span[1]])
            self.assertIn("- **メンテナー指示:** GUI経由で記録済み", after_daily_text[sec_span[0]:sec_span[1]])
            # state["report_replies"] 空状態でも replied と判定されることを確認します
            parsed_d_after = autonomous_gui_server._parse_report_file(daily_path, root, "daily", {})
            self.assertEqual(parsed_d_after["reply_status"], "replied")

            # 3. 週報も GUI 返答後に未記入マーカーが解消され state 空でも replied となることを確認します
            autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=root,
                report_id="WR-2026-W51",
                comment_text="週次報告を確認しました。",
                now_jst=datetime(2026, 12, 16, 16, 30, tzinfo=JST),
            )
            after_weekly_text = weekly_path.read_text(encoding="utf-8")
            self.assertNotIn("- **返答・指示メモ:** 【未記入】", after_weekly_text)
            self.assertIn("- **返答・指示メモ:** GUI経由で記録済み", after_weekly_text)
            parsed_w_after = autonomous_gui_server._parse_report_file(weekly_path, root, "weekly", {})
            self.assertEqual(parsed_w_after["reply_status"], "replied")

            # 4. 他種別フォールバック置換時に元のラベルが保持されることを確認します
            mixed_daily = root / "docs" / "reports" / "daily" / "2026-12-21_midday.md"
            mixed_daily.write_text(
                "---\n"
                'report_id: "DR-20261221-MD"\n'
                'report_type: "daily"\n'
                'slot: "midday"\n'
                "---\n\n"
                "## 5. メンテナーコメント記入欄 (Maintainer Feedback)\n"
                "- **返答・指示メモ:** 【未記入】\n"
                "## 7. 後続メモ\n残す行\n",
                encoding="utf-8",
            )
            autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261221-MD",
                comment_text="初回フォールバック返答",
                now_jst=datetime(2026, 12, 21, 12, 0, tzinfo=JST),
            )
            autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=root,
                report_id="DR-20261221-MD",
                comment_text="2回目追記返答",
                now_jst=datetime(2026, 12, 21, 12, 5, tzinfo=JST),
            )
            mixed_text = mixed_daily.read_text(encoding="utf-8")
            self.assertIn("- **返答・指示メモ:** GUI経由で記録済み", mixed_text)
            self.assertNotIn("- **返答・指示メモ:** 【未記入】", mixed_text)
            self.assertLess(mixed_text.index("2回目追記返答"), mixed_text.index("## 7. 後続メモ"))

            # 5. report_id が末尾コード推定できないカスタム値でも Frontmatter slot キーと旧 slot_code から解決することを確認します
            custom_slot_file = root / "docs" / "reports" / "daily" / "custom_evening.md"
            custom_slot_file.write_text(
                "---\n"
                'report_id: "CUSTOM-EVENING"\n'
                'report_type: "daily"\n'
                'slot: "evening"\n'
                "---\n\n## 5. メンテナーコメント記入欄\n- **メンテナー指示:** 【未記入】\n",
                encoding="utf-8",
            )
            self.assertEqual(
                autonomous_gui_server._parse_report_file(custom_slot_file, root, "daily", {})["slot_label"],
                "夕刊 18:00 JST",
            )
            legacy_slot_file = root / "docs" / "reports" / "daily" / "legacy_midday.md"
            legacy_slot_file.write_text(
                "---\n"
                'report_id: "LEGACY-MIDDAY"\n'
                'report_type: "daily"\n'
                'slot_code: "MD"\n'
                "---\n\n## 5. メンテナーコメント記入欄\n- **メンテナー指示:** 【未記入】\n",
                encoding="utf-8",
            )
            self.assertEqual(
                autonomous_gui_server._parse_report_file(legacy_slot_file, root, "daily", {})["slot_label"],
                "昼刊 11:50 JST",
            )

    # シンボリックリンクによる daily_dir 外脱出時は境界チェックで誤読込されないことを検証します
    def test_daily_dir_symlink_escape_is_ignored(self) -> None:
        if os.name == "nt":
            self.skipTest("POSIXシンボリックリンク境界テストのためスキップ")
        with tempfile.TemporaryDirectory() as tmp_dir, tempfile.TemporaryDirectory() as outside_dir:
            root = Path(tmp_dir)
            _prepare_temp_repo(root, also_emit_daily_report=True)
            daily_dir = root / "docs" / "reports" / "daily"
            daily_dir.mkdir(parents=True, exist_ok=True)
            outside_file = Path(outside_dir) / "outside_morning.md"
            outside_file.write_text(
                "## 5. メンテナーコメント記入欄\n- **メンテナー指示:** GUI経由で記録済み\n",
                encoding="utf-8",
            )
            (daily_dir / "2026-11-04_morning.md").symlink_to(outside_file)
            self.assertFalse((daily_dir / "2026-11-04_morning.md").resolve().is_relative_to(daily_dir.resolve()))
            # 脱出リンク先を既返答と誤認せず書込前境界検証で ERR-VAL-006 遮断されることを確認します
            original_outside = outside_file.read_text(encoding="utf-8")
            with self.assertRaises(ValueError) as ctx_sym:
                autonomous_daemon.check_and_emit_scheduled_reports(
                    repo_root=root,
                    state=autonomous_daemon.normalize_daemon_state({}),
                    now_jst=datetime(2026, 11, 4, 8, 0, tzinfo=JST),
                )
            self.assertIn("ERR-VAL-006", str(ctx_sym.exception))
            self.assertEqual(outside_file.read_text(encoding="utf-8"), original_outside)


# @test TEST-ST-055
# 循環インポート非発生およびQ-09衛生を検証する総合テストクラスです
class TestReportSsotCircularImportAndHygiene(unittest.TestCase):
    # 別プロセスで異なる順序のインポートを実行し循環インポートが0件であることを検証します
    def test_no_circular_imports_with_ssot_dependencies(self) -> None:
        import_orders = [
            "import generate_reports, autonomous_daemon, autonomous_gui_server",
            "import autonomous_gui_server, autonomous_daemon, generate_reports",
            "import autonomous_daemon, autonomous_gui_server, generate_reports",
        ]
        for stmt in import_orders:
            proc = subprocess.run(
                [sys.executable, "-c", stmt],
                cwd=str(SCRIPTS_DIR),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"循環インポートまたは読込失敗: {stmt}\n{proc.stderr}")

    # 変更・追加対象ファイルにホスト絶対パスおよびハングル文字が混入していないことを検証します
    def test_q09_hygiene_on_changed_files(self) -> None:
        hangul_re = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
        # 自身を単純リテラルにせず検査パターンを組み立てます
        host_abs_re = re.compile(r"(?:/Users/[A-Za-z0-9._-]+/|C:\\Users\\[A-Za-z0-9._-]+\\)")
        targets = [
            REPO_ROOT / "scripts" / "generate_reports.py",
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "autonomous_gui_server.py",
            Path(__file__).resolve(),
        ]
        for target in targets:
            text = target.read_text(encoding="utf-8")
            self.assertIsNone(hangul_re.search(text), f"ハングル文字を検出: {target.name}")
            self.assertIsNone(host_abs_re.search(text), f"ホスト絶対パスを検出: {target.name}")


# スクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    unittest.main()
