---
id: DOC-BD-003
title: 外部I/F仕様書
doc_type: basic_design
version: 1.34.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - basic-design
  - external-interface
  - mcp
  - cli
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」が外部システム、AIクライアント、および開発者に対して提供する外部インターフェースの意味仕様とエラー体系を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- システム要件: [[01_requirements_specification#1 本書の位置づけ|要件定義書]]
- 各機能の振る舞い: [[02_functional_specification#1 本書の位置づけ|機能仕様書]]
- 入出力データの型・桁・スキーマ形式: [[06_data_structure_specification#1 本書の位置づけ|データ構造仕様書]]
- 生成・設定ファイルの構文形式: [[05_file_format_specification#1 本書の位置づけ|ファイル形式仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編および意味／形式仕様の分離 |
| 1.1.0 | 2026-11-07 | PBI-019 | 24H365D自律開発統制CLI（EXT-CLI-003）および日報・週報生成CLI（EXT-CLI-004）の追加 |
| 1.2.0 | 2026-11-09 | PBI-022 | 常駐PythonオーケストレーターデーモンCLI（EXT-CLI-005）の追加 |
| 1.3.0 | 2026-11-10 | PBI-023 | EXT-CLI-005へのCLIエージェントプロバイダ指定（`--agent-provider`）およびシミュレーション指定（`--simulate-workers`）の追加 |
| 1.4.0 | 2026-11-29 | PBI-027 | 24H365D運用監視GUIサーバーCLI（EXT-CLI-006）、HTTP/SSE API（EXT-AUT-001〜EXT-AUT-004）、およびエラーコード（ERR-VAL-006, ERR-ENV-005）の追加（Approved） |
| 1.5.0 | 2026-12-02 | PBI-028 | GUIデスクトップランチャーCLI（EXT-CLI-007）、デーモン制御API（EXT-AUT-005）、および二重起動競合エラー（ERR-VAL-007）の追加（Approved） |
| 1.6.0 | 2026-12-07 | PBI-042 | EXT-CLI-007（`stop`・`launch --restart`・`dev.ps1`/`dev.sh`の`gui-stop`/`gui-restart`）、EXT-AUT-005（`/healthz`鮮度メタデータ・GUIサーバー停止再起動API）、およびERR-VAL-007適用範囲拡張（Approved） |
| 1.7.0 | 2026-12-07 | PBI-043 | EXT-CLI-005（`--model-name`・`--thinking-level`）、EXT-AUT-004（`agent_providers_catalog`配信・`model_name`/`thinking_level`検証保存）、およびEXT-AUT-005（`?provider=`プリフライト照会・`provider_catalog`応答・起動モデル/思考レベル指定）拡張（Approved） |
| 1.8.0 | 2026-12-07 | PBI-044 | ERR-VAL-001発生条件へMCPツールのfileId・filenamePrefix・markdownPathパストラバーサル・境界外パス・シンボリックリンク脱出・非許可拡張子・排他引数拒否を追記（Approved） |
| 1.9.0 | 2026-12-08 | PBI-046 | 生データリアルタイム監視API（`EXT-AUT-006`: `GET /api/v1/raw-telemetry`）の追加および `ERR-VAL-006` 対象I/F拡充（Approved） |
| 1.10.0 | 2026-12-09 | PBI-050 | EXT-CLI-003 への5種ドキュメント解説章検証サブコマンド（`validate-doc`）追加、EXT-CLI-004 の解説章生成明記、および ERR-VAL-005 発生条件拡充（Approved） |
| 1.11.0 | 2026-12-10 | PBI-051 | EXT-CLI-004 の `human_check_items` 日報計上連携明記、EXT-CLI-005 の独立AIレビュー併用明記、および AI独立レビュー出力不正エラー `ERR-VAL-008` 新設（Approved） |
| 1.12.0 | 2026-12-13 | PBI-052 | EXT-CLI-005 へ Stage B 最終独立レビュー（`stage_b_review`）併用と `done/` 移動の後置を明記し、`ERR-VAL-008` の発生条件へ Stage B 7観点欠落・`stage_b_review` 非ゼロ終了を追加（Approved） |
| 1.13.0 | 2026-12-14 | PBI-055 | EXT-AUT-004 へ工程別 `stage_agents`（9工程・`execution_options`・`endpoint_url`・`escalation_*`）および推奨ハイブリッドプリセット配信を追記し、`ERR-VAL-006` 発生条件へ未知工程キー・境界値・型・URL検証違反を明記（Approved） |
| 1.14.0 | 2026-12-15 | PBI-058 | EXT-CLI-003 / EXT-CLI-005 へ工程分割リレーモード指定（`--stage-execution-mode`: `split` 既定 / `legacy_single` 退避）・任意人間PBI承認ゲート設定・ハンドオフパス連携を追記し、`ERR-VAL-006` 発生条件へ不正 `stage_execution_mode` を追加（Approved） |
| 1.15.0 | 2026-12-16 | PBI-060 | EXT-CLI-005 へローカル完結Stacked Branch設定（`branch_strategy` / `sync_origin_main`）・`local_stack[]` 出力・push/PR全面遮断を追記し、`ERR-VAL-006` / `ERR-ENV-005` 発生条件を更新（Approved） |
| 1.16.0 | 2026-12-17 | PBI-061 | EXT-CLI-003 へオーナー専用最下層スタック公開・Restack・Drop/Rework・`needs_review` 解消コマンド（`publish-stack`, `restack-stack`, `drop-stack-branch`, `resolve-stack-review`）と `validate-doc` 全章検査を追記し、`ERR-VAL-005`/`006`・`ERR-ENV-005` 発生条件を更新（Approved） |
| 1.17.0 | 2026-12-18 | PBI-062 | EXT-CLI-003・EXT-CLI-004・EXT-CLI-005・EXT-CLI-006 へ日報 `local_stack[]` / `git diff` 出力・非同期スタック操作ディレクティブ（`[RESTACK]` / `[DROP: #xx]` / `[RESOLVE: ...]`）・冪等実行台帳・GUI判定互換を追記（Approved） |
| 1.18.0 | 2026-12-19 | PBI-063 | EXT-CLI-005・EXT-AUT-004・EXT-AUT-005 へ唯一の変更口設定ファイル（`scripts/autonomous_config.json`）更新一本化、CLI未指定時正本参照、`branch_strategy` 参照/更新、リポジトリ単位制約＋全有効リポジトリ合算物理上限（`1〜10`）、および `ERR-VAL-006` 条件拡充を追記（Approved） |
| 1.19.0 | 2026-12-19 | PBI-064 | ローカルスタックGUI API（`EXT-AUT-007`: `GET /api/v1/stack/{issue_number}/diff`, `POST /api/v1/stack/publish-bottom`, `POST /api/v1/stack/{issue_number}/resolve-review`, `POST /api/v1/stack/{issue_number}/drop`, `POST /api/v1/stack/restack`）の新設、`EXT-AUT-001` への `local_stack[]` 出力明記、および `# 3 エラー体系` への `ERR-NOT-002` / `ERR-VAL-005` / `ERR-VAL-006` / `ERR-VAL-007` / `ERR-ENV-005` 連携拡充を追記（Approved） |
| 1.20.0 | 2026-12-19 | PBI-065 | `EXT-CLI-003`（`run-daemon` 二重起動例外捕捉終了コード `2`）・`EXT-CLI-005`（CLI起動時 `daemon.pid.json` SSOT管理および `active_sessions[]` PID分離）・`EXT-AUT-003`（手動/自動隔離時の `pid` 厳密検証および親デーモン保護）・`EXT-AUT-005`（CLI起動中デーモン検知と二重起動拒否）、および `ERR-VAL-006` / `ERR-VAL-007` 発生条件を拡充追記（Approved） |
| 1.21.0 | 2026-12-19 | PBI-066 | `EXT-AUT-005` から起動時 `agent_provider`・`model_name`・`thinking_level` 上書き受付を廃止（指定時 `ERR-VAL-006` 拒否・`override_mode: "ssot_config"` 記録）、`GET /api/v1/daemon/status` プリフライトの実使用ユニークプロバイダ集合統合判定（`stage_agents_preflight` 含む）を反映、および `ERR-VAL-006` / `ERR-ENV-004` 発生条件を更新（Approved） |
| 1.22.0 | 2026-12-21 | PBI-070 | `EXT-CLI-003`（`run-daemon --no-sync-origin-main` 追加・4スタックサブコマンドの `repositories[]` SSOT参照）・`EXT-CLI-006`/`EXT-CLI-007`（`--host`/`--port` 既定 `None` 化・`gui_server.*` 参照・`health --repo-root` 追加）・`EXT-AUT-004`（`GET`/`PUT` レスポンス `daemon` から重複6キー完全除去）、および `ERR-VAL-006` 発生条件へ廃止重複キー混入・空 `repositories[]`・不正 `gui_server.{host,port}`・不正 `poll_interval_seconds` を追記（Approved） |
| 1.23.0 | 2026-12-21 | PBI-072 | `EXT-AUT-003`（`GET /api/v1/environments?env=` の正規値検証・`by_env_type.unknown` 追加・欠損/非正規 `env_type` の `env_policy` 偽装撤廃）、`EXT-AUT-006`（`config_raw.daemon.agent_providers` 軽量CLI仕様投影）、および `ERR-VAL-006`/`ERR-ENV-005` 発生条件へ不正 `env_policy`/`env_type`/`?env=` クエリと欠損・非正規セッション `env_type` 隔離を追記（Approved） |
| 1.24.0 | 2026-12-22 | PBI-073 | `EXT-CLI-005` の工程分割リレー・ハンドオフ検証契約を厳格化し、`ERR-VAL-008` 発生条件へハンドオフ必須証跡欠落・未知プレースホルダ・`UNFILLED_MARKER_TOKEN`（`【未記入】`）残存・`Stage-B-Review` ハンドオフ検証失敗隔離（`STAGE_B_SPLIT_FAILED_SKIPPED`）を追記（Approved） |
| 1.25.0 | 2026-12-22 | PBI-074 | 正本検証SSOTモジュール（`scripts/validation_rules_ssot.py` CLI `--check-added-lines`）および `.githooks/pre-commit` Fail-Closed 委譲を反映し、`ERR-VAL-005` / `ERR-ENV-005` 発生条件へ規約文書不在時 `[RULE-MISSING]` Fail-Closed 遮断と統一Q-09違反検出を追記（Approved） |
| 1.26.0 | 2026-12-22 | PBI-076 | `EXT-CLI-005` における GitHub Open Issue 取得（`fetch_open_issues_from_github`）の既定 Fail-Loud・`per_page=100` ページネーション・外部クローズ突合解放を反映し、`ERR-VAL-006`（不正 `repo_id`/`max_pages`）および `ERR-SYS-999`（GitHub API 非配列応答・ページネーション上限超過）発生条件を追記（Approved） |
| 1.27.0 | 2026-12-22 | PBI-078 | `EXT-AUT-004`（`PUT /api/v1/config/repositories`）へ正規化前生入力に対する SSOT 一意性・分離検証（入力検証系 HTTP `400` / パス境界・`制御文字(NUL)` HTTP `403`）を追記し、`ERR-VAL-006` 発生条件へ `repositories[]` の `repo_id` 重複および `state_file_path` 欠落・型不正・空文字・空白のみ・ルート外脱出・共有衝突（表記ゆれ・大小文字差・シンボリックリンク別名含む）を追記（Approved） |
| 1.28.0 | 2026-12-23 | PBI-079 | `ERR-VAL-006` 発生条件へ `state_file_path` のリポジトリルート自身指定（`"."`/`"./"`/`".\\"`/`"docs/.."`/`"docs\\.."`、HTTP `400` 応答）を補足追記（Approved） |
| 1.29.0 | 2026-12-25 | PBI-081 | 孤立セッション一括クリーンアップ・進行中Issueロック解除API（`EXT-AUT-008`: `POST /api/v1/state/cleanup-stale`, `POST /api/v1/state/in-progress/{issue_number}/release`）の新設、`GET /api/v1/environments`・`GET /api/v1/overview` 後方互換拡張の反映、および `ERR-NOT-002`/`ERR-VAL-006`/`ERR-VAL-007` 条件拡充（Approved） |
| 1.30.0 | 2026-12-28 | PBI-083 | `EXT-CLI-003` への `reset-raw-telemetry` サブコマンド追加、`EXT-AUT-006` への生ログ初期化API（`POST /api/v1/raw-telemetry/reset`）拡張、環境変数 `AUTONOMOUS_DISABLE_RAW_TELEMETRY`・URLデコード後認証判定統一、および `ERR-VAL-006`/`ERR-SYS-999` 発生条件拡充（Approved） |
| 1.31.0 | 2026-12-29 | PBI-089 | `EXT-CLI-003` への `verify-terminal` サブコマンド追加（`EXT-CLI-003-IN06`）、最終 `[B6-RTM]` コミット本文トレーラー `Stage-B-Review-SHA: <40-hex>` 契約追加、および `ERR-VAL-005`/`ERR-VAL-006` 発生条件拡充（`done/` 事前受理/無言 `None`/冪等レジューム廃止、`[PBI-DUP]`、本番 `local_stacked` 時 `enable_ai_stage_b_review: false` 拒否）（Approved） |
| 1.32.0 | 2026-12-30 | PBI-090 | `ERR-ENV-004` の対象I/Fへ `export_to_pptx` を追加し、単一ブラウザSSOT解決（明示指定パス無効時即時Fail-Closed・モジュール読込時非クラッシュ遅延評価・`runMarpCliSafe()` 非ゼロ終了コード伝播）の発生条件を反映（Approved） |
| 1.33.0 | 2026-12-30 | PBI-094 | 役割別2トークン統一（`GITHUB_DAEMON_TOKEN`/`GITHUB_PUBLISH_TOKEN`）・`MARP_HARNESS_STATE_DIR`境界分離・GUI fail-closed/`?token=`廃止/`fetch` SSE/`req_path`統一（`#91`統合）・終了コード42再起動・`systemctl start marp-daemon`固定呼出、および `ERR-VAL-006`/`ERR-VAL-007`/`ERR-ENV-005` 発生条件拡充（Approved） |
| 1.34.0 | 2026-12-31 | PBI-095 | `mistral-vibe`（`MISTRAL_VIBE_CLI_PATH`、9プロバイダ化）追加、`ERR-ENV-004` 未導入案内および導入済み時 `/model` 認証・プラン確認注意、`ERR-VAL-006` 未対応思考レベル（`medium`/`xhigh`/`none`/`off`）・未登録モデル拒否、ならびに `CHK-03` `--model`/`--thinking` 抽出・`<prompt_file>` マスクを反映（Approved） |

# 2 外部インターフェース

## 2.1 EXT-MCP-001 generate_slide_deck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 構造化されたスライドデッキ情報からMarp Markdownを生成する |
| 前提条件 | Stdio JSON-RPC 2.0 接続が確立していること |

### 2.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-001-IN01` | スライドデッキ入力 | デッキ全体の構造化データ | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001]] |

### 2.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-001-OUT01` | 生成結果レスポンス | ファイルパスと生成完了メッセージ | 必須 | [[06_data_structure_specification#2.7 DAT-TYP-007 McpToolResponse|DAT-TYP-007]] |

## 2.2 EXT-MCP-002 get_slide_deck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定したファイルIDのスライドデッキ構造を取得する |
| 前提条件 | 対象ファイルが `slides/` 配下に存在すること |

### 2.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-002-IN01` | ファイルID | 取得対象スライドデッキの識別子 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |

### 2.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-002-OUT01` | 構造化デッキデータ | 解析されたスライドデッキ全体データ | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001]] |

## 2.3 EXT-MCP-003 insert_slide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 既存デッキの指定位置に新規通常スライドを挿入する |
| 前提条件 | 対象デッキが存在すること |

### 2.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-003-IN01` | ファイルID | 対象デッキの識別子 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |
| `EXT-MCP-003-IN02` | 挿入位置 | 挿入先のページ番号（2以上） | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] |
| `EXT-MCP-003-IN03` | スライドデータ | 挿入する通常スライドデータ | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003]] |

### 2.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-003-OUT01` | 実行結果レスポンス | 更新後総ページ数とメッセージ | 必須 | [[06_data_structure_specification#2.7 DAT-TYP-007 McpToolResponse|DAT-TYP-007]] |

## 2.4 EXT-MCP-004 update_slide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 既存デッキの指定スライド内容を更新する |
| 前提条件 | 指定ページが存在すること |

### 2.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-004-IN01` | ファイルID | 対象デッキの識別子 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |
| `EXT-MCP-004-IN02` | ページ番号 | 更新対象のページ番号 | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] |
| `EXT-MCP-004-IN03` | スライドデータ | 更新後のスライドデータ | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003]] |

### 2.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-004-OUT01` | 実行結果レスポンス | 更新完了メッセージ | 必須 | [[06_data_structure_specification#2.7 DAT-TYP-007 McpToolResponse|DAT-TYP-007]] |

## 2.5 EXT-MCP-005 delete_slide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 既存デッキから指定ページを削除する |
| 前提条件 | 指定ページが存在し、表紙以外のスライドであること |

### 2.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-005-IN01` | ファイルID | 対象デッキの識別子 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |
| `EXT-MCP-005-IN02` | ページ番号 | 削除対象のページ番号（2以上） | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] |

### 2.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-005-OUT01` | 実行結果レスポンス | 削除後総ページ数とメッセージ | 必須 | [[06_data_structure_specification#2.7 DAT-TYP-007 McpToolResponse|DAT-TYP-007]] |

## 2.6 EXT-MCP-006 update_deck_settings

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デッキ全体設定（サイズ、テーマ色、ロゴ等）を更新する |
| 前提条件 | 対象デッキが存在すること |

### 2.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-006-IN01` | ファイルID | 対象デッキの識別子 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |
| `EXT-MCP-006-IN02` | デッキ設定 | 変更後のデッキ全体設定 | 必須 | [[06_data_structure_specification#2.6 DAT-TYP-006 DeckSettings|DAT-TYP-006]] |

### 2.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-006-OUT01` | 実行結果レスポンス | 設定変更完了メッセージ | 必須 | [[06_data_structure_specification#2.7 DAT-TYP-007 McpToolResponse|DAT-TYP-007]] |

## 2.7 EXT-MCP-007 export_to_pdf

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-006` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定したスライドデッキのPDFファイルを出力する |
| 前提条件 | 対象Markdownファイルが存在すること |

### 2.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-007-IN01` | ファイルID | 対象デッキの識別子 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |

### 2.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-007-OUT01` | 出力結果 | 生成されたPDFファイルパス | 必須 | [[05_file_format_specification#2.2 DAT-FIL-002 PdfOutputFile|DAT-FIL-002]] |

## 2.8 EXT-MCP-008 github_pre_execution_identity_gate

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-008` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GitHub外部書き込み操作の直前に実行アカウントを照合する |
| 前提条件 | GitHub MCPサーバーが利用可能であること |

### 2.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-008-IN01` | なし | パラメータなし | 必須 | なし |

### 2.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-MCP-008-OUT01` | ユーザー情報 | 認証中ユーザー名とID | 必須 | [[06_data_structure_specification#2.7 DAT-TYP-007 McpToolResponse|DAT-TYP-007]] |

## 2.9 EXT-CLI-001 marp_cli_pdf

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コマンドラインからMarp CLIを用いてPDFを出力する |
| 前提条件 | Dockerコンテナ内またはNode.js実行環境が整備されていること |

### 2.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-001-IN01` | Markdown引数 | 変換元Markdownファイルパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-001-OUT01` | PDFファイル | 生成されたPDFバイナリファイル | 必須 | [[05_file_format_specification#2.2 DAT-FIL-002 PdfOutputFile|DAT-FIL-002]] |

## 2.10 EXT-CLI-002 custom_pptx_converter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-005` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コマンドラインからネイティブPowerPoint変換を実行する |
| 前提条件 | 対象MarkdownおよびPuppeteer実行環境が存在すること |

### 2.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-002-IN01` | 入力ファイルパス | 変換元Markdownパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `EXT-CLI-002-IN02` | 出力ファイルパス | 変換先PPTXパス | 必須 | [[05_file_format_specification#2.3 DAT-FIL-003 PptxOutputFile|DAT-FIL-003]] |

### 2.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-002-OUT01` | PPTXファイル | 編集可能なネイティブPowerPointファイル | 必須 | [[05_file_format_specification#2.3 DAT-FIL-003 PptxOutputFile|DAT-FIL-003]] |

## 2.11 EXT-CLI-003 autonomous_dev_loop

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-011` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Issue優先度選定、Stage A→B独立エージェントゲート審査、5種ドキュメント（PBI・PR本文・Issue完了コメント・日報・週報）の平易解説章単体検証（`validate-doc`、実 `issue-comment` は全章未置換 `{{...}}` 含む）、メンテナーフィードバック反映（`[APPROVE]` / `[REJECT]` / `[PRIORITY]` / `[RESTACK]` / `[DROP]` / `[RESOLVE]`）、`run-daemon`（共通 `daemon.pid.json` SSOT 検証・`ValueError`/`RuntimeError` 捕捉時終了コード `2` 終了）による常駐デーモン起動、ローカル生データ監視ログの安全な初期化（`reset-raw-telemetry`）、ブランチの `[B6-RTM]` 終端・`Stage-B-Review-SHA` トレーラー・`target_ref` 内 `done/` PBI 完了状態の厳格検証（`verify-terminal`）、およびオーナー専用の最下層スタックローカルSquash公開・Restack・Drop/Rework・`needs_review` 解消を実行する |
| 前提条件 | Dockerコンテナ内のPython 3実行環境および自律開発設定ファイルが存在すること |

### 2.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-003-IN01` | 実行サブコマンド | 実行する制御コマンド（`select-issue`, `review-gate`, `apply-feedback`, `validate-doc`, `run-daemon`, `serve-gui`, `reset-raw-telemetry`, `verify-terminal`, `publish-stack`, `restack-stack`, `drop-stack-branch`, `resolve-stack-review`） | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005]] |
| `EXT-CLI-003-IN02` | 審査エージェント識別子 | Stage A起票エージェントおよびStage A→B審査エージェントの識別子 | 任意 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |
| `EXT-CLI-003-IN03` | 文書検証対象指定 | `validate-doc` 実行時の対象種別（`--doc-type`: `pbi` / `pr` / `issue-comment` / `daily-report` / `weekly-report`）、対象ファイルパス（`--file`）、およびテンプレート検査フラグ（`--template`） | 任意 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `EXT-CLI-003-IN04` | スタック公開・Restack対象指定 | `publish-stack` / `restack-stack` / `drop-stack-branch` / `resolve-stack-review` 実行時のリポジトリルート（`--repo-root`）、状態ファイルパス（`--state-json`）、対象Issue/ブランチ指定（`--issue` / `--branch`）、基準指定（`--base-branch` / `--old-base-sha`）、理由/解消メモ（`--reason` / `--note`）、および削除・同期オプション（`--delete-branch`、`--no-sync-origin-main`） | 任意 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |
| `EXT-CLI-003-IN05` | 生ログ初期化対象指定 | `reset-raw-telemetry` 実行時のリポジトリルート（`--repo-root`）および削除対象指定（`--target`: `all` / `commands` / `console`, 既定 `all`）。書込抑止は環境変数 `AUTONOMOUS_DISABLE_RAW_TELEMETRY`（真値 `1`/`true`/`yes`/`on`）で制御する | 任意 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |
| `EXT-CLI-003-IN06` | 終端・再審査鮮度検証対象指定 | `verify-terminal` 実行時のリポジトリルート（`--repo-root`）、比較基底参照（`--base-ref`、省略時 `main`→`origin/main`）、検証対象参照（`--target-ref`、既定 `HEAD`）、対象PBI識別子（`--pbi-id`）、および作業ツリークリーン要求フラグ（`--require-clean`）。終了コード `0`=合格 / `1`=ゲート違反 / `2`=Git環境異常または引数不正 | 任意 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005]] |

