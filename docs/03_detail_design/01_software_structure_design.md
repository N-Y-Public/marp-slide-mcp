---
id: DOC-DD-001
title: ソフトウェア構造設計書
doc_type: detail_design
version: 1.32.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - software-structure
  - module
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」を構成するモジュールおよびクラスの物理・論理構造と依存関係を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- システム全体方式: [[01_system_architecture#1 本書の位置づけ|システム方式設計書]]
- 内部I/Fシグネチャ: [[02_internal_interface_specification#1 本書の位置づけ|内部I/F仕様書]]
- プログラム処理ロジック: [[03_program_specification#1 本書の位置づけ|プログラム仕様書]]
- データ構造の型形式: [[06_data_structure_specification#1 本書の位置づけ|データ構造仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編およびデータ構造分離 |
| 1.1.0 | 2026-11-07 | PBI-019 | 24H365D自律開発統制・レポーティングモジュール（MOD-AUT-001）の追加 |
| 1.2.0 | 2026-11-08 | PBI-020 | 中見出しスライド生成および章別目次機能に伴う MOD-SRV-001 および MOD-ENG-001 の責務拡張 |
| 1.3.0 | 2026-11-09 | PBI-022 | 常駐Pythonオーケストレーターデーモン（`scripts/autonomous_daemon.py`）の追加に伴う MOD-AUT-001 の拡張 |
| 1.4.0 | 2026-11-26 | PBI-024 | Antigravityプラグイン構成とClaude `.mcp.json` 併設に伴う MOD-INF-001 および MOD-DOC-001 の拡張 |
| 1.5.0 | 2026-11-27 | PBI-025 | 手動開発モードStage A独立セッション補助レビューおよび人間承認ゲート強制に伴う MOD-SKL-001 の責務拡張 |
| 1.6.0 | 2026-11-29 | PBI-026 | 聴衆疑問駆動型ナラティブ章立て・ページ間Q&A連鎖スキルおよびプロンプト資産の拡充に伴う MOD-SKL-001 の責務拡張 |
| 1.7.0 | 2026-11-29 | PBI-027 | 24H365D自律開発運用GUI監視・環境隔離監視モジュール（MOD-AUT-002）の追加（Approved） |
| 1.8.0 | 2026-12-02 | PBI-028 | デスクトップアプリ風GUIランチャーおよびGUIデーモン起動・終了制御の追加に伴う MOD-AUT-002 の拡張（Approved） |
| 1.9.0 | 2026-12-03 | PBI-029 | 7区分コミットタイミング・メッセージ規格およびcommit-msgフック追加に伴う MOD-SKL-001・MOD-AUT-001 の責務拡張 |
| 1.10.0 | 2026-12-07 | PBI-045 | 循環インポート回避のため共通設定パス安全解決（FN-AUT-111）を MOD-AUT-002（scripts/sandbox_monitor.py）へ配置し MOD-AUT-001 から参照する依存構成へ更新 |
| 1.11.0 | 2026-12-08 | PBI-046 | 生データリアルタイム監視・真実性検証機能（`FNC-016` / `scripts/raw_telemetry_collector.py` / `SCR-013`）の追加に伴う `MOD-AUT-002` の責務拡張（Approved） |
| 1.12.0 | 2026-12-08 | PBI-047 | `docker-compose.yml`の`network_mode: bridge`統一および`dev.ps1`/`dev.sh`の`prune-networks`追加に伴う`MOD-INF-001`の拡張（Approved） |
| 1.13.0 | 2026-12-09 | PBI-048 | 共通PID生存確認（`FN-AUT-141`）の `MOD-AUT-002` 配置および起動時・サイクル開始時の孤立セッション自動回収（`FN-AUT-142`）の `MOD-AUT-001` 責務追記（Approved） |
| 1.14.0 | 2026-12-09 | PBI-049 | 監視GUIカンバン「完了・PR」レーンのGitHub Closed Issue・Closed/Merged PR取得（`FN-AUT-143`, `FN-AUT-144`）およびオフライン安全フォールバックに伴う `MOD-AUT-002` の責務追記（Approved） |
| 1.15.0 | 2026-12-09 | PBI-050 | 5種ドキュメント平易「解説」章のひな型追加（`tpl_95_issue_completion_comment.md`）・検査関数追加（`FN-DOC-020`, `FN-AUT-145`, `FN-AUT-146`）・Issue完了コメント生成追加（`FN-AUT-147`）に伴う `MOD-SKL-001`・`MOD-DOC-001`・`MOD-AUT-001` の責務追記（Approved） |
| 1.16.0 | 2026-12-10 | PBI-051 | 独立レビュー4区分判定基準（MUST/HUMAN-CHECK/SHOULD/NITS）・多観点チェックリストひな型（`tpl_94_independent_review.md`）・構造化レビュー解析（`FN-AUT-148`）・24H365Dデーモン `review_ai` 併用と日報 `human_check_items` 計上に伴う `MOD-SKL-001`・`MOD-AUT-001` の責務追記（Approved） |
| 1.17.0 | 2026-12-13 | PBI-052 | Stage B 最終独立レビュー（`stage_b_review`）の共通化関数（`FN-AUT-149`〜`FN-AUT-151`）・PBI `done/` 移動の後置（`FN-AUT-152`）・審査ロール分離に伴う `MOD-SKL-001`・`MOD-AUT-001` の責務追記（Approved） |
| 1.18.0 | 2026-12-13 | PBI-052 | Stage B 最終独立レビュー工程（`stage_b_review` / `STAGE_B_REVIEW_*`）および保留 `HUMAN-CHECK` 集約（`pending_human_checks`）の監視表示対応に伴う `MOD-AUT-002` の責務追記（Approved） |
| 1.19.0 | 2026-12-14 | PBI-054 | 工程別独立エージェント実行仕様、7種「成果報告・作業依頼書」テンプレート（`tpl_87`〜`tpl_93`）、および `docs/reports/handoff/PBI-xxx/`（`.gitignore` 対象）非汚染運用に伴う `MOD-SKL-001` の責務追記（Approved） |
| 1.20.0 | 2026-12-14 | PBI-055 | Stage A・Stage B工程別エージェント選択（`stage_agents` 9工程検証・解決・推奨ハイブリッドプリセット `FN-AUT-153`〜`155`）、ローカルLLM（`hermes`/`pi` CLIおよび `llama-server` OpenAI互換HTTP直接呼び出し `FN-AUT-156`）、ならびに `SCR-011` 動的プロバイダ・工程別UI対応に伴う `MOD-AUT-001`・`MOD-AUT-002` の責務追記（Approved） |
| 1.21.0 | 2026-12-15 | PBI-058 | 工程分割ハイブリッドリレー実行・ハンドオフ自動生成検証（`FN-AUT-162`〜`164`）・`B5-Test` 自己デバッグ＆条件付きクラウドエスカレーション（`FN-AUT-165`）・二層Docker隔離（`FN-AUT-166`）・分割工程カンバン写像に伴う `MOD-AUT-001`・`MOD-AUT-002` の責務追記（Approved） |
| 1.22.0 | 2026-12-16 | PBI-059 | `MOD-AUT-001` 検証テストにおけるDocker＋Git worktree到達不能 `.git` ポインタ（`gitdir:` 相対/絶対解決・プレフィックス不在時異常系維持）判定仕様の追記（Approved） |
| 1.23.0 | 2026-12-16 | PBI-060 | `MOD-AUT-001` へローカル完結Stacked Branch連鎖管理・制約検証・`done/` コミット確定・`local_stack[]` 台帳昇格・失敗時残置隔離ロールバック（`FN-AUT-167`〜`FN-AUT-171`）の責務追記（Approved） |
| 1.24.0 | 2026-12-17 | PBI-061 | `MOD-AUT-001` へ Issue完了コメント6章拡充（`FN-AUT-147`）・`issue-comment` 全章プレースホルダ検証（`FN-AUT-146`）・`needs_review` 解消状態分離遷移（`FN-AUT-172`）・オーナー専用最下層ローカルSquash公開（`FN-AUT-173`）・上位自動Restack/Drop再スタック（`FN-AUT-174`, `FN-AUT-175`）の責務追記、および `MOD-SKL-001` へ `[Squash]` フック仕様追記（Approved） |
| 1.25.0 | 2026-12-19 | PBI-063 | `MOD-AUT-001` へ CLI未指定時正本参照・リポジトリ単位 `branch_strategy` 制約＋全有効リポジトリ合算物理上限（`1〜10`）共通検証（`FN-AUT-178`）を追記し、`MOD-AUT-002` へ唯一変更口ファイル更新一本化・`SCR-012` 重複入力廃止・`SCR-011` `branch_strategy` UI連動の責務を追記（Approved） |
| 1.26.0 | 2026-12-19 | PBI-064 | `MOD-AUT-001` へ非汚染完了コメントプレビュー文字列生成（`FN-AUT-179`）を追記し、`MOD-AUT-002` へローカルスタックGUI集約・マスク済みDiff照会・最下層限定Squash公開/レビュー解消/差し戻し破棄/手動Restack API（`FN-AUT-180`〜`182`）・エラー伝播・`SCR-008`/`SCR-009` SPA描画制御（`FN-AUT-183`〜`184`）の責務を追記（Approved） |
| 1.27.0 | 2026-12-19 | PBI-065 | `MOD-AUT-002`（`scripts/sandbox_monitor.py`）へ `daemon.pid.json` SSOT管理関数群（`FN-AUT-185`〜`188`）および `quarantineEscapedWorker` 親デーモンPID保護ガードを追加して `daemon_process_manager.py` / `autonomous_gui_server.py` の誤殺防止・二重起動防止を統一し、`MOD-AUT-001` へ CLI起動時SSOTロック登録・解放（`ERR-VAL-007` 終了コード `2`）と `active_sessions[]` 親子PID分離記録の責務を追記（Approved） |
| 1.28.0 | 2026-12-19 | PBI-066 | `MOD-AUT-002`（`FN-AUT-087`, `FN-AUT-088`, `FN-AUT-090`, `FN-AUT-100`）へGUI起動時AI上書きキー廃止（`ERR-VAL-006` 拒否・`override_mode: "ssot_config"`）・実使用ユニークプロバイダ集合統合プリフライト判定・`SCR-012` ハイブリッドサマリー表示を追記し、`MOD-AUT-001`（`FN-AUT-006`, `FN-AUT-039`, `FN-AUT-165`）へ `split` 本番経路 `worker_cmd_template` 非上書き・`repo_id` 伝播・`AUTONOMOUS_AGENT_PROVIDER` 整合を追記（Approved） |
| 1.29.0 | 2026-12-21 | PBI-070 | `MOD-AUT-001` へ循環インポートゼロの共通設定SSOTモジュール `scripts/autonomous_config_ssot.py`（`FN-AUT-199`〜`204`）を追加し、`MOD-AUT-002` へ重複6キー同期廃止・全有効リポジトリ横断SSE監視/集計・`gui_server.{host,port,allowed_origins}` 統一・8プロバイダ単一導出・`health --repo-root` を追記（Approved） |
| 1.30.0 | 2026-12-22 | PBI-074 | `MOD-DOC-001` へ循環インポートゼロの検証ルールSSOT共通モジュール `scripts/validation_rules_ssot.py`（`PRG-DOC-002`, `FN-DOC-021`〜`026`）および `.githooks/pre-commit` Fail-Closed 委譲構成を追加し、`MOD-AUT-001`/`MOD-AUT-002` の参照元を統一（Approved） |
| 1.31.0 | 2026-12-29 | PBI-085 | `MOD-DOC-001` へ画面仕様書テンプレート（`TPL-DD-007`）駆動の必須項目網羅検証・静的SVG安全性および部品ID双方向一致検査・方向付き遷移タプル双方向一致検査・実GUIドリフト防止クロスチェック（`FN-DOC-027`〜`031`）を追加（Approved） |
| 1.32.0 | 2026-12-31 | PBI-095 | `MOD-AUT-001` へ `mistral-vibe` 9件目プロバイダ定義・CLIバイナリ対応表SSOT導出（`FN-AUT-240`）・`--prompt-file` 一時ファイル安全管理/監査マスク（`FN-AUT-241`）・`--agent-provider` ヘルプ動的導出を追記し、`MOD-AUT-002` へ `gui/app.js` 固定8件配列廃止・プリフライト認証注意案内（`install_guide`/`cli_guidance`）を追記（Approved） |

# 2 モジュール構成

## 2.1 MOD-SRV-001 MCPサービスモジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `src/index.ts` |
| 責務 | MCPプロトコル処理、Zodスキーマ検証、Markdown変換、中見出しスライド生成、CRUDロジック |

### 2.1.1 依存関係

```mermaid
flowchart LR
    MOD_SRV["MOD-SRV-001 (src/index.ts)"] --> MOD_ENG["MOD-ENG-001 (marp.config.js)"]
    MOD_SRV --> MOD_THM["MOD-THM-001 (themes/)"]
```

## 2.2 MOD-ENG-001 カスタムMarpエンジン

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-004` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `marp.config.js` |
| 責務 | 目次自動生成プラグイン（章別目次モード抽出含む）、Markdown-itトークン走査、静的リサイズ |

### 2.2.1 依存関係

```mermaid
flowchart LR
    MOD_ENG["MOD-ENG-001 (marp.config.js)"] --> MOD_THM["MOD-THM-001 (themes/)"]
```

## 2.3 MOD-PPT-001 PPTXカスタムコンバーター

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-005` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `pptx_converter/convert.js` |
| 責務 | PuppeteerによるDOM計測、PptxGenJSオブジェクト変換 |

### 2.3.1 依存関係

```mermaid
flowchart LR
    MOD_PPT["MOD-PPT-001 (convert.js)"] --> MOD_ENG["MOD-ENG-001 (marp.config.js)"]
    MOD_PPT --> MOD_THM["MOD-THM-001 (themes/)"]
```

## 2.4 MOD-THM-001 ビジネステーマスタイル

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `themes/business-slide-theme.css` |
| 責務 | 見出しアンカー非表示・絶対配置、自動リサイズ、レイアウト定義 |

### 2.4.1 依存関係

```mermaid
flowchart LR
    MOD_THM["MOD-THM-001 (themes/)"] --> CSS_VAR[":root CSS変数"]
```

## 2.5 MOD-INF-001 GitHub MCP連携インフラ

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-008` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `docker-compose.yml`, `dev.ps1`, `dev.sh`, `.agents/plugins/marp-slide-mcp-tools/plugin.json`, `.agents/plugins/marp-slide-mcp-tools/mcp_config.json`, `.mcp.json`, `.agents/mcp_config.json` |
| 責務 | リポジトリ専用PAT環境変数バインド、Antigravityプラグイン・Claude `.mcp.json` 両対応の揮発性Docker Composeワンショット実行統制、全サービス組み込みbridgeネットワーク統一による複数Worktreeアドレスプール枯渇防止、および未使用Compose既定ネットワーク整理補助（prune-networks） |

### 2.5.1 依存関係

```mermaid
flowchart LR
    MOD_INF["MOD-INF-001 (インフラ)"] --> DOCKER["Docker実行環境"]
```

## 2.6 MOD-SKL-001 GitHub運用支援スキル体系

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-007` `FNC-009` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `.agents/skills/github-workflows/SKILL.md`, `.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `.agents/skills/ipa-requirements-analyst/SKILL.md`, `.agents/skills/ipa-system-architect/SKILL.md`, `.agents/skills/ipa-detail-designer/SKILL.md`, `.agents/skills/ipa-qa-engineer/SKILL.md`, `.agents/skills/ipa-traceability-validator/SKILL.md`, `.agents/skills/marp-slides/SKILL.md`, `.agents/skills/marp-slides/references/slide_patterns.md`, `.agents/skills/marp-slides/examples/sample_deck_payload.json`, `prompts/mcp_slide_generator.md`, `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`, `.github/`, `.githooks/commit-msg`, `.githooks/pre-commit`, `.gitignore`, `CONTRIBUTING.md`, `IPA_FRAMEWORK_SETUP.md`, `docs/00_project_charter/02_coding_standards.md`, `docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`docs/templates/tpl_93_handoff_b6_review_report.md`, `docs/templates/tpl_94_independent_review.md`, `docs/templates/tpl_95_issue_completion_comment.md`, `docs/templates/tpl_98_pbi_template.md` |
| 責務 | Issue Forms/PRテンプレート、Issue完了コメントテンプレート、独立レビュー多観点チェックリストテンプレート（`tpl_94_independent_review.md`）、工程別独立エージェント実行および7種工程間「成果報告・作業依頼書」テンプレート（`tpl_87`〜`tpl_93`）・`.gitignore` 対象一時配置（`docs/reports/handoff/PBI-xxx/`）・`REJECT` 時差し戻し引き継ぎ、コントリビューション規約、ブランチ運用スキル、手動Stage A独立補助レビュー・人間承認ゲート、Stage B 最終独立セッション品質レビュー（`[B6-RTM]` 後・`done/` 移動前）、4区分レビュー指摘基準（`MUST`/`HUMAN-CHECK`/`SHOULD`/`NITS`）、工程統制ルール、7区分コミットタイミング・メッセージ規約および `commit-msg` フック検証、5種ドキュメントの管理職向け平易「解説」章記述規約、ならびに聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立てスライド構築スキルとプロンプト資産 |

### 2.6.1 依存関係

```mermaid
flowchart LR
    MOD_SKL["MOD-SKL-001 (スキル)"] --> MOD_INF["MOD-INF-001 (インフラ)"]
```

## 2.7 MOD-DOC-001 設計図書規約・構文検査モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-010` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `docs/00_project_charter/03_documentation_standard.md`, `scripts/validation_rules_ssot.py`, `verify_doc_syntax.py`, `verify_rtm.py`, `.githooks/pre-commit` |
| 責務 | 図書体系・記述構文・ID附番規則の正本、単一正本検証SSOTモジュール（`PRG-DOC-002`: 正本規約表動的読込・ID正規表現・Q-09検出/マスク分離・PBI/AC検証・完了判定・コミットフックCLI）、構文検査器、RTM・プラグイン・MCP設定整合監査、5種ドキュメント・ひな型・レポート平易「解説」章検査（`FN-DOC-020`）、ならびに画面仕様書（`DOC-DD-007`）に対するテンプレート駆動項目網羅検証・静的SVG安全性/部品ID双方向一致・遷移タプル双方向一致・実GUIドリフト防止クロスチェック（`FN-DOC-027`〜`031`） |

### 2.7.1 依存関係

```mermaid
flowchart LR
    MOD_DOC["MOD-DOC-001 (規約・検査)"] --> DOCS["docs/ 配下の全設計図書"]
```

## 2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-011` `FNC-013` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `scripts/autonomous_config_ssot.py`, `scripts/autonomous_daemon.py`, `scripts/autonomous_dev_loop.py`, `scripts/generate_reports.py`, `scripts/autonomous_config.json`, `docs/templates/tpl_95_issue_completion_comment.md`, `docs/templates/tpl_96_daily_report.md`, `docs/templates/tpl_97_weekly_report.md` |
| 責務 | 常駐監視デーモンループ、時計監視による日報（1日3回）・週報（毎週水曜16:00）自動生成（`## 0. 解説` 4項目および保留中 `human_check_items` の日報セクション2計上含む）、非同期フィードバック定期スキャン、Issue優先度選定、工程別ステートレスAIワーカー呼び出し（7区分コミット規約・平易解説章連動・Q-09安全 `review_ai` プロンプト統制を含む）、Stage A→B別エージェント静的審査・独立AI多観点レビュー併用ゲートおよび構造化レビュー結果解析（`FN-AUT-148`）、Stage A/B 共通のレビュー結果評価・HUMAN-CHECK登録・プロンプト生成（`FN-AUT-149`〜`FN-AUT-151`）、DoD後の Stage B 最終独立レビュー（`stage_b_review`・専用審査ロール `stage_b_reviewer_role`）と PBI `done/` 移動の後置（`FN-AUT-152`）、5種ドキュメント平易「解説」章単体検証（`FN-AUT-145`, `FN-AUT-146`）、DoD自動検証、PRドラフト・Issue完了コメントドラフト生成（`FN-AUT-147`）、工程別エージェント設定検証・解決・推奨ハイブリッドプリセット（`FN-AUT-153`〜`FN-AUT-155`）および `execution_mode: "http"` 向けOpenAI互換チャット直接実行（`FN-AUT-156`、ローカルLLM `hermes` / `pi` / `llama-server` 対応）、工程分割リレー実行（`stage_execution_mode` 既定 `"split"`・明示退避 `"legacy_single"`, `FN-AUT-162`）・ハンドオフ生成/検証（`FN-AUT-163`, `FN-AUT-164`）・`B5-Test` ローカル自己デバッグ反復＆条件付きクラウドエスカレーション（`FN-AUT-165`）・二層Docker隔離コマンドルーティング（`FN-AUT-166`）・任意人間PBI承認ゲート（`require_human_pbi_approval`）・`B-Review` 差し戻し先工程リレー、ローカル完結Stacked Branch連鎖管理・制約検証・`done/` コミット確定・`local_stack[]` 台帳永続化・失敗時残置隔離ロールバック（`FN-AUT-167`〜`FN-AUT-171`）、`needs_review` 状態分離解消（`FN-AUT-172`）、オーナー専用最下層ローカルSquash公開＆Issue完了コメント自動投稿・クローズ保証（`FN-AUT-173`）、上位自動連鎖Restack＆Drop/Rework再スタック（`FN-AUT-174`, `FN-AUT-175`）、CLI引数未指定時の `scripts/autonomous_config.json` 正本参照およびリポジトリ単位 `branch_strategy` 制約・全有効リポジトリ合算物理上限（`1〜10`）共通検証（`FN-AUT-167`, `FN-AUT-178`）、作業ツリーを汚染しない純粋文字列による6章完了コメントプレビュー生成（`FN-AUT-179`）、CLI直接起動時の `daemon.pid.json` SSOTロック取得・自己所有解放（`FN-AUT-185`〜`188` 参照・`ERR-VAL-007` 終了コード `2`）および `active_sessions[]` の `daemon_pid`/`worker_pid`/`pid_kind` 分離・実サブプロセスPID即時記録（`FN-AUT-006`, `FN-AUT-106`, `FN-AUT-165`）、ならびに起動時・サイクル開始時の終了済みPID孤立セッションおよび `in_progress_issues` 自動回収（`FN-AUT-142`） |

### 2.8.1 依存関係

```mermaid
flowchart LR
    MOD_AUT["MOD-AUT-001 (自律開発・レポート)"] --> MOD_DOC["MOD-DOC-001 (規約・RTM検査)"]
    MOD_AUT --> MOD_SKL["MOD-SKL-001 (GitHub運用スキル)"]
    MOD_AUT --> MOD_GUI["MOD-AUT-002 (共通設定パス安全解決・隔離監視)"]
```

## 2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` `FNC-015` `FNC-016` |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `scripts/autonomous_gui_server.py`, `scripts/daemon_process_manager.py`, `scripts/gui_desktop_launcher.py`, `scripts/sandbox_monitor.py`, `scripts/raw_telemetry_collector.py`, `scripts/install_desktop_shortcut.ps1`, `scripts/install_desktop_shortcut.sh`, `scripts/launch_gui_desktop.ps1`, `scripts/launch_gui_desktop.vbs`, `scripts/launch_gui_desktop.sh`, `gui/index.html`, `gui/app.js`, `gui/styles.css`, `gui/manifest.json`, `gui/icons/` |
| 責務 | マルチリポジトリテレメトリ集約、GitHub Closed Issue・Closed/Merged PRのTTLキャッシュ取得（`FN-AUT-143`, `FN-AUT-144`）による「完了・PR」レーン整合化とオフライン安全フォールバック、Stage B最終独立レビュー工程（`stage_b_review` / `STAGE_B_REVIEW_*`）および保留 `HUMAN-CHECK`（`pending_human_checks`）の識別・表示制御、HTTP/SSE APIおよびWeb SPA配信、日報・週報GUI返答と状態即時同期、実行環境3区分・4層脱獄境界検査と自動隔離統制、デスクトップアプリ風ワンクリック起動・ショートカット導入、GUIからのデーモン起動・安全終了・プリフライト診断制御、共通リポジトリ内設定パス安全解決（`FN-AUT-111`）・Windows/POSIX両対応の共通PID生存確認（`FN-AUT-141`）・CLI/GUI共通 `daemon.pid.json` SSOTロック管理（`FN-AUT-185`〜`188`）および自動/手動隔離時の親デーモンPID保護（`stop_managed_daemon()`・親PID `SIGTERM` 遮断と `protected_pids` ガード）、運用設定画面（`SCR-011-C02`）での動的プロバイダ一覧・9工程別 `stage_agents` 編集・推奨ハイブリッドプリセット適用・`branch_strategy`（`"local_stacked"`/`"current_branch"`）および `poll_interval_seconds` 編集・リポジトリ単位制約＋全有効リポジトリ合算上限（`1〜10`）の唯一正本ファイル（`scripts/autonomous_config.json`）原子更新（`FN-AUT-053`）・稼働中保存案内、ならびに `SCR-012` 重複設定入力廃止（読み取り専用正本サマリー＋`SCR-011` 誘導導線化）と `POST /api/v1/daemon/start` 正本参照・共通制約検証（`FN-AUT-087`）、工程分割各段階（`B1-Req`〜`B6-RTM`, `PBI_APPROVAL_PENDING`）のカンバン写像・二層Docker隔離整合判定、ローカルスタックの `GET /api/v1/overview` 統合・マスク済みDiff/非汚染プレビュー照会・最下層限定Squash反映/確認解消/差し戻し破棄/手動Restack操作API・並行排他制御（`FN-AUT-180`〜`182`）・`SCR-008`「完了・PR」列専用階層グループと `SCR-009` 下から順マージキューUI（`FN-AUT-183`, `FN-AUT-184`）、ならびに実実行コマンド台帳・生コンソール出力・Docker/AI/Git/GitHub API/ホストPC生データ収集と7軸真実性検証（`PRG-AUT-009` / `SCR-013`）の提供 |

### 2.9.1 依存関係

```mermaid
flowchart LR
    MOD_GUI["MOD-AUT-002 (運用GUI・環境隔離監視)"] --> MOD_AUT["MOD-AUT-001 (自律開発・レポート)"]
    MOD_GUI --> MOD_DOC["MOD-DOC-001 (規約・RTM検査)"]
```

# 3 クラス構成

## 3.1 CLS-PPT-001 PptxConverter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 所属モジュール | `MOD-PPT-001` |
| 責務 | DOM計測結果をPptxGenJSシェイプおよびテキストボックスへマッピングする |
