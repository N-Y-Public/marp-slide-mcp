---
pbi_id: "PBI-094"
title: "Oracle Cloud Always Free（Ampere A1）24時間自律開発運用基盤の堅牢化・構築手順整備"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [101, 54, 91, 92]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-001", "REQ-NFR-005", "REQ-NFR-006", "REQ-NFR-009", "REQ-CON-001"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002", "MOD-INF-001"]
related_test_ids: ["TEST-ST-075", "TEST-ST-076", "TEST-ST-077", "TEST-ST-078", "TEST-IT-061", "TEST-IT-062", "TEST-IT-063", "TEST-IT-064", "TEST-UT-080", "TEST-UT-081", "TEST-UT-082", "TEST-UT-083", "TEST-UT-084"]
---

# [PBI-094] Oracle Cloud Always Free（Ampere A1）24時間自律開発運用基盤の堅牢化・構築手順整備

> 関連 GitHub Issue: [#101 - feat: Oracle Cloud Always Free（Ampere A1）上で24時間自律開発デーモンを運用できるようにする](https://github.com/N-Y-Public/marp-slide-mcp/issues/101)（統合対象: `#54`, `#91`, `#92`）

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

現在、自律開発の自動化基盤は手元のパソコンで 24 時間稼働させているため、電源・回線・更新作業・騒音・電気代および障害復旧の負担が自宅側に集中している。月額費用ゼロで使えるクラウドの Arm 系仮想サーバーへ常駐先を移せばこれらの課題を解消できる見込みだが、現行の仕組みをそのままクラウドへ載せると、同時更新による状態破損、例外発生時のロック残留、作業担当への過剰な公開権限の受け渡し、無認証での管理画面操作、停止時の取り残しプロセス、突然の回収や課金事故、バックアップ欠如といった運用上の重大な危険が残る。

### 作業内容

後方互換の維持よりも堅牢性と仕組みの単純さを優先し、手元パソコンとクラウドの双方を同じ Linux 常駐構成へ統一した上で、3 つの柱を整備する。第 1 に、状態データの二重書き込み防止、処理中断時のロック確実解放、関連プロセスの確実な安全停止、作業担当への不要な認証情報の遮断、管理画面の認証必須化、および管理画面からの安全な起動・再起動方式によって基盤本体を引き締める。第 2 に、再現可能な初期構築手順・自動再起動定義・事前診断手段・暗号化バックアップと復元手順をリポジトリへ追加する。第 3 に、容量不足時の対処、課金防止の上限設定、低稼働回収への観察手順、自宅側とクラウド側の切り替え・切り戻し手順、および試験運用判定の記録雛形を運用手順書として整理する。実際のクラウド契約や試験運用は、先行する検証の完了後に行う。

### 未対応時の影響・実害

認証情報分離や排他制御、例外時の後始末が未整備のままクラウド常駐を開始すると、状態ファイルの破損や作業中の自動公開事故、ロック残留による処理停止、管理画面への不正操作、バックアップ不能による未公開成果物の消失が発生する危険がある。また、無料枠と有料枠の境界や課金防止手順が曖昧なまま運用すると、意図しない課金や仮想サーバーの停止・削除を招く。

### 実施による効果

手元とクラウドの環境構成が揃い、安全機構と単純な運用構成が確立されることで、権限漏えいや二重実行のリスクを構造的に抑えたまま、月額ゼロのクラウド環境で安定した 24 時間稼働へ移行できる準備が整う。また、復元訓練・他社サーバーへの移転手順・月次確認項目まで明文化されるため、無料枠の条件変更や障害時にも復旧できる保守性の高い運用体制を確立できる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):**
  - メンテナー（ローカル PC 上で 24 時間稼働させている自律開発デーモンの常駐先を、月額ゼロのクラウドへ安全に移行し、ローカル Windows でも同一構成で開発・GUI 閲覧を継続したい立場）
  - 外部コントリビューター（同一構成を自身の Oracle Cloud アカウントで再現し、運用手順の不備を報告する立場）
  - AI エージェント（クラウド上の Docker 隔離サンドボックスで各工程を実行し、単一ライターとして状態ファイルとローカルスタックを保持する立場）
- **〜したい (I want to):**
  1. 後方互換性よりも堅牢性とシンプルさを優先し、手元 Windows（WSL2 Ubuntu + `systemd`）と Oracle Cloud（Ubuntu 24.04 LTS aarch64 + `systemd`）を同一構成（案A-Unified）へ統一した上で、単一ライター排他制御・例外時ロック解放・資格情報分離・認証 fail-closed 化・スーパーバイザ一元化・プロセスグループ安全停止・状態ディレクトリの作業ツリー外分離を自律開発ハーネスへ実装したい。
  2. Oracle Cloud Always Free（東京 `ap-tokyo-1`・Ampere A1・2 OCPU / 12 GB・Ubuntu 24.04 LTS aarch64）向けの再現可能な構築スクリプト・常駐設定・事前診断・`age` 暗号化バックアップおよび復元スクリプト・運用 Runbook・PoC 6 項目判定記録テンプレートを整備したい。
- **なぜなら (So that):**
  - 電源・回線・OS 更新・騒音・電気代・復旧負担の自宅依存を解消しつつ、二重起動・状態消失・例外時ロック残留・push 権限漏えい・管理画面の無防備露出・孫プロセス孤児化・idle 回収・誤課金・バックアップ喪失を構造的に防げる 24 時間運用を確立するため。

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

#### (A) 事前コード監査と確定設計方針（後方互換より堅牢性・シンプルさ優先）

