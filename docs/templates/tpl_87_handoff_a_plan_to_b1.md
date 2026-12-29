---
template_id: "TPL-GOV-087"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "A-Plan"
to_stage: "B1-Req"
author_role: "ROLE-PM"
target_role: "ROLE-ARCH"
status: "{{STATUS}}" # ready | review_required
created_at_jst: "{{CREATED_AT_JST}}"
---

# A-Plan 完了報告・独立レビュー / B1-Req 作業依頼書 ({{PBI_ID}})

> 本書は、工程別独立エージェント実行時の標準引き継ぎ書（保存先: `docs/reports/handoff/{{PBI_ID}}/01_a_plan_to_b1.md`、`.gitignore` 対象）である。次工程担当エージェントは本書に記載された入力ファイルと制約事項のみを起点として作業を開始すること。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)
- **確定コミット:** `{{COMMIT_HASH}}` (`[A-Plan]docs: ...`)
- **更新・作成ファイル:**
  - `{{PBI_REL_PATH}}`
- **Stage A→B 独立レビュー結果:**
  - `review-gate` 判定: `{{REVIEW_GATE_DECISION}}`
  - 独立セッション審査判定 (`tpl_94` 6観点・`ROLE-ARCH`): `{{INDEPENDENT_REVIEW_DECISION}}`（`MUST`: `{{MUST_COUNT}}`件、`HUMAN-CHECK`: `{{HUMAN_CHECK_COUNT}}`件、`SHOULD`: `{{SHOULD_COUNT}}`件）
  - **人間承認・確定方針（`HUMAN-CHECK` 解決結果）:**
    - {{APPROVED_DECISIONS}}
- **関連 ID:** `{{RELATED_REQ_IDS}}`

## 2. 次工程の入力ファイル一覧（局所化対象）

> コンテキスト長に制約のあるエージェントでも過不足なく参照できるよう、読むべきファイルと範囲を最小限に局所化して指定する。
- **必須入力:**
  - `{{PBI_REL_PATH}}`（全文：背景・スコープ・受け入れ基準 AC-1..N・確定方針）
  - `docs/01_requirements/01_requirements_specification.md`（先頭 Frontmatter・改版履歴・対象 `REQ-*` セクション `L{{REQ_LINE_RANGE}}` のみ）
  - `docs/04_test/01_test_specification.md`（先頭 Frontmatter・改版履歴・`2.3 総合テスト` 末尾付近 `L{{TEST_ST_LINE_RANGE}}` のみ）
- **参考（必要時のみ）:**
  - `.agents/skills/ipa-requirements-analyst/SKILL.md`
  - `.agents/skills/ipa-qa-engineer/SKILL.md`

## 3. 実施依頼内容・完了条件（Exit Criteria）

- **依頼作業（`B1-Req`）:**
  1. `{{PBI_ID}}` の `status` を `"designing"` へ更新し、`docs/backlog/todo/` から `docs/backlog/in_progress/` へ移動する。
  2. PBI種別（`{{PBI_TYPE}}`）に従い、`docs/01_requirements/01_requirements_specification.md` に新規または更新 `REQ-*`（および GWT 形式 AC）を差分追記する。
  3. **V字モデル同時編集**: 同一フェーズ内で `docs/04_test/01_test_specification.md` の `2.3 総合テスト`（`TEST-ST-*`）を差分追記する（設計・総合テスト仕様とも変更不要時のみ `[B1-Req]chore: N/A {理由}` 空コミット）。
  4. PBI の Frontmatter（`related_req_ids`, `related_test_ids`）およびセクション 5 を更新し、`[B1-Req]` コミットを 1 件作成する。
- **完了条件（Exit Criteria）:**
  - [ ] PBI が `docs/backlog/in_progress/` へ移動され、`status: "designing"` であること
  - [ ] 要件定義書と総合テスト仕様（`TEST-ST-*`）の整合が取れ、PBI に ID が記録されていること
  - [ ] `[B1-Req]` コミットを 1 件作成し、次工程用ハンドオフ文書（`02_b1_to_b2.md`）を出力したこと

## 4. 制約事項・引き継ぎ注意事項

- **PII・ホスト絶対パス禁止（Q-09）:** 個人実名・ホストOS固有の絶対パス・秘密鍵・ハングル文字を一切含めないこと。すべて相対パスまたはロールIDで記述すること。
- **Docker 実行原則:** コマンド検証が必要な場合はホスト直実行せず `docker compose run --rm app <command>` を使用すること。
- **記述規約・越境禁止:** `DOC-GOV-003` / `DOC-GOV-004` を遵守し、方式設計・詳細設計・実装コードの先行編集を行わないこと。未確定事項が生じた場合は勝手に仕様を捏造せず `【仮定: ASM-NNN】` として明示すること。
