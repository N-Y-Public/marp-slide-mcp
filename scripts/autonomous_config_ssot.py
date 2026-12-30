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
# 標準ライブラリの環境変数参照モジュールを読み込みます
import os
# 標準ライブラリのパス操作モジュールを読み込みます
from pathlib import Path
# 標準ライブラリのPOSIXパス正規化モジュールを読み込みます
import posixpath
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
# ワーカー実行環境区分（env_type / env_policy）の正規3値SSOTを定義します
VALID_ENV_TYPES: Tuple[str, ...] = ("local", "local-vm", "cloud")
# 標準9工程キーからワーカーコマンドキーへの正本対応表を定義します
WORKFLOW_STAGE_TO_WORKER_STAGE: Dict[str, str] = {
    # Stage A PBI起票工程です
    "A-Plan": "stage_a",
    # Stage A 独立AIレビュー工程です
    "A-Review": "review_ai",
    # Stage B-1 要件定義工程です
    "B1-Req": "stage_b1_req",
    # Stage B-2 方式設計工程です
    "B2-Arch": "stage_b2_arch",
    # Stage B-3 詳細設計工程です
    "B3-Detail": "stage_b3_detail",
    # Stage B-4 実装工程です
    "B4-Impl": "stage_b4_impl",
    # Stage B-5 テスト工程です
    "B5-Test": "stage_b5_test",
    # Stage B-6 RTM更新工程です
    "B6-RTM": "stage_b6_rtm",
    # Stage B 最終独立レビュー工程です
    "B-Review": "stage_b_review",
}
# ワーカーコマンドキーから標準9工程キーへの逆引き対応表をSSOT生成します
WORKER_STAGE_TO_WORKFLOW_STAGE: Dict[str, str] = {
    # 正本辞書のキーと値を反転させます
    worker_k: wf_k
    for wf_k, worker_k in WORKFLOW_STAGE_TO_WORKER_STAGE.items()
}
# CLIフラグの値を二重クォート・単クォート・空白非含有トークンで捕捉する共通パターンです
_FLAG_VALUE_CAPTURE_PATTERN: str = r"(?:\"(?P<val_dq>[^\"]+)\"|'(?P<val_sq>[^']+)'|(?P<val_bare>\S+))"
# HTTP直接実行の監査コマンド表記（HTTP POST <url> (<model>)）を解析する正規表現です
_HTTP_AUDIT_MODEL_RE = re.compile(r"^HTTP\s+POST\s+\S+\s+\(([^)]*)\)\s*$")
# ローカルLLMの位置引数モデル指定（run <model>）を抽出する正規表現です
_LOCAL_RUN_MODEL_RE = re.compile(r"\brun\s+(?:\"([^\"]+)\"|'([^']+)'|(\S+))")
# worker_commands テンプレートが run {local_model_name} 位置引数方式かを判定する正規表現です
_USES_POSITIONAL_LOCAL_MODEL_RE = re.compile(r"\brun\s+\{local_model_name\}")

# owner/repo形式を検証する正規表現を定義します
REPO_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
# ホスト名への危険文字・制御文字・スキーム混入を検出する正規表現を定義します
UNSAFE_HOST_RE = re.compile(r"[\x00-\x1f\x7f\s;|&`$<>\"'\\/]|://")
# Windowsドライブレター付き絶対パスを検出する正規表現を定義します
WINDOWS_ABS_PATH_RE = re.compile(r"^[A-Za-z]:")


