---
pbi_id: "PBI-055"
title: "Stage A・Stage B 各工程ごとの使用エージェント（プロバイダ・モデル・思考レベル）選択機能の実装"
type: "feature"
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [66]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-032", "TEST-UT-033", "TEST-IT-028", "TEST-IT-029", "TEST-ST-040", "TEST-ST-041"]
---

# [PBI-055] Stage A・Stage B 各工程ごとの使用エージェント（プロバイダ・モデル・思考レベル）選択機能の実装

> 関連 GitHub Issue: [#66 - feat: Stage A・Stage B 各工程ごとの使用エージェント（プロバイダ・モデル・思考レベル）選択機能の実装](https://github.com/N-Y-Public/marp-slide-mcp/issues/66)（親 Issue: [#64](https://github.com/N-Y-Public/marp-slide-mcp/issues/64) / 先行 Issue: [#65](https://github.com/N-Y-Public/marp-slide-mcp/issues/65)）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 現在の自律開発設定では、1つのリポジトリに対して使用するAIエージェント（プロバイダ・モデル・思考レベル）を1種類しか設定できません。そのため、計画立案や重要設計から実装・テスト・レビューまですべて同じクラウドAIで実行することになり、クラウドAIの利用枠（クォータ）を早期に消費してしまう課題があります。
- 先行対応（#65）により各工程を独立したAIセッションで分割実行するルールと引き継ぎ書式が整いましたが、実際に工程ごとにクラウドAIとローカルAI（Hermes Agent、Pi、llama-server 直接接続を含む各種ローカルLLMハーネス）を使い分けて設定・検証・GUI管理する仕組みがまだ存在しません。

### 作業内容
- 計画段階（Stage A）および設計・実装・テスト・追跡確認・最終審査（Stage B）の各工程ごとに、使用するAIエージェントの種類・モデル・思考レベルおよび実行オプション（作業枠や隔離環境、接続先URL、詰まり時の上位AIへの引き継ぎ先）を個別に割り当てられる設定構造を追加します。未設定の工程は従来どおりリポジトリ全体の既定設定を引き継ぐため、既存の設定もそのまま動作します。
- ローカルAI実行基盤として Hermes Agent（Ternary-Bonsai-2.5-27B）に加え、Pi ハーネスや llama-server への直接HTTP接続方式も選択可能なエージェント種別として登録し、コマンド実行型とHTTP API直接呼び出し型の双方に対応できる柔軟な設計とします。あわせて、上流工程はクラウドAI・下流工程や独立審査はローカルAIとする推奨ハイブリッド分担プリセットを適用できるようにします。
- 各工程に割り当てられたエージェント・モデル・思考レベル・接続先URLの組み合わせが正しいかを事前検証する仕組みを拡張し、運用監視用の管理画面（GUI）からもカタログに定義された全エージェント種別の工程別設定確認・変更・プリセット適用・保存を行えるようにします。

### 未対応時の影響・実害
- 工程ごとにクラウドAIとローカルAIを切り替えて設定できないため、コストや利用枠に応じたハイブリッド運用へ移行できず、クラウドAIの利用上限到達による開発停止リスクが継続します。
- また、誤ったモデル名・思考レベル・不正な接続先URLを設定ファイルへ手書きした際に事前検知できず、自律開発の実行途中でエラー停止するおそれがあります。

### 実施による効果
- 上流の要件定義や基本設計といった高度な判断が求められる工程には高性能なクラウドAIを、下流の詳細設計・実装・反復テスト・独立審査にはローカルAI（Hermes Agent、Pi、llama-server 直接接続を含む）を割り当てる設定を、検証付きかつ管理画面から安全に管理できるようになります。
- クォータ逼迫時やローカル実行基盤の切り替え時にも、設定ファイルと管理画面から即座に工程別の担当AIを切り替えられるようになります。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** クラウドLLMとローカルLLM（Hermes Agent、Pi、llama-server 直接接続等）を工程ごとに使い分けて開発・運用コストおよびクォータ消費を最適化したいメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** Stage A（`A-Plan`, `A-Review`）および Stage B（`B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `B-Review`）の各工程ごとに使用するエージェントプロバイダ（CLI型・HTTP API型を含む）・モデル・思考レベルおよび実行オプションを個別指定・推奨プリセット適用・妥当性検証し、運用監視GUIから編集・保存できるようにしたい
- **なぜなら (So that):** 単一プロバイダ固定によるクォータ早期枯渇やローカルLLMの知能不足リスクを回避し、後続の工程分割オーケストレーション実行ワークフローおよび複数のローカルLLMハーネス・サーバー実行方式へ柔軟に対応できる基盤を確立するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **Stage A・Stage B 各工程ごとのエージェント選択スキーマ拡張**（`scripts/autonomous_config.json`, `scripts/autonomous_daemon.py`）:
   - 対象工程キーを以下の9工程として標準定義する：
     - `A-Plan`（Issue→PBI起票）
     - `A-Review`（PBI独立AIレビュー）
     - `B1-Req`（要件定義書＋総合テスト仕様書）
     - `B2-Arch`（基本設計書＋結合テスト仕様書）
     - `B3-Detail`（詳細設計書＋単体テスト仕様書）
     - `B4-Impl`（実装）
     - `B5-Test`（テスト実装・自己デバッグ反復）
     - `B6-RTM`（RTM更新・整合性検証）
     - `B-Review`（Stage B 最終独立AIレビュー）
   - リポジトリ設定（`repositories[]`）に工程別上書き設定キー `stage_agents` を保持できる構造を追加する。各工程設定には以下を含められるようにする：
     - `agent_provider`: プロバイダ識別子（`antigravity`, `hermes`, `pi`, `llama-server`, `claude-code`, `github-copilot`, `local-llm`, `custom` および設定ファイルで追加定義された任意プロバイダ）
     - `model_name`: モデルID
     - `thinking_level`: 思考レベル（`default`, `low`, `medium`, `high`, `xhigh`, `max`）
     - `execution_options`（任意オブジェクト）:
       - `context_window_tokens`: コンテキスト枠上限（整数型・bool除外、許容範囲 `1024`〜`2097152`）
       - `require_docker_isolation`: Docker隔離必須フラグ（真偽値 bool 型）
       - `endpoint_url`: `http` 実行方式（`llama-server` 等）向けの任意接続先URL上書き値（`http://` または `https://` のみ許可、空白・危険文字不可）
       - `escalation_agent_provider`: 詰まり時エスカレーション先プロバイダ識別子
       - `escalation_model_name`: 詰まり時エスカレーション先モデルID
       - `escalation_thinking_level`: 詰まり時エスカレーション先思考レベル
       - `escalation_retry_threshold`: エスカレーション発動リトライ回数閾値（整数型・bool除外、許容範囲 `1`〜`10`）
   - **後方互換フォールバック**: `stage_agents` が未定義、または特定工程キーが未設定・空値の場合は、当該リポジトリの既定値（`active_agent_provider` / `model_name` / `thinking_level`）へ自動フォールバックする解決関数を実装する。
   - **既存ワーカーとの連携**: 既存ワーカー種別の解決時、`stage_a` は `A-Plan`、`review_ai` は `A-Review`、`stage_b_review` は `B-Review` の `stage_agents` 設定を参照する。既存の汎用 `stage_b`（一括実行ワーカー）は単一工程に対応しないため、従来どおりリポジトリ既定値（`active_agent_provider` / `model_name` / `thinking_level`）を使用する。
2. **ローカルLLMプロバイダ群（`hermes` / `pi` / `llama-server`）の追加・実行方式抽象化と推奨ハイブリッド分担プリセット**:
   - プロバイダ定義に `execution_mode`（`"cli"` 既定 または `"http"`）、`endpoint_url`、`endpoint_env_var`、`api_type`（`"openai-compatible"`）を導入し、CLIコマンド起動型と `llama-server` 等の OpenAI互換 HTTP API 直接呼び出し型の双方を設定駆動で実行可能にする（標準ライブラリ `urllib.request` 使用、外部パッケージ追加なし）。
   - `scripts/autonomous_config.json` の `daemon.agent_providers` および `get_default_agent_providers` に以下のローカルLLM系プロバイダを追加する：
     - **`hermes`**（`execution_mode: "cli"`）: 環境変数 `HERMES_CLI_PATH`、バイナリ候補 `["hermes", "hermes-agent", "hermes.exe"]`、`--model "{model_name}"` 形式、デフォルトモデル `ternary-bonsai-2.5-27b`（表示名 `Ternary-Bonsai-2.5-27B`）
     - **`pi`**（`execution_mode: "cli"`）: 環境変数 `PI_CLI_PATH`、バイナリ候補 `["pi", "pi.exe", "pi.cmd"]`、`--model "{model_name}"`・`--thinking "{thinking_level}"` 形式、デフォルトモデル `ternary-bonsai-2.5-27b`
     - **`llama-server`**（`execution_mode: "http"`）: 環境変数 `LLAMA_SERVER_URL`、既定エンドポイント `http://127.0.0.1:8080/v1`、`api_type: "openai-compatible"`、デフォルトモデル `ternary-bonsai-2.5-27b`（任意で CLI ラップ用コマンド指定も阻害しない）
   - 親Issue #64 の工程分担表に準拠した推奨ハイブリッドプリセット定義（確定方針 `HC-55-02` 案A準拠、設定参照およびGUIワンクリック適用用）を整備する：
     - `A-Plan`: `antigravity` / `gemini-4-neon` / `medium`
     - `A-Review`: `hermes` / `ternary-bonsai-2.5-27b` / `default`
     - `B1-Req`: `antigravity` / `gemini-4-neon` / `high`
     - `B2-Arch`: `antigravity` / `gemini-4-neon` / `high`
     - `B3-Detail`: `hermes` / `ternary-bonsai-2.5-27b` / `default`（`context_window_tokens: 65536`）
     - `B4-Impl`: `hermes` / `ternary-bonsai-2.5-27b` / `default`（`require_docker_isolation: true`）
     - `B5-Test`: `hermes` / `ternary-bonsai-2.5-27b` / `default`（`require_docker_isolation: true`, `escalation_agent_provider: "antigravity"`, `escalation_model_name: "gemini-4-neon"`, `escalation_thinking_level: "medium"`, `escalation_retry_threshold: 3`）
     - `B6-RTM`: `hermes` / `ternary-bonsai-2.5-27b` / `default`
     - `B-Review`: `hermes` / `ternary-bonsai-2.5-27b` / `default`
3. **工程別設定バリデーションおよび GUI 設定対応**（`scripts/autonomous_gui_server.py`, `gui/`）:
   - `validate_provider_model_and_thinking` およびリポジトリ設定保存・読み込みAPI（`GET /api/v1/config`, `PUT /api/v1/config/repositories`）を拡張し、以下の厳格な検証を実施する（違反時はすべて `[ERR-VAL-006]` を送出し、API では `HTTP 400` で保存を拒否）：
     - `stage_agents` に標準9工程キー（`A-Plan`〜`B-Review`）以外の未知キーが含まれている場合は `[ERR-VAL-006]` で拒否する。
     - 各工程の `agent_provider` / `model_name` / `thinking_level` はプロバイダカタログおよび `_UNSAFE_CLI_ARG_RE` で検証する。
     - `execution_options` の型・境界値（`context_window_tokens`: `1024`〜`2097152` の整数、`require_docker_isolation`: bool 型、`escalation_retry_threshold`: `1`〜`10` の整数、`endpoint_url`: `http://` または `https://` かつホスト存在・危険文字なし）を検証する。
     - エスカレーション先設定の部分指定時：`escalation_agent_provider` が指定された場合はそのプロバイダを基準に、`escalation_model_name` または `escalation_thinking_level` のみが指定された場合は当該工程の `agent_provider`（未指定時はリポジトリ既定プロバイダ）を基準に `validate_provider_model_and_thinking` で検証する。
   - GUI の設定画面（`SCR-011`）から、工程別（`A-Plan`〜`B-Review`）のプロバイダ・モデル・思考レベル・実行オプション（`endpoint_url` 上書き含む）を確認・選択・推奨ハイブリッドプリセット適用・保存できるようにし、リポジトリ単位および工程別プロバイダ選択肢をハードコードから `agent_providers_catalog` 動的生成へ切り替え、`hermes` / `pi` / `llama-server` および設定追加プロバイダを自動表示する。

### 2.2 やらないこと (Out of Scope)
- Stage B を9工程別セッションへ順次分割実行し、ハンドオフ文書（`tpl_87`〜`tpl_93`）を自動生成・受け渡しするオーケストレーション実行ループ本体の構築（親Issue #64 の後続 Issue で対応）。
- 外部パッケージ（PyPI / npm）の新規追加。
- 過去の完了済み PBI・履歴データの書き換え。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` に `hermes`・`pi`・`llama-server` プロバイダ（デフォルトモデル `ternary-bonsai-2.5-27b`）および `stage_agents` スキーマが定義されている, When 設定カタログを読み込んで工程別エージェント解決処理を実行する, Then 指定された工程（`A-Plan`, `A-Review`, `B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `B-Review`）は個別設定されたプロバイダ・モデル・思考レベル・実行オプションを返し、未設定の工程はリポジトリ既定値（`active_agent_provider` / `model_name` / `thinking_level`）へフォールバックすること。
- [x] **AC-2:** Given `execution_mode: "http"` のプロバイダ（`llama-server`）または CLI 型ローカルハーネス（`hermes`, `pi`）が工程に設定されている, When ステートレスワーカー実行関数を呼び出す（モックHTTPトランスポート／テストランナー使用）, Then `llama-server` 指定時は設定された `endpoint_url` の OpenAI互換 `/v1/chat/completions` エンドポイントへリクエストを送信して応答を取得でき、`hermes` / `pi` 指定時はそれぞれのバイナリ候補・フラグテンプレートでコマンドを構築・解決できること。
- [x] **AC-3:** Given `stage_agents` に未知の工程キー、未登録のプロバイダ、未許可のモデル名、未定義の思考レベル、危険文字を含む値、不正な `endpoint_url`（`ftp://` や空白・制御文字等）、型不正値（`require_docker_isolation` に文字列等）、または範囲外の数値（`context_window_tokens < 1024` または `> 2097152`、`escalation_retry_threshold < 1` または `> 10`）が含まれている, When 工程別エージェント解決処理または GUI 設定保存 API（`PUT /api/v1/config/repositories`）を呼び出す, Then `[ERR-VAL-006]` エラーを送出し、API では `HTTP 400` で設定ファイルへの不正値保存を拒否すること。
- [x] **AC-4:** Given 既存の `stage_agents` を持たないリポジトリ設定（後方互換入力）が読み込まれている, When 設定読み込み API（`GET /api/v1/config`）・デーモン解決処理・設定保存 API（`PUT /api/v1/config/repositories`）を実行する, Then エラーにならずリポジトリ既定値で正常動作し、既存の `active_agent_provider`・`model_name`・`thinking_level` が維持されること。
- [x] **AC-5:** Given GUI 設定画面（`SCR-011`）が開かれている, When ユーザーがリポジトリごとの工程別エージェント設定パネルで「推奨ハイブリッドプリセット適用」または個別工程のプロバイダ（`hermes`, `pi`, `llama-server` 等）・モデル・思考レベル・実行オプションを変更して保存する, Then `agent_providers_catalog` に基づく全プロバイダ・モデル・思考レベルが選択・保存でき、画面再読み込み後も `GET /api/v1/config` 経由で設定値が保持されていること。
- [x] **AC-6:** Given 本機能に関する単体・結合・総合テストが追加されている, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `verify_rtm.py` を実行する, Then 全コマンドが終了コード `0` で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（24H365D自律開発・プロバイダ/モデル管理要件 `REQ-FNC-*`）
  - 基本設計: `docs/02_basic_design/02_functional_specification.md`, `03_external_interface_specification.md`（GUI API `GET /api/v1/config`, `PUT /api/v1/config/repositories`、エラーコード `[ERR-VAL-006]`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`, `05_file_format_specification.md`, `06_data_structure_specification.md`, `07_screen_specification.md`（`SCR-011`）
- **DB/外部IF変更の有無:** あり（`scripts/autonomous_config.json` スキーマの任意拡張キー `stage_agents` および `agent_providers.{hermes, pi, llama-server}`・`execution_mode` 追加、`GET /api/v1/config`・`PUT /api/v1/config/repositories` の JSON スキーマ拡張。既存キーに対する後方互換あり）。
- **工程キー補完メモ:** 親Issue #64 の表では `B6-RTM` が独立行として明示されていなかったが、#65 の9工程分割仕様に合わせて `B6-RTM`（推奨: `hermes / ternary-bonsai-2.5-27b / default`）を標準工程キーに含めている。
- **確定方針（人間承認済み）:**
  - **`HC-55-01`（人間指示により拡張確定）**: ローカルLLMハーネスとして `hermes`（`HERMES_CLI_PATH`, `["hermes", "hermes-agent", "hermes.exe"]`, `--model "{model_name}"`）に加え、`pi`（Pi CLI: `PI_CLI_PATH`）および `llama-server`（`execution_mode: "http"`, `LLAMA_SERVER_URL`, OpenAI互換 `/v1/chat/completions` 直接呼び出し）に対応し、カタログ駆動で他のローカルLLMハーネス追加も容易な設計とする。
  - **`HC-55-02`（案A採用確定）**: 推奨ハイブリッドプリセットの `A-Plan` は `medium`、`B2-Arch` は `high` とする。
  - **`SHOULD-2`（バックログ切り出し）**: `scripts/autonomous_gui_server.py` 内のハードコード既定値 `"Gemini 3.8"` 整理は `PBI-056` として `docs/backlog/todo/` へ切り出し済み。
  - **Stage B 最終独立レビュー `SHOULD-1`（バックログ切り出し）**: `gui/app.js` の工程プロバイダ継承時かつ実行オプション指定時の空モデル送信整理は `PBI-057` として `docs/backlog/todo/` へ切り出し済み。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013` (`REQ-FNC-013-AC20`), `REQ-FNC-014` (`REQ-FNC-014-AC15`)
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` (`FN-AUT-153`〜`FN-AUT-156`, `FN-AUT-158`, `INT-AUT-153`〜`INT-AUT-156`, `INT-AUT-158`, `DAT-TYP-023`), `MOD-AUT-002` (`FN-AUT-053`, `FN-AUT-157`, `FN-AUT-159`〜`FN-AUT-161`, `INT-AUT-051`, `INT-AUT-157`, `INT-AUT-159`〜`INT-AUT-161`, `SCR-011-C02`, `DAT-TYP-016`)
- **追加・更新したテストID:** `TEST-UT-032`, `TEST-UT-033`（`[B3-Detail]` 同時追記）、`TEST-IT-028`, `TEST-IT-029`（`[B2-Arch]` 同時追記）、`TEST-ST-040`, `TEST-ST-041`（`[B1-Req]` 同時追記）
- **Stage B 最終独立レビュー記録 (`ROLE-QA`):** 7観点・4区分 `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD`: 2件［`SHOULD-1`→`PBI-057` 切り出し、`SHOULD-2`→今回対応］ / `NITS`: 1件）
