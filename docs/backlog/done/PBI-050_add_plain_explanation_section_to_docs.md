---
pbi_id: "PBI-050"
title: "PBI・PR本文・Issue完了コメント・日報・週報への管理職向け平易「解説」章の必須化およびひな型・検査器の追従改修"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [48]
related_req_ids: ["REQ-FNC-009", "REQ-FNC-010", "REQ-FNC-011", "REQ-FNC-013"]
related_mod_ids: ["MOD-DOC-001", "MOD-SKL-001", "MOD-AUT-001"]
related_test_ids: ["TEST-UT-027", "TEST-IT-023", "TEST-ST-035"]
---

# [PBI-050] PBI・PR本文・Issue完了コメント・日報・週報への管理職向け平易「解説」章の必須化およびひな型・検査器の追従改修

> 関連 GitHub Issue: [#48 - docs: PBI、PRコメント、Issueへの完了コメント、について平易な記述を行うセクションを追加](https://github.com/N-Y-Public/marp-slide-mcp/issues/48)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する。

### 背景
現在、開発作業の計画書、変更提案書、完了報告、および定期レポートは、システム内部のプログラム構造や実装手順を熟知した担当者向けに書かれている。そのため、現場の細かい実装作業から離れている技術部門の管理職や、すべての内部仕様を把握していない新しい保守担当者が文書を読んだ際、何が課題で何を変えようとしているのかを即座に把握して承認判断を下すことが難しい状態にある。

### 作業内容
開発計画書、変更提案書、完了報告コメント、日報、および週報の5種類の文書について、文書の冒頭に「解説」の章を設けることを必須とする。解説の章には「背景」「作業内容」「未対応時の影響・実害」「実施による効果」の4つの見出しを必ず配置し、プログラムの内部構造や専門用語に頼らない平易な言葉で要点を整理する仕組みを整える。併せて、各文書のひな型を改訂または新設し、文書がひな型通りの構成で平易に書かれているかを自動で点検する検査機能を改修する。

### 未対応時の影響・実害
専門的な実装用語ばかりの文書が継続して提出されると、管理職が変更のリスクや業務上の意味を正しく見極められず、承認判断の遅延や意図しない変更の見落としが生じる。また、一部の文書だけ書式が異なったり、解説欄が未記入のまま残ったりする運用上のばらつきを防げず、保守担当者の引き継ぎや品質確認の負荷が高止まりする。

### 実施による効果
管理職やスキルレベルの異なる保守担当者が、どの文書を見ても同じ構成で「なぜ必要なのか」「何をするのか」「放置すると何が困るのか」「実施すると何が良くなるのか」を短時間で正確に把握できるようになる。さらに、記述漏れや難解な実装詳細の混入を自動検査で事前に止められるため、承認審査の迅速化と文書品質の均一化を両立できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 実装作業から離れている技術部門の管理職・レビュー承認者、および多様なスキルレベルを持つリポジトリメンテナー（`ROLE-MAINTAINER`, `ROLE-PROJECT-DIRECTOR`）
- **〜したい (I want to):** 対象5ドキュメント（PBI・PR本文・Issue完了コメント・日報・週報）のすべてに、背景・作業内容・未対応時の影響と実害・実施による効果の4観点で構成される平易な「解説」章を必須化し、ひな型・自動生成ツール・自動検査器を統一対応させたい
- **なぜなら (So that):** コード詳細を把握していない承認者やメンテナーでもドキュメントの意義・リスク・効果を正しく理解して承認可否を判断でき、記述漏れや専門用語過多を検査器で機械的に防止できるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 対象5ドキュメント共通の「解説」章仕様の標準化:**
  - 見出し配置: 既存章番号（PBIの1〜5、日報のセクション5コメント欄、週報の1〜6、PRの1〜5）との後方互換性を維持しつつ冒頭で即座に読めるよう、PBI・PR本文・日報・週報は `## 0. 解説`、新規作成するIssue完了コメントは `## 1. 解説` とする。
  - 必須4項目（全5文書統一）: `### 背景`、`### 作業内容`、`### 未対応時の影響・実害`、`### 実施による効果`。
  - 記述難易度指針: 技術部門の管理職が承認可否を判断できる平易な表現とし、関数引数・内部変数・ソースコードパス・コードブロック等の実装詳細を書かない。
- **2. 5種ひな型（テンプレート）の作成・改訂:**
  - `docs/templates/tpl_98_pbi_template.md` へ `## 0. 解説` と4項目・記述ガイドを追加する。
  - `.github/pull_request_template.md` へ `## 0. 解説` と4項目・記述ガイドを追加する。
  - `docs/templates/tpl_95_issue_completion_comment.md` を新規作成し、`## 1. 解説` と4項目・関連成果物リンク・検証結果サマリーを定義する。
  - `docs/templates/tpl_96_daily_report.md` へ `## 0. 解説` と4項目のプレースホルダを追加する。
  - `docs/templates/tpl_97_weekly_report.md` へ `## 0. 解説` と4項目のプレースホルダを追加する。
- **3. 自動検査器の拡張:**
  - 共通検査ロジック（`## 0. 解説` / `## 1. 解説` の存在、必須4項目の存在、実文書での非空・未記入プレースホルダ残存検知、禁止曖昧語・Q-09検査、および「解説」章内のフェンスドコードブロック・関数呼出記法 `xxx()`・ソースコードパス・低水準実装語を検出する `[EXP-TOO-TECHNICAL]` 検査）を実装する。
  - `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`（`verify_pbi_backlog` 拡張および新規テンプレート・レポート・PRドラフト検査関数追加）にて、全5種ひな型、`docs/backlog/todo/`・`in_progress/` の全PBI、`PBI-050` 以降の `done/` 全PBI、および `docs/reports/{daily,weekly}/` 配下の全レポート（既存サンプル4件も新形式へ更新）を検査する（完了済み履歴の `done/PBI-002`〜`PBI-049` は経過措置として免除する）。
  - `scripts/autonomous_dev_loop.py` の `evaluate_stage_a_to_b_gate`（`review-gate`）にて全審査対象PBIへ「解説」章・4項目・平易度検査を強制適用し、さらにPR本文・Issue完了コメントを含む全5種ドキュメントを単体検査できる `validate-doc --doc-type {pbi|pr|issue-comment|daily-report|weekly-report} --file <path>` サブコマンドを追加する。
- **4. 自動生成スクリプト・設定・既存サンプルの追従:**
  - `scripts/generate_reports.py`（`generate_daily_and_weekly_reports`）が日報・週報の `## 0. 解説` 4項目を平易な文面で自動生成するよう拡張する（`custom_context` 上書き対応・未置換プレースホルダ0件、`apply_maintainer_feedback` 誤抽出0件）。
  - `scripts/autonomous_daemon.py` の `_default_stage_a_drafter` および `generate_pr_draft_file` を新テンプレート準拠へ更新し、Issue完了コメントドラフト生成補助関数を追加する。
  - `scripts/autonomous_config.json` と `scripts/autonomous_daemon.py` の `get_default_agent_providers()` の `stage_a` ワーカープロンプトへ `## 0. 解説` 記載指示を完全同期反映する。
  - 既存サンプル（`docs/backlog/todo/PBI-001_sample.md`、`docs/reports/daily/2026-11-07_*.md` 3件、`docs/reports/weekly/2026-W46_weekly_report.md` 1件）へ `## 0. 解説` を追記する。
- **5. ガバナンス文書・スキル・設計図書・自動テスト・RTMの差分更新（Stage B 実施対象）:**
  - `.agents/skills/github-workflows/SKILL.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/rules/ipa-process-gate.md`（24,000バイト以下維持）、`AGENTS.md` / `GEMINI.md`（完全一致維持）、`CONTRIBUTING.md`、`IPA_FRAMEWORK_SETUP.md` を更新する。
  - 要件定義書・基本設計書（変更有無判定）・詳細設計書・テスト仕様書・テスト成績書・RTMを差分更新し、`tests/test_verify_doc_syntax.py`（テンプレート総数23件追従）および `tests/test_autonomous_dev_system.py`（既存PBIフィクスチャ更新＋新規単体・結合・総合テスト追加）を更新する。

### 2.2 やらないこと (Out of Scope)
- 過去の完了済みPBI 41件（`docs/backlog/done/PBI-002`〜`PBI-049`）への遡及的な「解説」章の追記。
- GitHub上の過去クローズ済みIssue / PRへの遡及コメント編集。
- 設計図書正本（`DOC-REQ-*`, `DOC-BD-*`, `DOC-DD-*` 等、`verify_doc_syntax.py` の管轄対象）への「解説」章追加および `DOC-GOV-003` 第1章固定構造の変更。
- MCPサーバー本体（`src/index.ts`）・Marpテーマ・PPTXコンバーター・監視GUIフロントエンドの変更、および新規外部パッケージの導入。

### 2.3 曖昧さ4分類チェック結果（仕様案・確認事項）
- **【未定義】**:
  1. Issue完了コメントの標準ひな型が未存在のため、`docs/templates/tpl_95_issue_completion_comment.md` を新設する仕様案とした。
  2. 既存章番号（PBI・PR・日報・週報のセクション1〜6）と検査器の互換性を保つため、PBI・PR本文・日報・週報は `## 0. 解説`、新設のIssue完了コメントは `## 1. 解説` とし、配下の4項目名を `### 背景`・`### 作業内容`・`### 未対応時の影響・実害`・`### 実施による効果` に統一する仕様案とした。
  3. 完了済み履歴 `docs/backlog/done/PBI-002`〜`PBI-049` は経過措置として「解説」章検査を免除し、全5種ひな型、`todo/`・`in_progress/` の全PBI、`PBI-050` 以降の `done/` 全PBI、および全レポートを厳格検査対象とする仕様案とした。
  4. 「難しすぎる記述」の機械判定基準（`[EXP-TOO-TECHNICAL]`）として、解説章内のコードブロック・関数呼出記法 `xxx()`・ソースコードパス（拡張子 `.py`/`.ts`/`.js`/`.css`/`.json`/`.yml` を含むパス）・低水準実装語（`引数`, `戻り値`, `コールバック`, `ミューテーション`, `AST`, `正規表現`, `stdout`, `stderr`, `JSON-RPC`, `Zod` 等）を禁止し、管理ID（`Issue #48`, `PBI-050`, `REQ-*`）の記載は許容する仕様案とした。
- **【多義】**:
  1. Issue #48 本文の「PRコメント」は承認起点となるPull Request本文（`.github/pull_request_template.md` および `generate_pr_draft_file` が生成するPRドラフト）を対象とする解釈とした。
  2. 「ひな型通りのドキュメントか確認する検査器」は、`verify_rtm.py`（リポジトリ内一括検証）・`autonomous_dev_loop.py review-gate`（Stage A ゲート強制）・`autonomous_dev_loop.py validate-doc`（PR本文・Issue完了コメントを含む全5種単体検証）の3系統で網羅する方針とした。
- **【暗黙】**:
  1. `generate_reports.py` が生成する日報・週報の「解説」章に指示コマンド例示を誤混入させず、`apply_maintainer_feedback()` のメンテナー指示抽出が誤動作しない構造を維持する。
  2. `scripts/autonomous_config.json` と `scripts/autonomous_daemon.py` の `get_default_agent_providers()` の `stage_a` プロンプト定義を完全同期させる。
  3. `AGENTS.md` と `GEMINI.md` の完全一致、および `.agents/rules/ipa-process-gate.md` の 24,000バイト以下制約を維持する。
- **【矛盾】**:
  1. `tests/test_verify_doc_syntax.py` に存在する `len(templates) == 22` 固定アサーションが `tpl_95_issue_completion_comment.md` 追加により不一致となるため、`23` 件へ更新する。
  2. `tests/test_autonomous_dev_system.py` の既存テストが旧形式の `PBI-019` や解説章なしのインラインPBIフィクスチャを用いて `evaluate_stage_a_to_b_gate` の `PASS` を検証しているため、Stage B にて対象テストの検証用フィクスチャおよび参照先を新仕様対応へ更新する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 5種類の対象ドキュメントひな型（`docs/templates/tpl_98_pbi_template.md`, `.github/pull_request_template.md`, `docs/templates/tpl_95_issue_completion_comment.md`, `docs/templates/tpl_96_daily_report.md`, `docs/templates/tpl_97_weekly_report.md`）がリポジトリに配置された状態, When 各ひな型の章構成と記述内容を検証したとき, Then すべてのひな型に「解説」章・管理職向け記述難易度ガイド・必須4項目（`背景`, `作業内容`, `未対応時の影響・実害`, `実施による効果`）が定義され、ホスト絶対パスおよびハングル文字が0件であること。
- [x] **AC-2:** Given `scripts/autonomous_dev_loop.py` の `evaluate_stage_a_to_b_gate`（`review-gate`）へ審査対象PBIを渡す状態, When 適合PBI、解説章欠落PBI、4項目欠落PBI、未記入プレースホルダ残存PBI、および解説章内へ関数引数・コードブロック・ソースコードパス等の実装詳細を混入させたPBIをそれぞれ審査したとき, Then 適合PBIは `PASS`、各違反PBIは固有のエラーコード（`[EXP-TOO-TECHNICAL]` 等）を伴って `REJECT` となること。
- [x] **AC-3:** Given `scripts/autonomous_dev_loop.py` の `validate-doc --doc-type {pbi|pr|issue-comment|daily-report|weekly-report} --file <path>` コマンドを実行する状態, When 全5種ドキュメントの適合ファイルおよび各違反ファイル（章欠落・4項目欠落・空欄・低水準実装詳細混入）を検証したとき, Then 適合時は終了コード0・違反0件、違反時は非ゼロ終了コードと固有エラーコードが返却されること。
- [x] **AC-4:** Given `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行する状態, When 全5種ひな型、`docs/backlog/todo/`・`in_progress/` の全PBI、`PBI-050` 以降の `done/` 全PBI、および `docs/reports/{daily,weekly}/` 全レポートの「解説」章構造を検証したとき, Then 解説章または4項目が欠落・違反したファイルが存在する場合は非ゼロ終了コードで検出され、適合状態（履歴 `PBI-002`〜`PBI-049` は経過措置通過）では終了コード0となること。
- [x] **AC-5:** Given `scripts/generate_reports.py`（日報・週報）および `scripts/autonomous_daemon.py`（`_default_stage_a_drafter`, `generate_pr_draft_file`, Issue完了コメントドラフト生成補助）を実行する状態, When 日報・週報・PBIドラフト・PRドラフト・Issue完了コメントドラフトを生成したとき, Then すべてに平易な「解説」章4項目が未置換プレースホルダ0件で出力されて `validate-doc` を通過し、かつ生成された日報・週報に対して `apply_maintainer_feedback()` の誤抽出が0件であること。
- [x] **AC-6:** Given 関連スキル・ガバナンス文書・自動開発設定ファイル群（`.agents/skills/github-workflows/SKILL.md`, `.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`, `CONTRIBUTING.md`, `IPA_FRAMEWORK_SETUP.md`, `scripts/autonomous_config.json`, `scripts/autonomous_daemon.py`）が更新された状態, When 整合性検査を実施したとき, Then 全文書に解説章作成・検査ルールが反映され、`AGENTS.md` と `GEMINI.md` が完全一致し、`.agents/rules/ipa-process-gate.md` が24,000バイト以下であり、`autonomous_config.json` と `get_default_agent_providers()` が完全同期していること。
- [x] **AC-7:** Given `PBI-050` のStage Bにおける設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Dockerコンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー0件、既存・追加テスト全件合格、トレーサビリティ断絶0件・設計図書構文違反0件（終了コード0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-009`, `REQ-FNC-010`, `REQ-FNC-011`, `REQ-FNC-013` / `MOD-DOC-001`, `MOD-SKL-001`, `MOD-AUT-001`（`PRG-DOC-001`, `PRG-AUT-001`, `PRG-AUT-002`, `PRG-AUT-003`）
- **変更対象ファイル候補（Stage B）:** `docs/templates/tpl_98_pbi_template.md`, `.github/pull_request_template.md`, `docs/templates/tpl_95_issue_completion_comment.md`, `docs/templates/tpl_96_daily_report.md`, `docs/templates/tpl_97_weekly_report.md`, `docs/backlog/todo/PBI-001_sample.md`, `docs/reports/daily/2026-11-07_*.md`, `docs/reports/weekly/2026-W46_weekly_report.md`, `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`, `scripts/autonomous_dev_loop.py`, `scripts/generate_reports.py`, `scripts/autonomous_daemon.py`, `scripts/autonomous_config.json`, `.agents/skills/github-workflows/SKILL.md`, `.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`, `CONTRIBUTING.md`, `IPA_FRAMEWORK_SETUP.md`, `docs/01_requirements/01_requirements_specification.md`, `docs/03_detail_design/01_software_structure_design.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`, `tests/test_verify_doc_syntax.py`, `tests/test_autonomous_dev_system.py`
- **DB/外部IF変更の有無:** DB変更なし。CLI外部I/F（`EXT-CLI-003`）へ `validate-doc` サブコマンドを追加（既存オプションおよび終了コード契約は100%後方互換）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009`（`REQ-FNC-009-AC07` 追加）, `REQ-FNC-010`（`REQ-FNC-010-AC03` 追加）, `REQ-FNC-011`（`REQ-FNC-011-AC05` 追加）, `REQ-FNC-013`（`REQ-FNC-013-AC16` 追加）
- **追加・更新した設計書/モジュールID:** `MOD-DOC-001`, `MOD-SKL-001`, `MOD-AUT-001`（`PRG-DOC-001`, `PRG-AUT-001`, `PRG-AUT-002`, `PRG-AUT-003`, `FN-DOC-012`, `FN-DOC-018`, `FN-DOC-020`, `FN-AUT-002`, `FN-AUT-004`, `FN-AUT-015`, `FN-AUT-023`, `FN-AUT-037`, `FN-AUT-038`, `FN-AUT-145`, `FN-AUT-146`, `FN-AUT-147`, `INT-DOC-020`, `INT-AUT-145`, `INT-AUT-146`, `INT-AUT-147`）
- **追加・更新したテストID:** `TEST-UT-027` (`TRS-UT-027-R01`), `TEST-IT-023` (`TRS-IT-023-R01`), `TEST-ST-035` (`TRS-ST-035-R01`)（`tests/test_plain_explanation_section.py`, `tests/test_verify_doc_syntax.py`, `tests/test_stage_a_human_gate.py`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`）
