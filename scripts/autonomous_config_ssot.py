#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/autonomous_config_ssot.py

24H365D自律開発ハーネスの設定ファイル（scripts/autonomous_config.json）に対する
責務分離型SSOTスキーマ検証・対象リポジトリ解決・重複排除済み状態パス解決・
GUIバインド／許可オリジン解決を一元提供する最下層共通モジュールです。
循環インポートを構造的に防ぐため、Python標準ライブラリのみに依存します。
"""

# 標準ライブラリのJSON解析モジュールを読み込みます
import json
# 標準ライブラリのパス操作モジュールを読み込みます
from pathlib import Path
# 標準ライブラリの正規表現モジュールを読み込みます
import re
# 標準ライブラリの型アノテーションを読み込みます
from typing import Any, Callable, Dict, List, Optional, Tuple

# daemonセクションから完全廃止した重複キー集合を定義します
DEPRECATED_DAEMON_KEYS: Tuple[str, ...] = (
    # リポジトリ識別子は repositories[].repo_id が唯一の正本です
    "github_repo",
    # 並行上限数は repositories[].max_concurrent_issues が唯一の正本です
    "max_concurrent_issues",
    # 使用プロバイダは repositories[].active_agent_provider が唯一の正本です
    "active_agent_provider",
    # 使用モデルは repositories[].model_name が唯一の正本です
    "active_model_name",
    # 思考レベルは repositories[].thinking_level が唯一の正本です
    "active_thinking_level",
    # 状態ファイルパスは repositories[].state_file_path が唯一の正本です
    "state_file_path",
    # 工程別エージェント定義は repositories[].stage_agents が唯一の正本です
    "stage_agents",
)

# 既定のGUI待ち受けホストアドレスを定義します
DEFAULT_GUI_HOST: str = "127.0.0.1"
# 既定のGUI待ち受けポート番号を定義します
DEFAULT_GUI_PORT: int = 8787
# 既定の状態JSON相対パスを定義します
DEFAULT_STATE_FILE_REL: str = "docs/reports/daemon_state.json"
# 既定のPRドラフト出力先相対パスを定義します
DEFAULT_PR_DRAFTS_DIR_REL: str = "docs/reports/pr_drafts"
# 既定の対象リポジトリ識別子を定義します
DEFAULT_REPO_ID: str = "N-Y-Public/marp-slide-mcp"
# 既定のポーリング間隔秒数を定義します
DEFAULT_POLL_INTERVAL_SECONDS: int = 30
# 既定の完了レーン最大表示件数を定義します
DEFAULT_DONE_LANE_MAX_ITEMS: int = 10

# owner/repo形式を検証する正規表現を定義します
REPO_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
# ホスト名への危険文字・制御文字・スキーム混入を検出する正規表現を定義します
UNSAFE_HOST_RE = re.compile(r"[\x00-\x1f\x7f\s;|&`$<>\"'\\/]|://")
# Windowsドライブレター付き絶対パスを検出する正規表現を定義します
WINDOWS_ABS_PATH_RE = re.compile(r"^[A-Za-z]:")


# @spec FN-AUT-199 INT-AUT-199 validateGuiHost
# GUIサーバー待ち受けホスト文字列を厳格検証する補助関数です
def validate_gui_host(raw_host: Any) -> str:
    # 文字列型でない場合は検証エラーを送出します
    if not isinstance(raw_host, str):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] gui_server.host は文字列で指定してください。")
    # 前後空白を除去したホスト文字列を取得します
    host_val = raw_host.strip()
    # 空文字または危険文字・スキーム混入を検出した場合は拒否します
    if not host_val or UNSAFE_HOST_RE.search(host_val):
        # 不正ホストをERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] gui_server.host の形式が不正です（非空かつ危険文字・スキーム非混入）。")
    # 検証済みホスト文字列を返却します
    return host_val


# @spec FN-AUT-199 INT-AUT-199 validateGuiPort
# GUIサーバー待ち受けポート番号を厳密整数1〜65535（明示許可時のみ0）で検証する補助関数です
def validate_gui_port(raw_port: Any, allow_ephemeral: bool = False) -> int:
    # bool型はintサブクラスのため明示的に除外し厳密整数型のみ許可します
    if isinstance(raw_port, bool) or not isinstance(raw_port, int):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] gui_server.port は 1〜65535 の整数で指定してください。")
    # 許容下限を決定します（設定ファイルは常に1以上、サーバー直接呼出のみ0を許可可能）
    min_port = 0 if allow_ephemeral else 1
    # ポート範囲を検証します
    if raw_port < min_port or raw_port > 65535:
        # 範囲外をERR-VAL-006で拒否します
        raise ValueError(f"[ERR-VAL-006] gui_server.port は 1〜65535 の範囲で指定してください: {raw_port}")
    # 検証済みポート整数を返却します
    return raw_port


# @spec FN-AUT-199 INT-AUT-199 validatePollIntervalSeconds
# ポーリング間隔秒数を5〜3600の非bool数値で検証する補助関数です
def validate_poll_interval_seconds(raw_poll: Any) -> Any:
    # bool型およびNoneを明示的に拒否します
    if isinstance(raw_poll, bool) or raw_poll is None:
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 の数値で指定してください。")
    # intまたはfloat以外の型を拒否します
    if not isinstance(raw_poll, (int, float)):
        # 数値型以外をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 の数値で指定してください。")
    # 浮動小数へ変換して範囲検証します
    poll_val = float(raw_poll)
    # 許容範囲（5〜3600秒）とNaN/Inf非混入を検査します
    if poll_val != poll_val or poll_val < 5.0 or poll_val > 3600.0:
        # 範囲外をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 秒の範囲で指定してください。")
    # 整数値ならint、小数なら小数1桁丸めで返却します
    return int(poll_val) if poll_val.is_integer() else round(poll_val, 1)


# @spec FN-AUT-199 INT-AUT-199 validateAutonomousConfigSchema
# 責務分離型SSOTスキーマ（廃止重複キー拒否・必須項目・境界値）を検証する関数です
def validate_autonomous_config_schema(
    cfg: Any,
    require_repositories: bool = True,
) -> Dict[str, Any]:
    # トップレベルが辞書型であることを検証します
    if not isinstance(cfg, dict):
        # 構造違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] autonomous_config.json のルートはJSONオブジェクトである必要があります。")

    # daemonセクションが存在する場合は型と廃止済み重複キーを厳格検査します
    daemon_cfg = cfg.get("daemon")
    # daemonが指定されているのに辞書型でない場合は拒否します
    if daemon_cfg is not None and not isinstance(daemon_cfg, dict):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] daemon セクションはJSONオブジェクトで指定してください。")
    # daemon辞書が存在する場合に重複キーとグローバル境界値を検証します
    if isinstance(daemon_cfg, dict):
        # 廃止済み重複キーが1件でも含まれていれば即座に拒否します
        deprecated_found = sorted(k for k in DEPRECATED_DAEMON_KEYS if k in daemon_cfg)
        # 混入キーが存在する場合はFail-Fastエラーを送出します
        if deprecated_found:
            # 廃止キー名を明示してERR-VAL-006を送出します
            raise ValueError(
                f"[ERR-VAL-006] daemon セクションの廃止済み重複キーが検出されました（repositories[] を使用してください）: {', '.join(deprecated_found)}"
            )
        # poll_interval_seconds が指定されている場合は型と範囲を検証します
        if "poll_interval_seconds" in daemon_cfg:
            # 5〜3600の非bool数値であることを検証します
            validate_poll_interval_seconds(daemon_cfg["poll_interval_seconds"])

    # repositories配列の存在と各エントリの基本構造を検証します
    repos_raw = cfg.get("repositories")
    # 必須指定時またはキー存在時に配列検証を実行します
    if require_repositories or ("repositories" in cfg):
        # 1件以上のリスト型であることを検証します
        if not isinstance(repos_raw, list) or len(repos_raw) == 0:
            # 空または非配列をERR-VAL-006で拒否します
            raise ValueError("[ERR-VAL-006] repositories 配列は1件以上のオブジェクト配列である必要があります。")
        # 各リポジトリエントリを走査して検証します
        for idx, entry in enumerate(repos_raw):
            # 辞書型であることを検証します
            if not isinstance(entry, dict):
                # 非辞書要素をERR-VAL-006で拒否します
                raise ValueError(f"[ERR-VAL-006] repositories[{idx}] はJSONオブジェクトで指定してください。")
            # repo_id文字列を取得して形式検証します
            repo_id = entry.get("repo_id")
            # 非文字列またはowner/repo形式違反を拒否します
            if not isinstance(repo_id, str) or not REPO_ID_RE.match(repo_id.strip()):
                # 不正repo_idをERR-VAL-006で拒否します
                raise ValueError(f"[ERR-VAL-006] repositories[{idx}].repo_id は owner/repo 形式で指定してください。")

    # gui_serverセクションが存在する場合はhost/port/allowed_originsを検証します
    gui_cfg = cfg.get("gui_server")
    # gui_serverが指定されているのに辞書型でない場合は拒否します
    if gui_cfg is not None and not isinstance(gui_cfg, dict):
        # 型違反をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] gui_server セクションはJSONオブジェクトで指定してください。")
    # gui_server辞書内の各キーを検査します
    if isinstance(gui_cfg, dict):
        # hostが指定されている場合は形式検証します
        if "host" in gui_cfg:
            # 非空かつ危険文字・スキーム非混入を検証します
            validate_gui_host(gui_cfg["host"])
        # portが指定されている場合は厳密整数1〜65535検証します
        if "port" in gui_cfg:
            # ポート範囲・型を検証します
            validate_gui_port(gui_cfg["port"])
        # allowed_originsが明示指定（非None）されている場合は配列型を検証します
        if "allowed_origins" in gui_cfg and gui_cfg["allowed_origins"] is not None:
            # リスト型でない場合は拒否します
            if not isinstance(gui_cfg["allowed_origins"], list):
                # 型違反をERR-VAL-006で拒否します
                raise ValueError("[ERR-VAL-006] gui_server.allowed_origins は文字列配列で指定してください。")

    # 検証通過済みの設定辞書を返却します
    return cfg


# @spec FN-AUT-200 INT-AUT-200 loadValidatedAutonomousConfig
# 設定JSONを読込（不在時は既定生成関数を使用）しSSOTスキーマ検証済み辞書を返す関数です
def load_validated_autonomous_config(
    repo_root: Path,
    default_factory: Optional[Callable[[], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    # リポジトリ配下の設定ファイルパスを構築します
    cfg_path = Path(repo_root) / "scripts" / "autonomous_config.json"
    # ファイルが存在する場合はJSONパースして検証します
    if cfg_path.is_file():
        # UTF-8（BOM耐性）で読み込みJSON構文エラーをERR-VAL-006へ変換します
        try:
            # ファイルをテキストとして読み込みます
            raw_text = cfg_path.read_text(encoding="utf-8-sig")
            # JSON文字列をPythonオブジェクトへ解析します
            parsed = json.loads(raw_text)
        except Exception as exc:
            # 破損JSON・読込失敗をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] scripts/autonomous_config.json のJSON解析に失敗しました: {type(exc).__name__}") from exc
        # スキーマ検証を通過させて返却します
        return validate_autonomous_config_schema(parsed, require_repositories=True)

    # ファイル不在時は既定辞書ファクトリがあれば呼び出します
    if default_factory is not None:
        # 既定辞書を生成します
        default_cfg = default_factory()
        # 既定辞書自身もスキーマ検証してSSOT適合を保証します
        return validate_autonomous_config_schema(default_cfg, require_repositories=True)

    # ファクトリ未指定時は最小限のSSOT既定辞書を構築します
    minimal_cfg: Dict[str, Any] = {
        "daemon": {
            "poll_interval_seconds": DEFAULT_POLL_INTERVAL_SECONDS,
            "stage_execution_mode": "split",
            "branch_strategy": "local_stacked",
            "sync_origin_main": True,
            "pr_drafts_dir": DEFAULT_PR_DRAFTS_DIR_REL,
            "agent_providers": {},
            "worker_commands": {},
            "dod_commands": [],
        },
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
    }
    # 最小既定辞書を返却します
    return minimal_cfg


# @spec FN-AUT-201 INT-AUT-201 resolveActiveRepositoryConfig
# repo_id明示一致→先頭enabled==true→先頭要素の単一規則で対象リポジトリ設定辞書を返す関数です
def resolve_active_repository_config(
    cfg: Dict[str, Any],
    repo_id: Optional[str] = None,
) -> Dict[str, Any]:
    # 入力設定からrepositories配列を取得します
    repos_raw = cfg.get("repositories") if isinstance(cfg, dict) else None
    # 非空配列であることを検証します
    if not isinstance(repos_raw, list) or len(repos_raw) == 0:
        # 不正または空配列をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] repositories 配列が未定義または空です。")
    # 辞書型エントリのみ抽出します
    dict_entries = [entry for entry in repos_raw if isinstance(entry, dict)]
    # 有効な辞書エントリが存在しなければ拒否します
    if not dict_entries:
        # 辞書要素不在をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] repositories 配列に有効なリポジトリ設定がありません。")
    # 明示的なrepo_idが指定された場合は完全一致エントリを最優先します
    if isinstance(repo_id, str) and repo_id.strip():
        # 前後空白を除いた探索IDを取得します
        target_id = repo_id.strip()
        # repo_id一致エントリを探索します
        for entry in dict_entries:
            # 識別子が一致した場合はそのエントリを返却します
            if str(entry.get("repo_id", "")).strip() == target_id:
                # 一致エントリを返却します
                return entry
    # 一致がないか未指定の場合は先頭の有効（enabled=True）リポジトリを採用します
    for entry in dict_entries:
        # enabled既定値はTrueとして扱います
        if bool(entry.get("enabled", True)):
            # 先頭有効エントリを返却します
            return entry
    # すべて無効の場合のみ先頭エントリを返却します
    return dict_entries[0]


# @spec FN-AUT-202 INT-AUT-202 resolveSafeRepoRelPath
# 設定由来の相対パスをリポジトリ境界検証付きで安全解決する内部補助関数です
def resolve_safe_repo_rel_path(
    repo_root: Path,
    configured_path: Any,
    default_rel_path: str,
) -> Path:
    # リポジトリルートを絶対正規化します
    root_resolved = Path(repo_root).resolve()
    # 未指定または空文字の場合は既定相対パスを採用します
    if configured_path is None:
        # 既定パス文字列を設定します
        raw_path = default_rel_path
    elif isinstance(configured_path, str):
        # 空白を除去し空なら既定値を使います
        raw_path = configured_path.strip() or default_rel_path
    else:
        # 文字列以外をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 設定パスは文字列で指定してください。")
    # NUL文字混入を遮断します
    if "\x00" in raw_path:
        # NUL文字混入をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 設定パスに不正な制御文字が含まれています。")
    # POSIX/Windows双方の絶対パス形式を拒否します
    if raw_path.startswith(("/", "\\")) or WINDOWS_ABS_PATH_RE.match(raw_path):
        # 絶対パス指定をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 設定パスに絶対パスは指定できません。")
    # バックスラッシュをスラッシュへ正規化して結合・解決します
    candidate = (root_resolved / raw_path.replace("\\", "/")).resolve()
    # 解決済みパスがリポジトリルート配下であることを検証します
    if not candidate.is_relative_to(root_resolved):
        # 境界外脱出をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 設定パスがリポジトリルート外を参照しています。")
    # 安全解決済みPathオブジェクトを返却します
    return candidate


# @spec FN-AUT-202 INT-AUT-202 resolveActiveStateFilePath
# 単一対象リポジトリの状態JSONファイルパスをSSOT解決する関数です
def resolve_active_state_file_path(
    repo_root: Path,
    cfg: Dict[str, Any],
    repo_id: Optional[str] = None,
    state_json_path: Optional[Path] = None,
) -> Path:
    # 明示的な状態ファイルパスが渡された場合はそれを最優先します
    if state_json_path is not None:
        # 指定パスをPath型へ変換して返却します
        return Path(state_json_path)
    # 対象リポジトリ設定を単一規則で解決します
    repo_entry = resolve_active_repository_config(cfg, repo_id=repo_id)
    # リポジトリのstate_file_pathを境界検証付きで安全解決します
    return resolve_safe_repo_rel_path(
        repo_root=repo_root,
        configured_path=repo_entry.get("state_file_path"),
        default_rel_path=DEFAULT_STATE_FILE_REL,
    )


# @spec FN-AUT-202 INT-AUT-202 resolveUniqueStateFilePaths
# 全有効（または全）repositories[]の状態JSONパスを重複排除して返す関数です
def resolve_unique_state_file_paths(
    repo_root: Path,
    cfg: Dict[str, Any],
    enabled_only: bool = True,
    state_json_path: Optional[Path] = None,
) -> List[Path]:
    # 明示的な状態ファイルパスが渡された場合は単一リストで返却します
    if state_json_path is not None:
        # 明示パス1件のみ返却します
        return [Path(state_json_path)]
    # 検証済みrepositories配列を取得します
    repos_raw = cfg.get("repositories") if isinstance(cfg, dict) else None
    # 非空配列であることを検証します
    if not isinstance(repos_raw, list) or not repos_raw:
        # 空または未定義をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] repositories 配列が未定義または空です。")
    # 解決済みユニークパス集合と順序保持リストを初期化します
    seen_keys: set[str] = set()
    # 順序保持結果リストを初期化します
    unique_paths: List[Path] = []
    # 全リポジトリエントリを走査します
    for entry in repos_raw:
        # 辞書型以外はスキップします
        if not isinstance(entry, dict):
            # 次の要素へ進みます
            continue
        # enabled_only指定時は無効リポジトリを除外します
        if enabled_only and not bool(entry.get("enabled", True)):
            # 無効エントリをスキップします
            continue
        # state_file_pathを境界検証付きで解決します
        resolved = resolve_safe_repo_rel_path(
            repo_root=repo_root,
            configured_path=entry.get("state_file_path"),
            default_rel_path=DEFAULT_STATE_FILE_REL,
        )
        # 重複判定キーを正規化文字列で生成します
        norm_key = str(resolved)
        # 未登録の場合のみ結果リストへ追加します
        if norm_key not in seen_keys:
            # 登録済みキー集合へ追加します
            seen_keys.add(norm_key)
            # 結果リストへ追加します
            unique_paths.append(resolved)
    # 有効リポジトリが0件だった場合は先頭エントリをフォールバック解決します
    if not unique_paths:
        # 先頭有効または先頭要素の状態パスを返却します
        return [resolve_active_state_file_path(repo_root=repo_root, cfg=cfg)]
    # 重複排除済みパスリストを返却します
    return unique_paths


# @spec FN-AUT-203 INT-AUT-203 resolveGuiServerBindConfig
# CLI未指定時にgui_server.{host,port}正本値を解決・厳格検証して返す関数です
def resolve_gui_server_bind_config(
    cfg: Dict[str, Any],
    host: Optional[str] = None,
    port: Optional[int] = None,
    allow_ephemeral_port: bool = False,
) -> Tuple[str, int]:
    # gui_serverセクション辞書を取得します
    gui_cfg = cfg.get("gui_server") if isinstance(cfg, dict) and isinstance(cfg.get("gui_server"), dict) else {}
    # ホスト未指定時は設定ファイル正本値（未定義なら既定127.0.0.1）を採用します
    raw_host = host if host is not None else gui_cfg.get("host", DEFAULT_GUI_HOST)
    # ポート未指定時は設定ファイル正本値（未定義なら既定8787）を採用します
    raw_port = port if port is not None else gui_cfg.get("port", DEFAULT_GUI_PORT)
    # ホストとポートを厳格検証します
    eff_host = validate_gui_host(raw_host)
    # 明示的なport引数0のみエフェメラルポート許可し、設定ファイル由来は常に1〜65535を強制します
    eff_port = validate_gui_port(raw_port, allow_ephemeral=(allow_ephemeral_port and port is not None))
    # 検証済みタプルを返却します
    return (eff_host, eff_port)


# @spec FN-AUT-204 INT-AUT-204 resolveGuiAllowedOrigins
# allowed_origins明示時は尊重し、未指定時はhost/portから自動導出する関数です
def resolve_gui_allowed_origins(
    cfg: Dict[str, Any],
    host: Optional[str] = None,
    port: Optional[int] = None,
) -> List[str]:
    # 実効バインドホストとポートを解決・検証します
    eff_host, eff_port = resolve_gui_server_bind_config(cfg=cfg, host=host, port=port)
    # gui_serverセクション辞書を取得します
    gui_cfg = cfg.get("gui_server") if isinstance(cfg, dict) and isinstance(cfg.get("gui_server"), dict) else {}
    # allowed_originsが明示指定（非None）されている場合はそのリストを尊重します
    if "allowed_origins" in gui_cfg and gui_cfg["allowed_origins"] is not None:
        # 配列型であることを検証します
        raw_origins = gui_cfg["allowed_origins"]
        # 非配列ならERR-VAL-006で拒否します
        if not isinstance(raw_origins, list):
            # 型違反エラーを送出します
            raise ValueError("[ERR-VAL-006] gui_server.allowed_origins は文字列配列で指定してください。")
        # 文字列要素の前後空白除去・空文字除外リストを返却します
        return [str(o).strip() for o in raw_origins if isinstance(o, str) and str(o).strip()]
    # 未指定時は実効ホストとポートから許可オリジンを自動導出します
    origins: List[str] = [f"http://{eff_host}:{eff_port}"]
    # ループバック127.0.0.1の場合はlocalhost対も自動追加します
    if eff_host == "127.0.0.1":
        # localhost互換オリジンを追加します
        origins.append(f"http://localhost:{eff_port}")
    # ループバックlocalhostの場合は127.0.0.1対も自動追加します
    elif eff_host == "localhost":
        # 127.0.0.1互換オリジンを追加します
        origins.append(f"http://127.0.0.1:{eff_port}")
    # 自動導出した許可オリジン一覧を返却します
    return origins