### 2.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-003-OUT01` | オーケストレーション結果 | 選定されたIssue情報、Stage A→Bゲート判定結果、5種文書解説章検証結果JSON、フィードバック反映結果JSON、またはスタック公開・Restack・Drop・解消結果JSON | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

## 2.12 EXT-CLI-004 generate_reports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-011` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定日時または時間枠に基づき、テンプレートから `## 0. 解説` 4項目、保留中 `HUMAN-CHECK` 統合一覧（`human_check_items` と `local_stack[].human_checks` の重複排除・承認済み除外）、およびローカルスタック順一覧（`### 3.3`：`local_stack[]`・`git diff --numstat` 差分規模・DoD結果・Stage B独立レビュー要約・4値公開可否）を含むメンテナー向け日報（1日3回）およびプロジェクトとりまとめ向け週報（毎週水曜16:00）をQ-09サニタイズ付きで生成する |
| 前提条件 | 日報テンプレート（`tpl_96_daily_report.md`）および週報テンプレート（`tpl_97_weekly_report.md`）が存在すること |

### 2.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-004-IN01` | レポート種別・日時指定 | 生成対象種別（`daily`, `weekly`, `auto`）および基準日時（JST） | 必須 | [[06_data_structure_specification#2.9 DAT-TYP-009 ReportScheduleConfig|DAT-TYP-009]] |

