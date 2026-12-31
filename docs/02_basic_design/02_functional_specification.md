---
id: DOC-BD-002
title: 機能仕様書
doc_type: basic_design
version: 1.32.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - basic-design
  - functional-specification
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」が提供する各機能の振る舞い、業務フロー、および機能単位の状態遷移を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- システム要件: [[01_requirements_specification#1 本書の位置づけ|要件定義書]]
- 外部I/F仕様: [[03_external_interface_specification#1 本書の位置づけ|外部I/F仕様書]]
- 画面レイアウトおよび画面遷移: [[07_screen_specification#1 本書の位置づけ|画面仕様書]]
- モジュール構造: [[01_software_structure_design#1 本書の位置づけ|ソフトウェア構造設計書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編および画面仕様分離 |
| 1.1.0 | 2026-11-07 | PBI-019 | 24H365D自律開発統制・日報週報生成機能（FNC-011）の追加 |
| 1.2.0 | 2026-11-08 | PBI-020 | 中見出しスライド生成および章別目次機能（FNC-012）の追加 |
| 1.3.0 | 2026-11-08 | PBI-021 | 中見出しスライドの表示位置・機密表示配置・リンクHTML化・4:3比率適用の品質是正 |
| 1.4.0 | 2026-11-09 | PBI-022 | 常駐Pythonオーケストレーターによる24H365D自律開発デーモン機能（FNC-013）の追加 |
| 1.5.0 | 2026-11-10 | PBI-023 | FNC-013への汎用CLIエージェントプロバイダ配線および空振り成功防止（フェイルファスト統制）の反映 |
| 1.6.0 | 2026-11-26 | PBI-024 | FNC-008へのAntigravityプラグイン形式およびClaude Code `.mcp.json` 併用Docker MCP起動構成の反映 |
| 1.7.0 | 2026-11-27 | PBI-025 | FNC-009への手動開発モードStage A独立セッション補助レビューおよび人間承認ゲート強制・24H365D工程対比の反映 |
| 1.8.0 | 2026-11-29 | PBI-026 | FNC-007への聴衆疑問駆動型（全体結論起点SCQA展開およびページ間Q&A連鎖）ナラティブ章立て設計手順の反映 |
| 1.9.0 | 2026-11-29 | PBI-027 | 24H365D自律開発運用GUI監視・レポート返答・環境隔離監視機能（FNC-014）の追加（Approved） |
| 1.10.0 | 2026-11-30 | PBI-027 | FNC-014 のフルHD常時監視コックピット＋スライドオーバードロワーUX刷新反映（Approved） |
| 1.11.0 | 2026-11-30 | PBI-027 | FNC-014 のApple/Linear風ミニマル計器盤カンバン（3信号計器＋4列カンバン）UX反映（Approved） |
| 1.12.0 | 2026-12-02 | PBI-028 | 監視GUIデスクトップワンクリック起動およびデーモン起動・終了制御機能（FNC-015）の追加（Approved） |
| 1.13.0 | 2026-12-03 | PBI-029 | FNC-009への7区分コミットタイミング・メッセージ規格およびcommit-msgフック・24H365D整合の振る舞い反映 |
| 1.14.0 | 2026-12-08 | PBI-046 | 24H365D運用監視GUI生データリアルタイム監視・真実性検証機能（FNC-016）の追加（Approved） |
| 1.15.0 | 2026-12-08 | PBI-047 | FNC-008へ全サービス組み込みbridgeネットワーク統一およびdevスクリプトprune-networks整理補助の振る舞いを反映（Approved） |
| 1.16.0 | 2026-12-09 | PBI-050 | FNC-009・FNC-010・FNC-011・FNC-013へ5種文書の管理職向け平易「解説」章、ひな型、自動生成、および3系統検査器の振る舞いを反映（Approved） |
| 1.17.0 | 2026-12-10 | PBI-051 | FNC-009・FNC-011・FNC-013へ独立レビュー4区分判定基準（MUST/HUMAN-CHECK/SHOULD/NITS）、多観点チェックリスト正本テンプレート（`tpl_94_independent_review.md`）、および24H365Dデーモン独立AIレビュー併用と日報計上の振る舞いを反映（Approved） |
| 1.18.0 | 2026-12-13 | PBI-052 | FNC-009・FNC-011・FNC-013・FNC-014へ Stage B 最終独立セッション品質レビュー（7観点・4区分、`[B6-RTM]` 後・`done/` 移動前、Stage B 専用審査ロールの分離、`STAGE_B_REVIEW_*` 状態とGUI識別表示）の振る舞いを反映（Approved） |
| 1.19.0 | 2026-12-14 | PBI-054 | FNC-009へStage A・Stage B工程別独立エージェント実行仕様、7種「成果報告・作業依頼書」テンプレート（`tpl_87`〜`tpl_93`）、および `docs/reports/handoff/PBI-xxx/`（`.gitignore` 対象）引き継ぎプロトコルの振る舞いを反映（Approved） |
| 1.20.0 | 2026-12-14 | PBI-055 | FNC-013・FNC-014へStage A・Stage B工程別エージェント選択（9工程 `stage_agents`）、ローカルLLM（`hermes`/`pi` CLIおよび `llama-server` OpenAI互換HTTP直接接続）実行抽象化、推奨ハイブリッドプリセット、およびGUI設定対応の振る舞いを反映（Approved） |
| 1.21.0 | 2026-12-15 | PBI-058 | FNC-013・FNC-014へ工程分割リレー実行（`split` 標準・`legacy_single` 明示退避）、ハンドオフ自動生成/検証/引継、任意人間PBI承認ゲート、`B5-Test` ローカル自己デバッグ＆条件付きクラウドエスカレーション、二層Docker隔離、および分割工程カンバン写像を反映（Approved） |
| 1.22.0 | 2026-12-16 | PBI-060 | FNC-013へローカル完結Stacked Branch連鎖管理（`branch_strategy` / `sync_origin_main`、`max_concurrent_issues=1` 制約、`local_stack[]` 台帳永続化、完了時 `done/` コミット確定、失敗・`ESCALATE` 時残置隔離ロールバック、push/PR全面遮断）を反映（Approved） |
| 1.23.0 | 2026-12-17 | PBI-061 | FNC-009・FNC-011・FNC-013へ `tpl_95_issue_completion_comment.md` 6章拡充・`validate-doc` 全章プレースホルダ検証・オーナー専用最下層スタックローカルSquash公開・`needs_review` 状態分離遷移・上位自動Restack/Drop再スタック・`[Squash]` フック対応を反映（Approved） |
| 1.24.0 | 2026-12-18 | PBI-062 | FNC-011・FNC-013・FNC-014へ日報ローカルスタック順一覧（`### 3.3`）・`git diff --numstat` 集計・`HUMAN-CHECK` 統合重複排除・非同期スタック指示（`[RESTACK]` / `[DROP: #xx]` / `[RESOLVE: ...]` / `[APPROVE: HC-xxx]`）冪等連携・GUI判定互換維持を追記（Approved） |
| 1.25.0 | 2026-12-19 | PBI-063 | FNC-013・FNC-014・FNC-015へ唯一の変更口設定ファイル（`scripts/autonomous_config.json`）更新一本化、`SCR-012`重複入力廃止、CLI未指定時正本参照、およびリポジトリ単位`branch_strategy`制約＋全有効リポジトリ合算物理上限（`1〜10`）の振る舞いを追記（Approved） |
| 1.26.0 | 2026-12-19 | PBI-064 | FNC-013・FNC-014へローカルスタックGUI API（`EXT-AUT-007`）、`GET /api/v1/overview` `local_stack[]` 統合、非汚染完了コメントプレビュー生成分離、構造化エラー伝播、`SCR-008`「完了・PR」階層グループ表示、および `SCR-009` 下から順マージキュー（4タブ・最下層限定公開＋確認ダイアログ・Layer 2以降ロック・SSE即時反映）を追記（Approved） |
| 1.27.0 | 2026-12-19 | PBI-065 | FNC-013・FNC-014・FNC-015へ `daemon.pid.json` 生存・排他ロック管理のCLI/GUI単一SSOT統一（CLI起動時登録・自己所有確認・終了解放・二重起動 `ERR-VAL-007` 遮断）、`active_sessions[]` の親デーモンPIDとワーカーPID分離、および自動/手動隔離時の親デーモン本体保護（`stop_managed_daemon()`・親PID `SIGTERM` 完全遮断）の振る舞いを追記（Approved） |
| 1.28.0 | 2026-12-19 | PBI-066 | FNC-013・FNC-015へGUI起動API（`POST /api/v1/daemon/start`）からの `agent_provider`/`model_name`/`thinking_level` 上書き廃止による `stage_agents` SSOT保護、実使用プロバイダ集合統合プリフライト判定、`SCR-012` ハイブリッドサマリー表示、および `split` 本番経路での事前解決 `worker_cmd_template` 非上書き・`repo_id` 伝播・`AUTONOMOUS_AGENT_PROVIDER` 整合の振る舞いを追記（Approved） |
| 1.29.0 | 2026-12-20 | PBI-067 | FNC-013・FNC-014へ水曜 `16:00` 付随日報の夕刊枠（`{date}_18:00_daily`）統合・既返答上書き保護・`also_emit_daily_report` 尊重、および `generate_reports.py` への `slot`/未記入マーカー/返答検出SSOT集約と単方向DAG参照の振る舞いを追記（Approved） |
| 1.30.0 | 2026-12-21 | PBI-070 | FNC-013・FNC-014・FNC-015へ `scripts/autonomous_config.json` 責務分離型SSOTスキーマ（`daemon` 重複6キー廃止・Fail-Fast `[ERR-VAL-006]` 拒否・共通解決モジュール `scripts/autonomous_config_ssot.py` 新設）、マルチリポジトリ横断SSE監視/集計、`gui_server.{host,port,allowed_origins}` 統一、8プロバイダ単一導出、および `run-daemon --no-sync-origin-main` パリティを反映（Approved） |
| 1.31.0 | 2026-12-21 | PBI-072 | FNC-013・FNC-014・FNC-016へ環境区分（`env_type`/`env_policy`）3値SSOT統一・`execution_mode`分離・`env_policy`偽装/監視側上書き撤廃（`env_type="unknown"`・`docker_isolation` `ESCAPE_DETECTED`・`by_env_type.unknown`）、および生テレメトリ検証 `CHK-03` の `stage_agents`・全プロバイダCLIテンプレート正本照合化を反映（Approved） |
| 1.32.0 | 2026-12-31 | PBI-095 | FNC-013・FNC-014へ `mistral-vibe`（9件目、`MISTRAL_VIBE_CLI_PATH`、`mistral-5-flash`/`mistral-5-nano`/`""`、`default`/`low`/`high`/`max` 限定）追加、`token_map`/`gui/app.js`固定8件/`--agent-provider`ヘルプのSSOT単一導出、`--prompt-file` 安全実行＋`<prompt_file>` 監査マスク、`SCR-012-C03` 読み取り専用サマリー維持、プリフライト導入/認証確認案内、Preview/`#1993` 注意文書化を反映（Approved） |

# 2 機能仕様

## 2.1 FNC-001 スライドテーマ・スタイリング機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 見出し記法をアンカーとして扱い直後要素をレイアウト配置する |

### 2.1.1 振る舞い

スライド内の見出し（`h1`〜`h5`）はCSSで非表示化され、直後の要素が特定位置へ描画される。画面寸法や配置の詳細は [[07_screen_specification#3.1 SCR-001 表紙スライド|表紙スライド画面仕様]] を参照する。

## 2.2 FNC-002 自律的要素リサイズ機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-002` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 表、コード、Mermaid図、画像のはみ出し防止自動縮小および10段階統一数字クラス群 |

### 2.2.1 振る舞い

表、本文、Mermaid図、画像、コードブロックに対して、共通の10段階数字クラス（`table-1`〜`10` 等）を提供する。1を最大とし、数字が増加するにつれて縮小する。

## 2.3 FNC-003 構造化レイアウト提供機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-003` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 2段組、画像並列、会話タイムライン、ワイドコンテンツのレイアウト提供 |

### 2.3.1 振る舞い

`columns-2` クラス指定時は左右2列均等配置、`images-2`〜`4` 指定時は画像横並びグリッド、`conversation-content` 指定時は吹き出し形式で描画する。

## 2.4 FNC-004 目次自動生成機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-004` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 見出しタイトルを自動収集しページ番号とリンクを生成する |

### 2.4.1 振る舞い

通常スライドのタイトルを収集し、13項目以上の場合は12項目ごとに独立した目次スライドへ分割生成する。

## 2.5 FNC-005 高度PowerPoint変換機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-005` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | レンダリングDOM解析による編集可能PPTXオブジェクト出力 |

### 2.5.1 振る舞い

Puppeteerで中間HTMLを描画し、各要素のDOM矩形と計算済みスタイルを抽出してPptxGenJSオブジェクトを生成する。

## 2.6 FNC-006 MCPスライド操作サービス機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | Stdioプロトコルによるデッキ生成・編集・PDF出力API |

### 2.6.1 振る舞い

MCPツール（`generate_slide_deck`, `get_slide_deck`, `insert_slide`, `update_slide`, `delete_slide`, `update_deck_settings`, `export_to_pdf`）を提供する。インターフェース詳細は [[03_external_interface_specification#2.1 EXT-MCP-001 generate_slide_deck|EXT-MCP-001]] を参照する。

## 2.7 FNC-007 AI協調支援機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-007` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | MBB標準プロンプト、エージェント向け実行スキル、および聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立て構成ガイドライン |

### 2.7.1 振る舞い

各ページ内の1スライド1主張（ワンスライド・ワンメッセージ）を徹底した上で、資料全体の章立てとページ間の論理展開を「書き手が伝えたい作業順・苦労順」ではなく「聴衆の頭の中に自然に生じる疑問と回答の連鎖（Narrative Flow）」として構築する手順・プロンプト・スキル資産を提供する。マクロ視点では、冒頭の導入スライド（エグゼクティブサマリ）で資料全体の結論（Governing Thought）を明示し、それを聞いた聴衆が抱く大局的な疑問の順序（Why: 背景と課題の深刻度 → What: 解決策の全体像と選択肢比較 → How: 実現手段・アーキテクチャ・実行計画 → Impact: 定量効果・リスク対策・次の一手）に沿って章構成（`sectionDivider` 中見出しスライドを含む）およびスライド順序を設計する。ミクロ視点では、連続するページ $N$ の主張（`claim`）と根拠（`bodyContent`）を見た聴衆が次に抱く疑問（Implicit Listener Question）を特定し、次ページ（ページ $N+1$）の `claim` をその疑問に対する直接の回答（Answer）として連鎖させる。また、書き手目線の構成（Bad例）と聴衆疑問駆動のナラティブ構成（Good例）の対比表およびQ&A連鎖型サンプルスライドデッキ定義（`sample_deck_payload.json`）を提供する。

## 2.8 FNC-008 GitHub MCP連携・PAT分離機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-008` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | リポジトリ専用環境変数バインドおよび事前アカウント検証ゲート |

### 2.8.1 振る舞い

Antigravity向けプラグイン（`.agents/plugins/marp-slide-mcp-tools/`）およびClaude Code向け設定（`.mcp.json`）から `docker compose run --rm -T` で `marp-slide-mcp` と `github-mcp-server` を起動する。プラグイン側 `mcp_config.json` には `${env:...}` 記述を置かず親プロセスのホスト環境変数 `GITHUB_PAT_MARP_SLIDE_MCP` を継承させ、外部書き込み操作の直前に `get_me` を実行して認証アカウントが期待値と一致する場合のみ書き込みを許可する。さらに `docker-compose.yml` の全3サービス（`app`, `github-mcp`, `autonomous-gui`）へ `network_mode: bridge` を明示設定してトップレベル `networks:` を非定義とすることで複数Git Worktree併用時のDocker既定アドレスプール枯渇を防止し、`dev.ps1` / `dev.sh` の `prune-networks`（`-DryRun` / `--dry-run` 対応）によりラベル `com.docker.compose.network=default` かつ接続コンテナ0件の未使用ネットワークのみを整理可能とする。

## 2.9 FNC-009 業界標準GitHub運用・エージェント支援機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-009` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 2層分離規約、Issue Forms、PRテンプレート、ブランチ自動是正 |

### 2.9.1 振る舞い

セッション開始時に現在のGitブランチ名を検査し、規約違反を検知した場合は `git branch -m` により自動是正する。手動開発モード（対話セッションでの作業依頼時）では、Stage A（`docs/backlog/todo/PBI-xxx_*.md` 起票）完了後に起票セッションとコンテキストを分離した独立セッション（`invoke_subagent` による独立レビュアーサブエージェント）およびDocker内 `autonomous_dev_loop.py review-gate` による補助レビューを実施し、その結果を添えて人間へレビューを依頼した上で必ずツール実行を停止する。独立セッションが `PASS` を返した場合でも人間から明示的な承認指示を受領するまでStage B（Step 1〜5）へ移行しない。24H365D自律デーモンモードでは手動時と同一の作業工程を辿りつつStage A→B移行のみ独立審査エージェント（`ROLE-ARCH`）が人間の明示的指示なしで判定・進行し、既存のDoD検証（`npm run build`, `unittest`, `verify_rtm.py`）を経てPR（またはPRドラフト）までを自律実施し、最終的な `main` マージは人間が判断する。

生成AI運用時の作業用ブランチへのコミットは、7区分タイミング（`[A-Plan]`、`[B1-Req]`、`[B2-Arch]`、`[B3-Detail]`、`[B4-Impl]`、`[B5-Test]`、`[B6-RTM]`）ごとに1コミットを実行する。コミットメッセージ1行目は `[{タイミング記号}]{性質記号}: {コミット概要日本語}`（性質記号は `feat`, `fix`, `docs`, `refactor`, `test`, `chore` の6種別、`]` 直後に空白を置かない）とし、変更が存在しないタイミングでは `[{タイミング記号}]chore: N/A {変更がない理由の説明}` の形式で `git commit --allow-empty` による空コミットを作成する。Stage A指摘修正時は履歴改変（`--amend`）を行わず追加の `[A-Plan]docs: ...` コミットを作成し、Stage A停止中はWorktreeをデタッチせず `[B6-RTM]` コミット後に `git checkout --detach` を実行する。`.githooks/commit-msg` が1行目件名を機械検証し、`Merge ` / `Revert ` 開始行と `SKIP_COMMIT_MSG_CHECK=1`（外部コントリビューター向け回避手段）を例外通過させ、24H365D自律デーモンワーカープロンプトへも同一規約を適用する。また、5種ドキュメント（PBI・PR本文・Issue完了コメント・日報・週報）には実装作業から離れた技術部門の管理職が承認判断できる平易な「解説」章（PBI・PR・日報・週報は `## 0. 解説`、Issue完了コメントは `## 1. 解説`、配下は `### 背景`・`### 作業内容`・`### 未対応時の影響・実害`・`### 実施による効果`）を必須化し、`tpl_95_issue_completion_comment.md` を含む5種ひな型整備と `autonomous_dev_loop.py validate-doc` による投稿前検査手順を提供する。さらに、独立レビュー指摘を4区分（`MUST`: ブロッカー・格下げ禁止・1件で無条件 `REJECT`、`HUMAN-CHECK`: 4点セット出力・手動人間確認と24H365D日報計上、`SHOULD`: 今回対応または新規PBI/Issue切り出しの二択必須で放置禁止、`NITS`: 任意で対応・起票不要）として厳格定義し、Stage A→B 6観点および Stage B 最終レビュー7観点の根拠表必須（一言通過禁止）チェックリストを `docs/templates/tpl_94_independent_review.md` へ標準化する。さらに Stage B 最終段階では、`[B6-RTM]` コミット後かつ PBI の `done/` 移動前に、実装セッションと分離した独立セッション（Stage B 最終審査ロール。Stage A→B の `ROLE-ARCH` とは別ロール設定）が `tpl_94_independent_review.md` の7観点・4区分で最終品質レビューを実施する。`MUST` 1件以上は完了拒否とし追加コミットで是正して最大2回まで再審査し、`HUMAN-CHECK` は完了報告へ明示、`SHOULD` は今回対応または切り出しを明記し、`PASS` 後に初めて PBI を `done/` へ移動して `detach` する。

さらに Stage A（`A-Plan` / PBI独立レビュー）および Stage B の各工程（`B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM` / 最終独立レビュー）は、単一セッション一括完走ではなく工程ごとに独立したエージェントセッションで分割実行できる仕様とする。工程間の成果受け渡しと作業依頼は `docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md` の7種専用「成果報告・作業依頼書」テンプレート（最終独立レビュー完了報告および `REJECT` 時の修正工程への差し戻し依頼書を含む）を用いて行い、作成された実体文書は `docs/reports/handoff/PBI-xxx/` 配下へ一時配置して `.gitignore` により Git リポジトリ非汚染（コミット対象外）として運用する。各工程担当エージェントは前工程のハンドオフ文書に記載された完了証跡と局所化入力ファイル一覧のみを参照してコンテキスト肥大化を抑えつつ作業し、完了時に次工程向けの成果報告・作業依頼書を出力する。また、`tpl_95_issue_completion_comment.md` は先頭 `## 1. 解説`（4項目）に加えて `## 2. 関連成果物・公開情報`（公開ブランチ・公開コミットSHA含む）・`## 3. 実施内容・変更概要`・`## 4. 検証結果・エビデンスサマリー`・`## 5. Stage B 最終独立レビュー・後続事項`（`SHOULD`切り出し有無含む）・`## 6. セキュリティ・プライバシー確認事項` の6章構成とし、`.githooks/commit-msg` は7区分に加えてリポジトリオーナー専用の `main` 公開用 `[Squash]{性質記号}: {概要}` を許可する（外部コラボレーターは PR 経由マージのみ許可）。

## 2.10 FNC-010 設計図書記述規約・構文検査機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-010` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 図書体系、共通記述構文、ID附番規則、構文検査器 |

### 2.10.1 振る舞い

`verify_doc_syntax.py` が `doc_standard` を持つ図書を自動走査し、規約違反を検出する。併せて `verify_rtm.py` が全5種ひな型、`todo/`・`in_progress/` の全PBI、`PBI-050` 以降の `done/` 全PBI（`PBI-002`〜`PBI-049` は経過措置免除）、および `docs/reports/{daily,weekly}/` 配下の全レポート（存在時は `pr_drafts/` 内ドラフト含む）に対して平易「解説」章・4項目・非空・平易度（`[EXP-TOO-TECHNICAL]`）を検査する。

## 2.11 FNC-011 24H365D自律開発統制・日報週報生成機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-011` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | Issue優先度選定、Stage A→B別エージェント審査、1日3回の日報生成、毎週水曜16:00の週報生成、および非同期フィードバック反映 |

### 2.11.1 振る舞い

未対応Issueを優先度と依存関係に基づき選定し、Stage A起票エージェントが作成したPBIを独立した審査エージェント（`stage-gate-reviewer-agent`）が審査して合格（`PASS`）時のみStage Bへ移行させる。この際、`evaluate_stage_a_to_b_gate` および `validate-doc` サブコマンドはPBIを含む5種ドキュメントの「解説」章・4項目・非空・平易度（`[EXP-TOO-TECHNICAL]`）を機械検査し、`issue-comment` の実文書検査（`is_template=False`）では `## 2.` 以降に残存する未置換 `{{...}}` プレースホルダも併せて検出する（既存 `daily-report` の `【未記入】` 互換は維持）。加えて `parse_independent_review_output` が独立AIレビュアー出力のJSON構造（6観点 `1..6`・具体根拠・`MUST`/`HUMAN-CHECK`/`SHOULD`/`NITS`）を検証し、定型句のみの一言通過・観点不足・構文破損を `ERR-VAL-008` としてフェイルクローズで `REJECT` する。毎日3回（`07:30`, `11:50`, `18:00`）にメンテナー向け日報を `tpl_96_daily_report.md` から生成し、毎週水曜 `16:00` にはプロジェクトとりまとめ向け週報を `tpl_97_weekly_report.md` から併せて生成し、いずれも `## 0. 解説` 4項目を平易文で埋め込むとともに、保留中の `HUMAN-CHECK` 項目（`HC-{issue}-{seq}`）が存在する場合は日報セクション2の6列表へ状態 `"要判断（承認待ち）"` で自動計上する。インターフェース詳細は [[03_external_interface_specification#2.11 EXT-CLI-003 autonomous_dev_loop|EXT-CLI-003]] および [[03_external_interface_specification#2.12 EXT-CLI-004 generate_reports|EXT-CLI-004]] を参照する。Stage B 最終レビュー出力は同一の `parse_independent_review_output` へ `review_phase="stage_b_final"` を指定して検証し（観点 `1..7` 必須）、`HUMAN-CHECK` は Stage A と同じ登録処理で `human_check_items` へ計上して日報セクション2へ自動出力する。さらに日報 `tpl_96_daily_report.md` には `## 3.` 配下へ `### 3.3 ローカル公開待機スタック一覧`（`## 5.` 章番号と空スタック時 `acknowledged` 判定を破壊しないよう見出し・空行からGUI検知語を除外）を備え、`local_stack[]` の層順（`Layer 1`〜）・Issue番号・PBI ID・`base ← head`・`git diff --numstat` 差分規模（非Git・参照不能時は `取得不可`）・DoD結果（既定 `PASS`）・Stage B独立レビュー要約（欠損時 `未実施` / `-`）・4値公開可否ラベルを出力するとともに、セクション2では `human_check_items[]` と `local_stack[].human_checks[]` を `id` 基準で統合重複排除（`approved_ids` 除外）した上でQ-09サニタイズと表保護（`|`→`/`）を適用して出力する。

## 2.12 FNC-012 中見出し（セクションディバイダー）スライド生成および章別目次機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-012` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 複数ページを章として区切る4種類の中見出し（セクションディバイダー）スライド生成、ページ内アンカーリンク遷移、専用CSSスタイル、および章タイトルのみを抽出する章別目次モードの提供 |

### 2.12.1 振る舞い

スライドデッキ生成・更新時に中見出しスライド（`SectionDividerSlide`）を受け入れ、4つのパターン（`title-only`, `title-and-pages`, `all-chapters`, `all-chapters-and-pages`）に応じて左寄せ垂直中央配置の構造化HTMLと専用クラス `section-divider` を出力する。通常スライド左上のヘッダータイトル（h1コンテンツ）は中見出しスライドでは非表示化され、章題名がスライド中央の適正位置に大見出し（32pt以上太字・テーマカラー装飾バー）として表示される。ページタイトル一覧には生MarkdownではなくクリッカブルなHTMLアンカーリンク（`<a href="#スライド番号">`）をセマンティックに出力し、他章タイトルは `.dim` クラスで薄色表示する。フッター（コピーライト・機密指定区分）は通常スライドと同一の最下部フッター帯（`bottom: 12px`, `bottom: 8px`）の絶対位置を維持する。また `marp.config.js` において `toc-chapters-only` クラスを持つ目次スライドを検知した場合、中見出しスライドの章タイトルとページ番号のみを抽出して目次を自動生成する。さらに 4:3（960x720）および 16:9（1280x720）の両画面比率においてピクセルパーフェクトなレイアウト描画を担保する。インターフェース詳細は [[03_external_interface_specification#2.1 EXT-MCP-001 generate_slide_deck|EXT-MCP-001]] を参照する。

## 2.13 FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-013` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 常駐デーモンループによる定時レポート自動生成、メンテナー指示定期スキャン、工程別ステートレスAIワーカー起動、独立ゲート審査強制、DoD自動検証、PR生成、および次Issueへの連続自律遷移 |

### 2.13.1 振る舞い

常駐Pythonデーモン（`scripts/autonomous_daemon.py` および `scripts/autonomous_dev_loop.py run-daemon`）がメインループを継続実行する。各サイクルにおいてJST現在時刻を監視し、日報スケジュール（`07:30`, `11:50`, `18:00`）および週報スケジュール（水曜 `16:00`）の到来時に未発行であればAIを介さず直接レポートを生成して発行済みスロットを記録する。次に `docs/reports/daily/` 配下の日報ファイルからメンテナー指示タグをスキャンして状態管理データへ反映する。`--issues-json` が未指定（デフォルト）の場合は GitHub REST API から対象リポジトリ（`N-Y-Public/marp-slide-mcp`）の Open Issue 一覧を自動取得し、1度に並行して取り組むIssue数の上限（デフォルト `max_concurrent_issues = 1`）に従って未着手Issueから最優先タスクを1件選定する。選定されたIssueに対して、`scripts/autonomous_config.json` の `agent_providers`（`antigravity`, `hermes`, `pi`, `llama-server`, `claude-code`, `github-copilot`, `local-llm`, `custom` 等）または `worker_commands` からCLIエージェント実行パス／HTTPエンドポイントおよび実行テンプレートを解決し、さらにリポジトリ設定 `stage_agents`（9工程：`A-Plan`, `A-Review`, `B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `B-Review`）に基づく工程別解決関数（未設定時はリポジトリ既定値へ自動フォールバック、`stage_a`→`A-Plan`・`review_ai`→`A-Review`・`stage_b_review`→`B-Review` 対応、汎用 `stage_b` は既定値参照）によりプロバイダ・モデル・思考レベル・`execution_options`（`context_window_tokens`, `require_docker_isolation`, `endpoint_url`, `escalation_*`）を確定して起動する。`execution_mode: "http"` プロバイダ（`llama-server` 等）ではOpenAI互換 `/v1/chat/completions` エンドポイントへ直接HTTP送信して応答を取得する。Stage A（PBI起票）、Stage A→B独立ゲート審査（静的 `review-gate` 通過かつ `multi_agent_gate.enable_ai_stage_a_review=true` 時は `ROLE-PM` と分離された `ROLE-ARCH` による `review_ai` 独立AIレビューを実行し、`MUST`・`ERR-VAL-008` 時は `review_feedback` 引継で `max_stage_a_retry` 内再起票、`HUMAN-CHECK` 時は `ESCALATE` 遷移と `human_check_items` 保存を実施）、Stage B（設計・実装・テスト）をそれぞれ独立したステートレスAIワーカープロセスとして起動・破棄する。本番モードにおいてCLIバイナリが未導入（終了コード `127`）またはワーカーが非ゼロ終了した場合、空の成功（`returncode: 0`）へ暗黙フォールバックせず導入案内メッセージとともに対象Issueを `escalated_issues` に隔離する。Stage B完了後に設定済みの `dod_commands`（ビルド・自動テスト・`verify_rtm.py`）および事前アカウント検証ゲートを実行し、合格時は `.github/pull_request_template.md` 準拠のPRドラフトおよび `tpl_95_issue_completion_comment.md` 準拠のIssue完了コメントドラフト（いずれも `## 0. 解説` / `## 1. 解説` 4項目付き）を生成して当該Issueを完了記録し、停止せず次の未対応Issueへ自動遷移する。また `agent_providers` の全組み込みプロバイダ `stage_a` 指示へ `## 0. 解説` 記載要件を反映する。インターフェース詳細は [[03_external_interface_specification#2.13 EXT-CLI-005 autonomous_daemon|EXT-CLI-005]] を参照する。Step 7（DoD検証）合格後・Step 8（事前アカウント検証ゲート）前に Stage B 最終独立レビュー（`stage_b_review`、審査ロール `stage_b_reviewer_role`）を直列実行する。`MUST` または `ERR-VAL-008` の場合は `review_feedback` を引き継いで `stage_b` 再実行・`ERR-VAL-005` 再検査・DoD 再実行・再審査を `max_stage_b_review_retry` 回（既定2）まで行い、超過時は `STAGE_B_REVIEW_REJECTED_SKIPPED`、`HUMAN-CHECK` 時は `STAGE_B_REVIEW_ESCALATED`、CLI 未導入時は `CLI_AGENT_MISSING_SKIPPED` として保留隔離する。Stage B ワーカー完了時点の PBI は `in_progress/`（`status: testing`）に置き、審査 `PASS`（または無効化時）の後にデーモンが `done/`（`status: done`）へ移動して `ISSUE_COMPLETED` とする。

さらに工程分割ハイブリッド実行仕様（`stage_execution_mode` 既定 `"split"`、設定・CLIでの明示指定時のみ退避互換 `"legacy_single"`）において、デーモンは Stage A（`A-Plan` → `review_gate` → `A-Review`）完了後、`multi_agent_gate.require_human_pbi_approval` が `true` の場合は `[APPROVE: PBI-xxx]` が承認済みに登録されるまで `PBI_APPROVAL_PENDING` として保留待機する（既定 `false` では自動移行）。Stage B 開始後は単一 `stage_b` ではなく `B1-Req` → `B2-Arch` → `B3-Detail` → `B4-Impl` → `B5-Test` → `B6-RTM` の6工程をそれぞれ `resolve_stage_agent_config` に基づく独立ステートレスセッションとして順次リレー実行し、各工程境界でオーケストレーターが `docs/reports/handoff/{PBI_ID}/` 配下に `01_a_plan_to_b1.md`〜`07_b6_review_report.md` を生成して必須構造・未置換プレースホルダ0件・Q-09検証を行った上で次工程ワーカーへ入力コンテキスト（`AUTONOMOUS_HANDOFF_PATH`, `AUTONOMOUS_STAGE_KEY`, `AUTONOMOUS_CONTEXT_WINDOW_TOKENS` 等）として引き渡す。`B4-Impl` / `B5-Test` 等で `require_docker_isolation: true` の工程では検証コマンド（ビルド・テスト・RTM検査）を `docker compose run --rm app` 経由で隔離実行して監査記録を残し、`B5-Test` 内のテスト失敗時はローカルLLMで最大 `escalation_retry_threshold` 回（既定 `3`、`1`〜`10`）まで失敗ログ引継の自己デバッグ反復を行い、連続失敗が閾値に達した時点でのみ `escalation_agent_provider` 等で指定されたクラウドLLMへエスカレーションして記録する。`B6-RTM` 後の事前CI自動検査（`dod`）および `B-Review`（`stage_b_review`）で `REJECT`（`MUST` ≥1件）が発生した場合は `07_b6_review_report.md` を出力し、指定された差し戻し先工程（`B4-Impl` / `B5-Test` / `B6-RTM` 等）から再リレーする。

さらにローカル完結 Stacked Branch 連鎖管理仕様（`daemon.branch_strategy` 既定 `"local_stacked"`、退避互換 `"current_branch"`、未定義値は `[ERR-VAL-006]` 拒否）において、`local_stacked` 有効時は `max_concurrent_issues == 1` を必須制約として強制する（超過時は `[ERR-VAL-006]`）。`.git` 管理リポジトリでは、新規Issue選定後に `local_stack[]` が空なら `main`（`daemon.sync_origin_main` 既定 `true` 時は `git fetch origin main` ＋ fast-forward のみ試行・失敗時ローカル `main` へフォールバック）から、`local_stack[]` が非空なら直前正常完了先端 `stack_head_branch` から規約準拠ブランチ（`{type}/antigravity-2.0/issue-{num}/{slug}`）をローカル作成・チェックアウトする（`.git` 不在の一時ディレクトリでは実 Git 操作を安全スキップ）。各工程で7区分コミットを積み、Stage B 最終レビュー `PASS`・事前アカウント検証通過・`finalize_pbi_to_done()` 実行後に `[B6-RTM]docs: ...` でローカルコミットして作業ツリーをクリーン化し、`head_sha` を確定して `daemon_state.json` の `local_stack[]`（12フィールド：`stack_index`, `issue_number`, `pbi_id`, `head_branch`, `base_branch`, `base_sha`, `head_sha`, `status` [`ready_to_publish` / `waiting_parent` / `needs_review` / `conflict`], `stage_b_review_summary`, `human_checks`, `pr_draft_path`, `created_at_jst`＋過去実績 `resolved_human_checks`）および `stack_head_branch` へ昇格記録する（台帳登録時は `status == "pending"` かつ未承認の `human_check_items` のみを未解消 `human_checks` とし、既承認・解消済みは `resolved_human_checks` へ分離する）。Stage A/B 失敗・`ESCALATE`・`PBI_APPROVAL_PENDING`・Step 8 `IDENTITY_GATE_ABORTED`・Step 9 `finalize_pbi_to_done` 例外等で完了しなかった場合は失敗ブランチをローカル残置隔離（未コミット変更クリーン化）して直前正常スタック先端へチェックアウト復帰し、`local_stack[]` 先端へ昇格させない。デーモン稼働中のリモート `origin` への `git push` および GitHub PR 自動作成は一切実行しない。

一方で、メンテナー（リポジトリオーナー限定、外部コラボレーターはPR経由のみ）が明示起動する公開・Restack フェーズ（`publish-stack` / `restack-stack` / `drop-stack-branch` / `resolve-stack-review`）では、先頭（`stack_index == 0`, `base_branch == "main"`, `status == "ready_to_publish"`）のみを公開対象として `needs_review`・`waiting_parent`・`conflict`・空スタックを迂回フラグなしで拒否する（`needs_review` は `resolve-stack-review` により未解消 `human_checks` を `resolved_human_checks` 履歴へ分離し `status` を `"ready_to_publish"` または `"waiting_parent"` へ正式遷移後のみ公開許可）。公開前はオーナーアカウント検証（`GET /user`＋`verify_github_identity_gate`）・トークン存在確認・`noreply` メール確認・ブランチ差分と完了コメントの PII/絶対パス/秘密情報スキャンを必須通過させ、ローカル `main` 同期（非FF時は停止）後に `git merge --squash`（競合時 `reset --hard`＋`conflict` 更新）→ `[Squash]{性質記号}: ...`＋`Closes #xx` コミット → `git push origin main`（失敗時公開前SHAロールバック・成功後API失敗時は公開済みSHA記録で二重公開防止）→ `validate-doc` 合格済み6章完了コメント自動投稿＆クローズ保証 → `b1` ローカルブランチ削除・台帳除去 → 残存上位ブランチの `git rebase --onto` 自動連鎖追従（競合時 `git rebase --abort`＋`conflict` 停止）を実行する。途中ブランチの `drop-stack-branch` も既定隔離退避（`--delete-branch` 時のみ削除）の上で後続を安全に再スタックし、末尾削除時は `stack_head_branch` を再計算する。加えて、日報コメント欄からの非同期ディレクティブ（`[RESTACK]` / `[RESTACK: #xx]`・`[DROP: #xx]`・`[RESOLVE: <ID>]`・`[APPROVE: HC-xxx]`）を `apply_maintainer_feedback` で例示・プレースホルダ除外しつつ抽出し、`execute_master_daemon_cycle` の日報スキャン直後にレポート単位＋指示指紋粒度の `processed_stack_directives` により1回限り冪等実行する（`[DROP: #xx]` は安全既定 `delete_branch=False` で隔離退避＋後続再スタック、`[APPROVE: HC-xxx]`/`[RESOLVE: ...]` は `hc_id` 個別指定解消で残存0件時のみ `needs_review` 解除、不在・競合時は安全フォールバック停止）。さらに CLI 起動（`main()` および `run_master_orchestrator_daemon()`）において `--max-concurrent-issues`, `--poll-interval`, `--agent-provider`, `--model-name`, `--thinking-level`, `--github-repo`, `--branch-strategy` が未指定の場合は `default=1` 等の暗黙値で設定ファイルを上書きせず、`scripts/autonomous_config.json` の `daemon.*` 値を正本参照した上で `branch_strategy` と `max_concurrent_issues`（`1〜10`）を検証する。また `split` モード本経路（`worker_commands=None` かつ CLI 上書き省略時）では `execute_master_daemon_cycle()` が `daemon.active_agent_provider` 由来の事前解決 `worker_cmd_template` を各工程ワーカーへ明示渡しせず、各工程で `resolve_stage_agent_config()`（対象 `repo_id` 伝播付き）により解決された工程別 CLI コマンドテンプレートまたは `execution_mode: "http"` 直接送信を適用し（`legacy_single` 汎用 `stage_b` 本体は既存互換どおり `repositories[0]` 既定フォールバックを維持、テンプレート欠落・CLI未導入時は `[ERR-ENV-004]` `returncode=127` で安全隔離）、さらに `_resolve_cycle_stage_context()` でも `AUTONOMOUS_AGENT_PROVIDER` 環境変数をワーカー実行側と同一優先順で参照してテレメトリ整合を保つ。あわせて、CLI直接起動および `autonomous_dev_loop.py run-daemon` 起動時は共通SSOT経由で `daemon.pid.json` を検証・取得し（別生存PID存在時は `[ERR-VAL-007]` で既存ロックを破壊せず終了コード `2` で拒否、GUI先行登録の自己PID一致時は `managed_by_gui: true` 保持で続行、終了時は自己所有確認付き解放）、`active_sessions[]` には `daemon_pid`・`worker_pid`・`pid_kind`（`"worker_subprocess"` / `"daemon_in_process"`）を記録して外部ワーカーサブプロセス実行中は実子プロセスPIDを即時保存する。また、GUI 等からのプレビュー参照時に作業ツリーへ一時ファイル（`docs/reports/pr_drafts/`）を書き出さない純粋文字列による `tpl_95_issue_completion_comment.md` 準拠6章完了コメントプレビュー生成機能を提供し、GUI 経由の公開呼び出しに対しても `verify_github_identity_gate` と公開前安全スキャンを迂回不可で適用する。

加えて、定期レポート発行処理（`check_and_emit_scheduled_reports()`）では既存3スロット体系（`morning/AM`, `midday/MD`, `evening/PM`）を維持し、水曜 `16:00` JST の週報付随日報を `resolve_daily_slot()` が返す夕刊枠（`evening` / `18:00`）の前倒し発行として単一正規キー（`{date}_18:00_daily`）へ統合管理する。`16:00` 発行時は `{date}_16:00_weekly` と `{date}_18:00_daily` の双方を `emitted_reports` へ記録し、`18:00` 到達時・`18:05` 初回起動時・過去状態移行時（`{date}_16:00_weekly` のみ記録・既返答 `evening.md` 存在）のいずれにおいても `is_relative_to(daily_dir)` 境界検証と `report_has_reply()` により既発行・既返答の夕刊ファイルを上書き保護する。また `weekly_report.also_emit_daily_report` 設定を尊重し、`false` 設定時は水曜 `16:00` に週報のみ・`18:00` に通常夕刊を1回のみ発行する。

さらに設定単一正本化（`PBI-070`）により、`scripts/autonomous_config.json` は `daemon`（グローバルポリシー・カタログ8キーのみ）・`repositories[]`（リポジトリ固有10キーの唯一の正本）・`gui_server`（GUIサーバー設定7キーの唯一の正本）に責務分離し、後方互換の重複6キー（`daemon.{github_repo,max_concurrent_issues,active_agent_provider,active_model_name,active_thinking_level,state_file_path}` および `daemon.stage_agents`）を完全廃止する。循環インポートを排した最下層モジュール `scripts/autonomous_config_ssot.py`（標準ライブラリのみ依存）がスキーマ検証（廃止キー混入・空 `repositories[]`・不正 `host`/`port`/`poll_interval_seconds` 時の `[ERR-VAL-006]` Fail-Fast 拒否）・対象リポジトリ解決・`state_file_path` 重複排除解決・`gui_server` バインド/オリジン解決を一元提供し、デーモン・4スタックCLI・プロセス管理・レポート・テレメトリ・PIDロック・GUIサーバーのすべてが同一窓口を参照する。プロバイダ集合フォールバックも `get_default_agent_providers()` の8種から単一導出する。

加えて環境区分SSOT統一（`PBI-072`）により、`scripts/autonomous_config_ssot.py` が正規3値 `VALID_ENV_TYPES = ("local", "local-vm", "cloud")`・`validate_env_type()`・`WORKFLOW_STAGE_TO_WORKER_STAGE`（および逆引き `WORKER_STAGE_TO_WORKFLOW_STAGE`）・`build_provider_cli_spec()`・`extract_worker_cli_model_and_thinking()`・`resolve_expected_stage_agent()` を一元提供する。`_resolve_cycle_stage_context()` は独自値 `"local-http"` / `"docker-container"` を廃止して `env_type`（実行場所: 正規3値）と `execution_mode`（呼出方式: `"cli"` / `"http"`）を分離返却し、`classify_execution_environment()` は `env_override` 非 `None` の非正規値を無言再プローブせず `[ERR-VAL-006]` で拒否する。`execute_stateless_worker_stage()` は `raw_command_audit.jsonl` へ `stage_key` と `agent_provider`（`resolved_provider_for_cli`）をマスク済み記録する。

## 2.14 FNC-014 24H365D自律開発運用GUI監視・レポート返答・環境隔離監視機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 24H365D自律開発デーモンの稼働状況、GitHub Issue・PR、工程・エージェント・モデル・所要時間、日報・週報閲覧およびコメント返答、実行環境3区分と4層脱獄・境界逸脱監視、ならびにマルチリポジトリ・並行設定を一元管理するWeb GUIコントロールプレーン機能 |

### 2.14.1 振る舞い

ローカルループバック（既定 `127.0.0.1:8787`）で起動するGUIサーバー（[[03_external_interface_specification#2.14 EXT-CLI-006 autonomous_gui_server|EXT-CLI-006]]）がWeb SPA画面（[[07_screen_specification#3.8 SCR-008 フルHD常時監視コックピット（計器盤カンバン）|SCR-008]]〜[[07_screen_specification#3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー|SCR-011]]）とREST・SSE API（[[03_external_interface_specification#2.15 EXT-AUT-001 get_ops_overview_api|EXT-AUT-001]]〜[[03_external_interface_specification#2.18 EXT-AUT-004 realtime_events_and_config_api|EXT-AUT-004]]）を提供する。フルHD（`1920×1080`）常時表示画面（`SCR-008`）では左サイドバーと端末ログ表示を排したApple・Linear風のミニマル計器盤カンバン構成を採用し、ミニマルヘッダー（4要素のみ）、上段の3信号計器カード（①要対応・日報主役計器、②稼働パイプライン進捗計器、③実行環境・隔離安全ランプ計器）、および下段の4列ミニマルカンバン（最大3行カード＋進捗バー）を1画面で静穏に表示する。メンテナーは確認事項や異常が発生した時のみ1クリックでスライドオーバードロワー（`SCR-009`〜`SCR-011`）を開き、操作完了後または `Esc` キーで即座に計器盤カンバンへ復帰する。レポート返答ドロワーでは `docs/reports/daily/` および `docs/reports/weekly/` のMarkdown本文を表示し、自由記述コメントおよび指示タグ（`[APPROVE: ...]`, `[REJECT: ...]`, `[PRIORITY: #xx]`, `[RESTACK]`, `[DROP: #xx]`, `[RESOLVE: ...]`）を対象Markdownファイルの `## 5. メンテナーコメント記入欄`（週報は `## 6.`）へ追記保存し、指示タグが含まれる場合は `apply_maintainer_feedback` 経由で `daemon_state.json` へ即時反映する（確定済み仕様: ASM-004）。また空スタック・未決 `HUMAN-CHECK` 0件の日報は引き続き `reply_status == "acknowledged"`（`escalation_count == 0`）と判定する。環境監視機能は実行環境を `local`・`local-vm`・`cloud` に分類し、4層境界検査（Worktree外パス操作、Docker隔離整合性、危険コマンド、アカウント検証違反）を実行して、境界逸脱を検知したワーカーを `ESCAPE_DETECTED` 状態として隔離し、計器ランプおよび詳細ドロワーへ即時警告表示する。自動隔離および手動隔離（`POST /api/v1/environments/{session_id}/quarantine`）においては `daemon.pid.json`・`daemon_pid`・自己PIDを保護対象親PID集合として参照し、`stop_managed_daemon()` の呼び出しおよび親デーモン本体への `SIGTERM` 送出を完全に禁止した上で、独立した `worker_subprocess` セッションのみを停止し、`daemon_in_process` や親デーモンPIDに一致するセッションは状態隔離のみ実行する。GUIの工程表示は `stage_b_review` を独立工程として識別し、`STAGE_B_REVIEW_ESCALATED` を要判断、`STAGE_B_REVIEW_REJECTED_SKIPPED` を隔離として表示する。また、設定ドロワー（`SCR-011`）では `agent_providers_catalog` に基づき動的生成されたプロバイダ一覧（`hermes`, `pi`, `llama-server` 等含む）からリポジトリ単位設定および9工程別 `stage_agents`（プロバイダ・モデル・思考レベル・実行オプション・エスカレーション先）を編集・推奨ハイブリッドプリセット（`HC-55-02` 案A：`A-Plan=medium`, `B2-Arch=high`）ワンクリック適用・検証保存できる。さらに、工程分割リレーの各工程（`B1-Req`〜`B3-Detail` → `design_review`、`B4-Impl`〜`B6-RTM` → `implement_verify`、`PBI_APPROVAL_PENDING` → `design_review`）をカンバン列へ写像して各工程実使用のプロバイダ/モデル/思考レベルを識別表示し、二層Docker隔離ポリシー下でDocker委譲検証を実行する正規ハイブリッドワーカーに対して `sandbox_monitor` が `ERR-ENV-005` 誤隔離を起こさないよう整合判定を行う。また設定変更は `SCR-011` → `PUT /api/v1/config/repositories` を唯一の変更窓口として単一更新ヘルパーで `scripts/autonomous_config.json`（`daemon.*` と `repositories[0].*` 同期）を原子的更新し、`branch_strategy`（`"local_stacked"` / `"current_branch"`）の編集・配信（`GET /api/v1/config`）および `local_stacked` 時の全有効リポジトリ各 `1` 制約と全有効リポジトリ合算物理上限（`1〜10`）をバックエンドと UI で連動検証する（違反・`bool`/`float`/境界外・未定義戦略は `400 ERR-VAL-006` でファイル非破壊拒否、想定外例外は `500 ERR-SYS-999`、デーモン稼働中保存は `200` 許可＋`#cfg-save-feedback` 反映タイミング案内）。加えて、ローカルスタック可視化・Diff確認・下から順Squash反映機能（[[03_external_interface_specification#2.22 EXT-AUT-007 local_stack_gui_api|EXT-AUT-007]]）として、`GET /api/v1/overview` へ `local_stack[]`（層順・親子関係・差分規模・Stage B独立レビュー4区分・`HUMAN-CHECK`・`publishable`）を統合し、`GET /api/v1/stack/{issue_number}/diff` により最大200ファイル/200KB/2,000行上限・Q-09マスク済みローカル差分・非汚染完了コメントプレビューを返却する（非Git時は `diff_available: false` の200フォールバック、未登録Issueは404 `ERR-NOT-002`）。`SCR-008`「完了・PR」列最上部に専用「ローカル承認待ちスタック」階層グループを表示し、クリックで開く `SCR-009` 日報ドロワー内に「下から順マージキュー（4タブ: Diff / Stage B 4区分 / HUMAN-CHECK / 完了コメントプレビュー）」を設ける。`Layer 1`（`publishable: true`）のみ確認ダイアログ付きで `POST /api/v1/stack/publish-bottom` を実行可能とし（`Layer 2` 以降は「Layer 1 反映待ち（ロック中）」としてUI・API双方で拒否）、`POST /api/v1/stack/{issue_number}/resolve-review`、`POST /api/v1/stack/{issue_number}/drop`（既定 `delete_branch: false` 隔離退避＋明示チェック時のみ削除）、`POST /api/v1/stack/restack`、並行操作排他ロック（`409 ERR-VAL-007`）、`[ERR-ENV-005]`/`[ERR-VAL-005]` エラー伝播、および SSE リアルタイム更新を提供する。

また、レポート識別・未記入マーカー・返答検出規約は循環インポートを生まない最下層 `scripts/generate_reports.py` を単一正本（SSOT）とし、`autonomous_daemon.py` および `autonomous_gui_server.py` は単方向（DAG）でこれを参照する。`_parse_report_file()` は Frontmatter の `slot` キー（`morning`/`midday`/`evening`）を正本として優先参照し（`slot_code` および `report_id` 末尾コードは後方互換フォールバック）、`append_report_reply_and_sync_state()` はコメント記入欄セクション内（見出し以降・後続 `## ` 直前）に限定して種別別正規未記入マーカーを `GUI経由で記録済み`＋返答行へ置換する（他種別フォールバック時は元ラベル保持）。返答検出はコードフェンス・HTMLコメント・Markdown引用ガイド行を除外したセクション内限定判定により、未返答日報・週報の誤判定および返答本文中の `"【未記入】"` 語句による誤判定を防止する。

あわせてマルチリポジトリ横断一貫化（`PBI-070`）により、`PUT /api/v1/config/repositories` の `daemon.*` 片方向同期処理を削除して設定JSONおよび `GET`/`PUT` APIレスポンスの双方から重複6キーを完全除去する。保存後の `daemon_running`/`restart_required` 判定と `_get_state_file_signature()`（SSE更新検知）は全有効 `repositories[]` の重複排除済み `state_file_path` 集合を対象とし、`build_dashboard_snapshot()`（`ALL` 指定時）も全有効リポジトリの状態から `pending_human_checks`・`live_pending_decisions`・`pending_reports_inbox`・`recent_sandbox_events`・`local_stack`・`stack_head_branch`・`published_stack_history_count` を一貫集計する。GUIバインド設定（`host`, `port`, `allowed_origins`）は CLI 未指定時に必ず `gui_server.*` 正本値を参照し、`allowed_origins` 未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出する。

さらに環境区分偽装防止・Fail-Closed監視（`PBI-072`）により、`load_gui_config()` および `PUT /api/v1/config/repositories` は明示指定された非正規 `env_policy`（`null`/空/空白/大文字/語彙外）を無言置換せず `[ERR-VAL-006]` で拒否し、`GET /api/v1/environments?env=<invalid>`（`all`/`unknown`/正規3値以外）も HTTP `400 [ERR-VAL-006]` で拒否する。稼働中セッションの `env_type` が欠損・非正規値の場合、`env_policy` へのフォールバックおよび監視側プロセスの環境判定による上書きを行わず、`env_type="unknown"` 保持・`by_env_type.unknown` 計上・既存 `boundary_checks["docker_isolation"]` での `ESCAPE_DETECTED`（`[ERR-ENV-005]`、Fail-Closed隔離、`HC-76-01` 案A）として検出し、カンバンカードおよび `SCR-010` でも `"local-vm"` と誤認表示せず `"unknown"` / `"-"` を表示する。

## 2.15 FNC-015 監視GUIデスクトップワンクリック起動およびデーモン起動・終了制御機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-015` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | デスクトップアイコン1クリックでの監視GUI自動起動・アプリウィンドウ接続、およびGUI上のプリフライト確認を介した24H365D自律開発デーモンの開始・安全終了・マスク済みリアルタイムログ閲覧を提供する機能 |

### 2.15.1 振る舞い

デスクトップショートカット作成スクリプトによりOSデスクトップへ配置された起動アイコンをクリックすると、クロスプラットフォームランチャー（[[03_external_interface_specification#2.19 EXT-CLI-007 gui_desktop_launcher_and_shortcut|EXT-CLI-007]]）が `GET /healthz` によりGUIサーバーの稼働状態を確認する。未起動の場合はバックグラウンドでGUIサーバーを自動起動して最大30秒間ヘルスチェックを待機し、既に起動済みの場合は二重起動を行わずそのまま接続する。起動後はWeb App Manifest（`gui/manifest.json`）対応のChromeまたはEdgeの `--app` モードウィンドウ（未導入時は既定ブラウザ）で `http://127.0.0.1:8787/` を表示する。監視GUI上のヘッダー状態ピルまたは稼働パイプライン計器カードからデーモン制御ドロワー（[[07_screen_specification#3.12 SCR-012 デーモン起動前プリフライト確認・制御・リアルタイムログドロワー|SCR-012]]）を開くと、事前アカウント検証ゲート状態、実行環境モード（ハイブリッドホスト・Docker隔離・クラウド）、CLIプロバイダ検出結果、および安全上限（PR作成まで・`main` 自動マージなし）がプリフライト診断として提示される。メンテナーが開始ボタンを押下すると `POST /api/v1/daemon/start`（[[03_external_interface_specification#2.20 EXT-AUT-005 daemon_lifecycle_control_api|EXT-AUT-005]]）がホワイトリスト検証済みパラメータのみを用いて `shell=False` でデーモンプロセスを起動し、CLI起動側と共有する単一SSOTモジュール経由でPID排他ロック（`docs/reports/daemon.pid.json`）を取得してSSEリアルタイム通知とマスク済み最新ログ（最大200行）を更新する（CLIから直接起動されたデーモンが稼働中の場合も同一SSOTファイルにより `RUNNING` / `managed_by_gui: false` として即座に検知し、GUIからの二重起動を `[ERR-VAL-007]` で防止するとともにグレースフル停止および `CHK-01` テレメトリ整合を担保する）。なお `SCR-012` には重複設定入力欄を置かず `scripts/autonomous_config.json` 正本値（`stage_agents` 設定工程数・使用プロバイダ概要を含む）に基づく読み取り専用サマリーと `SCR-011` 誘導導線を表示し、`POST /api/v1/daemon/start` は `agent_provider`・`model_name`・`thinking_level` の上書き受付を廃止（渡された場合は HTTP `400 [ERR-VAL-006]` 拒否）して CLI 上書き引数 `--agent-provider`・`--model-name`・`--thinking-level` を付与せず `override_mode: "ssot_config"` で起動することで `stage_agents` を構造的に保護し、他パラメータ（`max_concurrent_issues`, `poll_interval_seconds`, `github_repo`）には `branch_strategy` リポジトリ単位制約および全有効リポジトリ合算上限（`1〜10`・`bool`/`float` 拒否 `[ERR-VAL-006]`）を同一検証する。さらに `build_daemon_preflight_report()` の標準照会（`?provider=` プレビュー未指定時）では標準9工程で実使用される全ユニークプロバイダ集合（`stage_agents` 空時は既定プロバイダ）の検出可否を統合判定し、全件利用可能時のみ `cli_available=true` / `simulate_recommended=false`（1件以上未検出時は `cli_available=false` / `simulate_recommended=true` かつ未検出工程・プロバイダ案内）を返却する（`?provider=` 明示指定時は単一プロバイダ検査）。終了ボタン押下時は `POST /api/v1/daemon/stop` が停止シグナルファイルとグレースフル停止シグナルを送信し、進行中処理を破損させず安全終了させる（タイムアウト15秒超過時のみ明示確認付き強制終了を許可する）。また、GUIウィンドウを閉じた場合もバックグラウンドデーモンは稼働を継続し、再度デスクトップアイコンをクリックすることで稼働中ダッシュボードへ即座に再接続できる。

## 2.16 FNC-016 24H365D運用監視GUI生データリアルタイム監視・真実性検証機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-FNC-016` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 実実行コマンド台帳・PowerShell/コンソール生出力・Docker仮想環境/実処理/諸条件・生成AI/Git履歴/GitHub API実レスポンス時刻・ホストPCプロセス/通信/負荷の各種生データと7軸真実性クロスチェック結果およびプローブ証跡を読み取り専用で収集・検証する機能 |

### 2.16.1 振る舞い

メンテナーが通常監視用トップ画面（`SCR-008`）またはドロワー（`SCR-010` / `SCR-012`）から「生データ検証」ボタンを押下して生データ監視ドロワー（[[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]]）を開くと、GUIバックエンドがオンデマンドで `GET /api/v1/raw-telemetry`（[[03_external_interface_specification#2.21 EXT-AUT-006 raw_telemetry_monitoring_api|EXT-AUT-006]]）を処理する（ドロワー閉鎖中は重いライブプローブを実行しない）。バックエンドでは、デーモン・ワーカー・DoD・起動ランチャーの実行ごとに追記ローテーションされたコマンド監査台帳（`docs/reports/raw_command_audit.jsonl`、最大500件・出力上限16KB）および生コンソールログ（`docs/reports/raw_console_output.log`、最大1,000行）を読み込むとともに、完全読み取り専用かつ固定コマンド（`shell=False`・5秒タイムアウト）でDocker生ステータス（`info`・`ps -a`・`top`・`stats`・`inspect`）・生成AI/Git生ステータス（`autonomous_config.json`・`daemon.pid.json` とOS実コマンドライン照合・`daemon_state.json` 鮮度・`git log -n 10`・`git worktree list`・GitHub API実レスポンス時刻/キャッシュ鮮度）・ホストPC生ステータス（`execution_scope` 別CPU/メモリ/プロセス上位100件/ネットワーク `LISTEN`・外部 `ESTABLISHED` 分類）を収集する。さらに全プローブへ実行コマンド・JST取得時刻・`rc`・所要ミリ秒・取得状態（`OK`/`UNAVAILABLE`/`TIMEOUT`/`ERROR`）を付与して取得失敗を正常と偽装せず、7軸の真実性クロスチェック（PID実在＆`--simulate-workers`、状態鮮度、モデル・思考レベル3点照合、Docker隔離諸条件、ホスト安全性、直近 `git log` コミット vs カンバン進捗、GitHub API実レスポンス時刻）を算出する。なお `CHK-03` は `PBI-072` により `config_obj["daemon"]["agent_providers"]` 軽量CLI仕様投影・`worker_review_gate` 除外済み `latest_worker_command`・`resolve_expected_stage_agent()`（`stage_agents` 定義時は `startup_opts` 非継承）・`extract_worker_cli_model_and_thinking()`（全プロバイダテンプレート/`local-llm` 位置引数/`llama-server` HTTP表記対応）を唯一の正本として照合し、`config_obj.parse_error` 存在時および抽出可能方式での未抽出時は未検査スルーせず `MISMATCH`（`HC-76-02` 案A）と判定する（プローブ観測範囲 `execution_scope="docker-container"` は別概念として維持）。すべての生ログおよびAPI応答からはホスト固有絶対パスとシークレット値を常時マスクする。

# 3 業務フローおよび状態遷移

## 3.1 業務フロー

```mermaid
flowchart TD
    START([開始]) --> REQ[Markdown原稿作成またはAI指示]
    REQ --> MCP[MCPサーバー経由のデッキ生成]
    MCP --> BLD[MarpエンジンによるHTML・PDFビルド]
    BLD --> PPT[DOM解析によるPPTX変換]
    PPT --> END([配布・納品完了])
```

## 3.2 機能状態遷移

```mermaid
stateDiagram-v2
    [*] --> 未生成
    未生成 --> 生成完了 : generate_slide_deck
    生成完了 --> 編集完了 : update_slide / insert_slide
    編集完了 --> PDF出力完了 : export_to_pdf
    PDF出力完了 --> [*]
```
