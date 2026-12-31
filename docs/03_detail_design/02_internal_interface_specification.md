---
id: DOC-DD-002
title: 内部I/F仕様書
doc_type: detail_design
version: 1.48.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - internal-interface
  - typescript
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」の各モジュール内部で呼び出される関数やメソッドのインターフェース仕様を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- モジュール間の物理構造と依存関係: [[01_software_structure_design#1 本書の位置づけ|ソフトウェア構造設計書]]
- 各関数の処理ロジック詳細: [[03_program_specification#1 本書の位置づけ|プログラム仕様書]]
- データ構造の型定義: [[06_data_structure_specification#1 本書の位置づけ|データ構造仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編および意味／形式仕様の分離 |
| 1.1.0 | 2026-11-04 | PBI-014 | PPTX変換およびOffice MathML数式注入I/F（INT-PPT-002）の追加 |
| 1.2.0 | 2026-11-07 | PBI-019 | マルチエージェントStage A→Bゲート審査I/F（INT-AUT-001）および定期レポート生成I/F（INT-AUT-002）の追加 |
| 1.3.0 | 2026-11-09 | PBI-022 | 常駐オーケストレーターサイクル実行I/F（INT-AUT-003）の追加 |
| 1.4.0 | 2026-11-29 | PBI-027 | 運用監視GUIテレメトリ集約（INT-AUT-004）、レポート返答同期（INT-AUT-005）、および環境境界検査（INT-AUT-006）の追加（Approved） |
| 1.5.0 | 2026-12-01 | PBI-027 | リポジトリ全関数の内部I/F仕様全量列挙および廃止I/F（INT-SRV-003→INT-SRV-009）の整理を実施 |
| 1.6.0 | 2026-12-02 | PBI-028 | GUIデーモン制御（INT-AUT-087〜092）、デスクトップランチャー（INT-AUT-093〜098）、およびSPA制御（INT-AUT-099〜102）の内部I/Fを追加（Approved） |
| 1.7.0 | 2026-12-04 | PBI-030 | PBI関連Issue抽出（INT-AUT-103）、衝突回避採番（INT-AUT-104）、Stage B完了検証（INT-AUT-105）、チェックポイント原子的保存（INT-AUT-106）、および状態ファイル更新署名取得（INT-AUT-107）の内部I/Fを追加（Approved） |
| 1.8.0 | 2026-12-05 | PBI-031 | Docker委譲DoD環境解決（INT-AUT-108）、実効サンドボックスポリシー解決（INT-AUT-109）、自動隔離・監査ログ連動（INT-AUT-110）の追加およびINT-AUT-006/INT-AUT-062/INT-AUT-106の更新（Approved） |
| 1.9.0 | 2026-12-05 | PBI-032 | INT-AUT-019・INT-AUT-020・INT-AUT-024のプロバイダ別worker_commands正本化およびトップレベル上書き仕様を明文化（Approved） |
| 1.10.0 | 2026-12-05 | PBI-033 | リポジトリ相対設定パス安全解決I/F（INT-AUT-111）を追加し、INT-AUT-009・INT-AUT-034・INT-AUT-035の設定ファイル基準パス解決およびパストラバーサル遮断仕様を更新（Approved） |
| 1.11.0 | 2026-12-06 | PBI-041 | INT-AUT-011（applyMaintainerFeedback）のテンプレート例示・プレースホルダ除外仕様およびINT-AUT-046（parseReportFile）の引用除外・確定仮定ID判定仕様を明文化（Approved） |
| 1.12.0 | 2026-12-07 | PBI-042 | INT-AUT-043・INT-AUT-061のWindows一時ロック競合リトライ、INT-AUT-094・INT-AUT-098の鮮度検知・停止再起動、INT-AUT-109・INT-AUT-110のhost-hybrid判定堅牢化、およびINT-AUT-112〜117の追加（Approved） |
| 1.13.0 | 2026-12-07 | PBI-043 | INT-AUT-051・INT-AUT-087〜090・INT-AUT-100〜101・INT-AUT-106へのモデル・思考レベル伝播とカタログ配信・ホワイトリスト検証反映、およびINT-AUT-118〜122の追加（Approved） |
| 1.14.0 | 2026-12-07 | PBI-044 | MCPパストラバーサル防御用内部I/F（INT-SRV-020〜INT-SRV-022）を追加し、INT-SRV-008・INT-SRV-009・INT-SRV-012〜INT-SRV-018のERR-VAL-001例外仕様を更新（Approved） |
| 1.15.0 | 2026-12-07 | PBI-045 | INT-AUT-111（resolveConfiguredRepoPath）の提供元をMOD-AUT-002（scripts/sandbox_monitor.py、autonomous_daemon.py再エクスポート）へ拡充し、INT-AUT-002・004・005・032・046〜048・051・052・055・089〜091・107の設定パス安全解決・出力先参照統一・正規化比較仕様を更新（Approved） |
| 1.16.0 | 2026-12-08 | PBI-046 | 生データリアルタイム監視・7軸真実性検証コレクター（`INT-AUT-123`〜`INT-AUT-133`）、GitHub APIテレメトリスナップショット（`INT-AUT-134`）、および `SCR-013` SPA制御関数（`INT-AUT-135`〜`INT-AUT-140`）の内部I/Fを追加（Approved） |
| 1.17.0 | 2026-12-09 | PBI-048 | 共通PID生存確認（`INT-AUT-141`）および孤立セッション自動回収（`INT-AUT-142`）の内部I/F仕様を追加（Approved） |
| 1.18.0 | 2026-12-09 | PBI-049 | GitHub Closed Issue取得（`INT-AUT-143`）およびClosed/Merged PR取得（`INT-AUT-144`）の追加、ならびに `INT-AUT-004`/`040`/`052`/`055`/`072` への完了レーン基準統一・完了表記仕様の反映（Approved） |
| 1.19.0 | 2026-12-09 | PBI-050 | 5種ドキュメント平易「解説」章検査（`INT-DOC-020`, `INT-AUT-145`, `INT-AUT-146`）およびIssue完了コメントドラフト生成（`INT-AUT-147`）の追加、ならびに `INT-DOC-012`/`018`・`INT-AUT-001`/`002`/`009`/`033`/`034` の追従更新（Approved） |
| 1.20.0 | 2026-12-10 | PBI-051 | 独立AIレビュー構造化出力解析（`INT-AUT-148`）の追加、および `INT-AUT-002`/`003`/`019`/`020`/`037` の `human_check_items`・`review_ai`・`enable_ai_stage_a_review` 対応更新（Approved） |
| 1.21.0 | 2026-12-13 | PBI-052 | `INT-AUT-148` への `review_phase` 引数追加、共通レビュー評価（`INT-AUT-149`〜`INT-AUT-151`）・PBI `done/` 移動（`INT-AUT-152`）の追加、ならびに `INT-AUT-003`/`105` への Stage B 最終独立レビュー対応更新（Approved） |
| 1.22.0 | 2026-12-13 | PBI-052 | `INT-AUT-004`・`INT-AUT-045`・`INT-AUT-069`・`INT-AUT-072` へ Stage B 最終独立レビュー工程（`stage_b_review` / `STAGE_B_REVIEW_*`）および保留 `HUMAN-CHECK` 集約（`pending_human_checks`）の表示・写像仕様を追加（Approved） |
| 1.23.0 | 2026-12-14 | PBI-055 | `INT-AUT-051`・`INT-AUT-118` へ工程別 `stage_agents` 検証および `execution_mode`/`endpoint_url` カタログ配信仕様を反映し、工程別設定検証・解決・プリセット・HTTPチャット実行・GUI UI構築・補助I/F（`INT-AUT-153`〜`INT-AUT-161`）を追加（Approved） |
| 1.24.0 | 2026-12-15 | PBI-058 | 工程分割実行モード検証・ハンドオフ生成/検証・`B5-Test` 自己デバッグ＆条件付きエスカレーション・二層Docker隔離コマンド解決I/F（`INT-AUT-162`〜`INT-AUT-166`）を追加（Approved） |
| 1.25.0 | 2026-12-16 | PBI-060 | ローカル完結Stacked Branch制約検証・自動分岐・`done/` コミット確定・スタック台帳昇格・残置隔離ロールバックI/F（`INT-AUT-167`〜`INT-AUT-171`）を追加（Approved） |
| 1.26.0 | 2026-12-17 | PBI-061 | `needs_review` 状態分離解消（`INT-AUT-172`）、オーナー専用最下層ローカルSquash公開＆Issue完了コメント投稿・クローズ保証（`INT-AUT-173`）、上位自動Restack（`INT-AUT-174`）、および途中Drop/Rework再スタック（`INT-AUT-175`）を追加（Approved） |
| 1.27.0 | 2026-12-18 | PBI-062 | 日報ローカルスタック順一覧生成（`INT-AUT-176`）および非同期スタック操作ディレクティブ冪等実行（`INT-AUT-177`）を追加し、`INT-AUT-002`/`003`/`011`/`018`/`046`/`172` を更新（Approved） |
| 1.28.0 | 2026-12-19 | PBI-063 | 共通並行数制約検証（`INT-AUT-178`）を追加し、`INT-AUT-051`/`087`/`100`/`101`/`167` へ唯一変更口ファイル更新・`branch_strategy` リポジトリ単位制約・全有効リポジトリ合算物理上限（`1〜10`）・`SCR-012` 重複入力廃止を更新（Approved） |
| 1.29.0 | 2026-12-19 | PBI-064 | 非汚染完了コメントプレビュー生成（`INT-AUT-179`）、ローカルスタックGUI集約・Diff照会・操作実行（`INT-AUT-180`〜`182`）、および `SCR-008`/`SCR-009` SPA描画（`INT-AUT-183`〜`184`）を追加し、`INT-AUT-004`/`010`/`071`/`074`/`147` を更新（Approved） |
| 1.30.0 | 2026-12-19 | PBI-065 | `daemon.pid.json` SSOT管理内部I/F（`INT-AUT-185`〜`188`）を追加し、`INT-AUT-006`/`009`/`035`/`038`/`062`/`089`/`090`/`091`/`106`/`110`/`165` のPID分離・親デーモン保護・`ERR-VAL-007`/`006` 伝播契約を更新（Approved） |
| 1.31.0 | 2026-12-19 | PBI-066 | `INT-AUT-087`/`088`/`090`/`100` へ起動時AI上書きキー廃止（`ERR-VAL-006`）・`override_mode: "ssot_config"`・実使用プロバイダ集合統合プリフライト判定・`SCR-012` ハイブリッドサマリーを反映し、`INT-AUT-003`/`037`/`165` へ `worker_cmd_template=None` 非上書き・任意 `repo_id` 伝播契約を更新（Approved） |
| 1.32.0 | 2026-12-20 | PBI-067 | レポート識別・未記入マーカー・返答検出SSOT内部I/F（`INT-AUT-189`〜`193`）を追加し、`INT-AUT-002`/`005`/`014`/`046` の契約を更新（Approved） |
| 1.33.0 | 2026-12-21 | PBI-070 | 共通設定SSOT内部I/F（`INT-AUT-199`〜`204`: `scripts/autonomous_config_ssot.py`）を追加（Approved） |
| 1.34.0 | 2026-12-21 | PBI-072 | 環境区分SSOT・プロバイダCLI解析・工程期待値解決内部I/F（`INT-AUT-205`〜`208`: `scripts/autonomous_config_ssot.py`）を追加（Approved） |
| 1.35.0 | 2026-12-22 | PBI-073 | ハンドオフ実証跡抽出内部I/F（`INT-AUT-209`〜`211`: `scripts/autonomous_daemon.py`）を追加（Approved） |
| 1.36.0 | 2026-12-22 | PBI-074 | 検証ルールSSOT共通モジュール内部I/F（`INT-DOC-021`〜`026`: `scripts/validation_rules_ssot.py`）を追加（Approved） |
| 1.37.0 | 2026-12-22 | PBI-076 | セッション隔離・生存確認SSOT判定および外部クローズ済み進行中Issue自動解放内部I/F（`INT-AUT-212`〜`215`: `scripts/autonomous_daemon.py`）を追加（Approved） |
| 1.38.0 | 2026-12-22 | PBI-078 | リポジトリ状態分離一意性検証内部I/F（`INT-AUT-216`: `scripts/autonomous_config_ssot.py`）を追加し、`INT-AUT-199`/`200`/`201`/`202`/`215` の契約を更新（Approved） |
| 1.39.0 | 2026-12-23 | PBI-079 | `ERR-VAL-006` HTTP ステータス判定共通内部I/F（`INT-AUT-217`: `scripts/autonomous_gui_server.py`）を追加し、`INT-AUT-216` へルート自身指定（`"."`/`"./"`/`".\\"`/`"docs/.."`/`"docs\\.."`）拒否を追記（Approved） |
| 1.40.0 | 2026-12-25 | PBI-081 | 孤立セッション一括クリーンアップ・進行中Issueロック解除・スタール判定・明示 `repo_id` 検証の内部I/F（`INT-AUT-218`〜`INT-AUT-221`: `scripts/autonomous_gui_server.py`）を追加（Approved） |
| 1.41.0 | 2026-12-26 | PBI-082 | `gui/app.js` 新規4ヘルパー関数の個別内部I/F（`INT-AUT-222`〜`INT-AUT-225`: `PRG-AUT-006`）を追加（Approved） |
| 1.42.0 | 2026-12-28 | PBI-083 | 生データ監視ログ書込抑止・`unittest` 実リポジトリ誤書込保護・初期化SSOT・GUI初期化API/UI内部I/F（`INT-AUT-226`〜`INT-AUT-231`）を追加（Approved） |
| 1.43.0 | 2026-12-29 | PBI-085 | 画面仕様書テンプレート駆動検証・静的SVG安全性/部品ID双方向検証・Mermaid状態遷移図解析・実GUIクロスチェック内部I/F（`INT-DOC-027`〜`INT-DOC-031`: `verify_doc_syntax.py`）を追加（Approved） |
| 1.44.0 | 2026-12-29 | PBI-086 | `INT-DOC-028`/`030` への `forbidden_svg_tags` 必須引数追加、`INT-DOC-031` のコメント除去後 `openDrawer` 単一経路化、および `INT-DOC-032`（`extractMermaidBlocks`）・`INT-DOC-033`（`stripJsComments`）を追加（Approved） |
| 1.45.0 | 2026-12-29 | PBI-088 | `INT-DOC-034`（`checkHeadingBlankLines`）を追加（Approved） |
| 1.46.0 | 2026-12-29 | PBI-089 | `INT-DOC-035`〜`038`（`resolvePbiPath`, `findHardcodedLivePbiPaths`, `evaluateStageTerminalState`, `verifyBranchTerminalState`）を追加（Approved） |
| 1.47.0 | 2026-12-30 | PBI-094 | Linux単一ランタイムSSOT内部I/F（`INT-AUT-232`〜`239`: `scripts/harness_runtime_ssot.py`）を追加（Approved） |
| 1.48.0 | 2026-12-31 | PBI-095 | `INT-AUT-240`（`buildCliBinaryProviderMap`）および `INT-AUT-241`（`writeTempPromptFile`）を追加（Approved） |

# 2 内部インターフェース

## 2.1 INT-SRV-001 resolveSlideContent

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 通常スライドデータからレイアウトクラスの補完とMarkdown本文の結合を行う |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-001-IN01` | スライドデータ | 通常スライド構造化データ | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003]] |

### 2.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-001-OUT01` | 解決後コンテンツ | 本文文字列とクラス配列 | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] |

### 2.1.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スライドスキーマ検証違反時 | `ERR-VAL-001` |

## 2.2 INT-SRV-002 generateMarpMarkdown

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | スライドデッキ全体から完全なMarp Markdownテキストを生成する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-002-IN01` | デッキデータ | デッキ全体の構造化データ | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001]] |

### 2.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-002-OUT01` | Markdownテキスト | 生成されたMarp Markdown文字列 | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.2.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スキーマ検証違反時 | `ERR-VAL-001` |

## 2.3 INT-SRV-003 parseMarpMarkdown

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Deprecated |
| 後継ID | `INT-SRV-009` |
| 目的 | 既存Markdownテキストからフロントマターとスライド生要素を抽出する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-003-IN01` | Markdown入力 | 解析対象Markdown文字列 | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-003-OUT01` | パース結果 | フロントマター辞書およびスライド配列 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001]] |

### 2.3.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| フロントマター構文解析失敗時 | `ERR-VAL-001` |

## 2.4 INT-ENG-001 marpEnginePlugin

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-ENG-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Marp Coreインスタンスに対して目次自動生成プラグインを登録する |
| 提供元 | `MOD-ENG-001` (`marp.config.js`) |
| 利用元 | Marp CLI |

### 2.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-001-IN01` | エンジンオプション | Marp Core生成オプション | 必須 | なし |

### 2.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-001-OUT01` | カスタムMarp | プラグイン登録済みMarpインスタンス | 必須 | なし |

### 2.4.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| プラグイン初期化例外時 | `ERR-SYS-999` |

## 2.5 INT-PPT-001 domStyleExtraction

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Puppeteerブラウザコンテキスト内でDOM座標とスタイルを計測・抽出する |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-001-IN01` | 中間HTMLパス | 描画対象一時HTMLパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-001-OUT01` | 計測済みノード配列 | DOM矩形と計算済みスタイルオブジェクト配列 | 必須 | なし |

### 2.5.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ブラウザプロセス起動失敗時 | `ERR-ENV-004` |

## 2.6 INT-PPT-002 injectOfficeMath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 生成されたPPTXアーカイブ内のDrawingML数式プレースホルダをOffice MathMLへ置換・注入する |
| 提供元 | `MOD-PPT-002` (`pptx_converter/omml.js`) |
| 利用元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |

### 2.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-002-IN01` | PPTXパス | 変換対象PPTXファイルパス | 必須 | なし |
| `INT-PPT-002-IN02` | 数式辞書 | プレースホルダとMathML/LaTeX対応辞書 | 必須 | なし |

### 2.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-002-OUT01` | 処理結果 | 数式注入完了真偽値 | 必須 | なし |

### 2.6.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| アーカイブ破損・XML不正時 | `ERR-SYS-999` |

## 2.7 INT-AUT-001 evaluateStageAToBGate

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Stage A起票エージェントとは異なる独立審査エージェントがPBIドラフトのStage B移行可否（`## 0. 解説` 4項目・平易度含む）を判定する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-001-IN01` | PBIファイルパス | 審査対象のPBIドラフトMarkdownパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `INT-AUT-001-IN02` | エージェント識別子ペア | 起票エージェントIDと審査エージェントID | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

### 2.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-001-OUT01` | ゲート審査結果 | 判定（`PASS` / `REJECT` / `ESCALATE`）と指摘事項配列 | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

### 2.7.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 起票エージェントと審査エージェントが同一の場合 | `ERR-VAL-005` |

## 2.8 INT-AUT-002 renderScheduledReports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | テンプレートから `## 0. 解説` 4項目、保留中 `HUMAN-CHECK` 統合一覧（`human_check_items` と `local_stack[].human_checks` の `id` 重複排除・`approved_ids` 除外）、およびローカルスタック順一覧（`local_stack[]`＋`git diff --numstat` 連携、`### 3.3`）を含む日報（07:30/11:50/18:00）および週報（毎週水曜16:00）をQ-09サニタイズ付きで生成する |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-002-IN01` | スケジュール・基準日時 | 実行日時および対象スロット指定 | 必須 | [[06_data_structure_specification#2.9 DAT-TYP-009 ReportScheduleConfig|DAT-TYP-009]] |
| `INT-AUT-002-IN02` | state_dictパラメータ | 保留中 `human_check_items` を含む任意の状態辞書（省略時は `daemon.state_file_path` を安全参照、不在時は空状態） | 任意 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-002-OUT01` | 生成レポートパス一覧 | 出力された日報・週報ファイルのパス配列 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

### 2.8.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 正本テンプレートファイル不在時 | `ERR-NOT-002` |
| 設定ファイル内のテンプレートまたは出力先パスにNUL文字・絶対パス・リポジトリ外脱出が指定された場合 | `ERR-VAL-006` |

## 2.9 INT-AUT-003 executeMasterDaemonCycle

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 常駐オーケストレーターの1サイクル（定時レポート判定・日報フィードバックスキャン＋非同期スタック指示冪等実行・工程別ステートレスAIワーカー呼び出し・静的およびAI併用独立ゲート審査・DoD検証・PR生成・次Issue遷移）を実行する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |

### 2.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-003-IN01` | デーモン状態・実行構成 | リポジトリパス、Issueリスト、状態管理辞書、現在日時、ワーカーランナー構成、および任意 `ai_review_runner` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-003-OUT01` | サイクル実行結果 | 更新後の状態管理辞書（`human_check_items` 含む）、生成レポート一覧、処理対象Issue結果、および生成PRドラフトパス | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.9.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 自己承認試行またはゲート審査違反時 | `ERR-VAL-005` |
| AI独立レビュー出力不正・根拠欠落・解析不能時 | `ERR-VAL-008` |

## 2.10 INT-AUT-004 collectMultiRepoTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 登録された全リポジトリのGitHub Open/Closed Issue・Open/Merged PR情報（TTLキャッシュ付き）、状態JSON（`daemon_state.json`）、Stage B最終独立レビュー状態（`stage_b_review` / `STAGE_B_REVIEW_*` / `pending_human_checks`）、アクティブワーカー工程・モデル・経過時間を統合し、オフライン時安全フォールバック付きでGUIダッシュボード用スナップショットを構築する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`gui/app.js`) |

### 2.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-004-IN01` | 対象リポジトリと設定情報 | フィルタ対象 `repo_id`（`ALL` または `owner/repo`）およびリポジトリ構成設定 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-004-OUT01` | 統合ダッシュボードデータ | KPIサマリー、リポジトリ一覧、およびIssue工程カード配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012]] |

### 2.10.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GitHub API未接続時または状態ファイル構文異常時 | `ERR-SYS-999` |
| `daemon.pr_drafts_dir`・`repositories[].state_file_path`・日週報 `output_dir` にNUL文字・絶対パス・リポジトリ外脱出が指定された場合 | `ERR-VAL-006` |

## 2.11 INT-AUT-005 submitReportFeedbackReply

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 日報または週報ファイルの対象コメント欄へメンテナー返答を追記保存し、指示タグが含まれる場合は `apply_maintainer_feedback` で状態JSONへ即時同期する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`gui/app.js`) |

### 2.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-005-IN01` | 対象レポートIDと返答内容 | 検証済み `report_id` およびコメント本文（任意指示タグ含む） | 必須 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014]] |

### 2.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-005-OUT01` | 更新後レポートおよび同期状態 | 更新後返答ステータスおよび `approved_ids`・`rejected_ids`・`priority_order` | 必須 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014]] |

### 2.11.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象レポート不在時 | `ERR-NOT-002` |
| 不正レポートIDまたはパストラバーサル検知時 | `ERR-VAL-006` |

## 2.12 INT-AUT-006 evaluateSandboxBoundary

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ワーカーセッションの実行環境（`local`・`local-vm`・`cloud`）を分類し、4層境界検査および `policy.auto_quarantine_on_escape`（既定 `True`、`False` 時は `quarantined=False` と引数 `runtime_state` を維持）に基づく判定結果を実行・返却する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`), `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |

### 2.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-006-IN01` | ワーカー環境・検査対象情報 | セッションID、コマンド・参照パス一覧、作業ディレクトリ、および環境ポリシー | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

### 2.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-006-OUT01` | 環境健全性・隔離結果 | 4層検査結果、健全性ステータス（`OK` / `WARNING` / `ESCAPE_DETECTED`）、およびマスク済み証跡ログ | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

### 2.12.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Worktree外アクセス・危険コマンド・隔離不整合・アカウント検証違反検知時 | `ERR-ENV-005` |

## 2.13 INT-SRV-011 resolveChromiumPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PuppeteerまたはOS標準パスからChromium実行バイナリを解決する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-011-OUT01` | 実行結果 | 解決済みバイナリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.13.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 実行バイナリ未検出時 | `ERR-ENV-004` |

## 2.14 INT-SRV-012 generateSlideDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 入力デッキデータを検証してMarp MarkdownおよびJSONを生成保存する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-012-IN01` | deckDataパラメータ | 入力パラメータ `deckData` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-012-OUT01` | 実行結果 | 生成結果メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.14.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スキーマ検証違反または不正 `filenamePrefix`・パストラバーサル・`SLIDES_DIR` 外参照時 | `ERR-VAL-001` |

## 2.15 INT-SRV-013 getSlideDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定スライドファイルを読み込み構造化データを返却する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-013-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-013-OUT01` | 実行結果 | スライド構造データ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.15.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・パストラバーサル・許可ディレクトリ外参照時 | `ERR-VAL-001` |
| 対象ファイル不在時 | `ERR-NOT-001` |

## 2.16 INT-SRV-014 insertSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定位置へ新規スライドを挿入してファイル保存する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-014-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-014-IN02` | indexパラメータ | 入力パラメータ `index` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-014-IN03` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-014-OUT01` | 実行結果 | 更新結果メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.16.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・パストラバーサル・許可ディレクトリ外参照時 | `ERR-VAL-001` |
| 挿入位置範囲外時 | `ERR-RNG-003` |

## 2.17 INT-SRV-015 updateSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定スライド内容を更新してファイル保存する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-015-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-015-IN02` | indexパラメータ | 入力パラメータ `index` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-015-IN03` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-015-OUT01` | 実行結果 | 更新結果メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.17.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・パストラバーサル・許可ディレクトリ外参照時 | `ERR-VAL-001` |
| 更新位置範囲外時 | `ERR-RNG-003` |

## 2.18 INT-SRV-016 deleteSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定スライドを削除してファイル保存する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-016-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-016-IN02` | indexパラメータ | 入力パラメータ `index` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-016-OUT01` | 実行結果 | 削除結果メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.18.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・パストラバーサル・許可ディレクトリ外参照時 | `ERR-VAL-001` |
| 削除位置範囲外時 | `ERR-RNG-003` |

## 2.19 INT-SRV-017 exportToPdf

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 対象スライドをPDF形式へ変換出力する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-017-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-017-IN02` | outputPathパラメータ | 入力パラメータ `outputPath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-017-OUT01` | 実行結果 | 出力PDFパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.19.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・`markdownPath` パストラバーサル・境界外参照・シンボリックリンク脱出・非許可拡張子・引数排他違反時 | `ERR-VAL-001` |
| PDF描画失敗時 | `ERR-ENV-004` |

## 2.20 INT-SRV-018 exportToPptx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 対象スライドをネイティブPPTX形式へ変換出力する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-018-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-018-IN02` | markdownPathパラメータ | 入力パラメータ `markdownPath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-018-OUT01` | 実行結果 | 出力PPTXパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.20.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・`markdownPath` パストラバーサル・境界外参照・シンボリックリンク脱出・非許可拡張子・引数排他違反時 | `ERR-VAL-001` |
| PPTX変換失敗時 | `ERR-SYS-999` |

## 2.21 INT-SRV-019 resolveSectionDividerSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 中見出しパターンに応じたHTMLコンテンツとクラス配列を解決する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-019-IN01` | dividerパラメータ | 入力パラメータ `divider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-019-OUT01` | 実行結果 | 解決後コンテンツ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.21.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正パターン指定時 | `ERR-VAL-001` |

## 2.22 INT-ENG-003 marpTocPlugin

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-ENG-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 目次スライドの自動分割と章別抽出ルールをMarkdownItへ登録する |
| 提供元 | `MOD-ENG-001` (`marp.config.js`) |
| 利用元 | `MOD-ENG-001` |

### 2.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-003-IN01` | mdパラメータ | 入力パラメータ `md` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-003-OUT01` | 実行結果 | プラグイン登録副作用 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.22.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| トークン走査異常時 | `ERR-SYS-999` |

## 2.23 INT-ENG-004 tableCodeResizePlugin

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-ENG-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 表およびコードブロックの静的縮小スタイル注入ルールを登録する |
| 提供元 | `MOD-ENG-001` (`marp.config.js`) |
| 利用元 | `MOD-ENG-001` |

### 2.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-004-IN01` | mdパラメータ | 入力パラメータ `md` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-004-OUT01` | 実行結果 | プラグイン登録副作用 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.23.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スタイル注入異常時 | `ERR-SYS-999` |

## 2.24 INT-SRV-004 ensureOutputDir

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 出力先ディレクトリが存在しない場合に自動生成する関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.24.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-004-IN01` | dirPathパラメータ | 入力パラメータ `dirPath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.24.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-004-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.24.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ディレクトリ作成失敗時 | `ERR-SYS-001` |

## 2.25 INT-SRV-005 runMarpCliSafe

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Marp CLI 出力の安全実行ラッパー（stdout の完全保護）関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.25.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-005-IN01` | argsパラメータ | 入力パラメータ `args` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.25.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-005-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.25.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Marp CLIサブプロセス異常終了時 | `ERR-SYS-001` |

## 2.26 INT-SRV-006 renderMarkdownToHtmlAndPdf

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Marp CLI による公式高精度 PDF/HTML 出力関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.26.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-006-IN01` | mdFilepathパラメータ | 入力パラメータ `mdFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-006-IN02` | htmlFilepathパラメータ | 入力パラメータ `htmlFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-006-IN03` | pdfFilepathパラメータ | 入力パラメータ `pdfFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.26.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-006-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.26.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| HTMLまたはPDF描画失敗時 | `ERR-ENV-004` |

## 2.27 INT-SRV-007 renderMarkdownToPptx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | カスタムPPTXコンバーター（pptx_converter/convert.js）を安全に実行してPPTXを出力する関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.27.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-007-IN01` | mdFilepathパラメータ | 入力パラメータ `mdFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-007-IN02` | pptxFilepathパラメータ | 入力パラメータ `pptxFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.27.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-007-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.27.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| PPTX変換サブプロセス失敗時 | `ERR-SYS-999` |

## 2.28 INT-SRV-008 saveDeckAndRebuild

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | JSONマスター保存とPDF/HTML再ビルド共通処理関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.28.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-008-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-008-IN02` | deckパラメータ | 入力パラメータ `deck` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.28.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-008-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.28.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・パストラバーサル・`SLIDES_DIR` 外参照時 | `ERR-VAL-001` |
| スライドファイル保存または再構築失敗時 | `ERR-SYS-001` |

## 2.29 INT-SRV-010 mcpServerMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | サーバーメイン起動関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.29.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.29.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-010-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.29.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| MCPサーバー起動またはトランスポート接続失敗時 | `ERR-SYS-999` |

## 2.30 INT-ENG-002 cloneToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-ENG-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | トークンを正しく複製するためのヘルパー関数を定義します |
| 提供元 | `MOD-ENG-001` (`marp.config.js`) |
| 利用元 | `MOD-ENG-001` |

### 2.30.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-002-IN01` | tパラメータ | 入力パラメータ `t` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.30.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-ENG-002-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.30.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| トークン複製不能時 | `ERR-SYS-999` |

## 2.31 INT-PPT-003 resolveLocalOrDataImage

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ブラウザから取得した画像URL（file://, data:, 相対パス等）をローカルファイルパスまたはData URIへ正規化する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.31.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-003-IN01` | rawSrcパラメータ | 入力パラメータ `rawSrc` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-003-IN02` | baseDirパラメータ | 入力パラメータ `baseDir` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.31.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-003-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.31.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 画像ファイル不在または不正パス時 | `ERR-NOT-001` |

## 2.32 INT-PPT-004 rgbToHex

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | RGB/RGBA形式およびCSS Color 4形式のカラー文字列を6桁の16進数HEX（例: '1F497D'）へ変換する補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.32.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-004-IN01` | rgbパラメータ | 入力パラメータ `rgb` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.32.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-004-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.32.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正な色文字列解析時 | `ERR-VAL-001` |

## 2.33 INT-PPT-005 extractMathTree

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | MathJaxのSVG内にある <g data-mml-node="..."> または標準 <math> DOMから構造化MathMLツリーを抽出する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.33.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-005-IN01` | containerElパラメータ | 入力パラメータ `containerEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.33.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-005-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.33.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 数式DOM構造解析失敗時 | `ERR-SYS-999` |

## 2.34 INT-PPT-006 getCharFromDataC

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | MathJaxの path[data-c] からUnicode文字を復元する補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.34.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-006-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.34.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-006-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.34.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 文字コードポイント変換不能時 | `ERR-VAL-001` |

## 2.35 INT-PPT-007 walkStandardMml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 標準MathMLノードを再帰的にシリアライズする関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.35.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-007-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.35.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-007-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.35.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 標準MathMLノード走査失敗時 | `ERR-SYS-999` |

## 2.36 INT-PPT-008 walkMjxMml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | data-mml-node階層を再帰的に走査してMathMLツリーを構築する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.36.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-008-IN01` | gNodeパラメータ | 入力パラメータ `gNode` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.36.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-008-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.36.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| MathJaxノード走査失敗時 | `ERR-SYS-999` |

## 2.37 INT-PPT-009 findDirectMmlChildren

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 直下または子孫のdata-mml-node要素を収集する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.37.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-009-IN01` | parentパラメータ | 入力パラメータ `parent` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.37.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-009-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.37.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 子要素検索失敗時 | `ERR-SYS-999` |

## 2.38 INT-PPT-010 registerMathElement

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 数式要素（mjx-container または .katex または math）を登録し、プレースホルダートークン文字列を発行する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.38.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-010-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.38.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-010-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.38.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 数式プレースホルダ登録失敗時 | `ERR-SYS-999` |

## 2.39 INT-PPT-011 extractCleanText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 要素からインラインテキスト（数式トークン置換・<br>改行維持・太字/コード等のラン情報またはプレーン文字列）を抽出する補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.39.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-011-IN01` | rootElパラメータ | 入力パラメータ `rootEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.39.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-011-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.39.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| テキスト抽出失敗時 | `ERR-SYS-999` |

## 2.40 INT-PPT-012 walkTextDom

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ノードを再帰的に走査して文字列を組み立てます |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.40.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-012-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.40.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-012-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.40.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| テキストDOM走査失敗時 | `ERR-SYS-999` |

## 2.41 INT-PPT-013 getEffectiveFontSizePx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 要素の画面上の見た目（marp-auto-scaling等のSVGスケーリングを含む）に一致するフォントサイズ（px）を取得する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.41.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-013-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.41.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-013-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.41.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 計算済みフォントサイズ取得失敗時 | `ERR-SYS-999` |

## 2.42 INT-PPT-014 getTightTextRect

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | DOM Rangeを用いて要素内部で実際に描画されているテキスト文字列のタイトな外接矩形と行数を取得する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.42.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-014-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.42.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-014-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.42.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Range実寸計測失敗時 | `ERR-SYS-999` |

## 2.43 INT-PPT-015 estimateMeiryoSingleLineWidth

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Windows PowerPointのメイリオ（Meiryo）フォントで描画した際の1行あたりの必要横幅（px）を推定する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.43.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-015-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-015-IN02` | fontSizePxパラメータ | 入力パラメータ `fontSizePx` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-015-IN03` | isBoldパラメータ | 入力パラメータ `isBold` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.43.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-015-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.43.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 文字幅推定失敗時 | `ERR-SYS-999` |

## 2.44 INT-PPT-016 estimateWrappedLinesCount

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | メイリオ（Meiryo）または等幅フォント（Consolas）で指定横幅（availWidthPx）内にテキストを描画した際の折り返し総行数を厳密に推定する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.44.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-016-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-016-IN02` | fontSizePxパラメータ | 入力パラメータ `fontSizePx` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-016-IN03` | availWidthPxパラメータ | 入力パラメータ `availWidthPx` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-016-IN04` | isBoldパラメータ | 入力パラメータ `isBold` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-016-IN05` | isMonospaceパラメータ | 入力パラメータ `isMonospace` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.44.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-016-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.44.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 折り返し行数計算失敗時 | `ERR-SYS-999` |

## 2.45 INT-PPT-017 getNextSiblingTopBoundaryPx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 同一親コンテナ内で対象要素（el）の直下に配置されている次の可視ブロック要素の上端Y座標（スライド相対px）を取得する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.45.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-017-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-017-IN02` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-017-IN03` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.45.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-017-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.45.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 次要素境界座標算出失敗時 | `ERR-SYS-999` |

## 2.46 INT-PPT-018 rasterizeAvatarToPngDataUrl

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 会話アバター画像またはデフォルトシルエットアイコンをCanvas上で角丸・背景色付きのPNG Data URIへラスタライズする関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.46.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-018-IN01` | avatarImgパラメータ | 入力パラメータ `avatarImg` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-018-IN02` | bgHexColorパラメータ | 入力パラメータ `bgHexColor` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.46.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-018-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.46.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| アバター画像ラスタライズ失敗時 | `ERR-SYS-999` |

## 2.47 INT-PPT-019 getContainedImageRect

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コンテンツ画像（<img>）のobject-fit: contain実描画領域とPowerPoint互換画像ソースを取得する補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.47.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-019-IN01` | imgElパラメータ | 入力パラメータ `imgEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-019-IN02` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.47.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-019-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.47.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 画像内接矩形計算失敗時 | `ERR-SYS-999` |

## 2.48 INT-PPT-020 extractListItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | リスト要素（<ul> / <ol>）から階層付き箇条書きアイテム配列を抽出する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.48.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-020-IN01` | listElパラメータ | 入力パラメータ `listEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-020-IN02` | levelパラメータ | 入力パラメータ `level` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.48.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-020-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.48.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 箇条書き要素抽出失敗時 | `ERR-SYS-999` |

## 2.49 INT-PPT-021 extractCodeRuns

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コードブロック（<pre> / <marp-pre>）からシンタックスハイライト色を保持したテキストラン配列を抽出する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.49.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-021-IN01` | preElパラメータ | 入力パラメータ `preEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.49.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-021-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.49.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コードブロックラン抽出失敗時 | `ERR-SYS-999` |

## 2.50 INT-PPT-022 walkCode

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ノードを再帰走査して色付きテキストランを収集します |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.50.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-022-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-022-IN02` | inheritedColorパラメータ | 入力パラメータ `inheritedColor` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-022-IN03` | inheritedBoldパラメータ | 入力パラメータ `inheritedBold` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.50.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-022-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.50.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| シンタックスハイライト走査失敗時 | `ERR-SYS-999` |

## 2.51 INT-PPT-023 extractTableData

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | HTMLの <table> 要素からPptxGenJSの addTable 用の行・セル構造および寸法・スタイルを抽出する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.51.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-023-IN01` | tableElパラメータ | 入力パラメータ `tableEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-023-IN02` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.51.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-023-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.51.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 表構造データ抽出失敗時 | `ERR-SYS-999` |

## 2.52 INT-PPT-024 extractMermaidPrimitives

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | MermaidのSVG要素（div.mermaid > svg）を個別のネイティブPowerPoint図形・コネクタ線・テキストボックスへ分解抽出する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.52.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-024-IN01` | mermaidContainerパラメータ | 入力パラメータ `mermaidContainer` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-024-IN02` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.52.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-024-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.52.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Mermaid図形分解失敗時 | `ERR-SYS-999` |

## 2.53 INT-PPT-025 processContentBlock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 通常のブロック要素（p, ul, ol, pre, blockquote, table, div.mermaid等）を解析してスライド要素配列へ追加する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.53.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-025-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-025-IN02` | headerTagパラメータ | 入力パラメータ `headerTag` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-025-IN03` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-025-IN04` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-PPT-025-IN05` | slideObjパラメータ | 入力パラメータ `slideObj` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.53.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-025-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.53.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ブロック要素変換失敗時 | `ERR-SYS-999` |

## 2.54 INT-PPT-026 flushInlineNodes

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 蓄積されたインラインノード群を1つのテキストボックスとして出力する補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.54.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.54.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-026-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.54.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| インラインテキスト確定処理失敗時 | `ERR-SYS-999` |

## 2.55 INT-PPT-027 calcListRequiredHeightPx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定されたスケール倍率（scale）でPowerPoint（Meiryo）描画時のリスト総必要高さ（px）を計算する補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/convert.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.55.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-027-IN01` | scaleパラメータ | 入力パラメータ `scale` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.55.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-027-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.55.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 箇条書き必要高さ計算失敗時 | `ERR-SYS-999` |

## 2.56 INT-PPT-028 escapeXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | XML特殊文字（&, <, >, ", '）を安全にエスケープする補助関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/omml.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.56.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-028-IN01` | strパラメータ | 入力パラメータ `str` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.56.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-028-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.56.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| XML文字列変換失敗時 | `ERR-VAL-001` |

## 2.57 INT-PPT-029 convertMmlNodesToOmmlXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 構造化MathMLノード配列をOffice MathML（OMML）XML文字列へ再帰的に変換する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/omml.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.57.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-029-IN01` | nodesパラメータ | 入力パラメータ `nodes` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.57.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-029-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.57.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 数式ノード配列変換失敗時 | `ERR-SYS-999` |

## 2.58 INT-PPT-030 convertMmlNodeToOmmlXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 単一の構造化MathMLノードをOffice MathML（OMML）XML文字列へ変換する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/omml.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.58.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-030-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.58.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-030-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.58.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 単一数式ノード変換失敗時 | `ERR-SYS-999` |

## 2.59 INT-PPT-031 buildOfficeMathXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-PPT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 構造化MathMLオブジェクトまたはフォールバックTeX文字列から完全な <a14:m> ブロックXMLを生成する関数です |
| 提供元 | `MOD-PPT-001` (`pptx_converter/omml.js`) |
| 利用元 | `MOD-PPT-001` |

### 2.59.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-031-IN01` | mathEntryパラメータ | 入力パラメータ `mathEntry` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.59.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-PPT-031-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.59.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| OMMLルートXML生成失敗時 | `ERR-SYS-999` |

## 2.60 INT-DOC-002 readRuleTable

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 規約表（指定見出し章の表の第1列に書かれたバッククォート付き語）を読み出す関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.60.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-002-IN01` | pathパラメータ | 入力パラメータ `path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-002-IN02` | heading_keywordパラメータ | 入力パラメータ `heading_keyword` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.60.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-002-OUT01` | 実行結果 | 返却値（`Optional[Set[str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.60.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 規約図書不在時 | `ERR-NOT-001` |

## 2.61 INT-DOC-003 parseFrontmatter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Frontmatter を解析し、キー辞書と本文開始行番号（0始まり）を返す関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.61.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-003-IN01` | linesパラメータ | 入力パラメータ `lines` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.61.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-003-OUT01` | 実行結果 | 返却値（`Tuple[Dict[str, str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.61.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Frontmatter構文不適合時 | `ERR-VAL-001` |

## 2.62 INT-DOC-004 computeFenceFlags

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 各行がフェンスドコードブロック内かどうかのフラグ列を返す関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.62.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-004-IN01` | linesパラメータ | 入力パラメータ `lines` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-004-IN02` | startパラメータ | 入力パラメータ `start` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.62.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-004-OUT01` | 実行結果 | 返却値（`List[bool]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.62.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コードフェンス走査失敗時 | `ERR-SYS-999` |

## 2.63 INT-DOC-005 listHeadings

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 図書の見出し本文（番号付き文字列）の一覧を返す関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.63.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-005-IN01` | pathパラメータ | 入力パラメータ `path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.63.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-005-OUT01` | 実行結果 | 返却値（`List[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.63.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象図書読込失敗時 | `ERR-NOT-001` |

## 2.64 INT-DOC-006 judgeId

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ID文字列が種別・副種別の規約に適合するか判定し、不適合の理由を返す関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.64.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-006-IN01` | matchパラメータ | 入力パラメータ `match` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-006-IN02` | ledgerパラメータ | 入力パラメータ `ledger` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.64.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-006-OUT01` | 実行結果 | 返却値（`Optional[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.64.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ID種別または分類コード未登録時 | `ERR-VAL-001` |

## 2.65 INT-DOC-007 checkFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 1つの図書を検査し、エラー一覧とID定義一覧を返す関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.65.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-007-IN01` | pathパラメータ | 入力パラメータ `path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-007-IN02` | relパラメータ | 入力パラメータ `rel` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-007-IN03` | stemsパラメータ | 入力パラメータ `stems` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-007-IN04` | forbiddenパラメータ | 入力パラメータ `forbidden` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-007-IN05` | ledgerパラメータ | 入力パラメータ `ledger` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.65.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-007-OUT01` | 実行結果 | 返却値（`Tuple[List[str], List[Tuple[str, int]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.65.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設計図書個別構文違反検出時 | `ERR-VAL-001` |

## 2.66 INT-DOC-001 verifyDocSyntax

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 規約図書を読み込んで docs 配下の対象図書全体を検査する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.66.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-001-IN01` | docs_rootパラメータ | 入力パラメータ `docs_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-001-IN02` | rules_rootパラメータ | 入力パラメータ `rules_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.66.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-001-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.66.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 規約または対象ディレクトリ不在時 | `ERR-NOT-001` |

## 2.67 INT-DOC-008 verifyDocSyntaxMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | メインエントリポイント関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.67.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-008-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.67.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-008-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.67.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 入力ディレクトリ不在時終了コード2 | `ERR-NOT-001` |

## 2.68 INT-DOC-009 extractIds

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | テキスト全体から指定パターンのIDを一意に抽出する補助関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.68.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-009-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-009-IN02` | patternパラメータ | 入力パラメータ `pattern` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.68.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-009-OUT01` | 実行結果 | 返却値（`Set[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.68.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 正規表現抽出失敗時 | `ERR-SYS-999` |

## 2.69 INT-DOC-019 extractActiveAndAllIds

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 設計図書テキストから全ID集合およびDeprecatedを除いた有効ID集合を抽出する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.69.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-019-IN01` | doc_textパラメータ | 入力パラメータ `doc_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-019-IN02` | id_patternパラメータ | 入力パラメータ `id_pattern` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.69.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-019-OUT01` | 実行結果 | 返却値（`Tuple[Set[str], Set[str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.69.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 有効IDおよびDeprecated除外抽出失敗時 | `ERR-SYS-999` |

## 2.70 INT-DOC-010 parseProjectRtm

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 正本要件追跡マトリクス（01_traceability_matrix.md）のテーブル行を解析する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.70.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-010-IN01` | rtm_textパラメータ | 入力パラメータ `rtm_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.70.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-010-OUT01` | 実行結果 | 返却値（`Dict[str, Dict[str, Set[str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.70.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| RTMテーブル行解析失敗時 | `ERR-VAL-001` |

## 2.71 INT-DOC-011 verifyProjectDocsRtm

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 正本設計図書群におけるID整合性と双方向トレーサビリティを検証する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.71.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-011-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.71.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-011-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int], Dict[str, Set[str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.71.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 正本設計図書欠落または双方向RTM断絶時 | `ERR-NOT-002` |

## 2.72 INT-DOC-012 verifyPbiBacklog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PBI管理ディレクトリおよびPBIファイルの構文・トレーサビリティ・平易「解説」章（`todo/`・`in_progress/`・`PBI-050` 以降の `done/`）を検証する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.72.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-012-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-012-IN02` | rtm_textパラメータ | 入力パラメータ `rtm_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-012-IN03` | defined_setsパラメータ | 入力パラメータ `defined_sets` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.72.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-012-OUT01` | 実行結果 | 返却値（`Tuple[List[str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.72.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| PBI管理構造またはAC形式不適合時 | `ERR-VAL-001` |

## 2.73 INT-DOC-013 extractDeclaredFunctions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | extract_declared_functions の処理を実行する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.73.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-013-IN01` | file_pathパラメータ | 入力パラメータ `file_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.73.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-013-OUT01` | 実行結果 | 返却値（`List[Tuple[str, int, Set[str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.73.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ソースコードASTまたは宣言関数抽出失敗時 | `ERR-SYS-999` |

## 2.74 INT-DOC-014 verifyCodeTraceTags

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | verify_code_trace_tags の処理を実行する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.74.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-014-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-014-IN02` | defined_setsパラメータ | 入力パラメータ `defined_sets` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.74.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-014-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.74.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 順方向未実装または逆方向未記載関数検出時 | `ERR-VAL-001` |

## 2.75 INT-DOC-015 verifyDocSyntaxFiles

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 設計図書の記述構文検査器 (verify_doc_syntax.py) を呼び出して構文違反を集計する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.75.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-015-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.75.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-015-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.75.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 構文検査器不在または構文違反検出時 | `ERR-NOT-002` |

## 2.76 INT-DOC-016 verifyAntigravityConfigs

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Antigravity 2.0 用のスキル (SKILL.md)・ルール・MCP設定の構文を検証する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.76.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-016-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.76.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-016-OUT01` | 実行結果 | 返却値（`Tuple[List[str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.76.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スキル・ルール上限超過またはMCP設定不備時 | `ERR-VAL-001` |

## 2.77 INT-DOC-017 verifyCustomFiles

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | カスタム指定されたファイル群に対するRTM検査を実行する関数です |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.77.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-017-IN01` | req_fileパラメータ | 入力パラメータ `req_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-017-IN02` | design_fileパラメータ | 入力パラメータ `design_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-017-IN03` | test_fileパラメータ | 入力パラメータ `test_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-017-IN04` | rtm_fileパラメータ | 入力パラメータ `rtm_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.77.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-017-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.77.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| カスタム指定RTM関連ファイル不整合時 | `ERR-NOT-001` |

## 2.78 INT-DOC-018 verifyRtmMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | メインエントリポイント関数を定義します（`all` モード時は `verify_explanation_documents` による5種ひな型・レポート平易「解説」章検証を含む） |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.78.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-018-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.78.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-018-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.78.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| CLI引数不備またはトレーサビリティ違反検出時 | `ERR-VAL-001` |

## 2.79 INT-AUT-007 slugifyTitle

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | スラッグ文字列を英小文字とハイフンのみのケバブケースへ正規化する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.79.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-007-IN01` | titleパラメータ | 入力パラメータ `title` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-007-IN02` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.79.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-007-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.79.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| タイトル正規化不能時 | `ERR-VAL-001` |

## 2.80 INT-AUT-010 selectNextPriorityIssue

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 未対応Issue群から依存関係と優先度ラベルに基づいて次タスクを選定する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.80.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-010-IN01` | issuesパラメータ | 入力パラメータ `issues` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-010-IN02` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-010-IN03` | ai_actorパラメータ | 入力パラメータ `ai_actor` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.80.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-010-OUT01` | 実行結果 | 返却値（`Optional[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.80.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 着手可能Issue不在時 | `ERR-NOT-002` |

## 2.81 INT-AUT-011 applyMaintainerFeedback

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 日報やコメントに記述されたメンテナーの非同期指示からHTMLコメント・コードフェンス・Markdown引用行・インラインコードおよびプレースホルダID（`HC-xx-01` 等含む）を除外した上で、`[APPROVE]`・`[REJECT]`・`[PRIORITY]`・`[RESTACK]`・`[DROP]`・`[RESOLVE]` の実指示のみを解析して状態辞書（任意 `source_id` 粒度情報含む）へ反映する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.81.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-011-IN01` | feedback_textパラメータ | 入力パラメータ `feedback_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-011-IN02` | current_stateパラメータ | 入力パラメータ `current_state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.81.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-011-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.81.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 指示タグ書式不適合時 | `ERR-VAL-001` |

## 2.82 INT-AUT-008 verifyGithubIdentityGate

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 事前アカウント検証ゲート（Pre-Execution Identity Gate）を検証する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.82.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-008-IN01` | actual_loginパラメータ | 入力パラメータ `actual_login` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-008-IN02` | actual_idパラメータ | 入力パラメータ `actual_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-008-IN03` | expected_loginパラメータ | 入力パラメータ `expected_login` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-008-IN04` | expected_idパラメータ | 入力パラメータ `expected_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.82.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-008-OUT01` | 実行結果 | 返却値（`Tuple[bool, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.82.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GitHubアカウント期待値不一致または未認証時 | `ERR-VAL-005` |

## 2.83 INT-AUT-009 autonomousDevLoopMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | CLIエントリポイント関数です（`run-daemon` サブコマンドでは `--state-json` 省略時に `daemon.state_file_path` 設定を安全解決し、`validate-doc` サブコマンドで5種ドキュメントの平易解説章を検証する） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.83.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-009-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.83.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-009-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.83.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| サブコマンド実行失敗時 | `ERR-SYS-999` |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` |

## 2.84 INT-AUT-012 collectBacklogSummary

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | バックログディレクトリ（todo / in_progress / done）からPBI情報を収集する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.84.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-012-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.84.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-012-OUT01` | 実行結果 | 返却値（`Dict[str, List[Dict[str, str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.84.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| バックログディレクトリ走査失敗時 | `ERR-SYS-001` |

## 2.85 INT-AUT-013 renderTemplateText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | テンプレート文字列内の {{KEY}} プレースホルダを辞書値で置換する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.85.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-013-IN01` | template_textパラメータ | 入力パラメータ `template_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-013-IN02` | replacementsパラメータ | 入力パラメータ `replacements` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.85.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-013-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.85.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| テンプレート置換処理異常時 | `ERR-VAL-001` |

## 2.86 INT-AUT-014 resolveDailySlot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定時刻（07:30 / 11:50 / 18:00 等）から日報スロット情報を解決する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.86.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-014-IN01` | time_jstパラメータ | 入力パラメータ `time_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-014-IN02` | configパラメータ | 入力パラメータ `config` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.86.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-014-OUT01` | 実行結果 | 返却値（`Tuple[str, str, str, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.86.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 時刻文字列解析失敗時 | `ERR-VAL-001` |

## 2.87 INT-AUT-015 generateReportsMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | CLIエントリポイント関数です |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.87.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-015-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.87.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-015-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.87.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| レポート生成失敗時 | `ERR-SYS-999` |

## 2.88 INT-AUT-016 emitDaemonLog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コンソール（PowerShell等）へリアルタイム進捗ログを即時フラッシュ出力する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.88.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-016-IN01` | messageパラメータ | 入力パラメータ `message` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-016-IN02` | verboseパラメータ | 入力パラメータ `verbose` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-016-IN03` | now_jstパラメータ | 入力パラメータ `now_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.88.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-016-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.88.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 標準エラー出力失敗時 | `ERR-SYS-999` |

## 2.89 INT-AUT-017 isRunningInContainer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 現在のプロセスがDockerコンテナ内部で実行されているかを判定する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.89.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.89.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-017-OUT01` | 実行結果 | 返却値（`bool` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.89.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コンテナ環境判定例外時 | `ERR-SYS-999` |

## 2.90 INT-AUT-018 normalizeDaemonState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デーモン状態辞書を初期値（`local_stack`, `processed_stack_directives`, `pending_stack_directives`, `restack_requests`, `drop_stack_targets`, `resolved_hc_ids` 等を含む）付きで正規化する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.90.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-018-IN01` | raw_stateパラメータ | 入力パラメータ `raw_state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.90.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-018-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.90.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 状態辞書型変換失敗時 | `ERR-VAL-001` |

## 2.91 INT-AUT-019 getDefaultAgentProviders

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | autonomous_config.jsonと完全一致する全組み込みCLIエージェントプロバイダ定義辞書（`stage_a`・`review_gate`・`review_ai`・`stage_b` 含む）を返す補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.91.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.91.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-019-OUT01` | 実行結果 | 返却値（`Dict[str, Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.91.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 既定プロバイダ辞書生成失敗時 | `ERR-SYS-999` |

## 2.92 INT-AUT-020 loadAutonomousConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 自律開発設定ファイル（autonomous_config.json）を読み込み、不在時は `multi_agent_gate.enable_ai_stage_a_review: True` およびトップレベルworker_commandsを空辞書{}としたフォールバック辞書を返す補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.92.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-020-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.92.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-020-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.92.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設定JSON構文エラー時 | `ERR-VAL-001` |

## 2.93 INT-AUT-021 getOsStandardCliPaths

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | OS別の標準インストールディレクトリから指定プロバイダのCLI実行ファイルを探索する内部補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.93.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-021-IN01` | provider_nameパラメータ | 入力パラメータ `provider_name` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.93.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-021-OUT01` | 実行結果 | 返却値（`List[Path]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.93.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 標準実行パス一覧構築失敗時 | `ERR-ENV-004` |

## 2.94 INT-AUT-022 resolveAgentCliExecutable

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定されたCLIエージェントプロバイダの実行バイナリパスを解決・検証する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.94.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-022-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-022-IN02` | agent_providerパラメータ | 入力パラメータ `agent_provider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-022-IN03` | which_fnパラメータ | 入力パラメータ `which_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.94.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-022-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.94.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| CLIバイナリ未検出時 | `ERR-ENV-004` |

## 2.95 INT-AUT-023 resolveAgyExecutable

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 後方互換およびAntigravity特化呼び出し用のエイリアス補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.95.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-023-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-023-IN02` | which_fnパラメータ | 入力パラメータ `which_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.95.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-023-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.95.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| agyバイナリ未検出時 | `ERR-ENV-004` |

## 2.96 INT-AUT-024 resolveWorkerCommandTemplates

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | プロバイダ固有worker_commandsを正本とし、トップレベルdaemon.worker_commandsによるユーザーカスタム上書き（未指定キーはプロバイダ定義で補完）を適用してテンプレート辞書を解決する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.96.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-024-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-024-IN02` | agent_providerパラメータ | 入力パラメータ `agent_provider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.96.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-024-OUT01` | 実行結果 | 返却値（`Dict[str, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.96.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コマンドテンプレート未設定時 | `ERR-ENV-004` |

## 2.97 INT-AUT-025 pbiMatchesIssue

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PBIファイルが指定されたIssue番号に対応しているか判定する内部補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.97.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-025-IN01` | pbi_fileパラメータ | 入力パラメータ `pbi_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-025-IN02` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-025-IN03` | require_explicit_matchパラメータ | 厳密一致モードフラグ（既定値 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.97.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-025-OUT01` | 実行結果 | 返却値（`bool` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.97.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| PBIファイル読込不能時 | `ERR-NOT-002` |

## 2.98 INT-AUT-026 discoverGeneratedPbiPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Stage A/B ワーカー実行後にリポジトリ内（todo / in_progress / done）に生成されたPBIファイルを探索する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.98.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-026-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-026-IN02` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-026-IN03` | explicit_pathパラメータ | 入力パラメータ `explicit_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-026-IN04` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.98.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-026-OUT01` | 実行結果 | 返却値（`Optional[Path]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.98.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象PBI探索不能時 | `ERR-NOT-002` |

## 2.99 INT-AUT-027 decodeSubprocessOutput

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | サブプロセスの標準出力・標準エラー出力バイト列をUTF-8およびシステムロケール（CP932等）に対応して安全に文字列化する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.99.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-027-IN01` | raw_bytesパラメータ | 入力パラメータ `raw_bytes` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.99.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-027-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.99.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 出力バイト列デコード不能時 | `ERR-SYS-999` |

## 2.100 INT-AUT-028 runConfiguredDodCommands

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 設定ファイル（autonomous_config.json）の dod_commands を順次実行してDoD合否を判定する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.100.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-028-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-028-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-028-IN03` | dod_commandsパラメータ | 入力パラメータ `dod_commands` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.100.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-028-OUT01` | 実行結果 | 返却値（`Tuple[bool, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.100.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| DoD検証コマンド非ゼロ終了時 | `ERR-SYS-999` |

## 2.101 INT-AUT-029 resolveGithubToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 環境変数または .env ファイルからGitHub認証トークンを解決する内部補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.101.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-029-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.101.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-029-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.101.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 認証トークン未設定時 | `ERR-NOT-002` |

## 2.102 INT-AUT-030 parseBlockedByFromBody

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Issue本文からブロック元Issue番号（Blocked by #xx / Depends on #xx）を抽出する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.102.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-030-IN01` | body_textパラメータ | 入力パラメータ `body_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.102.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-030-OUT01` | 実行結果 | 返却値（`List[int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.102.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 依存関係テキスト解析異常時 | `ERR-VAL-001` |

## 2.103 INT-AUT-031 fetchOpenIssuesFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GitHub REST API から対象リポジトリの Open Issue 一覧を自動取得する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.103.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-031-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-031-IN02` | github_repoパラメータ | 入力パラメータ `github_repo` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-031-IN03` | timeout_secパラメータ | 入力パラメータ `timeout_sec` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-031-IN04` | urlopen_fnパラメータ | 入力パラメータ `urlopen_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.103.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-031-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.103.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GitHub API通信失敗時 | `ERR-SYS-999` |

## 2.104 INT-AUT-036 checkAndEmitScheduledReports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 時計監視（JST）により定時レポート（日報3回・水曜週報）の到来を判定して直接生成する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.104.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-036-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-036-IN02` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-036-IN03` | now_jstパラメータ | 入力パラメータ `now_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.104.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-036-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.104.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| レポートテンプレート不在時 | `ERR-NOT-002` |

## 2.105 INT-AUT-032 scanAndApplyDailyFeedbacks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 日報および週報ディレクトリ配下のメンテナー指示コメントを定期スキャンして状態へ反映する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.105.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-032-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-032-IN02` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.105.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-032-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.105.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 日週報ディレクトリ走査例外時 | `ERR-NOT-002` |
| `daily_report.output_dir` または `weekly_report.output_dir` がリポジトリ外脱出・絶対パス・NUL文字を含む場合 | `ERR-VAL-006` |

## 2.106 INT-AUT-033 defaultStageADrafter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | シミュレーション・テスト明示指定時（allow_builtin_fallback=True）のみ使用する `## 0. 解説` 4項目付きStage A起票補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.106.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-033-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-033-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-033-IN03` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.106.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-033-OUT01` | 実行結果 | 返却値（`Path` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.106.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| シミュレーションPBI生成失敗時 | `ERR-SYS-001` |

## 2.107 INT-AUT-037 executeStatelessWorkerStage

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 1工程（stage_a / review_gate / review_ai / stage_b）ごとに独立したステートレスワーカーを実行・破棄する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.107.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-037-IN01` | stage_nameパラメータ | 入力パラメータ `stage_name` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN03` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN04` | agent_roleパラメータ | 入力パラメータ `agent_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN05` | pbi_pathパラメータ | 入力パラメータ `pbi_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN06` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN07` | worker_runnerパラメータ | 入力パラメータ `worker_runner` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN08` | worker_cmd_templateパラメータ | 入力パラメータ `worker_cmd_template` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN09` | agent_providerパラメータ | 入力パラメータ `agent_provider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN10` | allow_builtin_fallbackパラメータ | 入力パラメータ `allow_builtin_fallback` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-037-IN11` | その他オプション群 | 追加制御パラメータ（`which_fn`, `drafter_role`, `repo_id` 等） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.107.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-037-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.107.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| CLIバイナリ未導入またはワーカー異常終了時 | `ERR-ENV-004` |

## 2.108 INT-AUT-034 generatePrDraftFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `scripts/autonomous_config.json` の `daemon.pr_drafts_dir`（既定 `docs/reports/pr_drafts`）を安全解決し、`## 0. 解説` 4項目を含むPRテンプレート（`.github/pull_request_template.md`）準拠のPRドラフトMarkdownを生成する補助関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.108.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-034-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-034-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-034-IN03` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-034-IN04` | pbi_rel_pathパラメータ | 入力パラメータ `pbi_rel_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.108.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-034-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.108.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| PRドラフト書込失敗時 | `ERR-SYS-001` |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` |

## 2.109 INT-AUT-038 runMasterOrchestratorDaemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 常駐Pythonオーケストレーターデーモンのメインループを実行する関数です |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.109.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-038-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN02` | issuesパラメータ | 入力パラメータ `issues` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN03` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN04` | max_iterationsパラメータ | 入力パラメータ `max_iterations` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN05` | poll_interval_secondsパラメータ | 入力パラメータ `poll_interval_seconds` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN06` | now_jst_providerパラメータ | 入力パラメータ `now_jst_provider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN07` | drafter_roleパラメータ | 入力パラメータ `drafter_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN08` | reviewer_roleパラメータ | 入力パラメータ `reviewer_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN09` | developer_roleパラメータ | 入力パラメータ `developer_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN10` | max_stage_a_retryパラメータ | 入力パラメータ `max_stage_a_retry` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-038-IN11` | その他オプション群 | 追加制御パラメータ（`max_concurrent_issues`, `github_repo`, `fetch_github_issues`, `github_fetcher`, `actual_github_login`, `actual_github_id`, `worker_runner`, `worker_commands`, `agent_provider`, `allow_builtin_fallback`, `which_fn`, `dod_checker`, `run_configured_dod`, `verbose`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.109.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-038-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.109.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 常駐ループ内想定外例外時 | `ERR-SYS-999` |

## 2.110 INT-AUT-035 autonomousDaemonMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | CLIエントリポイント関数です（`--state-json` 省略時は `daemon.state_file_path` 設定を安全解決する） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.110.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-035-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.110.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-035-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.110.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| デーモンCLI起動失敗時 | `ERR-SYS-999` |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` |

## 2.111 INT-AUT-039 notifySseSubscribers

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 状態変更発生時にSSE購読中の全クライアントへ更新を通知する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.111.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.111.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-039-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.111.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| SSE条件変数通知失敗時 | `ERR-SYS-999` |

## 2.112 INT-AUT-040 loadGuiConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバー（`done_lane_max_items` 正規化含む）・マルチリポジトリ・環境監視の設定を既定値補完付きで読み込む補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.112.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-040-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.112.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-040-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.112.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GUI設定マージ異常時 | `ERR-VAL-001` |

## 2.113 INT-AUT-041 fetchOpenPullsFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GitHub REST API からオープン中Pull Request一覧を取得する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.113.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-041-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-041-IN02` | github_repoパラメータ | 入力パラメータ `github_repo` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-041-IN03` | timeout_secパラメータ | 入力パラメータ `timeout_sec` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-041-IN04` | urlopen_fnパラメータ | 入力パラメータ `urlopen_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.113.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-041-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.113.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GitHub Pulls API通信失敗時 | `ERR-SYS-999` |

## 2.114 INT-AUT-042 getCachedGithubItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | TTLキャッシュ付きで対象リポジトリのOpen IssueおよびOpen PRを取得する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.114.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-042-IN01` | kindパラメータ | 入力パラメータ `kind` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-042-IN02` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-042-IN03` | repo_idパラメータ | 入力パラメータ `repo_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-042-IN04` | ttl_secondsパラメータ | 入力パラメータ `ttl_seconds` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-042-IN05` | fetcher_fnパラメータ | 入力パラメータ `fetcher_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-042-IN06` | use_cacheパラメータ | 入力パラメータ `use_cache` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.114.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-042-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.114.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| TTLキャッシュ参照または再取得失敗時 | `ERR-SYS-999` |

## 2.115 INT-AUT-043 loadStateFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 状態JSONファイルパスを安全に読み込み正規化する補助関数です（Windows一時ロックおよび部分読取 `JSONDecodeError` 発生時は最大4回・初期0.03秒の指数バックオフで再試行する） |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.115.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-043-IN01` | state_pathパラメータ | 入力パラメータ `state_path`、および任意リトライ設定（`max_retries=4`, `base_delay_sec=0.03`, `sleep_fn`） | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.115.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-043-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.115.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 状態JSON不在または破損時 | `ERR-NOT-002` |

## 2.116 INT-AUT-044 computeElapsedSeconds

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ISO8601 JST日時文字列から基準日時までの経過秒数を安全に算出する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.116.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-044-IN01` | started_at_jstパラメータ | 入力パラメータ `started_at_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-044-IN02` | now_dtパラメータ | 入力パラメータ `now_dt` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-044-IN03` | fallback_elapsedパラメータ | 入力パラメータ `fallback_elapsed` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.116.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-044-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.116.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ISO8601時刻解析失敗時 | `ERR-VAL-001` |

## 2.117 INT-AUT-045 mapStageToKanban

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ステージ名から4列カンバン（waiting / design_review / implement_verify / done_pr）と進捗率へ写像する補助関数です（`stage_b_review` は `implement_verify`, `87` へ写像） |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.117.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-045-IN01` | current_stageパラメータ | 入力パラメータ `current_stage` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-045-IN02` | stage_statusパラメータ | 入力パラメータ `stage_status` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.117.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-045-OUT01` | 実行結果 | 返却値（`Tuple[str, int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.117.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未定義工程ステータス入力時 | `ERR-VAL-001` |

## 2.118 INT-AUT-046 parseReportFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | レポートMarkdownファイルのFrontmatter簡易解析を行い、HTMLコメント・コードフェンス・Markdown引用行を除外した実本文基準（拡張日報 `### 3.3` 空時 `acknowledged` 互換含む）で未解決エスカレーション件数（確定仮定ID `ASM-\d{3}` 含む）および返答状態を抽出する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.118.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-046-IN01` | file_pathパラメータ | 入力パラメータ `file_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-046-IN02` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-046-IN03` | report_typeパラメータ | 入力パラメータ `report_type` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-046-IN04` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.118.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-046-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.118.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| レポートMarkdown読込失敗時 | `ERR-NOT-002` |

## 2.119 INT-AUT-047 listAllReports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 設定ファイルの `daily_report.output_dir` / `weekly_report.output_dir`（既定 `docs/reports/{daily,weekly}/`）配下の全レポート一覧を新しい順で収集する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.119.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-047-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-047-IN02` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-047-IN03` | report_type_filterパラメータ | 入力パラメータ `report_type_filter` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-047-IN04` | include_bodyパラメータ | 入力パラメータ `include_body` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.119.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-047-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.119.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| レポートディレクトリ不在時 | `ERR-NOT-002` |
| 設定 `output_dir` がリポジトリ外脱出・絶対パス・NUL文字を含む場合 | `ERR-VAL-006` |

## 2.120 INT-AUT-048 resolveReportFilePath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | report_id の書式検証と許可ディレクトリ配下の実ファイルパス解決を行う補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.120.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-048-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-048-IN02` | report_idパラメータ | 入力パラメータ `report_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.120.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-048-OUT01` | 実行結果 | 返却値（`Path` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.120.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正レポートIDまたはパストラバーサル検知時 | `ERR-VAL-006` |

## 2.121 INT-AUT-049 atomicWriteText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Markdownファイルを一時ファイル置換で原子的にUTF-8保存する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.121.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-049-IN01` | target_pathパラメータ | 入力パラメータ `target_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-049-IN02` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.121.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-049-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.121.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 一時ファイル書込または原子置換失敗時 | `ERR-SYS-001` |

## 2.122 INT-AUT-050 jsonResponse

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | JSONエラーレスポンスバイト列とステータスを構築する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.122.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-050-IN01` | status_codeパラメータ | 入力パラメータ `status_code` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-050-IN02` | payloadパラメータ | 入力パラメータ `payload` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.122.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-050-OUT01` | 実行結果 | 返却値（`Tuple[int, str, bytes, Dict[str, str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.122.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| JSONシリアライズ失敗時 | `ERR-SYS-999` |

## 2.123 INT-AUT-051 updateRepositoriesConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | リポジトリ設定配列および `daemon` 統合設定（PUT /api/v1/config/repositories）の `branch_strategy`（`"local_stacked"`/`"current_branch"`）、`poll_interval_seconds`（`5〜3600`）、`model_name`・`thinking_level` カタログホワイトリスト、9工程別 `stage_agents`、ならびに `validateRepositoriesConcurrencyPolicy`（`INT-AUT-178`：有効リポジトリ単位 `local_stacked=1` 制約および全有効リポジトリ合算 `1〜10`、`bool`/`float`/非数値拒否）を検証し、唯一の変更口設定ファイル `scripts/autonomous_config.json`（`daemon.*` と `repositories[0].*` 同期）を原子的更新する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.123.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-051-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-051-IN02` | body_objパラメータ | 入力パラメータ `body_obj` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.123.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-051-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.123.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リポジトリ設定書式・`branch_strategy`（未定義・非文字列・空文字 `""` 含む）・型不正（`bool`/`float`/非整数）・リポジトリ単位/合算並行上限（`1〜10`）・パス検証違反時 | `ERR-VAL-006` |

## 2.124 INT-AUT-055 handleGuiHttpRequest

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIのHTTP/SSEリクエストを受け取り認証・Origin・パス検証後に各処理へルーティングする関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.124.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-055-IN01` | methodパラメータ | 入力パラメータ `method` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN02` | raw_pathパラメータ | 入力パラメータ `raw_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN03` | headersパラメータ | 入力パラメータ `headers` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN04` | body_bytesパラメータ | 入力パラメータ `body_bytes` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN05` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN06` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN07` | fetch_githubパラメータ | 入力パラメータ `fetch_github` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN08` | now_jstパラメータ | 入力パラメータ `now_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN09` | github_issues_fetcherパラメータ | 入力パラメータ `github_issues_fetcher` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN10` | github_prs_fetcherパラメータ | 入力パラメータ `github_prs_fetcher` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN11` | github_closed_issues_fetcherパラメータ | 任意注入のClosed Issue取得関数 `github_closed_issues_fetcher` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-055-IN12` | github_closed_pulls_fetcherパラメータ | 任意注入のClosed PR取得関数 `github_closed_pulls_fetcher` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.124.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-055-OUT01` | 実行結果 | 返却値（`Tuple[int, str, bytes, Dict[str, str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.124.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 認証不一致・Origin不正・静的パス逸脱時・設定パス（`daemon.state_file_path` 等）境界違反時 | `ERR-VAL-006` |

## 2.125 INT-AUT-052 createGuiHttpServer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | スレッド対応GUI HTTP/SSEサーバーを生成するファクトリ関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.125.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-052-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN02` | hostパラメータ | 入力パラメータ `host` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN03` | portパラメータ | 入力パラメータ `port` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN04` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN05` | fetch_githubパラメータ | 入力パラメータ `fetch_github` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN06` | github_issues_fetcherパラメータ | 入力パラメータ `github_issues_fetcher` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN07` | github_prs_fetcherパラメータ | 入力パラメータ `github_prs_fetcher` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN08` | github_closed_issues_fetcherパラメータ | 任意注入のClosed Issue取得関数 `github_closed_issues_fetcher` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-052-IN09` | github_closed_pulls_fetcherパラメータ | 任意注入のClosed PR取得関数 `github_closed_pulls_fetcher` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.125.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-052-OUT01` | 実行結果 | 返却値（`ThreadingHTTPServer` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.125.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ソケットバインド失敗時 | `ERR-ENV-004` |
| SSE接続時に設定 `daemon.state_file_path` へ不正パス・境界外パスが指定されていた場合 | `ERR-VAL-006` |

## 2.126 INT-AUT-053 serveGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバーを起動し終了まで待機する公開エントリー関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.126.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-053-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-053-IN02` | hostパラメータ | 入力パラメータ `host` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-053-IN03` | portパラメータ | 入力パラメータ `port` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-053-IN04` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-053-IN05` | fetch_githubパラメータ | 入力パラメータ `fetch_github` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.126.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-053-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.126.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GUIサーバー起動失敗時 | `ERR-ENV-004` |

## 2.127 INT-AUT-054 autonomousGuiServerMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | CLIエントリポイント関数です |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.127.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-054-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.127.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-054-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.127.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| CLI引数解析または起動異常時 | `ERR-SYS-999` |

## 2.128 INT-AUT-056 maskSensitiveText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 文字列および入れ子データからホスト固有絶対パスとトークンをマスクする補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.128.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-056-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.128.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-056-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.128.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| マスク置換例外時 | `ERR-SYS-999` |

## 2.129 INT-AUT-057 sanitizePayload

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 辞書や配列の全文字列値に対して再帰的にホストパス・トークンマスクを適用する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.129.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-057-IN01` | payloadパラメータ | 入力パラメータ `payload` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.129.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-057-OUT01` | 実行結果 | 返却値（`Any` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.129.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 再帰サニタイズ例外時 | `ERR-SYS-999` |

## 2.130 INT-AUT-058 classifyExecutionEnvironment

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ワーカーの実行環境種別（local / local-vm / cloud）を判定する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.130.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-058-IN01` | env_overrideパラメータ | 入力パラメータ `env_override` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-058-IN02` | env_varsパラメータ | 入力パラメータ `env_vars` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-058-IN03` | dockerenv_existsパラメータ | 入力パラメータ `dockerenv_exists` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.130.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-058-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.130.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 環境区分判定例外時 | `ERR-SYS-999` |

## 2.131 INT-AUT-059 isPathWithinWorktree

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | パス文字列が割り当てられたWorktreeルート配下に収まっているか検証する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.131.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-059-IN01` | candidateパラメータ | 入力パラメータ `candidate` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-059-IN02` | worktree_rootパラメータ | 入力パラメータ `worktree_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.131.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-059-OUT01` | 実行結果 | 返却値（`Tuple[bool, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.131.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Worktree外パスまたは解決不能パス検出時 | `ERR-ENV-005` |

## 2.132 INT-AUT-060 toSafeRelWorktree

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定ディレクトリをリポジトリルート起点の相対パス文字列へ安全に変換する補助関数です |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.132.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-060-IN01` | working_dirパラメータ | 入力パラメータ `working_dir` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-060-IN02` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.132.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-060-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.132.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 相対パス変換例外時 | `ERR-SYS-999` |

## 2.133 INT-AUT-061 atomicWriteJson

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 状態JSONファイルを一時ファイル経由で原子的に保存する補助関数です（`PermissionError` / `winerror in (5, 32)` / `EACCES` / `EBUSY` 発生時は上限付き指数バックオフで最大8回再試行し、失敗時は `.tmp_*.json` を削除する） |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.133.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-061-IN01` | target_pathパラメータ | 入力パラメータ `target_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-061-IN02` | dataおよびリトライパラメータ | 入力パラメータ `data`、`max_retries=8`、`base_delay_sec=0.05`、`sleep_fn`、`replace_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.133.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-061-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.133.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 状態JSON原子書込失敗時 | `ERR-SYS-001` |

## 2.134 INT-AUT-062 quarantineEscapedWorker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 脱獄・境界逸脱検知または手動操作に応じてワーカーを停止（自己PID保護 `skipped_self_pid` およびWindows `OSError` 時の `ERR-NOT-002_already_exited` 正規化を含む）・隔離し監査ログを記録する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.134.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-062-IN01` | session_idパラメータ | 入力パラメータ `session_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN02` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN03` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN04` | reasonパラメータ | 入力パラメータ `reason` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN05` | repo_idパラメータ | 入力パラメータ `repo_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN06` | pidパラメータ | 入力パラメータ `pid` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN07` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN08` | now_jstパラメータ | 入力パラメータ `now_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-062-IN09` | releaseパラメータ | 入力パラメータ `release` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.134.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-062-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.134.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象プロセス既終了時の状態隔離処理 | `ERR-NOT-002` |

## 2.135 INT-AUT-063 escapeHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | HTML特殊文字を安全にエスケープしてXSSを防止する補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.135.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-063-IN01` | rawValueパラメータ | 入力パラメータ `rawValue` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.135.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-063-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.135.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 文字列変換異常時 | `ERR-VAL-001` |

## 2.136 INT-AUT-064 getStoredGuiToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ブラウザのsessionStorageから任意Bearer認証トークンを取得する補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.136.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.136.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-064-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.136.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| sessionStorage利用不可時 | `ERR-ENV-004` |

## 2.137 INT-AUT-065 apiFetchJson

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 認証ヘッダおよびJSONヘッダ付きでAPI呼び出しを実行する共通fetchラッパー関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.137.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-065-IN01` | urlパラメータ | 入力パラメータ `url` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-065-IN02` | optionsパラメータ | 入力パラメータ `options` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.137.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-065-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.137.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| HTTPエラー応答または通信失敗時 | `ERR-SYS-999` |

## 2.138 INT-AUT-066 formatDuration

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 秒数を読みやすい分・秒または時間表記へ整形する補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.138.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-066-IN01` | totalSecondsパラメータ | 入力パラメータ `totalSeconds` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.138.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-066-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.138.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 数値以外の入力値指定時 | `ERR-VAL-001` |

## 2.139 INT-AUT-067 updateJstClock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | JST現在時刻表示を毎秒更新する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.139.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.139.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-067-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.139.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 時計DOM要素未存在時 | `ERR-NOT-002` |

## 2.140 INT-AUT-068 getStatusLedClass

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 工程状態に応じたLEDクラス名を決定する補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.140.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-068-IN01` | stageStatusパラメータ | 入力パラメータ `stageStatus` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.140.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-068-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.140.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未定義ステータス時は待機クラスへフォールバック | `ERR-VAL-001` |

## 2.141 INT-AUT-069 renderDashboardOverview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-008 コックピット全体の表示をスナップショット（未返答レポートおよび `pending_human_checks` フォールバック要約を含む）で最新化する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.141.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-069-IN01` | snapshotパラメータ | 入力パラメータ `snapshot` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.141.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-069-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.141.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 計器DOM要素欠落時 | `ERR-NOT-002` |

## 2.142 INT-AUT-070 renderRepoFilterOptions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ヘッダーのリポジトリ切替ドロップダウンを更新する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.142.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-070-IN01` | repositoriesパラメータ | 入力パラメータ `repositories` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.142.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-070-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.142.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リポジトリ選択要素不在時 | `ERR-NOT-002` |

## 2.143 INT-AUT-071 renderKanbanLanes

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 4列カンバンレーン（SCR-008-C05 / C06）を描画する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.143.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-071-IN01` | cardsパラメータ | 入力パラメータ `cards` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.143.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-071-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.143.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| カンバン列DOM不在時 | `ERR-NOT-002` |

## 2.144 INT-AUT-072 buildMinimalCardHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-008-C06 最大3行ミニマルカードのHTML文字列を、完了カードのPR/「完了」表記優先制御および `stage_b_review` / `STAGE_B_REVIEW_*` 表示（最終審査中・要判断・隔離）付きでエスケープ安全に構築する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.144.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-072-IN01` | cardパラメータ | 入力パラメータ `card` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.144.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-072-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.144.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| カードデータ欠損時は既定表示へフォールバック | `ERR-VAL-001` |

## 2.145 INT-AUT-073 renderSafeMarkdown

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 簡易的なXSS安全Markdown→HTML変換を行う補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.145.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-073-IN01` | mdTextパラメータ | 入力パラメータ `mdText` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.145.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-073-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.145.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| HTML特殊文字混入時はエスケープ出力 | `ERR-VAL-001` |

## 2.146 INT-AUT-074 loadAndRenderReportsDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-009 用のレポートデータを読み込んでドロワー内を描画する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.146.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.146.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-074-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.146.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| レポート一覧API取得失敗時 | `ERR-SYS-999` |

## 2.147 INT-AUT-075 renderSelectedReportBody

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-009 で現在選択中のレポート本文と状態バッジを描画する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.147.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-075-IN01` | baseSyncedStateパラメータ | 入力パラメータ `baseSyncedState` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.147.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-075-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.147.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象レポート未選択時 | `ERR-NOT-002` |

## 2.148 INT-AUT-076 updateReplySyncPreview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 入力欄の指示タグを擬似解析して SCR-009-C05 同期プレビューを更新する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.148.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-076-IN01` | baseSyncedStateパラメータ | 入力パラメータ `baseSyncedState` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.148.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-076-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.148.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 指示タグ未一致時は状態変更なしプレビュー | `ERR-VAL-001` |

## 2.149 INT-AUT-077 buildBoundaryLedHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 4層境界チェック状態を表すLEDドットHTML文字列を生成する補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.149.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-077-IN01` | layerObjパラメータ | 入力パラメータ `layerObj` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.149.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-077-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.149.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 検査状態欠落時はOK表示へフォールバック | `ERR-VAL-001` |

## 2.150 INT-AUT-078 loadAndRenderEnvironmentsDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-010 実行環境・隔離詳細ドロワーを取得・描画する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.150.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.150.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-078-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.150.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 環境一覧API取得または隔離要求失敗時 | `ERR-SYS-999` |

## 2.151 INT-AUT-079 loadAndRenderSettingsDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-011 運用設定ドロワーを取得・描画する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.151.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.151.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-079-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.151.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設定API取得失敗時 | `ERR-SYS-999` |

## 2.152 INT-AUT-080 renderRepoSettingsList

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-011-C02 のリポジトリ設定カード群を描画する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.152.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-080-IN01` | reposパラメータ | 入力パラメータ `repos` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.152.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-080-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.152.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設定コンテナDOM不在時 | `ERR-NOT-002` |

## 2.153 INT-AUT-081 openDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定IDのスライドオーバードロワーを開く共通制御関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.153.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-081-IN01` | drawerIdパラメータ | 入力パラメータ `drawerId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.153.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-081-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.153.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象ドロワーDOM不在時 | `ERR-NOT-002` |

## 2.154 INT-AUT-082 closeAllDrawers

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 開いている全ドロワーを閉じてSCR-008へ戻る関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.154.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.154.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-082-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.154.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| オーバーレイ非表示化例外時 | `ERR-SYS-999` |

## 2.155 INT-AUT-083 refreshOverview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | オーバービューAPIから最新スナップショットを取得して画面更新する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.155.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.155.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-083-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.155.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| オーバービューAPI通信失敗時 | `ERR-SYS-999` |

## 2.156 INT-AUT-084 connectSseStream

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SSE (/api/v1/events) 接続を確立し、切断時はポーリングへ縮退する関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.156.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.156.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-084-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.156.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| SSE切断時は5秒間隔ポーリングへ自動フォールバック | `ERR-SYS-999` |

## 2.157 INT-AUT-085 initAutonomousOpsGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 画面のUIイベントリスナーと初期データロードを登録する初期化関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.157.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.157.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-085-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.157.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 初期イベント登録例外時 | `ERR-SYS-999` |

## 2.158 INT-AUT-086 collectRepoSettingsFromDom

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-011 DOM上から編集中のリポジトリ設定配列を収集する補助関数です |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.158.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.158.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-086-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.158.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設定カードDOM収集異常時 | `ERR-VAL-001` |

## 2.159 INT-SRV-009 loadDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 保存されたJSONマスターデータからスライドデッキを読み込む関数です |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.159.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-009-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.159.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-009-OUT01` | 実行結果 | 読み込み済みスライドデッキ構造体 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.159.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `fileId`・パストラバーサル・許可ディレクトリ外参照時 | `ERR-VAL-001` |
| 対象スライドファイル不在時 | `ERR-NOT-001` |

## 2.160 INT-AUT-087 validateDaemonStartParams

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デーモン起動リクエストの入力パラメータ（`poll_interval_seconds`, `max_concurrent_issues`, `github_repo`, `simulate_workers`, `fetch_github`）を `scripts/autonomous_config.json` 正本参照の下で `validateBranchStrategyAndConcurrency`（`INT-AUT-167`）・`validateRepositoriesConcurrencyPolicy`（`INT-AUT-178`：全有効リポジトリ合算 `1〜10`、`bool`/`float` 拒否）により厳格検証し、廃止済み上書きキー（`agent_provider`, `model_name`, `thinking_level`）や未知キー・シェルメタ文字・制約違反を `ERR-VAL-006` で拒否した上で正本参照値と `override_mode: "ssot_config"` を返却する |
| 提供元 | `MOD-AUT-002` (`scripts/daemon_process_manager.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.160.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-087-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-087-IN02` | rawParamsパラメータ | 起動パラメータ辞書 | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.160.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-087-OUT01` | 検証済みパラメータ辞書 | 正規化済み起動オプション辞書 | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.160.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正パラメータ・未登録プロバイダ・シェルメタ文字混入時 | `ERR-VAL-006` |

## 2.161 INT-AUT-088 buildDaemonPreflightReport

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 実行環境モード、標準9工程実使用全ユニークプロバイダ集合（`agentProvider` 未指定時）または指定単一プロバイダ（`agentProvider` 指定時）のCLI/HTTP検出可否（`cli_available` / `simulate_recommended` / `stage_agents_preflight`）、プロバイダ別モデル・思考レベルカタログ（`provider_catalog`）、事前アカウント検証、Docker DoDブリッジ状態、および安全上限を集約したプリフライト診断を構築する |
| 提供元 | `MOD-AUT-002` (`scripts/daemon_process_manager.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.161.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-088-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-088-IN02` | agentProviderパラメータ | 診断対象のCLIプロバイダ名 | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |

### 2.161.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-088-OUT01` | プリフライト診断結果 | サニタイズ済みプリフライト診断辞書 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F08]] |

### 2.161.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 診断処理異常時 | `ERR-SYS-999` |

## 2.162 INT-AUT-089 getDaemonRuntimeStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PID排他ロックファイルおよび管理プロセス生存確認を統合し、任意指定プロバイダのプリフライト診断を含む現在のデーモン稼働状態とマスク済み最新ログを返却する |
| 提供元 | `MOD-AUT-002` (`scripts/daemon_process_manager.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.162.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-089-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.162.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-089-OUT01` | デーモン状態応答 | 稼働状態および最新ログを含む辞書 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.162.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 状態取得失敗時 | `ERR-SYS-999` |
| `state_json_path` 省略時の `daemon.state_file_path` にリポジトリ外脱出・絶対パス・NUL文字が指定された場合 | `ERR-VAL-006` |

## 2.163 INT-AUT-090 startManagedDaemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 二重起動を排他防止した上で検証済みパラメータ（`--agent-provider`/`--model-name`/`--thinking-level` 非付与によるSSOT継承）によりデーモンを `shell=False` で起動し、PIDロックファイル保存（`override_mode: "ssot_config"` 等）および標準出力ログ収集を開始する |
| 提供元 | `MOD-AUT-002` (`scripts/daemon_process_manager.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.163.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-090-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-090-IN02` | rawParamsパラメータ | 起動パラメータ辞書 | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.163.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-090-OUT01` | 起動後状態応答 | 起動されたデーモンの状態辞書 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.163.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 稼働中の二重起動要求時 | `ERR-VAL-007` |
| `state_json_path` 省略時の `daemon.state_file_path` にリポジトリ外脱出・絶対パス・NUL文字が指定された場合 | `ERR-VAL-006` |

## 2.164 INT-AUT-091 stopManagedDaemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 停止シグナルファイルとグレースフル停止シグナルを送信し、15秒タイムアウト超過かつ明示確認時のみ強制終了を許可する |
| 提供元 | `MOD-AUT-002` (`scripts/daemon_process_manager.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.164.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-091-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-091-IN02` | forceConfirmedパラメータ | 強制停止および確認フラグ | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F06]] |

### 2.164.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-091-OUT01` | 停止後状態応答 | `STOPPING` または `STOPPED` の状態辞書 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.164.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| タイムアウト未超過または未確認での強制終了要求時、または `daemon.state_file_path` 不正指定時 | `ERR-VAL-006` |

## 2.165 INT-AUT-092 appendDaemonLogLine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デーモン出力行からホスト絶対パスおよび認証トークンをマスクし、最大200行のリングバッファへ追記する |
| 提供元 | `MOD-AUT-002` (`scripts/daemon_process_manager.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.165.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-092-IN01` | rawLineパラメータ | デーモン出力の生文字列 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F09]] |

### 2.165.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-092-OUT01` | マスク済みログ行 | サニタイズ後のログ文字列 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F09]] |

### 2.165.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| バッファ書込失敗時 | `ERR-SYS-999` |

## 2.166 INT-AUT-093 checkGuiServerHealth

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定ホスト・ポートの `/healthz` エンドポイントを照会し、GUIサーバーが応答可能か判定する |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.166.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-093-IN01` | hostPortパラメータ | 接続先ホストおよびポート番号 | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.166.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-093-OUT01` | 疎通判定結果 | 応答正常時に `true` を返す真偽値 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.166.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 接続失敗または応答タイムアウト時 | `ERR-ENV-004` |

## 2.167 INT-AUT-094 ensureGuiServerRunning

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバーが未起動の場合に指定モード（`host` または `docker`）で起動して最大30秒間ヘルスチェックを待機し、既起動時は鮮度検証（`code_signature`・`repo_root_digest`）を行い最新なら二重起動せず接続情報を返し、旧世代・別リポジトリ検知時または `restart=True` 時は安全停止後に再起動する（`bool` 返却 `health_fn` 互換維持） |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.167.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-094-IN01` | repoRootModeパラメータ | リポジトリルート、起動モード、待機タイムアウト秒数、`restart` フラグ、および任意DI関数（`health_fn`, `health_info_fn`, `stop_fn`） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.167.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-094-OUT01` | サーバー確保結果 | URL・新規起動有無・再起動有無（`restarted`）・旧世代検知（`stale_detected`）・準備完了状態辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.167.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 待機時間超過時もヘルスチェック未応答の場合 | `ERR-ENV-004` |

## 2.168 INT-AUT-095 detectAppModeBrowser

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | OS上のChromeまたはEdge実行ファイルを探索して `--app` モード起動コマンドを構築し、未導入時は既定ブラウザフォールバックを返す |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.168.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-095-IN01` | urlPlatformパラメータ | 起動対象URLおよびOSプラットフォーム識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.168.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-095-OUT01` | ブラウザ起動定義 | ブラウザ種別、コマンド配列、フォールバック種別 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.168.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ブラウザ探索異常時 | `ERR-ENV-004` |

## 2.169 INT-AUT-096 launchGuiDesktopApp

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバー自動起動・ヘルスチェックとアプリモードウィンドウ表示を一括実行する |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.169.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-096-IN01` | launchOptionsパラメータ | リポジトリルート、ホスト・ポート、起動モード | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.169.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-096-OUT01` | アプリ起動サマリー | 接続URL、起動状態、使用ブラウザ方式 | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

### 2.169.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| GUIサーバー起動失敗またはブラウザ起動失敗時 | `ERR-ENV-004` |

## 2.170 INT-AUT-097 buildShortcutDefinition

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 対象OS（Windows / macOS / Linux）に応じたデスクトップショートカット定義（`.lnk` パラメータ、`.command`、`.desktop`）を生成する |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.170.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-097-IN01` | repoRootPlatformパラメータ | リポジトリルート、OS識別子、表示アプリ名 | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

### 2.170.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-097-OUT01` | ショートカット定義辞書 | ファイル名、内容または引数定義、アイコン相対パス | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

### 2.170.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非対応プラットフォーム指定時 | `ERR-VAL-006` |

## 2.171 INT-AUT-098 guiDesktopLauncherMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デスクトップランチャーCLIの引数解析とサブコマンド（`launch` [`--restart`] / `health` / `stop` / `install-shortcut`）の振り分けを実行する |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.171.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-098-IN01` | argvパラメータ | CLIコマンドライン引数配列 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.171.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-098-OUT01` | 終了コード | 正常時 `0`、異常時非ゼロ整数 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.171.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コマンド実行失敗時 | `ERR-ENV-004` |

## 2.172 INT-AUT-099 renderDaemonControlStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-008ヘッダーのデーモン状態ピル、稼働パイプライン計器のボタンラベル、およびSCR-012の状態表示を実稼働情報で更新する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.172.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-099-IN01` | daemonStatusパラメータ | デーモン稼働状態辞書 | 任意 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.172.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-099-OUT01` | DOM更新結果 | ヘッダーピルおよび計器カードの更新副作用 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.172.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象DOM要素未存在時 | `ERR-NOT-002` |

## 2.173 INT-AUT-100 loadAndRenderDaemonDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/daemon/status`（任意 `?provider=` クエリ含む）と `GET /api/v1/config`・`GET /healthz` を呼び出し、SCR-012の統合プリフライト診断、正本ファイル `scripts/autonomous_config.json` に基づく読み取り専用設定サマリー（`stage_agents` 有効工程数・使用プロバイダ概要または単一既定値）＋`SCR-011` 誘導導線、実行時トグル、ボタン活性制御、およびマスク済みログを描画する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.173.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

### 2.173.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-100-OUT01` | ドロワー描画結果 | SCR-012 DOM更新副作用 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.173.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| API取得失敗時 | `ERR-SYS-999` |

## 2.174 INT-AUT-101 handleDaemonStartSubmit

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-012の実行時フラグ（`simulate_workers`, `fetch_github`）のみを送信して正本 `scripts/autonomous_config.json` 設定で `POST /api/v1/daemon/start` を実行し、起動結果とスナップショットを即時反映する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.174.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-101-IN01` | submitEventパラメータ | フォーム送信イベント | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.174.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-101-OUT01` | 起動操作結果 | 画面および状態更新副作用 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.174.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 検証違反または二重起動時 | `ERR-VAL-007` |

## 2.175 INT-AUT-102 handleDaemonStopClick

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-012から `POST /api/v1/daemon/stop` を呼び出してグレースフル停止または確認付き強制終了を実行し、UI状態を最新化する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.175.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-102-IN01` | forceFlagパラメータ | 強制終了フラグ（`false` で安全終了） | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F06]] |

### 2.175.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-102-OUT01` | 停止操作結果 | 画面および状態更新副作用 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

### 2.175.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 停止API通信失敗または未確認強制停止要求時 | `ERR-VAL-006` |

## 2.176 INT-AUT-103 extractPbiIssueNumbers

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PBI本文から3段階優先順位（YAML Frontmatter `related_issue_numbers` → `> 関連 GitHub Issue:` 引用ブロック → 本文明示参照）で関連Issue番号集合と抽出元区分を取得する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.176.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-103-IN01` | textパラメータ | 検査対象のPBIファイル全文文字列 | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.176.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-103-OUT01` | 抽出元区分とIssue番号集合 | `(source, issue_numbers)` タプル（`source` は `frontmatter` / `header` / `body`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.176.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Frontmatter書式破損時（フォールバック継続） | `ERR-VAL-001` |

## 2.177 INT-AUT-104 allocatePbiIdForIssue

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 対象Issueに厳密一致する既存PBIを優先再利用し、未存在時は非衝突なら `PBI-{issue_number:03d}`、既存PBI衝突時は全バックログ既存最大連番+1を割り当てる |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.177.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-104-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-104-IN02` | issue_numberパラメータ | 対象GitHub Issue番号 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.177.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-104-OUT01` | 割当済みPBI識別子 | `PBI-NNN` 形式のPBI ID文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.177.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| バックログディレクトリ不在時（`PBI-{issue_number:03d}` 返却） | `ERR-NOT-002` |

## 2.178 INT-AUT-105 verifyStageBCompletion

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 本番モードStage B完了後に対象Issue専用完了済みPBIの存在・AC全達成およびGit管理下での新規成果物差分を検証し空完了を遮断する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.178.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-105-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-105-IN02` | pbi_idパラメータ | 対象PBI識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-105-IN03` | issue_numberパラメータ | 対象GitHub Issue番号 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-105-IN04` | git_beforeパラメータ | Stage B開始前の `(HEAD, porcelain)` タプル | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-105-IN05` | resumed_completedパラメータ | Stage B実行前から完了済みPBIの正当レジュームフラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.178.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-105-OUT01` | 検証合否結果 | `(is_valid, reason_message)` タプル | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.178.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 専用完了済みPBI欠落・AC未達または成果物差分0件時 | `ERR-VAL-005` |

## 2.179 INT-AUT-106 saveDaemonStateCheckpoint

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | サイクル内の工程遷移時および終了時に対象Issueの `in_progress_issues` と `active_sessions` を更新し `daemon_state.json` へ原子的にチェックポイント保存する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.179.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-106-IN01` | curr_stateパラメータ | 現在のデーモン状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `INT-AUT-106-IN02` | state_json_pathパラメータ | 永続化先 `daemon_state.json` パス（未指定時はメモリ更新のみ） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-106-IN03` | セッション遷移メタデータ群 | `repo_id`, `issue_number`, `current_stage`, `stage_status`, `agent_role`, `agent_provider`, `model_name`, `thinking_level`, `env_type`, `started_at_jst`, `clear_issue`, 任意 `pid`（未指定時は `os.getpid()`） | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012]] |

### 2.179.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-106-OUT01` | 保存副作用結果 | `None`（状態辞書更新および原子的JSONファイル永続化副作用） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.179.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 一時ファイル生成または原子的置換失敗時 | `ERR-SYS-001` |

## 2.180 INT-AUT-107 getStateFileSignature

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 監視GUIのSSEストリーム用に `daemon_state.json` の現在ファイル更新署名 `(st_mtime_ns, st_size)` を解決・取得する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.180.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-107-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-107-IN02` | state_json_pathパラメータ | 明示状態ファイルパス（省略時は `daemon.state_file_path` を解決） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.180.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-107-OUT01` | 更新署名タプル | `(st_mtime_ns, st_size)` タプルまたはファイル不在時 `None` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.180.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 状態ファイル未作成またはstat参照失敗時（`None` 返却で安全継続） | `ERR-NOT-002` |
| `state_json_path` 省略時の `daemon.state_file_path` にリポジトリ外脱出・絶対パス・NUL文字が指定された場合 | `ERR-VAL-006` |

## 2.181 INT-AUT-108 resolveDodEnvType

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `dod` ステージチェックポイント記録時にホスト稼働かつ `docker compose run --rm app` へ委譲可能な場合の環境区分を `"local-vm"` として解決する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.181.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-108-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-108-IN02` | base_env_typeパラメータ | ベース実行環境区分（`local` / `local-vm` / `cloud`） | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |
| `INT-AUT-108-IN03` | which_fnパラメータ | `docker` コマンド検索注入関数（テスト用） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.181.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-108-OUT01` | 解決済みDoD環境区分 | `'local'` / `'local-vm'` / `'cloud'` の文字列 | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

### 2.181.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コマンド探索例外発生時（`base_env_type` を返却して安全継続） | `ERR-SYS-999` |

## 2.182 INT-AUT-109 resolveEffectiveSandboxPolicy

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `sandbox_monitor` ポリシー設定へ `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` または `execution_mode == "host-hybrid"`（かつ `allow_host_hybrid_mode != False`）の実効ホスト許可を統一適用する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.182.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-109-IN01` | sandbox_policyパラメータ | 設定ファイル由来の環境隔離監視ポリシー辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |
| `INT-AUT-109-IN02` | env_vars・execution_modeパラメータ | 検査対象環境変数辞書（未指定時は `os.environ`）および任意実行モード文字列（`host-hybrid` / `docker-isolated` / `cloud`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.182.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-109-OUT01` | 実効サンドボックスポリシー辞書 | `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` または `execution_mode == "host-hybrid"`（`allow_host_hybrid_mode != False`）時に `allow_host_local_mode=True` を補完した辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.182.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ポリシー複製・解決時の想定外例外 | `ERR-SYS-999` |

## 2.183 INT-AUT-110 evaluateSessionsWithAutoQuarantine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 対象リポジトリの `active_sessions` を4層検査し、`runtime_daemon["execution_mode"]` を `INT-AUT-109` へ伝搬した実効ポリシーおよび `auto_quarantine_on_escape` 設定に従って自動隔離または重複抑止検知イベント永続化を完結する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.183.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-110-IN01` | 対象リポジトリ・状態情報 | `repo_root`, `repo_id`, `repo_entry`, `repo_state`, `repo_state_path` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `INT-AUT-110-IN02` | ポリシー・日時・稼働情報 | `sandbox_policy`, `current_dt`, `runtime_daemon` | 任意／必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.183.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-110-OUT01` | 検査・状態更新結果タプル | `(inspected_list, updated_state, active_by_issue, state_mutated)` タプル | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

### 2.183.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 隔離状態永続化失敗または境界逸脱検知時 | `ERR-ENV-005` |

## 2.184 INT-AUT-111 resolveConfiguredRepoPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 設定ファイルの相対パス（`daemon.state_file_path` / `daemon.pr_drafts_dir` / `repositories[].state_file_path` / `daily_report.{template_path,output_dir}` / `weekly_report.{template_path,output_dir}`）を `repo_root.resolve()` 配下へ安全に解決し、NUL文字・POSIX/Windows絶対パス・UNCパス・リポジトリ外脱出（シンボリックリンク含む）をホスト絶対パス非露出の `ValueError` で遮断する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`、`scripts/autonomous_daemon.py` より再エクスポート) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.184.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-111-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-111-IN02` | configured_pathパラメータ | 設定ファイル由来の相対パス文字列（未指定時は既定値を使用） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-111-IN03` | default_rel_pathパラメータ | 既定相対パス文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.184.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-111-OUT01` | 解決済みリポジトリ内パス | `repo_root.resolve()` 配下に検証された `Path` オブジェクト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.184.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| NUL文字・絶対パス（POSIX/Windowsドライブ/UNC）・リポジトリルート外へのパストラバーサル検知時 | `ERR-VAL-006` |

## 2.185 INT-AUT-112 computeGuiServerCodeSignature

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバー関連スクリプトおよびフロントエンド資産群から起動時コード世代署名（SHA-256先頭16桁）を算出する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.185.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-112-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.185.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-112-OUT01` | コード世代署名文字列 | 16桁の小文字16進ハッシュ文字列 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019-F04]] |

### 2.185.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 署名算出時の想定外I/O例外 | `ERR-SYS-999` |

## 2.186 INT-AUT-113 computeRepoRootDigest

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 正規化済み `repo_root` パスからホスト絶対パスを非露出のまま一意識別可能な不可逆SHA-256ダイジェスト（先頭16桁）を生成する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.186.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-113-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.186.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-113-OUT01` | リポジトリ識別ダイジェスト | 16桁の小文字16進ハッシュ文字列 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019-F05]] |

### 2.186.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| パス解決またはハッシュ算出失敗時 | `ERR-SYS-999` |

## 2.187 INT-AUT-114 requestGuiServerLifecycleAction

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIサーバー本体の停止（`shutdown`）または再起動（`restart`）要求をデーモン稼働中確認ガードおよび先行安全停止オプション付きで検証・実行する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.187.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-114-IN01` | actionおよび制御リクエスト | 操作種別（`shutdown` / `restart`）、`repo_root`、`confirmed`、`stop_daemon_first`、および任意DIコールバック | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.187.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-114-OUT01` | HTTPステータスおよび応答辞書 | `(status_code, response_dict)` タプル（ホスト絶対パス・秘密値ゼロ） | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

### 2.187.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正操作種別・JSON構造違反時 | `ERR-VAL-006` |
| デーモン稼働中かつ未確認（`confirmed=False`）時 | `ERR-VAL-007` |

## 2.188 INT-AUT-115 getGuiServerHealthInfo

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /healthz` からGUIサーバーの鮮度メタデータを含む詳細ヘルス辞書を取得する |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.188.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-115-IN01` | hostPortTimeoutパラメータ | `host`、`port`、`timeout_sec`、および任意 `urlopen_fn` | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

### 2.188.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-115-OUT01` | ヘルス応答辞書またはNone | 正常時 `DAT-TYP-019` 準拠辞書、未起動・異常時 `None` | 任意 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

### 2.188.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 接続拒否・タイムアウト・不正JSON時 | `ERR-ENV-004` |

## 2.189 INT-AUT-116 stopGuiServer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 稼働中の常駐GUIサーバーをREST停止API（またはDocker停止・旧世代ループバック安全終了）により停止し停止完了を確認する |
| 提供元 | `MOD-AUT-002` (`scripts/gui_desktop_launcher.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.189.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-116-IN01` | stopOptionsパラメータ | `repo_root`、`host`、`port`、`mode`、`confirmed`、`stop_daemon_first`、`timeout_seconds` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.189.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-116-OUT01` | 停止結果辞書 | `stopped`、`method`、`legacy_server_detected`、および状態情報辞書 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

### 2.189.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| デーモン稼働中未確認でHTTP 409返却時 | `ERR-VAL-007` |
| 停止待機タイムアウト超過時 | `ERR-ENV-004` |

## 2.190 INT-AUT-117 handleGuiServerControlClick

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-012-C07` からGUIサーバー本体の再起動または終了APIを呼び出し、デーモン稼働中の確認検証および再起動後の再接続ポーリングを実行する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.190.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-117-IN01` | actionパラメータ | `'restart'` または `'shutdown'` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.190.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-117-OUT01` | 実行結果 | GUIサーバー停止または再起動後の画面更新結果 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

### 2.190.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| デーモン稼働中未確認時 | `ERR-VAL-007` |
| API通信または権限エラー時 | `ERR-VAL-006` |

## 2.191 INT-AUT-118 getProviderModelCatalog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 既定プロバイダ定義と `scripts/autonomous_config.json` を統合し、全プロバイダ（`hermes`, `pi`, `llama-server` 含む）のモデル・思考レベルカタログ、`execution_mode`（`cli`\|`http`）、`endpoint_url`/`endpoint_env_var`、`api_type`、およびフラグテンプレートを正規化して返却する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.191.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-118-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.191.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-118-OUT01` | プロバイダカタログ辞書 | プロバイダIDをキーとするモデル一覧・思考レベル・フラグ書式辞書 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.191.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設定ファイル読込またはJSON解析異常時 | `ERR-SYS-999` |

## 2.192 INT-AUT-119 validateProviderModelAndThinking

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定されたプロバイダ・モデル名・思考レベルをカタログホワイトリストと危険文字正規表現で厳格検証し、既定値補完済みの正規化辞書を返却する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.192.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-119-IN01` | repo_rootおよびプロバイダ指定 | `repo_root` および `agent_provider` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |
| `INT-AUT-119-IN02` | モデル名と思考レベル | 任意の `model_name` および `thinking_level` | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.192.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-119-OUT01` | 正規化済みモデル・思考辞書 | `agent_provider`, `model_name`, `model_display_name`, `thinking_level` を含む辞書 | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.192.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未登録プロバイダ・未登録モデル・非対応思考レベル・メタ文字/クォート混入時 | `ERR-VAL-006` |

## 2.193 INT-AUT-120 buildWorkerCliModelArgs

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | カタログ検証済みのモデル名・思考レベルからプロバイダ別のCLIフラグ文字列（`model_args`, `thinking_args`, `local_model_name`）を構築する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.193.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-120-IN01` | repo_rootおよびプロバイダ指定 | `repo_root` および `agent_provider` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |
| `INT-AUT-120-IN02` | モデル名と思考レベル | 任意の `model_name` および `thinking_level` | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.193.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-120-OUT01` | CLI展開引数辞書 | `model_args`, `thinking_args`, `local_model_name`, `model_name`, `thinking_level`, `model_display_name` 辞書 | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.193.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| カタログ検証失敗・メタ文字検知時 | `ERR-VAL-006` |

## 2.194 INT-AUT-121 populateDaemonModelAndThinkingSelectors

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-012-C03 の `#daemon-opt-model` および `#daemon-opt-thinking` の選択肢をプロバイダカタログに連動して動的再構築し、非対応プロバイダ時は思考レベルを既定固定化する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.194.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-121-IN01` | providerIdパラメータ | 選択中プロバイダID | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |
| `INT-AUT-121-IN02` | selectedModelThinkingパラメータ | 初期選択する `selectedModel` および `selectedThinking` | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.194.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-121-OUT01` | DOM選択状態更新結果 | `#daemon-opt-model` と `#daemon-opt-thinking` のDOM更新副作用 | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

### 2.194.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象セレクトDOM要素未存在時 | `ERR-NOT-002` |

## 2.195 INT-AUT-122 syncRepoCardModelAndThinkingSelects

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | SCR-011-C02 のリポジトリ設定カード内のモデル・思考レベル選択肢を選択プロバイダおよびモデルへ動的連動させる |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.195.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-122-IN01` | cardElおよび選択値 | リポジトリ設定カードDOM要素、任意の `selectedModel`・`selectedThinking` | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

### 2.195.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-122-OUT01` | カードDOM更新結果 | `.cfg-repo-model` と `.cfg-repo-thinking` のDOM更新副作用 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

### 2.195.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| カード内セレクト要素未存在時 | `ERR-NOT-002` |

## 2.196 INT-SRV-020 validateSafeIdentifier

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `fileId` および `filenamePrefix` がパストラバーサル文字・制御文字・Windows予約デバイス名を含まない安全な識別子であることを検証する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.196.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-020-IN01` | 検証対象文字列 | 外部から渡された `fileId` または `filenamePrefix` | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |
| `INT-SRV-020-IN02` | フィールド種別名 | 検証対象の識別子種別（`fileId` または `filenamePrefix`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.196.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-020-OUT01` | 検証済み識別子 | 安全形式検証を通過した識別子文字列 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |

### 2.196.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 空文字・文字数上限超過・不許可文字混入・Windows予約デバイス名一致時 | `ERR-VAL-001` |

## 2.197 INT-SRV-021 assertPathWithinBase

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 対象パスが許可ベースディレクトリ配下に厳密包含されることおよびシンボリックリンク経由の境界脱出・壊れたシンボリックリンクが存在しないことを検証する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.197.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-021-IN01` | 対象パス | 検証対象の絶対または相対ファイルパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-021-IN02` | ベースディレクトリ | 許可境界のルートディレクトリパス（`SLIDES_DIR`・`OUTPUT_DIR`・`ROOT_DIR`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-SRV-021-IN03` | 境界ラベル | ホスト絶対パスを露出せずにエラー通知するための境界識別名 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.197.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-021-OUT01` | 検証済み解決パス | 正規化および境界包含検証を通過した絶対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.197.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 制御文字混入・許可ディレクトリ外参照・シンボリックリンク境界脱出・壊れたシンボリックリンク検出時 | `ERR-VAL-001` |

## 2.198 INT-SRV-022 resolveSafeMarkdownPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-SRV-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 外部指定された `markdownPath` を `ROOT_DIR` 基準で安全解決し、境界包含と `.md`/`.markdown` 拡張子を検証する |
| 提供元 | `MOD-SRV-001` (`src/index.ts`) |
| 利用元 | `MOD-SRV-001` |

### 2.198.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-022-IN01` | Markdownパス | 相対またはリポジトリ内絶対のMarkdownファイルパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.198.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-SRV-022-OUT01` | 検証済みMarkdownパス | 境界および拡張子検証を通過したMarkdown絶対パス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

### 2.198.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 空文字・制御文字混入・`ROOT_DIR` 外参照・シンボリックリンク脱出・非Markdown拡張子指定時 | `ERR-VAL-001` |

## 2.199 INT-AUT-123 maskRawTelemetryText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 生データ文字列からホスト固有絶対パス・認証トークン・環境変数シークレット値を常時マスクする |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-001` `MOD-AUT-002` |

### 2.199.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-123-IN01` | textパラメータ | マスク対象の生テキスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.199.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-123-OUT01` | マスク済み文字列 | シークレット・ホスト絶対パスを除去済み文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.199.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 想定外変換例外時 | `ERR-SYS-999` |

## 2.200 INT-AUT-124 runReadonlyProbeCommand

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 固定読み取り専用コマンドを `shell=False`・5秒タイムアウトで実行し、証跡メタデータ付き結果を返す |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.200.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-124-IN01` | argvおよびオプション | 固定コマンド引数配列、`cwd`、`timeout_sec`（既定5.0）、任意 `runner`、`execution_scope`、`now_jst` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.200.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-124-OUT01` | プローブ実行結果辞書 | `probe_meta`・`stdout`・`stderr` を含む辞書 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.200.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| コマンド未導入・タイムアウト・非ゼロ終了時 | `ERR-ENV-004` |

## 2.201 INT-AUT-125 appendRawCommandAudit

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 実実行コマンドの開始/完了イベントをマスク・16KB切詰・500件ローテーション付きでJSONL台帳へ追記する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-001` `MOD-AUT-002` |

### 2.201.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-125-IN01` | コマンド監査記録項目 | `repo_root`, `category`, `command_raw`, `argv`, `status`, `pid`, `returncode`, `duration_ms`, `stdout_raw`, `stderr_raw` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.201.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-125-OUT01` | 記録済みレコード辞書 | 連番とマスク済み内容を付与したJSONLレコード辞書 | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.201.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リポジトリ外パス指定時 | `ERR-VAL-006` |

## 2.202 INT-AUT-126 readRawCommandAudit

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `raw_command_audit.jsonl` から最新件数分の実実行コマンド監査レコードとメタ情報を読み込む |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.202.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-126-IN01` | 読込パラメータ | `repo_root`、取得上限 `limit`（1〜500、既定100）、任意 `audit_file_path` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.202.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-126-OUT01` | コマンド台帳構造体 | `entries` 配列・`total_entries`・`rel_path`・ファイル鮮度メタ情報 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F04]] |

### 2.202.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リポジトリ外パス指定時 | `ERR-VAL-006` |

## 2.203 INT-AUT-127 appendRawConsoleLine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デーモン・ワーカー・DoD・ランチャーの標準出力/エラー出力行をチャネル付きで1,000行上限ログへ追記する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-001` `MOD-AUT-002` |

### 2.203.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-127-IN01` | 出力行パラメータ | `repo_root`、生出力行 `line`、チャネル `channel`、`max_lines`（既定1000） | 必須 | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] |

### 2.203.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-127-OUT01` | 整形済み追記行 | JST時刻・チャネル・マスク適用済みの1行テキスト | 必須 | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] |

### 2.203.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リポジトリ外パス指定時 | `ERR-VAL-006` |

## 2.204 INT-AUT-128 readRawConsoleLines

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `raw_console_output.log` からチャネル絞込および行数上限付きでコンソール生出力を読み込む |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.204.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-128-IN01` | コンソール読込パラメータ | `repo_root`, `limit`（1〜1000、既定200）, `channel`（`'all'` または個別チャネル）, 任意 `log_file_path` | 必須 | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] |

### 2.204.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-128-OUT01` | コンソール出力辞書 | `lines` 配列、`raw_text`、`total_lines`、鮮度メタ情報 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F05]] |

### 2.204.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リポジトリ外パス指定時 | `ERR-VAL-006` |

## 2.205 INT-AUT-129 collectDockerRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Dockerの稼働環境一覧・実行中処理・セキュリティ諸条件を固定読み取り専用コマンドで収集する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.205.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-129-IN01` | Dockerプローブ条件 | `repo_root`、任意 `runner`、`max_containers`（既定10）、`timeout_sec`（既定5.0） | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F06]] |

### 2.205.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-129-OUT01` | Docker生ステータス辞書 | `info`・`ps_a`・各コンテナ `top`/`stats`/`inspect` 諸条件・各 `probe_meta` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F06]] |

### 2.205.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Docker未稼働またはタイムアウト時 | `ERR-ENV-004` |

## 2.206 INT-AUT-130 collectAiAndGitRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 生成AI設定・PID実体コマンドライン・状態鮮度・直近 `git log`・Worktree・GitHub API実レスポンス時刻を収集する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.206.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-130-IN01` | AI・Git収集条件 | `repo_root`、`state_json_path`、`runner`、`daemon_status`、`github_api_telemetry`、`command_entries` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

### 2.206.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-130-OUT01` | 生成AI・Git・API生ステータス辞書 | 設定JSON・PID照合・状態鮮度・`git log`・Worktree・GitHub API鮮度・最新ワーカーCLIコマンド | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

### 2.206.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 設定パス境界逸脱時 | `ERR-VAL-006` |

## 2.207 INT-AUT-131 collectHostRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 実行スコープに応じたOS固有の読み取り専用プローブでCPU/メモリ・上位100プロセス・ネットワーク接続を収集する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.207.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-131-IN01` | ホストプローブ条件 | `repo_root`、`runner`、`os_name`、`dockerenv_exists`、`max_processes`（既定100）、`timeout_sec` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F08]] |

### 2.207.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-131-OUT01` | ホストPC生ステータス辞書 | `execution_scope`・CPU/メモリ・プロセス配列・`listen_ports`・`external_connections`・各 `probe_meta` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F08]] |

### 2.207.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| OSコマンド失敗またはタイムアウト時 | `ERR-ENV-004` |

## 2.208 INT-AUT-132 buildTruthVerificationChecks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 収集済み全生データから7軸の真実性クロスチェック（`CHK-01`〜`CHK-07`）を算出する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.208.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-132-IN01` | 収集済み生データ群 | `docker_data`, `ai_git_data`, `host_data`, `command_data`, `console_data`, `now_jst` | 必須 | [[06_data_structure_specification#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] |

### 2.208.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-132-OUT01` | 7軸クロスチェック配列 | `CHK-01`〜`CHK-07` の判定結果リスト | 必須 | [[06_data_structure_specification#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] |

### 2.208.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 想定外解析エラー時 | `ERR-SYS-999` |

## 2.209 INT-AUT-133 collectRawTelemetrySnapshot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | クエリ引数を検証し、要求セクションの生データ並列収集と7軸クロスチェック・全体マスクを行って統合スナップショットを返す |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.209.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-133-IN01` | 収集オーケストレーション引数 | `repo_root`, `sections`, `console_lines`, `command_limit`, `state_json_path`, `runner`, `daemon_status`, `github_api_telemetry` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.209.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-133-OUT01` | 統合生データスナップショット | `DAT-TYP-020` 準拠の完全マスク済みJSON辞書 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.209.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正セクション名・範囲外件数・設定パス境界逸脱時 | `ERR-VAL-006` |

## 2.210 INT-AUT-134 getGithubApiTelemetrySnapshot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `_get_cached_github_items` が記録したGitHub REST APIの最終実レスポンスJST時刻・キャッシュ鮮度・件数・エラー有無を返す |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.210.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-134-IN01` | 基準JST時刻 | 経過秒算出用の任意 `now_jst` | 任意 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

### 2.210.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-134-OUT01` | GitHub API実応答テレメトリ辞書 | 種別・リポジトリ別の取得時刻・経過秒・TTL・ライブ/キャッシュ回数・エラー詳細 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

### 2.210.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| テレメトリ参照時想定外例外 | `ERR-SYS-999` |

## 2.211 INT-AUT-135 openRawTelemetryDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-013` ドロワーを開き、指定タブを選択して生データ取得・描画を開始する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.211.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-135-IN01` | initialTabパラメータ | 初期選択タブID（任意） | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

### 2.211.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-135-OUT01` | ドロワー表示副作用 | `SCR-013` 表示とAPIフェッチ完了 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

### 2.211.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| API取得失敗時 | `ERR-ENV-004` |

## 2.212 INT-AUT-136 stopRawTelemetryAutoRefresh

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-013` ドロワー閉鎖または自動更新OFF時に定期ポーリングタイマーを確実に停止する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.212.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-136-IN01` | 引数なし | 現在のタイマーIDを参照して停止 | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

### 2.212.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-136-OUT01` | タイマー停止副作用 | `rawTelemetryTimerId` を `null` へ初期化 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

### 2.212.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 想定外DOM例外時 | `ERR-SYS-999` |

## 2.213 INT-AUT-137 loadAndRenderRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `GET /api/v1/raw-telemetry` を呼び出して取得結果をクライアント状態へ保存し、`SCR-013` 全体を再描画する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.213.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-137-IN01` | クエリ構築情報 | 選択中行数上限・コマンド件数上限 | 任意 | [[03_external_interface_specification#2.21 EXT-AUT-006 raw_telemetry_monitoring_api|EXT-AUT-006]] |

### 2.213.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-137-OUT01` | 取得・描画Promise | DOM更新完了 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

### 2.213.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| HTTPエラー応答時 | `ERR-VAL-006` |

## 2.214 INT-AUT-138 renderRawTelemetryView

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 7軸真実性クロスチェックと5領域生データ（検索フィルタ・チャネルフィルタ適用済み）を安全にエスケープ描画する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.214.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-138-IN01` | dataスナップショット | `DAT-TYP-020` 準拠オブジェクト | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.214.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-138-OUT01` | DOM描画副作用 | `SCR-013-C01`〜`C07` の最新描画 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

### 2.214.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象DOM不在時 | `ERR-NOT-002` |

## 2.215 INT-AUT-139 exportRawTelemetryJson

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 取得済みのマスク済み生データスナップショットJSONをファイルとしてローカルダウンロード保存する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.215.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-139-IN01` | 引数なし | `appState.rawTelemetry` をシリアライズ出力 | 任意 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.215.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-139-OUT01` | JSONダウンロード副作用 | `raw-telemetry-*.json` のダウンロード起動 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C01]] |

### 2.215.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スナップショット未取得時 | `ERR-NOT-002` |

## 2.216 INT-AUT-140 switchRawTelemetryTab

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-013` 内の5領域タブ（`commands`/`console`/`docker`/`ai`/`host`）を切り替え、必要時に該当パネルへスクロール・再描画する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.216.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-140-IN01` | tabNameパラメータ | 切替先タブ識別子 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C03]] |

### 2.216.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-140-OUT01` | タブ状態更新副作用 | アクティブタブ切替とパネル表示切替 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C03]] |

### 2.216.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未知タブ名指定時 | `ERR-VAL-006` |

## 2.217 INT-AUT-141 isPidAlive

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Windows（Win32 API）およびPOSIX（`os.kill(pid, 0)`）の両環境で、指定PIDのOSプロセスが生存しているか判定する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.217.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-141-IN01` | pidパラメータ | 生存確認対象のプロセスID（整数または不正値入力） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.217.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-141-OUT01` | 生存判定結果 | 生存中の場合 `True`、終了済み・未存在・不正PIDの場合 `False` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.217.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| OSプロセス照会エラーまたは不正値（`bool`・非整数・`0` 以下）入力時 | なし（`False` 返却） |

## 2.218 INT-AUT-142 recoverStaleActiveSessions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `active_sessions` の終了済みPID・不正PIDの孤立セッションを除去し、紐づく `in_progress_issues` 解放・監査イベント追記・リアルタイムログ出力・原子的保存を行う |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.218.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-142-IN01` | stateパラメータ | デーモン状態辞書（`active_sessions`, `in_progress_issues`, `sandbox_events` を含む） | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `INT-AUT-142-IN02` | 回収制御オプション | `state_json_path`, `trigger`（`startup`/`cycle_start`）, `now_jst`, `pid_alive_fn`, `verbose`, `cycle_number`, `max_audit_events`, `default_repo_id` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.218.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-142-OUT01` | 孤立セッション回収結果辞書 | `recovered_sessions`, `released_issues`, `recovered_count`, `state` を含む辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.218.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 状態ファイル原子的保存失敗時 | `ERR-SYS-001` |

## 2.219 INT-AUT-143 fetchClosedIssuesFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GitHub REST API から対象リポジトリのクローズ済み Issue 一覧（PR 要素を除外し、`closed_at`・`updated_at`・`number` 降順で上限 `limit` 件）を取得する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.219.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-143-IN01` | repo_rootパラメータ | リポジトリルートディレクトリ `repo_root` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-143-IN02` | github_repoパラメータ | 対象リポジトリID `owner/repo`（省略時は設定値） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-143-IN03` | limitパラメータ | 取得上限件数（1〜50、既定10） | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F08]] |
| `INT-AUT-143-IN04` | timeout_secパラメータ | HTTPタイムアウト秒数（既定 8.0） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-143-IN05` | urlopen_fnパラメータ | テスト用HTTPオープナー関数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-143-IN06` | raise_on_errorパラメータ | エラー時に例外を再送出するか（既定 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.219.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-143-OUT01` | Closed Issue一覧 | 純粋なClosed Issue要約辞書配列（`List[Dict[str, Any]]`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.219.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `REPO_ID_RE` 不適合リポジトリID指定時（`raise_on_error=True` 時送出、`False` 時 `[]` 返却） | `ERR-VAL-006` |
| 通信失敗・タイムアウト・非配列JSON応答時（`raise_on_error=True` 時例外送出、`False` 時 `[]` 返却） | `ERR-SYS-999` |

## 2.220 INT-AUT-144 fetchClosedPullsFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GitHub REST API から対象リポジトリのクローズ済み Pull Request 一覧（`merged` / `closed` 区分および関連 Issue 番号を含む）を取得する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` |

### 2.220.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-144-IN01` | repo_rootパラメータ | リポジトリルートディレクトリ `repo_root` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-144-IN02` | github_repoパラメータ | 対象リポジトリID `owner/repo`（省略時は設定値） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-144-IN03` | timeout_secパラメータ | HTTPタイムアウト秒数（既定 8.0） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-144-IN04` | urlopen_fnパラメータ | テスト用HTTPオープナー関数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-144-IN05` | raise_on_errorパラメータ | エラー時に例外を再送出するか（既定 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.220.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-144-OUT01` | Closed/Merged PR一覧 | PR番号・状態（`merged`/`closed`）・`linked_issues` を含む辞書配列（`List[Dict[str, Any]]`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.220.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `REPO_ID_RE` 不適合リポジトリID指定時（`raise_on_error=True` 時送出、`False` 時 `[]` 返却） | `ERR-VAL-006` |
| 通信失敗・タイムアウト・非配列JSON応答時（`raise_on_error=True` 時例外送出、`False` 時 `[]` 返却） | `ERR-SYS-999` |

## 2.221 INT-DOC-020 verifyExplanationDocuments

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 全5種ドキュメントひな型および `docs/reports/{daily,weekly,pr_drafts}/` 配下の実ドキュメントに対して平易「解説」章と統一4項目を検証する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.221.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-020-IN01` | repo_rootパラメータ | リポジトリルートディレクトリ `repo_root` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.221.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-020-OUT01` | 検査結果タプル | 検出エラー一覧と検査済みファイル件数（`Tuple[List[str], int]`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.221.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ひな型不在・解説章構造不適合・低水準実装詳細混入時 | `ERR-VAL-005` |

## 2.222 INT-AUT-145 validatePlainExplanationSection

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 5種ドキュメント（`pbi` / `pr` / `issue-comment` / `daily-report` / `weekly-report`）本文における平易「解説」章・統一4項目・非空・未置換プレースホルダ・低水準実装詳細（`[EXP-TOO-TECHNICAL]`）・禁止曖昧語・Q-09違反を検証する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-DOC-001` |

### 2.222.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-145-IN01` | contentパラメータ | 検査対象Markdown本文文字列 | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `INT-AUT-145-IN02` | doc_typeパラメータ | 文書種別（`pbi` / `pr` / `issue-comment` / `daily-report` / `weekly-report`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-145-IN03` | is_templateパラメータ | ひな型検査モードか否か（既定 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.222.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-145-OUT01` | 違反メッセージ配列 | 固有エラーコード付き違反メッセージ配列（`List[str]`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.222.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未対応 `doc_type` 指定時 | `ERR-VAL-006` |

## 2.223 INT-AUT-146 validateDocumentFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定ファイルパスを読み込み、5種ドキュメントの平易「解説」章検査・実コメント（`issue-comment` 非テンプレート時）全章の未置換 `{{...}}` プレースホルダ禁止検査・全文Q-09検査を実行して構造化判定結果を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.223.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-146-IN01` | file_pathパラメータ | 検証対象Markdownファイルパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `INT-AUT-146-IN02` | doc_typeパラメータ | 文書種別（`pbi` / `pr` / `issue-comment` / `daily-report` / `weekly-report`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-146-IN03` | is_templateパラメータ | ひな型検査モードか否か（既定 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.223.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-146-OUT01` | 文書検査結果辞書 | `decision`（`PASS` / `FAIL`）・`doc_type`・`violations`・`file` を含む辞書（`Dict[str, Any]`） | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

### 2.223.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象ファイル不在時 | `ERR-NOT-002` |
| 未対応 `doc_type` 指定時 | `ERR-VAL-006` |

## 2.224 INT-AUT-147 generateIssueCompletionCommentFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Issue完了コメントテンプレート（`docs/templates/tpl_95_issue_completion_comment.md`）に準拠した6章構成（`## 1. 解説` 4項目＋公開情報・変更概要・検証結果・Stage B最終独立レビュー・Q-09確認）のIssue完了コメントMarkdownを生成する（既存4〜5引数呼出との後方互換維持） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.224.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-147-IN01` | repo_rootパラメータ | リポジトリルートディレクトリ `repo_root` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-147-IN02` | issue_infoパラメータ | 対象Issue情報辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-147-IN03` | pbi_idパラメータ | 対象PBI識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-147-IN04` | pbi_rel_pathパラメータ | 関連PBI相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-147-IN05` | issue_body_hint / 公開詳細11任意引数 | Issue本文ヒント、`published_commit_sha`、`pr_number`、`target_branch`、`change_summary`、`changed_areas`、`build_status`、`test_summary`、`rtm_summary`、`stage_b_review_decision`、`stage_b_review_counts`、`should_followups`、`q09_compliance_note` | 任意 | [[05_file_format_specification#2.13 DAT-FIL-013 IssueCompletionCommentMarkdownFile|DAT-FIL-013]] |

### 2.224.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-147-OUT01` | 相対出力パス | リポジトリルート基準の生成Markdown相対POSIXパス（`str`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.224.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 完了コメントドラフト書込失敗時 | `ERR-SYS-001` |
| 設定 `daemon.pr_drafts_dir` がリポジトリ外脱出を含む場合 | `ERR-VAL-006` |

## 2.225 INT-AUT-148 parseIndependentReviewOutput

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 独立AIレビュアー（`review_ai`）の出力テキストからJSON構造（4区分指摘およびStage A→B 6観点根拠表）を抽出し、根拠欠落・一言通過・構文破損を `ERR-VAL-008` としてフェイルクローズ判定する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |

### 2.225.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-148-IN01` | raw_textパラメータ | 独立AIレビュアーが出力した生テキスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-148-IN02` | review_phaseパラメータ | 審査工程（`stage_a_to_b` 既定＝観点1..6、`stage_b_final`＝観点1..7） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.225.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-148-OUT01` | 構造化レビュー結果 | 判定・6観点表・4区分指摘配列・違反メッセージ配列を含む辞書 | 必須 | [[06_data_structure_specification#2.22 DAT-TYP-022 IndependentReviewResult|DAT-TYP-022]] |

### 2.225.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| JSON解析不能・必須観点（6または7）未充足・確認根拠の定型句のみ・4点セット欠落時 | `ERR-VAL-008` |

## 2.226 INT-AUT-149 registerHumanCheckItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 独立レビュー結果（Stage A→B／Stage B 最終の共通）の `HUMAN-CHECK` 4点セットを `HC-{issue_number}-{seq:02d}` 形式で `human_check_items`（`status: pending`）へ重複なく登録し、要約文配列を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |

### 2.226.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-149-IN01` | curr_stateパラメータ | 更新対象のデーモン状態辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-149-IN02` | parsed_reviewパラメータ | 解析済み独立レビュー結果 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-149-IN03` | issue_number / pbi_idパラメータ | 紐づけ対象のIssue番号とPBI識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.226.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-149-OUT01` | エスカレーション要約配列 | `{管理ID}: {論点}` 形式の文字列配列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.226.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 要素が辞書でない HUMAN-CHECK を受けた場合は当該要素をスキップする | なし（例外を送出しない） |

## 2.227 INT-AUT-150 evaluateIndependentReviewResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 独立レビューワーカーの実行結果（終了コード・標準出力）を、審査工程（`stage_a_to_b` / `stage_b_final`）に応じて共通ロジックで `PASS` / `REJECT` / `ESCALATE` のゲート判定辞書へ変換する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |

### 2.227.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-150-IN01` | review_resパラメータ | ワーカー実行結果辞書（`returncode`, `stdout`, `stderr`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-150-IN02` | review_phaseパラメータ | 審査工程識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-150-IN03` | curr_state / issue_number / pbi_idパラメータ | HUMAN-CHECK 登録先状態辞書と対象Issue・PBI | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-150-IN04` | drafter_role / reviewer_roleパラメータ | 起票・実装ロールと審査ロール（判定辞書へ記録） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.227.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-150-OUT01` | ゲート判定辞書 | `decision`, `violations`, `escalations`, `independent_review` を含む辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.227.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非ゼロ終了・JSON解析不能・必須観点欠落・定型句のみ根拠・4点セット欠落時 | `ERR-VAL-008` |

## 2.228 INT-AUT-151 buildIndependentReviewPrompt

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 独立レビュー用ワーカーコマンドに埋め込む Q-09 準拠（外部由来 `{issue_title}` を含まない）プロンプト本文を審査工程別に生成する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |

### 2.228.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-151-IN01` | review_phaseパラメータ | 審査工程識別子（`stage_a_to_b` / `stage_b_final`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.228.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-151-OUT01` | プロンプト文字列 | `{reviewer_role}`・`{pbi_path}`・`{issue_number}`・`{pbi_id}` のみをプレースホルダとして含む指示文 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.228.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未知の `review_phase` が指定された場合 | `ERR-VAL-006` |

## 2.229 INT-AUT-152 finalizePbiToDone

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 独立レビュー `PASS`（または無効化時）の後に、`docs/backlog/in_progress/` の対象Issue専用PBIを `docs/backlog/done/` へ移動して `status: "done"` へ更新する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |

### 2.229.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-152-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-152-IN02` | pbi_id / issue_numberパラメータ | 対象PBI識別子とIssue番号 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.229.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-152-OUT01` | 移動後PBIパス | 移動した `done/` 配下のパス（対象が `in_progress/` に無い場合は `None`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.229.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 移動先に同名ファイルが既に存在する場合 | `ERR-VAL-005` |

## 2.230 INT-AUT-153 validateStageAgentsConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | リポジトリ別工程上書き辞書 `stage_agents`（9工程：`A-Plan`〜`B-Review`）のプロバイダ・モデル・思考レベル・`execution_options`（`context_window_tokens`, `require_docker_isolation`, `endpoint_url`, `escalation_*`）を型・境界値・URL・危険文字規則で検証・正規化する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.230.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-153-IN01` | repo_root / stage_agents_raw / default_provider | リポジトリルート、未検証 `stage_agents` 辞書、既定プロバイダ名 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.230.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-153-OUT01` | 正規化済み `stage_agents` 辞書 | 標準9工程キーのみを含む検証済み工程別設定マップ | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.230.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未知工程キー・未知オプションキー・未登録プロバイダ・未許可モデル/思考レベル・危険文字・不正 `endpoint_url`・型/境界値違反時 | `ERR-VAL-006` |

## 2.231 INT-AUT-154 resolveStageAgentConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定された工程キーに対してリポジトリの `stage_agents` を解決し、未設定時はリポジトリ既定値へフォールバックし、`execution_mode` および `endpoint_url` を含めて返却する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.231.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-154-IN01` | repo_root / stage_key / repo_id | リポジトリルート、標準9工程キー、任意対象リポジトリID | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.231.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-154-OUT01` | 解決済み工程エージェント辞書 | `agent_provider`, `model_name`, `thinking_level`, `execution_options`, `execution_mode`, `endpoint_url`, `source` | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.231.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未知工程キーまたは設定内不正値検出時 | `ERR-VAL-006` |

## 2.232 INT-AUT-155 getRecommendedHybridStageAgentsPreset

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 親Issue #64 工程分担表および確定方針 `HC-55-02` 案Aに準拠した9工程の推奨ハイブリッド設定プリセット辞書を返却する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.232.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-155-IN01` | なし | 引数なし | 任意 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.232.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-155-OUT01` | 推奨ハイブリッドプリセット辞書 | `A-Plan`〜`B-Review` の推奨設定マップ | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.232.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 想定外のメモリコピー失敗時 | `ERR-SYS-999` |

## 2.233 INT-AUT-156 invokeHttpChatCompletionWorker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `execution_mode: "http"` プロバイダ（`llama-server` 等）に対し、OpenAI互換 `/v1/chat/completions` エンドポイントへ標準ライブラリ経由でHTTP POSTし応答テキストを取得する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.233.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-156-IN01` | endpoint_url / model_name / prompt | 接続先ベースURL、モデルID、ワーカー指示プロンプト | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.233.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-156-OUT01` | ワーカー実行結果辞書 | `returncode`, `stdout`, `stderr`, `endpoint_url`, `model_name` | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.233.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `endpoint_url` 指定時 | `ERR-VAL-006` |
| 通信失敗・HTTP異常・応答JSON解析失敗時 | `ERR-ENV-004` |

## 2.234 INT-AUT-157 renderRepoStageAgentsSection

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-011-C02` カード内の9工程別エージェント設定グリッド・推奨ハイブリッドプリセット適用・`agent_providers_catalog` 動的選択肢を描画し保存ペイロードを収集する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.234.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-157-IN01` | card / repoItem | リポジトリ設定カード要素および `repositories[]` エントリオブジェクト | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

### 2.234.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-157-OUT01` | DOM更新および収集済み `stage_agents` 辞書 | 9工程のUI反映および `PUT /api/v1/config/repositories` 送信用辞書 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.234.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正数値・URL入力時 | `ERR-VAL-006` |

## 2.235 INT-AUT-158 validateSafeEndpointUrl

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 工程別設定の `endpoint_url` 文字列を検証し、`http://` / `https://` かつ危険文字・空白を含まない安全URLのみを許可する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.235.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-158-IN01` | endpoint_urlパラメータ | 接続先ベースURL文字列 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023-F05]] |

### 2.235.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-158-OUT01` | 検証済みURL文字列 | トリム・検証済みURL | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023-F05]] |

### 2.235.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 型不正・空文字・非HTTP(S)スキーム・ホスト欠落・危険文字時 | `ERR-VAL-006` |

## 2.236 INT-AUT-159 syncModelAndThinkingElements

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定プロバイダに基づきモデル・思考レベルselect要素をカタログ同期する共通ヘルパー |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.236.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-159-IN01` | providerName / modelEl / thinkingEl | プロバイダ識別子および対象DOMセレクト要素群 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

### 2.236.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-159-OUT01` | DOM状態更新 | モデル・思考レベル選択肢の同期副作用 | 必須 | [[07_screen_specification#3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー|SCR-011-C02]] |

### 2.236.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象要素不在時 | なし（早期リターン） |

## 2.237 INT-AUT-160 buildProviderOptionsHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | カタログ辞書からプロバイダ選択用 `<option>` HTML文字列を動的生成する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.237.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-160-IN01` | selectedProvider / includeInheritOption | 選択中プロバイダ名と継承選択肢フラグ | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

### 2.237.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-160-OUT01` | option HTML文字列 | エスケープ済み `<option>` 要素群 | 必須 | [[07_screen_specification#3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー|SCR-011-C02]] |

### 2.237.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| カタログ空時 | なし（標準8種フォールバック） |

## 2.238 INT-AUT-161 getFallbackRecommendedHybridPreset

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUI側で推奨ハイブリッドプリセット（`HC-55-02` 案A準拠）を取得・複製する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` |

### 2.238.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-161-IN01` | なし | 引数なし | 任意 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.238.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-161-OUT01` | 推奨プリセットマップ | 9工程分の推奨設定オブジェクト | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.238.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| バックエンド未取得時 | なし（クライアント内蔵定義返却） |

## 2.239 INT-AUT-162 validateStageExecutionMode

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `daemon.stage_execution_mode` 設定値またはCLI引数を検証し、未指定時は `'split'` を返し、不正値指定時は `ERR-VAL-006` を送出する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.239.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-162-IN01` | modeパラメータ | 工程実行モード文字列（`'split'` / `'legacy_single'` / `None`） | 任意 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.239.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-162-OUT01` | 正規化実行モード | `'split'` または `'legacy_single'` の文字列 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.239.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 文字列型不正または許可値以外指定時 | `ERR-VAL-006` |

## 2.240 INT-AUT-163 generateStageHandoffReport

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 工程完了証跡・変更ファイル・次工程入力範囲・`B5-Test` エスカレーション情報または `B-Review` 差し戻し詳細を `tpl_87`〜`tpl_93` へ展開し、`docs/reports/handoff/{PBI_ID}/` へ生成する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.240.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-163-IN01` | repo_root / pbi_id / issue_number | 対象リポジトリとPBI・Issue識別情報 | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |
| `INT-AUT-163-IN02` | from_stage / to_stage / context | 遷移元・遷移先工程キー、変更ファイル、関連ID、ビルド/テスト/レビュー要約、および `context_window_tokens` 上限情報 | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |

### 2.240.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-163-OUT01` | 生成ハンドオフパス | 生成済み `docs/reports/handoff/{PBI_ID}/*.md` の `Path` | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |

### 2.240.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未定義工程遷移指定またはリポジトリ境界外パス指定時 | `ERR-VAL-006` |

## 2.241 INT-AUT-164 validateHandoffReportFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 生成されたハンドオフ文書の必須Frontmatter・4セクション・未置換プレースホルダ0件・Q-09（ホストパス/PII/ハングル非混入）を検証する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.241.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-164-IN01` | handoff_path / expected_meta | 検査対象ハンドオフファイルパスおよび期待 `pbi_id`・`from_stage`・`to_stage` | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |

### 2.241.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-164-OUT01` | 検証結果辞書 | `DAT-TYP-024` 準拠の `decision` (`PASS`/`FAIL`) と `violations` 配列 | 必須 | [[06_data_structure_specification#2.24 DAT-TYP-024 HandoffValidationResult|DAT-TYP-024]] |

### 2.241.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ファイル不在時 | `ERR-NOT-002` |
| Frontmatter・4セクション・プレースホルダ・Q-09違反時（`FAIL` 返却） | `ERR-VAL-008` |

## 2.242 INT-AUT-165 executeB5TestSelfDebugLoop

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `B5-Test` においてローカルLLMによるテスト自己デバッグ反復を `escalation_retry_threshold` 回まで実行し、連続失敗到達時のみクラウドLLMエスカレーション先へ自動移行して結果を記録する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.242.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-165-IN01` | repo_root / issue_info / pbi_path | 対象リポジトリ、Issue情報、PBIパス、および `05_b4_to_b5.md` パス | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |
| `INT-AUT-165-IN02` | stage_cfg / test_checker / runner | `B5-Test` 工程解決設定（閾値・エスカレーション先・Docker隔離）、テスト検証関数、およびワーカーランナー | 任意 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

### 2.242.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-165-OUT01` | 反復・エスカレーション結果 | `passed`, `cli_missing`, `escalated`, `escalation_summary`, `attempts_used`, `error_message` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.242.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| CLIバイナリ未導入時 | `ERR-ENV-004` |
| エスカレーション後もテスト失敗または未設定で上限到達時 | `ERR-VAL-005` |

## 2.243 INT-AUT-166 resolveDockerIsolatedCommand

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ホスト稼働時にコンテナ内実行コマンド（`npm`/`npx`/`node`/`python3`）を `docker compose run --rm app` 経由へ統一ルーティングし、コンテナ委譲有無フラグを返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.243.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-166-IN01` | repo_root / raw_cmd / force_docker | リポジトリルート、実行予定コマンド文字列、および `require_docker_isolation` 強制フラグ | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023-F05]] |

### 2.243.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-166-OUT01` | 解決済みコマンドと委譲フラグ | `(exec_cmd, docker_delegated)` タプル | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.243.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `force_docker=True` 下で `docker` または Compose 定義が必須検証不可の場合（環境外ではフォールバックまたは失敗通知） | `ERR-ENV-005` |

## 2.244 INT-AUT-167 validateBranchStrategyAndConcurrency

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `daemon.branch_strategy`（`'local_stacked'` 既定 / `'current_branch'` 退避）と `max_concurrent_issues` の整合性を検証する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.244.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-167-IN01` | branch_strategy / max_concurrent_issues | ブランチ戦略文字列（省略時 `'local_stacked'`）および最大並行Issue数整数 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.244.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-167-OUT01` | 正規化戦略名 | 検証済み `'local_stacked'` または `'current_branch'` | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.244.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未定義 `branch_strategy`・非文字列指定時（`""` および `None` は `'local_stacked'` へフォールバック）、`bool`/`float`/非整数・範囲外（`1〜10` 外）指定時、または `'local_stacked'` かつ `max_concurrent_issues > 1` 指定時 | `ERR-VAL-006` |

## 2.245 INT-AUT-168 prepareLocalStackedBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `.git` 管理下かつ `'local_stacked'` 時に空スタックなら `main`（`sync_origin_main` 安全フォールバック同期付き）、非空時は直前正常先端 `stack_head_branch` から規約準拠ブランチをローカル作成・チェックアウトする（`.git` 不在時は安全スキップ） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.245.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-168-IN01` | repo_root / state / issue_info | リポジトリルート、現在状態辞書、選定済みIssue辞書（`compliant_branch_name` 含む） | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `INT-AUT-168-IN02` | branch_strategy / sync_origin_main / git_runner | ブランチ戦略、空時 `origin/main` 同期フラグ、および任意 Git 実行注入関数 | 任意 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.245.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-168-OUT01` | ブランチコンテキスト辞書 | `active`, `head_branch`, `base_branch`, `base_sha`, `rollback_branch`, `rollback_sha`, `sync_warning` | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.245.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 作業ツリーに未コミット追跡変更が残留している場合、またはブランチ作成・チェックアウトに失敗した場合 | `ERR-ENV-005` |

## 2.246 INT-AUT-169 commitFinalizedPbiChanges

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `finalize_pbi_to_done()` 後の `docs/backlog/` 移動差分を `[B6-RTM]docs: ...` でローカルコミットし、作業ツリーをクリーン化して確定 `head_sha` を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.246.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-169-IN01` | repo_root / pbi_id / issue_number / branch_ctx | リポジトリルート、PBI ID、Issue番号、およびアクティブブランチコンテキスト辞書 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.246.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-169-OUT01` | 確定コミットSHA | `HEAD` の40桁コミットSHA（非Gitまたは非アクティブ時は `""`） | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025-F07]] |

### 2.246.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `git add` / `git commit` / `git rev-parse` が非ゼロ終了した場合 | `ERR-ENV-005` |

## 2.247 INT-AUT-170 promoteStackedBranchToLedger

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 正常完了した作業ブランチの12フィールドエントリを `DAT-TYP-025` 形式で生成し、`local_stack[]` 追記と `stack_head_branch` 昇格を行う |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.247.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-170-IN01` | state / branch_ctx / issue_number / pbi_id / pr_draft_path | 状態辞書、ブランチコンテキスト、Issue・PBI識別子、PRドラフト相対パス | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |
| `INT-AUT-170-IN02` | stage_b_review_summary / human_checks / head_sha / has_conflict / now_jst | Stage B最終レビュー要約、人間確認事項配列、確定SHA、競合フラグ、基準JST日時 | 任意 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.247.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-170-OUT01` | 登録済みスタックエントリ | `DAT-TYP-025` 準拠の12フィールド辞書（`status` 決定済み） | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.247.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 必須コンテキスト項目（`head_branch` 等）欠落時 | `ERR-VAL-006` |

## 2.248 INT-AUT-171 isolateAndRollbackStackedBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 失敗・保留（`ESCALATE`・`PBI_APPROVAL_PENDING`・DoD/Step 8-9異常含む）時に作業ツリー未コミット変更をクリーン化して失敗ブランチをローカル残置隔離し、`local_stack[]` へ昇格させず直前正常スタック先端へチェックアウト復帰する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` |

### 2.248.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-171-IN01` | repo_root / state / branch_ctx / issue_number / reason | リポジトリルート、状態辞書、ブランチコンテキスト、Issue番号、隔離理由文字列 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F12]] |

### 2.248.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-171-OUT01` | 隔離結果辞書 | `isolated`, `isolated_branch`, `restored_branch`, `cleaned_worktree` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F12]] |

### 2.248.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 退避・クリーン化または直前正常先端への復帰チェックアウトに失敗した場合 | `ERR-ENV-005` |

## 2.249 INT-AUT-172 resolveStackedBranchHumanChecks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `local_stack[]` 上の `needs_review` エントリに紐づく未解消 `human_checks`（任意 `hc_ids` 指定時は該当IDのみ、未指定時は全件）を過去実績 `resolved_human_checks` へ分離退避し、状態配列 `human_check_items` の一致項目を `resolved` へ更新した上で、未解消 `human_checks` が0件となった場合のみ現在 `status` を `ready_to_publish`（先頭時）または `waiting_parent`（2件目以降）へ正式遷移させる |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |

### 2.249.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-172-IN01` | state / issue_number / head_branch / resolution_note / now_jst | 状態辞書、対象Issue番号またはブランチ名、解消メモ、基準JST日時 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.249.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-172-OUT01` | 解消済みエントリ結果 | 更新済み `LocalStackEntry` と遷移後 `status` を含む辞書 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.249.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象エントリ不在時または対象が `conflict` 状態時 | `ERR-VAL-006` |

## 2.250 INT-AUT-173 publishBottomStackBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | リポジトリオーナー専用に `local_stack[0]`（`stack_index == 0`, `base_branch == 'main'`, `status == 'ready_to_publish'`）を事前安全ゲート（オーナーアカウント認証・トークン・`noreply`・差分/コメントスキャン）通過後にローカル Squash Merge＋`git push origin main` し、拡充済み完了コメント投稿・クローズ保証・上位Restack・`b1` 削除を実行する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |

### 2.250.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-173-IN01` | repo_root / state / state_json_path | リポジトリルート、状態辞書、状態JSON保存先パス | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `INT-AUT-173-IN02` | sync_origin_main / git_runner / urlopen_fn / identity_fetcher / github_token / now_jst | 本流同期フラグ、テスト注入用 Git/HTTP/認証取得関数、トークン、基準JST日時 | 任意 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

### 2.250.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-173-OUT01` | 公開・Restack結果辞書 | `published_issue`, `published_sha`, `comment_posted`, `issue_closed`, `restack_result`, `deleted_branch`, `api_comment_pending` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F13]] |

### 2.250.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| スタック空・先頭以外・`status != 'ready_to_publish'` 時 | `ERR-VAL-006` |
| オーナー検証失敗・トークン不在・`noreply`未設定・秘密情報/絶対パス検知・`merge --squash` 競合・`push` 失敗・`sync_origin_main` 非FF時 | `ERR-ENV-005` |

## 2.251 INT-AUT-174 restackUpperStackBranches

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 残存する上位スタック（`b2`, `b3`...）を新しい親ブランチ基準へ順次 `git rebase --onto` で連鎖更新し、`local_stack[]` と `stack_head_branch` を再計算する（競合時は即 `git rebase --abort`＋`status='conflict'` 記録・停止） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |

### 2.251.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-174-IN01` | repo_root / state / new_root_base_branch / initial_old_base_sha / start_index / git_runner | リポジトリルート、状態辞書、新基準親ブランチ、旧親SHA、開始インデックス、Git実行注入関数 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.251.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-174-OUT01` | Restack結果辞書 | `status`（`RESTACKED`/`EMPTY`/`CONFLICT`）、`rebased_branches`、`conflict_branch`、`stack_head_branch` | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.251.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| リベース対象外パラメータまたは作業ツリー汚染時 | `ERR-ENV-005` |

## 2.252 INT-AUT-175 dropAndRestackBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `local_stack[]` 上の指定ブランチを除外して既定で `escalated_stack_branches` へ隔離退避（`delete_branch=True` 時のみ削除）し、後続子ブランチを親基準へ安全に再スタックして末尾削除時を含め `stack_head_branch` を再計算する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |

### 2.252.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-175-IN01` | repo_root / state / issue_number / head_branch / delete_branch / reason / state_json_path / git_runner | リポジトリルート、状態辞書、対象Issueまたはブランチ名、ローカル削除フラグ、理由、保存先、Git実行注入関数 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.252.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-175-OUT01` | Drop・再スタック結果辞書 | `dropped_entry`, `deleted_branch`, `restack_result`, `stack_head_branch` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

### 2.252.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象エントリ不在時 | `ERR-VAL-006` |
| 作業ツリー汚染または Git 状態取得失敗時 | `ERR-ENV-005` |

## 2.253 INT-AUT-176 buildLocalStackDailyRows

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `daemon_state.json` の `local_stack[]` 各エントリから層順・Issue番号・PBI ID・ブランチ関係（`base ← head`）・`git diff --numstat` 差分規模・DoD結果・Stage B独立レビュー要約・4値公開可否ラベルを構築し、Q-09サニタイズと表保護付きの日報8列表文字列を生成する（循環インポート回避のため `autonomous_daemon.py` 非参照） |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |

### 2.253.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-176-IN01` | repo_root / resolved_state / diff_runner | リポジトリルート、正規化または読込済み状態辞書、任意のテスト注入用差分取得関数 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.253.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-176-OUT01` | ローカルスタック一覧Markdown表行 | `LOCAL_STACK_ROWS` へ埋め込むMarkdownテーブル行文字列 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006-F05]] |

### 2.253.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `.git` 不在・SHA/ブランチ未存在・`git diff` 失敗時（例外送出せず `"取得不可"` へ安全フォールバック） | `ERR-ENV-005` |

## 2.254 INT-AUT-177 applyPendingStackDirectives

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 日報・週報スキャンで抽出された未処理の非同期スタック指示（`[APPROVE: HC-xxx]` / `[RESOLVE: ...]` / `[DROP: #xx]` / `[RESTACK]`）をレポート単位＋指示指紋粒度の `processed_stack_directives` で1回限り冪等実行し、`HC` 個別解消・安全既定 `delete_branch=False` 隔離退避・再スタック連携を行う |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |

### 2.254.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-177-IN01` | repo_root / state / git_runner / now_jst / verbose | リポジトリルート、状態辞書、Git実行注入関数、基準JST日時、ログ出力フラグ | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F14]] |

### 2.254.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-177-OUT01` | 指示適用結果辞書 | `applied_directives`, `skipped_duplicates`, `errors` を含む実行サマリー辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F14]] |

### 2.254.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象不在またはリベース競合時（サイクル停止せず警告記録・`conflict` 保存へフォールバック） | `ERR-VAL-006` |

## 2.255 INT-AUT-178 validateRepositoriesConcurrencyPolicy

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `daemon.branch_strategy` と `repositories[]` 全要素の `max_concurrent_issues` を検証し、リポジトリ単位制約（`local_stacked` 時は全有効リポジトリ各 `1`、`current_branch` 時は各 `1〜10`）およびPC物理リソース保護用の全有効リポジトリ合算上限（`1〜10`、`bool`/`float`/非数値拒否）を判定する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.255.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-178-IN01` | branch_strategy / repositories | ブランチ戦略文字列およびリポジトリ設定オブジェクト配列 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F06]] |

### 2.255.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-178-OUT01` | 検証済み戦略・合算並行数 | `(resolved_strategy, total_enabled_concurrency)` タプル | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F10]] |

### 2.255.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `branch_strategy` 不正、`bool`/`float`/非数値、`1〜10` 範囲外、`local_stacked` 時有効リポジトリ `> 1`、または有効リポジトリ合算 `> 10` 時 | `ERR-VAL-006` |

## 2.256 INT-AUT-179 buildIssueCompletionCommentText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `tpl_95_issue_completion_comment.md` に準拠した6章構成の Issue 完了コメント文字列をディスク書き出しなし（作業ツリー非汚染）で純粋生成する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.256.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-179-IN01` | 完了コメント構築パラメータ | `repo_root`, `issue_info`, `pbi_id`, `pbi_rel_path`, `pr_number`, `published_commit_sha`, `target_branch`, および各種要約・審査結果引数 | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026-F06]] |

### 2.256.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-179-OUT01` | 完了コメントMarkdown文字列 | 全6章プレースホルダ置換済みのMarkdown本文文字列 | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026-F06]] |

### 2.256.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| テンプレートパス境界違反または不正設定パス時 | `ERR-VAL-006` |

## 2.257 INT-AUT-180 buildLocalStackGuiItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | プライマリ状態ファイルの `local_stack[]`（マルチリポジトリ時は先頭プライマリ状態基準で解決）から層番号・`publishable`・Q-09マスク済み `diff_stat`・Stage B要約・`HUMAN-CHECK` を付与したGUI表示用配列を構築する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`FN-AUT-008`, `FN-AUT-181`, `FN-AUT-182`) |

### 2.257.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-180-IN01` | repo_root / state / diff_runner | リポジトリルート、正規化済み状態辞書、任意のテスト用差分計測関数 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

### 2.257.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-180-OUT01` | GUI用スタック配列 | `layer_number`, `publishable`, `diff_stat` 付きのマスク済みスタックエントリ配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F10]] |

### 2.257.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 先頭ハイフン付きGit参照名検知時 | `ERR-VAL-006` |

## 2.258 INT-AUT-181 getLocalStackDiffPayload

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定 `issue_number` のローカルスタック層について、変更ファイル一覧（最大200件）・マスク済み統合Diff（最大200KB/2,000行、非Git時200フォールバック）・Stage B 4区分・`HUMAN-CHECK`・非汚染完了コメントプレビューを返す |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`FN-AUT-010`) |

### 2.258.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-181-IN01` | repo_root / issue_number / state_json_path | リポジトリルート、正整数 Issue番号、状態ファイルパス、任意 `git_runner` | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |

### 2.258.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-181-OUT01` | スタックDiff応答辞書 | `DAT-TYP-026` 準拠のマスク済み応答辞書 | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |

### 2.258.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `issue_number` 不正または先頭ハイフン付きGit参照名時 | `ERR-VAL-006` |
| 指定 `issue_number` が `local_stack[]` に存在しない場合 | `ERR-NOT-002` |

## 2.259 INT-AUT-182 executeLocalStackGuiAction

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 排他ロック取得下で `publish-bottom`（最下層限定・`confirmed: true` 必須・事前アカウント検証・安全スキャン強制）・`resolve-review`・`drop`（既定 `delete_branch: false`）・`restack` を実行し、状態保存と SSE 更新通知を行う |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`FN-AUT-010`) |

### 2.259.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-182-IN01` | action / body_obj / issue_number | 操作種別、リクエストJSON辞書、対象Issue番号（任意）、各種注入フック | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |

### 2.259.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-182-OUT01` | 操作結果辞書 | `DAT-TYP-027` 準拠の操作結果および更新後 `local_stack[]` | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |

### 2.259.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `confirmed != true`、最下層以外、`ready_to_publish` 以外、または不正指定時 | `ERR-VAL-006` |
| 並行変更操作による排他ロック取得失敗時（HTTP `409`） | `ERR-VAL-007` |
| 事前アカウント検証・安全スキャン・Git同期/競合/Push異常時（`[ERR-ENV-005]` 伝播） | `ERR-ENV-005` |

## 2.260 INT-AUT-183 buildLocalStackKanbanGroupHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-008`「完了・PR」列最上部に表示する「ローカル承認待ちスタック」階層グループ（`Layer 1`→`2`→`3`、依存チェーン、状態バッジ、Diff規模、クリック遷移属性）のHTMLをエスケープ安全に構築する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` (`FN-AUT-071`) |

### 2.260.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-183-IN01` | localStack | `GET /api/v1/overview` の `local_stack[]` 配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F10]] |

### 2.260.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-183-OUT01` | スタック階層グループHTML | エスケープ済みHTML文字列（空時は空文字列） | 必須 | [[07_screen_specification#3.8 SCR-008 フルHD常時監視コックピット（計器盤カンバン）|SCR-008-C08]] |

### 2.260.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正・非配列入力時（空文字列へ安全フォールバック） | `ERR-VAL-001` |

## 2.261 INT-AUT-184 renderLocalStackQueuePanel

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-009` 日報ドロワー内の「下から順マージキュー（`SCR-009-C07`）」を描画し、4タブ（Diff / Stage B 4区分 / HUMAN-CHECK / 完了コメントプレビュー）・`Layer 1` 限定確認ダイアログ付き公開・`Layer 2` 以降ロック表示・差し戻し破棄・手動Restackを制御する |
| 提供元 | `MOD-AUT-002` (`gui/app.js`) |
| 利用元 | `MOD-AUT-002` (`FN-AUT-069`, `FN-AUT-074`) |

### 2.261.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-184-IN01` | localStack / focusIssueNumber | 現在スナップショットの `local_stack[]` および選択中 Issue番号（任意） | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |

### 2.261.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-184-OUT01` | DOM更新結果 | `SCR-009-C07` の一覧・4タブ・ボタン状態DOM更新結果 | 必須 | [[07_screen_specification#3.9 SCR-009 日報・週報閲覧および即時返答ドロワー|SCR-009-C07]] |

### 2.261.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `/api/v1/stack/*` API呼び出し失敗時（UIフィードバック帯へエラー表示） | `ERR-SYS-999` |

## 2.262 INT-AUT-185 resolveDaemonPidLockPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | リポジトリルートおよび任意の `state_json_path` から `daemon.pid.json` の単一正本パスを安全解決する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` (`daemon_process_manager.py`, `autonomous_gui_server.py`), `MOD-AUT-001` (`autonomous_daemon.py`) |

### 2.262.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-185-IN01` | repo_root / state_json_path | リポジトリルートパスおよび任意の状態ファイルパス | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.262.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-185-OUT01` | pid_lock_path | `daemon.pid.json` の解決済み `Path` オブジェクト | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.262.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `daemon.state_file_path` 設定が絶対パス・NUL文字・リポジトリ境界外の場合 | `ERR-VAL-006` |

## 2.263 INT-AUT-186 readDaemonPidLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `daemon.pid.json` を読み込み、`bool` 型や `0` 以下 PID を除外して正整数 `pid` を持つ有効ロック辞書のみ返却する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-002` (`daemon_process_manager.py`), `MOD-AUT-001` (`autonomous_daemon.py`) |

### 2.263.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-186-IN01` | lock_path | `daemon.pid.json` ファイルパス | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.263.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-186-OUT01` | lock_data | 検証済みロック辞書（不在・破損・不正PID時は `None`） | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.263.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| JSON解析失敗・読込失敗時（`None` へ安全フォールバック） | `ERR-SYS-999` |

## 2.264 INT-AUT-187 acquireDaemonPidLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 既存ロックの生存確認（自己PID一致時は既存GUIメタデータ保持継続、別生存PID時は `ERR-VAL-007` 拒否、死滅PID時は掃除）の後に `daemon.pid.json` を原子的に書き込む |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-001` (`autonomous_daemon.py`), `MOD-AUT-002` (`daemon_process_manager.py`) |

### 2.264.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-187-IN01` | lock_path / pid / metadata | ロックファイルパス、登録PID、開始時刻、`managed_by_gui`、実行モード、`options`、任意 `stop_signal_path`・`pid_alive_fn` | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.264.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-187-OUT01` | written_lock_data | 原子的保存された `daemon.pid.json` 辞書 | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.264.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 別プロセスの生存中デーモンロックが既に存在する場合（`RuntimeError` 送出） | `ERR-VAL-007` |

## 2.265 INT-AUT-188 releaseDaemonPidLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デーモン終了時に `daemon.pid.json` の記録 `pid` が `owner_pid` と一致する場合のみ安全にロックおよび停止シグナルを削除解放する |
| 提供元 | `MOD-AUT-002` (`scripts/sandbox_monitor.py`) |
| 利用元 | `MOD-AUT-001` (`autonomous_daemon.py`), `MOD-AUT-002` (`daemon_process_manager.py`) |

### 2.265.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-188-IN01` | lock_path / owner_pid | ロックファイルパス、解放要求元PID、任意 `stop_signal_path` | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

### 2.265.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-188-OUT01` | released | 解放実行時は `True`、他プロセス所有のため保護スキップ時は `False` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.265.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 解放時ファイル削除に失敗した場合（安全側保護） | `ERR-SYS-999` |

## 2.266 INT-AUT-189 getUnfilledFeedbackMarker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | レポート種別（`'daily'` / `'weekly'`）に応じた正規の未記入マーカー行文字列を単一正本から返却する |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` (`generate_reports.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.266.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-189-IN01` | report_type | レポート種別（`'daily'` または `'weekly'`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile\|DAT-FIL-006-F02]] |

### 2.266.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-189-OUT01` | unfilled_marker | 種別別の正規未記入行（日報: `- **メンテナー指示:** 【未記入】`、週報: `- **返答・指示メモ:** 【未記入】`） | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.266.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `report_type` が `'daily'` / `'weekly'` 以外の場合（`ValueError` 送出） | `ERR-VAL-006` |

## 2.267 INT-AUT-190 getFilledFeedbackMarker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | レポート種別（`'daily'` / `'weekly'`）に応じたGUI記録済みラベル行文字列を単一正本から返却する |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.267.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-190-IN01` | report_type | レポート種別（`'daily'` または `'weekly'`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile\|DAT-FIL-006-F02]] |

### 2.267.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-190-OUT01` | filled_marker | 種別別の記録済み見出し行（日報: `- **メンテナー指示:** GUI経由で記録済み`、週報: `- **返答・指示メモ:** GUI経由で記録済み`） | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.267.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `report_type` が `'daily'` / `'weekly'` 以外の場合（`ValueError` 送出） | `ERR-VAL-006` |

## 2.268 INT-AUT-191 findFeedbackSectionSpan

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | レポートMarkdown内のコメント記入欄セクション本体（見出し行直後〜次 `^##\s+` 見出し直前または末尾）の文字オフセット範囲 `(start, end)` を特定する |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` (`generate_reports.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.268.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-191-IN01` | raw_text | 検査対象のレポートMarkdown全文 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile\|DAT-FIL-006]] |

### 2.268.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-191-OUT01` | span | 文字オフセット `(start, end)`（`raw_text[start:end]` がセクション本体）、見出し不在時は `None` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.268.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（非該当・空文字時は `None` を返却） | — |

## 2.269 INT-AUT-192 extractFeedbackSection

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コメント記入欄セクションからコードフェンス・HTMLコメント（閉じタグ欠落行含む）・Markdown引用ガイド行を除外した実本文を抽出する |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` (`generate_reports.py`) |

### 2.269.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-192-IN01` | raw_text | 検査対象のレポートMarkdown全文 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile\|DAT-FIL-006]] |

### 2.269.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-192-OUT01` | feedback_body | コメント・引用ガイド行除外済みのコメント記入欄実本文（見出し不在時は空文字） | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.269.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（見出し不在・空文字時は `""` を返却） | — |

## 2.270 INT-AUT-193 reportHasReply

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | レポートのコメント記入欄にGUI返答または手動返答が既に記録されているかを単一正本基準で判定する |
| 提供元 | `MOD-AUT-001` (`scripts/generate_reports.py`) |
| 利用元 | `MOD-AUT-001` (`autonomous_daemon.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.270.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-193-IN01` | raw_text / report_type | レポートMarkdown全文およびレポート種別（`'daily'` / `'weekly'`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile\|DAT-FIL-006]] |

### 2.270.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-193-OUT01` | has_reply | 返答あり時は `True`、未返答（引用ガイド・HTMLコメント・未記入マーカー行・空ラベル行のみ）時は `False` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.270.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `report_type` が `'daily'` / `'weekly'` 以外の場合（`ValueError` 送出） | `ERR-VAL-006` |

## 2.271 INT-AUT-194 recalculateStackHeadAndIndices

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `local_stack[]` の層順指標・ステータス・`stack_head_branch` を循環インポートなしで再計算する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`autonomous_daemon.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.271.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-194-IN01` | state辞書 | `local_stack` および `stack_head_branch` を含む状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011]] |

### 2.271.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-194-OUT01` | 先端ブランチ名 | 更新後の `stack_head_branch` 文字列 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011-F11]] |

### 2.271.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非リストまたは非辞書要素混入時（安全無視・例外非送出） | `ERR-VAL-001` |

## 2.272 INT-AUT-195 getPendingHumanChecks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `human_check_items` と `local_stack[].human_checks` を統合・重複排除・承認/解消除外して未解消HC一覧を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`generate_reports.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.272.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-195-IN01` | state辞書 | 状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011]] |

### 2.272.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-195-OUT01` | 未解消HC一覧 | 統合・重複排除済み未解消 `HUMAN-CHECK` 辞書配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview\|DAT-TYP-012-F09]] |

### 2.272.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正型・非辞書要素混入時（安全無視・例外非送出） | `ERR-VAL-001` |

## 2.273 INT-AUT-196 getLivePendingDecisions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `daemon_state.json` の3ソース（未解消HC・未承認 `ASM-NNN`・未承認PBI）のみからユニークID基準のライブ未決一覧を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`generate_reports.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.273.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-196-IN01` | state辞書 | 状態辞書（日報Markdownは非参照） | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011]] |

### 2.273.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-196-OUT01` | ライブ未決一覧 | ユニークID基準の未決辞書配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview\|DAT-TYP-012-F03]] |

### 2.273.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正型・欠損キー時（安全無視・例外非送出） | `ERR-VAL-001` |

## 2.274 INT-AUT-197 resolveHumanChecksInState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | トップレベル `human_check_items` と `local_stack[].human_checks` を単一ロジックで整合解消し `resolved_hc_ids` / `approved_ids` を同期する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`autonomous_daemon.py`), `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.274.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-197-IN01` | 解消指定パラメータ | `state`, `target_ids`, `issue_number`, `resolution_note`, `now_jst`, `raise_on_conflict` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011]] |

### 2.274.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-197-OUT01` | 解消結果辞書 | `resolved_count`, `resolved_ids`, `skipped_conflict_issues`, `entry`, `new_entry_status` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011]] |

### 2.274.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `raise_on_conflict=True` かつ対象エントリが `conflict` 状態の場合（`ValueError` 送出） | `ERR-VAL-006` |

## 2.275 INT-AUT-198 reconcileEscalatedIssues

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `pending_escalations` 最優先評価・フェイルクローズ原則で `escalated_issues` の保留解除を一元実行する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_dev_loop.py`) |
| 利用元 | `MOD-AUT-001` (`autonomous_dev_loop.py`, `autonomous_daemon.py`) |

### 2.275.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-198-IN01` | state辞書 | `escalated_issues`・`pending_escalations`・`pending_pbi_approvals`・隔離履歴を含む状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011]] |

### 2.275.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-198-OUT01` | 解除済みIssue一覧 | 安全に保留解除された整数Issue番号配列 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig\|DAT-TYP-011-F02]] |

### 2.275.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非整数Issue番号・未知 `reason_type` 混入時（フェイルクローズで保留維持） | `ERR-VAL-001` |

## 2.276 INT-AUT-199 validateAutonomousConfigSchema

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `autonomous_config.json` の責務分離型SSOTスキーマ（廃止重複6キー＋`stage_agents` 拒否、`repositories[]` 非空、`repo_id` 重複禁止、全エントリ必須・一意な `state_file_path`、`poll_interval_seconds`, `gui_server.host`, `gui_server.port`）を検証する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.276.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-199-IN01` | cfg辞書 / require_repositories / repo_root | 設定JSONパース結果辞書、必須フラグ、任意リポジトリルート（指定時は実体パス解決・シンボリックリンク衝突検知を併用） | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005]] |

### 2.276.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-199-OUT01` | 検証済みcfg辞書 | スキーマ検証通過後の設定辞書 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005]] |

### 2.276.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 廃止重複キー混入・空/非配列 `repositories[]`・`repo_id` 重複・`state_file_path` 欠落/型不正/空/空白/`制御文字(NUL)`/絶対パス/ルート外脱出/共有衝突・不正 `host`/`port`/`poll_interval_seconds` | `ERR-VAL-006` |

## 2.277 INT-AUT-200 loadValidatedAutonomousConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 設定JSONを読込（不在時は既定生成関数を使用）し、`repo_root` を渡した `INT-AUT-199` 検証（シンボリックリンク実体衝突検知含む）を通過した正本辞書を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.277.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-200-IN01` | repo_root / default_factory | リポジトリルートパスおよび不在時既定辞書生成関数 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005]] |

### 2.277.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-200-OUT01` | 検証済みcfg辞書 | 検証通過済みの設定辞書 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005]] |

### 2.277.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 破損JSON・スキーマ違反 | `ERR-VAL-006` |

## 2.278 INT-AUT-201 resolveActiveRepositoryConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `repo_id` 明示一致（`.strip().casefold()` 大小文字非依存） → 先頭 `enabled == true` → 先頭要素の単一規則で対象リポジトリ設定辞書を解決する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.278.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-201-IN01` | cfg / repo_id | 設定辞書および任意の `repo_id` | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.278.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-201-OUT01` | repo_entry辞書 | 解決されたリポジトリ設定辞書 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.278.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `repositories[]` が空または不正型 | `ERR-VAL-006` |

## 2.279 INT-AUT-202 resolveUniqueStateFilePaths

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 全有効（または全）`repositories[]` の `state_file_path` を、フィルタ前の全件一意性・必須性検証（黙認重複排除・黙認補完なし）を経て返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.279.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-202-IN01` | repo_root / cfg / state_json_path | リポジトリルート、設定辞書、任意明示パス | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.279.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-202-OUT01` | パス配列 | 全エントリ固有検証済みの状態JSON絶対パス配列（有効0件時は空配列） | 必須 | [[05_file_format_specification#2.7 DAT-FIL-007 DaemonTelemetryStateFile\|DAT-FIL-007]] |

### 2.279.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| パストラバーサル・絶対パス・`制御文字(NUL)`・非辞書要素・`repo_id` 重複・`state_file_path` 欠落/空/空白/共有衝突 | `ERR-VAL-006` |

## 2.280 INT-AUT-203 resolveGuiServerBindConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | CLI未指定時に `gui_server.{host,port}` 正本値を解決し、厳格検証済み `(host, port)` を返す |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-002` (`autonomous_gui_server.py`, `gui_desktop_launcher.py`), `MOD-AUT-001` (`autonomous_dev_loop.py`) |

### 2.280.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-203-IN01` | cfg / host / port | 設定辞書および任意のCLI上書き値 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F05]] |

### 2.280.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-203-OUT01` | (host, port) | 検証済みバインドホスト文字列およびポート整数タプル | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F05]] |

### 2.280.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `host`（非文字列・空・空白・制御/危険文字・スキーム）または不正 `port`（`1〜65535` 外・`bool`・非整数） | `ERR-VAL-006` |

## 2.281 INT-AUT-204 resolveGuiAllowedOrigins

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `gui_server.allowed_origins` 明示指定時は尊重し、未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-002` (`autonomous_gui_server.py`) |

### 2.281.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-204-IN01` | cfg / host / port | 設定辞書および実効ホスト/ポート | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F05]] |

### 2.281.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-204-OUT01` | allowed_origins配列 | 許可オリジン文字列配列 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F05]] |

### 2.281.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `allowed_origins` が非配列または不正 `host`/`port` | `ERR-VAL-006` |

## 2.282 INT-AUT-205 validateEnvType

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 環境区分文字列（`env_policy`/`env_type`/`env_override`）を正規3値 `VALID_ENV_TYPES`（`local`/`local-vm`/`cloud`）に対して厳格検証する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001` / `MOD-AUT-002`（全スクリプト） |

### 2.282.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-205-IN01` | raw_env / field_name | 検証対象環境区分値およびエラーメッセージ用項目名 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.282.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-205-OUT01` | 正規環境区分 | `strip()` 後に `VALID_ENV_TYPES` 厳密一致した文字列 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.282.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `None`・非文字列・空文字・空白のみ・大文字混入・語彙外（`"local-http"`, `"docker-container"` 等） | `ERR-VAL-006` |

## 2.283 INT-AUT-206 buildProviderCliSpec

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 生プロバイダ定義からプロンプト本文を除外した軽量CLI仕様辞書を導出する（`WORKFLOW_STAGE_TO_WORKER_STAGE` 正本・逆引き生成も保持） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001` (`raw_telemetry_collector.py`) |

### 2.283.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-206-IN01` | provider_cfg | `daemon.agent_providers.<name>` 生定義辞書 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F01]] |

### 2.283.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-206-OUT01` | cli_spec辞書 | `execution_mode`, `model_flag_template`, `thinking_level_flag_template`, `default_model`, `uses_positional_local_model` | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F01]] |

### 2.283.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（非辞書時は安全な既定空仕様辞書を返却） | なし |

## 2.284 INT-AUT-207 extractWorkerCliModelAndThinking

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `autonomous_config.json` のプロバイダ定義（または軽量CLI仕様）を正本として実コマンド文字列からモデル名・思考レベルを抽出する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001` (`raw_telemetry_collector.py` `CHK-03`) |

### 2.284.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-207-IN01` | command_raw / provider_cfg | 実実行コマンド文字列およびプロバイダ定義（生辞書または軽量仕様） | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F01]] |