### 2.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-004-OUT01` | レポートファイル群 | 生成された日報Markdownおよび週報Markdownのパス情報 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

## 2.13 EXT-CLI-005 autonomous_daemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-013` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 常駐Pythonオーケストレーターデーモンを起動し（共通SSOT経由で `daemon.pid.json` を検証・取得し、別生存PID存在時は `ERR-VAL-007` で既存ロック非破壊・終了コード `2` 拒否、GUI先行登録の自己PID一致時は継続、終了時は自己所有確認付き解放）、定時レポート出力、日報フィードバックスキャンおよび非同期スタック指示（`[RESTACK]` / `[DROP: #xx]` / `[RESOLVE: ...]` / `[APPROVE: HC-xxx]`）の冪等自動実行、工程別ステートレスAIワーカー実行（`active_sessions[]` への `daemon_pid`/`worker_pid`/`pid_kind` 分離記録および実サブプロセスPID即時記録）、ローカル完結Stacked Branch連鎖管理（push/PR作成なし・失敗時非昇格隔離ロールバック）、静的・AI併用独立ゲート審査（`review_gate` + `review_ai`）、DoD検証後の Stage B 最終独立レビュー（`stage_b_review`、PASS 後にのみ PBI を `done/` へ移動しローカルコミット確定）、DoD検証、PRドラフト生成、および次Issueへの連続自律遷移を実行する |
| 前提条件 | Dockerコンテナ内のPython 3実行環境および自律開発設定ファイルが存在すること |

