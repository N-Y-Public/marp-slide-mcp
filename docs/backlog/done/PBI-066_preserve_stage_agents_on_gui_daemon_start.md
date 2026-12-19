---
pbi_id: "PBI-066"
title: "GUI(SCR-012)からのデーモン起動時における9工程ハイブリッド設定(stage_agents)の保持および無言上書き防止"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [72]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-054", "TEST-IT-041", "TEST-UT-050", "TEST-UT-051"]
---

# [PBI-066] GUI(SCR-012)からのデーモン起動時における9工程ハイブリッド設定(stage_agents)の保持および無言上書き防止

> 関連 GitHub Issue: [#72 - fix: GUI(SCR-012)からのデーモン起動時に9工程ハイブリッド設定(stage_agents)が常に無言上書き・無効化されるバグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/72)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 運用設定画面では、設計や実装・検証といった作業工程ごとに異なる AI を使い分ける「9 工程ハイブリッド設定」を保存して利用できるようになっています。
- しかし、起動・終了管理画面から自動開発を開始すると、裏側の起動処理が「既定の単一 AI と標準の思考レベルを使う」という指定を毎回自動的に補完して本体へ渡してしまいます。
- さらに、本体側の各工程を実行する仕組みでも、事前に既定 AI 向けの実行テンプレートを全工程へ引き渡してしまう経路があり、工程別に異なる AI や直接通信方式を選んでも反映されない不整合が残っています。

### 作業内容
- 画面や運用管理用の起動口から自動開発を開始する際は、AI や思考レベルの上書き指定自体を受け付けない方針へ一本化し、運用設定画面で保存した設定ファイルを唯一の正本として参照し、9 工程ハイブリッド設定がそのまま有効になるよう起動処理を修正します。
- 自動開発本体の各工程実行処理でも、既定 AI 向けの実行方法を全工程へ強制引き渡しせず、工程ごとに解決された AI と通信方式が正しく選ばれるよう見直します。
- 起動前チェック表示では実際に各工程で使用するすべての AI 環境の準備状況をまとめて確認できるようにし、設定概要欄でも工程別ハイブリッド設定が有効である旨を把握できるようにした上で、再発防止の回帰テストを追加します。

### 未対応時の影響・実害
- 開発者が工程ごとに最適な AI（計画は高精度モデル、実装や検証は軽量モデル等）を設定・保存しても、管理画面から起動した瞬間に全工程が単一 AI へ強制統一され、期待した品質・速度・コスト最適化が得られません。
- 設定画面では工程別設定が保存されているのに実際の動作には反映されないため、設定と実稼働の食い違いに気づきにくい運用上の混乱を引き起こします。

### 実施による効果
- 管理画面から自動開発を起動した場合でも、保存された 9 工程ハイブリッド設定が各工程へ確実に適用され、設定どおりの AI 割り当てと通信方式で稼働するようになります。
- 起動前チェックが実使用 AI すべてを対象に判定するようになり、設定と準備状況の食い違いや意図しない上書きの再発を構造的に防止できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 運用監視 GUI（`SCR-011` / `SCR-012`）を用いて 24H365D 自律開発デーモンを設定・起動・運用するリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):**
  1. `SCR-011` で設定・保存した `scripts/autonomous_config.json` の `repositories[].stage_agents`（9 工程ハイブリッド設定）を唯一の正本（SSOT）とし、`SCR-012` からの起動口（`POST /api/v1/daemon/start` / `start_managed_daemon()`）からプロバイダ・モデル・思考レベルの上書き受付自体を廃止して、無言上書きが構造的に起きないようにしたい
  2. `SCR-012` の読み取り専用サマリー上で `stage_agents` の適用状態（設定済み工程数・使用プロバイダ概要）を確認し、起動前プリフライト診断でも実際に全工程で使用されるユニークなプロバイダ集合を一括検査したい
  3. 開発者向け CLI 直接実行（`autonomous_daemon.py` の `--agent-provider` / `--model-name` / `--thinking-level`）と環境変数上書き（`AUTONOMOUS_AGENT_PROVIDER` 等）の一貫性を保ち、各種異常系受け皿（`[ERR-VAL-006]`, `[ERR-VAL-007]`, `[ERR-ENV-004]`, `[ERR-SYS-999]`）を徹底したい
