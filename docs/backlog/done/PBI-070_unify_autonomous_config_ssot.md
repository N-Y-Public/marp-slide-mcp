---
pbi_id: "PBI-070"
title: "autonomous_config.jsonの二重管理廃止と自律開発ハーネス設定の徹底SSOT化"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [75]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015", "REQ-FNC-016"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-057", "TEST-ST-058", "TEST-IT-044", "TEST-IT-045", "TEST-IT-046", "TEST-UT-056", "TEST-UT-057"]
---

# [PBI-070] autonomous_config.jsonの二重管理廃止と自律開発ハーネス設定の徹底SSOT化

> 関連 GitHub Issue: [#75 - fix: autonomous_config.json(daemon/repositories/gui_server)の二重管理による設定無視とスプリットブレインバグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/75)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発システムの設定ファイル内において、監視対象リポジトリ、並行処理数、使用モデル、思考レベル、状態保存先の 6 項目が全体設定領域とリポジトリ別設定領域の両方に重複して保持されています。
- さらに、管理画面サーバーの接続先アドレスやポート番号、利用可能な外部開発ツールの一覧、起動コマンドの受け渡しオプションが複数の場所へ分散・固定記述されており、設定を変更しても実際の動作や画面表示と食い違う問題が発生しています。
- 後方互換のために重複項目を残したまま同期処理を積み重ねる構造は変更漏れを生みやすいため、自律開発基盤として堅牢で分かりやすい単一正本構造へ整理する必要があります。

### 作業内容
- 設定ファイル内の重複しているリポジトリ固有項目を全体設定領域から取り除き、リポジトリ別設定領域だけを唯一の正本として扱う単純かつ堅牢な構造へ統一します。
- 起動検証・管理画面・状態監視・レポート生成・生データ計測・各種運用コマンドのすべてが同じ単一の設定解決窓口を通るよう集約し、複数リポジトリ設定時にも更新検知や未決事項の集計が食い違わないよう整合させます。
- 管理画面サーバーの待ち受け設定と許可オリジン設定、利用可能なツール一覧、起動オプションの不足・固定値を解消し、画面表示と実動作が常に一致するようにします。
- 既存の自動テスト群を新設定構造へ適合させ、廃止項目の混入拒否・境界値・異常系・複数リポジトリ横断の検証テストを追加します。

### 未対応時の影響・実害
- 管理画面や設定ファイルで保存先・使用モデル・ポート番号を変更しても、裏側の処理やリアルタイム通知に反映されず、運用者が誤った設定状態のまま自動開発を稼働させるおそれがあります。
- 複数リポジトリを登録した場合、集計先と監視先が分裂して停止や承認待ちを見逃すリスクが残ります。
- 今後の機能改修のたびに二重同期の修正漏れが再発し、保守コストと不具合発生率が増大します。

### 実施による効果
- すべての設定項目に唯一の正本が定まり、設定の片側同期漏れや画面と実動作の食い違いを構造的に排除できます。
- 不正な古い重複キーや範囲外の設定値が混入した場合に起動・読込時点で即座に検出できるため、設定ミスによる静かな誤動作を防止し、自律開発基盤の信頼性と保守性を大幅に高められます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発ハーネス（常駐デーモン・運用監視GUI・レポート/テレメトリ基盤）を保守・運用するリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 後方互換の二重管理同期を維持する代わりに、`scripts/autonomous_config.json` の重複キーを廃止して単一正本（SSOT）スキーマと共通解決窓口へ一本化し、CLI引数・プロバイダ集合・GUI待ち受け設定・許可オリジン・マルチリポジトリ状態監視/集計のすべてを同一の正本から一貫参照したい
- **なぜなら (So that):** 設定無視・片方向同期漏れ・スプリットブレイン（集計元とSSE/ロック/レポート参照元の乖離）・画面表示と実動作の不一致を構造的に根絶し、堅牢かつシンプルな自律開発コーディングエージェントハーネスとするため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **Issue #75 の実コード最新突合と全残存箇所の網羅特定**:
   - 先行改修（`PBI-066` / `PBI-068` 等）で一部解消済みの箇所を整理しつつ、現在も残存する二重管理・スプリットブレイン・ハードコード分散を全件解消する：
     - **残存1（`daemon.*` ↔ `repositories[]` 重複6項目）**: `daemon.github_repo`, `daemon.max_concurrent_issues`, `daemon.active_agent_provider`, `daemon.active_model_name`, `daemon.active_thinking_level`, `daemon.state_file_path`（および未定義 `daemon.stage_agents` のフォールバック参照）。
     - **残存2（全スクリプトの片方向同期・直読み・既定辞書残存）**:
       - `scripts/autonomous_gui_server.py`: `load_gui_config()`（L193-199: `github_repo`/`max_concurrent_issues`/`active_agent_provider`/`state_file_path`）、`fetch_open_pulls_from_github()`（L339）・`fetch_closed_issues_from_github()`（L421）・`fetch_closed_pulls_from_github()`（L539）（いずれも `daemon.github_repo`）、`_get_state_file_signature()`（L866-891）、`get_local_stack_diff_payload()`（L2498-2521）、`execute_local_stack_gui_action()`（L2779）、レポート返答保存処理（L3254）、`_update_repositories_config()`（L3513-3523 片方向同期、L3542-3548 稼働状態確認対象）、HTTPルーター `resolved_state_path`（L3842）。
       - `scripts/autonomous_daemon.py`: `load_autonomous_config()` 不在時既定辞書（L752-797: 重複6キー残存、`gui_server.done_lane_max_items` および `repositories[0].stage_agents` 欠落）、`resolve_agent_cli_executable()`（L887）、`resolve_worker_command_templates()`（L1060, L1063）、`resolve_stage_agent_config()`（L1691-1697, L1748）、L4635、`fetch_open_issues_from_github()`（L5389）、L5920/L5931、L7189/L7234/L7236/L7250/L7255、L9572/L9595/L9622/L9672/L9685/L9735/L9741、`main()`（L10093）。
       - `scripts/daemon_process_manager.py`: `validate_daemon_start_params()`（L218, L241, L303, L311, L317, L323, L344）、`build_daemon_preflight_report()`（L417-419: `active_agent_provider`, `github_repo`）。
       - `scripts/autonomous_dev_loop.py`: `run-daemon`（L2480）、および4スタックサブコマンド `publish-stack` / `restack-stack` / `drop-stack-branch` / `resolve-stack-review`（L2549-2575: `daemon.state_file_path` 直読み）。
       - `scripts/generate_reports.py`: `_load_report_state()`（L116 `daemon.state_file_path` 直読み）。
       - `scripts/raw_telemetry_collector.py`: 設定サマリー抽出（L1176-1184, L1194）および `CHK-03` 3点照合（L2058-2062: `active_model_name`, `active_thinking_level`）。
       - `scripts/sandbox_monitor.py`: `resolve_daemon_pid_lock_path()`（L806-820: `daemon.state_file_path` 直読み）。
     - **残存3（マルチリポジトリのスプリットブレイン）**:
       - `build_dashboard_snapshot()`（`autonomous_gui_server.py` L1551, L1592-1594）は現在 `primary_state` として **`idx == 0`（`repositories[0]` の `state_file_path`）のみ**を採用し、`recent_sandbox_events`（L2147）・`all_reports`（L2164 → `pending_reports_inbox` L2247）・`pending_human_checks`（L2191）・`live_pending_decisions`（L2194）・`stack_head_branch`（L2259）・`published_stack_history_count`（L2260）へ伝播している。
       - 一方 `_get_state_file_signature()`（SSE更新検知）は単一 `daemon.state_file_path` のみを監視するため、2件目以降のリポジトリ更新が SSE 通知されず、`"ALL"` 表示時の未決事項・レポート・サンドボックスイベント集計とも乖離する。
     - **残存4（プロバイダフォールバック集合欠落）**: `scripts/daemon_process_manager.py`（L189-195）のハードコード集合から `hermes`, `pi`, `llama-server` が欠落している問題（正本は `autonomous_daemon.get_default_agent_providers()` の8種）。
     - **残存5（CLI引数パリティ欠落）**: `scripts/autonomous_dev_loop.py` の `run-daemon` サブコマンドに `--no-sync-origin-main` が欠落している問題（`--branch-strategy` は現行コード L2320 に既存確認済み）。
     - **残存6（GUIバインド設定のハードコード分散・`--repo-root` 欠落）**: `scripts/autonomous_gui_server.py`（`create_gui_http_server` L4518-4519, `serve_gui` L4883-4884, `main` L4942-4944）、`scripts/autonomous_dev_loop.py`（`serve-gui` L2344-2346）、`scripts/gui_desktop_launcher.py`（`launch`/`health`/`stop` L855-879、および `health` サブコマンドへの `--repo-root` 引数追加）、`scripts/launch_gui_desktop.ps1`（L15-18）、`scripts/launch_gui_desktop.sh`（L16-18）、`dev.sh`（L51-52）が `gui_server.host` / `gui_server.port` を参照せず `127.0.0.1:8787` 固定となっている問題（なお `dev.ps1` L106-112/L166 は既に明示指定時のみ転送しており変更不要）。
     - **残存7（GUI参照元の重複依存・フォールバック固定値）**: `gui/app.js` の `SCR-012` サマリー表示（L3409-3446）等が `daemon.github_repo` / `daemon.active_*` に依存している問題、および L2142（`${gCfg.host || "127.0.0.1"}:${gCfg.port || 8787}`）・L3429（`"N-Y-Public/marp-slide-mcp"`）のハードコード既定値フォールバック（API未取得時・欠損時は `"-"` 等の非誤認表示へ整理。なお `SCR-012` フォーム自体は `PBI-066` で読み取り専用サマリーへ刷新済み）。
2. **責務分離型SSOTスキーマ（`scripts/autonomous_config.json`）への一本化（後方互換廃止）**:
   - **`daemon` セクション（グローバル動作ポリシー・カタログ専用・8キー）**: `poll_interval_seconds`, `stage_execution_mode`, `branch_strategy`, `sync_origin_main`, `pr_drafts_dir`, `agent_providers`, `worker_commands`, `dod_commands` のみを保持し、上記重複6キー（および `stage_agents`）を完全削除する。
   - **`repositories[]` セクション（リポジトリ固有設定の唯一の正本・10キー）**: `repo_id`, `enabled`, `local_rel_path`, `max_concurrent_issues`, `active_agent_provider`, `model_name`, `thinking_level`, `env_policy`, `state_file_path`, `stage_agents` を唯一の正本とし、1件以上の有効な配列を必須とする。
   - **`gui_server` セクション（GUIサーバー設定の唯一の正本・7キー）**: `host`, `port`, `allowed_origins`, `token_env_var`, `sse_heartbeat_seconds`, `github_cache_ttl_seconds`, `done_lane_max_items` を唯一の正本とする。
   - **廃止重複キー混入時のFail-Fast拒否**: 読込・保存・起動検証時に `daemon` 配下へ廃止済み重複キーが存在する場合はサイレント無視せず `[ERR-VAL-006]` を送出する（`HC-75-01` 案A確定）。
   - **境界値・異常系バリデーションおよび未定義エラー受け皿**:
     - `repositories[]`: 空配列・非配列・辞書以外要素・`repo_id` 形式違反は `[ERR-VAL-006]`。
     - `gui_server.host`: 非文字列・空文字・空白のみ・制御文字/危険文字/スキーム（`://`）混入は `[ERR-VAL-006]`。
     - `gui_server.port`: `bool`・非整数・`<= 0`・`>= 65536` は `[ERR-VAL-006]`（正常境界値 `1`〜`65535`）。
     - `gui_server.allowed_origins`: 未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出し、明示指定時はそのリストを尊重（`autonomous_gui_server.py` L3784-3787 のループバック Host ヘッダ動的許可と整合、`HC-75-03` 案A前提）。
     - `poll_interval_seconds`: `bool`・非数値・`< 5`・`> 3600` は `[ERR-VAL-006]`。
     - `max_concurrent_issues`: `local_stacked` 制約および全有効合算 `1〜10`（既存検証流用）。
     - 不正 JSON / 破損設定ファイルは `[ERR-VAL-006]`、想定外内部例外は `[ERR-SYS-999]`（機密情報・ホスト絶対パスマスク）で受け止める。
3. **共通設定解決モジュール／ヘルパー群への集約（循環importゼロ）**:
   - 標準ライブラリのみに依存する単一の共通設定解決口（新規モジュール `scripts/autonomous_config_ssot.py` 等、詳細構成は Stage B-2/B-3 で確定）へ以下を集約し、`load_autonomous_config()` の既定辞書を含めて全スクリプトのコピペ・独自フォールバックを全廃する：
     - スキーマ検証（上記境界値・廃止キー拒否・`repositories[]` 非空）。
     - 対象リポジトリ解決（`repo_id` 明示一致 → 先頭 `enabled == true` → 先頭要素の単一規則）。
     - `state_file_path` 解決（単一リポジトリ解決および全有効リポジトリの重複排除リスト解決）。
     - `gui_server` バインド設定（`host`, `port`, `allowed_origins`）解決（CLI引数未指定時は設定ファイル正本値を使用）。
     - プロバイダ集合解決（`autonomous_daemon.get_default_agent_providers()` の8種＋設定内 `agent_providers` の単一導出。`daemon_process_manager.py` の欠落ハードコード集合を削除）。
4. **マルチリポジトリ参照・SSE検知・GUI/API契約の一貫化**:
   - `_get_state_file_signature()` は全有効 `repositories[]` の `state_file_path`（重複排除済み）の署名タプルを監視し、いずれかの更新で SSE イベントを発火する。
   - `build_dashboard_snapshot()` は `selected_repo_id` 指定時は対象リポジトリ、`"ALL"` 指定時は全有効リポジトリの `state_file_path` を重複排除して横断集計し、`pending_human_checks` / `live_pending_decisions` / `local_stack` / `pending_reports_inbox` / `recent_sandbox_events` / `stack_head_branch` / `published_stack_history_count` のスプリットブレインを解消する（`HC-75-02` にて確認）。
   - `get_local_stack_diff_payload()`・`execute_local_stack_gui_action()`・レポート返答保存処理・HTTPルーターは共通解決規則で対象リポジトリの `state_file_path` を参照する。
   - `PUT /api/v1/config/repositories` の `daemon.*` 片方向同期処理を削除し、保存後の稼働確認（`daemon_running` / `restart_required`）は全有効リポジトリの `state_file_path`（重複排除済み）のいずれかが稼働中かで判定する（`SHOULD-4`）。`GET /api/v1/config` / `PUT /api/v1/config/repositories` レスポンスと `gui/app.js` を単一正本契約へ統一する（`HC-75-04` にて確認）。
5. **CLI引数パリティ・GUIランチャー設定連携・テスト全面追従**:
   - `scripts/autonomous_dev_loop.py` の `run-daemon` へ `--no-sync-origin-main` を追加する。
   - `autonomous_gui_server.py`、`autonomous_dev_loop.py`（`serve-gui`）、`gui_desktop_launcher.py`（`health` に `--repo-root` を追加、既定は `Path(__file__).resolve().parents[1]`）は `--host` / `--port` の既定値を `None` とし、未指定時は `gui_server.host` / `gui_server.port` を解決する。`scripts/launch_gui_desktop.ps1`・`scripts/launch_gui_desktop.sh`・`dev.sh` もハードコード既定値（`127.0.0.1` / `8787`）を廃止し、明示指定時のみ `--host` / `--port` を渡す（`dev.ps1` は既対応のため変更不要）。
   - `tests/*.py` のうち `autonomous_config.json` / 旧 `daemon.*` キーを参照する全21ファイルを新SSOTスキーマへ更新し、新規の単体・結合・総合テストを追加する。

### 2.2 やらないこと (Out of Scope)
- 旧 `daemon.*` 重複キー（6項目）に対する後方互換レイヤーや双方向同期コードの維持。
- `docker-compose.yml`（L53 `"127.0.0.1:8787:8787"`, L66 `serve-gui --host 0.0.0.0 --port 8787`）の明示ポート上書き動作の変更（Docker起動経路はコンテナ公開ポート固定のため明示上書きを維持、`SHOULD-1` 注記）。
- `scripts/autonomous_daemon.py` L8096 の未定義キー `daemon.max_split_stage_retry` の仕様整理（`docs/backlog/todo/PBI-071_followup_ssot_hardening_from_pbi070.md` へ切り出し済み、`SHOULD-3`）。
- `docs/backlog/todo/PBI-069_followup_ssot_hardening_from_pbi068.md`（`PBI-068` の `SHOULD` 切り出し）および `docs/backlog/todo/PBI-057_*.md` の対応。
- 複数リポジトリを同時に異なる `branch_strategy` で並列実行する新規スケジューラ機能。
- 外部 PyPI / NPM パッケージの新規追加（Python 標準ライブラリ・既存 SPA 資産のみで完結させる）。
- Marp MCP サーバー（`src/`）、スライドテーマ（`themes/`）、PPTX コンバーター（`pptx_converter/`）への変更。

### 2.3 曖昧さ4分類チェック結果
- **【矛盾】1. `daemon.*` と `repositories[]` の重複・片方向同期**: 同一意味の設定が2箇所に存在し、更新口（`_update_repositories_config`）と参照口（SSE・ロック・レポート・テレメトリ・起動バナー・4スタックCLI等）が別々の箇所を読んでいる。→ 後方互換より堅牢・シンプル優先の方針に基づき重複6キーを廃止し `repositories[]` を唯一の正本へ統合する（`HC-75-04`）。
- **【未定義】2. 廃止キーが `autonomous_config.json` に残っていた場合の振る舞い**: サイレント無視か即座にエラー拒否かが未定義。→ `HC-75-01` 案A確定（`[ERR-VAL-006]` Fail-Fast 拒否）。
- **【未定義】3. マルチリポジトリ `"ALL"` 時のGUI集計・SSE監視範囲**: 先頭1件（`idx == 0`）のみか全有効リポジトリ横断かが未定義。→ 全有効リポジトリ横断（重複パス排除・重複排除）を推奨（`HC-75-02`）。
- **【未定義】4. `gui_server.port`/`host` 変更時の `allowed_origins` 整合規則**: ポートのみ変更した場合に `allowed_origins` が旧 `8787` のまま残る問題。→ 未指定時は自動導出、明示指定時は尊重を推奨（`HC-75-03`）。
- **【暗黙】5. `gui_server.host` のセキュリティ制約および `docker-compose.yml` 固定上書き**: 非ループバックアドレス指定や Docker 公開ポート固定との関係を明確化（`host` は非空・危険文字/スキームなし、既定 `127.0.0.1` 維持、Docker経路は明示上書き維持）。
- **【多義】6. Issue #75 起票時の行番号・一部既修正項目**: `PBI-066` / `PBI-068` で既に変更された箇所（`validate_daemon_start_params` のAI上書き廃止、`SCR-012` のサマリー化、`run-daemon` の `--branch-strategy` 追加、`dev.ps1` の明示転送化）が含まれるため、最新実コード上の残存箇所を2.1節へ全件明記し誤認を排除した。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD 決定記録）
> Stage A 独立再レビュー（`REV-PBI-070-SA-R2`）後、メンテナー（`ROLE-MAINTAINER`）が全4件を案Aで承認し Stage B 着手を許可した。未決の `HUMAN-CHECK` および未承認の `ASM-*` は 0 件。

| 管理ID | 確定決定 | 確定内容 |
| :--- | :--- | :--- |
| **`HC-75-01`** | **案A 確定**（`ASM-001` 承認済み） | `daemon` 配下へ廃止済み重複6キー（および `stage_agents`）が混入していた場合は `[ERR-VAL-006]` で即座に Fail-Fast 拒否する。 |
| **`HC-75-02`** | **案A 確定** | 複数リポジトリ登録時（`repo_id="ALL"`）は全有効 `repositories[]` の `state_file_path` を重複排除して SSE・未決HC・ライブ未決・レポート・サンドボックスイベント・スタック情報を横断監視・集計する。 |
| **`HC-75-03`** | **案A 確定** | `gui_server.allowed_origins` 未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出し、明示指定時はそのリストを尊重する（`autonomous_gui_server.py` のループバック Host 動的許可と整合）。 |
| **`HC-75-04`** | **案A 確定** | 設定JSON（`scripts/autonomous_config.json`）および API レスポンス（`GET /api/v1/config` / `PUT /api/v1/config/repositories`）双方の `daemon` から6重複キーを完全除去し、`repositories[]` のみ正本として返す。 |

- **`SHOULD-3`（バックログ切り出し済み）**: `scripts/autonomous_daemon.py` L8096 の未定義キー `daemon.max_split_stage_retry` 参照の整理、および `REV-PBI-070-SB-01` の `SHOULD-1`〜`SHOULD-4` は `docs/backlog/todo/PBI-071_followup_ssot_hardening_from_pbi070.md` へ切り出し済み。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json`（および `load_autonomous_config()` の不在時既定辞書）が新SSOTスキーマ（`daemon` に重複6キーおよび `stage_agents` を含まず、`gui_server.done_lane_max_items`・`repositories[0].stage_agents` を備える）である状態, When 設定読込・`validate_daemon_start_params`・`PUT /api/v1/config/repositories` を実行したとき, Then 重複キーが存在しない状態で正常終了し、`daemon` 配下に1つでも廃止済み重複キー（`github_repo`, `max_concurrent_issues`, `active_agent_provider`, `active_model_name`, `active_thinking_level`, `state_file_path`, `stage_agents`）を混入した設定を読込/保存/検証したときは `[ERR-VAL-006]` で拒否されること（`HC-75-01` 案A前提）。
- [x] **AC-2:** Given `repositories[]` にカスタム `state_file_path`・`model_name`・`thinking_level`・`stage_agents`・`env_policy` を設定した状態, When `validate_daemon_start_params`・`build_daemon_preflight_report`・`run_master_orchestrator_daemon`（起動オプション/ロック/バナー）・`autonomous_dev_loop.py` の `run-daemon` および4スタックサブコマンド（`publish-stack` / `restack-stack` / `drop-stack-branch` / `resolve-stack-review`）・`generate_reports`・`raw_telemetry_collector`（設定抽出・`CHK-03`）・`sandbox_monitor.resolve_daemon_pid_lock_path`・`execute_local_stack_gui_action` を実行したとき, Then すべての経路が同一の共通解決関数を通じて `repositories[]` の正本値を一致参照し、`daemon.*` への片方向同期処理なしで動作すること。
- [x] **AC-3:** Given `repositories[]` に異なる `state_file_path` を持つ2件以上の有効リポジトリが登録された状態, When 2件目の状態ファイルにのみ変更（未解消 `human_check_items` / `local_stack` / サンドボックス監査イベント追加等）を加えたとき, Then `_get_state_file_signature()` の署名が変化して SSE 通知対象となり、`build_dashboard_snapshot()`（`repo_id="ALL"` および2件目指定時）が2件目の未決事項・レポート状態・`recent_sandbox_events`・`stack_head_branch`・`published_stack_history_count`・`local_stack` を漏れなく反映すること（`HC-75-02` 案A前提）。
- [x] **AC-4:** Given `scripts/daemon_process_manager.py` の `agent_providers` フォールバック経路（設定内 `agent_providers` が空または欠落した一時設定）, When 登録済み8プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `hermes`, `pi`, `llama-server`, `local-llm`, `custom`）を検証したとき, Then 全8プロバイダが単一の正本カタログ関数から導出されてすべて有効と判定され、ハードコード欠落による誤拒否が発生しないこと。
- [x] **AC-5:** Given `scripts/autonomous_dev_loop.py` の `run-daemon` サブコマンド, When `--branch-strategy current_branch --no-sync-origin-main` を指定して引数解析および `run_master_orchestrator_daemon` 呼び出しを実行したとき, Then `autonomous_daemon.py` と同一の意味で `branch_strategy="current_branch"` および `sync_origin_main=False` が渡されること（未指定時は設定ファイル正本値参照のため `None` が渡されること）。
- [x] **AC-6:** Given `scripts/autonomous_config.json` の `gui_server.host` / `gui_server.port` を既定以外（例: `port: 8999`、境界正常値 `1` / `65535`）へ変更し、`allowed_origins` を未指定または明示指定した状態, When CLI 引数 `--host` / `--port` 未指定で `autonomous_gui_server.py`（`create_gui_http_server` / `serve_gui` / `main`）・`autonomous_dev_loop.py serve-gui`・`gui_desktop_launcher.py`（`launch` / `health`［`--repo-root` 対応］ / `stop`）・`launch_gui_desktop.ps1` / `launch_gui_desktop.sh` / `dev.sh` のバインド設定解決を実行したとき, Then すべてが `gui_server.host` / `gui_server.port` を使用して `gui/app.js` の表示値と一致し、`allowed_origins` 未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）が自動導出され、明示指定時はそのリストが尊重されること（`HC-75-03` 案A前提）。
- [x] **AC-7:** Given 設定検証・`PUT /api/v1/config/repositories`・`GET /api/v1/config` を呼び出す状態, When (a) 空 `repositories[]`・不正 `gui_server.host`（空文字/空白/非文字列/スキーム混入）・`gui_server.port` 異常値（`0`, `-1`, `65536`, `bool`, 非整数）・`poll_interval_seconds` 異常値（`4`, `3601`, `bool`, 非数値）・不正 JSON 構文を送信したとき, (b) 処理中に想定外内部例外が発生したとき, (c) 正常保存（複数リポジトリで2件目のみ稼働中を含む）および `gui/app.js` の `SCR-011`/`SCR-012` サマリー描画を実行したとき, Then (a) は `[ERR-VAL-006]`（HTTP 400）で拒否されて設定ファイルが変更されず、(b) は機密情報・ホスト絶対パスをマスクした `[ERR-SYS-999]`（HTTP 500）で応答され、(c) は設定JSONおよび API レスポンスの `daemon` に重複6キーが存在せず、2件目稼働時も `daemon_running=true` / `restart_required=true` が返却され、`SCR-011`/`SCR-012` が `repositories[]` 正本かつ欠損時非誤認表示で描画されること（`HC-75-04` 案A前提・`SHOULD-2`/`SHOULD-4` 反映）。
- [x] **AC-8:** Given PBI-070 の設計書差分・全行直上平易コメント規則準拠実装・既存21テストファイルの新スキーマ追従・新規回帰テスト・RTM更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`, `REQ-FNC-016`）
  - 基本設計: `docs/02_basic_design/02_functional_specification.md`, `03_external_interface_specification.md`（`EXT-CLI-005`, `EXT-CLI-006`, `EXT-AUT-004`, `EXT-AUT-005`, `ERR-VAL-006`, `ERR-SYS-999`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`（`MOD-AUT-001`, `MOD-AUT-002`）, `02_internal_interface_specification.md`, `03_program_specification.md`, `05_file_format_specification.md`（`DAT-FIL-005`）, `06_data_structure_specification.md`, `07_screen_specification.md`（`SCR-011`, `SCR-012`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **影響するソースコード・設定・スクリプト・テスト:**
  - 設定: `scripts/autonomous_config.json`
  - Python: `scripts/autonomous_daemon.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_gui_server.py`, `scripts/autonomous_dev_loop.py`, `scripts/generate_reports.py`, `scripts/raw_telemetry_collector.py`, `scripts/sandbox_monitor.py`, `scripts/gui_desktop_launcher.py`（＋共通SSOT設定解決モジュール新設可否を Stage B-2 で確定）
  - SPA / 起動スクリプト: `gui/app.js`, `scripts/launch_gui_desktop.ps1`, `scripts/launch_gui_desktop.sh`, `dev.sh`（確認済み・変更不要: `dev.ps1`, `docker-compose.yml`）
  - テスト: `autonomous_config.json` / 旧 `daemon.*` 参照の `tests/*.py` 全21ファイル＋新規テスト
- **DB/外部IF変更の有無:** `scripts/autonomous_config.json`（`DAT-FIL-005`）から `daemon.*` 重複6キーを削除する破壊的スキーマ整理（後方互換廃止）。`GET /api/v1/config` / `PUT /api/v1/config/repositories`（`EXT-AUT-004`）レスポンスおよび `run-daemon` CLI（`--no-sync-origin-main` 追加）・`serve-gui` / `gui_desktop_launcher.py` CLI（`--host`/`--port` 既定 `None` 化、`health` に `--repo-root` 追加）を更新する。Marp MCP ツール（`src/`）・テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC35`, `REQ-FNC-014-AC24`, `REQ-FNC-015-AC13`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`（`PRG-AUT-010`, `FN-AUT-199`〜`204`, `INT-AUT-199`〜`204`, `DAT-FIL-005`）
- **追加・更新したテストID:** `TEST-ST-057`, `TEST-ST-058`（`[B1-Req]`）、`TEST-IT-044`, `TEST-IT-045`, `TEST-IT-046`（`[B2-Arch]`）、`TEST-UT-056`, `TEST-UT-057`（`[B3-Detail]`）