| 領域 | 現行の課題（実コード監査根拠） | 確定刷新方針（`HC-101-01`〜`06` 承認済み） |
| :--- | :--- | :--- |
| **環境変数分裂とコンテナ境界** | `docker-compose.yml`（L24, L42, L61）と `.env.example`（L18）は `GITHUB_PERSONAL_ACCESS_TOKEN` を参照する一方、`scripts/autonomous_daemon.py`（L6019-L6049）の `_resolve_github_token()` は `GITHUB_PAT_MARP_SLIDE_MCP` と `GITHUB_TOKEN` のみを読み取る。さらに外部イメージ `ghcr.io/github/github-mcp-server:latest`（`docker-compose.yml` L42）は `GITHUB_PERSONAL_ACCESS_TOKEN` 契約を必須とする | ホスト・ハーネス側の正本環境変数を役割別の 2 種（通常工程用 `GITHUB_DAEMON_TOKEN`・オーナー公開専用 `GITHUB_PUBLISH_TOKEN`）へ統一し、旧 3 重フォールバックを廃止する（`HC-101-02` 確定）。外部契約上 `GITHUB_PERSONAL_ACCESS_TOKEN` が必要な `github-mcp` コンテナ境界のみ `${GITHUB_DAEMON_TOKEN:-}` を明示写像する。`app` コンテナはトークン非注入とし、`autonomous-gui` には `GITHUB_DAEMON_TOKEN` のみ注入する。クラウド常駐機（`marp-daemon` / `marp-gui`）へ `GITHUB_PUBLISH_TOKEN` を一切置かず、公開処理はローカル手元限定とする（`HC-101-06` 案A 確定） |
| **資格情報分離ゼロ** | `scripts/daemon_process_manager.py`（L850）と `scripts/autonomous_daemon.py`（L5904, L5940, L7067）が `dict(os.environ)` を丸ごと継承し、`--dangerously-skip-permissions` 付きワーカー CLI が push 可能 PAT と `AUTONOMOUS_GUI_TOKEN` を保持して実行される | ワーカー CLI および DoD サブプロセスの起動環境変数を **最小ホワイトリスト方式**（`PATH`, `HOME`, `LANG`, `LC_ALL`, `TZ`, `TERM`, `TMPDIR`, `USER`, `LOGNAME`, `DOCKER_HOST`, `XDG_RUNTIME_DIR` とプロバイダ明示指定の CLI パス変数・API キー変数のみ）へ全面変更し、GitHub トークン・GUI トークン・その他ホスト秘密情報の継承を構造的に遮断する。公開処理（`publish-bottom` / `git push`）はオーナー専用経路のみが `GITHUB_PUBLISH_TOKEN` を参照する |
| **排他制御欠落と例外時ロック残留（`#92`・`#54` 統合）** | `scripts/` 全体に OS レベルのファイルロック（`fcntl.flock`）が存在しない。`acquire_daemon_pid_lock` は TOCTOU、`daemon_state.json` はデーモン直接書込（12 箇所）＋ `save_daemon_state_checkpoint(...)` 経由（24 箇所）と GUI 書込（6 箇所、ほか `cfg_path` 1 箇所）が独立 read-modify-write、生ログはプロセス内 `threading.Lock()` のみ。さらに `execute_master_daemon_cycle()` では `in_progress_issues` / `active_sessions` 登録後の処理が `try ... finally` 未保護で例外時にロックが残留する（Issue `#54`） | Linux 単一仕様の共通 OS 排他ロックヘルパー（`fcntl.flock`、単一ロックファイル `<state_dir>/harness_state.lock`、既定タイムアウト `30` 秒、超過時非ゼロ/`ERR-VAL-007` Fail-Closed）を導入し、PID ロック取得・`daemon_state.json` 全 42 書込経路・生ログ書込・Bash バックアップ静止点（`flock(1)` と同一ロックファイル共有）をクロスプロセス排他化する（`#92` 統合確定）。加えて `execute_master_daemon_cycle()` において初回チェックポイント保存後から関数終了までを `try ... finally` で保護し、例外・中断時も冪等に `save_daemon_state_checkpoint(..., clear_issue=True)` を実行して `in_progress_issues` / `active_sessions` を確実に解放する（`#54` 統合確定）。生ログは全件再書込を廃止し追記＋サイズ上限ローテーション（`raw_command_audit.jsonl`: `500` 件かつ `16 MiB` 上限・`3` 世代、`raw_console_output.log`: `1,000` 行かつ `8 MiB` 上限・`3` 世代）へ単純化する |
| **状態混在と境界規則** | `daemon_state.json`・`daemon.pid.json`・`daemon.stop.signal`・生ログ・`handoff/`・`pr_drafts/` がすべて Git 作業ツリー内 `docs/reports/` に置かれている。また `scripts/autonomous_config_ssot.py`（L506-L514）と `docs/02_basic_design/03_external_interface_specification.md`（L615、`ERR-VAL-006`）は絶対パス・ルート外 `state_file_path` を拒否する | 単一環境変数 `MARP_HARNESS_STATE_DIR` を状態の正本ルートとし、設定ファイル内の相対パス検証（`resolve_safe_repo_rel_path`）と明確に分離した境界検証（`MARP_HARNESS_STATE_DIR` 明示時のみ、正規化実パス・シンボリックリンク解決・所有権検査・`..` 禁止を満たすルート外永続領域を許可し、設定側 `state_file_path` は引き続き相対パス限定でパストラバーサルを拒否）へ刷新する（`HC-101-03` 案A 確定）。マルチリポジトリ時は `<state_dir>/repos/<repo_slug>/` 配下へ分離し、公開リポジトリ配下へ残す定期報告（`daily/`・`weekly/`）のみ作業ツリー管理を維持する |
| **GUI 認証 fail-open・SSE・CSRF（`#91` 統合）** | `scripts/autonomous_gui_server.py` は `AUTONOMOUS_GUI_TOKEN` 未設定時に全 API 無認証となる。L4902/L4929 はデコード済み `req_path` を使うが、SSE 判定 L5907 は未デコードの `parsed.path == "/api/v1/events"` を参照する。L4946-L4969 は `Origin`/`Referer` 双方欠落時に CSRF 検証を通過し、L4950-L4952 は `Host: 127.0.0.1*`/`localhost*` を暗黙信頼する。また `?token=` クエリ認証を許可する | トークン未設定時は起動拒否（fail-closed）とし、`?token=` クエリ認証を廃止、L5907 を含む全経路でデコード・正規化後の `req_path` 判定へ統一する（`#91` 統合確定）。ブラウザ標準 `EventSource` が Bearer ヘッダを送れない制約に対しては、**`fetch` ストリーミング＋`Authorization: Bearer` ヘッダ受信方式**へ置き換えてクエリ露出を根絶する。`Host` 暗黙信頼を廃止し、変更系リクエストは Bearer 必須かつ `Origin` ヘッダ存在時は `allowed_origins`（Tailscale IP・ホスト名を設定ファイルまたは環境変数で明示列挙）との厳密一致を強制する（`Origin` 不在時は非ブラウザ CLI 向けとして Bearer 検証通過時のみ許可し、Cookie 認証は使わない）。`POST /api/v1/stack/publish-bottom`（L5583）は `GITHUB_PUBLISH_TOKEN` 未設定時に HTTP `403`（`ERR-ENV-005` 明示拒否）とし読取系（`GITHUB_DAEMON_TOKEN`）と分離する |
| **単一スーパーバイザ・案A-Unified・プロセスグループ停止** | `autonomous_gui_server.py` に `signal`（`SIGTERM`）ハンドラがなく、自己再起動を遅延サブプロセス（`python -c "sleep; Popen"`）で実行。`autonomous_daemon.py`（L7188-L7195）は `subprocess.Popen(cmd_str, shell=True, ...)` で起動し `communicate()` 無タイムアウトのため、`SIGTERM` 受信時に子・孫プロセス（CLI / Docker）が孤児化する。また `daemon_process_manager.py`（L711-L723, L1161, L1174）は `stop_requested_at_jst` を既に `daemon.stop.signal` と `daemon.pid.json` へ永続化・復元済みだが、非ロック RMW と壁時計差分（`current_dt - req_dt`）依存のため時刻補正や競合で誤判定し得る | **案A-Unified（`HC-101-02` 確定）**: ローカル Windows 開発も WSL2 Ubuntu + `systemd` の OCI 同一サーバ構成に統一し、`legacy_single`・`current_branch`・`AUTONOMOUS_HOST_HYBRID_BRIDGE=1`・Windows 専用ロック分岐（`msvcrt.locking`）・GUI 内直接 `Popen` spawn・遅延自己再起動を廃止する。<br>・**② GUI サーバー（`marp-gui.service`）の停止・再起動ボタン維持**: 通常停止（`shutdown` / `SIGTERM`）は終了コード `0` で停止維持、再起動（`POST /api/v1/server/restart`）は HTTP `200` 応答後に終了コード `42` でクリーン終了し、`systemd`（`RestartForceExitStatus=42`）に再起動を委譲する（`sudo` 不要）。<br>・**① 自律開発デーモン本体（`marp-daemon.service`）の起動・停止・再起動ボタン維持**: 停止・再起動は `daemon.stop.signal`（再起動時はフラグ＋終了コード `42`）経由とし、**停止状態からの起動ボタンは直接 `Popen` せず CLI と同一の単一サービス制御コマンド（`systemctl start marp-daemon` 固定引数・`shell=False`・最小権限 `sudoers` または polkit ルールを `bootstrap` と Runbook へ明記）** を呼び出す。<br>・**Windows ランチャー極薄化**: `scripts/launch_gui_desktop.ps1` は接続先 URL（ローカル WSL2 の `http://127.0.0.1:8787` または OCI の Tailscale URL）の `/healthz` を確認し Edge/Chrome `--app` モードで開く薄いクライアント起動器へ縮小する。<br>・**プロセスグループ停止・ハートビート**: デーモンのワーカー／DoD 起動は `start_new_session=True` を強制し、`SIGTERM` 受信時は `os.killpg` でプロセスグループ全体へ `SIGTERM` 転送、猶予（既定 `15` 秒）経過後に `SIGKILL` 送信・PID ロック解放を行う。強制停止判定は排他ロック保護下の単調参照または UTC エポック秒で統一する。デーモンは `<state_dir>/daemon.heartbeat.json`（JSON: `pid`, `updated_at_epoch`, `state`, `active_issue`）を `30` 秒以内（待機中 `15` 秒ごと・処理中スレッド定期更新）に更新し、`preflight_check.sh` が鮮度閾値 `120` 秒超過を異常検知する。<br>・**Windows 開発時の WSL2 → Windows `.exe` CLI 呼出**: Python 本体に Windows 分岐を増やさず設定ファイル（`worker_commands`）の呼出パス指定のみで吸収する。ただし WSL2 interop 経由で Windows `.exe` を起動した場合の `os.killpg` 停止伝播挙動を実測検証対象として Runbook と詳細設計へ明記する |
| **マルチリポ PID パス** | `resolve_daemon_pid_lock_path` が `repo_id` 未指定で呼ばれるため常に先頭有効リポジトリ配下を参照 | 単一スーパーバイザ配下のグローバル単一インスタンスロック（`<state_dir>/daemon.pid.json`）に統一する |
| **Compose と `systemd` の責務分界** | `docker-compose.yml` に `TZ=Asia/Tokyo`・`healthcheck`・`logging` 上限がない。`autonomous-gui` コンテナ（L44-L69）に `docker.sock` がなくホスト CLI も未同梱のため常駐デーモンを Compose 内で完結できず、`ops/systemd/marp-gui.service` と二重起動・誤露出する恐れがある | **本番常駐・ローカル WSL2 常駐とも正本は `systemd` ユニット**（デーモン／GUI／定期バックアップ／定期整理）に一本化する。`docker-compose.yml` は「`app`（検証・ビルド隔離サンドボックス）および `github-mcp`（MCP サーバー）」を共通利用し、`autonomous-gui` サービスは `profiles: ["local-gui"]` を付与して既定の `docker compose up` で誤起動しない構成（単体確認専用）とする。併せて `docker-compose.yml` 全サービスへ `TZ=Asia/Tokyo`・`logging`（`json-file`, `max-size: 10m`, `max-file: 5`）・`autonomous-gui` の `healthcheck`（`/healthz`）を追加する |

