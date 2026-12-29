---
template_id: "TPL-GOV-093"
doc_type: "handoff_report"
pbi_id: "{{PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
from_stage: "Stage-B-Review"
to_stage: "{{NEXT_OR_REWORK_STAGE}}" # DONE | B4-Impl | B5-Test | B6-RTM | HUMAN-DECISION
author_role: "ROLE-QA"
target_role: "{{TARGET_ROLE}}" # ROLE-MAINTAINER | ROLE-DEV | ROLE-QA
status: "{{REVIEW_DECISION}}" # PASS | REJECT | ESCALATE
review_attempt: "{{REVIEW_ATTEMPT}}" # 1 | 2
created_at_jst: "{{CREATED_AT_JST}}"
---

# B6-RTM・最終独立レビュー完了報告 / 差し戻し修正作業依頼書 ({{PBI_ID}})

> 本書は、Stage B 最終独立レビューの完了報告書、および `REJECT` 時に修正作業に入る後続工程へ渡す差し戻し作業依頼書（保存先: `docs/reports/handoff/{{PBI_ID}}/07_b6_review_report.md`、`.gitignore` 対象）である。

## 1. 前工程の完了証跡

- **対象 Issue / PBI:** `#{{TARGET_ISSUE}}` / `{{PBI_ID}}` (`type: {{PBI_TYPE}}`)
- **審査対象コミット (`[B6-RTM]`):** `{{B6_RTM_COMMIT_HASH}}`
- **DoD 実測値（再確認）:**
  - `npm run build`: 終了コード `{{BUILD_EXIT_CODE}}`
  - 自動テスト (`unittest` 等): 終了コード `{{TEST_EXIT_CODE}}`（`{{PASSED_COUNT}}`/`{{PLANNED_COUNT}}` 件合格）
  - `verify_rtm.py`: 終了コード `{{RTM_EXIT_CODE}}`（断絶 `{{RTM_GAPS_COUNT}}` 件）
- **Stage B 最終独立レビュー総合判定（`tpl_94` 7観点・4区分）:**
  - **総合判定:** `{{REVIEW_DECISION}}`（審査回次: `{{REVIEW_ATTEMPT}}` / 上限 `2`）
  - **指摘件数:** `MUST`: `{{MUST_COUNT}}`件 / `HUMAN-CHECK`: `{{HUMAN_CHECK_COUNT}}`件 / `SHOULD`: `{{SHOULD_COUNT}}`件 / `NITS`: `{{NITS_COUNT}}`件
  - **7観点確認根拠サマリー:**
    - {{SEVEN_PERSPECTIVE_EVIDENCE_SUMMARY}}

## 2. 次工程の入力ファイル一覧（局所化対象）

> `PASS` 時は完了確定対象、`REJECT` 時は修正担当エージェントが参照すべき箇所のみを局所化して記載する。
- **対象 PBI:** `docs/backlog/{{PBI_DIR}}/{{PBI_FILE}}`
- **修正・確認対象ファイルと該当範囲（`REJECT` 時は必須列挙）:**
  - {{TARGET_REWORK_FILES_AND_LINES}}
- **参照すべきテスト・設計箇所:**
  - {{RELATED_DESIGN_AND_TEST_REFS}}

## 3. 実施依頼内容・完了条件（Exit Criteria）

### 3.1 判定が `PASS` の場合（完了確定手順）

- [ ] `{{PBI_ID}}` の `status` を `"done"` に更新し、`docs/backlog/in_progress/` から `docs/backlog/done/` へ移動する。
- [ ] `SHOULD` 指摘がある場合は「今回対応済み」または「新規 PBI/Issue 切り出し済み（ID記載）」を記録し、放置 `0` 件とする。
- [ ] 完了確定コミット（`[B6-RTM]docs: ...`）および `verify_rtm.py` Exit Code `0` を確認後、`git checkout --detach` を実行する。

### 3.2 判定が `REJECT`（`MUST` ≥1件）の場合（後続修正工程への差し戻し作業依頼）

- **差し戻し先工程:** `{{REWORK_TARGET_STAGE}}`（例: `B4-Impl` / `B5-Test` / `B6-RTM`）
- **是正必須事項（`MUST` 指摘一覧・全件解消必須）:**
  - `{{MUST_ITEMS_DETAIL}}`（`id`, `target` ファイル・箇所, `reason`, `fix_required`）
- **修正完了条件（再審査への Exit Criteria）:**
  - [ ] 上記すべての `MUST` 指摘を是正し、関連設計書・コード・テスト仕様・成績書・RTM の整合を更新すること
  - [ ] `git commit --amend` を使用せず、追加の是正コミット（`[B4-Impl]`/`[B5-Test]`/`[B6-RTM]`）を作成すること
  - [ ] Docker コンテナ内で `npm run build`、`unittest`、`verify_rtm.py` を再実行し、すべて終了コード `0` を確認すること
  - [ ] 再審査用ハンドオフ文書を更新し、独立セッションへ再レビュー（残回数を確認）を依頼すること

### 3.3 判定が `ESCALATE`（`HUMAN-CHECK` ≥1件）の場合

- **人間確認事項（4点セット: ①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響）:**
  - {{HUMAN_CHECK_FOUR_POINTS}}
- **対応方針:** 手動時は完了報告に明示して人間の判断を仰ぐ（`done/` 移動保留）。24H365D 時は `STAGE_B_REVIEW_ESCALATED` として日報セクション 2 へ計上する。

## 4. 制約事項・引き継ぎ注意事項

- **再審査上限の遵守:** Stage B 最終独立レビューの差し戻し再審査上限は `2` 回（`max_stage_b_review_retry = 2`）とする。上限超過時は未解決 `MUST` 一覧を明示して人間へ引き渡す（24H365D 時は `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離）。
- **履歴改変禁止:** 差し戻し修正時に `git commit --amend` や `push --force` を行わないこと。
- **PII・ホスト絶対パス禁止（Q-09）:** 報告書および修正差分に個人実名・ホスト固有絶対パス・秘密鍵・ハングル文字を含めないこと。
