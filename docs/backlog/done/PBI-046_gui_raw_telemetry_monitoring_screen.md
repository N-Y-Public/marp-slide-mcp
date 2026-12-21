---
pbi_id: "PBI-046"
title: "24H365D運用監視GUIへの生データリアルタイム監視・真実性検証画面（SCR-013）の追加"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [49]
related_req_ids: ["REQ-FNC-016", "REQ-NFR-009"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-023", "TEST-IT-019", "TEST-ST-031"]
---

# [PBI-046] 24H365D運用監視GUIへの生データリアルタイム監視・真実性検証画面（SCR-013）の追加

> 関連 GitHub Issue: [#49 - feat: 24時間365日開発のGUI環境について、生データで動作のモニタリングができる画面が欲しい](https://github.com/N-Y-Public/marp-slide-mcp/issues/49)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 監視画面の要約表示が裏側の実行実態と一致しているかを、根拠となる生データで確認する手段がなかった。

### 作業内容
- 実実行コマンド・生出力・仮想環境状態・稼働モデル情報・端末資源の生データを突合確認できる専用画面を追加する。

### 未対応時の影響・実害
- 表示と実態の食い違いに気づけず、誤った監視結果をもとに運用判断してしまう。

### 実施による効果
- 生データと自動突合で動作の真実性を直接検証でき、監視の透明性が高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 開発 GUI を使用して本リポジトリの開発を行うメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 通常監視用のトップ画面（`SCR-008`）や既存ドロワー（`SCR-009`〜`SCR-012`）とは別に、実際に実行されたコマンド、PowerShell・コンソール生出力、Docker の仮想環境および諸条件・実行中処理の生データ、生成 AI 側の実稼働モデル・思考レベル・作業状態の生データ、ならびにホスト PC のプロセス・通信・CPU/メモリ利用率の生データを突き合わせて確認できる専用画面（`SCR-013`）を開いて検証したい
- **なぜなら (So that):** GUI 上の要約ステータスやインジケータ表示が裏側の実体と乖離して「表示上の嘘」になっていないかを、人間が根拠となる生データおよびプローブ取得証跡から直接判断できるようにするため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - 現行 GUI のトップページ（`SCR-008`）および各ドロワー（`SCR-009`〜`SCR-012`）はサマリー表示としては簡潔であるものの、画面上のインジケータが実際の OS・Docker・CLI プロセスの状態と一致しているかを裏取りするための生データビューが存在しない。
   - また、既存の `gui_desktop_launcher.py`、`daemon_process_manager.py`、`autonomous_daemon.py` は一部ログ（最大 200 行の簡易リングバッファ）や状態 JSON のみを扱っており、実実行コマンドの監査台帳、生コンソール出力ストリーム、Docker コンテナ詳細諸条件、ホスト PC プロセス/通信状況を一元的に可視化する手段がない。
2. **実害:**
   - デーモンやワーカー、Docker コンテナが想定外の条件（例: `--simulate-workers` のまま稼働、設定したモデル/思考レベルと実 CLI フラグの不一致、`Privileged` や `docker.sock` マウント付きコンテナの稼働、無応答や不審プロセス/外部通信）で動いていても、GUI 要約表示だけでは真偽を判断できない。
   - 単なる新しいインジケータを増設しても、そのインジケータ自体が正しいことの根拠を人間が確認できなければ課題が解決しない。
3. **どう直すか（対応方針）:**
   - ① 完全読み取り専用のライブ生データ収集モジュール（`scripts/raw_telemetry_collector.py`）と、実実行コマンド台帳（`docs/reports/raw_command_audit.jsonl`）・生コンソール出力（`docs/reports/raw_console_output.log`）を追加する。
   - ② 全ライブプローブに実行コマンド・JST 取得時刻・所要ミリ秒・終了コード（`rc`）・取得状態（`OK` / `UNAVAILABLE` / `TIMEOUT` / `ERROR`）を証跡として付与し、取得失敗を正常として偽装しない。
   - ③ Issue #49 で挙げられた 5 領域の生データに加え、「7 軸の真実性クロスチェック表」（直近 `git log` コミットとカンバン進捗の照合、および GitHub API 実レスポンス時刻・キャッシュ鮮度の照合を含む）を生成する REST API（`GET /api/v1/raw-telemetry`）を追加する。
   - ④ `SCR-008` のミニマルな構成を崩さずにヘッダー帯等から開けるオンデマンドドロワー（`SCR-013`）を追加し、生データとクロスチェック結果を即時確認できるようにする。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 実実行コマンド台帳および生コンソール出力の永続リングバッファ記録（`scripts/raw_telemetry_collector.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_daemon.py`, `.gitignore`）:**
  - デーモン起動/停止コマンド、ワーカー CLI（`stage_a` / `review_gate` / `stage_b`）、DoD 検証コマンド、Git 確認コマンドの実行開始（`RUNNING`）および完了/失敗（`COMPLETED` / `FAILED`）時に、実コマンド文字列、引数配列、`shell` モード、PID、相対作業ディレクトリ、終了コード、所要ミリ秒、生 `stdout`/`stderr`（各上限 16KB）を JSONL 形式（`docs/reports/raw_command_audit.jsonl`、最大 500 件自動ローテーション）へ記録する。
  - デーモン、ワーカー、DoD、および PowerShell 起動ランチャーの標準出力/標準エラー出力を行番号・JST 時刻・出力元チャネル（`daemon` / `worker` / `dod` / `launcher`）付きで生コンソールログ（`docs/reports/raw_console_output.log`、最大 1,000 行自動ローテーション）へ記録する。
  - 上記 2 ファイルを `.gitignore` へ追記し、ランタイム生成物による Git 差分汚染を防止する。
  - すべての記録および API 応答に対し、既存の `mask_sensitive_text()` に加えてシークレット環境変数パターン（`GITHUB_TOKEN` / `GH_TOKEN` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` / `AUTONOMOUS_GUI_TOKEN` 形式）のマスクを適用し、`REQ-NFR-009` を 100% 遵守する。
- **2. 完全読み取り専用ライブプローブ群（`scripts/raw_telemetry_collector.py`、`shell=False`・固定コマンド・5 秒タイムアウト）:**
  - 全プローブへ取得証跡メタデータ（`probe_meta`: `executed_command`, `collected_at_jst`, `duration_ms`, `returncode`, `status` [`OK` / `UNAVAILABLE` / `TIMEOUT` / `ERROR`], `error_detail`, `execution_scope`）を付与する。
  - **Docker 生ステータスプローブ:** `docker info --format "{{json .}}"`、`docker ps -a --no-trunc`（JSON および生テーブル）、稼働中コンテナ（最大 10 件）の `docker top <id>`、`docker stats --no-stream --no-trunc`、および `docker inspect <id>`（`Privileged`, `NetworkMode`, `PidMode`, `CapAdd`, `CapDrop`, `ReadonlyRootfs`, `Memory`, `NanoCpus`, `SecurityOpt`, `Mounts`［`/var/run/docker.sock` マウント検出含む］, `WorkingDir`, `User`, `Cmd`, `Entrypoint`, 環境変数キー一覧［シークレット値マスク］＋生 JSON）を取得する。
  - **生成 AI・Git・GitHub API 生ステータスプローブ:** ① `scripts/autonomous_config.json` 該当部の生 JSON、② `daemon.pid.json` 生 JSON と OS 上での PID 生存・実コマンドライン照合（`--simulate-workers` / `--model-name` / `--thinking-level` 実値含む）、③ `daemon_state.json` 生 JSON とファイル鮮度メタ（`mtime_jst`, `age_seconds`, `size_bytes`, `sha256_prefix`）、④ `git rev-parse --abbrev-ref HEAD`・`git worktree list --porcelain`・`git status --short`・`git log -n 10`（コミットハッシュ・日時・作成者・件名・フェーズ記号・参照 Issue/PBI）の生出力、⑤ `raw_command_audit.jsonl` の最新ワーカー実 CLI コマンド、⑥ `_get_cached_github_items` で記録する GitHub API 実レスポンス取得 JST 時刻・経過秒・TTL・ライブ取得回数/キャッシュヒット回数・取得件数・エラー有無を同時取得する。
  - **ホスト PC 生ステータスプローブ:** 実行スコープ（`host-windows` / `host-linux` / `docker-container`）を明示する。Windows ホストでは固定読み取り専用 PowerShell コマンド（`Get-CimInstance Win32_OperatingSystem`, `Win32_Processor`, `Win32_Process`, `Get-NetTCPConnection`［フォールバック `netstat -ano`］）、Linux/Docker では `/proc/meminfo`, `/proc/loadavg`, `/proc/uptime`, `/proc/stat`, `ps -eo pid,ppid,user,%cpu,%mem,etime,args`, `ss -tunap`（フォールバック `/proc/net/tcp`・`/proc/net/tcp6` 解析）を実行し、CPU/メモリ使用率、稼働プロセス一覧（上位 100 件＋関連プロセス）、ネットワーク接続一覧（`LISTEN` と非ループバック外部 `ESTABLISHED`/`SYN_SENT` を分類しつつ生テキスト併記）を取得する。
  - **真実性クロスチェック生成（7 軸事実照合）:** ① デーモン PID 実在＆`--simulate-workers` 照合、② `daemon_state.json` 鮮度照合、③ AI モデル・思考レベルの 3 点照合（設定 vs 起動引数 vs 実コマンド）、④ Docker 隔離諸条件照合（`Privileged` / `docker.sock` マウント有無）、⑤ ホスト安全性照合（外部通信数・待機ポート数・CPU/メモリ負荷・実行スコープ一致）、⑥ 直近 `git log` コミット vs カンバン進捗照合（最新コミット日時・件名・フェーズ・作業ツリー差分 vs `active_sessions`/`completed_issues`）、⑦ GitHub API 実レスポンス時刻・キャッシュ鮮度照合（最終実取得 JST 時刻・キャッシュ経過秒・ライブ/キャッシュ区分・エラー有無）の実測比較結果を生成する。
- **3. 読み取り専用生データ監視 API の追加（`scripts/autonomous_gui_server.py`、`EXT-AUT-006`）:**
  - `GET /api/v1/raw-telemetry`（任意クエリ `?sections=all|summary,commands,console,docker,ai,host`、`?console_lines=200`［1〜1000］、`?command_limit=100`［1〜500］）を追加する。不正な `sections` や範囲外数値は HTTP 400（`ERR-VAL-006`）で拒否し、既存の `AUTONOMOUS_GUI_TOKEN` Bearer 認証および `resolve_configured_repo_path()` 境界検証を適用する。
  - 画面閉鎖中は重い OS/Docker プローブをバックグラウンド実行しないオンデマンド取得方式とする。
- **4. 生データ監視・真実性検証ドロワーの追加（`SCR-013`、`gui/index.html`, `gui/app.js`, `gui/styles.css`）:**
  - `SCR-008-C01` ヘッダー帯へ控えめな「生データ検証」起動ボタン（および `SCR-010` / `SCR-012` からの導線）を追加し、押下時に幅 88%（全幅切替可能）の専用スライドオーバードロワー `SCR-013` を表示する。
  - `SCR-013-C01`（ヘッダー・手動更新・自動更新トグル［OFF / 5秒 / 10秒 / 30秒、閉鎖時自動停止］・JSON エクスポート・全幅切替）、`SCR-013-C02`（7 軸真実性クロスチェック表）、`SCR-013-C03`（タブ切替＆キーワード検索）、`SCR-013-C04`（実実行コマンド台帳・`stdout`/`stderr` 展開）、`SCR-013-C05`（PowerShell・コンソール生出力ターミナル・チャネル切替・Tail Follow・コピー）、`SCR-013-C06`（Docker 稼働環境/実処理/諸条件＆生成 AI・Git 履歴・GitHub API 鮮度インスペクタ＋プローブ証跡）、`SCR-013-C07`（ホスト PC スコープ表示・CPU/メモリ・プロセス・ネットワーク生データインスペクタ）を実装する。
- **5. 設計図書・テスト・RTM 差分更新（Stage B 実施対象）:**
  - 要件定義書、機能仕様書、外部 I/F 仕様書、ソフトウェア構造設計書、内部 I/F 仕様書、プログラム仕様書、ファイル形式仕様書、データ構造仕様書、画面仕様書（`SCR-013`, `TRN-016`〜`TRN-018`）、テスト仕様書、テスト成績書、および RTM を差分更新し、単体・結合・総合テストを追加する。

### 2.2 やらないこと (Out of Scope)
- MCP サーバー本体（`src/`）、PPTX コンバーター（`pptx_converter/`）、Marp テーマ（`themes/`）への変更。
- GUI 画面上から任意のシェルコマンドや Docker コマンドを入力・実行する機能（完全読み取り専用の固定許可リストプローブのみとする）。
- 認証トークン・シークレットおよびホスト固有ユーザー絶対パスの無マスク出力（`REQ-NFR-009` 準拠のマスクを維持する）。
- 新規外部 Python パッケージ（`psutil` や Docker Python SDK）および新規 NPM パッケージの導入（Python 標準ライブラリ・OS/Docker 標準コマンド・素の HTML/CSS/JS のみで実装）。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. 各ライブプローブのタイムアウトを 5 秒、コマンド台帳上限 500 件（`stdout`/`stderr` 各 16KB）、コンソール生出力上限 1,000 行、Docker 詳細プローブ対象上限 10 コンテナ、プロセス一覧上限 100 件として確定する。
  2. 自動更新間隔は OFF（既定）/ 5 秒 / 10 秒 / 30 秒とし、ドロワー閉鎖時は自動更新タイマーを停止する。
  3. 取得失敗時は `status: "UNAVAILABLE" | "TIMEOUT" | "ERROR"` と `returncode` / `error_detail` をそのまま表示し、空の正常結果として偽装しない。
- **【多義】**:
  1. 「GUI が嘘でないことを判断するためのステータス」として Issue #49 で提示された 5 領域の生データに加え、7 軸の真実性クロスチェック表（直近 `git log` コミット照合および GitHub API 実レスポンス時刻・キャッシュ鮮度照合を含む）と各プローブの取得証跡（実行コマンド・JST 時刻・`rc`・所要時間）を標準構成として確定する。
  2. 「Powershell への生の出力」を、ホスト起動ランチャー・常駐デーモン・ワーカー・DoD の標準出力および標準エラー出力の生ストリームとして確定する。
- **【暗黙】**:
  1. GUI サーバーが Docker コンテナ内で稼働している場合、ホスト PC プローブはコンテナ名前空間内の値しか取得できないため、`execution_scope: "docker-container"` として明示警告を表示し、Windows ホスト直接監視時は `launch_gui_desktop.ps1 -Mode host` 利用を案内する。
  2. 単体・結合・総合テストの決定論性を保証するため、すべての OS/Docker サブプロセス実行関数はモック注入（`runner` 引数）可能な設計とする。
- **【矛盾】**:
  - 「生データ確認」と `REQ-NFR-009`（ホスト固有絶対パス・認証情報非露出）の両立について、コマンド名・引数・フラグ・PID・ポート・コンテナ ID・各種指標・ログ本文は生文字列のまま表示しつつ、認証トークン/シークレット値とホスト固有ユーザー絶対パスのみを `<redacted-token>` / `<masked-path>` へマスクする（画面上にもマスク適用済みである旨を明示する）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/raw_telemetry_collector.py` のコマンド監査・コンソール記録機能および `.gitignore` が設定された状態, When デーモン・ワーカー・DoD・起動ランチャーのコマンド実行イベントと標準出力/エラー出力行を記録し、最大件数（500 件 / 1,000 行）超過およびシークレット・ホスト絶対パス混入入力を与えたとき, Then `docs/reports/raw_command_audit.jsonl` および `docs/reports/raw_console_output.log` へ自動ローテーション付きで記録され、シークレット値とホスト絶対パスが `<redacted-token>` / `<masked-path>` にマスクされ、かつ両ファイルが `.gitignore` により追跡対象外となること。
- [x] **AC-2:** Given Docker 生ステータスプローブ関数がモック注入または実 Docker CLI 経由で呼び出される状態, When Docker が稼働中で複数コンテナ（通常コンテナおよび `Privileged=true` または `docker.sock` マウント付きコンテナ）が存在する場合と、Docker デーモン未起動またはタイムアウト（5 秒超過）が発生した場合, Then 正常時は `docker info`・`ps -a`・`top`・`stats`・`inspect` の生データと諸条件フラグ（`Privileged`, `NetworkMode`, `Mounts` 内の `docker.sock` 検出含む）が取得され、失敗時は `probe_meta.status` が `UNAVAILABLE` または `TIMEOUT` となり実行コマンド・終了コード・エラー詳細が偽装なく返却されること。
- [x] **AC-3:** Given `scripts/autonomous_config.json`、`daemon.pid.json`、`daemon_state.json`、`git log -n 10`、`git worktree list`、GitHub API テレメトリ、および `raw_command_audit.jsonl` が存在する状態, When 生成 AI・Git・GitHub API 生ステータスプローブおよび 7 軸真実性クロスチェックを実行し、正常一致ケースと意図的な乖離ケース（PID 不在、`--simulate-workers` 稼働、設定モデルと実 CLI 引数の不一致、`state` 鮮度超過、`Privileged`/`docker.sock` 検知、カンバンと `git log` の乖離、GitHub API 未取得/エラー）を検証したとき, Then 設定・PID 実体・`state` 鮮度・`git log`・Worktree・GitHub API 実レスポンス時刻・実 CLI コマンドの生データが取得され、一致項目は `MATCH`、乖離項目は `MISMATCH` または `WARN`（未取得時は `UNAVAILABLE`）として根拠値付きで判定されること。
- [x] **AC-4:** Given ホスト PC 生ステータスプローブ関数が Windows ホスト・Linux ホスト・Docker コンテナ内部のそれぞれを模擬または実実行する状態, When CPU/メモリ使用率、稼働プロセス一覧（上位 100 件）、ネットワーク接続一覧の取得を実行したとき, Then 実行環境に応じた `execution_scope`（`host-windows` / `host-linux` / `docker-container`）が明示され、OS コマンドまたは `/proc` 由来の生出力と `LISTEN` / 非ループバック外部 `ESTABLISHED` に分類された接続情報およびプローブ証跡が返却されること。
- [x] **AC-5:** Given `GET /api/v1/raw-telemetry` エンドポイントおよび監視 GUI の `SCR-013` ドロワーが稼働している状態, When 認証なし/あり・有効クエリ/不正クエリ（範囲外数値または不正 `sections`）で API を呼び出し、さらに GUI 上で `SCR-008` から `SCR-013` を開いて 7 軸クロスチェック・各領域タブ・キーワード検索・自動更新トグル（閉鎖時停止）・JSON エクスポートを操作したとき, Then API は認証とクエリ検証（不正時 HTTP 400 `ERR-VAL-006`）を強制しつつシークレット/ホストパス非露出で JSON を返却し、GUI は全領域の生データ（`git log` 照合および GitHub API 実レスポンス時刻を含む）と取得証跡を描画してドロワー閉鎖時に自動更新を停止すること。
- [x] **AC-6:** Given `PBI-046` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存および追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-014`, `REQ-FNC-015`, `REQ-NFR-009` / `MOD-AUT-001`, `MOD-AUT-002` / `EXT-AUT-003`, `EXT-AUT-005` / `SCR-008`, `SCR-010`, `SCR-012` / `PRG-AUT-003`, `PRG-AUT-004`, `PRG-AUT-006`, `PRG-AUT-007`
- **変更対象ファイル候補（Stage B）:** `scripts/raw_telemetry_collector.py`（新規）, `scripts/autonomous_gui_server.py`, `scripts/daemon_process_manager.py`, `scripts/autonomous_daemon.py`, `scripts/gui_desktop_launcher.py`（必要時ランチャー出力連携）, `gui/index.html`, `gui/app.js`, `gui/styles.css`, `.gitignore`, `tests/test_raw_telemetry_monitoring.py`（新規）または `tests/test_autonomous_ops_gui.py`, 各種 IPA 設計図書（`docs/01_requirements/`〜`docs/05_traceability/`）
- **DB/外部IF変更の有無:** あり（読み取り専用の `GET /api/v1/raw-telemetry`［`EXT-AUT-006` 予定］および生データ監視ドロワー `SCR-013` の追加。既存 API・設定スキーマへの破壊的変更なし、新規外部パッケージ・外部 DB 不要）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-016`（`REQ-FNC-016-AC01`〜`REQ-FNC-016-AC06`）、`REQ-NFR-009`（`SCR-013` 読み取り専用プローブ・永続生ログマスク統制追記）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `FNC-016`, `EXT-AUT-006`, `DAT-FIL-010`, `DAT-FIL-011`, `DAT-TYP-020`, `DAT-TYP-021`, `SCR-013`（`SCR-013-C01`〜`C07` / `TRN-016`〜`TRN-018`）, `PRG-AUT-009`（`FN-AUT-123`〜`133` / `INT-AUT-123`〜`133`）, `PRG-AUT-004`（`FN-AUT-134` / `INT-AUT-134`）, `PRG-AUT-006`（`FN-AUT-135`〜`140` / `INT-AUT-135`〜`140`）
- **追加・更新したテストID:** `TEST-UT-023`（`TRS-UT-023-R01`）, `TEST-IT-019`（`TRS-IT-019-R01`）, `TEST-ST-031`（`TRS-ST-031-R01`）（`tests/test_raw_telemetry_monitoring.py`: 6/6 passed）。RTM（`DOC-RTM-001`）更新・`verify_rtm.py` 双方向監査合格完了。
