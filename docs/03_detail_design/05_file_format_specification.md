---
id: DOC-DD-005
title: ファイル形式仕様書
doc_type: detail_design
version: 1.21.0
status: Approved
date: 2026-12-21
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - file-format
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」が生成および読み込みを行うファイルの形式、構文、文字コード、および必須キーの仕様を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- 変数・データ構造の内部型定義: [[06_data_structure_specification#1 本書の位置づけ|データ構造仕様書]]
- 外部I/Fの入出力項目: [[03_external_interface_specification#1 本書の位置づけ|外部I/F仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 初版作成（意味仕様と形式仕様の分離） |
| 1.1.0 | 2026-11-07 | PBI-019 | 自律開発設定ファイル（DAT-FIL-005）および日報・週報Markdownファイル（DAT-FIL-006）の追加 |
| 1.2.0 | 2026-11-09 | PBI-022 | 自律開発設定ファイル（DAT-FIL-005）への常駐デーモン設定フィールド（`DAT-FIL-005-F04`）追加 |
| 1.3.0 | 2026-11-10 | PBI-023 | `DAT-FIL-005-F04` への汎用CLIエージェントプロバイダ定義（`active_agent_provider`, `agent_providers`）の反映 |
| 1.4.0 | 2026-11-29 | PBI-027 | `DAT-FIL-005` へのGUI・マルチリポジトリ・環境監視設定追加、`DAT-FIL-006` 週報コメント欄拡張、および `DAT-FIL-007` 追加（Approved） |
| 1.5.0 | 2026-12-02 | PBI-028 | Web App Manifest（DAT-FIL-008）およびデーモンPID排他ロックファイル（DAT-FIL-009）の追加（Approved） |
| 1.6.0 | 2026-12-05 | PBI-032 | DAT-FIL-005-F04においてagent_providers.*.worker_commandsを正本としトップレベルdaemon.worker_commandsの既定値を空オブジェクト{}（ユーザーカスタム上書き専用）へ明確化（Approved） |
| 1.7.0 | 2026-12-05 | PBI-033 | DAT-FIL-005-F04へ設定パス安全解決要件を明記し、DAT-FIL-007へdaemon_state.json・.tmp_*.json・pr_drafts/*.mdの非Git追跡ランタイム生成物ポリシーおよび不在時自動初期化仕様を追記（Approved） |
| 1.8.0 | 2026-12-07 | PBI-043 | DAT-FIL-005-F04/F06へプロバイダ別モデル・思考レベルカタログと既定値、DAT-FIL-007-F02/F03およびDAT-FIL-009-F05へ`model_name`/`thinking_level`記録仕様を追記（Approved） |
| 1.9.0 | 2026-12-08 | PBI-046 | 実実行コマンド台帳（`DAT-FIL-010`）および生コンソール出力ログ（`DAT-FIL-011`）のファイル形式仕様を追加（Approved） |
| 1.10.0 | 2026-12-10 | PBI-051 | `DAT-FIL-005-F03` へ `enable_ai_stage_a_review`、`DAT-FIL-005-F04` へ `worker_commands.review_ai`、`DAT-FIL-007` へ `human_check_items` フィールド仕様を追記（Approved） |
| 1.11.0 | 2026-12-13 | PBI-052 | `DAT-FIL-005-F03` へ `enable_ai_stage_b_review`・`max_stage_b_review_retry`・`stage_b_reviewer_role`、`DAT-FIL-005-F04` へ `worker_commands.stage_b_review`、`DAT-FIL-007-F03` へ Stage B 最終レビュー結果サマリー項目を追記（Approved） |
| 1.12.0 | 2026-12-14 | PBI-054 | 工程間「成果報告・作業依頼書」Markdownファイル（`DAT-FIL-012`）のファイル形式仕様を追加（Approved） |
| 1.13.0 | 2026-12-14 | PBI-055 | `DAT-FIL-005-F04` へローカルLLMプロバイダ（`hermes`, `pi`, `llama-server`）・`execution_mode`（`cli`/`http`）・`endpoint_url`・`endpoint_env_var`・`api_type` を追加し、`DAT-FIL-005-F06` へ工程別 `stage_agents`（9工程上書き・`execution_options`）仕様を追記（Approved） |
| 1.14.0 | 2026-12-15 | PBI-058 | `DAT-FIL-005-F03` へ `require_human_pbi_approval`、`DAT-FIL-005-F04` へ `stage_execution_mode`（既定 `'split'`）・分割工程 `worker_commands`（`stage_b1_req`〜`stage_b6_rtm`）を追記（Approved） |
| 1.15.0 | 2026-12-16 | PBI-060 | `DAT-FIL-005-F04` へ `branch_strategy`（既定 `'local_stacked'`）・`sync_origin_main`（既定 `true`）、`DAT-FIL-007` へ `local_stack`・`stack_head_branch`・`escalated_stack_branches`（`DAT-FIL-007-F07`〜`F09`）を追記（Approved） |
| 1.16.0 | 2026-12-17 | PBI-061 | `DAT-FIL-007` へ `published_stack_history`（`DAT-FIL-007-F10`）および `human_check_items[].status='resolved'` を追記し、`tpl_95_issue_completion_comment.md` 6章拡張仕様（`DAT-FIL-013`）を追加（Approved） |
| 1.17.0 | 2026-12-18 | PBI-062 | `DAT-FIL-006` へ日報ローカル公開待機スタック一覧（`DAT-FIL-006-F05`）を追記し、`DAT-FIL-007` へ重複実行防止台帳 `processed_stack_directives`（`DAT-FIL-007-F11`）を追加（Approved） |
| 1.18.0 | 2026-12-19 | PBI-063 | `DAT-FIL-005-F04`/`F06` へ唯一変更口ファイルとしての `daemon.max_concurrent_issues`（`1〜10`）および `repositories[].max_concurrent_issues`（`local_stacked` 時は全有効リポジトリ各 `1`、かつ全有効リポジトリ合算 `1〜10`）制約を追記（Approved） |
| 1.19.0 | 2026-12-19 | PBI-065 | `DAT-FIL-007-F02`（`active_sessions`）へ `daemon_pid`・`worker_pid`・`pid_kind`（`"worker_subprocess"` / `"daemon_in_process"`）分離記録仕様を追記し、`DAT-FIL-009-F05`（`options`）へ `branch_strategy` 同期と `DAT-FIL-009` の CLI/GUI 共通 SSOT 運用仕様を追記（Approved） |
| 1.20.0 | 2026-12-20 | PBI-067 | `DAT-FIL-006` へ日報 Frontmatter 正本 `slot`（`DAT-FIL-006-F06`）と `schedule_time_jst`（`DAT-FIL-006-F07`）を追記し、未記入マーカー・読者別ラベル正本仕様を `DAT-FIL-006-F04` へ明記（Approved） |
| 1.21.0 | 2026-12-21 | PBI-070 | `DAT-FIL-005-F04`（`daemon`）から重複6キーおよび `stage_agents` を完全廃止してグローバル8キー専用化し、`DAT-FIL-005-F05`（`gui_server`）の実物理名（`host`, `port`, `allowed_origins`, `token_env_var`, `sse_heartbeat_seconds`, `github_cache_ttl_seconds`, `done_lane_max_items`）を正確化し、`DAT-FIL-005-F06`（`repositories[]`）を必須1〜50・リポジトリ固有10キーの唯一正本へ統一（Approved） |
| 1.22.0 | 2026-12-23 | PBI-079 | `DAT-FIL-007` から未使用廃止キー `repositories_state`（`DAT-FIL-007-F01`）を削除（`HC-79-01` 案B、`1ファイル=1リポジトリ` 徹底）（Approved） |

# 2 ファイル形式

## 2.1 DAT-FIL-001 MarpMarkdownFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.md` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | CommonMark / Marp Markdown |

### 2.1.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-001-F01` | Marp有効化 | `marp` | `boolean` | 4 | `true` | `true` | 必須 |
| `DAT-FIL-001-F02` | テーマ名 | `theme` | `string` | 1〜50 | `'business-slide'` | `'business-slide'` | 必須 |
| `DAT-FIL-001-F03` | ページ番号 | `paginate` | `boolean` | 4 | `true` | `true` | 必須 |
| `DAT-FIL-001-F04` | サイズ比率 | `size` | `string` | 3〜4 | `'4:3'` または `'16:9'` | `'4:3'` | 必須 |
| `DAT-FIL-001-F05` | ヘッダー | `header` | `string` | 0〜255 | 画像またはテキスト記法 | なし | 任意 |

### 2.1.2 記述例

```markdown
---
marp: true
theme: business-slide
paginate: true
size: 4:3
---

# メインタイトル
## サブタイトル
### DOC-20261104-001
### 所属・作成者名
#### 2026-11-04
```

## 2.2 DAT-FIL-002 PdfOutputFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.pdf` |
| 文字コード | バイナリ |
| 改行コード | LF |
| 構文 | PDF 1.4〜1.7 仕様準拠 |

### 2.2.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-002-F01` | フォント埋め込み | `Font` | `string` | — | TrueType CIDFontType2 | なし | 必須 |
| `DAT-FIL-002-F02` | 背景色指定 | `Background` | `string` | — | 単色DeviceRGB（#ffffff） | なし | 必須 |

### 2.2.2 記述例

バイナリ形式のため記述例は省略する。

## 2.3 DAT-FIL-003 PptxOutputFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.pptx` |
| 文字コード | バイナリ (ZIP圧縮XML) |
| 改行コード | CRLF / LF |
| 構文 | ECMA-376 OpenXML 仕様準拠 |

### 2.3.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-003-F01` | スライドXML | `slide*.xml` | `XML` | — | オブジェクト別シェイプ要素 | なし | 必須 |

### 2.3.2 記述例

バイナリ形式のため記述例は省略する。

## 2.4 DAT-FIL-004 McpConfigFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.json` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | JSON |

### 2.4.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-004-F01` | MCPサーバー定義 | `mcpServers` | `object` | — | サーバー名キーの辞書 | なし | 必須 |
| `DAT-FIL-004-F02` | コマンド | `command` | `string` | 1〜255 | 実行可能コマンド文字列 | なし | 必須 |
| `DAT-FIL-004-F03` | コマンド引数 | `args` | `string[]` | 0〜20 | 文字列配列 | なし | 必須 |

### 2.4.2 記述例

```json
{
  "mcpServers": {
    "marp-slide-mcp": {
      "command": "node",
      "args": ["build/index.js"]
    }
  }
}
```

## 2.5 DAT-FIL-005 AutonomousConfigFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.json` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | JSON |

### 2.5.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-005-F01` | 日報設定 | `daily_report` | `object` | — | スケジュール配列（`07:30`, `11:50`, `18:00`）とテンプレートパス | なし | 必須 |
| `DAT-FIL-005-F02` | 週報設定 | `weekly_report` | `object` | — | 曜日（`WED`）、時刻（`16:00`）、テンプレートパス | なし | 必須 |
| `DAT-FIL-005-F03` | マルチエージェント審査設定 | `multi_agent_gate` | `object` | — | 別エージェント審査強制フラグ、Stage A独立AIレビュー有効フラグ（`enable_ai_stage_a_review`, 既定 `true`）、任意人間PBI承認強制フラグ（`require_human_pbi_approval`, 既定 `false`）、Stage B 最終独立AIレビュー有効フラグ（`enable_ai_stage_b_review`, 既定 `true`）、Stage B 最終再実装リトライ上限（`max_stage_b_review_retry`, 既定 `2`）、Stage B 最終審査ロール（`stage_b_reviewer_role`, 既定 `ROLE-QA`。Stage A→B の `reviewer_role` とは別設定）、および最大リトライ回数 | なし | 必須 |
| `DAT-FIL-005-F04` | 常駐デーモングローバル設定 | `daemon` | `object` | — | グローバル動作ポリシー・カタログ専用（8キー: `poll_interval_seconds`［`5〜3600` 非bool］, `stage_execution_mode`［`'split'`/`'legacy_single'`］, `branch_strategy`［`'local_stacked'`/`'current_branch'`］, `sync_origin_main`［既定 `true`］, `pr_drafts_dir`［相対パスのみ］, `agent_providers`［8プロバイダ定義］, `worker_commands`［カスタム上書き専用既定 `{}`］, `dod_commands`）。**廃止済み重複キー（`github_repo`, `max_concurrent_issues`, `active_agent_provider`, `active_model_name`, `active_thinking_level`, `state_file_path`, `stage_agents`）混入時は `[ERR-VAL-006]` で Fail-Fast 拒否** | なし | 必須 |
| `DAT-FIL-005-F05` | GUIサーバー設定 | `gui_server` | `object` | — | `host`（非空・危険文字/スキームなし、既定 `127.0.0.1`）、`port`（`1〜65535` 厳密整数・非bool、既定 `8787`）、`allowed_origins`（任意。未指定時は `http://{host}:{port}` と `127.0.0.1`↔`localhost` 対を自動導出、明示指定時は尊重）、`token_env_var`（既定 `AUTONOMOUS_GUI_TOKEN`）、`sse_heartbeat_seconds`（既定 `15`）、`github_cache_ttl_seconds`（既定 `30`）、`done_lane_max_items`（`1〜50`、既定 `10`） | なし | 任意 |
| `DAT-FIL-005-F06` | マルチリポジトリ設定配列（唯一正本） | `repositories` | `object[]` | 1〜50 | リポジトリ固有10キー（`repo_id`, `enabled`, `local_rel_path`, `max_concurrent_issues`［`1〜10` 厳密整数、`local_stacked` 時は全有効各 `1`、合算 `1〜10`］, `active_agent_provider`, `model_name`, `thinking_level`［既定 `'default'`］, `env_policy`, `state_file_path`［相対パスのみ］, `stage_agents`［9工程上書き］）の唯一の正本配列（`daemon.*` への重複同期なし） | なし | 必須 |
| `DAT-FIL-005-F07` | 実行環境隔離監視設定 | `sandbox_monitor` | `object` | — | `auto_quarantine_on_escape`（既定 `true`）、`allow_host_local_mode`、`audit_log_max_lines` | なし | 任意 |

### 2.5.2 記述例

```json
{
  "daily_report": {
    "enabled": true,
    "schedules_jst": ["07:30", "11:50", "18:00"],
    "template_path": "docs/templates/tpl_96_daily_report.md",
    "output_dir": "docs/reports/daily"
  },
  "weekly_report": {
    "enabled": true,
    "day_of_week": "WED",
    "time_jst": "16:00",
    "template_path": "docs/templates/tpl_97_weekly_report.md",
    "output_dir": "docs/reports/weekly"
  }
}
```

## 2.6 DAT-FIL-006 AutonomousReportMarkdownFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.md` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | YAML Frontmatter + GitHub Flavored Markdown |

### 2.6.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-006-F01` | レポートID | `report_id` | `string` | 5〜30 | `^DR-\d{8}-(AM\|MD\|PM)$` または `^WR-\d{4}-W\d{2}$` | なし | 必須 |
| `DAT-FIL-006-F02` | レポート種別 | `report_type` | `string` | 5〜6 | `'daily'` または `'weekly'` | なし | 必須 |
| `DAT-FIL-006-F03` | 対象読者ロール | `target_audience` | `string` | 1〜30 | `'ROLE-MAINTAINER'` または `'ROLE-PROJECT-DIRECTOR'` | なし | 必須 |
| `DAT-FIL-006-F04` | メンテナー・マネジメントコメント欄 | `maintainer_feedback` | `string` | 0〜4000 | 日報（`tpl_96_daily_report.md`: `- **メンテナー指示:** 【未記入】`）および週報（`tpl_97_weekly_report.md`: `- **返答・指示メモ:** 【未記入】`）末尾のコメント追記欄（確定済み仕様: ASM-004）。GUI返答時はセクション内限定置換で `GUI経由で記録済み`＋返答行へ更新 | なし | 任意 |
| `DAT-FIL-006-F05` | ローカル公開待機スタック一覧 | `local_stack_rows` | `string` | 0〜16000 | 日報 `### 3.3 ローカル公開待機スタック一覧 (Local Stack Queue)` の8列表（層順・Issue・PBI・`base ← head`・差分規模・DoD結果・Stage B独立レビュー要約・4値公開可否ラベル、空時は中立行 `公開待機なし`） | なし | 任意 |
| `DAT-FIL-006-F06` | 日報時間枠スロット名 | `slot` | `string` | 6〜7 | `'morning'` / `'midday'` / `'evening'`（正本キー。GUI 側では `slot_code` を後方互換フォールバックとしてのみ参照） | なし | 任意（日報必須） |
| `DAT-FIL-006-F07` | 日報スケジュール時刻（JST） | `schedule_time_jst` | `string` | 5〜5 | `HH:MM`（既定正規値: `'07:30'` / `'11:50'` / `'18:00'`。水曜 `16:00` 付随日報は `'18:00'`） | なし | 任意（日報必須） |

### 2.6.2 記述例

```markdown
---
report_id: "DR-20261107-AM"
report_type: "daily"
date: "2026-11-07"
slot: "morning"
schedule_time_jst: "07:30"
target_audience: "ROLE-MAINTAINER"
generated_by: "report-generator-agent"
---
```

## 2.7 DAT-FIL-007 DaemonTelemetryStateFile

> 本ファイル（`docs/reports/daemon_state.json`）、原子的書き込み一時ファイル（`docs/reports/.tmp_*.json`）、および自動生成PRドラフト（`docs/reports/pr_drafts/*.md`）は `.gitignore` 除外対象のランタイム生成物（Git非追跡）であり、クリーンチェックアウト直後の不在状態から実行時に親ディレクトリを含めて自動初期化・生成される。

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.json` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | JSON |

### 2.7.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-007-F02` | 稼働中ワーカーセッション配列 | `active_sessions` | `object[]` | — | セッションID・工程・ロール・プロバイダ・モデル・`thinking_level`・JST開始時刻・環境区分・`pid`（実サブプロセスPIDまたは同一プロセス時は `daemon_pid`）・`daemon_pid`・`worker_pid`（外部サブプロセス時のみ正整数、同一プロセス内は `null`）・`pid_kind`（`'worker_subprocess' \| 'daemon_in_process'`） | `[]` | 任意 |
| `DAT-FIL-007-F03` | 拡張ワーカー実行履歴配列 | `worker_history` | `object[]` | 0〜5000 | 工程（`stage_b_review` を含む）、ロール、プロバイダ、モデル名、`thinking_level`、開始・終了時刻、所要秒数、環境区分、終了コード履歴、および `stage_b_review` 要素の審査結果サマリー（`review_decision`, `must_count`, `human_check_count`, `should_count`, `nits_count`, `review_summary`） | `[]` | 必須 |
| `DAT-FIL-007-F04` | レポート返答履歴辞書 | `report_replies` | `object` | — | レポートIDをキーとする返答ステータス・最終返答時刻・コメント要約配列 | `{}` | 任意 |
| `DAT-FIL-007-F05` | 実行環境隔離監査イベント配列 | `sandbox_events` | `object[]` | 0〜1000 | セッションID、検知種別、健全性ステータス、マスク済み相対証跡ログ、隔離有無 | `[]` | 任意 |
| `DAT-FIL-007-F06` | 人間判断待ち項目配列 | `human_check_items` | `object[]` | 0〜500 | `id`（`HC-{issue}-{seq}`）, `issue_number`, `pbi_id`, `topic`, `options`, `recommendation`, `impact_if_undecided`, `status`（`pending`/`approved`/`rejected`/`resolved`）, `resolved_at_jst` | `[]` | 任意 |
| `DAT-FIL-007-F07` | ローカルスタック台帳配列 | `local_stack` | `LocalStackEntry[]` | 0〜500 | `DAT-TYP-025` 形式の全13フィールド配列 | `[]` | 必須 |
| `DAT-FIL-007-F08` | 直前正常スタック先端ブランチ | `stack_head_branch` | `string` | 0〜200 | 最後に正常昇格したブランチ名 | `""` | 必須 |
| `DAT-FIL-007-F09` | 隔離済みスタックブランチ履歴 | `escalated_stack_branches` | `object[]` | 0〜500 | 失敗・保留・Dropにより非昇格隔離されたブランチ情報配列 | `[]` | 必須 |
| `DAT-FIL-007-F10` | 公開済みスタック履歴配列 | `published_stack_history` | `object[]` | 0〜500 | `{ issue_number, pbi_id, head_branch, published_sha, comment_posted, issue_closed, api_comment_pending, published_at_jst }` 配列 | `[]` | 必須 |
| `DAT-FIL-007-F11` | 処理済みスタック指示台帳配列 | `processed_stack_directives` | `string[]` | 0〜2000 | レポートファイル/ID＋指示種別＋対象＋発生位置に基づく冪等実行済みディレクティブ識別子配列 | `[]` | 必須 |

### 2.7.2 記述例

```json
{
  "completed_issues": [25, 26],
  "in_progress_issues": [31],
  "active_sessions": {
    "stateless-stage_b-issue-31-ROLE-DEV": {
      "repo_id": "N-Y-Public/marp-slide-mcp",
      "issue_number": 31,
      "stage": "stage_b",
      "agent_role": "ROLE-DEV",
      "agent_provider": "antigravity",
      "model_name": "Gemini 3.8",
      "env_type": "local-vm",
      "started_at_jst": "2026-11-29T23:27:00+09:00"
    }
  },
  "sandbox_events": []
}
```

## 2.8 DAT-FIL-008 GuiWebAppManifestFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.json` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | Web App Manifest (JSON) |

### 2.8.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-008-F01` | アプリ正式名称 | `name` | `string` | 1〜80 | 単行文字列 | `'marp-slide-mcp 24H365D 自律開発コックピット'` | 必須 |
| `DAT-FIL-008-F02` | アプリ短縮名称 | `short_name` | `string` | 1〜30 | 単行文字列 | `'24H365D GUI'` | 必須 |
| `DAT-FIL-008-F03` | 起動開始URL | `start_url` | `string` | 1〜50 | `'/'` | `'/'` | 必須 |
| `DAT-FIL-008-F04` | 表示モード | `display` | `string` | 10〜10 | `'standalone'` | `'standalone'` | 必須 |
| `DAT-FIL-008-F05` | アイコン定義配列 | `icons` | `object[]` | 1〜10 | `src`, `sizes`, `type` を含むオブジェクト配列 | なし | 必須 |

### 2.8.2 記述例

```json
{
  "name": "marp-slide-mcp 24H365D 自律開発コックピット",
  "short_name": "24H365D GUI",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#f8fafc",
  "theme_color": "#0f172a",
  "icons": [
    {
      "src": "/icons/app-icon.svg",
      "sizes": "any",
      "type": "image/svg+xml"
    },
    {
      "src": "/icons/app-icon.png",
      "sizes": "64x64",
      "type": "image/png"
    }
  ]
}
```

## 2.9 DAT-FIL-009 DaemonPidLockFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.json` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | JSON |

### 2.9.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-009-F01` | プロセスID | `pid` | `number` | 1〜10 | 1以上の整数 | なし | 必須 |
| `DAT-FIL-009-F02` | 起動JST時刻 | `started_at_jst` | `string` | 25〜25 | ISO8601 JST文字列 | なし | 必須 |
| `DAT-FIL-009-F03` | GUI管理フラグ | `managed_by_gui` | `boolean` | 4〜5 | `true`（GUI起動）または `false`（CLI直接起動） | `true` | 必須 |
| `DAT-FIL-009-F04` | 実行環境モード | `execution_mode` | `string` | 5〜20 | `'host-hybrid' \| 'docker-isolated' \| 'cloud'` | `'host-hybrid'` | 必須 |
| `DAT-FIL-009-F05` | 起動パラメータ記録 | `options` | `object` | — | ホワイトリスト検証済み起動オプション辞書（`agent_provider`, `model_name`, `thinking_level`, `poll_interval_seconds`, `max_concurrent_issues`, `branch_strategy`, `simulate_workers`, `fetch_github`, `github_repo`） | `{}` | 必須 |
| `DAT-FIL-009-F06` | 停止要求JST時刻 | `stop_requested_at_jst` | `string` | 0〜25 | ISO8601 JST文字列または空文字 | `''` | 任意 |

### 2.9.2 記述例

```json
{
  "pid": 12345,
  "started_at_jst": "2026-12-02T09:00:00+09:00",
  "managed_by_gui": true,
  "execution_mode": "host-hybrid",
  "options": {
    "agent_provider": "antigravity",
    "poll_interval_seconds": 30,
    "max_concurrent_issues": 1,
    "simulate_workers": false,
    "fetch_github": true
  },
  "stop_requested_at_jst": ""
}
```

## 2.10 DAT-FIL-010 RawCommandAuditJsonlFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.jsonl` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | JSON Lines（1行1コマンド実行イベント、最大500件自動ローテーション、`.gitignore` 対象） |

### 2.10.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-010-F01` | 連番 | `seq` | `number` | 1〜10 | 1以上の単調増加整数 | なし | 必須 |
| `DAT-FIL-010-F02` | 記録JST時刻 | `timestamp_jst` | `string` | 19〜25 | ISO8601 JST文字列 | なし | 必須 |
| `DAT-FIL-010-F03` | 実行カテゴリ | `category` | `string` | 1〜40 | `'daemon_spawn' \| 'daemon_stop' \| 'worker_stage_a' \| 'worker_review_gate' \| 'worker_stage_b' \| 'dod_command' \| 'git_check' \| 'launcher_spawn'` | なし | 必須 |
| `DAT-FIL-010-F04` | 実行コマンド文字列 | `command_raw` | `string` | 1〜4000 | トークン・ホスト絶対パスマスク済みコマンド文字列 | なし | 必須 |
| `DAT-FIL-010-F05` | 実行状態・終了コード | `status` | `string` | 6〜10 | `'RUNNING' \| 'COMPLETED' \| 'FAILED'`（併記 `returncode`, `duration_ms`, `pid`, `shell_mode`, `cwd_rel`） | `'RUNNING'` | 必須 |
| `DAT-FIL-010-F06` | 生標準出力・標準エラー出力 | `stdout_raw` | `string` | 0〜16384 | 16KB上限切詰・マスク済みの生 `stdout_raw` および `stderr_raw` | `''` | 必須 |

### 2.10.2 記述例

```json
{"seq": 1, "timestamp_jst": "2026-12-08T01:00:00+09:00", "category": "worker_stage_b", "issue_number": 49, "pbi_id": "PBI-046", "session_id": "sess-49-b", "pid": 4120, "shell_mode": true, "command_raw": "\"agy\" --model \"gemini-4-neon\" --effort \"high\"", "argv": [], "cwd_rel": ".", "status": "COMPLETED", "returncode": 0, "duration_ms": 1240, "stdout_raw": "ok", "stderr_raw": ""}
```

## 2.11 DAT-FIL-011 RawConsoleOutputLogFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.log` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | 行指向テキストログ（`[JST時刻][チャネル] マスク済み生出力`、最大1,000行自動ローテーション、`.gitignore` 対象） |

### 2.11.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-011-F01` | 出力JST時刻 | `timestamp_jst` | `string` | 19〜25 | `[YYYY-MM-DDTHH:MM:SS+09:00]` | なし | 必須 |
| `DAT-FIL-011-F02` | 出力元チャネル | `channel` | `string` | 3〜16 | `'daemon' \| 'worker' \| 'dod' \| 'launcher'` | `'daemon'` | 必須 |
| `DAT-FIL-011-F03` | マスク済み生出力行 | `message` | `string` | 0〜4000 | ホスト絶対パス・シークレットをマスク済みの1行テキスト | `''` | 必須 |

### 2.11.2 記述例

```text
[2026-12-08T01:00:00+09:00][daemon] [GUI-DAEMON] デーモンを起動しました (pid=4120)
[2026-12-08T01:00:02+09:00][dod] npm run build -> rc=0
```

## 2.12 DAT-FIL-012 HandoffReportMarkdownFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.md` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | YAML Frontmatter＋Markdown（`docs/templates/tpl_87_handoff_*.md`〜`tpl_93_handoff_*.md` 準拠、配置先 `docs/reports/handoff/PBI-xxx/`、`.gitignore` 対象） |

### 2.12.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-012-F01` | 雛形ID | `template_id` | `string` | 10〜20 | `'TPL-GOV-087'`〜`'TPL-GOV-093'` | なし | 必須 |
| `DAT-FIL-012-F02` | 対象PBI ID | `pbi_id` | `string` | 7〜10 | `PBI-NNN` | なし | 必須 |
| `DAT-FIL-012-F03` | 引き継ぎ元・先工程 | `from_stage` / `to_stage` | `string` | 4〜20 | `A-Plan`, `B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `Stage-B-Review` 等 | なし | 必須 |
| `DAT-FIL-012-F04` | 作成・依頼ロール | `author_role` / `target_role` | `string` | 6〜20 | `ROLE-PM`, `ROLE-ARCH`, `ROLE-DEV`, `ROLE-QA` 等 | なし | 必須 |
| `DAT-FIL-012-F05` | 完了証跡 | `section_1_evidence` | `string` | 1〜16000 | 前工程コミット・更新ファイル・関連ID・ビルド/テスト結果 | なし | 必須 |
| `DAT-FIL-012-F06` | 局所化入力一覧 | `section_2_inputs` | `string` | 1〜16000 | 次工程担当エージェントが読むべき相対パス・行範囲一覧 | なし | 必須 |
| `DAT-FIL-012-F07` | 完了条件・制約 | `section_3_4_criteria` | `string` | 1〜16000 | 次工程の Exit Criteria および Q-09/Docker実行等の制約事項 | なし | 必須 |

### 2.12.2 記述例

```markdown
---
template_id: "TPL-GOV-090"
doc_type: "handoff_report"
pbi_id: "PBI-054"
target_issue: 65
from_stage: "B3-Detail"
to_stage: "B4-Impl"
author_role: "ROLE-ARCH"
target_role: "ROLE-DEV"
status: "ready"
created_at_jst: "2026-12-14T08:00:00+09:00"
---
```

## 2.13 DAT-FIL-013 IssueCompletionCommentMarkdownFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 拡張子 | `.md` |
| 文字コード | UTF-8 |
| 改行コード | LF |
| 構文 | 6章Markdown形式（`docs/templates/tpl_95_issue_completion_comment.md` 準拠、配置先 `docs/reports/pr_drafts/ISSUE_COMMENT_issue_<N>_<PBI>.md`、`.gitignore` 対象） |

### 2.13.1 キーまたは列

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-FIL-013-F01` | 解説章（4項目） | `section_1_explanation` | `string` | 1〜8000 | `## 1. 解説` 配下の `背景`・`作業内容`・`未対応時の影響・実害`・`実施による効果`（平易日本語） | なし | 必須 |
| `DAT-FIL-013-F02` | 関連成果物・公開情報 | `section_2_artifacts` | `string` | 1〜2000 | 関連Issue `#<N>`、関連PBI、関連PR、公開ブランチ、`published_commit_sha` | なし | 必須 |
| `DAT-FIL-013-F03` | 実施内容・変更概要 | `section_3_changes` | `string` | 1〜4000 | `change_summary` および `changed_areas` | なし | 必須 |
| `DAT-FIL-013-F04` | 検証結果・エビデンスサマリー | `section_4_verification` | `string` | 1〜2000 | `build_status`、`test_summary`、`rtm_summary` | なし | 必須 |
| `DAT-FIL-013-F05` | Stage B最終独立レビュー・後続事項 | `section_5_review` | `string` | 1〜2000 | `stage_b_review_decision`、`stage_b_review_counts`、`should_followups` | なし | 必須 |
| `DAT-FIL-013-F06` | セキュリティ・プライバシー確認事項 | `section_6_q09` | `string` | 1〜1000 | `q09_compliance_note`（ホスト固有絶対パス・PII・秘密情報0件確認） | なし | 必須 |
| `DAT-FIL-013-F07` | 未置換プレースホルダ禁止 | `unfilled_placeholders` | `string` | 0 | 実コメント生成時に `{{[A-Z0-9_]+}}` が全章で0件であること（`FN-AUT-146` 検査） | なし | 必須 |

### 2.13.2 記述例

```markdown
## 1. 解説
### 背景
- 背景説明
### 作業内容
- 作業内容説明
### 未対応時の影響・実害
- 未対応時影響説明
### 実施による効果
- 実施効果説明

## 2. 関連成果物・公開情報
- 関連 Issue: #59
- 関連 PBI: `docs/backlog/done/PBI-061_local_squash_merge_publish_and_restack.md`
- 関連 PR: 未作成（オーナーローカルSquashによりmainへ直接公開済み）
- 公開ブランチ: `main`
- 公開コミットSHA: `1234567890abcdef1234567890abcdef12345678`

## 3. 実施内容・変更概要
- 変更種別・実施内容サマリー: Issue #59 の機能実装と検証を完了しました。
- 主な変更対象領域: `scripts/`, `docs/templates/`, `tests/`

## 4. 検証結果・エビデンスサマリー
- ビルド検証 (`npm run build`): PASS
- 自動テスト検証 (`unittest`): PASS
- トレーサビリティ検証 (`verify_rtm.py`): PASS（断絶 0件）

## 5. Stage B 最終独立レビュー・後続事項
- 最終独立レビュー判定 (`ROLE-QA`): PASS
- 4区分指摘件数: MUST=0 / HUMAN-CHECK=0 / SHOULD=0 / NITS=0
- 後続課題・切り出し事項 (`SHOULD`): なし

## 6. セキュリティ・プライバシー確認事項
- Q-09（ホスト固有絶対パス・PII・秘密情報・ハングル非混入）: 確認済み（違反 0件）
```