#### (B) 再現可能な構築スクリプト・常駐設定・暗号化バックアップ整備

アカウント固有情報（テナンシ OCID、IP アドレス、リージョン以外の個人情報、SSH 鍵、トークン、ホスト固有絶対パス）を一切含めない形で以下をリポジトリへ追加する（Bash スクリプトは `set -euo pipefail`・全変数クォートを必須とし、Stage B-3 で規約明文化）。

1. **冪等セットアップスクリプト（`ops/oci/bootstrap_ubuntu_arm64.sh`）**:
   - Ubuntu 24.04 LTS（aarch64 およびローカル WSL2 の x86_64 双方で動作可能）対象。OS パッケージ更新、非 root 運用ユーザー確認、SSH 鍵認証専用化・パスワード認証無効化検査（OCI 環境時）、UFW 有効化（ポート `8787` と SSH のインターネット公開を禁止し Tailscale インターフェース `tailscale0` のみ許可）、タイムゾーン `Asia/Tokyo` 設定、`systemd-timesyncd` 時刻同期確認、Docker／Docker Compose・Tailscale（OCI 環境時）・`age`・`flock`（`util-linux`）導入、状態ディレクトリ初期化（権限 `0700`）、`marp-gui` 用の最小権限 `sudoers`（`systemctl start marp-daemon` 1 コマンドのみ許可）設定テンプレート生成、再実行可能な冪等構成とする。
