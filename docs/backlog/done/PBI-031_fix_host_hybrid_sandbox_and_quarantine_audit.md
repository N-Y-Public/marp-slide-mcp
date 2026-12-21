---
pbi_id: "PBI-031"
title: "host-hybrid起動時のactive_sessions脱獄誤検知(ERR-ENV-005)および自動隔離・監査証跡ログ未記録の不整合是正"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [38]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-009"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-015", "TEST-IT-012", "TEST-ST-023"]
---

# [PBI-031] host-hybrid起動時のactive_sessions脱獄誤検知(ERR-ENV-005)および自動隔離・監査証跡ログ未記録の不整合是正

> 関連 GitHub Issue: [#38 - fix: host-hybrid起動時のactive_sessions脱獄誤検知(ERR-ENV-005)および自動隔離・監査証跡ログ未記録の不整合を是正](https://github.com/N-Y-Public/marp-slide-mcp/issues/38)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 正規の混在実行環境で境界逸脱の誤警告が発生する一方、真の異常時に警告文と実隔離・監査記録が一致していなかった。

### 作業内容
- 正規実行環境の判定を正し、真の境界逸脱時には設定通りに停止・隔離・監査記録・画面表示を三者一致させる。

### 未対応時の影響・実害
- 誤警報で正常運用が妨げられ、真の異常発生時に証跡が残らない。

### 実施による効果
- 誤検知を減らしつつ、異常時の隔離と監査証跡の信頼性を高められる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 本リポジトリで 24H365D 自律開発運用 GUI（`SCR-008` / `SCR-010` / `SCR-012`）を `host-hybrid` モードで運用するメンテナー
- **〜したい (I want to):** `host-hybrid` モード（`AUTONOMOUS_HOST_HYBRID_BRIDGE=1`）で稼働中の `active_sessions` および Docker 委譲される `dod` ステージに対する `[ERR-ENV-005]` 脱獄誤検知を解消し、真の境界逸脱検知時には `auto_quarantine_on_escape` 設定に従って実際の隔離処理・プロセス停止・`sandbox_events` 監査証跡ログ記録・GUI 表示を三者整合させたい
- **なぜなら (So that):** 正規の `host-hybrid` 稼働中に誤った赤警告バナー（`QUARANTINED`）が表示される問題と、バナーで「停止・隔離しました」と表示されるにもかかわらずデーモンが稼働継続し監査証跡ログが空（`監査イベントはありません。`）になる不整合（Issue #38）を根絶するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. `host-hybrid` 実効ポリシー適用の統一（`scripts/autonomous_gui_server.py`）**:
  - `build_dashboard_snapshot()`（`FN-AUT-008`）と `GET /api/v1/environments`（`FN-AUT-010`）の双方で、`active_sessions` の環境検査にもアイドル時 `daemon-control-plane` と同一の共通実効ポリシー解決関数を適用する。
  - `AUTONOMOUS_HOST_HYBRID_BRIDGE == "1"` が設定されている正規 `host-hybrid` 起動環境では、`active_sessions` に対しても実効ポリシーの `allow_host_local_mode` を `True` として評価し、`env_type == "local"` の第2層（Docker 隔離）を `ESCAPE_DETECTED` ではなく `WARNING`（非隔離・稼働継続）として判定する。第1層（Worktree 境界）・第3層（危険コマンド）・第4層（GitHub アカウント検証ゲート）の厳格検査は維持する。
  - `AUTONOMOUS_HOST_HYBRID_BRIDGE != "1"` かつ `sandbox_monitor.allow_host_local_mode == False` かつ `require_docker_isolation == True` の場合は、無許可ホスト実行（`env_type == "local"`）を従来どおり第2層 `[ERR-ENV-005]` 脱獄検知とする。
- **2. Docker 委譲 `dod` ステージの `env_type` 正当記録およびセッション PID 記録（`scripts/autonomous_daemon.py`）**:
  - `execute_master_daemon_cycle()` において、`current_stage == "dod"` のチェックポイント保存時、ホスト上稼働かつ `docker-compose.yml`（または `compose.yml`）が存在し `docker` 実行ファイルが利用可能である（`run_configured_dod_commands` が `docker compose run --rm app` へ委譲する）場合は、`dod` セッションの `env_type` を `"local-vm"` として記録する（第2層を `OK` と評価）。
  - `save_daemon_state_checkpoint()`（`FN-AUT-106`）で `active_sessions` エントリに稼働プロセス PID（`pid: os.getpid()`）を記録し、真の脱獄検知時の自動停止対象を特定可能にする。
- **3. 真の境界逸脱検知時の自動隔離・プロセス停止・`sandbox_events` 監査ログ記録の連動（`scripts/autonomous_gui_server.py`, `scripts/sandbox_monitor.py`）**:
  - `inspect_worker_environment()`（`FN-AUT-011`）で `escape_events` 検知時、`policy.auto_quarantine_on_escape`（既定 `True`）が `False` の場合は `quarantined = False`・`runtime_state = 引数 runtime_state`（`health_status = "ESCAPE_DETECTED"` のみ）を返すよう整合化する（既定 `True` 時の既存挙動は 100% 維持）。
  - `quarantine_escaped_worker()`（`FN-AUT-012`）に自己プロセス保護ガード（`pid == os.getpid()` の場合は停止シグナルを送出せず `process_note = "skipped_self_pid"` とする）および Windows `OSError`（終了済み PID に対する `WinError 87` 相当）の `ERR-NOT-002_already_exited` 正規化を追加する。
  - `build_dashboard_snapshot()` および `GET /api/v1/environments` の共通セッション評価処理において、未隔離の `active_sessions` エントリが `health_status == "ESCAPE_DETECTED"` となった際：
    - `auto_quarantine_on_escape == True` の場合：`quarantine_escaped_worker()` を1回のみ（冪等・再ポーリング時の重複イベント抑止）呼び出し、対象セッション PID（自己 PID 除外、GUI 管理下デーモン稼働中かつ一致時は `stop_managed_daemon` 経由の停止と整合）への停止要求、状態遷移（`quarantined: true`・`in_progress_issues` から `escalated_issues` への移動）、および `sandbox_events`（`ERR-ENV-005` / `action: "QUARANTINED"`）の `daemon_state.json` への原子的永続化を実行し、同一レスポンス内の `snapshot` / `audit_events` および SSE 購読者へ即時反映する。
    - `auto_quarantine_on_escape == False` の場合：プロセス停止および隔離状態遷移は行わず、`quarantined: false` のまま重複抑止した検知監査イベント（`ERR-ENV-005` / `action: "ESCAPE_DETECTED"`）を `sandbox_events` へ原子的永続化する。
- **4. GUI 警告バナー文言と実隔離状態の整合（`gui/app.js`, `gui/index.html`）**:
  - `SCR-008`（`sandbox_summary.quarantined_count` 追加、既存フィールド後方互換）および `SCR-010` の脱獄警告バナーにおいて、実際に隔離済みセッションが存在する場合（`quarantined === true`）のみ「対象ワーカーを停止・隔離しました」と表示し、自動隔離 OFF による検知のみ状態（`quarantined === false`）では「境界逸脱・脱獄を検知しました（自動隔離OFF：手動隔離または設定確認が必要です）」と実態に一致する文言を表示する。

### 2.2 やらないこと (Out of Scope)
- `sandbox_monitor` の既定設定値（`require_docker_isolation: true`, `allow_host_local_mode: false`, `auto_quarantine_on_escape: true`）の変更。
- 4層境界検査ルール（Worktree 境界、危険コマンド正規表現、GitHub アカウント検証ゲート）の緩和や検査層の削減。
- GUI 画面構成（`SCR-008`〜`SCR-012`）のレイアウト変更や新規ドロワー追加。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` が設定された `host-hybrid` 環境かつ `sandbox_monitor` 既定値（`require_docker_isolation=true`, `allow_host_local_mode=false`）のもとで `active_sessions` に `env_type: "local"`（境界違反なし）の稼働中セッションが存在する状態において, When `build_dashboard_snapshot` および `GET /api/v1/environments` を実行したとき, Then 第2層（`docker_isolation`）は `WARNING` と評価され `[ERR-ENV-005]` 脱獄検知・`QUARANTINED` とならず、第1・第3・第4層のいずれかに違反がある場合は `ESCAPE_DETECTED` として検知されること。
- [x] **AC-2:** Given ホスト上で `docker-compose.yml` と `docker` コマンドが利用可能な環境において, When `execute_master_daemon_cycle` が `dod` ステージ（`docker compose run --rm app` 委譲）へ遷移してチェックポイント保存を実行したとき, Then `daemon_state.json` の `active_sessions` に `env_type: "local-vm"` および `pid` が記録され、`AUTONOMOUS_HOST_HYBRID_BRIDGE` 未設定の監視検査でも `dod` セッションの第2層が `OK` と評価されること。
- [x] **AC-3:** Given `auto_quarantine_on_escape=true` の設定で `active_sessions` に真の境界逸脱（Worktree 外パス操作、危険コマンド、無許可ホスト実行、またはアカウント不一致）を含む未隔離セッションが存在する状態において, When `build_dashboard_snapshot` または `GET /api/v1/environments` を実行したとき, Then `quarantine_escaped_worker` が1回のみ自動実行されて対象セッションが `QUARANTINED`・対象 Issue が `escalated_issues` へ移動し、ホストパス・トークンマスク済みの `ERR-ENV-005`（`action: "QUARANTINED"`）イベントが `daemon_state.json` の `sandbox_events` へ永続化され、同一レスポンスおよび再取得時に重複イベントを増やさず監査証跡ログが返却されること。
- [x] **AC-4:** Given `auto_quarantine_on_escape=false` の設定で `active_sessions` に真の境界逸脱を含むセッションが存在する状態において, When `inspect_worker_environment`、`build_dashboard_snapshot`、および `GET /api/v1/environments` を実行したとき, Then 対象セッションは `health_status: "ESCAPE_DETECTED"` かつ `quarantined: false`（プロセス停止なし）として返却され、重複抑止された `ERR-ENV-005`（`action: "ESCAPE_DETECTED"`）監査イベントが `sandbox_events` へ記録され、GUI（`SCR-008` / `SCR-010`）のバナー文言が「停止・隔離しました」ではなく自動隔離OFF検知文言として実態と整合すること。
- [x] **AC-5:** Given `PBI-031` の設計図書差分更新・規約準拠実装・単体/結合/総合テスト追加が完了した状態において, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、追加および既存テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `REQ-NFR-009` / `MOD-AUT-001`, `MOD-AUT-002` / `PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-005`, `PRG-AUT-006` / `FN-AUT-008`, `FN-AUT-010`, `FN-AUT-011`, `FN-AUT-012`, `FN-AUT-078`, `FN-AUT-106` / `SCR-008`, `SCR-010` / `ERR-ENV-005`
- **変更対象ファイル候補:** `scripts/autonomous_gui_server.py`, `scripts/sandbox_monitor.py`, `scripts/autonomous_daemon.py`, `gui/app.js`, `gui/index.html`, `tests/test_autonomous_ops_gui.py`, `tests/test_autonomous_dev_system.py`, `docs/01_requirements/`〜`docs/05_traceability/`
- **DB/外部IF変更の有無:** `GET /api/v1/dashboard/snapshot` の `sandbox_summary` に後方互換フィールド `quarantined_count` 追加、`active_sessions` エントリに任意フィールド `pid` 追加（既存 API・設定スキーマの破壊的変更なし）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`, `REQ-FNC-014`（`REQ-FNC-014-AC08` 追加）, `REQ-NFR-009`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-005`, `PRG-AUT-006`, `PRG-AUT-007`, `FN-AUT-008`, `FN-AUT-010`, `FN-AUT-011`, `FN-AUT-012`, `FN-AUT-039`, `FN-AUT-069`, `FN-AUT-078`, `FN-AUT-091`, `FN-AUT-106`, `FN-AUT-108`〜`FN-AUT-110`, `INT-AUT-108`〜`INT-AUT-110`
- **追加・更新したテストID:** `TEST-UT-015` (`TRS-UT-015-R01`), `TEST-IT-012` (`TRS-IT-012-R01`), `TEST-ST-023` (`TRS-ST-023-R01`)
