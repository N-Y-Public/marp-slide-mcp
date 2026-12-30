---
template_id: "TPL-REV-001"
doc_type: "independent_review"
review_id: "{{REVIEW_ID}}"
target_pbi_id: "{{TARGET_PBI_ID}}"
target_issue: "{{TARGET_ISSUE}}"
review_phase: "{{REVIEW_PHASE}}" # stage_a_to_b | stage_b_final
drafter_role: "{{DRAFTER_ROLE}}"
reviewer_role: "{{REVIEWER_ROLE}}"
reviewed_at_jst: "{{REVIEWED_AT_JST}}"
---

# 独立レビュー報告書 (`{{REVIEW_ID}}`)

- **対象PBI / Issue:** `{{TARGET_PBI_ID}}` / {{TARGET_ISSUE}}
- **レビュー工程:** `{{REVIEW_PHASE}}`（`stage_a_to_b` または `stage_b_final`）
- **起票・実装ロール / 独立審査ロール:** `{{DRAFTER_ROLE}}` / `{{REVIEWER_ROLE}}`
- **総合ゲート判定:** `{{OVERALL_DECISION}}`（`PASS` / `REJECT` / `ESCALATE`）

---

## 1. 判定区分ルール（4区分厳格定義）

| 区分 | 定義・該当条件 | 禁止事項・後続アクション | ゲートへの影響 |
| :--- | :--- | :--- | :--- |
| **`MUST`**<br>（ブロッカー） | 要件・元Issue記載事項の抜け漏れ、既存仕様・実コード・既存テストとの矛盾、異常系・境界値・エラー受け皿の欠落、セキュリティ/PII/ホスト絶対パス/破壊的変更リスク、規約・ビルド・テスト・RTM違反、実装不能な曖昧さ残存 | **`SHOULD`/`NITS` への格下げ厳禁。** 指摘箇所の是正完了まで次工程へ進めない | 1件でも存在すれば無条件で **`REJECT`** |
| **`HUMAN-CHECK`**<br>（要人間確認） | 欠陥ではないがAI独断で決定すべきでない設計トレードオフ、仕様解釈、UX・運用方針、スコープ境界、仮定 `ASM-NNN` の採否 | 必ず **「①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響」** の4点セットで出力。手動時は人間確認必須、24H365D時は日報セクション2へ自動計上 | `MUST` 0件で1件以上あれば **`ESCALATE`** |
| **`SHOULD`**<br>（推奨改善・放置禁止） | 今回の受入基準（AC）は満たすが保守性・拡張性・運用リスク上改善すべき点 | **記録なき見送り・放置禁止。** 「今回対応」または「新規PBI（`docs/backlog/todo/`）/ Issue としてバックログへ切り出し」の二択を必須化 | `PASS` 可（後続アクション記録必須） |
| **`NITS`**<br>（軽微・完全任意） | 実害のない微細な表現・体裁・好みレベル | 対応不要・バックログ起票不要 | `PASS` 可 |

> [!IMPORTANT]
> **確認根拠なき「問題なし」一言通過の禁止**:
> 下表すべての観点について、実際に参照したファイルパス・行範囲・シンボル・検証結果を「確認根拠（参照ファイル・箇所）」列へ具体的に記入すること。根拠が空欄または定型句（`問題なし`, `異常なし`, `OK`, `LGTM`, `確認済み`, `-`, `N/A`）のみの審査結果は、`ERR-VAL-008` として自動 `REJECT` とする。

---

## 2. 多観点レビューチェックリスト（確認根拠＋判定）

### 2.1 Stage A→B 移行レビュー（6観点）

> `review_phase == "stage_a_to_b"` の場合は以下6観点すべての記入を必須とする。

