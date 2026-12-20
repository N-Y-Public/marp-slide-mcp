---
pbi_id: "PBI-069"
title: "PBI-068 Stage B最終レビューSHOULD指摘5件の設計書版数同期および境界堅牢化"
type: "enhancement"
status: "todo"
priority: "low"
related_issue_numbers: [74]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: []
---

# [PBI-069] PBI-068 Stage B最終レビューSHOULD指摘5件の設計書版数同期および境界堅牢化

> 関連 GitHub Issue: [#74 - fix: HUMAN-CHECKとエスカレーション状態の多重管理によるGUI解消未反映・二重計上・保留解除漏れバグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/74)（`PBI-068` Stage B 最終独立レビュー `REV-PBI-068-SB-01` の `SHOULD-1`〜`SHOULD-5` 切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 前回の不具合修正の最終独立レビューにおいて、直ちに運用を妨げる欠陥は残っていないものの、設計書の版数揃えや壊れたデータが流入した場合の安全性向上、および自動テストの網羅性強化に関する改善点が5件見つかりました。

### 作業内容
- 変更した設計書群の版数表記と改版履歴を揃え、破損データの数値変換や即時保留解除の振る舞いをより堅牢に統一します。あわせて、承認後の再着手確認テストとテストコードの解説コメントを補強します。

### 未対応時の影響・実害
- 通常の正常運用には影響しませんが、将来的な監査時に設計書の版数履歴を読み取りにくくなる点や、極端な破損データ入力時にエラーが発生する潜在リスクが残ります。

### 実施による効果
- 設計書の版数追跡性とコードの堅牢性がさらに高まり、異常データや将来の変更に対する回帰耐性が向上します。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発基盤を保守・監査するメンテナー / QA 担当
- **〜したい (I want to):** `REV-PBI-068-SB-01` で抽出された `SHOULD-1`〜`SHOULD-5` を計画的に解消したい
- **なぜなら (So that):** 指摘事項を放置せず、設計書版数整合・異常データ耐性・テスト保守性を継続的に改善するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **`SHOULD-1`:** `PBI-068` で変更した8図書の Frontmatter `version:` と改版履歴テーブルの同期（`03_program_specification.md`・`02_test_report.md` の版数乖離解消、他6図書への `PBI-068` 行追記）。
2. **`SHOULD-2`:** `scripts/autonomous_daemon.py`（L7954, L9161）および `scripts/autonomous_gui_server.py`（L1938, L2185）の `int(hc.get("issue_number", 0) or 0)` を `_safe_int_value` へ置換。
3. **`SHOULD-3`:** `scripts/autonomous_gui_server.py` の `resolve-review`（`execute_local_stack_gui_action`）における `reconcile_escalated_issues(curr_state)` 即時呼び出し要否の整理・統一。
4. **`SHOULD-4`:** `tests/test_human_check_escalation_ssot.py` への、`ASM-001` 承認後に実サイクル `execute_master_daemon_cycle` が `approved_asm` → `evaluate_stage_a_to_b_gate` を再通過して `PASS` となる貫通結合テスト追加。
5. **`SHOULD-5`:** `tests/test_human_check_escalation_ssot.py` の連続 `self.assert*` 行への直上日本語コメント補足、および `scripts/autonomous_dev_loop.py` `resolve_human_checks_in_state` の `approved_ids` 同期条件一貫化。

### 2.2 やらないこと (Out of Scope)
- `PBI-068` で確定済みの徹底 SSOT 化仕様・API 契約の変更。
- 新規画面や新規外部依存パッケージの導入。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `PBI-068` で変更した8図書が存在する状態, When Frontmatter `version:` と改版履歴テーブルを検査する, Then 全8図書で最新版数が一致し `PBI-068` 履歴が記録されていること
- [ ] **AC-2:** Given 非整数 `issue_number` を含む `human_check_items` が存在する状態, When `build_dashboard_snapshot` および `GATE_ESCALATED`/`STAGE_B_REVIEW_ESCALATED` 経路を実行する, Then `ValueError` を送出せず安全に処理継続すること
- [ ] **AC-3:** Given `ASM-001` 承認後の実PBIが存在する状態, When `execute_master_daemon_cycle` を実行する, Then `approved_asm` 経由で `evaluate_stage_a_to_b_gate` が `PASS` となる貫通テストが合格すること

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`, `MOD-AUT-001`, `MOD-AUT-002`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