2. **`systemd` ユニットおよびタイマー雛形（`ops/systemd/`）**:
   - `marp-daemon.service`: 常駐デーモン本体（`Restart=on-failure`、`RestartForceExitStatus=42`、`TimeoutStopSec=30`、単一ライター起動、`GITHUB_DAEMON_TOKEN` のみの環境ファイル読込、`GITHUB_PUBLISH_TOKEN` 非設定、メモリ上限目安 `MemoryMax` 設定）。
   - `marp-gui.service`: 運用監視 GUI サーバー（`127.0.0.1:8787` または Tailscale IP 限定バインド、`AUTONOMOUS_GUI_TOKEN` 必須、`Restart=on-failure`、`RestartForceExitStatus=42`、`TimeoutStopSec=15`、`GITHUB_PUBLISH_TOKEN` 非設定［`HC-101-06` 案A 確定］）。
   - `marp-backup.service` + `marp-backup.timer`: 定期バックアップ実行。
   - `marp-maintenance.service` + `marp-maintenance.timer`: 保持期限（`handoff/` `14` 日、`pr_drafts/` `30` 日、未使用 Docker イメージ・キャッシュ定期 prune）ベースの自動整理およびディスク使用率閾値監視。
3. **暗号化バックアップ・復元・外部複製スクリプト（`ops/oci/backup_state.sh`, `ops/oci/restore_state.sh`）**:
   - 対象: `MARP_HARNESS_STATE_DIR` 配下の状態ファイル（`daemon_state.json`・監査ログ・ハートビート）、`handoff/`、`pr_drafts/`、およびリポジトリ Git 状態（`git bundle create --all`）。
   - 汚れ作業ツリー・未保全オブジェクト対策: `git status --porcelain`（未コミット・未追跡ファイル）・`git stash list`・linked worktree 残存を事前検査し、汚れまたは退避物がある場合は **黙って欠落させず警告＋既定 Fail-Closed 拒否**（明示オプション時のみ未追跡/差分パッチをアーカイブへ同梱）とする。
   - 排他静止点と暗号化: Python 側と同一の `<state_dir>/harness_state.lock` に対し `flock -x -w 30` で排他静止点を取得し、`tar`＋圧縮＋`age` 公開鍵暗号化（サーバー上に復号秘密鍵を置かない構成、`HC-101-03` 案A 確定）して SHA-256 マニフェストを生成する。`age` 未導入・ロック取得タイムアウト・公開鍵未設定時は非ゼロ終了（Fail-Closed）。Object Storage（S3 互換）および自宅側（NAS への送信コマンド雛形）の 2 系統複製に対応する。
   - 復元スクリプト Fail-Closed 契約: 復号前に SHA-256 マニフェスト照合を行い、ハッシュ不一致・復号鍵誤り・途中中断・ディスク空き容量不足（展開見積量の `2` 倍未満）・稼働中デーモン検知（PID ロック生存）・非空の復元先（明示上書きフラグなし）・`git bundle verify` 失敗時は **元ディレクトリを破壊せず一時展開領域を破棄して非ゼロ終了** する。復号秘密鍵はオフサーバーから復元時のみ一時投入する手順を明記する。
4. **事前診断スクリプト（`ops/oci/preflight_check.sh`）**:
   - 出力形式: `--format text|json`（JSON スキーマ: `overall_status`, `checked_at_jst`, `checks[]`［`id`, `status` (`PASS`/`WARN`/`FAIL`), `detail`］）。終了コード: 全件 `PASS`/`WARN` = `0`、`FAIL` 1 件以上 = `1`、引数不正 = `2`。
   - 検査項目: `uname -m`、`TZ`/`timedatectl`（`Asia/Tokyo`・時刻同期）、UFW および SSH / `8787` の `0.0.0.0` 非露出、Docker/Compose 疎通、トークン分離設定（`GITHUB_PUBLISH_TOKEN` 非混入・旧名未使用）、**無人エージェント CLI 確認**（バイナリ存在・非対話オプション疎通・認証維持状態・認証期限切れ/承認停止時のエラー検知確認）、バックアップ先と `age` 公開鍵配置、ディスク使用率閾値（`80%` `WARN` / `90%` `FAIL`）、デーモンハートビート鮮度（`120` 秒超過 `FAIL`）、メモリ使用率スナップショット（`12 GB` 中 `20%` = `2.4 GB` 超えか idle 回収観察用の記録）。

#### (C) 運用 Runbook・意思決定記録・PoC 判定記録テンプレートの整備

図書階層・文書 ID 体系（`docs/00_project_charter/03_documentation_standard.md` `DOC-GOV-003` および `docs/README.md` `DOC-IDX-001`）との整合を Stage B-2 で確定（`scripts/validation_rules_ssot.py` L33 `TIERS` に `OPS` が未定義のため、`DOC-GOV-*` へ収めるか `OPS` 階層を正本登録するか決定）した上で、運用 Runbook に以下 11 領域を網羅する。

