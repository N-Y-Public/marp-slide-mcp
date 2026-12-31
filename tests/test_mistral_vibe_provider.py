#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @test TEST-UT-085 TEST-UT-086 TEST-UT-087 TEST-IT-065 TEST-IT-066 TEST-ST-079 TEST-ST-080
"""Mistral Vibe CLI プロバイダ追加およびSSOT・プロンプト安全化の単体・結合・総合テスト。"""

# JSON入出力用モジュールをインポートします
import json
# OS操作用モジュールをインポートします
import os
# パス操作用モジュールをインポートします
from pathlib import Path
# 正規表現モジュールをインポートします
import re
# ファイル権限設定用モジュールをインポートします
import stat
# サブプロセス実行用モジュールをインポートします
import subprocess
# システムパス操作用モジュールをインポートします
import sys
# 一時ディレクトリ用モジュールをインポートします
import tempfile
# 単体テストフレームワークをインポートします
import unittest
# モック補助をインポートします
from unittest.mock import patch

# リポジトリルートパスを算出します
REPO_ROOT = Path(__file__).resolve().parent.parent
# scripts ディレクトリを検索パスへ追加します
if str(REPO_ROOT) not in sys.path:
    # リポジトリルートを先頭に追加します
    sys.path.insert(0, str(REPO_ROOT))
# scripts 配下直接インポート互換のためパスを追加します
if str(REPO_ROOT / "scripts") not in sys.path:
    # scripts ディレクトリを追加します
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

# テスト対象モジュールを読み込みます
from scripts import autonomous_daemon
# 設定SSOTおよびCHK-03抽出関数を読み込みます
from scripts import autonomous_config_ssot
# 独立レビュー解析・評価関数を読み込みます
from scripts import autonomous_dev_loop
# GUI設定更新関数を読み込みます
from scripts import autonomous_gui_server
# プリフライト・起動パラメータ検証モジュールを読み込みます
from scripts import daemon_process_manager
# 検証ルールSSOT（Q-09衛生）を読み込みます
from scripts import validation_rules_ssot