### 2.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-005-IN01` | デーモン起動パラメータ | 反復回数上限、ポーリング秒数（`--poll-interval`、未指定時は `autonomous_config.json` 正本参照）、GitHub自動取得対象リポジトリ（`--github-repo`、未指定時は正本参照）、並行Issue上限（`--max-concurrent-issues`、未指定時は `autonomous_config.json` 正本参照、`1〜10` 整数、`branch_strategy == "local_stacked"` 時は `1` 固定）、ブランチ戦略（`--branch-strategy`: 未指定時は正本参照、`local_stacked` 既定 / `current_branch` 退避）・`sync_origin_main`（既定 `true`）、CLIエージェントプロバイダ名（`--agent-provider`、未指定時は正本参照）、使用AIモデル名（`--model-name` / 環境変数 `AUTONOMOUS_MODEL_NAME`）、思考レベル（`--thinking-level` / 環境変数 `AUTONOMOUS_THINKING_LEVEL`）、工程実行モード（`--stage-execution-mode`: `split` 既定 / `legacy_single` 明示退避）、オフラインシミュレーションフラグ（`--simulate-workers`）、任意のローカルIssue JSONパス、および状態保存パス | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-005-OUT01` | デーモン実行サマリー | 実行されたサイクル数、生成レポート一覧、完了Issue一覧、保留Issue一覧、ローカルスタック台帳（`local_stack[]` / `stack_head_branch`）、およびPRドラフト出力パスを含むJSON結果 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

## 2.14 EXT-CLI-006 autonomous_gui_server

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 24H365D自律開発運用監視GUIサーバー（HTTP静的SPA配信およびJSON/SSE API）をローカルループバックまたはDocker公開ポート上で起動し、拡張日報の `acknowledged`/`pending_decision` 判定および引数なし `[RESTACK]` を含む指示タグ同期を提供する |
| 前提条件 | Dockerコンテナ内のPython 3実行環境および `scripts/autonomous_config.json` が存在すること |

