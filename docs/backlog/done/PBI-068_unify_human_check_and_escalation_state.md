---
pbi_id: "PBI-068"
title: "HUMAN-CHECKとエスカレーション状態の徹底SSOT化によるGUI解消未反映・二重計上・保留解除漏れバグ修正"
type: "bugfix"
status: "done"
priority: "high"
related_issue_numbers: [74]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-054", "TEST-UT-055", "TEST-IT-043", "TEST-ST-056"]
---

# [PBI-068] HUMAN-CHECKとエスカレーション状態の徹底SSOT化によるGUI解消未反映・二重計上・保留解除漏れバグ修正

> 関連 GitHub Issue: [#74 - fix: HUMAN-CHECKとエスカレーション状態の多重管理によるGUI解消未反映・二重計上・保留解除漏れバグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/74)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発基盤では、人間による確認待ち事項（要判断項目）と保留中の課題が複数の場所に分かれて記録・参照されており、さらに管理画面の件数集計が過去の日報文章のキーワード検索に依存していました。このため、画面から承認や解消の返答を送っても結果がすぐ反映されず、件数が二重に数えられたり、保留中の課題が次の巡回でも再開されなかったりする問題が発生していました。

### 作業内容
- 要判断項目・仮定承認待ち・計画承認待ち・保留解除のすべてを単一の状態正本に集約し、日報の文章検索に頼る集計を廃止します。返答の反映処理・管理画面の集計表示・日報作成・自動再開判定のすべてが同じ基準で動くように統一します。
- レポートは「その時点の記録と返答履歴」として不変に扱い、別経路で全件解消された旧日報は自動で「確認済み（別経路解消済み）」相当と判定して誤認を防ぎます。あわせて、管理画面の返答入力・レポート切り替え時のプレビュー表示について、最新の同期状態が途中で消えないように保持し、すべての指示タグをサーバー側と同じ基準でプレビューできるように揃えます。

### 未対応時の影響・実害
- 担当者が確認待ち事項へ承認や解消の返答を送った後も、管理画面には「要対応」の警告や誤った件数が残り続け、対応済みか未対応かを誤認する恐れがあります。
- また、仮定の確認や要判断事項が理由で一時保留された課題が、承認後も自動的に再開されず停滞し続け、開発の進行が止まる実害が生じます。

### 実施による効果
- 承認・解消の返答を送信した直後に、管理画面の表示・警告レベル・件数・保留状態・過去レポート表示が矛盾なく即座に収束し、誤検出・二重計上・誤認がなくなります。
- 仮定や要判断事項の解消によって保留されていた課題も確実に再開判定されるようになり、運用の停滞を防げます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発基盤を監視・承認運用するメンテナー（リポジトリオーナー）
- **〜したい (I want to):** 日報文章の正規表現スキャンによる多重状態管理を廃止し、`daemon_state.json` を唯一の正本（SSOT）として、GUI（`SCR-008` / `SCR-009`）または日報経由の `[APPROVE: ...]` / `[RESOLVE: ...]` 返答時に HUMAN-CHECK 解消・KPI 件数・レポート状態・`escalated_issues` 保留解除・返答プレビューが一貫して即時反映されるようにしたい
- **なぜなら (So that):** 監査ログ（日報 Markdown）とライブ状態（`daemon_state.json`）を完全分離し、同じ案件の二重・三重計上や解消未反映による誤認、および仮定 `ASM-NNN` や `HC-xxx` 承認後も課題が保留に残留して再着手されない停滞不具合を根本解消するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **HUMAN-CHECK・ライブ未決集合・保留解除の SSOT 共通ヘルパー化（循環インポートゼロの一方向構成）**
   - `scripts/autonomous_dev_loop.py`（下位共通モジュール）に以下の共通関数を集約し、`scripts/autonomous_gui_server.py`・`scripts/generate_reports.py`・`scripts/autonomous_daemon.py` から一方向で参照する（`autonomous_daemon.py` はトップレベルで `autonomous_dev_loop.py` を読み込んでいるため、逆方向インポートと重複実装を排除する）。
     - **スタック指標再計算および `local_stack[].human_checks` 遷移コア（`_recalculate_stack_head_and_indices` 移設＋遷移補助関数）**: `autonomous_daemon.py` の `resolve_stacked_branch_human_checks`（`FN-AUT-172`）は本コアへ委譲する。直接の `resolve-review` API / CLI（`FN-AUT-172` / `FN-AUT-182`）は既存エラー契約どおり `status == "conflict"` 時の `ValueError` 拒否を維持し、`apply_maintainer_feedback` から呼ばれる一括同期 `resolve_human_checks_in_state` のみ `entry.status == "conflict"` のエントリを例外で中断させず安全スキップし、`needs_review` 以外のステータス（`ready_to_publish` / `waiting_parent` / `conflict` 等）を破壊しない。
     - **未解消 HC 統合抽出 (`get_pending_human_checks`)**: `human_check_items` と `local_stack[].human_checks` を統合（親スタックから欠損 `issue_number` / `pbi_id` を補完）し、`status` が `"pending"` または未指定かつ `id` が `approved_ids | resolved_hc_ids` に含まれない項目のみを重複排除（`id` 優先、空時は `f"{issue_number}:{topic}"`）して返す。
     - **ライブ未決案件ユニーク集合抽出 (`get_live_pending_decisions`)**: `daemon_state.json` のみから、以下の3ソースをユニーク ID 基準で統合したライブ未決リストを返す（日報 Markdown テキストを一切参照しない）:
       1. 未解消 HUMAN-CHECK（`get_pending_human_checks(state)`、`kind: "human_check"`）
       2. 未承認仮定 `ASM-NNN`（`pending_escalations` 内の `reason_type in ("assumption", "mixed")` の `required_ids` のうち `ASM-` 接頭辞かつ `approved_ids` 未登録、`kind: "assumption"`）
       3. 未承認 PBI（`pending_pbi_approvals` 内の `not approved` かつ `pbi_id` / `issue_number` / `#issue_number` が `approved_ids` 未登録、かつ `pending_escalations[issue_key].reason_type != "non_releasable"`、`kind: "pbi_approval"`）
     - **HC 解消状態同期 (`resolve_human_checks_in_state`)**: `approved_ids | resolved_hc_ids`（または指定 `target_ids` 集合、`issue_number` 限定任意）に一致する項目について、`human_check_items[].status` を `"resolved"`（`resolved_at_jst` を常時付与）へ更新し、`local_stack[].human_checks` の該当項目を `resolved_human_checks` 履歴へ分離遷移（`status == "conflict"` 時は安全スキップ、`needs_review` かつ残存 0 件時のみ `stack_index == 0` → `"ready_to_publish"` / それ以外 → `"waiting_parent"` へ遷移）する。あわせて `local_stack[].resolved_human_checks` 由来の解消IDも `resolved_hc_ids` / `approved_ids` へ重複排除・ソートして同期する。
     - **エスカレーション保留解除判定 (`reconcile_escalated_issues`)**: `escalated_issues` からの解除を `pending_pbi_approvals` 照合ループ内のみに閉じず、PBI承認・`ASM-NNN` 承認・`HC-xxx` 全件解消のすべてで一元解除する（詳細は下記 3 参照）。
   - `apply_maintainer_feedback`（`FN-AUT-003`）に任意引数 `now_jst: Optional[datetime] = None` を追加して `resolved_at_jst` を決定論的に記録可能にし、`[APPROVE: HC-xxx]` / `[RESOLVE: HC-xxx]` を受理した時点で `resolve_human_checks_in_state` を即時適用する（GUI `POST /api/v1/reports/{report_id}/reply` 受理直後にも `daemon_state.json` 上の `status` が `"resolved"` になる）。
   - `scripts/autonomous_gui_server.py` の `resolve-review` 処理（`FN-AUT-182` 内）も `resolve_human_checks_in_state`＋`normalize_daemon_state` 経由に統一し、`resolved_at_jst` 常時付与・`resolved_human_checks` 由来ID同期・`approved_ids` / `resolved_hc_ids` の重複排除ソートを保証する。
   - `scripts/autonomous_daemon.py` の `apply_pending_stack_directives`（`FN-AUT-177`, `RESOLVE_HC`）も共通ヘルパーを再利用して冪等性を保つ。
2. **徹底 SSOT 化（監査ログとライブ状態の完全分離・日報テキストスキャン撤廃）**
   - `scripts/autonomous_gui_server.py` の `build_dashboard_snapshot`（`FN-AUT-008`）:
     - `pending_human_checks` および Issue カードの `has_pending_hc` 判定を `get_pending_human_checks(primary_state)` から算出する。
     - **KPI `kpi_summary.pending_decisions_count` および `global_signal_level` から、日報 Markdown テキストの正規表現スキャン（`escalation_count`）依存を完全に撤廃する**。
     - `live_pending = get_live_pending_decisions(primary_state)` とし、`kpi_summary.pending_decisions_count = len(live_pending)` とする（同じ `HC-xxx` / `ASM-NNN` / `PBI-xxx` が朝・昼・夕・週報に再掲されても二重・三重計上が原理的に不可能）。
     - `global_signal_level`: `escape_count > 0` → `"ESCAPE_ALERT"`、`live_pending` 非空 → `"ACTION_REQUIRED"`、それ以外 → `"ALL_CLEAR"`。
   - `_parse_report_file`（`FN-AUT-048`）:
     - **汎用語の正規表現スキャン（`ESCALATE|承認待ち|要判断`）による未決推測を廃止する**。
     - `cleaned_body`（コードフェンス・HTMLコメント・閉じタグ欠落コメント行・引用行除外済み）から確定管理ID（`mentioned_hc_ids`: `\bHC-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b`、`mentioned_asm_ids`: `\bASM-\d{3}\b`、`mentioned_pbi_ids`: `\bPBI-\d{3}\b`、いずれもプレースホルダ除外）を抽出する。
     - `live_pending_id_set`（`get_live_pending_decisions(state)` の全 `id` 集合）と照合し、`reply_status` を以下の優先順位で**純粋導出**する（`HC-74-01` 選択肢2採用）:
       1. `has_gui_reply or has_manual_reply` → `"replied"`（返答記入あり＝不変の監査ログ事実）
       2. `mentioned_ids & live_pending_id_set` が非空 → `"pending_decision"`
       3. それ以外（元々案件なし、**または記載された確定IDが別経路で全件解消済み**） → `"acknowledged"`
     - 派生フラグ `resolved_elsewhere`: 上記 3 かつ `mentioned_ids` が非空の場合 `True`、それ以外 `False`（返答未記入のまま別経路で全件解消された透明性を担保）。
     - `escalation_count`: `len(mentioned_ids & live_pending_id_set)`（現在も SSOT 上で未解決な記載案件数）。
   - `gui/app.js` L215 の `kpi.pending_decisions_count` falsy フォールバックを `typeof kpi.pending_decisions_count === "number" ? kpi.pending_decisions_count : (pendingInbox.length + pendingHumanChecks.length)` へ修正し、数値 `0` がそのまま表示されるようにする。
   - **既存テストの更新**: 日報テキストの正規表現スキャンのみに依存している既存テスト 2 箇所（`tests/test_autonomous_ops_gui.py` L319-L426 および L1531-L1569）を、`daemon_state.json` の `pending_escalations` 構造化登録前提へ更新する。
3. **`pending_pbi_approvals` 以外の `escalated_issues` 保留解除と誤解除防止**
   - `scripts/autonomous_dev_loop.py` の `evaluate_stage_a_to_b_gate`（`FN-AUT-002`）返却辞書に `unapproved_assumptions`（ソート済み `List[str]`）を追加する（`autonomous_daemon.py` L7828 が参照している既存キー契約を充足し、既存キーとの後方互換を維持）。
   - `scripts/autonomous_daemon.py` の `normalize_daemon_state`（`FN-AUT-022`）に `pending_escalations`（Issue番号文字列 → `{"reason_type": "assumption"|"human_check"|"mixed"|"non_releasable", "required_ids": [...], "outcome_status": "...", "requested_at_jst": "..."}`）を追加し、未存在時は `{}` へ正規化する。
   - 保留登録・隔離時の記録規則:
     - `GATE_ESCALATED` 時: `unapproved_assumptions` と `review_ai` 由来 HC ID を統合し、片方のみなら `"assumption"` / `"human_check"`、混在時は `"mixed"` として `required_ids` に全必要IDを記録する。
     - `STAGE_B_REVIEW_ESCALATED` 時: `"human_check"` として当該回の新規 HC ID を `required_ids` に記録する。
     - **非対象隔離の全パス**（`CLI_AGENT_MISSING_SKIPPED`, `STAGE_A_FAILED_SKIPPED`, `GATE_REJECTED_SKIPPED`, `STACK_BRANCH_FAILED_SKIPPED`, `STAGE_B_SPLIT_FAILED_SKIPPED`, `STAGE_B_TEST_FAILED_SKIPPED`, `STAGE_B_REVIEW_REJECTED_SKIPPED`, `DOD_FAILED_SKIPPED`, `IDENTITY_GATE_ABORTED`, `FINALIZE_PBI_FAILED`）: 過去の古い `pending_escalations[str(issue_num)]` を必ず `reason_type: "non_releasable"`（`outcome_status` に隔離コードを記録）で上書きし、過去承認済みIDによる誤解除を物理的に阻止する。
   - サイクル開始時（`scan_and_apply_daily_feedbacks`・`apply_pending_stack_directives` 直後）および返答反映時に `reconcile_escalated_issues` を実行し、`pending_escalations` を最優先評価した上で以下のいずれかを満たす Issue のみを `escalated_issues` から除去する（解除完了時は該当の `pending_escalations[str(issue_num)]` も `pop` する）:
     1. **`pending_escalations` に登録ありの場合（最優先）**: `reason_type` が `"assumption"` / `"human_check"` / `"mixed"` で、**`required_ids` が非空かつ全要素が `approved_ids | resolved_hc_ids` に含まれ、かつ当該 Issue の未解消 HC（`get_pending_human_checks` ベース）が 0 件**である場合のみ解除する（`reason_type == "non_releasable"` または未解消 ID 残存時は即座に保留維持とし、後続の条件2・条件3へは進まない）。
     2. **`pending_escalations` に未登録かつ `pending_pbi_approvals` に登録ありの場合**: `pbi_id` / `issue_number` / `#issue_number` が `approved_ids` に含まれる（`approved = True` 更新）場合のみ解除する。
     3. **後方互換経路（`pending_escalations`・`pending_pbi_approvals` のいずれにも未登録の既存状態データ）**: 当該 Issue に紐づく `human_check_items` が 1 件以上存在し、未解消 HC が 0 件であり、**かつ** `stage_b_review_results`・`worker_history`・`escalated_stack_branches` の最新終了/退避ステータスがいずれの非対象隔離コードにも該当しない場合のみ解除する。
   - 結合テストにおいて、`ASM-NNN` 承認後の再着手時に `autonomous_daemon.py` L7503（`approved_asm`）→ L7824（`evaluate_stage_a_to_b_gate`）で再保留ループを起こさず静的ゲート `PASS` へ進むことも検証する。
4. **GUI 返答プレビュー（`SCR-009`）の同期状態保持とパーサ一致**
   - `scripts/autonomous_gui_server.py` の `GET /api/v1/reports`（`FN-AUT-010`）応答の `synced_state` に `restack_requests`, `drop_stack_targets`, `resolved_hc_ids` を追加し、`POST /api/v1/reports/{report_id}/reply`（`FN-AUT-009`）と同一の 6 キー契約に揃える。
   - `gui/app.js` の `appState` に `lastSyncedState`（初期値: 6キー空配列）を追加し、`GET /api/v1/reports` 応答受信時（`loadAndRenderReportsDrawer` 内）および `POST /api/v1/reports/{report_id}/reply` 成功応答受信時に更新する。
   - `report-selector` の `change` イベント、チップクリック時、入力欄 `input` イベント時のすべてで `appState.lastSyncedState || {}` を参照して既存状態リセットを防ぐ。
   - `updateReplySyncPreview`（`FN-AUT-076`）の解析ロジックを拡張し、コードフェンス・HTMLコメント・閉じタグ欠落コメント行・引用行・インラインコード・プレースホルダIDを除外した上で、`[APPROVE:]`（`HC-` 系は `resolved_hc_ids` にも反映）・`[REJECT:]`・`[PRIORITY:]`・`[RESOLVE:]`・`[DROP:]`・`[RESTACK]` / `[RESTACK: ...]` の全 6 指示タグをプレビュー反映し、6 キーすべておよび後方互換キー `comment_persists_to_markdown` を表示する。
5. **日報生成（`scripts/generate_reports.py`）の SSOT 統合**
   - `get_pending_human_checks(resolved_state)` を再利用してセクション2の HUMAN-CHECK 重複排除・統合を統一する。
   - `pending_escalations` に登録された未承認 `ASM-NNN` が存在する場合もセクション2へ整合計上し（`human_check_items` と同一 Issue で未計上の場合等）、日報表示と `daemon_state.json` SSOT を一致させる。

### 2.2 やらないこと (Out of Scope)
- 日報・週報テンプレート（`tpl_96_daily_report.md` / `tpl_97_weekly_report.md`）の章構造やスロット管理仕様の変更（Issue #73 対応済み）。
- `SCR-009` 返答送信 UI のデザイン刷新や新規画面追加。
- ワーカー失敗・CLI未導入・差し戻し上限超過（`STAGE_B_REVIEW_REJECTED_SKIPPED`）等で隔離された Issue の自動解除。
- GitHub Issue / PR への外部自動コメント投稿や自動クローズ処理の変更。
- `daemon_state.json` を経由せず日報 Markdown のみへ手書き追記された未登録項目の KPI 検知（徹底 SSOT 化に伴い、構造化状態のみをライブ監視対象とする）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `daemon_state.json` に `status: "pending"` の `HC-74-01`（トップレベル `human_check_items` および `local_stack[].human_checks` の一方または双方）が存在する状態, When `apply_maintainer_feedback("[RESOLVE: HC-74-01]", state, now_jst=...)` または `[APPROVE: HC-74-01]`（および GUI の `POST /api/v1/reports/{report_id}/reply`）を実行する, Then `resolved_hc_ids` に `"HC-74-01"` が追加され、`human_check_items` 内の該当項目が即座に `status: "resolved"`（`resolved_at_jst` 付き）へ更新され、`local_stack[]` 内の該当項目が `resolved_human_checks` 履歴へ分離遷移して `needs_review` かつ残存 0 件時はエントリステータスが `"ready_to_publish"` または `"waiting_parent"` へ正規遷移し、`status: "conflict"` のエントリでは例外を送出せず安全スキップする
- [x] **AC-2:** Given `human_check_items` と `local_stack[].human_checks` の双方に保留中・重複・`approved_ids | resolved_hc_ids` 登録済み項目が混在する状態, When `build_dashboard_snapshot` と `generate_daily_and_weekly_reports` を実行する, Then 両者とも共通ヘルパー `get_pending_human_checks` の結果に一致する同一の未解消 HC 集合（重複 0 件・承認済み/解消済み 0 件・親スタック補完済み）を出力し、Issue カードの `has_pending_hc` 判定も同集合と一致する
- [x] **AC-3:** Given 未返答日報に `HC-74-01` が記載されており `human_check_items` にも `HC-74-01` が `pending` で存在する状態（および別日報 `[RESOLVE: HC-74-01]` または `resolve-review` で全件解消された直後の状態）, When `build_dashboard_snapshot`・`_parse_report_file`・`gui/app.js` のコックピット描画を実行する, Then 未解消時は `kpi_summary.pending_decisions_count` が `1`・`reply_status` が `"pending_decision"`、全件解消後は旧未返答日報が残っていても `pending_human_checks` が空・`kpi_summary.pending_decisions_count` が `0`・`global_signal_level` が `"ALL_CLEAR"`（脱獄未検知時）・元日報の `reply_status` が `"acknowledged"` かつ `resolved_elsewhere` が `True` となり、GUI 上も `0 件` 表示となる
- [x] **AC-4:** Given 独立した 2 件の未解消 HC（`HC-85-01`, `HC-87-01`）が状態ファイルに存在する状態、同一の未承認 `ASM-001`（`pending_escalations` 登録）が朝・昼・夕の3通の未返答日報に再掲されている状態、および `daemon_state.json` が空で日報 Markdown のみに `ASM-099` や「要判断」文言が書かれている状態, When `build_dashboard_snapshot` を実行する, Then 独立 2 件 HC 時は `pending_decisions_count == 2`、同一 `ASM-001` の 3 通再掲時は `pending_decisions_count == 1`（二重・三重計上なし）、`daemon_state.json` 未登録の日報テキストのみの場合は `pending_decisions_count == 0` かつ `global_signal_level == "ALL_CLEAR"` となる
- [x] **AC-5:** Given `pending_pbi_approvals` に未登録のまま `ASM-001`（`pending_escalations` 記録）・`HC-74-02`（`pending_escalations` 記録または後方互換 `human_check_items` のみ）・混在（`ASM-001`＋`HC-74-02`）が理由で `escalated_issues` に登録された Issue、および `PBI_APPROVAL_PENDING` 承認済み（`pending_pbi_approvals` 残留）のまま後続で `STAGE_B_REVIEW_ESCALATED`（`HC-74-10` 未解消）へ入った Issue が存在する状態, When メンテナーが `[APPROVE: ASM-001]` および/または `[APPROVE: HC-74-02]` / `[RESOLVE: HC-74-02]` を返答し次サイクル（`execute_master_daemon_cycle` または `reconcile_escalated_issues`）を実行する, Then 必要な全保留IDが解消済みとなった Issue のみが `escalated_issues` から除去（かつ `pending_escalations` から `pop`）されて再着手時に同一 `ASM-001` で再保留ループせず静的ゲート `PASS` へ進み、未解消IDが残る Issue（`PBI_APPROVAL_PENDING` 承認済み＋`HC-74-10` 未解消の Issue を含む）は引き続き `escalated_issues` に残留する
- [x] **AC-6:** Given 非対象隔離種別（`CLI_AGENT_MISSING_SKIPPED`, `STAGE_A_FAILED_SKIPPED`, `GATE_REJECTED_SKIPPED`, `STACK_BRANCH_FAILED_SKIPPED`, `STAGE_B_SPLIT_FAILED_SKIPPED`, `STAGE_B_TEST_FAILED_SKIPPED`, `STAGE_B_REVIEW_REJECTED_SKIPPED`, `DOD_FAILED_SKIPPED`, `IDENTITY_GATE_ABORTED`, `FINALIZE_PBI_FAILED`）により `escalated_issues` へ隔離された Issue（過去に解消済み HC または承認済み `ASM-001` を保持していた後続再隔離ケースを含む）が存在する状態, When `[APPROVE: HC-99-01]` 等の他案件承認や `reconcile_escalated_issues` を実行する, Then 当該隔離 Issue は誤って解除されず `escalated_issues` に維持される
- [x] **AC-7:** Given `local_stack[]` に未解消 `HC-74-04` を持つ Issue が存在する状態, When GUI の `resolve-review` 操作を実行する, Then `human_check_items[].status == "resolved"`（`resolved_at_jst` 付き）・重複排除ソート済み `approved_ids`・`resolved_hc_ids` のすべてに `"HC-74-04"` が整合反映され、直後の `build_dashboard_snapshot` と日報生成で保留中 HC が `0` 件になる
- [x] **AC-8:** Given `daemon_state.json` に `approved_ids`, `rejected_ids`, `priority_order`, `restack_requests`, `drop_stack_targets`, `resolved_hc_ids` が格納された状態, When `GET /api/v1/reports` を呼び出す, Then 応答 `synced_state` に上記 6 キーすべてが欠落なく含まれ、`POST /api/v1/reports/{report_id}/reply` の `reply_payload.synced_state` とキー集合が一致する
- [x] **AC-9:** Given `appState.lastSyncedState` に既存の `approved_ids: ["PBI-020"]`, `resolved_hc_ids: ["HC-10-01"]`, `restack_requests: ["#11"]`, `drop_stack_targets: ["#12"]` 等が保持されている状態, When ユーザーがレポート切替（`report-selector` `change`）・チップクリック・または入力欄で `[APPROVE: HC-74-05] [RESOLVE: HC-74-06] [DROP: #74] [RESTACK: #75] [RESTACK]`（および引用行やプレースホルダ `HC-xx-01` を混在）を入力する, Then 既存の `synced_state` 値が消去されず維持されたまま、実指示のみが 6 キー＋`comment_persists_to_markdown` の JSON プレビュー（`HC-74-05`/`HC-74-06` は `resolved_hc_ids`、`#74` は `drop_stack_targets`、`#75` と `"ALL"` は `restack_requests`）へ即時反映され、プレースホルダや引用行例示は混入しない
- [x] **AC-10:** Given `daemon_state.json` の `human_check_items`・`local_stack`・`pending_escalations` に空配列・非辞書要素・`id` 空文字・非整数 `issue_number` が含まれる状態、または `pending_escalations` キー自体が存在しない旧状態データ, When `normalize_daemon_state`・`get_pending_human_checks`・`get_live_pending_decisions`・`resolve_human_checks_in_state`・`reconcile_escalated_issues` を実行する, Then 例外を送出せず不正要素を安全に無視して正常処理を継続する

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-013`（24H365D自律開発・日報フィードバック解析・スタック指示・保留解除）
  - `REQ-FNC-014`（GUIダッシュボード監視・KPI集計・レポート閲覧返答・`SCR-008` / `SCR-009`）
  - `REQ-FNC-015`（ローカルStacked Branch管理・`resolve-review`・`local_stack[].human_checks`）
  - `docs/03_detail_design/03_program_specification.md`（`FN-AUT-002` `evaluateStageAToBGate`, `FN-AUT-003` `applyMaintainerFeedback`, `FN-AUT-004` `generateDailyAndWeeklyReports`, `FN-AUT-008` `buildDashboardSnapshot`, `FN-AUT-009` `appendReportReplyAndSyncState`, `FN-AUT-010` `handleGuiHttpRequest`, `FN-AUT-022` `normalizeDaemonState`, `FN-AUT-039` `executeMasterDaemonCycle`, `FN-AUT-048` `parseReportFile`, `FN-AUT-076` `updateReplySyncPreview`, `FN-AUT-172` `resolveStackedBranchHumanChecks`, `FN-AUT-177` `applyPendingStackDirectives`, `FN-AUT-182` `executeLocalStackGuiAction`）
  - `docs/03_detail_design/06_data_structure_specification.md`（`DAT-TYP-011`, `DAT-TYP-012`）
- **影響予定ソースファイル:**
  - `scripts/autonomous_dev_loop.py`（SSOT 共通ヘルパー群・`get_live_pending_decisions`・`_recalculate_stack_head_and_indices` 移設・`evaluate_stage_a_to_b_gate` の `unapproved_assumptions` 追加・`apply_maintainer_feedback` 即時解消連携・`now_jst` 引数追加）
  - `scripts/autonomous_daemon.py`（`normalize_daemon_state`、`resolve_stacked_branch_human_checks` 委譲、`apply_pending_stack_directives`、`GATE_ESCALATED` / `STAGE_B_REVIEW_ESCALATED` / 全非対象隔離パスの `pending_escalations` 記録、サイクル開始時の `reconcile_escalated_issues` 呼び出し）
  - `scripts/autonomous_gui_server.py`（`_parse_report_file` の徹底 SSOT 導出・`resolved_elsewhere` 追加、`build_dashboard_snapshot` の `get_live_pending_decisions` 全面採用、`resolve-review` 共通ヘルパー統一、`GET /api/v1/reports` の 6 キー返却）
  - `scripts/generate_reports.py`（`get_pending_human_checks` 利用へ統合＋未承認 `ASM-NNN` 補足計上）
  - `gui/app.js`（`appState.lastSyncedState` 初期化・更新・全参照箇所修正、`updateReplySyncPreview` の 6 タグ＆除外ルール一致＆`comment_persists_to_markdown` 維持、L215 の `typeof === "number"` 修正）
  - `tests/test_autonomous_ops_gui.py`（L319-L426 および L1531-L1569 を `pending_escalations` 構造化登録前提へ更新）
- **DB/外部IF変更の有無:**
  - `daemon_state.json`（内部状態）に任意キー `pending_escalations` を後方互換で追加（未存在時は `{}` 正規化）。
  - `GET /api/v1/reports` の `synced_state` に既存 `POST /reply` と同一の 3 キー（`restack_requests`, `drop_stack_targets`, `resolved_hc_ids`）を追記（既存 3 キーは変更なし）。
  - `_parse_report_file` の返却辞書に `mentioned_hc_ids` / `mentioned_asm_ids` / `mentioned_pbi_ids` / `resolved_elsewhere` を追加し、`reply_status`・`escalation_count` を SSOT 純粋導出へ統一。
- **曖昧さ4分類の検出結果:**
  - **【未定義】**: `pending_decisions_count` の重複排除・テキストスキャン廃止定義 → 上記 2.1(2) の通り `get_live_pending_decisions(state)` のユニーク ID 件数のみで算出と明文化済み。
  - **【多義】**: `escalated_issues` から解除してよい条件と後続非対象隔離時の扱い → 上記 2.1(3) の通り、`pending_escalations` 最優先評価・全非対象隔離種別で `non_releasable` 上書き＋フェイルクローズ除外と明文化済み。
  - **【暗黙】**: `autonomous_daemon.py` → `autonomous_dev_loop.py` の一方向依存および `conflict` 時保護 → `_recalculate_stack_head_and_indices` と遷移コアを `autonomous_dev_loop.py` へ配置し、直接 API/CLI は `ValueError` 維持・一括同期のみ安全スキップと明文化済み。
  - **【矛盾】**: `GET /api/v1/reports`（3キー）と `POST /api/v1/reports/{id}/reply`（6キー）の `synced_state` 不整合、監査ログ（Markdown返答有無）とライブ状態（SSOT未解決有無）の混在、`gui/app.js` の `{}` リセットおよびパーサ乖離 → 徹底 SSOT 化（選択肢2）により全面解消。
- **決定事項 (`HC-74-01`):**
  - ユーザー判断により **選択肢2（徹底 SSOT 化）を採用確定済み**（監査ログとライブ状態を完全分離し、日報 Markdown テキストスキャンによる KPI/信号レベル算出を廃止、`reply_status` は SSOT 照合で純粋導出し別経路全解消済み旧日報は `acknowledged`＋`resolved_elsewhere: True`）。
- **未確定の仮定 (`ASM-NNN`):** なし。
- **セキュリティ・プライバシー確認（Q-09）:**
  - 本 PBI には個人実名・秘密鍵・ホスト絶対パス・ハングル文字を含まない（すべてリポジトリ相対パスのみ使用）。
  - `pending_escalations` や `synced_state` へ格納する値は既存同様 `sanitize_payload` 経由でマスク・サニタイズする。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC34`, `REQ-FNC-014-AC23`, `REQ-FNC-015-AC12`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`（`EXT-AUT-002`, `DAT-TYP-011-F15`, `DAT-TYP-012-F03/F07/F09`, `DAT-TYP-014-F06/F07/F09/F10`, `FN-AUT-194`〜`198`, `FN-AUT-002`/`003`/`004`/`008`/`009`/`010`/`022`/`039`/`048`/`076`/`172`/`177`/`182`）
- **追加・更新したテストID:** `TEST-UT-054`, `TEST-UT-055`, `TEST-IT-043`, `TEST-ST-056`
- **Stage A 独立レビュー (`ROLE-ARCH`):** `REV-PBI-068-SA-004` = `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件［`HC-74-01` 選択肢2確定］）
- **Stage B 最終独立レビュー (`ROLE-QA`):** `REV-PBI-068-SB-01` = `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD`: 5件 → `docs/backlog/todo/PBI-069_followup_ssot_hardening_from_pbi068.md` へ切り出し済み）
