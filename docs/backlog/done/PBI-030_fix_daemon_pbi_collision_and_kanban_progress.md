---
pbi_id: "PBI-030"
title: "24H365Dデーモンの既存PBI番号衝突による無実装完了防止およびカンバン作業中状態のリアルタイム可視化"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [35]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-008"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002", "MOD-DOC-001"]
related_test_ids: ["TEST-UT-014", "TEST-IT-011", "TEST-ST-022"]
---

# [PBI-030] 24H365Dデーモンの既存PBI番号衝突による無実装完了防止およびカンバン作業中状態のリアルタイム可視化

> 関連 GitHub Issue: [#35 - fix: 24H365Dデーモンで既存PBI番号衝突による無実装完了とカンバン「作業中」非表示が発生する](https://github.com/N-Y-Public/marp-slide-mcp/issues/35)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 新規課題の処理時に別案件の完了済み計画書と番号が衝突し、無実装のまま完了扱いになる重大バグと作業中非表示が発生していた。

### 作業内容
- 関連課題番号による厳密一致検査で衝突を防止し、各工程の稼働状態を即時保存して監視画面の作業中欄へ反映する。

### 未対応時の影響・実害
- 未実装の課題が完了扱いとなって見落とされ、稼働状況も画面から見えなくなる。

### 実施による効果
- 誤った完了判定を排除し、進行中の作業がリアルタイムに監視画面へ表示される。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 本リポジトリで24H365D自律開発デーモンおよび運用監視GUI（`SCR-008` / `SCR-012`）を運用するメンテナー
- **〜したい (I want to):** デーモンが新規Issueを処理する際に過去の別Issue用完了済みPBIと番号衝突して無実装のまま完了扱い（空完了）になる不具合を根絶し、全PBIのYAML Frontmatterで関連Issue番号を構造化保証した上で、工程遷移ごとの稼働状態を状態JSONおよびGUIカンバンへリアルタイムに反映させたい
- **なぜなら (So that):** Issue #24 処理時に別Issue（#27）用の完了済み `docs/backlog/done/PBI-024_antigravity_plugin_mcp_docker_unification.md` が誤ってレジュームされ 1 行も実装されないまま `ISSUE_COMPLETED` になる重大バグと、サイクル完了時のみ状態保存されるために監視GUI（`SCR-008`）のカンバンで対象Issueが「作業中」レーンに表示されない不具合（Issue #35）を解消するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. YAML Frontmatter `related_issue_numbers` と `> 関連 GitHub Issue:` 引用ブロックの標準化・全既存PBI整備・機械検証**:
  - `docs/templates/tpl_98_pbi_template.md` の YAML Frontmatter に `related_issue_numbers: []` を追加し、タイトル直下に `> 関連 GitHub Issue:` 引用ブロックの雛形を追加する。
  - 既存全PBI（`docs/backlog/todo/PBI-001_sample.md` および `docs/backlog/done/PBI-002` 〜 `PBI-029`）の YAML Frontmatter に各PBIが対応する GitHub Issue 番号配列 `related_issue_numbers: [...]`（例: `PBI-024` は `[27]`、`PBI-011` は `[11, 14, 15]`、紐付けなしは `[]`）を追記し、未付与の全既存PBI（`PBI-001`, `PBI-009`, `PBI-010`, `PBI-012` 〜 `PBI-014`, `PBI-016` 〜 `PBI-023`）のタイトル直下へ `> 関連 GitHub Issue:` 引用ブロック（関連Issueなしは `なし（サンプルPBI）`、関連Issueありは該当Issueリンク）を追記する（ファイル名・PBI ID・本文仕様は変更しない）。
  - `scripts/autonomous_dev_loop.py`（`REQUIRED_PBI_FM_KEYS` / `evaluate_stage_a_to_b_gate`）および `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`（`verify_pbi_backlog`）に `related_issue_numbers`（整数配列書式）と `> 関連 GitHub Issue:` 引用ブロックの有無・非空内容・非空 `related_issue_numbers` との包含整合性（`[PBI-ISSUE-QUOTE]` / `[PBI-ISSUE-QUOTE-ERR]`）の機械検証を追加し、`scripts/autonomous_daemon.py` の `_default_stage_a_drafter` およびワーカーコマンドテンプレートでも新規PBIへ `related_issue_numbers` と `> 関連 GitHub Issue:` 引用ブロックを付与させる。
- **2. `_pbi_matches_issue` の 3 段階優先厳密一致判定と Stage A 受け入れ検査 (`scripts/autonomous_daemon.py` / `FN-AUT-029`)**:
  - PBIファイルと対象 `issue_number` の照合優先順を **(1) YAML Frontmatter `related_issue_numbers`（存在時はその整数集合のみで判定）→ (2) `> 関連 GitHub Issue:` 引用ブロック（単一行および `PBI-011` 形式の複数行 `> - [#N ...]` に対応し、存在時はその集合のみで判定して本文中の背景言及を無視）→ (3) 本文明示参照（`Issue #N`, `[#N]`, `/issues/N`, `Closes/Fixes/Resolves/Refs #N`, `issue-N`）** とする。
  - 厳密一致モード（`require_explicit_match=True`）を設け、Issue 番号の記載が 0 件の汎用PBI（`PBI-001_sample.md`）に対して `False` を返す。Stage A 完了後の生成PBI受け入れ時にも厳密一致を必須化し、対象Issueと一致しないPBIは受理しない。
- **3. 新規PBI採番時の衝突回避（衝突時のみ既存最大連番 + 1）(`scripts/autonomous_daemon.py`)**:
  - `pbi_id = f"PBI-{issue_num:03d}"` の固定採番を廃止し、専用採番補助関数を導入する。
  - `docs/backlog/{todo,in_progress,done}/PBI-*.md` を走査し、対象 `issue_number` に厳密一致（`require_explicit_match=True`）する既存PBIが存在する場合はその既存 `PBI-NNN` を再利用する（複数一致時は `in_progress` → `todo` → `done`、同一ディレクトリ内は連番降順で 1 件に決定する）。
  - 対象Issueの既存PBIが無く、かつ `PBI-{issue_num:03d}*.md` が全ディレクトリに未存在の場合は `PBI-{issue_num:03d}` を割り当てる。衝突する既存ファイルが存在する場合のみ全ディレクトリの既存最大連番 + 1（`DOC-GOV-004` 第 2.4 節準拠・欠番非再利用）を割り当てる。
- **4. 本番モード Stage B 完了後の空完了（無実装完了）遮断 (`scripts/autonomous_daemon.py`)**:
  - 本番モード（`allow_builtin_fallback=False` かつ `worker_runner is None`）の Stage B 完了後に以下を必須検証する：
    - (a) 対象Issueに厳密一致する専用PBI（`{pbi_id}*.md`）が `docs/backlog/done/` に存在し、`status: "done"`（または `status: done`）かつ達成済み AC が 1 件以上・未達成 AC が 0 件であること（Git 環境・非 Git 環境とも必須）。
    - (b) Git リポジトリ環境（`.git` 存在時）では、さらに Stage B 開始前スナップショットと比較して新規コミット（`HEAD` 変化）または未コミット成果物差分（`git status --porcelain` 変化）が 1 件以上存在すること（対象Issue専用PBIが Stage B 実行前から既に `done/` 完了済みで正当レジュームされた場合のみ差分 0 件を許容する）。
  - 未達時は空完了として遮断し、PRドラフトを生成せず当該Issueを `escalated_issues` に隔離して `DOD_FAILED_SKIPPED` で終了する（既存テスト `TEST-ST-015` のモックも専用PBI完了要件へ整合させる）。
- **5. 工程遷移時のチェックポイント原子的保存・`active_sessions` 更新・GUI リアルタイム反映 (`scripts/autonomous_daemon.py`, `scripts/autonomous_gui_server.py`)**:
  - `execute_master_daemon_cycle` にオプション引数 `state_json_path: Optional[Path] = None` を追加し、`run_master_orchestrator_daemon` から引き渡す（既存呼び出しとの後方互換性を維持する）。
  - 工程遷移時（Issue 選定直後・Stage A 開始・Review Gate 開始・Stage B 開始・DoD 実行開始）に `in_progress_issues` と `active_sessions`（`session_id`, `repo_id`, `issue_number`, `current_stage`, `stage_status`, `agent_role`, `agent_provider`, `model_name`, `env_type`, `started_at_jst`, `runtime_state`）を更新し、`sandbox_monitor._atomic_write_json` により `daemon_state.json` へ原子的にチェックポイント保存する。
  - サイクル終了時（完了・保留・失敗の全終了経路）に対象Issueの `active_sessions` エントリおよび `in_progress_issues` を確実に除去して原子的保存する。
  - `_map_stage_to_kanban` で `current_stage == "dod"` を進行中列 `("implement_verify", 85)` へ写像する。
  - `GET /api/v1/events` SSE ストリーム配信で、`state_json_path` 未指定時は `cfg["daemon"]["state_file_path"]` から既定パスを解決し、ファイル未作成時（`FileNotFoundError`）にも例外停止せず 1 秒間隔ポーリングで `mtime_ns`・サイズ変化を検知して `event: snapshot` をブラウザへ即時プッシュし、変化なしの期間は既定ハートビート間隔（`hb_sec`）で `: heartbeat` を維持する。

### 2.2 やらないこと (Out of Scope)
- 既存完了済み PBI（`docs/backlog/done/PBI-002` 〜 `PBI-029`）のファイル名変更・PBI ID 振り直し・本文仕様の変更（※YAML Frontmatter への `related_issue_numbers` 追記および未付与PBIへの `> 関連 GitHub Issue:` 引用ブロック追記のみ In Scope とする）。
- GUI カンバンの 4 列レイアウト構造（待機 / 設計・審査 / 実装・検証 / 完了・PR）の変更や新規 UI 機能の追加。
- 人間の承認を経ない `main` ブランチへの自動マージ。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docs/templates/tpl_98_pbi_template.md` および全 PBI ファイル（`PBI-001` 〜 `PBI-030`）の YAML Frontmatter に `related_issue_numbers` 整数配列と `> 関連 GitHub Issue:` 引用ブロックが定義された環境において, When `evaluate_stage_a_to_b_gate` および `verify_rtm.py` で正当な PBI と `related_issue_numbers` 欠落・不正書式または `> 関連 GitHub Issue:` 引用ブロック欠落・不整合の PBI を検査したとき, Then 正当な PBI のみが通過し、欠落・不正書式または不整合の PBI がエラーとして検出されること。
- [x] **AC-2:** Given Frontmatter `related_issue_numbers`・`> 関連 GitHub Issue:` 引用ブロック（単一行および複数行）・本文背景言及を含む各種 PBI が存在する環境において, When `_pbi_matches_issue` を厳密モード（`require_explicit_match=True`）で呼び出したとき, Then 3 段階優先判定により別 Issue 完了済み PBI（`done/PBI-024`）・汎用 PBI（`PBI-001_sample.md`）・本文背景言及による誤一致が発生せず、対象 Issue と一致しない PBI が Stage A で受理されないこと。
- [x] **AC-3:** Given `docs/backlog/{todo,in_progress,done}` に既存 PBI が存在する環境において, When 新規 PBI 採番を実行したとき, Then 対象 Issue に厳密一致する既存 PBI がある場合は再利用（`in_progress` → `todo` → `done`・連番降順優先）され、未存在かつ `PBI-{issue_num:03d}` が未使用なら `PBI-{issue_num:03d}` が割り当てられ、既存 PBI と衝突する場合は全バックログの既存最大連番 + 1 が割り当てられること。
- [x] **AC-4:** Given 本番モード（`allow_builtin_fallback=False`・`worker_runner=None`）の Stage B 完了後において, When 対象 Issue 専用の `done/` 完了済み PBI（`status: "done"`・達成済み AC 1 件以上・未達成 AC 0 件）が確認できない場合、または Git リポジトリ環境で新規成果物差分が確認できない場合（正当レジュームを除く）, Then 空完了が遮断されて PR ドラフトが生成されず、当該 Issue が `escalated_issues` へ隔離されて `DOD_FAILED_SKIPPED` で終了すること。
- [x] **AC-5:** Given `state_json_path` を指定した `execute_master_daemon_cycle` および監視 GUI サーバー（`build_dashboard_snapshot` / `GET /api/v1/events`）において, When Issue 選定直後・Stage A・Review Gate・Stage B・DoD 実行開始の各工程へ遷移したとき, Then `daemon_state.json` へ `in_progress_issues` と `active_sessions` が原子的保存されて進行中レーン（`design_review` / `implement_verify`、`"dod"` は `implement_verify` 85%）および SSE（1 秒ファイル更新検知・既定パス解決・ファイル不在耐性含む）へリアルタイム反映し、サイクル終了時に `active_sessions` と `in_progress_issues` がクリアされること。
- [x] **AC-6:** Given Stage B の設計図書差分更新・規約準拠実装・既存 PBI Frontmatter 整備・テスト追加が完了した状態において, When Docker コンテナ内で `npm run build`、全自動テスト（`python3 -m unittest discover -s tests -p "test_*.py"`）、および `verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、追加および既存テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-013`（常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能）、`REQ-FNC-014`（24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能）、`REQ-NFR-008`（マルチエージェント相互牽制・生成と検証の分離統制）
  - `MOD-AUT-001`（24H365D自律開発統制・レポーティングモジュール）、`MOD-AUT-002`（24H365D自律開発運用GUI監視・環境隔離監視モジュール）、`MOD-DOC-001`（設計図書規約・RTM検査モジュール）
  - 対象ファイル：`docs/templates/tpl_98_pbi_template.md`, `docs/backlog/todo/PBI-001_sample.md`, `docs/backlog/done/PBI-002`〜`PBI-029`, `scripts/autonomous_daemon.py`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_gui_server.py`, `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`, `tests/test_stage_a_human_gate.py`, `docs/01_requirements/`〜`docs/05_traceability/`
- **DB/外部IF変更の有無:** `execute_master_daemon_cycle` へのオプション引数 `state_json_path: Optional[Path] = None` 追加、および PBI YAML Frontmatter 必須キー `related_issue_numbers` の追加（外部 HTTP/MCP スキーマの破壊的変更なし）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC07` 追加）、`REQ-FNC-014`（`REQ-FNC-014-AC07` 追加）、`REQ-NFR-008`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `MOD-DOC-001`, `PRG-AUT-001`, `PRG-AUT-003`, `PRG-AUT-004`, `PRG-DOC-001`, `FN-AUT-002`, `FN-AUT-006`, `FN-AUT-007`, `FN-AUT-029`, `FN-AUT-039`, `FN-AUT-047`, `FN-AUT-054`, `FN-DOC-012`, `FN-AUT-103`〜`FN-AUT-107`, `INT-AUT-103`〜`INT-AUT-107`
- **追加・更新したテストID:** `TEST-UT-014` (`TRS-UT-014-R01`), `TEST-IT-011` (`TRS-IT-011-R01`), `TEST-ST-022` (`TRS-ST-022-R01`)
