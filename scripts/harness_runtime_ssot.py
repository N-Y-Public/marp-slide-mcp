#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/harness_runtime_ssot.py

24H365D自律開発ハーネスのLinux単一ランタイムSSOTモジュール（PRG-AUT-011）です。
循環インポートを構造的に防ぐため、Python標準ライブラリのみに依存します。
"""

# 標準ライブラリのコンテキストマネージャ支援モジュールを読み込みます
from contextlib import contextmanager
# 標準ライブラリのPOSIXファイルロックモジュールを読み込みます
import fcntl
# 標準ライブラリのJSON解析・生成モジュールを読み込みます
import json
# 標準ライブラリのOS操作モジュールを読み込みます
import os
# 標準ライブラリのパス操作モジュールを読み込みます
from pathlib import Path
# 標準ライブラリのシグナル定数モジュールを読み込みます
import signal
# 標準ライブラリの外部プロセス起動モジュールを読み込みます
import subprocess
# 標準ライブラリのスレッドローカル再入管理モジュールを読み込みます
import threading
# 標準ライブラリの時刻制御モジュールを読み込みます
import time
# 標準ライブラリの型アノテーションを読み込みます
from typing import Any, Dict, Iterable, Iterator, Mapping, Optional, Set, Tuple

# 同一スレッド内での再入ネストによる自己flockデッドロックを防ぐスレッドローカル状態
_THREAD_LOCK_STATE = threading.local()

# systemdのRestartForceExitStatusと連動する再起動専用終了コードです
RESTART_EXIT_CODE: int = 42
# 単一クロスプロセス排他ロックファイルのファイル名です
STATE_LOCK_FILENAME: str = "harness_state.lock"
# デーモンハートビートファイルのファイル名です
HEARTBEAT_FILENAME: str = "daemon.heartbeat.json"
# 状態ディレクトリ外出し環境変数名です
STATE_DIR_ENV_VAR: str = "MARP_HARNESS_STATE_DIR"
# 通常工程用GitHubトークン環境変数名です
DAEMON_TOKEN_ENV_VAR: str = "GITHUB_DAEMON_TOKEN"
# オーナー公開専用GitHubトークン環境変数名です
PUBLISH_TOKEN_ENV_VAR: str = "GITHUB_PUBLISH_TOKEN"
# 旧互換GitHubトークン環境変数名（単体指定時Fail-Closed拒否用）です
LEGACY_GITHUB_TOKEN_ENV_VARS: Tuple[str, ...] = (
    # Compose旧定義変数名です
    "GITHUB_PERSONAL_ACCESS_TOKEN",
    # リポジトリ個別旧変数名です
    "GITHUB_PAT_MARP_SLIDE_MCP",
    # 汎用旧変数名です
    "GITHUB_TOKEN",
)
# 排他ロック取得の既定タイムアウト秒数です
DEFAULT_LOCK_TIMEOUT_SECONDS: float = 30.0
# プロセスグループ停止時の既定猶予秒数です
DEFAULT_KILLPG_GRACE_SECONDS: float = 15.0
# 監査ログの既定行数上限です
RAW_AUDIT_MAX_LINES: int = 500
# 監査ログの既定バイト上限（16 MiB）です
RAW_AUDIT_MAX_BYTES: int = 16 * 1024 * 1024
# コンソールログの既定行数上限です
RAW_CONSOLE_MAX_LINES: int = 1000
# コンソールログの既定バイト上限（8 MiB）です
RAW_CONSOLE_MAX_BYTES: int = 8 * 1024 * 1024
# ログ世代ローテーションの最大保持世代数です
MAX_LOG_GENERATIONS: int = 3
# ワーカー／DoDサブプロセスへ継承を許可する最小環境変数ホワイトリストです
BASE_ALLOWED_SUBPROCESS_ENV_KEYS: Set[str] = {
    # 実行ファイル探索パスです
    "PATH",
    # ホームディレクトリです
    "HOME",
    # ロケール言語設定です
    "LANG",
    # 全ロケール上書き設定です
    "LC_ALL",
    # タイムゾーン設定です
    "TZ",
    # 端末種別です
    "TERM",
    # 一時ディレクトリです
    "TMPDIR",
    # 実行ユーザー名です
    "USER",
    # ログインユーザー名です
    "LOGNAME",
    # Docker接続先ソケットです
    "DOCKER_HOST",
    # XDGランタイムディレクトリです
    "XDG_RUNTIME_DIR",
}


# @spec FN-AUT-232 INT-AUT-232 resolveHarnessStateDir
# MARP_HARNESS_STATE_DIR環境変数を検証し、状態の正本ルートディレクトリを返す関数です
def resolve_harness_state_dir(repo_root: Path, env: Optional[Mapping[str, str]] = None) -> Path:
    # 参照する環境変数マッピングを確定します
    src_env = os.environ if env is None else env
    # 環境変数から状態ディレクトリ文字列を取得します
    raw_val = src_env.get(STATE_DIR_ENV_VAR, "")
    # 未設定または空文字の場合は既定のrepo_root/docs/reportsを返します
    if not isinstance(raw_val, str) or raw_val == "":
        # 既定の相対レポート領域を実パス解決して返却します
        return (repo_root.resolve() / "docs" / "reports").resolve()
    # 制御文字NULの混入を拒否します
    if "\x00" in raw_val:
        # 入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] MARP_HARNESS_STATE_DIR に制御文字(NUL)が含まれています。")
    # 前後空白を除去して文字列を正規化します
    cleaned = raw_val.strip()
    # 空白のみ指定された場合は拒否します
    if not cleaned:
        # 入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] MARP_HARNESS_STATE_DIR が空白のみです。")
    # 相対パス指定はパストラバーサル抑止のため拒否します
    if not cleaned.startswith("/"):
        # 入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] MARP_HARNESS_STATE_DIR は絶対パスで指定してください。")
    # パスセグメントに親参照(..)が含まれる場合は拒否します
    if ".." in Path(cleaned).parts:
        # 入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] MARP_HARNESS_STATE_DIR に '..' を含めることはできません。")
    # シンボリックリンクを解決した正規実パスを取得します
    resolved = Path(cleaned).resolve()
    # 既に存在する場合はディレクトリであることを必須とします
    if resolved.exists() and not resolved.is_dir():
        # 入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] MARP_HARNESS_STATE_DIR がディレクトリではありません。")
    # 検証済みの実パスを返却します
    return resolved


# @spec FN-AUT-232 INT-AUT-232 ensureStateDir
# 状態ディレクトリを所有者専用権限(0700)で作成する補助関数です
def ensure_state_dir(state_dir: Path) -> Path:
    # 親ディレクトリを含めて作成します
    state_dir.mkdir(parents=True, exist_ok=True)
    # 既存ディレクトリ権限を最小権限へ引き締めます
    try:
        # 所有者のみ読み書き実行可能とします
        os.chmod(state_dir, 0o700)
    except OSError:
        # ファイルシステム制約でchmod不可の場合は継続します
        pass
    # 準備済みのディレクトリパスを返します
    return state_dir


# @spec FN-AUT-233 INT-AUT-233 resolveHarnessLockPath
# 単一クロスプロセス排他ロックファイルのパスを解決する関数です
def resolve_harness_lock_path(state_dir: Path) -> Path:
    # 状態ディレクトリ直下のharness_state.lockを返します
    return state_dir / STATE_LOCK_FILENAME


# @spec FN-AUT-233 INT-AUT-233 harnessFileLock
# Linux fcntl.flockを用いてクロスプロセス排他ロックを取得・解放する再入可能コンテキストマネージャです
@contextmanager
def harness_file_lock(
    state_dir: Path,
    timeout_seconds: float = DEFAULT_LOCK_TIMEOUT_SECONDS,
    poll_interval_seconds: float = 0.05,
) -> Iterator[Path]:
    # ロック対象ディレクトリが存在することを保証します
    ensure_state_dir(state_dir)
    # ロックファイルパスを正規化して確定します
    lock_path = resolve_harness_lock_path(state_dir).resolve()
    # スレッドローカル保持マップを初期化します
    held_map: Optional[Dict[str, int]] = getattr(_THREAD_LOCK_STATE, "held", None)
    # 未初期化の場合は空辞書を生成します
    if held_map is None:
        # 新規保持辞書を割り当てます
        held_map = {}
        # スレッドローカルへ格納します
        _THREAD_LOCK_STATE.held = held_map
    # パス文字列表現をキーとします
    lock_key = str(lock_path)
    # 同一スレッドで既に保持している場合は再入カウンタのみ進めて自己デッドロックを防ぎます
    if held_map.get(lock_key, 0) > 0:
        # 再入深さを1加算します
        held_map[lock_key] += 1
        try:
            # ネスト先処理を実行します
            yield lock_path
        finally:
            # 退出時に再入深さを減算します
            held_map[lock_key] -= 1
        # 外側のwithブロックで実アンロックするため復帰します
        return
    # タイムアウト上限の単調時刻を算出します
    deadline = time.monotonic() + max(0.0, float(timeout_seconds))
    # ロックファイルを追記作成モードで開きます
    fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o600)
    # ロック取得済みフラグを初期化します
    acquired = False
    try:
        # タイムアウト到達まで非ブロッキング排他ロックを試行します
        while True:
            try:
                # 排他ロックを非ブロッキングで要求します
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                # 取得成功を記録します
                acquired = True
                # スレッドローカル再入カウンタを1にセットします
                held_map[lock_key] = 1
                # ループを抜けます
                break
            except BlockingIOError:
                # 期限を超過した場合はERR-VAL-007でFail-Closed停止します
                if time.monotonic() >= deadline:
                    # タイムアウトエラーを送出します
                    raise RuntimeError(
                        f"[ERR-VAL-007] 排他ロック取得がタイムアウトしました ({timeout_seconds:.1f}s): {lock_path.name}"
                    )
                # 短時間待機して再試行します
                time.sleep(max(0.01, float(poll_interval_seconds)))
        # ロック保持中の処理へロックファイルパスを引き渡します
        yield lock_path
    finally:
        # 取得済みの場合のみアンロックと保持マップ更新を実行します
        if acquired:
            # 保持マップから対象キーを除去します
            held_map.pop(lock_key, None)
            try:
                # 排他ロックを解放します
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                # 解放時のOS例外はクローズ処理を阻害させません
                pass
        # ファイルディスクリプタを必ず閉じます
        os.close(fd)


# @spec FN-AUT-234 INT-AUT-234 buildMinimalWorkerEnv
# 最小ホワイトリスト方式でワーカー・DoDサブプロセス用の環境変数辞書を構築する関数です
def build_minimal_worker_env(
    source_env: Optional[Mapping[str, str]] = None,
    extra_allowed_keys: Optional[Iterable[str]] = None,
    explicit_overrides: Optional[Mapping[str, str]] = None,
    allow_daemon_token: bool = False,
) -> Dict[str, str]:
    # 抽出元の環境変数マッピングを確定します
    src_env = os.environ if source_env is None else source_env
    # 許可キー集合を基底ホワイトリストのコピーで初期化します
    allowed_keys: Set[str] = set(BASE_ALLOWED_SUBPROCESS_ENV_KEYS)
    # 常に遮断する秘密変数集合を決定します（公開トークンとGUIトークンは常時禁止）
    forbidden: Set[str] = (
        {PUBLISH_TOKEN_ENV_VAR, "AUTONOMOUS_GUI_TOKEN"}
        if allow_daemon_token
        else {DAEMON_TOKEN_ENV_VAR, PUBLISH_TOKEN_ENV_VAR, "AUTONOMOUS_GUI_TOKEN"}
    )
    # プロバイダ明示指定の追加許可キーがある場合のみ統合します
    if extra_allowed_keys:
        # 各追加キーを検査して許可集合へ加えます
        for key in extra_allowed_keys:
            # 文字列かつ秘密固定名以外のみ追加します
            if isinstance(key, str) and key and key not in forbidden:
                # 許可キー集合へ追加します
                allowed_keys.add(key)
    # 返却用の最小環境変数辞書を初期化します
    result: Dict[str, str] = {}
    # 許可キーに一致し、かつ存在する変数のみ抽出します
    for key in sorted(allowed_keys):
        # 抽出元にキーが存在し文字列値であればコピーします
        if key in src_env and isinstance(src_env[key], str):
            # 最小環境辞書へ格納します
            result[key] = src_env[key]
    # 実行時メタデータ等の明示上書き値がある場合のみ反映します
    if explicit_overrides:
        # 上書きペアを順次確認します
        for key, value in explicit_overrides.items():
            # 非秘密かつ文字列の場合のみ格納します
            if isinstance(key, str) and key not in forbidden and isinstance(value, str):
                # 最小環境辞書へ格納します
                result[key] = value
    # 秘密環境変数を遮断した最小辞書を返却します
    return result


# @spec FN-AUT-235 INT-AUT-235 resolveRoleGithubToken
# 役割別（daemon/publish）のGitHubトークンを厳格解決する関数です
def resolve_role_github_token(
    role: str,
    env: Optional[Mapping[str, str]] = None,
) -> str:
    # 参照する環境変数マッピングを確定します
    src_env = os.environ if env is None else env
    # 役割文字列に応じて唯一の正本環境変数名を決定します
    if role == "daemon":
        # 通常工程用トークン変数名です
        target_var = DAEMON_TOKEN_ENV_VAR
    elif role == "publish":
        # オーナー公開専用トークン変数名です
        target_var = PUBLISH_TOKEN_ENV_VAR
    else:
        # 未知の役割指定は入力検証エラーで拒否します
        raise ValueError(f"[ERR-VAL-006] 未知のトークン役割です: {role!r}")
    # 対象環境変数から値を取得して前後空白を除去します
    token = str(src_env.get(target_var, "") or "").strip()
    # 対象変数が未設定または空の場合は旧名フォールバックせずFail-Closed拒否します
    if not token:
        # 旧互換変数のみ設定されているか検知して案内文へ明記します
        legacy_hits = [k for k in LEGACY_GITHUB_TOKEN_ENV_VARS if str(src_env.get(k, "") or "").strip()]
        # 旧名検出時は移行メッセージ付きのERR-ENV-005エラーを送出します
        if legacy_hits:
            # 旧互換廃止を明示した例外を送出します
            raise RuntimeError(
                f"[ERR-ENV-005] 役割 '{role}' には {target_var} が必須です。"
                f"旧環境変数 ({', '.join(legacy_hits)}) へのフォールバックは廃止されました。"
            )
        # 未設定エラーを送出します
        raise RuntimeError(f"[ERR-ENV-005] 役割 '{role}' に必要な環境変数 {target_var} が未設定です。")
    # 検証済みのトークン文字列を返却します
    return token


# @spec FN-AUT-236 INT-AUT-236 writeDaemonHeartbeat
# デーモンのハートビートJSONを原子的書込で更新する関数です
def write_daemon_heartbeat(
    state_dir: Path,
    state: str,
    active_issue: Optional[int] = None,
    pid: Optional[int] = None,
) -> Path:
    # 状態ディレクトリの存在と権限を保証します
    ensure_state_dir(state_dir)
    # 出力先ハートビートファイルパスを確定します
    hb_path = state_dir / HEARTBEAT_FILENAME
    # 一時ファイルパスを同一ディレクトリ内へ生成します
    tmp_path = state_dir / f".tmp_heartbeat_{os.getpid()}.json"
    # 書き込むハートビートペイロードを構築します
    payload: Dict[str, Any] = {
        # 稼働中デーモンPIDです
        "pid": int(os.getpid() if pid is None else pid),
        # 鮮度検査用のUNIXエポック秒です
        "updated_at_epoch": int(time.time()),
        # 現在状態です
        "state": str(state),
        # 処理中のIssue番号（待機中はNone）です
        "active_issue": int(active_issue) if active_issue is not None else None,
    }
    # UTF-8 JSONを一時ファイルへ書き出してfsync後に原子的置換します
    try:
        # 一時ファイルを新規作成して書き込みます
        with open(tmp_path, "w", encoding="utf-8") as fh:
            # 整形済みJSONを出力します
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            # バッファをフラッシュします
            fh.flush()
            # ディスクへ同期します
            os.fsync(fh.fileno())
        # 一時ファイルを本番パスへ原子的に置換します
        os.replace(tmp_path, hb_path)
    finally:
        # 異常終了時に残存した一時ファイルを清掃します
        if tmp_path.exists():
            try:
                # 一時ファイルを削除します
                tmp_path.unlink()
            except OSError:
                # 削除失敗時は握りつぶして元例外を優先します
                pass
    # 更新したハートビートパスを返却します
    return hb_path


# @spec FN-AUT-237 INT-AUT-237 terminateProcessGroup
# start_new_session=True起動の子プロセスグループをSIGTERM→猶予→SIGKILLで安全停止する関数です
def terminate_process_group(
    proc: subprocess.Popen,
    grace_seconds: float = DEFAULT_KILLPG_GRACE_SECONDS,
) -> int:
    # 既に終了済みの場合は現在の終了コードを返します
    if proc.poll() is not None:
        # 終了コードを返却します
        return int(proc.returncode)
    # 子プロセスのプロセスグループIDを取得します
    try:
        # 対象PIDのプロセスグループIDを取得します
        pgid = os.getpgid(proc.pid)
    except ProcessLookupError:
        # 既に消滅済みなら終了コードを確定して返却します
        return int(proc.wait(timeout=1))
    # まずプロセスグループ全体へSIGTERMを送信します
    try:
        # 穏やかな停止要求を送ります
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        # 送信直前に終了していた場合は戻り値を確定します
        return int(proc.wait(timeout=1))
    # 猶予時間まで子プロセスの終了を待機します
    deadline = time.monotonic() + max(0.1, float(grace_seconds))
    # 定期的に終了確認します
    while time.monotonic() < deadline:
        # 終了していればループを抜けます
        if proc.poll() is not None:
            # 終了コードを返却します
            return int(proc.returncode)
        # 短い間隔で再確認します
        time.sleep(0.1)
    # 猶予経過後も生存している場合はプロセスグループ全体へSIGKILLを送信します
    try:
        # 強制停止シグナルを送ります
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        # 既に消滅していれば問題ありません
        pass
    # 最終終了コードを回収して返却します
    return int(proc.wait(timeout=5))


# @spec FN-AUT-238 INT-AUT-238 rotateLogFiles
# 対象ログファイルの世代ローテーション（.1〜.max_generations）を実行する補助関数です
def _rotate_log_files(log_path: Path, max_generations: int = MAX_LOG_GENERATIONS) -> None:
    # 上限世代から降順にシフトして古い世代を押し出します
    for gen in range(int(max_generations), 0, -1):
        # 移動元ファイルパスを決定します
        src = log_path if gen == 1 else log_path.with_name(f"{log_path.name}.{gen - 1}")
        # 移動先世代ファイルパスを決定します
        dst = log_path.with_name(f"{log_path.name}.{gen}")
        # 移動元が存在する場合のみ上書き移動します
        if src.exists():
            # 最終世代超過分は自動上書きされます
            os.replace(src, dst)


# @spec FN-AUT-238 INT-AUT-238 appendRotatingLogLine
# 排他ロック保護下でログへ1行追記し、バイト・行数上限超過時に世代ローテーションを行う関数です
def append_rotating_log_line(
    state_dir: Path,
    log_path: Path,
    line: str,
    max_lines: int = RAW_CONSOLE_MAX_LINES,
    max_bytes: int = RAW_CONSOLE_MAX_BYTES,
    max_generations: int = MAX_LOG_GENERATIONS,
    timeout_seconds: float = DEFAULT_LOCK_TIMEOUT_SECONDS,
) -> None:
    # 追記文字列の末尾改行を1つに正規化します
    normalized = line if line.endswith("\n") else f"{line}\n"
    # UTF-8バイト列へ変換して増加バイト数を把握します
    encoded = normalized.encode("utf-8")
    # クロスプロセス排他ロック保護下で検査・ローテーション・追記を実行します
    with harness_file_lock(state_dir, timeout_seconds=timeout_seconds):
        # 親ディレクトリの存在を保証します
        log_path.parent.mkdir(parents=True, exist_ok=True)
        # ローテーション要否フラグを初期化します
        needs_rotate = False
        # 既存ファイルが存在する場合のみ現在のサイズと行数を検査します
        if log_path.exists():
            # 現在のバイトサイズを取得します
            current_bytes = log_path.stat().st_size
            # 追記後にバイト上限を超えるか判定します
            if current_bytes + len(encoded) > int(max_bytes):
                # ローテーション対象とします
                needs_rotate = True
            else:
                # 行数を走査して上限到達を判定します
                with open(log_path, "rb") as rf:
                    # 改行数を集計します
                    line_count = sum(1 for _ in rf)
                # 既に行数上限以上に達している場合はローテーションします
                if line_count >= int(max_lines):
                    # ローテーション対象とします
                    needs_rotate = True
        # 上限超過時は最大世代数までローテーションします
        if needs_rotate:
            # 既存ログを.1以降へ退避します
            _rotate_log_files(log_path, max_generations=max_generations)
        # 追記モードで安全に1行のみ書き込みます
        with open(log_path, "ab") as af:
            # バイト列を追記します
            af.write(encoded)
            # バッファをフラッシュします
            af.flush()


# @spec FN-AUT-239 INT-AUT-239 requestSystemdDaemonStart
# GUIから停止中デーモンをCLI同一手順（systemctl start marp-daemon固定引数）で起動する関数です
def request_systemd_daemon_start(
    service_name: str = "marp-daemon",
    runner: Optional[Any] = None,
) -> Tuple[int, str]:
    # 許可サービス名はmarp-daemonのみに厳格固定します
    if service_name != "marp-daemon":
        # 不正なサービス名指定は入力検証エラーで拒否します
        raise ValueError(f"[ERR-VAL-006] 未許可のsystemdサービス名です: {service_name!r}")
    # 実行ユーザーIDがrootか否かで固定コマンド配列を構築します
    if os.geteuid() == 0:
        # root時は直接systemctlを呼び出します
        cmd = ["systemctl", "start", "marp-daemon"]
    else:
        # 非root時は最小権限sudoers前提の非対話sudo -nで固定呼出します
        cmd = ["sudo", "-n", "systemctl", "start", "marp-daemon"]
    # 実行関数は既定でsubprocess.runを使用します
    exec_fn = subprocess.run if runner is None else runner
    # shell=False固定でサービス起動コマンドを実行します
    completed = exec_fn(
        # 固定引数配列です
        cmd,
        # シェル展開を完全に禁止します
        shell=False,
        # 標準出力・標準エラーを捕捉します
        capture_output=True,
        # UTF-8文字列として扱います
        text=True,
        # 無応答防止のためタイムアウトを設定します
        timeout=30,
        # 非ゼロ終了は呼び出し元で扱うためFalseとします
        check=False,
    )
    # 返却メッセージを標準出力・標準エラーから結合します
    message = ((completed.stdout or "") + (completed.stderr or "")).strip()
    # 終了コードとメッセージを返却します
    return int(completed.returncode), message