### 2.284.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-207-OUT01` | 抽出結果辞書 | `model_name`, `thinking_level`, `model_extractable`, `thinking_extractable` | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig\|DAT-TYP-016]] |

### 2.284.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（`provider_cfg=None`/非辞書時は抽出不可フラグ `False` で安全返却） | なし |

## 2.285 INT-AUT-208 resolveExpectedStageAgent

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `CHK-03` 向けに `resolve_stage_agent_config()` と同一優先規則で工程別期待プロバイダ・モデル・思考レベルを解決する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001` (`raw_telemetry_collector.py` `CHK-03`) |

### 2.285.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-208-IN01` | repo_cfg / provider_catalog / startup_opts / stage_key | リポジトリ設定、プロバイダ仕様辞書、起動オプション、および対象工程キー | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.285.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-208-OUT01` | 期待設定辞書 | `agent_provider`, `model_name`, `thinking_level`, `source`（`stage_override` / `startup_or_repository_default`） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig\|DAT-TYP-016]] |

### 2.285.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（標準9工程外や未定義時はリポジトリ/起動オプション既定値へ安全解決） | なし |

## 2.286 INT-AUT-209 collectHandoffGitEvidence

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 実 Git コミット・差分ファイル一覧・対象ドキュメントの実変更行範囲を抽出する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`execute_master_daemon_cycle`) |

### 2.286.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-209-IN01` | repo_root / base_ref | 対象リポジトリルートおよび比較基準 Git 参照（任意） | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile\|DAT-FIL-012]] |

