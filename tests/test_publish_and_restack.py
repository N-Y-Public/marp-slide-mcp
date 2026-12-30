"""Issue #59: Issue完了コメント6章拡充・オーナー専用最下層スタックSquash公開・上位自動Restackエンジンの単体・結合・総合テストモジュールです。"""

# IOリダイレクト用モジュールをインポートします
import io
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
# コンテキストマネージャ用標準出力リダイレクトをインポートします
from contextlib import redirect_stdout
# 日時およびタイムゾーンモジュールをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 単体テストフレームワークをインポートします
import unittest
# モックパッチ用モジュールをインポートします
from unittest import mock

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parents[1]
# スクリプトディレクトリを解決します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# スクリプトディレクトリが検索パス未登録の場合のみ先頭へ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # モジュール検索パスへスクリプトディレクトリを追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象のデーモンモジュールをインポートします
import autonomous_daemon  # noqa: E402
# テスト対象のオーケストレーターモジュールをインポートします
import autonomous_dev_loop  # noqa: E402

# 日本標準時（JST）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))
# 検証対象となるcommit-msgフックのパスを定義します
COMMIT_MSG_HOOK = REPO_ROOT / ".githooks" / "commit-msg"
# ホスト固有絶対パス検出正規表現です（文字列連結で直書きを回避します）
HOST_PATH_PATTERN = re.compile(
    "(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[Uu]sers\\[A-Za-z0-9_.-]+" + ")"
)
# ハングル文字検出正規表現です
HANGUL_PATTERN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")


# HTTPレスポンスを模擬する簡易コンテキストマネージャクラスです
class _FakeHttpResponse:
    # 応答JSONまたは文字列を保持して初期化します
    def __init__(self, body_obj: object) -> None:
        # 応答バイト列を生成して保持します
        self._raw = (
            body_obj
            if isinstance(body_obj, bytes)
            else json.dumps(body_obj, ensure_ascii=False).encode("utf-8")
        )

    # コンテキスト開始時に自身を返却します
    def __enter__(self) -> "_FakeHttpResponse":
        # 自身を返却します
        return self

    # コンテキスト終了時は例外を抑止せず終了します
    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        # 何も返さず終了します
        return None

    # 保持している応答バイト列を返却します
    def read(self) -> bytes:
        # バイト列を返却します
        return self._raw


# 規約準拠の有効なPBIテキストを書き込む補助関数です
def _write_done_pbi(target_path: Path, pbi_id: str, issue_num: int, title: str) -> None:
    # 親ディレクトリを作成します
    target_path.parent.mkdir(parents=True, exist_ok=True)
    # 必須項目を備えたPBI Markdownを書き込みます
    target_path.write_text(
        f"""---
pbi_id: "{pbi_id}"
title: "{title}"
type: "feature"
status: "done"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-040"]
---

# [{pbi_id}] {title}

> 関連 GitHub Issue: [#{issue_num} - {title}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
### 背景
手元の作業成果を安全な順序で本流へ反映する必要がある。

### 作業内容
1. 最下層の作業成果を単一コミットへ整理して公開する。
2. 残存する後続の作業枝を新しい本流へ追従させる。

### 未対応時の影響・実害
手作業による公開順序誤りや再整列ミスが発生する。

### 実施による効果
安全かつ統一された手順で公開と追従を完了できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** 最下層スタックを安全公開したい
- **なぜなら (So that):** クリーンな本流履歴を保つため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. 完了コメントテンプレートの要素拡充
2. 最下層スタックのローカルSquash公開

### 2.2 やらないこと (Out of Scope)
- 自動Push

## 3. 受け入れ基準 (Acceptance Criteria)
- [x] **AC-1:** Given スタック先頭, When 公開を実行, Then 完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`
- **追加・更新したテストID:** `TEST-UT-040`
- **Stage A `SHOULD` 事項の最終処置:** 今回対応済み
""",
        encoding="utf-8",
    )


