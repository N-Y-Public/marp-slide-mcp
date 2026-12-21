---
pbi_id: "PBI-049"
title: "監視GUIカンバン「完了・PR」レーンのデータソースをGitHub Closed Issue基準へ統一しローカル状態依存の不整合を解消"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [44]
related_req_ids: ["REQ-FNC-014", "REQ-NFR-009"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-UT-026", "TEST-IT-022", "TEST-ST-034"]
---

# [PBI-049] 監視GUIカンバン「完了・PR」レーンのデータソースをGitHub Closed Issue基準へ統一しローカル状態依存の不整合を解消

> 関連 GitHub Issue: [#44 - fix: 監視GUIカンバン「完了・PR」レーンのデータソースをGitHubのClosed Issue基準へ統一しローカル状態依存の不整合を解消](https://github.com/N-Y-Public/marp-slide-mcp/issues/44)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 監視画面の完了欄がローカル記録の残骸に依存し、実際の課題管理上の完了状態や関連変更提案と食い違っていた。

### 作業内容
- 完了欄の一次参照先を課題管理サービスの実完了履歴へ統一し、通信障害時のみローカル記録へ安全に切り替える。

### 未対応時の影響・実害
- 手動対応済み案件や統合済み変更提案が画面へ正しく反映されず、進捗誤認を招く。

### 実施による効果
- 監視画面の完了欄が実態と一致し、正確な進捗把握が可能になる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発運用監視 GUI（`SCR-008`, `scripts/autonomous_gui_server.py`）を利用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** カンバン右端の「完了・PR」（`done_pr`）レーンの一次データソースを GitHub REST API の Closed Issue（および関連 Open/Merged PR）へ統一し、ローカル `daemon_state.json` の `completed_issues` 残骸依存による誤表示（`Issue #26` 固定補完）を解消し、オフライン・API 障害時のみローカル状態へ安全フォールバックしたい
- **なぜなら (So that):** 手動対応や PR マージで GitHub 上にてクローズされた Issue の実タイトル・実状態・関連 PR が監視 GUI カンバン「完了・PR」レーンへ正確に反映され、ローカル状態ファイル由来の不整合表示を防げるため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - `scripts/autonomous_gui_server.py` の `build_dashboard_snapshot()` は、GitHub REST API から Open Issue（`fetch_open_issues_from_github`）と Open PR（`fetch_open_pulls_from_github`）のみを取得している。
   - 一方、「完了・PR」レーンに表示する完了済み Issue についてはローカル状態ファイル `docs/reports/daemon_state.json` の `completed_issues`（直近最大 3 件、タイトル `f"Issue #{st_no}"` の固定補完）のみを参照している。
   - その結果、古いテスト残骸（`"completed_issues": [26]`）が原因で `Issue #26` だけが「完了・PR」レーンへ残留表示され、GitHub 上で手動対応や PR マージによりクローズされた実際の Issue 群が一切反映されない。
   - さらに、`gui/app.js` の `buildMinimalCardHtml()` は `elapsed_seconds === 0` かつ `pr_number === null` の全カードを `"待機中"` と描画するため、PR なしの完了カード表記も実態と乖離する。
2. **どう直すか（対応方針）:**
   - ① `scripts/autonomous_gui_server.py` へ GitHub Closed Issue 取得関数 `fetch_closed_issues_from_github()` と GitHub Closed/Merged PR 取得関数 `fetch_closed_pulls_from_github()` を新設し、`REPO_ID_RE` 検証・`_resolve_github_token()` 認証・PR 混在除外・`closed_at`/`updated_at`/`number` 降順整列・`raise_on_error` 制御を実装する。
   - ② `build_dashboard_snapshot()` において TTL キャッシュ（`_get_cached_github_items`、`kind="closed_issues"` / `"closed_pulls"`）経由でリポジトリ別に取得し、オンライン成功時は GitHub Closed Issue（最大 `done_lane_max_items` 件、既定 10 件）を一次データソースとしてローカル `completed_issues` 補完を抑止し、API 通信障害・オフライン・既存モック互換時はローカル `completed_issues` へ安全フォールバックする。
   - ③ `pr_by_issue` の関連 PR 解決は Open/Draft PR を最優先し、未存在時は Closed PR（`merged` 優先・新しい PR 番号優先）を紐付ける。`kpi_summary.open_prs_count` は Open PR 件数のみ、`kpi_summary.open_issues_count` は Open Issue 件数のみを集計する。
   - ④ `gui/app.js` の `buildMinimalCardHtml()` にて、Merged PR 紐付け時は `PR #<num> (merged)`、PR なしの `completed` カードは `"完了"`、PR なしの `dod_pr` カードは `"PR準備済"` と表示する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. GitHub Closed Issue 取得関数 `fetch_closed_issues_from_github()` の新設（`scripts/autonomous_gui_server.py`）:**
  - `GET https://api.github.com/repos/{target_repo}/issues?state=closed&sort=updated&direction=desc&per_page=100` を呼び出す（`REPO_ID_RE` によるリポジトリ ID 検証、`_resolve_github_token()` による任意 Bearer 認証対応）。
  - GitHub Issues API が混在返却する Pull Request（`"pull_request"` キー保持要素）を除外し、純粋な Closed Issue のみ（`number`, `title`, `state`, `labels`, `closed_at`, `updated_at`）を抽出する。
  - `(closed_at, updated_at, number)` 降順で整列し、上位 `limit` 件（`gui_server.done_lane_max_items` 既定 `10`、範囲 `1`〜`50`）を返却する。
  - `raise_on_error: bool = False` を備え、既定 `False` の直接呼出時は通信エラーで `[]` を返し、`build_dashboard_snapshot()` 内キャッシュ呼出時は `True` として例外を送出し `_GITHUB_API_TELEMETRY` へ `last_source="error"` を記録しつつ空配列での TTL キャッシュ汚染を防止する。
- **2. GitHub Closed/Merged PR 取得関数 `fetch_closed_pulls_from_github()` の新設（`scripts/autonomous_gui_server.py`）:**
  - `GET https://api.github.com/repos/{target_repo}/pulls?state=closed&sort=updated&direction=desc&per_page=100` を呼び出し、`merged_at` 非空の PR は `state: "merged"`、未マージ終了 PR は `state: "closed"` として抽出し、既存 `fetch_open_pulls_from_github()` と同一の正規表現で `linked_issues` を解決する。
  - `raise_on_error: bool = False` を備え、キャッシュ呼出時は `True` とする。
  - `kpi_summary.open_prs_count` および `repositories[].open_prs_count` は従来通り Open PR 件数（`len(gh_pulls)`）のみを集計し、Closed/Merged PR を合算しない。
- **3. `build_dashboard_snapshot()` の「完了・PR」レーンデータソース統一・オフライン安全フォールバック・KPI 精度補正（`scripts/autonomous_gui_server.py`）:**
  - TTL キャッシュ（`_get_cached_github_items`、`kind="closed_issues"` および `kind="closed_pulls"`、TTL は `gui_server.github_cache_ttl_seconds` 既定 30 秒）経由でリポジトリ別（マルチリポジトリ対応）に取得し、`get_github_api_telemetry_snapshot()`（`SCR-013`）にも取得実績・鮮度・エラーを反映する。
  - テストおよび拡張用に末尾の任意キーワード引数 `github_closed_issues_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None` および `github_closed_pulls_fetcher: Optional[Callable[[str], List[Dict[str, Any]]]] = None` を `build_dashboard_snapshot()`・`handle_gui_http_request()`・`create_gui_http_server()` へ後方互換で追加する。
  - オンライン判定とデータソース優先順位:
    - `github_closed_issues_fetcher` が明示注入されてリスト（空配列 `[]` を含む）を返却した場合、または `fetch_github=True` かつ `enabled=True` かつ `github_issues_fetcher is None` で GitHub API 取得が成功した場合を `closed_issues_online = True` とする。
    - `closed_issues_online == True` の場合、GitHub Closed Issue（最大 `done_lane_max_items` 件）を完了カードの一次データソースとし、ローカル `daemon_state.json` の `completed_issues` からの固定タイトル（`Issue #N`）補完およびオープン中 Issue に対する `completed` 強制上書きを行わない（Open Issue が優先され、GitHub 上でオープンかつ関連 Open/Draft PR がある Issue は従来通り `dod_pr` / 88% として `done_pr` レーンへ表示する）。
    - GitHub API 通信失敗・タイムアウト・`fetch_github=False`・リポジトリ無効、および既存モックテスト互換（`github_issues_fetcher` のみ注入し `github_closed_issues_fetcher` 未注入）時は `closed_issues_online = False` とし、例外停止せずローカル `daemon_state.json` の `completed_issues`（直近最大 `done_lane_max_items` 件）へ安全フォールバックする。
  - `pr_by_issue` 解決優先順位: 対象 Issue に関連する Open/Draft PR があればそれを優先し、該当がない場合は Closed PR（`merged` 優先・新しい PR 番号優先）を紐付けて `pr_number`・`pr_state`（`DAT-TYP-013-F06` 準拠の `'merged'` / `'closed'`）を反映する。
  - `repo_open_count` 計算補正: GitHub Closed Issue が `issues_map` へ混入した状態で Open Issue が 0 件でも Closed Issue を残存 Open Issue 数へ誤計上しないように、`state != "closed"` かつ `closed_issue_nums` 外の要素のみをカウントする。
  - カード表示順: `done_pr` レーンの完了カードは Open/Draft PR（`dod_pr`）に続いて Closed Issue（`completed`）を `closed_at` 降順（同値時は `updated_at` 降順・`issue_number` 降順）で整列する。
  - `load_gui_config()` の `gui_defaults` および `scripts/autonomous_config.json` の `gui_server` へ `done_lane_max_items`（既定 `10`、範囲 `1`〜`50`）を定義する。
- **4. フロントエンド完了カード表記の整合修正（`gui/app.js`）:**
  - `buildMinimalCardHtml()`（`FN-AUT-072`）において `elapsed_seconds == 0` かつ `pr_number == null` の完了カード（`current_stage === "completed"`）が誤って `"待機中"` と表示される不整合を解消し、Merged PR 紐付け時は `PR #<num> (merged)`、PR なしの `completed` は `"完了"`、PR なしの `dod_pr` は `"PR準備済"` と表示する。
- **5. 設計図書・回帰テスト・RTM の差分更新（Stage B 実施対象）:**
  - 要件定義書（`REQ-FNC-014` へ新規受入基準 `REQ-FNC-014-AC13` を追加）、詳細設計書（`01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`, `06_data_structure_specification.md`）、テスト仕様書・成績書・RTM を差分更新し、`tests/test_autonomous_ops_gui.py` へ単体・結合・総合回帰テストを追加する。

### 2.2 やらないこと (Out of Scope)
- `daemon_state.json` からの `completed_issues` フィールド削除やスキーマ破壊的変更（デーモン内部の完了スキップ判定およびオフラインフォールバック用に既存構造を維持する）。
- `.gitignore` やランタイム生成物非汚染化（Issue #40 / `PBI-033` にて対応済み）。
- `GET /api/v1/overview` のトップレベル JSON 構造・必須キー削除、および既存 MCP サーバー（`src/index.ts`）・PPTX コンバーター・Marp テーマの変更。
- 新規外部パッケージの導入（Python 標準ライブラリおよび既存 Vanilla JS のみを使用する）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. 「完了・PR」レーンの直近完了 Issue 表示上限件数は `gui_server.done_lane_max_items`（既定 `10` 件、有効範囲 `1`〜`50` 件）とし、GitHub Issues API からは PR 混在除外後の取りこぼしを防ぐため `per_page=100`（`sort=updated&direction=desc`）で取得した上で純粋な Closed Issue を `closed_at` 降順・`updated_at` 降順・`number` 降順で上位 `done_lane_max_items` 件へ絞り込む仕様へ確定する。
  2. オンライン時に GitHub Closed Issue が 0 件（空配列 `[]`）を正常返却した場合と通信障害・オフライン時の区別は、`fetch_closed_issues_from_github(..., raise_on_error=True)` の例外送出有無（およびカスタムフェッチャーの戻り値型・例外有無）で厳密判定し、オンライン 0 件時はローカル `completed_issues` へフォールバックせず 0 件を表示し、オフライン・API 障害時のみローカル `completed_issues` へフォールバックする仕様へ確定する。
- **【多義】**:
  - 「関連 Open/Merged PR を反映」は、`fetch_open_pulls_from_github()` の Open/Draft PR（`open` / `draft`）を最優先で紐付け、Open PR が存在しない Closed Issue に対しては `fetch_closed_pulls_from_github()` の Merged PR（`merged_at` 非空 → `pr_state: "merged"`）を優先し、次いで未マージ Closed PR（`pr_state: "closed"`）を紐付ける仕様へ確定する。`kpi_summary.open_prs_count` は Open PR 件数のみを集計する。
- **【暗黙】**:
  1. GitHub REST API `/repos/{owner}/{repo}/issues?state=closed` のレスポンスには Pull Request オブジェクト（`"pull_request"` キー保持）が混在するため、取得関数内で必ず除外する。
  2. リポジトリ上で一度完了した Issue が再オープンされ Open Issue 一覧と Closed Issue 一覧の双方（キャッシュ時間差を含む）に出現した場合は、Open Issue を優先する。
  3. `gui/app.js` の `buildMinimalCardHtml()` は現在 `elapsed_seconds === 0` かつ `pr_number === null` の全カードに `"待機中"` を出力しているため、GitHub Closed Issue カードの視認性整合を保つ目的で `completed` 時は `"完了"`・Merged PR 紐付け時は `PR #<num> (merged)` 表示へ補正する。
- **【矛盾】**:
  - 既存の単体テスト（`tests/test_autonomous_ops_gui.py`）は `github_issues_fetcher`・`github_prs_fetcher` のみを注入して `build_dashboard_snapshot()` を呼び出し、ローカル `completed_issues` からの補完を前提としている。既存テストで実ネットワーク通信が発生する矛盾および既存テスト破壊を防ぐため、`github_issues_fetcher` が明示注入されており `github_closed_issues_fetcher` が未指定（`None`）の呼出では実 GitHub API へアクセスせずオフラインフォールバック扱いとすることで 100% 後方互換を維持する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given GitHub REST API の Closed Issue レスポンスに純粋な Closed Issue 複数件と `"pull_request"` キーを含む PR 要素が混在している状態, When `fetch_closed_issues_from_github()` を呼び出したとき, Then PR 要素が除外されて純粋な Closed Issue のみが `closed_at`・`updated_at`・`number` 降順で最大 `limit` 件返却され、通信エラー時は `raise_on_error=False` で空配列・`raise_on_error=True` で例外送出となること。
- [x] **AC-2:** Given GitHub 上に複数の Closed Issue と関連する Merged PR および Open PR が存在し、同時にローカル `daemon_state.json` の `completed_issues` に古い残骸（例: `[26]`）が残留している状態, When オンラインモードで `build_dashboard_snapshot()`（および `GET /api/v1/overview`）を実行したとき, Then 「完了・PR」（`done_pr`）レーンへ GitHub の Closed Issue（実タイトル・実ラベル・関連 Merged PR の `pr_number` / `pr_state: "merged"`）と関連 Open PR 付き Issue（`dod_pr`）が表示され、ローカル残骸 `Issue #26` の固定補完カードは混入せず、`kpi_summary.open_prs_count` は Open PR 件数のみ・`kpi_summary.open_issues_count` は Open Issue 件数のみを集計すること。
- [x] **AC-3:** Given GitHub API がオンラインで Closed Issue 0 件（空配列 `[]`）を正常返却し、かつローカル `daemon_state.json` の `completed_issues` に `[26]` が残存している状態, When `build_dashboard_snapshot()` を実行したとき, Then ローカル `completed_issues` へ誤フォールバックせず、残骸 `Issue #26` を「完了・PR」レーンへ表示しないこと。
- [x] **AC-4:** Given GitHub API が通信エラー・タイムアウトまたは `--no-github-fetch`（`fetch_github=False`）のオフライン状態であり、ローカル `daemon_state.json` に `completed_issues` が存在する状態, When `build_dashboard_snapshot()` を実行したとき, Then 例外停止せずにローカル `completed_issues` へ安全フォールバックして「完了・PR」レーンを表示し、API 障害時は `_GITHUB_API_TELEMETRY` へエラーが記録されて空配列で TTL キャッシュが汚染されないこと。
- [x] **AC-5:** Given 複数リポジトリ設定（`repositories[]`）および `github_cache_ttl_seconds > 0` の環境で、単一リポジトリフィルタおよび `ALL` 横断フィルタを切り替える状態, When `build_dashboard_snapshot()` を連続実行したとき, Then `closed_issues` および `closed_pulls` がリポジトリ単位の TTL キャッシュ（`kind="closed_issues"`, `kind="closed_pulls"`）へ格納されて `get_github_api_telemetry_snapshot()` から参照可能となり、選択リポジトリの完了カードのみが抽出され、レスポンスにホスト固有絶対パス・認証トークン・個人実名が含まれないこと。
- [x] **AC-6:** Given `gui/app.js` の `buildMinimalCardHtml()` へ PR なし完了カード（`current_stage: "completed"`, `pr_number: null`, `elapsed_seconds: 0`）および Merged PR 紐付け完了カード（`pr_number: 45`, `pr_state: "merged"`, `elapsed_seconds: 0`）を渡す状態, When カード HTML を生成したとき, Then PR なし完了カードに `"待機中"` ではなく `"完了"` が表示され、Merged PR 紐付け完了カードに `PR #45 (merged)` が表示されること。
- [x] **AC-7:** Given `PBI-049` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存・追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-014`, `REQ-NFR-009` / `MOD-AUT-002`（`PRG-AUT-004`: `FN-AUT-008`, `FN-AUT-042`, `FN-AUT-043`, `FN-AUT-044`, `FN-AUT-054`, `FN-AUT-010`, `FN-AUT-134` / `PRG-AUT-006`: `FN-AUT-072`）
- **変更対象ファイル候補（Stage B）:** `scripts/autonomous_gui_server.py`, `scripts/autonomous_config.json`, `gui/app.js`, `tests/test_autonomous_ops_gui.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/03_detail_design/01_software_structure_design.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/06_data_structure_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** 既存 REST/SSE API（`GET /api/v1/overview`・`GET /api/v1/events`）・`DAT-TYP-012`/`DAT-TYP-013` 契約・単一/マルチリポジトリ設定との 100% 後方互換性を維持。`gui_server.done_lane_max_items`（任意・既定 10）と Python 内部関数の末尾任意引数のみ追加。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-014`（`REQ-FNC-014-AC13` 追加）, `REQ-NFR-009`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-002`, `PRG-AUT-004`, `PRG-AUT-006`, `FN-AUT-008`, `FN-AUT-010`, `FN-AUT-042`, `FN-AUT-054`, `FN-AUT-072`, `FN-AUT-134`, `FN-AUT-143`, `FN-AUT-144`（`INT-AUT-004`, `INT-AUT-040`, `INT-AUT-052`, `INT-AUT-055`, `INT-AUT-072`, `INT-AUT-134`, `INT-AUT-143`, `INT-AUT-144`, `DAT-TYP-016-F08`）
- **追加・更新したテストID:** `TEST-UT-026` (`TRS-UT-026-R01`), `TEST-IT-022` (`TRS-IT-022-R01`), `TEST-ST-034` (`TRS-ST-034-R01`)
- **実施記録:** Stage A `[A-Plan]` 独立レビュー PASS・人間承認受領 → Stage B `[B1-Req]`（`REQ-FNC-014-AC13` 追記）・`[B2-Arch]`（N/A 空コミット）・`[B3-Detail]`（`FN-AUT-143`, `FN-AUT-144`, `INT-AUT-143`, `INT-AUT-144`, `DAT-TYP-016-F08` および補助レビュー指摘4点反映）・`[B4-Impl]`（`fetch_closed_issues_from_github`, `fetch_closed_pulls_from_github`, `build_dashboard_snapshot`, `gui/app.js` `buildMinimalCardHtml`, `done_lane_max_items` 実装・パストラバーサル検証強化）・`[B5-Test]`（`TEST-UT-026`, `TEST-IT-022`, `TEST-ST-034` 実装・テスト仕様書/成績書更新）・`[B6-RTM]`（RTM 更新・`done/` 移動・`verify_rtm.py` 検証）完了。