### 2.286.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-209-OUT01` | git_evidence | `commit_hash`, `base_ref`, `changed_files`, `line_ranges` 辞書 | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile\|DAT-FIL-012]] |

### 2.286.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `.git` 不在または `git rev-parse` 失敗時 | `ERR-VAL-008` |

## 2.287 INT-AUT-210 parseDodMetricsFromResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | DoD コマンド実行結果からビルド/テスト/RTM の実測終了コード・件数・断絶数を構造化抽出する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`execute_master_daemon_cycle`) |

### 2.287.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-210-IN01` | dod_ok / dod_msg / command_results | DoD 実行合否・出力本文・コマンド別実行結果辞書配列 | 必須 | [[06_data_structure_specification#2.24 DAT-TYP-024 HandoffValidationResult\|DAT-TYP-024]] |

### 2.287.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-210-OUT01` | dod_metrics | ビルド/テスト/RTM 終了コード、エラー数、総数/合格/不合格、断絶数を含む辞書 | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile\|DAT-FIL-012]] |

### 2.287.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 解析不能時はダミー値を返さず `None` を設定（後段 `FN-AUT-163` が検証） | `ERR-VAL-008` |

## 2.288 INT-AUT-211 extractPbiHandoffMetadata

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PBI ファイル Frontmatter・本文から種別・状態・パス・関連 ID 群を実測抽出する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`execute_master_daemon_cycle`) |

