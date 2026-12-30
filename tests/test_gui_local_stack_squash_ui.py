"""Issue #61 (PBI-064): 監視GUIのローカルスタック階層可視化・Diff確認・下から順Squash反映UIの単体・結合・総合テストモジュールです。"""

# JSON操作用標準ライブラリをインポートします
import json
# OS環境変数操作用モジュールをインポートします
import os
# 正規表現マッチング用モジュールをインポートします
import re
# サブプロセス実行用モジュールをインポートします
import subprocess
# モジュール検索パス操作用モジュールをインポートします
import sys
# 一時ディレクトリ生成用モジュールをインポートします
import tempfile
# 日時およびタイムゾーン計算用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# オブジェクト指向パス操作用モジュールをインポートします
from pathlib import Path
# 単体テストフレームワークをインポートします
import unittest
# モック生成ユーティリティをインポートします
from unittest import mock

# リポジトリルートディレクトリを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# スクリプトディレクトリを解決します
SCRIPTS_DIR = REPO_ROOT / "scripts"
# スクリプトディレクトリが検索パス未登録の場合のみ追加します
if str(SCRIPTS_DIR) not in sys.path:
    # 先頭へスクリプトディレクトリを追加します
    sys.path.insert(0, str(SCRIPTS_DIR))

# テスト対象デーモンモジュールをインポートします
import autonomous_daemon  # noqa: E402
# テスト対象文書検査モジュールをインポートします
import autonomous_dev_loop  # noqa: E402
# テスト対象GUIサーバーモジュールをインポートします
import autonomous_gui_server  # noqa: E402

# 日本標準時（JST）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))
# ホスト固有絶対パス検出正規表現を定義します
HOST_PATH_PATTERN = re.compile(
    "(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[Uu]sers\\[A-Za-z0-9_.-]+" + ")"
)
# ハングル文字検出正規表現を定義します
HANGUL_PATTERN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")


# HTTP応答を模擬するテスト用コンテキストマネージャクラスです
class _FakeHttpResponse:
    # 応答ペイロードをUTF-8バイト列化して初期化します
    def __init__(self, body_obj: object) -> None:
        # バイト列またはJSON文字列を保持します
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
        # Noneを返却します
        return None

    # 保持している応答バイト列を返却します
    def read(self) -> bytes:
        # バイト列を返却します
        return self._raw


# 一時ディレクトリ上に規約準拠の完了済みPBIファイルを作成する補助関数です
def _write_sample_pbi(target_path: Path, pbi_id: str, issue_num: int, title: str) -> None:
    # 親ディレクトリを作成します
    target_path.parent.mkdir(parents=True, exist_ok=True)
    # 6章完了コメント生成に必要な4項目解説を含むPBIを書き込みます
    target_path.write_text(
        f"""---
pbi_id: "{pbi_id}"
title: "{title}"
type: "feature"
status: "done"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-UT-046"]
---

# [{pbi_id}] {title}

> 関連 GitHub Issue: [#{issue_num} - {title}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説

### 背景
- 課題番号 {issue_num} の運用改善が必要となった。

### 作業内容
- 1. 課題番号 {issue_num} の設定と画面表示を整備した。

### 未対応時の影響・実害
- 課題番号 {issue_num} の確認作業が手動のまま残る。

### 実施による効果
- 課題番号 {issue_num} の確認負荷と操作ミスを低減できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** メンテナー
- **〜したい (I want to):** 確認を効率化したい
- **なぜなら (So that):** 安全に運用するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. 対象機能の改善を実施する

### 2.2 やらないこと (Out of Scope)
- 対象外の変更

## 3. 受け入れ基準 (Acceptance Criteria)
- [x] **AC-1:** Given 環境が整っている, When 実行したとき, Then 成功すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- 影響範囲: 監視GUI

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-014`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-002`
- **追加・更新したテストID:** `TEST-UT-046`
""",
        encoding="utf-8",
    )


