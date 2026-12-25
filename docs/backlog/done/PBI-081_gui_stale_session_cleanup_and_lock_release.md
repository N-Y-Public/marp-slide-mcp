---
pbi_id: "PBI-081"
title: "24H365D運用監視GUIの孤立セッション一括クリーンアップおよび進行中Issueロック解除機能追加"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [55]
related_req_ids: ["REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-ST-068", "TEST-IT-055", "TEST-UT-073"]
---

# [PBI-081] 24H365D運用監視GUIの孤立セッション一括クリーンアップおよび進行中Issueロック解除機能追加

> 関連 GitHub Issue: [#55 - feat: 24H365D運用監視GUIに孤立セッションのクリーンアップおよび進行中Issueロック解除機能を追加](https://github.com/N-Y-Public/marp-slide-mcp/issues/55)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発運用を監視する画面では、処理プロセスの強制終了や外部での課題終了が発生した際に、手元の状態記録へ終了済みの作業記録や進行中ロックが残存する場合がある。
- 既存の「隔離」操作は対象課題を保留状態へ移動し隔離記録を残す仕組みであるため、すでに終了・解決済みの残骸をきれいに片付ける用途に適さない。
- そのため現状では運用者が毎回ローカルの状態記録ファイルを手作業で探して直接削除・編集しており、復旧作業の手間と誤編集による履歴喪失のリスクが高い。

### 作業内容
- 監視画面の裏側システムに、終了済みまたは無効なプロセス番号を持つ孤立した作業記録を一括で整理する機能と、指定した課題の進行中ロックを安全に解除する機能を追加する。
- 実際に稼働中のプロセスが残っている課題については誤解除を防ぐため既定で操作を拒否し、停止確認後または明示的な確認操作を伴う場合に限定する安全装置を設ける。
- 既存の認証・発信元検証・入力チェック・安全なファイル保存・監査ログ記録・画面への即時通知の仕組みをそのまま適用し、発行済みレポート記録や完了済み課題一覧といった他の履歴情報を損なわない構成とする。
- 監視画面および環境監視詳細画面において、プロセス不在の作業記録や紐づき先のない進行中ロックに「スタール（プロセス不在）」の印を表示し、確認ダイアログ付きで一括整理または個別ロック解除を実行できる操作部品を提供する。
- 正常系・稼働中保護・不正入力拒否・安全な保存・即時通知を検証する自動テストを追加し、関連する設計図書を差分更新する。

### 未対応時の影響・実害
- 強制終了や外部終了のたびに運用者が状態記録ファイルを手動で編集する運用が継続する。
- 手動編集のミスによる状態記録ファイルの破損、または日報・週報の発行履歴や完了済み課題記録の誤消去リスクが解消されない。
- 進行中ロックの残存により、後続の課題着手が滞る状況を画面上から迅速に復旧できない。

### 実施による効果
- 孤立した作業記録および古い進行中ロックの整理を監視画面上だけで安全かつ短時間に完結でき、手動でのファイル編集作業を不要化できる。
- 稼働中プロセスの誤解除防止、確認ダイアログ、監査ログへの記録、および画面への即時反映により、運用ミスを防ぎつつ高い監査性と復旧性を両立できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発運用監視GUIを利用して自律開発デーモンを監視・操作するメンテナーおよび開発者（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 終了済みまたは無効なPIDが残存する孤立セッションの一括クリーンアップと、指定したIssueの進行中ロック解除をGUI画面上から安全に実行したい
- **なぜなら (So that):** ローカルの状態記録JSON（例: `docs/reports/daemon_state.json` および各リポジトリ固有の `state_file_path`）を手動で直接削除・編集する運用負荷と、JSON破損・`emitted_reports` 等の必要履歴喪失リスクを解消しつつ、既存の「隔離（quarantine）」で `escalated_issues` に残骸を残さずクリーンに復旧するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **バックエンドAPIの追加・拡張（`scripts/autonomous_gui_server.py`）**
   - 既存SSOTヘルパーを再利用する：
     - PID生存判定・セッション解決：`scripts/autonomous_daemon.py` の `resolve_session_liveness_pid`（新規import追加）/ `is_running_session_alive` / `is_session_quarantined_or_inactive` および `scripts/sandbox_monitor.py` の `is_pid_alive`
     - 原子的保存・サニタイズ・マスク：`scripts/sandbox_monitor.py` の `_atomic_write_json` / `sanitize_payload` / `mask_sensitive_text`
     - 状態ファイルパス安全解決：`scripts/autonomous_config_ssot.py` の `resolve_active_state_file_path` および `resolve_active_repository_config`（ただし明示 `repo_id` 指定時は先頭有効リポジトリへの暗黙フォールバックを禁止し、`cfg["repositories"]` との `casefold()` 完全一致を事前検証して不正・未登録 `repo_id` を HTTP `400` `ERR-VAL-006` で拒否する）
     - 監査ログ上限：`max(1, int(cfg["sandbox_monitor"].get("max_audit_events", 200)))`（既存 `_evaluate_sessions_with_auto_quarantine` L1325 と統一）
     - SSE即時通知：`notify_sse_subscribers()`
   - **共通 `repo_id` 解決ルール（全4エンドポイント）**：
     - 省略または空文字時はプライマリ（先頭有効）リポジトリを解決する。
     - 明示指定時は `REPO_ID_RE` 適合・`".."` 非含有・`cfg["repositories"]` との `casefold()` 完全一致を検証し、不正または未登録時は HTTP `400` `ERR-VAL-006` を返却する。
   - **API-1: `POST /api/v1/state/cleanup-stale`（孤立セッション一括クリーンアップ）**
     - JSONリクエストボディ（解析不能JSON・非オブジェクトJSONは HTTP `400` `ERR-VAL-006`）：
       - `confirmed`: 必須 boolean（`bool` 以外の型・未指定・`false` は HTTP `400` `ERR-VAL-006` で拒否。`HC-81-03` 案A確定）
       - `repo_id`: 任意 string（共通 `repo_id` 解決ルールに従う。非文字列時は HTTP `400` `ERR-VAL-006`）
       - `include_quarantined`: 任意 boolean（既定 `false`、`HC-81-01` 案A確定。`bool` 以外の型は HTTP `400` `ERR-VAL-006`）
       - `include_orphan_locks`: 任意 boolean（既定 `true`。`bool` 以外の型は HTTP `400` `ERR-VAL-006`）
     - **対象リポジトリ走査境界**：
       - `active_sessions` 走査時は、自 `repo_id`（`casefold()` 一致）または `repo_id` 未設定/空文字のセッションのみを対象とし、混入した異 `repo_id` セッションは無変更で保持する（`reconcile_closed_in_progress_issues` L5507 と整合）。
     - **回収・解放ルール**：
       - `is_running_session_alive(sess)` が `True` の生存中セッションは、`include_quarantined` 等のオプションにかかわらず絶対に削除しない。
       - 生存中セッションが紐づく `issue_number` は `in_progress_issues` から絶対に削除しない。
       - 非隔離 `RUNNING` かつ死亡/無効PID（`resolve_session_liveness_pid` が `None` → `"invalid_pid"`、`is_pid_alive` が `False` → `"pid_not_alive"`）のセッションは常に回収対象とする。
       - 隔離済みまたは非 `RUNNING`（`is_session_quarantined_or_inactive(sess) == True`）かつ死亡/無効PIDのセッションは、`include_quarantined: false` 時は監査証跡保護のため保持し、`include_quarantined: true` 時のみ回収対象に含める。
       - `include_orphan_locks: true` 時、`in_progress_issues` に含まれ、`completed_issues`・`escalated_issues` に含まれず、生存中セッションが紐づかず、かつ（`include_quarantined: false` 時に）残存する隔離済み/非 `RUNNING` セッションが紐づかない Issue を孤立ロックとして解放する。
       - `emitted_reports`・`completed_issues`・`escalated_issues`・`human_check_items`・`local_stack` 等の対象外履歴フィールドは一切変更しない。
     - **監査ログ・原子的保存・SSE通知**：
       - 回収セッションまたは解放ロックが 1 件以上の場合のみ、`sandbox_events` へ `action: "STALE_SESSION_CLEANED_BY_GUI"`（`error_code: "NONE"`, `process_note`: `"pid_not_alive"` / `"invalid_pid"` / `"orphan_in_progress_lock"`, `detail`: `mask_sensitive_text` 済み）を追記し、`max_audit_events` 上限で切り詰め、`last_updated_at_jst` を更新し、`_atomic_write_json(target_state_path, sanitize_payload(curr_state))` で原子的保存し、`notify_sse_subscribers()` を呼び出す。
       - 対象が 0 件の場合はファイル書込・監査追記・SSE通知を行わず、HTTP `200` で `status: "NO_OP"`, `cleaned_count: 0`, `released_issues: []`, `removed_sessions: []` を返す（冪等動作）。
     - **レスポンス（HTTP `200`）**:
       - `status` (`"CLEANED"` / `"NO_OP"`), `repo_id`, `removed_sessions`（配列: `session_id`, `issue_number`, `pid`, `reason`, `was_quarantined`）, `cleaned_count`, `released_issues`（昇順整数配列）, `kept_alive_count`, `kept_quarantined_count`, `updated_at_jst`
   - **API-2: `POST /api/v1/state/in-progress/{issue_number}/release`（指定Issue進行中ロック解除）**
     - パスパラメータ `{issue_number}`：厳格な正整数（`^[1-9][0-9]*$` に一致し、`0`・負数・先頭ゼロ付き不正表記・非数値・制御文字を HTTP `400` `ERR-VAL-006` で拒否）。
     - JSONリクエストボディ（省略または `{}` 可、解析不能JSON・非オブジェクトJSONは HTTP `400` `ERR-VAL-006`）：
       - `repo_id`: 任意 string（共通 `repo_id` 解決ルールに従う。非文字列時は HTTP `400` `ERR-VAL-006`）
       - `include_quarantined`: 任意 boolean（既定 `false`、`HC-81-01` 案A確定。`bool` 以外の型は HTTP `400` `ERR-VAL-006`。`true` 時のみ対象 `issue_number` の隔離済みまたは非 `RUNNING` セッションも削除対象に含める）
       - `reason`: 任意 string（既定 `"GUIからの進行中ロック解除"`。非文字列または 500 文字超過時は HTTP `400` `ERR-VAL-006` で厳格拒否。監査ログ記録前に `mask_sensitive_text` を適用）
     - **対象特定・安全ガード・異常系閉鎖**：
       - 自 `repo_id`（`casefold()` 一致）または `repo_id` 未設定/空文字の対象 `issue_number` セッションのみを対象とし、混入した異 `repo_id` セッションは無変更で保持する。
       - 対象 `issue_number` が `in_progress_issues` にも対象 `active_sessions` にも存在しない場合は HTTP `404` `ERR-NOT-002` を返却する（ファイル書込・監査追記・SSE通知なし）。
       - 対象 `issue_number` に生存中セッション（`is_running_session_alive(sess)` が `True`）が存在する場合は、`force` 等の迂回オプションを設けず（`HC-81-02` 案B確定）、常に HTTP `409` `ERR-VAL-007`（生存PIDリストを含むメッセージ）で拒否し、状態ファイル・監査ログ・SSEを変更しない。
       - `in_progress_issues` に存在せず、かつ `include_quarantined: false` により隔離済み・非 `RUNNING` セッションのみが保持されて削除・解放対象が 0 件となる場合は、状態ファイル・監査ログ・SSEを変更せず HTTP `200`（`status: "NO_OP"`, `released_lock: false`, `removed_session_count: 0`, `kept_quarantined_count: N`）を返却する。
       - `escalated_issues`・`completed_issues`・`emitted_reports` は変更しない。
     - **監査ログ・原子的保存・SSE通知**：
       - 解放またはセッション除去が 1 件以上発生した場合のみ、`sandbox_events` へ `action: "IN_PROGRESS_LOCK_RELEASED_BY_GUI"`（`error_code: "NONE"`, `process_note`: `"manual_release"`, `detail`: `mask_sensitive_text` 済み）を追記し、`max_audit_events` 上限で切り詰め、`_atomic_write_json` で原子的保存し、`notify_sse_subscribers()` を呼び出す。
     - **レスポンス（HTTP `200`）**:
       - `status` (`"RELEASED"` / `"NO_OP"`), `repo_id`, `issue_number`, `released_lock` (`true`/`false`), `removed_sessions`, `removed_session_count`, `kept_quarantined_count`, `updated_at_jst`
   - **API-3: `GET /api/v1/environments` のレスポンス拡張（既存互換維持）**
     - 既存の `cfg["repositories"][0]` 固定参照を `resolve_active_repository_config(cfg, repo_id=req_repo_id)` に統一する（`?repo_id=...` 任意クエリ対応、未知・不正 `repo_id` は HTTP `400` `ERR-VAL-006`）。
     - 各セッションオブジェクトに以下を追加する（既存フィールドは変更しない）：
       - `pid`: `resolve_session_liveness_pid` で解決したPID（整数または `null`）
       - `is_pid_alive`: boolean（`daemon-control-plane` の擬似行は `true`、実セッションは `is_pid_alive(pid)` の結果、`pid is None` は `false`）
       - `is_stale`: boolean（`daemon-control-plane` 以外で `is_pid_alive == false` の場合 `true`。表示バッジ用）
       - `cleanable_by_default`: boolean（`is_stale == true` かつ `is_session_quarantined_or_inactive(sess) == false` の場合 `true`）
       - `stale_reason`: string（`""` / `"pid_not_alive"` / `"invalid_pid"`）
     - トップレベルに `in_progress_locks` 配列を追加する（`in_progress_issues` の昇順各Issueについて：`issue_number`, `repo_id`, `session_count`, `alive_session_count`, `stale_session_count`, `quarantined_stale_count`, `pids`, `is_stale`, `cleanable_by_default`, `stale_reason`, `in_escalated`, `in_completed`）。
       - **`in_progress_locks[].is_stale` / `stale_reason` 優先順位**：
         1. `in_completed` または `in_escalated` が `true` の場合 → `is_stale: false`, `cleanable_by_default: false`, `stale_reason: ""`（管理下状態）
         2. `alive_session_count > 0` の場合 → `is_stale: false`, `cleanable_by_default: false`, `stale_reason: ""`（稼働中）
         3. `session_count == 0` の場合 → `is_stale: true`, `cleanable_by_default: true`, `stale_reason: "no_active_session"`
         4. 非隔離 `RUNNING` の死亡/無効PIDセッションがある場合 → `is_stale: true`, `cleanable_by_default: true`, `stale_reason` は `"invalid_pid"` を `"pid_not_alive"` より優先
         5. 隔離済み/非 `RUNNING` の死亡/無効PIDセッションのみ残存する場合 → `is_stale: true`, `cleanable_by_default: false`, `stale_reason: "quarantined_only"`
     - `summary` に以下を追加する（`API-1` の実回収対象件数と完全一致させる）：
       - `stale_session_count`: 既定回収対象（`cleanable_by_default == true` の実セッション件数）
       - `quarantined_stale_count`: 隔離済み/非 `RUNNING` かつ `is_stale == true` の実セッション件数（`include_quarantined: true` 時のみ追加回収）
       - `orphan_lock_count`: `in_progress_locks` のうち `stale_reason == "no_active_session"` の件数（`SHOULD-R1` 対応: `stale_session_count` との二重計上を防ぐため単一定義に固定）
       - `in_progress_count`: `len(in_progress_locks)`
   - **API-4: `GET /api/v1/overview`（`EXT-AUT-001`）のレスポンス拡張（`SCR-008` データ供給）**
     - `sandbox_summary` に `stale_session_count`, `quarantined_stale_count`, `orphan_lock_count` を追加する（`API-3` と同一判定ヘルパーで算出）。
     - `issue_cards[]` の各カードに `is_stale`（boolean）および `stale_reason`（string）を追加する（紐づくセッションが `is_stale` または対象Issueの `in_progress_locks` が `is_stale` の場合に設定）。
   - **認証・CSRF検証**：
     - 既存の `/api/` Bearerトークン検証（設定時 HTTP `401` `ERR-VAL-006`）および `POST` Origin/Referer検証（不正時 HTTP `403` `ERR-VAL-006`）にそのまま通す。
   - **排他ロック**：
     - GUIサーバープロセス内の状態更新競合を防ぐため、`_STATE_ACTION_LOCK = threading.Lock()` を非ブロッキング取得し、競合時は HTTP `409` `ERR-VAL-007` を返却する（`_STACK_ACTION_LOCK` と同パターン）。
2. **フロントエンドUIの追加（`gui/index.html`, `gui/app.js`, `gui/styles.css`）**
   - **SCR-010（実行環境・隔離および脱獄監視詳細ドロワー）**：
     - `GET /api/v1/environments` 呼出および `POST` 操作（既存隔離・新クリーンアップ・ロック解除）へ現在選択中の `repo_id`（`ALL` 以外の場合）を連携する。
     - ツールバー（`SCR-010-C03` フィルタバー付近）に「孤立セッションを一括クリーンアップ」ボタン（既定回収件数 `stale_session_count + orphan_lock_count` バッジ付き。`stale_session_count + orphan_lock_count + quarantined_stale_count == 0` 時のみ無効化し、`quarantined_stale_count > 0` 時は押下してダイアログ内で「隔離済み（プロセス不在）も含めて削除」チェックを操作可能とする）を追加する。
     - セッション一覧テーブル（`SCR-010-C04`）において、`is_stale === true` の行に「スタール（プロセス不在）」バッジ（隔離済み時は「隔離残骸（プロセス不在）」併記）を表示し、隔離操作ボタンと併用して該当Issueの「ロック解除」ボタン（`issue_number > 0` の行）を表示する。
     - セッション一覧とは別に進行中Issueロック一覧セクションを追加し、`in_progress_locks` 各行に状態バッジ（「稼働中」/「スタール（プロセス不在）」/「セッション不在」/「隔離残骸（プロセス不在）」）および「ロック解除」ボタンを表示する。
     - 確認ダイアログはブラウザ標準の `window.confirm` を使用せず、`SCR-009-C07` と同デザインの Liquid Glass インライン確認ダイアログ（対象件数・Issue番号・隔離済み包含チェックボックス・キャンセル／確認して実行）を表示する。
     - 生存PIDが残っているIssueのロック解除ボタンは、`HC-81-02` 案B確定に基づき無効化し、プロセス稼働中のため解除できない旨（先に停止または隔離が必要）を明示表示する。
     - 操作完了後はフィードバックメッセージを表示し、ドロワーおよび `SCR-008` コックピットを再描画する。
   - **SCR-008（フルHD常時監視コックピット）**：
     - `GET /api/v1/overview` から受け取る `sandbox_summary` のスタール件数または孤立ロック件数が 1 件以上ある場合のみ、実行環境・隔離計器カード（`SCR-008-C04`）に注意表示（件数バッジおよび `SCR-010` への誘導）を反映する。
     - `issue_cards[]` で `is_stale === true` のカードに、既存の最小3行レイアウトを崩さない範囲で「スタール」マイクロバッジを表示する。
3. **テスト・設計書差分更新**
   - 設計図書差分更新：
     - `docs/01_requirements/01_requirements_specification.md`
     - `docs/02_basic_design/03_external_interface_specification.md`
     - `docs/03_detail_design/02_internal_interface_specification.md`
     - `docs/03_detail_design/03_program_specification.md`
     - `docs/03_detail_design/06_data_structure_specification.md`（`DAT-TYP-012`, `DAT-TYP-013`, `DAT-TYP-015`）
     - `docs/03_detail_design/07_screen_specification.md`
     - `docs/04_test/01_test_specification.md`
     - `docs/04_test/02_test_report.md`
     - `docs/05_traceability/01_traceability_matrix.md`
   - 自動テスト追加（`tests/test_autonomous_ops_gui.py`）：
     - `API-1`: 正常系（死亡PID・無効PID回収、孤立ロック解放、`emitted_reports` 等保持、冪等0件）、生存PID保護、隔離済み保持/明示削除、異 `repo_id` セッション非破壊、Bearer認証（401）、Origin拒否（403）、不正JSON/不正型/`confirmed` 未指定または `false`（400）/未知 `repo_id`（400）、原子的保存、監査ログ記録・`max_audit_events` 上限切り詰め、SSE通知バージョン加算、排他ロック競合（409）
     - `API-2`: 正常系、生存中PID拒否（常に409 `ERR-VAL-007`、`force` 非対応）、`include_quarantined` 動作、隔離済みのみ残存時 `NO_OP`（200）、不正 `issue_number`（`0`, `-1`, `abc`, `01` → 400）、不正 `reason`（非文字列・501文字 → 400）、不在ロック（404 `ERR-NOT-002`）、異 `repo_id` セッション非破壊、監査ログ・SSE通知・`emitted_reports` 非破壊
     - `API-3` & `API-4`: `is_stale` / `cleanable_by_default` / `stale_reason` 優先順位、`in_progress_locks`、`summary.stale_session_count` / `quarantined_stale_count` / `orphan_lock_count`、`overview` の `sandbox_summary` / `issue_cards[]` 整合、未知 `repo_id`（400）
     - GUI静的整合チェック（`gui/index.html`, `gui/app.js`, `gui/styles.css` 内の新APIパス・要素ID・インライン確認ダイアログ・スタールバッジ・`repo_id` 連携）

### 2.2 やらないこと (Out of Scope)
- OSプロセスへの `SIGTERM` / `SIGKILL` 送信（プロセス停止は既存のデーモン管理API `EXT-AUT-005` または隔離API `EXT-AUT-003` の責務とし、本機能は状態ファイルのクリーンアップとロック解除のみを扱う）。
- 既存の `POST /api/v1/environments/{session_id}/quarantine` の隔離挙動変更および `recover_stale_active_sessions` の回収条件変更。
- `escalated_issues` / `completed_issues` / `emitted_reports` の自動削除。
- `daemon_state.json` へのバックグラウンド定期自動削除（GUI操作による明示実行のみとする。自動回収は既存デーモン Step 3.5/9 および Step 3.6/9 の責務）。
- Gitワークツリーやローカルブランチの削除（既存 `POST /api/v1/stack/{issue_number}/drop` の責務）。
- 認証チェックの `raw_path` / `req_path` 統一（`ROLE-ARCH` 指摘 `SHOULD-1`：別セキュリティ改善PBIへバックログ切り出し）。
- GUIサーバーと常駐デーモンプロセス間のクロスプロセスファイルロック導入（`ROLE-ARCH` 指摘 `SHOULD-4`：別改善PBIへバックログ切り出し）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `daemon_state.json` に終了済みPIDまたは無効PID（`None`/`<=0`/非整数/`bool`）を持つ非隔離 `RUNNING` セッション、生存中PIDを持つ `RUNNING` セッション、異 `repo_id` 混入セッション、および `emitted_reports`・`completed_issues`・`escalated_issues` が混在する状態, When 認証済み・許可Originで `POST /api/v1/state/cleanup-stale`（`confirmed: true`, `include_quarantined: false`, `include_orphan_locks: true`）を呼び出す, Then 自 `repo_id`（または未設定）の終了済み・無効PIDセッションと紐づく孤立 `in_progress_issues` のみが除去され、生存中セッション・隔離済みセッション・異 `repo_id` セッション・`emitted_reports`・`completed_issues`・`escalated_issues` は一切変更されず、監査ログ（`sandbox_events`）へ `STALE_SESSION_CLEANED_BY_GUI` が記録され、`_atomic_write_json` により原子的保存され、SSE通知バージョンが加算されること。
- [x] **AC-2:** Given `POST /api/v1/state/cleanup-stale` で対象となる孤立セッションおよび孤立ロックが 0 件の状態, When 同API（`confirmed: true`）を呼び出す, Then HTTP `200` で `status: "NO_OP"`, `cleaned_count: 0`, `released_issues: []` を返し、状態ファイルの更新時刻・`sandbox_events`・SSE通知バージョンを変更しないこと。
- [x] **AC-3:** Given `daemon_state.json` に終了済みPIDを持つ隔離済みセッション（`quarantined: true`）が存在する状態, When `POST /api/v1/state/cleanup-stale`（`confirmed: true`）を `include_quarantined: false`（既定）で呼ぶ場合と `include_quarantined: true` で呼ぶ場合をそれぞれ実行する, Then `false` では当該セッションが保持され、`true` では除去されること（ただし生存中PIDの非隔離セッションは常に保持されること）。
- [x] **AC-4:** Given `in_progress_issues` に Issue `55` が存在し、紐づくセッションが生存中PIDを持たない（またはセッション自体が不在の）状態, When `POST /api/v1/state/in-progress/55/release` を呼び出す, Then HTTP `200`（`status: "RELEASED"`, `issue_number: 55`）で `in_progress_issues` から `55` および自 `repo_id`（または未設定）の非隔離死亡/無効PIDセッションが除去され、`sandbox_events` に `IN_PROGRESS_LOCK_RELEASED_BY_GUI`（理由文はマスク済み）が追記され、原子的保存およびSSE通知が行われ、`emitted_reports`・`completed_issues`・`escalated_issues` が保持されること。
- [x] **AC-5:** Given `in_progress_issues` に生存中PID（`is_running_session_alive` が `True`）が紐づく Issue `55` が存在する状態, When `POST /api/v1/state/in-progress/55/release` を呼び出す（`force` を含めた任意ボディでも迂回不可）, Then 常に HTTP `409`（`error_code: "ERR-VAL-007"`）で拒否され、状態ファイル・監査ログ・SSE通知バージョンが変更されないこと（`HC-81-02` 案B確定）。
- [x] **AC-6:** Given 認証トークン有効環境または不正Origin環境, When `POST /api/v1/state/cleanup-stale` または `POST /api/v1/state/in-progress/{issue_number}/release` に対して (a) トークン欠落/不一致、(b) 非許可Origin、(c) 不正 `issue_number`（`0`, `-1`, `abc`, `01`）、(d) 不正JSON/非オブジェクトJSON/不正型パラメータ/超過 `reason`（501文字）/`cleanup-stale` の `confirmed` 欠落または `false`、(e) 未登録・不正書式 `repo_id`、(f) ロック・セッションとも不在の `issue_number` で要求する, Then (a) は HTTP `401` `ERR-VAL-006`、(b) は HTTP `403` `ERR-VAL-006`、(c)(d)(e) は HTTP `400` `ERR-VAL-006`、(f) は HTTP `404` `ERR-NOT-002` を返却し、状態ファイルを変更しないこと。
- [x] **AC-7:** Given `active_sessions` に死亡PIDセッション（非隔離・隔離済み各1件）および `in_progress_issues` にセッション不在ロックが存在する状態, When `GET /api/v1/environments` および `GET /api/v1/overview` を呼び出す, Then 非隔離死亡PIDセッションに `is_pid_alive: false`, `is_stale: true`, `cleanable_by_default: true`, `stale_reason: "pid_not_alive"` が付与され、隔離済み死亡PIDセッションに `is_stale: true`, `cleanable_by_default: false` が付与され、`in_progress_locks` にセッション不在ロックが `is_stale: true`, `cleanable_by_default: true`, `stale_reason: "no_active_session"` で返却され、`environments.summary` と `overview.sandbox_summary` に `stale_session_count`, `quarantined_stale_count`, `orphan_lock_count` が実測値と一致して返却され、該当 `overview.issue_cards[]` に `is_stale: true` が付与されること。
- [x] **AC-8:** Given 監視GUI（`gui/index.html`, `gui/app.js`, `gui/styles.css`）の実装一式, When 静的整合テストおよび実ブラウザ動作確認で `SCR-010`（環境監視詳細ドロワー）と `SCR-008`（コックピット）を検証する, Then 静的整合テストで新API 2経路・`in_progress_locks` 描画・インライン確認ダイアログ（`window.confirm` 不使用）・「スタール（プロセス不在）」バッジ文言・`repo_id` 連携が検証され、ブラウザ実操作で確認ダイアログ経由の実行と即時再描画が確認できること。
- [x] **AC-9:** Given 本PBIの全変更完了状態, When Dockerコンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_autonomous_ops_gui.py"`（および関連テスト）、および `verify_rtm.py` を実行する, Then すべて終了コード `0` で合格し、変更箇所のQ-09衛生違反（個人実名・ホスト絶対パス・秘密鍵・ハングル文字）が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-014`（24H365D運用監視GUI・環境監視・状態同期）
  - `EXT-AUT-001`（`GET /api/v1/overview`）、`EXT-AUT-003`（環境監視・隔離API）および新規外部I/F（`B2-Arch` で確定）
  - `DAT-TYP-012`, `DAT-TYP-013`, `DAT-TYP-015`（`docs/03_detail_design/06_data_structure_specification.md`）
  - `SCR-008`, `SCR-010`（`docs/03_detail_design/07_screen_specification.md`）
  - `scripts/autonomous_gui_server.py`（`resolve_session_liveness_pid` を L58-79 のimportへ追加。既存 `GET /api/v1/overview` L2260-2287/L2523-2530、`GET /api/v1/environments` L4326-4420［`cfg["repositories"][0]` 固定参照を是正］、`POST /api/v1/environments/{session_id}/quarantine` L4423-4509、`notify_sse_subscribers` L210、`handle_gui_http_request` 認証/Origin検証 L4033-4078、`_STACK_ACTION_LOCK` L195）
  - `gui/index.html`（`SCR-008-C04` L102-115、`SCR-010` L294-373）、`gui/app.js`（`loadAndRenderEnvironmentsDrawer` L1482-1610、`overview` 描画 L2387-2391）、`gui/styles.css`
- **DB/外部IF変更の有無:** DBなし（`daemon_state.json` スキーマへの新規必須キー追加なし、既存 `sandbox_events`・`active_sessions`・`in_progress_issues` のみ操作）。外部HTTP API 2本追加（`POST /api/v1/state/cleanup-stale`, `POST /api/v1/state/in-progress/{issue_number}/release`）および `GET /api/v1/environments`・`GET /api/v1/overview` への後方互換フィールド追加あり。
- **独立レビュー切り出し候補（別PBI）:**
  - `SHOULD-1`: `scripts/autonomous_gui_server.py` L4038 の Bearer 認証判定を `raw_path` からデコード済み `req_path` へ統一（セキュリティ強化）。
  - `SHOULD-4`: GUIサーバーと常駐デーモンプロセス間のクロスプロセスファイルロック検討（同時書込 lost update 対策）。
- **曖昧さ4分類の整理:**
  - **【未定義】** `cleanup-stale` 時の隔離済み死亡PIDセッションの扱い、`in_progress_issues` のセッション不在ロックの扱い、生存PIDあり時の `force` 解除可否、不在Issue番号・超過 `reason`・隔離残存 `NO_OP` の挙動 → 上記 2.1 に全件明文化し、設計トレードオフ項目は下記 `HUMAN-CHECK` として切り出し。
  - **【多義】** 「孤立セッション」の範囲（`pid_not_alive` のみか `invalid_pid` を含むか）→ 既存 `recover_stale_active_sessions` と一致させ、両方（`pid_not_alive` および `invalid_pid`）を対象とする。
  - **【暗黙】** マルチリポジトリ環境での対象状態ファイル特定 → 明示 `repo_id` 検証を必須とし、`resolve_active_repository_config` の先頭有効リポジトリ暗黙フォールバックによる誤ファイル操作を防止する。
  - **【矛盾】** `scripts/autonomous_daemon.py` の `recover_stale_active_sessions` は `sess.get("pid")` を直接参照するが、`is_running_session_alive` / `resolve_session_liveness_pid` は `pid_kind` と `worker_pid` 優先ルールを使う → 本新機能では PBI-076 で導入されたSSOT関数 `is_running_session_alive` / `resolve_session_liveness_pid` を採用し、判定基準を統一する。
- **人間確認事項の確定結果 (`HUMAN-CHECK`):**
  - **HC-81-01（`cleanup-stale` における隔離済みセッションの既定動作）→ 【確定: 案A】**
    - 既定 `include_quarantined: false` で監査証跡を保護し、UIチェックボックスおよび明示オプション `include_quarantined: true` 指定時のみ死亡/無効PIDの隔離済み・非 `RUNNING` セッションを削除する。
  - **HC-81-02（生存中PIDが存在するIssueのロック解除時の `force` オプション要否）→ 【確定: 案B】**
    - `force` オプション自体を設けず、生存中PIDが紐づく間は常に HTTP `409`（`ERR-VAL-007`）で拒否する Fail-Closed 設計とする（プロセス停止または隔離後に解除する）。
  - **HC-81-03（`cleanup-stale` における `confirmed: true` の必須化）→ 【確定: 案A】**
    - APIレベルでも `confirmed: true` を必須とし、未指定・`false`・非 `bool` は HTTP `400`（`ERR-VAL-006`）で拒否する（`EXT-AUT-007` と契約統一）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-014-AC29`（親要件: `REQ-FNC-014`）
- **追加・更新した設計書/モジュールID:** `EXT-AUT-008`（Stage B-2）、`MOD-AUT-002`（`INT-AUT-218`〜`221`, `FN-AUT-218`〜`221`, `DAT-TYP-012`/`013`/`015`/`028`, `SCR-008`/`SCR-010`）（Stage B-3）
- **追加・更新したテストID:** `TEST-ST-068`（Stage B-1）、`TEST-IT-055`（Stage B-2）、`TEST-UT-073`（Stage B-3）
- **Stage B 最終独立レビュー（`ROLE-QA`）:** `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD`: 2件［バックログ切り出し推奨: `SHOULD-R2-1` `gui/app.js` 新規4関数の個別 `@spec` 整備、`SHOULD-R2-2` 既存隔離APIのマルチリポジトリ `repo_id` 状態ファイル解決対応］ / `NITS`: 1件）
