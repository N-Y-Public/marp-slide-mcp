---
pbi_id: "PBI-029"
title: "生成AI運用時のコミットタイミングおよびコミットメッセージ規約の規格化"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [34]
related_req_ids: ["REQ-FNC-009", "REQ-NFR-008"] # 例: ["REQ-FNC-001", "REQ-NFR-001"]
related_mod_ids: ["MOD-SKL-001", "MOD-AUT-001"] # 例: ["MOD-SRV-001"]
related_test_ids: ["TEST-UT-013", "TEST-ST-021"] # 例: ["TEST-UT-001"]
---

# [PBI-029] 生成AI運用時のコミットタイミングおよびコミットメッセージ規約の規格化

> 関連 GitHub Issue: [#34 - docs: コミットのタイミングおよびコミットメッセージの規格化](https://github.com/N-Y-Public/marp-slide-mcp/issues/34)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 変更履歴の記録タイミングと件名書式が統一されておらず、どの工程を通過したか機械的に追跡しづらかった。

### 作業内容
- 計画および各工程完了時の記録タイミングと日本語件名規約を規格化し、変更なし工程の記録方法と自動検査を導入する。

### 未対応時の影響・実害
- 履歴から工程通過や未実施理由を確認できず、品質監査に時間がかかる。

### 実施による効果
- 全変更履歴が工程単位で揃い、監査と進捗把握の信頼性が向上する。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** リポジトリメンテナーおよび本リポジトリで保守作業を実行する生成AIエージェント
- **〜したい (I want to):** 作業用ブランチへのコミットタイミング（Stage A→Bゲート到達時、およびStage B各フェーズ完了時）とコミットメッセージ形式（`[{コミットタイミングを表す記号}]{コミットの性質を示す記号}: {コミット概要日本語}`、変更なし時は `N/A {変更がない理由の説明}`）を一意に規格化し、ガバナンス文書・スキル・検証機構へ反映したい
- **なぜなら (So that):** 生成AIによる保守作業の工程ごとの変更履歴と通過証跡（変更なしフェーズの理由を含む）をGitログ上で機械的かつ人間可読に追跡できるようにするため（Issue #34）

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 7区分コミットタイミング規約の定義（確定済み仕様: `ASM-009`）:**
  - 生成AIが作業用ブランチへコミットを実行するタイミングを、Stage AからStage Bのゲート到達時（`[A-Plan]`）およびStage Bの各フェーズ完了時（`[B1-Req]`, `[B2-Arch]`, `[B3-Detail]`, `[B4-Impl]`, `[B5-Test]`, `[B6-RTM]`）の7区分・各フェーズ1コミットに規格化する。
- **2. コミットメッセージ書式規約の定義（確定済み仕様: `ASM-010`, `ASM-011`）:**
  - コミットメッセージ1行目件名を `[{コミットタイミングを表す記号}]{コミットの性質を示す記号}: {コミット概要日本語}` とする。性質記号は `feat`, `fix`, `docs`, `refactor`, `test`, `chore` の6種別とし、`]` 直後はスペースなし・スコープ省略形式を標準とする。
  - 当該タイミングにおいてファイル変更がない場合は、性質記号を `chore` とし、`{コミット概要日本語}` に `N/A {変更がない理由の説明}` を記述した上で `git commit --allow-empty` により空コミットを作成する。
- **3. 統制ドキュメント・スキル・ガイドへの差分反映:**
  - `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`（24,000バイト上限維持）、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/github-workflows/SKILL.md`、`CONTRIBUTING.md`、`IPA_FRAMEWORK_SETUP.md`、`docs/00_project_charter/02_coding_standards.md` へ7区分コミットタイミングおよびコミットメッセージ規格を追記する。
- **4. コミットメッセージ検証機構・自動テストおよびデーモン整合（確定済み仕様: `ASM-012`, `ASM-013`）:**
  - `.githooks/commit-msg` フックを導入して規格外コミットを機械検証する（`Merge ` / `Revert ` コミットは自動通過、外部コントリビューター向け回避環境変数 `SKIP_COMMIT_MSG_CHECK=1` を用意）。また、既存 `.githooks/pre-commit` が空コミット時に正常終了することを保証する。
  - Stage A修正時は履歴改変（`--amend`）を行わず追加の `[A-Plan]docs: ...` コミットを作成し、Stage A停止時はWorktreeデタッチを行わず `[B6-RTM]` コミット後に `git checkout --detach` を実行する。24H365D自律デーモン（`scripts/autonomous_daemon.py` および `scripts/autonomous_config.json`）のワーカープロンプトへも同一規約を適用する。
- **5. IPAマスター設計図書・RTMの差分更新:**
  - 要件定義書・機能仕様書・詳細設計書・テスト仕様書・テスト成績書・要件追跡マトリクス（RTM）を差分更新し、`verify_rtm.py` 合格を確認する。

### 2.2 やらないこと (Out of Scope)
- 過去コミット履歴の改変（`git rebase`・`git commit --amend`・Force Push による既存ログ書き換え）。
- 外部コントリビューター（人間）に対する生成AI専用タイミング記号の強制（OSS 2層分離体制の維持）。
- 既存Marpスライド生成MCPツール（`src/index.ts`）・テーマCSS・PPTX変換機能の仕様変更。
- 24H365D自律デーモンのDoDコマンド定義（`npm run build`, `unittest`, `verify_rtm.py`）および `main` ブランチマージの人間承認境界の変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 統制ドキュメント（`AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/github-workflows/SKILL.md`、`CONTRIBUTING.md`、`IPA_FRAMEWORK_SETUP.md`、`docs/00_project_charter/02_coding_standards.md`）において, When 生成AIによる作業用ブランチへのコミットタイミング規定を検査したとき, Then 7区分（`[A-Plan]`, `[B1-Req]`, `[B2-Arch]`, `[B3-Detail]`, `[B4-Impl]`, `[B5-Test]`, `[B6-RTM]`）によるStage A→Bゲート到達時およびStage B各フェーズ完了時の1フェーズ1コミット規約が全対象文書で矛盾なく明文化されていること。
- [x] **AC-2:** Given 確定済み仕様（`ASM-009`・`ASM-010`・`ASM-011`）に基づくコミットメッセージ規約において, When 書式定義・許可記号一覧・変更なし時の `N/A {変更がない理由の説明}` 記法および具体例を検査したとき, Then `[{コミットタイミングを表す記号}]{コミットの性質を示す記号}: {コミット概要日本語}` の形式、7区分タイミング記号と6性質記号（`feat`, `fix`, `docs`, `refactor`, `test`, `chore`）、通常時および変更なし時（`chore: N/A ...`＋`--allow-empty` 空コミット）の具体例が一意に明文化されていること。
- [x] **AC-3:** Given `.githooks/commit-msg` および `.githooks/pre-commit` を含む機械検証機構と自動テスト（確定済み仕様: `ASM-012`）において, When 規約準拠の通常コミット・`N/A` 空コミット・除外対象（`Merge` / `Revert`）・`SKIP_COMMIT_MSG_CHECK=1` と、記号欠落・未定義記号・理由欠落の `N/A`・`chore` 以外の `N/A` コミットをそれぞれ検査したとき, Then 規約準拠例および除外対象のみが終了コード0で合格し、規格違反メッセージが非ゼロ終了コードで確実に検出されること。
- [x] **AC-4:** Given Stage A修正時の追記コミット運用（`--amend` 禁止）・`[B6-RTM]` コミット後のWorktreeデタッチ・24H365D自律デーモンワーカー（`scripts/autonomous_daemon.py` および `scripts/autonomous_config.json`）との整合仕様（確定済み仕様: `ASM-013`）において, When 関連文書・設定・スクリプト・ルールファイルを検査したとき, Then `AGENTS.md` と `GEMINI.md` の内容が完全一致し、`.agents/rules/ipa-process-gate.md` のサイズが24,000バイト以下であり、確定済み仕様が漏れなく反映されていること。
- [x] **AC-5:** Given Stage Bの設計図書差分更新・規約準拠実装・テスト追加が完了した状態において, When Dockerコンテナ内で `npm run build`、自動テスト（`python3 -m unittest discover -s tests -p "test_*.py"`）、および `verify_rtm.py` を実行したとき, Then ビルドエラー0件、追加および既存テスト全件合格、トレーサビリティ断絶0件・設計図書構文違反0件（終了コード0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-009`（業界標準GitHub運用・エージェント支援機能）、`REQ-FNC-011`（24H365D自律開発オーケストレーション）、`REQ-NFR-008`（マルチエージェント相互牽制・生成と検証の分離統制）
  - `MOD-SKL-001`（スキル・ルール体系）、`MOD-AUT-001`（24H365D自律開発統制）
  - 対象ファイル：`AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`（上限24,000バイト）、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/github-workflows/SKILL.md`、`CONTRIBUTING.md`、`IPA_FRAMEWORK_SETUP.md`、`docs/00_project_charter/02_coding_standards.md`、`.githooks/commit-msg`、`.githooks/pre-commit`、`scripts/autonomous_daemon.py`、`scripts/autonomous_config.json`、`docs/01_requirements/`〜`docs/05_traceability/`、`tests/`
- **DB/外部IF変更の有無:** なし（ガバナンス規約・開発プロセス・Gitフックおよび検証テストの拡張）
- **確定済み仮定管理一覧（すべてメンテナー承認済み）:**

| 仮定ID | 曖昧さ分類 | 未確定事項 | 確定採用事項 |
| :--- | :--- | :--- | :--- |
| `ASM-009` | 確定済み | `{コミットタイミングを表す記号}` の具体表記とStage Bフェーズの分割粒度 | 7区分構成（Stage A + Stage B 6区分）を採用確定：段階と説明を組み合わせた `[A-Plan]`（Stage A→Bゲート到達時）、`[B1-Req]`（要件定義差分）、`[B2-Arch]`（方式設計差分）、`[B3-Detail]`（詳細設計差分）、`[B4-Impl]`（実装・ビルド検証）、`[B5-Test]`（テスト作成・実行）、`[B6-RTM]`（RTM更新・完了）。併せて `ipa-pbi-orchestrator` のStep表記も同区分へ整合させる |
| `ASM-010` | 確定済み | `{コミットの性質を示す記号}` の許可値セット、括弧直後の空白有無、任意スコープ有無、および変更なし（`N/A`）時の性質記号 | 推奨案を採用確定：`feat`, `fix`, `docs`, `refactor`, `test`, `chore` の6種別を許可値とし、`]` 直後はスペースなし・スコープ省略形式を標準とする。変更なし時は `chore` を使用する（例: `[B2-Arch]chore: N/A 変更不要のため方式設計の更新なし`） |
| `ASM-011` | 確定済み | 当該タイミングでファイル差分が0件の場合（`N/A {変更がない理由の説明}`）のGitコミット実行方式 | 推奨案を採用確定：`git commit --allow-empty` により空コミットを作成し、全フェーズのゲート通過証跡をGitログ上へ明示記録する。また既存 `.githooks/pre-commit` が空コミット時に異常終了しないことをテストで保証する |
| `ASM-012` | 確定済み | コミットメッセージ規格の機械的強制範囲およびOSS外部コントリビューターへの適用範囲 | 推奨案を採用確定：`.githooks/commit-msg` フックおよび検証単体テストを導入する。`Merge ` / `Revert ` コミットは自動通過させ、外部コントリビューター（人間）向け回避手段 `SKIP_COMMIT_MSG_CHECK=1` を設ける（生成AI運用時は回避禁止） |
| `ASM-013` | 確定済み | Stage A修正時のコミット扱い、Stage A停止時のWorktreeデタッチ有無、および24H365D自律デーモンへの適用有無 | 推奨案を採用確定：Stage A修正時は `--amend` せず追加の `[A-Plan]docs: ...` コミットを作成する。Stage A停止中はデタッチせず `[B6-RTM]` コミット後に `git checkout --detach` を実行する。24H365D自律デーモン（`scripts/autonomous_daemon.py` および `scripts/autonomous_config.json`）にも同一規約を適用する |

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009`（`REQ-FNC-009-AC04`〜`AC06` 追加）、`REQ-NFR-008`
- **追加・更新した設計書/モジュールID:** `FNC-009`, `MOD-SKL-001`, `MOD-AUT-001`, `PRG-SKL-001`
- **追加・更新したテストID:** `TEST-UT-013` (`TRS-UT-013-R01`), `TEST-ST-021` (`TRS-ST-021-R01`)
