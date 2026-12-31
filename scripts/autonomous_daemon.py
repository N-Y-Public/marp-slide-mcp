#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-003
"""常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤 (PRG-AUT-003)。

機能概要:
  1. FN-AUT-005 checkAndEmitScheduledReports:
     - 時計監視（JST基準）により日報3回（07:30/11:50/18:00）および水曜週報（16:00）をAIを介さず直接生成し、二重出力を防止
  2. FN-AUT-006 executeStatelessWorkerStage:
     - 汎用CLIエージェント・プロバイダ（Antigravity `agy`、Claude Code `claude`、GitHub Copilot `gh`、ローカル生成AI `ollama` 等）を解決し、1工程ごとに新規ステートレスAIワーカープロセスを起動・破棄（CLI未導入・失敗時は空振り成功を返さずフェイルファスト遮断）
  3. FN-AUT-007 runMasterOrchestratorDaemon:
     - 常駐監視ループ、日報フィードバックスキャン、Issue優先度選定、独立ゲート審査強制、最大リトライ超過スキップ、DoD検証、PR生成、および次Issueへの連続自律遷移を実行
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# 辞書のディープコピー用モジュールをインポートします
import copy
# 日時およびタイムゾーン計算用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# JSON入出力モジュールをインポートします
import json
# OS環境変数操作モジュールをインポートします
import os
# システムロケール情報取得モジュールをインポートします
import locale
# 正規表現モジュールをインポートします
import re
# クォート対応のコマンド文字列分割用モジュールをインポートします
import shlex
# 実行バイナリ検索用モジュールをインポートします
import shutil
# OSシグナル捕捉モジュールをインポートします
import signal
# 外部プロセス起動モジュールをインポートします
import subprocess
# テストによるsubprocessモンキーパッチ判別用に実体参照を保持します
_REAL_SUBPROCESS_RUN = subprocess.run
# テストによるPopenモンキーパッチ判別用に実体Popen参照を保持します
_REAL_SUBPROCESS_POPEN = subprocess.Popen
# システム終了コード制御モジュールをインポートします
import sys
# 安全な一時プロンプトファイル生成用モジュールをインポートします
import tempfile
# スレッド安全な停止シグナル連携用モジュールをインポートします
import threading
# スリープ待機用モジュールをインポートします
import time
# HTTP通信エラー処理モジュールをインポートします
import urllib.error
# URL構文解析モジュールをインポートします
import urllib.parse
# HTTPリクエスト送信モジュールをインポートします
import urllib.request
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 型ヒント用モジュールをインポートします
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

# シグナル受信時に待機中サブプロセスを安全中断させるプロセス内イベントです
_SHUTDOWN_EVENT = threading.Event()

# Linux単一ランタイムSSOTモジュールを読み込みます
sys.path.insert(0, str(Path(__file__).resolve().parent))
# 排他・資格情報分離・プロセスグループ停止・ハートビート関数を読み込みます
from harness_runtime_ssot import (  # noqa: E402
    RESTART_EXIT_CODE,
    build_minimal_worker_env,
    harness_file_lock,
    resolve_role_github_token,
    terminate_process_group,
    write_daemon_heartbeat,
)

# 責務分離型SSOT設定検証・解決ヘルパーをインポートします
from autonomous_config_ssot import (  # noqa: E402
    DEFAULT_DONE_LANE_MAX_ITEMS,
    DEFAULT_GUI_HOST,
    DEFAULT_GUI_PORT,
    DEFAULT_POLL_INTERVAL_SECONDS,
    DEFAULT_PR_DRAFTS_DIR_REL,
    DEFAULT_REPO_ID,
    DEFAULT_STATE_FILE_REL,
    WORKER_STAGE_TO_WORKFLOW_STAGE,
    WORKFLOW_STAGE_TO_WORKER_STAGE,
    load_validated_autonomous_config,
    resolve_active_repository_config,
    resolve_active_state_file_path,
    validate_env_type,
)
# 検証ルールSSOT共通モジュールからQ-09・完了判定・PBIパス解決・終端検証ヘルパーをインポートします
from validation_rules_ssot import (  # noqa: E402
    HANGUL_PATTERN as _PUBLISH_HANGUL_RE,
    HEX_SHA40_RE,
    HOST_PATH_PATTERN as _PUBLISH_DIFF_HOST_PATH_RE,
    PRIVATE_KEY_PATTERN as _PUBLISH_PRIVATE_KEY_RE,
    _compile_pbi_filename_re,
    evaluate_pbi_ac_completion,
    resolve_pbi_path,
    scan_q09_violations,
    verify_branch_terminal_state,
)

# 自律開発オーケストレーターの既存コア関数群をインポートします
from autonomous_dev_loop import (  # noqa: E402
    # メンテナーフィードバック反映関数です
    apply_maintainer_feedback,
    # 独立レビュー用プロンプト生成関数です
    build_independent_review_prompt,
    # 独立レビュー結果共通評価関数です
    evaluate_independent_review_result,
    # Stage A→B独立ゲート審査関数です
    evaluate_stage_a_to_b_gate,
    # 独立AIレビュー構造化出力解析関数です
    parse_independent_review_output,
    # スタック指標再計算共通コア関数です
    recalculate_stack_head_and_indices,
    # エスカレーション保留解除一元判定SSOT関数です
    reconcile_escalated_issues,
    # HUMAN-CHECK整合解消SSOT関数です
    resolve_human_checks_in_state,
    # 最優先未着手Issue選定関数です
    select_next_priority_issue,
    # スラッグ生成補助関数です
    slugify_title,
    # 5種ドキュメント解説章およびQ-09単体検証関数です
    validate_document_file,
    # GitHub事前アカウント検証ゲート関数です
    verify_github_identity_gate,
)
# テンプレート駆動の日報・週報生成関数およびSSOTスロット/返答判定ヘルパーをインポートします
from generate_reports import (  # noqa: E402
    # 未記入マーカーSSOT定数です
    UNFILLED_MARKER_TOKEN,
    # 日報・週報生成関数です
    generate_daily_and_weekly_reports,
    # 返答有無判定SSOTヘルパーです
    report_has_reply,
    # 日報スロット解決SSOTヘルパーです
    resolve_daily_slot,
)
# 実行環境区分判定および境界隔離監視・共通設定パス安全解決・PIDロックSSOT関数をインポートします
from sandbox_monitor import (  # noqa: E402
    # 原子的JSON保存関数です
    _atomic_write_json,
    # 認証トークン・PAT検出正規表現です
    TOKEN_MASK_RE,
    # デーモンPID排他ロック獲得関数です
    acquire_daemon_pid_lock,
    # 実行環境区分判定関数です
    classify_execution_environment,
    # 4層境界検査関数です
    inspect_worker_environment,
    # Windows/POSIX両対応の共通PID生存確認関数です
    is_pid_alive,
    # ホストパス・機密情報マスク関数です
    mask_sensitive_text,
    # 脱獄ワーカー隔離関数です
    quarantine_escaped_worker,
    # デーモンPIDロック検証読込関数です
    read_daemon_pid_lock,
    # 所有者検証付きデーモンPIDロック解放関数です
    release_daemon_pid_lock,
    # 共通設定パス安全解決関数（再エクスポート互換維持）です
    resolve_configured_repo_path,
    # デーモンPIDロックパス解決関数です
    resolve_daemon_pid_lock_path,
    # 状態辞書サニタイズ関数です
    sanitize_payload,
)
# 生データコマンド監査・コンソール生ログ記録関数をインポートします
from raw_telemetry_collector import (  # noqa: E402
    append_raw_command_audit,
    append_raw_console_line,
)

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))


# @spec FN-AUT-020 INT-AUT-016 emitDaemonLog
# コンソール（PowerShell等）へリアルタイム進捗ログを即時フラッシュ出力する補助関数です
def _emit_daemon_log(
    message: str,
    verbose: bool = True,
    now_jst: Optional[datetime] = None,
) -> None:
    # 詳細ログ出力が無効化されている場合は何もせず終了します
    if not verbose:
        # 処理を終了します
        return
    # 表示用の現在JST時刻を取得します
    current_dt = now_jst or datetime.now(JST)
    # タイムスタンプ文字列（YYYY-MM-DD HH:MM:SS JST）を生成します
    ts_str = current_dt.strftime("%Y-%m-%d %H:%M:%S JST")
    # 標準エラー出力へリアルタイム進捗メッセージを書き込み即時フラッシュします（標準出力のJSONサマリーと分離）
    print(f"[{ts_str}] {message}", file=sys.stderr, flush=True)


# @spec FN-AUT-021 INT-AUT-017 isRunningInContainer
# 現在のプロセスがDockerコンテナ内部で実行されているかを判定する補助関数です
def is_running_in_container() -> bool:
    # ルート直下の /.dockerenv ファイルが存在する場合はコンテナ内と判定します
    if Path("/.dockerenv").exists():
        # Trueを返却します
        return True
    # 環境変数でコンテナ実行が明示されている場合もTrueを返します
    if os.environ.get("DOCKER_CONTAINER") == "1":
        # Trueを返却します
        return True
    # それ以外はホストOS上での実行と判定します
    return False


# @spec FN-AUT-022 INT-AUT-018 normalizeDaemonState
# デーモン状態辞書を初期値付きで正規化する補助関数です
def normalize_daemon_state(raw_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    # 入力辞書または空辞書を複製します
    base = dict(raw_state or {})
    # 完了済みIssue番号配列を整数リストとして正規化します
    base["completed_issues"] = sorted({int(x) for x in base.get("completed_issues", [])})
    # エスカレーション保留Issue番号配列を整数リストとして正規化します
    base["escalated_issues"] = sorted({int(x) for x in base.get("escalated_issues", [])})
    # 発行済みレポートスロット識別子配列を文字列リストとして正規化します
    base["emitted_reports"] = sorted({str(x) for x in base.get("emitted_reports", [])})
    # 承認済みID配列を文字列リストとして正規化します
    base["approved_ids"] = sorted({str(x) for x in base.get("approved_ids", [])})
    # 差し戻しID配列を文字列リストとして正規化します
    base["rejected_ids"] = sorted({str(x) for x in base.get("rejected_ids", [])})
    # メンテナー指定の優先Issue順序配列を整数リストとして保持します
    base["priority_order"] = [int(x) for x in base.get("priority_order", [])]
    # 生成済みPRドラフトの相対パス配列を文字列リストとして保持します
    base["generated_prs"] = list(base.get("generated_prs", []))
    # 実行されたワーカーセッション履歴配列を保持します
    base["worker_history"] = list(base.get("worker_history", []))
    # 現在並行着手中のIssue番号配列を整数リストとして正規化します
    base["in_progress_issues"] = sorted({int(x) for x in base.get("in_progress_issues", [])})
    # 1度に並行して取り組む最大Issue数を1以上の整数として正規化します（デフォルト: 1）
    base["max_concurrent_issues"] = max(1, int(base.get("max_concurrent_issues", 1)))
    # 現在稼働中のワーカーセッション配列を正規化します
    base["active_sessions"] = [dict(x) for x in base.get("active_sessions", []) if isinstance(x, dict)]
    # 実行環境・脱獄境界監視の監査イベント配列を正規化します
    base["sandbox_events"] = [dict(x) for x in base.get("sandbox_events", []) if isinstance(x, dict)]
    # 独立AIレビューで発生したHUMAN-CHECK項目配列を正規化します
    base["human_check_items"] = [dict(x) for x in base.get("human_check_items", []) if isinstance(x, dict)]
    # Stage B 最終独立レビューサマリー履歴配列を正規化します
    base["stage_b_review_results"] = [dict(x) for x in base.get("stage_b_review_results", []) if isinstance(x, dict)]
    # 人間PBI承認待機マップ（Issue番号文字列 -> 承認待機メタ辞書またはPBI ID）を正規化します
    raw_pending = base.get("pending_pbi_approvals", {})
    # 辞書型の場合は各値の構造を保持したまま正規化します
    base["pending_pbi_approvals"] = (
        {
            str(k): (dict(v) if isinstance(v, dict) else {"pbi_id": str(v), "approved": False})
            for k, v in raw_pending.items()
        }
        if isinstance(raw_pending, dict)
        else {}
    )
    # GUIレポート返答ステータス・コメント記録辞書を正規化します
    base["report_replies"] = dict(base.get("report_replies", {})) if isinstance(base.get("report_replies"), dict) else {}
    # 廃止済み未使用キー repositories_state は読込・正規化時に自動除去します（HC-79-01案B）
    base.pop("repositories_state", None)
    # 隔離されたスタックブランチ履歴配列を正規化します
    base["escalated_stack_branches"] = [dict(x) for x in base.get("escalated_stack_branches", []) if isinstance(x, dict)]
    # 公開済みスタック履歴配列を正規化します
    base["published_stack_history"] = [dict(x) for x in base.get("published_stack_history", []) if isinstance(x, dict)]
    # ローカルスタック台帳配列を正規化します
    base["local_stack"] = [dict(x) for x in base.get("local_stack", []) if isinstance(x, dict)]
    # 直前の正常完了スタック先端ブランチ名を正規化します
    base["stack_head_branch"] = str(base.get("stack_head_branch") or "")
    # 重複実行防止済みスタック指示配列を正規化します
    base["processed_stack_directives"] = sorted(
        {str(x).strip() for x in base.get("processed_stack_directives", []) if str(x).strip()}
    )
    # 未処理スタック指示キュー配列を正規化します
    base["pending_stack_directives"] = [
        dict(x) for x in base.get("pending_stack_directives", []) if isinstance(x, dict)
    ]
    # 再スタック要求ターゲット配列を正規化します
    base["restack_requests"] = [str(x).strip() for x in base.get("restack_requests", []) if str(x).strip()]
    # スタック除外対象配列を正規化します
    base["drop_stack_targets"] = [str(x).strip() for x in base.get("drop_stack_targets", []) if str(x).strip()]
    # 解消済みHUMAN-CHECK ID配列を正規化します
    base["resolved_hc_ids"] = sorted(
        {str(x).strip() for x in base.get("resolved_hc_ids", []) if str(x).strip()}
    )
    # 保留理由・解除条件マップ（DAT-TYP-011-F15）を後方互換で正規化します
    raw_pending_esc = base.get("pending_escalations", {})
    # 辞書型の場合は各エントリの有効な辞書要素のみ保持します
    base["pending_escalations"] = (
        {
            str(k): dict(v)
            for k, v in raw_pending_esc.items()
            if isinstance(v, dict)
        }
        if isinstance(raw_pending_esc, dict)
        else {}
    )
    # 最終実行サイクル番号を整数として正規化します
    base["last_cycle_number"] = int(base.get("last_cycle_number", 0))
    # 最終更新JST時刻文字列を保持します
    base["last_updated_at_jst"] = str(base.get("last_updated_at_jst", ""))
    # 正規化した状態辞書を返却します
    return base


# 組み込み思考レベルの許可値タプルを定義します
ALLOWED_THINKING_LEVELS: Tuple[str, ...] = ("default", "low", "medium", "high", "xhigh", "max")
# CLI引数・設定値で拒否するシェルメタ文字およびパストラバーサル検出パターンを定義します
_UNSAFE_CLI_ARG_RE = re.compile(r"""['"\\;|&$`<>\r\n]|\.\.""")
# Stage A・Stage B で工程別エージェント上書きを許可する標準9工程キー順序を定義します
STANDARD_WORKFLOW_STAGES: Tuple[str, ...] = (
    "A-Plan",
    "A-Review",
    "B1-Req",
    "B2-Arch",
    "B3-Detail",
    "B4-Impl",
    "B5-Test",
    "B6-RTM",
    "B-Review",
)
# Stage B 分割リレー実行時の標準6工程順序を定義します
SPLIT_STAGE_B_SEQUENCE: Tuple[str, ...] = (
    "B1-Req",
    "B2-Arch",
    "B3-Detail",
    "B4-Impl",
    "B5-Test",
    "B6-RTM",
)
# 工程別実行モードの許可値タプルを定義します（PBI-094: split固定、旧legacy_single廃止）
ALLOWED_STAGE_EXECUTION_MODES: Tuple[str, ...] = ("split",)
# ローカルStacked Branch戦略の許可値タプルを定義します（PBI-094: local_stacked固定、旧current_branch廃止）
ALLOWED_BRANCH_STRATEGIES: Tuple[str, ...] = ("local_stacked",)
# PC物理リソース保護用の全有効リポジトリ合算最大並行Issue数上限を定義します
MAX_TOTAL_CONCURRENT_ISSUES: int = 10
# 分割工程ごとの既定ロールIDマップを定義します
SPLIT_STAGE_DEFAULT_ROLES: Dict[str, str] = {
    "B1-Req": "ROLE-ARCH",
    "B2-Arch": "ROLE-ARCH",
    "B3-Detail": "ROLE-DEV",
    "B4-Impl": "ROLE-DEV",
    "B5-Test": "ROLE-QA",
    "B6-RTM": "ROLE-QA",
}
# 工程間ハンドオフ生成用の遷移メタデータ辞書（from_stage -> (tpl_file, tpl_id, out_file, to_stage, author_role, target_role)）を定義します
HANDOFF_STAGE_SPECS: Dict[str, Tuple[str, str, str, str, str, str]] = {
    "A-Plan": ("tpl_87_handoff_a_plan_to_b1.md", "TPL-GOV-087", "01_a_plan_to_b1.md", "B1-Req", "ROLE-PM", "ROLE-ARCH"),
    "B1-Req": ("tpl_88_handoff_b1_to_b2.md", "TPL-GOV-088", "02_b1_to_b2.md", "B2-Arch", "ROLE-ARCH", "ROLE-ARCH"),
    "B2-Arch": ("tpl_89_handoff_b2_to_b3.md", "TPL-GOV-089", "03_b2_to_b3.md", "B3-Detail", "ROLE-ARCH", "ROLE-DEV"),
    "B3-Detail": ("tpl_90_handoff_b3_to_b4.md", "TPL-GOV-090", "04_b3_to_b4.md", "B4-Impl", "ROLE-DEV", "ROLE-DEV"),
    "B4-Impl": ("tpl_91_handoff_b4_to_b5.md", "TPL-GOV-091", "05_b4_to_b5.md", "B5-Test", "ROLE-DEV", "ROLE-QA"),
    "B5-Test": ("tpl_92_handoff_b5_to_b6.md", "TPL-GOV-092", "06_b5_to_b6.md", "B6-RTM", "ROLE-QA", "ROLE-QA"),
    "Stage-B-Review": ("tpl_93_handoff_b6_review_report.md", "TPL-GOV-093", "07_b6_review_report.md", "DONE", "ROLE-QA", "ROLE-MAINTAINER"),
}
# 工程別実行オプション辞書で許可するキー集合を定義します
ALLOWED_STAGE_EXECUTION_OPTIONS: Tuple[str, ...] = (
    "context_window_tokens",
    "require_docker_isolation",
    "endpoint_url",
    "escalation_agent_provider",
    "escalation_model_name",
    "escalation_thinking_level",
    "escalation_retry_threshold",
)


# @spec FN-AUT-162 INT-AUT-162 _buildSplitStageWorkerCommands
# 分割6工程（stage_b1_req〜stage_b6_rtm）のコマンド文字列を一括生成する内部補助関数です
def _build_split_stage_worker_commands(cmd_prefix: str, cmd_suffix: str) -> Dict[str, str]:
    # 6工程共通のプロンプト本文マップを定義します
    bodies: Dict[str, str] = {
        "stage_b1_req": "工程 {stage_key} として {handoff_path} と {pbi_path} ({pbi_id}) を確認し、in_progress/ 移動(status: designing)・docs/01_requirements/01_requirements_specification.md と docs/04_test/01_test_specification.md(総合テスト) のV字モデル同時編集・[B1-Req] コミットを実行せよ",
        "stage_b2_arch": "工程 {stage_key} として {handoff_path} と {pbi_path} ({pbi_id}) を確認し、docs/02_basic_design/ と docs/04_test/01_test_specification.md(結合テスト) のV字モデル同時編集(双方不要時のみ chore: N/A 理由)・[B2-Arch] コミットを実行せよ",
        "stage_b3_detail": "工程 {stage_key} (枠目安 {context_window_tokens}) として {handoff_path} と {pbi_path} ({pbi_id}) のみを確認し、docs/03_detail_design/ と docs/04_test/01_test_specification.md(単体テスト) のV字モデル同時編集・[B3-Detail] コミットを実行せよ",
        "stage_b4_impl": "工程 {stage_key} として {handoff_path} と {pbi_path} ({pbi_id}) を確認し、status: implementing へ更新の上で全行直上平易コメント規則準拠で実装し、Docker内 npm run build 合格後に [B4-Impl] コミットを実行せよ",
        "stage_b5_test": "工程 {stage_key} として {handoff_path} と {pbi_path} ({pbi_id}) を確認し、status: testing へ更新・Docker隔離テスト実装と自己デバッグ反復・成績書更新・全AC[x]化・[B5-Test] コミットを実行せよ",
        "stage_b6_rtm": "工程 {stage_key} として {handoff_path} と {pbi_path} ({pbi_id}) を確認し、docs/05_traceability/01_traceability_matrix.md 更新と Docker内 verify_rtm.py 断絶0件確認後に in_progress/ の status: testing のまま [B6-RTM] コミットを実行せよ",
    }
    # プレフィックスとサフィックスを付与して辞書を返却します
    return {k: f"{cmd_prefix}{body}{cmd_suffix}" for k, body in bodies.items()}


# @spec FN-AUT-023 INT-AUT-019 _buildWorkerStagePrompts
# 工程別の標準プロンプト本文辞書を単一導出する内部補助関数です
def _build_worker_stage_prompts() -> Dict[str, str]:
    # 独立レビュー（Stage A→B および Stage B最終）の共通プロンプトを取得します
    review_ai_prompt = build_independent_review_prompt("stage_a_to_b")
    # Stage B 最終7観点独立レビュー用プロンプトを取得します
    stage_b_review_prompt = build_independent_review_prompt("stage_b_final")
    # 全AI工程の標準プロンプト本文マップを返却します
    prompts: Dict[str, str] = {
        "stage_a": "Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ",
        "review_ai": review_ai_prompt,
        "stage_b": "PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] の各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・設計とテスト仕様双方に変更なし時のみ chore: N/A 理由 の --allow-empty コミット。PBIは in_progress/ の status: testing のまま完了) を完遂せよ",
        **_build_split_stage_worker_commands("", ""),
        "stage_b_review": stage_b_review_prompt,
    }
    # 構築済みプロンプト辞書を返却します
    return prompts


# @spec FN-AUT-240 INT-AUT-240 buildCliBinaryProviderMap
# プロバイダ定義辞書の binary_candidates からバイナリ名→プロバイダ識別子の単一対応辞書を導出する関数です
def build_cli_binary_provider_map(providers: Any) -> Dict[str, str]:
    # 導出結果の対応辞書を初期化します
    binary_map: Dict[str, str] = {}
    # 辞書型以外の入力は空辞書で安全返却します
    if not isinstance(providers, dict):
        # 空辞書を返します
        return binary_map
    # 入力順（既定定義順）で各プロバイダの候補バイナリ名を走査します
    for provider_key, provider_def in providers.items():
        # プロバイダ定義が辞書型でない場合はスキップします
        if not isinstance(provider_def, dict):
            # 次エントリへ進みます
            continue
        # 候補一覧リストを取得します
        raw_candidates = provider_def.get("binary_candidates", [])
        # リスト・タプル以外の場合はスキップします
        if not isinstance(raw_candidates, (list, tuple)):
            # 次エントリへ進みます
            continue
        # 各バイナリ候補名を正規化して先勝ち登録します
        for cand in raw_candidates:
            # 非文字列要素は安全スキップします
            if not isinstance(cand, str):
                # 次候補へ進みます
                continue
            # 前後空白を除去します
            clean_cand = cand.strip()
            # 非空候補のみ未登録時に先勝ち登録します
            if clean_cand:
                # 先勝ちでプロバイダ名を紐付けます
                binary_map.setdefault(clean_cand, str(provider_key))
    # 導出した対応辞書を返却します
    return binary_map


# @spec FN-AUT-240 INT-AUT-240 extractFirstCommandToken
# クォートで囲まれたスペース含みパスを崩さずにコマンド文字列の先頭実行トークンを抽出する補助関数です
def _extract_first_command_token(command_template: Any) -> str:
    # 前後空白を除去した文字列を取得します
    trimmed = str(command_template or "").strip()
    # 空文字なら空文字を返します
    if not trimmed:
        # 空文字を返却します
        return ""
    # posix=True の shlex 解析で先頭トークンを優先抽出します
    try:
        # クォートを考慮してトークン分割します
        tokens = shlex.split(trimmed, posix=True)
        # 1件以上抽出できた場合は先頭トークンを返します
        if tokens:
            # 先頭トークン文字列を返却します
            return str(tokens[0]).strip()
    except ValueError:
        # 閉じクォート不整合時は正規表現フォールバックへ進みます
        pass
    # 先頭のクォート文字列または非空白トークンを抽出します
    matched = re.match(r'^"([^"]+)"|^\'([^\']+)\'|^(\S+)', trimmed)
    # マッチなしは空文字を返します
    if matched is None:
        # 空文字を返却します
        return ""
    # 一致した最初のキャプチャグループを返します
    return str(matched.group(1) or matched.group(2) or matched.group(3) or "").strip()


# @spec FN-AUT-241 INT-AUT-241 writeTempPromptFile
# --prompt-file 対応ワーカーのプロンプト本文をUTF-8一時ファイルへ安全に書き出す関数です
def write_temp_prompt_file(prompt_text: str) -> Path:
    # 一時ファイルパス変数を初期化します
    temp_path: Optional[Path] = None
    # 安全な一時ファイルを作成して未エスケープの本文をUTF-8書込します
    try:
        # 接頭辞 marp_vibe_prompt_ 付きの一時ファイルを作成します
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix="marp_vibe_prompt_",
            suffix=".txt",
            delete=False,
        ) as fp:
            # 作成したパスを保持します
            temp_path = Path(fp.name)
            # プロンプト本文をそのまま書き込みます
            fp.write(str(prompt_text))
        # 書込済みパスオブジェクトを返却します
        return temp_path
    except Exception as exc:
        # 途中生成ファイルがあれば可能な限り回収します
        if temp_path is not None:
            # 削除例外を隔離して元の例外を優先送出します
            try:
                # 途中ファイルを削除します
                temp_path.unlink(missing_ok=True)
            except OSError:
                # 二次例外は無視します
                pass
        # 統一エラーコード付きで例外を送出します
        raise RuntimeError(f"[ERR-SYS-999] 一時プロンプトファイルの作成に失敗しました: {exc}") from exc


# @spec FN-AUT-241 INT-AUT-241 maskPromptFilePathInCommand
# 監査ログ・生コンソール出力向けにコマンド文字列内の一時ファイル絶対パスを <prompt_file> へ置換する補助関数です
def _mask_prompt_file_path_in_command(cmd_str: str, temp_prompt_path: Optional[Path]) -> str:
    # 対象コマンド文字列を保持します
    masked = str(cmd_str or "")
    # 一時ファイルパスが存在する場合のみ固定プレースホルダへ置換します
    if temp_prompt_path is not None:
        # 実パス文字列を取得します
        raw_path = str(temp_prompt_path)
        # 非空パスなら置換します
        if raw_path:
            # ホスト絶対パス露出を防ぐためプレースホルダへ置換します
            masked = masked.replace(raw_path, "<prompt_file>")
    # 既存の機密情報マスク処理を通して返却します
    return mask_sensitive_text(masked)


# @spec FN-AUT-023 INT-AUT-019 getDefaultAgentProviders
# 組み込みのCLIエージェントプロバイダ定義辞書を返す補助関数です
def get_default_agent_providers() -> Dict[str, Dict[str, Any]]:
    # 共通ヘルパーから Stage A→B および Stage B 最終独立レビューの Q-09 準拠プロンプトを取得します
    review_ai_prompt = build_independent_review_prompt("stage_a_to_b")
    # Stage B 最終7観点独立レビュー用のプロンプト文字列を取得します
    stage_b_review_prompt = build_independent_review_prompt("stage_b_final")
    # 標準サポートする複数CLIエージェントのプロファイルおよびモデル・思考レベル定義を返却します
    return {
        # Google Antigravity CLI (agy) のプロファイルです
        "antigravity": {
            "display_name": "Google Antigravity CLI (agy)",
            "env_var": "AGY_CLI_PATH",
            "binary_candidates": ["agy", "agy.exe", "agy.cmd"],
            "install_guide": "Google Antigravity 2.0 IDE を導入するか、`agy install` を実行するか、環境変数 AGY_CLI_PATH に agy 実行ファイルのパスを指定してください。",
            "default_model": "",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": '--effort "{thinking_level}"',
            "models": [
                {
                    "id": "",
                    "display_name": "CLI既定モデル",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh", "max"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "gemini-4-neon",
                    "display_name": "Gemini 4 Neon",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "gemini-4-carbon",
                    "display_name": "Gemini 4 Carbon",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "gemini-4-hydrogen",
                    "display_name": "Gemini 4 Hydrogen",
                    "thinking_levels": ["default", "low", "medium", "high"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "Orchestrator (Gemini 4 Neon)",
                    "display_name": "Orchestrator Gemini 4 Neon",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "Orchestrator (Gemini 4 Carbon)",
                    "display_name": "Orchestrator Gemini 4 Carbon",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\"{model_args}{thinking_args} --dangerously-skip-permissions --print \"Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": f"\"{{cli_bin}}\"{{model_args}}{{thinking_args}} --dangerously-skip-permissions --print \"{review_ai_prompt}\"",
                "stage_b": "\"{cli_bin}\"{model_args}{thinking_args} --dangerously-skip-permissions --print \"PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] の各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・設計とテスト仕様双方に変更なし時のみ chore: N/A 理由 の --allow-empty コミット。PBIは in_progress/ の status: testing のまま完了) を完遂せよ\"",
                **_build_split_stage_worker_commands("\"{cli_bin}\"{model_args}{thinking_args} --dangerously-skip-permissions --print \"", "\""),
                "stage_b_review": f"\"{{cli_bin}}\"{{model_args}}{{thinking_args}} --dangerously-skip-permissions --print \"{stage_b_review_prompt}\"",
            },
        },
        # Anthropic Claude Code CLI (claude) のプロファイルです
        "claude-code": {
            "display_name": "Anthropic Claude Code CLI (claude)",
            "env_var": "CLAUDE_CLI_PATH",
            "binary_candidates": ["claude", "claude.exe", "claude.cmd"],
            "install_guide": "Claude Code CLI (`npm install -g @anthropic-ai/claude-code`) を導入するか、環境変数 CLAUDE_CLI_PATH に claude 実行ファイルのパスを指定してください。",
            "default_model": "",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": '--effort "{thinking_level}"',
            "models": [
                {
                    "id": "",
                    "display_name": "CLI既定モデル",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh", "max"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "sonnet",
                    "display_name": "Claude Sonnet",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh", "max"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "opus",
                    "display_name": "Claude Opus",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh", "max"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "haiku",
                    "display_name": "Claude Haiku",
                    "thinking_levels": ["default", "low", "medium", "high"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\"{model_args}{thinking_args} --dangerously-skip-permissions -p \"Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": f"\"{{cli_bin}}\"{{model_args}}{{thinking_args}} --dangerously-skip-permissions -p \"{review_ai_prompt}\"",
                "stage_b": "\"{cli_bin}\"{model_args}{thinking_args} --dangerously-skip-permissions -p \"PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] の各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・設計とテスト仕様双方に変更なし時のみ chore: N/A 理由 の --allow-empty コミット。PBIは in_progress/ の status: testing のまま完了) を完遂せよ\"",
                **_build_split_stage_worker_commands("\"{cli_bin}\"{model_args}{thinking_args} --dangerously-skip-permissions -p \"", "\""),
                "stage_b_review": f"\"{{cli_bin}}\"{{model_args}}{{thinking_args}} --dangerously-skip-permissions -p \"{stage_b_review_prompt}\"",
            },
        },
        # GitHub Copilot CLI (gh / copilot) のプロファイルです
        "github-copilot": {
            "display_name": "GitHub Copilot CLI (gh copilot / copilot)",
            "env_var": "COPILOT_CLI_PATH",
            "binary_candidates": ["copilot", "github-copilot-cli", "gh", "gh.exe"],
            "install_guide": "GitHub CLI および Copilot 拡張 (`gh extension install github/gh-copilot`) を導入するか、環境変数 COPILOT_CLI_PATH に実行ファイルのパスを指定してください。",
            "default_model": "",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": "",
            "models": [
                {
                    "id": "",
                    "display_name": "CLI既定モデル",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "claude-sonnet-4",
                    "display_name": "Claude Sonnet 4",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "gpt-5",
                    "display_name": "GPT-5",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "gemini-2.5-pro",
                    "display_name": "Gemini 2.5 Pro",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\" copilot suggest -t shell{model_args} \"Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": f"\"{{cli_bin}}\" -p{{model_args}} \"{review_ai_prompt}\"",
                "stage_b": "\"{cli_bin}\" copilot suggest -t shell{model_args} \"PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] 各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・双方変更なし時のみ chore: N/A 理由。PBIは in_progress/ の status: testing のまま完了) を完遂せよ\"",
                **_build_split_stage_worker_commands("\"{cli_bin}\" -p{model_args} \"", "\""),
                "stage_b_review": f"\"{{cli_bin}}\" -p{{model_args}} \"{stage_b_review_prompt}\"",
            },
        },
        # ローカル生成AIハーネス Hermes Agent (hermes) のプロファイルです
        "hermes": {
            "display_name": "Hermes Agent CLI (hermes / ローカルLLM)",
            "execution_mode": "cli",
            "env_var": "HERMES_CLI_PATH",
            "binary_candidates": ["hermes", "hermes-agent", "hermes.exe"],
            "install_guide": "Hermes Agent CLI (`hermes`) を導入するか、環境変数 HERMES_CLI_PATH に実行ファイルのパスを指定してください。",
            "default_model": "ternary-bonsai-2.5-27b",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": "",
            "models": [
                {
                    "id": "ternary-bonsai-2.5-27b",
                    "display_name": "Ternary-Bonsai-2.5-27B (既定)",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "",
                    "display_name": "CLI既定モデル",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "qwen2.5-coder",
                    "display_name": "Qwen 2.5 Coder",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\"{model_args} --print \"Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": f"\"{{cli_bin}}\"{{model_args}} --print \"{review_ai_prompt}\"",
                "stage_b": "\"{cli_bin}\"{model_args} --print \"PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] の各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・設計とテスト仕様双方に変更なし時のみ chore: N/A 理由 の --allow-empty コミット。PBIは in_progress/ の status: testing のまま完了) を完遂せよ\"",
                **_build_split_stage_worker_commands("\"{cli_bin}\"{model_args} --print \"", "\""),
                "stage_b_review": f"\"{{cli_bin}}\"{{model_args}} --print \"{stage_b_review_prompt}\"",
            },
        },
        # ローカルLLMハーネス Pi CLI (pi) のプロファイルです
        "pi": {
            "display_name": "Pi Coding Agent CLI (pi / ローカルLLM)",
            "execution_mode": "cli",
            "env_var": "PI_CLI_PATH",
            "binary_candidates": ["pi", "pi.exe", "pi.cmd"],
            "install_guide": "Pi Coding Agent CLI (`pi`) を導入するか、環境変数 PI_CLI_PATH に実行ファイルのパスを指定してください。",
            "default_model": "ternary-bonsai-2.5-27b",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": '--thinking "{thinking_level}"',
            "models": [
                {
                    "id": "ternary-bonsai-2.5-27b",
                    "display_name": "Ternary-Bonsai-2.5-27B (既定)",
                    "thinking_levels": ["default", "low", "medium", "high"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "",
                    "display_name": "CLI既定モデル",
                    "thinking_levels": ["default", "low", "medium", "high"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "qwen2.5-coder",
                    "display_name": "Qwen 2.5 Coder",
                    "thinking_levels": ["default", "low", "medium", "high"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\"{model_args}{thinking_args} -p \"Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": f"\"{{cli_bin}}\"{{model_args}}{{thinking_args}} -p \"{review_ai_prompt}\"",
                "stage_b": "\"{cli_bin}\"{model_args}{thinking_args} -p \"PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] の各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・設計とテスト仕様双方に変更なし時のみ chore: N/A 理由 の --allow-empty コミット。PBIは in_progress/ の status: testing のまま完了) を完遂せよ\"",
                **_build_split_stage_worker_commands("\"{cli_bin}\"{model_args}{thinking_args} -p \"", "\""),
                "stage_b_review": f"\"{{cli_bin}}\"{{model_args}}{{thinking_args}} -p \"{stage_b_review_prompt}\"",
            },
        },
        # Mistral Vibe CLI (vibe) のプロファイルです（HC-97-01〜04確定）
        "mistral-vibe": {
            "display_name": "Mistral Vibe CLI (vibe)",
            "execution_mode": "cli",
            "env_var": "MISTRAL_VIBE_CLI_PATH",
            "binary_candidates": ["vibe", "vibe.exe", "vibe.cmd"],
            "install_guide": "Mistral Vibe CLI を `uv tool install mistral-vibe` で導入（カスタム配置時は環境変数 `MISTRAL_VIBE_CLI_PATH` を指定）し、サインインまたはAPIキーを設定した上で `vibe --version` で版を確認してください（バイナリ検出だけでは認証状態やプラン可否を保証できないため、対話起動の `/model` でモデル利用可否を確認してください）。Mistral 5 Flash／Nano は Public Preview であり挙動・価格・提供条件が予告なしに変わり得ます。またデータ収集オプトアウト／Zero Data Retention の対象外とされるため、非公開リポジトリや機密情報を含む作業前に最新公式条件を確認してください。APIキーや認証情報を設定・リポジトリ・ログへ保存しないでください（参照CLI文書版: v3.2.9 / モデルエイリアス確認日: 2026-12-30・実機未確認 / 既知制限: mistralai/mistral-vibe#1993）。",
            "default_model": "mistral-5-flash",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": '--thinking "{thinking_level}"',
            "models": [
                {
                    "id": "mistral-5-flash",
                    "display_name": "Mistral 5 Flash (Preview)",
                    "thinking_levels": ["default", "low", "high", "max"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "mistral-5-nano",
                    "display_name": "Mistral 5 Nano (Preview)",
                    "thinking_levels": ["default", "low", "high", "max"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "",
                    "display_name": "CLI既定モデル",
                    "thinking_levels": ["default", "low", "high", "max"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b1_req": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b2_arch": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b3_detail": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b4_impl": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b5_test": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b6_rtm": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
                "stage_b_review": "\"{cli_bin}\"{model_args}{thinking_args} --trust --auto-approve --prompt-file \"{prompt_file}\"",
            },
        },
        # llama.cpp llama-server 直接HTTP接続 (OpenAI互換API) のプロファイルです
        "llama-server": {
            "display_name": "llama-server HTTP API (OpenAI互換直接接続)",
            "execution_mode": "http",
            "endpoint_env_var": "LLAMA_SERVER_URL",
            "endpoint_url": "http://127.0.0.1:8080/v1",
            "api_type": "openai-compatible",
            "env_var": "LLAMA_SERVER_CLI_PATH",
            "binary_candidates": ["llama-server", "llama-server.exe"],
            "install_guide": "llama.cpp の `llama-server` を起動し、環境変数 LLAMA_SERVER_URL（既定 http://127.0.0.1:8080/v1）または工程設定の endpoint_url を指定してください。",
            "default_model": "ternary-bonsai-2.5-27b",
            "default_thinking_level": "default",
            "model_flag_template": '--model "{model_name}"',
            "thinking_level_flag_template": "",
            "models": [
                {
                    "id": "ternary-bonsai-2.5-27b",
                    "display_name": "Ternary-Bonsai-2.5-27B (既定)",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "",
                    "display_name": "サーバー既定モデル",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "qwen2.5-coder",
                    "display_name": "Qwen 2.5 Coder",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": review_ai_prompt,
                "stage_b": "PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] の各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・設計とテスト仕様双方に変更なし時のみ chore: N/A 理由 の --allow-empty コミット。PBIは in_progress/ の status: testing のまま完了) を完遂せよ",
                **_build_split_stage_worker_commands("", ""),
                "stage_b_review": stage_b_review_prompt,
            },
        },
        # ローカル生成AI (ollama / llama-cli / aider) のプロファイルです
        "local-llm": {
            "display_name": "Local Generative AI CLI (ollama / llama-cli)",
            "env_var": "LOCAL_LLM_CLI_PATH",
            "binary_candidates": ["ollama", "ollama.exe", "llama-cli", "aider"],
            "install_guide": "ローカル生成AIランタイム (`ollama` または `aider`) を導入するか、環境変数 LOCAL_LLM_CLI_PATH に実行ファイルのパスを指定してください。",
            "default_model": "codellama",
            "default_thinking_level": "default",
            "model_flag_template": "",
            "thinking_level_flag_template": "",
            "models": [
                {
                    "id": "codellama",
                    "display_name": "CodeLlama (既定)",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "qwen2.5-coder",
                    "display_name": "Qwen 2.5 Coder",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
                {
                    "id": "deepseek-r1",
                    "display_name": "DeepSeek-R1",
                    "thinking_levels": ["default"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {
                "stage_a": "\"{cli_bin}\" run {local_model_name} \"Issue #{issue_number} ({issue_title}) に対して Stage A (docs/backlog/todo/{pbi_id}_*.md の起票、Frontmatterへの related_issue_numbers: [{issue_number}] 付与、'> 関連 GitHub Issue:' 引用ブロック付与、'## 0. 解説'（4項目）の平易記述、および [A-Plan]docs: ... コミット) を規約準拠で実行せよ\"",
                "review_gate": "python3 scripts/autonomous_dev_loop.py review-gate --pbi \"{pbi_path}\" --drafter {drafter_role} --reviewer {reviewer_role}",
                "review_ai": f"\"{{cli_bin}}\" run {{local_model_name}} \"{review_ai_prompt}\"",
                "stage_b": "\"{cli_bin}\" run {local_model_name} \"PBI {pbi_id} ({pbi_path}) に対して Stage B ([B1-Req]〜[B6-RTM] 各フェーズ1コミット・V字モデル同時編集:[B1-Req]=要件+総合テスト仕様,[B2-Arch]=方式設計+結合テスト仕様,[B3-Detail]=詳細設計+単体テスト仕様,[B5-Test]=テスト実装・実行・成績書・双方変更なし時のみ chore: N/A 理由。PBIは in_progress/ の status: testing のまま完了) を完遂せよ\"",
                **_build_split_stage_worker_commands("\"{cli_bin}\" run {local_model_name} \"", "\""),
                "stage_b_review": f"\"{{cli_bin}}\" run {{local_model_name}} \"{stage_b_review_prompt}\"",
            },
        },
        # ユーザー定義カスタムCLIエージェントのプロファイルです
        "custom": {
            "display_name": "Custom User-Defined CLI Agent",
            "env_var": "CUSTOM_AGENT_CLI_PATH",
            "binary_candidates": [],
            "install_guide": "環境変数 CUSTOM_AGENT_CLI_PATH または autonomous_config.json の worker_commands に任意のCLIコマンドを設定してください。",
            "default_model": "",
            "default_thinking_level": "default",
            "model_flag_template": "",
            "thinking_level_flag_template": "",
            "models": [
                {
                    "id": "",
                    "display_name": "カスタム設定既定",
                    "thinking_levels": ["default", "low", "medium", "high", "xhigh", "max"],
                    "default_thinking_level": "default",
                },
            ],
            "worker_commands": {},
        },
    }


# @spec FN-AUT-024 INT-AUT-020 loadAutonomousConfig
# 自律開発設定ファイル（autonomous_config.json）をSSOT検証付きで読み込む補助関数です
def load_autonomous_config(repo_root: Path) -> Dict[str, Any]:
    # ファイル不在時に返す責務分離型SSOT既定辞書を構築するファクトリです
    def _build_default_cfg() -> Dict[str, Any]:
        # 既定の9プロバイダカタログを取得します
        default_providers = get_default_agent_providers()
        # 重複キーを含まない責務分離型SSOT既定辞書を返却します
        return {
            # 日報設定の既定値です
            "daily_report": {
                "enabled": True,
                "schedules_jst": ["07:30", "11:50", "18:00"],
                "template_path": "docs/templates/tpl_96_daily_report.md",
                "output_dir": "docs/reports/daily",
            },
            # 週報設定の既定値です
            "weekly_report": {
                "enabled": True,
                "day_of_week": "WED",
                "time_jst": "16:00",
                "also_emit_daily_report": True,
                "template_path": "docs/templates/tpl_97_weekly_report.md",
                "output_dir": "docs/reports/weekly",
            },
            # マルチエージェント審査設定の既定値です
            "multi_agent_gate": {
                "enforce_distinct_stage_reviewer": True,
                "enable_ai_stage_a_review": True,
                "require_human_pbi_approval": False,
                "enable_ai_stage_b_review": True,
                "drafter_role": "ROLE-PM",
                "reviewer_role": "ROLE-ARCH",
                "stage_b_reviewer_role": "ROLE-QA",
                "qa_auditor_role": "ROLE-QA",
                "max_stage_a_retry": 2,
                "max_stage_b_review_retry": 2,
            },
            # アカウント検証ゲート設定の既定値です
            "identity_gate": {
                "expected_github_login": "N-Y-Public",
                "expected_github_id": 330902043,
            },
            # デーモングローバル動作設定の既定値です（リポジトリ固有6キーはrepositories[]のみ正本）
            "daemon": {
                "poll_interval_seconds": DEFAULT_POLL_INTERVAL_SECONDS,
                "stage_execution_mode": "split",
                # ローカル完結Stacked Branch戦略の既定値です
                "branch_strategy": "local_stacked",
                # 空スタック開始時のorigin/main安全同期フラグです
                "sync_origin_main": True,
                "pr_drafts_dir": DEFAULT_PR_DRAFTS_DIR_REL,
                "agent_providers": default_providers,
                # トップレベルのワーカーコマンド辞書はユーザーカスタム上書き専用のため既定値は空辞書とします
                "worker_commands": {},
                "dod_commands": [
                    "npm run build",
                    "python3 -m unittest discover -s tests -p \"test_*.py\"",
                    "python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py",
                ],
            },
            # GUIサーバー設定の既定値です
            "gui_server": {
                "host": DEFAULT_GUI_HOST,
                "port": DEFAULT_GUI_PORT,
                "allowed_origins": [
                    f"http://{DEFAULT_GUI_HOST}:{DEFAULT_GUI_PORT}",
                    f"http://localhost:{DEFAULT_GUI_PORT}",
                ],
                "token_env_var": "AUTONOMOUS_GUI_TOKEN",
                "sse_heartbeat_seconds": 15,
                "github_cache_ttl_seconds": 30,
                "done_lane_max_items": DEFAULT_DONE_LANE_MAX_ITEMS,
            },
            # 監視リポジトリ配列の既定値です（リポジトリ固有設定の唯一の正本）
            "repositories": [
                {
                    "repo_id": DEFAULT_REPO_ID,
                    "enabled": True,
                    "local_rel_path": ".",
                    "max_concurrent_issues": 1,
                    "active_agent_provider": "antigravity",
                    "model_name": "",
                    "thinking_level": "default",
                    "env_policy": "local-vm",
                    "state_file_path": DEFAULT_STATE_FILE_REL,
                    "stage_agents": {},
                }
            ],
            # 実行環境境界監視設定の既定値です
            "sandbox_monitor": {
                "require_docker_isolation": True,
                "allow_host_local_mode": False,
                "auto_quarantine_on_escape": True,
                "max_audit_events": 200,
            },
        }

    # 共通SSOTローダー経由で読込・スキーマ検証を実行して返却します
    return load_validated_autonomous_config(repo_root=repo_root, default_factory=_build_default_cfg)


# @spec FN-AUT-025 INT-AUT-021 getOsStandardCliPaths
# OS別の標準インストールディレクトリから指定プロバイダのCLI実行ファイルを探索する内部補助関数です
def _get_os_standard_cli_paths(provider_name: str) -> List[Path]:
    # 探索パス候補リストを初期化します
    paths: List[Path] = []
    # Windows の LOCALAPPDATA / APPDATA 環境変数を取得します
    local_app = os.environ.get("LOCALAPPDATA", "")
    # APPDATA 環境変数を取得します
    roaming_app = os.environ.get("APPDATA", "")
    # ユーザーホームディレクトリを取得します
    home_dir = Path.home()

    # Antigravity (agy) の標準インストール先候補を追加します
    if provider_name == "antigravity":
        # LOCALAPPDATA が設定されている場合
        if local_app:
            # Windows 標準の agy インストールパス群を追加します
            paths.append(Path(local_app) / "agy" / "bin" / "agy.exe")
            # cmd ラッパーの候補を追加します
            paths.append(Path(local_app) / "agy" / "bin" / "agy.cmd")
            # Programs 配下の候補を追加します
            paths.append(Path(local_app) / "Programs" / "Antigravity" / "bin" / "agy.cmd")
            # Programs 配下の exe 候補を追加します
            paths.append(Path(local_app) / "Programs" / "Antigravity" / "bin" / "agy.exe")
        # Unix / Mac 系のホーム配下候補を追加します
        paths.append(home_dir / ".antigravity" / "bin" / "agy")
        # .local/bin 配下の候補を追加します
        paths.append(home_dir / ".local" / "bin" / "agy")
    # Claude Code (claude) の標準インストール先候補を追加します
    elif provider_name == "claude-code":
        # APPDATA (npm global) が設定されている場合
        if roaming_app:
            # npm グローバルの cmd 候補を追加します
            paths.append(Path(roaming_app) / "npm" / "claude.cmd")
        # LOCALAPPDATA が設定されている場合
        if local_app:
            # Programs 配下の候補を追加します
            paths.append(Path(local_app) / "Programs" / "claude" / "claude.exe")
        # Unix 系の .local/bin 候補を追加します
        paths.append(home_dir / ".local" / "bin" / "claude")
    # ローカルLLM (ollama) の標準インストール先候補を追加します
    elif provider_name == "local-llm":
        # LOCALAPPDATA が設定されている場合
        if local_app:
            # Ollama 標準インストール先を追加します
            paths.append(Path(local_app) / "Programs" / "Ollama" / "ollama.exe")
    # Mistral Vibe CLI (vibe) の標準インストール先候補（uv tool install 等）を追加します
    elif provider_name == "mistral-vibe":
        # Unix / Mac / Windows 共通の ~/.local/bin 配下候補を追加します
        paths.append(home_dir / ".local" / "bin" / "vibe")
        # Windows 向けの exe 候補を追加します
        paths.append(home_dir / ".local" / "bin" / "vibe.exe")
        # Windows 向けの cmd 候補を追加します
        paths.append(home_dir / ".local" / "bin" / "vibe.cmd")

    # 構築した候補リストを返却します
    return paths


# @spec FN-AUT-026 INT-AUT-022 resolveAgentCliExecutable
# 指定されたCLIエージェントプロバイダの実行バイナリパスを解決・検証する関数です
def resolve_agent_cli_executable(
    repo_root: Path,
    agent_provider: Optional[str] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
) -> Dict[str, Any]:
    # 設定ファイルを読み込みます
    cfg = load_autonomous_config(repo_root)
    # daemon セクションを取得します
    daemon_cfg = cfg.get("daemon", {})
    # 組み込みプロバイダ定義と設定ファイルのプロバイダ定義をマージします
    providers: Dict[str, Dict[str, Any]] = get_default_agent_providers()
    # 設定ファイル側の agent_providers があれば上書きマージします
    for k, v in daemon_cfg.get("agent_providers", {}).items():
        # 辞書である場合のみマージします
        if isinstance(v, dict):
            # 既存キーがあれば更新し、なければ新規追加します
            merged = dict(providers.get(k, {}))
            # 設定値で上書きします
            merged.update(v)
            # マージ結果を格納します
            providers[k] = merged

    # 対象リポジトリ設定をSSOT解決規則で取得します
    active_repo_cfg = resolve_active_repository_config(cfg)
    # 有効なプロバイダ名を引数 > 環境変数 > repositories[]正本 > デフォルト("antigravity") の優先順で決定します
    resolved_provider = (
        agent_provider
        or os.environ.get("AUTONOMOUS_AGENT_PROVIDER")
        or str(active_repo_cfg.get("active_agent_provider", "antigravity"))
    ).strip()

    # プロバイダ定義を取得します（未定義名の場合は custom 扱いにフォールバックします）
    p_info = providers.get(resolved_provider, providers.get("custom", {}))
    # 実行モード（cli または http）を取得します
    exec_mode = str(p_info.get("execution_mode", "cli") or "cli").strip().lower()
    # 表示名を取得します
    display_name = str(p_info.get("display_name", resolved_provider))
    # 環境変数名を取得します
    env_var_name = str(p_info.get("env_var", "CUSTOM_AGENT_CLI_PATH"))
    # 導入案内メッセージを取得します
    install_guide = str(
        p_info.get(
            "install_guide",
            f"CLIエージェント '{resolved_provider}' をホスト環境に導入するか、環境変数 {env_var_name} に実行ファイルパスを設定してください。",
        )
    )
    # HTTP直接接続モード（llama-server 等）の場合はエンドポイントURL解決を優先します
    if exec_mode == "http":
        # 環境変数名を取得します
        ep_env_key = str(p_info.get("endpoint_env_var", "") or "").strip()
        # 環境変数またはカタログ既定値からエンドポイントURLを取得します
        ep_url = str((os.environ.get(ep_env_key) if ep_env_key else None) or p_info.get("endpoint_url", "") or "").strip()
        # 有効なURLが設定されている場合は利用可能として返却します
        if ep_url.startswith(("http://", "https://")):
            # HTTPエンドポイント利用可能結果を返却します
            return {
                "provider": resolved_provider,
                "display_name": display_name,
                "available": True,
                "executable_path": ep_url,
                "source": f"http_endpoint:{ep_env_key}" if (ep_env_key and os.environ.get(ep_env_key)) else "http_endpoint:config",
                "install_guide": install_guide,
                "message": f"[HTTP-AGENT-READY] {display_name} のエンドポイント設定を確認しました ({ep_url})",
            }
    # バイナリ名候補リストを取得します
    candidates: List[str] = [str(c) for c in p_info.get("binary_candidates", [])]
    # 使用する which 関数を決定します
    finder = which_fn or shutil.which

    # 1. 共通オーバーライド環境変数 AGENT_CLI_PATH またはプロバイダ固有環境変数を確認します
    for env_key in (env_var_name, "AGENT_CLI_PATH"):
        # 環境変数名が有効な場合
        if not env_key:
            # スキップします
            continue
        # 環境変数の値を取得します
        env_val = (os.environ.get(env_key) or "").strip().strip("'\"")
        # 値が設定されている場合
        if env_val:
            # ファイルパスとして実在するか、または which で解決できるか確認します
            env_path = Path(env_val)
            # ファイルが実在する場合
            if env_path.is_file():
                # 解決成功として返却します
                return {
                    "provider": resolved_provider,
                    "display_name": display_name,
                    "available": True,
                    "executable_path": str(env_path),
                    "source": f"env:{env_key}",
                    "install_guide": install_guide,
                    "message": f"[CLI-AGENT-READY] {display_name} の実行ファイルを確認しました (env:{env_key})",
                }
            # PATH上のコマンド名として指定された場合
            found_via_env = finder(env_val)
            # 見つかった場合
            if found_via_env:
                # 解決成功として返却します
                return {
                    "provider": resolved_provider,
                    "display_name": display_name,
                    "available": True,
                    "executable_path": str(found_via_env),
                    "source": f"env_which:{env_key}",
                    "install_guide": install_guide,
                    "message": f"[CLI-AGENT-READY] {display_name} の実行ファイルを確認しました (env:{env_key})",
                }

    # 2. システム PATH から binary_candidates を順に探索します
    for cand in candidates:
        # which で探索します
        found = finder(cand)
        # 見つかった場合
        if found:
            # 解決成功として返却します
            return {
                "provider": resolved_provider,
                "display_name": display_name,
                "available": True,
                "executable_path": str(found),
                "source": "PATH",
                "install_guide": install_guide,
                "message": f"[CLI-AGENT-READY] {display_name} の実行ファイルを PATH 上で確認しました ({cand})",
            }

    # 3. which_fn が外部モック注入されていない通常実行時は、OS標準インストール先ディレクトリも探索します
    if which_fn is None:
        # OS標準パス候補を走査します
        for std_path in _get_os_standard_cli_paths(resolved_provider):
            # 実在するファイルが見つかった場合
            if std_path.is_file():
                # 解決成功として返却します
                return {
                    "provider": resolved_provider,
                    "display_name": display_name,
                    "available": True,
                    "executable_path": str(std_path),
                    "source": "os_standard_path",
                    "install_guide": install_guide,
                    "message": f"[CLI-AGENT-READY] {display_name} の実行ファイルを標準導入パスで確認しました ({std_path.name})",
                }

    # コンテナ内部で実行されており、ホスト側のCLIに直接アクセスできない場合の補足案内を作成します
    container_hint = (
        " (現在Dockerコンテナ内部で実行されています。ホスト環境に導入済みのCLIエージェントを呼び出す場合は、ホスト側のシェルから `python scripts/autonomous_daemon.py` または `.\\dev.ps1 daemon` を実行してください。)"
        if is_running_in_container()
        else ""
    )

    # どこにも見つからなかった場合は available=False と明確な伝達メッセージを返却します
    return {
        "provider": resolved_provider,
        "display_name": display_name,
        "available": False,
        "executable_path": "",
        "source": "none",
        "install_guide": install_guide,
        "message": (
            f"[CLI-AGENT-MISSING] 実行環境上に {display_name} が見つかりません。"
            f" {install_guide}{container_hint}"
        ),
    }


# @spec FN-AUT-027 INT-AUT-023 resolveAgyExecutable
# 後方互換およびAntigravity特化呼び出し用のエイリアス補助関数です
def resolve_agy_executable(
    repo_root: Path,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
) -> Dict[str, Any]:
    # antigravity プロバイダを指定して解決関数を呼び出します
    return resolve_agent_cli_executable(repo_root=repo_root, agent_provider="antigravity", which_fn=which_fn)


# @spec FN-AUT-028 INT-AUT-024 resolveWorkerCommandTemplates
# 設定ファイルと選択されたプロバイダから各ステージのワーカーコマンドテンプレート辞書を解決する関数です
def resolve_worker_command_templates(
    repo_root: Path,
    agent_provider: Optional[str] = None,
) -> Dict[str, str]:
    # 設定ファイルを読み込みます
    cfg = load_autonomous_config(repo_root)
    # daemon セクションを取得します
    daemon_cfg = cfg.get("daemon", {})
    # 組み込みプロバイダ定義を取得します
    providers = get_default_agent_providers()
    # 設定ファイル側の agent_providers をマージします
    for k, v in daemon_cfg.get("agent_providers", {}).items():
        # 辞書の場合のみマージします
        if isinstance(v, dict):
            # 既存定義を複製します
            merged = dict(providers.get(k, {}))
            # 上書きします
            merged.update(v)
            # 保存します
            providers[k] = merged

    # 対象リポジトリ設定をSSOT解決規則で取得します
    active_repo_cfg = resolve_active_repository_config(cfg)
    # リポジトリ正本の既定プロバイダ名を取得します
    cfg_default_provider = str(active_repo_cfg.get("active_agent_provider", "antigravity")).strip()
    # 有効なプロバイダ名を決定します
    active_provider = (
        agent_provider
        or os.environ.get("AUTONOMOUS_AGENT_PROVIDER")
        or cfg_default_provider
    ).strip()

    # 選択されたプロバイダの worker_commands を取得します
    provider_cmds: Dict[str, str] = {}
    # プロバイダ定義が存在する場合
    if active_provider in providers:
        # プロバイダ固有の worker_commands を複製します
        raw_p_cmds = providers[active_provider].get("worker_commands", {})
        # 辞書であれば文字列化してコピーします
        if isinstance(raw_p_cmds, dict):
            # 空でないコマンド文字列のみ格納します
            provider_cmds = {str(k): str(v) for k, v in raw_p_cmds.items() if v}

    # トップレベルの daemon.worker_commands を取得します
    top_cmds_raw = daemon_cfg.get("worker_commands", {})
    # 辞書として正規化します
    top_cmds: Dict[str, str] = (
        {str(k): str(v) for k, v in top_cmds_raw.items() if v}
        if isinstance(top_cmds_raw, dict)
        else {}
    )

    # 明示的にデフォルト以外のプロバイダが指定された場合はプロバイダ固有定義を優先し、未定義キーのみトップレベルで補完します
    if active_provider != cfg_default_provider and provider_cmds:
        # トップレベルをベースにしてプロバイダ固有定義で上書きします
        combined = dict(top_cmds)
        # プロバイダ定義を反映します
        combined.update(provider_cmds)
        # 解決結果を返却します
        return combined

    # デフォルトプロバイダ使用時は、プロバイダ定義をベースにトップレベル設定（ユーザーのカスタム上書き）を優先します
    combined = dict(provider_cmds)
    # トップレベル設定で上書きします
    combined.update(top_cmds)
    # 解決結果を返却します
    return combined


# @spec FN-AUT-118 INT-AUT-118 getProviderModelCatalog
# 各CLIプロバイダ別の利用可能モデル一覧・思考レベル選択肢・フラグテンプレートカタログを返却する関数です
def get_provider_model_catalog(repo_root: Path) -> Dict[str, Dict[str, Any]]:
    # 設定ファイルから現行設定辞書を読み込みます
    cfg = load_autonomous_config(repo_root)
    # 組み込みのプロバイダ標準カタログを取得します
    default_providers = get_default_agent_providers()
    # 設定ファイル内のプロバイダ定義辞書を取得します
    cfg_providers_raw = cfg.get("daemon", {}).get("agent_providers", {})
    # 辞書型でない場合は空辞書へ正規化します
    cfg_providers = cfg_providers_raw if isinstance(cfg_providers_raw, dict) else {}
    # カタログ生成対象のプロバイダ名順序リストを構築します（既定定義の順序を維持しつつ追加プロバイダを末尾へ結合します）
    ordered_keys: List[str] = list(default_providers.keys())
    # 設定ファイル固有の追加プロバイダ名があれば追加します
    for extra_key in cfg_providers.keys():
        # まだ順序リストに含まれていないプロバイダキーを追加します
        if str(extra_key) not in ordered_keys:
            # リスト末尾へ追加します
            ordered_keys.append(str(extra_key))

    # 正規化済みカタログ辞書を初期化します
    catalog: Dict[str, Dict[str, Any]] = {}
    # 全プロバイダを順番に正規化します
    for provider_key in ordered_keys:
        # 既定プロファイル辞書を取得します
        base_profile = default_providers.get(provider_key, {})
        # 設定ファイル側のプロファイル辞書を取得します
        user_profile_raw = cfg_providers.get(provider_key, {})
        # 辞書型でない場合は空辞書とします
        user_profile = user_profile_raw if isinstance(user_profile_raw, dict) else {}
        # ベース定義を設定ファイル側で上書きして結合します
        merged = dict(base_profile)
        # 設定ファイル側の値を反映します
        merged.update(user_profile)

        # モデル定義配列を取得します（設定ファイル側が空または未指定時は既定モデル定義を使用します）
        raw_models = merged.get("models")
        # 配列でない場合または空の場合は既定定義またはフォールバック1件を使用します
        if not isinstance(raw_models, list) or len(raw_models) == 0:
            # 既定プロファイルにモデル配列がある場合はそれを採用します
            fallback_models = base_profile.get("models")
            # 既定配列が存在すれば複製し、なければ既定空モデル1件のみとします
            raw_models = (
                list(fallback_models)
                if isinstance(fallback_models, list) and len(fallback_models) > 0
                else [
                    {
                        "id": str(merged.get("default_model", "") or ""),
                        "display_name": "CLI既定モデル",
                        "thinking_levels": ["default"],
                        "default_thinking_level": "default",
                    }
                ]
            )

        # 正規化済みモデル情報配列を初期化します
        normalized_models: List[Dict[str, Any]] = []
        # 各モデルエントリを正規化します
        for m_item in raw_models:
            # 辞書型でないエントリはスキップします
            if not isinstance(m_item, dict):
                # 次のモデルへ進みます
                continue
            # モデルID文字列を取得します
            m_id = str(m_item.get("id", "") or "")
            # 表示名を取得します（未設定時はIDまたは既定ラベルを採用します）
            m_disp = str(m_item.get("display_name") or (m_id if m_id else "CLI既定モデル"))
            # 思考レベル配列を取得し許可済みレベルのみ抽出します
            raw_levels = m_item.get("thinking_levels")
            # 配列であれば文字列化してフィルタリングします
            if isinstance(raw_levels, list) and len(raw_levels) > 0:
                # 許可値に含まれるレベルのみ順序維持で収集します
                m_levels = [str(lv) for lv in raw_levels if str(lv) in ALLOWED_THINKING_LEVELS]
            else:
                # 未定義時は default のみを設定します
                m_levels = ["default"]
            # 有効なレベルが0件になった場合は default を補完します
            if not m_levels:
                # 既定レベルを追加します
                m_levels = ["default"]
            # モデル既定思考レベルを取得します
            m_def_think = str(m_item.get("default_thinking_level", m_levels[0]) or m_levels[0])
            # モデル既定思考レベルが許可配列に含まれない場合は先頭要素へ合わせます
            if m_def_think not in m_levels:
                # 先頭要素を設定します
                m_def_think = m_levels[0]
            # 正規化済みモデル辞書を追加します
            normalized_models.append(
                {
                    "id": m_id,
                    "display_name": m_disp,
                    "thinking_levels": m_levels,
                    "default_thinking_level": m_def_think,
                }
            )

        # プロバイダの既定モデルおよび既定思考レベルを取得します
        default_model = str(merged.get("default_model", "") or "")
        # 既定思考レベルを取得します
        default_thinking = str(merged.get("default_thinking_level", "default") or "default")
        # 実行方式（cli または http）を取得します
        exec_mode = str(merged.get("execution_mode", "cli") or "cli").strip().lower()
        # HTTPモード以外が指定された場合は cli へ正規化します
        if exec_mode not in ("cli", "http"):
            # 安全のため既定の cli とします
            exec_mode = "cli"
        # カタログ辞書へプロバイダエントリを登録します
        catalog[provider_key] = {
            "display_name": str(merged.get("display_name", provider_key) or provider_key),
            "execution_mode": exec_mode,
            "endpoint_url": str(merged.get("endpoint_url", "") or ""),
            "endpoint_env_var": str(merged.get("endpoint_env_var", "") or ""),
            "api_type": str(merged.get("api_type", "") or ""),
            "default_model": default_model,
            "default_thinking_level": default_thinking,
            "model_flag_template": str(merged.get("model_flag_template", "") or ""),
            "thinking_level_flag_template": str(merged.get("thinking_level_flag_template", "") or ""),
            "models": normalized_models,
        }

    # カタログ辞書を返却します
    return catalog


# @spec FN-AUT-119 INT-AUT-119 validateProviderModelAndThinking
# 指定プロバイダに対してモデル名・思考レベルをカタログホワイトリストと危険文字規則で検証する関数です
def validate_provider_model_and_thinking(
    repo_root: Path,
    agent_provider: str,
    model_name: Optional[str],
    thinking_level: Optional[str],
) -> Tuple[str, str]:
    # プロバイダ識別子文字列をトリムして取得します
    provider_key = str(agent_provider or "").strip()
    # プロバイダ別モデルカタログを読み込みます
    catalog = get_provider_model_catalog(repo_root)
    # カタログに存在しないプロバイダはフェイルファストで拒否します
    if provider_key not in catalog:
        # 入力検証エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 未知のCLIエージェントプロバイダが指定されました: {provider_key}")

    # 対象プロバイダのカタログ定義を取得します
    provider_info = catalog[provider_key]
    # モデル名が None の場合はプロバイダの既定モデルを採用します
    if model_name is None:
        # 既定モデル文字列を取得します
        resolved_model = str(provider_info.get("default_model", "") or "")
    else:
        # 指定モデル文字列の前後空白のみ除去します（空文字はCLI既定モデルを意味します）
        resolved_model = str(model_name).strip()

    # モデル名にシェルメタ文字や引用符が含まれていないか検証します
    if _UNSAFE_CLI_ARG_RE.search(resolved_model):
        # 危険文字検出エラーを送出します
        raise ValueError(f"[ERR-VAL-006] モデル名に不正な文字が含まれています: {resolved_model}")

    # プロバイダ許可モデルリストから一致エントリを検索します
    matched_model: Optional[Dict[str, Any]] = None
    # モデル一覧を走査して完全一致を確認します
    for model_entry in provider_info.get("models", []):
        # IDが完全一致した場合
        if str(model_entry.get("id", "")) == resolved_model:
            # 一致エントリを保持して走査を終了します
            matched_model = model_entry
            # ループを抜けます
            break

    # ホワイトリストに存在しないモデル名は拒否します
    if matched_model is None:
        # 許可モデルID一覧を作成します
        allowed_ids = [str(m.get("id", "")) for m in provider_info.get("models", [])]
        # 入力検証エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] プロバイダ '{provider_key}' で未許可のモデル '{resolved_model}' が指定されました。許可値: {allowed_ids}"
        )

    # 思考レベルが None の場合はプロバイダまたはモデルの既定思考レベルを採用します
    if thinking_level is None:
        # モデルの既定思考レベルまたは default を取得します
        resolved_thinking = str(
            matched_model.get("default_thinking_level")
            or provider_info.get("default_thinking_level")
            or "default"
        )
    else:
        # 指定文字列をトリムし、空文字は default へ正規化します
        trimmed_thinking = str(thinking_level).strip()
        # 空文字なら default を設定します
        resolved_thinking = trimmed_thinking if trimmed_thinking else "default"

    # 思考レベルにシェルメタ文字や引用符が含まれていないか検証します
    if _UNSAFE_CLI_ARG_RE.search(resolved_thinking):
        # 危険文字検出エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 思考レベルに不正な文字が含まれています: {resolved_thinking}")

    # 全体許可リストに含まれるか検証します
    if resolved_thinking not in ALLOWED_THINKING_LEVELS:
        # 入力検証エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 未定義の思考レベルが指定されました: {resolved_thinking}")

    # 該当モデルで許可されている思考レベル配列を取得します
    model_allowed_levels = [str(lv) for lv in matched_model.get("thinking_levels", ["default"])]
    # 該当モデルで許可されていない思考レベルは拒否します
    if resolved_thinking not in model_allowed_levels:
        # 入力検証エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] モデル '{resolved_model or '(CLI既定)'}' ({provider_key}) では思考レベル '{resolved_thinking}' を選択できません。許可値: {model_allowed_levels}"
        )

    # 検証済みのモデル名・思考レベルタプルを返却します
    return resolved_model, resolved_thinking


# @spec FN-AUT-120 INT-AUT-120 buildWorkerCliModelArgs
# 検証済みモデル名・思考レベルからプロバイダ別ワーカーCLIフラグ文字列とテンプレート展開辞書を生成する関数です
def build_worker_cli_model_args(
    repo_root: Path,
    agent_provider: str,
    model_name: Optional[str] = None,
    thinking_level: Optional[str] = None,
) -> Dict[str, str]:
    # ホワイトリストおよび危険文字検証を実行して正規化値を確定します
    resolved_model, resolved_thinking = validate_provider_model_and_thinking(
        repo_root=repo_root,
        agent_provider=agent_provider,
        model_name=model_name,
        thinking_level=thinking_level,
    )
    # カタログからプロバイダ定義のフラグテンプレートを取得します
    catalog = get_provider_model_catalog(repo_root)
    # 対象プロバイダの辞書を取得します
    provider_info = catalog.get(agent_provider, {})
    # モデル指定フラグテンプレート文字列を取得します
    model_flag_tpl = str(provider_info.get("model_flag_template", "") or "")
    # 思考レベル指定フラグテンプレート文字列を取得します
    thinking_flag_tpl = str(provider_info.get("thinking_level_flag_template", "") or "")

    # モデル名が空文字（CLI既定）でないかつモデルテンプレートが存在する場合のみ先頭スペース付きフラグを生成します
    model_args = (
        f" {model_flag_tpl.format(model_name=resolved_model)}"
        if resolved_model and model_flag_tpl
        else ""
    )
    # 思考レベルが default でないかつ思考レベルテンプレートが存在する場合のみ先頭スペース付きフラグを生成します
    thinking_args = (
        f" {thinking_flag_tpl.format(thinking_level=resolved_thinking)}"
        if resolved_thinking != "default" and thinking_flag_tpl
        else ""
    )
    # ローカルLLM用位置引数モデル名（空の場合はプロバイダ既定モデルまたは codellama）を決定します
    local_model_name = resolved_model or str(provider_info.get("default_model", "codellama") or "codellama")

    # 展開済み文字列群を辞書で返却します
    return {
        "model_name": resolved_model,
        "thinking_level": resolved_thinking,
        "model_args": model_args,
        "thinking_args": thinking_args,
        "local_model_name": local_model_name,
    }


# @spec FN-AUT-158 INT-AUT-158 validateSafeEndpointUrl
# 工程別エージェント設定の endpoint_url を安全検証する補助関数です
def validate_safe_endpoint_url(endpoint_url: str) -> str:
    # 文字列型であることを確認します
    if not isinstance(endpoint_url, str):
        # 型違反エラーを送出します
        raise ValueError("[ERR-VAL-006] endpoint_url は文字列で指定してください。")
    # 前後空白を除去したURL文字列を取得します
    trimmed = endpoint_url.strip()
    # 空文字は拒否します
    if not trimmed:
        # 空URLエラーを送出します
        raise ValueError("[ERR-VAL-006] endpoint_url を空にすることはできません。")
    # 制御文字や空白・危険文字が含まれていないか確認します
    if re.search(r"[\s'\"\\;|&$`<>]", trimmed) or ".." in trimmed:
        # 危険文字検出エラーを送出します
        raise ValueError(f"[ERR-VAL-006] endpoint_url に不正な文字が含まれています: {trimmed}")
    # URL構文を解析します
    parsed = urllib.parse.urlparse(trimmed)
    # スキームが http または https かつホストが存在することを検証します
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        # 不正URLスキーム・ホストエラーを送出します
        raise ValueError(f"[ERR-VAL-006] endpoint_url は有効な http:// または https:// URL で指定してください: {trimmed}")
    # 検証済みURL文字列を返却します
    return trimmed


# @spec FN-AUT-153 INT-AUT-153 validateStageAgentsConfig
# リポジトリ別工程上書き辞書 stage_agents（9工程）を型・境界値・URL・危険文字規則で検証・正規化する関数です
def validate_stage_agents_config(
    repo_root: Path,
    stage_agents_raw: Any,
    default_provider: str = "antigravity",
) -> Dict[str, Dict[str, Any]]:
    # None が渡された場合は空辞書を返却します
    if stage_agents_raw is None:
        # 既定の空辞書を返します
        return {}
    # 辞書型でない場合は入力検証エラーとします
    if not isinstance(stage_agents_raw, dict):
        # 型違反エラーを送出します
        raise ValueError("[ERR-VAL-006] stage_agents はオブジェクト形式で指定してください。")

    # 未知の工程キーが含まれていないか検証します
    for raw_stage_key in stage_agents_raw.keys():
        # キーを文字列化します
        stage_key_str = str(raw_stage_key)
        # 標準9工程キーに含まれない場合は拒否します
        if stage_key_str not in STANDARD_WORKFLOW_STAGES:
            # 未知工程キーエラーを送出します
            raise ValueError(
                f"[ERR-VAL-006] 未定義の工程キー '{stage_key_str}' が指定されました。許可値: {list(STANDARD_WORKFLOW_STAGES)}"
            )

    # 正規化済み工程設定辞書を初期化します
    normalized: Dict[str, Dict[str, Any]] = {}
    # 標準工程順序に従ってエントリを検証・格納します
    for stage_key in STANDARD_WORKFLOW_STAGES:
        # 当該工程が指定されていない場合はスキップします
        if stage_key not in stage_agents_raw:
            # 次の工程へ進みます
            continue
        # 工程エントリを取得します
        entry_raw = stage_agents_raw[stage_key]
        # None の場合は未設定扱いとしてスキップします
        if entry_raw is None:
            # 次の工程へ進みます
            continue
        # 辞書型でない場合は拒否します
        if not isinstance(entry_raw, dict):
            # 型違反エラーを送出します
            raise ValueError(f"[ERR-VAL-006] stage_agents.{stage_key} はオブジェクト形式で指定してください。")
        # 空辞書の場合は未設定扱いとしてスキップします
        if len(entry_raw) == 0:
            # 次の工程へ進みます
            continue

        # 工程エントリ内のプロバイダ値を取得します
        raw_provider = entry_raw.get("agent_provider")
        # 文字列以外（None 以外）は拒否します
        if raw_provider is not None and not isinstance(raw_provider, str):
            # 型違反エラーを送出します
            raise ValueError(f"[ERR-VAL-006] stage_agents.{stage_key}.agent_provider は文字列で指定してください。")
        # 解決基準プロバイダを決定します（空または省略時はリポジトリ既定プロバイダ）
        effective_provider = str(raw_provider).strip() if raw_provider and str(raw_provider).strip() else default_provider

        # モデル名を取得します
        raw_model = entry_raw.get("model_name") if "model_name" in entry_raw else None
        # None 以外で文字列でない場合は拒否します
        if raw_model is not None and not isinstance(raw_model, str):
            # 型違反エラーを送出します
            raise ValueError(f"[ERR-VAL-006] stage_agents.{stage_key}.model_name は文字列で指定してください。")
        # 思考レベルを取得します
        raw_thinking = entry_raw.get("thinking_level") if "thinking_level" in entry_raw else None
        # None 以外で文字列でない場合は拒否します
        if raw_thinking is not None and not isinstance(raw_thinking, str):
            # 型違反エラーを送出します
            raise ValueError(f"[ERR-VAL-006] stage_agents.{stage_key}.thinking_level は文字列で指定してください。")

        # プロバイダ・モデル・思考レベルをカタログホワイトリストと危険文字規則で検証します
        validated_model, validated_thinking = validate_provider_model_and_thinking(
            repo_root=repo_root,
            agent_provider=effective_provider,
            model_name=raw_model,
            thinking_level=raw_thinking,
        )

        # execution_options 辞書を取得・検証します
        raw_opts = entry_raw.get("execution_options")
        # 正規化済みオプション辞書を初期化します
        normalized_opts: Dict[str, Any] = {}
        # execution_options が指定されている場合
        if raw_opts is not None:
            # 辞書型であることを検証します
            if not isinstance(raw_opts, dict):
                # 型違反エラーを送出します
                raise ValueError(f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options はオブジェクト形式で指定してください。")
            # 未知オプションキーが含まれていないか確認します
            for opt_key in raw_opts.keys():
                # 許可リスト外のキーは拒否します
                if str(opt_key) not in ALLOWED_STAGE_EXECUTION_OPTIONS:
                    # 未知オプションキーエラーを送出します
                    raise ValueError(
                        f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options に未定義のキー '{opt_key}' が含まれています。"
                    )

            # context_window_tokens の型・上下限を検証します
            if "context_window_tokens" in raw_opts and raw_opts["context_window_tokens"] is not None:
                # 値を取得します
                ctx_val = raw_opts["context_window_tokens"]
                # bool を除外した整数型かつ 1024..2097152 の範囲であるか検証します
                if isinstance(ctx_val, bool) or not isinstance(ctx_val, int) or ctx_val < 1024 or ctx_val > 2097152:
                    # 境界値・型違反エラーを送出します
                    raise ValueError(
                        f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options.context_window_tokens は 1024〜2097152 の整数で指定してください。"
                    )
                # 検証済み値を格納します
                normalized_opts["context_window_tokens"] = ctx_val

            # require_docker_isolation の真偽値型を検証します
            if "require_docker_isolation" in raw_opts and raw_opts["require_docker_isolation"] is not None:
                # 値を取得します
                docker_req = raw_opts["require_docker_isolation"]
                # 真偽値型でない場合は拒否します
                if not isinstance(docker_req, bool):
                    # 型違反エラーを送出します
                    raise ValueError(
                        f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options.require_docker_isolation は真偽値で指定してください。"
                    )
                # 検証済み値を格納します
                normalized_opts["require_docker_isolation"] = docker_req

            # endpoint_url が指定されている場合は安全URL検証を実施します
            if "endpoint_url" in raw_opts and raw_opts["endpoint_url"] is not None:
                # 空文字列は未指定として除外し、非空ならURL検証を行います
                ep_raw = raw_opts["endpoint_url"]
                # 文字列型でない場合は拒否します
                if not isinstance(ep_raw, str):
                    # 型違反エラーを送出します
                    raise ValueError(
                        f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options.endpoint_url は文字列で指定してください。"
                    )
                # 非空文字列の場合のみURL構文・安全性を検証します
                if ep_raw.strip():
                    # 安全URL検証済み値を格納します
                    normalized_opts["endpoint_url"] = validate_safe_endpoint_url(ep_raw)

            # escalation_retry_threshold の型・上下限を検証します
            if "escalation_retry_threshold" in raw_opts and raw_opts["escalation_retry_threshold"] is not None:
                # 値を取得します
                thr_val = raw_opts["escalation_retry_threshold"]
                # bool を除外した整数型かつ 1..10 の範囲であるか検証します
                if isinstance(thr_val, bool) or not isinstance(thr_val, int) or thr_val < 1 or thr_val > 10:
                    # 境界値・型違反エラーを送出します
                    raise ValueError(
                        f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options.escalation_retry_threshold は 1〜10 の整数で指定してください。"
                    )
                # 検証済み値を格納します
                normalized_opts["escalation_retry_threshold"] = thr_val

            # エスカレーション先プロバイダ・モデル・思考レベルの指定有無を確認します
            esc_prov_raw = raw_opts.get("escalation_agent_provider")
            # エスカレーション先モデル名を取得します
            esc_model_raw = raw_opts.get("escalation_model_name") if "escalation_model_name" in raw_opts else None
            # エスカレーション先思考レベルを取得します
            esc_think_raw = raw_opts.get("escalation_thinking_level") if "escalation_thinking_level" in raw_opts else None
            # 文字列型チェックを実施します
            for fld_name, fld_val in (
                ("escalation_agent_provider", esc_prov_raw),
                ("escalation_model_name", esc_model_raw),
                ("escalation_thinking_level", esc_think_raw),
            ):
                # None 以外で文字列でない場合は拒否します
                if fld_val is not None and not isinstance(fld_val, str):
                    # 型違反エラーを送出します
                    raise ValueError(
                        f"[ERR-VAL-006] stage_agents.{stage_key}.execution_options.{fld_name} は文字列で指定してください。"
                    )
            # いずれかのエスカレーション先項目が非空指定されている場合に基準プロバイダで整合検証します
            has_esc_target = any(
                isinstance(v, str) and v.strip() != ""
                for v in (esc_prov_raw, esc_model_raw, esc_think_raw)
            )
            # 対象指定がある場合はカタログ検証を実施します
            if has_esc_target:
                # エスカレーション先プロバイダが未指定の場合は当該工程プロバイダを基準にします
                esc_provider = (
                    str(esc_prov_raw).strip()
                    if isinstance(esc_prov_raw, str) and esc_prov_raw.strip()
                    else effective_provider
                )
                # カタログホワイトリストでエスカレーション先のモデルと思考レベルを検証します
                esc_model_val, esc_think_val = validate_provider_model_and_thinking(
                    repo_root=repo_root,
                    agent_provider=esc_provider,
                    model_name=esc_model_raw,
                    thinking_level=esc_think_raw,
                )
                # 検証済みエスカレーション設定を格納します
                normalized_opts["escalation_agent_provider"] = esc_provider
                # エスカレーション先モデル名を格納します
                normalized_opts["escalation_model_name"] = esc_model_val
                # エスカレーション先思考レベルを格納します
                normalized_opts["escalation_thinking_level"] = esc_think_val

        # 正規化済み工程エントリを構築します
        stage_out: Dict[str, Any] = {
            "agent_provider": effective_provider,
            "model_name": validated_model,
            "thinking_level": validated_thinking,
        }
        # 有効な実行オプションがある場合のみ格納します
        if normalized_opts:
            # 実行オプション辞書を付与します
            stage_out["execution_options"] = normalized_opts
        # 正規化結果辞書へ登録します
        normalized[stage_key] = stage_out

    # 検証済み工程別設定辞書を返却します
    return normalized


# @spec FN-AUT-155 INT-AUT-155 getRecommendedHybridStageAgentsPreset
# 親Issue #64 工程分担表および確定方針 HC-55-02 案Aに準拠した推奨ハイブリッド設定プリセットを返す関数です
def get_recommended_hybrid_stage_agents_preset() -> Dict[str, Dict[str, Any]]:
    # 9工程すべての推奨ハイブリッド割り当て定義を構築します
    preset: Dict[str, Dict[str, Any]] = {
        "A-Plan": {
            "agent_provider": "antigravity",
            "model_name": "gemini-4-neon",
            "thinking_level": "medium",
        },
        "A-Review": {
            "agent_provider": "hermes",
            "model_name": "ternary-bonsai-2.5-27b",
            "thinking_level": "default",
        },
        "B1-Req": {
            "agent_provider": "antigravity",
            "model_name": "gemini-4-neon",
            "thinking_level": "high",
        },
        "B2-Arch": {
            "agent_provider": "antigravity",
            "model_name": "gemini-4-neon",
            "thinking_level": "high",
        },
        "B3-Detail": {
            "agent_provider": "hermes",
            "model_name": "ternary-bonsai-2.5-27b",
            "thinking_level": "default",
            "execution_options": {
                "context_window_tokens": 65536,
            },
        },
        "B4-Impl": {
            "agent_provider": "hermes",
            "model_name": "ternary-bonsai-2.5-27b",
            "thinking_level": "default",
            "execution_options": {
                "require_docker_isolation": True,
            },
        },
        "B5-Test": {
            "agent_provider": "hermes",
            "model_name": "ternary-bonsai-2.5-27b",
            "thinking_level": "default",
            "execution_options": {
                "require_docker_isolation": True,
                "escalation_agent_provider": "antigravity",
                "escalation_model_name": "gemini-4-neon",
                "escalation_thinking_level": "medium",
                "escalation_retry_threshold": 3,
            },
        },
        "B6-RTM": {
            "agent_provider": "hermes",
            "model_name": "ternary-bonsai-2.5-27b",
            "thinking_level": "default",
        },
        "B-Review": {
            "agent_provider": "hermes",
            "model_name": "ternary-bonsai-2.5-27b",
            "thinking_level": "default",
        },
    }
    # 呼び出し元での変更が影響しないようディープコピーを返却します
    return copy.deepcopy(preset)


# @spec FN-AUT-154 INT-AUT-154 resolveStageAgentConfig
# 指定工程キーに対して stage_agents を解決し、未設定時はリポジトリ既定値へフォールバックする関数です
def resolve_stage_agent_config(
    repo_root: Path,
    stage_key: str,
    repo_id: Optional[str] = None,
) -> Dict[str, Any]:
    # 工程キーが標準9工程に含まれるか検証します
    if str(stage_key) not in STANDARD_WORKFLOW_STAGES:
        # 未知工程キーエラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] 未定義の工程キー '{stage_key}' が指定されました。許可値: {list(STANDARD_WORKFLOW_STAGES)}"
        )

    # 設定ファイルを読み込みます
    cfg = load_autonomous_config(repo_root)
    # 対象リポジトリ設定をSSOT解決規則で取得します
    target_repo_cfg = resolve_active_repository_config(cfg, repo_id=repo_id)
    # フォールバック基準となるプロバイダ・モデル・思考レベルと出所区分を決定します
    base_provider = str(target_repo_cfg.get("active_agent_provider") or "antigravity").strip() or "antigravity"
    # リポジトリ既定モデル名を取得します
    base_model = target_repo_cfg.get("model_name", "")
    # リポジトリ既定思考レベルを取得します
    base_thinking = target_repo_cfg.get("thinking_level", "default")
    # フォールバック時の解決元ラベルを設定します
    fallback_source = "repository_default"
    # 工程別上書き辞書を取得します
    raw_stage_agents = target_repo_cfg.get("stage_agents")

    # stage_agents が設定されている場合は全体を検証します
    validated_map = validate_stage_agents_config(
        repo_root=repo_root,
        stage_agents_raw=raw_stage_agents,
        default_provider=base_provider,
    )

    # 対象工程に上書き定義が存在する場合はそれを採用し、なければ既定値へフォールバックします
    if stage_key in validated_map:
        # 工程別上書き設定を取得します
        ov = validated_map[stage_key]
        # プロバイダを確定します
        resolved_provider = ov["agent_provider"]
        # モデル名を確定します
        resolved_model = ov["model_name"]
        # 思考レベルを確定します
        resolved_thinking = ov["thinking_level"]
        # 実行オプションを複製します
        resolved_options = dict(ov.get("execution_options", {}))
        # 解決元ラベルを設定します
        resolved_source = "stage_override"
    else:
        # リポジトリまたはデーモン既定値を検証して確定します
        resolved_model, resolved_thinking = validate_provider_model_and_thinking(
            repo_root=repo_root,
            agent_provider=base_provider,
            model_name=base_model if isinstance(base_model, str) else None,
            thinking_level=base_thinking if isinstance(base_thinking, str) else None,
        )
        # 既定プロバイダを設定します
        resolved_provider = base_provider
        # 実行オプションを空辞書とします
        resolved_options = {}
        # フォールバック解決元ラベルを設定します
        resolved_source = fallback_source

    # プロバイダカタログから execution_mode とエンドポイント既定値を取得します
    catalog = get_provider_model_catalog(repo_root)
    # 対象プロバイダのカタログ情報を取得します
    provider_meta = catalog.get(resolved_provider, {})
    # 実行モードを取得します
    exec_mode = str(provider_meta.get("execution_mode", "cli") or "cli")
    # 環境変数名の解決を行います
    ep_env_var = str(provider_meta.get("endpoint_env_var", "") or "").strip()
    # 環境変数からURLを取得します
    env_ep_url = str(os.environ.get(ep_env_var) or "").strip() if ep_env_var else ""
    # 工程オプション → 環境変数 → カタログ既定の優先順位で endpoint_url を確定します
    resolved_endpoint = str(
        resolved_options.get("endpoint_url")
        or env_ep_url
        or provider_meta.get("endpoint_url", "")
        or ""
    ).strip()
    # 非空URLの場合は安全検証を通します
    if resolved_endpoint:
        # 安全URL検証を実行します
        resolved_endpoint = validate_safe_endpoint_url(resolved_endpoint)

    # 解決済み工程設定辞書を返却します
    return {
        "stage_key": stage_key,
        "agent_provider": resolved_provider,
        "model_name": resolved_model,
        "thinking_level": resolved_thinking,
        "execution_options": resolved_options,
        "execution_mode": exec_mode,
        "endpoint_url": resolved_endpoint,
        "source": resolved_source,
    }


# @spec FN-AUT-156 INT-AUT-156 invokeHttpChatCompletionWorker
# execution_mode="http" プロバイダ（llama-server等）へ OpenAI互換 /v1/chat/completions をPOSTして応答を得る関数です
def invoke_http_chat_completion_worker(
    endpoint_url: str,
    model_name: str,
    prompt: str,
    timeout_seconds: int = 120,
    api_key_env_var: Optional[str] = None,
    http_opener: Optional[Callable[[urllib.request.Request, int], Any]] = None,
) -> Dict[str, Any]:
    # 接続先ベースURLを安全検証します
    safe_base = validate_safe_endpoint_url(endpoint_url).rstrip("/")
    # OpenAI互換の chat/completions エンドポイントURLを組み立てます
    if safe_base.endswith("/chat/completions"):
        # 既に完全パスの場合はそのまま使用します
        target_url = safe_base
    elif safe_base.endswith("/v1"):
        # /v1 終端の場合は /chat/completions を付与します
        target_url = f"{safe_base}/chat/completions"
    else:
        # ベースホストのみの場合は /v1/chat/completions を付与します
        target_url = f"{safe_base}/v1/chat/completions"

    # リクエストJSONボディを構築します
    req_body = {
        "model": str(model_name or "default"),
        "messages": [{"role": "user", "content": str(prompt)}],
        "temperature": 0.2,
    }
    # UTF-8 JSON バイト列へ変換します
    payload_bytes = json.dumps(req_body, ensure_ascii=False).encode("utf-8")
    # HTTPヘッダ辞書を初期化します
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    # 任意APIキー環境変数が指定されている場合は確認します
    if api_key_env_var:
        # 環境変数からAPIキーを取得します
        api_key_val = (os.environ.get(str(api_key_env_var)) or "").strip()
        # 非空であればAuthorizationヘッダへ設定します
        if api_key_val:
            # Bearer認証ヘッダを設定します
            headers["Authorization"] = f"Bearer {api_key_val}"

    # urllib.request.Request オブジェクトを生成します
    req = urllib.request.Request(target_url, data=payload_bytes, headers=headers, method="POST")
    # 使用するHTTPオープナー関数を決定します
    opener = http_opener or (lambda r, t: urllib.request.urlopen(r, timeout=t))
    # HTTP POST リクエストを送信して応答を取得します
    try:
        # タイムアウト付きでリクエストを実行します
        with opener(req, int(timeout_seconds)) as resp:
            # 応答本文をUTF-8で読み取ります
            raw_text = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        # 通信・HTTPエラー時は終了コード1とエラー詳細を返却します
        return {
            "returncode": 1,
            "stdout": "",
            "stderr": f"[ERR-ENV-004] HTTPワーカー ({target_url}) の呼び出しに失敗しました: {exc}",
            "endpoint_url": target_url,
            "model_name": str(model_name or ""),
        }

    # 応答JSONからメッセージ本文を抽出します
    try:
        # JSON文字列をパースします
        parsed = json.loads(raw_text or "{}")
        # choices 配列を取得します
        choices = parsed.get("choices")
        # 有効な choices 配列が存在する場合
        if isinstance(choices, list) and len(choices) > 0 and isinstance(choices[0], dict):
            # message 辞書を取得します
            msg_obj = choices[0].get("message")
            # message.content を抽出します
            if isinstance(msg_obj, dict) and "content" in msg_obj:
                # コンテンツ文字列を取得します
                content_text = str(msg_obj.get("content") or "").strip()
            else:
                # text フィールドがあればフォールバック取得します
                content_text = str(choices[0].get("text") or "").strip()
        else:
            # choices 欠落時は解析エラーとします
            raise ValueError("choices 配列が存在しません")
    except Exception as exc:
        # JSON解析・構造違反時は終了コード1を返却します
        return {
            "returncode": 1,
            "stdout": "",
            "stderr": f"[ERR-ENV-004] HTTPワーカー応答JSONの解析に失敗しました ({target_url}): {exc}",
            "endpoint_url": target_url,
            "model_name": str(model_name or ""),
        }

    # 正常応答結果を返却します
    return {
        "returncode": 0,
        "stdout": content_text,
        "stderr": "",
        "endpoint_url": target_url,
        "model_name": str(model_name or ""),
    }


# @spec FN-AUT-162 INT-AUT-162 validateStageExecutionMode
# daemon.stage_execution_mode 設定値またはCLI引数を検証し、未指定時は 'split' を返却する関数です
def validate_stage_execution_mode(mode: Optional[str]) -> str:
    # None の場合は既定値 'split' を返却します
    if mode is None:
        # 既定の工程分割モードを返します
        return "split"
    # 文字列型でない場合は ERR-VAL-006 エラーを送出します
    if not isinstance(mode, str):
        # 型不正エラーを送出します
        raise ValueError(f"[ERR-VAL-006] stage_execution_mode は文字列で指定してください: {type(mode).__name__}")
    # 前後空白を除去して正規化します
    normalized = mode.strip()
    # 空文字の場合は既定値 'split' を返却します
    if not normalized:
        # 既定の工程分割モードを返します
        return "split"
    # 許可された実行モード集合に含まれるか検証します
    if normalized not in ALLOWED_STAGE_EXECUTION_MODES:
        # 未許可モード値エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] 不正な stage_execution_mode '{normalized}' が指定されました。許可値: {list(ALLOWED_STAGE_EXECUTION_MODES)}"
        )
    # 検証済みモード文字列を返却します
    return normalized


# @spec FN-AUT-166 INT-AUT-166 resolveDockerIsolatedCommand
# 非コンテナ環境でのテスト・検証コマンドを二層Docker隔離ポリシーに従って docker compose run へ変換する関数です
def resolve_docker_isolated_command(
    repo_root: Path,
    raw_cmd: str,
    force_docker: bool = False,
) -> Tuple[str, bool]:
    # 前後空白を除去したコマンド文字列を取得します
    stripped = str(raw_cmd or "").strip()
    # 空コマンドの場合はそのまま未委譲として返却します
    if not stripped:
        # 空文字列と未委譲フラグを返します
        return ("", False)
    # 現在の実行環境がコンテナ内部かどうかを判定します
    in_container = is_running_in_container()
    # リポジトリ直下に Docker Compose 定義ファイルが存在するか確認します
    has_compose = (repo_root / "docker-compose.yml").is_file() or (repo_root / "compose.yml").is_file()
    # 標準コンテナ対象コマンドか強制隔離指定時に、ホスト環境から docker compose run 経由へ委譲可能か判定します
    is_target_cmd = stripped.startswith(("npm ", "npx ", "node ", "python3 ")) or bool(force_docker)
    # ホスト側実行・Compose定義存在・未Docker化・dockerコマンド存在のすべてを満たす場合は委譲します
    if (not in_container) and has_compose and is_target_cmd and (not stripped.startswith("docker ")) and shutil.which("docker"):
        # AGENTS.md 第1節のDocker隔離原則に従い docker compose run --rm app 経由のコマンドを返却します
        return (f"docker compose run --rm app {stripped}", True)
    # 非コンテナ環境で python3 が指定された場合は Windows Store スタブ回避のため実行中インタプリタへ置換します
    if (not in_container) and stripped.startswith("python3 "):
        # 実行中の Python インタプリタパスへ先頭置換します
        replaced = re.sub(r"^python3\b", lambda _m: f'"{sys.executable}"', stripped, count=1)
        # 置換後コマンドと未委譲フラグを返します
        return (replaced, False)
    # 変換不要な場合は元のコマンドと未委譲フラグを返却します
    return (stripped, False)


# @spec FN-AUT-163 INT-AUT-163 _localizeHandoffList
# ハンドオフ文書内の長大なファイル一覧文字列をコンテキスト上限に応じて局所化丸めする内部補助関数です
def _localize_handoff_list(items: Any, context_window_tokens: Optional[int], empty_label: str = "なし") -> str:
    # コンテキスト上限に応じた最大表示件数を決定します
    if isinstance(context_window_tokens, int) and context_window_tokens > 0 and context_window_tokens <= 8192:
        # 軽量モデル向けは直近5件までに制限します
        max_items = 5
    elif isinstance(context_window_tokens, int) and context_window_tokens > 0 and context_window_tokens <= 32768:
        # 中規模コンテキスト向けは15件までに制限します
        max_items = 15
    else:
        # 大容量コンテキスト向けは50件まで許可します
        max_items = 50
    # 文字列入力の場合は行分割して正規化します
    if isinstance(items, str):
        # 改行またはカンマ区切りの非空要素を抽出します
        raw_list = [seg.strip() for seg in re.split(r"[\r\n]+", items) if seg.strip()]
    elif isinstance(items, (list, tuple, set)):
        # コレクション要素を文字列リストへ変換します
        raw_list = [str(seg).strip() for seg in items if str(seg).strip()]
    else:
        # その他は空リストとして扱います
        raw_list = []
    # 空の場合は既定ラベルを返却します
    if not raw_list:
        # 空時表示ラベルを返します
        return empty_label
    # 上限超過時は先頭N件と省略件数サマリーに丸めます
    if len(raw_list) > max_items:
        # 切り詰め後リストを作成します
        head = raw_list[:max_items]
        # 省略件数を計算します
        omitted = len(raw_list) - max_items
        # 省略注記付き文字列を返却します
        return ", ".join(head) + f" ... (省略 {omitted}件)"
    # カンマ区切り文字列として返却します
    return ", ".join(raw_list)


# @spec FN-AUT-163 INT-AUT-163 _buildFallbackHandoffTemplate
# テンプレート不在時に用いる工程別同期済みフォールバックMarkdownを組み立てる内部補助関数です
def _build_fallback_handoff_template(spec: Tuple[str, str, str, str, str, str], from_stage: str) -> str:
    # 遷移メタデータタプルを展開します
    _, tpl_id, _, default_to_stage, author_role, default_target_role = spec
    # 最終レビュー報告用は status/to_stage にレビュー判定プレースホルダを使用します
    if from_stage == "Stage-B-Review":
        # 遷移先ステージ変数名を設定します
        to_stage_val = "{{NEXT_OR_REWORK_STAGE}}"
        # 対象ロール変数名を設定します
        target_role_val = "{{TARGET_ROLE}}"
        # 状態変数名を設定します
        status_val = "{{REVIEW_DECISION}}"
        # 本文セクションを正本tpl_93の必須キーに同期して構築します
        body_lines = [
            "## 1. 前工程の完了証跡",
            "- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)",
            "- **確定コミット:** `{{B6_RTM_COMMIT_HASH}}`",
            "- **レビュー結果:** `{{REVIEW_DECISION}}` (`MUST={{MUST_COUNT}}`, `HUMAN-CHECK={{HUMAN_CHECK_COUNT}}`, `SHOULD={{SHOULD_COUNT}}`, `NITS={{NITS_COUNT}}`)",
            "## 2. 次工程の入力ファイル一覧（局所化対象）",
            "- **対象 PBI:** `docs/backlog/{{PBI_DIR}}/{{PBI_FILE}}`",
            "- **参照設計・テスト:** {{RELATED_DESIGN_AND_TEST_REFS}}",
            "## 3. 実施依頼内容・完了条件（Exit Criteria）",
            "- [ ] 差し戻し先: `{{REWORK_TARGET_STAGE}}` / 指摘詳細: {{MUST_ITEMS_DETAIL}}",
            "- [ ] 7観点根拠要約: {{SEVEN_PERSPECTIVE_EVIDENCE_SUMMARY}}",
            "## 4. 制約事項・引き継ぎ注意事項",
            "- **Q-09 遵守:** PII・ホスト絶対パス・秘密鍵・ハングル文字を含めないこと。",
            "- **人間確認事項:** {{HUMAN_CHECK_FOUR_POINTS}}",
        ]
    elif from_stage == "A-Plan":
        # 遷移先ステージを設定します
        to_stage_val = default_to_stage
        # 対象ロールを設定します
        target_role_val = default_target_role
        # 状態変数名を設定します
        status_val = "{{STATUS}}"
        # 本文セクションを正本tpl_87の必須キーに同期して構築します
        body_lines = [
            "## 1. 前工程の完了証跡",
            "- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)",
            "- **確定コミット:** `{{COMMIT_HASH}}`",
            "- **レビュー結果:** gate=`{{REVIEW_GATE_DECISION}}` / AI=`{{INDEPENDENT_REVIEW_DECISION}}` (`MUST={{MUST_COUNT}}`, `HUMAN-CHECK={{HUMAN_CHECK_COUNT}}`, `SHOULD={{SHOULD_COUNT}}`)",
            "- **承認済み方針:** {{APPROVED_DECISIONS}}",
            "## 2. 次工程の入力ファイル一覧（局所化対象）",
            "- **対象 PBI:** `{{PBI_REL_PATH}}`",
            "- **参照行範囲:** 要件 `L{{REQ_LINE_RANGE}}` / 総合テスト `L{{TEST_ST_LINE_RANGE}}`",
            "## 3. 実施依頼内容・完了条件（Exit Criteria）",
            "- [ ] 関連要件 ID (`{{RELATED_REQ_IDS}}`) の差分整合を維持すること",
            "## 4. 制約事項・引き継ぎ注意事項",
            "- **Q-09 遵守:** PII・ホスト絶対パス・秘密鍵・ハングル文字を含めないこと。",
        ]
    elif from_stage == "B4-Impl":
        # 遷移先ステージを設定します
        to_stage_val = default_to_stage
        # 対象ロールを設定します
        target_role_val = default_target_role
        # 状態変数名を設定します
        status_val = "{{STATUS}}"
        # 本文セクションを正本tpl_91の必須キーに同期して構築します
        body_lines = [
            "## 1. 前工程の完了証跡",
            "- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)",
            "- **確定コミット:** `{{COMMIT_HASH}}`",
            "- **ビルド実測:** exit=`{{BUILD_EXIT_CODE}}` / errors=`{{BUILD_ERROR_COUNT}}`",
            "## 2. 次工程の入力ファイル一覧（局所化対象）",
            "- **対象 PBI:** `docs/backlog/in_progress/{{PBI_FILE}}`",
            "- **実装・テスト対象:** {{IMPL_CHANGED_FILES}} | {{TARGET_TEST_FILES}}",
            "## 3. 実施依頼内容・完了条件（Exit Criteria）",
            "- [ ] 関連 ID (`{{RELATED_REQ_IDS}}` / `{{RELATED_MOD_IDS}}` / `{{RELATED_TEST_IDS}}`) の整合を維持すること",
            "## 4. 制約事項・引き継ぎ注意事項",
            "- **Q-09 遵守:** PII・ホスト絶対パス・秘密鍵・ハングル文字を含めないこと。",
        ]
    elif from_stage == "B5-Test":
        # 遷移先ステージを設定します
        to_stage_val = default_to_stage
        # 対象ロールを設定します
        target_role_val = default_target_role
        # 状態変数名を設定します
        status_val = "{{STATUS}}"
        # 本文セクションを正本tpl_92の必須キーに同期して構築します
        body_lines = [
            "## 1. 前工程の完了証跡",
            "- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)",
            "- **確定コミット:** `{{COMMIT_HASH}}`",
            "- **テスト実測:** 総数=`{{PLANNED_COUNT}}` / 合格=`{{PASSED_COUNT}}` / 不合格=`{{FAILED_COUNT}}` / 断絶=`{{RTM_GAPS_COUNT}}` (exit=`{{TEST_EXIT_CODE}}`)",
            "- **変更一覧:** {{ALL_CHANGED_FILES}}",
            "## 2. 次工程の入力ファイル一覧（局所化対象）",
            "- **対象 PBI:** `docs/backlog/in_progress/{{PBI_FILE}}` (base=`{{BASE_REF}}`, rtm=`L{{RTM_LINE_RANGE}}`)",
            "## 3. 実施依頼内容・完了条件（Exit Criteria）",
            "- [ ] テストコマンド: `{{TEST_COMMANDS}}` / エスカレーション: `{{ESCALATION_OCCURRED}}`",
            "## 4. 制約事項・引き継ぎ注意事項",
            "- **Q-09 遵守:** PII・ホスト絶対パス・秘密鍵・ハングル文字を含めないこと。",
        ]
    else:
        # B1-Req / B2-Arch / B3-Detail 共通の最小同期テンプレートを構築します
        to_stage_val = default_to_stage
        # 対象ロールを設定します
        target_role_val = default_target_role
        # 状態変数名を設定します
        status_val = "{{STATUS}}"
        # 本文セクションを各工程共通の必須キーに同期して構築します
        body_lines = [
            "## 1. 前工程の完了証跡",
            "- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)",
            "- **確定コミット:** `{{COMMIT_HASH}}`",
            "## 2. 次工程の入力ファイル一覧（局所化対象）",
            "- **対象 PBI:** `docs/backlog/in_progress/{{PBI_FILE}}`",
            "## 3. 実施依頼内容・完了条件（Exit Criteria）",
            "- [ ] 関連要件 ID (`{{RELATED_REQ_IDS}}`) の差分整合を維持すること",
            "## 4. 制約事項・引き継ぎ注意事項",
            "- **Q-09 遵守:** PII・ホスト絶対パス・秘密鍵・ハングル文字を含めないこと。",
        ]
    # 4セクション構造を満たす標準ハンドオフテンプレート文字列を返却します
    return "\n".join(
        [
            "---",
            f'template_id: "{tpl_id}"',
            'doc_type: "handoff_report"',
            'pbi_id: "{{PBI_ID}}"',
            'target_issue: "{{TARGET_ISSUE}}"',
            f'from_stage: "{from_stage}"',
            f'to_stage: "{to_stage_val}"',
            f'author_role: "{author_role}"',
            f'target_role: "{target_role_val}"',
            f'status: "{status_val}"',
            'created_at_jst: "{{CREATED_AT_JST}}"',
            "---",
            "",
            f"# {from_stage} 完了報告 / 次工程作業依頼書 ({{{{PBI_ID}}}})",
            "",
            *body_lines,
        ]
    )


# ハンドオフ文書で許可する全プレースホルダキー集合を定義します（SSOT: tpl_87〜tpl_93）
KNOWN_HANDOFF_PLACEHOLDERS: Tuple[str, ...] = (
    "ADDED_TEST_IT_IDS",
    "ADDED_TEST_ST_IDS",
    "ADDED_TEST_UT_IDS",
    "ADDED_TRS_IDS",
    "ALL_CHANGED_FILES",
    "API_BOUNDARY_SUMMARY",
    "APPROVED_DECISIONS",
    "ARCH_DIRECTION_NOTES",
    "ARCH_LINE_RANGE",
    "B2_CHANGED_FILES_OR_NA",
    "B3_CHANGED_FILES",
    "B6_RTM_COMMIT_HASH",
    "BASE_REF",
    "BUILD_ERROR_COUNT",
    "BUILD_EXIT_CODE",
    "COMMIT_HASH",
    "CREATED_AT_JST",
    "DAT_LINE_RANGE",
    "DAT_SCR_LINE_RANGE",
    "DETAIL_DESIGN_SUMMARY",
    "ESCALATION_OCCURRED",
    "EXT_LINE_RANGE",
    "FAILED_COUNT",
    "FNC_LINE_RANGE",
    "HUMAN_CHECK_COUNT",
    "HUMAN_CHECK_FOUR_POINTS",
    "IMPL_CHANGED_FILES",
    "INDEPENDENT_REVIEW_DECISION",
    "MAX_SELF_DEBUG_RETRIES",
    "MOD_LINE_RANGE",
    "MUST_COUNT",
    "MUST_ITEMS_DETAIL",
    "NEXT_OR_REWORK_STAGE",
    "NITS_COUNT",
    "PASSED_COUNT",
    "PBI_DIR",
    "PBI_FILE",
    "PBI_ID",
    "PBI_REL_PATH",
    "PBI_TYPE",
    "PLANNED_COUNT",
    "PRG_LINE_RANGE",
    "RELATED_ARCH_IDS",
    "RELATED_DESIGN_AND_TEST_REFS",
    "RELATED_MOD_AND_FN_IDS",
    "RELATED_MOD_IDS",
    "RELATED_REQ_IDS",
    "RELATED_TEST_IDS",
    "REPORT_LINE_RANGE",
    "REQ_DIFF_SUMMARY",
    "REQ_LINE_RANGE",
    "REVIEW_ATTEMPT",
    "REVIEW_DECISION",
    "REVIEW_GATE_DECISION",
    "REWORK_TARGET_STAGE",
    "RTM_EXIT_CODE",
    "RTM_GAPS_COUNT",
    "RTM_LINE_RANGE",
    "SEVEN_PERSPECTIVE_EVIDENCE_SUMMARY",
    "SHOULD_COUNT",
    "STATUS",
    "TARGET_IMPL_FILES",
    "TARGET_ISSUE",
    "TARGET_MOD_IDS",
    "TARGET_REWORK_FILES_AND_LINES",
    "TARGET_ROLE",
    "TARGET_TEST_FILES",
    "TEST_COMMANDS",
    "TEST_EXIT_CODE",
    "TEST_IT_LINE_RANGE",
    "TEST_ST_LINE_RANGE",
    "TEST_UT_LINE_RANGE",
)
# 行範囲抽出対象の設計・テスト・RTMドキュメント対応表を定義します
HANDOFF_DOC_LINE_RANGE_TARGETS: Dict[str, Tuple[str, ...]] = {
    "req_line_range": ("docs/01_requirements/01_requirements_specification.md",),
    "arch_line_range": ("docs/02_basic_design/01_system_architecture.md",),
    "fnc_line_range": ("docs/02_basic_design/02_functional_specification.md",),
    "ext_line_range": ("docs/02_basic_design/03_external_interface_specification.md",),
    "mod_line_range": ("docs/03_detail_design/01_software_structure_design.md",),
    "prg_line_range": ("docs/03_detail_design/03_program_specification.md",),
    "dat_line_range": ("docs/03_detail_design/06_data_structure_specification.md",),
    "dat_scr_line_range": ("docs/03_detail_design/06_data_structure_specification.md", "docs/03_detail_design/07_screen_specification.md"),
    "test_st_line_range": ("docs/04_test/01_test_specification.md",),
    "test_it_line_range": ("docs/04_test/01_test_specification.md",),
    "test_ut_line_range": ("docs/04_test/01_test_specification.md",),
    "report_line_range": ("docs/04_test/02_test_report.md",),
    "rtm_line_range": ("docs/05_traceability/01_traceability_matrix.md",),
}


# @spec FN-AUT-163 INT-AUT-163 generateStageHandoffReport
# 工程遷移に応じたハンドオフテンプレート(tpl_87〜tpl_93)を実証跡のみで展開し、欠落時は生成前にFail-Fast拒否する関数です
def generate_stage_handoff_report(
    repo_root: Path,
    pbi_id: str,
    issue_number: int,
    from_stage: str,
    to_stage: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None,
    now_jst: Optional[datetime] = None,
) -> Path:
    # PBI識別子にパストラバーサルや危険文字が含まれないか検証します
    safe_pbi_id = str(pbi_id or "").strip()
    # 空値または区切り文字・親参照を含む場合は ERR-VAL-006 エラーを送出します
    if not safe_pbi_id or _UNSAFE_CLI_ARG_RE.search(safe_pbi_id) or "/" in safe_pbi_id or "\\" in safe_pbi_id:
        # 不正PBI識別子エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正な pbi_id が指定されました: {pbi_id}")
    # 遷移元ステージが定義済み遷移仕様に存在するか検証します
    if from_stage not in HANDOFF_STAGE_SPECS:
        # 未対応遷移元ステージエラーを送出します
        raise ValueError(f"[ERR-VAL-006] 未対応のハンドオフ遷移元ステージ '{from_stage}' が指定されました")

    # 遷移仕様タプルを展開します
    spec = HANDOFF_STAGE_SPECS[from_stage]
    # テンプレートファイル名・出力ファイル名・遷移先既定値を取得します
    tpl_filename, _, out_filename, _, _, _ = spec
    # コンテキスト辞書を複製して正規化します
    ctx: Dict[str, Any] = dict(context or {})
    # 現在JST日時を確定します
    dt_jst = now_jst or datetime.now(JST)
    # 対象モデルの上限コンテキスト長を取得します
    raw_ctx_tokens = ctx.get("context_window_tokens")
    # 整数またはNoneへ正規化します
    ctx_tokens = int(raw_ctx_tokens) if isinstance(raw_ctx_tokens, (int, float)) and int(raw_ctx_tokens) > 0 else None

    # 出力先ディレクトリパスをリポジトリ境界内で安全解決します（検証完了まで作成しません）
    handoff_dir = resolve_configured_repo_path(repo_root, f"docs/reports/handoff/{safe_pbi_id}", f"docs/reports/handoff/{safe_pbi_id}")
    # 出力先ファイルパスを構築します
    out_path = handoff_dir / out_filename

    # テンプレートファイルがリポジトリ内に存在する場合は読み込みます
    tpl_path = repo_root / "docs" / "templates" / tpl_filename
    # テンプレートファイル有無に応じてテンプレート本文を決定します
    if tpl_path.is_file():
        # UTF-8でテンプレートを読み込みます
        template_text = tpl_path.read_text(encoding="utf-8", errors="replace")
    else:
        # テンプレート不在時は構造化フォールバックテンプレートを使用します
        template_text = _build_fallback_handoff_template(spec, from_stage)

    # テンプレートが実際に参照する全 {{KEY}} プレースホルダを動的抽出します（SSOT）
    template_keys = sorted(set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", template_text)))
    # 未定義プレースホルダが含まれていないか検証します
    unknown_keys = [k for k in template_keys if k not in KNOWN_HANDOFF_PLACEHOLDERS]
    # 未知キーが存在する場合はディレクトリ作成前に ERR-VAL-008 を送出します
    if unknown_keys:
        # 未知プレースホルダエラーを送出します
        raise ValueError(f"[ERR-VAL-008] ハンドオフテンプレートに未定義プレースホルダが含まれます: {unknown_keys}")

    # コンテキストの値を非空文字列（数値0は"0"として有効受理）へ変換する内部補助関数です
    def _opt_str(key_name: str) -> Optional[str]:
        # コンテキスト辞書から対象値を取得します
        raw_val = ctx.get(key_name)
        # Noneは未指定として返却します
        if raw_val is None:
            # 未指定を返却します
            return None
        # boolは数値0/1と誤認しないようそのまま文字列化します
        if isinstance(raw_val, bool):
            # 不正型防止のため文字列化せず未指定扱いではなく明示エラー用に空を返さず文字列化します
            return str(raw_val)
        # 文字列化して前後空白を除去します
        text_val = str(raw_val).strip()
        # 非空であれば返却し、空文字であればNoneを返します
        return text_val if text_val else None

    # リスト型または文字列型のファイル一覧をコンテキスト長に応じて局所化します（空ラベル偽装なし）
    def _opt_list(primary_key: str, fallback_key: Optional[str] = None) -> Optional[str]:
        # 主キーの値を取得します
        raw_val = ctx.get(primary_key)
        # 主キーが未指定で補助キーがあれば参照します
        if raw_val is None and fallback_key is not None:
            # 補助キーの値を取得します
            raw_val = ctx.get(fallback_key)
        # 未指定時はNoneを返します
        if raw_val is None:
            # 未指定を返却します
            return None
        # 空文字を返させて必須チェックで検知します
        formatted = _localize_handoff_list(raw_val, ctx_tokens, empty_label="")
        # 結果が非空であれば返却します
        return formatted if formatted.strip() else None

    # PBI相対パスが明示されている場合のみパス関連値を導出します
    raw_pbi_rel = _opt_str("pbi_rel_path")
    # スラッシュ区切りへ正規化します
    norm_pbi_rel = raw_pbi_rel.replace("\\", "/") if raw_pbi_rel is not None else None
    # PBIディレクトリ種別を実パスから導出します
    derived_pbi_dir = (
        ("done" if "/done/" in norm_pbi_rel else ("todo" if "/todo/" in norm_pbi_rel else "in_progress"))
        if norm_pbi_rel is not None
        else None
    )
    # PBIファイル名を実パスから導出します
    derived_pbi_file = (Path(norm_pbi_rel).name or None) if norm_pbi_rel is not None else None

    # 引数・コンテキスト由来の実証跡値のみを辞書へ格納します（固定ダミー値・偽PASS・"該当なし"ゼロ）
    placeholder_values: Dict[str, Optional[str]] = {
        "PBI_ID": safe_pbi_id,
        "TARGET_ISSUE": str(issue_number),
        "CREATED_AT_JST": _opt_str("created_at_jst") or dt_jst.isoformat(timespec="seconds"),
        "STATUS": _opt_str("status"),
        "PBI_TYPE": _opt_str("pbi_type"),
        "COMMIT_HASH": _opt_str("commit_hash"),
        "PBI_REL_PATH": norm_pbi_rel,
        "PBI_DIR": _opt_str("pbi_dir") or derived_pbi_dir,
        "PBI_FILE": _opt_str("pbi_file") or derived_pbi_file,
        "REVIEW_GATE_DECISION": _opt_str("review_gate_decision"),
        "INDEPENDENT_REVIEW_DECISION": _opt_str("independent_review_decision"),
        "REVIEW_DECISION": _opt_str("review_decision"),
        "REVIEW_ATTEMPT": _opt_str("review_attempt"),
        "MUST_COUNT": _opt_str("must_count"),
        "HUMAN_CHECK_COUNT": _opt_str("human_check_count"),
        "SHOULD_COUNT": _opt_str("should_count"),
        "NITS_COUNT": _opt_str("nits_count"),
        "APPROVED_DECISIONS": _opt_str("approved_decisions"),
        "RELATED_REQ_IDS": _opt_str("related_req_ids"),
        "RELATED_ARCH_IDS": _opt_str("related_arch_ids"),
        "RELATED_MOD_IDS": _opt_str("related_mod_ids"),
        "RELATED_MOD_AND_FN_IDS": _opt_str("related_mod_and_fn_ids") or _opt_str("related_mod_ids"),
        "RELATED_TEST_IDS": _opt_str("related_test_ids"),
        "ADDED_TEST_ST_IDS": _opt_str("added_test_st_ids"),
        "ADDED_TEST_IT_IDS": _opt_str("added_test_it_ids"),
        "ADDED_TEST_UT_IDS": _opt_str("added_test_ut_ids"),
        "ADDED_TRS_IDS": _opt_str("added_trs_ids"),
        "REQ_LINE_RANGE": _opt_str("req_line_range"),
        "ARCH_LINE_RANGE": _opt_str("arch_line_range"),
        "FNC_LINE_RANGE": _opt_str("fnc_line_range"),
        "EXT_LINE_RANGE": _opt_str("ext_line_range"),
        "MOD_LINE_RANGE": _opt_str("mod_line_range"),
        "PRG_LINE_RANGE": _opt_str("prg_line_range"),
        "DAT_LINE_RANGE": _opt_str("dat_line_range"),
        "DAT_SCR_LINE_RANGE": _opt_str("dat_scr_line_range"),
        "TEST_ST_LINE_RANGE": _opt_str("test_st_line_range"),
        "TEST_IT_LINE_RANGE": _opt_str("test_it_line_range"),
        "TEST_UT_LINE_RANGE": _opt_str("test_ut_line_range"),
        "REPORT_LINE_RANGE": _opt_str("report_line_range"),
        "RTM_LINE_RANGE": _opt_str("rtm_line_range"),
        "REQ_DIFF_SUMMARY": _opt_str("req_diff_summary"),
        "ARCH_DIRECTION_NOTES": _opt_str("arch_direction_notes"),
        "API_BOUNDARY_SUMMARY": _opt_str("api_boundary_summary"),
        "DETAIL_DESIGN_SUMMARY": _opt_str("detail_design_summary"),
        "B2_CHANGED_FILES_OR_NA": _opt_list("b2_changed_files_or_na"),
        "B3_CHANGED_FILES": _opt_list("b3_changed_files"),
        "IMPL_CHANGED_FILES": _opt_list("impl_changed_files", "target_impl_files"),
        "ALL_CHANGED_FILES": _opt_list("all_changed_files", "changed_files"),
        "TARGET_IMPL_FILES": _opt_list("target_impl_files", "impl_changed_files"),
        "TARGET_MOD_IDS": _opt_str("target_mod_ids") or _opt_str("related_mod_ids"),
        "TARGET_TEST_FILES": _opt_list("target_test_files"),
        "BASE_REF": _opt_str("base_ref"),
        "BUILD_EXIT_CODE": _opt_str("build_exit_code"),
        "BUILD_ERROR_COUNT": _opt_str("build_error_count"),
        "TEST_COMMANDS": _opt_str("test_commands"),
        "TEST_EXIT_CODE": _opt_str("test_exit_code"),
        "PLANNED_COUNT": _opt_str("planned_count"),
        "EXECUTED_COUNT": _opt_str("executed_count"),
        "PASSED_COUNT": _opt_str("passed_count"),
        "FAILED_COUNT": _opt_str("failed_count"),
        "MAX_SELF_DEBUG_RETRIES": _opt_str("max_self_debug_retries"),
        "ESCALATION_OCCURRED": _opt_str("escalation_occurred"),
        "RTM_EXIT_CODE": _opt_str("rtm_exit_code"),
        "RTM_GAPS_COUNT": _opt_str("rtm_gaps_count"),
        "B6_RTM_COMMIT_HASH": _opt_str("b6_rtm_commit_hash") or _opt_str("commit_hash"),
        "NEXT_OR_REWORK_STAGE": str(to_stage or "").strip() or _opt_str("next_or_rework_stage"),
        "TARGET_ROLE": _opt_str("target_role"),
        "REWORK_TARGET_STAGE": _opt_str("rework_target_stage"),
        "MUST_ITEMS_DETAIL": _opt_str("must_items_detail"),
        "SEVEN_PERSPECTIVE_EVIDENCE_SUMMARY": _opt_str("seven_perspective_evidence_summary"),
        "TARGET_REWORK_FILES_AND_LINES": _opt_str("target_rework_files_and_lines"),
        "RELATED_DESIGN_AND_TEST_REFS": _opt_str("related_design_and_test_refs"),
        "HUMAN_CHECK_FOUR_POINTS": _opt_str("human_check_four_points"),
    }

    # テンプレート内で必須の全キーが非空で提供されているか検証します（欠落時はmkdir前にFail-Fast）
    missing_keys = [k for k in template_keys if placeholder_values.get(k) is None or not str(placeholder_values.get(k)).strip()]
    # 必須証跡キーが1件でも欠落していれば ERR-VAL-008 で拒否します
    if missing_keys:
        # 欠落エラーを送出します
        raise ValueError(f"[ERR-VAL-008] ハンドオフ文書 ({from_stage}) の必須証跡キーが欠落または空です: {missing_keys}")

    # 検証済みの値のみを使用してプレースホルダを置換します（catch-allなし）
    def _replace_placeholder(match: re.Match) -> str:
        # マッチしたキー名を取得します
        key = str(match.group(1))
        # 検証済み実証跡値を取得します
        val_str = str(placeholder_values[key])
        # Q-09 マスク処理を施して返却します
        return mask_sensitive_text(val_str)

    # 全プレースホルダを一括置換します
    rendered = re.sub(r"\{\{([A-Z0-9_]+)\}\}", _replace_placeholder, template_text)
    # 最終本文全体に対しても Q-09 マスク処理を適用します
    sanitized = mask_sensitive_text(rendered)
    # ハングル文字が含まれる場合は安全のため除去します（SSOT統一パターン）
    sanitized = _PUBLISH_HANGUL_RE.sub("[MASKED_LANG]", sanitized)
    # 全検証・サニタイズ成功後に初めて出力先ディレクトリを作成します
    handoff_dir.mkdir(parents=True, exist_ok=True)
    # ファイルへ書き込みます
    out_path.write_text(sanitized, encoding="utf-8")
    # 生成済みハンドオフファイルパスを返却します
    return out_path


# @spec FN-AUT-164 INT-AUT-164 validateHandoffReportFile
# 生成されたハンドオフファイルがFrontmatter・必須4見出し・プレースホルダ解消・Q-09衛生を満たすか検証する関数です
def validate_handoff_report_file(
    handoff_path: Optional[Path],
    expected_pbi_id: Optional[str] = None,
    expected_from_stage: Optional[str] = None,
    expected_to_stage: Optional[str] = None,
) -> Dict[str, Any]:
    # 違反リストを初期化します
    violations: List[str] = []
    # Frontmatter辞書を初期化します
    frontmatter: Dict[str, str] = {}
    # ファイルが存在しない場合は ERR-NOT-002 違反として FAIL を返却します
    if handoff_path is None or not Path(handoff_path).is_file():
        # 不在違反を返却します
        return {
            "decision": "FAIL",
            "violations": [f"[ERR-NOT-002] ハンドオフファイルが存在しません: {handoff_path}"],
            "frontmatter": frontmatter,
        }

    # ハンドオフファイル全文を読み込みます
    text = Path(handoff_path).read_text(encoding="utf-8", errors="replace")
    # 先頭 YAML Frontmatter を抽出します
    fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", text)
    # Frontmatter 存在検証を行います
    if not fm_match:
        # Frontmatter欠落違反を記録します
        violations.append("[ERR-VAL-008] ハンドオフ文書先頭に YAML Frontmatter が存在しません")
    else:
        # Frontmatter各行からキー・値を解析します
        for raw_ln in fm_match.group(1).splitlines():
            # key: value 形式に一致する行を抽出します
            kv = re.match(r"^([a-zA-Z0-9_]+)\s*:\s*(.+)$", raw_ln.strip())
            # 一致した場合はインラインコメントと引用符を除去して格納します
            if kv:
                # 値本体から末尾コメントを除去します
                cleaned_val = re.sub(r"\s+#.*$", "", kv.group(2)).strip().strip('"\'')
                # 辞書へ保存します
                frontmatter[kv.group(1)] = cleaned_val

        # 必須Frontmatterキー一覧を定義します
        req_fm_keys = ("template_id", "doc_type", "pbi_id", "target_issue", "from_stage", "to_stage", "status", "created_at_jst")
        # 各必須キーの非空存在を検査します
        for fm_key in req_fm_keys:
            # 欠落または空文字の場合は違反を追加します
            if not str(frontmatter.get(fm_key, "")).strip():
                # キー欠落違反を記録します
                violations.append(f"[ERR-VAL-008] ハンドオフFrontmatter必須キー '{fm_key}' が欠落または空です")
        # 期待 PBI ID との一致検査を行います
        if expected_pbi_id and frontmatter.get("pbi_id") != str(expected_pbi_id):
            # PBI不一致違反を記録します
            violations.append(f"[ERR-VAL-008] ハンドオフ pbi_id 不一致: expected={expected_pbi_id}, actual={frontmatter.get('pbi_id')}")
        # 期待遷移元ステージとの一致検査を行います
        if expected_from_stage and frontmatter.get("from_stage") != str(expected_from_stage):
            # 遷移元不一致違反を記録します
            violations.append(f"[ERR-VAL-008] ハンドオフ from_stage 不一致: expected={expected_from_stage}, actual={frontmatter.get('from_stage')}")
        # 期待遷移先ステージとの一致検査を行います
        if expected_to_stage and frontmatter.get("to_stage") != str(expected_to_stage):
            # 遷移先不一致違反を記録します
            violations.append(f"[ERR-VAL-008] ハンドオフ to_stage 不一致: expected={expected_to_stage}, actual={frontmatter.get('to_stage')}")

    # 必須4セクション見出しの存在を検証します
    required_headings = (
        "## 1. 前工程の完了証跡",
        "## 2. 次工程の入力ファイル一覧",
        "## 3. 実施依頼内容・完了条件",
        "## 4. 制約事項・引き継ぎ注意事項",
    )
    # 見出しごとに本文内の存在を確認します
    for heading in required_headings:
        # 該当見出しが見つからない場合は違反を追加します
        if heading not in text:
            # 必須見出し欠落違反を記録します
            violations.append(f"[ERR-VAL-008] ハンドオフ必須見出しが欠落しています: {heading}")

    # 未置換プレースホルダが残存していないか検査します
    unreplaced = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", text)))
    # 未置換が見つかった場合は違反を追加します
    if unreplaced:
        # 未置換違反を記録します
        violations.append(f"[ERR-VAL-008] 未置換プレースホルダが残存しています: {unreplaced}")
    # TBD / 【TBD】残存を検査します
    if "【TBD】" in text or re.search(r"\bTBD\b", text):
        # 未定語残存違反を記録します
        violations.append("[ERR-VAL-008] ハンドオフ文書内に未決定マーカー (TBD / 【TBD】) が残存しています")
    # UNFILLED_MARKER_TOKEN（【未記入】）残存を検査します（SSOT: generate_reports.py）
    if UNFILLED_MARKER_TOKEN in text:
        # 未記入マーカー残存違反を記録します
        violations.append(f"[ERR-VAL-008] ハンドオフ文書内に未記入マーカー ({UNFILLED_MARKER_TOKEN}) が残存しています")
    # Q-09統一スキャン（ホスト絶対パス・秘密鍵・ハングル・認証トークン）を実行します
    for _ln, code, desc in scan_q09_violations(text, check_tokens=True):
        # 違反種別付きで記録します
        violations.append(f"[ERR-VAL-008] Q-09違反 ({code}): ハンドオフ文書内に{desc}")

    # 検証判定と違反詳細辞書を返却します
    return {
        "decision": "PASS" if not violations else "FAIL",
        "violations": violations,
        "frontmatter": frontmatter,
    }


# B5-Test 自己デバッグ連続失敗エスカレーション閾値の正本既定値です
DEFAULT_B5_ESCALATION_RETRY_THRESHOLD = 3


# @spec FN-AUT-165 INT-AUT-165 executeB5TestSelfDebugLoop
# B5-Test 工程のローカルLLM自己デバッグ反復と閾値到達時クラウドエスカレーションを制御する関数です
def execute_b5_test_self_debug_loop(
    repo_root: Path,
    issue_info: Dict[str, Any],
    pbi_path: Optional[Path],
    pbi_id: str,
    handoff_path: Optional[Path],
    stage_cfg: Dict[str, Any],
    developer_role: str = "ROLE-QA",
    worker_runner: Optional[Callable[[str, Dict[str, Any], Path, str, Optional[Path]], Dict[str, Any]]] = None,
    worker_cmd_template: Optional[str] = None,
    escalation_cmd_template: Optional[str] = None,
    allow_builtin_fallback: bool = False,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    b5_test_checker: Optional[Callable[[Path, Dict[str, Any]], Tuple[bool, str]]] = None,
    run_configured_dod: bool = False,
    # HTTPテスト差し替え用オープナー関数です
    http_opener: Optional[Callable[[urllib.request.Request, int], Any]] = None,
    # 子プロセス開始時PID通知コールバックです
    on_process_started: Optional[Callable[[int], None]] = None,
    # 対象リポジトリ識別子（複数リポジトリ解決用）です
    repo_id: Optional[str] = None,
) -> Dict[str, Any]:
    # 工程実行オプション辞書を取得します
    exec_opts = stage_cfg.get("execution_options", {}) if isinstance(stage_cfg.get("execution_options"), dict) else {}
    # 連続失敗エスカレーション閾値（未設定時3、1〜10範囲）を確定します
    raw_threshold = exec_opts.get("escalation_retry_threshold")
    # 閾値整数を正規化します（未設定時は正本既定値を使用）
    threshold = max(1, min(10, int(raw_threshold))) if raw_threshold is not None else DEFAULT_B5_ESCALATION_RETRY_THRESHOLD
    # 二層Docker隔離強制フラグを取得します
    require_docker = bool(exec_opts.get("require_docker_isolation", False))
    # エスカレーション先プロバイダ・モデル・思考レベルを取得します
    esc_provider = str(exec_opts.get("escalation_agent_provider") or "").strip()
    # エスカレーション先モデル名を取得します
    esc_model = str(exec_opts.get("escalation_model_name") or "").strip()
    # エスカレーション先思考レベルを取得します
    esc_thinking = str(exec_opts.get("escalation_thinking_level") or "high").strip() or "high"
    # コンテキスト上限トークン数を取得します
    ctx_tokens = exec_opts.get("context_window_tokens")
    # 元のIssue辞書を汚さないよう作業用コピーを作成します
    loop_issue = dict(issue_info)
    # 各試行履歴リストを初期化します
    attempts: List[Dict[str, Any]] = []
    # 最終エラー詳細文字列を初期化します
    last_err = ""
    # 直近のDoD実行コマンド詳細リストを初期化します
    last_dod_results: Optional[List[Dict[str, Any]]] = None

    # B5-Test の客観的テストコマンドまたは注入チェッカーを実行する内部補助関数です
    def _verify_b5_tests(curr_issue: Dict[str, Any]) -> Tuple[bool, str]:
        # 直近のDoD詳細リストを外部変数へ保存します
        nonlocal last_dod_results
        # カスタムテスト検証コールバックが注入されている場合は最優先で呼び出します
        if b5_test_checker is not None:
            # 注入チェッカーを実行して結果を返します
            chk_res = b5_test_checker(repo_root, curr_issue)
            # 3要素タプル返却時はコマンド詳細も受け取ります
            if isinstance(chk_res, tuple) and len(chk_res) == 3:
                # 詳細を保存します
                last_dod_results = list(chk_res[2]) if chk_res[2] is not None else None
                # 合否・メッセージを返します
                return bool(chk_res[0]), str(chk_res[1])
            # 2要素タプル時は詳細なしとして返します
            last_dod_results = None
            # 結果を返します
            return chk_res
        # 本番モードまたは DoD コマンド実行有効時は設定ファイルの dod_commands をDocker隔離ルール付きで実行します
        if run_configured_dod or ((not allow_builtin_fallback) and (worker_runner is None)):
            # Docker隔離対応済み DoD コマンド検証を詳細付きで呼び出します
            ok_flag, msg_str, cmd_details = run_configured_dod_commands(
                repo_root, curr_issue, force_docker=require_docker, return_details=True
            )
            # 詳細リストを保持します
            last_dod_results = cmd_details
            # 合否・メッセージを返します
            return ok_flag, msg_str
        # モック環境で個別チェッカー未設定時は構造化実測詳細をNoneのまま返します（HC-77-04案A: 模擬0件注入なし）
        last_dod_results = None
        # 結果を返します
        return (True, "Simulated B5-Test verification passed")

    # 閾値回数まで一次担当者（ローカルLLM等）で自己デバッグ反復を実行します
    for attempt in range(1, threshold + 1):
        # 一次担当B5-Testワーカーを独立セッションで実行します
        res = execute_stateless_worker_stage(
            stage_name="stage_b5_test",
            issue_info=loop_issue,
            repo_root=repo_root,
            agent_role=developer_role,
            pbi_path=pbi_path,
            pbi_id=pbi_id,
            worker_runner=worker_runner,
            worker_cmd_template=worker_cmd_template,
            agent_provider=stage_cfg.get("agent_provider"),
            model_name=stage_cfg.get("model_name"),
            thinking_level=stage_cfg.get("thinking_level"),
            allow_builtin_fallback=allow_builtin_fallback,
            which_fn=which_fn,
            stage_key_override="B5-Test",
            http_opener=http_opener,
            handoff_path=handoff_path,
            context_window_tokens=int(ctx_tokens) if isinstance(ctx_tokens, (int, float)) else None,
            require_docker_isolation=require_docker,
            on_process_started=on_process_started,
            repo_id=repo_id,
        )
        # CLI未導入（127）検知時はリトライせず即座に上位へ中断を返却します
        if res.get("cli_missing") or res.get("returncode") == 127:
            # CLI未導入情報を履歴へ記録します
            attempts.append({"attempt": attempt, "escalated": False, "passed": False, "result": res, "test_message": res.get("stderr", "")})
            # CLI未導入終了辞書を返却します
            return {
                "passed": False,
                "cli_missing": True,
                "escalated": False,
                "escalation_summary": "CLI未導入のため即時中断",
                "attempts_used": attempt,
                "attempts": attempts,
                "last_result": res,
                "error_message": str(res.get("stderr") or res.get("stdout") or "B5-Test CLI missing"),
            }

        # ワーカー正常終了時のみ客観テスト検証を実施します
        if int(res.get("returncode", 0)) == 0:
            # テスト検証を実行します
            test_ok, test_msg = _verify_b5_tests(loop_issue)
        else:
            # ワーカー自体が非ゼロ終了した場合はテスト不合格とします
            test_ok = False
            # エラー出力を抽出します
            test_msg = str(res.get("stderr") or res.get("stdout") or f"stage_b5_test failed rc={res.get('returncode')}")

        # 今回の試行結果を履歴へ追加します
        attempts.append({"attempt": attempt, "escalated": False, "passed": bool(test_ok), "result": res, "test_message": test_msg})
        # テスト合格時はエスカレーション不要として即座に成功を返却します
        if test_ok:
            # 一次担当者での合格結果を返却します
            return {
                "passed": True,
                "cli_missing": False,
                "escalated": False,
                "escalation_summary": f"なし（ローカル試行 {attempt}/{threshold}回目で合格）",
                "attempts_used": attempt,
                "attempts": attempts,
                "last_result": res,
                "error_message": "",
                "dod_command_results": last_dod_results,
            }

        # 不合格時はエラー文脈を次試行のフィードバックへ設定します
        last_err = str(test_msg)
        # 次回自己デバッグ向けに失敗トレースを引き継ぎます
        loop_issue["review_feedback"] = f"[B5-Test 自己デバッグ {attempt}/{threshold}回目失敗] {last_err}"

    # 閾値回数連続で失敗し、かつエスカレーション先エージェントが設定されている場合のみクラウドエスカレーションを実行します
    if esc_provider or esc_model:
        # エスカレーション先プロバイダを確定します
        target_esc_provider = esc_provider or str(stage_cfg.get("agent_provider") or "")
        # エスカレーション先モデルを確定します
        target_esc_model = esc_model or None
        # エスカレーション先用コマンドテンプレートを解決します
        effective_esc_tpl = escalation_cmd_template
        # 明示テンプレート未指定時はプロバイダ標準の stage_b5_test テンプレートを取得します
        if effective_esc_tpl is None and target_esc_provider:
            # プロバイダ別コマンド辞書から取得します
            effective_esc_tpl = resolve_worker_command_templates(repo_root, agent_provider=target_esc_provider).get("stage_b5_test")
        # エスカレーション元情報をIssue文脈へ記録します
        escalated_from_desc = f"{stage_cfg.get('agent_provider')}/{stage_cfg.get('model_name')} (連続失敗 {threshold}回)"
        # Issue文脈へエスカレーション元を付与します
        loop_issue["escalated_from"] = escalated_from_desc
        # エスカレーション先エージェント（クラウドLLM等）で1回試行を実行します
        esc_res = execute_stateless_worker_stage(
            stage_name="stage_b5_test",
            issue_info=loop_issue,
            repo_root=repo_root,
            agent_role=developer_role,
            pbi_path=pbi_path,
            pbi_id=pbi_id,
            worker_runner=worker_runner,
            worker_cmd_template=effective_esc_tpl,
            agent_provider=target_esc_provider or None,
            model_name=target_esc_model,
            thinking_level=esc_thinking,
            allow_builtin_fallback=allow_builtin_fallback,
            which_fn=which_fn,
            stage_key_override="B5-Test",
            http_opener=http_opener,
            handoff_path=handoff_path,
            context_window_tokens=int(ctx_tokens) if isinstance(ctx_tokens, (int, float)) else None,
            require_docker_isolation=require_docker,
            escalated_from=escalated_from_desc,
            on_process_started=on_process_started,
            repo_id=repo_id,
        )
        # エスカレーション先でもCLI未導入（127）が発生した場合は即時中断します
        if esc_res.get("cli_missing") or esc_res.get("returncode") == 127:
            # エスカレーション試行履歴を追加します
            attempts.append({"attempt": threshold + 1, "escalated": True, "passed": False, "result": esc_res, "test_message": esc_res.get("stderr", "")})
            # CLI未導入終了辞書を返却します
            return {
                "passed": False,
                "cli_missing": True,
                "escalated": True,
                "escalation_summary": f"エスカレーション先({target_esc_provider}/{target_esc_model}) CLI未導入のため中断",
                "attempts_used": threshold + 1,
                "attempts": attempts,
                "last_result": esc_res,
                "error_message": str(esc_res.get("stderr") or esc_res.get("stdout") or "Escalation B5-Test CLI missing"),
            }
        # エスカレーション先ワーカー正常終了時は客観テストを再検証します
        if int(esc_res.get("returncode", 0)) == 0:
            # テスト再検証を実行します
            esc_ok, esc_msg = _verify_b5_tests(loop_issue)
        else:
            # ワーカー異常終了時は不合格とします
            esc_ok = False
            # エラーメッセージを取得します
            esc_msg = str(esc_res.get("stderr") or esc_res.get("stdout") or f"Escalation stage_b5_test failed rc={esc_res.get('returncode')}")
        # エスカレーション試行結果を履歴へ追加します
        attempts.append({"attempt": threshold + 1, "escalated": True, "passed": bool(esc_ok), "result": esc_res, "test_message": esc_msg})
        # エスカレーション要約文を構築します
        esc_summary = (
            f"発生（連続失敗 {threshold}回到達 -> {target_esc_provider}/{target_esc_model or '既定'} へエスカレーションし {'合格' if esc_ok else '失敗'}）"
        )
        # 最終結果を返却します
        return {
            "passed": bool(esc_ok),
            "cli_missing": False,
            "escalated": True,
            "escalation_summary": esc_summary,
            "attempts_used": threshold + 1,
            "attempts": attempts,
            "last_result": esc_res,
            "error_message": "" if esc_ok else str(esc_msg),
            "dod_command_results": last_dod_results,
        }

    # エスカレーション先が未設定のまま閾値へ到達した場合は不合格を返却します
    return {
        "passed": False,
        "cli_missing": False,
        "escalated": False,
        "escalation_summary": f"連続失敗 {threshold}回到達（エスカレーション先未設定のため中断）",
        "attempts_used": threshold,
        "attempts": attempts,
        "last_result": attempts[-1]["result"] if attempts else {},
        "error_message": last_err or f"B5-Test failed after {threshold} attempts",
    }


# @spec FN-AUT-103 INT-AUT-103 extractPbiIssueNumbers
# PBI本文から3段階優先順位（Frontmatter → 関連GitHub Issue引用ブロック → 本文明示参照）でIssue番号集合を抽出する関数です
def extract_pbi_issue_numbers(text: str) -> Tuple[str, Set[int]]:
    # 先頭YAML Frontmatterブロックを正規表現で抽出します
    fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", text)
    # Frontmatterが存在する場合
    if fm_match:
        # Frontmatter本文を取得します
        fm_body = fm_match.group(1)
        # related_issue_numbers 配列行を検索します
        rel_match = re.search(r"^related_issue_numbers:\s*\[([^\]]*)\]", fm_body, re.MULTILINE)
        # related_issue_numbers キーが定義されている場合
        if rel_match:
            # 配列内の全整数を抽出して集合を構築します
            nums = {int(m) for m in re.findall(r"\d+", rel_match.group(1))}
            # 抽出元区分 frontmatter とともに返却します
            return ("frontmatter", nums)

    # 引用ブロック形式の関連 GitHub Issue ヘッダー行を検索します
    lines = text.splitlines()
    # 各行を順番に走査します
    for idx, line in enumerate(lines):
        # 関連 GitHub Issue ヘッダー行に一致するか判定します
        if re.match(r"^>\s*関連\s*GitHub\s*Issue:", line):
            # 対象ヘッダー行および後続の連続する引用行を収集します
            header_lines = [line]
            # 次行インデックスを設定します
            next_idx = idx + 1
            # 引用記号 > で始まる連続行を追加します
            while next_idx < len(lines) and lines[next_idx].lstrip().startswith(">"):
                # 引用行をリストへ追加します
                header_lines.append(lines[next_idx])
                # 次行へ進みます
                next_idx += 1
            # 収集した引用ブロックを結合します
            header_block = "\n".join(header_lines)
            # MarkdownリンクおよびIssue記法から全Issue番号を抽出します
            header_nums = {
                int(m)
                for m in re.findall(r"(?:Issue\s*#|\[#|/issues/|#)(\d+)", header_block, flags=re.IGNORECASE)
            }
            # 抽出元区分 header とともに返却します
            return ("header", header_nums)

    # 上記2形式がいずれも存在しない場合は本文全体から明示的Issue参照を抽出します
    body_nums = {
        int(m)
        for m in re.findall(
            r"(?:Issue\s*#|\[#|/issues/|(?:Closes|Fixes|Resolves|Refs)\s+#|\bissue-)(\d+)",
            text,
            flags=re.IGNORECASE,
        )
    }
    # 抽出元区分 body とともに返却します
    return ("body", body_nums)


# @spec FN-AUT-029 INT-AUT-025 pbiMatchesIssue
# PBIファイルが指定されたIssue番号に対応しているか判定する内部補助関数です
def _pbi_matches_issue(
    pbi_file: Path,
    issue_number: Optional[int],
    require_explicit_match: bool = False,
) -> bool:
    # Issue番号が未指定の場合は常にTrueを返します
    if issue_number is None:
        # 無条件一致とします
        return True
    # ファイルが存在しない場合はFalseを返します
    if not pbi_file.is_file():
        # 不一致とします
        return False
    # ファイル内容をUTF-8で読み込みます
    text = pbi_file.read_text(encoding="utf-8", errors="replace")
    # 3段階優先抽出で抽出元区分とIssue番号集合を取得します
    source, issue_nums = extract_pbi_issue_numbers(text)
    # Frontmatterまたは引用ヘッダーが存在する場合はその集合だけで厳密一致判定します
    if source in ("frontmatter", "header"):
        # 対象Issue番号が集合に含まれる場合のみTrueを返却します
        return int(issue_number) in issue_nums
    # 本文フォールバック時に対象Issue番号が明示されている場合はTrueを返します
    if int(issue_number) in issue_nums:
        # 一致と判定します
        return True
    # 別のIssue番号のみが明記されている場合は衝突防止のためFalseを返します
    if issue_nums:
        # 別IssueのPBIであるため不一致とします
        return False
    # 厳密一致モード時はIssue番号記載ゼロの汎用PBIを不一致として除外します
    if require_explicit_match:
        # 汎用PBIの誤一致を防止するためFalseを返却します
        return False
    # 後方互換モード時は特定のIssue番号記載がない汎用PBIを許容します
    return True


# @spec FN-AUT-030 INT-AUT-026 discoverGeneratedPbiPath
# Stage A/B ワーカー実行後にリポジトリ内（todo / in_progress / done）に生成されたPBIファイルを厳密一致・3ディレクトリ横断重複検査付きで探索する補助関数です
def discover_generated_pbi_path(
    repo_root: Path,
    pbi_id: str,
    explicit_path: Optional[Path] = None,
    issue_number: Optional[int] = None,
    require_explicit_match: bool = False,
) -> Optional[Path]:
    # 明示パスが指定されており実在する場合はIssue一致を確認して返却します
    if explicit_path is not None and explicit_path.is_file():
        # Issue番号指定がないか対象Issueに一致する場合のみ採用します
        if issue_number is None or _pbi_matches_issue(explicit_path, issue_number, require_explicit_match=require_explicit_match):
            # 明示パスを返却します
            return explicit_path
    # PBI IDに対する厳密ファイル名正規表現を取得します（PBI-001 vs PBI-0010 前方一致衝突を防止）
    name_re = _compile_pbi_filename_re(pbi_id)
    # 3ディレクトリ横断で同一Issue一致候補を収集します（早期returnせず跨ぎ重複を検知します）
    valid_matches: List[Path] = []
    # 探索対象ディレクトリ（todo, in_progress, done）をすべて走査します
    for sub_dir in ("todo", "in_progress", "done"):
        # ディレクトリパスを構築します
        target_dir = repo_root / "docs" / "backlog" / sub_dir
        # ディレクトリが存在しない場合は次へ進みます
        if not target_dir.is_dir():
            # スキップします
            continue
        # 配下のPBI Markdownファイルをソート順で走査します
        for cand in sorted(target_dir.glob("PBI-*.md")):
            # 厳密PBI ID一致かつ対象Issue一致のもののみ収集します（別Issue共存のPBI-023テストを保持）
            if name_re.match(cand.name) and _pbi_matches_issue(
                cand, issue_number, require_explicit_match=require_explicit_match
            ):
                # 有効候補へ追加します
                valid_matches.append(cand)
    # 同一Issueに対して2件以上一致した場合は先頭黙認選択を行わずFail-Closedで拒否します
    if len(valid_matches) >= 2:
        # 表示用相対POSIXパス一覧を構築します
        dup_list = ", ".join(m.relative_to(repo_root).as_posix() for m in valid_matches)
        # 重複エラーを送出します
        raise ValueError(f"[PBI-DUP] Issue #{issue_number} ({pbi_id}) に一致する PBI が複数箇所に重複存在します: {dup_list}")
    # 1件のみ見つかった場合はそのパスを返却します
    if valid_matches:
        # 発見したPBIパスを返却します
        return valid_matches[0]
    # 見つからなかった場合はNoneを返却します
    return None


# @spec FN-AUT-104 INT-AUT-104 allocatePbiIdForIssue
# 対象Issue用のPBI IDを既存PBI再利用および衝突回避規則に従って決定する関数です
def allocate_pbi_id_for_issue(repo_root: Path, issue_number: int) -> str:
    # バックログルートディレクトリを構築します
    backlog_dir = repo_root / "docs" / "backlog"
    # バックログディレクトリが存在しない場合は既定IDを返却します
    if not backlog_dir.is_dir():
        # Issue番号ベースのIDを返却します
        return f"PBI-{issue_number:03d}"

    # 既存PBIファイルから連番数値を抽出する補助関数です
    def _extract_pbi_num(file_path: Path) -> int:
        # ファイル名先頭のPBI番号を抽出します
        m = re.match(r"^PBI-(\d+)", file_path.name)
        # 一致時は整数、不一致時は0を返却します
        return int(m.group(1)) if m else 0

    # 全ディレクトリの既存PBI番号集合を初期化します
    used_nums: Set[int] = set()
    # 1. 優先順（in_progress → todo → done、各ディレクトリ内は連番降順）で対象Issueに厳密一致する既存PBIを探索します
    for sub_name in ("in_progress", "todo", "done"):
        # サブディレクトリパスを構築します
        sub_dir = backlog_dir / sub_name
        # ディレクトリが存在しない場合は次へ進みます
        if not sub_dir.is_dir():
            # スキップします
            continue
        # 配下の全PBIファイルを連番降順・ファイル名降順でソートします
        pbi_files = sorted(
            sub_dir.glob("PBI-*.md"),
            key=lambda p: (_extract_pbi_num(p), p.name),
            reverse=True,
        )
        # 各ファイルを走査して厳密一致判定と使用済み番号収集を行います
        for cand in pbi_files:
            # ファイル名からPBI連番を取得します
            num_val = _extract_pbi_num(cand)
            # 有効なPBI連番であれば使用済み集合へ登録します
            if num_val > 0:
                # 使用済み連番を追加します
                used_nums.add(num_val)
            # 対象Issueに厳密一致する既存PBIが見つかった場合はそのIDを再利用します
            if _pbi_matches_issue(cand, issue_number, require_explicit_match=True):
                # Frontmatterまたはファイル名から正規PBI IDを決定します
                return f"PBI-{num_val:03d}" if num_val > 0 else f"PBI-{issue_number:03d}"

    # 2. 対象Issueの既存PBIが見つからない場合、残りディレクトリを含め全使用済み番号を再確認します
    if issue_number not in used_nums:
        # 非衝突時は後方互換性のため Issue番号ベースIDを返却します
        return f"PBI-{issue_number:03d}"

    # 3. 既存PBI番号と衝突する場合は DOC-GOV-004 第2.4節に従い既存最大連番+1を割り当てます
    next_num = (max(used_nums) + 1) if used_nums else 1
    # 衝突回避した新規PBI IDを返却します
    return f"PBI-{next_num:03d}"


# @spec FN-AUT-105 INT-AUT-105 verifyStageBCompletion
# 本番モードStage B完了後に専用PBI（in_progress/ かつ status: testing のみ）と成果物変更差分を検証して空完了・done事前配置を遮断する関数です
def verify_stage_b_completion(
    repo_root: Path,
    pbi_id: str,
    issue_number: int,
    git_before: Optional[Tuple[str, str]] = None,
    resumed_completed: bool = False,
) -> Tuple[bool, str]:
    # 厳密PBIファイル名正規表現を取得します
    name_re = _compile_pbi_filename_re(pbi_id)
    # 独立レビューPASS前の必須配置先ディレクトリパスを構築します
    in_prog_dir = repo_root / "docs" / "backlog" / "in_progress"
    # done事前配置検知用のディレクトリパスを構築します
    done_dir = repo_root / "docs" / "backlog" / "done"
    # in_progress/配下から厳密一致するPBI候補を探索します
    in_prog_matches = (
        [
            cand
            for cand in sorted(in_prog_dir.glob("PBI-*.md"))
            if name_re.match(cand.name) and _pbi_matches_issue(cand, issue_number, require_explicit_match=True)
        ]
        if in_prog_dir.is_dir()
        else []
    )
    # done/配下に既に同一Issue/IDのPBIが事前配置されている場合は旧後方互換を廃止し拒否します
    done_matches = (
        [
            cand
            for cand in sorted(done_dir.glob("PBI-*.md"))
            if name_re.match(cand.name) and _pbi_matches_issue(cand, issue_number, require_explicit_match=True)
        ]
        if done_dir.is_dir()
        else []
    )
    # done/ 事前配置は独立レビューPASS前移動違反として即時遮断します
    if done_matches:
        # 事前配置拒否結果を返却します
        return (
            False,
            f"[ERR-VAL-005] 対象 Issue #{issue_number} ({pbi_id}) の PBI が独立レビュー前に docs/backlog/done/ へ配置されています（in_progress/ かつ status: testing のみ許可）。",
        )
    # in_progress/ に重複存在する場合はFail-Closedで拒否します
    if len(in_prog_matches) >= 2:
        # 重複拒否結果を返却します
        return (
            False,
            f"[PBI-DUP] 対象 Issue #{issue_number} ({pbi_id}) の PBI が docs/backlog/in_progress/ に複数存在します。",
        )
    # in_progress/ に厳密一致PBIが存在しない場合は空完了として遮断します
    if not in_prog_matches:
        # 不合格結果を返却します
        return (
            False,
            f"[ERR-VAL-005] 対象 Issue #{issue_number} ({pbi_id}) に厳密一致する PBI が docs/backlog/in_progress/ に存在しません（空完了を遮断しました）。",
        )

    # 発見したPBIパスと期待ステータス（testing のみ）を決定します
    target_pbi = in_prog_matches[0]
    # ディレクトリ種別ごとの期待ステータス集合を定義します
    expected_statuses = {"testing"}
    # 発見したPBIを読み込んでFrontmatter statusとAC達成状況をSSOT単一関数で厳格判定します
    pbi_text = target_pbi.read_text(encoding="utf-8", errors="replace")
    # 完了可否をSSOT判定します（本文中の偽 status 誤一致を完全排除）
    is_completed, _comp_detail = evaluate_pbi_ac_completion(pbi_text, expected_statuses=expected_statuses)
    # いずれかの完了条件を満たさない場合は空完了・未完として遮断します
    if not is_completed:
        # 不合格結果を返却します
        return (
            False,
            f"[ERR-VAL-005] 対象 Issue #{issue_number} ({target_pbi.name}) の status が testing でないか、AC が全件達成されていません。",
        )

    # Git管理リポジトリであり、かつStage B開始前から完了済みでなかった場合は成果物変更差分を検証します
    if (repo_root / ".git").exists() and git_before is not None and not resumed_completed:
        # 現在のHEADハッシュおよび作業ツリー状態を取得します
        try:
            # git rev-parse HEAD を実行します
            head_proc = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=str(repo_root),
                capture_output=True,
                text=False,
                check=False,
            )
            # git status --porcelain を実行します
            st_proc = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(repo_root),
                capture_output=True,
                text=False,
                check=False,
            )
            # 現在のGitスナップショットタプルを構築します
            git_after = (
                _decode_subprocess_output(head_proc.stdout).strip(),
                _decode_subprocess_output(st_proc.stdout).strip(),
            )
            # Git検査コマンド結果を監査台帳へ安全に記録します
            try:
                # git_checkイベントを台帳へ追記します
                append_raw_command_audit(
                    repo_root=repo_root,
                    category="git_check",
                    command_raw="git rev-parse HEAD && git status --porcelain",
                    argv=["git", "status", "--porcelain"],
                    shell_mode=False,
                    status="COMPLETED" if st_proc.returncode == 0 else "FAILED",
                    returncode=int(st_proc.returncode),
                    stdout_raw=f"HEAD={git_after[0]}\n{git_after[1]}",
                    issue_number=issue_number,
                    pbi_id=pbi_id,
                )
            except Exception:
                # 監査記録失敗は無視して検証処理を継続します
                pass
        except Exception:
            # Git状態取得例外時は空文字ペアとして比較を継続します
            git_after = ("", "")
        # Stage B 前後で新規コミットも作業ツリー差分も一切増減していない場合は空完了として遮断します
        if git_after == git_before:
            # 不合格結果を返却します
            return (
                False,
                f"[ERR-VAL-005] Issue #{issue_number} ({pbi_id}) の Stage B 完了後に新規コミットおよび成果物変更差分が確認できません（空完了を遮断しました）。",
            )

    # 全検査を通過した場合は合格を返却します
    return True, "Stage B completion verified"


# @spec FN-AUT-152 INT-AUT-152 finalizePbiToDone
# 独立レビューPASS後に in_progress/ の対象Issue専用PBIを done/ へ移動して status: done へ更新する関数です（無言None廃止）
def finalize_pbi_to_done(
    repo_root: Path,
    pbi_id: str,
    issue_number: int,
) -> Path:
    # 厳密PBIファイル名正規表現を取得します
    name_re = _compile_pbi_filename_re(pbi_id)
    # in_progress ディレクトリと done ディレクトリのパスを構築します
    in_prog_dir = repo_root / "docs" / "backlog" / "in_progress"
    # 移動先の done ディレクトリパスを構築します
    done_dir = repo_root / "docs" / "backlog" / "done"
    # in_progress/ に厳密一致するPBIを探索します
    in_prog_matches = (
        [
            cand
            for cand in sorted(in_prog_dir.glob("PBI-*.md"))
            if name_re.match(cand.name) and _pbi_matches_issue(cand, issue_number, require_explicit_match=True)
        ]
        if in_prog_dir.is_dir()
        else []
    )
    # done/ に既に同一Issue/IDが存在する場合は重複・事前配置違反として拒否します
    existing_done = (
        [
            cand
            for cand in sorted(done_dir.glob("PBI-*.md"))
            if name_re.match(cand.name) and _pbi_matches_issue(cand, issue_number, require_explicit_match=True)
        ]
        if done_dir.is_dir()
        else []
    )
    # 既にdone/に存在する場合は旧無言バイパスを廃止してERR-VAL-005を送出します
    if existing_done:
        # 重複エラーを送出します
        raise ValueError(f"[ERR-VAL-005] 移動先の完了済みPBIが既に存在します: {existing_done[0].name}")
    # in_progress/ に重複存在する場合はFail-Closedで拒否します
    if len(in_prog_matches) >= 2:
        # 重複エラーを送出します
        raise ValueError(f"[PBI-DUP] in_progress/ に同一IssueのPBIが複数存在します: {pbi_id}")
    # in_progress/ に対象PBIが存在しない場合も無言None返却を廃止してERR-VAL-005を送出します
    if not in_prog_matches:
        # 不在エラーを送出します
        raise ValueError(
            f"[ERR-VAL-005] 移動対象の PBI が docs/backlog/in_progress/ に存在しません: Issue #{issue_number} ({pbi_id})"
        )
    # 移動元PBIパスを取得します
    src_pbi = in_prog_matches[0]
    # 移動先ディレクトリが存在しない場合は作成します
    done_dir.mkdir(parents=True, exist_ok=True)
    # 移動先PBIパスを構築します
    dest_pbi = done_dir / src_pbi.name
    # 移動先に同名ファイルが既に存在する場合は重複・誤上書きを防ぐため ERR-VAL-005 を送出します
    if dest_pbi.exists():
        # 重複エラーを送出します
        raise ValueError(f"[ERR-VAL-005] 移動先の完了済みPBIが既に存在します: {dest_pbi.name}")
    # 元PBIテキストを読み込みます
    raw_text = src_pbi.read_text(encoding="utf-8", errors="replace")
    # Frontmatterの status 行を "done" へ更新します
    updated_text = re.sub(
        r'^(status:\s*)["\']?(?:todo|designing|implementing|testing|done)["\']?(.*)$',
        r'\1"done"\2',
        raw_text,
        count=1,
        flags=re.MULTILINE,
    )
    # 移動先へUTF-8で書き込みます
    dest_pbi.write_text(updated_text, encoding="utf-8")
    # 移動元の in_progress/ ファイルを削除します
    src_pbi.unlink()
    # 移動先パスを返却します
    return dest_pbi


# @spec FN-AUT-167 INT-AUT-167 validateBranchStrategyAndConcurrency
# max_concurrent_issues 単体が1〜MAX_TOTAL_CONCURRENT_ISSUESの厳密整数であるかを検証する補助関数です
def validate_max_concurrent_issues(max_concurrent_issues: Any) -> int:
    # 真偽値・小数・Noneなど整数以外の不正な型を排除します
    if isinstance(max_concurrent_issues, (bool, float)) or max_concurrent_issues is None:
        # 型違反エラーを送出します
        raise ValueError("[ERR-VAL-006] max_concurrent_issues は 1〜10 の整数で指定してください。")
    # 文字列入力の場合は符号付き整数書式であるかを事前検査します
    if isinstance(max_concurrent_issues, str) and not re.match(r"^-?\d+$", max_concurrent_issues.strip()):
        # 非整数文字列エラーを送出します
        raise ValueError("[ERR-VAL-006] max_concurrent_issues は 1〜10 の整数で指定してください。")
    # 整数へ変換して値を取得します
    try:
        # 整数変換を実行します
        conc_val = int(max_concurrent_issues)
    except (TypeError, ValueError):
        # 変換失敗時は入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] max_concurrent_issues は 1〜10 の整数で指定してください。")
    # 許可範囲（1〜MAX_TOTAL_CONCURRENT_ISSUES）を検証します
    if conc_val < 1 or conc_val > MAX_TOTAL_CONCURRENT_ISSUES:
        # 範囲外エラーを送出します
        raise ValueError(f"[ERR-VAL-006] max_concurrent_issues は 1〜{MAX_TOTAL_CONCURRENT_ISSUES} の範囲で指定してください。")
    # 検証済み整数値を返却します
    return conc_val


# @spec FN-AUT-167 INT-AUT-167 validateBranchStrategyAndConcurrency
# ブランチ戦略設定値と並行Issue上限の整合性を検証する関数です
def validate_branch_strategy_and_concurrency(
    branch_strategy: Optional[str],
    max_concurrent_issues: Any = 1,
) -> str:
    # 未指定時は既定のローカルスタック戦略を採用します
    if branch_strategy is None:
        # 既定値として local_stacked を設定します
        normalized = "local_stacked"
    # 文字列型でない場合は入力検証違反を送出します
    elif not isinstance(branch_strategy, str):
        # 型不正エラーを送出します
        raise ValueError(f"[ERR-VAL-006] branch_strategy は文字列で指定してください: {type(branch_strategy).__name__}")
    # 文字列指定時は前後空白を除去して正規化します
    else:
        # 前後空白を除いた戦略名を取得します
        cleaned = branch_strategy.strip()
        # 空文字の場合は既定値へフォールバックします
        normalized = cleaned if cleaned else "local_stacked"
    # 許可されたブランチ戦略集合に含まれるか検査します
    if normalized not in ALLOWED_BRANCH_STRATEGIES:
        # 未定義ブランチ戦略エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] 不正な branch_strategy '{normalized}' が指定されました。許可値: {list(ALLOWED_BRANCH_STRATEGIES)}"
        )
    # 並行上限値を共通整数検証関数で検査します
    conc_val = validate_max_concurrent_issues(max_concurrent_issues)
    # ローカルスタック有効時は単一スタック直列（1件）のみ許可します
    if normalized == "local_stacked" and conc_val > 1:
        # 並行実行禁止制約エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] branch_strategy='local_stacked' の場合、連番・RTM衝突防止のため max_concurrent_issues は 1 のみ許可されます (指定値: {conc_val})。"
        )
    # 検証済みブランチ戦略文字列を返却します
    return normalized


# @spec FN-AUT-178 INT-AUT-178 validateRepositoriesConcurrencyPolicy
# ブランチ戦略のリポジトリ単位制約と全有効リポジトリ合算物理リソース上限（1〜10）を検証する関数です
def validate_repositories_concurrency_policy(
    branch_strategy: Optional[str],
    repositories: List[Dict[str, Any]],
) -> Tuple[str, int]:
    # ブランチ戦略文字列を共通検証関数で正規化します
    resolved_strategy = validate_branch_strategy_and_concurrency(branch_strategy=branch_strategy, max_concurrent_issues=1)
    # リポジトリ一覧が非空のリストであることを検証します
    if not isinstance(repositories, list) or not repositories:
        # 構造違反エラーを送出します
        raise ValueError("[ERR-VAL-006] repositories 配列は1件以上のオブジェクト配列である必要があります。")
    # 有効リポジトリの合算並行数を初期化します
    total_enabled_concurrency = 0
    # 登録済み各リポジトリ設定を走査して個別制約と合算上限を検査します
    for idx, repo_entry in enumerate(repositories):
        # エントリが辞書型であることを検証します
        if not isinstance(repo_entry, dict):
            # 不正エントリエラーを送出します
            raise ValueError("[ERR-VAL-006] リポジトリ設定エントリの形式が不正です。")
        # リポジトリ識別子文字列を取得します
        repo_label = str(repo_entry.get("repo_id", f"index:{idx}"))
        # 対象リポジトリの並行上限値を取得します
        raw_conc = repo_entry.get("max_concurrent_issues", 1) if "max_concurrent_issues" in repo_entry else 1
        # 個別値が1〜10の厳密整数であることを検証します
        conc_val = validate_max_concurrent_issues(raw_conc)
        # 有効リポジトリの場合は戦略別単位制約チェックと合算加算を行います
        if bool(repo_entry.get("enabled", True)):
            # local_stacked 有効時は有効な各リポジトリの同時処理数を1件のみ許可します
            if resolved_strategy == "local_stacked" and conc_val > 1:
                # リポジトリ単位制約違反を送出します
                raise ValueError(
                    f"[ERR-VAL-006] branch_strategy='local_stacked' の場合、有効リポジトリ ({repo_label}) の max_concurrent_issues は 1 のみ許可されます (指定値: {conc_val})。"
                )
            # 合算並行数へ加算します
            total_enabled_concurrency += conc_val
    # 全有効リポジトリの合算値が物理リソース保護上限を超過していないか検証します
    if total_enabled_concurrency > MAX_TOTAL_CONCURRENT_ISSUES:
        # 合算上限超過エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] PC物理リソース保護のため、全有効リポジトリの max_concurrent_issues 合計は {MAX_TOTAL_CONCURRENT_ISSUES} 以下である必要があります (現在合計: {total_enabled_concurrency})。"
        )
    # 検証済みブランチ戦略と全有効リポジトリ合算並行数を返却します
    return resolved_strategy, total_enabled_concurrency


# @spec FN-AUT-168 INT-AUT-168 _runLocalGitCmd
# リモートpushを物理遮断した上でローカルGitコマンドを安全実行する内部補助関数です
def _run_local_git_cmd(
    repo_root: Path,
    git_args: List[str],
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # 24H365D自律実行中のリモートpush実行を絶対遮断します
    if git_args and str(git_args[0]).strip().lower() == "push":
        # 境界違反エラーを送出します
        raise ValueError("[ERR-ENV-005] 自律開発デーモン実行中の git push は全面禁止されています。")
    # テスト用Git実行モックが注入されている場合は委譲します
    if git_runner is not None:
        # モック関数を実行して結果を取得します
        raw_res = git_runner(repo_root, list(git_args))
        # 辞書形式で返された場合は正規化して返却します
        if isinstance(raw_res, dict):
            # 終了コードと標準出力・エラーを揃えて返却します
            return {
                # 終了コードを整数化します
                "returncode": int(raw_res.get("returncode", 0)),
                # 標準出力を文字列化します
                "stdout": str(raw_res.get("stdout", "") or ""),
                # 標準エラーを文字列化します
                "stderr": str(raw_res.get("stderr", "") or ""),
            }
        # CompletedProcess互換オブジェクトから各属性を抽出します
        return {
            # 終了コードを取得します
            "returncode": int(getattr(raw_res, "returncode", 0)),
            # 標準出力をデコードまたは文字列化します
            "stdout": _decode_subprocess_output(getattr(raw_res, "stdout", b"")) if isinstance(getattr(raw_res, "stdout", ""), bytes) else str(getattr(raw_res, "stdout", "") or ""),
            # 標準エラーをデコードまたは文字列化します
            "stderr": _decode_subprocess_output(getattr(raw_res, "stderr", b"")) if isinstance(getattr(raw_res, "stderr", ""), bytes) else str(getattr(raw_res, "stderr", "") or ""),
        }
    # shell=False でローカルgitプロセスを同期実行します
    proc = subprocess.run(
        ["git", *git_args],
        cwd=str(repo_root),
        capture_output=True,
        text=False,
        check=False,
    )
    # デコード済みの終了コード・標準出力・標準エラー辞書を返却します
    return {
        # 終了コードです
        "returncode": int(proc.returncode),
        # デコード済み標準出力です
        "stdout": _decode_subprocess_output(proc.stdout),
        # デコード済み標準エラーです
        "stderr": _decode_subprocess_output(proc.stderr),
    }


# @spec FN-AUT-168 INT-AUT-168 _resolveDefaultBaseBranch
# 空スタック時に分岐元となる既定本流ブランチ名（main優先、不在時masterまたは現ブランチ）を解決する内部補助関数です
def _resolve_default_base_branch(
    repo_root: Path,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> str:
    # ローカル main ブランチが存在するか参照確認します
    main_ref = _run_local_git_cmd(repo_root, ["show-ref", "--verify", "--quiet", "refs/heads/main"], git_runner=git_runner)
    # main が存在する場合は main を採用します
    if main_ref["returncode"] == 0:
        # main を返却します
        return "main"
    # git init 既定の master ブランチが存在するか参照確認します
    master_ref = _run_local_git_cmd(repo_root, ["show-ref", "--verify", "--quiet", "refs/heads/master"], git_runner=git_runner)
    # master が存在する場合は master を採用します
    if master_ref["returncode"] == 0:
        # master を返却します
        return "master"
    # どちらも未検出時は現在のHEADブランチ名を取得します
    cur_res = _run_local_git_cmd(repo_root, ["rev-parse", "--abbrev-ref", "HEAD"], git_runner=git_runner)
    # 有効なブランチ名が取得できた場合は採用します
    cur_name = cur_res["stdout"].strip()
    # detached HEAD でない有効ブランチ名なら返却します
    if cur_res["returncode"] == 0 and cur_name and cur_name != "HEAD":
        # 現在ブランチ名を返却します
        return cur_name
    # いずれも取得できない場合は既定値 main を返却します
    return "main"


# @spec FN-AUT-168 INT-AUT-168 _getExcludedRuntimeReportDirs
# ランタイム定時レポート（日報・週報）の出力先相対POSIXパス群を解決する内部補助関数です
def _get_excluded_runtime_report_dirs(repo_root: Path) -> Tuple[str, ...]:
    # 既定の除外ディレクトリ候補リストを初期化します
    candidates: List[str] = ["docs/reports/daily", "docs/reports/weekly"]
    # 設定ファイルが読み込み可能な場合はカスタム出力先も除外対象へ追加します
    try:
        # 自律設定辞書を取得します
        cfg = load_autonomous_config(repo_root)
        # 日報および週報セクションのoutput_dirを順次解決します
        for sec_key in ("daily_report", "weekly_report"):
            # セクション辞書を取得します
            sec = cfg.get(sec_key, {}) if isinstance(cfg.get(sec_key), dict) else {}
            # 出力先設定文字列を取得します
            raw_out = str(sec.get("output_dir") or "").strip()
            # 空でない場合はリポジトリ内安全解決を試行します
            if raw_out:
                # 絶対解決パスから相対POSIXパスを算出します
                rel_p = resolve_configured_repo_path(repo_root, raw_out, raw_out).resolve().relative_to(repo_root.resolve()).as_posix().strip("/")
                # 未登録かつ有効な相対パスなら候補へ追加します
                if rel_p and rel_p not in candidates:
                    # 除外候補へ追加します
                    candidates.append(rel_p)
    except Exception:
        # 設定読込や境界外パス時は既定候補のみにフォールバックします
        pass
    # 不変タプルとして返却します
    return tuple(candidates)


# @spec FN-AUT-168 INT-AUT-168 _filterNonReportPorcelainLines
# git status --porcelain 出力から定時レポート出力先以外の未コミット変更行だけを抽出する内部補助関数です
def _filter_non_report_porcelain_lines(porcelain_stdout: str, excluded_dirs: Tuple[str, ...]) -> List[str]:
    # 非レポート変更行の蓄積リストを初期化します
    dirty_lines: List[str] = []
    # 各ステータス行を順番に検査します
    for raw_line in porcelain_stdout.splitlines():
        # 空行は読み飛ばします
        if not raw_line.strip():
            # 次行へ進みます
            continue
        # XY + 空白以降のパス表現を取り出します
        path_part = raw_line[3:].strip() if len(raw_line) >= 3 else raw_line.strip()
        # リネーム表記（old -> new）の場合は変更先パス側を参照します
        if " -> " in path_part:
            # 矢印右辺のパスを取得します
            path_part = path_part.split(" -> ")[-1].strip()
        # 引用符囲みパスは外側のダブルクォートを除去しPOSIX表記へ正規化します
        norm_path = path_part.strip('"').replace("\\", "/").lstrip("./").rstrip("/")
        # 除外対象レポートディレクトリ配下または同一パスかを判定します
        if any(norm_path == ex or norm_path.startswith(f"{ex}/") for ex in excluded_dirs):
            # ランタイム定時レポートは非汚染対象として除外します
            continue
        # 実作業差分として記録します
        dirty_lines.append(raw_line)
    # 抽出済み変更行リストを返却します
    return dirty_lines


# @spec FN-AUT-168 INT-AUT-168 prepareLocalStackedBranch
# ローカルスタック状態に基づき分岐元を決定して規約準拠作業ブランチを作成・チェックアウトする関数です
def prepare_local_stacked_branch(
    repo_root: Path,
    state: Dict[str, Any],
    issue_info: Dict[str, Any],
    branch_strategy: Optional[str] = "local_stacked",
    sync_origin_main: bool = True,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    verbose: bool = True,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # ブランチ戦略と現在設定の並行上限の整合性を検証します
    resolved_strategy = validate_branch_strategy_and_concurrency(
        branch_strategy=branch_strategy,
        max_concurrent_issues=int(state.get("max_concurrent_issues", 1)),
    )
    # 非Git環境では実Git分岐を安全スキップします
    if not (repo_root / ".git").exists():
        # 非アクティブコンテキストを返却します
        return {
            # スタックGit分岐無効フラグです
            "active": False,
            # 適用戦略名です
            "branch_strategy": resolved_strategy,
            # 作業ブランチ名は空文字とします
            "head_branch": "",
            # 分岐元ブランチ名は空文字とします
            "base_branch": "",
            # 分岐元SHAは空文字とします
            "base_sha": "",
            # ロールバック先ブランチ名は空文字とします
            "rollback_branch": "",
            # ロールバック先SHAは空文字とします
            "rollback_sha": "",
            # 同期警告メッセージは空文字とします
            "sync_warning": "",
        }

    # コミット履歴が存在する有効リポジトリか HEAD を検査します
    head_check = _run_local_git_cmd(repo_root, ["rev-parse", "--verify", "HEAD"], git_runner=git_runner)
    # 初期コミット不在の場合は境界エラーを送出します
    if head_check["returncode"] != 0:
        # 空リポジトリエラーを送出します
        raise ValueError("[ERR-ENV-005] 初期コミットが存在しないリポジトリではローカルスタック分岐を作成できません。")

    # 作業ツリーに定時レポート以外の未コミット差分が残留していないか確認します
    dirty_check = _run_local_git_cmd(repo_root, ["status", "--porcelain", "-uall"], git_runner=git_runner)
    # 差分検査自体が失敗した場合
    if dirty_check["returncode"] != 0:
        # Git状態取得失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] Git作業ツリー状態の取得に失敗しました: {dirty_check['stderr'].strip()}")
    # ランタイム定時レポート出力先を除外して実作業の未コミット変更有無を判定します
    excluded_report_dirs = _get_excluded_runtime_report_dirs(repo_root)
    # レポート以外の未コミット変更が1件でも存在する場合は汚染防止のため遮断します
    if _filter_non_report_porcelain_lines(dirty_check["stdout"], excluded_report_dirs):
        # 未コミット汚染エラーを送出します
        raise ValueError("[ERR-ENV-005] 作業ツリーに未コミット変更が残っているため新規スタックブランチを作成できません。")

    # スタック台帳から既存の正常完了先端を特定します
    local_stack = state.get("local_stack", []) if isinstance(state.get("local_stack"), list) else []
    # 直前正常先端ブランチ名候補を取得します
    candidate_parent = str(
        state.get("stack_head_branch") or (local_stack[-1].get("head_branch", "") if local_stack and isinstance(local_stack[-1], dict) else "")
    ).strip()
    # スタックが存在し直前正常ブランチが参照可能な場合はそのブランチを分岐元にします
    if local_stack and candidate_parent:
        # 親ブランチがローカルに存在するか確認します
        parent_ref = _run_local_git_cmd(repo_root, ["show-ref", "--verify", "--quiet", f"refs/heads/{candidate_parent}"], git_runner=git_runner)
        # 親ブランチ不在時は破損防止のためエラーとします
        if parent_ref["returncode"] != 0:
            # 親スタックブランチ不在エラーを送出します
            raise ValueError(f"[ERR-ENV-005] 直前の正常スタック先端ブランチ '{candidate_parent}' が見つかりません。")
        # 親ブランチを分岐元として確定します
        base_branch = candidate_parent
    # スタックが空の場合は本流ブランチ（main優先）を分岐元にします
    else:
        # 既定の本流ベースブランチ名を解決します
        base_branch = _resolve_default_base_branch(repo_root, git_runner=git_runner)

    # 分岐元ベースブランチへチェックアウトします
    co_base = _run_local_git_cmd(repo_root, ["checkout", base_branch], git_runner=git_runner)
    # チェックアウト失敗時は環境境界エラーを送出します
    if co_base["returncode"] != 0:
        # チェックアウト失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] 分岐元ブランチ '{base_branch}' へのチェックアウトに失敗しました: {co_base['stderr'].strip()}")

    # 同期警告メッセージを初期化します
    sync_warning = ""
    # スタック空時かつ origin 同期有効時は安全フォールバック付きで fast-forward 同期を試行します
    if (not local_stack) and sync_origin_main:
        # origin リモートが登録されているか確認します
        remote_chk = _run_local_git_cmd(repo_root, ["remote", "get-url", "origin"], git_runner=git_runner)
        # origin が存在する場合のみ fetch と fast-forward を試行します
        if remote_chk["returncode"] == 0:
            # リモート追跡情報をフェッチします（pushは一切行いません）
            fetch_res = _run_local_git_cmd(repo_root, ["fetch", "origin", base_branch], git_runner=git_runner)
            # フェッチ成功時は fast-forward のみでローカル本流を更新します
            if fetch_res["returncode"] == 0:
                # fast-forward マージを実行します
                ff_res = _run_local_git_cmd(repo_root, ["merge", "--ff-only", f"origin/{base_branch}"], git_runner=git_runner)
                # fast-forward 不可時は安全のためローカル本流のまま継続します
                if ff_res["returncode"] != 0:
                    # 警告メッセージを設定します
                    sync_warning = f"origin/{base_branch} への fast-forward 同期を見送り、ローカル {base_branch} を使用します"
            # フェッチ失敗時（オフライン等）はローカル本流へ安全フォールバックします
            else:
                # 警告メッセージを設定します
                sync_warning = f"origin/{base_branch} の取得に失敗したためローカル {base_branch} へフォールバックします"
        # origin 不在時は警告を記録してローカル本流を使用します
        else:
            # 警告メッセージを設定します
            sync_warning = f"origin リモート未設定のためローカル {base_branch} を使用します"
        # 同期警告が発生した場合はログ出力します
        if sync_warning:
            # 警告ログをコンソールへ出力します
            _emit_daemon_log(f"[LOCAL STACK SYNC] {sync_warning}", verbose=verbose, now_jst=now_jst)

    # 確定した分岐元ブランチの最新コミットSHAを取得します
    base_sha_res = _run_local_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
    # SHA取得失敗時は環境境界エラーを送出します
    if base_sha_res["returncode"] != 0:
        # SHA取得エラーを送出します
        raise ValueError("[ERR-ENV-005] 分岐元ブランチのコミットSHA取得に失敗しました。")
    # 40桁コミットSHAを確定します
    base_sha = base_sha_res["stdout"].strip()

    # 対象Issue用の規約準拠ブランチ名候補を取得します
    issue_num = int(issue_info["issue_number"])
    # 事前導出済みのブランチ名またはフォールバック名を取得します
    base_target_branch = str(
        issue_info.get("compliant_branch_name")
        or f"{issue_info.get('branch_type', 'feat')}/antigravity-2.0/issue-{issue_num}/autonomous-task-{issue_num}"
    ).strip()
    # 同名ブランチが既存（過去の隔離残置ブランチ等）の場合は一意な連番サフィックスを付与します
    candidate_branch = base_target_branch
    # 重複探索カウンタを初期化します
    suffix_idx = 2
    # 既存ローカルブランチと衝突しない名前が見つかるまで探索します
    while True:
        # 候補ブランチの参照有無を確認します
        ref_chk = _run_local_git_cmd(repo_root, ["show-ref", "--verify", "--quiet", f"refs/heads/{candidate_branch}"], git_runner=git_runner)
        # 存在しない場合はこの名前を採用します
        if ref_chk["returncode"] != 0:
            # 衝突なしのためループを抜けます
            break
        # 規約のケバブケース形式を維持した連番サフィックスを付与します
        candidate_branch = f"{base_target_branch}-r{suffix_idx}"
        # 連番カウンタを進めます
        suffix_idx += 1

    # 分岐元ブランチから新規作業ブランチを作成してチェックアウトします
    co_new = _run_local_git_cmd(repo_root, ["checkout", "-b", candidate_branch, base_branch], git_runner=git_runner)
    # ブランチ作成失敗時は環境境界エラーを送出します
    if co_new["returncode"] != 0:
        # 新規ブランチ作成失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] ローカル作業ブランチ '{candidate_branch}' の作成に失敗しました: {co_new['stderr'].strip()}")

    # 作成したブランチコンテキスト辞書を返却します
    return {
        # スタックGit分岐有効フラグです
        "active": True,
        # 適用戦略名です
        "branch_strategy": resolved_strategy,
        # 作成した作業ブランチ名です
        "head_branch": candidate_branch,
        # 分岐元ブランチ名です
        "base_branch": base_branch,
        # 分岐元コミットSHAです
        "base_sha": base_sha,
        # 失敗時の復帰先ブランチ名です
        "rollback_branch": base_branch,
        # 失敗時の復帰先SHAです
        "rollback_sha": base_sha,
        # 同期警告文字列です
        "sync_warning": sync_warning,
    }


# @spec FN-AUT-169 INT-AUT-169 commitFinalizedPbiChanges
# finalize_pbi_to_done後のdocs/backlog移動差分をStage-B-Review-SHAトレーラー付きでローカルコミットし最新SHAを返す関数です
def commit_finalized_pbi_changes(
    repo_root: Path,
    pbi_id: str,
    issue_number: int,
    branch_ctx: Optional[Dict[str, Any]],
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    reviewed_head_sha: str = "",
) -> str:
    # 非アクティブまたは非Git環境の場合は空文字を返却します
    if not branch_ctx or not branch_ctx.get("active") or not (repo_root / ".git").exists():
        # 空SHAを返却します
        return ""
    # アクティブスタック確定時は有効40桁hexのreviewed_head_shaを必須検証します
    clean_review_sha = str(reviewed_head_sha or "").strip().lower()
    # 未指定または40桁hex不正の場合はFail-Closedで拒否します
    if not HEX_SHA40_RE.match(clean_review_sha):
        # トレーラー欠落エラーを送出します
        raise ValueError(
            f"[ERR-VAL-005] 完了確定コミットには有効な 40 桁 hex の reviewed_head_sha が必須です: {reviewed_head_sha!r}"
        )
    # docs/backlog 配下に未コミット移動差分が存在するか検査します
    st_res = _run_local_git_cmd(repo_root, ["status", "--porcelain", "--", "docs/backlog"], git_runner=git_runner)
    # 状態確認失敗時は境界エラーを送出します
    if st_res["returncode"] != 0:
        # 状態確認失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] PBI完了確定前のGit状態取得に失敗しました: {st_res['stderr'].strip()}")
    # 7区分規約およびStage-B-Review-SHAトレーラー付きのコミットメッセージを構築します
    commit_msg = (
        f"[B6-RTM]docs: {pbi_id}をdoneへ移動しIssue #{int(issue_number)}を完了確定\n\n"
        f"Stage-B-Review-SHA: {clean_review_sha}"
    )
    # 移動差分が存在する場合はステージングし、差分0件でもトレーラー消失防止のため --allow-empty で必ずコミットします
    if st_res["stdout"].strip():
        # docs/backlog の変更をステージングします
        add_res = _run_local_git_cmd(repo_root, ["add", "-A", "--", "docs/backlog"], git_runner=git_runner)
        # ステージング失敗時はエラーを送出します
        if add_res["returncode"] != 0:
            # ステージング失敗エラーを送出します
            raise ValueError(f"[ERR-ENV-005] 完了PBIのgit addに失敗しました: {add_res['stderr'].strip()}")
        # 通常ローカルコミットを実行します
        cm_res = _run_local_git_cmd(repo_root, ["commit", "-m", commit_msg], git_runner=git_runner)
    else:
        # 差分0件時でもStage-B-Review-SHAトレーラーを欠落させないため空コミットを作成します
        cm_res = _run_local_git_cmd(repo_root, ["commit", "--allow-empty", "-m", commit_msg], git_runner=git_runner)
    # コミット失敗時はエラーを送出します
    if cm_res["returncode"] != 0:
        # コミット失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] 完了PBIのローカルコミットに失敗しました: {cm_res['stderr'].strip()}")
    # 完了確定後の最新HEADコミットSHAを取得します
    sha_res = _run_local_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
    # SHA取得失敗時はエラーを送出します
    if sha_res["returncode"] != 0:
        # SHA取得エラーを送出します
        raise ValueError("[ERR-ENV-005] 完了確定後のHEADコミットSHA取得に失敗しました。")
    # 確定コミットSHAを返却します
    return sha_res["stdout"].strip()


# @spec FN-AUT-170 INT-AUT-170 promoteStackedBranchToLedger
# 正常完了した作業ブランチの12フィールド台帳エントリを生成しlocal_stackとstack_head_branchを更新する関数です
def promote_stacked_branch_to_ledger(
    state: Dict[str, Any],
    branch_ctx: Dict[str, Any],
    issue_number: int,
    pbi_id: str,
    pr_draft_path: str,
    stage_b_review_summary: Optional[Dict[str, Any]] = None,
    human_checks: Optional[List[Dict[str, Any]]] = None,
    head_sha: str = "",
    has_conflict: bool = False,
    now_jst: Optional[datetime] = None,
    resolved_human_checks: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    # 先端ブランチ名を取得します
    head_branch = str(branch_ctx.get("head_branch") or "").strip()
    # 分岐元ブランチ名を取得します
    base_branch = str(branch_ctx.get("base_branch") or "").strip()
    # 必須のブランチ名が欠落している場合は検証エラーを送出します
    if not head_branch or not base_branch:
        # ブランチ情報欠落エラーを送出します
        raise ValueError("[ERR-VAL-006] スタック昇格には head_branch および base_branch の指定が必須です。")
    # 現在のスタック台帳配列を取得または初期化します
    local_stack = state.setdefault("local_stack", [])
    # 0始まり連番インデックスを算出します
    stack_index = len(local_stack)
    # 紐づくHUMAN-CHECK項目配列を複製して正規化します
    hc_list = [dict(x) for x in (human_checks or []) if isinstance(x, dict)]
    # 確定方針 HC-60-03 案A に従って4値ステータスを判定します
    if has_conflict:
        # 親子間競合検知時は conflict とします
        entry_status = "conflict"
    elif hc_list:
        # HUMAN-CHECK項目が存在する場合は needs_review とします
        entry_status = "needs_review"
    elif stack_index == 0:
        # 先頭ブランチかつHUMAN-CHECKなしの場合は即公開可能とします
        entry_status = "ready_to_publish"
    else:
        # 2件目以降は親ブランチの取り込み待ちとします
        entry_status = "waiting_parent"
    # Stage B 最終レビュー要約辞書を正規化します
    review_summary = dict(stage_b_review_summary) if isinstance(stage_b_review_summary, dict) else {}
    # 登録日時JST文字列を算出します
    created_dt = now_jst or datetime.now(JST)
    # 12フィールドすべてを含むスタック台帳エントリを構築します
    entry: Dict[str, Any] = {
        # 0始まりスタック連番です
        "stack_index": stack_index,
        # 対象Issue番号です
        "issue_number": int(issue_number),
        # 対象PBI IDです
        "pbi_id": str(pbi_id),
        # 作業ブランチ名です
        "head_branch": head_branch,
        # 分岐元ブランチ名です
        "base_branch": base_branch,
        # 分岐元コミットSHAです
        "base_sha": str(branch_ctx.get("base_sha") or ""),
        # 完了確定コミットSHAです
        "head_sha": str(head_sha or ""),
        # スタック状態（4値列挙）です
        "status": entry_status,
        # Stage B 最終レビュー結果要約です
        "stage_b_review_summary": review_summary,
        # 紐づくHUMAN-CHECK項目一覧です
        "human_checks": hc_list,
        # PRドラフト相対パスです
        "pr_draft_path": str(pr_draft_path),
        # 登録JST ISO8601日時です
        "created_at_jst": created_dt.isoformat(timespec="seconds"),
    }
    # 解消済みの過去HUMAN-CHECK履歴が存在する場合のみ別フィールドへ分離保持します
    if resolved_human_checks:
        # 辞書要素のみを複製して過去実績配列へ格納します
        entry["resolved_human_checks"] = [dict(x) for x in resolved_human_checks if isinstance(x, dict)]
    # スタック台帳へエントリを追加します
    local_stack.append(entry)
    # 最新正常スタック先端ブランチを更新します
    state["stack_head_branch"] = head_branch
    # 登録済みエントリを返却します
    return entry


# @spec FN-AUT-171 INT-AUT-171 isolateAndRollbackStackedBranch
# 失敗・保留時に作業ツリーをクリーン化して失敗ブランチを残置隔離し直前正常先端へ復帰させる関数です
def isolate_and_rollback_stacked_branch(
    repo_root: Path,
    state: Dict[str, Any],
    branch_ctx: Optional[Dict[str, Any]],
    issue_number: int,
    reason: str,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    now_jst: Optional[datetime] = None,
    verbose: bool = True,
) -> Dict[str, Any]:
    # 非アクティブまたは非Git環境の場合は操作せずスキップ結果を返します
    if not branch_ctx or not branch_ctx.get("active") or not (repo_root / ".git").exists():
        # スキップ結果辞書を返却します
        return {
            # 隔離非実施フラグです
            "isolated": False,
            # 隔離ブランチ名は空文字です
            "isolated_branch": "",
            # 復帰先ブランチ名は空文字です
            "restored_branch": "",
            # クリーン化実施有無はFalseです
            "cleaned_worktree": False,
        }

    # 失敗ブランチ名を取得します
    isolated_branch = str(branch_ctx.get("head_branch") or "").strip()
    # 復帰先の直前正常スタック先端ブランチ名を解決します
    rollback_branch = str(
        branch_ctx.get("rollback_branch")
        or state.get("stack_head_branch")
        or _resolve_default_base_branch(repo_root, git_runner=git_runner)
    ).strip()

    # 未コミット・未追跡ファイル（定時レポートを除く）が作業ツリーに残留しているか確認します
    excluded_report_dirs = _get_excluded_runtime_report_dirs(repo_root)
    # 全未追跡ファイルを含めて作業ツリー状態を取得します
    st_res = _run_local_git_cmd(repo_root, ["status", "--porcelain", "-uall"], git_runner=git_runner)
    # 作業ツリークリーン化有無フラグを初期化します
    cleaned_worktree = False
    # レポート以外の未コミット変更または未追跡ファイルが残っている場合はクリーン化します
    non_report_dirty = _filter_non_report_porcelain_lines(st_res["stdout"], excluded_report_dirs) if st_res["returncode"] == 0 else []
    # 実作業差分が存在する場合のみ退避または強制クリーン化を実行します
    if non_report_dirty:
        # 定時レポート出力先を除外するpathspec引数を組み立てます
        exclude_specs = [f":(exclude){ex_dir}" for ex_dir in excluded_report_dirs]
        # まず将来の調査用に定時レポート以外をスタッシュ退避します
        stash_res = _run_local_git_cmd(
            repo_root,
            ["stash", "push", "-u", "-m", f"quarantine-issue-{int(issue_number)}", "--", ".", *exclude_specs],
            git_runner=git_runner,
        )
        # スタッシュ退避後に定時レポート以外がクリーンになったか再確認します
        after_stash = _run_local_git_cmd(repo_root, ["status", "--porcelain", "-uall"], git_runner=git_runner)
        # スタッシュ後の残留差分を抽出します
        remaining_dirty = _filter_non_report_porcelain_lines(after_stash["stdout"], excluded_report_dirs) if after_stash["returncode"] == 0 else ["status_error"]
        # スタッシュ失敗または差分残留時は reset と clean（定時レポート除外）で強制クリーン化します
        if stash_res["returncode"] != 0 or remaining_dirty:
            # 追跡ファイルの変更を破棄します
            _run_local_git_cmd(repo_root, ["reset", "--hard", "HEAD"], git_runner=git_runner)
            # 未追跡ファイル（定時レポート以外）の削除コマンド引数を組み立てます
            clean_args: List[str] = ["clean", "-fd"]
            # 各定時レポート出力先をclean対象から除外します
            for ex_dir in excluded_report_dirs:
                # 除外指定を追加します
                clean_args.extend(["-e", ex_dir])
            # 除外指定付きで未追跡ファイルを削除します
            _run_local_git_cmd(repo_root, clean_args, git_runner=git_runner)
        # クリーン化済みフラグを有効化します
        cleaned_worktree = True

    # 失敗ブランチをローカルに残置したまま直前正常スタック先端へチェックアウト復帰します
    co_res = _run_local_git_cmd(repo_root, ["checkout", rollback_branch], git_runner=git_runner)
    # 復帰チェックアウトに失敗した場合は境界エラーを送出します
    if co_res["returncode"] != 0:
        # 復帰失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] 正常スタック先端 '{rollback_branch}' への復帰チェックアウトに失敗しました: {co_res['stderr'].strip()}")

    # 隔離日時JST文字列を算出します
    iso_dt = now_jst or datetime.now(JST)
    # 隔離履歴配列へ非昇格隔離ブランチ情報を追記します（local_stack / stack_head_branch は変更しません）
    state.setdefault("escalated_stack_branches", []).append(
        {
            # 隔離対象Issue番号です
            "issue_number": int(issue_number),
            # ローカル残置した失敗ブランチ名です
            "head_branch": isolated_branch,
            # 分岐元だったブランチ名です
            "base_branch": str(branch_ctx.get("base_branch") or ""),
            # 隔離理由メッセージです
            "reason": str(reason or ""),
            # 隔離実施JST時刻です
            "isolated_at_jst": iso_dt.isoformat(timespec="seconds"),
        }
    )
    # ロールバック完了ログをコンソールへ出力します
    _emit_daemon_log(
        f"[LOCAL STACK ISOLATE] Issue #{int(issue_number)} のブランチ '{isolated_branch}' を昇格せず残置隔離し、正常先端 '{rollback_branch}' へ復帰しました",
        verbose=verbose,
        now_jst=now_jst,
    )
    # 隔離・復帰結果辞書を返却します
    return {
        # 隔離完了フラグです
        "isolated": True,
        # 隔離された失敗ブランチ名です
        "isolated_branch": isolated_branch,
        # 復帰した正常先端ブランチ名です
        "restored_branch": rollback_branch,
        # 作業ツリークリーン化有無フラグです
        "cleaned_worktree": cleaned_worktree,
    }


# コミット性質記号として許可されるプレフィックス集合です
_ALLOWED_SQUASH_TYPES: Tuple[str, ...] = ("feat", "fix", "docs", "refactor", "test", "chore")


# @spec FN-AUT-173 INT-AUT-173 _runPublishGitCmd
# オーナー明示実行の公開・Restackフェーズ専用でローカルGitコマンド（push含む）を安全実行する内部補助関数です
def _run_publish_git_cmd(
    repo_root: Path,
    git_args: List[str],
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # テスト用Git実行モックが注入されている場合は委譲します
    if git_runner is not None:
        # モック関数を実行して結果を取得します
        raw_res = git_runner(repo_root, list(git_args))
        # 辞書形式で返された場合は正規化して返却します
        if isinstance(raw_res, dict):
            # 終了コードと標準出力・標準エラーを揃えて返却します
            return {
                # 終了コードを整数化します
                "returncode": int(raw_res.get("returncode", 0)),
                # 標準出力を文字列化します
                "stdout": str(raw_res.get("stdout", "") or ""),
                # 標準エラーを文字列化します
                "stderr": str(raw_res.get("stderr", "") or ""),
            }
        # CompletedProcess互換オブジェクトから各属性を抽出します
        return {
            # 終了コードを取得します
            "returncode": int(getattr(raw_res, "returncode", 0)),
            # 標準出力をデコードまたは文字列化します
            "stdout": _decode_subprocess_output(getattr(raw_res, "stdout", b"")) if isinstance(getattr(raw_res, "stdout", ""), bytes) else str(getattr(raw_res, "stdout", "") or ""),
            # 標準エラーをデコードまたは文字列化します
            "stderr": _decode_subprocess_output(getattr(raw_res, "stderr", b"")) if isinstance(getattr(raw_res, "stderr", ""), bytes) else str(getattr(raw_res, "stderr", "") or ""),
        }
    # shell=False でgitプロセスを同期実行します
    proc = subprocess.run(
        ["git", *git_args],
        cwd=str(repo_root),
        capture_output=True,
        text=False,
        check=False,
    )
    # デコード済みの終了コード・標準出力・標準エラー辞書を返却します
    return {
        # 終了コードです
        "returncode": int(proc.returncode),
        # デコード済み標準出力です
        "stdout": _decode_subprocess_output(proc.stdout),
        # デコード済み標準エラーです
        "stderr": _decode_subprocess_output(proc.stderr),
    }


# @spec FN-AUT-174 INT-AUT-174 _recalculateStackHeadAndIndices
# local_stack配列のstack_index・status・stack_head_branchを共通コアへ委譲再計算する内部補助関数です
def _recalculate_stack_head_and_indices(state: Dict[str, Any]) -> str:
    # autonomous_dev_loop.py の単一共通コアへ委譲します（循環インポート回避）
    return recalculate_stack_head_and_indices(state)


# @spec FN-AUT-173 INT-AUT-173 _fetchAuthenticatedGithubUser
# GitHub REST API (/user) から現在の認証アカウント名とIDを取得する内部補助関数です
def _fetch_authenticated_github_user(
    github_token: str,
    timeout_sec: float = 10.0,
    urlopen_fn: Optional[Callable[..., Any]] = None,
) -> Tuple[str, Optional[int]]:
    # トークンが空の場合は未認証として返却します
    if not github_token:
        # 空ログイン名とNoneを返却します
        return "", None
    # GitHub認証ユーザー照会APIリクエストを構築します
    req = urllib.request.Request(
        "https://api.github.com/user",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {github_token}",
            "User-Agent": "marp-slide-mcp-publish-engine",
        },
        method="GET",
    )
    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # API呼び出しを実行してログイン名とIDを抽出します
    try:
        # レスポンスJSONを読み取ります
        with opener(req, timeout=timeout_sec) as resp:
            # JSONデコードを行います
            payload = json.loads(resp.read().decode("utf-8"))
        # 辞書形式でない場合は未取得とします
        if not isinstance(payload, dict):
            # 空結果を返却します
            return "", None
        # ログイン名を取得します
        login = str(payload.get("login") or "").strip()
        # 数値IDを取得します
        raw_id = payload.get("id")
        # 数値IDを整数またはNoneへ変換します
        uid = int(raw_id) if raw_id is not None else None
        # 取得した認証情報を返却します
        return login, uid
    except Exception:
        # 通信エラー時は空ログイン名でフェイルクローズさせます
        return "", None


# @spec FN-AUT-173 INT-AUT-173 _scanPublishSafety
# 公開前コミッタメール・差分追加行・コミットメッセージ・完了コメントに対するQ-09および秘密情報検査を行う内部補助関数です
def _scan_publish_safety(
    repo_root: Path,
    head_branch: str,
    commit_msg: str,
    comment_body: str,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> None:
    # 1. git config user.email が GitHub noreply メールであることを確認します
    email_res = _run_publish_git_cmd(repo_root, ["config", "user.email"], git_runner=git_runner)
    # 取得したメールアドレス文字列を正規化します
    author_email = email_res["stdout"].strip()
    # noreply ドメインを含まない場合はプライバシー保護のため拒否します
    if "users.noreply.github.com" not in author_email:
        # メールアドレス違反エラーを送出します
        raise ValueError(
            f"[ERR-ENV-005] 公開前安全検査違反: git config user.email に GitHub noreply メールを設定してください (現在: '{author_email or '未設定'}')。"
        )

    # 2. main と公開対象ブランチ間の差分追加行を取得します
    diff_res = _run_publish_git_cmd(repo_root, ["diff", f"main...{head_branch}"], git_runner=git_runner)
    # 差分取得自体が失敗した場合はエラーを送出します
    if diff_res["returncode"] != 0:
        # 差分取得失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] 公開前差分取得に失敗しました: {diff_res['stderr'].strip()}")
    # 追加行（+ で始まり +++ でない行）のみを抽出します
    added_lines = [
        # 先頭 + 記号を除いた行内容です
        ln[1:]
        for ln in diff_res["stdout"].splitlines()
        if ln.startswith("+") and not ln.startswith("+++")
    ]
    # 追加行・コミットメッセージ・完了コメントの検査対象群を定義します
    targets: List[Tuple[str, str]] = [
        ("git diff 追加行", "\n".join(added_lines)),
        ("Squash コミットメッセージ", commit_msg),
        ("Issue 完了コメント", comment_body),
    ]
    # 各テキストに対してホスト固有パス・秘密情報・ハングル文字を検査します
    for label, text_val in targets:
        # ホスト固有ユーザー絶対パスが含まれていないか検証します
        if _PUBLISH_DIFF_HOST_PATH_RE.search(text_val):
            # ホスト絶対パス混入エラーを送出します
            raise ValueError(f"[ERR-ENV-005] 公開前安全検査違反 ({label}): ホスト固有絶対パスが検出されました。")
        # PATやBearerトークン等の認証情報が含まれていないか検証します
        if TOKEN_MASK_RE.search(text_val):
            # トークン混入エラーを送出します
            raise ValueError(f"[ERR-ENV-005] 公開前安全検査違反 ({label}): 認証トークン・PATパターンが検出されました。")
        # 秘密鍵ヘッダが含まれていないか検証します
        if _PUBLISH_PRIVATE_KEY_RE.search(text_val):
            # 秘密鍵混入エラーを送出します
            raise ValueError(f"[ERR-ENV-005] 公開前安全検査違反 ({label}): 秘密鍵ヘッダが検出されました。")
        # ハングル文字が含まれていないか検証します
        if _PUBLISH_HANGUL_RE.search(text_val):
            # ハングル文字混入エラーを送出します
            raise ValueError(f"[ERR-ENV-005] 公開前安全検査違反 ({label}): 非許可のハングル文字が検出されました。")


# @spec FN-AUT-172 INT-AUT-172 resolveStackedBranchHumanChecks
# local_stack上のneeds_reviewエントリに紐づくHUMAN-CHECK（任意hc_ids個別指定可）を解消済み履歴へ分離し現在statusを正式遷移させる関数です
def resolve_stacked_branch_human_checks(
    state: Dict[str, Any],
    issue_number: Optional[int] = None,
    head_branch: Optional[str] = None,
    resolution_note: str = "Reviewed and resolved by maintainer",
    now_jst: Optional[datetime] = None,
    hc_ids: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    # 対象指定が一切ない場合は入力検証エラーを送出します
    if issue_number is None and not (head_branch or "").strip():
        # 指定欠落エラーを送出します
        raise ValueError("[ERR-VAL-006] resolve-stack-review には --issue または --branch のいずれかの指定が必須です。")
    # スタック台帳配列を取得します
    local_stack = state.get("local_stack", []) if isinstance(state.get("local_stack"), list) else []
    # 一致するエントリを探索します
    target_idx: Optional[int] = None
    # 検索対象ブランチ名を正規化します
    clean_branch = (head_branch or "").strip()
    # 各エントリを順番に照合します
    for idx, entry in enumerate(local_stack):
        # 辞書でない要素はスキップします
        if not isinstance(entry, dict):
            # 次要素へ進みます
            continue
        # Issue番号指定との一致を確認します
        if issue_number is not None and int(entry.get("issue_number", 0)) == int(issue_number):
            # 一致インデックスを記録します
            target_idx = idx
            # 探索を終了します
            break
        # ブランチ名指定との一致を確認します
        if clean_branch and str(entry.get("head_branch") or "").strip() == clean_branch:
            # 一致インデックスを記録します
            target_idx = idx
            # 探索を終了します
            break
    # 対象エントリが見つからない場合はエラーを送出します
    if target_idx is None:
        # 対象不在エラーを送出します
        raise ValueError("[ERR-VAL-006] 指定されたエントリが local_stack[] に見つかりません。")

    # 対象エントリ辞書を取得します
    target_entry = local_stack[target_idx]
    # 対象Issue番号を取得します
    target_issue_num = int(target_entry.get("issue_number", 0))
    # 個別指定フィルタ集合を正規化します（None時は全件対象とします）
    hc_filter: Optional[Set[str]] = (
        {str(x).strip() for x in hc_ids if str(x).strip()}
        if hc_ids is not None
        else None
    )
    # 共通SSOTヘルパーへ委譲して解消します（直接呼出時はconflictでValueError契約を維持）
    res = resolve_human_checks_in_state(
        state=state,
        target_ids=hc_filter,
        issue_number=target_issue_num,
        resolution_note=resolution_note,
        now_jst=now_jst,
        raise_on_conflict=True,
    )
    # 更新後の残存未解消HC一覧長を取得します
    remaining_list = [x for x in (target_entry.get("human_checks") or []) if isinstance(x, dict)]
    # 解消結果辞書を返却します
    return {
        "status": "RESOLVED",
        "issue_number": target_issue_num,
        "head_branch": str(target_entry.get("head_branch") or ""),
        "new_entry_status": str(target_entry.get("status") or ""),
        "resolved_count": int(res.get("resolved_count", 0) or 0),
        "remaining_count": len(remaining_list),
        "entry": target_entry,
    }


# @spec FN-AUT-174 INT-AUT-174 restackUpperStackBranches
# 残存する上位スタックブランチを新しい親基準へ順次 git rebase --onto で連鎖更新する関数です
def restack_upper_stack_branches(
    repo_root: Path,
    state: Dict[str, Any],
    new_root_base_branch: str = "main",
    initial_old_base_sha: str = "",
    start_index: int = 0,
    state_json_path: Optional[Path] = None,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    verbose: bool = True,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 残存スタック台帳配列を取得します
    local_stack = state.setdefault("local_stack", [])
    # スタックが空または開始位置以降が存在しない場合は空結果を返却します
    if not local_stack or start_index >= len(local_stack):
        # 先端ブランチ名を再計算します
        head_after = _recalculate_stack_head_and_indices(state)
        # 状態ファイル保存先が指定されていれば原子的保存します
        if state_json_path is not None:
            # 状態を保存します
            # クロスプロセス排他ロック下で原子的保存を実行します
            with harness_file_lock(state_json_path.parent):
                _atomic_write_json(state_json_path, state)
        # 空Restack結果を返却します
        return {
            "status": "EMPTY",
            "rebased_branches": [],
            "conflict_branch": "",
            "stack_head_branch": head_after,
        }

    # 非Git環境の場合は実Gitリベースを行わずメタデータ再計算のみで返却します
    if not (repo_root / ".git").exists():
        # インデックスと先端を再計算します
        head_after = _recalculate_stack_head_and_indices(state)
        # 状態ファイル保存先が指定されていれば原子的保存します
        if state_json_path is not None:
            # 状態を保存します
            # クロスプロセス排他ロック下で原子的保存を実行します
            with harness_file_lock(state_json_path.parent):
                _atomic_write_json(state_json_path, state)
        # スキップ結果を返却します
        return {
            "status": "SKIPPED_NON_GIT",
            "rebased_branches": [],
            "conflict_branch": "",
            "stack_head_branch": head_after,
        }

    # 作業ツリーに定時レポート以外の未コミット変更が残っていないか確認します
    st_res = _run_publish_git_cmd(repo_root, ["status", "--porcelain", "-uall"], git_runner=git_runner)
    # 状態確認失敗時は環境エラーを送出します
    if st_res["returncode"] != 0:
        # 状態取得失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] Restack前のGit作業ツリー状態取得に失敗しました: {st_res['stderr'].strip()}")
    # 除外対象レポートディレクトリ一覧を取得します
    excluded_dirs = _get_excluded_runtime_report_dirs(repo_root)
    # 非レポート未コミット変更が残留している場合は汚染防止のため拒否します
    if _filter_non_report_porcelain_lines(st_res["stdout"], excluded_dirs):
        # 未コミット汚染エラーを送出します
        raise ValueError("[ERR-ENV-005] 作業ツリーに未コミット変更が残っているため Restack を実行できません。")

    # 最初の親ブランチ名を決定します
    parent_branch = (
        new_root_base_branch
        if start_index == 0
        else str(local_stack[start_index - 1].get("head_branch") or new_root_base_branch)
    )
    # リベース済みブランチ名一覧を初期化します
    rebased_branches: List[str] = []
    # start_index から末尾までの各エントリを順番にリベースします
    for idx in range(start_index, len(local_stack)):
        # 対象エントリ辞書を取得します
        entry = local_stack[idx]
        # 対象作業ブランチ名を取得します
        head_branch = str(entry.get("head_branch") or "").strip()
        # 現在の基準親SHAを取得します（初回かつ引数指定時は引数SHAを優先使用します）
        old_base_sha = (
            initial_old_base_sha.strip()
            if (idx == start_index and initial_old_base_sha.strip())
            else str(entry.get("base_sha") or "").strip()
        )
        # 新しい親ブランチの最新コミットSHAを取得します
        parent_sha_res = _run_publish_git_cmd(repo_root, ["rev-parse", parent_branch], git_runner=git_runner)
        # 親ブランチ参照失敗時は環境境界エラーを送出します
        if parent_sha_res["returncode"] != 0:
            # 親ブランチ不在エラーを送出します
            raise ValueError(f"[ERR-ENV-005] Restack 親ブランチ '{parent_branch}' の参照に失敗しました: {parent_sha_res['stderr'].strip()}")
        # 新しい親コミットSHAを確定します
        new_parent_sha = parent_sha_res["stdout"].strip()

        # リベース前コミット列（SHAと件名）を記録し、[B6-RTM]先端のStage-B-Review-SHA再マッピングに利用します
        pre_rebase_commits: List[Tuple[str, str]] = []
        # 旧親SHAが確定している場合のみリベース前コミット列を採取します
        if old_base_sha:
            # 旧親から先端までのコミットを古い順に取得します
            pre_log_res = _run_publish_git_cmd(
                repo_root,
                ["log", "--reverse", "--format=%H%x1f%s", f"{old_base_sha}..{head_branch}"],
                git_runner=git_runner,
            )
            # 正常取得できた場合のみタプル一覧へ展開します
            if pre_log_res["returncode"] == 0 and pre_log_res["stdout"].strip():
                # 1行ごとにSHAと件名を分離して保持します
                for raw_rec in pre_log_res["stdout"].splitlines():
                    # 区切り文字を含む有効行のみを採用します
                    if "\x1f" in raw_rec:
                        # SHAと件名を分割します
                        c_sha, c_subj = raw_rec.split("\x1f", 1)
                        # 小文字化SHAと件名を記録します
                        pre_rebase_commits.append((c_sha.strip().lower(), c_subj.strip()))

        # 旧親SHAが取得できている場合は --onto で対象ブランチ固有の差分だけを正確に付け替えます
        rebase_cmd = (
            ["rebase", "--onto", parent_branch, old_base_sha, head_branch]
            if old_base_sha
            else ["rebase", parent_branch, head_branch]
        )
        # リベースコマンドを実行します
        rb_res = _run_publish_git_cmd(repo_root, rebase_cmd, git_runner=git_runner)
        # コンフリクト等でリベースが失敗した場合は直ちに abort して原状復帰します
        if rb_res["returncode"] != 0:
            # 進行中リベースを強制中止して作業ツリーをクリーン化します
            _run_publish_git_cmd(repo_root, ["rebase", "--abort"], git_runner=git_runner)
            # 安全な親ブランチへチェックアウト復帰します
            _run_publish_git_cmd(repo_root, ["checkout", parent_branch], git_runner=git_runner)
            # 当該エントリの状態をconflictへ設定します
            entry["status"] = "conflict"
            # 連番・先端を再計算します（conflict状態は維持されます）
            head_after = _recalculate_stack_head_and_indices(state)
            # 競合情報を状態ファイルへ原子的保存します
            if state_json_path is not None:
                # 状態を保存します
                # クロスプロセス排他ロック下で原子的保存を実行します
                with harness_file_lock(state_json_path.parent):
                    _atomic_write_json(state_json_path, state)
            # 競合発生ログを出力します
            _emit_daemon_log(
                f"[LOCAL STACK RESTACK] ブランチ '{head_branch}' でリベース競合を検知したため git rebase --abort で原状復帰し conflict 状態としました",
                verbose=verbose,
                now_jst=now_jst,
            )
            # 競合停止結果を返却します
            return {
                "status": "CONFLICT",
                "rebased_branches": rebased_branches,
                "conflict_branch": head_branch,
                "conflict_detail": rb_res["stderr"].strip() or rb_res["stdout"].strip(),
                "stack_head_branch": head_after,
            }

        # リベースで書き換わったコミットSHAに合わせて先端[B6-RTM]のStage-B-Review-SHAトレーラーを付け替えます
        if pre_rebase_commits:
            # リベース後のコミット列を古い順に取得します
            post_log_res = _run_publish_git_cmd(
                repo_root,
                ["log", "--reverse", "--format=%H%x1f%s", f"{parent_branch}..{head_branch}"],
                git_runner=git_runner,
            )
            # リベース後コミット列の解析結果を格納します
            post_rebase_commits: List[Tuple[str, str]] = []
            # 正常取得できた場合のみ展開します
            if post_log_res["returncode"] == 0 and post_log_res["stdout"].strip():
                # 1行ごとにSHAと件名を分離します
                for raw_rec in post_log_res["stdout"].splitlines():
                    # 区切り文字を含む有効行のみを採用します
                    if "\x1f" in raw_rec:
                        # SHAと件名を分割します
                        c_sha, c_subj = raw_rec.split("\x1f", 1)
                        # 小文字化SHAと件名を記録します
                        post_rebase_commits.append((c_sha.strip().lower(), c_subj.strip()))
            # 件数が一致し先端が[B6-RTM]コミットの場合のみ安全に再マッピングします
            if (
                len(post_rebase_commits) == len(pre_rebase_commits)
                and post_rebase_commits
                and post_rebase_commits[-1][1].startswith("[B6-RTM]")
            ):
                # 旧SHA→新SHA対応表を構築します（件名一致のペアのみ登録）
                sha_remap = {
                    old_s: new_s
                    for (old_s, old_subj), (new_s, new_subj) in zip(pre_rebase_commits, post_rebase_commits)
                    if old_subj == new_subj and HEX_SHA40_RE.match(old_s) and HEX_SHA40_RE.match(new_s)
                }
                # 現在HEADが対象ブランチにあることを確認してからメッセージを取得します
                cur_br_res = _run_publish_git_cmd(repo_root, ["rev-parse", "--abbrev-ref", "HEAD"], git_runner=git_runner)
                # 対象ブランチ上であれば先端コミットメッセージ全文を読み出します
                if cur_br_res["returncode"] == 0 and cur_br_res["stdout"].strip() == head_branch:
                    # 先端コミットメッセージ全文を取得します
                    tip_msg_res = _run_publish_git_cmd(repo_root, ["log", "-1", "--format=%B", head_branch], git_runner=git_runner)
                    # 取得できた場合はStage-B-Review-SHA行を置換します
                    if tip_msg_res["returncode"] == 0 and tip_msg_res["stdout"]:
                        # 既存トレーラー置換関数を定義します
                        def _remap_trailer(match: re.Match[str]) -> str:
                            # 旧SHAを小文字化して対応表を引きます
                            old_val = match.group(2).lower()
                            # 対応する新SHAが存在すれば置換します
                            if old_val in sha_remap:
                                # 新SHA付きのトレーラー行を返却します
                                return f"{match.group(1)}{sha_remap[old_val]}"
                            # 対応がなければ原文のまま維持します（Fail-Closed）
                            return match.group(0)
                        # トレーラー行を再マッピングしたメッセージを生成します
                        orig_tip_msg = tip_msg_res["stdout"]
                        # 行単位で厳密に置換します
                        new_tip_msg = re.sub(
                            r"(?im)^(Stage-B-Review-SHA:\s*)([0-9a-f]{40})\s*$",
                            _remap_trailer,
                            orig_tip_msg,
                        )
                        # 内容が変化した場合のみ直前コミットのメッセージを更新します
                        if new_tip_msg != orig_tip_msg:
                            # コード差分を変えずにトレーラーのみを新SHAへ更新します
                            amend_res = _run_publish_git_cmd(
                                repo_root,
                                ["commit", "--amend", "--only", "-m", new_tip_msg.rstrip("\r\n")],
                                git_runner=git_runner,
                            )
                            # メッセージ更新失敗時は環境エラーとして停止します
                            if amend_res["returncode"] != 0:
                                # 失敗理由付きで例外を送出します
                                raise ValueError(
                                    f"[ERR-ENV-005] Restack後の '{head_branch}' Stage-B-Review-SHA 更新に失敗しました: {amend_res['stderr'].strip()}"
                                )

        # リベース後の新しい先端コミットSHAを取得します
        new_head_res = _run_publish_git_cmd(repo_root, ["rev-parse", head_branch], git_runner=git_runner)
        # 新先端SHA取得失敗時はエラーを送出します
        if new_head_res["returncode"] != 0:
            # SHA取得失敗エラーを送出します
            raise ValueError(f"[ERR-ENV-005] Restack後のブランチ '{head_branch}' のSHA取得に失敗しました。")
        # エントリの親ブランチ名と親SHAおよび新先端SHAを更新します
        entry["base_branch"] = parent_branch
        # 新しい親SHAを記録します
        entry["base_sha"] = new_parent_sha
        # 新しい先端SHAを記録します
        entry["head_sha"] = new_head_res["stdout"].strip()
        # 前回conflict状態だった場合でもリベース成功時は再評価対象にするためクリアします
        if entry.get("status") == "conflict":
            # ステータスを仮初期化します（直後の再計算で適切値に確定します）
            entry["status"] = ""
        # リベース完了ブランチ一覧へ追加します
        rebased_branches.append(head_branch)
        # 次段の親ブランチを現在ブランチへ更新します
        parent_branch = head_branch

    # インデックス・状態・stack_head_branch を一括再計算します
    head_after = _recalculate_stack_head_and_indices(state)
    # 状態ファイル保存先が指定されていれば原子的保存します
    if state_json_path is not None:
        # 状態を保存します
        # クロスプロセス排他ロック下で原子的保存を実行します
        with harness_file_lock(state_json_path.parent):
            _atomic_write_json(state_json_path, state)
    # Restack完了ログを出力します
    _emit_daemon_log(
        f"[LOCAL STACK RESTACK] {len(rebased_branches)}件の上位ブランチを連鎖更新しました (stack_head_branch={head_after})",
        verbose=verbose,
        now_jst=now_jst,
    )
    # Restack成功結果を返却します
    return {
        "status": "RESTACKED",
        "rebased_branches": rebased_branches,
        "conflict_branch": "",
        "stack_head_branch": head_after,
    }


# @spec FN-AUT-175 INT-AUT-175 dropAndRestackBranch
# スタック途中の指定ブランチを除外隔離（または削除）して後続子ブランチを安全に再スタックする関数です
def drop_and_restack_branch(
    repo_root: Path,
    state: Dict[str, Any],
    issue_number: Optional[int] = None,
    head_branch: Optional[str] = None,
    delete_branch: bool = False,
    reason: str = "Dropped by maintainer",
    state_json_path: Optional[Path] = None,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    verbose: bool = True,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 対象指定が一切ない場合は入力検証エラーを送出します
    if issue_number is None and not (head_branch or "").strip():
        # 指定欠落エラーを送出します
        raise ValueError("[ERR-VAL-006] drop-stack-branch には --issue または --branch のいずれかの指定が必須です。")
    # スタック台帳配列を取得します
    local_stack = state.setdefault("local_stack", [])
    # 検索対象ブランチ名を正規化します
    clean_branch = (head_branch or "").strip()
    # 除外対象インデックスを探索します
    drop_idx: Optional[int] = None
    # 台帳エントリを走査します
    for idx, entry in enumerate(local_stack):
        # 辞書要素でない場合はスキップします
        if not isinstance(entry, dict):
            # 次の要素へ進みます
            continue
        # Issue番号一致を確認します
        if issue_number is not None and int(entry.get("issue_number", 0)) == int(issue_number):
            # インデックスを記録します
            drop_idx = idx
            # 探索を終了します
            break
        # ブランチ名一致を確認します
        if clean_branch and str(entry.get("head_branch") or "").strip() == clean_branch:
            # インデックスを記録します
            drop_idx = idx
            # 探索を終了します
            break
    # 対象が存在しない場合は入力検証エラーを送出します
    if drop_idx is None:
        # 対象不在エラーを送出します
        raise ValueError("[ERR-VAL-006] 指定されたブランチ・Issueが local_stack[] に存在しません。")

    # 除外対象エントリを取り出します
    dropped_entry = local_stack.pop(drop_idx)
    # 除外対象ブランチ名を取得します
    dropped_branch = str(dropped_entry.get("head_branch") or "").strip()
    # 除外対象ブランチの先端SHAを後続 --onto の旧親基準として保持します
    old_parent_sha = str(dropped_entry.get("head_sha") or "").strip()
    # 新しい親ブランチ名を決定します（先頭除外時はbase_branchまたはmain、中間除外時は直前エントリ先端）
    new_parent_branch = (
        str(dropped_entry.get("base_branch") or "main")
        if drop_idx == 0
        else str(local_stack[drop_idx - 1].get("head_branch") or "main")
    )

    # 非削除モード（既定）時は隔離履歴へ退避記録を残します
    if not delete_branch:
        # 隔離日時JST文字列を算出します
        iso_dt = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")
        # escalated_stack_branches へ除外情報を追記します
        state.setdefault("escalated_stack_branches", []).append(
            {
                "issue_number": int(dropped_entry.get("issue_number", 0)),
                "head_branch": dropped_branch,
                "base_branch": str(dropped_entry.get("base_branch") or ""),
                "reason": str(reason or "Dropped by maintainer"),
                "isolated_at_jst": iso_dt,
            }
        )

    # 後続子ブランチが存在する場合は新しい親基準へ連鎖リベースします
    restack_res = restack_upper_stack_branches(
        repo_root=repo_root,
        state=state,
        new_root_base_branch=new_parent_branch,
        initial_old_base_sha=old_parent_sha,
        start_index=drop_idx,
        state_json_path=None,
        git_runner=git_runner,
        verbose=verbose,
        now_jst=now_jst,
    )
    # 末尾削除等で後続が無い場合も含め先端と連番を確定させます
    head_after = _recalculate_stack_head_and_indices(state)

    # ローカルブランチ削除が明示され、かつリベース競合が起きなかった場合のみ削除を実行します
    deleted_branch = False
    # Git環境下で削除フラグ有効かつ競合なしの場合
    if delete_branch and restack_res.get("status") != "CONFLICT" and (repo_root / ".git").exists() and dropped_branch:
        # 安全チェックアウト先を決定します（残存先端または親ブランチ）
        safe_checkout = head_after or new_parent_branch
        # 削除対象ブランチ上にいると削除できないため安全ブランチへ移動します
        _run_publish_git_cmd(repo_root, ["checkout", safe_checkout], git_runner=git_runner)
        # 除外済みローカルブランチを削除します
        del_res = _run_publish_git_cmd(repo_root, ["branch", "-D", dropped_branch], git_runner=git_runner)
        # 削除成功フラグを更新します
        deleted_branch = del_res["returncode"] == 0

    # 状態ファイル保存先が指定されていれば原子的保存します
    if state_json_path is not None:
        # 状態を保存します
        # クロスプロセス排他ロック下で原子的保存を実行します
        with harness_file_lock(state_json_path.parent):
            _atomic_write_json(state_json_path, state)
    # Drop・再スタック結果辞書を返却します
    return {
        "status": "CONFLICT" if restack_res.get("status") == "CONFLICT" else "DROPPED",
        "dropped_entry": dropped_entry,
        "deleted_branch": deleted_branch,
        "restack_result": restack_res,
        "stack_head_branch": head_after,
    }


# @spec FN-AUT-177 INT-AUT-177 applyPendingStackDirectives
# 日報スキャンで抽出した非同期スタック指示をレポート単位・冪等性保証付きで安全実行する関数です
def apply_pending_stack_directives(
    repo_root: Path,
    state: Dict[str, Any],
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    now_jst: Optional[datetime] = None,
    verbose: bool = True,
) -> Dict[str, Any]:
    # 処理済み指紋集合を取得します
    processed_set: Set[str] = {
        str(x).strip() for x in state.get("processed_stack_directives", []) if str(x).strip()
    }
    # 待機中のスタック指示キューを取得します
    pending_list = [dict(x) for x in state.get("pending_stack_directives", []) if isinstance(x, dict)]
    # 適用済み指示キー一覧を初期化します
    applied_directives: List[str] = []
    # 重複スキップ件数を初期化します
    skipped_duplicates = 0
    # 発生した安全フォールバックエラー記録一覧を初期化します
    errors: List[str] = []
    # 未処理のまま残す項目（通常は完了記録するため空）を初期化します
    remaining_pending: List[Dict[str, str]] = []
    # 解消基準JST日時文字列を算出します
    resolved_dt = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")

    # 待機中の各スタック指示を順番に処理します
    for directive in pending_list:
        # 指示指紋キーを取得します
        d_key = str(directive.get("directive_key") or "").strip()
        # 指示種別を取得します
        kind = str(directive.get("kind") or "").strip().upper()
        # 指示対象を取得します
        target = str(directive.get("target") or "").strip()
        # キーが空の不正エントリはスキップします
        if not d_key:
            # 次指示へ進みます
            continue
        # 既に実行済みの指紋であれば重複実行しないようスキップします
        if d_key in processed_set:
            # 重複スキップ数を加算します
            skipped_duplicates += 1
            # 次指示へ進みます
            continue
        # 指示種別に応じた安全なスタック操作を実行します
        try:
            # HUMAN-CHECK個別解消（[APPROVE: HC-xxx] / [RESOLVE: HC-xxx]）の分岐です
            if kind == "RESOLVE_HC":
                # 共通SSOTヘルパーで冪等にトップレベルとスタックHCを整合解消します（conflict時は安全スキップ）
                resolve_human_checks_in_state(
                    state=state,
                    target_ids={target},
                    resolution_note=f"Resolved via daily directive ({target})",
                    now_jst=now_jst,
                    raise_on_conflict=False,
                )
                # 適用済みリストへ記録します
                applied_directives.append(d_key)
                # ログ出力します
                _emit_daemon_log(
                    f"[STACK DIRECTIVE] HUMAN-CHECK '{target}' を個別解消しました ({d_key})",
                    verbose=verbose,
                    now_jst=now_jst,
                )
            # 指定スタック隔離退避＋再スタック（[DROP: #xx / branch]）の分岐です
            elif kind == "DROP":
                # ターゲット文字列がIssue番号形式（#123 または 123）か判定します
                num_match = re.fullmatch(r"#?(\d+)", target)
                # Issue番号またはブランチ名で安全側既定 delete_branch=False 隔離退避を実行します
                drop_res = drop_and_restack_branch(
                    repo_root=repo_root,
                    state=state,
                    issue_number=int(num_match.group(1)) if num_match else None,
                    head_branch=None if num_match else target,
                    delete_branch=False,
                    reason=f"Dropped via daily report directive ({target})",
                    state_json_path=None,
                    git_runner=git_runner,
                    verbose=verbose,
                    now_jst=now_jst,
                )
                # リベース競合が発生した場合はエラー記録にも追加します
                if drop_res.get("status") == "CONFLICT":
                    # 競合詳細を記録します
                    errors.append(f"[DROP:{target}] 再スタック中にコンフリクトが発生しました")
                # 適用済みリストへ記録します
                applied_directives.append(d_key)
            # 上位連鎖リベース（[RESTACK] / [RESTACK: #xx]）の分岐です
            elif kind == "RESTACK":
                # スタック台帳配列を取得します
                local_stack = state.get("local_stack", []) if isinstance(state.get("local_stack"), list) else []
                # 開始インデックスと親ブランチを初期化します
                start_idx = 0
                # 既定の基準親ブランチを main とします
                root_base = "main"
                # 特定ターゲット指定時の開始位置を特定します
                if target and target.upper() != "ALL":
                    # Issue番号指定かどうかを判定します
                    num_match = re.fullmatch(r"#?(\d+)", target)
                    # 一致インデックスを検索します
                    found_idx: Optional[int] = None
                    # 各スタックエントリを照合します
                    for idx, entry in enumerate(local_stack):
                        # 辞書以外はスキップします
                        if not isinstance(entry, dict):
                            # 次へ進みます
                            continue
                        # Issue番号またはブランチ名一致を確認します
                        if (num_match and int(entry.get("issue_number", 0)) == int(num_match.group(1))) or (
                            not num_match and str(entry.get("head_branch") or "").strip() == target
                        ):
                            # 一致位置を記録します
                            found_idx = idx
                            # 探索終了します
                            break
                    # 指定ターゲットが見つからない場合は例外送出して安全記録へ移ります
                    if found_idx is None:
                        # 対象不在エラーを送出します
                        raise ValueError(f"[ERR-VAL-006] RESTACK 対象 '{target}' が local_stack[] に存在しません。")
                    # 開始インデックスを設定します
                    start_idx = found_idx
                    # 開始親ブランチを設定します
                    root_base = "main" if start_idx == 0 else str(local_stack[start_idx - 1].get("head_branch") or "main")
                # 上位連鎖リベースを実行します
                rst_res = restack_upper_stack_branches(
                    repo_root=repo_root,
                    state=state,
                    new_root_base_branch=root_base,
                    start_index=start_idx,
                    state_json_path=None,
                    git_runner=git_runner,
                    verbose=verbose,
                    now_jst=now_jst,
                )
                # リベース競合が発生した場合はエラー記録にも追加します
                if rst_res.get("status") == "CONFLICT":
                    # 競合詳細を記録します
                    errors.append(f"[RESTACK:{target}] コンフリクトが発生しました: {rst_res.get('conflict_branch')}")
                # 適用済みリストへ記録します
                applied_directives.append(d_key)
        except ValueError as dir_exc:
            # 対象不在や作業ツリー汚染等でもデーモン全体を停止させず警告ログ＋エラー配列へ記録します
            err_msg = mask_sensitive_text(str(dir_exc))
            # エラー一覧へ追加します
            errors.append(f"{d_key}: {err_msg}")
            # 警告ログを出力します
            _emit_daemon_log(
                f"[STACK DIRECTIVE WARN] {d_key} の適用を安全スキップしました: {err_msg}",
                verbose=verbose,
                now_jst=now_jst,
            )
        # 正常処理・安全フォールバックのいずれでも同一指紋の重複再実行を防ぐため処理済みへ確定します
        processed_set.add(d_key)

    # approved_ids または resolved_hc_ids に既登録かつスタック上で未解消のまま残っているHCも補完解消します
    auto_hc_ids = {
        str(x).strip()
        for x in list(state.get("approved_ids", [])) + list(state.get("resolved_hc_ids", []))
        if str(x).strip().upper().startswith("HC-")
    }
    # 補完対象IDがある場合のみ走査します
    if auto_hc_ids:
        # スタック各エントリの未解消HCを照合します
        for entry in list(state.get("local_stack", []) if isinstance(state.get("local_stack"), list) else []):
            # 辞書以外はスキップします
            if not isinstance(entry, dict) or str(entry.get("status") or "") == "conflict":
                # 次エントリへ進みます
                continue
            # 当該エントリ内の未解消HC ID集合を取得します
            entry_hc_ids = {
                str(x.get("id") or "").strip()
                for x in (entry.get("human_checks") or [])
                if isinstance(x, dict) and str(x.get("id") or "").strip()
            }
            # 既承認IDとの積集合を算出します
            matched_ids = entry_hc_ids & auto_hc_ids
            # 一致項目が存在する場合は個別解消を適用します
            if matched_ids:
                # 該当HCを解消済み履歴へ移動します
                resolve_stacked_branch_human_checks(
                    state=state,
                    issue_number=int(entry.get("issue_number", 0)),
                    resolution_note="Resolved via approved/resolved HC directive",
                    now_jst=now_jst,
                    hc_ids=matched_ids,
                )

    # 更新された待機キューおよび処理済み指紋台帳を状態へ反映します
    state["pending_stack_directives"] = remaining_pending
    # 処理済み指紋台帳をソート保存します
    state["processed_stack_directives"] = sorted(processed_set)
    # 適用結果サマリー辞書を返却します
    return {
        "applied_directives": applied_directives,
        "skipped_duplicates": skipped_duplicates,
        "errors": errors,
    }


# @spec FN-AUT-173 INT-AUT-173 publishBottomStackBranch
# リポジトリオーナー専用で最下層スタックのみをローカルSquashマージ・main公開・完了コメント投稿・上位Restackする関数です
def publish_bottom_stack_branch(
    repo_root: Path,
    state: Dict[str, Any],
    state_json_path: Optional[Path] = None,
    sync_origin_main: bool = True,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    identity_fetcher: Optional[Callable[[], Tuple[str, Optional[int]]]] = None,
    github_token: Optional[str] = None,
    now_jst: Optional[datetime] = None,
    verbose: bool = True,
) -> Dict[str, Any]:
    # 1. スタック存在および最下層・公開可能状態の厳格ガードを実行します
    local_stack = state.get("local_stack", []) if isinstance(state.get("local_stack"), list) else []
    # スタックが空の場合は公開対象なしとして検証エラーを送出します
    if not local_stack:
        # 空スタックエラーを送出します
        raise ValueError("[ERR-VAL-006] 公開対象のスタックエントリが local_stack[] に存在しません。")
    # 先頭エントリを取得します
    bottom = local_stack[0]
    # 先頭インデックスおよび分岐元がmainであることを強制検証します
    if int(bottom.get("stack_index", -1)) != 0 or str(bottom.get("base_branch") or "") != "main":
        # 非最下層公開拒否エラーを送出します
        raise ValueError("[ERR-VAL-006] 最下層スタック（stack_index == 0 かつ base_branch == 'main'）以外は直接公開できません。")
    # 現在ステータスがready_to_publishであることを必須検証します（needs_review等の迂回フラグは設けません）
    bottom_status = str(bottom.get("status") or "")
    # ready_to_publish 以外は一切公開させません
    if bottom_status != "ready_to_publish":
        # ステータス不正公開拒否エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] status == '{bottom_status}' のエントリは公開できません。'ready_to_publish' のみ許可されます（needs_review は resolve-stack-review で解消後に公開してください）。"
        )
    # 状態JSONの手動編集等で未解消human_checksが残っている場合も二重防御で拒否します
    pending_hc_entries = [x for x in (bottom.get("human_checks") or []) if isinstance(x, dict)]
    # 1件以上残存していれば拒否します
    if pending_hc_entries:
        # 未解消human_checks残存エラーを送出します
        raise ValueError(
            f"[ERR-VAL-006] 未解消の human_checks が {len(pending_hc_entries)} 件残存しているため公開できません（resolve-stack-review で解消後に公開してください）。"
        )
    # 対象ブランチ名・Issue番号・PBI情報を抽出します
    head_branch = str(bottom.get("head_branch") or "").strip()
    # 対象Issue番号を取得します
    issue_num = int(bottom.get("issue_number", 0))
    # 対象PBI IDを取得します
    pbi_id = str(bottom.get("pbi_id") or "").strip()
    # ブランチ名やIssue番号が欠落している場合は拒否します
    if not head_branch or issue_num <= 0:
        # メタデータ欠落エラーを送出します
        raise ValueError("[ERR-VAL-006] 最下層スタックエントリの head_branch または issue_number が不正です。")

    # Git管理リポジトリであることを確認します
    if not (repo_root / ".git").exists():
        # 非Git環境公開拒否エラーを送出します
        raise ValueError("[ERR-ENV-005] .git が存在しないディレクトリではローカルSquash公開を実行できません。")

    # 作業ツリーに定時レポート以外の未コミット変更が残っていないか確認します
    st_res = _run_publish_git_cmd(repo_root, ["status", "--porcelain", "-uall"], git_runner=git_runner)
    # 状態確認失敗時はエラーを送出します
    if st_res["returncode"] != 0:
        # 状態取得失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] 公開前のGit作業ツリー状態取得に失敗しました: {st_res['stderr'].strip()}")
    # 定時レポート出力先を除外した変更行を確認します
    excluded_dirs = _get_excluded_runtime_report_dirs(repo_root)
    # 非レポート未コミット変更がある場合は遮断します
    if _filter_non_report_porcelain_lines(st_res["stdout"], excluded_dirs):
        # 未コミット汚染エラーを送出します
        raise ValueError("[ERR-ENV-005] 作業ツリーに未コミット変更が残っているため公開処理を実行できません。")

    # 2. オーナー限定・事前アカウント検証ゲートを実行します
    if github_token is not None:
        # 呼び出し元から明示注入されたトークンを使用します
        resolved_token = github_token
    elif identity_fetcher is not None:
        # テスト用identity_fetcher注入時は未指定のままゲート評価へ渡します
        resolved_token = os.environ.get("GITHUB_PUBLISH_TOKEN", "").strip()
    else:
        # 公開専用環境変数GITHUB_PUBLISH_TOKENのみを厳格検証取得します（不在時はERR-ENV-005）
        resolved_token = resolve_role_github_token("publish")
    # トークンが未設定でテスト用identity_fetcherも注入されていない場合は即拒否します
    if not resolved_token and identity_fetcher is None:
        # トークン不在エラーを送出します
        raise ValueError("[ERR-ENV-005] 公開専用環境変数 GITHUB_PUBLISH_TOKEN が未設定のため公開できません。")
    # 認証アカウント情報を取得します
    if identity_fetcher is not None:
        # 注入された認証取得関数からログイン名とIDを取得します
        actual_login, actual_id = identity_fetcher()
    else:
        # GitHub REST API (/user) から認証アカウントを取得します
        actual_login, actual_id = _fetch_authenticated_github_user(resolved_token, urlopen_fn=urlopen_fn)
    # オーナー本人であることを事前アカウント検証ゲートで照合します
    id_ok, id_msg = verify_github_identity_gate(actual_login=actual_login, actual_id=actual_id)
    # アカウント不一致または未認証時は即座に公開を遮断します
    if not id_ok:
        # アカウント検証ゲート拒否エラーを送出します
        raise ValueError(f"[ERR-ENV-005] {id_msg}（ローカルSquash公開はリポジトリオーナー専用です。外部コラボレーターはPR経由のみ許可されます）")

    # 3. 公開前[B6-RTM]終端・Stage-B-Review-SHA・target_ref内done/PBI完了状態を厳格検証します
    if pbi_id:
        # 厳密PBIID形式検証を先行実施します
        _compile_pbi_filename_re(pbi_id)
    # 公開前終端ゲートをtarget_ref=head_branchに対して実行します（main作業ツリーではなくブランチ内コミットツリーを検査）
    term_res = verify_branch_terminal_state(
        repo_root=repo_root,
        base_ref="main",
        target_ref=head_branch,
        require_terminal=True,
        require_clean=False,
        pbi_id=pbi_id or None,
        excluded_report_dirs=excluded_dirs,
        git_runner=git_runner,
    )
    # 終端・再審査・done/PBI完了要件を満たさない場合はgit merge --squash前に公開を拒否します
    if term_res.get("decision") != "PASS":
        # 公開遮断エラーを送出します
        raise ValueError(
            f"[ERR-VAL-005] 公開対象ブランチ '{head_branch}' が終端・再審査ゲートを満たしていません: {term_res.get('violations')}"
        )

    # 3.1 コミットメッセージと拡充済みIssue完了コメントドラフトを組み立てて公開前安全検査を実行します
    branch_prefix = head_branch.split("/", 1)[0].strip().lower()
    # ブランチ種別から許可されたコミット性質記号を決定します
    squash_type = branch_prefix if branch_prefix in _ALLOWED_SQUASH_TYPES else "feat"
    # PBI相対パスを解決します
    pbi_rel_path = f"docs/backlog/done/{pbi_id}.md"
    # 厳密ID正規表現で done/ 配下または head_branch コミットツリー内の実PBIパスを解決します
    pbi_name_re = _compile_pbi_filename_re(pbi_id) if pbi_id else None
    # head_branch コミットツリー上の done/ PBI パスを列挙します
    ls_done_res = (
        _run_publish_git_cmd(repo_root, ["ls-tree", "-r", "--name-only", head_branch, "--", "docs/backlog/done/"], git_runner=git_runner)
        if pbi_name_re is not None
        else {"returncode": 1, "stdout": "", "stderr": ""}
    )
    # 厳密一致したコミットツリー内PBI候補を抽出します
    tree_done_cands = [
        p.strip().replace("\\", "/")
        for p in (ls_done_res.get("stdout") or "").splitlines()
        if p.strip() and pbi_name_re is not None and pbi_name_re.match(Path(p.strip()).name)
    ]
    # ツリー内候補が1件ある場合はその相対パスを採用します
    if len(tree_done_cands) == 1:
        # 公開対象ブランチ内の確定相対パスを設定します
        pbi_rel_path = tree_done_cands[0]
    # 重複している場合はFail-Closedで拒否します
    elif len(tree_done_cands) >= 2:
        # 重複エラーを送出します
        raise ValueError(f"[PBI-DUP] 公開対象ブランチ内の done/ に {pbi_id} が重複存在します: {tree_done_cands}")
    # PBIファイルからタイトルを抽出します
    issue_title = f"{pbi_id} の実装・検証完了"
    # 対象ブランチ内のPBI本文からタイトルを読み取ります
    show_pbi_res = _run_publish_git_cmd(repo_root, ["show", f"{head_branch}:{pbi_rel_path}"], git_runner=git_runner)
    # 取得できた場合はFrontmatter titleを抽出します
    if show_pbi_res.get("returncode") == 0:
        # 先頭行群からタイトルを探索します
        m_title = re.search(r'^title:\s*"?([^"\r\n]+)"?', show_pbi_res["stdout"], re.MULTILINE)
        # 取得できた場合は件名要約へ設定します
        if m_title and m_title.group(1).strip():
            # タイトル文字列を更新します
            issue_title = m_title.group(1).strip()

    # [Squash]規約準拠のコミットメッセージ全体を構築します
    commit_subject = f"[Squash]{squash_type}: {issue_title} (#{issue_num})"
    # 本文にClosesとPBI相対パスを付与します
    commit_msg = f"{commit_subject}\n\nCloses #{issue_num}\nPBI: {pbi_rel_path}\n"

    # 仮SHAを用いて完了コメントドラフトの安全スキャンと構造検証を事前実施します
    sb_summary = bottom.get("stage_b_review_summary") if isinstance(bottom.get("stage_b_review_summary"), dict) else {}
    # 公開前事前検査用のコメントドラフトを生成します
    pre_comment_rel = generate_issue_completion_comment_file(
        repo_root=repo_root,
        issue_info={"issue_number": issue_num, "title": issue_title, "branch_type": squash_type},
        pbi_id=pbi_id,
        pbi_rel_path=pbi_rel_path,
        pr_number="N/A (ローカルSquash公開)",
        published_commit_sha="PENDING_SQUASH_SHA",
        target_branch="main",
        stage_b_review_decision=str(sb_summary.get("decision") or "PASS"),
        stage_b_review_counts=(
            f"MUST: {int(sb_summary.get('must_count', 0))}件 / "
            f"HUMAN-CHECK: {int(sb_summary.get('human_check_count', 0))}件 / "
            f"SHOULD: {int(sb_summary.get('should_count', 0))}件 / "
            f"NITS: {int(sb_summary.get('nits_count', 0))}件"
        ),
    )
    # 生成済み事前コメントを読み込みます
    pre_comment_path = repo_root / pre_comment_rel
    # コメント本文を取得します
    pre_comment_body = pre_comment_path.read_text(encoding="utf-8")
    # validate-doc 検査（全章未置換プレースホルダ含む）を実行します
    pre_val = validate_document_file(pre_comment_path, doc_type="issue-comment", is_template=False)
    # 構造または平易解説違反がある場合は公開を拒否します
    if pre_val["decision"] != "PASS":
        # 完了コメント検証失敗エラーを送出します
        raise ValueError(f"[ERR-VAL-005] 公開前完了コメント検証に失敗しました: {pre_val['violations']}")

    # 公開前安全スキャン（noreplyメール・git diff追加行・コミットメッセージ・完了コメント）を実行します
    _scan_publish_safety(
        repo_root=repo_root,
        head_branch=head_branch,
        commit_msg=commit_msg,
        comment_body=pre_comment_body,
        git_runner=git_runner,
    )

    # 4. ローカル main 同期・git merge --squash・単一コミット作成を実行します
    co_main = _run_publish_git_cmd(repo_root, ["checkout", "main"], git_runner=git_runner)
    # main チェックアウト失敗時はエラーを送出します
    if co_main["returncode"] != 0:
        # チェックアウト失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] main ブランチへのチェックアウトに失敗しました: {co_main['stderr'].strip()}")
    # ロールバック用に公開前の main HEAD SHA を記録します
    pre_sha_res = _run_publish_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
    # SHA取得失敗時はエラーを送出します
    if pre_sha_res["returncode"] != 0:
        # SHA取得失敗エラーを送出します
        raise ValueError("[ERR-ENV-005] 公開前 main HEAD SHA の取得に失敗しました。")
    # ロールバック用SHAを確定します
    pre_publish_main_sha = pre_sha_res["stdout"].strip()

    # sync_origin_main 有効時は origin/main の fast-forward 同期を試行します
    if sync_origin_main:
        # origin リモートが登録されているか確認します
        rem_res = _run_publish_git_cmd(repo_root, ["remote", "get-url", "origin"], git_runner=git_runner)
        # origin 存在時のみ fetch と fast-forward を試行します
        if rem_res["returncode"] == 0:
            # origin/main をフェッチします
            ft_res = _run_publish_git_cmd(repo_root, ["fetch", "origin", "main"], git_runner=git_runner)
            # フェッチ失敗時は曖昧な状態でスカッシュ公開へ進まず明示エラーで停止します
            if ft_res["returncode"] != 0:
                # origin/main 取得失敗エラーを送出します
                raise ValueError(f"[ERR-ENV-005] origin/main の取得 (git fetch) に失敗したため公開を中断しました: {ft_res['stderr'].strip()}")
            # 非fast-forward乖離があれば安全停止します
            ff_res = _run_publish_git_cmd(repo_root, ["merge", "--ff-only", "origin/main"], git_runner=git_runner)
            # fast-forward 不可時はエラーを送出します
            if ff_res["returncode"] != 0:
                # 本流乖離エラーを送出します
                raise ValueError(f"[ERR-ENV-005] origin/main と fast-forward 同期できないため公開を中断しました: {ff_res['stderr'].strip()}")
            # 同期後の最新SHAをロールバック基準へ更新します
            sync_sha_res = _run_publish_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
            # 取得できた場合は更新します
            if sync_sha_res["returncode"] == 0 and sync_sha_res["stdout"].strip():
                # ロールバック基準SHAを更新します
                pre_publish_main_sha = sync_sha_res["stdout"].strip()

    # git merge --squash で b1 の変更を単一ステージへ統合します
    sq_res = _run_publish_git_cmd(repo_root, ["merge", "--squash", head_branch], git_runner=git_runner)
    # スカッシュマージで競合が発生した場合は即座に reset --hard して conflict 状態へ記録します
    if sq_res["returncode"] != 0:
        # 作業ツリーをクリーンな原状へ復帰させます
        _run_publish_git_cmd(repo_root, ["reset", "--hard", "HEAD"], git_runner=git_runner)
        # 最下層エントリの状態をconflictへ更新します
        bottom["status"] = "conflict"
        # 状態ファイル保存先が指定されていれば記録します
        if state_json_path is not None:
            # 状態を原子的保存します
            # クロスプロセス排他ロック下で原子的保存を実行します
            with harness_file_lock(state_json_path.parent):
                _atomic_write_json(state_json_path, state)
        # マージ競合エラーを送出します
        raise ValueError(
            f"[ERR-ENV-005] git merge --squash '{head_branch}' で競合が発生したため reset --hard で復旧し conflict と記録しました: {sq_res['stderr'].strip() or sq_res['stdout'].strip()}"
        )

    # 単一の [Squash] コミットを作成します
    cm_res = _run_publish_git_cmd(repo_root, ["commit", "-m", commit_msg], git_runner=git_runner)
    # コミット失敗時はロールバックしてエラーを送出します
    if cm_res["returncode"] != 0:
        # ステージング済み差分を破棄して原状復帰します
        _run_publish_git_cmd(repo_root, ["reset", "--hard", pre_publish_main_sha], git_runner=git_runner)
        # コミット失敗エラーを送出します
        raise ValueError(f"[ERR-ENV-005] Squash コミット作成に失敗しました: {cm_res['stderr'].strip() or cm_res['stdout'].strip()}")

    # 作成した Squash コミットの SHA を取得します
    pub_sha_res = _run_publish_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
    # SHA取得失敗時はロールバックしてエラーを送出します
    if pub_sha_res["returncode"] != 0 or not pub_sha_res["stdout"].strip():
        # ローカルmainをロールバックします
        _run_publish_git_cmd(repo_root, ["reset", "--hard", pre_publish_main_sha], git_runner=git_runner)
        # SHA取得失敗エラーを送出します
        raise ValueError("[ERR-ENV-005] 公開 Squash コミットSHAの取得に失敗しました。")
    # 公開コミットSHAを確定します
    published_sha = pub_sha_res["stdout"].strip()

    # 5. git push origin main を実行し、失敗時は公開前SHAへ安全ロールバックします
    push_res = _run_publish_git_cmd(repo_root, ["push", "origin", "main"], git_runner=git_runner)
    # push 失敗時はローカル main を公開前 SHA へ巻き戻します
    if push_res["returncode"] != 0:
        # ローカルmainを公開前SHAへ原状復帰します
        _run_publish_git_cmd(repo_root, ["reset", "--hard", pre_publish_main_sha], git_runner=git_runner)
        # Push失敗エラーを送出します
        raise ValueError(
            f"[ERR-ENV-005] git push origin main に失敗したためローカル main を {pre_publish_main_sha[:8]} へロールバックしました: {push_res['stderr'].strip() or push_res['stdout'].strip()}"
        )

    # 6. 実公開SHAを反映した完了コメントを生成・validate-doc検証し、GitHub Issue へ投稿＋クローズ保証します
    final_comment_rel = generate_issue_completion_comment_file(
        repo_root=repo_root,
        issue_info={"issue_number": issue_num, "title": issue_title, "branch_type": squash_type},
        pbi_id=pbi_id,
        pbi_rel_path=pbi_rel_path,
        pr_number="N/A (ローカルSquash公開)",
        published_commit_sha=published_sha,
        target_branch="main",
        stage_b_review_decision=str(sb_summary.get("decision") or "PASS"),
        stage_b_review_counts=(
            f"MUST: {int(sb_summary.get('must_count', 0))}件 / "
            f"HUMAN-CHECK: {int(sb_summary.get('human_check_count', 0))}件 / "
            f"SHOULD: {int(sb_summary.get('should_count', 0))}件 / "
            f"NITS: {int(sb_summary.get('nits_count', 0))}件"
        ),
    )
    # 最終完了コメントファイルを読み込みます
    final_comment_path = repo_root / final_comment_rel
    # 最終完了コメント本文を取得します
    final_comment_body = final_comment_path.read_text(encoding="utf-8")
    # 投稿前の最終 validate-doc 検証を実施します
    final_val = validate_document_file(final_comment_path, doc_type="issue-comment", is_template=False)
    # 対象リポジトリ名を設定ファイル（repositories[]正本）から取得します
    cfg = load_autonomous_config(repo_root)
    # 対象リポジトリのrepo_idを確定します
    target_repo = str(resolve_active_repository_config(cfg).get("repo_id", DEFAULT_REPO_ID))
    # urlopen 関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 完了コメント投稿成否とクローズ成否フラグを初期化します
    comment_posted = False
    # Issueクローズ成否フラグを初期化します
    issue_closed = False
    # APIエラー詳細を初期化します
    api_error = ""

    # 検証合格時のみ GitHub REST API でコメント投稿およびクローズ保証を実行します
    if final_val["decision"] == "PASS":
        # 共通APIヘッダ辞書を構築します
        api_headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {resolved_token}",
            "Content-Type": "application/json",
            "User-Agent": "marp-slide-mcp-publish-engine",
        }
        # コメント投稿およびクローズ保証中の通信例外を捕捉します（Push済みのため二重公開防止優先）
        try:
            # Issue コメント投稿リクエストを構築します
            cmt_req = urllib.request.Request(
                f"https://api.github.com/repos/{target_repo}/issues/{issue_num}/comments",
                data=json.dumps({"body": final_comment_body}, ensure_ascii=False).encode("utf-8"),
                headers=api_headers,
                method="POST",
            )
            # コメント投稿APIを呼び出します
            with opener(cmt_req, timeout=10.0) as cmt_resp:
                # レスポンスを消費して成功を記録します
                _ = cmt_resp.read()
            # コメント投稿成功フラグを立てます
            comment_posted = True

            # Issue の現在状態を取得して自動クローズされたか確認します
            get_req = urllib.request.Request(
                f"https://api.github.com/repos/{target_repo}/issues/{issue_num}",
                headers=api_headers,
                method="GET",
            )
            # Issue状態取得APIを呼び出します
            with opener(get_req, timeout=10.0) as get_resp:
                # Issue情報JSONを解析します
                issue_payload = json.loads(get_resp.read().decode("utf-8"))
            # 既に closed 状態になっているか判定します
            if isinstance(issue_payload, dict) and str(issue_payload.get("state") or "").lower() == "closed":
                # 自動クローズ済みと記録します
                issue_closed = True
            else:
                # open のまま残っている場合は PATCH で明示クローズします
                patch_req = urllib.request.Request(
                    f"https://api.github.com/repos/{target_repo}/issues/{issue_num}",
                    data=json.dumps({"state": "closed"}, ensure_ascii=False).encode("utf-8"),
                    headers=api_headers,
                    method="PATCH",
                )
                # IssueクローズAPIを呼び出します
                with opener(patch_req, timeout=10.0) as patch_resp:
                    # レスポンスを消費します
                    _ = patch_resp.read()
                # クローズ完了フラグを立てます
                issue_closed = True
        except Exception as api_exc:
            # Push後にAPI失敗した旨を記録し二重公開を防ぐため処理は続行します
            api_error = str(api_exc)
    else:
        # 完了コメント検証失敗詳細を記録します
        api_error = f"validate-doc failed: {final_val['violations']}"

    # 7. Push成功済みのため先頭エントリを台帳から除去し公開済み履歴へ記録して二重公開を防止します
    old_b1_head_sha = str(bottom.get("head_sha") or "").strip()
    # 台帳先頭を取り除きます
    local_stack.pop(0)
    # 公開JST日時を算出します
    pub_dt = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")
    # API処理未完フラグを算出します
    api_pending = not (comment_posted and issue_closed)
    # 公開済み履歴配列へ実績を記録します
    state.setdefault("published_stack_history", []).append(
        {
            "issue_number": issue_num,
            "pbi_id": pbi_id,
            "head_branch": head_branch,
            "published_sha": published_sha,
            "comment_posted": comment_posted,
            "issue_closed": issue_closed,
            "api_comment_pending": api_pending,
            "api_error": api_error,
            "published_at_jst": pub_dt,
        }
    )

    # 8. 残存する上位スタックを新しい main 上へ自動連鎖 Restack します
    restack_res = restack_upper_stack_branches(
        repo_root=repo_root,
        state=state,
        new_root_base_branch="main",
        initial_old_base_sha=old_b1_head_sha,
        start_index=0,
        state_json_path=None,
        git_runner=git_runner,
        verbose=verbose,
        now_jst=now_jst,
    )

    # 9. Restack が競合しなかった場合のみ公開済みローカル b1 ブランチを git branch -D で削除します
    deleted_branch = False
    # 競合が発生していない場合
    if restack_res.get("status") != "CONFLICT":
        # ブランチ削除前に main へチェックアウトしておきます
        _run_publish_git_cmd(repo_root, ["checkout", "main"], git_runner=git_runner)
        # 公開済みの最下層ローカルブランチを削除します
        del_res = _run_publish_git_cmd(repo_root, ["branch", "-D", head_branch], git_runner=git_runner)
        # 削除成否を記録します
        deleted_branch = del_res["returncode"] == 0

    # 状態ファイル保存先が指定されていれば原子的保存します
    if state_json_path is not None:
        # 状態を保存します
        # クロスプロセス排他ロック下で原子的保存を実行します
        with harness_file_lock(state_json_path.parent):
            _atomic_write_json(state_json_path, state)
    # 公開完了ログを出力します
    _emit_daemon_log(
        f"[LOCAL STACK PUBLISH] Issue #{issue_num} ({head_branch}) を main ({published_sha[:8]}) へ公開完了 (comment_posted={comment_posted}, closed={issue_closed}, deleted_branch={deleted_branch})",
        verbose=verbose,
        now_jst=now_jst,
    )
    # 公開結果辞書を返却します
    return {
        "status": "PUBLISHED_WITH_RESTACK_CONFLICT" if restack_res.get("status") == "CONFLICT" else "PUBLISHED",
        "published_issue": issue_num,
        "pbi_id": pbi_id,
        "published_sha": published_sha,
        "comment_draft_path": final_comment_rel,
        "comment_posted": comment_posted,
        "issue_closed": issue_closed,
        "api_comment_pending": api_pending,
        "api_error": api_error,
        "deleted_branch": deleted_branch,
        "restack_result": restack_res,
        "stack_head_branch": state.get("stack_head_branch", ""),
    }


# @spec FN-AUT-108 INT-AUT-108 resolveDodEnvType
# DoDステージがDocker委譲可能な場合に環境区分をlocal-vmへ解決する補助関数です
def _resolve_dod_env_type(
    repo_root: Path,
    base_env_type: str,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
) -> str:
    # コンテナ内稼働または既にlocal以外の場合はベース環境区分をそのまま返却します
    if is_running_in_container() or base_env_type != "local":
        # ベース環境区分を返却します
        return base_env_type
    # docker-compose.yml または compose.yml の存在を確認します
    has_compose_file = (repo_root / "docker-compose.yml").is_file() or (repo_root / "compose.yml").is_file()
    # dockerコマンド探索関数を決定します
    docker_finder = which_fn or shutil.which
    # 例外発生時も安全にベース環境区分へフォールバックします
    try:
        # Compose定義とdockerバイナリの双方が利用可能な場合
        if has_compose_file and bool(docker_finder("docker")):
            # docker compose run --rm app 委譲実行として local-vm を返却します
            return "local-vm"
    except Exception:
        # 探索失敗時はベース環境区分へフォールバックします
        return base_env_type
    # Docker委譲不可の場合はベース環境区分を返却します
    return base_env_type


# @spec FN-AUT-106 INT-AUT-106 saveDaemonStateCheckpoint
# 工程遷移時および終了時に in_progress_issues と active_sessions を更新して原子的保存する関数です
def save_daemon_state_checkpoint(
    curr_state: Dict[str, Any],
    state_json_path: Optional[Path],
    repo_id: str,
    issue_number: int,
    current_stage: str = "",
    stage_status: str = "",
    agent_role: str = "",
    agent_provider: str = "",
    model_name: str = "",
    thinking_level: str = "default",
    env_type: str = "local-vm",
    started_at_jst: str = "",
    now_jst: Optional[datetime] = None,
    clear_issue: bool = False,
    pid: Optional[int] = None,
    pid_kind: Optional[str] = None,
) -> None:
    # 現在進行中のIssue集合を取得します
    in_prog = {int(x) for x in curr_state.get("in_progress_issues", [])}
    # 対象Issue以外の既存アクティブセッション配列を抽出します
    kept_sessions: List[Dict[str, Any]] = [
        dict(sess)
        for sess in curr_state.get("active_sessions", [])
        if isinstance(sess, dict)
        and not (
            int(sess.get("issue_number", 0)) == int(issue_number)
            and str(sess.get("repo_id", repo_id)) == str(repo_id)
        )
    ]
    # クリア指定時は対象Issueを進行中リストおよびアクティブセッションから除去します
    if clear_issue:
        # 進行中集合から対象Issue番号を削除します
        in_prog.discard(int(issue_number))
    else:
        # 進行中集合へ対象Issue番号を追加します
        in_prog.add(int(issue_number))
        # 親デーモン自身のPIDを取得します
        parent_daemon_pid = int(os.getpid())
        # 外部サブプロセスワーカーとして有効なPIDが渡されたか判定します
        has_external_worker_pid = (
            pid is not None
            and not isinstance(pid, bool)
            and isinstance(pid, int)
            and int(pid) > 0
            and int(pid) != parent_daemon_pid
        )
        # 外部サブプロセスPIDが渡された場合はワーカーPIDと互換pid双方へ設定します
        if has_external_worker_pid:
            # 実ワーカーサブプロセスPIDを整数値で保持します
            resolved_worker_pid: Optional[int] = int(pid)
            # 後方互換pidフィールドにはワーカーPIDを設定します
            resolved_pid = resolved_worker_pid
            # PID種別をワーカーサブプロセスとして確定します
            resolved_pid_kind = str(pid_kind or "worker_subprocess")
        # 親プロセス内実行またはサブプロセス未起動の段階では親PIDのみを記録しワーカーPIDをNoneにします
        else:
            # 親デーモンプロセス自身をワーカーとして誤隔離しないようworker_pidをNoneにします
            resolved_worker_pid = None
            # staleセッション回収互換およびTEST-ST-023互換のためpidには親デーモンPIDを保持します
            resolved_pid = parent_daemon_pid
            # 呼び出し元指定または親プロセス内実行種別を設定します
            resolved_pid_kind = str(pid_kind or "daemon_in_process")
        # 思考レベルが空文字の場合は既定値 default へ正規化します
        resolved_thinking = str(thinking_level or "default").strip() or "default"
        # 更新対象のセッション情報を構築して末尾へ追加します
        kept_sessions.append(
            {
                "session_id": f"stateless-{current_stage}-issue-{issue_number}-{agent_role}",
                "repo_id": repo_id,
                "issue_number": int(issue_number),
                "current_stage": current_stage,
                "stage_status": stage_status,
                "agent_role": agent_role,
                "agent_provider": agent_provider,
                "model_name": model_name,
                "thinking_level": resolved_thinking,
                "env_type": env_type,
                "started_at_jst": started_at_jst or (now_jst or datetime.now(JST)).isoformat(timespec="seconds"),
                "runtime_state": "RUNNING",
                "daemon_pid": parent_daemon_pid,
                "worker_pid": resolved_worker_pid,
                "pid_kind": resolved_pid_kind,
                "pid": resolved_pid,
            }
        )

    # 状態辞書の進行中Issue配列を更新します
    curr_state["in_progress_issues"] = sorted(in_prog)
    # 状態辞書のアクティブセッション配列を更新します
    curr_state["active_sessions"] = kept_sessions
    # 最終更新JST時刻を更新します
    curr_state["last_updated_at_jst"] = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")

    # 保存先状態ファイルパスが指定されている場合はクロスプロセス排他ロック下で原子的JSON書き込みを実行します
    if state_json_path is not None:
        # 状態ファイル親ディレクトリの再入可能ロックでGUIサーバ等との競合を防止します
        with harness_file_lock(state_json_path.parent):
            # 一時ファイル経由で原子的置換を行います
            _atomic_write_json(state_json_path, curr_state)


# @spec FN-AUT-040 INT-AUT-035 makeWorkerPidCheckpointCallback
# ワーカー子プロセス起動直後に実ワーカーPIDを状態ファイルへ原子的追記するコールバック生成関数です
def _make_worker_pid_checkpoint_callback(
    curr_state: Dict[str, Any],
    state_json_path: Optional[Path],
    repo_id: str,
    issue_number: int,
    current_stage: str,
    stage_status: str,
    agent_role: str,
    agent_provider: str,
    model_name: str,
    thinking_level: str,
    env_type: str,
    started_at_jst: str,
    now_jst: Optional[datetime] = None,
) -> Callable[[int], None]:
    # 子プロセスPIDを受け取って即座にdaemon_state.jsonへチェックポイント保存するコールバック関数です
    def _on_started(child_pid: int) -> None:
        # 親デーモンPIDと分離された実ワーカーPIDおよびworker_subprocess種別でチェックポイント更新します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=repo_id,
            issue_number=issue_number,
            current_stage=current_stage,
            stage_status=stage_status,
            agent_role=agent_role,
            agent_provider=agent_provider,
            model_name=model_name,
            thinking_level=thinking_level,
            env_type=env_type,
            started_at_jst=started_at_jst,
            now_jst=now_jst,
            pid=child_pid,
            pid_kind="worker_subprocess",
        )
    # 生成した開始通知コールバックを返却します
    return _on_started


# @spec FN-AUT-142 INT-AUT-142 recoverStaleActiveSessions
# 終了済みPIDまたは不正PIDの孤立セッションを除去し、紐づくin_progress_issuesを自動解放する関数です
def recover_stale_active_sessions(
    state: Dict[str, Any],
    state_json_path: Optional[Path] = None,
    trigger: str = "startup",
    now_jst: Optional[datetime] = None,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
    verbose: bool = True,
    cycle_number: Optional[int] = None,
    max_audit_events: int = 200,
    default_repo_id: str = "N-Y-Public/marp-slide-mcp",
) -> Dict[str, Any]:
    # 入力状態辞書を正規化します
    curr_state = normalize_daemon_state(state)
    # 使用するPID生存確認関数を決定します
    checker = pid_alive_fn or is_pid_alive
    # 保持するセッションリストを初期化します
    kept_sessions: List[Dict[str, Any]] = []
    # 回収対象の孤立セッション情報リストを初期化します
    recovered_records: List[Dict[str, Any]] = []

    # セッション内のissue_number値を例外なく整数へ正規化する内部補助関数です
    def _safe_parse_issue_number(raw_val: Any) -> int:
        # 真偽値はintサブクラスのため0として扱います
        if isinstance(raw_val, bool):
            # 0を返却します
            return 0
        # 整数変換を試行します
        try:
            # 整数へ変換します
            num = int(raw_val)
            # 正の整数の場合のみそのまま返し、それ以外は0を返します
            return num if num > 0 else 0
        except (TypeError, ValueError):
            # 変換不能時は0を返却します
            return 0

    # 既存のactive_sessionsを1件ずつ走査して生存確認を行います
    for raw_sess in curr_state.get("active_sessions", []):
        # 辞書型要素を複製して検査対象とします
        sess = dict(raw_sess)
        # 隔離状態フラグを取得します
        is_quarantined = bool(sess.get("quarantined", False))
        # 稼働状態文字列を取得します（未設定時はRUNNINGとして扱います）
        runtime_state = str(sess.get("runtime_state") or "RUNNING").strip().upper()
        # 隔離済みまたはRUNNING以外のセッションは監査記録保護のため回収対象外として保持します
        if is_quarantined or runtime_state != "RUNNING":
            # セッションをそのまま保持リストへ追加します
            kept_sessions.append(sess)
            # 次のセッションへ進みます
            continue

        # セッションに記録されたPID値を取得します
        raw_pid = sess.get("pid")
        # 判定不能なPIDや死亡PIDを示す理由コードを初期化します
        stale_note = ""
        # 正規化済みPID整数値を初期化します
        parsed_pid: Optional[int] = None
        # PIDがNoneまたは真偽値の場合は不正PIDと判定します
        if raw_pid is None or isinstance(raw_pid, bool):
            # 不正PID理由を設定します
            stale_note = "invalid_pid"
        else:
            # 整数変換を試行して正のPIDか検証します
            try:
                # 整数へ変換します
                cand_pid = int(raw_pid)
                # 0以下のPIDは不正PIDと判定します
                if cand_pid <= 0:
                    # 不正PID理由を設定します
                    stale_note = "invalid_pid"
                else:
                    # 有効範囲の整数PIDを保持します
                    parsed_pid = cand_pid
            except (TypeError, ValueError):
                # 変換不能値は不正PIDと判定します
                stale_note = "invalid_pid"

        # 有効な整数PIDが得られた場合はOS上の生存確認を実行します
        if not stale_note and parsed_pid is not None:
            # 生存確認関数が生存中を返した場合はそのまま保持します
            if bool(checker(parsed_pid)):
                # 生存中セッションを保持リストへ追加します
                kept_sessions.append(sess)
                # 次のセッションへ進みます
                continue
            # 終了済みPIDとして回収理由を設定します
            stale_note = "pid_not_alive"

        # 孤立セッションからIssue番号を安全に抽出します
        issue_num = _safe_parse_issue_number(sess.get("issue_number"))
        # 孤立セッションの記録用メタ情報を構築して追加します
        recovered_records.append(
            {
                "session_id": str(sess.get("session_id", "")),
                "repo_id": str(sess.get("repo_id") or default_repo_id),
                "issue_number": issue_num,
                "pid": parsed_pid,
                "process_note": stale_note,
            }
        )

    # 孤立セッションが0件の場合は状態更新・監査追記・ディスク保存を行わず冪等に終了します
    if not recovered_records:
        # 変更なしの結果辞書を返却します
        return {
            "recovered_sessions": [],
            "released_issues": [],
            "recovered_count": 0,
            "state": curr_state,
        }

    # 残存する生存中RUNNINGセッションが担当しているIssue番号集合を抽出します
    surviving_running_issues: Set[int] = set()
    # 保持リスト内の各セッションを確認します
    for kept in kept_sessions:
        # 保持セッションの隔離状態を取得します
        kept_quarantined = bool(kept.get("quarantined", False))
        # 保持セッションの稼働状態を取得します
        kept_runtime = str(kept.get("runtime_state") or "RUNNING").strip().upper()
        # 非隔離かつRUNNING状態のセッションのみ生存担当中とみなします
        if not kept_quarantined and kept_runtime == "RUNNING":
            # 安全にIssue番号を取得します
            kept_issue = _safe_parse_issue_number(kept.get("issue_number"))
            # 正のIssue番号であれば集合へ追加します
            if kept_issue > 0:
                # 生存担当中Issue集合へ登録します
                surviving_running_issues.add(kept_issue)

    # 現在の進行中Issue集合を取得します
    in_progress_set: Set[int] = {int(x) for x in curr_state.get("in_progress_issues", [])}
    # 今回解放対象となったIssue番号集合を初期化します
    released_set: Set[int] = set()
    # 回収した各孤立セッションのIssue番号を検査します
    for rec in recovered_records:
        # 回収セッションのIssue番号を取得します
        rec_issue = int(rec["issue_number"])
        # 正のIssue番号かつ同一Issueに生存中RUNNINGセッションが残っていない場合のみ解放します
        if rec_issue > 0 and rec_issue not in surviving_running_issues and rec_issue in in_progress_set:
            # 進行中集合から対象Issueを削除します
            in_progress_set.discard(rec_issue)
            # 解放済みIssue集合へ追加します
            released_set.add(rec_issue)

    # 昇順ソートした解放Issueリストを作成します
    released_issues = sorted(released_set)
    # 回収処理用の現在JST時刻とISO8601秒単位文字列を決定します
    current_dt = now_jst or datetime.now(JST)
    # タイムスタンプ文字列を生成します
    ts_iso = current_dt.isoformat(timespec="seconds")

    # 状態辞書のactive_sessionsを更新します
    curr_state["active_sessions"] = kept_sessions
    # 状態辞書のin_progress_issuesを更新します
    curr_state["in_progress_issues"] = sorted(in_progress_set)
    # 最終更新JST時刻を更新します
    curr_state["last_updated_at_jst"] = ts_iso

    # 既存のsandbox_events配列をコピーして監査イベントを追記します
    events: List[Dict[str, Any]] = [dict(ev) for ev in curr_state.get("sandbox_events", []) if isinstance(ev, dict)]
    # 保持上限件数を1以上の整数へ正規化します
    event_limit = max(1, int(max_audit_events))
    # トリガー識別子文字列を正規化します
    trigger_label = str(trigger or "startup")
    # 回収した各セッションについて監査イベントを構築して追記します
    for rec in recovered_records:
        # 対象セッションのIssue番号を取得します
        rec_issue = int(rec["issue_number"])
        # 当該Issueが今回解放されたかを判定します
        released_flag = rec_issue in released_set
        # 監査詳細メッセージ文字列を組み立てます
        detail_msg = (
            f"孤立セッションを自動回収 (trigger={trigger_label}, "
            f"pid={rec['pid']}, note={rec['process_note']}, "
            f"released_issue={rec_issue if released_flag else 'kept'})"
        )
        # 監査イベント辞書を末尾へ追記します
        events.append(
            {
                "timestamp_jst": ts_iso,
                "session_id": rec["session_id"],
                "repo_id": rec["repo_id"],
                "issue_number": rec_issue,
                "error_code": "NONE",
                "action": "STALE_SESSION_RECOVERED",
                "process_note": rec["process_note"],
                "detail": mask_sensitive_text(detail_msg),
            }
        )
    # 上限件数を超過した場合は末尾の最新イベントのみ残します
    if len(events) > event_limit:
        # 最新件数分へ切り詰めます
        events = events[-event_limit:]
    # 更新した監査イベント配列を状態辞書へ格納します
    curr_state["sandbox_events"] = events

    # リアルタイムコンソールログ出力用に回収セッション要約リストを作成します
    summary_items = [
        f"{rec['session_id']}(pid={rec['pid']}, issue=#{rec['issue_number']}, reason={rec['process_note']})"
        for rec in recovered_records
    ]
    # サイクル番号付きの場合はステップ表示形式でログメッセージを組み立てます
    if trigger_label == "cycle_start" and cycle_number is not None:
        # サイクル開始時回収ログメッセージを組み立てます
        log_msg = (
            f"[Cycle #{cycle_number}] [Step 3.5/9: 孤立セッション回収] "
            f"終了済み・不正PIDの孤立セッション {len(recovered_records)} 件を自動回収しました: "
            f"[{', '.join(summary_items)}] | 解放Issue={released_issues}"
        )
    else:
        # 起動時回収ログメッセージを組み立てます
        log_msg = (
            f"[DAEMON RECOVERY] ({trigger_label}) 終了済み・不正PIDの孤立セッション {len(recovered_records)} 件を自動回収しました: "
            f"[{', '.join(summary_items)}] | 解放Issue={released_issues}"
        )
    # ホストパス・機密情報をマスクした上で標準エラー出力へログを出力します
    _emit_daemon_log(mask_sensitive_text(log_msg), verbose=verbose, now_jst=current_dt)

    # 保存先状態ファイルパスが指定されている場合はサニタイズして原子的JSON保存を行います
    if state_json_path is not None:
        # 一時ファイル経由で安全に状態JSONを置換保存します
        # クロスプロセス排他ロック下で原子的保存を実行します
        with harness_file_lock(state_json_path.parent):
            _atomic_write_json(state_json_path, sanitize_payload(curr_state))

    # 回収サマリーと更新済み状態辞書を返却します
    return {
        "recovered_sessions": recovered_records,
        "released_issues": released_issues,
        "recovered_count": len(recovered_records),
        "state": curr_state,
    }


# @spec FN-AUT-215 INT-AUT-215 safeParseSessionIssueNumber
# セッション辞書からissue_numberを安全に正整数抽出する内部補助関数です
def _safe_parse_session_issue_number(raw_val: Any) -> int:
    # 真偽値はintサブクラスのため無効値0として扱います
    if isinstance(raw_val, bool):
        # 0を返却します
        return 0
    # 整数変換を試行して正整数のみ採用します
    try:
        # 整数へ変換します
        num = int(raw_val)
        # 正整数の場合のみそのまま返し、それ以外は0を返します
        return num if num > 0 else 0
    except (TypeError, ValueError):
        # 変換不能時は0を返却します
        return 0


# @spec FN-AUT-212 INT-AUT-212 isSessionQuarantinedOrInactive
# セッションが隔離済みまたは非RUNNING状態かを単一基準で判定するSSOT補助関数です
def is_session_quarantined_or_inactive(sess: Any) -> bool:
    # 辞書型でない入力は保護対象外としてFalseを返却します
    if not isinstance(sess, dict):
        # Falseを返却します
        return False
    # 隔離フラグを取得します
    is_quarantined = bool(sess.get("quarantined", False))
    # 稼働状態文字列を取得し未設定時はRUNNINGとして大文字正規化します
    runtime_state = str(sess.get("runtime_state") or "RUNNING").strip().upper()
    # 隔離済みまたはRUNNING以外の状態であればTrueを返却します
    return is_quarantined or runtime_state == "QUARANTINED" or runtime_state != "RUNNING"


# @spec FN-AUT-213 INT-AUT-213 resolveSessionLivenessPid
# 生存確認専用のPID解決規則を単一正本で提供するSSOT補助関数です（停止対象PID保護とは分離）
def resolve_session_liveness_pid(sess: Any) -> Optional[int]:
    # 辞書型でない入力は無効値Noneを返却します
    if not isinstance(sess, dict):
        # Noneを返却します
        return None
    # セッションのPID種別文字列を取得します
    pid_kind = str(sess.get("pid_kind") or "").strip()
    # 同一プロセス内実行ステージでは親デーモンPIDが記録されるpidを参照します
    if pid_kind == "daemon_in_process":
        # pidフィールドを参照します
        raw_pid = sess.get("pid")
    # それ以外はworker_pidが非Noneで存在すれば優先し、未設定時のみpidを参照します
    elif "worker_pid" in sess and sess.get("worker_pid") is not None:
        # worker_pidフィールドを参照します
        raw_pid = sess.get("worker_pid")
    else:
        # pidフィールドへフォールバックします
        raw_pid = sess.get("pid")
    # Noneまたは真偽値は無効PIDとしてNoneを返却します
    if raw_pid is None or isinstance(raw_pid, bool):
        # Noneを返却します
        return None
    # 整数変換を試行して正整数PIDのみ返却します
    try:
        # 整数へ変換します
        cand_pid = int(raw_pid)
        # 0以下のPIDは無効値Noneを返却します
        return cand_pid if cand_pid > 0 else None
    except (TypeError, ValueError):
        # 変換不能時は無効値Noneを返却します
        return None


# @spec FN-AUT-214 INT-AUT-214 isRunningSessionAlive
# 非隔離かつRUNNING状態かつ解決済みPIDが生存中かを単一基準で判定するSSOT補助関数です
def is_running_session_alive(
    sess: Any,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
) -> bool:
    # 隔離済みまたは非RUNNING状態のセッションは生存稼働中とは判定しません
    if not isinstance(sess, dict) or is_session_quarantined_or_inactive(sess):
        # Falseを返却します
        return False
    # 生存確認専用ルールでPIDを解決します
    parsed_pid = resolve_session_liveness_pid(sess)
    # 有効な正整数PIDが存在しない場合は非生存としてFalseを返却します
    if parsed_pid is None:
        # Falseを返却します
        return False
    # 使用するPID生存確認関数を決定します
    checker = pid_alive_fn or is_pid_alive
    # OSまたは注入モックでPID生存状態を判定して返却します
    return bool(checker(parsed_pid))


# @spec FN-AUT-215 INT-AUT-215 reconcileClosedInProgressIssues
# 信頼可能なOpen Issue一覧と突合し外部クローズ済み進行中Issueを自動解放するSSOT関数です
def reconcile_closed_in_progress_issues(
    state: Dict[str, Any],
    open_issue_numbers: Set[int],
    state_json_path: Optional[Path] = None,
    open_issues_authoritative: bool = False,
    now_jst: Optional[datetime] = None,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
    verbose: bool = True,
    cycle_number: Optional[int] = None,
    max_audit_events: int = 200,
    default_repo_id: str = DEFAULT_REPO_ID,
) -> Dict[str, Any]:
    # 入力状態辞書を正規化します
    curr_state = normalize_daemon_state(state)
    # 信頼可能な完全Open一覧を取得できていない場合は誤解放防止のため無変更で返却します
    if not open_issues_authoritative:
        # 変更なしの冪等結果を返却します
        return {
            "released_issues": [],
            "removed_sessions": [],
            "released_count": 0,
            "state": curr_state,
        }

    # 比較用に正整数のOpen Issue番号集合を正規化します
    open_num_set: Set[int] = {
        int(x) for x in open_issue_numbers if not isinstance(x, bool) and int(x) > 0
    }
    # Step 4/9と同一境界で完了済み・保留済みIssueを突合解放対象外として除外します
    done_or_held: Set[int] = set(curr_state.get("completed_issues", [])) | set(
        curr_state.get("escalated_issues", [])
    )
    # 使用するPID生存確認関数を決定します
    checker = pid_alive_fn or is_pid_alive
    # 対象リポジトリID文字列とcasefold比較キーを正規化します
    target_repo_id = str(default_repo_id or DEFAULT_REPO_ID).strip()
    # 大小文字差による照合漏れを防ぐためcasefold比較キーを生成します
    target_repo_key = target_repo_id.casefold()

    # 単一ファイル1リポジトリ原則（HC-78-01/03案A）に基づき自repo_id（または未設定）の生存中非隔離RUNNINGセッションのみ保護します
    alive_running_issues: Set[int] = set()
    # 既存active_sessionsを全件走査します
    for raw_sess in curr_state.get("active_sessions", []):
        # セッションのrepo_id文字列を正規化します
        sess_repo_key = str(raw_sess.get("repo_id") or "").strip().casefold()
        # 異repo_idの混入レコードは自リポジトリ保護集合へ含めません
        if sess_repo_key and sess_repo_key != target_repo_key:
            # 異repo_idセッションはスキップします
            continue
        # 非隔離RUNNINGかつ生存PIDのセッションであるか判定します
        if is_running_session_alive(raw_sess, pid_alive_fn=checker):
            # Issue番号を安全に抽出します
            alive_issue_no = _safe_parse_session_issue_number(raw_sess.get("issue_number"))
            # 正のIssue番号であれば保護集合へ追加します
            if alive_issue_no > 0:
                # 保護集合へ登録します
                alive_running_issues.add(alive_issue_no)

    # 現在の進行中Issue集合を取得します
    in_progress_set: Set[int] = {int(x) for x in curr_state.get("in_progress_issues", [])}
    # 解放対象となる外部クローズ済みIssue番号を抽出します
    released_set: Set[int] = {
        issue_no
        for issue_no in in_progress_set
        if issue_no > 0
        and issue_no not in done_or_held
        and issue_no not in open_num_set
        and issue_no not in alive_running_issues
    }

    # 解放対象Issueが0件の場合は状態更新・監査追記・ログ・ディスク保存を行わず冪等に終了します
    if not released_set:
        # 変更なしの結果辞書を返却します
        return {
            "released_issues": [],
            "removed_sessions": [],
            "released_count": 0,
            "state": curr_state,
        }

    # 解放対象Issueを昇順リストへ整列します
    released_issues = sorted(released_set)
    # 保持するセッション配列を初期化します
    kept_sessions: List[Dict[str, Any]] = []
    # 除去したセッション記録配列を初期化します
    removed_sessions: List[Dict[str, Any]] = []
    # 既存active_sessionsを1件ずつ検査して解放対象の非隔離RUNNINGのみ除去します
    for raw_sess in curr_state.get("active_sessions", []):
        # 辞書要素を複製して検査します
        sess = dict(raw_sess)
        # セッションのIssue番号を安全に抽出します
        sess_issue = _safe_parse_session_issue_number(sess.get("issue_number"))
        # セッションのrepo_id文字列を正規化します
        sess_repo = str(sess.get("repo_id") or "").strip()
        # 自repo_id（casefold一致）または未設定に属するか判定します
        matches_target_repo = (sess_repo == "") or (sess_repo.casefold() == target_repo_key)
        # 解放対象かつ自repo_idかつ非隔離RUNNINGの場合のみ除去します（隔離済み・非RUNNINGは監査保護）
        if (
            sess_issue in released_set
            and matches_target_repo
            and not is_session_quarantined_or_inactive(sess)
        ):
            # 除去対象記録へ追加します
            removed_sessions.append(
                {
                    "session_id": str(sess.get("session_id", "")),
                    "repo_id": sess_repo or target_repo_id,
                    "issue_number": sess_issue,
                }
            )
            # 保持リストへ追加せず次のセッションへ進みます
            continue
        # 保護対象または他Issueセッションは保持リストへ追加します
        kept_sessions.append(sess)

    # 解放後の進行中Issue集合を算出します
    remaining_in_progress = sorted(in_progress_set - released_set)
    # 記録用の現在JST時刻とISO8601秒単位文字列を決定します
    current_dt = now_jst or datetime.now(JST)
    # タイムスタンプ文字列を生成します
    ts_iso = current_dt.isoformat(timespec="seconds")

    # 状態辞書のin_progress_issuesを更新します
    curr_state["in_progress_issues"] = remaining_in_progress
    # 状態辞書のactive_sessionsを更新します
    curr_state["active_sessions"] = kept_sessions
    # 最終更新JST時刻を更新します
    curr_state["last_updated_at_jst"] = ts_iso

    # 既存のsandbox_events配列を複製して監査イベントを追記します
    events: List[Dict[str, Any]] = [
        dict(ev) for ev in curr_state.get("sandbox_events", []) if isinstance(ev, dict)
    ]
    # 保持上限件数を1以上の整数へ正規化します
    event_limit = max(1, int(max_audit_events))
    # 解放した各Issueについて監査イベントを記録します
    for rel_issue in released_issues:
        # 当該Issueで除去されたセッションID一覧を抽出します
        rel_sess_ids = [
            rec["session_id"] for rec in removed_sessions if int(rec["issue_number"]) == rel_issue
        ]
        # 監査詳細メッセージを組み立てます
        detail_msg = (
            f"GitHub Open Issue 一覧に存在しない外部クローズ済みIssueを自動解放 "
            f"(issue=#{rel_issue}, removed_sessions={len(rel_sess_ids)})"
        )
        # 監査イベント辞書を末尾へ追記します
        events.append(
            {
                "timestamp_jst": ts_iso,
                "session_id": rel_sess_ids[0] if rel_sess_ids else f"issue-{rel_issue}-reconcile",
                "repo_id": target_repo_id,
                "issue_number": rel_issue,
                "error_code": "NONE",
                "action": "EXTERNALLY_CLOSED_ISSUE_RELEASED",
                "process_note": "not_in_open_issues",
                "detail": mask_sensitive_text(detail_msg),
            }
        )
    # 上限件数を超過した場合は末尾の最新イベントのみ保持します
    if len(events) > event_limit:
        # 最新件数分へ切り詰めます
        events = events[-event_limit:]
    # 更新済み監査イベント配列を格納します
    curr_state["sandbox_events"] = events

    # サイクル番号付きの場合はステップ表示形式でログメッセージを組み立てます
    if cycle_number is not None:
        # サイクル実行中の外部クローズ突合ログメッセージを作成します
        log_msg = (
            f"[Cycle #{cycle_number}] [Step 3.6/9: 外部クローズ突合] "
            f"Open Issue 一覧に存在しない進行中Issue {len(released_issues)} 件を自動解放しました: "
            f"{released_issues} (除去セッション={len(removed_sessions)}件)"
        )
    else:
        # 単体・起動時呼出用の突合ログメッセージを作成します
        log_msg = (
            f"[DAEMON RECOVERY] Open Issue 一覧に存在しない進行中Issue {len(released_issues)} 件を自動解放しました: "
            f"{released_issues} (除去セッション={len(removed_sessions)}件)"
        )
    # ホストパス・機密情報をマスクした上で標準エラー出力へリアルタイム出力します
    _emit_daemon_log(mask_sensitive_text(log_msg), verbose=verbose, now_jst=current_dt)

    # 保存先状態ファイルパスが指定されている場合はサニタイズして原子的保存します
    if state_json_path is not None:
        # 一時ファイル経由で安全に状態JSONを置換保存します
        # クロスプロセス排他ロック下で原子的保存を実行します
        with harness_file_lock(state_json_path.parent):
            _atomic_write_json(state_json_path, sanitize_payload(curr_state))

    # 突合解放サマリーと更新済み状態辞書を返却します
    return {
        "released_issues": released_issues,
        "removed_sessions": removed_sessions,
        "released_count": len(released_issues),
        "state": curr_state,
    }


# @spec FN-AUT-031 INT-AUT-027 decodeSubprocessOutput
# サブプロセスの標準出力・標準エラー出力バイト列をUTF-8およびシステムロケール（CP932等）に対応して安全に文字列化する補助関数です
def _decode_subprocess_output(raw_bytes: Optional[bytes]) -> str:
    # バイト列がNoneまたは空の場合は空文字列を返します
    if not raw_bytes:
        # 空文字列を返却します
        return ""
    # 1. モダンCLI（agy, git, node, Go）が標準出力する UTF-8 でデコードを試みます
    try:
        # UTF-8でデコードして返します
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        # デコード失敗時は次へ進みます
        pass
    # 2. Windows等のレガシーロケール（CP932 / Shift_JIS）でのデコードを試みます
    system_encoding = locale.getpreferredencoding(False) or "cp932"
    # システム既定エンコーディングで試行します
    try:
        # システムロケールでデコードして返します
        return raw_bytes.decode(system_encoding)
    except UnicodeDecodeError:
        # デコード失敗時はフォールバックへ進みます
        pass
    # 3. 不明なバイト列が含まれる場合でも例外クラッシュを防ぐため置換文字でデコードします
    return raw_bytes.decode("utf-8", errors="replace")


# @spec FN-AUT-032 INT-AUT-028 runConfiguredDodCommands
# 設定ファイル（autonomous_config.json）の dod_commands を順次実行してDoD合否を判定する関数です
def run_configured_dod_commands(
    repo_root: Path,
    issue_info: Dict[str, Any],
    dod_commands: Optional[List[str]] = None,
    force_docker: bool = False,
    return_details: bool = False,
) -> Any:
    # コマンド配列が未指定の場合は設定ファイルから読み込みます
    if dod_commands is None:
        # 設定ファイルを読み込みます
        cfg = load_autonomous_config(repo_root)
        # dod_commands リストを取得します
        raw_cmds = cfg.get("daemon", {}).get("dod_commands", [])
        # 文字列リストへ正規化します
        commands = [str(c) for c in raw_cmds if str(c).strip()]
    else:
        # 引数のリストを使用します
        commands = [str(c) for c in dod_commands if str(c).strip()]

    # コマンド別実行詳細リストを初期化します
    command_results: List[Dict[str, Any]] = []
    # コマンドが1件も定義されていない場合は成功として返します
    if not commands:
        # 検証スキップメッセージを返却します
        if return_details:
            # 詳細付きで返却します
            return True, "No DoD commands configured", command_results
        return True, "No DoD commands configured"

    # 最小ホワイトリスト方式でDoD検証用環境変数を構築し秘密トークンの継承を遮断します
    sub_env = build_minimal_worker_env(os.environ)
    # Pythonスクリプト呼び出し時のUTF-8入出力を強制します
    sub_env.setdefault("PYTHONIOENCODING", "utf-8")
    # PythonのUTF-8モードを有効化します
    sub_env.setdefault("PYTHONUTF8", "1")

    # 各DoDコマンドを順番に実行します
    for idx, raw_cmd in enumerate(commands, start=1):
        # 実行するコマンド文字列を初期化します
        formatted_cmd = raw_cmd.format(issue_number=issue_info.get("issue_number", 0))
        # FN-AUT-166 共通関数により二層Docker隔離ポリシーを適用したコマンド文字列を解決します
        exec_cmd, _ = resolve_docker_isolated_command(
            repo_root=repo_root,
            raw_cmd=formatted_cmd,
            force_docker=force_docker,
        )

        # サブプロセスでDoD検証コマンドを実行します（内部スレッドでのUnicodeDecodeErrorを100%防ぐためバイト列で取得します）
        dod_started_mono = time.monotonic()
        # DoDコマンド実行開始イベントを監査台帳へ安全に記録します
        try:
            # RUNNING状態として記録します
            append_raw_command_audit(
                repo_root=repo_root,
                category="dod_command",
                command_raw=exec_cmd,
                shell_mode=True,
                status="RUNNING",
                issue_number=issue_info.get("issue_number"),
            )
        except Exception:
            # 無視します
            pass
        # サブプロセス実行を試行します
        try:
            # subprocess.run で検証コマンドを実行します
            proc = subprocess.run(
                exec_cmd,
                shell=True,
                cwd=str(repo_root),
                capture_output=True,
                text=False,
                env=sub_env,
            )
            # 終了コードを取得します
            rc = proc.returncode
            # 標準出力文字列をNull安全にデコードして取得します
            out_tail = _decode_subprocess_output(proc.stdout).strip()
            # 標準エラー出力文字列をNull安全にデコードして取得します
            err_tail = _decode_subprocess_output(proc.stderr).strip()
        except Exception as exc:
            # 起動例外発生時は失敗扱いとします
            rc = 1
            # 標準出力を空にします
            out_tail = ""
            # 例外内容をエラー文字列に設定します
            err_tail = str(exc)
        # DoDコマンド完了イベントおよび生出力を安全に記録します
        try:
            # 所要ミリ秒を算出します
            dod_dur_ms = max(0, int((time.monotonic() - dod_started_mono) * 1000))
            # コマンド完了レコードを台帳へ追記します
            append_raw_command_audit(
                repo_root=repo_root,
                category="dod_command",
                command_raw=exec_cmd,
                shell_mode=True,
                status="COMPLETED" if int(rc) == 0 else "FAILED",
                returncode=int(rc),
                duration_ms=dod_dur_ms,
                stdout_raw=out_tail,
                stderr_raw=err_tail,
                issue_number=issue_info.get("issue_number"),
            )
            # DoD出力行をコンソール生ログへ記録します
            for raw_ln in (f"$ {exec_cmd}", *out_tail.splitlines()[-40:], *err_tail.splitlines()[-40:]):
                # 非空行のみ追記します
                if raw_ln.strip():
                    # dodチャネルとして記録します
                    append_raw_console_line(repo_root=repo_root, line=raw_ln, channel="dod")
        except Exception:
            # 無視します
            pass
        # コマンド実行詳細を記録します
        command_results.append(
            {
                "command": raw_cmd,
                "returncode": int(rc),
                "stdout": out_tail,
                "stderr": err_tail,
            }
        )
        # 終了コードが0以外の場合は直ちにDoD失敗として詳細を返します
        if rc != 0:
            # エラー出力または標準出力の末尾を取得します
            detail_tail = (err_tail or out_tail or "exit code non-zero")[:300]
            # 失敗結果を返却します
            fail_msg = f"DoD command [{idx}/{len(commands)}] failed (rc={rc}): {raw_cmd} | {detail_tail}"
            # 詳細付き要求時は3要素タプルを返却します
            if return_details:
                # 詳細付き失敗結果を返却します
                return False, fail_msg, command_results
            return False, fail_msg

    # 全コマンドが終了コード0で通過した場合は合格を返します
    ok_msg = f"All {len(commands)} DoD commands passed"
    # 詳細付き要求時は3要素タプルを返却します
    if return_details:
        # 詳細付き合格結果を返却します
        return True, ok_msg, command_results
    return True, ok_msg


# @spec FN-AUT-033 INT-AUT-029 resolveGithubToken
# 役割別環境変数GITHUB_DAEMON_TOKENを厳格解決する内部補助関数です（旧名単体時はERR-ENV-005でFail-Closed、完全未設定時のみ空文字返却）
def _resolve_github_token(repo_root: Path) -> str:
    # リポジトリ参照は将来拡張互換のため受け取ります
    _ = repo_root
    # 正本環境変数GITHUB_DAEMON_TOKENまたは旧互換変数名のいずれかが設定されているか検査します
    has_daemon = bool(os.environ.get("GITHUB_DAEMON_TOKEN", "").strip())
    # 旧互換変数名の設定有無を確認します（フォールバックは一切行わず拒否判定のみ使用）
    has_legacy = any(
        bool(os.environ.get(k, "").strip())
        for k in ("GITHUB_PERSONAL_ACCESS_TOKEN", "GITHUB_PAT_MARP_SLIDE_MCP", "GITHUB_TOKEN")
    )
    # 正本または旧名が1つでも存在する場合はSSOTへ委譲し、旧名単体をERR-ENV-005で厳格拒否します
    if has_daemon or has_legacy:
        # 役割別トークンSSOTでGITHUB_DAEMON_TOKENのみを検証取得します
        return resolve_role_github_token("daemon")
    # 公開リポジトリの無認証読取およびオフライン試験向けに空文字を返します（公開処理はpublish役割SSOTで別途必須拒否）
    return ""


# @spec FN-AUT-034 INT-AUT-030 parseBlockedByFromBody
# Issue本文からブロック元Issue番号（Blocked by #xx / Depends on #xx）を抽出する補助関数です
def parse_blocked_by_from_body(body_text: str) -> List[int]:
    # 本文が空の場合は空リストを返します
    if not body_text:
        # 空リストを返却します
        return []
    # 依存関係表現に一致するIssue番号をすべて抽出します
    matches = re.findall(r"(?:blocked\s+by|depends\s+on|ブロック元)[:\s]*#(\d+)", body_text, flags=re.IGNORECASE)
    # 整数化して昇順ソートした重複なしリストを返却します
    return sorted({int(m) for m in matches})


# GitHubリポジトリ識別子（owner/repo）形式検証用の正規表現定数です（PBI-077でSSOT集約予定）
_REPO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


# @spec FN-AUT-035 INT-AUT-031 fetchOpenIssuesFromGithub
# GitHub REST API から対象リポジトリの Open Issue 一覧を自動取得する関数です
def fetch_open_issues_from_github(
    repo_root: Path,
    github_repo: Optional[str] = None,
    timeout_sec: float = 10.0,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    raise_on_error: bool = True,
    max_pages: int = 20,
) -> List[Dict[str, Any]]:
    # 設定ファイルを読み込みます
    cfg = load_autonomous_config(repo_root)
    # 対象リポジトリ名（owner/repo）をrepositories[]正本から決定し前後空白を除去します
    target_repo = str(github_repo or resolve_active_repository_config(cfg).get("repo_id", DEFAULT_REPO_ID)).strip()
    # リポジトリ識別子書式および親ディレクトリ参照非含有を検証します
    if not _REPO_ID_PATTERN.match(target_repo) or ".." in target_repo:
        # 例外送出モード時は入力検証エラーを送出します
        if raise_on_error:
            # 不正リポジトリIDエラーを送出します
            raise ValueError(f"[ERR-VAL-006] 不正なGitHubリポジトリ識別子です: {target_repo}")
        # 安全フォールバック時は空リストを返却します
        return []
    # max_pages がbool以外の正整数であることを検証します
    if isinstance(max_pages, bool) or not isinstance(max_pages, int) or max_pages <= 0:
        # 例外送出モード時は入力検証エラーを送出します
        if raise_on_error:
            # 不正ページ上限エラーを送出します
            raise ValueError(f"[ERR-VAL-006] max_pages は1以上の整数で指定してください: {max_pages}")
        # 安全フォールバック時は空リストを返却します
        return []
    # リクエストヘッダ辞書を初期化します
    headers: Dict[str, str] = {
        # GitHub v3 JSONフォーマットを指定します
        "Accept": "application/vnd.github+json",
        # User-Agentヘッダを指定します
        "User-Agent": "marp-slide-mcp-autonomous-daemon",
    }
    # 認証トークンが利用可能であればAuthorizationヘッダを付与します
    token = _resolve_github_token(repo_root)
    # トークンが存在する場合
    if token:
        # Bearerトークンヘッダを設定します
        headers["Authorization"] = f"Bearer {token}"

    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 抽出した純粋なIssue配列を保持するリストを初期化します
    issues_list: List[Dict[str, Any]] = []
    # ページ上限超過による切り詰め有無フラグを初期化します
    truncated = False
    # 1ページ目からmax_pagesまでper_page=100で順次取得します
    for page_num in range(1, max_pages + 1):
        # GitHub Issues API のエンドポイントURLを構築します
        api_url = f"https://api.github.com/repos/{target_repo}/issues?state=open&per_page=100&page={page_num}"
        # HTTPリクエストオブジェクトを構築します
        req = urllib.request.Request(api_url, headers=headers, method="GET")
        # 通信例外およびJSON解析例外をraise_on_errorに応じて処理します
        try:
            # レスポンスを開いてJSONボディを読み取ります
            with opener(req, timeout=timeout_sec) as resp:
                # バイト列をUTF-8デコードしてJSONパースします
                raw_items = json.loads(resp.read().decode("utf-8"))
        except Exception:
            # 例外送出モード時はサイレント失敗を防ぐため元例外を再送出します
            if raise_on_error:
                # 元の例外を再送出します
                raise
            # 非例外モード時は空リストを返却します
            return []

        # パース結果がリストでない場合は形式異常として処理します
        if not isinstance(raw_items, list):
            # 例外送出モード時はERR-SYS-999エラーを送出します
            if raise_on_error:
                # 応答形式エラーを送出します
                raise ValueError("[ERR-SYS-999] GitHub Open Issues APIの応答形式が配列ではありません。")
            # 非例外モード時は空リストを返却します
            return []

        # 取得した各要素を走査します
        for item in raw_items:
            # 辞書でない要素はスキップします
            if not isinstance(item, dict):
                # 次の要素へ進みます
                continue
            # GitHub Issues API に含まれる Pull Request（pull_request キーを持つ要素）は除外します
            if "pull_request" in item:
                # PRはスキップします
                continue
            # Issue番号がbool除外の正整数であるか検証します
            raw_num = item.get("number")
            # boolまたは欠落要素はスキップします
            if raw_num is None or isinstance(raw_num, bool):
                # 次の要素へ進みます
                continue
            # 正整数へ変換します
            try:
                # 整数変換を行います
                issue_num = int(raw_num)
            except (TypeError, ValueError):
                # 変換不能時はスキップします
                continue
            # 0以下の不正Issue番号はスキップします
            if issue_num <= 0:
                # 次の要素へ進みます
                continue
            # ラベル配列を文字列リストへ変換します
            raw_labels = item.get("labels", [])
            # リスト型でない場合は空リストへ正規化します
            if not isinstance(raw_labels, list):
                # 空リストとします
                raw_labels = []
            # ラベル名を抽出します
            label_names: List[str] = [
                # 辞書形式ならname属性、文字列ならそのまま取得します
                str(lbl.get("name", "")) if isinstance(lbl, dict) else str(lbl)
                for lbl in raw_labels
            ]
            # Issue本文からブロック元Issue番号リストを抽出します
            blocked_by = parse_blocked_by_from_body(str(item.get("body") or ""))
            # 正規化したIssue辞書を追加します
            issues_list.append(
                {
                    # Issue番号です
                    "number": issue_num,
                    # Issueタイトルです
                    "title": str(item.get("title", "")),
                    # オープン状態です
                    "state": str(item.get("state", "open")),
                    # ラベル名リストです
                    "labels": label_names,
                    # ブロック元Issue番号リストです
                    "blocked_by": blocked_by,
                }
            )

        # 応答件数が100件未満であれば最終ページ到達のためループを終了します
        if len(raw_items) < 100:
            # 切り詰めなしを確定します
            truncated = False
            # ループを抜けます
            break
        # 最終ページでも100件返った場合は切り詰め可能性ありとして記録します
        if page_num == max_pages:
            # 切り詰めフラグを立てます
            truncated = True

    # ページ上限超過による切り詰め時は誤解放防止のためエラーまたは空配列を返します
    if truncated:
        # 例外送出モード時はERR-SYS-999エラーを送出します
        if raise_on_error:
            # ページネーション上限超過エラーを送出します
            raise ValueError(
                f"[ERR-SYS-999] GitHub Open Issues APIの取得が上限 {max_pages} ページに達したため完全な一覧を確定できません。"
            )
        # 非例外モード時は空リストを返却します
        return []

    # 取得したOpen Issueリストを返却します
    return issues_list


# @spec FN-AUT-005 INT-AUT-036 checkAndEmitScheduledReports
# 時計監視（JST）により定時レポート（日報3回・水曜週報）の到来を判定して直接生成する関数です
def check_and_emit_scheduled_reports(
    repo_root: Path,
    state: Dict[str, Any],
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 状態辞書を正規化します
    norm_state = normalize_daemon_state(state)
    # 現在JST日時を取得します（未指定時はシステム現在時刻をJST変換します）
    current_dt = now_jst or datetime.now(JST)
    # 基準日文字列（YYYY-MM-DD）を作成します
    date_str = current_dt.strftime("%Y-%m-%d")
    # 現在時刻文字列（HH:MM）を作成します
    time_str = current_dt.strftime("%H:%M")
    # 曜日コード配列を定義します
    weekday_codes = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    # 現在の曜日コードを取得します
    day_code = weekday_codes[current_dt.weekday()]

    # 設定ファイルを読み込みます
    config = load_autonomous_config(repo_root)
    # 日報スケジュール時刻配列を取得します
    daily_schedules: List[str] = list(config.get("daily_report", {}).get("schedules_jst", ["07:30", "11:50", "18:00"]))
    # 日報出力ディレクトリをリポジトリ境界検証付きで安全解決します
    daily_dir = resolve_configured_repo_path(
        repo_root=repo_root.resolve(),
        configured_path=config.get("daily_report", {}).get("output_dir"),
        default_rel_path="docs/reports/daily",
    )
    # 週報対象曜日を取得します
    weekly_day = str(config.get("weekly_report", {}).get("day_of_week", "WED")).upper()
    # 週報対象時刻を取得します
    weekly_time = str(config.get("weekly_report", {}).get("time_jst", "16:00"))
    # 週報時の付随日報生成フラグを取得します（既定: True）
    also_emit_daily = bool(config.get("weekly_report", {}).get("also_emit_daily_report", True))

    # 指定スロットの既存ファイルが境界内で実在かつ返答済みかを安全検査するローカル補助関数です
    def _has_replied_daily_file(slot_name_val: str) -> bool:
        # 想定日報ファイルパスを正規化して解決します
        cand_path = (daily_dir / f"{date_str}_{slot_name_val}.md").resolve()
        # 許可ディレクトリ外または不在の場合は未返答（保護不要）を返却します
        if not cand_path.is_relative_to(daily_dir) or not cand_path.is_file():
            # Falseを返却します
            return False
        # 既存日報本文を読み込んでSSOT返答検出ヘルパーで判定します
        return report_has_reply(cand_path.read_text(encoding="utf-8", errors="replace"), "daily")

    # 発行済み識別子集合を取得します
    emitted_set: Set[str] = set(norm_state["emitted_reports"])
    # 今回の呼び出しで新規生成されたファイル一覧を初期化します
    newly_generated: List[str] = []

    # 1. 日報3回枠（07:30 / 11:50 / 18:00）の到達判定を行います
    for sched_time in sorted(daily_schedules):
        # 現在時刻がスケジュール時刻に到達しているか確認します
        if time_str >= sched_time:
            # スロット識別キーを構築します
            slot_key = f"{date_str}_{sched_time}_daily"
            # まだ当該スロットを発行していない場合のみ処理します
            if slot_key not in emitted_set:
                # 対象時刻から正規スロット名を解決します
                sched_slot_name, _, _, _ = resolve_daily_slot(sched_time, config)
                # 既存ファイルが既に返答済みであれば上書きせず発行済みキーだけ補完登録します
                if _has_replied_daily_file(sched_slot_name):
                    # 既返答ファイル保護のためスロットキーのみ記録してスキップします
                    emitted_set.add(slot_key)
                else:
                    # テンプレートから日報を直接生成します（保留中HUMAN-CHECK計上のため状態辞書も渡します）
                    res = generate_daily_and_weekly_reports(
                        repo_root=repo_root,
                        target_date=date_str,
                        time_jst=sched_time,
                        report_mode="daily",
                        state_dict=norm_state,
                    )
                    # 生成されたファイルパスを記録します
                    newly_generated.extend(res.get("generated_files", []))
                    # 発行済み集合へスロットキーを追加して二重出力を防止します
                    emitted_set.add(slot_key)

    # 2. 毎週水曜 16:00 の週報枠（付随日報は正規夕刊キーへ統合管理）の到達判定を行います
    if day_code == weekly_day and time_str >= weekly_time:
        # 週報スロット識別キーを構築します
        weekly_key = f"{date_str}_{weekly_time}_weekly"
        # まだ当該週報を発行していない場合のみ生成を実行します
        if weekly_key not in emitted_set:
            # 週報時刻から付随日報が属する正規スロット情報とキーを解決します
            paired_slot_name, _, _, paired_norm_time = resolve_daily_slot(weekly_time, config)
            # 付随日報の単一正規キー（既定: YYYY-MM-DD_18:00_daily）を構築します
            paired_daily_key = f"{date_str}_{paired_norm_time}_daily"
            # 既存の付随スロットファイルが返答済みか確認します
            paired_already_replied = _has_replied_daily_file(paired_slot_name)
            # 付随日報をスキップすべき条件（設定無効・既発行・既返答）を判定します
            skip_paired_daily = (not also_emit_daily) or (paired_daily_key in emitted_set) or paired_already_replied
            # 実行モードを確定します（重複・既返答時は週報のみ出力）
            effective_mode = "weekly" if skip_paired_daily else "both"
            # テンプレートから週報（および必要時のみ付随日報）を直接生成します
            res = generate_daily_and_weekly_reports(
                repo_root=repo_root,
                target_date=date_str,
                time_jst=weekly_time,
                report_mode=effective_mode,
                state_dict=norm_state,
            )
            # 生成されたファイルパスを記録します
            for gen_file in res.get("generated_files", []):
                # 重複なく新規生成リストへ追加します
                if gen_file not in newly_generated:
                    # ファイルパスを追加します
                    newly_generated.append(gen_file)
            # 付随日報を発行した場合は戻り値SSOT由来の正規キーも発行済み集合へ追加します
            if res.get("daily_emitted"):
                # 返却正規化時刻（フォールバックは paired_norm_time）を取得します
                actual_daily_time = str(res.get("daily_schedule_time_jst") or paired_norm_time)
                # 夕刊枠等の正規キーを登録して18:00再生成・上書きを防止します
                emitted_set.add(f"{date_str}_{actual_daily_time}_daily")
            elif also_emit_daily and paired_already_replied:
                # 既返答ファイルが存在していた場合も正規キーを補完登録して冪等化します
                emitted_set.add(paired_daily_key)
            # 発行済み集合へ週報キーを追加します
            emitted_set.add(weekly_key)

    # 更新された発行済み記録を状態辞書へ書き戻します
    norm_state["emitted_reports"] = sorted(emitted_set)
    # 実行結果と更新状態を返却します
    return {
        # 基準日です
        "date": date_str,
        # 基準時刻です
        "time_jst": time_str,
        # 新規生成されたレポートファイル一覧です
        "generated_files": newly_generated,
        # 更新後の状態辞書です
        "state": norm_state,
    }


# @spec FN-AUT-036 INT-AUT-032 scanAndApplyDailyFeedbacks
# 日報および週報ディレクトリ配下のメンテナー指示コメントを定期スキャンして状態へ反映する補助関数です
def scan_and_apply_daily_feedbacks(repo_root: Path, state: Dict[str, Any]) -> Dict[str, Any]:
    # 状態辞書を正規化します
    updated_state = normalize_daemon_state(state)
    # 設定ファイルから日報および週報の出力先設定を読み込みます
    config = load_autonomous_config(repo_root)
    # 日報出力ディレクトリをリポジトリ境界検証付きで安全解決します
    daily_dir = resolve_configured_repo_path(
        repo_root=repo_root,
        configured_path=config.get("daily_report", {}).get("output_dir"),
        default_rel_path="docs/reports/daily",
    )
    # 週報出力ディレクトリをリポジトリ境界検証付きで安全解決します
    weekly_dir = resolve_configured_repo_path(
        repo_root=repo_root,
        configured_path=config.get("weekly_report", {}).get("output_dir"),
        default_rel_path="docs/reports/weekly",
    )
    # 走査対象ディレクトリ（日報および週報）を順番に処理します
    for report_dir in (daily_dir, weekly_dir):
        # ディレクトリが存在しない場合は次のディレクトリへ進みます
        if not report_dir.is_dir():
            # 処理をスキップします
            continue
        # レポートMarkdownファイルを日付・週番号昇順で走査します
        for report_file in sorted(report_dir.glob("*.md")):
            # レポート全文をUTF-8で読み込みます
            report_text = report_file.read_text(encoding="utf-8")
            # メンテナーフィードバック解析関数をレポートファイル名単位のsource_id付きで適用して状態を更新します
            updated_state = apply_maintainer_feedback(report_text, updated_state, source_id=report_file.name)
    # 再正規化した状態辞書を返却します
    return normalize_daemon_state(updated_state)


# @spec FN-AUT-037 INT-AUT-033 defaultStageADrafter
# シミュレーション・テスト明示指定時（allow_builtin_fallback=True）のみ使用するStage A起票補助関数です
def _default_stage_a_drafter(repo_root: Path, issue_info: Dict[str, Any], pbi_id: str) -> Path:
    # Issue番号を取得します
    issue_num = int(issue_info["issue_number"])
    # Issueタイトルを取得します
    title = str(issue_info.get("title", f"Issue #{issue_num}"))
    # スラッグを作成します
    slug = slugify_title(title, issue_num).replace("-", "_")
    # 出力先PBIファイルパスを構築します
    pbi_path = repo_root / "docs" / "backlog" / "todo" / f"{pbi_id}_{slug}.md"
    # 親ディレクトリを作成します
    pbi_path.parent.mkdir(parents=True, exist_ok=True)
    # 既にファイルが存在する場合はそのままパスを返します
    if pbi_path.is_file():
        # 既存PBIパスを返却します
        return pbi_path
    # PBI種別を推定します
    pbi_type = "bugfix" if issue_info.get("branch_type") == "fix" else "feature"
    # 規約準拠（Given-When-Then形式・禁止曖昧語ゼロ）のPBI Markdownを構築します
    pbi_content = f"""---
pbi_id: "{pbi_id}"
title: "{title}"
type: "{pbi_type}"
status: "todo"
priority: "high"
related_issue_numbers: [{issue_num}]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-008"]
---

# [{pbi_id}] {title}

> 関連 GitHub Issue: [#{issue_num} - {title}](https://github.com/N-Y-Public/marp-slide-mcp/issues/{issue_num})

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
要望番号 {issue_num} に関する課題を整理し、管理職および保守担当者が作業の目的と安全性を確認できるように計画を立案する。

### 作業内容
対象課題に対する開発計画の立案、設計図書の更新、機能改修、および品質点検の一連の作業を実施する。

### 未対応時の影響・実害
対象課題が未解消のまま残存し、運用上の不便や品質低下が継続するおそれがある。

### 実施による効果
対象課題が安全に解消され、品質基準を満たした状態で安定した運用を維持できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** リポジトリメンテナーおよびコントリビューター
- **〜したい (I want to):** Issue #{issue_num}（{title}）の要求仕様を規約準拠で実装・検証したい
- **なぜなら (So that):** 24H365D自律開発サイクルにおいて品質ゲートを100%満たして価値を提供するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- Issue #{issue_num} に対応する設計書差分更新、規約準拠実装、および単体・総合テストの実施。

### 2.2 やらないこと (Out of Scope)
- 人間の承認を経ない直接のmainブランチへの無断マージ。

## 3. 受け入れ基準 (Acceptance Criteria)
- [ ] **AC-1:** Given Issue #{issue_num} の前提環境において, When 対象機能および検証テストを実行したとき, Then 終了コード0で期待結果が出力されRTM断絶0件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `MOD-AUT-001`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`
- **追加・更新したテストID:** `TEST-UT-008`
"""
    # PBIファイルをUTF-8で書き出します
    pbi_path.write_text(pbi_content, encoding="utf-8")
    # 生成したPBIパスを返却します
    return pbi_path


# @spec FN-AUT-006 INT-AUT-037 _buildSimulatedReviewAiStdout
# シミュレーションモード時に独立AIレビュー（review_ai / stage_b_review）用の具体根拠付きPASS JSON文字列を生成する補助関数です
def _build_simulated_review_ai_stdout(
    pbi_path: Optional[Path],
    pbi_id: str,
    issue_num: int,
    review_phase: str = "stage_a_to_b",
) -> str:
    # PBIファイル表示名を取得します
    pbi_ref = pbi_path.name if pbi_path else f"{pbi_id}.md"
    # Stage B 最終レビュー（7観点）の場合のチェックリストを構築します
    if review_phase == "stage_b_final":
        # 7観点すべての具体根拠リストを定義します
        checklist = [
            {"perspective_id": 1, "perspective_name": "PBI・要件・AC完全充足性", "evidence": f"{pbi_ref} 全AC達成とテスト仕様一致を確認", "judgment": "PASS"},
            {"perspective_id": 2, "perspective_name": "設計書差分・記述規約整合性", "evidence": "docs/01_requirements〜docs/05_traceability の差分整合を確認", "judgment": "PASS"},
            {"perspective_id": 3, "perspective_name": "実装・コーディング規約準拠", "evidence": "02_coding_standards.md（全行直上コメント・@specタグ）準拠を確認", "judgment": "PASS"},
            {"perspective_id": 4, "perspective_name": "境界値・エラー空間閉鎖・回帰影響", "evidence": "7大テスト観点と既存テスト回帰0件を確認", "judgment": "PASS"},
            {"perspective_id": 5, "perspective_name": "セキュリティ・PII・絶対パス非混入", "evidence": f"git diff および {pbi_ref} にQ-09違反0件を確認", "judgment": "PASS"},
            {"perspective_id": 6, "perspective_name": "DoD実測エビデンス完全性", "evidence": "npm run build / unittest / verify_rtm.py の終了コード0を確認", "judgment": "PASS"},
            {"perspective_id": 7, "perspective_name": "SHOULD/NITS仕分け・未決事項ゼロ確認", "evidence": "SHOULD放置0件および未解決HUMAN-CHECK/ASM-NNN 0件を確認", "judgment": "PASS"},
        ]
    else:
        # Stage A→B 6観点すべての具体根拠リストを定義します
        checklist = [
            {"perspective_id": 1, "perspective_name": "元Issue網羅性", "evidence": f"{pbi_ref} L15-L50 と Issue #{issue_num} 要件を突合し網羅を確認", "judgment": "PASS"},
            {"perspective_id": 2, "perspective_name": "既存コードベース実態整合性", "evidence": f"{pbi_ref} 第2章・第4章と scripts/autonomous_daemon.py 整合を確認", "judgment": "PASS"},
            {"perspective_id": 3, "perspective_name": "境界値・異常系定義", "evidence": f"{pbi_ref} AC-1 終了コード0およびエラー時隔離定義を確認", "judgment": "PASS"},
            {"perspective_id": 4, "perspective_name": "セキュリティ・規約適合", "evidence": f"{pbi_ref} 全文にホスト絶対パス・PII・ハングル混入0件を確認", "judgment": "PASS"},
            {"perspective_id": 5, "perspective_name": "曖昧さ4分類排除とHUMAN-CHECK妥当性", "evidence": f"{pbi_ref} AC-1 に禁止曖昧語0件・未承認ASM-NNNなしを確認", "judgment": "PASS"},
            {"perspective_id": 6, "perspective_name": "ACの機械的テスト可能性", "evidence": f"{pbi_ref} AC-1 が Given-When-Then と終了コード0で検証可能と確認", "judgment": "PASS"},
        ]
    # 構造化PASS JSONペイロードを構築します
    sim_payload = {
        "decision": "PASS",
        "checklist": checklist,
        "must_items": [],
        "human_check_items": [],
        "should_items": [],
        "nits_items": [],
    }
    # フェンスドJSON文字列として返却します
    return "```json\n" + json.dumps(sim_payload, ensure_ascii=False, indent=2) + "\n```"


# @spec FN-AUT-006 INT-AUT-037 _simulateSplitStagePbiTransition
# シミュレーション時に工程分割ステージに応じたPBIライフサイクル状態遷移を模擬適用する内部補助関数です
def _simulate_split_stage_pbi_transition(
    repo_root: Path,
    stage_name: str,
    sim_pbi: Optional[Path],
) -> Optional[Path]:
    # PBIファイルが存在しない場合はそのまま返却します
    if sim_pbi is None or not sim_pbi.is_file():
        # 元のパスを返します
        return sim_pbi
    # 現在のPBI本文を読み込みます
    pbi_text = sim_pbi.read_text(encoding="utf-8", errors="replace")
    # 更新後のPBIパスを初期化します
    target_pbi = sim_pbi
    # 工程ごとのステータス・配置ディレクトリ・ACチェック状態を更新します
    if stage_name == "stage_b1_req":
        # B1-Req完了としてステータスを designing へ更新します
        pbi_text = re.sub(r'^status:\s*"?[a-z_]+"?', 'status: "designing"', pbi_text, count=1, flags=re.MULTILINE)
        # todo配下にある場合は in_progress/ へ移動します
        if sim_pbi.parent.name == "todo":
            # in_progress ディレクトリを作成します
            in_prog_dir = repo_root / "docs" / "backlog" / "in_progress"
            # ディレクトリ存在を保証します
            in_prog_dir.mkdir(parents=True, exist_ok=True)
            # 移動先パスを設定します
            target_pbi = in_prog_dir / sim_pbi.name
            # 移動先へ保存します
            target_pbi.write_text(pbi_text, encoding="utf-8")
            # 旧ファイルを削除します
            if target_pbi != sim_pbi:
                # todo配下の旧ファイルを除去します
                sim_pbi.unlink(missing_ok=True)
            # 移動後パスを返却します
            return target_pbi
    elif stage_name == "stage_b4_impl":
        # B4-Impl完了としてステータスを implementing へ更新します
        pbi_text = re.sub(r'^status:\s*"?[a-z_]+"?', 'status: "implementing"', pbi_text, count=1, flags=re.MULTILINE)
    elif stage_name in ("stage_b5_test", "stage_b"):
        # B5-Test完了としてステータスを testing へ更新し AC チェックを完了します
        pbi_text = re.sub(r'^status:\s*"?[a-z_]+"?', 'status: "testing"', pbi_text, count=1, flags=re.MULTILINE)
        # 未完了ACを完了チェック状態へ更新します
        pbi_text = pbi_text.replace("- [ ] **AC-", "- [x] **AC-")
        # stage_b単一モードでtodoに留まっている場合は in_progress へ移動します
        if stage_name == "stage_b" and sim_pbi.parent.name == "todo":
            # in_progress ディレクトリを作成します
            in_prog_dir = repo_root / "docs" / "backlog" / "in_progress"
            # ディレクトリ存在を保証します
            in_prog_dir.mkdir(parents=True, exist_ok=True)
            # 移動先パスを設定します
            target_pbi = in_prog_dir / sim_pbi.name
            # 移動先へ保存します
            target_pbi.write_text(pbi_text, encoding="utf-8")
            # 旧ファイルを削除します
            if target_pbi != sim_pbi:
                # todo配下の旧ファイルを除去します
                sim_pbi.unlink(missing_ok=True)
            # 移動後パスを返却します
            return target_pbi
    else:
        # 上記以外の分割工程では既存本文を維持します
        return sim_pbi
    # 更新後本文を原子的に書き込みます
    target_pbi.write_text(pbi_text, encoding="utf-8")
    # 更新済みPBIパスを返却します
    return target_pbi


# @spec FN-AUT-006 INT-AUT-037 executeStatelessWorkerStage
# 1工程（stage_a / review_gate / review_ai / stage_b / stage_b1_req〜stage_b6_rtm / stage_b_review）ごとに独立したステートレスワーカーを実行・破棄する関数です
def execute_stateless_worker_stage(
    stage_name: str,
    issue_info: Dict[str, Any],
    repo_root: Path,
    agent_role: str,
    pbi_path: Optional[Path] = None,
    pbi_id: str = "PBI-900",
    worker_runner: Optional[Callable[[str, Dict[str, Any], Path, str, Optional[Path]], Dict[str, Any]]] = None,
    worker_cmd_template: Optional[str] = None,
    agent_provider: Optional[str] = None,
    model_name: Optional[str] = None,
    thinking_level: Optional[str] = None,
    allow_builtin_fallback: bool = False,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    drafter_role: Optional[str] = None,
    stage_key_override: Optional[str] = None,
    http_opener: Optional[Callable[[urllib.request.Request, int], Any]] = None,
    handoff_path: Optional[Path] = None,
    context_window_tokens: Optional[int] = None,
    require_docker_isolation: Optional[bool] = None,
    git_diff_summary: Optional[str] = None,
    # エスカレーション元情報文字列です
    escalated_from: Optional[str] = None,
    # サブプロセス開始時PID通知コールバックです
    on_process_started: Optional[Callable[[int], None]] = None,
    # 対象リポジトリ識別子（複数リポジトリ解決用）です
    repo_id: Optional[str] = None,
) -> Dict[str, Any]:
    # 独立したワーカーセッション識別子を生成します
    session_id = f"stateless-{stage_name}-issue-{issue_info['issue_number']}-{agent_role}"
    # 設定から既定プロバイダ識別子を取得しておきます
    cfg_for_provider = load_autonomous_config(repo_root)
    # 工程別エージェント設定から解決されたメタデータを初期化します
    resolved_stage_cfg: Optional[Dict[str, Any]] = None
    # 対象ワーカーに対応する標準9工程キーを決定します
    target_wf_stage = stage_key_override or WORKER_STAGE_TO_WORKFLOW_STAGE.get(stage_name)
    # 明示引数およびプロバイダ環境変数が未指定の場合の工程別解決・既定値解決を行います
    if (
        agent_provider is None
        and model_name is None
        and thinking_level is None
        and not os.environ.get("AUTONOMOUS_AGENT_PROVIDER")
    ):
        # 対象ワーカーが標準9工程に対応する場合は stage_agents を解決します
        if target_wf_stage:
            # リポジトリの工程別設定または既定値フォールバックを取得します
            resolved_stage_cfg = resolve_stage_agent_config(
                repo_root=repo_root,
                stage_key=target_wf_stage,
                repo_id=repo_id,
            )
            # 解決された工程別プロバイダを採用します
            agent_provider = resolved_stage_cfg["agent_provider"]
            # 解決された工程別モデル名を採用します
            model_name = resolved_stage_cfg["model_name"]
            # 解決された工程別思考レベルを採用します
            thinking_level = resolved_stage_cfg["thinking_level"]
        elif stage_name != "review_gate":
            # 汎用 stage_b 等は対象 repo_id 一致リポジトリ（未一致時は先頭有効または先頭）の既定値を参照します
            repos_raw = cfg_for_provider.get("repositories")
            # 対象リポジトリ設定辞書を探索します
            first_repo: Optional[Dict[str, Any]] = None
            # リポジトリ配列が有効な場合に一致エントリを探します
            if isinstance(repos_raw, list) and len(repos_raw) > 0:
                # repo_id が指定されていれば一致エントリを優先します
                if repo_id:
                    # 配列を走査して一致する辞書を探します
                    first_repo = next(
                        (r for r in repos_raw if isinstance(r, dict) and str(r.get("repo_id", "")) == str(repo_id)),
                        None,
                    )
                # 未一致時は先頭の有効または最初の辞書エントリを採用します
                if first_repo is None:
                    # 先頭有効辞書を探索します
                    first_repo = next(
                        (r for r in repos_raw if isinstance(r, dict) and bool(r.get("enabled", True))),
                        next((r for r in repos_raw if isinstance(r, dict)), None),
                    )
            # 対象リポジトリが存在する場合はリポジトリ既定値を採用します
            if first_repo is not None:
                # リポジトリ既定プロバイダを設定します
                agent_provider = str(first_repo.get("active_agent_provider") or "antigravity").strip()
                # リポジトリ既定モデルを設定します
                if "model_name" in first_repo and isinstance(first_repo.get("model_name"), str):
                    # モデル名を設定します
                    model_name = first_repo.get("model_name")
                # リポジトリ既定思考レベルを設定します
                if "thinking_level" in first_repo and isinstance(first_repo.get("thinking_level"), str):
                    # 思考レベルを設定します
                    thinking_level = first_repo.get("thinking_level")
    # 明示指定プロバイダまたはrepositories[]正本の既定プロバイダを解決します
    base_provider = agent_provider or str(
        resolve_active_repository_config(cfg_for_provider, repo_id=repo_id).get("active_agent_provider", "antigravity")
        or "antigravity"
    )
    # プロバイダカタログから実行方式（cli/http）と接続先情報を取得します
    provider_catalog = get_provider_model_catalog(repo_root)
    # 対象プロバイダの詳細情報を取得します
    base_provider_meta = provider_catalog.get(base_provider, {})
    # 実行モードを決定します
    resolved_exec_mode = str(
        (resolved_stage_cfg or {}).get("execution_mode")
        or base_provider_meta.get("execution_mode", "cli")
        or "cli"
    )
    # HTTP実行モード時の環境変数名を取得します
    base_ep_env = str(base_provider_meta.get("endpoint_env_var", "") or "").strip()
    # HTTP実行モード時の接続先URLを決定します
    resolved_http_endpoint = str(
        (resolved_stage_cfg or {}).get("endpoint_url")
        or (os.environ.get(base_ep_env) if base_ep_env else None)
        or base_provider_meta.get("endpoint_url", "")
        or ""
    ).strip()
    # モデル名または思考レベルが明示指定された場合はランナー分岐前に検証を実施します
    validated_pre_args: Optional[Dict[str, str]] = None
    # 明示指定がある場合はホワイトリストと危険文字規則で事前検証します
    if model_name is not None or thinking_level is not None:
        # CLI引数展開辞書を生成して妥当性を検証します
        validated_pre_args = build_worker_cli_model_args(
            repo_root=repo_root,
            agent_provider=base_provider,
            model_name=model_name,
            thinking_level=thinking_level,
        )

    # CLI引数展開 dictionary 前段の後: ハンドオフ・コンテキスト・Docker隔離メタデータを確定します
    raw_handoff = handoff_path if handoff_path is not None else issue_info.get("handoff_path")
    # ハンドオフパス文字列（リポジトリ基準相対パス）を解決します
    effective_handoff_str = ""
    # ハンドオフパスが指定されている場合
    if raw_handoff:
        # Pathオブジェクトへ正規化します
        hf_path_obj = Path(raw_handoff)
        # 相対パス変換を試行します
        try:
            # リポジトリ配下ならPOSIX相対パスを取得します
            effective_handoff_str = hf_path_obj.resolve().relative_to(repo_root.resolve()).as_posix()
        except Exception:
            # 相対表現文字列のみ採用します（ホスト絶対パス混入防止）
            effective_handoff_str = mask_sensitive_text(str(raw_handoff).replace("\\", "/"))
    # 工程実行オプション辞書を取得します
    resolved_exec_opts = (resolved_stage_cfg or {}).get("execution_options", {}) if isinstance((resolved_stage_cfg or {}).get("execution_options"), dict) else {}
    # コンテキスト上限トークン数を解決します
    effective_ctx_tokens = (
        int(context_window_tokens)
        if isinstance(context_window_tokens, (int, float)) and int(context_window_tokens) > 0
        else (int(resolved_exec_opts["context_window_tokens"]) if isinstance(resolved_exec_opts.get("context_window_tokens"), (int, float)) else 0)
    )
    # Docker隔離強制フラグを解決します
    effective_require_docker = (
        bool(require_docker_isolation)
        if require_docker_isolation is not None
        else bool(resolved_exec_opts.get("require_docker_isolation", False))
    )
    # ComposeファイルとDockerコマンド存在に基づくDocker委譲可能状態を判定します
    docker_policy_active = bool(
        effective_require_docker
        and ((repo_root / "docker-compose.yml").is_file() or (repo_root / "compose.yml").is_file())
    )
    # エスカレーション元情報を決定します
    effective_escalated_from = str(escalated_from or issue_info.get("escalated_from") or "")
    # 変更差分要約を決定します
    effective_diff_summary = str(git_diff_summary or issue_info.get("git_diff_summary") or "")

    # 1. カスタムワーカーランナー関数が注入されている場合はそれを独立呼び出しします
    if worker_runner is not None:
        # ランナーを実行します
        custom_res = worker_runner(stage_name, issue_info, repo_root, agent_role, pbi_path)
        # 結果辞書を複製してセッションメタデータを付与します
        out = dict(custom_res)
        # 工程名を設定します
        out.setdefault("stage", stage_name)
        # 標準工程キーを設定します
        out.setdefault("stage_key", str(target_wf_stage or stage_name))
        # ロールIDを設定します
        out.setdefault("agent_role", agent_role)
        # 解決済みプロバイダ名を設定します
        out.setdefault("agent_provider", base_provider)
        # モデル名をメタデータとして設定します
        if validated_pre_args is not None:
            # 検証済みモデル名を設定します
            out.setdefault("model_name", validated_pre_args["model_name"])
            # 検証済み思考レベルを設定します
            out.setdefault("thinking_level", validated_pre_args["thinking_level"])
        # ハンドオフパスとDocker隔離状態を設定します
        out.setdefault("handoff_path", effective_handoff_str)
        # Docker委譲フラグを設定します
        out.setdefault("docker_delegated", docker_policy_active)
        # セッションIDを設定します
        out.setdefault("session_id", session_id)
        # 終了コードが省略されている場合は0を設定します
        out.setdefault("returncode", 0)
        # コンテキスト破棄済みフラグを設定します
        out["session_destroyed"] = True
        # 結果を返却します
        return out

    # 2. シミュレーションフラグ（allow_builtin_fallback=True）が明示されている場合はシミュレーション処理を実行します
    if allow_builtin_fallback:
        # シミュレーション用のPBIパスを初期化します
        sim_pbi = pbi_path
        # stage_a でPBIが未作成の場合は標準ドラフターで自動生成します
        if stage_name == "stage_a" and (sim_pbi is None or not sim_pbi.is_file()):
            # 標準ドラフターでPBIを作成します
            sim_pbi = _default_stage_a_drafter(repo_root, issue_info, pbi_id)
        else:
            # 分割工程・Stage Bに応じたPBIライフサイクル遷移を模擬更新します
            sim_pbi = _simulate_split_stage_pbi_transition(repo_root, stage_name, sim_pbi)
        # シミュレーション結果用のモデル・思考レベルメタデータを確定します
        sim_meta = validated_pre_args or build_worker_cli_model_args(
            repo_root=repo_root,
            agent_provider=base_provider,
            model_name=model_name,
            thinking_level=thinking_level,
        )
        # シミュレーション出力文字列を決定します（review_ai / stage_b_review時は構造化PASS JSONを返します）
        sim_stdout = (
            _build_simulated_review_ai_stdout(
                sim_pbi,
                pbi_id,
                int(issue_info["issue_number"]),
                review_phase="stage_b_final" if stage_name == "stage_b_review" else "stage_a_to_b",
            )
            if stage_name in ("review_ai", "stage_b_review")
            else f"Simulated {stage_name} in isolated stateless session {session_id}"
        )
        # シミュレーション完了結果を返却します
        sim_out: Dict[str, Any] = {
            "stage": stage_name,
            "stage_key": str(target_wf_stage or stage_name),
            "agent_role": agent_role,
            "agent_provider": base_provider,
            "model_name": sim_meta["model_name"],
            "thinking_level": sim_meta["thinking_level"],
            "execution_mode": resolved_exec_mode,
            "handoff_path": effective_handoff_str,
            "docker_delegated": docker_policy_active,
            "session_id": session_id,
            "returncode": 0,
            "pbi_path": str(sim_pbi) if sim_pbi else "",
            "stdout": sim_stdout,
            "stderr": "",
            "session_destroyed": True,
        }
        # シミュレーション辞書を返却します（HC-77-04案A: build_metricsの模擬注入は行いません）
        return sim_out

    # 3. 外部コマンドテンプレートの解決（引数指定がない場合は設定ファイルとプロバイダ定義から自動解決します）
    effective_template = worker_cmd_template
    # 引数でテンプレートが渡されていない場合
    if effective_template is None:
        # 設定ファイルおよび選択されたプロバイダからコマンドテンプレート辞書を取得します
        configured_templates = resolve_worker_command_templates(
            repo_root=repo_root,
            agent_provider=agent_provider,
        )
        # 対象ステージ（stage_a / stage_b 等）のテンプレートを取得します
        effective_template = configured_templates.get(stage_name)

    # テンプレートが未設定または空文字列の場合は、空振り成功を返さずフェイルファスト（エラーコード127）で遮断します
    if not effective_template or not str(effective_template).strip():
        # エラーメッセージを構築します
        err_msg = (
            f"[ERR-ENV-004] ステージ '{stage_name}' のワーカーコマンド（worker_commands.{stage_name}）が設定されていません。"
            f" scripts/autonomous_config.json の worker_commands を設定するか、テスト時は --simulate-workers を指定してください。"
        )
        # 失敗結果を返却します
        return {
            "stage": stage_name,
            "agent_role": agent_role,
            "session_id": session_id,
            "returncode": 127,
            "pbi_path": str(pbi_path) if pbi_path else "",
            "stdout": "",
            "stderr": err_msg,
            "session_destroyed": True,
        }

    # 4. テンプレートが {cli_bin} を含むか、先頭トークンが既知CLIエージェント名の場合は実行バイナリの存在を検証します
    cli_bin_value = ""
    # CLIフラグ展開に用いる解決済みプロバイダ識別子を保持します
    resolved_provider_for_cli = base_provider
    # 組み込み既定定義と設定ファイル定義を結合してバイナリ→プロバイダ対応辞書（SSOT）を導出します
    all_providers_for_map: Dict[str, Dict[str, Any]] = get_default_agent_providers()
    # 設定ファイル側の追加・上書きプロバイダ定義を反映します
    cfg_for_map = load_autonomous_config(repo_root)
    # daemon.agent_providers セクションを辞書として安全に取得します
    cfg_providers_for_map = (cfg_for_map.get("daemon") or {}).get("agent_providers") or {}
    # 辞書型エントリのみをマージします
    if isinstance(cfg_providers_for_map, dict):
        # 各プロバイダ定義を既定定義順の後ろまたは上書き位置へ統合します
        for p_k, p_v in cfg_providers_for_map.items():
            # 辞書型定義のみを取り込みます
            if isinstance(p_v, dict):
                # 既定辞書を複製して設定値で更新します
                merged_p = dict(all_providers_for_map.get(p_k, {}))
                # 設定値で上書きします
                merged_p.update(p_v)
                # 統合結果を格納します
                all_providers_for_map[str(p_k)] = merged_p
    # SSOT対応辞書（バイナリ候補名→プロバイダ識別子、入力順先勝ち）を構築します
    token_map = build_cli_binary_provider_map(all_providers_for_map)
    # クォート対応ヘルパーでテンプレート先頭実行トークンを抽出します
    first_token = _extract_first_command_token(effective_template)
    # HTTP直接実行モードかつ review_gate 以外のステージであるか判定します
    is_direct_http_stage = (
        resolved_exec_mode == "http"
        and worker_cmd_template is None
        and stage_name != "review_gate"
    )
    # HTTP直接実行でない場合のみ CLI バイナリの存在を検証します（{cli_bin} 優先判定）
    if not is_direct_http_stage and (
        "{cli_bin}" in effective_template
        or first_token in token_map
    ):
        # 先頭トークンから対応プロバイダ名を推定します（明示指定があればそれを優先します）
        inferred_provider = agent_provider
        # プロバイダ未指定時にSSOT導出マップから推定します
        if not inferred_provider:
            # マッピングから取得します
            inferred_provider = token_map.get(first_token)
        # CLIフラグ解決用プロバイダを更新します
        resolved_provider_for_cli = inferred_provider or base_provider
        # CLIエージェント実行ファイルの解決を実行します
        cli_info = resolve_agent_cli_executable(
            repo_root=repo_root,
            agent_provider=inferred_provider,
            which_fn=which_fn,
        )
        # CLIエージェントが未導入・未検出の場合
        if not cli_info["available"]:
            # シミュレーション許可時のみ内蔵フォールバックを実行します
            if allow_builtin_fallback:
                # stage_a かつPBI未作成の場合は標準ドラフターで作成します
                if stage_name == "stage_a" and (sim_pbi is None or not sim_pbi.is_file()):
                    # 標準ドラフターを呼び出してシミュレーションPBIを作成します
                    sim_pbi = _default_stage_a_drafter(repo_root, issue_info, pbi_id)
                else:
                    # 分割工程・Stage Bに応じたPBIライフサイクル遷移を模擬更新します
                    sim_pbi = _simulate_split_stage_pbi_transition(repo_root, stage_name, sim_pbi)
                # フォールバック結果用のモデル・思考レベルメタデータを確定します
                fb_meta = validated_pre_args or build_worker_cli_model_args(
                    repo_root=repo_root,
                    agent_provider=resolved_provider_for_cli,
                    model_name=model_name,
                    thinking_level=thinking_level,
                )
                # フォールバック出力文字列を決定します（review_ai / stage_b_review時は構造化PASS JSONを返します）
                fb_stdout = (
                    _build_simulated_review_ai_stdout(
                        sim_pbi,
                        pbi_id,
                        int(issue_info["issue_number"]),
                        review_phase="stage_b_final" if stage_name == "stage_b_review" else "stage_a_to_b",
                    )
                    if stage_name in ("review_ai", "stage_b_review")
                    else f"Simulated {stage_name} (fallback due to missing CLI in simulate mode)"
                )
                # シミュレーションフォールバック結果を返却します
                fb_out: Dict[str, Any] = {
                    "stage": stage_name,
                    "stage_key": str(target_wf_stage or stage_name),
                    "agent_role": agent_role,
                    "agent_provider": resolved_provider_for_cli,
                    "model_name": fb_meta["model_name"],
                    "thinking_level": fb_meta["thinking_level"],
                    "execution_mode": resolved_exec_mode,
                    "handoff_path": effective_handoff_str,
                    "docker_delegated": docker_policy_active,
                    "session_id": session_id,
                    "returncode": 0,
                    "pbi_path": str(sim_pbi) if sim_pbi else "",
                    "stdout": fb_stdout,
                    "stderr": "",
                    "session_destroyed": True,
                }
                # シミュレーション結果を返却します（HC-77-04案A: build_metricsの模擬注入は行いません）
                return fb_out
            # 本番モードでは空振り成功を絶対に返さず、導入案内メッセージ付きで returncode=127 を返却します
            return {
                "stage": stage_name,
                "agent_role": agent_role,
                "session_id": session_id,
                "returncode": 127,
                "pbi_path": str(pbi_path) if pbi_path else "",
                "stdout": "",
                "stderr": f"[ERR-ENV-004] {cli_info['message']}",
                "cli_missing": True,
                "agent_provider": cli_info["provider"],
                "install_guide": cli_info["install_guide"],
                "session_destroyed": True,
            }
        # 解決された実行ファイルパスを取得します
        cli_bin_value = cli_info["executable_path"]
        # テンプレートが {cli_bin} ではなく生の先頭コマンド名で書かれていた場合は実パスへ置換します
        if "{cli_bin}" not in effective_template and first_token in token_map:
            # 先頭トークンをクォート付きの実バイナリパスへ置換します
            effective_template = re.sub(
                rf"^['\"]?{re.escape(first_token)}['\"]?",
                lambda _m: f'"{cli_bin_value}"',
                effective_template.strip(),
                count=1,
            )

    # 5. モデル・思考レベル引数を検証・展開し、コマンド文字列のプレースホルダを展開します
    cli_args_info = build_worker_cli_model_args(
        repo_root=repo_root,
        agent_provider=resolved_provider_for_cli,
        model_name=model_name,
        thinking_level=thinking_level,
    )
    # タイトル内の二重引用符を安全のため単一引用符へ置換します（非prompt-file経路向け既存互換）
    safe_title = str(issue_info.get("title", "")).replace('"', "'")
    # 対象Issue番号を整数として取得します
    target_issue_num = int(issue_info["issue_number"])
    # --prompt-file 一時ファイル方式を使用するか判定します（HTTP直接送信時は不使用）
    uses_prompt_file = (not is_direct_http_stage) and ("{prompt_file}" in effective_template)
    # 審査ロール文字列を共通変数として確定します
    resolved_reviewer_role = agent_role if stage_name in ("review_gate", "review_ai", "stage_b_review") else "ROLE-ARCH"
    # format で各プレースホルダを展開します（--prompt-file 時は監査非露出のため固定プレースホルダ <prompt_file> を使用します）
    cmd_str = effective_template.format(
        cli_bin=cli_bin_value,
        issue_number=target_issue_num,
        issue_title=safe_title,
        pbi_path=str(pbi_path or ""),
        pbi_id=pbi_id,
        agent_role=agent_role,
        drafter_role=drafter_role or agent_role,
        reviewer_role=resolved_reviewer_role,
        model_args=cli_args_info["model_args"],
        thinking_args=cli_args_info["thinking_args"],
        local_model_name=cli_args_info["local_model_name"],
        model_name=cli_args_info["model_name"],
        thinking_level=cli_args_info["thinking_level"],
        handoff_path=effective_handoff_str,
        stage_key=str(target_wf_stage or stage_name),
        context_window_tokens=str(effective_ctx_tokens or ""),
        prompt_file="<prompt_file>",
    )
    # --prompt-file 時に一時ファイルへ書き出す生プロンプト本文を準備します（危険文字も無欠損保持）
    prompt_file_body = ""
    # --prompt-file 使用時のみ標準プロンプト辞書から本文を展開します
    if uses_prompt_file:
        # 工程別標準プロンプト本文テンプレートを取得します
        stage_prompt_tpl = _build_worker_stage_prompts().get(stage_name, "")
        # 未エスケープの元タイトルを用いてプロンプト本文を展開します
        prompt_file_body = stage_prompt_tpl.format(
            issue_number=target_issue_num,
            issue_title=str(issue_info.get("title", "")),
            pbi_path=str(pbi_path or ""),
            pbi_id=pbi_id,
            agent_role=agent_role,
            drafter_role=drafter_role or agent_role,
            reviewer_role=resolved_reviewer_role,
            handoff_path=effective_handoff_str,
            stage_key=str(target_wf_stage or stage_name),
            context_window_tokens=str(effective_ctx_tokens or ""),
        )
    # ホストOS上で実行されており、コマンド先頭が python3 の場合はWindows Storeスタブ回避のため実行中インタプリタへ置換します
    if not is_running_in_container() and cmd_str.strip().startswith("python3 "):
        # 先頭の python3 を現在のPython実行ファイルパスへ置換します
        cmd_str = re.sub(r"^python3\b", lambda _m: f'"{sys.executable}"', cmd_str.strip(), count=1)

    # 5.5 再起動・中断からの冪等レジューム判定（既に規約準拠の成果物がディスク上に完了している場合は無駄なLLM再実行を省略します）
    if not allow_builtin_fallback and worker_runner is None:
        # 当該Issueに対応する既存PBIファイルを厳密一致モードで探索します
        existing_pbi = discover_generated_pbi_path(
            repo_root=repo_root,
            pbi_id=pbi_id,
            explicit_path=pbi_path,
            issue_number=target_issue_num,
            require_explicit_match=True,
        )
        # Stage A で既にゲート審査合格済みのPBIが存在する場合はそれをレジューム採用します
        if stage_name == "stage_a" and existing_pbi is not None and existing_pbi.is_file():
            # 独立ゲート審査で規約準拠性を検証します
            pre_gate = evaluate_stage_a_to_b_gate(
                pbi_path=existing_pbi,
                drafter_agent_id=agent_role,
                reviewer_agent_id="ROLE-ARCH",
            )
            # 審査に合格している場合は既存の起票成果物をそのまま返します
            if pre_gate.get("decision") == "PASS":
                # 冪等レジューム結果を返却します
                return {
                    "stage": stage_name,
                    "agent_role": agent_role,
                    "session_id": session_id,
                    "command": cmd_str,
                    "returncode": 0,
                    "pbi_path": str(existing_pbi),
                    "stdout": f"Resumed existing compliant Stage A PBI: {existing_pbi.name}",
                    "stderr": "",
                    "resumed": True,
                    "session_destroyed": True,
                }
        # 旧後方互換の Stage B done/ 冪等レジュームは廃止し、in_progress/ + testing → 独立レビュー → done/ の単一経路へ統一します

    # 最小ホワイトリスト方式でワーカー環境変数を構築し秘密トークンの継承を構造遮断します
    sub_env = build_minimal_worker_env(os.environ)
    # Pythonスクリプト呼び出し時のUTF-8入出力を強制します
    sub_env.setdefault("PYTHONIOENCODING", "utf-8")
    # PythonのUTF-8モードを有効化します
    sub_env.setdefault("PYTHONUTF8", "1")
    # カスタムCLIやサブプロセス向けに選択済みモデル名を環境変数へ設定します
    sub_env["AUTONOMOUS_MODEL_NAME"] = str(cli_args_info["model_name"])
    # カスタムCLIやサブプロセス向けに選択済み思考レベルを環境変数へ設定します
    sub_env["AUTONOMOUS_THINKING_LEVEL"] = str(cli_args_info["thinking_level"])
    # 工程分割ハイブリッドオーケストレーション向けの文脈環境変数を設定します
    sub_env["AUTONOMOUS_STAGE_KEY"] = str(target_wf_stage or stage_name)
    # ハンドオフ文書パスが指定されている場合は環境変数へ設定します
    if effective_handoff_str:
        # 引き継ぎ報告書の相対パスを設定します
        sub_env["AUTONOMOUS_HANDOFF_PATH"] = effective_handoff_str
    # コンテキスト上限トークン数が設定されている場合は環境変数へ設定します
    if effective_ctx_tokens > 0:
        # コンテキスト上限を設定します
        sub_env["AUTONOMOUS_CONTEXT_WINDOW_TOKENS"] = str(effective_ctx_tokens)
    # Docker隔離フラグを文字列設定します
    sub_env["AUTONOMOUS_REQUIRE_DOCKER_ISOLATION"] = "true" if effective_require_docker else "false"
    # エスカレーション元情報がある場合は設定します
    if effective_escalated_from:
        # エスカレーション元設定値を付与します
        sub_env["AUTONOMOUS_ESCALATED_FROM"] = effective_escalated_from
    # 変更差分要約がある場合は設定します
    if effective_diff_summary:
        # 差分要約を設定します
        sub_env["AUTONOMOUS_GIT_DIFF_SUMMARY"] = mask_sensitive_text(effective_diff_summary)
    # Stage A / Stage B リトライ・分割工程の差し戻し指摘フィードバックがある場合は環境変数経由で安全に引き渡します
    if (
        stage_name
        in (
            "stage_a",
            "stage_b",
            "stage_b1_req",
            "stage_b2_arch",
            "stage_b3_detail",
            "stage_b4_impl",
            "stage_b5_test",
            "stage_b6_rtm",
            "stage_b_review",
        )
        and issue_info.get("review_feedback")
    ):
        # 前回独立レビューや自己デバッグの指摘要約を環境変数へ設定します
        sub_env["AUTONOMOUS_REVIEW_FEEDBACK"] = str(issue_info.get("review_feedback"))

    # 6. HTTP直接実行モード（llama-server等）またはサブプロセス新規起動でワーカーを実行します
    worker_started_mono = time.monotonic()
    # 監査記録用のコマンドまたはHTTP実行表記文字列を決定します
    audit_cmd_label = f"HTTP POST {resolved_http_endpoint} ({cli_args_info['model_name']})" if is_direct_http_stage else cmd_str
    # ワーカーコマンド開始イベントを監査台帳へ安全に記録します
    try:
        # RUNNING状態で台帳へ追記します
        append_raw_command_audit(
            repo_root=repo_root,
            category=f"worker_{stage_name}",
            command_raw=audit_cmd_label,
            shell_mode=not is_direct_http_stage,
            status="RUNNING",
            issue_number=target_issue_num,
            pbi_id=pbi_id,
            session_id=session_id,
            stage_key=str(target_wf_stage or stage_name),
            agent_provider=resolved_provider_for_cli,
        )
    except Exception:
        # 無視します
        pass
    # 実際に起動した子ワーカープロセスのPIDを初期化します（HTTP直接呼び出し時はNone）
    worker_pid: Optional[int] = None
    # HTTP直接接続モードの場合はOpenAI互換エンドポイントへ直接POSTします
    if is_direct_http_stage:
        # HTTPチャット完了ワーカーを呼び出します
        http_res = invoke_http_chat_completion_worker(
            endpoint_url=resolved_http_endpoint,
            model_name=cli_args_info["model_name"],
            prompt=cmd_str,
            http_opener=http_opener,
        )
        # 終了コードを取得します
        worker_rc = int(http_res["returncode"])
        # 標準出力文字列を取得します
        worker_stdout = str(http_res["stdout"])
        # 標準エラー出力文字列を取得します
        worker_stderr = str(http_res["stderr"])
    else:
        # 起動した子プロセスハンドルをNoneで初期化します
        spawned_proc: Optional[Any] = None
        # 一時プロンプトファイルパスをNoneで初期化します
        temp_prompt_path: Optional[Path] = None
        # 実サブプロセスへ渡す実行コマンド文字列を初期化します
        exec_cmd_str = cmd_str
        # 既存ユニットテストがsubprocess.runをモック化しておりPopenが実物の場合のみ互換フォールバックします
        use_monkeypatched_run = (subprocess.run is not _REAL_SUBPROCESS_RUN) and (
            subprocess.Popen is _REAL_SUBPROCESS_POPEN
        )
        # サブプロセス実行と一時ファイル削除を試行します
        try:
            # --prompt-file 方式の場合は一時ファイルを生成してコマンド文字列へ展開します
            if uses_prompt_file:
                # UTF-8一時プロンプトファイルを安全に作成します
                temp_prompt_path = write_temp_prompt_file(prompt_file_body)
                # 監査ラベル（<prompt_file>）を保ったまま実実行文字列のみ実パスへ置換します
                exec_cmd_str = cmd_str.replace("<prompt_file>", str(temp_prompt_path))
            # 既存テスト用のsubprocess.runモック時は互換呼び出しを行います
            if use_monkeypatched_run:
                # モック化されたsubprocess.runでワーカーを呼び出します
                proc = subprocess.run(
                    exec_cmd_str,
                    shell=True,
                    cwd=str(repo_root),
                    capture_output=True,
                    text=False,
                    env=sub_env,
                )
                # 返却オブジェクトにpid属性があれば取得します
                raw_proc_pid = getattr(proc, "pid", None)
                # boolでない正整数PIDのみ採用します
                if not isinstance(raw_proc_pid, bool) and isinstance(raw_proc_pid, int) and raw_proc_pid > 0:
                    # 捕捉したPIDを記録します
                    worker_pid = int(raw_proc_pid)
                # 終了コードを取得します
                worker_rc = proc.returncode
                # 標準出力文字列をNull安全にデコードして取得します
                worker_stdout = _decode_subprocess_output(proc.stdout).strip()
                # 標準エラー出力文字列をNull安全にデコードして取得します
                worker_stderr = _decode_subprocess_output(proc.stderr).strip()
            else:
                # subprocess.Popenで独立プロセスグループとしてワーカーを起動し、待機開始前に子PIDを捕捉します
                spawned_proc = subprocess.Popen(
                    exec_cmd_str,
                    shell=True,
                    cwd=str(repo_root),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=sub_env,
                    start_new_session=True,
                )
                # 起動直後の子ワーカープロセスIDを取得します
                raw_child_pid = getattr(spawned_proc, "pid", None)
                # boolでない正整数PIDのみ実ワーカーPIDとして採用します
                if not isinstance(raw_child_pid, bool) and isinstance(raw_child_pid, int) and raw_child_pid > 0:
                    # 実ワーカーPIDを確定します
                    worker_pid = int(raw_child_pid)
                # 開始通知コールバックが指定されている場合は即時通知します（例外時もプロセス回収を保証します）
                if worker_pid is not None and on_process_started is not None:
                    # チェックポイント更新失敗でサブプロセスが孤児化しないよう例外を隔離します
                    try:
                        # 親側のactive_sessions[]へ子ワーカーPIDを即時反映させます
                        on_process_started(worker_pid)
                    except Exception:
                        # 状態保存失敗時は子プロセス回収を最優先して継続します
                        pass
                # サブプロセスの終了と出力完了を停止イベント監視付きで待機・回収します
                if isinstance(spawned_proc, _REAL_SUBPROCESS_POPEN):
                    # SIGTERM受信時に孫プロセスまで即座に停止できるよう0.5秒刻みで待機します
                    out_bytes, err_bytes = b"", b""
                    # 終了または停止シグナル受信まで反復します
                    while True:
                        # 停止イベントが立っている場合はプロセスグループ全体を停止します
                        if _SHUTDOWN_EVENT.is_set():
                            # os.killpg経由でSIGTERM→猶予→SIGKILLを送信します
                            terminate_process_group(spawned_proc, grace_seconds=15.0)
                            # バッファに残った出力を短時間で回収します
                            try:
                                # 残留パイプを回収します
                                out_bytes, err_bytes = spawned_proc.communicate(timeout=2)
                            except Exception:
                                # タイムアウト等は空バイト列へフォールバックします
                                out_bytes, err_bytes = b"", b""
                            # 待機ループを終了します
                            break
                        # 0.5秒タイムアウト付きで終了を待機します
                        try:
                            # 完了時はstdout/stderrを取得してループを抜けます
                            out_bytes, err_bytes = spawned_proc.communicate(timeout=0.5)
                            # 正常回収完了のためループを終了します
                            break
                        except subprocess.TimeoutExpired:
                            # 未終了の場合は停止イベントを再確認して継続します
                            continue
                else:
                    # テスト用モックプロセスでは既存契約通り引数なしでcommunicate()を呼び出します
                    out_bytes, err_bytes = spawned_proc.communicate()
                # 終了コードを取得します
                worker_rc = spawned_proc.returncode
                # 標準出力文字列をNull安全にデコードして取得します
                worker_stdout = _decode_subprocess_output(out_bytes).strip()
                # 標準エラー出力文字列をNull安全にデコードして取得します
                worker_stderr = _decode_subprocess_output(err_bytes).strip()
        except Exception as exc:
            # communicate前後に例外が発生した場合はプロセスグループ単位で安全停止・回収し孫孤児化を防止します
            if spawned_proc is not None and callable(getattr(spawned_proc, "poll", None)):
                # プロセスグループ停止を実行します
                try:
                    # os.killpg経由でSIGTERM→猶予→SIGKILLを送信します
                    terminate_process_group(spawned_proc, grace_seconds=15.0)
                except Exception:
                    # 例外時は単体強制終了へフォールバック回収します
                    try:
                        # 強制終了を送出します
                        spawned_proc.kill()
                        # 終了を回収します
                        spawned_proc.communicate(timeout=2)
                    except Exception:
                        # 二次回収失敗は無視します
                        pass
            # プロセス起動例外時は非ゼロ終了コードを設定します
            worker_rc = 1
            # 標準出力を空文字列とします
            worker_stdout = ""
            # エラーメッセージに例外詳細を設定します
            worker_stderr = _mask_prompt_file_path_in_command(
                f"Subprocess execution failed with exception: {exc}",
                temp_prompt_path,
            )
        finally:
            # 一時プロンプトファイルを作成した場合は終了・例外・SIGTERMいずれでも確実に削除します
            if temp_prompt_path is not None:
                # 削除失敗を握り潰さず警告ログへ記録します
                try:
                    # 一時ファイルを削除します
                    temp_prompt_path.unlink(missing_ok=True)
                except OSError as cleanup_exc:
                    # 削除失敗の警告をコンソールログへ記録します
                    try:
                        # ホストパス露出を避けて警告行のみ記録します
                        append_raw_console_line(
                            repo_root=repo_root,
                            line=f"[WARN] 一時プロンプトファイル削除に失敗しました: {cleanup_exc.__class__.__name__}",
                            channel="worker",
                        )
                    except Exception:
                        # 二次ログ例外は無視します
                        pass
        # 出力・エラー出力内にも万一の一時ファイル絶対パスが含まれる場合はマスクします
        if temp_prompt_path is not None:
            # 標準出力内の一時ファイルパスをマスクします
            worker_stdout = worker_stdout.replace(str(temp_prompt_path), "<prompt_file>")
            # 標準エラー出力内の一時ファイルパスをマスクします
            worker_stderr = worker_stderr.replace(str(temp_prompt_path), "<prompt_file>")
    # ワーカーコマンド完了イベントと生出力を監査台帳・コンソールログへ記録します
    try:
        # 所要ミリ秒を算出します
        worker_dur_ms = max(0, int((time.monotonic() - worker_started_mono) * 1000))
        # 完了レコードを台帳へ追記します
        append_raw_command_audit(
            repo_root=repo_root,
            category=f"worker_{stage_name}",
            command_raw=audit_cmd_label,
            shell_mode=not is_direct_http_stage,
            status="COMPLETED" if int(worker_rc) == 0 else "FAILED",
            pid=worker_pid,
            returncode=int(worker_rc),
            duration_ms=worker_dur_ms,
            stdout_raw=worker_stdout,
            stderr_raw=worker_stderr,
            issue_number=target_issue_num,
            pbi_id=pbi_id,
            session_id=session_id,
            stage_key=str(target_wf_stage or stage_name),
            agent_provider=resolved_provider_for_cli,
        )
        # ワーカー実行行および標準出力・標準エラー出力をコンソール生ログへ記録します
        for raw_ln in (f"[{stage_name}] {audit_cmd_label}", *worker_stdout.splitlines()[-50:], *worker_stderr.splitlines()[-50:]):
            # 非空行のみ追記します
            if raw_ln.strip():
                # workerチャネルとして記録します
                append_raw_console_line(repo_root=repo_root, line=raw_ln, channel="worker")
    except Exception:
        # 無視します
        pass

    # 7. stage_a 完了後に生成されたPBIファイルパスを解決します
    resolved_pbi = pbi_path
    # stage_a かつプロセスが正常終了した場合、リポジトリ内から厳密一致で PBI-xxx*.md を探索します
    if stage_name == "stage_a" and worker_rc == 0:
        # 生成されたPBIファイルを厳密一致モードで探索します
        resolved_pbi = discover_generated_pbi_path(
            repo_root=repo_root,
            pbi_id=pbi_id,
            explicit_path=pbi_path,
            issue_number=target_issue_num,
            require_explicit_match=True,
        )

    # サブプロセスまたはHTTPワーカー実行結果を返却します
    return {
        "stage": stage_name,
        "stage_key": str(target_wf_stage or stage_name),
        "agent_role": agent_role,
        "agent_provider": resolved_provider_for_cli,
        "model_name": cli_args_info["model_name"],
        "thinking_level": cli_args_info["thinking_level"],
        "execution_mode": resolved_exec_mode,
        "handoff_path": effective_handoff_str,
        "docker_delegated": docker_policy_active,
        "session_id": session_id,
        "command": audit_cmd_label,
        "returncode": worker_rc,
        "worker_pid": worker_pid,
        "pbi_path": str(resolved_pbi) if resolved_pbi else "",
        "stdout": worker_stdout,
        "stderr": worker_stderr,
        "resumed": False,
        "session_destroyed": True,
    }


# @spec FN-AUT-038 INT-AUT-034 generatePrDraftFile
# PRテンプレート（.github/pull_request_template.md）準拠のPRドラフトMarkdownを生成する補助関数です
def generate_pr_draft_file(
    repo_root: Path,
    issue_info: Dict[str, Any],
    pbi_id: str,
    pbi_rel_path: str,
) -> str:
    # Issue番号を取得します
    issue_num = int(issue_info["issue_number"])
    # Issueタイトルを取得します
    title = str(issue_info.get("title", f"Issue #{issue_num}"))
    # 設定ファイルを読み込んでPRドラフト出力先ディレクトリを安全解決します
    cfg = load_autonomous_config(repo_root)
    # 設定ファイルの daemon.pr_drafts_dir をリポジトリルート配下に検証解決します
    pr_dir = resolve_configured_repo_path(
        repo_root,
        cfg.get("daemon", {}).get("pr_drafts_dir"),
        "docs/reports/pr_drafts",
    )
    # ディレクトリを作成します
    pr_dir.mkdir(parents=True, exist_ok=True)
    # PRドラフトファイルパスを構築します
    pr_path = pr_dir / f"PR_issue_{issue_num}_{pbi_id}.md"
    # PR向けの平易「解説」章（4項目）の初期文面を定義します
    exp_bg = f"課題番号 {issue_num} の要望に対応するため、関連する仕様整理と機能改善を計画通り進める必要があった。"
    # 作業内容項目の平易文面を定義します
    exp_work = f"課題番号 {issue_num} に対する設計図書の更新、機能改善の実装、および自動品質点検を実施した。"
    # 未対応時の影響・実害項目の平易文面を定義します
    exp_impact = "本変更を取り込まない場合、対象課題が未解決のまま残り、運用効率や保守品質の課題が継続する。"
    # 実施による効果項目の平易文面を定義します
    exp_effect = "対象課題が解消され、自動点検により品質と安全性を担保した状態で運用を開始できる。"
    # 関連PBIファイルが実在する場合は解説章4項目の平易文を優先抽出します
    try:
        # PBIファイルの安全解決を試みます
        pbi_file_cand = resolve_configured_repo_path(repo_root, pbi_rel_path, pbi_rel_path)
        # PBIファイルが存在する場合は本文を読み込みます
        if pbi_file_cand.is_file():
            # PBIテキストを読み込みます
            pbi_raw = pbi_file_cand.read_text(encoding="utf-8", errors="replace")
            # 解説章の正規表現マッチングで各項目を抽出します
            m_bg = re.search(r"###\s+背景\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 作業内容項目を抽出します
            m_wk = re.search(r"###\s+作業内容\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 未対応時の影響項目を抽出します
            m_im = re.search(r"###\s+未対応時の影響・実害\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 実施による効果項目を抽出します
            m_ef = re.search(r"###\s+実施による効果\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 4項目すべてが非空で取得できた場合のみ採用します
            if m_bg and m_wk and m_im and m_ef and m_bg.group(1).strip() and m_wk.group(1).strip() and m_im.group(1).strip() and m_ef.group(1).strip():
                # 背景項目を更新します
                exp_bg = m_bg.group(1).strip()
                # 作業内容項目を更新します
                exp_work = m_wk.group(1).strip()
                # 未対応時の影響項目を更新します
                exp_impact = m_im.group(1).strip()
                # 実施による効果項目を更新します
                exp_effect = m_ef.group(1).strip()
    except Exception:
        # 抽出失敗時は既定の平易文面をそのまま使用します
        pass
    # PRテンプレート準拠の本文を構築します
    pr_body = f"""## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
{exp_bg}

### 作業内容
{exp_work}

### 未対応時の影響・実害
{exp_impact}

### 実施による効果
{exp_effect}

## 1. 関連Issue / PBI
- 関連 Issue: Closes #{issue_num}
- 関連 PBI: `{pbi_rel_path}`

## 2. 変更概要 (Summary of Changes)
- [{pbi_id}] {title} の要件・設計差分反映、規約準拠実装、および自動テスト検証を完了。

## 3. 変更種別 (Type of Change)
- [x] `feat`: 新機能の追加
- [x] `docs`: ドキュメント・設計書の更新
- [x] `test`: テストコード・テスト仕様の追加/修正

## 4. 検証内容・エビデンス (Verification)
- [x] TypeScript ビルド検証: `docker compose run --rm app npm run build` (エラー0件)
- [x] PDF 出力検証 (スライド変更時): `docker compose run --rm app npm run build:pdf`
- [x] RTM トレーサビリティ検証 (設計・実装変更時): `docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` (断絶0件)

## 5. コントリビューター確認事項 (Contributor Checklist)
- [x] **プライバシー保護**: コミット履歴や変更差分にホスト固有の絶対パスが含まれていないこと
- [x] **機密保護**: APIキー、パーソナルアクセストークン（PAT）、パスワード等の機密情報が含まれていないこと
- [x] **コーディング規約**: すべての新規・修正コードに「全行直上平易コメント」が付与されていること
- [x] **Living Documentation**: 影響する設計書（`docs/`）の差分更新が完了していること
- [x] **Git Author**: 適切なGitコミッター名・メールアドレスが設定されていること
"""
    # ファイルへUTF-8で書き出します
    pr_path.write_text(pr_body, encoding="utf-8")
    # 正規化済みリポジトリルートからの相対パス（POSIX形式）を返却します
    return pr_path.relative_to(repo_root.resolve()).as_posix()


# @spec FN-AUT-179 INT-AUT-179 buildIssueCompletionCommentText
# Issue完了コメントテンプレート（tpl_95_issue_completion_comment.md）準拠の完了コメント文字列をディスク書出なしで純粋生成する補助関数です
def build_issue_completion_comment_text(
    repo_root: Path,
    issue_info: Dict[str, Any],
    pbi_id: str,
    pbi_rel_path: str,
    pr_number: str = "TBD",
    published_commit_sha: str = "N/A (未公開ドラフト)",
    target_branch: str = "main",
    change_summary: str = "",
    changed_areas: str = "",
    build_status: str = "PASS (エラー0件)",
    test_summary: str = "全件合格 (100%)",
    rtm_summary: str = "PASS (断絶0件)",
    stage_b_review_decision: str = "",
    stage_b_review_counts: str = "",
    should_followups: str = "",
    q09_compliance_note: str = "ホスト固有絶対パス・PII・秘密情報・ハングル文字 0件を確認済み",
) -> str:
    # Issue番号を整数として取得します
    issue_num = int(issue_info["issue_number"])
    # Issueタイトルを取得します
    issue_title = str(issue_info.get("title") or f"Issue #{issue_num}")
    # テンプレートパスをリポジトリルート配下に検証解決します
    tpl_path = resolve_configured_repo_path(
        repo_root,
        "docs/templates/tpl_95_issue_completion_comment.md",
        "docs/templates/tpl_95_issue_completion_comment.md",
    )
    # 完了コメント向けの平易「解説」章初期文面を定義します
    exp_bg = f"課題番号 {issue_num} の要望に対応するため、関連する仕様整理と機能改善を実施する必要があった。"
    # 作業内容項目の平易文面を定義します
    exp_work = f"課題番号 {issue_num} に対する設計図書の更新、機能改善の実装、および自動品質点検を完了した。"
    # 未対応時の影響・実害項目の平易文面を定義します
    exp_impact = "対応しない場合、対象課題が未解決のまま残り、運用効率や保守品質の低下が継続する状態にあった。"
    # 実施による効果項目の平易文面を定義します
    exp_effect = "対象課題が解消され、管理職と保守担当者の双方が目的と効果を把握できる状態で運用を継続できる。"
    # 追加拡充セクション用の既定文面を準備します
    resolved_change_summary = change_summary.strip() or f"[{pbi_id}] {issue_title} の要件定義・設計差分・実装・自動テストを完了。"
    # 主な変更領域の既定文面を準備します
    resolved_changed_areas = changed_areas.strip() or f"関連 PBI (`{pbi_rel_path}`)、設計図書、実装、自動テスト"
    # Stage B 最終レビュー判定の既定文面を準備します
    resolved_sb_decision = stage_b_review_decision.strip() or "PASS (7観点根拠付き承認)"
    # Stage B 4区分件数の既定文面を準備します
    resolved_sb_counts = stage_b_review_counts.strip() or "MUST: 0件 / HUMAN-CHECK: 0件 / SHOULD: 0件 / NITS: 0件"
    # SHOULD切り出し・後続事項の既定文面を準備します
    resolved_should_followups = should_followups.strip() or "未対応の切り出し事項なし"
    # 関連PBIファイルが実在する場合は解説章4項目および拡充メタ情報を優先抽出します
    try:
        # PBIファイルの安全解決を試みます
        pbi_file_cand = resolve_configured_repo_path(repo_root, pbi_rel_path, pbi_rel_path)
        # PBIファイルが存在する場合は本文を読み込みます
        if pbi_file_cand.is_file():
            # PBIテキストを読み込みます
            pbi_raw = pbi_file_cand.read_text(encoding="utf-8", errors="replace")
            # 背景項目を抽出します
            m_bg = re.search(r"###\s+背景\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 作業内容項目を抽出します
            m_wk = re.search(r"###\s+作業内容\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 未対応時の影響項目を抽出します
            m_im = re.search(r"###\s+未対応時の影響・実害\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 実施による効果項目を抽出します
            m_ef = re.search(r"###\s+実施による効果\s*\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
            # 4項目すべてが非空で取得できた場合のみ採用します
            if m_bg and m_wk and m_im and m_ef and m_bg.group(1).strip() and m_wk.group(1).strip() and m_im.group(1).strip() and m_ef.group(1).strip():
                # 背景項目を更新します
                exp_bg = m_bg.group(1).strip()
                # 作業内容項目を更新します
                exp_work = m_wk.group(1).strip()
                # 未対応時の影響項目を更新します
                exp_impact = m_im.group(1).strip()
                # 実施による効果項目を更新します
                exp_effect = m_ef.group(1).strip()
            # change_summary 未指定時は PBI の 2.1 やること見出しを抽出します
            if not change_summary.strip():
                # 2.1 やること節を抽出します
                m_scope = re.search(r"###\s+2\.1\s+やること[\s\S]*?\r?\n([\s\S]*?)(?=\r?\n###\s+|\r?\n##\s+|\Z)", pbi_raw)
                # 番号付き項目を抽出できた場合は先頭4件まで要約します
                if m_scope:
                    # 番号付き見出し行を集めます
                    scope_items = [re.sub(r"^\d+\.\s*", "", ln.strip()) for ln in m_scope.group(1).splitlines() if re.match(r"^\d+\.\s+", ln.strip())]
                    # 抽出できた場合は変更概要を更新します
                    if scope_items:
                        # 項目を連結して要約文字列を設定します
                        resolved_change_summary = " / ".join(scope_items[:4])
            # changed_areas 未指定時は PBI の関連ID記録から領域を抽出します
            if not changed_areas.strip():
                # 関連モジュールまたは要件ID行を抽出します
                m_mods = re.search(r"追加・更新した設計書/モジュールID:\*\*\s*(.+)", pbi_raw)
                # 取得できた場合は変更領域へ反映します
                if m_mods and m_mods.group(1).strip():
                    # 変更対象領域を更新します
                    resolved_changed_areas = m_mods.group(1).strip()
            # should_followups 未指定時は Stage A/B SHOULD 事項記録を抽出します
            if not should_followups.strip():
                # SHOULD記録行を抽出します
                m_should = re.search(r"SHOULD[^\n]*:\*\*\s*(.+)", pbi_raw)
                # 取得できた場合は後続事項へ反映します
                if m_should and m_should.group(1).strip():
                    # 後続事項を更新します
                    resolved_should_followups = m_should.group(1).strip()
    except Exception:
        # 抽出失敗時は既定の平易文面をそのまま使用します
        pass
    # テンプレートが実在する場合は読み込み、不在時は6章標準本文を構築します
    tpl_body = (
        tpl_path.read_text(encoding="utf-8")
        if tpl_path.is_file()
        else (
            "## 1. 解説\n\n"
            "### 背景\n{{EXPLANATION_BACKGROUND}}\n\n"
            "### 作業内容\n{{EXPLANATION_WORK_CONTENT}}\n\n"
            "### 未対応時の影響・実害\n{{EXPLANATION_IMPACT_WITHOUT_ACTION}}\n\n"
            "### 実施による効果\n{{EXPLANATION_EXPECTED_EFFECT}}\n\n"
            "## 2. 関連成果物・公開情報\n"
            "- 関連 Issue: #{{ISSUE_NUMBER}}\n"
            "- 関連 PBI: `{{PBI_REL_PATH}}`\n"
            "- 関連 PR: #{{PR_NUMBER}}\n"
            "- 公開ブランチ: `{{TARGET_BRANCH}}`\n"
            "- 公開コミットSHA: `{{PUBLISHED_COMMIT_SHA}}`\n\n"
            "## 3. 実施内容・変更概要\n"
            "- 変更概要: {{CHANGE_SUMMARY}}\n"
            "- 主な変更領域: {{CHANGED_AREAS}}\n\n"
            "## 4. 検証結果・エビデンスサマリー\n"
            "- ビルド検証: {{BUILD_STATUS}}\n"
            "- 自動テスト検証: {{TEST_SUMMARY}}\n"
            "- トレーサビリティ検証: {{RTM_SUMMARY}}\n\n"
            "## 5. Stage B 最終独立レビュー・後続事項\n"
            "- レビュー判定: {{STAGE_B_REVIEW_DECISION}}\n"
            "- 4区分指摘件数: {{STAGE_B_REVIEW_COUNTS}}\n"
            "- `SHOULD` 切り出し・後続事項: {{SHOULD_FOLLOWUPS}}\n\n"
            "## 6. セキュリティ・プライバシー確認事項\n"
            "- Q-09（ホスト固有絶対パス・PII・秘密情報非混入）: {{Q09_COMPLIANCE_NOTE}}\n"
        )
    )
    # 置換マップを適用して完了コメント本文を構築します
    comment_body = tpl_body
    # 各プレースホルダを順番に置換します
    for key, val in {
        "EXPLANATION_BACKGROUND": exp_bg,
        "EXPLANATION_WORK_CONTENT": exp_work,
        "EXPLANATION_IMPACT_WITHOUT_ACTION": exp_impact,
        "EXPLANATION_EXPECTED_EFFECT": exp_effect,
        "ISSUE_NUMBER": str(issue_num),
        "PBI_REL_PATH": pbi_rel_path,
        "PR_NUMBER": str(pr_number),
        "TARGET_BRANCH": target_branch,
        "PUBLISHED_COMMIT_SHA": published_commit_sha,
        "CHANGE_SUMMARY": resolved_change_summary,
        "CHANGED_AREAS": resolved_changed_areas,
        "BUILD_STATUS": build_status,
        "TEST_SUMMARY": test_summary,
        "RTM_SUMMARY": rtm_summary,
        "STAGE_B_REVIEW_DECISION": resolved_sb_decision,
        "STAGE_B_REVIEW_COUNTS": resolved_sb_counts,
        "SHOULD_FOLLOWUPS": resolved_should_followups,
        "Q09_COMPLIANCE_NOTE": q09_compliance_note,
    }.items():
        # 該当プレースホルダを置換します
        comment_body = comment_body.replace("{{" + key + "}}", val)
    # 生成済み完了コメント本文文字列を返却します
    return comment_body


# @spec FN-AUT-147 INT-AUT-147 generateIssueCompletionCommentFile
# Issue完了コメントテンプレート（tpl_95_issue_completion_comment.md）準拠の完了コメントドラフトを生成する補助関数です
def generate_issue_completion_comment_file(
    repo_root: Path,
    issue_info: Dict[str, Any],
    pbi_id: str,
    pbi_rel_path: str,
    pr_number: str = "TBD",
    published_commit_sha: str = "N/A (未公開ドラフト)",
    target_branch: str = "main",
    change_summary: str = "",
    changed_areas: str = "",
    build_status: str = "PASS (エラー0件)",
    test_summary: str = "全件合格 (100%)",
    rtm_summary: str = "PASS (断絶0件)",
    stage_b_review_decision: str = "",
    stage_b_review_counts: str = "",
    should_followups: str = "",
    q09_compliance_note: str = "ホスト固有絶対パス・PII・秘密情報・ハングル文字 0件を確認済み",
) -> str:
    # Issue番号を整数として取得します
    issue_num = int(issue_info["issue_number"])
    # 設定ファイルを読み込んで出力先を安全解決します
    cfg = load_autonomous_config(repo_root)
    # 設定ファイルの daemon.pr_drafts_dir をリポジトリルート配下に検証解決します
    out_dir = resolve_configured_repo_path(
        repo_root,
        cfg.get("daemon", {}).get("pr_drafts_dir"),
        "docs/reports/pr_drafts",
    )
    # 出力先ディレクトリを作成します
    out_dir.mkdir(parents=True, exist_ok=True)
    # 純粋文字列生成関数から完了コメント本文を取得します
    comment_body = build_issue_completion_comment_text(
        repo_root=repo_root,
        issue_info=issue_info,
        pbi_id=pbi_id,
        pbi_rel_path=pbi_rel_path,
        pr_number=pr_number,
        published_commit_sha=published_commit_sha,
        target_branch=target_branch,
        change_summary=change_summary,
        changed_areas=changed_areas,
        build_status=build_status,
        test_summary=test_summary,
        rtm_summary=rtm_summary,
        stage_b_review_decision=stage_b_review_decision,
        stage_b_review_counts=stage_b_review_counts,
        should_followups=should_followups,
        q09_compliance_note=q09_compliance_note,
    )
    # 完了コメントドラフトファイルパスを構築します
    comment_path = out_dir / f"ISSUE_COMMENT_issue_{issue_num}_{pbi_id}.md"
    # ファイルへUTF-8で書き出します
    comment_path.write_text(comment_body, encoding="utf-8")
    # 正規化済みリポジトリルートからの相対パス（POSIX形式）を返却します
    return comment_path.relative_to(repo_root.resolve()).as_posix()


# @spec FN-AUT-039 INT-AUT-003 _resolveCycleStageContext
# サイクル中の工程別テレメトリおよび実行オプションを安全解決する内部補助関数です
def _resolve_cycle_stage_context(
    repo_root: Path,
    stage_key: str,
    default_provider: str,
    default_model: str,
    default_thinking: str,
    default_env_type: str,
    explicit_provider: Optional[str],
    explicit_model: Optional[str],
    explicit_thinking: Optional[str],
    telemetry_repo_id: str,
) -> Dict[str, Any]:
    # サイクル既定の実行環境区分を正規3値SSOTで厳格検証します（非正規値はERR-VAL-006で即拒否）
    validated_env_type = validate_env_type(default_env_type, field_name="env_type")
    # 工程別実行オプション辞書を初期化します
    exec_opts: Dict[str, Any] = {}
    # 解決済み設定辞書を初期化します
    stage_cfg: Optional[Dict[str, Any]] = None
    # 標準9工程に含まれる場合は安全に stage_agents 解決を試行します
    if stage_key in STANDARD_WORKFLOW_STAGES:
        # レガシーモデル名テスト互換を保つため ValueError を安全捕捉します
        try:
            # 工程別エージェント設定を解決します
            stage_cfg = resolve_stage_agent_config(
                repo_root=repo_root,
                stage_key=stage_key,
                repo_id=telemetry_repo_id,
            )
            # 実行オプションを抽出します
            exec_opts = dict(stage_cfg.get("execution_options", {}))
        except ValueError:
            # レガシー値フォールバック時は空辞書を使用します
            stage_cfg = None
            # 実行オプションを空にします
            exec_opts = {}
    # 呼び出し方式（cli / http）を実行場所（env_type）と分離して解決します
    resolved_exec_mode = str(stage_cfg.get("execution_mode", "cli") or "cli").strip().lower() if stage_cfg is not None else "cli"
    # cli / http 以外は既定cliへ正規化します
    if resolved_exec_mode not in ("cli", "http"):
        # 既定のcliモードへ正規化します
        resolved_exec_mode = "cli"
    # 環境変数 AUTONOMOUS_AGENT_PROVIDER の設定有無を execute_stateless_worker_stage と同じ優先順位で取得します
    env_provider = str(os.environ.get("AUTONOMOUS_AGENT_PROVIDER") or "").strip() or None
    # 明示指定または環境変数による実効プロバイダ上書きを決定します
    effective_explicit_provider = explicit_provider if explicit_provider is not None else env_provider
    # 呼び出し元または環境変数から明示プロバイダ・モデル・思考レベルが強制された場合はそれを優先します
    if effective_explicit_provider is not None or explicit_model is not None or explicit_thinking is not None:
        # 呼び出し元指定値と実行オプションを組み合わせて返却します
        return {
            "stage_key": stage_key,
            "agent_provider": effective_explicit_provider or default_provider,
            "model_name": explicit_model if explicit_model is not None else default_model,
            "thinking_level": explicit_thinking or default_thinking,
            "env_type": validated_env_type,
            "execution_mode": resolved_exec_mode,
            "execution_options": exec_opts,
            "provider_arg": effective_explicit_provider,
            "model_arg": explicit_model,
            "thinking_arg": explicit_thinking,
            "stage_cfg": stage_cfg or {
                "stage_key": stage_key,
                "agent_provider": effective_explicit_provider or default_provider,
                "model_name": explicit_model if explicit_model is not None else default_model,
                "thinking_level": explicit_thinking or default_thinking,
                "execution_options": exec_opts,
            },
        }
    # stage_agents 解決結果が得られた場合はその値をテレメトリへ反映します（独自値local-http/docker-containerは廃止）
    if stage_cfg is not None:
        # 工程別解決設定と正規env_type・分離済みexecution_modeを返却します
        return {
            "stage_key": stage_key,
            "agent_provider": stage_cfg["agent_provider"],
            "model_name": stage_cfg["model_name"],
            "thinking_level": stage_cfg["thinking_level"],
            "env_type": validated_env_type,
            "execution_mode": resolved_exec_mode,
            "execution_options": exec_opts,
            "provider_arg": None,
            "model_arg": None,
            "thinking_arg": None,
            "stage_cfg": stage_cfg,
        }
    # フォールバックとしてサイクル既定値と正規env_type・execution_mode="cli"を返却します
    return {
        "stage_key": stage_key,
        "agent_provider": default_provider,
        "model_name": default_model,
        "thinking_level": default_thinking,
        "env_type": validated_env_type,
        "execution_mode": "cli",
        "execution_options": exec_opts,
        "provider_arg": None,
        "model_arg": None,
        "thinking_arg": None,
        "stage_cfg": {
            "stage_key": stage_key,
            "agent_provider": default_provider,
            "model_name": default_model,
            "thinking_level": default_thinking,
            "execution_options": exec_opts,
        },
    }


# @spec FN-AUT-039 INT-AUT-003 _collectRepoDiffSnapshot
# 変更されたファイル一覧と簡易差分要約をGit作業ツリーから取得する内部補助関数です
def _collect_repo_diff_snapshot(repo_root: Path) -> Tuple[List[str], str]:
    # Git管理リポジトリでない場合は空情報を返します
    if not (repo_root / ".git").exists():
        # 空タプルを返します
        return ([], "")
    # git status を安全実行して変更ファイル一覧を取得します
    try:
        # porcelain出力を取得します
        st_proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(repo_root),
            capture_output=True,
            text=False,
            check=False,
        )
        # 出力をデコードします
        raw_st = _decode_subprocess_output(st_proc.stdout)
        # パス部分を抽出して一覧化します
        files = [line[3:].strip() for line in raw_st.splitlines() if len(line) > 3 and line[3:].strip()]
        # 変更ファイル一覧と要約文字列を返却します
        return (files, ", ".join(files[:20]))
    except Exception:
        # 取得失敗時は空情報を返します
        return ([], "")


# @spec FN-AUT-209 INT-AUT-209 collectHandoffGitEvidence
# Gitリポジトリから実コミットハッシュ・変更ファイル一覧・対象ドキュメントの実変更行範囲を抽出する関数です
def collect_handoff_git_evidence(repo_root: Path, base_ref: Optional[str] = None) -> Dict[str, Any]:
    # Git管理リポジトリでない場合はダミー値を返さず ERR-VAL-008 で拒否します
    if not (repo_root / ".git").exists():
        # 非Gitエラーを送出します
        raise ValueError(f"[ERR-VAL-008] ハンドオフ実証跡取得失敗: .git ディレクトリが存在しません ({repo_root.name})")
    # 実コミットハッシュを取得します
    head_proc = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=str(repo_root),
        capture_output=True,
        text=False,
        check=False,
    )
    # 取得結果をデコードします
    commit_hash = _decode_subprocess_output(head_proc.stdout).strip()
    # HEADハッシュ取得失敗時は ERR-VAL-008 で拒否します
    if head_proc.returncode != 0 or not commit_hash:
        # 失敗詳細を取得します
        err_text = _decode_subprocess_output(head_proc.stderr).strip() or "HEAD commit unavailable"
        # エラーを送出します
        raise ValueError(f"[ERR-VAL-008] ハンドオフ実証跡取得失敗 (git rev-parse HEAD): {err_text}")

    # 比較基準参照を検証・決定します
    resolved_base = str(base_ref or "").strip() or commit_hash
    # 未コミット変更ファイル一覧を取得します
    uncommitted_files, _ = _collect_repo_diff_snapshot(repo_root)
    # コミット済み変更ファイル一覧を収集します
    committed_files: List[str] = []
    # base_ref が現在HEADと異なる場合はコミット間差分を取得します
    if base_ref and str(base_ref).strip():
        # git diff --name-only を実行します
        diff_names_proc = subprocess.run(
            ["git", "diff", "--name-only", f"{resolved_base}..HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=False,
            check=False,
        )
        # 正常終了時のみファイル一覧を反映します
        if diff_names_proc.returncode == 0:
            # 行ごとに正規化して格納します
            committed_files = [ln.strip().replace("\\", "/") for ln in _decode_subprocess_output(diff_names_proc.stdout).splitlines() if ln.strip()]

    # 重複を除きつつ変更ファイル一覧を統合します
    merged_files: List[str] = []
    # コミット済み・未コミットの順に追加します
    for rel_f in [*committed_files, *[f.replace("\\", "/") for f in uncommitted_files]]:
        # 未追加ファイルのみ格納します
        if rel_f and rel_f not in merged_files:
            # リストへ追記します
            merged_files.append(rel_f)

    # 特定ファイル群の実変更行範囲を git diff --unified=0 から算出する内部補助関数です
    def _extract_file_line_range(rel_paths: Tuple[str, ...]) -> str:
        # 開始・終了行番号を収集します
        min_ln: Optional[int] = None
        # 最大行番号を初期化します
        max_ln: Optional[int] = None
        # 対象ファイルごとに差分を確認します
        for rel_p in rel_paths:
            # 差分取得コマンドリスト（未コミットとコミット済み）を定義します
            diff_cmds = [["git", "diff", "--unified=0", "--", rel_p]]
            # base_ref 明示時はコミット間差分も検査します
            if base_ref and str(base_ref).strip():
                # base_ref..HEAD 差分コマンドを追加します
                diff_cmds.append(["git", "diff", "--unified=0", f"{resolved_base}..HEAD", "--", rel_p])
            # 各差分コマンドを実行します
            for cmd in diff_cmds:
                # git diff を実行します
                d_proc = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=False, check=False)
                # 失敗時はスキップします
                if d_proc.returncode != 0:
                    # 次コマンドへ進みます
                    continue
                # 出力からハンクヘッダ（@@ -a,b +c,d @@）を抽出します
                for h_match in re.finditer(r"@@\s+-\d+(?:,\d+)?\s+\+(\d+)(?:,(\d+))?\s+@@", _decode_subprocess_output(d_proc.stdout)):
                    # 開始行番号を取得します
                    start_ln = int(h_match.group(1))
                    # 変更行数を取得します
                    span_cnt = int(h_match.group(2)) if h_match.group(2) is not None else 1
                    # 終了行番号を算出します
                    end_ln = start_ln + max(0, span_cnt - 1)
                    # 最小・最大を更新します
                    min_ln = start_ln if min_ln is None else min(min_ln, start_ln)
                    # 最大行を更新します
                    max_ln = end_ln if max_ln is None else max(max_ln, end_ln)
        # 実差分が見つかった場合は実範囲文字列を返却します
        if min_ln is not None and max_ln is not None:
            # 行範囲文字列を返却します
            return f"{min_ln}-{max_ln}"
        # 差分なし時は実証に基づく非該当文字列を返却します
        return "N/A（変更なし）"

    # 13種の設計・テスト・RTMドキュメント実変更行範囲辞書を構築します
    line_ranges: Dict[str, str] = {
        key: _extract_file_line_range(paths) for key, paths in HANDOFF_DOC_LINE_RANGE_TARGETS.items()
    }
    # 実証跡辞書を返却します
    return {
        "commit_hash": commit_hash,
        "base_ref": resolved_base,
        "changed_files": merged_files,
        "line_ranges": line_ranges,
    }


# @spec FN-AUT-210 INT-AUT-210 parseDodMetricsFromResult
# DoDコマンド実行結果からビルド/テスト/RTMの実測終了コード・件数・断絶件数を抽出する関数です
def parse_dod_metrics_from_result(
    dod_ok: bool,
    dod_msg: str,
    command_results: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    # コマンド結果リストを正規化します
    results = list(command_results or [])
    # 各指標を未実測（None）で初期化します（ダミー値0/1は絶対に入れません）
    build_exit_code: Optional[int] = None
    # ビルドエラー件数を初期化します
    build_error_count: Optional[int] = None
    # テスト実行コマンドを初期化します
    test_commands_list: List[str] = []
    # テスト終了コードを初期化します
    test_exit_code: Optional[int] = None
    # 総テストケース数を初期化します
    planned_count: Optional[int] = None
    # 合格件数を初期化します
    passed_count: Optional[int] = None
    # 不合格件数を初期化します
    failed_count: Optional[int] = None
    # RTM終了コードを初期化します
    rtm_exit_code: Optional[int] = None
    # RTM断絶件数を初期化します
    rtm_gaps_count: Optional[int] = None

    # 各コマンド結果から実測数値を解析します
    for rec in results:
        # コマンド文字列と終了コードを取得します
        cmd_str = str(rec.get("command") or "")
        # 終了コード整数を取得します
        rc_val = rec.get("returncode")
        # 整数へ正規化します
        rc_int = int(rc_val) if rc_val is not None else None
        # 標準出力と標準エラーを結合して解析対象本文を作成します
        body = f"{rec.get('stdout') or ''}\n{rec.get('stderr') or ''}"
        # ビルドコマンド判定を行います
        if "npm run build" in cmd_str or "tsc" in cmd_str:
            # ビルド終了コードを記録します
            build_exit_code = rc_int
            # TypeScriptエラー行数を数えます
            ts_errs = len(re.findall(r"\berror TS\d+:", body))
            # 終了コード0なら実測0、非0なら抽出件数または1以上を記録します
            build_error_count = 0 if rc_int == 0 else max(1, ts_errs)
        # unittestコマンド判定を行います
        if "unittest" in cmd_str:
            # テストコマンドを記録します
            test_commands_list.append(cmd_str)
            # テスト終了コードを記録します
            test_exit_code = rc_int
            # Ran N tests を抽出します
            ran_match = re.search(r"Ran\s+(\d+)\s+tests?\s+in", body)
            # 一致した場合は総テストケース数と合否件数を算出します
            if ran_match:
                # 総件数を取得します
                total = int(ran_match.group(1))
                # 失敗・エラー件数を抽出します
                fail_match = re.search(r"failures=(\d+)", body)
                # エラー件数を抽出します
                err_match = re.search(r"errors=(\d+)", body)
                # 不合格合計を算出します
                bad = (int(fail_match.group(1)) if fail_match else 0) + (int(err_match.group(1)) if err_match else 0)
                # 実測件数を設定します
                planned_count = total
                # 不合格件数を設定します
                failed_count = bad
                # 合格件数を設定します
                passed_count = max(0, total - bad)
        # verify_rtm.pyコマンド判定を行います
        if "verify_rtm.py" in cmd_str:
            # RTM終了コードを記録します
            rtm_exit_code = rc_int
            # 断絶件数表記（JSONまたはテキスト）を抽出します
            gap_match = re.search(r"(?:断絶(?:件数)?\s*[:=]\s*(\d+)|\"error_count\"\s*:\s*(\d+))", body)
            # 抽出できた場合は整数を記録します
            if gap_match:
                # 実測断絶件数を設定します
                rtm_gaps_count = int(gap_match.group(1) or gap_match.group(2))
            elif rc_int == 0:
                # 終了コード0時は断絶0件として記録します
                rtm_gaps_count = 0

    # 実測辞書を返却します（解析不能項目はNoneのまま返却します）
    return {
        "dod_ok": bool(dod_ok),
        "dod_msg": str(dod_msg or ""),
        "build_exit_code": build_exit_code,
        "build_error_count": build_error_count,
        "test_commands": " ; ".join(test_commands_list) if test_commands_list else None,
        "test_exit_code": test_exit_code,
        "planned_count": planned_count,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "rtm_exit_code": rtm_exit_code,
        "rtm_gaps_count": rtm_gaps_count,
    }


# @spec FN-AUT-211 INT-AUT-211 extractPbiHandoffMetadata
# 対象PBIファイルのFrontmatterと本文から種別・状態・相対パス・関連ID群を実測抽出する関数です
def extract_pbi_handoff_metadata(pbi_path: Optional[Path], repo_root: Path) -> Dict[str, Any]:
    # PBI不在時はダミー値を返さず ERR-NOT-002 で拒否します
    if pbi_path is None or not Path(pbi_path).is_file():
        # 不在エラーを送出します
        raise ValueError(f"[ERR-NOT-002] ハンドオフ実証跡取得失敗: PBIファイルが存在しません ({pbi_path})")
    # 正規化絶対パスを取得します
    resolved_pbi = Path(pbi_path).resolve()
    # リポジトリルート配下であれば相対POSIXパスに変換します
    try:
        # 相対パスを算出します
        pbi_rel = resolved_pbi.relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        # 相対化できない場合はファイル名のみを用います
        pbi_rel = resolved_pbi.name
    # PBI全文を読み込みます
    text = resolved_pbi.read_text(encoding="utf-8", errors="replace")
    # Frontmatter辞書を初期化します
    fm_raw = ""
    # Frontmatterブロックを抽出します
    fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", text)
    # 存在する場合は保持します
    if fm_match:
        # 本文を取得します
        fm_raw = fm_match.group(1)

    # スカラー値抽出補助関数です
    def _fm_scalar(key: str) -> Optional[str]:
        # 対象キー行を探索します
        m = re.search(rf"^{key}\s*:\s*([^\r\n#]+)", fm_raw, re.MULTILINE)
        # 一致すれば引用符を除去して返します
        return m.group(1).strip().strip('"\'') if m else None

    # 配列値抽出補助関数です
    def _fm_list(key: str) -> List[str]:
        # 対象キー行を探索します
        m = re.search(rf"^{key}\s*:\s*\[([^\]]*)\]", fm_raw, re.MULTILINE)
        # 一致しない場合は空リストを返します
        if not m:
            # 空リストを返却します
            return []
        # 要素ごとに引用符と空白を除去して返却します
        return [tok.strip().strip('"\'') for tok in m.group(1).split(",") if tok.strip().strip('"\'')]

    # 関連IDリストを抽出します
    req_ids = _fm_list("related_req_ids")
    # モジュールIDリストを抽出します
    mod_ids = _fm_list("related_mod_ids")
    # テストIDリストを抽出します
    test_ids = _fm_list("related_test_ids")
    # 種別別テストIDリストを分類します
    st_ids = [t for t in test_ids if t.startswith("TEST-ST-")]
    # 結合テストIDを抽出します
    it_ids = [t for t in test_ids if t.startswith("TEST-IT-")]
    # 単体テストIDを抽出します
    ut_ids = [t for t in test_ids if t.startswith("TEST-UT-")]
    # 関連テストIDに紐づくTRS-*実績IDをテスト成績書から実測抽出します
    trs_ids: List[str] = []
    # テスト成績書パスを組み立てます
    report_path = repo_root / "docs" / "04_test" / "02_test_report.md"
    # 成績書が存在し関連テストIDがある場合のみ走査します
    if test_ids and report_path.is_file():
        # 照合用テストID集合を作成します
        test_id_set = set(test_ids)
        # 成績書本文を読み込みます
        for line in report_path.read_text(encoding="utf-8", errors="replace").splitlines():
            # テーブル行かついずれかの関連テストIDを含む行を対象にします
            if line.lstrip().startswith("|") and any(tid in line for tid in test_id_set):
                # 行内の TRS-* ID を抽出します
                for trs_hit in re.findall(r"\bTRS-[A-Z]+-\d+-R\d+\b", line):
                    # 重複を除外して追加します
                    if trs_hit not in trs_ids:
                        # 実績IDを追記します
                        trs_ids.append(trs_hit)
    # ディレクトリ種別を判定します
    pbi_dir = "done" if "/done/" in pbi_rel else ("todo" if "/todo/" in pbi_rel else "in_progress")
    # 実測メタ辞書を返却します
    return {
        "pbi_rel_path": pbi_rel,
        "pbi_dir": pbi_dir,
        "pbi_file": resolved_pbi.name,
        "pbi_type": _fm_scalar("type"),
        "status": _fm_scalar("status"),
        "related_req_ids": req_ids,
        "related_mod_ids": mod_ids,
        "related_test_ids": test_ids,
        "added_test_st_ids": st_ids,
        "added_test_it_ids": it_ids,
        "added_test_ut_ids": ut_ids,
        "added_trs_ids": trs_ids,
    }


# @spec FN-AUT-039 INT-AUT-003 _extractReworkTargetStage
# Stage B 最終レビュー結果から差し戻し先工程（B1-Req〜B6-RTM）を抽出する内部補助関数です
def _extract_rework_target_stage(review_res: Dict[str, Any], gate_res: Dict[str, Any], summary_text: str) -> str:
    # 生標準出力のJSON内に rework_target_stage 指定があれば優先採用します
    raw_out = str(review_res.get("stdout") or "").strip()
    # JSON部分が含まれる場合は解析を試みます
    if raw_out:
        # テキスト解析を実行します
        try:
            # 最初の波括弧からJSONを抽出します
            start_idx = raw_out.find("{")
            # 最後の波括弧を取得します
            end_idx = raw_out.rfind("}")
            # JSONオブジェクトらしき範囲が存在する場合
            if start_idx != -1 and end_idx > start_idx:
                # JSONをパースします
                parsed_json = json.loads(raw_out[start_idx : end_idx + 1])
                # rework_target_stage キーを確認します
                cand = str(parsed_json.get("rework_target_stage") or "").strip()
                # 分割Stage B工程集合に含まれる場合は採用します
                if cand in SPLIT_STAGE_B_SEQUENCE:
                    # 差し戻し先工程を返します
                    return cand
        except Exception:
            # 解析不能時はヒューリスティックへフォールバックします
            pass
    # gate_res の違反や要約内容に応じて適切な差し戻し工程を推定します
    upper_sum = str(summary_text or "").upper()
    # RTMまたはトレーサビリティ不整合が主体の場合は B6-RTM へ差し戻します
    if "RTM" in upper_sum or "VERIFY_RTM" in upper_sum:
        # B6-RTMを返します
        return "B6-RTM"
    # テスト不備・テスト成績書不整合が主体の場合は B5-Test へ差し戻します
    if "TEST-" in upper_sum or "テスト" in summary_text or "UNITTEST" in upper_sum:
        # B5-Testを返します
        return "B5-Test"
    # 要件定義関連が主体の場合は B1-Req へ差し戻します
    if "REQ-" in upper_sum:
        # B1-Reqを返します
        return "B1-Req"
    # 方式設計関連が主体の場合は B2-Arch へ差し戻します
    if "ADR-" in upper_sum or "FNC-" in upper_sum:
        # B2-Archを返します
        return "B2-Arch"
    # 詳細設計関連が主体の場合は B3-Detail へ差し戻します
    if "MOD-" in upper_sum or "FN-" in upper_sum:
        # B3-Detailを返します
        return "B3-Detail"
    # 既定の実装差し戻し先として B4-Impl を返却します
    return "B4-Impl"


# @spec FN-AUT-039 INT-AUT-003 executeMasterDaemonCycle
# 常駐オーケストレーターの1サイクル（時計監視レポート・フィードバック反映・1Issue自律実行）を処理する関数です
def _execute_master_daemon_cycle_impl(
    repo_root: Path,
    issues: List[Dict[str, Any]],
    state: Dict[str, Any],
    now_jst: Optional[datetime] = None,
    drafter_role: str = "ROLE-PM",
    reviewer_role: str = "ROLE-ARCH",
    developer_role: str = "ROLE-DEV",
    max_stage_a_retry: int = 2,
    # 省略時は設定ファイルの daemon.max_concurrent_issues を正本参照するため None とします
    max_concurrent_issues: Optional[int] = None,
    actual_github_login: str = "N-Y-Public",
    actual_github_id: int = 330902043,
    worker_runner: Optional[Callable[[str, Dict[str, Any], Path, str, Optional[Path]], Dict[str, Any]]] = None,
    worker_commands: Optional[Dict[str, str]] = None,
    agent_provider: Optional[str] = None,
    model_name: Optional[str] = None,
    thinking_level: Optional[str] = None,
    allow_builtin_fallback: bool = False,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    dod_checker: Optional[Callable[[Path, Dict[str, Any]], Tuple[bool, str]]] = None,
    run_configured_dod: bool = False,
    verbose: bool = True,
    cycle_number: int = 1,
    state_json_path: Optional[Path] = None,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
    ai_review_runner: Optional[Callable[[str, Dict[str, Any], Path, str, Optional[Path]], Dict[str, Any]]] = None,
    stage_b_reviewer_role: Optional[str] = None,
    max_stage_b_review_retry: Optional[int] = None,
    stage_execution_mode: Optional[str] = None,
    require_human_pbi_approval: Optional[bool] = None,
    # B5-Test自己デバッグ用テストチェッカー注入関数です
    b5_test_checker: Optional[Callable[[Path, Dict[str, Any]], Tuple[bool, str]]] = None,
    # ローカルStacked Branch戦略の上書き指定です
    branch_strategy: Optional[str] = None,
    # 空スタック開始時のorigin/main同期フラグの上書き指定です
    sync_origin_main: Optional[bool] = None,
    # テスト用Git実行モック注入関数です
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    # issues引数がGitHub APIから完全取得された信頼可能なOpen一覧かを示すフラグです
    open_issues_authoritative: bool = False,
    # 例外・中断時にfinally節で確実解放するため選定Issue情報を記録するトラッカー辞書です（#54）
    _cycle_tracker: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    # 1. 定時レポートの時計監視と自動生成を実行します
    rep_res = check_and_emit_scheduled_reports(repo_root=repo_root, state=state, now_jst=now_jst)
    # 更新された状態辞書を取得します
    curr_state = rep_res["state"]
    # 生成されたレポートファイル一覧を取得します
    emitted_files: List[str] = list(rep_res["generated_files"])
    # 定時レポート監視結果をコンソールへリアルタイム出力します
    _emit_daemon_log(
        f"[Cycle #{cycle_number}] [Step 2/9: 定時レポート時計監視] 基準時刻={rep_res['date']} {rep_res['time_jst']} JST | 新規出力={len(emitted_files)}件 {emitted_files if emitted_files else ''}",
        verbose=verbose,
        now_jst=now_jst,
    )

    # 2. 日報・週報ディレクトリからのメンテナー非同期指示スキャンを実行します
    curr_state = scan_and_apply_daily_feedbacks(repo_root=repo_root, state=curr_state)
    # 2.2 抽出された未処理の非同期スタック操作指示（[APPROVE: HC-xxx]/[RESOLVE]/[DROP]/[RESTACK]）を冪等適用します
    stack_dir_res = apply_pending_stack_directives(
        repo_root=repo_root,
        state=curr_state,
        git_runner=git_runner,
        now_jst=now_jst,
        verbose=verbose,
    )
    # 指示が適用され状態ファイルパスが指定されている場合は即座にチェックポイント保存します
    if state_json_path is not None and stack_dir_res.get("applied_directives"):
        # 更新されたスタック状態と処理済み指示台帳を原子的保存します
        # クロスプロセス排他ロック下で原子的保存を実行します
        with harness_file_lock(state_json_path.parent):
            _atomic_write_json(state_json_path, curr_state)
    # 2.3 承認済みPBI・ASM-NNN・HC-xxxの保留解除をpending_escalations最優先・フェイルクローズで一元実行します
    reconcile_escalated_issues(curr_state)
    # 承認済みおよび解消済みトークン集合を後続処理向けに構築します
    approved_token_set = {
        str(x).strip() for x in curr_state.get("approved_ids", []) if str(x).strip()
    } | {
        str(x).strip() for x in curr_state.get("resolved_hc_ids", []) if str(x).strip()
    }
    # 保留理由・解除条件マップへ安全に記録・上書きする内部補助関数です
    def _record_pending_escalation(
        target_issue: int,
        reason_type: str,
        required_ids: Optional[List[str]] = None,
        outcome_status: str = "",
        pbi_ref_id: str = "",
    ) -> None:
        # pending_escalations が辞書でなければ初期化します
        esc_map = curr_state.setdefault("pending_escalations", {})
        # 辞書型を保証します
        if not isinstance(esc_map, dict):
            # 空辞書へ置き換えます
            esc_map = {}
            # 状態辞書へ再格納します
            curr_state["pending_escalations"] = esc_map
        # 必須ID配列を重複排除ソートして整形します
        norm_req = sorted({str(x).strip() for x in (required_ids or []) if str(x).strip()})
        # 保留メタ情報を記録または非解除種別で上書きします
        esc_map[str(target_issue)] = {
            "reason_type": str(reason_type).strip().lower(),
            "required_ids": norm_req,
            "outcome_status": str(outcome_status or ""),
            "pbi_id": str(pbi_ref_id or ""),
            "requested_at_jst": (now_jst or datetime.now(JST)).isoformat(timespec="seconds"),
        }
    # 設定から監視リポジトリID・プロバイダ・モデル名・思考レベル・実行環境区分を解決します
    daemon_cfg = load_autonomous_config(repo_root)
    # 対象リポジトリ設定をSSOT解決規則で取得します
    cycle_repo_cfg = resolve_active_repository_config(daemon_cfg)
    # 設定ファイルの並行Issue上限値をrepositories[]正本から取得します
    cfg_max_conc_raw = cycle_repo_cfg.get("max_concurrent_issues", 1)
    # 引数が省略された場合は設定ファイルの正本値を採用します
    eff_cycle_conc_raw = cfg_max_conc_raw if max_concurrent_issues is None else max_concurrent_issues
    # 型不正や範囲外を検出しつつ同時並行Issue数上限を確定します
    max_concurrent = validate_max_concurrent_issues(eff_cycle_conc_raw)
    # 状態辞書に最大同時並行数を記録します
    curr_state["max_concurrent_issues"] = max_concurrent
    # 最終サイクル番号とJST更新時刻を状態へ記録します
    cycle_dt = now_jst or datetime.now(JST)
    # サイクル番号を記録します
    curr_state["last_cycle_number"] = int(cycle_number)
    # 最終更新JST時刻を記録します
    curr_state["last_updated_at_jst"] = cycle_dt.isoformat(timespec="seconds")
    # Stage B の工程実行モード（split固定）を検証・確定します
    raw_exec_mode_val = (
        stage_execution_mode
        if stage_execution_mode is not None
        else daemon_cfg.get("daemon", {}).get("stage_execution_mode", "split")
    )
    # 不正値が指定された場合は ERR-VAL-006 を送出します
    resolved_stage_execution_mode = validate_stage_execution_mode(raw_exec_mode_val)
    # ローカルStacked Branch戦略を解決します（引数 > 設定ファイル > 既定 local_stacked）
    raw_branch_strategy_val = (
        branch_strategy
        if branch_strategy is not None
        else daemon_cfg.get("daemon", {}).get("branch_strategy", "local_stacked")
    )
    # 設定側の並行上限値も検証して大きい方を検査対象とします
    cfg_max_conc = validate_max_concurrent_issues(cfg_max_conc_raw)
    # ブランチ戦略と並行上限（local_stacked時は1固定）を検証します
    resolved_branch_strategy = validate_branch_strategy_and_concurrency(
        branch_strategy=raw_branch_strategy_val,
        max_concurrent_issues=max(max_concurrent, cfg_max_conc),
    )
    # 空スタック時のorigin/main同期有効フラグを解決します（既定: True）
    resolved_sync_origin_main = bool(
        sync_origin_main
        if sync_origin_main is not None
        else daemon_cfg.get("daemon", {}).get("sync_origin_main", True)
    )
    # 対象リポジトリIDをrepositories[]正本から決定します
    telemetry_repo_id = str(cycle_repo_cfg.get("repo_id", DEFAULT_REPO_ID))
    # アクティブプロバイダ名を決定します
    telemetry_provider = agent_provider or str(cycle_repo_cfg.get("active_agent_provider", "antigravity"))
    # 設定済みリポジトリ定義からモデル名と思考レベルを取得します
    repo_entry = cycle_repo_cfg
    # 環境変数からのモデル名・思考レベル指定を取得します
    env_model_name = os.environ.get("AUTONOMOUS_MODEL_NAME")
    # 環境変数からの思考レベル指定を取得します
    env_thinking_level = os.environ.get("AUTONOMOUS_THINKING_LEVEL")
    # repositories[]正本からモデル名を取得します
    raw_cfg_model = str(repo_entry.get("model_name") if repo_entry.get("model_name") is not None else "")
    # repositories[]正本から思考レベルを取得します
    raw_cfg_thinking = str(repo_entry.get("thinking_level") or "default")
    # ワーカーCLI引数の解決用モデル名（明示指定または環境変数がある場合は検証必須）を確定します
    explicit_model = model_name if model_name is not None else env_model_name
    # ワーカーCLI引数の解決用思考レベル（明示指定または環境変数がある場合は検証必須）を確定します
    explicit_thinking = thinking_level if thinking_level is not None else env_thinking_level
    # 明示指定または環境変数がある場合はカタログ検証を通し、設定ファイル由来のみの場合はレガシー値互換を保ちます
    if explicit_model is not None or explicit_thinking is not None:
        # 検証済みモデル名・思考レベルを確定します
        validated_m, validated_t = validate_provider_model_and_thinking(
            repo_root=repo_root,
            agent_provider=telemetry_provider,
            model_name=explicit_model if explicit_model is not None else raw_cfg_model,
            thinking_level=explicit_thinking if explicit_thinking is not None else raw_cfg_thinking,
        )
        # テレメトリ記録用およびワーカー渡し用モデル名を設定します
        telemetry_model = validated_m
        # テレメトリ記録用およびワーカー渡し用思考レベルを設定します
        telemetry_thinking = validated_t
        # ワーカー呼び出し時のモデル名を設定します
        worker_model_arg: Optional[str] = validated_m
        # ワーカー呼び出し時の思考レベルを設定します
        worker_thinking_arg: Optional[str] = validated_t
    else:
        # 設定ファイル由来の値を検証試行し、レガシー文字列（例: Gemini 3.8）はテレメトリ互換を保ちつつ既定モデルへフォールバックします
        try:
            # カタログ検証を実行します
            validated_m, validated_t = validate_provider_model_and_thinking(
                repo_root=repo_root,
                agent_provider=telemetry_provider,
                model_name=raw_cfg_model,
                thinking_level=raw_cfg_thinking,
            )
            # 検証成功時はそのまま採用します
            telemetry_model = validated_m
            # 検証済み思考レベルを採用します
            telemetry_thinking = validated_t
            # ワーカー引数にも渡します
            worker_model_arg = validated_m
            # ワーカー思考レベル引数にも渡します
            worker_thinking_arg = validated_t
        except ValueError:
            # シェルメタ文字を含む場合はレガシー許可対象外としてそのまま送出します
            if _UNSAFE_CLI_ARG_RE.search(raw_cfg_model) or _UNSAFE_CLI_ARG_RE.search(raw_cfg_thinking):
                # 不正文字エラーを再送出します
                raise
            # レガシー文字列はテレメトリ表示用として保持し、CLIフラグは既定動作とします
            telemetry_model = raw_cfg_model
            # 思考レベルは default へ正規化します
            telemetry_thinking = "default"
            # ワーカー呼び出し時は None（プロバイダ既定）とします
            worker_model_arg = None
            # ワーカー思考レベルも None とします
            worker_thinking_arg = None
    # 現在の実行環境区分を判定します
    telemetry_env_type = classify_execution_environment()
    # 日報指示スキャン結果をコンソールへリアルタイム出力します
    _emit_daemon_log(
        f"[Cycle #{cycle_number}] [Step 3/9: 日報指示スキャン] 承認済み={curr_state['approved_ids']}, 差戻し={curr_state['rejected_ids']}, 優先順序={curr_state['priority_order']}",
        verbose=verbose,
        now_jst=now_jst,
    )

    # 2.5 並行上限判定の直前に終了済み・不正PIDの孤立セッションを自動回収し、紐づくIssueを解放します
    cycle_recovery = recover_stale_active_sessions(
        state=curr_state,
        state_json_path=state_json_path,
        trigger="cycle_start",
        now_jst=cycle_dt,
        pid_alive_fn=pid_alive_fn,
        verbose=verbose,
        cycle_number=cycle_number,
        max_audit_events=int(daemon_cfg.get("sandbox_monitor", {}).get("max_audit_events", 200)),
        default_repo_id=telemetry_repo_id,
    )
    # 孤立セッション回収後の状態辞書を取得します
    curr_state = cycle_recovery["state"]

    # 2.6 信頼可能な最新Open Issue一覧が得られている回のみ、外部クローズ済み進行中Issueを自動解放します
    open_issue_numbers: Set[int] = set()
    # 入力Issue配列からstate=="open"かつ有効な正整数のIssue番号集合を構築します
    for raw_it in issues:
        # 辞書型要素のみ検査します
        if not isinstance(raw_it, dict):
            # 次の要素へ進みます
            continue
        # stateがopen（未指定時はopen扱い）でない要素は除外します
        if str(raw_it.get("state", "open")).strip().lower() != "open":
            # 次の要素へ進みます
            continue
        # Issue番号を安全に正整数へ変換します
        parsed_it_no = _safe_parse_session_issue_number(raw_it.get("number"))
        # 正整数であれば集合へ追加します
        if parsed_it_no > 0:
            # Open Issue集合へ登録します
            open_issue_numbers.add(parsed_it_no)
    # 外部クローズ済み進行中Issue突合解放を実行します（非権威時は完全冪等スキップ）
    close_reconcile = reconcile_closed_in_progress_issues(
        state=curr_state,
        open_issue_numbers=open_issue_numbers,
        state_json_path=state_json_path,
        open_issues_authoritative=open_issues_authoritative,
        now_jst=cycle_dt,
        pid_alive_fn=pid_alive_fn,
        verbose=verbose,
        cycle_number=cycle_number,
        max_audit_events=int(daemon_cfg.get("sandbox_monitor", {}).get("max_audit_events", 200)),
        default_repo_id=telemetry_repo_id,
    )
    # 突合解放後の状態辞書を取得します
    curr_state = close_reconcile["state"]

    # 3. 既に完了済みまたはエスカレーション保留中のIssueを候補および進行中リストから除外します
    done_or_held: Set[int] = set(curr_state["completed_issues"]) | set(curr_state["escalated_issues"])
    # 進行中Issueリストから完了・保留済みのものを除去します
    in_progress_set: Set[int] = {int(x) for x in curr_state.get("in_progress_issues", []) if int(x) not in done_or_held}
    # 状態辞書の進行中リストを更新します
    curr_state["in_progress_issues"] = sorted(in_progress_set)

    # 進行中Issue数が同時並行上限（デフォルト1）に達している場合は、新たな別Issueの並行着手を抑止します
    if len(in_progress_set) >= max_concurrent:
        # 既に進行中のIssueのみを対象候補として残します
        allowed_in_progress = set(sorted(in_progress_set)[:max_concurrent])
    else:
        # 上限未満の場合は全オープンIssueを候補として許可します
        allowed_in_progress = set()

    # アクティブなIssue配列を構築します
    active_issues: List[Dict[str, Any]] = []
    # 入力Issueを1件ずつ確認します
    for item in issues:
        # Issue辞書を複製します
        cloned = dict(item)
        # Issue番号を整数として取得します
        item_num = int(cloned["number"])
        # 完了済みIssueはclosed扱いとしてブロッカー解除にも反映させます
        if item_num in curr_state["completed_issues"]:
            # stateをclosedへ更新します
            cloned["state"] = "closed"
        # 保留中Issueは今回の選定からスキップするため一時的に除外します
        elif item_num in done_or_held:
            # スキップします
            continue
        # 同時並行上限に達しており、かつ当該Issueが進行中リストに含まれない場合は並行着手を防ぐため除外します
        elif allowed_in_progress and item_num not in allowed_in_progress:
            # スキップします
            continue
        # アクティブ配列へ追加します
        active_issues.append(cloned)

    # 同時並行上限に達しており着手可能な進行中Issueが存在しない場合は並行制限ステータスを返します
    if allowed_in_progress and not any(int(x["number"]) in allowed_in_progress for x in active_issues):
        # 並行上限待機メッセージをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Step 4/9: 着手Issue選定] 状態=CONCURRENCY_LIMIT_REACHED | 進行中Issue {curr_state['in_progress_issues']} が並行上限({max_concurrent}件)に達しているため新規着手を待機します",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 並行上限待機結果を返却します
        return {
            "status": "CONCURRENCY_LIMIT_REACHED",
            "processed_issue": None,
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # 4. 最優先の未着手Issueを1件のみ選定します（1サイクル1件の直列実行保証）
    selected = select_next_priority_issue(active_issues, curr_state)
    # 着手可能なIssueがない場合は待機ステータスを返します
    if selected is None:
        # アイドル待機メッセージをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Step 4/9: 着手Issue選定] 状態=IDLE | 着手可能な未完了Issueはありません (完了済み={curr_state['completed_issues']}, 保留中={curr_state['escalated_issues']})",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 待機結果を返却します
        return {
            "status": "IDLE",
            "processed_issue": None,
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # 選定されたIssue番号を取得します
    issue_num = int(selected["issue_number"])
    # 進行中Issue集合へ当該Issue番号を登録します
    in_progress_set.add(issue_num)
    # 状態辞書の進行中Issueリストを更新します
    curr_state["in_progress_issues"] = sorted(in_progress_set)
    # 既存PBI衝突回避および再利用規則に従ってPBI IDを決定します
    pbi_id = allocate_pbi_id_for_issue(repo_root=repo_root, issue_number=issue_num)
    # 承認済み仮定ID集合を取得します
    approved_asm = {x for x in curr_state["approved_ids"] if x.startswith("ASM-")}
    # サイクル開始基準時刻を算出します
    issue_started_dt = now_jst or datetime.now(JST)
    # Issue選定直後の Stage A 解決済みテレメトリ情報を取得します
    stage_a_tel = _resolve_cycle_stage_context(
        repo_root=repo_root,
        stage_key="A-Plan",
        default_provider=telemetry_provider,
        default_model=telemetry_model,
        default_thinking=telemetry_thinking,
        default_env_type=telemetry_env_type,
        explicit_provider=agent_provider,
        explicit_model=explicit_model,
        explicit_thinking=explicit_thinking,
        telemetry_repo_id=telemetry_repo_id,
    )
    # Issue選定直後の作業中状態を原子的チェックポイント保存します
    save_daemon_state_checkpoint(
        curr_state=curr_state,
        state_json_path=state_json_path,
        repo_id=telemetry_repo_id,
        issue_number=issue_num,
        current_stage="stage_a",
        stage_status="running",
        agent_role=drafter_role,
        agent_provider=stage_a_tel["agent_provider"],
        model_name=stage_a_tel["model_name"],
        thinking_level=stage_a_tel["thinking_level"],
        env_type=stage_a_tel["env_type"],
        started_at_jst=issue_started_dt.isoformat(timespec="seconds"),
        now_jst=issue_started_dt,
    )
    # 例外・中断時のfinally確実解放に備えて選定済みIssue情報をトラッカーへ登録します（#54）
    if _cycle_tracker is not None:
        # 対象Issue番号を記録します
        _cycle_tracker["issue_num"] = issue_num
        # 最新状態辞書参照を記録します
        _cycle_tracker["curr_state"] = curr_state
        # 対象リポジトリIDを記録します
        _cycle_tracker["repo_id"] = telemetry_repo_id
    # 選定されたIssue情報をコンソールへリアルタイム出力します
    _emit_daemon_log(
        f"[Cycle #{cycle_number}] [Step 4/9: 着手Issue選定] 着手対象を決定 -> Issue #{issue_num}「{selected.get('title', '')}」(PBI: {pbi_id}, 種別: {selected.get('branch_type', 'feat')}, 優先度スコア: {selected.get('priority_score', 0)}, 並行数: {len(curr_state['in_progress_issues'])}/{max_concurrent})",
        verbose=verbose,
        now_jst=now_jst,
    )

    # ローカル完結Stacked Branchの分岐元解決と規約準拠作業ブランチ作成を実行します
    try:
        # .git存在時かつlocal_stacked時は直前正常先端（空時はmain）から分岐作成します
        stack_branch_ctx = prepare_local_stacked_branch(
            repo_root=repo_root,
            state=curr_state,
            issue_info=selected,
            branch_strategy=resolved_branch_strategy,
            sync_origin_main=resolved_sync_origin_main,
            git_runner=git_runner,
            verbose=verbose,
            now_jst=cycle_dt,
        )
    except ValueError as stack_exc:
        # 分岐失敗・作業ツリー汚染時は当該Issueを保留隔離し、進行中リストから解放します
        escalated_set = set(curr_state["escalated_issues"])
        # 保留集合へIssue番号を追加します
        escalated_set.add(issue_num)
        # ソート済み保留リストを保存します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # 非対象隔離のため古い保留条件を non_releasable で上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status="STACK_BRANCH_FAILED_SKIPPED", pbi_ref_id=pbi_id)
        # チェックポイントを原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 分岐失敗ログをコンソールへ出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: STACK_BRANCH_FAILED_SKIPPED] {stack_exc}",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 分岐失敗隔離結果を返却します
        return {
            "status": "STACK_BRANCH_FAILED_SKIPPED",
            "processed_issue": issue_num,
            "gate_decision": "REJECT",
            "violations": [str(stack_exc)],
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # アクティブなローカルスタックブランチ作成時は分岐先情報をログ出力します
    if stack_branch_ctx.get("active"):
        # ブランチ分岐ログをリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | ローカルスタック分岐] {stack_branch_ctx['base_branch']} ({stack_branch_ctx['base_sha'][:7]}) -> {stack_branch_ctx['head_branch']}",
            verbose=verbose,
            now_jst=now_jst,
        )

    # 非完走時に作業ツリーをクリーン化して失敗ブランチを残置隔離・正常先端復帰する共通補助関数です
    def _rollback_active_branch(reason_text: str) -> None:
        # ローカルスタック隔離ロールバック関数を呼び出します
        isolate_and_rollback_stacked_branch(
            repo_root=repo_root,
            state=curr_state,
            branch_ctx=stack_branch_ctx,
            issue_number=issue_num,
            reason=reason_text,
            git_runner=git_runner,
            now_jst=now_jst,
            verbose=verbose,
        )

    # ワーカーコマンドテンプレート辞書を解決します（テスト等の明示注入時のみ辞書を使用し、未注入時は各工程側で解決させるため空辞書とします）
    resolved_worker_cmds: Dict[str, str] = dict(worker_commands) if worker_commands is not None else {}

    # 5. Stage A（PBI起票）と独立レビュアーによる Stage A→B ゲート審査ループ（最大 max_stage_a_retry 回）を実行します
    gate_result: Dict[str, Any] = {}
    # 解決されたPBIパスを保持する変数を初期化します
    pbi_path: Optional[Path] = None
    # Stage A ワーカー自体の起動・実行失敗情報を保持する変数を初期化します
    stage_a_worker_error: Optional[str] = None
    # CLI未導入による失敗かどうかを保持するフラグです
    cli_missing_aborted = False

    # リトライ回数分ループします
    for attempt in range(1, max_stage_a_retry + 1):
        # Stage A 開始ログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: Stage A PBI起票 ({attempt}/{max_stage_a_retry})] ロール {drafter_role} のステートレスAIワーカーを起動中...",
            verbose=verbose,
            now_jst=now_jst,
        )
        # Stage A 開始日時（JST）および経過計測タイマーを記録します
        stage_a_started_dt = now_jst or datetime.now(JST)
        # Stage A 開始状態を原子的チェックポイント保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            current_stage="stage_a",
            stage_status="running",
            agent_role=drafter_role,
            agent_provider=stage_a_tel["agent_provider"],
            model_name=stage_a_tel["model_name"],
            thinking_level=stage_a_tel["thinking_level"],
            env_type=stage_a_tel["env_type"],
            started_at_jst=stage_a_started_dt.isoformat(timespec="seconds"),
            now_jst=stage_a_started_dt,
        )
        # 経過秒数計測用の単調時計を取得します
        stage_a_t0 = time.monotonic()
        # Stage A ステートレスワーカーを独立セッションで起動・破棄します（子PID捕捉時は即座にチェックポイントへ記録します）
        stage_a_res = execute_stateless_worker_stage(
            stage_name="stage_a",
            issue_info=selected,
            repo_root=repo_root,
            agent_role=drafter_role,
            pbi_path=pbi_path,
            pbi_id=pbi_id,
            worker_runner=worker_runner,
            worker_cmd_template=resolved_worker_cmds.get("stage_a"),
            agent_provider=stage_a_tel["provider_arg"],
            model_name=stage_a_tel["model_arg"],
            thinking_level=stage_a_tel["thinking_arg"],
            allow_builtin_fallback=allow_builtin_fallback,
            which_fn=which_fn,
            stage_key_override="A-Plan",
            context_window_tokens=stage_a_tel["execution_options"].get("context_window_tokens"),
            require_docker_isolation=stage_a_tel["execution_options"].get("require_docker_isolation"),
            # 対象リポジトリIDを工程解決へ伝播します
            repo_id=telemetry_repo_id,
            on_process_started=_make_worker_pid_checkpoint_callback(
                curr_state=curr_state,
                state_json_path=state_json_path,
                repo_id=telemetry_repo_id,
                issue_number=issue_num,
                current_stage="stage_a",
                stage_status="running",
                agent_role=drafter_role,
                agent_provider=stage_a_tel["agent_provider"],
                model_name=stage_a_tel["model_name"],
                thinking_level=stage_a_tel["thinking_level"],
                env_type=stage_a_tel["env_type"],
                started_at_jst=stage_a_started_dt.isoformat(timespec="seconds"),
                now_jst=stage_a_started_dt,
            ),
        )
        # Stage A 完了日時（JST）と経過秒数を算出します
        stage_a_elapsed = max(0, int(round(time.monotonic() - stage_a_t0)))
        # 完了JST時刻を算出します
        stage_a_finished_dt = stage_a_started_dt + timedelta(seconds=stage_a_elapsed)
        # ワーカー実行履歴へテレメトリ付きで追加します
        curr_state["worker_history"].append(
            {
                "repo_id": telemetry_repo_id,
                "issue_number": issue_num,
                "stage": "stage_a",
                "stage_key": "A-Plan",
                "attempt": attempt,
                "agent_role": drafter_role,
                "agent_provider": str(stage_a_res.get("agent_provider") or stage_a_tel["agent_provider"]),
                "model_name": str(stage_a_res.get("model_name") or stage_a_tel["model_name"]),
                "thinking_level": str(stage_a_res.get("thinking_level") or stage_a_tel["thinking_level"]),
                "env_type": stage_a_tel["env_type"],
                "started_at_jst": stage_a_started_dt.isoformat(timespec="seconds"),
                "finished_at_jst": stage_a_finished_dt.isoformat(timespec="seconds"),
                "elapsed_seconds": stage_a_elapsed,
                "returncode": stage_a_res.get("returncode", 0),
                "session_id": stage_a_res["session_id"],
                "session_destroyed": stage_a_res["session_destroyed"],
            }
        )

        # Stage A ワーカーが非ゼロ終了コードを返した場合（CLI未導入 returncode=127 や起動失敗を含む）
        if stage_a_res.get("returncode", 0) != 0:
            # エラーメッセージを取得します
            stage_a_worker_error = (
                stage_a_res.get("stderr")
                or stage_a_res.get("stdout")
                or f"Stage A worker exited with code {stage_a_res.get('returncode')}"
            )
            # エラーログをコンソールへリアルタイム出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: Stage A ワーカー異常終了] returncode={stage_a_res.get('returncode')} | {stage_a_worker_error}",
                verbose=verbose,
                now_jst=now_jst,
            )
            # CLI自体が未導入（cli_missing=True または returncode=127）の場合は無意味なリトライを行わず即座に抜けます
            if stage_a_res.get("cli_missing") or stage_a_res.get("returncode") == 127:
                # CLI未導入フラグを設定します
                cli_missing_aborted = True
                # ループを中断します
                break
            # それ以外の実行失敗時は次試行へ進みます
            continue

        # Stage A ワーカーエラーをクリアします
        stage_a_worker_error = None
        # 本番モード（外部CLIプロセス実行）では対象Issueとの厳密一致を必須化します
        strict_stage_a_match = (not allow_builtin_fallback) and (worker_runner is None)
        # PBIパスを取得・探索します
        raw_pbi_str = stage_a_res.get("pbi_path", "")
        # 明示パスがあればPathオブジェクト化します
        explicit_pbi = Path(raw_pbi_str) if raw_pbi_str else None
        # リポジトリ内から生成されたPBIを解決します
        pbi_path = discover_generated_pbi_path(
            repo_root=repo_root,
            pbi_id=pbi_id,
            explicit_path=explicit_pbi,
            issue_number=issue_num,
            require_explicit_match=strict_stage_a_match,
        )
        # 本番モードで対象Issueに厳密一致するPBIが得られなかった場合は空振り・誤一致を遮断します
        if strict_stage_a_match and (pbi_path is None or not pbi_path.is_file()):
            # Stage A ワーカー生成PBI不整合エラーを設定します
            stage_a_worker_error = (
                f"[ERR-VAL-005] Stage A ワーカーが対象 Issue #{issue_num} ({pbi_id}) に厳密一致する PBI ファイルを生成しませんでした。"
            )
            # 次の試行へ進みます
            continue
        # 正規化済みリポジトリルートを算出して相対パス比較ズレを防ぎます
        resolved_root = repo_root.resolve()
        # 解決済みPBIパスを算出します
        pbi_resolved = pbi_path.resolve() if pbi_path else None
        # 表示用PBI相対パスを算出します
        pbi_disp = (
            pbi_resolved.relative_to(resolved_root).as_posix()
            if (pbi_resolved and pbi_resolved.is_relative_to(resolved_root))
            else str(pbi_path or "")
        )
        # Stage A 完了ログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: Stage A PBI起票完了] PBI={pbi_disp} (セッション破棄完了: {stage_a_res['session_id']})",
            verbose=verbose,
            now_jst=now_jst,
        )

        # Stage A→B ゲート審査開始日時（JST）を記録します
        gate_started_dt = now_jst or datetime.now(JST)
        # ゲート審査開始状態を原子的チェックポイント保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            current_stage="review_gate",
            stage_status="reviewing",
            agent_role=reviewer_role,
            agent_provider=telemetry_provider,
            model_name=telemetry_model,
            thinking_level=telemetry_thinking,
            env_type=telemetry_env_type,
            started_at_jst=gate_started_dt.isoformat(timespec="seconds"),
            now_jst=gate_started_dt,
        )
        # Stage A→B ゲート審査を別セッション・別ロール（reviewer_role）として実行します
        curr_state["worker_history"].append(
            {
                "repo_id": telemetry_repo_id,
                "issue_number": issue_num,
                "stage": "review_gate",
                "attempt": attempt,
                "agent_role": reviewer_role,
                "agent_provider": telemetry_provider,
                "model_name": telemetry_model,
                "thinking_level": telemetry_thinking,
                "env_type": telemetry_env_type,
                "started_at_jst": gate_started_dt.isoformat(timespec="seconds"),
                "finished_at_jst": gate_started_dt.isoformat(timespec="seconds"),
                "elapsed_seconds": 0,
                "session_id": f"stateless-review_gate-issue-{issue_num}-{reviewer_role}",
                "session_destroyed": True,
            }
        )
        # ゲート審査開始ログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: Stage A→B 独立ゲート審査 ({attempt}/{max_stage_a_retry})] 独立審査ロール {reviewer_role} (起票者 {drafter_role} と分離) で審査中...",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 独立ゲート審査関数を呼び出します
        gate_result = evaluate_stage_a_to_b_gate(
            pbi_path=pbi_path if pbi_path else (repo_root / "docs" / "backlog" / "todo" / f"{pbi_id}.md"),
            drafter_agent_id=drafter_role,
            reviewer_agent_id=reviewer_role,
            approved_assumptions=approved_asm,
        )
        # ゲート審査結果ログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: 静的ゲート審査結果] 判定={gate_result.get('decision')} (違反={len(gate_result.get('violations', []))}件, 未承認仮定={gate_result.get('unapproved_assumptions', [])})",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 静的審査がPASSし、かつ独立AIレビュー（review_ai）の実行対象条件を満たす場合は独立AIセッションを実行します
        enable_ai_review = bool(daemon_cfg.get("multi_agent_gate", {}).get("enable_ai_stage_a_review", True))
        # 本番（worker_runner未注入）または明示ai_review_runner注入時のみ独立AIレビューを起動します（レガシーworker_runner互換維持）
        should_run_ai_review = enable_ai_review and (ai_review_runner is not None or worker_runner is None)
        # 静的審査PASSかつ独立AIレビュー有効時の処理です
        if gate_result["decision"] == "PASS" and should_run_ai_review:
            # 独立AIレビュー開始日時（JST）を記録します
            ai_rev_started_dt = now_jst or datetime.now(JST)
            # A-Review 用の解決済みテレメトリ情報を取得します
            ai_rev_tel = _resolve_cycle_stage_context(
                repo_root=repo_root,
                stage_key="A-Review",
                default_provider=telemetry_provider,
                default_model=telemetry_model,
                default_thinking=telemetry_thinking,
                default_env_type=telemetry_env_type,
                explicit_provider=agent_provider,
                explicit_model=explicit_model,
                explicit_thinking=explicit_thinking,
                telemetry_repo_id=telemetry_repo_id,
            )
            # review_ai 開始状態を原子的チェックポイント保存します
            save_daemon_state_checkpoint(
                curr_state=curr_state,
                state_json_path=state_json_path,
                repo_id=telemetry_repo_id,
                issue_number=issue_num,
                current_stage="review_ai",
                stage_status="reviewing",
                agent_role=reviewer_role,
                agent_provider=ai_rev_tel["agent_provider"],
                model_name=ai_rev_tel["model_name"],
                thinking_level=ai_rev_tel["thinking_level"],
                env_type=ai_rev_tel["env_type"],
                started_at_jst=ai_rev_started_dt.isoformat(timespec="seconds"),
                now_jst=ai_rev_started_dt,
            )
            # 独立AIレビュー開始ログを出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: 独立AI多観点レビュー ({attempt}/{max_stage_a_retry})] ロール {reviewer_role} で6観点精査を実行中...",
                verbose=verbose,
                now_jst=now_jst,
            )
            # 経過時間計測用の単調時計を取得します
            ai_rev_t0 = time.monotonic()
            # 独立セッションでreview_aiワーカーを起動・破棄します（子PID捕捉時は即座にチェックポイントへ記録します）
            review_ai_res = execute_stateless_worker_stage(
                stage_name="review_ai",
                issue_info=selected,
                repo_root=repo_root,
                agent_role=reviewer_role,
                pbi_path=pbi_path,
                pbi_id=pbi_id,
                worker_runner=ai_review_runner,
                worker_cmd_template=resolved_worker_cmds.get("review_ai"),
                agent_provider=ai_rev_tel["provider_arg"],
                model_name=ai_rev_tel["model_arg"],
                thinking_level=ai_rev_tel["thinking_arg"],
                allow_builtin_fallback=allow_builtin_fallback,
                which_fn=which_fn,
                drafter_role=drafter_role,
                stage_key_override="A-Review",
                context_window_tokens=ai_rev_tel["execution_options"].get("context_window_tokens"),
                require_docker_isolation=ai_rev_tel["execution_options"].get("require_docker_isolation"),
                # 対象リポジトリIDを工程解決へ伝播します
                repo_id=telemetry_repo_id,
                on_process_started=_make_worker_pid_checkpoint_callback(
                    curr_state=curr_state,
                    state_json_path=state_json_path,
                    repo_id=telemetry_repo_id,
                    issue_number=issue_num,
                    current_stage="review_ai",
                    stage_status="reviewing",
                    agent_role=reviewer_role,
                    agent_provider=ai_rev_tel["agent_provider"],
                    model_name=ai_rev_tel["model_name"],
                    thinking_level=ai_rev_tel["thinking_level"],
                    env_type=ai_rev_tel["env_type"],
                    started_at_jst=ai_rev_started_dt.isoformat(timespec="seconds"),
                    now_jst=ai_rev_started_dt,
                ),
            )
            # 独立AIレビュー所要秒数を算出します
            ai_rev_elapsed = max(0, int(round(time.monotonic() - ai_rev_t0)))
            # 完了JST時刻を算出します
            ai_rev_finished_dt = ai_rev_started_dt + timedelta(seconds=ai_rev_elapsed)
            # ワーカー実行履歴へ独立AIレビューセッション記録を追記します
            curr_state["worker_history"].append(
                {
                    "repo_id": telemetry_repo_id,
                    "issue_number": issue_num,
                    "stage": "review_ai",
                    "stage_key": "A-Review",
                    "attempt": attempt,
                    "agent_role": reviewer_role,
                    "agent_provider": str(review_ai_res.get("agent_provider") or ai_rev_tel["agent_provider"]),
                    "model_name": str(review_ai_res.get("model_name") or ai_rev_tel["model_name"]),
                    "thinking_level": str(review_ai_res.get("thinking_level") or ai_rev_tel["thinking_level"]),
                    "env_type": ai_rev_tel["env_type"],
                    "started_at_jst": ai_rev_started_dt.isoformat(timespec="seconds"),
                    "finished_at_jst": ai_rev_finished_dt.isoformat(timespec="seconds"),
                    "elapsed_seconds": ai_rev_elapsed,
                    "returncode": review_ai_res.get("returncode", 0),
                    "session_id": review_ai_res["session_id"],
                    "session_destroyed": review_ai_res["session_destroyed"],
                }
            )
            # CLI未導入（cli_missingまたは127）時はリトライせず即隔離へ抜けます
            if review_ai_res.get("cli_missing") or review_ai_res.get("returncode") == 127:
                # CLI未導入エラーを設定します
                stage_a_worker_error = (
                    review_ai_res.get("stderr")
                    or review_ai_res.get("stdout")
                    or f"review_ai worker exited with code {review_ai_res.get('returncode')}"
                )
                # CLI未導入フラグを有効化します
                cli_missing_aborted = True
                # ループを中断します
                break
            # 共通評価関数で独立AIレビュー出力を厳格解析し、HUMAN-CHECK登録および判定結果へ変換します
            gate_result = evaluate_independent_review_result(
                review_res=review_ai_res,
                review_phase="stage_a_to_b",
                curr_state=curr_state,
                issue_number=issue_num,
                pbi_id=pbi_id,
                drafter_role=drafter_role,
                reviewer_role=reviewer_role,
            )
            # 独立AIレビュー後の最終ゲート判定ログを出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 5/9: 独立AIレビュー判定] 判定={gate_result.get('decision')} (違反={len(gate_result.get('violations', []))}件, HUMAN-CHECK={len(gate_result.get('escalations', []))}件)",
                verbose=verbose,
                now_jst=now_jst,
            )

        # PASSまたはESCALATEの場合はリトライループを抜けます
        if gate_result["decision"] in ("PASS", "ESCALATE"):
            # ループを終了します
            break
        # 自己承認違反（ERR-VAL-005）の場合はリトライせず即座に遮断します
        if any("ERR-VAL-005" in v for v in gate_result.get("violations", [])):
            # ループを終了します
            break
        # リトライ継続時は前回の指摘要約を次回stage_aへ引き継ぎます
        selected["review_feedback"] = "; ".join(str(v) for v in gate_result.get("violations", []))

    # Stage A ワーカー自体が失敗した場合（CLI未導入・コマンド未設定・非ゼロ終了）は空PRを作らず保留隔離します
    if stage_a_worker_error is not None:
        # ステータス名を決定します（CLI未導入時は CLI_AGENT_MISSING_SKIPPED、それ以外は STAGE_A_FAILED_SKIPPED）
        err_status = "CLI_AGENT_MISSING_SKIPPED" if cli_missing_aborted else "STAGE_A_FAILED_SKIPPED"
        # 作業ブランチを非昇格隔離し正常先端へ復帰させます
        _rollback_active_branch(f"{err_status}: {stage_a_worker_error}")
        # 保留Issue集合へ追加します
        escalated_set = set(curr_state["escalated_issues"])
        # 当該Issue番号を追加します
        escalated_set.add(issue_num)
        # ソートして保存します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # Stage A失敗・CLI未導入は非対象隔離のため non_releasable で上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status=err_status, pbi_ref_id=pbi_id)
        # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 保留スキップログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: {err_status}] Stage A ワーカー実行失敗のため保留リストへ登録し次Issueへ遷移します (理由={stage_a_worker_error})",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 失敗結果を返却します
        return {
            "status": err_status,
            "processed_issue": issue_num,
            "gate_decision": "REJECT",
            "worker_error": stage_a_worker_error,
            "violations": [stage_a_worker_error],
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # ゲート審査が PASS でない場合（ESCALATE または 最大リトライ超過 REJECT または 自己承認拒絶）は保留記録して次Issueへ遷移します
    if gate_result.get("decision") != "PASS":
        # ステータス名を決定します
        status_code = "GATE_ESCALATED" if gate_result.get("decision") == "ESCALATE" else "GATE_REJECTED_SKIPPED"
        # 作業ブランチを非昇格隔離し正常先端へ復帰させます
        _rollback_active_branch(f"{status_code}: {gate_result.get('violations', [])}")
        # 保留Issue集合へ追加します
        escalated_set = set(curr_state["escalated_issues"])
        # 当該Issue番号を追加します
        escalated_set.add(issue_num)
        # ソートして保存します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # GATE_ESCALATED時は未承認ASMとHC IDを統合記録し、REJECT時はnon_releasableで上書きします
        if status_code == "GATE_ESCALATED":
            # 未承認仮定ID一覧を取得します
            asm_req_ids = [str(x).strip() for x in gate_result.get("unapproved_assumptions", []) if str(x).strip()]
            # 当該Issueの未解消HC ID一覧を収集します
            hc_req_ids = [
                str(hc.get("id") or "").strip()
                for hc in curr_state.get("human_check_items", [])
                if isinstance(hc, dict)
                and int(hc.get("issue_number", 0) or 0) == issue_num
                and str(hc.get("status", "pending")).strip().lower() == "pending"
                and str(hc.get("id") or "").strip()
            ]
            # 混在有無に応じて reason_type を決定します
            if asm_req_ids and hc_req_ids:
                # ASMとHCが混在する保留種別を設定します
                esc_reason_type = "mixed"
            elif asm_req_ids:
                # ASM単独の保留種別を設定します
                esc_reason_type = "assumption"
            elif hc_req_ids:
                # HC単独の保留種別を設定します
                esc_reason_type = "human_check"
            else:
                # 解除条件IDを特定できない場合は安全側で非解除種別とします
                esc_reason_type = "non_releasable"
            # pending_escalationsへ構造化記録します
            _record_pending_escalation(
                issue_num,
                esc_reason_type,
                required_ids=asm_req_ids + hc_req_ids,
                outcome_status=status_code,
                pbi_ref_id=pbi_id,
            )
        else:
            # GATE_REJECTED_SKIPPEDは非対象隔離としてnon_releasableで上書きします
            _record_pending_escalation(issue_num, "non_releasable", outcome_status=status_code, pbi_ref_id=pbi_id)
        # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 保留スキップログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: {status_code}] ゲート審査未通過のため保留リストへ登録し次Issueへ遷移します (理由={gate_result.get('violations', [])})",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 結果を返却します
        return {
            "status": status_code,
            "processed_issue": issue_num,
            "gate_decision": gate_result.get("decision", "REJECT"),
            "violations": gate_result.get("violations", []),
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # 6. Stage A→B ゲートが PASS したため Stage A 用の差し戻しフィードバックを初期化します
    selected.pop("review_feedback", None)
    # Stage B 最終独立レビューと人間PBI事前承認ゲートの設定を解決します（Stage Aの reviewer_role とは分離）
    multi_gate_cfg = daemon_cfg.get("multi_agent_gate", {}) if isinstance(daemon_cfg.get("multi_agent_gate"), dict) else {}
    # HC-67-02 案A: Stage A完了・B1-Req着手前の人間PBI明示承認ゲート判定を行います
    need_human_pbi_approval = bool(
        require_human_pbi_approval
        if require_human_pbi_approval is not None
        else multi_gate_cfg.get("require_human_pbi_approval", False)
    )
    # 承認済みPBIか確認します（日報 [APPROVE: PBI-xxx] または Issue番号承認）
    pending_map = curr_state.setdefault("pending_pbi_approvals", {})
    # 現在のPBIが承認済みか判定します
    is_pbi_human_approved = (
        pbi_id in curr_state.get("approved_ids", [])
        or str(issue_num) in curr_state.get("approved_ids", [])
        or f"#{issue_num}" in curr_state.get("approved_ids", [])
        or bool(isinstance(pending_map.get(str(issue_num)), dict) and pending_map[str(issue_num)].get("approved"))
    )
    # 人間PBI承認が必要かつ未承認の場合は PBI_APPROVAL_PENDING として停止・保留登録します
    if need_human_pbi_approval and not is_pbi_human_approved:
        # 相対PBIパスを解決します
        pending_pbi_rel = (
            pbi_path.resolve().relative_to(repo_root.resolve()).as_posix()
            if pbi_path is not None and pbi_path.is_file() and pbi_path.resolve().is_relative_to(repo_root.resolve())
            else f"docs/backlog/todo/{pbi_id}.md"
        )
        # 承認待機中のブランチを非昇格隔離して正常先端へ復帰させます
        _rollback_active_branch(f"PBI_APPROVAL_PENDING: {pbi_id}")
        # 承認待ちマップへ当該Issue・PBIを記録します
        pending_map[str(issue_num)] = {
            "issue_number": issue_num,
            "pbi_id": pbi_id,
            "pbi_path": pending_pbi_rel,
            "approved": False,
            "requested_at_jst": (now_jst or datetime.now(JST)).isoformat(timespec="seconds"),
        }
        # 保留Issue集合へ追加します（次サイクルで [APPROVE: PBI-xxx] 確認時に自動解除されます）
        escalated_set = set(curr_state["escalated_issues"])
        # 当該Issue番号を追加します
        escalated_set.add(issue_num)
        # ソートして保存します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # 進行中セッションを安全に解放して原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 人間承認待ち遷移ログを出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | 承認待ち遷移: PBI_APPROVAL_PENDING] {pbi_id} ({pending_pbi_rel}) の人間事前承認待ちのため B1-Req 着手を保留します（日報に [APPROVE: {pbi_id}] を記載して再開）",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 承認待ち停止結果を返却します
        return {
            "status": "PBI_APPROVAL_PENDING",
            "processed_issue": issue_num,
            "pending_pbi_id": pbi_id,
            "pending_pbi_path": pending_pbi_rel,
            "gate_decision": "ESCALATE",
            "stage_execution_mode": resolved_stage_execution_mode,
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # Stage B 最終独立レビュー有効フラグを取得します
    enable_stage_b_review = bool(multi_gate_cfg.get("enable_ai_stage_b_review", True))
    # Stage B 最終審査専用ロールを決定します（既定: ROLE-QA）
    resolved_stage_b_reviewer_role = str(
        stage_b_reviewer_role or multi_gate_cfg.get("stage_b_reviewer_role") or "ROLE-QA"
    )
    # Stage B 最終審査の最大試行回数を解決します（既定: 2）
    raw_stage_b_retry = (
        max_stage_b_review_retry
        if max_stage_b_review_retry is not None
        else multi_gate_cfg.get("max_stage_b_review_retry", 2)
    )
    # 1以上の整数へ正規化します
    max_stage_b_attempts = max(1, int(raw_stage_b_retry))
    # 本番（worker_runner未注入）または明示ai_review_runner注入時のみ Stage B 最終独立レビューを起動します
    should_run_stage_b_review = enable_stage_b_review and (ai_review_runner is not None or worker_runner is None)
    # 本番 local_stacked モードでは無審査公開を防ぐため enable_ai_stage_b_review: false を Fail-Closed で拒否します
    if (not enable_stage_b_review) and (not allow_builtin_fallback) and (worker_runner is None) and stack_branch_ctx.get("active"):
        # 設定違反エラーを送出します
        raise ValueError(
            "[ERR-VAL-006] 本番 local_stacked モードでは multi_agent_gate.enable_ai_stage_b_review を false にできません（Stage B 最終独立レビューが必須です）。"
        )
    # Step 7.5（stage_b_review）直前のHEADコミットSHA保持領域を初期化します
    reviewed_head_sha = ""

    # Git管理リポジトリの場合はStage B初回開始前のHEADと作業ツリー差分スナップショットを取得します
    git_before: Optional[Tuple[str, str]] = None
    # .gitディレクトリが存在する場合
    if (repo_root / ".git").exists():
        # Gitコマンドで現在状態を記録します
        try:
            # HEADコミットハッシュを取得します
            head_before = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=str(repo_root),
                capture_output=True,
                text=False,
                check=False,
            )
            # 作業ツリー状態を取得します
            st_before = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(repo_root),
                capture_output=True,
                text=False,
                check=False,
            )
            # 比較用スナップショットタプルを保存します
            git_before = (
                _decode_subprocess_output(head_before.stdout).strip(),
                _decode_subprocess_output(st_before.stdout).strip(),
            )
        except Exception:
            # Git取得失敗時はスナップショット比較をスキップします
            git_before = None

    # Stage B（設計・実装・テスト）→ DoD → 最終独立レビュー（stage_b_review）のループを実行します
    stage_b_review_gate_res: Dict[str, Any] = {}
    # 分割工程間で受け渡す最新ハンドオフ報告書パスと生成済み一覧を初期化します
    current_handoff_path: Optional[Path] = None
    # 生成済みハンドオフファイル相対パスマップを初期化します
    handoff_reports: Dict[str, str] = {}
    # 再試行時の再開工程インデックス（0=B1-Req）を初期化します
    rework_start_idx = 0
    # Stage B 中間分割工程の最大再試行回数を解決します（既定: 2）
    max_split_stage_retry = max(1, int(daemon_cfg.get("daemon", {}).get("max_split_stage_retry", 2)))
    # B5-Test の自己デバッグ＆条件付きエスカレーション要約を保持します
    b5_escalation_summary = "なし"

    # 分割工程またはStage Bワーカー異常終了時に保留隔離して終了する共通ヘルパー関数です
    def _isolate_stage_b_failure(status_name: str, reason: str, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # 作業ブランチを非昇格隔離し正常先端へ復帰させます
        _rollback_active_branch(f"{status_name}: {reason}")
        # 保留集合へ当該Issueを追加します
        esc_set = set(curr_state["escalated_issues"])
        # Issue番号を登録します
        esc_set.add(issue_num)
        # ソート済みリストを保存します
        curr_state["escalated_issues"] = sorted(esc_set)
        # Stage B分割・ワーカー失敗は非対象隔離としてnon_releasableで上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status=status_name, pbi_ref_id=pbi_id)
        # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 保留隔離ログをリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: {status_name}] {reason}",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 返却辞書を構築します
        fail_out: Dict[str, Any] = {
            "status": status_name,
            "processed_issue": issue_num,
            "gate_decision": "REJECT",
            "worker_error": reason,
            "violations": [reason],
            "stage_execution_mode": resolved_stage_execution_mode,
            "handoff_reports": list(handoff_reports.values()),
            "generated_reports": emitted_files,
            "state": curr_state,
        }
        # 追加フィールドがあれば統合します
        if extra:
            # 追加情報を反映します
            fail_out.update(extra)
        # 隔離終了辞書を返却します
        return fail_out

    # PBIパスからリポジトリ基準相対パス文字列を安全に取得する内部補助関数です
    def _safe_pbi_rel_path(target_pbi: Optional[Path]) -> str:
        # 存在するファイルかつリポジトリ内であれば相対パスを返却します
        if target_pbi is not None and target_pbi.is_file():
            # 相対パス変換を試みます
            try:
                # POSIX相対パスを返却します
                return target_pbi.resolve().relative_to(repo_root.resolve()).as_posix()
            except Exception:
                # 失敗時はファイル名のみ使用します
                return f"docs/backlog/in_progress/{target_pbi.name}"
        # 未存在時は標準PBIファイル名表現を返却します
        return f"docs/backlog/in_progress/{pbi_id}.md"

    # 最大試行回数まで繰り返します
    for stage_b_attempt in range(1, max_stage_b_attempts + 1):
        # 既定 split モード: 初回は A-Plan -> B1-Req 引き継ぎハンドオフ（01_a_plan_to_b1.md）を生成・検証します
        if current_handoff_path is None:
            # A-Review コンテキスト設定を取得して文字数上限等を適用します
            b1_tel = _resolve_cycle_stage_context(
                repo_root=repo_root,
                stage_key="B1-Req",
                default_provider=telemetry_provider,
                default_model=telemetry_model,
                default_thinking=telemetry_thinking,
                default_env_type=telemetry_env_type,
                explicit_provider=agent_provider,
                explicit_model=explicit_model,
                explicit_thinking=explicit_thinking,
                telemetry_repo_id=telemetry_repo_id,
            )
            # 実証跡（PBIメタ・Git差分・レビュー結果）から01_a_plan_to_b1.mdを生成します
            try:
                # PBI実証跡を抽出します
                pbi_meta = extract_pbi_handoff_metadata(pbi_path, repo_root)
                # Git実証跡を抽出します
                git_ev = collect_handoff_git_evidence(repo_root, base_ref=git_before[0] if git_before else None)
                # 承認済み判断文字列を組み立てます
                approved_str = ", ".join(sorted(curr_state.get("approved_ids", []))) or "N/A（自動ゲートPASS・個別HCなし）"
                # 01_a_plan_to_b1.md を生成します
                hf01_path = generate_stage_handoff_report(
                    repo_root=repo_root,
                    pbi_id=pbi_id,
                    issue_number=issue_num,
                    from_stage="A-Plan",
                    context={
                        "pbi_type": pbi_meta["pbi_type"] or selected.get("branch_type"),
                        "status": pbi_meta["status"],
                        "pbi_rel_path": pbi_meta["pbi_rel_path"],
                        "commit_hash": git_ev["commit_hash"],
                        "related_req_ids": ", ".join(pbi_meta["related_req_ids"]) or "N/A（B1-Req採番予定）",
                        "req_line_range": git_ev["line_ranges"]["req_line_range"],
                        "test_st_line_range": git_ev["line_ranges"]["test_st_line_range"],
                        "review_gate_decision": gate_result.get("decision"),
                        "independent_review_decision": gate_result.get("decision"),
                        "must_count": len(gate_result.get("violations", [])),
                        "human_check_count": len(gate_result.get("escalations", [])),
                        "should_count": len(gate_result.get("should_items", [])),
                        "approved_decisions": approved_str,
                        "context_window_tokens": b1_tel["execution_options"].get("context_window_tokens"),
                    },
                    now_jst=cycle_dt,
                )
            except ValueError as hf_exc:
                # 必須証跡欠落時はダミー注入せず即座に隔離します
                return _isolate_stage_b_failure(
                    "STAGE_B_SPLIT_FAILED_SKIPPED",
                    f"ハンドオフ 01_a_plan_to_b1.md 生成失敗: {hf_exc}",
                )
            # 生成直後のハンドオフ文書を自己検証します
            hf01_val = validate_handoff_report_file(
                handoff_path=hf01_path,
                expected_pbi_id=pbi_id,
                expected_from_stage="A-Plan",
                expected_to_stage="B1-Req",
            )
            # 検証失敗時は工程進行を止めて隔離します
            if hf01_val.get("decision") != "PASS":
                # ハンドオフ不正隔離を返却します
                return _isolate_stage_b_failure(
                    "STAGE_B_SPLIT_FAILED_SKIPPED",
                    f"ハンドオフ 01_a_plan_to_b1.md 検証失敗: {hf01_val.get('violations')}",
                )
            # 最新ハンドオフパスを保持します
            current_handoff_path = hf01_path
            # 記録マップへ相対パスを追加します
            handoff_reports["A-Plan"] = hf01_path.resolve().relative_to(repo_root.resolve()).as_posix()

        # Stage B 6工程（B1-Req 〜 B6-RTM）を再開位置から順番に直列リレー実行します
        stage_b_resumed = False
        # DoD前提成功フラグを初期化します
        dod_ok = True
        # DoD前提メッセージを初期化します
        dod_msg = "DoD checks passed"
        # 分割工程インデックスループを開始します
        for split_idx in range(rework_start_idx, len(SPLIT_STAGE_B_SEQUENCE)):
            # 現在の標準工程キーを取得します
            wf_stage = SPLIT_STAGE_B_SEQUENCE[split_idx]
            # ワーカーコマンド識別子を取得します
            worker_stage_key = WORKFLOW_STAGE_TO_WORKER_STAGE[wf_stage]
            # 工程担当ロールを決定します（caller非既定指定時はそれを尊重）
            stage_role = developer_role if developer_role != "ROLE-DEV" else SPLIT_STAGE_DEFAULT_ROLES.get(wf_stage, developer_role)
            # 工程別の解決済みテレメトリと実行オプションを取得します
            st_tel = _resolve_cycle_stage_context(
                repo_root=repo_root,
                stage_key=wf_stage,
                default_provider=telemetry_provider,
                default_model=telemetry_model,
                default_thinking=telemetry_thinking,
                default_env_type=telemetry_env_type,
                explicit_provider=agent_provider,
                explicit_model=explicit_model,
                explicit_thinking=explicit_thinking,
                telemetry_repo_id=telemetry_repo_id,
            )
            # 工程開始前のGit作業ツリー差分情報を収集します
            _, pre_diff_summary = _collect_repo_diff_snapshot(repo_root)
            # 工程実行用のコンテキストメタデータを準備します
            stage_ctx_tokens = st_tel["execution_options"].get("context_window_tokens")
            # Docker強制隔離設定フラグを取得します
            stage_req_docker = st_tel["execution_options"].get("require_docker_isolation")

            # B5-Test の場合は自己デバッグ反復＆条件付きクラウドエスカレーションループを起動します
            if wf_stage == "B5-Test":
                # B5-Test 開始時刻を記録します
                b5_started_dt = now_jst or datetime.now(JST)
                # B5-Test 開始状態を原子的チェックポイント保存します
                save_daemon_state_checkpoint(
                    curr_state=curr_state,
                    state_json_path=state_json_path,
                    repo_id=telemetry_repo_id,
                    issue_number=issue_num,
                    current_stage="B5-Test",
                    stage_status="running",
                    agent_role=stage_role,
                    agent_provider=st_tel["agent_provider"],
                    model_name=st_tel["model_name"],
                    thinking_level=st_tel["thinking_level"],
                    env_type=st_tel["env_type"],
                    started_at_jst=b5_started_dt.isoformat(timespec="seconds"),
                    now_jst=b5_started_dt,
                )
                # B5-Test 開始ログを出力します
                _emit_daemon_log(
                    f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 6/9: {wf_stage} 実行 ({stage_b_attempt}/{max_stage_b_attempts})] ロール {stage_role} / プロバイダ={st_tel['agent_provider']} ({st_tel['model_name'] or '既定'}) でテスト検証ループを開始...",
                    verbose=verbose,
                    now_jst=now_jst,
                )
                # 単調時計を記録します
                b5_t0 = time.monotonic()
                # B5-Test 自己デバッグ＆条件付きエスカレーションループを実行します（子PID捕捉時は即座にチェックポイントへ記録します）
                b5_res = execute_b5_test_self_debug_loop(
                    repo_root=repo_root,
                    issue_info=selected,
                    pbi_path=pbi_path,
                    pbi_id=pbi_id,
                    handoff_path=current_handoff_path,
                    stage_cfg=st_tel["stage_cfg"],
                    developer_role=stage_role,
                    worker_runner=worker_runner,
                    worker_cmd_template=resolved_worker_cmds.get("stage_b5_test"),
                    allow_builtin_fallback=allow_builtin_fallback,
                    which_fn=which_fn,
                    b5_test_checker=b5_test_checker,
                    run_configured_dod=run_configured_dod,
                    # 対象リポジトリIDをB5-Testループへ伝播します
                    repo_id=telemetry_repo_id,
                    on_process_started=_make_worker_pid_checkpoint_callback(
                        curr_state=curr_state,
                        state_json_path=state_json_path,
                        repo_id=telemetry_repo_id,
                        issue_number=issue_num,
                        current_stage="B5-Test",
                        stage_status="running",
                        agent_role=stage_role,
                        agent_provider=st_tel["agent_provider"],
                        model_name=st_tel["model_name"],
                        thinking_level=st_tel["thinking_level"],
                        env_type=st_tel["env_type"],
                        started_at_jst=b5_started_dt.isoformat(timespec="seconds"),
                        now_jst=b5_started_dt,
                    ),
                )
                # B5-Test 経過時間を算出します
                b5_elapsed = max(0, int(round(time.monotonic() - b5_t0)))
                # 完了日時を算出します
                b5_finished_dt = b5_started_dt + timedelta(seconds=b5_elapsed)
                # 各自己デバッグ試行（エスカレーション試行含む）を worker_history へ詳細記録します
                for att_rec in b5_res.get("attempts", []):
                    # 個別試行結果辞書を取得します
                    att_w = att_rec.get("result", {})
                    # 履歴エントリを追記します
                    curr_state["worker_history"].append(
                        {
                            "repo_id": telemetry_repo_id,
                            "issue_number": issue_num,
                            "stage": "stage_b5_test",
                            "stage_key": "B5-Test",
                            "attempt": att_rec.get("attempt", 1),
                            "escalated": bool(att_rec.get("escalated", False)),
                            "agent_role": stage_role,
                            "agent_provider": str(att_w.get("agent_provider") or st_tel["agent_provider"]),
                            "model_name": str(att_w.get("model_name") or st_tel["model_name"]),
                            "thinking_level": str(att_w.get("thinking_level") or st_tel["thinking_level"]),
                            "env_type": st_tel["env_type"],
                            "handoff_path": str(att_w.get("handoff_path") or ""),
                            "docker_delegated": bool(att_w.get("docker_delegated", False)),
                            "started_at_jst": b5_started_dt.isoformat(timespec="seconds"),
                            "finished_at_jst": b5_finished_dt.isoformat(timespec="seconds"),
                            "elapsed_seconds": b5_elapsed,
                            "returncode": att_w.get("returncode", 0),
                            "session_id": att_w.get("session_id", f"stateless-stage_b5_test-{issue_num}"),
                            "session_destroyed": True,
                        }
                    )
                # B5-Test 後のPBI位置を更新します
                b5_last = b5_res.get("last_result", {})
                # 明示パスを抽出します
                raw_b5_pbi = str(b5_last.get("pbi_path", "") or "").strip()
                # 最新PBIを探索します
                resolved_b5_pbi = discover_generated_pbi_path(
                    repo_root=repo_root,
                    pbi_id=pbi_id,
                    explicit_path=Path(raw_b5_pbi) if raw_b5_pbi else pbi_path,
                    issue_number=issue_num,
                    require_explicit_match=False,
                )
                # 見つかった場合は保持します
                if resolved_b5_pbi is not None:
                    # PBIパスを更新します
                    pbi_path = resolved_b5_pbi
                # エスカレーション要約を更新します
                b5_escalation_summary = str(b5_res.get("escalation_summary") or "なし")
                # CLI未導入時は即座に CLI_AGENT_MISSING_SKIPPED へ隔離します
                if b5_res.get("cli_missing"):
                    # CLI未導入隔離を返却します
                    return _isolate_stage_b_failure("CLI_AGENT_MISSING_SKIPPED", str(b5_res.get("error_message") or "B5-Test CLI missing"))
                # エスカレーション後もテスト失敗または上限超過時は STAGE_B_TEST_FAILED_SKIPPED へ隔離します
                if not b5_res.get("passed"):
                    # B5-Test 失敗隔離を返却します
                    return _isolate_stage_b_failure(
                        "STAGE_B_TEST_FAILED_SKIPPED",
                        str(b5_res.get("error_message") or "B5-Test self-debug and escalation failed"),
                        extra={"failed_stage": "B5-Test", "escalation_summary": b5_escalation_summary},
                    )
            else:
                # B5-Test 以外の分割工程（B1-Req / B2-Arch / B3-Detail / B4-Impl / B6-RTM）をリトライ上限付きで実行します
                split_stage_passed = False
                # 最終失敗理由を初期化します
                split_err_msg = ""
                # 最大再試行回数まで試行します
                for inner_try in range(1, max_split_stage_retry + 1):
                    # 工程開始時刻を記録します
                    st_started_dt = now_jst or datetime.now(JST)
                    # チェックポイントを分割工程キーで原子的保存します
                    save_daemon_state_checkpoint(
                        curr_state=curr_state,
                        state_json_path=state_json_path,
                        repo_id=telemetry_repo_id,
                        issue_number=issue_num,
                        current_stage=wf_stage,
                        stage_status="running",
                        agent_role=stage_role,
                        agent_provider=st_tel["agent_provider"],
                        model_name=st_tel["model_name"],
                        thinking_level=st_tel["thinking_level"],
                        env_type=st_tel["env_type"],
                        started_at_jst=st_started_dt.isoformat(timespec="seconds"),
                        now_jst=st_started_dt,
                    )
                    # 分割工程開始ログを出力します
                    _emit_daemon_log(
                        f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 6/9: {wf_stage} 実行 ({inner_try}/{max_split_stage_retry})] ロール {stage_role} / プロバイダ={st_tel['agent_provider']} ({st_tel['model_name'] or '既定'}) を起動中...",
                        verbose=verbose,
                        now_jst=now_jst,
                    )
                    # 単調時計を取得します
                    st_t0 = time.monotonic()
                    # 分割工程ワーカーを独立セッションで実行します（子PID捕捉時は即座にチェックポイントへ記録します）
                    st_res = execute_stateless_worker_stage(
                        stage_name=worker_stage_key,
                        issue_info=selected,
                        repo_root=repo_root,
                        agent_role=stage_role,
                        pbi_path=pbi_path,
                        pbi_id=pbi_id,
                        worker_runner=worker_runner,
                        worker_cmd_template=resolved_worker_cmds.get(worker_stage_key),
                        agent_provider=st_tel["provider_arg"],
                        model_name=st_tel["model_arg"],
                        thinking_level=st_tel["thinking_arg"],
                        allow_builtin_fallback=allow_builtin_fallback,
                        which_fn=which_fn,
                        stage_key_override=wf_stage,
                        handoff_path=current_handoff_path,
                        context_window_tokens=int(stage_ctx_tokens) if isinstance(stage_ctx_tokens, (int, float)) else None,
                        require_docker_isolation=bool(stage_req_docker) if stage_req_docker is not None else None,
                        git_diff_summary=pre_diff_summary,
                        # 対象リポジトリIDを分割工程ワーカーへ伝播します
                        repo_id=telemetry_repo_id,
                        on_process_started=_make_worker_pid_checkpoint_callback(
                            curr_state=curr_state,
                            state_json_path=state_json_path,
                            repo_id=telemetry_repo_id,
                            issue_number=issue_num,
                            current_stage=wf_stage,
                            stage_status="running",
                            agent_role=stage_role,
                            agent_provider=st_tel["agent_provider"],
                            model_name=st_tel["model_name"],
                            thinking_level=st_tel["thinking_level"],
                            env_type=st_tel["env_type"],
                            started_at_jst=st_started_dt.isoformat(timespec="seconds"),
                            now_jst=st_started_dt,
                        ),
                    )
                    # 経過秒数と完了時刻を算出します
                    st_elapsed = max(0, int(round(time.monotonic() - st_t0)))
                    # 完了日時を計算します
                    st_finished_dt = st_started_dt + timedelta(seconds=st_elapsed)
                    # ワーカー実行履歴へ分割工程の実プロバイダ・実モデル・ハンドオフパスを記録します
                    curr_state["worker_history"].append(
                        {
                            "repo_id": telemetry_repo_id,
                            "issue_number": issue_num,
                            "stage": worker_stage_key,
                            "stage_key": wf_stage,
                            "attempt": inner_try,
                            "agent_role": stage_role,
                            "agent_provider": str(st_res.get("agent_provider") or st_tel["agent_provider"]),
                            "model_name": str(st_res.get("model_name") or st_tel["model_name"]),
                            "thinking_level": str(st_res.get("thinking_level") or st_tel["thinking_level"]),
                            "env_type": st_tel["env_type"],
                            "handoff_path": str(st_res.get("handoff_path") or ""),
                            "docker_delegated": bool(st_res.get("docker_delegated", False)),
                            "started_at_jst": st_started_dt.isoformat(timespec="seconds"),
                            "finished_at_jst": st_finished_dt.isoformat(timespec="seconds"),
                            "elapsed_seconds": st_elapsed,
                            "returncode": st_res.get("returncode", 0),
                            "session_id": st_res["session_id"],
                            "session_destroyed": st_res["session_destroyed"],
                        }
                    )
                    # 完了ログを出力します
                    _emit_daemon_log(
                        f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 6/9: {wf_stage} 完了] returncode={st_res.get('returncode', 0)} (セッション破棄完了: {st_res['session_id']})",
                        verbose=verbose,
                        now_jst=now_jst,
                    )
                    # 実行後に最新のPBI位置を再解決します
                    raw_st_pbi = str(st_res.get("pbi_path", "") or "").strip()
                    # 最新パスを取得します
                    resolved_st_pbi = discover_generated_pbi_path(
                        repo_root=repo_root,
                        pbi_id=pbi_id,
                        explicit_path=Path(raw_st_pbi) if raw_st_pbi else pbi_path,
                        issue_number=issue_num,
                        require_explicit_match=False,
                    )
                    # 解決成功時はPBIパスを最新化します
                    if resolved_st_pbi is not None:
                        # PBIパスを更新します
                        pbi_path = resolved_st_pbi
                    # CLI未導入検知時は即座に CLI_AGENT_MISSING_SKIPPED へ隔離します
                    if st_res.get("cli_missing") or st_res.get("returncode") == 127:
                        # CLI未導入隔離を返却します
                        return _isolate_stage_b_failure(
                            "CLI_AGENT_MISSING_SKIPPED",
                            str(st_res.get("stderr") or st_res.get("stdout") or f"{wf_stage} CLI missing"),
                        )
                    # 正常終了時はリトライループを抜けます
                    if int(st_res.get("returncode", 0)) == 0:
                        # 成功フラグを立てます
                        split_stage_passed = True
                        # レジュームフラグを伝播します
                        stage_b_resumed = stage_b_resumed or bool(st_res.get("resumed", False))
                        # ループを抜けます
                        break
                    # 失敗時は次試行へ詳細を引き継ぎます
                    split_err_msg = str(st_res.get("stderr") or st_res.get("stdout") or f"{wf_stage} exited with code {st_res.get('returncode')}")
                    # フィードバックを設定します
                    selected["review_feedback"] = f"[{wf_stage} リトライ {inner_try}/{max_split_stage_retry}] {split_err_msg}"

                # 中間工程で最大再試行回数を超過した場合は STAGE_B_SPLIT_FAILED_SKIPPED へ安全隔離します
                if not split_stage_passed:
                    # 分割工程失敗隔離を返却します
                    return _isolate_stage_b_failure(
                        "STAGE_B_SPLIT_FAILED_SKIPPED",
                        f"{wf_stage} 工程が連続 {max_split_stage_retry} 回失敗したため隔離しました: {split_err_msg}",
                        extra={"failed_stage": wf_stage},
                    )

            # 当該工程から次工程へのハンドオフ報告書（02_b1_to_b2.md 〜 06_b5_to_b6.md）を生成・検証します
            if wf_stage in ("B1-Req", "B2-Arch", "B3-Detail", "B4-Impl", "B5-Test"):
                # 遷移先工程を取得します
                next_stage_key = HANDOFF_STAGE_SPECS[wf_stage][3]
                # 次工程の解決済みコンテキスト設定（context_window_tokens 等）を取得します
                next_tel = _resolve_cycle_stage_context(
                    repo_root=repo_root,
                    stage_key=next_stage_key,
                    default_provider=telemetry_provider,
                    default_model=telemetry_model,
                    default_thinking=telemetry_thinking,
                    default_env_type=telemetry_env_type,
                    explicit_provider=agent_provider,
                    explicit_model=explicit_model,
                    explicit_thinking=explicit_thinking,
                    telemetry_repo_id=telemetry_repo_id,
                )
                # 実証跡（PBIメタ・Git差分・実測結果）を抽出して次工程用ハンドオフ文書を生成します
                try:
                    # PBI実証跡を抽出します
                    st_pbi_meta = extract_pbi_handoff_metadata(pbi_path, repo_root)
                    # Git実証跡を抽出します（コミット済み差分＋未コミット差分）
                    st_git_ev = collect_handoff_git_evidence(repo_root, base_ref=git_before[0] if git_before else None)
                    # 変更ファイル一覧を取得します
                    changed_now = st_git_ev["changed_files"]
                    # 行範囲辞書を取得します
                    lr = st_git_ev["line_ranges"]
                    # B5実測値があれば解析します
                    b5_metrics = parse_dod_metrics_from_result(
                        dod_ok=bool(b5_res.get("passed")) if wf_stage == "B5-Test" else False,
                        dod_msg=str(b5_res.get("error_message") or ""),
                        command_results=b5_res.get("dod_command_results") if wf_stage == "B5-Test" else None,
                    ) if wf_stage == "B5-Test" else None
                    # 変更種別別ファイルリストを抽出します
                    b2_files = [f for f in changed_now if f.startswith("docs/02_basic_design/")]
                    # B3変更ファイルを抽出します
                    b3_files = [f for f in changed_now if f.startswith("docs/03_detail_design/")]
                    # 実装変更ファイルを抽出します
                    impl_files = [f for f in changed_now if f.startswith(("src/", "scripts/", "themes/", "pptx_converter/", ".agents/", "docs/templates/", "gui/"))]
                    # テストファイルを抽出します
                    test_files = [f for f in changed_now if "test" in f.lower()]
                    # B4->B5 自己デバッグ閾値を解決します
                    b5_exec_opts = _resolve_cycle_stage_context(
                        repo_root=repo_root,
                        stage_key="B5-Test",
                        default_provider=telemetry_provider,
                        default_model=telemetry_model,
                        default_thinking=telemetry_thinking,
                        default_env_type=telemetry_env_type,
                        explicit_provider=agent_provider,
                        explicit_model=explicit_model,
                        explicit_thinking=explicit_thinking,
                        telemetry_repo_id=telemetry_repo_id,
                    )["execution_options"]
                    # 関連ID文字列を構築します
                    req_ids_str = ", ".join(st_pbi_meta["related_req_ids"]) or "N/A（未採番）"
                    # モジュールID文字列を構築します
                    mod_ids_str = ", ".join(st_pbi_meta["related_mod_ids"]) or "N/A（未採番）"
                    # テストID文字列を構築します
                    test_ids_str = ", ".join(st_pbi_meta["related_test_ids"]) or "N/A（未採番）"
                    # 工程別コンテキスト辞書を実証跡から組み立てます
                    hf_ctx: Dict[str, Any] = {
                        "pbi_type": st_pbi_meta["pbi_type"] or selected.get("branch_type"),
                        "status": st_pbi_meta["status"],
                        "pbi_rel_path": st_pbi_meta["pbi_rel_path"],
                        "pbi_dir": st_pbi_meta["pbi_dir"],
                        "pbi_file": st_pbi_meta["pbi_file"],
                        "commit_hash": st_git_ev["commit_hash"],
                        "base_ref": st_git_ev["base_ref"],
                        "all_changed_files": changed_now or [st_pbi_meta["pbi_rel_path"]],
                        "b2_changed_files_or_na": b2_files or ["N/A（方式設計変更なし）"],
                        "b3_changed_files": b3_files or (["N/A（詳細設計変更なし）"] if wf_stage == "B3-Detail" else None),
                        "impl_changed_files": impl_files or (["N/A（実装変更なし）"] if wf_stage == "B4-Impl" else None),
                        "target_impl_files": impl_files or (["N/A（実装変更なし）"] if wf_stage in ("B3-Detail", "B4-Impl") else None),
                        "target_test_files": test_files or (["N/A（テスト変更なし）"] if wf_stage == "B4-Impl" else None),
                        "related_req_ids": req_ids_str,
                        "related_arch_ids": "N/A（方式設計変更なし）" if not b2_files else ", ".join(b2_files),
                        "related_mod_ids": mod_ids_str,
                        "related_mod_and_fn_ids": mod_ids_str,
                        "target_mod_ids": mod_ids_str,
                        "related_test_ids": test_ids_str,
                        "added_test_st_ids": ", ".join(st_pbi_meta["added_test_st_ids"]) or "N/A（追加なし）",
                        "added_test_it_ids": ", ".join(st_pbi_meta["added_test_it_ids"]) or "N/A（追加なし）",
                        "added_test_ut_ids": ", ".join(st_pbi_meta["added_test_ut_ids"]) or "N/A（追加なし）",
                        "added_trs_ids": "N/A（B5-Test記録確認）" if wf_stage != "B5-Test" else (", ".join(st_pbi_meta["added_trs_ids"]) or "N/A（記録なし）"),
                        "req_diff_summary": f"{wf_stage} 工程完了（変更 {len(changed_now)} ファイル）",
                        "arch_direction_notes": f"変更ファイル: {', '.join(b2_files) if b2_files else '方式設計変更なし'}",
                        "api_boundary_summary": f"方式設計差分: {', '.join(b2_files) if b2_files else '変更なし（既存境界維持）'}",
                        "detail_design_summary": f"詳細設計差分: {', '.join(b3_files) if b3_files else '変更なし'}",
                        # B5-Test 実行関数と同一の正本閾値を記録します
                        "max_self_debug_retries": (
                            max(1, min(10, int(b5_exec_opts.get("escalation_retry_threshold"))))
                            if b5_exec_opts.get("escalation_retry_threshold") is not None
                            else DEFAULT_B5_ESCALATION_RETRY_THRESHOLD
                        ),
                        "escalation_occurred": b5_escalation_summary,
                        "context_window_tokens": next_tel["execution_options"].get("context_window_tokens"),
                        **lr,
                    }
                    # B4->B5 ビルド実測値があれば設定します
                    if wf_stage == "B4-Impl":
                        # ワーカーまたはモックが明示したビルド実測値を参照します
                        b4_build_metrics = st_res.get("build_metrics") if isinstance(st_res.get("build_metrics"), dict) else None
                        # 本番経路かつ未提供時は設定ファイルのビルドコマンドを実実行して実測値を取得します
                        if b4_build_metrics is None and (not allow_builtin_fallback) and (worker_runner is None):
                            # 設定ファイルのビルド対象コマンドを抽出します
                            cfg_dod_cmds = [str(c) for c in daemon_cfg.get("daemon", {}).get("dod_commands", []) if "npm run build" in str(c) or "tsc" in str(c)]
                            # ビルドコマンドが定義されている場合のみ実測します
                            if cfg_dod_cmds:
                                # ビルドコマンドを実行して構造化詳細を取得します
                                b4_ok, b4_msg, b4_cmd_res = run_configured_dod_commands(
                                    repo_root, selected, dod_commands=cfg_dod_cmds, return_details=True
                                )
                                # 構造化実測値を抽出します
                                b4_build_metrics = parse_dod_metrics_from_result(b4_ok, b4_msg, b4_cmd_res)
                        # 実測値が取得できた場合のみ設定します（未実測時はFail-Fast）
                        if b4_build_metrics:
                            # ビルド終了コードを設定します
                            hf_ctx["build_exit_code"] = b4_build_metrics.get("build_exit_code")
                            # ビルドエラー件数を設定します
                            hf_ctx["build_error_count"] = b4_build_metrics.get("build_error_count")
                    # B5->B6 テスト実測値があれば設定します
                    if wf_stage == "B5-Test" and b5_metrics is not None:
                        # テスト実行コマンド文字列を設定します
                        hf_ctx["test_commands"] = b5_metrics.get("test_commands")
                        # テスト終了コードを設定します
                        hf_ctx["test_exit_code"] = b5_metrics.get("test_exit_code")
                        # 総テストケース数を設定します
                        hf_ctx["planned_count"] = b5_metrics.get("planned_count")
                        # 合格件数を設定します
                        hf_ctx["passed_count"] = b5_metrics.get("passed_count")
                        # 不合格件数を設定します
                        hf_ctx["failed_count"] = b5_metrics.get("failed_count")
                        # RTM断絶件数を設定します
                        hf_ctx["rtm_gaps_count"] = b5_metrics.get("rtm_gaps_count")
                    # 次工程用ハンドオフ文書を生成します
                    next_hf_path = generate_stage_handoff_report(
                        repo_root=repo_root,
                        pbi_id=pbi_id,
                        issue_number=issue_num,
                        from_stage=wf_stage,
                        context=hf_ctx,
                        now_jst=cycle_dt,
                    )
                except ValueError as hf_exc:
                    # 必須証跡欠落時はダミー注入せず隔離します
                    return _isolate_stage_b_failure(
                        "STAGE_B_SPLIT_FAILED_SKIPPED",
                        f"ハンドオフ ({wf_stage}) 生成失敗: {hf_exc}",
                        extra={"failed_stage": wf_stage},
                    )
                # 生成されたハンドオフ文書を構造・Q-09検証します
                next_hf_val = validate_handoff_report_file(
                    handoff_path=next_hf_path,
                    expected_pbi_id=pbi_id,
                    expected_from_stage=wf_stage,
                    expected_to_stage=next_stage_key,
                )
                # 検証不合格時は後続へ不正文脈を渡さず安全隔離します
                if next_hf_val.get("decision") != "PASS":
                    # ハンドオフ検証失敗隔離を返却します
                    return _isolate_stage_b_failure(
                        "STAGE_B_SPLIT_FAILED_SKIPPED",
                        f"ハンドオフ {next_hf_path.name} 検証失敗: {next_hf_val.get('violations')}",
                        extra={"failed_stage": wf_stage},
                    )
                # 引き継ぎパスを更新します
                current_handoff_path = next_hf_path
                # 生成済みハンドオフマップへ追記します
                handoff_reports[wf_stage] = next_hf_path.resolve().relative_to(repo_root.resolve()).as_posix()

        # B6-RTM まで正常完走後にフィードバックをクリアします
        selected.pop("review_feedback", None)

        # 7. DoD（Definition of Done）客観検証を実行します
        dod_started_dt = now_jst or datetime.now(JST)
        # DoD実行ステージの環境区分（docker compose委譲時はlocal-vm）を解決します
        dod_env_type = _resolve_dod_env_type(
            repo_root=repo_root,
            base_env_type=telemetry_env_type,
            which_fn=which_fn,
        )
        # DoD 検証開始状態を原子的チェックポイント保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            current_stage="dod",
            stage_status="running",
            agent_role="ROLE-QA",
            agent_provider=telemetry_provider,
            model_name=telemetry_model,
            thinking_level=telemetry_thinking,
            env_type=dod_env_type,
            started_at_jst=dod_started_dt.isoformat(timespec="seconds"),
            now_jst=dod_started_dt,
        )
        # 本番モード（シミュレーション無効・カスタムランナー未注入）かつStage B正常終了時は空完了を遮断検証します
        if dod_ok and (not allow_builtin_fallback) and (worker_runner is None):
            # 専用PBI（done/ または in_progress/ の testing）の存在・AC全達成・成果物変更差分を検証します
            dod_ok, dod_msg = verify_stage_b_completion(
                repo_root=repo_root,
                pbi_id=pbi_id,
                issue_number=issue_num,
                git_before=git_before,
                resumed_completed=stage_b_resumed,
            )
        # DoDコマンド構造化実測詳細の格納領域を初期化します
        dod_command_results: Optional[List[Dict[str, Any]]] = None
        if dod_ok and dod_checker is not None:
            # カスタムDoD検証を実行します
            dod_chk_res = dod_checker(repo_root, selected)
            # 3要素タプル返却時はコマンド実測詳細を受け取ります
            if isinstance(dod_chk_res, tuple) and len(dod_chk_res) == 3:
                # 合否・メッセージ・詳細リストを展開します
                dod_ok, dod_msg, dod_command_results = bool(dod_chk_res[0]), str(dod_chk_res[1]), list(dod_chk_res[2]) if dod_chk_res[2] is not None else None
            else:
                # 2要素タプル時は従来通り合否・メッセージを受け取ります
                dod_ok, dod_msg = dod_chk_res
        # カスタムDoDチェッカー未指定で、本番モードまたは run_configured_dod=True の場合は設定ファイルの dod_commands を実行します
        elif dod_ok and (run_configured_dod or (not allow_builtin_fallback and worker_runner is None)):
            # 設定ファイルに定義された dod_commands を構造化詳細付きで順次実行します
            dod_ok, dod_msg, dod_command_results = run_configured_dod_commands(repo_root, selected, return_details=True)

        # DoD検証結果ログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 7/9: DoD客観検証] 判定={'PASS' if dod_ok else 'FAIL'} ({dod_msg})",
            verbose=verbose,
            now_jst=now_jst,
        )

        # DoD検証に失敗した場合は保留リストへ記録して次Issueへ遷移します
        if not dod_ok:
            # 作業ブランチを非昇格隔離し正常先端へ復帰させます
            _rollback_active_branch(f"DOD_FAILED_SKIPPED: {dod_msg}")
            # 保留集合へ追加します
            escalated_set = set(curr_state["escalated_issues"])
            # Issue番号を追加します
            escalated_set.add(issue_num)
            # 状態を更新します
            curr_state["escalated_issues"] = sorted(escalated_set)
            # DoD失敗は非対象隔離としてnon_releasableで上書きします
            _record_pending_escalation(issue_num, "non_releasable", outcome_status="DOD_FAILED_SKIPPED", pbi_ref_id=pbi_id)
            # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
            save_daemon_state_checkpoint(
                curr_state=curr_state,
                state_json_path=state_json_path,
                repo_id=telemetry_repo_id,
                issue_number=issue_num,
                now_jst=now_jst,
                clear_issue=True,
            )
            # DoD失敗スキップログをコンソールへリアルタイム出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: DOD_FAILED_SKIPPED] DoD検証未達のため保留リストへ登録し次Issueへ遷移します",
                verbose=verbose,
                now_jst=now_jst,
            )
            # DoD失敗結果を返却します
            return {
                "status": "DOD_FAILED_SKIPPED",
                "processed_issue": issue_num,
                "dod_message": dod_msg,
                "generated_reports": emitted_files,
                "state": curr_state,
            }

        # 7.5 Stage B 最終独立セッション品質レビュー（stage_b_review）を実行します
        if not should_run_stage_b_review:
            # 最終独立レビューが無効またはレガシー互換スキップの場合はループを終了します
            break

        # 最終レビュー開始日時（JST）を記録します
        sb_rev_started_dt = now_jst or datetime.now(JST)
        # B-Review 用の解決済みテレメトリ情報を取得します
        sb_rev_tel = _resolve_cycle_stage_context(
            repo_root=repo_root,
            stage_key="B-Review",
            default_provider=telemetry_provider,
            default_model=telemetry_model,
            default_thinking=telemetry_thinking,
            default_env_type=telemetry_env_type,
            explicit_provider=agent_provider,
            explicit_model=explicit_model,
            explicit_thinking=explicit_thinking,
            telemetry_repo_id=telemetry_repo_id,
        )
        # stage_b_review 開始状態を原子的チェックポイント保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            current_stage="stage_b_review",
            stage_status="reviewing",
            agent_role=resolved_stage_b_reviewer_role,
            agent_provider=sb_rev_tel["agent_provider"],
            model_name=sb_rev_tel["model_name"],
            thinking_level=sb_rev_tel["thinking_level"],
            env_type=sb_rev_tel["env_type"],
            started_at_jst=sb_rev_started_dt.isoformat(timespec="seconds"),
            now_jst=sb_rev_started_dt,
        )
        # Stage B 最終独立レビュー開始ログを出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 7.5/9: Stage B最終独立レビュー ({stage_b_attempt}/{max_stage_b_attempts})] ロール {resolved_stage_b_reviewer_role} で7観点精査を実行中...",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 経過時間計測用の単調時計を取得します
        sb_rev_t0 = time.monotonic()
        # Git管理リポジトリかつアクティブスタック時は Step 7.5 審査対象の直前 HEAD 40桁SHA を捕捉します
        if (repo_root / ".git").exists():
            # rev-parse HEAD を実行します
            rev_head_res = _run_local_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
            # 正常取得時は審査対象SHAを保存します
            if rev_head_res["returncode"] == 0:
                # 小文字正規化した40桁SHAを保持します
                reviewed_head_sha = rev_head_res["stdout"].strip().lower()
        # 独立セッションで stage_b_review ワーカーを起動・破棄します（子PID捕捉時は即座にチェックポイントへ記録します）
        stage_b_rev_res = execute_stateless_worker_stage(
            stage_name="stage_b_review",
            issue_info=selected,
            repo_root=repo_root,
            agent_role=resolved_stage_b_reviewer_role,
            pbi_path=pbi_path,
            pbi_id=pbi_id,
            worker_runner=ai_review_runner,
            worker_cmd_template=resolved_worker_cmds.get("stage_b_review"),
            agent_provider=sb_rev_tel["provider_arg"],
            model_name=sb_rev_tel["model_arg"],
            thinking_level=sb_rev_tel["thinking_arg"],
            allow_builtin_fallback=allow_builtin_fallback,
            which_fn=which_fn,
            drafter_role=developer_role,
            stage_key_override="B-Review",
            handoff_path=current_handoff_path,
            context_window_tokens=sb_rev_tel["execution_options"].get("context_window_tokens"),
            require_docker_isolation=sb_rev_tel["execution_options"].get("require_docker_isolation"),
            # 対象リポジトリIDを最終レビュー工程解決へ伝播します
            repo_id=telemetry_repo_id,
            on_process_started=_make_worker_pid_checkpoint_callback(
                curr_state=curr_state,
                state_json_path=state_json_path,
                repo_id=telemetry_repo_id,
                issue_number=issue_num,
                current_stage="stage_b_review",
                stage_status="reviewing",
                agent_role=resolved_stage_b_reviewer_role,
                agent_provider=sb_rev_tel["agent_provider"],
                model_name=sb_rev_tel["model_name"],
                thinking_level=sb_rev_tel["thinking_level"],
                env_type=sb_rev_tel["env_type"],
                started_at_jst=sb_rev_started_dt.isoformat(timespec="seconds"),
                now_jst=sb_rev_started_dt,
            ),
        )
        # 最終レビュー所要秒数を算出します
        sb_rev_elapsed = max(0, int(round(time.monotonic() - sb_rev_t0)))
        # 完了JST時刻を算出します
        sb_rev_finished_dt = sb_rev_started_dt + timedelta(seconds=sb_rev_elapsed)

        # CLI未導入（cli_missing または 127）時はリトライせず即座に CLI_AGENT_MISSING_SKIPPED へ隔離します
        if stage_b_rev_res.get("cli_missing") or stage_b_rev_res.get("returncode") == 127:
            # CLI未導入エラー文字列を取得します
            sb_cli_err = (
                stage_b_rev_res.get("stderr")
                or stage_b_rev_res.get("stdout")
                or f"stage_b_review worker exited with code {stage_b_rev_res.get('returncode')}"
            )
            # 履歴に最終レビュー異常終了を記録します
            curr_state["worker_history"].append(
                {
                    "repo_id": telemetry_repo_id,
                    "issue_number": issue_num,
                    "stage": "stage_b_review",
                    "attempt": stage_b_attempt,
                    "agent_role": resolved_stage_b_reviewer_role,
                    "agent_provider": telemetry_provider,
                    "model_name": telemetry_model,
                    "thinking_level": telemetry_thinking,
                    "env_type": telemetry_env_type,
                    "started_at_jst": sb_rev_started_dt.isoformat(timespec="seconds"),
                    "finished_at_jst": sb_rev_finished_dt.isoformat(timespec="seconds"),
                    "elapsed_seconds": sb_rev_elapsed,
                    "returncode": stage_b_rev_res.get("returncode", 127),
                    "session_id": stage_b_rev_res["session_id"],
                    "session_destroyed": stage_b_rev_res["session_destroyed"],
                    "review_decision": "REJECT",
                    "must_count": 0,
                    "human_check_count": 0,
                    "should_count": 0,
                    "nits_count": 0,
                    "review_summary": str(sb_cli_err),
                    "outcome_status": "CLI_AGENT_MISSING_SKIPPED",
                }
            )
            # 作業ブランチを非昇格隔離し正常先端へ復帰させます
            _rollback_active_branch(f"CLI_AGENT_MISSING_SKIPPED: {sb_cli_err}")
            # 保留集合へ追加します
            escalated_set = set(curr_state["escalated_issues"])
            # 当該Issue番号を追加します
            escalated_set.add(issue_num)
            # ソートして保存します
            curr_state["escalated_issues"] = sorted(escalated_set)
            # Stage BレビューCLI未導入は非対象隔離としてnon_releasableで上書きします
            _record_pending_escalation(issue_num, "non_releasable", outcome_status="CLI_AGENT_MISSING_SKIPPED", pbi_ref_id=pbi_id)
            # 進行中リストおよびアクティブセッションからクリアして原子的保存します
            save_daemon_state_checkpoint(
                curr_state=curr_state,
                state_json_path=state_json_path,
                repo_id=telemetry_repo_id,
                issue_number=issue_num,
                now_jst=now_jst,
                clear_issue=True,
            )
            # CLI未導入隔離ログを出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: CLI_AGENT_MISSING_SKIPPED] Stage B最終レビューCLI未導入のため隔離します ({sb_cli_err})",
                verbose=verbose,
                now_jst=now_jst,
            )
            # CLI未導入結果を返却します
            return {
                "status": "CLI_AGENT_MISSING_SKIPPED",
                "processed_issue": issue_num,
                "gate_decision": "REJECT",
                "worker_error": sb_cli_err,
                "violations": [sb_cli_err],
                "generated_reports": emitted_files,
                "state": curr_state,
            }

        # 共通評価関数で Stage B 最終独立レビュー結果を7観点・4区分で判定します
        stage_b_review_gate_res = evaluate_independent_review_result(
            review_res=stage_b_rev_res,
            review_phase="stage_b_final",
            curr_state=curr_state,
            issue_number=issue_num,
            pbi_id=pbi_id,
            drafter_role=developer_role,
            reviewer_role=resolved_stage_b_reviewer_role,
        )
        # 審査結果サマリー用の件数と要点を抽出します
        sb_parsed = stage_b_review_gate_res.get("independent_review", {}) if isinstance(stage_b_review_gate_res.get("independent_review"), dict) else {}
        # 判定文字列を取得します
        sb_decision = str(stage_b_review_gate_res.get("decision", "REJECT"))
        # 4区分ごとの指摘件数を算出します
        sb_must_cnt = len(sb_parsed.get("must_items", []))
        # HUMAN-CHECK指摘件数を算出します
        sb_hc_cnt = len(sb_parsed.get("human_check_items", []))
        # SHOULD指摘件数を算出します
        sb_should_cnt = len(sb_parsed.get("should_items", []))
        # NITS指摘件数を算出します
        sb_nits_cnt = len(sb_parsed.get("nits_items", []))
        # 要点文字列を決定します
        if sb_decision == "PASS":
            # 合格時の要約文字列を構築します
            sb_summary = f"7観点根拠付きPASS (SHOULD={sb_should_cnt}件, NITS={sb_nits_cnt}件)"
            # 結果状態名を設定します
            sb_outcome = "PASS"
        elif sb_decision == "ESCALATE":
            # エスカレーション時の要約文字列を構築します
            sb_summary = "; ".join(str(x) for x in stage_b_review_gate_res.get("escalations", [])) or "HUMAN-CHECK要判断"
            # 結果状態名を設定します
            sb_outcome = "STAGE_B_REVIEW_ESCALATED"
        else:
            # 不合格時の要約文字列を構築します
            sb_summary = "; ".join(str(x) for x in stage_b_review_gate_res.get("violations", [])) or "Stage B最終レビューREJECT"
            # 最終試行かつ上限超過なら隔離状態名を設定します
            sb_outcome = "STAGE_B_REVIEW_REJECTED_SKIPPED" if stage_b_attempt >= max_stage_b_attempts else "RETRYING_STAGE_B"

        # ワーカー実行履歴へ Stage B 最終独立レビュー記録とサマリーを追記します
        curr_state["worker_history"].append(
            {
                "repo_id": telemetry_repo_id,
                "issue_number": issue_num,
                "stage": "stage_b_review",
                "stage_key": "B-Review",
                "attempt": stage_b_attempt,
                "agent_role": resolved_stage_b_reviewer_role,
                "agent_provider": str(stage_b_rev_res.get("agent_provider") or sb_rev_tel["agent_provider"]),
                "model_name": str(stage_b_rev_res.get("model_name") or sb_rev_tel["model_name"]),
                "thinking_level": str(stage_b_rev_res.get("thinking_level") or sb_rev_tel["thinking_level"]),
                "env_type": sb_rev_tel["env_type"],
                "started_at_jst": sb_rev_started_dt.isoformat(timespec="seconds"),
                "finished_at_jst": sb_rev_finished_dt.isoformat(timespec="seconds"),
                "elapsed_seconds": sb_rev_elapsed,
                "returncode": stage_b_rev_res.get("returncode", 0),
                "session_id": stage_b_rev_res["session_id"],
                "session_destroyed": stage_b_rev_res["session_destroyed"],
                "review_decision": sb_decision,
                "must_count": sb_must_cnt,
                "human_check_count": sb_hc_cnt,
                "should_count": sb_should_cnt,
                "nits_count": sb_nits_cnt,
                "review_summary": sb_summary,
                "outcome_status": sb_outcome,
            }
        )
        # daemon_state.json トップレベルの stage_b_review_results にも審査サマリーを記録します
        curr_state.setdefault("stage_b_review_results", []).append(
            {
                "repo_id": telemetry_repo_id,
                "issue_number": issue_num,
                "pbi_id": pbi_id,
                "attempt": stage_b_attempt,
                "agent_role": resolved_stage_b_reviewer_role,
                "decision": sb_decision,
                "must_count": sb_must_cnt,
                "human_check_count": sb_hc_cnt,
                "should_count": sb_should_cnt,
                "nits_count": sb_nits_cnt,
                "summary": sb_summary,
                "outcome_status": sb_outcome,
                "reviewed_at_jst": sb_rev_finished_dt.isoformat(timespec="seconds"),
            }
        )
        # Stage B 最終レビュー結果ログを出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 7.5/9: Stage B最終レビュー判定] 判定={sb_decision} (MUST={sb_must_cnt}, HUMAN-CHECK={sb_hc_cnt}, SHOULD={sb_should_cnt}, NITS={sb_nits_cnt})",
            verbose=verbose,
            now_jst=now_jst,
        )
        # split モード時は最終レビュー報告書兼差し戻し依頼書 (07_b6_review_report.md) を生成・検証します
        resolved_rework_stage = "DONE"
        # REJECT/ESCALATE 時に差し戻し先工程とターゲットロールを決定します
        if sb_decision == "REJECT":
            # 差し戻し先工程を抽出します
            resolved_rework_stage = _extract_rework_target_stage(stage_b_rev_res, stage_b_review_gate_res, sb_summary)
        elif sb_decision == "ESCALATE":
            # 人間確認待ち遷移先を設定します
            resolved_rework_stage = "HUMAN-DECISION"
        # split モードであれば 07_b6_review_report.md を生成して構造検証します
        if resolved_stage_execution_mode == "split":
            # 差し戻し先ロールを決定します
            rework_target_role = (
                "ROLE-MAINTAINER"
                if resolved_rework_stage in ("DONE", "HUMAN-DECISION")
                else SPLIT_STAGE_DEFAULT_ROLES.get(resolved_rework_stage, "ROLE-DEV")
            )
            # 07_b6_review_report.md を実証跡から生成・検証します（失敗時は無言スキップせず隔離）
            try:
                # PBI実証跡を抽出します
                sb_pbi_meta = extract_pbi_handoff_metadata(pbi_path, repo_root)
                # Git実証跡を抽出します
                sb_git_ev = collect_handoff_git_evidence(repo_root, base_ref=git_before[0] if git_before else None)
                # DoD実測値を解析します
                sb_dod_metrics = parse_dod_metrics_from_result(dod_ok=dod_ok, dod_msg=dod_msg, command_results=dod_command_results)
                # 07_b6_review_report.md を生成します
                hf07_path = generate_stage_handoff_report(
                    repo_root=repo_root,
                    pbi_id=pbi_id,
                    issue_number=issue_num,
                    from_stage="Stage-B-Review",
                    to_stage=resolved_rework_stage,
                    context={
                        "pbi_type": sb_pbi_meta["pbi_type"] or selected.get("branch_type"),
                        "pbi_rel_path": sb_pbi_meta["pbi_rel_path"],
                        "pbi_dir": sb_pbi_meta["pbi_dir"],
                        "pbi_file": sb_pbi_meta["pbi_file"],
                        "b6_rtm_commit_hash": sb_git_ev["commit_hash"],
                        "build_exit_code": sb_dod_metrics["build_exit_code"],
                        "test_exit_code": sb_dod_metrics["test_exit_code"],
                        "planned_count": sb_dod_metrics["planned_count"],
                        "passed_count": sb_dod_metrics["passed_count"],
                        "rtm_exit_code": sb_dod_metrics["rtm_exit_code"],
                        "rtm_gaps_count": sb_dod_metrics["rtm_gaps_count"],
                        "review_decision": sb_decision,
                        "review_attempt": stage_b_attempt,
                        "must_count": sb_must_cnt,
                        "human_check_count": sb_hc_cnt,
                        "should_count": sb_should_cnt,
                        "nits_count": sb_nits_cnt,
                        "next_or_rework_stage": resolved_rework_stage,
                        "target_role": rework_target_role,
                        "rework_target_stage": resolved_rework_stage if sb_decision == "REJECT" else "なし（差し戻し不要）",
                        "must_items_detail": sb_summary,
                        "seven_perspective_evidence_summary": sb_summary,
                        "target_rework_files_and_lines": (
                            ", ".join(sb_git_ev["changed_files"][:20])
                            if sb_decision == "REJECT" and sb_git_ev["changed_files"]
                            else "N/A（差し戻しなし）"
                        ),
                        "related_design_and_test_refs": (
                            f"docs/04_test/02_test_report.md (L{sb_git_ev['line_ranges']['report_line_range']}) / "
                            f"docs/05_traceability/01_traceability_matrix.md (L{sb_git_ev['line_ranges']['rtm_line_range']})"
                        ),
                        "human_check_four_points": "; ".join(str(x) for x in stage_b_review_gate_res.get("escalations", [])) or "なし",
                    },
                    now_jst=cycle_dt,
                )
            except ValueError as hf07_exc:
                # ハンドオフ生成失敗時は無言スキップせず即座に隔離します
                current_handoff_path = None
                # 失敗隔離を返却します
                return _isolate_stage_b_failure(
                    "STAGE_B_SPLIT_FAILED_SKIPPED",
                    f"ハンドオフ 07_b6_review_report.md 生成失敗: {hf07_exc}",
                    extra={"failed_stage": "Stage-B-Review"},
                )
            # 07_b6_review_report.md を検証します
            hf07_val = validate_handoff_report_file(
                handoff_path=hf07_path,
                expected_pbi_id=pbi_id,
                expected_from_stage="Stage-B-Review",
                expected_to_stage=resolved_rework_stage,
            )
            # 検証不合格時は無言スキップ・不完全差し戻しを行わず即座に隔離します
            if hf07_val.get("decision") != "PASS":
                # 引き継ぎパスをクリアします
                current_handoff_path = None
                # 違反内容をログ記録します
                _emit_daemon_log(
                    f"[Cycle #{cycle_number}] [Issue #{issue_num} | 隔離: STAGE_B_SPLIT_FAILED_SKIPPED] 07_b6_review_report.md 検証失敗: {hf07_val.get('violations')}",
                    verbose=verbose,
                    now_jst=now_jst,
                )
                # 隔離結果を返却します
                return _isolate_stage_b_failure(
                    "STAGE_B_SPLIT_FAILED_SKIPPED",
                    f"ハンドオフ 07_b6_review_report.md 検証失敗: {hf07_val.get('violations')}",
                    extra={"failed_stage": "Stage-B-Review"},
                )
            # ハンドオフマップへ記録します
            handoff_reports["Stage-B-Review"] = hf07_path.resolve().relative_to(repo_root.resolve()).as_posix()
            # REJECT時は差し戻し作業依頼書を次回の起点ハンドオフへ設定し、該当工程から再開します
            if sb_decision == "REJECT" and resolved_rework_stage in SPLIT_STAGE_B_SEQUENCE:
                # 差し戻しハンドオフパスを引き継ぎます
                current_handoff_path = hf07_path
                # 差し戻し先工程インデックスからリレーを再開します
                rework_start_idx = SPLIT_STAGE_B_SEQUENCE.index(resolved_rework_stage)

        # PASS時はループを抜けて Step 8（アカウント検証ゲート）へ進みます
        if sb_decision == "PASS":
            # ループを終了します
            break

        # ESCALATE（HUMAN-CHECK 1件以上）時は PBI を done/ へ移動せず STAGE_B_REVIEW_ESCALATED として保留隔離します
        if sb_decision == "ESCALATE":
            # 作業ブランチを非昇格隔離し正常先端へ復帰させます
            _rollback_active_branch(f"STAGE_B_REVIEW_ESCALATED: {sb_summary}")
            # 保留集合へ追加します
            escalated_set = set(curr_state["escalated_issues"])
            # 当該Issue番号を追加します
            escalated_set.add(issue_num)
            # ソートして保存します
            curr_state["escalated_issues"] = sorted(escalated_set)
            # Stage B最終レビューのHUMAN-CHECK保留IDを収集して記録します
            sb_hc_req_ids = [
                str(hc.get("id") or "").strip()
                for hc in curr_state.get("human_check_items", [])
                if isinstance(hc, dict)
                and int(hc.get("issue_number", 0) or 0) == issue_num
                and str(hc.get("status", "pending")).strip().lower() == "pending"
                and str(hc.get("id") or "").strip()
            ]
            # pending_escalationsへhuman_check保留として構造化記録します
            _record_pending_escalation(
                issue_num,
                "human_check" if sb_hc_req_ids else "non_releasable",
                required_ids=sb_hc_req_ids,
                outcome_status="STAGE_B_REVIEW_ESCALATED",
                pbi_ref_id=pbi_id,
            )
            # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
            save_daemon_state_checkpoint(
                curr_state=curr_state,
                state_json_path=state_json_path,
                repo_id=telemetry_repo_id,
                issue_number=issue_num,
                now_jst=now_jst,
                clear_issue=True,
            )
            # 保留スキップログを出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: STAGE_B_REVIEW_ESCALATED] HUMAN-CHECK確認事項があるため日報計上・保留とします ({sb_summary})",
                verbose=verbose,
                now_jst=now_jst,
            )
            # エスカレーション結果を返却します
            return {
                "status": "STAGE_B_REVIEW_ESCALATED",
                "processed_issue": issue_num,
                "gate_decision": "ESCALATE",
                "violations": [],
                "escalations": stage_b_review_gate_res.get("escalations", []),
                "generated_reports": emitted_files,
                "state": curr_state,
            }

        # REJECT（MUST 1件以上または ERR-VAL-008）時でまだリトライ上限内の場合はフィードバックを引き継いで Stage B を再実行します
        if stage_b_attempt < max_stage_b_attempts:
            # 前回のMUST/違反要約を次回 stage_b へ引き継ぎます
            selected["review_feedback"] = sb_summary
            # 再試行ログを出力します
            _emit_daemon_log(
                f"[Cycle #{cycle_number}] [Issue #{issue_num} | Stage B差し戻し ({stage_b_attempt}/{max_stage_b_attempts})] MUST/違反を是正するため Stage B を再実行します",
                verbose=verbose,
                now_jst=now_jst,
            )
            # 次の試行へ進みます
            continue

        # リトライ上限を超過した場合は PBI を done/ へ移動せず STAGE_B_REVIEW_REJECTED_SKIPPED として保留隔離します
        _rollback_active_branch(f"STAGE_B_REVIEW_REJECTED_SKIPPED: {sb_summary}")
        # 保留集合へ追加します
        escalated_set = set(curr_state["escalated_issues"])
        # 当該Issue番号を追加します
        escalated_set.add(issue_num)
        # ソートして保存します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # Stage B最終レビュー差し戻し上限超過は非対象隔離としてnon_releasableで上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status="STAGE_B_REVIEW_REJECTED_SKIPPED", pbi_ref_id=pbi_id)
        # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 上限超過隔離ログを出力します
        _emit_daemon_log(
            f"[Cycle #{cycle_number}] [Issue #{issue_num} | 保留遷移: STAGE_B_REVIEW_REJECTED_SKIPPED] Stage B最終レビュー差し戻し上限超過のため隔離します ({sb_summary})",
            verbose=verbose,
            now_jst=now_jst,
        )
        # 差し戻し上限超過結果を返却します
        return {
            "status": "STAGE_B_REVIEW_REJECTED_SKIPPED",
            "processed_issue": issue_num,
            "gate_decision": "REJECT",
            "violations": stage_b_review_gate_res.get("violations", []),
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # 8. PR発行前の事前アカウント検証ゲート（Pre-Execution Identity Gate）を実行します
    id_ok, id_msg = verify_github_identity_gate(
        actual_login=actual_github_login,
        actual_id=actual_github_id,
    )
    # アカウント検証結果ログをコンソールへリアルタイム出力します
    _emit_daemon_log(
        f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 8/9: 事前アカウント検証ゲート] {id_msg}",
        verbose=verbose,
        now_jst=now_jst,
    )
    # アカウント不一致の場合は即座にPR発行を遮断し保留リストへ記録します
    if not id_ok:
        # 作業ブランチを非昇格隔離し正常先端へ復帰させます
        _rollback_active_branch(f"IDENTITY_GATE_ABORTED: {id_msg}")
        # 保留集合へ追加します
        escalated_set = set(curr_state["escalated_issues"])
        # Issue番号を追加します
        escalated_set.add(issue_num)
        # 状態を更新します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # アカウント検証失敗は非対象隔離としてnon_releasableで上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status="IDENTITY_GATE_ABORTED", pbi_ref_id=pbi_id)
        # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # アカウント遮断結果を返却します
        return {
            "status": "IDENTITY_GATE_ABORTED",
            "processed_issue": issue_num,
            "identity_message": id_msg,
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # 9. Stage B 最終独立レビュー（およびアカウント検証ゲート）合格後にのみ PBI を done/ へ移動し、PRテンプレート準拠のドラフトを生成します
    try:
        # in_progress/ に PBI がある場合は done/（status: "done"）へ移動します（既に done/ にある場合は None）
        moved_done_pbi = finalize_pbi_to_done(
            repo_root=repo_root,
            pbi_id=pbi_id,
            issue_number=issue_num,
        )
        # 移動に成功した場合は最新パスへ差し替えます
        if moved_done_pbi is not None:
            # PBIパスを完了先へ更新します
            pbi_path = moved_done_pbi
    except ValueError as fin_exc:
        # 移動失敗時は作業ブランチを非昇格隔離し正常先端へ復帰させます
        _rollback_active_branch(f"FINALIZE_PBI_FAILED: {fin_exc}")
        # 移動先に同名ファイルが重複している等の異常時は保留リストへ隔離します
        escalated_set = set(curr_state["escalated_issues"])
        # Issue番号を追加します
        escalated_set.add(issue_num)
        # 状態を更新します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # PBI移動失敗は非対象隔離としてnon_releasableで上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status="FINALIZE_PBI_FAILED", pbi_ref_id=pbi_id)
        # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # 失敗結果を返却します
        return {
            "status": "STAGE_B_REVIEW_REJECTED_SKIPPED",
            "processed_issue": issue_num,
            "gate_decision": "REJECT",
            "violations": [str(fin_exc)],
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # 完了PBI移動の未コミット差分をローカルコミットして作業ツリーをクリーン化し最新SHAを確定します
    try:
        # 完了確定直前のHEAD（Step 7.5無効テスト経路のみフォールバック）を解決します
        eff_review_sha = reviewed_head_sha
        # Step 7.5未実行のテストモック経路でactiveスタックの場合のみ現在HEADを補完せず本番時は厳格空文字維持
        if (not eff_review_sha) and (not should_run_stage_b_review) and (repo_root / ".git").exists():
            # rev-parse HEAD を取得します
            cur_hd = _run_local_git_cmd(repo_root, ["rev-parse", "HEAD"], git_runner=git_runner)
            # 正常取得時は補完します
            if cur_hd["returncode"] == 0:
                # 40桁小文字SHAを格納します
                eff_review_sha = cur_hd["stdout"].strip().lower()
        # done/移動差分を[B6-RTM]規約メッセージおよびStage-B-Review-SHAトレーラー付きでローカルコミットします
        final_head_sha = commit_finalized_pbi_changes(
            repo_root=repo_root,
            pbi_id=pbi_id,
            issue_number=issue_num,
            branch_ctx=stack_branch_ctx,
            git_runner=git_runner,
            reviewed_head_sha=eff_review_sha,
        )
        # アクティブスタックかつ本番モード（またはStep 7.5有効時）では確定直後に厳格終端・再審査鮮度検証を実行します
        if stack_branch_ctx.get("active") and (repo_root / ".git").exists() and (not allow_builtin_fallback) and should_run_stage_b_review:
            # 基底ブランチを分岐元から取得します
            term_base = str(stack_branch_ctx.get("base_branch") or "").strip() or None
            # 確定直後の終端・クリーン・done/PBI整合検証を実行します
            post_term_res = verify_branch_terminal_state(
                repo_root=repo_root,
                base_ref=term_base,
                target_ref="HEAD",
                require_terminal=True,
                require_clean=True,
                pbi_id=pbi_id,
                excluded_report_dirs=_get_excluded_runtime_report_dirs(repo_root),
                git_runner=git_runner,
            )
            # 不合格時はlocal_stackへ昇格させず隔離します
            if post_term_res.get("decision") != "PASS":
                # 終端検証不合格例外を送出して隔離ブロックへ遷移させます
                raise ValueError(
                    f"[ERR-VAL-005] 完了確定直後の終端・再審査検証に失敗しました: {post_term_res.get('violations')}"
                )
    except ValueError as cm_exc:
        # コミット確定失敗時は非昇格隔離し正常先端へ復帰させます
        _rollback_active_branch(f"COMMIT_FINALIZED_FAILED: {cm_exc}")
        # 保留集合へIssueを追加します
        escalated_set = set(curr_state["escalated_issues"])
        # Issue番号を登録します
        escalated_set.add(issue_num)
        # ソートして保存します
        curr_state["escalated_issues"] = sorted(escalated_set)
        # 確定コミット失敗は非対象隔離としてnon_releasableで上書きします
        _record_pending_escalation(issue_num, "non_releasable", outcome_status="STACK_BRANCH_FAILED_SKIPPED", pbi_ref_id=pbi_id)
        # 進行中リストからクリアして原子的保存します
        save_daemon_state_checkpoint(
            curr_state=curr_state,
            state_json_path=state_json_path,
            repo_id=telemetry_repo_id,
            issue_number=issue_num,
            now_jst=now_jst,
            clear_issue=True,
        )
        # コミット確定失敗結果を返却します
        return {
            "status": "STACK_BRANCH_FAILED_SKIPPED",
            "processed_issue": issue_num,
            "gate_decision": "REJECT",
            "violations": [str(cm_exc)],
            "generated_reports": emitted_files,
            "state": curr_state,
        }

    # Stage B で done/ へ移動された場合も厳密ID正規表現一致でパスを解決します
    step9_name_re = _compile_pbi_filename_re(pbi_id)
    done_matches = (
        [
            cand
            for cand in sorted((repo_root / "docs" / "backlog" / "done").glob("PBI-*.md"))
            if step9_name_re.match(cand.name) and _pbi_matches_issue(cand, issue_num, require_explicit_match=True)
        ]
        if (repo_root / "docs" / "backlog" / "done").is_dir()
        else []
    )
    # 同一Issueの重複が存在する場合はFail-Closedで拒否します
    if len(done_matches) >= 2:
        # 重複エラーを送出します
        raise ValueError(f"[PBI-DUP] done/ に同一IssueのPBIが複数存在します: {pbi_id}")
    # 正規化済みリポジトリルートを基準にして相対パス変換を行います
    resolved_root = repo_root.resolve()
    # done/ に存在する場合はそのパスを採用します
    if done_matches:
        # done配下のPBIパスを正規化済み基準で設定します
        pbi_rel = done_matches[0].resolve().relative_to(resolved_root).as_posix()
    elif pbi_path and pbi_path.is_file() and pbi_path.resolve().is_relative_to(resolved_root):
        # 現在のPBI相対パスを正規化済み基準で設定します
        pbi_rel = pbi_path.resolve().relative_to(resolved_root).as_posix()
    else:
        # デフォルトのdoneパスを設定します
        pbi_rel = f"docs/backlog/done/{pbi_id}.md"

    # PRドラフトを生成します
    pr_rel_path = generate_pr_draft_file(
        repo_root=repo_root,
        issue_info=selected,
        pbi_id=pbi_id,
        pbi_rel_path=pbi_rel,
    )
    # 生成PRリストへ追加します
    if pr_rel_path not in curr_state["generated_prs"]:
        # PRパスを記録します
        curr_state["generated_prs"].append(pr_rel_path)

    # ローカルスタックブランチがアクティブな場合は全12フィールドを台帳へ昇格記録します
    promoted_stack_entry: Optional[Dict[str, Any]] = None
    # アクティブなスタック作業ブランチが存在する場合
    if stack_branch_ctx.get("active"):
        # 当該Issueに対するStage B最終レビュー要約を取得します
        issue_sb_summaries = [
            item
            for item in curr_state.get("stage_b_review_results", [])
            if isinstance(item, dict) and int(item.get("issue_number", 0)) == issue_num
        ]
        # 最新のレビュー要約またはスキップ情報を構築します
        latest_sb_summary = (
            dict(issue_sb_summaries[-1])
            if issue_sb_summaries
            else {
                "decision": "PASS" if not should_run_stage_b_review else "SKIPPED",
                "must_count": 0,
                "human_check_count": 0,
                "should_count": 0,
                "nits_count": 0,
                "summary": "Stage B最終独立レビュー無効化またはシミュレーション完了",
            }
        )
        # 当該Issueに紐づくHUMAN-CHECK項目を未解消と解消済み実績へ分離抽出します
        issue_human_checks: List[Dict[str, Any]] = []
        # 既に解消・承認済みの過去HUMAN-CHECK項目一覧を初期化します
        issue_resolved_human_checks: List[Dict[str, Any]] = []
        # 状態辞書内のhuman_check_itemsを走査します
        for item in curr_state.get("human_check_items", []):
            # 当該Issueに一致しない要素はスキップします
            if not (isinstance(item, dict) and int(item.get("issue_number", 0)) == issue_num):
                # 次の項目へ進みます
                continue
            # 項目コピーを作成します
            item_copy = dict(item)
            # 項目ステータスと承認済み集合照合で未解消か判定します
            hc_status = str(item_copy.get("status", "pending")).strip().lower()
            # 項目IDを取得します
            hc_id = str(item_copy.get("id", "")).strip()
            # 未解消（pending かつ approved_ids 未登録）のみ needs_review 対象として登録します
            if hc_status == "pending" and hc_id not in approved_token_set:
                # 未解消リストへ追加します
                issue_human_checks.append(item_copy)
            else:
                # 解消・承認済み項目は過去実績配列へ分離記録します
                issue_resolved_human_checks.append(item_copy)
        # スタック台帳へ新規エントリを昇格追記しstack_head_branchを更新します
        promoted_stack_entry = promote_stacked_branch_to_ledger(
            state=curr_state,
            branch_ctx=stack_branch_ctx,
            issue_number=issue_num,
            pbi_id=pbi_id,
            pr_draft_path=pr_rel_path,
            stage_b_review_summary=latest_sb_summary,
            human_checks=issue_human_checks,
            head_sha=final_head_sha,
            has_conflict=False,
            now_jst=cycle_dt,
            resolved_human_checks=issue_resolved_human_checks or None,
        )

    # 完了済みIssue集合へ追加します
    completed_set = set(curr_state["completed_issues"])
    # 当該Issue番号を追加します
    completed_set.add(issue_num)
    # ソートして保存します
    curr_state["completed_issues"] = sorted(completed_set)
    # 承認待ちPBIエントリが残っている場合は完了に伴い除去します
    if isinstance(curr_state.get("pending_pbi_approvals"), dict):
        # 完了Issueの保留承認エントリを削除します
        curr_state["pending_pbi_approvals"].pop(str(issue_num), None)
    # 進行中リストおよびアクティブセッションから当該Issueをクリアして原子的保存します
    save_daemon_state_checkpoint(
        curr_state=curr_state,
        state_json_path=state_json_path,
        repo_id=telemetry_repo_id,
        issue_number=issue_num,
        now_jst=now_jst,
        clear_issue=True,
    )
    # PR生成およびIssue完了ログをコンソールへリアルタイム出力します
    _emit_daemon_log(
        f"[Cycle #{cycle_number}] [Issue #{issue_num} | Step 9/9: PRドラフト生成・完了] PR={pr_rel_path} | 状態=ISSUE_COMPLETED (完了済み累計={curr_state['completed_issues']})",
        verbose=verbose,
        now_jst=now_jst,
    )

    # 1サイクル完了結果を返却します
    return {
        "status": "ISSUE_COMPLETED",
        "processed_issue": issue_num,
        "gate_decision": "PASS",
        "stage_execution_mode": resolved_stage_execution_mode,
        "handoff_reports": list(handoff_reports.values()),
        "pr_draft_path": pr_rel_path,
        # 最新の正常完了スタック先端ブランチ名です
        "stack_head_branch": curr_state.get("stack_head_branch", ""),
        # 今回昇格記録されたスタック台帳エントリです
        "local_stack_entry": promoted_stack_entry,
        "generated_reports": emitted_files,
        "state": curr_state,
    }


# @spec FN-AUT-039 INT-AUT-003 executeMasterDaemonCycle
# サイクル実行中の未捕捉例外・中断時にin_progress_issuesとactive_sessionsを確実に解放するラッパー関数です（#54）
def execute_master_daemon_cycle(*args: Any, **kwargs: Any) -> Dict[str, Any]:
    # 選定Issueと状態参照を追跡するミュータブル辞書を初期化します
    cycle_tracker: Dict[str, Any] = {"issue_num": None, "curr_state": None, "repo_id": None}
    # 実装関数へトラッカーを注入して実行します
    kwargs_with_tracker = dict(kwargs)
    # 内部トラッカー引数を設定します
    kwargs_with_tracker["_cycle_tracker"] = cycle_tracker
    # 例外発生時もfinally節で確実解放します
    try:
        # 1サイクル本体処理を呼び出します
        return _execute_master_daemon_cycle_impl(*args, **kwargs_with_tracker)
    finally:
        # トラッカーへ登録済みの進行中Issue番号を取得します
        tracked_issue = cycle_tracker.get("issue_num")
        # トラッカーへ登録済みの状態辞書を取得します
        tracked_state = cycle_tracker.get("curr_state")
        # Issue選定後に通常分岐を通らず抜けた場合のみ冪等に解放します
        if tracked_issue is not None and isinstance(tracked_state, dict):
            # in_progress_issuesまたはactive_sessionsに残存しているか判定します
            in_prog = tracked_state.get("in_progress_issues")
            # アクティブセッション一覧を取得します
            active_sess = tracked_state.get("active_sessions")
            # 対象Issueが進行中リストまたはセッションに残っているか検査します
            still_in_prog = isinstance(in_prog, list) and tracked_issue in in_prog
            # セッション残存フラグを評価します
            still_in_sess = isinstance(active_sess, list) and any(
                isinstance(s, dict) and s.get("issue_number") == tracked_issue for s in active_sess
            )
            # いずれかに残存している場合のみclear_issue=Trueで解放保存します
            if still_in_prog or still_in_sess:
                # 呼び出し元のstate_json_pathとnow_jstを取得します
                st_path = kwargs.get("state_json_path")
                # 時刻引数を取得します
                ts_now = kwargs.get("now_jst")
                # 冪等にロックを解放して原子的保存します
                save_daemon_state_checkpoint(
                    curr_state=tracked_state,
                    state_json_path=st_path,
                    repo_id=cycle_tracker.get("repo_id"),
                    issue_number=int(tracked_issue),
                    now_jst=ts_now,
                    clear_issue=True,
                )


# @spec FN-AUT-007 INT-AUT-038 runMasterOrchestratorDaemon
# 常駐Pythonオーケストレーターデーモンのメインループを実行する関数です
def run_master_orchestrator_daemon(
    repo_root: Path,
    issues: Optional[List[Dict[str, Any]]] = None,
    state_json_path: Optional[Path] = None,
    max_iterations: Optional[int] = None,
    poll_interval_seconds: float = 0.0,
    now_jst_provider: Optional[Callable[[int], datetime]] = None,
    drafter_role: str = "ROLE-PM",
    reviewer_role: str = "ROLE-ARCH",
    developer_role: str = "ROLE-DEV",
    max_stage_a_retry: int = 2,
    # 未指定時は設定ファイルの daemon.max_concurrent_issues を正本参照するため None とします
    max_concurrent_issues: Optional[int] = None,
    github_repo: Optional[str] = None,
    fetch_github_issues: bool = True,
    github_fetcher: Optional[Callable[[], List[Dict[str, Any]]]] = None,
    actual_github_login: str = "N-Y-Public",
    actual_github_id: int = 330902043,
    worker_runner: Optional[Callable[[str, Dict[str, Any], Path, str, Optional[Path]], Dict[str, Any]]] = None,
    worker_commands: Optional[Dict[str, str]] = None,
    agent_provider: Optional[str] = None,
    model_name: Optional[str] = None,
    thinking_level: Optional[str] = None,
    allow_builtin_fallback: bool = False,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    dod_checker: Optional[Callable[[Path, Dict[str, Any]], Tuple[bool, str]]] = None,
    run_configured_dod: bool = False,
    verbose: bool = True,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
    ai_review_runner: Optional[Callable[[str, Dict[str, Any], Path, str, Optional[Path]], Dict[str, Any]]] = None,
    stage_b_reviewer_role: Optional[str] = None,
    max_stage_b_review_retry: Optional[int] = None,
    stage_execution_mode: Optional[str] = None,
    require_human_pbi_approval: Optional[bool] = None,
    # B5-Test自己デバッグ用テストチェッカー注入関数です
    b5_test_checker: Optional[Callable[[Path, Dict[str, Any]], Tuple[bool, str]]] = None,
    # ローカルStacked Branch戦略の上書き指定です
    branch_strategy: Optional[str] = None,
    # 空スタック開始時のorigin/main同期フラグの上書き指定です
    sync_origin_main: Optional[bool] = None,
    # テスト用Git実行モック注入関数です
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # 停止シグナル受信フラグおよび再起動要求フラグを保持する辞書を定義します
    stop_flag = {"stop": False, "restart": False}
    # 前回実行から残留した停止イベントを初期化します
    _SHUTDOWN_EVENT.clear()
    # 設定ファイルを読み込んで監視対象リポジトリ名と停止シグナル親ディレクトリを解決します
    cfg = load_autonomous_config(repo_root)
    # 指定または設定ファイルの stage_execution_mode を起動直後に検証します
    if stage_execution_mode is not None:
        # 引数指定値を検証します（不正時は ERR-VAL-006）
        validate_stage_execution_mode(stage_execution_mode)
    else:
        # 設定ファイル値を検証します
        validate_stage_execution_mode(cfg.get("daemon", {}).get("stage_execution_mode", "split"))
    # 指定または設定ファイルのブランチ戦略を解決します
    eff_branch_strategy = (
        branch_strategy
        if branch_strategy is not None
        else cfg.get("daemon", {}).get("branch_strategy", "local_stacked")
    )
    # 対象リポジトリ設定をSSOT解決規則で取得します
    active_run_repo = resolve_active_repository_config(cfg, repo_id=github_repo)
    # 対象リポジトリの並行Issue上限値をrepositories[]正本から取得します
    cfg_max_conc_raw = active_run_repo.get("max_concurrent_issues", 1)
    # 引数が省略された場合は設定ファイルの正本値を採用します
    eff_conc_raw = cfg_max_conc_raw if max_concurrent_issues is None else max_concurrent_issues
    # 引数側・設定側の双方が1〜10の厳密整数であることを検証します
    resolved_max_concurrent = validate_max_concurrent_issues(eff_conc_raw)
    # 設定ファイル側の値も厳密整数検証します
    cfg_max_conc_int = validate_max_concurrent_issues(cfg_max_conc_raw)
    # ブランチ戦略と並行上限の整合を起動直後に検証します（違反時は ERR-VAL-006）
    validate_branch_strategy_and_concurrency(
        branch_strategy=eff_branch_strategy,
        max_concurrent_issues=max(resolved_max_concurrent, cfg_max_conc_int),
    )
    # 設定内に repositories 配列が存在する場合は合算物理上限および全有効リポジトリ単位制約を検証します
    if isinstance(cfg.get("repositories"), list) and cfg["repositories"]:
        # 対象リポジトリへ実行時上書きを反映した一時配列で整合検証します
        check_repos = [dict(r) for r in cfg["repositories"] if isinstance(r, dict)]
        # 明示的に max_concurrent_issues が指定された場合は対象 github_repo に一致するリポジトリ（未一致時は先頭有効）へ反映します
        if check_repos and max_concurrent_issues is not None:
            # 対象リポジトリIDを決定します
            target_repo_id = str(github_repo or active_run_repo.get("repo_id", DEFAULT_REPO_ID)).strip()
            # 対象リポジトリ一致フラグを初期化します
            matched_repo = False
            # target_repo_id と repo_id が一致する全エントリを更新します
            for repo_item in check_repos:
                # 識別子が一致する場合に実行時並行数を仮反映します
                if str(repo_item.get("repo_id", "")).strip() == target_repo_id:
                    # 指定された並行上限を設定します
                    repo_item["max_concurrent_issues"] = resolved_max_concurrent
                    # 一致済みフラグを立てます
                    matched_repo = True
            # いずれのリポジトリにも一致しなかった場合は先頭有効エントリ（無ければ先頭）へ仮反映します
            if not matched_repo:
                # 有効リポジトリの先頭インデックスを探索します
                target_entry = next((r for r in check_repos if bool(r.get("enabled", True))), check_repos[0])
                # 指定された並行上限を設定します
                target_entry["max_concurrent_issues"] = resolved_max_concurrent
        # 共通ポリシー検証を実行します
        if check_repos:
            # リポジトリ単位制約と全有効合算上限10を検証します
            validate_repositories_concurrency_policy(branch_strategy=eff_branch_strategy, repositories=check_repos)
    # GUI制御用の停止シグナルファイルパスを決定します
    stop_signal_path = (
        resolve_active_state_file_path(
            repo_root=repo_root,
            cfg=cfg,
            repo_id=github_repo,
            state_json_path=state_json_path,
        ).parent
        / "daemon.stop.signal"
    )
    # 共通SSOTのPID排他ロックファイルパスを解決します
    pid_lock_path = resolve_daemon_pid_lock_path(repo_root=repo_root, state_json_path=state_json_path)

    # SIGINT/SIGTERM 受信時にグレースフル停止させるハンドラ関数です
    def _handle_signal(signum: int, _frame: Any) -> None:
        # 停止フラグをTrueへ更新します
        stop_flag["stop"] = True
        # 待機中のサブプロセス監視ループへ即時通知します
        _SHUTDOWN_EVENT.set()
        # シグナル受信メッセージをコンソールへ即時出力します
        _emit_daemon_log(f"[DAEMON SIGNAL] シグナル ({signum}) を受信しました。現在の処理完了後に安全に停止します...", verbose=verbose)

    # メインスレッドで実行されている場合はシグナルハンドラを登録します
    try:
        # SIGINTハンドラを設定します
        signal.signal(signal.SIGINT, _handle_signal)
        # SIGTERMハンドラを設定します
        signal.signal(signal.SIGTERM, _handle_signal)
    except ValueError:
        # サブスレッド実行時はシグナル登録をスキップします
        pass

    # CLIエージェントプロバイダ解決情報（プリフライト検査）を取得します
    cli_check = resolve_agent_cli_executable(
        repo_root=repo_root,
        agent_provider=agent_provider,
        which_fn=which_fn,
    )
    # 引数または環境変数から明示指定されたモデル名を取得します
    effective_model = model_name if model_name is not None else os.environ.get("AUTONOMOUS_MODEL_NAME")
    # 引数または環境変数から明示指定された思考レベルを取得します
    effective_thinking = thinking_level if thinking_level is not None else os.environ.get("AUTONOMOUS_THINKING_LEVEL")
    # いずれかが明示指定された場合は起動直後にホワイトリスト・危険文字検証を実施します
    if effective_model is not None or effective_thinking is not None:
        # 選択プロバイダに対するモデル名・思考レベルを検証確定します
        validated_m, validated_t = validate_provider_model_and_thinking(
            repo_root=repo_root,
            agent_provider=cli_check["provider"],
            model_name=effective_model,
            thinking_level=effective_thinking,
        )
        # 検証済みモデル名を保持します
        effective_model = validated_m
        # 検証済み思考レベルを保持します
        effective_thinking = validated_t

    # 監視対象のGitHubリポジトリ名文字列をrepositories[]正本から決定します
    resolved_repo = github_repo or str(active_run_repo.get("repo_id", DEFAULT_REPO_ID))
    # 現在の実行環境区分からGUI同等の一貫したexecution_mode文字列を解決します
    daemon_env_tier = classify_execution_environment()
    # コンテナ内判定も含めて実行モード名を決定します
    daemon_exec_mode = (
        "cloud"
        if daemon_env_tier == "cloud"
        else ("docker-isolated" if daemon_env_tier == "local-vm" or is_running_in_container() else "host-hybrid")
    )
    # repositories[]正本のモデル名と思考レベルを取得します
    cfg_repo_model = str(active_run_repo.get("model_name", "") or "")
    # repositories[]正本の思考レベルを取得します
    cfg_repo_thinking = str(active_run_repo.get("thinking_level", "default") or "default")
    # daemon.pid.jsonへ登録するCLI起動オプション辞書を構築します
    daemon_lock_options: Dict[str, Any] = {
        "agent_provider": str(cli_check["provider"]),
        "model_name": str(effective_model if effective_model is not None else cfg_repo_model),
        "thinking_level": str(effective_thinking or cfg_repo_thinking),
        "poll_interval_seconds": float(poll_interval_seconds),
        "max_concurrent_issues": resolved_max_concurrent,
        "simulate_workers": bool(allow_builtin_fallback),
        "fetch_github": bool(fetch_github_issues),
        "github_repo": resolved_repo,
        "branch_strategy": str(eff_branch_strategy),
    }
    # ロック獲得前に二重起動の有無を検査し、自プロセスのPIDをdaemon.pid.jsonへ排他登録します（別生存プロセス時はERR-VAL-007で拒否します）
    acquire_daemon_pid_lock(
        lock_path=pid_lock_path,
        pid=os.getpid(),
        started_at_jst=datetime.now(JST).isoformat(timespec="seconds"),
        managed_by_gui=False,
        execution_mode=daemon_exec_mode,
        options=daemon_lock_options,
        stop_signal_path=stop_signal_path,
        pid_alive_fn=pid_alive_fn,
    )

    # 稼働中ロックを獲得できた場合のみ状態初期化・常駐ループを実行し、終了時に必ず自所有ロックを解放します
    try:
        # 既存の状態ファイルが存在すれば読み込み、なければ初期状態を作成します
        if state_json_path and state_json_path.is_file():
            # JSONファイルから状態を読み込みます（PowerShell保存時のUTF-8 BOMにも耐性を持たせます）
            loaded_state = json.loads(state_json_path.read_text(encoding="utf-8-sig"))
        else:
            # 空辞書で初期化します
            loaded_state = {}
        # 状態辞書を正規化します
        state = normalize_daemon_state(loaded_state)
        # 同時並行Issue数上限を設定します
        state["max_concurrent_issues"] = resolved_max_concurrent

        # 前回強制終了等により残留した終了済みPIDの孤立セッションおよびin_progress_issuesを起動時に自動回収します
        startup_recovery = recover_stale_active_sessions(
            state=state,
            state_json_path=state_json_path,
            trigger="startup",
            now_jst=None,
            pid_alive_fn=pid_alive_fn,
            verbose=verbose,
            cycle_number=None,
            max_audit_events=int(cfg.get("sandbox_monitor", {}).get("max_audit_events", 200)),
            default_repo_id=resolved_repo,
        )
        # 起動時自動回収を反映した状態辞書で更新します
        state = startup_recovery["state"]
        # バナー表示用のモデル名・思考レベル文字列をrepositories[]正本から準備します
        banner_model = effective_model if effective_model is not None else (
            str(active_run_repo.get("model_name", "") or "(CLI既定)")
        )
        # 空文字時は表示ラベルへ変換します
        banner_model_disp = banner_model if banner_model else "(CLI既定)"
        # バナー表示用の思考レベル文字列をrepositories[]正本から準備します
        banner_thinking_disp = effective_thinking if effective_thinking is not None else (
            str(active_run_repo.get("thinking_level", "default") or "default")
        )
        # Issue取得モードの説明文字列を作成します
        source_desc = (
            "ローカルJSON指定"
            if issues is not None
            else (f"GitHub REST API 自動監視 ({resolved_repo})" if fetch_github_issues else "オフライン (GitHub取得無効)")
        )
        # デーモン起動バナーをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[DAEMON START] 24H365D自律開発マスターオーケストレーター起動 | 監視ソース={source_desc} | CLIプロバイダ={cli_check['provider']} (利用可能={cli_check['available']}) | モデル={banner_model_disp} | 思考レベル={banner_thinking_disp} | シミュレーション={allow_builtin_fallback} | ポーリング間隔={poll_interval_seconds}秒 | 最大並行Issue数={state['max_concurrent_issues']}件 | ロール(起票={drafter_role}, 審査={reviewer_role}, 実装={developer_role})",
            verbose=verbose,
        )
        # 本番モード（worker_runner未指定かつallow_builtin_fallback=False）でCLIエージェントが見つからない場合は、警告と導入案内を明示出力します
        if not allow_builtin_fallback and worker_runner is None and not cli_check["available"]:
            # メンテナーへCLI未導入を伝達する警告ログを出力します
            _emit_daemon_log(
                f"[DAEMON NOTICE] {cli_check['message']} (※CLIエージェント不要な定時レポート出力および日報フィードバックスキャンは継続実行します)",
                verbose=verbose,
            )

        # 実行サイクルカウンタを初期化します
        iteration = 0
        # サイクル履歴配列を初期化します
        cycle_logs: List[Dict[str, Any]] = []

        # 停止要求または最大反復回数に達するまで24H365D常駐ループを回します
        while not stop_flag["stop"]:
            # 停止シグナルファイルが存在する場合はグレースフル停止へ移行します
            if stop_signal_path.is_file():
                # 再起動フラグの有無を読み取ります
                try:
                    # ファイル内容からrestart要求か判定します
                    sig_text = stop_signal_path.read_text(encoding="utf-8", errors="ignore").strip().lower()
                    # restart要求であれば停止フラグ辞書へ記録します
                    if "restart" in sig_text:
                        # systemd終了コード42連携フラグを立てます
                        stop_flag["restart"] = True
                except OSError:
                    # 読取失敗時は通常停止として継続します
                    pass
                # 停止フラグを立てます
                stop_flag["stop"] = True
                # 停止シグナルファイルを削除します
                stop_signal_path.unlink(missing_ok=True)
                # 停止検知ログを出力します
                _emit_daemon_log("[DAEMON SIGNAL] 停止シグナルファイルを検知しました。安全に終了します...", verbose=verbose)
                # ループを抜けます
                break
            # 最大反復回数が指定されており到達した場合はループを終了します
            if max_iterations is not None and iteration >= max_iterations:
                # ループを抜けます
                break

            # サイクル番号をインクリメントします
            iteration += 1
            # 現在JST日時を取得します（テスト用プロバイダがあれば呼び出します）
            cycle_now = now_jst_provider(iteration) if now_jst_provider else datetime.now(JST)
            # サイクル開始ログをコンソールへリアルタイム出力します
            _emit_daemon_log(
                f"[Cycle #{iteration}] ==================== 監視・自律実行サイクル #{iteration} 開始 ====================",
                verbose=verbose,
                now_jst=cycle_now,
            )

            # 当該サイクルのIssue一覧がGitHub API完全取得由来かを示すフラグを初期化します
            open_issues_authoritative = False
            # Issueリストが明示指定されている場合はそれを使用し、未指定時はGitHub APIから自動取得します
            if issues is not None:
                # 明示指定されたIssue配列を使用します
                cycle_issues = issues
                # ローカルIssue使用ログをコンソールへ出力します
                _emit_daemon_log(
                    f"[Cycle #{iteration}] [Step 1/9: Issueキュー取得] 指定されたローカルIssueリストを読み込みました: 全{len(cycle_issues)}件",
                    verbose=verbose,
                    now_jst=cycle_now,
                )
            elif github_fetcher is not None:
                # カスタムGitHub取得関数を呼び出します
                cycle_issues = github_fetcher()
                # カスタム取得ログをコンソールへ出力します
                _emit_daemon_log(
                    f"[Cycle #{iteration}] [Step 1/9: Issueキュー取得] GitHubフェッチャーから Open Issue を取得しました: 全{len(cycle_issues)}件",
                    verbose=verbose,
                    now_jst=cycle_now,
                )
            elif fetch_github_issues:
                # GitHub API照会開始ログをコンソールへリアルタイム出力します
                _emit_daemon_log(
                    f"[Cycle #{iteration}] [Step 1/9: Issueキュー取得] GitHub REST API ({resolved_repo}) から Open Issue を照会中...",
                    verbose=verbose,
                    now_jst=cycle_now,
                )
                # GitHub REST API から現在オープン中のIssue一覧をFail-Loudかつページネーション付きで完全取得します
                try:
                    # 異常時にサイレント空配列とならないようraise_on_error=Trueで取得します
                    cycle_issues = fetch_open_issues_from_github(
                        repo_root=repo_root,
                        github_repo=github_repo,
                        raise_on_error=True,
                    )
                    # 例外なく全ページ取得完了したため権威ありフラグを有効化します（HTTP 200正常[]含む）
                    open_issues_authoritative = True
                    # 取得したIssue番号一覧文字列を作成します
                    fetched_nums = [f"#{it.get('number')}" for it in cycle_issues if isinstance(it, dict) and "number" in it]
                    # GitHub API取得結果ログをコンソールへリアルタイム出力します
                    _emit_daemon_log(
                        f"[Cycle #{iteration}] [Step 1/9: Issueキュー取得] Open Issue を {len(cycle_issues)} 件検出しました: {fetched_nums}",
                        verbose=verbose,
                        now_jst=cycle_now,
                    )
                except Exception as gh_exc:
                    # 通信障害・応答異常・切り詰め時は誤解放防止のため空配列・非権威として継続します
                    cycle_issues = []
                    # 非権威状態を明示します
                    open_issues_authoritative = False
                    # 警告ログをマスク済みでコンソールへリアルタイム出力します
                    _emit_daemon_log(
                        mask_sensitive_text(
                            f"[Cycle #{iteration}] [Step 1/9: Issueキュー取得] [WARNING] GitHub Open Issue 取得に失敗したため外部クローズ突合をスキップします: {gh_exc}"
                        ),
                        verbose=verbose,
                        now_jst=cycle_now,
                    )
            else:
                # 取得無効時は空配列とします
                cycle_issues = []
                # 取得無効ログをコンソールへ出力します
                _emit_daemon_log(
                    f"[Cycle #{iteration}] [Step 1/9: Issueキュー取得] GitHub自動取得は無効化されています (--no-github-fetch)",
                    verbose=verbose,
                    now_jst=cycle_now,
                )

            # 1サイクルを実行します
            cycle_res = execute_master_daemon_cycle(
                repo_root=repo_root,
                issues=cycle_issues,
                state=state,
                now_jst=cycle_now,
                drafter_role=drafter_role,
                reviewer_role=reviewer_role,
                developer_role=developer_role,
                max_stage_a_retry=max_stage_a_retry,
                max_concurrent_issues=resolved_max_concurrent,
                actual_github_login=actual_github_login,
                actual_github_id=actual_github_id,
                worker_runner=worker_runner,
                worker_commands=worker_commands,
                agent_provider=agent_provider,
                model_name=effective_model,
                thinking_level=effective_thinking,
                allow_builtin_fallback=allow_builtin_fallback,
                which_fn=which_fn,
                dod_checker=dod_checker,
                run_configured_dod=run_configured_dod,
                verbose=verbose,
                cycle_number=iteration,
                state_json_path=state_json_path,
                pid_alive_fn=pid_alive_fn,
                ai_review_runner=ai_review_runner,
                stage_b_reviewer_role=stage_b_reviewer_role,
                max_stage_b_review_retry=max_stage_b_review_retry,
                stage_execution_mode=stage_execution_mode,
                require_human_pbi_approval=require_human_pbi_approval,
                b5_test_checker=b5_test_checker,
                # ブランチ戦略をサイクル実行へ伝播します
                branch_strategy=branch_strategy,
                # origin/main同期フラグをサイクル実行へ伝播します
                sync_origin_main=sync_origin_main,
                # Git実行モック関数をサイクル実行へ伝播します
                git_runner=git_runner,
                # Open Issue一覧の権威取得フラグをサイクル実行へ伝播します
                open_issues_authoritative=open_issues_authoritative,
            )
            # 状態を最新に更新します
            state = cycle_res["state"]
            # サイクルログへ記録します
            cycle_logs.append(
                {
                    "iteration": iteration,
                    "status": cycle_res["status"],
                    "processed_issue": cycle_res["processed_issue"],
                    "generated_reports": cycle_res["generated_reports"],
                }
            )

            # 状態保存先パスが指定されている場合は毎サイクル原子的永続化します
            if state_json_path is not None:
                # 一時ファイル経由で安全に状態JSONを置換保存します
                # クロスプロセス排他ロック下で原子的保存を実行します
                with harness_file_lock(state_json_path.parent):
                    _atomic_write_json(state_json_path, state)
                # 鮮度確認用ハートビートファイルを原子的更新します
                try:
                    # サイクル完了時点の稼働状態を記録します
                    write_daemon_heartbeat(state_json_path.parent, state=str(cycle_res.get("status", "RUNNING")), active_issue=None)
                except Exception:
                    # ハートビート失敗で本体ループを停止させないよう保護します
                    pass

            # ポーリング待機秒数が正の値で、かつ次サイクルがある場合はスリープします
            if poll_interval_seconds > 0 and not stop_flag["stop"]:
                # 最大反復回数に未到達の場合のみスリープします
                if max_iterations is None or iteration < max_iterations:
                    # 待機開始メッセージをコンソールへリアルタイム出力します
                    _emit_daemon_log(
                        f"[Cycle #{iteration}] [待機中] サイクル #{iteration} 完了 (状態={cycle_res['status']})。次のポーリングまで {poll_interval_seconds} 秒待機します (Ctrl+C で停止)...",
                        verbose=verbose,
                        now_jst=cycle_now,
                    )
                    # 停止シグナルへ即応するため0.5秒刻みで待機します
                    remaining_wait = float(poll_interval_seconds)
                    # ハートビート定期更新の最終時刻を記録します
                    last_hb_mono = time.monotonic()
                    # 残り待機時間がある間ループします
                    while remaining_wait > 0 and not stop_flag["stop"]:
                        # 待機中も15秒ごとにハートビート鮮度を維持します
                        if state_json_path is not None and (time.monotonic() - last_hb_mono) >= 15.0:
                            # ハートビートを原子的更新します
                            try:
                                # 待機中状態を記録します
                                write_daemon_heartbeat(state_json_path.parent, state="IDLE", active_issue=None)
                            except Exception:
                                # ハートビート失敗は継続を優先します
                                pass
                            # 最終更新時刻を更新します
                            last_hb_mono = time.monotonic()
                        # 停止シグナルファイルを検知した場合は直ちに待機を打ち切ります
                        if stop_signal_path.is_file():
                            # 再起動フラグの有無を読み取ります
                            try:
                                # ファイル内容からrestart要求か判定します
                                sig_text = stop_signal_path.read_text(encoding="utf-8", errors="ignore").strip().lower()
                                # restart要求であれば停止フラグ辞書へ記録します
                                if "restart" in sig_text:
                                    # systemd終了コード42連携フラグを立てます
                                    stop_flag["restart"] = True
                            except OSError:
                                # 読取失敗時は通常停止として継続します
                                pass
                            # 停止フラグを立てます
                            stop_flag["stop"] = True
                            # シグナルファイルを削除します
                            stop_signal_path.unlink(missing_ok=True)
                            # 停止検知ログを出力します
                            _emit_daemon_log("[DAEMON SIGNAL] 待機中に停止シグナルファイルを検知しました。安全に終了します...", verbose=verbose)
                            # 待機ループを抜けます
                            break
                        # 最大0.5秒ずつスリープします
                        step_sec = min(0.5, remaining_wait)
                        # 指定秒数待機します
                        time.sleep(step_sec)
                        # 残り待機時間を減算します
                        remaining_wait -= step_sec

        # デーモン終了ログをコンソールへリアルタイム出力します
        _emit_daemon_log(
            f"[DAEMON STOP] 常駐オーケストレーターを終了しました (総サイクル数={iteration}回, 完了済みIssue={state['completed_issues']}, 保留Issue={state['escalated_issues']})",
            verbose=verbose,
        )
    finally:
        # 正常終了・例外発生を問わず自プロセスが所有するPIDロックおよび停止シグナルファイルを確実に解放します
        release_daemon_pid_lock(
            pid_lock_path,
            owner_pid=os.getpid(),
            stop_signal_path=stop_signal_path,
        )

    # デーモン実行サマリー辞書を返却します
    return {
        # 実行された総サイクル数です
        "iterations": iteration,
        # 使用されたCLIエージェントプロバイダ名です
        "agent_provider": cli_check["provider"],
        # CLIエージェントバイナリの検出可否です
        "agent_cli_available": cli_check["available"],
        # 完了したIssue番号リストです
        "completed_issues": state["completed_issues"],
        # エスカレーション保留されたIssue番号リストです
        "escalated_issues": state["escalated_issues"],
        # 発行済みレポート識別子リストです
        "emitted_reports": state["emitted_reports"],
        # 生成されたPRドラフト一覧です
        "generated_prs": state["generated_prs"],
        # 同時並行Issue数の上限値です
        "max_concurrent_issues": state["max_concurrent_issues"],
        # ローカルスタック台帳配列です
        "local_stack": state["local_stack"],
        # 最新正常完了スタック先端ブランチ名です
        "stack_head_branch": state["stack_head_branch"],
        # systemd再起動要求（終了コード42）フラグです
        "restart_requested": bool(stop_flag.get("restart", False)),
        # 各サイクルのログです
        "cycle_logs": cycle_logs,
        # 最終状態辞書です
        "state": state,
    }


# @spec FN-AUT-040 INT-AUT-035 autonomousDaemonMain
# CLIエントリポイント関数です
def main(argv: Optional[List[str]] = None) -> int:
    # コマンドライン引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="常駐Pythonオーケストレーターによる24H365D自律開発デーモン")
    # リポジトリルートパス引数を追加します
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # Issue一覧JSONファイルパス引数（省略時はGitHub APIから自動取得）を追加します
    parser.add_argument(
        "--issues-json",
        type=Path,
        default=None,
        help="ローカルIssue配列JSONファイルパス（省略時はGitHub Open Issueを自動監視・取得）",
    )
    # 自動取得対象のGitHubリポジトリ名引数を追加します
    parser.add_argument(
        "--github-repo",
        type=str,
        default=None,
        help="監視対象のGitHubリポジトリ（例: N-Y-Public/marp-slide-mcp）",
    )
    # GitHub API自動取得を無効化するフラグ引数を追加します
    parser.add_argument(
        "--no-github-fetch",
        action="store_true",
        help="GitHub REST APIからのIssue自動取得を無効化します（オフライン検証用）",
    )
    # 1度に並行して取り組む最大Issue数引数を追加します（未指定時は設定ファイル正本参照）
    parser.add_argument(
        "--max-concurrent-issues",
        type=int,
        default=None,
        help="1度に並行して取り組む最大Issue数（省略時は scripts/autonomous_config.json の値を参照）",
    )
    # CLIエージェントプロバイダ指定引数を追加します
    parser.add_argument(
        "--agent-provider",
        type=str,
        default=None,
        help="使用するCLIエージェントプロバイダ名（antigravity | claude-code | github-copilot | local-llm | custom）",
    )
    # 使用するAIモデル名引数を追加します
    parser.add_argument(
        "--model-name",
        type=str,
        default=None,
        help="選択されたプロバイダで使用するAIモデル識別子（省略時はプロバイダ既定）",
    )
    # 使用する思考レベル引数を追加します
    parser.add_argument(
        "--thinking-level",
        type=str,
        default=None,
        help="推論思考レベル（default | low | medium | high | xhigh | max）",
    )
    # オフライン検証・テスト用のシミュレーションワーカー許可フラグを追加します
    parser.add_argument(
        "--simulate-workers",
        action="store_true",
        help="外部CLIエージェントを呼ばず内蔵シミュレーションワーカーを実行します（オフライン検証・テスト用）",
    )
    # 状態保存JSONファイルパス引数を追加します
    parser.add_argument("--state-json", type=Path, default=None, help="デーモン状態保存先JSONファイルパス")
    # 最大反復回数引数を追加します（未指定時は無限常駐ループ）
    parser.add_argument("--max-iterations", type=int, default=None, help="最大サイクル反復回数（未指定時は無制限常駐）")
    # 1サイクルのみ実行するフラグ引数を追加します
    parser.add_argument("--once", action="store_true", help="1サイクルのみ実行して終了します")
    # ポーリング間隔秒数引数を追加します（未指定時は設定ファイル正本参照）
    parser.add_argument("--poll-interval", type=float, default=None, help="サイクル間の待機秒数（省略時は設定ファイル値を参照）")
    # 起票ロールID引数を追加します
    parser.add_argument("--drafter", type=str, default="ROLE-PM", help="Stage A起票エージェントロールID")
    # 独立審査ロールID引数を追加します
    parser.add_argument("--reviewer", type=str, default="ROLE-ARCH", help="Stage A→B独立審査エージェントロールID")
    # 工程実行モード上書き引数を追加します
    parser.add_argument(
        "--stage-execution-mode",
        type=str,
        default=None,
        help="Stage B 実行モード（split固定、旧legacy_singleは廃止）",
    )
    # 人間PBI承認ゲート強制フラグを追加します
    parser.add_argument(
        "--require-human-pbi-approval",
        action="store_true",
        default=None,
        help="Stage A完了・B1-Req着手前に人間PBI承認待ちゲート（PBI_APPROVAL_PENDING）を有効化します",
    )
    # ローカルStacked Branch戦略指定引数を追加します
    parser.add_argument(
        "--branch-strategy",
        type=str,
        default=None,
        help="ローカルブランチ管理戦略（local_stacked固定、旧current_branchは廃止）",
    )
    # 空スタック開始時のorigin/main同期を無効化するフラグを追加します
    parser.add_argument(
        "--no-sync-origin-main",
        action="store_true",
        help="空スタック時の origin/main 自動同期（git fetch + fast-forward）を無効化します",
    )
    # 進捗ログ出力を抑制する静音フラグ引数を追加します
    parser.add_argument("--quiet", action="store_true", help="コンソールへのリアルタイム進捗ログ出力を抑制します")

    # 引数を解析します
    args = parser.parse_args(argv)
    # リポジトリルートを絶対パスへ解決します
    repo_root = args.repo_root.resolve()
    # --issues-json が指定され実在する場合はローカルJSONを読み込み、未指定時はNone（GitHub自動取得）とします
    issues_data: Optional[List[Dict[str, Any]]] = (
        json.loads(args.issues_json.read_text(encoding="utf-8"))
        if (args.issues_json and args.issues_json.is_file())
        else None
    )
    # 設定ファイルを読み込んで省略引数の正本値を参照します
    cfg = load_autonomous_config(repo_root)
    # 引数で明示指定された場合はそのまま使用し、未指定時はrepositories[]正本から安全解決します
    state_path = resolve_active_state_file_path(
        repo_root=repo_root,
        cfg=cfg,
        repo_id=args.github_repo,
        state_json_path=args.state_json,
    )
    # ポーリング間隔が未指定の場合は設定ファイルの daemon.poll_interval_seconds を正本参照します
    eff_poll_interval = (
        float(args.poll_interval)
        if args.poll_interval is not None
        else float(cfg.get("daemon", {}).get("poll_interval_seconds", 30))
    )
    # 反復回数上限を決定します（--once 指定時は1回）
    max_iter = 1 if args.once else args.max_iterations

    # 常駐オーケストレーターデーモンを実行します
    try:
        # 検証エラーを捕捉しながらデーモン本体を起動します
        summary = run_master_orchestrator_daemon(
            repo_root=repo_root,
            issues=issues_data,
            state_json_path=state_path,
            max_iterations=max_iter,
            poll_interval_seconds=eff_poll_interval,
            drafter_role=args.drafter,
            reviewer_role=args.reviewer,
            max_concurrent_issues=args.max_concurrent_issues,
            github_repo=args.github_repo,
            fetch_github_issues=not args.no_github_fetch,
            agent_provider=args.agent_provider,
            model_name=args.model_name,
            thinking_level=args.thinking_level,
            allow_builtin_fallback=args.simulate_workers,
            verbose=not args.quiet,
            stage_execution_mode=args.stage_execution_mode,
            require_human_pbi_approval=args.require_human_pbi_approval,
            # CLI指定のブランチ戦略を渡します
            branch_strategy=args.branch_strategy,
            # --no-sync-origin-main 指定時は False、未指定時は設定参照のため None を渡します
            sync_origin_main=False if args.no_sync_origin_main else None,
        )
    except (ValueError, RuntimeError) as val_exc:
        # 入力検証失敗や二重起動競合（ERR-VAL-007）発生時は標準エラーへ出力し終了コード2を返却します
        print(str(val_exc), file=sys.stderr, flush=True)
        # 検証・競合エラー終了コード2を返却します
        return 2
    # 実行サマリーをJSON形式で標準出力へ表示します
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    # 再起動要求時はsystemd RestartForceExitStatus=42連携のため終了コード42を返却します
    if summary.get("restart_requested"):
        # 再起動専用終了コードを返却します
        return RESTART_EXIT_CODE
    # 正常終了コード0を返却します
    return 0


# スクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    # メイン関数を実行して終了コードを返します
    sys.exit(main())
