---
pbi_id: "PBI-027"
title: "24H365D自律開発運用のGUI監視・レポート返答・実行環境隔離監視ダッシュボード構築"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [31]
related_req_ids: ["REQ-FNC-014", "REQ-NFR-009"] # 例: ["REQ-FNC-001", "REQ-NFR-001"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"] # 例: ["MOD-SRV-001"]
related_test_ids: ["TEST-UT-011", "TEST-IT-009", "TEST-ST-019"] # 例: ["TEST-UT-001"]
---

# [PBI-027] 24H365D自律開発運用のGUI監視・レポート返答・実行環境隔離監視ダッシュボード構築

> 関連 GitHub Issue: [#31 - feat: 24時間365日開発の運用をGUIで確認できるようにしたい。](https://github.com/N-Y-Public/marp-slide-mcp/issues/31)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発の稼働状況・定期報告への返答・実行環境の安全確認をすべて文字操作と直接編集で行う必要があり負担が高かった。

### 作業内容
- ブラウザから進行状況・報告返答・実行環境と境界逸脱監視を一元操作でき、複数リポジトリ拡張にも耐える管理画面を構築する。

### 未対応時の影響・実害
- 異常検知や判断承認の遅れが生じ、運用負荷が高止まりする。

### 実施による効果
- 管理画面ひと目で全体状態と安全ランプを把握し、迅速な返答と統制を行える。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 本プロジェクトのメンテナー
- **〜したい (I want to):** 24時間365日自律開発デーモンの稼働状況（GitHub残存Issue・PR状態、各Issueの現在工程・担当エージェント・使用モデル・経過時間・工程ステータス）、日報・週報の状態確認およびGUI上からの直接コメント返答、ならびに各エージェントの実行環境（ローカル・ローカル仮想環境・クラウド）の状態および環境外への脱獄・境界逸脱の有無をブラウザGUIで一元監視・操作したい。さらに、将来的な複数リポジトリ同時稼働および各リポジトリ内での複数Issue同時並行処理に対応可能な拡張構造とし、商用利用可能な既存オープンソースプロジェクトの活用可否も踏まえて設計・構築したい
- **なぜなら (So that):** 現状ではデーモンの進捗確認、日報・週報の閲覧とコメント返答、およびGitHub上のIssue・PR状態確認をすべてCLIおよびファイル直接編集で行う必要がありモニタリング負荷が高いため、GUIによるリアルタイム可視化と安全な統制環境を実現するため（Issue #31）

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 商用利用可能OSSの調査・比較と方式決定（`ADR-008` 確定反映済み）**:
  - 許容型OSSライセンス（MIT / Apache-2.0 / SIL OFL 1.1）で完全に商用利用可能な類似プロジェクト（`BloopAI/vibe-kanban` [Apache-2.0]、`builderz-labs/mission-control` [MIT]、`paperclipai/paperclip` [MIT]、`generalaction/emdash` [Apache-2.0]、`All-Hands-AI/OpenHands` [MIT コア]）のアーキテクチャ・ライセンス・既存Pythonデーモン（`scripts/autonomous_daemon.py`）との親和性を比較評価した。
  - 確定済み仕様 (`ASM-001`): `builderz-labs/mission-control`（MIT）のコントロールプレーン型監視設計および `BloopAI/vibe-kanban`（Apache-2.0）のマルチリポジトリ・カンバンUXを参照し、外部DB不要かつDockerコンテナ内で完結する軽量Webダッシュボード（Python 3標準ライブラリHTTP/SSEサーバー＋Liquid Glass SPA＋SIL OFL 1.1 `IBM Plex Sans JP` / `IBM Plex Mono` フォント）として `autonomous_daemon.py` / `daemon_state.json` / `docs/reports/` とネイティブ統合した。
- **2. GitHub Issue・PR状態およびエージェント工程・モデル・所要時間の可視化**:
  - GitHub REST API（`fetch_open_issues_from_github` および `fetch_open_pulls_from_github` + 30秒TTLキャッシュ）とデーモン状態・テレメトリを統合し、残存Issue一覧、関連PR一覧・状態、および各Issueの現在工程をフルHD常時監視向け4列ミニマル計器盤カンバン（`SCR-008`）で表示する。
  - `scripts/autonomous_daemon.py` のワーカー実行履歴（`worker_history`）および現在稼働中セッション情報へ、`repo_id`、担当エージェントロール、プロバイダ・モデル名、開始日時（JST ISO8601）、経過秒数・所要時間、および実行環境区分を記録するよう拡張した。
- **3. 日報・週報の状態確認およびGUIからの直接コメント返答**:
  - `docs/reports/daily/`（07:30 / 11:50 / 18:00 JST）および `docs/reports/weekly/`（毎週水曜 16:00 JST）の生成済みレポート一覧、スロット状態、エスカレーション件数、およびメンテナー返答状態をスライドオーバードロワー（`SCR-009`）で閲覧可能にした。
  - 確定済み仕様 (`ASM-004`): `docs/templates/tpl_97_weekly_report.md` へ第6節コメント記入欄を追加し、GUI上のフォームから送信された自由記述コメントおよび指示タグ（`[APPROVE: ...]`、`[REJECT: ...]`、`[PRIORITY: #xx]`）を対象Markdownファイルのコメント欄へ追記保存すると同時に、指示タグが含まれる場合は `apply_maintainer_feedback` 経由で `daemon_state.json` へ即時反映する（指示タグ無しの自由記述は状態配列を変更せずコメント保存・返答状態更新のみ実施）。
- **4. 実行環境（ローカル / ローカル仮想環境 / クラウド）および脱獄・境界逸脱監視**:
  - 確定済み仕様 (`ASM-003`): `scripts/sandbox_monitor.py` を実装し、各ワーカーセッションの実行環境種別（`local` / `local-vm` / `cloud`）分類および4層境界検査（Worktree外パス操作、Docker隔離整合性、危険コマンド・権限昇格、事前アカウント検証ゲート）を実行して `SCR-010` に可視化し、逸脱時は `ESCAPE_DETECTED`（`ERR-ENV-005`）として自動停止・隔離およびホストパス・PIIマスク済み監査証跡ログ記録を行う。
- **5. 複数リポジトリ・複数Issue同時並行対応を見据えたマルチテナント設計**:
  - 設定ファイル（`autonomous_config.json`）、状態スキーマ、APIエンドポイント、ヘッダーリポジトリ切替、および運用設定ドロワー（`SCR-011`）を `repositories[]` およびリポジトリ別 `max_concurrent_issues >= 1` 対応で構築し、既定設定（単一リポジトリ `N-Y-Public/marp-slide-mcp`、`max_concurrent_issues = 1`）での後方互換性を維持した。
- **6. GUIサーバー起動・Docker統合およびセキュリティ統制**:
  - 確定済み仕様 (`ASM-002`): GUIサーバーは既定でローカルループバック（`127.0.0.1:8787`）へバインドし、Origin/CSRF検証、パストラバーサル防止、任意トークン認証（`AUTONOMOUS_GUI_TOKEN`）、およびホスト絶対パス・PII非出力を強制する。`docker-compose.yml` に専用サービス `autonomous-gui` を追加した。
- **7. 運用ドキュメントおよび取扱説明書スライドの更新**:
  - 設計図書群（要件定義・方式設計・詳細設計・画面仕様・テスト仕様・テスト成績書・RTM）および `slides/D01-000002_24H365D自律開発運用取扱説明書` へGUI運用手順・監視画面仕様を反映しPDFを再生成した。

### 2.2 やらないこと (Out of Scope)
- 人間の承認を経ない `main` ブランチへの自動マージまたはForce Push機能（自律開発の上限はPR作成・ドラフト生成までとする）。
- 商用利用制限のあるライセンス（AGPL、SSPL、有償専用ライセンス）のOSSまたは外部有償SaaS課金APIの導入。
- インターネット全域へ無認証で公開するマルチユーザーSaaS認証基盤（SSO・課金・外部クラウドプロビジョニング自動課金）の構築。
- 既存Marpスライド生成MCPツール（`src/index.ts`）のスライド描画仕様変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 対象リポジトリのGitHub Open Issue・PR情報および常駐デーモンの拡張テレメトリ（`daemon_state.json`）が存在する状態において, When メンテナーがGUIダッシュボードのIssue・工程監視ビューを表示したとき, Then 残存Issue一覧、PR状態、各Issueの現在工程（Stage A / 独立審査 / Stage B / DoD / PRドラフト / 保留 / 完了）、担当エージェントロール、使用プロバイダ・モデル名、開始時刻・経過時間、および工程ステータスが一覧表示されること。
- [x] **AC-2:** Given `docs/reports/daily/` および `docs/reports/weekly/` に出力された日報・週報ファイルが存在する状態において, When メンテナーがGUIのレポートビューから対象レポートを閲覧しコメントおよび指示タグ（`[APPROVE: ...]`、`[REJECT: ...]`、`[PRIORITY: #xx]`）を送信したとき, Then レポート一覧の返答状態が更新され、対象Markdownファイルのコメント欄へ追記保存されるとともに `apply_maintainer_feedback` 経由で `daemon_state.json` へ即時反映されること。
- [x] **AC-3:** Given ワーカーセッションがローカル（`local`）、ローカル仮想環境・Docker（`local-vm`）、またはクラウド（`cloud`）のいずれかで稼働または終了した状態において, When 実行環境監視モジュールが環境状態および脱獄・境界逸脱（割り当てリポジトリ外パス操作、Docker隔離不整合、危険コマンド、アカウント検証違反）を検査したとき, Then GUIの環境監視ビューに実行環境区分・稼働状態・健全性ステータス（`OK` / `WARNING` / `ESCAPE_DETECTED`）が表示され、逸脱検知時には該当ワーカーの停止・隔離処理および証跡ログ付きアラート表示が実行されること。
- [x] **AC-4:** Given データモデル・APIスキーマ・GUIナビゲーションが複数リポジトリおよびリポジトリ別複数並行Issue管理に対応した構造で実装されている状態において, When 複数リポジトリ定義および各リポジトリ内の複数同時進行Issueを含むテレメトリデータをGUIへ読み込んだとき, Then リポジトリ単位の切替・集約表示と各リポジトリ内の複数同時進行Issueカードが破綻なく表示され、既定構成（単一リポジトリ・`max_concurrent_issues = 1`）との後方互換性が維持されること。
- [x] **AC-5:** Given 商用利用可能OSS調査結果に基づく方式選定記録（`ADR-008`, `ADR-009`）および新規依存パッケージ審査が完了した状態において, When 採用するOSSコンポーネントのライセンスおよびGUIサーバーのセキュリティ制御（ローカルバインド既定、パストラバーサル防止、入力サニタイズ、ホスト絶対パスおよびPII非出力）を検査したとき, Then すべての依存コンポーネントが商用利用可能な許容型OSSライセンス（MIT / Apache-2.0 / BSD / ISC / SIL OFL 1.1）であり、セキュリティ違反およびホスト絶対パス・PII露出が0件であること。
- [x] **AC-6:** Given Stage Bの設計書差分更新・規約準拠実装・テスト追加・運用取扱説明書更新が完了した状態において, When Dockerコンテナ内で `npm run build`、自動テスト（`python3 -m unittest discover -s tests -p "test_*.py"`）、および `verify_rtm.py` を実行したとき, Then ビルドエラー0件、追加および既存テスト全件合格、トレーサビリティ断絶0件・設計図書構文違反0件（終了コード0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-014`, `REQ-NFR-009` 承認済み）
  - `docs/02_basic_design/01_system_architecture.md`〜`03_external_interface_specification.md`（`ADR-008`, `ADR-009`, `FNC-014`, `EXT-CLI-006`, `EXT-AUT-001`〜`004`, `ERR-VAL-006`, `ERR-ENV-005` 承認済み）
  - `docs/03_detail_design/01_software_structure_design.md`〜`07_screen_specification.md`（`MOD-AUT-002`, `INT-AUT-004`〜`006`, `PRG-AUT-004`, `PRG-AUT-005`, `FN-AUT-008`〜`012`, `DAT-FIL-005`〜`007`, `DAT-TYP-012`〜`016`, `SCR-008`〜`SCR-011`, `TRN-005`〜`012` 承認済み）
  - `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
  - `slides/D01-000002_24H365D自律開発運用取扱説明書/`
- **DB/外部IF変更の有無:**
  - あり（`scripts/autonomous_gui_server.py`, `scripts/sandbox_monitor.py`, `gui/`, `scripts/autonomous_daemon.py` 拡張, `scripts/autonomous_dev_loop.py serve-gui`, `scripts/autonomous_config.json`, `docker-compose.yml`）
- **商用利用可能OSS調査サマリー（Stage A 事前調査・確定済み）:**
  | OSSプロジェクト | ライセンス | 商用利用 | 技術スタック・特徴 | 本プロジェクトへの適用評価 |
  | :--- | :--- | :---: | :--- | :--- |
  | `builderz-labs/mission-control` | MIT | 可 | Next.js / TypeScript + SQLite + WebSocketゲートウェイ型コントロールプレーン、エージェント監視・セキュリティ検査 | ゲートウェイ型コントロールプレーン設計・エージェント健全性/セキュリティ監視モデルを採用 |
  | `BloopAI/vibe-kanban` | Apache-2.0 | 可 | Rust + React/TypeScript、Git Worktree隔離によるマルチIssueカンバンUI | マルチリポジトリ・並行IssueカンバンUXを参照 |
  | `paperclipai/paperclip` | MIT | 可 | Node.js / TypeScript + PostgreSQL、階層ロール（CEO/QA等）・承認ボード・ハートビート統制 | IPAロール体系・承認ゲート概念と近いがPostgreSQL依存で重量過多 |
  | `generalaction/emdash` | Apache-2.0 | 可 | Electronデスクトップ + SQLite + Git Worktree、対話型マルチCLIエージェント | デスクトップアプリ前提で24H365Dヘッドレスデーモン監視には不向き |
  | `All-Hands-AI/OpenHands` | MIT（コア） | 可（一部Enterprise除外） | Python + React + Dockerサンドボックスの統合エージェント基盤 | 既存 `autonomous_daemon.py` およびワーカー群を置換する構成となり過剰 |
- **確定済み仮定管理一覧（すべてメンテナー承認済み）:**
  | 仮定ID | 曖昧さ分類 | 未確定事項 | 確定採用事項 |
  | :--- | :--- | :--- | :--- |
  | `ASM-001` | 確定済み | 商用利用可能OSSの具体的な活用方式 | `mission-control`（MIT）と `vibe-kanban`（Apache-2.0）の設計思想に基づくDocker完結ゼロDB・Liquid Glass SPA + `IBM Plex Sans JP` / `IBM Plex Mono`（SIL OFL 1.1）方式を採用確定 |
  | `ASM-002` | 確定済み | GUIサーバーの公開範囲・既定ポート・認証方式 | `127.0.0.1:8787` ループバック限定バインド、Origin/CSRF検証、任意 `AUTONOMOUS_GUI_TOKEN` Bearer認証を採用確定 |
  | `ASM-003` | 確定済み | 環境外脱獄・境界逸脱監視の検知ルールとアクション | 実行環境3区分（`local`/`local-vm`/`cloud`）＋4層境界検査＋`ERR-ENV-005`（`ESCAPE_DETECTED`）自動停止隔離を採用確定 |
  | `ASM-004` | 確定済み | 日報・週報へのGUI返答時の永続化先と週報対応 | 日報・週報（第6節追加）双方のコメント欄へ追記保存し、指示タグ含む場合のみ `apply_maintainer_feedback` で状態同期を採用確定 |

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-014` (`REQ-FNC-014-AC01`〜`AC06`), `REQ-NFR-009`（Approved）
- **追加・更新した設計書/モジュールID:** `ADR-008`, `ADR-009`, `FNC-014`, `EXT-CLI-006`, `EXT-AUT-001`〜`EXT-AUT-004`, `ERR-VAL-006`, `ERR-ENV-005`, `MOD-AUT-002`, `INT-AUT-004`〜`INT-AUT-006`, `PRG-AUT-004`, `PRG-AUT-005`, `FN-AUT-008`〜`FN-AUT-012`, `DAT-FIL-005-F05`〜`F07`, `DAT-FIL-006-F04`, `DAT-FIL-007`, `DAT-TYP-012`〜`DAT-TYP-016`, `SCR-008`〜`SCR-011`, `TRN-005`〜`TRN-012`（Approved）
- **追加・更新したテストID:** `TEST-UT-011` (`TRS-UT-011-R01`), `TEST-IT-009` (`TRS-IT-009-R01`), `TEST-ST-019` (`TRS-ST-019-R01`)
