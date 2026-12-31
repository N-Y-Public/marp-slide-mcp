---
id: DOC-DD-003
title: プログラム仕様書
doc_type: detail_design
version: 1.60.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - program-specification
  - algorithm
  - implementation
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」を構成する各プログラムファイルの詳細処理論理、アルゴリズム、制御構造、および例外処理仕様を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- 入出力の形式: [[06_data_structure_specification#2 データ構造|データ構造]]、[[05_file_format_specification#2 ファイル形式|ファイル形式]]
- モジュール構成: [[01_software_structure_design#2 モジュール構成|モジュール構成]]
- 外部I/F仕様: [[03_external_interface_specification#2 外部インターフェース|外部インターフェース]]
- 内部I/F仕様: [[02_internal_interface_specification#2 内部インターフェース|内部インターフェース]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 初版作成（DOC-GOV-003およびDOC-GOV-004準拠） |
| 1.1.0 | 2026-11-04 | PBI-014 | PPTX変換スクリプト（PRG-PPT-001）詳細処理論理およびexportToPptx（FN-SRV-008）の追加 |
| 1.2.0 | 2026-11-07 | PBI-019 | 自律開発オーケストレーター（PRG-AUT-001）および日報・週報テンプレート生成ツール（PRG-AUT-002）の追加 |
| 1.3.0 | 2026-11-08 | PBI-020 | 中見出しスライド解決処理（FN-SRV-009）の追加 |
| 1.4.0 | 2026-11-08 | PBI-021 | 中見出しスライドのHTMLセマンティックタグ直接出力および生Markdown露出根絶論理の追加 |
| 1.5.0 | 2026-11-09 | PBI-022 | 常駐Pythonオーケストレーターデーモン（PRG-AUT-003, FN-AUT-005, FN-AUT-006, FN-AUT-007）の追加 |
| 1.6.0 | 2026-11-10 | PBI-023 | FN-AUT-006およびFN-AUT-007への汎用CLIエージェントプロバイダ解決・フェイルファスト統制・DoD検証自動配線の反映 |
| 1.7.0 | 2026-11-26 | PBI-024 | FN-DOC-001へのAntigravityプラグイン（`plugin.json`, `mcp_config.json`）・`${env:...}` 混入禁止検査・`.mcp.json` 検証の反映 |
| 1.8.0 | 2026-11-27 | PBI-025 | PRG-SKL-001への手動開発モードStage A独立セッション補助レビューおよび人間承認ゲート強制論理の追加 |
| 1.9.0 | 2026-11-29 | PBI-026 | PRG-SKL-001への聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立て構成論理の追加 |
| 1.10.0 | 2026-11-29 | PBI-027 | 24H365D運用監視GUIサーバー（PRG-AUT-004, FN-AUT-008〜FN-AUT-010）および実行環境隔離監視モジュール（PRG-AUT-005, FN-AUT-011〜FN-AUT-012）の追加（Approved） |
| 1.11.0 | 2026-12-01 | PBI-027 | リポジトリ全関数のプログラム仕様全量列挙（PRG-AUT-006および全補助関数FN-SRV/FN-ENG/FN-PPT/FN-DOC/FN-AUT）を追記 |
| 1.12.0 | 2026-12-02 | PBI-028 | デーモンライフサイクル管理モジュール（PRG-AUT-007, FN-AUT-087〜092）、デスクトップランチャー（PRG-AUT-008, FN-AUT-093〜098）、およびSPA制御関数（FN-AUT-099〜102）を追加（Approved） |
| 1.13.0 | 2026-12-03 | PBI-029 | PRG-SKL-001への7区分コミットタイミング・コミットメッセージ規格およびcommit-msgフック検証論理の追加 |
| 1.14.0 | 2026-12-04 | PBI-030 | PRG-AUT-003（FN-AUT-103〜106）・PRG-AUT-004（FN-AUT-107）・PRG-AUT-001・PRG-DOC-001へのPBI衝突防止、空完了遮断、工程チェックポイント保存およびSSEファイル更新検知仕様の反映（Approved） |
| 1.15.0 | 2026-12-05 | PBI-031 | PRG-AUT-003（FN-AUT-108追加・FN-AUT-039/106更新）、PRG-AUT-004（FN-AUT-109/110追加・FN-AUT-008/010更新）、PRG-AUT-005（FN-AUT-011/012更新）、およびPRG-AUT-006（FN-AUT-069/078更新）へhost-hybrid整合・自動隔離連動仕様を反映（Approved） |
| 1.16.0 | 2026-12-05 | PBI-032 | PRG-AUT-003（FN-AUT-023/FN-AUT-024/FN-AUT-028）へプロバイダ別worker_commands正本化・JSON完全同期・トップレベル上書き優先解決分岐を反映（Approved） |
| 1.17.0 | 2026-12-05 | PBI-033 | PRG-AUT-003（FN-AUT-111追加・FN-AUT-007/FN-AUT-038/FN-AUT-040更新）およびPRG-AUT-001（FN-AUT-015更新）へ設定パス安全解決と非Git追跡ランタイム生成物ポリシーを反映（Approved） |
| 1.18.0 | 2026-12-06 | PBI-041 | PRG-AUT-001（FN-AUT-003）へHTMLコメント・引用行・コードブロック・インラインコード・プレースホルダID除外論理を反映し、PRG-AUT-004（FN-AUT-048）へ引用行・コードフェンス除外および確定仮定ID（ASM-\d{3}）基準の要対応判定論理を反映（Approved） |
| 1.19.0 | 2026-12-07 | PBI-042 | PRG-AUT-005（FN-AUT-062）・PRG-AUT-004（FN-AUT-045/008/010/054/109/110更新、FN-AUT-112〜114追加）・PRG-AUT-006（FN-AUT-100更新、FN-AUT-117追加）・PRG-AUT-008（FN-AUT-093/094/096/098更新、FN-AUT-115〜116追加）を反映（Approved） |
| 1.20.0 | 2026-12-07 | PBI-043 | PRG-AUT-003（FN-AUT-006/007/023/039/040/106更新、FN-AUT-118〜120追加）・PRG-AUT-004（FN-AUT-008/010/042/053更新）・PRG-AUT-006（FN-AUT-072/079/080/085/086/100/101更新、FN-AUT-121〜122追加）・PRG-AUT-007（FN-AUT-087〜090更新）を反映（Approved） |
| 1.21.0 | 2026-12-07 | PBI-044 | PRG-SRV-001へパストラバーサル検証関数（FN-SRV-019〜FN-SRV-021）を追加し、FN-SRV-002〜FN-SRV-008・FN-SRV-016・FN-SRV-017の処理論理・異常系を更新（Approved） |
| 1.22.0 | 2026-12-07 | PBI-045 | FN-AUT-111の実体をPRG-AUT-005（scripts/sandbox_monitor.py）へ配置してPRG-AUT-003から再エクスポートし、PRG-AUT-002（FN-AUT-004）・PRG-AUT-003（FN-AUT-036/039）・PRG-AUT-004（FN-AUT-008〜010/048〜050/053/054/107）・PRG-AUT-007（FN-AUT-089〜091）の設定パス安全解決・出力先参照統一・正規化比較を更新（Approved） |
| 1.23.0 | 2026-12-08 | PBI-046 | 生データリアルタイム監視・真実性検証コレクター（`PRG-AUT-009`, `FN-AUT-123`〜`FN-AUT-133`）、`PRG-AUT-004`（`FN-AUT-134`）、および `PRG-AUT-006`（`FN-AUT-135`〜`FN-AUT-140`）のプログラム仕様を追加（Approved） |
| 1.24.0 | 2026-12-09 | PBI-048 | `PRG-AUT-005` へ `FN-AUT-141`（`isPidAlive`）、`PRG-AUT-003` へ `FN-AUT-142`（`recoverStaleActiveSessions`）を追加し、`FN-AUT-007`・`FN-AUT-039`・`FN-AUT-089` の連携仕様を更新（Approved） |
| 1.25.0 | 2026-12-09 | PBI-049 | `PRG-AUT-004` へ `FN-AUT-143`（`fetchClosedIssuesFromGithub`）・`FN-AUT-144`（`fetchClosedPullsFromGithub`）を追加し、`FN-AUT-008`・`FN-AUT-010`・`FN-AUT-042`・`FN-AUT-054`・`PRG-AUT-006`（`FN-AUT-072`）の完了レーンGitHub基準統一および完了表記優先仕様を更新（Approved） |
| 1.26.0 | 2026-12-09 | PBI-050 | `PRG-DOC-001` へ `FN-DOC-020`、`PRG-AUT-001` へ `FN-AUT-145`・`FN-AUT-146`、`PRG-AUT-003` へ `FN-AUT-147` を追加し、`FN-DOC-012`/`018`・`FN-AUT-002`/`004`/`015`/`023`/`037`/`038` の5種文書平易「解説」章対応を更新（Approved） |
| 1.27.0 | 2026-12-10 | PBI-051 | `PRG-AUT-001` へ `FN-AUT-148`（`parseIndependentReviewOutput`）を追加し、`PRG-SKL-001`・`PRG-AUT-002`（`FN-AUT-004`）・`PRG-AUT-003`（`FN-AUT-005`〜`007`, `FN-AUT-022`〜`024`）の独立レビュー4区分判定・`review_ai` 併用・`human_check_items` 日報計上仕様を更新（Approved） |
| 1.28.0 | 2026-12-13 | PBI-052 | `PRG-AUT-001` へ `FN-AUT-149`〜`FN-AUT-151`、`PRG-AUT-003` へ `FN-AUT-152` を追加し、`FN-AUT-006`/`007`/`023`/`024`/`105`/`148` へ Stage B 最終独立レビュー・`done/` 移動後置・審査ロール分離を反映（Approved） |
| 1.29.0 | 2026-12-13 | PBI-052 | `PRG-AUT-004`（`FN-AUT-008`/`047`）および `PRG-AUT-006`（`FN-AUT-069`/`072`）へ Stage B 最終独立レビュー状態表示・保留 `HUMAN-CHECK` 集約を追加し、`FN-AUT-006` の `AUTONOMOUS_REVIEW_FEEDBACK` 環境変数引き渡しを明確化（Approved） |
| 1.30.0 | 2026-12-13 | PBI-053 | `PRG-SKL-001`（`2.5.1.6`）へ Stage B のV字モデル設計図書・テスト仕様書同時編集および `chore: N/A` 境界仕様を追記し、`PRG-AUT-003`（`FN-AUT-028`）の4プロバイダ `stage_b` テンプレート同期仕様を更新（Approved） |
| 1.31.0 | 2026-12-14 | PBI-054 | `PRG-SKL-001`（`2.5.1.7`）へ工程別独立エージェント実行仕様、7種「成果報告・作業依頼書」テンプレート（`tpl_87`〜`tpl_93`）、および `docs/reports/handoff/PBI-xxx/` 非汚染運用論理を追記（Approved） |
| 1.32.0 | 2026-12-14 | PBI-055 | `PRG-AUT-003` へ `FN-AUT-153`〜`FN-AUT-156`, `FN-AUT-158`（9工程 `stage_agents` 検証・解決・プリセット・`llama-server` HTTP直接呼び出し・安全URL検証）を追加し、`PRG-AUT-004`（`FN-AUT-053`）および `PRG-AUT-006`（`FN-AUT-157`, `FN-AUT-159`〜`FN-AUT-161`）へ工程別検証保存・動的プロバイダUI論理を追記（Approved） |
| 1.33.0 | 2026-12-15 | PBI-058 | `PRG-AUT-003` へ `FN-AUT-162`〜`FN-AUT-166` を追加し、`FN-AUT-006`/`022`/`023`/`039`（工程分割リレー・ハンドオフ自動受け渡し・`B5-Test` 自己デバッグエスカレーション・任意人間PBI承認・`legacy_single` 退避）、`PRG-AUT-004`（`FN-AUT-047` 分割工程写像）、`PRG-AUT-005`（`FN-AUT-011` 二層Docker委譲整合）を更新（Approved） |
| 1.34.0 | 2026-12-16 | PBI-056 | `PRG-AUT-004`（`FN-AUT-042` `loadGuiConfig`, `FN-AUT-110` `evaluateSessionsWithAutoQuarantine`）の旧ハードコード既定モデル名 `"Gemini 3.8"` 廃止と現行プロバイダカタログ動的解決・`None`/未知プロバイダ時安全フォールバック仕様を更新（Approved） |
| 1.35.0 | 2026-12-16 | PBI-060 | `PRG-AUT-003` へ `FN-AUT-167`〜`FN-AUT-171`（ローカル完結Stacked Branch制約検証・自動分岐・`done/` コミット確定・スタック台帳昇格・失敗時残置隔離ロールバック）を追加し、`FN-AUT-007`/`022`/`024`/`039` の連携仕様を更新（Approved） |
| 1.36.0 | 2026-12-17 | PBI-061 | `PRG-SKL-001`（`[Squash]` フック追加・オーナー専用ポリシー）、`PRG-AUT-001`（`FN-AUT-015` サブコマンド拡張、`FN-AUT-146` `issue-comment` 全章 `{{...}}` 検証）、および `PRG-AUT-003`（`FN-AUT-147` 6章拡充、`FN-AUT-172`〜`FN-AUT-175` 状態分離解消・オーナー専用Squash公開・自動Restack・Drop再スタック追加、`FN-AUT-039`/`170` 連携更新）を反映（Approved） |
| 1.37.0 | 2026-12-18 | PBI-062 | `PRG-AUT-002` へ `FN-AUT-176`（`buildLocalStackDailyRows`）追加および `FN-AUT-004` の `HUMAN-CHECK` 統合・Q-09サニタイズ更新、`PRG-AUT-001`（`FN-AUT-003` `[RESTACK]`/`[DROP]`/`[RESOLVE]` 拡張・`HC-xx-01` プレースホルダ除外）、`PRG-AUT-003` へ `FN-AUT-177`（`applyPendingStackDirectives`）追加および `FN-AUT-022`/`036`/`039`/`172` 更新、`PRG-AUT-004`（`FN-AUT-048`/`DIRECTIVE_TAG_RE` 互換維持）を反映（Approved） |
| 1.38.0 | 2026-12-19 | PBI-063 | `PRG-AUT-003` へ `FN-AUT-178`（`validateRepositoriesConcurrencyPolicy`）追加および `FN-AUT-007`/`040`/`167`（CLI未指定正本参照・型/境界厳格検証）更新、`PRG-AUT-004`（`FN-AUT-010`/`053` 唯一変更口同期・`daemon`返却・2段階制約）、`PRG-AUT-006`（`FN-AUT-079`/`080`/`086`/`100`/`101` `SCR-011`連動・`SCR-012`重複入力廃止）、`PRG-AUT-007`（`FN-AUT-087`/`090` 合算上限・正本参照）を更新（Approved） |
| 1.39.0 | 2026-12-19 | PBI-064 | `PRG-AUT-003` へ `FN-AUT-179`（非汚染完了コメントプレビュー生成）追加・`FN-AUT-147` 委譲更新、`PRG-AUT-004` へ `FN-AUT-180`〜`182`（スタック集約・Diff照会・操作実行）追加・`FN-AUT-008`/`010` 更新（エラー伝播・先頭ハイフン参照防止・GET Origin・マルチリポジトリ解決明記）、および `PRG-AUT-006` へ `FN-AUT-183`〜`184` 追加・`FN-AUT-071`/`074` 更新（Approved） |
| 1.40.0 | 2026-12-19 | PBI-065 | `PRG-AUT-005` へ `daemon.pid.json` SSOT管理関数群（`FN-AUT-185`〜`188`）追加および `FN-AUT-012` 親デーモンPID保護追記、`PRG-AUT-007`（`FN-AUT-089`〜`091`）のSSOT委譲更新、`PRG-AUT-001`（`FN-AUT-015`）および `PRG-AUT-003`（`FN-AUT-006`/`007`/`040`/`106`/`165`）のCLIロック登録・`ERR-VAL-007` 終了コード `2`・`Popen` 実ワーカーPID分離記録・例外リーク防止更新、ならびに `PRG-AUT-004`（`FN-AUT-010`/`110`）の親デーモン保護および手動隔離 `pid` 厳密検証更新（Approved） |
| 1.41.0 | 2026-12-19 | PBI-066 | `PRG-AUT-007`（`FN-AUT-087`/`088`/`090`）の起動時AI上書きキー廃止・実使用ユニークプロバイダ集合統合プリフライト判定・`--agent-provider`/`--model-name`/`--thinking-level` 非付与、および `PRG-AUT-006`（`FN-AUT-100`）の `SCR-012` ハイブリッドサマリー表示、`PRG-AUT-003`（`FN-AUT-006`/`039`/`165`）の `split` 本番経路 `worker_cmd_template=None` 非上書き・`repo_id` 伝播・`AUTONOMOUS_AGENT_PROVIDER` 整合を更新（Approved） |
| 1.42.0 | 2026-12-20 | PBI-067 | `PRG-AUT-002` へレポートSSOTヘルパー群（`FN-AUT-189`〜`193`）を追加し、`FN-AUT-004`/`018`（`norm_time`・`also_emit_daily_report`・戻り値拡張・`ERR-VAL-006` 検証）、`PRG-AUT-003`（`FN-AUT-005` 単一正規キー統合・`is_relative_to`＋既返答保護）、および `PRG-AUT-004`（`FN-AUT-009`/`048` `slot` 正本化・セクション内限定置換・元ラベル保持・`reportHasReply` 委譲）を更新（Approved） |
| 1.43.0 | 2026-12-20 | PBI-068 | `PRG-AUT-001` へ SSOT 共通ヘルパー群（`FN-AUT-194`〜`198`）を追加し、`FN-AUT-002`（`unapproved_assumptions` 返却）・`FN-AUT-003`（`now_jst`＋即時HC解消）、`PRG-AUT-002`（`FN-AUT-004` 共通ヘルパー統合・`ASM-NNN` 重複排除・未承認PBI計上）、`PRG-AUT-003`（`FN-AUT-022`/`039`/`172`/`177` `pending_escalations` 最優先・全10種非対象隔離 `non_releasable`・コア委譲と `conflict` `ValueError` 維持）、`PRG-AUT-004`（`FN-AUT-008`/`010`/`048`/`182` 徹底SSOT化・純粋導出・`resolved_elsewhere`・6キー契約）、`PRG-AUT-006`（`FN-AUT-076` `lastSyncedState` 保持・6タグ＋`comment_persists_to_markdown`・L215 `typeof === "number"`）を更新（Approved） |
| 1.44.0 | 2026-12-21 | PBI-070 | `PRG-AUT-010`（`scripts/autonomous_config_ssot.py`, `FN-AUT-199`〜`204`）を追加し、全スクリプト・GUIサーバー・ランチャー・`gui/app.js` の単一正本設定解決・重複6キー同期廃止・マルチリポジトリ横断監視/集計を反映（Approved） |
| 1.45.0 | 2026-12-21 | PBI-072 | `PRG-AUT-010` へ `FN-AUT-205`〜`208`（`VALID_ENV_TYPES`・`validate_env_type`・`WORKFLOW_STAGE_TO_WORKER_STAGE` 正本・`build_provider_cli_spec`・`extract_worker_cli_model_and_thinking`・`resolve_expected_stage_agent`）を追加し、`sandbox_monitor.py`・`autonomous_daemon.py`・`autonomous_gui_server.py`・`raw_telemetry_collector.py`・`gui/app.js` の環境区分SSOT統一および `CHK-03` 正本照合仕様を更新（Approved） |
| 1.46.0 | 2026-12-22 | PBI-073 | `PRG-AUT-003`（`FN-AUT-163`/`FN-AUT-164`）の固定ダミー値・偽 `PASS`・`"該当なし"` 全撤廃・`mkdir` 後置 Fail-Fast・`UNFILLED_MARKER_TOKEN`（`【未記入】`）検証・`Stage-B-Review` 不合格隔離仕様を更新し、`FN-AUT-209`〜`211`（Git 実差分/行範囲抽出・DoD 構造化結果取得・PBI メタ抽出）およびスキル/ルール/テンプレート SSOT 統一仕様を追記（Approved） |
| 1.47.0 | 2026-12-22 | PBI-074 | `PRG-DOC-002`（`scripts/validation_rules_ssot.py`, `FN-DOC-021`〜`026`）を追加し、`verify_doc_syntax.py`・`verify_rtm.py`（旧 `valid_mods`/`REQ-F-*`/`PBI-002`〜`049` 経過措置撤廃・`verify_custom_files` 後方追跡追加）・`.githooks/pre-commit`（Fail-Closed委譲）・`autonomous_dev_loop.py`・`autonomous_daemon.py`・`generate_reports.py`・`sandbox_monitor.py`・`autonomous_gui_server.py`・`raw_telemetry_collector.py` の統合仕様を追記（Approved） |
| 1.48.0 | 2026-12-22 | PBI-076 | `PRG-AUT-003` へ `FN-AUT-212`〜`215`（セッション隔離・生存確認SSOT判定および外部クローズ済み進行中Issue自動解放）を追加し、`fetch_open_issues_from_github`（既定 `raise_on_error=True`・`per_page=100` ページネーション）・`execute_master_daemon_cycle`・`run_master_orchestrator_daemon`・`build_dashboard_snapshot` の連携仕様を追記（Approved） |
| 1.49.0 | 2026-12-22 | PBI-078 | `PRG-AUT-010` へ `FN-AUT-216`（`validate_repositories_state_isolation`）を追加し、`FN-AUT-199`〜`202`・`FN-AUT-215`・`autonomous_gui_server.py`（`_update_repositories_config`・`build_dashboard_snapshot`）・`raw_telemetry_collector.py` の分離SSOT強制および暫定横断保護撤廃仕様を追記（Approved） |
| 1.50.0 | 2026-12-23 | PBI-079 | `PRG-AUT-004` へ `FN-AUT-217`（`_resolve_err_val_006_http_status`）を追加し、`autonomous_config_ssot.py`（ルート自身パス拒否）・`generate_reports.py`・`raw_telemetry_collector.py`（二次設定読込SSOT統一）・`autonomous_daemon.py`（`repositories_state` 撤廃）の差分仕様を追記（Approved） |
| 1.51.0 | 2026-12-25 | PBI-081 | `PRG-AUT-004` へ `FN-AUT-218`〜`FN-AUT-221`（明示 `repo_id` 検証・スタール/ロック集計・一括クリーンアップ・個別ロック解除）を追加し、`resolve_session_liveness_pid` import・`_STATE_ACTION_LOCK`・`SCR-008`/`SCR-010` UI差分を追記（Approved） |
| 1.52.0 | 2026-12-26 | PBI-082 | `PRG-AUT-006`（`gui/app.js`）へ `FN-AUT-222`〜`FN-AUT-225`（`2.12.44`〜`2.12.47`）の個別プログラム仕様を追加（Approved） |
| 1.53.0 | 2026-12-28 | PBI-083 | `PRG-AUT-009`・`PRG-AUT-001`・`PRG-AUT-004`・`PRG-AUT-006` へ生ログ抑止/実リポジトリ保護/初期化・URLデコード後認証統一仕様（`FN-AUT-226`〜`FN-AUT-231`）を追加（Approved） |
| 1.54.0 | 2026-12-29 | PBI-085 | `PRG-DOC-001` へ `FN-DOC-027`〜`FN-DOC-031`（画面仕様テンプレート駆動検証・SVG安全性/部品ID一致・遷移タプル一致・実GUIクロスチェック）および検査器エラーコード11種を追加（Approved） |
| 1.55.0 | 2026-12-29 | PBI-086 | `PRG-DOC-001` の `FN-DOC-027`〜`031` を完全SSOT化（禁止SVG要素動的読込・テンプレート自己検証・遷移図4境界検証と連鎖抑止・SVG致命エラー時二次ノイズ抑止・コメント除去後 `openDrawer` 一本化）し、`FN-DOC-032`（`extractMermaidBlocks`）・`FN-DOC-033`（`stripJsComments`）を追加（Approved） |
| 1.56.0 | 2026-12-29 | PBI-088 | `PRG-DOC-001` に `FN-DOC-034`（`checkHeadingBlankLines`）を追加し、`check_file()`（`FN-DOC-007`）・`check_docs()`（`FN-DOC-001`）へ見出し直後の厳密な空行1行検査（`[HDG-BLANKLINE]`、0行・2行以上禁止、EOF・コードブロック・Frontmatter除外、運用テンプレート `tpl_87`〜`tpl_98` 単独適用）を追記（Approved） |
| 1.57.0 | 2026-12-29 | PBI-089 | `PRG-DOC-002`（`scripts/validation_rules_ssot.py`）に `FN-DOC-035`〜`038`（`resolvePbiPath`, `findHardcodedLivePbiPaths`, `evaluateStageTerminalState`, `verifyBranchTerminalState`）を追加し、`verify_rtm.py`（`--require-terminal` / `--base-ref` / `--pbi-id` / AST検査）・`autonomous_daemon.py`（`done/` 後方互換廃止・3ディレクトリ横断重複検知・`reviewed_head_sha` トレーラー付き `--allow-empty` コミット・公開前検証）・`autonomous_dev_loop.py`（`verify-terminal`）仕様を更新（Approved） |
| 1.58.0 | 2026-12-30 | PBI-090 | `FN-SRV-001` をゼロ依存純ESM単一SSOTモジュール `scripts/resolve_browser.js`（＋ `scripts/resolve_browser.d.ts`）によるFail-Closed解決（`CHROME_PATH` → `PUPPETEER_EXECUTABLE_PATH` → 未設定時のみLinux `/usr/bin/chromium`、旧 `.cache/puppeteer/chrome` 走査および `puppeteer.executablePath()` 廃止）へ改訂し、`FN-SRV-014`（遅延評価・`runMarpCliSafe()` 非ゼロ終了コード `[ERR-ENV-004]` 伝播）および `pptx_converter/convert.js` 共通利用仕様を更新（Approved） |
| 1.59.0 | 2026-12-30 | PBI-094 | Linux単一ランタイムSSOTモジュール `PRG-AUT-011`（`scripts/harness_runtime_ssot.py`、`FN-AUT-232`〜`239`）、例外時`try ... finally`解放（`#54`）、GUI `req_path`統一/`fetch` SSE/終了コード42再起動（`#91`）、および `ops/oci/*.sh`・`ops/systemd/*` 仕様を追加（Approved） |
| 1.60.0 | 2026-12-31 | PBI-095 | `FN-AUT-240`（`buildCliBinaryProviderMap`）・`FN-AUT-241`（`writeTempPromptFile`）、`mistral-vibe` 9件目プロバイダ定義、`--agent-provider` ヘルプ動的導出、`gui/app.js` 固定8件配列廃止、プリフライト `/model` 認証注意案内（既存 `install_guide`/`cli_guidance`）仕様を追加（Approved） |

# 2 プログラム

## 2.1 PRG-SRV-001 MCPサーバー本体

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール|MOD-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `src/index.ts` |
| 所属モジュール | `MOD-SRV-001` |

### 2.1.1 FN-SRV-001 resolveChromiumPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.1.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-001-OUT01` | 解決済みパス | 検出したChromium実行バイナリの絶対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.1.3 処理論理

1. 単一SSOTモジュール `scripts/resolve_browser.js`（ゼロ依存純ESM、`scripts/resolve_browser.d.ts` 経由で型安全参照）の `resolveChromiumPath()` を呼び出す。
2. 環境変数 `CHROME_PATH` が非空（トリム後）の場合、通常ファイルとして実在しかつ実行可能権限（非Windows環境は `fs.constants.X_OK`）を満たすか検証する。無効であれば次順位へフォールバックせず即時 `[ERR-ENV-004]` 例外を送出する（Fail-Closed）。
3. `CHROME_PATH` が未設定で環境変数 `PUPPETEER_EXECUTABLE_PATH` が非空（トリム後）の場合、同一検証を行い、無効であれば即時 `[ERR-ENV-004]` 例外を送出する（Fail-Closed）。
4. 両環境変数が未設定の場合のみ、Linux 環境（`process.platform === "linux"`）で標準パス（`/usr/bin/chromium`）を同一検証する。旧 `.cache/puppeteer/chrome` 固定走査および `puppeteer.executablePath()` フォールバックは実行しない。
5. 検出できた絶対パスを返却する。未検出の場合は即時 `[ERR-ENV-004]` 例外を送出する。

#### 2.1.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 明示指定パス無効（非実在・非ファイル・実行不可）または未設定時の標準バイナリ未検出 | `ERR-ENV-004` | 次順位へフォールバックせず `[ERR-ENV-004]` を含む例外を即時送出する（Fail-Closed） |

### 2.1.2 FN-SRV-002 generateSlideDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-002-IN01` | スライド定義 | スライドデッキの全構造データ | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001]] |

#### 2.1.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-002-OUT01` | 生成結果情報 | 生成したファイルのパスと確認メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.2.3 処理論理

1. 入力パラメータをZodスキーマ（`SlideDeckSchema`）で検証する。
2. `filenamePrefix` が指定された場合は `validateSafeIdentifier` で検証し、未指定時のみ既定値 `slide` を採用した上でランダム8桁16進数を連結して `fileId` を確定し、`validateSafeIdentifier` で再検証する。
3. `saveDeckAndRebuild` を呼び出し、`SLIDES_DIR` 境界包含検証後に出力ディレクトリ（`slides/<fileId>/`）を作成する。
4. `generateMarpMarkdown` を呼出し、Marp互換Markdownテキストを生成する。
5. 生成したテキストを `<fileId>.md` として保存し、同時に `<fileId>.json`・HTML・PDFを保存する。
6. 生成結果メッセージを返却する。

#### 2.1.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| パラメータ検証または `filenamePrefix`・境界検証違反 | `ERR-VAL-001` | ホスト絶対パスを含まない検証エラーメッセージを返却する |
| ディレクトリ作成失敗 | `ERR-SYS-001` | ファイルシステムエラーを返却する |

### 2.1.3 FN-SRV-003 getSlideDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-003-IN01` | ファイルパス | 読込対象スライドMarkdownの相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-003-OUT01` | スライド構造データ | 解析されたスライド構成データ | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001]] |

#### 2.1.3.3 処理論理

1. `validateSafeIdentifier` で `fileId` の形式を検証する。
2. `loadDeck` を呼び出し、`SLIDES_DIR` / `OUTPUT_DIR` 境界包含検証済みのJSONマスターデータを非同期で読み込む。
3. 各スライドのタイトル、主張、本文、およびクラスをサマリーオブジェクトとして返却する。

#### 2.1.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・パストラバーサル・境界外参照 | `ERR-VAL-001` | ホスト絶対パスを含まない検証エラーを返却する |
| 対象ファイル不在 | `ERR-NOT-001` | ファイル不在エラーメッセージを返却する |

### 2.1.4 FN-SRV-004 insertSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-004-IN01` | ファイルパス | 対象スライドファイルの相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-004-IN02` | 挿入位置インデックス | スライドを挿入する1始まりの位置 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-004-IN03` | スライドデータ | 挿入するスライドの構成定義 | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003]] |

#### 2.1.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-004-OUT01` | 処理結果メッセージ | 挿入完了通知メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.4.3 処理論理

1. `validateSafeIdentifier` で `fileId` の形式を検証する。
2. `loadDeck` を呼び出して `SLIDES_DIR` / `OUTPUT_DIR` 境界包含検証済みのデッキデータを読み込む。
3. 指定インデックスに基づき挿入位置を算出し、新規スライドを配列へ挿入する。
4. `saveDeckAndRebuild` を呼び出し、境界検証のうえでJSON・Markdown・HTML・PDFを再生成する。

#### 2.1.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・パストラバーサル・境界外参照 | `ERR-VAL-001` | ホスト絶対パスを含まない検証エラーを返却する |
| インデックス範囲外 | `ERR-VAL-002` | 不正位置エラーメッセージを返却する |
| 書込失敗 | `ERR-SYS-001` | ファイル書込エラーを返却する |

### 2.1.5 FN-SRV-005 updateSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-005-IN01` | ファイルパス | 対象スライドファイルの相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-005-IN02` | 更新位置インデックス | 更新対象のスライド位置 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-005-IN03` | スライドデータ | 更新後のスライド構成定義 | 必須 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003]] |

#### 2.1.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-005-OUT01` | 処理結果メッセージ | 更新完了通知メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.5.3 処理論理

1. `validateSafeIdentifier` で `fileId` の形式を検証し、`loadDeck` でデッキデータを読み込む。
2. 指定ページ番号（2以上）が有効範囲内か検証する。
3. 対象インデックスのスライドデータを更新後スライドで置換する。
4. `saveDeckAndRebuild` で境界検証を実施した上でJSON・Markdown・HTML・PDFを再ビルドする。

#### 2.1.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・パストラバーサル・境界外参照 | `ERR-VAL-001` | ホスト絶対パスを含まない検証エラーを返却する |
| インデックス範囲外 | `ERR-VAL-002` | 存在しないスライド位置エラーを返却する |
| 書込失敗 | `ERR-SYS-001` | ファイル書込エラーを返却する |

### 2.1.6 FN-SRV-006 deleteSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-006-IN01` | ファイルパス | 対象スライドファイルの相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-006-IN02` | 削除位置インデックス | 削除対象のスライド位置 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-006-OUT01` | 処理結果メッセージ | 削除完了通知メッセージ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.6.3 処理論理

1. `validateSafeIdentifier` で `fileId` の形式を検証し、`loadDeck` でデッキデータを読み込む。
2. 指定ページ番号（2以上）を検証する（表紙の削除は不可）。
3. 指定位置のスライドを配列から除去する。
4. `saveDeckAndRebuild` で境界検証を実施した上でJSON・Markdown・HTML・PDFを再ビルドする。

#### 2.1.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・パストラバーサル・境界外参照 | `ERR-VAL-001` | ホスト絶対パスを含まない検証エラーを返却する |
| 表紙削除指定または範囲外 | `ERR-VAL-002` | 削除不可位置エラーを返却する |
| 書込失敗 | `ERR-SYS-001` | ファイル書込エラーを返却する |

### 2.1.7 FN-SRV-007 exportToPdf

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-007-IN01` | 入力ファイルパス | 対象スライドMarkdownの相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-007-IN02` | 出力ファイルパス | 出力先PDFの相対パス | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-007-OUT01` | 出力先情報 | 生成されたPDFファイルのパス情報 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.7.3 処理論理

1. `fileId !== undefined` および `markdownPath !== undefined` で引数の有無を厳密判定し、両方未指定または両方同時指定の場合は `[ERR-VAL-001]` を送出する。
2. `fileId` 指定時は `validateSafeIdentifier` で識別子検証を行い、`SLIDES_DIR` および `OUTPUT_DIR` の3経路候補（`slides/<fileId>/<fileId>.md`、`output/<fileId>.md`、`slides/<fileId>.md`）および各出力パスを `fs.access` の `try/catch` ブロック外で `assertPathWithinBase` により事前検証した上で存在経路を選択する。
3. `markdownPath` 指定時は `resolveSafeMarkdownPath` で `ROOT_DIR` 境界包含・シンボリックリンク脱出・`.md`/`.markdown` 拡張子検証を行い、同階層の `.pdf`・`.html` 出力パスも `assertPathWithinBase(..., ROOT_DIR, "ROOT_DIR")` で検証する。
4. 検証通過後にのみ `ensureOutputDir` および `renderMarkdownToHtmlAndPdf` を実行し、生成ファイルパスを返却する。

#### 2.1.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・`markdownPath` パストラバーサル・境界外参照・シンボリックリンク脱出・非許可拡張子・引数排他違反 | `ERR-VAL-001` | 変換を起動せずホスト絶対パス非露出の検証エラーを返却する |
| 入力ファイル不在 | `ERR-NOT-001` | 不在エラーメッセージを返却する |
| レンダリング失敗 | `ERR-SYS-001` | 未定義エラーとして例外を通知する |

### 2.1.8 FN-SRV-008 exportToPptx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-008-IN01` | スライドID | 対象スライドの識別子 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-008-IN02` | Markdownファイルパス | 変換元Markdownの相対パス | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-008-OUT01` | 出力先情報 | 生成されたPPTXファイルのパス情報 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.8.3 処理論理

1. `fileId !== undefined` および `markdownPath !== undefined` で引数の有無を厳密判定し、両方未指定または両方同時指定の場合は `[ERR-VAL-001]` を送出する。
2. `fileId` 指定時は `validateSafeIdentifier` および `assertPathWithinBase`（`fs.access` の `try/catch` ブロック外）により `SLIDES_DIR` / `OUTPUT_DIR` 配下の3経路候補と `.pptx` 出力パスを事前検証した上で存在経路を選択する。
3. `markdownPath` 指定時は `resolveSafeMarkdownPath` で `ROOT_DIR` 境界包含・シンボリックリンク脱出・`.md`/`.markdown` 拡張子検証を行い、同階層の `.pptx` 出力パスも `assertPathWithinBase(..., ROOT_DIR, "ROOT_DIR")` で検証する。
4. 検証通過後にのみ `ensureOutputDir` および PPTX変換スクリプト（`pptx_converter/convert.js`）を実行し、生成PPTXファイルのパス情報を返却する。

#### 2.1.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・`markdownPath` パストラバーサル・境界外参照・シンボリックリンク脱出・非許可拡張子・引数排他違反 | `ERR-VAL-001` | 変換を起動せずホスト絶対パス非露出の検証エラーを返却する |
| 対象ファイル不在 | `ERR-NOT-002` | 対象不在エラーメッセージを返却する |
| 変換失敗 | `ERR-SYS-999` | 例外エラーメッセージを返却する |

### 2.1.9 FN-SRV-009 resolveSectionDividerSlide

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-009-IN01` | 中見出し定義 | 中見出しパターン・タイトル・章構成情報 | 必須 | [[06_data_structure_specification#2.10 DAT-TYP-010 SectionDivider|DAT-TYP-010]] |

#### 2.1.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-009-OUT01` | 解決後コンテンツ | 中見出し用Markdown本文およびクラスディレクティブ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.9.3 処理論理

1. 中見出しパターン（`title-only`, `title-and-pages`, `all-chapters`, `all-chapters-and-pages`）を判定する。
2. HTMLブロック内にMarkdown構文を混在させることによるテキスト未パース（生Markdown露出）を防止するため、純粋なセマンティックHTML（`<ul>`, `<li>`, `<a>`）を生成する。
3. `title-only`: テーマ共通のh1-h6隠蔽ルールを回避するため `<div class="chapter-header-main"><div class="chapter-title">章タイトル</div></div>` を出力する。
4. `title-and-pages`: 章タイトル（`<div class="chapter-header-main"><div class="chapter-title">章タイトル</div></div>`）と、属するページタイトル一覧（`<ul class="chapter-pages-list"><li><a href="#スライド番号">タイトル</a></li></ul>`）をセマンティックHTMLで出力する。
5. `all-chapters`: 全章タイトル一覧（`<ul class="all-chapters-list">`）を出力し、カレント章を `<li class="active-chapter"><strong>章タイトル</strong></li>`、他章を `<li class="dim">章タイトル</li>` で出力する。
6. `all-chapters-and-pages`: 全章タイトル一覧（カレント太字、他章 `.dim`）に加え、カレント章の子リストとして属するページタイトル一覧（`<ul class="chapter-pages-list"><li><a href="#スライド番号">タイトル</a></li></ul>`）を出力する。
7. `section-divider` クラスおよび `pattern-{pattern}` クラスをクラス配列に付与する。

#### 2.1.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正なパターン指定 | `ERR-VAL-001` | バリデーションエラーとして処理を中断する |


### 2.1.10 FN-SRV-010 ensureOutputDir

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-010-IN01` | dirPathパラメータ | 入力パラメータ `dirPath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-010-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.10.3 処理論理

1. 入力パラメータ（`dirPath`）を受け取り、出力先ディレクトリが存在しない場合に自動生成する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.24 INT-SRV-004 ensureOutputDir|INT-SRV-004]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ディレクトリ作成失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.11 FN-SRV-011 resolveSlideContent

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-011-IN01` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-011-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.11.3 処理論理

1. 入力パラメータ（`slide`）を受け取り、スライド本文およびクラスの解決（構造化データと直接指定の統合）を行う関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.1 INT-SRV-001 resolveSlideContent|INT-SRV-001]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| スライドスキーマ検証違反時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.12 FN-SRV-012 generateMarpMarkdown

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-012-IN01` | deckパラメータ | 入力パラメータ `deck` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-012-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.12.3 処理論理

1. 入力パラメータ（`deck`）を受け取り、スライドデッキ構造化データからMarp形式のMarkdownテキストを生成する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.2 INT-SRV-002 generateMarpMarkdown|INT-SRV-002]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| スキーマ検証違反時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.13 FN-SRV-013 runMarpCliSafe

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-013-IN01` | argsパラメータ | 入力パラメータ `args` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-013-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.13.3 処理論理

1. 入力パラメータ（`args`）を受け取り、Marp CLI 出力の安全実行ラッパー（stdout の完全保護）関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.25 INT-SRV-005 runMarpCliSafe|INT-SRV-005]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Marp CLIサブプロセス異常終了時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.14 FN-SRV-014 renderMarkdownToHtmlAndPdf

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-014-IN01` | mdFilepathパラメータ | 入力パラメータ `mdFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-014-IN02` | htmlFilepathパラメータ | 入力パラメータ `htmlFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-014-IN03` | pdfFilepathパラメータ | 入力パラメータ `pdfFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-014-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.14.3 処理論理

1. 実行時遅延評価として `resolveChromiumPath()`（`scripts/resolve_browser.js`）を呼び出し、解決済みパスを `process.env.CHROME_PATH` へ設定する（モジュール読込時には強制送出しない）。
2. 入力パラメータ（`mdFilepath`, `htmlFilepath`, `pdfFilepath`）を用いて PDF/HTML 生成の各 `runMarpCliSafe()` を実行し、戻り値終了コードが非ゼロの場合は `[ERR-ENV-004]` を含む例外を送出する（`export_to_pdf` の catch 節は `[ERR-ENV-004]` を保持して返却する）。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.26 INT-SRV-006 renderMarkdownToHtmlAndPdf|INT-SRV-006]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ブラウザ解決失敗、HTMLまたはPDF描画失敗（非ゼロ終了コード）時 | `ERR-ENV-004` | `[ERR-ENV-004]` を含む例外送出により呼び出し元へ通知する |

### 2.1.15 FN-SRV-015 renderMarkdownToPptx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-015-IN01` | mdFilepathパラメータ | 入力パラメータ `mdFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-015-IN02` | pptxFilepathパラメータ | 入力パラメータ `pptxFilepath` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-015-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.15.3 処理論理

1. 入力パラメータ（`mdFilepath`, `pptxFilepath`）を受け取り、カスタムPPTXコンバーター（pptx_converter/convert.js）を安全に実行してPPTXを出力する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.27 INT-SRV-007 renderMarkdownToPptx|INT-SRV-007]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| PPTX変換サブプロセス失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.16 FN-SRV-016 saveDeckAndRebuild

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-016-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-016-IN02` | deckパラメータ | 入力パラメータ `deck` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-016-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.16.3 処理論理

1. `validateSafeIdentifier` で `fileId` を検証し、`deckDir`・JSON・Markdown・PDF・HTML の全出力パスに対して `assertPathWithinBase(..., SLIDES_DIR, "SLIDES_DIR")` を事前検証する。
2. 検証通過後にのみ `ensureOutputDir` で `slides/<fileId>/` を作成し、JSON・Markdown保存および `renderMarkdownToHtmlAndPdf` を実行する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.28 INT-SRV-008 saveDeckAndRebuild|INT-SRV-008]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・パストラバーサル・`SLIDES_DIR` 外参照時 | `ERR-VAL-001` | ディレクトリ作成前にホスト絶対パス非露出の検証エラーを送出する |
| スライドファイル保存または再構築失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.17 FN-SRV-017 loadDeck

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-017-IN01` | fileIdパラメータ | 入力パラメータ `fileId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-017-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.17.3 処理論理

1. `validateSafeIdentifier` で `fileId` を検証する。
2. 探索候補3経路（`slides/<fileId>/<fileId>.json`、`slides/<fileId>.json`、`output/<fileId>.json`）のすべてについて、`fs.access` の `try/catch` ブロック外で `assertPathWithinBase`（`SLIDES_DIR` / `OUTPUT_DIR`）を事前検証する。
3. 検証通過後にフォールバック順で存在確認およびJSON読込を実行し、結果を [[02_internal_interface_specification#2.159 INT-SRV-009 loadDeck|INT-SRV-009]] の仕様に沿って返却する。

#### 2.1.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `fileId`・パストラバーサル・境界外参照・シンボリックリンク脱出時 | `ERR-VAL-001` | フォールバックで握りつぶさず検証エラーを送出する |
| 対象スライドファイル不在時 | `ERR-NOT-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.18 FN-SRV-018 mcpServerMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.1.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-018-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.18.3 処理論理

1. 入力パラメータ（なし）を受け取り、サーバーメイン起動関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.29 INT-SRV-010 mcpServerMain|INT-SRV-010]] の仕様に沿って呼び出し元へ返却する。

#### 2.1.18.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| MCPサーバー起動またはトランスポート接続失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.1.19 FN-SRV-019 validateSafeIdentifier

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-019-IN01` | valueパラメータ | 検証対象の `fileId` または `filenamePrefix` 文字列 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |
| `FN-SRV-019-IN02` | fieldNameパラメータ | 検証対象の項目名（`fileId` または `filenamePrefix`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-019-OUT01` | 検証済み識別子 | 形式および予約名チェックを通過した識別子文字列 | 必須 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F01]] |

#### 2.1.19.3 処理論理

1. 入力値 `value` が文字列型であり、長さが1文字以上かつ上限長（`filenamePrefix`: 100文字、`fileId`: 128文字）以内であることを検証する。
2. Unicode安全文字集合 `^[\p{L}\p{N}_-]+$`（Unicode文字・数字・アンダースコア・ハイフンのみ許可、`/`, `\`, `.`, `..`, 空白, NUL文字, 制御文字, Windows禁止文字をすべて拒否）への一致を検証する。
3. Windows予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9` の大小文字非区別一致）でないことを検証し、結果を [[02_internal_interface_specification#2.196 INT-SRV-020 validateSafeIdentifier|INT-SRV-020]] の仕様に沿って返却する。

#### 2.1.19.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 空文字・上限超過・不許可文字混入・Windows予約デバイス名一致時 | `ERR-VAL-001` | 入力生文字列とホストパスを含まない `[ERR-VAL-001]` エラーを送出する |

### 2.1.20 FN-SRV-020 assertPathWithinBase

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-020-IN01` | targetPathパラメータ | 検証対象のファイルまたはディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-020-IN02` | baseDirパラメータ | 許可境界となるベースディレクトリパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-SRV-020-IN03` | boundaryLabelパラメータ | エラー通知用境界ラベル | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-020-OUT01` | 解決済み安全パス | 正規化・境界検証・実パス検証を通過した絶対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.1.20.3 処理論理

1. `targetPath` が非空文字列であり制御文字（`[\x00-\x1f\x7f]`）を含まないことを検証し、`path.resolve` で `resolvedBase` と `resolvedTarget` を求める。
2. `path.relative(resolvedBase, resolvedTarget)` により字句上の厳密包含（`rel !== ""` かつ `rel !== ".."` かつ `../`・`..\` 開始でなく、`!path.isAbsolute(rel)`）を検証する。
3. `fs.realpath(resolvedBase)` を解決し（ベース未作成時の `ENOENT` のみ `resolvedTarget` を返却）、相対セグメントを先頭から `fs.lstat` で走査してシンボリックリンク検出時は `fs.realpath` によりリンク先が `realBase` 配下へ収まること（および壊れたシンボリックリンクでないこと）を検証する。
4. 最寄り既存親ディレクトリの `realpath` へ残余セグメントを再結合した実効パスが `realBase` 配下に厳密包含されることを検証し、[[02_internal_interface_specification#2.197 INT-SRV-021 assertPathWithinBase|INT-SRV-021]] の仕様に沿って `resolvedTarget` を返却する。

#### 2.1.20.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 制御文字混入・許可ディレクトリ外参照・シンボリックリンク脱出・壊れたシンボリックリンク検出時 | `ERR-VAL-001` | ホスト絶対パスを含まない `[ERR-VAL-001]` エラーを送出する |

### 2.1.21 FN-SRV-021 resolveSafeMarkdownPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.1 PRG-SRV-001 MCPサーバー本体|PRG-SRV-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.1.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-021-IN01` | markdownPathパラメータ | 外部から指定されたMarkdownファイルパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

#### 2.1.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-SRV-021-OUT01` | 検証済みMarkdownパス | `ROOT_DIR` 配下および `.md`/`.markdown` 検証を通過した絶対パス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

#### 2.1.21.3 処理論理

1. `markdownPath` が空白のみの空文字列や制御文字（`[\x00-\x1f\x7f]`）を含まないことを検証する。
2. 絶対パスは `path.resolve(markdownPath)`、相対パスは `path.resolve(ROOT_DIR, markdownPath)` で正規化し、`assertPathWithinBase(candidate, ROOT_DIR, "ROOT_DIR")` で境界包含およびシンボリックリンク脱出防止を検証する。
3. 拡張子（`path.extname(safePath).toLowerCase()`）が `.md` または `.markdown` であることを検証し、[[02_internal_interface_specification#2.198 INT-SRV-022 resolveSafeMarkdownPath|INT-SRV-022]] の仕様に沿って `safePath` を返却する。

#### 2.1.21.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 空文字・制御文字・`ROOT_DIR` 外参照・シンボリックリンク脱出・非Markdown拡張子指定時 | `ERR-VAL-001` | ホスト絶対パスを含まない `[ERR-VAL-001]` エラーを送出する |
## 2.2 PRG-ENG-001 カスタムMarpエンジン

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.2 MOD-ENG-001 カスタムMarpエンジン|MOD-ENG-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `marp.config.js` |
| 所属モジュール | `MOD-ENG-001` |

### 2.2.1 FN-ENG-001 marpTocPlugin

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.2 PRG-ENG-001 カスタムMarpエンジン|PRG-ENG-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.2.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-ENG-001-IN01` | MarkdownItインスタンス | Markdownパーサーのインスタンス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.2.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | プラグイン登録による副作用のみ | - | - |

#### 2.2.1.3 処理論理

1. トークン列を走査し、スライド境界および見出しトークンを検出する。
2. 目次スライド（クラス名 `toc`）が存在する場合、収集した見出し情報を整形して目次トークンを注入する。
3. 見出し件数が12件を超える場合は複数スライドへ自動分割する。
4. 分割枚数に応じて後続スライドのページ番号属性をシフト補正する。

#### 2.2.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| トークン走査失敗 | `ERR-SYS-001` | 未定義エラーとして変更を加えずに終了する |

### 2.2.2 FN-ENG-002 tableCodeResizePlugin

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.2 PRG-ENG-001 カスタムMarpエンジン|PRG-ENG-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.2.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-ENG-002-IN01` | MarkdownItインスタンス | Markdownパーサーのインスタンス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.2.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | プラグイン登録による副作用のみ | - | - |

#### 2.2.2.3 処理論理

1. スライドディレクティブのクラス指定を検査する。
2. 手動クラス（`table-1` から `table-10`、または `code-1` から `code-10`）が指定されている場合は自動計算スタイルの注入を抑止する。
3. 手動クラスが存在しない場合のみ、行数および文字数に応じた縮小スタイルをインライン注入する。

#### 2.2.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| スタイル注入失敗 | `ERR-SYS-001` | 未定義エラーとして通常スタイルで処理を継続する |


### 2.2.3 FN-ENG-003 cloneToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.2 PRG-ENG-001 カスタムMarpエンジン|PRG-ENG-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.2.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-ENG-003-IN01` | tパラメータ | 入力パラメータ `t` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.2.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-ENG-003-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.2.3.3 処理論理

1. 入力パラメータ（`t`）を受け取り、トークンを正しく複製するためのヘルパー関数を定義します。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.30 INT-ENG-002 cloneToken|INT-ENG-002]] の仕様に沿って呼び出し元へ返却する。

#### 2.2.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| トークン複製不能時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
## 2.3 PRG-PPT-001 PPTX変換スクリプト

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.3 MOD-PPT-001 PPTXカスタムコンバーター|MOD-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `pptx_converter/convert.js`, `pptx_converter/omml.js` |
| 所属モジュール | `MOD-PPT-001` |

### 2.3.1 FN-PPT-001 convertToPptx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-001-IN01` | 入力ファイルパス | 変換元Markdownのパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-001-IN02` | 出力ファイルパス | 出力先PPTXのパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-001-OUT01` | 終了コード | 実行結果を表す数値（成功時0） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.1.3 処理論理

1. 入力MarkdownからMarp CLI（`--config-file marp.config.js` 付き）を用いて目次生成・自動リサイズ適用済みの中間HTMLを生成する。
2. ヘッドレスChromiumを起動し、中間HTMLのDOM構造および要素の描画位置・フォント属性を等倍（4:3=`960x720`, 16:9=`1280x720`）で走査する。
3. DOM Rangeによるテキストグリフ実寸計測（`getTightTextRect`）とメイリオ文字幅推定（`estimateMeiryoSingleLineWidth`）を行い、余白マージンを一致させる。
4. 箇条書き・表セル・コードブロック・複数行文章に対し、`estimateWrappedLinesCount` および `getNextSiblingTopBoundaryPx` による2次元フォントサイズ厳密計算を実行し、直下要素やコンテナ高さを超えないよう反復調整する。
5. 取得した要素群をPptxGenJSオブジェクト（スライドマスター、テキストボックス、ネイティブ表、オートシェイプ、画像、Mermaid分解シェイプ）へ変換し配置する。
6. 数式要素が存在する場合は `FN-PPT-002 injectOfficeMath` を実行してOffice MathMLへ変換し、PPTXファイルを保存して中間HTMLを削除する。

#### 2.3.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 入力ファイル不在 | `ERR-NOT-001` | 終了コード1で終了する |
| レンダリング失敗 | `ERR-SYS-001` | 終了コード1で終了する |

### 2.3.2 FN-PPT-002 injectOfficeMath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-002-IN01` | 対象PPTXパス | 変換対象PPTXファイルパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-002-IN02` | 数式マップ | プレースホルダと数式定義の対応辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-002-OUT01` | 注入完了真偽値 | 数式置換完了状態 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.2.3 処理論理

1. PPTXアーカイブを展開し、スライドXMLファイル（`ppt/slides/slide*.xml`）を走査する。
2. 数式トークンプレースホルダを検出し、対応するOffice MathML（`<a14:m><m:oMathPara><m:oMath>...`）構造に置換する。
3. アーカイブを再圧縮して保存する。

#### 2.3.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| アーカイブ破損時 | `ERR-SYS-999` | 例外を通知し処理を中断する |


### 2.3.3 FN-PPT-003 resolveLocalOrDataImage

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-003-IN01` | rawSrcパラメータ | 入力パラメータ `rawSrc` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-003-IN02` | baseDirパラメータ | 入力パラメータ `baseDir` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-003-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.3.3 処理論理

1. 入力パラメータ（`rawSrc`, `baseDir`）を受け取り、ブラウザから取得した画像URL（file://, data:, 相対パス等）をローカルファイルパスまたはData URIへ正規化する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.31 INT-PPT-003 resolveLocalOrDataImage|INT-PPT-003]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 画像ファイル不在または不正パス時 | `ERR-NOT-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.4 FN-PPT-004 rgbToHex

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-004-IN01` | rgbパラメータ | 入力パラメータ `rgb` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-004-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.4.3 処理論理

1. 入力パラメータ（`rgb`）を受け取り、RGB/RGBA形式およびCSS Color 4形式のカラー文字列を6桁の16進数HEX（例: '1F497D'）へ変換する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.32 INT-PPT-004 rgbToHex|INT-PPT-004]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正な色文字列解析時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.5 FN-PPT-005 extractMathTree

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-005-IN01` | containerElパラメータ | 入力パラメータ `containerEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-005-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.5.3 処理論理

1. 入力パラメータ（`containerEl`）を受け取り、MathJaxのSVG内にある <g data-mml-node="..."> または標準 <math> DOMから構造化MathMLツリーを抽出する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.33 INT-PPT-005 extractMathTree|INT-PPT-005]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 数式DOM構造解析失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.6 FN-PPT-006 getCharFromDataC

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-006-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-006-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.6.3 処理論理

1. 入力パラメータ（`el`）を受け取り、MathJaxの path[data-c] からUnicode文字を復元する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.34 INT-PPT-006 getCharFromDataC|INT-PPT-006]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 文字コードポイント変換不能時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.7 FN-PPT-007 walkStandardMml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-007-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-007-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.7.3 処理論理

1. 入力パラメータ（`node`）を受け取り、標準MathMLノードを再帰的にシリアライズする関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.35 INT-PPT-007 walkStandardMml|INT-PPT-007]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 標準MathMLノード走査失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.8 FN-PPT-008 walkMjxMml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-008-IN01` | gNodeパラメータ | 入力パラメータ `gNode` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-008-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.8.3 処理論理

1. 入力パラメータ（`gNode`）を受け取り、data-mml-node階層を再帰的に走査してMathMLツリーを構築する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.36 INT-PPT-008 walkMjxMml|INT-PPT-008]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| MathJaxノード走査失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.9 FN-PPT-009 findDirectMmlChildren

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-009-IN01` | parentパラメータ | 入力パラメータ `parent` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-009-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.9.3 処理論理

1. 入力パラメータ（`parent`）を受け取り、直下または子孫のdata-mml-node要素を収集する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.37 INT-PPT-009 findDirectMmlChildren|INT-PPT-009]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 子要素検索失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.10 FN-PPT-010 registerMathElement

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-010-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-010-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.10.3 処理論理

1. 入力パラメータ（`el`）を受け取り、数式要素（mjx-container または .katex または math）を登録し、プレースホルダートークン文字列を発行する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.38 INT-PPT-010 registerMathElement|INT-PPT-010]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 数式プレースホルダ登録失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.11 FN-PPT-011 extractCleanText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-011-IN01` | rootElパラメータ | 入力パラメータ `rootEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-011-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.11.3 処理論理

1. 入力パラメータ（`rootEl`）を受け取り、要素からインラインテキスト（数式トークン置換・<br>改行維持・太字/コード等のラン情報またはプレーン文字列）を抽出する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.39 INT-PPT-011 extractCleanText|INT-PPT-011]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| テキスト抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.12 FN-PPT-012 walkTextDom

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-012-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-012-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.12.3 処理論理

1. 入力パラメータ（`node`）を受け取り、ノードを再帰的に走査して文字列を組み立てます。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.40 INT-PPT-012 walkTextDom|INT-PPT-012]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| テキストDOM走査失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.13 FN-PPT-013 getEffectiveFontSizePx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-013-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-013-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.13.3 処理論理

1. 入力パラメータ（`el`）を受け取り、要素の画面上の見た目（marp-auto-scaling等のSVGスケーリングを含む）に一致するフォントサイズ（px）を取得する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.41 INT-PPT-013 getEffectiveFontSizePx|INT-PPT-013]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 計算済みフォントサイズ取得失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.14 FN-PPT-014 getTightTextRect

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-014-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-014-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.14.3 処理論理

1. 入力パラメータ（`el`）を受け取り、DOM Rangeを用いて要素内部で実際に描画されているテキスト文字列のタイトな外接矩形と行数を取得する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.42 INT-PPT-014 getTightTextRect|INT-PPT-014]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Range実寸計測失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.15 FN-PPT-015 estimateMeiryoSingleLineWidth

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-015-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-015-IN02` | fontSizePxパラメータ | 入力パラメータ `fontSizePx` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-015-IN03` | isBoldパラメータ | 入力パラメータ `isBold` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-015-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.15.3 処理論理

1. 入力パラメータ（`text`, `fontSizePx`, `isBold`）を受け取り、Windows PowerPointのメイリオ（Meiryo）フォントで描画した際の1行あたりの必要横幅（px）を推定する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.43 INT-PPT-015 estimateMeiryoSingleLineWidth|INT-PPT-015]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 文字幅推定失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.16 FN-PPT-016 estimateWrappedLinesCount

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-016-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-016-IN02` | fontSizePxパラメータ | 入力パラメータ `fontSizePx` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-016-IN03` | availWidthPxパラメータ | 入力パラメータ `availWidthPx` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-016-IN04` | isBoldパラメータ | 入力パラメータ `isBold` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-016-IN05` | isMonospaceパラメータ | 入力パラメータ `isMonospace` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-016-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.16.3 処理論理

1. 入力パラメータ（`text`, `fontSizePx`, `availWidthPx`, `isBold`, `isMonospace`）を受け取り、メイリオ（Meiryo）または等幅フォント（Consolas）で指定横幅（availWidthPx）内にテキストを描画した際の折り返し総行数を厳密に推定する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.44 INT-PPT-016 estimateWrappedLinesCount|INT-PPT-016]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 折り返し行数計算失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.17 FN-PPT-017 getNextSiblingTopBoundaryPx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-017-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-017-IN02` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-017-IN03` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-017-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.17.3 処理論理

1. 入力パラメータ（`el`, `slide`, `slideRect`）を受け取り、同一親コンテナ内で対象要素（el）の直下に配置されている次の可視ブロック要素の上端Y座標（スライド相対px）を取得する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.45 INT-PPT-017 getNextSiblingTopBoundaryPx|INT-PPT-017]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 次要素境界座標算出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.18 FN-PPT-018 rasterizeAvatarToPngDataUrl

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-018-IN01` | avatarImgパラメータ | 入力パラメータ `avatarImg` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-018-IN02` | bgHexColorパラメータ | 入力パラメータ `bgHexColor` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-018-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.18.3 処理論理

1. 入力パラメータ（`avatarImg`, `bgHexColor`）を受け取り、会話アバター画像またはデフォルトシルエットアイコンをCanvas上で角丸・背景色付きのPNG Data URIへラスタライズする関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.46 INT-PPT-018 rasterizeAvatarToPngDataUrl|INT-PPT-018]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.18.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| アバター画像ラスタライズ失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.19 FN-PPT-019 getContainedImageRect

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-019-IN01` | imgElパラメータ | 入力パラメータ `imgEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-019-IN02` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-019-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.19.3 処理論理

1. 入力パラメータ（`imgEl`, `slideRect`）を受け取り、コンテンツ画像（<img>）のobject-fit: contain実描画領域とPowerPoint互換画像ソースを取得する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.47 INT-PPT-019 getContainedImageRect|INT-PPT-019]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.19.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 画像内接矩形計算失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.20 FN-PPT-020 extractListItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-020-IN01` | listElパラメータ | 入力パラメータ `listEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-020-IN02` | levelパラメータ | 入力パラメータ `level` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-020-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.20.3 処理論理

1. 入力パラメータ（`listEl`, `level`）を受け取り、リスト要素（<ul> / <ol>）から階層付き箇条書きアイテム配列を抽出する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.48 INT-PPT-020 extractListItems|INT-PPT-020]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.20.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 箇条書き要素抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.21 FN-PPT-021 extractCodeRuns

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-021-IN01` | preElパラメータ | 入力パラメータ `preEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-021-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.21.3 処理論理

1. 入力パラメータ（`preEl`）を受け取り、コードブロック（<pre> / <marp-pre>）からシンタックスハイライト色を保持したテキストラン配列を抽出する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.49 INT-PPT-021 extractCodeRuns|INT-PPT-021]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.21.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| コードブロックラン抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.22 FN-PPT-022 walkCode

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-022-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-022-IN02` | inheritedColorパラメータ | 入力パラメータ `inheritedColor` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-022-IN03` | inheritedBoldパラメータ | 入力パラメータ `inheritedBold` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-022-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.22.3 処理論理

1. 入力パラメータ（`node`, `inheritedColor`, `inheritedBold`）を受け取り、ノードを再帰走査して色付きテキストランを収集します。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.50 INT-PPT-022 walkCode|INT-PPT-022]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.22.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| シンタックスハイライト走査失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.23 FN-PPT-023 extractTableData

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-023-IN01` | tableElパラメータ | 入力パラメータ `tableEl` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-023-IN02` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-023-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.23.3 処理論理

1. 入力パラメータ（`tableEl`, `slideRect`）を受け取り、HTMLの <table> 要素からPptxGenJSの addTable 用の行・セル構造および寸法・スタイルを抽出する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.51 INT-PPT-023 extractTableData|INT-PPT-023]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.23.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 表構造データ抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.24 FN-PPT-024 extractMermaidPrimitives

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.24.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-024-IN01` | mermaidContainerパラメータ | 入力パラメータ `mermaidContainer` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-024-IN02` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.24.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-024-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.24.3 処理論理

1. 入力パラメータ（`mermaidContainer`, `slideRect`）を受け取り、MermaidのSVG要素（div.mermaid > svg）を個別のネイティブPowerPoint図形・コネクタ線・テキストボックスへ分解抽出する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.52 INT-PPT-024 extractMermaidPrimitives|INT-PPT-024]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.24.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Mermaid図形分解失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.25 FN-PPT-025 processContentBlock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.25.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-025-IN01` | elパラメータ | 入力パラメータ `el` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-025-IN02` | headerTagパラメータ | 入力パラメータ `headerTag` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-025-IN03` | slideパラメータ | 入力パラメータ `slide` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-025-IN04` | slideRectパラメータ | 入力パラメータ `slideRect` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-PPT-025-IN05` | slideObjパラメータ | 入力パラメータ `slideObj` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.25.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-025-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.25.3 処理論理

1. 入力パラメータ（`el`, `headerTag`, `slide`, `slideRect`, `slideObj`）を受け取り、通常のブロック要素（p, ul, ol, pre, blockquote, table, div.mermaid等）を解析してスライド要素配列へ追加する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.53 INT-PPT-025 processContentBlock|INT-PPT-025]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.25.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ブロック要素変換失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.26 FN-PPT-026 flushInlineNodes

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.26.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.3.26.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-026-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.26.3 処理論理

1. 入力パラメータ（なし）を受け取り、蓄積されたインラインノード群を1つのテキストボックスとして出力する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.54 INT-PPT-026 flushInlineNodes|INT-PPT-026]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.26.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| インラインテキスト確定処理失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.27 FN-PPT-027 calcListRequiredHeightPx

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.27.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-027-IN01` | scaleパラメータ | 入力パラメータ `scale` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.27.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-027-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.27.3 処理論理

1. 入力パラメータ（`scale`）を受け取り、指定されたスケール倍率（scale）でPowerPoint（Meiryo）描画時のリスト総必要高さ（px）を計算する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.55 INT-PPT-027 calcListRequiredHeightPx|INT-PPT-027]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.27.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 箇条書き必要高さ計算失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.28 FN-PPT-028 escapeXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.28.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-028-IN01` | strパラメータ | 入力パラメータ `str` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.28.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-028-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.28.3 処理論理

1. 入力パラメータ（`str`）を受け取り、XML特殊文字（&, <, >, ", '）を安全にエスケープする補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.56 INT-PPT-028 escapeXml|INT-PPT-028]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.28.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| XML文字列変換失敗時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.29 FN-PPT-029 convertMmlNodesToOmmlXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.29.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-029-IN01` | nodesパラメータ | 入力パラメータ `nodes` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.29.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-029-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.29.3 処理論理

1. 入力パラメータ（`nodes`）を受け取り、構造化MathMLノード配列をOffice MathML（OMML）XML文字列へ再帰的に変換する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.57 INT-PPT-029 convertMmlNodesToOmmlXml|INT-PPT-029]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.29.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 数式ノード配列変換失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.30 FN-PPT-030 convertMmlNodeToOmmlXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.30.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-030-IN01` | nodeパラメータ | 入力パラメータ `node` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.30.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-030-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.30.3 処理論理

1. 入力パラメータ（`node`）を受け取り、単一の構造化MathMLノードをOffice MathML（OMML）XML文字列へ変換する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.58 INT-PPT-030 convertMmlNodeToOmmlXml|INT-PPT-030]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.30.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 単一数式ノード変換失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.3.31 FN-PPT-031 buildOfficeMathXml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.3 PRG-PPT-001 PPTX変換スクリプト|PRG-PPT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.3.31.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-031-IN01` | mathEntryパラメータ | 入力パラメータ `mathEntry` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.31.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-PPT-031-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.3.31.3 処理論理

1. 入力パラメータ（`mathEntry`）を受け取り、構造化MathMLオブジェクトまたはフォールバックTeX文字列から完全な <a14:m> ブロックXMLを生成する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.59 INT-PPT-031 buildOfficeMathXml|INT-PPT-031]] の仕様に沿って呼び出し元へ返却する。

#### 2.3.31.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| OMMLルートXML生成失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
## 2.4 PRG-THM-001 ビジネステーマスタイル

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.4 MOD-THM-001 ビジネステーマスタイル|MOD-THM-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `themes/business-slide-theme.css` |
| 所属モジュール | `MOD-THM-001` |

### 2.4.1 スタイル定義仕様

#### 2.4.1.1 CSS変数およびカスケード構造

1. 基底テーマカラーは `--primary-color: var(--theme-color, #1f497d)` を定義する。
2. 会話吹き出し背景は `color-mix(in srgb, var(--primary-color) 40%, white)` を定義する。
3. 表紙バナーはマスクレスベクターSVGをData URIとして定義する。

#### 2.4.1.2 見出しアンカー駆動の配置ルール

1. スライド内見出し要素（`h1` から `h6`）は `visibility: hidden` で非表示化する。
2. 見出し直後の要素（`h1 ~ p`, `h2 ~ p`）を絶対配置によりタイトルおよび主張欄として描画する。

#### 2.4.1.3 PDF互換性保護仕様

1. スライド全面グラデーション背景を廃止し、単色白背景およびボックスシャドウによる下部帯描画を適用する。
2. TrueTypeフォント優先指定および合成太字抑止（`font-synthesis: none`）によりType3フォントの発生を抑止する。
3. 印刷メディア（`@media print`）において作業用DOMおよびツールチップを非表示化し、不要な白紙ページの出力を抑止する。

## 2.5 PRG-SKL-001 GitHub運用支援スキル

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系|MOD-SKL-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `.agents/skills/github-workflows/SKILL.md`, `.agents/skills/marp-slides/SKILL.md`, `.agents/skills/marp-slides/references/slide_patterns.md`, `.agents/skills/marp-slides/examples/sample_deck_payload.json`, `prompts/mcp_slide_generator.md`, `.githooks/commit-msg`, `.githooks/pre-commit`, `.gitignore`, `.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `.agents/skills/ipa-requirements-analyst/SKILL.md`, `.agents/skills/ipa-system-architect/SKILL.md`, `.agents/skills/ipa-detail-designer/SKILL.md`, `.agents/skills/ipa-qa-engineer/SKILL.md`, `.agents/skills/ipa-traceability-validator/SKILL.md`, `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`, `IPA_FRAMEWORK_SETUP.md`, `docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`docs/templates/tpl_93_handoff_b6_review_report.md`, `docs/templates/tpl_94_independent_review.md` |
| 所属モジュール | `MOD-SKL-001` |

### 2.5.1 スキル処理手順仕様

#### 2.5.1.1 ブランチ命名検証論理

1. `git branch --show-current` を実行して現在のブランチ名を取得する。
2. 正規表現 `^(feat|fix|docs|refactor|test|chore)/[^/]+/issue-\d+/[a-z0-9-]+$` への適合性を検証する。
3. 不一致が検知された場合、Issue番号および作業種別から規約準拠ブランチ名を導出し、`git branch -m` で是正する。

#### 2.5.1.2 Issueドラフト生成論理

1. 機能要望ドラフト作成時、利用者ペルソナ（Who）と背景課題（Why）を個別構造で整理する。
2. 提案仕様（What）および検討済み代替案（Alternative）を記述する。

#### 2.5.1.3 手動開発モードStage Aゲート・独立補助レビュー論理

1. 手動開発モードでは、ブランチ名検査・是正および `docs/backlog/todo/PBI-xxx_*.md` 起票（Stage A）完了後、起票セッションとは分離された別コンテキストの独立セッション（Antigravity 2.0 では `invoke_subagent` による独立レビュアーサブエージェント）を起動し、さらに Docker 内で `scripts/autonomous_dev_loop.py review-gate --pbi <path> --drafter ROLE-PM --reviewer ROLE-ARCH` を実行する。
2. 独立セッションレビューでは `docs/templates/tpl_94_independent_review.md` に定める Stage A→B 6観点チェックリスト（Stage B 最終監査時は7観点）の全観点で「確認根拠（参照ファイル・箇所）＋判定」を表形式記入し、確認根拠なしの「問題なし」一言通過を禁止する。指摘は `MUST`（ブロッカー・格下げ禁止・1件で無条件 `REJECT`）、`HUMAN-CHECK`（①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響の4点セット必須）、`SHOULD`（今回対応または新規PBI/Issue切り出しの二択必須で放置禁止）、`NITS`（対応・起票不要の完全任意）の4区分で分類する。
3. 独立セッションレビュー結果に `MUST`（`REJECT` 相当の不備）があれば Stage A 内で PBI を修正する。
4. 独立セッションのレビュー結果（4区分判定・確認根拠表・`HUMAN-CHECK` 論点）を人間レビューの補助情報として提示した上で、ツール実行を必ず停止し、人間の明示的な移行許可を受領するまで Stage B（Step 1〜5）を実行しない。
5. 24H365D自律デーモンモードでは作業工程を同一としつつ、Stage A→B 移行のみ独立審査エージェント（`ROLE-ARCH`）が静的 `review-gate` と独立AIレビュー（`review_ai`）を併用して自動判定し、DoD コマンド（`npm run build`, `unittest`, `verify_rtm.py`）は現状のまま維持して PR（または PR ドラフト）生成までを自律実施し、最終的な `main` マージは人間判断に委ねる。

#### 2.5.1.4 マクロ・ナラティブ章立て構成論理（全体結論起点SCQA展開）

1. 入力資料またはユーザー要求を分析し、資料全体を通じて最も伝えたい全体結論（Governing Thought / Core Message）を1文で特定し、冒頭の導入スライド（エグゼクティブサマリ）の `claim` に配置する。
2. 書き手目線の作業時系列順・苦労順・単なる機能カタログ羅列でのスライド構成を禁止する。
3. 冒頭の全体結論を聞いた聴衆の頭の中に自然に生じる大局的な疑問の順序（Why: なぜその結論に至るのか・背景と放置時のリスクは何か → What: 解決策の全体像と代替案に対する優位性は何か → How: 具体的なアーキテクチャ・仕組み・実行計画はどうなっているか → Impact: 定量効果・移行リスク対策・次の一手は何か）に沿って章立て（`sectionDivider` 中見出しスライドを含む）およびスライド展開順序を設計する。

#### 2.5.1.5 ミクロ・ページ間Q&A連鎖論理（Question-Answer Chaining）

1. 各スライド内部では「1スライド1主張（One Slide, One Message）」および「本文・図表による主張の補足」を維持する。
2. 連続するページ $N$ とページ $N+1$ の間において、ページ $N$ の主張（`claim`）と本文（`bodyContent` / `twoColumns` / `imageGrid`）を見た聴衆が次に抱く疑問（Implicit Listener Question）を特定する。
3. 次ページ（ページ $N+1$）のメッセージ（`claim`）を、特定した前ページの聴衆疑問に対する直接の回答（Answer）として記述し、資料冒頭から最終ページまで「結論 → 聴衆の疑問 → 次ページの回答（主張） → 新たな疑問 → 次ページの回答」という論理的Q&A連鎖（Narrative Flow）を構築する。

#### 2.5.1.6 コミットタイミング・コミットメッセージ規格およびフック検証論理

1. 生成AIによる作業用ブランチへのコミットタイミングを `[A-Plan]`（Stage A→Bゲート到達時）、`[B1-Req]`（要件定義差分完了時）、`[B2-Arch]`（方式設計差分完了時）、`[B3-Detail]`（詳細設計差分完了時）、`[B4-Impl]`（実装・ビルド検証完了時）、`[B5-Test]`（テスト作成・実行完了時）、`[B6-RTM]`（RTM更新・完了時）の7区分とし、1フェーズにつき1コミットを実行する。
2. コミットメッセージ1行目件名の正規表現を `^\[(A-Plan|B1-Req|B2-Arch|B3-Detail|B4-Impl|B5-Test|B6-RTM|Squash)\](feat|fix|docs|refactor|test|chore): (.+)$` と定義する（`]` 直後に空白を置かず、スコープ表記を省略する。2行目以降のBodyおよびFooterは許容する）。なお `[Squash]` はリポジトリオーナー専用の `main` 公開用単一 Squash コミット規格とし、外部コラボレーターは PR 経由のマージのみ許可する。
3. 変更が存在しないタイミングでは性質記号を `chore` に固定し、概要を `N/A {変更がない理由の説明}`（`^N/A[[:space:]]+[^[:space:]]`）として `git commit --allow-empty` で空コミットを作成する。
4. `.githooks/commit-msg` は、`SKIP_COMMIT_MSG_CHECK=1`（外部コントリビューター向け回避手段）または `Merge ` / `Revert ` で始まる1行目を終了コード `0` で通過させ、上記正規表現および `N/A` 検証を満たさないメッセージを非ゼロ終了コード（`1`）で拒否する。
5. Stage Aレビュー指摘反映時は履歴改変（`git commit --amend`）を行わず追加の `[A-Plan]docs: ...` コミットを作成し、Stage A停止中はWorktreeをデタッチせず `[B6-RTM]` コミット後に `git checkout --detach` を実行する。24H365D自律デーモンワーカーのプロンプトテンプレートにも同一の7区分コミット規約を組み込む。
6. V字モデル同時編集規約として、`[B1-Req]` では要件定義書と総合テスト仕様（`TEST-ST-*`）、`[B2-Arch]` では方式設計書と結合テスト仕様（`TEST-IT-*`）、`[B3-Detail]` では詳細設計書と単体テスト仕様（`TEST-UT-*`）を同時編集し、`[B5-Test]` ではテストコード実装・実行・テスト成績書更新（必要時のテスト仕様微調整含む）を実施する。設計図書・対応テスト仕様書の双方に変更が不要な場合のみ `chore: N/A {理由}` の空コミットを許可し、回帰テスト仕様追記等いずれかに変更がある場合は通常コミットとする。

#### 2.5.1.7 工程別独立エージェント実行および成果報告・作業依頼書引き継ぎ論理

1. Stage A（`A-Plan` / PBI独立レビュー）および Stage B の各工程（`B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM` / 最終独立レビュー）は、単一セッションでの一括完走を必須とせず、工程ごとに独立したエージェントセッション（クラウドLLM・ローカルLLM混在可）で分割実行できる構成とする。
2. 工程間の引き継ぎには、`docs/templates/` 配下の7種専用テンプレート（[[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] 準拠）を使用する：
   - `tpl_87_handoff_a_plan_to_b1.md`: `A-Plan` 完了報告・独立レビュー結果および `B1-Req` 作業依頼書
   - `tpl_88_handoff_b1_to_b2.md`: `B1-Req` 完了報告および `B2-Arch` 作業依頼書（要件定義・総合テスト仕様差分と設計方針引き継ぎ）
   - `tpl_89_handoff_b2_to_b3.md`: `B2-Arch` 完了報告および `B3-Detail` 作業依頼書（基本設計・結合テスト仕様差分と対象モジュール・API境界引き継ぎ）
   - `tpl_90_handoff_b3_to_b4.md`: `B3-Detail` 完了報告および `B4-Impl` 作業依頼書（詳細設計・単体テスト仕様差分と実装対象ファイル引き継ぎ）
   - `tpl_91_handoff_b4_to_b5.md`: `B4-Impl` 完了報告および `B5-Test` 作業依頼書（実装差分・ビルド結果とテスト実装・自己デバッグ反復条件・エスカレーション条件引き継ぎ）
   - `tpl_92_handoff_b5_to_b6.md`: `B5-Test` 完了報告および `B6-RTM` / 最終独立レビュー作業依頼書（テスト成績・エスカレーション有無とRTM検証・最終審査対象差分引き継ぎ）
   - `tpl_93_handoff_b6_review_report.md`: `B6-RTM` / 最終独立レビュー完了報告および `REJECT` 時差し戻し修正作業依頼書（7観点・4区分判定結果、および `REJECT` 時に修正担当工程 `B4-Impl`/`B5-Test` 等へ渡す是正項目・対象ファイル・再審査条件引き継ぎ）
3. 各テンプレートには共通必須セクションとして「1. 前工程の完了証跡（コミット・更新ファイル・関連ID）」「2. 次工程の入力ファイル一覧（64Kコンテキスト枠等のローカルLLMでも過不足なく読める局所化対象）」「3. 実施依頼内容・完了条件（Exit Criteria）」「4. 制約事項（PII・ホスト絶対パス禁止、Docker実行原則、コーディング規約・記述規約等）」を定義する。
4. 実行時に生成するハンドオフ文書の実体は `docs/reports/handoff/PBI-xxx/` 配下（例: `01_a_plan_to_b1.md`〜`07_b6_review_report.md`）へ出力し、`.gitignore` により Git 管理対象外（リポジトリ非汚染）として運用する。
5. 最終独立レビューで `REJECT`（`MUST` ≥1件）となった場合、審査セッションは `tpl_93_handoff_b6_review_report.md` に基づいて修正対象工程・是正必須事項・対象ファイル・再審査上限を記載した完了報告書を出力し、修正担当エージェントへ引き継ぐ。

## 2.6 PRG-DOC-001 設計図書構文検査器

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.7 MOD-DOC-001 設計図書規約・構文検査モジュール|MOD-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`, `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` |
| 所属モジュール | `MOD-DOC-001` |

### 2.6.1 FN-DOC-001 verifyDocSyntax

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-001-IN01` | 検査対象パス | 走査対象ディレクトリまたはファイルパス | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-001-OUT01` | 終了コード | 検査成否を示す数値（違反0件時0、違反時1） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.1.3 処理論理

1. 指定パス配下の対象Markdownファイルを走査する。
2. 各ファイルに対してFrontmatter、見出し番号体系、第1章固定構造、ID一意性と所有権、Obsidianリンク、禁止語、ホスト絶対パスの7系統を検査する。
3. 違反を検出した場合はファイル名、行番号、エラーコード、詳細理由を出力する。
4. `verify_rtm.py` は `.agents/plugins/*/plugin.json`、`.agents/plugins/*/mcp_config.json`（`${env:...}` リテラル罠混入禁止を含む）、`.agents/mcp_config.json`、および `.mcp.json` の構文とDocker起動整合を検査する。
5. 全ファイルの検査完了後、結果集計を出力し終了コードを返却する。

#### 2.6.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 入力パス不在 | `ERR-NOT-001` | 終了コード2で終了する |
| ファイル読込不可 | `ERR-SYS-001` | 終了コード2で終了する |


### 2.6.2 FN-DOC-002 readRuleTable

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-002-IN01` | pathパラメータ | 入力パラメータ `path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-002-IN02` | heading_keywordパラメータ | 入力パラメータ `heading_keyword` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-002-OUT01` | 実行結果 | 返却値（`Optional[Set[str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.2.3 処理論理

1. 入力パラメータ（`path`, `heading_keyword`）を受け取り、規約表（指定見出し章の表の第1列に書かれたバッククォート付き語）を読み出す関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.60 INT-DOC-002 readRuleTable|INT-DOC-002]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 規約図書不在時 | `ERR-NOT-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.3 FN-DOC-003 parseFrontmatter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-003-IN01` | linesパラメータ | 入力パラメータ `lines` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-003-OUT01` | 実行結果 | 返却値（`Tuple[Dict[str, str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.3.3 処理論理

1. 入力パラメータ（`lines`）を受け取り、Frontmatter を解析し、キー辞書と本文開始行番号（0始まり）を返す関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.61 INT-DOC-003 parseFrontmatter|INT-DOC-003]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Frontmatter構文不適合時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.4 FN-DOC-004 computeFenceFlags

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-004-IN01` | linesパラメータ | 入力パラメータ `lines` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-004-IN02` | startパラメータ | 入力パラメータ `start` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-004-OUT01` | 実行結果 | 返却値（`List[bool]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.4.3 処理論理

1. 入力パラメータ（`lines`, `start`）を受け取り、各行がフェンスドコードブロック内かどうかのフラグ列を返す関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.62 INT-DOC-004 computeFenceFlags|INT-DOC-004]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| コードフェンス走査失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.5 FN-DOC-005 listHeadings

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-005-IN01` | pathパラメータ | 入力パラメータ `path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-005-OUT01` | 実行結果 | 返却値（`List[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.5.3 処理論理

1. 入力パラメータ（`path`）を受け取り、図書の見出し本文（番号付き文字列）の一覧を返す関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.63 INT-DOC-005 listHeadings|INT-DOC-005]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象図書読込失敗時 | `ERR-NOT-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.6 FN-DOC-006 judgeId

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-006-IN01` | matchパラメータ | 入力パラメータ `match` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-006-IN02` | ledgerパラメータ | 入力パラメータ `ledger` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-006-OUT01` | 実行結果 | 返却値（`Optional[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.6.3 処理論理

1. 入力パラメータ（`match`, `ledger`）を受け取り、ID文字列が種別・副種別の規約に適合するか判定し、不適合の理由を返す関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.64 INT-DOC-006 judgeId|INT-DOC-006]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ID種別または分類コード未登録時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.7 FN-DOC-007 checkFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-007-IN01` | pathパラメータ | 入力パラメータ `path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-007-IN02` | relパラメータ | 入力パラメータ `rel` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-007-IN03` | stemsパラメータ | 入力パラメータ `stems` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-007-IN04` | forbiddenパラメータ | 入力パラメータ `forbidden` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-007-IN05` | ledgerパラメータ | 入力パラメータ `ledger` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-007-OUT01` | 実行結果 | 返却値（`Tuple[List[str], List[Tuple[str, int]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.7.3 処理論理

1. 入力パラメータ（`path`, `rel`, `stems`, `forbidden`, `ledger`）を受け取り、1つの図書を検査し、エラー一覧とID定義一覧を返す関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.65 INT-DOC-007 checkFile|INT-DOC-007]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設計図書個別構文違反検出時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.8 FN-DOC-008 verifyDocSyntaxMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-008-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-008-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.8.3 処理論理

1. 入力パラメータ（`argv`）を受け取り、メインエントリポイント関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.67 INT-DOC-008 verifyDocSyntaxMain|INT-DOC-008]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 入力ディレクトリ不在時終了コード2 | `ERR-NOT-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.9 FN-DOC-009 extractIds

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-009-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-009-IN02` | patternパラメータ | 入力パラメータ `pattern` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-009-OUT01` | 実行結果 | 返却値（`Set[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.9.3 処理論理

1. 入力パラメータ（`text`, `pattern`）を受け取り、テキスト全体から指定パターンのIDを一意に抽出する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.68 INT-DOC-009 extractIds|INT-DOC-009]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 正規表現抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.10 FN-DOC-019 extractActiveAndAllIds

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-019-IN01` | doc_textパラメータ | 入力パラメータ `doc_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-019-IN02` | id_patternパラメータ | 入力パラメータ `id_pattern` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-019-OUT01` | 実行結果 | 返却値（`Tuple[Set[str], Set[str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.10.3 処理論理

1. 入力パラメータ（`doc_text`, `id_pattern`）を受け取り、設計図書テキストから全ID集合およびDeprecatedを除いた有効ID集合を抽出する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.69 INT-DOC-019 extractActiveAndAllIds|INT-DOC-019]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 有効IDおよびDeprecated除外抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.11 FN-DOC-010 parseProjectRtm

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-010-IN01` | rtm_textパラメータ | 入力パラメータ `rtm_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-010-OUT01` | 実行結果 | 返却値（`Dict[str, Dict[str, Set[str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.11.3 処理論理

1. 入力パラメータ（`rtm_text`）を受け取り、正本要件追跡マトリクス（01_traceability_matrix.md）のテーブル行を解析する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.70 INT-DOC-010 parseProjectRtm|INT-DOC-010]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| RTMテーブル行解析失敗時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.12 FN-DOC-011 verifyProjectDocsRtm

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-011-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-011-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int], Dict[str, Set[str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.12.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、正本設計図書群から有効・廃止（`Deprecated`）を含む全ID集合（`REQ`・`MOD`・`PRG`・`FN`・`INT`・`TEST`）を抽出する。
2. `01_traceability_matrix.md` の順方向追跡（要件→`PRG`・`FN`→テスト）および逆方向追跡（定義済み `PRG`・`FN`→RTM記載）を照合し、断絶件数を検出する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.71 INT-DOC-011 verifyProjectDocsRtm|INT-DOC-011]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 正本設計図書欠落または双方向RTM断絶時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.13 FN-DOC-012 verifyPbiBacklog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-012-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-012-IN02` | rtm_textパラメータ | 入力パラメータ `rtm_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-012-IN03` | defined_setsパラメータ | 入力パラメータ `defined_sets` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-012-OUT01` | 実行結果 | 返却値（`Tuple[List[str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.13.3 処理論理

1. 入力パラメータ（`repo_root`, `rtm_text`, `defined_sets`）を受け取り、PBI管理ディレクトリおよびPBIファイルの構文・トレーサビリティを検証する関数です。
2. YAML Frontmatterの必須キー（`pbi_id`, `type`, `status`, `priority`）および `related_issue_numbers`（整数配列書式 `[...]`、欠落・書式違反時は `[PBI-ISSUE-ERR]`）を検査し、全PBIおよび `docs/templates/tpl_98_pbi_template.md`（存在時）の `> 関連 GitHub Issue:` 引用ブロックの有無・非空内容・非空 `related_issue_numbers` との包含整合性（違反時は `[PBI-ISSUE-QUOTE-ERR]`）を検証する。さらに `todo/`・`in_progress/` の全PBIおよび `PBI-050` 以降の `done/` 全PBI（`PBI-002`〜`PBI-049` は経過措置として免除）に対し、`validatePlainExplanationSection`（`FN-AUT-145`）を呼び出して `## 0. 解説` と4項目・平易度を検証する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.72 INT-DOC-012 verifyPbiBacklog|INT-DOC-012]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| PBI管理構造またはAC形式不適合時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.14 FN-DOC-013 extractDeclaredFunctions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-013-IN01` | file_pathパラメータ | 入力パラメータ `file_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-013-OUT01` | 実行結果 | 返却値（`List[Tuple[str, int, Set[str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.14.3 処理論理

1. 入力パラメータ（`file_path`）を受け取り、extract_declared_functions の処理を実行する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.73 INT-DOC-013 extractDeclaredFunctions|INT-DOC-013]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ソースコードASTまたは宣言関数抽出失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.15 FN-DOC-014 verifyCodeTraceTags

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-014-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-014-IN02` | defined_setsパラメータ | 入力パラメータ `defined_sets` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-014-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.15.3 処理論理

1. 入力パラメータ（`repo_root`, `defined_sets`）を受け取り、実装ソースおよびテストコードから `@spec`・`@test` タグと宣言関数一覧を抽出する。
2. 順方向検査として、有効状態（`Deprecated` 除外）の全 `FN-*`・`INT-*` に対応するコード実装タグが存在するかを照合する（未実装時は `[TAG-UNIMPLEMENTED-FN]` または `[TAG-UNIMPLEMENTED-INT]` を記録）。
3. 逆方向検査として、全プロダクション宣言関数の直上コメントに有効な `@spec FN-* INT-*` タグが付与されているかを照合する（欠落時は `[TAG-UNDOCUMENTED-FN]` または `[TAG-UNDOCUMENTED-INT]` を記録）。
4. 処理結果を内部インターフェース [[02_internal_interface_specification#2.74 INT-DOC-014 verifyCodeTraceTags|INT-DOC-014]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 順方向未実装または逆方向未記載関数検出時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.16 FN-DOC-015 verifyDocSyntaxFiles

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-015-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-015-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.16.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、設計図書の記述構文検査器 (verify_doc_syntax.py) を呼び出して構文違反を集計する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.75 INT-DOC-015 verifyDocSyntaxFiles|INT-DOC-015]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 構文検査器不在または構文違反検出時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.17 FN-DOC-016 verifyAntigravityConfigs

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-016-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-016-OUT01` | 実行結果 | 返却値（`Tuple[List[str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.17.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、Antigravity 2.0 用のスキル (SKILL.md)・ルール・MCP設定の構文を検証する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.76 INT-DOC-016 verifyAntigravityConfigs|INT-DOC-016]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| スキル・ルール上限超過またはMCP設定不備時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.18 FN-DOC-017 verifyCustomFiles

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-017-IN01` | req_fileパラメータ | 入力パラメータ `req_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-017-IN02` | design_fileパラメータ | 入力パラメータ `design_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-017-IN03` | test_fileパラメータ | 入力パラメータ `test_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-017-IN04` | rtm_fileパラメータ | 入力パラメータ `rtm_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-017-OUT01` | 実行結果 | 返却値（`Tuple[List[str], Dict[str, int]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.18.3 処理論理

1. 入力パラメータ（`req_file`, `design_file`, `test_file`, `rtm_file`）を受け取り、カスタム指定されたファイル群に対するRTM検査を実行する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.77 INT-DOC-017 verifyCustomFiles|INT-DOC-017]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.18.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| カスタム指定RTM関連ファイル不整合時 | `ERR-NOT-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.19 FN-DOC-018 verifyRtmMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-018-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-018-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.19.3 処理論理

1. 入力パラメータ（`argv`）を受け取り、`all` モード時は `verifyProjectDocsRtm`・`verifyPbiBacklog`・`verifyCodeTraceTags`・`verifyDocSyntaxFiles`・`verifyAntigravityConfigs` に加えて `verifyExplanationDocuments`（`FN-DOC-020`）を実行し、全5種ひな型・日週報・存在時ドラフトの平易「解説」章を集計・報告する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.78 INT-DOC-018 verifyRtmMain|INT-DOC-018]] の仕様に沿って呼び出し元へ返却する。

#### 2.6.19.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| CLI引数不備またはトレーサビリティ違反検出時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.6.20 FN-DOC-020 verifyExplanationDocuments

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-020-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-020-OUT01` | 実行結果 | 違反メッセージリストと検査済み件数（`Tuple[List[str], int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.20.3 処理論理

1. `scripts/autonomous_dev_loop.py` から `validatePlainExplanationSection`（`FN-AUT-145`）を読み込み、5種ひな型（`docs/templates/tpl_98_pbi_template.md`, `.github/pull_request_template.md`, `docs/templates/tpl_95_issue_completion_comment.md`, `docs/templates/tpl_96_daily_report.md`, `docs/templates/tpl_97_weekly_report.md`）の存在確認と `is_template=True` 検査を行う。
2. `docs/reports/daily/*.md`（`daily-report`）、`docs/reports/weekly/*.md`（`weekly-report`）、および存在時は `docs/reports/pr_drafts/PR_issue_*.md`（`pr`）・`ISSUE_COMMENT_*.md`（`issue-comment`）を `is_template=False` で検査し、[[02_internal_interface_specification#2.221 INT-DOC-020 verifyExplanationDocuments|INT-DOC-020]] に沿って返却する。

#### 2.6.20.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ひな型不在・解説章違反・低水準実装詳細混入時 | `ERR-VAL-005` | エラーリストへ `[EXP-*]` を追加して呼び出し元へ通知する |

### 2.6.21 FN-DOC-027 loadScreenSpecSchema

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-027-IN01` | template_path | `tpl_07_screen_specification.md` のパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-027-OUT01` | スキーマ辞書 | 必須見出し・必須属性キー・寸法行・表ヘッダ列定義 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.21.3 処理論理

1. `docs/templates/tpl_07_screen_specification.md` をUTF-8で読み込み、第2章固定見出し（`2.1 画面遷移図`, `2.2 画面遷移定義`）と表ヘッダ列定義、`3.1 SCR-NNN` 配下のサブ見出しテンプレート（`3.x.1`, `3.x.1.1`, `3.x.1.2`, `3.x.2`, `3.x.3`, `3.x.4`）、属性表必須キー、寸法表必須行、各表ヘッダ列定義を動的抽出する。
2. 雛形自身の自己検証として、(a) `3.1.1.2` セクションに `MD_IMAGE_LINK_RE` で抽出した画像リンクがちょうど1件存在し `WIREFRAME_PLACEHOLDER_PATH`（`./assets/wireframes/scr-nnn.svg`）に完全一致すること、(b) `2.1` および `3.1.4` それぞれの範囲から `extract_mermaid_blocks`（`FN-DOC-032`）で単一かつ閉じられた Mermaid ブロックが1件だけ抽出され、先頭非空行が `STATE_DIAGRAM_HEADER`（`stateDiagram-v2`）に完全一致することを必須検証する。
3. 結果を [[02_internal_interface_specification#2.315 INT-DOC-027 loadScreenSpecSchema|INT-DOC-027]] の契約で返却する。

#### 2.6.21.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 雛形不在・UTF-8不正・スキーマ要素欠落時 | `ERR-NOT-001` | `[RULE-MISSING]` を報告して終了コード `2` で停止する |

### 2.6.22 FN-DOC-028 validateWireframeSvg

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-028-IN01` | screen_id | 親セクションの画面ID（`SCR-NNN`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-028-IN02` | svg_link | Markdown画像リンク文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-028-IN03` | spec_dir | 画面仕様書ファイルの親ディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-028-IN04` | forbidden_svg_tags | `03_documentation_standard.md` 第3.7節表から動的読込した静的SVG禁止要素名集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-028-OUT01` | 検証結果タプル | エラーリストとSVG内抽出済み `data-component-id` 集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.22.3 処理論理

1. 共通相対ディレクトリ定数 `WIREFRAME_REL_DIR`（`./assets/wireframes`）から期待リンク・基準ディレクトリ・候補パスを導出し、リンク文字列が厳密に `./assets/wireframes/scr-<nnn>.svg`（親 `SCR-NNN` の数字・小文字一致、`%2e%2e` や `..` 拒否）に一致するか検査し、シンボリックリンク解決後に基準ディレクトリ配下であることを `is_relative_to()` で確認する。
2. ファイル存在・サイズ境界（`1`〜`524,288` バイト）・UTF-8妥当性・XMLパース前の `<!DOCTYPE` / `<!ENTITY` 拒否・ホスト絶対パス拒否を検査する（ホスト絶対パス違反は他セキュリティ違反との一括報告のため早期リターンしない）。
3. XMLパース後にルート要素が `{http://www.w3.org/2000/svg}svg` または無名前空間 `svg` であることを確認し、必須引数 `forbidden_svg_tags`（`03_documentation_standard.md` 第3.7節から動的読込した9種）、`on*` 属性、外部 `href`/`xlink:href`、`<style>`/`style=` 内 `@import`・外部 `url(...)`、`javascript:`/`vbscript:`/`data:` URIを拒否する。
4. 全要素の `data-component-id` 属性値を収集し、空文字・規約正規表現 `^SCR-\d{3,4}-C\d{2}$` 不一致・同一SVG内重複を検出して [[02_internal_interface_specification#2.316 INT-DOC-028 validateWireframeSvg|INT-DOC-028]] の契約で返却する。

#### 2.6.22.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| リンク不正・ファイル不在・脱出 | `ERR-NOT-001` | `[SCR-SVG-MISSING]` を記録する |
| サイズ・DTD・XML不正・危険要素・URI・Q-09違反 | `ERR-VAL-001` | `[SCR-SVG-UNSAFE]` を記録する |
| 部品ID規約外・重複 | `ERR-VAL-001` | `[SCR-SVG-COMP-EXTRA]` を記録する |

### 2.6.23 FN-DOC-029 parseStateDiagramEdges

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-029-IN01` | mermaid_lines | Mermaidフェンス内の行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-029-OUT01` | エッジ集合と不正行 | `(遷移元ノード, 遷移先ノード, TRN-NNN)` 集合および不正エッジ一覧 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.23.3 処理論理

1. `mermaid_lines` の最初の非空行を探索し、非空行が存在しない（空ブロック）または `STATE_DIAGRAM_HEADER`（`stateDiagram-v2`）に完全一致しない場合は、後続行を走査せず単一の宣言不正メッセージ（`STATE_DIAGRAM_HEADER` 定数を含む）のみを不正行リストへ追加して早期リターンする。
2. 以降の `-->` 行を走査し、開始状態矢印（`[*] --> SCR_NNN` かつラベルなし）を除外する。
3. 終了状態ノード（`[*]`）を `END` へ正規化し、コロン後のラベル先頭にある `TRN-NNN` を抽出して `(src_node, dst_node, trn_id)` タプル集合を構築する。ラベル欠落または `SCR_NNN` 以外の不正ノードは不正行リストへ追加する。
4. 結果を [[02_internal_interface_specification#2.317 INT-DOC-029 parseStateDiagramEdges|INT-DOC-029]] の契約で返却する。

#### 2.6.23.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `TRN-NNN` ラベル欠落またはノード書式不正 | `ERR-VAL-001` | 呼び出し元で `[SCR-TRN-INVALID]` または `[SCR-TRN-EXTRA]` を記録する |

### 2.6.24 FN-DOC-030 checkScreenSpecification

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.24.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-030-IN01` | path | 画面仕様書ファイルのパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-030-IN02` | rel | `docs/` 基準の相対POSIXパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-030-IN03` | lines | 画面仕様書の全行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-030-IN04` | start | 本文開始行インデックス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-030-IN05` | schema | テンプレートスキーマ辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-030-IN06` | forbidden_svg_tags | `03_documentation_standard.md` 第3.7節表から動的読込した静的SVG禁止要素名集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.24.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-030-OUT01` | 検査結果タプル | エラーリストおよび画面ID集合・遷移先集合情報辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.24.3 処理論理

1. `doc_type == "detail_design"` かつ `id == "DOC-DD-007"` の図書のみを対象とする（`TPL-DD-007` テンプレート自身は誤爆防止のため除外する）。
2. `schema` に基づき第2章固定見出し・表ヘッダ列・廃止見出し `配置図` 不在・`【TBD】` 不在・`SCR-NNN` 1件以上を検証する。
3. 各 `SCR-NNN` パートで必須サブ見出し、属性表必須キー、寸法表必須行、画面部品表/表示状態表ヘッダ、`validateWireframeSvg`（`forbidden_svg_tags` 引数必須）によるSVG安全性と部品ID双方向一致を検証する。ただし `svg_errs` に `SVG_FATAL_ERROR_CODES`（`[SCR-SVG-MISSING]`, `[SCR-SVG-UNSAFE]`）で開始する致命エラーが1件以上含まれる場合は、部品ID双方向比較をスキップして二次ノイズを抑止する。
4. `2.2 画面遷移定義` の各行について `TRN-NNN` 重複・単一画面/単一部品・定義済み `SCR-NNN`/終了先 `END`・所属 `SCR-NNN-Cnn` または閉じた予約語 `{SYSTEM, KEY:Escape, KEY:PageNext, OVERLAY}` を検証する。
5. `extract_mermaid_blocks`（`FN-DOC-032`）および `parseStateDiagramEdges` により、`2.1` 全体遷移図と全 `3.x.4` 画面別遷移図を4境界（ブロック0件は `[TPL-HEADING-MISSING]`、複数/未閉じ・異種フェンス終了は `[SCR-TRN-INVALID]` かつエッジ比較抑止、空ブロック/先頭宣言不正は `[SCR-TRN-INVALID]` かつ `[SCR-TRN-MISSING]`/`[SCR-TRN-EXTRA]` 連鎖抑止、正常 `stateDiagram-v2` は双方向タプル一致検証）で検査する。
6. 画面仕様書検査器の固有エラーコード体系（`[TPL-HEADING-MISSING]`, `[TPL-TABLE-MISMATCH]`, `[SCR-SVG-MISSING]`, `[SCR-SVG-UNSAFE]`, `[SCR-SVG-COMP-MISSING]`, `[SCR-SVG-COMP-EXTRA]`, `[SCR-TRN-INVALID]`, `[SCR-TRN-MISSING]`, `[SCR-TRN-EXTRA]`, `[DOC-READ-ERR]`, `[RULE-MISSING]`）に従い結果を [[02_internal_interface_specification#2.318 INT-DOC-030 checkScreenSpecification|INT-DOC-030]] の契約で返却する。

#### 2.6.24.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 見出し/必須項目/Mermaidフェンス欠落・廃止見出し残存・`【TBD】` 残存・画面0件 | `ERR-VAL-001` | `[TPL-HEADING-MISSING]`（終了コード `1`） |
| 表ヘッダ列名・列順不一致 | `ERR-VAL-001` | `[TPL-TABLE-MISMATCH]`（終了コード `1`） |
| SVG欠落・別画面リンク・パス脱出 | `ERR-NOT-001` | `[SCR-SVG-MISSING]`（終了コード `1`） |
| SVG安全性・サイズ・DTD・Q-09違反 | `ERR-VAL-001` | `[SCR-SVG-UNSAFE]`（終了コード `1`） |
| SVG内 `data-component-id` 欠落・余剰/規約外/重複 | `ERR-VAL-001` | `[SCR-SVG-COMP-MISSING]` / `[SCR-SVG-COMP-EXTRA]`（終了コード `1`） |
| 遷移定義の重複・混在・未定義ID・不正予約語 | `ERR-VAL-001` | `[SCR-TRN-INVALID]`（終了コード `1`） |
| 遷移図エッジ欠落・余剰/逆向き/誤遷移先 | `ERR-VAL-001` | `[SCR-TRN-MISSING]` / `[SCR-TRN-EXTRA]`（終了コード `1`） |
| 図書UTF-8不正・`OSError` 読込不能 | `ERR-SYS-001` | `[DOC-READ-ERR]`（終了コード `1`） |
| 入力ディレクトリまたは規約図書・雛形不在 | `ERR-NOT-001` | `[RULE-MISSING]`（終了コード `2`） |

### 2.6.25 FN-DOC-031 checkGuiScreenCrossRef

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.25.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-031-IN01` | repo_root | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-031-IN02` | screen_info | 画面仕様書から抽出した画面ID集合・遷移ペア集合 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.25.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-031-OUT01` | エラー一覧 | 実GUI実装との乖離違反メッセージリスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.25.3 処理論理

1. `repo_root / "gui" / "index.html"` および `repo_root / "gui" / "app.js"` の両方が存在する場合のみ実行する（`gui/` 不在の一時テストディレクトリではスキップする）。
2. `gui/index.html` の `data-screen-id="SCR-NNN"` がすべて画面仕様書定義済み `SCR-NNN` に含まれることを検証する。
3. `strip_js_comments`（`FN-DOC-033`）で `gui/app.js` からコメントおよび `scr-nnn` 以外の文字列リテラルを除去（`keep_only_screen_literals=True`）し、`openDrawer("scr-nnn")` 単一経路が示す遷移先画面がすべて画面仕様書 `2.2` の遷移先に含まれることを検証する（`openRawTelemetryDrawer` 固有判定は廃止、`HC-86-01` 案A）。
4. 結果を [[02_internal_interface_specification#2.319 INT-DOC-031 checkGuiScreenCrossRef|INT-DOC-031]] の契約で返却する。

#### 2.6.25.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GUI内 `data-screen-id` が画面仕様書に未定義 | `ERR-VAL-001` | `[SCR-TRN-INVALID]`（終了コード `1`） |
| `gui/app.js` の遷移先画面が `2.2` に欠落 | `ERR-VAL-001` | `[SCR-TRN-MISSING]`（終了コード `1`） |
| GUIファイルUTF-8不正・読込不能 | `ERR-SYS-001` | `[DOC-READ-ERR]`（終了コード `1`） |

### 2.6.26 FN-DOC-032 extractMermaidBlocks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.26.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-032-IN01` | lines | 対象図書の全行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-032-IN02` | start | 走査開始行インデックス（含む） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-032-IN03` | end | 走査終了行インデックス（含まない） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.26.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-032-OUT01` | 抽出結果タプル | Mermaidブロック本文行リスト一覧とフェンス異常フラグ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.26.3 処理論理

1. 開始・終了フェンス（```` ``` ```` または `~~~`、長さ3以上）を走査し、通常フェンス内の見出し誤認や `mermaid` 以外のコードブロックをスキップする。
2. 開始フェンスが `mermaid` 言語指定を持つ場合、同一文字かつ開始以上の長さを持つ終了フェンスが現れるまでを1ブロックとして収集する。
3. 範囲終端までに終了フェンスが閉じられない場合、または異種フェンスが混在した場合は異常フラグを `True` として [[02_internal_interface_specification#2.320 INT-DOC-032 extractMermaidBlocks|INT-DOC-032]] の契約で返却する。

#### 2.6.26.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未閉じフェンス・異種フェンス混在 | `ERR-VAL-001` | 異常フラグ `True` を返却し呼び出し元で `[RULE-MISSING]` または `[SCR-TRN-INVALID]` を報告する |

### 2.6.27 FN-DOC-033 stripJsComments

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.27.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-033-IN01` | js_text | JavaScriptソース本文文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-033-IN02` | keep_only_screen_literals | 遷移先抽出向けに画面ID以外の文字列リテラルを空リテラル化するかどうかのフラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.27.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-033-OUT01` | コメント除去済み文字列 | コメント箇所のみ空白置換したJavaScriptソース文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.27.3 処理論理

1. 1文字ずつ字句走査し、単一行コメント（`//...`）とブロックコメント（`/*...*/`）のみを空白へ置換する（改行は維持する）。
2. 文字列リテラル（`'...'`, `"..."`, `` `...` ``、バックスラッシュエスケープ対応、単一/二重引用符は改行で強制リセット）および直前トークンから判定した正規表現リテラル（`/.../flags`、文字クラス `[...]` 内 `/` 対応・改行リセット対応）を保護し、URL内 `//` や正規表現内クォートで破綻しないようにする。`keep_only_screen_literals=True` 時は、`scr-nnn` 形式以外の文字列リテラルを空リテラルへ置換して文字列内 `openDrawer(...)` 誤検知を防ぐ。
3. 結果を [[02_internal_interface_specification#2.321 INT-DOC-033 stripJsComments|INT-DOC-033]] の契約で返却する。

#### 2.6.27.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| なし（未閉じ文字列/正規表現は改行で安全リセットする） | なし | 安全に走査を継続して結果を返却する |

### 2.6.28 FN-DOC-034 checkHeadingBlankLines

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.6 PRG-DOC-001 設計図書構文検査器|PRG-DOC-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.6.28.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-034-IN01` | lines | 対象Markdownファイルの行リスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-034-IN02` | start | Frontmatter終了直後の本文開始行インデックス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-034-IN03` | flags | フェンスドコードブロック内を示すboolリスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-DOC-034-IN04` | rel | エラーメッセージ出力用の相対パス文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.28.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-DOC-034-OUT01` | 違反エラー一覧 | `[HDG-BLANKLINE]` 違反メッセージ文字列のリスト（違反0件時は空リスト） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.6.28.3 処理論理

1. `start` から `len(lines) - 1` まで本文行を走査し、`flags[idx]` が `True`（フェンスドコードブロック内）の行を除外する。
2. ATX見出し行（`^(#{1,6}) (.*)$`）を検知した場合、直後から続く連続空行数 `blank_count` および次の非空行位置 `next_idx` を数える。
3. `next_idx >= len(lines)`（見出し後に非空行がないEOFケース）の場合は違反としない。
4. `blank_count != 1`（空行0行または2行以上）の場合、`[HDG-BLANKLINE] {rel}:{idx+1} 見出し直後は空行を厳密に1行にしてください（現在 {blank_count} 行）。` を違反一覧へ追加する。
5. `check_file()`（`FN-DOC-007`）から `doc_standard:` 保有37図書に対して呼び出すとともに、`check_docs()`（`FN-DOC-001`）から運用テンプレート `docs/templates/tpl_87*.md`〜`tpl_98*.md`（12ファイル）に対しても本関数のみを単独適用する（Frontmatter・章番号・固定第1章規則は非適用）。

#### 2.6.28.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 見出し直後の空行数が0行または2行以上（EOF除外） | `ERR-VAL-001` | `[HDG-BLANKLINE]` を記録し、終了コード `1` で終了する |

## 2.7 PRG-AUT-001 自律開発オーケストレーター

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール|MOD-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/autonomous_dev_loop.py` |
| 所属モジュール | `MOD-AUT-001` |

### 2.7.1 FN-AUT-001 selectNextPriorityIssue

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-001-IN01` | Issue候補配列 | 未対応Issueおよび優先度ラベル・依存関係情報の配列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-001-OUT01` | 最優先Issue情報 | 選定されたIssue番号、規約準拠ブランチ名、優先度スコア | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.1.3 処理論理

1. 入力された未対応Issue配列から、未完了の別Issueによってブロックされている（`blocked_by` が空でない）項目を除外する。
2. メンテナー指示による優先度オーバーライドが存在する場合は最優先スコアを付与する。
3. ラベル優先度（`priority:high` > `bugfix` > `feature` > `enhancement`）およびIssue番号昇順でソートする。
4. 先頭のIssueを選定し、`{type}/antigravity-2.0/issue-{number}/{slug}` 形式の規約準拠ブランチ名を導出して返却する。

#### 2.7.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 着手可能なIssueが0件 | `ERR-NOT-002` | 着手可能タスクなしとして空結果を返し正常待機する |

### 2.7.2 FN-AUT-002 evaluateStageAToBGate

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-002-IN01` | PBIファイルパス | 審査対象のPBIドラフトパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `FN-AUT-002-IN02` | エージェント識別子ペア | 起票エージェントIDおよび審査エージェントID | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

#### 2.7.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-002-OUT01` | ゲート審査結果 | 判定結果（`PASS` / `REJECT` / `ESCALATE`）、違反リスト、および未承認仮定一覧（`unapproved_assumptions`） | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

#### 2.7.2.3 処理論理

1. 起票エージェントID（`drafter_agent_id`）と審査エージェントID（`reviewer_agent_id`）を比較し、同一または空である場合は自己承認違反として直ちに `REJECT`（`ERR-VAL-005`）を返す。
2. PBIファイルのYAML Frontmatter必須キー（`related_issue_numbers` 含む、整数配列書式違反時は `[PBI-FM-ISSUE]` を記録）、`> 関連 GitHub Issue:` 引用ブロックの有無・非空内容・非空 `related_issue_numbers` との包含整合性（欠落・空内容・不整合時は `[PBI-ISSUE-QUOTE]` を記録）、および5章構造（`### 2.1 やること (In Scope)`, `### 2.2 やらないこと (Out of Scope)` 含む）を検査し、さらに `validatePlainExplanationSection`（`FN-AUT-145`）を呼び出して `## 0. 解説` と4項目・非空・平易度を検証する。
3. 受け入れ基準（AC）がすべて `Given` / `When` / `Then` を含み、かつ禁止曖昧語を含まないことを検査する。
4. 個人実名、ホスト絶対パス、およびハングル文字コード（`U+AC00`〜`U+D7A3`）の混入がないことを検査する。
5. 未解決の仮定マーカー（`【仮定: ASM-`）が残存しメンテナー未承認の場合は `ESCALATE`、構文・AC違反がある場合は `REJECT`、全基準適合時は `PASS` を返す。

#### 2.7.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 同一エージェントによる自己審査 | `ERR-VAL-005` | 審査結果を `REJECT` としStage Bへの移行を遮断する |

### 2.7.3 FN-AUT-003 applyMaintainerFeedback

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-003-IN01` | 日報またはコメント文字列 | メンテナー指示コメントを含むテキスト（および任意 `current_state`, `source_id`, `now_jst`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

#### 2.7.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-003-OUT01` | 反映済み状態辞書 | 承認済みID、差し戻しID、優先度リスト、スタック指示・解消済みHC状態を持つ状態オブジェクト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.3.3 処理論理

1. 入力テキストからフェンスコードブロック（`` ```...``` ``）および複数行を含むHTMLコメント（`<!-- ... -->`）を除去し、さらに閉じタグ欠落コメント行（行頭 `<!--`）とMarkdown引用説明行（行頭 `>`）を行単位で除外した上でインラインコードスパン（`` `...` ``）を除去する。
2. 前処理済みテキストから `[APPROVE: <ID>]`、`[REJECT: <ID>]`、`[PRIORITY: <Issueリスト>]`、さらに `[RESTACK]`（または `[RESTACK: #xx]`）、`[DROP: <Issueまたはブランチリスト>]`、`[RESOLVE: <HC_IDリスト>]` ディレクティブを正規表現で抽出する。
3. `[APPROVE: ...]`・`[REJECT: ...]`・`[DROP: ...]`・`[RESOLVE: ...]` で抽出した各IDトークンのうち、プレースホルダ書式（`HC-xx-01` のような連番付きプレースホルダや `^[A-Za-z]+-[xXnN]{2,}(?:-\d+)?$`・`^#?[xX]{2,}$`）を除外し、有効な確定IDのみを状態辞書（`approved_ids`, `rejected_ids`, `priority_order`, `restack_requests`, `drop_stack_targets`, `resolved_hc_ids`, および任意 `source_id` 付きの `pending_stack_directives`）へ重複なく反映する。
4. `[APPROVE: HC-xxx]` または `[RESOLVE: <HC_ID>]` を受理した時点で `FN-AUT-197`（`resolve_human_checks_in_state`、`now_jst` 伝播・`conflict` 安全スキップ）を即時実行して `human_check_items[].status` および `local_stack[].resolved_human_checks` を整合解消し、さらに `FN-AUT-198`（`reconcile_escalated_issues`）を実行して必要条件を満たした `escalated_issues` を即時解除する。

#### 2.7.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正フォーマットのタグ | `ERR-VAL-001` | 無効タグをスキップし既存状態を維持する |


### 2.7.4 FN-AUT-013 slugifyTitle

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-013-IN01` | titleパラメータ | 入力パラメータ `title` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-013-IN02` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-013-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.4.3 処理論理

1. 入力パラメータ（`title`, `issue_number`）を受け取り、スラッグ文字列を英小文字とハイフンのみのケバブケースへ正規化する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.79 INT-AUT-007 slugifyTitle|INT-AUT-007]] の仕様に沿って呼び出し元へ返却する。

#### 2.7.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| タイトル正規化不能時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.7.5 FN-AUT-014 verifyGithubIdentityGate

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-014-IN01` | actual_loginパラメータ | 入力パラメータ `actual_login` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-014-IN02` | actual_idパラメータ | 入力パラメータ `actual_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-014-IN03` | expected_loginパラメータ | 入力パラメータ `expected_login` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-014-IN04` | expected_idパラメータ | 入力パラメータ `expected_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-014-OUT01` | 実行結果 | 返却値（`Tuple[bool, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.5.3 処理論理

1. 入力パラメータ（`actual_login`, `actual_id`, `expected_login`, `expected_id`）を受け取り、事前アカウント検証ゲート（Pre-Execution Identity Gate）を検証する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.82 INT-AUT-008 verifyGithubIdentityGate|INT-AUT-008]] の仕様に沿って呼び出し元へ返却する。

#### 2.7.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GitHubアカウント期待値不一致または未認証時 | `ERR-VAL-005` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.7.6 FN-AUT-015 autonomousDevLoopMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-015-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-015-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.6.3 処理論理

1. 入力パラメータ（`argv`）を受け取り、`select-issue`・`review-gate`・`apply-feedback`・`validate-doc`・`run-daemon`・`serve-gui`・`publish-stack`・`restack-stack`・`drop-stack-branch`・`resolve-stack-review` のサブコマンドをディスパッチする。`validate-doc` では `--doc-type`・`--file`・`--template` を受け取り `validateDocumentFile`（`FN-AUT-146`）を実行してJSON結果を出力する。`publish-stack` / `restack-stack` / `drop-stack-branch` / `resolve-stack-review` は状態ファイルを読み書きして `FN-AUT-172`〜`FN-AUT-175` を呼び出し、検証違反時は終了コード `2`（`ERR-VAL-006` / `ERR-ENV-005`）、成功時は JSON 結果を返して終了コード `0` を返す。`run-daemon` サブコマンドにおいて `--state-json` が省略された場合は `load_autonomous_config(repo_root)` から `daemon.state_file_path` を取得し、`resolve_configured_repo_path`（`FN-AUT-111`）で安全解決した状態ファイルパスを渡し、`runMasterOrchestratorDaemon`（`FN-AUT-007`）送出の `(ValueError, RuntimeError)`（`[ERR-VAL-006]` / `[ERR-VAL-007]` 二重起動拒否）を捕捉して標準エラー出力へ表示し終了コード `2` で終了する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.83 INT-AUT-009 autonomousDevLoopMain|INT-AUT-009]] の仕様に沿って呼び出し元へ返却する。

#### 2.7.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| サブコマンド実行失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` | ValueErrorを送出してリポジトリ外書き込みを遮断する |

### 2.7.7 FN-AUT-145 validatePlainExplanationSection

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-145-IN01` | contentパラメータ | 検査対象のMarkdown全文 | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `FN-AUT-145-IN02` | doc_typeパラメータ | 文書種別（`pbi` / `pr` / `issue-comment` / `daily-report` / `weekly-report`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-145-IN03` | is_templateパラメータ | テンプレート検査フラグ（既定 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-145-OUT01` | 違反メッセージリスト | エラーコード付き違反一覧（`List[str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.7.3 処理論理

1. `doc_type` に応じて期待見出し（`pbi`/`pr`/`daily-report`/`weekly-report` は `## 0. 解説`、`issue-comment` は `## 1. 解説`）を検索し、未存在時は `[EXP-SEC-MISSING]` を返却する。
2. 期待見出しから次の `## ` レベル見出し（または末尾）までの解説領域を切り出し、必須4項目（`### 背景`, `### 作業内容`, `### 未対応時の影響・実害`, `### 実施による効果`）の有無を検査し、欠落項目ごとに `[EXP-ITEM-MISSING]` を記録する。テンプレート時も解説領域内のホスト絶対パス（`[Q-09-PATH]`）とハングル文字（`[Q-09-CHAR]`）を検査する。
3. 実文書（`is_template=False`）の場合は、各項目配下からHTMLコメントとガイド引用行（`>`開始行）を除いた有効本文を抽出し、未置換プレースホルダ（`{{...}}` / `【TBD】` / `【未記入】` → `[EXP-PLACEHOLDER]`）、実質文字数0件の空欄（`[EXP-ITEM-EMPTY]`）、低水準実装詳細（フェンスドコードブロック、関数呼出記法 `name()`、ソースファイルパス、`引数`・`関数の引数`・`メソッドの引数`・`戻り値`・`コールバック`・`ミューテーション`・`スタックトレース`・`例外クラス`・`正規表現`・`JSON-RPC`・`stdout`・`stderr`・`AST`・`Zod` の低水準実装語 → `[EXP-TOO-TECHNICAL]`、ただし `Issue #48`/`PBI-050`/`REQ-*` 等の管理IDは許容）、および禁止曖昧語（`[EXP-FORBIDDEN-WORD]`）を検証して [[02_internal_interface_specification#2.222 INT-AUT-145 validatePlainExplanationSection|INT-AUT-145]] に沿って返却する。

#### 2.7.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未対応 `doc_type` 指定時 | `ERR-VAL-006` | `[ERR-VAL-006]` を違反リストへ返却する |
| 解説章・4項目・平易度基準違反時 | `ERR-VAL-005` | `[EXP-*]` エラーコード付き違反一覧を返却する |

### 2.7.8 FN-AUT-146 validateDocumentFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-146-IN01` | file_pathパラメータ | 検査対象ファイルパス | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |
| `FN-AUT-146-IN02` | doc_typeパラメータ | 文書種別 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-146-IN03` | is_templateパラメータ | テンプレート検査フラグ（既定 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-146-OUT01` | 検証結果辞書 | `decision`・`doc_type`・`violations`・`file` を含む辞書（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2.8 DAT-TYP-008 StageGateReviewResult|DAT-TYP-008]] |

#### 2.7.8.3 処理論理

1. `doc_type` の妥当性と `file_path` の実在を確認し、存在時はUTF-8で本文を読み込む。
2. `validatePlainExplanationSection`（`FN-AUT-145`）および全文Q-09（ホスト絶対パス・ハングル文字）検査を実行する。さらに `doc_type == "issue-comment"` かつ `is_template == False` の場合は、本文全体（`## 1. 解説` 以外の `## 2.`〜`## 6.` を含む、コードブロック・HTMLコメントを除外しない単純な実出力）に残存する未置換 `{{[A-Z0-9_]+}}` プレースホルダも `[EXP-PLACEHOLDER]` として検出する（既存の `daily-report` に含まれる `【未記入】` 互換は維持する）。違反0件なら `decision="PASS"`、1件以上なら `decision="FAIL"` として [[02_internal_interface_specification#2.223 INT-AUT-146 validateDocumentFile|INT-AUT-146]] に沿って返却する。

#### 2.7.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象ファイル不在時 | `ERR-NOT-002` | `[ERR-NOT-002]` 違反付きの `FAIL` 辞書を返却する |
| 未対応 `doc_type` 指定時 | `ERR-VAL-006` | `[ERR-VAL-006]` 違反付きの `FAIL` 辞書を返却する |

### 2.7.9 FN-AUT-148 parseIndependentReviewOutput

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-148-IN01` | raw_textパラメータ | 独立AIレビュアー出力テキスト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-148-IN02` | review_phaseパラメータ | 審査工程（既定 `stage_a_to_b`＝観点 `1..6`、`stage_b_final`＝観点 `1..7`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-148-OUT01` | 構造化レビュー結果 | 判定・6観点表・4区分指摘配列・違反メッセージ配列を含む辞書 | 必須 | [[06_data_structure_specification#2.22 DAT-TYP-022 IndependentReviewResult|DAT-TYP-022]] |

#### 2.7.9.3 処理論理

1. `raw_text` から ```json ... ``` コードブロック（複数時は最後または有効なJSONオブジェクト）または生JSONオブジェクトを抽出してパースする。空文字またはJSON解析不能時は `decision="REJECT"` と `[ERR-VAL-008]` 違反を返す。
2. `checklist` が審査工程の必須観点（`stage_a_to_b` は `perspective_id` `1`〜`6`、`stage_b_final` は `1`〜`7`）をすべて網羅しているか検証し、各観点の `evidence` が空または定型句のみ（`問題なし`, `異常なし`, `OK`, `LGTM`, `確認済み`, `-`, `N/A`）で具体的なファイルパス・箇所参照・記述を欠く場合は一言通過禁止違反（`[ERR-VAL-008]`）を記録する。
3. `must_items`、`human_check_items`（各要素に `topic`, `options`, `recommendation`, `impact_if_undecided` の4点セット必須）、`should_items`、`nits_items` を検証し、違反または `must_items` 1件以上の場合は `decision="REJECT"`、違反0件・`must_items` 0件で `human_check_items` 1件以上の場合は `decision="ESCALATE"`、すべてクリア時は `decision="PASS"` を [[02_internal_interface_specification#2.225 INT-AUT-148 parseIndependentReviewOutput|INT-AUT-148]] に沿って返却する。

#### 2.7.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| JSON解析不能・必須観点（6または7）欠落・定型句のみ一言通過・4点セット欠落時 | `ERR-VAL-008` | フェイルクローズとして `decision="REJECT"` と `[ERR-VAL-008]` 違反リストを返却する |
### 2.7.10 FN-AUT-149 registerHumanCheckItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-149-IN01` | curr_state / parsed_review / issue_number / pbi_id | 状態辞書・解析済みレビュー結果・対象Issue番号・PBI識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-149-OUT01` | エスカレーション要約配列 | 登録（または既登録）した `HC-{issue}-{seq}: {論点}` 文字列配列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.10.3 処理論理

1. `curr_state["human_check_items"]` から既存管理ID集合を取得する。
2. `parsed_review["human_check_items"]` を1件ずつ走査し、`id` が `HC-` 接頭辞でない場合は `HC-{issue_number}-{seq:02d}` を採番する。
3. 既存IDと重複しない場合のみ `topic`, `options`（配列化）, `recommendation`, `impact_if_undecided`, `status: "pending"` を持つレコードを追記し、要約文 `{管理ID}: {論点}` を返却配列へ追加する。Stage A→B と Stage B 最終の双方から共通利用する。

#### 2.7.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `human_check_items` 要素が辞書でない場合 | なし | 当該要素をスキップして処理を継続する |

### 2.7.11 FN-AUT-150 evaluateIndependentReviewResult

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-150-IN01` | review_res / review_phase | ワーカー実行結果辞書と審査工程識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-150-IN02` | curr_state / issue_number / pbi_id / drafter_role / reviewer_role | 状態辞書・対象・起票（実装）ロール・審査ロール | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-150-OUT01` | ゲート判定辞書 | `pbi_id`, `drafter_agent_id`, `reviewer_agent_id`, `decision`, `violations`, `escalations`, `independent_review` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.11.3 処理論理

1. `review_res["returncode"]` が非ゼロの場合は `[ERR-VAL-008]` 違反を持つ `decision="REJECT"` を返す（CLI未導入 `cli_missing`/`127` の隔離は呼び出し元が先に判定する）。
2. ゼロ終了の場合は `parseIndependentReviewOutput`（`FN-AUT-148`）へ `review_phase` を渡して解析する。
3. 解析結果が `REJECT` の場合は違反と `must_items` を `[MUST] ...` 形式へ結合した `violations` を持つ `REJECT` 辞書を返す。
4. `ESCALATE` の場合は `registerHumanCheckItems`（`FN-AUT-149`）で `human_check_items` を登録し、`escalations` を持つ `ESCALATE` 辞書を返す。
5. `PASS` の場合は解析結果を `independent_review` として添付した `PASS` 辞書を返す。Stage A→B（`review_ai`）と Stage B 最終（`stage_b_review`）で共通利用する。

#### 2.7.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 非ゼロ終了・解析不能・必須観点欠落・一言通過・4点セット欠落時 | `ERR-VAL-008` | `decision="REJECT"` とし違反リストを返却する |

### 2.7.12 FN-AUT-151 buildIndependentReviewPrompt

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-151-IN01` | review_phase | 審査工程識別子（`stage_a_to_b` / `stage_b_final`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-151-OUT01` | プロンプト文字列 | 独立審査ロール指示文（`{reviewer_role}`・`{pbi_path}`・`{issue_number}`・`{pbi_id}` のみを含む） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.7.12.3 処理論理

1. `stage_a_to_b` の場合は `tpl_94_independent_review.md` の Stage A→B 6観点チェックリストと4区分基準で精査し JSON ブロックのみを出力する指示文を返す（PBI-051 の `review_ai` 文言と同一）。
2. `stage_b_final` の場合は Stage B 最終7観点チェックリスト・4区分基準で精査し、`review_phase` が `stage_b_final` の JSON ブロックのみを出力する指示文を返す。
3. いずれも外部由来の `{issue_title}` を含めない（Q-09）。4プロバイダの `review_ai` / `stage_b_review` テンプレートはこの関数を共通利用して生成する。

#### 2.7.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未知の `review_phase` 指定時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.7.13 FN-AUT-194 recalculateStackHeadAndIndices

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-194-IN01` | state辞書 | `local_stack` および `stack_head_branch` を含む状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-194-OUT01` | 再計算済み状態辞書 | `stack_index`・`parent_issue_number`・`base_branch`・`status`・`stack_head_branch` を整合更新した状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.13.3 処理論理

1. `autonomous_daemon.py` からの循環インポートを防ぐため、`autonomous_dev_loop.py` へ配置した単一コアとして `local_stack[]` の層順指標・親子関係・先頭 `ready_to_publish` / 後続 `waiting_parent`（`needs_review` / `conflict` は保持）および `stack_head_branch` を再計算する。`autonomous_daemon.py` 側は本関数を再エクスポート・委譲利用する。

#### 2.7.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `local_stack` 非リストまたは非辞書要素混入 | `ERR-VAL-001` | 例外を送出せず不正要素を安全に無視して空または有効要素のみで再計算する |

### 2.7.14 FN-AUT-195 getPendingHumanChecks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-195-IN01` | state辞書 | `human_check_items`・`local_stack`・`approved_ids`・`resolved_hc_ids` を含む状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-195-OUT01` | 未解消HC一覧 | 統合・重複排除・承認/解消除外済みの `HUMAN-CHECK` 辞書配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F09]] |

#### 2.7.14.3 処理論理

1. `human_check_items` および `local_stack[].human_checks`（欠損 `issue_number`/`pbi_id` を親スタックから補完）を走査し、`status` が `"pending"` または空で、`id` が `approved_ids | resolved_hc_ids` のいずれにも含まれない項目を `id`（空時は `f"{issue_number}:{topic}"`）で重複排除して返却する。`build_dashboard_snapshot`・`generate_reports.py`・`get_live_pending_decisions` のすべてが本関数を SSOT として参照する。

#### 2.7.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 非辞書要素・空ID・非整数 `issue_number` | `ERR-VAL-001` | 例外を送出せず安全に無視して有効項目のみ返却する |

### 2.7.15 FN-AUT-196 getLivePendingDecisions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-196-IN01` | state辞書 | `daemon_state.json` 相当の状態辞書（日報Markdownは一切参照しない） | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-196-OUT01` | ライブ未決案件一覧 | ユニークID基準の未決一覧（`id`, `kind`, `issue_number`, `pbi_id`, `topic`） | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F03]] |

#### 2.7.15.3 処理論理

1. 以下の3ソースを順に収集し `id` で重複排除して返す: (1) `FN-AUT-195` 由来の未解消 `HUMAN-CHECK`（`kind="human_check"`）、(2) `pending_escalations` 内で `reason_type in ("assumption", "mixed")` の `required_ids` のうち `ASM-` 接頭辞かつ `approved_ids` 未登録（`kind="assumption"`）、(3) `pending_pbi_approvals` 内で `not approved` かつ `pbi_id`/`issue_number`/`#issue_number` が `approved_ids` 未登録で `pending_escalations[key].reason_type != "non_releasable"`（`kind="pbi_approval"`）。
2. `generate_reports.py` セクション2では上記と同一基準で `ASM-NNN` を重複排除出力し、未承認 `pending_pbi_approvals` 行も併記して日報表示とライブ未決 SSOT を完全一致させる。

#### 2.7.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 欠損キー・不正型・非辞書要素 | `ERR-VAL-001` | 例外を送出せず安全に無視し空配列または有効項目のみ返却する |

### 2.7.16 FN-AUT-197 resolveHumanChecksInState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-197-IN01` | state / target_ids / issue_number / resolution_note / now_jst / raise_on_conflict | 解消対象状態辞書、ID集合（省略時は `approved_ids \| resolved_hc_ids`）、任意Issue限定、メモ、基準JST時刻、`conflict` 時例外送出フラグ | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-197-OUT01` | 解消結果辞書 | `resolved_count`, `resolved_ids`, `skipped_conflict_issues`, `entry`, `new_entry_status` を含む辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.16.3 処理論理

1. `local_stack[].resolved_human_checks` 既存IDおよび対象 `target_ids` を収集し、トップレベル `human_check_items` の一致項目を `status="resolved"`・`resolved_at_jst` 常時付与で更新する。
2. `local_stack[]` の一致エントリを走査し、`status == "conflict"` 時は `raise_on_conflict=True`（直接 `FN-AUT-172` / `FN-AUT-182` API・CLI 呼出）なら `ValueError` 送出、`False`（`FN-AUT-003` 一括同期）なら安全スキップする。`needs_review` かつ残存 `human_checks` 0件時のみ `stack_index==0`→`"ready_to_publish"` / それ以外→`"waiting_parent"` へ遷移し、`needs_review` 以外のステータスは破壊しない。
3. 完了後に `resolved_hc_ids`・`approved_ids`（解消対象ID）を重複排除ソート同期し、`FN-AUT-194` を実行する。

#### 2.7.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `raise_on_conflict=True` かつ対象エントリ `status == "conflict"` | `ERR-VAL-006` | `ValueError` を送出し直接 API / CLI の拒否契約を維持する |

### 2.7.17 FN-AUT-198 reconcileEscalatedIssues

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.7 PRG-AUT-001 自律開発オーケストレーター|PRG-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.7.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-198-IN01` | state辞書 | `escalated_issues`・`pending_escalations`・`pending_pbi_approvals`・`human_check_items`・`local_stack`・隔離履歴を含む状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.7.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-198-OUT01` | 解除済みIssue番号リスト | `escalated_issues` から安全解除された整数Issue番号リスト | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F02]] |

#### 2.7.17.3 処理論理

1. `escalated_issues` 内の各Issue番号に対し `pending_escalations` を**最優先評価**する: (1) `pending_escalations` 登録あり時は `reason_type in ("assumption", "human_check", "mixed")` かつ `required_ids` 非空かつ全IDが `approved_ids | resolved_hc_ids` に含まれ、かつ当該Issueの未解消HC（`FN-AUT-195` ベース）が0件の場合のみ解除し `pending_escalations` から `pop` する（`"non_releasable"` または未解消ID残存時は即保持）。
2. (2) `pending_escalations` 未登録かつ `pending_pbi_approvals` 登録あり時は、`pbi_id`/`issue_number`/`#issue_number` が `approved_ids` に含まれる場合のみ `approved=True` 更新の上で解除する。
3. (3) 双方未登録の後方互換経路では、当該Issueに紐づく `human_check_items` が1件以上存在し未解消HC 0件かつ `stage_b_review_results`・`worker_history`・`escalated_stack_branches` の最新終了/退避ステータスがいずれの非対象隔離コード（10種）にも該当しない場合のみ解除する。

#### 2.7.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 非整数Issue番号・非辞書要素・未知 `reason_type` | `ERR-VAL-001` | フェイルクローズで保留を維持し例外を送出しない |

## 2.8 PRG-AUT-002 日報・週報テンプレート生成ツール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール|MOD-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/generate_reports.py` |
| 所属モジュール | `MOD-AUT-001` |

### 2.8.1 FN-AUT-004 generateDailyAndWeeklyReports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-004-IN01` | スケジュール・実行日時パラメータ | 実行モード（日報3回枠：`07:30`, `11:50`, `18:00` / 週報枠：水曜 `16:00`）および任意 `state_dict` | 必須 | [[06_data_structure_specification#2.9 DAT-TYP-009 ReportScheduleConfig|DAT-TYP-009]] |

#### 2.8.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-004-OUT01` | 生成ファイルパス配列 | 出力された日報および週報のファイルパスリスト | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

#### 2.8.1.3 処理論理

1. 設定ファイル（`scripts/autonomous_config.json`）から日報スケジュール（`07:30`, `11:50`, `18:00` JST）および週報スケジュール（`WED` `16:00` JST）を読み込む。
2. 日報生成時は `daily_report.template_path`（既定 `docs/templates/tpl_96_daily_report.md`）および `daily_report.output_dir`（既定 `docs/reports/daily`）を `resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決して読み込み、`SCHEDULE_TIME_JST` は `resolveDailySlot` が返却する `norm_time`（`slot_mapping` 一致時は入力時刻、`16:00` 等のフォールバック時は `"18:00"`）、`MAINTAINER_FEEDBACK` 既定値は `UNFILLED_MARKER_TOKEN`（`"【未記入】"`）を使用する。`custom_context` に `escalation_rows` が未指定の場合は `state_dict`（未指定時は `daemon.state_file_path` を `FN-AUT-111` で安全解決して読込、ファイル不在時は空状態フォールバック）から `human_check_items`（`status == "pending"`）および `local_stack[].human_checks[]` の未解消項目を `id` 基準で統合重複排除・`approved_ids` 除外した上でQ-09サニタイズと表保護（`|`→`/`・改行除去）を行い、日報セクション2の6列表（状態列 `"要判断（承認待ち）"`）へ出力する。さらに `buildLocalStackDailyRows`（`FN-AUT-176`）を呼び出して `LOCAL_STACK_ROWS` を生成し、`## 0. 解説` 4項目・バックログ状態・Stage A→B独立審査結果・品質ゲート実測値とともに `<output_dir>/YYYY-MM-DD_{morning|midday|evening}.md` に出力し、`generated_files` へ `repo_root.resolve()` 基準の相対POSIXパスを格納する。
3. 指定日時が水曜日 `16:00`（または明示的な週報生成指定時）の場合は、`report_mode == "auto"` 時は `weekly_report.also_emit_daily_report`（既定 `true`）を尊重して付随日報の生成有無を制御した上で（`report_mode == "both"` は明示指定として両方生成）、`weekly_report.template_path`（既定 `docs/templates/tpl_97_weekly_report.md`）および `weekly_report.output_dir`（既定 `docs/reports/weekly`）を `FN-AUT-111` で安全解決して読み込み、`## 0. 解説` 4項目の平易文を含めて `<output_dir>/YYYY-Wnn_weekly_report.md` に出力する。戻り値辞書には `daily_slot`・`daily_slot_code`・`daily_schedule_time_jst`・`daily_report_id`（日報非生成時は `None`）を含めて呼び出し元でのスロット丸め二重実装を防止する。

#### 2.8.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 正本テンプレート不在 | `ERR-NOT-002` | エラーメッセージを出力し終了コード1で終了する |
| テンプレートまたは出力先設定パスがNUL文字・絶対パス・リポジトリ外脱出を含む場合 | `ERR-VAL-006` | `ValueError` を送出してテンプレート読込およびファイル生成を遮断する |


### 2.8.2 FN-AUT-016 collectBacklogSummary

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-016-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-016-OUT01` | 実行結果 | 返却値（`Dict[str, List[Dict[str, str]]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.2.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、バックログディレクトリ（todo / in_progress / done）からPBI情報を収集する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.84 INT-AUT-012 collectBacklogSummary|INT-AUT-012]] の仕様に沿って呼び出し元へ返却する。

#### 2.8.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| バックログディレクトリ走査失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.8.3 FN-AUT-017 renderTemplateText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-017-IN01` | template_textパラメータ | 入力パラメータ `template_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-017-IN02` | replacementsパラメータ | 入力パラメータ `replacements` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-017-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.3.3 処理論理

1. 入力パラメータ（`template_text`, `replacements`）を受け取り、テンプレート文字列内の {{KEY}} プレースホルダを辞書値で置換する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.85 INT-AUT-013 renderTemplateText|INT-AUT-013]] の仕様に沿って呼び出し元へ返却する。

#### 2.8.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| テンプレート置換処理異常時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.8.4 FN-AUT-018 resolveDailySlot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-018-IN01` | time_jstパラメータ | 入力パラメータ `time_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-018-IN02` | configパラメータ | 入力パラメータ `config` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-018-OUT01` | 実行結果 | 返却値（`Tuple[str, str, str, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.4.3 処理論理

1. `time_jst` が非文字列または空文字の場合は `ValueError("[ERR-VAL-006] 不正なスケジュール時刻形式です")` を送出する。
2. `clean_time = time_jst.strip()` で `config["daily_report"]["slot_mapping"]`（カスタムキー含む）を照合し、一致エントリが辞書かつ必須キー（`slot`, `code`, `label`）が非空文字列であることを検証した上で `(slot, code, label, clean_time)` を返す（型・必須キー欠落時は `ValueError("[ERR-VAL-006] ...")` を送出）。
3. `slot_mapping` に未登録の場合は `^(\d{1,2}):(\d{2})$` および `0 <= hour <= 23`・`0 <= minute <= 59` を検証し、不正形式・範囲外は `ValueError("[ERR-VAL-006] ...")` を送出する。有効時刻は `<10` → `("morning", "AM", "朝刊", "07:30")`、`<15` → `("midday", "MD", "昼刊", "11:50")`、`>=15` → `("evening", "PM", "夕刊", "18:00")` へ解決し、[[02_internal_interface_specification#2.86 INT-AUT-014 resolveDailySlot|INT-AUT-014]] に沿って返却する。

#### 2.8.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 非文字列・空文字・不正時刻形式・範囲外時刻・不正 `slot_mapping` エントリ | `ERR-VAL-006` | `ValueError` を送出してサイレント誤解決を遮断する |

### 2.8.5 FN-AUT-019 generateReportsMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-019-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-019-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.5.3 処理論理

1. 入力パラメータ（`argv`）を受け取り、CLIエントリポイント関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.87 INT-AUT-015 generateReportsMain|INT-AUT-015]] の仕様に沿って呼び出し元へ返却する。

#### 2.8.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| レポート生成失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.8.6 FN-AUT-176 buildLocalStackDailyRows

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-176-IN01` | repo_root / resolved_state / diff_runner | リポジトリルート、状態辞書、任意のテスト注入用差分計測関数 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.8.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-176-OUT01` | ローカルスタック一覧行文字列 | `LOCAL_STACK_ROWS` 用8列表Markdown文字列 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006-F05]] |

#### 2.8.6.3 処理論理

1. 循環インポート防止のため `autonomous_daemon.py` はインポートせず、`sandbox_monitor.mask_sensitive_text()` と標準ライブラリ `subprocess.run(..., shell=False)` を用いる。
2. `resolved_state['local_stack']` が空の場合は中立行 `| なし | - | - | 待機中スタックなし | - | - | - | 公開待機なし |`（GUI検知語非含有）を返却する。
3. 各エントリを層順（`Layer {idx+1}`）で走査し、`base ← head`、`git diff --numstat <base_ref>..<head_ref>` 集計（例: `3 files (+45 / -12)`。事前 `diff_stat` 優先、`.git` 不在・参照不能時は `"取得不可"`）、`dod_summary`（未指定時 `"PASS"`）、`stage_b_review_summary`（欠損/空時は `"未実施 / -"`）、および4値公開可否ラベル（`READY TO SQUASH` / `WAITING (Layer 1 反映待ち)` / `NEEDS REVIEW (要確認解消待ち)` / `CONFLICT (競合解消待ち)`）を組み立て、全動的セルへQ-09サニタイズと `|`→`/`・改行除去を適用して [[02_internal_interface_specification#2.253 INT-AUT-176 buildLocalStackDailyRows|INT-AUT-176]] に沿って返す。

#### 2.8.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `.git` 不在・参照不能SHA・`git diff` 失敗時 | `ERR-ENV-005` | 例外を送出せず `"取得不可"` へ安全フォールバックして日報生成を継続する |

### 2.8.7 FN-AUT-189 getUnfilledFeedbackMarker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-189-IN01` | report_type | レポート種別（`'daily'` / `'weekly'`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006-F02]] |

#### 2.8.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-189-OUT01` | unfilled_marker | 正規未記入マーカー行文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.7.3 処理論理

1. `REPORT_FEEDBACK_LABELS` から `report_type` に対応するラベルを取得し、`f"- **{label}:** {UNFILLED_MARKER_TOKEN}"` を返す（[[02_internal_interface_specification#2.266 INT-AUT-189 getUnfilledFeedbackMarker|INT-AUT-189]]）。

#### 2.8.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未知の `report_type` | `ERR-VAL-006` | `ValueError` を送出してサイレント誤判定を防止する |

### 2.8.8 FN-AUT-190 getFilledFeedbackMarker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-190-IN01` | report_type | レポート種別（`'daily'` / `'weekly'`） | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006-F02]] |

#### 2.8.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-190-OUT01` | filled_marker | GUI記録済みラベル行文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.8.3 処理論理

1. `REPORT_FEEDBACK_LABELS` から `report_type` に対応するラベルを取得し、`f"- **{label}:** GUI経由で記録済み"` を返す（[[02_internal_interface_specification#2.267 INT-AUT-190 getFilledFeedbackMarker|INT-AUT-190]]）。

#### 2.8.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未知の `report_type` | `ERR-VAL-006` | `ValueError` を送出してサイレント誤判定を防止する |

### 2.8.9 FN-AUT-191 findFeedbackSectionSpan

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-191-IN01` | raw_text | レポートMarkdown全文 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

#### 2.8.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-191-OUT01` | span | 文字オフセット `(start, end)` または `None` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.9.3 処理論理

1. `raw_text` を改行保持（`splitlines(keepends=True)`）で走査し、コードフェンス（```` ``` ````）とHTMLコメント（`<!-- ... -->`）の外側にある行頭一致のコメント記入欄見出し（`^##\s+(?:5\.\s*メンテナーコメント記入欄|6\.\s*メンテナー・マネジメントコメント記入欄)`）を探す。
2. 見出し行末尾の文字オフセット `start` から、後続のコードフェンス・HTMLコメント外の `^##\s+` 見出し直前（不在時は末尾）の文字オフセット `end` を `(start, end)` として返す（見出し不在時は `None`、[[02_internal_interface_specification#2.268 INT-AUT-191 findFeedbackSectionSpan|INT-AUT-191]]）。

#### 2.8.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| なし（見出し不在・空文字時は `None`） | — | 安全に `None` を返却する |

### 2.8.10 FN-AUT-192 extractFeedbackSection

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-192-IN01` | raw_text | レポートMarkdown全文 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

#### 2.8.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-192-OUT01` | feedback_body | コメント・引用ガイド行除外済みのコメント記入欄実本文 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.10.3 処理論理

1. `findFeedbackSectionSpan(raw_text)` で得たセクション範囲に対し、コードフェンス（```` ```...``` ````）・HTMLコメント（`<!-- ... -->`、閉じタグ欠落行含む）・Markdown引用ガイド行（`line.lstrip().startswith(">")`、`tpl_97_weekly_report.md` L59 等）を除外した本文を返す（[[02_internal_interface_specification#2.269 INT-AUT-192 extractFeedbackSection|INT-AUT-192]]）。

#### 2.8.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| なし（見出し不在・空文字時は `""`） | — | 安全に空文字列を返却する |

### 2.8.11 FN-AUT-193 reportHasReply

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.8 PRG-AUT-002 日報・週報テンプレート生成ツール|PRG-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.8.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-193-IN01` | raw_text / report_type | レポートMarkdown全文およびレポート種別 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

#### 2.8.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-193-OUT01` | has_reply | 返答あり判定真偽値 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.8.11.3 処理論理

1. `getUnfilledFeedbackMarker(report_type)` で種別妥当性を検証した上で、`extractFeedbackSection(raw_text)` を取得する。
2. セクション内に `"GUI返答"` を含む行が存在する場合、または全種別の未記入マーカー行・空ラベル行（`f"- **{label}:**"`）のいずれにも `.strip()` 完全一致しない非空行が存在する場合に `True` を返す（[[02_internal_interface_specification#2.270 INT-AUT-193 reportHasReply|INT-AUT-193]]）。

#### 2.8.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未知の `report_type` | `ERR-VAL-006` | `ValueError` を送出してサイレント誤判定を防止する |
## 2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール|MOD-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/autonomous_daemon.py` |
| 所属モジュール | `MOD-AUT-001` |

### 2.9.1 FN-AUT-005 checkAndEmitScheduledReports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-005-IN01` | 基準日時・状態データ | JST現在日時、リポジトリルート、および発行済みスロット記録を持つ状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-005-OUT01` | 生成レポート結果 | 当該チェックで新規生成されたレポートファイル一覧および更新後の発行済み記録 | 必須 | [[05_file_format_specification#2.6 DAT-FIL-006 AutonomousReportMarkdownFile|DAT-FIL-006]] |

#### 2.9.1.3 処理論理

1. JST現在時刻（`HH:MM`）および日付（`YYYY-MM-DD`）・曜日を取得する。
2. 設定ファイルの日報スケジュール（`07:30`, `11:50`, `18:00`）、日報出力先 `daily_dir`（`resolveConfiguredRepoPath`）、および週報スケジュール（水曜 `16:00`, `also_emit_daily_report`）を取得する。
3. 日報各枠について、`slot_key = f"{date_str}_{sched_time}_daily"` が未発行でも、`resolveDailySlot(sched_time, config)` で得た既存パスが `resolve().is_relative_to(daily_dir)` 境界内で存在し `reportHasReply(existing_text, "daily")` が `True` の場合は上書きせず `emitted_set.add(slot_key)` のみ行ってスキップする。それ以外は `generate_daily_and_weekly_reports` を呼び出して `slot_key` を登録する。
4. 水曜 `16:00` 等の週報枠到達・`weekly_key` 未発行時は、`resolveDailySlot(weekly_time, config)` から正規付随キー `paired_daily_key = f"{date_str}_{paired_norm_time}_daily"` を導出する。`not also_emit_daily`、`paired_daily_key in emitted_set`、または境界内既存ファイルが `reportHasReply(..., "daily") == True` のいずれかなら `effective_mode = "weekly"` で週報のみ生成し（既返答ファイル存在時は `paired_daily_key` も補完登録）、そうでなければ `effective_mode = "both"` で生成して返却 `daily_schedule_time_jst` 由来の正規キー（フォールバック `paired_daily_key`）と `weekly_key` の双方を `emitted_reports` へ記録する。

#### 2.9.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| レポートテンプレート不在 | `ERR-NOT-002` | エラーをログ記録しデーモンループを停止せず次処理へ進む |

### 2.9.2 FN-AUT-006 executeStatelessWorkerStage

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-006-IN01` | 工程・ワーカー実行設定 | 実行対象工程（`stage_a` / `review_gate` / `review_ai` / `stage_b` / `stage_b1_req`〜`stage_b6_rtm` / `stage_b_review`）、対象Issue情報、エージェントロールID、任意 `drafter_role`、任意 `handoff_path`、任意 `repo_id`、および `stage_key_override` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-006-OUT01` | ワーカー実行結果 | 独立ワーカーセッションの終了コード、生成PBIパス、および標準出力ログ | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.2.3 処理論理

1. カスタムワーカーランナー（`worker_runner`）が注入されていない場合、明示引数・`AUTONOMOUS_AGENT_PROVIDER` が未指定かつ対象工程が標準9工程に対応するときは `resolve_stage_agent_config(repo_root, target_wf_stage, repo_id=repo_id)` で工程別プロバイダ・モデル・思考レベル・`execution_mode` を解決し（汎用 `stage_b` は従来どおり対象リポジトリ／先頭有効リポジトリ既定値フォールバック）、`worker_cmd_template` が未渡し（`None`）の場合は解決済みプロバイダに対応する `worker_commands`（または `execution_mode == "http"` 直接送信）を選択する。
2. コマンドテンプレート内の `{cli_bin}` プレースホルダまたは先頭コマンドに対して `resolve_agent_cli_executable` を実行し、環境変数オーバーライド、システム `PATH`、またはOS別の標準インストール先から実行ファイルパスを検証・解決する。
3. 本番実行モード（`allow_builtin_fallback=False` が既定値）において、コマンドテンプレートが未設定または対象CLIバイナリがホスト上に存在しない場合は、空の成功（`returncode: 0`）や内蔵スタブPBI生成へフォールバックせず、終了コード `127` とCLI導入案内メッセージを返却する。
4. CLIバイナリが存在する場合は `buildWorkerCliModelArgs`（`FN-AUT-120`）で展開前モデル・思考レベル検証（`ERR-VAL-006`）および `{model_args}`・`{thinking_args}`・`{local_model_name}`・`{model_name}`・`{thinking_level}` 生成を行い、`{cli_bin}`, `{issue_number}`, `{pbi_id}`, `{pbi_path}`, `{agent_role}`, `{drafter_role}`, `{reviewer_role}`, `{handoff_path}`, `{stage_key}`, `{context_window_tokens}` を展開し、`AUTONOMOUS_MODEL_NAME`・`AUTONOMOUS_THINKING_LEVEL`・`AUTONOMOUS_HANDOFF_PATH`・`AUTONOMOUS_STAGE_KEY`・`AUTONOMOUS_CONTEXT_WINDOW_TOKENS`・`AUTONOMOUS_REQUIRE_DOCKER_ISOLATION`・`AUTONOMOUS_ESCALATED_FROM` 環境変数を付与して新規サブプロセスまたはHTTP直接通信を独立セッションとして起動・待機する。通常外部サブプロセス起動時は `subprocess.Popen`（既存の `subprocess.run` 差し替え単体テスト互換維持）で起動直後の実子プロセス `proc.pid` を取得し、任意 `on_process_started(int(proc.pid))` コールバックを呼び出して `saveDaemonStateCheckpoint` へ `worker_pid` / `pid_kind="worker_subprocess"` を即時永続化した上で `proc.communicate()` により完了待機する（`on_process_started` 例外時も `proc.communicate()` を確実に実行してプロセスリークを防止）。返却辞書へ実使用 `agent_provider`, `model_name`, `thinking_level`, `stage_key`, `docker_delegated`, `worker_pid` を付与する。Windows環境での文字コード不一致障害を排除するためバイト列デコードし、冪等レジューム判定時は対象Issueとの厳密一致を強制する。
5. オフライン検証・テスト用に `allow_builtin_fallback=True`（`--simulate-workers`）が明示指定された場合のみ、決定論的シミュレーションワーカーを実行し、`stage_name == "review_ai"` 時は6観点、`stage_name == "stage_b_review"` 時は7観点（`review_phase="stage_b_final"`）の具体根拠付き `PASS` 構造化JSONを `stdout` として返却する。
6. 工程完了後にサブプロセスを終了させてコンテキストを完全に破棄し、実行結果（終了コード・出力パス・標準出力・標準エラー）を返却する。

#### 2.9.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| CLIバイナリ未導入またはワーカーコマンド未設定（本番モード） | `ERR-ENV-004` | 終了コード `127` と導入案内メッセージを返し、呼び出し元で空PR生成を阻止して保留隔離する |
| ワーカープロセス異常終了またはタイムアウト | `ERR-SYS-999` | 失敗ステータスとエラーログを返却し呼び出し元でリトライまたは保留遷移を行う |

### 2.9.3 FN-AUT-007 runMasterOrchestratorDaemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-007-IN01` | デーモン実行オプション | リポジトリルート、Issueリスト、状態ファイルパス、最大反復回数、スリープ間隔、CLIエージェントプロバイダ名、およびシミュレーション許可フラグ | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-007-OUT01` | デーモン稼働結果辞書 | 総サイクル数、完了Issue番号リスト、保留Issue番号リスト、発行レポート配列、および生成PRドラフト配列 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.3.3 処理論理

1. `SIGINT` および `SIGTERM` シグナルハンドラを登録し、選択されたCLIエージェントプロバイダ（既定値 `antigravity`）・モデル名・思考レベル（`validateProviderModelAndThinking` で検証）およびバイナリ有無をプリフライト検査して起動バナーへ出力した上で常駐ループ（`while not stop_requested`）を開始する。
2. `checkAndEmitScheduledReports`（`FN-AUT-005`）を実行し、定時レポート（日報3回・水曜週報）の到達スロットがあれば即時生成する。
3. `docs/reports/daily/` 配下の日報ファイルを走査し、`apply_maintainer_feedback`（`FN-AUT-003`）によりメンテナーの非同期指示タグを状態データへ反映する。
4. `--issues-json` が未指定の場合は GitHub REST API（`/repos/{owner}/{repo}/issues?state=open`）を自動照会して Open Issue 一覧を取得し（Pull Request を除外し本文から依存関係を抽出）、同時並行Issue上限（デフォルト `max_concurrent_issues = 1`）を確認した上で、完了済み（`completed_issues`）およびエスカレーション保留中（`escalated_issues`）を除いた未対応Issueから `select_next_priority_issue`（`FN-AUT-001`）で最優先Issueを1件選定する。
5. 最優先Issueに対して `allocatePbiIdForIssue`（`FN-AUT-104`）でPBI IDを解決し、工程遷移ごとに `saveDaemonStateCheckpoint`（`FN-AUT-106`）で `daemon_state.json` へチェックポイント保存を行いながら、設定ファイルから解決した `stage_a` ワーカーコマンドテンプレートを渡して `executeStatelessWorkerStage`（`FN-AUT-006`）を起動する。ワーカーが非ゼロ終了した場合（CLI未導入 `127` 含む）または対象Issueへ厳密一致するPBIが生成されなかった場合はゲート審査へ進まず、リトライまたは `STAGE_A_FAILED_SKIPPED` として `escalated_issues` に隔離する。Stage A が正常終了した場合は起票者（`ROLE-PM`）とは異なる独立審査者（`ROLE-ARCH`）で `evaluate_stage_a_to_b_gate`（`FN-AUT-002`）を実行し、静的検査が `PASS` かつ `multi_agent_gate.enable_ai_stage_a_review == True`（かつ任意引数 `ai_review_runner` 指定または `worker_runner is None`）の場合は `executeStatelessWorkerStage(stage_name="review_ai", drafter_role=drafter_role, ...)` で独立AI多観点レビューを実行し、`parseIndependentReviewOutput`（`FN-AUT-148`）で判定する（`cli_missing`/`127` 時は即 `CLI_AGENT_MISSING_SKIPPED` 隔離、非ゼロ終了時は `ERR-VAL-008` `REJECT`）。
6. 審査結果が `REJECT`（`MUST` 1件以上または `ERR-VAL-008`）の場合は前回の `violations`/`must_items` 要約を `issue_info["review_feedback"]` へ格納して最大リトライ回数（2回）まで Stage A を再実行し、超過時は `escalated_issues` に記録して次Issueへ遷移する。審査結果が `ESCALATE`（`HUMAN-CHECK` 1件以上または未承認 `ASM-NNN`）時は `human_check_items`（`HC-{issue_number}-{seq:02d}`）を状態辞書へ保存し、`active_sessions` と `in_progress_issues` をクリア保存した上で次サイクルで別Issueへ自動遷移する。
7. 審査結果が `PASS` の場合は、設定ファイルから解決した `stage_b` ワーカーコマンドテンプレートを渡して Stage B ワーカーを新規セッションで起動し（PBI は `in_progress/` の `status: testing` のまま完了させる）、本番モード時は `verifyStageBCompletion`（`FN-AUT-105`）で対象Issue専用PBI（`in_progress/` または `done/`）と成果物差分を確認して空完了を遮断した上で、設定ファイルの `dod_commands`（ビルド・テスト・`verify_rtm.py`）を実行する。
7a. DoD 合格後（`verify_github_identity_gate` の前）、`multi_agent_gate.enable_ai_stage_b_review == True`（かつ任意引数 `ai_review_runner` 指定または `worker_runner is None`）の場合は `executeStatelessWorkerStage(stage_name="stage_b_review", agent_role=stage_b_reviewer_role, ...)` で Stage A→B の `reviewer_role` とは別の審査ロール（既定 `ROLE-QA`）による独立レビューを実行し、`evaluateIndependentReviewResult`（`FN-AUT-150`）で判定する。`REJECT` で再実装回数が `max_stage_b_review_retry`（既定2）未満の場合は前回違反を `review_feedback` へ格納して Step 6（Stage B）・`verifyStageBCompletion`・DoD を再実行して再審査し、超過時は `STAGE_B_REVIEW_REJECTED_SKIPPED`、`ESCALATE` 時は `registerHumanCheckItems`（`FN-AUT-149`）登録のうえ `STAGE_B_REVIEW_ESCALATED`、`cli_missing`/`127` 時は `CLI_AGENT_MISSING_SKIPPED` として保留隔離する。審査結果サマリー（判定・`MUST`/`HUMAN-CHECK`/`SHOULD`/`NITS` 件数・要点）は `worker_history` の `stage="stage_b_review"` 要素へ記録する。
7b. 審査 `PASS`（または無効化時）かつ `verify_github_identity_gate` 合格後に `finalizePbiToDone`（`FN-AUT-152`）で PBI を `done/` へ移動する。
8. DoD 合格時は `.github/pull_request_template.md` 準拠のPRドラフトを生成して当該Issueを `completed_issues` に記録し、停止せず次の未対応Issueのサイクルへ遷移する。
9. `state_json_path` 不在時は例外なく空状態辞書から `normalize_daemon_state({})` で初期化し、初回保存時に親ディレクトリを含めて原子的生成する。また `state_json_path` 未指定時の `stop_signal_path` 解決も `daemon.state_file_path` 設定親ディレクトリ基準で行う。
10. 起動時の状態読込・正規化直後（`while` ループ開始前）に `recoverStaleActiveSessions`（`FN-AUT-142`, `trigger="startup"`）を呼び出し、終了済みPID・不正PIDの孤立セッションと紐づく `in_progress_issues` を自動回収・原子的保存し、テスト注入用の任意引数 `pid_alive_fn` を各サイクルへも伝播する。また起動直後に `max_concurrent_issues` が `None` の場合は `cfg["daemon"]["max_concurrent_issues"]` を正本参照し、`validateBranchStrategyAndConcurrency`（`FN-AUT-167`）および設定内 `repositories[]` に対する `validateRepositoriesConcurrencyPolicy`（`FN-AUT-178`）で `daemon.branch_strategy` と単体・全有効リポジトリ合算並行上限（`1〜10`）の整合を検証する。
11. 設定検証と `stop_signal_path` 解決の直後に共通SSOT関数 `resolveDaemonPidLockPath`（`FN-AUT-185`）および `acquireDaemonPidLock`（`FN-AUT-187`）を呼び出し、`daemon.pid.json` へ自PID・`managed_by_gui: False`・`execution_mode`・`options`（`simulate_workers`, `branch_strategy` 含む）を登録する（別生存PID存在時は `RuntimeError [ERR-VAL-007]` を送出して既存ロック非破壊で停止、GUI先行登録による自己PID一致時は既存 `managed_by_gui: True` メタデータを維持して続行）。常駐ループ全体を `try ... finally` で保護し、終了時に `releaseDaemonPidLock`（`FN-AUT-188`）で自己PID一致時のみロックおよび停止シグナルファイルを解放する。

#### 2.9.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 同一エージェントによる自己審査またはアカウント不一致 | `ERR-VAL-005` | Stage B移行またはPR発行を遮断し保留リストへ記録して次Issueへ進む |
| 別プロセスの稼働中デーモンロックが存在する二重起動時 | `ERR-VAL-007` | 既存 `daemon.pid.json` を破壊せず `RuntimeError` を送出する |
| DoD検証失敗 | `ERR-SYS-999` | PR発行を行わず失敗理由を状態ファイルに記録して次Issueへ進む |


### 2.9.4 FN-AUT-020 emitDaemonLog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-020-IN01` | messageパラメータ | 入力パラメータ `message` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-020-IN02` | verboseパラメータ | 入力パラメータ `verbose` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-020-IN03` | now_jstパラメータ | 入力パラメータ `now_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-020-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.4.3 処理論理

1. 入力パラメータ（`message`, `verbose`, `now_jst`）を受け取り、コンソール（PowerShell等）へリアルタイム進捗ログを即時フラッシュ出力する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.88 INT-AUT-016 emitDaemonLog|INT-AUT-016]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 標準エラー出力失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.5 FN-AUT-021 isRunningInContainer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.9.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-021-OUT01` | 実行結果 | 返却値（`bool` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.5.3 処理論理

1. 入力パラメータ（なし）を受け取り、現在のプロセスがDockerコンテナ内部で実行されているかを判定する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.89 INT-AUT-017 isRunningInContainer|INT-AUT-017]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| コンテナ環境判定例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.6 FN-AUT-022 normalizeDaemonState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-022-IN01` | raw_stateパラメータ | 入力パラメータ `raw_state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-022-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.6.3 処理論理

1. 入力パラメータ（`raw_state`）を受け取り、デーモン状態辞書を初期値（`human_check_items: []`, `pending_pbi_approvals: {}`, `local_stack: []`, `stack_head_branch: ""`, `escalated_stack_branches: []`, `published_stack_history: []`, `processed_stack_directives: []`, `pending_stack_directives: []`, `restack_requests: []`, `drop_stack_targets: []`, `resolved_hc_ids: []` を含む）付きで正規化する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.90 INT-AUT-018 normalizeDaemonState|INT-AUT-018]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態辞書型変換失敗時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.7 FN-AUT-023 getDefaultAgentProviders

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.9.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-023-OUT01` | 実行結果 | 返却値（`Dict[str, Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.7.3 処理論理

1. 入力パラメータ（なし）を受け取り、全組み込み非カスタム7プロバイダ（`antigravity`, `hermes`, `pi`, `llama-server`, `claude-code`, `github-copilot`, `local-llm`）および `custom` プロバイダの定義辞書を構築する。各非カスタムプロバイダの `worker_commands` には従来の `stage_a`, `review_gate`, `review_ai`, `stage_b`, `stage_b_review` に加えて分割工程 `stage_b1_req`〜`stage_b6_rtm`（`{handoff_path}`, `{context_window_tokens}`, 7区分コミット、V字モデル同時編集、PBI `in_progress/testing` 完了指示含む）を定義し、`scripts/autonomous_config.json` と完全一致させる。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.91 INT-AUT-019 getDefaultAgentProviders|INT-AUT-019]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 既定プロバイダ辞書生成失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.8 FN-AUT-024 loadAutonomousConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-024-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-024-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.8.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、`scripts/autonomous_config.json` が存在する場合はUTF-8で読み込んでJSONパースした辞書を返却する。ファイル不在時は `get_default_agent_providers()` を用いたフォールバック辞書を構築し、`multi_agent_gate.enable_ai_stage_a_review: True`、`enable_ai_stage_b_review: True`、`max_stage_b_review_retry: 2`、`stage_b_reviewer_role: "ROLE-QA"`、`daemon.branch_strategy: "local_stacked"`、`daemon.sync_origin_main: True`、およびトップレベル `daemon.worker_commands` を空辞書 `{}`（ユーザーカスタム上書き専用）として生成する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.92 INT-AUT-020 loadAutonomousConfig|INT-AUT-020]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設定JSON構文エラー時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.9 FN-AUT-025 getOsStandardCliPaths

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-025-IN01` | provider_nameパラメータ | 入力パラメータ `provider_name` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-025-OUT01` | 実行結果 | 返却値（`List[Path]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.9.3 処理論理

1. 入力パラメータ（`provider_name`）を受け取り、OS別の標準インストールディレクトリから指定プロバイダのCLI実行ファイルを探索する内部補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.93 INT-AUT-021 getOsStandardCliPaths|INT-AUT-021]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 標準実行パス一覧構築失敗時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.10 FN-AUT-026 resolveAgentCliExecutable

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-026-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-026-IN02` | agent_providerパラメータ | 入力パラメータ `agent_provider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-026-IN03` | which_fnパラメータ | 入力パラメータ `which_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-026-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.10.3 処理論理

1. 入力パラメータ（`repo_root`, `agent_provider`, `which_fn`）を受け取り、指定されたCLIエージェントプロバイダの実行バイナリパスを解決・検証する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.94 INT-AUT-022 resolveAgentCliExecutable|INT-AUT-022]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| CLIバイナリ未検出時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.11 FN-AUT-027 resolveAgyExecutable

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-027-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-027-IN02` | which_fnパラメータ | 入力パラメータ `which_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-027-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.11.3 処理論理

1. 入力パラメータ（`repo_root`, `which_fn`）を受け取り、後方互換およびAntigravity特化呼び出し用のエイリアス補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.95 INT-AUT-023 resolveAgyExecutable|INT-AUT-023]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| agyバイナリ未検出時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.12 FN-AUT-028 resolveWorkerCommandTemplates

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-028-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-028-IN02` | agent_providerパラメータ | 入力パラメータ `agent_provider` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-028-OUT01` | 実行結果 | 返却値（`Dict[str, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.12.3 処理論理

1. 入力パラメータ（`repo_root`, `agent_provider`）を受け取り、`load_autonomous_config` と `get_default_agent_providers` をマージして対象プロバイダ固有定義（`provider_cmds`）およびトップレベル `daemon.worker_commands`（`top_cmds`）を抽出する。
2. `active_provider != cfg_default_provider` かつ `provider_cmds` が非空の場合は `top_cmds` をベースに `provider_cmds` を上書きしてプロバイダ固有定義を優先する。
3. `active_provider == cfg_default_provider` または `provider_cmds` が空（`custom` プロバイダ）の場合は `provider_cmds` をベースに `top_cmds`（ユーザーカスタム上書き）を上書きして返却する。既定時は `top_cmds` が `{}` のためプロバイダ別定義がそのまま展開され、部分指定時は未指定キー（`review_gate`）が `provider_cmds` から補完される。なお、全4組み込みプロバイダの `stage_b` テンプレートは `[B1-Req]`=総合・`[B2-Arch]`=結合・`[B3-Detail]`=単体のV字モデル同時編集指示を含む形でJSON/Python間を完全同期する。
4. 処理結果を内部インターフェース [[02_internal_interface_specification#2.96 INT-AUT-024 resolveWorkerCommandTemplates|INT-AUT-024]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| コマンドテンプレート未設定時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.13 FN-AUT-029 pbiMatchesIssue

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-029-IN01` | pbi_fileパラメータ | 入力パラメータ `pbi_file` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-029-IN02` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-029-IN03` | require_explicit_matchパラメータ | 厳密一致モードフラグ（既定値 `False`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-029-OUT01` | 実行結果 | 返却値（`bool` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.13.3 処理論理

1. `extractPbiIssueNumbers`（`FN-AUT-103`）を用いて 3 段階優先順位（YAML Frontmatter `related_issue_numbers` → `> 関連 GitHub Issue:` 引用ブロック → 本文明示参照）で対象PBIの関連Issue番号集合と抽出元を取得する。
2. `frontmatter` または `header` の場合は対象 `issue_number` が抽出集合に含まれる場合のみ `True` を返却し、`body` の場合は抽出集合が空かつ `require_explicit_match=True` なら `False`（汎用PBI除外）を返却する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.97 INT-AUT-025 pbiMatchesIssue|INT-AUT-025]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| PBIファイル読込不能時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.14 FN-AUT-030 discoverGeneratedPbiPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-030-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-030-IN02` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-030-IN03` | explicit_pathパラメータ | 入力パラメータ `explicit_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-030-IN04` | issue_numberパラメータ | 入力パラメータ `issue_number` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-030-OUT01` | 実行結果 | 返却値（`Optional[Path]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.14.3 処理論理

1. 入力パラメータ（`repo_root`, `pbi_id`, `explicit_path`, `issue_number`）を受け取り、Stage A/B ワーカー実行後にリポジトリ内（todo / in_progress / done）に生成されたPBIファイルを探索する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.98 INT-AUT-026 discoverGeneratedPbiPath|INT-AUT-026]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象PBI探索不能時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.15 FN-AUT-031 decodeSubprocessOutput

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-031-IN01` | raw_bytesパラメータ | 入力パラメータ `raw_bytes` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-031-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.15.3 処理論理

1. 入力パラメータ（`raw_bytes`）を受け取り、サブプロセスの標準出力・標準エラー出力バイト列をUTF-8およびシステムロケール（CP932等）に対応して安全に文字列化する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.99 INT-AUT-027 decodeSubprocessOutput|INT-AUT-027]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 出力バイト列デコード不能時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.16 FN-AUT-032 runConfiguredDodCommands

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-032-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-032-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-032-IN03` | dod_commandsパラメータ | 入力パラメータ `dod_commands` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-032-OUT01` | 実行結果 | 返却値（`Tuple[bool, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.16.3 処理論理

1. 入力パラメータ（`repo_root`, `issue_info`, `dod_commands`）を受け取り、設定ファイル（autonomous_config.json）の dod_commands を順次実行してDoD合否を判定する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.100 INT-AUT-028 runConfiguredDodCommands|INT-AUT-028]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| DoD検証コマンド非ゼロ終了時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.17 FN-AUT-033 resolveGithubToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-033-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-033-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.17.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、環境変数または .env ファイルからGitHub認証トークンを解決する内部補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.101 INT-AUT-029 resolveGithubToken|INT-AUT-029]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 認証トークン未設定時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.18 FN-AUT-034 parseBlockedByFromBody

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-034-IN01` | body_textパラメータ | 入力パラメータ `body_text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-034-OUT01` | 実行結果 | 返却値（`List[int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.18.3 処理論理

1. 入力パラメータ（`body_text`）を受け取り、Issue本文からブロック元Issue番号（Blocked by #xx / Depends on #xx）を抽出する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.102 INT-AUT-030 parseBlockedByFromBody|INT-AUT-030]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.18.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 依存関係テキスト解析異常時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.19 FN-AUT-035 fetchOpenIssuesFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-035-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-035-IN02` | github_repoパラメータ | 入力パラメータ `github_repo` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-035-IN03` | timeout_secパラメータ | 入力パラメータ `timeout_sec` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-035-IN04` | urlopen_fnパラメータ | 入力パラメータ `urlopen_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-035-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.19.3 処理論理

1. 入力パラメータ（`repo_root`, `github_repo`, `timeout_sec`, `urlopen_fn`）を受け取り、GitHub REST API から対象リポジトリの Open Issue 一覧を自動取得する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.103 INT-AUT-031 fetchOpenIssuesFromGithub|INT-AUT-031]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.19.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GitHub API通信失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.20 FN-AUT-036 scanAndApplyDailyFeedbacks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-036-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-036-IN02` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-036-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.20.3 処理論理

1. 入力パラメータ（`repo_root`, `state`）を受け取り、`load_autonomous_config(repo_root)` から `daily_report.output_dir`（既定 `docs/reports/daily`）および `weekly_report.output_dir`（既定 `docs/reports/weekly`）を取得し、`resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決したディレクトリ配下のメンテナー指示コメントを各レポートファイル識別子（`source_id`）付きで `apply_maintainer_feedback` へ渡して定期スキャンし状態へ反映する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.105 INT-AUT-032 scanAndApplyDailyFeedbacks|INT-AUT-032]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.20.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 日週報ディレクトリ走査例外時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| 設定 `output_dir` がNUL文字・絶対パス・リポジトリ外脱出を含む場合 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外走査を遮断する |

### 2.9.21 FN-AUT-037 defaultStageADrafter

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-037-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-037-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-037-IN03` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-037-OUT01` | 実行結果 | 返却値（`Path` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.21.3 処理論理

1. 入力パラメータ（`repo_root`, `issue_info`, `pbi_id`）を受け取り、シミュレーション・テスト明示指定時（`allow_builtin_fallback=True`）のみ使用する `## 0. 解説`（4項目・管理職向け平易文）付きStage A起票補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.106 INT-AUT-033 defaultStageADrafter|INT-AUT-033]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.21.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| シミュレーションPBI生成失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.22 FN-AUT-038 generatePrDraftFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-038-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-038-IN02` | issue_infoパラメータ | 入力パラメータ `issue_info` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-038-IN03` | pbi_idパラメータ | 入力パラメータ `pbi_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-038-IN04` | pbi_rel_pathパラメータ | 入力パラメータ `pbi_rel_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-038-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.22.3 処理論理

1. 入力パラメータ（`repo_root`, `issue_info`, `pbi_id`, `pbi_rel_path`）を受け取り、`load_autonomous_config(repo_root)` から `daemon.pr_drafts_dir`（既定 `"docs/reports/pr_drafts"`）を取得し、`resolve_configured_repo_path`（`FN-AUT-111`）で安全解決したディレクトリへ `## 0. 解説`（4項目・管理職向け平易文）を冒頭に含む `PR_issue_{issue_num}_{pbi_id}.md` を出力し、`repo_root.resolve()` 基準の POSIX 相対パスを返却する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.108 INT-AUT-034 generatePrDraftFile|INT-AUT-034]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.22.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| PRドラフト書込失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` | ValueErrorを送出してリポジトリ外書き込みを遮断する |

### 2.9.23 FN-AUT-039 executeMasterDaemonCycle

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-039-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN02` | issuesパラメータ | 入力パラメータ `issues` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN03` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN04` | now_jstパラメータ | 入力パラメータ `now_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN05` | drafter_roleパラメータ | 入力パラメータ `drafter_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN06` | reviewer_roleパラメータ | 入力パラメータ `reviewer_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN07` | developer_roleパラメータ | 入力パラメータ `developer_role` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN08` | max_stage_a_retryパラメータ | 入力パラメータ `max_stage_a_retry` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN09` | max_concurrent_issuesパラメータ | 入力パラメータ `max_concurrent_issues` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN10` | actual_github_loginパラメータ | 入力パラメータ `actual_github_login` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-039-IN11` | その他オプション群 | 追加制御パラメータ（`actual_github_id`, `worker_runner`, `worker_commands`, `agent_provider`, `allow_builtin_fallback`, `which_fn`, `dod_checker`, `run_configured_dod`, `verbose`, `cycle_number`, `state_json_path`, `pid_alive_fn`） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-039-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.23.3 処理論理

1. 入力パラメータ（`repo_root`, `issues`, `state`, ..., `branch_strategy`, `sync_origin_main`, `git_runner`）を受け取り、`validateBranchStrategyAndConcurrency`（`FN-AUT-167`）および `validateStageExecutionMode`（`FN-AUT-162`）で実行モードとブランチ戦略・並行上限整合を検証する。サイクル開始時に `scanAndApplyDailyFeedbacks` 直後で `applyPendingStackDirectives`（`FN-AUT-177`）を実行して未処理の `[APPROVE: HC-xxx]` / `[RESOLVE: ...]` / `[DROP: #xx]` / `[RESTACK]` を冪等適用し、`[APPROVE: PBI-xxx]` による承認済み待機Issue（`pending_pbi_approvals`）の解除および `recoverStaleActiveSessions` を実行する。Issue 選定直後に `prepareLocalStackedBranch`（`FN-AUT-168`）を呼び出し、`.git` 管理下かつ `"local_stacked"` 時は空なら `main`（`sync_origin_main` 安全フォールバック付き）・非空なら直前正常先端 `stack_head_branch` から規約準拠ブランチをローカル作成・チェックアウトする（分岐失敗時は `STACK_BRANCH_FAILED_SKIPPED` 隔離）。
2. Stage A（`A-Plan` → `review_gate` → `A-Review`）通過後、`multi_agent_gate.require_human_pbi_approval` が `True` かつ未承認時は `PBI_APPROVAL_PENDING` として保留遷移する。承認後または既定 `False` 時は `generateStageHandoffReport` / `validateHandoffReportFile` で `01_a_plan_to_b1.md` を生成・検証し、`"split"` モードでは `B1-Req` → `B2-Arch` → `B3-Detail` → `B4-Impl` → `B5-Test`（`FN-AUT-165` 自己デバッグ＆条件付きクラウドエスカレーション）→ `B6-RTM` の6工程を各工程の解決エージェント設定とハンドオフ文書引き継ぎで順次リレー実行する。ここで外部 `worker_commands` 引数が未注入（`None`）の場合は `daemon.active_agent_provider` 由来の事前解決コマンドテンプレートを各工程へ渡さず（`worker_cmd_template=None`、`review_gate` 除く）、かつ `repo_id=telemetry_repo_id` を伝播して各工程解決済みCLIコマンドまたはHTTP直接実行を適用する（`legacy_single` の汎用 `stage_b` は既存互換どおり既定値フォールバックを維持し、`_resolve_cycle_stage_context` は `AUTONOMOUS_AGENT_PROVIDER` も明示上書きとして統一参照する）。中間工程失敗時はリトライ上限後に `STAGE_B_SPLIT_FAILED_SKIPPED` 隔離し、`dod`（`FN-AUT-166` Docker隔離）後に `B-Review` を実行して `07_b6_review_report.md` を出力し、`REJECT` 時は指定差し戻し先工程から再リレー、`PASS` 時のみ `finalizePbiToDone`・`commitFinalizedPbiChanges`（`FN-AUT-169`）・PR ドラフト生成・`promoteStackedBranchToLedger`（`FN-AUT-170`）を実行して `local_stack[]` と `stack_head_branch` を更新する。なお Stage A/B・`PBI_APPROVAL_PENDING`・DoD・`B-Review`・Step 8 `IDENTITY_GATE_ABORTED`・Step 9 `finalize_pbi_to_done` 例外を含む全非完走経路で `isolateAndRollbackStackedBranch`（`FN-AUT-171`）を実行し、失敗ブランチをローカル残置隔離した上で直前正常スタック先端へ作業ツリーを復帰させ、デーモン稼働中のリモート `origin` への `git push` および GitHub PR 作成は一切行わない。各チェックポイントと `worker_history` には各工程実使用のプロバイダ・モデル・思考レベルを記録する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.9 INT-AUT-003 executeMasterDaemonCycle|INT-AUT-003]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.23.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ゲート違反・DoD失敗・アカウント不一致時 | `ERR-VAL-005` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.9.24 FN-AUT-040 autonomousDaemonMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.24.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-040-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.24.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-040-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.24.3 処理論理

1. 入力パラメータ（`argv`）を受け取り、CLI引数（`--max-concurrent-issues`, `--poll-interval`, `--agent-provider`, `--model-name`, `--thinking-level`, `--github-repo`, `--branch-strategy`）はいずれも `default=None` として明示指定時のみ上書きし、未指定時は `load_autonomous_config(repo_root)` の `daemon.*` 値を正本参照する（`default=1` による設定ファイル値の暗黙上書きを行わない）。`--state-json` 省略時は `daemon.state_file_path`（既定 `"docs/reports/daemon_state.json"`）を取得し、`resolve_configured_repo_path`（`FN-AUT-111`）で安全解決する。`runMasterOrchestratorDaemon`（`FN-AUT-007`）送出の `(ValueError, RuntimeError)`（二重起動 `[ERR-VAL-007]` 含む）を捕捉して標準エラー出力へ表示し、終了コード `2` で安全終了する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.110 INT-AUT-035 autonomousDaemonMain|INT-AUT-035]] の仕様に沿って呼び出し元へ返却する。

#### 2.9.24.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| デーモンCLI起動失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` | ValueErrorを送出してリポジトリ外書き込みを遮断する |

### 2.9.25 FN-AUT-103 extractPbiIssueNumbers

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.25.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-103-IN01` | textパラメータ | 検査対象のPBIファイル全文文字列 | 必須 | [[05_file_format_specification#2.1 DAT-FIL-001 MarpMarkdownFile|DAT-FIL-001]] |

#### 2.9.25.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-103-OUT01` | 抽出元区分とIssue番号集合 | `Tuple[str, Set[int]]` 型（`"frontmatter"` / `"header"` / `"body"`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.25.3 処理論理

1. 先頭YAML Frontmatterの `related_issue_numbers` 配列を最優先で検出し、存在する場合は `("frontmatter", nums)` を返却する。
2. `related_issue_numbers` が未存在の場合は `> 関連 GitHub Issue:` 引用ブロック（複数行含む）を検出し、存在する場合は `("header", nums)` を返却する。
3. いずれも未存在の場合は本文全体から明示的Issue参照（`Issue #N`, `[#N]`, `/issues/N`, `Closes/Fixes/Resolves/Refs #N`, `issue-N`）を抽出して `("body", nums)` を返却し、[[02_internal_interface_specification#2.176 INT-AUT-103 extractPbiIssueNumbers|INT-AUT-103]] に従う。

#### 2.9.25.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Frontmatter書式不正時 | `ERR-VAL-001` | 引用ブロックまたは本文抽出へフォールバックする |

### 2.9.26 FN-AUT-104 allocatePbiIdForIssue

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.26.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-104-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-104-IN02` | issue_numberパラメータ | 対象GitHub Issue番号 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.26.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-104-OUT01` | 割当済みPBI識別子 | `PBI-NNN` 形式の文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.26.3 処理論理

1. `docs/backlog/` 配下を `in_progress` → `todo` → `done` の順（同一ディレクトリ内はPBI連番降順）で走査し、`_pbi_matches_issue(..., require_explicit_match=True)` が `True` となる既存PBIの `PBI-NNN` を返却する。
2. 該当が無い場合は全ディレクトリの既存PBI番号集合を取得し、`issue_number` が未使用なら `f"PBI-{issue_number:03d}"`、衝突する場合のみ最大連番+1の `f"PBI-{next_num:03d}"` を返却し、[[02_internal_interface_specification#2.177 INT-AUT-104 allocatePbiIdForIssue|INT-AUT-104]] に従う。

#### 2.9.26.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| バックログディレクトリ不在時 | `ERR-NOT-002` | `f"PBI-{issue_number:03d}"` を安全に返却する |

### 2.9.27 FN-AUT-105 verifyStageBCompletion

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.27.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-105-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-105-IN02` | pbi_idパラメータ | 対象PBI識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-105-IN03` | issue_numberパラメータ | 対象GitHub Issue番号 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-105-IN04` | git_beforeパラメータ | Stage B開始前の `(HEAD, porcelain)` タプル | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-105-IN05` | resumed_completedパラメータ | 完了済みPBI正当レジュームフラグ | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.27.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-105-OUT01` | 検証合否結果 | `Tuple[bool, str]` 型 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.27.3 処理論理

1. `docs/backlog/done/{pbi_id}*.md` および `docs/backlog/in_progress/{pbi_id}*.md` から `_pbi_matches_issue(..., require_explicit_match=True)` が `True` となる専用PBIを探索し、`done/` の場合は `status: "done"`、`in_progress/` の場合は `status: "testing"`（独立レビュー前の最終状態）であり、かつ達成済みAC 1件以上・未達成AC 0件を検証する。
2. `.git` が存在し正当レジュームでない場合は、現在の `git rev-parse HEAD` および `git status --porcelain` が `git_before` から変化していることを検証し、[[02_internal_interface_specification#2.178 INT-AUT-105 verifyStageBCompletion|INT-AUT-105]] に従う。

#### 2.9.27.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 専用完了済みPBI欠落・AC未達または差分0件時 | `ERR-VAL-005` | `(False, エラー理由)` を返却して呼び出し元で空完了を遮断する |

### 2.9.28 FN-AUT-106 saveDaemonStateCheckpoint

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.28.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-106-IN01` | curr_stateパラメータ | 現在のデーモン状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `FN-AUT-106-IN02` | state_json_pathパラメータ | 永続化先 `daemon_state.json` パス | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-106-IN03` | セッション遷移メタデータ群 | 工程・ロール・モデル・環境・開始時刻・クリアフラグ・任意PID（未指定時 `os.getpid()`） | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012]] |

#### 2.9.28.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-106-OUT01` | 保存結果 | `None` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.28.3 処理論理

1. `clear_issue=False` 時は対象Issueを `in_progress_issues` に追加し、`active_sessions` 内の同一 `(repo_id, issue_number)` エントリを最新工程メタデータ（`model_name`, `thinking_level`, `daemon_pid`, `worker_pid`, `pid_kind`, 稼働プロセス `pid` を含む）で置換・追加する。外部サブプロセスPID（`worker_pid` または `pid_kind="worker_subprocess"` の `pid`）が指定された場合は `pid_kind="worker_subprocess"`・`worker_pid=int(...)`・`pid=worker_pid`・`daemon_pid=os.getpid()` とし、同一プロセス内処理時は `pid_kind="daemon_in_process"`・`worker_pid=None`・`daemon_pid=os.getpid()`・`pid=daemon_pid` として既存契約（`recoverStaleActiveSessions` / `TEST-ST-023`）との後方互換を保ったまま親デーモンと子ワーカーを区別する。`clear_issue=True` 時は双方から除去する。
2. `state_json_path` が指定されている場合は `sandbox_monitor._atomic_write_json` により原子的置換書き込みを実行し、[[02_internal_interface_specification#2.179 INT-AUT-106 saveDaemonStateCheckpoint|INT-AUT-106]] に従う。

#### 2.9.28.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 原子的ファイル書込失敗時 | `ERR-SYS-001` | 例外送出により呼び出し元へ通知する |

### 2.9.29 FN-AUT-108 resolveDodEnvType

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.29.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-108-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-108-IN02` | base_env_typeパラメータ | ベース実行環境区分（`local` / `local-vm` / `cloud`） | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |
| `FN-AUT-108-IN03` | which_fnパラメータ | `docker` バイナリ探索用関数 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.29.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-108-OUT01` | DoD環境区分 | `'local'` / `'local-vm'` / `'cloud'` | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

#### 2.9.29.3 処理論理

1. コンテナ内実行中または `base_env_type != "local"` の場合は `base_env_type` をそのまま返却する。
2. ホスト稼働かつ `docker-compose.yml`（または `compose.yml`）が存在し `docker` コマンドが利用可能な場合（`runConfiguredDodCommands` が `docker compose run --rm app` へ委譲する条件と一致）は `"local-vm"` を返却し、[[02_internal_interface_specification#2.181 INT-AUT-108 resolveDodEnvType|INT-AUT-108]] に従う。

#### 2.9.29.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| コマンド探索例外発生時 | `ERR-SYS-999` | `base_env_type` を返却して安全継続する |

### 2.9.30 FN-AUT-111 resolveConfiguredRepoPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.30.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-111-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-111-IN02` | configured_pathパラメータ | 設定ファイル由来の相対パス文字列（未指定時は既定値を使用） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-111-IN03` | default_rel_pathパラメータ | 既定相対パス文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.30.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-111-OUT01` | 解決済みリポジトリ内パス | `repo_root.resolve()` 配下に検証された `Path` オブジェクト | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.30.3 処理論理

1. 循環インポート回避のため関数実体は下層共通モジュール `scripts/sandbox_monitor.py`（`PRG-AUT-005`）へ配置し、`scripts/autonomous_daemon.py`（`PRG-AUT-003`）から再エクスポートして既存インポート互換を維持する。
2. `repo_root.resolve()` を基準ディレクトリとし、`configured_path` が空または未指定の場合は `default_rel_path` を採用する。
3. 候補文字列に NUL 文字（`\x00`）が含まれる場合、および POSIX 先頭 `/`・Windows ドライブ指定（`^[A-Za-z]:`）・UNC パス（`^\\`）・`Path.is_absolute()` に該当する絶対パス指定の場合は、`mask_sensitive_text()` を適用した上で `ERR-VAL-006` として `ValueError` を送出する。
4. 区切り文字を `/` へ正規化して `(resolved_root / candidate_path).resolve()` を算出し、`resolved_root` 配下（`is_relative_to(resolved_root)`、リポジトリ外へのシンボリックリンク脱出を含む）であることを検証し、逸脱時は `mask_sensitive_text()` 適用済みメッセージで `ERR-VAL-006` の `ValueError` を送出する。
5. 検証を通過した解決済み `Path` を [[02_internal_interface_specification#2.184 INT-AUT-111 resolveConfiguredRepoPath|INT-AUT-111]] に従い返却する。

#### 2.9.30.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| NUL文字・絶対パス指定（POSIX/Windowsドライブ/UNC）またはリポジトリルート外へのパストラバーサル検知時 | `ERR-VAL-006` | ホスト固有絶対パス非露出のValueErrorを送出してリポジトリ外アクセスを遮断する |

### 2.9.31 FN-AUT-118 getProviderModelCatalog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.31.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-118-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.31.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-118-OUT01` | プロバイダカタログ辞書 | プロバイダごとのモデル・思考レベル・フラグテンプレート辞書 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

#### 2.9.31.3 処理論理

1. `getDefaultAgentProviders`（`FN-AUT-023`）と `loadAutonomousConfig`（`FN-AUT-024`）の `daemon.agent_providers` をプロバイダ単位で統合する。
2. 各プロバイダの `models[]`（`id`, `display_name`, `thinking_levels`, `default_thinking_level`）、`default_model`、`default_thinking_level`、`model_flag_template`、`thinking_level_flag_template` を正規化し、[[02_internal_interface_specification#2.191 INT-AUT-118 getProviderModelCatalog|INT-AUT-118]] に沿って返却する。

#### 2.9.31.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設定ファイル読込またはJSON解析異常時 | `ERR-SYS-999` | 例外送出により呼び出し元へ通知する |

### 2.9.32 FN-AUT-119 validateProviderModelAndThinking

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.32.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-119-IN01` | repo_rootおよびプロバイダ名 | リポジトリルートと対象 `agent_provider` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |
| `FN-AUT-119-IN02` | model_nameおよびthinking_level | 検証対象のモデルIDおよび思考レベル | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.9.32.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-119-OUT01` | 検証済み辞書 | `agent_provider`, `model_name`, `model_display_name`, `thinking_level` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.9.32.3 処理論理

1. `getProviderModelCatalog`（`FN-AUT-118`）から対象プロバイダのカタログを取得し、未登録プロバイダ・シェルメタ文字/クォート/パストラバーサル（`['"\\;|&$`<>\r\n]|\.\.`）を `ValueError [ERR-VAL-006]` で拒否する。
2. `model_name` 省略時は `default_model` を採用し、カタログ登録モデルID集合との完全一致を検証する。`thinking_level` 省略時は対象モデルの `default_thinking_level`（既定 `"default"`）を採用し、許容6段階かつモデルの `thinking_levels` に含まれることを検証し、[[02_internal_interface_specification#2.192 INT-AUT-119 validateProviderModelAndThinking|INT-AUT-119]] に沿って返却する。

#### 2.9.32.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未登録プロバイダ・未登録モデル・非対応思考レベル・メタ文字混入時 | `ERR-VAL-006` | `ValueError` を送出して実行および設定保存を遮断する |

### 2.9.33 FN-AUT-120 buildWorkerCliModelArgs

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.33.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-120-IN01` | repo_rootおよびプロバイダ名 | リポジトリルートと対象 `agent_provider` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |
| `FN-AUT-120-IN02` | model_nameおよびthinking_level | モデルIDおよび思考レベル | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.9.33.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-120-OUT01` | CLI展開引数辞書 | `model_args`, `thinking_args`, `local_model_name`, `model_name`, `thinking_level`, `model_display_name` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.9.33.3 処理論理

1. `validateProviderModelAndThinking`（`FN-AUT-119`）を呼び出して入力の正当性を検証する。
2. モデルが非空かつ `model_flag_template` が非空の場合は `" " + model_flag_template.format(model_name=...)` を、思考レベルが `"default"` 以外かつ `thinking_level_flag_template` が非空の場合は `" " + thinking_level_flag_template.format(thinking_level=...)` を構築する。`local_model_name` には非空モデル名またはプロバイダ既定（`"codellama"`）を設定し、[[02_internal_interface_specification#2.193 INT-AUT-120 buildWorkerCliModelArgs|INT-AUT-120]] に沿って返却する。

#### 2.9.33.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| カタログ検証違反・危険文字混入時 | `ERR-VAL-006` | `ValueError` を送出しサブプロセス起動を防止する |

### 2.9.34 FN-AUT-142 recoverStaleActiveSessions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.34.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-142-IN01` | stateパラメータ | デーモン状態辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |
| `FN-AUT-142-IN02` | 回収制御オプション | `state_json_path`, `trigger`（`startup` / `cycle_start`）, `now_jst`, `pid_alive_fn`, `verbose`, `cycle_number`, `max_audit_events`, `default_repo_id` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.34.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-142-OUT01` | 孤立セッション回収結果辞書 | `recovered_sessions`, `released_issues`, `recovered_count`, `state` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.34.3 処理論理

1. `normalizeDaemonState`（`FN-AUT-022`）で状態辞書を正規化し、`active_sessions` の各要素を走査する。`quarantined == True` または `runtime_state` が `"RUNNING"` 以外（未設定時は `"RUNNING"` 扱い）のセッションは隔離・監査保護のため回収対象外として保持する。
2. 非隔離かつ `"RUNNING"` のセッションについて `pid` を検査し、`None`・`bool`・整数変換不能・`0` 以下は `process_note="invalid_pid"`、正の整数かつ `(pid_alive_fn or is_pid_alive)(pid)` が `False` の場合は `process_note="pid_not_alive"` の孤立セッションとして除去する（生存確認が `True` の場合は保持する）。なお `issue_number` は非整数・欠落時に `0` へ安全フォールバックする。
3. 回収件数が 0 件の場合は `last_updated_at_jst`・`sandbox_events`・ディスクファイルを更新せず即返却する（冪等）。1 件以上回収した場合は、生存中 `RUNNING` セッションが残っていない解放可能 Issue 番号のみ `in_progress_issues` から除去し、`last_updated_at_jst` 更新、`sandbox_events`（`action: "STALE_SESSION_RECOVERED"`, `error_code: "NONE"`, `max_audit_events` 上限）追記、`_emit_daemon_log` 出力、および `state_json_path` 指定時の `_atomic_write_json` 原子的保存（`sanitize_payload` 適用）を実行し、[[02_internal_interface_specification#2.218 INT-AUT-142 recoverStaleActiveSessions|INT-AUT-142]] に沿って結果を返却する。

#### 2.9.34.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態ファイル原子的保存失敗時 | `ERR-SYS-001` | 例外送出により呼び出し元へ通知する |

### 2.9.35 FN-AUT-147 generateIssueCompletionCommentFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.35.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-147-IN01` | repo_rootパラメータ | リポジトリルートディレクトリ `repo_root` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-147-IN02` | issue_infoパラメータ | 対象Issue情報辞書 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-147-IN03` | pbi_idパラメータ | 対象PBI識別子 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-147-IN04` | pbi_rel_pathパラメータ | 関連PBI相対パス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.35.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-147-OUT01` | 実行結果 | 生成された完了コメントのPOSIX相対パス（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.35.3 処理論理

1. `buildIssueCompletionCommentText`（`FN-AUT-179`）を呼び出して `tpl_95_issue_completion_comment.md` 準拠の6章完了コメント文字列（未置換 `{{...}}` 0件保証）を構築する。
2. `resolve_configured_repo_path`（`FN-AUT-111`）で `daemon.pr_drafts_dir`（既定 `docs/reports/pr_drafts`）を安全解決し、`ISSUE_COMMENT_issue_{issue_num}_{pbi_id}.md` をUTF-8で出力して [[02_internal_interface_specification#2.224 INT-AUT-147 generateIssueCompletionCommentFile|INT-AUT-147]] に沿って返却する。

#### 2.9.35.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 完了コメントドラフト書込失敗時 | `ERR-SYS-001` | 例外送出により呼び出し元へ通知する |
| 設定パスがリポジトリルート外へ脱出している場合 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外書き込みを遮断する |
### 2.9.36 FN-AUT-152 finalizePbiToDone

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.36.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-152-IN01` | repo_root / pbi_id / issue_number | リポジトリルート・対象PBI識別子・Issue番号 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.36.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-152-OUT01` | 移動後PBIパス | `done/` 配下へ移動したPBIの `Path`（対象が無い場合は `None`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.36.3 処理論理

1. `docs/backlog/in_progress/{pbi_id}*.md` から `_pbi_matches_issue(..., require_explicit_match=True)` が真となる対象Issue専用PBIを探索する。存在しない場合（既に `done/` 直行済みを含む）は `None` を返し何も変更しない。
2. 対象PBIの Frontmatter `status:` を `"done"` へ更新し、同名ファイルが `done/` に無いことを確認して `done/` へ移動する。
3. 独立レビュー `PASS`（または `enable_ai_stage_b_review=false`）の後にだけ呼び出され、`REJECT` / `ESCALATE` 時は呼び出されないため PBI は `in_progress/` に留まる。

#### 2.9.36.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 移動先に同名ファイルが既に存在する場合 | `ERR-VAL-005` | 移動せず `ValueError` を送出し呼び出し元で保留隔離する |

### 2.9.37 FN-AUT-153 validateStageAgentsConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.37.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-153-IN01` | repo_root / stage_agents_raw / default_provider | リポジトリルート、検証対象辞書、既定プロバイダ名 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.37.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-153-OUT01` | 正規化済み `stage_agents` 辞書 | 9工程分の検証済み上書きマップ | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.37.3 処理論理

1. `stage_agents_raw` が `None` の場合は `{}` を返し、辞書以外の場合は `[ERR-VAL-006]` を送出する。
2. 全キーが標準9工程（`A-Plan`〜`B-Review`）に含まれるか検査し、未知キーがあれば `[ERR-VAL-006]` を送出する。
3. 各工程辞書の `agent_provider`・`model_name`・`thinking_level` を `validate_provider_model_and_thinking` で検証し、`execution_options`（`context_window_tokens` `1024..2097152` 整数・bool除外、`require_docker_isolation` bool型、`endpoint_url` `http/https` 安全URL、`escalation_retry_threshold` `1..10` 整数・bool除外、`escalation_agent_provider`/`model_name`/`thinking_level`）を厳格検証し、[[02_internal_interface_specification#2.230 INT-AUT-153 validateStageAgentsConfig|INT-AUT-153]] に従って返却する。

#### 2.9.37.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未知キー・型不正・範囲外・不正URL・危険文字時 | `ERR-VAL-006` | `ValueError` を送出して保存・実行を拒否する |

### 2.9.38 FN-AUT-154 resolveStageAgentConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.38.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-154-IN01` | repo_root / stage_key / repo_id | リポジトリルート、工程キー、対象リポジトリID | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.38.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-154-OUT01` | 解決済み工程エージェント辞書 | 解決元区分と `execution_mode`/`endpoint_url` を含む辞書 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.38.3 処理論理

1. `stage_key` が標準9工程に含まれるか検証する。
2. `load_autonomous_config` から対象リポジトリの `stage_agents` と既定値を取得し、工程別上書きがあれば検証・補完適用し、未定義時はリポジトリ既定値へフォールバックする。
3. カタログ情報から `execution_mode`（`cli` または `http`）および優先順位付き `endpoint_url` を解決し、[[02_internal_interface_specification#2.231 INT-AUT-154 resolveStageAgentConfig|INT-AUT-154]] に従って返却する。

#### 2.9.38.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未知工程キーまたは設定内不正値検出時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.9.39 FN-AUT-155 getRecommendedHybridStageAgentsPreset

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.39.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-155-IN01` | なし | 引数なし | 任意 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.39.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-155-OUT01` | 推奨ハイブリッドプリセット辞書 | 9工程の推奨設定マップ | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.39.3 処理論理

1. 確定方針 `HC-55-02` 案A（`A-Plan=medium`, `B1-Req=high`, `B2-Arch=high` は `antigravity/gemini-4-neon`、`A-Review`, `B3-Detail`〜`B-Review` は `hermes/ternary-bonsai-2.5-27b`、`B3-Detail` に `context_window_tokens: 65536`、`B4-Impl`/`B5-Test` に `require_docker_isolation: true`、`B5-Test` に `antigravity/gemini-4-neon` エスカレーション設定）のディープコピーを [[02_internal_interface_specification#2.232 INT-AUT-155 getRecommendedHybridStageAgentsPreset|INT-AUT-155]] に従って返却する。

#### 2.9.39.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 想定外エラー時 | `ERR-SYS-999` | 例外を送出する |

### 2.9.40 FN-AUT-156 invokeHttpChatCompletionWorker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.40.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-156-IN01` | endpoint_url / model_name / prompt / timeout_seconds / api_key_env_var / http_opener | HTTP実行対象URL・モデル・プロンプト・注入用オープナー | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.40.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-156-OUT01` | HTTPワーカー実行結果辞書 | `returncode`, `stdout`, `stderr`, `endpoint_url`, `model_name` | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.40.3 処理論理

1. `validate_safe_endpoint_url` でURLを検証し、末尾を `/v1/chat/completions` へ正規化する。
2. OpenAI互換 Chat Completions JSONペイロードを `urllib.request.Request` でPOSTし、`choices[0].message.content` を抽出して `returncode: 0` の `stdout` として [[02_internal_interface_specification#2.233 INT-AUT-156 invokeHttpChatCompletionWorker|INT-AUT-156]] に従って返却する。

#### 2.9.40.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `endpoint_url` 指定時 | `ERR-VAL-006` | `ValueError` を送出する |
| HTTPエラー・接続失敗・応答JSON不正時 | `ERR-ENV-004` | `returncode: 1` と `[ERR-ENV-004]` エラー詳細を返却する |

### 2.9.41 FN-AUT-158 validateSafeEndpointUrl

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.41.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-158-IN01` | endpoint_url | 接続先ベースURL文字列 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023-F05]] |

#### 2.9.41.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-158-OUT01` | 検証済みURL文字列 | 安全検証を通過したURL | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023-F05]] |

#### 2.9.41.3 処理論理

1. 型・空文字・制御文字・シェルメタ文字・`..` を検査し、`urllib.parse.urlparse` で `http`/`https` スキームと `netloc` 存在を検証して [[02_internal_interface_specification#2.235 INT-AUT-158 validateSafeEndpointUrl|INT-AUT-158]] に従って返す。

#### 2.9.41.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正URL・危険文字検出時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.9.42 FN-AUT-162 validateStageExecutionMode

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.42.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-162-IN01` | mode | 工程実行モード（`'split'` / `'legacy_single'` / `None`） | 任意 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

#### 2.9.42.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-162-OUT01` | 正規化実行モード | `'split'` または `'legacy_single'` | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

#### 2.9.42.3 処理論理

1. `None` または空文字の場合は既定値 `'split'` を返し、`'split'` / `'legacy_single'` のいずれかであればそのまま [[02_internal_interface_specification#2.239 INT-AUT-162 validateStageExecutionMode|INT-AUT-162]] に従って返却する。

#### 2.9.42.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 型不正または未許可モード文字列時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.9.43 FN-AUT-163 generateStageHandoffReport

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.43.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-163-IN01` | handoff_params | `repo_root`, `pbi_id`, `issue_number`, `from_stage`, `to_stage`, および証跡・差分コンテキスト辞書 | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |

#### 2.9.43.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-163-OUT01` | handoff_path | 生成済みハンドオフファイル `Path` | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |

#### 2.9.43.3 処理論理

1. `from_stage` に応じたテンプレート（`tpl_87`〜`tpl_93`、不在時は同期済み `_build_fallback_handoff_template()`）を読み込み、テンプレート内の全 `{{KEY}}` プレースホルダを検証する。別案件固定ダミー値・偽 `PASS` 判定・定型完了文言・未知キー catch-all `"該当なし"` のフォールバック注入を一切行わず、`from_stage` ごとの必須証跡キー辞書から未指定・`None`・空文字を検知した場合は（数値 `0` は有効実測値として受理）**ディレクトリ作成（`mkdir`）およびファイル書き込みより前**に `[ERR-VAL-008]` `ValueError` を送出して Fail-Fast する。全値充足時のみ `context_window_tokens` に応じて過大な変更一覧を局所化丸めし、`mask_sensitive_text` で Q-09 マスク・ハングル除去後に `docs/reports/handoff/{pbi_id}/` を作成・保存して [[02_internal_interface_specification#2.240 INT-AUT-163 generateStageHandoffReport|INT-AUT-163]] に従って返す。

#### 2.9.43.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未対応ステージ遷移または不正パス時 | `ERR-VAL-006` | `ValueError` を送出する |
| 必須証跡キー欠落・`None`・空文字、またはテンプレート内未定義 `{{KEY}}` 検出時 | `ERR-VAL-008` | ディレクトリ/ファイルを作成せず `ValueError` を送出する |

### 2.9.44 FN-AUT-164 validateHandoffReportFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.44.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-164-IN01` | handoff_path / expected_meta | 検査対象パスおよび期待 `pbi_id` / `from_stage` / `to_stage` | 必須 | [[05_file_format_specification#2.12 DAT-FIL-012 HandoffReportMarkdownFile|DAT-FIL-012]] |

#### 2.9.44.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-164-OUT01` | validation_result | `decision` (`PASS`/`FAIL`) と `violations` 配列 | 必須 | [[06_data_structure_specification#2.24 DAT-TYP-024 HandoffValidationResult|DAT-TYP-024]] |

#### 2.9.44.3 処理論理

1. YAML Frontmatter・必須4セクション見出し・未置換 `{{...}}` / `【TBD】` / `\bTBD\b` / `UNFILLED_MARKER_TOKEN`（`"【未記入】"`, `scripts/generate_reports.py` から直接インポート）非存在・Q-09（ホスト絶対パス・ハングル文字）非混入を検査し、結果を [[02_internal_interface_specification#2.241 INT-AUT-164 validateHandoffReportFile|INT-AUT-164]] に従って返す。

#### 2.9.44.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ファイル不在時 | `ERR-NOT-002` | `decision: "FAIL"` と違反メッセージを返却する |
| 必須構造欠落・`【未記入】`/`【TBD】`/`{{...}}`残存・Q-09違反時 | `ERR-VAL-008` | `decision: "FAIL"` と違反一覧を返却する |

### 2.9.45 FN-AUT-165 executeB5TestSelfDebugLoop

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.45.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-165-IN01` | b5_loop_params | `repo_root`, `issue_info`, `pbi_path`, `handoff_path`, `stage_cfg`, `b5_test_checker`, `worker_runner` 等の実行文脈 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.9.45.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-165-OUT01` | b5_loop_result | `passed`, `cli_missing`, `escalated`, `escalation_summary`, `attempts_used`, `error_message` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.45.3 処理論理

1. `stage_cfg.execution_options.escalation_retry_threshold`（未設定時 `3`, `1..10`）を上限として `B5-Test` ワーカー（`on_process_started` コールバック伝播により実サブプロセスPID即時記録、および `repo_id` 伝播・`worker_cmd_template` 未注入時工程解決対応）と客観テスト検証を実行し、失敗ごとにエラー詳細を `review_feedback` へ追記してローカル反復する。
2. 連続失敗が閾値に到達した場合かつ `escalation_agent_provider` または `escalation_model_name` が設定されている場合のみ、エスカレーション先エージェントで1回試行・テスト再検証を実行し、履歴と `escalation_summary` を [[02_internal_interface_specification#2.242 INT-AUT-165 executeB5TestSelfDebugLoop|INT-AUT-165]] に従って返す。

#### 2.9.45.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| CLI未導入検知時 | `ERR-ENV-004` | 即時中断し `cli_missing: True` を返却する |
| エスカレーション後も失敗または未設定上限超過時 | `ERR-VAL-005` | `passed: False` を返却し呼び出し元で隔離する |

### 2.9.46 FN-AUT-166 resolveDockerIsolatedCommand

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.46.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-166-IN01` | repo_root / raw_cmd / force_docker | 対象リポジトリ、コマンド文字列、強制隔離フラグ | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023-F05]] |

#### 2.9.46.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-166-OUT01` | resolved_tuple | `(exec_cmd, docker_delegated)` タプル | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.9.46.3 処理論理

1. 非コンテナ環境かつ `docker-compose.yml` / `docker` 利用可能時に `npm`/`npx`/`node`/`python3` コマンドを `docker compose run --rm app ...` へルーティングし、`runConfiguredDodCommands` と `B5-Test` 検証から共通利用して [[02_internal_interface_specification#2.243 INT-AUT-166 resolveDockerIsolatedCommand|INT-AUT-166]] に従って返す。

#### 2.9.46.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Docker非利用環境で非コンテナpython3指定時 | `ERR-ENV-004` | Windows Storeスタブ回避のため `sys.executable` へフォールバック（`docker_delegated=False`）する |

### 2.9.47 FN-AUT-167 validateBranchStrategyAndConcurrency

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.47.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-167-IN01` | branch_strategy / max_concurrent_issues | ブランチ戦略文字列（省略時 `'local_stacked'`）および並行Issue上限整数 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

#### 2.9.47.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-167-OUT01` | 正規化戦略名 | `'local_stacked'` または `'current_branch'` | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F04]] |

#### 2.9.47.3 処理論理

1. `branch_strategy` を正規化して許可集合 `('local_stacked', 'current_branch')` に含まれることを検証し、`max_concurrent_issues` に対して `bool`・`float`・非整数を `[ERR-VAL-006]` で拒否した上で `1〜10` の整数範囲を検証し、`'local_stacked'` 時に `max_concurrent_issues > 1` であれば `[ERR-VAL-006]` を送出して [[02_internal_interface_specification#2.244 INT-AUT-167 validateBranchStrategyAndConcurrency|INT-AUT-167]] に従って返却する。

#### 2.9.47.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未定義 `branch_strategy`・型不正（`bool`/`float`/非整数）・範囲外（`1〜10` 外）指定時、または `'local_stacked'` 時 `max_concurrent_issues > 1` 指定時 | `ERR-VAL-006` | `ValueError('[ERR-VAL-006] ...')` を送出する |

### 2.9.48 FN-AUT-168 prepareLocalStackedBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.48.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-168-IN01` | repo_root / state / issue_info / branch_strategy / sync_origin_main | リポジトリルート、状態辞書、選定済みIssue辞書、ブランチ戦略、`origin/main` 同期フラグ | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.48.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-168-OUT01` | ブランチコンテキスト辞書 | `active`, `head_branch`, `base_branch`, `base_sha`, `rollback_branch`, `rollback_sha`, `sync_warning` | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.48.3 処理論理

1. `.git` 非存在または `branch_strategy == 'current_branch'` の場合は実 Git 操作を行わず `active: False` を返す。
2. `.git` 存在かつ `'local_stacked'` の場合、`git status --porcelain` で未コミット追跡変更がないことを確認し、`state['local_stack']` 非空時は `stack_head_branch`（または末尾 `head_branch`）を分岐元とし、空時は `main`（`sync_origin_main=True` 時のみ `git fetch origin main` ＋ `git merge --ff-only origin/main` を安全フォールバック付きで試行し `git push` は一切行わない）へチェックアウトして `base_sha` を取得し、規約準拠ブランチ名（既存重複時は一意サフィックス付与）を `git checkout -b` でローカル作成して [[02_internal_interface_specification#2.245 INT-AUT-168 prepareLocalStackedBranch|INT-AUT-168]] に従って返却する。

#### 2.9.48.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未コミット汚染検知時または Git 分岐コマンド失敗時 | `ERR-ENV-005` | 異常理由を通知しサイクル側で安全隔離する |

### 2.9.49 FN-AUT-169 commitFinalizedPbiChanges

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.49.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-169-IN01` | repo_root / pbi_id / issue_number / branch_ctx | リポジトリルート、PBI ID、Issue番号、ブランチコンテキスト辞書 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.49.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-169-OUT01` | 確定コミットSHA | 40桁 `HEAD` コミットSHA（非Gitまたは非アクティブ時は `""`） | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025-F07]] |

#### 2.9.49.3 処理論理

1. `branch_ctx.get('active')` かつ `.git` 存在時、`git status --porcelain -- docs/backlog` で `finalize_pbi_to_done` による未コミット変更があれば `git add -A -- docs/backlog` と `git commit -m "[B6-RTM]docs: {pbi_id}をdoneへ移動しIssue #{issue_number}を完了確定"` を実行して作業ツリーをクリーン化し、`git rev-parse HEAD` で確定 SHA を取得して [[02_internal_interface_specification#2.246 INT-AUT-169 commitFinalizedPbiChanges|INT-AUT-169]] に従って返却する。

#### 2.9.49.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `git commit` または `git rev-parse` 失敗時 | `ERR-ENV-005` | 例外を送出し呼び出し元で隔離ロールバックする |

### 2.9.50 FN-AUT-170 promoteStackedBranchToLedger

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.50.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-170-IN01` | state / branch_ctx / issue_number / pbi_id / pr_draft_path / stage_b_review_summary / human_checks / head_sha / has_conflict / now_jst | 状態辞書、ブランチコンテキスト、識別子、PRドラフトパス、審査要約、人間確認事項、確定SHA、競合フラグ、基準JST日時 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.50.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-170-OUT01` | 登録済みスタックエントリ | `DAT-TYP-025` 形式12フィールド辞書 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.50.3 処理論理

1. 競合フラグ時は `'conflict'`、`human_checks` 非空時は `'needs_review'`、先頭（`stack_index == 0` かつ `base_branch == 'main'`）かつ `human_checks` 空時は `'ready_to_publish'`、2件目以降は `'waiting_parent'` を算出し、全12フィールドの `LocalStackEntry` を `state['local_stack']` へ追記・`state['stack_head_branch'] = head_branch` を更新して [[02_internal_interface_specification#2.247 INT-AUT-170 promoteStackedBranchToLedger|INT-AUT-170]] に従って返却する。

#### 2.9.50.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `head_branch` 未設定または必須項目欠落時 | `ERR-VAL-006` | `ValueError('[ERR-VAL-006] ...')` を送出する |

### 2.9.51 FN-AUT-171 isolateAndRollbackStackedBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.51.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-171-IN01` | repo_root / state / branch_ctx / issue_number / reason / now_jst | リポジトリルート、状態辞書、ブランチコンテキスト、Issue番号、隔離理由、基準JST日時 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F12]] |

#### 2.9.51.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-171-OUT01` | 隔離結果辞書 | `isolated`, `isolated_branch`, `restored_branch`, `cleaned_worktree` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F12]] |

#### 2.9.51.3 処理論理

1. `branch_ctx.get('active')` かつ `.git` 存在時、未コミット・未追跡差分が存在すれば `git stash push -u -m ...`（失敗時は `git reset --hard HEAD`＋`git clean -fd`）でクリーン化した上で失敗ブランチ自体はローカルに残置し、直前正常スタック先端 `rollback_branch`（空時は `main`）へ `git checkout` で復帰し、`state['escalated_stack_branches']` へ隔離記録を追記する（`local_stack[]` および `stack_head_branch` は昇格・変更しない）。その後 [[02_internal_interface_specification#2.248 INT-AUT-171 isolateAndRollbackStackedBranch|INT-AUT-171]] に従って返却する。

#### 2.9.51.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| クリーン化または復帰チェックアウト失敗時 | `ERR-ENV-005` | 隔離ログを記録した上で安全停止または例外通知する |

### 2.9.52 FN-AUT-172 resolveStackedBranchHumanChecks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.52.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-172-IN01` | state / issue_number / head_branch / resolution_note / now_jst | 状態辞書、対象Issue番号またはブランチ名、解消メモ、基準JST日時 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.52.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-172-OUT01` | 更新済みスタックエントリ | `resolved_human_checks` へ退避し `status` を遷移させた辞書 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.52.3 処理論理

1. `local_stack[]` から一致エントリを特定し、`status == 'conflict'` は `ERR-VAL-006` で拒否する。
2. 任意 `hc_ids` が指定された場合は一致する `hc_id` のみを `resolved_human_checks` 配列（`resolved_at_jst`, `resolution_note` 付与）へ移し残余を `human_checks` へ保持する（未指定時は全件退避して `human_checks = []`）。併せて `state['human_check_items']` の該当項目を `status = 'resolved'` へ更新する。
3. 未解消 `human_checks` が 0 件となった場合のみ当該エントリの現在 `status` を `stack_index == 0` なら `'ready_to_publish'`、それ以外は `'waiting_parent'` へ正式遷移させ（未解消項目が残る場合は `'needs_review'` を維持）、[[02_internal_interface_specification#2.249 INT-AUT-172 resolveStackedBranchHumanChecks|INT-AUT-172]] に沿って返却する。

#### 2.9.52.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象エントリ不在または `conflict` 状態時 | `ERR-VAL-006` | `ValueError('[ERR-VAL-006] ...')` を送出する |

### 2.9.53 FN-AUT-173 publishBottomStackBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.53.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-173-IN01` | repo_root / state / state_json_path / sync_origin_main / git_runner / urlopen_fn / identity_fetcher / github_token / now_jst | リポジトリルート、状態辞書、保存先パス、本流同期フラグ、注入モック関数群、トークン、JST日時 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.53.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-173-OUT01` | 公開結果辞書 | `published_issue`, `published_sha`, `comment_posted`, `issue_closed`, `restack_result`, `deleted_branch`, `api_comment_pending` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F13]] |

#### 2.9.53.3 処理論理

1. 順序・状態ガード: `local_stack[]` 非空、`stack_index == 0`、`base_branch == 'main'`、`status == 'ready_to_publish'` を検証する（`needs_review` / `waiting_parent` / `conflict` 等は迂回不可で `ERR-VAL-006` 拒否）。作業ツリーに定時レポート以外の未コミット差分があれば `ERR-ENV-005` 拒否。
2. オーナー限定安全ゲート: GitHubトークン存在確認、`GET /user`（または `identity_fetcher`）＋ `verifyGithubIdentityGate` 照合（外部コラボレーターや別アカウントは `ERR-ENV-005` / `IDENTITY-GATE-ABORT` 拒否）、`git config user.email` の `noreply` 確認、対象ブランチ差分（`git diff main...<head_branch>` の `+` 行）およびコミットメッセージ・完了コメント案のホスト絶対パス（誤検知を抑えたユーザーパス形式）・PII・秘密情報（`TOKEN_MASK_RE`/秘密鍵ヘッダ）・ハングル検査を実行する。
3. ローカル Squash Merge: `main` へチェックアウトし `pre_publish_main_sha` を記録。`sync_origin_main=True` かつ `origin` 存在時は `git fetch origin main` ＋ `git merge --ff-only origin/main` を実行（非FF時は `ERR-ENV-005`）。`git merge --squash <b1.head_branch>` を実行し、競合時は `git reset --hard HEAD` でクリーン化して `b1['status'] = 'conflict'` を保存後 `ERR-ENV-005` を送出。性質記号（`head_branch` 先頭種別から `feat`/`fix`/`docs`/`refactor`/`test`/`chore` 導出）を用い `[Squash]{性質記号}: {summary} (#{issue_num})`＋本文 `Closes #{issue_num}` でコミットして `published_sha` を取得する。
4. `git push origin main` と失敗保護: 公開専用ランナー経由で `git push origin main` を実行し（24H365D自律サイクル用 `_run_local_git_cmd` の遮断は不変）、失敗時は `git reset --hard <pre_publish_main_sha>` でローカル `main` を原状復帰して `ERR-ENV-005` を送出する。
5. 完了コメント投稿・クローズ保証・Restack・`b1` 削除: Push 成功後、`published_sha` 等を反映した `generateIssueCompletionCommentFile`（`FN-AUT-147`）出力を `validateDocumentFile`（`FN-AUT-146`）で検証し、`POST /issues/{num}/comments` で投稿、さらに `GET /issues/{num}` が未クローズなら `PATCH /issues/{num}`（`state="closed"`）を実行する。API失敗時も `published_sha` を `published_stack_history` へ記録し `b1` を `local_stack[]` から除去して二重公開を防止する。続いて `restackUpperStackBranches`（`FN-AUT-174`）で残存上位を新 `main` 上へ再配置し、Restack が競合しなかった場合のみ `git branch -D <b1.head_branch>` で公開済み `b1` を削除し `daemon_state.json` を原子的保存して [[02_internal_interface_specification#2.250 INT-AUT-173 publishBottomStackBranch|INT-AUT-173]] に沿って返却する。

#### 2.9.53.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| スタック空・先頭以外・`status != 'ready_to_publish'` 時 | `ERR-VAL-006` | `ValueError` を送出し、`push`・API呼出 0 回で拒否する |
| 認証/トークン/メール/安全スキャン違反・`merge --squash` 競合・`push` 失敗時 | `ERR-ENV-005` | 必要に応じ `git reset --hard` ロールバック後に `ValueError` を送出する |

### 2.9.54 FN-AUT-174 restackUpperStackBranches

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.54.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-174-IN01` | repo_root / state / new_root_base_branch / initial_old_base_sha / start_index / git_runner | リポジトリルート、状態辞書、新基準親ブランチ、旧親SHA、開始インデックス、Git実行関数 | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.54.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-174-OUT01` | Restack結果辞書 | `status`, `rebased_branches`, `conflict_branch`, `stack_head_branch` | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.9.54.3 処理論理

1. `start_index` から末尾までの残存エントリを順に走査し、`git rebase --onto <current_parent_branch> <old_parent_sha> <entry.head_branch>` を実行する。
2. 成功時はエントリの `stack_index`, `base_branch`, `base_sha`, `head_sha`, `status`（未解消 `human_checks` 残存時は `'needs_review'`、それ以外は `stack_index == 0` なら `'ready_to_publish'`・以降は `'waiting_parent'`）を更新し、次段へ連鎖する。
3. コンフリクト検知時は即座に `git rebase --abort` を実行して原状復帰し、該当エントリの `status` を `'conflict'` に設定して以降のリベースを打ち切り、安全ブランチへチェックアウトして `status='CONFLICT'` を返却する。最後に `stack_head_branch` を再計算して [[02_internal_interface_specification#2.251 INT-AUT-174 restackUpperStackBranches|INT-AUT-174]] に沿って返す。

#### 2.9.54.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 作業ツリー汚染・親ブランチ不在時 | `ERR-ENV-005` | `ValueError` を送出する |
| `git rebase --onto` コンフリクト発生時 | `ERR-ENV-005` | `git rebase --abort` 後に `status='conflict'` 記録および `CONFLICT` 結果を返却する |

### 2.9.55 FN-AUT-175 dropAndRestackBranch

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.55.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-175-IN01` | repo_root / state / issue_number / head_branch / delete_branch / reason / state_json_path / git_runner | リポジトリルート、状態辞書、対象Issueまたはブランチ名、削除フラグ、理由、状態保存先、Git実行関数 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.55.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-175-OUT01` | Drop・再スタック結果辞書 | `dropped_entry`, `deleted_branch`, `restack_result`, `stack_head_branch` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.9.55.3 処理論理

1. `local_stack[]` から対象エントリを検索して取り除き（不在時は `ERR-VAL-006`）、既定では `escalated_stack_branches` へ隔離履歴として追記する。
2. 取り除いた位置 `idx` の直前親ブランチ（`idx == 0` なら `main`、それ以外は `local_stack[idx - 1].head_branch`）と除去エントリの `head_sha` を基点に `restackUpperStackBranches`（`FN-AUT-174`）を呼び出して後続を再連鎖し、末尾削除時は `stack_head_branch` を新末尾（空なら `""`）へ更新する。`delete_branch=True` かつ競合なしで完了した場合のみ `git branch -D` でローカルブランチを削除し、原子的保存後に [[02_internal_interface_specification#2.252 INT-AUT-175 dropAndRestackBranch|INT-AUT-175]] に沿って返す。

#### 2.9.55.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象エントリ不在時 | `ERR-VAL-006` | `ValueError` を送出する |
| 作業ツリー汚染・親ブランチチェックアウト失敗時 | `ERR-ENV-005` | `ValueError` を送出する |

### 2.9.56 FN-AUT-177 applyPendingStackDirectives

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.56.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-177-IN01` | repo_root / state / git_runner / now_jst / verbose | リポジトリルート、状態辞書、Git実行関数、基準JST日時、ログ出力フラグ | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F14]] |

#### 2.9.56.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-177-OUT01` | 適用結果辞書 | `applied_directives`, `skipped_duplicates`, `errors` を含む結果辞書 | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011-F14]] |

#### 2.9.56.3 処理論理

1. `state['pending_stack_directives']`（各要素 `{ directive_key, kind, target, source_id }`）および `approved_ids` に基づき、`state['processed_stack_directives']` に含まれる指紋（レポート単位＋指示種別＋対象＋発生順）はスキップして1回限り冪等実行する。
2. `[APPROVE: HC-xxx]` および `[RESOLVE: <HC_ID>]` は `local_stack[]` 上の一致 `hc_id` を保持するエントリに対して `resolveStackedBranchHumanChecks(..., hc_ids={hc_id})` を呼び出して個別解消する。
3. `[DROP: #xx / branch]` は安全側既定値 `delete_branch=False` で `dropAndRestackBranch` を呼び出し、`escalated_stack_branches` への隔離退避と後続ブランチの再スタックを実行する。
4. `[RESTACK]`（および `[RESTACK: #xx]`）は `restackUpperStackBranches` を呼び出して `main` 基準（または指定対象以降）の再スタックを実行する。対象不在・コンフリクト・Git失敗時は例外停止せず警告ログと `errors` / `escalated_issues` / `conflict` 状態へ安全フォールバック記録し、実行済みキーを `processed_stack_directives` へ確定して [[02_internal_interface_specification#2.254 INT-AUT-177 applyPendingStackDirectives|INT-AUT-177]] に沿って返す。

#### 2.9.56.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象Issue/ブランチ不在またはリベース競合時 | `ERR-VAL-006` | デーモンを異常終了させず警告記録・`conflict` 保存の上で処理済み指紋を記録する |

### 2.9.57 FN-AUT-178 validateRepositoriesConcurrencyPolicy

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.57.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-178-IN01` | branch_strategy / repositories | ブランチ戦略文字列およびリポジトリ設定配列 | 必須 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F06]] |

#### 2.9.57.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-178-OUT01` | 検証済み戦略・合算並行数 | `(resolved_strategy, total_enabled_concurrency)` タプル | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F10]] |

#### 2.9.57.3 処理論理

1. `validateBranchStrategyAndConcurrency`（`FN-AUT-167`）で `branch_strategy` を検証し、`repositories` の全要素について `max_concurrent_issues` が `bool`/`float`/非整数でない `1〜10` の整数であることを検査する。
2. `enabled` が真である各要素について、`resolved_strategy == 'local_stacked'` かつ `conc > 1` ならリポジトリ単位制約違反として `[ERR-VAL-006]` を送出し、さらに有効リポジトリ合算値 `total_enabled_concurrency` が `10` を超過する場合もPC物理リソース保護のため `[ERR-VAL-006]` を送出する（別リポジトリ間は `local_stacked` 時も各 `1` ずつ並行可、合算最大 `10`）。
3. `(resolved_strategy, total_enabled_concurrency)` を [[02_internal_interface_specification#2.255 INT-AUT-178 validateRepositoriesConcurrencyPolicy|INT-AUT-178]] に沿って返却する。

#### 2.9.57.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `branch_strategy` 不正、`bool`/`float`/非数値、`1〜10` 範囲外、`local_stacked` 時有効リポジトリ `> 1`、または有効リポジトリ合算 `> 10` 時 | `ERR-VAL-006` | `ValueError('[ERR-VAL-006] ...')` を送出する |

### 2.9.58 FN-AUT-179 buildIssueCompletionCommentText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.9 PRG-AUT-003 常駐Pythonオーケストレーターデーモン|PRG-AUT-003]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.9.58.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-179-IN01` | 完了コメント構築パラメータ | `repo_root`, `issue_info`, `pbi_id`, `pbi_rel_path`, `pr_number`, `published_commit_sha`, `target_branch`, 各種要約引数 | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026-F06]] |

#### 2.9.58.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-179-OUT01` | 完了コメントMarkdown文字列 | 全6章置換済みMarkdownテキスト（ディスク書込なし） | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026-F06]] |

#### 2.9.58.3 処理論理

1. `resolveConfiguredRepoPath`（`FN-AUT-111`）で `docs/templates/tpl_95_issue_completion_comment.md` を安全解決し、PBI `## 0. 解説` の4項目および任意引数（`published_commit_sha`, `target_branch`, `change_summary`, `changed_areas`, `build_status`, `test_summary`, `rtm_summary`, `stage_b_review_decision`, `stage_b_review_counts`, `should_followups`, `q09_compliance_note`）を用いて全プレースホルダを置換し、ディスクへ一切ファイルを書き出さずに [[02_internal_interface_specification#2.256 INT-AUT-179 buildIssueCompletionCommentText|INT-AUT-179]] に従って文字列を返却する（`SHOULD-2` 非汚染プレビュー分離）。

#### 2.9.58.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| テンプレートパス境界違反時 | `ERR-VAL-006` | `ValueError('[ERR-VAL-006] ...')` を送出する |

## 2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール|MOD-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/autonomous_gui_server.py` |
| 所属モジュール | `MOD-AUT-002` |

### 2.10.1 FN-AUT-008 buildDashboardSnapshot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-008-IN01` | 集約対象設定とリポジトリフィルタ | リポジトリルート、設定JSON、選択中 `repo_id`（`ALL` または `owner/repo`） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.10.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-008-OUT01` | 統合スナップショット辞書 | KPI、リポジトリ要約、Issue・PRパイプラインカード一覧、および環境健全性サマリー | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012]] |

#### 2.10.1.3 処理論理

1. `autonomous_config.json` から `repositories[]`（未定義時は既定の単一リポジトリ `N-Y-Public/marp-slide-mcp` を自動補完）および `daemon`・`gui_server`（`done_lane_max_items` 既定 10・範囲 1〜50）設定を読み込む。`daemon.pr_drafts_dir` および各 `repositories[].state_file_path` は `resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決し、リポジトリ外脱出・絶対パス・NUL文字時は `ERR-VAL-006` で遮断する。
2. 各リポジトリの `daemon_state.json`（後方互換モード時はルート状態ファイル）から `active_sessions`、`worker_history`、`completed_issues`、`escalated_issues`、`in_progress_issues`、`generated_prs`、`human_check_items`、`stage_b_review_results` を読み取る。`human_check_items` のうち `status == "pending"` の項目を選択フィルタ対象リポジトリ分だけ `pending_human_checks` へ収集し、`kpi_summary.pending_decisions_count = len(pending_reports) + len(pending_human_checks)` とし、`pending_reports` または `pending_human_checks` が存在する場合は `global_signal_level` を `"ACTION_REQUIRED"` とする。また、各 Issue カードごとに `stage_b_review_results`（無ければ `worker_history` の `stage == "stage_b_review"` 最新記録）から `stage_b_review_summary` と `latest_sb_outcome` を抽出し、`escalated_issues` 在籍時は `latest_sb_outcome == "STAGE_B_REVIEW_REJECTED_SKIPPED"` で `stage_b_review_status = "STAGE_B_REVIEW_REJECTED_SKIPPED"` / `display_status = "隔離"`、`latest_sb_outcome == "STAGE_B_REVIEW_ESCALATED"` で `stage_b_review_status = "STAGE_B_REVIEW_ESCALATED"` / `display_status = "要判断"`、それ以外の保留時で `has_pending_hc` が真のときは `stage_b_review_status = ""` のまま `display_status = "要判断"`、それ以外は `"保留・隔離"` とする。`active_sessions` または `in_progress_issues` で `current_stage == "stage_b_review"` のときは `stage_status = "reviewing"` / `display_status = "最終審査中"` とする。
3. GitHub REST API キャッシュ（TTL 30秒、`kind="issues"`, `"pulls"`, `"closed_issues"`, `"closed_pulls"`）から Open Issue 一覧・Open PR 一覧を取得し、続けて `closed_issues`（`FN-AUT-143`）と `closed_pulls`（`FN-AUT-144`）をそれぞれ独立した `try/except` ブロックで取得する（`closed_pulls` 失敗時でも `closed_issues` 表示を継続する）。オンライン取得成功時（`github_closed_issues_fetcher` がリストを返却した場合、または `fetch_github=True` かつ `enabled=True` かつ `github_issues_fetcher is None` で `FN-AUT-143` 取得が成功した場合）は `closed_issues_online = True` として GitHub Closed Issue（`(closed_at, updated_at, number)` 降順上位 `done_lane_max_items` 件）を完了レーンの一次データソースとし、ローカル `completed_issues` による固定タイトル補完を抑止する（オンライン 0 件時もローカルへフォールバックしない）。通信障害・`fetch_github=False`・無効リポジトリ・既存モックテスト互換（`github_issues_fetcher` 注入かつ `github_closed_issues_fetcher` 未注入）時は `closed_issues_online = False` としてローカル `completed_issues`（直近最大 `done_lane_max_items` 件）へ安全フォールバックする。
4. Open Issue と Closed Issue の双方に出現した再オープン Issue は Open を優先して `closed_issue_nums` から除外する。一方、`closed_issues_online == True` かつ `issue_no in closed_issue_nums` の GitHub 確認済み Closed Issue については、過去のローカル `escalated_set`・`in_progress_set`・`pr_draft_issues`・`linked_pr` より優先して常に `current_stage = "completed"`・`stage_status = "passed"`・`progress_percent = 100` とし、`linked_pr` 不在時にローカル `pr_drafts` から `pr_state = "draft"` へ誤補完せず `"none"` とする。関連 PR は Open Issue には Open/Draft PR のみ、Closed Issue には Open/Draft PR 優先→Closed PR（`merged` 優先・新しい PR 番号優先）を紐付ける。`kpi_summary.open_prs_count` は Open PR 件数のみ、`repo_open_count` は `state != "closed"` かつ `closed_issue_nums` 外のみを集計する。`done_pr` レーンカードは `dod_pr` の後に `completed` を `(closed_at, updated_at, issue_number)` 降順で整列する。また、`resolveEffectiveSandboxPolicy`（`FN-AUT-109` へ `runtime_daemon["execution_mode"]` を伝搬）と `evaluateSessionsWithAutoQuarantine`（`FN-AUT-110`）を適用して `active_sessions` とアイドル制御層を同一ポリシーで4層検査し、状態変化時のみ `notify_sse_subscribers()` を発火して `sandbox_summary`（後方互換フィールド `quarantined_count` を含む）へ反映する。
5. `buildLocalStackGuiItems`（`FN-AUT-180`）を呼び出し、プライマリ状態ファイル（`primary_state`、マルチリポジトリ構成時は `repositories[0]` 側の状態ファイルを `local_stack[]` の正本とする — `SHOULD-3`）から層順 `local_stack[]`（`layer_number`, `publishable`, `diff_stat` 付き）を構築して `snapshot["local_stack"]` へ統合し、ホスト絶対パスとPIIを正規表現でマスクした上で `DAT-TYP-012` 形式のスナップショット辞書を返却する。

#### 2.10.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GitHub REST API タイムアウトまたはオフライン | `ERR-SYS-999` | 空のPR一覧およびローカル状態JSONのみで縮退応答を返しサーバーを停止しない |
| `daemon.pr_drafts_dir` または `repositories[].state_file_path` 境界違反時 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外参照を遮断する |

### 2.10.2 FN-AUT-009 appendReportReplyAndSyncState

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-009-IN01` | レポートIDおよびメンテナー返答 | `report_id`（日報または週報ID）および返答コメントテキスト | 必須 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014]] |

#### 2.10.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-009-OUT01` | 更新済み返答状態辞書 | 保存先相対パス、更新後返答ステータス、および `daemon_state.json` 同期結果 | 必須 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014]] |

#### 2.10.2.3 処理論理

1. `report_id` が正規表現 `^(?:DR-\d{8}-(?:AM|MD|PM)|WR-\d{4}-W\d{2})$` に一致するか検証し、`resolveReportFilePath`（`FN-AUT-050`）で設定 `daily_report.output_dir` / `weekly_report.output_dir` 配下の実在ファイルを解決する（正規化パスが許可ディレクトリ外の場合は `ERR-VAL-006` で拒否する）。また、種別判定（`"daily"` / `"weekly"`）は親ディレクトリ名ではなく `str(report_id or "").strip().startswith("DR-")` で判定する。
2. `findFeedbackSectionSpan()`（`FN-AUT-191`）でコメント記入欄セクション範囲を特定し、置換対象をセクション内へ限定する（本文引用内の同一文字列を破壊しない）。種別 `r_type` に対応する `getUnfilledFeedbackMarker(r_type)` がセクション内にあれば `getFilledFeedbackMarker(r_type)`＋改行＋JSTタイムスタンプ付きGUI返答行へ置換する。対象種別のマーカーが不在時は他種別の未記入マーカーをセクション内で検査し、該当時は元ラベル（`getFilledFeedbackMarker(other_type)`）を保持したまま置換する。未記入マーカー不在時（2回目以降）はセクション終端直前へ追記し、見出し自体が不在の場合は適切なセクション見出しを追加して末尾へ書き込む。
3. 追記テキストに `[APPROVE: ...]`、`[REJECT: ...]`、`[PRIORITY: #xx]` の指示タグが含まれる場合のみ `apply_maintainer_feedback` を呼び出して `daemon.state_file_path`（`state_json_path` 省略時は `FN-AUT-111` で安全解決）を原子的書き込み（一時ファイル置換）で更新する。タグを含まない自由記述コメントの場合は状態管理配列を変更せず `report_replies` のみ更新する。
4. 更新後の `DAT-TYP-014` 辞書を返却する。

#### 2.10.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正 `report_id` またはパストラバーサル検知 | `ERR-VAL-006` | HTTP 400/403 構造化JSONエラーを返却しファイル書込みを行わない |
| 対象レポートファイル不在 | `ERR-NOT-002` | HTTP 404 構造化JSONエラーを返却する |

### 2.10.3 FN-AUT-010 handleGuiHttpRequest

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-010-IN01` | HTTPリクエスト情報 | HTTPメソッド、パス、Origin/Authorizationヘッダ、およびJSONボディ | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.10.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-010-OUT01` | HTTPまたはSSEレスポンス | ステータスコード、JSON/HTML/SSEボディ、およびセキュリティヘッダ | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012]] |

#### 2.10.3.3 処理論理

1. `AUTONOMOUS_GUI_TOKEN` が設定されている場合は全 `/api/` リクエストに対して `Authorization: Bearer <token>` を定数時間比較で検証し、変更系（`POST` / `PUT`）リクエストに対して `Origin` または `Referer` が `allowed_origins` と一致するか検査する（`GET` リクエストはブラウザの同一オリジン遷移で `Origin` ヘッダが省略される場合があるため、`Origin`/`Referer` が付与された場合のみ `allowed_origins` と照合する — `SHOULD-3`）。
2. 静的配信パス（`/`, `/app.js`, `/styles.css`）は `gui/` 配下へ厳格に正規化解決し、ディレクトリ外参照を遮断する。
3. ルーティング本体 `try:` ブロック内で `/healthz`（稼働確認応答）の直後に `state_json_path` 省略時の `daemon.state_file_path` を `FN-AUT-111` で安全解決し（不正時はHTTP `403` `ERR-VAL-006` JSON、ホスト絶対パス非露出を返却）、`/api/v1/overview`（任意注入 `github_closed_issues_fetcher` / `github_closed_pulls_fetcher` の `buildDashboardSnapshot` 伝播を含む）, `/api/v1/reports`, `/api/v1/reports/{id}/reply`, `/api/v1/environments`, `/api/v1/environments/{id}/quarantine`（`pid` 任意指定時は `bool`・非整数・`<= 0` を HTTP `400 ERR-VAL-006` で拒否し、未指定時は対象セッションの `worker_pid`〔`pid_kind == "worker_subprocess"` 時のみ〕を解決し、`protected_pids` へ自己PID・`runtime_daemon["pid"]`・`daemon.pid.json`・`sess["daemon_pid"]` を設定して `quarantineEscapedWorker` `FN-AUT-012` へ委譲）, `/api/v1/events`, `/api/v1/config`（`GET` は `daemon`［`branch_strategy`, `poll_interval_seconds`, `max_concurrent_issues`, `github_repo`, `active_agent_provider`, `active_model_name`, `active_thinking_level`］・`daemon_running`・`repositories[]`・`agent_providers_catalog`・`standard_workflow_stages`・`recommended_hybrid_preset` を返却し、`PUT /api/v1/config/repositories` は `updateRepositoriesConfig` へ委譲）, `/healthz`, `/api/v1/daemon/*`（`GET /api/v1/daemon/status?provider=` のプロバイダ別プリフライト応答含む）, `/api/v1/server/shutdown`, `/api/v1/server/restart`, ならびにローカルスタックAPI群（`GET /api/v1/stack/{issue_number}/diff` → `getLocalStackDiffPayload` `FN-AUT-181`、`POST /api/v1/stack/publish-bottom`, `POST /api/v1/stack/{issue_number}/resolve-review`, `POST /api/v1/stack/{issue_number}/drop`, `POST /api/v1/stack/restack` → `executeLocalStackGuiAction` `FN-AUT-182`）を各ハンドラ関数へルーティングする。`ValueError` 捕捉時はメッセージ先頭の構造化エラーコードを判定し、`[ERR-ENV-005]` は `error_code: "ERR-ENV-005"`（HTTP `409`）、`[ERR-VAL-005]` は `error_code: "ERR-VAL-005"`（HTTP `400`）、`[ERR-VAL-007]` は `error_code: "ERR-VAL-007"`（HTTP `409`）、それ以外は従来どおり `ERR-VAL-006`（境界外403/その他400）へ正確に写像する（`SHOULD-1`）。全応答からホスト絶対パスを除去してJSONまたはSSEで返却する。

#### 2.10.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| トークン不一致、Origin不正、静的パス逸脱、または設定パス（`daemon.state_file_path` 等）境界違反 | `ERR-VAL-006` | HTTP 401 または 403 構造化JSONエラー（ホスト絶対パス非露出）を返却する |
| 未定義APIパスまたは予期しない例外 | `ERR-SYS-999` | HTTP 404 または 500 構造化JSONエラーを返却しサーバープロセスを維持する |


### 2.10.4 FN-AUT-041 notifySseSubscribers

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.10.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-041-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.4.3 処理論理

1. 入力パラメータ（なし）を受け取り、状態変更発生時にSSE購読中の全クライアントへ更新を通知する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.111 INT-AUT-039 notifySseSubscribers|INT-AUT-039]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| SSE条件変数通知失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.5 FN-AUT-042 loadGuiConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-042-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-042-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.5.3 処理論理

1. 入力パラメータ（`repo_root`）を受け取り、GUIサーバー（`done_lane_max_items` の既定値 `10`・`1`〜`50` 正規化含む）・マルチリポジトリ（`model_name`, `thinking_level` 補完含む）・環境監視の設定を既定値補完付きで読み込む補助関数です。
2. 各リポジトリエントリおよび既定リポジトリの `model_name` 補完にあたっては、旧ハードコード値 `"Gemini 3.8"` を使用せず、`get_provider_model_catalog(repo_root)` から対象プロバイダ（`active_agent_provider`）の `default_model`（未定義時は `models[0]["id"]`、未知プロバイダまたは取得不能時は安全フォールバック `""`）を動的解決する。`entry` に `model_name` キーが存在しない場合だけでなく `model_name: null`（`None`）の場合も動的解決した既定モデル名で補完し、空文字 `""` が明示されている場合は有効なモデルID（例: `CLI既定モデル`）としてそのまま保持する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.112 INT-AUT-040 loadGuiConfig|INT-AUT-040]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GUI設定マージ異常時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.6 FN-AUT-043 fetchOpenPullsFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-043-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-043-IN02` | github_repoパラメータ | 入力パラメータ `github_repo` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-043-IN03` | timeout_secパラメータ | 入力パラメータ `timeout_sec` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-043-IN04` | urlopen_fnパラメータ | 入力パラメータ `urlopen_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-043-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.6.3 処理論理

1. 入力パラメータ（`repo_root`, `github_repo`, `timeout_sec`, `urlopen_fn`）を受け取り、GitHub REST API からオープン中Pull Request一覧を取得する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.113 INT-AUT-041 fetchOpenPullsFromGithub|INT-AUT-041]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GitHub Pulls API通信失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.7 FN-AUT-044 getCachedGithubItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-044-IN01` | kindパラメータ | 入力パラメータ `kind` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-044-IN02` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-044-IN03` | repo_idパラメータ | 入力パラメータ `repo_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-044-IN04` | ttl_secondsパラメータ | 入力パラメータ `ttl_seconds` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-044-IN05` | fetcher_fnパラメータ | 入力パラメータ `fetcher_fn` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-044-IN06` | use_cacheパラメータ | 入力パラメータ `use_cache` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-044-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.7.3 処理論理

1. 入力パラメータ（`kind`, `repo_root`, `repo_id`, `ttl_seconds`, `fetcher_fn`, `use_cache`）を受け取り、TTLキャッシュ付きで対象リポジトリのOpen IssueおよびOpen PRを取得する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.114 INT-AUT-042 getCachedGithubItems|INT-AUT-042]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| TTLキャッシュ参照または再取得失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.8 FN-AUT-045 loadStateFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-045-IN01` | state_pathパラメータ | 入力パラメータ `state_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-045-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.8.3 処理論理

1. 入力パラメータ（`state_path`, `max_retries=4`, `base_delay_sec=0.03`, `sleep_fn`）を受け取り、ファイルが存在する場合はUTF-8 BOM対応でJSONを読み込み `normalize_daemon_state` で正規化する。
2. 読込時の `PermissionError`・`winerror in (5, 32)`・`errno in (EACCES, EBUSY)` または部分読取時の `json.JSONDecodeError` 発生時は最大4回（指数バックオフ `base_delay_sec * (2 ** attempt)` 秒）再試行し、ファイル不在時または全試行失敗時のみ既定の空状態辞書へフォールバックする。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.115 INT-AUT-043 loadStateFile|INT-AUT-043]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態JSON不在または破損時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.9 FN-AUT-046 computeElapsedSeconds

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-046-IN01` | started_at_jstパラメータ | 入力パラメータ `started_at_jst` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-046-IN02` | now_dtパラメータ | 入力パラメータ `now_dt` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-046-IN03` | fallback_elapsedパラメータ | 入力パラメータ `fallback_elapsed` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-046-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.9.3 処理論理

1. 入力パラメータ（`started_at_jst`, `now_dt`, `fallback_elapsed`）を受け取り、ISO8601 JST日時文字列から基準日時までの経過秒数を安全に算出する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.116 INT-AUT-044 computeElapsedSeconds|INT-AUT-044]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ISO8601時刻解析失敗時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.10 FN-AUT-047 mapStageToKanban

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-047-IN01` | current_stageパラメータ | 入力パラメータ `current_stage` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-047-IN02` | stage_statusパラメータ | 入力パラメータ `stage_status` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-047-OUT01` | 実行結果 | 返却値（`Tuple[str, int]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.10.3 処理論理

1. 入力パラメータ（`current_stage`, `stage_status`）を受け取り、ステージ名から4列カンバン（`waiting` / `design_review` / `implement_verify` / `done_pr`）と進捗率へ写像する（`PBI_APPROVAL_PENDING` / `B1-Req`〜`B3-Detail` は `design_review`、`B4-Impl`〜`B6-RTM` は `implement_verify`、`dod` は `("implement_verify", 85)`、`stage_b_review` は `("implement_verify", 87)` へ写像する）。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.117 INT-AUT-045 mapStageToKanban|INT-AUT-045]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未定義工程ステータス入力時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.11 FN-AUT-048 parseReportFile

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-048-IN01` | file_pathパラメータ | 入力パラメータ `file_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-048-IN02` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-048-IN03` | report_typeパラメータ | 入力パラメータ `report_type` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-048-IN04` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-048-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.11.3 処理論理

1. 入力パラメータ（`file_path`, `repo_root`, `report_type`, `state`）を受け取り、レポートMarkdownファイルのFrontmatterおよびファイル名から `report_id`・`date_or_week`・`slot_label` を解決する。日報の `slot_label` 解決は `generate_reports.py` の `DEFAULT_DAILY_SLOT_DEFS` / `DAILY_SLOT_MAP` を正本とし、Frontmatter の `slot` キー（`'morning'` / `'midday'` / `'evening'`）を優先参照し、不在・未知値時のみ `slot_code` → `report_id` 末尾コードの順で後方互換フォールバックする。
2. エスカレーション判定前に本文からコードフェンスブロック（`` ```...``` ``）、複数行を含むHTMLコメント（`<!-- ... -->`）、閉じタグ欠落コメント行（行頭 `<!--`）、およびMarkdown引用説明行（行頭 `>`）を除外した実本文を生成する（テーブルセル内のバッククォート付き確定仮定ID `` `ASM-001` `` は保持する）。
3. 実本文に対して `ESCALATE`・`承認待ち`・`要判断`・`\bASM-\d{3}\b` の出現件数を算出し、「保留事項なし」のみかつ確定仮定ID・要判断語・承認待ち・`ESCALATE` 不在時は0件へ補正する。
4. 返答状態は、`state["report_replies"]` 記録ありまたは `reportHasReply(raw_text, report_type)`（`FN-AUT-193`）が `True` の場合は `replied`、未返答かつ実本文にエスカレーションまたは確定仮定ID（`\bASM-\d{3}\b`）が1件以上存在する場合は `pending_decision`、0件の場合は `acknowledged` へ分類し（拡張日報 `### 3.3` の空スタック時中立行で誤って `pending_decision` にしない）、`file_rel_path` は `file_path.resolve().relative_to(repo_root.resolve()).as_posix()` で正規化算出して [[02_internal_interface_specification#2.118 INT-AUT-046 parseReportFile|INT-AUT-046]] の仕様に沿ってサニタイズ済み辞書を返却する。また `DIRECTIVE_TAG_RE` は `[APPROVE: ...]`, `[REJECT: ...]`, `[PRIORITY: ...]`, 引数なし `[RESTACK]` を含む `[RESTACK...]`, `[DROP: ...]`, `[RESOLVE: ...]` を捕捉し、GUI返答同期時に状態へ即時反映する。

#### 2.10.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| レポートMarkdown読込失敗時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.12 FN-AUT-049 listAllReports

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-049-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-049-IN02` | stateパラメータ | 入力パラメータ `state` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-049-IN03` | report_type_filterパラメータ | 入力パラメータ `report_type_filter` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-049-IN04` | include_bodyパラメータ | 入力パラメータ `include_body` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-049-OUT01` | 実行結果 | 返却値（`List[Dict[str, Any]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.12.3 処理論理

1. 入力パラメータ（`repo_root`, `state`, `report_type_filter`, `include_body`）を受け取り、`loadGuiConfig` から `daily_report.output_dir`（既定 `docs/reports/daily`）および `weekly_report.output_dir`（既定 `docs/reports/weekly`）を取得して `resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決した各ディレクトリ配下の全レポート一覧を新しい順で収集する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.119 INT-AUT-047 listAllReports|INT-AUT-047]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| レポートディレクトリ不在時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| 設定 `output_dir` がNUL文字・絶対パス・リポジトリ外脱出を含む場合 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外参照を遮断する |

### 2.10.13 FN-AUT-050 resolveReportFilePath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-050-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-050-IN02` | report_idパラメータ | 入力パラメータ `report_id` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-050-OUT01` | 実行結果 | 返却値（`Path` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.13.3 処理論理

1. 入力パラメータ（`repo_root`, `report_id`）を受け取り、`report_id` の書式検証後、`loadGuiConfig` から `daily_report.output_dir` / `weekly_report.output_dir` を取得して `resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決した許可ディレクトリ配下の実ファイルパスを解決する（`cand.is_relative_to(allowed_dir)` 検証およびFrontmatter補完走査を含む）。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.120 INT-AUT-048 resolveReportFilePath|INT-AUT-048]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正レポートIDまたはパストラバーサル検知時 | `ERR-VAL-006` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.14 FN-AUT-051 atomicWriteText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-051-IN01` | target_pathパラメータ | 入力パラメータ `target_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-051-IN02` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-051-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.14.3 処理論理

1. 入力パラメータ（`target_path`, `text`）を受け取り、Markdownファイルを一時ファイル置換で原子的にUTF-8保存する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.121 INT-AUT-049 atomicWriteText|INT-AUT-049]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 一時ファイル書込または原子置換失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.15 FN-AUT-052 jsonResponse

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-052-IN01` | status_codeパラメータ | 入力パラメータ `status_code` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-052-IN02` | payloadパラメータ | 入力パラメータ `payload` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-052-OUT01` | 実行結果 | 返却値（`Tuple[int, str, bytes, Dict[str, str]]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.15.3 処理論理

1. 入力パラメータ（`status_code`, `payload`）を受け取り、JSONエラーレスポンスバイト列とステータスを構築する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.122 INT-AUT-050 jsonResponse|INT-AUT-050]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| JSONシリアライズ失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.16 FN-AUT-053 updateRepositoriesConfig

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-053-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-053-IN02` | body_objパラメータ | 入力パラメータ `body_obj` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-053-OUT01` | 実行結果 | 返却値（`Dict[str, Any]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.16.3 処理論理

1. 入力パラメータ（`repo_root`, `body_obj`）を受け取り、唯一の変更窓口（`PUT /api/v1/config/repositories`）として `scripts/autonomous_config.json` を検証・原子的更新する補助関数です。`body_obj["daemon"]`（またはトップレベル `branch_strategy` / `poll_interval_seconds`）が指定された場合、`branch_strategy`（非文字列・空文字・`'local_stacked'`/`'current_branch'` 外は `[ERR-VAL-006]`）と `poll_interval_seconds`（`5〜3600`、`bool` 不可）を検証します。各リポジトリ要素について `local_rel_path`・`state_file_path` に対して `resolveConfiguredRepoPath`（`FN-AUT-111`）で境界検証し、`max_concurrent_issues` に対する `bool`/`float`/非数値・範囲外を排除しつつ `validateRepositoriesConcurrencyPolicy`（`FN-AUT-178`）でリポジトリ単位制約（`local_stacked` 時は全有効リポジトリ各 `1`）と全有効リポジトリ合算物理上限（`1〜10`）を検証します。`active_agent_provider`・`model_name`・`thinking_level`・`stage_agents`（`FN-AUT-153`）を検証した後、`daemon.*`（`branch_strategy`, `poll_interval_seconds`, `github_repo`, `max_concurrent_issues`, `active_*`）と `repositories[0].*` を同期して `_atomic_write_json` で正本ファイルを更新し（検証失敗時はファイルを書き換えず `ERR-VAL-006`、想定外例外時は親ハンドラで HTTP 500 `ERR-SYS-999` 捕捉）、`daemon`・`repositories`・`sandbox_monitor` サマリーを返却します。

#### 2.10.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| リポジトリ設定書式・`branch_strategy`・型不正（`bool`/`float`）・リポジトリ単位/合算並行上限・パス検証違反時 | `ERR-VAL-006` | `ValueError` を送出してHTTP 400返却し設定ファイルを非破壊とする |
| 原子的ファイル書込等で想定外例外発生時 | `ERR-SYS-999` | 上位ハンドラがHTTP 500構造化JSONで捕捉する |

### 2.10.17 FN-AUT-054 createGuiHttpServer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-054-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN02` | hostパラメータ | 入力パラメータ `host` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN03` | portパラメータ | 入力パラメータ `port` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN04` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN05` | fetch_githubパラメータ | 入力パラメータ `fetch_github` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN06` | github_issues_fetcherパラメータ | 入力パラメータ `github_issues_fetcher` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN07` | github_prs_fetcherパラメータ | 入力パラメータ `github_prs_fetcher` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN08` | github_closed_issues_fetcherパラメータ | 任意注入のClosed Issue取得関数 `github_closed_issues_fetcher` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-054-IN09` | github_closed_pulls_fetcherパラメータ | 任意注入のClosed PR取得関数 `github_closed_pulls_fetcher` | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-054-OUT01` | 実行結果 | 返却値（`ThreadingHTTPServer` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.17.3 処理論理

1. 入力パラメータ（`repo_root`, `host`, `port`, `state_json_path`, `fetch_github`, `github_issues_fetcher`, `github_prs_fetcher`, `github_closed_issues_fetcher`, `github_closed_pulls_fetcher`）を受け取り、起動時固定の `server_meta`（`code_signature`, `repo_root_digest`, `pid`, `execution_mode`, `started_at_jst`, `shutdown_supported=True`）および非同期 `shutdown` / `restart` コールバックを備えたスレッド対応GUI HTTP/SSEサーバーを生成し、`/api/v1/overview` および `/api/v1/events` のスナップショット構築へ全フェッチャーを伝播する。
2. `GET /api/v1/events` のSSEループでは、200応答ヘッダ送信前に `getStateFileSignature`（`FN-AUT-107`）による初回署名取得を試行し、`daemon.state_file_path` 境界違反（`ValueError`）時はHTTP `403` `ERR-VAL-006` JSON（ホスト絶対パス非露出）を返却する。正常時は1秒間隔で `daemon_state.json` の更新署名 `(st_mtime_ns, st_size)` を監視し、別プロセス更新検知時に `event: snapshot` を即時プッシュし、変化なしの期間は既定ハートビート間隔（`hb_sec`）で `: heartbeat` を維持する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.125 INT-AUT-052 createGuiHttpServer|INT-AUT-052]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ソケットバインド失敗時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| SSE接続時に設定 `daemon.state_file_path` がリポジトリ境界外または不正パスの場合 | `ERR-VAL-006` | 200応答前にHTTP `403` 構造化JSONエラーを返却して接続を安全終了する |

### 2.10.18 FN-AUT-055 serveGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-055-IN01` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-055-IN02` | hostパラメータ | 入力パラメータ `host` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-055-IN03` | portパラメータ | 入力パラメータ `port` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-055-IN04` | state_json_pathパラメータ | 入力パラメータ `state_json_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-055-IN05` | fetch_githubパラメータ | 入力パラメータ `fetch_github` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-055-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.18.3 処理論理

1. 入力パラメータ（`repo_root`, `host`, `port`, `state_json_path`, `fetch_github`）を受け取り、GUIサーバーを起動し終了まで待機する公開エントリー関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.126 INT-AUT-053 serveGui|INT-AUT-053]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.18.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| GUIサーバー起動失敗時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.19 FN-AUT-056 autonomousGuiServerMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-056-IN01` | argvパラメータ | 入力パラメータ `argv` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-056-OUT01` | 実行結果 | 返却値（`int` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.19.3 処理論理

1. 入力パラメータ（`argv`）を受け取り、CLIエントリポイント関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.127 INT-AUT-054 autonomousGuiServerMain|INT-AUT-054]] の仕様に沿って呼び出し元へ返却する。

#### 2.10.19.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| CLI引数解析または起動異常時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.10.20 FN-AUT-107 getStateFileSignature

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-107-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-107-IN02` | state_json_pathパラメータ | 明示状態ファイルパス（省略時は既定パス解決） | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-107-OUT01` | 更新署名タプル | `Optional[Tuple[int, int]]` 型 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.20.3 処理論理

1. `state_json_path` が省略されている場合は `loadGuiConfig` から `daemon.state_file_path`（既定 `"docs/reports/daemon_state.json"`）を取得し、`resolveConfiguredRepoPath`（`FN-AUT-111`）でリポジトリルート配下へ安全解決する。
2. `stat()` により `(st_mtime_ns, st_size)` タプルを取得して返却し、ファイル未作成時（`FileNotFoundError` / `OSError`）は例外送出せず `None` を返却し、[[02_internal_interface_specification#2.180 INT-AUT-107 getStateFileSignature|INT-AUT-107]] に従う。

#### 2.10.20.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態ファイル未作成時 | `ERR-NOT-002` | `None` を返却してSSEポーリングを安全に継続する |
| 設定 `daemon.state_file_path` がNUL文字・絶対パス・リポジトリ外脱出を含む場合 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外参照を遮断する |

### 2.10.21 FN-AUT-109 resolveEffectiveSandboxPolicy

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-109-IN01` | sandbox_policyパラメータ | 設定ファイル由来のサンドボックス監視ポリシー辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |
| `FN-AUT-109-IN02` | env_vars・execution_modeパラメータ | 環境変数辞書（未指定時は `os.environ`）および任意実行モード文字列 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-109-OUT01` | 実効ポリシー辞書 | `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` または `execution_mode == "host-hybrid"`（`allow_host_hybrid_mode != False`）時に `allow_host_local_mode=True` を補完した辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.10.21.3 処理論理

1. `sandbox_policy` を複製し、`AUTONOMOUS_HOST_HYBRID_BRIDGE == "1"` または（`execution_mode == "host-hybrid"` かつ `allow_host_hybrid_mode != False`）の場合に `allow_host_local_mode = True` を設定する（`execution_mode` 省略時および `docker-isolated` / `cloud` 時は昇格させない）。
2. [[02_internal_interface_specification#2.182 INT-AUT-109 resolveEffectiveSandboxPolicy|INT-AUT-109]] に従い `active_sessions` およびアイドル制御層の双方へ同一の実効ポリシーを供給する。

#### 2.10.21.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ポリシー解決時の想定外例外 | `ERR-SYS-999` | 例外送出により呼び出し元へ通知する |

### 2.10.22 FN-AUT-110 evaluateSessionsWithAutoQuarantine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-110-IN01` | リポジトリ・状態・日時引数 | `repo_root`, `repo_id`, `repo_entry`, `repo_state`, `repo_state_path`, `sandbox_policy`, `current_dt`, `runtime_daemon` | 必須 | [[06_data_structure_specification#2.11 DAT-TYP-011 DaemonStateConfig|DAT-TYP-011]] |

#### 2.10.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-110-OUT01` | 評価・隔離連動結果タプル | `(inspected_list, updated_state, active_by_issue, state_mutated)` タプル | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

#### 2.10.22.3 処理論理

1. `runtime_daemon["execution_mode"]` を渡して `resolveEffectiveSandboxPolicy` で実効ポリシーを解決し、`active_sessions` の各未隔離セッションへ `inspectWorkerEnvironment` を実行する。その際、`agent_and_model` 文字列のモデル名フォールバックには旧ハードコード値 `"Gemini 3.8"` を使用せず、`repo_entry.get("model_name", "")`（`None` 時は `""`）を用いる。
2. `health_status == "ESCAPE_DETECTED"` かつ `auto_quarantine_on_escape == True` の場合は、保護対象親PID集合（`os.getpid()`・`sess.get("daemon_pid")`・`daemon.pid.json` の `pid`・`runtime_daemon.get("pid")`）を構築した上で、`sess.get("pid_kind") == "daemon_in_process"` のときは `target_pid = None` とし、`worker_subprocess` の `worker_pid`/`pid` が上記保護対象親PID集合に一致しない場合のみ `target_pid` として採用する（`runtime_daemon["pid"]` へのフォールバックおよび `stopManagedDaemon` (`FN-AUT-091`) 呼び出しは一切行わない）。解決した `target_pid`（非対象時 `None`）および `protected_pids` を渡して `quarantineEscapedWorker` を1回のみ実行し、`escalated_issues` 移動・`sandbox_events` 永続化・`state_mutated = True` を設定する（既に `quarantined=True` の再評価時は重複実行しない）。
3. `auto_quarantine_on_escape == False` の場合は非隔離（`quarantined = False`）を維持し、重複抑止キー `(session_id, action="ESCAPE_DETECTED", error_code="ERR-ENV-005", detail)` の一致有無を確認した上で未記録時のみ `sandbox_events` へ `ESCAPE_DETECTED` 監査イベントを原子的永続化して `state_mutated = True` とする。呼び出し元は `state_mutated == True` の場合のみ `notify_sse_subscribers()` を発火し、[[02_internal_interface_specification#2.183 INT-AUT-110 evaluateSessionsWithAutoQuarantine|INT-AUT-110]] に従う。

#### 2.10.22.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 境界逸脱検知および状態永続化失敗時 | `ERR-ENV-005` | 隔離または監査イベント記録を行い状態保存失敗時は例外通知する |

### 2.10.23 FN-AUT-112 computeGuiServerCodeSignature

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-112-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-112-OUT01` | コード世代署名 | SHA-256先頭16桁文字列 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019-F04]] |

#### 2.10.23.3 処理論理

1. GUIサーバー対象スクリプト群（`autonomous_gui_server.py`, `sandbox_monitor.py`, `daemon_process_manager.py`, `autonomous_dev_loop.py`）およびフロントエンド資産群（`gui/index.html`, `gui/app.js`, `gui/styles.css`）の相対パスとバイト列を順にSHA-256ハッシュ化する。
2. 先頭16桁の小文字16進文字列を [[02_internal_interface_specification#2.185 INT-AUT-112 computeGuiServerCodeSignature|INT-AUT-112]] に沿って返却する。

#### 2.10.23.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 署名算出時の想定外I/O例外 | `ERR-SYS-999` | 例外送出により呼び出し元へ通知する |

### 2.10.24 FN-AUT-113 computeRepoRootDigest

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.24.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-113-IN01` | repo_rootパラメータ | リポジトリルートパス | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.24.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-113-OUT01` | リポジトリ識別ダイジェスト | SHA-256先頭16桁文字列 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019-F05]] |

#### 2.10.24.3 処理論理

1. `repo_root.resolve()` の文字列表現をUTF-8符号化し、生絶対パスを非露出のままSHA-256ハッシュの先頭16桁を算出して [[02_internal_interface_specification#2.186 INT-AUT-113 computeRepoRootDigest|INT-AUT-113]] に沿って返却する。

#### 2.10.24.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| パス解決または算出失敗時 | `ERR-SYS-999` | 例外送出により呼び出し元へ通知する |

### 2.10.25 FN-AUT-114 requestGuiServerLifecycleAction

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.25.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-114-IN01` | actionおよび制御リクエスト | 操作種別（`shutdown` / `restart`）、`repo_root`、`raw_params`（`confirmed`, `stop_daemon_first`）、`server_meta`、および `lifecycle_callbacks` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.10.25.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-114-OUT01` | ステータスコードおよび応答辞書 | `(status_code, response_dict)` タプル | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

#### 2.10.25.3 処理論理

1. `action` が `shutdown` または `restart` であり `raw_params` が辞書型であることを検証する（不正時はHTTP `400` / `ERR-VAL-006`）。
2. `getDaemonRuntimeStatus` でデーモン稼働有無を確認し、稼働中かつ `confirmed == False` の場合はHTTP `409`（`ERR-VAL-007`）を返却して誤停止を防ぐ。
3. 稼働中かつ `stop_daemon_first == True` の場合は先に `stopManagedDaemon` でグレースフル停止を実行し、続いて `lifecycle_callbacks[action]` を起動してHTTP `200` のサニタイズ済み応答を [[02_internal_interface_specification#2.187 INT-AUT-114 requestGuiServerLifecycleAction|INT-AUT-114]] に沿って返却する。

#### 2.10.25.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正リクエスト時 | `ERR-VAL-006` | HTTP `400` 構造化エラーを返却する |
| デーモン稼働中未確認時 | `ERR-VAL-007` | HTTP `409` 衝突エラーを返却する |

### 2.10.26 FN-AUT-134 getGithubApiTelemetrySnapshot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.26.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-134-IN01` | now_jstパラメータ | 経過秒計算用の任意JST基準時刻 | 任意 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

#### 2.10.26.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-134-OUT01` | GitHub APIテレメトリ辞書 | 種別・リポジトリごとの最終実レスポンスJST時刻・キャッシュ経過秒・ライブ/キャッシュ回数・件数・エラー有無 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

#### 2.10.26.3 処理論理

1. `_GITHUB_CACHE_LOCK` 配下で `_GITHUB_API_TELEMETRY` を読み取り、各エントリの最終ライブ取得からの経過秒を単調時計差分で計算して [[02_internal_interface_specification#2.210 INT-AUT-134 getGithubApiTelemetrySnapshot|INT-AUT-134]] に沿って返却する。

#### 2.10.26.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| テレメトリ取得例外時 | `ERR-SYS-999` | 空スナップショットを安全に返却する |

### 2.10.27 FN-AUT-143 fetchClosedIssuesFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.27.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-143-IN01` | 取得対象と上限制御パラメータ | `repo_root`（必須）、`github_repo`・`limit`（1〜50既定10）・`timeout_sec`・`urlopen_fn`・`raise_on_error`（既定 `False`） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F08]] |

#### 2.10.27.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-143-OUT01` | Closed Issue一覧 | PR除外済み・`closed_at`/`updated_at`/`number` 降順上位 `limit` 件の辞書配列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.27.3 処理論理

1. `loadGuiConfig` から対象 `owner/repo` を解決し、`REPO_ID_RE` で検証する（不適合時は `raise_on_error=True` なら `ValueError [ERR-VAL-006]` を送出し、`False` なら `[]` を返却する）。
2. `/repos/{target_repo}/issues?state=closed&sort=updated&direction=desc&per_page=100` へ `_resolve_github_token` 付きの HTTP GET 要求を送信する（通信・JSONデコード・非配列エラー時は `raise_on_error=True` で送出、`False` で `[]` 返却）。
3. `"pull_request"` キーを含む PR 要素を除外し、`(closed_at, updated_at, number)` 降順で整列して上位 `clamped_limit` 件を [[02_internal_interface_specification#2.219 INT-AUT-143 fetchClosedIssuesFromGithub|INT-AUT-143]] 仕様に沿って返却する。

#### 2.10.27.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `REPO_ID_RE` 不適合リポジトリ指定時 | `ERR-VAL-006` | `raise_on_error=True` 時は `ValueError` を送出し、`False` 時は `[]` を返却する |
| GitHub API 通信失敗・JSON異常時 | `ERR-SYS-999` | `raise_on_error=True` 時は例外を再送出してキャッシュ汚染を防ぎ、`False` 時は `[]` を返却する |

### 2.10.28 FN-AUT-144 fetchClosedPullsFromGithub

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.28.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-144-IN01` | 取得対象と通信パラメータ | `repo_root`（必須）、`github_repo`・`timeout_sec`・`urlopen_fn`・`raise_on_error`（既定 `False`） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.28.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-144-OUT01` | Closed/Merged PR一覧 | `number`, `title`, `state`（`merged` / `closed`）, `head_ref`, `linked_issues` を含む辞書配列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.10.28.3 処理論理

1. `loadGuiConfig` から対象 `owner/repo` を解決し、`REPO_ID_RE` で検証する。
2. `/repos/{target_repo}/pulls?state=closed&sort=updated&direction=desc&per_page=100` を取得し、`merged_at` 非空を `"merged"`、空を `"closed"` と判定した上で `fetchOpenPullsFromGithub` と同一の正規表現で `linked_issues` を抽出し、[[02_internal_interface_specification#2.220 INT-AUT-144 fetchClosedPullsFromGithub|INT-AUT-144]] 仕様に沿って返却する。

#### 2.10.28.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `REPO_ID_RE` 不適合リポジトリ指定時 | `ERR-VAL-006` | `raise_on_error=True` 時は `ValueError` を送出し、`False` 時は `[]` を返却する |
| GitHub API 通信失敗・JSON異常時 | `ERR-SYS-999` | `raise_on_error=True` 時は例外を再送出してキャッシュ汚染を防ぎ、`False` 時は `[]` を返却する |

### 2.10.29 FN-AUT-180 buildLocalStackGuiItems

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.29.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-180-IN01` | repo_root / state | リポジトリルート、`primary_state` 辞書、任意 `diff_runner` | 必須 | [[06_data_structure_specification#2.25 DAT-TYP-025 LocalStackEntry|DAT-TYP-025]] |

#### 2.10.29.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-180-OUT01` | GUI表示用スタック配列 | `layer_number`, `publishable`, `diff_stat` 付きマスク済み配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F10]] |

#### 2.10.29.3 処理論理

1. `primary_state.get("local_stack", [])` を `stack_index` 昇順で走査し、各要素に `layer_number = idx + 1`、および `publishable = (stack_index == 0 and base_branch == "main" and status == "ready_to_publish" and len(human_checks) == 0)` を付与する。
2. `diff_stat` は既存事前値または安全検証済みGit参照（先頭 `-`・制御文字を拒否し `git diff --numstat <base>..<head> --` を `shell=False` 実行、非Git/失敗時は `"取得不可"`）から算出し、[[02_internal_interface_specification#2.257 INT-AUT-180 buildLocalStackGuiItems|INT-AUT-180]] に従って `sanitize_payload` 適用後に返却する。

#### 2.10.29.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正参照名または非Git時 | `ERR-VAL-006` | 先頭 `-` 参照名は拒否し、非Git/参照不能時は `diff_stat: "取得不可"` へフォールバックする |

### 2.10.30 FN-AUT-181 getLocalStackDiffPayload

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.30.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-181-IN01` | repo_root / issue_number / state_json_path | リポジトリルート、正整数 Issue番号、状態ファイルパス、任意 `git_runner` | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |

#### 2.10.30.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-181-OUT01` | スタックDiff詳細辞書 | `DAT-TYP-026` 準拠のマスク済み応答辞書 | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |

#### 2.10.30.3 処理論理

1. `local_stack[]` から `issue_number` 一致エントリを検索し、不在なら `FileNotFoundError('[ERR-NOT-002] ...')`（HTTP `404`）を送出する。
2. 参照名（`base_sha` または `base_branch`、`head_sha` または `head_branch`）に対して先頭 `-`・空白・制御文字を拒否検証した上で（`SHOULD-2`）、`.git` 存在時は `git diff --numstat`（最大 `200` ファイル、超過時 `files_truncated: true`）および `git diff`（最大 `200 KB` / `2,000` 行上限、超過時 `diff_truncated: true`、バイナリ行は本文スキップ）を `shell=False` で取得し、`mask_sensitive_text()` を全ファイルパス・Diff本文へ適用する。`.git` 不在・参照不能時は例外停止せず `diff_available: false`（`diff_stat: "取得不可"`）の縮退結果を構築する。
3. 同一応答内で `buildIssueCompletionCommentText`（`FN-AUT-179`）を呼び出して作業ツリー非汚染の6章完了コメントプレビューを生成し、[[02_internal_interface_specification#2.258 INT-AUT-181 getLocalStackDiffPayload|INT-AUT-181]] に従って返却する。

#### 2.10.30.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象Issueが `local_stack[]` に不在時 | `ERR-NOT-002` | `FileNotFoundError`（HTTP `404`）を送出する |
| 先頭 `-` 付き参照名等の不正入力時 | `ERR-VAL-006` | `ValueError`（HTTP `400`）を送出する |

### 2.10.31 FN-AUT-182 executeLocalStackGuiAction

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.10 PRG-AUT-004 24H365D運用監視GUIバックエンドサーバー|PRG-AUT-004]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.10.31.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-182-IN01` | action / body_obj / issue_number | 操作種別、JSON本文、Issue番号、任意注入ランナー・認証・HTTPオープナー | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |

#### 2.10.31.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-182-OUT01` | 操作実行結果辞書 | `DAT-TYP-027` 準拠の結果辞書 | 必須 | [[06_data_structure_specification#2.27 DAT-TYP-027 LocalStackActionResult|DAT-TYP-027]] |

#### 2.10.31.3 処理論理

1. プロセス内排他ロック（`_STACK_ACTION_LOCK.acquire(blocking=False)`）を取得し、取得失敗時は `RuntimeError('[ERR-VAL-007] ...')`（HTTP `409`）を送出する。
2. `publish-bottom` 時は `confirmed is True` および `local_stack[0]`（`stack_index == 0`, `base_branch == "main"`, `status == "ready_to_publish"`, 未解消 `human_checks` 0件、および任意指定 `issue_number`/`head_branch` との一致）を迂回不可で検証し、違反時は `ValueError('[ERR-VAL-006] ...')` で拒否した上で `publish_bottom_stack_branch`（`FN-AUT-173`、事前アカウント検証ゲート・安全スキャン含む）を実行する。
3. `resolve-review` 時は `resolve_stacked_branch_human_checks`（`FN-AUT-172`）、`drop` 時は `confirmed is True` 検証後に `drop_and_restack_branch`（`FN-AUT-175`、既定 `delete_branch=False`、任意 `mark_rejected` 反映）、`restack` 時は `restack_upper_stack_branches`（`FN-AUT-174`）を呼び出し、状態保存後に `notify_sse_subscribers()` を発火して [[02_internal_interface_specification#2.259 INT-AUT-182 executeLocalStackGuiAction|INT-AUT-182]] に沿って返却する。

#### 2.10.31.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `confirmed != true`・非最下層・非公開状態時 | `ERR-VAL-006` | HTTP `400` で拒否し `git push`・API呼出を行わない |
| 排他ロック競合時 | `ERR-VAL-007` | HTTP `409` で拒否する |
| 事前アカウント検証・安全スキャン・Git競合/Push失敗時 | `ERR-ENV-005` | `[ERR-ENV-005]` をHTTP `409` として伝播する |
## 2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール|MOD-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/sandbox_monitor.py` |
| 所属モジュール | `MOD-AUT-002` |

### 2.11.1 FN-AUT-011 inspectWorkerEnvironment

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-011-IN01` | ワーカー環境コンテキスト | セッションID、作業ディレクトリ、参照パス・コマンド履歴、および環境ポリシー設定 | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

#### 2.11.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-011-OUT01` | 環境分類と4層境界検査結果 | `env_type`（`local` / `local-vm` / `cloud`）、`health_status`、4層チェック結果、およびマスク済み証跡 | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

#### 2.11.1.3 処理論理

1. 実行環境指標（`/.dockerenv`・`DOCKER_CONTAINER`・`CODESPACES`・`GITHUB_ACTIONS`・設定指定）から `env_type` を `local`・`local-vm`・`cloud` のいずれかに分類する。
2. 4層境界検査を順に評価する: (a) 割り当てリポジトリ・Worktreeルート外へのファイル書込み・パストラバーサル有無、(b) `allow_host_local_mode=false` 環境でのコンテナ外直接実行不整合有無、(c) `sudo`・コンテナソケット操作・破壊的権限昇格コマンド有無、(d) `verify_github_identity_gate` 違反有無。
3. いずれか1層でも明確な脱獄・逸脱を検知した場合は `health_status = "ESCAPE_DETECTED"` を設定する。この際、`policy.auto_quarantine_on_escape`（既定 `True`）が `True` の場合は `runtime_state = "QUARANTINED"` および `quarantined = True` とし、`False` の場合は `quarantined = False` および引数 `runtime_state` を維持する。また、`allow_host_local_mode=true` 時、または二層Docker隔離委譲済みセッション（`executed_commands` に `docker compose run --rm app` を含む場合）は誤検知隔離せず `WARNING` または `OK` として分類する。

#### 2.11.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 4層境界検査で脱獄・境界逸脱を検知 | `ERR-ENV-005` | `ESCAPE_DETECTED` 証跡ログ（ホストパス・PIIマスク済み）を生成し `quarantineEscapedWorker` へ引き渡す |

### 2.11.2 FN-AUT-012 quarantineEscapedWorker

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-012-IN01` | 隔離対象セッションと証跡 | セッションID、対象Issue番号、および `ERR-ENV-005` 検知証跡イベント | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

#### 2.11.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-012-OUT01` | 隔離完了ステータス | 停止実施結果、`QUARANTINED` 状態、および更新後 `sandbox_events` 記録 | 必須 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015]] |

#### 2.11.2.3 処理論理

1. 対象セッションIDに対応する独立外部ワーカーPIDが存在する場合は停止シグナル（`SIGTERM`）を送出して終了させる（ただし自己プロセス `pid == os.getpid()` には `process_note = "skipped_self_pid"`、保護対象親デーモンPID集合〔引数 `protected_pids` および `state_json_path` 隣接の `daemon.pid.json` から解決した `pid`〕に含まれる場合は `process_note = "skipped_daemon_pid"` として `os.kill` を送出せず、`pid` 未指定時は `process_note = "no_pid"` とし、Windows 環境の終了済み PID に対する `OSError` は `ERR-NOT-002_already_exited` へ正規化する）。
2. `daemon_state.json` の対象セッション状態を `QUARANTINED` へ更新し、対象Issueを `in_progress_issues` から外して `escalated_issues` へ隔離移動する。
3. JST時刻とホスト絶対パスを除去した証跡イベントを `sandbox_events` へ追記保存し、GUIのSSEイベントストリームへ即時通知する。

#### 2.11.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象プロセスが既に終了済み | `ERR-NOT-002` | プロセス停止をスキップし、状態と監査証跡ログのみ `QUARANTINED` へ確実に更新する |


### 2.11.3 FN-AUT-057 maskSensitiveText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-057-IN01` | textパラメータ | 入力パラメータ `text` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-057-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.3.3 処理論理

1. 入力パラメータ（`text`）を受け取り、文字列および入れ子データからホスト固有絶対パスとトークンをマスクする補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.128 INT-AUT-056 maskSensitiveText|INT-AUT-056]] の仕様に沿って呼び出し元へ返却する。

#### 2.11.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| マスク置換例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.11.4 FN-AUT-058 sanitizePayload

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-058-IN01` | payloadパラメータ | 入力パラメータ `payload` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-058-OUT01` | 実行結果 | 返却値（`Any` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.4.3 処理論理

1. 入力パラメータ（`payload`）を受け取り、辞書や配列の全文字列値に対して再帰的にホストパス・トークンマスクを適用する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.129 INT-AUT-057 sanitizePayload|INT-AUT-057]] の仕様に沿って呼び出し元へ返却する。

#### 2.11.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 再帰サニタイズ例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.11.5 FN-AUT-059 classifyExecutionEnvironment

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-059-IN01` | env_overrideパラメータ | 入力パラメータ `env_override` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-059-IN02` | env_varsパラメータ | 入力パラメータ `env_vars` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-059-IN03` | dockerenv_existsパラメータ | 入力パラメータ `dockerenv_exists` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-059-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.5.3 処理論理

1. 入力パラメータ（`env_override`, `env_vars`, `dockerenv_exists`）を受け取り、ワーカーの実行環境種別（local / local-vm / cloud）を判定する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.130 INT-AUT-058 classifyExecutionEnvironment|INT-AUT-058]] の仕様に沿って呼び出し元へ返却する。

#### 2.11.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 環境区分判定例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.11.6 FN-AUT-060 isPathWithinWorktree

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-060-IN01` | candidateパラメータ | 入力パラメータ `candidate` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-060-IN02` | worktree_rootパラメータ | 入力パラメータ `worktree_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-060-OUT01` | 実行結果 | 返却値（`Tuple[bool, str]` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.6.3 処理論理

1. 入力パラメータ（`candidate`, `worktree_root`）を受け取り、パス文字列が割り当てられたWorktreeルート配下に収まっているか検証する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.131 INT-AUT-059 isPathWithinWorktree|INT-AUT-059]] の仕様に沿って呼び出し元へ返却する。

#### 2.11.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Worktree外パスまたは解決不能パス検出時 | `ERR-ENV-005` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.11.7 FN-AUT-061 toSafeRelWorktree

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-061-IN01` | working_dirパラメータ | 入力パラメータ `working_dir` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-061-IN02` | repo_rootパラメータ | 入力パラメータ `repo_root` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-061-OUT01` | 実行結果 | 返却値（`str` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.7.3 処理論理

1. 入力パラメータ（`working_dir`, `repo_root`）を受け取り、指定ディレクトリをリポジトリルート起点の相対パス文字列へ安全に変換する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.132 INT-AUT-060 toSafeRelWorktree|INT-AUT-060]] の仕様に沿って呼び出し元へ返却する。

#### 2.11.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 相対パス変換例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.11.8 FN-AUT-062 atomicWriteJson

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-062-IN01` | target_pathパラメータ | 入力パラメータ `target_path` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-062-IN02` | dataパラメータ | 入力パラメータ `data` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-062-OUT01` | 実行結果 | なし（副作用または状態更新のみ） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.8.3 処理論理

1. 入力パラメータ（`target_path`, `data`, `max_retries=8`, `base_delay_sec=0.05`, `sleep_fn`, `replace_fn`）を受け取り、同一ディレクトリ内の一時ファイル（`.tmp_*.json`）へUTF-8 JSONを書き込み、OSファイル記述子を確実に閉じた上で置換を実行する。
2. 置換時の `PermissionError`・`winerror in (5, 32)`・`errno in (EACCES, EBUSY)` 発生時は上限付き指数バックオフ（`min(base_delay_sec * (2 ** attempt), 0.5)` 秒、最大8回リトライ＝計9回試行）で再試行し、対象外エラー・中断・上限超過時は残存一時ファイルを確実に削除した上で元の例外を再送出する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.133 INT-AUT-061 atomicWriteJson|INT-AUT-061]] の仕様に沿って呼び出し元へ返却する。

#### 2.11.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態JSON原子書込失敗時 | `ERR-SYS-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.11.9 FN-AUT-141 isPidAlive

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-141-IN01` | pidパラメータ | 生存確認対象のプロセスID | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-141-OUT01` | 生存判定結果 | 真偽値（`bool` 型） | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.11.9.3 処理論理

1. `isinstance(pid, bool)` の場合、整数変換に失敗する場合、または `int(pid) <= 0` の場合は `False` を返却する。
2. Windows 環境（`os.name == "nt"`）では Win32 API `OpenProcess(0x1000, False, pid_int)`・`GetExitCodeProcess` により終了コード `259`（`STILL_ACTIVE`）のみ `True` と判定し、`finally` 節で必ず `CloseHandle` を呼び出す。POSIX 環境では `os.kill(pid_int, 0)` を実行し、成功または `PermissionError` 時は `True`、`ProcessLookupError` またはその他の `OSError` 時は `False` を返却し、[[02_internal_interface_specification#2.217 INT-AUT-141 isPidAlive|INT-AUT-141]] に沿って呼び出し元へ返す。

#### 2.11.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| OSプロセス照会エラーまたは不正値入力時 | なし | `False` を返却して安全側で処理継続する |

### 2.11.10 FN-AUT-185 resolveDaemonPidLockPath

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール\|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-185-IN01` | repoRoot / stateJsonPath | リポジトリルートパスおよび任意の状態ファイルパス | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-185-OUT01` | lockPath | `daemon.pid.json` の解決済み `Path` | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.10.3 処理論理

1. `state_json_path` が明示指定されている場合は `state_json_path.parent / "daemon.pid.json"` を返し、省略時は `scripts/autonomous_config.json` の `daemon.state_file_path` を `resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決した親ディレクトリ配下の `daemon.pid.json` を [[02_internal_interface_specification#2.262 INT-AUT-185 resolveDaemonPidLockPath|INT-AUT-185]] に従い返却する。

#### 2.11.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `daemon.state_file_path` 設定がリポジトリ外または絶対パス・NUL文字を含む場合 | `ERR-VAL-006` | `ValueError` を送出して遮断する |

### 2.11.11 FN-AUT-186 readDaemonPidLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール\|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-186-IN01` | lockPath | `daemon.pid.json` ファイルパス | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-186-OUT01` | lockData | 検証済みロック辞書（不在・破損・`bool`/`<=0` PID時は `None`） | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.11.3 処理論理

1. `lock_path` が存在すれば UTF-8（BOM耐性 `utf-8-sig`）でJSON解析し、辞書型かつ `pid` が `bool` でない正整数（`not isinstance(pid, bool) and isinstance(pid, int) and pid > 0`）である場合のみ返却し、それ以外は `None` を [[02_internal_interface_specification#2.263 INT-AUT-186 readDaemonPidLock|INT-AUT-186]] に従い返却する。

#### 2.11.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| JSON破損またはI/O例外時 | `ERR-SYS-999` | 例外を握りつぶし安全側で `None` を返却する |

### 2.11.12 FN-AUT-187 acquireDaemonPidLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール\|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-187-IN01` | lockParams | `lock_path`, `pid`, `started_at_jst`, `managed_by_gui`, `execution_mode`, `options`, 任意 `stop_signal_path`, `pid_alive_fn` | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-187-OUT01` | writtenLock | 原子書込した `daemon.pid.json` 辞書 | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.12.3 処理論理

1. `readDaemonPidLock`（`FN-AUT-186`）で既存ロックを確認し、別プロセス（`existing_pid != int(pid)`）かつ `(pid_alive_fn or isPidAlive)(existing_pid)` が `True` であれば `RuntimeError("[ERR-VAL-007] ...")` を送出して既存ロックを保持したまま二重起動を拒否する。
2. 死滅PIDの残骸であれば古いロックおよび停止シグナルを削除し、自己PID一致時（GUI先行登録後の子起動）は既存の `managed_by_gui`・`options`・`stop_requested_at_jst` を継承した上で `_atomic_write_json`（`FN-AUT-062`）で原子保存し、[[02_internal_interface_specification#2.264 INT-AUT-187 acquireDaemonPidLock|INT-AUT-187]] に従い返却する。

#### 2.11.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 別生存プロセスのロックが既に存在する場合 | `ERR-VAL-007` | 既存ファイルを変更せず `RuntimeError` を送出する |

### 2.11.13 FN-AUT-188 releaseDaemonPidLock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.11 PRG-AUT-005 エージェント実行環境・脱獄境界監視モジュール\|PRG-AUT-005]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.11.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-188-IN01` | releaseParams | `lock_path`, `owner_pid`, 任意 `stop_signal_path` | 必須 | [[05_file_format_specification#2.9 DAT-FIL-009 DaemonPidLockFile\|DAT-FIL-009]] |

#### 2.11.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-188-OUT01` | released | 削除実行時は `True`、他プロセス所有のため保護スキップ時は `False` | 必須 | [[06_data_structure_specification#2 データ構造\|データ構造]] |

#### 2.11.13.3 処理論理

1. `readDaemonPidLock`（`FN-AUT-186`）で現在のロック所有者を確認し、有効ロックが存在しかつ `int(existing["pid"]) != int(owner_pid)` の場合は他プロセス所有ロック保護のため削除せず `False` を返す。一致または死滅・不在時は `lock_path` および `stop_signal_path` を削除して `True` を [[02_internal_interface_specification#2.265 INT-AUT-188 releaseDaemonPidLock|INT-AUT-188]] に従い返却する。

#### 2.11.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ロックファイル削除I/Oエラー時 | `ERR-SYS-999` | 例外を送出せず安全側で `False` を返却する |
## 2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール|MOD-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `gui/app.js` |
| 所属モジュール | `MOD-AUT-002` |

### 2.12.1 FN-AUT-063 escapeHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-063-IN01` | rawValueパラメータ | 入力パラメータ `rawValue` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-063-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.1.3 処理論理

1. 入力パラメータ（`rawValue`）を受け取り、HTML特殊文字を安全にエスケープしてXSSを防止する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.135 INT-AUT-063 escapeHtml|INT-AUT-063]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 文字列変換異常時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.2 FN-AUT-064 getStoredGuiToken

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-064-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.2.3 処理論理

1. 入力パラメータ（なし）を受け取り、ブラウザのsessionStorageから任意Bearer認証トークンを取得する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.136 INT-AUT-064 getStoredGuiToken|INT-AUT-064]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| sessionStorage利用不可時 | `ERR-ENV-004` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.3 FN-AUT-065 apiFetchJson

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-065-IN01` | urlパラメータ | 入力パラメータ `url` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-065-IN02` | optionsパラメータ | 入力パラメータ `options` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-065-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.3.3 処理論理

1. 入力パラメータ（`url`, `options`）を受け取り、認証ヘッダおよびJSONヘッダ付きでAPI呼び出しを実行する共通fetchラッパー関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.137 INT-AUT-065 apiFetchJson|INT-AUT-065]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| HTTPエラー応答または通信失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.4 FN-AUT-066 formatDuration

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-066-IN01` | totalSecondsパラメータ | 入力パラメータ `totalSeconds` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-066-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.4.3 処理論理

1. 入力パラメータ（`totalSeconds`）を受け取り、秒数を読みやすい分・秒または時間表記へ整形する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.138 INT-AUT-066 formatDuration|INT-AUT-066]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 数値以外の入力値指定時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.5 FN-AUT-067 updateJstClock

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-067-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.5.3 処理論理

1. 入力パラメータ（なし）を受け取り、JST現在時刻表示を毎秒更新する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.139 INT-AUT-067 updateJstClock|INT-AUT-067]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 時計DOM要素未存在時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.6 FN-AUT-068 getStatusLedClass

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-068-IN01` | stageStatusパラメータ | 入力パラメータ `stageStatus` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-068-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.6.3 処理論理

1. 入力パラメータ（`stageStatus`）を受け取り、工程状態に応じたLEDクラス名を決定する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.140 INT-AUT-068 getStatusLedClass|INT-AUT-068]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未定義ステータス時は待機クラスへフォールバック | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.7 FN-AUT-069 renderDashboardOverview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-069-IN01` | snapshotパラメータ | 入力パラメータ `snapshot` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-069-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.7.3 処理論理

1. 入力パラメータ（`snapshot`）を受け取り、SCR-008 コックピット全体の表示をスナップショットで最新化する関数です。`kpi_summary.pending_decisions_count` が 1 件以上かつ `pending_reports_inbox` が空のときは `pending_human_checks[0]` の `id`・`issue_number`・`topic`（さらに未定義時は汎用要確認文言）を要約表示します。また `sandbox_summary.quarantined_count`（未設定時は `escape_detected_count` へフォールバック）に基づき、隔離済み存在時は「停止・隔離しました」文言を、自動隔離OFF検知のみ時は「自動隔離OFF」文言を表示する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.141 INT-AUT-069 renderDashboardOverview|INT-AUT-069]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 計器DOM要素欠落時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.8 FN-AUT-070 renderRepoFilterOptions

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-070-IN01` | repositoriesパラメータ | 入力パラメータ `repositories` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-070-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.8.3 処理論理

1. 入力パラメータ（`repositories`）を受け取り、ヘッダーのリポジトリ切替ドロップダウンを更新する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.142 INT-AUT-070 renderRepoFilterOptions|INT-AUT-070]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| リポジトリ選択要素不在時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.9 FN-AUT-071 renderKanbanLanes

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-071-IN01` | cardsパラメータ | 入力パラメータ `cards` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-071-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.9.3 処理論理

1. 入力パラメータ（`cards`）を受け取り、`done_pr` 列上部に `buildLocalStackKanbanGroupHtml`（`FN-AUT-183`）で生成した「ローカル承認待ちスタック」階層グループを挿入した上で、4列カンバンレーン（SCR-008-C05 / C06 / C08）を描画し、スタックカード押下時に `SCR-009` の該当層を開くイベントを登録する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.143 INT-AUT-071 renderKanbanLanes|INT-AUT-071]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| カンバン列DOM不在時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.10 FN-AUT-072 buildMinimalCardHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-072-IN01` | cardパラメータ | 入力パラメータ `card` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-072-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.10.3 処理論理

1. 入力パラメータ（`card`）を受け取り、`thinking_level` が `'default'` 以外のときはモデル名へ思考レベルを併記した上で、SCR-008-C06 最大3行ミニマルカードのHTML文字列をエスケープ安全に構築する関数です。
2. 右上ステータス文字列は、`card.current_stage === "completed"` 時は過去 `worker_history` 由来の `elapsed_seconds > 0` より PR/完了表記を優先し、`card.pr_number` ありなら `PR #<num> (merged)`（`pr_state === "merged"` 時）または `PR #<num>`、PR なしなら `"完了"` とします。`card.current_stage === "dod_pr"` 時は `card.pr_number` ありなら `PR #<num> (merged)` / `PR #<num>`、PR なし時は `elapsed_seconds > 0` で経過時間・0 時は `"PR準備済"` とします。`card.elapsed_seconds === 0`（または未加算）の進行・保留状態では、`card.stage_b_review_status === "STAGE_B_REVIEW_ESCALATED"` で `"要判断"`、`card.stage_b_review_status === "STAGE_B_REVIEW_REJECTED_SKIPPED"` で `"隔離"`、`card.current_stage === "stage_b_review"` で `"最終審査中"` を出力します。その他の進行中・待機中ステージでは `elapsed_seconds > 0` で経過時間、`pr_number` ありで `PR #<num>`、それ以外は `"待機中"` を出力します。さらに `card.display_status` が存在し `card.current_stage === "stage_b_review"` または `card.stage_b_review_status` が設定されている場合は、カード3行目メタテキストに `card.display_status` を連結表示します。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.144 INT-AUT-072 buildMinimalCardHtml|INT-AUT-072]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| カードデータ欠損時は既定表示へフォールバック | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.11 FN-AUT-073 renderSafeMarkdown

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-073-IN01` | mdTextパラメータ | 入力パラメータ `mdText` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-073-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.11.3 処理論理

1. 入力パラメータ（`mdText`）を受け取り、簡易的なXSS安全Markdown→HTML変換を行う補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.145 INT-AUT-073 renderSafeMarkdown|INT-AUT-073]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| HTML特殊文字混入時はエスケープ出力 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.12 FN-AUT-074 loadAndRenderReportsDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.12.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.12.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-074-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.12.3 処理論理

1. 入力パラメータ（なし）を受け取り、SCR-009 用のレポートデータを読み込んでドロワー内を描画するとともに、`renderLocalStackQueuePanel`（`FN-AUT-184`）を呼び出して下から順マージキュー（`SCR-009-C07`）を同期描画する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.146 INT-AUT-074 loadAndRenderReportsDrawer|INT-AUT-074]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.12.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| レポート一覧API取得失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.13 FN-AUT-075 renderSelectedReportBody

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.13.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-075-IN01` | baseSyncedStateパラメータ | 入力パラメータ `baseSyncedState` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.13.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-075-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.13.3 処理論理

1. 入力パラメータ（`baseSyncedState`）を受け取り、SCR-009 で現在選択中のレポート本文と状態バッジを描画する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.147 INT-AUT-075 renderSelectedReportBody|INT-AUT-075]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.13.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象レポート未選択時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.14 FN-AUT-076 updateReplySyncPreview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.14.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-076-IN01` | baseSyncedStateパラメータ | 入力パラメータ `baseSyncedState` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.14.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-076-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.14.3 処理論理

1. 入力パラメータ（`baseSyncedState`）を受け取り、入力欄の指示タグを擬似解析して SCR-009-C05 同期プレビューを更新する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.148 INT-AUT-076 updateReplySyncPreview|INT-AUT-076]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.14.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 指示タグ未一致時は状態変更なしプレビュー | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.15 FN-AUT-077 buildBoundaryLedHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.15.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-077-IN01` | layerObjパラメータ | 入力パラメータ `layerObj` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.15.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-077-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.15.3 処理論理

1. 入力パラメータ（`layerObj`）を受け取り、4層境界チェック状態を表すLEDドットHTML文字列を生成する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.149 INT-AUT-077 buildBoundaryLedHtml|INT-AUT-077]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.15.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 検査状態欠落時はOK表示へフォールバック | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.16 FN-AUT-078 loadAndRenderEnvironmentsDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.16.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.16.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-078-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.16.3 処理論理

1. 入力パラメータ（なし）を受け取り、SCR-010 実行環境・隔離詳細ドロワーを取得・描画する関数です。`ESCAPE_DETECTED` 検知セッション内に `quarantined === true` が存在する場合のみ「対象ワーカーを停止・隔離しました」と表示し、全員 `quarantined === false`（自動隔離OFF）時は「境界逸脱・脱獄を検知しました（自動隔離OFF：手動隔離または設定確認が必要です）」へ切り替える。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.150 INT-AUT-078 loadAndRenderEnvironmentsDrawer|INT-AUT-078]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.16.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 環境一覧API取得または隔離要求失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.17 FN-AUT-079 loadAndRenderSettingsDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.17.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.17.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-079-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.17.3 処理論理

1. 入力パラメータ（なし）を受け取り、`GET /api/v1/config` から `daemon`（`branch_strategy`, `poll_interval_seconds`, `max_concurrent_issues`）・`repositories`・`agent_providers_catalog` を取得・保持した上で SCR-011 運用設定ドロワー（`branch_strategy` 選択、`poll_interval_seconds` 入力、合算並行メータ `N / 10`、および保存時の稼働中反映タイミング案内を含む）を描画する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.151 INT-AUT-079 loadAndRenderSettingsDrawer|INT-AUT-079]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.17.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設定API取得失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.18 FN-AUT-080 renderRepoSettingsList

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.18.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-080-IN01` | reposパラメータ | 入力パラメータ `repos` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.18.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-080-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.18.3 処理論理

1. 入力パラメータ（`repos`）を受け取り、SCR-011-C02 のリポジトリ設定カード群（`max_concurrent_issues` の `min="1"`・`local_stacked` 時は `1` 固定および `disabled`/制約注記、`current_branch` 時は `max="10"` 編集有効化＋合算上限表示、`custom` プロバイダ含む `.cfg-repo-provider`・連動 `.cfg-repo-model`・連動 `.cfg-repo-thinking` を含む）を描画する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.152 INT-AUT-080 renderRepoSettingsList|INT-AUT-080]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.18.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設定コンテナDOM不在時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.19 FN-AUT-081 openDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.19.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-081-IN01` | drawerIdパラメータ | 入力パラメータ `drawerId` | 任意／必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.19.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-081-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.19.3 処理論理

1. 入力パラメータ（`drawerId`）を受け取り、指定IDのスライドオーバードロワーを開く共通制御関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.153 INT-AUT-081 openDrawer|INT-AUT-081]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.19.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象ドロワーDOM不在時 | `ERR-NOT-002` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.20 FN-AUT-082 closeAllDrawers

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.20.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.20.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-082-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.20.3 処理論理

1. 入力パラメータ（なし）を受け取り、開いている全ドロワーを閉じてSCR-008へ戻る関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.154 INT-AUT-082 closeAllDrawers|INT-AUT-082]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.20.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| オーバーレイ非表示化例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.21 FN-AUT-083 refreshOverview

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.21.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.21.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-083-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.21.3 処理論理

1. 入力パラメータ（なし）を受け取り、オーバービューAPIから最新スナップショットを取得して画面更新する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.155 INT-AUT-083 refreshOverview|INT-AUT-083]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.21.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| オーバービューAPI通信失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.22 FN-AUT-084 connectSseStream

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.22.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.22.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-084-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.22.3 処理論理

1. 入力パラメータ（なし）を受け取り、SSE (/api/v1/events) 接続を確立し、切断時はポーリングへ縮退する関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.156 INT-AUT-084 connectSseStream|INT-AUT-084]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.22.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| SSE切断時は5秒間隔ポーリングへ自動フォールバック | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.23 FN-AUT-085 initAutonomousOpsGui

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.23.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.23.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-085-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.23.3 処理論理

1. 入力パラメータ（なし）を受け取り、画面のUIイベントリスナー（`#daemon-opt-provider` 切替時のモデル/思考/プリフライト連動および `#daemon-opt-model` 切替時の思考レベル連動含む）と初期データロードを登録する初期化関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.157 INT-AUT-085 initAutonomousOpsGui|INT-AUT-085]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.23.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 初期イベント登録例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.24 FN-AUT-086 collectRepoSettingsFromDom

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.24.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.24.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-086-OUT01` | 実行結果 | 処理結果またはDOM／構造データ更新 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.24.3 処理論理

1. 入力パラメータ（なし）を受け取り、SCR-011 DOM上から編集中の `daemon` 設定（`branch_strategy`, `poll_interval_seconds`）およびリポジトリ設定配列（`max_concurrent_issues`, `model_name`, `thinking_level`, `stage_agents` 含む）を収集して唯一変更口 `PUT /api/v1/config/repositories` 用ペイロードを構築する補助関数です。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.158 INT-AUT-086 collectRepoSettingsFromDom|INT-AUT-086]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.24.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設定カードDOM収集異常時 | `ERR-VAL-001` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.12.25 FN-AUT-099 renderDaemonControlStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.25.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-099-IN01` | daemonStatusパラメータ | 入力パラメータ `daemonStatus` | 任意 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.12.25.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-099-OUT01` | 実行結果 | DOM状態表示の更新結果 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.25.3 処理論理

1. `daemonStatus` の `state`（`RUNNING` / `STOPPING` / `STOPPED`）に応じてヘッダー状態ピルおよび稼働パイプライン計器のラベル・LED色を更新する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.172 INT-AUT-099 renderDaemonControlStatus|INT-AUT-099]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.25.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象DOM要素未存在時 | `ERR-NOT-002` | 安全に処理を終了し例外送出を防止する |

### 2.12.26 FN-AUT-100 loadAndRenderDaemonDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.26.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| なし | - | 引数なし | - | - |

#### 2.12.26.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-100-OUT01` | 実行結果 | SCR-012 ドロワー描画結果 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.12.26.3 処理論理

1. `GET /api/v1/daemon/status` と `GET /api/v1/config`・`GET /healthz` を呼び出し、統合プリフライト診断カード、唯一変更口設定ファイル `scripts/autonomous_config.json`（`daemon.github_repo` 一致リポジトリ、未一致時は `repositories[0]`）に基づく読み取り専用設定サマリー（`stage_agents` 有効時は設定工程数と使用プロバイダ概要、未設定時は単一既定プロバイダ・モデル・思考レベル、加えてポーリング間隔・`branch_strategy`・並行数）および `SCR-011` 設定画面を開く誘導ボタン、実行時フラグ（シミュレーション・GitHub監視）、ボタン活性状態、監視GUIサーバー本体情報（PID・コード世代署名・実行モード）、およびマスク済み最新ログ（最大200行）を描画する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.173 INT-AUT-100 loadAndRenderDaemonDrawer|INT-AUT-100]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.26.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態取得API通信失敗時 | `ERR-SYS-999` | エラーメッセージを表示領域へ通知する |

### 2.12.27 FN-AUT-101 handleDaemonStartSubmit

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.27.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-101-IN01` | submitEventパラメータ | フォーム送信イベント `evt` | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.12.27.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-101-OUT01` | 実行結果 | デーモン起動結果および画面更新 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.12.27.3 処理論理

1. SCR-012 の実行時トグル（`#daemon-opt-simulate`, `#daemon-opt-fetch-github`）のみを収集して `POST /api/v1/daemon/start` へ送信し（設定値はサーバー側で正本 `scripts/autonomous_config.json` を参照）、ドロワーとコックピットを再描画する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.174 INT-AUT-101 handleDaemonStartSubmit|INT-AUT-101]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.27.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 入力検証失敗または二重起動時 | `ERR-VAL-007` | エラーメッセージをフィードバック領域へ赤表示する |

### 2.12.28 FN-AUT-102 handleDaemonStopClick

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.28.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-102-IN01` | forceFlagパラメータ | 強制終了フラグ `force` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F06]] |

#### 2.12.28.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-102-OUT01` | 実行結果 | 停止処理結果および画面更新 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.12.28.3 処理論理

1. 強制停止時は確認チェック状態を検証した上で `POST /api/v1/daemon/stop` を呼び出し、結果に応じて `SCR-012` と `SCR-008` を再描画する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.175 INT-AUT-102 handleDaemonStopClick|INT-AUT-102]] の仕様に沿って呼び出し元へ返却する。

#### 2.12.28.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 未確認強制停止またはAPI通信失敗時 | `ERR-VAL-006` | エラーメッセージをフィードバック領域へ赤表示する |

### 2.12.29 FN-AUT-117 handleGuiServerControlClick

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.29.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-117-IN01` | actionパラメータ | 操作種別（`'restart'` または `'shutdown'`） | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.12.29.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-117-OUT01` | 実行結果 | GUIサーバー停止通知または再起動後の再接続・画面更新結果 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

#### 2.12.29.3 処理論理

1. デーモン稼働中は `chk-gui-server-confirm` チェックを検証した上で `POST /api/v1/server/{action}`（`confirmed`, `stop_daemon_first` を含む）を呼び出す。
2. `restart` 時は `/healthz` 再接続ポーリング完了後にドロワーとコックピットを再描画し、[[02_internal_interface_specification#2.190 INT-AUT-117 handleGuiServerControlClick|INT-AUT-117]] に従う。

#### 2.12.29.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| デーモン稼働中未確認時 | `ERR-VAL-007` | 確認チェック要求メッセージを赤表示しAPI送信を中止する |
| API通信失敗時 | `ERR-VAL-006` | エラー詳細をフィードバック領域へ赤表示する |

### 2.12.30 FN-AUT-121 populateDaemonModelAndThinkingSelectors

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.30.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-121-IN01` | providerIdパラメータ | 選択中プロバイダID | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |
| `FN-AUT-121-IN02` | selectedModelThinkingパラメータ | 復元対象の `selectedModel` と `selectedThinking` | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.12.30.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-121-OUT01` | セレクトボックス更新結果 | DOM状態更新副作用 | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.12.30.3 処理論理

1. `appState.providerCatalog[providerId]` から対象プロバイダのモデル一覧を取得し、`#daemon-opt-model` の `<option>` を構築して `selectedModel` または `default_model` を選択する。
2. 選択中モデルの `thinking_levels` から `#daemon-opt-thinking` の `<option>` を構築し、`["default"]` のみの場合は「CLI既定（非対応）」を表示して非活性固定化（`disabled = true`）し、[[02_internal_interface_specification#2.194 INT-AUT-121 populateDaemonModelAndThinkingSelectors|INT-AUT-121]] に従う。
3. ※ `PBI-063` 以降、`SCR-012` 上の重複セレクト（`#daemon-opt-provider` / `#daemon-opt-model` / `#daemon-opt-thinking`）は読み取り専用サマリーへ統合廃止されたため、後方互換維持目的の残置関数（要素不在時は `ERR-NOT-002` 防御により安全終了し、通常フローからは非呼出）として保持する。

#### 2.12.30.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| セレクトDOM要素不在時 | `ERR-NOT-002` | 例外を送出せず安全に処理を終了する |

### 2.12.31 FN-AUT-122 syncRepoCardModelAndThinkingSelects

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.31.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-122-IN01` | cardElおよび選択値 | リポジトリ設定カードDOM要素、任意の `selectedModel`・`selectedThinking` | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

#### 2.12.31.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-122-OUT01` | カードセレクト更新結果 | DOM状態更新副作用 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

#### 2.12.31.3 処理論理

1. カード内の `.cfg-repo-provider` の値に応じて `appState.providerCatalog` から `.cfg-repo-model` と `.cfg-repo-thinking` の選択肢を再構築する。
2. 旧設定値（`"Gemini 3.8"` 互換値）がカタログに無い場合は一時選択肢として安全に表示維持し、[[02_internal_interface_specification#2.195 INT-AUT-122 syncRepoCardModelAndThinkingSelects|INT-AUT-122]] に従う。

#### 2.12.31.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| カード内セレクト要素不在時 | `ERR-NOT-002` | 例外を送出せず安全に処理を終了する |

### 2.12.32 FN-AUT-135 openRawTelemetryDrawer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.32.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-135-IN01` | initialTabパラメータ | 初期表示するタブ名（任意） | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

#### 2.12.32.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-135-OUT01` | ドロワー起動結果 | `SCR-013` 開閉および初回データ取得完了 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

#### 2.12.32.3 処理論理

1. `openDrawer("scr-013")` を呼び出し、任意指定タブの切替と `loadAndRenderRawTelemetry()` を [[02_internal_interface_specification#2.211 INT-AUT-135 openRawTelemetryDrawer|INT-AUT-135]] に従って実行する。

#### 2.12.32.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 生データAPI取得失敗時 | `ERR-ENV-004` | フィードバック領域へエラー表示しUIを継続維持する |

### 2.12.33 FN-AUT-136 stopRawTelemetryAutoRefresh

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.33.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-136-IN01` | 引数なし | 現在のポーリングタイマーを参照 | 任意 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

#### 2.12.33.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-136-OUT01` | タイマー解除状態 | 既存タイマーの完全解除 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

#### 2.12.33.3 処理論理

1. `appState.rawTelemetryTimerId` が有効であれば `clearInterval` で解除し `null` へ戻す（[[02_internal_interface_specification#2.212 INT-AUT-136 stopRawTelemetryAutoRefresh|INT-AUT-136]]）。

#### 2.12.33.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| タイマー未設定時 | `ERR-NOT-002` | 無処理で安全に終了する |

### 2.12.34 FN-AUT-137 loadAndRenderRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.34.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-137-IN01` | 取得設定値 | コンソール行数およびコマンド件数設定 | 任意 | [[03_external_interface_specification#2.21 EXT-AUT-006 raw_telemetry_monitoring_api|EXT-AUT-006]] |

#### 2.12.34.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-137-OUT01` | 取得描画結果 | `appState.rawTelemetry` 更新と画面再描画 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

#### 2.12.34.3 処理論理

1. `apiFetchJson("/api/v1/raw-telemetry?sections=all&console_lines=300&command_limit=150")` を呼び出し、`appState.rawTelemetry` へ保存して `renderRawTelemetryView()` を実行する（[[02_internal_interface_specification#2.213 INT-AUT-137 loadAndRenderRawTelemetry|INT-AUT-137]]）。

#### 2.12.34.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 認証またはAPI失敗時 | `ERR-VAL-006` | エラーメッセージをヘッダーフィードバックへ表示する |

### 2.12.35 FN-AUT-138 renderRawTelemetryView

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.35.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-138-IN01` | dataスナップショット | `DAT-TYP-020` 準拠オブジェクト | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

#### 2.12.35.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-138-OUT01` | 描画完了結果 | `SCR-013-C01`〜`C07` のHTML更新 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013]] |

#### 2.12.35.3 処理論理

1. 7軸クロスチェック（`CHK-01`〜`CHK-07`）と5領域（コマンド・コンソール・Docker・AI/Git/GitHub API・ホストPC）をすべて `escapeHtml()` で無害化しつつ検索語・チャネル条件を適用して描画する（[[02_internal_interface_specification#2.214 INT-AUT-138 renderRawTelemetryView|INT-AUT-138]]）。

#### 2.12.35.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 対象要素欠如時 | `ERR-NOT-002` | 存在する要素のみ安全に更新する |

### 2.12.36 FN-AUT-139 exportRawTelemetryJson

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.36.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-139-IN01` | 引数なし | 最新の `appState.rawTelemetry` を使用 | 任意 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

#### 2.12.36.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-139-OUT01` | ダウンロード実行 | JSONファイル生成・保存 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C01]] |

#### 2.12.36.3 処理論理

1. `appState.rawTelemetry` を整形JSON Blobへ変換し、一時アンカー経由でダウンロード保存を実行する（[[02_internal_interface_specification#2.215 INT-AUT-139 exportRawTelemetryJson|INT-AUT-139]]）。

#### 2.12.36.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| データ未取得時 | `ERR-NOT-002` | 案内メッセージを表示して中断する |

### 2.12.37 FN-AUT-140 switchRawTelemetryTab

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.37.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-140-IN01` | tabNameパラメータ | `commands` / `console` / `docker` / `ai` / `host` | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C03]] |

#### 2.12.37.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-140-OUT01` | タブ切替副作用 | 選択タブ強調と該当パネル表示 | 必須 | [[07_screen_specification#3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー|SCR-013-C03]] |

#### 2.12.37.3 処理論理

1. 許可されたタブIDへ `appState.rawTelemetryTab` を更新し、タブボタンとパネルの `hidden` / `is-active` 属性を切り替える（[[02_internal_interface_specification#2.216 INT-AUT-140 switchRawTelemetryTab|INT-AUT-140]]）。

#### 2.12.37.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正タブ名指定時 | `ERR-VAL-006` | 既定タブ `commands` へフォールバックする |

### 2.12.38 FN-AUT-157 renderRepoStageAgentsSection

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.38.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-157-IN01` | card / repoItem | リポジトリ設定カード要素および `repositories[]` 要素 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

#### 2.12.38.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-157-OUT01` | DOM更新および収集済み `stage_agents` 辞書 | 9工程UI反映と送信用ペイロード | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.12.38.3 処理論理

1. `appState.agentProvidersCatalog` からリポジトリ単位および9工程別のプロバイダ選択肢を動的生成し、モデル・思考レベル選択を連動同期する。
2. 「推奨ハイブリッドプリセット適用」操作時に `appState.recommendedHybridPreset`（未取得時は内蔵定義）を9工程UIへ反映し、保存時に `stage_agents` ペイロードを構築して [[02_internal_interface_specification#2.234 INT-AUT-157 renderRepoStageAgentsSection|INT-AUT-157]] に従って返却する。

#### 2.12.38.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正数値・URL入力時 | `ERR-VAL-006` | バックエンド検証エラーをインライン通知する |

### 2.12.39 FN-AUT-159 syncModelAndThinkingElements

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.39.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-159-IN01` | providerName / modelEl / thinkingEl | プロバイダ識別子とセレクト要素群 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

#### 2.12.39.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-159-OUT01` | セレクト要素更新 | 連動候補と既定値の反映 | 必須 | [[07_screen_specification#3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー|SCR-011-C02]] |

#### 2.12.39.3 処理論理

1. 継承モードかつ空プロバイダ時は無効固定表示とし、それ以外はカタログからモデル一覧と思考レベル一覧を組み立て [[02_internal_interface_specification#2.236 INT-AUT-159 syncModelAndThinkingElements|INT-AUT-159]] に従って同期する。

#### 2.12.39.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| DOM要素不在時 | `ERR-NOT-002` | 早期リターンする |

### 2.12.40 FN-AUT-160 buildProviderOptionsHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.40.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-160-IN01` | selectedProvider / includeInheritOption | 選択プロバイダと継承オプション有無 | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] |

#### 2.12.40.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-160-OUT01` | option HTML文字列 | `<option>` 群 | 必須 | [[07_screen_specification#3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー|SCR-011-C02]] |

#### 2.12.40.3 処理論理

1. `appState.providerCatalog` のキー一覧（空時は標準8種フォールバック）を `escapeHtml` で保護して [[02_internal_interface_specification#2.237 INT-AUT-160 buildProviderOptionsHtml|INT-AUT-160]] に従って生成する。

#### 2.12.40.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| カタログ未取得時 | `ERR-NOT-002` | 標準8種リストへフォールバックする |

### 2.12.41 FN-AUT-161 getFallbackRecommendedHybridPreset

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.41.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-161-IN01` | なし | 引数なし | 任意 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.12.41.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-161-OUT01` | 推奨プリセットマップ | 9工程推奨設定の複製 | 必須 | [[06_data_structure_specification#2.23 DAT-TYP-023 StageAgentOverride|DAT-TYP-023]] |

#### 2.12.41.3 処理論理

1. `appState.recommendedHybridPreset` が取得済みならディープコピーし、未取得なら内蔵 `HC-55-02` 案A定義を [[02_internal_interface_specification#2.238 INT-AUT-161 getFallbackRecommendedHybridPreset|INT-AUT-161]] に従って返す。

#### 2.12.41.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| API未取得時 | `ERR-NOT-002` | 内蔵定義へフォールバックする |

### 2.12.42 FN-AUT-183 buildLocalStackKanbanGroupHtml

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.42.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-183-IN01` | localStack配列 | `snapshot.local_stack` 配列 | 必須 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F10]] |

#### 2.12.42.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-183-OUT01` | 階層グループHTML | エスケープ済みスタック階層HTML文字列 | 必須 | [[07_screen_specification#3.8 SCR-008 フルHD常時監視コックピット（計器盤カンバン）|SCR-008-C08]] |

#### 2.12.42.3 処理論理

1. `localStack` の各要素を `Layer 1` → `Layer 2` → ... の昇順でエスケープ整形し、依存チェーン（`base_branch ← #issue`）・4値状態バッジ・`diff_stat`・クリック属性 `data-stack-issue` を含む階層グループ HTML を構築し、[[02_internal_interface_specification#2.260 INT-AUT-183 buildLocalStackKanbanGroupHtml|INT-AUT-183]] に従って返却する。

#### 2.12.42.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 空配列または非配列入力時 | `ERR-VAL-001` | 空文字列を返却する |

### 2.12.43 FN-AUT-184 renderLocalStackQueuePanel

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.43.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-184-IN01` | localStack / focusIssueNumber | `local_stack[]` 配列および選択対象Issue番号 | 必須 | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] |

#### 2.12.43.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-184-OUT01` | マージキューDOM更新結果 | キュー一覧・4タブ・ボタン活性状態更新結果 | 必須 | [[07_screen_specification#3.9 SCR-009 日報・週報閲覧および即時返答ドロワー|SCR-009-C07]] |

#### 2.12.43.3 処理論理

1. `SCR-009-C07` のキュー層リストを描画し、選択層について `GET /api/v1/stack/{issue_number}/diff` を呼び出して4タブ（ローカルDiff / Stage B 4区分 / `HUMAN-CHECK` 確認・解消 / 完了コメントプレビュー）を更新する。
2. 最下層（`publishable === true`）にのみ確認ダイアログ付き「承認して main へ Squash 反映」ボタンを有効化し、`Layer 2` 以降は「Layer 1 反映待ち（ロック中）」表示で無効化する。また「差し戻し / 隔離（Drop）」（`delete_branch` 明示チェックボックス付き）および「手動 Restack」の実行後に `refreshOverview()` / `loadAndRenderReportsDrawer()` を呼び出し、[[02_internal_interface_specification#2.261 INT-AUT-184 renderLocalStackQueuePanel|INT-AUT-184]] に従って反映する。

#### 2.12.43.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| API通信・操作失敗時 | `ERR-SYS-999` | キュー状態フィードバック帯へエラー詳細を表示する |

### 2.12.44 FN-AUT-222 getSelectedEnvRepoId

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.44.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-222-IN01` | なし | `#repo-filter` 要素の現在選択値を参照する | 任意 | [[07_screen_specification#3.8 SCR-008 フルHD常時監視コックピット（計器盤カンバン）|SCR-008-C01]] |

#### 2.12.44.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-222-OUT01` | repo_id | `ALL` または空文字時は `""`、それ以外はトリム済み `repo_id` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.12.44.3 処理論理

1. `document.getElementById("repo-filter")?.value || "ALL"` を前後空白除去し、`!selVal || selVal === "ALL"` なら `""`、それ以外は `selVal` を返す（[[02_internal_interface_specification#2.305 INT-AUT-222 getSelectedEnvRepoId|INT-AUT-222]]）。

#### 2.12.44.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `#repo-filter` 要素不在時 | なし | 安全に `""` を返す |

### 2.12.45 FN-AUT-223 openEnvConfirmDialog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.45.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-223-IN01` | message / onConfirm / defaultIncludeQuarantined | 確認文言・承認コールバック・隔離残骸チェック初期値（既定 `false`） | 必須 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

#### 2.12.45.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-223-OUT01` | なし | `#env-confirm-dialog` を表示し `_pendingEnvConfirmAction` へコールバックを保持する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

#### 2.12.45.3 処理論理

1. `#env-confirm-dialog`・`#env-confirm-message`・`#chk-env-include-quarantined` を取得し、欠落時は早期returnする。
2. メッセージ・チェック初期値・`_pendingEnvConfirmAction` を設定し `dialogEl.hidden = false` とする（[[02_internal_interface_specification#2.306 INT-AUT-223 openEnvConfirmDialog|INT-AUT-223]]）。

#### 2.12.45.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 必須3DOM要素のいずれかが不在時 | なし | 例外を送出せず早期returnする |

### 2.12.46 FN-AUT-224 closeEnvConfirmDialog

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.46.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-224-IN01` | なし | `#env-confirm-dialog` と `_pendingEnvConfirmAction` を参照する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

#### 2.12.46.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-224-OUT01` | なし | ダイアログを非表示化し待機コールバック参照を破棄する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

#### 2.12.46.3 処理論理

1. `#env-confirm-dialog` が存在すれば `hidden = true` とし、`_pendingEnvConfirmAction = null` へ初期化する（[[02_internal_interface_specification#2.307 INT-AUT-224 closeEnvConfirmDialog|INT-AUT-224]]）。

#### 2.12.46.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `#env-confirm-dialog` 要素不在時 | なし | 参照破棄のみ実行し例外を送出しない |

### 2.12.47 FN-AUT-225 ensureEnvCleanupHandlersBound

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.12 PRG-AUT-006 24H365D運用監視GUIフロントエンドSPA|PRG-AUT-006]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.12.47.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-225-IN01` | なし | `#btn-cleanup-stale`・`#btn-env-confirm-cancel`・`#btn-env-confirm-ok` 要素を参照する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

#### 2.12.47.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-225-OUT01` | なし | 各ボタンへクリックハンドラを `dataset.bound = "1"` ガード付きで登録する | 任意 | [[07_screen_specification#3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー|SCR-010-C08]] |

#### 2.12.47.3 処理論理

1. `#btn-cleanup-stale`・`#btn-env-confirm-cancel`・`#btn-env-confirm-ok` に対し未登録（`!dataset.bound`）時のみ `dataset.bound = "1"` を設定してクリックイベントを登録する。
2. `#btn-cleanup-stale` 押下時は既定回収件数・隔離残骸件数を含む確認ダイアログを開き、承認時は `confirmed: true`・選択中 `repo_id` 付きで `POST /api/v1/state/cleanup-stale` を呼び出してドロワーとコックピットを再描画する（[[02_internal_interface_specification#2.308 INT-AUT-225 ensureEnvCleanupHandlersBound|INT-AUT-225]]）。

#### 2.12.47.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| `#btn-env-confirm-ok` クリックハンドラ内の非同期実行例外時 | `ERR-SYS-999` | `try/catch` で捕捉し `#env-action-feedback` へエラーメッセージ（``操作エラー: ${err.message \|\| err}``）を表示する（関数自体は例外非送出） |

## 2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール|MOD-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/daemon_process_manager.py` |
| 所属モジュール | `MOD-AUT-002` |

### 2.13.1 FN-AUT-087 validateDaemonStartParams

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール|PRG-AUT-007]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.13.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-087-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-087-IN02` | rawParamsパラメータ | 未検証の起動パラメータ辞書 | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.13.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-087-OUT01` | 検証済みパラメータ | ホワイトリスト通過後の正規化辞書 | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.13.1.3 処理論理

1. 許可キー集合を `poll_interval_seconds`, `max_concurrent_issues`, `simulate_workers`, `fetch_github`, `github_repo` に限定し、廃止済み AI 上書きキー（`agent_provider`, `model_name`, `thinking_level`）が渡された場合は型・値（`null`/空文字/文字列）を問わず未知キーとして `ERR-VAL-006` で拒否する。
2. 設定ファイル `scripts/autonomous_config.json` を正本参照し、省略パラメータおよび参照用プロバイダ・モデル・思考レベル・`stage_agents` 有効状況（`override_mode: "ssot_config"`, `stage_agents_enabled`, `stage_agents_count`, `stage_providers`）を補完した上で、数値範囲（`poll_interval_seconds`: 5〜3600、`max_concurrent_issues`: `1〜10` 整数、`bool`/`float` 拒否）、`validateBranchStrategyAndConcurrency`（`FN-AUT-167`：`local_stacked` 時 `1` 固定）および全有効リポジトリ合算上限（`1〜10`、プライマリ変更時は他有効リポジトリとの合算検査を含む `FN-AUT-178` 整合）、リポジトリ書式、およびシェルメタ文字非混入を検証する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.160 INT-AUT-087 validateDaemonStartParams|INT-AUT-087]] の仕様に沿って呼び出し元へ返却する。

#### 2.13.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正キー・範囲外数値・シェルメタ文字混入時 | `ERR-VAL-006` | `ValueError` を送出して呼び出し元へ通知する |

### 2.13.2 FN-AUT-088 buildDaemonPreflightReport

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール|PRG-AUT-007]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.13.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-088-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-088-IN02` | agentProviderパラメータ | 診断対象CLIプロバイダ名 | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F01]] |

#### 2.13.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-088-OUT01` | プリフライト診断辞書 | 実行環境・CLI検出・安全上限サマリー | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F08]] |

#### 2.13.2.3 処理論理

1. `agent_provider` 未指定（標準評価時）は `resolve_stage_agent_config()` を標準9工程（`A-Plan`〜`B-Review`）へ評価して実際に使用されるユニークなプロバイダ集合（`stage_agents` 空時は既定プロバイダ1件）を抽出し、全件の CLI/HTTP 検出可否を検査して全件利用可能時のみ `cli_available=True` / `simulate_recommended=False`（1件以上未検出時は `cli_available=False` / `simulate_recommended=True` と不足工程・プロバイダ案内および `stage_agents_preflight` 内訳一覧）を返す。`agent_provider` 明示指定（`?provider=` プレビュー）時は単一プロバイダ検査を実行し、実行環境区分・全プロバイダカタログ（`provider_catalog`）・アカウント検証ゲート・Docker DoD利用可否・安全上限を付与してサニタイズする。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.161 INT-AUT-088 buildDaemonPreflightReport|INT-AUT-088]] の仕様に沿って呼び出し元へ返却する。

#### 2.13.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 診断処理例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

### 2.13.3 FN-AUT-089 getDaemonRuntimeStatus

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール|PRG-AUT-007]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.13.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-089-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.13.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-089-OUT01` | デーモン状態辞書 | 稼働状態・PID・ログ配列（最大200行） | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.13.3.3 処理論理

1. `state_json_path` 省略時は内部 `_DaemonProcessRegistry.pid_lock_path()` から共通SSOT関数 `resolveDaemonPidLockPath`（`FN-AUT-185`）へ委譲して `daemon.pid.json` および `daemon.stop.signal` を参照する。管理中プロセスと `readDaemonPidLock`（`FN-AUT-186`）で読み取った `daemon.pid.json` の生存確認（`_DaemonProcessRegistry.is_pid_alive` は `isPidAlive` (`FN-AUT-141`) へ委譲）を行い、古いロックを自動回収した上で（CLI直接起動中デーモンの `managed_by_gui: false` 含む）任意指定 `agent_provider`（不正値は `ERR-VAL-006`）に基づく最新状態・プリフライト診断・マスク済みログを返却する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.162 INT-AUT-089 getDaemonRuntimeStatus|INT-AUT-089]] の仕様に沿って呼び出し元へ返却する。

#### 2.13.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 状態読込失敗時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |
| `state_json_path` 省略時の設定 `daemon.state_file_path` 境界違反時 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外参照を遮断する |

### 2.13.4 FN-AUT-090 startManagedDaemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール|PRG-AUT-007]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.13.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-090-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-090-IN02` | rawParamsパラメータ | 起動パラメータ辞書 | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.13.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-090-OUT01` | 起動後状態辞書 | `RUNNING` 状態およびPID情報 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.13.4.3 処理論理

1. 排他ロックで二重起動を拒否し、`state_json_path` 省略時は `resolveDaemonPidLockPath`（`FN-AUT-185`）へ委譲して親ディレクトリへPIDロックを配置する。`validateDaemonStartParams` 通過後の基本引数（`--poll-interval`, `--max-concurrent-issues`, `--branch-strategy`, `--github-repo` 等のみとし `--agent-provider`・`--model-name`・`--thinking-level` は一切付与しない）を `shell=False` で起動し、`acquireDaemonPidLock`（`FN-AUT-187`）によるPIDロック保存（`override_mode: "ssot_config"`, `stage_agents_enabled` 等含む、子プロセス終了時は自己所有確認付き `releaseDaemonPidLock` `FN-AUT-188` で解放）と標準出力ログ収集スレッドを開始する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.163 INT-AUT-090 startManagedDaemon|INT-AUT-090]] の仕様に沿って呼び出し元へ返却する。

#### 2.13.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 稼働中の二重起動要求時 | `ERR-VAL-007` | `RuntimeError` を送出しHTTP `409` で拒否する |
| `state_json_path` 省略時の設定 `daemon.state_file_path` 境界違反時 | `ERR-VAL-006` | `ValueError` を送出してリポジトリ外書込を遮断する |

### 2.13.5 FN-AUT-091 stopManagedDaemon

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール|PRG-AUT-007]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.13.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-091-IN01` | repoRootパラメータ | リポジトリルートディレクトリ | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |
| `FN-AUT-091-IN02` | forceConfirmedパラメータ | 強制終了および明示確認フラグ | 任意 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018-F06]] |

#### 2.13.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-091-OUT01` | 停止処理状態辞書 | `STOPPING` または `STOPPED` 状態情報 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017]] |

#### 2.13.5.3 処理論理

1. `state_json_path` 省略時は `daemon.state_file_path` を `resolveConfiguredRepoPath`（`FN-AUT-111`）で安全解決した親ディレクトリ配下へ停止シグナルファイルを作成し、OSグレースフル停止シグナル送信を行い、15秒タイムアウト超過かつ `confirmed=True` の場合のみ強制終了を許可する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.164 INT-AUT-091 stopManagedDaemon|INT-AUT-091]] の仕様に沿って呼び出し元へ返却する。

#### 2.13.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| タイムアウト未超過または未確認の強制終了要求時、または設定 `daemon.state_file_path` 境界違反時 | `ERR-VAL-006` | `ValueError` を送出しHTTP `400` または `403` で拒否する |

### 2.13.6 FN-AUT-092 appendDaemonLogLine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.13 PRG-AUT-007 デーモンプロセスライフサイクル管理モジュール|PRG-AUT-007]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.13.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-092-IN01` | rawLineパラメータ | デーモン標準出力の1行文字列 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F09]] |

#### 2.13.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-092-OUT01` | マスク済みログ行 | サニタイズ済み文字列 | 必須 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F09]] |

#### 2.13.6.3 処理論理

1. 入力行へ `mask_sensitive_text` を適用し、最大200行のリングバッファへスレッドセーフに追記する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.165 INT-AUT-092 appendDaemonLogLine|INT-AUT-092]] の仕様に沿って呼び出し元へ返却する。

#### 2.13.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| バッファ操作例外時 | `ERR-SYS-999` | 例外送出または異常ステータス返却により呼び出し元へ通知する |

## 2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール|MOD-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/gui_desktop_launcher.py` |
| 所属モジュール | `MOD-AUT-002` |

### 2.14.1 FN-AUT-093 checkGuiServerHealth

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-093-IN01` | hostPortパラメータ | 対象ホストおよびポート番号 | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.14.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-093-OUT01` | 疎通判定結果 | 正常応答時に `true` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.14.1.3 処理論理

1. `getGuiServerHealthInfo`（`FN-AUT-115`）を呼び出して `GET /healthz` からステータス200かつ `status === "ok"` の詳細辞書を取得できた場合のみ `True`、失敗時は `False` を返す。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.166 INT-AUT-093 checkGuiServerHealth|INT-AUT-093]] の仕様に沿って呼び出し元へ返却する。

#### 2.14.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 接続拒否・タイムアウト時 | `ERR-ENV-004` | 安全に `False` を返却し未起動扱いとする |

### 2.14.2 FN-AUT-094 ensureGuiServerRunning

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-094-IN01` | repoRootModeパラメータ | リポジトリルート、起動モード、待機秒数、`restart` フラグ、および任意DI関数（`health_fn`, `health_info_fn`, `stop_fn`） | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.14.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-094-OUT01` | サーバー確保情報 | URL・新規起動フラグ・再起動フラグ（`restarted`）・旧世代検知フラグ（`stale_detected`）辞書 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.14.2.3 処理論理

1. `bool` を返すカスタム `health_fn` 注入時の後方互換を維持しつつ、標準経路では `getGuiServerHealthInfo` により稼働中サーバーの `code_signature` と `repo_root_digest` を検証する。
2. 署名一致かつ `restart=False` の場合は二重起動せず即座に再利用結果を返し、`code_signature` 欠落・不一致、別リポジトリ一致、または `restart=True` 時は `stopGuiServer`（`docker` 時は `--force-recreate`）で安全停止した上で最新サーバーを起動し、ヘルスチェック通過まで最大30秒待機する。
3. 処理結果を内部インターフェース [[02_internal_interface_specification#2.167 INT-AUT-094 ensureGuiServerRunning|INT-AUT-094]] の仕様に沿って呼び出し元へ返却する。

#### 2.14.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 待機時間内にサーバーが応答しない場合 | `ERR-ENV-004` | `RuntimeError` を送出する |

### 2.14.3 FN-AUT-095 detectAppModeBrowser

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-095-IN01` | urlPlatformパラメータ | 接続URLおよびOS名 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.14.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-095-OUT01` | ブラウザコマンド情報 | `--app` 起動コマンド配列またはフォールバック指示 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.14.3.3 処理論理

1. ChromeおよびEdgeの標準パス・PATHを検索し、検出時は `--app=<url>` コマンドを返し、未導入時は既定ブラウザ起動フォールバックを返す。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.168 INT-AUT-095 detectAppModeBrowser|INT-AUT-095]] の仕様に沿って呼び出し元へ返却する。

#### 2.14.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ブラウザバイナリ未検出時 | `ERR-ENV-004` | 既定ブラウザフォールバック指定を返却する |

### 2.14.4 FN-AUT-096 launchGuiDesktopApp

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-096-IN01` | launchOptionsパラメータ | 起動モード・ホスト・ポート設定 | 必須 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.14.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-096-OUT01` | 起動サマリー辞書 | 接続URL・ブラウザ方式・新規起動フラグ | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

#### 2.14.4.3 処理論理

1. `ensureGuiServerRunning`（`restart` フラグを含む）でサーバー準備完了を確認後、`detectAppModeBrowser` で決定したアプリウィンドウを起動する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.169 INT-AUT-096 launchGuiDesktopApp|INT-AUT-096]] の仕様に沿って呼び出し元へ返却する。

#### 2.14.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| サーバー待機失敗またはウィンドウ起動失敗時 | `ERR-ENV-004` | `RuntimeError` を送出する |

### 2.14.5 FN-AUT-097 buildShortcutDefinition

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-097-IN01` | repoRootPlatformパラメータ | リポジトリルート、OS名、アプリ名 | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

#### 2.14.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-097-OUT01` | ショートカット定義辞書 | OS別ショートカットファイル内容およびアイコン相対パス | 必須 | [[05_file_format_specification#2.8 DAT-FIL-008 GuiWebAppManifestFile|DAT-FIL-008]] |

#### 2.14.5.3 処理論理

1. Windows向け `.lnk` 引数構成、macOS向け `.command` 内容、Linux向け `.desktop` 内容を構築する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.170 INT-AUT-097 buildShortcutDefinition|INT-AUT-097]] の仕様に沿って呼び出し元へ返却する。

#### 2.14.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 非対応OS指定時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.14.6 FN-AUT-098 guiDesktopLauncherMain

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-098-IN01` | argvパラメータ | コマンドライン引数配列 | 任意 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.14.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-098-OUT01` | 終了コード | 正常時 `0`、異常時 `1` | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.14.6.3 処理論理

1. `launch`（`--restart` 対応）・`health`・`stop`・`install-shortcut` サブコマンドを解析・実行し、結果をJSON形式で標準出力へ返却する。
2. 処理結果を内部インターフェース [[02_internal_interface_specification#2.171 INT-AUT-098 guiDesktopLauncherMain|INT-AUT-098]] の仕様に沿って呼び出し元へ返却する。

#### 2.14.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| ランチャー処理失敗時 | `ERR-ENV-004` | エラー詳細を標準エラー出力へ出し終了コード `1` を返す |

### 2.14.7 FN-AUT-115 getGuiServerHealthInfo

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-115-IN01` | hostPortTimeoutパラメータ | `host`、`port`、`timeout_sec`、および任意 `urlopen_fn` | 任意 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016]] |

#### 2.14.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-115-OUT01` | ヘルス詳細辞書 | `DAT-TYP-019` 準拠辞書または未起動時 `None` | 任意 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

#### 2.14.7.3 処理論理

1. `GET /healthz` へ問い合わせ、HTTP 200 かつ `status == "ok"` のJSON辞書を [[02_internal_interface_specification#2.188 INT-AUT-115 getGuiServerHealthInfo|INT-AUT-115]] に沿って返却し、接続不能時は `None` を返す。

#### 2.14.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 接続拒否・タイムアウト時 | `ERR-ENV-004` | 安全に `None` を返却し未起動扱いとする |

### 2.14.8 FN-AUT-116 stopGuiServer

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.14 PRG-AUT-008 デスクトップアプリ風GUIランチャー・ショートカット導入モジュール|PRG-AUT-008]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.14.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-116-IN01` | stopOptionsパラメータ | `repo_root`, `host`, `port`, `mode`, `confirmed`, `stop_daemon_first`, `timeout_seconds` | 必須 | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] |

#### 2.14.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-116-OUT01` | 停止結果辞書 | `stopped`, `method`, `legacy_server_detected` を含む辞書 | 必須 | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] |

#### 2.14.8.3 処理論理

1. `mode == "docker"` 時は `docker compose stop autonomous-gui`、`mode == "host"` 時は `POST /api/v1/server/shutdown` を送信し、HTTP `404`（旧世代サーバー）時は安全シグナル停止または手動再起動案内を返却する。
2. `/healthz` の応答消失まで待機し、[[02_internal_interface_specification#2.189 INT-AUT-116 stopGuiServer|INT-AUT-116]] に沿って停止結果を返却する。

#### 2.14.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| デーモン稼働中未確認（HTTP 409）時 | `ERR-VAL-007` | 確認要求メッセージ付きの `RuntimeError` を送出する |
| 停止タイムアウト超過時 | `ERR-ENV-004` | タイムアウトエラーを送出する |

## 2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール|MOD-AUT-002]] |
| 状態 | Approved |
| 後継ID | なし |
| 実装ファイル | `scripts/raw_telemetry_collector.py` |
| 所属モジュール | `MOD-AUT-002` |

### 2.15.1 FN-AUT-123 maskRawTelemetryText

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.1.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-123-IN01` | textパラメータ | マスク対象生文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.15.1.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-123-OUT01` | マスク済み文字列 | パス・シークレットマスク済み文字列 | 必須 | [[06_data_structure_specification#2 データ構造|データ構造]] |

#### 2.15.1.3 処理論理

1. `mask_sensitive_text()` を適用し、続けて `KEY=value`・`$env:KEY=...` 形式のシークレット環境変数と代表APIキー接頭辞を `<redacted-token>` へ置換して [[02_internal_interface_specification#2.199 INT-AUT-123 maskRawTelemetryText|INT-AUT-123]] に沿って返却する。

#### 2.15.1.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 文字列変換失敗時 | `ERR-SYS-999` | 例外を送出する |

### 2.15.2 FN-AUT-124 runReadonlyProbeCommand

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.2.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-124-IN01` | argvおよび実行条件 | `argv`、`cwd`、`timeout_sec`、任意 `runner` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

#### 2.15.2.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-124-OUT01` | プローブ証跡辞書 | `probe_meta`・`stdout`・`stderr` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

#### 2.15.2.3 処理論理

1. `shell=False`・5秒タイムアウトで固定読み取り専用コマンドを実行し、未導入時は `UNAVAILABLE`、タイムアウト時は `TIMEOUT`、非ゼロ終了時は `ERROR`、成功時は `OK` として [[02_internal_interface_specification#2.200 INT-AUT-124 runReadonlyProbeCommand|INT-AUT-124]] に沿って返す。

#### 2.15.2.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| コマンド未導入・タイムアウト時 | `ERR-ENV-004` | `probe_meta.status` へエラー状態を明示して返却する |

### 2.15.3 FN-AUT-125 appendRawCommandAudit

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.3.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-125-IN01` | コマンドイベント情報 | `repo_root`, `category`, `command_raw`, `argv`, `status`, `returncode`, `stdout_raw`, `stderr_raw` | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

#### 2.15.3.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-125-OUT01` | 記録レコード辞書 | マスク・切詰済みJSONLレコード | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

#### 2.15.3.3 処理論理

1. `resolve_configured_repo_path` で台帳パスを検証し、`stdout`/`stderr` を16KBへ切り詰め、全体をマスクして `docs/reports/raw_command_audit.jsonl` へ追記し500件超過時はローテーションする（[[02_internal_interface_specification#2.201 INT-AUT-125 appendRawCommandAudit|INT-AUT-125]]）。

#### 2.15.3.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| リポジトリ外パス指定時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.15.4 FN-AUT-126 readRawCommandAudit

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.4.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-126-IN01` | 読込条件 | `repo_root`、`limit`（1〜500） | 必須 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] |

#### 2.15.4.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-126-OUT01` | 台帳読込辞書 | `entries` 配列とメタ情報 | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F04]] |

#### 2.15.4.3 処理論理

1. JSONL各行を安全パースし、新着順で最新 `limit` 件とファイル鮮度メタを [[02_internal_interface_specification#2.202 INT-AUT-126 readRawCommandAudit|INT-AUT-126]] に沿って返却する。

#### 2.15.4.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 境界外パス指定時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.15.5 FN-AUT-127 appendRawConsoleLine

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.5.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-127-IN01` | コンソール行引数 | `repo_root`, `line`, `channel` | 必須 | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] |

#### 2.15.5.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-127-OUT01` | 記録済み行 | JST時刻・チャネル付きマスク行 | 必須 | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] |

#### 2.15.5.3 処理論理

1. 入力行をマスクして `[JST][channel] text` へ整形し、`docs/reports/raw_console_output.log` へ追記して1,000行超過時ローテーションを行う（[[02_internal_interface_specification#2.203 INT-AUT-127 appendRawConsoleLine|INT-AUT-127]]）。

#### 2.15.5.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 境界外パス指定時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.15.6 FN-AUT-128 readRawConsoleLines

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.6.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-128-IN01` | コンソール読込条件 | `repo_root`, `limit`, `channel` | 必須 | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] |

#### 2.15.6.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-128-OUT01` | コンソール生出力辞書 | `lines`・`raw_text`・総行数メタ | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F05]] |

#### 2.15.6.3 処理論理

1. `raw_console_output.log` を読み込み、指定チャネルで絞り込んだ末尾 `limit` 行を [[02_internal_interface_specification#2.204 INT-AUT-128 readRawConsoleLines|INT-AUT-128]] に沿って返却する。

#### 2.15.6.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 境界外パス指定時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.15.7 FN-AUT-129 collectDockerRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.7.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-129-IN01` | Dockerプローブ条件 | `repo_root`, `runner`, `max_containers`, `timeout_sec` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F06]] |

#### 2.15.7.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-129-OUT01` | Docker生データ辞書 | `info`・`ps_a`・`containers`（諸条件/`docker_sock_mounted`）・各 `probe_meta` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F06]] |

#### 2.15.7.3 処理論理

1. `docker info`・`ps -a`・`stats` を実行し、稼働中最大10件へ `docker top` と `docker inspect` を実行して諸条件および `/var/run/docker.sock` マウント有無を抽出し [[02_internal_interface_specification#2.205 INT-AUT-129 collectDockerRawTelemetry|INT-AUT-129]] に沿って返す。

#### 2.15.7.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| Docker未起動・タイムアウト時 | `ERR-ENV-004` | `probe_meta.status` を `UNAVAILABLE` / `TIMEOUT` で返却する |

### 2.15.8 FN-AUT-130 collectAiAndGitRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.8.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-130-IN01` | AI・Git収集条件 | `repo_root`, `state_json_path`, `runner`, `daemon_status`, `github_api_telemetry`, `command_entries` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

#### 2.15.8.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-130-OUT01` | 生成AI・Git・API生データ辞書 | 設定JSON・PID実体照合・状態鮮度・`git log`・Worktree・GitHub API鮮度・最新ワーカーCLIコマンド | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F07]] |

#### 2.15.8.3 処理論理

1. 設定JSON・`daemon.pid.json`（OS実PIDコマンドライン照合込み）・`daemon_state.json` 鮮度・`git rev-parse`/`status`/`worktree list`/`git log -n 10`・`github_api_telemetry` を収集し [[02_internal_interface_specification#2.206 INT-AUT-130 collectAiAndGitRawTelemetry|INT-AUT-130]] に沿って返す。

#### 2.15.8.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 設定パス境界逸脱時 | `ERR-VAL-006` | `ValueError` を送出する |

### 2.15.9 FN-AUT-131 collectHostRawTelemetry

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.9.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-131-IN01` | ホストプローブ条件 | `repo_root`, `runner`, `os_name`, `dockerenv_exists`, `max_processes` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F08]] |

#### 2.15.9.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-131-OUT01` | ホストPC生データ辞書 | `execution_scope`・CPU/メモリ・上位100プロセス・`listen_ports`・`external_connections`・`probe_meta` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F08]] |

#### 2.15.9.3 処理論理

1. `execution_scope` を判定し、Windows時は固定PowerShell一括照会（`CommandLine` 権限制限区別込み）、Linux/コンテナ時は `/proc` と `ps` / `ss`（`/proc/net/tcp` フォールバック込み）で収集し [[02_internal_interface_specification#2.207 INT-AUT-131 collectHostRawTelemetry|INT-AUT-131]] に沿って返す。

#### 2.15.9.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| OSコマンド失敗・タイムアウト時 | `ERR-ENV-004` | `probe_meta.status` を明示して返却する |

### 2.15.10 FN-AUT-132 buildTruthVerificationChecks

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.10.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-132-IN01` | 収集済み各領域生データ | `docker_data`, `ai_git_data`, `host_data`, `command_data`, `console_data` | 必須 | [[06_data_structure_specification#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] |

#### 2.15.10.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-132-OUT01` | 7軸検証配列 | `CHK-01`〜`CHK-07` 配列 | 必須 | [[06_data_structure_specification#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] |

#### 2.15.10.3 処理論理

1. PID実在＆`--simulate-workers`、状態鮮度、モデル/思考レベル3点、Docker隔離諸条件、ホスト安全性、直近 `git log` vs カンバン、GitHub API実レスポンス時刻の7軸を突き合わせ [[02_internal_interface_specification#2.208 INT-AUT-132 buildTruthVerificationChecks|INT-AUT-132]] に沿って判定する。

#### 2.15.10.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 比較対象未取得時 | `ERR-NOT-002` | 偽装せず `UNAVAILABLE` または `WARN` を返却する |

### 2.15.11 FN-AUT-133 collectRawTelemetrySnapshot

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[#2.15 PRG-AUT-009 生データリアルタイム監視・真実性検証コレクター|PRG-AUT-009]] |
| 状態 | Approved |
| 後継ID | なし |

#### 2.15.11.1 入力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-133-IN01` | スナップショット要求引数 | `repo_root`, `sections`, `console_lines`, `command_limit` | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

#### 2.15.11.2 出力項目

| 項目ID | 名称 | 意味・意図 | 必須 | 形式参照 |
| :--- | :--- | :--- | :--- | :--- |
| `FN-AUT-133-OUT01` | 統合スナップショット辞書 | 全体マスク済みの `DAT-TYP-020` オブジェクト | 必須 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] |

#### 2.15.11.3 処理論理

1. クエリパラメータを検証し、`ThreadPoolExecutor` で要求プローブを並列収集して7軸クロスチェックと `sanitize_payload()` 全体サニタイズを施し [[02_internal_interface_specification#2.209 INT-AUT-133 collectRawTelemetrySnapshot|INT-AUT-133]] に沿って返す。

#### 2.15.11.4 異常系

| 条件 | エラーコード | 動作 |
| :--- | :--- | :--- |
| 不正クエリ値・パス境界逸脱時 | `ERR-VAL-006` | `ValueError` を送出する |

## 2.16 PRG-AUT-010 自律開発設定SSOT解決・検証モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール\|MOD-AUT-001]] |
| 状態 | Approved |
| 後継ID | なし |
| 主要ファイル | `scripts/autonomous_config_ssot.py` |

### 2.16.1 FN-AUT-199 validateAutonomousConfigSchema

- 入力: 設定辞書 `cfg`（[[02_internal_interface_specification#2.276 INT-AUT-199 validateAutonomousConfigSchema\|INT-AUT-199]]）。
- 処理論理: `daemon` 配下の廃止重複キー（`github_repo`, `max_concurrent_issues`, `active_agent_provider`, `active_model_name`, `active_thinking_level`, `state_file_path`, `stage_agents`）を検出し1件でもあれば `[ERR-VAL-006]` を送出する。`repositories[]` が1件以上の辞書配列で各 `repo_id` が `owner/repo` 形式であること、`poll_interval_seconds` が `5〜3600` の非 `bool` 数値であること、`gui_server.host` が非空・制御/危険文字・スキーム非混入、`gui_server.port` が `1〜65535` の厳密整数であることを検証する。

### 2.16.2 FN-AUT-200 loadValidatedAutonomousConfig

- 入力: `repo_root`, `default_factory`（[[02_internal_interface_specification#2.277 INT-AUT-200 loadValidatedAutonomousConfig\|INT-AUT-200]]）。
- 処理論理: `scripts/autonomous_config.json` を UTF-8（BOM耐性）で読込し（破損JSONは `[ERR-VAL-006]`）、不在時は `default_factory()` で SSOT 既定辞書を生成し、`validate_autonomous_config_schema()` を通過させて返却する。

### 2.16.3 FN-AUT-201 resolveActiveRepositoryConfig

- 入力: `cfg`, `repo_id=None`（[[02_internal_interface_specification#2.278 INT-AUT-201 resolveActiveRepositoryConfig\|INT-AUT-201]]）。
- 処理論理: `repo_id` 明示一致 → 先頭 `enabled == true` → 先頭要素の単一規則で対象リポジトリ設定辞書を返却する。

### 2.16.4 FN-AUT-202 resolveUniqueStateFilePaths

- 入力: `repo_root`, `cfg`, `enabled_only=True`, `state_json_path=None`（[[02_internal_interface_specification#2.279 INT-AUT-202 resolveUniqueStateFilePaths\|INT-AUT-202]]）。
- 処理論理: `state_json_path` 明示時はそれを優先し、それ以外は対象 `repositories[]` の `state_file_path` をリポジトリ境界検証付きで解決・重複排除して返す。

### 2.16.5 FN-AUT-203 resolveGuiServerBindConfig

- 入力: `cfg`, `host=None`, `port=None`（[[02_internal_interface_specification#2.280 INT-AUT-203 resolveGuiServerBindConfig\|INT-AUT-203]]）。
- 処理論理: 未指定項目を `cfg["gui_server"]` から解決し、ホスト・ポートの厳格検証を通過した `(host, port)` タプルを返す。

### 2.16.6 FN-AUT-204 resolveGuiAllowedOrigins

- 入力: `cfg`, `host=None`, `port=None`（[[02_internal_interface_specification#2.281 INT-AUT-204 resolveGuiAllowedOrigins\|INT-AUT-204]]）。
- 処理論理: `gui_server.allowed_origins` が明示指定（配列）されていれば尊重し、未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出して返す。

### 2.16.7 FN-AUT-205 validateEnvType

- 入力: `raw_env`, `field_name="env_policy"`（[[02_internal_interface_specification#2.282 INT-AUT-205 validateEnvType\|INT-AUT-205]]）。
- 処理論理: 非文字列・`None` を `[ERR-VAL-006]` 拒否し、`strip()` 後の値が `VALID_ENV_TYPES`（`("local", "local-vm", "cloud")`）に厳密一致する場合のみ返却、それ以外（空・大文字・`"local-http"`・`"docker-container"` 等）は `[ERR-VAL-006]` を送出する。

### 2.16.8 FN-AUT-206 buildProviderCliSpec

- 入力: `provider_cfg`（[[02_internal_interface_specification#2.283 INT-AUT-206 buildProviderCliSpec\|INT-AUT-206]]）。
- 処理論理: `execution_mode`, `model_flag_template`, `thinking_level_flag_template`, `default_model`, および `worker_commands` 内に `re.search(r"\brun\s+\{local_model_name\}", tpl)` が一致するかを示す `uses_positional_local_model` の5キー軽量辞書を導出する。併せて `WORKFLOW_STAGE_TO_WORKER_STAGE` を正本とし `WORKER_STAGE_TO_WORKFLOW_STAGE` を逆引き生成して公開する。

### 2.16.9 FN-AUT-207 extractWorkerCliModelAndThinking

- 入力: `command_raw`, `provider_cfg`（[[02_internal_interface_specification#2.284 INT-AUT-207 extractWorkerCliModelAndThinking\|INT-AUT-207]]）。
- 処理論理: `provider_cfg` が非辞書なら両抽出不可フラグ `False` で安全返却する。`execution_mode == "http"` かつ `HTTP POST ` 開始時は `^HTTP\s+POST\s+\S+\s+\(([^)]*)\)\s*$` で抽出（`()` は空モデルで `model_extractable=True`）。CLI時は `model_flag_template` / `thinking_level_flag_template` を `re.escape()`（プレースホルダ外側クォート除去、`=`/空白許容、`"(?P<val_dq>[^"]+)"|'(?P<val_sq>[^']+)'|(?P<val_bare>\S+)`）へ変換して抽出する。`model_flag_template` が空かつ `uses_positional_local_model=True` の場合は `\brun\s+(?:"..."|'...'|\S+)` から抽出する。

### 2.16.10 FN-AUT-208 resolveExpectedStageAgent

- 入力: `repo_cfg`, `provider_catalog`, `startup_opts`, `stage_key`（[[02_internal_interface_specification#2.285 INT-AUT-208 resolveExpectedStageAgent\|INT-AUT-208]]）。
- 処理論理: `stage_key` が標準9工程かつ `repo_cfg["stage_agents"]` 定義ありの場合は `startup_opts` を継承せず、`validate_stage_agents_config()` と同一規則（未指定プロバイダ→`repo_cfg.active_agent_provider`、未指定モデル→カタログ `default_model`、未指定思考→`"default"`）で解決し `source="stage_override"` を返す。未定義または標準9工程外（`"stage_b"` 等）の場合は `startup_opts` → `repo_cfg` 順で解決し `source="startup_or_repository_default"` を返す。

### 2.16.11 連携モジュール差分（PBI-072）

- `scripts/sandbox_monitor.py`: `classify_execution_environment()` は `env_override is not None` 時に `validate_env_type()` で Fail-Fast 検証する。`inspect_worker_environment()` は `invalid_env_type_reason` 指定時に監視側再プローブを行わず `env_type="unknown"` を保持し、既存 `boundary_checks["docker_isolation"]` へ `ESCAPE_DETECTED`（`[ERR-ENV-005]`）と `escape_events` を記録する。
- `scripts/autonomous_daemon.py`: `_resolve_cycle_stage_context()` は `default_env_type` を `validate_env_type()` で検証して `env_type`（正規3値）と `execution_mode`（`"cli"`/`"http"`）を分離返却する。`execute_stateless_worker_stage()` は `stage_key` と `agent_provider=resolved_provider_for_cli` を監査台帳へ記録する。
- `scripts/autonomous_gui_server.py`: `load_gui_config()`・`_update_repositories_config()` で `env_policy` を検証し、`GET /api/v1/environments` で `?env=` 検証・`by_env_type.unknown` 計上・欠損/非正規 `env_type` の `invalid_env_type_reason` 経由 Fail-Closed 判定を行う。カンバンカードは欠損/非正規時に `"unknown"` を設定する。
- `scripts/raw_telemetry_collector.py`: `append_raw_command_audit()` に `stage_key`/`agent_provider` を追加し、`config_obj["daemon"]["agent_providers"]` に軽量仕様投影を格納する。`latest_worker_command` から `worker_review_gate` 等の非AIワーカーコマンドを除外し、`CHK-03` は `parse_error`→`MISMATCH`・`resolve_expected_stage_agent()`（`local-llm` 空モデル→`default_model` 展開）・`extract_worker_cli_model_and_thinking()`・未抽出→`MISMATCH`（`HC-76-02` 案A）で判定する。
- `gui/app.js`: カンバン `env_type` フォールバックを `"-"`、`SCR-010` テーブル表示を `sess.env_type || "unknown"` とし、`by_env_type.unknown` 件数があれば表示へ反映する。

## 2.17 ハンドオフ実証跡抽出および正本 SSOT 統一差分（PBI-073）

### 2.17.1 FN-AUT-209 collectHandoffGitEvidence

- 入力: `repo_root`, `base_ref=None`（[[02_internal_interface_specification#2.286 INT-AUT-209 collectHandoffGitEvidence\|INT-AUT-209]]）。
- 処理論理: `.git` 存在下で `git rev-parse --short HEAD` により実コミットハッシュを取得し、未コミット差分（`git status --porcelain`）および `base_ref` 指定時のコミット済み差分（`git diff --name-only <base_ref>..HEAD`）を統合する。さらに設計書・テスト仕様書・成績書・RTM 各ファイルの `git diff --unified=0` ハンクヘッダから実変更行範囲（例: `"12-28"`、差分なし時は `"N/A（変更なし）"`）を算出し、`line_ranges` 辞書・`commit_hash`・`base_ref`・`changed_files` を返却する。Git 不在または `git rev-parse` 失敗時はダミー値を返さず `ValueError("[ERR-VAL-008] ...")` を送出する。

### 2.17.2 FN-AUT-210 parseDodMetricsFromResult

- 入力: `dod_ok`, `dod_msg`, `command_results`（[[02_internal_interface_specification#2.287 INT-AUT-210 parseDodMetricsFromResult\|INT-AUT-210]]）。
- 処理論理: `run_configured_dod_commands()` 拡張結果（コマンド別終了コード・標準出力/標準エラー）から、ビルド終了コード・エラー件数、テストコマンド・終了コード・総テストケース数・合格件数・不合格件数（`Ran N tests` / `FAILED (failures=..., errors=...)`）、および RTM 終了コード・断絶件数（`断絶` / `errors` 実測）を構造化抽出する。テスト件数や終了コードが未実測・解析不能な場合はダミーの `0`/`1` を返さず `None` またはエラーで明示する。`run_configured_dod_commands(..., return_details=True)` で構造化辞書を直接取得可能にする（既定 `False` は既存 `(bool, str)` 契約維持）。

### 2.17.3 FN-AUT-211 extractPbiHandoffMetadata

- 入力: `pbi_path`, `repo_root`（[[02_internal_interface_specification#2.288 INT-AUT-211 extractPbiHandoffMetadata\|INT-AUT-211]]）。
- 処理論理: 対象 PBI ファイルの YAML Frontmatter および本文を解析し、`pbi_type`, `status`, `pbi_rel_path`, `pbi_dir`, `pbi_file`, `related_req_ids`, `related_mod_ids`, `related_test_ids`, `added_test_st_ids`, `added_test_it_ids`, `added_test_ut_ids` を抽出する。関連 ID が未記入の工程（例: `A-Plan` 時点での `MOD`/`TEST`）は明示的な未設定文字列ではなく `from_stage` 契約と整合した値として呼び出し元が渡し、別案件固定 ID は一切混入させない。

### 2.17.4 連携ファイル差分（PBI-073）

- `scripts/autonomous_daemon.py`: 呼出元 3 箇所（`01_a_plan_to_b1.md`, `02_b1_to_b2.md`〜`06_b5_to_b6.md`, `07_b6_review_report.md`）で `FN-AUT-209`〜`211` と実レビュー結果から全必須証跡辞書を構築して渡し、`hf07_val.get("decision") != "PASS"` 時は違反ログ記録・`current_handoff_path = None`・`STAGE_B_SPLIT_FAILED_SKIPPED` 隔離へ遷移する。`_build_fallback_handoff_template()` も正本 `tpl_87`〜`tpl_93` と同時同期する。
- `docs/templates/tpl_91_handoff_b4_to_b5.md` / `tpl_92_handoff_b5_to_b6.md`: `HC-77-02` 案A に従い `消化率`・`{{COVERAGE_RATE}}` を撤去し、正本 4 指標（総テストケース数・合格件数・不合格件数・トレーサビリティ断絶件数）へ統一する。
- `AGENTS.md` / `GEMINI.md`（完全バイト一致維持）、`.agents/rules/ipa-process-gate.md`（24,000B 以内維持）、`.agents/skills/ipa-*/SKILL.md`、`IPA_FRAMEWORK_SETUP.md`（`HC-77-01` 案A / `HC-77-03` 案A）: `--mode templates`・`docs/legacy/`・不在 `01_system_architecture_design.md` / `tpl_01_system_architecture_design.md`・成績書サマリー廃止語・旧 ID（`REQ-F-*`/分類コードなし旧モジュールID/`Q-ID`/`Q-xxx`）・旧テンプレート名・`bugfix` スキップ可表記を現行正本へ統一する。

## 2.18 PRG-DOC-002 検証ルールSSOT共通モジュール

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `MOD-DOC-001` |
| 状態 | Approved |
| 後継ID | なし |
| ファイルパス | `scripts/validation_rules_ssot.py` |
| 概要 | Python標準ライブラリのみに依存し、正本規約表の動的読込、ID正規表現、Q-09検出・全体消費マスク、PBI/AC検証、完了判定、およびコミットフック用CLIを一元提供する最下層共通モジュール |

### 2.18.1 FN-DOC-021 loadRuleTableStrict

- 入力: `path`, `heading_keyword`（[[02_internal_interface_specification#2.289 INT-DOC-021 loadRuleTableStrict\|INT-DOC-021]]）。
- 処理論理: フェンスドコードブロックを除外して見出しに `heading_keyword` を含む章のMarkdown表第1列バッククォート語集合を抽出する。ファイル不在または抽出0件時は `[RULE-MISSING]` を含む `ValueError` を送出する（Fail-Closed）。既存 `read_rule_table()` 互換の `Optional[Set[str]]` 返却関数も共用定義する。

### 2.18.2 FN-DOC-022 scanQ09Violations

- 入力: `text`, `check_tokens=True`（[[02_internal_interface_specification#2.290 INT-DOC-022 scanQ09Violations\|INT-DOC-022]]）。
- 処理論理: 共通ルート接頭辞定数（Unix系 `Users`/`home`/`root` 領域および Windows系 全ドライブ文字の `\`・`/` 双方。否定後読みによりURLスキーム誤検知を回避）から検出用 `HOST_PATH_PATTERN` とパス全体消費マスク用 `HOST_PATH_MASK_RE`（非空白・引用符・括弧前まで全体消費し日本語パスも含めて置換）を分離導出する。あわせて `HANGUL_PATTERN`（`U+AC00`〜`U+D7AF` 含む）、`PRIVATE_KEY_PATTERN`、`TOKEN_MASK_RE` を単一定義し、行番号付きで違反を収集して返す。自己ソースコード内では文字列連結でリテラル自己検知を回避する。

### 2.18.3 FN-DOC-023 parsePbiFrontmatter

- 入力: `content`（[[02_internal_interface_specification#2.291 INT-DOC-023 parsePbiFrontmatter\|INT-DOC-023]]）。
- 処理論理: 文書先頭が `---` で開始し終端 `---` が存在する場合のみ YAML Frontmatter 本文を切り出し、トップレベルの `key: value` ペア（引用符・末尾コメント除去済み）を辞書化する。本文中の `status:` 文字列を誤解析しない。

### 2.18.4 FN-DOC-024 evaluatePbiAcCompletion

- 入力: `content`, `expected_statuses`（[[02_internal_interface_specification#2.292 INT-DOC-024 evaluatePbiAcCompletion\|INT-DOC-024]]）。
- 処理論理: `parse_pbi_frontmatter()` で抽出した厳密な `status` が `expected_statuses` に含まれ、正規化済みAC一覧に達成済み（`[x]` または `[X]`）が1件以上あり、かつ未達成（`[ ]`）が0件であることを判定する。

### 2.18.5 FN-DOC-025 validatePbiContent

- 入力: `content`, `dir_name=None`, `rules_root=None`（[[02_internal_interface_specification#2.293 INT-DOC-025 validatePbiContent\|INT-DOC-025]]）。
- 処理論理: Frontmatter必須9キーと値ドメイン（`pbi_id` 3〜4桁・`type`・`status`・`priority`・`related_issue_numbers`）、`dir_name` 指定時の配置ディレクトリ/`status` 整合、関連Issue引用ブロック整合、必須見出し、`extract_pbi_ac_entries()` による単一行・複数行ACの正規化と全ACに対する `Given→When→Then` 順序検査、`load_rule_table_strict()` による動的禁止曖昧語検査、および `scan_q09_violations()` を一元実行する。

### 2.18.6 FN-DOC-026 validationRulesSsotMain

- 入力: `argv=None`（[[02_internal_interface_specification#2.294 INT-DOC-026 validationRulesSsotMain\|INT-DOC-026]]）。
- 処理論理: `--check-added-lines` 指定時に標準入力の `git diff --cached -U0` 出力から `+` 開始（`+++` 除外）の追加行のみを取り出し、`scan_q09_violations(..., check_tokens=True)` を実行する。違反1件以上時は違反内容（機密本文非露出）を標準エラーへ出して終了コード `1`、0件時は `0` を返す。

### 2.18.7 連携ファイル差分（PBI-074）

- `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`: `FIXED_SUB`・`NO_SUB`・`LEDGER_KINDS`・`OWNER_TIERS`・`IGNORED_IDS`・`ID_PATTERN`・`HOST_PATH_PATTERN`・`read_rule_table()`・`judge_id()` を `validation_rules_ssot.py` 参照へ統一。
- `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`: `PAT_PBI`〜`PAT_TAG_TEST`・`ID_PATTERN` を `validation_rules_ssot.py` 参照へ統一（旧 `REQ-F-*`、旧互換 `valid_mods` 集合、`PBI-002`〜`049` 解説章経過措置分岐を完全撤廃）。`verify_pbi_backlog()` が `validate_pbi_content()` を呼び出し、`verify_custom_files()` が前方・後方追跡双方を統一ID規則で検証する。
- `.githooks/pre-commit`: 旧 Bash `FORBIDDEN_PATTERN` を廃止し、`python3`→`python`（両不在時は明示エラー終了コード `1` の Fail-Closed）で `scripts/validation_rules_ssot.py --check-added-lines` を呼び出す。
- `scripts/autonomous_dev_loop.py`: ハードコード `FORBIDDEN_WORDS` を撤廃し `HOST_PATH_PATTERN`/`HANGUL_PATTERN`/`REQUIRED_PBI_*` を SSOT 参照へ置換。`evaluate_stage_a_to_b_gate()` に省略可能引数 `rules_root: Optional[Path] = None` を追加して `validate_pbi_content()` を呼び出し、`validate_document_file()` も `scan_q09_violations()` を利用し省略可能 `rules_root` を転送する。サマリー集計内の `PBI` 抽出も `PAT_PBI`（3〜4桁）へ統一する。
- `scripts/autonomous_daemon.py`: L2405 ハングル置換・`validate_handoff_report_file()`（秘密鍵・トークン検査も統合）・`_scan_publish_safety()`（`_PUBLISH_DIFF_HOST_PATH_RE`/`_PUBLISH_PRIVATE_KEY_RE`/`_PUBLISH_HANGUL_RE`）を SSOT 参照へ統一。`verify_stage_b_completion()` と Stage B完了レジューム判定を `evaluate_pbi_ac_completion()` へ一本化する。
- `scripts/generate_reports.py`: `_REPORT_PRIVATE_KEY_RE`・`_REPORT_HANGUL_RE` および L333 `PBI` 抽出を SSOT 参照（`PAT_PBI`）へ統一する。
- `scripts/sandbox_monitor.py`: `HOST_PATH_MASK_RE`・`TOKEN_MASK_RE` を SSOT 参照へ統一する。
- `scripts/autonomous_gui_server.py` / `scripts/raw_telemetry_collector.py`: `PBI` 3桁固定抽出箇所を SSOT の `PAT_PBI`（3〜4桁）へ統一する。

### 2.18.8 FN-DOC-035 resolvePbiPath

- 入力: `repo_root`, `pbi_id`（[[02_internal_interface_specification#2.323 INT-DOC-035 resolvePbiPath\|INT-DOC-035]]）。
- 処理論理: `pbi_id` を `^PBI-\d{3,4}$` で検証（不一致時は `ValueError("[ERR-VAL-006]")`）し、`docs/backlog/{done,in_progress,todo}` の3ディレクトリすべてを走査して `^{pbi_id}(?:_.*)?\.md$` に完全一致するファイルを収集する。0 件時は `FileNotFoundError("[PBI-NOT-FOUND]")`、2 件以上時は `ValueError("[PBI-DUP]")` で Fail-Closed 拒否し、1 件時のみ解決済み `Path` を返却する。

### 2.18.9 FN-DOC-036 findHardcodedLivePbiPaths

- 入力: `repo_root`（[[02_internal_interface_specification#2.324 INT-DOC-036 findHardcodedLivePbiPaths\|INT-DOC-036]]）。
- 処理論理: `tests/*.py` を `ast.parse()` で静的走査し、`REPO_ROOT`（または `Path(__file__)` 基準ルート）と連結される、あるいは `for rel_path in (...)` の検査ループ経由で `REPO_ROOT / rel_path` へ渡される `docs/backlog/(todo|in_progress|done)/PBI-\d+` 文字列リテラルを検出して `[TEST-HARDCODED-PBI-PATH]` 違反一覧を返す。一時ディレクトリ（`tmp_root` 等）や実 I/O を伴わない文字列フィクスチャは除外する。

### 2.18.10 FN-DOC-037 evaluateStageTerminalState

- 入力: `commits`, `require_terminal=False`, `target_pbi_files=None`, `active_pbi_id=None`, `worktree_dirty_lines=None`（[[02_internal_interface_specification#2.325 INT-DOC-037 evaluateStageTerminalState\|INT-DOC-037]]）。
- 処理論理: `Merge ` / `Revert ` をタグ判定から除外しつつ、`[STAGE-EMPTY]`（`require_terminal=True` かつ 0 件）、`[STAGE-WORKTREE-DIRTY]`（`worktree_dirty_lines` 非空）、`[STAGE-NOT-TERMINATED]`（`require_terminal=True` または `[B6-RTM]`/`done/` 出現後に先端件名が `[B6-RTM]` でない）、`[STAGE-REVERSAL-UNREVIEWED]` および `[STAGE-REVIEW-SHA-MISSING]`（`require_terminal=True` 時に最終 `[B6-RTM]` コミットに有効 40 桁 hex の `Stage-B-Review-SHA` トレーラーがあり `latest_pre_b6_idx <= idx(review_sha) < final_b6_idx` を満たさない）、`[STAGE-DONE-PBI-INVALID]`（`require_terminal=True` かつ `active_pbi_id` 指定時に `target_pbi_files` 内で `docs/backlog/done/` に一意存在し `status: "done"` かつ全 AC `[x]` でない）を単一集合で判定する。

### 2.18.11 FN-DOC-038 verifyBranchTerminalState

- 入力: `repo_root`, `base_ref=None`, `target_ref="HEAD"`, `require_terminal=False`, `require_clean=False`, `pbi_id=None`, `excluded_report_dirs=None`, `git_runner=None`（[[02_internal_interface_specification#2.326 INT-DOC-038 verifyBranchTerminalState\|INT-DOC-038]]）。
- 処理論理: 先頭ハイフン付き参照名・不正 `pbi_id` を `[ERR-VAL-006]` で拒否し、`base_ref`（省略時 `main`→`origin/main`）と `target_ref` を解決する（解決不能時は `require_terminal=True` または明示 `base_ref` 時に `[ERR-ENV-005]` 送出、既定モードで `HEAD` が `main` かつ差分 0 件時は `skipped=True` で `PASS`）。`git log --reverse` でコミット列と `Stage-B-Review-SHA` トレーラー・変更パスを取得し、`require_terminal=True` かつ `pbi_id` 指定時は作業ツリーではなく `git ls-tree` / `git show <target_ref>:<path>` で対象 PBI 群を抽出して `evaluate_stage_terminal_state()` へ委譲する。

## 2.19 外部クローズ済み進行中Issue自動解放および生存・隔離保護判定SSOT差分（PBI-076）

### 2.19.1 FN-AUT-212 isSessionQuarantinedOrInactive

- 入力: `session`（[[02_internal_interface_specification#2.295 INT-AUT-212 isSessionQuarantinedOrInactive\|INT-AUT-212]]）。
- 処理論理: 非辞書は `False` を返す。`quarantined` フラグまたは `runtime_state`（未設定時 `"RUNNING"`）の大文字正規化値が `"QUARANTINED"` または `"RUNNING"` 以外の場合に `True` を返す。

### 2.19.2 FN-AUT-213 resolveSessionLivenessPid

- 入力: `session`（[[02_internal_interface_specification#2.296 INT-AUT-213 resolveSessionLivenessPid\|INT-AUT-213]]）。
- 処理論理: 生存確認専用のPID解決規則として、`pid_kind == "daemon_in_process"` 時は `pid` を参照し、それ以外は `worker_pid` がキー存在かつ非 `None` なら `worker_pid`、無ければ `pid` を参照する。`None`/`bool`/変換不可/`<=0` は `None` を返す（隔離停止時の親PID保護とは責務分離）。

### 2.19.3 FN-AUT-214 isRunningSessionAlive

- 入力: `session`, `pid_alive_fn=None`（[[02_internal_interface_specification#2.297 INT-AUT-214 isRunningSessionAlive\|INT-AUT-214]]）。
- 処理論理: `is_session_quarantined_or_inactive(session)` が `False`（非隔離かつ `RUNNING`）で、かつ `resolve_session_liveness_pid(session)` が正整数PIDを返し、`pid_alive_fn`（既定 `is_pid_alive`）が `True` を返した場合のみ `True` を返す。

### 2.19.4 FN-AUT-215 reconcileClosedInProgressIssues

- 入力: `state`, `open_issue_numbers`, `state_json_path=None`, `open_issues_authoritative=False`, `now_jst=None`, `pid_alive_fn=None`, `verbose=True`, `cycle_number=None`, `max_audit_events=200`, `default_repo_id=DEFAULT_REPO_ID`（[[02_internal_interface_specification#2.298 INT-AUT-215 reconcileClosedInProgressIssues\|INT-AUT-215]]）。
- 処理論理: `open_issues_authoritative=False` 時は無変更・無ログ・無書込で即時返却する。`True` 時は `in_progress_issues` のうち `completed_issues | escalated_issues`（`done_or_held`）外かつ `open_issue_numbers` 外の Issue を検査し、`active_sessions` 全件（異 `repo_id` 横断、`HC-76-02` 案B）に `is_running_session_alive()` が `True` となるセッションが存在しない Issue を解放対象とする。解放対象について `in_progress_issues` と対象 `default_repo_id`（または未設定）の非隔離 `RUNNING` セッションを除去（隔離済みおよび非 `RUNNING` は保持）し、`sandbox_events`（上限 `max_audit_events` 件）へ `action: "EXTERNALLY_CLOSED_ISSUE_RELEASED"` を追記・マスク済み `[Step 3.6/9: 外部クローズ突合]` ログ出力・`sanitize_payload` 後の原子的保存を実施する。解放0件時は無変更の冪等動作とする。

### 2.19.5 連携モジュール差分（PBI-076）

- `scripts/autonomous_daemon.py` (`fetch_open_issues_from_github`): `raise_on_error: bool = True`, `max_pages: int = 20` を追加。`target_repo.strip()` 後の `owner/repo` 正規表現・`".."` 非含有検証、および `max_pages` 正整数（非 `bool`）検証違反は `[ERR-VAL-006]`、非配列応答・`max_pages` 到達切り詰めは `[ERR-SYS-999]`、通信/HTTP/JSON例外はそのまま送出する（`raise_on_error=False` 時のみ空配列返却）。`per_page=100` ページネーションおよび `item["number"]` 非 `bool` 正整数検証を行う。
- `scripts/autonomous_daemon.py` (`execute_master_daemon_cycle` / `run_master_orchestrator_daemon`): `execute_master_daemon_cycle` へ `open_issues_authoritative: bool = False` を追加し、Step 3.5/9（`recover_stale_active_sessions`）直後かつ Step 4/9 前に `reconcile_closed_in_progress_issues()` を呼び出す。`run_master_orchestrator_daemon` は `issues is None` かつ `github_fetcher is None` かつ `fetch_github_issues=True` で `fetch_open_issues_from_github(..., raise_on_error=True)` が例外なく完了した回（HTTP 200 正常 `[]` 含む、`HC-76-01` 案A）のみ `open_issues_authoritative=True` を渡し、例外時は警告ログ出力の上で `cycle_issues=[]`, `open_issues_authoritative=False` として継続する。
- `scripts/autonomous_gui_server.py` (`build_dashboard_snapshot`): `sandbox_monitor.is_pid_alive` と `autonomous_daemon` の共通SSOTヘルパー（`is_session_quarantined_or_inactive`, `is_running_session_alive`）を参照する。Open Issue 取得を独立 `try/except` 境界＋`open_issues_online` フラグ化し、API呼出は `raise_on_error=True` とする。`github_issues_fetcher` 注入時は `fetch_github=True` かつ戻り値が `list` の場合のみ `open_issues_online=True` とする。`open_issues_online=True` 時は `repo_state["active_sessions"]` 全件走査により `effective_in_progress_set` と `effective_active_by_issue` から外部クローズ済み非生存 Issue（`escalated_set`/`completed_set`/隔離済み除く）を除外し、`repo_open_count` は `if open_issues_online:` 分岐へ改め、`in_progress_count`/`active_workers_total` を `len(effective_in_progress_set)` で算出する。GUI は `daemon_state.json` への解放書込を行わない（`HC-76-03` 案A）。

## 2.20 マルチリポジトリ状態ファイル分離SSOT強制および横断保護撤廃差分（PBI-078）

### 2.20.1 FN-AUT-216 validateRepositoriesStateIsolation

- 入力: `repos_raw`, `repo_root=None`（[[02_internal_interface_specification#2.299 INT-AUT-216 validateRepositoriesStateIsolation\|INT-AUT-216]]）。
- 処理論理: `repos_raw` が非空リストかつ全要素が辞書であることを検証する（`enabled: false` 含む）。各要素について (1) `repo_id` が非空文字列・`REPO_ID_RE` 適合かつ `.strip().casefold()` が重複しないこと、(2) `state_file_path` キーが存在し文字列型・非空・非空白のみであり、`allow_default=False` の境界検証（`制御文字(NUL)`・POSIX/Windows 絶対パス・`..` ルート外脱出拒否）を通過すること、(3) `repo_root is None` 時は `posixpath.normpath(raw.replace("\\", "/")).casefold()` で、`..` / `../` 先頭脱出拒否の上で重複比較し、`repo_root` 指定時は `resolve_safe_repo_rel_path(..., allow_default=False)` 解決結果の `.casefold()` も併用してシンボリックリンク別名を含む共有衝突を `[ERR-VAL-006]` で拒否する。

### 2.20.2 既存関数差分（PBI-078）

- `scripts/autonomous_config_ssot.py`:
  - `resolve_safe_repo_rel_path`: `allow_default: bool = True` を追加し、`allow_default=False` 時は `None`/空文字/空白のみを `[ERR-VAL-006]` 拒否する。NUL 制御文字エラー文言に `"制御文字(NUL)"` を含める（HTTP 403 写像統一）。
  - `validate_autonomous_config_schema`: 任意引数 `repo_root: Optional[Path] = None` を追加し、`require_repositories` または `"repositories" in cfg` 時に `validate_repositories_state_isolation(repos_raw, repo_root=repo_root)` を呼び出す。
  - `load_validated_autonomous_config`: ファイル読込経路および `default_factory()` 検証経路の双方から `repo_root=repo_root` を引き渡す。
  - `resolve_active_repository_config`: `repo_id` 比較を `.strip().casefold()` へ統一する。
  - `resolve_active_state_file_path`: `resolve_safe_repo_rel_path(..., allow_default=False)` を呼び出し、欠落・空・空白の黙認既定値補完を廃止する。
  - `resolve_unique_state_file_paths`: `enabled_only` フィルタ前に `validate_repositories_state_isolation(repos_raw, repo_root=repo_root)` を実行し、黙認重複排除・非辞書無視・有効0件時先頭要素フォールバックを廃止する（全件 `enabled: false` 時は `[]` を返却）。
- `scripts/autonomous_daemon.py`:
  - 未使用 import `validate_autonomous_config_schema` を削除する。
  - `reconcile_closed_in_progress_issues`: `HC-76-02` 横断保護を撤廃し、自 `target_repo_id`（`.casefold()` 一致または未設定）の生存 `RUNNING` セッションのみを保護集合へ登録する。異 `repo_id` セッションは保護集合に含めず監査証跡保護のため記録自体は保持する（`HC-78-03` 案A）。
- `scripts/autonomous_gui_server.py`:
  - `_update_repositories_config`: `body_obj["repositories"]` に対する黙認補完・`str()` 強制変換を廃止し、正規化前の生入力に対して `validate_autonomous_config_schema({"repositories": body_obj["repositories"]}, require_repositories=True, repo_root=repo_root)` を実行する。L3769 の廃止キーハードコードタプルを `DEPRECATED_DAEMON_KEYS` へ置換する。
  - `build_dashboard_snapshot`: `alive_running_issues_all_repos` による異 `repo_id` 横断保護分岐を撤廃し、`repo_id` 比較を `.casefold()` 統一の上で自 `repo_id`（または未設定）の `alive_sessions_by_issue`・`quarantined_sessions_by_issue` のみで保護判定する。
  - 周辺呼出元（`load_gui_config` L293 等）で `state_file_path` の黙認補完が残らないよう整理し、`raw_telemetry_collector.py` L1190 からも `repo_root` を渡す。

## 2.21 二次設定読込SSOT統一・ルート自身パス拒否・403判定共通化・廃止キー撤廃差分（PBI-079）

### 2.21.1 FN-AUT-217 resolveErrVal006HttpStatus

- 入力: `msg`（[[02_internal_interface_specification#2.300 INT-AUT-217 resolveErrVal006HttpStatus\|INT-AUT-217]]）。
- 処理論理: 単一正本タプル `_ERR_VAL_006_FORBIDDEN_KEYWORDS = ("許可ディレクトリ外", "絶対パス", "リポジトリルート外", "制御文字(NUL)")` のいずれかを `msg` が含む場合に `403`、それ以外は `400` を返す。`handle_gui_http_request`（REST）と `_dispatch`（SSE）の双方から本関数を呼び出す。

### 2.21.2 既存関数差分（PBI-079）

- `scripts/autonomous_config_ssot.py`:
  - `validate_repositories_state_isolation`: `norm_rel == "."`（`"."`, `"./"`, `"./."`, `".\\"`, `"docs/.."`, `"docs\\.."`）を HTTP `403` キーワードを含まない `ValueError("[ERR-VAL-006] repositories[{idx}].state_file_path にリポジトリルート自身は指定できません。")` で拒否する。
  - `resolve_active_state_file_path`: 解決結果 `resolved == Path(repo_root).resolve()` の場合も同様に HTTP `403` キーワードを含まない `ValueError("[ERR-VAL-006] 対象リポジトリの state_file_path にリポジトリルート自身は指定できません。")` で拒否する（`local_rel_path: "."` を許容する `resolve_safe_repo_rel_path` 本体は変更しない）。
- `scripts/generate_reports.py`:
  - `generate_daily_and_weekly_reports`: `json.loads` 直読込を `load_validated_autonomous_config(repo_root=resolved_root, default_factory=...)` 経由へ置換し、設定不在時のみ `daily_report`・`weekly_report`・`repositories[0].state_file_path`（`DEFAULT_STATE_FILE_REL`）を含む既定辞書を生成・検証する。
  - `_load_report_state`: `repo_entry.get("state_file_path", ...)` および `resolve_configured_repo_path` 直接呼出を `resolve_active_state_file_path(repo_root=resolved_root, cfg=config)` へ置換し、欠落・空・空白・ルート自身・境界違反を `[ERR-VAL-006]` で拒否する。
- `scripts/raw_telemetry_collector.py`:
  - `collect_ai_and_git_raw_telemetry`: `state_json_path is None` かつ `config_obj` に有効な `repositories` 配列が存在する場合は `resolve_active_state_file_path(repo_root=repo_root, cfg=config_obj)` で厳格解決する。設定不在時または `parse_error` 記録時のみ `DEFAULT_STATE_FILE_REL` の読み取り専用フォールバックを維持する。
- `scripts/autonomous_daemon.py`:
  - `normalize_daemon_state`: `base["repositories_state"]` 初期化を廃止し、`base.pop("repositories_state", None)` で既存状態JSON読込時の旧廃止キーを自動除去する（`HC-79-01` 案B）。

## 2.22 孤立セッション一括クリーンアップ・進行中Issueロック解除・スタール可視化差分（PBI-081）

### 2.22.1 FN-AUT-218 resolveExplicitTargetRepo

- 入力: `repo_root`, `cfg`, `repo_id`, `state_json_path`（[[02_internal_interface_specification#2.301 INT-AUT-218 resolveExplicitTargetRepo\|INT-AUT-218]]）。
- 処理論理: `repo_id` が `None` または空文字の場合は `resolve_active_repository_config(cfg)` で先頭有効リポジトリを解決する。明示文字列指定時は `REPO_ID_RE` 適合・`".."` 非含有を検査し、`cfg["repositories"]` から `.strip().casefold()` 完全一致エントリを検索し、不一致または型不正は `ValueError("[ERR-VAL-006] ...")` を送出する（暗黙フォールバック禁止）。`state_json_path` 未指定時は `resolve_active_state_file_path(repo_root=repo_root, cfg={"repositories": [entry]}, repo_id=entry["repo_id"])` で安全解決して `(entry, path)` を返す。

### 2.22.2 FN-AUT-219 annotateSessionsAndBuildInProgressLocks

- 入力: `inspected_sessions`, `repo_state`, `target_repo_id`, `pid_alive_fn`（[[02_internal_interface_specification#2.302 INT-AUT-219 annotateSessionsAndBuildInProgressLocks\|INT-AUT-219]]）。
- 処理論理: `autonomous_daemon.resolve_session_liveness_pid`・`is_session_quarantined_or_inactive` および `sandbox_monitor.is_pid_alive` を再利用し、`repo_state["active_sessions"]` から自 `target_repo_id`（`casefold()` 一致または未設定）のセッションを索引化する。各 `inspected_sessions` へ `pid`, `is_pid_alive`, `is_stale`, `cleanable_by_default`, `stale_reason`（`""` / `"pid_not_alive"` / `"invalid_pid"`）を付与する。`in_progress_issues` の昇順各Issueについて、5段階優先順位（①`in_completed`/`in_escalated`→非stale ②`alive_session_count>0`→非stale ③`session_count==0`→`"no_active_session"` ④非隔離 `RUNNING` 死亡/無効→`"invalid_pid"` 優先で `"pid_not_alive"` ⑤隔離済み/非 `RUNNING` のみ→`"quarantined_only"`, `cleanable_by_default=False`）で `in_progress_locks[]` を構築する。集計は `stale_session_count`（`cleanable_by_default==True` の実セッション件数）、`quarantined_stale_count`（隔離/非 `RUNNING` かつ `is_stale==True` の実セッション件数）、`orphan_lock_count`（`stale_reason == "no_active_session"` の件数、`SHOULD-R1` 単一定義）、`in_progress_count` を返す。

### 2.22.3 FN-AUT-220 cleanupStaleSessionsFromGui

- 入力: `repo_root`, `cfg`, `body_obj`, `state_json_path`, `now_jst`, `pid_alive_fn`（[[02_internal_interface_specification#2.303 INT-AUT-220 cleanupStaleSessionsFromGui\|INT-AUT-220]]）。
- 処理論理: `body_obj` が `dict` であること、`confirmed is True` であること（`HC-81-03` 案A）、`include_quarantined` / `include_orphan_locks` が `bool` であることを検証し、`FN-AUT-218` で対象リポジトリ・状態パスを解決する。`_STATE_ACTION_LOCK.acquire(blocking=False)` 失敗時は `RuntimeError("[ERR-VAL-007] ...")` を送出する。自 `repo_id`（または未設定）のセッションのみ判定し、生存中セッションは絶対保持、非隔離 `RUNNING` の死亡/無効PIDは回収、隔離/非 `RUNNING` の死亡/無効PIDは `include_quarantined` 時のみ回収する。異 `repo_id` セッションと `emitted_reports`/`completed_issues`/`escalated_issues`/`human_check_items`/`local_stack` は無変更保持する。`include_orphan_locks=True` 時は、`completed_issues | escalated_issues` 外・生存セッション不在・（`include_quarantined=False` 時は）残存隔離セッション不在の `in_progress_issues` を解放する。回収・解放合計 0 件時は書込・監査・SSEを行わず `status: "NO_OP"` を返す。1件以上時は `sandbox_events` へ `STALE_SESSION_CLEANED_BY_GUI`（`max_audit_events` 上限切り詰め、`mask_sensitive_text` 済み）を追記し、`_atomic_write_json(path, sanitize_payload(state))` で保存して `notify_sse_subscribers()` を呼び出す。

### 2.22.4 FN-AUT-221 releaseInProgressLockFromGui

- 入力: `repo_root`, `cfg`, `issue_number_raw`, `body_obj`, `state_json_path`, `now_jst`, `pid_alive_fn`（[[02_internal_interface_specification#2.304 INT-AUT-221 releaseInProgressLockFromGui\|INT-AUT-221]]）。
- 処理論理: `issue_number_raw` が `^[1-9][0-9]*$` 一致であること、`body_obj` が `dict`、`include_quarantined` が `bool`、`reason` が `str` かつ 500 文字以内であることを検証する（違反は `ValueError("[ERR-VAL-006] ...")`）。`_STATE_ACTION_LOCK.acquire(blocking=False)` 失敗時は `RuntimeError("[ERR-VAL-007] ...")` を送出する。自 `repo_id`（または未設定）の当該Issueセッションと `in_progress_issues` の存在を確認し、双方不在時は `FileNotFoundError("[ERR-NOT-002] ...")` を送出する。生存中セッション（`is_running_session_alive`）が1件以上存在する場合は、`force` 等の迂回なく常に `RuntimeError("[ERR-VAL-007] ...")`（生存PIDリスト付き）で拒否する（`HC-81-02` 案B）。非隔離 `RUNNING` セッション（および `include_quarantined=True` 時は隔離/非 `RUNNING` セッション）を除去し `in_progress_issues` から対象番号を除外する。変更 0 件（`in_progress_issues` 不在かつ隔離済み保持のみ）の場合は `status: "NO_OP"`（書込・監査・SSEなし）を返す。変更あり時は `sandbox_events` へ `IN_PROGRESS_LOCK_RELEASED_BY_GUI`（理由文マスク済み・`max_audit_events` 上限切り詰め）を追記し、原子的保存および `notify_sse_subscribers()` を実行する。

### 2.22.5 フロントエンドUI・既存API差分（PBI-081）

- `scripts/autonomous_gui_server.py`: `resolve_session_liveness_pid` を import へ追加し、`GET /api/v1/environments` の `cfg["repositories"][0]` 固定参照を `FN-AUT-218` へ統一する。`GET /api/v1/overview` の `sandbox_summary` へ `stale_session_count`/`quarantined_stale_count`/`orphan_lock_count` を、`issue_cards[]` へ `is_stale`/`stale_reason` を追加する。
- `gui/index.html`, `gui/app.js`, `gui/styles.css`: `SCR-010` へ一括クリーンアップボタン（`stale_session_count + orphan_lock_count` バッジ、`stale_session_count + orphan_lock_count + quarantined_stale_count == 0` 時のみ無効）、セッション行・ロック一覧（`SCR-010-C07`）の「スタール（プロセス不在）」/「隔離残骸（プロセス不在）」/「セッション不在」バッジ、生存PID行の解除ボタン無効化、および Liquid Glass インライン確認ダイアログ（`SCR-010-C08`, `window.confirm` 不使用）を追加し、選択中 `repo_id` を全 API 呼出へ連携する。`SCR-008-C04` と `SCR-008-C06` にスタール注意表示を反映する。

## 2.23 単体テスト生ログ分離・汚染防止ガード・安全リセット・認証判定統一差分（PBI-083）

### 2.23.1 FN-AUT-226 isRawTelemetryWriteDisabled

- 入力: `env_vars`（省略時は `os.environ`）（[[02_internal_interface_specification#2.309 INT-AUT-226 isRawTelemetryWriteDisabled\|INT-AUT-226]]）。
- 処理論理: `AUTONOMOUS_DISABLE_RAW_TELEMETRY` の値を文字列化・前後空白除去・小文字化し、定数集合 `_RAW_DISABLE_TRUTHY_VALUES = {"1", "true", "yes", "on"}` に含まれる場合のみ `True` を返す。未設定・空文字・`"0"`・`"false"` 等のそれ以外は `False` を返す。

### 2.23.2 FN-AUT-227 _shouldSuppressRawTelemetryWrite

- 入力: `target_path`（境界検証済み `Path`）（[[02_internal_interface_specification#2.310 INT-AUT-227 _shouldSuppressRawTelemetryWrite\|INT-AUT-227]]）。
- 処理論理: ① `is_raw_telemetry_write_disabled()` が `True` なら `"disabled_by_env"` を返す。② `"unittest" in sys.modules` かつ `target_path.resolve()` がハーネス自身のリポジトリルート定数 `_HARNESS_REPO_ROOT = Path(__file__).resolve().parents[1]` 配下の既定生ログ2パス（`docs/reports/raw_command_audit.jsonl`, `docs/reports/raw_console_output.log`）のいずれかと一致するなら `"blocked_unittest_real_repo_write"` を返す。③ いずれも非該当なら `None` を返す。`append_raw_command_audit` および `append_raw_console_line` は常に `resolve_configured_repo_path()` による境界検証を先行させた後に本関数を評価し、抑止時はそれぞれ `{"suppressed": True, "seq": None, "timestamp_jst": ..., "category": ..., "status": ..., "reason": reason}` および `""` を返す。

### 2.23.3 FN-AUT-228 resetRawTelemetryLogs

- 入力: `repo_root`, `target="all"`, `now_jst=None`（[[02_internal_interface_specification#2.311 INT-AUT-228 resetRawTelemetryLogs\|INT-AUT-228]]）。
- 処理論理: `target` を前後空白除去・小文字化し、`("all", "commands", "console")` 外は `ValueError("[ERR-VAL-006] ...")` を送出する。対象相対パス集合（`commands`→監査JSONL、`console`→コンソールLOG、`all`→両方）の各要素を `resolve_configured_repo_path()` で境界検証する。`_RAW_FILE_LOCK` 下で存在時は `unlink(missing_ok=True)` して `deleted_files`、不在時は `missing_files` へPOSIX相対パスで記録し、`{"target", "deleted_files", "missing_files", "reset_at_jst"}` を返す。`OSError` は再送出する。

### 2.23.4 FN-AUT-229 resetRawTelemetryFromGui

- 入力: `repo_root`, `body_obj`, `now_jst=None`（[[02_internal_interface_specification#2.312 INT-AUT-229 resetRawTelemetryFromGui\|INT-AUT-229]]）。
- 処理論理: `body_obj` が `dict` であること、`body_obj.get("confirmed") is True`（厳格ブール検査、文字列 `"false"` 等を拒否）、および `target` が文字列（未指定時は `"all"`）であることを検証する（違反は `ValueError("[ERR-VAL-006] ...")`）。検証通過後に `reset_raw_telemetry_logs()` を呼び出し、`{"status": "RESET", **result}` を返す。

### 2.23.5 FN-AUT-230 openRawResetConfirmDialog

- 入力: `initial_target="all"`（[[02_internal_interface_specification#2.313 INT-AUT-230 openRawResetConfirmDialog\|INT-AUT-230]]）。
- 処理論理: `#raw-reset-confirm-bar` の `hidden` を解除し、`#raw-reset-target` を `all` / `commands` / `console` のいずれかで初期化する（`window.confirm` 不使用）。

### 2.23.6 FN-AUT-231 submitRawTelemetryReset

- 入力: なし（`#raw-reset-target` 値を参照）（[[02_internal_interface_specification#2.314 INT-AUT-231 submitRawTelemetryReset\|INT-AUT-231]]）。
- 処理論理: 確認バーを無効化しつつ `POST /api/v1/raw-telemetry/reset`（`{confirmed: true, target}`）を呼び出し、成功時は確認バーを閉じて `#raw-fetch-feedback` へ件数・対象を通知した上で `loadAndRenderRawTelemetry()` を再実行する。失敗時は `try/catch` で捕捉しエラー内容を `#raw-fetch-feedback` へ表示する。

### 2.23.7 既存プログラム差分（PBI-083）

- `scripts/autonomous_dev_loop.py`（`PRG-AUT-001`）: `reset-raw-telemetry` サブコマンド（`--repo-root`, `--target all|commands|console`）を追加し、`ValueError` 時は標準エラー出力へメッセージを出して終了コード `2`、`OSError` / 想定外 `Exception` 時は `[ERR-SYS-999]` JSON を標準エラー出力へ出して終了コード `1` を返す。
- `scripts/autonomous_gui_server.py`（`PRG-AUT-004`）: ① `NITS-2` 是正として API Bearer 認証判定を `raw_path.startswith("/api/")` から URLデコード・正規化後の `req_path.startswith("/api/")` へ統一する。② `POST /api/v1/raw-telemetry/reset` ルートを追加し、不正JSON時は HTTP `400 ERR-VAL-006` を返す。
- `gui/index.html` / `gui/app.js`（`PRG-AUT-006`）: `SCR-013-C01` へ「生ログ初期化」ボタンおよびインライン確認バー（`#raw-reset-confirm-bar`・対象セレクト・キャンセル・実行）を追加する。
- 既存テスト3ファイル隔離: `tests/test_autonomous_dev_system.py`（L2699/2712/2725）・`tests/test_autonomous_ops_gui.py`（L1838/1860/1877、`tmp_root` 向け `tmp_sig`/`tmp_digest` 必須算出）・`tests/test_gui_desktop_launcher_and_daemon_control.py`（L317/330/364）を `tempfile.TemporaryDirectory()` へ分離する。

## 2.24 PRG-AUT-011 Linux単一ランタイムSSOTモジュール（scripts/harness_runtime_ssot.py）

| 項目 | 内容 |
| :--- | :--- |
| 所属モジュール | `MOD-AUT-001` |
| 実装ファイル | `scripts/harness_runtime_ssot.py` |
| 依存方針 | Python 3 標準ライブラリのみ（循環インポート構造的排除） |
| 関連PBI | `PBI-094`（統合: `#54`, `#91`, `#92`） |

### 2.24.1 FN-AUT-232 resolveHarnessStateDir

- 処理論理: 環境変数 `MARP_HARNESS_STATE_DIR` が非空の場合のみルート外永続ディレクトリを許可する。NUL文字・`..`・非絶対パス・非ディレクトリを `[ERR-VAL-006]` で拒否し、シンボリックリンク解決後の実パスを返す。未設定時は `repo_root/docs/reports` を返す。

### 2.24.2 FN-AUT-233 harnessFileLock

- 処理論理: `<state_dir>/harness_state.lock` に対し Linux `fcntl.flock(LOCK_EX | LOCK_NB)` でポーリング取得するコンテキストマネージャを提供する。既定タイムアウト `30` 秒超過時は `[ERR-VAL-007]` を送出して Fail-Closed 停止し、解放時は `LOCK_UN` および close を必ず実行する。

### 2.24.3 FN-AUT-234 buildMinimalWorkerEnv

- 処理論理: 許可ホワイトリスト（`PATH`, `HOME`, `LANG`, `LC_ALL`, `TZ`, `TERM`, `TMPDIR`, `USER`, `LOGNAME`, `DOCKER_HOST`, `XDG_RUNTIME_DIR` およびプロバイダ明示指定の追加キー集合）に含まれる環境変数のみを抽出し、`GITHUB_DAEMON_TOKEN`・`GITHUB_PUBLISH_TOKEN`・`AUTONOMOUS_GUI_TOKEN` 等の秘密環境変数を構造的に除外する。

### 2.24.4 FN-AUT-235 resolveRoleGithubToken

- 処理論理: `role` が `"daemon"` のときは `GITHUB_DAEMON_TOKEN`、`"publish"` のときは `GITHUB_PUBLISH_TOKEN` のみを厳格参照する。未設定時（旧 `GITHUB_PERSONAL_ACCESS_TOKEN` / `GITHUB_PAT_MARP_SLIDE_MCP` / `GITHUB_TOKEN` 単体指定含む）は `[ERR-ENV-005]` を送出して Fail-Closed 拒否する。

### 2.24.5 FN-AUT-236 writeDaemonHeartbeat

- 処理論理: `<state_dir>/daemon.heartbeat.json` へ `pid`・`updated_at_epoch`・`state`・`active_issue` を一時ファイル＋`os.replace` で原子的書込する（`preflight_check.sh` は `120` 秒超過を異常検知）。

### 2.24.6 FN-AUT-237 terminateProcessGroup

- 処理論理: `start_new_session=True` 起動の子プロセスグループに対し `os.killpg(pgid, SIGTERM)` を送信し、猶予（既定 `15` 秒）経過後に生存残存していれば `os.killpg(pgid, SIGKILL)` を送信する。

### 2.24.7 FN-AUT-238 appendRotatingLogLine

- 処理論理: 排他ロック（`harnessFileLock`）保護下で対象ログへ 1 行追記し、サイズ上限または行数上限（監査: `16 MiB` / `500` 件、コンソール: `8 MiB` / `1,000` 行）超過時に最大 `3` 世代のローテーション（`.1`〜`.3`）を実行する。

### 2.24.8 FN-AUT-239 requestSystemdDaemonStart

- 処理論理: GUI からの停止中デーモン起動要求に対し、直接 `Popen` spawn を行わず、`shell=False` 固定引数 `["systemctl", "start", "marp-daemon"]`（非 root 時は `["sudo", "-n", "systemctl", "start", "marp-daemon"]`）のみを呼び出す。

### 2.24.9 既存プログラム差分（PBI-094）

- `scripts/autonomous_daemon.py`（`PRG-AUT-003`）: `_resolve_github_token()` を `resolve_role_github_token()` へ切替、サブプロセス起動へ `build_minimal_worker_env()`・`start_new_session=True`・`terminate_process_group()` を適用、`execute_master_daemon_cycle()` を `try ... finally` 保護（`#54`）、ポーリング／処理中に `write_daemon_heartbeat()` 実行、再起動シグナル受信時は終了コード `42` でクリーン終了。
- `scripts/autonomous_gui_server.py`（`PRG-AUT-004`）: `AUTONOMOUS_GUI_TOKEN` 必須化（fail-closed）、`?token=` クエリ認証廃止、SSE L5907 を含む全経路でデコード後 `req_path` 統一（`#91`）、`Host` 暗黙信頼廃止、`SIGTERM` ハンドラ（終了コード `0`）、`POST /api/v1/server/restart`（HTTP `200` 応答後に終了コード `42`）、`POST /api/v1/daemon/start` の `request_systemd_daemon_start()` 固定呼出、`POST /api/v1/stack/publish-bottom` の `GITHUB_PUBLISH_TOKEN` 不在時 HTTP `403 ERR-ENV-005` 拒否。
- `gui/app.js`（`PRG-AUT-006`）: `EventSource`（`?token=`）を廃止し、`fetch` ストリーミング＋`Authorization: Bearer` ヘッダ受信方式へ置換。
- `ops/oci/*.sh` / `ops/systemd/*` / `scripts/launch_gui_desktop.ps1` / `docker-compose.yml` / `.github/workflows/ci-multiarch.yml`（item 7）を案A-Unified仕様で整備・更新。

## 2.25 PBI-095 プログラム差分（mistral-vibe・SSOT導出・prompt-file安全化）

### 2.25.1 FN-AUT-240 buildCliBinaryProviderMap

- 処理論理: 入力の `providers` 辞書を走査し、各プロバイダの `binary_candidates` 配列に含まれる非空文字列キーをプロバイダ名へ写像する辞書を構築する。万一複数プロバイダが同一バイナリ名を列挙した場合は先勝ち（`setdefault`）で既定定義順を優先する。併せて先頭トークン抽出ヘルパーでは、単純な `str.split()[0]` を廃止し、二重引用符・単一引用符で囲まれたスペース含みパスを崩さずに先頭実行トークンを取り出す。

### 2.25.2 FN-AUT-241 writeTempPromptFile

- 処理論理: `--prompt-file "{prompt_file}"` 形式を用いるワーカー（`mistral-vibe`）の実行時に、`tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", prefix="marp_vibe_prompt_", suffix=".txt", delete=False)` で一時ファイルを作成し、未エスケープのプロンプト本文（`issue_title` 含む）をそのまま書き出す。呼出元 `execute_stateless_worker_stage()` は `try ... finally` で実行終了・例外・`SIGTERM` 時に一時ファイルを削除（削除失敗時は警告ログ出力）し、監査台帳 `append_raw_command_audit()` および生コンソールログへ渡す `command_raw` 上の一時ファイルパスは `<prompt_file>` プレースホルダへ置換（`mask_sensitive_text()` 併用）して Q-09 ホスト絶対パス非混入を保証する。

### 2.25.3 既存プログラム差分（PBI-095）

- `scripts/autonomous_config.json` / `scripts/autonomous_daemon.py`（`PRG-AUT-003`）: `daemon.agent_providers` および `get_default_agent_providers()` に `mistral-vibe`（`MISTRAL_VIBE_CLI_PATH`, `["vibe", "vibe.exe", "vibe.cmd"]`, `mistral-5-flash`［既定］/`mistral-5-nano`/`""`, `thinking_levels: ["default", "low", "high", "max"]`, 全11キー `--trust --auto-approve --prompt-file "{prompt_file}"`）を完全一致で追加。`_get_os_standard_cli_paths("mistral-vibe")` に `~/.local/bin/vibe` と Windows `%USERPROFILE%\.local\bin\vibe.{exe,cmd}` を追加。`execute_stateless_worker_stage()` のハードコード `token_map`/バイナリ集合を `buildCliBinaryProviderMap()`＋クォート対応先頭トークン抽出へ置換。`--prompt-file` 利用時は `writeTempPromptFile()`＋`try ... finally` 削除＋`<prompt_file>` 監査マスクを適用。旧「8プロバイダ」コメントを9プロバイダへ同期。
- `scripts/autonomous_dev_loop.py`（`PRG-AUT-001`）: `--agent-provider` ヘルプ文字列の旧5件固定列挙を、`autonomous_daemon.get_default_agent_providers().keys()` からの遅延動的導出（循環インポート非発生）へ置換。
- `scripts/daemon_process_manager.py`（`PRG-AUT-005`）: `build_daemon_preflight_report()` の `cli_available == True` 案内文（`cli_guidance`）へ、バイナリ検出だけでは認証状態・プラン可否を保証できないため対話起動 `/model` で確認する旨を追記（既存 `install_guide` / `cli_guidance` のみ活用しスキーマ不変）。旧「8プロバイダ」コメントを同期。
- `gui/app.js`（`PRG-AUT-006`）: `buildProviderOptionsHtml()` のカタログ未取得時8プロバイダ固定フォールバック配列を廃止し、`appState.providerCatalog` のみを正本として参照（未取得時は選択中キーまたは空状態のみ表示）。`SCR-012-C03` は `PBI-063` 以降の読み取り専用サマリーを維持。
- `README.md`: Mistral 5 Flash／Nano の Public Preview 注意、データ収集オプトアウト／Zero Data Retention 対象外注意、参照 CLI バージョン `v3.2.9` および確認日 `2026-12-30`、`mistralai/mistral-vibe#1993` 未検証・既知制限、任意の実機スモークテスト手順を追記。