# @spec FN-AUT-205 INT-AUT-205 validateEnvType
# 環境区分文字列（env_policy / env_type / env_override）を正規3値SSOTで厳格検証する関数です
def validate_env_type(raw_env: Any, field_name: str = "env_policy") -> str:
    # 文字列型以外（Noneや数値やbool含む）はすべてERR-VAL-006で拒否します
    if not isinstance(raw_env, str):
        # 型違反をFail-Fastで拒否します
        raise ValueError(
            f"[ERR-VAL-006] {field_name} は {list(VALID_ENV_TYPES)} のいずれかの文字列で指定してください。"
        )
    # 前後空白のみ除去して厳密一致（大文字小文字区別あり）を検査します
    cleaned = raw_env.strip()
    # 正規3値集合に含まれない場合はすべて拒否します
    if cleaned not in VALID_ENV_TYPES:
        # 不正語彙・空文字・大文字混入をFail-Fastで拒否します
        raise ValueError(
            f"[ERR-VAL-006] {field_name} の値が不正です（許可値: {list(VALID_ENV_TYPES)}）: {cleaned!r}"
        )
    # 検証済みの正規環境区分文字列を返却します
    return cleaned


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


# @spec FN-AUT-216 INT-AUT-216 validateRepositoriesStateIsolation
# 全repositories[]のrepo_id重複禁止とstate_file_path非空必須・境界検査・一意性強制を行うSSOT関数です
def validate_repositories_state_isolation(
    repos_raw: Any,
    repo_root: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    # 1件以上のリスト型であることを検証します
    if not isinstance(repos_raw, list) or len(repos_raw) == 0:
        # 空または非配列をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] repositories 配列は1件以上のオブジェクト配列である必要があります。")
    # repo_id重複検知用の正規化済み識別子マップを初期化します
    seen_repo_ids: Dict[str, int] = {}
    # state_file_path重複検知用の相対正規化キーマップを初期化します
    seen_rel_state_keys: Dict[str, int] = {}
    # repo_root指定時の実体絶対パス重複検知マップを初期化します
    seen_abs_state_keys: Dict[str, int] = {}
    # 検証通過済み辞書エントリ一覧を初期化します
    validated_entries: List[Dict[str, Any]] = []
    # 無効エントリを含む全リポジトリ設定を走査して検証します
    for idx, entry in enumerate(repos_raw):
        # エントリが辞書型であることを検証します
        if not isinstance(entry, dict):
            # 非辞書要素をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}] はJSONオブジェクトで指定してください。")
        # repo_id文字列を取得して形式検証します
        repo_id = entry.get("repo_id")
        # 非文字列またはowner/repo形式違反を拒否します
        if not isinstance(repo_id, str) or not REPO_ID_RE.match(repo_id.strip()):
            # 不正repo_idをERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].repo_id は owner/repo 形式で指定してください。")
        # 大小文字・前後空白差を吸収したrepo_id重複判定キーを生成します
        norm_repo_key = repo_id.strip().casefold()
        # 同一repo_idが既に登録済みの場合はFail-Fast拒否します
        if norm_repo_key in seen_repo_ids:
            # 重複インデックスとrepo_idを明示してERR-VAL-006を送出します
            raise ValueError(
                f"[ERR-VAL-006] repositories[{idx}].repo_id が repositories[{seen_repo_ids[norm_repo_key]}] と重複しています: {repo_id.strip()}"
            )
        # 登録済みrepo_idマップへ記録します
        seen_repo_ids[norm_repo_key] = idx

        # state_file_pathキーの存在自体を必須検証します（黙認既定値フォールバック全廃）
        if "state_file_path" not in entry:
            # 欠落をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].state_file_path は必須です。")
        # 生のstate_file_path値を取得します
        raw_state = entry.get("state_file_path")
        # 文字列型かつ非空・非空白のみであることを検証します
        if not isinstance(raw_state, str) or not raw_state.strip():
            # 型不正・None・空文字・空白のみをERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].state_file_path は非空の文字列で指定してください。")
        # 前後空白を除去した相対パス文字列を取得します
        cleaned_state = raw_state.strip()
        # NUL制御文字混入をHTTP 403写像対象文言で遮断します
        if "\x00" in cleaned_state:
            # NUL制御文字混入をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].state_file_path に不正な制御文字(NUL)は指定できません。")
        # POSIX/Windows双方の絶対パス形式を拒否します
        if cleaned_state.startswith(("/", "\\")) or WINDOWS_ABS_PATH_RE.match(cleaned_state):
            # 絶対パス指定をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].state_file_path に絶対パスは指定できません。")
        # 区切り文字をPOSIX形式へ統一し相対正規化します
        norm_rel = posixpath.normpath(cleaned_state.replace("\\", "/"))
        # repo_root未指定時でも先頭..によるルート外脱出をFail-Fast遮断します
        if norm_rel == ".." or norm_rel.startswith("../"):
            # ルート外脱出をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].state_file_path がリポジトリルート外を参照しています。")
        # リポジトリルート自身を指定するパスはHTTP 400写像対象文言（403キーワード非含有）で拒否します
        if norm_rel == ".":
            # ルート自身指定をERR-VAL-006で拒否します
            raise ValueError(f"[ERR-VAL-006] repositories[{idx}].state_file_path にリポジトリルート自身は指定できません。")
        # 大小文字非依存OSでの衝突防止のためcasefold比較キーを生成します
        norm_rel_key = norm_rel.casefold()
        # 相対正規化キーの重複を検査します
        if norm_rel_key in seen_rel_state_keys:
            # 共有衝突をERR-VAL-006で拒否します
            raise ValueError(
                f"[ERR-VAL-006] repositories[{idx}].state_file_path が repositories[{seen_rel_state_keys[norm_rel_key]}] と重複しています（状態ファイル共有不可）。"
            )
        # 相対正規化キーを登録します
        seen_rel_state_keys[norm_rel_key] = idx

        # repo_root指定時は実体パス解決（シンボリックリンク別名・境界検証）でも衝突を検査します
        if repo_root is not None:
            # 黙認既定値補完を禁止した境界検証付きパス解決を実行します
            resolved_abs = resolve_safe_repo_rel_path(
                repo_root=repo_root,
                configured_path=cleaned_state,
                default_rel_path=DEFAULT_STATE_FILE_REL,
                allow_default=False,
            )
            # 解決済み実体パスのcasefold比較キーを生成します
            norm_abs_key = str(resolved_abs).casefold()
            # 実体パス衝突（シンボリックリンク別名等）を検査します
            if norm_abs_key in seen_abs_state_keys:
                # 実体共有衝突をERR-VAL-006で拒否します
                raise ValueError(
                    f"[ERR-VAL-006] repositories[{idx}].state_file_path が実体パスで repositories[{seen_abs_state_keys[norm_abs_key]}] と重複しています（状態ファイル共有不可）。"
                )
            # 実体パスキーを登録します
            seen_abs_state_keys[norm_abs_key] = idx

        # env_policy が明示指定されている場合は正規3値SSOTで厳格検証します（省略時は呼出元で既定local-vm）
        if "env_policy" in entry:
            # null・空文字・空白・大文字・語彙外をすべてERR-VAL-006で拒否します
            validate_env_type(entry["env_policy"], field_name=f"repositories[{idx}].env_policy")
        # 検証通過済みエントリを追加します
        validated_entries.append(entry)
    # 全件検証通過済みリストを返却します
    return validated_entries


# @spec FN-AUT-199 INT-AUT-199 validateAutonomousConfigSchema
# 責務分離型SSOTスキーマ（廃止重複キー拒否・必須項目・境界値・分離一意性）を検証する関数です
def validate_autonomous_config_schema(
    cfg: Any,
    require_repositories: bool = True,
    repo_root: Optional[Path] = None,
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

    # repositories配列の存在と各エントリの分離一意性・基本構造を検証します
    repos_raw = cfg.get("repositories")
    # 必須指定時またはキー存在時に全エントリ厳格検証を実行します
    if require_repositories or ("repositories" in cfg):
        # repo_id重複禁止・state_file_path必須/境界検査/一意性強制を一元実行します
        validate_repositories_state_isolation(repos_raw=repos_raw, repo_root=repo_root)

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
        # repo_root付きでスキーマ検証（シンボリックリンク実体衝突含む）を通過させて返却します
        return validate_autonomous_config_schema(parsed, require_repositories=True, repo_root=repo_root)

    # ファイル不在時は既定辞書ファクトリがあれば呼び出します
    if default_factory is not None:
        # 既定辞書を生成します
        default_cfg = default_factory()
        # 既定辞書自身もrepo_root付きでスキーマ検証してSSOT適合を保証します
        return validate_autonomous_config_schema(default_cfg, require_repositories=True, repo_root=repo_root)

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
    # 明示的なrepo_idが指定された場合は大小文字非依存の完全一致エントリを最優先します
    if isinstance(repo_id, str) and repo_id.strip():
        # 前後空白を除いてcasefold正規化した探索IDを取得します
        target_id_key = repo_id.strip().casefold()
        # repo_id一致エントリを探索します
        for entry in dict_entries:
            # 識別子がcasefold一致した場合はそのエントリを返却します
            if str(entry.get("repo_id", "")).strip().casefold() == target_id_key:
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
    allow_default: bool = True,
) -> Path:
    # リポジトリルートを絶対正規化します
    root_resolved = Path(repo_root).resolve()
    # 未指定またはNoneの場合の扱いをallow_defaultフラグで制御します
    if configured_path is None:
        # 黙認既定値補完が禁止されている場合はFail-Fast拒否します
        if not allow_default:
            # 必須パス欠落をERR-VAL-006で拒否します
            raise ValueError("[ERR-VAL-006] 設定パスは非空の文字列で指定してください。")
        # 既定パス文字列を設定します
        raw_path = default_rel_path
    elif isinstance(configured_path, str):
        # 前後空白を除去した文字列を取得します
        cleaned_str = configured_path.strip()
        # 空文字または空白のみの場合の扱いをallow_defaultフラグで制御します
        if not cleaned_str:
            # 黙認既定値補完が禁止されている場合はFail-Fast拒否します
            if not allow_default:
                # 必須パス空文字をERR-VAL-006で拒否します
                raise ValueError("[ERR-VAL-006] 設定パスは非空の文字列で指定してください。")
            # 既定パス文字列を採用します
            raw_path = default_rel_path
        else:
            # 明示指定された非空パスを採用します
            raw_path = cleaned_str
    else:
        # 文字列以外をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 設定パスは文字列で指定してください。")
    # NUL制御文字混入をHTTP 403写像対象文言で遮断します
    if "\x00" in raw_path:
        # NUL制御文字混入をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 設定パスに不正な制御文字(NUL)は指定できません。")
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
    # state_file_pathキー欠落を黙認補完せずFail-Fast拒否します
    if "state_file_path" not in repo_entry:
        # 必須キー欠落をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 対象リポジトリの state_file_path は必須です。")
    # リポジトリのstate_file_pathを黙認補完なし・境界検証付きで安全解決します
    resolved_path = resolve_safe_repo_rel_path(
        repo_root=repo_root,
        configured_path=repo_entry.get("state_file_path"),
        default_rel_path=DEFAULT_STATE_FILE_REL,
        allow_default=False,
    )
    # 解決先がリポジトリルート自身となる指定はHTTP 400写像対象文言（403キーワード非含有）で拒否します
    if resolved_path == Path(repo_root).resolve():
        # ルート自身指定をERR-VAL-006で拒否します
        raise ValueError("[ERR-VAL-006] 対象リポジトリの state_file_path にリポジトリルート自身は指定できません。")
    # 環境変数MARP_HARNESS_STATE_DIRが空文字以外で設定されている場合は外部永続領域直下へ統一写像します（空白のみもERR-VAL-006で拒否）
    if os.environ.get("MARP_HARNESS_STATE_DIR", "") != "":
        # 共通ランタイムSSOTの境界検証関数を読み込みます
        from harness_runtime_ssot import resolve_harness_state_dir
        # 外部状態ルートを境界検証付きで解決します（不正指定時はERR-VAL-006）
        ext_state_root = resolve_harness_state_dir(repo_root)
        # ロック・ハートビート・PIDファイルと親ディレクトリを一致させるため直下へ配置します
        return ext_state_root / resolved_path.name
    # 検証済みの状態ファイルパスを返却します
    return resolved_path


# @spec FN-AUT-202 INT-AUT-202 resolveUniqueStateFilePaths
# 全repositories[]の分離一意性を厳格検証した上で有効（または全）状態JSONパスを返す関数です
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
    # 検証対象repositories配列を取得します
    repos_raw = cfg.get("repositories") if isinstance(cfg, dict) else None
    # enabled_onlyフィルタ前に全エントリ（無効含む）の必須性・型・境界・一意性をFail-Fast検証します
    validated_entries = validate_repositories_state_isolation(repos_raw=repos_raw, repo_root=repo_root)
    # 外部永続状態ルートが指定されている場合は先に検証取得します（空白のみもERR-VAL-006拒否）
    ext_state_root: Optional[Path] = None
    # 環境変数設定有無をstrip無しで検査します
    if os.environ.get("MARP_HARNESS_STATE_DIR", "") != "":
        # 共通ランタイムSSOTの境界検証関数を読み込みます
        from harness_runtime_ssot import resolve_harness_state_dir
        # 外部状態ルートを確定します
        ext_state_root = resolve_harness_state_dir(repo_root)
    # 順序保持結果リストを初期化します
    resolved_paths: List[Path] = []
    # 外部領域写像時のベースネーム重複検出集合を初期化します
    seen_mapped: set = set()
    # 検証済み全リポジトリエントリを走査します
    for entry in validated_entries:
        # enabled_only指定時は無効リポジトリを結果から除外します
        if enabled_only and not bool(entry.get("enabled", True)):
            # 無効エントリをスキップします
            continue
        # state_file_pathを黙認補完なし・境界検証付きで解決します
        resolved = resolve_safe_repo_rel_path(
            repo_root=repo_root,
            configured_path=entry.get("state_file_path"),
            default_rel_path=DEFAULT_STATE_FILE_REL,
            allow_default=False,
        )
        # 外部状態領域指定時は単一親ディレクトリへ写像しファイル名衝突をFail-Closed拒否します
        if ext_state_root is not None:
            # 写像先パスを算出します
            mapped_path = ext_state_root / resolved.name
            # 比較キーを正規化します
            mapped_key = str(mapped_path).casefold()
            # 重複衝突を検知した場合はERR-VAL-006で拒否します
            if mapped_key in seen_mapped:
                # 重複衝突エラーを送出します
                raise ValueError(f"[ERR-VAL-006] MARP_HARNESS_STATE_DIR 配下で状態ファイル名が重複しています: {resolved.name}")
            # 登録済みキーへ追加します
            seen_mapped.add(mapped_key)
            # 写像済みパスへ差し替えます
            resolved = mapped_path
        # 固有検証済みパスを順序保持で結果リストへ追加します
        resolved_paths.append(resolved)
    # 有効リポジトリ0件時も暗黙フォールバックせずそのまま返却します
    return resolved_paths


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


# @spec FN-AUT-206 INT-AUT-206 buildProviderCliSpec
# プロバイダ定義からプロンプト本文を排した軽量CLI仕様辞書を導出する関数です
def build_provider_cli_spec(provider_cfg: Any) -> Dict[str, Any]:
    # 非辞書入力時は安全な空仕様辞書を返却します
    if not isinstance(provider_cfg, dict):
        # 既定の非抽出可能仕様辞書を返します
        return {
            "execution_mode": "cli",
            "model_flag_template": "",
            "thinking_level_flag_template": "",
            "default_model": "",
            "uses_positional_local_model": False,
        }
    # 実行モードを小文字正規化して取得します（既定cli）
    exec_mode = str(provider_cfg.get("execution_mode") or "cli").strip().lower() or "cli"
    # モデル指定フラグテンプレート文字列を取得します
    model_tpl = str(provider_cfg.get("model_flag_template") or "")
    # 思考レベル指定フラグテンプレート文字列を取得します
    think_tpl = str(provider_cfg.get("thinking_level_flag_template") or "")
    # 既定モデル名文字列を取得します
    default_model = str(provider_cfg.get("default_model") or "")
    # 既に軽量仕様フラグが明示されている場合はそれを尊重します
    if "uses_positional_local_model" in provider_cfg:
        # 既存ブールフラグをそのまま採用します
        uses_pos = bool(provider_cfg.get("uses_positional_local_model"))
    else:
        # worker_commands 辞書から run {local_model_name} 位置引数パターンの有無を判定します
        raw_cmds = provider_cfg.get("worker_commands")
        # 辞書型の場合のみ全コマンドテンプレートを走査します
        uses_pos = (
            isinstance(raw_cmds, dict)
            and any(
                isinstance(cmd_tpl, str) and bool(_USES_POSITIONAL_LOCAL_MODEL_RE.search(cmd_tpl))
                for cmd_tpl in raw_cmds.values()
            )
        )
    # 5キー軽量CLI仕様辞書を返却します
    return {
        "execution_mode": exec_mode,
        "model_flag_template": model_tpl,
        "thinking_level_flag_template": think_tpl,
        "default_model": default_model,
        "uses_positional_local_model": uses_pos,
    }


# @spec FN-AUT-207 INT-AUT-207 compileFlagValueRegex
# フラグテンプレートから値抽出用正規表現を安全生成する内部補助関数です
def _compile_flag_value_regex(template: str, placeholder_name: str) -> Optional[re.Pattern]:
    # プレースホルダ文字列を組み立てます
    token = "{" + placeholder_name + "}"
    # テンプレートが空または対象プレースホルダを含まない場合はNoneを返します
    if not template or token not in template:
        # 抽出不可としてNoneを返却します
        return None
    # テンプレートをプレースホルダ位置で前後2要素へ分割します
    prefix, suffix = template.split(token, 1)
    # プレースホルダを囲む外側クォートを剥がして値内スペースや二重クォート崩れを防止します
    if prefix.endswith('"') and suffix.startswith('"'):
        # 二重クォート対を除去します
        prefix, suffix = prefix[:-1], suffix[1:]
    elif prefix.endswith("'") and suffix.startswith("'"):
        # 単クォート対を除去します
        prefix, suffix = prefix[:-1], suffix[1:]
    # フラグ本体と区切り（空白または=）を分離して正規表現化します
    trimmed_prefix = prefix.rstrip(" \t=")
    # 固定フラグ文字列を安全にエスケープします
    escaped_flag = re.escape(trimmed_prefix)
    # プレースホルダ直前の区切りを空白またはイコール許容で組み立てます
    separator = r"(?:\s+|=)" if (prefix != trimmed_prefix) else ""
    # プレースホルダ直後の固定接尾辞もエスケープします
    escaped_suffix = re.escape(suffix)
    # コンパイル済み正規表現オブジェクトを返却します
    return re.compile(escaped_flag + separator + _FLAG_VALUE_CAPTURE_PATTERN + escaped_suffix)


# @spec FN-AUT-207 INT-AUT-207 extractCapturedValue
# 値キャプチャ正規表現のマッチ結果からクォート除去済み値を取得する内部補助関数です
def _extract_captured_value(match_obj: Optional[re.Match]) -> str:
    # 未一致時は空文字列を返します
    if match_obj is None:
        # 空文字列を返却します
        return ""
    # 名前付きグループまたは位置グループから最初に一致した値を返します
    if match_obj.groupdict():
        # val_dq / val_sq / val_bare の順で非None値を取得します
        for key in ("val_dq", "val_sq", "val_bare"):
            # グループ値を取り出します
            val = match_obj.groupdict().get(key)
            # 一致値を返却します
            if val is not None:
                # 抽出した文字列を返却します
                return str(val)
    # 位置グループを順に走査して一致値を返します
    for grp in match_obj.groups():
        # 非Noneグループを返却します
        if grp is not None:
            # 抽出した文字列を返却します
            return str(grp)
    # 該当なしは空文字列を返却します
    return ""


# @spec FN-AUT-207 INT-AUT-207 extractWorkerCliModelAndThinking
# プロバイダ定義（生辞書または軽量仕様）を正本として実コマンドからモデル・思考レベルを抽出する関数です
def extract_worker_cli_model_and_thinking(
    command_raw: Any,
    provider_cfg: Any,
) -> Dict[str, Any]:
    # プロバイダ定義が辞書型でない場合は例外を出さず抽出不可フラグFalseで安全返却します
    if not isinstance(provider_cfg, dict):
        # 未定義プロバイダ時の安全な戻り値を返します
        return {
            "model_name": "",
            "thinking_level": "",
            "model_extractable": False,
            "thinking_extractable": False,
        }
    # 対象コマンド文字列を正規化します
    cmd_str = str(command_raw or "")
    # 生定義・軽量仕様いずれの形式でも同一契約のCLI仕様へ正規化します
    cli_spec = build_provider_cli_spec(provider_cfg)
    # 抽出結果の初期値を設定します
    extracted_model = ""
    # 抽出済み思考レベルの初期値を設定します
    extracted_thinking = ""
    # モデル抽出可否フラグの初期値です
    model_extractable = False
    # 思考レベル抽出可否フラグの初期値です
    thinking_extractable = False

    # 規則A: execution_mode="http" かつ HTTP POST 表記で始まる場合は括弧内モデル名を抽出します
    if cli_spec["execution_mode"] == "http" and cmd_str.lstrip().startswith("HTTP POST "):
        # HTTP表記から括弧内モデル名を抽出可能として記録します
        model_extractable = True
        # 正規表現でモデル名を解析します
        http_match = _HTTP_AUDIT_MODEL_RE.match(cmd_str.strip())
        # 一致時は前後空白を除いたモデル名（空括弧()なら空文字）を設定します
        if http_match is not None:
            # 括弧内のモデル文字列を取得します
            extracted_model = str(http_match.group(1) or "").strip()
        # HTTP直接送信時は思考レベルフラグを持たないためそのまま返却します
        return {
            "model_name": extracted_model,
            "thinking_level": "",
            "model_extractable": True,
            "thinking_extractable": False,
        }

    # 規則B: model_flag_template が定義されている場合はテンプレート駆動でモデル名を抽出します
    model_re = _compile_flag_value_regex(cli_spec["model_flag_template"], "model_name")
    # テンプレートに {model_name} が含まれている場合
    if model_re is not None:
        # モデル抽出可能フラグを立てます
        model_extractable = True
        # 実コマンドからモデル値を抽出します
        extracted_model = _extract_captured_value(model_re.search(cmd_str))
    # 規則C: model_flag_template が空かつ位置引数 run {local_model_name} 方式の場合は位置引数を抽出します
    elif cli_spec["uses_positional_local_model"]:
        # モデル抽出可能フラグを立てます
        model_extractable = True
        # run 直後の位置引数モデル名を抽出します
        extracted_model = _extract_captured_value(_LOCAL_RUN_MODEL_RE.search(cmd_str))

    # 規則D: thinking_level_flag_template が定義されている場合はテンプレート駆動で思考レベルを抽出します
    think_re = _compile_flag_value_regex(cli_spec["thinking_level_flag_template"], "thinking_level")
    # テンプレートに {thinking_level} が含まれている場合
    if think_re is not None:
        # 思考レベル抽出可能フラグを立てます
        thinking_extractable = True
        # 実コマンドから思考レベル値を抽出します
        extracted_thinking = _extract_captured_value(think_re.search(cmd_str))

    # 抽出結果辞書を返却します
    return {
        "model_name": extracted_model,
        "thinking_level": extracted_thinking,
        "model_extractable": model_extractable,
        "thinking_extractable": thinking_extractable,
    }


# @spec FN-AUT-208 INT-AUT-208 resolveExpectedStageAgent
# resolve_stage_agent_config() と同一優先規則でCHK-03の期待プロバイダ・モデル・思考レベルを解決する関数です
def resolve_expected_stage_agent(
    repo_cfg: Any,
    provider_catalog: Any,
    startup_opts: Any,
    stage_key: str,
) -> Dict[str, Any]:
    # 入力辞書群を安全な辞書型へ正規化します
    repo_map = repo_cfg if isinstance(repo_cfg, dict) else {}
    # プロバイダ仕様カタログ辞書を正規化します
    catalog_map = provider_catalog if isinstance(provider_catalog, dict) else {}
    # 起動オプション辞書を正規化します
    opts_map = startup_opts if isinstance(startup_opts, dict) else {}
    # 工程キー文字列を正規化します
    norm_stage_key = str(stage_key or "").strip()
    # リポジトリ既定プロバイダを取得します
    repo_provider = str(repo_map.get("active_agent_provider") or "antigravity").strip() or "antigravity"
    # リポジトリの stage_agents 辞書を取得します
    stage_agents = repo_map.get("stage_agents")
    # 標準9工程かつ stage_agents に個別定義が存在する場合は startup_opts を継承せず正本解決します
    if (
        norm_stage_key in WORKFLOW_STAGE_TO_WORKER_STAGE
        and isinstance(stage_agents, dict)
        and isinstance(stage_agents.get(norm_stage_key), dict)
    ):
        # 対象工程の上書き設定辞書を取得します
        ov = stage_agents[norm_stage_key]
        # 未指定プロバイダはリポジトリ既定プロバイダへ解決します
        eff_provider = str(ov.get("agent_provider") or repo_provider).strip() or repo_provider
        # 解決済みプロバイダの軽量CLI仕様を取得します
        p_spec = build_provider_cli_spec(catalog_map.get(eff_provider))
        # モデル名が明示（非None）されていれば空文字含めて採用し、未指定時はカタログ既定モデルを使います
        if "model_name" in ov and ov.get("model_name") is not None:
            # 明示指定モデル文字列を採用します
            eff_model = str(ov.get("model_name"))
        else:
            # カタログ既定モデル文字列を採用します
            eff_model = str(p_spec.get("default_model") or "")
        # 未指定思考レベルは startup_opts を継承せず常に "default" とします
        eff_thinking = str(ov.get("thinking_level") or "default").strip() or "default"
        # 工程上書き正本結果を返却します
        return {
            "agent_provider": eff_provider,
            "model_name": eff_model,
            "thinking_level": eff_thinking,
            "source": "stage_override",
        }

    # 標準9工程外（汎用 stage_b 等）または stage_agents 未定義時は startup_opts → repo_cfg の順で解決します
    eff_provider = str(opts_map.get("agent_provider") or repo_provider).strip() or repo_provider
    # 起動オプションに非空モデル名があれば採用し、なければリポジトリ既定モデル名を使います
    eff_model = str(opts_map.get("model_name") or repo_map.get("model_name") or "")
    # 起動オプションの思考レベルを優先し、なければリポジトリ既定値または "default" を使います
    eff_thinking = str(opts_map.get("thinking_level") or repo_map.get("thinking_level") or "default").strip() or "default"
    # 起動オプションまたはリポジトリ既定の解決結果を返却します
    return {
        "agent_provider": eff_provider,
        "model_name": eff_model,
        "thinking_level": eff_thinking,
        "source": "startup_or_repository_default",
    }