### 2.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-006-IN01` | GUIサーバー起動オプション | バインドアドレス（既定 `127.0.0.1`）、ポート番号（既定 `8787`）、設定ファイルパス、および状態JSONパス（確定済み仕様: ASM-002） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-006-OUT01` | GUIサーバー起動情報 | リッスンURL、認証トークン有効化状態、および登録リポジトリ一覧を含む起動ログ | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

## 2.15 EXT-AUT-001 get_ops_overview_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/overview` によりマルチリポジトリ横断または指定リポジトリの残存Issue・PR状態・各工程・担当ロール・使用モデル・経過時間およびKPIサマリーを取得する |
| 前提条件 | GUIサーバーが稼働しており、Origin検証および任意トークン認証を通過していること |

### 2.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-001-IN01` | 対象リポジトリフィルタ | クエリパラメータ `repo`（`ALL` または `owner/repo`） | 任意 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012]] |

### 2.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-001-OUT01` | 運用オーバービューJSON | KPIサマリー、リポジトリ一覧、Issue・PRパイプラインカード配列、および層順ローカル公開待機スタック配列（`local_stack[]`） | 必須 | [[06_data_structure_specification#2.13 DAT-TYP-013 IssuePipelineCard|DAT-TYP-013]] |

## 2.16 EXT-AUT-002 reports_and_reply_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/reports` により日報・週報一覧と本文を取得し、`POST /api/v1/reports/{report_id}/reply` によりメンテナーコメントおよび指示タグをMarkdownへ追記保存して `daemon_state.json` へ即時反映する |
| 前提条件 | `docs/reports/` 配下にレポートディレクトリが存在し、送信本文がUTF-8文字列であること |

### 2.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-002-IN01` | レポート種別フィルタ | クエリパラメータ `type`（`all` / `daily` / `weekly`）および対象 `report_id` | 任意 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014]] |
| `EXT-AUT-002-IN02` | 返答コメントペイロード | メンテナーコメント本文および任意指示タグ（`[APPROVE: ...]`, `[REJECT: ...]`, `[PRIORITY: #xx]`, `[RESOLVE: <HC_ID>]`, `[DROP: <#xx/branch>]`, `[RESTACK]` / `[RESTACK: #xx]`） | 必須 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014]] |

### 2.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-002-OUT01` | レポート一覧・返答同期結果 | 更新済みレポートサマリー（`reply_status`, `resolved_elsewhere`, `escalation_count`, `mentioned_hc_ids`, `mentioned_asm_ids`, `mentioned_pbi_ids`）、および `GET /api/v1/reports` と `POST /api/v1/reports/{report_id}/reply` 共通の6キー `synced_state`（`approved_ids`, `rejected_ids`, `priority_order`, `restack_requests`, `drop_stack_targets`, `resolved_hc_ids`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

## 2.17 EXT-AUT-003 environment_sandbox_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/environments` により実行環境区分（`local`/`local-vm`/`cloud`/`unknown`）・`by_env_type`（`unknown` 含む）・4層境界検査結果・監査証跡ログを取得し（`?env=` には `all`/`unknown`/正規3値のみ許可し不正値は HTTP `400 ERR-VAL-006` 拒否、欠損・非正規 `env_type` セッションは `env_policy` 偽装・監視側上書きせず `env_type="unknown"`＋`docker_isolation` `ESCAPE_DETECTED` `[ERR-ENV-005]` 隔離、`auto_quarantine_on_escape` 有効時も親デーモン本体は停止・`SIGTERM` せず独立ワーカーサブプロセスのみを停止・隔離）、`POST /api/v1/environments/{session_id}/quarantine` により `pid` 厳密検証（`bool`・非整数・`<= 0` は HTTP `400 ERR-VAL-006` 拒否、未指定時は対象セッションの `worker_pid` のみ参照）および親デーモンPID保護付きで対象ワーカーを手動隔離または再審査する |
| 前提条件 | ワーカーセッションまたは履歴情報が状態管理データに記録されていること |

### 2.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-003-IN01` | 対象セッションおよび操作指定 | 環境区分フィルタ、`session_id`、および隔離・再審査アクション指定 | 任意 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

### 2.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-003-OUT01` | 環境・隔離ステータス一覧 | 全ワーカーの実行環境区分、4層境界チェック結果、健全性ステータス、およびマスク済み証跡ログ | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

## 2.18 EXT-AUT-004 realtime_events_and_config_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/events`（Server-Sent Events）で状態変更・脱獄アラートをリアルタイム配信し、`GET /api/v1/config` および `PUT /api/v1/config/repositories` でマルチリポジトリ設定とセキュリティ設定を参照・更新する |
| 前提条件 | 入力パラメータにホスト絶対パスや秘密鍵が含まれず、Origin検証に合格していること |

### 2.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-004-IN01` | 設定・購読パラメータ | SSE購読対象リポジトリ、または唯一の変更窓口 `PUT /api/v1/config/repositories` へ渡す `daemon`（`branch_strategy`, `poll_interval_seconds`）およびマルチリポジトリ（全エントリで一意な `repo_id`・非空かつ一意な固有 `state_file_path`［正規化前生入力検証: 入力検証系 HTTP `400` / パス境界・`制御文字(NUL)` HTTP `403`］・`model_name`, `thinking_level` カタログホワイトリスト検証・9工程別 `stage_agents`・各リポジトリ `max_concurrent_issues` [`local_stacked` 時は全有効リポジトリ各 `1`、`current_branch` 時は各 `1〜10` かつ有効リポジトリ合算 `1〜10`、`bool`/`float`/非数値不可]・`sandbox_monitor`）設定JSON | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-004-OUT01` | SSEイベントまたは設定応答 | 差分更新イベントストリームまたは現在の設定JSON（`daemon`［`branch_strategy`, `poll_interval_seconds`, `max_concurrent_issues`］、`repositories[]`、`agent_providers_catalog`［`hermes`, `pi`, `llama-server` 等含む］、および `recommended_hybrid_preset` 含む） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

