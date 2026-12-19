---
pbi_id: "PBI-065"
title: "プロセス生存管理（daemon.pid.jsonとactive_sessions[].pid）のSSOT統一および自動隔離誤殺・二重起動防止"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [71]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015", "REQ-NFR-001"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-053", "TEST-IT-040", "TEST-UT-048", "TEST-UT-049"]
---

# [PBI-065] プロセス生存管理（daemon.pid.jsonとactive_sessions[].pid）のSSOT統一および自動隔離誤殺・二重起動防止

> 関連 GitHub Issue: [#71 - fix: プロセス生存管理(daemon.pid.jsonとactive_sessions[].pid)のSSOT不在による自動隔離でのデーモン本体誤殺および二重起動バグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/71)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 夜間や休日に自動開発を回し続ける本体プログラムと、その様子を監視する画面のあいだで、稼働中プログラムの識別番号をどこに記録して誰が管理するかという唯一の情報源が分断されたまま運用されています。
- 作業工程の進捗記録には、実際に作業を行う子プログラムの番号ではなく自動開発本体自身の番号がそのまま書き込まれており、監視側が安全違反を検知して作業を止める際に、子プログラムではなく自動開発本体を誤って停止・終了させてしまう不具合が発生しています。
- また、管理画面を経由せず端末のコマンドから自動開発本体を直接起動したときは、稼働中であることを示す管理用ファイルが作成されないため、画面側が「停止中」と誤認して 2 台目を起動できてしまう問題も起きています。

### 作業内容
- 自動開発本体の稼働番号を管理する仕組みを下層の共通機能へ一本化し、管理画面から起動した場合でもコマンドから直接起動した場合でも、同じ稼働管理ファイルを読み書きして稼働状態の把握と二重起動の防止を行えるようにします。
- 各作業記録には「自動開発本体の番号」と「実際に起動された子プログラムの番号」および実行種別の区別を明確に保持し、外部子プログラムが起動された場合はその子プログラムの番号を即時記録する形へ改めます。
- 監視側の自動隔離および手動隔離では、稼働管理ファイルや区別情報を参照して自動開発本体に対する停止指示や強制終了を禁止し、問題のある子プログラムのみを安全に停止して状態隔離できるようにします。

### 未対応時の影響・実害
- 安全監視機能が本来守るべき自動開発本体を自ら終了させてしまい、他の待機中課題の自動処理や定時レポート生成が意図せず中断されます。
- コマンドから直接起動した自動開発本体が画面から見えず二重起動を許してしまうため、同じ課題への重複着手や状態ファイルの競合破損を招く危険があります。

### 実施による効果
- どの起動経路から自動開発を開始しても単一の稼働管理ファイルを正本として稼働状況が正確に共有され、二重起動と監視表示の食い違いを根本から防止できます。
- 安全違反の検知時にも親である自動開発本体を誤って終了させることなく、問題の作業だけを確実に停止・隔離して安定した連続稼働を維持できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモン（CLI 直接起動・GUI 起動の両経路）および運用監視 GUI（`SCR-010` / `SCR-012` / `SCR-013`）を運用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):**
  1. デーモン自身のプロセス生存・排他ロック管理（`daemon.pid.json`）を単一モジュール（Single Source of Truth: SSOT）へ統一し、CLI 起動（`autonomous_daemon.py` / `autonomous_dev_loop.py run-daemon`）および GUI 起動（`start_managed_daemon()`）の双方で共通の稼働検知・二重起動防止（`[ERR-VAL-007]`）・終了時クリーンアップを実施したい
  2. `daemon_state.json` の `active_sessions[]` に「親デーモン PID（`daemon_pid`）」「実行中ワーカーサブプロセス PID（`worker_pid`）」「PID 種別（`pid_kind`: `"worker_subprocess"` または `"daemon_in_process"`）」を明確に分離記録し、外部ワーカーサブプロセス起動時は実際の子プロセス PID を `active_sessions[].pid` へ記録したい
  3. 境界逸脱（`ESCAPE_DETECTED`）検知時の自動隔離および手動隔離において、親デーモン本体への `stop_managed_daemon()` 呼び出しと `SIGTERM` 送出を完全に遮断し、外部ワーカーサブプロセスのみを安全に停止・隔離したい
