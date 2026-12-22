---
pbi_id: "PBI-076"
title: "GitHub Open Issue突合による外部クローズ済み進行中Issue自動解放とGUI表示整合"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [53]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-001"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-065", "TEST-IT-052", "TEST-UT-067", "TEST-UT-068"]
---

# [PBI-076] GitHub Open Issue突合による外部クローズ済み進行中Issue自動解放とGUI表示整合

> 関連 GitHub Issue: [#53 - fix: GitHub Open Issueとの突合により外部でクローズ済みの進行中Issueを自動解放し並行上限デッドロックを防止する](https://github.com/N-Y-Public/marp-slide-mcp/issues/53)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発基盤は、同時着手できる課題数の上限を守りながら、順番に課題へ着手して作業を進めている。
- ところが、自律開発基盤以外の経路（手動作業、手動での変更統合、課題管理画面での手動終了）で課題が終了された場合、手元の状態記録から進行中の印が消えず残り続ける。
- 同時着手上限が1件の運用では、他の未着手課題がすべて待機状態に追い込まれる一方、終了済みの課題も未終了一覧に存在しないため選ばれず、自律開発基盤が永久に停止する不具合が発生している。
- 監視画面側でも、手元の状態記録に残った終了済み課題や終了済みの作業記録が「実行中」の作業として表示され続け、実際の稼働状況と食い違う問題が起きている。

### 作業内容
- 未終了課題一覧の取得処理について、通信失敗や応答異常を「未終了課題0件」として静かに握りつぶさず、異常として確実に検知できる構成へ改める。
- 取得結果が1ページ分の上限に達して取りこぼしが生じないよう、複数ページを最後まで取得する構成へ改善し、対象リポジトリ識別子・取得ページ上限・課題番号の形式を厳格に検証する。
- 最新かつ完全な未終了課題一覧を取得できた回に限り、進行中記録にある課題のうち完了済み・保留済みではなく、未終了一覧に含まれず、かつ生存中の作業プロセスも存在しない課題を「外部で終了済み」と判定し、進行中記録と関連する作業中記録から自動除外して監査履歴と実行ログを残す。
- 生存中プロセスの判定基準と隔離保護の条件を自律開発基盤本体と監視画面とで単一基準に統一する。
- 監視画面側でも、オンラインで未終了一覧を取得できた場合に通信失敗時の誤った一時保存を防ぎ、生存中プロセスを持たない外部終了済み課題およびその作業記録を「実行中」として補完表示・稼働件数計上しないよう整合させる。

### 未対応時の影響・実害
- 手動操作で課題が1件終了されるたびに自律開発基盤が永久待機状態へ陥り、管理者が手作業で状態記録を書き換えない限り、残りの課題が一切処理されない運用停止が再発する。
- 監視画面上で終了済みの課題が実行中として残り続け、稼働状況と並行上限の残枠を誤認する原因となる。

### 実施による効果
- 外部経路で課題が終了されても、次の監視周期で自動的に進行中枠が解放され、管理者の手動復旧なしに後続課題の自律処理を継続できる。
- 通信障害や取得無効時、完了・保留済み課題、隔離済み証跡、さらに生存中の作業プロセスがある課題は誤って解放されないため、安全性を保ったまま監視画面と状態記録の整合性を維持できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発ハーネスを運用するリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** GitHub REST API から正常かつ完全に取得した Open Issue 一覧とローカルの進行中状態を突合し、外部でクローズ済みかつ生存中ワーカープロセスを持たない Issue を自動解放し、GUI 上の表示・集計も一致させたい
- **なぜなら (So that):** 手動クローズ後の `CONCURRENCY_LIMIT_REACHED` 永久デッドロックと、GUI での終了済み Issue の「実行中」誤表示を排除し、後方互換よりも堅牢かつシンプルな自律開発ハーネスを実現するため

## 2. スコープと仕様概要 (What)
> **設計方針（メンテナー指示）**: 後方互換性よりも、自律開発ハーネスとしての堅牢性とシンプルさを優先する。サイレント失敗による誤解放を防ぐため、Open Issue 取得の既定動作は例外送出（Fail-Loud）とし、取得元が信頼できる場合のみ突合解放を実行する単一正本（SSOT）設計を採用する。

### 2.1 やること (In Scope)
1. **GitHub Open Issue 取得処理の堅牢化（`scripts/autonomous_daemon.py` の `fetch_open_issues_from_github`）**:
   - `raise_on_error: bool = True` および `max_pages: int = 20` を追加する。
   - `target_repo` は前後空白を除去した上で `^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$` 一致および `".."` 非含有を検証し、不正時は `raise_on_error=True` で `ValueError("[ERR-VAL-006] ...")` を送出する。
   - `max_pages` は `bool` 除外の正整数（`>= 1`）であることを検証し、不正時は `ValueError("[ERR-VAL-006] ...")` を送出する。
   - 通信・HTTP・JSON解析例外、および非配列応答（`ERR-SYS-999`）をサイレントに `[]` へ握りつぶさず送出する。
   - `per_page=100` のページネーション（`page=1..max_pages`、応答件数が `100` 件未満で終了）を実装し、`max_pages` 到達時もまだ `100` 件返る切り詰め状態は `raise_on_error=True` 時に `ValueError("[ERR-SYS-999] ...")` を送出して101件目以降の誤解放を防止する。
   - 各要素の `item["number"]` は `bool` を除外し正整数へ変換可能なもののみ採用する（不正値はスキップする）。
   - `raise_on_error=False` を明示指定した呼び出し元には安全な空リスト返却を提供する。
2. **セッション生存・隔離保護判定の単一正本ヘルパー新設（`scripts/autonomous_daemon.py`）**:
   - デーモン本体と GUI サーバーの双方で同一基準を共有するヘルパー（`is_session_quarantined_or_inactive` / `resolve_session_liveness_pid` / `is_running_session_alive`）を `scripts/autonomous_daemon.py` へ配置し、`scripts/autonomous_gui_server.py` から参照する。
   - **隔離保護判定（統一基準）**: `bool(sess.get("quarantined", False)) or str(sess.get("runtime_state") or "RUNNING").strip().upper() == "QUARANTINED"` を隔離済みと判定する。
   - **稼働状態判定（統一基準）**: `runtime_state = str(sess.get("runtime_state") or "RUNNING").strip().upper()` とし、隔離済みまたは `runtime_state != "RUNNING"` のセッション記録は監査証跡保護のため削除対象外とする（`recover_stale_active_sessions` L5180-5184 と一致）。
   - **生存確認用PID解決基準（停止対象PID解決とは分離）**:
     - `pid_kind == "daemon_in_process"` の場合は `pid` を参照する（同一プロセス内ステージ中は親デーモンPIDが記録されるため）。
     - それ以外の場合は `worker_pid` が辞書に存在し `None` でなければ `worker_pid` を優先参照し、それ以外は `pid` を参照する。
     - `None`、`bool`、整数変換不可、または `<= 0` の値は無効PID（非生存）と判定する。
     - 生存確認は `pid_alive_fn`（既定 `is_pid_alive`）で実行する。なお、隔離時のプロセス停止ロジック（`autonomous_gui_server.py` L1414 以降の親PID保護）は変更しない。
3. **外部クローズ済み進行中 Issue 自動解放SSOT関数の新設（`scripts/autonomous_daemon.py` の `reconcile_closed_in_progress_issues`）**:
   - `recover_stale_active_sessions` と同型のシグネチャ・監査記録・原子的保存・ログ出力規約で単一正本関数を実装する。
   - `open_issues_authoritative=False` の場合は状態変更・監査追記・ログ出力・ディスク書込を一切行わず即座に返却する。
   - `open_issues_authoritative=True` の場合、`in_progress_issues` のうち `completed_issues` にも `escalated_issues` にも含まれず（Step 4/9 の `done_or_held` と同一境界）、かつ `open_issue_numbers` に存在しない Issue を検査対象とする。
   - **生存中ワーカー保護（`HC-76-02` 案B承認済）**: `active_sessions` 全件を走査し、対象 `issue_number` に一致する（異 `repo_id` を含む）非隔離 `RUNNING` かつ生存中（`is_running_session_alive` が `True`）のセッションが存在する場合、共通 `in_progress_issues` 衝突による誤解放を防ぐため当該 Issue は解放せず保護する。
   - 生存中 `RUNNING` セッションが存在しない外部クローズ済み Issue について以下を実行する：
     - `in_progress_issues` から対象 Issue 番号を除去する。
     - `active_sessions` から対象 Issue かつ対象 `default_repo_id`（または `repo_id` 未設定）に属し、非隔離かつ `runtime_state == "RUNNING"` のセッションを除去する（隔離済みおよび `runtime_state != "RUNNING"` セッションは監査証跡保護のため維持する）。
     - `sandbox_events` へ監査イベント（`action: "EXTERNALLY_CLOSED_ISSUE_RELEASED"`, `error_code: "NONE"`, `process_note: "not_in_open_issues"`, `detail` は `mask_sensitive_text` 済み）を追記し、上限 `max_audit_events`（既定 `200` 件）を超えた分は先頭から切り詰める。
     - リアルタイムログ `[Cycle #{cycle_number}] [Step 3.6/9: 外部クローズ突合] ...`（`cycle_number` 省略時は `[DAEMON RECOVERY] (...)`）を `mask_sensitive_text` 経由で標準エラー出力へ即時フラッシュ出力する。
     - `state_json_path` 指定時は `sanitize_payload` 後に `_atomic_write_json` で原子的保存する。
   - 解放対象 Issue が `0` 件かつ除去対象セッションが `0` 件の場合は、`last_updated_at_jst`・`sandbox_events`・ログ・ディスクファイルを一切変更しない冪等動作とする。
4. **デーモン本体ループおよび1サイクル処理への配線（`scripts/autonomous_daemon.py`）**:
   - `execute_master_daemon_cycle` に `open_issues_authoritative: bool = False` 引数を追加し、Step 3.5/9（`recover_stale_active_sessions`）直後かつ Step 4/9 の `done_or_held`・`in_progress_set`・`CONCURRENCY_LIMIT_REACHED` 判定前に `reconcile_closed_in_progress_issues` を呼び出す。
   - Step 3.6/9 実行時点で `completed_issues | escalated_issues` に含まれる Issue は突合解放対象から除外されるため、重複した `EXTERNALLY_CLOSED_ISSUE_RELEASED` 監査イベントは記録されない。直後の Step 4/9 は従来どおり `done_or_held` に該当する Issue を `in_progress_issues` から整理する。
   - `open_issue_numbers` は `issues` 配列のうち `number` が `bool` 除外の正整数であり `state`（未指定時 `"open"`）が `"open"` の要素番号集合とする。
   - `run_master_orchestrator_daemon` では、以下の3条件をすべて満たす場合のみ `open_issues_authoritative=True` を設定する：
     - `issues is None`（ローカルJSON未指定）
     - `github_fetcher is None`（カスタムフェッチャー未指定）
     - `fetch_github_issues=True` かつ `fetch_open_issues_from_github(..., raise_on_error=True)` が例外なく完了
   - `fetch_open_issues_from_github` が例外を送出した場合は、デーモンを停止させず警告ログ（マスク済み）を出力し、`cycle_issues = []`・`open_issues_authoritative = False` でサイクルを継続する。
   - `issues is not None`・`github_fetcher is not None`・`fetch_github_issues=False`（`--no-github-fetch`）時は常に `open_issues_authoritative = False` とする。
5. **GUI サーバー側のキャッシュ汚染防止と表示・KPI整合（`scripts/autonomous_gui_server.py`）**:
   - `sandbox_monitor.is_pid_alive` および `autonomous_daemon` の生存・隔離判定ヘルパーをインポートする。
   - `build_dashboard_snapshot` の Open Issue 取得で、`fetch_closed_issues_from_github` と同じ独立 `try/except Exception` 境界と `open_issues_online: bool` フラグを導入し、API 取得時は `raise_on_error=True` を渡して失敗時の `[]` TTLキャッシュ汚染を防止する。
   - `github_issues_fetcher` 注入時は、`fetch_github=True` かつ戻り値が `list` の場合のみ `open_issues_online = True` とする（`fetch_github=False` 時・例外時・非リスト時は `False`）。
   - `_evaluate_sessions_with_auto_quarantine` で後勝ち上書きされる `active_by_issue` に依存せず、`repo_state["active_sessions"]` 全件を走査して Issue ごとの「生存中非隔離 `RUNNING` セッション有無（`HC-76-02` 案Bに従い全 `repo_id` 横断）」および「対象 `repo_id` の隔離済みセッション有無」を算出する。
   - `open_issues_online=True` の場合、`open_issue_nums` にも `escalated_set` にも `completed_set`（オンライン Closed 時は `closed_issue_nums`）にも含まれず、かつ生存中非隔離 `RUNNING` セッションを持たない外部クローズ済み Issue について以下を行う：
     - `effective_in_progress_set` から除外し、ローカル補完カード（`state: "open"`）生成を抑止する。
     - `effective_active_by_issue` から非隔離セッションを除外し、カード描画分岐（L1995 / L2034 `elif active_sess is not None:`）で `"実行中"` として描画されないようにする（隔離済みセッションは監査表示のため保持する）。
     - `in_progress_count` および `active_workers_total` は `len(effective_in_progress_set)` で算出する。
   - `repo_open_count`（L1903-1915）の分岐条件を `if gh_issues:` から `if open_issues_online:` へ変更し、正常な Open Issue `0` 件（`[]`）時に `else` 分岐へ落ちて `escalated_set` や保護セッションを Open 件数へ誤加算しないようにする。
   - GUI 側は `daemon_state.json` への競合書込を避けるため、外部クローズ突合は表示・集計のみに限定する（実ファイル解放はデーモン単一正本が行う。`HC-76-03` で確認）。
6. **単体・結合・総合テストの追加および設計書差分更新**:
   - `tests/test_autonomous_dev_system.py` に単体テストおよび結合テストを追加する。
   - `tests/test_autonomous_ops_gui.py` に GUI 総合テスト（死亡PID残留 `active_sessions` ありの外部クローズ済み Issue 非表示、`effective_in_progress_set`/`effective_active_by_issue` 整合、`repo_open_count=0` 正常時検証、`open_issues_online=False` 補完維持、API失敗時TTLキャッシュ非汚染）を追加する。

### 2.2 やらないこと (Out of Scope)
- 外部でクローズされた Issue の `completed_issues` への自動追加（Issue #53 の期待挙動外であり、won't-fix 等のクローズを「デーモン完了」と誤集計することを防ぐため実施しない）。
- `escalated_issues` / `pending_escalations` / `pending_pbi_approvals` の自動解除（別途メンテナー判断を要する保留状態は維持する）。
- GUI サーバー（`GET /api/v1/...` 読取経路）からの `daemon_state.json` への外部クローズ解放書込（`HC-76-03` 推奨案A：デーモン本体との書込競合を避けるため行わない）。
- 既存 `recover_stale_active_sessions` の回収条件変更および隔離停止対象PID保護ロジック（`autonomous_gui_server.py` L1414 以降）の変更。
- `REPO_ID_RE` の `scripts/validation_rules_ssot.py` への集約（独立レビュー `SHOULD-3`：別PBIへのバックログ切り出しとする）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `fetch_open_issues_from_github` を既定引数（`raise_on_error=True`）で呼び出す環境, When 不正なリポジトリID、`max_pages <= 0` または `bool`、HTTP/通信例外、非配列JSON応答、または `max_pages`（20ページ）超過の切り詰め応答が発生する, Then サイレントに `[]` を返さず `ValueError`（`ERR-VAL-006` または `ERR-SYS-999`）または元例外を送出し、正常な複数ページ応答（100件超）では全ページを結合し不正 `number`（`bool`/非正数）および PR を除外した Open Issue 配列を返すこと。
- [x] **AC-2:** Given `open_issues_authoritative=True` かつ `in_progress_issues` に `completed_issues`/`escalated_issues` 外で Open Issue 一覧にも存在しない Issue（例: `41`）が含まれ、生存中の非隔離 `RUNNING` セッションが存在しない状態, When `reconcile_closed_in_progress_issues` を実行する, Then Issue `41` が `in_progress_issues` と同一 `repo_id`（または未設定）の非隔離 `RUNNING` `active_sessions` から除去され、`quarantined=True` および `runtime_state == "QUARANTINED"` および `runtime_state != "RUNNING"` セッションは保持され、`sandbox_events`（上限 `max_audit_events` 件）に `action: "EXTERNALLY_CLOSED_ISSUE_RELEASED"` が記録され、ホストパス非露出のログ出力および `state_json_path` への原子的保存が行われること。
- [x] **AC-3:** Given `in_progress_issues` に Open Issue 一覧外の Issue が含まれる状態で、生存中の非隔離 `RUNNING` セッション（`daemon_in_process` 時は `pid`、それ以外は `worker_pid` 優先・未設定時 `pid` で判定）が存在する、または `completed_issues`/`escalated_issues` に含まれる、または `open_issues_authoritative=False`、または解放対象が `0` 件の状態, When `reconcile_closed_in_progress_issues` を実行する, Then 対象 Issue と生存中セッションが保持され、不要な `EXTERNALLY_CLOSED_ISSUE_RELEASED` イベントが記録されず、`open_issues_authoritative=False` および解放 `0` 件時は `last_updated_at_jst`・`sandbox_events`・ログ・状態ファイル更新時刻が一切変更されないこと。
- [x] **AC-4:** Given `max_concurrent_issues=1`、`fetch_github_issues=True`、`daemon_state.json` の `in_progress_issues` に外部クローズ済み Issue `41`（生存中ワーカーなし）が残留し、GitHub Open Issue API が `[#52]` を正常返却する状態, When `run_master_orchestrator_daemon` を1サイクル実行する, Then 同一サイクル内で Issue `41` が自動解放され、`CONCURRENCY_LIMIT_REACHED` を返さずに Issue `52` の処理へ進み、ログに `[Step 3.6/9: 外部クローズ突合]` が出力されること。
- [x] **AC-5:** Given `max_concurrent_issues=1` かつ `in_progress_issues` に Issue `41` が残留している状態, When GitHub API が例外を送出する、`--no-github-fetch`（`fetch_github_issues=False`）で実行する、ローカル `issues` または `github_fetcher` が空リスト `[]` を返す、または `fetch_open_issues_from_github` がページ上限超過で例外を送出する, Then `open_issues_authoritative=False` として突合自動解放が実行されず `in_progress_issues` に `41` が保持されること。
- [x] **AC-6:** Given GUI サーバー `build_dashboard_snapshot` が `open_issues_online=True` かつ `in_progress_issues` および死亡PIDの非隔離 `RUNNING` `active_sessions` に Open Issue 一覧外の外部クローズ済み Issue `41`（`escalated_issues` 外）が残留している状態, When スナップショットを構築する, Then Issue `41` のローカル補完 `state: "open"` カードおよび `"実行中"` 描画が抑止され、`in_progress_count` と `active_workers_total` に計上されず、正常 Open `[]` 時に `repo_open_count` が `0` となること。また同一 Issue に死亡セッションと生存セッションが混在する場合は生存側を保護し、API 取得失敗時は TTL キャッシュへ `[]` が保存されず、`open_issues_online=False`（`fetch_github=False` 含む）時は従来のローカル補完表示が維持されること。
- [x] **AC-7:** Given 本 PBI の変更一式, When Docker コンテナ内で関連 `unittest` および `verify_rtm.py` を実行する, Then 既存テストを含む全検証が終了コード `0` で合格し、変更箇所の Q-09 衛生違反（個人実名・ホスト絶対パス・秘密鍵・ハングル文字）が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-013`（常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能）、`REQ-FNC-014`（GUI監視スナップショット整合）、`REQ-NFR-001`（耐障害性・デッドロック自動復旧）
  - `MOD-AUT-001`（`scripts/autonomous_daemon.py`）、`MOD-AUT-002`（`scripts/autonomous_gui_server.py`）
  - 既存の `recover_stale_active_sessions`（`FN-AUT-142`、PBI-048）の直後（Step 3.6/9）へ配置する構成。
- **DB/外部IF変更の有無:**
  - DB変更なし。
  - `fetch_open_issues_from_github` に `raise_on_error: bool = True` および `max_pages: int = 20` を追加（`per_page=100` ページネーション対応）。
  - `execute_master_daemon_cycle` に `open_issues_authoritative: bool = False` を追加。
  - Stage B-2 で `docs/02_basic_design/03_external_interface_specification.md` の `ERR-SYS-999` 発生条件へ「GitHub API 非配列応答・ページネーション上限超過」を補足追記する。
- **既存テスト回帰影響評価:**
  - `tests/test_autonomous_dev_system.py` L585-627: `fetch_open_issues_from_github` 正常1ページ応答および `busy_state`（`open_issues_authoritative` 未指定で `False`）のため互換維持。
  - `tests/test_autonomous_dev_system.py` L3543-3621: 死亡PID回収および生存PID維持（`open_issues_authoritative` 未指定）のため互換維持。
  - `tests/test_autonomous_ops_gui.py` L355/L402-406: `in_progress_issues: [31, 32]` に対し `github_issues_fetcher` が `[#31]` のみ返却（`fetch_github` 既定 `True`）。アサーション対象は `len(repositories)==2`、`max_concurrent_total==3`、`ACTION_REQUIRED`、`card_31` のみであり、`#32` の補完除外による影響なし（Stage B-5 で実測確認する）。
  - `tests/test_autonomous_ops_gui.py` L1302/L1329 および L1416/L1426: いずれも `fetch_github=False` と `github_issues_fetcher=lambda _rid: []` の組合せであり、`open_issues_online=False` となるため既存挙動を維持。
  - `tests/test_autonomous_ops_gui.py` L2831/L2932: `mock.patch("autonomous_gui_server.fetch_open_issues_from_github", return_value=[])` のため正常空配列として動作し影響なし。
- **承認済み人間判断事項（Stage A→B `HUMAN-CHECK` 確定）:**
  - **`HC-76-01`（案A承認済）:** `fetch_open_issues_from_github(..., raise_on_error=True)` が HTTP 200 で正常に `[]`（Open Issue 0件）を返却した場合は正本（0件）として自動解放する。
  - **`HC-76-02`（案B承認済）:** 異 `repo_id` でも同一 `issue_number` に生存 `RUNNING` セッションがあれば共通 `in_progress_issues` を保護し、`runtime_state != "RUNNING"`（`IDLE`/`STOPPED` 等）および隔離済みセッションは監査証跡保護のため保持する。なおマルチリポジトリ共有衝突の抜本対策は [Issue #88](https://github.com/N-Y-Public/marp-slide-mcp/issues/88) へ切り出し済み。
  - **`HC-76-03`（案A承認済）:** GUI 側の外部クローズ突合は表示・集計除外のみに限定し、`daemon_state.json` への解放書込はデーモン単一正本のみが行う。
- **後続切り出し事項（`SHOULD-3`）:**
  - `REPO_ID_RE` の `scripts/validation_rules_ssot.py` への集約は `docs/backlog/todo/PBI-077_unify_repo_id_regex_ssot.md` へ切り出し済み。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC39`, `REQ-FNC-014-AC26`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `FN-AUT-212`, `FN-AUT-213`, `FN-AUT-214`, `FN-AUT-215`, `INT-AUT-212`, `INT-AUT-213`, `INT-AUT-214`, `INT-AUT-215`
- **追加・更新したテストID:** `TEST-ST-065`, `TEST-IT-052`, `TEST-UT-067`, `TEST-UT-068`