### 2.288.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-211-IN01` | pbi_path / repo_root | 対象 PBI パスとリポジトリルート | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile\|DAT-FIL-012]] |

### 2.288.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-211-OUT01` | pbi_metadata | `pbi_type`, `status`, `pbi_rel_path`, `pbi_dir`, `pbi_file`, 関連 `REQ`/`MOD`/`TEST` ID 群辞書 | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile\|DAT-FIL-012]] |

### 2.288.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 対象 PBI ファイル不在時 | `ERR-NOT-002` |

## 2.289 INT-DOC-021 loadRuleTableStrict

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 正本規約図書（`03_documentation_standard.md` 禁止語リスト・`04_id_numbering_rules.md` 分類コード台帳）から表第1列のバッククォート語集合を動的読込し、取得不能時は Fail-Closed で拒否する |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001`, `MOD-AUT-001` |

### 2.289.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-021-IN01` | path / heading_keyword | 正本規約図書ファイルパスおよび対象章見出しキーワード | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.289.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-021-OUT01` | rule_values | 抽出された規約語集合（`Set[str]`） | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.289.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 規約図書不在または対象章の表が空・取得不能時（`[RULE-MISSING]`） | `ERR-VAL-005` |

## 2.290 INT-DOC-022 scanQ09Violations

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | テキストに対するQ-09統一禁止パターン（ホスト絶対パス・PEM秘密鍵開始マーカ・ハングル文字・認証トークン）を行単位走査して違反一覧を返す |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001`, `MOD-AUT-001`, `MOD-AUT-002`, `.githooks/pre-commit` |

