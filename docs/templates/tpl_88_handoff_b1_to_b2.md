---
template_id: "TPL-GOV-088"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "B1-Req"
to_stage: "B2-Arch"
author_role: "ROLE-ARCH"
target_role: "ROLE-ARCH"
status: "{{STATUS}}" # ready | escalated
created_at_jst: "{{CREATED_AT_JST}}"
---

# B1-Req 完了報告 / B2-Arch 作業依頼書 ({{PBI_ID}})

> 本書は、工程別独立エージェント実行時の標準引き継ぎ書（保存先: `docs/reports/handoff/{{PBI_ID}}/02_b1_to_b2.md`、`.gitignore` 対象）である。次工程担当エージェントは本書に記載された入力ファイルと設計方針を起点として方式設計を実施すること。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`, `status: designing`)
- **確定コミット:** `{{COMMIT_HASH}}` (`[B1-Req]...`)
- **更新ファイル:**
  - `docs/backlog/in_progress/{{PBI_FILE}}`
  - `docs/01_requirements/01_requirements_specification.md`（差分概要: `{{REQ_DIFF_SUMMARY}}`）
  - `docs/04_test/01_test_specification.md`（総合テスト仕様追記: `{{ADDED_TEST_ST_IDS}}`）
- **確定・関連要件 ID / 総合テスト ID:**
  - 要件 ID: `{{RELATED_REQ_IDS}}`
  - 総合テスト ID: `{{ADDED_TEST_ST_IDS}}`
- **設計方針・外部I/F変更の見込み:**
  - {{ARCH_DIRECTION_NOTES}}

## 2. 次工程の入力ファイル一覧（局所化対象）

- **必須入力:**
  - `docs/backlog/in_progress/{{PBI_FILE}}`
  - `docs/01_requirements/01_requirements_specification.md`（今回追加・更新した `REQ-*` 箇所 `L{{REQ_LINE_RANGE}}` のみ）
  - `docs/02_basic_design/01_system_architecture.md`（末尾 ADR 付近 `L{{ARCH_LINE_RANGE}}`、構成変更時）
  - `docs/02_basic_design/02_functional_specification.md`（対象 `FNC-*` 箇所 `L{{FNC_LINE_RANGE}}`）
  - `docs/02_basic_design/03_external_interface_specification.md`（外部I/F変更時のみ `L{{EXT_LINE_RANGE}}`）
  - `docs/04_test/01_test_specification.md`（`2.2 結合テスト` 末尾 `L{{TEST_IT_LINE_RANGE}}`）
- **参考（必要時のみ）:**
  - `.agents/skills/ipa-system-architect/SKILL.md`
  - `.agents/skills/ipa-qa-engineer/SKILL.md`

## 3. 実施依頼内容・完了条件（Exit Criteria）

- **依頼作業（`B2-Arch`）:**
  1. 対象 `REQ-*` に基づき、システム構成（ADR）・機能の振る舞い（`FNC-*`）・外部I/F（`EXT-*`）・エラーコード空間閉鎖（末尾の未定義エラー受け皿含む）を方式設計書へ差分追記する。
  2. **V字モデル同時編集**: 同一フェーズ内で `docs/04_test/01_test_specification.md` の `2.2 結合テスト`（`TEST-IT-*`）を差分追記する。
  3. **`N/A` 例外条件**: `bugfix` 等で方式設計書と結合テスト仕様書の**双方**に変更が不要な場合のみ、`[B2-Arch]chore: N/A {変更がない理由の説明}` の `--allow-empty` コミットを作成する。回帰テスト仕様追記等いずれかに変更がある場合は通常コミットとする。
  4. PBI の `related_test_ids` およびセクション 5 を更新し、`[B2-Arch]` コミットを 1 件作成する。
- **完了条件（Exit Criteria）:**
  - [ ] 方式設計書（該当部）および結合テスト仕様（`TEST-IT-*`）が整合更新されていること（または `N/A` 条件を満たす空コミット済み）
  - [ ] 新規ライブラリ・新設計パターン導入がある場合は ADR 審査（既存手段での実現不能性等）が記載されていること
  - [ ] `[B2-Arch]` コミットを 1 件作成し、次工程用ハンドオフ文書（`03_b2_to_b3.md`）を出力したこと

## 4. 制約事項・引き継ぎ注意事項

- **PII・ホスト絶対パス禁止（Q-09）:** 個人実名・ホスト固有絶対パス・秘密鍵・ハングル文字を一切含めないこと。
- **Docker 実行原則:** コマンド実行はすべて `docker compose run --rm app <command>` 経由とする。
- **エラー空間の閉鎖（Q-06）:** 外部I/Fを追加・変更する場合は、準正常系エラーコード全列挙と最終行の未定義エラー受け皿（`ERR-SYS-*`）を必ず記載すること。
