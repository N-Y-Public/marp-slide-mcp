---
pbi_id: "PBI-093"
title: "verify_pptx_export.jsの公式デッキ21枚TOC分割・Mermaidページ期待値乖離是正"
type: "bugfix" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [100]
related_req_ids: ["REQ-NFR-006"]
related_mod_ids: ["MOD-PPT-001"]
related_test_ids: []
---

# [PBI-093] verify_pptx_export.jsの公式デッキ21枚TOC分割・Mermaidページ期待値乖離是正

> 関連 GitHub Issue: [#100 - feat: Linux ARM64（aarch64）環境でビルド・テスト・PDF/PPTX生成が完走するよう対応する](https://github.com/N-Y-Public/marp-slide-mcp/issues/100)（`PBI-090` / `REV-PBI-090-SB-01` `SHOULD-1` より切り出し）

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

マルチアーキテクチャ対応の自動検証で確認したところ、公式サンプル資料を用いた PowerPoint 変換テストの 2 件が既存の期待値不一致により失敗していることが判明した。目次ページの自動分割によって実際のページ数が増えているにもかかわらず、検証側の旧ページ数期待値が更新されていなかったことが原因である。

### 作業内容

公式サンプル資料の実描画ページ数および図表の配置ページに合わせて検証テストの期待値を精査・更新し、必要であれば変換結果との整合不具合を修正した上で、自動検証環境全体が緑色で通過する状態へ復旧させる。

### 未対応時の影響・実害

新しく導入した複数アーキテクチャ向けの自動検証が常に失敗扱いとなり、今後発生する本当の不具合や環境破損が埋もれてしまう。

### 実施による効果

自動検証が正しく合格と失敗を区別できる健全な状態へ回復し、継続的な品質監視の信頼性が高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** メンテナーおよび外部コントリビューター
- **〜したい (I want to):** `tests/verify_pptx_export.js` の `AC-014-01-B`（期待 19 枚 vs 実測 21 枚）および `AC-014-03-A`（期待 15 ページ目 Mermaid vs 実測配置シフト）の既存乖離を解消したい
- **なぜなら (So that):** `.github/workflows/ci-multiarch.yml` が `linux-amd64`・`linux-arm64` 双方で常時赤化するのを防ぎ、実回帰エラーを確実に検知するため

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

- `slides/D01-000001_Marpの使い方/D01-000001_Marpの使い方.md` の実描画枚数（PDF 側 `verify_blank_page_pdf_fix.js` Case 4 でも 21 枚一致を確認済み）と `tests/verify_pptx_export.js` の `AC-014-01-B` / `AC-014-03-A` 期待値を照合し是正する。
- Docker コンテナ内で `npm run test:pptx-export` が 20/20 合格（終了コード `0`）となることを確認する。

### 2.2 やらないこと (Out of Scope)

- 既存の目次自動分割ルール（`ITEMS_PER_SLIDE = 12`）自体の仕様変更。

## 3. 受け入れ基準 (Acceptance Criteria)

- [ ] **AC-1:** Given `tests/verify_pptx_export.js` の `AC-014-01-B` および `AC-014-03-A` が実スライド構成に整合するよう是正された状態, When Docker コンテナ内で `npm run test:pptx-export` を実行した時, Then 全 20 件が合格し終了コード `0` で完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:** `REQ-NFR-006`, `tests/verify_pptx_export.js`, `.github/workflows/ci-multiarch.yml`
- **DB/外部IF変更の有無:** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