## 2.19 EXT-CLI-007 gui_desktop_launcher_and_shortcut

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-015` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバーのヘルスチェック・鮮度検証・未起動時自動起動・旧世代自動再起動・明示停止を経てブラウザアプリモードで監視GUIを開き、OS別デスクトップショートカットを配置する |
| 前提条件 | Python 3実行環境および `scripts/gui_desktop_launcher.py` が存在すること |

### 2.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-007-IN01` | ランチャー起動・停止オプション | サブコマンド（`launch` / `health` / `stop` / `install-shortcut`、および `dev.ps1` / `dev.sh` の `gui-stop` / `gui-restart`）、強制再起動（`--restart`）、停止確認（`--confirmed` / `--stop-daemon`）、実行モード（`host` / `docker`）、ホスト・ポート（既定 `127.0.0.1:8787`）、および起動待機タイムアウト（既定 `30` 秒） | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-CLI-007-OUT01` | 起動・停止または導入結果 | GUI接続先URL、使用ブラウザアプリモード種別、鮮度検知・再起動・停止結果JSON（`restarted`, `stale_detected`, `stopped`, `method`）、およびショートカット配置結果JSON | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

## 2.20 EXT-AUT-005 daemon_lifecycle_control_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-015` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /healthz`（鮮度署名・非PIIリポジトリダイジェスト応答）、`GET /api/v1/daemon/status`（CLI直接起動中デーモン含む共通 `daemon.pid.json` SSOT からの稼働検知）、`POST /api/v1/daemon/start`（CLI/GUI問わず稼働中二重起動を `409 ERR-VAL-007` で拒否）、`POST /api/v1/daemon/stop`、`POST /api/v1/server/shutdown`、および `POST /api/v1/server/restart` により監視GUIから24H365DデーモンとGUIサーバー本体の起動・安全終了・再起動を制御する |
| 前提条件 | GUIサーバーが稼働しており、変更系APIではOrigin検証および任意トークン認証を通過していること |

### 2.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-005-IN01` | デーモン起動・照会パラメータ | 実行時フラグ（`simulate_workers`, `fetch_github`）および正本 `scripts/autonomous_config.json` 参照値または数値・リポジトリ指定（`poll_interval_seconds`, `max_concurrent_issues`［単一/全有効リポジトリ合算 `1〜10`、`local_stacked` 時は `1` 固定、`bool`/`float` 不可］, `github_repo`）、ならびに `GET /api/v1/daemon/status` の任意 `?provider=` プレビュークエリ（※`agent_provider`・`model_name`・`thinking_level` の起動時上書き受付は廃止し、送信時は `[ERR-VAL-006]` で拒否） | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |
| `EXT-AUT-005-IN02` | デーモン終了パラメータ | 強制停止フラグ（`force`）およびタイムアウト超過後明示確認フラグ（`confirmed`） | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |
| `EXT-AUT-005-IN03` | GUIサーバー停止・再起動パラメータ | デーモン稼働中の明示確認フラグ（`confirmed`）およびデーモン先行安全停止フラグ（`stop_daemon_first`） | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-005-OUT01` | デーモン状態・ログ応答 | 稼働状態、PID、実行環境モード、プリフライト診断結果（`?provider=` 未指定時は標準9工程実使用全プロバイダ集合の統合 `cli_available` / `simulate_recommended` および `stage_agents_preflight`、`provider_catalog` 含む）、起動済みオプション（`override_mode: "ssot_config"`, `stage_agents_enabled`, `stage_agents_count`, `stage_providers`, 正本参照 `agent_provider` / `model_name` / `thinking_level`）、およびマスク済み最新ログ配列（最大200行） | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |
| `EXT-AUT-005-OUT02` | GUIサーバー鮮度・制御応答 | `/healthz` の `code_signature`・`repo_root_digest`・`pid`・`execution_mode`・`started_at_jst`・`shutdown_supported`、およびGUIサーバー停止・再起動応答JSON | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

## 2.21 EXT-AUT-006 raw_telemetry_monitoring_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-016` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 読み取り専用エンドポイント `GET /api/v1/raw-telemetry` を通じて実実行コマンド台帳・生コンソール出力・Docker詳細ステータス・生成AI/Git履歴/GitHub API実レスポンス時刻・ホストPCステータス・7軸真実性クロスチェック結果および全プローブ証跡を返し、変更系エンドポイント `POST /api/v1/raw-telemetry/reset` を通じてローカル生ログ（コマンド監査台帳・コンソール生出力）を安全に初期化する |
| 前提条件 | GUIサーバーが稼働しており、任意Bearerトークン設定時はURLデコード・正規化後パス（`req_path`）に対する有効な認証ヘッダを付与し、`POST /api/v1/raw-telemetry/reset` ではOrigin/CSRF検証および厳格な `confirmed: true` 指定を通過し、設定パスがリポジトリ境界内に収まっていること |

### 2.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-006-IN01` | 生データ照会クエリパラメータ | 取得対象セクション（`sections=all` または `summary,commands,console,docker,ai,host` のカンマ区切り）、コンソール取得行数（`console_lines=1..1000`, 既定 `200`）、およびコマンド履歴件数（`command_limit=1..500`, 既定 `100`） | 任意 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |
| `EXT-AUT-006-IN02` | 生ログ初期化要求 | `POST /api/v1/raw-telemetry/reset` の JSON 本文（`confirmed: true`［厳格ブール必須］、任意 `target`: `"all"` / `"commands"` / `"console"`［既定 `"all"`］） | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-006-OUT01` | 生データ統合スナップショット | 7軸真実性クロスチェック配列（`DAT-TYP-021`）、コマンド台帳、生コンソールログ、Docker/AI/Git/GitHub API/ホストPC生データ、およびプローブ実行証跡（ホスト絶対パス・シークレットは常時マスク済み） | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |
| `EXT-AUT-006-OUT02` | 生ログ初期化結果 | 初期化対象（`target`）、削除済み相対POSIXパス配列（`deleted_files`）、未存在相対POSIXパス配列（`missing_files`）、およびJST実行時刻（`reset_at_jst`） | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

## 2.22 EXT-AUT-007 local_stack_gui_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/stack/{issue_number}/diff` によりローカルスタック各層のマスク済み変更差分・Stage B 独立レビュー4区分・`HUMAN-CHECK`・非汚染完了コメントプレビューを取得し、`POST /api/v1/stack/publish-bottom`、`POST /api/v1/stack/{issue_number}/resolve-review`、`POST /api/v1/stack/{issue_number}/drop`、および `POST /api/v1/stack/restack` によりGUIからの最下層限定Squash公開・確認解消・差し戻し破棄・手動Restackを実行する |
| 前提条件 | GUIサーバーが稼働し、変更系APIではOrigin検証・任意Bearerトークン認証・排他ロックを通過し、`publish-bottom` 時は `confirmed: true`、最下層状態（`stack_index == 0`, `base_branch == "main"`, `status == "ready_to_publish"`, 未解消 `human_checks` 0件）、および事前アカウント検証ゲートを通過していること |

### 2.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-007-IN01` | 対象スタックIssue番号 | パスパラメータ `issue_number`（正の整数）および任意の `repo_id` クエリ（マルチリポジトリ時はプライマリ状態解決） | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |
| `EXT-AUT-007-IN02` | 最下層Squash公開要求 | `POST /api/v1/stack/publish-bottom` の JSON 本文（`confirmed: true`, 任意照合用 `issue_number`, `head_branch`, `sync_origin_main`） | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |
| `EXT-AUT-007-IN03` | `HUMAN-CHECK` 解消要求 | `POST /api/v1/stack/{issue_number}/resolve-review` の JSON 本文（`hc_ids`, `resolution_note`） | 任意 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |
| `EXT-AUT-007-IN04` | 差し戻し・破棄・Restack要求 | `POST /api/v1/stack/{issue_number}/drop`（`confirmed: true`, `delete_branch`［既定 `false`］, `reason`, `mark_rejected`）および `POST /api/v1/stack/restack`（`start_index`［既定 `0`］） | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |

