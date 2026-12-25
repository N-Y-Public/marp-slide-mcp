---
pbi_id: "PBI-082"
title: "監視GUIの孤立セッション整理・ロック解除用新規4ヘルパー関数への個別仕様ID・@specタグ整備"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [93]
related_req_ids: ["REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-UT-074"]
---

# [PBI-082] 監視GUIの孤立セッション整理・ロック解除用新規4ヘルパー関数への個別仕様ID・@specタグ整備

> 関連 GitHub Issue: [#93 - feat: gui/app.jsの孤立セッション整理・ロック解除用新規4ヘルパー関数に個別の@specタグを整備](https://github.com/N-Y-Public/marp-slide-mcp/issues/93)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発運用の監視画面に追加した孤立セッション整理およびロック解除の補助処理4件は、既存の環境監視一覧描画処理の仕様識別子を共用している。
- 動作および現在の自動追跡検査に支障はないものの、保守や品質監査の際に「どの画面補助処理がどの設計仕様に対応するか」を個別に逆引きしにくい状態となっている。

### 作業内容
- 対象の画面補助処理4件それぞれに対して、個別の内部設計識別子およびプログラム仕様識別子を採番し、内部設計図書とプログラム設計図書へ追記する。
- 監視画面の実装側にある対応識別子の注記を、既存識別子の共用から個別識別子へ差し替える。
- 個別識別子の整合性を検証する単体テストと要件追跡マトリクスを更新し、全自動検査が問題なく通過することを確認する。
- なお、画面の見た目および動作仕様そのものは変更しない。

### 未対応時の影響・実害
- 将来、監視画面の補助処理を変更または監査する際に、既存の環境監視一覧描画処理と個別補助処理の対応関係を目視で切り分ける手間が残る。
- 設計書と実装のトレーサビリティ粒度が不均一になり、影響範囲調査の正確性が低下する。

### 実施による効果
- 監視画面の補助処理4件と設計図書の対応関係が1対1で明確になり、保守・レビュー・影響範囲調査の正確性と効率が向上する。
- 動作仕様へ一切の副作用を与えず、設計と実装の追跡品質を均質化できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発運用監視GUIの保守・品質監査を行う開発者および `ROLE-QA` / トレーサビリティ監査者
- **〜したい (I want to):** `gui/app.js` に追加された孤立セッション整理・ロック解除用の4ヘルパー関数に個別の `FN-AUT-*` / `INT-AUT-*` IDと `@spec` タグを割り当てて設計書・RTMと1対1で紐付けたい
- **なぜなら (So that):** `EXT-AUT-008` / `PBI-081` 関連UIロジックの逆引き視認性と影響範囲調査の正確性を高めるため（Issue #55 / `PBI-081` Stage B 最終独立レビュー指摘 `SHOULD-R2-1`）

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **個別仕様IDの採番と詳細設計書追記（`docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`）**
   - 以下の4関数に個別 `INT-AUT-*` / `FN-AUT-*` ID（予定: `222`〜`225`、`B3-Detail` で確定）を採番して追記する：
     1. `_getSelectedEnvRepoId()`（`gui/app.js` L1496-1503）
     2. `openEnvConfirmDialog()`（`gui/app.js` L1508-1530）
     3. `closeEnvConfirmDialog()`（`gui/app.js` L1532-1544）
     4. `_ensureEnvCleanupHandlersBound()`（`gui/app.js` L1546-1643）
2. **`gui/app.js` の `@spec` タグ更新**
   - 上記4関数直上の `@spec FN-AUT-078 INT-AUT-078 ...`（L1496, L1508, L1532, L1546）のID部分のみをそれぞれ採番した個別 `FN-AUT-*` / `INT-AUT-*` へ差し替える（末尾識別子語・ロジック・DOM構造・動作仕様は一切変更しない）。
3. **単体テスト・成績書・RTM更新および自動検証**
   - `docs/04_test/01_test_specification.md` に個別 `@spec` タグおよび `FN-AUT-*`/`INT-AUT-*` 対応を検証する単体テスト（予定: `TEST-UT-074`）を追記し、`tests/test_autonomous_ops_gui.py` へ静的検証テストを追加する。
   - `docs/04_test/02_test_report.md` および `docs/05_traceability/01_traceability_matrix.md` を更新し、Docker コンテナ内で `node --check gui/app.js`・`npm run build`・追加テスト・`verify_rtm.py` を実行して全件合格を確認する。
   - `[B1-Req]` は既存 `REQ-FNC-014` の範囲内（機能変更なし）であり総合テスト仕様も変更不要のため `chore: N/A` 空コミット、`[B2-Arch]` は外部I/F変更なし・結合テスト仕様も変更不要のため `chore: N/A` 空コミットとする。

### 2.2 やらないこと (Out of Scope)
- `gui/app.js`、`gui/index.html`、`gui/styles.css`、`scripts/autonomous_gui_server.py` の機能ロジック変更。
- `loadAndRenderEnvironmentsDrawer()` 自身の `FN-AUT-078` / `INT-AUT-078` ID変更。
- `PBI-081` 以外の既存フロントエンド関数の `@spec` 再採番。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docs/03_detail_design/02_internal_interface_specification.md` および `docs/03_detail_design/03_program_specification.md` に4関数の個別仕様ID（`INT-AUT-222`〜`225`, `FN-AUT-222`〜`225`）が追記された状態, When 各仕様書の記述内容と `gui/app.js` の実コード引数・戻り値・処理内容を突合する, Then 4関数すべての入出力・目的・例外なし（または既存挙動）が実コードと一致し、`DOC-GOV-003`/`DOC-GOV-004` の構文違反が `0` 件であること。
- [x] **AC-2:** Given `gui/app.js` の4関数（`_getSelectedEnvRepoId`, `openEnvConfirmDialog`, `closeEnvConfirmDialog`, `_ensureEnvCleanupHandlersBound`）の `@spec` タグが個別IDへ更新された状態, When 対象テスト（`TEST-UT-074`）および `node --check gui/app.js` を実行する, Then 4関数直上に `FN-AUT-078`/`INT-AUT-078` が残存せず、個別 `FN-AUT-222`〜`225` / `INT-AUT-222`〜`225` が各1箇所ずつ存在し、ロジック変更差分が `0` 行かつ構文エラー `0` 件であること。
- [x] **AC-3:** Given `docs/05_traceability/01_traceability_matrix.md` に `PBI-082` の追跡行（`REQ-FNC-014` ↔ `FN-AUT-222`〜`225` ↔ `TEST-UT-074` ↔ `TRS-UT-074-R01`）が追記された状態, When Docker コンテナ内で `verify_rtm.py` および `npm run build` を実行する, Then 双方とも終了コード `0`（トレーサビリティ断絶 `0` 件・図書構文違反 `0` 件）で合格し、変更箇所の Q-09 衛生違反（個人実名・ホスト絶対パス・秘密鍵・ハングル文字）が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-014`（機能要件の変更なし、追跡紐付け先のみ参照）
  - `MOD-AUT-002` / `PRG-AUT-006`（`docs/03_detail_design/02_internal_interface_specification.md` v1.40.0、`docs/03_detail_design/03_program_specification.md` v1.51.0 `2.12.44`〜`2.12.47`）
  - `gui/app.js`（L1496, L1508, L1532, L1546 の `@spec` コメント4行のみ変更）
  - `tests/test_autonomous_ops_gui.py`（`@test TEST-UT-074` 静的整合テスト追加）
  - `docs/04_test/01_test_specification.md`、`docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** なし（コメント・設計書・テスト・RTMのみの非機能保守改善）。
- **曖昧さ4分類の整理:**
  - **【未定義】** なし（対象4関数・変更範囲・完了条件・既存ID不変条件を明記済み）。
  - **【多義】** なし。
  - **【暗黙】** `verify_rtm.py` の `[RTM-ORPHAN-FN]` を回避するため、新規 `FN-AUT-222`〜`225` を `REQ-FNC-014` および `TEST-UT-074` と RTM 上で双方向接続する必要がある → §2.1.3 に明記済み。
  - **【矛盾】** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-014`（変更なし・参照のみ、`[B1-Req]chore: N/A`）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-002` / `PRG-AUT-006`（`INT-AUT-222`〜`225`, `FN-AUT-222`〜`225`、`2.12.44`〜`2.12.47`）（Stage B-3）
- **追加・更新したテストID:** `TEST-UT-074`（Stage B-3）
- **Stage B 最終独立レビュー（`ROLE-QA` / `REV-PBI-082-SB`）:** `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD`: 1件［バックログ切り出し推奨: `SHOULD-1` `docs/05_traceability/01_traceability_matrix.md` `## 2.2 集計` の手動集計値陳腐化解消・自動同期化］ / `NITS`: 2件）
