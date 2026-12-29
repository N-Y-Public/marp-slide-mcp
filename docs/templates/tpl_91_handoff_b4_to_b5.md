---
template_id: "TPL-GOV-091"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "B4-Impl"
to_stage: "B5-Test"
author_role: "ROLE-DEV"
target_role: "ROLE-QA"
status: "{{STATUS}}" # ready | escalated
created_at_jst: "{{CREATED_AT_JST}}"
---

# B4-Impl 完了報告 / B5-Test 作業依頼書 ({{PBI_ID}})

> 本書は、工程別独立エージェント実行時の標準引き継ぎ書（保存先: `docs/reports/handoff/{{PBI_ID}}/05_b4_to_b5.md`、`.gitignore` 対象）である。ローカルLLMが Docker 隔離環境でテスト実装および自己デバッグ反復を安全に完遂できるよう、ビルド結果・テスト対象・エスカレーション条件を明記する。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`, `status: implementing`)
- **確定コミット:** `{{COMMIT_HASH}}` (`[B4-Impl]...`)
- **変更・追加実装ファイル一覧:**
  - {{IMPL_CHANGED_FILES}}
- **ビルド検証実測結果:**
  - 実行コマンド: `docker compose run --rm app npm run build`
  - 終了コード / エラー件数: `{{BUILD_EXIT_CODE}}` / `{{BUILD_ERROR_COUNT}}`件
- **関連 ID:**
  - 要件 ID: `{{RELATED_REQ_IDS}}`
  - モジュール ID: `{{RELATED_MOD_IDS}}`
  - 検証対象テスト ID: `{{RELATED_TEST_IDS}}`

## 2. 次工程の入力ファイル一覧（局所化対象）

- **必須入力:**
  - `docs/backlog/in_progress/{{PBI_FILE}}`（AC-1..N の確認）
  - `docs/04_test/01_test_specification.md`（`{{RELATED_TEST_IDS}}` 該当行のみ）
  - `docs/04_test/02_test_report.md`（先頭サマリー表・末尾結果表 `L{{REPORT_LINE_RANGE}}` のみ）
  - `docs/00_project_charter/02_coding_standards.md`（`@test` タグ・全行直上コメント規則）
- **実装・テスト対象ファイル:**
  - 実装差分対象: `{{IMPL_CHANGED_FILES}}`
  - テスト実装・更新対象: `{{TARGET_TEST_FILES}}`

## 3. 実施依頼内容・完了条件（Exit Criteria）

- **依頼作業（`B5-Test`）:**
  1. `{{PBI_ID}}` の `status` を `"testing"` へ更新する。
  2. `docs/04_test/01_test_specification.md` の該当 `TEST-*` に基づくテストコードを実装・更新し、テスト単位直上に `@test <TEST-ID>`（および `@spec`）と全行直上平易コメントを付与する。
  3. Docker コンテナ内で単体・結合・総合テストおよび `npm run build` を実行し、全件合格を確認する。
  4. **自己デバッグ反復とエスカレーション条件:**
     - テスト失敗時は Docker コンテナ内で原因調査・修正・再テストを反復する（最大自己反復目安: `{{MAX_SELF_DEBUG_RETRIES}}` 回、推奨 `3` 回）。
     - 同一原因で 2〜3 回連続で解決できない場合、または詳細設計仕様との矛盾・環境要因を検知した場合は、無理に仕様変更せず状態 `status: "escalated"` として上位モデルまたはメンテナーへエスカレーションする。
  5. `docs/04_test/02_test_report.md` の数値サマリー・改版履歴・結果表（`TRS-*`）を実測値で更新し、PBI の全 AC チェックボックスを `[x]` に更新して `[B5-Test]` コミットを作成する。
- **完了条件（Exit Criteria）:**
  - [ ] すべての対象 `TEST-*` に対応するテストが Docker コンテナ内で合格していること
  - [ ] `docs/04_test/02_test_report.md` に数値サマリー（総テストケース数/合格件数/不合格件数/トレーサビリティ断絶件数）が記録されていること
  - [ ] PBI の `status` が `"testing"`、全 AC が `[x]` であること（この時点では `in_progress/` 維持）
  - [ ] `[B5-Test]` コミットを 1 件作成し、次工程用ハンドオフ文書（`06_b5_to_b6.md`）を出力したこと

## 4. 制約事項・引き継ぎ注意事項

- **Docker 実行原則:** `unittest` / `npm run build` / スクリプトテストはすべて `docker compose run --rm app ...` で実行すること。
- **テスト緩和・虚偽報告禁止:** 失敗テストのスキップ・アサーション緩和・未実行箇所の合格記載を厳禁とする。
- **PII・ホスト絶対パス禁止（Q-09）:** テストコードおよび成績書にホスト絶対パスや個人実名を残さないこと。
