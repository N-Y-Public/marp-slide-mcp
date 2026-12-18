"""Issue #60: 日報ローカルスタック順一覧・HUMAN-CHECK統合・git diff連携・非同期スタック指示の単体・結合・総合テストモジュールです。"""

# JSON操作モジュールをインポートします
import json
# OS操作モジュールをインポートします
import os
# 正規表現モジュールをインポートします
import re
# サブプロセス実行モジュールをインポートします
import subprocess
# システムパス操作モジュールをインポートします
import sys
# 一時ディレクトリ作成モジュールをインポートします
import tempfile
# 日時およびタイムゾーンモジュールをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 単体テストフレームワークをインポートします
import unittest

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parents[1]
# スクリプトディレクトリを解決します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# スクリプトディレクトリが検索パス未登録の場合のみ先頭へ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # モジュール検索パスへスクリプトディレクトリを追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象の日報生成モジュールをインポートします
import generate_reports  # noqa: E402
# テスト対象のオーケストレーターモジュールをインポートします
import autonomous_dev_loop  # noqa: E402
# テスト対象のデーモンモジュールをインポートします
import autonomous_daemon  # noqa: E402
# テスト対象の監視GUIサーバーモジュールをインポートします
import autonomous_gui_server  # noqa: E402

# 日本標準時（JST）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))
# ホスト固有絶対パス検出正規表現です（文字列連結で直書きを回避します）
HOST_PATH_PATTERN = re.compile(
    "(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[Uu]sers\\[A-Za-z0-9_.-]+" + ")"
)
# ハングル文字検出正規表現です
HANGUL_PATTERN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")


# 一時ディレクトリへテンプレートと設定ファイルを複製しGit初期化を行うテストヘルパー関数です
def _init_temp_report_repo(tmp_root: Path, init_git: bool = True) -> None:
    # 必須ディレクトリを作成します
    for rel_dir in (
        "docs/templates",
        "docs/reports/daily",
        "docs/reports/weekly",
        "docs/reports/pr_drafts",
        "docs/reports/handoff",
        "docs/backlog/todo",
        "docs/backlog/in_progress",
        "docs/backlog/done",
        "scripts",
    ):
        # ディレクトリを再帰作成します
        (tmp_root / rel_dir).mkdir(parents=True, exist_ok=True)
    # 必須テンプレートファイルを複製します
    for tpl_name in ("tpl_96_daily_report.md", "tpl_97_weekly_report.md", "tpl_98_pbi_template.md"):
        # 元テンプレートパスを構築します
        src_tpl = REPO_ROOT / "docs" / "templates" / tpl_name
        # 実在する場合のみコピーします
        if src_tpl.is_file():
            # UTF-8で書き出します
            (tmp_root / "docs" / "templates" / tpl_name).write_text(src_tpl.read_text(encoding="utf-8"), encoding="utf-8")
    # 実リポジトリの autonomous_config.json を複製します
    cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
    # 設定JSONを書き出します
    (tmp_root / "scripts" / "autonomous_config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    # .gitignore を複製します
    (tmp_root / ".gitignore").write_text((REPO_ROOT / ".gitignore").read_text(encoding="utf-8"), encoding="utf-8")
    # Git初期化が不要な場合はここで終了します
    if not init_git:
        # 呼び出し元へ戻ります
        return
    # mainブランチでGitリポジトリを初期化します
    subprocess.run(["git", "init", "-b", "main"], cwd=str(tmp_root), check=True, capture_output=True)
    # 公開用コミッター名を設定します
    subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(tmp_root), check=True, capture_output=True)
    # 公開用noreplyメールアドレスを設定します
    subprocess.run(["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"], cwd=str(tmp_root), check=True, capture_output=True)
    # 初期READMEを作成します
    (tmp_root / "README.md").write_text("# Temp Repo\n", encoding="utf-8")
    # 初期ファイルをステージングします
    subprocess.run(["git", "add", "."], cwd=str(tmp_root), check=True, capture_output=True)
    # 初期コミットを作成します
    subprocess.run(["git", "commit", "-m", "[A-Plan]docs: init temp repo"], cwd=str(tmp_root), check=True, capture_output=True)


# 一時Gitリポジトリで現在HEADの40桁SHAを取得する補助関数です
def _git_head_sha(repo_root: Path) -> str:
    # rev-parse HEAD を実行します
    proc = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_root), check=True, capture_output=True, text=True)
    # 改行除去したSHA文字列を返却します
    return proc.stdout.strip()


