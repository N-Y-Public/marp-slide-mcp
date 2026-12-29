---
template_id: "TPL-GOV-090"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "B3-Detail"
to_stage: "B4-Impl"
author_role: "ROLE-DEV"
target_role: "ROLE-DEV"
status: "{{STATUS}}" # ready | escalated
created_at_jst: "{{CREATED_AT_JST}}"
---

# B3-Detail 完了報告 / B4-Impl 作業依頼書 ({{PBI_ID}})

> 本書は、工程別独立エージェント実行時の標準引き継ぎ書（保存先: `docs/reports/handoff/{{PBI_ID}}/04_b3_to_b4.md`、`.gitignore` 対象）である。ローカルLLMが詳細設計書から一意に実装できるよう、変更対象ファイル・関数・単体テスト期待値を明示する。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`, `status: designing`)
- **確定コミット:** `{{COMMIT_HASH}}` (`[B3-Detail]...`)
- **更新ファイル:**
  - {{B3_CHANGED_FILES}}
- **関連 ID:**
  - 要件 ID: `{{RELATED_REQ_IDS}}`
  - モジュール / プログラム / 関数 ID: `{{RELATED_MOD_AND_FN_IDS}}`
  - 単体テスト ID: `{{ADDED_TEST_UT_IDS}}`
- **詳細設計サマリー（入出力・処理論理・例外分岐）:**
  - {{DETAIL_DESIGN_SUMMARY}}

## 2. 次工程の入力ファイル一覧（局所化対象）

- **必須入力（設計正本）:**
  - `docs/backlog/in_progress/{{PBI_FILE}}`
  - `docs/03_detail_design/03_program_specification.md`（実装対象 `FN-*` / `PRG-*` 節 `L{{PRG_LINE_RANGE}}` のみ）
  - `docs/03_detail_design/05_file_format_specification.md` / `06_data_structure_specification.md`（変更箇所 `L{{DAT_LINE_RANGE}}` のみ）
  - `docs/04_test/01_test_specification.md`（`{{ADDED_TEST_UT_IDS}}` 該当行のみ）
  - `docs/00_project_charter/02_coding_standards.md`（全行直上平易コメント規則・`@spec` タグ規則）
- **実装変更対象ファイル一覧:**
  - `{{TARGET_IMPL_FILES}}`（各ファイルの変更対象関数・箇所を明記）

## 3. 実施依頼内容・完了条件（Exit Criteria）

- **依頼作業（`B4-Impl`）:**
  1. `{{PBI_ID}}` の `status` を `"implementing"` へ更新する。
  2. 詳細設計書の仕様と 100% 一致する実装を行い、変更・追加したコードの全行直上に平易な日本語コメントおよび `@spec <ID>` タグを付与する。
  3. Docker コンテナ内でビルド検証を実行し、エラーが `0` 件であることを確認する（`docker compose run --rm app npm run build`）。
  4. `[B4-Impl]` コミットを 1 件作成し、次工程用ハンドオフ文書（`05_b4_to_b5.md`）を出力する。
- **完了条件（Exit Criteria）:**
  - [ ] `PBI-xxx` の `status` が `"implementing"` であること
  - [ ] 変更した全ソースコードが「全行直上平易コメント規則」および詳細設計書と一致していること
  - [ ] `docker compose run --rm app npm run build` が終了コード `0` で成功していること
  - [ ] `[B4-Impl]` コミットを 1 件作成し、`05_b4_to_b5.md` を出力したこと

## 4. 制約事項・引き継ぎ注意事項

- **Docker 実行原則（厳守）:** ビルド・コマンド実行をホスト OS 上で直接行わず、必ず `docker compose run --rm app ...` を使用すること。
- **スコープクリープ禁止:** 詳細設計書に記載のない機能追加・API変更・勝手なリファクタリングを行わないこと。設計変更が不可欠な場合は実装を中断して上位工程へエスカレーションすること。
- **PII・ホスト絶対パス禁止（Q-09）:** ソースコード・テンプレート・コメント内に個人実名、ホスト絶対パス、秘密鍵、ハングル文字を含めないこと。