# テスト用の一時リポジトリ構成（autonomous_config.json のみ）を作成する補助関数です
def _prepare_config_repo(root: Path) -> None:
    # scripts ディレクトリを作成します
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    # 実リポジトリの autonomous_config.json を複製します
    real_cfg = (REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8")
    # 一時リポジトリへ書き込みます
    (root / "scripts" / "autonomous_config.json").write_text(real_cfg, encoding="utf-8")


# 実行可能なモック vibe シェルスクリプトを生成する補助関数です
def _write_mock_vibe_cli(bin_dir: Path, script_body: str) -> Path:
    # モックスクリプトパスを決定します
    mock_path = bin_dir / "vibe"
    # シェバン付きでスクリプト本文を書き込みます
    mock_path.write_text("#!/bin/sh\n" + script_body, encoding="utf-8")
    # 実行権限を付与します
    mock_path.chmod(mock_path.stat().st_mode | stat.S_IEXEC)
    # 生成パスを返却します
    return mock_path


# Mistral Vibe CLI プロバイダ追加およびSSOT堅牢化のテストクラスです
class TestMistralVibeProvider(unittest.TestCase):
    # TEST-UT-085: build_cli_binary_provider_map とクォート対応先頭トークン抽出を検証します
    def test_ut_085_binary_provider_map_and_quote_aware_first_token(self) -> None:
        # 既定プロバイダ定義からSSOT対応辞書を導出します
        providers = autonomous_daemon.get_default_agent_providers()
        # 対応辞書を構築します
        bin_map = autonomous_daemon.build_cli_binary_provider_map(providers)
        # mistral-vibe の全候補バイナリが含まれることを確認します
        self.assertEqual(bin_map.get("vibe"), "mistral-vibe")
        # Windows exe 候補も確認します
        self.assertEqual(bin_map.get("vibe.exe"), "mistral-vibe")
        # Windows cmd 候補も確認します
        self.assertEqual(bin_map.get("vibe.cmd"), "mistral-vibe")
        # 既存プロバイダの候補も漏れなく導出されることを確認します
        self.assertEqual(bin_map.get("agy"), "antigravity")
        # hermes-agent 候補も確認します
        self.assertEqual(bin_map.get("hermes-agent"), "hermes")
        # 重複候補時は入力順先勝ちになることを確認します
        dup_map = autonomous_daemon.build_cli_binary_provider_map(
            {
                "first-prov": {"binary_candidates": ["shared-bin", 123, "  "]},
                "second-prov": {"binary_candidates": ["shared-bin", "unique-bin"]},
                "broken-prov": "not-a-dict",
            }
        )
        # 重複キーが先勝ちであることを検証します
        self.assertEqual(dup_map, {"shared-bin": "first-prov", "unique-bin": "second-prov"})
        # 非辞書入力は空辞書を返すことを検証します
        self.assertEqual(autonomous_daemon.build_cli_binary_provider_map(None), {})
        # スペース含み引用パスが誤分割されないことを検証します
        self.assertEqual(
            autonomous_daemon._extract_first_command_token('"/opt/My Tools/vibe" --model "mistral-5-flash"'),
            "/opt/My Tools/vibe",
        )
        # 単一引用符パスも正しく抽出されることを検証します
        self.assertEqual(
            autonomous_daemon._extract_first_command_token("'/opt/My Tools/vibe' --trust"),
            "/opt/My Tools/vibe",
        )
        # autonomous_daemon.py に旧ハードコードバイナリ集合・token_map が残っていないことを確認します
        daemon_src = (REPO_ROOT / "scripts" / "autonomous_daemon.py").read_text(encoding="utf-8")
        # 旧固定タプルが存在しないことを検証します
        self.assertNotIn('("agy", "agy.exe", "claude", "copilot", "ollama", "hermes", "hermes-agent", "pi")', daemon_src)
        # 旧固定token_mapの定義が残っていないことを検証します
        self.assertNotIn('"hermes-agent": "hermes",', daemon_src)

    # TEST-UT-086: write_temp_prompt_file と <prompt_file> 監査マスクを検証します
    def test_ut_086_write_temp_prompt_file_and_audit_mask(self) -> None:
        # 8種の危険入力を含むテスト文字列を定義します
        dangerous_text = "title: \"dq\" 'sq' $HOME `echo x` $(echo injected) ; | \nsecond-line"
        # 一時ファイルを作成します
        tmp_prompt = autonomous_daemon.write_temp_prompt_file(dangerous_text)
        # 後始末のため try...finally で削除します
        try:
            # 生成ファイルが存在することを確認します
            self.assertTrue(tmp_prompt.is_file())
            # UTF-8で元文字列が欠損なく保存されていることを確認します
            self.assertEqual(tmp_prompt.read_text(encoding="utf-8"), dangerous_text)
            # 監査マスク関数が実パスを <prompt_file> へ置換することを確認します
            masked = autonomous_daemon._mask_prompt_file_path_in_command(
                f'"vibe" --model "mistral-5-flash" --prompt-file "{tmp_prompt}"',
                tmp_prompt,
            )
            # 実ファイル絶対パスが残っていないことを検証します
            self.assertNotIn(str(tmp_prompt), masked)
            # 固定プレースホルダが含まれることを検証します
            self.assertIn("--prompt-file \"<prompt_file>\"", masked)
        finally:
            # テスト終了時にファイルを削除します
            tmp_prompt.unlink(missing_ok=True)
        # 削除後に存在しないことを確認します
        self.assertFalse(tmp_prompt.exists())

    # TEST-UT-087: 9プロバイダSSOT同期・標準パス・CLIヘルプ動的導出・GUI固定配列廃止を検証します
    def test_ut_087_ssot_sync_paths_cli_help_and_gui_no_fallback(self) -> None:
        # 実設定ファイルとPython既定定義を読み込みます
        real_cfg = json.loads((REPO_ROOT / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
        # JSON側辞書を取得します
        json_providers = real_cfg["daemon"]["agent_providers"]
        # Python側辞書を取得します
        py_providers = autonomous_daemon.get_default_agent_providers()
        # 全9プロバイダが完全一致することを検証します
        self.assertEqual(json_providers, py_providers)
        # 総数が9件であることを検証します
        self.assertEqual(len(py_providers), 9)
        # mistral-vibe の必須設定値を検証します
        mv_cfg = py_providers["mistral-vibe"]
        # 環境変数名が VIBE_* と衝突しない名前であることを検証します
        self.assertEqual(mv_cfg["env_var"], "MISTRAL_VIBE_CLI_PATH")
        # 候補バイナリ一覧を検証します
        self.assertEqual(mv_cfg["binary_candidates"], ["vibe", "vibe.exe", "vibe.cmd"])
        # 既定モデルを検証します
        self.assertEqual(mv_cfg["default_model"], "mistral-5-flash")
        # 既定思考レベルを検証します
        self.assertEqual(mv_cfg["default_thinking_level"], "default")
        # 全モデルで許可思考レベルが4種のみであることを検証します
        for m_entry in mv_cfg["models"]:
            # thinking_levels の完全一致を検証します
            self.assertEqual(m_entry["thinking_levels"], ["default", "low", "high", "max"])
        # 標準インストールパス候補に ~/.local/bin/vibe が含まれることを確認します
        std_paths = [str(p).replace("\\", "/") for p in autonomous_daemon._get_os_standard_cli_paths("mistral-vibe")]
        # Unix 向けパス候補の存在を確認します
        self.assertTrue(any(p.endswith("/.local/bin/vibe") for p in std_paths))
        # run-daemon --help が循環インポートなしで終了コード0かつ全9プロバイダを含むことを検証します
        help_proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "autonomous_dev_loop.py"), "run-daemon", "--help"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
        )
        # 終了コード0を検証します
        self.assertEqual(help_proc.returncode, 0)
        # argparse 折り返し（例: llama-\nserver）を正規化します
        normalized_help = re.sub(r"-\s+", "-", help_proc.stdout)
        # 全9プロバイダ名がヘルプに含まれることを検証します
        for p_key in py_providers.keys():
            # プロバイダ名の含有を確認します
            self.assertIn(p_key, normalized_help)
        # gui/app.js に固定8プロバイダ配列が存在しないことを検証します
        gui_js = (REPO_ROOT / "gui" / "app.js").read_text(encoding="utf-8")
        # 旧固定配列文字列の不在を確認します
        self.assertNotIn('"antigravity", "hermes", "pi", "llama-server"', gui_js)
        # Node で buildProviderOptionsHtml の空カタログ挙動を実行検証します
        fn_match = re.search(r"function buildProviderOptionsHtml\([\s\S]*?\n\}", gui_js)
        # 関数定義が見つかることを確認します
        self.assertIsNotNone(fn_match)
        # node で単体呼び出しします
        node_script = (
            "const appState = { providerCatalog: {} };\n"
            "const escapeHtml = (s) => String(s);\n"
            + fn_match.group(0)
            + "\nconsole.log(JSON.stringify(buildProviderOptionsHtml('', false)));"
        )
        # node を実行します
        node_proc = subprocess.run(["node", "-e", node_script], capture_output=True, text=True)
        # 終了コード0を検証します
        self.assertEqual(node_proc.returncode, 0)
        # 空カタログ時はハードコードoptionが出力されないことを検証します
        self.assertEqual(json.loads(node_proc.stdout.strip()), "")

    # TEST-IT-065: 全11キーモック実行・危険8種注入遮断・終了コード1/2/3/4・JSON抽出・監査マスクを検証します
    def test_it_065_all_11_keys_injection_safety_exit_codes_and_json(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを取得します
            root = Path(tmp)
            # 設定ファイルを複製します
            _prepare_config_repo(root)
            # モック用バイナリディレクトリを作成します
            bin_dir = root / "mock_bin"
            # ディレクトリを作成します
            bin_dir.mkdir(parents=True, exist_ok=True)
            # 引数・プロンプト本文記録用ディレクトリを作成します
            cap_dir = root / "captures"
            # 記録ディレクトリを作成します
            cap_dir.mkdir(parents=True, exist_ok=True)
            # 注入発生検知用マーカーファイルパスを定義します
            marker_file = root / "INJECTED_MARKER"
            # モック制御ファイル（終了コード・標準出力）を定義します
            exit_code_file = cap_dir / "exit_code.txt"
            # モック標準出力制御ファイルを定義します
            stdout_file = cap_dir / "stdout.txt"
            # 初期制御値を書き込みます
            exit_code_file.write_text("0", encoding="utf-8")
            # 初期標準出力を空で作成します
            stdout_file.write_text("", encoding="utf-8")
            # モックCLIスクリプトを作成します（最小環境ホワイトリストで env が遮断されても動作するようパスを直接埋め込みます）
            mock_vibe = _write_mock_vibe_cli(
                bin_dir,
                f'CAP_DIR="{cap_dir}"\n'
                'ARGS_FILE="$CAP_DIR/args.txt"\n'
                'PROMPT_FILE_COPY="$CAP_DIR/prompt.txt"\n'
                'printf "%s\\n" "$@" > "$ARGS_FILE"\n'
                'PF=""\n'
                'PREV=""\n'
                'for A in "$@"; do\n'
                '  if [ "$PREV" = "--prompt-file" ]; then PF="$A"; fi\n'
                '  PREV="$A"\n'
                'done\n'
                'if [ -n "$PF" ] && [ -f "$PF" ]; then\n'
                '  cp "$PF" "$PROMPT_FILE_COPY"\n'
                '  printf "PF_PATH=%s\\n" "$PF" > "$CAP_DIR/pf_path.txt"\n'
                'fi\n'
                'if [ -s "$CAP_DIR/stdout.txt" ]; then cat "$CAP_DIR/stdout.txt"; fi\n'
                'RC="$(cat "$CAP_DIR/exit_code.txt" 2>/dev/null || echo 0)"\n'
                'exit "$RC"\n',
            )
            # テスト用環境変数を準備します（MISTRAL_VIBE_CLI_PATH のみ最小環境で許可）
            env_patch = {
                "MISTRAL_VIBE_CLI_PATH": str(mock_vibe),
                "AUTONOMOUS_DISABLE_RAW_TELEMETRY": "0",
            }
            # 環境変数パッチを適用して検証します
            with patch.dict(os.environ, env_patch, clear=False):
                # 危険8種文字を含む Issue タイトルを準備します
                dangerous_title = f"feat: \"dq\" 'sq' $HOME `echo x` $(touch {marker_file}) ; | \nline2"
                # 1. stage_a 危険タイトル実行で注入・欠損・残留・パス露出が0件であることを確認します
                res_sa = autonomous_daemon.execute_stateless_worker_stage(
                    repo_root=root,
                    stage_name="stage_a",
                    agent_role="ROLE-PM",
                    issue_info={"issue_number": 97, "title": dangerous_title},
                    pbi_id="PBI-095",
                    agent_provider="mistral-vibe",
                    model_name="mistral-5-flash",
                    thinking_level="high",
                    allow_builtin_fallback=False,
                )
                # 終了コード0を確認します
                self.assertEqual(res_sa["returncode"], 0)
                # 注入マーカーファイルが生成されていないことを検証します
                self.assertFalse(marker_file.exists())
                # 記録された引数リストを取得します
                args_lines = (cap_dir / "args.txt").read_text(encoding="utf-8").splitlines()
                # --model / --thinking / --trust / --auto-approve / --prompt-file が含まれることを確認します
                self.assertIn("--model", args_lines)
                # モデル名展開を検証します
                self.assertIn("mistral-5-flash", args_lines)
                # --thinking 展開を検証します
                self.assertIn("--thinking", args_lines)
                # 思考レベル値を検証します
                self.assertIn("high", args_lines)
                # --trust を検証します
                self.assertIn("--trust", args_lines)
                # --auto-approve を検証します
                self.assertIn("--auto-approve", args_lines)
                # --prompt-file を検証します
                self.assertIn("--prompt-file", args_lines)
                # --max-price が含まれないことを検証します
                self.assertNotIn("--max-price", args_lines)
                # 一時プロンプト本文に危険タイトルが欠損なく含まれることを検証します
                saved_prompt = (cap_dir / "prompt.txt").read_text(encoding="utf-8")
                # 元タイトルの完全一致含有を確認します
                self.assertIn(dangerous_title, saved_prompt)
                # Stage A 必須指示が含まれることを確認します
                self.assertIn("docs/backlog/todo/PBI-095_*.md", saved_prompt)
                # 実行後に一時ファイルが削除されていることを確認します
                used_pf = (cap_dir / "pf_path.txt").read_text(encoding="utf-8").strip().split("=", 1)[1]
                # 削除完了を検証します
                self.assertFalse(Path(used_pf).exists())
                # 返却commandが <prompt_file> マスク済みで実パスを含まないことを検証します
                self.assertIn("--prompt-file \"<prompt_file>\"", res_sa["command"])
                # 実一時ファイルパスが返却値に残っていないことを確認します
                self.assertNotIn(used_pf, res_sa["command"])
                # raw_command_audit.jsonl 実ファイルから追記レコードを読み戻して検証します（MUST-2）
                audit_path = root / "docs" / "reports" / "raw_command_audit.jsonl"
                # 監査台帳ファイルが生成されていることを検証します
                self.assertTrue(audit_path.exists())
                # 最終追記レコードをJSONとして解釈します
                audit_records = [json.loads(ln) for ln in audit_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
                # 1件以上記録されていることを確認します
                self.assertGreaterEqual(len(audit_records), 1)
                # stage_a 完了レコードを取得します
                sa_audit = audit_records[-1]
                # command_raw が <prompt_file> マスク済みであることを検証します
                self.assertIn('--prompt-file "<prompt_file>"', sa_audit["command_raw"])
                # 実一時ファイルパスが command_raw に残存しないことを検証します
                self.assertNotIn(used_pf, sa_audit["command_raw"])
                # 危険タイトルおよびプロンプト本文が command_raw に混入しないことを検証します
                self.assertNotIn("line2", sa_audit["command_raw"])
                # 指示テンプレート本文が command_raw に混入しないことを検証します
                self.assertNotIn("docs/backlog/todo/PBI-095_*.md", sa_audit["command_raw"])
                # 出力欄にも一時ファイルパスが残存しないことを検証します
                self.assertNotIn(used_pf, str(sa_audit.get("stdout_raw", "")))
                # エラー出力欄にも一時ファイルパスが残存しないことを検証します
                self.assertNotIn(used_pf, str(sa_audit.get("stderr_raw", "")))

                # 1b. 一時ファイル削除が OSError で失敗した場合にホストパス非露出で [WARN] ログが記録されることを確認します（SHOULD-1）
                orig_unlink = Path.unlink
                # 対象接頭辞ファイルのみ OSError を送出するラッパーを定義します
                def _fail_prompt_unlink(path_self: Path, missing_ok: bool = False) -> None:
                    # 一時プロンプトファイルの場合のみ削除失敗を模擬します
                    if path_self.name.startswith("marp_vibe_prompt_"):
                        # OSエラーを送出します
                        raise OSError("simulated permission denied")
                    # その他パスは本来のunlinkを実行します
                    return orig_unlink(path_self, missing_ok=missing_ok)
                # unlink失敗を注入して実行します
                with patch.object(Path, "unlink", _fail_prompt_unlink):
                    # ワーカー実行を実行します
                    res_warn = autonomous_daemon.execute_stateless_worker_stage(
                        repo_root=root,
                        stage_name="stage_a",
                        agent_role="ROLE-PM",
                        issue_info={"issue_number": 97, "title": "unlink warn test"},
                        pbi_id="PBI-095",
                        agent_provider="mistral-vibe",
                        allow_builtin_fallback=False,
                    )
                # 実行自体は継続完了することを確認します
                self.assertEqual(res_warn["returncode"], 0)
                # 模擬失敗で残った一時ファイルを回収します
                warn_pf = Path((cap_dir / "pf_path.txt").read_text(encoding="utf-8").strip().split("=", 1)[1])
                # 残留ファイルの掃除を実行します
                orig_unlink(warn_pf, missing_ok=True)
                # コンソール生ログに [WARN] 行が記録されホスト絶対パス非露出であることを検証します
                console_log = (root / "docs" / "reports" / "raw_console_output.log").read_text(encoding="utf-8")
                # 警告語句の記録を確認します
                self.assertIn("[WARN] 一時プロンプトファイル削除に失敗しました: OSError", console_log)
                # 一時ファイル絶対パスがログに露出していないことを確認します
                self.assertNotIn(str(warn_pf), console_log)

                # 2. CLI既定モデル("")・思考レベル("default")時は --model / --thinking フラグが省略されることを確認します
                res_def = autonomous_daemon.execute_stateless_worker_stage(
                    repo_root=root,
                    stage_name="stage_b1_req",
                    agent_role="ROLE-DEV",
                    issue_info={"issue_number": 97, "title": "plain title"},
                    pbi_id="PBI-095",
                    agent_provider="mistral-vibe",
                    model_name="",
                    thinking_level="default",
                    allow_builtin_fallback=False,
                )
                # 終了コード0を確認します
                self.assertEqual(res_def["returncode"], 0)
                # 引数リストを取得します
                def_args = (cap_dir / "args.txt").read_text(encoding="utf-8").splitlines()
                # --model 省略を検証します
                self.assertNotIn("--model", def_args)
                # --thinking 省略を検証します
                self.assertNotIn("--thinking", def_args)

                # 3. 全11キーが生成・実行可能であることを確認します
                all_11_keys = list(autonomous_daemon.get_default_agent_providers()["mistral-vibe"]["worker_commands"].keys())
                # キー数が11であることを確認します
                self.assertEqual(len(all_11_keys), 11)
                # review_gate 以外の全10 AIキーを走査します
                for st_key in all_11_keys:
                    # review_gate はPython直接実行のため対象外とします
                    if st_key == "review_gate":
                        # 次のキーへ進みます
                        continue
                    # 対象工程を実行します
                    res_st = autonomous_daemon.execute_stateless_worker_stage(
                        repo_root=root,
                        stage_name=st_key,
                        agent_role="ROLE-QA" if "review" in st_key else "ROLE-DEV",
                        issue_info={"issue_number": 97, "title": "all keys check"},
                        pbi_id="PBI-095",
                        agent_provider="mistral-vibe",
                        model_name="mistral-5-nano",
                        thinking_level="low",
                        allow_builtin_fallback=False,
                    )
                    # 終了コード0を検証します
                    self.assertEqual(res_st["returncode"], 0, f"stage {st_key} failed")
                    # nano モデル指定を検証します
                    self.assertIn("--model \"mistral-5-nano\"", res_st["command"])
                    # low 思考指定を検証します
                    self.assertIn("--thinking \"low\"", res_st["command"])

                # 4. 非ゼロ終了コード 1/2/3/4 がいずれも成功扱いにならないことを確認します
                for ec in ("1", "2", "3", "4"):
                    # 終了コード制御ファイルを更新します
                    exit_code_file.write_text(ec, encoding="utf-8")
                    # 独立レビュー工程を実行します
                    res_ec = autonomous_daemon.execute_stateless_worker_stage(
                        repo_root=root,
                        stage_name="review_ai",
                        agent_role="ROLE-ARCH",
                        issue_info={"issue_number": 97, "title": "exit code test"},
                        pbi_id="PBI-095",
                        agent_provider="mistral-vibe",
                        allow_builtin_fallback=False,
                    )
                    # 非ゼロ返却を検証します
                    self.assertEqual(res_ec["returncode"], int(ec))
                    # 評価関数が REJECT 判定することを確認します
                    ev_ec = autonomous_dev_loop.evaluate_independent_review_result(
                        review_res=res_ec,
                        review_phase="stage_a_to_b",
                        curr_state={},
                        issue_number=97,
                        pbi_id="PBI-095",
                        drafter_role="ROLE-PM",
                        reviewer_role="ROLE-ARCH",
                    )
                    # 成功扱いされないことを検証します
                    self.assertEqual(ev_ec["decision"], "REJECT")

                # 終了コード制御ファイルを0へ戻します
                exit_code_file.write_text("0", encoding="utf-8")
                # 5. 終了コード0の review_ai (1..6) および stage_b_review (1..7) から契約JSONを抽出できることを確認します
                for st_name, phase, count in (("review_ai", "stage_a_to_b", 6), ("stage_b_review", "stage_b_final", 7)):
                    # 観点別ダミー根拠付きJSONを組み立てます
                    checklist = [
                        {
                            "perspective_id": idx,
                            "perspective_name": f"観点{idx}",
                            "evidence": f"scripts/autonomous_config.json L421-L482 の観点{idx}実測確認",
                            "judgment": "PASS",
                        }
                        for idx in range(1, count + 1)
                    ]
                    # 契約JSON文字列を生成します
                    payload = json.dumps(
                        {"decision": "PASS", "checklist": checklist, "must_items": [], "human_check_items": [], "should_items": [], "nits_items": []},
                        ensure_ascii=False,
                    )
                    # フェンス付きJSON出力を制御ファイルへ書き込んで実行します
                    stdout_file.write_text(f"結果です\n```json\n{payload}\n```\n", encoding="utf-8")
                    # 独立レビュー工程を実行します
                    res_rv = autonomous_daemon.execute_stateless_worker_stage(
                        repo_root=root,
                        stage_name=st_name,
                        agent_role="ROLE-QA" if phase == "stage_b_final" else "ROLE-ARCH",
                        issue_info={"issue_number": 97, "title": "json parse test"},
                        pbi_id="PBI-095",
                        agent_provider="mistral-vibe",
                        allow_builtin_fallback=False,
                    )
                    # JSON抽出を実行します
                    parsed = autonomous_dev_loop.parse_independent_review_output(res_rv["stdout"], review_phase=phase)
                    # 抽出成功を確認します
                    self.assertEqual(parsed["decision"], "PASS")
                    # 評価関数が PASS 判定することを確認します
                    evaluated = autonomous_dev_loop.evaluate_independent_review_result(
                        review_res=res_rv,
                        review_phase=phase,
                        curr_state={},
                        issue_number=97,
                        pbi_id="PBI-095",
                        drafter_role="ROLE-DEV" if phase == "stage_b_final" else "ROLE-PM",
                        reviewer_role="ROLE-QA" if phase == "stage_b_final" else "ROLE-ARCH",
                    )
                    # PASS 判定を検証します
                    self.assertEqual(evaluated["decision"], "PASS")

    # TEST-IT-066: 設定検証ERR-VAL-006・廃止キー拒否・GUIサマリー・プリフライト注意・CHK-03抽出を検証します
    def test_it_066_validation_gui_summary_preflight_and_chk03(self) -> None:
        # 一時作業ディレクトリを作成します
        with tempfile.TemporaryDirectory() as tmp:
            # ルートパスを取得します
            root = Path(tmp)
            # 設定ファイルを複製します
            _prepare_config_repo(root)
            # 1. 正常系: mistral-5-flash / mistral-5-nano / "" と default / low / high / max が保存・再読込できることを検証します
            for m_id in ("mistral-5-flash", "mistral-5-nano", ""):
                # 許可思考レベル4種を走査します
                for lv in ("default", "low", "high", "max"):
                    # 検証通過を確認します
                    self.assertEqual(
                        autonomous_daemon.validate_provider_model_and_thinking(root, "mistral-vibe", m_id, lv),
                        (m_id, lv),
                    )
            # リポジトリ設定API経由での正常保存・既定値非変更を確認します
            cfg_before = json.loads((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # 工程別とエスカレーション先に mistral-vibe を設定した更新ペイロードを構築します
            updated_repos = json.loads(json.dumps(cfg_before["repositories"]))
            # 工程別設定を付与します
            updated_repos[0]["stage_agents"] = {
                "B4-Impl": {
                    "agent_provider": "mistral-vibe",
                    "model_name": "mistral-5-flash",
                    "thinking_level": "max",
                    "execution_options": {
                        "escalation_agent_provider": "mistral-vibe",
                        "escalation_model_name": "mistral-5-nano",
                        "escalation_thinking_level": "high",
                    },
                }
            }
            # PUT 相当ヘルパーで保存します
            autonomous_gui_server._update_repositories_config(root, {"repositories": updated_repos})
            # 再読込設定を取得します
            cfg_after = json.loads((root / "scripts" / "autonomous_config.json").read_text(encoding="utf-8"))
            # 既定プロバイダが変わっていないことを検証します
            self.assertEqual(cfg_after["repositories"][0]["active_agent_provider"], cfg_before["repositories"][0]["active_agent_provider"])
            # 保存済み工程別設定を検証します
            self.assertEqual(cfg_after["repositories"][0]["stage_agents"]["B4-Impl"]["agent_provider"], "mistral-vibe")

            # 2. 異常系: 未対応思考レベル・未登録モデルが全検証経路で ERR-VAL-006 拒否されることを検証します
            for bad_lv in ("medium", "xhigh", "none", "off"):
                # 単体検証関数で拒否されることを検証します
                with self.assertRaises(ValueError) as ctx:
                    autonomous_daemon.validate_provider_model_and_thinking(root, "mistral-vibe", "mistral-5-flash", bad_lv)
                # ERR-VAL-006 の含有を確認します
                self.assertIn("ERR-VAL-006", str(ctx.exception))
            # 未登録モデルも拒否されることを検証します
            with self.assertRaises(ValueError) as ctx_m:
                autonomous_daemon.validate_provider_model_and_thinking(root, "mistral-vibe", "unknown-model", "low")
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(ctx_m.exception))
            # PUT 相当ヘルパーでも拒否されることを検証します
            bad_repos = json.loads(json.dumps(cfg_before["repositories"]))
            # 未対応思考レベル medium を設定します
            bad_repos[0]["active_agent_provider"] = "mistral-vibe"
            bad_repos[0]["model_name"] = "mistral-5-flash"
            bad_repos[0]["thinking_level"] = "medium"
            # 保存拒否を検証します
            with self.assertRaises(ValueError) as ctx_put:
                autonomous_gui_server._update_repositories_config(root, {"repositories": bad_repos})
            # ERR-VAL-006 を確認します
            self.assertIn("ERR-VAL-006", str(ctx_put.exception))
            # validate_stage_agents_config() 直接呼出でも不正思考レベル・未登録モデルが拒否されることを検証します（SHOULD-1）
            for bad_stage_cfg in (
                {"B4-Impl": {"agent_provider": "mistral-vibe", "model_name": "mistral-5-flash", "thinking_level": "medium"}},
                {"B4-Impl": {"agent_provider": "mistral-vibe", "model_name": "unknown-model", "thinking_level": "low"}},
            ):
                # 拒否例外を確認します
                with self.assertRaises(ValueError) as ctx_sa:
                    autonomous_daemon.validate_stage_agents_config(root, bad_stage_cfg)
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(ctx_sa.exception))
            # get_provider_model_catalog() 上に未対応思考レベルが含まれないことを検証します（SHOULD-1）
            mv_catalog = autonomous_daemon.get_provider_model_catalog(root)["mistral-vibe"]
            # 全モデルの許可思考レベルを走査します
            for m_entry in mv_catalog["models"]:
                # 未対応4レベルが除外されていることを確認します
                for bad_lv in ("medium", "xhigh", "none", "off"):
                    # 除外を検証します
                    self.assertNotIn(bad_lv, m_entry["thinking_levels"])
            # validate_daemon_start_params() の廃止3キー拒否契約が維持されることを検証します
            for deprecated_key in ("agent_provider", "model_name", "thinking_level"):
                # 廃止キー送信時の拒否を確認します
                with self.assertRaises(ValueError) as ctx_start:
                    daemon_process_manager.validate_daemon_start_params(root, {deprecated_key: "mistral-vibe"})
                # ERR-VAL-006 を確認します
                self.assertIn("ERR-VAL-006", str(ctx_start.exception))

            # 3. プリフライト: 未導入時は導入案内（host-hybrid環境）、導入済時は /model 認証注意が提示されることを確認します
            with patch.object(daemon_process_manager, "classify_execution_environment", return_value="local"), patch.object(
                daemon_process_manager, "is_running_in_container", return_value=False
            ):
                # ホスト環境での未導入プリフライトを実行します
                pre_missing = daemon_process_manager.build_daemon_preflight_report(
                    root,
                    agent_provider="mistral-vibe",
                    which_fn=lambda _name: None,
                )
                # GET /api/v1/daemon/status?provider=mistral-vibe の背面関数も検証します（SHOULD-1）
                status_missing = daemon_process_manager.get_daemon_runtime_status(
                    repo_root=root,
                    which_fn=lambda _name: None,
                    agent_provider="mistral-vibe",
                )
            # 未導入時は False を検証します
            self.assertFalse(pre_missing["cli_available"])
            # 導入案内語句の含有を検証します
            self.assertIn("uv tool install mistral-vibe", pre_missing["cli_guidance"])
            # 環境変数名案内の含有を検証します（MUST-1）
            self.assertIn("MISTRAL_VIBE_CLI_PATH", pre_missing["cli_guidance"])
            # status API 背面関数のプリフライトにも環境変数名案内が含まれることを検証します
            self.assertIn("MISTRAL_VIBE_CLI_PATH", status_missing["preflight"]["cli_guidance"])
            # 版確認コマンド案内の含有を検証します
            self.assertIn("vibe --version", pre_missing["cli_guidance"])
            # Public Preview注意とZDR注意の含有を検証します
            self.assertIn("Public Preview", pre_missing["cli_guidance"])
            self.assertIn("Zero Data Retention", pre_missing["cli_guidance"])
            # 導入済み時のプリフライトを検証します
            pre_ready = daemon_process_manager.build_daemon_preflight_report(
                root,
                agent_provider="mistral-vibe",
                which_fn=lambda name: "/mock/bin/vibe" if name == "vibe" else None,
            )
            # 利用可能 True を検証します
            self.assertTrue(pre_ready["cli_available"])
            # 認証・プラン確認注意（/model）の含有を検証します
            self.assertIn("/model", pre_ready["cli_guidance"])

            # 4. SCR-012-C03 が読み取り専用サマリーを維持していることを確認します
            gui_html = (REPO_ROOT / "gui" / "index.html").read_text(encoding="utf-8")
            # サマリー3要素IDの存在を確認します
            for elem_id in ("daemon-summary-provider", "daemon-summary-model", "daemon-summary-thinking"):
                # HTML内の存在を確認します
                self.assertIn(f'id="{elem_id}"', gui_html)

            # 5. CHK-03 正本テンプレート駆動抽出を実監査台帳レコードと連携して検証します（MUST-2）
            mv_spec = autonomous_config_ssot.build_provider_cli_spec(
                autonomous_daemon.get_default_agent_providers()["mistral-vibe"]
            )
            # 軽量投影JSONにプロンプト本文・認証情報・ホスト絶対パスが含まれないことを検証します
            mv_spec_json = json.dumps(mv_spec, ensure_ascii=False)
            # テンプレート本文非混入を確認します
            self.assertNotIn("docs/backlog/todo/PBI-095_*.md", mv_spec_json)
            # Q-09 違反0件を確認します
            self.assertEqual(validation_rules_ssot.scan_q09_violations(mv_spec_json), [])
            # モック配置先ディレクトリを作成します
            chk_bin = root / "chk_bin"
            # ディレクトリを作成します
            chk_bin.mkdir(parents=True, exist_ok=True)
            # 実モックCLIを実行して raw_command_audit.jsonl へ記録された command_raw を抽出対象にします
            mock_vibe_chk = _write_mock_vibe_cli(chk_bin, "exit 0\n")
            # 監査記録を有効化して stage_b4_impl を実行します
            with patch.dict(os.environ, {"MISTRAL_VIBE_CLI_PATH": str(mock_vibe_chk), "AUTONOMOUS_DISABLE_RAW_TELEMETRY": "0"}, clear=False):
                # モックワーカー実行
                res_chk = autonomous_daemon.execute_stateless_worker_stage(
                    repo_root=root,
                    stage_name="stage_b4_impl",
                    agent_role="ROLE-DEV",
                    issue_info={"issue_number": 97, "title": "chk03 secret-prompt-sentinel"},
                    pbi_id="PBI-095",
                    agent_provider="mistral-vibe",
                    model_name="mistral-5-flash",
                    thinking_level="max",
                    allow_builtin_fallback=False,
                )
            # 終了コード0を確認します
            self.assertEqual(res_chk["returncode"], 0)
            # 実監査レコードを読み戻します
            audit_lines = [
                json.loads(ln)
                for ln in (root / "docs" / "reports" / "raw_command_audit.jsonl").read_text(encoding="utf-8").splitlines()
                if ln.strip()
            ]
            # 最終監査レコードの command_raw を取得します
            real_cmd_raw = audit_lines[-1]["command_raw"]
            # <prompt_file> マスクと本文センチネル非混入を確認します
            self.assertIn("<prompt_file>", real_cmd_raw)
            # タイトル本文が監査コマンドへ漏れていないことを確認します
            self.assertNotIn("secret-prompt-sentinel", real_cmd_raw)
            # マスク済み実監査コマンド文字列からCHK-03抽出を実行します
            extracted = autonomous_config_ssot.extract_worker_cli_model_and_thinking(
                real_cmd_raw,
                mv_spec,
            )
            # モデル抽出結果を検証します
            self.assertEqual(extracted["model_name"], "mistral-5-flash")
            # 思考レベル抽出結果を検証します
            self.assertEqual(extracted["thinking_level"], "max")
            # 抽出可能フラグを検証します
            self.assertTrue(extracted["model_extractable"])
            # 思考抽出可能フラグを検証します
            self.assertTrue(extracted["thinking_extractable"])

    # TEST-ST-079 / TEST-ST-080: README・install_guide の Preview 注意5項目および Q-09 衛生を検証します
    def test_st_079_080_readme_and_install_guide_preview_notices(self) -> None:
        # README.md 全文を読み込みます
        readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        # 追加した Mistral Vibe 節を切り出します
        mv_section = readme_text.split("## 自律開発デーモン：Mistral Vibe CLI プロバイダ", 1)[1].split("## ライセンス", 1)[0]
        # mistral-vibe の install_guide を取得します
        install_guide = autonomous_daemon.get_default_agent_providers()["mistral-vibe"]["install_guide"]
        # 必須キーワード5項目を検証します
        for target_text in (mv_section, install_guide):
            # Public Preview 注意を検証します
            self.assertIn("Public Preview", target_text)
            # Zero Data Retention 対象外注意を検証します
            self.assertIn("Zero Data Retention", target_text)
            # 参照CLIバージョンを検証します
            self.assertIn("v3.2.9", target_text)
            # エイリアス確認日を検証します
            self.assertIn("2026-12-30", target_text)
            # 既知問題 #1993 明記を検証します
            self.assertIn("mistralai/mistral-vibe#1993", target_text)
        # README 追加節に手動実機スモークテスト手順が含まれることを確認します
        self.assertIn("任意の手動実機スモークテスト手順", mv_section)
        # 後続 Issue #105 参照を確認します
        self.assertIn("#105", mv_section)
        # 後続 Issue #106 参照を確認します
        self.assertIn("#106", mv_section)
        # Q-09: README追加節のホスト絶対パス・秘密情報0件を検証します
        self.assertEqual(validation_rules_ssot.scan_q09_violations(mv_section), [])
        # Q-09: 変更コードファイルにホスト絶対パス・秘密情報がないことを検証します
        for rel in ("scripts/autonomous_config.json", "scripts/autonomous_daemon.py", "scripts/daemon_process_manager.py", "scripts/autonomous_dev_loop.py", "gui/app.js"):
            # ファイル内容を検査します
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            # Q-09 共通検出関数を実行します
            hits = validation_rules_ssot.scan_q09_violations(txt)
            # 違反0件であることを検証します
            self.assertEqual(hits, [], f"Q-09 violation in {rel}: {hits}")


# スクリプト直接実行時のエントリーポイントです
if __name__ == "__main__":
    # 全テストケースを実行します
    unittest.main()
