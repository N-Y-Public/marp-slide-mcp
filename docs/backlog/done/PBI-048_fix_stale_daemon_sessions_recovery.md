---
pbi_id: "PBI-048"
title: "デーモン起動時・サイクル開始時の終了済みPID孤立セッションおよびin_progress_issues自動回収"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [52]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-015", "REQ-NFR-001"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-025", "TEST-IT-021", "TEST-ST-033"]
---

# [PBI-048] デーモン起動時・サイクル開始時の終了済みPID孤立セッションおよびin_progress_issues自動回収

> 関連 GitHub Issue: [#52 - fix: デーモン起動時・サイクル開始時に終了済みPIDの孤立セッションとin_progress_issuesを自動回収する](https://github.com/N-Y-Public/marp-slide-mcp/issues/52)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 処理途中の異常終了や端末再起動後に、終了済み作業の記録が残留して次案件へ進めなくなる停止状態が発生していた。

### 作業内容
- 起動時および監視開始時に記録済みプロセスの生存を確認し、終了済みの孤立記録と進行枠を自動回収・記録する。

### 未対応時の影響・実害
- 毎回手動で状態記録を修復しないと開発が再開できず、無人運用が途絶える。

### 実施による効果
- 障害や再起動後も自動的に健全状態へ復旧し、連続自律運用の耐障害性が向上する。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモン（`scripts/autonomous_daemon.py`）および運用監視 GUI（`scripts/daemon_process_manager.py` / `scripts/autonomous_gui_server.py`）を運用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** デーモン起動時（`run_master_orchestrator_daemon()`）および各監視サイクル開始時（`execute_master_daemon_cycle()`）に、`docs/reports/daemon_state.json` の `active_sessions` に記録された各セッションの `pid` について OS 上の生存確認を実施し、終了済み PID または不正 PID の孤立セッションを除去して紐づく Issue 番号を `in_progress_issues` から自動解放し、リアルタイムログおよび監査履歴へ記録したい
- **なぜなら (So that):** タスク実行中にデーモンの強制終了・クラッシュ・PC 再起動が発生した場合でも、次回起動時およびサイクル開始時に孤立セッションが自動回収され、`CONCURRENCY_LIMIT_REACHED` による恒久デッドロックを解消して次の Issue へ自律遷移できるため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - `scripts/autonomous_daemon.py` は各工程遷移時に `save_daemon_state_checkpoint()`（`FN-AUT-106`）で `docs/reports/daemon_state.json` へ `in_progress_issues` と `active_sessions`（`pid` 付き、`runtime_state: "RUNNING"`）を書き込む。
   - 強制終了・クラッシュ・PC 再起動でデーモンが中断された場合、完了時・失敗時のクリア処理を通過できないため、終了済み PID のエントリが `daemon_state.json` に残留する。
   - 次回起動時（`run_master_orchestrator_daemon()`, `FN-AUT-007`）およびサイクル開始時（`execute_master_daemon_cycle()`, `FN-AUT-039`）に `active_sessions` の PID 生存確認と孤立セッション回収が実行されないため、既に終了したセッションが永続的に `RUNNING` 扱いとなる。
2. **実害:**
   - 既定の並行上限（`max_concurrent_issues=1`）が死亡セッションの Issue 番号で占有され続け、`[Step 4/9: 着手Issue選定] 状態=CONCURRENCY_LIMIT_REACHED` で待機し続けて他のオープン Issue へ進めなくなる。
3. **どう直すか（対応方針）:**
   - ① 循環インポートを回避するため、Windows（Win32 API `OpenProcess(0x1000)` ＋ `GetExitCodeProcess` == `STILL_ACTIVE (259)` ＋ `CloseHandle`）と POSIX（`os.kill(pid, 0)`、`ProcessLookupError`/`OSError` は `False`、`PermissionError` は `True`）の両方に対応する共通 PID 生存確認関数 `is_pid_alive(pid: int) -> bool` を最下層モジュール `scripts/sandbox_monitor.py`（`PRG-AUT-005`）へ配置し、`scripts/daemon_process_manager.py`（`PRG-AUT-007`）の `_DaemonProcessRegistry.is_pid_alive()` から委譲する（`0` 以下・`bool`・整数変換不能値は `False`）。
   - ② `scripts/autonomous_daemon.py`（`PRG-AUT-003`）へ孤立セッション自動回収関数 `recover_stale_active_sessions()` を新設し、`run_master_orchestrator_daemon()` の状態読込・正規化直後（初回サイクル開始前）および `execute_master_daemon_cycle()` の並行上限判定前の両方で呼び出す。単体テスト向けに `pid_alive_fn: Optional[Callable[[int], bool]] = None` による差し替えを可能とする。
   - ③ `quarantined == True` または `runtime_state` が `"RUNNING"` 以外のセッション、および `active_sessions` に対応エントリを持たない `in_progress_issues` エントリ（手動設定および既存並行上限テストの `{"in_progress_issues": [99]}`）は誤回収せず維持し、既存動作との後方互換を 100% 保つ。
   - ④ 1 件以上回収した場合のみ、`last_updated_at_jst` 更新、`state["sandbox_events"]` への監査イベント追記、`_emit_daemon_log()` によるリアルタイムログ出力、および `_atomic_write_json()` による原子的保存を実行する（0 件時は書込・追記を行わない冪等動作）。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 共通 PID 生存確認関数 `is_pid_alive()` の共通モジュール化（`scripts/sandbox_monitor.py` / `scripts/daemon_process_manager.py`）:**
  - `scripts/sandbox_monitor.py`（`PRG-AUT-005`）へ `is_pid_alive(pid: Any) -> bool` を実装する。
  - 入力検証: `isinstance(pid, bool)` の場合、整数変換に失敗する場合、または変換後 `int(pid) <= 0` の場合は `False` を返す。
  - Windows 環境（`os.name == "nt"`）: `ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))` でハンドルを取得し、`GetExitCodeProcess` の結果が `259`（`STILL_ACTIVE`）の場合のみ `True` を返し、`finally` で必ず `CloseHandle` を呼び出す。ハンドル取得失敗または終了コード取得失敗時は `False` を返す。
  - POSIX 環境: `os.kill(int(pid), 0)` を実行し、例外なしは `True`、`PermissionError` は `True`、`ProcessLookupError` およびその他の `OSError` は `False` を返す。
  - `scripts/daemon_process_manager.py`（`PRG-AUT-007`）の `_DaemonProcessRegistry.is_pid_alive(self, pid: int) -> bool` は `sandbox_monitor.is_pid_alive(pid)` へ委譲する（既存の引数・戻り値契約を維持）。
- **2. 孤立セッション自動回収関数 `recover_stale_active_sessions()` の新設（`scripts/autonomous_daemon.py`）:**
  - `scripts/autonomous_daemon.py`（`PRG-AUT-003`）へ `recover_stale_active_sessions()` を実装し、`trigger`（`"startup"` または `"cycle_start"`）、`state_json_path`、`now_jst`、`pid_alive_fn`、`verbose`、`cycle_number`、`max_audit_events`（既定 200）を受け取る。
  - 判定・回収ルール:
    - `sess.get("quarantined")` が `True`、または `str(sess.get("runtime_state") or "RUNNING").strip().upper() != "RUNNING"`（例: `"QUARANTINED"`, `"IDLE"`）のセッションは、隔離・監査状態保護のため回収対象外としてそのまま `active_sessions` に保持する。
    - 非隔離かつ `runtime_state` が `"RUNNING"`（未設定時は `"RUNNING"` 扱い）のセッションについて、`pid` 値を検査する。
      - `pid` が未設定、`None`、`bool` 型、整数変換不能、または `0` 以下の場合は孤立セッション（`process_note = "invalid_pid"`）として回収する。
      - `pid` が正の整数であり、`(pid_alive_fn or is_pid_alive)(pid)` が `False` を返す場合は孤立セッション（`process_note = "pid_not_alive"`）として回収する。
      - `(pid_alive_fn or is_pid_alive)(pid)` が `True` を返す場合は生存中セッションとして `active_sessions` に保持する。
    - 除去した孤立セッションに紐づく正の整数 `issue_number` について、除去後の `active_sessions` 内に同一 `issue_number` を持つ生存中 `RUNNING` セッション（非隔離かつ `runtime_state == "RUNNING"`）が 1 件も残っていない場合のみ、`in_progress_issues` から当該 Issue 番号を解放する。同一 Issue に生存中セッションが残存する場合は `in_progress_issues` を保持する。
    - `active_sessions` に対応エントリが存在しない `in_progress_issues` の Issue 番号は回収対象外として維持する。
- **3. ログ出力・監査履歴記録・原子的保存の仕様:**
  - 回収件数が 0 件の場合は `state` の内容（`last_updated_at_jst`, `sandbox_events`）を変更せず、ファイル書き込みも実行しない（冪等性保証）。
  - 1 件以上回収した場合のみ以下を実行する:
    - `curr_state["last_updated_at_jst"]` を現在 JST 時刻（`isoformat(timespec="seconds")`）へ更新する。
    - 各回収セッションについて、`curr_state["sandbox_events"]` へ以下の監査イベントを追記し、`max_audit_events`（既定 200 件、設定値 `sandbox_monitor.max_audit_events` 参照）以内に切り詰める:
      - `timestamp_jst`: JST ISO8601 秒単位文字列
      - `session_id`: 対象セッション ID
      - `repo_id`: 対象リポジトリ ID
      - `issue_number`: 対象 Issue 番号（整数）
      - `error_code`: `"NONE"`
      - `action`: `"STALE_SESSION_RECOVERED"`
      - `process_note`: `"pid_not_alive"` または `"invalid_pid"`
      - `detail`: `mask_sensitive_text()` を適用したトリガー（`startup` / `cycle_start`）、対象 PID、解放 Issue 情報（ホスト固有絶対パス非露出）
    - `_emit_daemon_log()` を呼び出し、トリガー種別（起動時 / サイクル開始時）、回収セッション ID、PID、および解放された Issue 番号をリアルタイムログ（標準エラー出力）へ出力する。
    - `state_json_path is not None` の場合、`_atomic_write_json(state_json_path, sanitize_payload(curr_state))` により状態を原子的に永続化する。
- **4. 起動時およびサイクル開始時の組み込み:**
  - `run_master_orchestrator_daemon()`（`FN-AUT-007`）において、起動直後の `state = normalize_daemon_state(loaded_state)` 直後（`while` ループ開始前）に `recover_stale_active_sessions(..., trigger="startup", state_json_path=state_json_path, pid_alive_fn=pid_alive_fn, verbose=verbose)` を呼び出す。
  - `execute_master_daemon_cycle()`（`FN-AUT-039`）において、並行上限判定（`in_progress_set` の構築・`max_concurrent` チェック）の直前に `recover_stale_active_sessions(..., trigger="cycle_start", state_json_path=state_json_path, now_jst=cycle_dt, pid_alive_fn=pid_alive_fn, verbose=verbose, cycle_number=cycle_number)` を呼び出す。
  - 両関数の既存シグネチャとの後方互換を保つため、`pid_alive_fn: Optional[Callable[[int], bool]] = None` は末尾の任意キーワード引数として追加する。
- **5. 設計図書・回帰テスト・RTM の差分更新（Stage B 実施対象）:**
  - 要件定義書・詳細設計書（`01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`）・テスト仕様書/成績書・RTM を差分更新し、`tests/test_autonomous_dev_system.py` および `tests/test_gui_desktop_launcher_and_daemon_control.py` へ回帰テストを追加する。

### 2.2 やらないこと (Out of Scope)
- OS 上で生存中の外部プロセスに対する `SIGTERM` / `SIGKILL` 強制終了処理の追加。
- `scripts/daemon_process_manager.py` の `daemon.pid.json` / `daemon.stop.signal` による二重起動排他・停止シグナル仕様の変更（`is_pid_alive()` の共通関数への委譲のみ実施）。
- `scripts/autonomous_gui_server.py` の `QUARANTINED` 隔離ロジック・`sandbox_events` UI 構造の変更、および GUI フロントエンド（`gui/`）の変更。
- MCP サーバー本体（`src/index.ts`）、PPTX コンバーター（`pptx_converter/`）、Marp テーマ（`themes/`）の変更。
- 新規外部パッケージの導入（Python 標準ライブラリのみを使用する）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. `active_sessions` 内の非隔離 `RUNNING` セッションで `pid` フィールド欠落・`None`・`bool`・整数変換不能値・`0` 以下が記録されていた場合の扱いは、正常な OS プロセスとして生存確認不能であるため `process_note="invalid_pid"` として孤立セッション回収対象に含める仕様へ確定する。
  2. 回収時の監査履歴記録先は、`daemon_state.json` 内の既存配列 `sandbox_events`（`action: "STALE_SESSION_RECOVERED"`, `error_code: "NONE"`, 保持上限は `sandbox_monitor.max_audit_events` 既定 200 件）とし、回収 0 件時はイベント追加およびファイル保存を実行しない仕様へ確定する。
- **【多義】**:
  - Issue #52 本文の「自プロセス以外の終了済み PID」という記述は、デーモン再起動後（あるいはサイクル中）に過去の終了済みプロセス PID が `active_sessions` に残留しているケースを指す。判定基準は `pid_alive_fn(pid) == False`（および不正 PID）の一意な生存判定とし、`pid_alive_fn(pid) == True` を返す生存プロセス（単体テストで `os.getpid()` を生存プロセス模擬に用いるケースを含む）は誤回収せず維持する。
- **【暗黙】**:
  1. `scripts/autonomous_daemon.py` と `scripts/daemon_process_manager.py` 間の循環インポート（`daemon_process_manager.py` がトップレベルで `autonomous_daemon` をインポート済み）を防止するため、共通関数 `is_pid_alive()` は下層モジュール `scripts/sandbox_monitor.py` へ配置して `daemon_process_manager.py` から委譲する。
  2. `quarantine_escaped_worker()` が記録した `QUARANTINED` 隔離済みセッションは強制停止後の監査・再審査解除対象として残置されるため、回収対象外とする。
  3. 同一 Issue 番号に対して複数のセッションが存在し、一方が死亡 PID でも別セッションが生存中 `RUNNING` である場合は、`in_progress_issues` から当該 Issue 番号を解放しない。
- **【矛盾】**:
  - 既存の単体テスト（`tests/test_autonomous_dev_system.py` の `busy_state = {"in_progress_issues": [99]}`）は `active_sessions` を持たずに `in_progress_issues` のみで `CONCURRENCY_LIMIT_REACHED` を検証している。この既存仕様との矛盾を回避するため、孤立セッション回収により解放する Issue 番号は「除去された孤立セッションに紐づく Issue 番号（かつ残存する生存中 `RUNNING` セッションが存在しないもの）」に限定し、`active_sessions` 未紐付けの `in_progress_issues` は保持する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/sandbox_monitor.py` に共通関数 `is_pid_alive()` が実装され、`scripts/daemon_process_manager.py` の `_DaemonProcessRegistry.is_pid_alive()` が同関数へ委譲している状態, When 自プロセス PID（`os.getpid()`）、OS 上に存在しない終了済み PID、および `0` 以下の整数・`None`・`bool` 値で両関数を呼び出したとき, Then 循環インポートが発生せず、自プロセス PID では両関数とも `True` を返し、終了済み PID および不正 PID では両関数とも `False` を返すこと。
- [x] **AC-2:** Given `daemon_state.json` に終了済み PID を持つ `RUNNING` 状態の孤立セッション（例: Issue #41）および `in_progress_issues: [41]` が残留し、新規のオープン Issue がキューに存在する状態, When `run_master_orchestrator_daemon()` を起動したとき, Then 初回サイクル実行前の起動時回収処理によって孤立セッションが `active_sessions` から除去され、Issue #41 が `in_progress_issues` から解放されて `daemon_state.json` へ原子的保存され、`CONCURRENCY_LIMIT_REACHED` で停止せずに新規オープン Issue へ着手できること。
- [x] **AC-3:** Given `execute_master_daemon_cycle()` の呼び出し時点で、`active_sessions` に終了済み PID または不正 PID（`None`・`0` 以下）の `RUNNING` セッションと対応する `in_progress_issues` が含まれる状態, When `execute_master_daemon_cycle()` を実行したとき, Then 並行上限判定前に孤立セッションの除去・紐づく Issue 番号の解放・`state_json_path` への原子的保存が完了し、回収セッション ID・PID・解放 Issue 番号がリアルタイムログおよび `state["sandbox_events"]`（`action: "STALE_SESSION_RECOVERED"`, `process_note: "pid_not_alive"` または `"invalid_pid"`）へホスト固有絶対パス非露出で記録されること。
- [x] **AC-4:** Given `state` 内に生存中 PID の `RUNNING` セッション、`quarantined: True` かつ `runtime_state: "QUARANTINED"` の隔離済みセッション、および `active_sessions` に対応セッションを持たない `in_progress_issues` エントリ（例: `[99]`）が混在する状態, When 孤立セッション回収処理および `execute_master_daemon_cycle()` を実行したとき, Then 生存中セッション・隔離済みセッション・`active_sessions` 未紐付けの `in_progress_issues` は誤回収されずに保持され、並行上限到達時は従来通り `CONCURRENCY_LIMIT_REACHED` を返すこと。
- [x] **AC-5:** Given 孤立セッションが 0 件の状態、および同一 Issue 番号に対して生存中 PID セッションと終了済み PID セッションの 2 件が併存する状態, When それぞれの状態で `recover_stale_active_sessions()` を実行したとき, Then 0 件時は `sandbox_events` 追記および状態ファイル書き込みを行わない冪等動作となり、併存時は終了済み PID セッションのみが除去されて同一 Issue の `in_progress_issues` エントリが誤解放されないこと。
- [x] **AC-6:** Given `PBI-048` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、全テスト合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-015`, `REQ-NFR-001` / `MOD-AUT-001`（`PRG-AUT-003`: `FN-AUT-007`, `FN-AUT-039`, `FN-AUT-106`）、`MOD-AUT-002`（`PRG-AUT-005`、`PRG-AUT-007`: `FN-AUT-089`〜`FN-AUT-091`）
- **変更対象ファイル候補（Stage B）:** `scripts/sandbox_monitor.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_daemon.py`, `tests/test_autonomous_dev_system.py`, `tests/test_gui_desktop_launcher_and_daemon_control.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/03_detail_design/01_software_structure_design.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** 外部 CLI 引数・REST/SSE API・`daemon_state.json` スキーマ構造の後方互換を 100% 維持。既存 `sandbox_events` 配列へ `action: "STALE_SESSION_RECOVERED"` イベントを追加記録するのみ。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC15` 追加）, `REQ-FNC-015`, `REQ-NFR-001`（拡充）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `PRG-AUT-003`, `PRG-AUT-005`, `PRG-AUT-007`, `FN-AUT-007`, `FN-AUT-039`, `FN-AUT-089`, `FN-AUT-141`, `FN-AUT-142`（`INT-AUT-003`, `INT-AUT-038`, `INT-AUT-089`, `INT-AUT-141`, `INT-AUT-142`）
- **追加・更新したテストID:** `TEST-UT-025` (`TRS-UT-025-R01`), `TEST-IT-021` (`TRS-IT-021-R01`), `TEST-ST-033` (`TRS-ST-033-R01`)
- **実施記録:** Stage A `[A-Plan]` 独立レビュー PASS・人間承認受領 → Stage B `[B1-Req]`〜`[B4-Impl]`（`is_pid_alive` の `sandbox_monitor.py` 共通化・`daemon_process_manager.py` 委譲・`recover_stale_active_sessions` の起動時・サイクル開始時組み込み）→ `[B5-Test]`（`TEST-UT-025`, `TEST-IT-021`, `TEST-ST-033` 実装・テスト仕様書/成績書更新）→ `[B6-RTM]`（RTM 更新・`done/` 移動・`verify_rtm.py` 検証）完了。
