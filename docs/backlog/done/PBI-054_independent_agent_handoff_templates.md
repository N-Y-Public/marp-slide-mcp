---
pbi_id: "PBI-054"
title: "工程別独立エージェント実行仕様への変更と各工程間「成果報告・作業依頼書」テンプレートの新設"
type: "feature"
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [65]
related_req_ids: ["REQ-FNC-009"]
related_mod_ids: ["MOD-SKL-001"]
related_test_ids: ["TEST-UT-031", "TEST-IT-027", "TEST-ST-039"]
---

# [PBI-054] 工程別独立エージェント実行仕様への変更と各工程間「成果報告・作業依頼書」テンプレートの新設

> 関連 GitHub Issue: [#65 - feat: 工程別独立エージェント実行仕様への変更と各工程間「成果報告・作業依頼書」テンプレートの新設](https://github.com/N-Y-Public/marp-slide-mcp/issues/65)（親 Issue: [#64](https://github.com/N-Y-Public/marp-slide-mcp/issues/64)）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 現在、設計から実装・テストまでの開発工程（Stage B）は1つのAIセッションで一括完走する前提となっています。しかし、全工程を単一のクラウドAIセッションで実行すると、文脈の肥大化に伴い利用枠（クォータ）を急速に消費してしまう課題があります。上流の重要設計はクラウドAIに任せつつ、下流の詳細設計・実装・テストをコンテキスト枠に制約のあるローカルAIへ安全に分担できるよう、工程単位で別セッションへ引き継ぐ仕組みが求められています。

### 作業内容
- 開発プロセスのルールおよび作業手順を改定し、計画策定（Stage A）および設計・実装・テスト・追跡性確認（Stage B）の各工程を、それぞれ独立したAIエージェントセッションで分割実行できる仕様へ変更します。
- 各工程の完了時に次工程へ必要な情報（前工程の完了証跡、次工程で読むべき対象範囲の限定、完了条件、遵守事項）を過不足なく渡すための専用「成果報告・作業依頼書」テンプレート（全7種類、最終独立レビューで差し戻しが発生した場合の修正依頼用を含む）を新設し、運用・検証ルールを整備します。

### 未対応時の影響・実害
- 工程ごとに別のAIエージェントやローカルAIへ作業を切り替えるための標準的な引き継ぎ書式が存在しないため、引き継ぎ漏れによる品質低下や、不要なファイル読み込みによる処理破綻が継続し、クラウドAIの利用枠消費を抑える分業運用へ移行できません。

### 実施による効果
- どの工程をどのAIエージェントが担当しても、標準化された「成果報告・作業依頼書」を通じて正確な入力範囲と完了条件を引き継げるようになります。これにより、上流は高性能なクラウドAI、下流や独立レビューはローカルAIといった適材適所の分業体制に向けた基盤が整います。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** AIエージェント（クラウドLLM・ローカルLLM）と協同して本リポジトリの開発・メンテナンスを行うメンテナー（`ROLE-MAINTAINER`）および各工程担当AIエージェント（`ROLE-PM` / `ROLE-ARCH` / `ROLE-DEV` / `ROLE-QA`）
- **〜したい (I want to):** Stage A（`A-Plan`）および Stage B の各工程（`B1-Req`〜`B6-RTM`・最終独立レビュー）を工程ごとに独立したエージェントセッションで実行できる仕様へ改定し、工程間の引き継ぎを標準化する「成果報告・作業依頼書」テンプレート群と運用・検証ルールを整備したい
- **なぜなら (So that):** 単一セッション一括完走によるコンテキスト肥大化・クラウドAIクォータ消費を防ぎ、コンテキスト長制約のあるローカルLLM（例：64K枠の27Bモデル）に対しても過不足ない局所化情報で安全に下流工程や独立レビューを委譲できるようにするため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **工程別独立エージェント実行仕様へのガバナンス改定**:
   - `.agents/rules/ipa-process-gate.md`（24,000バイト以下を維持）、`AGENTS.md` / `GEMINI.md`（完全一致を維持）、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、および関連工程スキル（`ipa-requirements-analyst`, `ipa-system-architect`, `ipa-detail-designer`, `ipa-qa-engineer`, `ipa-traceability-validator` 各 `SKILL.md`）を改定し、Stage A（`A-Plan` / PBI独立レビュー）および Stage B（`B1-Req`〜`B6-RTM` / 最終独立レビュー）を単一セッション一括完走ではなく工程別独立セッションで引き継ぎ実行できるプロトコルを明文化する。
2. **各工程間「成果報告・作業依頼書（ハンドオフ文書）」テンプレート（全7種）の新設**:
   - `docs/templates/` 配下に以下の7種類の専用テンプレートを新規作成する：
     1. `A-Plan` 完了報告・独立レビュー / `B1-Req` 作業依頼書（`tpl_87_handoff_a_plan_to_b1.md`）
     2. `B1-Req` 完了報告・`B2-Arch` 作業依頼書（`tpl_88_handoff_b1_to_b2.md`：要件定義書＋総合テスト仕様書の差分と設計方針引き継ぎ）
     3. `B2-Arch` 完了報告・`B3-Detail` 作業依頼書（`tpl_89_handoff_b2_to_b3.md`：基本設計書＋結合テスト仕様書の差分と対象モジュール・API境界引き継ぎ）
     4. `B3-Detail` 完了報告・`B4-Impl` 作業依頼書（`tpl_90_handoff_b3_to_b4.md`：詳細設計書＋単体テスト仕様書の差分と実装対象ファイル引き継ぎ）
     5. `B4-Impl` 完了報告・`B5-Test` 作業依頼書（`tpl_91_handoff_b4_to_b5.md`：実装差分・ビルド結果とテスト実装・自己デバッグ反復条件の引き継ぎ）
     6. `B5-Test` 完了報告・`B6-RTM` / 最終独立レビュー作業依頼書（`tpl_92_handoff_b5_to_b6.md`：テスト成績・エスカレーション有無とRTM検証・最終審査対象差分の引き継ぎ）
     7. `B6-RTM` / 最終独立レビュー完了報告・差し戻し修正作業依頼書（`tpl_93_handoff_b6_review_report.md`：最終独立レビュー結果、および `REJECT` 時に修正担当の後続工程へ渡す差し戻し内容・対象ファイル・是正条件の引き継ぎ）
   - 各テンプレートには共通必須要素として「前工程の完了証跡（コミットハッシュ/メッセージ・更新ファイル・関連ID）」「次工程の入力ファイル一覧（ローカルLLMでも64Kコンテキスト枠内で読める局所化対象と読むべき範囲）」「次工程の完了条件（Exit Criteria）」「制約事項（PII・ホスト絶対パス禁止、Docker実行原則、コーディング規約・記述規約等）」を構造化して含める。
3. **成果報告・作業依頼書の運用・検証ルール整備**:
   - ハンドオフ文書の配置・ライフサイクル（`docs/reports/handoff/PBI-xxx/` 配下への配置・命名規則、および `.gitignore` 対象としてリポジトリ非汚染とする運用ルール）を `ipa-process-gate.md` / `ipa-pbi-orchestrator/SKILL.md` 等に明記し、`.gitignore` を更新する。
   - 7種類のテンプレートの存在・必須セクション構造・Frontmatter統一・ガバナンス文書同期・`ipa-process-gate.md` サイズ上限（24,000バイト以下）を検証する自動テストを追加し、既存テスト・ビルド・RTM検査の合格を確認する。

### 2.2 やらないこと (Out of Scope)
- 親 Issue #64 で挙げられている「工程ごとに使用するAIエージェント/モデルを選択可能にする設定・UI機能」の実装（別Issueで対応）。
- 親 Issue #64 で挙げられている「実際のローカルLLM（Hermes Agent等）連携ワークフロー・`autonomous_daemon.py` の工程分割オーケストレーション実行エンジンの実装」（別Issueで対応）。
- 過去に完了済み（`docs/backlog/done/`）の PBI や履歴コミットメッセージの書き換え。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docs/templates/` 配下に全7種類の成果報告・作業依頼書テンプレート（`tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md`）が配置されている, When 各テンプレートの構造を検査する, Then すべてのテンプレートに「前工程の完了証跡（コミット・更新ファイル・関連ID）」「次工程の入力ファイル一覧（局所化対象）」「完了条件（Exit Criteria）」「制約事項（PII・ホスト絶対パス禁止、Docker実行原則）」が含まれ、ホスト絶対パスやPIIが含まれていないこと。
- [x] **AC-2:** Given `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`, および `.agents/skills/ipa-*/SKILL.md` が更新されている, When 各文書を検査する, Then Stage A・Stage B 各工程の独立エージェント実行仕様、成果報告・作業依頼書による引き継ぎプロトコル、および最終独立レビュー `REJECT` 時の修正工程への引き継ぎ手順が矛盾なく記載され、`AGENTS.md` と `GEMINI.md` が完全一致し、`ipa-process-gate.md` が 24,000 バイト以下であること。
- [x] **AC-3:** Given 成果報告・作業依頼書の配置・ライフサイクル・必須項目に関する運用ルールおよび `.gitignore` 設定が定義されている, When 設計書・ガバナンス文書・`.gitignore` を確認する, Then `docs/reports/handoff/PBI-xxx/` への配置規則および `.gitignore` によるリポジトリ非汚染（コミット対象外）が明確に規定・設定されていること。
- [x] **AC-4:** Given 本機能（テンプレート構造・必須セクション・ガバナンス文書整合）を検証するテストコードが追加されている, When Docker コンテナ内で `unittest`、ガバナンス整合テスト、`npm run build`、および `verify_rtm.py` を実行する, Then 全テスト・ビルド・RTM検証が終了コード `0`（違反 0 件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-009`（業界標準GitHub運用・エージェント支援機能）または新規要件、`MOD-SKL-001`（GitHub運用支援スキル体系）。
- **DB/外部IF変更の有無:** なし（MCPツール入出力・HTTP API・CLI引数の外部IF変更はなく、開発プロセス定義・スキル文書・テンプレート・検証テストの追加・更新のみ）。
- **確定方針（人間承認済み）:**
  - `HC-54-01`（配置・ライフサイクル）: ハンドオフ文書は `docs/reports/handoff/PBI-xxx/` に配置し、`.gitignore` 対象として Git リポジトリ非汚染（コミット対象外）とする。
  - `HC-54-02`（テンプレート命名規則）: 既存運用テンプレート群（`tpl_94`〜`tpl_98`）の直前連番（`tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md`）とする。
  - `SHOULD-1` / `SHOULD-2`: Frontmatter 書式統一および `ipa-process-gate.md` の 24,000 バイト以下維持を今回対応する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009` (`REQ-FNC-009-AC11`)
- **追加・更新した設計書/モジュールID:** `MOD-SKL-001` (`PRG-SKL-001`, `DAT-FIL-012`, `ADR-012`)
- **追加・更新したテストID:** `TEST-UT-031`（`[B3-Detail]` 同時追記）、`TEST-IT-027`（`[B2-Arch]` 同時追記）、`TEST-ST-039`（`[B1-Req]` 同時追記）