- **なぜなら (So that):** 自動隔離が作動した際に稼働中の親デーモン本体が誤殺されて自律ループ・定時レポートが停止する重大障害と、CLI 直接起動中デーモンに対する GUI からの不可視・二重起動および `CHK-01` テレメトリ不整合を根絶するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **デーモン PID ロック管理（`daemon.pid.json`）の SSOT 統一（`scripts/sandbox_monitor.py` / `scripts/daemon_process_manager.py` / `scripts/autonomous_daemon.py`）:**
   - 循環インポート（`daemon_process_manager.py` がトップレベルで `autonomous_daemon.py` をインポートしている構造）を回避するため、下層共通モジュール `scripts/sandbox_monitor.py` へ `daemon.pid.json` 用の SSOT ヘルパー群（パス解決・読込・排他取得・自己所有確認付き解放）を配置する。
   - `daemon_process_manager.py` の `_DaemonProcessRegistry`（`pid_lock_path`, `stop_signal_path`, `read_pid_lock`, `cleanup_stale_files`）および `start_managed_daemon` / `stop_managed_daemon` / `get_daemon_runtime_status` は、`scripts/sandbox_monitor.py` の共通 SSOT ヘルパーを呼び出して単一規約で動作する。
   - `run_master_orchestrator_daemon()`（`autonomous_daemon.py` および `autonomous_dev_loop.py run-daemon` 経由の双方）は、起動直後（設定検証・状態パス解決直後）に共通 SSOT ヘルパーで `daemon.pid.json` を検査・取得する:
     - 既存の `daemon.pid.json` に別プロセス（`existing_pid != os.getpid()`）かつ生存中（`is_pid_alive(existing_pid) == True`）の PID が記録されている場合は、二重起動を拒否して `RuntimeError("[ERR-VAL-007] ...")` を送出する（`autonomous_daemon.py` の `main()` および `autonomous_dev_loop.py` の `run-daemon` 双方で `ValueError` / `RuntimeError` を捕捉し、`daemon.pid.json` を上書きせず非ゼロ終了コード `2` で安全終了する）。
   - `daemon.pid.json` 読込時は `bool` 型（Python 上で `int` サブクラスとなる `True`/`False`）および `<= 0` を厳格除外し、正整数 `int` のみ有効 PID として受理する。
     - 既存の `daemon.pid.json` が自己 PID と一致する場合（GUI の `start_managed_daemon()` が親側から子 PID を先行書込した直後に子プロセス側が起動したケース）は、既存の `managed_by_gui: True` および `options` メタデータを保持したまま自己所有ロックとして正常続行する。
     - ロック不在または死滅 PID（`is_pid_alive(existing_pid) == False`）の場合は、古いロック・停止シグナルを掃除した上で `pid: os.getpid()`, `started_at_jst`, `managed_by_gui: False`, `execution_mode`, `options`（`agent_provider`, `model_name`, `thinking_level`, `poll_interval_seconds`, `max_concurrent_issues`, `simulate_workers`, `fetch_github`, `github_repo`, `branch_strategy`）, `stop_requested_at_jst: ""` を `daemon.pid.json` へ原子的に書き込む。
     - `run_master_orchestrator_daemon()` の `try ... finally` 終了時処理において、`daemon.pid.json` 内の `pid == os.getpid()` である場合のみ当該ロックファイル（および停止シグナルファイル）を自己所有確認付きで安全解放する（他プロセス所有ロックの誤削除を禁止）。
     - GUI 側（`get_daemon_runtime_status` / `start_managed_daemon` / `stop_managed_daemon`）および `raw_telemetry_collector.py`（`CHK-01`）は、CLI 起動中デーモンが書き込んだ `daemon.pid.json` をそのまま読み取り、`RUNNING` 表示・`ERR-VAL-007` 二重起動拒否・グレースフル停止・`CHK-01` 整合（`MATCH` / `--simulate-workers` 時 `WARN`）を実現する。

