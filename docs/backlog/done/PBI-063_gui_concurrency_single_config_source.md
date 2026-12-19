---
pbi_id: "PBI-063"
title: "GUIからの並行数変更対応と唯一の変更口ファイル更新方式への統一"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [69]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-050", "TEST-IT-037", "TEST-UT-044", "TEST-UT-045"]
---

# [PBI-063] GUIからの並行数変更対応と唯一の変更口ファイル更新方式への統一

> 関連 GitHub Issue: [#69 - feat: GUIからの並行数変更対応と唯一の変更口ファイル更新方式への統一（#58 SHOULD-2 切り出し）](https://github.com/N-Y-Public/marp-slide-mcp/issues/69)（Related to [#58](https://github.com/N-Y-Public/marp-slide-mcp/issues/58) / `PBI-060` Stage A `SHOULD-2`）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 先行する改修により、夜間自動開発の本体側では「手元の作業枝分かれを順番に積み上げて管理する方式」が既定となり、この方式の有効時は作業の衝突を防ぐため並行処理数を 1 件に制限する仕組みが導入されました。
- 一方で、運用管理画面およびその裏側の処理では、並行処理数の許容範囲が旧来のまま 10 件や 20 件まで通ってしまう状態が残っており、本体側の制限と連動していません。
- さらに、画面上の運用設定パネルと起動管理パネルの 2 か所から設定値を変更できる構造になっており、変更の反映先も設定ファイル内の複数箇所と起動時の上書き指定へ分散しているため、設定の食い違いが起きやすい課題があります。

### 作業内容
- 運用管理画面から並行処理数および枝分かれ管理方式の設定を変更できるようにしつつ、画面からの変更はすべて唯一の設定ファイルを更新する方式へ一本化します。
- リポジトリごとの並行処理数は枝分かれ管理方式の制約と連動させ、全リポジトリ合算の並行処理数上限は端末の物理資源保護のため 10 件までに統一し、画面表示・設定保存入口・起動入口のすべてで共通基準により検証・案内します。
- 既存の自動テストについても、単一積み上げ方式と並行処理数の新しい制約に適合するよう整合を取ります。

### 未対応時の影響・実害
- 画面上では並行処理数を増やせるように見えても、実際の自動開発起動時に制約違反で失敗したり、保存設定と実行時の設定値が食い違って意図しない動作を引き起こすおそれがあります。
- 変更入口が複数に分かれたままだと、今後の設定項目追加時に片側の更新漏れや検証不整合が再発しやすくなります。

### 実施による効果
- 唯一の設定ファイルを正本とした単一の更新経路へ整理されるため、画面で変更した設定内容と実際の自動開発の動作が常に一致し、設定の二重管理による不整合を防止できます。
- 枝分かれ管理方式ごとのリポジトリ単位制限と全リポジトリ合算の物理上限が画面・保存・起動の全経路で連動するため、運用担当者が誤った組み合わせを設定した際も即座に分かりやすい案内を受けられます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発デーモンおよび運用監視GUIを利用するリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 運用監視GUIから並行数（`max_concurrent_issues`）および関連設定を変更できるようにしつつ、GUIからの変更経路を「唯一の変更口に入力する正本設定ファイル（`scripts/autonomous_config.json`）を更新する単一方式」へ統一し、`branch_strategy == "local_stacked"`（既定）時のリポジトリ単位制約（`1`件）および全有効リポジトリ合算の物理リソース上限（`10`件）と一貫して連動させたい
- **なぜなら (So that):** 設定反映先（`daemon.*` と `repositories[0].*`、および `SCR-011` 設定保存と `SCR-012` 起動オプション）の分散による不整合や検証漏れを構造的に排除し、保存入口・起動入口・UIのすべてで安全な制約チェック（`[ERR-VAL-006]`）を保証するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **唯一の変更口ファイル（`scripts/autonomous_config.json`）更新方式への一本化**（`HC-69-01` 案A確定・`SHOULD-1` 対応）:
   - GUI からの設定変更（`branch_strategy`, `poll_interval_seconds`, `repositories[]` 各項目の `repo_id`, `enabled`, `local_rel_path`, `max_concurrent_issues`, `active_agent_provider`, `model_name`, `thinking_level`, `env_policy`, `state_file_path`, `stage_agents`, および `sandbox_monitor`）はすべて `SCR-011` → `PUT /api/v1/config/repositories` を唯一の変更窓口とし、単一の設定更新・検証ヘルパー経由で正本ファイル `scripts/autonomous_config.json`（`daemon.*` と `repositories[0].*` の双方を整合同期）を原子的に更新する。
   - `SCR-012`（デーモン起動管理ドロワー）に重複していた設定入力欄（プロバイダ・モデル・思考レベル・ポーリング間隔・並行数）は廃止して正本設定の読み取り専用サマリー＋`SCR-011` 誘導導線へ一本化し、`POST /api/v1/daemon/start` は実行時フラグ（`simulate_workers`, `fetch_github`）を主入力として `scripts/autonomous_config.json` の正本値で起動する（API 後方互換として `agent_provider`, `model_name`, `thinking_level`, `poll_interval_seconds`, `max_concurrent_issues`, `github_repo` が直接渡された場合も同一の検証規則を適用し、不整合・未許可値を拒否する）。
   - `scripts/autonomous_daemon.py` の `main()` および `run_master_orchestrator_daemon()` は、`--max-concurrent-issues`, `--poll-interval`, `--agent-provider`, `--model-name`, `--thinking-level`, `--github-repo`, `--branch-strategy` の CLI 引数が明示指定されない場合に `default=1` 等で設定ファイルを上書きせず、`scripts/autonomous_config.json` の値を正本参照するよう整合させる（`NITS-1` 対応）。
2. **GUI 上での `branch_strategy`・並行数変更対応と2段階制約（リポジトリ単位＋合算上限）・型検証の統一**（`HC-69-02`・`HC-69-04`・`HC-69-05`・`HC-69-06` 案A確定・`SHOULD-2` 対応）:
   - `GET /api/v1/config` および `SCR-011` に `daemon.branch_strategy`（`"local_stacked"` [既定・単一スタック直列] / `"current_branch"` [並行実行許可]）の参照・変更対応を追加し、`PUT /api/v1/config/repositories` での検証・保存を可能にする。
   - **リポジトリ単位制約（`HC-69-02`・`HC-69-05` 確定方針）**: `branch_strategy` の並行数制約はリポジトリ単位で適用し、`branch_strategy == "local_stacked"` 有効時は有効な全リポジトリ（`repositories[]` 内の `enabled == true` の各リポジトリ）について各リポジトリ内の `max_concurrent_issues == 1` を強制する（別リポジトリ同士であればそれぞれ `1` ずつ並行可能。1件でも `> 1` があれば HTTP 400 `[ERR-VAL-006]` 拒否）。`branch_strategy == "current_branch"` 有効時は各リポジトリで `1〜10` の整数を許可する。
   - **全リポジトリ合算物理リソース上限（`HC-69-04` 確定方針）**: PC の物理リソースを保護するため、各リポジトリ個別値 `1〜10` かつ**有効な全リポジトリの `max_concurrent_issues` 合計値が `1〜10`（`<= 10`）** であることを全経路（`_update_repositories_config`, `validate_daemon_start_params`, `SCR-011` UI）で強制し、超過時および `bool` / `float` / 非数値 / `<= 0` / `branch_strategy` 未定義値・空文字・非文字列指定時は HTTP 400 `[ERR-VAL-006]` で拒否し、設定ファイルを書き換えない。
   - `gui/index.html` および `gui/app.js`（`SCR-011` / `SCR-012`）では、`branch_strategy == "local_stacked"` 選択時に各リポジトリの並行数入力欄を `1` に制約・注記表示し、`"current_branch"` 選択時に `1〜10` の編集と合算上限 `10` のガイダンスを表示する。またデーモン `RUNNING`/`STOPPING` 中の保存も検証付きで許可（HTTP 200）し、`#cfg-save-feedback` へ次回サイクル／再起動後反映の案内を表示する。不正JSONは HTTP 400 `[ERR-VAL-006]`、想定外例外は HTTP 500 `[ERR-SYS-999]` で受け止める。
3. **既存回帰テストの前提整合および新規テスト追加**（`HC-69-03` 案A確定・`SHOULD-2` 対応）:
   - `tests/test_autonomous_ops_gui.py`（L590 等）および `tests/test_per_stage_agent_selection.py`（L568 等）の既存テストは本来の検証目的（設定PUT疎通・`stage_agents` 永続化）を維持しつつ前提（`1` または一時設定 `current_branch`）へ整理し、リポジトリ単位 `local_stacked` 制約・全リポジトリ合算 `<= 10` 上限・型不正・唯一設定ファイル同期・`SCR-011`/`SCR-012` UI連動を検証する単体／結合／総合テストを追加する。

### 2.2 やらないこと (Out of Scope)
- デーモン本体のローカルスタック連鎖管理仕様（`PBI-060` 完了済み）やローカル Squash 公開エンジン（`PBI-061` 完了済み）の Git 操作ロジック変更。
- 複数リポジトリを同時に異なる `branch_strategy` で並列スケジューリングする新機能の追加。
- 新規 PyPI / NPM 外部パッケージの追加（Python 標準ライブラリおよび既存の Web SPA 資産のみで実装する）。
- 既存の `docs/backlog/todo/PBI-057_*.md` や完了済み PBI の変更。

### 2.3 曖昧さ4分類チェック結果
- **【暗黙】1. `SCR-011`・`SCR-012` 入力統合方式（`HC-69-01`）**: 案A確定（`SCR-012` 重複入力欄廃止・読み取り専用サマリー＋`SCR-011` 誘導、`SCR-011` → `scripts/autonomous_config.json` 単一更新、`POST /api/v1/daemon/start` API後方互換検証維持）。
- **【未定義】2. `branch_strategy` GUI 編集可否とリポジトリ単位意味（`HC-69-02`）**: 案A確定（`GET /api/v1/config` と `SCR-011` へ追加。`branch_strategy` の並行数制約はリポジトリ単位とし、別リポジトリ間は並行許容）。
- **【矛盾】3. 既存テスト前提更新方針（`HC-69-03`）**: 案A確定（既存テストは検証目的を維持して前提調整し、`local_stacked` 拒否テストを新規追加）。
- **【未定義】4. `max_concurrent_issues` 共通上限値と合算意味（`HC-69-04`）**: 案A確定（PC物理リソース保護のため、全有効リポジトリ合算で `1〜10` の上限を強制）。
- **【未定義】5. 複数リポジトリ登録時の `local_stacked` 適用範囲（`HC-69-05`）**: 案A確定（`local_stacked` 有効時は全有効リポジトリで各リポジトリ内同時処理数を `1` に制約）。
- **【未定義】6. デーモン稼働中設定変更の扱い（`HC-69-06`）**: 案A確定（検証付き保存を HTTP 200 で許可し、`#cfg-save-feedback` へ次回サイクル／再起動後反映を案内表示）。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD・NITS 決定記録）
> Stage A 独立レビュー（`REV-PBI063-STAGEA-03`）後、メンテナー（`ROLE-MAINTAINER`）が以下のとおり全項目を決定し Stage B 着手を承認した。未決の `HUMAN-CHECK` は 0 件。

- **`HC-69-01`（案A 確定）**: `SCR-012` の重複設定入力欄を廃止し読み取り専用サマリー＋`SCR-011` 導線へ一本化。GUI 変更は `SCR-011` → `PUT /api/v1/config/repositories` → `scripts/autonomous_config.json` を唯一の変更窓口とし、`POST /api/v1/daemon/start` は API 後方互換入力に対しても同一検証規則を適用する。
- **`HC-69-02`（案A 確定）**: `GET /api/v1/config` と `SCR-011` に `branch_strategy` 選択UIを追加する。ここでの並行数制約は**リポジトリ単位**の並行数（別リポジトリ同士であれば並行可）とし、`local_stacked` 時は各有効リポジトリ `1`、`current_branch` 時は各リポジトリ `1〜10` を許可する。
- **`HC-69-03`（案A 確定）**: 既存テスト（`tests/test_autonomous_ops_gui.py`, `tests/test_per_stage_agent_selection.py`）は本来の検証目的を保持したまま前提を更新し、`local_stacked` 時 `max_concurrent_issues > 1` の HTTP 400 `[ERR-VAL-006]` テストを新規追加する。
- **`HC-69-04`（案A 確定）**: PC の物理リソース保護のため、全経路の `max_concurrent_issues` 上限を **`1〜10`** に統一し、**全有効リポジトリの合計並行数が `<= 10`** であることを強制する。
- **`HC-69-05`（案A 確定）**: `branch_strategy == "local_stacked"` 有効時は、`repositories[]` 内のすべての有効リポジトリにおいて各リポジトリ内で同時に扱う Issue を `1` 件までとする。
- **`HC-69-06`（案A 確定）**: デーモン稼働中（`RUNNING`/`STOPPING`）の正当な設定保存は HTTP 200 で許可し、UI（`#cfg-save-feedback`）に次回サイクル／再起動後反映を案内表示する。
- **`SHOULD-1`・`SHOULD-2`・`NITS-1`・`NITS-2`（全件今回対応確定）**: 二重キー同期ヘルパー集約、CLI 未指定時正本参照（対象全フラグを設計書へ列挙）、GUI 連動制約表示、および JS/DOM 結合検証テストを本 PBI で実装・検証する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` において `daemon.branch_strategy` が `"local_stacked"` である状態（または更新ペイロード内で `"local_stacked"` を指定した状態）, When `PUT /api/v1/config/repositories` に対して有効リポジトリ（`repositories[0]` または2件目以降）に `max_concurrent_issues: 2` を含むJSONを送信したとき, Then HTTP 400 と `error_code: "ERR-VAL-006"` が返却され、`scripts/autonomous_config.json` が書き換えられないこと。
- [x] **AC-2:** Given `scripts/autonomous_config.json` において `daemon.branch_strategy` が `"local_stacked"` である状態, When `POST /api/v1/daemon/start` または `validate_daemon_start_params` に対して `max_concurrent_issues: 2` を指定して起動要求したとき, Then `[ERR-VAL-006]` による HTTP 400（`ValueError`）で起動が拒否され、デーモンサブプロセスが起動されないこと。
- [x] **AC-3:** Given `scripts/autonomous_config.json` を正本設定ファイルとして参照する状態, When `PUT /api/v1/config/repositories` に対して `branch_strategy: "current_branch"` かつ `max_concurrent_issues: 2`（および `poll_interval_seconds`, `active_agent_provider`, `model_name`, `thinking_level`）を送信したとき, Then HTTP 200 が返却されて `scripts/autonomous_config.json` 内の `daemon.*` と `repositories[0].*` が同一値へ原子的に同期保存され、`GET /api/v1/config` および引数省略時の `validate_daemon_start_params`・`run_master_orchestrator_daemon` のすべてが同じ `branch_strategy: "current_branch"` と `max_concurrent_issues: 2` を参照すること。
- [x] **AC-4:** Given `branch_strategy == "local_stacked"` で有効リポジトリ2件（各 `max_concurrent_issues: 1`, 合計 `2`）または `branch_strategy == "current_branch"` で複数リポジトリ合算が `10` 以下・`11` 以上の設定ペイロード, When `PUT /api/v1/config/repositories` または `validate_daemon_start_params` を実行したとき, Then `local_stacked` かつ各リポジトリ `1`（合計 `2 <= 10`）は HTTP 200 で許可され、有効リポジトリ合算が `11` 以上となる構成は HTTP 400 `[ERR-VAL-006]` で拒否されること。
- [x] **AC-5:** Given GUI 画面（`SCR-011` および `SCR-012`）を開いた状態, When `SCR-011` の `branch_strategy` 選択UIで `"local_stacked"` を選択したとき, Then 各リポジトリの `max_concurrent_issues` 入力欄が値 `1` に制約されて制約メッセージが表示され、`"current_branch"` を選択したときは `1〜10`（全有効リポジトリ合算上限 `10`）の整数編集が有効化され、さらに `SCR-012` 上に重複入力欄のない正本設定サマリーと `SCR-011` 誘導導線が表示されて保存時に `PUT /api/v1/config/repositories` のみが実行されること。
- [x] **AC-6:** Given `PUT /api/v1/config/repositories` および `validate_daemon_start_params` を呼び出す状態, When `branch_strategy` に未定義文字列（`"invalid_mode"`）・空文字（`""`）・非文字列（`123`）、または `max_concurrent_issues` に下限未満（`0`, `-1`）・上限超過（`11`）・真偽値（`True`/`False`）・小数（`1.5`）・非数値文字列（`"abc"`）を指定したとき, Then すべての入力で HTTP 400（`ValueError` `[ERR-VAL-006]`）が返却され、`scripts/autonomous_config.json` が変更・破損しないこと。
- [x] **AC-7:** Given GUIサーバーが稼働している状態, When 不正JSON構文の送信、設定保存中の想定外内部例外の発生、またはデーモン `RUNNING` 中の正当な設定保存を実行したとき, Then 不正JSONには HTTP 400（`ERR-VAL-006`）、想定外内部例外には HTTP 500（`ERR-SYS-999`）が返却され、デーモン `RUNNING` 中の保存時は HTTP 200 で保存されて `#cfg-save-feedback` へ次回サイクル／再起動後反映の案内が表示されること。
- [x] **AC-8:** Given PBI-063 の設計図書差分・全行直上平易コメント規則準拠実装・単体/結合/総合テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`, `REQ-NFR-005`）
  - 基本設計: `docs/02_basic_design/02_functional_specification.md`（`FNC-013`, `FNC-014`, `FNC-015`）, `03_external_interface_specification.md`（`EXT-CLI-005`, `EXT-AUT-004`, `EXT-AUT-005`, `ERR-VAL-006`, `ERR-SYS-999`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`（`MOD-AUT-001`, `MOD-AUT-002`）, `02_internal_interface_specification.md`, `03_program_specification.md`（`PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-006`, `PRG-AUT-007`）, `05_file_format_specification.md`（`DAT-FIL-005`）, `06_data_structure_specification.md`（`DAT-TYP-011`, `DAT-TYP-016`, `DAT-TYP-018`）, `07_screen_specification.md`（`SCR-011`, `SCR-012`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** `scripts/autonomous_config.json`（`DAT-FIL-005`）を唯一の正本入力ファイルとして更新経路を一本化し、`GET /api/v1/config` / `PUT /api/v1/config/repositories`（`EXT-AUT-004`）および `POST /api/v1/daemon/start`（`EXT-AUT-005`）の設定検証・反映仕様を整理する。MCP ツール・Marp テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC29`, `REQ-FNC-014-AC19`, `REQ-FNC-015-AC09`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002` (`FN-AUT-007`, `FN-AUT-010`, `FN-AUT-040`, `FN-AUT-053`, `FN-AUT-079`, `FN-AUT-080`, `FN-AUT-086`, `FN-AUT-087`, `FN-AUT-090`, `FN-AUT-100`, `FN-AUT-101`, `FN-AUT-167`, `FN-AUT-178`, `INT-AUT-051`, `INT-AUT-087`, `INT-AUT-100`, `INT-AUT-101`, `INT-AUT-167`, `INT-AUT-178`, `DAT-FIL-005-F04/F06`, `DAT-TYP-016-F06/F10`, `DAT-TYP-018-F03`, `SCR-011`, `SCR-012`)
- **追加・更新したテストID:** `TEST-ST-050`（`[B1-Req]` 同時編集）, `TEST-IT-037`（`[B2-Arch]` 同時編集）, `TEST-UT-044`, `TEST-UT-045`（`[B3-Detail]` 同時編集）
- **Stage B 最終独立品質レビュー結果:** 担当 `ROLE-QA`（独立サブエージェント、`tpl_94_independent_review.md` §2.2 7観点・4区分）。初回レビュー（`REJECT`: `MUST=3`, `SHOULD=2`, `NITS=2`）を全件是正し、是正コミット `023641f` の再監査にて **`PASS`（`MUST=0`, `HUMAN-CHECK=0`, `SHOULD=0`, `NITS=0`）** を確認したため `docs/backlog/done/` へ完了移行。