### 2.290.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-022-IN01` | text / check_tokens | 検査対象テキストおよびトークン検査有無フラグ | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.290.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-022-OUT01` | violations | 行番号・種別コード（`Q-09-PATH`/`Q-09-KEY`/`Q-09-CHAR`/`Q-09-TOKEN`）・説明のタプル配列 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.290.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 想定外走査エラー時 | `ERR-SYS-999` |

## 2.291 INT-DOC-023 parsePbiFrontmatter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Markdown文書先頭のYAML Frontmatterを厳密抽出し、本文への誤一致を排除したキー辞書・本文開始位置・生Frontmatter本文を返す |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001`, `MOD-AUT-001` |

### 2.291.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-023-IN01` | content | 解析対象のMarkdown文字列 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.291.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-023-OUT01` | parsed_fm | `(data_dict, body_start_idx, raw_fm_body)` タプル | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.291.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Frontmatter不在時は空辞書・`0`・空文字を返す（例外非送出） | `ERR-SYS-999` |

## 2.292 INT-DOC-024 evaluatePbiAcCompletion

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PBIのFrontmatter `status` 厳密値および全ACチェックボックス状態（`[x]`/`[X]` 達成1件以上かつ `[ ]` 未達成0件）を単一基準で判定する |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-AUT-001` (`verify_stage_b_completion`, Stage Bレジューム判定) |

### 2.292.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-024-IN01` | content / expected_statuses | PBI全文および許容 `status` 集合 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.292.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-024-OUT01` | completion_result | `(is_complete, detail_dict)` タプル | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.292.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 想定外解析エラー時 | `ERR-SYS-999` |

## 2.293 INT-DOC-025 validatePbiContent

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | PBIのFrontmatter値ドメイン・配置ディレクトリ/`status`整合・関連Issue引用ブロック・必須見出し・全ACの `Given→When→Then` 順序・動的禁止曖昧語・統一Q-09衛生を一括検証する |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001` (`verify_pbi_backlog`), `MOD-AUT-001` (`evaluate_stage_a_to_b_gate`) |