1. **確定済み事前決定事項記録（`HC-101-05` 反映）**: ホームリージョンは **東京（`ap-tokyo-1`）**、初期は **Pay As You Go アップグレードなし（Free Tier のみ）**、**14 日間待機しても A1 作成不可の場合は PAYG へアップグレードし無料枠範囲内（compartment quota: A1 2 OCPU / 12 GB、ブロックストレージ 200 GB）で運用**する。
2. **Oracle Cloud 構築手順（＋ローカル WSL2 同一環境構築手順）**: Free Tier 申込・MFA・予算アラート作成、`VM.Standard.A1.Flex`（2 OCPU / 12 GB、Ubuntu 24.04 LTS aarch64、ブートボリューム 100〜150 GB、SSH 鍵認証）作成、`out of host capacity` 時のフォルトドメイン解除・再試行・小構成からの拡張手順、Free Trial（US\$300・30 日）での無料枠超過資源作成禁止・Trial 終了前削除手順、リポジトリ clone・`npm ci`・Docker ビルド・検証一式、エージェント CLI 導入・再起動後認証維持・確認承認待ち滞留回避・期限切れ検知の検証手順、およびローカル Windows（WSL2 Ubuntu + `systemd` + Windows `.exe` CLI interop 呼出時の停止伝播実測手順）。
3. **ネットワーク閉域化・資格情報分離**: OCI セキュリティリスト／NSG と UFW の両面で SSH・`8787` 番ポートをインターネット非公開とし Tailscale 内のみ許可する確認手順。GitHub fine-grained PAT（または GitHub App 短期トークン）による通常工程と公開処理（ローカル手元限定・`HC-101-06` 案A）の分離手順。
4. **常駐運用・切り替え・切り戻し手順**: ローカル WSL2 停止 → 状態取得・`age` 暗号化移送 → クラウド復元・起動 → 動作確認の切り替え手順、逆方向の切り戻し手順。
5. **ログ・監査台帳の保持方針とディスク上限管理**: `raw_command_audit.jsonl`（500 件 / 16 MiB / 3 世代）・`raw_console_output.log`（1,000 行 / 8 MiB / 3 世代）・`handoff/`（14 日）・`pr_drafts/`（30 日）・Docker イメージ・ブラウザキャッシュの保持上限と `marp-maintenance.timer` 運用。
6. **idle 回収への備え**: Monitoring での CPU・ネットワーク・メモリ使用率（12 GB 中 20% = 2.4 GB 超えか）の連続 7 日間日次観察・記録手順（**意図的な負荷生成は不採用**を明記）、実ワークロード・定期検証・バックアップ等の正当利用でも条件未達時の PAYG 化または有料 VPS 移行判断基準。
7. **月次コンソール確認チェックリスト**: 毎月第 1 営業日を目安に請求ゼロ・インスタンス状態・バックアップ成否・`preflight_check.sh` 結果・CLI 認証期限を確認。
8. **ボリュームバックアップ・外部二重複製・復元訓練**: 無料枠 5 個のボリュームバックアップ設定、Object Storage＋自宅側二重複製、新規インスタンスまたはローカル WSL2 への復元訓練（単一ライター再開確認）手順。
9. **他 VPS 移転チェックリスト**: 無料枠変更やアカウント停止に備えた移転手順（スクリプト再構築・状態復元・検証）。
10. **課金ガード（14 日待機後の Pay As You Go 化時）**: アップグレード前の compartment quota（A1: 2 OCPU / 12 GB、ブロックストレージ: 200 GB）設定と予算アラート設定（quota は作成停止する硬い制限、予算は通知のみの柔らかい制限であることを明記）、A1 無料枠の公式資料不整合（月 1,500 OCPU 時間・9,000 GB 時間 vs 一部価格表の 3,000 / 18,000）を前提に 2 OCPU / 12 GB を上限として扱うこと、初日からの Cost Analysis 確認と想定外課金時の即時停止手順。
11. **PoC 6 項目判定記録テンプレート**: publish 用資格情報を置かない状態で実施する以下 6 項目（① arm64 での Docker ビルド・`npm run build`・テスト・RTM 検証・PDF/PPTX 生成完走、② simulate/dry-run 1 工程完走とローカル比所要時間比較、③ 再起動後の GUI/デーモン/CLI 認証復帰および無人実行確認、④ 連続 7 日間観察でメモリ使用率が idle 条件を外れ費用ゼロ、⑤ バックアップ取得・復元訓練成功、⑥ 外部からの GUI/SSH 到達不可確認）の実測記録欄と採用／不採用判定欄。

#### (D) 先行前提ブロッカーと着手順序（`HC-101-04` 確定）

