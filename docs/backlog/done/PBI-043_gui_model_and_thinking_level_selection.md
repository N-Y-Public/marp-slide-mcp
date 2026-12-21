---
pbi_id: "PBI-043"
title: "24H365D運用監視GUIおよびデーモン実行基盤へのAIモデル・思考レベル選択機能の追加"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [37]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-020", "TEST-IT-016", "TEST-ST-028"]
---

# [PBI-043] 24H365D運用監視GUIおよびデーモン実行基盤へのAIモデル・思考レベル選択機能の追加

> 関連 GitHub Issue: [#37 - feat: 24時間365日開発のGUIにおいて、使用するAIのモデルを選べるようにする。](https://github.com/N-Y-Public/marp-slide-mcp/issues/37)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 監視画面からは実行ツール種別しか選べず、案件の難易度に応じた使用モデルや思考の深さを切り替えられなかった。

### 作業内容
- 監視画面の設定欄から対応モデルと思考レベルを選択・保存し、実行基盤と作業中表示へ反映する機能を追加する。

### 未対応時の影響・実害
- 難易度に見合わない過剰消費や能力不足が起き、運用効率とコスト最適化を両立できない。

### 実施による効果
- 画面操作だけで品質とコストに応じたモデルと思考の深さを柔軟に切り替えられる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** GUIを使用して24H365D自律開発を運用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 24H365D運用監視GUIのデーモン起動設定（`SCR-012-C03`）および監視リポジトリ設定（`SCR-011-C02`）において、選択したCLIエージェントプロバイダに対応するAI `モデル`（例: `Gemini 4 Neon`, `Orchestrator Gemini 4 Carbon`, `Claude Opus`）および `思考レベル`（`default`, `low`, `medium`, `high`, `xhigh`, `max`）を選択し、デーモンプロセスと各ワーカーCLIへ安全に引き渡してカンバン上でも実運用モデル・思考レベルを可視化したい
- **なぜなら (So that):** 現行GUIではCLIエージェントプロバイダのみ選択可能であり、タスクの難易度・コスト・推論深度に応じたモデルおよび思考レベルの切り替えをGUI上で完結できず、また `repositories[].model_name` も固定値のまま編集不能となっているため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - 現在の `SCR-012-C03`（`#daemon-start-form`）には `CLIエージェントプロバイダ`（`#daemon-opt-provider`）の選択肢のみが存在し、使用するモデル名および思考レベルを指定するUI要素・APIパラメータ・デーモンCLI引数が実装されていない。
   - `scripts/autonomous_config.json` の `daemon.agent_providers` にはプロバイダごとのコマンドテンプレートのみが定義され、利用可能モデル一覧・対応思考レベル一覧・CLIフラグ書式のカタログが存在しない。
   - `SCR-011-C02`（監視リポジトリ設定カード）でも `active_agent_provider` のみ編集でき、`model_name`（既定 `"Gemini 3.8"` 固定）および `thinking_level` を設定画面から変更できない。
2. **実害:**
   - メンテナーがGUIから高推論モデル（例: `Gemini 4 Carbon` / `high`）や軽量高速モデル（例: `Gemini 4 Hydrogen` / `low`）を切り替えて24H365Dデーモンを起動できず、プロバイダのCLI既定値に固定される。
   - カンバンカード（`SCR-008-C06`）に表示されるモデル情報も実起動構成の思考レベルを反映できない。
3. **どう直すか（対応方針）:**
   - ① `scripts/autonomous_config.json` の `daemon.agent_providers` と `scripts/autonomous_daemon.py` の `get_default_agent_providers()` にプロバイダ別モデル・思考レベルカタログおよびフラグテンプレートをSSOT同期定義する。
   - ② `scripts/autonomous_daemon.py` に `--model-name`・`--thinking-level` 引数（および環境変数 `AUTONOMOUS_MODEL_NAME`・`AUTONOMOUS_THINKING_LEVEL` フォールバック）を追加し、ワーカーCLIコマンド展開とテレメトリ記録へ伝播する。
   - ③ `scripts/daemon_process_manager.py` と `scripts/autonomous_gui_server.py` にホワイトリスト検証、プリフライトカタログ配信、`GET /api/v1/config` / `PUT /api/v1/config/repositories` 拡張を実装する。
   - ④ `gui/index.html`・`gui/app.js`・`gui/styles.css` の `SCR-012-C03` および `SCR-011-C02` にプロバイダ連動のモデル・思考レベル選択UIを追加し、`SCR-008-C06` へ反映する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. プロバイダ別モデル・思考レベルカタログのSSOT定義（`scripts/autonomous_config.json`, `scripts/autonomous_daemon.py`）:**
  - `daemon.agent_providers.<provider>` および `get_default_agent_providers()`（`FN-AUT-023`）の双方へ完全同期したモデル・思考レベルカタログ定義（`default_model`, `default_thinking_level`, `model_flag_template`, `thinking_level_flag_template`, `models[]`［各要素: `id`, `display_name`, `thinking_levels`, `default_thinking_level`］）を追加する。
  - 初期カタログ定義を以下の通り確定する：
    - `antigravity`: `""`（CLI既定モデル）, `gemini-4-neon`（`Gemini 4 Neon`）, `gemini-4-carbon`（`Gemini 4 Carbon`）, `gemini-4-hydrogen`（`Gemini 4 Hydrogen`）, `Orchestrator (Gemini 4 Neon)`（`Orchestrator Gemini 4 Neon`）, `Orchestrator (Gemini 4 Carbon)`（`Orchestrator Gemini 4 Carbon`）。思考レベルはモデルごとに `default` / `low` / `medium` / `high` / `xhigh`（CLI既定時は `max` を含む）。フラグテンプレートは `model_flag_template: "--model \"{model_name}\""`・`thinking_level_flag_template: "--effort \"{thinking_level}\""`。
    - `claude-code`: `""`（CLI既定モデル）, `sonnet`（`Claude Sonnet`）, `opus`（`Claude Opus`）, `haiku`（`Claude Haiku`）。思考レベルは `default` / `low` / `medium` / `high` / `xhigh` / `max`（`haiku` は `high` まで）。フラグテンプレートは `model_flag_template: "--model \"{model_name}\""`・`thinking_level_flag_template: "--effort \"{thinking_level}\""`。
    - `github-copilot`: `""`（CLI既定モデル）, `claude-sonnet-4`（`Claude Sonnet 4`）, `gpt-5`（`GPT-5`）, `gemini-2.5-pro`（`Gemini 2.5 Pro`）。思考レベルは `["default"]`（非対応のため既定固定）。フラグテンプレートは `model_flag_template: "--model \"{model_name}\""`・`thinking_level_flag_template: ""`。
    - `local-llm`: `codellama`（`CodeLlama (既定)`）, `qwen2.5-coder`（`Qwen 2.5 Coder`）, `deepseek-r1`（`DeepSeek-R1`）。思考レベルは `["default"]`（非対応のため既定固定）。`worker_commands` 内の固定文字列 `codellama` を選択モデル名展開（未指定時は `codellama`）へ置換する。
    - `custom`: `""`（`カスタム設定既定`）, 思考レベル `["default", "low", "medium", "high", "xhigh", "max"]`。フラグテンプレートは `""` とし、環境変数およびテンプレートプレースホルダ経由でユーザーカスタムコマンドから参照可能とする。
  - `daemon` セクションに既定値 `active_model_name`（既定 `""`）・`active_thinking_level`（既定 `"default"`）を追加し、`repositories[]` エントリに `thinking_level`（既定 `"default"`）を追加する（既存キー不在時の後方互換を維持）。
- **2. デーモンCLI・ステートレスワーカーへのモデル・思考レベル伝播（`scripts/autonomous_daemon.py`）:**
  - `main()` に `--model-name`（未指定時は環境変数 `AUTONOMOUS_MODEL_NAME` 参照）および `--thinking-level`（未指定時は環境変数 `AUTONOMOUS_THINKING_LEVEL` 参照）引数を追加し、`run_master_orchestrator_daemon()`・`execute_master_daemon_cycle()`・`execute_stateless_worker_stage()` へ伝播する。
  - `worker_commands` 展開時に `{model_args}`・`{thinking_args}`・`{model_name}`・`{thinking_level}` プレースホルダを展開し、サブプロセス環境変数に `AUTONOMOUS_MODEL_NAME`・`AUTONOMOUS_THINKING_LEVEL` を設定する。モデル未指定（`""`）または思考レベル `"default"` の場合は対応フラグを付加せず、余分な連続空白も残さない。
  - デーモン起動バナーログ、`active_sessions` チェックポイント、および `worker_history` へ選択モデル名と `thinking_level` を記録する。
- **3. ホワイトリスト検証・プリフライトカタログ配信・API拡張（`scripts/daemon_process_manager.py`, `scripts/autonomous_gui_server.py`）:**
  - `validate_daemon_start_params()`（`FN-AUT-087`）の `allowed_keys` に `"model_name"` と `"thinking_level"` を追加し、選択中プロバイダのカタログ登録値（および `custom` の空文字許可範囲）のみを通過させるホワイトリスト検証を実装する。未登録モデル・未対応思考レベル・シェルメタ文字・クォート混入は `ValueError [ERR-VAL-006]` で拒否する。
  - `start_managed_daemon()`（`FN-AUT-090`）で `shell=False` のコマンド引数配列へ `--model-name`・`--thinking-level` を安全に付与し、`started_options`・PIDロックファイル・起動ログへ記録する。
  - `build_daemon_preflight_report()`（`FN-AUT-088`）の応答へ `provider_catalog`（全プロバイダのモデル・思考レベル選択肢と既定値）を含め、`GET /api/v1/daemon/status` の任意クエリ `?provider=<provider>` にも対応してプロバイダ切替時のプリフライト再診断を可能にする。
  - `GET /api/v1/config` に `agent_providers_catalog` を含め、`PUT /api/v1/config/repositories` でリポジトリごとの `model_name`・`thinking_level`（ホワイトリスト検証付き、既存設定互換）を保存・反映できるようにする。また、`build_dashboard_snapshot()` が生成する `SCR-008` カンバンカードのモデル表示へ思考レベル（`"default"` 以外の場合、例: `Gemini 4 Neon · medium`）を反映する。
- **4. 監視GUIフロントエンド拡張（`gui/index.html`, `gui/app.js`, `gui/styles.css`）:**
  - `SCR-012-C03`（`#daemon-start-form`）の `CLIエージェントプロバイダ`（`#daemon-opt-provider`）に続けて、`モデル`（`#daemon-opt-model`）および `思考レベル`（`#daemon-opt-thinking`）のセレクトボックスを追加する。
  - プロバイダ切替時に対象プロバイダのモデル一覧へ動的連動し、モデル切替時に対象モデルの対応思考レベル一覧へ動的連動する（思考レベルが `["default"]` のみの場合は「CLI既定（非対応）」を表示して選択制御を明確化する）。プロバイダ切替時にプリフライト情報も連動更新する。
  - デーモン稼働中・再接続時に `started_options.model_name` / `started_options.thinking_level` をフォームへ復元表示し、`POST /api/v1/daemon/start` 送信ペイロードへ `model_name`・`thinking_level` を含める。
  - `SCR-011-C02`（監視リポジトリ設定カード）にもプロバイダ連動のモデル・思考レベル選択を追加し、設定保存（`PUT /api/v1/config/repositories`）へ連動させる。
- **5. 設計図書・回帰テスト・RTMの差分更新（Stage B 実施対象）:**
  - 要件定義書（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`）・方式設計書（`EXT-AUT-004`, `EXT-AUT-005`）・詳細設計書（`02_internal_interface_specification.md`, `03_program_specification.md`, `05_file_format_specification.md`, `06_data_structure_specification.md`, `07_screen_specification.md`）・テスト仕様書・テスト成績書・RTM を差分更新し、単体・結合・総合テストを追加する。

### 2.2 やらないこと (Out of Scope)
- MCPサーバー本体（`src/`）、PPTXコンバーター（`pptx_converter/`）、Marpテーマ（`themes/`）への変更。
- 起動時に外部CLI（`agy models` や `ollama list`）を実行してモデル一覧を動的取得する機能（オフライン環境およびテスト決定論性確保のため `autonomous_config.json` カタログを唯一の正本とする）。
- Stage A と Stage B で個別のモデル・思考レベルを割り当てる工程別モデル指定機能（本PBIではデーモン起動単位およびリポジトリ設定単位での1組のモデル・思考レベル指定を対象とし、工程別割り当ては別PBIとする）。
- 新規サードパーティPythonパッケージやNPMパッケージの導入（Python標準ライブラリおよび素のHTML/CSS/JSのみで実装）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. 思考レベルの許容値集合を `default`, `low`, `medium`, `high`, `xhigh`, `max` の6段階（空文字は `"default"` に正規化）として定義する。
  2. モデル未指定（`""`）および思考レベル `"default"` 時はCLIコマンドへ `--model` / `--effort` フラグを付加しない（ただし `local-llm` は既定モデル `codellama` を適用する）仕様として確定する。
  3. プロバイダ別のCLIフラグ生成規則を、`antigravity` / `claude-code` は `--model "{model_name}"` および `--effort "{thinking_level}"`、`github-copilot` は `--model "{model_name}"`（思考レベル未付与）、`local-llm` は `run {model_name}`、`custom` は環境変数およびテンプレートプレースホルダ参照として確定する。
- **【多義】**:
  - 「GUIでモデルと思考レベルを選択可能とする」の対象範囲を、デーモン起動設定フォーム（`SCR-012-C03`）を主対象としつつ、設定一貫性とカンバン可視化のため運用設定ドロワー（`SCR-011-C02`）およびIssueカード表示（`SCR-008-C06`）まで含めて一意に確定する。
- **【暗黙】**:
  1. 将来の新モデル追加時にソースコード改変を不要とするため、`scripts/autonomous_config.json` の `daemon.agent_providers.<provider>.models[]` を唯一のカタログ正本とし、GUI表示とバックエンドのホワイトリスト検証の双方で同カタログを参照する。
  2. 既存の `model_name` / `thinking_level` 未指定のAPIリクエスト、CLI起動コマンド、および旧形式 `autonomous_config.json`（`thinking_level` キー欠如）との100%後方互換性を維持する。
  3. モデル名・思考レベルに対するコマンドインジェクション対策として、`validate_daemon_start_params()` および `PUT /api/v1/config/repositories` でカタログホワイトリスト検証とシェルメタ文字・クォート拒否（`ERR-VAL-006`）を実施する。
- **【矛盾】**:
  - 既存の `autonomous_config.json` の `repositories[0].model_name` に `"Gemini 3.8"` が固定記載されていたが、`SCR-011` 上に編集UIがなく、デーモン起動時の選択プロバイダとも連動していなかった不整合を、カタログベースの選択UIおよび起動オプション優先テレメトリ反映により解消する（既存テストの `"Gemini 3.8"` フィクスチャ互換は維持する）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` および `scripts/autonomous_daemon.py` の `get_default_agent_providers()` に各プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`, `custom`）のモデル・思考レベルカタログが定義された状態, When `resolve_worker_command_templates()` および `execute_stateless_worker_stage()` をモデル・思考レベル指定あり（例: `antigravity` + `gemini-4-neon` + `medium`、`antigravity` + `Orchestrator (Gemini 4 Carbon)` + `high`、`claude-code` + `opus` + `xhigh`、`local-llm` + `qwen2.5-coder`）および指定なし（`""` / `"default"`）で実行したとき, Then JSON定義と `get_default_agent_providers()` のカタログが完全一致し、指定あり時はプロバイダ固有の `--model` / `--effort` またはサブコマンド引数へ安全に展開され、未指定・`default` 時は余分なフラグと連続空白が付与されず既存互換を保つこと。
- [x] **AC-2:** Given `scripts/daemon_process_manager.py` の `validate_daemon_start_params()` / `start_managed_daemon()` および `POST /api/v1/daemon/start` エンドポイントが稼働している状態, When カタログ登録済みの `model_name`・`thinking_level` を指定して起動要求を送った場合と、未登録モデル名・非対応思考レベル・シェルメタ文字を含む不正値を送った場合, Then 正常系はホワイトリスト検証を通過して `shell=False` の `--model-name`・`--thinking-level` 引数でデーモンを起動し `started_options` に記録され、不正入力時は HTTP `400`（`ERR-VAL-006`）で遮断されること。
- [x] **AC-3:** Given `GET /api/v1/daemon/status`（任意 `?provider=` クエリ含む）、`GET /api/v1/config`、および `PUT /api/v1/config/repositories` が稼働している状態, When カタログ取得・プロバイダ別プリフライト照会・リポジトリ設定の `model_name` / `thinking_level` 更新、および `build_dashboard_snapshot()` によるカンバン生成を実行したとき, Then 全プロバイダのモデル・思考レベル選択肢を含む `provider_catalog` / `agent_providers_catalog` が返却され、有効な更新値が永続化されてカンバンカードにモデル名・思考レベル（`"default"` 以外時）が反映され、応答およびログにホスト絶対パス・認証情報が 0 件であること。
- [x] **AC-4:** Given 監視GUI（`gui/index.html`, `gui/app.js`, `gui/styles.css`）の `SCR-012-C03` および `SCR-011-C02` が読み込まれた状態, When プロバイダ選択（`#daemon-opt-provider`）およびモデル選択（`#daemon-opt-model`）を切り替えたとき、非対応プロバイダを選択したとき、ならびに起動フォームを送信したとき, Then `#daemon-opt-model` の選択肢がプロバイダ固有モデルへ動的連動し、`#daemon-opt-thinking` の選択肢がモデルの対応思考レベルへ動的連動（非対応時は `default` 固定）し、起動時の `POST /api/v1/daemon/start` ペイロードへ `model_name` と `thinking_level` が含まれ、稼働中ステータス再読込時にも選択値が復元されること。
- [x] **AC-5:** Given `scripts/autonomous_daemon.py` を `--model-name`・`--thinking-level` CLI引数または環境変数 `AUTONOMOUS_MODEL_NAME`・`AUTONOMOUS_THINKING_LEVEL` で起動した状態, When `run_master_orchestrator_daemon()` の1サイクルを実行したとき, Then 起動バナーログ・`active_sessions`・`worker_history` に指定モデル名と `thinking_level` が正確に記録され、ワーカー実行時の環境変数およびコマンドテンプレートへ伝播されること。
- [x] **AC-6:** Given `PBI-043` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Dockerコンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存および追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015` / `MOD-AUT-001`, `MOD-AUT-002` / `EXT-AUT-004`, `EXT-AUT-005` / `SCR-008`, `SCR-011`, `SCR-012` / `DAT-FIL-005`, `DAT-FIL-007`, `DAT-TYP-013`, `DAT-TYP-016`, `DAT-TYP-017`, `DAT-TYP-018` / `PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-006`, `PRG-AUT-007`
- **変更対象ファイル候補（Stage B）:** `scripts/autonomous_config.json`, `scripts/autonomous_daemon.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_gui_server.py`, `gui/index.html`, `gui/app.js`, `gui/styles.css`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`, `tests/test_gui_desktop_launcher_and_daemon_control.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/02_basic_design/03_external_interface_specification.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/05_file_format_specification.md`, `docs/03_detail_design/06_data_structure_specification.md`, `docs/03_detail_design/07_screen_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** あり（`EXT-AUT-004`: `GET /api/v1/config` への `agent_providers_catalog` 追加および `PUT /api/v1/config/repositories` の `thinking_level` 対応；`EXT-AUT-005`: `GET /api/v1/daemon/status` の任意 `?provider=` クエリおよび `preflight.provider_catalog` 追加、`POST /api/v1/daemon/start` の任意 `model_name` / `thinking_level` 追加；`autonomous_daemon.py` CLI の `--model-name` / `--thinking-level` 追加。すべて後方互換の拡張であり既存API・CLI契約を破壊しない）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC12` 追加）、`REQ-FNC-014`（`REQ-FNC-014-AC11` 追加）、`REQ-FNC-015`（`REQ-FNC-015-AC08` 追加）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `EXT-CLI-005`, `EXT-AUT-004`, `EXT-AUT-005`, `DAT-FIL-005`, `DAT-FIL-007`, `DAT-FIL-009`, `DAT-TYP-013`, `DAT-TYP-016`, `DAT-TYP-017`, `DAT-TYP-018`, `SCR-008`（`SCR-008-C06`）, `SCR-011`（`SCR-011-C02`）, `SCR-012`（`SCR-012-C03`）, `PRG-AUT-003`（`FN-AUT-006`, `FN-AUT-007`, `FN-AUT-023`, `FN-AUT-039`, `FN-AUT-040`, `FN-AUT-106`, `FN-AUT-118`〜`120` / `INT-AUT-003`, `019`, `035`, `037`, `106`, `118`〜`120`）, `PRG-AUT-004`（`FN-AUT-008`, `FN-AUT-010`, `FN-AUT-042`, `FN-AUT-053` / `INT-AUT-040`, `051`, `055`）, `PRG-AUT-006`（`FN-AUT-072`, `FN-AUT-079`, `FN-AUT-080`, `FN-AUT-085`, `FN-AUT-086`, `FN-AUT-100`, `FN-AUT-101`, `FN-AUT-121`〜`122` / `INT-AUT-072`, `079`, `080`, `085`, `086`, `100`, `101`, `121`〜`122`）, `PRG-AUT-007`（`FN-AUT-087`〜`090` / `INT-AUT-087`〜`090`）
- **追加・更新したテストID:** `TEST-UT-020`（`TRS-UT-020-R01`）, `TEST-IT-016`（`TRS-IT-016-R01`）, `TEST-ST-028`（`TRS-ST-028-R01`）
- **実施記録:** Stage A `[A-Plan]` 独立レビュー PASS 後に人間承認受領 → Stage B `[B1-Req]`〜`[B4-Impl]`（5プロバイダカタログ・CLI展開・API検証・SCR-012/SCR-011/SCR-008 UI実装）および `[B5-Test]`（新規テスト 5/5 PASS・仕様書/成績書更新）完了。