### 2.293.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-025-IN01` | content / dir_name / rules_root | PBI全文、配置サブディレクトリ名（任意）、正本規約ルート（任意） | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.293.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-025-OUT01` | validation_summary | `pbi_id`, `pbi_status`, `fm_data`, `violations` を含む辞書 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.293.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 規約図書取得不能時は `[RULE-MISSING]` 違反を記録（Fail-Closed） | `ERR-VAL-005` |

## 2.294 INT-DOC-026 validationRulesSsotMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `.githooks/pre-commit` から呼び出される標準入力差分検査CLI（`--check-added-lines`）を実行し、違反時は終了コード `1` を返す |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `.githooks/pre-commit` |

### 2.294.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-026-IN01` | argv / stdin | `--check-added-lines` フラグおよび `git diff --cached -U0` 出力 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.294.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-026-OUT01` | exit_code | 違反0件時は `0`、Q-09違反検知または不正時は `1` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.294.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| Q-09違反検知時または引数不正時 | `ERR-ENV-005` |

## 2.295 INT-AUT-212 isSessionQuarantinedOrInactive

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | セッション辞書が隔離済み（`quarantined=True` または `runtime_state=="QUARANTINED"`）または非 `RUNNING` 状態か単一基準で判定する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |

### 2.295.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-212-IN01` | session | 検査対象セッション辞書 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.295.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-212-OUT01` | is_protected | 隔離済みまたは `runtime_state != "RUNNING"` 時に `True` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.295.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（非辞書入力時も安全に `False` を返す） | なし |