2. **`active_sessions[]` における親デーモン PID とワーカーサブプロセス PID の分離および実子プロセス PID 記録（`scripts/autonomous_daemon.py`）:**
   - `save_daemon_state_checkpoint()` のセッションレコードに以下を明確に記録する（既存フィールドとの後方互換を維持）:
     - `daemon_pid`: 親デーモン自身の OS プロセス ID（`int(os.getpid())`、明示引数があればその値）
     - `worker_pid`: 実際に起動された外部ワーカーサブプロセスの PID（正整数、同一プロセス内処理および起動前チェックポイント時は `None`）
     - `pid_kind`: `"worker_subprocess"`（外部ワーカーサブプロセス実行中）または `"daemon_in_process"`（シミュレーション・テスト注入ランナー・HTTP 直接実行・`review_gate`・`dod` 等の同一プロセス内処理）
     - `pid`: `pid_kind == "worker_subprocess"` 時は `worker_pid`、`pid_kind == "daemon_in_process"` 時は `daemon_pid`（既存の `recover_stale_active_sessions()` および `TEST-ST-023` が要求する正整数生存確認契約を破壊せず互換維持するため）。
   - `execute_stateless_worker_stage()` における外部サブプロセス起動は、既存の `subprocess.run` モックを使う単体テスト（`patch("autonomous_daemon.subprocess.run", ...)`）との互換性を保ちつつ、通常実行時は `subprocess.Popen`（`stdout=PIPE, stderr=PIPE`）＋ `on_process_started` コールバックで起動直後の実子プロセス `proc.pid` を取得し、`communicate()` による完了待機中に `save_daemon_state_checkpoint(..., pid=proc.pid, worker_pid=proc.pid, daemon_pid=os.getpid(), pid_kind="worker_subprocess")` で `daemon_state.json` および監査台帳（`raw_command_audit.jsonl`）へ実際の子プロセス PID を即時記録する（`on_process_started` 内で例外が発生した場合も `proc.communicate()` による終了回収をスキップせずプロセスリークを防止し、また分割実行モードの `execute_b5_test_self_debug_loop()` 経由 `stage_b5_test` 呼び出しへも `on_process_started` を伝播する）。

3. **自動隔離および手動隔離時の親デーモン本体誤殺の完全防止（`scripts/autonomous_gui_server.py` / `scripts/sandbox_monitor.py`）:**
   - `_evaluate_sessions_with_auto_quarantine()`（`autonomous_gui_server.py`）および手動隔離エンドポイント `POST /api/v1/environments/{session_id}/quarantine` から以下を完全に撤廃・是正する:
     - `sess.get("pid")` 不在時に `runtime_daemon["pid"]` へフォールバックして親デーモンを `target_pid` とみなす処理を廃止する。
     - 自動隔離時の `stop_managed_daemon()` 呼び出しを完全に廃止し、親デーモン本体を停止させない。
     - 停止対象 PID の解決時は、`sess.get("pid_kind") == "daemon_in_process"` のセッションでは `target_pid = None`（プロセス終了スキップ）とし、`worker_pid` または `worker_subprocess` の `pid` が得られた場合でも、保護対象親 PID 集合（`os.getpid()`, `sess.get("daemon_pid")`, `daemon.pid.json` の `pid`, `runtime_daemon.get("pid")`）に一致する場合は `SIGTERM` 対象から除外する。
     - 手動隔離エンドポイント `POST /api/v1/environments/{session_id}/quarantine` では、リクエストに `pid` が渡された場合に厳密整数検証（`bool`・非整数文字列・`<= 0` を HTTP 400 `[ERR-VAL-006]` で拒否）を行い、未指定時は `curr_state["active_sessions"]` から対象セッションの `worker_pid`（`pid_kind == "worker_subprocess"` の場合のみ）を解決し、上記保護対象親 PID 集合 `protected_pids` を明示的に `quarantine_escaped_worker()` へ引き渡す。
   - `quarantine_escaped_worker()`（`sandbox_monitor.py`）自身にも防御的ガード（`protected_pids` 引数および `state_json_path` 隣接の `daemon.pid.json` 読込による親デーモン PID 自動保護）を追加し、親デーモン PID が渡された場合でも `os.kill` を絶対に呼ばず `process_note="skipped_daemon_pid"`（自己 PID 時は従来どおり `"skipped_self_pid"`）を返却して状態隔離・`sandbox_events` 記録のみを安全に完了する。
   - 本当に独立した外部ワーカーサブプロセス（`pid_kind == "worker_subprocess"` かつ保護対象親 PID 以外）が `ESCAPE_DETECTED` となった場合は、そのワーカー PID に対してのみ `SIGTERM` を送出し、親デーモン本体は稼働を継続する。

