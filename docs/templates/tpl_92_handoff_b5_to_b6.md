---
template_id: "TPL-GOV-092"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "B5-Test"
to_stage: "B6-RTM"
author_role: "ROLE-QA"
target_role: "ROLE-QA"
status: "{{STATUS}}" # ready | escalated
created_at_jst: "{{CREATED_AT_JST}}"
---

# B5-Test 完了報告 / B6-RTM・最終独立レビュー作業依頼書 ({{PBI_ID}})

> 本書は、工程別独立エージェント実行時の標準引き継ぎ書（保存先: `docs/reports/handoff/{{PBI_ID}}/06_b5_to_b6.md`、`.gitignore` 対象）である。`B6-RTM` 担当および Stage B 最終独立レビュー担当（別セッション・既定 `ROLE-QA`）が過剰な探索なしに全体検証できるよう、テスト実測値・エスカレーション有無・変更ファイル一覧を引き継ぐ。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`, `status: testing`, `docs/backlog/in_progress/{{PBI_FILE}}`)
- **確定コミット:** `{{COMMIT_HASH}}` (`[B5-Test]...`)
- **テスト実行実測サマリー:**
  - 実行コマンド: `{{TEST_COMMANDS}}`
  - 結果: 総テストケース数 `{{PLANNED_COUNT}}` 件 / 合格 `{{PASSED_COUNT}}` 件 / 不合格 `{{FAILED_COUNT}}` 件 / トレーサビリティ断絶 `{{RTM_GAPS_COUNT}}` 件（終了コード `{{TEST_EXIT_CODE}}`）
  - 追加・更新した `TRS-*` ID: `{{ADDED_TRS_IDS}}`
- **自己デバッグ中のエスカレーション有無:**
  - 有無: `{{ESCALATION_OCCURRED}}`（`なし` または `あり: 詳細と解決内容`）
- **変更・新規作成ファイル全一覧（`[A-Plan]`〜`[B5-Test]` 累計）:**
  - {{ALL_CHANGED_FILES}}

## 2. 次工程の入力ファイル一覧（局所化対象）

- **必須入力（`B6-RTM` 担当）:**
  - `docs/backlog/in_progress/{{PBI_FILE}}`
  - `docs/05_traceability/01_traceability_matrix.md`（先頭改版履歴・末尾追跡行 `L{{RTM_LINE_RANGE}}` のみ）
  - `docs/04_test/02_test_report.md`（今回追加分の `TRS-*` 参照確認）
- **必須入力（Stage B 最終独立レビュー担当・別セッション）:**
  - `docs/templates/tpl_94_independent_review.md`（Stage B 最終7観点・4区分基準）
  - `git diff {{BASE_REF}}..HEAD`（実装・設計・テストの差分）
  - `docs/backlog/in_progress/{{PBI_FILE}}`
  - `docs/reports/handoff/{{PBI_ID}}/06_b5_to_b6.md`（本書）

## 3. 実施依頼内容・完了条件（Exit Criteria）

- **依頼作業 A（`B6-RTM`）:**
  1. `docs/05_traceability/01_traceability_matrix.md` へ `{{PBI_ID}}`、`REQ-*`、`MOD-*`、`TEST-*`、`TRS-*` の追跡行を追記・更新する。
  2. Docker コンテナ内で `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行し、断絶 `0` 件・終了コード `0` を確認する（**この時点では PBI を `in_progress/` の `status: testing` に維持する**）。
  3. `[B6-RTM]` コミットを作成する。
- **依頼作業 B（Stage B 最終独立レビュー・実装セッションと分離）:**
  1. 実装セッションとは別コンテキストの独立セッション（既定 `ROLE-QA`）を起動し、`tpl_94_independent_review.md` の Stage B 最終 7観点・4区分（根拠表必須）で審査する。
  2. 審査結果を `docs/templates/tpl_93_handoff_b6_review_report.md` 形式で `docs/reports/handoff/{{PBI_ID}}/07_b6_review_report.md` へ出力する。
  3. `PASS` 時のみ PBI を `docs/backlog/done/` へ移動・`status: "done"` 確定コミット・`verify_rtm.py` 再確認後に `git checkout --detach` を実行する。`REJECT`（`MUST` ≥1件）時は `07_b6_review_report.md` を後続の修正作業担当エージェントへ引き継ぐ。
- **完了条件（Exit Criteria）:**
  - [ ] `verify_rtm.py` が終了コード `0`（断絶 `0` 件）で合格し、`[B6-RTM]` コミット済みであること
  - [ ] 独立セッションによる Stage B 最終 7観点レビューが実施され、`07_b6_review_report.md` が出力されていること

## 4. 制約事項・引き継ぎ注意事項

- **先行移動禁止:** 最終独立レビュー `PASS` 前に PBI を `docs/backlog/done/` へ移動したり Worktree をデタッチしたりしないこと。
- **自己承認・一言通過禁止（`ERR-VAL-005` / `ERR-VAL-008`）:** 実装・RTM担当と同じセッションでの自己審査および確認根拠のない一言通過を禁止する。
- **PII・ホスト絶対パス禁止（Q-09）:** 全成果物・レビュー記録に個人実名やホスト固有絶対パスを含めないこと。
