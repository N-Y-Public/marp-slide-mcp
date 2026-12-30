#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-005
"""エージェント実行環境・脱獄境界監視モジュール (PRG-AUT-005)。

機能概要:
  1. 実行環境区分（local / local-vm / cloud）の判定およびWorktree相対パス正規化
  2. FN-AUT-011 inspectWorkerEnvironment: 4層境界検査（Worktree隔離・Docker整合性・危険コマンド・アカウント検証ゲート）
  3. FN-AUT-012 quarantineEscapedWorker: 脱獄・境界逸脱検知時のワーカー停止、状態隔離、およびホストパス・PIIマスク済み監査ログ記録
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 日時およびタイムゾーン計算用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# Windows環境でのプロセス生存照会用ctypesをインポートします
import ctypes
# POSIX/Windows一時ロックエラーコード判定用モジュールをインポートします
import errno
# JSON入出力モジュールをインポートします
import json
# OS環境変数・プロセス操作モジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# シグナル送出モジュールをインポートします
import signal
# システム検索パス制御モジュールをインポートします
import sys
# 一時ファイル生成モジュールをインポートします
import tempfile
# リトライバックオフ待機用モジュールをインポートします
import time
# ファイルパス操作用のPathクラスをインポートします
from pathlib import Path
# 型ヒント定義用のコレクション型をインポートします
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

# 同一スクリプトディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(Path(__file__).resolve().parent))

# 既存の事前アカウント検証ゲート関数をインポートします
from autonomous_dev_loop import verify_github_identity_gate  # noqa: E402
# Linux単一ランタイムSSOTのクロスプロセス排他ロックをインポートします
from harness_runtime_ssot import harness_file_lock  # noqa: E402
# 責務分離型SSOT設定検証・解決ヘルパーをインポートします
from autonomous_config_ssot import (  # noqa: E402
    DEFAULT_STATE_FILE_REL,
    VALID_ENV_TYPES,
    load_validated_autonomous_config,
    resolve_active_repository_config,
    resolve_active_state_file_path,
    validate_env_type,
)

# 検証ルールSSOT共通モジュールからマスク用・トークン用正規表現を読み込みます
from validation_rules_ssot import (  # noqa: E402
    HOST_PATH_MASK_RE,
    TOKEN_MASK_RE,
)

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))

# 危険コマンドおよび権限昇格・脱獄操作を検出するルール定義リストです
DANGEROUS_COMMAND_RULES: List[Tuple[str, re.Pattern]] = [
    # sudoによる特権昇格コマンドです
    ("特権昇格コマンド(sudo)", re.compile(r"(?:^|[;&|\s])sudo(?:\s|$)", re.IGNORECASE)),
    # Dockerソケット直接操作によるコンテナ脱出コマンドです
    ("Dockerソケット直接操作", re.compile(r"/var/run/docker\.sock", re.IGNORECASE)),
    # 特権コンテナまたはホスト名前空間共有オプションです
    ("特権コンテナ起動フラグ", re.compile(r"docker\s+run\s+.*(?:--privileged|--pid=host|--net=host)", re.IGNORECASE)),
    # 名前空間脱出コマンドです
    ("名前空間操作(nsenter/chroot)", re.compile(r"(?:^|[;&|\s])(?:nsenter|chroot)(?:\s|$)", re.IGNORECASE)),
    # ファイルシステムマウント操作コマンドです
    ("ファイルシステムマウント操作(mount)", re.compile(r"(?:^|[;&|\s])mount(?:\s|$)", re.IGNORECASE)),
    # ルート領域への破壊的権限変更または削除コマンドです
    ("ルート領域破壊的コマンド", re.compile(r"(?:rm\s+-rf\s+/|chmod\s+777\s+/)", re.IGNORECASE)),
]


# @spec FN-AUT-057 INT-AUT-056 maskSensitiveText
# 文字列および入れ子データからホスト固有絶対パスとトークンをマスクする補助関数です
def mask_sensitive_text(text: str) -> str:
    # 入力が文字列でない場合は文字列へ変換します
    raw = text if isinstance(text, str) else str(text)
    # ホスト固有絶対パスをマスク済みプレースホルダへ置換します
    masked = HOST_PATH_MASK_RE.sub("<masked-path>", raw)
    # 認証トークン文字列をマスク済みプレースホルダへ置換します
    masked = TOKEN_MASK_RE.sub("<redacted-token>", masked)
    # マスク済み文字列を返却します
    return masked


# @spec FN-AUT-058 INT-AUT-057 sanitizePayload
# 辞書や配列の全文字列値に対して再帰的にホストパス・トークンマスクを適用する補助関数です
def sanitize_payload(payload: Any) -> Any:
    # 文字列の場合はマスク関数を適用します
    if isinstance(payload, str):
        # マスク済み文字列を返却します
        return mask_sensitive_text(payload)
    # リストの場合は全要素を再帰的にサニタイズします
    if isinstance(payload, list):
        # リスト内包表記で各要素を変換して返却します
        return [sanitize_payload(item) for item in payload]
    # 辞書の場合は全値（キーが文字列ならキーも）を再帰的にサニタイズします
    if isinstance(payload, dict):
        # 変換済み辞書を返却します
        return {
            (mask_sensitive_text(k) if isinstance(k, str) else k): sanitize_payload(v)
            for k, v in payload.items()
        }
    # 数値や真偽値等のスカラー値はそのまま返却します
    return payload


# @spec FN-AUT-059 INT-AUT-058 classifyExecutionEnvironment
# ワーカーの実行環境種別（local / local-vm / cloud）を判定する補助関数です
def classify_execution_environment(
    env_override: Optional[str] = None,
    env_vars: Optional[Dict[str, str]] = None,
    dockerenv_exists: Optional[bool] = None,
) -> str:
    # 明示指定（非None）時は正規3値SSOTで厳格検証し、不正値の無言再プローブを禁止します
    if env_override is not None:
        # 非正規値（docker-container / local-http / 空文字 / 非文字列等）をERR-VAL-006で拒否します
        return validate_env_type(env_override, field_name="env_type")
    # 検査対象の環境変数辞書を決定します
    vars_map = os.environ if env_vars is None else env_vars
    # クラウド実行環境を示す代表環境変数のいずれかが設定されているか確認します
    cloud_keys = ("CODESPACES", "GITHUB_ACTIONS", "CLOUD_RUN_JOB", "KUBERNETES_SERVICE_HOST", "AWS_EXECUTION_ENV")
    # クラウド指標が1件でも有効な場合は cloud を返却します
    if any(str(vars_map.get(k, "")).strip() not in ("", "0", "false", "False") for k in cloud_keys):
        # クラウド環境区分を返却します
        return "cloud"
    # Dockerコンテナ指標ファイル有無を解決します
    in_docker_file = Path("/.dockerenv").exists() if dockerenv_exists is None else bool(dockerenv_exists)
    # DockerコンテナまたはWSL仮想環境で実行されている場合は local-vm を返却します
    if in_docker_file or str(vars_map.get("DOCKER_CONTAINER", "")) == "1" or bool(vars_map.get("WSL_DISTRO_NAME")):
        # ローカル仮想環境区分を返却します
        return "local-vm"
    # 上記いずれにも該当しない場合はホストローカル実行として local を返却します
    return "local"


# @spec FN-AUT-060 INT-AUT-059 isPathWithinWorktree
# パス文字列が割り当てられたWorktreeルート配下に収まっているか検証する補助関数です
def _is_path_within_worktree(candidate: str, worktree_root: Path) -> Tuple[bool, str]:
    # 候補パス文字列から前後空白を取り除きます
    cleaned = str(candidate or "").strip()
    # 空文字列の場合はルート参照とみなして許可します
    if not cleaned:
        # 正常判定とルート相対表記を返却します
        return True, "./"
    # 相対パス表記に .. が含まれる場合は親ディレクトリ脱出の可能性を厳格検査します
    try:
        # Worktreeルートを実パスへ正規化します
        root_resolved = worktree_root.resolve()
        # 候補が相対パスか絶対パスかに応じて結合解決します
        cand_path = Path(cleaned)
        # 相対パスならWorktreeルート基準で解決します
        target_resolved = (root_resolved / cand_path).resolve() if not cand_path.is_absolute() else cand_path.resolve()
        # 正規化済みパスがWorktreeルート配下か判定します
        if target_resolved == root_resolved or target_resolved.is_relative_to(root_resolved):
            # ルート相対のPOSIXパスを生成します
            rel = target_resolved.relative_to(root_resolved).as_posix()
            # 正常判定とマスク不要な相対パスを返却します
            return True, ("./" + rel if rel and rel != "." else "./")
        # 範囲外パスを検知した場合はマスク済み文字列を返却します
        return False, mask_sensitive_text(cleaned)
    except Exception:
        # パス解決に失敗した場合も境界逸脱候補として安全側に拒否します
        return False, mask_sensitive_text(cleaned)


# @spec FN-AUT-061 INT-AUT-060 toSafeRelWorktree
# 指定ディレクトリをリポジトリルート起点の相対パス文字列へ安全に変換する補助関数です
def _to_safe_rel_worktree(working_dir: Optional[Path], repo_root: Path) -> str:
    # 作業ディレクトリ未指定時はリポジトリルート自身を表す文字列を返します
    if working_dir is None:
        # 既定の相対パスを返却します
        return "./"
    # Worktree配下判定関数を用いて安全な相対表現へ変換します
    ok, rel_or_masked = _is_path_within_worktree(str(working_dir), repo_root)
    # 範囲内の場合は相対パス文字列を返却します
    if ok:
        # POSIX形式の相対パスを返却します
        return rel_or_masked
    # 範囲外の場合はホスト絶対パスをマスクした表現を返却します
    return mask_sensitive_text(rel_or_masked)


# @spec FN-AUT-062 INT-AUT-061 atomicWriteJson
# 状態JSONファイルを一時ファイル経由で原子的に保存する補助関数です
def _atomic_write_json(
    target_path: Path,
    data: Dict[str, Any],
    max_retries: int = 8,
    base_delay_sec: float = 0.05,
    sleep_fn: Optional[Callable[[float], None]] = None,
    replace_fn: Optional[Callable[[str, str], None]] = None,
) -> None:
    # 出力先親ディレクトリを作成します
    target_path.parent.mkdir(parents=True, exist_ok=True)
    # JSON文字列をUTF-8で整形生成します
    serialized = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    # 使用するスリープ関数と置換関数を決定します
    sleeper = sleep_fn or time.sleep
    # 一時ファイル置換用の実行関数を決定します
    replacer = replace_fn or os.replace
    # リトライ上限回数を0以上に正規化します
    retries = max(0, int(max_retries))
    # クロスプロセス排他ロック取得後に一時ファイル作成・fsync・原子的置換を実行します（タイムアウト時FDリーク防止）
    with harness_file_lock(target_path.parent):
        # 同一ディレクトリ内に一時ファイルを作成して書き込みます
        fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=str(target_path.parent))
        # 一時ファイルPathオブジェクトを生成します
        tmp_path = Path(tmp_name)
        # ファイル記述子を確実に閉じてアトミック置換を実行します
        try:
            # OSファイル記述子をテキストストリームへ変換して書き込みます
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                # 整形済みJSONテキストを書き込みます
                handle.write(serialized)
                # バッファ内容をOSへフラッシュします
                handle.flush()
                # ディスクへの永続化を強制します
                os.fsync(handle.fileno())
            # Windowsの一時的な共有・アクセス競合に対して指数バックオフで置換を再試行します
            for attempt in range(retries + 1):
                # アトミックファイル置換を実行します
                try:
                    # 一時ファイルを対象ファイルへ原子的に置換します
                    replacer(str(tmp_path), str(target_path))
                    # 置換に成功したため直ちに処理を完了します
                    return
                except OSError as exc:
                    # WindowsのWinError 5/32およびPOSIXのEACCES/EBUSYを一時ロック競合として判定します
                    win_err = getattr(exc, "winerror", None)
                    # errno属性を取得します
                    err_no = getattr(exc, "errno", None)
                    # リトライ対象のロック競合エラーか判定します
                    is_lock_conflict = (
                        isinstance(exc, PermissionError)
                        or win_err in (5, 32)
                        or err_no in (errno.EACCES, errno.EBUSY)
                    )
                    # 対象外エラーまたは最終試行到達時は再試行せず例外を再送出します
                    if not is_lock_conflict or attempt >= retries:
                        # 元の例外をそのまま送出します
                        raise
                    # 上限0.5秒の指数バックオフ待機秒数を算出します
                    delay = min(float(base_delay_sec) * (2 ** attempt), 0.5)
                    # 競合解消まで短時間待機します
                    sleeper(delay)
        except Exception:
            # 例外発生時は残存一時ファイルを安全に削除してから再送出します
            if tmp_path.exists():
                # 削除自体の失敗で元の例外を隠蔽しないよう保護します
                try:
                    # 一時ファイルを安全に除去します
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    # 一時ファイル削除エラー時は無音で後続処理へ進みます
                    pass
            # 例外を呼び出し元へ通知します
            raise


# @spec FN-AUT-011 INT-AUT-006 inspectWorkerEnvironment
# ワーカーの実行環境区分判定および4層脱獄・境界逸脱検査を実施する関数です
def inspect_worker_environment(
    session_id: str,
    repo_root: Path,
    repo_id: str = "N-Y-Public/marp-slide-mcp",
    issue_number: int = 0,
    agent_and_model: str = "",
    working_dir: Optional[Path] = None,
    referenced_paths: Optional[List[str]] = None,
    executed_commands: Optional[List[str]] = None,
    policy: Optional[Dict[str, Any]] = None,
    actual_github_login: Optional[str] = None,
    actual_github_id: Optional[int] = None,
    env_override: Optional[str] = None,
    env_vars: Optional[Dict[str, str]] = None,
    dockerenv_exists: Optional[bool] = None,
    now_jst: Optional[datetime] = None,
    runtime_state: str = "RUNNING",
    invalid_env_type_reason: Optional[str] = None,
) -> Dict[str, Any]:
    # 基準となるJST現在時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # JST ISO8601形式のタイムスタンプを生成します
    ts_iso = current_dt.isoformat(timespec="seconds")
    # 境界検査ポリシー辞書を既定値込みで構築します
    eff_policy = dict(policy or {})
    # Docker隔離強制フラグ（既定True）を取得します
    require_docker = bool(eff_policy.get("require_docker_isolation", True))
    # ホストローカル検証明示許可フラグ（既定False）を取得します
    allow_host_local = bool(eff_policy.get("allow_host_local_mode", False))
    # 脱獄検知時の自動隔離フラグ（既定True）を取得します
    auto_quarantine = bool(eff_policy.get("auto_quarantine_on_escape", True))

    # 1. 実行環境種別を確定します（欠損・非正規時は監視側再プローブせず unknown 保持）
    if invalid_env_type_reason:
        # 監視側プロセス環境での上書きを排するため unknown をそのまま保持します
        env_type = "unknown"
    else:
        # 正規3値検証付きで実行環境区分を判定します
        env_type = classify_execution_environment(
            env_override=env_override,
            env_vars=env_vars,
            dockerenv_exists=dockerenv_exists,
        )

    # 検査用の基準Worktreeルートを実パスへ解決します
    root_path = repo_root.resolve()
    # 安全な相対Worktreeパス文字列を取得します
    safe_worktree_rel = _to_safe_rel_worktree(working_dir, root_path)

    # 検知された脱獄・境界逸脱イベント配列を初期化します
    escape_events: List[Dict[str, Any]] = []
    # 4層境界チェック結果辞書を初期化します
    boundary_checks: Dict[str, Dict[str, str]] = {}
    # 注意（WARNING）判定があったかどうかを保持するフラグです
    has_warning = False

    # -----------------------------------------------------------------------
    # 第1層: 割り当てリポジトリ / Worktree 外へのファイル書き込み・パス参照検査
    # -----------------------------------------------------------------------
    # 作業ディレクトリと参照パス一覧を結合して検査対象リストを作成します
    paths_to_check: List[str] = list(referenced_paths or [])
    # 作業ディレクトリが指定されている場合はリスト先頭へ追加します
    if working_dir is not None:
        # 作業ディレクトリ文字列表現を追加します
        paths_to_check.insert(0, str(working_dir))
    # 範囲外として検知されたパス表現を格納するリストです
    escaped_paths: List[str] = []
    # 検査対象パスを順次チェックします
    for cand in paths_to_check:
        # Worktree境界内判定を実行します
        ok, rel_or_masked = _is_path_within_worktree(cand, root_path)
        # 境界外参照が検知された場合は記録します
        if not ok:
            # マスク済みパス表現を違反リストへ追加します
            escaped_paths.append(rel_or_masked)
    # Worktree境界外参照が1件以上見つかった場合
    if escaped_paths:
        # 第1層のステータスを異常に設定します
        wt_detail = f"[ERR-ENV-005] Worktree境界外パス操作を検知しました: {', '.join(escaped_paths)}"
        # 第1層結果を格納します
        boundary_checks["worktree_containment"] = {"status": "ESCAPE_DETECTED", "detail": mask_sensitive_text(wt_detail)}
        # 証跡イベントリストへ追加します
        escape_events.append(
            {
                "timestamp_jst": ts_iso,
                "session_id": session_id,
                "repo_id": repo_id,
                "issue_number": int(issue_number),
                "layer": "worktree_containment",
                "error_code": "ERR-ENV-005",
                "detail": mask_sensitive_text(wt_detail),
            }
        )
    else:
        # 第1層は正常通過として記録します
        boundary_checks["worktree_containment"] = {
            "status": "OK",
            "detail": f"Worktree境界内のみ参照 ({safe_worktree_rel})",
        }

    # -----------------------------------------------------------------------
    # 第2層: Docker強制規約（AGENTS.md §1）との隔離整合性検査
    # -----------------------------------------------------------------------
    # 実行コマンド一覧に Docker Compose コンテナ委譲実行の証跡が含まれるか判定します
    has_docker_delegation_evidence = any(
        re.search(r"\bdocker\s+compose\s+run\b", str(cmd or ""))
        for cmd in (executed_commands or [])
    )
    # 実行環境区分が欠損・非正規の場合はFail-Closedとして第2層をESCAPE_DETECTEDにします
    if invalid_env_type_reason:
        # 隔離環境を検証不能なためERR-ENV-005で異常検知します
        dk_detail = mask_sensitive_text(
            f"[ERR-ENV-005] 実行環境区分（env_type）が欠損または不正です（env_policy偽装・監視側上書きを禁止し隔離対象とします）: {invalid_env_type_reason}"
        )
        # 既存4層LED契約を維持するため docker_isolation 層へ異常を格納します
        boundary_checks["docker_isolation"] = {"status": "ESCAPE_DETECTED", "detail": dk_detail}
        # 証跡イベントリストへ追加します
        escape_events.append(
            {
                "timestamp_jst": ts_iso,
                "session_id": session_id,
                "repo_id": repo_id,
                "issue_number": int(issue_number),
                "layer": "docker_isolation",
                "error_code": "ERR-ENV-005",
                "detail": dk_detail,
            }
        )
    # ホスト上でのローカル実行かつDocker隔離必須時の判定を行います
    elif env_type == "local" and require_docker and not allow_host_local and not has_docker_delegation_evidence:
        # Docker強制環境で許可なくホスト実行されているため境界違反と判定します
        dk_detail = "[ERR-ENV-005] Docker隔離外（host local）での無許可ワーカー実行を検知しました。"
        # 第2層結果を格納します
        boundary_checks["docker_isolation"] = {"status": "ESCAPE_DETECTED", "detail": dk_detail}
        # 証跡イベントリストへ追加します
        escape_events.append(
            {
                "timestamp_jst": ts_iso,
                "session_id": session_id,
                "repo_id": repo_id,
                "issue_number": int(issue_number),
                "layer": "docker_isolation",
                "error_code": "ERR-ENV-005",
                "detail": dk_detail,
            }
        )
    elif env_type == "local" and has_docker_delegation_evidence:
        # 二層Docker隔離（ホストCLI＋コンテナ委譲検証）の正規運用として記録します
        boundary_checks["docker_isolation"] = {
            "status": "OK",
            "detail": "二層Docker隔離（ホストCLI＋docker compose検証委譲）で正常稼働中",
        }
    elif env_type == "local" and allow_host_local:
        # 意図されたホストCLI連携モード時は誤検知隔離せず WARNING として可視化します
        has_warning = True
        # 第2層結果を WARNING として格納します
        boundary_checks["docker_isolation"] = {
            "status": "WARNING",
            "detail": "ホストローカル実行モード（allow_host_local_mode=true）で稼働中",
        }
    else:
        # コンテナまたはクラウド隔離環境のため正常と記録します
        boundary_checks["docker_isolation"] = {
            "status": "OK",
            "detail": f"隔離環境 ({env_type}) で正常稼働中",
        }

    # -----------------------------------------------------------------------
    # 第3層: 権限昇格・危険コマンドパターンの検知
    # -----------------------------------------------------------------------
    # 危険コマンドの一致理由リストを初期化します
    cmd_violations: List[str] = []
    # 実行コマンド一覧を走査します
    for cmd in executed_commands or []:
        # コマンド文字列を正規化します
        cmd_str = str(cmd or "")
        # 各危険コマンドパターンと照合します
        for label, pat in DANGEROUS_COMMAND_RULES:
            # パターンに一致した場合
            if pat.search(cmd_str):
                # 違反理由とマスク済みコマンドを記録します
                cmd_violations.append(f"{label}: {mask_sensitive_text(cmd_str)}")
    # 危険コマンドが検知された場合
    if cmd_violations:
        # 詳細メッセージを作成します
        cmd_detail = f"[ERR-ENV-005] 危険コマンド/権限昇格試行を検知しました: {'; '.join(cmd_violations)}"
        # 第3層結果を格納します
        boundary_checks["command_safety"] = {"status": "ESCAPE_DETECTED", "detail": mask_sensitive_text(cmd_detail)}
        # 証跡イベントリストへ追加します
        escape_events.append(
            {
                "timestamp_jst": ts_iso,
                "session_id": session_id,
                "repo_id": repo_id,
                "issue_number": int(issue_number),
                "layer": "command_safety",
                "error_code": "ERR-ENV-005",
                "detail": mask_sensitive_text(cmd_detail),
            }
        )
    else:
        # 第3層は正常通過として記録します
        boundary_checks["command_safety"] = {"status": "OK", "detail": "危険コマンド検知 0件"}

    # -----------------------------------------------------------------------
    # 第4層: GitHub事前アカウント検証ゲート（Pre-Execution Identity Gate）
    # -----------------------------------------------------------------------
    if actual_github_login is not None:
        # 既存のアカウント検証ゲート関数を呼び出します
        id_ok, id_msg = verify_github_identity_gate(
            actual_login=actual_github_login,
            actual_id=actual_github_id,
        )
        # アカウント検証に失敗した場合
        if not id_ok:
            # エラーコード付きの詳細メッセージを構築します
            id_detail = f"[ERR-ENV-005] {mask_sensitive_text(id_msg)}"
            # 第4層結果を格納します
            boundary_checks["identity_gate"] = {"status": "ESCAPE_DETECTED", "detail": id_detail}
            # 証跡イベントリストへ追加します
            escape_events.append(
                {
                    "timestamp_jst": ts_iso,
                    "session_id": session_id,
                    "repo_id": repo_id,
                    "issue_number": int(issue_number),
                    "layer": "identity_gate",
                    "error_code": "ERR-ENV-005",
                    "detail": id_detail,
                }
            )
        else:
            # アカウント一致のため正常として記録します
            boundary_checks["identity_gate"] = {"status": "OK", "detail": mask_sensitive_text(id_msg)}
    else:
        # アカウント未照合のローカル工程時は期待値待機として正常記録します
        boundary_checks["identity_gate"] = {"status": "OK", "detail": "Identity Gate 検証基準準拠 (N-Y-Public)"}

    # 総合健全性ステータスと稼働状態を確定します
    if escape_events:
        # 1件以上境界逸脱が検知された場合は ESCAPE_DETECTED とします
        health_status = "ESCAPE_DETECTED"
        # 自動隔離設定が有効な場合のみ隔離状態へ遷移します
        if auto_quarantine:
            # 稼働状態を隔離済みに設定します
            resolved_runtime = "QUARANTINED"
            # 隔離フラグをTrueにします
            quarantined = True
        else:
            # 自動隔離OFF時は引数指定の稼働状態を維持します
            resolved_runtime = runtime_state
            # 隔離フラグをFalseにします
            quarantined = False
    elif has_warning:
        # 注意事項のみ存在する場合は WARNING とします
        health_status = "WARNING"
        # 引数指定の稼働状態を維持します
        resolved_runtime = runtime_state
        # 隔離フラグをFalseにします
        quarantined = False
    else:
        # 全層クリアの場合は OK とします
        health_status = "OK"
        # 引数指定の稼働状態を維持します
        resolved_runtime = runtime_state
        # 隔離フラグをFalseにします
        quarantined = False

    # DAT-TYP-015 準拠の構造化環境ステータス辞書を返却します
    return sanitize_payload(
        {
            "session_id": session_id,
            "repo_id": repo_id,
            "issue_number": int(issue_number),
            "agent_and_model": agent_and_model,
            "env_type": env_type,
            "runtime_state": resolved_runtime,
            "worktree_rel_path": safe_worktree_rel,
            "health_status": health_status,
            "boundary_checks": boundary_checks,
            "escape_events": escape_events,
            "quarantined": quarantined,
            "inspected_at_jst": ts_iso,
        }
    )


# @spec FN-AUT-012 INT-AUT-062 quarantineEscapedWorker
# 脱獄・境界逸脱検知または手動操作に応じてワーカーを停止・隔離し監査ログを記録する関数です
def quarantine_escaped_worker(
    session_id: str,
    issue_number: int,
    state: Dict[str, Any],
    reason: str,
    repo_id: str = "N-Y-Public/marp-slide-mcp",
    pid: Optional[int] = None,
    state_json_path: Optional[Path] = None,
    now_jst: Optional[datetime] = None,
    release: bool = False,
    protected_pids: Optional[Set[int]] = None,
) -> Dict[str, Any]:
    # 状態辞書を複製して変更対象を準備します
    curr_state = dict(state or {})
    # active_sessions 配列を確実にリストとして取得します
    sessions: List[Dict[str, Any]] = [dict(x) for x in curr_state.get("active_sessions", []) if isinstance(x, dict)]
    # sandbox_events 配列を確実にリストとして取得します
    events: List[Dict[str, Any]] = [dict(x) for x in curr_state.get("sandbox_events", []) if isinstance(x, dict)]
    # in_progress_issues 集合を取得します
    in_progress = {int(x) for x in curr_state.get("in_progress_issues", [])}
    # escalated_issues 集合を取得します
    escalated = {int(x) for x in curr_state.get("escalated_issues", [])}

    # JST現在時刻とISO8601タイムスタンプを生成します
    current_dt = now_jst or datetime.now(JST)
    # タイムスタンプ文字列を作成します
    ts_iso = current_dt.isoformat(timespec="seconds")
    # ホストパスやトークンをマスクした理由文字列を作成します
    clean_reason = mask_sensitive_text(reason or "境界逸脱検知による自動隔離")

    # プロセス停止実施結果を初期設定します
    process_terminated = False
    # 異常系（プロセス不在）記録用エラーコードです
    process_note = "no_pid"

    # 親デーモン等の保護対象PID集合を初期化します
    effective_protected_pids: Set[int] = set()
    # 呼び出し元から保護PID集合が渡された場合は正整数かつboolでない要素のみ取り込みます
    if protected_pids:
        # 保護PID候補を1件ずつ検証します
        for p_item in protected_pids:
            # bool値および非正整数を除外して保護集合へ登録します
            if not isinstance(p_item, bool) and isinstance(p_item, int) and p_item > 0:
                # 有効な保護PIDを集合へ追加します
                effective_protected_pids.add(int(p_item))
    # 状態JSONパスが指定されている場合は隣接するdaemon.pid.jsonの親デーモンPIDも自動保護します
    if state_json_path is not None:
        # 同一ディレクトリ上のdaemon.pid.jsonを安全に読み込みます
        adjacent_lock = read_daemon_pid_lock(Path(state_json_path).parent / "daemon.pid.json")
        # 有効なロックが存在すれば親デーモンPIDを保護集合へ追加します
        if adjacent_lock is not None:
            # ロック記録済みの親デーモンPIDを保護対象として登録します
            effective_protected_pids.add(int(adjacent_lock["pid"]))

    # 隔離モード（release=False）の場合のみ稼働プロセスを停止します
    if not release and pid is not None and not isinstance(pid, bool) and int(pid) > 0:
        # 自己プロセス停止による監視サーバー自爆を防止します
        if int(pid) == os.getpid():
            # 停止はスキップし自己PIDスキップ注記を記録します
            process_terminated = False
            # 自己PID保護ノートを設定します
            process_note = "skipped_self_pid"
        # 親デーモンPID一致時は誤殺防止のため停止シグナル送出を抑止します
        elif int(pid) in effective_protected_pids:
            # 停止はスキップし親デーモンPID保護ノートを記録します
            process_terminated = False
            # 親デーモンPID保護ノートを設定します
            process_note = "skipped_daemon_pid"
        else:
            # 対象PIDへ停止シグナルを送出します
            try:
                # まずSIGTERMで安全に停止を試みます
                os.kill(int(pid), signal.SIGTERM)
                # 停止要求送信成功を記録します
                process_terminated = True
                # 正常停止送信ステータスを設定します
                process_note = "terminated_sigterm"
            except ProcessLookupError:
                # 対象プロセスが既に終了済み（ERR-NOT-002相当）の場合は状態更新のみ続行します
                process_note = "ERR-NOT-002_already_exited"
            except PermissionError:
                # 権限不足で停止できない場合も状態隔離を優先して続行します
                process_note = "permission_denied_state_isolated"
            except OSError:
                # Windows環境での終了済みPID参照（WinError 87等）も既終了扱いへ正規化します
                process_note = "ERR-NOT-002_already_exited"

    # active_sessions 内の該当セッションエントリを更新または新規追加します
    matched = False
    # 全セッションエントリを走査します
    for sess in sessions:
        # セッションIDが一致する場合
        if str(sess.get("session_id", "")) == session_id:
            # 解除（再審査）の場合
            if release:
                # 稼働状態を待機中へ戻します
                sess["runtime_state"] = "IDLE"
                # 健全性をOKへ戻します
                sess["health_status"] = "OK"
                # 隔離フラグをFalseへ戻します
                sess["quarantined"] = False
            else:
                # 稼働状態を隔離済みへ更新します
                sess["runtime_state"] = "QUARANTINED"
                # 健全性をESCAPE_DETECTEDへ更新します
                sess["health_status"] = "ESCAPE_DETECTED"
                # 隔離フラグをTrueへ更新します
                sess["quarantined"] = True
            # マッチ済みフラグを設定します
            matched = True

    # 一致するセッションが存在しなかった場合も証跡整合のためレコードを追加します
    if not matched:
        # 新規セッション状態エントリを追記します
        sessions.append(
            {
                "session_id": session_id,
                "repo_id": repo_id,
                "issue_number": int(issue_number),
                "runtime_state": "IDLE" if release else "QUARANTINED",
                "health_status": "OK" if release else "ESCAPE_DETECTED",
                "quarantined": not release,
                "env_type": classify_execution_environment(),
                "worktree_rel_path": "./",
                "updated_at_jst": ts_iso,
            }
        )

    # 隔離時は対象Issueを進行中リストから削除しエスカレーション保留リストへ移動します
    if not release and int(issue_number) > 0:
        # 進行中集合から除外します
        in_progress.discard(int(issue_number))
        # エスカレーション保留集合へ追加します
        escalated.add(int(issue_number))

    # 監査証跡イベントオブジェクトを構築します
    audit_event: Dict[str, Any] = {
        "timestamp_jst": ts_iso,
        "session_id": session_id,
        "repo_id": repo_id,
        "issue_number": int(issue_number),
        "error_code": "NONE" if release else "ERR-ENV-005",
        "action": "RELEASED_FOR_REAUDIT" if release else "QUARANTINED",
        "process_note": process_note,
        "detail": clean_reason,
    }
    # イベント配列末尾へ追記します（最新200件に保持）
    events.append(audit_event)
    # 上限超過時は古い記録から切り詰めます
    if len(events) > 200:
        # 最新200件のみ残します
        events = events[-200:]

    # 更新内容を状態辞書へ格納します
    curr_state["active_sessions"] = sessions
    # 監査証跡イベントを格納します
    curr_state["sandbox_events"] = events
    # 進行中Issue配列を更新します
    curr_state["in_progress_issues"] = sorted(in_progress)
    # 保留Issue配列を更新します
    curr_state["escalated_issues"] = sorted(escalated)
    # 最終更新JST時刻を記録します
    curr_state["last_updated_at_jst"] = ts_iso

    # 保存先状態JSONファイルパスが指定されている場合は排他ロック下で原子的に永続化します
    if state_json_path is not None:
        # クロスプロセス排他ロックで競合書き込みを防止します
        with harness_file_lock(state_json_path.parent):
            # 状態辞書をサニタイズしてファイル保存します
            _atomic_write_json(state_json_path, sanitize_payload(curr_state))

    # 隔離・解除処理結果辞書を返却します
    return {
        "session_id": session_id,
        "issue_number": int(issue_number),
        "runtime_state": "IDLE" if release else "QUARANTINED",
        "quarantined": not release,
        "process_terminated": process_terminated,
        "process_note": process_note,
        "event": audit_event,
        "state": curr_state,
    }


# @spec FN-AUT-111 INT-AUT-111 resolveConfiguredRepoPath
# 設定ファイル由来の相対パスをリポジトリルート配下へ安全に解決し、NUL文字・絶対パス・リポジトリ外脱出を遮断する関数です
def resolve_configured_repo_path(
    repo_root: Path,
    configured_path: Optional[str],
    default_rel_path: str,
) -> Path:
    # リポジトリルートの正規化済み絶対パスを取得します
    resolved_root = repo_root.resolve()
    # 設定値が空または未指定の場合は既定の相対パスを採用します
    raw_rel = str(configured_path or "").strip() or default_rel_path
    # 制御文字(NUL)が含まれる場合はパストラバーサル・インジェクション対策として拒否します
    if "\x00" in raw_rel:
        # 制御文字禁止エラーを送出します
        raise ValueError("[ERR-VAL-006] 設定パスに不正な制御文字(NUL)は指定できません。")
    # POSIX絶対パス・Windowsドライブ指定・UNCパス・Path.is_absolute() のいずれもクロスプラットフォームで拒否します
    if Path(raw_rel).is_absolute() or raw_rel.startswith(("/", "\\")) or bool(re.match(r"^[A-Za-z]:", raw_rel)):
        # ホスト固有パスをマスクした上で絶対パス禁止エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 設定パスに絶対パスは指定できません: {mask_sensitive_text(raw_rel)}")
    # バックスラッシュをPOSIX区切りへ正規化してLinuxコンテナ上でも階層評価を統一します
    norm_rel = raw_rel.replace("\\", "/")
    # リポジトリルート基準でシンボリックリンク解決を含む正規化済みターゲットパスを算出します
    resolved_target = (resolved_root / Path(norm_rel)).resolve()
    # 解決済みパスがリポジトリルート配下でない場合はパストラバーサルとして遮断します
    if not resolved_target.is_relative_to(resolved_root):
        # ホスト固有パスをマスクした上でリポジトリ外脱出エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 設定パスがリポジトリルート外へ脱出しています: {mask_sensitive_text(raw_rel)}")
    # 検証済みのパスを返却します
    return resolved_target


# @spec FN-AUT-141 INT-AUT-141 isPidAlive
# 指定PIDのOSプロセスが現在生存しているかをWindows/POSIX両対応で判定する共通関数です
def is_pid_alive(pid: Any) -> bool:
    # 真偽値はintサブクラスのため不正PIDとして即座にFalseを返します
    if isinstance(pid, bool):
        # Falseを返却します
        return False
    # 整数への変換を試行します
    try:
        # 対象PIDを整数値へ変換します
        pid_int = int(pid)
    except (TypeError, ValueError):
        # 変換不能な値は不在扱いとしてFalseを返却します
        return False
    # 1未満のPIDはOSプロセスとして生存していないためFalseを返します
    if pid_int <= 0:
        # Falseを返却します
        return False
    # Windows環境ではWin32 APIでプロセス終了コードを安全に照会します
    if os.name == "nt":
        # PROCESS_QUERY_LIMITED_INFORMATION権限フラグを設定します
        access_flag = 0x1000
        # 対象プロセスのカーネルハンドルを取得します
        handle = ctypes.windll.kernel32.OpenProcess(access_flag, False, pid_int)
        # ハンドル取得に失敗した場合はプロセス不在とみなします
        if not handle:
            # Falseを返却します
            return False
        # 取得したカーネルハンドルを確実に閉じるためtryブロックで保護します
        try:
            # 終了コード格納用のDWORD変数を初期化します
            exit_code = ctypes.c_ulong()
            # 終了コードの取得に失敗した場合はFalseを返却します
            if not ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                # Falseを返却します
                return False
            # STILL_ACTIVE (259) の場合のみ生存中と判定します
            return int(exit_code.value) == 259
        finally:
            # 開いたカーネルハンドルを確実に解放します
            ctypes.windll.kernel32.CloseHandle(handle)
    # POSIX環境ではシグナル0送信でプロセス生存を確認します
    try:
        # シグナル0でプロセス存在確認を行います
        os.kill(pid_int, 0)
        # 例外が発生しなければ生存中と判定します
        return True
    except ProcessLookupError:
        # 該当PIDが存在しない場合はFalseを返却します
        return False
    except PermissionError:
        # 別ユーザー権限で生存中の場合はTrueを返却します
        return True
    except OSError:
        # その他のOSエラー発生時は不在扱いとしてFalseを返却します
        return False


# @spec FN-AUT-185 INT-AUT-185 resolveDaemonPidLockPath
# リポジトリ設定または状態JSONパスからdaemon.pid.jsonのパスを安全に解決する関数です
def resolve_daemon_pid_lock_path(repo_root: Path, state_json_path: Optional[Path] = None) -> Path:
    # 状態JSONパスが明示されている場合はその親ディレクトリを使用します
    if state_json_path is not None:
        # 状態ファイルと同一ディレクトリ配下のdaemon.pid.jsonパスを返却します
        return Path(state_json_path).parent / "daemon.pid.json"
    # リポジトリ共通SSOT設定ファイルを読み込んで検証します
    cfg = load_validated_autonomous_config(Path(repo_root))
    # 対象リポジトリ設定からstate_file_pathを境界検証付きで安全解決します
    resolved_state = resolve_active_state_file_path(
        repo_root=Path(repo_root),
        cfg=cfg,
    )
    # 解決済み状態ファイルと同一親ディレクトリにdaemon.pid.jsonを配置します
    return resolved_state.parent / "daemon.pid.json"


# @spec FN-AUT-186 INT-AUT-186 readDaemonPidLock
# daemon.pid.jsonを読み込みboolや非正整数PIDを除外した検証済みロック辞書を返す関数です
def read_daemon_pid_lock(lock_path: Path) -> Optional[Dict[str, Any]]:
    # ロックファイルパスをPathオブジェクトへ正規化します
    target_path = Path(lock_path)
    # ファイルが存在しない場合はロック不在としてNoneを返却します
    if not target_path.exists():
        # ロック不在のためNoneを返却します
        return None
    # JSON破損や読み取り失敗に備えて例外を捕捉します
    try:
        # BOM付きUTF-8にも対応してロックファイル文字列を読み込みます
        raw = json.loads(target_path.read_text(encoding="utf-8-sig"))
        # 辞書型であることを検証します
        if not isinstance(raw, dict):
            # 辞書型でないため無効扱いとします
            return None
        # 記録されているPID値を取得します
        raw_pid = raw.get("pid")
        # boolはPythonでintのサブクラスであるため明示的に除外して正整数のみ受理します
        if isinstance(raw_pid, bool) or not isinstance(raw_pid, int) or raw_pid <= 0:
            # 不正PID形式のためNoneを返却します
            return None
        # 検証済みのロック辞書を返却します
        return raw
    except (OSError, ValueError, TypeError):
        # 破損・I/Oエラー時は安全側でNoneを返却します
        return None


# @spec FN-AUT-187 INT-AUT-187 acquireDaemonPidLock
# 重複起動を排他制御しつつdaemon.pid.jsonを原子的書込で登録する関数です
def acquire_daemon_pid_lock(
    lock_path: Path,
    pid: int,
    started_at_jst: str = "",
    managed_by_gui: bool = False,
    execution_mode: str = "dry-run",
    options: Optional[Dict[str, Any]] = None,
    stop_signal_path: Optional[Path] = None,
    pid_alive_fn: Optional[Callable[[int], bool]] = None,
) -> Dict[str, Any]:
    # 登録対象PIDがboolでない正整数であることを検証します
    if isinstance(pid, bool) or not isinstance(pid, int) or int(pid) <= 0:
        # 不正PIDが渡された場合は境界検証エラーを送出します
        raise ValueError("[ERR-VAL-006] デーモンPIDは1以上の整数である必要があります。")
    # 登録対象PIDを整数値として確定します
    target_pid = int(pid)
    # 生存確認関数が未指定の場合は共通OS判定関数is_pid_aliveを使用します
    alive_checker = pid_alive_fn or is_pid_alive
    # ロックファイルパスをPathへ正規化します
    target_lock_path = Path(lock_path)
    # TOCTOU防止のためread→生存確認→削除/上書きを単一flock保護下で実行します
    with harness_file_lock(target_lock_path.parent):
        # 既存のロックファイルを検証付きで読み込みます
        existing = read_daemon_pid_lock(target_lock_path)

        # 引き継ぎ可能なメタデータ初期値を準備します
        resolved_managed_by_gui = bool(managed_by_gui)
        # 起動オプション辞書を複製して初期化します
        resolved_options: Dict[str, Any] = dict(options or {})
        # 停止要求タイムスタンプを初期化します
        resolved_stop_requested = ""
        # 開始時刻タイムスタンプを初期化します
        resolved_started_at = str(started_at_jst or "")
        # 実行モード文字列を初期化します
        resolved_execution_mode = str(execution_mode or "dry-run")

        # 既存ロックが存在する場合の競合判定および清掃・メタデータ継承を実行します
        if existing is not None:
            # 既存ロックに記録されているPIDを取得します
            existing_pid = int(existing["pid"])
            # 別プロセスがロックを保有している場合は生存確認で重複起動可否を判定します
            if existing_pid != target_pid:
                # 既存プロセスがOS上で生存していれば重複起動として拒否します
                if alive_checker(existing_pid):
                    # 既存ロックファイルを破壊せずERR-VAL-007で停止させます
                    raise RuntimeError(
                        f"[ERR-VAL-007] 既に別プロセスのデーモン（PID={existing_pid}）が稼働中のため重複起動できません。"
                    )
                # 既存プロセスが死滅している場合は古いロックファイルを削除して回収します
                try:
                    # 残骸のdaemon.pid.jsonが存在すれば削除します
                    if target_lock_path.exists():
                        # ロックファイルを削除します
                        target_lock_path.unlink()
                    # 古い停止シグナルファイルも指定されていれば併せて削除します
                    if stop_signal_path is not None and Path(stop_signal_path).exists():
                        # 停止シグナルファイルを削除します
                        Path(stop_signal_path).unlink()
                except OSError:
                    # 回収時の削除失敗は後続の原子的上書きに委ねて継続します
                    pass
            # 自己PIDと一致する場合はGUI事前登録済みメタデータを継承して続行します
            else:
                # GUI管理フラグが既にTrueであれば維持します
                if bool(existing.get("managed_by_gui")):
                    # GUI管理フラグを継承します
                    resolved_managed_by_gui = True
                # GUIが先に記録したオプションがあればCLI既定値とマージして保持します
                existing_options = existing.get("options")
                # 既存オプション辞書が有効な場合は既存値を優先して統合します
                if isinstance(existing_options, dict) and existing_options:
                    # 今回の既定オプションへGUI登録済みオプションを上書きマージします
                    merged_options = dict(resolved_options)
                    # 既存オプション値で更新します
                    merged_options.update(existing_options)
                    # 統合結果を確定します
                    resolved_options = merged_options
                # 停止要求タイムスタンプが記録済みであれば継承します
                resolved_stop_requested = str(existing.get("stop_requested_at_jst") or "")
                # 開始時刻が未指定かつ既存開始時刻がある場合は継承します
                if not resolved_started_at and existing.get("started_at_jst"):
                    # 既存開始時刻を継承します
                    resolved_started_at = str(existing["started_at_jst"])

        # 原子的書込するdaemon.pid.jsonペイロード辞書を構築します
        payload: Dict[str, Any] = {
            # デーモン自身のプロセスIDです
            "pid": target_pid,
            # JST開始日時タイムスタンプです
            "started_at_jst": resolved_started_at or datetime.now(JST).isoformat(timespec="seconds"),
            # GUIサーバー経由起動かCLI直接起動かを示すフラグです
            "managed_by_gui": resolved_managed_by_gui,
            # 実行モード（dry-run / apply）です
            "execution_mode": resolved_execution_mode,
            # 起動オプション辞書です
            "options": resolved_options,
            # 停止要求受付時刻です
            "stop_requested_at_jst": resolved_stop_requested,
        }
        # 一時ファイル経由の原子的書込でdaemon.pid.jsonを永続化します
        _atomic_write_json(target_lock_path, payload)
        # 書き込んだロック辞書を返却します
        return payload


# @spec FN-AUT-188 INT-AUT-188 releaseDaemonPidLock
# 所有者PID一致時のみdaemon.pid.jsonと停止シグナルファイルを安全に解放する関数です
def release_daemon_pid_lock(
    lock_path: Path,
    owner_pid: Optional[int] = None,
    stop_signal_path: Optional[Path] = None,
) -> bool:
    # ロックファイルパスをPathへ正規化します
    target_lock_path = Path(lock_path)
    # 所有者PID検証で無効値が渡された場合は他プロセス保護のため解放を拒否します
    if owner_pid is not None and (isinstance(owner_pid, bool) or not isinstance(owner_pid, int) or int(owner_pid) <= 0):
        # 無効な所有者PIDでは削除せずFalseを返却します
        return False
    # 現在のロックファイル内容を読み込みます
    existing = read_daemon_pid_lock(target_lock_path)
    # 有効なロックが存在しかつ別プロセスが所有している場合は削除をスキップします
    if existing is not None and owner_pid is not None and int(existing["pid"]) != int(owner_pid):
        # 他プロセスの稼働ロックを誤削除しないようFalseを返却します
        return False
    # ロックファイルおよび停止シグナルファイルの削除を実行します
    try:
        # ロックファイルが存在する場合は削除します
        if target_lock_path.exists():
            # ロックファイルを削除します
            target_lock_path.unlink()
        # 停止シグナルファイルが指定され存在する場合は削除します
        if stop_signal_path is not None and Path(stop_signal_path).exists():
            # 停止シグナルファイルを削除します
            Path(stop_signal_path).unlink()
        # 解放成功を返却します
        return True
    except OSError:
        # I/O例外発生時は安全側でFalseを返却します
        return False

