---
id: DOC-TST-001
title: テスト仕様書
doc_type: test
version: 1.13.0
status: Approved
date: 2026-12-05
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - test
  - v-model
  - test-cases
---

# 1 本書の位置づけ

## 1.1 目的
「marp-slide-mcp」を構成する各機能および非機能要件を検証するための単体テスト、結合テスト、および総合テストのケース定義を定める。

## 1.2 記述対象
記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先
- 要件定義: [[01_requirements_specification#3 機能要件|機能要件]]、[[01_requirements_specification#4 非機能要件|非機能要件]]
- テスト結果サマリーおよび実行記録: [[02_test_report#2 数値サマリー|数値サマリー]]、[[02_test_report#3 実行結果|実行結果]]

## 1.4 改版履歴
| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 初版作成（DOC-GOV-003およびDOC-GOV-004準拠） |
| 1.1.0 | 2026-11-07 | PBI-019 | 24H365D自律開発統制および日報・週報テンプレート生成テスト（TEST-UT-005, TEST-ST-011）の追加 |
| 1.2.0 | 2026-11-08 | PBI-020 | 中見出しスライド単体テスト（TEST-UT-006）および総合テスト（TEST-ST-012）の追加 |
| 1.3.0 | 2026-11-08 | PBI-021 | 中見出しスライド品質是正単体テスト（TEST-UT-007）および総合テスト（TEST-ST-013）の追加 |
| 1.4.0 | 2026-11-09 | PBI-022 | 常駐マスターオーケストレーターデーモン単体テスト（TEST-UT-008）および総合テスト（TEST-ST-014）の追加 |
| 1.5.0 | 2026-11-10 | PBI-023 | 汎用CLIエージェントプロバイダ解決・フェイルファスト統制単体テスト（TEST-UT-009）およびワーカー・DoDコマンド配線総合テスト（TEST-ST-015）の追加 |
| 1.6.0 | 2026-11-26 | PBI-024 | Antigravityプラグイン・Claude `.mcp.json` Docker統合テスト（TEST-IT-007）およびプラグイン構成監査総合テスト（TEST-ST-016）の追加 |
| 1.7.0 | 2026-11-27 | PBI-025 | 手動開発モードStage A独立補助レビュー・人間承認ゲート強制単体テスト（TEST-UT-010）および24H365D DoD不変・RTM整合総合テスト（TEST-ST-017）の追加 |
| 1.8.0 | 2026-11-29 | PBI-026 | 聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立てスキル・プロンプト結合テスト（TEST-IT-008）およびサンプルデッキスキーマ検証総合テスト（TEST-ST-018）の追加 |
| 1.9.0 | 2026-12-01 | PBI-027 | 24H365D運用監視GUI・4層実行環境隔離監視単体テスト（TEST-UT-011）、HTTP/SSE・Origin検証結合テスト（TEST-IT-009）、およびLiquid Glass UI・Docker統合総合テスト（TEST-ST-019）の追加 |
| 1.10.0 | 2026-12-02 | PBI-028 | デスクトップランチャー・デーモン制御単体テスト（TEST-UT-012）、デーモン制御HTTP API結合テスト（TEST-IT-010）、およびManifest/アイコン/SCR-012/取扱説明書総合テスト（TEST-ST-020）の追加 |
| 1.11.0 | 2026-12-03 | PBI-029 | 7区分コミットメッセージフック検証単体テスト（TEST-UT-013）および統制文書・デーモン規約整合総合テスト（TEST-ST-021）の追加 |
| 1.12.0 | 2026-12-04 | PBI-030 | PBI番号衝突防止・厳密一致単体テスト（TEST-UT-014）、工程チェックポイント原子的保存・SSE更新検知結合テスト（TEST-IT-011）、および空完了遮断・全PBI整備総合テスト（TEST-ST-022）の追加（Approved） |
| 1.13.0 | 2026-12-05 | PBI-031 | host-hybrid実効ポリシー・DoD環境解決・自己PID保護単体テスト（TEST-UT-015）、active_sessions誤検知解消・自動隔離ON/OFF監査ログ連動結合テスト（TEST-IT-012）、およびdod環境記録・GUI警告バナー整合総合テスト（TEST-ST-023）の追加（Approved） |

# 2 テストケース

## 2.1 単体テスト
| テストID | 対象ID | 前提（Given） | 手順（When） | 期待結果（Then） | 上位ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TEST-UT-001` | [[03_program_specification#2.1.2 FN-SRV-002 generateSlideDeck\|FN-SRV-002]] | 有効なSlideDeckデータおよび境界値データが準備されている | generateSlideDeckおよびZod検証を実行する | 見出しアンカー構造を持つMarp Markdown文字列が生成され必須欠落時にエラーが返却される | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-UT-002` | [[03_program_specification#2.2.1 FN-ENG-001 marpTocPlugin\|FN-ENG-001]] | 目次スライドを含むスライドトークン列が準備されている | marpTocPluginにトークン列を入力し変換する | 12項目以下は単一スライド、13項目以上は12項目ごとに分割されページ番号属性が正しく補正される | [[01_requirements_specification#3.2 REQ-FNC-002 自律的要素リサイズ機能\|REQ-FNC-002-AC01]] |
| `TEST-UT-003` | [[03_program_specification#2.3.1 FN-PPT-001 convertToPptx\|FN-PPT-001]] | 96DPI基準のDOM矩形座標情報が準備されている | convertToPptxの座標変換論理を実行する | ピクセル値が正確なPowerPointインチ単位へ変換され中間HTMLファイルが削除される | [[01_requirements_specification#3.5 REQ-FNC-005 ネイティブPPTX変換機能\|REQ-FNC-005-AC01]] |
| `TEST-UT-004` | [[03_program_specification#2.6.1 FN-DOC-001 verifyDocSyntax\|FN-DOC-001]] | 各種規約適合図書および意図的な違反を含む検査用図書が準備されている | verifyDocSyntaxを実行する | 規約適合図書は違反0件で終了コード0、違反図書は該当エラーコードで検出され終了コード1となる | [[01_requirements_specification#4.7 REQ-NFR-007 設計図書の記述一貫性・追跡性\|REQ-NFR-007]] |
| `TEST-UT-005` | [[03_program_specification#2.7.2 FN-AUT-002 evaluateStageAToBGate\|FN-AUT-002]] | 複数Issue、PBIドラフト、および同一/別エージェントIDペアが準備されている | Issue選定、Stage A→Bゲート審査、フィードバック解析を実行する | 最高優先度Issueが選定され、同一エージェントの自己承認はREJECT、独立レビュアー審査時のみPASSとなり、コメント指示が反映される | [[01_requirements_specification#3.11 REQ-FNC-011 24H365D自律開発オーケストレーション・階層別定期レポート生成機能\|REQ-FNC-011-AC01]] |
| `TEST-UT-006` | [[03_program_specification#2.1.9 FN-SRV-009 resolveSectionDividerSlide\|FN-SRV-009]] | 4種類の中見出しパターンデータおよびページ一覧が準備されている | 中見出しMarkdown解決およびアンカーリンク生成を実行する | パターンに応じたクラスディレクティブと章タイトル・太字他章薄色・ページアンカーリンクが生成される | [[01_requirements_specification#3.12 REQ-FNC-012 中見出し（セクションディバイダー）スライド生成・章別目次機能\|REQ-FNC-012-AC01]] |
| `TEST-UT-007` | [[03_program_specification#2.1.9 FN-SRV-009 resolveSectionDividerSlide\|FN-SRV-009]] | ページ一覧を含む中見出しデータが準備されている | `resolveSectionDividerSlide` を実行する | 生Markdown（`- [...]`）が混入せず、純粋なHTMLタグ（`<ul>`, `<li>`, `<a>`）としてアンカーリンクが生成される | [[01_requirements_specification#3.12 REQ-FNC-012 中見出し（セクションディバイダー）スライド生成・章別目次機能\|REQ-FNC-012-AC07]] |
| `TEST-UT-008` | [[03_program_specification#2.9.3 FN-AUT-007 runMasterOrchestratorDaemon\|FN-AUT-007]] | 疑似JST時計（07:30, 11:50, 18:00, 水曜16:00）、メンテナーコメント記入日報、GitHub Issues APIレスポンスモック、同一または別エージェント審査設定、並行上限設定が準備されている | `checkAndEmitScheduledReports`、`fetch_open_issues_from_github`、`executeStatelessWorkerStage`、および `executeMasterDaemonCycle` を実行する | 定刻でのみ重複なく日報・週報が生成され、GitHub APIからPRを除いたOpen Issueと依存関係が抽出され、並行上限1件が強制され、自己承認は `ERR-VAL-005` で拒否、上限超過時は `escalated_issues` へ退避される | [[01_requirements_specification#3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能\|REQ-FNC-013-AC01]] |
| `TEST-UT-009` | [[03_program_specification#2.9.2 FN-AUT-006 executeStatelessWorkerStage\|FN-AUT-006]] | 複数CLIエージェントプロバイダ設定（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）およびCLI未導入環境モックが準備されている | `resolve_agent_cli_executable`、`resolve_worker_command_templates`、および本番モードでの `executeStatelessWorkerStage` / `executeMasterDaemonCycle` を実行する | 各プロバイダの実行パスとテンプレートが解決され、本番モードでCLI未導入または未設定時は空振り成功（`returncode: 0`）せず終了コード `127` と導入案内メッセージを返し、空PRを作らず `escalated_issues` に隔離される | [[01_requirements_specification#3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能\|REQ-FNC-013-AC06]] |
| `TEST-UT-010` | [[03_program_specification#2.5 PRG-SKL-001 GitHub運用支援スキル\|PRG-SKL-001]] | `AGENTS.md`、`GEMINI.md`、`.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、および `IPA_FRAMEWORK_SETUP.md` が配置されている | 手動開発時の独立セッション補助レビュー・Stage A人間承認ゲート強制文言、モード分岐、`AGENTS.md` と `GEMINI.md` の同期、および24,000バイト上限を検証する | 全統制文書に手動人間ゲートと24H365D分岐・`main` マージ境界が明記され、`AGENTS.md` と `GEMINI.md` が完全一致し、`ipa-process-gate.md` が24,000バイト以下であること | [[01_requirements_specification#3.9 REQ-FNC-009 業界標準GitHub運用・エージェント支援機能\|REQ-FNC-009-AC03]] |
| `TEST-UT-011` | [[03_program_specification#2.11.1 FN-AUT-011 inspectWorkerEnvironment\|FN-AUT-011]] | `local`・`local-vm`・`cloud` の環境指標、境界外パス、許可有無のローカル設定、危険コマンド、不正アカウント、複数リポジトリ設定、および日週報ファイルが準備されている | `classify_execution_environment`、`inspect_worker_environment`、`quarantine_escaped_worker`、`build_dashboard_snapshot`、および `append_report_reply_and_sync_state` を実行する | 3区分分類と4層境界検査で脱獄時 `ERR-ENV-005`（ホスト許可時のみ `WARNING`）が判定され、ホストパスとトークンがマスクされ、日週報コメント保存・指示タグ同期および不正ID拒否（`ERR-VAL-006`）が行われること | [[01_requirements_specification#3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能\|REQ-FNC-014-AC03]] |
| `TEST-UT-012` | [[03_program_specification#2.13.4 FN-AUT-090 startManagedDaemon\|FN-AUT-090]] | ホワイトリスト適合パラメータ、シェルメタ文字・未登録プロバイダ入力、モックプロセスおよびOS別ブラウザ候補が準備されている | `validate_daemon_start_params`、`build_daemon_preflight_report`、`start_managed_daemon`、`stop_managed_daemon`、`ensure_gui_server_running`、`detect_app_mode_browser`、および `build_shortcut_definition` を実行する | 不正パラメータが `ERR-VAL-006` で拒否され、`shell=False` 起動・二重起動防止（`ERR-VAL-007`）・タイムアウト時確認付き強制終了・ホスト絶対パス/トークンマスク・既起動時サーバー非重複および `--app` 起動定義が正しく動作すること | [[01_requirements_specification#3.15 REQ-FNC-015 監視GUIデスクトップアプリ風ワンクリック起動およびGUIからのデーモン起動・終了制御機能\|REQ-FNC-015-AC02]] |
| `TEST-UT-013` | [[03_program_specification#2.5 PRG-SKL-001 GitHub運用支援スキル\|PRG-SKL-001]] | `.githooks/commit-msg`、`.githooks/pre-commit`、各種規約適合/違反メッセージ、および一時Gitリポジトリが準備されている | `test_commit_msg_hook_validation_and_empty_commit_compatibility` を実行し、全7タイミング記号×6性質記号、CRLF、`Merge `/`Revert `、`SKIP_COMMIT_MSG_CHECK=1`、違反メッセージ群、および `--allow-empty` コミットを検証する | 規約準拠例・除外対象・`--allow-empty` が終了コード0で通過し、記号欠落・未定義記号・空白混入・スコープ付き・理由欠落 `N/A`・`chore` 以外の `N/A` が非ゼロ終了コードで遮断されること | [[01_requirements_specification#3.9 REQ-FNC-009 業界標準GitHub運用・エージェント支援機能\|REQ-FNC-009-AC05]] |
| `TEST-UT-014` | [[03_program_specification#2.9.26 FN-AUT-104 allocatePbiIdForIssue\|FN-AUT-104]] | `related_issue_numbers` と `> 関連 GitHub Issue:` 引用ブロックを持つPBI・欠落/空内容/不正書式/不整合PBI、Markdownリンク（`[#27]`・`/issues/27`）や複数行引用・背景言及を含むPBI、汎用PBI（`PBI-001_sample`）、および重複/衝突PBI群が準備されている | `evaluate_stage_a_to_b_gate`、`verify_pbi_backlog`、`_pbi_matches_issue`、および `allocate_pbi_id_for_issue` を実行する | `related_issue_numbers` 欠落・書式違反および `> 関連 GitHub Issue:` 引用ブロック欠落・空内容・不整合が検出され、3段階優先厳密一致で誤一致せず、再利用（`in_progress`→`todo`→`done`・連番降順優先）・非衝突時 `PBI-{issue_num:03d}`・衝突時最大連番+1の採番が正しく動作すること | [[01_requirements_specification#3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能\|REQ-FNC-013-AC07]] |
| `TEST-UT-015` | [[03_program_specification#2.10.21 FN-AUT-109 resolveEffectiveSandboxPolicy\|FN-AUT-109]] | `docker-compose.yml` 有無環境、`AUTONOMOUS_HOST_HYBRID_BRIDGE=1` 有無、`auto_quarantine_on_escape`（`true`/`false`）設定、自己PID、およびWindows終了済みPID `OSError(87)` モックが準備されている | `_resolve_dod_env_type`、`_resolve_effective_sandbox_policy`、`inspect_worker_environment`、および `quarantine_escaped_worker` を実行する | Docker委譲可能時の `local-vm` 解決、ブリッジ環境変数有効時の実効ホスト許可、自動隔離OFF時の `quarantined=False` 維持、自己PID保護（`skipped_self_pid`）、および `OSError(87)` の `ERR-NOT-002_already_exited` 正規化が正しく動作すること | [[01_requirements_specification#3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能\|REQ-FNC-014-AC08]] |

## 2.2 結合テスト
| テストID | 対象ID | 前提（Given） | 手順（When） | 期待結果（Then） | 上位ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TEST-IT-001` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | MCPサーバーが起動可能な状態である | MCPツールを一連のシナリオ（作成、挿入、更新、取得）で連続呼び出しする | MarkdownおよびJSONキャッシュが整合して更新されスライド内容が反映される | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-IT-002` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | 不正なパラメータ群が準備されている | 範囲外インデックスや存在しないファイルIDを指定してツールを実行する | 定義済みエラーコード（ERR-VAL-001からERR-SYS-001）が返却されサーバーが異常終了しない | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-IT-003` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | GitHub IssueテンプレートYAML群が配置されている | YAML構文および必須項目の定義内容を検証する | 構文エラーが0件であり機能要望でWhoとWhyが独立して定義されている | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-IT-004` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | 事前アカウント検証ゲートの規約が定義されている | 期待アカウントと認証アカウントの照合論理を実行する | 一致時は外部書込が許可され、不一致または未認証時は即座に処理が遮断される | [[01_requirements_specification#4.5 REQ-NFR-005 セキュリティ・プライバシー\|REQ-NFR-005]] |
| `TEST-IT-005` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | 規約外ブランチ名（resolve_issue_eight等）のセッションが開始される | タスク開始時プロトコルのブランチ名検査を実行する | 規約準拠ブランチ名が自動導出されgit branch -mで是正される | [[01_requirements_specification#4.5 REQ-NFR-005 セキュリティ・プライバシー\|REQ-NFR-005]] |
| `TEST-IT-006` | [[01_software_structure_design#2.2 MOD-ENG-001 カスタムMarpエンジン\|MOD-ENG-001]] | Dockerコンテナ実行環境が準備されている | 非対話環境でスライドPDFビルドおよびPPTXビルドを実行する | stdin入力待ちデッドロックが発生せず30秒以内に終了コード0で完了する | [[01_requirements_specification#4.1 REQ-NFR-001 可用性・信頼性\|REQ-NFR-001]] |
| `TEST-IT-007` | [[01_software_structure_design#2.5 MOD-INF-001 GitHub MCP連携インフラ\|MOD-INF-001]] | `.agents/plugins/marp-slide-mcp-tools/` と `.mcp.json` および `.agents/mcp_config.json` が配置されている | 各設定JSONの `mcpServers` とコンテナ内環境変数注入を検証する | `marp-slide-mcp` と `github-mcp-server` の双方が `docker compose run --rm -T` 定義であり `env` に `${env:...}` 混入がなくコンテナへトークンが渡ること | [[01_requirements_specification#3.8 REQ-FNC-008 GitHub MCP連携・PAT分離機能\|REQ-FNC-008-AC02]] |
| `TEST-IT-008` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | `.agents/skills/marp-slides/SKILL.md`、`.agents/skills/marp-slides/references/slide_patterns.md`、および `prompts/mcp_slide_generator.md` が配置されている | スライド構成手順（Step 1: Analyze & Outline および `# Steps`）とページ間論理展開ルールを検査する | 冒頭で全体結論（Governing Thought）を提示し聴衆の大局的疑問（Why / What / How / Impact）に沿って章立てを展開するマクロ・ナラティブ規則、前ページの疑問に対する回答を次ページの `claim` とするミクロQ&A連鎖規則、および書き手目線（Bad例）対聴衆疑問駆動（Good例）の対比リファレンスが定義されている | [[01_requirements_specification#3.7 REQ-FNC-007 AI協調プロンプト資産\|REQ-FNC-007-AC02]] |
| `TEST-IT-009` | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール\|MOD-AUT-002]] | 一時リポジトリ、生成済み日報・週報、およびループバック起動した `create_gui_http_server` が準備されている | `GET /`、静的トラバーサル、`GET /api/v1/overview`、`POST /api/v1/reports/{id}/reply`（正常Originと不正Origin）、`POST /quarantine`、`PUT /config/repositories`、`GET /api/v1/events?once=1`、トークン認証、およびデーモン拡張テレメトリを実行する | トラバーサル・不正OriginがHTTP 403、トークン不一致がHTTP 401で拒否され、正常系APIとSSEおよびデーモンテレメトリ（モデル名・開始時刻・環境区分）が正常動作すること | [[01_requirements_specification#3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能\|REQ-FNC-014-AC01]] |
| `TEST-IT-010` | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール\|MOD-AUT-002]] | 一時ワークスペースおよびループバック起動した `create_gui_http_server` が準備されている | `GET /healthz`、`GET /api/v1/daemon/status`、`POST /api/v1/daemon/start`（正常200・二重起動409・不正パラメータ400・不正Origin403・未認証401）、実サブプロセスによるシミュレーション起動・マスクログ取得、および `POST /api/v1/daemon/stop` による安全終了を実行する | `/healthz` が200を返し、実デーモンが `shell=False` で起動・PIDロック取得・安全終了し、不正操作がすべて定義済みHTTPコードで遮断されログに秘密情報が含まれないこと | [[01_requirements_specification#3.15 REQ-FNC-015 監視GUIデスクトップアプリ風ワンクリック起動およびGUIからのデーモン起動・終了制御機能\|REQ-FNC-015-AC04]] |
| `TEST-IT-011` | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール\|MOD-AUT-002]] | `state_json_path` を指定した一時ワークスペース、工程観測ワーカー/DoDチェッカー、およびループバックSSEサーバーが準備されている | `execute_master_daemon_cycle` の工程遷移、`build_dashboard_snapshot`、`_get_state_file_signature`、および `GET /api/v1/events` SSE接続中の外部状態ファイル更新を実行する | 各遷移ポイントで `daemon_state.json` へ原子的保存されて `design_review` / `implement_verify`（`dod` は85%）へ反映し、完了・失敗後にクリアされ、SSE接続中ファイル更新時に再配信されること | [[01_requirements_specification#3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能\|REQ-FNC-014-AC07]] |
| `TEST-IT-012` | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール\|MOD-AUT-002]] | `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` 環境下の一時リポジトリ、正常および境界逸脱を含む `active_sessions`、`auto_quarantine_on_escape` ON/OFF設定、およびループバックGUIサーバーが準備されている | `build_dashboard_snapshot` および `GET /api/v1/environments` を連続実行する | 正規 `host-hybrid` セッションは第2層 `WARNING`（非隔離）となり、境界逸脱時は自動隔離ONで1回限りの `QUARANTINED`・`escalated_issues` 移動・`sandbox_events` 永続化が行われ、OFFでは非隔離のまま重複抑止 `ESCAPE_DETECTED` 監査イベントが記録されること | [[01_requirements_specification#3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能\|REQ-FNC-014-AC08]] |

## 2.3 総合テスト
| テストID | 対象ID | 前提（Given） | 手順（When） | 期待結果（Then） | 上位ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TEST-ST-001` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | Dockerコンテナ実行環境が準備されている | TypeScriptビルドおよびMarp PDF出力を実行する | 終了コード0で正常終了し日本語フォントを含むPDFが出力される | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-ST-002` | [[01_software_structure_design#2.3 MOD-PPT-001 PPTXカスタムコンバーター\|MOD-PPT-001]] | Dockerコンテナ実行環境が準備されている | PPTX変換ビルドを実行する | PDF変換が30秒以内、PPTX変換が60秒以内に完了し有効なPPTXが生成される | [[01_requirements_specification#3.5 REQ-FNC-005 ネイティブPPTX変換機能\|REQ-FNC-005-AC01]] |
| `TEST-ST-003` | [[01_software_structure_design#2.7 MOD-DOC-001 設計図書規約・構文検査モジュール\|MOD-DOC-001]] | リポジトリ全体のソースコードおよび設計図書が配置されている | コメント規約検査、実名・絶対パス混入走査、RTM検証を実行する | コメント規約違反0件、実名・ホスト絶対パス0件、トレーサビリティ断絶0件で完了する | [[01_requirements_specification#4.3 REQ-NFR-003 運用・保守性\|REQ-NFR-003]] |
| `TEST-ST-004` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | CONTRIBUTINGおよびスキル定義ファイルが配置されている | ブランチ命名規則の記載およびスキル構文を検査する | 各自のクレジット尊重が明記されスキル定義エラーが0件である | [[01_requirements_specification#4.5 REQ-NFR-005 セキュリティ・プライバシー\|REQ-NFR-005]] |
| `TEST-ST-005` | [[01_software_structure_design#2.4 MOD-THM-001 ビジネステーマスタイル\|MOD-THM-001]] | 3行以上のタイトルを含むスライドMarkdownが準備されている | Marp CLIでHTMLおよびPDFを出力しレイアウト位置を計測する | 所属・氏名および作成日の下端が680px以内に収まりタイトル重複が解消される | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-ST-006` | [[01_software_structure_design#2.4 MOD-THM-001 ビジネステーマスタイル\|MOD-THM-001]] | 各種要素およびリサイズクラスを含むスライドが準備されている | Puppeteerで要素サイズを機械計測する | 10段階クラスで滑らかに縮小され既存クラスの後方互換性が維持される | [[01_requirements_specification#3.2 REQ-FNC-002 自律的要素リサイズ機能\|REQ-FNC-002-AC01]] |
| `TEST-ST-007` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | READMEおよびスライド資料が配置されている | MCP設定手順および手動出力手順の網羅性を検証する | 設定JSON構文エラー0件、手動出力が再現可能である | [[01_requirements_specification#3.1 REQ-FNC-001 ビジネス標準テーマ提供機能\|REQ-FNC-001-AC01]] |
| `TEST-ST-008` | [[01_software_structure_design#2.4 MOD-THM-001 ビジネステーマスタイル\|MOD-THM-001]] | 生成されたスライドPDFが準備されている | PDFバイナリストリームおよびフォント辞書を機械検査する | 全面グラデーション0件、SMask転送関数0件、Type3フォント0件である | [[01_requirements_specification#4.6 REQ-NFR-006 システム環境・互換性\|REQ-NFR-006]] |
| `TEST-ST-009` | [[01_software_structure_design#2.2 MOD-ENG-001 カスタムMarpエンジン\|MOD-ENG-001]] | Mermaid図を含むスライドおよび表紙のみのスライドが準備されている | PDFを出力しFlateDecodeストリームからページ数を機械検査する | 余分な白紙ページが0件でありスライド枚数とPDFページ数が完全一致する | [[01_requirements_specification#4.1 REQ-NFR-001 可用性・信頼性\|REQ-NFR-001]] |
| `TEST-ST-010` | [[01_software_structure_design#2.7 MOD-DOC-001 設計図書規約・構文検査モジュール\|MOD-DOC-001]] | docs配下の設計図書群が配置されている | verify_doc_syntax.pyおよびverify_rtm.pyを実行する | 規約対象全図書で違反0件、RTM断絶0件で終了コード0となる | [[01_requirements_specification#4.7 REQ-NFR-007 設計図書の記述一貫性・追跡性\|REQ-NFR-007]] |
| `TEST-ST-011` | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール\|MOD-AUT-001]] | 日報テンプレート（tpl_96）と週報テンプレート（tpl_97）およびスケジュール設定が配置されている | 1日3回（07:30/11:50/18:00）の日報生成と水曜16:00の週報生成を実行する | メンテナー向け日報3枠およびプロジェクトとりまとめ向け週報（課題・解決・結果・新たな宿題と期限）が韓国語混入0件で生成される | [[01_requirements_specification#3.11 REQ-FNC-011 24H365D自律開発オーケストレーション・階層別定期レポート生成機能\|REQ-FNC-011-AC02]] |
| `TEST-ST-012` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | 中見出しスライドおよび章別目次スライドを含むデッキが準備されている | Dockerコンテナ内でMarpビルド・テスト検証を実行する | 中見出しスライドが正常描画され、目次に中見出しの章タイトルのみが抽出表示される | [[01_requirements_specification#3.12 REQ-FNC-012 中見出し（セクションディバイダー）スライド生成・章別目次機能\|REQ-FNC-012-AC04]] |
| `TEST-ST-013` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | 中見出しスライド（4パターン全て）およびショウケースデッキ（4:3比率）が準備されている | Dockerコンテナ内でHTML/PDFビルドを実行しDOMおよびCSSレンダリングを検証する | 通常ヘッダー非表示、章題名大見出し表示、フッター帯内への機密・著作権絶対配置、生Markdown露出0件、および4:3比率での正常出力が検証される | [[01_requirements_specification#3.12 REQ-FNC-012 中見出し（セクションディバイダー）スライド生成・章別目次機能\|REQ-FNC-012-AC05]] |
| `TEST-ST-014` | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール\|MOD-AUT-001]] | 複数の未対応Issue、状態ファイル、および取扱説明書スライド一式が準備されている | `runMasterOrchestratorDaemon`（または `autonomous_dev_loop.py run-daemon`）を実行し、複数Issueの連続消化および取扱説明書PDF出力を検証する | 各ステージが独立ワーカーで実行され、1件目の完了およびPRドラフト生成後に停止せず2件目のIssueへ自動遷移し、取扱説明書スライドPDFが正常出力される | [[01_requirements_specification#3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能\|REQ-FNC-013-AC03]] |
| `TEST-ST-015` | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール\|MOD-AUT-001]] | `autonomous_config.json` に実サブプロセスを起動する `worker_commands`（`stage_a`, `stage_b`）および `dod_commands` が設定されている | 本番モード（`allow_builtin_fallback=False`）で `runMasterOrchestratorDaemon` および `run_configured_dod_commands` を実行する | 外部ワーカーサブプロセスが引数展開されて起動し、Stage A生成PBIの自動探索・独立審査・Stage B実行・DoD検証コマンド順次実行を経てPRドラフトが生成され、DoD失敗時は `DOD_FAILED_SKIPPED` となる | [[01_requirements_specification#3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能\|REQ-FNC-013-AC06]] |
| `TEST-ST-016` | [[01_software_structure_design#2.7 MOD-DOC-001 設計図書規約・構文検査モジュール\|MOD-DOC-001]] | Antigravityプラグイン構成、`.mcp.json`、および設計図書一式が配置されている | `verify_antigravity_configs`（`${env:...}` 罠検査を含む）および `verify_rtm.py` をDocker内で実行する | 実リポジトリでエラー0件かつ終了コード0となり、意図的な `${env:...}` 罠を含む一時構成では `[AGY-PLUGIN-ENV]` が検出されること | [[01_requirements_specification#4.5 REQ-NFR-005 セキュリティ・プライバシー\|REQ-NFR-005]] |
| `TEST-ST-017` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | `scripts/autonomous_config.json`、`PBI-025`、および設計図書・スキル・ルール一式が配置されている | `dod_commands` の不変性、`evaluate_stage_a_to_b_gate` の自己承認拒否（`ERR-VAL-005`）と独立審査合格（`PASS`）、および `verify_rtm.py` をDocker内で実行する | 24H365Dの `dod_commands` が現状不変であり、自己承認は `REJECT`、独立審査は `PASS` となり、RTM断絶0件・構文違反0件で終了コード0となること | [[01_requirements_specification#4.8 REQ-NFR-008 マルチエージェント相互牽制・生成と検証の分離統制\|REQ-NFR-008]] |
| `TEST-ST-018` | [[01_software_structure_design#2.1 MOD-SRV-001 MCPサービスモジュール\|MOD-SRV-001]] | `.agents/skills/marp-slides/examples/sample_deck_payload.json` が配置されている | JSON構文、各スライドのQ&A連鎖展開順序、およびMCPサーバーのMarp Markdown生成処理との互換性を検証する | 冒頭スライドの全体結論から後続スライド（Why / What / Why This Option / How & Impact）の各 `claim` までが聴衆の疑問と回答の連鎖として構成され、スキーマエラー0件でMarp Markdownが正常生成される | [[01_requirements_specification#3.7 REQ-FNC-007 AI協調プロンプト資産\|REQ-FNC-007-AC03]] |
| `TEST-ST-019` | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール\|MOD-AUT-002]] | `gui/` 配下のSPA資産、`docker-compose.yml`、`scripts/autonomous_config.json`、`tpl_97_weekly_report.md`、および運用取扱説明書スライド一式が配置されている | Liquid Glass CSS・SIL OFL 1.1商用利用可能日本語フォント（`IBM Plex Sans JP`・`IBM Plex Mono`）、4画面（`SCR-008`〜`SCR-011`）、ホスト絶対パス/PIIゼロ、既定単一リポジトリ後方互換性、およびDocker起動定義を検査する | 画面資産・Docker定義・設定・取扱説明書が要件を満たし、商用制限フォントおよびホスト絶対パス・異文字混入が0件であること | [[01_requirements_specification#4.9 REQ-NFR-009 GUI運用監視セキュリティ・隔離境界統制・商用OSS適合性\|REQ-NFR-009]] |
| `TEST-ST-020` | [[01_software_structure_design#2.9 MOD-AUT-002 24H365D自律開発運用GUI監視・環境隔離監視モジュール\|MOD-AUT-002]] | `gui/manifest.json`、`gui/icons/`、`SCR-012` SPA資産、OS別ランチャー・ショートカット生成スクリプト、`dev.ps1` / `dev.sh`、および運用取扱説明書スライド一式が配置されている | Web App Manifest構文・アイコン資産実在、`SCR-012` HTML/JS要素・`dev.ps1`/`dev.sh` の `gui-app`・`install-shortcut` 定義、全追加ファイルのホスト絶対パス・PII・ハングル0件、および取扱説明書スライドへの反映を検証する | PWA Manifestとアイコン・`SCR-012`・OS別ランチャー・`dev.ps1`/`dev.sh`・取扱説明書がすべて整合し、セキュリティ禁止事項混入が0件であること | [[01_requirements_specification#3.15 REQ-FNC-015 監視GUIデスクトップアプリ風ワンクリック起動およびGUIからのデーモン起動・終了制御機能\|REQ-FNC-015-AC01]] |
| `TEST-ST-021` | [[01_software_structure_design#2.6 MOD-SKL-001 GitHub運用支援スキル体系\|MOD-SKL-001]] | 8つの統制・ガイド文書（`AGENTS.md`, `GEMINI.md`, `ipa-process-gate.md`, `ipa-pbi-orchestrator`, `github-workflows`, `CONTRIBUTING.md`, `IPA_FRAMEWORK_SETUP.md`, `02_coding_standards.md`）および `scripts/autonomous_daemon.py` / `autonomous_config.json` が配置されている | `test_governance_docs_daemon_sync_and_security_compliance` を実行し、`AGENTS.md`/`GEMINI.md` 一致、24,000バイト上限、全7区分記号・`N/A` 明記、24H365D DoD不変・ワーカープロンプト整合、およびQ-09違反0件を検証する | 全対象文書・デーモンプロンプトに7区分コミット規格が矛盾なく反映され、24KB上限および `dod_commands` 不変が維持され、ホスト絶対パス・ハングル混入が0件であること | [[01_requirements_specification#3.9 REQ-FNC-009 業界標準GitHub運用・エージェント支援機能\|REQ-FNC-009-AC04]] |
| `TEST-ST-022` | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール\|MOD-AUT-001]] | 実リポジトリ全PBI（`PBI-001`〜`PBI-030`）、`tpl_98_pbi_template.md`、過去の別Issue用 `done/PBI-024` を含む一時Gitリポジトリ、および空Stage Bワーカーが準備されている | 実リポジトリ全PBIとテンプレートの `related_issue_numbers` および `> 関連 GitHub Issue:` 引用ブロック整備検証、本番モードIssue #24実行による衝突回避・空完了遮断、および `verify_stage_b_completion` を実行する | 全PBIとテンプレートが `frontmatter` 定義と `> 関連 GitHub Issue:` 引用ブロックを持ち、`PBI-024` との誤レジュームなしに新規連番採番され、空完了および成果物差分0件がPR非生成・`DOD_FAILED_SKIPPED` で遮断されること | [[01_requirements_specification#3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能\|REQ-FNC-013-AC07]] |
| `TEST-ST-023` | [[01_software_structure_design#2.8 MOD-AUT-001 24H365D自律開発統制・レポーティングモジュール\|MOD-AUT-001]] | `docker-compose.yml` と `docker` 検出モックを含む一時リポジトリ、および実GUIフロントエンド資産（`gui/index.html`, `gui/app.js`）が準備されている | ホスト起動模擬下で `execute_master_daemon_cycle` の `dod` ステージチェックポイント記録とGUI検査を実行し、フロントエンド警告バナー分岐およびQ-09準拠を検証する | `dod` セッションに `env_type: "local-vm"` と `pid` が記録されてブリッジ変数未設定下でも第2層が `OK` となり、`gui/index.html` と `gui/app.js` に実隔離状態連動バナー分岐が備わりハングル混入が0件であること | [[01_requirements_specification#3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能\|REQ-FNC-014-AC08]] |

# 3 実行手順

## 3.1 実行コマンド
```bash
# 1. 単体テスト実行 (DOC-TST-001)
docker compose run --rm app python3 -m unittest discover -s tests -p "test_*.py"

# 2. 構文検査器実行
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py

# 3. 要件追跡マトリクス検証
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py

# 4. TypeScriptビルドおよびPDF出力
docker compose run --rm app npm run build
docker compose run --rm app npm run build:pdf
```