- **Stage B 着手前ゲート**: **Issue `#104`（`PBI-093`: `verify_pptx_export.js` 期待値乖離是正）をユーザー側で先行完了**し、その完了後に本 PBI（`PBI-094`）の Stage B へ進む。
- **本番切り替え・arm64 PoC 必須ゲート**: Issue `#102`（`PBI-091`: ARM64 実機・CI 検証）および `.github/workflows/ci-multiarch.yml`（[Run 52685378692](https://github.com/N-Y-Public/marp-slide-mcp/actions/runs/52685378692) `item 2` `EACCES` 権限エラー）の解消を必須ゲートとする。
- なお、`.github/workflows/ci-multiarch.yml` item 7（L71-L90）は無認証 `serve-gui` 起動のため、本 PBI の fail-closed 化と同時に一時 `AUTONOMOUS_GUI_TOKEN` 注入＋Bearer 付与へ更新する。

### 2.2 やらないこと (Out of Scope)

- 実際の Oracle Cloud Free Tier アカウント作成、MFA 設定、クレジットカード登録、14 日待機後の Pay As You Go 契約変更、実 A1 インスタンス作成、自宅 NAS への物理転送設定、および連続 7 日間の実機 Monitoring 観察（これらはメンテナーによる外部運用フェーズで実施）。
- 意図的な CPU・メモリ・ネットワーク負荷生成スクリプトの作成（Issue `#101` で明確に不採用）。
- GitHub Actions 上への自律開発ハーネス全面再設計（Issue `#101` で範囲外）。
- 先行 Issue `#104`（`PBI-093`）・`#102`（`PBI-091` / CI item 2 `EACCES` 修正）・`#103`（`PBI-092`）の本体作業。
- 既存別 Issue（`#97` Mistral Vibe 追加、`#98` レポート PBI 走査修正、`#79`〜`#82` スライド変換修正）の修正。
- 公開リポジトリへのアカウント固有情報（テナンシ OCID、実 IP、メールアドレス、SSH 秘密鍵、トークン、ホスト固有絶対パス）の記録。

## 3. 受け入れ基準 (Acceptance Criteria)

> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件を Given-When-Then 形式で記述する。

- [x] **AC-1:** Given `MARP_HARNESS_STATE_DIR` を指定した一時領域で 2 プロセスが同時に `daemon_state.json` 更新（直接書込・チェックポイント経由双方）・PID ロック取得・生ログ追記を実行する環境, When 共通排他ロック（`fcntl.flock`、`harness_state.lock`、タイムアウト `30` 秒）経由で各 `20` 回の並行操作および上限超過ログ追記（`raw_command_audit.jsonl`: `500` 件 / `16 MiB`・`raw_console_output.log`: `1,000` 行 / `8 MiB`、各最大 `3` 世代）を実行した時, Then PID ロック同時取得成功は常に `1` プロセスのみ、状態更新の消失（Lost Update）と JSON 破損は `0` 件、ログ追記欠落は `0` 件、サイズ上限超過時のローテーションが正常動作すること（`#92` 充足）。
- [x] **AC-2:** Given `execute_master_daemon_cycle()` が対象 Issue を `in_progress_issues` および `active_sessions` へ登録し初回チェックポイントを保存した直後の状態, When Stage A・ゲート審査・Stage B・DoD・PR ドラフト生成のいずれかで未捕捉例外または中断を送出した時, Then `try ... finally` 節により冪等に `save_daemon_state_checkpoint(..., clear_issue=True)` が実行され、状態ファイルおよびメモリ上の `in_progress_issues` / `active_sessions` から当該 Issue が確実に解放されること（`#54` 充足）。
- [x] **AC-3:** Given 親プロセス環境に `GITHUB_DAEMON_TOKEN`・`GITHUB_PUBLISH_TOKEN`・`AUTONOMOUS_GUI_TOKEN`・任意のダミー秘密環境変数 `TEST_HOST_SECRET` を設定した状態, When デーモンが AI ワーカーサブプロセスまたは DoD サブプロセスを起動する環境辞書を構築した時, Then 構築結果にこれら `4` 種類の機密環境変数が `0` 件であり、定義済み最小ホワイトリストに含まれる変数のみが存在すること。
- [x] **AC-4:** Given (a) `GITHUB_PERSONAL_ACCESS_TOKEN` のみ設定、(b) `GITHUB_DAEMON_TOKEN` のみ設定、(c) `docker-compose.yml` の `github-mcp` サービス定義を検証する状態, When デーモン／公開エンジンのトークン解決および Compose 構成検査を実行した時, Then (a) では曖昧フォールバックを行わず明示エラーで終了コード非 `0`（Fail-Closed）、(b) では通常取得が成功し公開処理（`publish-bottom` 含む）は `GITHUB_PUBLISH_TOKEN` 未設定として拒否（HTTP `403` / `ERR-ENV-005` または非 `0` 終了）、(c) では `github-mcp` のみに `GITHUB_PERSONAL_ACCESS_TOKEN=${GITHUB_DAEMON_TOKEN:-}` が写像され `app` にはトークンが渡されないこと。
- [x] **AC-5:** Given `AUTONOMOUS_GUI_TOKEN` を未設定または空文字で GUI サーバーを起動した状態, When サーバー初期化処理を実行した時, Then 認証無効（fail-open）で起動せず、エラーメッセージを出力して終了コード非 `0` で終了すること。
- [x] **AC-6:** Given `AUTONOMOUS_GUI_TOKEN` と許可オリジン（`allowed_origins`）を設定して GUI サーバーを起動した状態, When (a) トークンなしの API リクエスト、(b) `GET /api/v1/events?token=<valid>` クエリ認証、(c) URL エンコードされた `/%61pi/...`・`/api/%761/...` および `/api/v1/events` 経路、(d) 認証なし `POST /api/v1/stack/publish-bottom`、(e) 未許可 `Origin` ヘッダ付き変更系リクエスト、(f) `Authorization: Bearer <valid>` 付き `fetch` ストリーミング `/api/v1/events` 接続、および (g) `GET /healthz` を送信した時, Then (a)(b)(c)(d)(e) すべてが HTTP `401` または `403` で拒否され、(f) と (g) のみが HTTP `200` で応答し、トークン値をログ出力しないこと（`#91` 充足）。
- [x] **AC-7:** Given GUI サーバーおよび自律開発デーモンが `systemd` 管理下構成で稼働または停止中の状態, When (a) GUI へ `POST /api/v1/server/shutdown` または `SIGTERM`、(b) GUI へ `POST /api/v1/server/restart`、(c) 停止中デーモンに対して GUI から起動操作（`POST /api/v1/daemon/start`）、(d) 稼働中デーモンへ `daemon.stop.signal` 経由の停止／再起動、を実行した時, Then (a) は終了コード `0`、(b) は HTTP `200` 応答後に終了コード `42`（`RestartForceExitStatus=42` 対象）、(c) は直接 `Popen` せず `shell=False` の固定引数 `systemctl start marp-daemon` のみ呼び出し（モック検証）、(d) は再起動フラグ時のみ終了コード `42` でクリーン終了すること。
- [x] **AC-8:** Given `start_new_session=True` で子・孫プロセス（スリープするダミー子シェルスクリプト＋孫プロセス）を実行中のデーモンプロセス, When `SIGTERM` を送信した時, Then デーモンはプロセスグループ全体（`os.killpg`）へ停止シグナルを転送し猶予 `15` 秒以内に子・孫プロセス残存 `0` 件で自身も停止・PID ロック解放し、稼働中は `<state_dir>/daemon.heartbeat.json` が `30` 秒以内の間隔で更新されること。
- [x] **AC-9:** Given 一時ディレクトリにダミーの状態 JSON・`handoff/`・`pr_drafts/`・ローカル Git リポジトリ（未公開ブランチ `1` 本含む・作業ツリークリーン）と `age` テスト鍵ペアを用意した状態, When `ops/oci/backup_state.sh` と `ops/oci/restore_state.sh` を実行した時, Then 同一 `harness_state.lock` の `flock` 静止点取得下で暗号化アーカイブ・SHA-256 マニフェスト・`git bundle` が生成され、別ディレクトリへ復号・展開・未公開ブランチ復元した結果が元データとハッシュ完全一致すること。
- [x] **AC-10:** Given バックアップ／復元の異常系テストケース（`age` 未導入、SHA-256 マニフェスト不一致、誤った復号秘密鍵、ロック取得タイムアウト、未コミット変更／`git stash` 残存、稼働中デーモン検知、非空の復元先）を実行した状態, When `ops/oci/backup_state.sh` または `ops/oci/restore_state.sh` を実行した時, Then すべての異常系で既存データを破壊せず一時領域を清掃した上で非ゼロ終了（Fail-Closed）し、原因を明示出力すること。
- [x] **AC-11:** Given `ops/oci/bootstrap_ubuntu_arm64.sh`・`ops/oci/preflight_check.sh`・`ops/systemd/`・`scripts/launch_gui_desktop.ps1`・`docker-compose.yml`・`.github/workflows/ci-multiarch.yml`（item 7）を検査した状態, When 構文検査・単体テスト・静的スキャンを実行した時, Then `bash -n` 構文エラー `0` 件、`preflight_check.sh --format json` が定義済み JSON スキーマ（`overall_status`, `checked_at_jst`, `checks[]`）と終了コード規約（`0`/`1`/`2`）を満たし、`ops/systemd/marp-daemon.service` と `marp-gui.service` に `RestartForceExitStatus=42` と `GITHUB_PUBLISH_TOKEN` 非設定が反映され、`docker-compose.yml` に `TZ=Asia/Tokyo`・`healthcheck`・`logging` 上限（`max-size`/`max-file`）・`autonomous-gui` の `profiles: ["local-gui"]` が設定済み、`ops/oci/`・`ops/systemd/` 内にアカウント固有 OCID・実 IP・ホスト固有絶対パス・秘密鍵・トークンが `0` 件であること。
- [x] **AC-12:** Given 運用 Runbook を検査した状態, When Issue `#101` の必須 `11` 領域（確定事前決定事項［東京・初期 Free Tier・14 日待機後 PAYG 無料枠］、A1 構築と `out of host capacity`・Free Trial・無人 CLI 検証・WSL2 同一構築と Windows `.exe` interop 検証注意点、Tailscale 閉域化と資格情報分離、切り替え/切り戻し、ログ/ディスク保持方針、idle 回収観察と負荷生成不採用、月次確認チェックリスト、ボリュームバックアップ・二重複製・復元訓練、他 VPS 移転チェックリスト、PAYG 課金ガード［quota と予算の区別・公式不整合注意・2 OCPU / 12 GB 上限・Cost Analysis・緊急停止］、PoC `6` 項目判定記録テンプレート）と突合した時, Then 欠落が `0` 件、Q-09 違反（ホスト絶対パス・PII・秘密情報）と禁止曖昧語が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:**
  - `REQ-FNC-013`, `REQ-FNC-014`, `REQ-NFR-001`, `REQ-NFR-005`, `REQ-NFR-006`, `REQ-NFR-009`, `REQ-CON-001`
  - `docs/02_basic_design/01_system_architecture.md`（新規 ADR 追加: 案A-Unified 単一スーパーバイザ・状態外出し・最小環境ホワイトリスト・`age` 暗号化バックアップ・終了コード `42` 再起動方式）
  - `docs/02_basic_design/03_external_interface_specification.md`（役割別トークン環境変数、`MARP_HARNESS_STATE_DIR` 境界規則と `ERR-VAL-006` 整合、GUI fail-closed・`?token=` 廃止・`fetch` SSE・変更系認証厳格化・`ERR-VAL-007`・`ERR-ENV-005`）
  - `docs/03_detail_design/`（排他ロック共通ヘルパー、`try ... finally` 解放、環境変数最小ホワイトリスト、ハートビート・`os.killpg` プロセスグループ停止、生ログ追記ローテーション、サービス制御コマンド、バックアップ/復元/事前診断スクリプト仕様）
  - `docs/00_project_charter/02_coding_standards.md`（Bash スクリプト規約明文化）
  - `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
  - `.env.example`, `docker-compose.yml`, `.gitignore`, `.github/workflows/ci-multiarch.yml`（item 7: 一時 `AUTONOMOUS_GUI_TOKEN` 注入＋Bearer 付与）、`scripts/launch_gui_desktop.ps1`（URL 起動専用へ極薄化）
  - 影響する既存テスト（15 ファイル）: `test_autonomous_config_ssot.py`, `test_autonomous_dev_system.py`, `test_autonomous_ops_gui.py`, `test_env_type_and_chk03_ssot.py`, `test_gui_concurrency_single_config_source.py`, `test_gui_desktop_launcher_and_daemon_control.py`, `test_gui_local_stack_squash_ui.py`, `test_hybrid_split_stage_workflow.py`, `test_independent_review_gate.py`, `test_local_stacked_branch.py`, `test_per_stage_agent_selection.py`, `test_preserve_stage_agents_on_gui_daemon_start.py`, `test_publish_and_restack.py`, `test_raw_telemetry_monitoring.py`, `test_stage_b_final_review_gate.py`
  - 新設予定: `ops/oci/*.sh`, `ops/systemd/*`, 運用 Runbook（Stage B-2 で `DOC-GOV-*` へ収めるか `DOC-GOV-003`/`DOC-GOV-004`/`validation_rules_ssot.py` の `TIERS` に `OPS` 階層を追加するか確定）
- **DB/外部IF変更の有無:**
  - DB 変更なし。
  - 外部 IF 変更あり（破壊的変更・後方互換廃止）: GitHub トークン環境変数の役割別 2 種統一、`MARP_HARNESS_STATE_DIR` 状態外出し、GUI の `AUTONOMOUS_GUI_TOKEN` 必須化と `?token=` クエリ認証廃止（`fetch` ストリーミング SSE へ移行）、`legacy_single` / `current_branch` / `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` / `msvcrt.locking` 分岐 / GUI 内直接 `Popen` spawn・遅延自己再起動の廃止。
- **承認済み人間確認事項（`HUMAN-CHECK` 確定結果・2026-12-30）:**

| 管理ID | 確定決定内容 |
| :--- | :--- |
| **`HC-101-01`** | **案A 確定:** 関連 Open Issue（`#54`・`#91`・`#92`）を本 PBI へ統合し、本 PBI 完了時にあわせて Close する |
| **`HC-101-02`** | **案A-Unified 確定:** Windows 開発も WSL2 Ubuntu + `systemd` の OCI 同一構成に統一し、GUI は疎結合窓口化。`legacy_single` / `current_branch` / `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` / 旧トークン 3 重フォールバック / Windows ロック分岐 / 直接 `Popen` spawn・遅延自己再起動を廃止。GUI サーバー停止・再起動ボタン（終了コード `0` / `42`＋`RestartForceExitStatus=42`）、自律開発デーモン停止・再起動ボタン（`daemon.stop.signal`）・停止からの起動ボタン（CLI と同一の `systemctl start marp-daemon` 固定呼出）、および極薄版 `launch_gui_desktop.ps1` を維持。Windows 開発時は **WSL2 から Windows 側 `.exe` CLI を呼ぶ**（設定 `worker_commands` で吸収し、停止伝播は実測確認） |
| **`HC-101-03`** | **案A 確定:** `MARP_HARNESS_STATE_DIR` 明示時のみルート外永続領域を許可（設定側 `state_file_path` 相対限定と分離）。バックアップ暗号化は **`age`（公開鍵暗号・復号秘密鍵はオフサーバー）** |
| **`HC-101-04`** | **確定:** **Issue `#104`（`PBI-093`）のみ先行対応**。ユーザー側で `#104` 完了後に本 PBI の Stage B を進める（arm64 PoC・本番切替は `#102` / `PBI-091` 完了が必須ゲート） |
| **`HC-101-05`** | **確定:** ホームリージョンは **東京（`ap-tokyo-1`）**、初期は **PAYG アップグレードなし（Free Tier のみ）**。**14 日待機しても A1 作成不可の場合は PAYG へアップグレードし無料枠範囲内（compartment quota: A1 2 OCPU / 12 GB、ブロックストレージ 200 GB）で運用**する |
| **`HC-101-06`** | **案A 確定:** クラウド常駐機（`marp-daemon` / `marp-gui`）へ `GITHUB_PUBLISH_TOKEN` を置かず、公開処理（`publish-bottom` / `git push`）はローカル手元限定とする |

- **曖昧さ 4 分類チェック（Stage A 確定時点）:**
  - 未解決の曖昧さ・未承認の仮定マーカー: **0 件**（全 `HC-101-01`〜`06` 確定済み）。
  - 残る実測確認事項（Stage B / 運用時）: WSL2 interop で Windows `.exe` CLI を起動した際の `os.killpg` 停止伝播確認、および `#102`（`PBI-091`）完了後の arm64 実機 PoC 6 項目測定。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** `REQ-FNC-013`（`AC42`〜`AC44`）, `REQ-FNC-014`（`AC30`〜`AC31`）, `REQ-NFR-001`, `REQ-NFR-005`, `REQ-NFR-006`, `REQ-NFR-009`, `REQ-CON-001`
- **追加・更新した設計書/モジュールID:** `ADR-019`（`01_system_architecture.md` v1.18.0）, `03_external_interface_specification.md` v1.33.0（`ERR-VAL-006`/`007`/`ERR-ENV-005`）, `02_coding_standards.md` v1.2.0（§3.4 Bash規約）, `PRG-AUT-011` / `FN-AUT-232`〜`239`（`03_program_specification.md` v1.59.0）
- **追加・更新したテストID:** `TEST-ST-075`〜`078`（`[B1-Req]`）, `TEST-IT-061`〜`064`（`[B2-Arch]`）, `TEST-UT-080`〜`084`（`[B3-Detail]` 同時編集）
- **Stage B 独立審査記録（`ROLE-QA`）:** `REV-PBI-094-STAGE-B-001`（`REJECT`, `MUST: 8`）→ `REV-PBI-094-STAGE-B-002`（`REJECT`, `MUST: 4`）→ `REV-PBI-094-STAGE-B-003`（`PASS`, `reviewed_sha: b19e1011c93bc100a853939a91d96609d59e62c2`, `MUST: 0` / `HUMAN-CHECK: 1` [`HC-094-01`] / `SHOULD: 0` / `NITS: 2` [`NITS-3`, `NITS-4`]）。
- **検証エビデンス:** Docker 内 `npm run build` / `bash -n ops/oci/*.sh` / `node --check gui/app.js` / `py_compile` Exit `0`、全 `unittest` `296/296 OK`、`verify_rtm.py` `PASS`（`error_count: 0`, `code_functions: 377/377/377`, `doc_syntax_files: 38`）。
- **完了時ユーザー確認事項（`HC-094-01`）:** GitHub トークン系環境変数が完全未設定のときのみ空文字を返し、正本または旧名が 1 つでも存在する場合は `ERR-ENV-005` で Fail-Closed 拒否する現行方針を維持（完全未設定時も拒否するかはユーザー判断）。
