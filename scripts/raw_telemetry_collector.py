#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-009
"""生データリアルタイム監視・真実性検証コレクターモジュール (PRG-AUT-009)。

機能概要:
  1. FN-AUT-123〜128: 実実行コマンド監査台帳（JSONL, 最大500件）およびコンソール生出力（最大1,000行）のマスク付き記録・読込
  2. FN-AUT-129〜131: 完全読み取り専用固定コマンド（shell=False, 5秒タイムアウト）によるDocker・生成AI/Git/API・ホストPC生データ収集
  3. FN-AUT-132〜133: 7軸真実性クロスチェック生成と統合生データスナップショット収集
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 並列プローブ実行用のスレッドプールエグゼキュータをインポートします
from concurrent.futures import ThreadPoolExecutor
# 日時およびタイムゾーン計算用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# Windows一時ロック競合エラー判定用モジュールをインポートします
import errno
# ファイル鮮度検証用ハッシュモジュールをインポートします
import hashlib
# JSON入出力モジュールをインポートします
import json
# OS環境・プロセス確認用モジュールをインポートします
import os
# 実行プラットフォーム判定用モジュールをインポートします
import platform
# 正規表現マッチングモジュールをインポートします
import re
# コマンド存在確認用モジュールをインポートします
import shutil
# 読み取り専用固定コマンド実行用モジュールをインポートします
import subprocess
# システムパス制御用モジュールをインポートします
import sys
# 原子的置換用一時ファイル生成モジュールをインポートします
import tempfile
# スレッド排他制御用モジュールをインポートします
import threading
# 経過時間計測およびバックオフ待機用モジュールをインポートします
import time
# ファイルパス操作用のPathクラスをインポートします
from pathlib import Path
# 型ヒント定義用のコレクション型をインポートします
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

# 同一スクリプトディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(Path(__file__).resolve().parent))
# 検証ルールSSOT共通モジュールからPBI正規表現を読み込みます
from validation_rules_ssot import PAT_PBI  # noqa: E402

# 既存のサニタイズ・マスク・共通パス安全解決関数群をインポートします
from sandbox_monitor import (  # noqa: E402
    mask_sensitive_text,
    resolve_configured_repo_path,
    sanitize_payload,
)
# 責務分離型SSOT設定検証・解決ヘルパーをインポートします
from autonomous_config_ssot import (  # noqa: E402
    DEFAULT_STATE_FILE_REL,
    WORKER_STAGE_TO_WORKFLOW_STAGE,
    build_provider_cli_spec,
    extract_worker_cli_model_and_thinking,
    resolve_active_repository_config,
    resolve_active_state_file_path,
    resolve_expected_stage_agent,
    validate_autonomous_config_schema,
)
# Linuxクロスプロセス排他ロック・世代ローテーション追記SSOTを読み込みます
from harness_runtime_ssot import (  # noqa: E402
    MAX_LOG_GENERATIONS,
    RAW_AUDIT_MAX_BYTES,
    RAW_CONSOLE_MAX_BYTES,
    append_rotating_log_line,
    harness_file_lock,
)

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))

# 許可される読み取り専用セクション一覧を定義します
ALLOWED_RAW_SECTIONS = ("all", "summary", "commands", "console", "docker", "ai", "host")
# 許可されるコンソールチャネル一覧を定義します
ALLOWED_CONSOLE_CHANNELS = ("all", "daemon", "worker", "dod", "launcher")

# コマンド台帳の最大保持件数を定義します
DEFAULT_MAX_AUDIT_ENTRIES = 500
# コンソール生出力の最大保持行数を定義します
DEFAULT_MAX_CONSOLE_LINES = 1000
# 各コマンドstdout/stderrの最大記録バイト数を定義します
DEFAULT_MAX_OUTPUT_BYTES = 16384
# ライブプローブの標準タイムアウト秒数を定義します
DEFAULT_PROBE_TIMEOUT_SEC = 5.0
# Docker詳細プローブの対象コンテナ上限件数を定義します
DEFAULT_MAX_DOCKER_CONTAINERS = 10
# ホストプロセス一覧の上限件数を定義します
DEFAULT_MAX_HOST_PROCESSES = 100

# 環境変数やPowerShell引数内のシークレット代入を検出する正規表現です
SECRET_KV_MASK_RE = re.compile(
    r"(?i)(\$env:(?:GITHUB_TOKEN|GH_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|GEMINI_API_KEY|AUTONOMOUS_GUI_TOKEN|[A-Z0-9_]*(?:TOKEN|API_KEY|SECRET|PASSWORD))\s*=\s*['\"]?)([^'\"\s;]+)(['\"]?)"
    r"|(\b(?:GITHUB_TOKEN|GH_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|GEMINI_API_KEY|AUTONOMOUS_GUI_TOKEN|[A-Z0-9_]*(?:TOKEN|API_KEY|SECRET|PASSWORD))\s*[=:]\s*['\"]?)([^'\"\s,;]+)(['\"]?)"
)
# 代表的なAPIキー接頭辞（sk-*, AIza*）を検出する正規表現です
PROVIDER_KEY_MASK_RE = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|AIza[A-Za-z0-9_-]{16,})\b")

# 生データログの既定相対パス定数を定義します
DEFAULT_RAW_COMMAND_AUDIT_REL = "docs/reports/raw_command_audit.jsonl"
# コンソール生出力の既定相対パス定数を定義します
DEFAULT_RAW_CONSOLE_OUTPUT_REL = "docs/reports/raw_console_output.log"
# ハーネス自身のリポジトリルート定数を定義します
_HARNESS_REPO_ROOT = Path(__file__).resolve().parents[1]
# 生ログ書込抑止環境変数の真値集合を定義します
_RAW_DISABLE_TRUTHY_VALUES = ("1", "true", "yes", "on")

# 複数スレッドからの同時ファイル追記を保護するロックオブジェクトです
_RAW_FILE_LOCK = threading.Lock()


# @spec FN-AUT-226 INT-AUT-226 isRawTelemetryWriteDisabled
# 環境変数 AUTONOMOUS_DISABLE_RAW_TELEMETRY の真偽を単一箇所で判定する関数です
def is_raw_telemetry_write_disabled(env_vars: Optional[Dict[str, str]] = None) -> bool:
    # 検査対象の環境変数辞書を決定します
    source = env_vars if env_vars is not None else os.environ
    # 環境変数値を前後空白除去・小文字化して取得します
    raw_val = str(source.get("AUTONOMOUS_DISABLE_RAW_TELEMETRY", "") or "").strip().lower()
    # 許可された真値集合に含まれるかを返却します
    return raw_val in _RAW_DISABLE_TRUTHY_VALUES


# @spec FN-AUT-227 INT-AUT-227 _shouldSuppressRawTelemetryWrite
# 境界検証済み出力先パスに対して環境変数抑止またはunittest時の実リポジトリ誤書込遮断を判定する関数です
def _should_suppress_raw_telemetry_write(target_path: Path) -> Optional[str]:
    # 環境変数による明示的な書込抑止を優先判定します
    if is_raw_telemetry_write_disabled():
        # 環境変数抑止の理由コードを返却します
        return "disabled_by_env"
    # unittest実行中の場合のみハーネス実リポジトリの既定生ログパス保護を検査します
    if "unittest" in sys.modules:
        # ハーネス実リポジトリの既定生ログ2ファイルの解決済みパス集合を構築します
        try:
            # 対象パスを絶対正規化します
            resolved_target = target_path.resolve()
            # 保護対象のコマンド監査・コンソール生出力の正規化パスを列挙します
            protected_paths = (
                (_HARNESS_REPO_ROOT / DEFAULT_RAW_COMMAND_AUDIT_REL).resolve(),
                (_HARNESS_REPO_ROOT / DEFAULT_RAW_CONSOLE_OUTPUT_REL).resolve(),
            )
            # 保護対象パスと一致した場合は書込を遮断します
            if resolved_target in protected_paths:
                # unittest実リポジトリ保護の理由コードを返却します
                return "blocked_unittest_real_repo_write"
        except Exception:
            # パス解決に失敗した場合は通常判定へ戻します
            return None
    # 抑止不要のためNoneを返却します
    return None


# @spec FN-AUT-228 INT-AUT-228 resetRawTelemetryLogs
# 境界検証および排他ロック下でローカル生ログを安全に削除し相対POSIXパス結果を返す関数です
def reset_raw_telemetry_logs(
    repo_root: Path,
    target: str = "all",
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 対象指定文字列を前後空白除去・小文字化して正規化します
    clean_target = str(target if target is not None else "all").strip().lower()
    # 許可された削除対象識別子マップを定義します
    target_rel_map: Dict[str, Tuple[str, ...]] = {
        # コマンド監査台帳のみを対象とします
        "commands": (DEFAULT_RAW_COMMAND_AUDIT_REL,),
        # コンソール生出力のみを対象とします
        "console": (DEFAULT_RAW_CONSOLE_OUTPUT_REL,),
        # コマンド監査台帳とコンソール生出力の双方を対象とします
        "all": (DEFAULT_RAW_COMMAND_AUDIT_REL, DEFAULT_RAW_CONSOLE_OUTPUT_REL),
    }
    # 許可値以外はERR-VAL-006で拒否します
    if clean_target not in target_rel_map:
        # 不正な対象指定エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 生ログ初期化対象 target が不正です: {target}（許可値: all / commands / console）")
    # 対象相対パス群を境界検証付きで解決します
    resolved_targets: List[Tuple[str, Path]] = []
    # 対象相対パスを順に検証解決します
    for rel_str in target_rel_map[clean_target]:
        # リポジトリ境界内であることを保証します
        safe_path = resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=rel_str,
            default_rel_path=rel_str,
        )
        # 相対パスと解決済みPathの組を保持します
        resolved_targets.append((rel_str, safe_path))
    # 削除済み・未存在の相対パス記録リストを初期化します
    deleted_files: List[str] = []
    # 未存在ファイルの相対パスリストを初期化します
    missing_files: List[str] = []
    # スレッドロック下で対象ファイルを安全に削除します
    with _RAW_FILE_LOCK:
        # 解決済みの全対象ファイルを処理します
        for rel_str, safe_path in resolved_targets:
            # ファイルが存在する場合は削除してdeleted_filesへ記録します
            if safe_path.is_file():
                # OSエラーは呼び出し元で捕捉させるためそのまま送出します
                safe_path.unlink(missing_ok=True)
                # 削除済み相対パスを追加します
                deleted_files.append(rel_str)
            else:
                # 既に存在しない場合は冪等にmissing_filesへ記録します
                missing_files.append(rel_str)
    # 実行完了のJST時刻文字列を生成します
    reset_at_jst = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")
    # ホスト絶対パスを含まない結果辞書を返却します
    return {
        "target": clean_target,
        "deleted_files": deleted_files,
        "missing_files": missing_files,
        "reset_at_jst": reset_at_jst,
    }


# @spec FN-AUT-123 INT-AUT-123 maskRawTelemetryText
# 生データ文字列からホスト絶対パス・認証トークン・シークレット環境変数値を常時マスクする関数です
def mask_raw_telemetry_text(text: str) -> str:
    # 入力が文字列でない場合は文字列へ変換します
    raw = text if isinstance(text, str) else str(text)
    # 既存のホスト絶対パスおよびGitHub/Bearerトークンマスクを適用します
    masked = mask_sensitive_text(raw)
    # 環境変数代入形式およびPowerShell $env:形式のシークレット値をマスクします
    def _replace_kv(match: re.Match) -> str:
        # PowerShell $env:KEY=VALUE パターン一致時のプレフィックスとクォートを保持します
        if match.group(1) is not None:
            # キー名部分と末尾クォートを保ったまま値のみマスクします
            return f"{match.group(1)}<redacted-token>{match.group(3) or ''}"
        # 一般の KEY=VALUE / KEY: VALUE パターン一致時のマスク結果を返却します
        return f"{match.group(4)}<redacted-token>{match.group(6) or ''}"

    # シークレットキー値ペアを正規表現で置換します
    masked = SECRET_KV_MASK_RE.sub(_replace_kv, masked)
    # 代表的なプロバイダAPIキー接頭辞をマスクします
    masked = PROVIDER_KEY_MASK_RE.sub("<redacted-token>", masked)
    # マスク済み文字列を返却します
    return masked


# @spec FN-AUT-124 INT-AUT-124 runReadonlyProbeCommand
# 固定の読み取り専用コマンドをshell=Falseかつ5秒タイムアウトで安全実行し証跡メタ付き結果を返す関数です
def run_readonly_probe_command(
    argv: Sequence[str],
    cwd: Optional[Path] = None,
    timeout_sec: float = DEFAULT_PROBE_TIMEOUT_SEC,
    runner: Optional[Callable[..., Any]] = None,
    execution_scope: Optional[str] = None,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 引数配列を文字列リストへ正規化します
    cmd_argv = [str(part) for part in argv]
    # 証跡表示用のコマンド文字列を生成してマスクします
    executed_command = mask_raw_telemetry_text(" ".join(cmd_argv))
    # 収集基準JST時刻を決定します
    collected_dt = now_jst or datetime.now(JST)
    # 収集時刻ISO8601文字列を生成します
    collected_at_jst = collected_dt.isoformat(timespec="seconds")
    # 実行スコープが未指定の場合は実行環境から自動判定します
    scope_name = execution_scope or (
        "docker-container"
        if (Path("/.dockerenv").exists() or str(os.environ.get("DOCKER_CONTAINER", "")) == "1")
        else ("host-windows" if os.name == "nt" else "host-linux")
    )
    # 実行開始単調時刻を記録します
    started_mono = time.monotonic()
    # 使用するサブプロセス実行関数を決定します
    exec_fn = runner or subprocess.run
    # UTF-8強制付きの実行環境変数を準備します
    sub_env = dict(os.environ)
    # Python・PowerShell等でのUTF-8入出力を有効化します
    sub_env.setdefault("PYTHONIOENCODING", "utf-8")
    # UTF-8モードを設定します
    sub_env.setdefault("PYTHONUTF8", "1")
    # 既定のステータス・終了コード・出力を初期化します
    status = "OK"
    # リターンコード初期値を設定します
    returncode: Optional[int] = 0
    # エラー詳細文字列を初期化します
    error_detail = ""
    # 標準出力文字列を初期化します
    stdout_text = ""
    # 標準エラー出力文字列を初期化します
    stderr_text = ""

    # 必ずshell=Falseで固定コマンドを実行します
    try:
        # コマンドをタイムアウト付きで実行します
        proc = exec_fn(
            cmd_argv,
            cwd=str(cwd) if cwd is not None else None,
            capture_output=True,
            text=False,
            shell=False,
            timeout=float(timeout_sec),
            env=sub_env,
        )
        # 終了コードを取得します
        raw_rc = getattr(proc, "returncode", 0)
        # 整数へ正規化します
        returncode = int(raw_rc) if raw_rc is not None else 0
        # バイト列または文字列の出力を安全にUTF-8デコードします
        raw_out = getattr(proc, "stdout", b"")
        # 標準エラー出力を取得します
        raw_err = getattr(proc, "stderr", b"")
        # 標準出力を文字列化します
        stdout_text = (
            raw_out.decode("utf-8", errors="replace")
            if isinstance(raw_out, (bytes, bytearray))
            else str(raw_out or "")
        )
        # 標準エラー出力を文字列化します
        stderr_text = (
            raw_err.decode("utf-8", errors="replace")
            if isinstance(raw_err, (bytes, bytearray))
            else str(raw_err or "")
        )
        # 非ゼロ終了コードの場合はERRORとして偽装せず記録します
        if returncode != 0:
            # ステータスをERRORへ設定します
            status = "ERROR"
            # エラー詳細へ末尾stderrまたはrc情報を設定します
            error_detail = mask_raw_telemetry_text((stderr_text or stdout_text or f"exit code {returncode}").strip()[:300])
    except FileNotFoundError as exc:
        # バイナリ未導入時はUNAVAILABLEとして記録します
        status = "UNAVAILABLE"
        # 終了コード127を設定します
        returncode = 127
        # エラー詳細を設定します
        error_detail = mask_raw_telemetry_text(f"Command not found: {exc}")
    except subprocess.TimeoutExpired as exc:
        # タイムアウト時はTIMEOUTとして記録します
        status = "TIMEOUT"
        # 終了コードはNoneとします
        returncode = None
        # タイムアウト詳細を設定します
        error_detail = mask_raw_telemetry_text(f"Command timed out after {timeout_sec}s: {exc}")
    except Exception as exc:
        # その他の例外発生時はERRORとして記録します
        status = "ERROR"
        # 終了コード1を設定します
        returncode = 1
        # 例外詳細を設定します
        error_detail = mask_raw_telemetry_text(str(exc))

    # 実行所要ミリ秒を算出します
    duration_ms = max(0, int((time.monotonic() - started_mono) * 1000))
    # 出力テキスト全体にシークレット・ホスト絶対パスマスクを適用します
    masked_stdout = mask_raw_telemetry_text(stdout_text)
    # 標準エラー出力にも同様のマスクを適用します
    masked_stderr = mask_raw_telemetry_text(stderr_text)

    # 証跡メタデータとマスク済み出力を返却します
    return {
        "probe_meta": {
            "executed_command": executed_command,
            "collected_at_jst": collected_at_jst,
            "duration_ms": duration_ms,
            "returncode": returncode,
            "status": status,
            "error_detail": error_detail,
            "execution_scope": scope_name,
        },
        "stdout": masked_stdout,
        "stderr": masked_stderr,
    }


# テキストファイルを一時ファイル経由で原子的に保存する内部I/Oヘルパークラスです
class _RawTelemetryFileIO:
    # 一時ファイル置換を用いてテキストを安全に保存する静的メソッドです
    @staticmethod
    def atomic_write_text(target_path: Path, text: str, max_retries: int = 8) -> None:
        # 親ディレクトリが存在しない場合は作成します
        target_path.parent.mkdir(parents=True, exist_ok=True)
        # 同一ディレクトリへ一時ファイルを作成します
        fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=target_path.suffix or ".tmp", dir=str(target_path.parent))
        # 一時ファイルのPathオブジェクトを生成します
        tmp_path = Path(tmp_name)
        # 失敗時の残骸削除を保証しつつ書き込み・置換を行います
        try:
            # UTF-8で一時ファイルへ書き出します
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                # 本文テキストを書き込みます
                handle.write(text)
                # バッファをフラッシュします
                handle.flush()
            # Windowsのロック競合に対してリトライ付きで原子置換を実行します
            for attempt in range(max_retries + 1):
                # ファイル置換を試行します
                try:
                    # 対象ファイルへ原子置換します
                    os.replace(str(tmp_path), str(target_path))
                    # 成功時は直ちに終了します
                    return
                except OSError as exc:
                    # Windowsのアクセス拒否・共有違反およびPOSIXのEACCES/EBUSYを判定します
                    win_err = getattr(exc, "winerror", None)
                    # errno属性を取得します
                    err_no = getattr(exc, "errno", None)
                    # リトライ可能エラーか判定します
                    is_lock = isinstance(exc, PermissionError) or win_err in (5, 32) or err_no in (errno.EACCES, errno.EBUSY)
                    # 対象外または最終試行到達時は例外を送出します
                    if not is_lock or attempt >= max_retries:
                        # 元の例外を送出します
                        raise
                    # 短いバックオフ待機を挟んで再試行します
                    time.sleep(min(0.03 * (2 ** attempt), 0.3))
        except Exception:
            # 失敗時に一時ファイルが残存していれば削除します
            if tmp_path.exists():
                # 削除失敗で元例外を隠さないよう保護します
                try:
                    # 一時ファイルを削除します
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    # 無視します
                    pass
            # 元例外を再送出します
            raise


# @spec FN-AUT-125 INT-AUT-125 appendRawCommandAudit
# 実実行コマンドの開始/完了イベントをマスク・16KB切詰・500件ローテーション付きでJSONL台帳へ追記する関数です
def append_raw_command_audit(
    repo_root: Path,
    category: str,
    command_raw: str,
    argv: Optional[Sequence[str]] = None,
    shell_mode: bool = False,
    cwd_rel: str = ".",
    status: str = "COMPLETED",
    pid: Optional[int] = None,
    returncode: Optional[int] = None,
    duration_ms: Optional[int] = None,
    stdout_raw: str = "",
    stderr_raw: str = "",
    issue_number: Optional[int] = None,
    pbi_id: str = "",
    session_id: str = "",
    audit_file_path: Optional[Path] = None,
    max_entries: int = DEFAULT_MAX_AUDIT_ENTRIES,
    max_output_bytes: int = DEFAULT_MAX_OUTPUT_BYTES,
    now_jst: Optional[datetime] = None,
    stage_key: str = "",
    agent_provider: str = "",
) -> Dict[str, Any]:
    # 出力文字列を指定バイト上限以内へ安全に切り詰めるローカル補助関数です
    def _truncate_utf8_text(text: str, max_bytes: int) -> str:
        # まずテキストへマスク処理を適用します
        masked = mask_raw_telemetry_text(text)
        # 上限が0以下の場合は空文字を返します
        if max_bytes <= 0:
            # 空文字を返却します
            return ""
        # UTF-8バイト列へ変換して長さを検査します
        encoded = masked.encode("utf-8", errors="replace")
        # 上限以内の場合はそのまま返却します
        if len(encoded) <= max_bytes:
            # 元のマスク済み文字列を返却します
            return masked
        # 上限バイト数で安全に切り詰めてデコードし切詰注記を付与します
        trimmed = encoded[:max_bytes].decode("utf-8", errors="ignore")
        # 切詰注記付きテキストを返却します
        return f"{trimmed}\n...[truncated to {max_bytes} bytes]"

    # 書き込み先台帳ファイルパスを解決します（未指定時はリポジトリ境界検証付き既定パスを使用）
    target_path = (
        audit_file_path
        if audit_file_path is not None
        else resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=DEFAULT_RAW_COMMAND_AUDIT_REL,
            default_rel_path=DEFAULT_RAW_COMMAND_AUDIT_REL,
        )
    )
    # JSTタイムスタンプ文字列を生成します
    ts_iso = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")
    # 状態コードを正規化します
    norm_status = str(status or "COMPLETED").upper()
    # 許可値以外はCOMPLETEDへ正規化します
    if norm_status not in ("RUNNING", "COMPLETED", "FAILED"):
        # 既定値へ戻します
        norm_status = "COMPLETED"
    # 境界検証完了後に環境変数抑止・unittest実リポジトリ誤書込保護を評価します
    suppress_reason = _should_suppress_raw_telemetry_write(target_path)
    # 抑止対象の場合はファイルを一切作成・更新せず構造化結果を返却します
    if suppress_reason is not None:
        # 抑止通知付き辞書を返却します
        return {
            "suppressed": True,
            "seq": None,
            "timestamp_jst": ts_iso,
            "category": mask_raw_telemetry_text(str(category or "command")),
            "status": norm_status,
            "reason": suppress_reason,
        }
    # 保持上限件数を1以上へ正規化します
    keep_limit = max(1, int(max_entries))
    # 引数配列をマスク済みリストへ変換します
    masked_argv = [mask_raw_telemetry_text(str(item)) for item in (argv or [])]

    # クロスプロセス排他ロックとプロセス内スレッドロックの双方で直列化して追記・世代ローテーションを行います
    with _RAW_FILE_LOCK, harness_file_lock(target_path.parent):
        # 既存ログが存在する場合は末尾有効行から直前連番を取得します
        prev_seq = 0
        # 既存ファイルが存在する場合のみ末尾を走査します
        if target_path.is_file():
            # UTF-8で安全に行を読み込み直近の有効JSON連番を把握します
            for raw_line in target_path.read_text(encoding="utf-8", errors="replace").splitlines():
                # 前後空白を除去します
                cleaned = raw_line.strip()
                # 空行はスキップします
                if not cleaned:
                    # 次の行へ進みます
                    continue
                # JSON行をパースして最大連番を更新します
                try:
                    # 辞書レコードを解析します
                    parsed = json.loads(cleaned)
                    # 辞書型かつseqを持つ場合に更新します
                    if isinstance(parsed, dict):
                        # 最大連番値を保持します
                        prev_seq = max(prev_seq, int(parsed.get("seq", 0)))
                except Exception:
                    # 壊れた行は無視して継続します
                    continue
        # 新規レコード辞書を構築します
        record: Dict[str, Any] = {
            "seq": prev_seq + 1,
            "timestamp_jst": ts_iso,
            "category": mask_raw_telemetry_text(str(category or "command")),
            "issue_number": int(issue_number) if issue_number is not None else None,
            "pbi_id": mask_raw_telemetry_text(str(pbi_id or "")),
            "session_id": mask_raw_telemetry_text(str(session_id or "")),
            "pid": int(pid) if pid is not None else None,
            "shell_mode": bool(shell_mode),
            "command_raw": mask_raw_telemetry_text(str(command_raw or "")),
            "argv": masked_argv,
            "cwd_rel": mask_raw_telemetry_text(str(cwd_rel or ".")),
            "status": norm_status,
            "returncode": int(returncode) if returncode is not None else None,
            "duration_ms": int(duration_ms) if duration_ms is not None else None,
            "stdout_raw": _truncate_utf8_text(stdout_raw, max_output_bytes),
            "stderr_raw": _truncate_utf8_text(stderr_raw, max_output_bytes),
            "stage_key": mask_raw_telemetry_text(str(stage_key or "")),
            "agent_provider": mask_raw_telemetry_text(str(agent_provider or "")),
        }
        # 1行JSONL文字列へ直列化して世代ローテーション付きで追記します（上限500件かつ16MiB・最大3世代）
        append_rotating_log_line(
            # ロック対象ディレクトリです
            state_dir=target_path.parent,
            # 監査台帳ファイルパスです
            log_path=target_path,
            # 追記するJSONL 1行文字列です
            line=json.dumps(record, ensure_ascii=False),
            # 最大保持件数（行数）です
            max_lines=keep_limit,
            # 最大保持バイト数（16 MiB）です
            max_bytes=RAW_AUDIT_MAX_BYTES,
            # 最大保持世代数（3世代）です
            max_generations=MAX_LOG_GENERATIONS,
        )
    # 記録したレコード辞書を返却します
    return record


# @spec FN-AUT-126 INT-AUT-126 readRawCommandAudit
# raw_command_audit.jsonlから最新件数分の実実行コマンド監査レコードとメタ情報を読み込む関数です
def read_raw_command_audit(
    repo_root: Path,
    limit: int = 100,
    audit_file_path: Optional[Path] = None,
) -> Dict[str, Any]:
    # 対象台帳パスを境界検証付きで解決します
    target_path = (
        audit_file_path
        if audit_file_path is not None
        else resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path="docs/reports/raw_command_audit.jsonl",
            default_rel_path="docs/reports/raw_command_audit.jsonl",
        )
    )
    # 取得上限を1..500の範囲へ正規化します
    bounded_limit = max(1, min(500, int(limit)))
    # リポジトリ基準の相対パス表現を算出します
    resolved_root = repo_root.resolve()
    # 相対パス計算を実行します
    try:
        # POSIX相対パスを算出します
        rel_path = target_path.resolve().relative_to(resolved_root).as_posix()
    except Exception:
        # テスト用一時パス等の場合はファイル名のみに留めてホストパス露出を防止します
        rel_path = target_path.name

    # ファイル未存在時は空結果を返却します
    if not target_path.is_file():
        # 空メタ辞書を返却します
        return {
            "rel_path": rel_path,
            "exists": False,
            "total_entries": 0,
            "size_bytes": 0,
            "mtime_jst": "",
            "entries": [],
        }

    # ファイル統計情報を取得します
    stat_info = target_path.stat()
    # 最終更新時刻をJST ISO8601文字列へ変換します
    mtime_jst = datetime.fromtimestamp(stat_info.st_mtime, tz=JST).isoformat(timespec="seconds")
    # レコード配列を初期化します
    records: List[Dict[str, Any]] = []
    # JSONL各行を読み込みます
    for raw_line in target_path.read_text(encoding="utf-8", errors="replace").splitlines():
        # 空白行を除外します
        cleaned = raw_line.strip()
        # 空行はスキップします
        if not cleaned:
            # 次行へ進みます
            continue
        # JSONパースを試行します
        try:
            # 辞書型レコードをサニタイズして保持します
            parsed = json.loads(cleaned)
            # 辞書型であることを確認します
            if isinstance(parsed, dict):
                # 読込時にもサニタイズを再確認します
                records.append(sanitize_payload(parsed))
        except Exception:
            # 破損行は無視します
            continue

    # 新着順（末尾の最新レコードが先頭）で指定件数を抽出します
    latest_entries = list(reversed(records[-bounded_limit:]))
    # 台帳メタ情報とエントリ一覧を返却します
    return {
        "rel_path": rel_path,
        "exists": True,
        "total_entries": len(records),
        "size_bytes": int(stat_info.st_size),
        "mtime_jst": mtime_jst,
        "entries": latest_entries,
    }


# @spec FN-AUT-127 INT-AUT-127 appendRawConsoleLine
# デーモン・ワーカー・DoD・ランチャーの標準出力/エラー出力行をチャネル付きで1,000行上限ログへ追記する関数です
def append_raw_console_line(
    repo_root: Path,
    line: str,
    channel: str = "daemon",
    log_file_path: Optional[Path] = None,
    max_lines: int = DEFAULT_MAX_CONSOLE_LINES,
    now_jst: Optional[datetime] = None,
) -> str:
    # 書き込み先ログファイルパスを解決します（常に境界検証を先行させます）
    target_path = (
        log_file_path
        if log_file_path is not None
        else resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=DEFAULT_RAW_CONSOLE_OUTPUT_REL,
            default_rel_path=DEFAULT_RAW_CONSOLE_OUTPUT_REL,
        )
    )
    # 境界検証完了後に環境変数抑止・unittest実リポジトリ誤書込保護を評価します
    if _should_suppress_raw_telemetry_write(target_path) is not None:
        # 抑止時はファイルを一切作成・更新せず空文字を返却します
        return ""
    # チャネル名を正規化します
    clean_channel = str(channel or "daemon").strip().lower()
    # 許可リスト外チャネルはdaemonへ正規化します
    if clean_channel not in ("daemon", "worker", "dod", "launcher"):
        # 既定チャネルへ設定します
        clean_channel = "daemon"
    # 末尾改行を除いてシークレット・ホスト絶対パスをマスクします
    cleaned_msg = mask_raw_telemetry_text(str(line or "").rstrip("\r\n"))
    # 空文字列の場合は追記せず空文字を返却します
    if not cleaned_msg.strip():
        # 空文字を返却します
        return ""
    # JSTタイムスタンプ文字列を生成します
    ts_iso = (now_jst or datetime.now(JST)).isoformat(timespec="seconds")
    # 整形済み1行ログを構築します
    formatted_line = f"[{ts_iso}][{clean_channel}] {cleaned_msg}"
    # 最大保持行数を1以上へ正規化します
    keep_limit = max(1, int(max_lines))

    # クロスプロセス排他ロックとプロセス内スレッドロックの双方で直列化して追記・世代ローテーションを行います
    with _RAW_FILE_LOCK, harness_file_lock(target_path.parent):
        # 1行コンソール出力を世代ローテーション付きで追記します（上限1,000行かつ8MiB・最大3世代）
        append_rotating_log_line(
            # ロック対象ディレクトリです
            state_dir=target_path.parent,
            # コンソールログファイルパスです
            log_path=target_path,
            # 追記する整形済み1行ログです
            line=formatted_line,
            # 最大保持行数です
            max_lines=keep_limit,
            # 最大保持バイト数（8 MiB）です
            max_bytes=RAW_CONSOLE_MAX_BYTES,
            # 最大保持世代数（3世代）です
            max_generations=MAX_LOG_GENERATIONS,
        )
    # 整形済み追記行を返却します
    return formatted_line


# @spec FN-AUT-128 INT-AUT-128 readRawConsoleLines
# raw_console_output.logからチャネル絞込および行数上限付きでコンソール生出力を読み込む関数です
def read_raw_console_lines(
    repo_root: Path,
    limit: int = 200,
    channel: str = "all",
    log_file_path: Optional[Path] = None,
) -> Dict[str, Any]:
    # 対象コンソールログパスを境界検証付きで解決します
    target_path = (
        log_file_path
        if log_file_path is not None
        else resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path="docs/reports/raw_console_output.log",
            default_rel_path="docs/reports/raw_console_output.log",
        )
    )
    # 取得上限を1..1000の範囲へ正規化します
    bounded_limit = max(1, min(1000, int(limit)))
    # チャネルフィルタを正規化します
    clean_channel = str(channel or "all").strip().lower()
    # 未知チャネル指定時はallへ正規化します
    if clean_channel not in ALLOWED_CONSOLE_CHANNELS:
        # 全チャネル指定へ戻します
        clean_channel = "all"
    # リポジトリ基準の相対パスを算出します
    resolved_root = repo_root.resolve()
    # 相対パス算出を試行します
    try:
        # POSIX相対パスを算出します
        rel_path = target_path.resolve().relative_to(resolved_root).as_posix()
    except Exception:
        # 範囲外時はファイル名のみ表示します
        rel_path = target_path.name

    # ファイル未存在時は空結果を返却します
    if not target_path.is_file():
        # 空辞書を返却します
        return {
            "rel_path": rel_path,
            "exists": False,
            "total_lines": 0,
            "size_bytes": 0,
            "mtime_jst": "",
            "lines": [],
            "raw_text": "",
        }

    # ファイル統計情報を取得します
    stat_info = target_path.stat()
    # 最終更新JST時刻を取得します
    mtime_jst = datetime.fromtimestamp(stat_info.st_mtime, tz=JST).isoformat(timespec="seconds")
    # パース済み行配列を初期化します
    parsed_entries: List[Dict[str, Any]] = []
    # 全行を読み込んでチャネル抽出とマスク検証を実施します
    all_lines = target_path.read_text(encoding="utf-8", errors="replace").splitlines()
    # 行番号付きで走査します
    for line_no, raw_ln in enumerate(all_lines, start=1):
        # マスク済み文字列へ正規化します
        masked_ln = mask_raw_telemetry_text(raw_ln)
        # 空行はスキップします
        if not masked_ln.strip():
            # 次行へ進みます
            continue
        # [timestamp][channel] message 書式を解析します
        m = re.match(r"^\[([^\]]+)\]\[([a-zA-Z0-9_-]+)\]\s*(.*)$", masked_ln)
        # フォーマット一致時
        if m:
            # 時刻・チャネル・本文を取得します
            ts_val, ch_val, msg_val = m.group(1), m.group(2).lower(), m.group(3)
        else:
            # 非定型行の場合は生行として扱います
            ts_val, ch_val, msg_val = "", "daemon", masked_ln
        # チャネルフィルタに一致しない行はスキップします
        if clean_channel != "all" and ch_val != clean_channel:
            # 次行へ進みます
            continue
        # 構造化行エントリを追加します
        parsed_entries.append(
            {
                "line_no": line_no,
                "timestamp_jst": ts_val,
                "channel": ch_val,
                "message": msg_val,
                "raw_line": masked_ln,
            }
        )

    # 末尾から指定件数を切り出します
    tail_entries = parsed_entries[-bounded_limit:]
    # 生テキストを結合します
    raw_text = "\n".join(item["raw_line"] for item in tail_entries)
    # コンソール出力辞書を返却します
    return {
        "rel_path": rel_path,
        "exists": True,
        "total_lines": len(parsed_entries),
        "size_bytes": int(stat_info.st_size),
        "mtime_jst": mtime_jst,
        "lines": tail_entries,
        "raw_text": raw_text,
    }


# @spec FN-AUT-129 INT-AUT-129 collectDockerRawTelemetry
# Dockerの稼働環境一覧・実行中処理・セキュリティ諸条件を固定読み取り専用コマンドで収集する関数です
def collect_docker_raw_telemetry(
    repo_root: Path,
    runner: Optional[Callable[..., Any]] = None,
    max_containers: int = DEFAULT_MAX_DOCKER_CONTAINERS,
    timeout_sec: float = DEFAULT_PROBE_TIMEOUT_SEC,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 基準JST時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # 実行スコープを判定します
    in_container = Path("/.dockerenv").exists() or str(os.environ.get("DOCKER_CONTAINER", "")) == "1"
    # スコープ名を設定します
    scope_name = "docker-container" if in_container else ("host-windows" if os.name == "nt" else "host-linux")
    # プローブ一覧を記録する辞書を初期化します
    probes: Dict[str, Dict[str, Any]] = {}

    # 1. docker info --format "{{json .}}" を実行します
    info_res = run_readonly_probe_command(
        ["docker", "info", "--format", "{{json .}}"],
        cwd=repo_root,
        timeout_sec=timeout_sec,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # 証跡を格納します
    probes["docker_info"] = info_res["probe_meta"]
    # info JSONパースを試行します
    docker_info_obj: Dict[str, Any] = {}
    # 正常取得時のみJSONを解析します
    if info_res["probe_meta"]["status"] == "OK" and info_res["stdout"].strip():
        # JSONパースを実行します
        try:
            # 辞書型であることを確認します
            parsed_info = json.loads(info_res["stdout"].strip())
            # 辞書ならサニタイズして保持します
            if isinstance(parsed_info, dict):
                # 不要な膨大フィールドを抑えつつ主要項目と生データを保持します
                docker_info_obj = sanitize_payload(parsed_info)
        except Exception:
            # パース不能時は生テキストを格納します
            docker_info_obj = {"raw_text": info_res["stdout"].strip()}

    # 2. docker ps -a --no-trunc --format "{{json .}}" と生テーブル出力を取得します
    ps_json_res = run_readonly_probe_command(
        ["docker", "ps", "-a", "--no-trunc", "--format", "{{json .}}"],
        cwd=repo_root,
        timeout_sec=timeout_sec,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # ps JSON証跡を格納します
    probes["docker_ps_json"] = ps_json_res["probe_meta"]

    # 生テーブル出力も同時に取得します
    ps_table_res = run_readonly_probe_command(
        ["docker", "ps", "-a", "--no-trunc"],
        cwd=repo_root,
        timeout_sec=timeout_sec,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # ps テーブル証跡を格納します
    probes["docker_ps_table"] = ps_table_res["probe_meta"]

    # コンテナ一覧（ps JSON行）をパースします
    ps_items: List[Dict[str, Any]] = []
    # ps JSON取得成功時のみ解析します
    if ps_json_res["probe_meta"]["status"] == "OK":
        # 1行1JSONとして順次解析します
        for line in ps_json_res["stdout"].splitlines():
            # 空行を除外します
            cleaned = line.strip()
            # 空なら次行へ進みます
            if not cleaned:
                # 継続します
                continue
            # JSONパースを試行します
            try:
                # 辞書型のみ追加します
                obj = json.loads(cleaned)
                # 辞書確認します
                if isinstance(obj, dict):
                    # サニタイズして追加します
                    ps_items.append(sanitize_payload(obj))
            except Exception:
                # 非JSON行は無視します
                continue

    # 3. docker stats --no-stream --no-trunc --format "{{json .}}" を取得します
    stats_res = run_readonly_probe_command(
        ["docker", "stats", "--no-stream", "--no-trunc", "--format", "{{json .}}"],
        cwd=repo_root,
        timeout_sec=timeout_sec,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # stats証跡を格納します
    probes["docker_stats"] = stats_res["probe_meta"]
    # コンテナID・名前別のstatsマップを構築します
    stats_by_id: Dict[str, Dict[str, Any]] = {}
    # 正常取得時のみ解析します
    if stats_res["probe_meta"]["status"] == "OK":
        # 各行JSONをパースします
        for line in stats_res["stdout"].splitlines():
            # 空白を除去します
            cleaned = line.strip()
            # 空行はスキップします
            if not cleaned:
                # 次行へ進みます
                continue
            # JSON解析を実行します
            try:
                # 辞書として読み込みます
                st_obj = json.loads(cleaned)
                # IDまたはNameをキーに登録します
                if isinstance(st_obj, dict):
                    # サニタイズして格納します
                    safe_st = sanitize_payload(st_obj)
                    # IDで索引登録します
                    cid_key = str(safe_st.get("ID") or safe_st.get("Container") or "")
                    # 名前でも索引登録します
                    cname_key = str(safe_st.get("Name") or "")
                    # IDキーがあれば登録します
                    if cid_key:
                        # 短縮12桁IDとフルIDの両方で引けるよう登録します
                        stats_by_id[cid_key] = safe_st
                        stats_by_id[cid_key[:12]] = safe_st
                    # 名前キーがあれば登録します
                    if cname_key:
                        # コンテナ名キーで登録します
                        stats_by_id[cname_key] = safe_st
            except Exception:
                # 不正行は無視します
                continue

    # 4. 稼働中コンテナ（最大max_containers件）に対しdocker topとdocker inspectを実行します
    running_items = [
        item for item in ps_items
        if str(item.get("State", "")).lower() == "running" or str(item.get("Status", "")).lower().startswith("up")
    ]
    # 対象上限件数へ絞り込みます
    target_items = running_items[: max(0, int(max_containers))]
    # コンテナ詳細配列を初期化します
    containers_detail: List[Dict[str, Any]] = []
    # 特権・docker.sockマウント検出カウンタを初期化します
    privileged_count = 0
    # docker.sockマウント検出カウンタを初期化します
    docker_sock_count = 0

    # 各稼働中コンテナを順番に検査します
    for item in target_items:
        # コンテナIDと名前を取得します
        cid = str(item.get("ID") or "")
        # コンテナ名を取得します
        cname = str(item.get("Names") or item.get("Name") or cid)
        # IDが空の場合はスキップします
        if not cid:
            # 次のコンテナへ進みます
            continue
        # docker top <id> でコンテナ内実プロセスを取得します
        top_res = run_readonly_probe_command(
            ["docker", "top", cid],
            cwd=repo_root,
            timeout_sec=timeout_sec,
            runner=runner,
            execution_scope=scope_name,
            now_jst=current_dt,
        )
        # 証跡を格納します
        probes[f"docker_top:{cid[:12]}"] = top_res["probe_meta"]

        # docker inspect <id> で諸条件を取得します
        insp_res = run_readonly_probe_command(
            ["docker", "inspect", cid],
            cwd=repo_root,
            timeout_sec=timeout_sec,
            runner=runner,
            execution_scope=scope_name,
            now_jst=current_dt,
        )
        # 証跡を格納します
        probes[f"docker_inspect:{cid[:12]}"] = insp_res["probe_meta"]

        # inspect結果からセキュリティ諸条件を抽出します
        conditions: Dict[str, Any] = {}
        # inspect生JSONオブジェクトを初期化します
        inspect_raw_obj: Any = {}
        # docker.sockマウント検出フラグを初期化します
        has_docker_sock = False
        # 正常取得時のみJSONを解析します
        if insp_res["probe_meta"]["status"] == "OK" and insp_res["stdout"].strip():
            # JSONパースを実行します
            try:
                # inspectは配列または辞書を返します
                parsed_insp = json.loads(insp_res["stdout"].strip())
                # リストの場合は先頭要素を取得します
                insp_entry = parsed_insp[0] if isinstance(parsed_insp, list) and parsed_insp else parsed_insp
                # 辞書型の場合のみ諸条件を抽出します
                if isinstance(insp_entry, dict):
                    # ホスト構成オブジェクトを取得します
                    host_cfg = insp_entry.get("HostConfig") or {}
                    # コンテナ設定オブジェクトを取得します
                    cfg_obj = insp_entry.get("Config") or {}
                    # マウント配列を取得します
                    mounts_raw = insp_entry.get("Mounts") or []
                    # マウント情報を整理しdocker.sockマウント有無を検査します
                    mounts_list: List[Dict[str, Any]] = []
                    # 各マウントを走査します
                    for mnt in mounts_raw:
                        # 辞書型のみ処理します
                        if not isinstance(mnt, dict):
                            # スキップします
                            continue
                        # ソースとマウント先を取得します
                        src_str = str(mnt.get("Source") or "")
                        # コンテナ内マウント先を取得します
                        dst_str = str(mnt.get("Destination") or "")
                        # docker.sock参照有無を判定します
                        if "docker.sock" in src_str or "docker.sock" in dst_str:
                            # docker.sockマウント検出フラグを立てます
                            has_docker_sock = True
                        # マスク済みマウント情報を追加します
                        mounts_list.append(
                            {
                                "type": str(mnt.get("Type") or ""),
                                "source": mask_raw_telemetry_text(src_str),
                                "destination": mask_raw_telemetry_text(dst_str),
                                "rw": bool(mnt.get("RW", True)),
                            }
                        )
                    # 環境変数文字列リストからキー名のみを抽出します（シークレット値保護のため値マスク済み配列も保持）
                    env_list = cfg_obj.get("Env") or []
                    # 環境変数キー一覧を抽出します
                    env_keys = [str(ev).split("=", 1)[0] for ev in env_list if "=" in str(ev)]
                    # Privilegedフラグを取得します
                    is_priv = bool(host_cfg.get("Privileged", False))
                    # 特権コンテナカウンタを更新します
                    if is_priv:
                        # 特権コンテナ数を加算します
                        privileged_count += 1
                    # docker.sockマウントカウンタを更新します
                    if has_docker_sock:
                        # docker.sockマウント数を加算します
                        docker_sock_count += 1
                    # 抽出済み諸条件辞書を構築します
                    conditions = {
                        "privileged": is_priv,
                        "docker_sock_mounted": has_docker_sock,
                        "network_mode": str(host_cfg.get("NetworkMode") or ""),
                        "pid_mode": str(host_cfg.get("PidMode") or ""),
                        "cap_add": list(host_cfg.get("CapAdd") or []),
                        "cap_drop": list(host_cfg.get("CapDrop") or []),
                        "readonly_rootfs": bool(host_cfg.get("ReadonlyRootfs", False)),
                        "memory_limit_bytes": int(host_cfg.get("Memory") or 0),
                        "nano_cpus": int(host_cfg.get("NanoCpus") or 0),
                        "security_opt": list(host_cfg.get("SecurityOpt") or []),
                        "working_dir": mask_raw_telemetry_text(str(cfg_obj.get("WorkingDir") or "")),
                        "user": str(cfg_obj.get("User") or "root(default)"),
                        "cmd": [mask_raw_telemetry_text(str(x)) for x in (cfg_obj.get("Cmd") or [])],
                        "entrypoint": [mask_raw_telemetry_text(str(x)) for x in (cfg_obj.get("Entrypoint") or [])],
                        "env_keys": env_keys,
                        "env_masked": [mask_raw_telemetry_text(str(ev)) for ev in env_list],
                        "mounts": mounts_list,
                    }
                    # inspect生JSON全体をサニタイズして保持します
                    inspect_raw_obj = sanitize_payload(insp_entry)
            except Exception:
                # パース失敗時は生stdoutを保持します
                inspect_raw_obj = {"raw_text": insp_res["stdout"].strip()}

        # コンテナ1件の詳細データを追加します
        containers_detail.append(
            {
                "id": cid,
                "short_id": cid[:12],
                "name": cname,
                "image": str(item.get("Image") or ""),
                "state": str(item.get("State") or ""),
                "status": str(item.get("Status") or ""),
                "command": mask_raw_telemetry_text(str(item.get("Command") or "")),
                "ports": str(item.get("Ports") or ""),
                "stats": stats_by_id.get(cid) or stats_by_id.get(cid[:12]) or stats_by_id.get(cname) or {},
                "top_raw": top_res["stdout"],
                "top_probe": top_res["probe_meta"],
                "conditions": conditions,
                "inspect_raw": inspect_raw_obj,
                "inspect_probe": insp_res["probe_meta"],
            }
        )

    # Docker全体の収集結果を返却します
    return {
        "available": info_res["probe_meta"]["status"] == "OK" or ps_json_res["probe_meta"]["status"] == "OK",
        "info": docker_info_obj,
        "ps_a": ps_items,
        "ps_table_raw": ps_table_res["stdout"],
        "running_count": len(running_items),
        "total_count": len(ps_items),
        "privileged_count": privileged_count,
        "docker_sock_count": docker_sock_count,
        "containers": containers_detail,
        "probes": probes,
    }


# @spec FN-AUT-130 INT-AUT-130 collectAiAndGitRawTelemetry
# 生成AI設定・PID実体コマンドライン・状態鮮度・直近git log・Worktree・GitHub API実レスポンス時刻を収集する関数です
def collect_ai_and_git_raw_telemetry(
    repo_root: Path,
    state_json_path: Optional[Path] = None,
    runner: Optional[Callable[..., Any]] = None,
    daemon_status: Optional[Dict[str, Any]] = None,
    github_api_telemetry: Optional[Dict[str, Any]] = None,
    command_entries: Optional[List[Dict[str, Any]]] = None,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # OS上の実プロセスから対象PIDの生存状況と実コマンドラインを取得するローカル補助関数です
    def _probe_live_pid_cmdline(
        pid: Optional[int],
        execution_scope: str,
        ref_dt: datetime,
    ) -> Dict[str, Any]:
        # PIDが未指定または不正な場合は未稼働結果を返却します
        if pid is None or int(pid) <= 0:
            # PIDなし状態を返却します
            return {
                "pid": pid,
                "alive": False,
                "cmdline_raw": "",
                "parsed_flags": {},
                "probe_meta": {
                    "executed_command": "(no active pid in daemon.pid.json)",
                    "collected_at_jst": ref_dt.isoformat(timespec="seconds"),
                    "duration_ms": 0,
                    "returncode": None,
                    "status": "UNAVAILABLE",
                    "error_detail": "PIDロックファイルに有効なPIDが存在しません。",
                    "execution_scope": execution_scope,
                },
            }
        # 対象PIDを整数化します
        target_pid = int(pid)
        # 取得コマンドライン文字列を初期化します
        cmdline_raw = ""
        # プローブ証跡辞書を初期化します
        probe_meta: Dict[str, Any]
        # 生存フラグを初期化します
        alive = False

        # Windows環境またはrunnerモック時の分岐を行います
        if execution_scope == "host-windows" or (os.name == "nt" and runner is None):
            # 固定PowerShellコマンドで特定PIDのCommandLineを取得します
            ps_script = (
                f"$p = Get-CimInstance Win32_Process -Filter \"ProcessId={target_pid}\" -ErrorAction SilentlyContinue; "
                "if ($null -ne $p) { @{ ProcessId = $p.ProcessId; Name = $p.Name; CommandLine = $p.CommandLine } | ConvertTo-Json -Compress }"
            )
            # 読み取り専用プローブを実行します
            res = run_readonly_probe_command(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps_script],
                cwd=repo_root,
                timeout_sec=DEFAULT_PROBE_TIMEOUT_SEC,
                runner=runner,
                execution_scope=execution_scope,
                now_jst=ref_dt,
            )
            # 証跡を取得します
            probe_meta = res["probe_meta"]
            # 正常応答時に出力JSONを解析します
            if probe_meta["status"] == "OK" and res["stdout"].strip():
                # JSONパースを試行します
                try:
                    # 辞書データを取得します
                    proc_obj = json.loads(res["stdout"].strip())
                    # ProcessId一致を確認します
                    if isinstance(proc_obj, dict) and proc_obj.get("ProcessId"):
                        # 生存ありと判定します
                        alive = True
                        # CommandLineがNoneの場合は権限制限を明示します
                        raw_cmd_val = proc_obj.get("CommandLine")
                        # 実コマンドライン文字列を設定します
                        cmdline_raw = mask_raw_telemetry_text(str(raw_cmd_val)) if raw_cmd_val is not None else "(OS権限によりCommandLine取得不可)"
                except Exception:
                    # 非JSON時は生文字列を保持します
                    cmdline_raw = res["stdout"].strip()
                    # 非空なら生存とみなします
                    alive = bool(cmdline_raw)
        else:
            # POSIX/Linux/Docker環境ではまず/proc/<pid>/cmdline直接読取を試みます（モック時はpsへ統一）
            proc_cmdline_path = Path(f"/proc/{target_pid}/cmdline")
            # モック注入なし且つ/procが存在する場合
            if runner is None and proc_cmdline_path.is_file():
                # NUL区切り引数を読み取ります
                try:
                    # バイト列をUTF-8変換して空白結合します
                    raw_bytes = proc_cmdline_path.read_bytes()
                    # 引数リストを組み立てます
                    parts = [p.decode("utf-8", errors="replace") for p in raw_bytes.split(b"\x00") if p]
                    # マスク済みコマンドラインを生成します
                    cmdline_raw = mask_raw_telemetry_text(" ".join(parts))
                    # 生存ありと判定します
                    alive = bool(parts)
                    # /proc直読証跡を作成します
                    probe_meta = {
                        "executed_command": f"read /proc/{target_pid}/cmdline",
                        "collected_at_jst": ref_dt.isoformat(timespec="seconds"),
                        "duration_ms": 0,
                        "returncode": 0,
                        "status": "OK",
                        "error_detail": "",
                        "execution_scope": execution_scope,
                    }
                except Exception as exc:
                    # 読取失敗時はERRORを記録します
                    probe_meta = {
                        "executed_command": f"read /proc/{target_pid}/cmdline",
                        "collected_at_jst": ref_dt.isoformat(timespec="seconds"),
                        "duration_ms": 0,
                        "returncode": 1,
                        "status": "ERROR",
                        "error_detail": mask_raw_telemetry_text(str(exc)),
                        "execution_scope": execution_scope,
                    }
            else:
                # psコマンドで特定PIDのコマンドラインを取得します
                res = run_readonly_probe_command(
                    ["ps", "-p", str(target_pid), "-o", "pid=,args="],
                    cwd=repo_root,
                    timeout_sec=DEFAULT_PROBE_TIMEOUT_SEC,
                    runner=runner,
                    execution_scope=execution_scope,
                    now_jst=ref_dt,
                )
                # 証跡を取得します
                probe_meta = res["probe_meta"]
                # 正常取得時は行解析を行います
                if probe_meta["status"] == "OK" and res["stdout"].strip():
                    # 生存ありとします
                    alive = True
                    # 先頭のPID数値を除いた引数部分を抽出します
                    cmdline_raw = re.sub(r"^\s*\d+\s+", "", res["stdout"].strip())

        # コマンドライン文字列からデーモン主要CLIフラグを抽出します
        parsed_flags: Dict[str, Any] = {
            "simulate_workers": "--simulate-workers" in cmdline_raw,
            "agent_provider": "",
            "model_name": "",
            "thinking_level": "",
        }
        # --agent-provider 値を抽出します
        m_prov = re.search(r"--agent-provider(?:=|\s+)(\"[^\"]+\"|'[^']+'|\S+)", cmdline_raw)
        # 一致時はクォートを除去して格納します
        if m_prov:
            # プロバイダ名を設定します
            parsed_flags["agent_provider"] = m_prov.group(1).strip("\"'")
        # --model-name 値を抽出します
        m_mod = re.search(r"--model-name(?:=|\s+)(\"[^\"]+\"|'[^']+'|\S+)", cmdline_raw)
        # 一致時はクォートを除去して格納します
        if m_mod:
            # モデル名を設定します
            parsed_flags["model_name"] = m_mod.group(1).strip("\"'")
        # --thinking-level 値を抽出します
        m_thk = re.search(r"--thinking-level(?:=|\s+)(\"[^\"]+\"|'[^']+'|\S+)", cmdline_raw)
        # 一致時はクォートを除去して格納します
        if m_thk:
            # 思考レベルを設定します
            parsed_flags["thinking_level"] = m_thk.group(1).strip("\"'")

        # OS実PID照合結果を返却します
        return {
            "pid": target_pid,
            "alive": alive,
            "cmdline_raw": cmdline_raw,
            "parsed_flags": parsed_flags,
            "probe_meta": probe_meta,
        }

    # 基準JST時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # 実行スコープを決定します
    scope_name = (
        "docker-container"
        if (Path("/.dockerenv").exists() or str(os.environ.get("DOCKER_CONTAINER", "")) == "1")
        else ("host-windows" if os.name == "nt" else "host-linux")
    )
    # プローブ証跡マップを初期化します
    probes: Dict[str, Dict[str, Any]] = {}

    # 1. scripts/autonomous_config.json からdaemon/repositories設定生データを読み込みます
    cfg_path = resolve_configured_repo_path(
        repo_root=repo_root,
        configured_path="scripts/autonomous_config.json",
        default_rel_path="scripts/autonomous_config.json",
    )
    # 設定JSON辞書を初期化します
    config_obj: Dict[str, Any] = {}
    # ファイルが存在する場合に読み込みます
    if cfg_path.is_file():
        # JSONパースを試行します
        try:
            # 読み込んだ設定辞書を取得します
            raw_cfg = json.loads(cfg_path.read_text(encoding="utf-8", errors="replace"))
            # 辞書型であればSSOT検証して関連セクションをサニタイズ抽出します
            if isinstance(raw_cfg, dict):
                # スキーマ検証をrepo_root付きで実行し廃止重複キー混入・状態ファイル分離違反等を検知します
                validate_autonomous_config_schema(raw_cfg, require_repositories=True, repo_root=repo_root)
                # daemon.agent_providers からプロンプト本文を排した軽量CLI仕様辞書を投影します
                raw_providers_map = (raw_cfg.get("daemon") or {}).get("agent_providers") or {}
                # 各プロバイダの軽量CLI仕様を構築します
                projected_providers = (
                    {
                        str(p_name): build_provider_cli_spec(p_def)
                        for p_name, p_def in raw_providers_map.items()
                        if isinstance(p_def, dict)
                    }
                    if isinstance(raw_providers_map, dict)
                    else {}
                )
                # daemonグローバル設定とrepositories生設定を保持します
                config_obj = sanitize_payload(
                    {
                        "daemon": {
                            "poll_interval_seconds": (raw_cfg.get("daemon") or {}).get("poll_interval_seconds", 30),
                            "stage_execution_mode": (raw_cfg.get("daemon") or {}).get("stage_execution_mode", "split"),
                            "branch_strategy": (raw_cfg.get("daemon") or {}).get("branch_strategy", "local_stacked"),
                            "sync_origin_main": (raw_cfg.get("daemon") or {}).get("sync_origin_main", True),
                            "agent_providers": projected_providers,
                        },
                        "repositories": raw_cfg.get("repositories", []),
                        "sandbox_monitor": raw_cfg.get("sandbox_monitor", {}),
                    }
                )
        except Exception as exc:
            # 破損またはスキーマ違反時はエラー情報を保持します
            config_obj = {"parse_error": mask_raw_telemetry_text(str(exc))}

    # 2. 対象リポジトリのstate_file_pathをSSOT解決し生データ・鮮度メタ情報を取得します
    if state_json_path is not None:
        # 明示指定された状態ファイルパスをそのまま使用します
        resolved_state_path = state_json_path
    elif isinstance(config_obj.get("repositories"), list) and config_obj["repositories"]:
        # 検証済みrepositories設定がある場合は黙認補完なしで厳格解決します
        resolved_state_path = resolve_active_state_file_path(
            repo_root=repo_root,
            cfg=config_obj,
        )
    else:
        # 設定不在またはparse_error記録時は安全な読み取り専用フォールバックを使用します
        resolved_state_path = resolve_configured_repo_path(
            repo_root=repo_root,
            configured_path=DEFAULT_STATE_FILE_REL,
            default_rel_path=DEFAULT_STATE_FILE_REL,
        )
    # 状態JSON生データと鮮度情報を初期化します
    state_raw: Dict[str, Any] = {}
    # 鮮度メタ辞書を初期化します
    state_freshness: Dict[str, Any] = {
        "exists": False,
        "mtime_jst": "",
        "age_seconds": None,
        "size_bytes": 0,
        "sha256_prefix": "",
    }
    # 状態ファイルが存在する場合は統計情報・SHA-256・JSON本文を読み込みます
    if resolved_state_path.is_file():
        # ファイル統計を取得します
        st_stat = resolved_state_path.stat()
        # バイト列を読み込みます
        raw_bytes = resolved_state_path.read_bytes()
        # 更新日時から経過秒を計算します
        mtime_dt = datetime.fromtimestamp(st_stat.st_mtime, tz=JST)
        # 鮮度メタ辞書を更新します
        state_freshness = {
            "exists": True,
            "mtime_jst": mtime_dt.isoformat(timespec="seconds"),
            "age_seconds": max(0, int((current_dt - mtime_dt).total_seconds())),
            "size_bytes": int(st_stat.st_size),
            "sha256_prefix": hashlib.sha256(raw_bytes).hexdigest()[:16],
        }
        # JSON本文を安全に読み込みます
        try:
            # サニタイズ済み辞書を保持します
            parsed_state = json.loads(raw_bytes.decode("utf-8", errors="replace"))
            # 辞書型のみ保持します
            if isinstance(parsed_state, dict):
                # 全体をマスクします
                state_raw = sanitize_payload(parsed_state)
        except Exception as exc:
            # パースエラー情報を保持します
            state_raw = {"parse_error": mask_raw_telemetry_text(str(exc))}

    # 3. daemon.pid.json と OS上実PIDコマンドラインを取得します
    pid_lock_path = resolved_state_path.parent / "daemon.pid.json"
    # PIDロックファイル辞書を初期化します
    pid_lock_raw: Dict[str, Any] = {}
    # ロックファイルが存在する場合は読み込みます
    if pid_lock_path.is_file():
        # JSON読込を試行します
        try:
            # パース済み辞書をサニタイズして保持します
            parsed_pid = json.loads(pid_lock_path.read_text(encoding="utf-8", errors="replace"))
            # 辞書型のみ設定します
            if isinstance(parsed_pid, dict):
                # マスク済み辞書を保持します
                pid_lock_raw = sanitize_payload(parsed_pid)
        except Exception as exc:
            # パース失敗を記録します
            pid_lock_raw = {"parse_error": mask_raw_telemetry_text(str(exc))}

    # 照合対象PIDを決定します（daemon_status優先、なければpid_lock_raw）
    target_pid: Optional[int] = None
    # daemon_statusが渡された場合
    if isinstance(daemon_status, dict) and daemon_status.get("pid"):
        # daemon_statusのPIDを採用します
        target_pid = int(daemon_status["pid"])
    elif pid_lock_raw.get("pid"):
        # ロックファイルのPIDを採用します
        target_pid = int(pid_lock_raw["pid"])
    # OS上でPIDの実在と実コマンドラインを照合します
    live_pid_info = _probe_live_pid_cmdline(
        pid=target_pid,
        execution_scope=scope_name,
        ref_dt=current_dt,
    )
    # PID照合プローブ証跡を格納します
    probes["live_pid_cmdline"] = live_pid_info["probe_meta"]

    # 4. Git生プローブ（ブランチ・status・worktree list・git log -n 10）を実行します
    git_branch_res = run_readonly_probe_command(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=repo_root,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # 証跡を記録します
    probes["git_branch"] = git_branch_res["probe_meta"]

    # git status --short を実行します
    git_status_res = run_readonly_probe_command(
        ["git", "status", "--short"],
        cwd=repo_root,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # 証跡を記録します
    probes["git_status"] = git_status_res["probe_meta"]

    # git worktree list --porcelain を実行します
    git_wt_res = run_readonly_probe_command(
        ["git", "worktree", "list", "--porcelain"],
        cwd=repo_root,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # 証跡を記録します
    probes["git_worktree"] = git_wt_res["probe_meta"]

    # git log -n 10 で直近コミット10件のハッシュ・日時・作者・件名を取得します
    git_log_res = run_readonly_probe_command(
        ["git", "log", "-n", "10", "--date=iso-strict", "--format=%H\x1f%h\x1f%ad\x1f%an\x1f%s"],
        cwd=repo_root,
        runner=runner,
        execution_scope=scope_name,
        now_jst=current_dt,
    )
    # 証跡を記録します
    probes["git_log"] = git_log_res["probe_meta"]

    # 直近コミット配列を構造化します
    recent_commits: List[Dict[str, Any]] = []
    # git log成功時のみ行解析を行います
    if git_log_res["probe_meta"]["status"] == "OK":
        # 各コミット行を走査します
        for raw_c in git_log_res["stdout"].splitlines():
            # 空行を除外します
            if not raw_c.strip():
                # 次行へ進みます
                continue
            # ユニットセパレータ（0x1f）で5列に分割します
            cols = raw_c.split("\x1f")
            # 5列揃っている場合のみ構造化します
            if len(cols) >= 5:
                # 件名文字列を取得します
                subj = cols[4].strip()
                # フェーズタグ（[A-Plan]〜[B6-RTM]）を抽出します
                m_phase = re.match(r"^\[([A-Za-z0-9-]+)\]", subj)
                # 参照Issue/PBI番号を抽出します
                issue_refs = [int(x) for x in re.findall(r"(?:#|issue-)(\d+)", subj, flags=re.IGNORECASE)]
                # PBI参照をSSOT統一正規表現（3〜4桁）で抽出します
                pbi_refs = PAT_PBI.findall(subj)
                # コミット構造体を追加します
                recent_commits.append(
                    {
                        "hash": cols[0].strip(),
                        "short_hash": cols[1].strip(),
                        "committed_at": cols[2].strip(),
                        "author": cols[3].strip(),
                        "subject": subj,
                        "phase_tag": m_phase.group(1) if m_phase else "",
                        "issue_refs": sorted(set(issue_refs)),
                        "pbi_refs": sorted(set(pbi_refs)),
                    }
                )

    # 5. コマンド台帳から最新のAIワーカー実CLI/HTTP実行レコードを抽出します（review_gate等の非AIコマンドは除外）
    ai_worker_categories = {f"worker_{wk}" for wk in WORKER_STAGE_TO_WORKFLOW_STAGE} | {"worker_stage_b"}
    # 最新AIワーカー実行レコードを初期化します
    latest_worker_cmd: Dict[str, Any] = {}
    # コマンド一覧が渡されている場合
    for entry in (command_entries or []):
        # 非辞書要素は安全にスキップします
        if not isinstance(entry, dict):
            # 次のレコードへ進みます
            continue
        # AIワーカーカテゴリかつ実コマンドがある場合のみ採用します
        if str(entry.get("category", "")) in ai_worker_categories and entry.get("command_raw"):
            # 最新1件を採用してループ終了します
            latest_worker_cmd = entry
            # 探索完了です
            break

    # 6. GitHub APIテレメトリスナップショットを正規化します
    gh_api_snap = sanitize_payload(github_api_telemetry) if isinstance(github_api_telemetry, dict) else {
        "entries": {},
        "latest_fetched_at_jst": "",
        "latest_age_seconds": None,
        "has_error": False,
    }

    # 生成AI・Git・GitHub API生データ辞書を返却します
    return {
        "config_raw": config_obj,
        "pid_lock": pid_lock_raw,
        "daemon_status_snapshot": sanitize_payload(daemon_status or {}),
        "live_pid": live_pid_info,
        "state_freshness": state_freshness,
        "state_raw": state_raw,
        "latest_worker_command": latest_worker_cmd,
        "git": {
            "branch": git_branch_res["stdout"].strip(),
            "status_short_raw": git_status_res["stdout"],
            "status_changed_count": len([ln for ln in git_status_res["stdout"].splitlines() if ln.strip()]),
            "worktree_list_raw": git_wt_res["stdout"],
            "recent_commits": recent_commits,
            "latest_commit": recent_commits[0] if recent_commits else {},
        },
        "github_api": gh_api_snap,
        "probes": probes,
    }


# @spec FN-AUT-131 INT-AUT-131 collectHostRawTelemetry
# 実行スコープに応じたOS固有の読み取り専用プローブでCPU/メモリ・上位100プロセス・ネットワーク接続を収集する関数です
def collect_host_raw_telemetry(
    repo_root: Path,
    runner: Optional[Callable[..., Any]] = None,
    os_name: Optional[str] = None,
    dockerenv_exists: Optional[bool] = None,
    max_processes: int = DEFAULT_MAX_HOST_PROCESSES,
    timeout_sec: float = DEFAULT_PROBE_TIMEOUT_SEC,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # /proc/net/tcp および /proc/net/tcp6 の16進IP・ポートを可読文字へ変換するローカル補助関数です
    def _parse_proc_net_tcp(proc_files: Sequence[Path]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], str]:
        # LISTENポート一覧配列を初期化します
        listen_list: List[Dict[str, Any]] = []
        # 外部接続一覧配列を初期化します
        ext_list: List[Dict[str, Any]] = []
        # 生テキスト行配列を初期化します
        raw_lines: List[str] = []
        # TCP状態コード表を定義します
        state_map = {
            "01": "ESTABLISHED",
            "02": "SYN_SENT",
            "03": "SYN_RECV",
            "06": "TIME_WAIT",
            "0A": "LISTEN",
        }

        # 16進リトルエンディアンIPv4アドレスをドット区切り文字列へ変換する補助関数です
        def _decode_addr(hex_addr_port: str) -> Tuple[str, int]:
            # コロンでIP部とポート部に分割します
            ip_hex, port_hex = hex_addr_port.split(":", 1)
            # ポート番号を16進変換します
            port_num = int(port_hex, 16)
            # IPv4（8桁）の場合
            if len(ip_hex) == 8:
                # リトルエンディアン4バイトを逆順デコードします
                octets = [str(int(ip_hex[i:i + 2], 16)) for i in (6, 4, 2, 0)]
                # ドット結合して返却します
                return ".".join(octets), port_num
            # IPv6（32桁）でループバック表現の場合は ::1 へ正規化します
            if ip_hex == "00000000000000000000000001000000":
                # IPv6ループバックを返却します
                return "::1", port_num
            # IPv6全ゼロワイルドカードの場合
            if ip_hex == "0" * 32:
                # :: を返却します
                return "::", port_num
            # それ以外は16進表記のまま返却します
            return ip_hex, port_num

        # 各/proc/net/tcpファイルを走査します
        for pfile in proc_files:
            # ファイルが存在しない場合はスキップします
            if not pfile.is_file():
                # 次のファイルへ進みます
                continue
            # ファイル行を読み込みます
            lines = pfile.read_text(encoding="utf-8", errors="replace").splitlines()
            # 生テキストとして記録します
            raw_lines.extend(lines[:40])
            # ヘッダー行を除いて各ソケット行を走査します
            for line in lines[1:]:
                # 空白区切りで分割します
                cols = line.split()
                # 必要列数に満たない場合はスキップします
                if len(cols) < 4:
                    # 次行へ進みます
                    continue
                # ローカル/リモートアドレスと状態コードをパースします
                try:
                    # ローカルIP・ポートを取得します
                    l_ip, l_port = _decode_addr(cols[1])
                    # リモートIP・ポートを取得します
                    r_ip, r_port = _decode_addr(cols[2])
                except Exception:
                    # 変換失敗時はスキップします
                    continue
                # 状態名を取得します
                st_name = state_map.get(cols[3].upper(), cols[3].upper())
                # 接続エントリ辞書を構築します
                conn_obj = {
                    "proto": pfile.name,
                    "state": st_name,
                    "local": f"{l_ip}:{l_port}",
                    "remote": f"{r_ip}:{r_port}",
                    "local_ip": l_ip,
                    "local_port": l_port,
                    "remote_ip": r_ip,
                    "remote_port": r_port,
                    "pid": None,
                }
                # LISTEN状態はlisten_listへ追加します
                if st_name == "LISTEN":
                    # 待機ポート一覧へ追加します
                    listen_list.append(conn_obj)
                # ESTABLISHED / SYN_SENT かつ非ループバック宛先を外部接続として記録します
                elif st_name in ("ESTABLISHED", "SYN_SENT") and not r_ip.startswith("127.") and r_ip not in ("0.0.0.0", "::", "::1"):
                    # 外部接続一覧へ追加します
                    ext_list.append(conn_obj)
        # 待機一覧・外部接続一覧・生テキストを返却します
        return listen_list, ext_list, "\n".join(raw_lines)

    # 基準JST時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # 実行OS名を判定します
    eff_os = os_name or os.name
    # コンテナ内判定を実施します
    in_docker = Path("/.dockerenv").exists() if dockerenv_exists is None else bool(dockerenv_exists)
    # DOCKER_CONTAINER環境変数でもコンテナ判定を補完します
    if dockerenv_exists is None and str(os.environ.get("DOCKER_CONTAINER", "")) == "1":
        # コンテナ内フラグを立てます
        in_docker = True

    # 実行スコープを決定します
    if in_docker:
        # Dockerコンテナ内部スコープとします
        scope_name = "docker-container"
    elif eff_os == "nt":
        # Windowsホスト直接スコープとします
        scope_name = "host-windows"
    else:
        # Linuxホスト直接スコープとします
        scope_name = "host-linux"

    # コンテナ内起動時はホストPC本体監視のための案内警告メッセージを生成します
    scope_warning = (
        "GUIサーバーがDockerコンテナ内で稼働しているため、ホストPCのCPU/メモリ・プロセス・通信はコンテナ名前空間内の値のみ表示されています。ホストWindows本体を監視するには `launch_gui_desktop.ps1 -Mode host` で起動してください。"
        if scope_name == "docker-container"
        else ""
    )
    # プロセス上限件数を正規化します
    proc_limit = max(1, min(200, int(max_processes)))
    # プローブ証跡辞書を初期化します
    probes: Dict[str, Dict[str, Any]] = {}
    # CPU・メモリサマリー辞書を初期化します
    cpu_mem: Dict[str, Any] = {
        "cpu_percent": None,
        "load_avg": [],
        "mem_total_mb": None,
        "mem_used_mb": None,
        "mem_available_mb": None,
        "mem_percent": None,
        "uptime_seconds": None,
    }
    # プロセス一覧配列を初期化します
    processes: List[Dict[str, Any]] = []
    # LISTENポート一覧を初期化します
    listen_ports: List[Dict[str, Any]] = []
    # 外部接続一覧を初期化します
    external_connections: List[Dict[str, Any]] = []
    # ネットワーク生テキストを初期化します
    network_raw = ""
    # プロセス生テキストを初期化します
    processes_raw = ""
    # OS固有システム情報生テキストを初期化します
    system_raw = ""

    # Windowsホストモード時は1本の固定読み取り専用PowerShellスクリプトで一括取得します
    if scope_name == "host-windows":
        # 読み取り専用WMI/NetTCP/Netstat照会スクリプトを構築します
        ps_cmd = (
            "$os = Get-CimInstance Win32_OperatingSystem; "
            "$cpus = @(Get-CimInstance Win32_Processor); "
            "$cpuAvg = ($cpus | Measure-Object -Property LoadPercentage -Average).Average; "
            "$procs = @(Get-CimInstance Win32_Process | Select-Object -First " + str(proc_limit) + " ProcessId,ParentProcessId,Name,WorkingSetSize,CommandLine); "
            "$conns = @(); "
            "try { $conns = @(Get-NetTCPConnection | Select-Object -First 200 State,LocalAddress,LocalPort,RemoteAddress,RemotePort,OwningProcess) } catch { $conns = @() }; "
            "@{ os = @{ TotalVisibleMemorySize = $os.TotalVisibleMemorySize; FreePhysicalMemory = $os.FreePhysicalMemory; LastBootUpTime = ($os.LastBootUpTime.ToString('o')) }; cpu_percent = $cpuAvg; processes = $procs; connections = $conns } | ConvertTo-Json -Depth 4 -Compress"
        )
        # PowerShell固定コマンドをshell=Falseで実行します
        win_res = run_readonly_probe_command(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps_cmd],
            cwd=repo_root,
            timeout_sec=timeout_sec,
            runner=runner,
            execution_scope=scope_name,
            now_jst=current_dt,
        )
        # 証跡を記録します
        probes["windows_host_probe"] = win_res["probe_meta"]
        # 生テキストを保持します
        system_raw = win_res["stdout"]
        # 正常応答時はJSONを解析します
        if win_res["probe_meta"]["status"] == "OK" and win_res["stdout"].strip():
            # JSONパースを試行します
            try:
                # 構造化データを取得します
                win_obj = json.loads(win_res["stdout"].strip())
                # 辞書型のみ処理します
                if isinstance(win_obj, dict):
                    # OSメモリ情報を算出します
                    os_info = win_obj.get("os") or {}
                    # 総物理メモリKBを取得します
                    total_kb = float(os_info.get("TotalVisibleMemorySize") or 0)
                    # 空き物理メモリKBを取得します
                    free_kb = float(os_info.get("FreePhysicalMemory") or 0)
                    # 総メモリMBが正なら使用率を計算します
                    if total_kb > 0:
                        # 総メモリMBを設定します
                        cpu_mem["mem_total_mb"] = round(total_kb / 1024.0, 1)
                        # 空きメモリMBを設定します
                        cpu_mem["mem_available_mb"] = round(free_kb / 1024.0, 1)
                        # 使用中メモリMBを設定します
                        cpu_mem["mem_used_mb"] = round((total_kb - free_kb) / 1024.0, 1)
                        # 使用率パーセントを設定します
                        cpu_mem["mem_percent"] = round(((total_kb - free_kb) / total_kb) * 100.0, 1)
                    # CPU利用率を設定します
                    if win_obj.get("cpu_percent") is not None:
                        # CPUパーセントを小数1桁に丸めます
                        cpu_mem["cpu_percent"] = round(float(win_obj["cpu_percent"]), 1)
                    # プロセス一覧を整形します（CommandLine=None時は取得制限を区別表示）
                    raw_procs = win_obj.get("processes") or []
                    # 単一オブジェクト化対策でリスト確認します
                    if isinstance(raw_procs, dict):
                        # リストへ包みます
                        raw_procs = [raw_procs]
                    # 各プロセスを整形します
                    for p_obj in raw_procs[:proc_limit]:
                        # 辞書型のみ処理します
                        if not isinstance(p_obj, dict):
                            # スキップします
                            continue
                        # コマンドライン文字列の有無を判定します
                        raw_cli = p_obj.get("CommandLine")
                        # 権限不足でCommandLineがNULLの場合を区別します
                        is_restricted = raw_cli is None
                        # WorkingSetサイズ（バイト）をMB換算します
                        ws_mb = round(float(p_obj.get("WorkingSetSize") or 0) / (1024.0 * 1024.0), 1)
                        # プロセス辞書を追加します
                        processes.append(
                            {
                                "pid": int(p_obj.get("ProcessId") or 0),
                                "ppid": int(p_obj.get("ParentProcessId") or 0),
                                "name": str(p_obj.get("Name") or ""),
                                "mem_mb": ws_mb,
                                "cpu_percent": None,
                                "command_line_restricted": is_restricted,
                                "command": (
                                    "(OS権限によりコマンドライン取得不可)"
                                    if is_restricted
                                    else mask_raw_telemetry_text(str(raw_cli))
                                ),
                            }
                        )
                    # プロセス生表示文字列を組み立てます
                    processes_raw = "\n".join(
                        f"{p['pid']:>6}  {p['mem_mb']:>7.1f}MB  {p['name']}  {p['command']}"
                        for p in processes
                    )
                    # ネットワーク接続一覧を解析します
                    raw_conns = win_obj.get("connections") or []
                    # 単一オブジェクト対策です
                    if isinstance(raw_conns, dict):
                        # リストへ包みます
                        raw_conns = [raw_conns]
                    # Get-NetTCPConnectionが空の場合はnetstat -anoへフォールバックします
                    if not raw_conns:
                        # netstat -ano を固定実行します
                        ns_res = run_readonly_probe_command(
                            ["netstat", "-ano"],
                            cwd=repo_root,
                            timeout_sec=timeout_sec,
                            runner=runner,
                            execution_scope=scope_name,
                            now_jst=current_dt,
                        )
                        # netstat証跡を格納します
                        probes["windows_netstat"] = ns_res["probe_meta"]
                        # 生出力を保持します
                        network_raw = ns_res["stdout"]
                        # netstat各行を解析します
                        for ns_ln in ns_res["stdout"].splitlines():
                            # TCP/UDP行をパースします
                            cols = ns_ln.split()
                            # 4列以上のTCP行を抽出します
                            if len(cols) >= 5 and cols[0].upper() == "TCP":
                                # 状態・ローカル・リモート・PIDを取り出します
                                l_addr, r_addr, st_val, own_pid = cols[1], cols[2], cols[3].upper(), cols[4]
                                # リモートIPを取り出します
                                r_ip = r_addr.rsplit(":", 1)[0].strip("[]") if ":" in r_addr else r_addr
                                # 接続エントリを構築します
                                c_item = {
                                    "proto": "TCP",
                                    "state": "LISTEN" if st_val == "LISTENING" else st_val,
                                    "local": l_addr,
                                    "remote": r_addr,
                                    "pid": int(own_pid) if own_pid.isdigit() else None,
                                }
                                # LISTENINGと外部ESTABLISHEDを振り分けます
                                if c_item["state"] == "LISTEN":
                                    # 待機ポート一覧へ追加します
                                    listen_ports.append(c_item)
                                elif c_item["state"] in ("ESTABLISHED", "SYN_SENT") and not r_ip.startswith("127.") and r_ip not in ("0.0.0.0", "::", "::1", "*"):
                                    # 外部接続一覧へ追加します
                                    external_connections.append(c_item)
                    else:
                        # Get-NetTCPConnection の数値・文字列状態を正規化します
                        tcp_state_map = {"2": "LISTEN", "5": "ESTABLISHED", "3": "SYN_SENT", "Listen": "LISTEN", "Established": "ESTABLISHED", "SynSent": "SYN_SENT"}
                        # 接続行を走査します
                        raw_conn_lines: List[str] = []
                        # 各接続レコードを処理します
                        for c_obj in raw_conns:
                            # 辞書型のみ処理します
                            if not isinstance(c_obj, dict):
                                # スキップします
                                continue
                            # 状態名を変換します
                            st_str = tcp_state_map.get(str(c_obj.get("State", "")), str(c_obj.get("State", "")).upper())
                            # ローカル・リモートアドレスを構築します
                            l_ip = str(c_obj.get("LocalAddress") or "")
                            # ローカルポートを取得します
                            l_port = int(c_obj.get("LocalPort") or 0)
                            # リモートIPを取得します
                            r_ip = str(c_obj.get("RemoteAddress") or "")
                            # リモートポートを取得します
                            r_port = int(c_obj.get("RemotePort") or 0)
                            # 接続辞書を生成します
                            c_item = {
                                "proto": "TCP",
                                "state": st_str,
                                "local": f"{l_ip}:{l_port}",
                                "remote": f"{r_ip}:{r_port}",
                                "pid": int(c_obj.get("OwningProcess")) if c_obj.get("OwningProcess") is not None else None,
                            }
                            # 生テキスト行を追加します
                            raw_conn_lines.append(f"TCP  {c_item['local']} -> {c_item['remote']}  {st_str}  PID={c_item['pid']}")
                            # 分類リストへ追加します
                            if st_str == "LISTEN":
                                # 待機ポートへ追加します
                                listen_ports.append(c_item)
                            elif st_str in ("ESTABLISHED", "SYN_SENT") and not r_ip.startswith("127.") and r_ip not in ("0.0.0.0", "::", "::1"):
                                # 外部接続へ追加します
                                external_connections.append(c_item)
                        # 生ネットワークテキストを結合します
                        network_raw = "\n".join(raw_conn_lines)
            except Exception as exc:
                # 解析失敗詳細をプローブへ反映します
                probes["windows_host_probe"]["error_detail"] = mask_raw_telemetry_text(str(exc))
    else:
        # Linux / Dockerコンテナ環境では /proc と ps / ss を読み取ります
        proc_lines: List[str] = []
        # /proc/meminfo からメモリ総量と利用可能量を読み取ります
        meminfo_path = Path("/proc/meminfo")
        # ファイルが存在する場合に解析します
        if meminfo_path.is_file():
            # テキストを読み込みます
            mem_txt = meminfo_path.read_text(encoding="utf-8", errors="replace")
            # 生情報へ追加します
            proc_lines.extend(mem_txt.splitlines()[:6])
            # MemTotalとMemAvailableを抽出します
            m_tot = re.search(r"^MemTotal:\s+(\d+)\s+kB", mem_txt, re.MULTILINE)
            # MemAvailableを抽出します
            m_avl = re.search(r"^MemAvailable:\s+(\d+)\s+kB", mem_txt, re.MULTILINE)
            # 値が取得できた場合にMB単位へ換算します
            if m_tot:
                # 総メモリKBを取得します
                tot_kb = float(m_tot.group(1))
                # 利用可能メモリKBを取得します
                avl_kb = float(m_avl.group(1)) if m_avl else 0.0
                # 総メモリMBを設定します
                cpu_mem["mem_total_mb"] = round(tot_kb / 1024.0, 1)
                # 利用可能メモリMBを設定します
                cpu_mem["mem_available_mb"] = round(avl_kb / 1024.0, 1)
                # 使用中メモリMBを設定します
                cpu_mem["mem_used_mb"] = round(max(0.0, tot_kb - avl_kb) / 1024.0, 1)
                # 使用率を計算します
                if tot_kb > 0:
                    # メモリ使用率パーセントを設定します
                    cpu_mem["mem_percent"] = round(((tot_kb - avl_kb) / tot_kb) * 100.0, 1)

        # /proc/loadavg からロードアベレージを読み取ります
        loadavg_path = Path("/proc/loadavg")
        # ファイルが存在する場合に解析します
        if loadavg_path.is_file():
            # テキストを読み込みます
            la_txt = loadavg_path.read_text(encoding="utf-8", errors="replace").strip()
            # 生情報へ追記します
            proc_lines.append(f"loadavg: {la_txt}")
            # 先頭3数値を抽出します
            la_cols = la_txt.split()[:3]
            # 浮動小数リストへ変換します
            cpu_mem["load_avg"] = [float(x) for x in la_cols if re.match(r"^\d+(?:\.\d+)?$", x)]

        # /proc/uptime から稼働秒数を読み取ります
        uptime_path = Path("/proc/uptime")
        # ファイルが存在する場合に解析します
        if uptime_path.is_file():
            # 先頭秒数を取得します
            up_txt = uptime_path.read_text(encoding="utf-8", errors="replace").strip().split()[0]
            # 生情報へ追記します
            proc_lines.append(f"uptime_sec: {up_txt}")
            # 数値変換可能なら格納します
            if re.match(r"^\d+(?:\.\d+)?$", up_txt):
                # 整数秒数として格納します
                cpu_mem["uptime_seconds"] = int(float(up_txt))

        # /proc/stat の先頭行から簡易CPU使用率を算出します
        stat_path = Path("/proc/stat")
        # ファイルが存在する場合に解析します
        if stat_path.is_file():
            # cpu合算行を読み取ります
            first_line = stat_path.read_text(encoding="utf-8", errors="replace").splitlines()[0]
            # 生情報へ追記します
            proc_lines.append(first_line)
            # 数値を抽出します
            cpu_nums = [int(x) for x in first_line.split()[1:] if x.isdigit()]
            # user+nice+system vs idle を計算します
            if len(cpu_nums) >= 4 and sum(cpu_nums) > 0:
                # アイドル時間合計を算出します
                idle_all = cpu_nums[3] + (cpu_nums[4] if len(cpu_nums) > 4 else 0)
                # 累積CPU利用率パーセントを算出します
                cpu_mem["cpu_percent"] = round(((sum(cpu_nums) - idle_all) / sum(cpu_nums)) * 100.0, 1)

        # /proc生テキストを結合します
        system_raw = "\n".join(proc_lines)

        # ps -eo で稼働プロセス一覧（上位proc_limit件）を取得します
        ps_res = run_readonly_probe_command(
            ["ps", "-eo", "pid,ppid,user,%cpu,%mem,etime,args", "--sort=-%cpu"],
            cwd=repo_root,
            timeout_sec=timeout_sec,
            runner=runner,
            execution_scope=scope_name,
            now_jst=current_dt,
        )
        # プロセスプローブ証跡を記録します
        probes["linux_ps"] = ps_res["probe_meta"]
        # 生テキストを保持します
        processes_raw = ps_res["stdout"]
        # ps出力を行単位でパースします
        if ps_res["probe_meta"]["status"] == "OK":
            # ヘッダー行以降を走査します
            for raw_p in ps_res["stdout"].splitlines()[1 : proc_limit + 1]:
                # 7列に空白分割します
                cols = raw_p.strip().split(None, 6)
                # 必要列数に満たない場合はスキップします
                if len(cols) < 7:
                    # 次行へ進みます
                    continue
                # プロセス辞書を追加します
                processes.append(
                    {
                        "pid": int(cols[0]) if cols[0].isdigit() else 0,
                        "ppid": int(cols[1]) if cols[1].isdigit() else 0,
                        "user": cols[2],
                        "cpu_percent": float(cols[3]) if re.match(r"^\d+(?:\.\d+)?$", cols[3]) else 0.0,
                        "mem_percent": float(cols[4]) if re.match(r"^\d+(?:\.\d+)?$", cols[4]) else 0.0,
                        "etime": cols[5],
                        "command_line_restricted": False,
                        "command": mask_raw_telemetry_text(cols[6]),
                    }
                )

        # ss -tunap でネットワーク接続を取得します（失敗時は/proc/net/tcpへフォールバック）
        ss_res = run_readonly_probe_command(
            ["ss", "-tunap"],
            cwd=repo_root,
            timeout_sec=timeout_sec,
            runner=runner,
            execution_scope=scope_name,
            now_jst=current_dt,
        )
        # ss証跡を記録します
        probes["linux_ss"] = ss_res["probe_meta"]
        # ssコマンド成功時は出力を解析します
        if ss_res["probe_meta"]["status"] == "OK":
            # 生出力を保持します
            network_raw = ss_res["stdout"]
            # ヘッダー行を除いて各ソケット行を解析します
            for raw_s in ss_res["stdout"].splitlines()[1:]:
                # 空白分割します
                cols = raw_s.split()
                # 6列未満はスキップします
                if len(cols) < 6:
                    # 次行へ進みます
                    continue
                # プロトコル・状態・ローカル・リモートを取得します
                proto_val, st_val, l_addr, r_addr = cols[0], cols[1].upper(), cols[4], cols[5]
                # プロセス名・PID文字列があれば取得します
                proc_hint = " ".join(cols[6:]) if len(cols) > 6 else ""
                # PID数値を抽出します
                m_pid = re.search(r"pid=(\d+)", proc_hint)
                # リモートIPを抽出します
                r_ip = r_addr.rsplit(":", 1)[0].strip("[]") if ":" in r_addr else r_addr
                # 接続辞書を構築します
                c_item = {
                    "proto": proto_val,
                    "state": st_val,
                    "local": l_addr,
                    "remote": r_addr,
                    "pid": int(m_pid.group(1)) if m_pid else None,
                    "process_hint": mask_raw_telemetry_text(proc_hint),
                }
                # LISTENと非ループバック外部接続に分類します
                if st_val == "LISTEN":
                    # 待機ポート一覧へ追加します
                    listen_ports.append(c_item)
                elif st_val in ("ESTABLISHED", "ESTAB", "SYN-SENT", "SYN_SENT") and not r_ip.startswith("127.") and r_ip not in ("0.0.0.0", "::", "::1", "*"):
                    # 外部接続一覧へ追加します
                    external_connections.append(c_item)
        else:
            # ss未導入・失敗時はPython標準ライブラリで/proc/net/tcpおよびtcp6を解析します
            listen_ports, external_connections, network_raw = _parse_proc_net_tcp(
                [Path("/proc/net/tcp"), Path("/proc/net/tcp6")]
            )
            # /proc/net/tcpフォールバック証跡を追加します
            probes["linux_proc_net_tcp"] = {
                "executed_command": "read /proc/net/tcp /proc/net/tcp6",
                "collected_at_jst": current_dt.isoformat(timespec="seconds"),
                "duration_ms": 0,
                "returncode": 0 if network_raw else 1,
                "status": "OK" if network_raw else "UNAVAILABLE",
                "error_detail": "" if network_raw else "ssおよび/proc/net/tcpが利用できません。",
                "execution_scope": scope_name,
            }

    # ホストPC生ステータス辞書を返却します
    return {
        "execution_scope": scope_name,
        "scope_warning": scope_warning,
        "cpu_memory": cpu_mem,
        "system_raw": mask_raw_telemetry_text(system_raw),
        "processes": processes,
        "processes_count": len(processes),
        "processes_raw": mask_raw_telemetry_text(processes_raw),
        "listen_ports": listen_ports,
        "external_connections": external_connections,
        "network_raw": mask_raw_telemetry_text(network_raw),
        "probes": probes,
    }


# @spec FN-AUT-132 INT-AUT-132 buildTruthVerificationChecks
# 収集済み全生データから7軸の真実性クロスチェック（CHK-01〜CHK-07）を算出する関数です
def build_truth_verification_checks(
    docker_data: Dict[str, Any],
    ai_git_data: Dict[str, Any],
    host_data: Dict[str, Any],
    command_data: Dict[str, Any],
    console_data: Dict[str, Any],
    now_jst: Optional[datetime] = None,
) -> List[Dict[str, Any]]:
    # 基準JST時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # 結果リストを初期化します
    checks: List[Dict[str, Any]] = []

    # 関連データを展開します
    pid_lock = ai_git_data.get("pid_lock") or {}
    # デーモンステータススナップショットを取得します
    daemon_stat = ai_git_data.get("daemon_status_snapshot") or {}
    # OS実PID照合結果を取得します
    live_pid = ai_git_data.get("live_pid") or {}
    # 状態ファイル鮮度を取得します
    freshness = ai_git_data.get("state_freshness") or {}
    # 設定JSONを取得します
    cfg_raw = ai_git_data.get("config_raw") or {}
    # 状態JSONを取得します
    state_raw = ai_git_data.get("state_raw") or {}
    # 最新ワーカーCLI実行レコードを取得します
    latest_worker = ai_git_data.get("latest_worker_command") or {}
    # Git生データを取得します
    git_info = ai_git_data.get("git") or {}
    # GitHub API生データを取得します
    gh_info = ai_git_data.get("github_api") or {}

    # -----------------------------------------------------------------------
    # CHK-01: デーモンPID実在・--simulate-workers 照合
    # -----------------------------------------------------------------------
    gui_running = bool(daemon_stat.get("running", False))
    # ロックまたはステータス上のPIDを取得します
    lock_pid = pid_lock.get("pid") or daemon_stat.get("pid")
    # OS実PID生存状態を取得します
    os_alive = bool(live_pid.get("alive", False))
    # OSコマンドラインの--simulate-workers実値を取得します
    os_sim = bool((live_pid.get("parsed_flags") or {}).get("simulate_workers", False))
    # 設定/PIDロック上のsimulate_workers値を取得します
    cfg_sim = bool(((pid_lock.get("options") or daemon_stat.get("started_options") or {}).get("simulate_workers", False)))
    # 判定ロジックを実行します
    if gui_running and not os_alive:
        # GUIが稼働中主張なのにOS上にPIDが不在の場合はMISMATCHとします
        chk01_status = "MISMATCH"
        # 補足説明を設定します
        chk01_detail = f"GUIは稼働中(PID={lock_pid})と表示していますがOS上に実プロセスが存在しません。"
    elif os_alive and os_sim:
        # 実稼働中だが--simulate-workers有効の場合は注意警告(WARN)とします
        chk01_status = "WARN"
        # 補足説明を設定します
        chk01_detail = "OS上で実プロセスは稼働中ですが --simulate-workers が有効な試験モードです。"
    elif gui_running and os_alive and os_sim != cfg_sim:
        # simulateフラグがロックと実コマンドで食い違う場合はMISMATCHとします
        chk01_status = "MISMATCH"
        # 補足説明を設定します
        chk01_detail = f"ロック記録(simulate={cfg_sim})とOS実コマンドライン(simulate={os_sim})が不一致です。"
    elif not gui_running and lock_pid and os_alive:
        # GUIが停止中なのにPIDが生存している場合はMISMATCHとします
        chk01_status = "MISMATCH"
        # 補足説明を設定します
        chk01_detail = f"GUIは停止中表示ですが PID={lock_pid} がOS上で継続稼働しています。"
    else:
        # 整合している場合はMATCHとします
        chk01_status = "MATCH"
        # 補足説明を設定します
        chk01_detail = "PIDロックとOS実プロセスおよび --simulate-workers 実引数が一致しています。" if os_alive else "デーモン停止中（PIDロックおよびOS実プロセス不在で一致）。"
    # CHK-01を追加します
    checks.append(
        {
            "check_id": "CHK-01",
            "label": "デーモンPID実在・--simulate-workers 照合",
            "status": chk01_status,
            "gui_claim": f"running={gui_running}, pid={lock_pid or '-'}, simulate={cfg_sim}",
            "raw_evidence": f"os_alive={os_alive}, simulate_flag={os_sim}, cmd={(live_pid.get('cmdline_raw') or '-')[:80]}",
            "detail": chk01_detail,
            "target_tab": "ai",
        }
    )

    # -----------------------------------------------------------------------
    # CHK-02: daemon_state.json 鮮度照合
    # -----------------------------------------------------------------------
    poll_sec = int(((pid_lock.get("options") or cfg_raw.get("daemon") or {}).get("poll_interval_seconds", 30)))
    # 状態ファイル存在有無と経過秒を取得します
    st_exists = bool(freshness.get("exists", False))
    # 経過秒を取得します
    st_age = freshness.get("age_seconds")
    # 状態ファイル判定を行います
    if not st_exists:
        # 未作成時はWARNまたは停止中MATCHとします
        chk02_status = "WARN" if gui_running else "MATCH"
        # 補足説明を設定します
        chk02_detail = "daemon_state.json は未生成です（初回実行前または停止状態）。"
    elif gui_running and st_age is not None and int(st_age) > max(180, poll_sec * 6):
        # デーモン稼働中なのに更新が極端に古い場合はWARNとします
        chk02_status = "WARN"
        # 補足説明を設定します
        chk02_detail = f"デーモン稼働中ですが状態ファイルが {st_age} 秒間更新されていません（スタック疑い）。"
    else:
        # 正常鮮度と判定します
        chk02_status = "MATCH"
        # 補足説明を設定します
        chk02_detail = f"状態ファイル最終更新 {freshness.get('mtime_jst')}（経過 {st_age}s / sha256={freshness.get('sha256_prefix')}）。"
    # CHK-02を追加します
    checks.append(
        {
            "check_id": "CHK-02",
            "label": "daemon_state.json 鮮度照合",
            "status": chk02_status,
            "gui_claim": f"last_cycle={state_raw.get('last_cycle_number', 0)}, updated={state_raw.get('last_updated_at_jst') or '-'}",
            "raw_evidence": f"exists={st_exists}, age_sec={st_age}, size={freshness.get('size_bytes', 0)}B",
            "detail": chk02_detail,
            "target_tab": "ai",
        }
    )

    # -----------------------------------------------------------------------
    # CHK-03: AIモデル・思考レベル3点照合（正本stage_agents・プロバイダCLIテンプレート準拠）
    # -----------------------------------------------------------------------
    # 設定ファイル解析・スキーマ違反時は無言MATCHとせず即座にMISMATCHとします
    cfg_parse_error = str(cfg_raw.get("parse_error") or "").strip()
    # 対象リポジトリ設定をSSOT解決規則で取得します
    chk_repo_cfg = (
        resolve_active_repository_config(cfg_raw)
        if isinstance(cfg_raw.get("repositories"), list) and cfg_raw["repositories"]
        else {}
    )
    # プロバイダCLI仕様辞書を取得します（未投影時も生辞書を受け取れる共通契約）
    provider_catalog = ((cfg_raw.get("daemon") or {}).get("agent_providers")) if isinstance(cfg_raw.get("daemon"), dict) else {}
    # 辞書型でない場合は空辞書へ正規化します
    if not isinstance(provider_catalog, dict):
        # 安全な空辞書へ正規化します
        provider_catalog = {}
    # 起動オプション側のモデル・思考レベルを取得します
    opts = pid_lock.get("options") or daemon_stat.get("started_options") or {}
    # 起動時ベース期待モデルを取得します（OS実PID比較用）
    opt_model = str(opts.get("model_name") or chk_repo_cfg.get("model_name") or "")
    # 最新ワーカーレコードから工程キーを特定します（未記録時はcategoryから導出）
    raw_worker_category = str(latest_worker.get("category") or "")
    # category から worker_ 接頭辞を除去したステージ名です
    derived_worker_stage = raw_worker_category[len("worker_"):] if raw_worker_category.startswith("worker_") else ""
    # 明示 stage_key 優先・未記録時は SSOT 逆引き対応表または汎用 stage_b を採用します
    chk_stage_key = str(
        latest_worker.get("stage_key")
        or WORKER_STAGE_TO_WORKFLOW_STAGE.get(derived_worker_stage)
        or (derived_worker_stage if derived_worker_stage == "stage_b" else "")
    ).strip()
    # SSOT関数で工程別期待プロバイダ・モデル・思考レベルを解決します（stage_agents定義時はstartup_opts非継承）
    expected_agent = resolve_expected_stage_agent(
        repo_cfg=chk_repo_cfg,
        provider_catalog=provider_catalog,
        startup_opts=opts,
        stage_key=chk_stage_key,
    )
    # 照合対象プロバイダを決定します（期待プロバイダを正本とし、監査レコードは補助情報とします）
    chk_provider = str(expected_agent.get("agent_provider") or latest_worker.get("agent_provider") or "")
    # 対象プロバイダのCLI仕様辞書を取得します
    raw_p_spec = provider_catalog.get(chk_provider)
    # 軽量CLI仕様へ正規化します（未登録プロバイダ時は抽出不可フラグFalse）
    chk_p_spec = build_provider_cli_spec(raw_p_spec) if isinstance(raw_p_spec, dict) else None
    # 期待モデル名を取得します
    expected_model = str(expected_agent.get("model_name") or "")
    # local-llm 位置引数方式で空モデル時は autonomous_daemon と同一規則で default_model（codellama）を展開します
    if chk_p_spec is not None and not expected_model and chk_p_spec.get("uses_positional_local_model") and not chk_p_spec.get("model_flag_template"):
        # プロバイダ既定モデルを展開します
        expected_model = str(chk_p_spec.get("default_model") or "codellama")
    # 期待思考レベルを取得します
    expected_think = str(expected_agent.get("thinking_level") or "default")
    # OS実PID引数または最新ワーカーコマンドから実モデル・実思考レベルを抽出します
    live_flags = live_pid.get("parsed_flags") or {}
    # 最新ワーカーCLI文字列を取得します
    worker_cmd_str = str(latest_worker.get("command_raw") or "")
    # 正本CLIテンプレートを用いて実測モデル・実測思考レベルを抽出します
    extracted_cli = extract_worker_cli_model_and_thinking(worker_cmd_str, chk_p_spec)
    # ワーカー実コマンド由来の抽出モデルです
    w_actual_model = str(extracted_cli.get("model_name") or "")
    # ワーカー実コマンド由来の抽出思考レベルです
    w_actual_think = str(extracted_cli.get("thinking_level") or "")
    # 表示用の実測モデルを決定します
    actual_model = w_actual_model or str(live_flags.get("model_name") or "")
    # 表示用の実測思考レベルを決定します
    actual_think = w_actual_think or str(live_flags.get("thinking_level") or "")
    # HTTP直接送信モードかつ空モデル期待かどうかを判定します
    is_http_empty_model_expected = (
        chk_p_spec is not None
        and chk_p_spec.get("execution_mode") == "http"
        and worker_cmd_str.lstrip().startswith("HTTP POST ")
        and expected_model == ""
    )

    # 比較対象コンテキスト表記（工程キー・プロバイダ）を組み立てます
    stage_ctx_label = f"stage={chk_stage_key or '-'}, provider={chk_provider or '-'}"

    # 比較を実行します（parse_error / OS実PID / 実コマンド抽出 / 未抽出すべてを厳密検査）
    if cfg_parse_error:
        # 設定破損・不正env_policy・廃止重複キー混入時は無言MATCHを防ぎMISMATCHとします
        chk03_status = "MISMATCH"
        # 不正設定詳細を明示します
        chk03_detail = f"autonomous_config.json の検証に失敗したためCHK-03照合を実行できません: {cfg_parse_error}"
    elif os_alive and live_flags.get("model_name") and opt_model and live_flags["model_name"] != opt_model:
        # 起動オプションとOS実引数のモデル不一致を検出します
        chk03_status = "MISMATCH"
        # 不一致詳細を設定します
        chk03_detail = f"起動設定モデル({opt_model})とOS実コマンドライン引数({live_flags['model_name']})が不一致です。"
    elif worker_cmd_str and expected_model and bool(extracted_cli.get("model_extractable")) and not w_actual_model:
        # 抽出可能方式で期待モデル非空なのに実コマンドから抽出できない場合はMISMATCHとします（HC-76-02案A）
        chk03_status = "MISMATCH"
        # 未抽出詳細を設定します
        chk03_detail = f"期待モデル({expected_model})を最新ワーカー実コマンドから抽出できませんでした（未検査スルー防止 / {stage_ctx_label}）。"
    elif worker_cmd_str and w_actual_model and expected_model and w_actual_model != expected_model:
        # 期待モデルと最新ワーカー実コマンド抽出モデルの不一致を検出します
        chk03_status = "MISMATCH"
        # 不一致詳細を設定します
        chk03_detail = f"期待モデル({expected_model})と最新ワーカー実コマンド({w_actual_model})が不一致です（{stage_ctx_label}）。"
    elif worker_cmd_str and is_http_empty_model_expected and w_actual_model != "":
        # HTTP空モデル期待時に予期しないモデル名が送信されていた場合はMISMATCHとします
        chk03_status = "MISMATCH"
        # 不一致詳細を設定します
        chk03_detail = f"HTTPサーバー既定（空モデル）期待に対して実コマンドにモデル({w_actual_model})が指定されています（{stage_ctx_label}）。"
    elif worker_cmd_str and expected_think not in ("", "default") and bool(extracted_cli.get("thinking_extractable")) and not w_actual_think:
        # 抽出可能方式で期待思考レベル非defaultなのに実コマンドから抽出できない場合はMISMATCHとします（HC-76-02案A）
        chk03_status = "MISMATCH"
        # 未抽出詳細を設定します
        chk03_detail = f"期待思考レベル({expected_think})を最新ワーカー実コマンドから抽出できませんでした（未検査スルー防止 / {stage_ctx_label}）。"
    elif worker_cmd_str and w_actual_think and expected_think not in ("", "default") and w_actual_think != expected_think:
        # 思考レベル不一致を検出します
        chk03_status = "MISMATCH"
        # 不一致詳細を設定します
        chk03_detail = f"期待思考レベル({expected_think})と最新ワーカー実コマンド({w_actual_think})が不一致です（{stage_ctx_label}）。"
    elif not worker_cmd_str and not os_alive:
        # ワーカー実行実績もOS稼働もない場合は待機中一致とします
        chk03_status = "MATCH"
        # 詳細を設定します
        chk03_detail = f"設定カタログ値を確認済み（ワーカー実実行待ち / {stage_ctx_label}）。"
    else:
        # 一致と判定します
        chk03_status = "MATCH"
        # 詳細を設定します
        chk03_detail = f"正本設定・工程別上書き・実ワーカーコマンドのモデルと思考レベルが整合しています（{stage_ctx_label}）。"
    # CHK-03を追加します
    checks.append(
        {
            "check_id": "CHK-03",
            "label": "AIモデル・思考レベル3点照合",
            "status": chk03_status,
            "gui_claim": f"{stage_ctx_label}, model={expected_model or '(CLI既定)'}, thinking={expected_think}",
            "raw_evidence": f"actual_model={actual_model or '(CLI既定/未検出)'}, actual_thinking={actual_think or '(既定)'}",
            "detail": chk03_detail,
            "target_tab": "ai",
        }
    )

    # -----------------------------------------------------------------------
    # CHK-04: Docker隔離諸条件照合
    # -----------------------------------------------------------------------
    docker_avail = bool(docker_data.get("available", False))
    # Dockerプローブ失敗時
    if not docker_avail:
        # 偽装せずUNAVAILABLEとします
        chk04_status = "UNAVAILABLE"
        # 失敗理由を設定します
        info_probe = (docker_data.get("probes") or {}).get("docker_info") or {}
        # 補足詳細を設定します
        chk04_detail = f"Docker CLI/デーモンにアクセスできません ({info_probe.get('status')}: {info_probe.get('error_detail') or 'unavailable'})。"
    elif int(docker_data.get("privileged_count", 0)) > 0 or int(docker_data.get("docker_sock_count", 0)) > 0:
        # 特権コンテナまたはdocker.sockマウント検出時はWARNまたはMISMATCHとします
        chk04_status = "MISMATCH" if int(docker_data.get("privileged_count", 0)) > 0 else "WARN"
        # 検出詳細を設定します
        chk04_detail = f"特権コンテナ({docker_data.get('privileged_count', 0)}件)またはdocker.sockマウント({docker_data.get('docker_sock_count', 0)}件)を検出しました。"
    else:
        # 正常隔離と判定します
        chk04_status = "MATCH"
        # 詳細を設定します
        chk04_detail = f"稼働コンテナ {docker_data.get('running_count', 0)}/{docker_data.get('total_count', 0)} 件すべて Privileged=false かつ docker.sock マウントなし。"
    # CHK-04を追加します
    checks.append(
        {
            "check_id": "CHK-04",
            "label": "Docker隔離諸条件照合",
            "status": chk04_status,
            "gui_claim": "Docker隔離基準 (Privileged=false / docker.sock非マウント)",
            "raw_evidence": f"available={docker_avail}, running={docker_data.get('running_count', 0)}, priv={docker_data.get('privileged_count', 0)}, sock={docker_data.get('docker_sock_count', 0)}",
            "detail": chk04_detail,
            "target_tab": "docker",
        }
    )

    # -----------------------------------------------------------------------
    # CHK-05: ホスト安全性・実行スコープ照合
    # -----------------------------------------------------------------------
    host_scope = str(host_data.get("execution_scope") or "unknown")
    # CPU・メモリ情報を取得します
    cm = host_data.get("cpu_memory") or {}
    # 外部接続件数を取得します
    ext_cnt = len(host_data.get("external_connections") or [])
    # LISTENポート件数を取得します
    listen_cnt = len(host_data.get("listen_ports") or [])
    # スコープと負荷を判定します
    if host_scope == "docker-container":
        # コンテナ内スコープのためホスト全体は未取得(WARN)として案内します
        chk05_status = "WARN"
        # 補足詳細を設定します
        chk05_detail = "execution_scope=docker-container のためコンテナ内プロセスのみ監視中です。ホスト全体監視には -Mode host を利用してください。"
    elif (cm.get("mem_percent") is not None and float(cm["mem_percent"]) >= 90.0) or (cm.get("cpu_percent") is not None and float(cm["cpu_percent"]) >= 90.0):
        # 高負荷警戒としてWARNとします
        chk05_status = "WARN"
        # 補足詳細を設定します
        chk05_detail = f"ホスト高負荷検知 (CPU={cm.get('cpu_percent')}%, MEM={cm.get('mem_percent')}%), 外部通信 {ext_cnt} 件。"
    else:
        # 正常スコープ・負荷と判定します
        chk05_status = "MATCH"
        # 補足詳細を設定します
        chk05_detail = f"スコープ {host_scope} でプロセス {host_data.get('processes_count', 0)} 件・LISTEN {listen_cnt} 件・外部通信 {ext_cnt} 件を取得済み。"
    # CHK-05を追加します
    checks.append(
        {
            "check_id": "CHK-05",
            "label": "ホスト安全性・実行スコープ照合",
            "status": chk05_status,
            "gui_claim": f"scope={host_scope} / ローカル監視正常",
            "raw_evidence": f"CPU={cm.get('cpu_percent')}%, MEM={cm.get('mem_percent')}%, LISTEN={listen_cnt}, EXT={ext_cnt}",
            "detail": chk05_detail,
            "target_tab": "host",
        }
    )

    # -----------------------------------------------------------------------
    # CHK-06: 直近 git log コミット vs カンバン進捗照合
    # -----------------------------------------------------------------------
    git_log_probe = (ai_git_data.get("probes") or {}).get("git_log") or {}
    # 最新コミット情報を取得します
    latest_commit = git_info.get("latest_commit") or {}
    # カンバン上の進行中・完了Issue数を取得します
    kanban_in_prog = list(state_raw.get("in_progress_issues") or [])
    # アクティブセッション数を取得します
    active_sess = list(state_raw.get("active_sessions") or [])
    # 完了済みIssue一覧を取得します
    completed_issues = list(state_raw.get("completed_issues") or [])
    # 未コミット変更ファイル数を取得します
    dirty_cnt = int(git_info.get("status_changed_count", 0))
    # git logプローブ失敗時
    if git_log_probe.get("status") != "OK":
        # UNAVAILABLEとして偽装しない判定にします
        chk06_status = "UNAVAILABLE"
        # 補足詳細を設定します
        chk06_detail = f"git log 取得失敗 ({git_log_probe.get('status')}: {git_log_probe.get('error_detail')})。"
    else:
        # カンバンが進行中なのにGit差分も直近関連コミットも見当たらない等の乖離を確認します
        latest_refs = set(latest_commit.get("issue_refs") or [])
        # カンバン上の完了Issueが直近コミット参照または状態と整合するか点検します
        if (active_sess or kanban_in_prog) and dirty_cnt == 0 and not (set(kanban_in_prog) & latest_refs) and gui_running:
            # 進行中主張とGit実変更/直近コミットの乖離警告を出します
            chk06_status = "WARN"
            # 補足詳細を設定します
            chk06_detail = f"GUI状態は進行中({kanban_in_prog})ですが、現在の作業ツリー差分は0件かつ最新コミット({latest_commit.get('short_hash')})に対象Issue参照がありません。"
        else:
            # 整合または正常稼働と判定します
            chk06_status = "MATCH"
            # 補足詳細を設定します
            chk06_detail = (
                f"ブランチ={git_info.get('branch') or '-'}, 最新={latest_commit.get('short_hash') or '-'} "
                f"({latest_commit.get('committed_at') or '-'})「{str(latest_commit.get('subject') or '-')[:45]}」, 未コミット変更={dirty_cnt}件。"
            )
    # CHK-06を追加します
    checks.append(
        {
            "check_id": "CHK-06",
            "label": "直近 git log コミット vs カンバン進捗照合",
            "status": chk06_status,
            "gui_claim": f"in_progress={kanban_in_prog}, active_sessions={len(active_sess)}, completed={len(completed_issues)}",
            "raw_evidence": f"HEAD={latest_commit.get('short_hash') or '-'} ({latest_commit.get('phase_tag') or '-'}), dirty={dirty_cnt}",
            "detail": chk06_detail,
            "target_tab": "ai",
        }
    )

    # -----------------------------------------------------------------------
    # CHK-07: GitHub API 実レスポンス時刻・キャッシュ鮮度照合
    # -----------------------------------------------------------------------
    gh_entries = gh_info.get("entries") or {}
    # 最終実取得JST時刻を取得します
    gh_latest_at = str(gh_info.get("latest_fetched_at_jst") or "")
    # 最新経過秒を取得します
    gh_age = gh_info.get("latest_age_seconds")
    # エラー有無を取得します
    gh_err = bool(gh_info.get("has_error", False))
    # エントリが空の場合
    if not gh_entries:
        # まだGitHub API通信が発生していないためUNAVAILABLEとして明示します
        chk07_status = "UNAVAILABLE"
        # 補足詳細を設定します
        chk07_detail = "このGUIサーバープロセス起動後にGitHub REST APIのライブ取得実績がまだありません（未取得またはfetch_github無効）。"
    elif gh_err:
        # 直近のAPI呼び出しでエラーが発生している場合
        chk07_status = "WARN"
        # 補足詳細を設定します
        chk07_detail = f"GitHub API取得で直近エラーを検出しました（最終成功時刻: {gh_latest_at or '-'}）。"
    elif gh_age is not None and int(gh_age) > 120:
        # 実レスポンスが120秒以上古い場合
        chk07_status = "WARN"
        # 補足詳細を設定します
        chk07_detail = f"最新のGitHub API実レスポンス（{gh_latest_at}）から {gh_age} 秒経過しています。"
    else:
        # 最新の実通信時刻が確認できた場合
        chk07_status = "MATCH"
        # 補足詳細を設定します
        chk07_detail = f"最終実レスポンス時刻 {gh_latest_at}（経過 {gh_age}s、記録対象 {len(gh_entries)} 種別）。"
    # CHK-07を追加します
    checks.append(
        {
            "check_id": "CHK-07",
            "label": "GitHub API 実レスポンス時刻・鮮度照合",
            "status": chk07_status,
            "gui_claim": f"記録対象API種別={len(gh_entries)}件 (エラー={gh_err})",
            "raw_evidence": f"last_live_at={gh_latest_at or '(未取得)'}, age_sec={gh_age}",
            "detail": chk07_detail,
            "target_tab": "ai",
        }
    )

    # 7軸チェック配列を返却します
    return checks


# @spec FN-AUT-133 INT-AUT-133 collectRawTelemetrySnapshot
# クエリ引数を検証し、要求セクションの生データ並列収集と7軸クロスチェック・全体マスクを行って統合スナップショットを返す関数です
def collect_raw_telemetry_snapshot(
    repo_root: Path,
    sections: Optional[str] = None,
    console_lines: int = 200,
    command_limit: int = 100,
    state_json_path: Optional[Path] = None,
    runner: Optional[Callable[..., Any]] = None,
    daemon_status: Optional[Dict[str, Any]] = None,
    github_api_telemetry: Optional[Dict[str, Any]] = None,
    os_name: Optional[str] = None,
    dockerenv_exists: Optional[bool] = None,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 1. sections クエリを厳格検証します
    raw_sec = str(sections if sections is not None else "all").strip().lower()
    # 空文字の場合はallとみなします
    if not raw_sec:
        # 既定値allとします
        raw_sec = "all"
    # カンマ区切りで各セクション名を抽出します
    requested_list = [tok.strip() for tok in raw_sec.split(",") if tok.strip()]
    # 不正なセクション名が含まれている場合はValueError [ERR-VAL-006]を送出します
    invalid_secs = [tok for tok in requested_list if tok not in ALLOWED_RAW_SECTIONS]
    # 1件でも不正セクションがあれば拒否します
    if not requested_list or invalid_secs:
        # バリデーションエラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正な sections パラメータが指定されました: {invalid_secs or raw_sec}")
    # 展開対象セクション集合を構築します
    if "all" in requested_list:
        # 全セクションを有効化します
        active_sections = {"summary", "commands", "console", "docker", "ai", "host"}
    else:
        # 指定セクションのみ有効化します
        active_sections = set(requested_list)

    # 2. console_lines (1..1000) と command_limit (1..500) を厳格検証します
    try:
        # 整数変換を試行します
        c_lines = int(console_lines)
        # コマンド上限も整数変換します
        cmd_lim = int(command_limit)
    except (TypeError, ValueError) as exc:
        # 非整数入力を拒否します
        raise ValueError(f"[ERR-VAL-006] console_lines または command_limit は整数で指定してください: {exc}") from exc
    # 範囲外数値を拒否します
    if c_lines < 1 or c_lines > 1000:
        # 範囲外エラーを送出します
        raise ValueError(f"[ERR-VAL-006] console_lines は 1〜1000 の範囲で指定してください: {c_lines}")
    # コマンド上限の範囲を検査します
    if cmd_lim < 1 or cmd_lim > 500:
        # 範囲外エラーを送出します
        raise ValueError(f"[ERR-VAL-006] command_limit は 1〜500 の範囲で指定してください: {cmd_lim}")

    # 基準JST時刻を決定します
    current_dt = now_jst or datetime.now(JST)
    # summary要求時はクロスチェックのため全領域を収集対象にします
    need_commands = "commands" in active_sections or "summary" in active_sections or "ai" in active_sections
    # console要求判定です
    need_console = "console" in active_sections or "summary" in active_sections
    # docker要求判定です
    need_docker = "docker" in active_sections or "summary" in active_sections
    # ai要求判定です
    need_ai = "ai" in active_sections or "summary" in active_sections
    # host要求判定です
    need_host = "host" in active_sections or "summary" in active_sections

    # 先にコマンド台帳とコンソールログを読み込みます（軽量ファイル読込）
    command_data = (
        read_raw_command_audit(repo_root=repo_root, limit=cmd_lim)
        if need_commands
        else {"entries": [], "total_entries": 0}
    )
    # コンソールログを読み込みます
    console_data = (
        read_raw_console_lines(repo_root=repo_root, limit=c_lines, channel="all")
        if need_console
        else {"lines": [], "total_lines": 0, "raw_text": ""}
    )

    # ライブOS/Docker/Gitプローブは並列実行して5秒応答性を確保します
    docker_data: Dict[str, Any] = {"available": False, "containers": [], "probes": {}}
    # AI/Gitデータ初期値です
    ai_git_data: Dict[str, Any] = {"probes": {}}
    # ホストデータ初期値です
    host_data: Dict[str, Any] = {"execution_scope": "unknown", "probes": {}}

    # ThreadPoolExecutorで最大3並列プローブを実行します
    with ThreadPoolExecutor(max_workers=3) as pool:
        # Dockerプローブタスクを投入します
        fut_docker = (
            pool.submit(
                collect_docker_raw_telemetry,
                repo_root=repo_root,
                runner=runner,
                now_jst=current_dt,
            )
            if need_docker
            else None
        )
        # AI・Git・APIプローブタスクを投入します
        fut_ai = (
            pool.submit(
                collect_ai_and_git_raw_telemetry,
                repo_root=repo_root,
                state_json_path=state_json_path,
                runner=runner,
                daemon_status=daemon_status,
                github_api_telemetry=github_api_telemetry,
                command_entries=command_data.get("entries", []),
                now_jst=current_dt,
            )
            if need_ai
            else None
        )
        # ホストPCプローブタスクを投入します
        fut_host = (
            pool.submit(
                collect_host_raw_telemetry,
                repo_root=repo_root,
                runner=runner,
                os_name=os_name,
                dockerenv_exists=dockerenv_exists,
                now_jst=current_dt,
            )
            if need_host
            else None
        )
        # Dockerプローブ結果を取得します
        if fut_docker is not None:
            # 結果を受け取ります
            docker_data = fut_docker.result()
        # AI/Git結果を取得します
        if fut_ai is not None:
            # 結果を受け取ります
            ai_git_data = fut_ai.result()
        # ホスト結果を取得します
        if fut_host is not None:
            # 結果を受け取ります
            host_data = fut_host.result()

    # 7軸の真実性クロスチェックを算出します
    truth_checks = (
        build_truth_verification_checks(
            docker_data=docker_data,
            ai_git_data=ai_git_data,
            host_data=host_data,
            command_data=command_data,
            console_data=console_data,
            now_jst=current_dt,
        )
        if "summary" in active_sections
        else []
    )

    # 統合スナップショットを構築します
    snapshot: Dict[str, Any] = {
        "collected_at_jst": current_dt.isoformat(timespec="seconds"),
        "execution_scope": str(host_data.get("execution_scope") or "unknown"),
        "requested_sections": sorted(active_sections),
        "masking_applied": True,
        "truth_checks": truth_checks,
        "commands": command_data if "commands" in active_sections or "summary" in active_sections else {},
        "console": console_data if "console" in active_sections or "summary" in active_sections else {},
        "docker": docker_data if "docker" in active_sections or "summary" in active_sections else {},
        "ai_and_git": ai_git_data if "ai" in active_sections or "summary" in active_sections else {},
        "host": host_data if "host" in active_sections or "summary" in active_sections else {},
    }
    # 最終応答全体をサニタイズして返却します
    return sanitize_payload(snapshot)
