---
pbi_id: "PBI-083"
title: "単体テスト実行時のモック記録が実環境の生データ監視ログへ混入しないよう分離・隔離する"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [51]
related_req_ids: ["REQ-FNC-016", "REQ-NFR-009"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-075", "TEST-IT-056", "TEST-ST-069"]
---

# [PBI-083] 単体テスト実行時のモック記録が実環境の生データ監視ログへ混入しないよう分離・隔離する

> 関連 GitHub Issue: [#51 - feat: 単体テスト実行時のモック記録が実環境の生データ監視ログへ混入しないよう分離・隔離する](https://github.com/N-Y-Public/marp-slide-mcp/issues/51)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発システムの稼働状況を監視する画面では、裏側で実際に実行されたコマンドや出力の生ログを確認することで、表示内容の真偽を検証できる。
- しかし、自動テストスイートを実行するたびに、テスト用の架空の実行記録や起動記録が実環境の生ログファイルへ書き込まれてしまっている。
- 実際に現環境のコマンド監査ログでは、記録された全133件のうち131件がテスト由来のダミー記録で占められており、監視画面の信頼性が著しく低下している。

### 作業内容
- 実環境のルート領域を直接指定してモック実行を行っている既存テスト3件を、一時ディレクトリ上で動作するよう修正する。
- 生ログの書込入口において、環境変数による明示的な書込抑止機能と、テスト実行時に実環境の既定生ログへの誤書込を防ぐ安全装置を単一の共通箇所に集約する。
- すでに混入したローカルの生ログを運用者が安全に初期化できる単一の共通処理および操作手段を整備する。
- テスト実行によって実環境の生ログが一切書き換わらないことを自動検証する回帰テストを追加する。

### 未対応時の影響・実害
- 自動テストを実行するたびに架空のタスク番号や起動記録が実環境の監視ログへ再混入し続ける。
- 監視画面を確認した運用者が「課金や処理が裏で動いている」と誤認し、本来の稼働監視・障害切り分け・真偽検証が機能しなくなる。
- ログを都度手作業で削除しても、次のテスト実行で即座に再汚染される。

### 実施による効果
- 自動テストを何度実行しても実環境の生ログへのダミー記録混入が0件に保たれ、監視画面の真実性と視認性が回復する。
- テストコードの書き誤りが将来発生しても、共通の安全装置と回帰テストによって汚染を構造的に遮断・検知できる。
- 運用者が不要なローカル生ログを安全に初期化できるようになり、運用の手間が削減される。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発運用監視GUI（特に生データリアルタイム監視・真実性検証画面 `SCR-013`）を利用して稼働状態・コマンド監査・コンソール出力を検証するメンテナー（`ROLE-MAINTAINER`）および開発エージェント運用者
- **〜したい (I want to):** 単体テスト実行時のモック記録が実環境の生データ監視ログ（`docs/reports/raw_command_audit.jsonl` および `docs/reports/raw_console_output.log`）へ混入しないよう分離・隔離し、再発防止のガードレールと安全なローカル生ログ初期化導線を持ちたい
- **なぜなら (So that):** `SCR-013` 本来の目的（GUIが嘘をついていないかを判断するための実データ真実性・視認性）を維持し、架空の `PBI-937` や `launcher_spawn`（`pid=None`）による誤認と調査工数の浪費を根絶するため（Issue #51、関連: #49 / `PBI-046`）

## 2. スコープと仕様概要 (What)
> 方針: 後方互換性よりも自律開発コーディングハーネスとしての堅牢性とシンプルさを優先する。環境区別メタデータの後付け付与や複雑なアーカイブ世代管理・バイパス環境変数等は導入せず、発生源修正・単一SSOTガード・シンプルリセット・回帰テストに集中する。

### 2.1 やること (In Scope)
1. **既存テスト3ファイル（計9箇所）における実リポジトリ直接書き込みの完全分離**
   - 以下の現行ソース行にある `repo_root=REPO_ROOT` 呼び出しを `tempfile.TemporaryDirectory()` の一時ルートへ切り替える（`scripts/autonomous_config.json` のコピーは不要。`load_autonomous_config` / `load_validated_autonomous_config` がそれぞれ既定値へフォールバックする）：
     1. `tests/test_autonomous_dev_system.py`（L2699, L2712, L2725: `test_worker_stage_daemon_cycle_and_cli_model_propagation` 内の `execute_stateless_worker_stage()` 3呼び出し）
     2. `tests/test_autonomous_ops_gui.py`（L1838, L1860, L1877: `test_code_signature_and_stale_server_auto_restart` 内の `ensure_gui_server_running()` 3呼び出し）
        - ※ Step 1（L1822–L1830）の読み取り専用検証（`compute_gui_server_code_signature` / `compute_repo_root_digest`）は既存通り `REPO_ROOT` に対して実行し、Step 2–4（`ensure_gui_server_running(repo_root=tmp_root, ...)`）では **`tmp_root` に対して算出した `tmp_sig` / `tmp_digest` を `health_info_fn` へ渡すことを必須**とする（`REPO_ROOT` 由来の `sig1`/`digest` を流用すると `stale_detected=True` 不整合・タイムアウト `[ERR-ENV-004]` を起こすため）。
     3. `tests/test_gui_desktop_launcher_and_daemon_control.py`（L317, L330, L364: `test_gui_desktop_launcher_functions` 内の `ensure_gui_server_running()` 2呼び出し・`launch_gui_desktop_app()` 1呼び出し）
2. **生ログ書込入口（`scripts/raw_telemetry_collector.py`）への単一SSOT汚染防止ガード追加**
   - **実行順序**: パストラバーサル防御を優先し、常に `resolve_configured_repo_path()` による境界検証で `target_path` を解決した後に書込抑止判定を行う（境界外パスは抑止フラグ有効時でも `ERR-VAL-006` 等で拒否する）。
   - **書込抑止判定ヘルパー（SSOT 1箇所）**:
     - `AUTONOMOUS_DISABLE_RAW_TELEMETRY` 環境変数が真値（前後空白除去・小文字化して `"1"`, `"true"`, `"yes"`, `"on"`）の場合に `True` を返す `is_raw_telemetry_write_disabled()` を追加する（偽値・空文字・未設定時は `False`）。
     - 内部判定ヘルパー `_should_suppress_raw_telemetry_write(target_path)` により、以下いずれかを満たす場合に生ログ書き込みを抑止する（戻り値は理由文字列または `None`）：
       - 条件A: `is_raw_telemetry_write_disabled()` が `True` → `"disabled_by_env"`
       - 条件B: `"unittest" in sys.modules` かつ `target_path.resolve()` がハーネス自身のリポジトリルート（`Path(__file__).resolve().parents[1]`）配下の既定生ログパス（`docs/reports/raw_command_audit.jsonl` または `docs/reports/raw_console_output.log`）と一致する → `"blocked_unittest_real_repo_write"`（※ `audit_file_path` / `log_file_path` の明示指定有無に依存せず実リポジトリ既定生ログへの書込をシンプル・確実に遮断する）
   - **抑止時の明確・決定的な戻り値**:
     - `append_raw_command_audit()` はファイルを作成・更新せず、`{"suppressed": True, "seq": None, "timestamp_jst": ..., "category": ..., "status": ..., "reason": ...}` を返す。
     - `append_raw_console_line()` はファイルを作成・更新せず、`""`（空文字）を返す。
     - なお、`tempfile.TemporaryDirectory()` 等の別ディレクトリを指定した既存単体テスト（`tests/test_raw_telemetry_monitoring.py`, `tests/test_env_type_and_chk03_ssot.py` 等）は抑止対象外となり従来通り検証可能である。
     - ※ `append_raw_command_audit` / `append_raw_console_line` のガード時の振る舞い（安全抑止 vs 例外送出）は §4 の `HUMAN-CHECK` 候補（`HC-51-01`）として確認対象とする。
3. **既存混入ログの安全なリセット導線（単一SSOT関数 + CLI、GUI導線は確認対象）**
   - `scripts/raw_telemetry_collector.py` に `reset_raw_telemetry_logs(repo_root, target="all")` を追加する。
     - `target` 許可値: `"all"`（コマンド監査＋コンソール生出力）、`"commands"`（コマンド監査のみ）、`"console"`（コンソール生出力のみ）。前後空白除去・小文字化し、許可値以外は `ValueError("[ERR-VAL-006] ...")` を送出する。
     - `resolve_configured_repo_path()` によるリポジトリ境界検証および `_RAW_FILE_LOCK` 排他ロック下で対象ファイルを `unlink(missing_ok=True)` により安全に削除し、`{"target", "deleted_files", "missing_files", "reset_at_jst"}`（相対POSIXパスのみ、Q-09準拠）を返す。
     - `FileNotFoundError` はエラーにせず `missing_files` に計上し、OS削除エラーは `OSError` を送出する（未定義異常は `ERR-SYS-999` 受け皿または呼び出し元標準ハンドラで捕捉）。
   - `scripts/autonomous_dev_loop.py` に `reset-raw-telemetry` サブコマンド（`--repo-root`, `--target all|commands|console`［既定 `"all"`］）を追加し、上記 SSOT 関数を直接呼び出して JSON 結果を標準出力へ返す。異常時は `ValueError` → 標準エラー出力＆終了コード `2`、`OSError` / 未定義 `Exception` → `[ERR-SYS-999]` JSON 出力＆終了コード `1` で明示捕捉する。
   - **GUI導線（推奨案）**: `scripts/autonomous_gui_server.py` に `POST /api/v1/raw-telemetry/reset`（Origin/CSRF検証・トークン認証・不正JSON/非dict拒否・`body_obj.get("confirmed") is not True` 厳格ブール検証［文字列 `"false"` 等の真値化防止］、`target` 許可値検証、不正時 HTTP `400 ERR-VAL-006`）を追加し、`SCR-013` ヘッダー制御帯（`gui/index.html` / `gui/app.js`）に「生ログ初期化」ボタン＋インライン確認ダイアログ（`window.confirm` 不使用）を追加する（※ GUI導線を含めるか CLI + 関数に絞るかは `HC-51-02` として人間確認する）。
4. **回帰テスト・静的ガードレールの追加**
   - `AUTONOMOUS_DISABLE_RAW_TELEMETRY` 真値（`1`/`true`/`yes`/`on`）・偽値（`0`/`false`/`""`）・未設定の境界テスト、および抑止フラグ有効時でも境界外パス指定が拒否される順序テスト。
   - `unittest` 実行中に実リポジトリの既定生ログパスへ `append_raw_command_audit()` / `append_raw_console_line()` を呼び出しても（明示 `audit_file_path` / `log_file_path` 指定時を含め）ファイルが一切作成・変更されないこと（`suppressed: True` / `""` 返却）の検証。
   - 修正対象3テスト関数を実行した前後で、実リポジトリの `docs/reports/raw_command_audit.jsonl` / `docs/reports/raw_console_output.log` の存在有無・バイトサイズ・SHA-256ハッシュが完全一致する回帰テスト。
   - `tests/*.py` の **`ast` 静的走査**により、`execute_stateless_worker_stage` / `ensure_gui_server_running` / `launch_gui_desktop_app` / `start_managed_daemon` / `stop_managed_daemon` / `append_raw_command_audit` / `append_raw_console_line` へ `REPO_ROOT`（直接参照・単純別名代入・位置引数・キーワード引数のいずれも含む）を渡す回帰が `0` 件であることを検証するテスト。
   - `reset_raw_telemetry_logs()`（正常系 `all`/`commands`/`console`・未存在ファイル冪等・不正 `target` `ERR-VAL-006`・Q-09 相対パス出力）および CLI `reset-raw-telemetry`（`ValueError` exit `2`、`OSError` `[ERR-SYS-999]` 捕捉含む）、GUI含める場合は `POST /api/v1/raw-telemetry/reset` の 401/403/400（不正JSON・非dict・`confirmed: "false"` / 欠落・不正 `target`）/200・DOM連動の単体・結合テスト。

### 2.2 やらないこと (Out of Scope)
- レコードスキーマへの環境区別メタデータ（`env: "prod"|"test"` 等）の追加や過去ログの後方互換フィルタリング。
- 生ログの世代アーカイブ保存ディレクトリ・圧縮ローテーション・自動保持期間ポリシーの追加。
- テスト実行時に実リポジトリ生ログへ意図的に書き込むためのバイパス用環境変数の追加。
- `SCR-013` の既存5領域タブ・7軸真実性クロスチェック表（`CHK-01`〜`CHK-07`）の判定ロジック変更。
- 既存ローカル混入ログ（`.gitignore` 管理外の `docs/reports/raw_command_audit.jsonl` / `raw_console_output.log`）の無断自動削除（※ `HC-51-03` で人間承認後に実施可否を決定）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `tests/test_autonomous_dev_system.py`（L2699, L2712, L2725 相当）、`tests/test_autonomous_ops_gui.py`（L1838, L1860, L1877 相当）、`tests/test_gui_desktop_launcher_and_daemon_control.py`（L317, L330, L364 相当）の各モックテストが一時ディレクトリへ分離された状態, When Docker コンテナ内で対象3テストおよび `python3 -m unittest discover -s tests -p "test_*.py"` を実行する, Then 全テストが終了コード `0` で合格し、実行前後で実リポジトリの `docs/reports/raw_command_audit.jsonl` と `docs/reports/raw_console_output.log` の存在状態・サイズ・SHA-256ハッシュが完全一致（差分 `0` バイト）すること。
- [x] **AC-2:** Given `AUTONOMOUS_DISABLE_RAW_TELEMETRY` に `"1"`, `"true"`, `"yes"`, `"on"`（大文字・前後空白混在含む）を設定した状態, When 一時ディレクトリの `repo_root` に対して `append_raw_command_audit()` および `append_raw_console_line()` を呼び出す, Then 対象ファイルが一切作成・更新されず、`append_raw_command_audit()` は `suppressed: True` かつ `reason: "disabled_by_env"` を返し、`append_raw_console_line()` は `""` を返すこと。また境界外パス（トラバーサル）指定時は抑止より先に拒否され、`"0"`, `"false"`, `""`, 未設定時は通常通り一時ディレクトリへ記録されること。
- [x] **AC-3:** Given `unittest` 実行環境下（`"unittest" in sys.modules`）で `repo_root` にハーネス自身のリポジトリルート（`Path(__file__).resolve().parents[1]`）を渡した状態（`audit_file_path` / `log_file_path` 未指定および実リポジトリ既定パス明示指定の双方）, When `append_raw_command_audit()` および `append_raw_console_line()` を呼び出す, Then 実リポジトリの `docs/reports/raw_command_audit.jsonl` / `docs/reports/raw_console_output.log` の内容・サイズ・SHA-256ハッシュが一切変化せず、`append_raw_command_audit()` は `suppressed: True` かつ `reason: "blocked_unittest_real_repo_write"`、`append_raw_console_line()` は `""` を返すこと。一方、一時ディレクトリへ書き込む正常テストは影響を受けずに記録・検証できること。
- [x] **AC-4:** Given 一時ディレクトリ上に `docs/reports/raw_command_audit.jsonl` および `docs/reports/raw_console_output.log` が存在または未存在の状態, When `reset_raw_telemetry_logs(repo_root, target)` および CLI `autonomous_dev_loop.py reset-raw-telemetry`（GUI導線採用時は `POST /api/v1/raw-telemetry/reset` も含む）を `target="commands"`, `"console"`, `"all"`, および不正値（例: `"invalid"`）で実行する, Then 有効値時は指定ファイルのみが削除され（未存在時はエラーなし・`missing_files` に計上）相対POSIXパスのみが返却され、不正値時は `ERR-VAL-006` で拒否（CLIは終了コード `2`・`OSError` 時は `[ERR-SYS-999]` 終了コード `1`、GUI時は HTTP `400`、不正JSON・非dict・`confirmed` が厳格 `True` 以外［文字列 `"false"`・欠落含む］も HTTP `400 ERR-VAL-006`、未認証時 HTTP `401`、不正Origin時 HTTP `403`）されること。
- [x] **AC-5:** Given 全 `tests/*.py` を `ast` 静的走査する回帰テストが追加された状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、`verify_rtm.py` を実行する, Then テスト内で対象7関数（`execute_stateless_worker_stage` / `ensure_gui_server_running` / `launch_gui_desktop_app` / `start_managed_daemon` / `stop_managed_daemon` / `append_raw_command_audit` / `append_raw_console_line`）へ `REPO_ROOT`（直接参照・単純別名代入・位置引数・キーワード引数）を渡す箇所が `0` 件であり、ビルド・テスト・RTM 検証がすべて終了コード `0`、Q-09 衛生違反（個人実名・ホスト固有絶対パス・秘密鍵・ハングル文字）が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-016`（生データリアルタイム監視・真実性検証機能、`docs/01_requirements/01_requirements_specification.md`）
  - `REQ-NFR-009`（GUI運用監視セキュリティ・隔離境界統制）
  - `EXT-AUT-006`（`GET /api/v1/raw-telemetry`、GUI導線採用時は `POST /api/v1/raw-telemetry/reset` を追加）
  - `MOD-AUT-002` / `PRG-AUT-009`（`scripts/raw_telemetry_collector.py`）、`PRG-AUT-001`（`scripts/autonomous_dev_loop.py`）、GUI導線採用時は `PRG-AUT-004`（`scripts/autonomous_gui_server.py`）および `PRG-AUT-006`（`gui/index.html`, `gui/app.js`）
  - `SCR-013`（GUI導線採用時: ヘッダー制御帯 `SCR-013-C01` に生ログ初期化ボタン・インライン確認）
  - 影響テストファイル:
    - `tests/test_autonomous_dev_system.py`（L2699, L2712, L2725）
    - `tests/test_autonomous_ops_gui.py`（L1838, L1860, L1877）
    - `tests/test_gui_desktop_launcher_and_daemon_control.py`（L317, L330, L364）
    - `tests/test_raw_telemetry_monitoring.py`（抑止・ガード・リセット・回帰テスト追加）
- **DB/外部IF変更の有無:**
  - DB変更なし。
  - CLIサブコマンド追加: `reset-raw-telemetry`。
  - 環境変数追加: `AUTONOMOUS_DISABLE_RAW_TELEMETRY`（書込抑止フラグ）。
  - 外部IF変更（GUI採用時）: `POST /api/v1/raw-telemetry/reset`（`EXT-AUT-006` 拡張）。
- **既存汚染の実測値（2026-12-26 調査時点）:**
  - `docs/reports/raw_command_audit.jsonl`: 108,463 bytes / 133行中 **131行** がテスト由来ダミー記録（`PBI-937`=102 + `launcher_spawn`=29）
  - `docs/reports/raw_console_output.log`: 35,643 bytes / 155行
- **曖昧さ4分類の整理:**
  - **【未定義】**
    - `AUTONOMOUS_DISABLE_RAW_TELEMETRY` の真偽値判定集合 → `{"1", "true", "yes", "on"}`（前後空白除去・小文字化）を真、それ以外（未設定・空文字・`"0"`・`"false"` 等）を偽と明記。
    - 抑止判定とパス境界検証の実行順序 → 常に `resolve_configured_repo_path()` による境界検証を先行させ、境界外パスは抑止フラグ有効時でも拒否する順序を明記。
    - `reset_raw_telemetry_logs` の `target` 許可値および異常時挙動 → `("all", "commands", "console")` 以外は `ERR-VAL-006` 送出、未存在ファイルは冪等成功（`missing_files` 計上）、OS例外は再送出（CLIは `ValueError`→exit `2`、`OSError`/未定義例外→`[ERR-SYS-999]` exit `1`）。
    - リセット機能における既存 `SCR-013` GUIボタン要否 → 下掲 `HC-51-02` として人間確認に委ねる。
  - **【多義】**
    - Issue #51 記載行番号は起票時点（2026-12-08）のもの（例: `test_autonomous_dev_system.py` L2416–2453）であり、最新HEADでは L2699–2725（`test_autonomous_ops_gui.py` は L1838–1877、`test_gui_desktop_launcher_and_daemon_control.py` は L317–364）へ移動済み → 最新実態の行番号で明記。
  - **【暗黙】**
    - `tests/test_raw_telemetry_monitoring.py` 等は `unittest` 内で `tempfile.TemporaryDirectory()` へ生ログを書き込んでテストするため、`"unittest" in sys.modules` のみで一律抑止してはならない → ハーネス自身のリポジトリルート既定パス一致時のみ（明示パス指定有無を問わず）抑止する条件を明記。
    - `tests/test_autonomous_ops_gui.py` Step 2–4 では `ensure_gui_server_running` が渡された `repo_root` から署名・ダイジェストを再計算するため、`tmp_root` に対する `tmp_sig`/`tmp_digest` の算出が必須であることを明記。
    - `autonomous_daemon.py` / `daemon_process_manager.py` / `gui_desktop_launcher.py` の呼び出し元は `try: append_raw_* except Exception: pass` で書込例外を握りつぶしている → 誤書込ガード時の振る舞いを `HC-51-01` として人間確認に委ねる。
  - **【矛盾】**
    - なし（Issue #51 の要求3点と既存 `PBI-046` / `REQ-FNC-016` / `REQ-NFR-009` の方針は整合。独立レビューで検出された `PRG-AUT-*` ID誤記2件は正本に合わせて是正済み）。
- **追加対応（独立レビュー `NITS-2` 取り込み）:**
  - `scripts/autonomous_gui_server.py` L4897 のAPIトークン認証判定がデコード前の `raw_path.startswith("/api/")` を参照しているため、URL正規化・デコード後の `req_path.startswith("/api/")`（または同等の統一判定）へ是正し、パスエンコード迂回リスクを塞ぐ。
- **人間確認事項（Stage A→B 承認結果: 2026-12-28 全件案A承認済み）:**
  - **`HC-51-01`（`unittest` 実行時の実リポジトリ生ログ誤書込ガード挙動）→ 案A承認:**
    - ① 論点: `unittest` 中に誤って実リポジトリの既定生ログへ書き込もうとした際、安全抑止（`suppressed: True`）で止めるか、例外（Fail-Fast）で落とすか。
    - ② 選択肢: 案A（採用）= 安全抑止（`suppressed: True` / `""`）＋ `tests/*.py` `ast` 静的回帰テストで Fail-Fast 検出 ／ 案B = 専用例外を送出し全呼び出し元の `except Exception: pass` を改修して再送出。
    - ③ AI推奨案と理由: 案A。呼び出し元3ファイル（10箇所超）の例外保護設計を変更せず最小・シンプルに保ちつつ、汚染0件を構造的に保証し、静的回帰テストで再発も確実に赤く落とせるため。
    - ④ 未決定時の影響: 解消済み（案A確定）。
  - **`HC-51-02`（生ログ初期化のGUI導線 `SCR-013` / `POST /api/v1/raw-telemetry/reset` を今回スコープに含めるか）→ 案A承認:**
    - ① 論点: 既存混入ログのリセット導線を、SSOT関数＋CLI のみに留めるか、GUI（`POST /api/v1/raw-telemetry/reset` ＋ `SCR-013` リセットボタン）まで含めるか。
    - ② 選択肢: 案A（採用）= SSOT関数＋CLI＋GUI（`SCR-013` ヘッダー「生ログ初期化」ボタン・インライン確認、`POST /api/v1/raw-telemetry/reset`）を同時実装 ／ 案B = SSOT関数＋CLI のみに限定（最小差分、GUIは別PBIへ切り出し）。
    - ③ AI推奨案と理由: 案A。Issue #51 の運用者は主に `SCR-013` 上でログを確認するため、同じ画面から `confirmed: true` 付きで安全に初期化できる方が運用上シンプルで完結する（既存の `cleanup-stale` と同型パターンで最小実装可能）。
    - ④ 未決定時の影響: 解消済み（案A確定）。
  - **`HC-51-03`（現ワークスペースに残存する汚染済みローカル生ログ2ファイルの削除可否）→ 案A承認:**
    - ① 論点: 調査で確認された `.gitignore` 対象の既存混入ログ（`docs/reports/raw_command_audit.jsonl`: 133行中131行ダミー混入、`docs/reports/raw_console_output.log`: 35KB）を、新設リセットCLIで今回削除してよいか。
    - ② 選択肢: 案A（採用）= Stage B テスト完了後に新設 `reset-raw-telemetry` で2ファイルを削除（ドッグフーディング兼実環境クリーン化） ／ 案B = 既存ローカルファイルには触れず、運用者の手動実行に委ねる。
    - ③ AI推奨案と理由: 案A。残存データの98%超がテスト由来ダミーであり、新設リセット導線の実動確認を兼ねて即座に `SCR-013` の視認性を回復できるため。
    - ④ 未決定時の影響: 解消済み（案A確定）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-016`（`AC07`〜`AC10`）、`REQ-NFR-009`（Stage B-1）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` / `MOD-AUT-002`（`PRG-AUT-001`, `PRG-AUT-004`, `PRG-AUT-006`, `PRG-AUT-009`, `EXT-AUT-006`, `EXT-CLI-003`, `SCR-013-C01`, `INT-AUT-226`〜`231`, `FN-AUT-226`〜`231`）（Stage B-2/B-3）
- **追加・更新したテストID:** `TEST-UT-075`, `TEST-IT-056`, `TEST-ST-069`（Stage B-1〜B-3）
- **Stage B 最終独立レビュー（`ROLE-QA` / `REV-PBI-083-SB-001`）:** `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD`: 3件［`SHOULD-2` 今回対応: `02_test_report.md` へ先行261件→修正後24件再実行経緯追記、`SHOULD-1`/`SHOULD-3` バックログ切り出し: `docs/backlog/todo/PBI-084_raw_telemetry_guard_and_ast_hardening.md`］ / `NITS`: 3件）