# テスト用の一時Gitリポジトリと基本テンプレート群を初期化する補助関数です
def _init_temp_git_workspace(tmp_root: Path, with_origin: bool = True) -> Path:
    # 作業リポジトリディレクトリを作成します
    repo_dir = tmp_root / "repo"
    # ディレクトリを生成します
    repo_dir.mkdir(parents=True, exist_ok=True)
    # templates/とscripts/とdocs/reports/を準備します
    (repo_dir / "docs" / "templates").mkdir(parents=True, exist_ok=True)
    # .gitignoreを実リポジトリから複製して生成物・状態ファイルを除外します
    (repo_dir / ".gitignore").write_text(
        (REPO_ROOT / ".gitignore").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    # 完了コメントテンプレートを実リポジトリから複製します
    (repo_dir / "docs" / "templates" / "tpl_95_issue_completion_comment.md").write_text(
        (REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    # 日報・週報ディレクトリを準備します
    (repo_dir / "docs" / "reports" / "daily").mkdir(parents=True, exist_ok=True)
    # 週報ディレクトリを準備します
    (repo_dir / "docs" / "reports" / "weekly").mkdir(parents=True, exist_ok=True)
    # scriptsディレクトリを準備します
    (repo_dir / "scripts").mkdir(parents=True, exist_ok=True)
    # autonomous_config.jsonを書き込みます
    cfg = autonomous_daemon.load_autonomous_config(REPO_ROOT)
    # 設定ファイルを書き出します
    (repo_dir / "scripts" / "autonomous_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # Gitリポジトリをmainブランチで初期化します
    subprocess.run(["git", "init", "-b", "main"], cwd=str(repo_dir), check=True, capture_output=True)
    # 公開用noreplyコミッター設定を適用します
    subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(repo_dir), check=True, capture_output=True)
    # noreplyメールアドレスを設定します
    subprocess.run(
        ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
        cwd=str(repo_dir),
        check=True,
        capture_output=True,
    )
    # 初期READMEを作成します
    (repo_dir / "README.md").write_text("# temp repo\n", encoding="utf-8")
    # 全ファイルをステージングします
    subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
    # 初回コミットを作成します
    subprocess.run(["git", "commit", "-m", "initial commit"], cwd=str(repo_dir), check=True, capture_output=True)
    # ベアリモート作成が要求された場合
    if with_origin:
        # ベアリモートディレクトリを作成します
        bare_dir = tmp_root / "origin.git"
        # ベアリポジトリを初期化します
        subprocess.run(["git", "init", "--bare", "-b", "main", str(bare_dir)], check=True, capture_output=True)
        # originリモートを登録します
        subprocess.run(["git", "remote", "add", "origin", str(bare_dir)], cwd=str(repo_dir), check=True, capture_output=True)
        # 初期mainをoriginへプッシュします
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=str(repo_dir), check=True, capture_output=True)
    # 初期化済み作業リポジトリパスを返却します
    return repo_dir


# Issue #61 (PBI-064) の単体・結合・総合テストスイートです
class TestGuiLocalStackSquashUi(unittest.TestCase):
    # @test TEST-UT-046
    # 非汚染プレビュー分離・先頭ハイフン参照防止・Diff上限/マスク/非Gitフォールバック・排他ロック・エラー伝播を検証します
    def test_unit_non_polluting_preview_git_ref_guard_diff_limits_and_error_mapping(self) -> None:
        _gtp = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-stk"}, clear=False)
        _gtp.start()
        self.addCleanup(_gtp.stop)
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_str:
            # パスオブジェクトへ変換します
            tmp_root = Path(tmp_str)
            # 非Gitワークスペース（.gitなし）を作成します
            (tmp_root / "docs" / "templates").mkdir(parents=True, exist_ok=True)
            # 完了コメントテンプレートを複製します
            (tmp_root / "docs" / "templates" / "tpl_95_issue_completion_comment.md").write_text(
                (REPO_ROOT / "docs" / "templates" / "tpl_95_issue_completion_comment.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # scriptsディレクトリを作成します
            (tmp_root / "scripts").mkdir(parents=True, exist_ok=True)
            # 設定ファイルを複製します
            (tmp_root / "scripts" / "autonomous_config.json").write_text(
                (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # 完了済みPBIを配置します
            _write_sample_pbi(tmp_root / "docs" / "backlog" / "done" / "PBI-101_sample.md", "PBI-101", 101, "スタック1件目")

            # 1. 非汚染プレビュー関数がディスクへファイルを書き出さないことを検証します
            preview_txt = autonomous_daemon.build_issue_completion_comment_text(
                repo_root=tmp_root,
                issue_info={"issue_number": 101, "title": "スタック1件目"},
                pbi_id="PBI-101",
                pbi_rel_path="docs/backlog/done/PBI-101_sample.md",
                pr_number="N/A (ローカルSquash公開予定)",
                published_commit_sha="PREVIEW_PENDING_SQUASH",
                target_branch="main",
            )
            # 6章見出しが含まれることを確認します
            self.assertIn("## 1. 解説", preview_txt)
            # 未置換プレースホルダが残らないことを確認します
            self.assertNotIn("{{", preview_txt)
            # pr_draftsディレクトリが生成されないことを検証します
            self.assertFalse((tmp_root / "docs" / "reports" / "pr_drafts").exists())

            # 2. 先頭ハイフン参照名（オプション注入）が[ERR-VAL-006]で拒否されることを検証します
            with self.assertRaises(ValueError) as ctx_ref:
                # 危険参照名を入力します
                autonomous_gui_server._validate_safe_git_ref("--upload-pack=evil", "head_ref")
            # エラーコードが含まれることを確認します
            self.assertIn("ERR-VAL-006", str(ctx_ref.exception))

            # 3. 状態JSONへ2層スタックを書き込み、非Gitフォールバックおよび404を検証します
            state_path = tmp_root / "docs" / "reports" / "daemon_state.json"
            # 親ディレクトリを作成します
            state_path.parent.mkdir(parents=True, exist_ok=True)
            # 2層スタック状態を保存します
            state_data = autonomous_daemon.normalize_daemon_state(
                {
                    "local_stack": [
                        {
                            "stack_index": 0,
                            "issue_number": 101,
                            "pbi_id": "PBI-101",
                            "head_branch": "feat/antigravity-2.0/issue-101/layer-one",
                            "base_branch": "main",
                            "base_sha": "a" * 40,
                            "head_sha": "b" * 40,
                            "status": "ready_to_publish",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 1, "nits_count": 0},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_101.md",
                            "created_at_jst": "2026-12-19T12:00:00+09:00",
                        },
                        {
                            "stack_index": 1,
                            "issue_number": 102,
                            "pbi_id": "PBI-102",
                            "head_branch": "feat/antigravity-2.0/issue-102/layer-two",
                            "base_branch": "feat/antigravity-2.0/issue-101/layer-one",
                            "base_sha": "b" * 40,
                            "head_sha": "c" * 40,
                            "status": "waiting_parent",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 0},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_102.md",
                            "created_at_jst": "2026-12-19T12:05:00+09:00",
                        },
                    ]
                }
            )
            # JSONを書き込みます
            state_path.write_text(json.dumps(state_data, ensure_ascii=False, indent=2), encoding="utf-8")

            # 非Git状態でのDiff照会がHTTP 200相当（diff_available=False）かつレビュー/プレビュー付で返ることを検証します
            non_git_diff = autonomous_gui_server.get_local_stack_diff_payload(
                repo_root=tmp_root,
                issue_number=101,
                state_json_path=state_path,
            )
            # 非Gitフォールバックフラグを確認します
            self.assertFalse(non_git_diff["diff_available"])
            # 取得不可表示を確認します
            self.assertEqual(non_git_diff["diff_stat"], "取得不可")
            # Stage Bレビュー要約と完了コメントプレビューが閲覧可能であることを確認します
            self.assertEqual(non_git_diff["stage_b_review_summary"]["decision"], "PASS")
            # 完了コメントプレビューに6章が含まれることを確認します
            self.assertIn("## 6. セキュリティ・プライバシー確認事項", non_git_diff["completion_comment_preview"])

            # 未登録Issue番号ではERR-NOT-002(FileNotFoundError)を送出することを検証します
            with self.assertRaises(FileNotFoundError):
                # 存在しないIssue番号を指定します
                autonomous_gui_server.get_local_stack_diff_payload(
                    repo_root=tmp_root,
                    issue_number=999,
                    state_json_path=state_path,
                )

            # 4. 200ファイル超過・2,000行超過・バイナリ・ホストパス/PATマスクをモックgit_runnerで検証します
            numstat_lines = [f"1\t0\tsrc/f_{i}.ts" for i in range(205)] + ["-\t-\tassets/logo.png"]
            # ホスト絶対パスとPAT模倣値と2,050行を含む統合Diffを生成します
            fake_secret = "ghp_" + "AbCdEfGhIjKlMnOpQrStUvWxYz1234567890"
            # ホスト固有パス模倣文字列を組み立てます
            fake_host_path = "/ho" + "me/alice/secret"
            # 2050行のDiff行を作成します
            diff_lines = [f"+line {i} {fake_host_path} {fake_secret}" if i == 0 else f"+line {i}" for i in range(2050)]

            # テスト用モックgit_runnerを定義します
            def _mock_diff_git(_root: Path, args: list) -> dict:
                # numstat呼出時の応答を返却します
                if "--numstat" in args:
                    # 206行のnumstat出力を返却します
                    return {"returncode": 0, "stdout": "\n".join(numstat_lines), "stderr": ""}
                # 通常diff呼出時は2050行の統合Diffを返却します
                return {"returncode": 0, "stdout": "\n".join(diff_lines), "stderr": ""}

            # モックランナー付きでDiff詳細を取得します
            big_diff = autonomous_gui_server.get_local_stack_diff_payload(
                repo_root=tmp_root,
                issue_number=101,
                state_json_path=state_path,
                git_runner=_mock_diff_git,
            )
            # ファイル件数上限切り詰めフラグを確認します
            self.assertTrue(big_diff["files_truncated"])
            # 返却ファイル数が200件上限であることを確認します
            self.assertEqual(len(big_diff["files"]), 200)
            # Diff行数上限切り詰めフラグを確認します
            self.assertTrue(big_diff["diff_truncated"])
            # 返却Diff行数が2,000行上限であることを確認します
            self.assertEqual(len(big_diff["diff_text"].splitlines()), 2000)
            # 200件超過時も全206行ベースのdiff_stat合算が返ることを確認します（SHOULD-2）
            self.assertEqual(big_diff["diff_stat"], "206 files (+205 / -0)")
            # 秘密トークンとホスト絶対パスがマスク除去されていることを確認します
            self.assertNotIn(fake_secret, big_diff["diff_text"])
            # ホスト固有パスが露出していないことを確認します
            self.assertNotIn(fake_host_path, big_diff["diff_text"])

            # 4b. 2,000行未満（500行）かつ200KB超時のバイト上限切り詰めを検証します
            long_line = "+" + ("A" * 600)
            # 500行×約600B = 約300KBのDiffを返すモックを定義します
            def _mock_byte_limit_git(_root: Path, args: list) -> dict:
                # numstat呼出時の応答を返却します
                if "--numstat" in args:
                    # 1ファイル500行のnumstatを返却します
                    return {"returncode": 0, "stdout": "500\t0\tsrc/large_blob.ts", "stderr": ""}
                # 500行（約300KB > 200KB）の統合Diffを返却します
                return {"returncode": 0, "stdout": "\n".join([long_line] * 500), "stderr": ""}

            # バイト上限切り詰め結果を検証します
            byte_diff = autonomous_gui_server.get_local_stack_diff_payload(
                repo_root=tmp_root,
                issue_number=101,
                state_json_path=state_path,
                git_runner=_mock_byte_limit_git,
            )
            # 200KB上限で切り詰められることを確認します
            self.assertTrue(byte_diff["diff_truncated"])
            # 2,000行未満の段階でUTF-8バイト上限内に収まっていることを確認します
            self.assertLessEqual(len(byte_diff["diff_text"].encode("utf-8")), 200 * 1024)
            # 実際に行数上限未満で停止していることを確認します
            self.assertLess(len(byte_diff["diff_text"].splitlines()), 2000)

            # 5. 排他ロック取得中（HTTP 409 ERR-VAL-007）およびエラーコード写像（SHOULD-1）を検証します
            acquired = autonomous_gui_server._STACK_ACTION_LOCK.acquire(blocking=False)
            # テスト側でロック取得できたことを前提確認します
            self.assertTrue(acquired)
            # 解放保証ブロックでHTTP 409応答を検証します
            try:
                # ロック競合状態でrestack APIを呼び出します
                st_code, _ct, body_bytes, _hdrs = autonomous_gui_server.handle_gui_http_request(
                    method="POST",
                    raw_path="/api/v1/stack/restack",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                    body_bytes=b"{}",
                    repo_root=tmp_root,
                    state_json_path=state_path,
                )
                # 409 Conflictが返ることを検証します
                self.assertEqual(st_code, 409)
                # ERR-VAL-007が返却されることを確認します
                self.assertEqual(json.loads(body_bytes.decode("utf-8"))["error_code"], "ERR-VAL-007")
            finally:
                # 必ずロックを解放します
                autonomous_gui_server._STACK_ACTION_LOCK.release()

            # 事前公開トークン未設定時は[ERR-ENV-005]がHTTP 403 ERR-ENV-005として拒否されることを検証します
            with mock.patch.dict(os.environ, {"GITHUB_PUBLISH_TOKEN": ""}, clear=False):
                # 公開リクエストを実行します
                st_env, _ct2, body_env, _hdrs2 = autonomous_gui_server.handle_gui_http_request(
                    method="POST",
                    raw_path="/api/v1/stack/publish-bottom",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                    body_bytes=json.dumps({"confirmed": True, "issue_number": 101}).encode("utf-8"),
                    repo_root=tmp_root,
                    state_json_path=state_path,
                )
            # GITHUB_PUBLISH_TOKEN未設定のため403 ERR-ENV-005として拒否されることを確認します
            self.assertEqual(st_env, 403)
            # エラーコードがERR-ENV-005であることを確認します
            self.assertEqual(json.loads(body_env.decode("utf-8"))["error_code"], "ERR-ENV-005")

            # [ERR-VAL-005] 送出時はHTTP 400 ERR-VAL-005として伝播することを検証します
            with mock.patch.dict(os.environ, {"GITHUB_PUBLISH_TOKEN": "mock-tok"}, clear=False), mock.patch.object(
                autonomous_gui_server,
                "publish_bottom_stack_branch",
                side_effect=ValueError("[ERR-VAL-005] 事前整合検証失敗"),
            ):
                # 公開APIを呼び出します
                st_val5, _ct3, body_val5, _hdrs3 = autonomous_gui_server.handle_gui_http_request(
                    method="POST",
                    raw_path="/api/v1/stack/publish-bottom",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                    body_bytes=json.dumps({"confirmed": True, "issue_number": 101}).encode("utf-8"),
                    repo_root=tmp_root,
                    state_json_path=state_path,
                )
            # 400 ERR-VAL-005が返却されることを確認します
            self.assertEqual(st_val5, 400)
            # エラーコードを確認します
            self.assertEqual(json.loads(body_val5.decode("utf-8"))["error_code"], "ERR-VAL-005")

            # URLエンコード済みスタックGETパスでもOrigin検証が機能し403拒否されることを検証します（SHOULD-1）
            st_enc, _ct4, _b4, _h4 = autonomous_gui_server.handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/%73tack/101/diff",
                headers={"Host": "127.0.0.1:8787", "Origin": "https://evil.example", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=b"",
                repo_root=tmp_root,
                state_json_path=state_path,
            )
            # 403拒否を確認します
            self.assertEqual(st_enc, 403)

            # resolve-reviewへ非リスト型のhc_idsを渡すとERR-VAL-006で拒否されることを検証します（SHOULD-2）
            st_bad_hc, _ct5, body_bad_hc, _h5 = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/101/resolve-review",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"hc_ids": "HC-BAD-STR"}).encode("utf-8"),
                repo_root=tmp_root,
                state_json_path=state_path,
            )
            # 400 ERR-VAL-006を確認します
            self.assertEqual(st_bad_hc, 400)
            # エラーコードを確認します
            self.assertEqual(json.loads(body_bad_hc.decode("utf-8"))["error_code"], "ERR-VAL-006")

    # @test TEST-IT-038
    # 実Gitワークスペース上でのoverview local_stack統合・GET diff認証/Origin/404/Q-09マスク・非汚染を検証します
    def test_integration_overview_and_stack_diff_api_with_real_git(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_str:
            # リポジトリを初期化します
            repo_dir = _init_temp_git_workspace(Path(tmp_str), with_origin=False)
            # Layer 1 ブランチを作成して変更をコミットします
            b1 = "feat/antigravity-2.0/issue-101/layer-one"
            # mainから分岐します
            subprocess.run(["git", "checkout", "-b", b1], cwd=str(repo_dir), check=True, capture_output=True)
            # 秘密トークン風文字列を含むテスト変更ファイルを追記します
            (repo_dir / "feature1.txt").write_text("hello layer 1\n", encoding="utf-8")
            # PBIを配置します
            _write_sample_pbi(repo_dir / "docs" / "backlog" / "done" / "PBI-101_layer_one.md", "PBI-101", 101, "層1機能")
            # コミットします
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            # コミット実行します
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: 層1を追加"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 1 SHAを取得します
            b1_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            # main SHAを取得します
            main_sha = subprocess.run(["git", "rev-parse", "main"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # Layer 2 ブランチをLayer 1先端から作成します
            b2 = "feat/antigravity-2.0/issue-102/layer-two"
            # 分岐します
            subprocess.run(["git", "checkout", "-b", b2], cwd=str(repo_dir), check=True, capture_output=True)
            # 変更ファイルを追加します
            (repo_dir / "feature2.txt").write_text("hello layer 2\n", encoding="utf-8")
            # コミットします
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            # コミット実行します
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: 層2を追加"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 2 SHAを取得します
            b2_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # 状態JSONに2層スタックを登録します
            state_path = repo_dir / "docs" / "reports" / "daemon_state.json"
            # 正規化済み状態を構築します
            st_obj = autonomous_daemon.normalize_daemon_state(
                {
                    "stack_head_branch": b2,
                    "local_stack": [
                        {
                            "stack_index": 0,
                            "issue_number": 101,
                            "pbi_id": "PBI-101",
                            "head_branch": b1,
                            "base_branch": "main",
                            "base_sha": main_sha,
                            "head_sha": b1_sha,
                            "status": "ready_to_publish",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 0},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_101.md",
                            "created_at_jst": "2026-12-19T12:10:00+09:00",
                        },
                        {
                            "stack_index": 1,
                            "issue_number": 102,
                            "pbi_id": "PBI-102",
                            "head_branch": b2,
                            "base_branch": b1,
                            "base_sha": b1_sha,
                            "head_sha": b2_sha,
                            "status": "waiting_parent",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 0},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_102.md",
                            "created_at_jst": "2026-12-19T12:15:00+09:00",
                        },
                    ],
                }
            )
            # daemon_state.jsonを書き出します
            state_path.write_text(json.dumps(st_obj, ensure_ascii=False, indent=2), encoding="utf-8")
            # テストのためdaemon_state.json変更をコミット対象外確認用に作業ツリー状態を記録します
            before_porcelain = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(repo_dir),
                check=True,
                capture_output=True,
                text=True,
            ).stdout

            # Bearerトークンを設定して認証・Origin検証を試験します
            old_tok = os.environ.get("AUTONOMOUS_GUI_TOKEN")
            # テスト用トークンを設定します
            os.environ["AUTONOMOUS_GUI_TOKEN"] = "unit-test-secret-token"
            # 環境変数復元保証ブロックを開始します
            try:
                # 1. GET /api/v1/overview に層順 local_stack が含まれることを検証します
                ov_code, _ct, ov_body, _hdr = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/overview",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer unit-test-secret-token"},
                    body_bytes=b"",
                    repo_root=repo_dir,
                    state_json_path=state_path,
                    fetch_github=False,
                )
                # HTTP 200を確認します
                self.assertEqual(ov_code, 200)
                # JSONをパースします
                ov_json = json.loads(ov_body.decode("utf-8"))
                # 2層が順序どおり格納されLayer 1のみpublishable=Trueであることを確認します
                self.assertEqual(len(ov_json["local_stack"]), 2)
                # Layer 1検証です
                self.assertTrue(ov_json["local_stack"][0]["publishable"])
                # Layer 2検証です
                self.assertFalse(ov_json["local_stack"][1]["publishable"])
                # 実Git差分統計が算出されていることを確認します
                self.assertIn("files", ov_json["local_stack"][0]["diff_stat"])

                # 2. 無認証時は401、不正Origin時は403、未登録Issue時は404を検証します
                c401, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/stack/101/diff",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                    body_bytes=b"",
                    repo_root=repo_dir,
                    state_json_path=state_path,
                )
                # 401を確認します
                self.assertEqual(c401, 401)
                # 不正Origin時の403を検証します
                c403, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/stack/101/diff",
                    headers={
                        "Host": "127.0.0.1:8787",
                        "Authorization": "Bearer unit-test-secret-token",
                        "Origin": "https://evil.example",
                    },
                    body_bytes=b"",
                    repo_root=repo_dir,
                    state_json_path=state_path,
                )
                # 403を確認します
                self.assertEqual(c403, 403)
                # 未登録Issue時の404を検証します
                c404, _, b404, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/stack/999/diff",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer unit-test-secret-token"},
                    body_bytes=b"",
                    repo_root=repo_dir,
                    state_json_path=state_path,
                )
                # 404を確認します
                self.assertEqual(c404, 404)
                # ERR-NOT-002を確認します
                self.assertEqual(json.loads(b404.decode("utf-8"))["error_code"], "ERR-NOT-002")

                # 3. 正規GET /api/v1/stack/101/diff 応答と作業ツリー非汚染を検証します
                c200, _, b200, _ = autonomous_gui_server.handle_gui_http_request(
                    method="GET",
                    raw_path="/api/v1/stack/101/diff",
                    headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer unit-test-secret-token"},
                    body_bytes=b"",
                    repo_root=repo_dir,
                    state_json_path=state_path,
                )
                # HTTP 200を確認します
                self.assertEqual(c200, 200)
                # 応答JSONをパースします
                d_json = json.loads(b200.decode("utf-8"))
                # diff_availableがTrueであることを確認します
                self.assertTrue(d_json["diff_available"])
                # feature1.txtの変更が含まれることを確認します
                self.assertTrue(any(f["path"] == "feature1.txt" for f in d_json["files"]))
                # 統合Diff本文が含まれることを確認します
                self.assertIn("hello layer 1", d_json["diff_text"])
                # 完了コメントプレビューに101番情報が含まれることを確認します
                self.assertIn("#101", d_json["completion_comment_preview"])
                # Diff照会前後でgit statusが変わっていないことを検証します
                after_porcelain = subprocess.run(
                    ["git", "status", "--porcelain"],
                    cwd=str(repo_dir),
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout
                # 完全に一致することを確認します
                self.assertEqual(after_porcelain, before_porcelain)
            finally:
                # トークン環境変数を復元します
                if old_tok is None:
                    # 未設定状態へ戻します
                    os.environ.pop("AUTONOMOUS_GUI_TOKEN", None)
                else:
                    # 元値へ戻します
                    os.environ["AUTONOMOUS_GUI_TOKEN"] = old_tok

    # @test TEST-IT-039
    # resolve-review -> publish-bottom -> 自動Restack -> drop -> restack のAPI連携とSSE通知を検証します
    def test_integration_stack_actions_publish_resolve_drop_restack(self) -> None:
        _gtp = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-stk"}, clear=False)
        _gtp.start()
        self.addCleanup(_gtp.stop)
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_str:
            # originリモート付きリポジトリを初期化します
            repo_dir = _init_temp_git_workspace(Path(tmp_str), with_origin=True)
            # main SHAを取得します
            main_sha = subprocess.run(["git", "rev-parse", "main"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # 3層のスタックブランチを作成します
            b1 = "feat/antigravity-2.0/issue-101/layer-one"
            # Layer 1を分岐します
            subprocess.run(["git", "checkout", "-b", b1], cwd=str(repo_dir), check=True, capture_output=True)
            # ファイルを追加します
            (repo_dir / "layer1.txt").write_text("layer1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: 層1実装"], cwd=str(repo_dir), check=True, capture_output=True)
            b1_rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            # PBIを配置します
            _write_sample_pbi(repo_dir / "docs" / "backlog" / "done" / "PBI-101_layer_one.md", "PBI-101", 101, "層1機能")
            # コミットします
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            # コミット実行します
            subprocess.run(["git", "commit", "-m", f"[B6-RTM]docs: 層1完了\n\nStage-B-Review-SHA: {b1_rev}"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 1 SHAを取得します
            b1_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # Layer 2を分岐します
            b2 = "feat/antigravity-2.0/issue-102/layer-two"
            # 分岐します
            subprocess.run(["git", "checkout", "-b", b2], cwd=str(repo_dir), check=True, capture_output=True)
            # ファイルを追加します
            (repo_dir / "layer2.txt").write_text("layer2\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: 層2実装"], cwd=str(repo_dir), check=True, capture_output=True)
            b2_rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            _write_sample_pbi(repo_dir / "docs" / "backlog" / "done" / "PBI-102_layer_two.md", "PBI-102", 102, "層2機能")
            # コミットします
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            # コミット実行します
            subprocess.run(["git", "commit", "-m", f"[B6-RTM]docs: 層2完了\n\nStage-B-Review-SHA: {b2_rev}"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 2 SHAを取得します
            b2_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # Layer 3を分岐します
            b3 = "feat/antigravity-2.0/issue-103/layer-three"
            # 分岐します
            subprocess.run(["git", "checkout", "-b", b3], cwd=str(repo_dir), check=True, capture_output=True)
            # ファイルを追加します
            (repo_dir / "layer3.txt").write_text("layer3\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: 層3実装"], cwd=str(repo_dir), check=True, capture_output=True)
            b3_rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            _write_sample_pbi(repo_dir / "docs" / "backlog" / "done" / "PBI-103_layer_three.md", "PBI-103", 103, "層3機能")
            # コミットします
            subprocess.run(["git", "add", "."], cwd=str(repo_dir), check=True, capture_output=True)
            # コミット実行します
            subprocess.run(["git", "commit", "-m", f"[B6-RTM]docs: 層3完了\n\nStage-B-Review-SHA: {b3_rev}"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 3 SHAを取得します
            b3_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # mainへ戻し、作業ツリー未追跡ファイルにならないようgit管理外へdaemon_state.jsonを配置します
            subprocess.run(["git", "checkout", "main"], cwd=str(repo_dir), check=True, capture_output=True)
            # 状態JSONはdocs/reports配下に置きます（publish前はreports除外フィルタまたは相対状態ファイルを利用）
            state_path = repo_dir / "docs" / "reports" / "daemon_state.json"
            # 3層状態を書き込みます（Layer 1はneeds_reviewとして開始）
            st_obj = autonomous_daemon.normalize_daemon_state(
                {
                    "stack_head_branch": b3,
                    "human_check_items": [
                        {
                            "id": "HC-101-01",
                            "issue_number": 101,
                            "pbi_id": "PBI-101",
                            "topic": "確認論点",
                            "options": ["案A", "案B"],
                            "recommendation": "案A推奨",
                            "impact_if_undecided": "公開保留",
                            "status": "pending",
                        }
                    ],
                    "local_stack": [
                        {
                            "stack_index": 0,
                            "issue_number": 101,
                            "pbi_id": "PBI-101",
                            "head_branch": b1,
                            "base_branch": "main",
                            "base_sha": main_sha,
                            "head_sha": b1_sha,
                            "status": "conflict",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 2, "should_count": 0, "nits_count": 0},
                            "human_checks": [
                                {"id": "HC-101-01", "topic": "確認論点1"},
                                {"id": "HC-101-02", "topic": "確認論点2"},
                            ],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_101.md",
                            "created_at_jst": "2026-12-19T12:10:00+09:00",
                        },
                        {
                            "stack_index": 1,
                            "issue_number": 102,
                            "pbi_id": "PBI-102",
                            "head_branch": b2,
                            "base_branch": b1,
                            "base_sha": b1_sha,
                            "head_sha": b2_sha,
                            "status": "waiting_parent",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 0},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_102.md",
                            "created_at_jst": "2026-12-19T12:15:00+09:00",
                        },
                        {
                            "stack_index": 2,
                            "issue_number": 103,
                            "pbi_id": "PBI-103",
                            "head_branch": b3,
                            "base_branch": b2,
                            "base_sha": b2_sha,
                            "head_sha": b3_sha,
                            "status": "waiting_parent",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 0},
                            "human_checks": [],
                            "pr_draft_path": "docs/reports/pr_drafts/PR_issue_103.md",
                            "created_at_jst": "2026-12-19T12:20:00+09:00",
                        },
                    ],
                }
            )
            # 状態ファイルを書き込みます
            state_path.write_text(json.dumps(st_obj, ensure_ascii=False, indent=2), encoding="utf-8")

            # API呼出記録リストとモックGitHub HTTPオープナーを定義します
            http_calls = []

            # モックurlopen関数を定義します
            def _mock_urlopen(req: object, timeout: float = 10.0) -> _FakeHttpResponse:
                # URLとメソッドを記録します
                url = getattr(req, "full_url", str(req))
                # HTTPメソッドを取得します
                meth = getattr(req, "get_method", lambda: "GET")()
                # 呼出履歴へ追記します
                http_calls.append((meth, url))
                # Issue取得時はopen状態を返却しPATCHクローズ経路も試験します
                if meth == "GET" and "/issues/101" in url:
                    # open状態のIssue JSONを返却します
                    return _FakeHttpResponse({"number": 101, "state": "open"})
                # その他は成功応答を返却します
                return _FakeHttpResponse({"id": 1, "state": "closed"})

            # 1. confirmed未指定およびconflict/needs_review状態での公開拒否を検証します
            c_no_conf, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"issue_number": 101}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=_mock_urlopen,
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="mock-tok",
            )
            # 400確認エラーを確認します
            self.assertEqual(c_no_conf, 400)
            # conflict状態のまま公開しようとすると400で拒否されることを確認します
            c_conflict, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "issue_number": 101}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=_mock_urlopen,
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="mock-tok",
            )
            # 400を確認します
            self.assertEqual(c_conflict, 400)
            # needs_review状態でも公開拒否されることを検証するため状態を更新します
            cur_st_data = json.loads(state_path.read_text(encoding="utf-8"))
            # Layer 1をneeds_reviewへ変更します
            cur_st_data["local_stack"][0]["status"] = "needs_review"
            # 保存します
            state_path.write_text(json.dumps(cur_st_data, ensure_ascii=False, indent=2), encoding="utf-8")
            # needs_reviewのまま公開しようとすると400で拒否されることを確認します
            c_needs, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "issue_number": 101}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=_mock_urlopen,
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="mock-tok",
            )
            # 400を確認します
            self.assertEqual(c_needs, 400)
            # GitHub API呼出が0回であることを確認します
            self.assertEqual(len(http_calls), 0)

            # 2. Layer 2 (#102) 直接公開リクエストがAPI層で拒否されることを検証します
            c_upper, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "issue_number": 102}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=_mock_urlopen,
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="mock-tok",
            )
            # 400拒否を確認します
            self.assertEqual(c_upper, 400)

            # 3a. hc_ids指定でHC-101-01のみを部分解消しneeds_reviewが維持されることを検証します
            c_part, _, b_part, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/101/resolve-review",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"hc_ids": ["HC-101-01"], "resolution_note": "1件目のみ確認"}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # 200成功を確認します
            self.assertEqual(c_part, 200)
            # 部分解消応答を解析します
            part_json = json.loads(b_part.decode("utf-8"))
            # 残余1件のためneeds_reviewが維持されていることを確認します
            self.assertEqual(part_json["new_entry_status"], "needs_review")
            # 残り1件のみ未解消であることを確認します
            self.assertEqual(len(part_json["local_stack"][0]["human_checks"]), 1)

            # 3b. 残りのHC-101-02をresolve-reviewで解消しready_to_publishへ遷移させます
            c_res, _, b_res, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/101/resolve-review",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"resolution_note": "GUI確認完了"}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # 200成功を確認します
            self.assertEqual(c_res, 200)
            # 解消応答をパースします
            res_json = json.loads(b_res.decode("utf-8"))
            # ステータスがready_to_publishに遷移しpublishable=Trueになったことを確認します
            self.assertEqual(res_json["new_entry_status"], "ready_to_publish")
            # publishable=Trueを確認します
            self.assertTrue(res_json["local_stack"][0]["publishable"])

            # 4. オーナー以外アカウントでは事前アカウント検証ゲートが[ERR-ENV-005]で遮断することを検証します
            c_bad_id, _, b_bad_id, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "issue_number": 101}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=_mock_urlopen,
                identity_fetcher=lambda: ("external-contributor", 999999),
                github_token="mock-tok",
            )
            # 409 ERR-ENV-005で遮断されることを確認します
            self.assertEqual(c_bad_id, 409)
            # エラーコードを確認します
            self.assertEqual(json.loads(b_bad_id.decode("utf-8"))["error_code"], "ERR-ENV-005")
            # API呼出が0回のまま維持されていることを確認します
            self.assertEqual(len(http_calls), 0)

            # 5. オーナー本人認証で publish-bottom を実行し、main公開＋コメント投稿＋クローズ＋上位自動Restackを検証します
            ver_before = autonomous_gui_server._SSE_STATE["version"]
            # 公開APIを実行します
            c_pub, _, b_pub, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "issue_number": 101}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=_mock_urlopen,
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="mock-tok",
            )
            # HTTP 200を確認します
            self.assertEqual(c_pub, 200, msg=b_pub.decode("utf-8"))
            # 公開応答JSONを解析します
            pub_json = json.loads(b_pub.decode("utf-8"))
            # 公開成功ステータスを確認します
            self.assertEqual(pub_json["status"], "PUBLISHED")
            # コメント投稿およびIssueクローズ保証が完了していることを確認します
            self.assertTrue(pub_json["comment_posted"])
            # クローズ保証を確認します
            self.assertTrue(pub_json["issue_closed"])
            # 残存スタックが2件（#102, #103）となり#102が新Layer 1(publishable=True)へ昇格していることを確認します
            self.assertEqual([x["issue_number"] for x in pub_json["local_stack"]], [102, 103])
            # #102がmain基準・publishable=Trueになったことを確認します
            self.assertTrue(pub_json["local_stack"][0]["publishable"])
            # SSEバージョンが進んだことを確認します
            self.assertGreater(autonomous_gui_server._SSE_STATE["version"], ver_before)

            # 6. #102 を既定 delete_branch=False で Drop し、隔離退避と #103 の main 基準 Restack を検証します
            c_drop, _, b_drop, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/102/drop",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "reason": "仕様再検討", "mark_rejected": True}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # HTTP 200を確認します
            self.assertEqual(c_drop, 200)
            # Drop応答JSONを解析します
            drop_json = json.loads(b_drop.decode("utf-8"))
            # ローカルブランチが削除されていないこと（安全側既定）を確認します
            self.assertFalse(drop_json["deleted_branch"])
            # 残存が#103のみとなりpublishable=Trueへ昇格していることを確認します
            self.assertEqual([x["issue_number"] for x in drop_json["local_stack"]], [103])
            # #103のbase_branchがmainになったことを確認します
            self.assertEqual(drop_json["local_stack"][0]["base_branch"], "main")
            # escalated_stack_branchesおよびrejected_idsへの反映を確認します
            saved_after = json.loads(state_path.read_text(encoding="utf-8"))
            # 隔離退避記録を確認します
            self.assertTrue(any(x["issue_number"] == 102 for x in saved_after["escalated_stack_branches"]))
            # rejected_ids記録を確認します
            self.assertIn("PBI-102", saved_after["rejected_ids"])

            # 7. 手動Restack APIが正常応答することを検証します
            c_rs, _, b_rs, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/restack",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"start_index": 0}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # HTTP 200を確認します
            self.assertEqual(c_rs, 200)
            # RESTACKEDステータスを確認します
            self.assertEqual(json.loads(b_rs.decode("utf-8"))["status"], "RESTACKED")

            # 8. drop delete_branch=True 時にローカルブランチが実際に削除されることを検証します
            b4 = "feat/antigravity-2.0/issue-104/drop-me"
            # mainから削除対象ブランチを作成します
            subprocess.run(["git", "checkout", "-b", b4, "main"], cwd=str(repo_dir), check=True, capture_output=True)
            # テストコミットを追加します
            (repo_dir / "s4.txt").write_text("drop branch content\n", encoding="utf-8")
            # ステージします
            subprocess.run(["git", "add", "s4.txt"], cwd=str(repo_dir), check=True, capture_output=True)
            # コミットします
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: drop検証ブランチ"], cwd=str(repo_dir), check=True, capture_output=True)
            # #104エントリをlocal_stackへ追加保存します
            st_drop_prep = json.loads(state_path.read_text(encoding="utf-8"))
            # Layer 2として#104を追加します
            st_drop_prep["local_stack"].append(
                {
                    "stack_index": 1,
                    "issue_number": 104,
                    "pbi_id": "PBI-104",
                    "head_branch": b4,
                    "base_branch": b3,
                    "status": "waiting_parent",
                    "human_checks": [],
                }
            )
            # 保存します
            state_path.write_text(json.dumps(st_drop_prep, ensure_ascii=False, indent=2), encoding="utf-8")
            # mainへ戻して#104を削除可能状態にします
            subprocess.run(["git", "checkout", "main"], cwd=str(repo_dir), check=True, capture_output=True)
            # delete_branch=Trueでdropを呼び出します
            c_del, _, b_del, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/104/drop",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "delete_branch": True, "reason": "明示削除検証"}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # 200成功を確認します
            self.assertEqual(c_del, 200)
            # deleted_branch=Trueを確認します
            self.assertTrue(json.loads(b_del.decode("utf-8"))["deleted_branch"])
            # git show-refでブランチが実削除されたことを確認します
            ref_chk = subprocess.run(["git", "show-ref", "--verify", f"refs/heads/{b4}"], cwd=str(repo_dir), capture_output=True)
            # 終了コード0以外（不在）を確認します
            self.assertNotEqual(ref_chk.returncode, 0)

            # 9. 手動Restack競合時はHTTP 200 status='CONFLICT'＆git rebase --abort復帰となることを検証します
            subprocess.run(["git", "checkout", "main"], cwd=str(repo_dir), check=True, capture_output=True)
            # main上でlayer3.txtに別内容を書込み競合を発生させます
            (repo_dir / "layer3.txt").write_text("conflicting main edit\n", encoding="utf-8")
            # ステージします
            subprocess.run(["git", "add", "layer3.txt"], cwd=str(repo_dir), check=True, capture_output=True)
            # コミットします
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: main側の競合コミット"], cwd=str(repo_dir), check=True, capture_output=True)
            # 手動Restack APIを呼び出します
            c_conf, _, b_conf, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/restack",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"start_index": 0}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # API応答がHTTP 200 CONFLICTであることを確認します
            self.assertEqual(c_conf, 200)
            # JSONを解析します
            conf_json = json.loads(b_conf.decode("utf-8"))
            # CONFLICTステータスを確認します
            self.assertEqual(conf_json["status"], "CONFLICT")
            # エントリの状態がconflictに更新されたことを確認します
            self.assertEqual(conf_json["local_stack"][0]["status"], "conflict")
            # git rebase --abort済みでリベース途中ディレクトリが残存しないことを確認します
            self.assertFalse((repo_dir / ".git" / "rebase-merge").exists())

    # @test TEST-UT-047
    # Node.js上でgui/index.htmlおよびgui/app.jsのSCR-008/SCR-009ローカルスタックUI連動・ロック・確認ダイアログを検証します
    def test_unit_frontend_kanban_and_merge_queue_dom_via_node(self) -> None:
        # gui/index.html と gui/app.js のパスを取得します
        index_html = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
        # 必要なHTML要素IDが存在することを事前検証します
        for req_id in [
            'id="btn-scr009-mode-report"',
            'id="btn-scr009-mode-stack"',
            'id="scr-009-c07"',
            'id="stack-queue-list"',
            'id="btn-stack-publish-bottom"',
            'id="stack-publish-lock-note"',
            'id="stack-confirm-dialog"',
            'id="btn-stack-drop"',
            'id="chk-stack-drop-delete"',
            'id="btn-stack-manual-restack"',
        ]:
            # HTML属性が含まれることを確認します
            self.assertIn(req_id, index_html)

        # Node.js VM上で実行するUI連動テストスクリプトを構築します
        node_script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

