---
pbi_id: "PBI-080"
title: "ルート自己参照シンボリックリンク拒否・403判定残り箇所共通化・直接テスト補強・Frontmatter版同期"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [] # PBI-079 (Issue #89) Stage B 最終独立レビュー SHOULD-1〜4 切り出し
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: []
---

# [PBI-080] ルート自己参照シンボリックリンク拒否・403判定残り箇所共通化・直接テスト補強・Frontmatter版同期

> 関連 GitHub Issue: なし（`PBI-079` Stage B 最終独立レビュー `SHOULD-1`〜`SHOULD-4` 切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 状態記録ファイル分離の整理作業（`PBI-079`）の最終品質レビューにおいて、実害はないものの、保存時の早期検知、残るエラー判定の共通化、直接テストの網羅強化、設計書冒頭の版数と改版履歴の同期について4件の改善候補が確認された。

### 作業内容
- 保存時の設定検証で、プロジェクト最上位フォルダ自身を指す別名リンクも早期に拒否できるよう検査を補強する。
- 監視画面の更新確認経路に残る権限拒否コードの固定値と、生データ収集での非辞書設定ファイル時のエラー未記録を共通処理へ揃える。
- 状態設定更新窓口およびスキーマ検証に対する最上位フォルダ自身指定の直接テストを追加する。
- マスター設計書群の冒頭版数・日付と改版履歴最新行の同期ルールを整備する。

### 未対応時の影響・実害
- 通常の実行経路では防御が機能しているため即時の実害はないが、特殊な別名リンク指定や将来の判定文言変更・版監査時に小さな齟齬が残る可能性がある。

### 実施による効果
- 早期エラー検知・エラー応答の単一正本化・設計書の版数整合性がさらに向上し、保守性を高く維持できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスの品質保守を行う開発者（`ROLE-DEV`）
- **〜したい (I want to):** `PBI-079` 最終レビューで記録された `SHOULD-1`〜`SHOULD-4` をまとめて改善したい
- **なぜなら (So that):** 保存時早期拒否・エラー写像統一・テスト網羅性・設計書版監査の整合性を高めるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- `SHOULD-1`: `scripts/autonomous_config_ssot.py` の `validate_repositories_state_isolation`（`repo_root is not None` 分岐）へ `resolved_abs == Path(repo_root).resolve()` の `[ERR-VAL-006]`（HTTP `400` 文言）拒否を追加。
- `SHOULD-2`: `scripts/autonomous_gui_server.py` L4996-5005 の `_get_state_file_signature()` 例外時 HTTP `403` ハードコードを `_resolve_err_val_006_http_status()` 経由へ統一し、`scripts/raw_telemetry_collector.py` L1187-1220 で非辞書JSON（`[]` 等）時に `parse_error` を記録。
- `SHOULD-3`: `tests/test_autonomous_config_ssot.py`（`TestPbi079StateIsolationCleanup`）へ `PUT /api/v1/config/repositories` および `validate_autonomous_config_schema` に対する `state_file_path: "."` 直接呼び出しテストを追加。
- `SHOULD-4`: 改版対象マスター設計書（`01_requirements_specification.md` 等）の Frontmatter `version`/`date` と改版履歴表最新版の同期。

### 2.2 やらないこと (Out of Scope)
- `PBI-078` / `PBI-079` で確定した分離一意性ポリシーおよび廃止キー撤廃仕様の変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `repo_root` 自身を指すシンボリックリンク別名を `state_file_path` に指定した設定, When `validate_repositories_state_isolation(..., repo_root=root)` を実行する, Then 非 `403` 文言の `[ERR-VAL-006]` で早期拒否されること。
- [ ] **AC-2:** Given `autonomous_gui_server.py` の `_get_state_file_signature()` 例外経路および `raw_telemetry_collector.py` の非辞書JSON設定, When 実行する, Then 前者は `_resolve_err_val_006_http_status()` 経由で応答し、後者は `parse_error` を記録すること。
- [ ] **AC-3:** Given `PUT /api/v1/config/repositories` および `validate_autonomous_config_schema` へ `state_file_path: "."` を渡す直接テスト, When Docker 内で関連 `unittest` と `verify_rtm.py` を実行する, Then すべて終了コード `0` で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `MOD-AUT-001`, `MOD-AUT-002`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
