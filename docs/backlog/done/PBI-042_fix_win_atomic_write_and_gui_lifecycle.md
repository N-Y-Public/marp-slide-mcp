---
pbi_id: "PBI-042"
title: "Windows環境での原子的JSON書込競合クラッシュ防止および常駐GUIサーバー鮮度検知・停止再起動制御とhost-hybrid判定堅牢化"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [47]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-019", "TEST-IT-015", "TEST-ST-027"]
---

# [PBI-042] Windows環境での原子的JSON書込競合クラッシュ防止および常駐GUIサーバー鮮度検知・停止再起動制御とhost-hybrid判定堅牢化

> 関連 GitHub Issue: [#47 - fix: Windows環境での_atomic_write_json(os.replace) WinError 5競合クラッシュおよび旧常駐GUIサーバー再利用によるhost-hybrid脱獄誤検知の恒久対策](https://github.com/N-Y-Public/marp-slide-mcp/issues/47)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- Windows環境で状態ファイル更新時のアクセス競合異常終了と、更新前の古い常駐画面サーバー再利用による誤警告が起きていた。

### 作業内容
- 書き込み競合への再試行耐性を強化し、コード更新後の旧常駐サーバー検知および安全な停止・再起動手段を整備する。

### 未対応時の影響・実害
- 稼働中の突然停止や誤警告再発に加え、手動での強制終了作業が発生し続ける。

### 実施による効果
- Windows環境でも安定して稼働継続でき、画面サーバーの更新反映も安全に行える。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** Windows 11 等のホスト環境で 24H365D 自律開発運用 GUI（`host-hybrid` モード）および自律開発デーモンを運用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 原子的 JSON 書込・読込の Windows 一時ファイルロック競合耐性を強化し、コード更新後の旧常駐 GUI サーバーを鮮度検知して安全に再起動できるようにするとともに、`host-hybrid` 実効サンドボックスポリシー判定の環境変数依存を堅牢化し、CLI・ヘルパースクリプト・監視 GUI から常駐 GUI サーバー本体を安全に停止・再起動できるようにしたい
- **なぜなら (So that):** Windows 環境での `PermissionError: [WinError 5]` によるデーモン異常終了（`rc=1`）、旧常駐 GUI サーバー再利用および環境変数欠落による `ERR-ENV-005` 脱獄誤検知・監査ログ不整合の再発、およびバックグラウンド常駐 GUI サーバーの手動強制終了負荷を根本解消できるため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - **原因 1（Windows 一時ロック競合による `_atomic_write_json` 異常終了と読取フォールバック）:** `scripts/sandbox_monitor.py` の `_atomic_write_json()`（`FN-AUT-062`）が `os.replace(str(tmp_path), str(target_path))` をリトライなしで 1 回のみ実行しているため、Windows 環境で `scripts/autonomous_gui_server.py` の SSE 1 秒監視・`_load_state_file()` による定期読取や OS 側プロセスが対象ファイルを開いた瞬間に `PermissionError: [WinError 5]`（または `WinError 32`）で失敗し、チェックポイント保存（`save_daemon_state_checkpoint()`）経由でデーモン全体が `rc=1` で強制終了する。読み取り側の `_load_state_file()`（`FN-AUT-045`）も瞬間的なロック競合時にリトライせず即座に空状態へフォールバックする。
   - **原因 2（旧常駐 GUI サーバー再利用と `host-hybrid` 判定の環境変数単一依存）:** `scripts/gui_desktop_launcher.py` の `ensure_gui_server_running()`（`FN-AUT-094`）が `GET /healthz` の `status == "ok"` のみで既存プロセスを無条件再利用するため、`git pull` やマージ後も旧世代の `autonomous_gui_server.py` が `127.0.0.1:8787` に常駐し続け、PBI-031（Issue #38）修正前の旧ロジックによって `ERR-ENV-005`（`QUARANTINED` + 空監査ログ）が再発する。また `scripts/autonomous_gui_server.py` の `_resolve_effective_sandbox_policy()`（`FN-AUT-109`）が `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` のみに依存しており、ランチャー経由外でホスト起動された `host-hybrid` 環境では最新コードでも誤検知隔離および同時書込競合が発生し得る。
   - **原因 3（常駐 GUI サーバー本体の正規停止・再起動手段の欠如）:** ウィンドウ非表示のバックグラウンド常駐プロセスとして起動された `scripts/autonomous_gui_server.py` に対し、CLI（`scripts/gui_desktop_launcher.py`）・ヘルパースクリプト（`dev.ps1`, `dev.sh`）・監視 GUI（`SCR-012`）のすべてに GUI サーバー本体を安全に停止・再起動する手段がなく、PowerShell やタスクマネージャーからの手動強制終了を要する。
2. **実害:**
   - 稼働中の 24H365D デーモンが Stage A 完了直後のチェックポイント保存で `PermissionError: [WinError 5]` を送出して `rc=1` で異常終了する。
   - 監視 GUI の `SCR-010` に旧症状 `[ERR-ENV-005] Docker隔離外 (host local) での無許可ワーカー実行を検知しました。`（`QUARANTINED`）および空の監査証跡ログが再発する。
   - コード更新反映や常駐サーバー停止のためにユーザーが手動でプロセスを強制終了する必要がある。
3. **どう直すか（対応方針）:**
   - ① `_atomic_write_json()`（`FN-AUT-062`）と `_load_state_file()`（`FN-AUT-045`）に Windows 一時ロック競合（`PermissionError`、`winerror in (5, 32)`、`EACCES`/`EBUSY`、読取時一時 `JSONDecodeError`）向けの短い指数バックオフリトライを実装し、全試行失敗・中断時の一時ファイル完全削除を保証する。
   - ② `GET /healthz` へホスト絶対パス非露出の起動時コード世代署名（`code_signature`）・リポジトリ識別ダイジェスト（`repo_root_digest`）・PID・実行モードを付与し、`ensure_gui_server_running()` で旧世代・別リポジトリの常駐サーバーを検知して安全に再起動できるようにする。
   - ③ `_resolve_effective_sandbox_policy()`（`FN-AUT-109`）へ `execution_mode` 判定を追加し、正規 `host-hybrid` 環境で環境変数欠落時の `ERR-ENV-005` 誤隔離を防ぎつつ、`docker-isolated` / `cloud` での無許可 `local` 実行および第 1・第 3・第 4 層検査を 100% 維持する。
   - ④ Origin/CSRF・Bearer 認証・デーモン稼働中確認ガード（HTTP `409` / `ERR-VAL-007`）を備えた `POST /api/v1/server/shutdown`・`POST /api/v1/server/restart` API、CLI（`stop`, `launch --restart`）、`dev.ps1` / `dev.sh`（`gui-stop`, `gui-restart`）、および `SCR-012` UI を追加する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. Windows 一時ロック競合耐性の強化（`scripts/sandbox_monitor.py` `FN-AUT-062` / `scripts/autonomous_gui_server.py` `FN-AUT-045`）:**
  - `_atomic_write_json(target_path, data, max_retries=8, base_delay_sec=0.05, sleep_fn=None, replace_fn=None)`: `os.replace()` で `PermissionError`、または `winerror in (5, 32)` / `errno in (errno.EACCES, errno.EBUSY)` の一時ロック競合 `OSError` が発生した場合、上限付き指数バックオフ（`min(base_delay_sec * (2 ** attempt), 0.5)` 秒、最大 8 回リトライ＝計 9 回試行、合計最大約 2.75 秒）で再試行する。対象外エラー（`FileNotFoundError`・`IsADirectoryError`・`ENOSPC` 等）はリトライせず即時送出する。全試行失敗時または中断時は一時ファイル（`.tmp_*.json`）を確実に削除して元の例外を再送出する。
  - `_load_state_file(state_path, max_retries=4, base_delay_sec=0.03, sleep_fn=None)`: 読み取り時の `PermissionError`・`winerror in (5, 32)` / `errno in (errno.EACCES, errno.EBUSY)`・一時的部分読取による `json.JSONDecodeError` 発生時に最大 4 回（計 5 回試行、指数バックオフ `0.03, 0.06, 0.12, 0.24` 秒）リトライし、瞬間競合での不要な空状態フォールバックを防止する。ファイル不在時および全リトライ失敗時のみ従来通り `normalize_daemon_state({})` を返却する。
- **2. 常駐 GUI サーバーの鮮度検知・安全な再起動と `host-hybrid` 判定堅牢化（`scripts/autonomous_gui_server.py`, `scripts/gui_desktop_launcher.py`）:**
  - `scripts/autonomous_gui_server.py` に起動時コード世代署名算出関数（主要スクリプト `scripts/autonomous_gui_server.py`, `scripts/sandbox_monitor.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_dev_loop.py` とフロントエンド資産 `gui/index.html`, `gui/app.js`, `gui/styles.css` の内容から SHA-256 先頭 16 桁を生成しサーバー起動時にメモリ固定保持）およびホスト絶対パス非露出の `repo_root_digest`（正規化 `repo_root` 文字列の SHA-256 先頭 16 桁）を追加する。
  - `GET /healthz` レスポンス（既存キー `status`, `service`, `token_auth_enabled` を 100% 維持）に `code_signature`, `repo_root_digest`, `pid`, `execution_mode`, `started_at_jst`, `shutdown_supported` を追加する（ホスト絶対パス・認証秘密値は一切含めない）。
  - `scripts/gui_desktop_launcher.py` に `get_gui_server_health_info()` および `stop_gui_server()` を追加し、`ensure_gui_server_running(..., restart=False)` において既存稼働中サーバーの `code_signature` 欠落（旧世代サーバー）・不一致、または `repo_root_digest` 不一致を自動検知した場合（または `restart=True` 指定時）に、安全停止→停止確認→最新サーバー起動→鮮度一致ヘルスチェック待機を実行する（`mode="docker"` 時は `docker compose up -d --force-recreate autonomous-gui` を実行）。旧世代サーバーで `/api/v1/server/shutdown` 未対応（404 応答時）の場合は、ループバック上の `autonomous_gui_server.py` プロセス安全停止または明示的な旧世代警告と手動再起動案内を返却する。また既存の `bool` を返すカスタム `health_fn` 注入（`TEST-UT-012` 互換）を 100% 維持する。
  - `scripts/autonomous_gui_server.py` の `_resolve_effective_sandbox_policy(sandbox_policy, env_vars=None, execution_mode=None)`（`FN-AUT-109`）を拡張し、`AUTONOMOUS_HOST_HYBRID_BRIDGE=1` に加えて、`execution_mode == "host-hybrid"`（かつ `sandbox_policy.get("allow_host_hybrid_mode", True)` が `True`）の場合に実効 `allow_host_local_mode = True` とする。呼び出し元（`_evaluate_sessions_with_auto_quarantine`、`build_dashboard_snapshot`、`GET /api/v1/environments`）から `runtime_daemon["execution_mode"]`（または実行環境の `execution_mode`）を渡すことで、ランチャー経由外のホスト起動でも誤検知・自動強制停止を防止しつつ、`docker-isolated` / `cloud` 環境や `allow_host_hybrid_mode=False` 下での無許可 `local` ワーカー検知および第 1・第 3・第 4 層の厳格検査を 100% 維持する。
- **3. 常駐 GUI サーバー本体の安全な停止・再起動手段の提供（CLI・ヘルパースクリプト・REST API・監視 GUI `SCR-012`）:**
  - REST API（`EXT-AUT-005` 拡張、既存の Origin/CSRF 検証 HTTP `403` および `AUTONOMOUS_GUI_TOKEN` 設定時の Bearer 認証 HTTP `401` 配下）:
    - `POST /api/v1/server/shutdown`（リクエスト JSON: `{"confirmed": bool, "stop_daemon_first": bool}`）
    - `POST /api/v1/server/restart`（リクエスト JSON: `{"confirmed": bool, "stop_daemon_first": bool}`）
    - デーモン稼働中（`runtime_daemon["running"] == True`）かつ `confirmed` が `False` の場合は HTTP `409`（`ERR-VAL-007`）で誤停止を遮断する。`confirmed == True` かつ `stop_daemon_first == True` の場合は先に `stop_managed_daemon()` でデーモンを安全停止してから GUI サーバーを停止・再起動する。HTTP `200` 応答をクライアントへフラッシュした後に非同期で `server.shutdown()`（再起動時はソケット解放後に同一引数で新プロセスを起動）を実行する。
  - CLI / ヘルパースクリプト:
    - `scripts/gui_desktop_launcher.py` に `stop` サブコマンド（`--host`, `--port`, `--mode`, `--confirmed`, `--stop-daemon`, `--timeout`）および `launch --restart` オプションを追加する。
    - `dev.ps1` および `dev.sh` に `gui-stop`・`gui-restart` サブコマンドを追加する（`scripts/launch_gui_desktop.ps1` / `scripts/launch_gui_desktop.sh` 経由または `gui_desktop_launcher.py` 呼び出しで動作）。
  - 監視 GUI フロントエンド（`gui/index.html`, `gui/app.js`, `gui/styles.css` / `SCR-012`）:
    - `SCR-012` ドロワー内に「監視 GUI サーバー本体制御」セクション（稼働 PID・コード世代短縮表示・実行モード表示、「GUI サーバーを再起動」「GUI サーバーを終了」ボタン、およびデーモン稼働中の誤停止防止確認 UI）を追加する。
- **4. 回帰テスト・設計図書・RTM の差分更新（Stage B）:**
  - `tests/test_autonomous_ops_gui.py`・`tests/test_gui_desktop_launcher_and_daemon_control.py`・`tests/test_autonomous_dev_system.py` に `_atomic_write_json` の一時 `PermissionError` リトライ成功・上限超過時一時ファイル削除・非リトライエラー即時失敗、`_load_state_file` リトライ回復、`/healthz` 鮮度署名と旧サーバー再起動、`bool` 返却 `health_fn` 後方互換、`_resolve_effective_sandbox_policy` の `host-hybrid` / `docker-isolated` 分岐、および GUI サーバー停止・再起動 API（認証/Origin/デーモン稼働中 409 `ERR-VAL-007` 保護含む）と CLI の単体・結合テストを追加する。
  - 要件定義書・方式設計書（外部I/F仕様書 `EXT-AUT-005` / `EXT-CLI-007` / `ERR-VAL-007`）・詳細設計書（内部I/F・プログラム・データ構造・画面仕様書 `SCR-012`）・テスト仕様書・テスト成績書・RTM を差分更新する。

### 2.2 やらないこと (Out of Scope)
- MCP サーバー本体（`src/`）、PPTX コンバーター（`pptx_converter/`）、Marp テーマ（`themes/`）への変更。
- 既存の `/healthz` フィールド（`status`, `service`, `token_auth_enabled`）や既存ダッシュボード API スキーマの破壊的変更。
- GUI ブラウザウィンドウを閉じた際にバックグラウンド稼働中の 24H365D デーモンを自動強制終了する挙動への変更（既存のバックグラウンド継続稼働仕様を維持）。
- レポート Markdown 保存用の `_atomic_write_text()`（`FN-AUT-051`）の変更（Issue #47 の対象である JSON 書込・読込 `_atomic_write_json` / `_load_state_file` に限定し、テキスト書込の競合耐性強化は別 PBI とする）。
- 新規サードパーティ Python パッケージや NPM パッケージの導入（Python 標準ライブラリのみで実装）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. リトライ上限と待機時間を確定する（`_atomic_write_json`: 最大 8 回リトライ・初期 0.05 秒・上限 0.5 秒の指数バックオフ；`_load_state_file`: 最大 4 回リトライ・初期 0.03 秒の指数バックオフ）。
  2. リトライ対象エラー条件を `PermissionError`、`winerror in (5, 32)`、`errno in (errno.EACCES, errno.EBUSY)`、および読取時の一時 `json.JSONDecodeError` に確定する。
  3. `/healthz` 追加フィールド（`code_signature` 16 桁、`repo_root_digest` 16 桁、`pid`、`execution_mode`、`started_at_jst`、`shutdown_supported`）およびデーモン稼働中の GUI サーバー停止・再起動未確認時のエラー応答（HTTP `409` / `ERR-VAL-007`）を確定値として明文化する。
- **【多義】**:
  - 「古い常駐 GUI サーバーの検知条件」を、① `/healthz` に `code_signature` キーが存在しない（旧世代）、② 稼働中 `code_signature` がディスク上の最新算出値と不一致、③ 稼働中 `repo_root_digest` が起動対象リポジトリの算出値と不一致、の 3 条件の論理和として一意に定義する。
- **【暗黙】**:
  1. `/healthz` は認証不要エンドポイントのため `repo_root` の生ホスト絶対パスを出力してはならず（Q-09）、不可逆 SHA-256 ダイジェスト（`repo_root_digest`）のみを返却する前提を明記する。
  2. 既存の Docker 内単体テスト（`_resolve_effective_sandbox_policy(base_pol, env_vars={})`）との後方互換性を保つため、`execution_mode` 引数省略時および `docker-isolated` / `cloud` 時は従来通り `allow_host_local_mode` を昇格させない。
  3. `POST /api/v1/server/shutdown` / `POST /api/v1/server/restart` は HTTP `200` 応答をクライアントへフラッシュした後に非同期停止を実行し、レスポンス欠落を防ぐ。
- **【矛盾】**:
  - `scripts/daemon_process_manager.py` がホスト実行環境を `execution_mode = "host-hybrid"` と判定してデーモンを起動しているにもかかわらず、`scripts/autonomous_gui_server.py` の `_resolve_effective_sandbox_policy()` が `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` のみを参照して `allow_host_local_mode=False` と判定し、`host-hybrid` 正規ワーカーを `ERR-ENV-005` で誤隔離していた内部仕様矛盾を解消する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `_atomic_write_json()` 実行時に `os.replace()` が一時的な `PermissionError`（`WinError 5` / `WinError 32` または `EACCES` / `EBUSY`）を 1〜8 回連続返却した後に成功する状態、および上限（8 回リトライ＝計 9 回試行）超過または非リトライ `OSError` が発生する状態, When `scripts/sandbox_monitor.py` の `_atomic_write_json()` を実行したとき, Then 一時競合からの回復ケースではリトライ後に JSON が原子的に保存されて一時ファイルが 0 件となり、上限超過・非リトライエラー時は `.tmp_*.json` 残存ファイルが 0 件になるよう確実に削除された上で元の例外が送出されること。
- [x] **AC-2:** Given `daemon_state.json` 読込時に `PermissionError` または一時的な `JSONDecodeError` が 1〜4 回発生した後に正常 JSON が読み取れる状態、および恒久破損またはファイル不在の状態, When `scripts/autonomous_gui_server.py` の `_load_state_file()` を実行したとき, Then 一時競合時は最大 4 回の短時間リトライ後に正規化済み実状態が復元され、ファイル不在または全リトライ失敗時のみ既定の空状態辞書へフォールバックすること。
- [x] **AC-3:** Given 監視 GUI サーバーが稼働しており `GET /healthz` が `code_signature`・`repo_root_digest`・`pid`・`execution_mode`・`started_at_jst`・`shutdown_supported`（ホスト絶対パス 0 件）を返却する環境、および `code_signature` が欠落またはディスク上の最新署名と不一致の旧常駐 GUI サーバーが稼働中の環境, When `scripts/gui_desktop_launcher.py` の `ensure_gui_server_running()` を実行したとき, Then 最新世代かつ同一リポジトリのサーバー稼働中は二重起動せず再利用（`already_running: true`, `restarted: false`）され、旧世代・別リポジトリ検知時または `restart=True` 指定時は既存サーバーを安全停止した上で最新サーバーを再起動（`restarted: true`, `started_new_server: true`）すること。
- [x] **AC-4:** Given `AUTONOMOUS_HOST_HYBRID_BRIDGE` 環境変数が未設定のホスト環境（`execution_mode == "host-hybrid"`）で正規の `host-hybrid` セッション（`env_type == "local"`）が存在する状態、および `docker-isolated` または `cloud` 環境で無許可の `local` セッションまたは Worktree 外パス・危険コマンド・GitHub アカウント不一致セッションが存在する状態, When `_resolve_effective_sandbox_policy()` および `_evaluate_sessions_with_auto_quarantine()` を実行したとき, Then 正規の `host-hybrid` セッションは第 2 層 `WARNING` として `ERR-ENV-005` 誤隔離およびデーモン強制停止が発生せず、`docker-isolated` / `cloud` 環境での無許可 `local` セッションおよび第 1・第 3・第 4 層違反は引き続き `ERR-ENV-005` として検知・隔離されること。
- [x] **AC-5:** Given 監視 GUI サーバーが稼働しており Origin/CSRF 検証および `AUTONOMOUS_GUI_TOKEN` 認証が構成された環境, When `POST /api/v1/server/shutdown` または `POST /api/v1/server/restart`（および `scripts/gui_desktop_launcher.py stop`、`launch --restart`、`dev.ps1` / `dev.sh` の `gui-stop` / `gui-restart`、`SCR-012` の GUI サーバー制御 UI）を実行したとき, Then 不許可 Origin は HTTP `403`・無効 Bearer トークンは HTTP `401`（`ERR-VAL-006`）で遮断され、デーモン稼働中かつ未確認（`confirmed: false`）時は HTTP `409`（`ERR-VAL-007`）で誤停止が防止され、確認済み要求では安全に GUI サーバーの停止または再起動が完了し、レスポンスおよびログにホスト絶対パス・トークン・個人実名が 0 件であること。
- [x] **AC-6:** Given `PBI-042` の設計図書差分更新・規約準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存および追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014` (`REQ-FNC-014-AC08`), `REQ-FNC-015` (`REQ-FNC-015-AC01`〜`AC04`) / `MOD-AUT-001`, `MOD-AUT-002` / `EXT-AUT-005`, `EXT-CLI-007`, `ERR-VAL-007` / `SCR-012` / `PRG-AUT-004` (`FN-AUT-008`, `FN-AUT-010`, `FN-AUT-045`, `FN-AUT-054`, `FN-AUT-055`, `FN-AUT-109`, `FN-AUT-110`), `PRG-AUT-005` (`FN-AUT-062`), `PRG-AUT-006` (`gui/index.html`, `gui/app.js`, `gui/styles.css`), `PRG-AUT-007`, `PRG-AUT-008` (`FN-AUT-093`, `FN-AUT-094`, `FN-AUT-096`, `FN-AUT-098`)
- **変更対象ファイル候補（Stage B）:** `scripts/sandbox_monitor.py`, `scripts/autonomous_gui_server.py`, `scripts/gui_desktop_launcher.py`, `scripts/launch_gui_desktop.ps1`, `scripts/launch_gui_desktop.sh`, `dev.ps1`, `dev.sh`, `gui/index.html`, `gui/app.js`, `gui/styles.css`, `tests/test_autonomous_ops_gui.py`, `tests/test_gui_desktop_launcher_and_daemon_control.py`, `tests/test_autonomous_dev_system.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/02_basic_design/03_external_interface_specification.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/06_data_structure_specification.md`, `docs/03_detail_design/07_screen_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** あり（`EXT-AUT-005`: `GET /healthz` レスポンスへの鮮度メタデータ追加および `POST /api/v1/server/shutdown`, `POST /api/v1/server/restart` 追加；`ERR-VAL-007`: デーモン稼働中の GUI サーバー停止・再起動未確認時の HTTP `409` 衝突エラー適用範囲追加；`EXT-CLI-007`: `gui_desktop_launcher.py stop` および `launch --restart` 追加；`dev.ps1` / `dev.sh` の `gui-stop` / `gui-restart` 追加；`SCR-012`: GUI サーバー停止・再起動 UI 追加。すべて後方互換の拡張であり既存 API・CLI 契約を破壊しない）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC11` 追加）, `REQ-FNC-014`（`REQ-FNC-014-AC10` 追加）, `REQ-FNC-015`（`REQ-FNC-015-AC07` 追加）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `EXT-AUT-005`, `EXT-CLI-007`, `ERR-VAL-007`, `DAT-TYP-016`, `DAT-TYP-018`, `DAT-TYP-019`, `SCR-012`（`SCR-012-C07` / `TRN-015`）, `PRG-AUT-004`（`FN-AUT-008`, `FN-AUT-010`, `FN-AUT-045`, `FN-AUT-054`, `FN-AUT-109`, `FN-AUT-110`, `FN-AUT-112`〜`114` / `INT-AUT-043`, `109`, `110`, `112`〜`114`）, `PRG-AUT-005`（`FN-AUT-062` / `INT-AUT-061`）, `PRG-AUT-006`（`FN-AUT-100`, `FN-AUT-117` / `INT-AUT-117`）, `PRG-AUT-008`（`FN-AUT-093`, `FN-AUT-094`, `FN-AUT-096`, `FN-AUT-098`, `FN-AUT-115`, `FN-AUT-116` / `INT-AUT-094`, `098`, `115`, `116`）
- **追加・更新したテストID:** `TEST-UT-019` (`TRS-UT-019-R01`), `TEST-IT-015` (`TRS-IT-015-R01`), `TEST-ST-027` (`TRS-ST-027-R01`)
