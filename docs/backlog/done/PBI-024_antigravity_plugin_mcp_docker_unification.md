---
pbi_id: "PBI-024"
title: "Antigravityワークスペースプラグイン化およびClaude互換Docker MCP構成の統一とグローバル設定整理"
type: "enhancement"
status: "done"
priority: "high"
related_issue_numbers: [27]
related_req_ids: ["REQ-FNC-008", "REQ-NFR-005"]
related_mod_ids: ["MOD-INF-001", "MOD-DOC-001"]
related_test_ids: ["TEST-IT-007", "TEST-ST-016"]
---

# [PBI-024] Antigravityワークスペースプラグイン化およびClaude互換Docker MCP構成の統一とグローバル設定整理

> 関連 GitHub Issue: [#27 - fix: `github-mcp-server` が未接続になる問題・`node` 直実行の `marp-slide-mcp` が参照される問題](https://github.com/N-Y-Public/marp-slide-mcp/issues/27)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 接続設定の認識方式が開発環境ごとに異なり、連携サーバー未接続や古い直実行設定の参照が起きていた。

### 作業内容
- 複数クライアント共通のコンテナ経由連携構成へ統一し、認証用環境変数の展開失敗を排除する。

### 未対応時の影響・実害
- 起動のたびに接続失敗や環境差異による障害が発生し、作業が中断する。

### 実施による効果
- どの開発環境から開いても同じ安全なコンテナ連携が安定して利用可能になる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 本リポジトリの開発者（Antigravity利用者）および外部コントリビューター・他メンテナー（Claude Code利用者）
- **〜したい (I want to):** リポジトリ内のMCPサーバー定義（`marp-slide-mcp` と `github-mcp-server`）をAntigravityが自動認識するプラグイン形式（`.agents/plugins/marp-slide-mcp-tools/`）とClaude Codeが自動認識するプロジェクト設定（`.mcp.json`）の両方で提供し、双方ともDocker Compose経由で動作させ、かつプラグイン側の `${env:...}` 文字列リテラル化による認証失敗を排除したい
- **なぜなら (So that):** Antigravityセッション起動時に `github-mcp-server` が未接続になる問題と、グローバル設定に残存した古い `node` 直実行の `marp-slide-mcp` が参照される問題を根絶し、どのAIクライアントから開いてもリポジトリ専用PAT環境変数（`GITHUB_PAT_MARP_SLIDE_MCP`）を安全に継承したDocker実行を保証するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. Antigravityワークスペースプラグインの新設 (`.agents/plugins/marp-slide-mcp-tools/`)**:
  - `plugin.json`（`name: "marp-slide-mcp-tools"`）および `mcp_config.json` を作成し、`marp-slide-mcp`（`docker compose run --rm -T app node build/index.js`）と `github-mcp-server`（`docker compose run --rm -T github-mcp`）を定義する。
  - プラグイン `mcp_config.json` では OS環境変数が展開されない仕様に合わせ、`github-mcp-server` から `"env": { "GITHUB_PAT_MARP_SLIDE_MCP": "${env:GITHUB_PAT_MARP_SLIDE_MCP}" }` を削除し、親プロセスからホスト環境変数をそのまま継承させる。
- **2. Claude Code プロジェクト設定の併設 (`.mcp.json`) および既存 `.agents/mcp_config.json` の整合**:
  - リポジトリ直下に `.mcp.json` を追加し、Claude Code で開いた場合も同一の Docker Compose コマンドで `marp-slide-mcp` と `github-mcp-server` が起動できるようにする。
  - 既存の `.agents/mcp_config.json` からも `${env:GITHUB_PAT_MARP_SLIDE_MCP}` 記述を除去して整合させる。
- **3. `verify_rtm.py` 監査の拡張・テスト追加・設計図書更新**:
  - `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を拡張し、`.agents/plugins/*/plugin.json`、`.agents/plugins/*/mcp_config.json`（`${env:...}` 混入禁止検査を含む）、および `.mcp.json` の構文・スキーマ検証を追加する。
  - 単体・結合・総合テストおよびマスター設計図書（要件定義・方式設計・基本設計・詳細設計・テスト仕様・テスト成績書・RTM）を差分更新する。
- **4. ホスト側グローバル設定の整理 (`~/.gemini/config/mcp_config.json`) および運用ドキュメント更新 (`README.md`, `IPA_FRAMEWORK_SETUP.md`, `CONTRIBUTING.md`)**:
  - ホストの `~/.gemini/config/mcp_config.json` に残存していた古い `node` 直実行の `marp-slide-mcp` エントリを削除し、ワークスペースプラグイン（Docker実行）へ一本化する。
  - `README.md`、`IPA_FRAMEWORK_SETUP.md`、`CONTRIBUTING.md` に Antigravity プラグイン形式（`.agents/plugins/marp-slide-mcp-tools/`）、Claude Code 用 `.mcp.json`、`env` 欄の `${env:...}` 記載禁止ルール、およびグローバル設定整理手順を追記する。

### 2.2 やらないこと (Out of Scope)
- `.env` や平文PATのGitリポジトリへのコミット。
- `github-mcp-server` 公式Dockerイメージ内部の改変。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `.agents/plugins/marp-slide-mcp-tools/plugin.json`、`.agents/plugins/marp-slide-mcp-tools/mcp_config.json`、および `.mcp.json` が配置された環境において, When MCPサーバー定義を検査した時, Then `marp-slide-mcp` と `github-mcp-server` の双方が `docker compose run --rm -T` を用いる定義になっており、かつ `github-mcp-server` に `${env:...}` プレースホルダーが含まれていないこと。
- [x] **AC-2:** Given Docker実行環境およびホストOS環境変数 `GITHUB_PAT_MARP_SLIDE_MCP` が設定された環境において, When `docker compose run --rm -T` によりコンテナ起動時の環境変数注入と `verify_rtm.py` によるプラグイン・`.mcp.json` 構成監査を実行した時, Then コンテナへ `GITHUB_PERSONAL_ACCESS_TOKEN` が注入され、`verify_rtm.py` および全テストがエラー0件（終了コード0）で合格すること。
- [x] **AC-3:** Given ホストのグローバル設定 `~/.gemini/config/mcp_config.json` において, When 設定内の登録サーバーキーを検査した時, Then 古いローカルパスを直接参照する `marp-slide-mcp` エントリが削除されており、既存の他サーバー設定（`StitchMCP`）が破損せず有効なJSONとして維持されていること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `docs/01_requirements/01_requirements_specification.md` (`REQ-FNC-008`, `REQ-NFR-005`)
  - `docs/02_basic_design/01_system_architecture.md` (`ADR-007`), `02_functional_specification.md` (`FNC-008`)
  - `docs/03_detail_design/01_software_structure_design.md` (`MOD-INF-001`, `MOD-DOC-001`), `03_program_specification.md` (`FN-DOC-001`)
  - `docs/04_test/01_test_specification.md`, `02_test_report.md` (`TEST-IT-007`, `TEST-ST-016`)
  - `docs/05_traceability/01_traceability_matrix.md`
  - `.agents/plugins/marp-slide-mcp-tools/*`, `.agents/mcp_config.json`, `.mcp.json`, `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`
  - `README.md`, `IPA_FRAMEWORK_SETUP.md`, `CONTRIBUTING.md`
- **DB/外部IF変更の有無:** 外部MCPツール名・スキーマへの破壊的変更なし（起動構成のプラグイン化・Claude互換 `.mcp.json` 追加・監査拡張）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-008`（`REQ-FNC-008-AC02`, `REQ-FNC-008-AC03` 追加）、`REQ-NFR-005`
- **追加・更新した設計書/モジュールID:** `ADR-007`, `FNC-008`, `MOD-INF-001`, `MOD-DOC-001`
- **追加・更新したテストID:** `TEST-IT-007`, `TEST-ST-016`