- **なぜなら (So that):** `PBI-063` で確立した「`scripts/autonomous_config.json` を唯一の正本設定入力ファイルとする」設計を完全に貫徹し、`PBI-055` / `PBI-058` の 9 工程ハイブリッド実行機構および起動前プリフライト診断をシンプルかつ堅牢に機能させるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **`scripts/daemon_process_manager.py` の SSOT 起動一本化と実使用プロバイダ統合プリフライト:**
   - **変更対象**: `validate_daemon_start_params()`, `start_managed_daemon()`, `build_daemon_preflight_report()`, `get_daemon_runtime_status()`
   - **仕様意図・境界値/異常系処理**:
     - **起動時 AI 上書き受付の廃止（`HC-72-02` 案B-1 確定）**: `validate_daemon_start_params()` の許可キー集合 `allowed_keys` から `agent_provider`・`model_name`・`thinking_level` を廃止（除外）し、これらが `raw_params` に渡された場合（`null`・空文字・文字列問わず）は未許可起動パラメータとして `[ERR-VAL-006]`（HTTP 400）で拒否する。
     - 返却辞書には画面・`started_options` 参照用として正本設定ファイル（`scripts/autonomous_config.json`）から読み取った値（`agent_provider`, `model_name`, `thinking_level`, `override_mode: "ssot_config"`, `stage_agents_enabled`, `stage_agents_count`, `stage_providers`）を格納する。
     - `start_managed_daemon()` は CLI 引数 `cmd_args` へ `--agent-provider`・`--model-name`・`--thinking-level` を一切付与せず、`scripts/autonomous_daemon.py` に正本設定ファイル（`stage_agents` 含む）を解決させる。起動ログおよび `daemon.pid.json`（`started_options`）には `override_mode="ssot_config"` および `stage_agents` 有効状態・実使用プロバイダ情報を記録する。
     - **実使用プロバイダ統合プリフライト（`HC-72-03` 案B 確定）**: `build_daemon_preflight_report()` において、`agent_provider` 引数（`GET /api/v1/daemon/status?provider=` プレビュー用）が省略された標準評価時は、`resolve_stage_agent_config()` を標準 9 工程（`A-Plan`〜`B-Review`）へ評価して実際に使用されるユニークなプロバイダ集合（`stage_agents` が空 `{}` 時は既定プロバイダ 1 件、設定済み時は使用される全ユニークプロバイダ）を抽出し、全件が利用可能なら `cli_available=True`・`simulate_recommended=False`、1 件でも未検出なら `cli_available=False`・`simulate_recommended=True` と判定して `cli_guidance` へ未検出プロバイダ・該当工程を明記する（あわせて工程別検出内訳フィールド `stage_agents_preflight` も返却）。`?provider=` 明示プレビュー時は指定された単一プロバイダの検査モードとして動作し、不正プロバイダ名・メタ文字混入は `[ERR-VAL-006]`（HTTP 400）で拒否する。
     - 既稼働競合時の `[ERR-VAL-007]`（HTTP 409）および想定外内部例外時の `[ERR-SYS-999]`（HTTP 500、いずれも `scripts/autonomous_gui_server.py`）の既存エラー受け皿を保持する。
