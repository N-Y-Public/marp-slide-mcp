---
pbi_id: "PBI-025"
title: "手動開発依頼時の独立セッション補助レビュー導入・Stage A人間承認ゲート強制および工程・合否基準の明確化"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [28]
related_req_ids: ["REQ-FNC-009", "REQ-NFR-008"]
related_mod_ids: ["MOD-SKL-001", "MOD-AUT-001"]
related_test_ids: ["TEST-UT-010", "TEST-ST-017"]
---

# [PBI-025] 手動開発依頼時の独立セッション補助レビュー導入・Stage A人間承認ゲート強制および工程・合否基準の明確化

> 関連 GitHub Issue: [#28 - fix: 24H365D開発以外（手動でAntigravityにIssue作業依頼等）の際にStage Aのゲート（人間への確認）がされないことがある](https://github.com/N-Y-Public/marp-slide-mcp/issues/28)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 人間が手動で作業依頼した際、計画書作成後に確認待ちで停止せず実装まで自動進行してしまう場合があった。

### 作業内容
- 手動依頼時は独立確認を補助として実施した後に必ず停止し、人間の明示許可なしに次工程へ進まない規約を徹底する。

### 未対応時の影響・実害
- 意図しない方針で設計・実装が進み、大規模な手戻りが発生する。

### 実施による効果
- 人間の承認責任と独立確認の補助を両立させ、安心して作業を任せられる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** リポジトリメンテナーおよび手動でAntigravity 2.0にIssue解決を依頼する開発者
- **〜したい (I want to):** 手動でのIssue作業依頼時において、AIエージェントがStage A（PBI起票）を完了した際に、起票者とは別の独立セッション（サブエージェント＋`review-gate`）によるレビューを人間レビューの補助として実施した上で必ず停止し、人間が明示的に許可を出すまでStage B（設計・実装・テスト）へ進まないように強制したい。また、手動開発時と24H365Dデーモン開発時の作業工程および各工程の合否判定基準を明確化したい
- **なぜなら (So that):** 現状の `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md` ではStep 0（PBI起票）の完了ゲートに「手動依頼時は人間の承認待ちで停止する」旨の強制規定が欠落しており、未承認のPBIで設計・実装・テストまで自動進行してしまう不具合を根絶するとともに、独立セッションによる客観レビューで人間のPBI確認負荷と抜け漏れを低減するため（Issue #28）

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. ルール・憲法およびスキルへの手動Stage A人間承認ゲートと独立セッション補助レビューの明文化**:
  - `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`（24KB上限以内を維持）、および `.agents/skills/ipa-pbi-orchestrator/SKILL.md` を更新し、**手動開発モード**と**24H365D自律デーモンモード**のゲート分岐を明文化する。
  - **手動開発モード**（対話セッションでの「Issue #xxx に対応せよ」等の依頼）では、以下の順序を強制する:
    1. **Step 0 (Stage A 起票)**: ブランチ名検査・是正を行い、`docs/backlog/todo/PBI-xxx_*.md` を作成する。
    2. **独立セッション補助レビュー**: 起票セッションとはコンテキストを分離した独立セッション（`invoke_subagent` による `research` 等の独立レビュアーサブエージェント）および Docker 内 `autonomous_dev_loop.py review-gate`（`--drafter ROLE-PM --reviewer ROLE-ARCH`）を実行し、PBIの妥当性・曖昧さ・抜け漏れを客観検査する（指摘があればStage A内で是正する）。
    3. **人間へのレビュー依頼と強制停止**: 作成したPBIと独立セッションのレビュー結果を**人間レビューの補助情報**として提示した上で、**必ずツール実行を停止**する。独立セッションが `PASS` を返しても自動移行は行わず、人間から明示的な移行許可（「問題ない」「Stage Bへ進め」「承認」等）を受領するまでStage B（Step 1〜5）への移行を禁止する。
  - **24H365D自律デーモンモード**（`scripts/autonomous_daemon.py` / `run-daemon` 実行時）では、作業工程は手動時と同一としつつ、Stage A→Stage B移行のみ独立審査エージェント（`ROLE-ARCH` による `evaluate_stage_a_to_b_gate`）が人間の明示的指示なしで自動判定して進行し、AIの自律作業上限を「DoD合格後のPR作成（またはPRドラフト生成）」まで、最終的な `main` マージは人間の判断とすることを明記する。
- **2. 工程表および各工程の合否判定基準の整理・文書化**:
  - 手動開発時と24H365D開発時の共通工程（Stage A / 移行ゲート / Stage B Step 1〜5 / PR・マージ）と、各工程の合否判定者・判定方法・Exit Criteriaを一覧表として `IPA_FRAMEWORK_SETUP.md` および `.agents/rules/ipa-process-gate.md` / 設計書へ整理・反映する。
- **3. 整合性検査・回帰テストの追加**:
  - `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md` に手動Stage A人間ゲート規定・独立セッション補助レビュー規定・モード分岐が欠落していないこと、および `ipa-process-gate.md` が24,000バイト以下であることを検証するテストケース（`TEST-UT-*` / `TEST-ST-*`）を追加する。

### 2.2 やらないこと (Out of Scope)
- **24H365D運用時のDoD定義・実行仕様の変更**: `scripts/autonomous_config.json` の `dod_commands`（`npm run build`, `unittest`, `verify_rtm.py`）および `scripts/autonomous_daemon.py` のDoD検証・PRドラフト生成ロジックは現状のまま変更しない。
- **手動実行時における独立セッション判定での自動移行**: 独立セッションレビューはあくまで人間レビューの補助であり、手動時のStage A→Stage B移行許可は人間の明示的指示のみに限定する。
- **24H365D自律デーモンにおける人間無承認での `main` マージ**: 最終的な `main` 取り込みは必ず人間の判断とする。
- 既存の完了済みPBI（`docs/backlog/done/PBI-002`〜`PBI-024`）の過去ログ改変。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 手動開発モードを統制する `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`、および `.agents/skills/ipa-pbi-orchestrator/SKILL.md` において, When Step 0（Stage A: PBI起票・解析）のExit Criteriaおよびゲート規定を検査したとき, Then 手動依頼時はPBI作成後に別セッション（独立レビュアーサブエージェント＋`review-gate`）による補助レビューを実施した上で人間へレビュー依頼を行い、人間の明示的承認なしにStage B（Step 1〜5）へ進んではならない旨が明記されていること。
- [x] **AC-2:** Given 手動開発モードにおけるStage A完了後の独立レビュー規定において, When 起票エージェントが別コンテキストの独立レビュアーセッション（`invoke_subagent`）を用いてPBIを審査したとき, Then 独立セッションの審査結果が人間レビューの補助情報として提示され、独立セッションが `PASS` を返した場合であっても人間の明示的承認指示を受領するまでStage Bへ移行しないこと。
- [x] **AC-3:** Given 24H365D自律デーモンモードの仕様定義および運用ドキュメント（`IPA_FRAMEWORK_SETUP.md`・`.agents/rules/ipa-process-gate.md`・`.agents/skills/ipa-pbi-orchestrator/SKILL.md`）において, When 手動開発時と24H365D開発時の工程表・合否判定基準・DoD定義を検査したとき, Then 両モードの作業工程（Stage A〜Step 5）は同一であり、Stage A→B移行のみ24H365D時は独立審査エージェント `ROLE-ARCH` が自動判定し、24H365D時のDoD（`npm run build`, `unittest`, `verify_rtm.py`）は現状のまま不変であり、最終的な `main` マージは人間判断（自律AI上限はPRまで）であることが明記されていること。
- [x] **AC-4:** Given `.agents/rules/ipa-process-gate.md` および追加された回帰テスト・検証スクリプトにおいて, When Dockerコンテナ内で `npm run build`、自動テスト（`python3 -m unittest discover -s tests -p "test_*.py"`）、および `verify_rtm.py` を実行したとき, Then `ipa-process-gate.md` のサイズが24,000バイト以下であり、ビルドエラー0件、テスト全件合格、RTM断絶0件で終了コード0となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-009`（GitHub運用・タスク開始プロトコル）、`REQ-FNC-011` / `REQ-FNC-013` / `REQ-NFR-008`（Stage A→Bゲート統制）
  - `MOD-SKL-001`（スキル・ルール体系）、`MOD-AUT-001`（24H365D自律開発統制）
  - `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`IPA_FRAMEWORK_SETUP.md`
  - `docs/01_requirements/01_requirements_specification.md`、`docs/02_basic_design/02_functional_specification.md`、`docs/03_detail_design/01_software_structure_design.md`、`docs/04_test/01_test_specification.md`、`docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** なし（ガバナンスルール・スキル・運用ドキュメント・回帰テストの是正。24H365D用DoDコマンドは変更なし）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009`（`REQ-FNC-009-AC03` 追加）、`REQ-NFR-008`
- **追加・更新した設計書/モジュールID:** `FNC-009`, `MOD-SKL-001`, `MOD-AUT-001`, `PRG-SKL-001`
- **追加・更新したテストID:** `TEST-UT-010` (`TRS-UT-010-R01`), `TEST-ST-017` (`TRS-ST-017-R01`)
