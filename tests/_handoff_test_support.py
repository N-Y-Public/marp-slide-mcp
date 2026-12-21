#!/usr/bin/env python3
"""ハンドオフ文書Fail-Fast契約検証用の共通テスト補助ヘルパー（PBI-073 / HC-77-04案A）。"""

# 標準ライブラリをインポートします
from contextlib import contextmanager
# 標準ライブラリをインポートします
from pathlib import Path
# サブプロセス実行用ライブラリをインポートします
import subprocess
# 型注釈をインポートします
from typing import Any, Dict, Iterator, List
# モック補助ライブラリをインポートします
from unittest import mock


# テスト用一時リポジトリへ最小限のGitリポジトリと初期コミットを構築する関数です
def ensure_test_git_repo(repo_root: Path) -> str:
    # まだ.gitが存在しない場合のみ初期化します
    if not (repo_root / ".git").exists():
        # リポジトリを初期化します
        subprocess.run(["git", "init", "-b", "main"], cwd=str(repo_root), check=True, capture_output=True)
        # テスト用コミッター名を設定します（Q-09準拠）
        subprocess.run(["git", "config", "user.name", "N-Y-Public"], cwd=str(repo_root), check=True, capture_output=True)
        # テスト用コミッターメールを設定します（Q-09準拠）
        subprocess.run(
            ["git", "config", "user.email", "330902043+N-Y-Public@users.noreply.github.com"],
            cwd=str(repo_root),
            check=True,
            capture_output=True,
        )
    # 既存HEADの有無を確認します
    head_check = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(repo_root), check=False, capture_output=True, text=True)
    # HEAD未作成の場合は全ファイルまたは空コミットを初期確定します
    if head_check.returncode != 0:
        # ステージングを追加します
        subprocess.run(["git", "add", "."], cwd=str(repo_root), check=False, capture_output=True)
        # 初期コミットを作成します
        subprocess.run(["git", "commit", "--allow-empty", "-m", "[A-Plan]docs: テスト初期コミット"], cwd=str(repo_root), check=True, capture_output=True)
        # 新規作成したHEADハッシュを再取得します
        head_check = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(repo_root), check=True, capture_output=True, text=True)
    # 実コミットハッシュ文字列を返却します
    return head_check.stdout.strip()


# テスト用のDoD実測コマンド結果配列（build/unittest/verify_rtm）を返す補助関数です
def sample_dod_command_results(total_tests: int = 12, passed: bool = True) -> List[Dict[str, Any]]:
    # 不合格件数を決定します
    failed = 0 if passed else 1
    # unittest出力サマリー文字列を組み立てます
    ut_out = f"Ran {total_tests} tests in 0.123s\n\n{'OK' if passed else f'FAILED (failures={failed})'}"
    # 3コマンド分の構造化実測結果を返却します
    return [
        {"command": "npm run build", "returncode": 0, "stdout": "", "stderr": ""},
        {"command": 'python3 -m unittest discover -s tests -p "test_*.py"', "returncode": 0 if passed else 1, "stdout": "", "stderr": ut_out},
        {
            "command": "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
            "returncode": 0,
            "stdout": '{"status": "PASS", "error_count": 0}',
            "stderr": "",
        },
    ]


# テスト用のビルド実測メトリクス辞書を返す補助関数です
def sample_build_metrics(exit_code: int = 0, error_count: int = 0) -> Dict[str, int]:
    # ビルド終了コードとエラー件数辞書を返却します
    return {"build_exit_code": exit_code, "build_error_count": error_count}


# HC-77-04案A準拠: 本番コード側に模擬メトリクス注入分岐を持たず、テスト側のみ明示注入する補助コンテキストマネージャです
@contextmanager
def explicit_simulated_split_metrics(daemon_mod: Any, total_tests: int = 1, passed: bool = True) -> Iterator[None]:
    # 差し替え前の実関数を退避します
    orig_exec_stage = daemon_mod.execute_stateless_worker_stage
    # 差し替え前のB5自己デバッグ関数を退避します
    orig_b5_loop = daemon_mod.execute_b5_test_self_debug_loop
    # 差し替え前のサイクル関数を退避します
    orig_exec_cycle = daemon_mod.execute_master_daemon_cycle

    # B4-Impl実行結果へ明示的なテスト用build_metricsを付与するラッパーです
    def _wrapped_exec_stage(*args: Any, **kwargs: Any) -> Dict[str, Any]:
        # 元関数を実行します
        res = orig_exec_stage(*args, **kwargs)
        # B4-Implかつ未付与時のみ明示テスト実測値を補います
        if isinstance(res, dict) and kwargs.get("stage_name", args[0] if args else None) == "stage_b4_impl" and "build_metrics" not in res:
            # テスト用コピーを作成して付与します
            out = dict(res)
            # 明示ビルド実測値を設定します
            out["build_metrics"] = sample_build_metrics(0, 0)
            # 更新後辞書を返却します
            return out
        # それ以外はそのまま返却します
        return res

    # B5-Testチェッカー未指定時のみ明示テスト用DoD詳細を補うラッパーです
    def _wrapped_b5_loop(*args: Any, **kwargs: Any) -> Dict[str, Any]:
        # 呼び出し元が未指定の場合のみ注入します
        if kwargs.get("b5_test_checker") is None:
            # 明示テスト用DoD詳細返却チェッカーを設定します
            kwargs["b5_test_checker"] = lambda _r, _i: (passed, "explicit test b5 check", sample_dod_command_results(total_tests=total_tests, passed=passed))
        # 元関数を実行します
        return orig_b5_loop(*args, **kwargs)

    # DoDチェッカー未指定時のみ明示テスト用DoD詳細を補うラッパーです
    def _wrapped_exec_cycle(*args: Any, **kwargs: Any) -> Dict[str, Any]:
        # 呼び出し元が未指定の場合のみ注入します
        if kwargs.get("dod_checker") is None:
            # 明示テスト用DoD詳細返却チェッカーを設定します
            kwargs["dod_checker"] = lambda _r, _i: (passed, "explicit test dod check", sample_dod_command_results(total_tests=total_tests, passed=passed))
        # 元関数を実行します
        return orig_exec_cycle(*args, **kwargs)

    # 3箇所を一時差し替えしてテスト本文を実行します
    with (
        mock.patch.object(daemon_mod, "execute_stateless_worker_stage", side_effect=_wrapped_exec_stage),
        mock.patch.object(daemon_mod, "execute_b5_test_self_debug_loop", side_effect=_wrapped_b5_loop),
        mock.patch.object(daemon_mod, "execute_master_daemon_cycle", side_effect=_wrapped_exec_cycle),
    ):
        # 呼び出し元へ制御を移します
        yield