2. **`scripts/autonomous_daemon.py` における `stage_agents` 解決と `worker_cmd_template`・環境変数整合:**
   - **変更対象**: `execute_master_daemon_cycle()`, `execute_b5_test_self_debug_loop()`, `execute_stateless_worker_stage()`, `_resolve_cycle_stage_context()`, `resolve_stage_agent_config()`
   - **仕様意図・境界値/異常系処理**:
     - `split` モード・`legacy_single` モードの適用範囲整合: 既存仕様（`WORKER_STAGE_TO_WORKFLOW_STAGE` および `tests/test_per_stage_agent_selection.py` L416-428）と整合させ、`stage_a` / `review_ai` / `stage_b1_req`〜`stage_b6_rtm` / `stage_b_review` で `stage_agents` を適用し、`legacy_single` 時の汎用 `stage_b` 本体は従来どおり `repositories[0]` 既定値フォールバックを維持する。
     - `execute_master_daemon_cycle()` において、呼び出し元から `worker_commands` 引数が明示注入されていない（`None`）場合、`daemon.active_agent_provider` 用のコマンドテンプレート辞書 `resolved_worker_cmds` を事前生成して各工程の `worker_cmd_template` へ渡さない（`worker_cmd_template=None` とする。ただし `review_gate` は既定ゲートコマンドを維持）。これにより `execute_stateless_worker_stage()`（および `execute_b5_test_self_debug_loop()` 内の `stage_b5_test` 呼び出し）が `resolve_stage_agent_config()` で解決した工程別プロバイダ（例: `pi`, `hermes`）の `worker_commands` テンプレート、または HTTP モードプロバイダ（例: `llama-server`）の直接 HTTP 通信（`is_direct_http_stage`）を正しく選択できるようにする。
     - 工程別プロバイダにコマンドテンプレートが未設定または CLI バイナリが未導入の場合は、従来どおり `[ERR-ENV-004]`（`returncode=127` / `cli_missing`）で安全停止・隔離する。
     - `_resolve_cycle_stage_context()` において環境変数 `AUTONOMOUS_AGENT_PROVIDER` が設定されている場合も `execute_stateless_worker_stage()` と同じ優先順位で上書き扱いとし、テレメトリ記録と実ワーカー呼び出しプロバイダの食い違いを防止する。
     - `execute_stateless_worker_stage()` から `resolve_stage_agent_config()` を呼び出す際にも対象 `repo_id`（`daemon.github_repo` 由来、または単一時は先頭有効リポジトリ）を伝播可能とし、`stage_agents` が 0 件（`{}`）・一部工程のみ定義・複数 `repositories[]` 登録時（一致リポジトリ不在時は先頭有効エントリへフォールバック）のいずれでも一貫解決する。
3. **`SCR-012`（`gui/index.html`・`gui/app.js`）のサマリー・プリフライト表示整備（`HC-72-01` 案A 確定）:**
   - **変更対象**: `gui/index.html`（`#scr-012-c03`）, `gui/app.js`（`loadAndRenderDaemonDrawer()`, `renderDaemonControlStatus()`, `handleDaemonStartSubmit()`）
   - **仕様意図・確定方針連動**:
     - `SCR-012-C03` は重複入力欄を持たない読み取り専用サマリー＋`SCR-011` 誘導を維持し、`repositories[].stage_agents` が 1 工程以上設定されている場合は「9 工程ハイブリッド有効（設定工程数・使用プロバイダ概要）」、0 件（`{}`）の場合は単一既定プロバイダ／モデル／思考レベルを表示する。
     - 複数リポジトリ登録時は `daemon.github_repo` に一致するリポジトリ（未一致時は `repositories[0]`）を参照する。
     - プリフライト表示は `GET /api/v1/daemon/status` が返す実使用プロバイダ統合判定（`cli_available`, `cli_guidance`, `simulate_recommended`, `stage_agents_preflight`）をそのまま描画する。
4. **設計図書・既存テスト整合・回帰テスト・RTM の差分更新:**
   - 要件定義書・方式設計書・詳細設計書・テスト仕様書/成績書・RTM を差分更新し、`SCR-012` 相当起動（`{simulate_workers, fetch_github}` のみ指定）での引数非付与、本番 `split` 経路（`worker_commands=None`）での異種 CLI/HTTP `stage_agents` 解決、`legacy_single` 既定フォールバック互換、起動 API への `agent_provider` 等指定時の `[ERR-VAL-006]` 拒否、実使用プロバイダ統合プリフライト判定、および JS/DOM 連動の回帰テストを追加・更新する。

