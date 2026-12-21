---
pbi_id: "PBI-075"
title: "テストコード内に分散したQ-09正規表現ヘルパーのvalidation_rules_ssot.py参照への段階統一"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [] # PBI-074 (Issue #78) 独立レビュー SHOULD-1 切り出し
related_req_ids: ["REQ-NFR-005", "REQ-NFR-007"]
related_mod_ids: ["MOD-DOC-001"]
related_test_ids: []
---

# [PBI-075] テストコード内に分散したQ-09正規表現ヘルパーのvalidation_rules_ssot.py参照への段階統一

> 関連 GitHub Issue: なし（`PBI-074` Stage A→B 独立レビュー `SHOULD-1` 切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 先行対応により製品本体および検証ツール・コミット前検査の混入防止ルールは単一の共通モジュールへ集約された。
- 一方、複数の自動テストファイル内には、過去の実装時に個別に定義された同じ目的の検査パターンが残っている。

### 作業内容
- 複数の自動テストファイルに分散している重複パターン定義を、共通検証モジュールの参照へ段階的に置き換える。
- 置換後もすべての自動テストが合格し、混入防止ルールの変更がテスト側へも自動で反映される状態に整える。

### 未対応時の影響・実害
- 将来、機密情報や端末固有パスの混入防止ルールを強化した際に、テスト側の重複定義だけが古いまま残り、新しい違反をテストで検出し損ねる恐れがある。

### 実施による効果
- テストコードも含めて単一正本基準で統一され、保守作業時の更新漏れと確認コストを削減できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスの品質保守を行う開発者（`ROLE-DEV`）および品質保証担当（`ROLE-QA`）
- **〜したい (I want to):** `tests/` 配下15ファイル超に重複定義されている Q-09 衛生検査用パターンを `scripts/validation_rules_ssot.py` の参照へ統一したい
- **なぜなら (So that):** 本番コードとテストコード間のルール乖離リスクを排除し、今後の Q-09 規約変更を1箇所更新で全体反映できるようにするため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- `tests/` 配下15ファイル超（`test_autonomous_config_ssot.py`, `test_commit_standard.py`, `test_daily_report_local_stack.py`, `test_gui_local_stack_squash_ui.py`, `test_independent_review_gate.py`, `test_per_stage_agent_selection.py`, `test_plain_explanation_section.py`, `test_publish_and_restack.py`, `test_raw_telemetry_monitoring.py`, `test_report_slot_and_reply_ssot.py`, `test_stage_b_final_review_gate.py`, `test_autonomous_ops_gui.py`, `test_gui_desktop_launcher_and_daemon_control.py`, `test_preserve_stage_agents_on_gui_daemon_start.py`, `test_docker_compose_network.py`）に重複する Q-09 パターン定義を `scripts/validation_rules_ssot.py` 参照へ置換する。

### 2.2 やらないこと (Out of Scope)
- `scripts/validation_rules_ssot.py` の判定基準自体の変更。
- `tests/` 以外の本番スクリプト・フックへの変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `tests/` 配下の対象テストファイル群, When 重複 Q-09 パターン定義を走査する, Then `validation_rules_ssot.py` 以外での独自定義が `0` 件であること。
- [ ] **AC-2:** Given 置換後の全テストスイート, When Docker コンテナ内で `unittest` および `verify_rtm.py` を実行する, Then 全コマンドが終了コード `0` で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-NFR-005`, `REQ-NFR-007`, `MOD-DOC-001`
- **DB/外部IF変更の有無:** なし

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