# @test TEST-UT-042
# buildLocalStackDailyRows・日報HUMAN-CHECK統合・空スタックGUI判定互換の単体テストクラスです
class TestDailyReportLocalStackUnit(unittest.TestCase):
    # build_local_stack_daily_rows の空スタック・4値状態・欠損フォールバック・Q-09サニタイズを検証します
    def test_build_local_stack_daily_rows_statuses_fallbacks_and_q09(self) -> None:
        # 一時非Gitディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # パスオブジェクトを構築します
            tmp_root = Path(tmp_dir)
            # 1. 空スタック時は中立行を返しGUI誤検知語を含まないことを確認します
            empty_rows = generate_reports.build_local_stack_daily_rows(tmp_root, {"local_stack": []})
            # 公開待機なし表記が出力されることを確認します
            self.assertIn("公開待機なし", empty_rows)
            # GUI誤検知トリガー語が含まれないことを確認します
            self.assertNotIn("承認待ち", empty_rows)
            self.assertNotIn("要判断", empty_rows)
            self.assertNotIn("ESCALATE", empty_rows)

            # 2. 4値状態・欠損要約・diff_runner（バイナリ行含む）・Q-09危険文字混入の入力を構築します
            host_path_sample = "/Us" + "ers/alice/private/secret.txt"
            token_sample = "ghp_" + "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789"
            # モックdiffランナーを定義します
            def _fake_diff_runner(_root: Path, base_ref: str, head_ref: str) -> dict:
                # layer1用には2ファイル（うち1件バイナリ）のnumstatを返します
                if head_ref == "head-1":
                    return {"returncode": 0, "stdout": "10\t2\tsrc/a.ts\n-\t-\tassets/logo.png\n"}
                # それ以外は失敗コードを返してフォールバックを検証します
                return {"returncode": 1, "stdout": ""}

            # 4層分のlocal_stack状態辞書を構築します
            state = {
                "local_stack": [
                    {
                        "stack_index": 0,
                        "issue_number": 60,
                        "pbi_id": "PBI-062",
                        "base_branch": "main",
                        "head_branch": "feat/a|b",
                        "base_sha": "base-1",
                        "head_sha": "head-1",
                        "status": "ready_to_publish",
                        "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 1, "nits_count": 2},
                    },
                    {
                        "stack_index": 1,
                        "issue_number": 61,
                        "pbi_id": "PBI-063",
                        "base_branch": "feat/a|b",
                        "head_branch": f"feat/second/{host_path_sample}",
                        "base_sha": "head-1",
                        "head_sha": "head-2",
                        "status": "waiting_parent",
                        "dod_summary": f"PASS {token_sample}",
                        "stage_b_review_summary": {},
                    },
                    {
                        "stack_index": 2,
                        "issue_number": 62,
                        "pbi_id": "PBI-064",
                        "base_branch": "feat/second",
                        "head_branch": "feat/third",
                        "status": "needs_review",
                    },
                    {
                        "stack_index": 3,
                        "issue_number": 63,
                        "pbi_id": "PBI-065",
                        "base_branch": "feat/third",
                        "head_branch": "feat/fourth",
                        "status": "conflict",
                    },
                ]
            }
            # ローカルスタック一覧表行を生成します
            rows_md = generate_reports.build_local_stack_daily_rows(tmp_root, state, diff_runner=_fake_diff_runner)
            # 4行出力されていることを確認します
            lines = rows_md.splitlines()
            self.assertEqual(len(lines), 4)
            # 層順と公開可否4値ラベルが正確に出力されることを確認します
            self.assertIn("| Layer 1 | #60 | `PBI-062` |", lines[0])
            self.assertIn("2 files (+10 / -2)", lines[0])
            self.assertIn("PASS", lines[0])
            self.assertIn("`PASS` (M:0 / HC:0 / S:1 / N:2)", lines[0])
            self.assertIn("`READY TO SQUASH`", lines[0])
            self.assertIn("| Layer 2 | #61 | `PBI-063` |", lines[1])
            self.assertIn("取得不可", lines[1])
            self.assertIn("未実施 / -", lines[1])
            self.assertIn("`WAITING (Layer 1 反映待ち)`", lines[1])
            self.assertIn("`NEEDS REVIEW (要確認解消待ち)`", lines[2])
            self.assertIn("`CONFLICT (競合解消待ち)`", lines[3])
            # Q-09サニタイズおよびパイプエスケープが適用されていることを確認します
            self.assertNotIn(host_path_sample, rows_md)
            self.assertNotIn(token_sample, rows_md)
            self.assertIn("<masked-path>", rows_md)
            self.assertIn("<redacted-token>", rows_md)
            self.assertIn("feat/a/b", lines[0])

    # セクション2のHUMAN-CHECK統合（重複排除・approved_ids除外）と空スタック日報のGUI acknowledged判定を検証します
    def test_section2_human_check_dedup_and_empty_stack_acknowledged(self) -> None:
        # 一時非Gitリポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # パスオブジェクトを構築します
            tmp_root = Path(tmp_dir)
            # テンプレートと設定ファイルを初期化します
            _init_temp_report_repo(tmp_root, init_git=False)

            # 1. 空スタック・保留0件の日報を生成してGUI解析でacknowledgedになることを確認します
            res_empty = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-18",
                time_jst="07:30",
                report_mode="daily",
                state_dict={"local_stack": [], "human_check_items": []},
            )
            # 生成日報パスを取得します
            daily_path = tmp_root / res_empty["generated_files"][0]
            # GUIパーサーで解析します
            parsed_empty = autonomous_gui_server._parse_report_file(daily_path, tmp_root, "daily", {})
            # 返答状態がacknowledgedかつエスカレーション件数0であることを確認します
            self.assertEqual(parsed_empty["reply_status"], "acknowledged")
            self.assertEqual(parsed_empty["escalation_count"], 0)
            # validate-doc 検査を通過することを確認します
            v_empty = autonomous_dev_loop.validate_document_file(daily_path, "daily-report", is_template=False)
            self.assertEqual(v_empty["decision"], "PASS")

            # 2. human_check_items と local_stack[].human_checks の重複・承認済み混在状態で日報を生成します
            state_hc = {
                "approved_ids": ["HC-56-09"],
                "human_check_items": [
                    {
                        "id": "HC-56-09",
                        "issue_number": 56,
                        "pbi_id": "PBI-058",
                        "topic": "承認済みのため除外される項目",
                        "options": ["案A", "案B"],
                        "recommendation": "案A",
                        "impact_if_undecided": "影響",
                        "status": "pending",
                    },
                    {
                        "id": "HC-57-01",
                        "issue_number": 57,
                        "pbi_id": "PBI-059",
                        "topic": "重複排除テスト論点",
                        "options": ["案X", "案Y"],
                        "recommendation": "案X推奨",
                        "impact_if_undecided": "遅延リスク",
                        "status": "pending",
                    },
                ],
                "local_stack": [
                    {
                        "stack_index": 0,
                        "issue_number": 57,
                        "pbi_id": "PBI-059",
                        "base_branch": "main",
                        "head_branch": "feat/antigravity-2.0/issue-57/demo",
                        "status": "needs_review",
                        "human_checks": [
                            {
                                "id": "HC-57-01",
                                "topic": "重複排除テスト論点",
                                "options": ["案X", "案Y"],
                                "recommendation": "案X推奨",
                                "impact_if_undecided": "遅延リスク",
                                "status": "pending",
                            },
                            {
                                "id": "HC-57-02",
                                "topic": "スタック側のみにある論点",
                                "options": ["案1", "案2"],
                                "recommendation": "案1",
                                "impact_if_undecided": "停止",
                                "status": "pending",
                            },
                        ],
                    }
                ],
            }
            # 昼刊枠で日報を生成します
            res_hc = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-18",
                time_jst="11:50",
                report_mode="daily",
                state_dict=state_hc,
            )
            # 生成本文を読み込みます
            hc_text = (tmp_root / res_hc["generated_files"][0]).read_text(encoding="utf-8")
            # 承認済み HC-56-09 が除外されていることを確認します
            self.assertNotIn("HC-56-09", hc_text)
            self.assertNotIn("承認済みのため除外される項目", hc_text)
            # HC-57-01 が重複せず1回だけ計上されていることを確認します
            self.assertEqual(hc_text.count("| `HC-57-01` |"), 1)
            # スタック側のみの HC-57-02 も計上されていることを確認します
            self.assertEqual(hc_text.count("| `HC-57-02` |"), 1)


