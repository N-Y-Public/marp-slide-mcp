---
id: DOC-DD-006
title: データ構造仕様書
doc_type: detail_design
version: 1.25.0
status: Approved
date: 2026-12-25
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - data-structure
  - types
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」で使用される共通データ構造、変数、およびTypeScript型定義の形式仕様を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- 入出力の意味・意図: [[03_external_interface_specification#1 本書の位置づけ|外部I/F仕様書]]、[[02_internal_interface_specification#1 本書の位置づけ|内部I/F仕様書]]
- ファイル構文形式: [[05_file_format_specification#1 本書の位置づけ|ファイル形式仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 初版作成（意味仕様と形式仕様の分離） |
| 1.1.0 | 2026-11-07 | PBI-019 | Stageゲート審査結果構造体（DAT-TYP-008）およびレポートスケジュール構造体（DAT-TYP-009）の追加 |
| 1.2.0 | 2026-11-08 | PBI-020 | 中見出しスライド構造体（DAT-TYP-010）およびNormalSlide拡張（DAT-TYP-003-F09）の追加 |
| 1.3.0 | 2026-11-09 | PBI-022 | 常駐オーケストレーター状態・構成構造体（DAT-TYP-011）の追加 |
| 1.4.0 | 2026-11-29 | PBI-027 | 24H365D運用監視GUIデータ構造（DAT-TYP-012〜DAT-TYP-016）の追加（Approved） |
| 1.5.0 | 2026-11-30 | PBI-027 | フルHD常時監視コックピットUX刷新に伴う `DAT-TYP-012-F07`（総合信号レベル）・`DAT-TYP-012-F08`（要対応レポートインボックス）の追加（Approved） |
| 1.6.0 | 2026-12-02 | PBI-028 | GUIデーモン制御状態（DAT-TYP-017）および起動・停止リクエスト（DAT-TYP-018）の追加（Approved） |
| 1.7.0 | 2026-12-05 | PBI-031 | `DAT-TYP-012-F06`（`sandbox_summary.quarantined_count`）および `DAT-TYP-015-F10`（`auto_quarantine_on_escape=false` 時挙動・セッション任意 `pid`）の更新（Approved） |
| 1.8.0 | 2026-12-07 | PBI-042 | `DAT-TYP-016-F07`（`allow_host_hybrid_mode`）・`DAT-TYP-018-F07`（`stop_daemon_first`）の追加およびGUIサーバー鮮度状態構造体（`DAT-TYP-019 GuiServerHealthStatus`）の追加（Approved） |
| 1.9.0 | 2026-12-07 | PBI-043 | `DAT-TYP-013-F13`（`thinking_level`）、`DAT-TYP-016-F06`・`DAT-TYP-017-F07/F08`（プロバイダ別モデル・思考レベルカタログ）、および `DAT-TYP-018-F08/F09`（`model_name`, `thinking_level`）の追加（Approved） |
| 1.10.0 | 2026-12-07 | PBI-044 | `DAT-TYP-001-F01`（`filenamePrefix`）の値域・書式を日本語識別子互換の安全文字集合へ統一（Approved） |
| 1.11.0 | 2026-12-08 | PBI-046 | 生データ統合スナップショット構造体（`DAT-TYP-020`）および7軸真実性クロスチェック項目構造体（`DAT-TYP-021`）を追加（Approved） |
| 1.12.0 | 2026-12-09 | PBI-049 | 監視GUIサーバー設定構造体へ完了レーン最大表示件数 `DAT-TYP-016-F08`（`done_lane_max_items`）を追加（Approved） |
| 1.13.0 | 2026-12-10 | PBI-051 | `DAT-TYP-011` へ `DAT-TYP-011-F08`（`human_check_items`）を追加し、独立AIレビュー解析結果構造体 `DAT-TYP-022 IndependentReviewResult` を追加（Approved） |
| 1.14.0 | 2026-12-13 | PBI-052 | `DAT-TYP-022-F02` を審査工程別の観点数（6または7）へ拡張し、保留状態名 `STAGE_B_REVIEW_ESCALATED` / `STAGE_B_REVIEW_REJECTED_SKIPPED` を `DAT-TYP-011` へ追記（Approved） |
| 1.15.0 | 2026-12-13 | PBI-052 | GUIスナップショット `DAT-TYP-012`（`F03`, `F09`）へ保留 `HUMAN-CHECK` 集約を追加し、工程カード `DAT-TYP-013`（`F07`, `F14`〜`F16`）へ `stage_b_review` および最終レビュー状態・サマリーを追加（Approved） |
| 1.16.0 | 2026-12-14 | PBI-055 | `DAT-TYP-016`（`F06`, `F09`）へ `stage_agents`・`recommended_hybrid_preset`・`standard_workflow_stages` を追記し、工程別エージェント上書き構造体 `DAT-TYP-023 StageAgentOverride` を追加（Approved） |
| 1.17.0 | 2026-12-15 | PBI-058 | `DAT-TYP-011` へ `pending_pbi_approvals`・`PBI_APPROVAL_PENDING`・`STAGE_B_SPLIT_FAILED_SKIPPED`・`STAGE_B_TEST_FAILED_SKIPPED` を追記し、`DAT-TYP-024 HandoffValidationResult` を追加（Approved） |
| 1.18.0 | 2026-12-16 | PBI-060 | `DAT-TYP-011` へ `local_stack`・`stack_head_branch`・`escalated_stack_branches`（`DAT-TYP-011-F10`〜`F12`）および `STACK_BRANCH_FAILED_SKIPPED` 状態を追記し、`DAT-TYP-025 LocalStackEntry` を追加（Approved） |
| 1.19.0 | 2026-12-17 | PBI-061 | `DAT-TYP-011` へ `published_stack_history`（`DAT-TYP-011-F13`）を追記し、`DAT-TYP-025` へ解消済み過去実績 `resolved_human_checks`（`DAT-TYP-025-F13`）を追加（Approved） |
| 1.20.0 | 2026-12-18 | PBI-062 | `DAT-TYP-011` へ非同期スタック指示キュー・処理済み冪等台帳フィールド（`DAT-TYP-011-F14`）を追記し、`DAT-TYP-025` へ `dod_summary`（`DAT-TYP-025-F14`）を追加（Approved） |
| 1.21.0 | 2026-12-19 | PBI-063 | `DAT-TYP-016` へ `daemon`（`DAT-TYP-016-F10`：`branch_strategy`, `poll_interval_seconds`, `max_concurrent_issues`）を追加し、`DAT-TYP-016-F06`・`DAT-TYP-018-F03` のリポジトリ単位制約および全有効リポジトリ合算物理上限（`1〜10`）を追記（Approved） |
| 1.22.0 | 2026-12-19 | PBI-064 | `DAT-TYP-012` へ `local_stack`（`DAT-TYP-012-F10`）を追加し、ローカルスタックDiff・レビュー応答構造体（`DAT-TYP-026 LocalStackDiffResponse`）およびスタック操作実行結果構造体（`DAT-TYP-027 LocalStackActionResult`）を追加（Approved） |
| 1.23.0 | 2026-12-19 | PBI-066 | `DAT-TYP-017-F07`/`F08`（`override_mode: 'ssot_config'`・`stage_agents_enabled`・`stage_agents_preflight`）を更新し、`DAT-TYP-018`（`F01`/`F08`/`F09`）へ起動API上の廃止・受信時 `ERR-VAL-006` 拒否仕様を明記（Approved） |
| 1.24.0 | 2026-12-21 | PBI-070 | `DAT-TYP-016`（`F01`, `F02`, `F04`, `F05`, `F10`）を責務分離型SSOT契約へ同期し、`daemon` 配下から廃止済み重複6キーを除去、`host`/`sse_heartbeat_seconds` の物理名および `port`/`allowed_origins` 自動導出仕様を整合（Approved） |
| 1.25.0 | 2026-12-25 | PBI-081 | `DAT-TYP-012-F06`（`stale_session_count`/`quarantined_stale_count`/`orphan_lock_count`）、`DAT-TYP-013-F17`/`F18`（`is_stale`/`stale_reason`）、`DAT-TYP-015-F11`〜`F14`（PID生存・スタール判定）、および `DAT-TYP-028 InProgressLockEntry` を追加（Approved） |

# 2 データ構造

## 2.1 DAT-TYP-001 SlideDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.1.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-001-F01` | ファイル識別子 | `filenamePrefix` | `string` | 1〜100 | `^[\p{L}\p{N}_-]+$`（Windows予約デバイス名不可） | `'slide'` | 任意 |
| `DAT-TYP-001-F02` | スライドサイズ | `size` | `string` | 3〜4 | `'4:3'` または `'16:9'` | `'4:3'` | 任意 |
| `DAT-TYP-001-F03` | プライマリカラー | `themeColor` | `string` | 7 | `^#[0-9a-fA-F]{6}$` | `'#1f497d'` | 任意 |
| `DAT-TYP-001-F04` | ロゴ画像パス | `logoPath` | `string` | 1〜255 | 相対パス | なし | 任意 |
| `DAT-TYP-001-F05` | 表紙バナー画像 | `banner` | `string` | 1〜255 | `'none'` またはパス | なし | 任意 |
| `DAT-TYP-001-F06` | 表紙スライド | `titleSlide` | `TitleSlide` | 1 | [[#2.2 DAT-TYP-002 TitleSlide|DAT-TYP-002]] | なし | 必須 |
| `DAT-TYP-001-F07` | 通常スライド配列 | `normalSlides` | `NormalSlide[]` | 0〜200 | [[#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003]] の配列 | `[]` | 必須 |

## 2.2 DAT-TYP-002 TitleSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.2.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-002-F01` | メインタイトル | `mainTitle` | `string` | 1〜100 | 改行可 | なし | 必須 |
| `DAT-TYP-002-F02` | サブタイトル | `subTitle` | `string` | 1〜150 | 改行可 | なし | 必須 |
| `DAT-TYP-002-F03` | 図書番号 | `bookNo` | `string` | 1〜50 | `^[A-Za-z0-9_-]+$` | なし | 必須 |
| `DAT-TYP-002-F04` | 作成者所属 | `author` | `string` | 1〜100 | 個人実名禁止 | なし | 必須 |
| `DAT-TYP-002-F05` | 作成日 | `date` | `string` | 10 | `^\d{4}-\d{2}-\d{2}$` | 現在日 | 任意 |
| `DAT-TYP-002-F06` | コピーライト | `copyright` | `string` | 1〜100 | 単行文字列 | `'© 2026 N-Y-Public'` | 任意 |
| `DAT-TYP-002-F07` | 機密指定表記 | `confidentiality` | `string` | 1〜50 | `'CONFIDENTIAL'` または任意文字列 | `'CONFIDENTIAL'` | 任意 |

## 2.3 DAT-TYP-003 NormalSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.3.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-003-F01` | スライドタイトル | `pageTitle` | `string` | 1〜60 | 単行文字列 | なし | 必須 |
| `DAT-TYP-003-F02` | 主張メッセージ | `claim` | `string` | 0〜250 | 1スライド1メッセージ | なし | 任意 |
| `DAT-TYP-003-F03` | 図表タイトル | `chartTitle` | `string` | 0〜60 | 単行文字列 | なし | 任意 |
| `DAT-TYP-003-F04` | 本文Markdown | `bodyContent` | `string` | 0〜2000 | Markdownテキスト | なし | 任意 |
| `DAT-TYP-003-F05` | 2段組構造 | `twoColumns` | `TwoColumns` | 1 | [[#2.4 DAT-TYP-004 TwoColumns|DAT-TYP-004]] | なし | 任意 |
| `DAT-TYP-003-F06` | 画像並列配列 | `imageGrid` | `ImageGridItem[]` | 2〜4 | [[#2.5 DAT-TYP-005 ImageGridItem|DAT-TYP-005]] の配列 | なし | 任意 |
| `DAT-TYP-003-F07` | 出典・脚注 | `source` | `string` | 0〜100 | 単行文字列 | なし | 任意 |
| `DAT-TYP-003-F08` | スタイルクラス群 | `classes` | `string[]` | 0〜10 | 登録済みクラス名配列 | `[]` | 任意 |
| `DAT-TYP-003-F09` | 中見出し構造 | `sectionDivider` | `SectionDivider` | 1 | [[#2.10 DAT-TYP-010 SectionDivider|DAT-TYP-010]] | なし | 任意 |

## 2.4 DAT-TYP-004 TwoColumns

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.4.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-004-F01` | 左カラム内容 | `leftContent` | `string` | 1〜1000 | Markdownテキスト | なし | 必須 |
| `DAT-TYP-004-F02` | 右カラム内容 | `rightContent` | `string` | 1〜1000 | Markdownテキスト | なし | 必須 |

## 2.5 DAT-TYP-005 ImageGridItem

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.5.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-005-F01` | 画像パス | `imagePath` | `string` | 1〜255 | ファイル相対パスまたはURL | なし | 必須 |
| `DAT-TYP-005-F02` | キャプション | `caption` | `string` | 0〜100 | 太字キャプション文字列 | なし | 任意 |
| `DAT-TYP-005-F03` | 代替テキスト | `alt` | `string` | 0〜100 | アクセシビリティテキスト | なし | 任意 |

## 2.6 DAT-TYP-006 DeckSettings

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.6.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-006-F01` | スライドサイズ | `size` | `string` | 3〜4 | `'4:3'` または `'16:9'` | なし | 任意 |
| `DAT-TYP-006-F02` | プライマリカラー | `themeColor` | `string` | 7 | `^#[0-9a-fA-F]{6}$` | なし | 任意 |
| `DAT-TYP-006-F03` | ロゴ画像パス | `logoPath` | `string` | 1〜255 | 相対パス | なし | 任意 |
| `DAT-TYP-006-F04` | 表紙バナー画像 | `banner` | `string` | 1〜255 | `'none'` またはパス | なし | 任意 |

## 2.7 DAT-TYP-007 McpToolResponse

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.7.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-007-F01` | コンテンツ配列 | `content` | `object[]` | 1〜10 | `{ type: 'text', text: string }` | なし | 必須 |
| `DAT-TYP-007-F02` | エラーフラグ | `isError` | `boolean` | 1 | `true` または `false` | `false` | 任意 |

## 2.8 DAT-TYP-008 StageGateReviewResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_dev_loop.py` |

### 2.8.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-008-F01` | 対象PBI識別子 | `pbi_id` | `string` | 7 | `^PBI-\d{3}$` | なし | 必須 |
| `DAT-TYP-008-F02` | 起票エージェントID | `drafter_agent_id` | `string` | 1〜60 | `'pbi-drafter-agent'` または `'ROLE-PM'` | なし | 必須 |
| `DAT-TYP-008-F03` | 審査エージェントID | `reviewer_agent_id` | `string` | 1〜60 | `drafter_agent_id` と異なる識別子 | なし | 必須 |
| `DAT-TYP-008-F04` | ゲート判定結果 | `decision` | `string` | 4〜8 | `'PASS'` `'REJECT'` `'ESCALATE'` | なし | 必須 |
| `DAT-TYP-008-F05` | 違反・指摘一覧 | `violations` | `string[]` | 0〜50 | 指摘メッセージ文字列配列 | `[]` | 必須 |

## 2.9 DAT-TYP-009 ReportScheduleConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/generate_reports.py` |

### 2.9.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-009-F01` | 日報配信時刻配列 | `daily_schedules_jst` | `string[]` | 3 | `['07:30', '11:50', '18:00']` | `['07:30', '11:50', '18:00']` | 必須 |
| `DAT-TYP-009-F02` | 週報配信曜日 | `weekly_day_of_week` | `string` | 3 | `'WED'` | `'WED'` | 必須 |
| `DAT-TYP-009-F03` | 週報配信時刻 | `weekly_time_jst` | `string` | 5 | `'16:00'` | `'16:00'` | 必須 |

## 2.10 DAT-TYP-010 SectionDivider

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `src/index.ts` |

### 2.10.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-010-F01` | パターン種別 | `pattern` | `string` | 10〜30 | `'title-only' \| 'title-and-pages' \| 'all-chapters' \| 'all-chapters-and-pages'` | なし | 必須 |
| `DAT-TYP-010-F02` | 章タイトル | `chapterTitle` | `string` | 1〜100 | 単行文字列 | なし | 必須 |
| `DAT-TYP-010-F03` | 当該章ページ配列 | `chapterPages` | `SectionPageItem[]` | 0〜30 | `{ title: string; pageNumber?: number }[]` | `[]` | 任意 |
| `DAT-TYP-010-F04` | 全章タイトル配列 | `allChapters` | `string[]` | 0〜20 | 章タイトル配列 | `[]` | 任意 |
| `DAT-TYP-010-F05` | カレント章インデックス | `currentChapterIndex` | `number` | 1〜2 | 0以上の整数 | なし | 任意 |

## 2.11 DAT-TYP-011 DaemonStateConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_daemon.py` |

### 2.11.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-011-F01` | 完了済みIssue配列 | `completed_issues` | `number[]` | 0〜1000 | 正の整数の配列 | `[]` | 必須 |
| `DAT-TYP-011-F02` | 保留Issue配列 | `escalated_issues` | `number[]` | 0〜1000 | 正の整数の配列（保留理由の状態名として `STAGE_B_REVIEW_ESCALATED` / `STAGE_B_REVIEW_REJECTED_SKIPPED` を Stage B 最終審査で使用する） | `[]` | 必須 |
| `DAT-TYP-011-F03` | 発行済みレポート識別子配列 | `emitted_reports` | `string[]` | 0〜5000 | `YYYY-MM-DD_{slot}` または `YYYY-Wnn_weekly` | `[]` | 必須 |
| `DAT-TYP-011-F04` | 優先Issue順序配列 | `priority_order` | `number[]` | 0〜100 | 正の整数の配列 | `[]` | 任意 |
| `DAT-TYP-011-F05` | 生成PRドラフト配列 | `generated_prs` | `string[]` | 0〜1000 | 相対ファイルパスの配列 | `[]` | 任意 |
| `DAT-TYP-011-F06` | 進行中Issue配列 | `in_progress_issues` | `number[]` | 0〜10 | 現在着手中のIssue番号の配列 | `[]` | 任意 |
| `DAT-TYP-011-F07` | 最大同時並行Issue数 | `max_concurrent_issues` | `number` | 1〜2 | 1以上の整数 | `1` | 必須 |
| `DAT-TYP-011-F08` | 人間判断待ち項目配列 | `human_check_items` | `object[]` | 0〜500 | `{ id, issue_number, pbi_id, topic, options, recommendation, impact_if_undecided, status }` | `[]` | 任意 |
| `DAT-TYP-011-F09` | 承認待ちPBI対応表 | `pending_pbi_approvals` | `object` | — | Issue番号文字列をキー・`PBI-NNN` を値とする人間承認待機マップ（`PBI_APPROVAL_PENDING` / `STAGE_B_SPLIT_FAILED_SKIPPED` / `STAGE_B_TEST_FAILED_SKIPPED` / `STACK_BRANCH_FAILED_SKIPPED` 状態遷移連動） | `{}` | 任意 |
| `DAT-TYP-011-F10` | ローカルスタック台帳配列 | `local_stack` | `LocalStackEntry[]` | 0〜500 | `DAT-TYP-025` 形式のStacked Branch管理エントリ配列 | `[]` | 必須 |
| `DAT-TYP-011-F11` | 直前正常スタック先端ブランチ | `stack_head_branch` | `string` | 0〜200 | 最後に正常昇格したブランチ名（空時は `""`） | `""` | 必須 |
| `DAT-TYP-011-F12` | 隔離済みスタックブランチ履歴 | `escalated_stack_branches` | `object[]` | 0〜500 | `{ issue_number, head_branch, base_branch, reason, isolated_at_jst }` オブジェクト配列 | `[]` | 必須 |
| `DAT-TYP-011-F13` | 公開済みスタック履歴配列 | `published_stack_history` | `object[]` | 0〜500 | `{ issue_number, pbi_id, head_branch, published_sha, comment_posted, issue_closed, api_comment_pending, published_at_jst }` オブジェクト配列 | `[]` | 必須 |
| `DAT-TYP-011-F14` | 非同期スタック指示・処理済み台帳 | `processed_stack_directives` | `string[]` | 0〜2000 | `pending_stack_directives`, `restack_requests`, `drop_stack_targets`, `resolved_hc_ids`, およびレポート単位重複実行防止識別子配列 `processed_stack_directives` | `[]` | 必須 |
| `DAT-TYP-011-F15` | 保留理由・解除条件マップ | `pending_escalations` | `object` | — | Issue番号文字列をキー・`{ reason_type: 'assumption'\|'human_check'\|'mixed'\|'non_releasable', required_ids: string[], outcome_status: string, requested_at_jst: string }` を値とするマップ（未存在時は `{}` 正規化） | `{}` | 必須 |

## 2.12 DAT-TYP-012 MultiRepoDashboardOverview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.12.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-012-F01` | 選択中リポジトリ識別子 | `selected_repo_id` | `string` | 1〜100 | `'ALL'` または `'owner/repo'` | `'ALL'` | 必須 |
| `DAT-TYP-012-F02` | デーモン稼働状態 | `daemon_status` | `object` | — | 稼働中フラグ、現在サイクル番号、ポーリング間隔秒数、JST最終更新時刻 | なし | 必須 |
| `DAT-TYP-012-F03` | 集計KPIサマリー | `kpi_summary` | `object` | — | 残存Open Issue数、稼働中ワーカー数、Open PR数、確認待ち件数（`daemon_state.json` ライブ未決ユニーク件数 `len(get_live_pending_decisions(state))` のみ。日報テキストスキャン廃止）、境界異常件数 | なし | 必須 |
| `DAT-TYP-012-F04` | 登録リポジトリ要約配列 | `repositories` | `object[]` | 1〜50 | リポジトリID、有効フラグ、並行上限、現在進行数、環境健全性 | なし | 必須 |
| `DAT-TYP-012-F05` | Issue工程カード配列 | `issue_cards` | `IssuePipelineCard[]` | 0〜500 | `DAT-TYP-013` 形式のIssueカード配列 | `[]` | 必須 |
| `DAT-TYP-012-F06` | 環境健全性サマリー | `sandbox_summary` | `object` | — | 正常件数、注意件数、`ESCAPE_DETECTED` 検知件数、後方互換 `quarantined_count`（隔離済み件数）、`stale_session_count`（既定回収対象スタール件数）、`quarantined_stale_count`（隔離済み/非 `RUNNING` 死亡PID件数）、`orphan_lock_count`（`stale_reason == "no_active_session"` 件数） | なし | 必須 |
| `DAT-TYP-012-F07` | 総合信号レベル | `global_signal_level` | `string` | 9〜15 | `'ALL_CLEAR' \| 'ACTION_REQUIRED' \| 'ESCAPE_ALERT'`（`escape_count > 0`→赤、`live_pending` 非空→アンバー、それ以外→緑） | `'ALL_CLEAR'` | 必須 |
| `DAT-TYP-012-F08` | 要対応レポートインボックス配列 | `pending_reports_inbox` | `object[]` | 0〜20 | 未返答の日報・週報および要判断エスカレーション要約配列（`report_id`, `slot_label`, `escalation_count`, `reply_status`） | `[]` | 必須 |
| `DAT-TYP-012-F09` | 保留HUMAN-CHECK一覧 | `pending_human_checks` | `object[]` | 0〜50 | `get_pending_human_checks(state)` により `human_check_items` と `local_stack[].human_checks` を統合・`approved_ids \| resolved_hc_ids` 除外・重複排除した要約配列（`id`, `issue_number`, `pbi_id`, `topic`, `recommendation`, `status`） | `[]` | 任意 |
| `DAT-TYP-012-F10` | ローカル公開待機スタック一覧 | `local_stack` | `object[]` | 0〜200 | `DAT-TYP-025` 準拠の層順要素へ `layer_number`, `publishable`, `diff_stat` を付与したマスク済み配列 | `[]` | 任意 |

## 2.13 DAT-TYP-013 IssuePipelineCard

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.13.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-013-F01` | リポジトリ識別子 | `repo_id` | `string` | 1〜100 | `'owner/repo'` 形式 | なし | 必須 |
| `DAT-TYP-013-F02` | Issue番号 | `issue_number` | `number` | 1〜8 | 1以上の整数 | なし | 必須 |
| `DAT-TYP-013-F03` | Issueタイトル | `title` | `string` | 1〜300 | 単行文字列 | なし | 必須 |
| `DAT-TYP-013-F04` | ラベル配列 | `labels` | `string[]` | 0〜20 | GitHubラベル文字列配列 | `[]` | 必須 |
| `DAT-TYP-013-F05` | 関連PR番号 | `pr_number` | `number` | 1〜8 | 1以上の整数または `null` | `null` | 任意 |
| `DAT-TYP-013-F06` | 関連PR状態 | `pr_state` | `string` | 0〜20 | `'draft' \| 'open' \| 'merged' \| 'closed' \| 'none'` | `'none'` | 必須 |
| `DAT-TYP-013-F07` | 現在工程 | `current_stage` | `string` | 3〜20 | `'open_queue' \| 'stage_a' \| 'review_gate' \| 'stage_b' \| 'dod' \| 'stage_b_review' \| 'dod_pr' \| 'escalated' \| 'completed'` | `'open_queue'` | 必須 |
| `DAT-TYP-013-F08` | 工程ステータス | `stage_status` | `string` | 2〜20 | `'waiting' \| 'running' \| 'reviewing' \| 'passed' \| 'escalated' \| 'failed'` | `'waiting'` | 必須 |
| `DAT-TYP-013-F09` | 担当エージェントロール | `agent_role` | `string` | 0〜30 | `'ROLE-PM' \| 'ROLE-ARCH' \| 'ROLE-DEV' \| 'ROLE-QA' \| ''` | `''` | 任意 |
| `DAT-TYP-013-F10` | 使用プロバイダ | `agent_provider` | `string` | 0〜40 | `'antigravity' \| 'claude-code' \| 'github-copilot' \| 'local-llm' \| 'custom' \| ''` | `''` | 任意 |
| `DAT-TYP-013-F11` | 使用モデル名 | `model_name` | `string` | 0〜80 | モデル識別文字列または表示名（例: `'Gemini 4 Neon'`） | `''` | 任意 |
| `DAT-TYP-013-F12` | JST開始時刻・経過秒数 | `started_at_jst_and_elapsed` | `object` | — | `started_at_jst`（ISO8601 JST文字列）および `elapsed_seconds`（0以上の整数） | なし | 任意 |
| `DAT-TYP-013-F13` | 使用思考レベル | `thinking_level` | `string` | 0〜16 | `'default' \| 'low' \| 'medium' \| 'high' \| 'xhigh' \| 'max'` | `'default'` | 任意 |
| `DAT-TYP-013-F14` | Stage B最終レビュー状態 | `stage_b_review_status` | `string` | 0〜40 | `'' \| 'STAGE_B_REVIEW_ESCALATED' \| 'STAGE_B_REVIEW_REJECTED_SKIPPED'` | `''` | 任意 |
| `DAT-TYP-013-F15` | カード表示用ステータス文字列 | `display_status` | `string` | 0〜30 | `'最終審査中' \| '審査中' \| '実行中' \| '要判断' \| '隔離' \| '保留・隔離' \| 'PR準備済' \| '完了' \| ''` | `''` | 任意 |
| `DAT-TYP-013-F16` | Stage B最終レビュー要約 | `stage_b_review_summary` | `object \| null` | — | `decision`, `must_count`, `human_check_count`, `should_count`, `nits_count`, `summary`, `outcome_status` を含む要約辞書または `null` | `null` | 任意 |
| `DAT-TYP-013-F17` | スタール判定フラグ | `is_stale` | `boolean` | — | 対象Issueにプロセス不在/無効PIDセッションまたは孤立進行中ロックが紐づく場合 `true` | `false` | 任意 |
| `DAT-TYP-013-F18` | スタール判定理由 | `stale_reason` | `string` | 0〜30 | `'' \| 'pid_not_alive' \| 'invalid_pid' \| 'no_active_session' \| 'quarantined_only'` | `''` | 任意 |

## 2.14 DAT-TYP-014 ReportSummaryAndReply

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.14.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-014-F01` | レポートID | `report_id` | `string` | 5〜30 | `^DR-\d{8}-(AM\|MD\|PM)$` または `^WR-\d{4}-W\d{2}$` | なし | 必須 |
| `DAT-TYP-014-F02` | レポート種別 | `report_type` | `string` | 5〜6 | `'daily' \| 'weekly'` | なし | 必須 |
| `DAT-TYP-014-F03` | 対象日付または週 | `date_or_week` | `string` | 8〜20 | `YYYY-MM-DD` または `YYYY-Wnn` | なし | 必須 |
| `DAT-TYP-014-F04` | 時間枠ラベル | `slot_label` | `string` | 1〜30 | `'朝刊 07:30 JST'`・`'昼刊 11:50 JST'`・`'夕刊 18:00 JST'`・`'週報 水曜16:00'` | なし | 必須 |
| `DAT-TYP-014-F05` | 相対ファイルパス | `file_rel_path` | `string` | 1〜200 | `docs/reports/` 配下のリポジトリ相対パス | なし | 必須 |
| `DAT-TYP-014-F06` | 返答状態 | `reply_status` | `string` | 4〜20 | `'pending_decision' \| 'replied' \| 'acknowledged'`（`has_reply`→`replied`、記載確定ID∩`live_pending` 非空→`pending_decision`、それ以外→`acknowledged` の純粋導出） | `'acknowledged'` | 必須 |
| `DAT-TYP-014-F07` | 要判断エスカレーション件数 | `escalation_count` | `number` | 1〜4 | 記載確定ID（`mentioned_hc_ids`/`mentioned_asm_ids`/`mentioned_pbi_ids`）のうち `live_pending` に現在も存在する件数（0以上の整数） | `0` | 必須 |
| `DAT-TYP-014-F08` | レポートMarkdown本文 | `markdown_body` | `string` | 0〜200000 | UTF-8 Markdown全文 | `''` | 任意 |
| `DAT-TYP-014-F09` | 返答コメントと適用指示タグ | `reply_payload` | `object` | — | `comment_text`、`directives[]`（全6タグ）、6キー `synced_state`（`approved_ids`, `rejected_ids`, `priority_order`, `restack_requests`, `drop_stack_targets`, `resolved_hc_ids`） | なし | 任意 |
| `DAT-TYP-014-F10` | 別経路全解消フラグ | `resolved_elsewhere` | `boolean` | — | 返答未記入かつ確定ID非空で全記載案件が SSOT 上で解消済みのとき `true` | `false` | 任意 |

## 2.15 DAT-TYP-015 EnvironmentSandboxStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/sandbox_monitor.py` |

### 2.15.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-015-F01` | ワーカーセッションID | `session_id` | `string` | 1〜120 | 一意のワーカーセッション識別子 | なし | 必須 |
| `DAT-TYP-015-F02` | リポジトリ識別子 | `repo_id` | `string` | 1〜100 | `'owner/repo'` 形式 | なし | 必須 |
| `DAT-TYP-015-F03` | 対象Issue番号 | `issue_number` | `number` | 1〜8 | 1以上の整数 | なし | 必須 |
| `DAT-TYP-015-F04` | エージェントロールとモデル | `agent_and_model` | `string` | 1〜100 | ロールIDとプロバイダ・モデル名 | なし | 必須 |
| `DAT-TYP-015-F05` | 実行環境区分 | `env_type` | `string` | 5〜8 | `'local' \| 'local-vm' \| 'cloud'` | `'local-vm'` | 必須 |
| `DAT-TYP-015-F06` | 稼働状態 | `runtime_state` | `string` | 4〜15 | `'RUNNING' \| 'IDLE' \| 'QUARANTINED' \| 'STOPPED'` | `'IDLE'` | 必須 |
| `DAT-TYP-015-F07` | マスク済み相対Worktreeパス | `worktree_rel_path` | `string` | 1〜200 | `./` 起点の相対パス（ホスト絶対パス除外） | なし | 必須 |
| `DAT-TYP-015-F08` | 健全性ステータス | `health_status` | `string` | 2〜16 | `'OK' \| 'WARNING' \| 'ESCAPE_DETECTED'` | `'OK'` | 必須 |
| `DAT-TYP-015-F09` | 4層境界検査結果 | `boundary_checks` | `object` | — | `worktree_containment`, `docker_isolation`, `command_safety`, `identity_gate` の各検査状態 | なし | 必須 |
| `DAT-TYP-015-F10` | 証跡ログ・隔離フラグ | `escape_events_and_quarantined` | `object` | — | JSTタイムスタンプ付き証跡ログ配列（ホストパス・PIIマスク済み）、`quarantined` 真偽値（`auto_quarantine_on_escape=false` 時は `false`）、および `active_sessions` 任意 `pid` フィールド | なし | 必須 |
| `DAT-TYP-015-F11` | 生存判定用PID | `pid` | `number \| null` | 1〜10 | `resolve_session_liveness_pid` による正整数PIDまたは `null` | `null` | 任意 |
| `DAT-TYP-015-F12` | プロセス生存フラグ | `is_pid_alive` | `boolean` | — | `daemon-control-plane` 擬似行は `true`、実セッションは `is_pid_alive(pid)` の結果（`pid is None` は `false`） | `false` | 任意 |
| `DAT-TYP-015-F13` | スタール表示フラグ | `is_stale` | `boolean` | — | `daemon-control-plane` 以外で `is_pid_alive == false` の場合 `true` | `false` | 任意 |
| `DAT-TYP-015-F14` | 既定回収対象フラグ・理由 | `cleanable_by_default` | `boolean` | — | 非隔離 `RUNNING` かつ `is_stale == true` の場合 `true`（併せて `stale_reason`: `'' \| 'pid_not_alive' \| 'invalid_pid'` を付与） | `false` | 任意 |

## 2.16 DAT-TYP-016 GuiServerConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.16.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-016-F01` | バインドアドレス | `host` | `string` | 1〜253 | 非空・空白/制御/危険文字/`://` なし（既定 `127.0.0.1`） | `'127.0.0.1'` | 必須 |
| `DAT-TYP-016-F02` | リッスンポート | `port` | `number` | 1〜5 | 厳密整数 `1`〜`65535`（既定 `8787`。`create_gui_http_server` 直接呼出時のみ `0` 許可） | `8787` | 必須 |
| `DAT-TYP-016-F03` | トークン認証有効フラグ | `auth_token_enabled` | `boolean` | 4〜5 | 環境変数 `AUTONOMOUS_GUI_TOKEN` 設定時に `true` | `false` | 必須 |
| `DAT-TYP-016-F04` | 許可Origin一覧 | `allowed_origins` | `string[]` | 1〜20 | 明示指定時は配列値を尊重、未指定/`null` 時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出 | 自動導出 | 任意 |
| `DAT-TYP-016-F05` | SSEハートビート秒数 | `sse_heartbeat_seconds` | `number` | 1〜3 | `5`〜`60` 秒 | `15` | 必須 |
| `DAT-TYP-016-F06` | 監視対象リポジトリ設定配列 | `repositories` | `object[]` | 1〜50 | `owner/repo`・`max_concurrent_issues`（`1〜10` 整数、`branch_strategy == 'local_stacked'` 時は全有効リポジトリ各 `1`、`current_branch` 時は各 `1〜10`、かつ全有効リポジトリ合算 `1〜10`）・プロバイダ・`model_name`・`thinking_level`・環境ポリシー・任意の工程別 `stage_agents`（[[#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]]）一覧（`GET /api/v1/config` では `agent_providers_catalog` を併せて返却） | なし | 必須 |
| `DAT-TYP-016-F07` | 脱獄自動隔離ポリシー | `sandbox_policy` | `object` | — | `auto_quarantine_on_escape`（既定 `true`）、`allow_host_local_mode`（既定 `false`）、`allow_host_hybrid_mode`（既定 `true`） | なし | 必須 |
| `DAT-TYP-016-F08` | 完了レーン最大表示件数 | `done_lane_max_items` | `number` | 1〜2 | `1`〜`50` の整数 | `10` | 任意 |
| `DAT-TYP-016-F09` | 推奨ハイブリッドプリセット・工程定義 | `recommended_hybrid_preset` | `object` | — | `HC-55-02` 案A準拠の9工程推奨設定マップおよび `standard_workflow_stages` 配列 | `{}` | 任意 |
| `DAT-TYP-016-F10` | デーモングローバル設定サマリー | `daemon` | `object` | — | `branch_strategy`（`'local_stacked' \| 'current_branch'`）、`poll_interval_seconds`（`5〜3600`）、`stage_execution_mode`（`'split' \| 'legacy_single'`）、`sync_origin_main`（`boolean`）、`total_enabled_concurrency`（全有効合算）、`max_total_concurrent_issues`（`10`）。廃止済み重複6キー（`github_repo`, `max_concurrent_issues`, `active_agent_provider`, `active_model_name`, `active_thinking_level`, `state_file_path`）および `stage_agents` は保持・返却しない（`repositories[]` が唯一の正本） | `{}` | 任意 |

## 2.17 DAT-TYP-017 DaemonControlStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/daemon_process_manager.py` |

### 2.17.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-017-F01` | 稼働中フラグ | `running` | `boolean` | 4〜5 | `true` または `false` | `false` | 必須 |
| `DAT-TYP-017-F02` | デーモン状態コード | `state` | `string` | 7〜8 | `'RUNNING' \| 'STOPPING' \| 'STOPPED'` | `'STOPPED'` | 必須 |
| `DAT-TYP-017-F03` | プロセスID | `pid` | `number` | 1〜10 | 1以上の整数または `null` | `null` | 任意 |
| `DAT-TYP-017-F04` | GUI管理フラグ | `managed_by_gui` | `boolean` | 4〜5 | `true` または `false` | `false` | 必須 |
| `DAT-TYP-017-F05` | 実行環境モード | `execution_mode` | `string` | 5〜20 | `'host-hybrid' \| 'docker-isolated' \| 'cloud'` | `'host-hybrid'` | 必須 |
| `DAT-TYP-017-F06` | 起動JST時刻 | `started_at_jst` | `string` | 0〜25 | ISO8601 JST文字列または空文字 | `''` | 必須 |
| `DAT-TYP-017-F07` | 起動オプション記録 | `started_options` | `object` | — | 正本設定参照済みオプション辞書（`override_mode: 'ssot_config'`, `stage_agents_enabled`, `stage_agents_count`, `stage_providers`, 正本参照 `agent_provider`, `model_name`, `thinking_level` 等） | `{}` | 必須 |
| `DAT-TYP-017-F08` | プリフライト診断結果 | `preflight` | `object` | — | 標準9工程実使用全ユニークプロバイダ集合（または `?provider=` 指定単一プロバイダ）の CLI/HTTP 検出可否統合判定（`cli_available`, `simulate_recommended`, `stage_agents_preflight`）、Docker DoD状態、アカウント検証状態、安全上限説明、および `provider_catalog` | なし | 必須 |
| `DAT-TYP-017-F09` | マスク済み最新ログ | `recent_logs` | `string[]` | 0〜200 | ホストパス・PII除去済みログ文字列配列（最大200行） | `[]` | 必須 |

## 2.18 DAT-TYP-018 DaemonControlRequest

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/daemon_process_manager.py` |

### 2.18.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-018-F01` | CLIプロバイダ名（廃止） | `agent_provider` | `string` | — | 起動APIリクエストでは廃止（受信時は `ERR-VAL-006` 拒否、正本設定から継承） | — | 禁止 |
| `DAT-TYP-018-F02` | ポーリング間隔秒数 | `poll_interval_seconds` | `number` | 1〜4 | `5`〜`3600` 秒 | `30` | 任意 |
| `DAT-TYP-018-F03` | 最大並行Issue数 | `max_concurrent_issues` | `number` | 1〜2 | `1`〜`10` の整数（`bool`/`float` 不可、`branch_strategy == 'local_stacked'` 時は `1` 固定、全有効リポジトリ合算 `<= 10`） | `1` | 任意 |
| `DAT-TYP-018-F04` | シミュレーション許可 | `simulate_workers` | `boolean` | 4〜5 | `true` または `false` | `false` | 任意 |
| `DAT-TYP-018-F05` | GitHub監視有効 | `fetch_github` | `boolean` | 4〜5 | `true` または `false` | `true` | 任意 |
| `DAT-TYP-018-F06` | 強制終了・確認フラグ | `force_and_confirmed` | `object` | — | `force`（真偽値）および `confirmed`（真偽値） | `false` | 任意 |
| `DAT-TYP-018-F07` | デーモン先行停止フラグ | `stop_daemon_first` | `boolean` | 4〜5 | `true` または `false` | `false` | 任意 |
| `DAT-TYP-018-F08` | 使用AIモデル名（廃止） | `model_name` | `string` | — | 起動APIリクエストでは廃止（受信時は `ERR-VAL-006` 拒否、正本設定から継承） | — | 禁止 |
| `DAT-TYP-018-F09` | 思考レベル（廃止） | `thinking_level` | `string` | — | 起動APIリクエストでは廃止（受信時は `ERR-VAL-006` 拒否、正本設定から継承） | — | 禁止 |

## 2.19 DAT-TYP-019 GuiServerHealthStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.19.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-019-F01` | ヘルス状態値 | `status` | `string` | 2〜16 | `'ok'` | `'ok'` | 必須 |
| `DAT-TYP-019-F02` | サービス識別名 | `service` | `string` | 14 | `'autonomous-gui'` | `'autonomous-gui'` | 必須 |
| `DAT-TYP-019-F03` | トークン認証有効フラグ | `token_auth_enabled` | `boolean` | 4〜5 | `true` または `false` | `false` | 必須 |
| `DAT-TYP-019-F04` | コード世代署名 | `code_signature` | `string` | 16 | `^[0-9a-f]{16}$`（起動時メモリ固定SHA-256先頭16桁） | なし | 必須 |
| `DAT-TYP-019-F05` | リポジトリ識別ダイジェスト | `repo_root_digest` | `string` | 16 | `^[0-9a-f]{16}$`（不可逆SHA-256先頭16桁・生絶対パス非出力） | なし | 必須 |
| `DAT-TYP-019-F06` | GUIサーバープロセスID | `pid` | `number` | 1〜10 | 1以上の整数 | なし | 必須 |
| `DAT-TYP-019-F07` | 実行環境モード | `execution_mode` | `string` | 5〜20 | `'host-hybrid' \| 'docker-isolated' \| 'cloud'` | `'host-hybrid'` | 必須 |
| `DAT-TYP-019-F08` | 起動JST時刻 | `started_at_jst` | `string` | 19〜25 | ISO8601 JST文字列 | なし | 必須 |
| `DAT-TYP-019-F09` | 停止API対応フラグ | `shutdown_supported` | `boolean` | 4〜5 | `true` または `false` | `true` | 必須 |

## 2.20 DAT-TYP-020 RawTelemetrySnapshot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/raw_telemetry_collector.py` |

### 2.20.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-020-F01` | 収集JST時刻 | `collected_at_jst` | `string` | 19〜25 | ISO8601 JST文字列 | なし | 必須 |
| `DAT-TYP-020-F02` | 実行スコープ | `execution_scope` | `string` | 10〜20 | `'host-windows' \| 'host-linux' \| 'docker-container'` | なし | 必須 |
| `DAT-TYP-020-F03` | 7軸真実性クロスチェック配列 | `truth_checks` | `TruthVerificationCheckItem[]` | 0〜7 | [[#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] の配列（`CHK-01`〜`CHK-07`） | `[]` | 必須 |
| `DAT-TYP-020-F04` | 実実行コマンド台帳 | `commands` | `object` | — | `DAT-FIL-010` 準拠 `entries` 配列・総件数・相対パスメタ情報 | `{}` | 任意 |
| `DAT-TYP-020-F05` | 生コンソール出力 | `console` | `object` | — | `DAT-FIL-011` 準拠 `lines` 配列・チャネル別生テキスト・総行数 | `{}` | 任意 |
| `DAT-TYP-020-F06` | Docker生ステータス | `docker` | `object` | — | `info`・`ps_a`・`containers`（`top`/`stats`/`inspect` 諸条件・`docker_sock_mounted`）・各 `probe_meta` 証跡 | `{}` | 任意 |
| `DAT-TYP-020-F07` | 生成AI・Git・GitHub API生ステータス | `ai_and_git` | `object` | — | `config_raw`・`pid_lock`・OS実PIDコマンドライン・`state_freshness`・`git`（`log`/`worktree`/`status`）・`github_api`（実レスポンス時刻/経過秒/TTL/件数/エラー）・各 `probe_meta` | `{}` | 任意 |
| `DAT-TYP-020-F08` | ホストPC生ステータス | `host` | `object` | — | `execution_scope`・`scope_warning`・CPU/メモリ指標・上位100プロセス・`listen_ports`/`external_connections`・生出力・各 `probe_meta` | `{}` | 任意 |

## 2.21 DAT-TYP-021 TruthVerificationCheckItem

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/raw_telemetry_collector.py` |

### 2.21.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-021-F01` | 照合軸ID | `check_id` | `string` | 6 | `'CHK-01'`〜`'CHK-07'` | なし | 必須 |
| `DAT-TYP-021-F02` | 照合軸名称 | `label` | `string` | 1〜80 | 照合観点の日本語名称 | なし | 必須 |
| `DAT-TYP-021-F03` | 判定状態 | `status` | `string` | 4〜11 | `'MATCH' \| 'WARN' \| 'MISMATCH' \| 'UNAVAILABLE'` | なし | 必須 |
| `DAT-TYP-021-F04` | GUI表示側の主張値 | `gui_claim` | `string` | 0〜300 | GUI・設定側の期待または表示値 | `''` | 必須 |
| `DAT-TYP-021-F05` | 生データの根拠値 | `raw_evidence` | `string` | 0〜300 | OS・Docker・Git・GitHub API・ファイルの実測根拠値 | `''` | 必須 |
| `DAT-TYP-021-F06` | 判定補足詳細 | `detail` | `string` | 0〜500 | 乖離理由または一致根拠の補足説明 | `''` | 必須 |
| `DAT-TYP-021-F07` | 遷移先詳細タブID | `target_tab` | `string` | 1〜20 | `'commands' \| 'console' \| 'docker' \| 'ai' \| 'host'` | `'ai'` | 必須 |

## 2.22 DAT-TYP-022 IndependentReviewResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_dev_loop.py` |

### 2.22.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-022-F01` | 総合ゲート判定 | `decision` | `string` | 4〜8 | `'PASS' \| 'REJECT' \| 'ESCALATE'` | なし | 必須 |
| `DAT-TYP-022-F02` | 多観点チェックリスト配列 | `checklist` | `object[]` | 6〜7 | `stage_a_to_b` は観点 `1..6`、`stage_b_final` は観点 `1..7` の `{ perspective_id, perspective_name, evidence, judgment }` 配列 | `[]` | 必須 |
| `DAT-TYP-022-F03` | ブロッカー指摘配列 | `must_items` | `object[]` | 0〜50 | `MUST` 指摘オブジェクト配列 | `[]` | 必須 |
| `DAT-TYP-022-F04` | 人間確認事項配列 | `human_check_items` | `object[]` | 0〜50 | 4点セット（`topic`, `options`, `recommendation`, `impact_if_undecided`）保持配列 | `[]` | 必須 |
| `DAT-TYP-022-F05` | 推奨改善指摘配列 | `should_items` | `object[]` | 0〜50 | `SHOULD` 指摘（`action` 必須）配列 | `[]` | 必須 |
| `DAT-TYP-022-F06` | 軽微指摘配列 | `nits_items` | `object[]` | 0〜50 | `NITS` 指摘配列 | `[]` | 必須 |
| `DAT-TYP-022-F07` | 構文・根拠違反リスト | `violations` | `string[]` | 0〜50 | `[ERR-VAL-008]` 等の違反メッセージ配列 | `[]` | 必須 |

## 2.23 DAT-TYP-023 StageAgentOverride

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_daemon.py` |

### 2.23.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-023-F01` | 対象工程キー | `stage_key` | `string` | 6〜9 | `'A-Plan' \| 'A-Review' \| 'B1-Req' \| 'B2-Arch' \| 'B3-Detail' \| 'B4-Impl' \| 'B5-Test' \| 'B6-RTM' \| 'B-Review'` | なし | 必須 |
| `DAT-TYP-023-F02` | エージェントプロバイダ | `agent_provider` | `string` | 1〜50 | `agent_providers` カタログ登録キー（`antigravity`, `hermes`, `pi`, `llama-server`, `claude-code`, `github-copilot`, `local-llm`, `custom` 等） | リポジトリ既定 | 任意 |
| `DAT-TYP-023-F03` | モデルID | `model_name` | `string` | 0〜120 | 対象プロバイダ `models[].id` ホワイトリスト適合文字列（危険文字禁止） | プロバイダ既定 | 任意 |
| `DAT-TYP-023-F04` | 思考レベル | `thinking_level` | `string` | 3〜10 | `'default' \| 'low' \| 'medium' \| 'high' \| 'xhigh' \| 'max'`（モデル許可配列内） | `'default'` | 任意 |
| `DAT-TYP-023-F05` | 工程別実行オプション | `execution_options` | `object` | — | `context_window_tokens` (`1024..2097152` 整数), `require_docker_isolation` (bool), `endpoint_url` (`http/https` 安全URL), `escalation_agent_provider`, `escalation_model_name`, `escalation_thinking_level`, `escalation_retry_threshold` (`1..10` 整数) | `{}` | 任意 |

## 2.24 DAT-TYP-024 HandoffValidationResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_daemon.py` |

### 2.24.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-024-F01` | 検証判定 | `decision` | `string` | 4 | `'PASS' \| 'FAIL'` | なし | 必須 |
| `DAT-TYP-024-F02` | 違反一覧 | `violations` | `string[]` | 0〜50 | `[ERR-NOT-002]`, `[ERR-VAL-008]`, `[EXP-PLACEHOLDER]`, `[Q-09-PATH]`, `[Q-09-CHAR]` 等 | `[]` | 必須 |
| `DAT-TYP-024-F03` | 対象PBI ID | `pbi_id` | `string` | 1〜20 | `PBI-NNN` | `'UNKNOWN'` | 必須 |
| `DAT-TYP-024-F04` | 引き継ぎ元工程 | `from_stage` | `string` | 0〜20 | 工程キー文字列 | `''` | 必須 |
| `DAT-TYP-024-F05` | 引き継ぎ先工程 | `to_stage` | `string` | 0〜20 | 工程キー文字列 | `''` | 必須 |

## 2.25 DAT-TYP-025 LocalStackEntry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_daemon.py` |

### 2.25.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-025-F01` | スタック索引番号 | `stack_index` | `number` | 1〜4 | 0以上の整数連番 | なし | 必須 |
| `DAT-TYP-025-F02` | 対象Issue番号 | `issue_number` | `number` | 1〜8 | 正の整数 | なし | 必須 |
| `DAT-TYP-025-F03` | 対象PBI ID | `pbi_id` | `string` | 7〜10 | `^PBI-\d{3,}$` | なし | 必須 |
| `DAT-TYP-025-F04` | 先端ブランチ名 | `head_branch` | `string` | 1〜200 | 規約準拠ブランチ名（`{type}/antigravity-2.0/issue-{num}/{slug}` 等） | なし | 必須 |
| `DAT-TYP-025-F05` | 分岐元ブランチ名 | `base_branch` | `string` | 1〜200 | `main` または親スタック `head_branch` | なし | 必須 |
| `DAT-TYP-025-F06` | 分岐元コミットSHA | `base_sha` | `string` | 0〜40 | 40桁16進SHA（`.git` 不在スキップ時は `""`） | `""` | 必須 |
| `DAT-TYP-025-F07` | 完了時先端コミットSHA | `head_sha` | `string` | 0〜40 | 40桁16進SHA（`.git` 不在スキップ時は `""`） | `""` | 必須 |
| `DAT-TYP-025-F08` | スタック状態 | `status` | `string` | 8〜16 | `'ready_to_publish' \| 'waiting_parent' \| 'needs_review' \| 'conflict'` | `'ready_to_publish'` | 必須 |
| `DAT-TYP-025-F09` | Stage B最終レビュー要約 | `stage_b_review_summary` | `object` | — | `{ decision, must_count, human_check_count, should_count, nits_count, summary }` | `{}` | 必須 |
| `DAT-TYP-025-F10` | 人間判断項目一覧 | `human_checks` | `object[]` | 0〜100 | 当該Issueに紐づく `HUMAN-CHECK` 項目辞書配列 | `[]` | 必須 |
| `DAT-TYP-025-F11` | PRドラフト相対パス | `pr_draft_path` | `string` | 1〜255 | リポジトリ相対パス | なし | 必須 |
| `DAT-TYP-025-F12` | 登録JST時刻 | `created_at_jst` | `string` | 19〜25 | ISO8601 JST文字列 | なし | 必須 |
| `DAT-TYP-025-F13` | 解消済み人間判断履歴配列 | `resolved_human_checks` | `object[]` | 0〜100 | 過去に `HUMAN-CHECK` 解消された履歴配列（`status` の現在値とは分離保持） | `[]` | 任意 |
| `DAT-TYP-025-F14` | DoD検証結果要約 | `dod_summary` | `string` | 0〜100 | 昇格時点のDoD検証結果表示文字列（未設定時既定 `'PASS'`） | `'PASS'` | 任意 |

## 2.26 DAT-TYP-026 LocalStackDiffResponse

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.26.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-026-F01` | 対象スタック要約 | `entry` | `object` | — | `layer_number`, `publishable`, `diff_stat` 付きマスク済み `DAT-TYP-025` 辞書 | `{}` | 必須 |
| `DAT-TYP-026-F02` | Diff取得可否フラグ | `diff_available` | `boolean` | — | `.git`・参照有効時 `true`、非Git・参照不能時 `false` | `false` | 必須 |
| `DAT-TYP-026-F03` | 変更ファイル統計配列 | `files` | `object[]` | 0〜200 | `{ path, added, deleted, binary }` オブジェクト配列（超過時 `files_truncated: true`） | `[]` | 必須 |
| `DAT-TYP-026-F04` | マスク済み統合Diff本文 | `diff_text` | `string` | 0〜204800 | Q-09マスク済み統合Diff（最大200KB / 2,000行、超過時 `diff_truncated: true`） | `""` | 必須 |
| `DAT-TYP-026-F05` | Stage B独立レビュー・HC情報 | `stage_b_review_summary` | `object` | — | `stage_b_review_summary`, `human_checks[]`, `resolved_human_checks[]` | `{}` | 必須 |
| `DAT-TYP-026-F06` | 非汚染完了コメントプレビュー | `completion_comment_preview` | `string` | 0〜65536 | `tpl_95_issue_completion_comment.md` 準拠6章プレビュー文字列（作業ツリー書込なし） | `""` | 必須 |

## 2.27 DAT-TYP-027 LocalStackActionResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.27.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-027-F01` | 操作種別 | `action` | `string` | 4〜20 | `'publish-bottom' \| 'resolve-review' \| 'drop' \| 'restack'` | なし | 必須 |
| `DAT-TYP-027-F02` | 実行結果ステータス | `status` | `string` | 5〜20 | `'PUBLISHED' \| 'RESOLVED' \| 'DROPPED' \| 'RESTACKED' \| 'CONFLICT' \| 'EMPTY' \| 'SKIPPED_NON_GIT'` | なし | 必須 |
| `DAT-TYP-027-F03` | 公開コミットSHA | `published_sha` | `string` | 0〜40 | 40桁16進SHA（`publish-bottom` 以外の操作時は `""`） | `""` | 任意 |
| `DAT-TYP-027-F04` | 完了コメント投稿・クローズ結果 | `comment_posted` | `boolean` | — | `comment_posted` および `issue_closed` の真偽値結果 | `false` | 任意 |
| `DAT-TYP-027-F05` | 更新後ローカルスタック一覧 | `local_stack` | `object[]` | 0〜200 | 操作・自動Restack反映後のマスク済み `local_stack[]` および `stack_head_branch` | `[]` | 必須 |

## 2.28 DAT-TYP-028 InProgressLockEntry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 実装上の宣言位置 | `scripts/autonomous_gui_server.py` |

### 2.28.1 フィールド

| フィールドID | 論理名 | 物理名 | 型 | 桁・長さ | 値域・書式 | 既定値 | 必須 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DAT-TYP-028-F01` | 対象Issue番号 | `issue_number` | `number` | 1〜8 | 1以上の整数 | なし | 必須 |
| `DAT-TYP-028-F02` | リポジトリ識別子 | `repo_id` | `string` | 1〜100 | `'owner/repo'` 形式 | なし | 必須 |
| `DAT-TYP-028-F03` | セッション件数内訳 | `session_count` | `number` | 1〜4 | `session_count`, `alive_session_count`, `stale_session_count`, `quarantined_stale_count`, および解決済みPID配列 `pids[]` | `0` | 必須 |
| `DAT-TYP-028-F04` | スタール・回収可否フラグ | `is_stale` | `boolean` | — | `is_stale` および既定回収可否 `cleanable_by_default` の真偽値（5段階優先順位で算出） | `false` | 必須 |
| `DAT-TYP-028-F05` | スタール理由・管理状態 | `stale_reason` | `string` | 0〜30 | `'' \| 'no_active_session' \| 'invalid_pid' \| 'pid_not_alive' \| 'quarantined_only'`、および `in_escalated` / `in_completed` 真偽値 | `''` | 必須 |