4. **設計図書・回帰テスト・RTM の差分更新（Stage B 実施対象）:**
   - 要件定義書・方式設計書・詳細設計書（`MOD-AUT-001` / `MOD-AUT-002`・`DAT-FIL-007` / `DAT-FIL-009` ファイル仕様）・テスト仕様書/成績書・RTM を差分更新し、パターン A（自動隔離時に親デーモンが生存しワーカーのみ停止・保護されること）およびパターン B（CLI 直接起動時の `daemon.pid.json` 書き込み・GUI からの稼働認識・二重起動 `ERR-VAL-007` 拒否・`CHK-01` 整合・終了後クリーンアップ）の回帰テストを追加する。

### 2.2 やらないこと (Out of Scope)
- 既存 MCP サーバー（`src/`）、Marp テーマ（`themes/`）、PPTX コンバーター（`pptx_converter/`）の変更。
- 24H365D デーモンの複数プロセス並行起動を許可するマルチデーモンアーキテクチャへの変更（1 リポジトリ／1 状態ファイルに対して稼働デーモンは常に単一とする）。
- OS プロセスツリー全体の再帰的強制キルや Docker コンテナ外プロセスの新規監視機構の追加。
- 新規 PyPI / NPM 外部パッケージの導入（Python 標準ライブラリのみを使用する）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】** 1. **同一プロセス内処理（シミュレーション・テスト注入ランナー・HTTP 直接接続・`dod`・`review_gate`）時の `active_sessions[].pid` の表現**:
  - 案A（採用・推奨）: `active_sessions[]` へ `pid_kind`（`"worker_subprocess"` / `"daemon_in_process"`）、`daemon_pid`、`worker_pid` を追加し、`daemon_in_process` 時は `worker_pid: None` としつつ `pid` には `daemon_pid`（正整数）を保持する。これにより `PBI-048` の `recover_stale_active_sessions()`（`pid` 不在を `invalid_pid` と判定してクラッシュ回収）および既存総合テスト `TEST-ST-023`（`dod` ステージで `isinstance(pid, int) and pid > 0` を検証）を破壊せずに完全両立できる。
  - 案B: 同一プロセス内処理時は `pid: None` とし、`recover_stale_active_sessions()` と既存テスト側を全面書き換えする（既存契約破壊のリスクが高いため不採用）。
- **【未定義】** 2. **CLI 起動と GUI 起動が `daemon.pid.json` へ書き込む際、既に別プロセスのデーモンが稼働中だった場合の CLI 側挙動**:
  - GUI 側（`start_managed_daemon`）と同様に、CLI 側（`run_master_orchestrator_daemon` / `autonomous_daemon.py main` / `autonomous_dev_loop.py run-daemon`）も `[ERR-VAL-007]` により二重起動を拒否して `RuntimeError` を送出し、`main()` は既存 `daemon.pid.json` を破壊せず終了コード `2` で停止する仕様へ確定する。
- **【暗黙】** 3. **GUI 経由起動（`start_managed_daemon`）で親側が子 PID を `daemon.pid.json` に先行登録した後、子プロセス側 `run_master_orchestrator_daemon()` が起動する際の所有権判定**:
  - `daemon.pid.json` 内の `pid == os.getpid()` の場合は「自分自身を親が先行登録した状態」と判定し、二重起動エラーとせず `managed_by_gui: True` と `options` を保持したまま続行する。終了時は `pid == os.getpid()` の場合のみクリーンアップする。
- **【暗黙】** 4. **既存テストにおける `autonomous_daemon.subprocess.run` モックとの共存**:
  - 既存の単体テスト（`tests/test_autonomous_dev_system.py`）が `patch("autonomous_daemon.subprocess.run", ...)` を使用してコマンド展開を検証している。外部ワーカーサブプロセス実行で `subprocess.Popen` を採用しつつ、`subprocess.run` がモック差し替えされている実行時は既存互換パスを経由することで既存テストの意図を損なわないよう配慮する。
