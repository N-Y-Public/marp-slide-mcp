---
pbi_id: "PBI-093"
title: "verify_pptx_export.jsの公式デッキ21枚TOC分割・Mermaidページ期待値乖離是正"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [104, 100]
related_req_ids: ["REQ-NFR-006", "REQ-FNC-005"]
related_mod_ids: ["MOD-PPT-001"]
related_test_ids: ["TEST-ST-074"]
---

# [PBI-093] verify_pptx_export.jsの公式デッキ21枚TOC分割・Mermaidページ期待値乖離是正

> 関連 GitHub Issue: [#104 - fix: verify_pptx_export.jsの公式デッキ21枚TOC分割・Mermaidページ期待値乖離を是正 (PBI-093)](https://github.com/N-Y-Public/marp-slide-mcp/issues/104)（親 Issue: [#100](https://github.com/N-Y-Public/marp-slide-mcp/issues/100) / `PBI-090` / `REV-PBI-090-SB-01` `SHOULD-1` より切り出し）

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

マルチアーキテクチャ対応の自動検証で確認したところ、公式サンプル資料を用いた PowerPoint 変換テストの 2 件が既存の期待値不一致により失敗していることが判明した。目次ページの自動分割によって実際のページ数が増えているにもかかわらず、検証側の旧ページ数期待値が更新されていなかったことが原因である。あわせて、関連する PDF 変換テストの解説コメントにも過去の古いページ数表記が残っていた。

### 作業内容

公式サンプル資料の実描画ページ数および図表の配置ページに合わせて PowerPoint 変換テストの期待値を精査・更新し、あわせて PDF 変換テストの古いページ数コメントも最新の実測構成に合わせて整え、自動検証環境全体が緑色で通過する状態へ復旧させる。

### 未対応時の影響・実害

新しく導入した複数アーキテクチャ向けの自動検証が常に失敗扱いとなり、今後発生する本当の不具合や環境破損が埋もれてしまう。また、古いコメント表記は保守時の誤認を招く。

### 実施による効果

自動検証が正しく合格と失敗を区別できる健全な状態へ回復し、継続的な品質監視の信頼性と保守性が高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** メンテナーおよび外部コントリビューター
- **〜したい (I want to):** `tests/verify_pptx_export.js` の `AC-014-01-B`（期待 19 枚 vs 実測 21 枚）および `AC-014-03-A`（期待 15 ページ目 Mermaid vs 実測配置シフト。Markdown ソース上 20 枚＋目次自動分割 1 枚増＝21 枚、Mermaid は Markdown 16 枚目＝実描画 17 ページ目）の既存乖離を解消し、併せて `tests/verify_blank_page_pdf_fix.js` の旧枚数コメント不整合（`SHOULD-1`）も最新化したい
- **なぜなら (So that):** `.github/workflows/ci-multiarch.yml` が `linux-amd64`・`linux-arm64` 双方で常時赤化するのを防ぎ、実回帰エラーを確実に検知し、保守時の誤認を防ぐため

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

- `slides/D01-000001_Marpの使い方/D01-000001_Marpの使い方.md` の実描画枚数（PDF 側 `verify_blank_page_pdf_fix.js` Case 4 でも 21 枚一致を確認済み）および Mermaid スライドの実描画ページ番号と、`tests/verify_pptx_export.js` の `AC-014-01-B` / `AC-014-03-A` 期待値（関連コメント・ログ文言を含む）を照合し是正する。
- `tests/verify_blank_page_pdf_fix.js` L352 / L371 の旧スライド枚数コメント（17枚 / 19枚）を実描画構成に合わせて最新化する（`REV-PBI-093-SA-01` `SHOULD-1`）。
- Docker コンテナ内で `npm run test:pptx-export` を実行し、全 20 件合格（終了コード `0`）となることを確認する。
- 関連設計書・テスト仕様書・テスト成績書・RTM を PBI-093 として差分更新し、`verify_rtm.py` が断絶 0 件で通過することを確認する。

### 2.2 やらないこと (Out of Scope)

- 既存の目次自動分割ルール（`ITEMS_PER_SLIDE = 12`）自体の仕様変更。
- 公式サンプルデッキ（`slides/D01-000001_Marpの使い方/D01-000001_Marpの使い方.md`）のコンテンツ削除・ページ数削減。

## 3. 受け入れ基準 (Acceptance Criteria)

- [x] **AC-1:** Given `tests/verify_pptx_export.js` の `AC-014-01-B`（公式デッキ総スライド数期待値）および `AC-014-03-A`（Mermaid 検証対象ページ番号）が実描画スライド構成（21 枚・Mermaid 実描画ページ）に整合するよう是正された状態, When Docker コンテナ内で `npm run test:pptx-export` を実行した時, Then 全 20 件が合格し終了コード `0` で完了すること。
- [x] **AC-2:** Given `tests/verify_pptx_export.js` および `tests/verify_blank_page_pdf_fix.js`（L352 / L371）のコメント・ログ文言が実描画ページ番号・枚数（21 枚）と一致している状態, When 目次自動分割ルール（`ITEMS_PER_SLIDE = 12`）を変更せず検証スクリプトおよび `verify_rtm.py` を実行した時, Then 既存 `AC-014-*` 検証の網羅性を落とさず `verify_rtm.py` が断絶 0 件（終了コード `0`）で完了すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:** `REQ-NFR-006`, `REQ-FNC-005`, `MOD-PPT-001`, `tests/verify_pptx_export.js`, `tests/verify_blank_page_pdf_fix.js`, `.github/workflows/ci-multiarch.yml`
- **DB/外部IF変更の有無:** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** `REQ-NFR-006`, `REQ-FNC-005`（既存要件のテスト期待値整合・要件仕様書本体変更なし）
- **追加・更新した設計書/モジュールID:** `MOD-PPT-001`（方式設計・詳細設計の変更なし、`[B2-Arch]`/`[B3-Detail]` 空コミット記録済み）
- **追加・更新したテストID:** `TEST-ST-074`（`[B1-Req]` 総合テスト仕様同時編集、`[B5-Test]` Docker実測 `npm run test:pptx-export` 20/20 PASS・`verify_blank_page_pdf_fix.js` 4/4 PASS・`TRS-ST-074-R01` 記録済み）
- **独立レビュー結果:** Stage A `REV-PBI-093-SA-01`（`ROLE-ARCH`）`PASS`（`SHOULD-1`/`NITS-1` 今回反映済み）、Stage B `REV-PBI-093-SB-01`（`ROLE-QA`）`PASS`（`MUST: 0` / `HUMAN-CHECK: 0` / `SHOULD: 0` / `NITS: 1`、審査対象SHA: `88123c89c225f419724218a0bc26b1decb310cf5`）