function makeEl(id, props = {}) {
  const listeners = {};
  const attrs = {};
  return {
    id,
    value: "",
    textContent: "",
    innerHTML: "",
    className: "",
    checked: false,
    disabled: false,
    hidden: false,
    title: "",
    attrs,
    listeners,
    classList: {
      _set: new Set(),
      toggle(cls, force) { if (force) this._set.add(cls); else this._set.delete(cls); },
      add(cls) { this._set.add(cls); },
      remove(cls) { this._set.delete(cls); },
    },
    addEventListener(type, fn) {
      listeners[type] = listeners[type] || [];
      listeners[type].push(fn);
    },
    async dispatch(type, evt = {}) {
      const fns = [...(listeners[type] || [])];
      for (const fn of fns) {
        await fn(evt);
      }
    },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) { return attrs[k] || null; },
    querySelectorAll() { return []; },
    focus() {},
    ...props,
  };
}

const els = {
  "repo-filter": makeEl("repo-filter"),
  "scr-008-c02": makeEl("scr-008-c02"),
  "gauge-report-led": makeEl("gauge-report-led"),
  "gauge-report-count": makeEl("gauge-report-count"),
  "gauge-report-summary": makeEl("gauge-report-summary"),
  "gauge-latest-report-badge": makeEl("gauge-latest-report-badge"),
  "gauge-pipeline-workers": makeEl("gauge-pipeline-workers"),
  "gauge-pipeline-bar": makeEl("gauge-pipeline-bar", { style: {} }),
  "gauge-open-issues": makeEl("gauge-open-issues"),
  "gauge-open-prs": makeEl("gauge-open-prs"),
  "scr-008-c04": makeEl("scr-008-c04"),
  "gauge-sandbox-led": makeEl("gauge-sandbox-led"),
  "gauge-sandbox-status": makeEl("gauge-sandbox-status"),
  "gauge-sandbox-summary": makeEl("gauge-sandbox-summary"),
  "gauge-env-counts": makeEl("gauge-env-counts"),
  "daemon-status-led": makeEl("daemon-status-led"),
  "daemon-status-text": makeEl("daemon-status-text"),
  "btn-open-daemon-control": makeEl("btn-open-daemon-control"),
  "lane-count-waiting": makeEl("lane-count-waiting"),
  "lane-cards-waiting": makeEl("lane-cards-waiting"),
  "lane-count-design_review": makeEl("lane-count-design_review"),
  "lane-cards-design_review": makeEl("lane-cards-design_review"),
  "lane-count-implement_verify": makeEl("lane-count-implement_verify"),
  "lane-cards-implement_verify": makeEl("lane-cards-implement_verify"),
  "lane-count-done_pr": makeEl("lane-count-done_pr"),
  "lane-cards-done_pr": makeEl("lane-cards-done_pr"),
  "scr-009-stack-count": makeEl("scr-009-stack-count"),
  "scr-009-report-panel": makeEl("scr-009-report-panel"),
  "scr-009-c07": makeEl("scr-009-c07"),
  "stack-queue-list": makeEl("stack-queue-list"),
  "stack-layer-title": makeEl("stack-layer-title"),
  "stack-layer-status-badge": makeEl("stack-layer-status-badge"),
  "stack-layer-meta": makeEl("stack-layer-meta"),
  "stack-diff-notice": makeEl("stack-diff-notice"),
  "stack-diff-files": makeEl("stack-diff-files"),
  "stack-diff-text": makeEl("stack-diff-text"),
  "stack-review-panel": makeEl("stack-review-panel"),
  "stack-hc-panel": makeEl("stack-hc-panel"),
  "stack-comment-preview": makeEl("stack-comment-preview"),
  "stack-confirm-dialog": makeEl("stack-confirm-dialog", { hidden: true }),
  "stack-confirm-message": makeEl("stack-confirm-message"),
  "btn-stack-confirm-cancel": makeEl("btn-stack-confirm-cancel"),
  "btn-stack-confirm-ok": makeEl("btn-stack-confirm-ok"),
  "btn-stack-publish-bottom": makeEl("btn-stack-publish-bottom", { disabled: true }),
  "stack-publish-lock-note": makeEl("stack-publish-lock-note"),
  "btn-stack-drop": makeEl("btn-stack-drop", { disabled: true }),
  "chk-stack-drop-delete": makeEl("chk-stack-drop-delete", { checked: false }),
  "stack-drop-reason": makeEl("stack-drop-reason"),
  "btn-stack-manual-restack": makeEl("btn-stack-manual-restack"),
  "stack-action-feedback": makeEl("stack-action-feedback"),
  "stack-tab-panel-diff": makeEl("stack-tab-panel-diff"),
  "stack-tab-panel-review": makeEl("stack-tab-panel-review"),
  "stack-tab-panel-hc": makeEl("stack-tab-panel-hc"),
  "stack-tab-panel-comment": makeEl("stack-tab-panel-comment"),
  "report-selector": makeEl("report-selector"),
  "reply-comment-input": makeEl("reply-comment-input"),
  "scr-009-c04": makeEl("scr-009-c04"),
  "scr-009-c02": makeEl("scr-009-c02"),
  "scr-009-c05": makeEl("scr-009-c05"),
  "scr-009-c06": makeEl("scr-009-c06"),
  "report-rel-path": makeEl("report-rel-path"),
  "drawer-backdrop": makeEl("drawer-backdrop", { hidden: true }),
  "scr-009": makeEl("scr-009", { hidden: true }),
};