### 2.2 やらないこと (Out of Scope)
- 既存 MCP サーバー（`src/`）、Marp テーマ（`themes/`）、PPTX コンバーター（`pptx_converter/`）の変更。
- `SCR-011` の 9 工程ハイブリッド設定フォーム構造やプリセット内容自体の仕様変更。
- CLI 直接実行（`autonomous_daemon.py --agent-provider / --model-name / --thinking-level`）および環境変数 `AUTONOMOUS_AGENT_PROVIDER` / `AUTONOMOUS_MODEL_NAME` / `AUTONOMOUS_THINKING_LEVEL` の削除（CLI・環境変数での明示上書き仕様は維持する）。
- 新規 PyPI / NPM 外部パッケージの追加（Python 標準ライブラリおよび既存の Web SPA 資産のみを使用する）。

### 2.3 曖昧さ4分類チェック結果
- **【暗黙】** 1. **`SCR-012` における起動モード UI 方針（`HC-72-01` → 案A 確定）**: `SCR-012` に重複入力欄を追加せず、`SCR-011` → `scripts/autonomous_config.json` 単一窓口原則を維持し、`SCR-012-C03` サマリーへ `stage_agents` 適用状態を表示する。
- **【未定義】** 2. **`POST /api/v1/daemon/start` における起動時 AI 上書き受付廃止（`HC-72-02` → 案B-1 確定）**: `agent_provider`・`model_name`・`thinking_level` の上書き受付を廃止し、渡された場合は `[ERR-VAL-006]` で拒否する。常に `scripts/autonomous_config.json` を正本参照して起動する。
- **【未定義】** 3. **9 工程ハイブリッド設定時のプリフライト判定（`HC-72-03` → 案B 確定）**: プレビュー指定なし時は標準 9 工程で実使用される全ユニークプロバイダ集合を検査し、全件利用可能時のみ `cli_available=True`・`simulate_recommended=False`、1 件以上未検出時は `cli_available=False`・`simulate_recommended=True` と判定する。
- **【矛盾】** 4. **Issue #72 本文の `gui/app.js` 指摘箇所と最新コードの差分（確認済み事実）**: 現行 `handleDaemonStartSubmit()`（L3387-L3423）は既に `{ simulate_workers, fetch_github }` のみを送信しており、直接のバグ発生源は `scripts/daemon_process_manager.py` の無条件補完・CLI 引数付与および `scripts/autonomous_daemon.py` の `worker_cmd_template` 事前解決引き渡しである。

### 2.4 確定方針（人間承認済み HUMAN-CHECK 決定記録）
> Stage A 独立レビュー（`ROLE-ARCH`）後、メンテナー（`ROLE-MAINTAINER`）が以下のとおり全項目を確定した。未決の `HUMAN-CHECK`・未承認 `ASM-NNN` は 0 件。

