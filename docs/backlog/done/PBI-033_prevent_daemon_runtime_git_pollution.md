---
pbi_id: "PBI-033"
title: "デーモン実行時生成物(daemon_state.json / pr_drafts)によるGit作業ツリー汚染の解消"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [40]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-017", "TEST-IT-013", "TEST-ST-025"]
---

# [PBI-033] デーモン実行時生成物(daemon_state.json / pr_drafts)によるGit作業ツリー汚染の解消

> 関連 GitHub Issue: [#40 - fix: デーモン実行時生成物(daemon_state.json / pr_drafts)がGit作業ツリーを汚染する問題の解消](https://github.com/N-Y-Public/marp-slide-mcp/issues/40)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 実行時に自動生成される状態データや下書きが履歴管理の差分へ残り、作業枝切替や完了判定のノイズになっていた。

### 作業内容
- 実行時生成物を履歴管理から除外し、ファイル不在時の自動初期化と設定基準の安全な保存先解決へ統一する。

### 未対応時の影響・実害
- 未保存差分が常に残り、誤った履歴混入や判定ノイズの原因になる。

### 実施による効果
- 作業領域を常に清潔に保ち、安全な切り替えと正確な完了判定を維持できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモン（`scripts/autonomous_daemon.py`）および運用監視 GUI（`scripts/autonomous_gui_server.py`）を運用するメンテナー
- **〜したい (I want to):** デーモン実行時に自動生成・更新されるランタイム生成物（`docs/reports/daemon_state.json`、原子的書き込み一時ファイル `docs/reports/.tmp_*.json`、および `docs/reports/pr_drafts/PR_issue_*.md`）を Git 管理対象から切り離して `.gitignore` で除外しつつ、状態ファイル不在時の自動初期化と設定ファイル（`daemon.state_file_path` / `daemon.pr_drafts_dir`）準拠のパス解決を統一したい
- **なぜなら (So that):** デーモン稼働後に `git status` や IDE ソース管理パネルへ未コミット差分（`M` / `??`）が残留せず、ブランチ切り替え阻害・誤コミットリスク・`verify_stage_b_completion()` の `git status --porcelain` 判定ノイズを根本解消できるため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - 過去のコミットで `docs/reports/daemon_state.json`（旧 Issue #26 の `"completed_issues": [26]` を保持）および `docs/reports/pr_drafts/PR_issue_23_PBI-026.md` が Git 追跡対象へ混入しており、かつ `.gitignore` には `docs/reports/daemon.pid.json` と `docs/reports/daemon.stop.signal` しか記載されていない。
   - このため 24H365D 自律開発デーモンを実行するたびに作業ツリーが汚染され、さらに `scripts/autonomous_daemon.py`（`generate_pr_draft_file`, `main`）および `scripts/autonomous_dev_loop.py`（`run-daemon`）が `scripts/autonomous_config.json` の `daemon.state_file_path`・`daemon.pr_drafts_dir` を参照せず固定パスを直書きしている不整合も残存している。
2. **実害:**
   - `git status` 上に常に `M docs/reports/daemon_state.json` や `?? docs/reports/pr_drafts/PR_issue_*.md` が残留し、ブランチ切り替えの阻害・誤コミットリスク・`verify_stage_b_completion()` による `git status --porcelain` 比較ノイズの原因となっている。
3. **どう直すか（対応方針）:**
   - 既存の配置先（`docs/reports/`）および既存テスト・監視 GUI との 100% 後方互換を維持した上で、①`.gitignore` へランタイム生成物除外ルール（`docs/reports/daemon_state.json`, `docs/reports/.tmp_*.json`, `docs/reports/pr_drafts/*.md`, `!docs/reports/pr_drafts/.gitkeep`）を追加する。
   - ②追跡中の `docs/reports/daemon_state.json` と `docs/reports/pr_drafts/PR_issue_23_PBI-026.md` を Git 追跡対象から除外し、`docs/reports/pr_drafts/.gitkeep` を配置する。
   - ③`generate_pr_draft_file()`・`autonomous_daemon.main()`・`autonomous_dev_loop.main()`（`run-daemon`）のパス解決を設定ファイル基準（リポジトリ外脱出検査付き）へ統一する。
   - ④ファイル不在時の自動初期化と実 Git 作業ツリー非汚染を自動テストで回帰保証する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. `.gitignore` のランタイム生成物除外ルール拡充:**
  - `docs/reports/daemon_state.json`、`docs/reports/.tmp_*.json`、`docs/reports/pr_drafts/*.md`、および `!docs/reports/pr_drafts/.gitkeep` を既存の `docs/reports/daemon.pid.json`・`docs/reports/daemon.stop.signal` と同一セクションへ整理する。
- **2. 追跡済みランタイム生成物の除外とディレクトリ保持:**
  - `docs/reports/daemon_state.json` および `docs/reports/pr_drafts/PR_issue_23_PBI-026.md` を `git rm` により Git 追跡対象から除外し、ディレクトリ保持用の `docs/reports/pr_drafts/.gitkeep` を新規配置する。
- **3. パス解決統一・パストラバーサル防止・状態ファイル不在時フォールバック保証:**
  - `scripts/autonomous_daemon.py` の `generate_pr_draft_file()`（`FN-AUT-038`）・`main()`（`FN-AUT-040`）、および `scripts/autonomous_dev_loop.py` の `main()`（`FN-AUT-015` の `run-daemon` サブコマンド）が `load_autonomous_config()` の `daemon.pr_drafts_dir` / `daemon.state_file_path` を解決し、リポジトリ外へのパストラバーサルを `ValueError` で遮断する。
  - `daemon_state.json` 未作成状態からデーモンおよび監視 GUI サーバー（`_load_state_file()`, `_get_state_file_signature()`, `build_dashboard_snapshot()`, `append_report_reply_and_sync_state()`）が例外なく起動・自動生成できることを保証する。
- **4. 再発防止回帰テスト追加:**
  - `tests/test_autonomous_dev_system.py` および `tests/test_autonomous_ops_gui.py` へ、実 Git 作業ツリー非汚染検証・不在時自動初期化・カスタムパス設定・リポジトリ外脱出遮断の回帰テストを追加する。
- **5. 設計図書・テスト図書・RTM の差分更新:**
  - `docs/01_requirements/01_requirements_specification.md`、`docs/03_detail_design/02_internal_interface_specification.md`、`docs/03_detail_design/03_program_specification.md`、`docs/03_detail_design/05_file_format_specification.md`、`docs/04_test/01_test_specification.md`、`docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md` を差分更新する（方式設計書は変更不要のため Stage B-2 は `[B2-Arch]chore: N/A` 空コミット）。

### 2.2 やらないこと (Out of Scope)
- 監視 GUI カンバン「完了・PR」レーンのデータソースを GitHub Closed Issue 基準へ統一する改修（関連 Issue #44 にて別途対応）。
- 日報（`docs/reports/daily/*.md`）および週報（`docs/reports/weekly/*.md`）の `.gitignore` 除外または保存先変更。
- `daemon_state.json` のスキーマ変更および既定配置先ディレクトリ（`docs/reports/`）の別ディレクトリ移行（既存テスト・GUI・ドキュメントとの 100% 後方互換を維持）。
- MCP サーバー本体（`src/`）、PPTX コンバーター（`pptx_converter/`）、GUI フロントエンド（`gui/`）への変更。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. 非汚染化方式は既定パス（`docs/reports/`）維持＋`.gitignore` 除外＋不在時自動初期化を採用する（保存先別ディレクトリ分離ではなく既存テスト・`daemon.pid.json` との一貫性を優先）。
  2. 既存追跡済みの `docs/reports/pr_drafts/PR_issue_23_PBI-026.md` も旧ランタイム生成物として Git 追跡対象から除外し、`docs/reports/pr_drafts/.gitkeep` でディレクトリを維持する。
  3. 設定ファイル由来の `daemon.state_file_path` / `daemon.pr_drafts_dir` が `repo_root` 外へ脱出する場合は `ValueError` で遮断する。
- **【多義】**:
  - 除外対象のランタイム生成物を `docs/reports/daemon_state.json`・`docs/reports/.tmp_*.json`・`docs/reports/pr_drafts/*.md`（`.gitkeep` 除く）の 3 パターンへ明確化する（既存の `daemon.pid.json`・`daemon.stop.signal` と併せて計 5 ルール）。
- **【暗黙】**:
  - クリーンチェックアウト直後は `docs/reports/daemon_state.json` が不在となるため、デーモン・監視 GUI・SSE 更新署名・レポート返答同期のすべてがファイル不在時に例外 0 件で動作し、初回書き込み時に親ディレクトリを含めて自動生成する前提を明文化する。
- **【矛盾】**:
  - `scripts/autonomous_config.json` に定義済みの `daemon.state_file_path`・`daemon.pr_drafts_dir` を `scripts/autonomous_daemon.py`（`generate_pr_draft_file`, `main`）と `scripts/autonomous_dev_loop.py`（`run-daemon`）が参照せず固定パスを直書きしていた不整合を解消する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given リポジトリの `.gitignore` および Git 追跡ファイル一覧が更新された状態, When `git ls-files docs/reports/daemon_state.json docs/reports/pr_drafts` および `.gitignore` の内容検査を実行したとき, Then `docs/reports/daemon_state.json` および `docs/reports/pr_drafts/PR_issue_*.md` は Git 追跡対象に含まれず、`docs/reports/pr_drafts/.gitkeep` が追跡されており、`.gitignore` に `docs/reports/daemon_state.json`・`docs/reports/.tmp_*.json`・`docs/reports/pr_drafts/*.md`・`!docs/reports/pr_drafts/.gitkeep` が定義されていること。
- [x] **AC-2:** Given 本リポジトリの `.gitignore` を適用した一時 Git リポジトリで `docs/reports/daemon_state.json` と `docs/reports/pr_drafts/` が未作成の状態, When `run_master_orchestrator_daemon()`（シミュレーションワーカーによるチェックポイント保存・状態永続化・PR ドラフト生成を含む）を 1 サイクル実行した直後に `git status --porcelain` を実行したとき, Then `docs/reports/daemon_state.json` および `docs/reports/pr_drafts/PR_issue_*.md` がローカルへ生成される一方、`git status --porcelain` の出力にこれらランタイム生成物および `.tmp_*.json` が 1 件も含まれないこと。
- [x] **AC-3:** Given `docs/reports/daemon_state.json` が物理的に存在しない一時リポジトリ環境, When 監視 GUI の `_load_state_file()`・`_get_state_file_signature()`・`build_dashboard_snapshot()`・`append_report_reply_and_sync_state()` を順次実行したとき, Then ファイル不在による例外は 0 件であり、初期読み込みは正規化済み空状態辞書（`completed_issues: []`）を返し、レポート返答同期の初回書き込み時に親ディレクトリを含めて `daemon_state.json` が原子的に生成されること。
- [x] **AC-4:** Given `scripts/autonomous_config.json` にカスタム相対パス `daemon.state_file_path` および `daemon.pr_drafts_dir` が設定された一時リポジトリ環境（およびリポジトリ外脱出パス `../outside` が設定された異常系環境）, When `generate_pr_draft_file()`・`autonomous_daemon.main()`・`autonomous_dev_loop.main()`（`run-daemon`）を実行したとき, Then 有効なリポジトリ内相対パス時は設定値通りの出力先へ PR ドラフトと状態ファイルが生成され、リポジトリ外脱出パス指定時は `ValueError` でリポジトリ外書き込みが遮断されること。
- [x] **AC-5:** Given `PBI-033` の設計図書差分更新・規約準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存および追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013` / `MOD-AUT-001` / `PRG-AUT-001`（`FN-AUT-015` / `INT-AUT-009`）・`PRG-AUT-003`（`FN-AUT-007`, `FN-AUT-038` / `INT-AUT-034`, `FN-AUT-040` / `INT-AUT-035`） / `DAT-FIL-005`（`DAT-FIL-005-F04`）・`DAT-FIL-007`
- **変更対象ファイル候補（Stage B）:** `.gitignore`, `docs/reports/daemon_state.json`（追跡解除）, `docs/reports/pr_drafts/PR_issue_23_PBI-026.md`（追跡解除）, `docs/reports/pr_drafts/.gitkeep`（新規）, `scripts/autonomous_daemon.py`, `scripts/autonomous_dev_loop.py`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/05_file_format_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** なし（既存 CLI オプション `--state-json`・既定ファイルパス・GUI REST/SSE API 契約を 100% 維持。Git 追跡管理および設定パス解決の整合化）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC09` 追加）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `PRG-AUT-001`, `PRG-AUT-003`, `FN-AUT-007`, `FN-AUT-015`, `FN-AUT-038`, `FN-AUT-040`, `FN-AUT-111`, `INT-AUT-009`, `INT-AUT-034`, `INT-AUT-035`, `INT-AUT-111`, `DAT-FIL-005-F04`, `DAT-FIL-007`
- **追加・更新したテストID:** `TEST-UT-017` (`TRS-UT-017-R01`), `TEST-IT-013` (`TRS-IT-013-R01`), `TEST-ST-025` (`TRS-ST-025-R01`)