| # | 観点 | 確認ポイント | 確認根拠（参照ファイル・箇所） | 判定 (`PASS`/`MUST`/`HUMAN-CHECK`/`SHOULD`) |
| :-: | :--- | :--- | :--- | :---: |
| **1** | **元Issue網羅性** | 元Issueの課題（Why）・仕様（What）・制約・コントリビューション要件がPBIから抜け落ちていないか | {{SA_EVIDENCE_1}} | {{SA_JUDGMENT_1}} |
| **2** | **既存コードベース実態整合性** | 存在しないファイル・関数参照、既存設計書・テスト・エラーコード体系との矛盾がないか | {{SA_EVIDENCE_2}} | {{SA_JUDGMENT_2}} |
| **3** | **境界値・異常系定義** | 数値上限/下限、エラー時挙動、未定義エラー受け皿、フォールバック・リトライ条件が明文化されているか | {{SA_EVIDENCE_3}} | {{SA_JUDGMENT_3}} |
| **4** | **セキュリティ・規約適合** | Q-09（PII・ホスト絶対パス・パストラバーサル・シェル展開）、ブランチ規約、文書サイズ上限、`AGENTS.md`/`GEMINI.md` 同期を守っているか | {{SA_EVIDENCE_4}} | {{SA_JUDGMENT_4}} |
| **5** | **曖昧さ4分類排除と `HUMAN-CHECK` 妥当性** | 【未定義】【多義】【暗黙】【矛盾】および禁止曖昧語がなく、人間判断事項が `HUMAN-CHECK` へ切り出されているか | {{SA_EVIDENCE_5}} | {{SA_JUDGMENT_5}} |
| **6** | **ACの機械的テスト可能性** | 全ACが Given-When-Then 形式であり、観測可能な数値・ファイル・状態・終了コードでテスト実装できるか | {{SA_EVIDENCE_6}} | {{SA_JUDGMENT_6}} |

### 2.2 Stage B 最終レビュー（7観点）

> `review_phase == "stage_b_final"`（`[B6-RTM]` コミット完了後・PBI の `done/` 移動および `detach` 直前、ならびに 24H365D デーモンの `stage_b_review` 工程時）の場合は以下7観点すべての記入を必須とする。実装セッションとは分離した独立セッション（既定 `ROLE-QA`、Stage A→B の `ROLE-ARCH` とは別ロール設定）が審査し、`PASS` 後にのみ `done/` へ移動する。

| # | 観点 | 確認ポイント | 確認根拠（参照ファイル・箇所） | 判定 (`PASS`/`MUST`/`HUMAN-CHECK`/`SHOULD`) |
| :-: | :--- | :--- | :--- | :---: |
| **1** | **PBI・要件・AC完全充足性** | PBIの全ACおよび関連 `REQ-*` が実装とテストで100%満たされているか | {{SB_EVIDENCE_1}} | {{SB_JUDGMENT_1}} |
| **2** | **設計書差分・記述規約整合性** | 要件・基本・詳細・テスト・RTMの差分更新および `DOC-GOV-003`/`DOC-GOV-004` が遵守されているか | {{SB_EVIDENCE_2}} | {{SB_JUDGMENT_2}} |
| **3** | **実装・コーディング規約準拠** | `02_coding_standards.md`（全行直上平易コメント規則・`@spec`/`@test` タグ・型安全性）が遵守されているか | {{SB_EVIDENCE_3}} | {{SB_JUDGMENT_3}} |
| **4** | **境界値・エラー空間閉鎖・回帰影響** | 7大テスト観点（正常/境界/準正常/異常受け皿/環境/セキュリティ/回帰）が網羅され既存機能が破壊されていないか | {{SB_EVIDENCE_4}} | {{SB_JUDGMENT_4}} |
| **5** | **セキュリティ・PII・絶対パス非混入** | ソース・設計書・テスト証跡・コミットに個人実名・秘密鍵・ホスト固有絶対パス・ハングル文字が0件か（Q-09） | {{SB_EVIDENCE_5}} | {{SB_JUDGMENT_5}} |
| **6** | **DoD実測エビデンス完全性** | `npm run build`、`unittest`、`verify_rtm.py` がすべて終了コード `0` で実測記録され、`[TEST-HARDCODED-PBI-PATH]` / 工程逆転 / 未再審査がないか（`PASS` 後は審査対象 40 桁 SHA を `Stage-B-Review-SHA` へ記録し `--require-terminal` を通過すること） | {{SB_EVIDENCE_6}} | {{SB_JUDGMENT_6}} |
| **7** | **`SHOULD`/`NITS` 仕分け・未決事項ゼロ確認** | `SHOULD` が「今回対応」または「バックログ切り出し」で処理済みであり、未解決の `HUMAN-CHECK`/`ASM-NNN` が0件か | {{SB_EVIDENCE_7}} | {{SB_JUDGMENT_7}} |

---

## 3. 4区分指摘サマリー

### 3.1 `MUST`（ブロッカー：{{MUST_COUNT}}件）

> 1件でも存在する場合は無条件で `REJECT` とし、Stage B 移行および完了を禁止する。
{{MUST_SECTION_BODY}}

### 3.2 `HUMAN-CHECK`（人間に確認してほしい事項：{{HUMAN_CHECK_COUNT}}件）

> 必ず「①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響」の4点セットで記載する。

