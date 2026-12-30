---
pbi_id: "PBI-092"
title: "Dockerfile個別共有ライブラリ一覧の将来Debian向け棚卸し"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [100]
related_req_ids: ["REQ-NFR-006"]
related_mod_ids: ["MOD-INF-001"]
related_test_ids: []
---

# [PBI-092] Dockerfile個別共有ライブラリ一覧の将来Debian向け棚卸し

> 関連 GitHub Issue: [#100 - feat: Linux ARM64（aarch64）環境でビルド・テスト・PDF/PPTX生成が完走するよう対応する](https://github.com/N-Y-Public/marp-slide-mcp/issues/100)（`PBI-090` / `SHOULD-4` より切り出し）

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

コンテナ定義ファイルには、ブラウザ本体と同時に多数の個別共有ライブラリが列挙されている。これらは標準ブラウザの導入処理が自動で解決する依存と重複している可能性があり、将来の基盤 OS 更新時にパッケージ名称変更による構築失敗の原因となる懸念がある。

### 作業内容

標準ブラウザ導入処理に任せて問題ない重複ライブラリを精査して削除し、構成ファイルを最小かつ保守しやすい状態に整理した上で、資料生成と品質検証が引き続き完走することを確認する。

### 未対応時の影響・実害

将来の基盤 OS 更新（名称変更や廃止）のたびにコンテナ構築が失敗するリスクが残り、イメージサイズと保守対象が無駄に膨らみ続ける。

### 実施による効果

不要な個別指定が減り、将来の基盤 OS 更新に対する耐性と構成ファイルの読みやすさが向上する。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** リポジトリ保守担当者および自律開発ハーネス運用者
- **〜したい (I want to):** `.devcontainer/Dockerfile` に列挙された個別共有ライブラリを棚卸しし、`chromium` パッケージ依存と重複する不要指定を削除したい
- **なぜなら (So that):** 将来の Debian リリース（Trixie 等の `t64` パッケージ移行）に伴うビルド破壊リスクを低減し、Dockerfile をシンプルに保つため

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

- `.devcontainer/Dockerfile` L25-57 に列挙されている個別共有ライブラリ（`libasound2`, `libgcc1` 含む）を `apt-cache depends chromium` 等と照合し、重複指定を削除する。
- `linux/amd64` および `linux/arm64`（`PBI-091` 完了後）でビルド・PDF/PPTX 生成・Puppeteer 検証テスト 3 件が完走することを確認する。

### 2.2 やらないこと (Out of Scope)

- ベースイメージの Debian バージョン変更（bookworm からのアップグレード）自体。

## 3. 受け入れ基準 (Acceptance Criteria)

- [ ] **AC-1:** Given `.devcontainer/Dockerfile` の共有ライブラリ一覧が棚卸しされた状態, When `linux/amd64` および `linux/arm64` でビルドと全ブラウザ系検証を実行した時, Then 全項目が終了コード `0` で合格し、不要な重複ライブラリが削除されていること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:** `REQ-NFR-006`, `.devcontainer/Dockerfile`
- **DB/外部IF変更の有無:** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
