---
pbi_id: "PBI-079"
title: "二次設定読込の黙認補完撤廃・ルートパス拒否・403判定共通化クリーンアップ"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [] # PBI-078 (Issue #88) Stage B 最終独立レビュー SHOULD-2〜4 切り出し
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: []
---

# [PBI-079] 二次設定読込の黙認補完撤廃・ルートパス拒否・403判定共通化クリーンアップ

> 関連 GitHub Issue: なし（`PBI-078` Stage B 最終独立レビュー `SHOULD-2`〜`SHOULD-4` 切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- マルチリポジトリの状態記録ファイル分離強制が完了した際の最終品質レビューで、副次的な設定読込処理やエラー判定の一部に軽微な重複・既定値補完・境界値の見直し候補が確認された。

### 作業内容
- レポート生成・生データ収集の副次的な設定読込に残る既定パス補完を整理し、共通の厳格設定検証経路へ統一する。
- 状態記録ファイルパスにプロジェクト最上位フォルダ自身を指す値が指定された場合にも、入力検証エラーとして拒否する境界検査を追加する。
- 管理画面の通常応答とリアルタイム通知応答で重複している権限拒否判定を共通処理へ統合する。
- 併せて、現在どこからも参照されていない古い状態保持領域の整理要否を確認する。

### 未対応時の影響・実害
- 通常の設定読込経路では問題ないものの、副次的な経路や特殊なパス入力・将来のエラー文言変更時に判定の食い違いや見落としが生じるリスクがわずかに残る。

### 実施による効果
- 設定検証・エラー応答の単一正本化がさらに徹底され、長期保守における変更漏れリスクとコードの重複を削減できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスの品質保守を行う開発者（`ROLE-DEV`）
- **〜したい (I want to):** `PBI-078` 最終レビューで記録された `SHOULD-2`〜`SHOULD-4`（二次設定読込の補完撤廃、`state_file_path` の `"."`/`"./"` 拒否、REST/SSE 403判定の共通ヘルパー化）を一括整理したい
- **なぜなら (So that):** 設定検証・パス境界・HTTPエラー写像の単一正本（SSOT）をさらに徹底するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- `SHOULD-2`: `scripts/generate_reports.py`（L121-129, L636-638）および `scripts/raw_telemetry_collector.py`（L1222, L1228）の二次既定パス補完撤廃と `load_validated_autonomous_config` 経由への統一。
- `SHOULD-3`: `scripts/autonomous_config_ssot.py` の `validate_repositories_state_isolation` で `norm_rel == "."`（`"."` / `"./"`）を `[ERR-VAL-006]` 拒否する境界検査を追加。
- `SHOULD-4`: `scripts/autonomous_gui_server.py` の REST ハンドラ（L4702-4706）と SSE ハンドラ（L4921-4925）で重複している HTTP `403` 写像判定を共通ヘルパー関数へ統合。
- 任意点検: `scripts/autonomous_daemon.py` L244 の未使用キー `repositories_state` の整理。

### 2.2 やらないこと (Out of Scope)
- 既存 `PBI-078` で確立した分離一意性ポリシーおよび `HC-78-01`〜`03` 案A仕様の変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `state_file_path` に `"."` または `"./"` を指定した設定, When `validate_repositories_state_isolation` を実行する, Then `[ERR-VAL-006]` で拒否されること。
- [ ] **AC-2:** Given `scripts/autonomous_gui_server.py` の REST/SSE 双方のエラー応答経路, When パス境界・`制御文字(NUL)` 違反が発生する, Then 共通ヘルパー経由で同一基準の HTTP `403 ERR-VAL-006` が返却されること。
- [ ] **AC-3:** Given `scripts/generate_reports.py` および `scripts/raw_telemetry_collector.py`, When 設定読込を実行する, Then 共通SSOT設定検証を経由し黙認既定値補完が排除されていること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `MOD-AUT-001`, `MOD-AUT-002`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
