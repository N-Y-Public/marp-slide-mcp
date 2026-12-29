---
template_id: "TPL-GOV-089"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "B2-Arch"
to_stage: "B3-Detail"
author_role: "ROLE-ARCH"
target_role: "ROLE-DEV"
status: "{{STATUS}}" # ready | escalated
created_at_jst: "{{CREATED_AT_JST}}"
---

# B2-Arch 完了報告 / B3-Detail 作業依頼書 ({{PBI_ID}})

> 本書は、工程別独立エージェント実行時の標準引き継ぎ書（保存先: `docs/reports/handoff/{{PBI_ID}}/03_b2_to_b3.md`、`.gitignore` 対象）である。コンテキスト制約のあるローカルLLM（例: 64K枠）でも迷わず詳細設計できるよう、対象モジュールと境界を明確に局所化して引き継ぐ。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`, `status: designing`)
- **確定コミット:** `{{COMMIT_HASH}}` (`[B2-Arch]...`)
- **更新ファイル（または `N/A` 理由）:**
  - {{B2_CHANGED_FILES_OR_NA}}
- **関連 ID:**
  - 要件 ID: `{{RELATED_REQ_IDS}}`
  - 機能 / ADR / 外部IF ID: `{{RELATED_ARCH_IDS}}`
  - 結合テスト ID: `{{ADDED_TEST_IT_IDS}}`
- **対象モジュールおよび API 境界サマリー:**
  - 対象モジュール候補: `{{TARGET_MOD_IDS}}`
  - 外部・内部境界のポイント: {{API_BOUNDARY_SUMMARY}}

## 2. 次工程の入力ファイル一覧（局所化対象）

> 設計図書全体を読み込まず、下記で指定された該当章・行範囲のみを参照して詳細設計を実施すること。
- **必須入力:**
  - `docs/backlog/in_progress/{{PBI_FILE}}`
  - `docs/02_basic_design/02_functional_specification.md`（対象 `FNC-*` 節 `L{{FNC_LINE_RANGE}}`）
  - `docs/03_detail_design/01_software_structure_design.md`（対象 `MOD-*` 節 `L{{MOD_LINE_RANGE}}`）
  - `docs/03_detail_design/03_program_specification.md`（対象 `PRG-*` / `FN-*` 節 `L{{PRG_LINE_RANGE}}`）
  - `docs/03_detail_design/05_file_format_specification.md` / `06_data_structure_specification.md` / `07_screen_specification.md`（変更対象の章 `L{{DAT_SCR_LINE_RANGE}}` のみ）
  - `docs/04_test/01_test_specification.md`（`2.1 単体テスト` 末尾 `L{{TEST_UT_LINE_RANGE}}`）
- **参考（必要時のみ）:**
  - `.agents/skills/ipa-detail-designer/SKILL.md`
  - `docs/00_project_charter/04_id_numbering_rules.md`（ID採番規則）

## 3. 実施依頼内容・完了条件（Exit Criteria）

- **依頼作業（`B3-Detail`）:**
  1. 対象モジュール（`MOD-*`）、プログラム（`PRG-*`）、内部関数（`FN-*` / `INT-*`）、データ構造/ファイル形式/画面仕様の変更点を詳細設計書へ差分追記する。
  2. 既存データ構造を変更する場合は参照箇所の影響調査を実施し、正常系・境界値・準正常系・異常系受け皿を明記する。
  3. **V字モデル同時編集**: 同一フェーズ内で `docs/04_test/01_test_specification.md` の `2.1 単体テスト`（`TEST-UT-*`）を差分追記する（双方変更不要時のみ `chore: N/A` 空コミット）。
  4. PBI の Frontmatter（`related_mod_ids`, `related_test_ids`）およびセクション 5 を更新し、`[B3-Detail]` コミットを 1 件作成する。
- **完了条件（Exit Criteria）:**
  - [ ] 詳細設計書の対象ファイルが更新され、単体テスト仕様（`TEST-UT-*`）が同時追記されていること
  - [ ] PBI に `related_mod_ids` と `TEST-UT-*` が記録されていること（実装前設計差分ゲート充足）
  - [ ] `[B3-Detail]` コミットを 1 件作成し、次工程用ハンドオフ文書（`04_b3_to_b4.md`）を出力したこと

## 4. 制約事項・引き継ぎ注意事項

- **実装着手禁止:** `B3-Detail` ではソースコード（`src/`, `scripts/`, `gui/`, `themes/` 等）を編集しないこと。
- **PII・ホスト絶対パス禁止（Q-09）:** 個人実名・ホスト固有絶対パス・秘密鍵・ハングル文字を含めないこと。
- **ID 一意性・記述規約（`DOC-GOV-003` / `DOC-GOV-004`）:** 既存最大連番 + 1 で採番し、見出し番号の欠番・重複・階層飛ばしを行わないこと。
