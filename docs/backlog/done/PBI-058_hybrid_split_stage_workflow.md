---
pbi_id: "PBI-058"
title: "クラウドLLM・ローカルLLM併用による工程分割ハイブリッド開発ワークフローの構築"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [67]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-034", "TEST-UT-035", "TEST-IT-030", "TEST-IT-031", "TEST-ST-042", "TEST-ST-043"]
---

# [PBI-058] クラウドLLM・ローカルLLM併用による工程分割ハイブリッド開発ワークフローの構築

> 関連 GitHub Issue: [#67 - feat: クラウドLLM・ローカルLLM併用による工程分割ハイブリッド開発ワークフローの構築](https://github.com/N-Y-Public/marp-slide-mcp/issues/67)（親 Issue: [#64](https://github.com/N-Y-Public/marp-slide-mcp/issues/64) / 先行 Issue: [#65](https://github.com/N-Y-Public/marp-slide-mcp/issues/65), [#66](https://github.com/N-Y-Public/marp-slide-mcp/issues/66)）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 先行対応により、工程ごとの独立実行ルールと引き継ぎ書式、ならびに工程別に使用するクラウドAIとローカルAIを選択・保存する基盤が整備されました。しかし、現在の自動開発実行エンジンは設計から実装・テスト・追跡確認までを単一セッションで一括処理する構造のままとなっており、設定された工程別AIの使い分けや工程間の引き継ぎが実稼働していません。
- また、テスト失敗時にローカルAIだけで粘り強く修正を繰り返し、連続して解決できない場合だけ高性能なクラウドAIへ引き継ぐ自動エスカレーション制御も未実装です。

### 作業内容
- 単一セッションで一括処理していた開発後半の実行方式を改め、要件定義・基本設計・詳細設計・実装・テスト・追跡性確認の各工程を独立したセッションとして順番にリレー実行するパイプラインを構築します。
- 各工程の区切りで所定の成果報告・作業依頼書を自動生成して内容の欠落がないか検査し、次の工程を担当するAIへ引き渡す仕組みを組み込みます。
- テスト工程では、ビルドおよびテスト検証が失敗した場合にローカルAIによる修正と再テストを規定回数まで反復し、連続失敗が上限に達したときのみクラウドAIへ自動エスカレーションして打開を図ります。
- あわせて、疑似実行および模擬環境を用いた一連の結合・総合検証を実施し、運用手順書とテスト成績書を整備します。

### 未対応時の影響・実害
- 工程別のAI選択設定や引き継ぎテンプレートが存在しても、実際の自動開発ループでは単一AIによる一括処理から脱却できず、クラウドAIの利用枠節約と品質維持を両立したハイブリッド運用を開始できません。
- テストの試行錯誤でも最初からクラウドAIを消費し続けるため、開発メンテナンスのコスト削減という本来の目的を達成できません。

### 実施による効果
- 計画・上流設計はクラウドAI、詳細設計・実装・反復テスト・最終審査はローカルAIが分担し、詰まった箇所だけクラウドAIが支援する省コストかつ堅牢な自動開発ワークフローが End-to-End で稼働します。
- 各工程の入出力が成果報告・作業依頼書で明確に区切られるため、小規模なコンテキスト枠しか持たないローカルAIでも安定した品質で作業を完遂できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** クラウドLLM（Antigravity Gemini 4）とローカルLLM（Hermes Agent / Ternary-Bonsai-2.5-27B ほか）を併用したハイブリッド開発ワークフローで日々のIssue消化・メンテナンスを行うメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** Stage A（`A-Plan`, `A-Review`）および Stage B（`B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `B-Review`）を工程別設定に従って独立セッションで順次リレー実行し、成果報告・作業依頼書の自動受け渡し・検証、および `B5-Test` でのローカル自己デバッグ反復とクラウドLLMへの条件付きエスカレーションを自動化したい
- **なぜなら (So that):** 先行基盤（#65・#66）を End-to-End の実運用パイプラインとして統合し、クラウドAIクォータの早期枯渇を防止しながら品質ゲート・V字モデル同時編集・Docker隔離・事前CI検査を厳守した自律開発を実現するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **工程分割リレー実行パイプラインの構築**（`scripts/autonomous_daemon.py`, `scripts/autonomous_config.json`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_gui_server.py` 連携）:
   - `execute_master_daemon_cycle` に工程分割リレー実行（既定の標準動作 `stage_execution_mode: "split"` を24H365D・手動共通の基本方針とし、設定・引数で明示指定された場合のみ退避互換経路 `"legacy_single"` を維持）を実装し、既存テスト群も `split` へ完全対応させる。
   - 実行順序を `A-Plan`（`stage_a`）→ `review_gate` → `A-Review`（`review_ai`）→（`multi_agent_gate.require_human_pbi_approval: true` 設定時は人間承認待機遷移）→ `B1-Req` → `B2-Arch` → `B3-Detail` → `B4-Impl` → `B5-Test` → `B6-RTM` → `dod`（Dockerコンテナ内事前自動検査）→ `B-Review`（`stage_b_review`）の各工程独立セッションとする。
   - 各工程の起動時に `resolve_stage_agent_config` で選択されたプロバイダ・モデル・思考レベル・`execution_options`（`context_window_tokens`, `require_docker_isolation`, `endpoint_url`, `escalation_*`）を適用し、テレメトリ（`active_sessions`, `worker_history`, チェックポイント）へ各工程実使用のプロバイダ・モデル・思考レベル・工程キー・環境区分を記録する。
   - `scripts/autonomous_config.json` および `get_default_agent_providers()` の全プロバイダ定義に、Stage B 分割工程（`B1-Req`〜`B6-RTM`）のコマンド／プロンプトテンプレートを同期追加し、JSON定義とPython定義の一致を維持する。
   - `B4-Impl` / `B5-Test` 等で `require_docker_isolation: true` が有効な場合、テスト・ビルド検証コマンドはホスト実行時に `docker compose run --rm app` へルーティングしてコンテナ隔離実行を保証し、ワーカー環境も `sandbox_monitor` の境界検査と整合させる。
2. **工程間「成果報告・作業依頼書」の自動生成・検証・受け渡し組込**:
   - #65 の7種テンプレート（`docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md`）に基づき、各工程境界で `docs/reports/handoff/{PBI_ID}/` 配下へハンドオフ文書（`01_a_plan_to_b1.md`〜`07_b6_review_report.md`）を生成・更新する。
   - 各ハンドオフ文書について、必須Frontmatter・4セクション構成・未置換プレースホルダ0件・Q-09（ホスト絶対パス・PII・ハングル文字非混入）を検証し、次工程のワーカーへ入力コンテキスト（`{handoff_path}` / 環境変数 `AUTONOMOUS_HANDOFF_PATH` / `AUTONOMOUS_STAGE_KEY` / `AUTONOMOUS_CONTEXT_WINDOW_TOKENS`）として引き渡す。
   - 各工程の終了時に7区分コミット規約（`[A-Plan]`, `[B1-Req]`〜`[B6-RTM]`）およびステータス遷移（`todo` → `in_progress` [`designing` → `implementing` → `testing`]）・V字モデル同時編集（`N/A` 空コミット許容条件含む）の整合を確認する。
   - `B-Review`（`stage_b_review`）へは `git diff` 要約・設計書参照・`06_b5_to_b6.md` を局所化入力として渡し、`REJECT`（`MUST` ≥1件）時は `07_b6_review_report.md` を出力して指定された差し戻し先工程（`B4-Impl` / `B5-Test` / `B6-RTM`）から再リレーする。
3. **ローカル自己デバッグ反復とクラウドLLMへの条件付きエスカレーション制御（`B5-Test`）**:
   - `B5-Test` 工程において、テスト実装・実行後の客観テスト検証（Dockerコンテナ内 `npm run build` / `unittest` 実行またはテスト注入チェッカー）が失敗した場合、当該工程の選択エージェント（既定ハイブリッド時はローカルLLM `hermes` / `ternary-bonsai-2.5-27b`）へ失敗ログと修正観点を渡して自己デバッグ反復を実行する。
   - 連続失敗回数が `execution_options.escalation_retry_threshold`（未設定時は既定 `3` 回、設定許容範囲 `1`〜`10`）に到達した場合のみ、`execution_options.escalation_agent_provider` / `escalation_model_name` / `escalation_thinking_level`（既定ハイブリッド時はクラウドLLM `antigravity` / `gemini-4-neon` / `medium`）へ自動エスカレーションし、累積失敗コンテキストを引き継いで突破実行を試行する。
   - エスカレーション実行結果および解決有無を `worker_history` と `06_b5_to_b6.md`（エスカレーション有無欄）へ記録する。エスカレーション後も失敗する場合、エスカレーション先未設定で上限到達した場合、または `cli_missing` 発生時は空完了を遮断し、保留状態（`escalated_issues` 登録・アクティブセッション解放）へ安全に隔離する。
4. **End-to-End 結合検証・運用手順書・テスト成績書整備**:
   - モックワーカー・モックテストチェッカー・`--simulate-workers` を用いた単体・結合・総合テストを実装し、全工程リレー、ハンドオフ文書生成/検証/受け渡し、`B5-Test` 自己デバッグ反復＆クラウドLLMエスカレーション、事前CI自動検査（`dod`）、`B-Review` 独立審査および差し戻し再実行を検証する。
   - 運用手順書（`IPA_FRAMEWORK_SETUP.md`）およびテスト成績書（`docs/04_test/02_test_report.md`）を更新する。

### 2.2 やらないこと (Out of Scope)
- 新規PyPI/NPMパッケージの追加（Python標準ライブラリのみで実装する）。
- `stage_agents` 設定スキーマおよび GUI 設定パネルの基本設計変更（`PBI-055` で完了済み）、ならびに `PBI-056` / `PBI-057` の対象事項。
- 完了済み過去PBIや履歴コミットの改変、および GitHub 上での自動 `main` マージ（PRドラフト生成までをAI自律上限とする）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `stage_execution_mode` が既定 `"split"`（または明示指定 `"split"`）かつ工程別 `stage_agents`（推奨ハイブリッド設定または個別上書き設定）が構成された環境, When `execute_master_daemon_cycle` を実行する, Then Stage A（`A-Plan` → `review_gate` → `A-Review`）通過後に Stage B が単一 `stage_b` ではなく `B1-Req` → `B2-Arch` → `B3-Detail` → `B4-Impl` → `B5-Test` → `B6-RTM` の6工程独立セッションとして順次リレー実行され、各工程に割り当てられたプロバイダ・モデル・思考レベル・`execution_options` が適用・記録されること。
- [x] **AC-2:** Given `stage_execution_mode: "split"` で各工程が順次完了する状態, When 各工程境界を通過する, Then `docs/reports/handoff/{PBI_ID}/` 配下へ `01_a_plan_to_b1.md`〜`07_b6_review_report.md` が対応テンプレート準拠で自動生成され、必須Frontmatter・4セクション・未置換プレースホルダ0件・Q-09（ホスト絶対パス/PII/ハングル文字0件）の検証を通過した上で次工程ワーカーへ入力コンテキストとして引き渡されること。
- [x] **AC-3:** Given `B5-Test` にローカルLLMエージェントとクラウドLLMエスカレーション先（閾値 `N` 回：`1`〜`10`）が設定され、テスト検証が連続失敗する状態, When `B5-Test` の自己デバッグ反復を実行する, Then 失敗1回目から `N-1` 回目まではローカルLLMエージェントのみで失敗フィードバックを引き継ぎながら再試行し、連続失敗が `N` 回に到達した時点でのみエスカレーション先クラウドLLMエージェントが起動されて突破試行・履歴および `06_b5_to_b6.md` への記録が行われること（エスカレーション後も失敗時・未設定で上限超過時は `escalated_issues` へ隔離されること）。
- [x] **AC-4:** Given `B6-RTM` 完了後に事前CI検査（`dod`）および `B-Review`（`stage_b_review`）が実行される状態, When `B-Review` が `REJECT`（`MUST` ≥1件）で差し戻し先工程を指定した場合と `PASS` した場合を検証する, Then `REJECT` 時は `07_b6_review_report.md` が生成されて指定工程（例：`B4-Impl` または `B5-Test`）からリレー再実行され、`PASS` 時のみ PBI が `docs/backlog/done/` へ移動され PR ドラフトが生成されること。
- [x] **AC-5:** Given 設定・引数で明示指定された退避互換モード（`stage_execution_mode: "legacy_single"`）または `multi_agent_gate.require_human_pbi_approval: true`・CLI未導入（`cli_missing`）異常系が与えられる状態, When デーモンサイクルを実行する, Then 明示 `"legacy_single"` 指定時は単一 `stage_b` 退避経路で完走し、`require_human_pbi_approval: true` 時は `A-Review` 後に待機遷移し（`[APPROVE: PBI-xxx]` 指示後に再開）、CLI未導入時は空振り成功を返さず `CLI_AGENT_MISSING_SKIPPED` として安全隔離されること。
- [x] **AC-6:** Given 工程分割ハイブリッドワークフローの設計図書差分・全行直上平易コメント規則準拠実装・単体/結合/総合テスト・運用手順書およびテスト成績書更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行する, Then 全コマンドが終了コード `0`（ビルドエラー0件・テスト全件合格・RTM断絶0件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013` 24H365D自律開発デーモン基盤機能）
  - 基本設計: `docs/02_basic_design/01_system_architecture.md`, `02_functional_specification.md`（`FNC-013`）, `03_external_interface_specification.md`（`EXT-CLI-003`, `EXT-CLI-005`, `ERR-VAL-*` / `ERR-ENV-*`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`（`MOD-AUT-001` / `PRG-AUT-003`）, `05_file_format_specification.md`, `06_data_structure_specification.md`
  - 運用手順書・テスト: `IPA_FRAMEWORK_SETUP.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** あり（`scripts/autonomous_config.json` への工程分割実行設定 `daemon.stage_execution_mode` / `multi_agent_gate.require_human_pbi_approval` / 分割工程 `worker_commands` 追加、`autonomous_dev_loop.py run-daemon` 任意CLIオプション追加、既存設定に対する後方互換維持）。
- **確定方針（人間承認済み）:**
  - **`HC-67-01`（承認確定）**: 24H365D・手動ともに基本的に `"split"` を標準採用し、テスト群も `"split"` へ完全対応する。`"legacy_single"` は設定・引数で明示指定した場合の退避経路として残す。
  - **`HC-67-02`（案A採用確定）**: `multi_agent_gate.require_human_pbi_approval` を新設し、24H365D 既定値は `false`（`ROLE-ARCH` の `PASS` で自動移行）、`true` 指定時のみ `A-Review` 通過後に `PBI_APPROVAL_PENDING` として待機し `[APPROVE: PBI-xxx]` 指示後に再開する。
  - **`HC-67-03`（案A採用確定）**: AIワーカー呼出（ホストCLI / HTTP `llama-server`）とビルド・テスト検証実行（`docker compose run --rm app` 強制隔離）の二層分離を正式設計とし、`require_docker_isolation: true` 工程の検証コマンドをコンテナ隔離実行して監査記録するとともに、`sandbox_monitor` との境界整合を確保する。
  - **`SHOULD-1` / `SHOULD-2`（今回対応確定）**: オーケストレーター主導のハンドオフテンプレート展開・検証ヘルパー、中間工程失敗時リトライ／隔離境界の詳細設計、および `autonomous_config.json`・`get_default_agent_providers()`・両CLIエントリポイントの完全同期を今回すべて対応する。
  - **【矛盾解消済み】`B5-Test` エスカレーション上限値と `max_stage_b_review_retry` の分離**: ローカル自己デバッグ反復閾値（`escalation_retry_threshold`: `1`〜`10`、既定 `3`）は `B5-Test` 内のテストループ専用であり、Stage B 最終独立レビュー差し戻し上限（`max_stage_b_review_retry`: 既定 `2`）とは独立に制御する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013` (`REQ-FNC-013-AC21`, `REQ-FNC-013-AC22`), `REQ-FNC-014` (`REQ-FNC-014-AC16`)
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` (`FN-AUT-006`, `FN-AUT-007`, `FN-AUT-022`, `FN-AUT-023`, `FN-AUT-039`, `FN-AUT-162`〜`FN-AUT-166`, `INT-AUT-162`〜`INT-AUT-166`, `DAT-TYP-011`, `DAT-TYP-024`, `DAT-FIL-005`), `MOD-AUT-002` (`FN-AUT-011`, `FN-AUT-047`)
- **追加・更新したテストID:** `TEST-UT-034`, `TEST-UT-035`（`[B3-Detail]` 同時追記）、`TEST-IT-030`, `TEST-IT-031`（`[B2-Arch]` 同時追記）、`TEST-ST-042`, `TEST-ST-043`（`[B1-Req]` 同時追記）