### 2.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-007-OUT01` | スタックDiff・レビュー詳細応答 | `diff_available`・変更ファイル一覧（最大200件）・マスク済みDiff本文（最大200KB/2,000行、`diff_truncated`）・Stage B 4区分・`HUMAN-CHECK`・非汚染完了コメントプレビュー | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |
| `EXT-AUT-007-OUT02` | スタック操作実行結果 | 操作ステータス（`PUBLISHED` / `RESOLVED` / `DROPPED` / `RESTACKED` / `CONFLICT` / `EMPTY`）・公開SHA・コメント投稿/クローズ成否・更新後 `local_stack[]`・`stack_head_branch` | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |

## 2.23 EXT-AUT-008 state_cleanup_and_lock_release_api

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `POST /api/v1/state/cleanup-stale` により終了済み・無効PIDの孤立セッションおよび孤立 `in_progress_issues` ロックを一括整理し、`POST /api/v1/state/in-progress/{issue_number}/release` により指定Issueの進行中ロックを安全に解除する（OSプロセスkillは行わない） |
| 前提条件 | GUIサーバーが稼働し、Bearer認証トークン設定時は認証通過、Origin/Referer検証通過、GUIプロセス内排他ロック（`_STATE_ACTION_LOCK`）取得成功、`cleanup-stale` 時は `confirmed: true` 指定（`HC-81-03` 案A）、`release` 時は対象Issueに生存中PIDセッションが存在しないこと（`HC-81-02` 案B） |

### 2.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-008-IN01` | 孤立セッション一括整理要求 | `POST /api/v1/state/cleanup-stale` の JSON 本文（`confirmed: true`［必須］、任意 `repo_id`、任意 `include_quarantined`［既定 `false`、`HC-81-01` 案A］、任意 `include_orphan_locks`［既定 `true`］） | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |
| `EXT-AUT-008-IN02` | 進行中ロック解除要求 | `POST /api/v1/state/in-progress/{issue_number}/release` のパス `issue_number`（`^[1-9][0-9]*$`）および任意 JSON 本文（`repo_id`, `include_quarantined`［既定 `false`］, `reason`［文字列・最大500文字］） | 必須 | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] |

### 2.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `EXT-AUT-008-OUT01` | 一括クリーンアップ結果 | 実行ステータス（`CLEANED` / `NO_OP`）、`repo_id`、`removed_sessions[]`、`cleaned_count`、`released_issues[]`、`kept_alive_count`、`kept_quarantined_count`、`updated_at_jst` | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |
| `EXT-AUT-008-OUT02` | 個別ロック解除結果 | 実行ステータス（`RELEASED` / `NO_OP`）、`repo_id`、`issue_number`、`released_lock`、`removed_sessions[]`、`removed_session_count`、`kept_quarantined_count`、`updated_at_jst` | 必須 | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] |

# 3 エラー体系

## 3.1 エラーコード表

