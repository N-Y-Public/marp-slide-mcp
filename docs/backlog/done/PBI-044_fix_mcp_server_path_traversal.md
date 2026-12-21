---
pbi_id: "PBI-044"
title: "MCPサーバー(src/index.ts)におけるfileId・filenamePrefix・markdownPathのパストラバーサル検証実装"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [45]
related_req_ids: ["REQ-FNC-006", "REQ-NFR-005"]
related_mod_ids: ["MOD-SRV-001"]
related_test_ids: ["TEST-UT-021", "TEST-IT-017", "TEST-ST-029"]
---

# [PBI-044] MCPサーバー(src/index.ts)におけるfileId・filenamePrefix・markdownPathのパストラバーサル検証実装

> 関連 GitHub Issue: [#45 - fix: MCPサーバー(src/index.ts)におけるfileId・filenamePrefix・markdownPathのパストラバーサル未検証の是正](https://github.com/N-Y-Public/marp-slide-mcp/issues/45)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 外部から受け取る識別子やファイル指定に対する境界確認がなく、許可領域外の読み書きが可能になる脆弱性があった。

### 作業内容
- 識別子形式の検証と正規化後の許可領域チェックを導入し、領域外への到達を確実に拒否する。

### 未対応時の影響・実害
- 不正な入力により意図しない外部ファイルの参照・破壊・情報露出が起きる危険がある。

### 実施による効果
- 外部入力の安全境界が強制され、サービス全体のセキュリティ強度が向上する。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** `marp-slide-mcp` を利用するAIエージェント利用者およびリポジトリ運用メンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** MCPサーバー本体（`src/index.ts`）が外部AIクライアントから受け取る `filenamePrefix`、`fileId`、および `markdownPath` に対して、安全な識別子形式検証と正規化後の許可ディレクトリ境界包含チェック（シンボリックリンク脱出防御を含む）を実装し、境界外アクセスを定義済みエラー（`ERR-VAL-001`）で確実に拒否したい
- **なぜなら (So that):** 現行実装では `path.join(SLIDES_DIR, fileId)` や `path.resolve(ROOT_DIR, markdownPath)` が無検証で実行されており、`../` やリポジトリ外絶対パスの混入により `slides/`・`output/`・`ROOT_DIR` の外部へディレクトリ・ファイルの作成、読込、および変換出力が行われてしまうパストラバーサル脆弱性が存在するため

### 問題と対応策の平易な要約
1. **何が起きているか（原因）:**
   - `generate_slide_deck` が `filenamePrefix` を未検証のまま `${prefix}-${randomHex}` へ連結し、`saveDeckAndRebuild()` が `path.join(SLIDES_DIR, fileId)` へディレクトリ作成および JSON/Markdown/PDF/HTML 書き出しを行っている。
   - `loadDeck()`（`get_slide_deck`, `insert_slide`, `update_slide`, `delete_slide`, `update_deck_settings` から呼出）、`export_to_pdf`、および `export_to_pptx` において、`fileId` の形式検証および `SLIDES_DIR` / `OUTPUT_DIR` 配下包含チェックが存在しない。
   - `export_to_pdf` および `export_to_pptx` の `markdownPath` 解決時に、`ROOT_DIR`（リポジトリルート）外を指す絶対パスまたは `../` を含む相対パスを遮断する境界検査が存在しない。
2. **実害:**
   - 悪意ある、または誤生成されたMCPツール引数により、`slides/` 外やリポジトリ外への意図しないファイル生成・上書き・任意ファイル参照が発生する。
3. **どう直すか（対応方針）:**
   - ① `src/index.ts` に共通のパス安全性検証ヘルパー群（識別子検証、ベースディレクトリ包含検証＋シンボリックリンク実パス検証、`markdownPath` 境界・拡張子検証）を追加・エクスポートする。
   - ② `saveDeckAndRebuild()`、`loadDeck()`、`generate_slide_deck`、`get_slide_deck`、`insert_slide`、`update_slide`、`delete_slide`、`update_deck_settings`、`export_to_pdf`、`export_to_pptx` の全入口・内部処理で検証を強制し、違反時はホスト絶対パスを含まない `[ERR-VAL-001]` エラー（`isError: true`）で拒否する。
   - ③ 正常系（既存日本語スライドIDおよびリポジトリ内相対・絶対 `markdownPath` 互換を含む）と異常系（`../`・絶対パス・Windows区切り文字・NUL文字・シンボリックリンク脱出・非Markdown拡張子）を網羅する回帰テストを追加する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 識別子形式検証ヘルパーの追加（`src/index.ts`）:**
  - `filenamePrefix`（1〜100文字、省略時のみ既定値 `"slide"`、明示指定時の空文字・空白のみは拒否）および `fileId`（1〜128文字、必須）に対し、許可文字集合 `^[\p{L}\p{N}_-]+$`（Unicode英数字・日本語文字・アンダースコア・ハイフンのみ許可）を強制する。
  - パス区切り文字（`/`, `\`）、ドット（`.`, `..`）、NUL文字（`\0`）・制御文字（`[\x00-\x1f\x7f]`）、空白、Windows禁止文字（`<>:"|?*`）、およびWindows予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9` の大小文字非区別一致）を `[ERR-VAL-001]` で拒否する。
  - 既存リポジトリの日本語スライド識別子（例: `D01-000001_Marpの使い方`）および英数字ハイフン形式（例: `slide-c71a2252`, `non_existent_deck_99999`）との後方互換性を維持する。
- **2. ベースディレクトリ包含チェック＋シンボリックリンク脱出防御ヘルパーの追加（`src/index.ts`）:**
  - `path.resolve()` と `path.relative()` を用いて、解決済みパスが許可ベースディレクトリ（`SLIDES_DIR`、`OUTPUT_DIR`、または `ROOT_DIR`）の厳密な配下であること（`rel !== ""` かつ `rel !== ".."` かつ `../`・`..\` で開始せず、`!path.isAbsolute(rel)` であること）を検証する。
  - 対象パスまたは最寄り既存親ディレクトリが存在する場合、`fs.realpath()` による実パス解決結果もベースディレクトリの `realpath` 配下に包含されることを検証し、シンボリックリンク経由の境界脱出を `[ERR-VAL-001]` で遮断する。
- **3. 全MCPツールおよび内部I/O関数への検証組み込み（`src/index.ts`）:**
  - `generate_slide_deck`: `filenamePrefix` 指定時の事前検証を実施し、生成された `fileId` を `saveDeckAndRebuild()` へ渡す。
  - `saveDeckAndRebuild()`: `fileId` 検証および `deckDir`・JSON・Markdown・PDF・HTML 各パスの `SLIDES_DIR` 配下包含チェックを必須化する。
  - `loadDeck()`: `fileId` 検証および探索候補3経路（`slides/<fileId>/<fileId>.json`、`slides/<fileId>.json`、`output/<fileId>.json`）それぞれの `SLIDES_DIR` / `OUTPUT_DIR` 配下包含チェックを必須化する（`get_slide_deck`, `insert_slide`, `update_slide`, `delete_slide`, `update_deck_settings` を一括保護）。
  - `export_to_pdf` および `export_to_pptx`:
    - `fileId` 指定時: `fileId` 検証および `SLIDES_DIR` / `OUTPUT_DIR` 配下包含チェックを実施する。
    - `markdownPath` 指定時: 空文字・空白・NUL/制御文字を拒否し、`ROOT_DIR` 基準で正規化したパスが `ROOT_DIR` 配下に包含されること（実パス検証含む）、かつ拡張子が `.md` または `.markdown`（大小文字非区別）であることを検証する。違反時はファイル参照およびMarp/PPTX変換プロセスを起動せず `[ERR-VAL-001]` を返却する。
  - エラーメッセージは既存のツール別エラー接頭辞（例: `作成エラー:`、`PDF出力エラー:`、`PPTX出力エラー:`）を維持しつつ `[ERR-VAL-001]` を明示し、ホストOS固有の絶対パスや個人識別情報を一切含めない。
- **4. 設計図書・回帰テスト・RTMの差分更新（Stage B 実施対象）:**
  - 要件定義書（`REQ-FNC-006`, `REQ-NFR-005`）・方式設計書（`03_external_interface_specification.md` エラーコード発生条件更新）・詳細設計書（`02_internal_interface_specification.md`, `03_program_specification.md`, `06_data_structure_specification.md`）・テスト仕様書・テスト成績書・RTM を差分更新し、正常系・異常系の回帰テストを追加する。

### 2.2 やらないこと (Out of Scope)
- 24H365D自律開発スクリプト群（`scripts/`）・監視GUI（`gui/`）・Marpテーマ（`themes/`）・PPTXコンバーター本体（`pptx_converter/`）の仕様変更。
- `logoPath`・`banner`・`imageGrid[].imagePath` といったスライド内Markdown描画用画像参照仕様の変更（別課題として分離）。
- 新規NPMパッケージの導入（Node.js標準モジュール `path`・`fs/promises` および既存 `zod` のみで実装）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. `filenamePrefix` / `fileId` の許容文字種と文字数上限を、`^[\p{L}\p{N}_-]+$`（`filenamePrefix`: 1〜100文字、`fileId`: 1〜128文字、Windows予約デバイス名禁止）として確定する。
  2. `markdownPath` の許容拡張子を `.md` / `.markdown`（大小文字非区別）とし、許可境界を `ROOT_DIR` 配下（相対パスおよび `ROOT_DIR` 内の絶対パスの双方を許容、境界外およびシンボリックリンク脱出は拒否）として確定する。
  3. 境界違反・不正識別子時のエラーコードを、既存外部I/F仕様書（`DOC-BD-003` 第3章）の全MCPツール共通入力検証エラーである `ERR-VAL-001` として確定する。
- **【多義】**:
  - 「許可ディレクトリ境界検査」の対象を、`fileId` / `filenamePrefix` は `SLIDES_DIR`（および後方互換読込・出力時の `OUTPUT_DIR`）、`markdownPath` は `ROOT_DIR`（リポジトリルート配下）と一意に確定する。
- **【暗黙】**:
  1. 既存の回帰テスト（`verify_acrobat_pdf_compatibility.js`, `verify_pptx_export.js`, `verify_worktree_mcp.js`）が `ROOT_DIR` 配下の絶対パスおよび `slides/D01-000001_Marpの使い方/...` の日本語パスを `markdownPath` へ渡しているため、正規化後に `ROOT_DIR` 内へ収まる絶対パスと日本語識別子を正常系として維持する。
  2. 既存テストは `server._registeredTools[...].handler(...)` を直接呼び出す経路を持つため、Zodスキーマ任せにせず各ハンドラーおよび `saveDeckAndRebuild()` / `loadDeck()` 内部でも検証を実行する。
  3. Q-09（`REQ-NFR-005`）に従い、拒否時のエラーレスポンスへホスト固有絶対パス（`ROOT_DIR` の実パス等）を露出させない。
- **【矛盾】**:
  - `DAT-TYP-001-F01` の既存記載（`^[A-Za-z0-9_-]+$`）と、実運用スライドディレクトリ名（`D01-000001_Marpの使い方` 等の日本語文字を含む識別子）との乖離を、Unicode文字・数字・アンダースコア・ハイフン許容（`^[\p{L}\p{N}_-]+$`）へ統一して設計書（`06_data_structure_specification.md`）と実装を整合させる。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `src/index.ts` の識別子検証ヘルパーおよび `generate_slide_deck` が稼働している状態, When `filenamePrefix` に `../outside`・`a/b`・`a\b`・`.`・`..`・空文字 `""`・NUL文字・Windows予約名 `CON`・101文字超の文字列を渡した場合と、有効な `demo-deck_01` または日本語プレフィックス（例: `D01-000001_テスト`）を渡した場合, Then 不正値は `slides/` 外へのファイル・ディレクトリ生成を行わずに `isError: true` かつ `[ERR-VAL-001]` を含むエラーで拒否され、有効値のみが `SLIDES_DIR` 配下へ生成されること。
- [x] **AC-2:** Given `loadDeck()` および全デッキ操作ツール（`get_slide_deck`, `insert_slide`, `update_slide`, `delete_slide`, `update_deck_settings`）が稼働している状態, When `fileId` に `../outside`・`sub/id`・`..\outside`・`..`・空文字・シンボリックリンク脱出パスを指定した場合, Then ファイル読込および再ビルドを実行せずに `isError: true` かつ `[ERR-VAL-001]` を含むエラーで拒否されること。
- [x] **AC-3:** Given `export_to_pdf` および `export_to_pptx` が稼働している状態, When `fileId` にパストラバーサル文字列（`../outside`, `a/b`, `..\outside`）を指定した場合と、既存の正規 `fileId`（存在しない正規ID `non_existent_deck_99999` 含む）を指定した場合, Then トラバーサル文字列は変換プロセスを起動せず `isError: true` かつ `[ERR-VAL-001]` で拒否され、正規IDは `SLIDES_DIR` / `OUTPUT_DIR` 配下でのみ探索・処理されること。
- [x] **AC-4:** Given `export_to_pdf` および `export_to_pptx` が稼働している状態, When `markdownPath` にリポジトリ外の相対パス（`../outside/sample.md`）・リポジトリ外の絶対パス（`/tmp/outside.md`）・`ROOT_DIR` 外を指すシンボリックリンク・非Markdown拡張子（`package.json`）・NUL文字を含むパスを指定した場合と、`ROOT_DIR` 配下の正規Markdownパス（相対パス `slides/D01-000001_Marpの使い方/D01-000001_Marpの使い方.md` および `ROOT_DIR` 内絶対パス）を指定した場合, Then 境界外・非許可パスはファイル参照および変換を実行せず `isError: true` かつ `[ERR-VAL-001]` で拒否され、`ROOT_DIR` 配下の正規 `.md` パスは正常に処理されること。
- [x] **AC-5:** Given AC-1〜AC-4 のいずれかの不正入力により `[ERR-VAL-001]` エラーレスポンスが返却された状態, When 返却されたエラーテキストを検査したとき, Then ホストOS固有の絶対パス（`ROOT_DIR` 実パス等）および個人識別情報が 0 件であること。
- [x] **AC-6:** Given `PBI-044` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Dockerコンテナ内で `npm run build`、追加回帰テスト、既存Python単体テスト（`python3 -m unittest discover -s tests -p "test_*.py"`）、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、全テスト合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-006`, `REQ-NFR-005` / `FNC-006` / `EXT-MCP-001`〜`EXT-MCP-007`（および `export_to_pptx`、`ERR-VAL-001`） / `MOD-SRV-001` / `PRG-SRV-001`（`FN-SRV-002`〜`FN-SRV-008`, `FN-SRV-016`, `FN-SRV-017` および新規検証ヘルパー `FN-SRV-019`〜`FN-SRV-021` 候補） / `DAT-TYP-001-F01`
- **変更対象ファイル候補（Stage B）:** `src/index.ts`, `tests/verify_mcp_path_traversal.js`（または `tests/` 配下の回帰テスト新規追加＋`package.json` スクリプト登録検討）, `docs/01_requirements/01_requirements_specification.md`, `docs/02_basic_design/03_external_interface_specification.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/06_data_structure_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** 外部I/Fシグネチャ（ツール名・引数名・正常系レスポンス形式）の変更なし。外部I/F仕様書（`DOC-BD-003` 第3章 `ERR-VAL-001`）の発生条件へパストラバーサル・境界外パス拒否を追記する軽微差分あり（既存正常系契約と100%後方互換）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-006`（`REQ-FNC-006-AC03` 追加）、`REQ-NFR-005`（MCPサーバー入力のパストラバーサル検証・ホスト絶対パス非露出を拡充）
- **追加・更新した設計書/モジュールID:** `MOD-SRV-001`, `ERR-VAL-001`, `DAT-TYP-001-F01`, `PRG-SRV-001`（`FN-SRV-002`〜`008`, `FN-SRV-016`, `FN-SRV-017`, `FN-SRV-019`〜`021` / `INT-SRV-008`, `009`, `012`〜`018`, `020`〜`022`）
- **追加・更新したテストID:** `TEST-UT-021`（`TRS-UT-021-R01`）, `TEST-IT-017`（`TRS-IT-017-R01`）, `TEST-ST-029`（`TRS-ST-029-R01`）
- **実施記録:** Stage A `[A-Plan]` 独立レビュー PASS 後に人間承認受領 → Stage B `[B1-Req]`〜`[B4-Impl]`（`validateSafeIdentifier`, `assertPathWithinBase`, `resolveSafeMarkdownPath` 実装および全8ツール・`saveDeckAndRebuild`・`loadDeck` への統合）および `[B5-Test]`（`verify_mcp_path_traversal.js`・`test_mcp_path_traversal.py` PASS・仕様書/成績書更新）完了。
