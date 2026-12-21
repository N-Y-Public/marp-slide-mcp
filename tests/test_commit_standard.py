#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成AI運用時7区分コミットタイミングおよびコミットメッセージ規格検証テスト (TEST-UT-013 / TEST-ST-021)。

実行方法: docker compose run --rm app python3 -m unittest tests.test_commit_standard -v
"""

# JSON設定ファイルの読み込み用モジュールをインポートします
import json
# OS環境変数操作用モジュールをインポートします
import os
# 正規表現マッチング用モジュールをインポートします
import re
# 外部プロセス実行用モジュールをインポートします
import subprocess
# モジュール検索パス設定用sysモジュールをインポートします
import sys
# 一時ディレクトリ・ファイル作成用モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# パス操作用モジュールをインポートします
from pathlib import Path
# 型ヒント用のリスト・辞書型をインポートします
from typing import Dict, List, Optional

# リポジトリルートのパスを解決します
REPO_ROOT = Path(__file__).resolve().parents[1]
# scriptsディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(REPO_ROOT / "scripts"))
# ワーカーコマンド解決関数をインポートします
from autonomous_daemon import resolve_worker_command_templates  # noqa: E402
# 検証対象となるcommit-msgフックのパスを定義します
COMMIT_MSG_HOOK = REPO_ROOT / ".githooks" / "commit-msg"
# 検証対象となるpre-commitフックのパスを定義します
PRE_COMMIT_HOOK = REPO_ROOT / ".githooks" / "pre-commit"
# 7区分タイミング記号の一覧を定義します
TIMING_TAGS: List[str] = ["A-Plan", "B1-Req", "B2-Arch", "B3-Detail", "B4-Impl", "B5-Test", "B6-RTM"]
# 6種類のコミット性質記号一覧を定義します
CHANGE_TYPES: List[str] = ["feat", "fix", "docs", "refactor", "test", "chore"]
# ホスト固有絶対パスを検出する正規表現です（文字列連結で直書きを回避し、docs内の/Users/...プレースホルダーを除外します）
HOST_PATH_PATTERN = re.compile(
    "(?:/Us" + "ers/[A-Za-z0-9_-]+|/ho" + "me/[A-Za-z0-9_-]+|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[Uu]sers\\[A-Za-z0-9_.-]+" + ")"
)
# ハングル文字の混入を検出する正規表現です
HANGUL_PATTERN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")


# @test TEST-UT-013
# 7区分コミットメッセージフックと統制文書・デーモン整合のテストクラスを定義します
class CommitStandardTest(unittest.TestCase):
    # commit-msgフックスクリプトを一時メッセージファイルで直接実行する補助メソッドです
    def _run_commit_msg_hook(
        self,
        message: str,
        env_overrides: Optional[Dict[str, str]] = None,
        newline: str = "\n",
    ) -> subprocess.CompletedProcess:
        # 一時ファイルを作成してコミットメッセージを書き込みます
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False, newline="") as tmp:
            # 改行コードを正規化してメッセージ文字列を書き込みます
            tmp.write(message.replace("\r\n", "\n").replace("\n", newline))
            # 一時ファイルのパスを保持します
            tmp_path = Path(tmp.name)
        # 実行環境変数辞書を現在の環境から複製します
        run_env = os.environ.copy()
        # テスト用の環境変数上書きがあれば反映します
        if env_overrides:
            # 指定されたキーと値を環境変数辞書へ反映します
            run_env.update(env_overrides)
        # 後始末を確実に行うためtry-finallyブロックを使用します
        try:
            # bash経由でcommit-msgフックを実行して結果を返却します
            return subprocess.run(
                ["bash", str(COMMIT_MSG_HOOK), str(tmp_path)],
                cwd=str(REPO_ROOT),
                env=run_env,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
        finally:
            # 一時メッセージファイルを削除します
            tmp_path.unlink(missing_ok=True)

    # @test TEST-UT-013 commit-msgフックが7区分記号・6性質記号・N/A・例外通過および違反遮断を正しく判定すること
    def test_commit_msg_hook_validation_and_empty_commit_compatibility(self) -> None:
        # 1. 全7タイミング記号と全6性質記号の組み合わせがすべて合格することを検証します
        for tag in TIMING_TAGS:
            # 各性質記号について確認します
            for c_type in CHANGE_TYPES:
                # 正常メッセージを実行します
                res = self._run_commit_msg_hook(f"[{tag}]{c_type}: テスト用コミット概要\n")
                # 終了コード0で合格することを検証します
                self.assertEqual(res.returncode, 0, f"Failed for [{tag}]{c_type}: {res.stderr}")

        # 2. 2行目以降のBody付き・N/A理由付き・CRLF改行・Merge・Revert・SKIPバイパスが合格することを検証します
        valid_cases = [
            ("[B4-Impl]feat: フック検証機能を追加\n\n詳細な補足説明を記載します。\n", None, "\n"),
            ("[B2-Arch]chore: N/A 変更不要のため方式設計の更新なし\n", None, "\n"),
            ("[B1-Req]docs: 要件定義書を更新\r\n", None, "\r\n"),
            ("Merge pull request #34 from N-Y-Public/docs\n", None, "\n"),
            ('Revert "[B4-Impl]feat: 試験コミット"\n', None, "\n"),
            ("free-form external contributor commit message\n", {"SKIP_COMMIT_MSG_CHECK": "1"}, "\n"),
        ]
        # 正常・除外ケースを順番に検証します
        for msg, env_ovr, nl in valid_cases:
            # フックを実行します
            res = self._run_commit_msg_hook(msg, env_overrides=env_ovr, newline=nl)
            # 終了コード0で合格することを検証します
            self.assertEqual(res.returncode, 0, f"Expected pass for {msg!r}, got stderr={res.stderr}")

        # 3. 記号欠落・未定義記号・スペース混入・スコープ付き・空概要・N/A不備が拒否されることを検証します
        invalid_messages = [
            "feat: タイミング記号が欠落したメッセージ\n",
            "[StageA]docs: 廃止予定の旧記号\n",
            "[B7-Other]docs: 存在しない区分記号\n",
            "[B2-Arch]skip: N/A 未定義の性質記号\n",
            "[B4-Impl] feat: 閉じ括弧の直後にスペースあり\n",
            "[B4-Impl]feat(gui): スコープ付き形式\n",
            "[B4-Impl]feat:    \n",
            "[B2-Arch]chore: N/A\n",
            "[B2-Arch]chore: N/A   \n",
            "[B2-Arch]docs: N/A 理由はあるがchore以外\n",
        ]
        # 異常ケースを順番に検証します
        for bad_msg in invalid_messages:
            # スキップ環境変数を無効化してフックを実行します
            res = self._run_commit_msg_hook(bad_msg, env_overrides={"SKIP_COMMIT_MSG_CHECK": "0"})
            # 非ゼロ終了コードで遮断されることを検証します
            self.assertNotEqual(res.returncode, 0, f"Expected failure for {bad_msg!r}")

        # 4. 一時Gitリポジトリでpre-commitとcommit-msgの空コミット連携を検証します
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 一時リポジトリパスを取得します
            tmp_repo = Path(tmp_dir)
            # リポジトリのフックディレクトリを絶対パスで取得します
            hooks_dir = (REPO_ROOT / ".githooks").resolve()
            # Git設定用の共通環境変数を用意します
            git_env = os.environ.copy()
            # 外部バイパスが無効であることを明示します
            git_env["SKIP_COMMIT_MSG_CHECK"] = "0"
            # 一時リポジトリを初期化します
            subprocess.run(["git", "init"], cwd=str(tmp_repo), check=True, capture_output=True)
            # 公開用コミッター名を設定します
            subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(tmp_repo), check=True, capture_output=True)
            # GitHub noreplyメールアドレスを設定します
            subprocess.run(
                ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
                cwd=str(tmp_repo),
                check=True,
                capture_output=True,
            )
            # core.hooksPathをリポジトリの.githooksへ向け、Fail-Closed検証用SSOTモジュールを一時リポジトリへ配置します
            (tmp_repo / "scripts").mkdir(parents=True, exist_ok=True)
            (tmp_repo / "scripts" / "validation_rules_ssot.py").write_text(
                (REPO_ROOT / "scripts" / "validation_rules_ssot.py").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            subprocess.run(["git", "config", "core.hooksPath", str(hooks_dir)], cwd=str(tmp_repo), check=True, capture_output=True)
            # 空コミットで規約準拠のN/Aメッセージが両フックを通過することを検証します
            ok_commit = subprocess.run(
                ["git", "commit", "--allow-empty", "-m", "[B2-Arch]chore: N/A テスト用の空コミット検証"],
                cwd=str(tmp_repo),
                env=git_env,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            # 終了コード0で成功することを検証します
            self.assertEqual(ok_commit.returncode, 0, f"Empty commit failed: {ok_commit.stderr}")
            # 規格違反の空コミットがcommit-msgフックで拒否されることを検証します
            ng_commit = subprocess.run(
                ["git", "commit", "--allow-empty", "-m", "invalid commit subject"],
                cwd=str(tmp_repo),
                env=git_env,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            # 非ゼロ終了コードで失敗することを検証します
            self.assertNotEqual(ng_commit.returncode, 0)

    # @test TEST-ST-021 統制文書・スキル・24H365Dデーモン設定の7区分コミット規約整合とQ-09準拠を検証すること
    def test_governance_docs_daemon_sync_and_security_compliance(self) -> None:
        # AGENTS.mdを読み込みます
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # GEMINI.mdを読み込みます
        gemini_text = (REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8")
        # AGENTS.mdとGEMINI.mdが完全一致することを検証します
        self.assertEqual(agents_text, gemini_text)

        # ipa-process-gate.mdのパスを取得します
        gate_path = REPO_ROOT / ".agents" / "rules" / "ipa-process-gate.md"
        # ipa-process-gate.mdのサイズが24,000バイト以下であることを検証します
        self.assertLessEqual(gate_path.stat().st_size, 24000)

        # 全8つの統制・ガイド文書パスを定義します
        target_docs = [
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / "GEMINI.md",
            gate_path,
            REPO_ROOT / ".agents" / "skills" / "ipa-pbi-orchestrator" / "SKILL.md",
            REPO_ROOT / ".agents" / "skills" / "github-workflows" / "SKILL.md",
            REPO_ROOT / "CONTRIBUTING.md",
            REPO_ROOT / "IPA_FRAMEWORK_SETUP.md",
            REPO_ROOT / "docs" / "00_project_charter" / "02_coding_standards.md",
        ]
        # 各文書に7区分タイミング記号とN/A規定が含まれることを検証します
        for doc_path in target_docs:
            # 文書内容を読み込みます
            text = doc_path.read_text(encoding="utf-8")
            # 変更なし時N/Aの記載が含まれることを検証します
            self.assertIn("N/A", text, f"Missing N/A rule in {doc_path.name}")
            # 7区分の各タイミング記号が含まれることを検証します
            for tag in TIMING_TAGS:
                # 記号が存在することを検証します（coding_standardsでは波括弧一覧形式を許容します）
                self.assertIn(tag, text, f"Missing timing tag {tag} in {doc_path.name}")

        # autonomous_daemon.pyとautonomous_config.jsonのワーカープロンプト整合を検証します
        daemon_text = (REPO_ROOT / "scripts" / "autonomous_daemon.py").read_text(encoding="utf-8")
        # stage_aとstage_bのプロンプトに規約記号が含まれることを検証します
        self.assertIn("[A-Plan]", daemon_text)
        # Stage Bの7区分記号範囲が記述されていることを検証します
        self.assertIn("[B1-Req]〜[B6-RTM]", daemon_text)

        # autonomous_config.jsonを読み込みます
        cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # daemon設定ブロックを取得します
        daemon_cfg = cfg.get("daemon", {})
        # 24H365D DoDコマンド配列が不変であることを検証します
        self.assertEqual(
            daemon_cfg.get("dod_commands"),
            [
                "npm run build",
                "python3 -m unittest discover -s tests -p \"test_*.py\"",
                "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            ],
        )
        # トップレベルworker_commandsはユーザーカスタム上書き専用のため既定値が空辞書であることを検証します
        self.assertEqual(daemon_cfg.get("worker_commands"), {})
        # デフォルトプロバイダの解決済みコマンドテンプレートを取得します
        default_tpls = resolve_worker_command_templates(REPO_ROOT)
        # デフォルト解決結果のstage_aに[A-Plan]規約と必須Issue引用指示が含まれることを検証します
        self.assertIn("[A-Plan]", default_tpls.get("stage_a", ""))
        # デフォルト解決結果のstage_aにrelated_issue_numbers指示が含まれることを検証します
        self.assertIn("related_issue_numbers: [{issue_number}]", default_tpls.get("stage_a", ""))
        # デフォルト解決結果のstage_aに引用ブロック付与指示が含まれることを検証します
        self.assertIn("'> 関連 GitHub Issue:'", default_tpls.get("stage_a", ""))
        # デフォルト解決結果のstage_bに7区分範囲が含まれることを検証します
        self.assertIn("[B1-Req]〜[B6-RTM]", default_tpls.get("stage_b", ""))
        # 全組み込み非カスタムプロバイダでも同じ規約指示が含まれることを検証します
        for provider_name in ("antigravity", "claude-code", "github-copilot", "local-llm"):
            # プロバイダ別の解決済みコマンドテンプレートを取得します
            prov_tpls = resolve_worker_command_templates(REPO_ROOT, provider_name)
            # プロバイダ別stage_aに[A-Plan]規約が含まれることを検証します
            self.assertIn("[A-Plan]", prov_tpls.get("stage_a", ""), f"Missing [A-Plan] in {provider_name}")
            # プロバイダ別stage_aにrelated_issue_numbers指示が含まれることを検証します
            self.assertIn("related_issue_numbers: [{issue_number}]", prov_tpls.get("stage_a", ""), f"Missing related_issue_numbers in {provider_name}")
            # プロバイダ別stage_aに引用ブロック付与指示が含まれることを検証します
            self.assertIn("'> 関連 GitHub Issue:'", prov_tpls.get("stage_a", ""), f"Missing quote instruction in {provider_name}")
            # プロバイダ別stage_bに7区分範囲が含まれることを検証します
            self.assertIn("[B1-Req]〜[B6-RTM]", prov_tpls.get("stage_b", ""), f"Missing [B1-Req]〜[B6-RTM] in {provider_name}")

        # Q-09検査対象ファイル群を定義します
        q09_targets = target_docs + [
            COMMIT_MSG_HOOK,
            PRE_COMMIT_HOOK,
            REPO_ROOT / "scripts" / "autonomous_daemon.py",
            REPO_ROOT / "scripts" / "autonomous_config.json",
            REPO_ROOT / "tests" / "test_commit_standard.py",
        ]
        # 全対象ファイルにホスト絶対パスとハングル文字が混入していないことを検証します
        for path in q09_targets:
            # ファイル内容をUTF-8で読み込みます
            content = path.read_text(encoding="utf-8")
            # ホスト絶対パスが存在しないことを検証します
            self.assertIsNone(HOST_PATH_PATTERN.search(content), f"Host path detected in {path.name}")
            # ハングル文字が存在しないことを検証します
            self.assertIsNone(HANGUL_PATTERN.search(content), f"Hangul detected in {path.name}")
