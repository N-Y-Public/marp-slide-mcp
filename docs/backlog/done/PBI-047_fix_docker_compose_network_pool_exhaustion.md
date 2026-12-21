---
pbi_id: "PBI-047"
title: "複数Worktree環境でのDocker Compose既定アドレスプール枯渇の恒久対策"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [42]
related_req_ids: ["REQ-FNC-008", "REQ-FNC-013", "REQ-NFR-006", "REQ-CON-001"]
related_mod_ids: ["MOD-INF-001"]
related_test_ids: ["TEST-UT-024", "TEST-IT-020", "TEST-ST-032"]
---

# [PBI-047] 複数Worktree環境でのDocker Compose既定アドレスプール枯渇の恒久対策

> 関連 GitHub Issue: [#42 - fix: 複数Worktree環境でのDocker Compose既定アドレスプール枯渇(all predefined address pools have been fully subnetted)の恒久対策](https://github.com/N-Y-Public/marp-slide-mcp/issues/42)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 多数の並行作業領域を併用した際、コンテナ実行基盤の既定ネットワーク枠が枯渇して起動不能になっていた。

### 作業内容
- 全サービスの接続方式を新規枠を消費しない標準方式へ統一し、未使用ネットワークを安全に整理する補助機能を追加する。

### 未対応時の影響・実害
- 並行開発が増えるたびに環境起動エラーで作業全体が停止し、手動清掃負担が繰り返される。

### 実施による効果
- 多数の作業領域を併用しても枯渇せず、安定した開発実行環境を維持できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 複数 Git Worktree 環境（Antigravity 2.0 および 24H365D 自律開発デーモン）で Docker Compose 開発・DoD 検証を実行する開発者・メンテナー（`ROLE-DEV` / `ROLE-MAINTAINER`）
- **〜したい (I want to):** `docker-compose.yml` の全サービス（`app`・`github-mcp`・`autonomous-gui`）を新規サブネット非消費の組み込み `bridge` ネットワーク（`network_mode: bridge`）へ統一し、併せて `dev.ps1` / `dev.sh` に未使用 Compose 既定ネットワークを安全に回収する `prune-networks` 補助コマンドを追加したい
- **なぜなら (So that):** 29 個以上の Git Worktree を併用して `docker compose run --rm app ...` や `docker compose run --rm -T github-mcp` を繰り返し実行しても Docker 既定アドレスプールが枯渇せず（`all predefined address pools have been fully subnetted` の恒久防止）、既存環境に蓄積した旧 `_default` ネットワークも安全に整理できるため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - 現行の `docker-compose.yml` にはネットワーク定義および固定プロジェクト名が指定されていないため、Docker Compose は実行元の Git Worktree ディレクトリ名ごとに個別のユーザー定義ブリッジネットワーク（`<worktree>_default`）を自動作成する。
   - `docker compose run --rm app ...` はコンテナを削除しても自動生成された `_default` ネットワークを削除しないため、Worktree を多数作成・実行すると未使用の Docker ブリッジネットワークが蓄積する。
2. **実害:**
   - Docker Desktop / Docker Engine の既定ローカルアドレスプール（約 29〜31 サブネット）が枯渇すると、`failed to create network _default: Error response from daemon: all predefined address pools have been fully subnetted` エラーが発生し、新規コンテナ実行・MCP ツール起動（`github-mcp-server` / `marp-slide-mcp`）・デーモン DoD 検証がすべて停止する。
3. **どう直すか（対応方針と方式比較）:**
   - **代替案1（トップレベル `name:` 固定のみ）の不採用理由:** 共有の 1 サブネットは依然として消費するため既存プール枯渇環境では起動できず、さらに別 Worktree での `docker compose down` が並行稼働中の他 Worktree コンテナのネットワークを巻き込んで停止させる干渉リスクが残る。
   - **代替案2（`networks: default: { name: bridge, external: true }`）の不採用理由:** Docker Engine は組み込み `bridge` ネットワークに対する Compose のネットワークスコープエイリアス付与を拒否し、`network-scoped alias is supported only for containers in user defined networks` エラーで失敗する。
   - **採用案（全サービスへ `network_mode: bridge` 明示設定 ＋ `dev.ps1` / `dev.sh` への `prune-networks` 追加）:**
     - ① `app`・`github-mcp`・`autonomous-gui` の 3 サービスすべてに `network_mode: bridge` を設定し、トップレベル `networks:` を定義しないことで、新規サブネット消費を 0 件に抑えつつ Worktree 間の `down` 干渉と stdio MCP の `Creating network` 標準エラーノイズを同時に解消する。なお、全コードベースで 3 サービス間の Compose 内部 DNS 通信は存在せず、`autonomous-gui` の `127.0.0.1:8787:8787` ポートマッピングおよび `github-mcp` の外部 HTTPS 通信も維持される。
     - ② 既に環境に蓄積した旧 `_default` ネットワークを安全に回収するため、`dev.ps1` / `dev.sh` に `prune-networks`（`-DryRun` / `--dry-run` 対応、`label=com.docker.compose.network=default` 限定）を追加する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. `docker-compose.yml`（`MOD-INF-001`）の非消費ネットワーク構成化:**
  - `services.app`、`services.github-mcp`、`services.autonomous-gui` の全 3 サービスへ `network_mode: bridge` を明示設定する。
  - トップレベル `networks:` 定義は配置せず、`docker compose config` 上で新規カスタムブリッジネットワークが定義・作成されない構成とする。
  - 各サービスの既存設定（`image`, `volumes`, `working_dir`, `user`, `environment`, `env_file`, `ports: ["127.0.0.1:8787:8787"]`, `init`, `command`）は 100% 維持する。
- **2. `dev.ps1` および `dev.sh` への未使用 Compose 既定ネットワーク整理補助サブコマンド（`prune-networks`）追加:**
  - `.\dev.ps1 prune-networks [-DryRun]` および `./dev.sh prune-networks [--dry-run]` を追加する（`dev.ps1` は `-DryRun` / `--dry-run` の両方を受理する）。
  - 削除対象はラベル `com.docker.compose.network=default` を持つ**未使用（接続コンテナ 0 件）**の Docker Compose 既定ブリッジネットワークのみに限定する（Docker 組み込み `bridge`・`host`・`none`、コンテナ接続中ネットワーク、および明示定義のユーザーカスタムネットワークは対象外とする）。
  - `-DryRun` / `--dry-run` 指定時は削除を実行せず、対象候補のネットワーク名一覧と件数を表示して終了コード `0` で終了する。
  - 通常実行時は `docker network prune -f --filter "label=com.docker.compose.network=default"` を実行し、終了コードが非ゼロの場合はそのまま終了コードを伝搬する。
  - 未対応オプション指定時はサポートオプション一覧を明示したエラーメッセージで非ゼロ終了する。
  - 両スクリプトのヘルプ出力（`default` / `*`）に `prune-networks` の説明を追記し、全追加・変更行へ全行直上平易コメント規則を適用する。
- **3. 回帰テスト・設計図書・RTM の差分更新（Stage B 実施対象）:**
  - `docker-compose.yml` の静的・動的検証テスト（全 3 サービス `network_mode: bridge` 設定、トップレベル `networks:` 非定義、複数プロジェクト名指定 `docker compose -p <unique> run --rm` 実行前後での Docker ネットワーク増加数 0 件検証）および `dev.ps1` / `dev.sh` の `prune-networks` テストを追加する。
  - 関連設計書（要件定義・方式設計・詳細設計・テスト仕様書・テスト成績書・RTM）を差分更新する。

### 2.2 やらないこと (Out of Scope)
- ホスト側の Docker Desktop / Docker Engine 設定ファイル（`daemon.json` の `default-address-pools`）の変更や自動書き換え。
- `dev.ps1` / `dev.sh` の既存サブコマンド（`start`, `up`, `stop`, `down`, `run`, `exec`, `daemon`, `gui-app`, `gui-restart`, `gui-stop`, `install-shortcut`, `unlock-worktrees`）の既存動作仕様の変更。
- `.mcp.json`・`.agents/plugins/marp-slide-mcp-tools/mcp_config.json`・`.agents/mcp_config.json` の `docker compose run --rm -T` 呼び出し引数契約の変更。
- MCP サーバー本体（`src/index.ts`）、PPTX コンバーター（`pptx_converter/`）、Marp テーマ（`themes/`）、GUI フロントエンド（`gui/`）の変更。
- 新規外部パッケージの導入。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. ネットワーク方式は `network_mode: bridge` を全 3 サービス（`app`, `github-mcp`, `autonomous-gui`）へ適用する方式に確定。
  2. 整理補助コマンド名は `prune-networks`、ドライランオプションは `dev.ps1` で `-DryRun` / `--dry-run`、`dev.sh` で `--dry-run`、未対応オプション時は非ゼロ終了と確定。
  3. 整理対象フィルタは `label=com.docker.compose.network=default` かつ未使用（接続コンテナ 0 件）に限定と確定。
- **【多義】**:
  - Issue #42 の「共有/既存ブリッジネットワーク利用」は、Docker 組み込み `bridge` ネットワークを `network_mode: bridge` で直接利用する方式とし、「整理補助」は `dev.ps1` / `dev.sh` の `prune-networks` サブコマンド追加として具体化。
- **【暗黙】**:
  1. `app`・`github-mcp`・`autonomous-gui` の 3 サービス間に Compose 内部 DNS を用いたサービス間通信が存在しないこと（全コードベース検索で確認済み）。
  2. `autonomous-gui` の `ports: ["127.0.0.1:8787:8787"]` および `github-mcp` の外部 HTTPS 通信が `network_mode: bridge` で維持されること。
  3. `networks: default: {name: bridge, external: true}` は Docker Engine のネットワークエイリアス制約により実行時エラーとなるため採用しないこと。
- **【矛盾】**:
  - トップレベル `name:` 固定のみでは複数 Worktree 並行実行時の `docker compose down` 相互干渉および既存プール枯渇環境での 1 サブネット確保失敗と競合するため、`network_mode: bridge` の採用により矛盾を解消。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docker-compose.yml` がリポジトリルートに配置されている状態, When `docker-compose.yml` および `docker compose config` の構成を検証したとき, Then 全 3 サービス（`app`, `github-mcp`, `autonomous-gui`）に `network_mode: bridge` が定義され、トップレベル `networks:` が存在せず、`autonomous-gui` の `127.0.0.1:8787:8787` ポート公開・環境変数継承・ボリュームマウント定義が維持されていること。
- [x] **AC-2:** Given Docker デーモンが稼働中で複数の Git Worktree ディレクトリ名を模擬した異なるプロジェクト名（`docker compose -p <project>`）を指定できる状態, When 複数の異なるプロジェクト名で `docker compose -p <project> config` および `docker compose -p <project> run --rm app node -e "process.exit(0)"` を連続実行したとき, Then 新規 Docker ブリッジネットワークが 1 件も作成されず（実行前後のネットワーク増加数 0 件）、Docker 既定アドレスプールを消費せずに終了コード 0 で正常終了すること。
- [x] **AC-3:** Given `dev.ps1` および `dev.sh` に `prune-networks` サブコマンドが実装された状態, When `-DryRun` または `--dry-run` を指定して実行した場合と、未対応オプションを指定して実行した場合, Then ドライラン時はラベル `com.docker.compose.network=default` の未使用ネットワーク候補一覧と件数を表示して削除を実行せず終了コード 0 で終了し、未対応オプション時はサポートオプション案内を出力して非ゼロ終了すること。
- [x] **AC-4:** Given 未使用の `com.docker.compose.network=default` ラベル付きネットワーク・コンテナ接続中ネットワーク・組み込みネットワーク（`bridge`, `host`, `none`）・カスタムネットワークが混在し得る状態, When `dev.ps1 prune-networks` および `dev.sh prune-networks` を通常実行したとき、およびヘルプ出力を検査したとき, Then `docker network prune -f --filter "label=com.docker.compose.network=default"` 相当の処理により未使用の Compose 既定ネットワークのみが削除されて組み込みネットワーク・接続中ネットワーク・他用途カスタムネットワークは維持され、両スクリプトのヘルプ出力に `prune-networks` が記載されていること。
- [x] **AC-5:** Given `PBI-047` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、全テスト合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-008`, `REQ-FNC-013`, `REQ-NFR-006`, `REQ-CON-001` / `MOD-INF-001`
- **変更対象ファイル候補（Stage B）:** `docker-compose.yml`, `dev.ps1`, `dev.sh`, `tests/test_docker_compose_network.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/02_basic_design/01_system_architecture.md`, `docs/02_basic_design/03_external_interface_specification.md`, `docs/03_detail_design/01_software_structure_design.md`, `docs/03_detail_design/03_program_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** 既存 MCP 起動 I/F（`.mcp.json` / `.agents/plugins/marp-slide-mcp-tools/mcp_config.json` / `.agents/mcp_config.json` の `docker compose run --rm -T`）および既存 `dev.ps1` / `dev.sh` サブコマンドは 100% 後方互換を維持。`dev.ps1` / `dev.sh` に新規サブコマンド `prune-networks`（`-DryRun` / `--dry-run` 対応）を追加。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-008`（`REQ-FNC-008-AC04` 追加）, `REQ-FNC-013`（`REQ-FNC-013-AC14` 追加）, `REQ-NFR-006`（拡充）, `REQ-CON-001`
- **追加・更新した設計書/モジュールID:** `MOD-INF-001`（`ADR-011`, `FNC-008` 更新含む）
- **追加・更新したテストID:** `TEST-UT-024` (`TRS-UT-024-R01`), `TEST-IT-020` (`TRS-IT-020-R01`), `TEST-ST-032` (`TRS-ST-032-R01`)
- **実施記録:** Stage A `[A-Plan]` 独立レビュー PASS 後に人間承認受領 → Stage B `[B1-Req]`〜`[B4-Impl]`（`docker-compose.yml` 全3サービス `network_mode: bridge` 統一および `dev.ps1`/`dev.sh` `prune-networks` 実装）→ `[B5-Test]`（`TEST-UT-024`, `TEST-IT-020`, `TEST-ST-032` 実装・複数プロジェクト連続実行ネットワーク増減 0 件確認・テスト仕様書/成績書更新）→ `[B6-RTM]`（RTM 更新・`done/` 移動・`verify_rtm.py` 検証）完了。
