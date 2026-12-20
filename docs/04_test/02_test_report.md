---
id: DOC-TST-002
title: テスト成績書
doc_type: test
version: 1.44.0
status: Approved
date: 2026-12-21
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - test
  - test-report
  - qcd
---

# 1 本書の位置づけ

## 1.1 目的
「marp-slide-mcp」における各テストケースの実行結果、定量的数値サマリー、および不具合記録を定める。

## 1.2 記述対象
記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先
- テストケース仕様: [[01_test_specification#2 テストケース|テストケース]]
- 要件追跡状況: [[01_traceability_matrix#2 追跡表|要件追跡マトリクス]]

## 1.4 改版履歴
| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 初版作成（DOC-GOV-003およびDOC-GOV-004準拠） |
| 1.1.0 | 2026-11-07 | PBI-019 | TEST-UT-005およびTEST-ST-011の実行結果（TRS-UT-005-R01, TRS-ST-011-R01）追加 |
| 1.2.0 | 2026-11-08 | PBI-020 | TEST-UT-006およびTEST-ST-012の実行結果（TRS-UT-006-R01, TRS-ST-012-R01）追加 |
| 1.3.0 | 2026-11-08 | PBI-021 | TEST-UT-007およびTEST-ST-013の実行結果（TRS-UT-007-R01, TRS-ST-013-R01）追加 |
| 1.4.0 | 2026-11-09 | PBI-022 | TEST-UT-008およびTEST-ST-014の実行結果（TRS-UT-008-R01, TRS-ST-014-R01）追加 |
| 1.5.0 | 2026-11-10 | PBI-023 | TEST-UT-009およびTEST-ST-015の実行結果（TRS-UT-009-R01, TRS-ST-015-R01）追加 |
| 1.6.0 | 2026-11-26 | PBI-024 | TEST-IT-007およびTEST-ST-016の実行結果（TRS-IT-007-R01, TRS-ST-016-R01）追加 |
| 1.7.0 | 2026-11-27 | PBI-025 | TEST-UT-010およびTEST-ST-017の実行結果（TRS-UT-010-R01, TRS-ST-017-R01）追加 |
| 1.8.0 | 2026-11-29 | PBI-026 | TEST-IT-008およびTEST-ST-018の実行結果（TRS-IT-008-R01, TRS-ST-018-R01）追加 |
| 1.9.0 | 2026-12-01 | PBI-027 | TEST-UT-011、TEST-IT-009およびTEST-ST-019の実行結果（TRS-UT-011-R01, TRS-IT-009-R01, TRS-ST-019-R01）追加 |
| 1.10.0 | 2026-12-02 | PBI-028 | TEST-UT-012、TEST-IT-010およびTEST-ST-020の実行結果（TRS-UT-012-R01, TRS-IT-010-R01, TRS-ST-020-R01）追加 |
| 1.11.0 | 2026-12-03 | PBI-029 | TEST-UT-013およびTEST-ST-021の実行結果（TRS-UT-013-R01, TRS-ST-021-R01）追加 |
| 1.12.0 | 2026-12-04 | PBI-030 | TEST-UT-014、TEST-IT-011、およびTEST-ST-022の実行結果（TRS-UT-014-R01, TRS-IT-011-R01, TRS-ST-022-R01）追加 |
| 1.13.0 | 2026-12-05 | PBI-031 | TEST-UT-015、TEST-IT-012、およびTEST-ST-023の実行結果（TRS-UT-015-R01, TRS-IT-012-R01, TRS-ST-023-R01）追加 |
| 1.14.0 | 2026-12-05 | PBI-032 | TEST-UT-016およびTEST-ST-024の実行結果（TRS-UT-016-R01, TRS-ST-024-R01）追加 |
| 1.15.0 | 2026-12-05 | PBI-033 | TEST-UT-017、TEST-IT-013、およびTEST-ST-025の実行結果（TRS-UT-017-R01, TRS-IT-013-R01, TRS-ST-025-R01）追加 |
| 1.16.0 | 2026-12-06 | PBI-041 | TEST-UT-018、TEST-IT-014、およびTEST-ST-026の実行結果（TRS-UT-018-R01, TRS-IT-014-R01, TRS-ST-026-R01）追加 |
| 1.17.0 | 2026-12-07 | PBI-042 | TEST-UT-019、TEST-IT-015、およびTEST-ST-027の実行結果（TRS-UT-019-R01, TRS-IT-015-R01, TRS-ST-027-R01）追加 |
| 1.18.0 | 2026-12-07 | PBI-043 | TEST-UT-020、TEST-IT-016、およびTEST-ST-028の実行結果（TRS-UT-020-R01, TRS-IT-016-R01, TRS-ST-028-R01）追加 |
| 1.19.0 | 2026-12-07 | PBI-044 | TEST-UT-021、TEST-IT-017、およびTEST-ST-029の実行結果（TRS-UT-021-R01, TRS-IT-017-R01, TRS-ST-029-R01）追加 |
| 1.20.0 | 2026-12-07 | PBI-045 | TEST-UT-022、TEST-IT-018、およびTEST-ST-030の実行結果（TRS-UT-022-R01, TRS-IT-018-R01, TRS-ST-030-R01）追加 |
| 1.21.0 | 2026-12-08 | PBI-046 | TEST-UT-023、TEST-IT-019、およびTEST-ST-031の実行結果（TRS-UT-023-R01, TRS-IT-019-R01, TRS-ST-031-R01）追加 |
| 1.22.0 | 2026-12-08 | PBI-047 | TEST-UT-024、TEST-IT-020、およびTEST-ST-032の実行結果（TRS-UT-024-R01, TRS-IT-020-R01, TRS-ST-032-R01）追加 |
| 1.23.0 | 2026-12-09 | PBI-048 | TEST-UT-025、TEST-IT-021、およびTEST-ST-033の実行結果（TRS-UT-025-R01, TRS-IT-021-R01, TRS-ST-033-R01）追加 |
| 1.24.0 | 2026-12-09 | PBI-049 | TEST-UT-026、TEST-IT-022、およびTEST-ST-034の実行結果（TRS-UT-026-R01, TRS-IT-022-R01, TRS-ST-034-R01）追加 |
| 1.25.0 | 2026-12-09 | PBI-050 | TEST-UT-027、TEST-IT-023、およびTEST-ST-035の実行結果（TRS-UT-027-R01, TRS-IT-023-R01, TRS-ST-035-R01）追加 |
| 1.26.0 | 2026-12-10 | PBI-051 | TEST-UT-028、TEST-IT-024、およびTEST-ST-036の実行結果（TRS-UT-028-R01, TRS-IT-024-R01, TRS-ST-036-R01）追加 |
| 1.27.0 | 2026-12-13 | PBI-052 | TEST-UT-029、TEST-IT-025、およびTEST-ST-037の実行結果（TRS-UT-029-R01, TRS-IT-025-R01, TRS-ST-037-R01）追加 |
| 1.28.0 | 2026-12-13 | PBI-052 | Stage A由来HUMAN-CHECK保留とStage B最終レビュー保留の分離検証追加、およびDocker内Git worktree環境における既存PBI-033テスト1件エラーの実行条件注記追記 |
| 1.29.0 | 2026-12-13 | PBI-053 | Stage B V字モデル同時編集是正（TEST-UT-030, TEST-IT-026, TEST-ST-038）の実行結果（TRS-UT-030-R01, TRS-IT-026-R01, TRS-ST-038-R01）追加 |
| 1.30.0 | 2026-12-14 | PBI-054 | 工程別独立エージェント実行仕様と7種「成果報告・作業依頼書」テンプレート（TEST-UT-031, TEST-IT-027, TEST-ST-039）の実行結果（TRS-UT-031-R01, TRS-IT-027-R01, TRS-ST-039-R01）追加 |
| 1.31.0 | 2026-12-14 | PBI-055 | Stage A・Stage B工程別エージェント選択・ローカルLLMハーネス（`hermes`/`pi`/`llama-server`）・GUI設定対応（TEST-UT-032, TEST-UT-033, TEST-IT-028, TEST-IT-029, TEST-ST-040, TEST-ST-041）の実行結果（TRS-UT-032-R01〜TRS-ST-041-R01）追加 |
| 1.32.0 | 2026-12-15 | PBI-058 | 工程分割ハイブリッドワークフロー（TEST-UT-034, TEST-UT-035, TEST-IT-030, TEST-IT-031, TEST-ST-042, TEST-ST-043）および既存テスト `split` 対応の実行結果（TRS-UT-034-R01〜TRS-ST-043-R01）追加 |
| 1.33.0 | 2026-12-16 | PBI-056 | GUIサーバー初期設定既定モデル動的解決・Q-09衛生（TEST-UT-036, TEST-ST-044）の実行結果（TRS-UT-036-R01, TRS-ST-044-R01）追加 |
| 1.34.0 | 2026-12-16 | PBI-059 | Docker＋Git worktree到達不能環境におけるTEST-ST-025のフォールバック解消・TEST-UT-037実行結果（TRS-UT-037-R01, TRS-ST-025-R02）追加、および実行環境注記の解消反映 |
| 1.35.0 | 2026-12-16 | PBI-060 | ローカル完結Stacked Branch連鎖管理・スタック台帳12項目・全失敗/遮断時隔離ロールバック・push物理遮断の単体/結合/総合テスト結果（TRS-UT-038-R01, TRS-UT-039-R01, TRS-IT-032-R01, TRS-ST-045-R01）追加 |
| 1.36.0 | 2026-12-17 | PBI-061 | Issue完了コメント拡充（tpl_95）・最下層スタックローカルSquashマージ公開・自動Restack・`[Squash]`フック対応の単体/結合/総合テスト結果（TRS-UT-040-R01, TRS-UT-041-R01, TRS-IT-033-R01, TRS-IT-034-R01, TRS-ST-046-R01, TRS-ST-047-R01）追加 |
| 1.37.0 | 2026-12-18 | PBI-062 | 日報ローカルスタック順一覧・`git diff --numstat`・`HUMAN-CHECK` 統合重複排除・非同期スタック指示冪等連携・GUI判定互換の単体/結合/総合テスト結果（TRS-UT-042-R01, TRS-UT-043-R01, TRS-IT-035-R01, TRS-IT-036-R01, TRS-ST-048-R01, TRS-ST-049-R01）追加 |
| 1.38.0 | 2026-12-19 | PBI-063 | GUI並行数変更対応・唯一変更口設定ファイル統一・リポジトリ単位`local_stacked`および全有効合算物理上限`1〜10`の単体/結合/総合テスト結果（TRS-UT-044-R01, TRS-UT-045-R01, TRS-IT-037-R01, TRS-ST-050-R01）追加 |
| 1.39.0 | 2026-12-19 | PBI-064 | GUIローカルスタック可視化・Diff確認・下から順Squash反映UIの単体/結合/総合テスト結果（TRS-UT-046-R01, TRS-UT-047-R01, TRS-IT-038-R01, TRS-IT-039-R01, TRS-ST-051-R01, TRS-ST-052-R01）追加 |
| 1.40.0 | 2026-12-19 | PBI-065 | `daemon.pid.json` SSOT統一・`active_sessions[]`親子PID分離・自動/手動隔離時親デーモン誤殺防止の単体/結合/総合テスト結果（`TRS-UT-048-R01`, `TRS-UT-049-R01`, `TRS-IT-040-R01`, `TRS-ST-053-R01`）追加 |
| 1.41.0 | 2026-12-19 | PBI-066 | GUIデーモン起動時9工程ハイブリッド設定(`stage_agents`)保持・起動上書き廃止(`ERR-VAL-006`)・9工程実使用プリフライト統合判定の単体/結合/総合テスト結果（`TRS-UT-050-R01`, `TRS-UT-051-R01`, `TRS-IT-041-R01`, `TRS-ST-054-R01`）追加 |
| 1.42.0 | 2026-12-20 | PBI-067 | 日報・週報スロット衝突解消（水曜16:00 vs 18:00上書き）・書込前シンボリックリンク脱出防御・未記入マーカー/`slot`キー/返答検出SSOT統一の単体/結合/総合テスト結果（`TRS-UT-052-R01`, `TRS-UT-053-R01`, `TRS-IT-042-R01`, `TRS-ST-055-R01`）追加 |
| 1.43.0 | 2026-12-20 | PBI-068 | HUMAN-CHECKとエスカレーション状態の徹底SSOT化（`get_pending_human_checks` / `get_live_pending_decisions` / `resolve_human_checks_in_state` / `reconcile_escalated_issues` / 6キー契約 / GUIプレビュー6タグ保持）の単体/結合/総合テスト結果（`TRS-UT-054-R01`, `TRS-UT-055-R01`, `TRS-IT-043-R01`, `TRS-ST-056-R01`）追加 |
| 1.44.0 | 2026-12-21 | PBI-070 | `autonomous_config.json` 二重管理廃止・責務分離型SSOT化（`PRG-AUT-010` / 重複6キー `[ERR-VAL-006]` Fail-Fast拒否・マルチリポジトリ横断監視/集計・GUI待ち受け/許可オリジン・CLIパリティ・全218テスト追従）の単体/結合/総合テスト結果（`TRS-UT-056-R01`, `TRS-UT-057-R01`, `TRS-IT-044-R01`, `TRS-IT-045-R01`, `TRS-IT-046-R01`, `TRS-ST-057-R01`, `TRS-ST-058-R01`）追加 |

# 2 数値サマリー

## 2.1 サマリー表
| 指標 | 計画値 | 実測値 | 判定 |
| :--- | :--- | :--- | :--- |
| 総テストケース数 | 161 | 161 | 合格（PASS） |
| 合格件数 | 161 | 161 | 合格（PASS） |
| 不合格件数 | 0 | 0 | 合格（PASS） |
| トレーサビリティ断絶件数 | 0 | 0 | 合格（PASS） |

> [!NOTE] 実行環境条件に関する注記
> `PBI-058`・`PBI-059` 関連テストを含む全テストスイート、`npm run build`、および `verify_doc_syntax.py` / `verify_rtm.py` は Docker コンテナ内にて合格している。なお、v1.28.0 で注記していた Git worktree マウント環境における `TEST-ST-025`（`test_runtime_artifacts_excluded_and_git_working_tree_stays_clean`）の `git ls-files` 終了コード `128` 問題は `PBI-059`（Issue #63）により解消済みであり、Docker worktree 環境でも一括 `unittest` 実行が完走する。

# 3 実行結果

## 3.1 結果表
| 結果ID | 対象テストID | 実行日 | 判定 | 実測値 | 不具合参照 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TRS-UT-001-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-001]] | 2026-11-04 | PASS | Zod検証・マークダウン生成正常終了 | なし |
| `TRS-UT-002-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-002]] | 2026-11-04 | PASS | 目次分割・ページ番号補正正常終了 | なし |
| `TRS-UT-003-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-003]] | 2026-11-04 | PASS | 座標変換・中間ファイル削除正常終了 | なし |
| `TRS-UT-004-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-004]] | 2026-11-04 | PASS | 構文検査9項目正常終了（9 passed） | なし |
| `TRS-UT-005-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-005]] | 2026-11-07 | PASS | Issue選定・別エージェント審査・フィードバック反映正常終了 | なし |
| `TRS-UT-006-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-006]] | 2026-11-08 | PASS | 4種の中見出しパターン・アンカーリンク生成正常終了 | なし |
| `TRS-UT-007-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-007]] | 2026-11-08 | PASS | ページ一覧HTMLアンカーリンク直接生成・生Markdown露出防止正常終了 | なし |
| `TRS-UT-008-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-008]] | 2026-11-09 | PASS | 疑似時計定刻判定・重複防止・コメント解析・自己承認拒否・リトライ上限退避正常終了 | なし |
| `TRS-UT-009-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-009]] | 2026-11-10 | PASS | 複数CLIエージェントプロバイダ解決・未導入時フェイルファスト（returncode=127）・空PR生成防止正常終了 | なし |
| `TRS-UT-010-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-010]] | 2026-11-27 | PASS | 手動Stage A独立セッション補助レビュー・人間承認ゲート強制・AGENTS/GEMINI完全同期・24KB上限内正常終了 | なし |
| `TRS-UT-011-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-011]] | 2026-12-01 | PASS | 3環境区分判定・4層脱獄境界検査（`ERR-ENV-005`/ホスト許可時`WARNING`）・ワーカー隔離解除・マルチリポジトリスナップショット・日週報コメント追記同期（`ERR-VAL-006`/`ERR-NOT-002`防御含む）正常終了 | なし |
| `TRS-UT-012-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-012]] | 2026-12-02 | PASS | ホワイトリスト起動パラメータ検証（`ERR-VAL-006`防御）・プリフライト診断・マスク済み200行ログ・`shell=False`起動・二重起動拒否（`ERR-VAL-007`）・タイムアウト後確認付き強制終了・OS別ランチャーおよびショートカット定義生成正常終了 | なし |
| `TRS-UT-013-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-013]] | 2026-12-03 | PASS | `.githooks/commit-msg` 7区分×6性質・`N/A`・`Merge`/`Revert`・`SKIP_COMMIT_MSG_CHECK=1`通過・規格違反遮断および `--allow-empty` 両フック連携正常終了 | なし |
| `TRS-UT-014-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-014]] | 2026-12-04 | PASS | `related_issue_numbers` 必須・書式検証、`> 関連 GitHub Issue:` 引用ブロック欠落・空内容・不整合検証、3段階優先厳密一致（`done/PBI-024`・複数行引用・背景言及・汎用PBI除外）、およびB案採番（再利用/非衝突/衝突時最大+1）正常終了 | なし |
| `TRS-UT-015-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-015]] | 2026-12-05 | PASS | `_resolve_dod_env_type` のDocker委譲判定、`_resolve_effective_sandbox_policy` のブリッジ解決、`auto_quarantine_on_escape=False` 非隔離判定、自己PID保護（`skipped_self_pid`）、およびWindows `OSError(87)` 正規化正常終了 | なし |
| `TRS-UT-016-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-016]] | 2026-12-05 | PASS | トップレベル `worker_commands={}` 確認、`antigravity` 既定展開、部分・全カスタム上書き補完、`custom`/非既定プロバイダ解決、および設定不在時フォールバック正常終了 | なし |
| `TRS-UT-017-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-017]] | 2026-12-05 | PASS | `resolve_configured_repo_path`、`generate_pr_draft_file`、`autonomous_daemon.main`、および `autonomous_dev_loop.main`（`run-daemon`）のカスタム相対パス設定出力と絶対・リポジトリ外脱出パス遮断（`ValueError`）正常終了 | なし |
| `TRS-UT-018-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-018]] | 2026-12-06 | PASS | `apply_maintainer_feedback` および `scan_and_apply_daily_feedbacks` のテンプレート引用行・HTMLコメント・コードブロック・インラインコード・プレースホルダ（`ASM-xxx`/`PBI-xxx`/`issue-XXX`）誤検出0件および混在実指示抽出正常終了 | なし |
| `TRS-UT-019-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-019]] | 2026-12-07 | PASS | `_atomic_write_json` 一時競合リトライ回復・上限超過/非リトライエラー時 `.tmp_*.json` 0件削除、`_load_state_file` 回復、`_resolve_effective_sandbox_policy` `host-hybrid` 判定、16桁署名決定性、および旧世代GUI自動停止再起動・非停止警告正常終了 | なし |
| `TRS-UT-020-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-020]] | 2026-12-07 | PASS | 5プロバイダモデルカタログ同期、ホワイトリスト・`ERR-VAL-006` 危険文字拒否（CLI終了コード2含む）、フラグ展開（既定値時空白抑止含む）、およびワーカー・デーモン履歴への `model_name`/`thinking_level` 伝播正常終了（2 passed） | なし |
| `TRS-UT-021-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-021]] | 2026-12-07 | PASS | `validateSafeIdentifier`（日本語ID互換含む）・`assertPathWithinBase`（脱出symlink・壊れたsymlink拒否含む）・`resolveSafeMarkdownPath`（`ROOT_DIR`内外・拡張子検証）の単体回帰検証正常終了 | なし |
| `TRS-UT-022-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-022]] | 2026-12-07 | PASS | `resolve_configured_repo_path` 8種不正パス・symlink脱出遮断、`generate_daily_and_weekly_reports` 全4パス境界遮断と相対 `repo_root` 返却、および `execute_master_daemon_cycle` 相対 `repo_root` 正規化比較正常終了（3 passed） | なし |
| `TRS-UT-023-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-023]] | 2026-12-08 | PASS | シークレット・ホスト絶対パスのマスク、500件/1,000行ローテーション、Dockerプローブ成功・`UNAVAILABLE`/`TIMEOUT` 非偽装、AI/Git/GitHub API/ホストプローブ、および`git log`・GitHub API時刻照合を含む7軸クロスチェック全分岐正常終了（3 passed） | なし |
| `TRS-UT-024-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-024]] | 2026-12-08 | PASS | 全3サービス（`app`, `github-mcp`, `autonomous-gui`）`network_mode: bridge`定義・トップレベル`networks:`非存在・`127.0.0.1:8787:8787`維持・`dev.sh` LF専用（CR=0）および`bash -n`正常終了（1 passed） | なし |
| `TRS-UT-025-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-025]] | 2026-12-09 | PASS | 共通`is_pid_alive`・`_REGISTRY.is_pid_alive`の自PID/死亡PID/不正PID/POSIX・Windowsモック判定、および混在セッション回収・`STALE_SESSION_RECOVERED`上限200件・0件時冪等・同一Issue併存保持正常終了（2 passed） | なし |
| `TRS-UT-026-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-026]] | 2026-12-09 | PASS | `fetch_closed_issues_from_github`・`fetch_closed_pulls_from_github`のPR除外・降順上限・`ERR-VAL-006`/`raise_on_error`判定、`done_lane_max_items`正規化、オンライン統一（残骸#26非混入・0件非フォールバック・Open優先/Closed優先）・部分失敗隔離・オフライン縮退・キャッシュ非汚染正常終了（2 passed） | なし |
| `TRS-UT-027-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-027]] | 2026-12-09 | PASS | `validate_plain_explanation_section`全5文書種別（PBI・PR・Issue完了コメント・日報・週報）の章・4項目・空欄・プレースホルダ・`[EXP-TOO-TECHNICAL]`・Q-09検知、および`verify_pbi_backlog`履歴`PBI-002`〜`PBI-049`経過措置・`PBI-050`厳格検査正常終了（1 passed） | なし |
| `TRS-UT-028-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-028]] | 2026-12-10 | PASS | 4区分定義・`ipa-process-gate.md` 24,000バイト以内・`AGENTS.md`/`GEMINI.md`一致、`tpl_94` 6観点/7観点構造、4プロバイダ `review_ai` 同期・`{issue_title}`非混入、および`parse_independent_review_output`の一言通過・6観点不足・4点セット欠落・SHOULD不備・不正JSON `ERR-VAL-008` REJECT正常終了（4 passed） | なし |
| `TRS-UT-029-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-029]] | 2026-12-13 | PASS | Stage B 最終独立レビュー規定統一（旧「B6前」記述0件）・24KB上限・`AGENTS`/`GEMINI`一致、4プロバイダ `stage_b_review` 同期・`{issue_title}`非混入、`parse_independent_review_output(..., "stage_b_final")` の観点7欠落 `ERR-VAL-008` REJECT・7観点PASS、および `in_progress/testing` 受理・`finalize_pbi_to_done` `done/` 移動・重複 `ERR-VAL-005` 遮断正常終了（4 passed） | なし |
| `TRS-UT-030-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-030]] | 2026-12-13 | PASS | V字モデル同時編集規定（`[B1-Req]`=総合、`[B2-Arch]`=結合、`[B3-Detail]`=単体、`[B5-Test]`=実装・実行・成績書、`chore: N/A` 境界条件）の全統制文書・スキル統一、`AGENTS.md`/`GEMINI.md` 完全一致、および `.agents/rules/ipa-process-gate.md` 22,180バイト（24KB上限以内）正常終了（1 passed） | なし |
| `TRS-UT-031-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-031]] | 2026-12-14 | PASS | 7種ハンドオフテンプレート（`tpl_87`〜`tpl_93`、`TPL-GOV-087`〜`093`・必須4セクション・Q-09制約・`tpl_91`自己デバッグ反復・`tpl_93`差し戻し導線）、`.gitignore` 除外、ガバナンス文書・全6スキル統一、`AGENTS.md`/`GEMINI.md` 完全一致、および `.agents/rules/ipa-process-gate.md` 23,180バイト（24KB上限以内）正常終了（1 passed） | なし |
| `TRS-UT-032-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-032]] | 2026-12-15 | PASS | 全8プロバイダ（`hermes`, `pi`, `llama-server` 含む）JSON/Python完全一致、9工程 `stage_agents` 境界値（1024/2097152, 1/10）・型/URL/未知キー `[ERR-VAL-006]` 拒否、フォールバック解決、推奨ハイブリッドプリセット（`HC-55-02` 案A）、および `invoke_http_chat_completion_worker` OpenAI互換 `/v1/chat/completions` モック呼出・`[ERR-ENV-004]` 正常終了 | なし |
| `TRS-UT-033-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-033]] | 2026-12-15 | PASS | `_update_repositories_config` / `load_gui_config` の `stage_agents` 検証保存・後方互換正規化、`[ERR-VAL-006]` HTTP 400 拒否、および Node.js による `gui/app.js` `buildProviderOptionsHtml`（`hermes`, `pi`, `llama-server` 動的生成）・`getFallbackRecommendedHybridPreset` 実実行正常終了 | なし |
| `TRS-UT-034-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-034]] | 2026-12-15 | PASS | `validate_stage_execution_mode` 既定 `split`/退避 `legacy_single`/不正 `ERR-VAL-006` 拒否、CLI 終了コード 2、`autonomous_config.json`/`get_default_agent_providers()` 全プロバイダ分割コマンド完全同期、および Q-09 違反0件正常終了 | なし |
| `TRS-UT-035-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-035]] | 2026-12-15 | PASS | `generate_stage_handoff_report` 全7遷移（`01`〜`07`）・4096トークン局所化丸め・Q-09マスク、および `validate_handoff_report_file` `ERR-NOT-002`/`ERR-VAL-006`/`ERR-VAL-008` 検証正常終了 | なし |
| `TRS-UT-036-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-036]] | 2026-12-16 | PASS | `load_gui_config` の `repositories` 空/未定義・`model_name` 省略/`null`/空文字・未知プロバイダ時フォールバック解決、および `_evaluate_sessions_with_auto_quarantine` での旧モデル名非混入検証正常終了 | なし |
| `TRS-UT-037-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-037]] | 2026-12-16 | PASS | 通常 `.git`・到達可能/到達不能（絶対・相対 `gitdir:`）worktree `.git`・破損 `.git` 各構成の判定、到達不能 `exit 128` 時 `.gitkeep` フォールバック、および非対象エラー時 `CalledProcessError` 送出検証正常終了 | なし |
| `TRS-UT-038-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-038]] | 2026-12-16 | PASS | `branch_strategy` 既定 `"local_stacked"`・`max_concurrent_issues > 1` `[ERR-VAL-006]` 拒否、`normalize_daemon_state` 3項目初期化、非Git/退避安全スキップ、未コミット汚染遮断、到達不能 `origin` 安全フォールバック、および `git push` `[ERR-ENV-005]` 物理遮断検証正常終了 | なし |
| `TRS-UT-039-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-039]] | 2026-12-16 | PASS | `commit_finalized_pbi_changes` の `[B6-RTM]docs:` ローカルコミットと作業ツリークリーン化、`promote_stacked_branch_to_ledger` の12項目台帳登録および4値状態遷移（`ready_to_publish`, `needs_review`, `waiting_parent`, `conflict`）、ならびに `isolate_and_rollback_stacked_branch` 非昇格隔離復帰検証正常終了 | なし |
| `TRS-UT-040-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-040]] | 2026-12-17 | PASS | `tpl_95` 6章構成の `validate-doc --template` 合格、実コメント生成の5引数後方互換および全追加要素出力・未置換 `{{...}}` 全章検査、`resolve_stacked_branch_human_checks` の `resolved_human_checks` 分離履歴保持と `needs_review`→`ready_to_publish` 遷移、ならびに最下層限定・`needs_review` 拒否・オーナー検証・Q-09安全スキャン各ガード検証正常終了 | なし |
| `TRS-UT-041-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-041]] | 2026-12-17 | PASS | `.githooks/commit-msg` の `[Squash]{feat\|fix\|docs\|refactor\|test\|chore}: ...` 受理および不正形式/`N/A` 拒否、`restack_upper_stack_branches` の空/非スタック安全応答、ならびに `drop_and_restack_branch` の末尾削除時 `stack_head_branch` 再計算・範囲外 `[ERR-VAL-006]` 拒否・既定 `escalated_stack_branches` 隔離保存検証正常終了 | なし |
| `TRS-UT-042-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-042]] | 2026-12-18 | PASS | `build_local_stack_daily_rows` の空スタック中立行（GUI誤検知語0件）・4値公開可否ラベル・`diff_runner`（バイナリ行/失敗フォールバック `取得不可`）・`dod_summary` 既定 `PASS`・`stage_b_review_summary` 欠損 `未実施 / -`・Q-09サニタイズ＆表保護、セクション2の `HC` 重複/承認除外、および空スタック拡張日報のGUI `acknowledged`（`escalation_count=0`）判定正常終了 | なし |
| `TRS-UT-043-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-043]] | 2026-12-18 | PASS | `apply_maintainer_feedback` の `tpl_96` 誤抽出0件・`[RESTACK]`/`[DROP]`/`[RESOLVE]`/`[APPROVE: HC-xxx]` 抽出・`HC-xx-01` 除外、`DIRECTIVE_TAG_RE` 引数なし `[RESTACK]` 捕捉、`normalize_daemon_state` 新設キー正規化、`resolve_stacked_branch_human_checks` 個別 `hc_ids` 部分→全解消遷移、および `apply_pending_stack_directives` 冪等/別日再実行/不在時安全記録正常終了 | なし |
| `TRS-UT-044-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-044]] | 2026-12-19 | PASS | `validate_branch_strategy_and_concurrency`・`validate_repositories_concurrency_policy`（`local_stacked` 有効複数リポジトリ各`1`/片方`2`拒否/無効リポジトリ除外・`current_branch` 合算`10`許可/`11`拒否）・`validate_daemon_start_params` の境界値（`0`,`-1`,`1`,`10`,`11`）・型不正（`True`/`False`/`1.5`/`None`/`"abc"`）・不正`branch_strategy` 全 `[ERR-VAL-006]` 検証正常終了 | なし |
| `TRS-UT-045-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-045]] | 2026-12-19 | PASS | `autonomous_daemon.main`/`run_master_orchestrator_daemon`/`execute_master_daemon_cycle`/`autonomous_dev_loop.main` 引数省略時 `autonomous_config.json` 正本参照（`max_concurrent_issues=3`, `poll_interval_seconds=75.0`, `claude-code`）、および Node.js による `gui/app.js` `SCR-011`（戦略連動ロック・合算`11/10`警告・稼働中保存案内）/`SCR-012`（読み取り専用サマリー・重複パラメータ非送信）DOM実実行正常終了 | なし |
| `TRS-UT-046-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-046]] | 2026-12-19 | PASS | `build_issue_completion_comment_text`（作業ツリー非汚染・6章生成）・`_validate_safe_git_ref` 先頭`-`拒否（`ERR-VAL-006`）・`get_local_stack_diff_payload`（秘密値・ホストパスPIIマスク、200KB超過バイト上限・2,000行上限・200ファイル上限切り詰め＋206行全合算`diff_stat`、非Git時の`diff_available=False`縮退）・エラーコード HTTP 400（`ERR-VAL-005`/`ERR-VAL-006`、`hc_ids`非リスト型拒否）/401/403（URLエンコードパス`/%73tack/` Origin検証含む）/404/409（`_STACK_ACTION_LOCK` `ERR-VAL-007`・`ERR-ENV-005`）伝播検証正常終了 | なし |
| `TRS-UT-047-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-047]] | 2026-12-19 | PASS | Node.js `vm.runInNewContext` を用いた `gui/app.js` 実DOM評価（`SCR-008-C08` `Layer 1`/`Layer 2` 階層描画・XSSエスケープ・`.local-stack-card-btn` カード押下による `SCR-009` 開閉とDiff取得・`SCR-009-C07` 4詳細タブ切替・`#btn-stack-resolve-hc` 押下・`Layer 1` 公開活性/確認ダイアログ送信・`Layer 2` ロック表示とDrop既定`delete_branch=false`送信・手動Restack送信）正常終了 | なし |
| `TRS-UT-048-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-048]] | 2026-12-19 | PASS | `resolve_daemon_pid_lock_path`（設定解決・明示指定・`ERR-VAL-006` 遮断）、`read_daemon_pid_lock`（`bool`/`<=0`/破損除外・BOM耐性）、`acquire_daemon_pid_lock`（別生存PID時 `ERR-VAL-007` 非破壊拒否・死滅掃除・自己PID継続 `managed_by_gui: true` 継承）、`release_daemon_pid_lock`（他所有者保護スキップ・一致解放）、および CLI 2経路（`autonomous_daemon.main` / `autonomous_dev_loop.py run-daemon`）重複起動終了コード `2` 検証正常終了 | なし |
| `TRS-UT-049-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-049]] | 2026-12-19 | PASS | `save_daemon_state_checkpoint` の `daemon_in_process` (`worker_pid=None`, `pid=daemon_pid`) と `worker_subprocess` (`worker_pid`, `daemon_pid` 分離) 保存、`execute_stateless_worker_stage`（モック `Popen`・`on_process_started` 例外時 `communicate()` リーク防止含む）、`execute_b5_test_self_debug_loop` 伝播、および `quarantine_escaped_worker` の `protected_pids` / 隣接 `daemon.pid.json` 保護（`os.kill` 0回、`skipped_daemon_pid`）検証正常終了 | なし |
| `TRS-UT-050-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-050]] | 2026-12-19 | PASS | `validate_daemon_start_params` の `{simulate_workers, fetch_github}` のみ許可および `agent_provider` / `model_name` / `thinking_level` 上書き入力（`null`/空文字/文字列）の `[ERR-VAL-006]` 拒否、`start_managed_daemon` の `cmd_args`（`--agent-provider`/`--model-name`/`--thinking-level` 非付与、0件）と `override_mode: "ssot_config"` 記録、および `build_daemon_preflight_report` のプレビュー指定なし時9工程実使用プロバイダ集合（全利用可能・一部未導入・0件既定フォールバック）と `?provider=` 明示指定・不正値 `[ERR-VAL-006]` 判定正常終了 | なし |
| `TRS-UT-051-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-051]] | 2026-12-19 | PASS | `execute_master_daemon_cycle` `split` 本番経路（`worker_commands=None`）での `stage_a`（`pi`）・`review_ai`（`llama-server` HTTP直接送信）・`stage_b4_impl`（`hermes`）・`stage_b1_req`/`b5_test`/`b_review`（`antigravity`）非上書きディスパッチ、2件目複数リポジトリ `repo_id` 解決、`legacy_single` 汎用 `stage_b` 既定フォールバック、`AUTONOMOUS_AGENT_PROVIDER` テレメトリ整合、および Node.js `vm.runInNewContext` による `SCR-012-C03`/`C02` DOM描画・`handleDaemonStartSubmit` 送信ペイロード（2キー限定）検証正常終了 | なし |
| `TRS-UT-052-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-052]] | 2026-12-20 | PASS | `generate_reports.py` SSOTヘルパー群（種別別マーカー・未知種別 `ERR-VAL-006`、`find_feedback_section_span` 文字オフセット・偽見出し除外・次 `## ` 終端、`extract_feedback_section` コメント/引用行除外、`report_has_reply` 未返答/空ラベル/GUI返答/手動末尾追記/返答本文 `"【未記入】"` 混入境界）および `resolve_daily_slot`（正常/カスタム/不正時刻・不正 `slot_mapping` `ERR-VAL-006`）検証正常終了 | なし |
| `TRS-UT-053-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-053]] | 2026-12-20 | PASS | `_parse_report_file` の Frontmatter `slot` 正本優先／旧 `slot_code` 互換解決、`append_report_reply_and_sync_state` の本文引用非破壊セクション内限定置換・他種別フォールバック元ラベル保持・2回目追記、および `check_and_emit_scheduled_reports` / `generate_daily_and_weekly_reports` のシンボリックリンク脱出防御（`ERR-VAL-006`・リンク先非書換）検証正常終了 | なし |
| `TRS-IT-001-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-001]] | 2026-11-04 | PASS | MCPツール連携正常終了 | なし |
| `TRS-IT-002-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-002]] | 2026-11-04 | PASS | エラーコード全網羅・プロセス正常維持 | なし |
| `TRS-IT-003-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-003]] | 2026-11-04 | PASS | Issueテンプレート構文検証正常終了 | なし |
| `TRS-IT-004-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-004]] | 2026-11-04 | PASS | 事前アカウント検証遮断正常終了 | なし |
| `TRS-IT-005-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-005]] | 2026-11-04 | PASS | ブランチ名自動是正正常終了 | なし |
| `TRS-IT-006-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-006]] | 2026-11-04 | PASS | 非対話ビルド正常終了（デッドロック0件） | なし |
| `TRS-IT-007-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-007]] | 2026-11-26 | PASS | プラグイン・`.mcp.json` Docker定義統一および`${env:...}`罠0件正常終了 | なし |
| `TRS-IT-008-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-008]] | 2026-11-29 | PASS | マクロ・ナラティブ章立て規則およびミクロQ&A連鎖・Bad/Good対比表定義検証正常終了 | なし |
| `TRS-IT-009-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-009]] | 2026-12-01 | PASS | ループバックHTTP/SSEサーバー全API（静的配信・パストラバーサル403・不正Origin403・Bearer認証401/200・日週報返答同期・手動隔離・リポジトリ設定PUT・SSEフレーミング）およびデーモン拡張テレメトリ正常終了 | なし |
| `TRS-IT-010-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-010]] | 2026-12-02 | PASS | `/healthz` 200応答・`/api/v1/daemon/status`・実プロセス起動（200）・二重起動拒否（409）・不正Origin（403）/不正パラメータ（400）・マスクログ収集・グレースフル安全終了（`STOPPED`復帰）正常終了 | なし |
| `TRS-IT-011-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-011]] | 2026-12-04 | PASS | 工程遷移チェックポイント原子的保存（5ポイント）・`dod` 85%写像・完了/失敗後クリア・`_get_state_file_signature` 既定パス解決およびSSE 1秒ファイル更新再配信正常終了 | なし |
| `TRS-IT-012-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-012]] | 2026-12-05 | PASS | `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` 下での `active_sessions` 第2層 `WARNING` 正当評価、真の境界逸脱時 `auto_quarantine_on_escape=True` 1回限り実隔離・`sandbox_events` 永続化・重複抑止、および `False` 時非隔離重複抑止イベント記録正常終了 | なし |
| `TRS-IT-013-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-013]] | 2026-12-05 | PASS | `daemon_state.json` および `pr_drafts/` 不在環境での `_load_state_file` 空正規化返却、`_get_state_file_signature` `None` 返却、`build_dashboard_snapshot` 例外0件構築、および初回返答同期時の原子的状態ファイル自動生成正常終了 | なし |
| `TRS-IT-014-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-014]] | 2026-12-06 | PASS | 旧サンプル日報3件および保留事項0件新規生成日週報の `escalation_count == 0`・`acknowledged`・`ALL_CLEAR` 判定、ならびに確定仮定ID表セル（`ASM-001`）含む未返答日報の `pending_decision`・`ACTION_REQUIRED` 判定正常終了 | なし |
| `TRS-IT-015-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-015]] | 2026-12-07 | PASS | `/healthz` 鮮度署名・非PIIダイジェスト応答、`POST /api/v1/server/{shutdown,restart}` 401/403/409（`ERR-VAL-007`）保護、CLI `stop` 正常終了、および `runtime_daemon.execution_mode=="host-hybrid"` 下の誤隔離防止と `docker-isolated` 時 `ERR-ENV-005` 検知正常終了 | なし |
| `TRS-IT-016-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-016]] | 2026-12-07 | PASS | `validate_daemon_start_params` / `start_managed_daemon`（`shell=False` `--model-name`・`--thinking-level`）、`GET /api/v1/daemon/status?provider=claude-code`（不正400拒否含む）、`GET /api/v1/config` カタログ返却、`PUT /api/v1/config/repositories` 同期・400防御、および `build_dashboard_snapshot` `thinking_level` 出力正常終了（2 passed） | なし |
| `TRS-IT-017-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-017]] | 2026-12-07 | PASS | 全8 MCPツールハンドラー（`generate_slide_deck`〜`export_to_pptx`）のトラバーサル・排他引数 `[ERR-VAL-001]` 拒否、未存在正規ID通過、およびリポジトリ内正規MarkdownのPDF出力正常終了（`verify_worktree_mcp.js` PASS含む） | なし |
| `TRS-IT-018-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-018]] | 2026-12-07 | PASS | `autonomous_gui_server` 全入口と `daemon_process_manager` の `ERR-VAL-006`（HTTP 403含む）境界遮断、およびカスタム `output_dir` での生成→GUI閲覧/返答→デーモン指示走査E2E連携正常終了（3 passed） | なし |
| `TRS-IT-019-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-019]] | 2026-12-08 | PASS | ワーカー/DoD/ランチャー監査台帳・生コンソール出力連動、`get_github_api_telemetry_snapshot` キャッシュ/エラー同期、および `GET /api/v1/raw-telemetry` 401/403/400 `ERR-VAL-006`/200マスク応答正常終了（2 passed） | なし |
| `TRS-IT-020-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-020]] | 2026-12-08 | PASS | `dev.sh prune-networks`モック検証（`--dry-run` 1件抽出・通常実行ラベル限定prune・失敗rc=42伝搬・未対応オプションrc=1・`help`表示）および実機`dev.ps1 prune-networks`（`-DryRun` 9件抽出rc=0・不正オプションrc=1・`help`表示）正常終了（1 passed） | なし |
| `TRS-IT-021-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-021]] | 2026-12-09 | PASS | 死亡PID残留`daemon_state.json`からの`run_master_orchestrator_daemon`起動時回収→Issue #52完了、および`execute_master_daemon_cycle`開始時回収・ログ出力・原子的保存・生存PID時`CONCURRENCY_LIMIT_REACHED`維持正常終了（2 passed） | なし |
| `TRS-IT-022-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-022]] | 2026-12-09 | PASS | 2リポジトリ構成での選択リポジトリ別完了カード抽出、TTLキャッシュヒット、`closed_issues`/`closed_pulls`テレメトリ記録、およびループバックHTTP `/api/v1/overview`・SSE `/api/v1/events?once=1`非露出応答正常終了（1 passed） | なし |
| `TRS-IT-023-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-023]] | 2026-12-09 | PASS | `autonomous_dev_loop.py validate-doc`全5種別CLI検証（適合終了コード0・違反非ゼロ終了）、`evaluate_stage_a_to_b_gate`厳格審査、および`generate_daily_and_weekly_reports`・`_default_stage_a_drafter`・`generate_pr_draft_file`・`generate_issue_completion_comment_file`出力適合・`apply_maintainer_feedback`誤抽出0件正常終了（1 passed） | なし |
| `TRS-IT-024-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-024]] | 2026-12-10 | PASS | `execute_master_daemon_cycle` `review_ai`連携の`MUST`差し戻し`review_feedback`引継再完了、`cli_missing`/`127`即隔離（`CLI_AGENT_MISSING_SKIPPED`）、非ゼロ終了時`ERR-VAL-008`リトライ上限隔離、および`HUMAN-CHECK` `GATE_ESCALATED`保存・日報「要判断（承認待ち）」計上・状態ファイル不在時フォールバック正常終了（3 passed） | なし |
| `TRS-IT-025-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-025]] | 2026-12-13 | PASS | `stage_b_review` `MUST` 差し戻し→2回目 `PASS` 後 `done/` 移動、ロール分離（`review_ai`=`ROLE-ARCH`, `stage_b_review`=`ROLE-QA`）・サマリー記録、上限超過 `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離、`cli_missing`/`127` `CLI_AGENT_MISSING_SKIPPED` 隔離、`HUMAN-CHECK` `STAGE_B_REVIEW_ESCALATED` 日報計上、GUI「最終審査中」「要判断」「隔離」識別表示、およびレガシー互換完走正常終了（3 passed） | なし |
| `TRS-IT-026-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-026]] | 2026-12-13 | PASS | `scripts/autonomous_config.json` と `get_default_agent_providers()` の完全一致および全4プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）の `stage_b` テンプレートへのV字モデル同時編集指示反映正常終了（1 passed） | なし |
| `TRS-IT-027-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-027]] | 2026-12-14 | PASS | `A-Plan→B1-Req→B2-Arch→B3-Detail→B4-Impl→B5-Test→B6-RTM` 全工程間ハンドオフ連鎖接続および一時Gitリポジトリ上の `docs/reports/handoff/PBI-054/` 全7種ファイル生成時 `git status --porcelain == ""` 非汚染正常終了（1 passed） | なし |
| `TRS-IT-028-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-028]] | 2026-12-15 | PASS | `execute_stateless_worker_stage` の `stage_a`（`pi`）・`review_ai`（`llama-server` HTTP POST 直接通信）・`stage_b_review`（`hermes`）・汎用 `stage_b` リポジトリ既定フォールバック連携、および `resolve_agent_cli_executable` 全プロバイダ解決正常終了 | なし |
| `TRS-IT-029-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-029]] | 2026-12-15 | PASS | `GET /api/v1/config` の8プロバイダカタログ・9工程配列・推奨プリセット配信、`PUT /api/v1/config/repositories` の `stage_agents` 永続化・後方互換・不正入力 HTTP 400 `ERR-VAL-006` 拒否、およびフロントJS連動正常終了 | なし |
| `TRS-IT-030-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-030]] | 2026-12-15 | PASS | `execute_b5_test_self_debug_loop` の閾値内ローカル完結・閾値到達後 `claude-code` エスカレーション、`B1-Req`〜`B6-RTM` 分割リレー実プロバイダ記録、`STAGE_B_SPLIT_FAILED_SKIPPED` 隔離、および明示 `legacy_single` 退避経路正常終了 | なし |
| `TRS-IT-031-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-031]] | 2026-12-15 | PASS | `resolve_docker_isolated_command` の `docker compose run --rm app` ルーティング、`sandbox_monitor` 二層Docker隔離 `OK` 認識、および未委譲ホスト実行 `ERR-ENV-005` `ESCAPE_DETECTED` 維持正常終了 | なし |
| `TRS-IT-032-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-032]] | 2026-12-16 | PASS | `execute_master_daemon_cycle` 5連続サイクルによる `#200`（`main` 基点完了）→ `#201`（Stage A失敗・日報保持ロールバック）→ `#202`（Stage BレビューESCALATE隔離）→ `#203`（`IDENTITY_GATE_ABORTED` 隔離）→ `#204`（`#200` 先端からの連鎖 `waiting_parent` 完了）結合検証正常終了 | なし |
| `TRS-IT-033-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-033]] | 2026-12-17 | PASS | `publish_bottom_stack_branch` 結合検証（2段スタック最下層 `[Squash]feat:` 単一コミット・`git push origin main`・6章完了コメント投稿・Issueクローズ・`b1` 削除・`b2` の `base_branch="main"`/`ready_to_publish` 更新、`merge --squash` 競合時 `conflict` ロールバック、`push` 失敗時 `main` 原状復帰、`push` 後API失敗時二重公開防止記録）正常終了 | なし |
| `TRS-IT-034-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-034]] | 2026-12-17 | PASS | 3段スタック `git rebase --onto` コンフリクト時 `git rebase --abort` 原状復帰と後続停止、中間ブランチ `drop_and_restack_branch` 隔離＋再接続、`autonomous_dev_loop.py` CLI 4サブコマンド（`resolve-stack-review`, `publish-stack`, `restack-stack`, `drop-stack-branch`）JSON契約および誤終了コード拒否検証正常終了 | なし |
| `TRS-IT-035-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-035]] | 2026-12-18 | PASS | 実Git一時リポジトリ2段スタックの `git diff --numstat`（`1 files (+3 / -0)`, `1 files (+2 / -0)`）・`READY TO SQUASH`/`NEEDS REVIEW`・`HC-102-01` 計上・`validate-doc` 合格・`append_report_reply_and_sync_state`（`[RESOLVE]`/`[DROP]`/`[RESTACK]`）状態同期正常終了 | なし |
| `TRS-IT-036-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-036]] | 2026-12-18 | PASS | 連続4サイクルでの `[APPROVE: HC-201-01]` 部分解消（`needs_review` 維持）→ `[RESOLVE: HC-201-02] [DROP: #202]` 全解消（`ready_to_publish` 遷移＋`delete_branch=False` 隔離退避＋`#203` 再スタック）→ 同一日報再スキャン冪等スキップ → 別日（12/19）日報 `[RESTACK]` 再実行正常終了 | なし |
| `TRS-IT-037-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-037]] | 2026-12-19 | PASS | `GET /api/v1/config`・`PUT /api/v1/config/repositories`（`local_stacked` 複数各`1` 200/`2` 400非破壊、`current_branch` 合算`7` 200原子同期/`11` 400非破壊、境界/型/戦略/不正JSON 400 `ERR-VAL-006`、書込例外 500 `ERR-SYS-999`、稼働中保存 200再起動案内）・`POST /api/v1/daemon/start` 正本引数起動結合検証正常終了 | なし |
| `TRS-IT-038-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-038]] | 2026-12-19 | PASS | 一時実Gitリポジトリ上の `GET /api/v1/overview`（`local_stack[]` 層順・`publishable`・`diff_stat` 格納）および `GET /api/v1/stack/{issue}/diff`（変更ファイル・マスク済みDiff・4区分・`HUMAN-CHECK`・6章完了コメント案、未登録404 `ERR-NOT-002`、不正Origin 403、未認証401）結合検証正常終了 | なし |
| `TRS-IT-039-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-039]] | 2026-12-19 | PASS | `POST /api/v1/stack/publish-bottom`（`confirmed`欠落・`conflict`・`needs_review`・`Layer 2` 400拒否/Push 0回、`Layer 1` Squash Merge+Push+コメント+上位Restack+SSE 200、アカウント不一致 409 `ERR-ENV-005`）・`resolve-review`（`hc_ids`部分解消→`needs_review`維持→全解消）・`drop`（既定`delete_branch=False`隔離＋`mark_rejected`反映/明示`True`実ブランチ削除）・`restack`（正常`RESTACKED`・競合時HTTP 200 `status='CONFLICT'`＆`git rebase --abort`原状復帰）・`_STACK_ACTION_LOCK` 競合409 `ERR-VAL-007` 結合検証正常終了 | なし |
| `TRS-IT-040-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-040]] | 2026-12-19 | PASS | `_evaluate_sessions_with_auto_quarantine` での `stop_managed_daemon` 0回・`daemon_in_process` 保護・`worker_subprocess` 限定 `SIGTERM`、`POST /api/v1/environments/{session_id}/quarantine` の不正 `pid`（`bool`/`<=0`/文字列）HTTP 400 `ERR-VAL-006` 拒否・親PID `skipped_daemon_pid` 保護・省略時 `worker_pid` 停止、および CLI起動中デーモンの `GET /api/v1/daemon/status` (`RUNNING`, `managed_by_gui: false`)・`POST /api/v1/daemon/start` (HTTP 409 `ERR-VAL-007`)・終了時ロック解放結合検証正常終了 | なし |
| `TRS-IT-041-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-041]] | 2026-12-19 | PASS | 実HTTP経路 `PUT /api/v1/config/repositories`（9工程ハイブリッド保存）→ `GET /api/v1/daemon/status`（`stage_agents_preflight`・9工程実使用プロバイダ判定）→ `POST /api/v1/daemon/start`（上書き引数なし起動成功・`agent_provider` 等送付時 HTTP 400 `ERR-VAL-006` 拒否・二重起動 HTTP 409 `ERR-VAL-007`・想定外例外 HTTP 500 `ERR-SYS-999`）→ `CLI_AGENT_MISSING_SKIPPED`（`[ERR-ENV-004]`/`returncode=127`）異常隔離結合検証正常終了 | なし |
| `TRS-IT-042-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-042]] | 2026-12-20 | PASS | 水曜 `16:00` 発行（`16:00_weekly`＋`18:00_daily` 双方記録・`schedule_time_jst: "18:00"`）→GUI返答保存→`18:00` 再実行（`generated_files == []`・返答完全保持）、`18:05` 初回起動（`16:00` は `mode="weekly"` で非上書き）、過去状態移行既返答保護＋`18:00_daily` 補完、`also_emit_daily_report: false`、および日報/週報返答前 `reply_status != "replied"`・返答後 `state` 空かつ `"【未記入】"` 含有時 `reply_status == "replied"` 結合検証正常終了 | なし |
| `TRS-ST-001-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-001]] | 2026-11-04 | PASS | TypeScriptビルドおよびPDF出力正常終了 | なし |
| `TRS-ST-002-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-002]] | 2026-11-04 | PASS | PPTX変換正常終了（60秒以内） | なし |
| `TRS-ST-003-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-003]] | 2026-11-04 | PASS | コメント規約・PII・RTM断絶0件 | なし |
| `TRS-ST-004-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-004]] | 2026-11-04 | PASS | スキル構文および規約整合正常終了 | なし |
| `TRS-ST-005-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-005]] | 2026-11-04 | PASS | 表紙タイトルはみ出し防止正常終了 | なし |
| `TRS-ST-006-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-006]] | 2026-11-04 | PASS | 10段階リサイズ・後方互換性正常終了 | なし |
| `TRS-ST-007-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-007]] | 2026-11-04 | PASS | 設定手順および手動出力正常終了 | なし |
| `TRS-ST-008-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-008]] | 2026-11-04 | PASS | Acrobat互換・Type3フォント0件正常終了 | なし |
| `TRS-ST-009-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-009]] | 2026-11-04 | PASS | 余剰白紙ページ抑止正常終了（0件） | なし |
| `TRS-ST-010-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-010]] | 2026-11-04 | PASS | 規約適合全図書違反0件正常終了 | なし |
| `TRS-ST-011-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-011]] | 2026-11-07 | PASS | 日報3枠（07:30/11:50/18:00）および水曜16:00週報テンプレ生成正常終了 | なし |
| `TRS-ST-012-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-012]] | 2026-11-08 | PASS | 中見出し描画および章別目次抽出（toc-chapters-only）正常終了 | なし |
| `TRS-ST-013-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-013]] | 2026-11-08 | PASS | 4:3比率ビルド・フッター絶対配置・通常ヘッダー非表示・章題名大見出し正常終了 | なし |
| `TRS-ST-014-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-014]] | 2026-11-09 | PASS | 複数Issue連続消化・独立ワーカー実行・PRドラフト出力・取扱説明書PDF出力正常終了 | なし |
| `TRS-ST-015-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-015]] | 2026-11-10 | PASS | 実サブプロセスワーカーコマンド（stage_a/stage_b）展開起動・PBI自動探索・DoDコマンド実行正常終了 | なし |
| `TRS-ST-016-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-016]] | 2026-11-26 | PASS | プラグイン構成検査・`${env:...}`罠検知・RTM監査0件・グローバル設定整理正常終了 | なし |
| `TRS-ST-017-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-017]] | 2026-11-27 | PASS | 24H365D DoD不変確認・`review-gate`自己承認拒否および独立審査PASS・RTM断絶0件正常終了 | なし |
| `TRS-ST-018-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-018]] | 2026-11-29 | PASS | サンプルデッキのQ&A連鎖ナラティブ構成および`generate_slide_deck`スキーマ適合検証正常終了 | なし |
| `TRS-ST-019-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-019]] | 2026-12-01 | PASS | Liquid Glass CSS・SIL OFL 1.1商用利用可能日本語フォント・全4画面(`SCR-008`〜`SCR-011`)・ホスト絶対パス/PII混入0件・Docker構成・既定単一リポジトリ後方互換性および運用取扱説明書PDF整合正常終了 | なし |
| `TRS-ST-020-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-020]] | 2026-12-02 | PASS | PWA Manifest・SVG/PNG/ICOアイコン・`SCR-012`・OS別ランチャー/ショートカット生成スクリプト・`dev.ps1`/`dev.sh`・ホスト絶対パス/PII/ハングル0件および取扱説明書PDF再生成整合正常終了 | なし |
| `TRS-ST-021-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-021]] | 2026-12-03 | PASS | 8統制文書・24H365Dデーモンプロンプト7区分整合・`AGENTS`/`GEMINI`一致・24KB上限・`dod_commands`不変・Q-09違反0件正常終了 | なし |
| `TRS-ST-022-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-022]] | 2026-12-04 | PASS | 実リポジトリ全30件PBIおよびテンプレート `related_issue_numbers`・`> 関連 GitHub Issue:` 引用ブロック完備、`done/PBI-024` 衝突回避採番、本番モード無実装空完了遮断（`DOD_FAILED_SKIPPED`）、およびGit差分0件遮断正常終了 | なし |
| `TRS-ST-023-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-023]] | 2026-12-05 | PASS | ホスト模擬 `dod` ステージの `env_type: "local-vm"`・`pid` 記録とブリッジ変数未設定下第2層 `OK` 評価、実GUI資産の自動隔離ON/OFFバナー文言分岐、およびQ-09ハングル混入0件検証正常終了 | なし |
| `TRS-ST-024-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-024]] | 2026-12-05 | PASS | `autonomous_config.json` と `get_default_agent_providers()` の完全一致、全4組み込みプロバイダの `stage_a`/`stage_b` 必須指示包含、およびQ-09違反0件検証正常終了 | なし |
| `TRS-ST-025-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-025]] | 2026-12-05 | PASS | `.gitignore` 除外ルール確認、`daemon_state.json`・`PR_issue_*.md` 非追跡および `.gitkeep` 追跡確認、一時Gitリポジトリ1サイクル実行後 `git status --porcelain` 非汚染確認、およびQ-09違反0件検証正常終了 | なし |
| `TRS-ST-025-R02` | [[01_test_specification#2.3 総合テスト\|TEST-ST-025]] | 2026-12-16 | PASS | Docker＋Git worktree到達不能 `.git` 環境での `git ls-files` 終了コード `128` フォールバック（`.gitkeep` 実在・`.gitignore`・隔離一時 `git init` 1サイクル非汚染・Q-09違反0件）正常終了 | なし |
| `TRS-ST-026-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-026]] | 2026-12-06 | PASS | 実リポジトリ `docs/reports/` の全日週報スキャン誤抽出0件、旧サンプル日報3件および週報 `2026-W46` の `escalation_count == 0`・`acknowledged` 判定、ならびに修正スクリプトQ-09違反0件検証正常終了 | なし |
| `TRS-ST-027-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-027]] | 2026-12-07 | PASS | `SCR-012-C07` 全UI要素・`handleGuiServerControlClick`・`dev.ps1`/`dev.sh` の `gui-stop`/`gui-restart`・ランチャー `--restart` 整合および全変更ファイルQ-09違反0件検証正常終了 | なし |
| `TRS-ST-028-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-028]] | 2026-12-07 | PASS | `SCR-012-C03`（`daemon-opt-model`, `daemon-opt-thinking`）・`SCR-011-C02`（`cfg-repo-model`, `cfg-repo-thinking`）連動UI、24H365D `dod_commands` 不変性、および全8変更ファイルのQ-09（ホスト絶対パス・ハングル）違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-029-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-029]] | 2026-12-07 | PASS | 収集済み `[ERR-VAL-001]` エラー応答110件および `src/index.ts`・`tests/verify_mcp_path_traversal.js`・`tests/test_mcp_path_traversal.py` のホスト絶対パス・`ROOT_DIR` 露出・ハングル混入0件検証正常終了（1 passed） | なし |
| `TRS-ST-030-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-030]] | 2026-12-07 | PASS | 5モジュール循環インポート非発生、SSE `GET /api/v1/events` 不正設定パス時HTTP 403 `ERR-VAL-006` 応答（ホストパス非露出）、および変更全7ファイルのQ-09衛生0件検証正常終了（1 passed） | なし |
| `TRS-ST-031-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-031]] | 2026-12-08 | PASS | `SCR-013` HTML/JS/CSS全7ブロック（起動導線・全幅切替・閉鎖時自動更新停止・JSONエクスポート）整合、`.gitignore` 除外ルール、および全10新規・変更対象ファイルのQ-09衛生違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-032-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-032]] | 2026-12-08 | PASS | MCP 3設定`docker compose run --rm -T`と`dod_commands`不変、複数プロジェクト連続実行前後ネットワーク増減0件（`before=14 after=14 delta=0, leaked_count=0`）、および変更全4ファイルのQ-09衛生違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-033-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-033]] | 2026-12-09 | PASS | 3種別プロセスインポート順序循環エラー0件、`build_dashboard_snapshot`・`GET /api/v1/environments`の`STALE_SESSION_RECOVERED`連携（ホストパス非露出）、および変更全4ファイルのQ-09衛生違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-034-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-034]] | 2026-12-09 | PASS | Node.js実評価による`gui/app.js` `buildMinimalCardHtml`の「完了」・`PR #45 (merged)`・「PR準備済」表示検証および変更全4ファイルのQ-09衛生違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-035-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-035]] | 2026-12-09 | PASS | 5種ひな型・5種サンプル文書・ガバナンス文書7件の「解説」章・4項目整合、`AGENTS.md`/`GEMINI.md`完全一致、`.agents/rules/ipa-process-gate.md` 24,000バイト以内、`autonomous_config.json`/`get_default_agent_providers()`完全同期、および全変更ファイルQ-09（ホスト絶対パス・ハングル）違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-036-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-036]] | 2026-12-10 | PASS | 独立AIレビュー（`review_ai` / `ROLE-ARCH`）有効化シミュレーション総合実行の`completed_issues: [99]`・`worker_history`記録検証、および`PBI-051`変更・追加全22ファイルのQ-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-037-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-037]] | 2026-12-13 | PASS | `review_ai`（`ROLE-ARCH`）および `stage_b_review`（`ROLE-QA`）双方有効化シミュレーション総合実行の `completed_issues: [98]`・`stage_b_review_results` 記録検証、ならびに `PBI-052` 変更・追加全26ファイルのQ-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-038-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-038]] | 2026-12-13 | PASS | 旧「完了前」タイミング矛盾記述0件、関連テスト23件全件合格（Docker `unittest`）、および `PBI-053` 全変更ファイルのQ-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-039-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-039]] | 2026-12-14 | PASS | 31件テンプレート完全性・関連テスト30件全件合格（Docker `unittest`）・`verify_doc_syntax.py` 37図書0違反、`npm run build` 成功、および `PBI-054` 全28対象ファイルのQ-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了（1 passed） | なし |
| `TRS-ST-040-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-040]] | 2026-12-15 | PASS | 実リポジトリ9工程 `stage_agents` 解決・`dod_commands` 不変・`npm run build` 成功・`verify_doc_syntax.py` 37図書0違反・Q-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了 | なし |
| `TRS-ST-041-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-041]] | 2026-12-15 | PASS | GUI API・Node.js フロント描画（35テスト全件合格）・`SCR-011-C02` 9工程UI・変更対象全9ファイルのQ-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了 | なし |
| `TRS-ST-042-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-042]] | 2026-12-15 | PASS | `multi_agent_gate.require_human_pbi_approval=true` 下の `PBI_APPROVAL_PENDING` 待機停止・`pending_pbi_approvals` 登録・日報 `[APPROVE: PBI-xxx]` 記載後の `B1-Req`〜`B6-RTM` 自動再開完走、および GUI `design_review(50%)` 写像正常終了 | なし |
| `TRS-ST-043-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-043]] | 2026-12-15 | PASS | `autonomous_daemon.main --simulate-workers` 既定 `split` E2E完走（`01`〜`07` ハンドオフ全検証通過・`done/` 移動・PRドラフト生成）、`Stage-B-Review` `REJECT` 後の `B5-Test` 部分差し戻し再開、既存テスト `split` 対応群、および全変更ファイル Q-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了 | なし |
| `TRS-ST-044-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-044]] | 2026-12-16 | PASS | Dockerコンテナ内GUI単体・結合・総合テスト全45件合格（`Ran 45 tests in 8.570s, OK`）、`GET /api/v1/config` 返却値・実ソース内 `"Gemini 3.8"` 残存0件、および変更対象全ファイルのQ-09（ホスト固有絶対パス・ハングル文字）違反0件検証正常終了 | なし |
| `TRS-ST-045-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-045]] | 2026-12-16 | PASS | `cf007ce` 時点の `npm run build` 成功、`python3 -m unittest discover -s tests -p "test_*.py"` 全156件合格（`Ran 156 tests in 225.763s, OK`、`test_local_stacked_branch.py` 5件および `test_autonomous_dev_system.py` 33件含む）、`verify_rtm.py` 0断絶、無効 `origin` 下3連続サイクル連鎖・`git push` 0件・CLI `--max-concurrent-issues 2` 終了コード `2` 拒否・Q-09違反0件検証正常終了 | なし |
| `TRS-ST-046-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-046]] | 2026-12-17 | PASS | 3段ローカルスタック公開E2E（`needs_review` 状態の直接公開拒否→`resolve-stack-review` による `resolved_human_checks` 分離保持＆`ready_to_publish` 遷移→`b1`/`b2` 連続公開・`b3` 自動Restack・GitHub Issue完了コメント取得＆クローズ確認・公開後ローカル旧ブランチ非残存）、および `AGENTS.md == GEMINI.md`・`ipa-process-gate.md` <= 24,000B 同期検証正常終了 | なし |
| `TRS-ST-047-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-047]] | 2026-12-17 | PASS | `npm run build` 成功（rc=0）、`python3 -m unittest discover -s tests -p "test_*.py"` 全161件合格（`Ran 161 tests in 313.063s, OK`）、`verify_rtm.py` 0断絶（37図書・`256/256` 実装逆方向一致）、および Q-09（ホスト絶対パス・PII・ハングル文字）違反0件検証正常終了 | なし |
| `TRS-ST-048-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-048]] | 2026-12-18 | PASS | 3通りの別プロセスインポート順序で `generate_reports` / `autonomous_daemon` / `autonomous_gui_server` 循環インポート0件、および `test_daily_report_local_stack` 全8テスト（`Ran 8 tests in 0.851s, OK`）合格検証正常終了 | なし |
| `TRS-ST-049-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-049]] | 2026-12-18 | PASS | `PBI-062` 全変更・新規作成6ファイルのQ-09（ホスト絶対パス・秘密トークン・ハングル文字）静的走査違反0件、Dockerコンテナ内 `npm run build` (Exit 0)・`unittest discover` (`Ran 169 tests in 223.869s`, `OK`)・`verify_rtm.py` (`RESULT: PASS`, 断絶0件) 全件合格 | なし |
| `TRS-ST-050-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-050]] | 2026-12-19 | PASS | GUI PUT→`validate_daemon_start_params`→`autonomous_daemon.py --once` 正本値（`max_concurrent_issues=2`）E2E貫通、トップレベル指定競合検証、Dockerコンテナ内 `npm run build` (Exit 0)・`unittest discover` (`Ran 177 tests in 271.325s`, `OK`)・`verify_rtm.py` (`RESULT: PASS`, 断絶0件・37図書0違反・253/254/263関数一致)、および変更全ファイルのQ-09衛生（ホスト絶対パス・秘密情報・ハングル文字）違反0件検証正常終了 | なし |
| `TRS-ST-051-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-051]] | 2026-12-19 | PASS | 実Gitワークツリーを用いた `GET /api/v1/overview` → `GET /api/v1/stack/201/diff`（非汚染プレビュー確認）→ `POST /api/v1/stack/201/resolve-review` → `POST /api/v1/stack/publish-bottom` → `GET /api/v1/overview` 上位 `Issue #202` `Layer 1` (`publishable=True`) 昇格の一気通貫E2E検証正常終了（`test_gui_local_stack_squash_ui`: `Ran 6 tests in 1.130s, OK` 内包） | なし |
| `TRS-ST-052-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-052]] | 2026-12-19 | PASS | `PBI-064` 全変更・新規ファイルQ-09（ホスト絶対パス・秘密情報・ハングル文字）静的走査違反0件、Dockerコンテナ内 `npm run build` (`Exit 0`)・`unittest discover` (`Ran 183 tests in 306.073s`, `OK`)・`verify_rtm.py` (`RESULT: PASS`, 断絶0件・37図書0違反・259/260/276関数一致) 全件合格 | なし |
| `TRS-ST-053-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-053]] | 2026-12-19 | PASS | 実サブプロセス子ワーカー稼働中の自動隔離（`worker_subprocess` のみ停止・親デーモン生存）、CLI直接起動時 `daemon.pid.json` と `collect_raw_telemetry_snapshot` `CHK-01` (`MATCH`) 整合、循環インポート0件、Q-09違反0件、および Docker コンテナ内 `npm run build` (`Exit 0`)・全テストスイート189件合格（`Ran 189 tests in 227.112s, OK`）・`verify_rtm.py` (`RESULT: PASS`, 断絶0件・37図書0違反・263/264/282関数一致) 正常終了 | なし |
| `TRS-ST-054-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-054]] | 2026-12-19 | PASS | GUI起動経路→`stage_agents`保持→`Q-09`衛生（ホスト絶対パス・PII・ハングル0件）および`DoD`コマンド不変検証総合合格（Docker内 `npm run build` Exit 0・全テストスイート194件合格 `Ran 194 tests in 234.178s, OK`・`verify_rtm.py` `RESULT: PASS` 断絶0件・37図書0違反・`263/264/282`関数一致） | なし |
| `TRS-ST-055-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-055]] | 2026-12-20 | PASS | 3通りの別プロセスインポート順序で循環インポート0件、対象4ファイルのQ-09衛生（ホスト絶対パス・ハングル0件）、関連3スイート53テスト全件合格（`Ran 53 tests in 7.384s, OK`）、Docker内 `npm run build` Exit 0、`verify_rtm.py`（`RESULT: PASS`, 断絶0件・37図書0違反・`268/269/287`一致）、および `test_verify_doc_syntax`（`Ran 11 tests in 61.304s, OK`、`test_verify_rtm_full` 合格。全204件中203件はB5時点合格＋残1件解消済み） | なし |
| `TRS-UT-054-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-054]] | 2026-12-20 | PASS | `test_human_check_escalation_ssot.py` の `TestHumanCheckAndEscalationSsotUnit` 4件合格（即時HC解消・`resolved_at_jst`決定論付与・`conflict`境界・`get_pending_human_checks`/`get_live_pending_decisions` 重複排除・`reconcile_escalated_issues` 最優先＆10種隔離・不正要素耐性・`unapproved_assumptions` 返却） | なし |
| `TRS-UT-055-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-055]] | 2026-12-20 | PASS | `test_human_check_escalation_ssot.py` の `TestGuiReportSsotAndPreviewUnit` 2件合格（3通再掲=1・未登録テキスト=0/`ALL_CLEAR`・`acknowledged`+`resolved_elsewhere=True`・`GET /api/v1/reports` 6キー契約・Node.js `updateReplySyncPreview` 既存6キー保持＋全6タグ＋`comment_persists_to_markdown`＋`typeof === "number"`） | なし |
| `TRS-IT-043-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-043]] | 2026-12-20 | PASS | `test_human_check_escalation_ssot.py` の `TestHumanCheckAndEscalationSsotIntegration` 2件合格（`resolve-review`→`build_dashboard_snapshot`→日報0件同期、`execute_master_daemon_cycle` の `ASM-001` 解除・`non_releasable` 維持）および更新済み `test_autonomous_ops_gui.py` 合格 | なし |
| `TRS-ST-056-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-056]] | 2026-12-20 | PASS | Docker内 `npm run build` Exit 0、`test_human_check_escalation_ssot.py` 8/8件合格（`Ran 8 tests in 0.134s, OK`）、全Pythonテストスイート212件中既存210件無退行合格＋修正後2件解消、`verify_rtm.py`（`RESULT: PASS`, 断絶0件）およびQ-09違反0件 | なし |
| `TRS-UT-056-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-056]] | 2026-12-21 | PASS | `test_autonomous_config_ssot.py` の `test_schema_validation_and_repository_state_resolution` 合格（廃止重複7キーの `[ERR-VAL-006]` Fail-Fast拒否・空 `repositories[]`・破損JSON・`poll_interval_seconds` 境界・対象リポジトリ解決・重複排除 `state_file_path` 解決） | なし |
| `TRS-UT-057-R01` | [[01_test_specification#2.1 単体テスト\|TEST-UT-057]] | 2026-12-21 | PASS | `test_autonomous_config_ssot.py` の `test_gui_bind_origins_providers_and_cli_args` 合格（`gui_server.host`/`port` 境界 `1`/`65535`/`0`/`65536`/`bool`・`allowed_origins` 自動導出/明示尊重・8プロバイダ単一導出・`run-daemon --branch-strategy --no-sync-origin-main` パリティ） | なし |
| `TRS-IT-044-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-044]] | 2026-12-21 | PASS | `test_autonomous_config_ssot.py` の `test_all_modules_resolve_same_repository_ssot` 合格（`validate_daemon_start_params`・`sandbox_monitor.resolve_daemon_pid_lock_path`・`generate_reports._load_report_state`・`raw_telemetry_collector.collect_ai_and_git_raw_telemetry` がカスタム `repositories[]` 正本値を一致参照） | なし |
| `TRS-IT-045-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-045]] | 2026-12-21 | PASS | `test_autonomous_config_ssot.py` の `test_multi_repo_sse_snapshot_and_ssot_api_contract` 合格（2件目リポジトリ更新のSSE署名変化検知・`"ALL"` 横断集計・`GET /api/v1/config` および `_update_repositories_config` 応答 `daemon` での廃止重複キー非存在・2件目稼働中 `daemon_running=true`/`restart_required=true`）。HTTP 400 `[ERR-VAL-006]` は既存 `test_preserve_stage_agents_on_gui_daemon_start.py`（L788-790）、HTTP 500 `[ERR-SYS-999]` は既存 `test_gui_concurrency_single_config_source.py`（L1024-1043）および `test_preserve_stage_agents_on_gui_daemon_start.py`（L792-806）にて全218件実行時に合格確認済み | なし |
| `TRS-IT-046-R01` | [[01_test_specification#2.2 結合テスト\|TEST-IT-046]] | 2026-12-21 | PASS | `test_autonomous_config_ssot.py` の `test_gui_server_port_ssot_across_launchers` 合格（非既定 `gui_server.port=8999` の `gui_desktop_launcher.main(["health", "--repo-root", ...])` 解決検証、および `scripts/launch_gui_desktop.ps1`・`scripts/launch_gui_desktop.sh`・`dev.sh` の固定 `'8787'` 不在静的検証） | なし |
| `TRS-ST-057-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-057]] | 2026-12-21 | PASS | `test_autonomous_config_ssot.py` の `test_real_config_no_circular_imports_and_q09_hygiene` 合格（実 `scripts/autonomous_config.json` 重複6キー0件・循環インポート0件・`gui/app.js` 重複参照0件・対象全15ファイルのQ-09違反0件） | なし |
| `TRS-ST-058-R01` | [[01_test_specification#2.3 総合テスト\|TEST-ST-058]] | 2026-12-21 | PASS | Docker内 `npm run build` Exit 0、全218テストスイート全件合格（`Ran 218 tests in 339.382s, OK`, Exit 0）、`verify_rtm.py`（`RESULT: PASS`, 断絶0件・37図書・63 PBI・`PRG: 16`・`FN: 279`・`INT: 280`・`TEST: 161`・`Rev CodeFns: 304/304/304`、Exit 0）および対象全ファイルのQ-09違反0件 | なし |

# 4 不具合記録

## 4.1 不具合一覧
| 不具合 | 内容 | 重大度 | 対処 |
| :--- | :--- | :--- | :--- |
| なし | 重大不具合（Must/Critical）の残存は存在しない | なし | 該当事項なし |