## 2.296 INT-AUT-213 resolveSessionLivenessPid

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 生存確認専用のPID解決規則（`daemon_in_process` 時は `pid`、他は `worker_pid` 優先・未設定時 `pid`）を単一正本で提供する（プロセス停止保護とは分離） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |

### 2.296.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-213-IN01` | session | 検査対象セッション辞書 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.296.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-213-OUT01` | parsed_pid | 有効な正整数PIDまたは無効時 `None` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.296.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（`None`/`bool`/変換不可/`<=0` は `None`） | なし |

## 2.297 INT-AUT-214 isRunningSessionAlive

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 非隔離かつ `runtime_state == "RUNNING"` かつ解決済みPIDが生存中であるかを単一基準で判定する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |

### 2.297.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-214-IN01` | session / pid_alive_fn | 検査対象セッション辞書と生存確認関数（既定 `is_pid_alive`） | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.297.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-214-OUT01` | is_alive_running | 非隔離 `RUNNING` かつ生存PID時に `True` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.297.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし | なし |

## 2.298 INT-AUT-215 reconcileClosedInProgressIssues

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 信頼可能な最新 Open Issue 番号集合と `in_progress_issues` を突合し、外部クローズ済みかつ自 `repo_id`（`.casefold()` 一致または未設定）の生存中非隔離 `RUNNING` セッションを持たない Issue を自動解放・監査記録・原子的保存する（異 `repo_id` セッション混入時は保護集合に含めず監査保持） |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py`) |
| 利用元 | `MOD-AUT-001` (`execute_master_daemon_cycle`) |

### 2.298.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-215-IN01` | state / open_issue_numbers / open_issues_authoritative | 状態辞書、Open Issue 番号集合、権威取得フラグ | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |
| `INT-AUT-215-IN02` | state_json_path / pid_alive_fn / default_repo_id / cycle_number | 保存先、PID生存確認関数、対象リポジトリID、サイクル番号（任意） | 任意 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.298.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-215-OUT01` | reconcile_result | `released_issues`, `removed_sessions`, `released_count`, `state` を含む辞書 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.298.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（非権威時・解放0件時は無変更の冪等動作） | なし |

## 2.299 INT-AUT-216 validateRepositoriesStateIsolation

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 全 `repositories[]` エントリ（`enabled: false` 含む）に対して、`repo_id` 重複禁止・`state_file_path` 非空必須・パス境界検査（`制御文字(NUL)`/絶対パス/`..`脱出）・一意性強制（表記ゆれ・大小文字差・シンボリックリンク別名含む）を一元実行する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_config_ssot.py`) |
| 利用元 | `MOD-AUT-001` (`validate_autonomous_config_schema`, `resolve_unique_state_file_paths`), `MOD-AUT-002` (`_update_repositories_config`) |

### 2.299.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-216-IN01` | repos_raw / repo_root | 検証対象 `repositories` 生配列および任意リポジトリルート（`Optional[Path]`） | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.299.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-216-OUT01` | 検証済み辞書 | `repo_id` 検証および固有 `state_file_path` 検査を通過した `List[Dict[str, Any]]` | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile\|DAT-FIL-005-F06]] |

### 2.299.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非空リスト違反・非辞書要素・不正/重複 `repo_id`・`state_file_path` 欠落/`None`/非文字列/空/空白/ルート自身指定（`"."`/`"./"`/`".\\"`/`"docs/.."`/`"docs\\.."`、HTTP `400` 文言）/`制御文字(NUL)`/絶対パス/ルート外脱出/共有衝突 | `ERR-VAL-006` |

## 2.300 INT-AUT-217 resolveErrVal006HttpStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `ERR-VAL-006` エラーメッセージから HTTP ステータスコード（パス境界・`制御文字(NUL)` 違反は `403`、その他入力検証違反は `400`）を単一正本で判定する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`handle_gui_http_request`, `_dispatch` SSEハンドラ) |

### 2.300.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-217-IN01` | msg | マスク済み `ERR-VAL-006` エラーメッセージ文字列 | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.300.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-217-OUT01` | http_status | `403` または `400` の整数ステータスコード | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

### 2.300.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし | なし |

## 2.301 INT-AUT-218 resolveExplicitTargetRepo

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 省略時はプライマリ（先頭有効）リポジトリを解決し、明示 `repo_id` 指定時は先頭有効リポジトリへの暗黙フォールバックを禁止して `REPO_ID_RE`・`".."`・`cfg["repositories"]` との `casefold()` 完全一致を厳格検証し、対象リポジトリ辞書と状態JSONパスを返す |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`GET /api/v1/environments`, `INT-AUT-220`, `INT-AUT-221`) |