# @test TEST-UT-043
# applyMaintainerFeedback拡張・normalizeDaemonState・resolveStackedBranchHumanChecks個別解消・applyPendingStackDirectives単体テストクラスです
class TestAsyncStackDirectivesUnit(unittest.TestCase):
    # 新設ディレクティブ解析・プレースホルダ除外・DIRECTIVE_TAG_RE捕捉を検証します
    def test_feedback_parsing_placeholders_and_directive_regex(self) -> None:
        # テンプレート本文からは誤検出0件であることを確認します
        tpl_text = (REPO_ROOT / "docs" / "templates" / "tpl_96_daily_report.md").read_text(encoding="utf-8")
        # テンプレートに対して解析を実行します
        tpl_state = autonomous_dev_loop.apply_maintainer_feedback(tpl_text, {})
        # 新旧どのディレクティブも誤抽出されないことを確認します
        self.assertEqual(tpl_state["approved_ids"], [])
        self.assertEqual(tpl_state["restack_requests"], [])
        self.assertEqual(tpl_state["drop_stack_targets"], [])
        self.assertEqual(tpl_state["resolved_hc_ids"], [])
        self.assertEqual(tpl_state["pending_stack_directives"], [])

        # 引用・コード・連番付きプレースホルダ（HC-xx-01）と実指示の混在テキストを検証します
        mixed = """
> 引用例: `[RESTACK]` `[DROP: #xx]` `[RESOLVE: HC-xx-01]`
<!-- コメント例: [RESTACK] [DROP: #99] [RESOLVE: HC-99-01] -->
プレースホルダ例: [RESOLVE: HC-xx-01, ASM-xxx] [DROP: #xx] [RESTACK: #xx]
インライン例: `[DROP: #88]` `[RESTACK]`
- **メンテナー指示:** [APPROVE: HC-56-01] [RESOLVE: HC-57-02] [DROP: #65, feat/antigravity-2.0/issue-66/bar] [RESTACK]
"""
        # source_id 付きでフィードバック解析を実行します
        parsed = autonomous_dev_loop.apply_maintainer_feedback(mixed, {}, source_id="2026-12-18_morning.md")
        # 実指示のみ抽出されていることを確認します
        self.assertEqual(parsed["approved_ids"], ["HC-56-01"])
        self.assertEqual(parsed["resolved_hc_ids"], ["HC-56-01", "HC-57-02"])
        self.assertEqual(parsed["drop_stack_targets"], ["#65", "feat/antigravity-2.0/issue-66/bar"])
        self.assertEqual(parsed["restack_requests"], ["ALL"])
        # プレースホルダやインライン例が混入していないことを確認します
        self.assertNotIn("HC-xx-01", parsed["resolved_hc_ids"])
        self.assertNotIn("#88", parsed["drop_stack_targets"])
        # キュー件数が5件（RESOLVE_HC×2, DROP×2, RESTACK×1）であることを確認します
        self.assertEqual(len(parsed["pending_stack_directives"]), 5)

        # GUI DIRECTIVE_TAG_RE が引数なし [RESTACK] を含む全タグに一致することを確認します
        gui_hits = autonomous_gui_server.DIRECTIVE_TAG_RE.findall(
            "[RESTACK] [DROP: #65] [RESOLVE: HC-56-01] [APPROVE: PBI-062]"
        )
        # 4タグすべて捕捉されていることを確認します
        self.assertEqual(len(gui_hits), 4)

    # normalize_daemon_state・個別hc_ids解消・apply_pending_stack_directives冪等性とエラー安全性を検証します
    def test_normalize_partial_hc_resolve_and_idempotent_directives(self) -> None:
        # 新設キーの正規化を確認します
        norm = autonomous_daemon.normalize_daemon_state(
            {
                "processed_stack_directives": ["k2", "k1", "k1"],
                "resolved_hc_ids": ["HC-2", "HC-1"],
                "restack_requests": ["ALL"],
                "drop_stack_targets": ["#65"],
            }
        )
        # 重複排除とソートが行われることを確認します
        self.assertEqual(norm["processed_stack_directives"], ["k1", "k2"])
        self.assertEqual(norm["resolved_hc_ids"], ["HC-1", "HC-2"])

        # 2件のHCを持つneeds_reviewエントリの部分解消と全解消を検証します
        state_hc = autonomous_daemon.normalize_daemon_state(
            {
                "human_check_items": [
                    {"id": "HC-60-01", "issue_number": 60, "status": "pending"},
                    {"id": "HC-60-02", "issue_number": 60, "status": "pending"},
                ],
                "local_stack": [
                    {
                        "stack_index": 0,
                        "issue_number": 60,
                        "pbi_id": "PBI-062",
                        "head_branch": "feat/antigravity-2.0/issue-60/test",
                        "base_branch": "main",
                        "status": "needs_review",
                        "human_checks": [
                            {"id": "HC-60-01", "topic": "論点1"},
                            {"id": "HC-60-02", "topic": "論点2"},
                        ],
                    }
                ],
            }
        )
        # 1件目のみ個別解消します
        res1 = autonomous_daemon.resolve_stacked_branch_human_checks(
            state=state_hc,
            issue_number=60,
            hc_ids={"HC-60-01"},
        )
        # まだHC-60-02が残るためneeds_review維持であることを確認します
        self.assertEqual(res1["new_entry_status"], "needs_review")
        self.assertEqual(res1["remaining_count"], 1)
        self.assertEqual(state_hc["human_check_items"][0]["status"], "resolved")
        self.assertEqual(state_hc["human_check_items"][1]["status"], "pending")

        # 2件目も解消します
        res2 = autonomous_daemon.resolve_stacked_branch_human_checks(
            state=state_hc,
            issue_number=60,
            hc_ids={"HC-60-02"},
        )
        # 全解消によりready_to_publishへ遷移することを確認します
        self.assertEqual(res2["new_entry_status"], "ready_to_publish")
        self.assertEqual(res2["remaining_count"], 0)
        self.assertEqual(len(state_hc["local_stack"][0]["resolved_human_checks"]), 2)

        # 不在ターゲット（#999）および重複再実行時の安全フォールバックを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # パスを構築します
            tmp_root = Path(tmp_dir)
            # 存在しないターゲットの指示を投入します
            err_state = autonomous_dev_loop.apply_maintainer_feedback(
                "[DROP: #999] [RESTACK: #888]",
                autonomous_daemon.normalize_daemon_state({}),
                source_id="2026-12-18_morning.md",
            )
            # 1回目適用で例外停止せずエラー記録しつつ処理済み確定されることを確認します
            apply1 = autonomous_daemon.apply_pending_stack_directives(tmp_root, err_state, verbose=False)
            self.assertEqual(len(apply1["errors"]), 2)
            self.assertEqual(len(err_state["processed_stack_directives"]), 2)
            # 同一日報を再スキャンしてもpendingに再投入されないことを確認します
            err_state = autonomous_dev_loop.apply_maintainer_feedback(
                "[DROP: #999] [RESTACK: #888]",
                err_state,
                source_id="2026-12-18_morning.md",
            )
            self.assertEqual(err_state["pending_stack_directives"], [])
            # 別日の日報（source_id変更）であれば同じ [RESTACK] が新規キューに入ることを確認します
            next_day_state = autonomous_dev_loop.apply_maintainer_feedback(
                "[RESTACK]",
                err_state,
                source_id="2026-12-19_morning.md",
            )
            self.assertEqual(len(next_day_state["pending_stack_directives"]), 1)