| 管理ID | ① 論点 | ② 選択肢 | ③ AI推奨案と理由 | ④ 未決定時の影響 |
| :--- | :--- | :--- | :--- | :--- |
{{HUMAN_CHECK_ROWS}}

### 3.3 `SHOULD`（推奨改善・放置禁止：{{SHOULD_COUNT}}件）

> すべての項目について「今回対応」または「新規PBI/Issue切り出し」のいずれかを必須記入する。

| 管理ID | 対象箇所・改善内容 | 理由・将来リスク | 後続アクション (`今回対応` / `バックログ切り出し`) |
| :--- | :--- | :--- | :--- |
{{SHOULD_ROWS}}

### 3.4 `NITS`（軽微・完全任意：{{NITS_COUNT}}件）

> 対応不要・バックログ起票不要。
{{NITS_SECTION_BODY}}

---

## 4. 24H365D自動審査用 構造化JSON出力形式（`review_ai` / `stage_b_review` 共通契約）

> 24H365D自律デーモンの `review_ai`（Stage A→B: `perspective_id` `1..6`）および `stage_b_review`（Stage B 最終: `perspective_id` `1..7`）ワーカーは、以下の構造化JSON（```json ... ``` ブロック）を標準出力へ含めること。

### 4.1 Stage A→B（6観点：`review_ai`）契約例

```json
{
  "decision": "PASS | REJECT | ESCALATE",
  "checklist": [
    {
      "perspective_id": 1,
      "perspective_name": "元Issue網羅性",
      "evidence": "docs/backlog/todo/PBI-xxx.md L15-80 と Issue #xx を突合し全3要件を確認",
      "judgment": "PASS"
    }
  ],
  "must_items": [
    {
      "id": "MUST-1",
      "title": "指摘タイトル",
      "target": "対象ファイル・箇所",
      "reason": "根拠・問題内容",
      "fix_required": "是正要求内容"
    }
  ],
  "human_check_items": [
    {
      "id": "HC-56-01",
      "topic": "① 論点",
      "options": ["案A: ...", "案B: ..."],
      "recommendation": "③ AI推奨案と理由",
      "impact_if_undecided": "④ 未決定時の影響"
    }
  ],
  "should_items": [
    {
      "id": "SHOULD-1",
      "title": "推奨改善内容",
      "action": "今回対応 | バックログ切り出し",
      "reason": "改善理由"
    }
  ],
  "nits_items": [
    {
      "id": "NITS-1",
      "title": "軽微な表現調整案"
    }
  ]
}
```

### 4.2 Stage B 最終レビュー（7観点：`stage_b_review`）契約例

> `review_phase == "stage_b_final"` の場合は `checklist` に `perspective_id` `1`〜`7` の全7観点を含めること。

```json
{
  "decision": "PASS | REJECT | ESCALATE",
  "checklist": [
    {"perspective_id": 1, "perspective_name": "PBI・要件・AC完全充足性", "evidence": "docs/backlog/in_progress/PBI-xxx.md 全ACと tests/test_*.py の検証結果を確認", "judgment": "PASS"},
    {"perspective_id": 2, "perspective_name": "設計書差分・記述規約整合性", "evidence": "docs/01_requirements〜docs/05_traceability の差分と DOC-GOV-003/004 準拠を確認", "judgment": "PASS"},
    {"perspective_id": 3, "perspective_name": "実装・コーディング規約準拠", "evidence": "git diff 対象ファイルの全行直上平易コメントと @spec タグを確認", "judgment": "PASS"},
    {"perspective_id": 4, "perspective_name": "境界値・エラー空間閉鎖・回帰影響", "evidence": "ERR-VAL-008 受け皿と既存テスト全件合格を確認", "judgment": "PASS"},
    {"perspective_id": 5, "perspective_name": "セキュリティ・PII・絶対パス非混入", "evidence": "git diff 全体にホスト絶対パス・PII・秘密情報0件を確認", "judgment": "PASS"},
    {"perspective_id": 6, "perspective_name": "DoD実測エビデンス完全性", "evidence": "npm run build / unittest / verify_rtm.py 終了コード0を確認", "judgment": "PASS"},
    {"perspective_id": 7, "perspective_name": "SHOULD/NITS仕分け・未決事項ゼロ確認", "evidence": "SHOULD 0件（または切り出し明記）・未解決HUMAN-CHECK/ASM-NNN 0件を確認", "judgment": "PASS"}
  ],
  "must_items": [],
  "human_check_items": [],
  "should_items": [],
  "nits_items": []
}
```
