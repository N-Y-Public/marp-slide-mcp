---
pbi_id: "PBI-077"
title: "REPO_ID_RE正規表現のvalidation_rules_ssot.pyへの集約"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [] # PBI-076 (Issue #53) Stage A→B 独立レビュー SHOULD-3 切り出し
related_req_ids: ["REQ-FNC-013", "REQ-NFR-005"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: []
---

# [PBI-077] REPO_ID_RE正規表現のvalidation_rules_ssot.pyへの集約

> 関連 GitHub Issue: なし（`PBI-076` Stage A→B 独立レビュー `SHOULD-3` 切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- リポジトリ識別子の形式検証パターンが監視画面側の処理と自律開発基盤本体側とで個別に定義されている。

### 作業内容
- 分散しているリポジトリ識別子の形式検証パターンを共通検証モジュールへ1箇所集約し、各処理が共通定義を参照するよう統一する。

### 未対応時の影響・実害
- 将来、リポジトリ識別子の許可規則を変更した際に片方の処理だけ更新漏れとなり、判定基準が食い違う恐れがある。

### 実施による効果
- 形式検証規則が単一正本で統一され、保守作業時の更新漏れと確認コストを削減できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスの品質保守を行う開発者（`ROLE-DEV`）
- **〜したい (I want to):** `scripts/autonomous_daemon.py` および `scripts/autonomous_gui_server.py` の `REPO_ID_RE` 定義を `scripts/validation_rules_ssot.py` へ集約したい
- **なぜなら (So that):** リポジトリ識別子検証の重複定義を排除し、SSOT 構造を維持するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- `scripts/validation_rules_ssot.py` へ `REPO_ID_RE`（`^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$`）および検証ヘルパーを追加し、`scripts/autonomous_daemon.py` と `scripts/autonomous_gui_server.py` から参照する。

### 2.2 やらないこと (Out of Scope)
- リポジトリ識別子の許可文字仕様そのものの変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `scripts/` 配下の対象スクリプト群, When `REPO_ID_RE` 定義を走査する, Then `scripts/validation_rules_ssot.py` 以外での独自コンパイル定義が `0` 件であること。
- [ ] **AC-2:** Given 変更後のテストスイート, When Docker コンテナ内で関連 `unittest` および `verify_rtm.py` を実行する, Then 全コマンドが終了コード `0` で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-NFR-005`, `MOD-AUT-001`, `MOD-AUT-002`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
