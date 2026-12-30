#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-004
"""24H365D運用監視GUIバックエンドサーバー (PRG-AUT-004)。

機能概要:
  1. FN-AUT-008 buildDashboardSnapshot: マルチリポジトリ対応のIssue・PR・工程・エージェント・モデル・経過時間・日報状態・環境健全性集約
  2. FN-AUT-009 appendReportReplyAndSyncState: 日報・週報MarkdownへのGUI返答追記およびdaemon_state.json即時同期
  3. FN-AUT-010 handleGuiHttpRequest: ループバック限定HTTP/SSEサーバー、Origin/CSRF検証、Bearer認証、パストラバーサル防御
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# 日時およびタイムゾーン計算用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# POSIX/Windows一時ロックエラーコード判定用モジュールをインポートします
import errno
# 起動時コード世代署名およびリポジトリ識別ダイジェスト算出用ハッシュモジュールをインポートします
import hashlib
# 定数時間トークン比較用のHMACモジュールをインポートします
import hmac
# 標準HTTPサーバークラスをインポートします
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
# JSON入出力モジュールをインポートします
import json
# OS環境変数・ファイル記述子操作モジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# 再起動時の独立子プロセス起動用モジュールをインポートします
import subprocess
# システム検索パス制御モジュールをインポートします
import sys
# 一時ファイル生成モジュールをインポートします
import tempfile
# スレッド同期・SSE通知用モジュールをインポートします
import threading
# キャッシュ有効期限およびSSE待機用タイマーモジュールをインポートします
import time
# URLおよびクエリパラメータ解析モジュールをインポートします
import urllib.parse
# GitHub REST API取得用のHTTPクライアントモジュールをインポートします
import urllib.request
# ファイルパス操作用のPathクラスをインポートします
from pathlib import Path
# 型ヒント定義用のコレクション型をインポートします
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

# 同一スクリプトディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(Path(__file__).resolve().parent))
# 検証ルールSSOT共通モジュールからPBI正規表現を読み込みます
from validation_rules_ssot import PAT_PBI  # noqa: E402
# シグナル制御モジュール（SIGTERMハンドラ用）を読み込みます
import signal  # noqa: E402
# Linux単一ランタイムSSOTモジュールを読み込みます
from harness_runtime_ssot import (  # noqa: E402
    RESTART_EXIT_CODE,
    harness_file_lock,
    request_systemd_daemon_start,
)

# 自律開発オーケストレーターの状態正規化・モデルカタログ・GitHub Issue取得関数をインポートします
from autonomous_daemon import (  # noqa: E402
    ALLOWED_BRANCH_STRATEGIES,
    MAX_TOTAL_CONCURRENT_ISSUES,
    STANDARD_WORKFLOW_STAGES,
    _resolve_github_token,
    build_issue_completion_comment_text,
    drop_and_restack_branch,
    fetch_open_issues_from_github,
    get_provider_model_catalog,
    get_recommended_hybrid_stage_agents_preset,
    is_running_session_alive,
    is_session_quarantined_or_inactive,
    load_autonomous_config,
    normalize_daemon_state,
    publish_bottom_stack_branch,
    resolve_session_liveness_pid,
    resolve_stacked_branch_human_checks,
    restack_upper_stack_branches,
    validate_branch_strategy_and_concurrency,
    validate_max_concurrent_issues,
    validate_provider_model_and_thinking,
    validate_repositories_concurrency_policy,
    validate_stage_agents_config,
)
# 責務分離型SSOT設定検証・解決ヘルパーをインポートします
from autonomous_config_ssot import (  # noqa: E402
    DEFAULT_DONE_LANE_MAX_ITEMS,
    DEFAULT_POLL_INTERVAL_SECONDS,
    DEFAULT_REPO_ID,
    DEPRECATED_DAEMON_KEYS,
    VALID_ENV_TYPES,
    resolve_active_repository_config,
    resolve_active_state_file_path,
    resolve_gui_allowed_origins,
    resolve_gui_server_bind_config,
    resolve_unique_state_file_paths,
    validate_autonomous_config_schema,
    validate_env_type,
)
# メンテナー指示フィードバック解析関数およびSSOT未決・HC共通ヘルパーをインポートします
from autonomous_dev_loop import (  # noqa: E402
    apply_maintainer_feedback,
    get_live_pending_decisions,
    get_pending_human_checks,
)
# デーモンプロセスライフサイクル管理関数群をインポートします
from daemon_process_manager import (  # noqa: E402
    get_daemon_runtime_status,
    start_managed_daemon,
    stop_managed_daemon,
)
# レポート識別・未記入マーカー・返答検出SSOT定数およびヘルパーをインポートします
from generate_reports import (  # noqa: E402
    # GUI互換2要素スロット逆引き辞書です
    DAILY_SLOT_MAP,
    # 4要素日報スロット正本定義です
    DEFAULT_DAILY_SLOT_DEFS,
    # レポート種別別コメント欄ラベル正本辞書です
    REPORT_FEEDBACK_LABELS,
    # コメント記入欄セクション範囲特定ヘルパーです
    find_feedback_section_span,
    # 種別別GUI記録済みラベル行生成ヘルパーです
    get_filled_feedback_marker,
    # 種別別未記入マーカー行生成ヘルパーです
    get_unfilled_feedback_marker,
    # 返答有無判定SSOTヘルパーです
    report_has_reply,
)
# 環境監視・隔離・サニタイズ・共通設定パス安全解決・PIDロックSSOT関数群をインポートします
from sandbox_monitor import (  # noqa: E402
    # 原子的JSON保存関数です
    _atomic_write_json,
    # 実行環境区分判定関数です
    classify_execution_environment,
    # 4層境界検査関数です
    inspect_worker_environment,
    # Windows/POSIX両対応の共通PID生存確認関数です
    is_pid_alive,
    # 機密情報マスク関数です
    mask_sensitive_text,
    # 脱獄ワーカー隔離関数です
    quarantine_escaped_worker,
    # デーモンPIDロック検証読込関数です
    read_daemon_pid_lock,
    # 共通設定パス安全解決関数です
    resolve_configured_repo_path,
    # デーモンPIDロックパス解決関数です
    resolve_daemon_pid_lock_path,
    # レスポンスサニタイズ関数です
    sanitize_payload,
)
# 生データリアルタイム監視・真実性検証コレクター関数をインポートします
from raw_telemetry_collector import (  # noqa: E402
    # 統合生データスナップショット収集関数です
    collect_raw_telemetry_snapshot,
    # ローカル生ログ安全初期化関数です
    reset_raw_telemetry_logs,
)

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))

# 許可されるレポートID書式（日報 DR-YYYYMMDD-AM|MD|PM または 週報 WR-YYYY-Wnn）の正規表現です
REPORT_ID_RE = re.compile(r"^(?:DR-(\d{4})(\d{2})(\d{2})-(AM|MD|PM)|WR-(\d{4}-W\d{2}))$")

# 許可されるGitHubリポジトリ識別子（owner/repo）の正規表現です
REPO_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

# 指示ディレクティブタグ（[APPROVE] / [REJECT] / [PRIORITY] / [RESTACK] / [DROP] / [RESOLVE]）を検出する正規表現です
DIRECTIVE_TAG_RE = re.compile(r"\[(?:(?:APPROVE|REJECT|PRIORITY|DROP|RESOLVE):\s*[^\]]+|RESTACK(?::\s*[^\]]*)?)\]")

# ERR-VAL-006のうちHTTP 403へ写像するパス境界・NUL制御文字判定キーワード正本タプルです
_ERR_VAL_006_FORBIDDEN_KEYWORDS: Tuple[str, ...] = (
    # 許可ディレクトリ外への参照違反です
    "許可ディレクトリ外",
    # POSIX/Windows絶対パス指定違反です
    "絶対パス",
    # リポジトリルート外への脱出違反です
    "リポジトリルート外",
    # NUL制御文字混入違反です
    "制御文字(NUL)",
)


# @spec FN-AUT-217 INT-AUT-217 resolveErrVal006HttpStatus
# ERR-VAL-006メッセージからHTTP 403または400を単一基準で判定する補助関数です
def _resolve_err_val_006_http_status(msg: str) -> int:
    # パス境界逸脱・絶対パス・NUL制御文字のいずれかを含む場合はHTTP 403を返却します
    if any(keyword in msg for keyword in _ERR_VAL_006_FORBIDDEN_KEYWORDS):
        # 権限・境界違反として403を返却します
        return 403
    # その他の入力検証違反はHTTP 400を返却します
    return 400

# GitHub APIレスポンスのプロセス内TTLキャッシュとスレッドロックを定義します
_GITHUB_CACHE_LOCK = threading.Lock()
# リポジトリおよびデータ種別ごとのキャッシュ辞書です
_GITHUB_CACHE: Dict[str, Tuple[float, List[Dict[str, Any]]]] = {}
# GitHub API実レスポンス時刻・鮮度・エラー記録用テレメトリ辞書です
_GITHUB_API_TELEMETRY: Dict[str, Dict[str, Any]] = {}

# SSEクライアントへ即時更新を通知するための条件変数とバージョンカウンタです
_SSE_COND = threading.Condition()
# ローカルスタック変更系操作の並行実行を防ぐ排他ロックです
_STACK_ACTION_LOCK = threading.Lock()
# 孤立セッション整理・進行中ロック解除操作の並行実行を防ぐ排他ロックです
_STATE_ACTION_LOCK = threading.Lock()
# 進行中ロック解除APIで許可する厳格正整数Issue番号（先頭ゼロ不可）の正規表現です
_STRICT_POS_INT_RE = re.compile(r"^[1-9][0-9]*$")
# 進行中ロック解除理由文の最大文字数です
MAX_LOCK_RELEASE_REASON_LEN = 500
# ローカルDiff取得で返却する変更ファイル件数の上限です
MAX_STACK_DIFF_FILES = 200
# ローカルDiff取得で返却する統合Diff最大バイト数（200KB）です
MAX_STACK_DIFF_BYTES = 200 * 1024
# ローカルDiff取得で返却する統合Diff最大行数です
MAX_STACK_DIFF_LINES = 2000
# 安全なGit参照名（先頭ハイフン・空白・制御文字・二重ドット除外）の正規表現です
_SAFE_GIT_REF_RE = re.compile(r"^[A-Za-z0-9._/@^{}~-]+$")
# 状態変更ごとにインクリメントされるバージョンカウンタ辞書です
_SSE_STATE = {"version": 0}


# @spec FN-AUT-041 INT-AUT-039 notifySseSubscribers
# 状態変更発生時にSSE購読中の全クライアントへ更新を通知する補助関数です
def notify_sse_subscribers() -> None:
    # 条件変数ロックを取得してバージョンを更新し待機スレッドを起こします
    with _SSE_COND:
        # 通知バージョンを1加算します
        _SSE_STATE["version"] += 1
        # 全待機中のSSEハンドラへ通知します
        _SSE_COND.notify_all()


# @spec FN-AUT-042 INT-AUT-040 loadGuiConfig
# GUIサーバー・マルチリポジトリ・環境監視の設定を既定値補完付きで読み込む補助関数です
def load_gui_config(repo_root: Path) -> Dict[str, Any]:
    # 既存設定ファイル読み込み関数を呼び出します
    raw_cfg = load_autonomous_config(repo_root)
    # 既存daemonセクションを取得します
    daemon_cfg = dict(raw_cfg.get("daemon", {}))
    # ブランチ戦略が未設定または空文字の場合は既定値 local_stacked を補完します
    raw_bs = daemon_cfg.get("branch_strategy")
    # 文字列でないか空白のみの場合は既定値を設定します
    if not isinstance(raw_bs, str) or not raw_bs.strip():
        # 既定のローカルスタック戦略を補完します
        daemon_cfg["branch_strategy"] = "local_stacked"
    # ポーリング間隔が未設定の場合は既定値30秒を補完します
    if "poll_interval_seconds" not in daemon_cfg:
        # 既定値30秒を補完します
        daemon_cfg["poll_interval_seconds"] = DEFAULT_POLL_INTERVAL_SECONDS
    # 現行プロバイダ別のモデルカタログを取得します
    provider_catalog = get_provider_model_catalog(repo_root)

    # 指定プロバイダに対応する現行カタログ上の既定モデル名を解決する内部補助関数です
    def _resolve_default_model_name(provider_name: str) -> str:
        # カタログから対象プロバイダのプロファイル辞書を取得します
        profile = provider_catalog.get(provider_name)
        # プロファイル辞書が存在する場合のみ既定モデルを探索します
        if isinstance(profile, dict):
            # 明示的な既定モデル定義を取得します
            default_model = profile.get("default_model")
            # 文字列として定義されていればそのまま返却します
            if isinstance(default_model, str):
                # カタログ定義の既定モデル名を返却します
                return default_model
            # モデル一覧配列を取得します
            models = profile.get("models")
            # 先頭モデル定義が有効であればそのIDを既定値として採用します
            if isinstance(models, list) and len(models) > 0 and isinstance(models[0], dict):
                # 先頭モデルのID文字列を返却します
                return str(models[0].get("id", "") or "")
        # 未知プロバイダまたは取得不能時は安全な空文字へフォールバックします
        return ""

    # gui_serverセクションを正本解決関数で正規化します（host/port/allowed_origins検証・自動導出込み）
    raw_gui_cfg = raw_cfg.get("gui_server") if isinstance(raw_cfg.get("gui_server"), dict) else {}
    # 実効host/portを検証解決します
    eff_host, eff_port = resolve_gui_server_bind_config(raw_cfg)
    # 実効allowed_originsを明示尊重または自動導出します
    eff_origins = resolve_gui_allowed_origins(raw_cfg, host=eff_host, port=eff_port)
    # gui_server既定値と設定値を統合します
    gui_cfg: Dict[str, Any] = {
        "host": eff_host,
        "port": eff_port,
        "allowed_origins": eff_origins,
        "token_env_var": str(raw_gui_cfg.get("token_env_var", "AUTONOMOUS_GUI_TOKEN")),
        "sse_heartbeat_seconds": int(raw_gui_cfg.get("sse_heartbeat_seconds", 15)),
        "github_cache_ttl_seconds": int(raw_gui_cfg.get("github_cache_ttl_seconds", 30)),
        "done_lane_max_items": raw_gui_cfg.get("done_lane_max_items", DEFAULT_DONE_LANE_MAX_ITEMS),
    }
    # 完了レーン最大表示件数を1〜50の範囲へ正規化します
    try:
        # 整数変換して上下限で丸めます
        gui_cfg["done_lane_max_items"] = max(1, min(50, int(gui_cfg.get("done_lane_max_items", DEFAULT_DONE_LANE_MAX_ITEMS))))
    except (TypeError, ValueError):
        # 不正値時は既定値の10へフォールバックします
        gui_cfg["done_lane_max_items"] = DEFAULT_DONE_LANE_MAX_ITEMS

    # repositories[] 配列を検証正規化します（load_autonomous_configで1件以上必須検証済み）
    raw_repos = raw_cfg.get("repositories")
    # 登録済み全リポジトリ設定を正規化して収集します
    repos_list: List[Dict[str, Any]] = []
    # 各エントリを走査します
    for entry in (raw_repos if isinstance(raw_repos, list) else []):
        # 辞書のみを対象とします
        if not isinstance(entry, dict):
            # スキップします
            continue
        # 工程別上書き辞書を取得します（未設定または非辞書時は空辞書とします）
        raw_stage_map = entry.get("stage_agents")
        # エントリのプロバイダ名を解決します
        entry_provider = str(entry.get("active_agent_provider", "antigravity"))
        # エントリのモデル名を取得します（未設定またはNone時はカタログ既定モデルで補完します）
        raw_model_name = entry.get("model_name")
        # Noneまたはキー未指定時は動的解決し、空文字を含む明示文字列はそのまま保持します
        resolved_model_name = _resolve_default_model_name(entry_provider) if raw_model_name is None else str(raw_model_name)
        # 正規化済みリポジトリ辞書を追加します
        repos_list.append(
            {
                "repo_id": str(entry.get("repo_id", DEFAULT_REPO_ID)),
                "enabled": bool(entry.get("enabled", True)),
                "local_rel_path": str(entry.get("local_rel_path", ".")),
                "max_concurrent_issues": max(1, int(entry.get("max_concurrent_issues", 1))),
                "active_agent_provider": entry_provider,
                "model_name": resolved_model_name,
                "thinking_level": str(entry.get("thinking_level", "default") or "default"),
                "env_policy": (
                    validate_env_type(entry["env_policy"], field_name="repositories[].env_policy")
                    if "env_policy" in entry
                    else "local-vm"
                ),
                "state_file_path": str(entry["state_file_path"]).strip(),
                "stage_agents": dict(raw_stage_map) if isinstance(raw_stage_map, dict) else {},
            }
        )

    # sandbox_monitorセクションを既定値とマージします
    sandbox_defaults: Dict[str, Any] = {
        "require_docker_isolation": True,
        "allow_host_local_mode": False,
        "auto_quarantine_on_escape": True,
        "max_audit_events": 200,
    }
    # 設定ファイルの値で上書きします
    sandbox_cfg = dict(sandbox_defaults)
    # 辞書型であれば更新します
    if isinstance(raw_cfg.get("sandbox_monitor"), dict):
        # sandbox_monitor設定を反映します
        sandbox_cfg.update(raw_cfg["sandbox_monitor"])

    # 補完後の統合設定辞書を返却します
    merged = dict(raw_cfg)
    # daemon設定を格納します
    merged["daemon"] = daemon_cfg
    # gui_server設定を格納します
    merged["gui_server"] = gui_cfg
    # repositories設定を格納します
    merged["repositories"] = repos_list
    # sandbox_monitor設定を格納します
    merged["sandbox_monitor"] = sandbox_cfg
    # 結果を返却します
    return merged


# @spec FN-AUT-043 INT-AUT-041 fetchOpenPullsFromGithub
# GitHub REST API からオープン中Pull Request一覧を取得する補助関数です
def fetch_open_pulls_from_github(
    repo_root: Path,
    github_repo: Optional[str] = None,
    timeout_sec: float = 8.0,
    urlopen_fn: Optional[Callable[..., Any]] = None,
) -> List[Dict[str, Any]]:
    # 設定からリポジトリ名を解決します
    cfg = load_gui_config(repo_root)
    # 対象リポジトリIDをrepositories[]正本から決定します
    target_repo = github_repo or str(resolve_active_repository_config(cfg).get("repo_id", DEFAULT_REPO_ID))
    # GitHub Pulls API エンドポイントを構築します
    api_url = f"https://api.github.com/repos/{target_repo}/pulls?state=open&per_page=100"
    # リクエストヘッダ辞書を構築します
    headers: Dict[str, str] = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "marp-slide-mcp-autonomous-gui",
    }
    # 利用可能な認証トークンを取得します
    token = _resolve_github_token(repo_root)
    # トークンが存在する場合のみ認証ヘッダを付与します
    if token:
        # Bearerトークンヘッダを設定します
        headers["Authorization"] = f"Bearer {token}"

    # HTTPリクエストオブジェクトを生成します
    req = urllib.request.Request(api_url, headers=headers, method="GET")
    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 通信失敗時はGUIを止めないため空リストを返却します
    try:
        # APIレスポンスを取得してパースします
        with opener(req, timeout=timeout_sec) as resp:
            # JSON配列へデコードします
            raw_items = json.loads(resp.read().decode("utf-8"))
    except Exception:
        # オフライン時は空配列を返却します
        return []

    # 配列でない場合は空配列を返却します
    if not isinstance(raw_items, list):
        # 空配列を返却します
        return []

    # 抽出したPR要約一覧を構築します
    pulls_list: List[Dict[str, Any]] = []
    # 各PR要素を走査します
    for item in raw_items:
        # 辞書型のみを処理します
        if not isinstance(item, dict) or "number" not in item:
            # スキップします
            continue
        # PR番号を取得します
        pr_num = int(item["number"])
        # タイトルを取得します
        pr_title = str(item.get("title", ""))
        # 本文を取得します
        pr_body = str(item.get("body") or "")
        # ブランチ名を取得します
        head_ref = str((item.get("head") or {}).get("ref", ""))
        # タイトル・本文・ブランチ名から関連Issue番号を推定抽出します
        linked_nums = {
            int(m)
            for m in re.findall(r"(?:closes|fixes|resolves|issue[-_\s#]*|#)(\d+)", f"{pr_title} {pr_body} {head_ref}", flags=re.IGNORECASE)
        }
        # PR要約エントリを追加します
        pulls_list.append(
            {
                "number": pr_num,
                "title": pr_title,
                "state": "draft" if bool(item.get("draft", False)) else str(item.get("state", "open")),
                "head_ref": head_ref,
                "linked_issues": sorted(linked_nums),
            }
        )
    # PR一覧を返却します
    return pulls_list


# @spec FN-AUT-143 INT-AUT-143 fetchClosedIssuesFromGithub
# GitHub REST API からクローズ済みIssue一覧（PR要素除外・降順上位limit件）を取得する補助関数です
def fetch_closed_issues_from_github(
    repo_root: Path,
    github_repo: Optional[str] = None,
    limit: int = 10,
    timeout_sec: float = 8.0,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    raise_on_error: bool = False,
) -> List[Dict[str, Any]]:
    # 設定からリポジトリ名を解決します
    cfg = load_gui_config(repo_root)
    # 対象リポジトリIDをrepositories[]正本から決定します
    target_repo = str(github_repo or resolve_active_repository_config(cfg).get("repo_id", DEFAULT_REPO_ID)).strip()
    # リポジトリIDがowner/repo書式に適合し、かつ親ディレクトリ参照(..)を含まないか検証します
    if not REPO_ID_RE.match(target_repo) or ".." in target_repo:
        # 例外送出モード時は入力検証エラーを送出します
        if raise_on_error:
            # 入力検証エラーを送出します
            raise ValueError(f"[ERR-VAL-006] 不正なGitHubリポジトリ識別子です: {target_repo}")
        # 通常時は空配列を返却します
        return []
    # 上限件数を1〜50の範囲へ正規化します
    try:
        # 整数変換して上下限で丸めます
        clamped_limit = max(1, min(50, int(limit)))
    except (TypeError, ValueError):
        # 不正値時は既定の10件とします
        clamped_limit = 10

    # GitHub Closed Issues API エンドポイントURLを構築します
    api_url = f"https://api.github.com/repos/{target_repo}/issues?state=closed&sort=updated&direction=desc&per_page=100"
    # リクエストヘッダ辞書を構築します
    headers: Dict[str, str] = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "marp-slide-mcp-autonomous-gui",
    }
    # 利用可能な認証トークンを取得します
    token = _resolve_github_token(repo_root)
    # トークンが存在する場合のみ認証ヘッダを付与します
    if token:
        # Bearerトークンヘッダを設定します
        headers["Authorization"] = f"Bearer {token}"

    # HTTPリクエストオブジェクトを生成します
    req = urllib.request.Request(api_url, headers=headers, method="GET")
    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 通信失敗時はraise_on_errorに応じて例外送出または空配列返却を行います
    try:
        # APIレスポンスを取得してパースします
        with opener(req, timeout=timeout_sec) as resp:
            # JSON配列へデコードします
            raw_items = json.loads(resp.read().decode("utf-8"))
    except Exception:
        # キャッシュ呼出時は上位へ例外伝播して空配列キャッシュ汚染を防ぎます
        if raise_on_error:
            # 元の例外を再送出します
            raise
        # 直接呼出時はオフライン安全値として空配列を返却します
        return []

    # 応答が配列でない場合のエラー処理を実行します
    if not isinstance(raw_items, list):
        # キャッシュ呼出時は形式異常として例外送出します
        if raise_on_error:
            # 形式エラーを送出します
            raise ValueError("[ERR-SYS-999] GitHub Closed Issues APIの応答形式が配列ではありません。")
        # 直接呼出時は空配列を返却します
        return []

    # 抽出した純粋なClosed Issue一覧を構築します
    closed_list: List[Dict[str, Any]] = []
    # 取得した各要素を走査します
    for item in raw_items:
        # 辞書型でない要素はスキップします
        if not isinstance(item, dict):
            # 次の要素へ進みます
            continue
        # GitHub Issues API に混在するPull Request要素は除外します
        if "pull_request" in item:
            # PR要素をスキップします
            continue
        # Issue番号が含まれない場合はスキップします
        if "number" not in item:
            # 次の要素へ進みます
            continue
        # ラベル配列を取得します
        raw_labels = item.get("labels", [])
        # リストでない場合は空リストに正規化します
        if not isinstance(raw_labels, list):
            # 空リストとします
            raw_labels = []
        # ラベル名文字列の配列へ変換します
        label_names: List[str] = [
            # 辞書形式ならname属性、文字列ならそのまま取得します
            str(lbl.get("name", "")) if isinstance(lbl, dict) else str(lbl)
            for lbl in raw_labels
        ]
        # 正規化したClosed Issue辞書を追加します
        closed_list.append(
            {
                "number": int(item["number"]),
                "title": str(item.get("title", "")),
                "state": "closed",
                "labels": label_names,
                "closed_at": str(item.get("closed_at") or ""),
                "updated_at": str(item.get("updated_at") or ""),
            }
        )
    # クローズ日時・更新日時・Issue番号の降順で整列します
    closed_list.sort(
        key=lambda it: (str(it.get("closed_at") or ""), str(it.get("updated_at") or ""), int(it["number"])),
        reverse=True,
    )
    # 上限件数以内へ切り詰めて返却します
    return closed_list[:clamped_limit]


# @spec FN-AUT-144 INT-AUT-144 fetchClosedPullsFromGithub
# GitHub REST API からクローズ済みPull Request一覧（merged/closed区分・関連Issue番号付き）を取得する補助関数です
def fetch_closed_pulls_from_github(
    repo_root: Path,
    github_repo: Optional[str] = None,
    timeout_sec: float = 8.0,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    raise_on_error: bool = False,
) -> List[Dict[str, Any]]:
    # 設定からリポジトリ名を解決します
    cfg = load_gui_config(repo_root)
    # 対象リポジトリIDをrepositories[]正本から決定します
    target_repo = str(github_repo or resolve_active_repository_config(cfg).get("repo_id", DEFAULT_REPO_ID)).strip()
    # リポジトリIDがowner/repo書式に適合し、かつ親ディレクトリ参照(..)を含まないか検証します
    if not REPO_ID_RE.match(target_repo) or ".." in target_repo:
        # 例外送出モード時は入力検証エラーを送出します
        if raise_on_error:
            # 入力検証エラーを送出します
            raise ValueError(f"[ERR-VAL-006] 不正なGitHubリポジトリ識別子です: {target_repo}")
        # 通常時は空配列を返却します
        return []

    # GitHub Closed Pulls API エンドポイントURLを構築します
    api_url = f"https://api.github.com/repos/{target_repo}/pulls?state=closed&sort=updated&direction=desc&per_page=100"
    # リクエストヘッダ辞書を構築します
    headers: Dict[str, str] = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "marp-slide-mcp-autonomous-gui",
    }
    # 利用可能な認証トークンを取得します
    token = _resolve_github_token(repo_root)
    # トークンが存在する場合のみ認証ヘッダを付与します
    if token:
        # Bearerトークンヘッダを設定します
        headers["Authorization"] = f"Bearer {token}"

    # HTTPリクエストオブジェクトを生成します
    req = urllib.request.Request(api_url, headers=headers, method="GET")
    # 使用するurlopen関数を決定します
    opener = urlopen_fn or urllib.request.urlopen
    # 通信失敗時はraise_on_errorに応じて例外送出または空配列返却を行います
    try:
        # APIレスポンスを取得してパースします
        with opener(req, timeout=timeout_sec) as resp:
            # JSON配列へデコードします
            raw_items = json.loads(resp.read().decode("utf-8"))
    except Exception:
        # キャッシュ呼出時は上位へ例外伝播して空配列キャッシュ汚染を防ぎます
        if raise_on_error:
            # 元の例外を再送出します
            raise
        # 直接呼出時はオフライン安全値として空配列を返却します
        return []

    # 応答が配列でない場合のエラー処理を実行します
    if not isinstance(raw_items, list):
        # キャッシュ呼出時は形式異常として例外送出します
        if raise_on_error:
            # 形式エラーを送出します
            raise ValueError("[ERR-SYS-999] GitHub Closed Pulls APIの応答形式が配列ではありません。")
        # 直接呼出時は空配列を返却します
        return []

    # 抽出したClosed/Merged PR要約一覧を構築します
    pulls_list: List[Dict[str, Any]] = []
    # 各PR要素を走査します
    for item in raw_items:
        # 辞書型のみを処理します
        if not isinstance(item, dict) or "number" not in item:
            # スキップします
            continue
        # PR番号を取得します
        pr_num = int(item["number"])
        # タイトルを取得します
        pr_title = str(item.get("title", ""))
        # 本文を取得します
        pr_body = str(item.get("body") or "")
        # ブランチ名を取得します
        head_ref = str((item.get("head") or {}).get("ref", ""))
        # タイトル・本文・ブランチ名から関連Issue番号を推定抽出します
        linked_nums = {
            int(m)
            for m in re.findall(r"(?:closes|fixes|resolves|issue[-_\s#]*|#)(\d+)", f"{pr_title} {pr_body} {head_ref}", flags=re.IGNORECASE)
        }
        # merged_at の有無で merged / closed を判定します
        pr_state = "merged" if bool(item.get("merged_at")) else "closed"
        # PR要約エントリを追加します
        pulls_list.append(
            {
                "number": pr_num,
                "title": pr_title,
                "state": pr_state,
                "head_ref": head_ref,
                "linked_issues": sorted(linked_nums),
            }
        )
    # PR一覧を返却します
    return pulls_list


# @spec FN-AUT-044 INT-AUT-042 getCachedGithubItems
# TTLキャッシュ付きで対象リポジトリのOpen IssueおよびOpen PRを取得する補助関数です
def _get_cached_github_items(
    kind: str,
    repo_root: Path,
    repo_id: str,
    ttl_seconds: int,
    fetcher_fn: Callable[[], List[Dict[str, Any]]],
    use_cache: bool = True,
) -> List[Dict[str, Any]]:
    # キャッシュキーを構築します
    cache_key = f"{kind}:{repo_id}"
    # 現在時刻（単調時計）を取得します
    now_mono = time.monotonic()
    # 基準JST時刻を取得します
    now_dt = datetime.now(JST)
    # キャッシュ利用が有効な場合は有効期限内エントリを確認します
    if use_cache and ttl_seconds > 0:
        # ロックを取得してキャッシュを参照します
        with _GITHUB_CACHE_LOCK:
            # キーが存在すれば取得します
            cached = _GITHUB_CACHE.get(cache_key)
            # TTL以内であればキャッシュ済み配列を複製して返却します
            if cached is not None and (now_mono - cached[0]) < ttl_seconds:
                # 既存テレメトリがあればキャッシュヒット回数と最終参照時刻を更新します
                tel_entry = _GITHUB_API_TELEMETRY.setdefault(
                    cache_key,
                    {
                        "kind": kind,
                        "repo_id": repo_id,
                        "ttl_seconds": int(ttl_seconds),
                        "last_fetched_at_jst": "",
                        "last_fetched_mono": cached[0],
                        "last_cache_hit_at_jst": "",
                        "last_duration_ms": 0,
                        "last_item_count": len(cached[1]),
                        "live_fetch_count": 0,
                        "cache_hit_count": 0,
                        "last_source": "cache",
                        "last_error": "",
                    },
                )
                # キャッシュヒット時刻を更新します
                tel_entry["last_cache_hit_at_jst"] = now_dt.isoformat(timespec="seconds")
                # ヒット回数を加算します
                tel_entry["cache_hit_count"] = int(tel_entry.get("cache_hit_count", 0)) + 1
                # 直近ソース種別をcacheへ更新します
                tel_entry["last_source"] = "cache"
                # 複製したリストを返却します
                return [dict(x) for x in cached[1]]

    # キャッシュミス時は取得関数を呼び出し実所要時間を計測します
    fetch_started = time.monotonic()
    # エラー文字列を初期化します
    fetch_err = ""
    # 取得結果を初期化します
    items: List[Dict[str, Any]] = []
    # 実API取得を実行します
    try:
        # 取得関数を呼び出します
        items = fetcher_fn()
    except Exception as exc:
        # エラー文字列を記録して再送出します
        fetch_err = mask_sensitive_text(str(exc))
        # ロック下でエラー記録を残します
        with _GITHUB_CACHE_LOCK:
            # エントリを取得または初期化します
            tel_entry = _GITHUB_API_TELEMETRY.setdefault(
                cache_key,
                {
                    "kind": kind,
                    "repo_id": repo_id,
                    "ttl_seconds": int(ttl_seconds),
                    "last_fetched_at_jst": "",
                    "last_fetched_mono": None,
                    "last_cache_hit_at_jst": "",
                    "last_duration_ms": 0,
                    "last_item_count": 0,
                    "live_fetch_count": 0,
                    "cache_hit_count": 0,
                    "last_source": "error",
                    "last_error": "",
                },
            )
            # エラー詳細を記録します
            tel_entry["last_error"] = fetch_err
            # 直近ソースをerrorへ設定します
            tel_entry["last_source"] = "error"
        # 例外を再送出します
        raise
    # 取得完了時刻と所要ミリ秒を算出します
    done_mono = time.monotonic()
    # 所要ミリ秒を算出します
    dur_ms = max(0, int((done_mono - fetch_started) * 1000))
    # 完了JST時刻を取得します
    done_dt = datetime.now(JST)
    # ロックを取得してキャッシュとテレメトリを更新します
    with _GITHUB_CACHE_LOCK:
        # 取得成功データをキャッシュへ格納します
        if use_cache and ttl_seconds > 0:
            # タイムスタンプとともに保存します
            _GITHUB_CACHE[cache_key] = (done_mono, [dict(x) for x in items])
        # テレメトリレコードを更新します
        prev_entry = _GITHUB_API_TELEMETRY.get(cache_key) or {}
        # 最新実取得記録を格納します
        _GITHUB_API_TELEMETRY[cache_key] = {
            "kind": kind,
            "repo_id": repo_id,
            "ttl_seconds": int(ttl_seconds),
            "last_fetched_at_jst": done_dt.isoformat(timespec="seconds"),
            "last_fetched_mono": done_mono,
            "last_cache_hit_at_jst": str(prev_entry.get("last_cache_hit_at_jst", "")),
            "last_duration_ms": dur_ms,
            "last_item_count": len(items),
            "live_fetch_count": int(prev_entry.get("live_fetch_count", 0)) + 1,
            "cache_hit_count": int(prev_entry.get("cache_hit_count", 0)),
            "last_source": "live",
            "last_error": "",
        }
    # 取得結果を返却します
    return items


# @spec FN-AUT-134 INT-AUT-134 getGithubApiTelemetrySnapshot
# _get_cached_github_itemsが記録したGitHub REST APIの最終実レスポンスJST時刻・キャッシュ鮮度・件数・エラー有無を返す関数です
def get_github_api_telemetry_snapshot(
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 現在単調時計時刻を取得します
    now_mono = time.monotonic()
    # 返却用エントリ辞書を初期化します
    entries_out: Dict[str, Dict[str, Any]] = {}
    # 最新取得時刻と最小経過秒を初期化します
    latest_at = ""
    # 最新経過秒を初期化します
    latest_age: Optional[int] = None
    # エラー発生有無フラグを初期化します
    has_error = False

    # スレッドロック下でテレメトリ辞書を複製・計算します
    with _GITHUB_CACHE_LOCK:
        # 各キャッシュキーを走査します
        for key, raw_info in _GITHUB_API_TELEMETRY.items():
            # 経過秒を単調時計差分から算出します
            fetched_mono = raw_info.get("last_fetched_mono")
            # 単調時刻がある場合は経過秒を計算します
            age_sec = max(0, int(now_mono - float(fetched_mono))) if fetched_mono is not None else None
            # エラー有無を確認します
            err_msg = str(raw_info.get("last_error") or "")
            # エラーがあれば全体フラグを立てます
            if err_msg:
                # エラー検知フラグを有効化します
                has_error = True
            # 内部単調時刻キーを除いたサニタイズ済みエントリを構築します
            fetched_at = str(raw_info.get("last_fetched_at_jst") or "")
            # 出力辞書へ登録します
            entries_out[key] = {
                "kind": str(raw_info.get("kind") or ""),
                "repo_id": str(raw_info.get("repo_id") or ""),
                "ttl_seconds": int(raw_info.get("ttl_seconds", 0)),
                "last_fetched_at_jst": fetched_at,
                "age_seconds": age_sec,
                "last_cache_hit_at_jst": str(raw_info.get("last_cache_hit_at_jst") or ""),
                "last_duration_ms": int(raw_info.get("last_duration_ms", 0)),
                "last_item_count": int(raw_info.get("last_item_count", 0)),
                "live_fetch_count": int(raw_info.get("live_fetch_count", 0)),
                "cache_hit_count": int(raw_info.get("cache_hit_count", 0)),
                "last_source": str(raw_info.get("last_source") or ""),
                "last_error": err_msg,
            }
            # 最終実取得時刻を更新します
            if fetched_at and (not latest_at or fetched_at >= latest_at):
                # 最新時刻を更新します
                latest_at = fetched_at
                # 経過秒を更新します
                latest_age = age_sec

    # 基準JST時刻文字列を生成します
    ref_at = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")
    # GitHub APIテレメトリスナップショットを返却します
    return {
        "captured_at_jst": ref_at,
        "latest_fetched_at_jst": latest_at,
        "latest_age_seconds": latest_age,
        "has_error": has_error,
        "entries": entries_out,
    }


# @spec FN-AUT-045 INT-AUT-043 loadStateFile
# 状態JSONファイルパスを安全に読み込み正規化する補助関数です
def _load_state_file(
    state_path: Path,
    max_retries: int = 4,
    base_delay_sec: float = 0.03,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> Dict[str, Any]:
    # ファイルが存在しない場合は既定の空状態を正規化して返却します
    if not state_path.is_file():
        # 空の状態を返却します
        return normalize_daemon_state({})
    # 使用するスリープ関数を決定します
    sleeper = sleep_fn or time.sleep
    # リトライ上限回数を0以上に正規化します
    retries = max(0, int(max_retries))
    # Windowsの一時ロック競合および部分読取によるデコード失敗に対して短時間再試行します
    for attempt in range(retries + 1):
        # UTF-8 BOM対応で状態JSONを読み込みます
        try:
            # 読み込んだJSONを正規化関数へ渡して返却します
            return normalize_daemon_state(json.loads(state_path.read_text(encoding="utf-8-sig")))
        except (OSError, json.JSONDecodeError) as exc:
            # WindowsのWinError 5/32、POSIXのEACCES/EBUSY、または一時的部分読取エラーかを判定します
            win_err = getattr(exc, "winerror", None)
            # errno属性を取得します
            err_no = getattr(exc, "errno", None)
            # リトライ対象の瞬間競合エラーか判定します
            is_transient = (
                isinstance(exc, (PermissionError, json.JSONDecodeError))
                or win_err in (5, 32)
                or err_no in (errno.EACCES, errno.EBUSY)
            )
            # 対象外エラーまたは最終試行到達時は既定の空状態へフォールバックします
            if not is_transient or attempt >= retries:
                # 既定の初期状態を返却します
                return normalize_daemon_state({})
            # 指数バックオフ待機秒数を算出します
            delay = float(base_delay_sec) * (2 ** attempt)
            # 競合解消まで短時間待機します
            sleeper(delay)
        except Exception:
            # 想定外破損時は既定の初期状態へフォールバックします
            return normalize_daemon_state({})
    # 防御的フォールバックとして空状態を返却します
    return normalize_daemon_state({})


# @spec FN-AUT-107 INT-AUT-107 getStateFileSignature
# SSEストリーム用に全有効repositories[]の状態JSON更新署名タプルを取得する補助関数です
def _get_state_file_signature(
    repo_root: Path,
    state_json_path: Optional[Path] = None,
) -> Optional[Tuple[Tuple[str, int, int], ...]]:
    # 状態ファイルパスが明示指定されている場合は単一要素、未指定時は全有効repositories[]を重複排除して監視します
    if state_json_path is not None:
        # 明示指定パスのみを監視対象リストへ設定します
        target_paths = [Path(state_json_path)]
    else:
        # 統合SSOT設定から全有効リポジトリの重複排除済み状態ファイルパス群を取得します
        cfg = load_gui_config(repo_root)
        # 境界検証済みのユニークパス配列を取得します
        target_paths = resolve_unique_state_file_paths(
            repo_root=repo_root,
            cfg=cfg,
            enabled_only=True,
        )
    # 全対象ファイルの署名タプルを収集します
    sigs: List[Tuple[str, int, int]] = []
    # 各状態ファイルのstat情報を取得します
    for target_path in target_paths:
        # リポジトリ相対識別キーを生成します
        rel_key = target_path.name
        try:
            # 相対パスをキーにできれば採用します
            rel_key = str(target_path.resolve().relative_to(repo_root.resolve())).replace("\\", "/")
        except Exception:
            # 外部明示パス時はファイル名を使用します
            rel_key = target_path.name
        try:
            # stat情報を取得します
            st = target_path.stat()
            # パスキー・ナノ秒更新時刻・バイトサイズのタプルを追加します
            sigs.append((rel_key, int(st.st_mtime_ns), int(st.st_size)))
        except OSError:
            # ファイル未作成時は欠損マーカー(-1, -1)で変化を検知可能にします
            sigs.append((rel_key, -1, -1))
    # 署名タプルが空または全対象ファイル未作成の場合はNoneを返却します（新規作成時も変化検知可能）
    if not sigs or all(mtime == -1 and size == -1 for _k, mtime, size in sigs):
        # 未作成状態としてNoneを返却します
        return None
    # 全有効リポジトリの状態ファイル署名タプルを返却します
    return tuple(sigs)


# @spec FN-AUT-046 INT-AUT-044 computeElapsedSeconds
# ISO8601 JST日時文字列から基準日時までの経過秒数を安全に算出する補助関数です
def _compute_elapsed_seconds(started_at_jst: str, now_dt: datetime, fallback_elapsed: Optional[int] = None) -> int:
    # 既に数値の経過秒数が明示されている場合は非負整数で返却します
    if fallback_elapsed is not None:
        # 0以上の整数へ丸めて返却します
        return max(0, int(fallback_elapsed))
    # 開始時刻文字列が未設定の場合は0秒を返却します
    if not started_at_jst:
        # 0秒を返却します
        return 0
    # ISO8601文字列をパースして経過秒数を計算します
    try:
        # 開始日時オブジェクトを解析します
        start_dt = datetime.fromisoformat(started_at_jst)
        # タイムゾーンなし文字列の場合はJSTを補完します
        if start_dt.tzinfo is None:
            # JSTタイムゾーンを付与します
            start_dt = start_dt.replace(tzinfo=JST)
        # 差分秒数を計算し0以上で返却します
        return max(0, int((now_dt - start_dt).total_seconds()))
    except Exception:
        # 解析失敗時は安全に0秒を返却します
        return 0


# @spec FN-AUT-047 INT-AUT-045 mapStageToKanban
# ステージ名から4列カンバン（waiting / design_review / implement_verify / done_pr）と進捗率へ写像する補助関数です
def _map_stage_to_kanban(current_stage: str, stage_status: str) -> Tuple[str, int]:
    # 完了またはPR発行済みステージの場合
    if current_stage in ("completed", "dod_pr"):
        # 第4列「完了・PR」と高進捗率を返却します
        return ("done_pr", 100 if current_stage == "completed" else 88)
    # Stage B 最終独立レビュー中の場合
    if current_stage == "stage_b_review":
        # 第3列「実装・検証」と進捗率87%（DoD後・PR前）を返却します
        return ("implement_verify", 87)
    # DoD検証中の場合
    if current_stage == "dod":
        # 第3列「実装・検証」と進捗率85%を返却します
        return ("implement_verify", 85)
    # 工程分割の実装・テスト・RTM工程進行中の場合
    if current_stage in ("B4-Impl", "stage_b4_impl", "B5-Test", "stage_b5_test", "B6-RTM", "stage_b6_rtm"):
        # 工程に応じた段階的進捗率マップを定義します
        split_impl_progress = {
            "B4-Impl": 72,
            "stage_b4_impl": 72,
            "B5-Test": 78,
            "stage_b5_test": 78,
            "B6-RTM": 82,
            "stage_b6_rtm": 82,
        }
        # 第3列「実装・検証」と該当工程の進捗率を返却します
        return ("implement_verify", split_impl_progress[current_stage])
    # Stage B（設計・実装・テスト）進行中または検証中の場合
    if current_stage == "stage_b":
        # 第3列「実装・検証」と進捗率70%を返却します
        return ("implement_verify", 70)
    # 工程分割の要件・方式・詳細設計または人間PBI承認待ちの場合
    if current_stage in (
        "PBI_APPROVAL_PENDING",
        "B1-Req",
        "stage_b1_req",
        "B2-Arch",
        "stage_b2_arch",
        "B3-Detail",
        "stage_b3_detail",
    ):
        # 設計系工程に応じた段階的進捗率マップを定義します
        split_design_progress = {
            "PBI_APPROVAL_PENDING": 50,
            "B1-Req": 55,
            "stage_b1_req": 55,
            "B2-Arch": 60,
            "stage_b2_arch": 60,
            "B3-Detail": 65,
            "stage_b3_detail": 65,
        }
        # 第2列「設計・審査」と該当工程の進捗率を返却します
        return ("design_review", split_design_progress[current_stage])
    # Stage A または 独立ゲート審査中の場合
    if current_stage in ("stage_a", "review_gate", "review_ai"):
        # 工程に応じた進捗率を決定します
        sa_pct = 48 if current_stage == "review_ai" else (45 if current_stage == "review_gate" else 25)
        # 第2列「設計・審査」と進捗率を返却します
        return ("design_review", sa_pct)
    # 保留中または失敗状態でStage B以降の履歴がある場合も確認します
    if stage_status == "escalated":
        # 要注意待機として待機列へ配置します
        return ("waiting", 15)
    # 上記以外は第1列「待機」と初期進捗率を返却します
    return ("waiting", 0)


# @spec FN-AUT-048 INT-AUT-046 parseReportFile
# レポートMarkdownファイルのFrontmatter簡易解析および要約メタデータ抽出を行う補助関数です
def _parse_report_file(
    file_path: Path,
    repo_root: Path,
    report_type: str,
    state: Dict[str, Any],
) -> Dict[str, Any]:
    # ファイル全文をUTF-8で読み込みます
    raw_text = file_path.read_text(encoding="utf-8", errors="replace")
    # Frontmatterブロックを正規表現で抽出します
    fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", raw_text)
    # Frontmatter本文を取得します
    fm_body = fm_match.group(1) if fm_match else ""

    # Frontmatterからキー値を抽出するローカルヘルパーです
    def _fm_val(key: str, default: str = "") -> str:
        # キー行に一致するか検索します
        m = re.search(rf'^{re.escape(key)}:\s*"?([^\r\n"]*)"?', fm_body, re.MULTILINE)
        # 一致時は前後空白除去して返却します
        return m.group(1).strip() if m else default

    # レポートIDを決定します（Frontmatter不在時はファイル名から補完）
    report_id = _fm_val("report_id")
    # FrontmatterからIDが取れなかった場合はファイル名から導出します
    if not report_id:
        # 日報ファイル名（YYYY-MM-DD_{morning|midday|evening}.md）の場合
        name_daily = re.match(r"^(\d{4}-\d{2}-\d{2})_(morning|midday|evening)\.md$", file_path.name)
        # 週報ファイル名（YYYY-Wnn_weekly_report.md）の場合
        name_weekly = re.match(r"^(\d{4}-W\d{2})_weekly_report\.md$", file_path.name)
        # 一致したパターンに応じてIDを組み立てます
        if name_daily:
            # スロット名をAM/MD/PMコードへ逆変換します
            rev_slot = {"morning": "AM", "midday": "MD", "evening": "PM"}[name_daily.group(2)]
            # 日報IDを生成します
            report_id = f"DR-{name_daily.group(1).replace('-', '')}-{rev_slot}"
        elif name_weekly:
            # 週報IDを生成します
            report_id = f"WR-{name_weekly.group(1)}"
        else:
            # 不明時はファイル名幹を設定します
            report_id = file_path.stem

    # 対象日付または年週を取得します
    date_or_week = _fm_val("date") or _fm_val("year_week") or file_path.stem[:10]
    # 日報スロット表記を正本 slot キー優先（旧 slot_code / report_id 末尾は互換フォールバック）で解決します
    if report_type == "daily":
        # Frontmatter 正本 slot キーを取得します
        slot_name = _fm_val("slot")
        # 正本定義からスロットコード解決を試みます
        slot_def = DEFAULT_DAILY_SLOT_DEFS.get(slot_name)
        # slot が有効ならコードを採用し、不在・未知値時は旧 slot_code を参照します
        slot_code = slot_def[0] if slot_def else _fm_val("slot_code")
        # それでも空なら日報ID末尾から推定します
        if not slot_code and report_id.startswith("DR-"):
            # ID末尾コードを取得します
            slot_code = report_id.rsplit("-", 1)[-1]
        # 表示用時間枠ラベルを取得します
        slot_label = DAILY_SLOT_MAP.get(slot_code, ("daily", "日報"))[1]
    else:
        # 週報の固定ラベルを設定します
        slot_label = "週報 水曜 16:00 JST"

    # コードフェンスブロック（```...```）をエスカレーション判定対象から除外します
    body_no_fences = re.sub(r"```[\s\S]*?```", "", raw_text)
    # 単一行および複数行のHTMLコメント（<!-- ... -->）を除外します
    body_no_comments = re.sub(r"<!--[\s\S]*?-->", "", body_no_fences)
    # 閉じタグ欠落コメント行およびMarkdown引用説明行（>開始行）を除外した実本文を構築します（表セル内の`ASM-001`は保持）
    cleaned_body = "\n".join(
        # 引用行とコメント行以外の実本文行を連結します
        line
        for line in body_no_comments.splitlines()
        if not line.strip().startswith("<!--") and not line.lstrip().startswith(">")
    )
    # 確定管理ID（HC-xxx / ASM-NNN / PBI-NNN）の抽出パターンを定義します
    placeholder_id_re = re.compile(r"^(?:[A-Za-z]+-[xXnN]{2,}(?:-\d+)?|#?[xX]{2,})$")
    # cleaned_body から確定HC IDを重複排除・プレースホルダ除外で抽出します
    mentioned_hc_ids = sorted(
        {
            tok for tok in re.findall(r"\bHC-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b", cleaned_body)
            if not placeholder_id_re.match(tok)
        }
    )
    # cleaned_body から確定仮定ID（ASM-NNN）を抽出します
    mentioned_asm_ids = sorted(set(re.findall(r"\bASM-\d{3}\b", cleaned_body)))
    # cleaned_body から確定PBI ID（3〜4桁SSOT）を抽出します
    mentioned_pbi_ids = sorted(set(PAT_PBI.findall(cleaned_body)))
    # 記載された全確定管理ID集合を構築します
    mentioned_ids: Set[str] = set(mentioned_hc_ids) | set(mentioned_asm_ids) | set(mentioned_pbi_ids)

    # daemon_state.json のライブ未決集合（唯一の正本）から未解決ID集合を構築します
    live_pending_items = get_live_pending_decisions(state)
    # ライブ未決管理ID集合を作成します
    live_pending_id_set: Set[str] = {
        str(item.get("id") or "").strip()
        for item in live_pending_items
        if isinstance(item, dict) and str(item.get("id") or "").strip()
    }
    # このレポートに記載され、かつ現在もSSOT上で未解決な件数を算出します
    unresolved_hits = mentioned_ids & live_pending_id_set
    # エスカレーション件数をSSOT交差件数へ統一します（汎用語スキャン廃止）
    escalation_hits = len(unresolved_hits)

    # stateの report_replies 記録またはSSOT返答検出ヘルパーから返答状態を判定します
    reply_record = state.get("report_replies", {}).get(report_id)
    # 状態ファイルにGUI返答記録があるか判定します
    has_gui_reply = isinstance(reply_record, dict)
    # Markdownコメント記入欄にGUI返答または手動返答があるかをSSOTヘルパーで判定します
    has_manual_reply = report_has_reply(raw_text, report_type)
    # 返答状態文字列を監査ログとライブ状態の分離ルールで純粋導出します
    if has_gui_reply or has_manual_reply:
        # 返答記入あり（不変の監査ログ事実）は常にrepliedとします
        reply_status = "replied"
        # 返答済みのため別経路解消フラグはFalseとします
        resolved_elsewhere = False
    elif unresolved_hits:
        # 未返答かつSSOT上で未解決の記載案件が存在するためpending_decisionとします
        reply_status = "pending_decision"
        # 未解決のため別経路解消フラグはFalseとします
        resolved_elsewhere = False
    else:
        # 元々案件なし、または全記載案件が別経路で解消済みのためacknowledgedとします
        reply_status = "acknowledged"
        # 確定ID記載ありかつ未解決0件なら別経路解消済みフラグをTrueとします
        resolved_elsewhere = bool(mentioned_ids)

    # 正規化済み基準で相対パスをPOSIX形式で取得します
    rel_path = file_path.resolve().relative_to(repo_root.resolve()).as_posix()
    # サニタイズ済みレポートオブジェクトを返却します
    return sanitize_payload(
        {
            "report_id": report_id,
            "report_type": report_type,
            "date_or_week": date_or_week,
            "slot_label": slot_label,
            "file_rel_path": rel_path,
            "reply_status": reply_status,
            "resolved_elsewhere": resolved_elsewhere,
            "escalation_count": escalation_hits,
            "mentioned_hc_ids": mentioned_hc_ids,
            "mentioned_asm_ids": mentioned_asm_ids,
            "mentioned_pbi_ids": mentioned_pbi_ids,
            "reply_record": reply_record if isinstance(reply_record, dict) else None,
            "markdown_body": raw_text,
        }
    )


# @spec FN-AUT-049 INT-AUT-047 listAllReports
# 設定出力ディレクトリ（既定 docs/reports/{daily,weekly}/）配下の全レポート一覧を新しい順で収集する補助関数です
def list_all_reports(
    repo_root: Path,
    state: Dict[str, Any],
    report_type_filter: str = "all",
    include_body: bool = True,
) -> List[Dict[str, Any]]:
    # 設定ファイルから日報および週報の出力先設定を読み込みます
    cfg = load_gui_config(repo_root)
    # 種別ごとの設定出力ディレクトリと既定相対パス対応表を構築します
    dir_specs: Dict[str, Path] = {
        # 日報出力ディレクトリを安全解決します
        "daily": resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=cfg.get("daily_report", {}).get("output_dir"),
            default_rel_path="docs/reports/daily",
        ),
        # 週報出力ディレクトリを安全解決します
        "weekly": resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=cfg.get("weekly_report", {}).get("output_dir"),
            default_rel_path="docs/reports/weekly",
        ),
    }
    # 収集結果リストを初期化します
    collected: List[Dict[str, Any]] = []
    # 走査対象種別リストを決定します
    targets = ["daily", "weekly"] if report_type_filter == "all" else [report_type_filter]
    # 各種別ディレクトリを走査します
    for r_type in targets:
        # 許可されていない種別は無視します
        if r_type not in ("daily", "weekly"):
            # スキップします
            continue
        # 検証済みの設定出力ディレクトリを取得します
        r_dir = dir_specs[r_type]
        # ディレクトリが存在しない場合は次へ進みます
        if not r_dir.is_dir():
            # スキップします
            continue
        # ファイル名降順でソートして走査します（最新レポートが先頭）
        for md_file in sorted(r_dir.glob("*.md"), reverse=True):
            # レポートファイルを解析します
            parsed = _parse_report_file(md_file, repo_root, r_type, state)
            # 本文不要の場合は帯域節約のため空文字にします
            if not include_body:
                # 本文を省略します
                parsed["markdown_body"] = ""
            # リストへ追加します
            collected.append(parsed)
    # 日付/週表記の降順で整列します
    collected.sort(key=lambda item: (str(item.get("date_or_week", "")), str(item.get("report_id", ""))), reverse=True)
    # 収集リストを返却します
    return collected


# @spec FN-AUT-109 INT-AUT-109 resolveEffectiveSandboxPolicy
# sandbox_monitorポリシーへhost-hybridモードの実効ホスト許可を統一適用する補助関数です（旧AUTONOMOUS_HOST_HYBRID_BRIDGE廃止）
def _resolve_effective_sandbox_policy(
    sandbox_policy: Dict[str, Any],
    env_vars: Optional[Dict[str, str]] = None,
    execution_mode: Optional[str] = None,
) -> Dict[str, Any]:
    # 元のポリシー辞書を複製して副作用を防ぎます
    eff_policy = dict(sandbox_policy or {})
    # 互換引数参照を明示的に消費します
    _ = env_vars
    # 明示的なhost-hybrid設定許可フラグ（既定True）を取得します
    allow_hybrid = bool(eff_policy.get("allow_host_hybrid_mode", True))
    # 実行モード文字列を前後空白除去して正規化します
    norm_mode = str(execution_mode or "").strip()
    # 明示許可下のhost-hybrid実行モード時のみホストローカル実行を許可扱いにします
    if norm_mode == "host-hybrid" and allow_hybrid:
        # 実効ポリシーのホスト許可フラグを有効化します
        eff_policy["allow_host_local_mode"] = True
    # 解決済み実効ポリシー辞書を返却します
    return eff_policy


# @spec FN-AUT-110 INT-AUT-110 collectProtectedDaemonPids
# GUIサーバー自身・親デーモン稼働PID・セッション記録親PIDを誤殺保護集合として収集する補助関数です
def _collect_protected_daemon_pids(
    repo_root: Path,
    state_json_path: Optional[Path] = None,
    runtime_daemon: Optional[Dict[str, Any]] = None,
    session_dict: Optional[Dict[str, Any]] = None,
) -> Set[int]:
    # GUIサーバー自身のPIDを最優先保護対象として登録します
    protected: Set[int] = {os.getpid()}
    # runtime_daemon情報が存在する場合は稼働中親デーモンPIDを保護集合へ追加します
    if isinstance(runtime_daemon, dict):
        # 稼働中デーモンPIDを取得します
        rt_pid = runtime_daemon.get("pid")
        # boolを除外して正整数PIDのみ保護対象へ加えます
        if not isinstance(rt_pid, bool) and isinstance(rt_pid, int) and rt_pid > 0:
            # 稼働中親デーモンPIDを保護します
            protected.add(int(rt_pid))
    # セッション辞書が指定されている場合は親デーモンPID情報を保護対象へ追加します
    if isinstance(session_dict, dict):
        # 明示記録された親デーモンPIDを取得します
        sess_daemon_pid = session_dict.get("daemon_pid")
        # boolを除外して正整数であれば保護対象へ加えます
        if not isinstance(sess_daemon_pid, bool) and isinstance(sess_daemon_pid, int) and sess_daemon_pid > 0:
            # セッション上の親デーモンPIDを保護します
            protected.add(int(sess_daemon_pid))
        # 親プロセス内実行ステージの場合は互換pidフィールドも親PIDとして保護します
        if str(session_dict.get("pid_kind", "")) == "daemon_in_process":
            # 互換pidフィールドを取得します
            in_proc_pid = session_dict.get("pid")
            # boolを除外して正整数であれば保護対象へ加えます
            if not isinstance(in_proc_pid, bool) and isinstance(in_proc_pid, int) and in_proc_pid > 0:
                # 親プロセス内実行PIDを保護します
                protected.add(int(in_proc_pid))
    # daemon.pid.jsonファイル上の親デーモンPIDも参照して保護対象へ追加します
    try:
        # 状態JSONパスまたは設定からロックファイルパスを解決します
        lock_path = resolve_daemon_pid_lock_path(repo_root=repo_root, state_json_path=state_json_path)
        # ロックファイルを検証付きで読み込みます
        lock_data = read_daemon_pid_lock(lock_path)
        # 有効なロックが存在すれば親PIDを保護対象へ加えます
        if lock_data is not None:
            # daemon.pid.jsonに記録された親PIDを保護します
            protected.add(int(lock_data["pid"]))
    except Exception:
        # ロック解決・読込失敗時は既に収集済みの保護集合のみで安全に継続します
        pass
    # 収集完了した保護対象PID集合を返却します
    return protected


# @spec FN-AUT-110 INT-AUT-110 evaluateSessionsWithAutoQuarantine
# active_sessionsを4層検査しauto_quarantine_on_escape設定に応じて自動隔離または重複抑止監査イベントを永続化する関数です
def _evaluate_sessions_with_auto_quarantine(
    repo_root: Path,
    repo_id: Optional[str],
    repo_entry: Dict[str, Any],
    repo_state: Dict[str, Any],
    repo_state_path: Path,
    sandbox_policy: Dict[str, Any],
    current_dt: datetime,
    runtime_daemon: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any], Dict[int, Dict[str, Any]], bool]:
    # デーモン稼働情報から現在の実行環境モードを取得します
    runtime_mode = str(runtime_daemon.get("execution_mode", "")) if isinstance(runtime_daemon, dict) else None
    # 実効サンドボックスポリシーを解決します
    eff_policy = _resolve_effective_sandbox_policy(sandbox_policy, execution_mode=runtime_mode)
    # 脱獄検知時の自動隔離設定（既定True）を取得します
    auto_quarantine = bool(eff_policy.get("auto_quarantine_on_escape", True))
    # 監査イベント保持上限件数を取得します
    max_events = max(1, int(eff_policy.get("max_audit_events", 200)))
    # 既定リポジトリIDを解決します
    default_repo_id = str(repo_entry.get("repo_id", "N-Y-Public/marp-slide-mcp"))
    # 状態辞書を複製して更新対象を準備します
    curr_state = dict(repo_state or {})
    # 検査済みセッション一覧とIssue別マップおよび状態変化フラグを初期化します
    inspected_list: List[Dict[str, Any]] = []
    # Issue番号別のアクティブセッション辞書を初期化します
    active_by_issue: Dict[int, Dict[str, Any]] = {}
    # 状態ファイル永続化が発生したかを保持するフラグです
    state_mutated = False

    # 記録済みセッション一覧のコピーを順次走査します
    for raw_sess in list(curr_state.get("active_sessions", [])):
        # セッション辞書でない場合はスキップします
        if not isinstance(raw_sess, dict):
            # スキップします
            continue
        # セッションの複製を作成します
        sess = dict(raw_sess)
        # セッションのリポジトリIDを解決します
        s_repo = str(sess.get("repo_id", default_repo_id))
        # リポジトリフィルタが指定されており一致しない場合はスキップします
        if repo_id is not None and s_repo != repo_id:
            # スキップします
            continue
        # 対象Issue番号を取得します
        s_issue = int(sess.get("issue_number", 0))
        # セッションIDを取得します
        s_id = str(sess.get("session_id", f"sess-{s_repo}-{s_issue}"))
        # 稼働状態文字列を取得します
        s_runtime = str(sess.get("runtime_state", "RUNNING"))
        # 既に手動または自動で隔離済みかどうか判定します
        already_quarantined = bool(sess.get("quarantined", False)) or s_runtime == "QUARANTINED"
        # アクティブ辞書へ保持します
        active_by_issue[s_issue] = sess
        # セッションに紐付くGitHubアカウント情報があれば取得します
        sess_login = sess.get("actual_github_login")
        # GitHubアカウントIDがあれば整数変換して取得します
        sess_id_num = int(sess["actual_github_id"]) if sess.get("actual_github_id") is not None else None
        # リポジトリ設定側のモデル名フォールバック値を安全に解決します
        fallback_repo_model = repo_entry.get("model_name")
        # None時は空文字へ正規化します
        fallback_model_str = "" if fallback_repo_model is None else str(fallback_repo_model)
        # セッション側のモデル名を取得します
        sess_model_raw = sess.get("model_name")
        # 未指定またはNone時はリポジトリ設定側のモデル名へフォールバックします
        resolved_sess_model = fallback_model_str if sess_model_raw is None else str(sess_model_raw)
        # セッションのenv_typeをenv_policyへ偽装フォールバックせず厳格検証します
        raw_sess_env = sess.get("env_type")
        # 欠損・空・非正規値の場合は理由を記録して監視側上書きを禁止します
        sess_env_override: Optional[str] = None
        # 異常理由文字列の初期値です
        invalid_env_reason: Optional[str] = None
        # キー不在またはNoneの場合は欠損として扱います
        if "env_type" not in sess or raw_sess_env is None:
            # 欠損理由を設定します
            invalid_env_reason = "env_type is missing"
        else:
            # 正規3値SSOTで厳格検証します
            try:
                # 正規値のみそのままenv_overrideへ渡します
                sess_env_override = validate_env_type(raw_sess_env, field_name="active_sessions[].env_type")
            except ValueError as env_exc:
                # 非正規値理由を記録します（監視側再プローブは行いません）
                invalid_env_reason = str(env_exc)
        # 4層境界検査を実行します
        inspected = inspect_worker_environment(
            session_id=s_id,
            repo_root=repo_root,
            repo_id=s_repo,
            issue_number=s_issue,
            agent_and_model=f"{sess.get('agent_role', 'ROLE-DEV')} · {resolved_sess_model}",
            working_dir=(repo_root / str(sess["worktree_rel_path"])) if sess.get("worktree_rel_path") else repo_root,
            referenced_paths=list(sess.get("referenced_paths", [])),
            executed_commands=list(sess.get("executed_commands", [])),
            policy=eff_policy,
            actual_github_login=str(sess_login) if sess_login is not None else None,
            actual_github_id=sess_id_num,
            env_override=sess_env_override,
            now_jst=current_dt,
            runtime_state="QUARANTINED" if already_quarantined else s_runtime,
            invalid_env_type_reason=invalid_env_reason,
        )
        # 既に隔離済みの場合は重複隔離を実行せず隔離状態を維持します
        if already_quarantined:
            # 稼働状態を隔離済みへ設定します
            inspected["runtime_state"] = "QUARANTINED"
            # 健全性を脱獄検知へ設定します
            inspected["health_status"] = "ESCAPE_DETECTED"
            # 隔離フラグをTrueへ設定します
            inspected["quarantined"] = True
            # 検査結果一覧へ追加します
            inspected_list.append(inspected)
            # 次のセッションへ進みます
            continue

        # 未隔離セッションで境界逸脱・脱獄を検知した場合の連動処理を実行します
        if inspected.get("health_status") == "ESCAPE_DETECTED":
            # 検知された証跡メッセージ一覧から理由文を組み立てます
            ev_details = [str(ev.get("detail", "")) for ev in inspected.get("escape_events", []) if ev.get("detail")]
            # 理由文が空の場合は既定メッセージを使用します
            escape_reason = "; ".join(ev_details) if ev_details else "境界逸脱検知による自動隔離"
            # 自動隔離が有効な場合のみ実隔離・ワーカー子プロセス停止・監査ログ永続化を実行します（親デーモン誤殺は禁止）
            if auto_quarantine:
                # GUIサーバーおよび親デーモン自身のPIDを保護集合として収集します
                protected_pids = _collect_protected_daemon_pids(
                    repo_root=repo_root,
                    state_json_path=repo_state_path,
                    runtime_daemon=runtime_daemon,
                    session_dict=sess,
                )
                # セッションのPID種別を取得します
                sess_pid_kind = str(sess.get("pid_kind", ""))
                # 停止対象となる独立ワーカー子プロセスPIDを初期化します
                target_pid: Optional[int] = None
                # 親プロセス内実行ステージでは外部プロセスが存在しないため親PID停止対象から除外します
                if sess_pid_kind != "daemon_in_process":
                    # worker_pidフィールドが存在すれば優先参照し、旧セッションのみ後方互換pidを参照します
                    raw_worker_pid = sess.get("worker_pid") if "worker_pid" in sess else sess.get("pid")
                    # bool除外・正整数・保護対象PID非該当をすべて満たす場合のみ停止対象ワーカーPIDとして採用します
                    if (
                        raw_worker_pid is not None
                        and not isinstance(raw_worker_pid, bool)
                        and isinstance(raw_worker_pid, int)
                        and int(raw_worker_pid) > 0
                        and int(raw_worker_pid) not in protected_pids
                    ):
                        # 独立ワーカー子プロセスPIDのみを停止対象として確定します
                        target_pid = int(raw_worker_pid)

                # クロスプロセス排他ロック下で最新状態を再読込し、自動隔離のロストアップデートを防止します
                with harness_file_lock(repo_state_path.parent):
                    # 既存状態ファイルがある場合は最新内容を取り込みます
                    if repo_state_path.exists():
                        # 最新状態を読み込んで同期します
                        curr_state = _load_state_file(repo_state_path)
                    # ワーカー停止・状態隔離・sandbox_events監査ログ永続化を実行します（二重防御でprotected_pidsも渡します）
                    q_res = quarantine_escaped_worker(
                        session_id=s_id,
                        issue_number=s_issue,
                        state=curr_state,
                        reason=escape_reason,
                        repo_id=s_repo,
                        pid=target_pid,
                        state_json_path=repo_state_path,
                        now_jst=current_dt,
                        release=False,
                        protected_pids=protected_pids,
                    )
                    # 更新後の状態辞書で上書きします
                    curr_state = q_res["state"]
                # 状態永続化済みフラグを立てます
                state_mutated = True
                # 同一レスポンス内の検査結果へ隔離状態を反映します
                inspected["runtime_state"] = "QUARANTINED"
                # 健全性ステータスを脱獄検知へ設定します
                inspected["health_status"] = "ESCAPE_DETECTED"
                # 隔離フラグをTrueに設定します
                inspected["quarantined"] = True
                # Issue別アクティブセッション辞書も隔離済み状態へ同期します
                sess["runtime_state"] = "QUARANTINED"
                # 隔離フラグを更新します
                sess["quarantined"] = True
                # マップへ再設定します
                active_by_issue[s_issue] = sess
            else:
                # 自動隔離OFF時は非隔離・元の稼働状態を維持したまま重複抑止で監査ログのみ記録します
                inspected["runtime_state"] = s_runtime
                # 隔離フラグをFalseに設定します
                inspected["quarantined"] = False
                # マスク済みの検知理由文字列を生成します
                clean_detail = mask_sensitive_text(escape_reason)
                # クロスプロセス排他ロック下で最新状態を再読込し、監査イベント追記のロストアップデートを防止します
                with harness_file_lock(repo_state_path.parent):
                    # 既存状態ファイルがある場合は最新内容を取り込みます
                    if repo_state_path.exists():
                        # 最新状態を読み込んで同期します
                        curr_state = _load_state_file(repo_state_path)
                    # 既存の監査イベント配列を取得します
                    events = [dict(x) for x in curr_state.get("sandbox_events", []) if isinstance(x, dict)]
                    # 同一セッション・同一種別・同一詳細の検知イベントが既記録か判定します
                    already_logged = any(
                        str(ev.get("session_id", "")) == s_id
                        and str(ev.get("action", "")) == "ESCAPE_DETECTED"
                        and str(ev.get("error_code", "")) == "ERR-ENV-005"
                        and str(ev.get("detail", "")) == clean_detail
                        for ev in events
                    )
                    # 未記録の場合のみ監査イベントを追記して原子的永続化します
                    if not already_logged:
                        # JSTタイムスタンプ文字列を生成します
                        ts_iso = current_dt.isoformat(timespec="seconds")
                        # 検知のみの監査イベントを構築します
                        events.append(
                            {
                                "timestamp_jst": ts_iso,
                                "session_id": s_id,
                                "repo_id": s_repo,
                                "issue_number": s_issue,
                                "error_code": "ERR-ENV-005",
                                "action": "ESCAPE_DETECTED",
                                "process_note": "auto_quarantine_disabled",
                                "detail": clean_detail,
                            }
                        )
                        # 上限超過時は最新件数のみ保持します
                        if len(events) > max_events:
                            # 末尾max_events件へ切り詰めます
                            events = events[-max_events:]
                        # 状態辞書の監査イベント配列を更新します
                        curr_state["sandbox_events"] = events
                        # 最終更新JST時刻を更新します
                        curr_state["last_updated_at_jst"] = ts_iso
                        # サニタイズ済み状態を原子的に永続化します
                        _atomic_write_json(repo_state_path, sanitize_payload(curr_state))
                        # 状態永続化済みフラグを立てます
                        state_mutated = True

        # 検査済みセッションオブジェクトを一覧へ追加します
        inspected_list.append(inspected)

    # 検査結果一覧・更新状態辞書・Issue別セッションマップ・変化有無を返却します
    return inspected_list, curr_state, active_by_issue, state_mutated


# @spec FN-AUT-008 INT-AUT-004 buildDashboardSnapshot
# マルチリポジトリ・Issue/PR工程・エージェント・経過時間・日報・環境健全性を集約する関数です
def build_dashboard_snapshot(
    repo_root: Path,
    selected_repo_id: str = "ALL",
    state_json_path: Optional[Path] = None,
    fetch_github: bool = True,
    now_jst: Optional[datetime] = None,
    github_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_prs_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_closed_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_closed_pulls_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    # 基準となるJST現在時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # 統合設定を読み込みます
    cfg = load_gui_config(repo_root)
    # GUI設定辞書を取得します
    gui_cfg = cfg["gui_server"]
    # 環境監視ポリシー辞書を取得します
    sandbox_policy = cfg["sandbox_monitor"]
    # GitHubキャッシュ有効期限秒数を取得します
    ttl_sec = int(gui_cfg.get("github_cache_ttl_seconds", 30))
    # 完了レーンの最大表示件数を取得します
    done_lane_max = max(1, min(50, int(gui_cfg.get("done_lane_max_items", 10))))
    # 登録済み全リポジトリ配列を取得します
    repo_entries: List[Dict[str, Any]] = cfg["repositories"]
    # GUI管理下の実デーモン稼働状態を事前取得します
    runtime_daemon = get_daemon_runtime_status(
        repo_root=repo_root,
        state_json_path=state_json_path,
        now_jst=current_dt,
    )
    # いずれかのリポジトリ状態が自動隔離または監査ログ追記で変化したか保持します
    any_state_mutated = False

    # PRドラフトディレクトリから既存の生成済みPRドラフトを走査します
    pr_draft_issues: Set[int] = set()
    # PRドラフトディレクトリパスをリポジトリ境界検証付きで安全解決します
    pr_drafts_dir = resolve_configured_repo_path(
        repo_root=repo_root,
        configured_path=cfg.get("daemon", {}).get("pr_drafts_dir"),
        default_rel_path="docs/reports/pr_drafts",
    )
    # ディレクトリが存在する場合のみ番号を収集します
    if pr_drafts_dir.is_dir():
        # 各ドラフトファイル名からIssue番号を抽出します
        for draft_file in pr_drafts_dir.glob("PR_issue_*.md"):
            # ファイル名からIssue番号を抽出します
            m = re.match(r"^PR_issue_(\d+)_", draft_file.name)
            # 一致した場合は集合へ追加します
            if m:
                # 整数化して登録します
                pr_draft_issues.add(int(m.group(1)))

    # 集計用配列・カウンタを初期化します
    repo_summaries: List[Dict[str, Any]] = []
    # 全Issue工程カード配列を初期化します
    issue_cards: List[Dict[str, Any]] = []
    # 全環境ステータス配列を初期化します
    env_statuses: List[Dict[str, Any]] = []
    # 既定回収対象のスタールセッション総数を初期化します
    stale_sessions_total = 0
    # 隔離済み/非RUNNINGの死亡PIDセッション総数を初期化します
    quarantined_stale_total = 0
    # セッション不在の孤立進行中ロック総数を初期化します
    orphan_locks_total = 0
    # 集計KPIカウンタを初期化します
    open_issues_total = 0
    # 稼働中ワーカー総数を初期化します
    active_workers_total = 0
    # 最大並行総数を初期化します
    max_concurrent_total = 0
    # Open PR総数を初期化します
    open_prs_total = 0
    # フィルタ対象リポジトリの重複排除済み状態辞書一覧を保持します（マルチリポジトリ横断SSOT集計用）
    aggregated_states: List[Dict[str, Any]] = []
    # 集約済みの正規化状態パス集合を初期化します
    seen_agg_state_paths: Set[str] = set()
    # 最新状態（代表レポート読込・横断集計用）を初期化します
    primary_state: Dict[str, Any] = normalize_daemon_state({})
    # 最大サイクル番号と最終更新時刻を初期化します
    max_cycle_no = 0
    # 最終更新時刻を初期化します
    latest_updated_at = ""

    # 登録された各リポジトリを走査して集約します
    for idx, repo_entry in enumerate(repo_entries):
        # リポジトリIDを取得します
        repo_id = str(repo_entry["repo_id"])
        # 有効フラグを取得します
        enabled = bool(repo_entry.get("enabled", True))
        # ローカル状態JSONパスを解決します
        if idx == 0 and state_json_path is not None:
            # 明示指定された状態ファイルパスを優先使用します
            repo_state_path = state_json_path
        else:
            # リポジトリのstate_file_pathをSSOT検証付き（黙認補完なし）で安全解決します
            repo_state_path = resolve_active_state_file_path(
                repo_root=repo_root,
                cfg={"repositories": [repo_entry]},
                repo_id=repo_id,
            )
        # 状態JSONを読み込んで正規化します
        repo_state = _load_state_file(repo_state_path)
        # active_sessionsの4層境界検査およびauto_quarantine_on_escape連動を実行します
        repo_env_statuses, repo_state, active_by_issue, repo_mutated = _evaluate_sessions_with_auto_quarantine(
            repo_root=repo_root,
            repo_id=repo_id,
            repo_entry=repo_entry,
            repo_state=repo_state,
            repo_state_path=repo_state_path,
            sandbox_policy=sandbox_policy,
            current_dt=current_dt,
            runtime_daemon=runtime_daemon,
        )
        # PID生存情報・スタール判定・進行中ロック一覧を単一正本ヘルパーで付与・算出します
        repo_stale_meta = _annotate_sessions_and_build_in_progress_locks(
            inspected_sessions=repo_env_statuses,
            repo_state=repo_state,
            target_repo_id=repo_id,
        )
        # Issue別のスタール表示情報を取得します
        repo_issue_stale_map = repo_stale_meta["issue_stale_map"]
        # 状態変化が発生した場合は集計フラグを更新します
        if repo_mutated:
            # 全体の状態変化フラグを立てます
            any_state_mutated = True
        # フィルタ対象リポジトリかどうか判定します
        is_selected_for_agg = selected_repo_id in ("ALL", "", repo_id)
        # ALL表示時は有効リポジトリのみ、個別指定時は対象リポジトリの状態を重複排除して集約対象へ追加します
        if is_selected_for_agg and (enabled or selected_repo_id == repo_id):
            # 正規化パス文字列で二重計上を防ぎます
            norm_state_key = str(repo_state_path.resolve())
            # 未登録の状態ファイルのみ追加します
            if norm_state_key not in seen_agg_state_paths:
                # 登録済み集合へ追加します
                seen_agg_state_paths.add(norm_state_key)
                # 横断集計対象リストへ追加します
                aggregated_states.append(repo_state)
        # 1件目のリポジトリ状態をフォールバック基準として保持します
        if idx == 0 and not aggregated_states:
            # 代表状態を更新します
            primary_state = repo_state

        # サイクル番号と最終更新時刻の最大値を更新します
        if int(repo_state.get("last_cycle_number", 0)) >= max_cycle_no:
            # 最大サイクル番号を更新します
            max_cycle_no = int(repo_state.get("last_cycle_number", 0))
            # 最終更新時刻があれば更新します
            if repo_state.get("last_updated_at_jst"):
                # 最終更新時刻を更新します
                latest_updated_at = str(repo_state["last_updated_at_jst"])

        # フィルタ対象リポジトリかどうか判定します
        is_selected = selected_repo_id in ("ALL", "", repo_id)

        # GitHub Open Issue 一覧を取得します（オンライン取得成功時のみ外部クローズ表示除外を有効化）
        gh_issues: List[Dict[str, Any]] = []
        # オンラインOpen Issue取得成功フラグを初期化します
        open_issues_online = False
        # Open Issue取得は独立した例外境界で安全実行します
        try:
            # テスト等で注入されたカスタムIssue取得関数がある場合
            if github_issues_fetcher is not None:
                # 注入関数を呼び出して応答を取得します
                fetched_open = github_issues_fetcher(repo_id)
                # リスト型が返却された場合のみ結果を保持しfetch_github=True時のみオンライン扱いとします
                if isinstance(fetched_open, list):
                    # 取得結果を複製して保持します
                    gh_issues = list(fetched_open)
                    # fetch_github有効時のみ権威オンラインOpen一覧として扱います
                    open_issues_online = bool(fetch_github)
            elif fetch_github and enabled:
                # TTLキャッシュ付きでGitHub REST APIからOpen Issueを取得します（失敗時は例外送出して[]キャッシュ汚染防止）
                gh_issues = _get_cached_github_items(
                    kind="issues",
                    repo_root=repo_root,
                    repo_id=repo_id,
                    ttl_seconds=ttl_sec,
                    fetcher_fn=lambda rid=repo_id: fetch_open_issues_from_github(
                        repo_root=repo_root,
                        github_repo=rid,
                        raise_on_error=True,
                    ),
                )
                # 例外なく取得完了したためオンライン取得成功フラグを立てます
                open_issues_online = True
        except Exception:
            # 通信失敗時はローカル補完表示を維持するため空配列・オフライン扱いとします
            gh_issues = []
            # オフラインフラグを維持します
            open_issues_online = False

        # Open PR一覧を取得します
        if github_prs_fetcher is not None:
            # テスト等で注入されたカスタムPR取得関数を使用します
            gh_pulls = list(github_prs_fetcher(repo_id))
        elif fetch_github and enabled:
            # TTLキャッシュ付きでGitHub REST APIからOpen PRを取得します
            gh_pulls = _get_cached_github_items(
                kind="pulls",
                repo_root=repo_root,
                repo_id=repo_id,
                ttl_seconds=ttl_sec,
                fetcher_fn=lambda rid=repo_id: fetch_open_pulls_from_github(repo_root=repo_root, github_repo=rid),
            )
        else:
            # 取得無効時は空リストとします
            gh_pulls = []

        # GitHub Closed Issue一覧を取得します（オンライン取得成功時のみ一次ソース採用）
        gh_closed_issues: List[Dict[str, Any]] = []
        # オンラインClosed Issue取得成功フラグを初期化します
        closed_issues_online = False
        # Closed Issue取得は独立した例外境界で安全実行します
        try:
            # テスト用カスタムClosed Issueフェッチャーが注入されている場合
            if github_closed_issues_fetcher is not None:
                # 注入関数を呼び出して応答を取得します
                fetched_closed = github_closed_issues_fetcher(repo_id)
                # 有効なリストが返却された場合のみオンライン取得成功とします
                if isinstance(fetched_closed, list):
                    # オンライン取得成功フラグを立てます
                    closed_issues_online = True
                    # PR要素を除外して正規化したClosed Issue一覧を構築します
                    norm_closed: List[Dict[str, Any]] = []
                    # 取得要素を順次検査します
                    for item in fetched_closed:
                        # 辞書型かつPRでなくIssue番号を持つ要素のみ採用します
                        if not isinstance(item, dict) or "pull_request" in item or "number" not in item:
                            # スキップします
                            continue
                        # ラベル配列を取得します
                        raw_lbls = item.get("labels", [])
                        # リストでない場合は空リストとします
                        if not isinstance(raw_lbls, list):
                            # 空リストとします
                            raw_lbls = []
                        # ラベル名配列へ変換します
                        lbl_list = [str(l.get("name", "")) if isinstance(l, dict) else str(l) for l in raw_lbls]
                        # 正規化済み辞書を追加します
                        norm_closed.append(
                            {
                                "number": int(item["number"]),
                                "title": str(item.get("title", "")),
                                "state": "closed",
                                "labels": lbl_list,
                                "closed_at": str(item.get("closed_at") or ""),
                                "updated_at": str(item.get("updated_at") or ""),
                            }
                        )
                    # クローズ日時・更新日時・番号の降順で上位件数へ絞り込みます
                    norm_closed.sort(
                        key=lambda it: (str(it.get("closed_at") or ""), str(it.get("updated_at") or ""), int(it["number"])),
                        reverse=True,
                    )
                    # 上限件数以内に設定します
                    gh_closed_issues = norm_closed[:done_lane_max]
            elif fetch_github and enabled and github_issues_fetcher is None:
                # TTLキャッシュ付きでGitHub REST APIからClosed Issueを取得します（失敗時は例外送出）
                gh_closed_issues = _get_cached_github_items(
                    kind="closed_issues",
                    repo_root=repo_root,
                    repo_id=repo_id,
                    ttl_seconds=ttl_sec,
                    fetcher_fn=lambda rid=repo_id, lim=done_lane_max: fetch_closed_issues_from_github(
                        repo_root=repo_root,
                        github_repo=rid,
                        limit=lim,
                        raise_on_error=True,
                    ),
                )
                # オンライン取得成功フラグを立てます
                closed_issues_online = True
        except Exception:
            # 通信失敗時はローカルcompleted_issuesへ安全フォールバックします
            closed_issues_online = False
            # 空リストへ初期化します
            gh_closed_issues = []

        # GitHub Closed/Merged PR一覧を独立した例外境界で取得します（失敗時もClosed Issue表示を維持します）
        gh_closed_pulls: List[Dict[str, Any]] = []
        # Closed PR取得エラーがClosed Issue表示を止めないよう個別に捕捉します
        try:
            # テスト用カスタムClosed PRフェッチャーが注入されている場合
            if github_closed_pulls_fetcher is not None:
                # 注入関数を呼び出して応答を取得します
                fetched_cp = github_closed_pulls_fetcher(repo_id)
                # 有効なリストであれば正規化して保持します
                if isinstance(fetched_cp, list):
                    # 番号を持つ辞書要素のみ抽出します
                    gh_closed_pulls = [dict(x) for x in fetched_cp if isinstance(x, dict) and "number" in x]
            elif fetch_github and enabled and github_prs_fetcher is None and github_issues_fetcher is None:
                # TTLキャッシュ付きでGitHub REST APIからClosed/Merged PRを取得します
                gh_closed_pulls = _get_cached_github_items(
                    kind="closed_pulls",
                    repo_root=repo_root,
                    repo_id=repo_id,
                    ttl_seconds=ttl_sec,
                    fetcher_fn=lambda rid=repo_id: fetch_closed_pulls_from_github(
                        repo_root=repo_root,
                        github_repo=rid,
                        raise_on_error=True,
                    ),
                )
        except Exception:
            # Closed PR取得失敗時は空配列としてClosed Issue表示を継続します
            gh_closed_pulls = []

        # Issue番号別のOpen/Draft PRマップを構築します
        open_pr_by_issue: Dict[int, Dict[str, Any]] = {}
        # 各Open PRを走査します
        for pr_obj in gh_pulls:
            # 関連Issue番号ごとにマップへ格納します
            for linked_no in pr_obj.get("linked_issues", []):
                # 最初のOpen PRを紐付けます
                open_pr_by_issue.setdefault(int(linked_no), pr_obj)

        # Issue番号別のClosed/Merged PRマップをmerged優先・新しいPR番号優先で構築します
        closed_pr_by_issue: Dict[int, Dict[str, Any]] = {}
        # merged優先およびPR番号降順で並べ替えます
        sorted_closed_pulls = sorted(
            gh_closed_pulls,
            key=lambda p: (1 if str(p.get("state", "")).lower() == "merged" else 0, int(p.get("number", 0))),
            reverse=True,
        )
        # 各Closed/Merged PRを走査します
        for cpr_obj in sorted_closed_pulls:
            # 関連Issue番号ごとに最優先PRを紐付けます
            for linked_no in cpr_obj.get("linked_issues", []):
                # 既に上位PRが紐付いていなければ登録します
                closed_pr_by_issue.setdefault(int(linked_no), cpr_obj)

        # 状態管理内の完了・進行・保留Issue集合を取得します
        completed_set = {int(x) for x in repo_state.get("completed_issues", [])}
        # 進行中Issue集合を取得します
        in_progress_set = {int(x) for x in repo_state.get("in_progress_issues", [])}
        # 保留Issue集合を取得します
        escalated_set = {int(x) for x in repo_state.get("escalated_issues", [])}
        # ワーカー履歴をIssue番号別に索引化します
        history_by_issue: Dict[int, List[Dict[str, Any]]] = {}
        # 全履歴エントリを走査します
        for hist in repo_state.get("worker_history", []):
            # Issue番号を含む辞書のみ索引化します
            if isinstance(hist, dict) and "issue_number" in hist:
                # 当該リポジトリの履歴のみ採用します
                hist_repo = str(hist.get("repo_id", repo_id))
                # リポジトリIDが一致する場合のみ追加します
                if hist_repo == repo_id:
                    # 履歴リストへ追記します
                    history_by_issue.setdefault(int(hist["issue_number"]), []).append(hist)

        # フィルタ対象リポジトリであれば環境検査結果を全体一覧へ追加します
        if is_selected:
            # 評価済みセッション一覧を追加します
            env_statuses.extend(repo_env_statuses)
            # 既定回収対象のスタール件数を加算します
            stale_sessions_total += int(repo_stale_meta["stale_session_count"])
            # 隔離済み/非RUNNINGの死亡PID件数を加算します
            quarantined_stale_total += int(repo_stale_meta["quarantined_stale_count"])
            # セッション不在の孤立進行中ロック件数を加算します
            orphan_locks_total += int(repo_stale_meta["orphan_lock_count"])

        # Open Issue・Closed Issue・状態ファイル由来Issueの統合マップを組み立てます
        issues_map: Dict[int, Dict[str, Any]] = {}
        # Open Issue番号集合を記録します（再オープンIssueはOpen側を優先するため）
        open_issue_nums: Set[int] = set()
        # GitHubから取得したOpen Issueを格納します
        for gh_it in gh_issues:
            # Issue番号を整数で取得します
            op_no = int(gh_it["number"])
            # Open集合へ追加します
            open_issue_nums.add(op_no)
            # 番号をキーに格納します
            issues_map[op_no] = dict(gh_it)

        # オンライン取得されたGitHub Closed Issue番号集合を初期化します
        closed_issue_nums: Set[int] = set()
        # オンライン時はGitHub Closed Issueを完了カードの一次ソースとして格納します
        if closed_issues_online:
            # 各Closed Issueを走査します
            for cl_it in gh_closed_issues:
                # Issue番号を整数で取得します
                cl_no = int(cl_it["number"])
                # Open Issue側と重複する再オープン済みIssueはOpen側を優先します
                if cl_no not in open_issue_nums:
                    # オンラインClosed集合へ登録します
                    closed_issue_nums.add(cl_no)
                    # 実タイトル・実ラベル付きで格納します
                    issues_map[cl_no] = dict(cl_it)
        else:
            # オフライン・通信障害時はローカルcompleted_issues（直近最大done_lane_max件）へ安全フォールバックします
            recent_completed = sorted(completed_set)[-done_lane_max:] if completed_set else []
            # ローカル完了済みIssueを走査します
            for st_no in recent_completed:
                # GitHub一覧に無い場合のみローカル補完オブジェクトを追加します
                if st_no not in issues_map:
                    # ローカル状態ベースの基本Issue情報を作成します
                    issues_map[st_no] = {
                        "number": st_no,
                        "title": f"Issue #{st_no}",
                        "state": "closed",
                        "labels": [],
                    }

        # 単一ファイル1リポジトリ原則（HC-78-01/03案A）に基づき自repo_id（casefold一致または未設定）の生存/隔離セッションのみ索引化します
        repo_id_key = repo_id.strip().casefold()
        # 自repo_idの生存中非隔離RUNNINGセッションマップを初期化します
        alive_sessions_by_issue: Dict[int, Dict[str, Any]] = {}
        # 自repo_idの隔離済みセッションマップを初期化します
        quarantined_sessions_by_issue: Dict[int, Dict[str, Any]] = {}
        # repo_state内の全active_sessionsを走査します（後勝ち上書きに依存しない）
        for raw_s in repo_state.get("active_sessions", []):
            # 辞書型でない要素はスキップします
            if not isinstance(raw_s, dict):
                # 次の要素へ進みます
                continue
            # セッションのrepo_id比較キーを正規化します
            s_repo_key = str(raw_s.get("repo_id") or "").strip().casefold()
            # 異repo_idの混入レコードは自リポジトリ保護集合へ含めません
            if s_repo_key and s_repo_key != repo_id_key:
                # 次の要素へ進みます
                continue
            # Issue番号を安全に抽出します
            raw_s_no = raw_s.get("issue_number")
            # boolまたは欠落値はスキップします
            if raw_s_no is None or isinstance(raw_s_no, bool):
                # 次の要素へ進みます
                continue
            # 整数変換を試行します
            try:
                # 整数化します
                s_no = int(raw_s_no)
            except (TypeError, ValueError):
                # 変換不能時はスキップします
                continue
            # 0以下のIssue番号はスキップします
            if s_no <= 0:
                # 次の要素へ進みます
                continue
            # 自repo_id（または未設定）の生存中非隔離RUNNINGセッションを保持します
            if is_running_session_alive(raw_s, pid_alive_fn=is_pid_alive):
                # 生存中セッションを保持します
                alive_sessions_by_issue[s_no] = dict(raw_s)
            # 隔離済みセッション（quarantinedまたはQUARANTINED）は監査表示保護のため保持します
            elif is_session_quarantined_or_inactive(raw_s) and (
                bool(raw_s.get("quarantined", False))
                or str(raw_s.get("runtime_state") or "").strip().upper() == "QUARANTINED"
            ):
                # 隔離済みセッションを保持します
                quarantined_sessions_by_issue[s_no] = dict(raw_s)

        # オンライン取得成功時は外部クローズ済み非生存Issueを表示・集計対象から除外します（書込なし・HC-76-03案A）
        if open_issues_online:
            # 外部クローズ済み非生存かつ保留外のIssueを除いた表示用進行中集合を構築します
            effective_in_progress_set: Set[int] = {
                st_no
                for st_no in in_progress_set
                if (st_no in open_issue_nums)
                or (st_no in escalated_set)
                or (st_no in alive_sessions_by_issue)
            }
            # 表示・描画用の実効アクティブセッションマップを構築します
            effective_active_by_issue: Dict[int, Dict[str, Any]] = {}
            # 既存active_by_issueの各Issueを検証します
            for a_no, a_sess in active_by_issue.items():
                # Open一覧存在・保留中・完了済み（オフラインClosed時はcompleted_set）の場合はそのまま保持します
                if a_no in open_issue_nums or a_no in escalated_set or a_no in closed_issue_nums or ((not closed_issues_online) and a_no in completed_set):
                    # そのまま登録します
                    effective_active_by_issue[a_no] = a_sess
                # 生存中セッションが存在する場合は後勝ち死亡セッションではなく生存側を優先保持します
                elif a_no in alive_sessions_by_issue:
                    # 生存セッションを登録します
                    effective_active_by_issue[a_no] = alive_sessions_by_issue[a_no]
                # 隔離済みセッションは監査証跡保護のため保持します
                elif a_no in quarantined_sessions_by_issue:
                    # 隔離済みセッションを登録します
                    effective_active_by_issue[a_no] = quarantined_sessions_by_issue[a_no]
        else:
            # オフライン時は従来どおりローカル状態をそのまま使用します
            effective_in_progress_set = set(in_progress_set)
            # オフライン時は既存active_by_issueをそのまま使用します
            effective_active_by_issue = dict(active_by_issue)

        # 進行中・保留・稼働中セッションの未登録Issueをローカル状態から補完します
        for st_no in sorted(effective_in_progress_set | escalated_set | set(effective_active_by_issue.keys())):
            # GitHub一覧に無い場合のみローカル補完オブジェクトを追加します
            if st_no not in issues_map:
                # ローカル状態ベースの基本Issue情報を作成します
                issues_map[st_no] = {
                    "number": st_no,
                    "title": f"Issue #{st_no}",
                    "state": "open",
                    "labels": [],
                }

        # リポジトリ別環境健全性（初期OK）を判定します
        repo_envs = [e for e in env_statuses if e.get("repo_id") == repo_id]
        # 脱獄検知があれば ESCAPE_DETECTED、注意があれば WARNING、なければ OK とします
        if any(e.get("health_status") == "ESCAPE_DETECTED" for e in repo_envs):
            # 脱獄検知状態とします
            repo_health = "ESCAPE_DETECTED"
        elif any(e.get("health_status") == "WARNING" for e in repo_envs):
            # 注意状態とします
            repo_health = "WARNING"
        else:
            # 正常状態とします
            repo_health = "OK"

        # フィルタ対象であればリポジトリ単位KPIを加算しカードを生成します（オンライン正常[]時は0件を正確に返却）
        repo_open_count = (
            len(gh_issues)
            if open_issues_online
            else len(
                [
                    no
                    for no, it in issues_map.items()
                    if str(it.get("state", "open")).lower() != "closed"
                    and no not in closed_issue_nums
                    and (closed_issues_online or no not in completed_set)
                ]
            )
        )
        # リポジトリ要約オブジェクトを構築します
        repo_summaries.append(
            {
                "repo_id": repo_id,
                "enabled": enabled,
                "max_concurrent_issues": int(repo_entry["max_concurrent_issues"]),
                "in_progress_count": len(effective_in_progress_set),
                "open_issues_count": repo_open_count,
                "open_prs_count": len(gh_pulls),
                "active_agent_provider": repo_entry["active_agent_provider"],
                "model_name": repo_entry["model_name"],
                "thinking_level": str(repo_entry.get("thinking_level", "default") or "default"),
                "env_policy": repo_entry["env_policy"],
                "health_status": repo_health,
            }
        )

        # リポジトリが選択フィルタに一致しない場合はカードとKPI合算をスキップします
        if not is_selected:
            # 次のリポジトリへ進みます
            continue

        # 集計KPIカウンタを加算します
        open_issues_total += repo_open_count
        # 稼働中ワーカー数を実効進行中集合から加算します
        active_workers_total += len(effective_in_progress_set)
        # 並行上限を加算します（有効リポジトリのみ）
        if enabled:
            # リポジトリの並行上限を加算します
            max_concurrent_total += int(repo_entry["max_concurrent_issues"])
        # Open PR数を加算します
        open_prs_total += len(gh_pulls)

        # 当該リポジトリのIssueカード一時配列を初期化します
        repo_cards: List[Dict[str, Any]] = []
        # 当該リポジトリの各Issueについてカンバンカードを構築します
        for issue_no in sorted(issues_map.keys()):
            # Issue基本情報を取得します
            issue_obj = issues_map[issue_no]
            # GitHub確認済みClosed Issueか判定します
            is_github_closed = closed_issues_online and (issue_no in closed_issue_nums)
            # オフラインフォールバック時のローカル完了済みIssueか判定します
            is_offline_completed = (not closed_issues_online) and (issue_no in completed_set)
            # 完了IssueにはOpen優先→Closed/Merged PR、Open IssueにはOpen/Draft PRのみを紐付けます
            if is_github_closed or is_offline_completed:
                # Open PRを優先し無ければClosed/Merged PRを参照します
                linked_pr = open_pr_by_issue.get(issue_no) or closed_pr_by_issue.get(issue_no)
            else:
                # Open Issueへ過去Closed PRが誤って紐付くのを防ぎます
                linked_pr = open_pr_by_issue.get(issue_no)
            # 履歴エントリ一覧を取得します
            hist_list = history_by_issue.get(issue_no, [])
            # 最新履歴エントリを取得します
            latest_hist = hist_list[-1] if hist_list else {}
            # Stage B 最終独立レビューの最新履歴・結果を抽出します
            sb_rev_list = [
                r
                for r in repo_state.get("stage_b_review_results", [])
                if isinstance(r, dict) and int(r.get("issue_number", 0)) == issue_no
            ]
            # stage_b_review_results に無い場合はワーカー履歴から stage_b_review の最新エントリを参照します
            sb_hist_list = [h for h in hist_list if h.get("stage") == "stage_b_review"]
            # 最新Stage B最終レビュー記録を決定します
            latest_sb_rev = sb_rev_list[-1] if sb_rev_list else (sb_hist_list[-1] if sb_hist_list else {})
            # 最新結果ステータス名を取得します
            latest_sb_outcome = str(latest_sb_rev.get("outcome_status", "") or "")
            # SSOTヘルパーから当該リポジトリの未解消HC対象Issue集合を取得します
            repo_pending_hc_issues = {
                int(hc.get("issue_number", 0) or 0)
                for hc in get_pending_human_checks(repo_state)
                if hc.get("issue_number") is not None
            }
            # 当該Issueに対する未決HUMAN-CHECK項目が存在するか判定します
            has_pending_hc = issue_no in repo_pending_hc_issues
            # Stage B最終レビュー状態および日本語表示ラベルを初期化します
            stage_b_review_status = ""
            # カード表示用ステータスラベルを初期化します
            display_status = ""
            # 稼働中セッションエントリを実効マップから取得します
            active_sess = effective_active_by_issue.get(issue_no)

            # 現在工程とステータスを決定します（GitHub確認済みClosed Issueは過去escalated/pr_draftより優先してcompletedとします）
            if is_github_closed:
                # GitHub上Closed確定のため常にcompleted/passed（100%）とします
                curr_stage = "completed"
                # ステータスをpassedに設定します
                stage_status = "passed"
                # 表示ラベルを完了に設定します
                display_status = "完了"
            elif issue_no in escalated_set:
                # 保留・隔離状態です
                curr_stage = "escalated"
                # ステータスをescalatedに設定します
                stage_status = "escalated"
                # Stage B最終レビュー起因の保留か隔離かを識別します
                if latest_sb_outcome == "STAGE_B_REVIEW_REJECTED_SKIPPED":
                    # 差し戻し上限超過の隔離状態を設定します
                    stage_b_review_status = "STAGE_B_REVIEW_REJECTED_SKIPPED"
                    # 表示ラベルを隔離に設定します
                    display_status = "隔離"
                elif latest_sb_outcome == "STAGE_B_REVIEW_ESCALATED":
                    # Stage B最終レビューでのHUMAN-CHECK発生状態を設定します
                    stage_b_review_status = "STAGE_B_REVIEW_ESCALATED"
                    # 表示ラベルを要判断に設定します
                    display_status = "要判断"
                elif has_pending_hc:
                    # Stage A等でのHUMAN-CHECK要判断時はstage_b_review_statusを空のまま表示ラベルのみ設定します
                    display_status = "要判断"
                else:
                    # その他の保留・隔離表示ラベルを設定します
                    display_status = "保留・隔離"
            elif is_offline_completed:
                # オフラインフォールバック時のPRまたは完了状態です
                curr_stage = "dod_pr" if (linked_pr or issue_no in pr_draft_issues) else "completed"
                # ステータスをpassedに設定します
                stage_status = "passed"
                # 表示ラベルを設定します
                display_status = "PR準備済" if curr_stage == "dod_pr" else "完了"
            elif active_sess is not None:
                # アクティブセッションから工程とステータスを取得します
                curr_stage = str(active_sess.get("current_stage", "stage_b"))
                # アクティブセッションの隔離状態を統一基準（quarantinedフラグまたはruntime_state=="QUARANTINED"）で判定します
                is_active_sess_quarantined = (
                    bool(active_sess.get("quarantined", False))
                    or str(active_sess.get("runtime_state") or "").strip().upper() == "QUARANTINED"
                )
                # ステータスを取得します
                stage_status = "escalated" if is_active_sess_quarantined else str(active_sess.get("stage_status", "running"))
                # Stage B最終審査中または隔離状態に応じた表示ラベルを設定します
                display_status = "最終審査中" if curr_stage == "stage_b_review" else ("隔離" if is_active_sess_quarantined else "実行中")
            elif issue_no in effective_in_progress_set:
                # 進行中かつ最新履歴があればその工程、なければstage_aとします
                curr_stage = str(latest_hist.get("stage", "stage_a"))
                # ステータスをreviewingまたはrunningに設定します
                stage_status = "reviewing" if curr_stage in ("review_gate", "review_ai", "stage_b_review") else "running"
                # 独立工程に応じた表示ラベルを設定します
                display_status = "最終審査中" if curr_stage == "stage_b_review" else ("審査中" if stage_status == "reviewing" else "実行中")
            elif linked_pr or issue_no in pr_draft_issues:
                # 関連Open PRまたはドラフトが存在する場合はPR段階とします
                curr_stage = "dod_pr"
                # ステータスをpassedに設定します
                stage_status = "passed"
                # 表示ラベルを設定します
                display_status = "PR準備済"
            else:
                # Openキュー待機中とします
                curr_stage = "open_queue"
                # ステータスをwaitingに設定します
                stage_status = "waiting"
                # 表示ラベルを設定します
                display_status = "待機中"

            # カンバン列と進捗率を算出します
            kanban_col, progress_pct = _map_stage_to_kanban(curr_stage, stage_status)
            # PR番号とPR状態を決定します
            pr_number = int(linked_pr["number"]) if linked_pr else None
            # PR状態を決定します（GitHub確認済みClosed Issueではローカルpr_drafts残留によるdraft誤補完を抑止します）
            if linked_pr:
                # 紐付け済みPRの実際状態を設定します
                pr_state = str(linked_pr["state"])
            elif is_github_closed:
                # 実PR未紐付けのClosed Issueはnoneとします
                pr_state = "none"
            else:
                # ローカルPRドラフトが存在する場合のみdraftとします
                pr_state = "draft" if issue_no in pr_draft_issues else "none"
            # 担当ロール・プロバイダ・モデル・思考レベル・開始時刻・経過時間・環境区分を解決します
            src_meta = active_sess if active_sess is not None else latest_hist
            # 稼働中起動オプション辞書を取得します
            started_opts = runtime_daemon.get("started_options", {}) if isinstance(runtime_daemon.get("started_options"), dict) else {}
            # 担当エージェントロールを取得します
            agent_role = str(src_meta.get("agent_role", ""))
            # 使用プロバイダを取得します
            agent_provider = str(src_meta.get("agent_provider", repo_entry["active_agent_provider"] if stage_status in ("running", "reviewing") else ""))
            # 稼働中フォールバック用モデル名を取得します
            active_fallback_model = str(started_opts.get("model_name") or repo_entry["model_name"])
            # 使用モデル名を取得します
            model_name = str(src_meta.get("model_name", active_fallback_model if stage_status in ("running", "reviewing") else ""))
            # 稼働中フォールバック用思考レベルを取得します
            active_fallback_thinking = str(started_opts.get("thinking_level") or repo_entry.get("thinking_level") or "default")
            # 使用思考レベルを取得します
            thinking_level = str(
                src_meta.get("thinking_level", active_fallback_thinking if stage_status in ("running", "reviewing") else "default")
                or "default"
            )
            # 開始日時（JST）を取得します
            started_at = str(src_meta.get("started_at_jst", ""))
            # 経過秒数を算出します
            elapsed_sec = _compute_elapsed_seconds(
                started_at,
                current_dt,
                fallback_elapsed=src_meta.get("elapsed_seconds") if isinstance(src_meta.get("elapsed_seconds"), int) else None,
            )
            # 実行環境区分をenv_policyへ偽装フォールバックせず正規3値検証します（欠損・不正時はunknown）
            raw_card_env = src_meta.get("env_type")
            # 正規3値文字列の場合のみ採用し、それ以外は誤認防止のためunknownとします
            env_type = (
                raw_card_env.strip()
                if isinstance(raw_card_env, str) and raw_card_env.strip() in VALID_ENV_TYPES
                else "unknown"
            )

            # Stage B最終レビューサマリーが記録されている場合は要約辞書を構築します
            stage_b_review_summary = (
                {
                    "decision": str(latest_sb_rev.get("decision") or latest_sb_rev.get("review_decision") or ""),
                    "must_count": int(latest_sb_rev.get("must_count", 0) or 0),
                    "human_check_count": int(latest_sb_rev.get("human_check_count", 0) or 0),
                    "should_count": int(latest_sb_rev.get("should_count", 0) or 0),
                    "nits_count": int(latest_sb_rev.get("nits_count", 0) or 0),
                    "summary": str(latest_sb_rev.get("summary") or latest_sb_rev.get("review_summary") or ""),
                    "outcome_status": latest_sb_outcome,
                }
                if latest_sb_rev
                else None
            )
            # 対象Issueのスタール判定情報を取得します
            card_stale_info = repo_issue_stale_map.get(issue_no) or {"is_stale": False, "stale_reason": ""}
            # Issueカード辞書をリポジトリ内一時リストへ追加します
            repo_cards.append(
                {
                    "repo_id": repo_id,
                    "issue_number": issue_no,
                    "title": str(issue_obj.get("title", f"Issue #{issue_no}")),
                    "labels": [str(l) for l in issue_obj.get("labels", [])],
                    "pr_number": pr_number,
                    "pr_state": pr_state,
                    "current_stage": curr_stage,
                    "stage_status": stage_status,
                    "stage_b_review_status": stage_b_review_status,
                    "display_status": display_status,
                    "stage_b_review_summary": stage_b_review_summary,
                    "kanban_column": kanban_col,
                    "progress_percent": progress_pct,
                    "agent_role": agent_role,
                    "agent_provider": agent_provider,
                    "model_name": model_name,
                    "thinking_level": thinking_level,
                    "env_type": env_type,
                    "is_stale": bool(card_stale_info.get("is_stale", False)),
                    "stale_reason": str(card_stale_info.get("stale_reason", "")),
                    "started_at_jst": started_at,
                    "elapsed_seconds": elapsed_sec,
                    "started_at_jst_and_elapsed": {
                        "started_at_jst": started_at,
                        "elapsed_seconds": elapsed_sec,
                    },
                }
            )

        # 完了・PRレーン以外のカードを抽出します
        non_done_cards = [c for c in repo_cards if c.get("kanban_column") != "done_pr"]
        # 完了・PRレーンのOpen/Draft PRカード（dod_pr）を抽出します
        dod_pr_cards = [c for c in repo_cards if c.get("kanban_column") == "done_pr" and c.get("current_stage") == "dod_pr"]
        # 完了・PRレーンの完了済みカード（completed）を抽出します
        completed_cards = [c for c in repo_cards if c.get("kanban_column") == "done_pr" and c.get("current_stage") != "dod_pr"]
        # 完了済みカードはclosed_at・updated_at・issue_number降順で整列します
        completed_cards.sort(
            key=lambda c: (
                str(issues_map.get(int(c["issue_number"]), {}).get("closed_at") or ""),
                str(issues_map.get(int(c["issue_number"]), {}).get("updated_at") or ""),
                int(c["issue_number"]),
            ),
            reverse=True,
        )
        # 整列済みカードを全体一覧へ追加します
        issue_cards.extend(non_done_cards + dod_pr_cards + completed_cards)

    # 稼働中セッションが明示記録されていない場合もローカルホストコンテナ状態を代表表示します
    if not env_statuses:
        # 稼働環境モードを付加してコントロールプレーン用実効ポリシーを解決します
        ctrl_policy = _resolve_effective_sandbox_policy(
            sandbox_policy,
            execution_mode=str(runtime_daemon.get("execution_mode", "")),
        )
        # 既定の代表環境ステータスを検査します
        default_env_status = inspect_worker_environment(
            session_id="daemon-control-plane",
            repo_root=repo_root,
            repo_id=repo_summaries[0]["repo_id"] if repo_summaries else "N-Y-Public/marp-slide-mcp",
            issue_number=0,
            agent_and_model="Control Plane · Python 3",
            working_dir=repo_root,
            policy=ctrl_policy,
            env_override=None,
            now_jst=current_dt,
            runtime_state="IDLE",
        )
        # 一覧へ追加します
        env_statuses.append(default_env_status)

    # フィルタ対象かつ重複排除済みの全有効リポジトリ状態を横断集約してprimary_stateを構築します
    if len(aggregated_states) == 1:
        # 単一リポジトリ時はそのまま採用します
        primary_state = aggregated_states[0]
    elif len(aggregated_states) > 1:
        # 複数リポジトリ時は重複排除・和集合でスプリットブレインを解消した統合状態を構築します
        merged_st = normalize_daemon_state({})
        # 各リポジトリの状態辞書をマージします
        merged_hc_by_id: Dict[str, Dict[str, Any]] = {}
        # 承認IDと解消済みHC IDの集合を初期化します
        merged_approved_ids: Set[str] = set()
        # 解消済みHC ID集合を初期化します
        merged_resolved_hc_ids: Set[str] = set()
        # エスカレーション済みIssue集合を初期化します
        merged_escalated: Set[int] = set()
        # サンドボックス監査イベント結合リストを初期化します
        merged_events: List[Dict[str, Any]] = []
        # ローカルスタック結合リストを初期化します
        merged_local_stack: List[Dict[str, Any]] = []
        # 公開済みスタック履歴結合リストを初期化します
        merged_pub_history: List[Dict[str, Any]] = []
        # 非空スタック先端ブランチ名を保持します
        merged_head_branch = ""
        # 全リポジトリの状態を走査して統合します
        for st_item in aggregated_states:
            # human_check_itemsをID重複排除で統合します
            for hc_entry in st_item.get("human_check_items", []):
                # 辞書かつ非空IDの場合のみ統合します
                if isinstance(hc_entry, dict):
                    # ID文字列を取得します
                    hc_key = str(hc_entry.get("id", "")).strip()
                    # 未登録またはpending優先で保持します
                    if hc_key and (hc_key not in merged_hc_by_id or hc_entry.get("status") == "pending"):
                        # 辞書コピーを格納します
                        merged_hc_by_id[hc_key] = dict(hc_entry)
            # approved_idsとresolved_hc_idsの和集合を取ります
            merged_approved_ids.update(str(x) for x in st_item.get("approved_ids", []) if str(x).strip())
            # resolved_hc_idsの和集合を取ります
            merged_resolved_hc_ids.update(str(x) for x in st_item.get("resolved_hc_ids", []) if str(x).strip())
            # escalated_issuesの和集合を取ります
            for esc_num in st_item.get("escalated_issues", []):
                # 整数Issue番号のみ統合します
                if not isinstance(esc_num, bool) and isinstance(esc_num, int):
                    # 集合へ追加します
                    merged_escalated.add(esc_num)
            # pending_escalations辞書を統合します
            if isinstance(st_item.get("pending_escalations"), dict):
                # 各キーを反映します
                merged_st["pending_escalations"].update(st_item["pending_escalations"])
            # pending_pbi_approvals辞書を統合します
            if isinstance(st_item.get("pending_pbi_approvals"), dict):
                # 各キーを反映します
                merged_st["pending_pbi_approvals"].update(st_item["pending_pbi_approvals"])
            # report_replies辞書を統合します
            if isinstance(st_item.get("report_replies"), dict):
                # 各キーを反映します
                merged_st["report_replies"].update(st_item["report_replies"])
            # sandbox_eventsを連結します
            merged_events.extend(list(st_item.get("sandbox_events", [])))
            # local_stackを連結します
            merged_local_stack.extend(list(st_item.get("local_stack", [])))
            # published_stack_historyを連結します
            merged_pub_history.extend(list(st_item.get("published_stack_history", [])))
            # 非空のstack_head_branchがあれば採用します
            cand_head = str(st_item.get("stack_head_branch") or "").strip()
            # 非空であれば先端ブランチを更新します
            if cand_head:
                # 先端ブランチを更新します
                merged_head_branch = cand_head
        # 統合済み各フィールドを格納します
        merged_st["human_check_items"] = list(merged_hc_by_id.values())
        # 承認済みID配列をソート格納します
        merged_st["approved_ids"] = sorted(merged_approved_ids)
        # 解消済みHC ID配列をソート格納します
        merged_st["resolved_hc_ids"] = sorted(merged_resolved_hc_ids)
        # エスカレーションIssue配列をソート格納します
        merged_st["escalated_issues"] = sorted(merged_escalated)
        # サンドボックス監査イベントを格納します
        merged_st["sandbox_events"] = merged_events
        # ローカルスタック配列を格納します
        merged_st["local_stack"] = merged_local_stack
        # 公開済みスタック履歴を格納します
        merged_st["published_stack_history"] = merged_pub_history
        # スタック先端ブランチを格納します
        merged_st["stack_head_branch"] = merged_head_branch
        # 代表状態を統合済み状態へ差し替えます
        primary_state = merged_st

    # 監査ログ上の直近イベントでESC検知が残っているか確認します
    recent_sandbox_events = list(primary_state.get("sandbox_events", []))
    # 環境ステータスごとの健全性件数を集計します
    ok_count = sum(1 for e in env_statuses if e.get("health_status") == "OK")
    # 注意件数を集計します
    warning_count = sum(1 for e in env_statuses if e.get("health_status") == "WARNING")
    # 脱獄検知件数を集計します
    escape_count = sum(1 for e in env_statuses if e.get("health_status") == "ESCAPE_DETECTED")
    # 隔離済み件数を集計します
    quarantined_count = sum(1 for e in env_statuses if bool(e.get("quarantined", False)))
    # 環境区分別の稼働件数を集計します（欠損・非正規セッションのunknownも含む）
    by_env_type = {
        "local": sum(1 for e in env_statuses if e.get("env_type") == "local"),
        "local_vm": sum(1 for e in env_statuses if e.get("env_type") == "local-vm"),
        "cloud": sum(1 for e in env_statuses if e.get("env_type") == "cloud"),
        "unknown": sum(1 for e in env_statuses if e.get("env_type") not in VALID_ENV_TYPES),
    }

    # レポートディレクトリから未返答・要判断レポートを抽出します
    all_reports = list_all_reports(repo_root=repo_root, state=primary_state, report_type_filter="all", include_body=False)
    # 返答待ちまたは要確認事項が残るレポートを絞り込みます
    pending_reports = [
        {
            "report_id": r["report_id"],
            "report_type": r["report_type"],
            "date_or_week": r["date_or_week"],
            "slot_label": r["slot_label"],
            "escalation_count": r["escalation_count"],
            "reply_status": r["reply_status"],
        }
        for r in all_reports
        if r.get("reply_status") == "pending_decision"
    ]
    # 最新の未返答レポートがない場合でも最新1件をクイックリンク用に取得しておきます
    latest_report_summary = all_reports[0] if all_reports else None

    # SSOTヘルパーから統合・重複排除・承認/解消除外済みの未解消HUMAN-CHECK一覧を取得します
    pending_human_checks = [
        {
            "id": str(hc.get("id", "")),
            "issue_number": int(hc.get("issue_number", 0) or 0),
            "pbi_id": str(hc.get("pbi_id", "")),
            "topic": str(hc.get("topic", "")),
            "recommendation": str(hc.get("recommendation", "")),
            "status": "pending",
        }
        for hc in get_pending_human_checks(primary_state)
    ]
    # daemon_state.json のみからライブ未決案件ユニーク集合を取得します（徹底SSOT化）
    live_pending_decisions = get_live_pending_decisions(primary_state)

    # 総合信号レベル（3段階: ESCAPE_ALERT / ACTION_REQUIRED / ALL_CLEAR）をSSOT基準で判定します
    if escape_count > 0:
        # 脱獄検知時は最優先の赤警告とします
        global_signal_level = "ESCAPE_ALERT"
    elif live_pending_decisions:
        # ライブ未決案件が1件以上存在する場合のみアンバー表示とします
        global_signal_level = "ACTION_REQUIRED"
    else:
        # ライブ未決案件が0件の場合は緑静穏表示とします
        global_signal_level = "ALL_CLEAR"

    # 自動隔離等で状態変化が発生した場合は実デーモン状態を再取得してSSE購読者へ通知します
    if any_state_mutated:
        # 最新のデーモン稼働状態を再取得します
        runtime_daemon = get_daemon_runtime_status(
            repo_root=repo_root,
            state_json_path=state_json_path,
            now_jst=current_dt,
        )
        # SSE購読者へ更新を通知します
        notify_sse_subscribers()

    # DAT-TYP-012 準拠の統合スナップショット辞書を組み立ててサニタイズ返却します
    snapshot: Dict[str, Any] = {
        "selected_repo_id": selected_repo_id or "ALL",
        "global_signal_level": global_signal_level,
        "daemon_status": {
            "running": bool(runtime_daemon.get("running", False)),
            "state": str(runtime_daemon.get("state", "STOPPED")),
            "pid": runtime_daemon.get("pid"),
            "managed_by_gui": bool(runtime_daemon.get("managed_by_gui", False)),
            "execution_mode": str(runtime_daemon.get("execution_mode", "host-hybrid")),
            "started_at_jst": str(runtime_daemon.get("started_at_jst", "")),
            "started_options": runtime_daemon.get("started_options", {}),
            "can_force_stop": bool(runtime_daemon.get("can_force_stop", False)),
            "preflight": runtime_daemon.get("preflight", {}),
            "cycle_number": max_cycle_no,
            "poll_interval_seconds": int(cfg.get("daemon", {}).get("poll_interval_seconds", 30)),
            "last_updated_at_jst": latest_updated_at or current_dt.isoformat(timespec="seconds"),
            "now_jst": current_dt.isoformat(timespec="seconds"),
        },
        "kpi_summary": {
            "open_issues_count": open_issues_total,
            "active_workers_count": active_workers_total,
            "max_concurrent_total": max(1, max_concurrent_total),
            "open_prs_count": open_prs_total,
            "pending_decisions_count": len(live_pending_decisions),
            "escape_detected_count": escape_count,
        },
        "repositories": repo_summaries,
        "issue_cards": issue_cards,
        "pending_reports_inbox": pending_reports,
        "pending_human_checks": pending_human_checks,
        "latest_report": latest_report_summary,
        "sandbox_summary": {
            "ok_count": ok_count,
            "warning_count": warning_count,
            "escape_detected_count": escape_count,
            "quarantined_count": quarantined_count,
            "stale_session_count": stale_sessions_total,
            "quarantined_stale_count": quarantined_stale_total,
            "orphan_lock_count": orphan_locks_total,
            "by_env_type": by_env_type,
            "recent_events_count": len(recent_sandbox_events),
        },
        "local_stack": build_local_stack_gui_items(repo_root=repo_root, state=primary_state),
        "stack_head_branch": str(primary_state.get("stack_head_branch") or ""),
        "published_stack_history_count": len(primary_state.get("published_stack_history", [])),
    }
    # ホスト固有パス・認証情報をすべてマスクして返却します
    return sanitize_payload(snapshot)


# @spec FN-AUT-180 INT-AUT-180 _validateSafeGitRef
# Git参照名にオプション注入用の先頭ハイフンや危険文字が含まれないか検証する補助関数です
def _validate_safe_git_ref(ref_name: str, field_label: str = "git_ref") -> str:
    # 文字列化して前後空白を除去します
    clean_ref = str(ref_name or "").strip()
    # 空文字列の場合はそのまま空文字列を返却します
    if not clean_ref:
        # 空文字を返却します
        return ""
    # 先頭ハイフン（Gitオプション注入）、連続ドット、制御文字、または未許可文字を拒否します
    if (
        clean_ref.startswith("-")
        or ".." in clean_ref
        or any(ord(ch) < 32 for ch in clean_ref)
        or not _SAFE_GIT_REF_RE.match(clean_ref)
    ):
        # 入力検証違反エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正なGit参照名 ({field_label}) が拒否されました。")
    # 検証済みGit参照名を返却します
    return clean_ref


# @spec FN-AUT-180 INT-AUT-180 _runStackDiffGit
# ローカルスタック差分確認用の読み取り専用Gitコマンドまたはテスト注入ランナーを安全実行する補助関数です
def _run_stack_diff_git(
    repo_root: Path,
    args: List[str],
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # テスト注入ランナーが指定されている場合はそのまま委譲します
    if git_runner is not None:
        # 注入ランナーの戻り値を正規化します
        raw_res = git_runner(repo_root, args)
        # 辞書形式であれば終了コード・標準出力・標準エラーを取り出します
        if isinstance(raw_res, dict):
            # 正規化済み結果辞書を返却します
            return {
                "returncode": int(raw_res.get("returncode", 1)),
                "stdout": str(raw_res.get("stdout", "")),
                "stderr": str(raw_res.get("stderr", "")),
            }
        # 不正戻り値時は失敗辞書を返却します
        return {"returncode": 1, "stdout": "", "stderr": "Invalid mock git_runner response"}
    # 実リポジトリ上で shell=False の読み取り専用Gitコマンドを実行します
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        shell=False,
        timeout=15,
    )
    # 実行結果辞書を返却します
    return {
        "returncode": int(proc.returncode),
        "stdout": str(proc.stdout or ""),
        "stderr": str(proc.stderr or ""),
    }


# @spec FN-AUT-180 INT-AUT-180 _measureStackDiffStat
# スタック1層の変更ファイル数と追加・削除行数の要約文字列を取得する補助関数です
def _measure_stack_diff_stat(
    repo_root: Path,
    base_ref: str,
    head_ref: str,
    diff_runner: Optional[Callable[[Path, str, str], Any]] = None,
) -> str:
    # 比較元・比較先参照を検証します
    safe_base = _validate_safe_git_ref(base_ref, "base_ref")
    # 比較先参照を検証します
    safe_head = _validate_safe_git_ref(head_ref, "head_ref")
    # いずれかが空の場合は取得不可を返却します
    if not safe_base or not safe_head:
        # 取得不可表示を返却します
        return "取得不可"
    # 注入ランナー未指定かつ .git 不在の場合は取得不可を返却します
    if diff_runner is None and not (repo_root / ".git").exists():
        # 非Gitフォールバック表示を返却します
        return "取得不可"
    # Gitコマンドまたは注入ランナーを実行してnumstatを集計します
    try:
        # 注入ランナー指定時
        if diff_runner is not None:
            # 注入ランナー結果を取得します
            raw_res = diff_runner(repo_root, safe_base, safe_head)
            # 文字列直接返却時はマスクして返却します
            if isinstance(raw_res, str):
                # サニタイズ済み文字列を返却します
                return mask_sensitive_text(raw_res).strip() or "取得不可"
            # 終了コードを取り出します
            rc = int(raw_res.get("returncode", 1)) if isinstance(raw_res, dict) else 1
            # 標準出力を取り出します
            stdout_txt = str(raw_res.get("stdout", "")) if isinstance(raw_res, dict) else ""
        else:
            # git diff --numstat を実行します
            res = _run_stack_diff_git(repo_root, ["diff", "--numstat", f"{safe_base}..{safe_head}", "--"])
            # 終了コードを取得します
            rc = int(res["returncode"])
            # 標準出力を取得します
            stdout_txt = str(res["stdout"])
    except Exception:
        # 計測失敗時は取得不可へフォールバックします
        return "取得不可"
    # 非ゼロ終了時は取得不可を返却します
    if rc != 0:
        # 取得不可を返却します
        return "取得不可"
    # ファイル数・追加行数・削除行数カウンタを初期化します
    file_count = 0
    # 追加行数合計です
    added_total = 0
    # 削除行数合計です
    deleted_total = 0
    # numstat各行を解析します
    for line in stdout_txt.splitlines():
        # 空行はスキップします
        if not line.strip():
            # 次行へ進みます
            continue
        # タブ区切りで3列へ分割します
        parts = line.split("\t", 2)
        # 列数不足行はスキップします
        if len(parts) < 2:
            # 次行へ進みます
            continue
        # ファイル数を加算します
        file_count += 1
        # 追加行数が数値であれば合算します
        if parts[0].strip().isdigit():
            # 追加行数を加算します
            added_total += int(parts[0].strip())
        # 削除行数が数値であれば合算します
        if parts[1].strip().isdigit():
            # 削除行数を加算します
            deleted_total += int(parts[1].strip())
    # 集計結果文字列を返却します
    return f"{file_count} files (+{added_total} / -{deleted_total})"


# @spec FN-AUT-180 INT-AUT-180 buildLocalStackGuiItems
# プライマリ状態辞書のlocal_stack[]からGUI表示・公開可否判定用の層順スタック配列を構築する関数です
def build_local_stack_gui_items(
    repo_root: Path,
    state: Dict[str, Any],
    diff_runner: Optional[Callable[[Path, str, str], Any]] = None,
) -> List[Dict[str, Any]]:
    # 状態辞書からlocal_stack配列を取得します
    raw_stack = state.get("local_stack", []) if isinstance(state, dict) else []
    # 辞書要素のみ抽出します
    entries = [dict(x) for x in raw_stack if isinstance(x, dict)] if isinstance(raw_stack, list) else []
    # stack_index昇順で整列します
    entries.sort(key=lambda item: int(item.get("stack_index", 0) or 0))
    # 返却用配列を初期化します
    gui_items: List[Dict[str, Any]] = []
    # 各層を順番に整形します
    for idx, entry in enumerate(entries):
        # stack_indexを整数で取得します
        s_idx = int(entry.get("stack_index", idx) if entry.get("stack_index") is not None else idx)
        # 分岐元ブランチ名を取得します
        base_branch = str(entry.get("base_branch") or "main").strip()
        # 作業ブランチ名を取得します
        head_branch = str(entry.get("head_branch") or "").strip()
        # 分岐元SHAを取得します
        base_sha = str(entry.get("base_sha") or "").strip()
        # 先端SHAを取得します
        head_sha = str(entry.get("head_sha") or "").strip()
        # ステータス文字列を取得します
        st_val = str(entry.get("status") or "waiting_parent").strip()
        # 未解消HUMAN-CHECK配列を取得します
        hc_list = [dict(x) for x in (entry.get("human_checks") or []) if isinstance(x, dict)]
        # 解消済みHUMAN-CHECK履歴配列を取得します
        resolved_hc_list = [dict(x) for x in (entry.get("resolved_human_checks") or []) if isinstance(x, dict)]
        # Stage B最終レビュー要約を取得します
        sb_summary = dict(entry.get("stage_b_review_summary")) if isinstance(entry.get("stage_b_review_summary"), dict) else {}
        # 事前計算済みdiff_statがあれば採用し、無ければGitから計測します
        pre_diff = str(entry.get("diff_stat") or "").strip()
        # 事前計算値が無い場合のみ計測を試みます
        if pre_diff:
            # 事前値をマスクして採用します
            diff_stat = mask_sensitive_text(pre_diff)
        else:
            # 比較元参照を決定します
            b_ref = base_sha or base_branch
            # 比較先参照を決定します
            h_ref = head_sha or head_branch
            # 差分要約を計測します
            try:
                # 安全参照検証付きで差分集計を取得します
                diff_stat = _measure_stack_diff_stat(repo_root, b_ref, h_ref, diff_runner=diff_runner)
            except ValueError:
                # 不正参照名が含まれていた場合でもスナップショット全体を落とさず取得不可とします
                diff_stat = "取得不可"
        # 最下層かつ公開可能状態かつ未解消HC 0件の場合のみpublishableをTrueとします
        is_publishable = bool(
            idx == 0
            and s_idx == 0
            and base_branch == "main"
            and st_val == "ready_to_publish"
            and len(hc_list) == 0
        )
        # GUI向けスタック層辞書を追記します
        gui_items.append(
            {
                "stack_index": s_idx,
                "layer_number": idx + 1,
                "issue_number": int(entry.get("issue_number", 0) or 0),
                "pbi_id": str(entry.get("pbi_id") or ""),
                "head_branch": head_branch,
                "base_branch": base_branch,
                "base_sha": base_sha,
                "head_sha": head_sha,
                "status": st_val,
                "publishable": is_publishable,
                "diff_stat": diff_stat,
                "dod_summary": str(entry.get("dod_summary") or "PASS"),
                "stage_b_review_summary": sb_summary,
                "human_checks": hc_list,
                "resolved_human_checks": resolved_hc_list,
                "pr_draft_path": str(entry.get("pr_draft_path") or ""),
                "created_at_jst": str(entry.get("created_at_jst") or ""),
            }
        )
    # 全体サニタイズした配列を返却します
    return sanitize_payload(gui_items)


# @spec FN-AUT-181 INT-AUT-181 getLocalStackDiffPayload
# 指定Issue番号のローカルスタック層についてマスク済みDiff・変更ファイル・レビュー情報・非汚染完了コメントプレビューを返す関数です
def get_local_stack_diff_payload(
    repo_root: Path,
    issue_number: int,
    state_json_path: Optional[Path] = None,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # Issue番号が正の整数であることを検証します
    if isinstance(issue_number, bool) or not isinstance(issue_number, int) or issue_number <= 0:
        # 不正Issue番号エラーを送出します
        raise ValueError("[ERR-VAL-006] issue_number は正の整数で指定してください。")
    # 統合設定を読み込みます
    cfg = load_gui_config(repo_root)
    # 状態JSONファイルパスをrepositories[]正本から安全解決します
    resolved_state_path = resolve_active_state_file_path(
        repo_root=repo_root,
        cfg=cfg,
        state_json_path=state_json_path,
    )
    # 状態JSONを読み込みます
    curr_state = _load_state_file(resolved_state_path)
    # GUI用スタック配列を構築します
    gui_items = build_local_stack_gui_items(repo_root=repo_root, state=curr_state)
    # 一致するIssue番号の層を探索します
    target_entry: Optional[Dict[str, Any]] = None
    # 各層を走査します
    for item in gui_items:
        # Issue番号が一致した場合
        if int(item.get("issue_number", 0)) == issue_number:
            # 対象層を確定します
            target_entry = item
            # 探索を終了します
            break
    # 対象が見つからない場合は404リソース不在エラーを送出します
    if target_entry is None:
        # 不在エラーを送出します
        raise FileNotFoundError(f"[ERR-NOT-002] Issue #{issue_number} は local_stack[] に登録されていません。")

    # 比較元・比較先Git参照を先頭ハイフン注入検査付きで解決します
    raw_base_ref = str(target_entry.get("base_sha") or target_entry.get("base_branch") or "main").strip()
    # 比較先Git参照を取得します
    raw_head_ref = str(target_entry.get("head_sha") or target_entry.get("head_branch") or "").strip()
    # 安全検証を実行します（先頭ハイフン等はERR-VAL-006送出）
    safe_base_ref = _validate_safe_git_ref(raw_base_ref, "base_ref")
    # 比較先参照も検証します
    safe_head_ref = _validate_safe_git_ref(raw_head_ref, "head_ref")

    # PBI相対パスおよびタイトルを解決して非汚染完了コメントプレビューを生成します
    pbi_id = str(target_entry.get("pbi_id") or f"PBI-{issue_number:03d}")
    # done/配下のPBIファイルを優先探索します
    done_cands = sorted((repo_root / "docs" / "backlog" / "done").glob(f"{pbi_id}*.md")) if (repo_root / "docs" / "backlog" / "done").is_dir() else []
    # in_progress/配下も候補とします
    prog_cands = sorted((repo_root / "docs" / "backlog" / "in_progress").glob(f"{pbi_id}*.md")) if (repo_root / "docs" / "backlog" / "in_progress").is_dir() else []
    # 見つかったPBI相対パスを採用します
    pbi_cands = done_cands or prog_cands
    # デフォルトPBI相対パスを構築します
    pbi_rel_path = (
        pbi_cands[0].resolve().relative_to(repo_root.resolve()).as_posix()
        if pbi_cands
        else f"docs/backlog/done/{pbi_id}.md"
    )
    # 既定タイトルを初期化します
    issue_title = f"{pbi_id} の実装・検証完了"
    # PBI実在時はタイトルを抽出します
    if pbi_cands:
        # PBI見出しタイトルを抽出します
        m_title = re.search(r'^title:\s*"?([^"\r\n]+)"?', pbi_cands[0].read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
        # 取得できた場合のみ上書きします
        if m_title and m_title.group(1).strip():
            # タイトルを更新します
            issue_title = m_title.group(1).strip()
    # ブランチ種別プレフィックスを解決します
    branch_prefix = str(target_entry.get("head_branch") or "feat/").split("/", 1)[0].strip().lower()
    # Stage Bレビュー要約辞書を取得します
    sb_summary = target_entry.get("stage_b_review_summary") if isinstance(target_entry.get("stage_b_review_summary"), dict) else {}
    # 4区分件数サマリー文字列を整形します
    sb_counts_str = (
        f"MUST: {int(sb_summary.get('must_count', 0) or 0)}件 / "
        f"HUMAN-CHECK: {int(sb_summary.get('human_check_count', 0) or 0)}件 / "
        f"SHOULD: {int(sb_summary.get('should_count', 0) or 0)}件 / "
        f"NITS: {int(sb_summary.get('nits_count', 0) or 0)}件"
    )
    # 作業ツリーへ書き出さない純粋文字列関数で完了コメントプレビューを生成します
    completion_preview = mask_sensitive_text(
        build_issue_completion_comment_text(
            repo_root=repo_root,
            issue_info={"issue_number": issue_number, "title": issue_title, "branch_type": branch_prefix},
            pbi_id=pbi_id,
            pbi_rel_path=pbi_rel_path,
            pr_number="N/A (ローカルSquash公開予定)",
            published_commit_sha="PREVIEW_PENDING_SQUASH",
            target_branch="main",
            stage_b_review_decision=str(sb_summary.get("decision") or "PASS"),
            stage_b_review_counts=sb_counts_str,
        )
    )

    # 差分応答フィールドを初期化します
    diff_available = False
    # 変更ファイル統計一覧を初期化します
    files_list: List[Dict[str, Any]] = []
    # ファイル件数超過フラグを初期化します
    files_truncated = False
    # 統合Diffテキストを初期化します
    diff_text = ""
    # Diffサイズ超過フラグを初期化します
    diff_truncated = False
    # Diff総行数・総バイト数を初期化します
    total_diff_lines = 0
    # 総バイト数です
    total_diff_bytes = 0
    # 取得不可時の理由文字列を初期化します
    unavailable_reason = ""

    # .git存在またはモックランナー指定時のみローカル差分取得を実行します
    if (git_runner is not None or (repo_root / ".git").exists()) and safe_base_ref and safe_head_ref:
        # 変更ファイル一覧をgit diff --numstatで取得します
        num_res = _run_stack_diff_git(
            repo_root,
            ["diff", "--numstat", f"{safe_base_ref}..{safe_head_ref}", "--"],
            git_runner=git_runner,
        )
        # numstat取得に成功した場合
        if num_res["returncode"] == 0:
            # テキストファイル一覧（バイナリ除外後のgit diff取得用）を収集します
            parsed_count = 0
            # 全numstat行の追加・削除行数合計を保持します（200件超過時も正確な合算を表示するため）
            total_add_all = 0
            # 全numstat行の削除行数合計を保持します
            total_del_all = 0
            # 各行を解析します
            for ln in str(num_res["stdout"]).splitlines():
                # 空行はスキップします
                if not ln.strip():
                    # 次行へ進みます
                    continue
                # タブ区切りで分割します
                parts = ln.split("\t", 2)
                # 3列未満は無視します
                if len(parts) < 3:
                    # 次行へ進みます
                    continue
                # バイナリ判定を行います
                is_bin = parts[0].strip() == "-" or parts[1].strip() == "-"
                # 追加行数を取得します
                add_cnt = int(parts[0].strip()) if parts[0].strip().isdigit() else 0
                # 削除行数を取得します
                del_cnt = int(parts[1].strip()) if parts[1].strip().isdigit() else 0
                # ファイルパスをマスクします
                safe_path = mask_sensitive_text(parts[2].strip())
                # 総ファイル数を加算します
                parsed_count += 1
                # 全ファイル分の追加行数を合算します
                total_add_all += add_cnt
                # 全ファイル分の削除行数を合算します
                total_del_all += del_cnt
                # 上限件数以内であれば配列へ追加します
                if len(files_list) < MAX_STACK_DIFF_FILES:
                    # ファイル項目辞書を追記します
                    files_list.append(
                        {
                            "path": safe_path,
                            "added": add_cnt,
                            "deleted": del_cnt,
                            "binary": is_bin,
                        }
                    )
                else:
                    # 件数上限超過フラグを立てます
                    files_truncated = True

            # 統合Diff本文を取得します
            raw_diff_res = _run_stack_diff_git(
                repo_root,
                ["diff", f"{safe_base_ref}..{safe_head_ref}", "--"],
                git_runner=git_runner,
            )
            # Diff本文取得に成功した場合
            if raw_diff_res["returncode"] == 0:
                # 取得成功フラグを立てます
                diff_available = True
                # Q-09サニタイズ済みの統合Diff文字列を取得します
                masked_full = mask_sensitive_text(str(raw_diff_res["stdout"]))
                # 行配列へ分割します
                all_lines = masked_full.splitlines()
                # 総行数を記録します
                total_diff_lines = len(all_lines)
                # 総バイト数を記録します
                total_diff_bytes = len(masked_full.encode("utf-8"))
                # 行数上限およびバイト数上限で安全に切り詰めます
                kept_lines: List[str] = []
                # 累積バイト数を初期化します
                acc_bytes = 0
                # 各行を順番に検査します
                for line in all_lines:
                    # 行数上限に到達した場合
                    if len(kept_lines) >= MAX_STACK_DIFF_LINES:
                        # 切り詰めフラグを立てて中断します
                        diff_truncated = True
                        # ループを終了します
                        break
                    # 行のUTF-8バイト長を算出します（改行1バイト分を含む）
                    ln_bytes = len((line + "\n").encode("utf-8"))
                    # バイト上限を超過する場合
                    if acc_bytes + ln_bytes > MAX_STACK_DIFF_BYTES:
                        # 切り詰めフラグを立てて中断します
                        diff_truncated = True
                        # ループを終了します
                        break
                    # 保持行リストへ追加します
                    kept_lines.append(line)
                    # 累積バイト数を更新します
                    acc_bytes += ln_bytes
                # 採用行を結合して統合Diff本文とします
                diff_text = "\n".join(kept_lines)
                # ファイル総数と全行ベースの増減サマリーを更新します
                target_entry["diff_stat"] = f"{parsed_count} files (+{total_add_all} / -{total_del_all})"
            else:
                # git diff失敗時は縮退理由を設定します
                unavailable_reason = mask_sensitive_text(raw_diff_res["stderr"].strip() or "git diff の取得に失敗しました。")
        else:
            # numstat失敗時は縮退理由を設定します
            unavailable_reason = mask_sensitive_text(num_res["stderr"].strip() or "git diff --numstat の取得に失敗しました。")
    else:
        # 非Gitまたは参照情報不足時の縮退理由を設定します
        unavailable_reason = "ローカルGitリポジトリまたはブランチ参照が利用できないため差分本文を省略しました。"

    # 構築したDAT-TYP-026応答辞書をサニタイズ返却します
    return sanitize_payload(
        {
            "entry": target_entry,
            "diff_available": diff_available,
            "diff_stat": str(target_entry.get("diff_stat") or "取得不可"),
            "files": files_list,
            "files_truncated": files_truncated,
            "diff_text": diff_text,
            "diff_truncated": diff_truncated,
            "total_diff_lines": total_diff_lines,
            "total_diff_bytes": total_diff_bytes,
            "unavailable_reason": unavailable_reason,
            "stage_b_review_summary": target_entry.get("stage_b_review_summary", {}),
            "human_checks": target_entry.get("human_checks", []),
            "resolved_human_checks": target_entry.get("resolved_human_checks", []),
            "completion_comment_preview": completion_preview,
        }
    )


# @spec FN-AUT-182 INT-AUT-182 executeLocalStackGuiAction
# 排他ロック制御下でGUIからの最下層Squash公開・HC解消・差し戻し破棄・手動Restackを実行する関数です
def execute_local_stack_gui_action(
    repo_root: Path,
    action: str,
    body_obj: Optional[Dict[str, Any]] = None,
    issue_number: Optional[int] = None,
    state_json_path: Optional[Path] = None,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    identity_fetcher: Optional[Callable[[], Tuple[str, Optional[int]]]] = None,
    github_token: Optional[str] = None,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 操作種別文字列を正規化します
    clean_action = str(action or "").strip().lower()
    # リクエストボディが辞書であることを確認します
    if body_obj is not None and not isinstance(body_obj, dict):
        # 構造不正エラーを送出します
        raise ValueError("[ERR-VAL-006] リクエストボディはJSONオブジェクトで指定してください。")
    # リクエスト辞書を取得します
    req = dict(body_obj or {})
    # 統合設定を読み込みます
    cfg = load_gui_config(repo_root)
    # 状態JSONファイルパスをrepositories[]正本から安全解決します
    resolved_state_path = resolve_active_state_file_path(
        repo_root=repo_root,
        cfg=cfg,
        repo_id=str(req.get("repo_id") or "").strip() or None,
        state_json_path=state_json_path,
    )
    # プロセス内排他ロックを非ブロッキングで取得します
    if not _STACK_ACTION_LOCK.acquire(blocking=False):
        # 並行操作競合エラー（409 ERR-VAL-007）を送出します
        raise RuntimeError("[ERR-VAL-007] 別のローカルスタック操作が進行中です。完了後に再実行してください。")
    # ロック解放を保証して各操作を実行します
    try:
        # クロスプロセス排他ロックで読込・更新・保存を直列化します
        with harness_file_lock(resolved_state_path.parent):
            # 最新状態ファイルを読み込みます
            curr_state = _load_state_file(resolved_state_path)
            # 1. 最下層スタックのローカルSquash公開操作
            if clean_action == "publish-bottom":
                # 確認ダイアログ通過フラグ（confirmed: true）を必須検証します
                if req.get("confirmed") is not True:
                    # 確認フラグ欠落エラーを送出します
                    raise ValueError("[ERR-VAL-006] 最下層スタック公開には confirmed: true の明示確認が必須です。")
                # スタック配列を取得します
                local_stack = curr_state.get("local_stack", []) if isinstance(curr_state.get("local_stack"), list) else []
                # スタックが空の場合は拒否します
                if not local_stack:
                    # 空スタックエラーを送出します
                    raise ValueError("[ERR-VAL-006] 公開対象のスタックエントリが local_stack[] に存在しません。")
                # 最下層エントリを取得します
                bottom = local_stack[0] if isinstance(local_stack[0], dict) else {}
                # 対象Issue番号がリクエスト指定された場合は最下層との一致を強制検証します
                req_issue = req.get("issue_number")
                # 指定がある場合
                if req_issue is not None:
                    # 真偽値または非整数を拒否します
                    if isinstance(req_issue, bool) or not isinstance(req_issue, int) or req_issue <= 0:
                        # 不正Issue番号エラーを送出します
                        raise ValueError("[ERR-VAL-006] issue_number は正の整数で指定してください。")
                    # 最下層以外のIssueが指定された場合はAPI層でも確実に拒否します
                    if int(bottom.get("issue_number", 0)) != req_issue:
                        # 非最下層公開拒否エラーを送出します
                        raise ValueError(
                            f"[ERR-VAL-006] Issue #{req_issue} は最下層スタック（Layer 1: Issue #{bottom.get('issue_number')}）ではないため公開できません。"
                        )
                # 対象ブランチ名がリクエスト指定された場合も最下層との一致を検証します
                req_branch = str(req.get("head_branch") or "").strip()
                # 指定がある場合
                if req_branch and str(bottom.get("head_branch") or "").strip() != req_branch:
                    # ブランチ不一致非最下層拒否エラーを送出します
                    raise ValueError("[ERR-VAL-006] 指定された head_branch は最下層スタックと一致しません。")
                # 公開設定フラグを取得します
                sync_main = bool(req.get("sync_origin_main", cfg.get("daemon", {}).get("sync_origin_main", True)))
                # #59公開エンジンを呼び出してSquash公開・完了コメント投稿・自動Restackを実行します
                pub_res = publish_bottom_stack_branch(
                    repo_root=repo_root,
                    state=curr_state,
                    state_json_path=resolved_state_path,
                    sync_origin_main=sync_main,
                    git_runner=git_runner,
                    urlopen_fn=urlopen_fn,
                    identity_fetcher=identity_fetcher,
                    github_token=github_token,
                    now_jst=now_jst,
                    verbose=False,
                )
                # SSE購読者へ状態変化を即時配信します
                notify_sse_subscribers()
                # Restack結果を取得します
                restack_res = pub_res.get("restack_result", {}) if isinstance(pub_res.get("restack_result"), dict) else {}
                # 結果ステータスを決定します
                res_status = "CONFLICT" if restack_res.get("status") == "CONFLICT" else "PUBLISHED"
                # 更新後のGUI用スタック一覧を再構築します
                updated_stack = build_local_stack_gui_items(repo_root=repo_root, state=curr_state)
                # 応答辞書をサニタイズ返却します
                return sanitize_payload(
                    {
                        "action": "publish-bottom",
                        "status": res_status,
                        "issue_number": int(pub_res.get("issue_number", 0) or 0),
                        "published_sha": str(pub_res.get("published_sha") or ""),
                        "comment_posted": bool(pub_res.get("comment_posted", False)),
                        "issue_closed": bool(pub_res.get("issue_closed", False)),
                        "restack_result": restack_res,
                        "local_stack": updated_stack,
                        "stack_head_branch": str(pub_res.get("stack_head_branch") or curr_state.get("stack_head_branch") or ""),
                        "message": (
                            f"Issue #{pub_res.get('issue_number')} を main へ公開しました（上位Restack競合検知）。"
                            if res_status == "CONFLICT"
                            else f"Issue #{pub_res.get('issue_number')} を main へ Squash 公開しました。"
                        ),
                    }
                )

            # 2. HUMAN-CHECK 解消操作
            if clean_action == "resolve-review":
                # 対象Issue番号を解決・検証します
                target_issue = issue_number if issue_number is not None else req.get("issue_number")
                # 正の整数であることを確認します
                if isinstance(target_issue, bool) or not isinstance(target_issue, int) or target_issue <= 0:
                    # 不正Issue番号エラーを送出します
                    raise ValueError("[ERR-VAL-006] resolve-review には正の整数 issue_number が必須です。")
                # 個別HC ID集合を構築します
                raw_hc_ids = req.get("hc_ids")
                # 指定がある場合は配列型であることを厳格検証します（非リスト型はサイレント全解消を防止）
                if raw_hc_ids is not None and not isinstance(raw_hc_ids, list):
                    # 不正型エラーを送出します
                    raise ValueError("[ERR-VAL-006] hc_ids は文字列配列で指定してください。")
                # 有効なHC ID集合へ正規化します
                hc_id_set = (
                    {str(x).strip() for x in raw_hc_ids if str(x).strip()}
                    if isinstance(raw_hc_ids, list) and raw_hc_ids
                    else None
                )
                # 解消理由ノートを取得します
                note = mask_sensitive_text(str(req.get("resolution_note") or "GUIの日報ドロワーから確認・承認解消済み")).strip()
                # 解消関数を実行します（対象不在時はValueError送出）
                try:
                    # 対象層のHCをresolved_human_checksへ分離遷移させます
                    res_hc = resolve_stacked_branch_human_checks(
                        state=curr_state,
                        issue_number=target_issue,
                        resolution_note=note,
                        now_jst=now_jst,
                        hc_ids=hc_id_set,
                    )
                except ValueError as exc:
                    # 対象不在メッセージの場合は404 FileNotFoundErrorへ変換します
                    if "存在しません" in str(exc):
                        # リソース不在エラーを送出します
                        raise FileNotFoundError(f"[ERR-NOT-002] Issue #{target_issue} は local_stack[] に存在しません。") from exc
                    # その他の検証エラーはそのまま送出します
                    raise
                # 解消済み履歴とトップレベル状態・resolved_hc_ids・approved_idsをSSOT正規化で整合させます
                entry_after_hc = res_hc.get("entry", {}) if isinstance(res_hc.get("entry"), dict) else {}
                # 状態辞書全体を正規化して重複排除・ソート・pending_escalations整合を保証します
                curr_state = normalize_daemon_state(curr_state)
                # 更新状態を原子的保存します
                _atomic_write_json(resolved_state_path, curr_state)
                # SSE購読者へ通知します
                notify_sse_subscribers()
                # 更新後GUIスタック配列を取得します
                updated_stack = build_local_stack_gui_items(repo_root=repo_root, state=curr_state)
                # 遷移後ステータス文字列を取得します
                new_entry_st = str(res_hc.get("new_entry_status") or entry_after_hc.get("status") or "")
                # 応答辞書をサニタイズ返却します
                return sanitize_payload(
                    {
                        "action": "resolve-review",
                        "status": "RESOLVED",
                        "issue_number": target_issue,
                        "resolved_count": int(res_hc.get("resolved_count", 0) or 0),
                        "new_entry_status": new_entry_st,
                        "local_stack": updated_stack,
                        "stack_head_branch": str(curr_state.get("stack_head_branch") or ""),
                        "message": f"Issue #{target_issue} の HUMAN-CHECK を解消しました（状態: {new_entry_st}）。",
                    }
                )

            # 3. 差し戻し・破棄（Drop）操作
            if clean_action == "drop":
                # 対象Issue番号を解決・検証します
                target_issue = issue_number if issue_number is not None else req.get("issue_number")
                # 正の整数であることを確認します
                if isinstance(target_issue, bool) or not isinstance(target_issue, int) or target_issue <= 0:
                    # 不正Issue番号エラーを送出します
                    raise ValueError("[ERR-VAL-006] drop には正の整数 issue_number が必須です。")
                # 確認ダイアログ通過フラグを必須検証します
                if req.get("confirmed") is not True:
                    # 確認フラグ欠落エラーを送出します
                    raise ValueError("[ERR-VAL-006] 差し戻し・破棄には confirmed: true の明示確認が必須です。")
                # 対象Issueがlocal_stack[]に存在するか事前確認します
                local_stack = curr_state.get("local_stack", []) if isinstance(curr_state.get("local_stack"), list) else []
                # 該当エントリを検索します
                matched_entry = next(
                    (x for x in local_stack if isinstance(x, dict) and int(x.get("issue_number", 0) or 0) == target_issue),
                    None,
                )
                # 存在しない場合は404を送出します
                if matched_entry is None:
                    # 不在エラーを送出します
                    raise FileNotFoundError(f"[ERR-NOT-002] Issue #{target_issue} は local_stack[] に存在しません。")
                # ローカル削除フラグ（既定False: 隔離退避のみ）をブール値で取得します
                delete_branch = bool(req.get("delete_branch", False))
                # 差し戻し理由をマスク取得します
                reason = mask_sensitive_text(str(req.get("reason") or "GUIから差し戻し・隔離")).strip()
                # Drop・後続再スタック関数を実行します
                drop_res = drop_and_restack_branch(
                    repo_root=repo_root,
                    state=curr_state,
                    issue_number=target_issue,
                    delete_branch=delete_branch,
                    reason=reason,
                    state_json_path=None,
                    git_runner=git_runner,
                    verbose=False,
                    now_jst=now_jst,
                )
                # 差し戻しマーク指定時はrejected_idsへも記録します
                if bool(req.get("mark_rejected", False)):
                    # 対象PBI IDまたはIssue番号トークンを作成します
                    rej_tok = str(matched_entry.get("pbi_id") or f"#{target_issue}")
                    # 未登録ならrejected_idsへ追記します
                    if rej_tok not in curr_state.get("rejected_ids", []):
                        # 差し戻し配列へ追加します
                        curr_state.setdefault("rejected_ids", []).append(rej_tok)
                # 更新状態を原子的保存します
                _atomic_write_json(resolved_state_path, curr_state)
                # SSE購読者へ通知します
                notify_sse_subscribers()
                # 更新後GUIスタック配列を取得します
                updated_stack = build_local_stack_gui_items(repo_root=repo_root, state=curr_state)
                # 応答辞書をサニタイズ返却します
                return sanitize_payload(
                    {
                        "action": "drop",
                        "status": str(drop_res.get("status") or "DROPPED"),
                        "issue_number": target_issue,
                        "deleted_branch": bool(drop_res.get("deleted_branch", False)),
                        "restack_result": drop_res.get("restack_result", {}),
                        "local_stack": updated_stack,
                        "stack_head_branch": str(drop_res.get("stack_head_branch") or curr_state.get("stack_head_branch") or ""),
                        "message": (
                            f"Issue #{target_issue} をスタックから除外し、ローカルブランチを削除しました。"
                            if drop_res.get("deleted_branch")
                            else f"Issue #{target_issue} をスタックから除外し、隔離退避しました。"
                        ),
                    }
                )

            # 4. 手動Restack操作
            if clean_action == "restack":
                # 開始インデックスを取得・検証します
                raw_start = req.get("start_index", 0)
                # 非負整数であることを確認します
                if isinstance(raw_start, bool) or not isinstance(raw_start, int) or raw_start < 0:
                    # 不正インデックスエラーを送出します
                    raise ValueError("[ERR-VAL-006] start_index は 0 以上の整数で指定してください。")
                # 手動連鎖Restackを実行します
                restack_res = restack_upper_stack_branches(
                    repo_root=repo_root,
                    state=curr_state,
                    new_root_base_branch="main",
                    start_index=raw_start,
                    state_json_path=resolved_state_path,
                    git_runner=git_runner,
                    verbose=False,
                    now_jst=now_jst,
                )
                # SSE購読者へ通知します
                notify_sse_subscribers()
                # 更新後GUIスタック配列を取得します
                updated_stack = build_local_stack_gui_items(repo_root=repo_root, state=curr_state)
                # 応答辞書をサニタイズ返却します
                return sanitize_payload(
                    {
                        "action": "restack",
                        "status": str(restack_res.get("status") or "RESTACKED"),
                        "rebased_branches": restack_res.get("rebased_branches", []),
                        "conflict_branch": str(restack_res.get("conflict_branch") or ""),
                        "restack_result": restack_res,
                        "local_stack": updated_stack,
                        "stack_head_branch": str(restack_res.get("stack_head_branch") or curr_state.get("stack_head_branch") or ""),
                        "message": (
                            f"Restack 中に競合が発生したため中止しました: {restack_res.get('conflict_branch')}"
                            if restack_res.get("status") == "CONFLICT"
                            else "ローカルスタックの Restack を完了しました。"
                        ),
                    }
                )

            # 未定義の操作種別時は入力エラーを送出します
            raise ValueError(f"[ERR-VAL-006] 未対応のスタック操作種別です: {clean_action}")
    finally:
        # 例外有無にかかわらず排他ロックを必ず解放します
        _STACK_ACTION_LOCK.release()


# @spec FN-AUT-050 INT-AUT-048 resolveReportFilePath
# report_id の書式検証と許可ディレクトリ配下の実ファイルパス解決を行う補助関数です
def _resolve_report_file_path(repo_root: Path, report_id: str) -> Path:
    # 前後空白を除去してID文字列を取得します
    clean_id = str(report_id or "").strip()
    # ID正規表現に合致しない場合はパストラバーサルまたは不正入力として ERR-VAL-006 を送出します
    m = REPORT_ID_RE.match(clean_id)
    # 不正IDの場合は例外送出します
    if not m:
        # 入力検証エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正なレポートID形式です: {clean_id}")

    # 統合設定から日報および週報の許可出力ディレクトリを安全解決します
    cfg = load_gui_config(repo_root)
    # 日報ID（DR-YYYYMMDD-AM|MD|PM）の場合
    if m.group(1):
        # 許可日報出力ディレクトリをリポジトリ境界検証付きで解決します
        daily_dir = resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=cfg.get("daily_report", {}).get("output_dir"),
            default_rel_path="docs/reports/daily",
        )
        # 年月日文字列を構築します
        date_str = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
        # スロット文字列を取得します
        slot_name = DAILY_SLOT_MAP[m.group(4)][0]
        # 想定日報ファイルパスを構築します
        cand = (daily_dir / f"{date_str}_{slot_name}.md").resolve()
        # 許可ディレクトリ配下であることを保証します
        if not cand.is_relative_to(daily_dir):
            # パス逸脱エラーを送出します
            raise ValueError("[ERR-VAL-006] レポート参照パスが許可ディレクトリ外です。")
        # 実在すれば返却します
        if cand.is_file():
            # 日報ファイルパスを返却します
            return cand
        # ファイル名一致が無い場合も設定日報ディレクトリ配下の Frontmatter 走査で補完探索します
        if daily_dir.is_dir():
            # 各Markdownファイルを走査します
            for f_item in sorted(daily_dir.glob("*.md")):
                # 実ファイルパスを正規化して境界検査します
                resolved_item = f_item.resolve()
                # 許可ディレクトリ内かつ Frontmatter 内の report_id 一致を確認します
                if resolved_item.is_relative_to(daily_dir) and f'report_id: "{clean_id}"' in resolved_item.read_text(encoding="utf-8", errors="replace"):
                    # 一致ファイルを返却します
                    return resolved_item
        # 見つからない場合はリソース不在エラーを送出します
        raise FileNotFoundError(f"[ERR-NOT-002] 指定された日報ファイルが見つかりません: {clean_id}")

    # 週報ID（WR-YYYY-Wnn）の場合の許可週報出力ディレクトリを安全解決します
    weekly_dir = resolve_configured_repo_path(
        repo_root=repo_root,
        configured_path=cfg.get("weekly_report", {}).get("output_dir"),
        default_rel_path="docs/reports/weekly",
    )
    # 年週文字列を取得します
    year_week = m.group(5)
    # 想定週報ファイルパスを構築します
    cand = (weekly_dir / f"{year_week}_weekly_report.md").resolve()
    # 許可ディレクトリ配下であることを保証します
    if not cand.is_relative_to(weekly_dir):
        # パス逸脱エラーを送出します
        raise ValueError("[ERR-VAL-006] レポート参照パスが許可ディレクトリ外です。")
    # 実在すれば返却します
    if cand.is_file():
        # 週報ファイルパスを返却します
        return cand
    # Frontmatter走査による補完探索を実行します
    if weekly_dir.is_dir():
        # 各Markdownファイルを走査します
        for f_item in sorted(weekly_dir.glob("*.md")):
            # 実ファイルパスを正規化して境界検査します
            resolved_item = f_item.resolve()
            # 許可ディレクトリ内かつ Frontmatter 内の report_id 一致を確認します
            if resolved_item.is_relative_to(weekly_dir) and f'report_id: "{clean_id}"' in resolved_item.read_text(encoding="utf-8", errors="replace"):
                # 一致ファイルを返却します
                return resolved_item
    # 見つからない場合はリソース不在エラーを送出します
    raise FileNotFoundError(f"[ERR-NOT-002] 指定された週報ファイルが見つかりません: {clean_id}")


# @spec FN-AUT-051 INT-AUT-049 atomicWriteText
# Markdownファイルを一時ファイル置換で原子的にUTF-8保存する補助関数です
def _atomic_write_text(target_path: Path, text: str) -> None:
    # 親ディレクトリを作成します
    target_path.parent.mkdir(parents=True, exist_ok=True)
    # 一時ファイルを同一ディレクトリへ作成します
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".md", dir=str(target_path.parent))
    # Pathオブジェクトを生成します
    tmp_path = Path(tmp_name)
    # 安全に書き込み・置換を実行します
    try:
        # テキストをUTF-8で書き込みます
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            # 本文を出力します
            handle.write(text)
        # 一時ファイルを対象パスへ置換します
        os.replace(str(tmp_path), str(target_path))
    except Exception:
        # 例外発生時は一時ファイルを除去します
        if tmp_path.exists():
            # ファイルを削除します
            tmp_path.unlink(missing_ok=True)
        # 例外を呼び出し元へ伝播します
        raise


# @spec FN-AUT-009 INT-AUT-005 appendReportReplyAndSyncState
# 日報・週報Markdownのコメント欄へGUI返答を追記保存しdaemon_state.jsonへ即時同期する関数です
def append_report_reply_and_sync_state(
    repo_root: Path,
    report_id: str,
    comment_text: str,
    state_json_path: Optional[Path] = None,
    author: str = "ROLE-MAINTAINER",
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 入力テキストを正規化しマスク処理を適用します
    clean_comment = mask_sensitive_text(str(comment_text or "")).strip()
    # 空コメントは入力検証違反（ERR-VAL-006）として拒否します
    if not clean_comment:
        # 入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] 返答コメント本文が空です。")

    # 対象レポートファイルパスを厳格検証付きで解決します
    report_path = _resolve_report_file_path(repo_root=repo_root, report_id=report_id)
    # カスタム output_dir 名利用時の誤判定を防ぐため report_id プレフィックスで種別（日報 / 週報）を判定します
    r_type = "daily" if str(report_id or "").strip().startswith("DR-") else "weekly"

    # 基準JST現在時刻と時刻表示文字列を構築します
    current_dt = now_jst or datetime.now(JST)
    # 日本語タイムスタンプ文字列を生成します
    ts_disp = current_dt.strftime("%Y-%m-%d %H:%M JST")
    # ISO8601タイムスタンプ文字列を生成します
    ts_iso = current_dt.isoformat(timespec="seconds")
    # コメント内の改行を単一行表記へ整えます
    single_line_comment = " / ".join(line.strip() for line in clean_comment.splitlines() if line.strip())
    # 追記するMarkdown行を構築します
    reply_line = f"- **[{ts_disp} | GUI返答 ({mask_sensitive_text(author)})]:** {single_line_comment}"

    # 現在のレポートMarkdown本文を読み込みます
    original_md = report_path.read_text(encoding="utf-8")
    # コメント記入欄セクションの文字オフセット範囲を特定します（本文引用の誤置換を防止）
    section_span = find_feedback_section_span(original_md)
    # コメント記入欄セクションが存在する場合はセクション内限定で置換・追記します
    if section_span is not None:
        # セクション前・セクション本体・セクション後へ分割します
        head_md = original_md[:section_span[0]]
        # セクション本体文字列です
        sec_md = original_md[section_span[0]:section_span[1]]
        # 後続章文字列です
        tail_md = original_md[section_span[1]:]
        # 置換優先順序（自種別優先、不在時は他種別フォールバックで元ラベル保持）を構築します
        candidate_types = [r_type, *(rt for rt in REPORT_FEEDBACK_LABELS if rt != r_type)]
        # 置換済みフラグを初期化します
        replaced = False
        # 候補種別ごとにセクション内の未記入マーカー行を探索します
        for cand_type in candidate_types:
            # 対象種別の正規未記入マーカー行を取得します
            cand_unfilled = get_unfilled_feedback_marker(cand_type)
            # セクション内に未記入マーカー行が含まれていれば元ラベルを保持して置換します
            if cand_unfilled in sec_md:
                # 対象種別の記録済み見出し行を取得します
                cand_filled = get_filled_feedback_marker(cand_type)
                # 未記入マーカーを1回だけ置換し直下へGUI返答行を挿入します
                sec_md = sec_md.replace(cand_unfilled, f"{cand_filled}\n{reply_line}", 1)
                # 置換済みフラグを立てます
                replaced = True
                # 探索を終了します
                break
        # 未記入マーカーが残っていない場合（2回目以降の返答）はセクション終端直前へ追記します
        if not replaced:
            # セクション末尾余白を除去します
            sec_trimmed = sec_md.rstrip()
            # 既存行がある場合は改行して追記し、空セクションの場合は返答行のみ配置します
            sec_md = f"{sec_trimmed}\n{reply_line}\n" if sec_trimmed else f"{reply_line}\n"
            # 後続セクションがある場合は見出し前に空行を補います
            if tail_md:
                # セクション間空行を追記します
                sec_md = f"{sec_md}\n"
        # 分割した全文を再結合します
        updated_md = f"{head_md}{sec_md}{tail_md}"
    else:
        # 既存テンプレート等でセクション自体が無い場合は末尾へ見出しと返答行を追加します
        section_title = "## 5. メンテナーコメント記入欄 (Maintainer Feedback)" if r_type == "daily" else "## 6. メンテナー・マネジメントコメント記入欄 (Maintainer Feedback)"
        # セクション見出しと返答行を末尾へ追加します
        updated_md = f"{original_md.rstrip()}\n\n{section_title}\n{reply_line}\n"
    # 末尾改行が欠けている場合のみ補完します
    if not updated_md.endswith("\n"):
        # 末尾改行を保証します
        updated_md = updated_md + "\n"
    # 対象Markdownファイルへ原子的に書き戻します
    _atomic_write_text(report_path, updated_md)

    # daemon_state.json パスを解決します
    cfg = load_gui_config(repo_root)
    # 状態ファイルパスを明示指定優先・未指定時はrepositories[]正本から境界検証付きで解決します
    resolved_state_path = resolve_active_state_file_path(
        repo_root=repo_root,
        cfg=cfg,
        state_json_path=state_json_path,
    )
    # クロスプロセス排他ロック下で読込・更新・原子的保存を実行します
    with harness_file_lock(resolved_state_path.parent):
        # 既存状態を読み込みます
        curr_state = _load_state_file(resolved_state_path)

        # 返答本文に指示ディレクティブタグが含まれるか抽出します
        directives = DIRECTIVE_TAG_RE.findall(clean_comment)
        # 指示タグが含まれる場合のみ状態管理配列を更新します
        if directives:
            # 既存のフィードバック解析ロジックをレポートファイル名単位のsource_id付きで適用します
            curr_state = apply_maintainer_feedback(clean_comment, curr_state, source_id=report_path.name)
            # 再正規化します
            curr_state = normalize_daemon_state(curr_state)

        # レポート返答メタデータを report_replies へ記録します
        curr_state["report_replies"][report_id] = {
            "reply_status": "replied",
            "replied_at_jst": ts_iso,
            "author": mask_sensitive_text(author),
            "comment_text": clean_comment,
            "directives": directives,
        }
        # 最終更新JST時刻を更新します
        curr_state["last_updated_at_jst"] = ts_iso
        # 更新後の状態を原子的に永続化します
        _atomic_write_json(resolved_state_path, sanitize_payload(curr_state))

    # SSE購読者へ状態変更を即時通知します
    notify_sse_subscribers()

    # 解析済みレポート詳細を構築して返却します
    parsed_after = _parse_report_file(report_path, repo_root, r_type, curr_state)
    # reply_payload 情報を補完して返却します
    parsed_after["reply_payload"] = {
        "comment_text": clean_comment,
        "directives": directives,
        "directives_applied": bool(directives),
        "synced_state": {
            "approved_ids": curr_state["approved_ids"],
            "rejected_ids": curr_state["rejected_ids"],
            "priority_order": curr_state["priority_order"],
            "restack_requests": curr_state.get("restack_requests", []),
            "drop_stack_targets": curr_state.get("drop_stack_targets", []),
            "resolved_hc_ids": curr_state.get("resolved_hc_ids", []),
        },
    }
    # サニタイズ済み結果を返却します
    return sanitize_payload(parsed_after)


# @spec FN-AUT-052 INT-AUT-050 jsonResponse
# JSONエラーレスポンスバイト列とステータスを構築する補助関数です
def _json_response(status_code: int, payload: Any) -> Tuple[int, str, bytes, Dict[str, str]]:
    # ペイロード全体をサニタイズしてUTF-8 JSONバイト列へ変換します
    body = json.dumps(sanitize_payload(payload), ensure_ascii=False, indent=2).encode("utf-8")
    # 標準セキュリティヘッダを付与して返却します
    return (
        status_code,
        "application/json; charset=utf-8",
        body,
        {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
        },
    )


# @spec FN-AUT-053 INT-AUT-051 updateRepositoriesConfig
# リポジトリ設定およびdaemon全体ポリシー（PUT /api/v1/config/repositories）を検証・保存する補助関数です
def _update_repositories_config(
    repo_root: Path,
    body_obj: Any,
    state_json_path: Optional[Path] = None,
) -> Dict[str, Any]:
    # ペイロードが辞書でないか repositories リストを含まない場合は検証エラーとします
    if not isinstance(body_obj, dict) or not isinstance(body_obj.get("repositories"), list) or not body_obj["repositories"]:
        # ERR-VAL-006 エラーを送出します
        raise ValueError("[ERR-VAL-006] repositories 配列は1件以上のオブジェクト配列である必要があります。")

    # 既存設定ファイル全体を読み込みます
    full_cfg = load_gui_config(repo_root)
    # 既存daemonセクションを取得します
    existing_daemon = full_cfg.get("daemon", {})
    # 任意の daemon 設定オブジェクトが渡された場合は型を検証します
    raw_daemon_patch = body_obj.get("daemon")
    # daemon キーが存在するのに辞書型でない場合は拒否します
    if raw_daemon_patch is not None and not isinstance(raw_daemon_patch, dict):
        # 構造違反エラーを送出します
        raise ValueError("[ERR-VAL-006] daemon 設定はJSONオブジェクトで指定してください。")
    # 辞書として取り出します
    daemon_patch: Dict[str, Any] = raw_daemon_patch if isinstance(raw_daemon_patch, dict) else {}

    # ブランチ戦略を取得・検証します（daemon配下またはトップレベル指定を受け付け、明示指定時の空文字も厳格拒否します）
    has_daemon_bs = "branch_strategy" in daemon_patch
    # トップレベルでの branch_strategy 指定有無を確認します
    has_top_bs = "branch_strategy" in body_obj
    # 両方が指定された場合は値の競合がないか検査します
    if has_daemon_bs and has_top_bs and daemon_patch.get("branch_strategy") != body_obj.get("branch_strategy"):
        # 指定値の矛盾エラーを送出します
        raise ValueError("[ERR-VAL-006] daemon.branch_strategy とトップレベル branch_strategy の指定値が競合しています。")
    # いずれかが指定された場合は厳格検証を実行します
    if has_daemon_bs or has_top_bs:
        # 指定された戦略文字列を取得します
        raw_strategy = daemon_patch.get("branch_strategy") if has_daemon_bs else body_obj.get("branch_strategy")
        # 文字列型かつ非空であることを必須検証します
        if not isinstance(raw_strategy, str) or not raw_strategy.strip():
            # 未指定・空文字違反エラーを送出します
            raise ValueError(
                f"[ERR-VAL-006] branch_strategy は {list(ALLOWED_BRANCH_STRATEGIES)} のいずれかを文字列で指定してください。"
            )
        # ホワイトリスト検証関数で正規化します
        target_branch_strategy = validate_branch_strategy_and_concurrency(
            branch_strategy=raw_strategy.strip(),
            max_concurrent_issues=1,
        )
    else:
        # 省略時は既存設定ファイル上の戦略を引き継ぎます
        existing_strategy = str(existing_daemon.get("branch_strategy", "local_stacked") or "local_stacked").strip()
        # 既存設定の戦略を正規化します
        target_branch_strategy = validate_branch_strategy_and_concurrency(
            branch_strategy=existing_strategy,
            max_concurrent_issues=1,
        )

    # ポーリング間隔秒数を取得・検証します（daemon配下またはトップレベル指定を受け付けます）
    has_daemon_poll = "poll_interval_seconds" in daemon_patch
    # トップレベルでの poll_interval_seconds 指定有無を確認します
    has_top_poll = "poll_interval_seconds" in body_obj
    # 両方が指定された場合は値の競合がないか検査します
    if has_daemon_poll and has_top_poll and daemon_patch.get("poll_interval_seconds") != body_obj.get("poll_interval_seconds"):
        # 指定値の矛盾エラーを送出します
        raise ValueError("[ERR-VAL-006] daemon.poll_interval_seconds とトップレベル poll_interval_seconds の指定値が競合しています。")
    # いずれかが指定された場合は範囲・型検証を実行します
    if has_daemon_poll or has_top_poll:
        # 指定されたポーリング間隔を取得します
        raw_poll = daemon_patch.get("poll_interval_seconds") if has_daemon_poll else body_obj.get("poll_interval_seconds")
        # 真偽値およびNoneを除外します
        if isinstance(raw_poll, bool) or raw_poll is None:
            # 型違反エラーを送出します
            raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 の数値で指定してください。")
        # 数値変換を試行します
        try:
            # 浮動小数へパースします
            poll_val = float(raw_poll)
        except (TypeError, ValueError):
            # 変換失敗エラーを送出します
            raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 の数値で指定してください。")
        # 許容範囲（5〜3600秒）を検証します
        if poll_val < 5.0 or poll_val > 3600.0:
            # 範囲外エラーを送出します
            raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 秒の範囲で指定してください。")
        # 整数表記可能であれば整数として確定します
        resolved_poll_seconds: Any = int(poll_val) if poll_val.is_integer() else round(poll_val, 1)
    else:
        # 省略時は既存設定のポーリング間隔を維持します
        raw_existing_poll = existing_daemon.get("poll_interval_seconds", 30)
        # 既存値を数値へ正規化します
        try:
            # 既存値を浮動小数変換します
            existing_poll_val = float(raw_existing_poll)
            # 範囲内であればそのまま保持します
            resolved_poll_seconds = (
                int(existing_poll_val) if existing_poll_val.is_integer() else round(existing_poll_val, 1)
            )
        except (TypeError, ValueError):
            # 不正時のみ既定値30秒へフォールバックします
            resolved_poll_seconds = 30

    # プロバイダ別モデル・思考レベルカタログを読み込みます
    provider_catalog = get_provider_model_catalog(repo_root)
    # 正規化前の生repositories配列に対してSSOT分離一意性・必須性・境界検証を一元実行します
    validate_autonomous_config_schema(
        {"repositories": body_obj["repositories"]},
        require_repositories=True,
        repo_root=repo_root,
    )
    # 正規化済みリポジトリ設定配列を初期化します
    normalized_repos: List[Dict[str, Any]] = []
    # 入力リポジトリ各要素を検証します
    for idx, item in enumerate(body_obj["repositories"]):
        # repo_id 文字列を取得します
        repo_id = item["repo_id"].strip()
        # ローカルパスと状態ファイルパスにトラバーサルや絶対パス・NUL文字が含まれないかクロスプラットフォームで検証します
        local_rel = str(item.get("local_rel_path", ".")).strip() or "."
        # 検証済みの非空状態ファイル相対パスを取得します（黙認補完・str強制変換なし）
        state_rel = item["state_file_path"].strip()
        # local_rel_path をリポジトリ境界検証付きで検査します
        resolve_configured_repo_path(repo_root=repo_root, configured_path=local_rel, default_rel_path=".")
        # state_file_path をリポジトリ境界検証付きで検査します
        resolve_configured_repo_path(repo_root=repo_root, configured_path=state_rel, default_rel_path=state_rel)
        # 並行上限の厳密整数型・範囲（1〜MAX_TOTAL_CONCURRENT_ISSUES）を共通検証関数で検査します
        raw_conc = item.get("max_concurrent_issues", 1) if "max_concurrent_issues" in item else 1
        # 単体要素としての整数・範囲検査を実行します
        max_conc = validate_max_concurrent_issues(raw_conc)
        # CLIエージェントプロバイダ名を取得してカタログ存在を検証します
        provider_val = str(item.get("active_agent_provider", "antigravity")).strip() or "antigravity"
        # カタログ未登録プロバイダは拒否します
        if provider_val not in provider_catalog:
            # 入力検証エラーを送出します
            raise ValueError(f"[ERR-VAL-006] 未登録の active_agent_provider です: {provider_val}")
        # モデル名を取得します（キー省略時は None としてプロバイダ既定へフォールバックします）
        raw_model = item.get("model_name") if "model_name" in item else None
        # None 以外の値で文字列型でない場合はエラーとします
        if raw_model is not None and not isinstance(raw_model, str):
            # 型違反エラーを送出します
            raise ValueError("[ERR-VAL-006] model_name は文字列で指定してください。")
        # 思考レベルを取得します（キー省略時は None として default へ正規化します）
        raw_thinking = item.get("thinking_level") if "thinking_level" in item else None
        # None 以外の値で文字列型でない場合はエラーとします
        if raw_thinking is not None and not isinstance(raw_thinking, str):
            # 型違反エラーを送出します
            raise ValueError("[ERR-VAL-006] thinking_level は文字列で指定してください。")
        # モデル名と思考レベルの組み合わせをカタログホワイトリストで検証します
        validated_model, validated_thinking = validate_provider_model_and_thinking(
            repo_root=repo_root,
            agent_provider=provider_val,
            model_name=raw_model,
            thinking_level=raw_thinking,
        )
        # 工程別エージェント上書き設定（stage_agents）を型・境界値・URL・危険文字規則で厳格検証します
        validated_stage_agents = validate_stage_agents_config(
            repo_root=repo_root,
            stage_agents_raw=item.get("stage_agents"),
            default_provider=provider_val,
        )
        # env_policy はキー省略時のみ既定local-vm、明示指定時はFail-Fastで厳格検証します
        validated_env_policy = (
            validate_env_type(item["env_policy"], field_name=f"repositories[{idx}].env_policy")
            if "env_policy" in item
            else "local-vm"
        )
        # 検証通過済みエントリを追加します
        normalized_repos.append(
            {
                "repo_id": repo_id,
                "enabled": bool(item.get("enabled", True)),
                "local_rel_path": local_rel,
                "max_concurrent_issues": max_conc,
                "active_agent_provider": provider_val,
                "model_name": validated_model,
                "thinking_level": validated_thinking,
                "env_policy": validated_env_policy,
                "state_file_path": state_rel,
                "stage_agents": validated_stage_agents,
            }
        )

    # 全有効リポジトリのブランチ戦略単位制約（local_stacked=1）およびPC物理リソース保護合算上限（<=10）を検証します
    resolved_strategy, total_enabled_concurrency = validate_repositories_concurrency_policy(
        branch_strategy=target_branch_strategy,
        repositories=normalized_repos,
    )

    # 設定ファイルパスを取得します
    cfg_path = repo_root / "scripts" / "autonomous_config.json"
    # repositories 配列を更新します（重複6キーのdaemon.*片方向同期は完全廃止）
    full_cfg["repositories"] = normalized_repos
    # グローバル動作ポリシーのみdaemonセクションへ保存します
    full_cfg["daemon"]["branch_strategy"] = resolved_strategy
    # ポーリング間隔秒数を保存します
    full_cfg["daemon"]["poll_interval_seconds"] = resolved_poll_seconds
    # 念のためSSOTの廃止済み重複キーが残っていないことを保証して除去します
    for legacy_k in DEPRECATED_DAEMON_KEYS:
        # 存在すれば削除します
        full_cfg["daemon"].pop(legacy_k, None)
    # 任意で sandbox_monitor 設定の更新があれば反映します
    if isinstance(body_obj.get("sandbox_monitor"), dict):
        # 許可キーのみ更新します
        for key in ("require_docker_isolation", "allow_host_local_mode", "auto_quarantine_on_escape"):
            # キーが含まれている場合のみ反映します
            if key in body_obj["sandbox_monitor"]:
                # 真偽値へ変換して保存します
                full_cfg["sandbox_monitor"][key] = bool(body_obj["sandbox_monitor"][key])

    # 設定JSONファイルを原子的に永続化します
    _atomic_write_json(cfg_path, full_cfg)
    # SSE購読者へ設定変更を通知します
    notify_sse_subscribers()
    # 全有効リポジトリの重複排除済み状態ファイルパスを走査していずれかが稼働中か判定します
    state_paths_for_check = resolve_unique_state_file_paths(
        repo_root=repo_root,
        cfg=full_cfg,
        enabled_only=True,
        state_json_path=state_json_path,
    )
    # 稼働中フラグを初期化します
    daemon_running = False
    # 各有効リポジトリの状態ディレクトリで稼働状態を確認します
    for sp in state_paths_for_check:
        # 該当パスに対するランタイム状態を取得します
        rt = get_daemon_runtime_status(repo_root=repo_root, state_json_path=sp)
        # いずれか1つでも稼働中ならTrueとします
        if bool(rt.get("running", False)):
            # 稼働中フラグを立てます
            daemon_running = True
            # 早期終了します
            break
    # 状況に応じた適用タイミング案内文言を設定します
    apply_notice = (
        "設定を保存しました。現在デーモンが稼働中のため、変更内容の反映には次サイクルまたはデーモン再起動が必要です。"
        if daemon_running
        else "設定を保存しました。次回デーモン起動時からこの設定が適用されます。"
    )
    # サニタイズ済み設定サマリーを返却します（daemonから重複6キーを完全除去したSSOT契約）
    return sanitize_payload(
        {
            "repositories": normalized_repos,
            "daemon": {
                "branch_strategy": resolved_strategy,
                "poll_interval_seconds": resolved_poll_seconds,
                "stage_execution_mode": str(full_cfg["daemon"].get("stage_execution_mode", "split")),
                "sync_origin_main": bool(full_cfg["daemon"].get("sync_origin_main", True)),
                "total_enabled_concurrency": total_enabled_concurrency,
                "max_total_concurrent_issues": MAX_TOTAL_CONCURRENT_ISSUES,
            },
            "total_enabled_concurrency": total_enabled_concurrency,
            "daemon_running": daemon_running,
            "restart_required": daemon_running,
            "apply_notice": apply_notice,
            "sandbox_monitor": full_cfg["sandbox_monitor"],
        }
    )


# @spec FN-AUT-112 INT-AUT-112 computeGuiServerCodeSignature
# GUIサーバー主要スクリプトとフロントエンド資産群から起動時コード世代署名を算出する関数です
def compute_gui_server_code_signature(repo_root: Path) -> str:
    # ハッシュ計算対象となる監視GUI関連ファイルの相対パス一覧を定義します
    tracked_rel_paths = (
        "scripts/autonomous_gui_server.py",
        "scripts/sandbox_monitor.py",
        "scripts/daemon_process_manager.py",
        "scripts/autonomous_dev_loop.py",
        "gui/index.html",
        "gui/app.js",
        "gui/styles.css",
    )
    # SHA-256ハッシュ生成器を初期化します
    hasher = hashlib.sha256()
    # 正規化済みリポジトリルートを取得します
    resolved_root = repo_root.resolve()
    # 各対象ファイルの相対パスとバイト内容を決定論的順序でハッシュへ投入します
    for rel_path in tracked_rel_paths:
        # 相対パス区切り文字をハッシュへ書き込みます
        hasher.update(rel_path.encode("utf-8"))
        # 境界識別バイトを投入します
        hasher.update(b":")
        # 対象ファイルパスを構築します
        file_path = resolved_root / rel_path
        # ファイルが存在する場合はバイト列を読み込んでハッシュへ追加します
        if file_path.is_file():
            # ファイル内容を投入します
            hasher.update(file_path.read_bytes())
        else:
            # 不在ファイル時は決定論的プレースホルダを投入します
            hasher.update(b"missing")
        # レコード終端バイトを投入します
        hasher.update(b"\n")
    # 16文字の小文字16進署名を返却します
    return hasher.hexdigest()[:16]


# @spec FN-AUT-113 INT-AUT-113 computeRepoRootDigest
# 正規化済みリポジトリルートからホスト絶対パス非露出の一意識別ダイジェストを算出する関数です
def compute_repo_root_digest(repo_root: Path) -> str:
    # 正規化済みリポジトリルートパス文字列をUTF-8バイト列へ変換してSHA-256先頭16桁を返却します
    return hashlib.sha256(str(repo_root.resolve()).encode("utf-8")).hexdigest()[:16]


# @spec FN-AUT-114 INT-AUT-114 requestGuiServerLifecycleAction
# GUIサーバー本体の停止または再起動要求をデーモン稼働状態確認付きで検証・実行する関数です
def request_gui_server_lifecycle_action(
    action: str,
    repo_root: Path,
    raw_params: Optional[Dict[str, Any]],
    state_json_path: Optional[Path] = None,
    server_meta: Optional[Dict[str, Any]] = None,
    lifecycle_callbacks: Optional[Dict[str, Callable[[], None]]] = None,
    now_jst: Optional[datetime] = None,
    daemon_status_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    daemon_stop_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Tuple[int, Dict[str, Any]]:
    # 操作種別が許可集合に含まれるか検証します
    if action not in ("shutdown", "restart"):
        # 不正アクションエラーを返却します
        return 400, {"error_code": "ERR-VAL-006", "message": f"未対応のGUIサーバー制御操作です: {action}"}
    # リクエストボディが辞書型であるか検証します
    if not isinstance(raw_params, dict):
        # 不正JSON構造エラーを返却します
        return 400, {"error_code": "ERR-VAL-006", "message": "GUIサーバー制御リクエストはJSONオブジェクトで指定してください。"}

    # 基準となる現在JST日時を決定します
    current_dt = now_jst or datetime.now(JST)
    # 確認フラグを取得します
    confirmed = bool(raw_params.get("confirmed", False))
    # 先行デーモン安全停止フラグを取得します
    stop_daemon_first = bool(raw_params.get("stop_daemon_first", False))
    # デーモン状態取得関数を決定します
    status_reader = daemon_status_fn or get_daemon_runtime_status
    # デーモン停止実行関数を決定します
    daemon_stopper = daemon_stop_fn or stop_managed_daemon
    # 現在の24H365Dデーモン稼働状態を取得します
    daemon_stat = status_reader(repo_root=repo_root, state_json_path=state_json_path, now_jst=current_dt)
    # デーモン稼働中フラグを取得します
    daemon_running = bool(daemon_stat.get("running", False))

    # デーモン稼働中に確認フラグなしでGUIサーバー停止・再起動が要求された場合は409で誤停止を防ぎます
    if daemon_running and not confirmed:
        # 衝突エラー（ERR-VAL-007）を返却します
        return (
            409,
            {
                "error_code": "ERR-VAL-007",
                "message": "24H365Dデーモンが稼働中のため確認フラグ（confirmed=true）なしではGUIサーバーを停止・再起動できません。",
                "daemon_running": True,
                "action": action,
            },
        )

    # 先行デーモン停止が指示されておりデーモンが稼働中の場合はグレースフル停止を実行します
    stopped_daemon = False
    # デーモン先行停止条件を判定します
    if daemon_running and stop_daemon_first:
        # グレースフル停止シグナルを送信します
        daemon_stopper(
            repo_root=repo_root,
            state_json_path=state_json_path,
            force=False,
            confirmed=False,
            on_state_change=notify_sse_subscribers,
            now_jst=current_dt,
        )
        # 先行停止実行済みフラグを更新します
        stopped_daemon = True

    # 非同期のサーバー停止または再起動コールバックが登録されていれば実行します
    if isinstance(lifecycle_callbacks, dict):
        # 該当アクション用コールバックを取得します
        cb = lifecycle_callbacks.get(action)
        # 呼び出し可能な関数であれば実行します
        if callable(cb):
            # 非同期停止または再起動スケジュールを起動します
            cb()

    # メタ情報辞書を取得します
    meta = dict(server_meta or {})
    # 応答ステータスコード名を設定します
    status_label = "SHUTTING_DOWN" if action == "shutdown" else "RESTARTING"
    # サニタイズ済みHTTP 200応答辞書を返却します
    return (
        200,
        sanitize_payload(
            {
                "status": status_label,
                "action": action,
                "pid": int(meta.get("pid") or os.getpid()),
                "code_signature": str(meta.get("code_signature") or compute_gui_server_code_signature(repo_root)),
                "repo_root_digest": str(meta.get("repo_root_digest") or compute_repo_root_digest(repo_root)),
                "daemon_running": daemon_running,
                "stopped_daemon": stopped_daemon,
            }
        ),
    )


# @spec FN-AUT-218 INT-AUT-218 resolveExplicitTargetRepo
# 明示repo_idを暗黙フォールバック禁止で検証し対象リポジトリ辞書と状態JSONパスを返す補助関数です
def _resolve_explicit_target_repo(
    repo_root: Path,
    cfg: Dict[str, Any],
    repo_id: Any = None,
    state_json_path: Optional[Path] = None,
) -> Tuple[Dict[str, Any], Path]:
    # 明示指定がNoneの場合はプライマリ（先頭有効）リポジトリを解決します
    if repo_id is None:
        # 先頭有効リポジトリ辞書を取得します
        entry = resolve_active_repository_config(cfg)
    # 文字列以外の型は入力検証エラーとして拒否します
    elif not isinstance(repo_id, str):
        # 型違反をERR-VAL-006で送出します
        raise ValueError("[ERR-VAL-006] repo_id は文字列で指定してください。")
    else:
        # 前後空白を除去して正規化します
        clean_id = repo_id.strip()
        # 空文字の場合はプライマリリポジトリを解決します
        if not clean_id:
            # 先頭有効リポジトリ辞書を取得します
            entry = resolve_active_repository_config(cfg)
        else:
            # 書式違反または親ディレクトリ参照を含む識別子を拒否します
            if not REPO_ID_RE.match(clean_id) or ".." in clean_id:
                # 不正書式をERR-VAL-006で送出します
                raise ValueError(f"[ERR-VAL-006] 不正な repo_id 書式です: {clean_id}")
            # 大小文字非依存の完全一致キーを生成します
            target_key = clean_id.casefold()
            # 登録済みrepositories配列から一致エントリを検索します
            matched: Optional[Dict[str, Any]] = None
            # 全設定エントリを走査します
            for cand in cfg.get("repositories", []):
                # 辞書型かつcasefold完全一致のエントリを特定します
                if isinstance(cand, dict) and str(cand.get("repo_id", "")).strip().casefold() == target_key:
                    # 一致エントリを保持します
                    matched = cand
                    # 探索を終了します
                    break
            # 未登録repo_idは暗黙フォールバックせず厳格拒否します
            if matched is None:
                # 未登録識別子をERR-VAL-006で送出します
                raise ValueError(f"[ERR-VAL-006] 未登録の repo_id が指定されました: {clean_id}")
            # 検証通過済みエントリを採用します
            entry = matched
    # 状態JSONパスが明示注入されている場合はそれを最優先します
    if state_json_path is not None:
        # 明示パスを返却します
        return entry, Path(state_json_path)
    # 対象リポジトリのstate_file_pathを境界検証付きで安全解決します
    resolved_path = resolve_active_state_file_path(
        repo_root=repo_root,
        cfg={"repositories": [entry]},
        repo_id=str(entry["repo_id"]),
    )
    # 解決済みエントリと状態パスを返却します
    return entry, resolved_path


# @spec FN-AUT-219 INT-AUT-219 annotateSessionsAndBuildInProgressLocks
# セッション一覧へのPID生存・スタール判定付与とin_progress_locks[]および集計3指標を算出する関数です
def _annotate_sessions_and_build_in_progress_locks(
    inspected_sessions: List[Dict[str, Any]],
    repo_state: Dict[str, Any],
    target_repo_id: str,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
) -> Dict[str, Any]:
    # 使用するPID生存確認関数を決定します
    checker = pid_alive_fn or is_pid_alive
    # 対象リポジトリIDのcasefold比較キーを生成します
    target_key = str(target_repo_id or "").strip().casefold()
    # 自リポジトリ（またはrepo_id未設定）のactive_sessionsをID別・Issue別に索引化します
    raw_by_session_id: Dict[str, Dict[str, Any]] = {}
    # Issue番号別の対象セッション詳細リスト辞書を初期化します
    issue_session_infos: Dict[int, List[Dict[str, Any]]] = {}
    # 全active_sessionsを走査して自リポジトリ分を収集します
    for raw_s in repo_state.get("active_sessions", []):
        # 辞書型要素のみを処理します
        if not isinstance(raw_s, dict):
            # 次の要素へ進みます
            continue
        # セッションのrepo_id比較キーを正規化します
        s_repo_key = str(raw_s.get("repo_id") or "").strip().casefold()
        # 混入した異repo_idセッションは集計・ロック判定対象外とします
        if s_repo_key and s_repo_key != target_key:
            # 次の要素へ進みます
            continue
        # セッションIDを取得して索引化します
        sid = str(raw_s.get("session_id", ""))
        # セッションIDが存在する場合は辞書へ記録します
        if sid:
            # ID別マップへ格納します
            raw_by_session_id[sid] = raw_s
        # 生存判定用PIDをSSOTヘルパーで解決します
        liveness_pid = resolve_session_liveness_pid(raw_s)
        # PIDのOS生存状態を判定します
        pid_alive = bool(checker(liveness_pid)) if liveness_pid is not None else False
        # 隔離済みまたは非RUNNING状態をSSOTヘルパーで判定します
        is_inactive_or_q = is_session_quarantined_or_inactive(raw_s)
        # スタール理由文字列を決定します
        s_reason = "" if pid_alive else ("invalid_pid" if liveness_pid is None else "pid_not_alive")
        # Issue番号を安全に正整数抽出します
        raw_issue = raw_s.get("issue_number")
        # Issue番号が有効な正整数の場合のみIssue別索引へ追加します
        if raw_issue is not None and not isinstance(raw_issue, bool):
            # 整数変換を試行します
            try:
                # 整数化します
                s_issue_no = int(raw_issue)
            except (TypeError, ValueError):
                # 変換不能時は0とします
                s_issue_no = 0
            # 正のIssue番号のみ登録します
            if s_issue_no > 0:
                # Issue別のセッション解析情報を追加します
                issue_session_infos.setdefault(s_issue_no, []).append(
                    {
                        "pid": liveness_pid,
                        "is_pid_alive": pid_alive,
                        "is_stale": not pid_alive,
                        "is_inactive_or_q": is_inactive_or_q,
                        "stale_reason": s_reason,
                    }
                )

    # 既定回収対象および隔離済み死亡PIDの集計カウンタを初期化します
    stale_session_count = 0
    # 隔離済み/非RUNNINGの死亡PIDカウンタを初期化します
    quarantined_stale_count = 0
    # Issue別のスタール表示情報マップを初期化します
    issue_stale_map: Dict[int, Dict[str, Any]] = {}
    # 検査済みセッション各行へPID生存・スタール情報を付与します
    for sess_out in inspected_sessions:
        # セッションIDを取得します
        sid = str(sess_out.get("session_id", ""))
        # コントロールプレーン擬似行は常時稼働・非スタール扱いにします
        if sid == "daemon-control-plane":
            # 擬似行PIDをNoneへ設定します
            sess_out["pid"] = None
            # 擬似行は生存扱いとします
            sess_out["is_pid_alive"] = True
            # 擬似行は非スタールとします
            sess_out["is_stale"] = False
            # 擬似行は回収対象外とします
            sess_out["cleanable_by_default"] = False
            # 理由は空文字とします
            sess_out["stale_reason"] = ""
            # 次要素へ進みます
            continue
        # 対応する生セッション辞書を取得します
        raw_match = raw_by_session_id.get(sid) or {}
        # 生存判定用PIDをSSOTヘルパーで解決します
        liveness_pid = resolve_session_liveness_pid(raw_match)
        # PIDの生存状態を判定します
        pid_alive = bool(checker(liveness_pid)) if liveness_pid is not None else False
        # 隔離済みまたは非RUNNING状態をSSOTヘルパーで判定します
        is_inactive_or_q = is_session_quarantined_or_inactive(raw_match) if raw_match else bool(sess_out.get("quarantined", False))
        # スタール表示フラグを設定します
        is_stale = not pid_alive
        # 既定回収対象フラグを設定します
        cleanable = is_stale and not is_inactive_or_q
        # スタール理由を決定します
        stale_reason = "" if pid_alive else ("invalid_pid" if liveness_pid is None else "pid_not_alive")
        # 出力セッション辞書へ各フィールドを設定します
        sess_out["pid"] = liveness_pid
        # 生存フラグを設定します
        sess_out["is_pid_alive"] = pid_alive
        # スタール表示フラグを設定します
        sess_out["is_stale"] = is_stale
        # 既定回収対象フラグを設定します
        sess_out["cleanable_by_default"] = cleanable
        # スタール理由を設定します
        sess_out["stale_reason"] = stale_reason
        # 集計カウンタを加算します
        if cleanable:
            # 既定回収対象スタール件数を加算します
            stale_session_count += 1
        elif is_stale:
            # 隔離済み/非RUNNINGの死亡PID件数を加算します
            quarantined_stale_count += 1
        # スタールセッションが紐づくIssueを表示マップへ記録します
        raw_issue_out = sess_out.get("issue_number")
        # 正整数Issue番号のみ記録します
        if is_stale and isinstance(raw_issue_out, int) and not isinstance(raw_issue_out, bool) and raw_issue_out > 0:
            # 既存値がない場合のみセッション由来理由を設定します
            if raw_issue_out not in issue_stale_map:
                # スタール表示情報を格納します
                issue_stale_map[raw_issue_out] = {"is_stale": True, "stale_reason": stale_reason}

    # 完了済み・保留済みIssue集合を取得します
    completed_set = {int(x) for x in repo_state.get("completed_issues", []) if not isinstance(x, bool) and int(x) > 0}
    # 保留済みIssue集合を取得します
    escalated_set = {int(x) for x in repo_state.get("escalated_issues", []) if not isinstance(x, bool) and int(x) > 0}
    # 進行中Issue番号を昇順ユニーク化します
    in_progress_list = sorted({int(x) for x in repo_state.get("in_progress_issues", []) if not isinstance(x, bool) and int(x) > 0})
    # in_progress_locks[]配列を初期化します
    in_progress_locks: List[Dict[str, Any]] = []
    # セッション不在ロック件数を初期化します
    orphan_lock_count = 0
    # 各進行中Issueについて5段階優先順位でスタール状態を判定します
    for issue_no in in_progress_list:
        # 当該Issueの対象セッション解析一覧を取得します
        infos = issue_session_infos.get(issue_no, [])
        # セッション総数を算出します
        sess_count = len(infos)
        # 生存中非隔離RUNNINGセッション数を算出します
        alive_count = sum(1 for i in infos if i["is_pid_alive"] and not i["is_inactive_or_q"])
        # 既定回収対象の死亡/無効PIDセッション数を算出します
        cleanable_stale_cnt = sum(1 for i in infos if i["is_stale"] and not i["is_inactive_or_q"])
        # 隔離済み/非RUNNINGの死亡/無効PIDセッション数を算出します
        q_stale_cnt = sum(1 for i in infos if i["is_stale"] and i["is_inactive_or_q"])
        # 無効PIDを含む非隔離セッション有無を判定します
        has_invalid_pid = any(i["stale_reason"] == "invalid_pid" and not i["is_inactive_or_q"] for i in infos)
        # 解決済みPIDのユニーク一覧を昇順で構築します
        pids_list = sorted({int(i["pid"]) for i in infos if i["pid"] is not None})
        # 管理下状態フラグを取得します
        in_completed = issue_no in completed_set
        # 保留済み状態フラグを取得します
        in_escalated = issue_no in escalated_set
        # 5段階優先順位でis_stale・cleanable_by_default・stale_reasonを決定します
        if in_completed or in_escalated:
            # 1. 管理下状態は非スタールとします
            lock_is_stale = False
            # 既定回収対象外とします
            lock_cleanable = False
            # 理由は空文字とします
            lock_reason = ""
        elif alive_count > 0:
            # 2. 生存中非隔離RUNNINGセッションがあれば稼働中（非スタール）とします
            lock_is_stale = False
            # 既定回収対象外とします
            lock_cleanable = False
            # 理由は空文字とします
            lock_reason = ""
        elif sess_count == 0:
            # 3. セッション不在の孤立ロックとします
            lock_is_stale = True
            # 既定回収対象とします
            lock_cleanable = True
            # 理由はno_active_sessionとします
            lock_reason = "no_active_session"
            # 単一定義orphan_lock_countを加算します
            orphan_lock_count += 1
        elif cleanable_stale_cnt > 0:
            # 4. 非隔離RUNNING死亡/無効PIDセッションのみ（invalid_pid優先）とします
            lock_is_stale = True
            # 既定回収対象とします
            lock_cleanable = True
            # invalid_pidをpid_not_aliveより優先します
            lock_reason = "invalid_pid" if has_invalid_pid else "pid_not_alive"
        else:
            # 5. 隔離済み/非RUNNINGの死亡/無効PIDセッションのみ残存とします
            lock_is_stale = True
            # 既定回収対象外とします
            lock_cleanable = False
            # 理由はquarantined_onlyとします
            lock_reason = "quarantined_only"
        # ロックエントリ辞書を追加します
        in_progress_locks.append(
            {
                "issue_number": issue_no,
                "repo_id": target_repo_id,
                "session_count": sess_count,
                "alive_session_count": alive_count,
                "stale_session_count": cleanable_stale_cnt,
                "quarantined_stale_count": q_stale_cnt,
                "pids": pids_list,
                "is_stale": lock_is_stale,
                "cleanable_by_default": lock_cleanable,
                "stale_reason": lock_reason,
                "in_escalated": in_escalated,
                "in_completed": in_completed,
            }
        )
        # ロックがスタール状態であればIssue別表示マップをロック判定で更新します
        if lock_is_stale:
            # ロック由来のスタール情報を記録します
            issue_stale_map[issue_no] = {"is_stale": True, "stale_reason": lock_reason}

    # 算出したロック配列・集計3指標・Issue別マップを返却します
    return {
        "in_progress_locks": in_progress_locks,
        "stale_session_count": stale_session_count,
        "quarantined_stale_count": quarantined_stale_count,
        "orphan_lock_count": orphan_lock_count,
        "in_progress_count": len(in_progress_locks),
        "issue_stale_map": issue_stale_map,
    }


# @spec FN-AUT-229 INT-AUT-229 resetRawTelemetryFromGui
# POST /api/v1/raw-telemetry/reset の入力検証（厳格confirmed）と生ログ初期化を実行する関数です
def reset_raw_telemetry_from_gui(
    repo_root: Path,
    body_obj: Any,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # リクエストボディが辞書型JSONオブジェクトであることを検証します
    if not isinstance(body_obj, dict):
        # 非オブジェクトJSONをERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 生ログ初期化リクエストはJSONオブジェクトで指定してください。")
    # confirmedパラメータを厳格にbool Trueか検証します（文字列"false"等の真値化を防止）
    if body_obj.get("confirmed") is not True:
        # 未確認または非bool指定をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 生ログ初期化を実行するには confirmed: true を明示指定してください。")
    # targetパラメータを取得します（未指定時は"all"）
    raw_target = body_obj.get("target", "all")
    # targetが文字列型であることを検証します
    if not isinstance(raw_target, str):
        # 非文字列targetをERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] target は文字列（all / commands / console）で指定してください。")
    # SSOT初期化関数を呼び出して安全に削除します
    result = reset_raw_telemetry_logs(repo_root=repo_root, target=raw_target, now_jst=now_jst)
    # 実行ステータスを付与して返却します
    return {"status": "RESET", **result}


# @spec FN-AUT-220 INT-AUT-220 cleanupStaleSessionsFromGui
# POST /api/v1/state/cleanup-stale の本体処理（一括回収・原子的保存・監査・SSE通知）を実行する関数です
def cleanup_stale_sessions_from_gui(
    repo_root: Path,
    cfg: Dict[str, Any],
    body_obj: Any,
    state_json_path: Optional[Path] = None,
    now_jst: Optional[datetime] = None,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
) -> Dict[str, Any]:
    # リクエストボディがJSONオブジェクト（辞書型）であることを検証します
    if not isinstance(body_obj, dict):
        # 非オブジェクトJSONをERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] クリーンアップリクエストはJSONオブジェクトで指定してください。")
    # confirmedパラメータの必須検証（HC-81-03案A）を実行します
    raw_confirmed = body_obj.get("confirmed")
    # bool型かつTrueでない場合は厳格拒否します
    if not isinstance(raw_confirmed, bool) or raw_confirmed is not True:
        # 確認フラグ欠落/false/型不正をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 孤立セッションの一括クリーンアップには confirmed: true の明示確認が必須です。")
    # include_quarantinedオプションの型検証と既定値補完を行います（HC-81-01案A）
    raw_inc_q = body_obj.get("include_quarantined", False)
    # bool以外の型は拒否します
    if not isinstance(raw_inc_q, bool):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] include_quarantined は boolean で指定してください。")
    # include_orphan_locksオプションの型検証と既定値補完を行います
    raw_inc_orphan = body_obj.get("include_orphan_locks", True)
    # bool以外の型は拒否します
    if not isinstance(raw_inc_orphan, bool):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] include_orphan_locks は boolean で指定してください。")
    # 明示repo_idを暗黙フォールバック禁止で検証解決します
    target_entry, target_state_path = _resolve_explicit_target_repo(
        repo_root=repo_root,
        cfg=cfg,
        repo_id=body_obj.get("repo_id"),
        state_json_path=state_json_path,
    )
    # 対象リポジトリID文字列とcasefold比較キーを取得します
    target_repo_id = str(target_entry["repo_id"])
    # 大小文字非依存比較キーを生成します
    target_key = target_repo_id.casefold()
    # GUIプロセス内排他ロックを非ブロッキング取得します
    if not _STATE_ACTION_LOCK.acquire(blocking=False):
        # 競合時はERR-VAL-007で拒否します
        raise RuntimeError("[ERR-VAL-007] 別の状態クリーンアップまたはロック解除操作が進行中です。")
    # ロック解放を確実に保証します
    try:
        # クロスプロセス排他ロックで読込・更新・保存を直列化します
        with harness_file_lock(target_state_path.parent):
            # 使用するPID生存確認関数を決定します
            checker = pid_alive_fn or is_pid_alive
            # 基準JST日時を決定します
            current_dt = now_jst or datetime.now(JST)
            # ISO8601秒単位のJST時刻文字列を生成します
            ts_iso = current_dt.isoformat(timespec="seconds")
            # 現在の状態ファイルを読み込んで正規化します
            curr_state = _load_state_file(target_state_path)
            # 保持するセッション一覧を初期化します
            kept_sessions: List[Dict[str, Any]] = []
            # 削除したセッション情報一覧を初期化します
            removed_sessions: List[Dict[str, Any]] = []
            # 生存担当中Issue集合（自リポジトリ分）を初期化します
            surviving_alive_issues: Set[int] = set()
            # 保持された隔離済み/非RUNNINGセッションが紐づくIssue集合を初期化します
            surviving_inactive_issues: Set[int] = set()
            # 生存セッション保持件数を初期化します
            kept_alive_count = 0
            # 隔離済み/非RUNNING保持件数を初期化します
            kept_quarantined_count = 0
            # 既存active_sessionsを1件ずつ走査します
            for raw_sess in curr_state.get("active_sessions", []):
                # 辞書型以外はそのまま保持します
                if not isinstance(raw_sess, dict):
                    # 非辞書要素を保持します
                    kept_sessions.append(raw_sess)
                    # 次の要素へ進みます
                    continue
                # セッションの複製を作成します
                sess = dict(raw_sess)
                # セッションのrepo_id比較キーを正規化します
                s_repo_key = str(sess.get("repo_id") or "").strip().casefold()
                # 混入した異repo_idセッションは無変更で保持します
                if s_repo_key and s_repo_key != target_key:
                    # 異リポジトリセッションを保持します
                    kept_sessions.append(sess)
                    # 次の要素へ進みます
                    continue
                # Issue番号を安全に正整数抽出します
                raw_issue = sess.get("issue_number")
                # Issue番号を初期化します
                s_issue_no = 0
                # bool以外の値を整数変換試行します
                if raw_issue is not None and not isinstance(raw_issue, bool):
                    # 整数変換します
                    try:
                        # 整数化します
                        cand_no = int(raw_issue)
                        # 正整数のみ採用します
                        s_issue_no = cand_no if cand_no > 0 else 0
                    except (TypeError, ValueError):
                        # 変換不能時は0とします
                        s_issue_no = 0
                # 生存判定用PIDをSSOTヘルパーで解決します
                liveness_pid = resolve_session_liveness_pid(sess)
                # PIDのOS生存状態を判定します
                pid_alive = bool(checker(liveness_pid)) if liveness_pid is not None else False
                # 隔離済みまたは非RUNNING状態をSSOTヘルパーで判定します
                is_inactive_or_q = is_session_quarantined_or_inactive(sess)
                # 生存中非隔離RUNNINGセッションは絶対に保持します
                if pid_alive and not is_inactive_or_q:
                    # 生存セッションを保持します
                    kept_sessions.append(sess)
                    # 生存保持件数を加算します
                    kept_alive_count += 1
                    # 正整数Issue番号を生存担当集合へ登録します
                    if s_issue_no > 0:
                        # 生存Issue集合へ追加します
                        surviving_alive_issues.add(s_issue_no)
                    # 次の要素へ進みます
                    continue
                # 隔離済み/非RUNNINGセッションでinclude_quarantined=Falseの場合は監査保護のため保持します
                if is_inactive_or_q and not raw_inc_q:
                    # 隔離/非RUNNINGセッションを保持します
                    kept_sessions.append(sess)
                    # 保持件数を加算します
                    kept_quarantined_count += 1
                    # 正整数Issue番号を保持集合へ登録します
                    if s_issue_no > 0:
                        # 保持Issue集合へ追加します
                        surviving_inactive_issues.add(s_issue_no)
                    # 次の要素へ進みます
                    continue
                # include_quarantined=Trueであっても生存中PIDが紐づくセッションは誤削除防止のため保持します
                if pid_alive:
                    # 生存PIDを持つセッションを保持します
                    kept_sessions.append(sess)
                    # 保持件数を加算します
                    kept_quarantined_count += 1
                    # 正整数Issue番号を保持集合へ登録します
                    if s_issue_no > 0:
                        # 保持Issue集合へ追加します
                        surviving_inactive_issues.add(s_issue_no)
                    # 次の要素へ進みます
                    continue
                # ここまで到達したセッションは回収対象の終了済み・無効PIDセッションです
                stale_reason = "invalid_pid" if liveness_pid is None else "pid_not_alive"
                # 削除記録リストへ詳細を追加します
                removed_sessions.append(
                    {
                        "session_id": str(sess.get("session_id", "")),
                        "issue_number": s_issue_no,
                        "pid": liveness_pid,
                        "reason": stale_reason,
                        "was_quarantined": bool(sess.get("quarantined", False))
                        or str(sess.get("runtime_state") or "").strip().upper() == "QUARANTINED",
                    }
                )

            # 進行中Issue集合を取得します
            in_progress_set = {int(x) for x in curr_state.get("in_progress_issues", []) if not isinstance(x, bool) and int(x) > 0}
            # 完了済み・保留済みIssue集合を取得します
            done_or_held = {int(x) for x in curr_state.get("completed_issues", []) if not isinstance(x, bool) and int(x) > 0} | {
                int(x) for x in curr_state.get("escalated_issues", []) if not isinstance(x, bool) and int(x) > 0
            }
            # 今回解放したIssue番号リストを初期化します
            released_issues: List[int] = []
            # include_orphan_locks=True時のみ孤立ロックを解放します
            if raw_inc_orphan:
                # 解放対象となる進行中Issue番号を抽出します
                to_release = sorted(
                    issue_no
                    for issue_no in in_progress_set
                    if issue_no not in done_or_held
                    and issue_no not in surviving_alive_issues
                    and issue_no not in surviving_inactive_issues
                )
                # 抽出結果を進行中集合から除外します
                for rel_no in to_release:
                    # 進行中集合から削除します
                    in_progress_set.discard(rel_no)
                # 昇順の解放リストへ格納します
                released_issues = to_release

            # 回収セッションと解放ロックがともに0件の場合は書込・監査・SSEを行わず冪等に終了します
            if not removed_sessions and not released_issues:
                # NO_OP応答を返却します
                return sanitize_payload(
                    {
                        "status": "NO_OP",
                        "repo_id": target_repo_id,
                        "removed_sessions": [],
                        "cleaned_count": 0,
                        "released_issues": [],
                        "kept_alive_count": kept_alive_count,
                        "kept_quarantined_count": kept_quarantined_count,
                        "updated_at_jst": str(curr_state.get("last_updated_at_jst") or ""),
                    }
                )

            # 状態辞書のactive_sessionsとin_progress_issuesを更新します
            curr_state["active_sessions"] = kept_sessions
            # 更新後in_progress_issuesを昇順で格納します
            curr_state["in_progress_issues"] = sorted(in_progress_set)
            # 最終更新JST時刻を更新します
            curr_state["last_updated_at_jst"] = ts_iso

            # ポリシー設定から監査イベント保持上限件数を取得します
            max_events = max(1, int((cfg.get("sandbox_monitor") or {}).get("max_audit_events", 200)))
            # 既存監査イベント配列を複製します
            events: List[Dict[str, Any]] = [dict(ev) for ev in curr_state.get("sandbox_events", []) if isinstance(ev, dict)]
            # 回収した各セッション分の監査イベントを追記します
            for rec in removed_sessions:
                # 監査詳細文を組み立てます
                detail_msg = (
                    f"GUIから孤立セッションをクリーンアップしました "
                    f"(pid={rec['pid']}, reason={rec['reason']}, was_quarantined={rec['was_quarantined']})"
                )
                # 監査イベント辞書を末尾へ追記します
                events.append(
                    {
                        "timestamp_jst": ts_iso,
                        "session_id": rec["session_id"],
                        "repo_id": target_repo_id,
                        "issue_number": int(rec["issue_number"]),
                        "error_code": "NONE",
                        "action": "STALE_SESSION_CLEANED_BY_GUI",
                        "process_note": rec["reason"],
                        "detail": mask_sensitive_text(detail_msg),
                    }
                )
            # 解放された孤立ロックのうちセッション削除記録に含まれないIssueも監査記録します
            removed_issue_nums = {int(r["issue_number"]) for r in removed_sessions}
            # セッション不在ロックの解放を監査記録します
            for rel_no in released_issues:
                # セッション回収に既に記録済みのIssueは重複記録しません
                if rel_no in removed_issue_nums:
                    # 次のIssueへ進みます
                    continue
                # セッション不在ロック解放の監査イベントを追記します
                events.append(
                    {
                        "timestamp_jst": ts_iso,
                        "session_id": f"orphan-lock-{rel_no}",
                        "repo_id": target_repo_id,
                        "issue_number": rel_no,
                        "error_code": "NONE",
                        "action": "STALE_SESSION_CLEANED_BY_GUI",
                        "process_note": "orphan_in_progress_lock",
                        "detail": mask_sensitive_text(f"GUIから孤立進行中ロック Issue #{rel_no} を解放しました"),
                    }
                )
            # 保持上限超過時は最新のmax_events件のみ残します
            if len(events) > max_events:
                # 末尾側を切り出して保持します
                events = events[-max_events:]
            # 更新後監査イベント配列を状態辞書へ格納します
            curr_state["sandbox_events"] = events
            # サニタイズ済み状態を原子的に永続化します
            _atomic_write_json(target_state_path, sanitize_payload(curr_state))
            # SSE購読者へ状態変化を即時通知します
            notify_sse_subscribers()

            # 実行結果サマリーをサニタイズして返却します
            return sanitize_payload(
                {
                    "status": "CLEANED",
                    "repo_id": target_repo_id,
                    "removed_sessions": removed_sessions,
                    "cleaned_count": len(removed_sessions),
                    "released_issues": released_issues,
                    "kept_alive_count": kept_alive_count,
                    "kept_quarantined_count": kept_quarantined_count,
                    "updated_at_jst": ts_iso,
                }
            )
    finally:
        # 排他ロックを必ず解放します
        _STATE_ACTION_LOCK.release()


# @spec FN-AUT-221 INT-AUT-221 releaseInProgressLockFromGui
# POST /api/v1/state/in-progress/{issue_number}/release の本体処理を実行する関数です（HC-81-02案B: force非対応）
def release_in_progress_lock_from_gui(
    repo_root: Path,
    cfg: Dict[str, Any],
    issue_number_raw: Any,
    body_obj: Any,
    state_json_path: Optional[Path] = None,
    now_jst: Optional[datetime] = None,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
) -> Dict[str, Any]:
    # Issue番号パスパラメータを厳格正整数正規表現（先頭ゼロ不可）で検証します
    issue_str = str(issue_number_raw or "")
    # 正規表現不一致の場合はERR-VAL-006で拒否します
    if not _STRICT_POS_INT_RE.match(issue_str):
        # 不正Issue番号を拒否します
        raise ValueError(f"[ERR-VAL-006] issue_number は先頭ゼロを含まない正の整数で指定してください: {issue_str}")
    # 検証済みIssue番号を整数化します
    issue_no = int(issue_str)
    # リクエストボディがJSONオブジェクト（辞書型）であることを検証します
    if not isinstance(body_obj, dict):
        # 非オブジェクトJSONをERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] ロック解除リクエストはJSONオブジェクトで指定してください。")
    # include_quarantinedオプションの型検証と既定値補完を行います
    raw_inc_q = body_obj.get("include_quarantined", False)
    # bool以外の型は拒否します
    if not isinstance(raw_inc_q, bool):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] include_quarantined は boolean で指定してください。")
    # 理由文の取得と型・文字数上限（500文字）検証を行います
    if "reason" in body_obj:
        # 指定値を取得します
        raw_reason = body_obj.get("reason")
        # 文字列以外は拒否します
        if not isinstance(raw_reason, str):
            # 型違反をERR-VAL-006で拒否します
            raise ValueError("[ERR-VAL-006] reason は文字列で指定してください。")
        # 500文字超過は厳格拒否します
        if len(raw_reason) > MAX_LOCK_RELEASE_REASON_LEN:
            # 文字数超過をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] reason は {MAX_LOCK_RELEASE_REASON_LEN} 文字以内で指定してください。")
        # 空白のみの場合は既定文へ補完します
        reason_text = raw_reason.strip() or "GUIからの進行中ロック解除"
    else:
        # 未指定時は既定理由文を使用します
        reason_text = "GUIからの進行中ロック解除"
    # 明示repo_idを暗黙フォールバック禁止で検証解決します
    target_entry, target_state_path = _resolve_explicit_target_repo(
        repo_root=repo_root,
        cfg=cfg,
        repo_id=body_obj.get("repo_id"),
        state_json_path=state_json_path,
    )
    # 対象リポジトリID文字列とcasefold比較キーを取得します
    target_repo_id = str(target_entry["repo_id"])
    # 大小文字非依存比較キーを生成します
    target_key = target_repo_id.casefold()
    # GUIプロセス内排他ロックを非ブロッキング取得します
    if not _STATE_ACTION_LOCK.acquire(blocking=False):
        # 競合時はERR-VAL-007で拒否します
        raise RuntimeError("[ERR-VAL-007] 別の状態クリーンアップまたはロック解除操作が進行中です。")
    # ロック解放を確実に保証します
    try:
        # クロスプロセス排他ロックで読込・更新・保存を直列化します
        with harness_file_lock(target_state_path.parent):
            # 使用するPID生存確認関数を決定します
            checker = pid_alive_fn or is_pid_alive
            # 基準JST日時を決定します
            current_dt = now_jst or datetime.now(JST)
            # ISO8601秒単位のJST時刻文字列を生成します
            ts_iso = current_dt.isoformat(timespec="seconds")
            # 現在の状態ファイルを読み込んで正規化します
            curr_state = _load_state_file(target_state_path)
            # 現在の進行中Issue集合を取得します
            in_progress_set = {int(x) for x in curr_state.get("in_progress_issues", []) if not isinstance(x, bool) and int(x) > 0}
            # 対象Issueが進行中集合に含まれるか確認します
            in_lock = issue_no in in_progress_set
            # 対象Issueかつ自repo_id（または未設定）の一致セッションを抽出します
            matched_sessions: List[Dict[str, Any]] = []
            # 生存中PIDリストを初期化します
            live_pids: List[int] = []
            # 全active_sessionsを検査します
            for raw_s in curr_state.get("active_sessions", []):
                # 辞書型要素のみを処理します
                if not isinstance(raw_s, dict):
                    # 次の要素へ進みます
                    continue
                # セッションのrepo_id比較キーを正規化します
                s_repo_key = str(raw_s.get("repo_id") or "").strip().casefold()
                # 異repo_id混入セッションは対象外とします
                if s_repo_key and s_repo_key != target_key:
                    # 次の要素へ進みます
                    continue
                # Issue番号が対象と一致するか確認します
                raw_issue = raw_s.get("issue_number")
                # boolまたは非整数は除外します
                if raw_issue is None or isinstance(raw_issue, bool):
                    # 次の要素へ進みます
                    continue
                # 整数変換を試行します
                try:
                    # 整数化します
                    s_issue_no = int(raw_issue)
                except (TypeError, ValueError):
                    # 変換不能時はスキップします
                    continue
                # 一致する場合のみ収集します
                if s_issue_no == issue_no:
                    # 一致セッションを記録します
                    matched_sessions.append(raw_s)
                    # 生存判定用PIDを解決します
                    liveness_pid = resolve_session_liveness_pid(raw_s)
                    # 非隔離RUNNINGでなくても生存PIDが紐づくセッションがあればFail-Closedで拒否対象にします
                    if liveness_pid is not None and bool(checker(liveness_pid)):
                        # 生存PIDリストへ追加します
                        live_pids.append(liveness_pid)
            # ロックにも対象セッションにも存在しない場合は404 ERR-NOT-002を送出します
            if not in_lock and not matched_sessions:
                # リソース不在エラーを送出します
                raise FileNotFoundError(f"[ERR-NOT-002] Issue #{issue_no} の進行中ロックまたはセッションは存在しません。")
            # 生存中PIDが1件でも存在する場合はforce迂回なしで常に409 ERR-VAL-007拒否します（HC-81-02案B）
            if live_pids:
                # 重複除去・昇順整列した生存PID配列を作成します
                sorted_live = sorted(set(live_pids))
                # 生存PID拒否エラーを送出します
                raise RuntimeError(
                    f"[ERR-VAL-007] Issue #{issue_no} には生存中のプロセス PID={sorted_live} が紐づいているためロック解除できません。"
                    "先にプロセスを停止または隔離してください。"
                )

            # 保持セッション配列・削除セッション記録配列・隔離保持件数を初期化します
            kept_sessions: List[Dict[str, Any]] = []
            # 削除記録配列を初期化します
            removed_sessions: List[Dict[str, Any]] = []
            # 隔離済み/非RUNNING保持件数を初期化します
            kept_quarantined_count = 0
            # 全active_sessionsを走査して対象セッションを除去または保持します
            for raw_s in curr_state.get("active_sessions", []):
                # 辞書型以外はそのまま保持します
                if not isinstance(raw_s, dict):
                    # 非辞書要素を保持します
                    kept_sessions.append(raw_s)
                    # 次の要素へ進みます
                    continue
                # セッションの複製を作成します
                sess = dict(raw_s)
                # 対象一致判定フラグです（オブジェクト同一性で異repo_idの同値辞書を誤削除しません）
                is_target = any(raw_s is m for m in matched_sessions)
                # 対象外セッションはそのまま保持します
                if not is_target:
                    # 対象外セッションを保持します
                    kept_sessions.append(sess)
                    # 次の要素へ進みます
                    continue
                # 隔離済みまたは非RUNNING状態をSSOTヘルパーで判定します
                is_inactive_or_q = is_session_quarantined_or_inactive(sess)
                # 隔離済み/非RUNNINGでinclude_quarantined=Falseの場合は監査保護のため保持します
                if is_inactive_or_q and not raw_inc_q:
                    # 隔離済み/非RUNNINGセッションを保持します
                    kept_sessions.append(sess)
                    # 保持件数を加算します
                    kept_quarantined_count += 1
                    # 次の要素へ進みます
                    continue
                # 生存判定用PIDを取得します
                liveness_pid = resolve_session_liveness_pid(sess)
                # 削除記録へ追加します
                removed_sessions.append(
                    {
                        "session_id": str(sess.get("session_id", "")),
                        "issue_number": issue_no,
                        "pid": liveness_pid,
                        "reason": "invalid_pid" if liveness_pid is None else "pid_not_alive",
                        "was_quarantined": bool(sess.get("quarantined", False))
                        or str(sess.get("runtime_state") or "").strip().upper() == "QUARANTINED",
                    }
                )

            # ロック解除もセッション削除も発生しない場合（隔離済み保持のみ）はNO_OP返却します
            if not in_lock and not removed_sessions:
                # NO_OP応答を返却します
                return sanitize_payload(
                    {
                        "status": "NO_OP",
                        "repo_id": target_repo_id,
                        "issue_number": issue_no,
                        "released_lock": False,
                        "removed_sessions": [],
                        "removed_session_count": 0,
                        "kept_quarantined_count": kept_quarantined_count,
                        "updated_at_jst": str(curr_state.get("last_updated_at_jst") or ""),
                    }
                )

            # 進行中集合から対象Issue番号を削除します
            in_progress_set.discard(issue_no)
            # 状態辞書のactive_sessionsとin_progress_issuesを更新します
            curr_state["active_sessions"] = kept_sessions
            # 更新後in_progress_issuesを昇順で格納します
            curr_state["in_progress_issues"] = sorted(in_progress_set)
            # 最終更新JST時刻を更新します
            curr_state["last_updated_at_jst"] = ts_iso

            # ポリシー設定から監査イベント保持上限件数を取得します
            max_events = max(1, int((cfg.get("sandbox_monitor") or {}).get("max_audit_events", 200)))
            # 既存監査イベント配列を複製します
            events: List[Dict[str, Any]] = [dict(ev) for ev in curr_state.get("sandbox_events", []) if isinstance(ev, dict)]
            # マスク済み理由文を構築します
            clean_reason = mask_sensitive_text(reason_text)
            # 監査詳細文を組み立てます
            detail_msg = (
                f"GUIから進行中ロック Issue #{issue_no} を解除しました "
                f"(released_lock={in_lock}, removed_sessions={len(removed_sessions)}, reason={clean_reason})"
            )
            # 監査イベント辞書を追記します
            events.append(
                {
                    "timestamp_jst": ts_iso,
                    "session_id": removed_sessions[0]["session_id"] if removed_sessions else f"lock-{issue_no}",
                    "repo_id": target_repo_id,
                    "issue_number": issue_no,
                    "error_code": "NONE",
                    "action": "IN_PROGRESS_LOCK_RELEASED_BY_GUI",
                    "process_note": "manual_release",
                    "detail": mask_sensitive_text(detail_msg),
                }
            )
            # 保持上限超過時は最新のmax_events件のみ残します
            if len(events) > max_events:
                # 末尾側を切り出して保持します
                events = events[-max_events:]
            # 更新後監査イベント配列を状態辞書へ格納します
            curr_state["sandbox_events"] = events
            # サニタイズ済み状態を原子的に永続化します
            _atomic_write_json(target_state_path, sanitize_payload(curr_state))
            # SSE購読者へ状態変化を即時通知します
            notify_sse_subscribers()

            # 実行結果サマリーをサニタイズして返却します
            return sanitize_payload(
                {
                    "status": "RELEASED",
                    "repo_id": target_repo_id,
                    "issue_number": issue_no,
                    "released_lock": in_lock,
                    "removed_sessions": removed_sessions,
                    "removed_session_count": len(removed_sessions),
                    "kept_quarantined_count": kept_quarantined_count,
                    "updated_at_jst": ts_iso,
                }
            )
    finally:
        # 排他ロックを必ず解放します
        _STATE_ACTION_LOCK.release()


# @spec FN-AUT-010 INT-AUT-055 handleGuiHttpRequest
# GUIのHTTP/SSEリクエストを受け取り認証・Origin・パス検証後に各処理へルーティングする関数です
def handle_gui_http_request(
    method: str,
    raw_path: str,
    headers: Optional[Dict[str, str]],
    body_bytes: bytes,
    repo_root: Path,
    state_json_path: Optional[Path] = None,
    fetch_github: bool = True,
    now_jst: Optional[datetime] = None,
    github_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_prs_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    server_meta: Optional[Dict[str, Any]] = None,
    lifecycle_callbacks: Optional[Dict[str, Callable[[], None]]] = None,
    github_closed_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_closed_pulls_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
    urlopen_fn: Optional[Callable[..., Any]] = None,
    identity_fetcher: Optional[Callable[[], Tuple[str, Optional[int]]]] = None,
    github_token: Optional[str] = None,
) -> Tuple[int, str, bytes, Dict[str, str]]:
    # 2. リクエストパスおよびクエリパラメータを先にデコード解析します（URLエンコード経路での検査回避防止）
    parsed_url = urllib.parse.urlparse(raw_path)
    # クエリを除いた正規化パス文字列を取得します
    req_path = urllib.parse.unquote(parsed_url.path or "/")
    # HTTPメソッド文字列を大文字へ正規化します
    upper_method = str(method or "GET").upper()
    # ヘッダキーを小文字へ正規化した辞書を作成します
    hdrs = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
    # クエリパラメータ辞書を取得します
    query = urllib.parse.parse_qs(parsed_url.query)

    # 統合設定を安全に読み込みます（/healthz維持とAPI構造化ERR-VAL-006返却のため例外を捕捉）
    cfg_load_error: Optional[ValueError] = None
    # 設定辞書を初期化します
    cfg: Dict[str, Any] = {}
    # 設定ファイルの読込およびSSOT分離検証を試行します
    try:
        # 統合設定を読み込みます
        cfg = load_gui_config(repo_root)
    except ValueError as cfg_exc:
        # 設定違反時は後段のAPIハンドラでHTTP 400/403構造化エラーへ写像するため保持します
        cfg_load_error = cfg_exc
    # GUI設定辞書を取得します（設定異常時は安全な既定マップで継続）
    gui_cfg = cfg.get("gui_server", {}) if isinstance(cfg.get("gui_server"), dict) else {}

    # 1. 認証トークン検証（fail-closed: 未設定時も/api/アクセスを401拒否）
    token_env_name = str(gui_cfg.get("token_env_var", "AUTONOMOUS_GUI_TOKEN"))
    # 環境変数から期待トークン値を取得します
    expected_token = (os.environ.get(token_env_name) or "").strip()
    # URLデコード・正規化後の全APIパスでBearerトークン認証を常時必須とします（#91統合）
    if req_path.startswith("/api/"):
        # サーバー側トークン自体が未設定の場合はfail-closedで401拒否します
        if not expected_token:
            # 認証設定不備エラー（ERR-VAL-006）を返却します
            return _json_response(
                401,
                {"error_code": "ERR-VAL-006", "message": "GUI認証トークンが未設定のためアクセスを拒否しました。"},
            )
        # Authorizationヘッダを取得します
        auth_val = hdrs.get("authorization", "").strip()
        # Bearerプレフィックスを外してトークン比較を行います
        provided_token = auth_val[7:].strip() if auth_val.startswith("Bearer ") else ""
        # 定数時間比較で一致しない場合は401を返却します
        if not hmac.compare_digest(provided_token, expected_token):
            # 認証エラー（ERR-VAL-006）を返却します
            return _json_response(
                401,
                {"error_code": "ERR-VAL-006", "message": "GUI認証トークンが無効または未指定です。"},
            )

    # 3. 変更系リクエスト（POST / PUT / DELETE）およびスタックAPIに対する Origin / CSRF 検証
    # 変更系メソッドまたはデコード済みローカルスタックAPIパスの場合にOriginまたはReferer検証を実行します
    if upper_method in ("POST", "PUT", "DELETE") or req_path.startswith("/api/v1/stack/"):
        # 設定済みの許可Originリストのみを厳密使用します（Hostヘッダ暗黙信頼を廃止）
        allowed_origins = set(str(x).rstrip("/") for x in gui_cfg.get("allowed_origins", []))
        # OriginヘッダまたはRefererヘッダを取得します
        origin_hdr = hdrs.get("origin", "").strip().rstrip("/")
        # Originが空の場合はRefererからスキーム+ホストを抽出します
        if not origin_hdr and hdrs.get("referer"):
            # URLパースを実行します
            ref_parsed = urllib.parse.urlparse(hdrs["referer"])
            # スキームとネットロケーションが揃っていればオリジン文字列を構築します
            if ref_parsed.scheme and ref_parsed.netloc:
                # Referer由来オリジンを設定します
                origin_hdr = f"{ref_parsed.scheme}://{ref_parsed.netloc}".rstrip("/")
        # Originが指定されており許可集合外の場合はCSRF疑いとしてHTTP 403で拒否します
        if origin_hdr and origin_hdr not in allowed_origins:
            # Origin不一致エラー（ERR-VAL-006）を返却します
            return _json_response(
                403,
                {"error_code": "ERR-VAL-006", "message": f"許可されていないOriginからの操作が拒否されました: {origin_hdr}"},
            )

    # 4. REST API エンドポイントへのルーティングを実行します
    try:
        # GET /healthz (EXT-AUT-005 認証不要の軽量ヘルスチェック・鮮度署名応答)
        if upper_method == "GET" and req_path == "/healthz":
            # 起動時固定メタデータが渡されていない場合は現在値からフォールバック構築します
            health_dt = now_jst or datetime.now(JST)
            # 実行環境区分から実行モードを解決します
            env_tier = classify_execution_environment()
            # 環境区分に応じたデフォルト実行モード名を設定します
            default_mode = "cloud" if env_tier == "cloud" else ("docker-isolated" if env_tier == "local-vm" else "host-hybrid")
            # メタデータ辞書を補完します
            meta_info = dict(server_meta or {})
            # 起動確認および鮮度検証用のヘルスJSONを返却します（生ホスト絶対パスは出力しません）
            return _json_response(
                200,
                sanitize_payload(
                    {
                        "status": "ok",
                        "service": "autonomous-gui",
                        "token_auth_enabled": bool(expected_token),
                        "code_signature": str(meta_info.get("code_signature") or compute_gui_server_code_signature(repo_root)),
                        "repo_root_digest": str(meta_info.get("repo_root_digest") or compute_repo_root_digest(repo_root)),
                        "pid": int(meta_info.get("pid") or os.getpid()),
                        "execution_mode": str(meta_info.get("execution_mode") or default_mode),
                        "started_at_jst": str(meta_info.get("started_at_jst") or health_dt.isoformat(timespec="seconds")),
                        "shutdown_supported": bool(meta_info.get("shutdown_supported", True)),
                    }
                ),
            )

        # /healthz 以外のAPI処理前に設定読込時の検証エラーを再送出してHTTP 400/403へ写像します
        if cfg_load_error is not None:
            # 保持していたSSOT設定検証例外を送出します
            raise cfg_load_error

        # /healthz 以外のAPI処理前に状態JSONファイルパスをrepositories[]正本から安全解決します
        resolved_state_path = resolve_active_state_file_path(
            repo_root=repo_root,
            cfg=cfg,
            state_json_path=state_json_path,
        )

        # POST /api/v1/server/shutdown および POST /api/v1/server/restart (EXT-AUT-005)
        if upper_method == "POST" and req_path in ("/api/v1/server/shutdown", "/api/v1/server/restart"):
            # パス末尾から制御操作種別を抽出します
            srv_action = "shutdown" if req_path.endswith("/shutdown") else "restart"
            # リクエストボディJSONをパースします
            try:
                # 空ボディ時は空辞書としてUTF-8パースします
                srv_body = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "GUIサーバー制御リクエストJSONの解析に失敗しました。"})
            # デーモン稼働確認付きライフサイクル制御を実行します
            srv_status, srv_payload = request_gui_server_lifecycle_action(
                action=srv_action,
                repo_root=repo_root,
                raw_params=srv_body,
                state_json_path=resolved_state_path,
                server_meta=server_meta,
                lifecycle_callbacks=lifecycle_callbacks,
                now_jst=now_jst,
            )
            # 結果JSONレスポンスを返却します
            return _json_response(srv_status, srv_payload)

        # GET /api/v1/daemon/status (EXT-AUT-005)
        if upper_method == "GET" and req_path == "/api/v1/daemon/status":
            # クエリパラメータからプレビュー指定プロバイダを取得します
            provider_param = (query.get("provider") or [None])[0]
            # デーモンの現在稼働状態・プリフライト診断・マスク済み最新ログを返却します（不正プロバイダは400返却）
            try:
                # ランタイムステータスおよび指定プロバイダ別プリフライト情報を構築します
                daemon_stat = get_daemon_runtime_status(
                    repo_root=repo_root,
                    state_json_path=resolved_state_path,
                    now_jst=now_jst,
                    agent_provider=provider_param,
                )
            except ValueError as val_exc:
                # 不正プロバイダまたは危険文字が含まれる場合は ERR-VAL-006 でHTTP 400を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": str(val_exc)})
            # 200 JSONレスポンスを返却します
            return _json_response(200, daemon_stat)

        # POST /api/v1/daemon/start (EXT-AUT-005)
        if upper_method == "POST" and req_path == "/api/v1/daemon/start":
            # リクエストボディJSONをパースします
            try:
                # UTF-8でJSONパースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "起動リクエストJSONの解析に失敗しました。"})
            # systemd単一スーパーバイザモード時は直接Popen spawnを行わず固定コマンドのみを呼び出します
            if os.environ.get("MARP_DAEMON_USE_SYSTEMD", "0").strip() == "1":
                # CLIと同一手順のsystemctl start marp-daemon固定呼出を実行します
                rc, msg = request_systemd_daemon_start("marp-daemon")
                # 成否に応じて200または500JSON応答を返却します
                if rc == 0:
                    # 起動要求成功応答を返します
                    return _json_response(200, {"status": "SYSTEMD_START_REQUESTED", "service": "marp-daemon", "message": msg})
                # 起動要求失敗応答を返します
                return _json_response(500, {"error_code": "ERR-ENV-005", "message": f"systemdサービス起動に失敗しました: {msg}"})
            # 非systemd検証モードでは管理起動ヘルパーを使用します
            started_stat = start_managed_daemon(
                repo_root=repo_root,
                raw_params=body_obj,
                state_json_path=resolved_state_path,
                on_state_change=notify_sse_subscribers,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, started_stat)

        # POST /api/v1/daemon/stop (EXT-AUT-005)
        if upper_method == "POST" and req_path == "/api/v1/daemon/stop":
            # リクエストボディJSONをパースします
            try:
                # UTF-8でJSONパースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "停止リクエストJSONの解析に失敗しました。"})
            # 辞書型でない場合は入力エラーとします
            if not isinstance(body_obj, dict):
                # 不正構造エラーを返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "停止リクエストはJSONオブジェクトで指定してください。"})
            # 強制終了および明示確認フラグを厳格検証します
            force_val = bool(body_obj.get("force", False))
            # 確認フラグを取得します
            confirmed_val = bool(body_obj.get("confirmed", False))
            # デーモンプロセスをグレースフル停止または確認付き強制終了します
            stopped_stat = stop_managed_daemon(
                repo_root=repo_root,
                state_json_path=resolved_state_path,
                force=force_val,
                confirmed=confirmed_val,
                on_state_change=notify_sse_subscribers,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, stopped_stat)

        # GET /api/v1/raw-telemetry (EXT-AUT-006 読み取り専用生データ監視・7軸真実性検証)
        if upper_method == "GET" and req_path == "/api/v1/raw-telemetry":
            # sectionsクエリ文字列を取得します
            sections_q = str((query.get("sections") or ["all"])[0])
            # console_linesクエリ文字列を取得します
            console_lines_q = str((query.get("console_lines") or ["200"])[0])
            # command_limitクエリ文字列を取得します
            command_limit_q = str((query.get("command_limit") or ["100"])[0])
            # 整数クエリを検証変換します
            try:
                # コンソール行数を整数化します
                parsed_c_lines = int(console_lines_q)
                # コマンド件数を整数化します
                parsed_cmd_limit = int(command_limit_q)
            except (TypeError, ValueError) as exc:
                # 不正数値入力はERR-VAL-006で拒否します
                raise ValueError(f"[ERR-VAL-006] console_lines または command_limit は整数で指定してください: {exc}") from exc
            # 現在のデーモン実行ステータスを取得します
            daemon_stat = get_daemon_runtime_status(repo_root=repo_root, state_json_path=resolved_state_path, now_jst=now_jst)
            # 現在のGitHub APIテレメトリスナップショットを取得します
            gh_tel = get_github_api_telemetry_snapshot(now_jst=now_jst)
            # 統合生データスナップショットを収集します
            raw_snap = collect_raw_telemetry_snapshot(
                repo_root=repo_root,
                sections=sections_q,
                console_lines=parsed_c_lines,
                command_limit=parsed_cmd_limit,
                state_json_path=resolved_state_path,
                daemon_status=daemon_stat,
                github_api_telemetry=gh_tel,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, raw_snap)

        # POST /api/v1/raw-telemetry/reset (EXT-AUT-006 ローカル生データ監視ログ安全初期化)
        if upper_method == "POST" and req_path == "/api/v1/raw-telemetry/reset":
            # JSONリクエストボディを厳格パースします
            try:
                # UTF-8でデコードし空文字は空オブジェクトとして解析します
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON構文はERR-VAL-006で拒否します
                return _json_response(
                    400,
                    {"error_code": "ERR-VAL-006", "message": "生ログ初期化リクエストJSONの構文が不正です。"},
                )
            # 厳格検証および生ログ初期化を実行します
            reset_res = reset_raw_telemetry_from_gui(repo_root=repo_root, body_obj=body_obj, now_jst=now_jst)
            # 200 JSONレスポンスを返却します
            return _json_response(200, reset_res)

        # GET /api/v1/overview (EXT-AUT-001)
        if upper_method == "GET" and req_path == "/api/v1/overview":
            # 対象リポジトリフィルタを取得します
            repo_filter = str((query.get("repo") or ["ALL"])[0])
            # スナップショットを生成します
            snapshot = build_dashboard_snapshot(
                repo_root=repo_root,
                selected_repo_id=repo_filter,
                state_json_path=resolved_state_path,
                fetch_github=fetch_github,
                now_jst=now_jst,
                github_issues_fetcher=github_issues_fetcher,
                github_prs_fetcher=github_prs_fetcher,
                github_closed_issues_fetcher=github_closed_issues_fetcher,
                github_closed_pulls_fetcher=github_closed_pulls_fetcher,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, snapshot)

        # GET /api/v1/reports (EXT-AUT-002)
        if upper_method == "GET" and req_path == "/api/v1/reports":
            # 種別フィルタ（all / daily / weekly）を取得します
            type_filter = str((query.get("type") or ["all"])[0])
            # 現在の状態ファイルを読み込みます
            curr_state = _load_state_file(resolved_state_path)
            # レポート一覧を取得します
            reports = list_all_reports(
                repo_root=repo_root,
                state=curr_state,
                report_type_filter=type_filter,
                include_body=True,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(
                200,
                {
                    "reports": reports,
                    "synced_state": {
                        "approved_ids": curr_state["approved_ids"],
                        "rejected_ids": curr_state["rejected_ids"],
                        "priority_order": curr_state["priority_order"],
                        "restack_requests": curr_state.get("restack_requests", []),
                        "drop_stack_targets": curr_state.get("drop_stack_targets", []),
                        "resolved_hc_ids": curr_state.get("resolved_hc_ids", []),
                    },
                },
            )

        # POST /api/v1/reports/{report_id}/reply (EXT-AUT-002)
        reply_match = re.match(r"^/api/v1/reports/([^/]+)/reply$", req_path)
        if upper_method == "POST" and reply_match:
            # パス内のレポートIDを取得します
            rep_id = reply_match.group(1)
            # JSONリクエストボディをデコードします
            try:
                # UTF-8でJSONパースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "リクエストボディのJSON解析に失敗しました。"})
            # コメント本文および作成者を取得します
            comment_val = body_obj.get("comment_text", "") if isinstance(body_obj, dict) else ""
            # 作成者ロールを取得します
            author_val = str(body_obj.get("author", "ROLE-MAINTAINER")) if isinstance(body_obj, dict) else "ROLE-MAINTAINER"
            # レポート返答追記・状態同期関数を実行します
            res_obj = append_report_reply_and_sync_state(
                repo_root=repo_root,
                report_id=rep_id,
                comment_text=str(comment_val),
                state_json_path=resolved_state_path,
                author=author_val,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, res_obj)

        # GET /api/v1/environments (EXT-AUT-003)
        if upper_method == "GET" and req_path == "/api/v1/environments":
            # 環境区分フィルタおよび健全性フィルタを取得します
            env_filter = str((query.get("env") or ["all"])[0]).strip()
            # 不正な環境区分フィルタは無言空配列とせずHTTP 400 ERR-VAL-006で拒否します
            if env_filter not in ("all", "unknown") + VALID_ENV_TYPES:
                # 許可値一覧付きで検証エラーを返却します
                return _json_response(
                    400,
                    {
                        "error_code": "ERR-VAL-006",
                        "message": f"不正な env クエリ値です（許可値: all, unknown, {', '.join(VALID_ENV_TYPES)}）: {env_filter}",
                    },
                )
            # 健全性フィルタを取得します
            health_filter = str((query.get("health") or ["all"])[0])
            # 任意のrepo_idクエリパラメータを取得します
            req_repo_raw = (query.get("repo_id") or [None])[0]
            # 明示repo_idを暗黙フォールバック禁止で検証解決します
            target_repo_entry, target_state_path = _resolve_explicit_target_repo(
                repo_root=repo_root,
                cfg=cfg,
                repo_id=req_repo_raw,
                state_json_path=state_json_path,
            )
            # 解決済みリポジトリID文字列を取得します
            target_repo_id = str(target_repo_entry["repo_id"])
            # 基準となる現在JST日時を解決します
            env_now_dt = now_jst or datetime.now(JST)
            # 現在の状態ファイルを読み込みます
            curr_state = _load_state_file(target_state_path)
            # 登録設定を取得します
            sandbox_policy = cfg["sandbox_monitor"]
            # GUI管理下の実デーモン稼働状態を取得します
            runtime_daemon = get_daemon_runtime_status(
                repo_root=repo_root,
                state_json_path=target_state_path,
                now_jst=env_now_dt,
            )
            # 共通評価・自動隔離連動関数で全アクティブセッションを検査します
            sessions_out, curr_state, _active_map, env_mutated = _evaluate_sessions_with_auto_quarantine(
                repo_root=repo_root,
                repo_id=target_repo_id,
                repo_entry=target_repo_entry,
                repo_state=curr_state,
                repo_state_path=target_state_path,
                sandbox_policy=sandbox_policy,
                current_dt=env_now_dt,
                runtime_daemon=runtime_daemon,
            )
            # 状態変化が発生した場合のみSSE購読者へ更新を通知します
            if env_mutated:
                # SSE購読者へ通知します
                notify_sse_subscribers()

            # セッションが0件の場合はコントロールプレーンの稼働状態を1件追加します
            if not sessions_out:
                # 稼働環境モードを付加してコントロールプレーン用実効ポリシーを解決します
                ctrl_policy = _resolve_effective_sandbox_policy(
                    sandbox_policy,
                    execution_mode=str(runtime_daemon.get("execution_mode", "")),
                )
                # コントロールプレーン自身の環境検査を追加します
                sessions_out.append(
                    inspect_worker_environment(
                        session_id="daemon-control-plane",
                        repo_root=repo_root,
                        repo_id=target_repo_id,
                        issue_number=0,
                        agent_and_model="Control Plane · Python 3",
                        working_dir=repo_root,
                        policy=ctrl_policy,
                        env_override=None,
                        now_jst=env_now_dt,
                        runtime_state="IDLE",
                    )
                )

            # PID生存情報・スタール判定・進行中Issueロック一覧を単一正本ヘルパーで構築します
            stale_meta = _annotate_sessions_and_build_in_progress_locks(
                inspected_sessions=sessions_out,
                repo_state=curr_state,
                target_repo_id=target_repo_id,
            )

            # フィルタ適用後のセッション一覧を絞り込みます
            filtered = [
                s
                for s in sessions_out
                if (env_filter == "all" or s.get("env_type") == env_filter)
                and (health_filter == "all" or s.get("health_status") == health_filter)
            ]
            # 200 JSONレスポンスを返却します
            return _json_response(
                200,
                {
                    "repo_id": target_repo_id,
                    "environments": filtered,
                    "in_progress_locks": stale_meta["in_progress_locks"],
                    "summary": {
                        "total_count": len(sessions_out),
                        "ok_count": sum(1 for s in sessions_out if s.get("health_status") == "OK"),
                        "warning_count": sum(1 for s in sessions_out if s.get("health_status") == "WARNING"),
                        "escape_detected_count": sum(1 for s in sessions_out if s.get("health_status") == "ESCAPE_DETECTED"),
                        "quarantined_count": sum(1 for s in sessions_out if bool(s.get("quarantined", False))),
                        "stale_session_count": stale_meta["stale_session_count"],
                        "quarantined_stale_count": stale_meta["quarantined_stale_count"],
                        "orphan_lock_count": stale_meta["orphan_lock_count"],
                        "in_progress_count": stale_meta["in_progress_count"],
                        "by_env_type": {
                            "local": sum(1 for s in sessions_out if s.get("env_type") == "local"),
                            "local_vm": sum(1 for s in sessions_out if s.get("env_type") == "local-vm"),
                            "cloud": sum(1 for s in sessions_out if s.get("env_type") == "cloud"),
                            "unknown": sum(1 for s in sessions_out if s.get("env_type") not in VALID_ENV_TYPES),
                        },
                    },
                    "audit_events": list(reversed(curr_state.get("sandbox_events", []))),
                    "policy": sandbox_policy,
                },
            )

        # POST /api/v1/state/cleanup-stale (EXT-AUT-008)
        if upper_method == "POST" and req_path == "/api/v1/state/cleanup-stale":
            # JSONリクエストボディを厳格パースします
            try:
                # UTF-8でデコードし空文字は空オブジェクトとして解析します
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSONはERR-VAL-006で拒否します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "クリーンアップリクエストJSONの構文が不正です。"})
            # 孤立セッション一括クリーンアップ処理を実行します
            cleanup_res = cleanup_stale_sessions_from_gui(
                repo_root=repo_root,
                cfg=cfg,
                body_obj=body_obj,
                state_json_path=state_json_path,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, cleanup_res)

        # POST /api/v1/state/in-progress/{issue_number}/release (EXT-AUT-008)
        release_match = re.match(r"^/api/v1/state/in-progress/([^/]+)/release$", req_path)
        if upper_method == "POST" and release_match:
            # パスからIssue番号文字列を取得します
            issue_raw = release_match.group(1)
            # JSONリクエストボディを厳格パースします
            try:
                # UTF-8でデコードし空文字は空オブジェクトとして解析します
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSONはERR-VAL-006で拒否します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "ロック解除リクエストJSONの構文が不正です。"})
            # 指定Issue進行中ロック解除処理を実行します
            rel_res = release_in_progress_lock_from_gui(
                repo_root=repo_root,
                cfg=cfg,
                issue_number_raw=issue_raw,
                body_obj=body_obj,
                state_json_path=state_json_path,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, rel_res)

        # POST /api/v1/environments/{session_id}/quarantine (EXT-AUT-003)
        quar_match = re.match(r"^/api/v1/environments/([^/]+)/quarantine$", req_path)
        if upper_method == "POST" and quar_match:
            # パスからセッションIDを取得します
            sess_id = quar_match.group(1)
            # セッションIDに危険文字が含まれないか検証します
            if not re.match(r"^[A-Za-z0-9_.-]+$", sess_id):
                # 不正セッションIDとしてERR-VAL-006を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "不正なセッションIDです。"})
            # JSONリクエストボディをパースします
            try:
                # UTF-8でデコードします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 空辞書へフォールバックします
                body_obj = {}
            # 現在の状態ファイルを読み込みます
            curr_state = _load_state_file(resolved_state_path)
            # 操作種別（quarantine または release）を取得します
            action = str(body_obj.get("action", "quarantine")) if isinstance(body_obj, dict) else "quarantine"
            # 対象Issue番号を取得します
            issue_no = int(body_obj.get("issue_number", 0)) if isinstance(body_obj, dict) else 0
            # 対象リポジトリIDを取得します
            repo_id = str(body_obj.get("repo_id", cfg["repositories"][0]["repo_id"])) if isinstance(body_obj, dict) else cfg["repositories"][0]["repo_id"]
            # 理由文を取得します
            reason = str(body_obj.get("reason", "GUIからの手動隔離・再審査操作")) if isinstance(body_obj, dict) else "GUIからの手動操作"
            # JSONボディ辞書からPIDパラメータを取得します
            pid_val = body_obj.get("pid") if isinstance(body_obj, dict) else None
            # 対象セッション辞書をactive_sessionsから検索します
            matched_sess = next(
                (
                    s
                    for s in curr_state.get("active_sessions", [])
                    if isinstance(s, dict) and str(s.get("session_id", "")) == sess_id
                ),
                None,
            )
            # リクエストにpidが明示された場合はbool・非整数・0以下を厳密に拒否します（ERR-VAL-006）
            resolved_pid: Optional[int] = None
            # 明示pid指定時の型・範囲検証を実行します
            if pid_val is not None:
                # boolまたはint以外または0以下の場合は400 Bad Requestを返却します
                if isinstance(pid_val, bool) or not isinstance(pid_val, int) or int(pid_val) <= 0:
                    # 不正PIDとしてERR-VAL-006を返却します
                    return _json_response(
                        400,
                        {"error_code": "ERR-VAL-006", "message": "pid は1以上の整数で指定してください。"},
                    )
                # 検証通過済みのPIDを採用します
                resolved_pid = int(pid_val)
            # pid未指定時は一致セッションのworker_pid（daemon_in_process時はNone）から解決します
            elif isinstance(matched_sess, dict) and str(matched_sess.get("pid_kind", "")) != "daemon_in_process":
                # worker_pid優先（旧セッション互換でpidフォールバック）で候補PIDを取得します
                cand_pid = matched_sess.get("worker_pid") if "worker_pid" in matched_sess else matched_sess.get("pid")
                # bool除外・正整数のみ停止対象PIDとして採用します
                if cand_pid is not None and not isinstance(cand_pid, bool) and isinstance(cand_pid, int) and int(cand_pid) > 0:
                    # 解決されたワーカーPIDを設定します
                    resolved_pid = int(cand_pid)
            # 現在のデーモン稼働状態を取得して親デーモン保護集合を構築します
            curr_daemon_rt = get_daemon_runtime_status(
                repo_root=repo_root,
                state_json_path=resolved_state_path,
                now_jst=now_jst,
            )
            # GUIサーバーおよび親デーモン自身のPIDを保護対象集合へ収集します
            protected_pids = _collect_protected_daemon_pids(
                repo_root=repo_root,
                state_json_path=resolved_state_path,
                runtime_daemon=curr_daemon_rt,
                session_dict=matched_sess,
            )
            # 隔離・解除関数を実行します（親デーモン誤殺防止のためprotected_pidsを渡します）
            q_res = quarantine_escaped_worker(
                session_id=sess_id,
                issue_number=issue_no,
                state=curr_state,
                reason=reason,
                repo_id=repo_id,
                pid=resolved_pid,
                state_json_path=resolved_state_path,
                now_jst=now_jst,
                release=(action == "release"),
                protected_pids=protected_pids,
            )
            # SSE購読者へ隔離状態変化を即時通知します
            notify_sse_subscribers()
            # 200 JSONレスポンスを返却します
            return _json_response(200, q_res)

        # GET /api/v1/config (EXT-AUT-004)
        if upper_method == "GET" and req_path == "/api/v1/config":
            # 有効リポジトリの合算並行数を算出します
            total_enabled_conc = sum(
                int(r.get("max_concurrent_issues", 1))
                for r in cfg.get("repositories", [])
                if isinstance(r, dict) and bool(r.get("enabled", True))
            )
            # 現在のデーモン稼働状態を取得します
            daemon_runtime = get_daemon_runtime_status(
                repo_root=repo_root,
                state_json_path=resolved_state_path,
                now_jst=now_jst,
            )
            # daemonセクション辞書を取得します
            d_cfg = cfg.get("daemon", {})
            # トークン実値は露出させず設定有無および正本daemon設定サマリーを返却します
            sanitized_cfg = {
                "gui_server": {
                    "host": gui_cfg["host"],
                    "port": gui_cfg["port"],
                    "allowed_origins": gui_cfg["allowed_origins"],
                    "token_env_var": token_env_name,
                    "token_configured": bool(expected_token),
                    "sse_heartbeat_seconds": gui_cfg["sse_heartbeat_seconds"],
                    "github_cache_ttl_seconds": gui_cfg["github_cache_ttl_seconds"],
                },
                "daemon": {
                    "branch_strategy": str(d_cfg.get("branch_strategy", "local_stacked") or "local_stacked"),
                    "poll_interval_seconds": d_cfg.get("poll_interval_seconds", 30),
                    "stage_execution_mode": str(d_cfg.get("stage_execution_mode", "split")),
                    "sync_origin_main": bool(d_cfg.get("sync_origin_main", True)),
                    "total_enabled_concurrency": total_enabled_conc,
                    "max_total_concurrent_issues": MAX_TOTAL_CONCURRENT_ISSUES,
                },
                "daemon_running": bool(daemon_runtime.get("running", False)),
                "daemon_status": str(daemon_runtime.get("status", "STOPPED")),
                "repositories": cfg["repositories"],
                "agent_providers_catalog": get_provider_model_catalog(repo_root),
                "standard_workflow_stages": list(STANDARD_WORKFLOW_STAGES),
                "recommended_hybrid_preset": get_recommended_hybrid_stage_agents_preset(),
                "daily_report": {
                    "schedules_jst": cfg.get("daily_report", {}).get("schedules_jst", ["07:30", "11:50", "18:00"]),
                    "template_path": cfg.get("daily_report", {}).get("template_path", "docs/templates/tpl_96_daily_report.md"),
                    "output_dir": cfg.get("daily_report", {}).get("output_dir", "docs/reports/daily"),
                },
                "weekly_report": {
                    "day_of_week": cfg.get("weekly_report", {}).get("day_of_week", "WED"),
                    "time_jst": cfg.get("weekly_report", {}).get("time_jst", "16:00"),
                    "template_path": cfg.get("weekly_report", {}).get("template_path", "docs/templates/tpl_97_weekly_report.md"),
                    "output_dir": cfg.get("weekly_report", {}).get("output_dir", "docs/reports/weekly"),
                },
                "sandbox_monitor": cfg["sandbox_monitor"],
                "identity_gate": cfg.get("identity_gate", {"expected_github_login": "N-Y-Public", "expected_github_id": 330902043}),
            }
            # 200 JSONレスポンスを返却します
            return _json_response(200, sanitized_cfg)

        # PUT /api/v1/config/repositories (EXT-AUT-004)
        if upper_method == "PUT" and req_path == "/api/v1/config/repositories":
            # JSONリクエストボディをパースします
            try:
                # UTF-8でJSONパースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "設定更新JSONの構文が不正です。"})
            # リポジトリ設定検証・保存関数を実行します
            updated_cfg = _update_repositories_config(
                repo_root=repo_root,
                body_obj=body_obj,
                state_json_path=resolved_state_path,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, updated_cfg)

        # GET /api/v1/stack/{issue_number}/diff (EXT-AUT-007)
        stack_diff_match = re.match(r"^/api/v1/stack/([^/]+)/diff$", req_path)
        if upper_method == "GET" and stack_diff_match:
            # パスからIssue番号文字列を取得します
            raw_issue = stack_diff_match.group(1)
            # 正の整数文字列であることを検証します
            if not raw_issue.isdigit() or int(raw_issue) <= 0:
                # 不正Issue番号エラーを送出します
                raise ValueError("[ERR-VAL-006] issue_number は正の整数で指定してください。")
            # ローカルDiff・レビュー詳細ペイロードを構築します
            diff_payload = get_local_stack_diff_payload(
                repo_root=repo_root,
                issue_number=int(raw_issue),
                state_json_path=resolved_state_path,
                git_runner=git_runner,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, diff_payload)

        # POST /api/v1/stack/publish-bottom (EXT-AUT-007)
        if upper_method == "POST" and req_path == "/api/v1/stack/publish-bottom":
            # クラウド常駐機等のGITHUB_PUBLISH_TOKEN非配置時は403 ERR-ENV-005で明示拒否します
            eff_pub_token = (github_token if github_token is not None else os.environ.get("GITHUB_PUBLISH_TOKEN", "")).strip()
            # 公開トークンが存在しない場合は公開処理を実行せず遮断します
            if not eff_pub_token:
                # 権限分離エラー（ERR-ENV-005）を返却します
                return _json_response(
                    403,
                    {"error_code": "ERR-ENV-005", "message": "公開専用環境変数 GITHUB_PUBLISH_TOKEN が未設定のため公開操作を拒否しました。"},
                )
            # JSONリクエストボディをパースします
            try:
                # UTF-8でJSONパースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "スタック公開リクエストJSONの構文が不正です。"})
            # 最下層スタック公開アクションを実行します
            pub_payload = execute_local_stack_gui_action(
                repo_root=repo_root,
                action="publish-bottom",
                body_obj=body_obj,
                state_json_path=resolved_state_path,
                git_runner=git_runner,
                urlopen_fn=urlopen_fn,
                identity_fetcher=identity_fetcher,
                github_token=eff_pub_token,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, pub_payload)

        # POST /api/v1/stack/{issue_number}/resolve-review (EXT-AUT-007)
        stack_resolve_match = re.match(r"^/api/v1/stack/([^/]+)/resolve-review$", req_path)
        if upper_method == "POST" and stack_resolve_match:
            # パスからIssue番号文字列を取得します
            raw_issue = stack_resolve_match.group(1)
            # 正の整数文字列であることを検証します
            if not raw_issue.isdigit() or int(raw_issue) <= 0:
                # 不正Issue番号エラーを送出します
                raise ValueError("[ERR-VAL-006] issue_number は正の整数で指定してください。")
            # JSONリクエストボディをパースします
            try:
                # 空ボディ時は空辞書としてUTF-8パースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "HUMAN-CHECK解消リクエストJSONの構文が不正です。"})
            # HUMAN-CHECK解消アクションを実行します
            res_payload = execute_local_stack_gui_action(
                repo_root=repo_root,
                action="resolve-review",
                body_obj=body_obj,
                issue_number=int(raw_issue),
                state_json_path=resolved_state_path,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, res_payload)

        # POST /api/v1/stack/{issue_number}/drop (EXT-AUT-007)
        stack_drop_match = re.match(r"^/api/v1/stack/([^/]+)/drop$", req_path)
        if upper_method == "POST" and stack_drop_match:
            # パスからIssue番号文字列を取得します
            raw_issue = stack_drop_match.group(1)
            # 正の整数文字列であることを検証します
            if not raw_issue.isdigit() or int(raw_issue) <= 0:
                # 不正Issue番号エラーを送出します
                raise ValueError("[ERR-VAL-006] issue_number は正の整数で指定してください。")
            # JSONリクエストボディをパースします
            try:
                # UTF-8でJSONパースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "差し戻し・破棄リクエストJSONの構文が不正です。"})
            # 差し戻し・破棄アクションを実行します
            drop_payload = execute_local_stack_gui_action(
                repo_root=repo_root,
                action="drop",
                body_obj=body_obj,
                issue_number=int(raw_issue),
                state_json_path=resolved_state_path,
                git_runner=git_runner,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, drop_payload)

        # POST /api/v1/stack/restack (EXT-AUT-007)
        if upper_method == "POST" and req_path == "/api/v1/stack/restack":
            # JSONリクエストボディをパースします
            try:
                # 空ボディ時は空辞書としてUTF-8パースします
                body_obj = json.loads(body_bytes.decode("utf-8") or "{}")
            except Exception:
                # 不正JSON時は ERR-VAL-006 を返却します
                return _json_response(400, {"error_code": "ERR-VAL-006", "message": "RestackリクエストJSONの構文が不正です。"})
            # 手動Restackアクションを実行します
            restack_payload = execute_local_stack_gui_action(
                repo_root=repo_root,
                action="restack",
                body_obj=body_obj,
                state_json_path=resolved_state_path,
                git_runner=git_runner,
                now_jst=now_jst,
            )
            # 200 JSONレスポンスを返却します
            return _json_response(200, restack_payload)

    except RuntimeError as exc:
        # ホスト固有絶対パス等をマスクしたメッセージを取得します
        msg = mask_sensitive_text(str(exc))
        # ERR-ENV-005例外はERR-VAL-007へ潰さず本来のエラーコードで返却します
        err_code = "ERR-ENV-005" if "[ERR-ENV-005]" in msg else "ERR-VAL-007"
        # 409 Conflictレスポンスを返却します
        return _json_response(409, {"error_code": err_code, "message": msg})
    except ValueError as exc:
        # 構造化エラーメッセージからホスト固有絶対パス等をマスクします
        msg = mask_sensitive_text(str(exc))
        # メッセージ内の明示エラーコードを識別して適切なエラーコード・HTTPステータスへ写像します
        if "[ERR-ENV-005]" in msg:
            # 実行環境・事前アカウント検証・Git競合エラーは409として返却します
            return _json_response(409, {"error_code": "ERR-ENV-005", "message": msg})
        if "[ERR-VAL-005]" in msg:
            # 文書ゲート・完了コメント構造検証違反は400として返却します
            return _json_response(400, {"error_code": "ERR-VAL-005", "message": msg})
        if "[ERR-VAL-007]" in msg:
            # 状態競合エラーは409として返却します
            return _json_response(409, {"error_code": "ERR-VAL-007", "message": msg})
        # ERR-VAL-006 のパス逸脱・絶対パス・NUL制御文字は403、その他は400へ単一ヘルパーで写像します
        code = _resolve_err_val_006_http_status(msg)
        # 構造化エラーJSONを返却します
        return _json_response(code, {"error_code": "ERR-VAL-006", "message": msg})
    except FileNotFoundError as exc:
        # 対象リソース不在（ERR-NOT-002）は404で返却します
        return _json_response(404, {"error_code": "ERR-NOT-002", "message": mask_sensitive_text(str(exc))})
    except Exception as exc:
        # 未定義エラー（ERR-SYS-999）はプロセスを落とさず500構造化エラーで返却します
        return _json_response(500, {"error_code": "ERR-SYS-999", "message": f"内部エラーが発生しました: {mask_sensitive_text(str(exc))}"})

    # 未知のAPIエンドポイントは404を返却します
    if req_path.startswith("/api/"):
        # API未定義パスエラーを返却します
        return _json_response(404, {"error_code": "ERR-NOT-002", "message": f"指定されたAPIエンドポイントが存在しません: {req_path}"})

    # 5. 静的Web SPA資産（gui/ 配下）を配信します
    if upper_method in ("GET", "HEAD"):
        # guiルートディレクトリを実パスへ解決します
        gui_dir = (repo_root / "gui").resolve()
        # 生のパス文字列に '..' トラバーサル表現が含まれる場合は即座に403拒否します
        if ".." in parsed_url.path or "\\" in parsed_url.path:
            # パストラバーサル防御エラーを返却します
            return _json_response(403, {"error_code": "ERR-VAL-006", "message": "不正な静的ファイルパスが拒否されました。"})
        # ルート '/' へのアクセスは index.html へ割り当てます
        rel_asset = "index.html" if req_path in ("/", "") else req_path.lstrip("/")
        # 許可拡張子とファイルパスを解決します
        target_asset = (gui_dir / rel_asset).resolve()
        # guiディレクトリ配下であることを厳格検査します
        if not target_asset.is_relative_to(gui_dir):
            # ディレクトリ外アクセス拒否エラーを返却します
            return _json_response(403, {"error_code": "ERR-VAL-006", "message": "静的ファイルディレクトリ外へのアクセスは禁止されています。"})
        # ファイルが存在しない場合は404を返却します
        if not target_asset.is_file():
            # リソース不在エラーを返却します
            return _json_response(404, {"error_code": "ERR-NOT-002", "message": "指定された画面アセットが見つかりません。"})
        # 拡張子に応じたContent-Typeを決定します
        mime_map = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".svg": "image/svg+xml",
            ".png": "image/png",
            ".ico": "image/x-icon",
            ".json": "application/json; charset=utf-8",
            ".webmanifest": "application/manifest+json; charset=utf-8",
        }
        # 既定のMIMEタイプを取得します
        content_type = mime_map.get(target_asset.suffix.lower(), "application/octet-stream")
        # アセットバイト列を読み込みます
        asset_bytes = b"" if upper_method == "HEAD" else target_asset.read_bytes()
        # 200レスポンスを返却します
        return (
            200,
            content_type,
            asset_bytes,
            {
                "Cache-Control": "no-cache",
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
            },
        )

    # 非対応HTTPメソッドは405相当または400で返却します
    return _json_response(400, {"error_code": "ERR-VAL-006", "message": f"許可されていないHTTPメソッドです: {upper_method}"})


# @spec FN-AUT-054 INT-AUT-052 createGuiHttpServer
# スレッド対応GUI HTTP/SSEサーバーを生成するファクトリ関数です
def create_gui_http_server(
    repo_root: Path,
    host: Optional[str] = None,
    port: Optional[int] = None,
    state_json_path: Optional[Path] = None,
    fetch_github: bool = True,
    github_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_prs_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_closed_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
    github_closed_pulls_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None,
) -> ThreadingHTTPServer:
    # 解決済みリポジトリルートを保持します
    resolved_root = repo_root.resolve()
    # hostまたはportが未指定の場合のみautonomous_config.jsonのgui_server.{host,port}正本からバインド設定を解決します
    bind_cfg = load_gui_config(resolved_root) if (host is None or port is None) else {}
    # 厳格検証済みホスト・ポートを確定します（関数引数で明示指定されたport=0のみOS自動割当を許可）
    host, port = resolve_gui_server_bind_config(bind_cfg, host=host, port=port, allow_ephemeral_port=True)
    # 起動時点の実行環境区分を判定します
    startup_tier = classify_execution_environment()
    # 起動時点の実行モードを決定します
    startup_mode = "cloud" if startup_tier == "cloud" else ("docker-isolated" if startup_tier == "local-vm" else "host-hybrid")
    # 起動時にコード世代署名とリポジトリ識別ダイジェストをメモリへ固定します
    startup_meta: Dict[str, Any] = {
        "code_signature": compute_gui_server_code_signature(resolved_root),
        "repo_root_digest": compute_repo_root_digest(resolved_root),
        "pid": os.getpid(),
        "execution_mode": startup_mode,
        "started_at_jst": datetime.now(JST).isoformat(timespec="seconds"),
        "shutdown_supported": True,
    }
    # サーバー参照ホルダーを初期化します
    server_holder: Dict[str, Any] = {"server": None}

    # HTTP応答送信完了後にサーバーを安全停止する非同期コールバックを定義します
    def _schedule_server_shutdown() -> None:
        # サーバーインスタンス参照を取得します
        srv = server_holder.get("server")
        # サーバーが生成済みであれば短時間後にグレースフル停止を呼び出します
        if srv is not None:
            # 応答フラッシュ完了を待ってからshutdownを実行するタイマーを起動します
            timer = threading.Timer(0.15, srv.shutdown)
            # デーモンスレッドとしてプロセス終了を妨げないようにします
            timer.daemon = True
            # タイマーを開始します
            timer.start()

    # HTTP応答送信完了後に専用終了コード(42)でクリーン終了し、systemd(RestartForceExitStatus=42)へ再起動を委譲します
    def _schedule_server_restart() -> None:
        # サーバーメタデータへ再起動専用終了コード42を記録します
        startup_meta["exit_code"] = RESTART_EXIT_CODE
        # 現在の旧プロセスを安全停止します（遅延Popen・sudo・自己起動を廃止）
        _schedule_server_shutdown()

    # ライフサイクル制御コールバックマップを構築します
    lifecycle_map: Dict[str, Callable[[], None]] = {
        "shutdown": _schedule_server_shutdown,
        "restart": _schedule_server_restart,
    }

    # リクエストを処理するHTTPハンドラクラスを定義します
    class AutonomousGuiRequestHandler(BaseHTTPRequestHandler):
        # HTTPログの標準出力汚染を抑えるためデフォルトログを無音化します
        def log_message(self, format: str, *args: Any) -> None:
            # サーバー運用ログは必要に応じて別出力とするためここでは抑止します
            return

        # 指定メソッドを共通ルーターへ委譲する内部メソッドです
        def _dispatch(self, method: str) -> None:
            # リクエストURLを解析しデコード正規化後のパスでSSEストリーム接続か判定します（#91統合）
            parsed = urllib.parse.urlparse(self.path)
            # URLエンコード経路での判定不一致を防ぐためデコード済みパスを算出します
            req_path_sse = urllib.parse.unquote(parsed.path or "/")
            # クエリパラメータを解析します
            q_map = urllib.parse.parse_qs(parsed.query)
            # SSEエンドポイント（GET /api/v1/events）の場合
            if method == "GET" and req_path_sse == "/api/v1/events":
                # 設定読込時のSSOT分離・パス境界違反をHTTP 400/403構造化エラーとして安全返却します
                try:
                    # トークン認証が有効な場合は事前に設定を読み込みます
                    cfg = load_gui_config(resolved_root)
                except ValueError as cfg_exc:
                    # エラーメッセージ文字列をマスクして取得します
                    msg = mask_sensitive_text(str(cfg_exc))
                    # パス境界逸脱・絶対パス・NUL制御文字は403、その他は400へ単一ヘルパーで写像します
                    err_status = _resolve_err_val_006_http_status(msg)
                    # 構造化エラーJSONレスポンスを構築します
                    st, ct, body, extra = _json_response(err_status, {"error_code": "ERR-VAL-006", "message": msg})
                    # ステータスを送信します
                    self.send_response(st)
                    # ヘッダを設定します
                    self.send_header("Content-Type", ct)
                    # コンテンツ長を設定します
                    self.send_header("Content-Length", str(len(body)))
                    # セキュリティヘッダを設定します
                    for hk, hv in extra.items():
                        # 追加ヘッダを出力します
                        self.send_header(hk, hv)
                    # ヘッダ終了を通知します
                    self.end_headers()
                    # エラー本文を書き込みます
                    self.wfile.write(body)
                    # 接続を終了します
                    return
                # 環境変数から期待トークンを取得します
                token_env = str(cfg["gui_server"].get("token_env_var", "AUTONOMOUS_GUI_TOKEN"))
                # トークン値を確認します
                exp_tok = (os.environ.get(token_env) or "").strip()
                # ?token= クエリ認証を廃止しAuthorization: Bearerのみをfail-closedで必須検証します
                auth_h = str(self.headers.get("Authorization", "")).strip()
                # Bearer値を抽出します（クエリパラメータは一切参照しません）
                prov = auth_h[7:].strip() if auth_h.startswith("Bearer ") else ""
                # トークン未設定または定数時間比較で不一致なら401を返却します
                if not exp_tok or not hmac.compare_digest(prov, exp_tok):
                    # 401エラーを送信します
                    st, ct, body, extra = _json_response(401, {"error_code": "ERR-VAL-006", "message": "SSE認証トークンが無効または未指定です。"})
                    # ステータス送信します
                    self.send_response(st)
                    # ヘッダ設定します
                    self.send_header("Content-Type", ct)
                    # 長さ設定します
                    self.send_header("Content-Length", str(len(body)))
                    # セキュリティヘッダ設定します
                    for hk, hv in extra.items():
                        # ヘッダを出力します
                        self.send_header(hk, hv)
                    # ヘッダ終了します
                    self.end_headers()
                    # ボディを書き込みます
                    self.wfile.write(body)
                    # 終了します
                    return

                # 対象リポジトリフィルタを取得します
                repo_filter = str((q_map.get("repo") or ["ALL"])[0])
                # 1イベントのみ送信して終了するテスト用フラグを確認します
                once_only = str((q_map.get("once") or ["0"])[0]) in ("1", "true", "True")
                # ハートビート秒数を取得します
                hb_sec = max(1, int(cfg["gui_server"].get("sse_heartbeat_seconds", 15)))
                # 初回送信時の状態ファイル更新署名を取得します（設定パス境界違反時は403応答で遮断します）
                try:
                    # 状態ファイル署名を取得します
                    last_file_sig = _get_state_file_signature(resolved_root, state_json_path)
                except ValueError as exc:
                    # 境界逸脱・不正パス時は403 JSONエラーを組み立てます
                    st, ct, body, extra = _json_response(
                        403,
                        {"error_code": "ERR-VAL-006", "message": mask_sensitive_text(str(exc))},
                    )
                    # ステータス送信します
                    self.send_response(st)
                    # ヘッダ設定します
                    self.send_header("Content-Type", ct)
                    # 長さ設定します
                    self.send_header("Content-Length", str(len(body)))
                    # セキュリティヘッダ設定します
                    for hk, hv in extra.items():
                        # ヘッダを出力します
                        self.send_header(hk, hv)
                    # ヘッダ終了します
                    self.end_headers()
                    # ボディを書き込みます
                    self.wfile.write(body)
                    # 処理を終了します
                    return

                # SSEレスポンスヘッダを送信します
                self.send_response(200)
                # SSEコンテンツタイプを設定します
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                # キャッシュ無効化ヘッダを設定します
                self.send_header("Cache-Control", "no-cache")
                # 単発取得モード時は即時切断ヘッダ、通常購読時は接続維持ヘッダを設定します
                self.send_header("Connection", "close" if once_only else "keep-alive")
                # 単発取得モード時はハンドラ側でも接続終了を明示します
                if once_only:
                    # 接続クローズフラグを立てます
                    self.close_connection = True
                # MIMEスニッフィング防止ヘッダを設定します
                self.send_header("X-Content-Type-Options", "nosniff")
                # ヘッダ送信を完了します
                self.end_headers()

                # 初回接続時に最新スナップショットを即座に送信します
                last_seen_ver = _SSE_STATE["version"]
                # ハートビート経過計測用の単調時計を記録します
                last_hb_mono = time.monotonic()
                # 1秒単位でファイル更新を検知するための待機ステップ秒数を算出します
                poll_step = min(1.0, max(0.1, float(hb_sec)))
                # 接続切断まで更新またはハートビートを送信し続けます
                try:
                    # 初期スナップショットを生成します
                    snap = build_dashboard_snapshot(
                        repo_root=resolved_root,
                        selected_repo_id=repo_filter,
                        state_json_path=state_json_path,
                        fetch_github=fetch_github,
                        github_issues_fetcher=github_issues_fetcher,
                        github_prs_fetcher=github_prs_fetcher,
                        github_closed_issues_fetcher=github_closed_issues_fetcher,
                        github_closed_pulls_fetcher=github_closed_pulls_fetcher,
                    )
                    # SSEフレーム文字列を構築します
                    frame = f"event: snapshot\ndata: {json.dumps(snap, ensure_ascii=False)}\n\n".encode("utf-8")
                    # ストリームへ書き込み即時フラッシュします
                    self.wfile.write(frame)
                    # フラッシュします
                    self.wfile.flush()
                    # once=1 指定時は1フレーム返却後に終了します
                    if once_only:
                        # 正常終了します
                        return

                    # 継続購読ループを実行します
                    while True:
                        # 状態変更通知または最大1秒のファイル更新ポーリング間隔まで待機します
                        with _SSE_COND:
                            # バージョン変化を待機します
                            changed = _SSE_COND.wait_for(lambda: _SSE_STATE["version"] != last_seen_ver, timeout=poll_step)
                            # 現在バージョンを更新します
                            last_seen_ver = _SSE_STATE["version"]
                        # 別プロセス（デーモン）による daemon_state.json 更新の有無を検証します
                        curr_file_sig = _get_state_file_signature(resolved_root, state_json_path)
                        # ファイル更新署名が変化したか判定します
                        file_changed = curr_file_sig != last_file_sig
                        # 変更通知またはファイル更新があった場合は最新スナップショットを送信します
                        if changed or file_changed:
                            # 最新の更新署名を記録します
                            last_file_sig = curr_file_sig
                            # ハートビート計測時計をリセットします
                            last_hb_mono = time.monotonic()
                            # スナップショットを再構築します
                            snap = build_dashboard_snapshot(
                                repo_root=resolved_root,
                                selected_repo_id=repo_filter,
                                state_json_path=state_json_path,
                                fetch_github=fetch_github,
                                github_issues_fetcher=github_issues_fetcher,
                                github_prs_fetcher=github_prs_fetcher,
                                github_closed_issues_fetcher=github_closed_issues_fetcher,
                                github_closed_pulls_fetcher=github_closed_pulls_fetcher,
                            )
                            # スナップショットイベントを送出します
                            self.wfile.write(f"event: snapshot\ndata: {json.dumps(snap, ensure_ascii=False)}\n\n".encode("utf-8"))
                            # 出力を即時フラッシュします
                            self.wfile.flush()
                        elif (time.monotonic() - last_hb_mono) >= float(hb_sec):
                            # 規定ハートビート間隔経過時のみkeep-aliveコメントを送出します
                            last_hb_mono = time.monotonic()
                            # ハートビートコメントを書き込みます
                            self.wfile.write(b": heartbeat\n\n")
                            # 出力を即時フラッシュします
                            self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    # クライアント切断時は静かに終了します
                    return

            # 通常HTTPリクエストの場合はContent-Length分だけボディを読み取ります
            content_len = int(self.headers.get("Content-Length", "0") or "0")
            # 最大ペイロードサイズ（2MB）を超過しない範囲で読み取ります
            body_bytes = self.rfile.read(min(content_len, 2 * 1024 * 1024)) if content_len > 0 else b""
            # ヘッダ辞書を抽出します
            hdr_dict = {k: v for k, v in self.headers.items()}
            # 共通リクエストハンドラ関数を呼び出します
            status_code, content_type, resp_bytes, extra_headers = handle_gui_http_request(
                method=method,
                raw_path=self.path,
                headers=hdr_dict,
                body_bytes=body_bytes,
                repo_root=resolved_root,
                state_json_path=state_json_path,
                fetch_github=fetch_github,
                github_issues_fetcher=github_issues_fetcher,
                github_prs_fetcher=github_prs_fetcher,
                server_meta=startup_meta,
                lifecycle_callbacks=lifecycle_map,
                github_closed_issues_fetcher=github_closed_issues_fetcher,
                github_closed_pulls_fetcher=github_closed_pulls_fetcher,
            )
            # ステータスコードを送信します
            self.send_response(status_code)
            # コンテンツタイプを設定します
            self.send_header("Content-Type", content_type)
            # コンテンツ長を設定します
            self.send_header("Content-Length", str(len(resp_bytes)))
            # 追加セキュリティヘッダを設定します
            for h_key, h_val in extra_headers.items():
                # 各ヘッダを書き込みます
                self.send_header(h_key, h_val)
            # ヘッダブロックを終了します
            self.end_headers()
            # レスポンスボディが存在すれば書き込みます
            if resp_bytes:
                # バイト列を出力します
                self.wfile.write(resp_bytes)

        # GETメソッドハンドラです
        def do_GET(self) -> None:
            # 共通ディスパッチャを呼び出します
            self._dispatch("GET")

        # HEADメソッドハンドラです
        def do_HEAD(self) -> None:
            # 共通ディスパッチャを呼び出します
            self._dispatch("HEAD")

        # POSTメソッドハンドラです
        def do_POST(self) -> None:
            # 共通ディスパッチャを呼び出します
            self._dispatch("POST")

        # PUTメソッドハンドラです
        def do_PUT(self) -> None:
            # 共通ディスパッチャを呼び出します
            self._dispatch("PUT")

    # アドレス再利用を許可してThreadingHTTPServerを生成します
    ThreadingHTTPServer.allow_reuse_address = True
    # サーバーインスタンスを生成します
    httpd = ThreadingHTTPServer((host, int(port)), AutonomousGuiRequestHandler)
    # 停止・再起動コールバック参照用にサーバーインスタンスを登録します
    server_holder["server"] = httpd
    # 起動時メタデータを参照属性として保持します
    setattr(httpd, "server_meta", startup_meta)
    # 生成済みサーバーインスタンスを返却します
    return httpd


# @spec FN-AUT-055 INT-AUT-053 serveGui
# GUIサーバーを起動し終了まで待機する公開エントリー関数です
def serve_gui(
    repo_root: Path,
    host: Optional[str] = None,
    port: Optional[int] = None,
    state_json_path: Optional[Path] = None,
    fetch_github: bool = True,
) -> int:
    # 起動前に認証トークン設定を検査し未設定時はfail-closedで起動拒否します
    cfg = load_gui_config(repo_root)
    # トークン環境変数名を取得します
    token_env = str(cfg["gui_server"].get("token_env_var", "AUTONOMOUS_GUI_TOKEN"))
    # トークン値を確認します
    tok_val = (os.environ.get(token_env) or "").strip()
    # 未設定または空文字の場合は起動を拒否して終了コード1を返します
    if not tok_val:
        # fail-closed拒否メッセージを標準エラー出力へ出します
        print(
            json.dumps(
                {
                    "status": "GUI_SERVER_REFUSED",
                    "error_code": "ERR-VAL-006",
                    "message": f"環境変数 {token_env} が未設定のため起動を拒否しました（fail-closed）。",
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
            flush=True,
        )
        # 非ゼロ終了コード1を返却します
        return 1
    # サーバーを起動します
    server = create_gui_http_server(
        repo_root=repo_root,
        host=host,
        port=port,
        state_json_path=state_json_path,
        fetch_github=fetch_github,
    )
    # SIGTERM受信時に別スレッドでグレースフル停止を呼び出すハンドラを登録します
    def _handle_sigterm(_signum: int, _frame: Any) -> None:
        # serve_forever()のデッドロックを避けるためデーモンスレッド経由でshutdownを実行します
        threading.Thread(target=server.shutdown, daemon=True).start()
    # メインスレッド実行時のみSIGTERMハンドラを登録します
    try:
        # SIGTERMハンドラを割り当てます
        signal.signal(signal.SIGTERM, _handle_sigterm)
    except ValueError:
        # サブスレッド実行時は登録をスキップします
        pass
    # 実際のバインドアドレスとポートを取得します
    bound_host, bound_port = server.server_address[:2]
    # 登録リポジトリID一覧を文字列化します
    repo_ids = [str(r.get("repo_id", "")) for r in cfg["repositories"]]
    # 起動情報を標準エラーへ出力します
    print(
        json.dumps(
            {
                "status": "GUI_SERVER_STARTED",
                "url": f"http://{bound_host}:{bound_port}/",
                "token_auth_enabled": True,
                "repositories": repo_ids,
            },
            ensure_ascii=False,
        ),
        file=sys.stderr,
        flush=True,
    )
    # 割り込みシグナル受信までリクエスト待受を継続します
    try:
        # 無限待受ループを開始します
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        # キーボード割り込み時はグレースフル停止します
        pass
    finally:
        # サーバーソケットを解放します
        server.server_close()
    # 再起動要求時は42、通常停止時は0を返却します
    meta = getattr(server, "server_meta", {})
    # 終了コードを整数化して返却します
    return int(meta.get("exit_code", 0)) if isinstance(meta, dict) else 0


# @spec FN-AUT-056 INT-AUT-054 autonomousGuiServerMain
# CLIエントリポイント関数です
def main(argv: Optional[List[str]] = None) -> int:
    # 引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="24H365D自律開発運用監視Web GUIダッシュボードサーバー")
    # リポジトリルートパス引数を追加します
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # バインドホスト引数を追加します（未指定時はgui_server.host正本参照）
    parser.add_argument("--host", type=str, default=None, help="リッスンホスト (省略時は設定ファイル gui_server.host 参照)")
    # バインドポート引数を追加します（未指定時はgui_server.port正本参照）
    parser.add_argument("--port", type=int, default=None, help="リッスンポート (省略時は設定ファイル gui_server.port 参照)")
    # 状態JSONファイルパス引数を追加します
    parser.add_argument("--state-json", type=Path, default=None, help="状態JSONファイルパス")
    # GitHub自動取得を無効化するフラグ引数を追加します
    parser.add_argument("--no-github-fetch", action="store_true", help="GitHub REST APIからの自動取得を無効化します")
    # 引数を解析します
    args = parser.parse_args(argv)
    # GUIサーバーを起動します
    return serve_gui(
        repo_root=args.repo_root.resolve(),
        host=args.host,
        port=args.port,
        state_json_path=args.state_json,
        fetch_github=not args.no_github_fetch,
    )


# スクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    # メイン関数を実行して終了コードを返却します
    sys.exit(main())