- **【多義】** 5. **単一プロセス・単一状態ディレクトリ単位の排他範囲**:
  - `daemon.pid.json` は対象 `state_json_path` と同一親ディレクトリ（既定 `docs/reports/daemon.pid.json`）に配置し、テスト用一時ディレクトリや別 `state_json_path` 指定時でも相互干渉しない（既存 `_DaemonProcessRegistry.pid_lock_path` と完全同一）。
- **【矛盾】** 6. **`autonomous_gui_server.py` 従来の `runtime_daemon["pid"]` フォールバックおよび `stop_managed_daemon()` 呼び出し**:
  - 従来の自動隔離ロジックは「セッション PID が親デーモンまたは不在なら親デーモンごと停止する」挙動になっており Issue #71 の期待挙動と直接矛盾する。本修正で当該フォールバックと自動隔離内 `stop_managed_daemon()` 呼び出しを撤廃し、親デーモン保護を最優先とする。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 稼働中の親デーモン（`daemon.pid.json` に親 PID が記録されている状態）および `active_sessions[]` 内に `pid_kind: "daemon_in_process"` または `pid` が親デーモン PID と一致する未隔離セッション（境界逸脱 `ESCAPE_DETECTED` 状態）が存在し、`auto_quarantine_on_escape: true` である状態, When `_evaluate_sessions_with_auto_quarantine()` または `POST /api/v1/environments/{session_id}/quarantine` または `quarantine_escaped_worker()` を実行したとき, Then `stop_managed_daemon()` が 0 回であり、親デーモン PID に対して `os.kill(..., SIGTERM)` が 1 回も呼ばれず（`target_pid=None` スキップ時は `"no_pid"`、親デーモン PID 直接指定時は `"skipped_daemon_pid"`）、対象セッションの状態のみ `runtime_state: "QUARANTINED"`・`quarantined: true` へ隔離されて `daemon.pid.json` の親デーモンが稼働継続すること（また手動隔離 API へ `bool`・`<= 0`・非整数 `pid` を送信した場合は HTTP 400 `[ERR-VAL-006]` で拒否されること）。
