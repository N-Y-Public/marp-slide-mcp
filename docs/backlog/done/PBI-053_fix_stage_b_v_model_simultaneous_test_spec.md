---
pbi_id: "PBI-053"
title: "Stage BのV字モデル設計図書・テスト仕様書同時編集の統制是正"
type: "bugfix"
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [62]
related_req_ids: ["REQ-FNC-009", "REQ-FNC-013"]
related_mod_ids: ["MOD-SKL-001", "MOD-AUT-001"]
related_test_ids: ["TEST-UT-030", "TEST-IT-026", "TEST-ST-038"]
---

# [PBI-053] Stage BのV字モデル設計図書・テスト仕様書同時編集の統制是正

> 関連 GitHub Issue: [#62 - fix: Stage Bの工程において、設計図書とテスト仕様書を同時編集する設計になっていない](https://github.com/N-Y-Public/marp-slide-mcp/issues/62)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 本プロジェクトの開発プロセスは、アジャイルの反復の中でV字モデルの品質保証を回す設計思想を採用しています。しかし現状の定義では、Stage B の前半3工程（要件定義・方式設計・詳細設計）では設計図書のみを更新し、テスト仕様書の編集は後半のテスト工程にまとめて後置される運用になっていました。

### 作業内容
- 要件定義工程では総合テスト仕様書、方式設計工程では結合テスト仕様書、詳細設計工程では単体テスト仕様書を、それぞれの設計図書と同一のタイミングで同時編集するように開発プロセス定義・手順書・自律開発ワーカーへの指示文を統一し、整合性を検証する自動テストを追加します。

### 未対応時の影響・実害
- 設計図書の更新とテスト仕様書の作成タイミングが乖離したままとなり、設計変更とテスト内容の矛盾や、設計書に追記した仕様のテスト漏れが発生するリスクが継続します。

### 実施による効果
- V字モデルの各設計レベルと対になるテスト仕様レベルが常に同じ工程で更新されるため、設計とテストの整合性および網羅性が構造的に担保されます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 本プロジェクトの開発者および自律開発オーケストレーター運用者
- **〜したい (I want to):** Stage B の `[B1-Req]`・`[B2-Arch]`・`[B3-Detail]` の各工程において、対になるレベルのテスト仕様書（総合・結合・単体）を設計図書と同一タイミングで編集する統制へ是正したい
- **なぜなら (So that):** V字モデルの原則通りに設計とテストの記述矛盾を防ぎ、設計図書への追記・変更内容を漏れなくテスト仕様へ反映できるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- `.agents/rules/ipa-process-gate.md`（および同期先の `AGENTS.md`, `GEMINI.md`）の Stage B 工程表・コミットタイミング規約を改定し、V字モデル対応表（`[B1-Req]` = 要件定義 + 総合テスト仕様 `TEST-ST-*`、`[B2-Arch]` = 方式設計 + 結合テスト仕様 `TEST-IT-*`、`[B3-Detail]` = 詳細設計 + 単体テスト仕様 `TEST-UT-*`、`[B5-Test]` = テストコード実装・実行・テスト成績書更新および必要時のテスト仕様微調整）を明文化する（`ipa-process-gate.md` は 24,000 バイト以下を維持、`AGENTS.md` と `GEMINI.md` は完全一致）。
- 関連スキル（`.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `ipa-requirements-analyst/SKILL.md`, `ipa-system-architect/SKILL.md`, `ipa-detail-designer/SKILL.md`, `ipa-qa-engineer/SKILL.md`）および `IPA_FRAMEWORK_SETUP.md` の記述を上記 V字モデル同時編集ルールへ統一し、旧記述（「`[B5-Test]` のみで全テスト仕様書を新規作成する」前提の矛盾記述）を排除する。
- `bugfix` 種別または該当工程で設計・テスト仕様の両方に変更が不要な場合のみ `[B*-*]chore: N/A {理由}` の `--allow-empty` コミットとし、片方（例：回帰テスト仕様の追加）に変更がある場合は通常コミットで編集する境界ルールを明確化する。
- `scripts/autonomous_config.json` および `scripts/autonomous_daemon.py`（`get_default_agent_providers()`）の全4プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）の `stage_b` ワーカーコマンド指示文へ、V字モデル同時編集（`[B1-Req]`=要件+総合、`[B2-Arch]`=方式+結合、`[B3-Detail]`=詳細+単体）を反映し、JSON/Python定義を完全同期させる。
- 上記ガバナンス文書同期・4プロバイダ同期・旧記述非残存を検証する単体・結合・総合テストを追加し、既存テスト・ビルド・RTM検査の合格を確認する。

### 2.2 やらないこと (Out of Scope)
- 過去に完了済み（`docs/backlog/done/`）の PBI や履歴コミットメッセージの書き換え。
- `verify_rtm.py` による工程途中（`[B1-Req]` 時点等）での未実装コードに対する強制中断処理の追加（RTM検査は従来通り `[B6-RTM]` で全体整合を検査する）。
- Stage A（`[A-Plan]`）および Stage B 最終独立レビュー（`stage_b_review`）のゲート構造やプロバイダ追加等の仕様変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:**
  Given `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`, `IPA_FRAMEWORK_SETUP.md`, および `.agents/skills/ipa-*/SKILL.md` が配置されている, When 各文書の Stage B 工程定義を検査する, Then `[B1-Req]` で総合テスト仕様（`TEST-ST-*`）、`[B2-Arch]` で結合テスト仕様（`TEST-IT-*`）、`[B3-Detail]` で単体テスト仕様（`TEST-UT-*`）を設計図書と同時編集し、`[B5-Test]` でテスト実装・実行・成績書更新を行う旨が全文書で矛盾なく一致し、`AGENTS.md` と `GEMINI.md` が完全一致かつ `ipa-process-gate.md` が 24,000 バイト以下であること。
- [x] **AC-2:**
  Given `scripts/autonomous_config.json` と `scripts/autonomous_daemon.py` の `get_default_agent_providers()` が定義されている, When 全4プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）の `stage_b` テンプレートを検証する, Then すべての `stage_b` テンプレートに V字モデル同時編集指示（`[B1-Req]` で総合、`[B2-Arch]` で結合、`[B3-Detail]` で単体テスト仕様を同時編集）が含まれ、JSON 定義と Python 定義が完全一致していること。
- [x] **AC-3:**
  Given `bugfix` 種別または該当レベルに変更がない場合の例外規定が定義されている, When `ipa-process-gate.md` および `ipa-pbi-orchestrator/SKILL.md` を確認する, Then 設計図書・対応テスト仕様書の双方に変更が不要な場合のみ `chore: N/A {理由}` の `--allow-empty` コミットを許可し、回帰テスト仕様追記等いずれかに変更がある場合は通常コミットで編集する条件が明文化されていること。
- [x] **AC-4:**
  Given 本是正の検証用テストスイートおよび既存テストスイートが存在する, When Docker コンテナ内で `unittest`、ガバナンス同期テスト、`npm run build`、および `verify_rtm.py` を実行する, Then 全テスト・ビルド・RTM検証が終了コード `0`（違反 0 件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-009`（業界標準GitHub運用・エージェント支援機能）、`REQ-FNC-013`（24H365D自律開発デーモン基盤機能）、`MOD-SKL-001`（GitHub運用支援スキル体系）、`MOD-AUT-001`（自律開発オーケストレーター）、`FN-AUT-028`（`resolveWorkerCommandTemplates`）。
- **DB/外部IF変更の有無:** なし（MCPツール入出力・HTTP API・CLI引数の外部IF変更はなく、ワーカープロンプト文字列およびガバナンス文書・スキル定義のみ更新）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009` (`REQ-FNC-009-AC10`), `REQ-FNC-013` (`REQ-FNC-013-AC19`)
- **追加・更新した設計書/モジュールID:** `MOD-SKL-001` (`PRG-SKL-001`), `MOD-AUT-001` (`PRG-AUT-003` / `FN-AUT-028`)
- **追加・更新したテストID:** `TEST-ST-038`（`[B1-Req]` 同時追記）、`TEST-IT-026`（`[B2-Arch]` 同時追記）、`TEST-UT-030`（`[B3-Detail]` 同時追記）