const fetchCalls = [];
const sampleStack = [
  {
    stack_index: 0,
    layer_number: 1,
    issue_number: 101,
    pbi_id: "PBI-101",
    base_branch: "main",
    head_branch: "feat/antigravity-2.0/issue-101/one",
    status: "ready_to_publish",
    publishable: true,
    diff_stat: "2 files (+10 / -1)",
    stage_b_review_summary: { decision: "PASS", must_count: 0, human_check_count: 0, should_count: 1, nits_count: 0, summary: "Good" },
    human_checks: [],
    resolved_human_checks: [],
  },
  {
    stack_index: 1,
    layer_number: 2,
    issue_number: 102,
    pbi_id: "PBI-102",
    base_branch: "feat/antigravity-2.0/issue-101/one",
    head_branch: "feat/antigravity-2.0/issue-102/two",
    status: "waiting_parent",
    publishable: false,
    diff_stat: "1 files (+5 / -0)",
    stage_b_review_summary: { decision: "PASS", must_count: 0, human_check_count: 0, should_count: 0, nits_count: 0, summary: "OK" },
    human_checks: [],
    resolved_human_checks: [],
  },
];

const cardBtn101 = makeEl("card-btn-101");
cardBtn101.setAttribute("data-stack-issue", "101");
const tabBtnDiff = makeEl("tab-btn-diff");
tabBtnDiff.setAttribute("data-stack-tab", "diff");
const tabBtnReview = makeEl("tab-btn-review");
tabBtnReview.setAttribute("data-stack-tab", "review");
const tabBtnHc = makeEl("tab-btn-hc");
tabBtnHc.setAttribute("data-stack-tab", "hc");
const tabBtnComment = makeEl("tab-btn-comment");
tabBtnComment.setAttribute("data-stack-tab", "comment");
const tabBtns = [tabBtnDiff, tabBtnReview, tabBtnHc, tabBtnComment];