### 2.301.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-218-IN01` | cfg | 検証済みGUI統合設定辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |
| `INT-AUT-218-IN02` | repo_id | 明示指定リポジトリID（省略または空文字時はプライマリ解決） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.301.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-218-OUT01` | repo_entry_and_state_path | 一致リポジトリ設定辞書と安全解決済み状態JSONパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.301.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非文字列・不正書式・`".."` 含有・`cfg["repositories"]` 未登録の `repo_id` | `ERR-VAL-006` |

## 2.302 INT-AUT-219 annotateSessionsAndBuildInProgressLocks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 検査済みセッション一覧と状態JSONからPID生存情報（`pid`, `is_pid_alive`, `is_stale`, `cleanable_by_default`, `stale_reason`）、`in_progress_locks[]`（5段階優先順位）、および集計3指標（`stale_session_count`, `quarantined_stale_count`, `orphan_lock_count`）を単一正本で構築する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`GET /api/v1/environments`, `build_dashboard_snapshot`) |

### 2.302.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-219-IN01` | inspected_sessions | 4層検査済みセッション一覧 | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |
| `INT-AUT-219-IN02` | repo_state | 正規化済みリポジトリ状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `INT-AUT-219-IN03` | target_repo_id | 対象リポジトリID | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.302.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-219-OUT01` | locks_and_stale_summary | `in_progress_locks[]`、`stale_session_count`、`quarantined_stale_count`、`orphan_lock_count`、`in_progress_count`、`issue_stale_map` | 必須 | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] |

### 2.302.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし | なし |

## 2.303 INT-AUT-220 cleanupStaleSessionsFromGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `POST /api/v1/state/cleanup-stale` の入力検証・排他制御・死亡/無効PIDセッション回収・孤立ロック解放・監査追記・原子的保存・SSE通知を実行する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`handle_gui_http_request`) |

### 2.303.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-220-IN01` | cleanup_payload | `confirmed: true`（必須）、任意 `repo_id`、`include_quarantined`、`include_orphan_locks` | 必須 | [[03_external_interface_specification#2.23 EXT-AUT-008 state_cleanup_and_lock_release_api|EXT-AUT-008]] |

### 2.303.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-220-OUT01` | cleanup_result | `status`（`CLEANED`/`NO_OP`）、`removed_sessions[]`、`cleaned_count`、`released_issues[]`、`kept_alive_count`、`kept_quarantined_count`、`updated_at_jst` | 必須 | [[03_external_interface_specification#2.23 EXT-AUT-008 state_cleanup_and_lock_release_api|EXT-AUT-008]] |

### 2.303.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `confirmed` 欠落/`false`/非 `bool`・非オブジェクトJSON・不正型オプション・未登録/不正 `repo_id` | `ERR-VAL-006` |
| 排他ロック（`_STATE_ACTION_LOCK`）競合 | `ERR-VAL-007` |

## 2.304 INT-AUT-221 releaseInProgressLockFromGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `POST /api/v1/state/in-progress/{issue_number}/release` の入力検証・生存PID Fail-Closed拒否・排他制御・ロック解除・死亡セッション削除・監査追記・原子的保存・SSE通知を実行する |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py`) |
| 利用元 | `MOD-AUT-002` (`handle_gui_http_request`) |

### 2.304.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-221-IN01` | issue_number_and_payload | `issue_number`（`^[1-9][0-9]*$`）、任意 `repo_id`、`include_quarantined`、`reason`（最大500文字） | 必須 | [[03_external_interface_specification#2.23 EXT-AUT-008 state_cleanup_and_lock_release_api|EXT-AUT-008]] |

### 2.304.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-221-OUT01` | release_result | `status`（`RELEASED`/`NO_OP`）、`issue_number`、`released_lock`、`removed_sessions[]`、`removed_session_count`、`kept_quarantined_count`、`updated_at_jst` | 必須 | [[03_external_interface_specification#2.23 EXT-AUT-008 state_cleanup_and_lock_release_api|EXT-AUT-008]] |

### 2.304.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 不正 `issue_number`・非文字列/500文字超 `reason`・非 `bool` オプション・未登録/不正 `repo_id` | `ERR-VAL-006` |
| 対象Issueが `in_progress_issues` にも対象 `active_sessions` にも不在 | `ERR-NOT-002` |
| 生存中PIDセッション残存（`HC-81-02` 案B）または排他ロック（`_STATE_ACTION_LOCK`）競合 | `ERR-VAL-007` |

## 2.305 INT-AUT-222 getSelectedEnvRepoId

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ヘッダーのリポジトリフィルタ選択値から、環境監視API・操作APIへ渡す対象 `repo_id`（`ALL` または空文字時は `""`）を取得する |
| 提供元 | `MOD-AUT-002` (`gui/app.js` / `PRG-AUT-006`) |
| 利用元 | `MOD-AUT-002` (`loadAndRenderEnvironmentsDrawer`, `INT-AUT-225`) |

### 2.305.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-222-IN01` | なし | `#repo-filter` DOM要素を直接参照する | 任意 | [[07_screen_specification#3.8 SCR-008 フルHD常時監視コックピット（計器盤カンバン）|SCR-008-C01]] |

### 2.305.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-222-OUT01` | repo_id | 選択中リポジトリ識別子文字列（未選択・`ALL` 時は `""`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.305.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（要素不在時は `""` を返却） | なし |

## 2.306 INT-AUT-223 openEnvConfirmDialog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-010-C08` Liquid Glass インライン確認ダイアログを表示し、承認時コールバックおよび隔離残骸包含チェックボックス初期状態を設定する（`window.confirm` 不使用） |
| 提供元 | `MOD-AUT-002` (`gui/app.js` / `PRG-AUT-006`) |
| 利用元 | `MOD-AUT-002` (`loadAndRenderEnvironmentsDrawer`, `INT-AUT-225`) |

### 2.306.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-223-IN01` | message | 確認ダイアログ表示メッセージ文字列 | 必須 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |
| `INT-AUT-223-IN02` | onConfirm | 承認時に呼び出す非同期コールバック（引数: `includeQuarantined`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-223-IN03` | defaultIncludeQuarantined | 隔離残骸包含チェックボックス初期値（既定 `false`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.306.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-223-OUT01` | なし | ダイアログDOMを表示状態へ更新する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

### 2.306.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（必須3DOM要素欠落時は安全に早期return） | なし |

## 2.307 INT-AUT-224 closeEnvConfirmDialog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-010-C08` インライン確認ダイアログを非表示にし、待機中の実行コールバック参照を破棄する |
| 提供元 | `MOD-AUT-002` (`gui/app.js` / `PRG-AUT-006`) |
| 利用元 | `MOD-AUT-002` (`INT-AUT-225`) |

### 2.307.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-224-IN01` | なし | `#env-confirm-dialog` 要素および待機コールバック変数を操作する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

### 2.307.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-224-OUT01` | なし | ダイアログDOMを非表示化し参照を `null` 化する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

### 2.307.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（要素不在時は参照破棄のみ実行） | なし |

## 2.308 INT-AUT-225 ensureEnvCleanupHandlersBound

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-010` の一括クリーンアップボタンおよび確認ダイアログ（キャンセル・確認実行）のクリックイベントを多重登録抑止付きで1度だけ初期化する |
| 提供元 | `MOD-AUT-002` (`gui/app.js` / `PRG-AUT-006`) |
| 利用元 | `MOD-AUT-002` (`loadAndRenderEnvironmentsDrawer`) |

### 2.308.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-225-IN01` | なし | `#btn-cleanup-stale`・`#btn-env-confirm-cancel`・`#btn-env-confirm-ok` へイベント登録する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

### 2.308.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-225-OUT01` | なし | `dataset.bound = "1"` を設定してイベント登録完了とする | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

### 2.308.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ヘルパー自体は例外非送出。ただし `#btn-env-confirm-ok` クリックハンドラ内で非同期実行例外を `try/catch` 捕捉し、`#env-action-feedback` へエラー内容を表示する | `ERR-SYS-999` |

## 2.309 INT-AUT-226 isRawTelemetryWriteDisabled

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 環境変数 `AUTONOMOUS_DISABLE_RAW_TELEMETRY` の真偽を判定し、明示的な生ログ書込抑止フラグの状態を単一箇所で返す |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py` / `PRG-AUT-009`) |
| 利用元 | `MOD-AUT-002` (`INT-AUT-227`) |

### 2.309.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-226-IN01` | 環境変数辞書 | 省略時は `os.environ` を参照し、単体テスト時は任意マッピングを注入可能 | 任意 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.309.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-226-OUT01` | 抑止真偽値 | 前後空白除去・小文字化値が `"1"`, `"true"`, `"yes"`, `"on"` のいずれかなら `True`、それ以外は `False` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

### 2.309.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし | なし |

## 2.310 INT-AUT-227 _shouldSuppressRawTelemetryWrite

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 境界検証済み `target_path` に対して、環境変数抑止または `unittest` 実行時のハーネス実リポジトリ既定生ログ誤書込遮断の要否と理由コードを判定する |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py` / `PRG-AUT-009`) |
| 利用元 | `MOD-AUT-002` (`INT-AUT-125`, `INT-AUT-127`) |

### 2.310.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-227-IN01` | 解決済み出力先パス | `resolve_configured_repo_path()` 等で解決済みの生ログ対象 `Path` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.310.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-227-OUT01` | 抑止理由コード | 環境変数真値時は `"disabled_by_env"`、`"unittest" in sys.modules` かつハーネス既定生ログ2ファイル一致時は `"blocked_unittest_real_repo_write"`、通常書込許可時は `None` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.310.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（パス解決失敗時は安全に通常判定へフォールバック） | なし |

## 2.311 INT-AUT-228 resetRawTelemetryLogs

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | リポジトリ境界検証と `_RAW_FILE_LOCK` 排他ロック下でローカル生ログ（コマンド監査台帳・コンソール生出力）を安全に削除し、相対POSIXパスのみを返す |
| 提供元 | `MOD-AUT-002` (`scripts/raw_telemetry_collector.py` / `PRG-AUT-009`) |
| 利用元 | `MOD-AUT-001` (`PRG-AUT-001` CLI), `MOD-AUT-002` (`INT-AUT-229`) |

### 2.311.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-228-IN01` | 対象リポジトリと種別 | `repo_root`（`Path`）および `target`（`"all"` / `"commands"` / `"console"`, 既定 `"all"`） | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.311.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-228-OUT01` | 初期化結果辞書 | `target`, `deleted_files[]`, `missing_files[]`, `reset_at_jst`（相対POSIXパスのみ） | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.311.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `target` が許可値外、または境界外パス指定時 | `ERR-VAL-006` |
| 削除対象ファイルのOSエラー時（呼び出し元で捕捉） | `ERR-SYS-999` |

## 2.312 INT-AUT-229 resetRawTelemetryFromGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `POST /api/v1/raw-telemetry/reset` のリクエスト本文を厳格検証（`dict`、`confirmed is True`、`target` 許可値）し、`INT-AUT-228` を呼び出して結果を返す |
| 提供元 | `MOD-AUT-002` (`scripts/autonomous_gui_server.py` / `PRG-AUT-004`) |
| 利用元 | `MOD-AUT-002` (`handle_gui_http_request`) |

### 2.312.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-229-IN01` | 初期化API要求本文 | `repo_root`, `body_obj`（`confirmed: true` 厳格必須, 任意 `target`）, `now_jst` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.312.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-229-OUT01` | 初期化API結果辞書 | `status: "RESET"` および `INT-AUT-228` 返却の `target`, `deleted_files`, `missing_files`, `reset_at_jst` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

### 2.312.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非 `dict`、`confirmed is not True`（文字列 `"false"` 等含む）、不正 `target` 指定時 | `ERR-VAL-006` |
| 想定外OS例外発生時 | `ERR-SYS-999` |

## 2.313 INT-AUT-230 openRawResetConfirmDialog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-013` のインライン生ログ初期化確認バー（`window.confirm` 不使用）を表示し、対象選択（`all`/`commands`/`console`）と実行/キャンセル待機状態へ切り替える |
| 提供元 | `MOD-AUT-002` (`gui/app.js` / `PRG-AUT-006`) |
| 利用元 | `MOD-AUT-002` (`SCR-013` イベント登録) |

### 2.313.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-230-IN01` | 初期対象種別 | 省略時は `"all"`（選択バー `#raw-reset-target` を初期化） | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C01]] |

### 2.313.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-230-OUT01` | なし | `#raw-reset-confirm-bar` の `hidden` 属性を解除して表示状態へ遷移する | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C01]] |

### 2.313.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（要素不在時は無操作） | なし |

## 2.314 INT-AUT-231 submitRawTelemetryReset

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `POST /api/v1/raw-telemetry/reset` を `confirmed: true` と選択対象付きで呼び出し、完了後に確認バーを閉じて `SCR-013` を即時再取得・再描画する |
| 提供元 | `MOD-AUT-002` (`gui/app.js` / `PRG-AUT-006`) |
| 利用元 | `MOD-AUT-002` (`SCR-013` 確認実行ボタン) |

### 2.314.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-231-IN01` | なし | `#raw-reset-target` の選択値を読み取り送信する | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C01]] |

### 2.314.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-231-OUT01` | API応答JSON | `#raw-fetch-feedback` へ完了/エラーメッセージを表示し、`loadAndRenderRawTelemetry()` を再実行する | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C01]] |

### 2.314.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| API通信失敗・HTTP 4xx/5xx時は `try/catch` で捕捉し `#raw-fetch-feedback` へ表示する | `ERR-SYS-999` |

## 2.315 INT-DOC-027 loadScreenSpecSchema

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 画面仕様書雛形（`tpl_07_screen_specification.md`）から必須見出し構造・属性表キー・寸法行・表ヘッダ列定義を動的抽出する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.315.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-027-IN01` | template_path | 画面仕様書雛形ファイルのパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.315.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-027-OUT01` | スキーマ辞書 | 必須見出し・必須属性キー・寸法行・表ヘッダ列定義を含む辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.315.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 雛形不在・UTF-8不正・必須構造欠落時 | `ERR-NOT-001` |

## 2.316 INT-DOC-028 validateWireframeSvg

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ワイヤーフレームSVGリンクのパス安全性・サイズ上限・DTD/危険要素/CSS/URI安全性・Q-09・`data-component-id` 集合を検証する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.316.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-028-IN01` | screen_id | 親セクションの画面ID（`SCR-NNN`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-028-IN02` | svg_link | Markdown画像リンクの相対パス文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-028-IN03` | spec_dir | 画面仕様書ファイルの親ディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-028-IN04` | forbidden_svg_tags | `03_documentation_standard.md` 第3.7節表から動的読込した静的SVG禁止要素名集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.316.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-028-OUT01` | 検証結果タプル | エラーリストとSVG内抽出済み `data-component-id` 集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.316.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| パス違反・サイズ異常・危険要素・DTD・Q-09違反・UTF-8不正時 | `ERR-VAL-001` |

## 2.317 INT-DOC-029 parseStateDiagramEdges

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Mermaid `stateDiagram-v2` コードブロックから `(遷移元ノード, 遷移先ノード, TRN-NNN)` タプル一覧を抽出する（開始 `[*]` 矢印除外、終了 `[*]` を `END` へ正規化） |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.317.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-029-IN01` | mermaid_lines | Mermaidフェンス内の行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.317.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-029-OUT01` | エッジタプル集合 | `(遷移元ノード, 遷移先ノード, 遷移ID)` の集合と不正行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.317.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| エッジ構文不正または `TRN-NNN` ラベル欠落時 | `ERR-VAL-001` |

## 2.318 INT-DOC-030 checkScreenSpecification

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 画面仕様書（`DOC-DD-007`）に対しテンプレート網羅・SVG検証・部品ID双方向一致・`2.2` アトミック遷移定義・`2.1`/`3.x.4` 方向付きタプル双方向一致を検査する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.318.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-030-IN01` | path | 画面仕様書ファイルのパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-030-IN02` | rel | `docs/` 基準の相対POSIXパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-030-IN03` | lines | 画面仕様書の全行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-030-IN04` | start | Frontmatter直後の本文開始インデックス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-030-IN05` | schema | `loadScreenSpecSchema` の返却スキーマ辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-030-IN06` | forbidden_svg_tags | `03_documentation_standard.md` 第3.7節表から動的読込した静的SVG禁止要素名集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.318.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-030-OUT01` | エラー一覧・遷移情報 | 違反メッセージリストおよび解析済み画面・遷移データ辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.318.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 画面0件・必須項目欠落・表列不一致・SVG/遷移不一致時 | `ERR-VAL-001` |

## 2.319 INT-DOC-031 checkGuiScreenCrossRef

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 実GUI実装（`gui/index.html` の `data-screen-id` およびコメント除去後 `gui/app.js` の `openDrawer` 呼び出し先）と画面仕様書 `DOC-DD-007` の乖離を検出する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.319.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-031-IN01` | repo_root | リポジトリルート（`gui/` 親ディレクトリ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-031-IN02` | screen_info | `checkScreenSpecification` が返却した画面ID集合・遷移先集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.319.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-031-OUT01` | エラー一覧 | GUI実装と仕様書の乖離違反メッセージリスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.319.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `gui/` 内ファイルのUTF-8不正・読込不能または未定義画面/遷移欠落時 | `ERR-VAL-001` |

## 2.320 INT-DOC-032 extractMermaidBlocks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 指定行範囲から同一フェンス記号対で閉じられた Mermaid コードブロック一覧および未閉じ/異種フェンス終了異常フラグを抽出する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.320.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-032-IN01` | lines | 対象図書の全行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-032-IN02` | start | 走査開始行インデックス（含む） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-032-IN03` | end | 走査終了行インデックス（含まない） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.320.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-032-OUT01` | 抽出結果タプル | ブロック行リスト一覧および未閉じ/異種フェンス終了異常フラグ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.320.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未閉じフェンスまたは開始/終了フェンス記号不一致時 | `ERR-VAL-001` |

## 2.321 INT-DOC-033 stripJsComments

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | JavaScriptソース文字列から文字列リテラルおよび正規表現リテラルを保護しつつ単一行コメントとブロックコメントを空白置換する |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.321.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-033-IN01` | js_text | JavaScriptソース本文文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-033-IN02` | keep_only_screen_literals | 遷移先抽出向けに画面ID以外の文字列リテラルを空リテラル化するかどうかのフラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.321.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-033-OUT01` | コメント除去済み文字列 | コメント箇所のみ空白置換したJavaScriptソース文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.321.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（不正リテラル境界は改行リセットで安全収束する） | なし |

## 2.322 INT-DOC-034 checkHeadingBlankLines

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Frontmatterおよびフェンスドコードブロック外のATX見出し行（`#`〜`######`）直後の空行数が厳密に1行であることを検査する（EOF除外） |
| 提供元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`) |
| 利用元 | `MOD-DOC-001` |

### 2.322.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-034-IN01` | lines | 対象Markdownファイルの行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-034-IN02` | start | Frontmatter終了直後の本文開始行インデックス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-034-IN03` | flags | フェンスドコードブロック内を示すboolリスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-034-IN04` | rel | エラーメッセージ出力用の相対パス文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.322.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-034-OUT01` | 違反エラー一覧 | `[HDG-BLANKLINE]` 違反メッセージ文字列のリスト（違反0件時は空リスト） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.322.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 見出し直後の空行数が0行または2行以上（EOF除外） | `ERR-VAL-001` |

## 2.323 INT-DOC-035 resolvePbiPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `docs/backlog/{done,in_progress,todo}` から厳密ID正規表現（`^PBI-\d{3,4}(?:_.*)?\.md$`）で対象PBIを一意に解決する |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001`, `MOD-AUT-001`, `tests/` |

### 2.323.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-035-IN01` | repo_root | リポジトリルートディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-035-IN02` | pbi_id | 解決対象のPBI識別子（`^PBI-\d{3,4}$`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.323.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-035-OUT01` | 解決済みPBIパス | 一意に特定された実在PBIファイルの `Path` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.323.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `pbi_id` 形式不正（`^PBI-\d{3,4}$` 不一致） | `ERR-VAL-006` |
| 0件不在または2件以上重複（`[PBI-NOT-FOUND]` / `[PBI-DUP]`） | `ERR-VAL-005` |

## 2.324 INT-DOC-036 findHardcodedLivePbiPaths

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `tests/*.py` を AST 静的走査し、実リポジトリ `REPO_ROOT` に対する `docs/backlog/(todo|in_progress|done)/PBI-\d+` 固定パス参照を検出する |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001` (`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`) |

### 2.324.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-036-IN01` | repo_root | 走査対象リポジトリルートディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.324.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-036-OUT01` | 違反一覧 | `[TEST-HARDCODED-PBI-PATH]` 違反メッセージのリスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.324.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `tests/*.py` の構文解析失敗 | `ERR-VAL-001` |

## 2.325 INT-DOC-037 evaluateStageTerminalState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | コミット列・作業ツリー汚れ行・`target_ref` 内 PBI 情報から `[B6-RTM]` 終端・工程逆転・`Stage-B-Review-SHA` 鮮度（`latest_pre_b6_idx <= idx(review_sha) < final_b6_idx`）・`done/` 完了状態を純粋判定する |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001`, `MOD-AUT-001` |

### 2.325.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-037-IN01` | commits | 最古→最新順のコミット情報辞書リスト（`sha`, `subject`, `changed_paths`, `review_sha`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-037-IN02` | require_terminal | 最終確定・公開前の厳格検証モードフラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-037-IN03` | target_pbi_files | `target_ref` コミットツリー内の対象PBIファイル辞書一覧（`path`, `dir_name`, `content`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-037-IN04` | active_pbi_id | 完了整合を検査する対象 `PBI-xxx` 識別子 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-037-IN05` | worktree_dirty_lines | 除外レポートディレクトリ適用後の未コミット変更行リスト | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.325.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-037-OUT01` | 終端判定辞書 | `decision`（`PASS`/`FAIL`）・`violations`・`head_sha`・`reviewed_sha`・`has_b6_or_done` を含む辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.325.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 違反検出時は例外送出せず `decision="FAIL"` と `violations` にコード付き詳細を返却する | `ERR-VAL-005` |

## 2.326 INT-DOC-038 verifyBranchTerminalState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Git 履歴（`base_ref..target_ref`）および `<target_ref>` コミットツリー内の PBI ファイルを取得し、`evaluateStageTerminalState` を実行するアダプタ |
| 提供元 | `MOD-DOC-001` (`scripts/validation_rules_ssot.py`) |
| 利用元 | `MOD-DOC-001`, `MOD-AUT-001` |

### 2.326.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-038-IN01` | repo_root | Gitリポジトリルートディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN02` | base_ref | 比較基底参照（省略時 `main`→`origin/main`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN03` | target_ref | 検証対象参照（既定 `HEAD`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN04` | require_terminal | 最終確定・公開前の厳格検証フラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN05` | require_clean | 作業ツリークリーン検査フラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN06` | pbi_id | 完了整合を検査する対象 `PBI-xxx` 識別子 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN07` | excluded_report_dirs | クリーン判定から除外するレポート出力ディレクトリ相対パス群 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-DOC-038-IN08` | git_runner | テスト差し替え用の Git コマンド実行関数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.326.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-DOC-038-OUT01` | 終端検証結果辞書 | `decision`・`skipped`・`base_ref`・`target_ref`・`commit_count`・`violations`・`head_sha`・`reviewed_sha` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.326.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 比較基底（`main`/`origin/main`）または対象参照が解決不能な場合（`require_terminal=True` または明示 `base_ref` 時） | `ERR-ENV-005` |
| 不正な `pbi_id` または先頭ハイフン付き参照名 | `ERR-VAL-006` |

## 2.327 INT-AUT-232 resolveHarnessStateDir

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 環境変数 `MARP_HARNESS_STATE_DIR` を境界検証付きで解決し、未設定時は `<repo_root>/docs/reports` を返す |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.327.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-232-IN01` | repo_root | リポジトリルートディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-232-IN02` | env | 参照対象の環境変数マップ（省略時はプロセス環境） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.327.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-232-OUT01` | 解決済み状態ルート | 正規化実パス解決済みの状態ディレクトリ `Path` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.327.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 相対パス・`..` 参照・NUL制御文字・空白のみ・非ディレクトリ指定時 | `ERR-VAL-006` |

## 2.328 INT-AUT-233 harnessFileLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Linux `fcntl.flock` を用いて `<state_dir>/harness_state.lock` に対する再入可能クロスプロセス排他ロックを取得・解放する |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.328.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-233-IN01` | state_dir | 排他ロックファイル配置先の状態ディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-233-IN02` | timeout_seconds | ロック待機上限秒数（既定 `30.0` 秒） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.328.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-233-OUT01` | lock_path | 取得済み単一ロックファイルパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.328.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 指定タイムアウト秒数以内に排他ロックを取得できない場合 | `ERR-VAL-007` |

## 2.329 INT-AUT-234 buildMinimalWorkerEnv

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 定義済み最小ホワイトリストの環境変数のみを残し、GitHubトークン・GUIトークン等の機密環境変数をワーカーおよびDoDサブプロセスから遮断する |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001` |

### 2.329.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-234-IN01` | parent_env | 親プロセスの環境変数マップ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-234-IN02` | extra_allow_keys | プロバイダ明示指定の追加許可キー集合 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.329.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-234-OUT01` | filtered_env | 機密変数を除去した最小環境辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.329.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| なし（未許可変数は静かに除外する） | なし |

## 2.330 INT-AUT-235 resolveRoleGithubToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 役割（`daemon` / `publish`）に応じて対応する環境変数のみを厳格検証し、旧3重フォールバックなしでGitHub認証トークンを返す |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.330.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-235-IN01` | role | トークン役割名（`"daemon"` または `"publish"`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-235-IN02` | env | 参照対象の環境変数マップ（省略時はプロセス環境） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.330.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-235-OUT01` | token | 役割一致で解決された非空トークン文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.330.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 未知の役割名指定・対応環境変数未設定・旧変数名単体設定時 | `ERR-ENV-005` |

## 2.331 INT-AUT-236 writeDaemonHeartbeat

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `<state_dir>/daemon.heartbeat.json` へPID・UTCエポック秒・稼働状態・処理中Issue番号を原子的書き込みする |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001` |

### 2.331.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-236-IN01` | state_dir | ハートビート配置先の状態ディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-236-IN02` | state | 稼働状態文字列（`IDLE` / `RUNNING` 等） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-236-IN03` | active_issue | 処理中Issue番号または `None` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.331.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-236-OUT01` | heartbeat_path | 更新済みハートビートJSONファイルパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.331.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ファイル書込・置換失敗時 | `ERR-SYS-999` |

## 2.332 INT-AUT-237 terminateProcessGroup

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 独立セッションで起動した子プロセスのプロセスグループ全体へ `os.killpg` で `SIGTERM` を送信し、猶予経過後に残存があれば `SIGKILL` で確実回収する |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001` |

### 2.332.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-237-IN01` | proc | 終了対象の `subprocess.Popen` オブジェクト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-237-IN02` | grace_seconds | `SIGTERM` 後のグレースフル待機上限秒数（既定 `15.0` 秒） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.332.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-237-OUT01` | exit_code | 回収済み子プロセスの終了コード | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.332.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 既終了プロセスに対する `ProcessLookupError` は安全に吸収する | なし |

## 2.333 INT-AUT-238 appendRotatingLogLine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | クロスプロセス排他ロック保護下でログへ1行追記し、行数またはバイト上限超過時に最大3世代までローテーションする |
| 提供元 | `MOD-AUT-001` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-001`, `MOD-AUT-002` |

### 2.333.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-238-IN01` | state_dir | 排他ロックディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-238-IN02` | log_path | 追記対象ログファイルパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-238-IN03` | line | 追記する1行文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-238-IN04` | max_lines | 最大保持行数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-238-IN05` | max_bytes | 最大保持バイト数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-238-IN06` | max_generations | 最大保持世代数（既定 `3`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.333.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-238-OUT01` | なし | 追記・必要時の世代ローテーション完了 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.333.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| ロック待機タイムアウト超過時 | `ERR-VAL-007` |

## 2.334 INT-AUT-239 requestSystemdDaemonStart

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-002` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUIの起動操作から直接 `Popen` せず、固定引数 `systemctl start marp-daemon`（`shell=False`）で自律開発デーモンを起動する |
| 提供元 | `MOD-AUT-002` (`scripts/harness_runtime_ssot.py` / `PRG-AUT-011`) |
| 利用元 | `MOD-AUT-002` |

### 2.334.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-239-IN01` | service_name | 起動対象サービス名（`"marp-daemon"` 固定許可） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `INT-AUT-239-IN02` | runner | テスト差し替え用の実行関数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.334.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-239-OUT01` | result_tuple | 終了コードと結合メッセージのタプル | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.334.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| `"marp-daemon"` 以外のサービス名指定時 | `ERR-VAL-006` |

## 2.335 INT-AUT-240 buildCliBinaryProviderMap

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | プロバイダ定義辞書の `binary_candidates` から実行バイナリ名→プロバイダ名の単一対応表（SSOT）を導出し、重複ハードコードを排除する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py` / `PRG-AUT-003`) |
| 利用元 | `MOD-AUT-001` |

### 2.335.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-240-IN01` | providers | 組み込み既定定義と設定ファイル定義を結合したプロバイダ辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.335.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-240-OUT01` | binary_provider_map | 実行バイナリ名からプロバイダ識別子への対応辞書（重複時は入力順先勝ち） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.335.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 非辞書入力や非文字列候補値が含まれる場合 | 該当エントリをスキップして空または有効分のみを返す |

## 2.336 INT-AUT-241 writeTempPromptFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-AUT-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `--prompt-file` 対応ワーカーのプロンプト本文をUTF-8一時ファイルへ安全に書き出し、シェル展開リスクを構造的に遮断する |
| 提供元 | `MOD-AUT-001` (`scripts/autonomous_daemon.py` / `PRG-AUT-003`) |
| 利用元 | `MOD-AUT-001` |

### 2.336.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-241-IN01` | prompt_text | 危険文字を含み得るプロンプト本文文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.336.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `INT-AUT-241-OUT01` | prompt_file_path | 生成されたUTF-8一時ファイルのパスオブジェクト（呼出元 `try ... finally` で削除） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

### 2.336.3 例外

| 発生条件 | 送出エラーコード |
| :--- | :--- |
| 一時ファイル作成・書込に失敗した場合 | `ERR-SYS-999` |
