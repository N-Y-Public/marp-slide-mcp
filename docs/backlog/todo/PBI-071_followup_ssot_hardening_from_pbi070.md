---
pbi_id: "PBI-071"
title: "PBI-070 Stage B最終レビューSHOULD指摘4件および未定義max_split_stage_retry設定整理"
type: "enhancement"
status: "todo"
priority: "low"
related_issue_numbers: [75]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: []
---

# [PBI-071] PBI-070 Stage B最終レビューSHOULD指摘4件および未定義max_split_stage_retry設定整理

> 関連 GitHub Issue: [#75 - fix: autonomous_config.json(daemon/repositories/gui_server)の二重管理による設定無視とスプリットブレインバグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/75)（`PBI-070` Stage A `SHOULD-3` および Stage B 最終独立レビュー `REV-PBI-070-SB-01` の `SHOULD-1`〜`SHOULD-4` 切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 設定ファイルの二重管理を廃止した前回の不具合修正に対する最終独立レビューにおいて、受け入れ基準は満たしているものの、稼働中に設定ファイルが破損した場合の応答保護、数値境界検査の共通化、許可接続先一覧の型検査、複数リポジトリ集計時の識別子衝突防止、および未定義の再試行回数設定項目の整理の5点が改善候補として抽出されました。

### 作業内容
- 管理画面サーバーの稼働中設定読込へ異常時の安全なエラー応答保護を追加し、ポーリング間隔の検証処理を共通窓口へ統一します。
- 許可接続先一覧に文字列以外が含まれた場合の拒否検査を追加し、複数リポジトリ横断集計時に異なるリポジトリで同じ課題番号が存在しても情報が上書きされない構造へ改善します。
- 未定義のまま既定値参照されている工程分割時の再試行回数設定を正式仕様として整理します。

### 未対応時の影響・実害
- 通常の正常運用には影響しませんが、運用中に手動で不正な設定ファイルを保存した場合に接続が途中で切れる可能性や、複数リポジトリで偶然同じ課題番号が重複した場合に表示が上書きされる潜在リスクが残ります。

### 実施による効果
- 異常な設定混入時にも一貫したエラー応答と高い安全性が維持され、複数リポジトリ運用時の信頼性と設定項目の明瞭さがさらに向上します。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発基盤を保守・監査するメンテナー / QA 担当
- **〜したい (I want to):** `PBI-070` Stage A `SHOULD-3` および `REV-PBI-070-SB-01` の `SHOULD-1`〜`SHOULD-4` を計画的に解消したい
- **なぜなら (So that):** 設定破損時の応答一貫性・検証ロジックの一元化・複数リポジトリ集計の衝突防止を継続的に強化するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **Stage A `SHOULD-3`（未定義設定キー整理）:** `scripts/autonomous_daemon.py` L8096 の未定義キー `daemon.max_split_stage_retry` 参照を正式スキーマ定義または定数化へ整理する。
2. **`REV-PBI-070-SB-01` `SHOULD-1`:** `scripts/autonomous_gui_server.py` L3839（`handle_gui_http_request`）・L4741/L4904（SSE `_dispatch`）の `load_gui_config()` 呼び出しを `try/except ValueError/Exception` で保護し、稼働中設定破損時に構造化 JSON `[ERR-VAL-006]` / `[ERR-SYS-999]` を返却する。
3. **`REV-PBI-070-SB-01` `SHOULD-2`:** `scripts/autonomous_gui_server.py` L3486-3505（`_update_repositories_config`）の `poll_interval_seconds` 検証を `autonomous_config_ssot.validate_poll_interval_seconds()` へ統合し、`NaN`/`Inf` を含む非有限浮動小数を確実に拒否する。
4. **`REV-PBI-070-SB-01` `SHOULD-3`:** `scripts/autonomous_config_ssot.py` L454-462（`resolve_gui_allowed_origins`）で `allowed_origins` 配列内の非文字列要素を無言除外せず `[ERR-VAL-006]` で拒否する。
5. **`REV-PBI-070-SB-01` `SHOULD-4`:** `scripts/autonomous_gui_server.py` L2211-2221（`build_dashboard_snapshot`）の `pending_escalations` / `pending_pbi_approvals` / `report_replies` 横断マージで異リポジトリ同一 Issue 番号の衝突・後勝ち上書きを防止する。

### 2.2 やらないこと (Out of Scope)
- `PBI-070` で確定済みの責務分離型 SSOT スキーマ（重複6キー廃止・Fail-Fast 拒否）の変更。
- 新規画面や新規外部依存パッケージの導入。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `daemon.max_split_stage_retry` の仕様方針が確定した状態, When `scripts/autonomous_daemon.py` の設定読込および検証を実行したとき, Then 未定義キー参照が解消され境界値検証が働くこと。
- [ ] **AC-2:** Given GUI サーバー稼働中に `scripts/autonomous_config.json` が破損または廃止重複キー混入状態へ変更されたとき, When HTTP API または SSE エンドポイントへアクセスしたとき, Then 未捕捉例外による接続断ではなく構造化 JSON `[ERR-VAL-006]`（HTTP 400）が返却されること。
- [ ] **AC-3:** Given `PUT /api/v1/config/repositories` で `poll_interval_seconds` に `NaN`/`Inf`、または `allowed_origins` に非文字列要素を指定した状態, When 設定検証を実行したとき, Then ともに `[ERR-VAL-006]` で拒否されること。
- [ ] **AC-4:** Given 2件の有効リポジトリが同一 Issue 番号の `pending_escalations` または `pending_pbi_approvals` を保持する状態, When `build_dashboard_snapshot(repo_id="ALL")` を実行したとき, Then 片方のエントリが上書き消失せず両方が保持されること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`, `MOD-AUT-001`, `MOD-AUT-002`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
