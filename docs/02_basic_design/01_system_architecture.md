---
id: DOC-BD-001
title: システム方式設計書
doc_type: basic_design
version: 1.19.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - basic-design
  - architecture
  - system-architecture
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」におけるシステム全体構成、実行基盤、および主要な方式判断記録（ADR）を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- システム要件: [[01_requirements_specification#1 本書の位置づけ|要件定義書]]
- 機能仕様: [[02_functional_specification#1 本書の位置づけ|機能仕様書]]
- 外部I/Fおよびエラー体系: [[03_external_interface_specification#1 本書の位置づけ|外部I/F仕様書]]
- ソフトウェア内部構造: [[01_software_structure_design#1 本書の位置づけ|ソフトウェア構造設計書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編および旧方式設計テンプレート統合 |
| 1.1.0 | 2026-11-07 | PBI-019 | 24H365Dマルチエージェント自律開発・2階層レポーティング方式（ADR-005）の追加 |
| 1.2.0 | 2026-11-09 | PBI-022 | 常駐Pythonオーケストレーター主導・ステートレスAIワーカー呼び出し方式（ADR-006）の追加 |
| 1.3.0 | 2026-11-26 | PBI-024 | Antigravityプラグイン形式とClaude Code設定ファイル併設によるDocker MCP統一方式（ADR-007）の追加 |
| 1.4.0 | 2026-11-29 | PBI-027 | 24H365D運用監視GUIコントロールプレーン構成および方式判断記録（ADR-008, ADR-009）の追加（Approved） |
| 1.5.0 | 2026-11-30 | PBI-027 | ADR-008へのフルHD常時表示コックピット＋オンデマンドドロワーUX方式の追記（Approved） |
| 1.6.0 | 2026-11-30 | PBI-027 | ADR-008へのApple/Linear風ミニマル計器盤カンバンUX方式の反映（Approved） |
| 1.7.0 | 2026-12-01 | PBI-027 | ADR-008へのLiquid Glassデザイン言語およびSIL OFL 1.1商用利用可能日本語フォント（`IBM Plex Sans JP` / `IBM Plex Mono`）選定追記（Approved） |
| 1.8.0 | 2026-12-02 | PBI-028 | Web App Manifest・OS別ワンクリックランチャーおよびハイブリッドGUI管理デーモン制御方式（ADR-010）の追加（Approved） |
| 1.9.0 | 2026-12-08 | PBI-046 | 生データリアルタイム監視コレクター（`PRG-AUT-009`）・`GET /api/v1/raw-telemetry`（`EXT-AUT-006`）・真実性検証ドロワー（`SCR-013`）構成の追記（Approved） |
| 1.10.0 | 2026-12-08 | PBI-047 | 複数Worktree環境向けDocker Compose組み込みbridgeネットワーク統一方式（ADR-011）の追加（Approved） |
| 1.11.0 | 2026-12-14 | PBI-054 | 工程別独立エージェント実行・7種専用「成果報告・作業依頼書」テンプレートおよび `.gitignore` 対象配置方式（ADR-012）の追加（Approved） |
| 1.12.0 | 2026-12-15 | PBI-058 | 工程分割ハイブリッドリレー・二層Docker隔離・条件付きクラウドエスカレーション方式（ADR-013）の追加（Approved） |
| 1.13.0 | 2026-12-16 | PBI-060 | ローカル完結Stacked Branch連鎖管理・`local_stack[]` 台帳永続化・非昇格隔離ロールバック方式（ADR-014）の追加（Approved） |
| 1.14.0 | 2026-12-17 | PBI-061 | オーナー専用最下層スタックローカルSquashマージ＆`main`公開・拡充完了コメント自動投稿・上位自動Restack方式（ADR-015）の追加（Approved） |
| 1.15.0 | 2026-12-19 | PBI-063 | 唯一の変更口設定ファイル更新一本化およびGUI/デーモン間2段階並行数制約方式（ADR-016）の追加（Approved） |
| 1.16.0 | 2026-12-22 | PBI-074 | ID採番・Q-09衛生・禁止語動的読込・PBI/AC検証・完了レジューム判定のハイブリッドSSOTモジュール統合方式（ADR-017）の追加（Approved） |
| 1.17.0 | 2026-12-30 | PBI-090 | Linux ARM64対応・apt版Chromium単一SSOT化・旧互換パス廃止・マルチアーキCI方式（ADR-018）の追加（Approved） |
| 1.18.0 | 2026-12-30 | PBI-094 | Oracle Cloud Always Free（Ampere A1）24時間運用基盤・案A-Unified単一スーパーバイザ・状態外出し・最小環境ホワイトリスト・`age`暗号化バックアップ・終了コード42再起動方式（ADR-019）の追加（Approved） |
| 1.19.0 | 2026-12-31 | PBI-095 | Mistral Vibe CLIプロバイダ（`mistral-vibe`）9件目追加・SSOT単一導出・`--prompt-file`一時ファイル安全引き渡し・後続切り出し（#105/#106）方式（ADR-020）の追加（Approved） |

# 2 システム構成

## 2.1 構成図

本システムは5つの階層によって構成される。

```mermaid
flowchart TB
    subgraph L5 ["Layer 5: AIエージェントおよびクライアント層"]
        AGY["Antigravity / IDE"]
        CLAUDE["Claude Desktop / Cursor"]
        CLI_USER["開発者 / CI"]
    end

    subgraph L4 ["Layer 4: MCP サービス制御層 (MOD-SRV-001)"]
        STDIO["Stdio JSON-RPC Transport"]
        ZOD["Zod Schema Validator"]
        CRUD["Slide CRUD & Markdown Builder"]
    end

    subgraph L3 ["Layer 3: 変換実行層 (MOD-PPT-001)"]
        MARP_CLI["Marp CLI Runner"]
        PUPPETEER["Puppeteer / Chromium"]
        PPTX_GEN["PptxGenJS Generator"]
    end

    subgraph L2 ["Layer 2: レンダリングプラグイン層 (MOD-ENG-001)"]
        MARP_CORE["Marp Core Engine"]
        TOC_PLUG["marp_toc 目次生成プラグイン"]
    end

    subgraph L1 ["Layer 1: テーマおよび成果物資産層 (MOD-THM-001)"]
        THEME_CSS["business-slide-theme.css"]
        SLIDE_FS[("slides/ ディレクトリ")]
    end

    AGY & CLAUDE <--> STDIO
    CLI_USER --> MARP_CLI & PUPPETEER
    STDIO --> ZOD --> CRUD
    CRUD --> SLIDE_FS
    CRUD --> MARP_CLI
    MARP_CLI --> MARP_CORE --> TOC_PLUG --> THEME_CSS
    PUPPETEER --> MARP_CORE
    PUPPETEER --> PPTX_GEN --> SLIDE_FS
```

また、24H365D自律開発運用監視コントロールプレーン（`PBI-027`）は次の構成をとる。

```mermaid
flowchart TB
    subgraph OPS_USER ["メンテナー操作層 (ブラウザ)"]
        GUI_UI["運用監視GUI SPA (SCR-008〜SCR-013)"]
    end

    subgraph OPS_CTL ["コントロールプレーン層 (MOD-AUT-002)"]
        GUI_SRV["GUI HTTP/SSE サーバー (PRG-AUT-004)"]
        SBX_MON["実行環境・脱獄境界監視 (PRG-AUT-005)"]
        RAW_TEL["生データ収集・7軸検証 (PRG-AUT-009)"]
    end

    subgraph OPS_DAEMON ["自律開発オーケストレーター層 (MOD-AUT-001)"]
        DAEMON["常駐Pythonデーモン (PRG-AUT-003)"]
        REPORT_GEN["日報・週報生成器 (PRG-AUT-002)"]
    end

    subgraph OPS_DATA ["永続状態・外部API"]
        STATE_JSON[("daemon_state.json / autonomous_config.json")]
        REPORTS_FS[("docs/reports/daily, weekly, raw_*")]
        GH_API["GitHub REST API (Issues / PRs)"]
    end

    GUI_UI <-->|"HTTP JSON / SSE (127.0.0.1:8787)"| GUI_SRV
    GUI_SRV --> STATE_JSON
    GUI_SRV --> REPORTS_FS
    GUI_SRV --> GH_API
    GUI_SRV <--> SBX_MON
    GUI_SRV --> RAW_TEL
    RAW_TEL --> REPORTS_FS
    DAEMON --> STATE_JSON
    DAEMON --> REPORT_GEN --> REPORTS_FS
    DAEMON --> GH_API
    DAEMON --> SBX_MON
    DAEMON --> RAW_TEL
```

## 2.2 実行環境

| 項目 | 内容 |
| :--- | :--- |
| コンテナOS | Debian GNU/Linux 12 (bookworm)（`linux/amd64` 検証済み / `linux/arm64` 動く見込みだが未検証・`PBI-091` 追跡） |
| ランタイム | Node.js 22 LTS, Python 3.11 |
| ブラウザ | Debian apt版 Chromium (`/usr/bin/chromium`、単一SSOT、`PUPPETEER_SKIP_DOWNLOAD=true`) |
| フォント | `fonts-ipafont-gothic`, `fonts-noto-cjk` |
| 開発統制 | Docker Compose Sandbox（マルチアーキテクチャタグ維持必須） |

# 3 方式判断記録

## 3.1 ADR-001 Docker Sandbox環境の徹底

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-CON-001` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | ホストOS差分によるフォント崩れやレンダリング差異を防止する必要があった |
| 判断 | すべての開発、ビルド、テスト実行をDockerコンテナ経由に限定する |
| 代替案 | ホスト直接実行 |
| 影響 | ホスト環境を汚染しない再現性を確保する |

## 3.2 ADR-002 Stdio JSON-RPC 2.0 によるMCPサーバー統合

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | AIエージェントが安全かつローカル完結でスライド操作を行えるプロトコルが必要であった |
| 判断 | Model Context Protocol公式SDKに基づくStdioServerTransportを採用する |
| 代替案 | HTTP REST APIサーバー |
| 影響 | ネットワークポート開放なしでAIクライアントと直結可能とする |

## 3.3 ADR-003 Puppeteer DOM解析によるネイティブPPTX変換

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-005` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | Marp標準PPTX出力はスライドが1枚画像となり再編集ができなかった |
| 判断 | Puppeteerで中間HTMLのDOM座標とスタイルを計測しPptxGenJSオブジェクトへ変換する |
| 代替案 | Pandoc PPTX変換 |
| 影響 | テキストや図形をPowerPoint上で個別選択・再編集可能とする |

## 3.4 ADR-004 統一数字クラス命名体系による要素リサイズ

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-002` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 表やコードブロックのクラス名が不統一で微調整段階が不足していた |
| 判断 | 全主要要素共通の10段階数字クラス（`{要素名}-1`〜`10`）を導入する |
| 代替案 | Tシャツサイズクラスの細分化 |
| 影響 | 直感的な微調整を可能としつつ既存クラスとの後方互換性を維持する |

## 3.5 ADR-005 マルチエージェント分離審査と2階層定期レポーティングによる24H365D自律開発方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-011` `REQ-NFR-008` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | メンテナーが不在の間も自律的にIssueを消化しつつ、単一AIの自己承認による品質劣化を防ぎ、メンテナーと上位マネジメント双方に非同期報告を行う必要があった |
| 判断 | Stage A起票エージェントとStage A→Bゲート審査エージェントを別コンテキストに分離し、1日3回（07:30/11:50/18:00）のメンテナー向け日報と毎週水曜16:00のプロジェクトとりまとめ向け週報を専用テンプレートから自動生成する方式を採用する |
| 代替案 | 単一エージェントによる自己完結実行および単一フォーマットの日次報告 |
| 影響 | 自己承認による手戻りを防止し、現場メンテナーと上位マネジメントそれぞれの意思決定粒度に最適化された非同期協業を実現する |

## 3.6 ADR-006 常駐Pythonオーケストレーター主導・工程別ステートレスAIワーカー呼び出し方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-NFR-008` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 単一チャットセッション内の `/goal` 指示では1件のIssue完了で目標達成とみなして停止し、また無理に継続するとコンテキスト上限到達による推論劣化や定時レポートの遅延が生じる課題があった |
| 判断 | 決定論的な常駐Pythonデーモン（`autonomous_daemon.py`）を「主」として稼働させ、時計監視による定時レポート直接出力と日報フィードバックスキャンを行い、1工程（Stage A・独立審査・Stage B）ごとに新規ステートレスAIワーカーセッションを外部起動して破棄する方式を採用する |
| 代替案 | 単一チャットスレッド内での `/goal` 継続、またはOS Cronとシェルスクリプトのみによるバッチ実行 |
| 影響 | コンテキストウィンドウ肥大化と1件完了停止問題を解消し、起票・審査のプロセス完全分離と1秒の遅延もない定時レポーティングを実現する |

## 3.7 ADR-007 Antigravityプラグイン形式とClaudeプロジェクト設定によるDocker MCP統一

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-008` `REQ-NFR-005` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | Antigravityは `.agents/mcp_config.json` 単体を自動ロードせず、さらにプラグインの `mcp_config.json` では `${env:...}` 形式のOS環境変数展開が行われないため、GitHub MCP未接続や認証失敗およびグローバル設定の古いローカルMCP参照が生じる課題があった |
| 判断 | Antigravity向けに `.agents/plugins/marp-slide-mcp-tools/`（`plugin.json` と `mcp_config.json`）を配置し、Claude Code向けにリポジトリ直下へ `.mcp.json` を併設した上で、双方とも `env` の `${env:...}` を排し `docker compose run --rm -T` でホスト環境変数を直接継承する方式を採用する |
| 代替案 | グローバル設定 `~/.gemini/config/mcp_config.json` への固定パス登録 |
| 影響 | AntigravityとClaude Codeの双方がリポジトリごとの `docker-compose.yml` を介してPAT分離とDocker統一実行を自動適用できる |

## 3.8 ADR-008 商用利用可能OSS設計思想の採用によるDocker完結型24H365D運用監視GUIコントロールプレーン方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-014` `REQ-NFR-009` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 24H365D自律開発デーモンの稼働状況・日報週報返答・実行環境隔離監視をGUI化する必要があり、商用利用可能な既存OSSの活用可否と既存Pythonデーモンとの統合方式を選定する必要があった |
| 判断 | 確定済み仕様: ASM-001 許容型ライセンス（MIT / Apache-2.0）で商用利用可能なOSS群（`builderz-labs/mission-control` [MIT]、`BloopAI/vibe-kanban` [Apache-2.0]、`paperclipai/paperclip` [MIT]、`generalaction/emdash` [Apache-2.0]、`All-Hands-AI/OpenHands` [MITコア]）を比較評価した上で、外部DBや重量級ランタイムを追加せず Docker コンテナ内で完結する方式Aを採用する。具体的には `mission-control` のゲートウェイ型コントロールプレーン設計と `vibe-kanban` のマルチリポジトリ・並行Issueカンバン要素を統合しつつ、フルHD（`1920×1080`）常時監視に適した「Apple Liquid Glass質感のミニマル計器盤カンバン（`SCR-008`：3信号計器＋4列カンバン＋最大3行カード）＋必要時1クリック起動のスライドオーバードロワー（`SCR-009`〜`SCR-011`）」UXを採用し、Python 3標準ライブラリ（`http.server` / `threading` / `json`）バックエンドとゼロビルドWeb SPA（`gui/`）で `autonomous_daemon.py`・`daemon_state.json`・`docs/reports/` へネイティブ統合する。またUIフォントにはSIL Open Font License 1.1で商用利用・自己ホスティング可能な日本語フォント `'IBM Plex Sans JP'`（代替 `'Zen Kaku Gothic New'`）および `'IBM Plex Mono'` を採用し、オフライン環境下でもDockerイメージ内ローカルアセットまたはシステムフォールバックで描画できるよう構成する（新規依存パッケージ審査基準に適合） |
| 代替案 | 方式B: 既存OSS本体（`mission-control` や `vibe-kanban`）をForkし別コンテナおよびPostgreSQL/SQLite同期アダプタとして連携する方式（保守二重化とデータモデル乖離が大きいため不採用） |
| 影響 | 外部DB・有償SaaS・商用制限ライセンス（AGPL・SSPL）への依存ゼロで、単一Dockerイメージのままマルチリポジトリ対応GUIを提供できる |

## 3.9 ADR-009 ローカルループバック既定・4層境界監視によるエージェント実行環境脱獄検知方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-014` `REQ-NFR-009` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | GUIサーバーの無防備なネットワーク露出を防ぎつつ、エージェントワーカーが `local`・`local-vm`・`cloud` のどの環境で稼働しているか、および環境外への脱獄・境界逸脱を起こしていないかを監視・遮断する仕組みが必要であった |
| 判断 | 確定済み仕様: ASM-002 / ASM-003 GUIサーバーは `127.0.0.1:8787` へのループバックバインド・Origin/CSRF検証・任意環境変数トークン（`AUTONOMOUS_GUI_TOKEN`）を標準とする。また実行環境監視モジュール（`PRG-AUT-005`）で環境3区分を識別した上で4層境界検査（1. Worktree外パス参照検知、2. Docker隔離整合性検知、3. 危険コマンド・権限昇格パターン検知、4. 事前アカウント検証ゲート違反検知）を実施し、意図的な `local` 検証モード設定時を除き逸脱時は `ESCAPE_DETECTED` として該当ワーカーを即時停止・隔離する |
| 代替案 | コンテナ外ホストOSプローブによる特権監視または無認証 `0.0.0.0` 全開放バインド |
| 影響 | ホスト権限や特権コンテナを要求せずにDockerサンドボックス内の境界逸脱を可視化・自動遮断し、正当な `local` テスト実行時の誤検知隔離も防止できる |

## 3.10 ADR-010 Web App Manifest・OS別ワンクリックランチャーおよびハイブリッドGUI管理デーモン制御方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-015` `REQ-NFR-009` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 24H365D自律開発デーモンおよび監視GUIをCLI操作なしで心理的ハードル低く使い始めるため、ネイティブアプリ化（Electron/Tauri/PyQt）による端末・クラウド拡張性の喪失を避けつつ、デスクトップアイコン1クリック起動とGUIからのデーモン開始・終了制御を実現する必要があった |
| 判断 | 確定済み仕様: ASM-005 / ASM-006 / ASM-007 / ASM-008 既存ゼロビルドWeb SPA資産へWeb App Manifest（`gui/manifest.json`）とSVG/PNG/ICOアイコンを統合し、OS別ワンクリックランチャー（Windows `.lnk`・PowerShell/VBS、macOS `.command`、Linux `.desktop`）でGUIサーバーのヘルスチェック・自動起動・Chrome/Edge `--app` モード起動を行う。また実行基盤はハイブリッド方式（案1）を採用し、デスクトップランチャー既定時はホスト側GUIコントロールプレーンがホスト導入済みCLI（`agy`・`claude`・`gh`・`ollama`）を呼び出しつつDoD検証をDockerコンテナ内へ橋渡しし、Dockerコンテナ単体起動や将来クラウド配置時はコンテナ内プロセス管理とプリフライト診断・シミュレーション試験モード切替を案内する。さらにGUIバックエンドはホワイトリスト検証済みオプションのみを `shell=False` で起動・PID排他ロック管理し、GUIウィンドウ閉鎖後もバックグラウンドで24H365D稼働を継続する |
| 代替案 | Electron/Tauriによるネイティブアプリ化（クラウド・他端末展開の拡張性を放棄するため却下）、またはDockerコンテナ内専用化（ホスト側 `agy` CLI を直接起動できないため不採用） |
| 影響 | 既存のWeb SPA資産・Docker環境・クラウド配置拡張性を100%保持したまま、デスクトップアイコン1クリック起動とGUI完結のデーモン開始・安全終了を提供できる |

## 3.11 ADR-011 複数Worktree環境向け組み込みbridgeネットワーク統一方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-008` `REQ-FNC-013` `REQ-NFR-006` `REQ-CON-001` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 複数のGit Worktreeから `docker compose run --rm app` や `docker compose run --rm -T github-mcp` を繰り返し実行するとWorktreeごとに `<dir>_default` ブリッジネットワークが蓄積し、Docker既定アドレスプール（約29〜31サブネット）枯渇エラー（`all predefined address pools have been fully subnetted`）によりコンテナ起動・DoD検証・MCPツール実行が停止する課題があった |
| 判断 | `docker-compose.yml` の全3サービス（`app`, `github-mcp`, `autonomous-gui`）へ `network_mode: bridge` を明示設定してトップレベル `networks:` を定義しない構成とし、既蓄積の未使用Compose既定ネットワーク回収用に `dev.ps1` / `dev.sh` へ `prune-networks`（`-DryRun` / `--dry-run` 対応、`label=com.docker.compose.network=default` 限定）を追加する |
| 代替案 | トップレベル `name:` 固定のみ（1サブネットを消費し続け他Worktreeの `docker compose down` 干渉が残存するため不採用）、または `networks: default: { name: bridge, external: true }`（Docker Engineのネットワークエイリアス制約エラーにより不適合） |
| 影響 | Worktree数に依存せず新規サブネット消費を0件へ抑止し、Worktree間の `down` 非干渉とstdio MCP出力のネットワーク作成ログ抑止および `autonomous-gui` ポート公開（`127.0.0.1:8787:8787`）維持を同時に達成する |

## 3.12 ADR-012 工程別独立エージェント実行および7種専用「成果報告・作業依頼書」テンプレートによる非汚染引き継ぎ方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-009` `REQ-NFR-008` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | Stage B 全工程（`B1-Req`〜`B6-RTM`）の単一セッション一括完走はクラウドAIクォータ急速消費とコンテキスト肥大化を招き、コンテキスト長制約のあるローカルLLM（例：64K枠の27Bモデル）へ下流工程や独立レビューを安全に委譲できない課題があった |
| 判断 | Stage A（`A-Plan` / PBI独立レビュー）および Stage B（`B1-Req`〜`B6-RTM` / 最終独立レビュー）を工程ごとに独立したエージェントセッションで実行できる仕様とし、各工程間の引き継ぎには `docs/templates/` 配下に新設する7種の専用「成果報告・作業依頼書」テンプレート（`tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md`、最終独立レビュー `REJECT` 時の修正工程差し戻し依頼書を含む）を用い、実行時ハンドオフ文書は `docs/reports/handoff/PBI-xxx/` へ配置して `.gitignore` 対象（リポジトリ非汚染）とする方式を採用する |
| 代替案 | 単一の汎用引き継ぎテンプレートで全工程を賄う案（上流と下流で必要な入力範囲・局所化対象・完了条件が大きく異なりローカルLLMへの指示精度が低下するため不採用）、またはハンドオフ文書を Git コミットして長期保管する案（成果証跡は既に設計書・PBI・テスト成績書・7区分コミット履歴に残るため、二重管理とコンフリクトを招くため不採用） |
| 影響 | クラウドLLMとローカルLLMの適材適所分業および工程別セッション分離を、既存設計図書やGit履歴の清潔さを損なわずに実現できる |

## 3.13 ADR-013 工程分割ハイブリッドリレー・二層Docker隔離・条件付きクラウドエスカレーション方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-FNC-014` `REQ-NFR-008` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 工程別独立実行仕様（ADR-012）と工程別エージェント選択基盤（PBI-055）の統合にあたり、24H365Dオーケストレーターの標準実行方式、Docker未収録の外部CLI（`hermes`/`agy`/`pi`）に対する `require_docker_isolation` 担保方法、および `B5-Test` 自己デバッグ失敗時のクラウドLLMエスカレーション制御を確立する必要があった |
| 判断 | 確定方針（HC-67-01〜03）に基づき、以下を採用する。（1）`stage_execution_mode` の標準既定を `"split"`（`A-Plan` → `review_gate` → `A-Review` → `B1-Req`〜`B6-RTM` → `dod` → `B-Review` の工程分割リレー）とし、設定またはCLIで明示指定された場合のみ退避互換経路 `"legacy_single"` を維持する。（2）オーケストレーター主導で `docs/reports/handoff/{PBI_ID}/` 配下の成果報告・作業依頼書（`01_a_plan_to_b1.md`〜`07_b6_review_report.md`）を展開・構造/Q-09検証して次工程へ引き渡す。（3）`multi_agent_gate.require_human_pbi_approval`（既定 `false`、`true` 時は `A-Review` 後 `PBI_APPROVAL_PENDING` 待機）を導入する。（4）`B4-Impl`/`B5-Test` の `require_docker_isolation: true` に対して「AIワーカー呼出（ホストCLI/HTTP）とビルド・テスト検証コマンド（`docker compose run --rm app` 強制隔離）の二層分離」を採用し、コンテナ委譲証跡と `sandbox_monitor` の整合判定を実装する。（5）`B5-Test` で連続失敗が `escalation_retry_threshold`（既定 `3`）に到達した場合のみ設定済みクラウドLLMエスカレーション先へ自動移行する。Python標準ライブラリのみで実現可能であり新規外部パッケージは導入しない |
| 代替案 | Python既定を `"legacy_single"` に留める案（新規ハイブリッドパイプラインが標準稼働しないため却下）、`.devcontainer/Dockerfile` へ全外部CLIを同梱する案（保守負荷とホスト専用CLI制約のため不採用）、および `B5-Test` 失敗初回からクラウドLLMへ切り替える案（クォータ節約目的を損なうため却下） |
| 影響 | 既存のテストを含めた完全な `split` 標準移行、ホスト外部CLIとDocker隔離検証の両立、およびクラウドクォータ消費の最小化を実現できる |

## 3.14 ADR-014 ローカル完結Stacked Branch連鎖管理・スタック台帳永続化・非昇格隔離ロールバック方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-NFR-005` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 24H365D自律開発デーモンが複数Issueを連続処理する際、`main` から並列に独立ブランチを切ると Living Documentation（PBI連番・`REQ-*`/`MOD-*`/`TEST-*`・RTM・テスト成績書）が確実に衝突し、また開発途中の試行錯誤コミットをGitHubへPushするとパブリックリポジトリ履歴に永続露出するリスクがあった |
| 判断 | 確定方針（HC-60-01〜04, SHOULD-1/3）に基づき以下を採用する。（1）`daemon.branch_strategy` 既定値を `"local_stacked"`（退避互換値 `"current_branch"`）とし、`"local_stacked"` 有効時は `max_concurrent_issues == 1` を必須制約として強制する。（2）デーモン自律実行中のリモート `origin` への `git push` および GitHub PR 作成を全面禁止し、ローカル Git と PR ドラフト生成のみで完結させる。（3）`.git` 管理下では、スタック空時は `main`（`daemon.sync_origin_main` 既定 `true` 時は `git fetch origin main` ＋ fast-forward 同期試行・失敗時ローカル `main` へ安全フォールバック）、スタック存在時は直前正常スタック先端 `stack_head_branch` から規約準拠ブランチをローカル作成する（`.git` 非存在のテストディレクトリでは実 Git 操作を安全スキップし互換維持）。（4）`finalize_pbi_to_done()` 後に `[B6-RTM]docs: ...` でローカルコミットして作業ツリーをクリーン化した上で `head_sha` を確定し、`daemon_state.json` の `local_stack[]`（12フィールド、`status`: 先頭かつ `human_checks` 0件=`ready_to_publish` / 2件目以降=`waiting_parent` / `human_checks` あり=`needs_review` / 競合=`conflict`）へ昇格記録する。（5）Stage A/B 失敗・`ESCALATE`・Step 8-9 異常時は失敗ブランチを調査用へローカル残置隔離（未コミット変更をクリーン化）し、`local_stack[]` 先端へ昇格させず直前正常先端へチェックアウト復帰する。Python 標準ライブラリと既存 `git` CLI のみで実装し新規外部パッケージは導入しない |
| 代替案 | GitHub 上に Stacked PRs を自動 Push する案（試行錯誤コミットのパブリック公開リスクがあるため却下）、および失敗ブランチを `git branch -D` で完全削除する案（翌朝の失敗原因追跡性を保つため不採用） |
| 影響 | 複数Issue連続積上げ時の設計書・RTM衝突と未精査履歴の外部露出をゼロ化し、翌朝のメンテナー確認と安全な公開判断を実現できる |

## 3.15 ADR-015 オーナー専用最下層スタックローカルSquash公開・拡充完了コメント自動投稿・上位自動Restack方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-NFR-005` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | ADR-014 によりローカルへ積み上がった `local_stack[]` を試行錯誤履歴なしに `main` へ順次公開し、実施内容・検証証跡・独立レビュー結果が分かりやすく拡充された完了コメントを Issue へ自動投稿して残余スタックを追従させる必要があった |
| 判断 | 確定方針（HC-61-01〜03, SHOULD-1〜3）に基づき以下を採用する。（1）24H365D自律サイクル中の `git push` 全面遮断を維持したまま、メンテナー起動の公開コマンド/エンジンを分離し、GitHub REST API (`GET /user`) ＋ `verify_github_identity_gate` によるオーナー限定認証（外部コラボレーターはPR経由のみ）と公開前差分/コメント/コミッタメール安全スキャン通過時のみ公開を許可する。（2）`local_stack[]` 先頭（`stack_index == 0`, `base_branch == "main"`, `status == "ready_to_publish"`）のみを公開対象とし、`needs_review` の直接公開は迂回不可で拒否する（過去 `HUMAN-CHECK` 実績は `resolved_human_checks` / `human_check_items[].status="resolved"` へ分離記録し、`resolve-stack-review` または自動判定で `status` を `"ready_to_publish"` へ遷移後のみ公開）。（3）`git merge --squash`（競合時 `reset --hard`＋`conflict` 更新）→ `[Squash]{性質記号}: ...`＋`Closes #xx` 単一コミット → `git push origin main`（失敗時公開前SHAへロールバック・成功後API失敗時は公開済みSHA記録で二重公開防止）→ `tpl_95_issue_completion_comment.md`（6章拡充版・`validate-doc` 全章検査合格済み）自動投稿＆クローズ保証 → `b1` 削除と残存 `b2`, `b3` 順次 `git rebase --onto`（競合時 `git rebase --abort`＋`conflict` 停止）を実行し、途中ブランチ `drop-stack-branch` 再接続も提供する。（4）`.githooks/commit-msg` に `[Squash]` を追加許可する。Python標準ライブラリと既存 `git` CLI のみで実装し新規外部パッケージは導入しない |
| 代替案 | GitHub 上にPRをPushしてから Squash Merge API を呼ぶ案（Push 時点で試行錯誤コミットが外部へ露出するため却下）、および `needs_review` をフラグで素通り公開する案（未解決状態のまま公開される矛盾を防ぐため却下） |
| 影響 | 試行錯誤の外部露出ゼロ・公開順序誤り防止・分かりやすい完了コメント自動投稿・競合時安全原状復帰を両立した公開運用を実現できる |

## 3.16 ADR-016 唯一の変更口設定ファイル更新一本化およびGUI/デーモン間2段階並行数制約方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-FNC-014` `REQ-FNC-015` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | `ADR-014` で `branch_strategy: "local_stacked"`（既定）時の `max_concurrent_issues = 1` 制約がデーモン本体へ導入された一方、GUI 側では `SCR-011` 設定保存（`1..20`）と `SCR-012` 起動入力（`1..10`）の2系統に分離し、かつ `autonomous_daemon.py` のCLI既定値 `1` 上書きや `daemon.*` と `repositories[0].*` の分散による不整合課題が残っていた |
| 判断 | 確定方針（`HC-69-01`〜`06` すべて案A、`SHOULD-1`/`2`・`NITS-1`/`2` 全件対応）に基づき以下を採用する。（1）GUI からの設定変更は `SCR-011` → `PUT /api/v1/config/repositories` → `scripts/autonomous_config.json`（単一設定更新ヘルパー経由で `daemon.*` と `repositories[0].*` を原子的同期）を唯一の変更口へ一本化し、`SCR-012` の重複入力欄を廃止して読み取り専用正本サマリー＋`SCR-011` 誘導導線へ整理する。（2）`POST /api/v1/daemon/start` および `autonomous_daemon.py` CLI 引数（`--max-concurrent-issues`, `--poll-interval`, `--agent-provider`, `--model-name`, `--thinking-level`, `--github-repo`, `--branch-strategy`）は未指定時に `scripts/autonomous_config.json` を正本参照し、API後方互換入力にも共通検証規則を適用する。（3）`branch_strategy` 制約はリポジトリ単位（`local_stacked` 時は全有効リポジトリ各 `1`、別リポジトリ間は各 `1` 並行可）とし、PC物理リソース保護のため全有効リポジトリ合算の `max_concurrent_issues` 上限を全経路で `1〜10` に統一する（`bool`/`float`/境界外/未定義戦略は `[ERR-VAL-006]` 拒否、稼働中保存は `200` 許可＋UI案内）。Python標準ライブラリと既存 Web SPA のみで実現し新規外部パッケージは導入しない |
| 代替案 | `SCR-011` と `SCR-012` の双方に入力フォームを残して個別にパッチ同期し続ける案（変更口分散による再発リスクが高いため却下）、および `max_concurrent_issues` 上限 `10` をリポジトリ個別のみに適用する案（複数リポジトリ同時稼働時にPC物理リソース保護目的を果たせないため却下） |
| 影響 | 唯一の設定ファイルを起点としたGUI・起動制御・デーモン間の完全な設定一貫性と、リポジトリ単位・合算リソース上限の二段階安全統制を実現できる |

## 3.17 ADR-017 ID採番・Q-09衛生・PBI/AC検証のハイブリッドSSOT統合方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-010` `REQ-FNC-013` `REQ-NFR-005` `REQ-NFR-007` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | ID正規表現、Q-09ホスト絶対パス・秘密鍵・ハングル・トークン検出、禁止曖昧語リスト、PBI/AC構文、およびStage B完了レジューム判定が複数スクリプトおよびコミットフックへ個別ハードコードされていたため、工程間の判定矛盾・抜け穴・誤判定が発生していた |
| 判断 | `autonomous_config_ssot.py` と同型の最下層共通モジュール `scripts/validation_rules_ssot.py`（Python標準ライブラリのみ依存・循環インポート構造的排除）を新設し、正本ルール図書（`03_documentation_standard.md` §3.6「禁止語リスト」・`04_id_numbering_rules.md` §4.1「分類コード台帳」）を動的読込（取得不能時は `[RULE-MISSING]` Fail-Closed）するハイブリッドSSOT方式を採用する。ホストパスは共通ルート接頭辞から検出用（`HOST_PATH_PATTERN`）と全体消費マスク用（`HOST_PATH_MASK_RE`）を責務分離導出し、`.githooks/pre-commit` は `python3`→`python`（両不在時は終了コード1でFail-Closed）経由で同モジュールCLIへ委譲する。旧互換定義・経過措置分岐は後方互換より堅牢性・単純さを優先して完全撤廃し、過去完了PBI（`PBI-002`〜`PBI-049`）へも解説章を付与する |
| 代替案 | 各スクリプト内に正規表現コピーを残したままテストで一致監視する案（Issue #78 の根本原因である分散・再乖離リスクを残すため却下）、および `.githooks/pre-commit` に Bash `grep -E` パターンを重複維持する案（Windows/Unix境界差が再発するため却下） |
| 影響 | 全検査工程とコミットフックが単一の正本基準で一貫動作し、今後のルール変更時も1箇所更新で全工程へ反映できる |

## 3.18 ADR-018 マルチアーキテクチャ単一ブラウザSSOT化および旧互換パス廃止方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-NFR-001` `REQ-NFR-006` `REQ-CON-001` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | Puppeteer `24.43.1` は `25.11.0` 未満のため、Linux ARM64 環境で `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=false`（非推奨環境変数名）のまま取得すると x86-64 版 Chrome をダウンロードし実行不能になる。さらに `src/index.ts` と `pptx_converter/convert.js` に x86-64 固定の `.cache/puppeteer/chrome` / `chrome-linux64` 走査が重複しており、検証テスト 3 件（`verify_toc_wrap.js`, `verify_cover_title_overflow.js`, `verify_element_sizing.js`）も `executablePath` 未指定で起動していた |
| 判断 | 後方互換性よりも自律開発ハーネスの堅牢性とシンプルさを優先し、以下を採用する（`HC-100-01` 案B・`HC-100-02` 案1・`HC-100-03` 案1・`HC-100-04` 案2確定）。（1）ブラウザ実行基盤を Debian bookworm 公式のマルチアーキテクチャ `chromium`（`/usr/bin/chromium`）に一本化し、`.devcontainer/Dockerfile`・`docker-compose.yml`・`.devcontainer/devcontainer.json` の 3 ファイルで 5 環境変数（`CHROME_PATH=/usr/bin/chromium`, `CHROME_NO_SANDBOX=1`, `PUPPETEER_SKIP_DOWNLOAD=true`, `PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium`, `PUPPETEER_ARGS=--no-sandbox --disable-setuid-sandbox`）を完全一致させる。（2）非推奨 `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD`・`.cache/puppeteer/chrome` 固定走査・`puppeteer.executablePath()` フォールバックを完全廃止し、ゼロ依存純 ESM の単一 SSOT モジュール `scripts/resolve_browser.js`（＋ `scripts/resolve_browser.d.ts`）を本番 2 箇所およびテスト 3 件で共有する。（3）解決規則は `CHROME_PATH` → `PUPPETEER_EXECUTABLE_PATH`（明示指定無効時は次順位非フォールバック即時 `[ERR-ENV-004]` Fail-Closed）→ 両者未設定時のみ Linux `/usr/bin/chromium` → 未検出時 `[ERR-ENV-004]` とし、`src/index.ts` ではモジュール読込時非クラッシュの遅延評価と `runMarpCliSafe()` 終了コード伝播を徹底する。（4）`@marp-team/marp-cli@3.4.0` の推移的依存 `puppeteer-core@21.4.1` は `npx marp` 実行時に `CHROME_PATH` を参照する別経路であるため、呼び出し時に `CHROME_PATH` を同一解決パスへ揃える。（5）ベースイメージ 2 件（`mcr.microsoft.com/devcontainers/javascript-node:1-22-bookworm`, `ghcr.io/github/github-mcp-server:latest`）が `linux/amd64`・`linux/arm64` 両対応であることを確認済みとし、単一アーキテクチャ固定を禁止する。（6）継続的検出のため `.github/workflows/ci-multiarch.yml`（`ubuntu-latest` + `ubuntu-24.04-arm`）を新設し、手動再検証チェックリストも併設する。（7）`x86_64` 実測環境では Linux ARM64 区分を「動く見込みだが未検証」と明記し、ARM64 実測 8 項目は `PBI-091` へ切り出す |
| 代替案 | 案A（Puppeteer `25.11.0+` へメジャー更新し Chrome for Testing ダウンロードを維持）は、コンテナ内に 2 種類のブラウザを残し、`npm ci` の外部 CDN 取得（数百 MB）とメジャー更新破壊リスクを伴うため却下。非 Linux ホストのみ `puppeteer.executablePath()` を残す案、QEMU エミュレーション常駐案、および Arm64 で Puppeteer テストをスキップする案も堅牢性・シンプルさ・品質ゲート維持に反するため却下 |
| 影響 | ブラウザバイナリ二重管理と外部 CDN 取得障害が根絶され、Marp CLI と Puppeteer が同一バイナリで動作する。`src/index.ts` の旧コンテナキャッシュ固定文字列削除により `tests/verify_mcp_path_traversal.js` の Q-09 除外規定も撤廃できる。`Dockerfile` 個別共有ライブラリの将来 Debian リリース向け棚卸しは `PBI-092` へ切り出す |

## 3.19 ADR-019 案A-Unified単一スーパーバイザ・状態外出し・最小環境ホワイトリスト・age暗号化バックアップ方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-FNC-014` `REQ-NFR-001` `REQ-NFR-005` `REQ-NFR-006` `REQ-NFR-009` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 24H365D自律開発ハーネスを Oracle Cloud Always Free（東京 `ap-tokyo-1`・Ampere A1 2 OCPU / 12 GB・Ubuntu 24.04 aarch64）へ常駐移行するにあたり、環境変数3重分裂、ワーカーへの全環境継承、OS排他ロック欠落、例外時ロック残留（`#54`）、GUI認証 fail-open / SSE `?token=` クエリ露出（`#91`）、GUI直接 `Popen` spawn と遅延自己再起動の二重ライフサイクル、およびバックアップ欠如が重大リスクであった |
| 判断 | 後方互換性よりも堅牢性とシンプルさを優先し、以下を採用する（`HC-101-01`〜`06` 確定）。（1）**案A-Unified:** ローカル Windows 開発（WSL2 Ubuntu + `systemd`）と OCI 本番（Ubuntu 24.04 aarch64 + `systemd`）を同一構成へ統一し、`legacy_single`・`current_branch`・`AUTONOMOUS_HOST_HYBRID_BRIDGE=1`・旧トークン3重フォールバック・Windows専用ロック分岐・GUI直接 `Popen` spawn・遅延自己再起動を廃止する。GUI サーバー（`marp-gui.service`）停止=`0`・再起動=`42`、デーモン（`marp-daemon.service`）再起動=`42` を `systemd` `RestartForceExitStatus=42` で実現し、停止中デーモン起動ボタンは最小権限 `systemctl start marp-daemon`（`shell=False` 固定引数）へ統一する。Windows 開発時は WSL2 から Windows 側 `.exe` CLI を設定 `worker_commands` 経由で呼び出す。（2）**資格情報分離:** ホスト側環境変数を `GITHUB_DAEMON_TOKEN` と `GITHUB_PUBLISH_TOKEN` の 2 種に統一し（クラウド常駐機は `GITHUB_PUBLISH_TOKEN` 非配置）、外部契約上必須の `github-mcp` 境界のみ `GITHUB_PERSONAL_ACCESS_TOKEN=${GITHUB_DAEMON_TOKEN:-}` を写像、`app` は非注入、ワーカー／DoD サブプロセスは最小ホワイトリスト環境変数のみ継承する。（3）**単一ロック・状態外出し・例外解放:** `MARP_HARNESS_STATE_DIR` 明示時のみルート外永続領域を許可し（設定側 `state_file_path` 相対限定検証と分離）、Linux `fcntl.flock` / `flock(1)` が共有する `<state_dir>/harness_state.lock`（タイムアウト `30` 秒、超過時 `[ERR-VAL-007]`）で全状態・PID・生ログ・バックアップ静止点を排他化し、生ログをサイズ上限・3世代ローテーションへ整理、`execute_master_daemon_cycle()` を `try ... finally` 保護する。（4）**GUI fail-closed:** `AUTONOMOUS_GUI_TOKEN` 必須化、`?token=` 廃止（`fetch` ストリーミング＋Bearer SSE）、全経路デコード後 `req_path` 統一、`Host` 暗黙信頼廃止、変更系厳密 `Origin` 照合を強制する。（5）**停止安全・バックアップ・Compose 分界:** ワーカー／DoD は `start_new_session=True` ＋ `SIGTERM` 時 `os.killpg`（猶予 `15` 秒後 `SIGKILL`）、`<state_dir>/daemon.heartbeat.json` 定期更新、バックアップは `age` 公開鍵暗号化（復号秘密鍵オフサーバー）＋SHA-256＋`git bundle`、`docker-compose.yml` の `autonomous-gui` は `profiles: ["local-gui"]` へ分離する。（6）**OCI 方針:** 東京 `ap-tokyo-1`、初期 Free Tier のみ、14 日待機しても A1 作成不可時は compartment quota（A1 2 OCPU / 12 GB、ブロックストレージ 200 GB）先行設定の上で PAYG 無料枠運用とする |
| 代替案 | Windows/Linux 二重実装・GUI 内 spawn 継続・`gpg` 共通鍵自動化・クラウドへの `GITHUB_PUBLISH_TOKEN` 配置・意図的負荷生成による idle 回避はいずれも複雑化・侵害被害拡大・規約適合リスクのため却下 |
| 影響 | 二重管理・権限漏えい・状態競合・例外時ロック残留・停止時孤児プロセスを構造的に排除し、ローカル WSL2 がそのまま OCI の予行演習環境となる。先行 `#104`（`PBI-093`）完了後に Stage B を実装し、arm64 PoC・本番切替は `#102`（`PBI-091`）完了を必須ゲートとする |

## 3.20 ADR-020 Mistral Vibe CLIプロバイダ追加・SSOT導出・prompt-file安全実行方式

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` `REQ-FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 背景 | 2026-12-17にPublic Preview公開された Mistral 5 Flash／Nano を `custom` 上書きではなく正規統制（ホワイトリスト検証・GUI連動・プリフライト・`CHK-03`）下で選択可能にする必要がある。併せて既存ハーネス内に重複ハードコードされた `token_map`・`gui/app.js` 固定8件配列・`--agent-provider` 固定5件ヘルプ、および `issue_title` の二重引用符置換のみによる POSIX `shell=True` 展開リスクを堅牢・シンプルに是正する必要がある |
| 判断 | （1）**9プロバイダ化とSSOT維持（`HC-97-04` 案A確定）:** `mistral-vibe`（`MISTRAL_VIBE_CLI_PATH`、`["vibe", "vibe.exe", "vibe.cmd"]`、`mistral-5-flash`/`mistral-5-nano`/`""`、思考レベル `default`/`low`/`high`/`max` 限定）を `scripts/autonomous_config.json` と `get_default_agent_providers()` に完全一致登録し、既存スキーマへの新規キー追加は行わず `install_guide` と `cli_guidance` を活用して認証・プラン確認注意（`/model`）を提示する。JSON/Python 二重定義自体の単一正本統合は後続 Issue `#105` へ切り出す。（2）**既存ハードコード排除:** `token_map` を `binary_candidates` からの単一導出（クォート対応先頭トークン抽出・既定定義順先勝ち）へ統一し、`gui/app.js` の固定8件配列廃止および `--agent-provider` ヘルプ文字列の動的導出を行う。`SCR-012-C03` は `PBI-063` 以降の読み取り専用サマリーを維持する。（3）**`--prompt-file` 安全実行（`HC-97-03` 案B確定）:** `mistral-vibe` の全AI工程コマンドは公式 `--prompt-file "{prompt_file}"` を用い、UTF-8 一時ファイルを `try ... finally` 削除し、監査ログ `command_raw` では `<prompt_file>` へマスクしてホスト絶対パスおよびプロンプト本文を非露出とする。既存他プロバイダ横断の `shell=False` 化は後続 Issue `#106` へ切り出す。（4）**実機未検証事項の透明化（`HC-97-01`/`HC-97-02` 案A確定）:** 本VMに `vibe` 実機・有料契約が存在しないため、モデルエイリアス（`/model`）、`vibe --help` フラグ順序、`--trust` 非永続/非上書き、管理者 `--auto-approve` 無効化時挙動、`mistralai/mistral-vibe#1993` 再現有無は「未検証・既知の制限」として `README.md` 等へ明記する |
| 代替案 | `custom` プロバイダ上書き運用（統制外となり未対応思考レベル誤指定を防げないため却下）、Mistral API直接HTTPプロバイダ新設（エージェントハーネス再実装で過大範囲のため却下）、本PBI内でのJSON/Python単一ファイル化および全プロバイダ一括 `shell=False` 化（変更範囲・回帰リスク肥大化のため Issue `#105` / `#106` へ分離） |
| 影響 | 既存統制と互換性を壊さず9プロバイダへ拡張され、将来のプロバイダ追加時のハードコード漏れと `mistral-vibe` のシェル展開リスクを構造的に排除できる |