# @test TEST-IT-035
# 実Gitリポジトリgit diff集計・日報生成・GUI返答同期・空スタックacknowledged互換の結合テストクラスです
class TestDailyReportGitDiffAndGuiIntegration(unittest.TestCase):
    # 実Gitブランチ差分の集計出力・validate-doc通過・GUI返答タグ同期・空スタック互換を検証します
    def test_real_git_diff_report_generation_and_gui_reply_sync(self) -> None:
        # 一時Gitリポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ルートPathを作成します
            tmp_root = Path(tmp_dir)
            # テンプレートとGitを初期化します
            _init_temp_report_repo(tmp_root, init_git=True)
            # mainのSHAを取得します
            main_sha = _git_head_sha(tmp_root)

            # Layer 1 ブランチを作成してファイルを変更・コミットします
            b1_name = "feat/antigravity-2.0/issue-101/first-layer"
            subprocess.run(["git", "checkout", "-b", b1_name], cwd=str(tmp_root), check=True, capture_output=True)
            (tmp_root / "layer1.txt").write_text("line1\nline2\nline3\n", encoding="utf-8")
            subprocess.run(["git", "add", "layer1.txt"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: add layer1"], cwd=str(tmp_root), check=True, capture_output=True)
            b1_sha = _git_head_sha(tmp_root)

            # Layer 2 ブランチを作成してファイルを変更・コミットします
            b2_name = "feat/antigravity-2.0/issue-102/second-layer"
            subprocess.run(["git", "checkout", "-b", b2_name], cwd=str(tmp_root), check=True, capture_output=True)
            (tmp_root / "layer2.txt").write_text("a\nb\n", encoding="utf-8")
            subprocess.run(["git", "add", "layer2.txt"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: add layer2"], cwd=str(tmp_root), check=True, capture_output=True)
            b2_sha = _git_head_sha(tmp_root)

            # 2層スタック状態辞書を構築して保存します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            state_obj = autonomous_daemon.normalize_daemon_state(
                {
                    "stack_head_branch": b2_name,
                    "local_stack": [
                        {
                            "stack_index": 0,
                            "issue_number": 101,
                            "pbi_id": "PBI-101",
                            "head_branch": b1_name,
                            "base_branch": "main",
                            "base_sha": main_sha,
                            "head_sha": b1_sha,
                            "status": "ready_to_publish",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 1},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_101.md",
                            "created_at_jst": "2026-12-18T07:00:00+09:00",
                        },
                        {
                            "stack_index": 1,
                            "issue_number": 102,
                            "pbi_id": "PBI-102",
                            "head_branch": b2_name,
                            "base_branch": b1_name,
                            "base_sha": b1_sha,
                            "head_sha": b2_sha,
                            "status": "needs_review",
                            "stage_b_review_summary": {"decision": "ESCALATE", "must_count": 0, "human_check_count": 1, "should_count": 0, "nits_count": 0},
                            "human_checks": [
                                {
                                    "id": "HC-102-01",
                                    "topic": "設計境界の確認",
                                    "options": ["案A", "案B"],
                                    "recommendation": "案A推奨",
                                    "impact_if_undecided": "公開保留",
                                    "status": "pending",
                                }
                            ],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_102.md",
                            "created_at_jst": "2026-12-18T07:10:00+09:00",
                        },
                    ],
                }
            )
            state_path.write_text(json.dumps(state_obj, ensure_ascii=False, indent=2), encoding="utf-8")

            # state_dict 省略で daemon_state.json から自動読込させ日報を生成します
            rep_res = generate_reports.generate_daily_and_weekly_reports(
                repo_root=tmp_root,
                target_date="2026-12-18",
                time_jst="07:30",
                report_mode="daily",
            )
            # 生成された日報ファイルパスを取得します
            report_path = tmp_root / rep_res["generated_files"][0]
            # 生成内容を読み込みます
            report_text = report_path.read_text(encoding="utf-8")
            # 実git diff集計値が反映されていることを確認します
            self.assertIn("1 files (+3 / -0)", report_text)
            self.assertIn("1 files (+2 / -0)", report_text)
            self.assertIn("`READY TO SQUASH`", report_text)
            self.assertIn("`NEEDS REVIEW (要確認解消待ち)`", report_text)
            self.assertIn("`HC-102-01`", report_text)
            # validate-doc 合格を確認します
            v_res = autonomous_dev_loop.validate_document_file(report_path, "daily-report", is_template=False)
            self.assertEqual(v_res["decision"], "PASS")

            # GUI返答経由で [RESOLVE: HC-102-01] [DROP: #102] [RESTACK] を送信し状態同期を検証します
            reply_res = autonomous_gui_server.append_report_reply_and_sync_state(
                repo_root=tmp_root,
                report_id="DR-20261218-AM",
                comment_text="[RESOLVE: HC-102-01] [DROP: #102] [RESTACK]",
                state_json_path=state_path,
                now_jst=datetime(2026, 12, 18, 8, 15, tzinfo=JST),
            )
            # 3タグすべてが同期されたことを確認します
            synced = reply_res["reply_payload"]["synced_state"]
            self.assertEqual(synced["resolved_hc_ids"], ["HC-102-01"])
            self.assertEqual(synced["drop_stack_targets"], ["#102"])
            self.assertEqual(synced["restack_requests"], ["ALL"])


# @test TEST-IT-036
# デーモンサイクルにおける非同期スタック指示の冪等実行・隔離退避・部分HC解消・再スタック結合テストクラスです
class TestDaemonAsyncStackDirectiveCycleIntegration(unittest.TestCase):
    # 複数連続サイクルでの個別HC解消→全解消・[DROP]隔離退避・再スタック・重複防止・別日再[RESTACK]を検証します
    def test_daemon_cycle_idempotent_stack_directives_and_restack(self) -> None:
        # 一時Gitリポジトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # パスを作成します
            tmp_root = Path(tmp_dir)
            # テンプレートとGitを初期化します
            _init_temp_report_repo(tmp_root, init_git=True)
            # mainのSHAを取得します
            main_sha = _git_head_sha(tmp_root)

            # 3段スタック（#201 -> #202 -> #203）を実Gitブランチとして作成します
            b1 = "feat/antigravity-2.0/issue-201/base-feature"
            subprocess.run(["git", "checkout", "-b", b1], cwd=str(tmp_root), check=True, capture_output=True)
            (tmp_root / "f201.txt").write_text("f201\n", encoding="utf-8")
            subprocess.run(["git", "add", "f201.txt"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: f201"], cwd=str(tmp_root), check=True, capture_output=True)
            sha1 = _git_head_sha(tmp_root)

            b2 = "feat/antigravity-2.0/issue-202/drop-target"
            subprocess.run(["git", "checkout", "-b", b2], cwd=str(tmp_root), check=True, capture_output=True)
            (tmp_root / "f202.txt").write_text("f202\n", encoding="utf-8")
            subprocess.run(["git", "add", "f202.txt"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: f202"], cwd=str(tmp_root), check=True, capture_output=True)
            sha2 = _git_head_sha(tmp_root)

            b3 = "feat/antigravity-2.0/issue-203/upper-feature"
            subprocess.run(["git", "checkout", "-b", b3], cwd=str(tmp_root), check=True, capture_output=True)
            (tmp_root / "f203.txt").write_text("f203\n", encoding="utf-8")
            subprocess.run(["git", "add", "f203.txt"], cwd=str(tmp_root), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: f203"], cwd=str(tmp_root), check=True, capture_output=True)
            sha3 = _git_head_sha(tmp_root)

            # 状態ファイルへ3段スタック（#201に2件のHC付与）を保存します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            init_state = autonomous_daemon.normalize_daemon_state(
                {
                    "stack_head_branch": b3,
                    "human_check_items": [
                        {"id": "HC-201-01", "issue_number": 201, "pbi_id": "PBI-201", "topic": "HC1", "options": ["A", "B"], "recommendation": "A", "impact_if_undecided": "保留", "status": "pending"},
                        {"id": "HC-201-02", "issue_number": 201, "pbi_id": "PBI-201", "topic": "HC2", "options": ["A", "B"], "recommendation": "A", "impact_if_undecided": "保留", "status": "pending"},
                    ],
                    "local_stack": [
                        {
                            "stack_index": 0,
                            "issue_number": 201,
                            "pbi_id": "PBI-201",
                            "head_branch": b1,
                            "base_branch": "main",
                            "base_sha": main_sha,
                            "head_sha": sha1,
                            "status": "needs_review",
                            "human_checks": [
                                {"id": "HC-201-01", "topic": "HC1", "status": "pending"},
                                {"id": "HC-201-02", "topic": "HC2", "status": "pending"},
                            ],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_201.md",
                            "created_at_jst": "2026-12-18T06:00:00+09:00",
                        },
                        {
                            "stack_index": 1,
                            "issue_number": 202,
                            "pbi_id": "PBI-202",
                            "head_branch": b2,
                            "base_branch": b1,
                            "base_sha": sha1,
                            "head_sha": sha2,
                            "status": "waiting_parent",
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_202.md",
                            "created_at_jst": "2026-12-18T06:10:00+09:00",
                        },
                        {
                            "stack_index": 2,
                            "issue_number": 203,
                            "pbi_id": "PBI-203",
                            "head_branch": b3,
                            "base_branch": b2,
                            "base_sha": sha2,
                            "head_sha": sha3,
                            "status": "waiting_parent",
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_203.md",
                            "created_at_jst": "2026-12-18T06:20:00+09:00",
                        },
                    ],
                }
            )
            # 作業ツリーをクリーン化してmainへ戻します
            subprocess.run(["git", "checkout", "main"], cwd=str(tmp_root), check=True, capture_output=True)

            # サイクル1: 07:30日報へ [APPROVE: HC-201-01] を記入してサイクル実行します
            report_am = tmp_root / "docs" / "reports" / "daily" / "2026-12-18_morning.md"
            generate_reports.generate_daily_and_weekly_reports(tmp_root, "2026-12-18", "07:30", "daily", state_dict=init_state)
            report_am.write_text(report_am.read_text(encoding="utf-8") + "\n- **メンテナー指示:** [APPROVE: HC-201-01]\n", encoding="utf-8")
            init_state["emitted_reports"].append("2026-12-18_07:30_daily")

            # Issue空でサイクル1を実行します（指示適用のみ走ることを確認します）
            c1 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[],
                state=init_state,
                now_jst=datetime(2026, 12, 18, 8, 0, tzinfo=JST),
                state_json_path=state_path,
                verbose=False,
            )
            # HC-201-01のみ解消され、HC-201-02残存のため#201はneeds_review維持であることを確認します
            st1 = c1["state"]
            self.assertEqual(st1["local_stack"][0]["status"], "needs_review")
            self.assertEqual([x["id"] for x in st1["local_stack"][0]["human_checks"]], ["HC-201-02"])

            # サイクル2: 11:50日報へ [RESOLVE: HC-201-02] と [DROP: #202] を記入して実行します
            report_md = tmp_root / "docs" / "reports" / "daily" / "2026-12-18_midday.md"
            generate_reports.generate_daily_and_weekly_reports(tmp_root, "2026-12-18", "11:50", "daily", state_dict=st1)
            report_md.write_text(report_md.read_text(encoding="utf-8") + "\n- **メンテナー指示:** [RESOLVE: HC-201-02] [DROP: #202]\n", encoding="utf-8")
            st1["emitted_reports"].append("2026-12-18_11:50_daily")

            # サイクル2を実行します
            c2 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[],
                state=st1,
                now_jst=datetime(2026, 12, 18, 12, 0, tzinfo=JST),
                state_json_path=state_path,
                verbose=False,
            )
            st2 = c2["state"]
            # #201がready_to_publishへ遷移していることを確認します
            self.assertEqual(st2["local_stack"][0]["issue_number"], 201)
            self.assertEqual(st2["local_stack"][0]["status"], "ready_to_publish")
            # #202がlocal_stackから除外されescalated_stack_branchesへ隔離退避されていることを確認します
            self.assertEqual([x["issue_number"] for x in st2["local_stack"]], [201, 203])
            self.assertEqual(st2["escalated_stack_branches"][0]["issue_number"], 202)
            # delete_branch=False 既定のためローカルブランチb2が残置されていることを確認します
            b2_check = subprocess.run(["git", "branch", "--list", b2], cwd=str(tmp_root), capture_output=True, text=True, check=True)
            self.assertIn(b2, b2_check.stdout)
            # #203が#201の先端へ再スタックされたことを確認します
            self.assertEqual(st2["local_stack"][1]["base_branch"], b1)
            self.assertEqual(st2["local_stack"][1]["base_sha"], sha1)

            # サイクル3: 同一日報を再スキャンしてもエラーや重複DROPが起きない（冪等性）ことを確認します
            c3 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[],
                state=st2,
                now_jst=datetime(2026, 12, 18, 12, 10, tzinfo=JST),
                state_json_path=state_path,
                verbose=False,
            )
            self.assertEqual(c3["state"]["local_stack"][1]["issue_number"], 203)
            self.assertEqual(len(c3["state"]["escalated_stack_branches"]), 1)

            # サイクル4: 別日（12/19）の新日報に [RESTACK] が記載された場合は再実行されることを確認します
            report_next = tmp_root / "docs" / "reports" / "daily" / "2026-12-19_morning.md"
            generate_reports.generate_daily_and_weekly_reports(tmp_root, "2026-12-19", "07:30", "daily", state_dict=c3["state"])
            report_next.write_text(report_next.read_text(encoding="utf-8") + "\n- **メンテナー指示:** [RESTACK]\n", encoding="utf-8")
            c3["state"]["emitted_reports"].append("2026-12-19_07:30_daily")
            c4 = autonomous_daemon.execute_master_daemon_cycle(
                repo_root=tmp_root,
                issues=[],
                state=c3["state"],
                now_jst=datetime(2026, 12, 19, 8, 0, tzinfo=JST),
                state_json_path=state_path,
                verbose=False,
            )
            # 12/19分のRESTACK指紋が処理済みへ追加されていることを確認します
            self.assertTrue(any(k.startswith("2026-12-19_morning.md:RESTACK:ALL:") for k in c4["state"]["processed_stack_directives"]))


# @test TEST-ST-048
# @test TEST-ST-049
# 循環インポート非発生・E2E日報生成検証・Q-09衛生検証の総合テストクラスです
class TestDailyReportLocalStackSystem(unittest.TestCase):
    # 別プロセスで順序を変えてインポートしても循環インポートエラーが0件であることを検証します
    def test_no_circular_imports_across_report_and_daemon_modules(self) -> None:
        # インポート順序パターンを定義します
        import_orders = [
            "import generate_reports, autonomous_daemon, autonomous_gui_server",
            "import autonomous_daemon, generate_reports, autonomous_gui_server",
            "import autonomous_gui_server, generate_reports, autonomous_daemon",
        ]
        # 各順序で別プロセスを実行します
        for stmt in import_orders:
            # サブプロセス実行でインポート成功を検証します
            proc = subprocess.run(
                [sys.executable, "-c", f"import sys; sys.path.insert(0, r'{SCRIPTS_DIR}'); {stmt}"],
                capture_output=True,
                text=True,
                check=False,
            )
            # 終了コード0を確認します
            self.assertEqual(proc.returncode, 0, msg=f"Circular import failed for '{stmt}': {proc.stderr}")

    # PBI-062で変更・追加した全ファイルのQ-09（ホスト絶対パス・秘密トークン・ハングル文字）衛生を検証します
    def test_pbi062_files_q09_hygiene(self) -> None:
        # 検査対象相対パス一覧を定義します
        target_files = [
            "docs/templates/tpl_96_daily_report.md",
            "scripts/generate_reports.py",
            "scripts/autonomous_dev_loop.py",
            "scripts/autonomous_daemon.py",
            "scripts/autonomous_gui_server.py",
            "tests/test_daily_report_local_stack.py",
        ]
        # 各ファイルを行単位で静的走査します
        for rel_path in target_files:
            # ファイル本文を読み込みます
            text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            # 全行を走査します
            for idx, line in enumerate(text.splitlines(), start=1):
                # ホスト絶対パス非含有を確認します
                self.assertIsNone(HOST_PATH_PATTERN.search(line), msg=f"Host path in {rel_path}:{idx}")
                # ハングル文字非含有を確認します
                self.assertIsNone(HANGUL_PATTERN.search(line), msg=f"Hangul in {rel_path}:{idx}")


# スクリプト直接実行時のテストランナー起動ポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