- [x] **AC-2:** Given `active_sessions[]` 内に親デーモン PID（`daemon_pid`）とは異なる独立した外部ワーカーサブプロセス PID（`pid_kind: "worker_subprocess"`, `worker_pid != daemon_pid`）を持つ未隔離セッションが `ESCAPE_DETECTED` かつ `auto_quarantine_on_escape: true` である状態, When `_evaluate_sessions_with_auto_quarantine()` を実行したとき, Then `stop_managed_daemon()` は呼ばれずにワーカー PID に対してのみ `os.kill(worker_pid, SIGTERM)` が送出され、対象セッションが `QUARANTINED` へ遷移し、親デーモン自身は停止されないこと。
- [x] **AC-3:** Given `execute_stateless_worker_stage()` により外部サブプロセスとしてワーカーを起動する状態、および `dod` や `allow_builtin_fallback=True` 等の同一プロセス内処理を実行する状態, When `run_master_orchestrator_daemon()` / `execute_master_daemon_cycle()` を実行して `daemon_state.json` の `active_sessions[]` チェックポイントを観測したとき, Then 外部サブプロセス実行中は起動した実際の子プロセス PID が `pid`・`worker_pid` かつ `pid_kind: "worker_subprocess"`（`daemon_pid == os.getpid()`）として記録され、同一プロセス内処理時は `pid_kind: "daemon_in_process"`・`worker_pid: None`・`daemon_pid == os.getpid()`・`pid == os.getpid()` として区別記録されること。
- [x] **AC-4:** Given `daemon.pid.json` が存在しない（または死滅 PID が残存している）状態で、CLI 直接起動（`run_master_orchestrator_daemon()` / `autonomous_daemon.py main` / `autonomous_dev_loop.py run-daemon`）によりデーモンを起動する状態, When デーモンが稼働中（`max_iterations` 完了前）の時点で `get_daemon_runtime_status()`・`start_managed_daemon()`・`raw_telemetry_collector`（`CHK-01`）を実行したとき, Then `daemon.pid.json` に実 PID・`managed_by_gui: false`・`options`（`simulate_workers` 含む）が書き込まれており、`get_daemon_runtime_status()` が `running: true` / `state: "RUNNING"` を返し、GUI 側 `start_managed_daemon()` および別 CLI プロセスからの 2 台目起動が `[ERR-VAL-007]` で拒否され、さらにデーモン正常終了後に `daemon.pid.json` が自己所有確認付きでクリーンアップされること。
- [x] **AC-5:** Given GUI 側の `start_managed_daemon()` が子プロセス PID を `daemon.pid.json` に `managed_by_gui: true` で先行登録した直後に、その子プロセス内で `run_master_orchestrator_daemon()` が起動する状態, When 子プロセスが起動して 1 サイクルを実行し終了したとき, Then 子プロセス自身を二重起動と誤認してエラー終了せず、`managed_by_gui: true` メタデータを保持したまま正常動作し、終了時に自己所有ロックを安全に解放すること。
- [x] **AC-6:** Given PBI-065 の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー 0 件・全テスト合格・RTM 断絶 0 件・Q-09 ホスト絶対パス／PII／ハングル文字混入 0 件）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-015`, `REQ-FNC-016`, `REQ-NFR-001`）
  - 方式設計: `docs/02_basic_design/02_functional_specification.md`, `03_external_interface_specification.md`（`ERR-VAL-006`, `ERR-VAL-007`, `EXT-AUT-003`, `EXT-AUT-005`, `EXT-CLI-003`, `EXT-CLI-005`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`（`MOD-AUT-001`, `MOD-AUT-002`）, `02_internal_interface_specification.md`, `03_program_specification.md`（`PRG-AUT-001`, `PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-005`, `PRG-AUT-007`, `PRG-AUT-009`）, `05_file_format_specification.md`（`DAT-FIL-007` `daemon_state.json` / `DAT-FIL-009` `daemon.pid.json`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **変更対象ファイル候補（Stage B）:** `scripts/sandbox_monitor.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_daemon.py`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_gui_server.py`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`, `tests/test_gui_desktop_launcher_and_daemon_control.py`, `tests/test_raw_telemetry_monitoring.py`
- **DB/外部IF変更の有無:** REST API エンドポイントおよび CLI 引数の破壊的変更なし。`active_sessions[]` へ任意メタフィールド（`daemon_pid`, `worker_pid`, `pid_kind`）を追加し、既存の `pid` フィールドおよび `daemon.pid.json` フォーマットとの後方互換を 100% 維持する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC31`, `REQ-FNC-014-AC21`, `REQ-FNC-015-AC10`, `REQ-NFR-001`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`（`PRG-AUT-001`: `FN-AUT-015`, `PRG-AUT-003`: `FN-AUT-006`/`007`/`040`/`106`/`165`, `PRG-AUT-004`: `FN-AUT-010`/`110`, `PRG-AUT-005`: `FN-AUT-012`/`185`〜`188`, `PRG-AUT-007`: `FN-AUT-089`〜`091`, `INT-AUT-185`〜`188`, `DAT-FIL-007-F02`, `DAT-FIL-009-F05`）
- **追加・更新したテストID:** `TEST-ST-053`（`[B1-Req]` 同時編集）, `TEST-IT-040`（`[B2-Arch]` 同時編集）, `TEST-UT-048`, `TEST-UT-049`（`[B3-Detail]` 同時編集）
- **検証結果:** Docker コンテナ内 `npm run build`（Exit `0`）、`python3 -m unittest discover -s tests -p "test_*.py"` 全 `189` 件合格（`Ran 189 tests in 227.112s, OK`）、`verify_rtm.py` `RESULT: PASS`（断絶 `0` 件、37図書構文違反 `0` 件、`263/264/282` 関数双方向一致）
- **Stage B 最終独立レビュー（`ROLE-QA` / 7観点）:** `PASS`（`MUST`: 0件, `HUMAN-CHECK`: 0件, `SHOULD`: 0件, `NITS`: 2件 — `raw_telemetry_collector.py` の将来耐性および `Popen(shell=True)` 複合コマンド時の挙動補足はいずれもスコープ準拠）
- **完了日:** 2026-12-19