- **`HC-72-01`（案A 確定）**: `PBI-063`（`HC-69-01`）の単一窓口原則を維持し、`SCR-012-C03` は `stage_agents` 適用状態の読み取り専用サマリー＋`SCR-011` 誘導に徹する。
- **`HC-72-02`（案B-1 確定）**: `POST /api/v1/daemon/start`・`start_managed_daemon()`・`validate_daemon_start_params()` から `agent_provider` / `model_name` / `thinking_level` の上書き受付を廃止し、渡された場合は未許可キー `[ERR-VAL-006]`（HTTP 400）で拒否する。起動引数には `--agent-provider` / `--model-name` / `--thinking-level` を一切付与せず、`scripts/autonomous_config.json` を唯一の正本（SSOT）として起動し、`started_options` に `override_mode: "ssot_config"` 等を記録する。既存テストのうち起動 API へプロバイダ・モデル上書きを渡しているケースは本確定仕様へ合わせて更新する。
- **`HC-72-03`（案B 確定）**: `build_daemon_preflight_report()` の標準評価時は標準 9 工程を `resolve_stage_agent_config()` で評価し、実使用される全ユニークプロバイダ集合が利用可能な場合のみ `cli_available=True`・`simulate_recommended=False` とする（1 件でも未検出時は `cli_available=False`・`simulate_recommended=True`、未検出工程・プロバイダを `cli_guidance` へ明記、`?provider=` 明示プレビュー時は単一プロバイダ検査）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` の `repositories[0].stage_agents` に 2 つ以上の工程別設定（例: `A-Plan` に `pi`、`B4-Impl` に `llama-server`、`B-Review` に `hermes`）が保存されている状態, When `start_managed_daemon()` または `POST /api/v1/daemon/start` に対して `{"simulate_workers": true, "fetch_github": false}` を渡して起動したとき, Then サブプロセス起動引数 `cmd_args` に `--agent-provider`・`--model-name`・`--thinking-level` の 3 引数がいずれも含まれず（出現回数 0 回）、起動ログおよび `started_options` に `override_mode: "ssot_config"` と `stage_agents` 有効状態が記録されること。
- [x] **AC-2:** Given `repositories[0].stage_agents` に異種 CLI プロバイダ（例: `A-Plan`=`pi`, `B-Review`=`hermes`）および HTTP プロバイダ（例: `A-Review`=`llama-server`）が設定され、`daemon.active_agent_provider` が `"antigravity"` である状態, When `worker_commands=None` かつ CLI 上書き引数省略（`agent_provider=None, model_name=None, thinking_level=None`）で `execute_master_daemon_cycle()`（`split` モードおよび `legacy_single` モード）を実行したとき, Then `split` モードの `stage_a` / `review_ai` / `stage_b1_req`〜`stage_b6_rtm` / `stage_b_review`（`stage_b5_test` 含む）は `daemon.active_agent_provider` の事前解決 `worker_cmd_template` に上書きされずに各工程の CLI コマンド展開または HTTP 直接送信（`is_direct_http_stage`）で実行されて `worker_history[]` に `stage_agents` の値が記録され、一方 `legacy_single` の汎用 `stage_b` 本体は既存互換どおり `repositories[0]` 既定値フォールバックを維持し、さらに `AUTONOMOUS_AGENT_PROVIDER` 設定時はテレメトリと実ワーカープロバイダが一致し、未設定コマンド／未導入 CLI 時は `[ERR-ENV-004]`（`returncode=127`）で安全停止すること。
- [x] **AC-3:** Given `POST /api/v1/daemon/start` または `validate_daemon_start_params()` / `start_managed_daemon()` を呼び出す状態, When `raw_params` に `agent_provider`・`model_name`・`thinking_level` のいずれか（`null`・空文字・文字列問わず）を指定、未知キーや範囲外値を指定、既稼働中に二重起動を実行、または処理中に想定外例外が発生したとき, Then `agent_provider` / `model_name` / `thinking_level` および不正入力はすべて HTTP 400（`ValueError` `[ERR-VAL-006]`）で拒否されてサブプロセスを起動せず、既稼働中は HTTP 409（`[ERR-VAL-007]`）、想定外内部例外は HTTP 500（`[ERR-SYS-999]`）が返却されること。
- [x] **AC-4:** Given `repositories[].stage_agents` が 0 件（`{}`）・1 工程以上設定済み・複数リポジトリ登録済みであり、実使用プロバイダが全導入済みまたは一部未導入である各状態, When `build_daemon_preflight_report()`・`GET /api/v1/daemon/status`・および `SCR-012`（`loadAndRenderDaemonDrawer()` / `renderDaemonControlStatus()` / `handleDaemonStartSubmit()`）を実行したとき, Then プレビュー指定なし時は実使用される全ユニークプロバイダ集合（0 件時は既定プロバイダ）の検出可否に基づいて `cli_available` と `simulate_recommended` が一貫判定（1 件でも未検出なら `cli_available: false` / `simulate_recommended: true`）され、`SCR-012` 上にハイブリッド適用状態（設定工程数・プロバイダ概要）と実使用プリフライト案内が表示され、`handleDaemonStartSubmit()` は `{ simulate_workers, fetch_github }` のみを送信すること（`?provider=` 明示指定時は単一プロバイダ検査、不正値は HTTP 400 `[ERR-VAL-006]`）。
- [x] **AC-5:** Given `PBI-066` の設計図書差分・全行直上平易コメント規則準拠実装・回帰テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー 0 件・全テスト合格・RTM 断絶 0 件・Q-09 ホスト絶対パス／PII／ハングル文字混入 0 件）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`）
  - 方式設計: `docs/02_basic_design/02_functional_specification.md`（`FNC-013`, `FNC-014`, `FNC-015`）, `03_external_interface_specification.md`（`EXT-AUT-005`, `EXT-CLI-005`, `ERR-VAL-006`, `ERR-VAL-007`, `ERR-ENV-004`, `ERR-SYS-999`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`（`MOD-AUT-001`, `MOD-AUT-002`）, `02_internal_interface_specification.md`, `03_program_specification.md`（`PRG-AUT-003`, `PRG-AUT-006`, `PRG-AUT-007`）, `06_data_structure_specification.md`（`DAT-TYP-017`, `DAT-TYP-018`）, `07_screen_specification.md`（`SCR-012`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** `POST /api/v1/daemon/start`（`EXT-AUT-005`）からプロバイダ・モデル・思考レベルの上書き入力を廃止し、`GET /api/v1/daemon/status` のプリフライト判定を実使用プロバイダ集合統合判定へ更新する。MCP ツール（`src/`）、Marp テーマ（`themes/`）、PPTX コンバーター（`pptx_converter/`）への影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC32`, `REQ-FNC-015-AC11`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002` (`FN-AUT-006`, `FN-AUT-039`, `FN-AUT-087`, `FN-AUT-088`, `FN-AUT-090`, `FN-AUT-100`, `FN-AUT-165`, `INT-AUT-003`, `INT-AUT-037`, `INT-AUT-087`, `INT-AUT-088`, `INT-AUT-090`, `INT-AUT-100`, `DAT-TYP-017`, `DAT-TYP-018`, `SCR-012`)
- **追加・更新したテストID:** `TEST-ST-054`（`[B1-Req]` 同時編集）, `TEST-IT-041`（`[B2-Arch]` 同時編集）, `TEST-UT-050`, `TEST-UT-051`（`[B3-Detail]` 同時編集）
- **Stage B-5 テスト実行結果:** `tests/test_preserve_stage_agents_on_gui_daemon_start.py` 作成および `tests/test_gui_desktop_launcher_and_daemon_control.py` 互換更新後、Docker 内 `unittest`（関連 6 スイート計 71 テスト）全件合格（`Ran 71 tests in 9.818s, OK`）。`docs/04_test/02_test_report.md`（v1.41.0）へ `TRS-UT-050-R01`, `TRS-UT-051-R01`, `TRS-IT-041-R01`, `TRS-ST-054-R01` を記録済み。
- **Stage B-6 RTM更新・全テスト実測結果:** `docs/05_traceability/01_traceability_matrix.md`（v1.42.0）へ `PBI-066` 追跡行（59 PBI / 146 テストケース）を追加し、Docker 内 `verify_rtm.py`（`RESULT: PASS`, 断絶 `0` 件・37図書 0違反・`263/264/282` 関数一致）・`npm run build`（Exit `0`）・`python3 -m unittest discover -s tests -p "test_*.py"`（全 `194` テスト合格 `Ran 194 tests in 234.178s, OK`）を実測確認。これから Stage B 最終独立レビュー（`ROLE-QA`）を実施する。
- **Stage B 最終独立レビュー結果（`ROLE-QA` 独立セッション）:** `docs/templates/tpl_94_independent_review.md` §2.2 の全 7 観点監査にて `PASS`（`MUST`: 0 件, `HUMAN-CHECK`: 0 件, `SHOULD`: 1 件［`SHOULD-1`: `AUTONOMOUS_AGENT_PROVIDER`/明示引数指定時の `_resolve_cycle_stage_context` 返却 `stage_cfg` と `B5-Test` 個別 `endpoint_url` 伝播の同期 → **バックログ切り出し**］, `NITS`: 1 件［`NITS-1`: `resolve_agent_cli_executable` HTTP モード返却辞書への `"execution_mode": "http"` 明示付与］）。`PASS` 判定に基づき `done/` へ完了移行。
