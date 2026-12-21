---
pbi_id: "PBI-026"
title: "Issue #23 ナラティブ章立て機能の最新main追従・ID採番再調整およびPR作成準備"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [23]
related_req_ids: ["REQ-FNC-007"]
related_mod_ids: ["MOD-SKL-001", "MOD-SRV-001"]
related_test_ids: ["TEST-IT-008", "TEST-ST-018"]
---

# [PBI-026] Issue #23 ナラティブ章立て機能の最新main追従・ID採番再調整およびPR作成準備

> 関連 GitHub Issue: [#23 - feat: skillで作成されるスライド資料の資料章立て流れがよりナラティブになるようにしたい](https://github.com/N-Y-Public/marp-slide-mcp/issues/23)
> 参照ローカル先行コミット: `feat/N-Y-Public/issue-23/narrative-slide-storyline-skill` (`8cef5d3`)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 先行作成した資料章立て改善の作業枝が最新本線から古くなり、番号重複や設計書競合で統合できなかった。

### 作業内容
- 最新本線基準で関連識別子を再採番し、設計図書・実装・テストの整合を取って統合可能な状態へ再調整する。

### 未対応時の影響・実害
- 有効な構成改善が本製品へ取り込めず、機能停滞と二重作業を招く。

### 実施による効果
- 競合や重複なく安全に本製品へ統合でき、聴衆疑問駆動の分かりやすい構成改善を届けられる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** `marp-slides` スキルおよびプロンプトテンプレートを用いてプレゼンテーション資料を作成するスライド作成者、ならびに本リポジトリのメンテナー
- **〜したい (I want to):** ローカルブランチ `feat/N-Y-Public/issue-23/narrative-slide-storyline-skill`（コミット `8cef5d3`）で先行実装された「聴衆疑問駆動型（全体結論起点 SCQA 展開・ページ間 Q&A 連鎖）ナラティブ章立て構成機能」を、現在の `main` ブランチ（`44aaa7b`、#26〜#28 マージ済み）に対してコンフリクトゼロ・ID重複ゼロ・全検証合格の状態で統合し、そのまま Pull Request を作成できる状態にしたい
- **なぜなら (So that):** `8cef5d3` は #25（`a02010a`）時点から分岐したまま未 push となっており、後続の #26〜#28 により `PBI-023`・`TEST-IT-007`・`TEST-ST-016` の各IDおよび7つの設計図書ファイルが `main` 側で先に使用・更新されているため、最新 `main` 基準でPBI・テストIDを再採番し設計図書差分と実装・テストを整合させないと、PR マージおよび Issue #23 クローズができないため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. ナラティブ章立て構成資産（スキル・プロンプト・サンプル）の取り込みと整合**:
  - `.agents/skills/marp-slides/SKILL.md`、`.agents/skills/marp-slides/references/slide_patterns.md`、`.agents/skills/marp-slides/examples/sample_deck_payload.json`、`prompts/mcp_slide_generator.md` に対し、`8cef5d3` で実装されたマクロ・ナラティブ構成規則（全体結論起点＋Why/What/How/Impact 展開）およびミクロ Q&A 連鎖プロトコル（前頁の聴衆疑問に対する次頁 `claim` での回答、Bad/Good 対比表、Q&A 連鎖サンプルデッキ）を現在の `main` 基準へ取り込む。
- **2. ID重複解消・IPA設計図書の最新 `main` 基準での差分更新**:
  - `main` で使用済みの `PBI-023` / `TEST-IT-007` / `TEST-ST-016` との衝突を解消し、本作業を `PBI-026`、追加テストケースを既存最大連番の次番（`TEST-IT-008`・`TEST-ST-018`、成績書結果IDを `TRS-IT-008-R01`・`TRS-ST-018-R01`）として採番する。
  - `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-007-AC02`, `REQ-FNC-007-AC03`）、`docs/02_basic_design/02_functional_specification.md`（`FNC-007`）、`docs/03_detail_design/01_software_structure_design.md`・`03_program_specification.md`（`MOD-SKL-001`, `MOD-SRV-001`, `PRG-SKL-001`）、`docs/04_test/01_test_specification.md`・`02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md` をコンフリクトなく差分更新する。
- **3. テストコードの取り込み・ID追従およびPR作成準備**:
  - `tests/test_narrative_storyline_skill.py` を取り込み、`@test` 追跡タグおよび docstring 内のテストIDを新採番（`TEST-IT-008` / `TEST-ST-018`）に整合させる。
  - PR テンプレート（`.github/pull_request_template.md`）に準拠した PR ドラフト `docs/reports/pr_drafts/PR_issue_23_PBI-026.md` を整備する。
  - Docker コンテナ内で `npm run build`、全 Python 単体・結合・総合テスト（`python3 -m unittest discover -s tests -p "test_*.py"`）、および `verify_rtm.py`（`DOC-GOV-003` / `DOC-GOV-004` / RTM 双方向追跡検査）を実行し、全項目合格かつ `main` との差分がコンフリクトフリーで PR 作成可能な状態にする。

### 2.2 やらないこと (Out of Scope)
- `main` に既に取り込まれている過去完了済み PBI（`docs/backlog/done/PBI-002`〜`PBI-025`）および既存テストID（`TEST-IT-007`, `TEST-ST-016`, `TEST-ST-017`）の内容・採番の改変。
- `generate_slide_deck` MCP ツールの TypeScript 入力スキーマ（Zod 定義）に対する破壊的変更。
- 本PBI単独でのリモートへの `git push`、GitHub 上での Pull Request 実作成（`create_pull_request`）、および `main` ブランチへの直接マージ（人間の明示的指示後に別途実施、または人間が対応）。
- 元ブランチ `feat/N-Y-Public/issue-23/narrative-slide-storyline-skill` および他ワークツリー `resolve_issue_twenty_three` の勝手な削除。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `main`（`44aaa7b` 以降）から分岐した作業ブランチ `feat/antigravity-2.0/issue-23/narrative-slide-storyline-pr` において, When `.agents/skills/marp-slides/SKILL.md`、`.agents/skills/marp-slides/references/slide_patterns.md`、および `prompts/mcp_slide_generator.md` を検査したとき, Then 冒頭で全体結論（Governing Thought）を提示し聴衆の大局的疑問（Why / What / How / Impact）に沿って章立てを展開するマクロ・ナラティブ構成規則と、前頁（ページ $N$）の聴衆疑問に対する回答を次頁（ページ $N+1$）の `claim` として連鎖させるミクロ Q&A 連鎖規則、および書き手目線（Bad例）対聴衆疑問駆動（Good例）の対比表が定義されていること。
- [x] **AC-2:** Given `.agents/skills/marp-slides/examples/sample_deck_payload.json` において, When JSON 構文とスライド展開順序および `generate_slide_deck` 入力スキーマとの整合性を検査したとき, Then 冒頭スライドの全体結論から後続スライドの各 `claim` までが聴衆の疑問と回答の連鎖（5スライド以上のストーリーライン）として構成され、スキーマ必須項目を満たしていること。
- [x] **AC-3:** Given 最新 `main` の設計図書および新規テストファイル `tests/test_narrative_storyline_skill.py` において, When `PBI-026`、新規採番テストID（`TEST-IT-008`・`TEST-ST-018`）、および全7つの更新対象設計図書を検査したとき, Then `main` 上の既存 `PBI-023`〜`PBI-025`・`TEST-IT-007`・`TEST-ST-016`〜`017` とID重複が0件であり、`PBI-026` ↔ `REQ-FNC-007` ↔ `MOD-SKL-001` / `MOD-SRV-001` ↔ `TEST-IT-008` / `TEST-ST-018` の双方向追跡が一致していること。
- [x] **AC-4:** Given 本PBIの全変更が適用された作業ブランチにおいて, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー0件、全自動テスト合格（失敗0件）、RTM断絶0件・構文違反0件（終了コード0）であり、かつ `git merge-base main HEAD` が最新 `main` と一致してコンフリクトなしで PR 作成可能な状態であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-007`: `REQ-FNC-007-AC02`, `REQ-FNC-007-AC03` 追加）
  - `docs/02_basic_design/02_functional_specification.md`（`FNC-007`）
  - `docs/03_detail_design/01_software_structure_design.md`（`MOD-SKL-001`, `MOD-SRV-001`）, `03_program_specification.md`（`PRG-SKL-001` 節番号繰り下げ `2.5.1.4` / `2.5.1.5`、`PRG-SRV-001` / `FN-SRV-002` 参照）
  - `docs/04_test/01_test_specification.md`（`TEST-IT-008`, `TEST-ST-018` 追加）, `02_test_report.md`（`TRS-IT-008-R01`, `TRS-ST-018-R01` 追加）
  - `docs/05_traceability/01_traceability_matrix.md`（`PBI-026` 行追加および集計表更新）
  - `.agents/skills/marp-slides/SKILL.md`, `.agents/skills/marp-slides/references/slide_patterns.md`, `.agents/skills/marp-slides/examples/sample_deck_payload.json`, `prompts/mcp_slide_generator.md`, `tests/test_narrative_storyline_skill.py`, `docs/reports/pr_drafts/PR_issue_23_PBI-026.md`
- **DB/外部IF変更の有無:** 外部I/Fに対する破壊的変更なし（スキル・プロンプト・サンプル・テスト・設計図書・PRドラフトの整備のみ）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-007`（`REQ-FNC-007-AC02`, `REQ-FNC-007-AC03` 追加）
- **追加・更新した設計書/モジュールID:** `FNC-007`, `MOD-SKL-001`, `MOD-SRV-001`, `PRG-SKL-001`（`2.5.1.4`, `2.5.1.5`）
- **追加・更新したテストID:** `TEST-IT-008` (`TRS-IT-008-R01`), `TEST-ST-018` (`TRS-ST-018-R01`)