# テスト用のベアリモート付き一時Gitリポジトリを構築する補助関数です
def _init_repo_with_bare_origin(base_dir: Path) -> tuple[Path, Path]:
    # ベアリモートディレクトリパスを定義します
    bare_dir = base_dir / "origin.git"
    # 作業リポジトリディレクトリパスを定義します
    work_dir = base_dir / "work"
    # 双方のディレクトリを作成します
    bare_dir.mkdir(parents=True, exist_ok=True)
    # 作業ディレクトリを作成します
    work_dir.mkdir(parents=True, exist_ok=True)
    # ベアリモートリポジトリを初期化します
    subprocess.run(["git", "init", "--bare", "-b", "main"], cwd=str(bare_dir), check=True, capture_output=True)
    # 作業リポジトリを main ブランチで初期化します
    subprocess.run(["git", "init", "-b", "main"], cwd=str(work_dir), check=True, capture_output=True)
    # 公開用Gitユーザー名を設定します
    subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(work_dir), check=True, capture_output=True)
    # 公開用GitHub noreplyメールアドレスを設定します
    subprocess.run(
        ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
    )
    # リポジトリのフックディレクトリを接続します
    subprocess.run(
        ["git", "config", "core.hooksPath", str((REPO_ROOT / ".githooks").resolve())],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
    )
    # 必須ディレクトリを作成します
    for rel in (
        "scripts",
        "docs/templates",
        "docs/backlog/todo",
        "docs/backlog/in_progress",
        "docs/backlog/done",
        "docs/reports/daily",
        "docs/reports/weekly",
        "docs/reports/pr_drafts",
    ):
        # ディレクトリを作成します
        (work_dir / rel).mkdir(parents=True, exist_ok=True)
    # 現行の tpl_95 と autonomous_config.json と .gitignore を複製します
    (work_dir / "docs" / "templates" / "tpl_95_issue_completion_comment.md").write_text(
        (REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    # 設定JSONおよび検証ルールSSOT共通モジュールを複製します
    (work_dir / "scripts" / "autonomous_config.json").write_text(
        (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (work_dir / "scripts" / "validation_rules_ssot.py").write_text(
        (REPO_ROOT / "scripts" / "validation_rules_ssot.py").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    # .gitignore を複製します
    (work_dir / ".gitignore").write_text((REPO_ROOT / ".gitignore").read_text(encoding="utf-8"), encoding="utf-8")
    # 初期作業ファイルを配置します
    (work_dir / "README.md").write_text("# Sample Repo\n", encoding="utf-8")
    # 初期ファイルをステージングします
    subprocess.run(["git", "add", "."], cwd=str(work_dir), check=True, capture_output=True)
    # 規約準拠コミットメッセージで初期コミットを作成します
    subprocess.run(["git", "commit", "-m", "[B4-Impl]chore: 初期リポジトリ構成を配置"], cwd=str(work_dir), check=True, capture_output=True)
    # origin リモートをベアリポジトリへ接続します
    subprocess.run(["git", "remote", "add", "origin", str(bare_dir)], cwd=str(work_dir), check=True, capture_output=True)
    # main ブランチを origin へ初期プッシュします
    subprocess.run(["git", "push", "-u", "origin", "main"], cwd=str(work_dir), check=True, capture_output=True)
    # 作業ディレクトリとベアリモートディレクトリを返却します
    return work_dir, bare_dir


# 作業リポジトリ上にスタックブランチを作成して台帳エントリ辞書を返す補助関数です
def _create_stacked_branch(
    work_dir: Path,
    stack_index: int,
    issue_num: int,
    pbi_id: str,
    branch_name: str,
    base_branch: str,
    file_name: str,
    file_content: str,
    status: str = "ready_to_publish",
    human_checks: list[dict] | None = None,
    bypass_pre_commit: bool = False,
) -> dict:
    # 分岐元ブランチへチェックアウトします
    subprocess.run(["git", "checkout", base_branch], cwd=str(work_dir), check=True, capture_output=True)
    # 分岐元SHAを取得します
    base_sha = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    # 新規作業ブランチを作成してチェックアウトします
    subprocess.run(["git", "checkout", "-b", branch_name], cwd=str(work_dir), check=True, capture_output=True)
    # 試行錯誤を表す1つ目のWIPコミットを作成します
    target_file = work_dir / file_name
    # 親ディレクトリを作成します
    target_file.parent.mkdir(parents=True, exist_ok=True)
    # 仮実装ファイルを書き込みます
    target_file.write_text(file_content + "\n# wip step 1\n", encoding="utf-8")
    # 仮実装をステージングします
    subprocess.run(["git", "add", "."], cwd=str(work_dir), check=True, capture_output=True)
    # 1つ目の7区分コミットを作成します（公開前スキャン単体検証用リークケースのみフックバイパス）
    commit_flags = ["--no-verify"] if bypass_pre_commit else []
    subprocess.run(
        ["git", "commit", *commit_flags, "-m", f"[B4-Impl]feat: Issue #{issue_num} の初回実装"],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
    )
    # 直前の[B4-Impl]コミットSHAを取得してStage-B-Review-SHAトレーラーへ記録します
    b4_sha = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    # 仕上げの2つ目のコミット（done/PBI含む）を作成します
    target_file.write_text(file_content + "\n", encoding="utf-8")
    # 完了済みPBIを配置します
    _write_done_pbi(work_dir / "docs" / "backlog" / "done" / f"{pbi_id}_task.md", pbi_id, issue_num, f"Task {issue_num}")
    # 変更をステージングします
    subprocess.run(["git", "add", "."], cwd=str(work_dir), check=True, capture_output=True)
    # 2つ目の7区分コミット（Stage-B-Review-SHAトレーラー付き）を作成します
    subprocess.run(
        ["git", "commit", *commit_flags, "-m", f"[B6-RTM]docs: {pbi_id} を完了確定\n\nStage-B-Review-SHA: {b4_sha}"],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
    )
    # 先端コミットSHAを取得します
    head_sha = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(work_dir),
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    # main へチェックアウト復帰しておきます
    subprocess.run(["git", "checkout", "main"], cwd=str(work_dir), check=True, capture_output=True)
    # スタック台帳エントリ辞書を返却します
    return {
        "stack_index": stack_index,
        "issue_number": issue_num,
        "pbi_id": pbi_id,
        "head_branch": branch_name,
        "base_branch": base_branch,
        "base_sha": base_sha,
        "head_sha": head_sha,
        "status": status,
        "stage_b_review_summary": {
            "decision": "PASS",
            "must_count": 0,
            "human_check_count": len(human_checks or []),
            "should_count": 0,
            "nits_count": 0,
            "summary": "7観点根拠付きPASS",
        },
        "human_checks": list(human_checks or []),
        "pr_draft_path": f"docs/reports/pr_drafts/PR_issue_{issue_num}_{pbi_id}.md",
        "created_at_jst": "2026-12-17T00:10:00+09:00",
    }


# Issue #59 の単体・結合・総合テストクラスを定義します
class PublishAndRestackTest(unittest.TestCase):
    # @test TEST-UT-040 完了コメント6章生成とvalidate-doc全章検査、needs_review解消遷移、公開ガードの単体検証を行います
    def test_unit_completion_comment_resolve_review_and_publish_guards(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時ルートを設定します
            tmp_root = Path(tmp_dir)
            # ベアリモート付き一時リポジトリを構築します
            work_dir, _ = _init_repo_with_bare_origin(tmp_root)
            # 完了済みPBIを配置します
            _write_done_pbi(work_dir / "docs" / "backlog" / "done" / "PBI-061_task.md", "PBI-061", 59, "Issue 59 公開機能")

            # 1. 既存5引数互換で完了コメントを生成し全6章完備とプレースホルダ0件を検証します
            rel_5arg = autonomous_daemon.generate_issue_completion_comment_file(
                work_dir,
                {"issue_number": 59, "title": "Issue 59 公開機能", "branch_type": "feat"},
                "PBI-061",
                "docs/backlog/done/PBI-061_task.md",
                pr_number="TBD",
            )
            # 生成ファイルの内容を読み込みます
            text_5arg = (work_dir / rel_5arg).read_text(encoding="utf-8")
            # 拡充された6章すべてが含まれることを確認します
            for heading in (
                "## 1. 解説",
                "## 2. 関連成果物・公開情報",
                "## 3. 実施内容・変更概要",
                "## 4. 検証結果・エビデンスサマリー",
                "## 5. Stage B 最終独立レビュー・後続事項",
                "## 6. セキュリティ・プライバシー確認事項",
            ):
                # 各章見出しの存在を検証します
                self.assertIn(heading, text_5arg)
            # 未置換プレースホルダが存在しないことを確認します
            self.assertNotRegex(text_5arg, r"\{\{[A-Z0-9_]+\}\}")
            # validate-doc が PASS になることを検証します
            val_5arg = autonomous_dev_loop.validate_document_file(work_dir / rel_5arg, doc_type="issue-comment", is_template=False)
            # PASS 判定を確認します
            self.assertEqual(val_5arg["decision"], "PASS", val_5arg)

            # 2. ## 2. 以降に未置換 {{...}} が残る実 issue-comment は FAIL となり、daily-report の【未記入】互換は維持されることを検証します
            bad_cmt = tmp_root / "bad_issue_comment.md"
            # 未置換プレースホルダを第2章へ埋め込みます
            bad_cmt.write_text(text_5arg.replace("N/A (未公開ドラフト)", "{{PUBLISHED_COMMIT_SHA}}"), encoding="utf-8")
            # 実文書検証を実行します
            bad_val = autonomous_dev_loop.validate_document_file(bad_cmt, doc_type="issue-comment", is_template=False)
            # FAIL かつ [EXP-PLACEHOLDER] 検知を確認します
            self.assertEqual(bad_val["decision"], "FAIL")
            # 違反コードを確認します
            self.assertTrue(any("[EXP-PLACEHOLDER]" in v for v in bad_val["violations"]), bad_val)

            # daily-report の第2章に【未記入】が含まれていても互換 PASS となることを検証します
            daily_rep = tmp_root / "sample_daily.md"
            # 解説章4項目適合＋第2章【未記入】の日報を作成します
            daily_rep.write_text(
                "## 0. 解説\n### 背景\n課題対応のため。\n### 作業内容\n定時集計を実施。\n### 未対応時の影響・実害\n状況把握が遅れる。\n### 実施による効果\n把握が容易になる。\n## 2. 連絡\n- 【未記入】\n",
                encoding="utf-8",
            )
            # daily-report 検証を実行します
            daily_val = autonomous_dev_loop.validate_document_file(daily_rep, doc_type="daily-report", is_template=False)
            # 既存互換の PASS を確認します
            self.assertEqual(daily_val["decision"], "PASS", daily_val)

            # 3. resolve_stacked_branch_human_checks による過去実績分離と status 遷移を検証します
            hc_entry = _create_stacked_branch(
                work_dir,
                0,
                70,
                "PBI-070",
                "feat/antigravity-2.0/issue-70/needs-review-case",
                "main",
                "src_70.txt",
                "ok",
                status="needs_review",
                human_checks=[{"id": "HC-70-01", "topic": "確認論点"}],
            )
            # 状態辞書を構築します
            state = autonomous_daemon.normalize_daemon_state(
                {
                    "local_stack": [hc_entry],
                    "stack_head_branch": hc_entry["head_branch"],
                    "human_check_items": [{"id": "HC-70-01", "issue_number": 70, "status": "pending"}],
                }
            )
            # needs_review のまま公開すると迂回不可で ERR-VAL-006 拒否されることを検証します
            with self.assertRaises(ValueError) as nr_err:
                # 公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    state,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-VAL-006 拒否を確認します
            self.assertIn("ERR-VAL-006", str(nr_err.exception))

            # resolve_stacked_branch_human_checks で履歴分離および ready_to_publish 遷移を実行します
            res_hc = autonomous_daemon.resolve_stacked_branch_human_checks(
                state,
                issue_number=70,
                resolution_note="オーナー確認完了",
            )
            # 解消状態を確認します
            self.assertEqual(res_hc["new_entry_status"], "ready_to_publish")
            # human_checks が空、resolved_human_checks に履歴保持されていることを確認します
            self.assertEqual(state["local_stack"][0]["human_checks"], [])
            # 過去実績配列の件数を確認します
            self.assertEqual(len(state["local_stack"][0]["resolved_human_checks"]), 1)
            # 状態配列側も resolved へ更新されたことを確認します
            self.assertEqual(state["human_check_items"][0]["status"], "resolved")

            # 4. 安全ガード群（空スタック・非先頭・トークン不在・アカウント不一致・非noreplyメール・差分パス/秘密情報）を検証します
            with self.assertRaises(ValueError) as empty_err:
                # 空スタックで公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    autonomous_daemon.normalize_daemon_state({}),
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(empty_err.exception))

            # 非最下層エントリ拒否を確認します
            bad_bottom = dict(hc_entry)
            # stack_index を 1 へ改変します
            bad_bottom["stack_index"] = 1
            # 状態辞書を構築します
            st_non_bottom = autonomous_daemon.normalize_daemon_state({"local_stack": [bad_bottom]})
            # 非最下層拒否を検証します
            with self.assertRaises(ValueError) as nb_err:
                # 公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    st_non_bottom,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(nb_err.exception))

            # 別アカウント拒否（外部コラボレーター直接公開遮断）を検証します
            with self.assertRaises(ValueError) as id_err:
                # 外部アカウント名で公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    state,
                    identity_fetcher=lambda: ("external-contributor", 999999),
                    github_token="tok",
                )
            # IDENTITY-GATE-ABORT を確認します
            self.assertIn("IDENTITY-GATE-ABORT", str(id_err.exception))

            # 非 noreply メールアドレスでの拒否を検証します
            subprocess.run(["git", "config", "user.email", "private@example.com"], cwd=str(work_dir), check=True, capture_output=True)
            # 拒否エラーを検証します
            with self.assertRaises(ValueError) as mail_err:
                # 公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    state,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # メール違反検知を確認します
            self.assertIn("user.email", str(mail_err.exception))
            # noreply メールへ戻します
            subprocess.run(
                ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
                cwd=str(work_dir),
                check=True,
                capture_output=True,
            )

            # 差分へのホスト絶対パスおよびトークン混入拒否を検証します（公開前スキャン単体検証のためフックバイパス）
            leak_branch = _create_stacked_branch(
                work_dir,
                0,
                71,
                "PBI-071",
                "feat/antigravity-2.0/issue-71/secret-leak",
                "main",
                "leak.txt",
                "path=" + "/Us" + "ers/alice/secret\ntoken=" + "ghp_" + "AbCdEf1234567890",
                status="ready_to_publish",
                bypass_pre_commit=True,
            )
            # 状態辞書を構築します
            st_leak = autonomous_daemon.normalize_daemon_state({"local_stack": [leak_branch]})
            # 公開前スキャン拒否を検証します
            with self.assertRaises(ValueError) as leak_err:
                # 公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    st_leak,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-ENV-005 を確認します
            self.assertIn("ERR-ENV-005", str(leak_err.exception))

            # 5. git merge --squash 競合時の reset --hard クリーン化と conflict 更新を検証します
            subprocess.run(["git", "checkout", "main"], cwd=str(work_dir), check=True, capture_output=True)
            # 競合するコミットを main へ先行追加します
            (work_dir / "conflict_72.txt").write_text("main version\n", encoding="utf-8")
            # ステージングします
            subprocess.run(["git", "add", "conflict_72.txt"], cwd=str(work_dir), check=True, capture_output=True)
            # コミットします
            subprocess.run(["git", "commit", "-m", "[Squash]fix: main側競合ベース"], cwd=str(work_dir), check=True, capture_output=True)
            # 同じファイルに対して分岐元から別内容を変更したブランチを仮登録します
            b_cf = _create_stacked_branch(
                work_dir, 0, 72, "PBI-072", "feat/antigravity-2.0/issue-72/squash-conflict", "main", "conflict_72.txt", "branch version", "ready_to_publish"
            )
            # mainの別行を変更して競合が発生しやすい状態ではなく、直接git_runnerでmerge --squash失敗を模擬します
            st_cf = autonomous_daemon.normalize_daemon_state({"local_stack": [b_cf]})
            # 実Git実行関数を退避します
            real_git = autonomous_daemon._run_publish_git_cmd

            # merge --squash のみ競合エラーを返すモックランナーです
            def squash_conflict_runner(r_root: Path, args: list[str]) -> dict:
                # merge --squash 呼出時は競合を模擬します
                if args[:2] == ["merge", "--squash"]:
                    # 競合終了コード1を返却します
                    return {"returncode": 1, "stdout": "CONFLICT (content)", "stderr": ""}
                # それ以外は実Gitを実行します
                return real_git(r_root, args)

            # 競合エラー送出とconflict記録を検証します
            with self.assertRaises(ValueError) as sq_err:
                # squash競合テストを実行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    st_cf,
                    sync_origin_main=False,
                    git_runner=squash_conflict_runner,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-ENV-005 を確認します
            self.assertIn("ERR-ENV-005", str(sq_err.exception))
            # スタックエントリが conflict に更新されたことを確認します
            self.assertEqual(st_cf["local_stack"][0]["status"], "conflict")

            # 5b. human_checks非空時の二重防御およびsync_origin_main時fetch失敗の安全停止を検証します
            # status=ready_to_publish でも human_checks が残存していれば ERR-VAL-006 で拒否されることを確認します
            b_hc_bypass = dict(b_cf)
            # ステータスを ready_to_publish へ偽装します
            b_hc_bypass["status"] = "ready_to_publish"
            # 未解消 human_checks を残します
            b_hc_bypass["human_checks"] = [{"id": "HC-BYPASS-01", "topic": "手動改変"}]
            # 例外送出を確認します
            with self.assertRaises(ValueError) as hc_bypass_err:
                # 公開ガードを呼び出します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    autonomous_daemon.normalize_daemon_state({"local_stack": [b_hc_bypass]}),
                    sync_origin_main=False,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(hc_bypass_err.exception))
            # sync_origin_main=True で fetch 失敗時は merge 前に ERR-ENV-005 で中断することを確認します
            b_fetch_fail = dict(b_cf)
            # 正常ステータスを設定します
            b_fetch_fail["status"] = "ready_to_publish"
            # merge --squash が呼ばれないことを追跡します
            fetch_fail_cmds: list[list[str]] = []

            # fetch のみ失敗するモックランナーです
            def fetch_fail_runner(r_root: Path, args: list[str]) -> dict:
                # 呼び出しコマンドを記録します
                fetch_fail_cmds.append(list(args))
                # fetch 実行時は失敗を返します
                if args[:2] == ["fetch", "origin"]:
                    # 取得失敗エラーを返却します
                    return {"returncode": 1, "stdout": "", "stderr": "network unreachable"}
                # それ以外は実Gitを実行します
                return real_git(r_root, args)

            # fetch 失敗時に ERR-ENV-005 で停止することを確認します
            with self.assertRaises(ValueError) as ft_err:
                # sync_origin_main=True で実行します
                autonomous_daemon.publish_bottom_stack_branch(
                    work_dir,
                    autonomous_daemon.normalize_daemon_state({"local_stack": [b_fetch_fail]}),
                    sync_origin_main=True,
                    git_runner=fetch_fail_runner,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="tok",
                )
            # ERR-ENV-005 を確認します
            self.assertIn("ERR-ENV-005", str(ft_err.exception))
            # merge --squash へ進んでいないことを確認します
            self.assertFalse(any(cmd[:2] == ["merge", "--squash"] for cmd in fetch_fail_cmds))

            # 6. CLI resolve-stack-review / publish-stack の呼び出し導線を検証します
            cli_state_path = work_dir / "docs" / "reports" / "daemon_state.json"
            # needs_review のままテスト用状態ファイルを書き出します
            b_cli = _create_stacked_branch(
                work_dir,
                0,
                73,
                "PBI-073",
                "feat/antigravity-2.0/issue-73/cli-flow",
                "main",
                "cli_73.txt",
                "cli ok",
                status="needs_review",
                human_checks=[{"id": "HC-73-01", "topic": "確認"}],
            )
            # 状態を保存します
            autonomous_daemon._atomic_write_json(
                cli_state_path,
                autonomous_daemon.normalize_daemon_state({"local_stack": [b_cli], "stack_head_branch": b_cli["head_branch"]}),
            )
            # CLI resolve-stack-review で解消します
            rsv_buf = io.StringIO()
            # 標準出力を捕捉します
            with redirect_stdout(rsv_buf):
                # CLIを実行します
                rsv_rc = autonomous_dev_loop.main(
                    ["resolve-stack-review", "--repo-root", str(work_dir), "--state-json", str(cli_state_path), "--issue", "73"]
                )
            # 終了コード 0 を確認します
            self.assertEqual(rsv_rc, 0, rsv_buf.getvalue())
            # 解消後状態が ready_to_publish へ遷移したことを確認します
            self.assertEqual(json.loads(cli_state_path.read_text(encoding="utf-8"))["local_stack"][0]["status"], "ready_to_publish")

            # 7. CLI publish-stack で公開できることをモックAPI下で検証します
            def cli_urlopen(req: object, timeout: float = 10.0) -> _FakeHttpResponse:
                # URLを取得します
                url = req.full_url  # type: ignore[attr-defined]
                # メソッドを取得します
                method = req.get_method()  # type: ignore[attr-defined]
                # /user 応答です
                if url.endswith("/user"):
                    # オーナー情報を返却します
                    return _FakeHttpResponse({"login": "N-Y-Public", "id": 330902043})
                # GET /issues 応答です
                if method == "GET":
                    # closed 状態を返却します
                    return _FakeHttpResponse({"state": "closed"})
                # コメント投稿応答です
                return _FakeHttpResponse({"id": 73})

            # 環境変数トークンと urlopen モックを設定して publish-stack CLI を実行します
            pub_buf = io.StringIO()
            # 環境変数パッチとモックを適用します
            with mock.patch.dict(os.environ, {"GITHUB_PAT_MARP_SLIDE_MCP": "ghp_clitesttoken999"}), mock.patch(
                "urllib.request.urlopen", side_effect=cli_urlopen
            ), redirect_stdout(pub_buf):
                # publish-stack CLIを実行します
                pub_rc = autonomous_dev_loop.main(
                    ["publish-stack", "--repo-root", str(work_dir), "--state-json", str(cli_state_path)]
                )
            # 終了コード 0 を確認します
            self.assertEqual(pub_rc, 0, pub_buf.getvalue())
            # 公開完了JSONを確認します
            self.assertEqual(json.loads(pub_buf.getvalue())["status"], "PUBLISHED")

            # 8. 台帳昇格時の resolved_human_checks 分離保持と execute_master_daemon_cycle 連携を検証します
            st_sep = autonomous_daemon.normalize_daemon_state({})
            # resolved_human_checks 引数付きで昇格すると status は ready_to_publish のまま過去実績が別保持されることを確認します
            sep_ent = autonomous_daemon.promote_stacked_branch_to_ledger(
                state=st_sep,
                branch_ctx={"head_branch": "feat/antigravity-2.0/issue-74/sep", "base_branch": "main", "base_sha": "a" * 40},
                issue_number=74,
                pbi_id="PBI-074",
                pr_draft_path="docs/reports/pr_drafts/PR_issue_74_PBI-074.md",
                human_checks=[],
                head_sha="b" * 40,
                resolved_human_checks=[{"id": "HC-74-01", "status": "resolved"}],
            )
            # 現在ステータスが ready_to_publish であることを確認します
            self.assertEqual(sep_ent["status"], "ready_to_publish")
            # 過去実績配列へ分離記録されたことを確認します
            self.assertEqual(len(sep_ent["resolved_human_checks"]), 1)

    # @test TEST-UT-041 commit-msgフックの[Squash]許可検証およびDrop末尾削除・非Git Restack単体検証を行います
    def test_unit_commit_msg_squash_and_restack_drop_boundaries(self) -> None:
        # 1. .githooks/commit-msg が [Squash] 6性質記号を許可し不正形式を拒否することを検証します
        for ctype in ("feat", "fix", "docs", "refactor", "test", "chore"):
            # 一時メッセージファイルを作成します
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as tmp:
                # Squashメッセージを書込みます
                tmp.write(f"[Squash]{ctype}: ローカルSquash公開テスト (#59)\n")
                # パスを保持します
                tmp_path = Path(tmp.name)
            try:
                # commit-msg フックを実行します
                res = subprocess.run(
                    ["bash", str(COMMIT_MSG_HOOK), str(tmp_path)],
                    cwd=str(REPO_ROOT),
                    env={**os.environ, "SKIP_COMMIT_MSG_CHECK": "0"},
                    capture_output=True,
                    text=True,
                )
                # 終了コード 0 を確認します
                self.assertEqual(res.returncode, 0, res.stderr)
            finally:
                # 一時ファイルを削除します
                tmp_path.unlink(missing_ok=True)

        # 不正な [Squash]docs: N/A 形式が拒否されることを検証します
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as bad_tmp:
            # 規約外のN/Aメッセージを書込みます
            bad_tmp.write("[Squash]docs: N/A 不正なSquash\n")
            # パスを保持します
            bad_path = Path(bad_tmp.name)
        try:
            # commit-msg フックを実行します
            bad_res = subprocess.run(
                ["bash", str(COMMIT_MSG_HOOK), str(bad_path)],
                cwd=str(REPO_ROOT),
                env={**os.environ, "SKIP_COMMIT_MSG_CHECK": "0"},
                capture_output=True,
                text=True,
            )
            # 非ゼロ終了を確認します
            self.assertNotEqual(bad_res.returncode, 0)
        finally:
            # 一時ファイルを削除します
            bad_path.unlink(missing_ok=True)

        # 2. 非Git環境での Restack スキップおよび末尾 Drop 時の stack_head_branch 再計算を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 非Gitルートを設定します
            non_git = Path(tmp_dir)
            # 2件のスタックエントリを持つ状態を準備します
            st = autonomous_daemon.normalize_daemon_state(
                {
                    "local_stack": [
                        {"stack_index": 0, "issue_number": 10, "pbi_id": "PBI-010", "head_branch": "feat/a/issue-10/first", "base_branch": "main", "head_sha": "a" * 40, "status": "ready_to_publish", "human_checks": []},
                        {"stack_index": 1, "issue_number": 11, "pbi_id": "PBI-011", "head_branch": "feat/a/issue-11/second", "base_branch": "feat/a/issue-10/first", "head_sha": "b" * 40, "status": "waiting_parent", "human_checks": []},
                    ],
                    "stack_head_branch": "feat/a/issue-11/second",
                }
            )
            # 末尾（Issue #11）を Drop した際に stack_head_branch が Issue #10 へ戻ることを検証します
            drp_res = autonomous_daemon.drop_and_restack_branch(non_git, st, issue_number=11)
            # 新しい先端を確認します
            self.assertEqual(drp_res["stack_head_branch"], "feat/a/issue-10/first")
            # 残った1件も Drop した際に stack_head_branch が空になることを検証します
            drp_empty = autonomous_daemon.drop_and_restack_branch(non_git, st, issue_number=10)
            # 空文字を確認します
            self.assertEqual(drp_empty["stack_head_branch"], "")

    # @test TEST-IT-033 最下層Squash公開・完了コメント投稿＆クローズ保証・競合/Push失敗ロールバック・API失敗時二重公開防止を検証します
    def test_integration_publish_bottom_stack_and_failure_recovery(self) -> None:
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 作業リポジトリとベアリモートを構築します
            work_dir, bare_dir = _init_repo_with_bare_origin(Path(tmp_dir))
            # 状態ファイルパスを定義します
            state_path = work_dir / "docs" / "reports" / "daemon_state.json"

            # 1. 最下層 b1（Issue #81）を作成して公開します
            b1 = _create_stacked_branch(
                work_dir,
                0,
                81,
                "PBI-081",
                "feat/antigravity-2.0/issue-81/bottom-feature",
                "main",
                "feature_81.txt",
                "implemented 81",
                status="ready_to_publish",
            )
            # 2段目 b2（Issue #82）を b1 の上から作成します
            b2 = _create_stacked_branch(
                work_dir,
                1,
                82,
                "PBI-082",
                "feat/antigravity-2.0/issue-82/upper-feature",
                b1["head_branch"],
                "feature_82.txt",
                "implemented 82",
                status="waiting_parent",
            )
            # 状態ファイルへ保存します
            state = autonomous_daemon.normalize_daemon_state({"local_stack": [b1, b2], "stack_head_branch": b2["head_branch"]})
            # 原子的保存を行います
            autonomous_daemon._atomic_write_json(state_path, state)

            # GitHub REST API 呼び出しを記録するモック opener を定義します
            api_calls: list[tuple[str, str, dict | None]] = []

            # URLに応じたモック応答を返す関数を定義します
            def fake_urlopen(req: object, timeout: float = 10.0) -> _FakeHttpResponse:
                # リクエストURLとメソッドを取得します
                url = req.full_url  # type: ignore[attr-defined]
                # HTTPメソッドを取得します
                method = req.get_method()  # type: ignore[attr-defined]
                # リクエストボディがあればJSONパースします
                raw_data = getattr(req, "data", None)
                # 辞書へ変換します
                body_json = json.loads(raw_data.decode("utf-8")) if raw_data else None
                # 呼出履歴へ追記します
                api_calls.append((method, url, body_json))
                # GET /user 応答です
                if url.endswith("/user"):
                    # オーナーアカウント情報を返却します
                    return _FakeHttpResponse({"login": "N-Y-Public", "id": 330902043})
                # GET /issues/81 応答です（未クローズ返却→PATCH保証を起動させます）
                if method == "GET" and url.endswith("/issues/81"):
                    # open 状態を返却します
                    return _FakeHttpResponse({"number": 81, "state": "open"})
                # POST comments または PATCH issues 応答です
                return _FakeHttpResponse({"id": 1, "state": "closed"})

            # CLI 経由の publish-stack と同等の公開エンジンを実行します
            with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
                # 公開処理を実行します
                pub_res = autonomous_daemon.publish_bottom_stack_branch(
                    repo_root=work_dir,
                    state=state,
                    state_json_path=state_path,
                    github_token="ghp_testtoken123456",
                )

            # 公開結果ステータスを確認します
            self.assertEqual(pub_res["status"], "PUBLISHED")
            # コメント投稿および明示クローズ保証が完了したことを確認します
            self.assertTrue(pub_res["comment_posted"])
            # Issueクローズ保証を確認します
            self.assertTrue(pub_res["issue_closed"])
            # b1 ローカルブランチが削除されたことを確認します
            self.assertTrue(pub_res["deleted_branch"])
            # API呼出順（GET /user -> POST comments -> GET issue -> PATCH close）を確認します
            self.assertTrue(any(m == "POST" and u.endswith("/issues/81/comments") for m, u, _ in api_calls))
            # PATCH クローズ保証が呼ばれたことを確認します
            self.assertTrue(any(m == "PATCH" and u.endswith("/issues/81") and b == {"state": "closed"} for m, u, b in api_calls))
            # 投稿コメント本文に公開SHAが含まれ、validate-doc合格水準であることを確認します
            posted_bodies = [b["body"] for m, u, b in api_calls if m == "POST" and b]
            # 公開SHA記載を確認します
            self.assertIn(pub_res["published_sha"], posted_bodies[0])
            # ベアリモート origin/main の最新コミットが [Squash] 単一コミットであることを確認します
            bare_log = subprocess.run(
                ["git", "log", "-n", "3", "--oneline", "main"],
                cwd=str(bare_dir),
                check=True,
                capture_output=True,
                text=True,
            ).stdout
            # [Squash] コミットが含まれ、b1のWIPコミットが含まれないことを確認します
            self.assertIn("[Squash]feat:", bare_log)
            # WIPコミット非露出を確認します
            self.assertNotIn("Issue #81 の初回実装", bare_log)

            # 残った b2 が新 main 基準で stack_index=0, ready_to_publish へ自動 Restack されたことを確認します
            self.assertEqual(len(state["local_stack"]), 1)
            # 先頭インデックスを確認します
            self.assertEqual(state["local_stack"][0]["stack_index"], 0)
            # 親ブランチがmainへ更新されたことを確認します
            self.assertEqual(state["local_stack"][0]["base_branch"], "main")
            # ready_to_publish への昇格を確認します
            self.assertEqual(state["local_stack"][0]["status"], "ready_to_publish")

            # 2. push失敗時のローカル main 原状復帰、および push後API失敗時の二重公開防止を検証します
            pre_fail_main_sha = subprocess.run(
                ["git", "rev-parse", "main"],
                cwd=str(work_dir),
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            # リアルGitを実行しつつ push のみ失敗させるラッパーを定義します
            real_run = autonomous_daemon._run_publish_git_cmd

            # pushコマンドのみ擬似失敗させるランナーです
            def fail_push_runner(r_root: Path, args: list[str]) -> dict:
                # push 引数時は通信エラーを模擬返却します
                if args and args[0] == "push":
                    # 失敗応答を返却します
                    return {"returncode": 1, "stdout": "", "stderr": "simulated push failure"}
                # それ以外は実Gitを実行します
                return real_run(r_root, args)

            # push 失敗時にロールバックされることを検証します
            with self.assertRaises(ValueError) as push_err:
                # push 失敗モック付きで公開を試行します
                autonomous_daemon.publish_bottom_stack_branch(
                    repo_root=work_dir,
                    state=state,
                    state_json_path=state_path,
                    sync_origin_main=False,
                    git_runner=fail_push_runner,
                    identity_fetcher=lambda: ("N-Y-Public", 330902043),
                    github_token="ghp_testtoken123456",
                )
            # ロールバックメッセージを確認します
            self.assertIn("ロールバック", str(push_err.exception))
            # ローカル main HEAD が公開前SHAに戻っていることを確認します
            after_fail_main_sha = subprocess.run(
                ["git", "rev-parse", "main"],
                cwd=str(work_dir),
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            # 一致を確認します
            self.assertEqual(after_fail_main_sha, pre_fail_main_sha)

            # push 成功後 API 失敗時は公開済み履歴に api_comment_pending=True で記録され二重公開されないことを検証します
            def fail_api_urlopen(req: object, timeout: float = 10.0) -> _FakeHttpResponse:
                # 通信エラーを送出します
                raise RuntimeError("simulated GitHub API timeout")

            # API失敗下で公開を実行します
            api_fail_res = autonomous_daemon.publish_bottom_stack_branch(
                repo_root=work_dir,
                state=state,
                state_json_path=state_path,
                sync_origin_main=False,
                urlopen_fn=fail_api_urlopen,
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="ghp_testtoken123456",
            )
            # API未完フラグとスタック空化を確認します
            self.assertTrue(api_fail_res["api_comment_pending"])
            # 二重公開防止のため台帳から除去されていることを確認します
            self.assertEqual(state["local_stack"], [])
            # published_stack_history に記録されたことを確認します
            self.assertTrue(state["published_stack_history"][-1]["api_comment_pending"])

    # @test TEST-IT-034 上位Restack競合時abort、途中Drop再スタック、およびCLIサブコマンド統合を検証します
    def test_integration_restack_conflict_drop_and_cli_subcommands(self) -> None:
        # 一時ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ベアリモート付き一時リポジトリを構築します
            work_dir, _ = _init_repo_with_bare_origin(Path(tmp_dir))
            # 状態ファイルパスを定義します
            state_path = work_dir / "docs" / "reports" / "daemon_state.json"

            # 3段スタック（#91 -> #92 -> #93）を作成します
            b1 = _create_stacked_branch(
                work_dir, 0, 91, "PBI-091", "feat/antigravity-2.0/issue-91/one", "main", "shared.txt", "line from 91", status="ready_to_publish"
            )
            # 2段目は別ファイルにしてDrop後の非競合再スタックを準備します
            b2 = _create_stacked_branch(
                work_dir, 1, 92, "PBI-092", "feat/antigravity-2.0/issue-92/two", b1["head_branch"], "only_92.txt", "from 92", status="waiting_parent"
            )
            # 3段目も別ファイルにしてDrop後の非競合再スタックを準備します
            b3 = _create_stacked_branch(
                work_dir, 2, 93, "PBI-093", "feat/antigravity-2.0/issue-93/three", b2["head_branch"], "only_93.txt", "from 93", status="waiting_parent"
            )
            # 状態ファイルへ保存します
            state = autonomous_daemon.normalize_daemon_state({"local_stack": [b1, b2, b3], "stack_head_branch": b3["head_branch"]})
            # 原子的保存を行います
            autonomous_daemon._atomic_write_json(state_path, state)

            # 1. CLI経由で中間ブランチ #92 を drop-stack-branch（隔離モード）します
            out_buf = io.StringIO()
            # 標準出力を捕捉してCLIを実行します
            with redirect_stdout(out_buf):
                # drop-stack-branch サブコマンドを実行します
                rc = autonomous_dev_loop.main(
                    ["drop-stack-branch", "--repo-root", str(work_dir), "--state-json", str(state_path), "--issue", "92"]
                )
            # 終了コード 0 を確認します
            self.assertEqual(rc, 0, out_buf.getvalue())
            # 状態JSONを再読込して #93 が #91 の子（stack_index=1）へ再接続されたことを確認します
            reloaded = json.loads(state_path.read_text(encoding="utf-8"))
            # 残存2件を確認します
            self.assertEqual([x["issue_number"] for x in reloaded["local_stack"]], [91, 93])
            # #93 の親ブランチが #91 になっていることを確認します
            self.assertEqual(reloaded["local_stack"][1]["base_branch"], b1["head_branch"])
            # 既定隔離のため escalated_stack_branches へ #92 が退避記録されたことを確認します
            self.assertEqual(reloaded["escalated_stack_branches"][0]["issue_number"], 92)

            # 2. main へ競合する変更を積んで restack-stack CLI が conflict abort + status="conflict" + exit code 1 を返すことを検証します
            subprocess.run(["git", "checkout", "main"], cwd=str(work_dir), check=True, capture_output=True)
            # shared.txt に競合内容を書込みます
            (work_dir / "shared.txt").write_text("conflicting main change\n", encoding="utf-8")
            # ステージングします
            subprocess.run(["git", "add", "shared.txt"], cwd=str(work_dir), check=True, capture_output=True)
            # 競合基点コミットをmainへ積みます
            subprocess.run(["git", "commit", "-m", "[Squash]fix: main側でshared変更"], cwd=str(work_dir), check=True, capture_output=True)

            # restack-stack CLI を実行して競合安全復帰を確認します
            rst_buf = io.StringIO()
            # 標準出力を捕捉します
            with redirect_stdout(rst_buf):
                # restack-stack サブコマンドを実行します
                rst_rc = autonomous_dev_loop.main(
                    ["restack-stack", "--repo-root", str(work_dir), "--state-json", str(state_path)]
                )
            # 競合終了コード 1 を確認します
            self.assertEqual(rst_rc, 1, rst_buf.getvalue())
            # 状態ファイルで #91 が conflict になり、作業ツリーに rebase-merge が残っていないことを確認します
            reloaded_cf = json.loads(state_path.read_text(encoding="utf-8"))
            # conflict 状態を確認します
            self.assertEqual(reloaded_cf["local_stack"][0]["status"], "conflict")
            # rebase進行中ディレクトリ不在を確認します
            self.assertFalse((work_dir / ".git" / "rebase-merge").exists())

    # @test TEST-ST-046 @test TEST-ST-047 E2E3段公開・Restack総合検証および統制文書同期・Q-09衛生総合検証を行います
    def test_system_e2e_stacked_publish_and_governance_hygiene(self) -> None:
        # 1. 実リポジトリのガバナンス文書同期・サイズ上限・ポリシー記載を検証します
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # GEMINI.md を読み込みます
        gemini_text = (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8")
        # 完全一致を確認します
        self.assertEqual(agents_text, gemini_text)
        # ipa-process-gate.md のサイズ上限24,000バイト以下を確認します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        # バイト上限を確認します
        self.assertLessEqual(gate_path.stat().st_size, 24000)
        # [Squash] およびオーナー専用・外部コラボレーターPR限定記載を確認します
        for doc_path in (
            gate_path,
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / ".agents" / "skills" / "github-workflows" / "SKILL.md",
            REPO_ROOT / "CONTRIBUTING.md",
        ):
            # 文書テキストを読み込みます
            txt = doc_path.read_text(encoding="utf-8")
            # Squash規約記載を確認します
            self.assertIn("[Squash]", txt, doc_path.name)
            # PR経由限定記載を確認します
            self.assertIn("PR", txt, doc_path.name)

        # 2. 実テンプレート tpl_95 が validate-doc --template を通過することを検証します
        tpl95_res = autonomous_dev_loop.validate_document_file(
            REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md",
            doc_type="issue-comment",
            is_template=True,
        )
        # PASS 判定を確認します
        self.assertEqual(tpl95_res["decision"], "PASS", tpl95_res)

        # 3. 3段スタック（#101 -> #102 -> #103）の連続公開＋自動Restack E2Eを検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ベアリモート付き一時リポジトリを構築します
            work_dir, bare_dir = _init_repo_with_bare_origin(Path(tmp_dir))
            # 状態ファイルパスを定義します
            state_path = work_dir / "docs" / "reports" / "daemon_state.json"
            # 3段のスタックブランチを作成します
            s1 = _create_stacked_branch(work_dir, 0, 101, "PBI-101", "feat/antigravity-2.0/issue-101/step-1", "main", "f1.txt", "v1", "ready_to_publish")
            # 2段目を作成します
            s2 = _create_stacked_branch(work_dir, 1, 102, "PBI-102", "feat/antigravity-2.0/issue-102/step-2", s1["head_branch"], "f2.txt", "v2", "waiting_parent")
            # 3段目を作成します
            s3 = _create_stacked_branch(work_dir, 2, 103, "PBI-103", "feat/antigravity-2.0/issue-103/step-3", s2["head_branch"], "f3.txt", "v3", "waiting_parent")
            # 初期状態を保存します
            state = autonomous_daemon.normalize_daemon_state({"local_stack": [s1, s2, s3], "stack_head_branch": s3["head_branch"]})
            # 原子的保存を行います
            autonomous_daemon._atomic_write_json(state_path, state)

            # モックAPIハンドラを定義します
            def e2e_urlopen(req: object, timeout: float = 10.0) -> _FakeHttpResponse:
                # URLとメソッドを取得します
                url = req.full_url  # type: ignore[attr-defined]
                # メソッドを取得します
                method = req.get_method()  # type: ignore[attr-defined]
                # /user 応答です
                if url.endswith("/user"):
                    # オーナー情報を返却します
                    return _FakeHttpResponse({"login": "N-Y-Public", "id": 330902043})
                # GET issue 応答は自動クローズ済みを返却します
                if method == "GET" and "/issues/" in url:
                    # closed 状態を返却します
                    return _FakeHttpResponse({"state": "closed"})
                # POST comments 応答です
                return _FakeHttpResponse({"id": 99})

            # #101 を公開すると #102 が先頭、#103 が2段目へ自動連鎖することを検証します
            r1 = autonomous_daemon.publish_bottom_stack_branch(
                work_dir, state, state_json_path=state_path, urlopen_fn=e2e_urlopen, github_token="ghp_testtoken123456"
            )
            # 公開成功を確認します
            self.assertEqual(r1["status"], "PUBLISHED")
            # 残存2件の順序・ステータスを確認します
            self.assertEqual([x["issue_number"] for x in state["local_stack"]], [102, 103])
            # #102 が ready_to_publish になったことを確認します
            self.assertEqual(state["local_stack"][0]["status"], "ready_to_publish")
            # #103 が waiting_parent のままで親が #102 になっていることを確認します
            self.assertEqual(state["local_stack"][1]["base_branch"], s2["head_branch"])

            # 続けて #102 を公開すると #103 が先頭へ到達することを検証します
            r2 = autonomous_daemon.publish_bottom_stack_branch(
                work_dir, state, state_json_path=state_path, urlopen_fn=e2e_urlopen, github_token="ghp_testtoken123456"
            )
            # 公開成功を確認します
            self.assertEqual(r2["status"], "PUBLISHED")
            # 残存 #103 が ready_to_publish になっていることを確認します
            self.assertEqual([x["issue_number"] for x in state["local_stack"]], [103])
            # 先頭状態を確認します
            self.assertEqual(state["local_stack"][0]["status"], "ready_to_publish")

        # 4. 本PBIで変更・追加した主要ファイルの Q-09（ホスト固有絶対パス・ハングル文字0件）を検証します
        q09_files = [
            REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md",
            REPO_ROOT / ".githooks" / "commit-msg",
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "autonomous_dev_loop.py",
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / "GEMINI.md",
            REPO_ROOT / "CONTRIBUTING.md",
            gate_path,
            REPO_ROOT / ".agents" / "skills" / "github-workflows" / "SKILL.md",
            Path(__file__),
        ]
        # 各ファイルを走査してQ-09違反が0件であることを確認します
        for fpath in q09_files:
            # UTF-8で読み込みます
            content = fpath.read_text(encoding="utf-8")
            # ホスト絶対パス非混入を確認します
            self.assertIsNone(HOST_PATH_PATTERN.search(content), f"Host path in {fpath.name}")
            # ハングル非混入を確認します
            self.assertIsNone(HANGUL_PATTERN.search(content), f"Hangul in {fpath.name}")
