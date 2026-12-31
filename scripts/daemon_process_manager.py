#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-007
"""24H365D自律開発デーモンのGUI制御用プロセスライフサイクル管理モジュール (PRG-AUT-007)。

機能概要:
  1. FN-AUT-087 validateDaemonStartParams: ホワイトリスト方式による起動パラメータ検証とコマンドインジェクション防御
  2. FN-AUT-088 buildDaemonPreflightReport: 実行環境モード・CLI検出・Docker DoD・アカウント検証・安全上限のプリフライト診断
  3. FN-AUT-089 getDaemonRuntimeStatus: PID排他ロックとプロセス生存確認に基づく稼働状態・マスク済みログ取得
  4. FN-AUT-090 startManagedDaemon: 二重起動排他防止および shell=False サブプロセス起動・ログ収集スレッド開始
  5. FN-AUT-091 stopManagedDaemon: 停止シグナル・OSグレースフル停止および15秒タイムアウト超過後の確認付き強制終了
  6. FN-AUT-092 appendDaemonLogLine: ホストパス・トークンをマスクした最大200行リングバッファへのログ記録
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# 最大200行のリングバッファ管理用dequeをインポートします
from collections import deque
# 日時およびタイムゾーン計算用モジュールをインポートします
from datetime import datetime, timedelta, timezone
# JSON入出力モジュールをインポートします
import json
# OS環境変数・シグナル・プロセス制御モジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# 実行バイナリ検索用モジュールをインポートします
import shutil
# OSシグナル定数モジュールをインポートします
import signal
# サブプロセス起動モジュールをインポートします
import subprocess
# システムパス・インタプリタ解決モジュールをインポートします
import sys
# スレッド排他制御・バックグラウンドログ読取モジュールをインポートします
import threading
# 待機処理用タイムモジュールをインポートします
import time
# ファイルパス操作用Pathクラスをインポートします
from pathlib import Path
# 型ヒント定義用のコレクション型をインポートします
from typing import Any, Callable, Deque, Dict, List, Optional

# 同一スクリプトディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(Path(__file__).resolve().parent))

# 既存デーモンの設定読込・CLI検出・モデル検証・トークン解決関数をインポートします
from autonomous_daemon import (  # noqa: E402
    MAX_TOTAL_CONCURRENT_ISSUES,
    STANDARD_WORKFLOW_STAGES,
    _resolve_github_token,
    get_default_agent_providers,
    get_provider_model_catalog,
    is_running_in_container,
    load_autonomous_config,
    resolve_agent_cli_executable,
    resolve_stage_agent_config,
    validate_branch_strategy_and_concurrency,
    validate_provider_model_and_thinking,
    validate_repositories_concurrency_policy,
)
# 責務分離型SSOT設定解決ヘルパーをインポートします
from autonomous_config_ssot import (  # noqa: E402
    DEFAULT_REPO_ID,
    resolve_active_repository_config,
)
# 既存環境監視・サニタイズ・原子的JSON書込・設定パス安全解決関数・PIDロックSSOT関数をインポートします
from sandbox_monitor import (  # noqa: E402
    # 原子的JSON保存関数です
    _atomic_write_json,
    # デーモンPID排他ロック獲得関数です
    acquire_daemon_pid_lock,
    # 実行環境区分判定関数です
    classify_execution_environment,
    # Windows/POSIX両対応の共通PID生存確認関数です
    is_pid_alive,
    # 機密情報マスク関数です
    mask_sensitive_text,
    # デーモンPIDロック検証読込関数です
    read_daemon_pid_lock,
    # 所有者検証付きデーモンPIDロック解放関数です
    release_daemon_pid_lock,
    # 共通設定パス安全解決関数です
    resolve_configured_repo_path,
    # デーモンPIDロックパス解決関数です
    resolve_daemon_pid_lock_path,
    # レスポンスサニタイズ関数です
    sanitize_payload,
)
# 生データコマンド監査・コンソールログ追記関数をインポートします
from raw_telemetry_collector import (  # noqa: E402
    append_raw_command_audit,
    append_raw_console_line,
)

# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
JST = timezone(timedelta(hours=9))

# 許可されるGitHubリポジトリ識別子（owner/repo）の正規表現です
REPO_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

# 文字列パラメータ内の危険なシェルメタ文字およびパストラバーサルを検出する正規表現です
UNSAFE_SHELL_RE = re.compile(r"[;|&$`<>\r\n]|\.\.")


# GUI管理下のデーモンプロセス状態とログリングバッファを保持する内部管理クラスです
class _DaemonProcessRegistry:
    # インスタンス初期化メソッドです
    def __init__(self) -> None:
        # スレッド間の競合を防ぐミューテックスロックを生成します
        self.lock = threading.RLock()
        # 現在管理中のサブプロセスハンドルを保持します
        self.process: Optional[Any] = None
        # 管理プロセス起動時のリポジトリルートを保持します
        self.repo_root: Optional[Path] = None
        # 起動時の検証済みオプション辞書を保持します
        self.options: Dict[str, Any] = {}
        # 起動時の実行環境モード文字列を保持します
        self.execution_mode: str = "host-hybrid"
        # 起動日時（JST ISO8601）文字列を保持します
        self.started_at_jst: str = ""
        # グレースフル停止要求を送信した単調時計時刻を保持します
        self.stop_requested_monotonic: Optional[float] = None
        # グレースフル停止要求を送信したJST ISO8601時刻を保持します
        self.stop_requested_at_jst: str = ""
        # 最大200行を保持するマスク済みログリングバッファです
        self.log_buffer: Deque[str] = deque(maxlen=200)

    # 状態ファイルの親ディレクトリにあるPIDロックファイルパスを共通SSOT関数へ委譲して解決するメソッドです
    def pid_lock_path(self, repo_root: Path, state_json_path: Optional[Path] = None) -> Path:
        # sandbox_monitor側のSSOT解決関数へ委譲してCLI/GUI間のパス定義を統一します
        return resolve_daemon_pid_lock_path(repo_root=repo_root, state_json_path=state_json_path)

    # 停止シグナルファイルパスを解決するメソッドです
    def stop_signal_path(self, repo_root: Path, state_json_path: Optional[Path] = None) -> Path:
        # PIDロックファイルと同じディレクトリに停止シグナルファイルを配置します
        return self.pid_lock_path(repo_root, state_json_path).parent / "daemon.stop.signal"

    # 指定PIDのOSプロセスが生存しているか判定するメソッドです
    def is_pid_alive(self, pid: int) -> bool:
        # 共通下層モジュールのWindows/POSIX両対応生存確認関数へ委譲します
        return is_pid_alive(pid)

    # PIDロックファイルを共通SSOT関数へ委譲して安全に読み込むメソッドです
    def read_pid_lock(self, lock_path: Path) -> Optional[Dict[str, Any]]:
        # sandbox_monitor側の厳密検証付き読込関数（bool・非正整数PID除外）へ委譲します
        return read_daemon_pid_lock(lock_path)

    # 古くなったPIDロックと停止シグナルファイルを共通SSOT解放関数へ委譲して掃除するメソッドです
    def cleanup_stale_files(self, lock_path: Path, sig_path: Path) -> None:
        # stale残骸回収用途として所有者PID無指定でロックおよびシグナルファイルを解放します
        release_daemon_pid_lock(lock_path, owner_pid=None, stop_signal_path=sig_path)


# モジュール全体で共有するプロセス管理レジストリインスタンスです
_REGISTRY = _DaemonProcessRegistry()


# @spec FN-AUT-087 INT-AUT-087 validateDaemonStartParams
# デーモン起動リクエストの入力パラメータをホワイトリスト検証する関数です
def validate_daemon_start_params(
    repo_root: Path,
    raw_params: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    # 入力辞書がNoneの場合は空辞書として扱います
    params = {} if raw_params is None else raw_params
    # 辞書型以外の入力は入力検証エラー（ERR-VAL-006）で拒否します
    if not isinstance(params, dict):
        # 構造違反を送出します
        raise ValueError("[ERR-VAL-006] デーモン起動パラメータはJSONオブジェクトで指定してください。")

    # 許可されるトップレベルキーのホワイトリスト集合を定義します（HC-72-02 案B-1: 起動時のAI上書き受付は廃止します）
    allowed_keys = {
        "poll_interval_seconds",
        "max_concurrent_issues",
        "simulate_workers",
        "fetch_github",
        "github_repo",
    }
    # 未知のキー（廃止された agent_provider / model_name / thinking_level 含む）が含まれている場合は拒否します
    unknown_keys = sorted(set(params.keys()) - allowed_keys)
    # 未許可キーが1件でも存在する場合はエラーを送出します
    if unknown_keys:
        # 未許可キー拒否を送出します
        raise ValueError(f"[ERR-VAL-006] 許可されていない起動パラメータが含まれています: {', '.join(unknown_keys)}")

    # 設定ファイルを読み込んで正本設定値と既定値を取得します
    cfg = load_autonomous_config(repo_root)
    # デーモン設定セクションを取得します
    daemon_cfg = cfg.get("daemon", {})
    # 登録済みCLIエージェントプロバイダ集合を取得します（フォールバックは正本組み込みプロバイダから単一導出）
    providers_map = daemon_cfg.get("agent_providers", {})
    # 登録済みプロバイダ名集合を構築します
    valid_providers = (
        set(providers_map.keys())
        if isinstance(providers_map, dict) and providers_map
        else set(get_default_agent_providers().keys())
    )

    # ポーリング間隔秒数を取得して範囲検査（5〜3600秒）を行います
    raw_poll = params.get("poll_interval_seconds", daemon_cfg.get("poll_interval_seconds", 30))
    # 真偽値はintサブクラスのため明示的に除外します
    if isinstance(raw_poll, bool):
        # 型違反エラーを送出します
        raise ValueError("[ERR-VAL-006] poll_interval_seconds は数値で指定してください。")
    # 浮動小数または整数へ変換します
    try:
        # 数値へパースします
        poll_sec = float(raw_poll)
    except (TypeError, ValueError):
        # 変換失敗時は入力検証エラーを送出します
        raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 の数値で指定してください。")
    # 許容範囲（5〜3600秒）を検証します
    if poll_sec < 5.0 or poll_sec > 3600.0:
        # 範囲外エラーを送出します
        raise ValueError("[ERR-VAL-006] poll_interval_seconds は 5〜3600 秒の範囲で指定してください。")

    # 正本リポジトリ設定をSSOT解決規則で取得します
    req_repo_hint = params.get("github_repo") if isinstance(params.get("github_repo"), str) else None
    # 対象リポジトリエントリを特定します
    active_repo_entry = resolve_active_repository_config(cfg, repo_id=req_repo_hint)
    # ブランチ戦略と最大並行Issue数の整合性（厳密整数 1〜10・local_stacked時1固定）を共通検証関数で検査します
    raw_strategy = daemon_cfg.get("branch_strategy", "local_stacked")
    # 最大並行Issue数を取得して型・範囲・戦略整合性を検証します（未指定時はrepositories[]正本）
    raw_conc = params.get("max_concurrent_issues", active_repo_entry.get("max_concurrent_issues", 1))
    # ブランチ戦略と単一リポジトリ並行上限の整合性を検証します
    resolved_strategy = validate_branch_strategy_and_concurrency(
        branch_strategy=raw_strategy,
        max_concurrent_issues=raw_conc,
    )
    # 検証済み並行上限を整数へ確定します
    max_conc = int(raw_conc)
    # 念のため全体上限定数でも上下限を防御的に確認します
    if max_conc < 1 or max_conc > MAX_TOTAL_CONCURRENT_ISSUES:
        # 範囲外エラーを送出します
        raise ValueError(f"[ERR-VAL-006] max_concurrent_issues は 1〜{MAX_TOTAL_CONCURRENT_ISSUES} の範囲で指定してください。")

    # シミュレーションモードおよびGitHub自動監視フラグを取得します
    raw_sim = params.get("simulate_workers", False)
    # GitHub監視フラグを取得します
    raw_fetch = params.get("fetch_github", True)
    # 真偽値型であることを検証します
    if not isinstance(raw_sim, bool) or not isinstance(raw_fetch, bool):
        # 型違反エラーを送出します
        raise ValueError("[ERR-VAL-006] simulate_workers および fetch_github は真偽値で指定してください。")

    # 任意のリポジトリ指定がある場合は owner/repo 書式とメタ文字非混入を検証します
    raw_repo = params.get("github_repo", active_repo_entry.get("repo_id", DEFAULT_REPO_ID))
    # 文字列型であることを確認します
    if not isinstance(raw_repo, str):
        # 型違反エラーを送出します
        raise ValueError("[ERR-VAL-006] github_repo は文字列で指定してください。")
    # 空白除去後のリポジトリIDを取得します
    github_repo = raw_repo.strip()
    # owner/repo 書式とシェルメタ文字非混入を検証します
    if UNSAFE_SHELL_RE.search(github_repo) or not REPO_ID_RE.match(github_repo):
        # リポジトリ書式違反エラーを送出します
        raise ValueError(f"[ERR-VAL-006] github_repo の形式が不正です: {mask_sensitive_text(github_repo)}")

    # 設定内に repositories 配列が存在する場合は全有効リポジトリ単位制約と合算上限（1〜10）も検証します
    raw_repos = cfg.get("repositories")
    # 1件以上のリポジトリ配列が定義されている場合のみ全リポジトリ横断検証を実行します
    if isinstance(raw_repos, list) and raw_repos:
        # 既存エントリの浅いコピー配列を構築します
        effective_repos: List[Dict[str, Any]] = [dict(entry) for entry in raw_repos if isinstance(entry, dict)]
        # 配列内に有効な辞書が存在する場合に整合性を検査します
        if effective_repos:
            # 後方互換API経由で max_concurrent_issues が明示上書きされた場合は対象リポジトリへ仮反映して検証します
            if "max_concurrent_issues" in params:
                # 対象リポジトリ一致フラグを初期化します
                matched = False
                # 対象 github_repo に一致するエントリの並行上限を更新します
                for entry in effective_repos:
                    # repo_id が一致したエントリを更新します
                    if str(entry.get("repo_id", "")).strip() == github_repo:
                        # 明示指定された並行上限値を設定します
                        entry["max_concurrent_issues"] = max_conc
                        # 一致済みフラグを立てます
                        matched = True
                # 一致するエントリがない場合は先頭リポジトリへ仮反映します
                if not matched:
                    # 先頭エントリの並行上限値を更新します
                    effective_repos[0]["max_concurrent_issues"] = max_conc
            # 全有効リポジトリの local_stacked 制約と合算上限（<= 10）を検証します
            validate_repositories_concurrency_policy(
                branch_strategy=resolved_strategy,
                repositories=effective_repos,
            )

    # 正本設定ファイルから表示・参照用のプロバイダ・モデル・思考レベル・stage_agents情報を解決します
    ref_repo_entry: Optional[Dict[str, Any]] = None
    # リポジトリ一覧が登録されている場合に対象リポジトリを探索します
    if isinstance(raw_repos, list) and raw_repos:
        # repo_id が github_repo と一致するリポジトリを優先取得します
        ref_repo_entry = next(
            (r for r in raw_repos if isinstance(r, dict) and str(r.get("repo_id", "")).strip() == github_repo),
            None,
        )
        # 一致しない場合は先頭の有効リポジトリ（無ければ先頭辞書）を参照します
        if ref_repo_entry is None:
            # 先頭の有効リポジトリを取得します
            ref_repo_entry = next(
                (r for r in raw_repos if isinstance(r, dict) and bool(r.get("enabled", True))),
                next((r for r in raw_repos if isinstance(r, dict)), None),
            )

    # 正本参照用のプロバイダ名をrepositories[]正本から決定します
    raw_ref_provider = (ref_repo_entry.get("active_agent_provider") if ref_repo_entry else None) or "antigravity"
    # 参照プロバイダ文字列を正規化します
    provider = str(raw_ref_provider).strip() or "antigravity"
    # カタログ未登録値の場合は安全な既定値へフォールバックします
    if UNSAFE_SHELL_RE.search(provider) or provider not in valid_providers:
        # 既定プロバイダへフォールバックします
        provider = "antigravity"

    # 正本設定のモデル名と思考レベルをrepositories[]正本から取得します
    raw_ref_model = ref_repo_entry.get("model_name", "") if ref_repo_entry is not None else ""
    # 正本設定の思考レベルをrepositories[]正本から取得します
    raw_ref_thinking = ref_repo_entry.get("thinking_level", "default") if ref_repo_entry is not None else "default"
    # レガシー文字列互換を保ちつつ参照用モデル・思考レベルを正規化します
    try:
        # カタログ検証を通して正規化します
        validated_model, validated_thinking = validate_provider_model_and_thinking(
            repo_root=repo_root,
            agent_provider=provider,
            model_name=raw_ref_model if isinstance(raw_ref_model, str) else None,
            thinking_level=raw_ref_thinking if isinstance(raw_ref_thinking, str) else None,
        )
    except ValueError:
        # 不整合文字列時は安全に既定表示へフォールバックします
        validated_model = ""
        # 思考レベルも既定へ戻します
        validated_thinking = "default"

    # 対象リポジトリの stage_agents 有効状況を集計します
    raw_stage_map = (
        ref_repo_entry.get("stage_agents")
        if (ref_repo_entry is not None and isinstance(ref_repo_entry.get("stage_agents"), dict))
        else {}
    )
    # 設定済み工程数カウンタを初期化します
    stage_agents_count = 0
    # 設定工程で使用されるユニークプロバイダ順序リストを初期化します
    stage_providers: List[str] = []
    # 標準9工程を走査して有効な設定を集計します
    for st_key in STANDARD_WORKFLOW_STAGES:
        # 工程設定が存在しプロバイダが非空の場合のみ集計します
        st_cfg = raw_stage_map.get(st_key)
        # 辞書かつプロバイダ名非空か判定します
        if isinstance(st_cfg, dict) and str(st_cfg.get("agent_provider", "")).strip():
            # 有効工程数を加算します
            stage_agents_count += 1
            # プロバイダ識別子を取得します
            st_prov = str(st_cfg.get("agent_provider", "")).strip()
            # 重複なく使用プロバイダ一覧へ追加します
            if st_prov not in stage_providers:
                # 一覧へ追加します
                stage_providers.append(st_prov)

    # ホワイトリスト検証通過済みの正規化オプション辞書を返却します
    return {
        "agent_provider": provider,
        "model_name": validated_model,
        "thinking_level": validated_thinking,
        "override_mode": "ssot_config",
        "stage_agents_enabled": stage_agents_count > 0,
        "stage_agents_count": stage_agents_count,
        "stage_providers": stage_providers,
        "poll_interval_seconds": int(poll_sec) if poll_sec.is_integer() else round(poll_sec, 1),
        "max_concurrent_issues": max_conc,
        "simulate_workers": raw_sim,
        "fetch_github": raw_fetch,
        "github_repo": github_repo,
        "branch_strategy": resolved_strategy,
    }


# @spec FN-AUT-088 INT-AUT-088 buildDaemonPreflightReport
# デーモン起動前の実行環境・CLI検出・安全上限プリフライト診断を構築する関数です
def build_daemon_preflight_report(
    repo_root: Path,
    agent_provider: Optional[str] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
) -> Dict[str, Any]:
    # 設定ファイルを読み込みます
    cfg = load_autonomous_config(repo_root)
    # デーモン設定セクションを取得します
    daemon_cfg = cfg.get("daemon", {})
    # アカウント検証ゲート設定を取得します
    id_gate = cfg.get("identity_gate", {"expected_github_login": "N-Y-Public", "expected_github_id": 330902043})
    # 現在の実行環境区分（local / local-vm / cloud）を判定します
    env_tier = classify_execution_environment()
    # ハイブリッド実行モード名（ASM-006 案1）を決定します
    if env_tier == "cloud":
        # クラウド環境モードを設定します
        exec_mode = "cloud"
    elif env_tier == "local-vm" or is_running_in_container():
        # Dockerコンテナ隔離環境モードを設定します
        exec_mode = "docker-isolated"
    else:
        # ホストGUIコントロールプレーン＋Docker DoDブリッジモードを設定します
        exec_mode = "host-hybrid"

    # GitHubトークンの設定有無（真偽値のみ、秘密値は返却禁止）を確認します
    github_token_configured = bool(_resolve_github_token(repo_root))
    # Docker DoDブリッジの利用可否を確認します
    docker_finder = which_fn or shutil.which
    # コンテナ内実行中またはホスト上にdockerコマンドが存在すれば利用可能とします
    docker_dod_available = is_running_in_container() or bool(docker_finder("docker"))

    # 対象リポジトリ設定をSSOT解決規則で取得します
    preflight_repo_cfg = resolve_active_repository_config(cfg)
    # 既定プロバイダおよび対象リポジトリIDをrepositories[]正本から取得します
    default_provider = str(preflight_repo_cfg.get("active_agent_provider", "antigravity") or "antigravity").strip() or "antigravity"
    # 対象リポジトリIDを取得します
    target_repo_id = str(preflight_repo_cfg.get("repo_id", DEFAULT_REPO_ID) or DEFAULT_REPO_ID).strip()

    # 単一プロバイダプレビュー指定時と標準評価時（9工程実使用プロバイダ集合統合判定）を分岐します
    if agent_provider is not None and str(agent_provider).strip():
        # 指定された単一プロバイダ名を取得します
        target_provider = str(agent_provider).strip()
        # CLIバイナリの存在を検査します
        cli_info = resolve_agent_cli_executable(repo_root=repo_root, agent_provider=target_provider, which_fn=which_fn)
        # 利用可否フラグを取得します
        cli_available = bool(cli_info.get("available", False))
        # 単一プレビュー時の内訳リストを構築します
        stage_preflight_list: List[Dict[str, Any]] = [
            {
                "provider": str(cli_info.get("provider", target_provider)),
                "display_name": str(cli_info.get("display_name", target_provider)),
                "available": cli_available,
                "execution_mode": str(cli_info.get("execution_mode", "cli") or "cli"),
                "stages": [],
                "message": str(cli_info.get("message", "")),
            }
        ]
        # 表示用プロバイダ名を設定します
        reported_provider = str(cli_info.get("provider", target_provider))
        # 表示用プロバイダラベルを設定します
        reported_display_name = str(cli_info.get("display_name", target_provider))
        # 案内文言を構築します
        if cli_available:
            # バイナリ検出のみでは認証状態やプラン可否を保証できない旨を案内へ付加します
            cli_guidance = (
                f"CLI ({reported_provider}) を検出しました。本番自律開発またはシミュレーション実行が可能です。"
                "（※バイナリ検出だけでは認証状態やプランによるモデル利用可否を保証できないため、対話起動の `/model` 等で別途確認してください）"
            )
        elif exec_mode in ("docker-isolated", "cloud"):
            # Docker/クラウド環境でホスト専用CLIが不在の場合の案内を構築します
            cli_guidance = (
                f"現在の実行環境 ({exec_mode}) 内に '{reported_provider}' CLIバイナリが存在しません。"
                "シミュレーション試験モード（simulate_workers=true）を有効にして動作確認するか、"
                "ホストデスクトップランチャー経由で起動してください。"
            )
        else:
            # ホスト環境でCLI未導入の場合の導入案内を設定します
            cli_guidance = str(cli_info.get("message", "CLIバイナリが見つかりません。シミュレーションモードで動作確認できます。"))
    else:
        # HC-72-03 案B: 標準9工程で実際に使用されるユニークなプロバイダ集合を抽出します
        provider_stages_map: Dict[str, List[str]] = {}
        # 工程上書き有無フラグを初期化します
        has_stage_override = False
        # 全9工程を走査して実使用プロバイダを集計します
        for stage_key in STANDARD_WORKFLOW_STAGES:
            # 工程別プロバイダの解決を試みます
            try:
                # stage_agents 設定を解決します
                st_resolved = resolve_stage_agent_config(
                    repo_root=repo_root,
                    stage_key=stage_key,
                    repo_id=target_repo_id,
                )
                # 解決されたプロバイダ名を取得します
                st_prov = str(st_resolved.get("agent_provider") or default_provider).strip() or default_provider
                # 個別上書きが使われているか記録します
                if st_resolved.get("source") == "stage_override":
                    # 上書き有効フラグを立てます
                    has_stage_override = True
            except ValueError:
                # 設定不備時は既定プロバイダへ安全フォールバックします
                st_prov = default_provider
            # プロバイダ別担当工程リストへ追記します
            provider_stages_map.setdefault(st_prov, []).append(stage_key)
        # 万一空の場合は既定プロバイダのみを設定します
        if not provider_stages_map:
            # 既定プロバイダを登録します
            provider_stages_map[default_provider] = list(STANDARD_WORKFLOW_STAGES)

        # 各ユニークプロバイダについてCLI/HTTP検出を実行します
        stage_preflight_list = []
        # 未検出プロバイダ名と担当工程説明リストを初期化します
        missing_entries: List[str] = []
        # 検出済みプロバイダ名リストを初期化します
        used_providers = list(provider_stages_map.keys())
        # 全実使用プロバイダを検査します
        for used_prov, assigned_stages in provider_stages_map.items():
            # 実行バイナリまたはHTTPエンドポイントを検査します
            p_info = resolve_agent_cli_executable(repo_root=repo_root, agent_provider=used_prov, which_fn=which_fn)
            # 利用可否を取得します
            p_avail = bool(p_info.get("available", False))
            # 内訳レコードを追加します
            stage_preflight_list.append(
                {
                    "provider": str(p_info.get("provider", used_prov)),
                    "display_name": str(p_info.get("display_name", used_prov)),
                    "available": p_avail,
                    "execution_mode": str(p_info.get("execution_mode", "cli") or "cli"),
                    "stages": list(assigned_stages),
                    "message": str(p_info.get("message", "")),
                }
            )
            # 未検出の場合は不足案内用リストへ追加します
            if not p_avail:
                # プロバイダ名と担当工程を明記します
                missing_entries.append(f"{used_prov} ({', '.join(assigned_stages)})")

        # 全実使用プロバイダが利用可能な場合のみ True とします
        cli_available = len(missing_entries) == 0
        # 単一プロバイダ時とハイブリッド時で表示プロバイダ情報を調整します
        if len(used_providers) == 1 and not has_stage_override:
            # 単一既定プロバイダ時の互換表示を設定します
            reported_provider = used_providers[0]
            # 表示名を設定します
            reported_display_name = str(stage_preflight_list[0]["display_name"])
            # 案内文言を構築します
            if cli_available:
                # バイナリ検出のみでは認証状態やプラン可否を保証できない旨を案内へ付加します
                cli_guidance = (
                    f"CLI ({reported_provider}) を検出しました。本番自律開発またはシミュレーション実行が可能です。"
                    "（※バイナリ検出だけでは認証状態やプランによるモデル利用可否を保証できないため、対話起動の `/model` 等で別途確認してください）"
                )
            elif exec_mode in ("docker-isolated", "cloud"):
                # コンテナ・クラウド環境向け未検出案内を設定します
                cli_guidance = (
                    f"現在の実行環境 ({exec_mode}) 内に '{reported_provider}' CLIバイナリが存在しません。"
                    "シミュレーション試験モード（simulate_workers=true）を有効にして動作確認するか、"
                    "ホストデスクトップランチャー経由で起動してください。"
                )
            else:
                # ホスト環境向け導入案内を設定します
                cli_guidance = str(stage_preflight_list[0].get("message") or "CLIバイナリが見つかりません。シミュレーションモードで動作確認できます。")
        else:
            # ハイブリッド設定時の代表プロバイダと案内を設定します
            reported_provider = used_providers[0] if len(used_providers) == 1 else "hybrid"
            # 表示ラベルを設定します
            reported_display_name = f"9工程ハイブリッド ({', '.join(used_providers)})"
            # 全利用可能か不足ありかで案内を切り替えます
            if cli_available:
                # 全使用プロバイダ検出済み案内へ認証・プラン確認注意を付加します
                cli_guidance = (
                    f"9工程ハイブリッド設定の全実使用プロバイダ ({', '.join(used_providers)}) を確認しました。本番自律開発またはシミュレーション実行が可能です。"
                    "（※バイナリ検出だけでは認証状態やプランによるモデル利用可否を保証できないため、対話起動の `/model` 等で別途確認してください）"
                )
            else:
                # 未検出プロバイダと該当工程を明記した案内を設定します
                cli_guidance = (
                    f"現在の実行環境 ({exec_mode}) で次の実使用プロバイダが未検出または未準備です: {', '.join(missing_entries)}。"
                    "シミュレーション試験モード（simulate_workers=true）で動作確認するか、対象CLI/エンドポイントを準備してください。"
                )

    # サニタイズ済みプリフライト診断辞書を返却します
    return sanitize_payload(
        {
            "execution_mode": exec_mode,
            "env_tier": env_tier,
            "agent_provider": reported_provider,
            "provider_display_name": reported_display_name,
            "cli_available": cli_available,
            "cli_guidance": cli_guidance,
            "simulate_recommended": not cli_available,
            "stage_agents_preflight": stage_preflight_list,
            "docker_dod_available": docker_dod_available,
            "github_token_configured": github_token_configured,
            "github_repo": target_repo_id,
            "identity_gate": {
                "expected_github_login": str(id_gate.get("expected_github_login", "N-Y-Public")),
                "expected_github_id": int(id_gate.get("expected_github_id", 330902043)),
            },
            "provider_catalog": get_provider_model_catalog(repo_root),
            "safety_boundary": "PRドラフト・PR作成まで自動実行（mainブランチへの自動マージ・Force Pushは行いません）",
        }
    )


# @spec FN-AUT-092 INT-AUT-092 appendDaemonLogLine
# デーモン出力行から機密情報をマスクして最大200行のリングバッファおよび永続コンソール生ログへ追記する関数です
def append_daemon_log_line(
    raw_line: str,
    now_jst: Optional[datetime] = None,
    repo_root: Optional[Path] = None,
) -> str:
    # 文字列へ正規化して末尾改行を除去します
    cleaned = str(raw_line or "").rstrip("\r\n")
    # ホスト固有絶対パスと認証トークンを完全にマスクします
    masked = mask_sensitive_text(cleaned)
    # タイムスタンプが付与されていない行にはJST時刻プレフィックスを補います
    if masked and not masked.startswith("[20"):
        # JST現在時刻文字列を生成します
        ts_str = (now_jst or datetime.now(JST)).strftime("%Y-%m-%d %H:%M:%S JST")
        # タイムスタンプ付き行へ整形します
        formatted = f"[{ts_str}] {masked}"
    else:
        # 既存タイムスタンプ付き行をそのまま使用します
        formatted = masked
    # スレッドロックを取得してリングバッファへ追加します
    with _REGISTRY.lock:
        # 空行でなければリングバッファへ記録します
        if formatted:
            # deque(maxlen=200) へ追加します
            _REGISTRY.log_buffer.append(formatted)
        # 永続コンソール出力先リポジトリルートを取得します
        target_root = repo_root or _REGISTRY.repo_root
    # リポジトリルートが判明しており空行でない場合は永続生コンソールログへも追記します
    if target_root is not None and cleaned.strip():
        # ログ書込失敗でデーモン制御処理を止めないよう保護します
        try:
            # daemonチャネルとして永続コンソールログへ追記します
            append_raw_console_line(repo_root=target_root, line=cleaned, channel="daemon", now_jst=now_jst)
        except Exception:
            # 永続ログ書込失敗は無視して継続します
            pass
    # マスク・整形済み文字列を返却します
    return formatted


# @spec FN-AUT-089 INT-AUT-089 getDaemonRuntimeStatus
# デーモンの現在稼働状態・PID・プリフライト診断・マスク済み最新ログを返す関数です
def get_daemon_runtime_status(
    repo_root: Path,
    state_json_path: Optional[Path] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
    now_jst: Optional[datetime] = None,
    agent_provider: Optional[str] = None,
) -> Dict[str, Any]:
    # 基準となる現在JST日時を決定します
    current_dt = now_jst or datetime.now(JST)
    # PIDロックファイルおよび停止シグナルファイルのパスを取得します
    lock_path = _REGISTRY.pid_lock_path(repo_root, state_json_path)
    # 停止シグナルファイルパスを取得します
    sig_path = _REGISTRY.stop_signal_path(repo_root, state_json_path)

    # ロックを取得して管理中プロセスとPIDロックファイルの整合性を確認します
    with _REGISTRY.lock:
        # 稼働中フラグを初期化します
        running = False
        # 状態コードを初期化します
        state_code = "STOPPED"
        # PID値を初期化します
        pid_val: Optional[int] = None
        # GUI管理フラグを初期化します
        managed_by_gui = False
        # 起動オプションを初期化します
        started_opts: Dict[str, Any] = {}
        # 起動時刻文字列を初期化します
        started_at = ""
        # 停止要求時刻文字列を初期化します
        stop_req_at = ""
        # 強制終了許可フラグを初期化します
        can_force_stop = False

        # 1. メモリ上のサブプロセスハンドルが同一リポジトリで生きているか確認します
        proc = _REGISTRY.process
        # ハンドルが存在しリポジトリルートが一致する場合
        if proc is not None and _REGISTRY.repo_root == repo_root.resolve():
            # プロセスがまだ終了していないか確認します
            if proc.poll() is None:
                # 稼働中と判定します
                running = True
                # プロセスIDを取得します
                pid_val = int(proc.pid)
                # GUI管理フラグを設定します
                managed_by_gui = True
                # 起動オプションを取得します
                started_opts = dict(_REGISTRY.options)
                # 起動時刻を取得します
                started_at = _REGISTRY.started_at_jst
                # 停止要求が発行済みか確認します
                if _REGISTRY.stop_requested_monotonic is not None:
                    # 状態コードを停止処理中へ設定します
                    state_code = "STOPPING"
                    # 停止要求時刻を設定します
                    stop_req_at = _REGISTRY.stop_requested_at_jst
                    # 15秒経過しているか判定します
                    can_force_stop = (time.monotonic() - _REGISTRY.stop_requested_monotonic) >= 15.0
                else:
                    # 通常稼働中を設定します
                    state_code = "RUNNING"
            else:
                # 既に終了していた場合はハンドルをクリアし古いロックファイルを掃除します
                _REGISTRY.process = None
                # 停止要求時刻をリセットします
                _REGISTRY.stop_requested_monotonic = None
                # 停止要求JST文字列をリセットします
                _REGISTRY.stop_requested_at_jst = ""
                # 古いロックファイルを削除します
                _REGISTRY.cleanup_stale_files(lock_path, sig_path)

        # 2. メモリ上ハンドルがない場合はPIDロックファイルから別プロセス・再起動後の稼働を復元確認します
        if not running:
            # PIDロックファイルを読み込みます
            lock_data = _REGISTRY.read_pid_lock(lock_path)
            # ロック情報が存在する場合
            if lock_data is not None:
                # PID整数値を取得します
                cand_pid = int(lock_data["pid"])
                # OS上にプロセスが実際に生存しているか確認します
                if _REGISTRY.is_pid_alive(cand_pid):
                    # 稼働中と判定します
                    running = True
                    # PIDを設定します
                    pid_val = cand_pid
                    # GUI管理フラグを復元します
                    managed_by_gui = bool(lock_data.get("managed_by_gui", True))
                    # 起動オプションを復元します
                    started_opts = dict(lock_data.get("options", {}))
                    # 起動時刻を復元します
                    started_at = str(lock_data.get("started_at_jst", ""))
                    # 停止要求時刻を復元します
                    stop_req_at = str(lock_data.get("stop_requested_at_jst", ""))
                    # 停止シグナルまたは停止要求時刻があればSTOPPING状態とします
                    if stop_req_at or sig_path.is_file():
                        # 停止処理中を設定します
                        state_code = "STOPPING"
                        # ISO8601時刻差分から15秒経過を判定します
                        if stop_req_at:
                            # 経過秒数計算を試みます
                            try:
                                # 停止要求日時をパースします
                                req_dt = datetime.fromisoformat(stop_req_at)
                                # 15秒以上経過していれば強制終了許可とします
                                can_force_stop = (current_dt - req_dt).total_seconds() >= 15.0
                            except Exception:
                                # パース不能時は安全側でFalseとします
                                can_force_stop = False
                    else:
                        # 稼働中を設定します
                        state_code = "RUNNING"
                else:
                    # 死んだプロセスの古いロックファイルを自動掃除します
                    _REGISTRY.cleanup_stale_files(lock_path, sig_path)

        # 現在のログバッファのスナップショットを取得します
        logs_copy = list(_REGISTRY.log_buffer)

    # 選択中プロバイダに対するプリフライト診断を構築します（引数指定時はホワイトリスト検証を行います）
    if agent_provider is not None and str(agent_provider).strip():
        # 前後空白を除去したプロバイダ識別子を取得します
        requested_provider = str(agent_provider).strip()
        # 登録済みプロバイダカタログを取得します
        catalog = get_provider_model_catalog(repo_root)
        # シェルメタ文字または未登録プロバイダ名の場合は入力検証エラーを送出します
        if UNSAFE_SHELL_RE.search(requested_provider) or requested_provider not in catalog:
            # 入力検証エラーを送出します
            raise ValueError(f"[ERR-VAL-006] 未登録または不正な agent_provider です: {mask_sensitive_text(requested_provider)}")
        # 検証済みの要求プロバイダを採用します
        selected_provider: Optional[str] = requested_provider
    else:
        # 標準照会時は実使用全プロバイダの統合プリフライト判定を行うため None とします
        selected_provider = None
    # プリフライト診断レポートを生成します
    preflight = build_daemon_preflight_report(
        repo_root=repo_root,
        agent_provider=selected_provider,
        which_fn=which_fn,
    )
    # 実行モードを確定します
    exec_mode = str(preflight.get("execution_mode", "host-hybrid"))

    # サニタイズ済みステータス辞書を返却します
    return sanitize_payload(
        {
            "running": running,
            "state": state_code,
            "pid": pid_val,
            "managed_by_gui": managed_by_gui,
            "execution_mode": exec_mode,
            "started_at_jst": started_at,
            "started_options": started_opts,
            "stop_requested_at_jst": stop_req_at,
            "can_force_stop": can_force_stop,
            "background_persists_on_window_close": True,
            "preflight": preflight,
            "recent_logs": logs_copy,
        }
    )


# @spec FN-AUT-090 INT-AUT-090 startManagedDaemon
# GUIから検証済みパラメータで24H365Dデーモンを安全起動する関数です
def start_managed_daemon(
    repo_root: Path,
    raw_params: Optional[Dict[str, Any]] = None,
    state_json_path: Optional[Path] = None,
    popen_fn: Optional[Callable[..., Any]] = None,
    on_state_change: Optional[Callable[[], None]] = None,
    now_jst: Optional[datetime] = None,
    which_fn: Optional[Callable[[str], Optional[str]]] = None,
) -> Dict[str, Any]:
    # パラメータをホワイトリスト検証します（違反時は ValueError [ERR-VAL-006]）
    validated = validate_daemon_start_params(repo_root=repo_root, raw_params=raw_params)
    # リポジトリルートを正規化します
    resolved_root = repo_root.resolve()
    # PIDロックファイルと停止シグナルファイルのパスを取得します
    lock_path = _REGISTRY.pid_lock_path(resolved_root, state_json_path)
    # 停止シグナルファイルパスを取得します
    sig_path = _REGISTRY.stop_signal_path(resolved_root, state_json_path)
    # 起動JST時刻を決定します
    started_dt = now_jst or datetime.now(JST)

    # ロックを取得して二重起動防止およびプロセス起動を原子的に実行します
    with _REGISTRY.lock:
        # 現在の稼働状態を確認します
        curr = get_daemon_runtime_status(
            repo_root=resolved_root,
            state_json_path=state_json_path,
            which_fn=which_fn,
            now_jst=started_dt,
        )
        # 既に稼働中または停止処理中の場合は二重起動を拒否します
        if curr["running"]:
            # 競合エラー（ERR-VAL-007）を送出します
            raise RuntimeError("[ERR-VAL-007] デーモンは既に稼働中です。二重起動は許可されていません。")

        # 残存している停止シグナルファイルを事前に削除します
        if sig_path.is_file():
            # 停止シグナルファイルを除去します
            sig_path.unlink(missing_ok=True)

        # shell=False で実行する安全な引数リストを組み立てます（HC-72-02 案B-1: AI上書き引数は一切付与せず正本設定を継承させます）
        daemon_script = resolved_root / "scripts" / "autonomous_daemon.py"
        # 基本引数を設定します
        cmd_args: List[str] = [
            sys.executable,
            str(daemon_script),
            "--poll-interval",
            str(validated["poll_interval_seconds"]),
            "--max-concurrent-issues",
            str(validated["max_concurrent_issues"]),
            "--branch-strategy",
            str(validated["branch_strategy"]),
            "--github-repo",
            str(validated["github_repo"]),
        ]
        # シミュレーション試験モードが有効な場合はフラグを追加します
        if validated["simulate_workers"]:
            # シミュレーションフラグを追加します
            cmd_args.append("--simulate-workers")
        # GitHub監視無効時はフラグを追加します
        if not validated["fetch_github"]:
            # GitHub取得無効フラグを追加します
            cmd_args.append("--no-github-fetch")
        # 状態JSONパスが明示されている場合は引数を追加します
        if state_json_path is not None:
            # 状態JSONパス引数を追加します
            cmd_args.extend(["--state-json", str(state_json_path)])

        # 子プロセス用環境変数を最小ホワイトリストで構築し不要な秘密情報の継承を遮断します
        from harness_runtime_ssot import build_minimal_worker_env
        # デーモン本体が必要とする環境変数のみ許可します（GITHUB_PUBLISH_TOKEN/AUTONOMOUS_GUI_TOKENは常時遮断）
        sub_env = build_minimal_worker_env(
            os.environ,
            extra_allowed_keys=(
                "GITHUB_DAEMON_TOKEN",
                "EXPECTED_GITHUB_LOGIN",
                "EXPECTED_GITHUB_ID",
                "MARP_HARNESS_STATE_DIR",
                "MARP_GUI_HOST",
                "PYTHONIOENCODING",
                "PYTHONUTF8",
                "MARP_DAEMON_USE_SYSTEMD",
            ),
            allow_daemon_token=True,
        )
        # Pythonの標準出力エンコーディングをUTF-8固定にします
        sub_env["PYTHONIOENCODING"] = "utf-8"
        # Python UTF-8モードを有効化します
        sub_env["PYTHONUTF8"] = "1"

        # プラットフォーム別のバックグラウンドプロセス分離オプションを構築します
        popen_kwargs: Dict[str, Any] = {
            "cwd": str(resolved_root),
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT,
            "shell": False,
            "env": sub_env,
        }
        # Windows環境では新規プロセスグループを作成しウィンドウ非表示とします
        if os.name == "nt":
            # 新規プロセスグループフラグ（CTRL_BREAK_EVENT送信用）を取得します
            create_group = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            # コンソールウィンドウ非表示フラグを取得します
            no_window = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            # 作成フラグを設定します
            popen_kwargs["creationflags"] = create_group | no_window
        else:
            # POSIX環境では新しいセッションへ分離しGUI終了後も独立稼働させます
            popen_kwargs["start_new_session"] = True

        # 使用するPopen関数を決定します
        spawner = popen_fn or subprocess.Popen
        # サブプロセスを起動します
        proc = spawner(cmd_args, **popen_kwargs)

        # レジストリ状態へ新規起動プロセスを登録します
        _REGISTRY.process = proc
        # リポジトリルートを記録します
        _REGISTRY.repo_root = resolved_root
        # 起動オプションを記録します
        _REGISTRY.options = dict(validated)
        # 実使用プロバイダ統合プリフライト診断を取得します
        preflight = build_daemon_preflight_report(
            repo_root=resolved_root,
            agent_provider=None,
            which_fn=which_fn,
        )
        # 実行環境モードを記録します
        _REGISTRY.execution_mode = str(preflight.get("execution_mode", "host-hybrid"))
        # 起動日時（JST ISO8601）を記録します
        _REGISTRY.started_at_jst = started_dt.isoformat(timespec="seconds")
        # 停止要求状態をクリアします
        _REGISTRY.stop_requested_monotonic = None
        # 停止要求JST時刻をクリアします
        _REGISTRY.stop_requested_at_jst = ""

        # 共通SSOT関数を用いてPID排他ロックファイルを原子的に永続化します（ホスト絶対パスは含めません）
        acquire_daemon_pid_lock(
            lock_path=lock_path,
            pid=int(proc.pid),
            started_at_jst=_REGISTRY.started_at_jst,
            managed_by_gui=True,
            execution_mode=_REGISTRY.execution_mode,
            options=dict(validated),
            stop_signal_path=sig_path,
            pid_alive_fn=_REGISTRY.is_pid_alive,
        )
        # GUI起点の起動ログをリングバッファへ記録します
        append_daemon_log_line(
            f"[GUI-DAEMON] デーモンを起動しました (pid={int(proc.pid)}, override_mode={validated['override_mode']}, stage_agents_enabled={validated['stage_agents_enabled']}, stage_providers={validated['stage_providers']}, provider={validated['agent_provider']}, model={validated['model_name'] or '(CLI既定)'}, thinking={validated['thinking_level']}, mode={_REGISTRY.execution_mode}, simulate={validated['simulate_workers']})",
            now_jst=started_dt,
            repo_root=resolved_root,
        )
        # 実実行コマンド監査台帳へデーモン起動イベントを安全に記録します
        try:
            # RUNNING状態としてコマンド台帳へ追記します
            append_raw_command_audit(
                repo_root=resolved_root,
                category="daemon_spawn",
                command_raw=" ".join(cmd_args),
                argv=cmd_args,
                shell_mode=False,
                cwd_rel=".",
                status="RUNNING",
                pid=int(proc.pid),
                now_jst=started_dt,
            )
        except Exception:
            # 監査記録失敗でデーモン起動を阻害しないよう保護します
            pass

        # 子プロセスの標準出力を行単位で吸い上げてリングバッファへ記録するバックグラウンドスレッドを定義します
        def _drain_stdout_worker(target_proc: Any) -> None:
            # stdoutストリームが存在する場合のみ読み取ります
            stdout_stream = getattr(target_proc, "stdout", None)
            # ストリームが読取り可能な場合
            if stdout_stream is not None:
                # 1行ずつ終端まで読み込みます
                try:
                    # 終端に達するまで行単位で読み取ります
                    while True:
                        # 次の1行を読み込みます
                        raw_chunk = stdout_stream.readline()
                        # EOF（空文字または空バイト列）の場合はループを抜けます
                        if not raw_chunk:
                            # 読取ループを終了します
                            break
                        # バイト列の場合はUTF-8で安全にデコードします
                        if isinstance(raw_chunk, bytes):
                            # 置換文字付きでデコードします
                            line_str = raw_chunk.decode("utf-8", errors="replace")
                        else:
                            # 文字列をそのまま使用します
                            line_str = str(raw_chunk)
                        # 管理ハンドル解除済みやリポジトリ削除済みであれば書込を中止します
                        with _REGISTRY.lock:
                            # テスト後始末等との競合を防ぐため所有権と存在を確認します
                            if _REGISTRY.process is not target_proc or not resolved_root.exists():
                                # 読取ループを終了します
                                break
                            # マスク済みリングバッファへ追記します
                            append_daemon_log_line(line_str, repo_root=resolved_root)
                        # 状態変更通知コールバックがあれば呼び出します
                        if on_state_change is not None:
                            # SSE更新を送出します
                            on_state_change()
                except Exception:
                    # ストリームクローズ時の例外は静かに終了します
                    pass
                finally:
                    # stdoutストリームを閉じます
                    try:
                        # クローズを呼び出します
                        stdout_stream.close()
                    except Exception:
                        # 無視します
                        pass
            # プロセス終了完了を待機します
            try:
                # リターンコードを取得します
                rc = target_proc.wait()
            except Exception:
                # 取得失敗時は-1とします
                rc = -1
            # SSE購読者へ終了通知を送るかのフラグを初期化します
            should_notify = False
            # ロック取得下で自身の登録確認・終了ログ記録・ロック解放を原子的に実施します
            with _REGISTRY.lock:
                # 自身が現在の管理対象かつリポジトリルートが実在する場合のみ後処理を行います
                if _REGISTRY.process is target_proc and resolved_root.exists():
                    # 終了ログを記録して永続コンソールログへ追記します
                    append_daemon_log_line(f"[GUI-DAEMON] デーモンプロセス (pid={int(target_proc.pid)}) が終了しました (rc={rc})", repo_root=resolved_root)
                    # コマンド監査台帳へデーモン終了結果を安全に記録します
                    try:
                        # 終了コードに応じた状態コードで台帳へ記録します
                        append_raw_command_audit(
                            repo_root=resolved_root,
                            category="daemon_spawn",
                            command_raw=" ".join(cmd_args),
                            argv=cmd_args,
                            shell_mode=False,
                            cwd_rel=".",
                            status="COMPLETED" if int(rc) == 0 else "FAILED",
                            pid=int(target_proc.pid),
                            returncode=int(rc),
                        )
                    except Exception:
                        # 監査記録失敗は無視して終了処理を継続します
                        pass
                    # プロセスハンドルをクリアします
                    _REGISTRY.process = None
                    # 停止要求時刻をクリアします
                    _REGISTRY.stop_requested_monotonic = None
                    # 停止要求JST時刻をクリアします
                    _REGISTRY.stop_requested_at_jst = ""
                    # 終了した子プロセスの所有権を確認した上でPIDロックとシグナルファイルを安全に解放します
                    release_daemon_pid_lock(lock_path, owner_pid=int(target_proc.pid), stop_signal_path=sig_path)
                    # 通知フラグを有効化します
                    should_notify = True
            # SSE購読者へ終了を通知します
            if should_notify and on_state_change is not None:
                # 更新通知を送出します
                on_state_change()

        # デーモンスレッドとして起動しログ収集と終了監視を行います
        reader_thread = threading.Thread(target=_drain_stdout_worker, args=(proc,), daemon=True)
        # スレッドを開始します
        reader_thread.start()

    # SSE購読者へ起動状態を即時通知します
    if on_state_change is not None:
        # 通知コールバックを呼び出します
        on_state_change()

    # 最新ステータスを返却します
    return get_daemon_runtime_status(
        repo_root=resolved_root,
        state_json_path=state_json_path,
        which_fn=which_fn,
        now_jst=started_dt,
    )


# @spec FN-AUT-091 INT-AUT-091 stopManagedDaemon
# GUIから稼働中デーモンへグレースフル停止または確認付き強制終了を実行する関数です
def stop_managed_daemon(
    repo_root: Path,
    state_json_path: Optional[Path] = None,
    force: bool = False,
    confirmed: bool = False,
    graceful_timeout_seconds: float = 15.0,
    on_state_change: Optional[Callable[[], None]] = None,
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # リポジトリルートを正規化します
    resolved_root = repo_root.resolve()
    # 基準となる現在JST日時を決定します
    current_dt = now_jst or datetime.now(JST)
    # PIDロックファイルと停止シグナルファイルのパスを取得します
    lock_path = _REGISTRY.pid_lock_path(resolved_root, state_json_path)
    # 停止シグナルファイルパスを取得します
    sig_path = _REGISTRY.stop_signal_path(resolved_root, state_json_path)

    # 強制終了要求時は明示的確認フラグを必須検査します
    if force and not confirmed:
        # 未確認の強制終了要求を拒否します
        raise ValueError("[ERR-VAL-006] 強制終了を実行するには確認フラグ（confirmed=true）が必須です。")

    # ロックを取得して停止処理を実行します
    with _REGISTRY.lock:
        # 現在の稼働状態を確認します
        curr = get_daemon_runtime_status(
            repo_root=resolved_root,
            state_json_path=state_json_path,
            now_jst=current_dt,
        )
        # 既に停止済みの場合はロック掃除後にSTOPPEDを冪等返却します
        if not curr["running"]:
            # 念のため残存ファイルを掃除します
            _REGISTRY.cleanup_stale_files(lock_path, sig_path)
            # STOPPED状態を返却します
            return get_daemon_runtime_status(
                repo_root=resolved_root,
                state_json_path=state_json_path,
                now_jst=current_dt,
            )

        # 対象PIDおよびメモリ上プロセスハンドルを取得します
        target_pid = int(curr["pid"])
        # 管理中ハンドルを取得します
        proc = _REGISTRY.process if (_REGISTRY.process is not None and _REGISTRY.repo_root == resolved_root) else None

        # 強制終了要求時のタイムアウト超過検証を行います
        if force:
            # これまでに停止要求が発行済みか、またはテスト用の0秒タイムアウト指定か確認します
            elapsed_since_req = (
                (time.monotonic() - _REGISTRY.stop_requested_monotonic)
                if _REGISTRY.stop_requested_monotonic is not None
                else 0.0
            )
            # タイムアウト秒数を超過していない場合は強制終了を拒否します
            if graceful_timeout_seconds > 0 and (_REGISTRY.stop_requested_monotonic is None or elapsed_since_req < graceful_timeout_seconds):
                # タイムアウト未超過エラーを送出します
                raise ValueError("[ERR-VAL-006] 強制終了はグレースフル停止タイムアウト（15秒）超過後のみ実行できます。")
            # 強制終了を実行します
            if proc is not None:
                # サブプロセスを強制終了します
                proc.kill()
                # 短時間終了を待ちます
                try:
                    # 終了回収します
                    proc.wait(timeout=2.0)
                except Exception:
                    # 無視します
                    pass
            else:
                # 外部PIDの場合はOSシグナルで強制終了します
                try:
                    # POSIXならSIGKILL、WindowsならSIGTERMを送出します
                    kill_sig = getattr(signal, "SIGKILL", signal.SIGTERM)
                    # シグナル送信を実行します
                    os.kill(target_pid, kill_sig)
                except OSError:
                    # 既に終了済みの場合は無視します
                    pass
            # 強制終了ログを記録します
            append_daemon_log_line(f"[GUI-DAEMON] タイムアウト超過後の確認によりデーモン (pid={target_pid}) を強制終了しました。", now_jst=current_dt, repo_root=resolved_root)
            # コマンド監査台帳へ強制停止を記録します
            try:
                # 強制停止イベントを追記します
                append_raw_command_audit(
                    repo_root=resolved_root,
                    category="daemon_stop",
                    command_raw=f"kill -KILL pid={target_pid}",
                    status="COMPLETED",
                    pid=target_pid,
                    returncode=0,
                    now_jst=current_dt,
                )
            except Exception:
                # 無視します
                pass
            # 管理情報をリセットします
            _REGISTRY.process = None
            # 停止要求時刻をクリアします
            _REGISTRY.stop_requested_monotonic = None
            # 停止要求JST時刻をクリアします
            _REGISTRY.stop_requested_at_jst = ""
            # 停止対象プロセスの所有権を確認した上でPIDロックとシグナルファイルを安全に解放します
            release_daemon_pid_lock(lock_path, owner_pid=target_pid, stop_signal_path=sig_path)
        else:
            # 1. グレースフル停止シグナルファイルを親ディレクトリへ作成します
            sig_path.parent.mkdir(parents=True, exist_ok=True)
            # 停止理由とJST時刻を書き込みます
            sig_path.write_text(f"stop_requested_at_jst={current_dt.isoformat(timespec='seconds')}\n", encoding="utf-8")

            # 2. 停止要求時刻を記録します（未記録時のみ）
            if _REGISTRY.stop_requested_monotonic is None:
                # 単調時計時刻を記録します
                _REGISTRY.stop_requested_monotonic = time.monotonic()
                # JST時刻文字列を記録します
                _REGISTRY.stop_requested_at_jst = current_dt.isoformat(timespec="seconds")
                # PIDロックファイルへ停止要求時刻を反映します
                lock_data = _REGISTRY.read_pid_lock(lock_path)
                # ロック情報が存在すれば更新保存します
                if lock_data is not None:
                    # 停止要求時刻を追記します
                    lock_data["stop_requested_at_jst"] = _REGISTRY.stop_requested_at_jst
                    # 原子的に書き戻します
                    _atomic_write_json(lock_path, lock_data)

            # 3. OSに応じたグレースフル停止シグナルを送信します
            if proc is not None:
                # WindowsではCTRL_BREAK_EVENTまたはterminateを送信します
                if os.name == "nt":
                    # CTRL_BREAK_EVENTが定義されていれば優先送信します
                    ctrl_break = getattr(signal, "CTRL_BREAK_EVENT", None)
                    # イベント送信を試行します
                    try:
                        # プロセスグループへCTRL_BREAKを送出します
                        if ctrl_break is not None:
                            # シグナル送信します
                            proc.send_signal(ctrl_break)
                        else:
                            # terminateへフォールバックします
                            proc.terminate()
                    except Exception:
                        # 失敗時はterminateを実行します
                        try:
                            # 安全終了要求を出します
                            proc.terminate()
                        except Exception:
                            # 既に終了していれば無視します
                            pass
                else:
                    # POSIX環境ではSIGTERMでグレースフル停止させます
                    try:
                        # SIGTERM送信します
                        proc.terminate()
                    except Exception:
                        # 既に終了していれば無視します
                        pass
            else:
                # ロックファイルから復元したPIDへSIGTERMを送出します
                try:
                    # SIGTERM送信します
                    os.kill(target_pid, signal.SIGTERM)
                except OSError:
                    # 既に終了していれば無視します
                    pass

            # 停止要求ログを記録します
            append_daemon_log_line(f"[GUI-DAEMON] デーモン (pid={target_pid}) へグレースフル停止を要求しました。", now_jst=current_dt, repo_root=resolved_root)
            # コマンド監査台帳へグレースフル停止要求を記録します
            try:
                # 停止要求イベントを追記します
                append_raw_command_audit(
                    repo_root=resolved_root,
                    category="daemon_stop",
                    command_raw=f"terminate pid={target_pid}",
                    status="COMPLETED",
                    pid=target_pid,
                    returncode=0,
                    now_jst=current_dt,
                )
            except Exception:
                # 無視します
                pass

            # 短時間（最大1.5秒）だけ安全終了の完了を待機します
            wait_sec = min(1.5, max(0.0, float(graceful_timeout_seconds)))
            # 待機ループを実行します
            if proc is not None and wait_sec > 0:
                # 終了待機を試行します
                try:
                    # プロセス終了を待ちます
                    proc.wait(timeout=wait_sec)
                    # 正常終了した場合は後片付けを行います
                    _REGISTRY.process = None
                    # 停止要求時刻をクリアします
                    _REGISTRY.stop_requested_monotonic = None
                    # 停止要求JST時刻をクリアします
                    _REGISTRY.stop_requested_at_jst = ""
                    # 終了した対象プロセスの所有権を確認した上でロックファイルを解放します
                    release_daemon_pid_lock(lock_path, owner_pid=target_pid, stop_signal_path=sig_path)
                except Exception:
                    # まだサイクル処理中の場合はSTOPPINGのまま継続させます
                    pass

    # SSE購読者へ状態変化を通知します
    if on_state_change is not None:
        # 通知コールバックを呼び出します
        on_state_change()

    # 最新状態を返却します
    return get_daemon_runtime_status(
        repo_root=resolved_root,
        state_json_path=state_json_path,
        now_jst=current_dt,
    )