# 全7遷移（tpl_87〜tpl_93）の完全な実証跡コンテキストを生成する補助関数です
def build_complete_handoff_context(from_stage: str, **overrides: Any) -> Dict[str, Any]:
    # 共通ベース辞書を組み立てます
    base: Dict[str, Any] = {
        "status": "ready",
        "pbi_type": "bugfix",
        "commit_hash": "a1b2c3d",
        "b6_rtm_commit_hash": "d4e5f6a",
        "base_ref": "a1b2c3d",
        "pbi_rel_path": "docs/backlog/in_progress/PBI-777.md",
        "pbi_dir": "in_progress",
        "pbi_file": "PBI-777.md",
        "review_gate_decision": "PASS",
        "independent_review_decision": "PASS",
        "review_decision": "PASS",
        "review_attempt": 1,
        "must_count": 0,
        "human_check_count": 0,
        "should_count": 0,
        "nits_count": 0,
        "approved_decisions": "HC-77-01〜04 案A承認済み",
        "related_req_ids": "REQ-FNC-777",
        "related_arch_ids": "ERR-VAL-008",
        "related_mod_ids": "MOD-TST-001",
        "related_mod_and_fn_ids": "MOD-TST-001 / FN-TST-001",
        "target_mod_ids": "MOD-TST-001",
        "related_test_ids": "TEST-UT-061",
        "added_test_st_ids": "TEST-ST-061",
        "added_test_it_ids": "TEST-IT-049",
        "added_test_ut_ids": "TEST-UT-061",
        "added_trs_ids": "TRS-UT-061-R01",
        "req_line_range": "380-382",
        "arch_line_range": "N/A（変更なし）",
        "fnc_line_range": "N/A（変更なし）",
        "ext_line_range": "508-512",
        "mod_line_range": "N/A（変更なし）",
        "prg_line_range": "4240-4272",
        "dat_line_range": "N/A（変更なし）",
        "dat_scr_line_range": "N/A（変更なし）",
        "test_st_line_range": "284-286",
        "test_it_line_range": "221-223",
        "test_ut_line_range": "169-172",
        "report_line_range": "170-185",
        "rtm_line_range": "150-165",
        "req_diff_summary": "対象PBIの受け入れ基準差分を反映",
        "arch_direction_notes": "ERR-VAL-008発生条件を確認",
        "api_boundary_summary": "既存外部IF境界を維持しFail-Fastを強化",
        "detail_design_summary": "FN-AUT-163/164およびFN-AUT-209〜211を更新",
        "b2_changed_files_or_na": ["docs/02_basic_design/03_external_interface_specification.md"],
        "b3_changed_files": ["docs/03_detail_design/03_program_specification.md"],
        "impl_changed_files": ["scripts/autonomous_daemon.py"],
        "all_changed_files": ["scripts/autonomous_daemon.py"],
        "target_impl_files": ["scripts/autonomous_daemon.py"],
        "target_test_files": ["tests/test_hybrid_split_stage_workflow.py"],
        "build_exit_code": 0,
        "build_error_count": 0,
        "test_commands": 'python3 -m unittest discover -s tests -p "test_*.py"',
        "test_exit_code": 0,
        "planned_count": 12,
        "executed_count": 12,
        "passed_count": 12,
        "failed_count": 0,
        "max_self_debug_retries": 3,
        "escalation_occurred": "なし",
        "rtm_exit_code": 0,
        "rtm_gaps_count": 0,
        "next_or_rework_stage": "DONE" if from_stage == "Stage-B-Review" else "B1-Req",
        "target_role": "ROLE-MAINTAINER" if from_stage == "Stage-B-Review" else "ROLE-ARCH",
        "rework_target_stage": "なし（差し戻し不要）",
        "must_items_detail": "なし",
        "seven_perspective_evidence_summary": "全7観点で実ファイル参照・実測値を確認",
        "target_rework_files_and_lines": "N/A（差し戻しなし）",
        "related_design_and_test_refs": "docs/04_test/02_test_report.md (L170-185) / docs/05_traceability/01_traceability_matrix.md (L150-165)",
        "human_check_four_points": "なし",
    }
    # 明示上書き値を適用します
    base.update(overrides)
    # 返却します
    return base