| エラーコード | 名称 | 発生条件 | 利用者への表示 | 対象I/F |
| :--- | :--- | :--- | :--- | :--- |
| `ERR-VAL-001` | 入力検証エラー | Zodスキーマ検証失敗、必須項目欠落、またはMCPツール引数（`fileId`・`filenamePrefix`・`markdownPath`）の不正識別子・パストラバーサル・許可ディレクトリ外参照・シンボリックリンク脱出・非許可拡張子・排他引数違反 | バリデーション詳細メッセージ（ホスト絶対パス・PII非露出） | 全MCPツール |
| `ERR-NOT-002` | リソース不在エラー | 指定されたファイルIDまたはスライドが存在しない、あるいは `GET /api/v1/stack/{issue_number}/diff` やスタック操作APIで指定された `issue_number` が `local_stack[]` に存在しない、または `POST /api/v1/state/in-progress/{issue_number}/release` で指定された `issue_number` が `in_progress_issues` にも対象 `active_sessions` にも存在しない | 対象ファイル、対象スタック、または対象進行中ロックが見つかりません | 全MCPツール, `EXT-AUT-007`, `EXT-AUT-008` |
| `ERR-RNG-003` | 範囲外エラー | ページ番号がスライド総数を超過または2未満 | ページ番号が範囲外です | `insert_slide`, `update_slide`, `delete_slide` |
| `ERR-ENV-004` | 環境実行エラー | 単一ブラウザSSOT解決（`scripts/resolve_browser.js`）における明示指定 `CHROME_PATH` / `PUPPETEER_EXECUTABLE_PATH` の非実在・非ファイル・実行不可または未設定時 `/usr/bin/chromium` 不在（次順位非フォールバック即時 Fail-Closed）、`renderMarkdownToHtmlAndPdf()` 内の `runMarpCliSafe()` 非ゼロ終了コード（モジュール読込時は非クラッシュの遅延評価）、または24H365Dデーモンワーカーの実行コマンドテンプレート未設定・CLIバイナリ未導入（`returncode=127`） | ブラウザまたはワーカー実行環境が見つかりません | `export_to_pdf`, `export_to_pptx`, `EXT-CLI-002`, `EXT-CLI-005` |
| `ERR-VAL-005` | 自己承認・ゲート審査違反エラー | Stage A起票エージェントとStage A→B審査エージェントが同一、PBI審査基準不適合（統一 `validate_pbi_content()` 違反および規約図書取得不能 `[RULE-MISSING]` Fail-Closed 含む）、`verify_stage_b_completion()`/`finalize_pbi_to_done()`/`execute_stateless_worker_stage()` における `in_progress/` + `testing` 以外の配置・`done/` 事前配置・重複（`[PBI-DUP]`）・確定時 `reviewed_head_sha` 欠落または不正、`[B6-RTM]` 終端/`Stage-B-Review-SHA` 違反・`target_ref` 内 `done/` PBI未完了（`publish_bottom_stack_branch()` 事前検証含む）、または5種ドキュメントの解説章・4項目欠落・空欄・未置換プレースホルダ（実 `issue-comment` では全章 `{{...}}` 対象）・低水準実装詳細混入（`[EXP-*]`）、あるいはGUI公開時の完了コメント事後/事前検証不合格（HTTP `400` 伝播） | 独立レビュアーによるゲート審査または文書解説章検査の要件を満たしていません | `EXT-CLI-003`, `EXT-AUT-007` |
| `ERR-VAL-006` | GUIアクセス・入力検証違反エラー | 認証トークン不一致（URLデコード後 `req_path` が `/api/` および SSE `/api/v1/events` で始まる全API対象、`?token=` クエリ認証廃止・`AUTONOMOUS_GUI_TOKEN` 未設定起動拒否）、不許可Origin/CSRF検出（`Host` 暗黙信頼廃止）、不正JSON・非オブジェクトJSON・不正クエリ値（`GET /api/v1/environments?env=` への `all`/`unknown`/`local`/`local-vm`/`cloud` 以外指定含む）、`EXT-AUT-006`（`POST /api/v1/raw-telemetry/reset`）および `EXT-CLI-003`（`reset-raw-telemetry`）における `confirmed` 厳格 `True` 欠落（文字列 `"false"` 等含む）・不正 `target`（`all`/`commands`/`console` 以外、CLI終了コード `2` / GUI HTTP `400`）、`resolve_pbi_path()`/`verify-terminal` における不正 `pbi_id` 形式または引数不正、本番 `local_stacked` モードにおける `multi_agent_gate.enable_ai_stage_b_review: false` 指定、レポートID・設定パス・GitHub Open Issue 取得 `repo_id`/`max_pages`（`bool`/`<=0`）の不正値・トラバーサル試行、`EXT-AUT-008` の `confirmed: true` 欠落（`cleanup-stale`）・不正 `issue_number`（`^[1-9][0-9]*$` 不一致）・非文字列/500文字超 `reason`・非 `bool` オプション・未登録/不正書式 `repo_id`、`POST /api/v1/daemon/start` への未許可AI上書きキー（`agent_provider`, `model_name`, `thinking_level`）送信、`scripts/autonomous_config.json` の `daemon` 配下への廃止済み重複6キー（`github_repo`, `max_concurrent_issues`, `active_agent_provider`, `active_model_name`, `active_thinking_level`, `state_file_path`）および `stage_agents` 混入、空/非配列 `repositories[]`、`repositories[]` 内の `repo_id` 重複（`.strip().casefold()` 一致、`enabled: false` 含む）、全エントリ必須 `state_file_path` の欠落・`None`・非文字列・空文字・空白のみ・ルート自身指定（`"."`/`"./"`/`".\\"`/`"docs/.."`/`"docs\\.."`、HTTP `400`）・`制御文字(NUL)`・絶対パス・ルート外脱出（`repo_root=None` 時先頭 `..` 含む・ただし環境変数 `MARP_HARNESS_STATE_DIR` 明示時は別検証でルート外永続領域を許可）・共有衝突（`./`/`\\`/`..` 正規化・大小文字差・シンボリックリンク別名含む、`enabled: false` 含む）、明示不正 `env_policy`/`env_override`/`env_type`（`null`・非文字列・空文字・空白のみ・大文字・`local`/`local-vm`/`cloud` 以外の語彙外）、不正 `gui_server.host`（非文字列・空文字・空白・制御文字/危険文字/スキーム混入）、不正 `gui_server.port`（`1〜65535` 範囲外・`bool`・非整数）、不正 `poll_interval_seconds`（`5〜3600` 範囲外・`bool`・非数値）、手動隔離API（`POST /api/v1/environments/{session_id}/quarantine`）の `pid` 型/範囲不正（`bool`・非整数文字列・`<= 0`）、不正な `stage_execution_mode` / `branch_strategy`（未定義文字列・空文字・非文字列・廃止値 `legacy_single`/`current_branch`）指定、`branch_strategy == "local_stacked"` 時の有効リポジトリ・起動パラメータにおける `max_concurrent_issues > 1` 指定、単一または全有効リポジトリ合算での `max_concurrent_issues` 範囲外（`< 1` または `> 10`）・型不正（`bool`/`float`/非数値）、最下層以外・空スタック・`ready_to_publish` 以外（`needs_review`/`waiting_parent`/`conflict`）・`confirmed: true` 欠落への公開/破棄要求・先頭ハイフン付き不正Git参照名、または工程別 `stage_agents` 設定の未知工程キー・未登録プロバイダ・未許可モデル/思考レベル・危険文字・不正 `endpoint_url`・範囲外/型不正オプション | アクセスが拒否されました（認証または入力値が不正です） | `EXT-AUT-001`〜`EXT-AUT-008`, `EXT-CLI-003`, `EXT-CLI-005`〜`EXT-CLI-007` |
| `ERR-ENV-005` | 実行環境境界逸脱・脱獄検知エラー | Worktree外パス参照、Docker隔離不整合（稼働中セッション `active_sessions[].env_type` 欠損・非正規値による `env_type="unknown"` Fail-Closed 検知を含む）、危険コマンド検知、アカウント検証ゲート違反（`IDENTITY-GATE-ABORT`）・役割別GitHubトークン不在（`GITHUB_DAEMON_TOKEN` 不在・旧 `GITHUB_PERSONAL_ACCESS_TOKEN` 単体指定拒否・`GITHUB_PUBLISH_TOKEN` 未設定時の `POST /api/v1/stack/publish-bottom` HTTP `403` 拒否）・`noreply`メール未設定・差分/コメント/コミットフックの統一Q-09（ホスト絶対パス・秘密鍵・ハングル・認証トークン）検知またはフック内Python不在Fail-Closed、またはローカルスタック分岐・公開・Restack・ロールバック時のGit異常（`sync_origin_main` 非FF・`merge --squash` 競合・`push` 失敗・`rebase --onto` 競合・作業ツリー未コミット汚染・GUI APIからの `[ERR-ENV-005]` HTTP `403`/`409`/`422`/`500` 相当伝播〔公開トークン不在は HTTP `403`、公開競合/環境不備は HTTP `409`〕） | 実行環境の境界逸脱を検知したため処理を停止・隔離しました | `EXT-CLI-003`, `EXT-CLI-005`, `EXT-AUT-003`, `EXT-AUT-007` |
| `ERR-VAL-007` | デーモン二重起動・状態競合エラー | デーモン稼働中（GUI起動またはCLI直接起動の `daemon.pid.json` 生存PID検知を含む）または停止処理中に `POST /api/v1/daemon/start` もしくはCLI（`autonomous_daemon.py` / `autonomous_dev_loop.py run-daemon`）で重複起動が要求された場合（GUI HTTP `409` / CLI終了コード `2`）、`harness_state.lock` の `fcntl.flock` 排他ロック取得がタイムアウト（既定 `30` 秒）した場合、デーモン稼働中に確認フラグなしで `POST /api/v1/server/shutdown`・`POST /api/v1/server/restart` が要求された場合、`POST /api/v1/state/in-progress/{issue_number}/release` で対象Issueに生存中PIDセッションが紐づく場合（`HC-81-02` 案B）、または同一GUIサーバー内でローカルスタック変更系操作（`publish-bottom` / `drop` / `restack` / `resolve-review`）もしくは状態クリーンアップ/ロック解除操作（`EXT-AUT-008`）が並行実行されて排他ロック取得に失敗した場合（HTTP `409`） | 操作が既に進行中または稼働状態と競合しました | `EXT-AUT-005`, `EXT-AUT-007`, `EXT-AUT-008`, `EXT-CLI-003`, `EXT-CLI-005` |
| `ERR-VAL-008` | AI独立レビュー出力不正・根拠欠落エラー | 独立AIレビュアー出力のJSON解析失敗、Stage A→B 6観点のいずれかの欠落、確認根拠の定型句のみ（具体ファイル・箇所根拠なし）、`HUMAN-CHECK` 4点セット欠落、`review_phase="stage_b_final"` での7観点のいずれかの欠落、`review_ai` / `stage_b_review` ワーカー非ゼロ終了、ハンドオフ文書生成時の必須証跡欠落・未知プレースホルダ、またはハンドオフ検証時の未置換プレースホルダ・`【TBD】`・`【未記入】` 残存 | 独立AIレビューまたは工程引き継ぎハンドオフ文書が証跡・検査要件を満たさないため次工程移行を遮断・隔離しました | `EXT-CLI-003`, `EXT-CLI-005` |
| `ERR-SYS-999` | 上記以外（未定義エラー） | GitHub API 非配列応答・ページネーション上限超過（`max_pages` 到達時の切り詰め）、CLI `reset-raw-telemetry` における `OSError`・想定外例外（JSON出力・終了コード `1`）、および上記のいずれにも該当しない想定外の例外 | 内部エラーが発生しました | 全I/F |