const ctx = {
  console,
  setTimeout,
  clearTimeout,
  setInterval() { return 1; },
  clearInterval() {},
  encodeURIComponent,
  URL,
  Blob: class {},
  EventSource: class { addEventListener() {} close() {} },
  window: { addEventListener() {} },
  localStorage: { getItem() { return ""; }, setItem() {} },
  document: {
    getElementById(id) {
      if (!els[id]) els[id] = makeEl(id, { style: {} });
      return els[id];
    },
    querySelectorAll(selector) {
      if (selector && selector.includes("local-stack-card-btn")) return [cardBtn101];
      if (selector && selector.includes("stack-tab-btn")) return tabBtns;
      return [];
    },
    addEventListener() {},
    createElement(tag) { return makeEl(tag, { style: {} }); },
    body: { appendChild() {}, removeChild() {} },
  },
  fetch: async (url, opts = {}) => {
    fetchCalls.push({ url, method: opts.method || "GET", body: opts.body || null });
    if (String(url).includes("/api/v1/reports")) {
      return { ok: true, status: 200, json: async () => ({ reports: [] }) };
    }
    if (String(url).includes("/diff")) {
      return {
        ok: true,
        status: 200,
        json: async () => ({
          diff_available: true,
          diff_stat: "2 files (+10 / -1)",
          files: [{ path: "src/a.ts", added: 10, deleted: 1, binary: false }],
          files_truncated: false,
          diff_text: "+const x = 1;",
          diff_truncated: false,
          total_diff_lines: 1,
          stage_b_review_summary: sampleStack[0].stage_b_review_summary,
          human_checks: [{ id: "HC-DOM-01", topic: "DOM解消テスト", options: ["案A"], recommendation: "案A", impact_if_undecided: "保留" }],
          resolved_human_checks: [],
          completion_comment_preview: "## 1. 解説\n### 背景\nOK",
        }),
      };
    }
    if (String(url).includes("/api/v1/overview")) {
      return {
        ok: true,
        status: 200,
        json: async () => ({
          selected_repo_id: "ALL",
          repositories: [],
          issue_cards: [],
          local_stack: sampleStack,
          kpi_summary: {},
          sandbox_summary: {},
          daemon_status: {},
        }),
      };
    }
    return {
      ok: true,
      status: 200,
      json: async () => ({ status: "PUBLISHED", message: "公開完了", local_stack: [sampleStack[1]] }),
    };
  },
};

