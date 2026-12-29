---
pbi_id: "PBI-088"
title: "ひな型含む全設計図書のMarkdown見出し直後に空行1行を必須化する規約・検査・一括整形"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [36]
related_req_ids: ["REQ-NFR-007"]
related_mod_ids: ["MOD-DOC-001"]
related_test_ids: ["TEST-ST-071", "TEST-IT-058", "TEST-UT-077"]
---

# [PBI-088] ひな型含む全設計図書のMarkdown見出し直後に空行1行を必須化する規約・検査・一括整形

> 関連 GitHub Issue: [#36 - docs: ひな型含む全図書について、`#`が付くMarkdownの章節項タイトルは、直後に空行１行はさむ。](https://github.com/N-Y-Public/marp-slide-mcp/issues/36)

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

現状の設計図書や雛形文書では、章・節・項の見出し行の直後に空行が入らず、そのまま表や本文が続いている箇所が多数存在する。この状態では、閲覧環境や文書変換ツールによって見出しと表・本文の境界が正しく解釈されない恐れがあり、人間にとっても視認性・可読性が低下している。

### 作業内容

設計図書記述標準へ「見出し行の直後には空行を1行挟む」規則を明文化し、既存の全対象図書および雛形文書に対して見出し直後の空行を一括補完する。あわせて自動構文検査ツールへ当該規則の検査機能を追加し、今後の追記や新規文書作成時に規則違反が自動的に検出・防止される仕組みを整備する。既存テストのうち見出し直後に空行がない前提の検証データも新基準に合わせて整合させる。

### 未対応時の影響・実害

見出しと本文・表・箇条書きが密着した状態が放置され、Markdown表示ツールや変換処理でレイアウト崩れ・解析不整合が発生し続ける。また、AIや人手による図書追記のたびに書式が揺らぎ、レビュー時の手戻りや体裁修正コストが増大する。

### 実施による効果

全設計図書および雛形の書式が統一され、可読性と表示互換性が向上する。さらに自動構文検査によって規則違反が機械的にブロックされるため、以降の文書保守におけるレビュー負荷と品質のばらつきを継続的に削減できる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** 設計図書の作成者・レビュアー・保守担当者（人間およびAIエージェント）
- **〜したい (I want to):** ひな型（テンプレート）を含む設計図書体系のすべてのMarkdown見出し行（`#`〜`######`）の直後に空行が1行入る状態へ統一し、自動構文検査で継続的に強制したい
- **なぜなら (So that):** Markdownパーサー間の解釈差異（特に見出し直後のテーブル・リスト・引用の崩れ）を防止し、図書の可読性とAI生成時の書式収束性を一貫して維持できるから

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

- **設計図書記述標準の改版**: `docs/00_project_charter/03_documentation_standard.md`（`DOC-GOV-003`）の第3.2節（見出しと章節項番号）へ「見出し行（`#`〜`######`）の直後には空行を厳密に1行入れる（0行・2行以上を禁止）」規則を追加する。
- **構文検査器へのルール追加**: `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py` に、以下2つの検査を追加する。
  - `doc_standard:` 保有37ファイル（正本18＋図書雛形19）の全構文検査（`check_file()`）内で、フェンスドコードブロックおよびFrontmatter外の見出し行直後が空行1行でない場合（0行または2行以上）を `[HDG-BLANKLINE]` として検出する。
  - 運用テンプレート `docs/templates/tpl_87`〜`tpl_98`（12ファイル）に対しても、既存のFrontmatter・章番号規則を適用せず **見出し直後の空行1行ルール（`[HDG-BLANKLINE]`）のみ** を継続的に自動検査する。
- **対象図書・雛形の一括整形**: 正本設計図書＋図書雛形37ファイルおよび運用テンプレート `tpl_87`〜`tpl_98` の12ファイル（計 **49ファイル**）について、見出し行直後の空行を厳密に1行へ統一する（本文・意味・ID・リンクは変更しない）。
- **既存テスト・設計書の同期**:
  - 要件定義書・方式設計書（該当確認）・詳細設計書（`PRG-DOC-001`）・テスト仕様書・テスト成績書・RTMをPBI単位で差分更新する。
  - `tests/test_verify_doc_syntax.py` 内のテストフィクスチャ（`CHAPTER1` 等の見出し直後に空行がない文字列）を新基準へ適合させ、新規検査ルールの単体・総合テスト（0行違反・2行以上違反・1行正常・連続見出し・コードブロック除外・Frontmatter除外・EOF除外・`tpl_87`〜`tpl_98` 検査）を追加する。

### 2.2 やらないこと (Out of Scope)

- 見出し直後の空行整形以外の本文リライト、見出し番号変更、ID体系変更、リンク書式変更。
- フェンスドコードブロック内（`` ``` `` / `~~~`）の `#` コメント行やサンプルMarkdownに対する空行挿入・違反検出。
- YAML Frontmatter 内の `#` コメント行に対する空行挿入・違反検出。
- `docs/backlog/`（todo/in_progress/done）および `docs/reports/` の歴史的記録・生成物の整形・検査。
- 運用テンプレート（`tpl_87`〜`tpl_98`）への `doc_standard:` 付与や章番号・Frontmatter9キー規則の適用。
- `slides/`、`themes/`、`prompts/`、`templates/` 等のスライド成果物・Marpテンプレート用Markdownの変更。

### 2.3 曖昧さ4分類の検出と確定方針

| 分類 | 箇所・論点 | 内容 | 確定方針（人間承認済み） |
| :--- | :--- | :--- | :--- |
| **【未定義】** | 「ひな型含む全図書」の厳密なディレクトリ範囲 | `docs/` には `doc_standard:` を持つ正本図書＋図書雛形（37ファイル）、運用テンプレート（`tpl_87`〜`tpl_98` の12ファイル）、バックログ・レポート（`docs/backlog/`・`docs/reports/`）が混在する。 | **確定（HC-088-01 案A-2）:** `doc_standard:` 保有37ファイルは一括整形＋全構文自動検査、運用テンプレート12ファイル（`tpl_87`〜`tpl_98`）は一括整形＋見出し空行ルール（`[HDG-BLANKLINE]`）のみ継続自動検査とし、`docs/backlog/`・`docs/reports/` は歴史的記録として対象外とする。 |
| **【未定義】** | 見出しがファイル末尾（EOF）にある場合 | 見出し行の次行が存在しない（EOF）ケースの扱いが未定義。 | 構文検査上は違反としない（見出し行の後に非空行が1行以上存在する場合に、直後の連続空行数を検査する）。 |
| **【未定義】** | 見出しが2行以上連続する場合（例: `# 1 章` の直後に `## 1.1 節`） | 親見出しと子見出しの間にも空行1行を必須とするか未定義。 | Issue #36 の文面に従い、次行が別見出し行であっても空行1行を必須とする。 |
| **【多義】** | 「直後に空行１行はさむ」の上限（連続2行以上の空行） | 空行が2行以上連続している場合を違反とするか許容するかが多義。 | **確定（HC-088-02 案B）:** 厳密に空行 **1行のみ** 許可とし、0行（欠落）および2行以上（過剰）をともに `[HDG-BLANKLINE]` 違反とする。 |
| **【暗黙】** | 見出し判定条件 | ATX見出し（`# `〜`###### `）のみを対象とするか、スペースなしの `#コメント` やコードブロック内も含めるか。 | `verify_doc_syntax.py` の既存見出し判定（`^(#{1,6}) (.*)$`、Frontmatterおよびフェンスドコードブロック外）と一致させる。 |
| **【矛盾】** | 既存単体テストとの衝突 | `tests/test_verify_doc_syntax.py` の `CHAPTER1` 定数等は見出し直後に空行がない形式で記述されているため、新検査ルール追加時に既存テストがそのままでは失敗する。 | Stage B-5 で `tests/test_verify_doc_syntax.py` の共通フィクスチャを新基準に合わせて更新し、全既存テストの合格を維持する。 |

## 3. 受け入れ基準 (Acceptance Criteria)

> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。

- [x] **AC-1:** Given `docs/00_project_charter/03_documentation_standard.md`（`DOC-GOV-003`）を開いた状態, When 第3.2節「見出しと章節項番号」および第6.2節「構文検査器と適用範囲」を確認したとき, Then 「見出し行（`#`〜`######`）の直後には空行を厳密に1行挟む（0行・2行以上禁止）」規則、コードブロック・Frontmatter・EOFの除外条件、および運用テンプレートへの空行ルール単独適用が明記され、改版履歴に `PBI-088` の行が追記されていること。
- [x] **AC-2:** Given 見出し行（`# `〜`###### `）の直後に空行が0行（テーブル・本文・箇条書き・引用・別の見出しが密着）または2行以上存在するMarkdown図書（`doc_standard:` 保有図書または運用テンプレート `tpl_87`〜`tpl_98`）が存在する状態, When `docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py` を実行したとき, Then 当該ファイルと行番号についてエラーコード `[HDG-BLANKLINE]` が報告され、終了コード `1` で終了すること。
- [x] **AC-3:** Given フェンスドコードブロック内（`` ``` `` / `~~~`）の `#` 行、YAML Frontmatter 内の `#` 行、またはファイル末尾（EOF）の見出し行を含むMarkdown図書が存在する状態, When `verify_doc_syntax.py` を実行したとき, Then 当該箇所は `[HDG-BLANKLINE]` 違反として誤検出されず終了コード `0` となること。
- [x] **AC-4:** Given `doc_standard:` を持つ全37ファイル（正本18＋図書雛形19）および運用テンプレート `docs/templates/tpl_87`〜`tpl_98`（12ファイル）の計49ファイルについて, When `verify_doc_syntax.py` を実行したとき, Then `[HDG-BLANKLINE]` 違反が `0` 件かつ終了コード `0` であり、既存のID定義・Obsidianリンク・本文の意味が保持されていること。
- [x] **AC-5:** Given Stage B での実装・一括整形が完了した状態, When Docker コンテナ内で `python3 -m unittest tests.test_verify_doc_syntax tests.test_plain_explanation_section tests.test_independent_agent_handoff -v` および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてエラー `0` 件かつ終了コード `0` で合格すること。
- [x] **AC-6:** Given 本PBIの全変更差分（設計書・スクリプト・テスト・コミット履歴）について, When `git diff` を検査したとき, Then 個人実名、認証情報、ホストOS固有の絶対パスの混入が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:**
  - `docs/00_project_charter/03_documentation_standard.md`（`DOC-GOV-003`: 第3.2節・第6.2節）
  - `docs/03_detail_design/03_program_specification.md`（`PRG-DOC-001` / `FN-DOC-001`（`check_docs`）・`FN-DOC-007`（`check_file`）・`FN-DOC-034`（`checkHeadingBlankLines`））
  - `docs/03_detail_design/02_internal_interface_specification.md`（`INT-DOC-034`（`checkHeadingBlankLines`））
  - `docs/04_test/01_test_specification.md` / `docs/04_test/02_test_report.md`
  - `docs/05_traceability/01_traceability_matrix.md`
  - `doc_standard:` を持つ正本18図書＋図書雛形19ファイル（計37ファイル）、および運用テンプレート `docs/templates/tpl_87`〜`tpl_98`（12ファイル）（HC-088-01 案A-2 確定）
- **既存実装への影響:**
  - `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`（`check_heading_blank_lines()` 追加、`check_file()`・`check_docs()` 連携）
  - `tests/test_verify_doc_syntax.py`（共通定数 `CHAPTER1`・画面仕様ヘルパー等の見出し直後空行対応および新規テスト3件追加）
- **既存スクリプト回帰リスク（要確認）:**
  - `docs/templates/tpl_95`〜`tpl_98` や設計図書を読み込んで行単位で解析するスクリプト（`validate-doc`、`generate_reports.py`、`verify_rtm.py` 等）が「見出しの直後（+1行目）に必ず本文や表がある」前提になっていないか、Stage B-5 の回帰テストで確認済み（全件合格）。
- **DB/外部IF変更の有無:**
  - DB変更なし。MCPツールの外部I/F変更なし。CLI構文検査器 `verify_doc_syntax.py` の検査項目・エラーコード `[HDG-BLANKLINE]` が1件追加される（既存の終了コード仕様 `0`/`1`/`2` は維持）。
- **PBI採番メモ:**
  - ユーザー指示（「現状のmainに存在するPBIの2つ後の番号を使用」）に基づき、`main` 上の最大PBI番号 `PBI-086` の2つ後である `PBI-088` を採番した。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** `REQ-NFR-007`（差分更新）
- **追加・更新した設計書/モジュールID:** `DOC-GOV-003` (v1.3.0), `DOC-DD-002` (v1.45.0 / `INT-DOC-034`), `DOC-DD-003` (v1.56.0 / `FN-DOC-034`), `MOD-DOC-001`, `PRG-DOC-001`
- **追加・更新したテストID:** `TEST-UT-077` (`TRS-UT-077-R01`), `TEST-IT-058` (`TRS-IT-058-R01`), `TEST-ST-071` (`TRS-ST-071-R01`)
