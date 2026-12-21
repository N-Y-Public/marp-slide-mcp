---
pbi_id: "PBI-045"
title: "自律開発周辺スクリプト(GUI・プロセス管理・レポート生成)の設定パス安全解決・設定参照不統一の是正"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [46]
related_req_ids: ["REQ-FNC-011", "REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015", "REQ-NFR-005", "REQ-NFR-009"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-022", "TEST-IT-018", "TEST-ST-030"]
---

# [PBI-045] 自律開発周辺スクリプト(GUI・プロセス管理・レポート生成)の設定パス安全解決・設定参照不統一の是正

> 関連 GitHub Issue: [#46 - fix: 自律開発周辺スクリプト(GUI・プロセス管理・レポート生成)の設定パス安全解決・設定参照不統一の是正](https://github.com/N-Y-Public/marp-slide-mcp/issues/46)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 設定ファイルで指定する各出力先パスの境界確認が周辺ツールまで統一されておらず、保存先と読込先のずれも残っていた。

### 作業内容
- 全周辺ツールのパス解決を共通の境界検証処理へ統一し、相対基準の判定と出力先参照を一致させる。

### 未対応時の影響・実害
- 手動編集された設定による領域外アクセスや、日報の生成先と閲覧先の不一致が発生する。

### 実施による効果
- 全ツールで安全なパス検証と一貫した参照先が保たれ、堅牢性と保守性が高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモン（`scripts/autonomous_daemon.py`）、定期レポート生成ツール（`scripts/generate_reports.py`）、および運用監視 GUI（`scripts/autonomous_gui_server.py` / `scripts/daemon_process_manager.py`）を運用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** `scripts/autonomous_config.json` から読み込まれるすべてのファイルパス・ディレクトリパス設定（`daemon.state_file_path`、`daemon.pr_drafts_dir`、`repositories[].state_file_path`、`daily_report.template_path`、`daily_report.output_dir`、`weekly_report.template_path`、`weekly_report.output_dir`）の解決を共通のリポジトリ境界検証付きヘルパー（`resolve_configured_repo_path()`, `FN-AUT-111`）へ統一し、レポート生成側・GUI 閲覧/返答側・デーモンフィードバック走査側の出力先参照と `repo_root.resolve()` 基準の相対パス判定を完全に整合させたい
- **なぜなら (So that):** Issue #40（`PBI-033`）で `autonomous_daemon.py` および `autonomous_dev_loop.py` へ導入した境界検証が周辺スクリプト群へ行き渡っておらず、手動編集された設定ファイルによるリポジトリ外へのパストラバーサル遮断漏れ、カスタム `output_dir` 変更時の生成先と読込先の乖離、および相対パス `repo_root` 指定時の `is_relative_to` / `relative_to` 判定不整合が残存しているため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - `scripts/autonomous_gui_server.py` の `_get_state_file_signature()`、`build_dashboard_snapshot()`、`append_report_reply_and_sync_state()`、`handle_gui_http_request()`（Issue #46 本文記載の `dispatch_http_request()` に該当）が `daemon.state_file_path`、`daemon.pr_drafts_dir`、`repositories[].state_file_path` を境界検証なしで `repo_root / ...` へ結合している。
   - `scripts/autonomous_gui_server.py` の `list_all_reports()`（Issue #46 本文記載の `_collect_reports()` に該当）および `_resolve_report_file_path()`、さらに `scripts/autonomous_daemon.py` の `scan_and_apply_daily_feedbacks()` が `daily_report.output_dir` / `weekly_report.output_dir` を参照せず `docs/reports/{daily,weekly}` を固定直書きしている。
   - `scripts/daemon_process_manager.py` の `_DaemonProcessRegistry.pid_lock_path()` が `daemon.state_file_path` を未検証で `repo_root / rel_state` へ結合している。
   - `scripts/generate_reports.py` の `generate_daily_and_weekly_reports()` が `daily_report` / `weekly_report` の `template_path`・`output_dir` を未検証で結合し、`relative_to(repo_root)` も `.resolve()` なしで呼び出している。
   - `scripts/autonomous_daemon.py` の `execute_master_daemon_cycle()` 内で `pbi_path.is_relative_to(repo_root)` / `relative_to(repo_root)` および `done_matches[0].relative_to(repo_root)` が `repo_root.resolve()` 基準で比較・変換されていない。
2. **実害:**
   - 手動編集された設定ファイルに `../outside` やリポジトリ外絶対パスが含まれた場合、GUI サーバー・プロセスマネージャー・レポート生成ツールがリポジトリ外へファイル読込・ロック生成・テンプレート参照・出力を実行してしまう。
   - `daily_report.output_dir` や `weekly_report.output_dir` をカスタム変更すると、レポート生成先と GUI 閲覧/返答先・デーモンフィードバック走査先が食い違う。
   - 相対パスの `repo_root` を渡した場合、`is_relative_to(repo_root)` や `relative_to(repo_root)` が `False` または `ValueError` を起こし、ログや PR ドラフトへ絶対パスが残留する恐れがある。
3. **どう直すか（対応方針）:**
   - ① `resolve_configured_repo_path()`（`FN-AUT-111`）を循環インポートが発生しない共通下層モジュール（`scripts/sandbox_monitor.py` 等）へ配置し、`scripts/autonomous_daemon.py` からの再エクスポート互換を維持した上で、NUL 文字拒否・絶対パス拒否（Windows ドライブ文字付き・UNC パス・POSIX 先頭 `/`）・`repo_root.resolve()` 境界包含検証・`mask_sensitive_text()` によるホスト絶対パス非露出化を統一適用する。
   - ② `scripts/autonomous_gui_server.py`、`scripts/daemon_process_manager.py`、`scripts/generate_reports.py` の全設定パス解決を `resolve_configured_repo_path()` へ統一し、GUI HTTP ハンドラーの `ValueError [ERR-VAL-006]` は HTTP `403` JSON（ホストパス非露出）へ変換する。
   - ③ `list_all_reports()`・`_resolve_report_file_path()`・`append_report_reply_and_sync_state()`・`scan_and_apply_daily_feedbacks()` が設定ファイルの `daily_report.output_dir` / `weekly_report.output_dir` を参照するよう統一する。
   - ④ `generate_reports.py`・`autonomous_daemon.py`・`autonomous_gui_server.py` の `is_relative_to` / `relative_to` を `repo_root.resolve()` 基準へ統一し、正常系・異常系を網羅する回帰テストを追加する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 共通設定パス安全解決関数（`resolve_configured_repo_path()`, `FN-AUT-111`）の共通化と堅牢化:**
  - `scripts/autonomous_daemon.py` が `scripts/generate_reports.py` をトップレベルでインポートしている構造に伴う循環インポートを回避するため、実体を依存最下層の共通モジュール（`scripts/sandbox_monitor.py`）へ配置し、`scripts/autonomous_daemon.py` から再エクスポートして既存インポート互換を維持する。
  - 以下の検証を必須とする:
    - 空文字または `None` の場合は既定相対パス（`default_rel_path`）へフォールバックする。
    - NUL 文字（`\x00`）を含む値、POSIX 絶対パス（`/` 開始）、Windows ドライブ絶対パス（バックスラッシュ形式およびスラッシュ形式）および UNC パス（`\\server\share`）を含む絶対パスを `ValueError("[ERR-VAL-006] ...")` で拒否する。
    - `(resolved_root / candidate_path).resolve()` が `resolved_root = repo_root.resolve()` 配下に厳密包含される（`is_relative_to(resolved_root)` が `True` かつリポジトリ外へのシンボリックリンク脱出も含めて遮断）ことを検証し、逸脱時は `ValueError("[ERR-VAL-006] ...")` を送出する。
    - 送出するエラーメッセージには `mask_sensitive_text()` を適用し、ホスト固有絶対パスや PII を露出しない（Q-09）。
- **2. `scripts/autonomous_gui_server.py`（`MOD-AUT-002` / `PRG-AUT-004`）の設定パス安全解決・出力先参照統一:**
  - `_get_state_file_signature()`（`FN-AUT-107`）: `daemon.state_file_path` を `resolve_configured_repo_path()` で解決する。
  - `build_dashboard_snapshot()`（`FN-AUT-008`）: `daemon.pr_drafts_dir` および各 `repositories[].state_file_path` を `resolve_configured_repo_path()` で解決する。
  - `append_report_reply_and_sync_state()`（`FN-AUT-009`）: `daemon.state_file_path` を `resolve_configured_repo_path()` で解決する。また、カスタム `output_dir` 名（例: `docs/custom_reports/d_out`）利用時に種別誤判定を防ぐため、`report_path.parent.name == "daily"` ではなく `report_id`（`DR-` 開始は `"daily"`、それ以外は `"weekly"`）に基づいてレポート種別を判定する。
  - `handle_gui_http_request()`（`FN-AUT-010`、Issue #46 本文記載の `dispatch_http_request()` に該当）: `daemon.state_file_path` の解決を既存の例外捕捉 `try:` ブロック内へ移動して `resolve_configured_repo_path()` で解決し、境界逸脱・絶対パス指定時の `ValueError [ERR-VAL-006]` を HTTP `403`（`{"error_code": "ERR-VAL-006", ...}`、ホストパス非露出）として返却する（`except ValueError` の 403 判定条件へ `"リポジトリルート外"` を追加）。
  - `list_all_reports()`（`FN-AUT-049`、Issue #46 本文記載の `_collect_reports()` に該当）および `_resolve_report_file_path()`（`FN-AUT-050`）: ハードコードされた `docs/reports/{daily,weekly}` を廃止し、`load_gui_config(repo_root)` の `daily_report.output_dir`（既定 `docs/reports/daily`）および `weekly_report.output_dir`（既定 `docs/reports/weekly`）を `resolve_configured_repo_path()` で安全解決して走査・探索する（`cand.is_relative_to(allowed_dir)` で境界検証を実施）。
  - `_parse_report_file()`（`FN-AUT-048`）: `file_path.relative_to(repo_root)` を `file_path.resolve().relative_to(repo_root.resolve()).as_posix()` へ統一する。
- **3. `scripts/daemon_process_manager.py`（`MOD-AUT-002` / `PRG-AUT-007`）の設定パス安全解決統一:**
  - `_DaemonProcessRegistry.pid_lock_path()` が `state_json_path is None` のときに `daemon.state_file_path` を `resolve_configured_repo_path()` で安全解決し、その親ディレクトリ配下へ `daemon.pid.json`（および `stop_signal_path()` 経由の `daemon.stop.signal`）を配置する。`state_json_path` が呼び出し元から明示指定された場合の既存互換は維持する。
- **4. `scripts/generate_reports.py`（`MOD-AUT-001` / `PRG-AUT-002`）の設定パス安全解決・正規化比較統一:**
  - `generate_daily_and_weekly_reports()`（`FN-AUT-004`）において、`daily_report.template_path`・`daily_report.output_dir`・`weekly_report.template_path`・`weekly_report.output_dir` の全 4 パスを `resolve_configured_repo_path()` で安全解決する。
  - `generated_files` の相対パス算出を `daily_out_path.resolve().relative_to(repo_root.resolve()).as_posix()` および `weekly_out_path.resolve().relative_to(repo_root.resolve()).as_posix()` へ統一する。
- **5. `scripts/autonomous_daemon.py`（`MOD-AUT-001` / `PRG-AUT-003`）の設定参照統一・正規化比較統一:**
  - `scan_and_apply_daily_feedbacks()`（`FN-AUT-036`）のハードコード `docs/reports/{daily,weekly}` を廃止し、`load_autonomous_config(repo_root)` の `daily_report.output_dir` / `weekly_report.output_dir` を `resolve_configured_repo_path()` で安全解決して走査する。
  - `execute_master_daemon_cycle()`（`FN-AUT-039`）内の `pbi_path.is_relative_to(repo_root)` / `relative_to(repo_root)` および `done_matches[0].relative_to(repo_root)` を `resolved_root = repo_root.resolve()` 基準の `.resolve()` 比較・変換へ統一する。
- **6. 設計図書・回帰テスト・RTM の差分更新（Stage B 実施対象）:**
  - 影響する詳細設計書（`02_internal_interface_specification.md`, `03_program_specification.md`）、テスト仕様書・テスト成績書（`04_test/01_test_specification.md`, `04_test/02_test_report.md`）、および RTM（`05_traceability/01_traceability_matrix.md`）を差分更新し、`tests/test_autonomous_dev_system.py` と `tests/test_autonomous_ops_gui.py` へ回帰テストを追加する。

### 2.2 やらないこと (Out of Scope)
- MCP サーバー本体（`src/index.ts`、Issue #45 / `PBI-044` で対応済み）、PPTX コンバーター（`pptx_converter/`）、Marp テーマ（`themes/`）、GUI フロントエンド（`gui/`）の変更。
- `scripts/autonomous_config.json` の既定パス値およびスキーマ構造の変更（既存設定・既存テストとの 100% 後方互換を維持）。
- `_evaluate_sessions_with_auto_quarantine()`（`FN-AUT-110`）内の `worktree_rel_path` 検査仕様変更（脱獄検知・自動隔離用の検査入力として現行挙動を維持）。
- テストハーネス等で呼び出し元から明示的に `state_json_path` 引数を渡す既存 Python API の引数契約変更。
- 新規外部パッケージの導入（Python 標準ライブラリのみを使用する）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. `resolve_configured_repo_path()` による拒否時の例外型およびエラーコードは `ValueError`（メッセージ先頭 `[ERR-VAL-006]`）とし、GUI HTTP リクエスト経由時は HTTP `403`（`error_code: "ERR-VAL-006"`）で返却する。
  2. `autonomous_config.json` 内の設定パスが空文字または未指定の場合は既定相対パスへフォールバックし、絶対パス（POSIX 先頭 `/`・Windows ドライブ絶対パス・UNC パス）および NUL 文字・リポジトリ外脱出パスは設定値として拒否する。
- **【多義】**:
  - Issue #46 本文中の `_collect_reports()` は実装上の `list_all_reports()`（`FN-AUT-049`）および連携する `_resolve_report_file_path()`（`FN-AUT-050`）を指し、`dispatch_http_request()` は実装上の `handle_gui_http_request()`（`FN-AUT-010`）を指すものとして対象範囲を確定する。
- **【暗黙】**:
  1. `scripts/autonomous_daemon.py` が `scripts/generate_reports.py` をトップレベルインポートしているため、循環インポートを回避すべく `resolve_configured_repo_path()` の実体を下層共通モジュール（`scripts/sandbox_monitor.py`）へ配置し、`autonomous_daemon.py` から再エクスポートして後方互換を保つ。
  2. `append_report_reply_and_sync_state()` においてカスタム `output_dir` 指定時に親ディレクトリ名（`daily` / `weekly`）へ依存した種別判定を行うと誤判定が発生するため、`report_id` プレフィックス（`DR-` か `WR-` か）で種別判定を行う。
  3. 相対 `repo_root` との比較を正しく機能させるため、`pbi_path` だけでなく `repo_root` 側も必ず `.resolve()` で正規化してから `is_relative_to()` / `relative_to()` を実行する。
- **【矛盾】**:
  - `generate_reports.py` が設定ファイルの `daily_report.output_dir` / `weekly_report.output_dir` を参照して書き出す一方、GUI 側（`list_all_reports()`, `_resolve_report_file_path()`）とデーモン側（`scan_and_apply_daily_feedbacks()`）が `docs/reports/{daily,weekly}` を固定直書きしていた不整合を解消する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_gui_server.py` の `_get_state_file_signature()`、`build_dashboard_snapshot()`、`append_report_reply_and_sync_state()`、および `handle_gui_http_request()` が稼働している状態, When `scripts/autonomous_config.json` の `daemon.state_file_path`・`daemon.pr_drafts_dir`・`repositories[].state_file_path` へリポジトリ外脱出パス（`../outside`）または絶対パス（`/tmp/outside.json`）を設定して各処理を実行した場合と、リポジトリ内のカスタム相対パスを設定して実行した場合, Then 不正パス指定時は `ValueError`（`[ERR-VAL-006]`）が送出され（`handle_gui_http_request()` 経由時は HTTP `403` かつ `error_code: "ERR-VAL-006"` の JSON を返し、レスポンスにホスト固有絶対パスを含まない）、カスタム相対パス時は設定値通りのパスで正常動作すること。
- [x] **AC-2:** Given `scripts/daemon_process_manager.py` の `_DaemonProcessRegistry.pid_lock_path()` および `stop_signal_path()` が `state_json_path=None` で呼び出される状態, When `scripts/autonomous_config.json` の `daemon.state_file_path` へリポジトリ外脱出パス（`../outside/state.json`）または絶対パス（`/tmp/outside.json`）を設定した場合と、リポジトリ内のカスタム相対パス（`docs/custom_state/daemon_state.json`）を設定した場合, Then 不正パス指定時は `ValueError`（`[ERR-VAL-006]`）で遮断され、有効なカスタム相対パス時は設定ファイル親ディレクトリ配下へ `daemon.pid.json` および `daemon.stop.signal` のパスが解決されること。
- [x] **AC-3:** Given `scripts/generate_reports.py` の `generate_daily_and_weekly_reports()` へ相対パスまたは正規化済み `Path` の `repo_root` を渡した状態, When `daily_report` または `weekly_report` の `template_path`・`output_dir` へリポジトリ外脱出パス（`../outside`）または絶対パス（`/tmp/outside`）を設定した場合と、リポジトリ内の有効なカスタム相対パスを設定した場合, Then 不正パス指定時はテンプレート読込およびファイル作成を行わずに `ValueError`（`[ERR-VAL-006]`）で遮断され、有効な設定時は相対 `repo_root` 指定時であっても `generated_files` が `repo_root.resolve()` 基準の POSIX 相対パスとして返却されること。
- [x] **AC-4:** Given `scripts/autonomous_config.json` の `daily_report.output_dir` および `weekly_report.output_dir` をリポジトリ内のカスタム相対パス（例: `docs/custom_reports/d_out` および `docs/custom_reports/w_out`）へ変更した一時リポジトリ環境, When `generate_daily_and_weekly_reports()` で日報・週報を生成した上で、GUI の `list_all_reports()`・`_resolve_report_file_path()`・`append_report_reply_and_sync_state()`（`[APPROVE: ...]` 返答追記）およびデーモンの `scan_and_apply_daily_feedbacks()` を実行したとき, Then カスタム出力先の日報・週報ファイルが漏れなく検出・閲覧・返答追記・種別判定・状態同期されること。
- [x] **AC-5:** Given `scripts/autonomous_daemon.py` の `execute_master_daemon_cycle()` へカレント作業ディレクトリ基準の相対 `Path`（例: `Path(".")` や `Path("tmp_repo")`）を `repo_root` として渡した状態, When PBI 起票および `done/` 配下 PBI 探索を含む 1 サイクルを実行したとき, Then `pbi_path` および `done_matches[0]` の `is_relative_to` / `relative_to` 比較が `repo_root.resolve()` 基準で正しく判定・相対 POSIX パス化され、PR ドラフトおよびコンソール出力へホスト固有絶対パスが露出しないこと。
- [x] **AC-6:** Given `PBI-045` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、全テスト合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-011`, `REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`, `REQ-NFR-005`, `REQ-NFR-009` / `MOD-AUT-001`（`PRG-AUT-002`: `FN-AUT-004`、`PRG-AUT-003`: `FN-AUT-036`, `FN-AUT-039`, `FN-AUT-111`）・`MOD-AUT-002`（`PRG-AUT-004`: `FN-AUT-008`, `FN-AUT-009`, `FN-AUT-010`, `FN-AUT-048`, `FN-AUT-049`, `FN-AUT-050`, `FN-AUT-107`、`PRG-AUT-005`、`PRG-AUT-007`: `FN-AUT-089`〜`FN-AUT-091`）
- **変更対象ファイル候補（Stage B）:** `scripts/sandbox_monitor.py`（共通ヘルパー配置検討）, `scripts/autonomous_daemon.py`, `scripts/autonomous_gui_server.py`, `scripts/daemon_process_manager.py`, `scripts/generate_reports.py`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`, `docs/01_requirements/01_requirements_specification.md`（必要時）, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** 外部I/F（CLI 引数・REST/SSE API エンドポイント・設定ファイルスキーマ）の正常系契約は 100% 後方互換を維持。異常系のみ、設定ファイル由来の絶対パスおよびリポジトリ外脱出パスを `ERR-VAL-006`（HTTP 経由時は 403）で拒否する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-011`, `REQ-FNC-013`（`REQ-FNC-013-AC13` 追加）, `REQ-FNC-014`（`REQ-FNC-014-AC12` 追加）, `REQ-FNC-015`, `REQ-NFR-005`, `REQ-NFR-009`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `PRG-AUT-002`, `PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-005`, `PRG-AUT-007`, `FN-AUT-004`, `FN-AUT-008`〜`010`, `FN-AUT-036`, `FN-AUT-039`, `FN-AUT-048`〜`050`, `FN-AUT-053`, `FN-AUT-054`, `FN-AUT-089`〜`091`, `FN-AUT-107`, `FN-AUT-111`（`INT-AUT-002`, `004`, `005`, `032`, `046`〜`048`, `051`, `052`, `055`, `089`〜`091`, `107`, `111`）
- **追加・更新したテストID:** `TEST-UT-022` (`TRS-UT-022-R01`), `TEST-IT-018` (`TRS-IT-018-R01`), `TEST-ST-030` (`TRS-ST-030-R01`)
- **実施記録:** Stage A `[A-Plan]` 独立レビュー PASS 後に人間承認受領 → Stage B `[B1-Req]`〜`[B4-Impl]`（`resolve_configured_repo_path` の `sandbox_monitor.py` 移設・`autonomous_daemon.py` 再エクスポート・全4周辺スクリプトへの適用・`output_dir` 参照統一・`repo_root.resolve()` 正規化比較統一）および `[B5-Test]`（`TEST-UT-022`, `TEST-IT-018`, `TEST-ST-030` 実装・テスト仕様書/成績書更新）完了。