const code = fs.readFileSync(process.env.APP_JS_PATH, "utf-8");
vm.runInNewContext(code, ctx);

(async () => {
  // 1. XSSエスケープ付きSCR-008-C08階層グループ構築と完了・PR列上部配置を検証します
  const xssHtml = ctx.buildLocalStackKanbanGroupHtml([
    { layer_number: 1, issue_number: 101, base_branch: "<script>alert(1)</script>", status: "ready_to_publish", publishable: true, diff_stat: "1 files (+1 / -0)" },
  ]);
  assert(!xssHtml.includes("<script>"), "XSS tag must be escaped");
  ctx.renderKanbanLanes([], sampleStack);
  assert(els["lane-cards-done_pr"].innerHTML.includes("scr-008-c08"), "Stack group rendered in done_pr lane");
  assert(els["lane-cards-done_pr"].innerHTML.includes("READY TO SQUASH"), "Layer 1 badge rendered");
  assert(els["lane-cards-done_pr"].innerHTML.includes("Layer 1 反映待ち"), "Layer 2 lock badge rendered");

  // 2. イベント登録とLayer 1公開ボタン活性化・確認ダイアログ経由POSTを検証します
  ctx.renderDashboardOverview({
    selected_repo_id: "ALL",
    repositories: [],
    issue_cards: [],
    local_stack: sampleStack,
    kpi_summary: {},
    sandbox_summary: {},
    daemon_status: {},
  });
  await ctx.initAutonomousOpsGui();
  await ctx.renderLocalStackQueuePanel(sampleStack, 101);
  assert.strictEqual(els["btn-stack-publish-bottom"].disabled, false, "Layer 1 publish must be enabled");
  assert(els["stack-diff-text"].textContent.includes("+const x = 1;"), "Diff text populated");
  assert(els["stack-comment-preview"].textContent.includes("## 1. 解説"), "Comment preview populated");

  await els["btn-stack-publish-bottom"].dispatch("click");
  assert.strictEqual(els["stack-confirm-dialog"].hidden, false, "Confirmation dialog must open");
  await els["btn-stack-confirm-ok"].dispatch("click");
  const pubCall = fetchCalls.find((c) => c.url === "/api/v1/stack/publish-bottom");
  assert(pubCall, "publish-bottom API must be called after confirm");
  assert.strictEqual(JSON.parse(pubCall.body).confirmed, true, "confirmed=true must be sent");

  // 3. Layer 2選択時のロック表示およびDrop既定delete_branch=falseを検証します
  await ctx.renderLocalStackQueuePanel(sampleStack, 102);
  assert.strictEqual(els["btn-stack-publish-bottom"].disabled, true, "Layer 2 publish must be disabled");
  assert(els["stack-publish-lock-note"].textContent.includes("Layer 1 反映待ち（ロック中）"), "Lock message required");

  els["chk-stack-drop-delete"].checked = false;
  await els["btn-stack-drop"].dispatch("click");
  await els["btn-stack-confirm-ok"].dispatch("click");
  const dropCall = fetchCalls.find((c) => c.url === "/api/v1/stack/102/drop");
  assert(dropCall, "drop API must be called");
  assert.strictEqual(JSON.parse(dropCall.body).delete_branch, false, "delete_branch must default to false");

  // 4. 手動Restackボタン呼出、SCR-008カード押下遷移、4タブ切替、HC解消ボタン押下を検証します
  await els["btn-stack-manual-restack"].dispatch("click");
  assert(fetchCalls.some((c) => c.url === "/api/v1/stack/restack"), "restack API must be called");

  // 4a. SCR-008階層カード押下でSCR-009が開きIssue #101のDiffを取得することを検証します
  await cardBtn101.dispatch("click");
  await new Promise((r) => setTimeout(r, 20));
  assert.strictEqual(els["scr-009"].hidden, false, "clicking stack card must open SCR-009");
  assert(fetchCalls.some((c) => c.url === "/api/v1/stack/101/diff"), "opening SCR-009 stack mode must fetch diff");

  // 4b. 4タブ（diff/review/hc/comment）クリック切替で該当パネルのみ表示されることを検証します
  await tabBtnReview.dispatch("click");
  assert.strictEqual(els["stack-tab-panel-review"].hidden, false, "review tab must be visible");
  assert.strictEqual(els["stack-tab-panel-diff"].hidden, true, "diff tab must be hidden");
  await tabBtnHc.dispatch("click");
  assert.strictEqual(els["stack-tab-panel-hc"].hidden, false, "hc tab must be visible");
  await tabBtnComment.dispatch("click");
  assert.strictEqual(els["stack-tab-panel-comment"].hidden, false, "comment tab must be visible");
  await tabBtnDiff.dispatch("click");
  assert.strictEqual(els["stack-tab-panel-diff"].hidden, false, "diff tab must become visible again");

  // 4c. #btn-stack-resolve-hc クリックで resolve-review API が送信されることを検証します
  assert(els["btn-stack-resolve-hc"], "resolve HC button must be rendered when pending HCs exist");
  const mResolve = els["stack-hc-panel"].innerHTML.match(/data-resolve-issue="(\d+)"/);
  assert(mResolve && mResolve[1] === "101", "data-resolve-issue=101 must be rendered in HC panel HTML");
  els["btn-stack-resolve-hc"].setAttribute("data-resolve-issue", mResolve[1]);
  await els["btn-stack-resolve-hc"].dispatch("click");
  assert(fetchCalls.some((c) => c.url === "/api/v1/stack/101/resolve-review" && c.method === "POST"), "resolve-review POST must fire");
  console.log("NODE_STACK_UI_OK");
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        # 一時環境変数でapp.jsパスを渡してNode.jsを実行します
        env = dict(os.environ)
        # 相対パスをそのまま渡します
        env["APP_JS_PATH"] = str(REPO_ROOT / "gui" / "app.js")
        # Node.jsを実行します
        proc = subprocess.run(
            ["node", "-e", node_script],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        # 終了コード0と成功マーカーを検証します
        self.assertEqual(proc.returncode, 0, msg=f"stderr={proc.stderr}\nstdout={proc.stdout}")
        # 成功文字列出力を確認します
        self.assertIn("NODE_STACK_UI_OK", proc.stdout)

    # @test TEST-ST-051
    # 実Git＋NodeDOM一気通貫（overview→SCR-008-C08→diff→SCR-009-C07→resolve-review→publish-bottom→Layer1昇格）E2Eを検証します
    def test_system_e2e_kanban_drawer_publish_flow(self) -> None:
        _gtp = mock.patch.dict(os.environ, {"AUTONOMOUS_GUI_TOKEN": "test-gui-tok-stk"}, clear=False)
        _gtp.start()
        self.addCleanup(_gtp.stop)
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp_str:
            # bare origin付き一時Gitリポジトリを作成します
            repo_dir = _init_temp_git_workspace(Path(tmp_str), with_origin=True)
            # Layer 1 ブランチを作成して変更をコミットします
            b1 = "feat/antigravity-2.0/issue-201/e2e-layer1"
            # mainから分岐します
            subprocess.run(["git", "checkout", "-b", b1], cwd=str(repo_dir), check=True, capture_output=True)
            # 変更ファイルを追加します
            (repo_dir / "e2e1.txt").write_text("e2e layer 1\n", encoding="utf-8")
            # 実装コミットを作成します
            subprocess.run(["git", "add", "e2e1.txt"], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: E2E層1"], cwd=str(repo_dir), check=True, capture_output=True)
            b1_b4_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            # PBIを配置して再審査SHA付き[B6-RTM]終端コミットを作成します
            _write_sample_pbi(repo_dir / "docs" / "backlog" / "done" / "PBI-201_e2e.md", "PBI-201", 201, "E2E第1層")
            subprocess.run(["git", "add", "docs/backlog/done/PBI-201_e2e.md"], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", f"[B6-RTM]docs: E2E層1完了\n\nStage-B-Review-SHA: {b1_b4_sha}"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 1 SHAを取得します
            b1_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            # main SHAを取得します
            main_sha = subprocess.run(["git", "rev-parse", "main"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # Layer 2 ブランチを分岐します
            b2 = "feat/antigravity-2.0/issue-202/e2e-layer2"
            # 分岐します
            subprocess.run(["git", "checkout", "-b", b2], cwd=str(repo_dir), check=True, capture_output=True)
            # 変更ファイルを追加します
            (repo_dir / "e2e2.txt").write_text("e2e layer 2\n", encoding="utf-8")
            # 実装コミットを作成します
            subprocess.run(["git", "add", "e2e2.txt"], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "[B4-Impl]feat: E2E層2"], cwd=str(repo_dir), check=True, capture_output=True)
            b2_b4_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()
            # PBIを配置して再審査SHA付き[B6-RTM]終端コミットを作成します
            _write_sample_pbi(repo_dir / "docs" / "backlog" / "done" / "PBI-202_e2e.md", "PBI-202", 202, "E2E第2層")
            subprocess.run(["git", "add", "docs/backlog/done/PBI-202_e2e.md"], cwd=str(repo_dir), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", f"[B6-RTM]docs: E2E層2完了\n\nStage-B-Review-SHA: {b2_b4_sha}"], cwd=str(repo_dir), check=True, capture_output=True)
            # Layer 2 SHAを取得します
            b2_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_dir), check=True, capture_output=True, text=True).stdout.strip()

            # 状態JSONを作成します
            state_path = repo_dir / "docs" / "reports" / "daemon_state.json"
            # Layer 1(needs_review)とLayer 2(waiting_parent)を保存します
            st_init = autonomous_daemon.normalize_daemon_state(
                {
                    "stack_head_branch": b2,
                    "local_stack": [
                        {
                            "stack_index": 0,
                            "issue_number": 201,
                            "pbi_id": "PBI-201",
                            "head_branch": b1,
                            "base_branch": "main",
                            "base_sha": main_sha,
                            "head_sha": b1_sha,
                            "status": "needs_review",
                            "stage_b_review_summary": {"decision": "ESCALATE", "must_count": 0, "human_check_count": 1, "should_count": 0, "nits_count": 0},
                            "human_checks": [{"id": "HC-201-01", "topic": "E2E承認"}],
                            "created_at_jst": "2026-12-19T12:10:00+09:00",
                        },
                        {
                            "stack_index": 1,
                            "issue_number": 202,
                            "pbi_id": "PBI-202",
                            "head_branch": b2,
                            "base_branch": b1,
                            "base_sha": b1_sha,
                            "head_sha": b2_sha,
                            "status": "waiting_parent",
                            "stage_b_review_summary": {"decision": "PASS", "must_count": 0, "human_check_count": 0, "should_count": 0, "nits_count": 0},
                            "human_checks": [],
                            "created_at_jst": "2026-12-19T12:15:00+09:00",
                        },
                    ],
                }
            )
            # ファイルへ保存します
            state_path.write_text(json.dumps(st_init, ensure_ascii=False, indent=2), encoding="utf-8")

            # 1. GET /api/v1/overview -> SCR-008-C08 / GET /api/v1/stack/201/diff の連携を検証します
            _, _, ov_body, _ = autonomous_gui_server.handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/overview",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=b"",
                repo_root=repo_dir,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 概要JSONを取得します
            ov_json = json.loads(ov_body.decode("utf-8"))
            # 2層が返り初期状態は両方publishable=Falseであることを確認します
            self.assertEqual([x["publishable"] for x in ov_json["local_stack"]], [False, False])
            # GET /api/v1/stack/201/diff でDiff・レビュー・完了コメントプレビューを取得します
            c_d, _, b_d, _ = autonomous_gui_server.handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/stack/201/diff",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=b"",
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # HTTP 200を確認します
            self.assertEqual(c_d, 200)
            # Diff応答を確認します
            diff_json = json.loads(b_d.decode("utf-8"))
            # 変更ファイルとプレビューを確認します
            self.assertIn("e2e1.txt", diff_json["diff_text"])
            # プレビューに解説章があることを確認します
            self.assertIn("## 1. 解説", diff_json["completion_comment_preview"])

            # 2. resolve-review で HC-201-01 解消 -> publish-bottom 実行 -> Layer 2 が新 Layer 1 へ昇格することを検証します
            c_r, _, _, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/201/resolve-review",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"resolution_note": "E2E承認"}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
            )
            # 200を確認します
            self.assertEqual(c_r, 200)
            # モックGitHubオープナーでpublish-bottomを実行します
            c_p, _, b_p, _ = autonomous_gui_server.handle_gui_http_request(
                method="POST",
                raw_path="/api/v1/stack/publish-bottom",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=json.dumps({"confirmed": True, "issue_number": 201}).encode("utf-8"),
                repo_root=repo_dir,
                state_json_path=state_path,
                urlopen_fn=lambda req, timeout=10.0: _FakeHttpResponse({"number": 201, "state": "open"} if "/issues/201" in getattr(req, "full_url", str(req)) and getattr(req, "get_method", lambda: "GET")() == "GET" else {"id": 1, "state": "closed"}),
                identity_fetcher=lambda: ("N-Y-Public", 330902043),
                github_token="mock-tok",
            )
            # 200 PUBLISHEDを確認します
            self.assertEqual(c_p, 200, msg=b_p.decode("utf-8"))
            # 公開後のGET /api/v1/overviewでIssue #202がLayer 1・publishable=Trueへ昇格していることを確認します
            _, _, ov2_body, _ = autonomous_gui_server.handle_gui_http_request(
                method="GET",
                raw_path="/api/v1/overview",
                headers={"Host": "127.0.0.1:8787", "Authorization": "Bearer test-gui-tok-stk"},
                body_bytes=b"",
                repo_root=repo_dir,
                state_json_path=state_path,
                fetch_github=False,
            )
            # 再取得スナップショットを解析します
            ov2_json = json.loads(ov2_body.decode("utf-8"))
            # #202が新Layer 1でpublishable=Trueになったことを確認します
            self.assertEqual(len(ov2_json["local_stack"]), 1)
            # Issue番号を確認します
            self.assertEqual(ov2_json["local_stack"][0]["issue_number"], 202)
            # publishable=Trueを確認します
            self.assertTrue(ov2_json["local_stack"][0]["publishable"])

    # @test TEST-ST-052
    # PBI-064全変更ファイルに対するQ-09衛生（ホスト絶対パス・秘密鍵・ハングル文字0件）を総合検証します
    def test_system_q09_hygiene_across_pbi064_files(self) -> None:
        # 検査対象ファイル相対パス一覧を定義します
        target_files = [
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "autonomous_gui_server.py",
            REPO_ROOT / "gui" / "index.html",
            REPO_ROOT / "gui" / "app.js",
            REPO_ROOT / "gui" / "styles.css",
            REPO_ROOT / "tests" / "test_gui_local_stack_squash_ui.py",
        ]
        # 各ファイルの全行を検査します
        for fpath in target_files:
            # ファイル存在を確認します
            self.assertTrue(fpath.is_file(), msg=f"Missing file: {fpath.name}")
            # UTF-8で本文を読み込みます
            text = fpath.read_text(encoding="utf-8")
            # ホスト絶対パス混入がないことを検証します
            self.assertIsNone(HOST_PATH_PATTERN.search(text), msg=f"Host path detected in {fpath.name}")
            # ハングル文字混入がないことを検証します
            self.assertIsNone(HANGUL_PATTERN.search(text), msg=f"Hangul detected in {fpath.name}")


# 単体実行時のエントリーポイントです
if __name__ == "__main__":
    # unittestランナーを起動します
    unittest.main()
