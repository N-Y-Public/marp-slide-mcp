---
id: DOC-REQ-001
title: 要件定義書
doc_type: requirements
version: 1.59.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - requirements
  - functional-requirements
  - non-functional-requirements
  - ipa
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」における業務要件、機能要件、非機能要件、および制約事項を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- プロジェクト憲章および全体スコープ: [[01_project_charter#1 本書の位置づけ|プロジェクト憲章]]
- システム方式およびアーキテクチャ: [[01_system_architecture#1 本書の位置づけ|システム方式設計書]]
- 機能の振る舞いおよび業務フロー: [[02_functional_specification#1 本書の位置づけ|機能仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編および旧要件テンプレート統合 |
| 1.1.0 | 2026-11-07 | PBI-019 | 24H365D自律開発および日報・週報テンプレート生成要件（REQ-BIZ-004, REQ-FNC-011, REQ-NFR-008）の追加 |
| 1.2.0 | 2026-11-08 | PBI-020 | 中見出し（セクションディバイダー）スライド生成および章別目次要件（REQ-FNC-012）の追加 |
| 1.3.0 | 2026-11-08 | PBI-021 | 中見出しスライドの表示位置・機密表示配置・リンクHTML化・4:3比率適用の品質是正要件の追加 |
| 1.4.0 | 2026-11-09 | PBI-022 | 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤要件（REQ-FNC-013）の追加 |
| 1.5.0 | 2026-11-10 | PBI-023 | 汎用CLIエージェントプロバイダ配線および未導入・実行失敗時フェイルファスト統制（REQ-FNC-013-AC06）の追加 |
| 1.6.0 | 2026-11-26 | PBI-024 | Antigravityプラグイン形式およびClaude Code互換Docker MCP構成の受入基準（REQ-FNC-008-AC02, REQ-FNC-008-AC03）の追加 |
| 1.7.0 | 2026-11-27 | PBI-025 | 手動開発依頼時の独立セッション補助レビューおよびStage A人間承認ゲート強制（REQ-FNC-009-AC03）の追加 |
| 1.8.0 | 2026-11-29 | PBI-026 | AI協調プロンプト資産への聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立て構成要件（REQ-FNC-007-AC02, REQ-FNC-007-AC03）の追加 |
| 1.9.0 | 2026-11-29 | PBI-027 | 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視要件（REQ-FNC-014, REQ-NFR-009）の追加（Approved） |
| 1.10.0 | 2026-11-30 | PBI-027 | フルHD常時表示コックピット＋オンデマンドドロワーUXへの受入基準（REQ-FNC-014-AC01）精査反映（Approved） |
| 1.11.0 | 2026-11-30 | PBI-027 | Apple/Linear風ミニマル計器盤カンバン（3信号計器＋4列カンバン＋最大3行カード）への受入基準精査反映（Approved） |
| 1.12.0 | 2026-12-01 | PBI-027 | `REQ-NFR-009` への商用利用可能フォントライセンス（`SIL OFL 1.1`）明記（Approved） |
| 1.13.0 | 2026-12-02 | PBI-028 | 監視GUIデスクトップアプリ風ワンクリック起動およびGUIからのデーモン起動・終了制御要件（REQ-FNC-015）追加およびREQ-NFR-009拡充（Approved） |
| 1.14.0 | 2026-12-03 | PBI-029 | 生成AI運用時の7区分コミットタイミング・コミットメッセージ規約およびcommit-msgフック検証要件（REQ-FNC-009-AC04〜AC06）の追加（Approved） |
| 1.15.0 | 2026-12-04 | PBI-030 | 24H365Dデーモンの既存PBI番号衝突による空完了防止（REQ-FNC-013-AC07）およびGUIカンバン作業中リアルタイム可視化（REQ-FNC-014-AC07）の追加（Approved） |
| 1.16.0 | 2026-12-05 | PBI-031 | host-hybridモードactive_sessionsおよびDocker委譲dodの正当評価と自動隔離・監査証跡ログ三者整合要件（REQ-FNC-014-AC08）の追加（Approved） |
| 1.17.0 | 2026-12-05 | PBI-032 | CLIエージェントプロバイダ別worker_commands正本化・トップレベル上書き同期ズレ防止要件（REQ-FNC-013-AC08）の追加（Approved） |
| 1.18.0 | 2026-12-05 | PBI-033 | デーモン実行時生成物（daemon_state.json・.tmp_*.json・pr_drafts/*.md）のGit非汚染化、状態ファイル不在時初期化、および設定パス解決統一要件（REQ-FNC-013-AC09）の追加（Approved） |
| 1.19.0 | 2026-12-06 | PBI-041 | 日報・週報指示スキャンのテンプレート例示・プレースホルダ除外要件（REQ-FNC-013-AC10）およびGUIレポート要対応判定の引用除外・確定仮定ID基準化要件（REQ-FNC-014-AC09）の追加（Approved） |
| 1.20.0 | 2026-12-07 | PBI-042 | Windows原子的JSON書込・読込リトライ耐性（REQ-FNC-013-AC11）、環境変数非依存host-hybrid実効ポリシー解決（REQ-FNC-014-AC10）、および常駐GUIサーバー鮮度検知・停止再起動制御要件（REQ-FNC-015-AC07）の追加（Approved） |
| 1.21.0 | 2026-12-07 | PBI-043 | CLIエージェントプロバイダ別AIモデル・思考レベルカタログ定義とワーカーCLI伝播（REQ-FNC-013-AC12）、監視設定・カンバン表示拡張（REQ-FNC-014-AC11）、およびGUI起動設定のモデル・思考レベル選択制御要件（REQ-FNC-015-AC08）の追加（Approved） |
| 1.22.0 | 2026-12-07 | PBI-044 | MCPサーバー（src/index.ts）におけるfileId・filenamePrefix・markdownPathのパストラバーサル検証および許可ディレクトリ境界検査要件（REQ-FNC-006-AC03, REQ-NFR-005拡充）の追加（Approved） |
| 1.23.0 | 2026-12-07 | PBI-045 | 自律開発周辺スクリプト群（GUI・プロセス管理・レポート生成・デーモン）の設定パス安全解決統一・レポート出力先参照統一・相対repo_root正規化比較要件（REQ-FNC-013-AC13, REQ-FNC-014-AC12）の追加（Approved） |
| 1.24.0 | 2026-12-08 | PBI-046 | 24H365D運用監視GUI生データリアルタイム監視・7軸真実性検証機能要件（REQ-FNC-016）の追加およびREQ-NFR-009への完全読み取り専用プローブ・マスク済み永続生ログ統制追記（Approved） |
| 1.25.0 | 2026-12-08 | PBI-047 | 複数Worktree環境でのDocker Compose既定アドレスプール枯渇防止（`network_mode: bridge`統一・`prune-networks`整理補助）要件（REQ-FNC-008-AC04, REQ-FNC-013-AC14, REQ-NFR-006拡充）の追加（Approved） |
| 1.26.0 | 2026-12-09 | PBI-048 | デーモン起動時・サイクル開始時の終了済みPID孤立セッションおよびin_progress_issues自動回収要件（REQ-FNC-013-AC15追加・REQ-NFR-001拡充）の追加（Approved） |
| 1.27.0 | 2026-12-09 | PBI-049 | 監視GUIカンバン「完了・PR」レーンのGitHub Closed Issue・関連Open/Merged PR基準統一、オフライン安全フォールバック、およびフロント完了表記整合要件（REQ-FNC-014-AC13）の追加（Approved） |
| 1.28.0 | 2026-12-09 | PBI-050 | PBI・PR本文・Issue完了コメント・日報・週報への管理職向け平易「解説」章（4項目）必須化、テンプレート整備、および3系統検査器拡張要件（REQ-FNC-009-AC07, REQ-FNC-010-AC03, REQ-FNC-011-AC05, REQ-FNC-013-AC16）の追加（Approved） |
| 1.29.0 | 2026-12-10 | PBI-051 | 独立レビュー判定基準4区分（MUST/HUMAN-CHECK/SHOULD/NITS）の明確化、多観点チェックリスト正本テンプレート（`tpl_94_independent_review.md`）新設、および24H365Dデーモン独立AIレビュー併用要件（REQ-FNC-009-AC08, REQ-FNC-011-AC06, REQ-FNC-013-AC17, REQ-NFR-008拡充）の追加（Approved） |
| 1.30.0 | 2026-12-13 | PBI-052 | Stage B最終段階の独立セッション品質レビューゲート（7観点・4区分・`done/` 移動の後置・Stage B 専用審査ロール分離）要件（REQ-FNC-009-AC09, REQ-FNC-011-AC07, REQ-FNC-013-AC18, REQ-FNC-014-AC14, REQ-NFR-008拡充）の追加（Approved） |
| 1.31.0 | 2026-12-13 | PBI-053 | Stage BのV字モデル設計図書・テスト仕様書同時編集（`[B1-Req]`=総合、`[B2-Arch]`=結合、`[B3-Detail]`=単体、`[B5-Test]`=実装・実行・成績書）および `chore: N/A` 境界条件要件（REQ-FNC-009-AC10, REQ-FNC-013-AC19）の追加（Approved） |
| 1.32.0 | 2026-12-14 | PBI-054 | Stage A・Stage B工程別独立エージェント実行仕様、各工程間「成果報告・作業依頼書」テンプレート群（`tpl_87`〜`tpl_93`）、および `docs/reports/handoff/PBI-xxx/`（`.gitignore` 対象）運用・検証要件（REQ-FNC-009-AC11）の追加（Approved） |
| 1.33.0 | 2026-12-14 | PBI-055 | Stage A・Stage B工程別エージェント選択（`stage_agents`）・ローカルLLMハーネス（`hermes`/`pi` CLIおよび `llama-server` OpenAI互換HTTP直接呼び出し）・推奨ハイブリッドプリセット・GUI動的設定要件（REQ-FNC-013-AC20, REQ-FNC-014-AC15）の追加（Approved） |
| 1.34.0 | 2026-12-15 | PBI-058 | 工程分割ハイブリッドリレー実行パイプライン・成果報告/作業依頼書自動受け渡し検証・B5自己デバッグ反復＆条件付きクラウドエスカレーション・二層Docker隔離整合要件（REQ-FNC-013-AC21, REQ-FNC-013-AC22, REQ-FNC-014-AC16）の追加（Approved） |
| 1.35.0 | 2026-12-16 | PBI-056 | GUIサーバー初期設定（`load_gui_config` 等）における旧ハードコード既定モデル名 `"Gemini 3.8"` の廃止と現行プロバイダカタログ既定モデル動的解決・安全フォールバック要件（REQ-FNC-014-AC17）の追加（Approved） |
| 1.36.0 | 2026-12-16 | PBI-060 | 24H365Dデーモンのローカル完結Stacked Branch連鎖管理・`local_stack[]` 台帳永続化・失敗時非昇格隔離ロールバック要件（REQ-FNC-013-AC23, REQ-FNC-013-AC24）の追加およびREQ-NFR-005拡充（Approved） |
| 1.37.0 | 2026-12-17 | PBI-061 | Issue完了コメントテンプレート要素拡充・オーナー専用最下層スタックローカルSquashマージ＆main公開・上位自動Restack要件（REQ-FNC-013-AC25〜AC27）の追加およびREQ-NFR-005拡充（Approved） |
| 1.38.0 | 2026-12-18 | PBI-062 | 日報テンプレートおよびレポート生成へのローカルスタック順一覧・`git diff` 差分サマリー・`HUMAN-CHECK` 統合計上・非同期スタック操作ディレクティブ冪等連携要件（REQ-FNC-011-AC08, REQ-FNC-013-AC28, REQ-FNC-014-AC18）の追加およびREQ-NFR-005拡充（Approved） |
| 1.39.0 | 2026-12-19 | PBI-063 | GUIからの並行数・`branch_strategy`変更対応、唯一の変更口ファイル（`scripts/autonomous_config.json`）更新一本化、`SCR-012`重複入力廃止、リポジトリ単位制約および全有効リポジトリ合算物理リソース上限（`1〜10`）要件（REQ-FNC-013-AC29, REQ-FNC-014-AC19, REQ-FNC-015-AC09）の追加（Approved） |
| 1.40.0 | 2026-12-19 | PBI-064 | 24H365D監視GUI（`SCR-008` カンバン・`SCR-009` 日報ドロワー）でのローカルスタック階層可視化・マスク済みDiff確認・非汚染完了コメントプレビュー・最下層限定Squash反映・`HUMAN-CHECK`解消・差し戻し/破棄・手動Restack要件（REQ-FNC-013-AC30, REQ-FNC-014-AC20）およびREQ-NFR-009拡充の追加（Approved） |
| 1.41.0 | 2026-12-19 | PBI-065 | プロセス生存管理（`daemon.pid.json` と `active_sessions[].pid`）のSSOT統一、CLI直接起動時のPIDロック登録・GUI可視化・二重起動 `ERR-VAL-007` 防止、および自動/手動隔離時の親デーモン本体誤殺完全防止要件（REQ-FNC-013-AC31, REQ-FNC-014-AC21, REQ-FNC-015-AC10）の追加およびREQ-NFR-001拡充（Approved） |
| 1.42.0 | 2026-12-19 | PBI-066 | GUI（`SCR-012`）/起動APIからの `agent_provider`・`model_name`・`thinking_level` 上書き受付廃止による `stage_agents` SSOT保護、実使用プロバイダ集合統合プリフライト判定、`split` 本番経路の事前解決 `worker_cmd_template` 上書き防止、および環境変数・`repo_id` 解決整合要件（REQ-FNC-013-AC32, REQ-FNC-015-AC11）の追加（Approved） |
| 1.43.0 | 2026-12-20 | PBI-067 | 日報・週報スロット衝突（水曜16:00付随夕刊 vs 18:00定時夕刊）の単一正規キー統合・既返答ファイル保護・`also_emit_daily_report` 尊重、および `slot` キー・未記入マーカー・返答検出のSSOT統一要件（REQ-FNC-013-AC33, REQ-FNC-014-AC22）の追加（Approved） |
| 1.44.0 | 2026-12-21 | PBI-070 | `scripts/autonomous_config.json` の `daemon.*` 重複6キー廃止・Fail-Fast `[ERR-VAL-006]` 拒否、共通SSOT設定解決窓口、マルチリポジトリGUI横断監視・集計、API契約完全SSOT化、`gui_server.{host,port,allowed_origins}` 統一、8プロバイダ集合単一導出、および `run-daemon --no-sync-origin-main` パリティ要件（REQ-FNC-013-AC35, REQ-FNC-014-AC24, REQ-FNC-015-AC13）の追加（Approved） |
| 1.45.0 | 2026-12-21 | PBI-072 | 環境区分（`env_type`/`env_policy`）の3値SSOT統一・非正規値Fail-Fast拒否・`execution_mode`分離・`env_policy`偽装/監視側上書き撤廃（`env_type="unknown"`・`docker_isolation` `ESCAPE_DETECTED`・`by_env_type.unknown`）・`GET /api/v1/environments?env=`検証、および生テレメトリ検証 `CHK-03` の `stage_agents`・全プロバイダCLIテンプレート/`local-llm`/`llama-server` 正本照合化要件（REQ-FNC-013-AC36, REQ-FNC-014-AC25, REQ-FNC-015-AC14）の追加（Approved） |
| 1.46.0 | 2026-12-22 | PBI-073 | 工程分割リレーのハンドオフ文書生成における固定ダミー値・偽 `PASS` 値・定型完了文言・未知キー穴埋め撤廃、検証先行（ディレクトリ非作成）Fail-Fast、実 Git/DoD/PBI 証跡引き渡し、`UNFILLED_MARKER_TOKEN`（`【未記入】`）検証、`Stage-B-Review` 不合格隔離、および CLI オプション・テスト成績書 4 行正本・スキル/ルール/テンプレートの SSOT 統一要件（REQ-FNC-013-AC37）の追加（Approved） |
| 1.47.0 | 2026-12-22 | PBI-074 | ID正規表現・Q-09衛生検査・禁止曖昧語動的読込・PBI/AC検証・Stage B完了レジューム判定の単一正本モジュール（`validation_rules_ssot.py`）SSOT統合、過去完了PBI（`PBI-002`〜`PBI-049`）経過措置撤廃・全件解説章付与、および残存 `PBI` 3桁固定箇所統一要件（`REQ-FNC-010-AC03` 更新、`REQ-FNC-010-AC04`、`REQ-FNC-013-AC38` 追加）（Approved） |
| 1.48.0 | 2026-12-22 | PBI-076 | GitHub Open Issue 突合による外部クローズ済み進行中 Issue 自動解放・並行上限デッドロック防止（`REQ-FNC-013-AC39`）および GUI 表示・KPI・キャッシュ保護整合要件（`REQ-FNC-014-AC26`）の追加（Approved） |
| 1.49.0 | 2026-12-22 | PBI-078 | マルチリポジトリ状態ファイル分離のSSOT強制（`repo_id`重複禁止・全エントリ`state_file_path`必須/一意性強制・黙認補完/黙認重複排除廃止・`HC-76-02`暫定横断防御撤廃）要件（`REQ-FNC-013-AC40`, `REQ-FNC-014-AC27`）の追加（Approved） |
| 1.50.0 | 2026-12-23 | PBI-079 | 二次設定読込の黙認補完撤廃・ルート自身パス（`"."`/`"./"`/`".\\"`/`"docs/.."`/`"docs\\.."`）拒否・REST/SSE HTTP `403` 判定共通化・未使用廃止キー `repositories_state` 撤廃要件（`REQ-FNC-013-AC41`, `REQ-FNC-014-AC28`）の追加（Approved） |
| 1.51.0 | 2026-12-25 | PBI-081 | 24H365D運用監視GUIの孤立セッション一括クリーンアップ・進行中Issueロック解除・環境/概要スタール可視化要件（`REQ-FNC-014-AC29`、`HC-81-01`案A/`HC-81-02`案B/`HC-81-03`案A確定）の追加（Approved） |
| 1.52.0 | 2026-12-28 | PBI-083 | 単体テスト実行時の生データ監視ログ汚染防止・抑止/実リポジトリ既定パス保護・安全な初期化導線・URLデコード後認証判定統一要件（`REQ-FNC-016-AC07`〜`AC10`, `REQ-NFR-009`、`HC-51-01`〜`03` 全案A・`NITS-2`確定）の追加（Approved） |
| 1.53.0 | 2026-12-29 | PBI-085 | 画面仕様書の静的SVGワイヤーフレーム・画面別直接遷移図・テンプレート駆動双方向検査・実GUIドリフト防止クロスチェック要件（`REQ-NFR-007` 差分、`HC-085-01`〜`03` 全案A確定）の追加（Approved） |
| 1.54.0 | 2026-12-29 | PBI-086 | 画面仕様書構文検査器の完全SSOT化（`03_documentation_standard.md` 静的SVG禁止要素9種表のFail-Closed動的読込）、テンプレート自己検証、遷移図宣言・フェンス境界検証と二次ノイズ抑止、SVG致命エラー時の部品ID比較抑止、JS字句走査後の `openDrawer` 一本化要件（`REQ-NFR-007` 差分、`HC-86-01`/`HC-86-02` 案A確定）の追加（Approved） |
| 1.55.0 | 2026-12-29 | PBI-088 | 全対象設計図書・図書雛形（`doc_standard:` 保有37件）および運用テンプレート（`tpl_87`〜`tpl_98` の12件）におけるMarkdown見出し直後の厳密な空行1行必須化（0行・2行以上禁止、EOF・コードブロック・Frontmatter除外）と `[HDG-BLANKLINE]` 自動検査要件（`REQ-NFR-007` 差分、`HC-088-01` 案A-2・`HC-088-02` 案B確定）の追加（Approved） |
| 1.56.0 | 2026-12-29 | PBI-089 | PBI配置パス動的解決SSOT化・固定参照AST禁止、`done/` 事前受理/無言 `None`/冪等レジューム後方互換廃止、`[B6-RTM]` 終端・`Stage-B-Review-SHA` トレーラー・差し戻し再審査ゲートおよび本番 `local_stacked` 時レビュー無効化拒否要件（`REQ-FNC-009-AC12`、`HC-89-01`〜`03` 全案A確定、`SHOULD-4` Issue #98 切り出し）の追加（Approved） |
| 1.57.0 | 2026-12-30 | PBI-090 | Linux ARM64（aarch64）対応・apt版Chromium単一SSOT化・非推奨環境変数および旧キャッシュ固定走査廃止・明示指定無効時即時 `[ERR-ENV-004]` Fail-Closed・遅延評価・環境別 `npm ci` 制約要件（`REQ-NFR-001`, `REQ-NFR-006`, `REQ-CON-001` 差分、`HC-100-01` 案B・`HC-100-02` 案1・`HC-100-03` 案1・`HC-100-04` 案2確定）の追加（Approved） |
| 1.58.0 | 2026-12-30 | PBI-094 | Oracle Cloud Always Free（Ampere A1）24時間運用基盤・案A-Unified統一・資格情報分離・`fcntl.flock`単一ロック・例外時`try ... finally`解放（`#54`/`#91`/`#92`統合）・GUI fail-closed/`fetch` SSE/終了コード42再起動・`MARP_HARNESS_STATE_DIR`＋`age`暗号化バックアップ・運用Runbook要件（`REQ-FNC-013-AC42`〜`AC44`, `REQ-FNC-014-AC30`〜`AC31`, `REQ-NFR-001`, `REQ-NFR-005`, `REQ-NFR-006`, `REQ-NFR-009`差分）の追加（Approved） |
| 1.59.0 | 2026-12-31 | PBI-095 | Mistral Vibe CLIプロバイダ（`mistral-vibe`）9件目正式追加、`mistral-5-flash`/`mistral-5-nano`/`""`＋思考レベル`default`/`low`/`high`/`max`限定検証、`token_map`/`gui/app.js`固定8件/`--agent-provider`ヘルプのSSOT単一導出、`--prompt-file`一時ファイル安全引き渡し・`<prompt_file>`監査マスク、終了コード`0/1/2/3/4`・JSON抽出・プリフライト認証注意・Preview/`#1993`注意文書化要件（`REQ-FNC-013-AC45`, `REQ-FNC-014-AC32`、`HC-97-01`案A・`HC-97-02`案A・`HC-97-03`案B［#106］・`HC-97-04`案A［#105］確定）の追加（Approved） |

# 2 業務要件

## 2.1 REQ-BIZ-001 資料作成体裁調整の効率化

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 現状の課題 | スライド作成において配置や余白の調整に作業時間の50%以上が費やされている |
| 達成すべき業務像 | Markdown記法と自律リサイズにより手動レイアウト調整工数を削減する |

## 2.2 REQ-BIZ-002 仕様成果物の整合管理

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 現状の課題 | 要件からコードやテストまでの追跡が手作業であり、変更時の影響漏れが発生する |
| 達成すべき業務像 | 要件追跡マトリクス（RTM）の自動検証により断絶0件を維持する |

## 2.3 REQ-BIZ-003 AI生成物の品質統制

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 現状の課題 | 単発指示では組織標準のデザイン品質や規約が担保されない |
| 達成すべき業務像 | MCPツール経由の構造化データ連携により安定した出力を得る |

## 2.4 REQ-BIZ-004 24H365D非同期自律開発と階層別レポーティング

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 現状の課題 | メンテナーがIssueごとに優先度判断と着手指示を同期的に出す必要があり、不在時間帯に開発が停止する |
| 達成すべき業務像 | 複数AIエージェントが役割分担して自律的にIssueを消化し、メンテナー向け日報（1日3回）およびプロジェクトとりまとめ向け週報（週1回）で非同期統制を行う |

# 3 機能要件

## 3.1 REQ-FNC-001 ビジネス標準テーマ提供機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 見出しアンカー駆動によるビジネスレイアウト（表紙・通常スライド）の提供 |
| 優先度 | Must |

### 3.1.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-001-AC01` | 見出し記法（`#`〜`######`）を持つMarkdown | テーマを適用してレンダリング | 見出し自体は非表示となり、直後要素が各役割の位置に配置されること |
| `REQ-FNC-001-AC02` | 表紙メタ情報を持つスライド | 描画を実行 | タイトル、サブタイトル、図書番号、所属、作成日、バナーが整列配置されること |
| `REQ-FNC-001-AC03` | 出力されたPDFファイル | Adobe Acrobat Readerで開く | 全面グラデーションや禁止マスクが存在せず白飛びなしで表示されること |
| `REQ-FNC-001-AC04` | 任意のスライドデッキ | PDFを出力 | スライド枚数とPDF総ページ数が一致し末尾白紙ページが出力されないこと |

## 3.2 REQ-FNC-002 自律的要素リサイズ機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 表、コード、Mermaid図、画像のはみ出し防止自動縮小および10段階統一数字クラス群 |
| 優先度 | Must |

### 3.2.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-002-AC01` | 行数の多い表 | レンダリングを実行 | 表が画面下端からはみ出さず自動縮小されること |
| `REQ-FNC-002-AC02` | スライド内要素（表、本文、Mermaid、画像、コード） | 統一数字クラス（`table-1`〜`10` 等）を指定 | 1から10まで10段階で滑らかに縮小されること |
| `REQ-FNC-002-AC03` | 既存クラス（`table-sm`, `dense` 等）を指定 | レンダリングを実行 | 既存と同等のスタイルが適用され後方互換性が維持されること |

## 3.3 REQ-FNC-003 構造化レイアウトクラス群

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 2段組、画像並列（2〜4枚）、会話タイムライン、ワイドコンテンツのレイアウト提供 |
| 優先度 | Must |

### 3.3.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-003-AC01` | `columns-2` クラスを指定した箇条書き | レンダリングを実行 | 左右2列に均等分割配置されること |
| `REQ-FNC-003-AC02` | `images-2`〜`4` クラスを指定した画像群 | レンダリングを実行 | 横並びグリッドに整列し画像直下に太字キャプションが配置されること |
| `REQ-FNC-003-AC03` | `conversation-content` クラスを指定 | レンダリングを実行 | アイコンと吹き出しのタイムライン形式で表示されること |

## 3.4 REQ-FNC-004 目次完全自動生成機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | スライドタイトルを自動抽出し、ページ番号とリンクを生成するエンジン拡張 |
| 優先度 | Must |

### 3.4.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-004-AC01` | `toc` クラスを持つスライド | ビルドを実行 | 通常スライドの見出し一覧とページ番号リンクが自動生成されること |
| `REQ-FNC-004-AC02` | 13項目以上のスライドタイトル | ビルドを実行 | 目次スライドが12項目ごとに独立ページへ自動分割生成されること |
| `REQ-FNC-004-AC03` | 長文のタイトル項目 | 目次をレンダリング | 省略記号で見切れずに折り返されドットリーダー線と整列すること |

## 3.5 REQ-FNC-005 ネイティブPPTX変換機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | DOM解析とPptxGenJSによる編集可能PowerPointオブジェクトへの出力 |
| 優先度 | Must |

### 3.5.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-005-AC01` | Marp Markdownファイル | PPTX変換スクリプトを実行 | PowerPoint上でテキストや図形を個別選択・編集可能な `.pptx` が生成されること |
| `REQ-FNC-005-AC02` | 変換処理の完了時 | ファイルシステムを確認 | 中間生成された一時HTMLファイルが削除されていること |
| `REQ-FNC-005-AC03` | 数式ブロックを含むスライド | PPTX変換を実行 | 画像ではなくネイティブOMML数式オブジェクトとして変換されること |
| `REQ-FNC-005-AC04` | 表、Mermaid図、会話レイアウト、2段組 | PPTX変換を実行 | 重なりや崩れなく対応するネイティブ要素またはベクター描画として配置されること |

## 3.6 REQ-FNC-006 MCPサーバー連携機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-003` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | AIエージェントからスライド作成・編集・出力を実行するMCPツール群 |
| 優先度 | Must |

### 3.6.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-006-AC01` | JSON-RPC Stdio接続 | `generate_slide_deck` を呼出 | 指定された構造のMarkdownおよびPDFが正常に出力されること |
| `REQ-FNC-006-AC02` | 既存のスライドデッキ | `update_slide` や `insert_slide` を呼出 | 指定ページの内容が更新され整合性が保たれること |
| `REQ-FNC-006-AC03` | MCPサーバー本体（`src/index.ts`）の全8ツールおよび `saveDeckAndRebuild` / `loadDeck` が稼働している状態 | `filenamePrefix`・`fileId` へパストラバーサル文字や予約名、または `markdownPath` へ `ROOT_DIR` 外パス・シンボリックリンク脱出パス・非Markdown拡張子を指定 | 許可ディレクトリ外へのファイル操作および変換プロセス起動を行わず、ホスト絶対パスを含まない `ERR-VAL-001` で拒否され、既存の日本語スライドIDおよび `ROOT_DIR` 内正規Markdownパスとの互換性が維持されること |

## 3.7 REQ-FNC-007 AI協調プロンプト資産

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-003` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | ビジネス品質の1スライド1主張および聴衆疑問駆動型（全体結論起点SCQA展開・ページ間Q&A連鎖）ナラティブ章立てをAIに指示・実行させるプロンプトとスキルの提供 |
| 優先度 | Should |

### 3.7.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-007-AC01` | 提供されるプロンプトテンプレート | AIエージェントに入力 | 1スライド1主張の構造化スライド原稿が出力されること |
| `REQ-FNC-007-AC02` | `marp-slides` スキル定義（`SKILL.md`）、構成パターンリファレンス（`slide_patterns.md`）、およびプロンプトテンプレート（`mcp_slide_generator.md`）が配置された環境 | スライド構成手順およびページ間論理展開ルールを検査 | 冒頭で全体結論（Governing Thought）を提示し聴衆の大局的疑問（Why / What / How / Impact）に沿って章立てを展開するマクロ・ナラティブ規則と、前ページを聞いた聴衆に生じる疑問に対する回答を次ページの主張（`claim`）として連鎖させるミクロQ&A連鎖規則、および書き手目線（Bad例）対聴衆疑問駆動（Good例）の対比リファレンスが定義されていること |
| `REQ-FNC-007-AC03` | `marp-slides` スキルのサンプルスライドデッキ定義（`sample_deck_payload.json`） | JSON構文および各スライドの展開順序を検査 | 冒頭スライドの全体結論から後続スライドの各 `claim` までが聴衆の疑問と回答の連鎖（ナラティブフロー）として構成され、`generate_slide_deck` の入力スキーマに適合していること |

## 3.8 REQ-FNC-008 GitHub MCP連携・PAT分離機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-002` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | リポジトリ専用環境変数バインドおよび事前アカウント検証ゲートによる安全なGitHub連携 |
| 優先度 | Must |

### 3.8.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-008-AC01` | GitHub外部書き込み操作前 | アカウント検証ゲートを実行 | 認証アカウントが期待値と不一致のときは直ちに処理が中断されること |
| `REQ-FNC-008-AC02` | AntigravityおよびClaude Codeのプロジェクト構成 | ワークスペースMCP定義を検査 | `.agents/plugins/marp-slide-mcp-tools/` と `.mcp.json` の双方が `marp-slide-mcp` と `github-mcp-server` を `docker compose run --rm -T` で定義していること |
| `REQ-FNC-008-AC03` | ホスト環境変数 `GITHUB_PAT_MARP_SLIDE_MCP` 設定環境 | プラグインMCP構成を検証しDocker起動を実行 | `mcp_config.json` に `${env:...}` プレースホルダーが含まれず親環境変数を継承してコンテナへトークンが渡ること |
| `REQ-FNC-008-AC04` | 複数のGit Worktree環境で `docker-compose.yml` を用いて `app`・`github-mcp`・`autonomous-gui` を実行する構成 | `docker-compose.yml` のネットワーク定義および異なるプロジェクト名での `docker compose run --rm` 実行を検証 | 全3サービス（`app`, `github-mcp`, `autonomous-gui`）に `network_mode: bridge` が定義されてトップレベル `networks:` が存在せず、複数Worktreeからの連続実行でも新規ブリッジネットワークが作成されず既定アドレスプールを消費しないこと |

## 3.9 REQ-FNC-009 業界標準GitHub運用・エージェント支援機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-002` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | Issue Forms、PRテンプレート、2層分離規約、Worktreeブランチ自動是正および運用スキル |
| 優先度 | Must |

### 3.9.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-009-AC01` | 規約外ブランチ名でのタスク着手 | タスク開始時プロトコルを実行 | `git branch -m` により規約準拠ブランチ名へ自動是正されること |
| `REQ-FNC-009-AC02` | 機能要望Issueを作成 | Issue Formを使用 | WhoとWhyが個別項目として分離入力されること |
| `REQ-FNC-009-AC03` | 手動開発モードでのIssue作業依頼時（`autonomous_daemon.py` 経由以外） | Stage A（PBI起票）を完了 | 起票セッションと分離した独立セッションおよび `review-gate` による補助レビューを実施した上で人間へレビュー依頼を行い、人間の明示的許可を受領するまでStage B（Step 1〜5）へ移行せず停止すること |
| `REQ-FNC-009-AC04` | 生成AI運用時の統制文書・スキル・ガイド群 | 7区分コミットタイミングおよびメッセージ規約を検査 | 7区分記号（`[A-Plan]`, `[B1-Req]`, `[B2-Arch]`, `[B3-Detail]`, `[B4-Impl]`, `[B5-Test]`, `[B6-RTM]`）ごとの1フェーズ1コミット、`[{タイミング記号}]{性質記号}: {概要日本語}` 書式、および変更なし時の `chore: N/A {理由}` 空コミット規約が全対象文書で矛盾なく明文化されていること |
| `REQ-FNC-009-AC05` | `.githooks/commit-msg` および `.githooks/pre-commit` フック検証機構 | 規約適合・変更なし空コミット・除外対象・規格違反の各コミットを検査 | 規約準拠メッセージ・`N/A` 空コミット・除外対象（`Merge ` / `Revert `）・`SKIP_COMMIT_MSG_CHECK=1` が終了コード0で通過し、記号欠落・未定義記号・理由欠落の `N/A`・`chore` 以外の `N/A` が非ゼロ終了コードで遮断されること |
| `REQ-FNC-009-AC06` | Stage A修正時の追加コミット運用・Worktreeデタッチ・24H365D自律デーモン設定 | 関連文書・`scripts/autonomous_daemon.py`・`scripts/autonomous_config.json` を検査 | Stage A指摘修正時の追加コミット（`--amend` 禁止）・`[B6-RTM]` コミット後のWorktreeデタッチ・24H365Dワーカープロンプトへの同一規約適用が反映され、`AGENTS.md` と `GEMINI.md` が完全一致し `.agents/rules/ipa-process-gate.md` が24,000バイト以下であること |
| `REQ-FNC-009-AC07` | 対象5文書ひな型（`docs/templates/tpl_98_pbi_template.md`, `.github/pull_request_template.md`, `docs/templates/tpl_95_issue_completion_comment.md`, `docs/templates/tpl_96_daily_report.md`, `docs/templates/tpl_97_weekly_report.md`）およびスキル・ルール・ガイド文書群 | 5種文書の平易解説章規定および同期制約を検査 | 5種すべてのひな型と関連統制文書へ、管理職向け平易「解説」章（PBI・PR・日報・週報は `## 0. 解説`、Issue完了コメントは `## 1. 解説`）と統一4項目（`### 背景`, `### 作業内容`, `### 未対応時の影響・実害`, `### 実施による効果`）が定義され、`AGENTS.md` と `GEMINI.md` の完全一致および `.agents/rules/ipa-process-gate.md` の24,000バイト以下制約が維持されること |
| `REQ-FNC-009-AC08` | `.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/ipa-qa-engineer/SKILL.md`、`IPA_FRAMEWORK_SETUP.md`、`AGENTS.md`、`GEMINI.md`、および `docs/templates/tpl_94_independent_review.md` | 独立レビュー4区分判定基準と多観点チェックリストテンプレートを検査 | `MUST`（格下げ禁止・1件で無条件 `REJECT`）・`HUMAN-CHECK`（4点セット出力・手動人間確認と24H365D日報計上）・`SHOULD`（今回対応または新規PBI/Issue切り出しの二択必須）・`NITS`（対応不要）の定義とStage A→B 6観点・Stage B 7観点の根拠表必須（一言通過禁止）が整備され、`ipa-process-gate.md` が24,000バイト以下、`AGENTS.md` と `GEMINI.md` が完全一致であること |
| `REQ-FNC-009-AC09` | `.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/ipa-qa-engineer/SKILL.md`、`IPA_FRAMEWORK_SETUP.md`、`AGENTS.md`、`GEMINI.md`、`docs/templates/tpl_94_independent_review.md` | Stage B 最終独立レビュー規定（独立セッション必須起動・7観点・4区分・判定制御・`done/` 移動の後置）を検査 | `[B6-RTM]` コミット後かつ PBI の `done/` 移動前に、別コンテキストの独立セッション（手動時 `invoke_subagent`、デーモン時 ステートレスCLIワーカー）を Stage B 最終審査ロールとして必須起動し、7観点・4区分（`MUST` 1件以上で完了拒否・追加コミットで是正し最大2回再審査、`HUMAN-CHECK` は完了報告明示、`SHOULD` は今回対応または切り出し明記）で審査し、`PASS` 後に初めて `done/` 移動と `detach` を行う旨が新旧併存なく統一記載され、`ipa-process-gate.md` が24,000バイト以下、`AGENTS.md` と `GEMINI.md` が完全一致であること |
| `REQ-FNC-009-AC10` | `.agents/rules/ipa-process-gate.md`、`AGENTS.md`、`GEMINI.md`、`IPA_FRAMEWORK_SETUP.md`、および `.agents/skills/ipa-*/SKILL.md` | Stage B のV字モデル設計図書・テスト仕様書同時編集規定を検査 | `[B1-Req]` で要件定義書と総合テスト仕様（`TEST-ST-*`）、`[B2-Arch]` で方式設計書と結合テスト仕様（`TEST-IT-*`）、`[B3-Detail]` で詳細設計書と単体テスト仕様（`TEST-UT-*`）を同時編集し、`[B5-Test]` でテスト実装・実行・成績書更新を行い、設計図書・対応テスト仕様書の双方に変更不要な場合のみ `chore: N/A {理由}` 空コミットとする旨が矛盾なく統一記載され、`AGENTS.md` と `GEMINI.md` が完全一致かつ `ipa-process-gate.md` が24,000バイト以下であること |
| `REQ-FNC-009-AC11` | `.agents/rules/ipa-process-gate.md`、`AGENTS.md`、`GEMINI.md`、`IPA_FRAMEWORK_SETUP.md`、`.agents/skills/ipa-*/SKILL.md`、`.gitignore`、および `docs/templates/tpl_87_handoff_*.md`〜`tpl_93_handoff_*.md` | 工程別独立エージェント実行仕様、7種の成果報告・作業依頼書テンプレート、およびハンドオフ文書配置・非汚染運用ルールを検査 | Stage A（`A-Plan`/PBI独立レビュー）および Stage B（`B1-Req`〜`B6-RTM`/最終独立レビュー）を工程別独立セッションで引き継ぎ実行できるプロトコルがガバナンス文書・スキルへ統一記載され、`docs/templates/` 配下の全7種テンプレート（`tpl_87`〜`tpl_93`、最終独立レビュー `REJECT` 時差し戻し依頼書含む）に前工程証跡・局所化入力ファイル一覧・完了条件・制約事項が完備され、`docs/reports/handoff/PBI-xxx/` への配置と `.gitignore` によるリポジトリ非汚染が規定・設定され、`AGENTS.md` と `GEMINI.md` が完全一致かつ `ipa-process-gate.md` が24,000バイト以下であること |
| `REQ-FNC-009-AC12` | `scripts/validation_rules_ssot.py`、`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`、`scripts/autonomous_dev_loop.py`、`scripts/autonomous_daemon.py`、`.githooks/commit-msg`、および統制文書群 | PBIパス解決・固定参照AST検査・`done/` 事前受理/無言 `None`/冪等レジューム廃止・`[B6-RTM]` 終端/`Stage-B-Review-SHA` トレーラー・差し戻し再審査・公開前検査・`local_stacked` 本番レビュー無効化拒否を実行 | ① PBI探索は厳密ID正規表現一致（重複時は `[PBI-DUP]`、0件 `[PBI-NOT-FOUND]`、不正ID `[ERR-VAL-006]`）に統一され、実リポジトリ固定参照は `[TEST-HARDCODED-PBI-PATH]` で遮断されること。② `verify_stage_b_completion()`・`finalize_pbi_to_done()`・`execute_stateless_worker_stage()` は `in_progress/` + `status: "testing"` のみ受理し旧 `done/` バイパスを拒否すること。③ `[B6-RTM]`/`done/` 後の前工程コミット残存（`[STAGE-NOT-TERMINATED]`）および未再審査・不正 `Stage-B-Review-SHA`（`latest_pre_b6_idx <= idx(review_sha) < final_b6_idx` 外）・`target_ref` 内 `done/` PBI未完了（`[STAGE-DONE-PBI-INVALID]`）が完了・デタッチ・公開前に機械拒否され、正規差し戻し手順（`[B5-Test]fix` → build/`unittest` → 回復 `[B6-RTM]` → `verify_rtm.py` → `ROLE-QA` 再審査 → トレーラー付き最終 `[B6-RTM]` → `--require-terminal`）のみ通過すること。④ 本番 `local_stacked` の `enable_ai_stage_b_review: false` は `[ERR-VAL-006]` で拒否され、`AGENTS.md` と `GEMINI.md` が完全一致かつ `ipa-process-gate.md` が `24,000 bytes` 以下であること |

## 3.10 REQ-FNC-010 設計図書記述規約・構文検査機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-002` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 図書体系、章節項番号・ID附番・リンク規約、意味／形式仕様の分離、画面仕様書、構文検査器 |
| 優先度 | Must |

### 3.10.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-010-AC01` | 規約適合対象の設計図書 | `verify_doc_syntax.py` を実行 | 構文違反が0件で終了コード0となること |
| `REQ-FNC-010-AC02` | 構文違反を含むフィクスチャ | `verify_doc_syntax.py` を実行 | 固有のエラーコードで各違反が検出され終了コード1となること |
| `REQ-FNC-010-AC03` | 全5種ひな型、`docs/backlog/{todo,in_progress,done}/` 配下の全PBI（`PBI-002`〜`PBI-049` を含む過去経過措置0件）、および `docs/reports/{daily,weekly}/` 配下の全レポート（存在時は `pr_drafts/` 内ドラフト含む） | `verify_rtm.py` を実行 | 全対象文書に対して「解説」章・4項目・非空・平易度（`[EXP-TOO-TECHNICAL]`）が例外分岐なしで自動検査され、違反時は非ゼロ終了で検出され、適合時は終了コード0となること |
| `REQ-FNC-010-AC04` | 正本規約図書（`03_documentation_standard.md` §3.6「禁止語リスト」・`04_id_numbering_rules.md` §2.1/§3.1/§4.1）、単一正本検証モジュール（`scripts/validation_rules_ssot.py`）、`verify_doc_syntax.py`、`verify_rtm.py`（`--mode custom` 含む）、および `evaluate_stage_a_to_b_gate()` | ID採番抽出・RTM全 `REQ-*`（`BIZ`/`FNC`/`NFR`/`CON`）追跡・カスタムRTM検査・PBI/AC検証・禁止語動的読込（および規約文書欠落時のFail-Closed検査）を実行 | (1) `REQ-BIZ-*`/`REQ-CON-*`/副種別2〜4文字/連番3〜4桁（`PBI-1000` 含む）が両検査器で漏れなく抽出・照合され旧 `REQ-F-*` および分類コードなし旧モジュールIDは受理されない、(2) 定義済みの全 `REQ-*`（業務・機能・非機能・制約）がRTMで前方・後方追跡される、(3) `verify_custom_files()` が前方・後方追跡双方を統一ID規則で検証する、(4) ハードコード `FORBIDDEN_WORDS` が0件であり規約文書不在時は `[RULE-MISSING]` でFail-Closed拒否される、(5) `evaluate_stage_a_to_b_gate()` と `verify_pbi_backlog()` が単一の `validate_pbi_content()` 基準（配置/`status`整合・必須見出し・全AC `Given→When→Then` 順序・複数行AC正規化・Q-09衛生・動的禁止語）で同一判定を返すこと |

## 3.11 REQ-FNC-011 24H365D自律開発オーケストレーション・階層別定期レポート生成機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | Issue優先度選定、Stage A→B独立エージェントゲート審査、1日3回の日報生成（07:30/11:50/18:00）、および毎週水曜16:00のプロジェクトとりまとめ向け週報生成 |
| 優先度 | Must |

### 3.11.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-011-AC01` | 優先度ラベルと依存関係を持つ未対応Issue群とPBIドラフト | Issue選定およびStage A→Bゲート審査を実行 | 非ブロックの最高優先度Issueが選定され、起票エージェント（`ROLE-PM`）とは異なる独立審査エージェント（`ROLE-ARCH`）が `PASS` 判定したPBIのみがStage Bへ移行すること |
| `REQ-FNC-011-AC02` | 日報テンプレート（`tpl_96_daily_report.md`）と1日3回（`07:30`, `11:50`, `18:00`）のスケジュール設定 | 各時間枠で日報生成コマンドを実行 | メンテナー向けに完了・進行中タスク、独立審査結果、判断依頼事項、コメント欄を備えた日報が `docs/reports/daily/` に生成されること |
| `REQ-FNC-011-AC03` | 週報テンプレート（`tpl_97_weekly_report.md`）と毎週水曜 `16:00` のスケジュール設定 | 水曜 `16:00` のスケジュール判定または週報生成コマンドを実行 | プロジェクトとりまとめ（上司層）向けに「課題または先週からの宿題」「解決アプローチ」「結果・効果」「新たな宿題事項と完了期限」を備えた週報が `docs/reports/weekly/` に生成されること |
| `REQ-FNC-011-AC04` | 日報に記入されたメンテナーの非同期指示コメント（承認・差し戻し・優先度変更） | フィードバック解析を実行 | 指示内容がパースされ、保留タスクの承認状態および次回着手キュー順序に反映されること |
| `REQ-FNC-011-AC05` | `scripts/autonomous_dev_loop.py` の `review-gate`（`evaluate_stage_a_to_b_gate`）と `validate-doc --doc-type {pbi\|pr\|issue-comment\|daily-report\|weekly-report} --file <path>`、および `scripts/generate_reports.py` | 5種文書の単体検証、Stage A ゲート審査、および日報・週報のテンプレート生成を実行 | 「解説」章・4項目・非空・平易度（`[EXP-TOO-TECHNICAL]`）が機械検査されて違反時は固有エラーコード付きで拒否・非ゼロ終了し、日報・週報生成出力に `## 0. 解説` 4項目が未置換プレースホルダ0件かつ `apply_maintainer_feedback` 誤抽出0件で生成されること |
| `REQ-FNC-011-AC06` | `scripts/autonomous_dev_loop.py` の `parse_independent_review_output` および `scripts/generate_reports.py` の `generate_daily_and_weekly_reports`（`daemon_state.json` 連携） | 独立AIレビュー出力の構文・根拠検査および `HUMAN-CHECK` 保留状態での日報生成を実行 | 6観点未充足・一言通過のみ（根拠欠落）・4点セット欠落・JSON解析不能時は `ERR-VAL-008` として `REJECT` 判定され、`HUMAN-CHECK` 保留項目（`HC-{issue}-{seq}`）が存在する場合は日報セクション2の6列表へ状態 `"要判断（承認待ち）"` で自動計上され、状態ファイル不在時は空状態フォールバックすること |
| `REQ-FNC-011-AC07` | `scripts/autonomous_dev_loop.py` の `parse_independent_review_output`（`review_phase` 引数）および `scripts/generate_reports.py` の `generate_daily_and_weekly_reports` | Stage B 最終レビュー出力（`review_phase="stage_b_final"`）の解析と `STAGE_B_REVIEW_ESCALATED` 保留状態での日報生成を実行 | 既定（`stage_a_to_b`）は従来どおり観点1..6、`stage_b_final` は観点1..7を必須とし不足・一言通過・4点セット欠落・JSON解析不能は `ERR-VAL-008` の `REJECT` となり、`HUMAN-CHECK` 保留項目が日報セクション2へ状態 `"要判断（承認待ち）"` で自動計上されること |
| `REQ-FNC-011-AC08` | `docs/templates/tpl_96_daily_report.md`（`## 3.` 配下 `### 3.3 ローカル公開待機スタック一覧` および `## 5.` 位置維持）・`scripts/generate_reports.py`・`daemon_state.json`（`local_stack[]`, `human_check_items[]`, `approved_ids[]`）が構成された状態 | `generate_daily_and_weekly_reports` により日報を生成 | `local_stack[]` の層順（`Layer 1`, `Layer 2`...）・Issue番号・PBI ID・`base ← head`・`git diff --numstat` 差分規模（非Git/参照不能時は `取得不可`）・DoD結果（既定 `PASS`）・Stage B独立レビュー結果（欠損時は `未実施` / `-`）・4値公開可否ラベル（`READY TO SQUASH`, `WAITING (Layer 1 反映待ち)`, `NEEDS REVIEW (要確認解消待ち)`, `CONFLICT (競合解消待ち)`、空時中立行 `公開待機なし`）が出力され、セクション2へ `human_check_items[]` と `local_stack[].human_checks[]` の重複排除・承認済み除外後 `HUMAN-CHECK` 4点セットが出力され、全動的文字列にQ-09サニタイズと表保護（`|`→`/`）が適用されること |

## 3.12 REQ-FNC-012 中見出し（セクションディバイダー）スライド生成・章別目次機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 複数ページを章として区切る4種類の中見出し（セクションディバイダー）スライド生成、ページ内アンカー遷移、専用スタイル、および章タイトルのみを抽出する章別目次モードの提供 |
| 優先度 | Must |

### 3.12.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-012-AC01` | スライドデッキ生成の入力データ | 4種類のパターン（`title-only`, `title-and-pages`, `all-chapters`, `all-chapters-and-pages`）の中見出しスライドデータを指定してレンダリングを実行 | パターンに応じたクラスディレクティブ（`<!-- _class: section-divider ... -->`）と章見出しMarkdownが生成され、不要な主張バーや図表タイトルが出力されないこと |
| `REQ-FNC-012-AC02` | `title-and-pages` または `all-chapters-and-pages` パターンの中見出しスライドデータ | 当該章に属するページタイトル一覧が指定されている状態でレンダリングを実行 | 生成されたMarkdown内のページタイトル要素が該当ページ番号へのMarkdownリンク（`[タイトル](#スライド番号)`）としてレンダリングされること |
| `REQ-FNC-012-AC03` | `all-chapters` または `all-chapters-and-pages` パターンの中見出しスライドデータ | 全章タイトル一覧とカレント章が指定されている状態でレンダリングを実行 | カレント章タイトルは太字（`**...**`）でマークアップされ、他章タイトルは薄色クラス（`.dim` クラス）で区別して出力されること |
| `REQ-FNC-012-AC04` | スライドデッキ内に中見出しスライドおよび `toc-chapters-only` クラスを持つ目次スライドが存在する状態 | Marpカスタムエンジンにより目次生成を実行 | 目次一覧に中見出しスライドの章タイトルとページ番号のみが抽出されて表示されること |
| `REQ-FNC-012-AC05` | 中見出しスライド（4パターン全て） | HTML/PDFレンダリングを実行 | コピーライト（左下）および機密指定区分（右下・赤字）が通常スライドと同一の最下部フッター帯（`bottom: 12px`, `bottom: 8px`）の絶対位置に正しく配置され、本文領域内に浮遊しないこと |
| `REQ-FNC-012-AC06` | 中見出しスライド（4パターン全て） | HTML/PDFレンダリングを実行 | 通常スライド左上のヘッダータイトル（h1コンテンツ）は完全に非表示となり、章題名（`chapterTitle`）がスライド本文メイン領域の垂直中央に適正な大見出しタイポグラフィ（32pt以上・太字・アクセント装飾）で配置されること |
| `REQ-FNC-012-AC07` | `title-and-pages` または `all-chapters-and-pages` パターンの中見出しスライド | ページ一覧をレンダリング | 生のMarkdown記法（`-[タイトル](#ページ)`）として露出せず、完全にクリッカブルなHTMLアンカーリンク（`<a href="#ページ">`）としてレンダリングされること |
| `REQ-FNC-012-AC08` | 中見出しショウケーススライド | Marpビルドを実行 | `size: 4:3`（960px × 720px）でレイアウト崩れなくPDFおよびHTMLが正常に出力されること |

## 3.13 REQ-FNC-013 常駐Pythonオーケストレーターによる24H365D自律開発デーモン基盤機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 常駐Pythonデーモンによる時計監視レポート自動出力、日報フィードバック定期スキャン、工程別ステートレスAIワーカー呼び出し、独立ゲート審査、DoD自動検証、PR生成、および次Issueへの連続自律遷移 |
| 優先度 | Must |

### 3.13.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-013-AC01` | 日報スケジュール（`07:30`, `11:50`, `18:00` JST）および週報スケジュール（水曜 `16:00` JST）が設定された環境 | 常駐オーケストレーターの時計監視・スケジュール判定を実行 | AIワーカーを介さず決定論的に `docs/reports/daily/` および `docs/reports/weekly/` へ該当スロットのレポートが出力され、同一スロットの二重出力が防止されること |
| `REQ-FNC-013-AC02` | `docs/reports/daily/` 配下の日報にメンテナー指示タグが記入された状態 | 常駐オーケストレーターが定期フィードバックスキャンを実行 | 状態管理データの承認ID・差し戻しID・優先Issue順序が自動更新され、次回Issue選定に即時反映されること |
| `REQ-FNC-013-AC03` | 複数の未対応Issueが存在する環境（`--issues-json` 省略時のGitHub REST API自動取得を含む）およびデフォルト並行上限（`max_concurrent_issues = 1`） | 常駐オーケストレーターがタスク実行サイクル（Stage A起票→独立審査→Stage B実装→DoD検証→PR生成）を処理 | 1度に並行して取り組むIssueが1件に制御され、Stage A・審査・Stage Bがそれぞれ独立したワーカープロセスとして分離実行され、1件のIssueが完了または `ESCALATE` 保留となった後に停止せず次の未対応Issueへ自動遷移すること |
| `REQ-FNC-013-AC04` | Stage A→B移行ゲート審査および外部PR発行処理 | 同一エージェントIDによる自己承認または不正GitHubアカウントでの操作が試行された状態 | ゲート審査が `REJECT`（`ERR-VAL-005`）または `IDENTITY-GATE-ABORT` として遮断され、Stage A差し戻しが最大リトライ回数（2回）を超過した場合は次Issueへ安全にスキップされること |
| `REQ-FNC-013-AC05` | 常駐オーケストレーター実装および運用取扱説明書スライドの更新が完了した状態 | Dockerコンテナ内でビルド、PDF出力、自動テスト、および `verify_rtm.py` を実行 | ビルドエラー0件、取扱説明書PDFの正常出力、全テスト合格、トレーサビリティ断絶0件・構文違反0件で終了コード0となること |
| `REQ-FNC-013-AC06` | `scripts/autonomous_config.json` に複数のCLIエージェントプロバイダ（Antigravity `agy`、Claude Code `claude`、GitHub Copilot `gh`、ローカル生成AI `ollama`）および `worker_commands`・`dod_commands` が設定された環境 | 本番モードで常駐オーケストレーターを実行 | 選択されたプロバイダのCLIコマンドおよび `dod_commands` が展開・実行され、CLIバイナリ未導入または非ゼロ終了時は空振り成功（`returncode: 0`）へフォールバックせず導入案内メッセージとともに対象Issueを `escalated_issues` に隔離すること |
| `REQ-FNC-013-AC07` | PBIのYAML Frontmatterに `related_issue_numbers` 整数配列が定義され、過去の別Issue用完了済みPBIが `docs/backlog/done/` に存在する環境 | 常駐オーケストレーターが新規IssueのPBI採番・既存PBI照合・Stage B完了後検証を実行 | 3段階優先厳密一致判定により別Issue用PBIや汎用PBIへの誤一致を防止し、既存PBI衝突時は全バックログ既存最大連番+1を割り当て、本番モードで対象Issue専用完了済みPBIまたは新規成果物差分が確認できない空完了を `DOD_FAILED_SKIPPED` として遮断・隔離すること |
| `REQ-FNC-013-AC08` | `scripts/autonomous_config.json` に組み込みCLIエージェントプロバイダ定義（`agent_providers`）およびユーザーカスタム上書き専用トップレベル `daemon.worker_commands`（既定 `{}`）が設定された環境 | デフォルトプロバイダ（`antigravity`）・他組み込みプロバイダ（`claude-code`, `github-copilot`, `local-llm`）・トップレベルカスタム上書き指定・設定ファイル不在フォールバックそれぞれで `resolve_worker_command_templates` を実行 | 既定時はプロバイダ別定義がトップレベル重複定義に上書きされず全組み込み4プロバイダで最新 `stage_a` 指示（`docs/backlog/todo/{pbi_id}_*.md`・`related_issue_numbers`・`'> 関連 GitHub Issue:'` 引用ブロック・`[A-Plan]`）および `stage_b` 指示（`[B1-Req]〜[B6-RTM]`）が展開され、JSONと `get_default_agent_providers()` が完全一致し、トップレベル明示指定時のみユーザーカスタム上書きが優先適用されること |
| `REQ-FNC-013-AC09` | リポジトリの `.gitignore` にランタイム生成物除外ルールが設定され、`docs/reports/daemon_state.json` および `docs/reports/pr_drafts/PR_issue_*.md` がGit追跡対象外である環境 | 常駐オーケストレーターデーモン（1サイクル実行・チェックポイント保存・PRドラフト生成）、監視GUIサーバー（状態不在時起動・SSE更新署名・レポート返答同期）、および設定パス解決（`daemon.state_file_path` / `daemon.pr_drafts_dir`）を実行 | ローカルへランタイム生成物が出力されても `git status --porcelain` へ1件も残留せず、状態ファイル不在時は例外0件で正規化済み空状態へ自動初期化され、リポジトリ内カスタム相対パスは設定値通りに出力されリポジトリ外脱出パスは `ValueError` で遮断されること |
| `REQ-FNC-013-AC10` | テンプレート由来のMarkdown引用説明行（`>`開始行）・HTMLコメント・コードフェンス・インラインコード内例示およびプレースホルダID（`ASM-xxx`, `PBI-xxx`, `#xx`）を含む日報・週報が存在する状態 | `apply_maintainer_feedback` および `scan_and_apply_daily_feedbacks` を実行 | 例示文字列およびプレースホルダIDが `approved_ids`・`rejected_ids`・`priority_order` へ1件も誤抽出されず、非引用行の確定ID指示（`ASM-001`, `PBI-019`, `#22`）のみが状態辞書へ正確に反映されること |
| `REQ-FNC-013-AC11` | Windows環境等の別プロセス参照により `_atomic_write_json` 実行時の `os.replace` で一時的な `PermissionError`（`WinError 5` / `WinError 32` または `EACCES` / `EBUSY`）が発生する状態、および上限超過・非リトライ `OSError` が発生する状態 | `_atomic_write_json` により状態JSONファイルを原子的に保存 | 1〜8回の一時競合は指数バックオフ付きリトライ後に原子的保存が成功して `.tmp_*.json` 残存が0件となり、上限（8回リトライ＝計9回試行）超過および非リトライ `OSError` 発生時は残存一時ファイルを確実に削除した上で元の例外が送出されること |
| `REQ-FNC-013-AC12` | `scripts/autonomous_config.json` と `get_default_agent_providers()` に全5プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`, `custom`）のモデル・思考レベルカタログが完全同期定義された状態 | `--model-name`・`--thinking-level` CLI引数（または `AUTONOMOUS_MODEL_NAME`・`AUTONOMOUS_THINKING_LEVEL` 環境変数）を指定または未指定で `resolve_worker_command_templates`・`execute_stateless_worker_stage`・`run_master_orchestrator_daemon` を実行 | ホワイトリスト検証およびメタ文字拒否（`ERR-VAL-006`）の後にプロバイダ別の `--model` / `--effort` またはサブコマンド引数と環境変数が展開され、未指定および `"default"` 時は余分なフラグと連続空白を付与せず既存互換を保ち、起動ログ・`active_sessions`・`worker_history` へモデル名と思考レベルが記録されること |
| `REQ-FNC-013-AC13` | `scripts/autonomous_config.json` に `daily_report.{template_path,output_dir}`・`weekly_report.{template_path,output_dir}`・`daemon.{state_file_path,pr_drafts_dir}` が設定された環境および相対パス `repo_root` 指定時 | `generate_daily_and_weekly_reports`、`scan_and_apply_daily_feedbacks`、および `execute_master_daemon_cycle` を実行 | 全設定パスが共通安全解決関数（`resolve_configured_repo_path`）でリポジトリ内相対パス検証され、絶対パス・NUL文字・リポジトリ外脱出は `ValueError [ERR-VAL-006]` で遮断され、カスタム `output_dir` への生成とフィードバック走査が整合し、`is_relative_to` / `relative_to` が `repo_root.resolve()` 基準で判定されること |
| `REQ-FNC-013-AC14` | 複数のGit Worktree上で24H365DデーモンDoD検証（`docker compose run --rm app`）および開発補助スクリプト（`dev.ps1` / `dev.sh`）を実行する環境 | 異なるプロジェクト名で `docker compose run --rm app` を連続実行し、さらに `dev.ps1 prune-networks` / `dev.sh prune-networks`（`-DryRun` / `--dry-run`・通常実行・未対応オプション）を検証 | 新規ブリッジネットワークが増加せず既定アドレスプール枯渇が発生せず、`prune-networks` はラベル `com.docker.compose.network=default` かつ接続コンテナ0件の未使用ネットワークのみを対象としてドライラン表示・通常削除・未対応オプション非ゼロ終了が仕様通り動作すること |
| `REQ-FNC-013-AC15` | 強制終了やクラッシュにより終了済みPIDまたは不正PIDの `RUNNING` 孤立セッションと紐づく `in_progress_issues` が `docs/reports/daemon_state.json` に残留し、一方で生存中セッション・`QUARANTINED` 隔離済みセッション・`active_sessions` 未紐付けの `in_progress_issues` が混在し得る状態 | `run_master_orchestrator_daemon` 起動直後（初回サイクル前）および `execute_master_daemon_cycle` の並行上限判定前に、Windows/POSIX両対応の共通PID生存確認関数（`is_pid_alive`）を用いた孤立セッション自動回収処理を実行 | 終了済みPID・不正PIDの孤立セッションのみが `active_sessions` から除去され、同一Issueに生存中 `RUNNING` セッションが残らない場合のみ紐づくIssue番号が `in_progress_issues` から解放されて原子的保存・リアルタイムログ出力・`sandbox_events`（`action: "STALE_SESSION_RECOVERED"`）追記が行われ、`CONCURRENCY_LIMIT_REACHED` デッドロックを起こさず次Issueへ着手でき、回収0件時は書込なしの冪等動作となり、生存中・隔離済み・未紐付けエントリは誤回収されずに維持されること |
| `REQ-FNC-013-AC16` | `scripts/autonomous_daemon.py` の `_default_stage_a_drafter`・`generate_pr_draft_file`・`generate_issue_completion_comment_file`、および `scripts/autonomous_config.json` と `get_default_agent_providers()` | PBIドラフト・PRドラフト・Issue完了コメントドラフトの生成および全4組み込みプロバイダの `stage_a` コマンド解決を実行 | 各生成物が管理職向け平易「解説」章4項目を備えて `validate-doc` を通過し、`scripts/autonomous_config.json` と `get_default_agent_providers()` の全4組み込みプロバイダの `stage_a` ワーカープロンプトへ `## 0. 解説` 記載指示が完全同期反映されること |
| `REQ-FNC-013-AC17` | `scripts/autonomous_config.json`・`get_default_agent_providers()`・`load_autonomous_config()` に `multi_agent_gate.enable_ai_stage_a_review` と全4プロバイダの `worker_commands.review_ai`（`{issue_title}` 非埋込）が同期定義された環境 | 24H365Dデーモンで静的 `review-gate` 通過後に独立AIレビュー（`ROLE-ARCH` / `review_ai`）を実行 | `MUST` 指摘または `ERR-VAL-008` 解析失敗時は前回要約（`review_feedback`）を引き継いで `max_stage_a_retry` 内で `stage_a` 再起票し、`cli_missing`/`returncode=127` 時は `CLI_AGENT_MISSING_SKIPPED` へ隔離し、`HUMAN-CHECK` 時は `ESCALATE` 遷移と `human_check_items` 保存を行い、`PASS` 時は Stage B へ移行しつつ既存テスト互換構成も破壊しないこと |
| `REQ-FNC-013-AC18` | `scripts/autonomous_config.json`・`get_default_agent_providers()`・`load_autonomous_config()` に `multi_agent_gate.enable_ai_stage_b_review`・`max_stage_b_review_retry`（既定2）・`stage_b_reviewer_role`（既定 `ROLE-QA`、Stage A→B の `reviewer_role` とは別設定）と全4プロバイダの `worker_commands.stage_b_review`（`{issue_title}` 非埋込）が同期定義された環境 | 24H365Dデーモンで DoD（Step 7）合格後・事前アカウント検証ゲート（Step 8）前に Stage B 最終独立レビュー（`stage_b_review`）を実行 | `MUST` 指摘または `ERR-VAL-008` 時は `review_feedback` を引き継いで `stage_b` 再実行・`ERR-VAL-005` 再検査・DoD 再実行・再審査を `max_stage_b_review_retry` 回まで行い、超過時は `STAGE_B_REVIEW_REJECTED_SKIPPED`、`HUMAN-CHECK` 時は `STAGE_B_REVIEW_ESCALATED`（`human_check_items` 保存）、`cli_missing`/`returncode=127` 時は `CLI_AGENT_MISSING_SKIPPED` へ隔離し、`PASS` 時のみ PBI を `in_progress/` から `done/`（`status: "done"`）へ移動して `ISSUE_COMPLETED` とし、既存互換構成も破壊しないこと |
| `REQ-FNC-013-AC19` | `scripts/autonomous_config.json` および `scripts/autonomous_daemon.py`（`get_default_agent_providers()`）の全4プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`） | `worker_commands.stage_b` のコマンドテンプレート解決を実行 | 全4プロバイダの `stage_b` プロンプトに V字モデル同時編集指示（`[B1-Req]`=要件+総合、`[B2-Arch]`=方式+結合、`[B3-Detail]`=詳細+単体、`[B5-Test]`=テスト実装・実行・成績書）が含まれ、JSON定義とPython定義が完全同期していること |
| `REQ-FNC-013-AC20` | `scripts/autonomous_config.json` と `get_default_agent_providers()` に `hermes`・`pi`（CLI型）および `llama-server`（`execution_mode: "http"` OpenAI互換 `/v1/chat/completions` 直接呼出型）のローカルLLMプロバイダ・推奨ハイブリッドプリセット・リポジトリ別 `stage_agents`（9工程：`A-Plan`, `A-Review`, `B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `B-Review`）が定義された状態 | 工程別エージェント解決・`execution_mode: "http"` ワーカー実行・`validate_stage_agents_config` バリデーション・既存 `stage_agents` 未定義設定の後方互換解決を実行 | 定義済み工程は個別プロバイダ・モデル・思考レベル・`execution_options`（`context_window_tokens` `1024..2097152`, `require_docker_isolation` bool, `endpoint_url` `http/https`, `escalation_*`, `escalation_retry_threshold` `1..10`）を返し、未定義工程はリポジトリ既定値へフォールバックし、未知工程キー・未許可値・危険文字・境界/型違反時は `[ERR-VAL-006]` を送出し、`llama-server` 指定時は設定URLの OpenAI互換 `/v1/chat/completions` へ直接HTTP送信して応答を取得できること |
| `REQ-FNC-013-AC21` | `stage_execution_mode` が既定 `"split"`（または明示指定 `"legacy_single"`）、工程別 `stage_agents`、および `multi_agent_gate.require_human_pbi_approval`（既定 `false`）が構成された状態 | `execute_master_daemon_cycle` を実行 | 既定 `"split"` 時は `A-Plan` → `review_gate` → `A-Review`（`require_human_pbi_approval: true` 時は `[APPROVE: PBI-xxx]` 受領まで `PBI_APPROVAL_PENDING` 待機）を経て `B1-Req` → `B2-Arch` → `B3-Detail` → `B4-Impl` → `B5-Test` → `B6-RTM` が各工程の選択エージェント（プロバイダ・モデル・思考レベル・`execution_options`）で独立セッション順次リレー実行され、工程境界ごとに `docs/reports/handoff/{PBI_ID}/` 配下のハンドオフ文書（`01_a_plan_to_b1.md`〜`07_b6_review_report.md`）が自動生成・構造/Q-09検証後に次工程へ引き渡され、明示 `"legacy_single"` 指定時は単一 `stage_b` 退避経路が動作し、CLI未導入時は `CLI_AGENT_MISSING_SKIPPED` へ隔離されること |
| `REQ-FNC-013-AC22` | `B5-Test` にローカルLLM設定およびクラウドLLMエスカレーション先（連続失敗閾値 `N`：`1`〜`10`、既定 `3`）・`require_docker_isolation: true` が設定され、`B6-RTM` 後に `dod` および `B-Review` が実行される状態 | `B5-Test` 自己デバッグ反復・二層Docker隔離検証実行・`B-Review` 独立審査を実行 | `B5-Test` では失敗 `1..N-1` 回目までローカルLLMのみで失敗フィードバック引継再試行し、連続 `N` 回失敗到達時のみクラウドLLMエスカレーション先へ自動移行して結果を `worker_history` と `06_b5_to_b6.md` へ記録し（エスカレーション後も失敗・未設定上限時は `escalated_issues` 隔離）、`require_docker_isolation: true` 工程の検証コマンドは `docker compose run --rm app` 経由で実行され、`B-Review` `REJECT` 時は `07_b6_review_report.md` の指定差し戻し先工程から再リレーし `PASS` 後のみ `done/` 移動・PRドラフト生成へ進むこと |
| `REQ-FNC-013-AC23` | `daemon.branch_strategy`（既定 `"local_stacked"`、退避互換 `"current_branch"`）、`daemon.sync_origin_main`（既定 `true`）、および `max_concurrent_issues` が設定された環境 | 設定検証およびデーモンサイクルを実行 | `branch_strategy == "local_stacked"` 時は `max_concurrent_issues == 1` のみ許可し超過時および未知 `branch_strategy` 指定時は `[ERR-VAL-006]` で拒否すること。またデーモン自律実行の全工程を通じてリモート `origin` への `git push` および GitHub API による PR 作成を一切行わず、`daemon_state.json` の `local_stack[]`（全12フィールド：`stack_index`, `issue_number`, `pbi_id`, `head_branch`, `base_branch`, `base_sha`, `head_sha`, `status` [`ready_to_publish` \| `waiting_parent` \| `needs_review` \| `conflict`], `stage_b_review_summary`, `human_checks`, `pr_draft_path`, `created_at_jst`）および `stack_head_branch` を正規化・永続化すること |
| `REQ-FNC-013-AC24` | `branch_strategy == "local_stacked"` が有効な Git 管理リポジトリ（`.git` 存在時）または非Git一時ディレクトリ（`.git` 不在時） | 複数Issueの連続実行（正常完了・途中失敗/`ESCALATE` 隔離・異常系）を実行 | `.git` 存在時は、スタック空なら最新 `main`（`sync_origin_main: true` 時は `git fetch origin main` ＋ fast-forward 試行・失敗時ローカル `main` へ安全フォールバック）、スタック存在時は直前正常スタック先端ブランチ `stack_head_branch` から `{type}/antigravity-2.0/issue-{num}/{slug}` を作成し、7区分コミットおよび完了時 `done/` 移動コミット後に `head_sha` を確定して `local_stack[]` へ昇格追記すること（先頭かつ `human_checks` 0件は `ready_to_publish`、2件目以降は `waiting_parent`、`human_checks` あり完了時は `needs_review`、競合検知時は `conflict`）。Stage A/B 失敗・`ESCALATE`・Step 8-9 異常時は失敗ブランチをローカル残置隔離して直前正常スタック先端へチェックアウト復帰（未コミット変更クリーン化）して昇格させず、次Issueを正常先端から積むこと。`.git` 不在の一時ディレクトリでは実 Git ブランチ操作を安全スキップし既存テスト互換を維持すること |
| `REQ-FNC-013-AC25` | `docs/templates/tpl_95_issue_completion_comment.md`・`generate_issue_completion_comment_file`・`validate_document_file`（`issue-comment`）が定義された環境 | 既存5引数または公開情報（公開ブランチ・公開コミットSHA・実施内容/変更概要・検証件数・Stage B最終独立レビュー判定/4区分件数・`SHOULD`切り出し有無・Q-09保証）付きで完了コメントを生成し `validate-doc --doc-type issue-comment` を実行 | 既存の先頭 `## 1. 解説`（管理職向け平易4項目）を保持したまま全6章（`## 2. 関連成果物・公開情報`〜`## 6. セキュリティ・プライバシー確認事項`）が出力され、既存5引数呼出でも安全な既定値により未置換 `{{...}}` プレースホルダが0件となり、`validate-doc`（`is_template=False` 時は全章の未置換 `{{...}}` 検査を含み既存 `daily-report` の `【未記入】` 互換は維持）を終了コード `0` で通過すること |
| `REQ-FNC-013-AC26` | `local_stack[]` にエントリが積まれ、`verify_github_identity_gate`・トークン確認・`noreply` メール確認・公開前差分/コメントスキャンが構成されたリポジトリオーナー環境 | 最下層スタック公開（`publish-stack`）および `needs_review` 解消（`resolve-stack-review`）を実行 | `stack_index == 0` かつ `base_branch == "main"` かつ `status == "ready_to_publish"` 以外の公開要求（上位層・`waiting_parent`・`needs_review`・`conflict`・空スタック・作業ツリー汚染・認証/トークン/Q-09違反）を迂回フラグなしで拒否すること（`needs_review` は `resolve-stack-review` で未解消 `human_checks` を `resolved_human_checks` 履歴へ分離し `status` を `"ready_to_publish"` へ遷移させた後のみ公開許可）。公開成功時は `[Squash]{性質記号}: ...`＋`Closes #{issue}` の単一コミットで `git push origin main` し、完了コメント投稿と Issue クローズ保証の後に公開済みローカル `b1` 削除と台帳先頭除去を行うこと（`merge --squash` 競合時は `reset --hard`＋`conflict` 記録、`push` 失敗時は公開前SHAへロールバック、`push` 後API失敗時は二重公開を防止） |
| `REQ-FNC-013-AC27` | 公開後または途中削除・差し戻し対象を含む `local_stack[]`（`b2`, `b3` 等）が存在する環境、および `.githooks/commit-msg`・統制文書群 | 上位自動連鎖リベース（`restack-stack` / 公開後自動実行）、途中ブランチ破棄再スタック（`drop-stack-branch`）、および `.githooks/commit-msg` 検証を実行 | 競合なし時は `git rebase --onto` により残存ブランチが新親基準へ連鎖追従して `stack_index`/`base_branch`/`base_sha`/`head_sha`/`status`/`stack_head_branch` が更新され、コンフリクト時は即座に `git rebase --abort` で原状復帰して `status: "conflict"` を記録し後続を停止すること。`drop-stack-branch` 時は対象ブランチを既定で `escalated_stack_branches` へ隔離退避（`--delete-branch` 時のみ削除）して後続を親へ再接続し、`.githooks/commit-msg` は7区分と `[Squash]` を許可（不正書式・不正 `N/A` は拒否）し、`AGENTS.md == GEMINI.md` および `ipa-process-gate.md <= 24,000` バイトが維持されること |
| `REQ-FNC-013-AC28` | 日報コメント欄またはフィードバックテキストへ `[RESTACK]` / `[RESTACK: #xx]`・`[DROP: #xx]`・`[RESOLVE: <ID>]`・`[APPROVE: HC-xxx]` が記入された状態（HTMLコメント・引用行・インラインコード・プレースホルダ `HC-xx-01` 等混在を含む） | `apply_maintainer_feedback` および `execute_master_daemon_cycle` を連続実行 | テンプレート例示・プレースホルダは誤検出0件で実指示のみが抽出・正規化され、サイクル開始時の日報スキャン直後にレポート単位＋指示指紋粒度の `processed_stack_directives` により1回限り冪等実行（`[DROP: #xx]` は安全既定 `delete_branch=False` で `escalated_stack_branches` 隔離＋後続再スタック、`[APPROVE: HC-xxx]` / `[RESOLVE: ...]` は `hc_id` 個別指定で解消し残存0件時のみ `needs_review` 解除、不在対象・競合時は安全フォールバック停止）されること |
| `REQ-FNC-013-AC29` | `scripts/autonomous_config.json` に `daemon.branch_strategy`（`"local_stacked"` または `"current_branch"`）および `daemon.max_concurrent_issues`（`1〜10`）が保存されている環境 | `scripts/autonomous_daemon.py` の `main()` または `run_master_orchestrator_daemon()` をCLI引数（`--max-concurrent-issues`, `--poll-interval`, `--agent-provider`, `--model-name`, `--thinking-level`, `--github-repo`, `--branch-strategy`）未指定で起動 | CLI既定値 `1` による暗黙の上書きを発生させず `scripts/autonomous_config.json` の `daemon.*` 値を正本参照して動作し、`branch_strategy == "local_stacked"` かつ `max_concurrent_issues > 1` あるいは `max_concurrent_issues` が `1〜10` 範囲外・型不正の場合は `[ERR-VAL-006]`（CLI終了コード `2`）で起動を拒否すること |
| `REQ-FNC-013-AC30` | `scripts/autonomous_daemon.py` の公開エンジン（`publish_bottom_stack_branch`, `resolve_stacked_branch_human_checks`, `restack_upper_stack_branches`, `drop_and_restack_branch`）および完了コメント生成ヘルパーが構成された状態 | GUI サーバー経由から非汚染完了コメントプレビュー生成（ファイル書き出しなし）、`HUMAN-CHECK` 解消、Drop（既定 `delete_branch=False` 隔離退避、明示時削除）、手動 Restack、および最下層公開を実行 | プレビュー生成が作業ツリーや `git status` を一切汚染せず `tpl_95_issue_completion_comment.md` 準拠の6章文字列を返却し、GUI 経由の公開操作でも `verify_github_identity_gate`（事前アカウント検証）および公開前安全スキャンが迂回不可で強制され、`[ERR-ENV-005]` / `[ERR-VAL-005]` / `[ERR-VAL-006]` が呼び出し元へ正確に伝播されること |
| `REQ-FNC-013-AC31` | 24H365D自律開発デーモン（`autonomous_daemon.py` / `autonomous_dev_loop.py run-daemon`）がCLIまたはGUI管理下から起動され、外部サブプロセスワーカーおよび同一プロセス内工程（`dod` / `review_gate` / シミュレーション / HTTP直接実行等）を実行する環境 | `run_master_orchestrator_daemon` の起動・二重起動試行・終了、および `execute_stateless_worker_stage`（`execute_b5_test_self_debug_loop` 経由含む）の `save_daemon_state_checkpoint` を実行 | CLI 直接起動時は共通SSOT経由で `daemon.pid.json` へ自PID・`managed_by_gui: false`・`options` を原子的書込（別生存PID存在時は `RuntimeError [ERR-VAL-007]`・CLI終了コード `2` で既存ロック非破壊拒否、GUI先行登録の自己PID一致時は `managed_by_gui: true` 維持で続行、終了時は自己所有確認付きで解放）し、`active_sessions[]` には `daemon_pid`・`worker_pid`・`pid_kind`（`"worker_subprocess"` / `"daemon_in_process"`）を記録して外部サブプロセス実行中は実子プロセス PID を即時保存（同一プロセス内処理時は `worker_pid: None`, `pid == daemon_pid` で互換維持）すること |
| `REQ-FNC-013-AC32` | `scripts/autonomous_config.json` の `repositories[].stage_agents` に工程別の異種CLIプロバイダ（例: `pi`, `hermes`）またはHTTPプロバイダ（例: `llama-server`）が設定され、`daemon.active_agent_provider` と異なるプロバイダが割り当てられている環境 | CLI上書き引数未指定（`agent_provider=None`, `model_name=None`, `thinking_level=None`）かつ `worker_commands=None` で `execute_master_daemon_cycle`（`split` および `legacy_single`）を実行（`AUTONOMOUS_AGENT_PROVIDER` 設定時・未設定コマンド/未導入CLI時含む） | `split` モード各工程（`stage_a`, `review_ai`, `stage_b1_req`〜`stage_b6_rtm`, `stage_b_review`）では `daemon.active_agent_provider` 由来の事前解決 `worker_cmd_template` で上書きせず各工程解決済みプロバイダのコマンド展開またはHTTP直接送信（`is_direct_http_stage`）を実行して `worker_history[]` へ工程別プロバイダ・モデル・思考レベルを記録し、`legacy_single` 汎用 `stage_b` 本体は既存互換どおり `repositories[0]` 既定値フォールバックを維持し、`execute_stateless_worker_stage` へ対象 `repo_id` が伝播して複数リポジトリでも正しく解決され、`AUTONOMOUS_AGENT_PROVIDER` 設定時はテレメトリと実ワーカープロバイダが一致し、テンプレート欠落・CLI未導入時は `[ERR-ENV-004]`（`returncode=127`）で安全停止すること |
| `REQ-FNC-013-AC33` | 水曜 `16:00` JST の週報枠（`also_emit_daily_report`: `true`/`false`）および定時日報枠（`07:30`/`11:50`/`18:00` JST）が構成された常駐デーモン環境（`16:00` 到達後返答→`18:00` 到達、`18:05` 初回起動、過去状態 `{date}_16:00_weekly` のみ記録・既返答 `evening.md` 存在の各条件） | `check_and_emit_scheduled_reports()` および `generate_daily_and_weekly_reports()` を実行 | 既存3スロット体系（`morning/AM`, `midday/MD`, `evening/PM`）を維持して水曜 `16:00` 付随日報を夕刊枠（`evening` / `18:00`）の単一正規キー `{date}_18:00_daily` へ統合管理し、`16:00` 実行時に `{date}_16:00_weekly` と `{date}_18:00_daily` の双方を記録して `18:00` 再生成・上書きを防止（`generated_files == []`、返答本文と `report_replies` 一致）し、`18:05` 初回起動時は週報処理が直前生成の夕刊を上書きせず、過去状態移行時も `is_relative_to(daily_dir)` 境界検証＋`report_has_reply()` により既返答ファイルを保護して `{date}_18:00_daily` を補完登録し、`also_emit_daily_report: false` 時は `16:00` に週報のみ・`18:00` に夕刊1回のみ発行すること |
| `REQ-FNC-013-AC34` | `daemon_state.json` に保留中の `human_check_items`、`local_stack[].human_checks`、`pending_escalations`（`assumption`/`human_check`/`mixed`/`non_releasable`）、および `pending_pbi_approvals`（`PBI_APPROVAL_PENDING` 承認後の残留ケース含む）が混在する24H365D自律開発環境 | `apply_maintainer_feedback`（`[APPROVE: HC-xxx]` / `[RESOLVE: HC-xxx]` / `[APPROVE: ASM-NNN]`、`now_jst` 指定）、`execute_master_daemon_cycle`、および `reconcile_escalated_issues` を実行 | `apply_maintainer_feedback` が即時 `resolve_human_checks_in_state` を適用して `human_check_items[].status == "resolved"`（`resolved_at_jst` 付き）・`local_stack[].resolved_human_checks` 履歴分離遷移（`conflict` 時は例外非送出で安全スキップ・`needs_review` 以外は非破壊）・`resolved_hc_ids` / `approved_ids` 重複排除ソート同期を行い、`evaluate_stage_a_to_b_gate` が `unapproved_assumptions` を返却し、`GATE_ESCALATED` / `STAGE_B_REVIEW_ESCALATED` / 全10種非対象隔離パスが `pending_escalations` を記録・`non_releasable` 上書きし、`reconcile_escalated_issues` が `pending_escalations` 最優先評価で全必要ID解消済みの Issue のみを `escalated_issues` から除去（`pending_escalations` も `pop`）して再着手時の同一 `ASM-NNN` 再保留ループを防止し、非対象隔離 Issue・未解消 ID 残存 Issue を誤解除0件で維持すること |
| `REQ-FNC-013-AC35` | 責務分離型 SSOT スキーマ（`daemon`: グローバル8キーのみ、`repositories[]`: リポジトリ固有10キーの唯一の正本、`gui_server`: GUI設定7キー）で `scripts/autonomous_config.json`（および `load_autonomous_config()` 既定辞書）が構成され、または `daemon` 配下に廃止済み重複6キー（`github_repo`, `max_concurrent_issues`, `active_agent_provider`, `active_model_name`, `active_thinking_level`, `state_file_path`）および `stage_agents` が混入した環境 | 設定読込・`validate_daemon_start_params`・`build_daemon_preflight_report`・`run_master_orchestrator_daemon`・`autonomous_dev_loop.py`（`run-daemon` `--no-sync-origin-main` 含む / 4スタックサブコマンド）・`generate_reports`・`raw_telemetry_collector`（設定抽出・`CHK-03`）・`sandbox_monitor.resolve_daemon_pid_lock_path` を実行 | 廃止重複キー混入・空/不正 `repositories[]`・`poll_interval_seconds` 範囲外/`bool`・不正JSON時は `[ERR-VAL-006]` で Fail-Fast 拒否（想定外例外はマスク済み `[ERR-SYS-999]`）し、正常時は全経路が共通SSOT解決関数経由で `repositories[]` 正本値（`state_file_path`, `model_name`, `thinking_level`, `stage_agents`, `env_policy`）を一致参照し、`daemon_process_manager.py` フォールバックプロバイダ集合が8種（`hermes`, `pi`, `llama-server` 含む）完全一致し、`run-daemon --branch-strategy current_branch --no-sync-origin-main` が `branch_strategy="current_branch"` / `sync_origin_main=False`（未指定時 `None`）を伝播すること |
| `REQ-FNC-013-AC36` | `scripts/autonomous_config_ssot.py` に正規語彙 `VALID_ENV_TYPES = ("local", "local-vm", "cloud")`・`validate_env_type()`・`WORKFLOW_STAGE_TO_WORKER_STAGE`（および逆引き `WORKER_STAGE_TO_WORKFLOW_STAGE`）・`build_provider_cli_spec()`・`extract_worker_cli_model_and_thinking()`・`resolve_expected_stage_agent()` が集約された自律開発デーモン環境 | `validate_autonomous_config_schema()`（`env_policy` 省略・`null`・空・空白・大文字・語彙外）・`sandbox_monitor.classify_execution_environment()`（`None` / 正規3値 / 非正規値）・`autonomous_daemon._resolve_cycle_stage_context()`（`http`/コンテナ/ホスト/非正規 `default_env_type`）・`execute_stateless_worker_stage()` 監査台帳記録を実行 | `env_policy` はキー省略時のみ `"local-vm"` を採用し明示不正値はすべて `[ERR-VAL-006]` で拒否され、`classify_execution_environment()` は `env_override` 非 `None` の非正規値を再プローブせず `[ERR-VAL-006]` で Fail-Fast 拒否し、`_resolve_cycle_stage_context()` は `"local-http"` / `"docker-container"` を一切生成せず `env_type`（正規3値）と `execution_mode`（`"cli"` / `"http"`）を分離返却し、`append_raw_command_audit()` に `stage_key` と `agent_provider`（`resolved_provider_for_cli`）がマスク済みで記録されること |
| `REQ-FNC-013-AC37` | 工程分割リレー（`split` モード）のハンドオフ文書（`tpl_87`〜`tpl_93`）、`scripts/autonomous_daemon.py`、`scripts/generate_reports.py`（`UNFILLED_MARKER_TOKEN`）、および `.agents/`・`AGENTS.md`/`GEMINI.md`・`IPA_FRAMEWORK_SETUP.md`・`verify_rtm.py` が配置された自律開発環境 | `generate_stage_handoff_report()` への欠落/偽装入力、`validate_handoff_report_file()` への `【未記入】`/`【TBD】`/`{{...}}` 入力、`.git` ありリポジトリ上での `execute_master_daemon_cycle()` `split` 実行および `Stage-B-Review` 検証失敗シミュレーション、ならびにドキュメント記載 `verify_rtm.py` CLI オプション・正本定義の整合検査を実行 | 後方互換の特例分岐を一切設けず、(1) 必須証跡欠落時はディレクトリ/ファイル生成前に `[ERR-VAL-008]` `ValueError` で Fail-Fast し固定ダミー値・偽 `PASS`・`"該当なし"` の混入が 0 件、(2) 全ハンドオフ文書に実 PBI/Git（コミット済み含む）/DoD 証跡のみが記録され `【未記入】` 混入は `[ERR-VAL-008]` `FAIL`、(3) `Stage-B-Review` 検証失敗時は違反記録＋`current_handoff_path=None`＋`STAGE_B_SPLIT_FAILED_SKIPPED` 隔離へ遷移、(4) `--mode templates`・不在パス `docs/legacy/`・不在設計書名・テスト成績書サマリー廃止項目・旧 ID（`REQ-F-*`/分類コードなし旧モジュールID/`Q-ID`/`Q-xxx`）・旧テンプレート名（歴史注記除く）の残存が 0 件で `AGENTS.md`/`GEMINI.md` 完全一致・`ipa-process-gate.md` 24,000B 以内・`tpl_92` 正本 4 指標統一を満たすこと |
| `REQ-FNC-013-AC38` | 単一正本検証モジュール `scripts/validation_rules_ssot.py`、`.githooks/pre-commit`、`scripts/autonomous_dev_loop.py`、`scripts/autonomous_daemon.py`、`scripts/generate_reports.py`、`scripts/sandbox_monitor.py`、`scripts/autonomous_gui_server.py`、および `scripts/raw_telemetry_collector.py` が構成された自律開発環境 | Q-09違反8種（Unix系3種・Windows系全ドライブ2種・PEM秘密鍵開始マーカ・ハングル文字 `U+AC00`〜`U+D7AF`・GitHub PAT）に対する各検査・マスク・フック実行、Python不在環境での `.githooks/pre-commit` 実行、大文字 `[X]`・`AC-2` 先頭完了PBIおよび本文偽 `status: "done"` PBIに対する完了/レジューム判定、ならびに4桁 `PBI-1000` 抽出を実行 | (1) 検出系6箇所すべてが違反8種を遮断し通常URLへの誤検知が0件、(2) マスク系2箇所（`sandbox_monitor.mask_sensitive_text`, `generate_reports._sanitize_report_cell`）が全体消費マスクでパス後半断片を含め残存0件、(3) `.githooks/pre-commit` が `python3`→`python` 経由で `validation_rules_ssot.py --check-added-lines` を呼び両不在時は終了コード1でFail-Closed遮断、(4) `verify_stage_b_completion()` と Stage B完了レジューム判定が Frontmatter 厳密判定・`[xX]`・全AC達成の単一基準で一致動作（偽 `status: "done"` は拒否）、(5) 残存4箇所を含む全運用コードが `PAT_PBI`（3〜4桁）で `PBI-1000` を正確に抽出すること |
| `REQ-FNC-013-AC39` | `max_concurrent_issues=1` で稼働する常駐Pythonオーケストレーター環境（`scripts/autonomous_daemon.py`）において、`daemon_state.json` の `in_progress_issues` に外部クローズ済み Issue が残留し得る状態（`completed_issues` / `escalated_issues` / 異 `repo_id` を含む生存中非隔離 `RUNNING` セッション / 隔離済みおよび非 `RUNNING` セッションが混在） | `fetch_open_issues_from_github()`（既定 `raise_on_error=True`, `max_pages=20`）による Open Issue 取得および `reconcile_closed_in_progress_issues()`・`execute_master_daemon_cycle()`・`run_master_orchestrator_daemon()` を実行 | (1) `fetch_open_issues_from_github()` は不正 `repo_id`・不正 `max_pages`（`bool`/`<=0`）を `[ERR-VAL-006]`、非配列応答・ページ上限切り詰めを `[ERR-SYS-999]`、通信/HTTP例外をそのまま送出し、複数ページ応答（100件超）は全ページ結合しPRおよび不正 `number`（`bool`/`<=0`）を除外すること、(2) `fetch_github_issues=True` かつ `issues is None` かつ `github_fetcher is None` で `fetch_open_issues_from_github(..., raise_on_error=True)` が正常完了した回（HTTP 200 正常 `[]` を含む、`HC-76-01` 案A）のみ `open_issues_authoritative=True` となり、`completed_issues`/`escalated_issues` 外かつ Open 一覧外で、全 `repo_id` 横断で生存中の非隔離 `RUNNING` セッション（`daemon_in_process` 時は `pid`、他は `worker_pid` 優先・未設定時 `pid`）を持たない Issue が `in_progress_issues` および自 `repo_id`（または未設定）の非隔離 `RUNNING` `active_sessions` から除去（隔離済みおよび `runtime_state != "RUNNING"` は監査保護で保持、`HC-76-02` 案B）され、`sandbox_events` へ `action: "EXTERNALLY_CLOSED_ISSUE_RELEASED"` 記録・マスク済み `[Step 3.6/9: 外部クローズ突合]` ログ出力・原子的保存の後に同一サイクル内で次の Open Issue へ着手できること、(3) API例外・`--no-github-fetch`・ローカル `issues`・`github_fetcher`・切り詰め例外・生存PID存在時は解放せず、解放0件時はタイムスタンプ/監査/ログ/ディスク書込を行わない冪等動作となること |
| `REQ-FNC-013-AC40` | `scripts/autonomous_config.json`（`repositories[]`）を用いるマルチリポジトリ対応24H365D自律開発ハーネス環境において、1リポジトリ1固有状態ファイル原則（`HC-78-01` 案A）を適用した状態 | `validate_autonomous_config_schema()` / `load_validated_autonomous_config()` / `resolve_unique_state_file_paths()` / `resolve_active_state_file_path()` および `reconcile_closed_in_progress_issues()` を実行 | (1) 全 `repositories[]` エントリ（`enabled: false` 含む）で `repo_id`（`.strip().casefold()`）重複および `state_file_path` 欠落・`None`・非文字列・空文字・空白のみ・NUL文字（文言に `"制御文字(NUL)"` 含有）・絶対パス・ルート外脱出（`repo_root=None` 時の先頭 `..` 含む）・共有衝突（`./`, `\\`, `..` 正規化, 大小文字差, シンボリックリンク別名含む）を黙認重複排除・黙認補完せず `[ERR-VAL-006]` で Fail-Fast 拒否すること（`HC-78-02` 案A）、(2) 一意かつ安全な全エントリ指定時は順序保持で各固有パスを返却すること、(3) `reconcile_closed_in_progress_issues()` は `HC-76-02` 横断保護を撤廃し、自 `repo_id`（`.casefold()` 一致または未設定）の生存 `RUNNING` セッション・隔離済み・非 `RUNNING`・`completed_issues`・`escalated_issues` のみを保護し、異 `repo_id` セッション混入時は保護集合に含めず監査証跡保護のため記録自体は保持すること（`HC-78-03` 案A） |
| `REQ-FNC-013-AC41` | 二次設定読込（`scripts/generate_reports.py`, `scripts/raw_telemetry_collector.py`）・状態パス検証（`scripts/autonomous_config_ssot.py`）・状態正規化（`scripts/autonomous_daemon.py`）を含む自律開発ハーネス環境 | `validate_repositories_state_isolation()` / `resolve_active_state_file_path()` / `generate_daily_and_weekly_reports()` / `_load_report_state()` / `collect_ai_and_git_raw_telemetry()` / `normalize_daemon_state()` を実行 | (1) `state_file_path` の `"."`/`"./"`/`".\\"`/`"docs/.."`/`"docs\\.."` が HTTP `403` キーワードを含まない `[ERR-VAL-006]`（GUI API HTTP `400`）で拒否されること（`local_rel_path: "."` は引き続き許容）、(2) `generate_reports.py` が `load_validated_autonomous_config()` と `resolve_active_state_file_path()` を経由し不正設定・欠落を `[ERR-VAL-006]` で拒否しつつ不在時のみ `default_factory` で正常生成すること、(3) `raw_telemetry_collector.py` が正常設定時に `resolve_active_state_file_path()` 経由で厳格解決し、`parse_error` 時・不在時は安全返却すること、(4) `normalize_daemon_state()` が未使用廃止キー `repositories_state` を `pop` 除去して返却し `DAT-FIL-007-F01` 定義が削除されていること（`HC-79-01` 案B） |
| `REQ-FNC-013-AC42` | `MARP_HARNESS_STATE_DIR` 明示時（ルート外永続領域を許可・`state_file_path` 相対限定検証とは分離）において、複数プロセス（デーモン・GUI・CLI・Bash バックアップ）が単一ロックファイル `<state_dir>/harness_state.lock`（Linux `fcntl.flock` / `flock(1)`、既定タイムアウト `30` 秒）を共有する環境 | 2 プロセス同時での `daemon_state.json` 更新・PID ロック取得・生ログ追記（各 `20` 回）および上限超過ログ追記（`raw_command_audit.jsonl`: `500` 件/`16 MiB`・`raw_console_output.log`: `1,000` 行/`8 MiB`、各最大 `3` 世代）、ならびに `execute_master_daemon_cycle()` 処理中の未捕捉例外・中断を送出 | PID ロック同時取得成功は常に `1` プロセスのみ、状態更新消失（Lost Update）および JSON 破損 `0` 件、ログ欠落 `0` 件、タイムアウト時は `[ERR-VAL-007]` Fail-Closed となり、サイズ上限超過時は世代ローテーションが動作し、`execute_master_daemon_cycle()` 例外時は `try ... finally` 節が冪等に `save_daemon_state_checkpoint(..., clear_issue=True)` を実行して `in_progress_issues` / `active_sessions` から対象 Issue を解放すること（Issue `#54`/`#92` 統合） |
| `REQ-FNC-013-AC43` | 役割別トークン 2 種（通常用 `GITHUB_DAEMON_TOKEN`・公開専用 `GITHUB_PUBLISH_TOKEN`）および最小環境ホワイトリストを適用し、`legacy_single`・`current_branch`・`AUTONOMOUS_HOST_HYBRID_BRIDGE=1`・旧 3 重フォールバックを廃止した常駐ハーネス環境 | ワーカー／DoD サブプロセス起動環境辞書構築、旧 `GITHUB_PERSONAL_ACCESS_TOKEN` のみ設定時の起動、`GITHUB_DAEMON_TOKEN` のみ設定時の取得／公開要求、および `docker-compose.yml` 検査を実行 | ワーカー／DoD 環境辞書に `GITHUB_DAEMON_TOKEN`・`GITHUB_PUBLISH_TOKEN`・`AUTONOMOUS_GUI_TOKEN`・任意秘密環境変数が `0` 件であること。旧トークン名のみ設定時は非ゼロ終了（Fail-Closed）、`GITHUB_DAEMON_TOKEN` のみ設定時は通常取得成功かつ公開処理が `ERR-ENV-005` 拒否、`docker-compose.yml` は `github-mcp` 境界のみ `GITHUB_PERSONAL_ACCESS_TOKEN=${GITHUB_DAEMON_TOKEN:-}` を写像し `app` には非注入であること |
| `REQ-FNC-013-AC44` | `systemd` 単一スーパーバイザ下（`RestartForceExitStatus=42`）で `start_new_session=True` 起動中の子・孫プロセスを抱える常駐デーモン、および `ops/oci/*.sh`・`ops/systemd/*`・`docs/00_project_charter/05_oracle_cloud_always_free_runbook.md` が配置された環境 | `SIGTERM` 送信、`daemon.stop.signal` 再起動フラグ送信、`<state_dir>/daemon.heartbeat.json` 鮮度確認、`ops/oci/backup_state.sh`・`restore_state.sh`（`age` 公開鍵暗号化＋SHA-256＋`git bundle` 正常系／異常系）、`preflight_check.sh --format json`、および Runbook 検査を実行 | `SIGTERM` 送信時は `os.killpg` で猶予 `15` 秒以内に子・孫プロセス残存 `0` 件で停止・PID 解放、再起動フラグ時は終了コード `42`、稼働中はハートビートを `30` 秒以内に更新（`120` 秒超過で異常検知）すること。バックアップ／復元正常系はハッシュ完全一致、異常系（`age` 未導入・ハッシュ不一致・誤鍵・ロック超過・汚れ作業ツリー/`git stash`・稼働中 PID・非空先）は非破壊・非ゼロ Fail-Closed 終了し、`preflight_check.sh` は JSON スキーマ・終了コード `0`/`1`/`2` を遵守、Runbook は必須 `11` 領域完備かつ Q-09・禁止語違反 `0` 件であること |
| `REQ-FNC-013-AC45` | 組み込みプロバイダ `mistral-vibe`（`MISTRAL_VIBE_CLI_PATH`、`binary_candidates: ["vibe", "vibe.exe", "vibe.cmd"]`、モデル `mistral-5-flash`［既定］/`mistral-5-nano`/`""`、思考レベル `default`/`low`/`high`/`max` のみ）が `scripts/autonomous_config.json` と `get_default_agent_providers()` に9件目として完全一致登録された自律開発環境（`HC-97-01`案A・`HC-97-02`案A・`HC-97-03`案B［#106］・`HC-97-04`案A［#105］確定） | 全11キー `worker_commands`（`--trust --auto-approve --prompt-file "{prompt_file}"`、`--max-price` 非設定）の生成・モック実行、8種危険入力（`"`, `'`, `$HOME`, `` `echo x` ``, `$(echo injected)`, `;`, `|`, `\n`）を含む `stage_a` 実行、終了コード `1`/`2`/`3`/`4` および独立レビュー2工程 JSON 出力検証、`--agent-provider --help` 実行、および `README.md`・`install_guide` 検査を実行 | (1) JSON/Python 全9プロバイダ完全一致、ハードコード `token_map` および `--agent-provider` 固定5件ヘルプが排除され動的導出（循環インポート0件・`--help` 終了コード `0`）であること、(2) `mistral-5-flash`/`high` 指定時は `--model`/`--thinking` 展開、`""`/`default` 指定時は省略、`--max-price` 非含有であること、(3) 危険8種タイトルでコマンド破損・注入マーカー生成 `0` 件かつ一時ファイル本文へ無欠損格納・終了後削除・監査ログ `command_raw` へ `<prompt_file>` マスク記録（ホスト絶対パス・プロンプト本文混入 `0` 件）されること、(4) 非ゼロ終了コード `1`/`2`/`3`/`4` はすべて非成功扱い、終了コード `0` の `review_ai`/`stage_b_review` から契約 JSON（観点1〜6／1〜7）が抽出されること、(5) `README.md`・`install_guide` に Public Preview・オプトアウト/ZDR対象外・`v3.2.9`/確認日 `2026-12-30`・`mistralai/mistral-vibe#1993` 未検証/既知制限・任意実機スモーク手順が明記されること |

## 3.14 REQ-FNC-014 24H365D自律開発運用GUI監視・レポート返答・実行環境隔離監視機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 24H365D自律開発デーモンのIssue・PR・工程・エージェント・モデル・所要時間可視化、日報・週報状態確認およびGUIからの直接コメント返答、実行環境種別（`local` / `local-vm` / `cloud`）と脱獄・境界逸脱監視、およびマルチリポジトリ・複数並行Issue拡張対応を提供するWeb GUI監視ダッシュボード機能 |
| 優先度 | Must |

### 3.14.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-014-AC01` | 対象リポジトリのGitHub Open Issue・PR情報および常駐デーモンの拡張テレメトリ（`daemon_state.json`）が存在する状態 | メンテナーがフルHD（`1920×1080`）モニター上で運用トップ画面（`SCR-008`）を表示 | タブ切替や縦横スクロールなしで、3つの信号計器カード（要対応・日報主役計器、稼働パイプライン進捗、実行環境・隔離安全ランプ）と4列ミニマルカンバン（各カード最大3行で担当ロール・使用モデル・経過時間・進捗バー・環境区分を表示）が同一画面に静穏表示され、詳細操作時のみ1クリックでスライドオーバードロワー（`SCR-009`〜`SCR-011`）が開閉できること |
| `REQ-FNC-014-AC02` | `docs/reports/daily/` および `docs/reports/weekly/` に出力された日報・週報ファイルが存在する状態 | メンテナーがGUIのレポート画面（`SCR-009`）から対象レポートを閲覧し自由記述コメントまたは指示タグ（`[APPROVE: ...]`, `[REJECT: ...]`, `[PRIORITY: #xx]`）を送信 | 返答状態が更新され、対象Markdownファイルのコメント欄へ追記保存されるとともに、指示タグが含まれる場合は `apply_maintainer_feedback` 経由で `daemon_state.json` へ即時反映され、指示タグなしの自由記述コメントの場合は状態管理配列を変更せずコメント本文のみ保存されること |
| `REQ-FNC-014-AC03` | ワーカーセッションが `local`・`local-vm`・`cloud` のいずれかで稼働または終了した状態 | 実行環境監視モジュールが環境状態および4層境界検査（Worktree外パス操作、Docker隔離整合性、危険コマンド、アカウント検証違反）を実行 | 環境監視画面（`SCR-010`）へ環境区分・稼働状態・健全性ステータス（`OK` / `WARNING` / `ESCAPE_DETECTED`）が表示され、境界逸脱検知時は該当ワーカーの停止・隔離処理および相対パスマスク済み監査ログ付き警告表示が実行されること |
| `REQ-FNC-014-AC04` | マルチリポジトリ定義（`repositories[]`）およびリポジトリ別複数並行Issue管理に対応したデータモデル・GUI画面（`SCR-008`, `SCR-011`）が実装されている状態 | 複数リポジトリ定義および各リポジトリ内の複数同時進行Issueを含むテレメトリデータを読み込み | リポジトリ単位の切替・集約表示と各リポジトリ内の複数同時進行Issueカードが破綻なく表示され、既定構成（単一リポジトリ・`max_concurrent_issues = 1`）との100%後方互換性が維持されること |
| `REQ-FNC-014-AC05` | 商用利用可能OSS調査に基づく方式判断記録（`ADR-008`, `ADR-009`）およびGUIセキュリティ制御が定義された状態 | 採用コンポーネントのライセンスとGUIサーバーのセキュリティ検査を実行 | 依存コンポーネントが100%許容型OSSライセンス（MIT / Apache-2.0 / BSD / ISC）であり、ローカルループバック既定バインド・Origin検証・パストラバーサル防止・ホスト絶対パスおよびPII非出力が満たされること |
| `REQ-FNC-014-AC06` | `PBI-027` の設計書・実装・テスト・運用取扱説明書更新が完了した状態 | Dockerコンテナ内で `npm run build`、自動テスト、および `verify_rtm.py` を実行 | ビルドエラー0件、追加・既存テスト全件合格、トレーサビリティ断絶0件・構文違反0件で終了コード0となること |
| `REQ-FNC-014-AC07` | `state_json_path` を指定した常駐デーモンおよび監視GUIサーバー（`SCR-008` / `GET /api/v1/events`）が稼働している状態 | デーモンがIssue選定直後・Stage A・Review Gate・Stage B・DoD実行開始の各工程へ遷移 | 工程遷移ごとに `in_progress_issues` と `active_sessions` が `daemon_state.json` へ原子的にチェックポイント保存され、`dod` 工程の `implement_verify` 写像およびSSE 1秒ファイル更新検知により監視GUIカンバンの作業中レーンへリアルタイム反映され、サイクル終了時にクリアされること |
| `REQ-FNC-014-AC08` | `AUTONOMOUS_HOST_HYBRID_BRIDGE=1` が設定された `host-hybrid` 環境または `docker compose run --rm app` へ委譲される `dod` ステージ、および `auto_quarantine_on_escape`（`true` / `false`）設定下の `active_sessions` が存在する状態 | 監視GUIサーバー（`build_dashboard_snapshot` / `GET /api/v1/environments`）が4層境界検査を実行 | 正規の `host-hybrid` 稼働中セッションは第2層を `WARNING`、Docker委譲 `dod` セッションは `env_type: "local-vm"` かつ第2層 `OK` として `[ERR-ENV-005]` 誤検知せず、真の境界逸脱検知時は `auto_quarantine_on_escape=true` で1回限りの実隔離・プロセス停止・`escalated_issues` 移動・`sandbox_events` 永続化を行い、`false` では非隔離のまま重複抑止検知イベントを記録してGUI警告バナー文言と実隔離状態を一致させること |
| `REQ-FNC-014-AC09` | 引用説明行に `ASM-xxx` または `ASM-001` 例示を含む保留事項0件の旧サンプル日報（`docs/reports/daily/2026-11-07_*.md`）および新規生成日報・週報、または表セル内に確定仮定ID（`ASM-001`）や要判断語を含む未返答日報が存在する状態 | `_parse_report_file` および `build_dashboard_snapshot` を実行 | HTMLコメント・コードフェンス・`>`引用説明行を除外した実本文基準で判定され、保留事項0件の日報・週報は `escalation_count == 0`・`reply_status == "acknowledged"`・平常時 `global_signal_level == "ALL_CLEAR"` となり、表セル内に確定仮定IDを含む未返答日報は引き続き `escalation_count >= 1`・`reply_status == "pending_decision"`・`ACTION_REQUIRED` と判定されること |
| `REQ-FNC-014-AC10` | `daemon_state.json` 読込時に一時的な `PermissionError`・`JSONDecodeError` が発生する状態、および `AUTONOMOUS_HOST_HYBRID_BRIDGE` 未設定の `host-hybrid` 環境または `docker-isolated` / `cloud` 環境の `active_sessions` が存在する状態 | `_load_state_file`、`_resolve_effective_sandbox_policy`、および `_evaluate_sessions_with_auto_quarantine` を実行 | 読込の一時競合時は最大4回リトライ後に正規化済み実状態が復元され、正規 `host-hybrid` セッションは環境変数未設定下でも第2層 `WARNING` として `ERR-ENV-005` 誤隔離およびデーモン強制停止を受けず、`docker-isolated` / `cloud` での無許可 `local` 実行および第1・第3・第4層違反は引き続き `ERR-ENV-005` として隔離されること |
| `REQ-FNC-014-AC11` | `GET /api/v1/config`、`PUT /api/v1/config/repositories`、`SCR-011-C02`、および `SCR-008-C06` が構成された監視GUI環境 | 設定参照・リポジトリ別 `model_name` / `thinking_level` 更新、および `build_dashboard_snapshot` によるカンバン生成を実行 | `GET /api/v1/config` が `agent_providers_catalog` を返却し、`PUT /api/v1/config/repositories` が省略時後方互換を保った上でカタログ登録値をホワイトリスト検証保存（不正時は `ERR-VAL-006`）し、`SCR-011-C02` のプロバイダ連動UIおよび `SCR-008-C06` カンバンカードのモデル・思考レベル（`"default"` 以外時）表示へ反映されること |
| `REQ-FNC-014-AC12` | 監視GUIサーバー（`autonomous_gui_server.py`）およびデーモンプロセスマネージャー（`daemon_process_manager.py`）が `scripts/autonomous_config.json` を読み込む環境 | `daemon.state_file_path`・`daemon.pr_drafts_dir`・`repositories[].state_file_path`・`daily_report.output_dir`・`weekly_report.output_dir` にリポジトリ外脱出パス・絶対パスまたはリポジトリ内カスタム相対パスを設定して各API・スナップショット・レポート閲覧返答・PIDロック解決を実行 | 境界外・絶対パス・NUL文字は `ValueError [ERR-VAL-006]`（HTTP/SSE経由時はHTTP `403` `ERR-VAL-006` JSON、ホスト絶対パス非露出）で遮断され、カスタム相対パス時は生成・GUI閲覧・返答追記（`report_id` プレフィックス種別判定）・状態同期・PIDロック配置が整合すること |
| `REQ-FNC-014-AC13` | 監視GUIサーバー（`autonomous_gui_server.py`）およびフロントエンドSPA（`gui/app.js`）が稼働し、GitHub上のClosed Issue・関連Open/Merged PRとローカル `daemon_state.json` の `completed_issues`・`escalated_issues`・`pr_drafts/` が存在する状態 | オンライン（Closed Issue複数件または0件）・API通信障害または `--no-github-fetch` オフライン・単一/マルチリポジトリ切替の各条件で `build_dashboard_snapshot`・`GET /api/v1/overview`・`buildMinimalCardHtml` を実行 | オンライン時はTTLキャッシュ付きで取得したGitHub Closed Issue（PR要素除外・降順上位 `done_lane_max_items` 件）を一次データソースとして実タイトル・実状態・関連Open/Merged PRを「完了・PR」レーンへ反映し（ローカル残骸 `completed_issues` 補完・`pr_drafts` 誤分類・過去 `escalated_issues` 上書きを抑止、オンライン0件時もローカルへ誤フォールバックしない）、オフライン/障害時のみローカル `completed_issues` へ安全フォールバックし、KPI水増しとフロント完了カード「待機中」誤表示を防ぎつつQ-09（ホストパス・トークン非露出）を満たすこと |
| `REQ-FNC-014-AC14` | 監視GUI（`scripts/autonomous_gui_server.py`）に `stage_b_review` 実行中および `STAGE_B_REVIEW_*` 状態を含む `daemon_state.json` が与えられた環境 | 工程表示・要判断表示・隔離表示を取得 | `stage_b_review` が独立工程として識別表示され、`STAGE_B_REVIEW_ESCALATED` が要判断、`STAGE_B_REVIEW_REJECTED_SKIPPED` が隔離として表示されること |
| `REQ-FNC-014-AC15` | `GET /api/v1/config`、`PUT /api/v1/config/repositories`、および運用設定画面 `SCR-011-C02` が構成された監視GUI環境 | 動的カタログ（`agent_providers_catalog`：`hermes`, `pi`, `llama-server` 等含む）の参照、工程別 `stage_agents` の編集、推奨ハイブリッドプリセット（`HC-55-02` 案A：`A-Plan=medium`, `B2-Arch=high`）適用、および正常/不正設定の保存リクエストを実行 | 正常時は `stage_agents` 検証後に保存・再読込保持され、リポジトリ既定値互換を損なわず、`SCR-011-C02` がカタログ全プロバイダと工程別設定UIを描画し、不正工程キー・型/境界値違反・不正 `endpoint_url` 送信時は HTTP `400`（`ERR-VAL-006`）で保存を拒否すること |
| `REQ-FNC-014-AC16` | 工程分割リレーの各段階（`B1-Req`〜`B6-RTM`, `PBI_APPROVAL_PENDING`）のテレメトリ（工程別実使用プロバイダ/モデル/思考レベルおよびDocker隔離検証証跡）を保持する `daemon_state.json` と `sandbox_monitor` が稼働する環境 | `_map_stage_to_kanban`、`build_dashboard_snapshot`、および `inspect_worker_environment` を実行 | 分割各工程（`B1-Req`〜`B6-RTM`）および `PBI_APPROVAL_PENDING` が適切なカンバン列・進捗率へ写像されて実使用エージェント/モデル情報が維持され、二層Docker隔離ポリシー下での正規ホストCLI＋Docker委譲検証セッションが `ERR-ENV-005` 誤隔離を起こさず Worktree・危険コマンド・アカウント検証の境界監視は継続すること |
| `REQ-FNC-014-AC17` | 監視GUIサーバー（`autonomous_gui_server.py`）が `repositories` 未定義・空配列、`model_name` 省略または `null`（`None`）指定、あるいはプロバイダカタログに存在しない未知プロバイダを含む設定を読み込む環境 | `load_gui_config`、およびカンバンカード生成（`build_dashboard_snapshot`）を実行 | ハードコードされた旧モデル名 `"Gemini 3.8"` ではなく、現行デフォルトプロバイダ（`get_default_agent_providers` / `scripts/autonomous_config.json`）のカタログに存在する有効な既定モデル名（`default_model` 相当）で補完され、未知プロバイダや `null` 指定時も例外を送出せず安全にフォールバック（`""`）し、既存単体テストが全件合格すること |
| `REQ-FNC-014-AC18` | 監視GUIサーバー（`autonomous_gui_server.py`）が `tpl_96_daily_report.md` 拡張後の空スタック・未決 `HUMAN-CHECK` 0件日報および `[RESTACK]` / `[DROP: #xx]` / `[RESOLVE: ...]` を含むコメント返答を処理する状態 | `_parse_report_file` および `append_report_reply_and_sync_state` を実行 | 空スタック・保留0件の拡張日報は引き続き `reply_status == "acknowledged"` かつ `escalation_count == 0` と判定され、`DIRECTIVE_TAG_RE` が引数なし `[RESTACK]` を含む新規ディレクティブを捕捉して `daemon_state.json` へ即時同期すること |
| `REQ-FNC-014-AC19` | `GET /api/v1/config`、`PUT /api/v1/config/repositories`、および運用設定画面 `SCR-011` が稼働し、正本ファイル `scripts/autonomous_config.json` に `daemon.*` と `repositories[]` が管理されている環境 | `branch_strategy`（`"local_stacked"` / `"current_branch"`）、`poll_interval_seconds`、および各リポジトリ設定（`max_concurrent_issues` 含む）の参照・保存、ならびに `SCR-011` UI 操作を実行 | 唯一の変更窓口 `PUT /api/v1/config/repositories` が単一設定更新ヘルパー経由で `scripts/autonomous_config.json`（`daemon.*` と `repositories[0].*` 同期）を原子的更新し、`local_stacked` 時は全有効リポジトリ（`enabled: true`）各 `1`（別リポジトリ間は各 `1` で並行可）、`current_branch` 時は各 `1〜10` かつ**全有効リポジトリ合算 `1〜10`** を強制し、違反・未定義戦略・`bool`/`float`/非数値・境界外は HTTP `400`（`ERR-VAL-006`）でファイル非破壊拒否、不正JSONは `400`、想定外例外は `500`（`ERR-SYS-999`）を返却し、デーモン `RUNNING`/`STOPPING` 中の正当保存（`200`）は `#cfg-save-feedback` へ次回サイクル／再起動後反映案内を表示し、`SCR-011` UI が `branch_strategy` と並行数制約を連動制御すること |
| `REQ-FNC-014-AC20` | `daemon_state.json` の `local_stack[]` に複数層（`ready_to_publish` / `waiting_parent` / `needs_review` / `conflict`）が記録され、監視GUI（`SCR-008` / `SCR-009` / `/api/v1/stack/*`）が稼働している状態 | `GET /api/v1/overview`、`GET /api/v1/stack/{issue_number}/diff`、`POST /api/v1/stack/publish-bottom`、`POST /api/v1/stack/{issue_number}/resolve-review`、`POST /api/v1/stack/{issue_number}/drop`、`POST /api/v1/stack/restack`、および `SCR-008` / `SCR-009` の画面操作を実行 | `GET /api/v1/overview` に層順 `local_stack[]`（`publishable` は最下層かつ `ready_to_publish` かつ未解消 `human_checks` 0件のみ `true`）が統合され、`GET /api/v1/stack/{issue_number}/diff` が最大200ファイル/200KB/2,000行上限・Q-09マスク済み差分（非Git時は `diff_available: false` の200フォールバック、未登録Issueは404 `ERR-NOT-002`）・Stage B 4区分・`HUMAN-CHECK`・非汚染完了コメントプレビューを返し、`POST /api/v1/stack/publish-bottom` が `confirmed: true` かつ最下層以外の要求を HTTP `400`（`ERR-VAL-006`）で拒否しつつ最下層のみ公開＋完了コメント投稿＋自動Restack＋SSE更新通知を行い、排他競合時は HTTP `409`（`ERR-VAL-007`）、`SCR-008`「完了・PR」列上部へ階層グループを表示しクリックで `SCR-009` マージキュー（4タブ・`Layer 1` のみ確認ダイアログ付き公開ボタン有効・`Layer 2` 以降は「Layer 1 反映待ち（ロック中）」）へ遷移できること |
| `REQ-FNC-014-AC21` | `daemon.pid.json` に親デーモンPIDが記録され、`active_sessions[]` に `daemon_in_process`（または親デーモンと同一PID）の未隔離セッションあるいは独立 `worker_subprocess` セッションが `ESCAPE_DETECTED` 状態かつ `auto_quarantine_on_escape: true` で存在する状態 | `_evaluate_sessions_with_auto_quarantine`、`POST /api/v1/environments/{session_id}/quarantine`、または `quarantine_escaped_worker` を実行 | 自動隔離・手動隔離ともに `stop_managed_daemon()` 呼び出しおよび `runtime_daemon["pid"]` フォールバックを行わず、親デーモンPID（`os.getpid()`・`daemon_pid`・`daemon.pid.json`・`runtime_daemon.pid`）および `daemon_in_process` セッションへの `os.kill(..., SIGTERM)` を 0 回に遮断（`no_pid` または `skipped_daemon_pid` で状態隔離のみ実行、手動隔離APIへの不正 `pid` 送信は HTTP `400 ERR-VAL-006` 拒否）し、独立した `worker_subprocess` セッションの場合のみ該当ワーカーPIDへ `SIGTERM` を送出して親デーモン本体は稼働継続すること |
| `REQ-FNC-014-AC22` | `tpl_96_daily_report.md` 由来の未返答日報（Frontmatter `slot: "morning"\|"midday"\|"evening"`・`- **メンテナー指示:** 【未記入】`）および `tpl_97_weekly_report.md` 由来の未返答週報（引用ガイド行 `> ※...`・`- **返答・指示メモ:** 【未記入】`）が存在する状態 | 返答前および `append_report_reply_and_sync_state()` によるGUI返答保存後（`state["report_replies"]` 空状態・返答本文への `"【未記入】"` 語句混入・本文引用への未記入マーカー文字列混入を含む）に `report_has_reply()`・`_parse_report_file()` を実行 | `scripts/generate_reports.py` の単一正本（SSOT）を参照して返答前は日報・週報ともに `report_has_reply() == False` かつ `reply_status != "replied"` と判定され、返答保存時はコメント記入欄セクション内のみ置換（他種別フォールバック時は元ラベル保持）されて未記入マーカー行が0件となり、返答後は `state["report_replies"]` 空状態かつ返答本文に `"【未記入】"` を含んでも `reply_status == "replied"`、また `slot` キーから正規 `slot_label` が解決され、未知 `report_type`・不正/範囲外 `time_jst`・不正 `slot_mapping` は `ValueError`（`[ERR-VAL-006]`）で明示拒否されること |
| `REQ-FNC-014-AC23` | `daemon_state.json` の `human_check_items`・`local_stack[].human_checks`・`pending_escalations`・`pending_pbi_approvals` および未返答日報（同一案件の再掲・別経路解消後旧日報・状態未登録テキストのみを含む）が存在し、監視GUI（`SCR-008`/`SCR-009`）が稼働している環境 | `build_dashboard_snapshot`・`_parse_report_file`・`GET /api/v1/reports`・`POST /api/v1/reports/{report_id}/reply`・および `SCR-009` のレポート切替/チップ挿入/入力プレビューを実行 | KPI（`pending_decisions_count`）と `global_signal_level` から日報テキストスキャン依存を完全撤廃し `get_live_pending_decisions` のユニークID件数のみから算出（単一HC二重計上0件・3通再掲 `1` 件・状態未登録テキストのみ `0` 件/`ALL_CLEAR`・`gui/app.js` `0 件` 表示）、`_parse_report_file` は `replied` → `pending_decision` → `acknowledged`（全記載確定ID解消時は `resolved_elsewhere: True`）を純粋導出し、`GET /api/v1/reports` が `POST /reply` と同一の6キー `synced_state` を返却し、`appState.lastSyncedState` によりレポート切替/チップ/入力時の状態リセット0件かつ全6タグ＋`comment_persists_to_markdown` プレビューが動作すること |
| `REQ-FNC-014-AC24` | `repositories[]` に異なる `state_file_path` を持つ2件以上の有効リポジトリが登録され、`GET /api/v1/config` / `PUT /api/v1/config/repositories`・`gui/app.js`（`SCR-011`/`SCR-012`）が構成された監視GUI環境 | 2件目の状態ファイル更新後に `_get_state_file_signature()`・`build_dashboard_snapshot()`（`ALL` および2件目指定）・`execute_local_stack_gui_action()`・`PUT /api/v1/config/repositories`（2件目稼働中含む）・`GET /api/v1/config`・`SCR-011`/`SCR-012` 描画を実行 | `_get_state_file_signature()` が全有効 `repositories[]` の重複排除済み状態ファイル署名を監視し、`build_dashboard_snapshot()`（`ALL`/2件目指定）が2件目の `pending_human_checks`・`live_pending_decisions`・`pending_reports_inbox`・`recent_sandbox_events`・`local_stack`・`stack_head_branch`・`published_stack_history_count` を漏れなく反映し、設定JSONおよびAPIレスポンスの `daemon` から重複6キーが完全除去され、2件目稼働中保存時も `daemon_running=true`/`restart_required=true` が返却され、`SCR-011`/`SCR-012` が `repositories[]` 正本かつ未取得・欠損時は `"-"` 等の非誤認表示で描画されること |
| `REQ-FNC-014-AC25` | `active_sessions[]` に `env_type` が欠損・空文字・非正規値のセッションが存在し、`repositories[].env_policy="local-vm"` に設定された監視GUI環境（`SCR-008`/`SCR-010`） | `load_gui_config()`・`PUT /api/v1/config/repositories`（不正 `env_policy`）・`GET /api/v1/environments`（正常および不正 `?env=` クエリ）・`build_dashboard_snapshot()`・`gui/app.js` カンバン/環境監視描画を実行 | `load_gui_config()` と `PUT /api/v1/config/repositories` が明示不正 `env_policy` を無言 `"local-vm"` 上書きせず `[ERR-VAL-006]`（HTTP 400）で拒否し、不正 `?env=` クエリ（`all`/`unknown`/正規3値以外）も HTTP 400 `[ERR-VAL-006]` で拒否し、欠損・非正規 `env_type` セッションでは `env_policy` 偽装も監視側環境での上書きも行わず `env_type="unknown"`・`by_env_type.unknown` 計上・既存 `boundary_checks["docker_isolation"]` の `ESCAPE_DETECTED`（`[ERR-ENV-005]`、Fail-Closed隔離、`HC-76-01` 案A）となり、カンバンカードおよび `SCR-010` が `"local-vm"` と誤認表示せず `"unknown"` / `"-"` を表示すること |
| `REQ-FNC-014-AC26` | 監視GUIサーバー（`scripts/autonomous_gui_server.py`）において、`daemon_state.json` の `in_progress_issues` および `active_sessions` に Open Issue 一覧外の外部クローズ済み Issue が残留し得る状態（死亡PIDと生存PIDの同一Issue混在・隔離済みセッション・`escalated_issues` が混在） | `build_dashboard_snapshot()` をオンライン取得成功（正常 `[]` 含む）、API取得失敗、および `fetch_github=False` の各条件で実行 | (1) API取得時は `fetch_open_issues_from_github(..., raise_on_error=True)` を独立 `try/except` 境界で呼び出して失敗時の `[]` TTLキャッシュ汚染を防止すること、(2) `open_issues_online=True` 時は `active_sessions` 全件走査の共通SSOT生存・隔離判定ヘルパー（全 `repo_id` 横断生存保護、`HC-76-02` 案B）に基づき、`open_issue_nums`/`escalated_set`/`completed_set` 外かつ生存中非隔離 `RUNNING` セッションを持たない外部クローズ済み Issue を `effective_in_progress_set` および `effective_active_by_issue` の非隔離エントリから除外し、ローカル補完 `state: "open"` カード生成・`"実行中"` 描画・`in_progress_count`/`active_workers_total` 過大計上を抑止（隔離済みセッションは監査表示のため保持）すること、(3) `repo_open_count` は `if open_issues_online:` で判定して正常 `[]` 時に `0` とし、`open_issues_online=False` 時は従来のローカル補完表示を維持し、`daemon_state.json` への解放書込は行わないこと（`HC-76-03` 案A） |
| `REQ-FNC-014-AC27` | 監視GUIサーバー（`scripts/autonomous_gui_server.py`）において、マルチリポジトリ設定更新 API（`PUT /api/v1/config/repositories`）およびダッシュボード表示集計を実行できる状態 | 不正/重複設定に対する `PUT /api/v1/config/repositories` 実行、および異 `repo_id` 生存 `RUNNING` セッションのみが残留する状態での `build_dashboard_snapshot()` 実行 | (1) `_update_repositories_config` は正規化前の生入力 `repositories[]` に対して共通SSOT検証（`repo_root` 指定）を実行し、重複・欠落・型不正・空文字・空白のみを HTTP `400 ERR-VAL-006`、絶対パス・ルート外脱出・`制御文字(NUL)` を HTTP `403 ERR-VAL-006` で保存前に拒否し、`DEPRECATED_DAEMON_KEYS` を SSOT 参照すること、(2) `build_dashboard_snapshot()` は `alive_running_issues_all_repos` による異 `repo_id` 横断保護を撤廃し、自 `repo_id`（`.casefold()` 一致または未設定）の生存 `RUNNING` セッションおよび隔離済みセッションのみを保護対象とすること（`HC-78-01`/`HC-78-03` 案A） |
| `REQ-FNC-014-AC28` | 監視GUIサーバー（`scripts/autonomous_gui_server.py`）の REST ハンドラおよび SSE ハンドラ（`GET /api/v1/events`）において、`ERR-VAL-006` が発生し得る状態 | パス境界・`制御文字(NUL)` 違反または入力検証違反（ルート自身指定・重複・欠落・型不正・空・空白）を REST/SSE 双方へ送信 | 双方とも共通ヘルパー `_resolve_err_val_006_http_status()` 経由で HTTP `403`／HTTP `400` を一致返却し、判定4キーワードの二重定義が `0` 件であること |
| `REQ-FNC-014-AC29` | 監視GUIサーバー（`scripts/autonomous_gui_server.py`）およびフロントエンド（`gui/index.html`, `gui/app.js`, `gui/styles.css`）が稼働し、終了済み/無効PIDセッション・孤立 `in_progress_issues`・隔離済みセッション・生存中PIDセッション・`emitted_reports` が混在し得る状態 | `POST /api/v1/state/cleanup-stale`、`POST /api/v1/state/in-progress/{issue_number}/release`、`GET /api/v1/environments`、`GET /api/v1/overview` および `SCR-008`/`SCR-010` 操作を実行 | (1) `cleanup-stale` は `confirmed: true` 必須（`HC-81-03` 案A、欠落/`false`/非 `bool` は HTTP `400 ERR-VAL-006`）かつ明示 `repo_id` を暗黙フォールバックせず検証し、生存中PID・異 `repo_id` セッション・`emitted_reports`/`completed_issues`/`escalated_issues` を保持しつつ死亡/無効PIDの非隔離 `RUNNING` セッションと孤立ロックを回収（`include_quarantined: false` 既定で隔離済み保持、`true` 時のみ死亡/無効PID隔離済みも削除、`HC-81-01` 案A）、0件時は `200 NO_OP` で書込/監査/SSE非発生、更新時は監査 `STALE_SESSION_CLEANED_BY_GUI`・原子的保存・SSE通知を行うこと、(2) `in-progress/{issue_number}/release` は正整数（`^[1-9][0-9]*$`）・`reason`（文字列・500文字以内）を検証し、不在時は `404 ERR-NOT-002`、生存中PID残存時は `force` 等の迂回なく常に `409 ERR-VAL-007` 拒否（`HC-81-02` 案B）、隔離済みのみ残存時は `200 NO_OP`、解除時は監査 `IN_PROGRESS_LOCK_RELEASED_BY_GUI`・原子的保存・SSE通知を行うこと、(3) `GET /api/v1/environments` および `GET /api/v1/overview` が `is_stale`/`cleanable_by_default`/`stale_reason`（5段階優先順位）・`in_progress_locks`・`stale_session_count`/`quarantined_stale_count`/`orphan_lock_count`（`orphan_lock_count` は `stale_reason == "no_active_session"` 単一定義）を返却し、`SCR-010`/`SCR-008` に「スタール（プロセス不在）」バッジとインライン確認ダイアログ付き操作を提供すること |
| `REQ-FNC-014-AC30` | 運用監視 GUI サーバー（`scripts/autonomous_gui_server.py`）において、`AUTONOMOUS_GUI_TOKEN` 必須化（fail-closed）・`?token=` クエリ認証廃止・`fetch` ストリーミング＋`Authorization: Bearer` SSE・全経路 URL デコード正規化 `req_path` 判定統一（SSE 経路含む、Issue `#91` 統合）・`Host` 暗黙信頼廃止・変更系厳密 `Origin` 照合を適用した状態 | トークン未設定起動、無認証リクエスト、クエリトークン SSE、URL エンコード経路（`/%61pi/...`・`/api/%761/...`）、認証なし `publish-bottom`、未許可 `Origin`、Bearer 付き `fetch` SSE、および `GET /healthz` を送信 | 未設定起動は非ゼロ終了、不正系全件が HTTP `401` または `403`（トークン値ログ非出力）、Bearer 付き `fetch` SSE と `GET /healthz` のみ HTTP `200` で応答すること |
| `REQ-FNC-014-AC31` | 案A-Unified 構成（`marp-gui.service` / `marp-daemon.service`、直接 `Popen` spawn・遅延自己再起動廃止）と極薄版 `scripts/launch_gui_desktop.ps1` が構成された状態 | GUI からサーバー停止（`shutdown` / `SIGTERM`）・再起動（`restart`）、停止中デーモン起動（`POST /api/v1/daemon/start`）、稼働中デーモン停止／再起動（`daemon.stop.signal`）、および `launch_gui_desktop.ps1` を実行 | サーバー停止=`0`・サーバー再起動=`42`（HTTP `200` 応答後）、デーモン起動は `shell=False` 固定引数 `systemctl start marp-daemon` のみ呼出、デーモン再起動シグナルは終了コード `42`、`launch_gui_desktop.ps1` は接続先 `/healthz` 確認後にブラウザ起動のみ行うこと |
| `REQ-FNC-014-AC32` | `agent_providers_catalog` に `mistral-vibe`（`mistral-5-flash`/`mistral-5-nano`/`""`、思考レベル `default`/`low`/`high`/`max` のみ）を含み、`gui/app.js` の固定8件フォールバック配列を廃止し、`SCR-012-C03` を読み取り専用サマリー（`PBI-063`）として維持した監視GUI環境 | `SCR-011-C02` / `PUT /api/v1/config/repositories` で `mistral-vibe` を設定・保存・再読込し `SCR-012-C03` を表示、未対応思考レベル（`medium`/`xhigh`/`none`/`off`）・未登録モデル（`"unknown-model"`）の保存および `validate_daemon_start_params()` への廃止3キー送信、`build_daemon_preflight_report()`（未導入/導入済）、および `CHK-03` 抽出を実行 | (1) 既定プロバイダおよび推奨ハイブリッドプリセット非変更のまま保存・再読込・`SCR-012-C03` サマリー反映（重複入力なし）が成立すること、(2) 未対応思考レベル・未登録モデルおよび起動API廃止3キーが全経路で `[ERR-VAL-006]` 拒否され GUI 上にも未対応選択肢が表示されないこと、(3) 未導入時は `cli_available: false`＋導入案内、導入済時も `cli_guidance` に「バイナリ検出のみでは認証・プラン可否を保証できないため `/model` で確認」する注意が含まれ認証情報・ホスト絶対パスが `0` 件であること、(4) `CHK-03` が `--model`/`--thinking` を正本テンプレート駆動で抽出・照合しプロンプト本文・認証情報・一時ファイル絶対パスが非混入であること |

## 3.15 REQ-FNC-015 監視GUIデスクトップアプリ風ワンクリック起動およびGUIからのデーモン起動・終了制御機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | ネイティブアプリ化を行わずにWeb App ManifestおよびOS別ワンクリックランチャーで監視GUIをデスクトップアプリ風に起動し、監視GUI（`SCR-008`および`SCR-012`）から24H365D自律開発デーモンのプリフライト確認・開始・安全終了・マスク済みリアルタイムログ閲覧を完結させる機能 |
| 優先度 | Must |

### 3.15.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-015-AC01` | デスクトップショートカット作成スクリプトによりOSデスクトップ上へ監視GUI起動アイコンが配置され、かつGUIサーバーが未起動の状態 | メンテナーがデスクトップアイコンを1回クリック | GUIサーバーが自動起動されてヘルスチェック通過後（30秒以内）にChromeまたはEdgeのアプリウィンドウ（未導入時は既定ブラウザ）で `http://127.0.0.1:8787/` の監視GUIが表示され、既にGUIサーバーが稼働中の場合は二重起動せず既存稼働中GUIへ即座に接続されること |
| `REQ-FNC-015-AC02` | 監視GUI（`SCR-008`）が表示されており24H365Dデーモンが停止中の状態 | メンテナーがGUI上のデーモン制御ドロワー（`SCR-012`）からプリフライト確認（アカウント検証状態・CLIプロバイダ検出可否・安全上限・実行モード選択）を確認して開始ボタンを押下 | `POST /api/v1/daemon/start` がホワイトリスト検証済みパラメータのみを `shell=False` で起動し、PID排他ロックが取得され、GUIの稼働ランプとSSEスナップショットが「デーモン稼働中」へ遷移するとともにマスク済みリアルタイムログが閲覧できること |
| `REQ-FNC-015-AC03` | 監視GUI経由で24H365Dデーモンが稼働中の状態 | メンテナーがGUI上のデーモン終了ボタンを押下 | `POST /api/v1/daemon/stop` がグレースフル停止シグナルを送信して進行中処理を破損させず安全終了（タイムアウト15秒超過時のみ確認付き強制終了を許可）し、稼働ランプが「停止中」へ遷移してPIDロックが解放されること。また、デーモン稼働中にGUIウィンドウのみを閉じた場合はバックグラウンドデーモンが停止せず継続稼働すること |
| `REQ-FNC-015-AC04` | デーモン制御API（`GET /api/v1/daemon/status`, `POST /api/v1/daemon/start`, `POST /api/v1/daemon/stop`）が稼働中の状態 | 不許可OriginからのCSRF試行、無効なBearerトークン、未登録プロバイダ名またはシェルメタ文字を含む不正パラメータ、または稼働中の二重起動リクエストを送信 | それぞれHTTP `403`・`401`・`400`（`ERR-VAL-006`）または `409`（`ERR-VAL-007` 二重起動拒否）で安全に遮断され、レスポンスおよびログにホスト絶対パス・トークン・個人実名が1件も含まれないこと |
| `REQ-FNC-015-AC05` | 監視GUIがDockerコンテナ内またはクラウド想定環境で起動されホスト側CLIバイナリが不在の状態 | メンテナーがGUIでデーモン状態およびプリフライト確認を開く | CLI未導入による空振り成功を起こさずプリフライト診断結果（未検出CLI名・導入手順・シミュレーション試験モード切替）が明示表示され、既存のWeb SPA資産・端末非依存性・クラウド拡張性が維持されていること |
| `REQ-FNC-015-AC06` | `PBI-028` の設計書・実装・テスト・運用取扱説明書更新が完了した状態 | Dockerコンテナ内で `npm run build`、自動テスト、および `verify_rtm.py` を実行 | ビルドエラー0件、追加・既存テスト全件合格、トレーサビリティ断絶0件・構文違反0件で終了コード0となること |
| `REQ-FNC-015-AC07` | 旧世代または別リポジトリの常駐GUIサーバーが稼働中の状態、および Origin検証・Bearer認証・24H365Dデーモン稼働状態管理が有効な監視GUI環境 | `ensure_gui_server_running` による起動、ならびに `POST /api/v1/server/shutdown` / `POST /api/v1/server/restart`・`gui_desktop_launcher.py stop` / `launch --restart`・`dev.ps1` / `dev.sh` の `gui-stop` / `gui-restart`・`SCR-012` 制御UIを実行 | `GET /healthz` がホスト絶対パス非露出の `code_signature`・`repo_root_digest`・`pid`・`execution_mode` を返却し、旧世代・別リポジトリ検知時は安全停止後に最新サーバーへ自動再起動され、不許可Origin（`403`）・無効Bearerトークン（`401`）・デーモン稼働中未確認要求（`409` `ERR-VAL-007`）を遮断した上で確認済み停止・再起動が安全に完了すること |
| `REQ-FNC-015-AC08` | 監視GUIのデーモン制御ドロワー（`SCR-012-C03`）、`GET /api/v1/daemon/status`、および `POST /api/v1/daemon/start` が稼働中の環境 | プロバイダ・モデル・思考レベルの連動選択、任意 `?provider=` 付きプリフライト取得、および `model_name` / `thinking_level` を含む起動リクエストを実行 | `GET /api/v1/daemon/status` が `preflight.provider_catalog` を返却（不正 `?provider=` は `400 ERR-VAL-006`）し、`SCR-012-C03` の `#daemon-opt-model` と `#daemon-opt-thinking` が選択プロバイダ・モデルへ動的連動し、`POST /api/v1/daemon/start` がカタログホワイトリスト検証通過後に `shell=False` で `--model-name`・`--thinking-level` を伝播して `started_options` に記録し、未登録値やメタ文字混入時は HTTP `400`（`ERR-VAL-006`）で遮断すること |
| `REQ-FNC-015-AC09` | 監視GUIのデーモン制御ドロワー（`SCR-012`）および起動API（`POST /api/v1/daemon/start` / `validate_daemon_start_params`）が構成され、設定正本が `scripts/autonomous_config.json` へ一本化された環境 | `SCR-012` の表示、および実行時フラグ（`simulate_workers`, `fetch_github`）またはAPI後方互換パラメータ（`agent_provider`, `model_name`, `thinking_level`, `poll_interval_seconds`, `max_concurrent_issues`, `github_repo`）付きの起動要求を実行 | `SCR-012` から重複設定入力欄を廃止して正本設定の読み取り専用サマリー＋`SCR-011` 誘導導線へ一本化し、`POST /api/v1/daemon/start` は省略時 `scripts/autonomous_config.json` の正本値を参照して起動するとともに、指定値・省略値の双方に対して `branch_strategy` リポジトリ単位制約（`local_stacked` 時は `1` 固定）および全有効リポジトリ合算物理上限（`1〜10`、`bool`/`float`/境界外拒否）を適用して違反時は HTTP `400`（`ERR-VAL-006`）でサブプロセス起動を阻止すること |
| `REQ-FNC-015-AC10` | `daemon.pid.json` のパス解決・読込（`bool`型除外）・排他取得・自己所有解放が共通SSOTモジュールへ統一され、CLI直接起動により24H365Dデーモンが稼働中である環境 | 監視GUI（`get_daemon_runtime_status` / `GET /api/v1/daemon/status`）、起動要求（`start_managed_daemon` / `POST /api/v1/daemon/start`）、停止要求（`stop_managed_daemon`）、および生テレメトリ検証（`CHK-01`）を実行 | `get_daemon_runtime_status` が CLI起動中デーモンを `running: true`, `state: "RUNNING"`, `managed_by_gui: false` として正確に検知し、GUIおよび別CLIからの 2 台目起動要求を `[ERR-VAL-007]`（GUI HTTP `409` / CLI終了コード `2`）で確実に拒否し、グレースフル停止と `CHK-01` 整合（`MATCH` または `--simulate-workers` 時 `WARN`）が成立すること |
| `REQ-FNC-015-AC11` | `scripts/autonomous_config.json` に `repositories[].stage_agents`（0件・1件以上・複数リポジトリ）が保存され、`SCR-012`・`GET /api/v1/daemon/status`・`POST /api/v1/daemon/start` が構成されている環境 | `SCR-012` 表示および `build_daemon_preflight_report`（プレビュー未指定および `?provider=` 指定）、ならびに `POST /api/v1/daemon/start` / `start_managed_daemon`（通常フラグのみ指定および `agent_provider` / `model_name` / `thinking_level` 指定）を実行 | `POST /api/v1/daemon/start` および `validate_daemon_start_params` は `agent_provider`・`model_name`・`thinking_level` の起動時上書き受付を廃止して HTTP `400`（`[ERR-VAL-006]`）で拒否し、通常起動時は `--agent-provider`・`--model-name`・`--thinking-level` を一切付与せず `scripts/autonomous_config.json` 正本継承（`override_mode: "ssot_config"`）で起動し、`build_daemon_preflight_report`（プレビュー未指定時）は標準9工程で実使用される全ユニークプロバイダ集合（0件時は既定プロバイダ）の検出可否を統合判定して全件利用可能時のみ `cli_available: true` / `simulate_recommended: false`（1件以上未検出時は `cli_available: false` / `simulate_recommended: true` かつ不足工程案内）を返し、`SCR-012` 読み取り専用サマリーへ `stage_agents` 適用状況とプリフライト結果が表示されること |
| `REQ-FNC-015-AC12` | `local_stack[]` に未解消 `human_checks` を保持する Issue（`needs_review` および `conflict` の各状態）と対応するトップレベル `human_check_items` が存在する監視GUI環境 | `POST /api/v1/stack/{issue_number}/resolve-review`（`execute_local_stack_gui_action`）および `resolve_stacked_branch_human_checks` を実行 | `needs_review` 対象では共通ヘルパー `resolve_human_checks_in_state`＋`normalize_daemon_state` 経由で `human_check_items[].status == "resolved"`（`resolved_at_jst` 常時付与）・`local_stack[].resolved_human_checks` 履歴分離遷移・重複排除ソート済み `approved_ids` / `resolved_hc_ids` 同期が完了し、直後のダッシュボードおよび日報生成で保留中 HC が 0 件となること。また直接 API / CLI 呼出時は `status == "conflict"` エントリに対する `ValueError` 拒否契約を維持すること |
| `REQ-FNC-015-AC13` | `scripts/autonomous_config.json` の `gui_server.host` / `gui_server.port`（正常境界値 `1`〜`65535`）が変更され、`allowed_origins` が未指定または明示指定された環境 | CLI引数 `--host` / `--port` 未指定で `autonomous_gui_server.py`（`create_gui_http_server`/`serve_gui`/`main`）・`autonomous_dev_loop.py serve-gui`・`gui_desktop_launcher.py`（`launch`/`health`［`--repo-root` 対応］/`stop`）・`launch_gui_desktop.{ps1,sh}`・`dev.sh` のバインド設定解決を実行（異常 `host`/`port` 検証含む） | すべての起動経路が `gui_server.host` / `gui_server.port` の正本値を使用して `gui/app.js` の表示値と一致し、`allowed_origins` 未指定時は `http://{host}:{port}`（`127.0.0.1`↔`localhost` 対含む）を自動導出して明示指定時は尊重し、不正 `host`（非文字列・空文字・空白・制御文字/危険文字/スキーム混入）および不正 `port`（`0`, `-1`, `65536`, `bool`, 非整数）は `[ERR-VAL-006]` で拒否すること |
| `REQ-FNC-015-AC14` | `repositories[0].stage_agents` に異種プロバイダ（`pi`, `local-llm`, `llama-server` 等）が設定され、`raw_telemetry_collector.py` の `config_obj["daemon"]["agent_providers"]` 軽量CLI仕様投影・`raw_command_audit.jsonl`・`CHK-03` が稼働する環境（`execution_scope="docker-container"` 維持） | `CHK-03` を (a) `stage_agents` 工程（`startup_opts` 非継承）、(b) `pi` `--thinking`、(c) `local-llm` 明示/`default_model` 展開、(d) `llama-server` HTTP明示/空モデル `()`/CLIフォールスルー、(e) カスタムテンプレート（スペース/`=`/クォート）、(f) `worker_review_gate` 混入、(g) `config_obj.parse_error`、(h) モデル/思考レベル未抽出、(i) 既存OS実PID不一致ケースで実行 | (a)〜(e) が正本定義のみで正確に値抽出・一致/不一致判定され、(f) の `worker_review_gate` は `latest_worker_command` から除外され、(g) `parse_error` および (h) 未抽出は未検査スルーせず **`MISMATCH`**（`HC-76-02` 案A）となり、(i) 既存OS実PID `--model-name opus` 不一致 `MISMATCH` および `execution_scope="docker-container"` が維持されること |

## 3.16 REQ-FNC-016 24H365D運用監視GUI生データリアルタイム監視・真実性検証機能

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 概要 | 24H365D運用監視GUI（`SCR-008`）の簡潔な常時表示を維持したままオンデマンドで専用ドロワー（`SCR-013`）を開き、実実行コマンド台帳・PowerShell/コンソール生出力・Docker仮想環境/実処理/諸条件・生成AI/Git履歴/GitHub API実レスポンス時刻・ホストPCプロセス/通信/負荷の各種生データと7軸真実性クロスチェック結果および各プローブの実行証跡（コマンド・時刻・rc・所要ms）を読み取り専用で検証できる機能 |
| 優先度 | Must |

### 3.16.1 受入基準

| 受入基準ID | Given（前提） | When（操作） | Then（観測可能な期待結果） |
| :--- | :--- | :--- | :--- |
| `REQ-FNC-016-AC01` | `scripts/raw_telemetry_collector.py` のコマンド監査・コンソール記録機能および `.gitignore` が設定された状態 | デーモン・ワーカー・DoD・起動ランチャーのコマンド実行イベントと標準出力/エラー出力行を記録し、最大件数（500件/1,000行）超過およびシークレット・ホスト絶対パス混入入力を付与 | `docs/reports/raw_command_audit.jsonl`（各出力上限16KB）および `docs/reports/raw_console_output.log` へ自動ローテーション付きで記録され、シークレット値とホスト絶対パスが `<redacted-token>` / `<masked-path>` へマスクされ、かつ両ファイルが `.gitignore` により追跡対象外となること |
| `REQ-FNC-016-AC02` | Docker生ステータスプローブ関数がモック注入または実Docker CLI経由で呼び出される状態 | Docker稼働中で通常コンテナおよび `Privileged=true` または `docker.sock` マウント付きコンテナが存在する場合と、Docker未起動または5秒タイムアウトが発生した場合を実行 | 正常時は `docker info`・`ps -a`・`top`・`stats`・`inspect` の生データと諸条件フラグ（`Privileged`, `NetworkMode`, `Mounts` 内の `docker.sock` 検出含む）が取得され、失敗時は `probe_meta.status` が `UNAVAILABLE` または `TIMEOUT` となり実行コマンド・終了コード・エラー詳細が偽装なく返却されること |
| `REQ-FNC-016-AC03` | `autonomous_config.json`・`daemon.pid.json`・`daemon_state.json`・`git log -n 10`・`git worktree list`・GitHub APIテレメトリ・`raw_command_audit.jsonl` が存在する状態 | 生成AI/Git/GitHub API生ステータスプローブおよび7軸真実性クロスチェックを実行し、正常一致ケースと意図的乖離ケース（PID不在、`--simulate-workers` 稼働、モデル・思考レベル不一致、`state` 鮮度超過、`Privileged`/`docker.sock` 検知、カンバンと `git log` 乖離、GitHub API未取得/エラー）を検証 | 設定・PID実体・`state` 鮮度・`git log`・Worktree・GitHub API実レスポンス時刻・実CLIコマンドの生データが取得され、一致項目は `MATCH`、乖離項目は `MISMATCH` または `WARN`（未取得時は `UNAVAILABLE`）として根拠値付きで判定されること |
| `REQ-FNC-016-AC04` | ホストPC生ステータスプローブ関数がWindowsホスト・Linuxホスト・Dockerコンテナ内部を模擬または実実行する状態 | CPU/メモリ使用率、稼働プロセス一覧（上位100件）、ネットワーク接続一覧の取得を実行 | 実行環境に応じた `execution_scope`（`host-windows` / `host-linux` / `docker-container`）が明示され、OSコマンドまたは `/proc` 由来の生出力（Windows非特権 `CommandLine` 取得制限の区別含む）と `LISTEN` / 非ループバック外部 `ESTABLISHED` に分類された接続情報およびプローブ証跡が返却されること |
| `REQ-FNC-016-AC05` | `GET /api/v1/raw-telemetry` エンドポイントおよび監視GUIの `SCR-013` ドロワーが稼働している状態 | 認証なし/あり・有効クエリ/不正クエリでAPIを呼び出し、GUI上で `SCR-008` から `SCR-013` を開いて7軸クロスチェック・各領域タブ・検索・自動更新トグル（閉鎖時停止）・JSONエクスポートを操作 | APIは認証（`401`）とクエリ検証（不正時 `400 ERR-VAL-006`）を強制しつつシークレット/ホストパス非露出でJSONを返却し、GUIは全領域の生データ（`git log` 照合およびGitHub API実レスポンス時刻含む）と取得証跡を描画してドロワー閉鎖時に自動更新を停止すること |
| `REQ-FNC-016-AC06` | `PBI-046` の設計図書差分更新・全行直上平易コメント規則準拠実装・回帰テスト追加が完了した状態 | Dockerコンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `verify_rtm.py` を実行 | ビルドエラー0件、既存および追加テスト全件合格、トレーサビリティ断絶0件・設計図書構文違反0件（終了コード0）となること |
| `REQ-FNC-016-AC07` | 既存単体テスト3ファイル（計9箇所のモック実行呼び出し）が一時ディレクトリへ分離された状態（署名・ダイジェスト再計算は一時ルート基準） | Dockerコンテナ内で対象3テストおよび全 `unittest` を実行 | 全テストが終了コード `0` で合格し、実行前後で実リポジトリの `docs/reports/raw_command_audit.jsonl` および `raw_console_output.log` の存在状態・サイズ・SHA-256ハッシュが完全一致（差分 `0` バイト）すること |
| `REQ-FNC-016-AC08` | `AUTONOMOUS_DISABLE_RAW_TELEMETRY` 環境変数および `unittest` 実行時のハーネス実リポジトリ既定生ログ保護ガードが `scripts/raw_telemetry_collector.py` の単一入口へ実装された状態（境界検証先行） | 真値（`1`/`true`/`yes`/`on`）・偽値/未設定・境界外パス・`unittest` 下での実リポジトリ既定生ログパス書込（未指定/明示指定双方）および一時ディレクトリ書込を実行 | 境界外パスは抑止フラグ有効時でも拒否され、真値抑止時は `suppressed: True` / `reason: "disabled_by_env"`（コンソールは `""`）、`unittest` 実リポジトリ書込時は `suppressed: True` / `reason: "blocked_unittest_real_repo_write"`（コンソールは `""`）を返してファイルが一切変更されず、一時ディレクトリへの通常テスト書込は影響なく成功すること |
| `REQ-FNC-016-AC09` | ローカル生ログ初期化の単一SSOT関数、CLI `reset-raw-telemetry`、GUI `POST /api/v1/raw-telemetry/reset`、および `SCR-013` のインライン確認ダイアログ（`window.confirm` 不使用）が実装された状態 | 有効 `target`（`commands`/`console`/`all`）・未存在ファイル・不正 `target`・CLI `OSError`・GUI未認証/不正Origin/URLエンコード`/api/`経路/不正JSON/非dict/`confirmed` 厳格 `True` 以外で各経路を呼び出す | 有効値時は指定ファイルのみ安全に削除（未存在時は `missing_files` 計上で冪等成功・相対POSIXパスのみ返却）され、不正値・未確認（文字列 `"false"` 等含む）・不正JSON/非dictは `ERR-VAL-006`（CLI終了コード `2` / GUI HTTP `400`）、CLI `OSError`/未定義例外は `[ERR-SYS-999]`（終了コード `1`）、未認証（URLエンコード経路含む）は HTTP `401`、不正Originは HTTP `403` で拒否されること |
| `REQ-FNC-016-AC10` | 全 `tests/*.py` を `ast` 静的走査する回帰テストが追加された状態 | Dockerコンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、`verify_rtm.py`、および Q-09 衛生検査を実行 | テスト内で対象7関数（`execute_stateless_worker_stage`/`ensure_gui_server_running`/`launch_gui_desktop_app`/`start_managed_daemon`/`stop_managed_daemon`/`append_raw_command_audit`/`append_raw_console_line`）へ `REPO_ROOT`（直接・別名・位置/キーワード引数）を渡す箇所が `0` 件であり、ビルド・テスト・RTM 検証・Q-09 検査がすべて終了コード `0`・違反 `0` 件であること |

# 4 非機能要件

## 4.1 REQ-NFR-001 可用性・信頼性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | 可用性 |
| 要求レベル | 単一ブラウザSSOT解決（`CHROME_PATH` → `PUPPETEER_EXECUTABLE_PATH` → 両者未設定時のみLinux `/usr/bin/chromium`、明示指定無効時は即時 `[ERR-ENV-004]` Fail-Closed、旧キャッシュ走査および `puppeteer.executablePath()` 廃止、モジュール読込時は非クラッシュの遅延評価）、非対話Marp実行ハング防止（`--no-stdin`）および終了コード伝播、デーモン異常終了後の終了済みPID孤立セッション・`in_progress_issues`自動回収によるデッドロック防止、およびCLI/GUI共通の単一PIDロックSSOTによる二重起動防止と自動/手動隔離時の親デーモン本体誤殺完全防止 |
| 検証基準 | `CHROME_PATH` / `PUPPETEER_EXECUTABLE_PATH` 未指定のLinuxコンテナ内でのビルド・検証成功、明示非実在パス指定時の即時 `[ERR-ENV-004]` 失敗、死亡PID残留状態ファイルからの自動回収・次Issue遷移テスト合格、ならびにCLI起動二重起動拒否・自動隔離時親デーモン生存確認テスト合格 |

## 4.2 REQ-NFR-002 性能・拡張性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | 性能・拡張性 |
| 要求レベル | 20ページ規模スライドにおいてPDF生成30秒以内、PPTX変換60秒以内（p95） |
| 検証基準 | Dockerコンテナ内での処理時間計測 |

## 4.3 REQ-NFR-003 運用・保守性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-002` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | 運用・保守性 |
| 要求レベル | 全ソースコードに対する全行直上平易コメント規則の100%適用とZod入力検証 |
| 検証基準 | レビューおよび単体テスト |

## 4.4 REQ-NFR-004 移行性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | 移行性 |
| 要求レベル | 標準Markdown、PDF、ネイティブPPTXの3形式出力によるオープン性の確保 |
| 検証基準 | 生成成果物の互換性検証 |

## 4.5 REQ-NFR-005 セキュリティ・プライバシー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-002` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | セキュリティ |
| 要求レベル | 個人実名、ホスト固有絶対パス、秘密鍵の混入0件、Gitフック遮断、MCPサーバー入力（`fileId`・`filenamePrefix`・`markdownPath`）の識別子検証・許可ディレクトリ境界包含・シンボリックリンク脱出防御とエラー応答へのホスト絶対パス非露出、24H365D自律開発デーモン稼働中のリモート `origin` への `git push`・GitHub PR 自動作成の全面遮断による試行錯誤履歴非公開化、メンテナー起動のローカル Squash ＆ `main` 直接公開におけるリポジトリオーナー限定アカウント検証（`verify_github_identity_gate`、外部コラボレーターはPR経由のみ許可）・`noreply` メール確認・差分/完了コメント公開前安全スキャン、および日報へのローカルスタック一覧・`git diff` 差分サマリー・`HUMAN-CHECK` 出力時のホスト固有絶対パス・認証トークン・ハングル文字サニタイズ |
| 検証基準 | 静的スキャンおよびGitフック検証 |

## 4.6 REQ-NFR-006 システム環境・互換性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-001` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | システム環境 |
| 要求レベル | Docker Dev Container上でOS非依存・マルチアーキテクチャ（`linux/amd64` 検証済み、`linux/arm64` は `PBI-091` 実測待ちの「動く見込みだが未検証」）かつAdobe Acrobat Reader互換を維持する。ベースイメージはマルチアーキテクチャ対応タグを維持し単一アーキテクチャ固定を禁止する。ブラウザ実行基盤は apt 版 Chromium 単一SSOT（5環境変数: `CHROME_PATH`, `CHROME_NO_SANDBOX`, `PUPPETEER_SKIP_DOWNLOAD=true`, `PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium`, `PUPPETEER_ARGS`）で統一し、複数Git Worktree併用時も全サービス組み込み `bridge` ネットワーク（`network_mode: bridge`）統一と未使用Compose既定ネットワーク整理補助（`prune-networks`）によりDocker既定アドレスプール枯渇を防止する |
| 検証基準 | コンテナ内ビルド、5環境変数一致・単一ブラウザSSOT検査、マルチアーキテクチャイメージマニフェスト確認、およびフォント埋め込み検証 |

## 4.7 REQ-NFR-007 設計図書の記述一貫性・追跡性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-002` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | 運用・保守性 |
| 要求レベル | 全見出し章節項番号、全対象図書（`doc_standard:` 保有37件）および運用テンプレート（`tpl_87`〜`tpl_98` の12件）におけるATX見出し行（`#`〜`######`）直後の厳密な空行1行必須化（0行・2行以上禁止、EOF・コードブロック・Frontmatter除外。運用テンプレート12件には `[HDG-BLANKLINE]` のみ単独適用）、ID書式適合、定義1か所、テンプレート（`TPL-DD-007`）駆動の画面仕様書必須項目・表ヘッダ網羅および雛形自身の自己検証（画像プレースホルダと `2.1`/`3.1.4` `stateDiagram-v2` 単一ブロック確認）、正本規約 `03_documentation_standard.md` 第3.7節 `静的SVG禁止要素リスト` 表（9種）のFail-Closed動的読込による安全な静的SVGワイヤーフレーム検証（DTD/禁止要素/CSS外部参照/禁止URI/ホスト絶対パス0件・`524,288`バイト以下・部品ID双方向一致・SVG致命エラー時の二次ノイズ抑止）、1遷移ID=1遷移元画面・1対象部品・1操作・1遷移先画面のアトミック遷移定義および `2.1`/`3.x.4` 画面遷移図（単一かつ閉じられた `stateDiagram-v2` ブロック必須・境界異常時の連鎖抑止）との方向付きタプル双方向一致、実GUI実装（`gui/index.html` およびコメント除去済み `gui/app.js` の `openDrawer` 単一経路）とのクロスチェック乖離0件、構文検査器違反0件 |
| 検証基準 | `verify_doc_syntax.py` および `verify_rtm.py` による自動検査 |

## 4.8 REQ-NFR-008 マルチエージェント相互牽制・生成と検証の分離統制

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | 運用・保守性 |
| 要求レベル | 24H365D自律稼働においてStage A起票エージェントとStage A→Bゲート審査エージェントの同一ID自己承認を100%拒否し、独立エージェント審査（静的構文審査に加え、多観点チェックリストに基づく独立AIレビュアーによる `MUST` ブロッカー非格下げ・`HUMAN-CHECK` 4点セット切り出し・`SHOULD` 放置禁止・`NITS` 任意の4区分判定）を強制し、Stage B 最終段階でも実装セッションと分離した独立セッション（Stage A→Bゲートとは別の審査ロール設定）による7観点・4区分の最終品質レビューを `[B6-RTM]` コミット後・PBIの `done/` 移動前に必須化し `MUST` 残存時の完了を拒否する（24H365D時はDoD変更なし・自律作業上限はPRまで・mainマージは人間判断とし、手動開発時は独立セッションレビューを人間レビューの補助に限定して人間の明示的許可でStage Bへ移行する） |
| 検証基準 | 同一エージェントID指定時のゲート拒否単体テストおよびシステムテスト |

## 4.9 REQ-NFR-009 GUI運用監視セキュリティ・隔離境界統制・商用OSS適合性

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `REQ-BIZ-004` |
| 状態 | Approved |
| 後継ID | なし |
| 大分類 | セキュリティ |
| 要求レベル | GUIサーバーは既定でローカルループバック（`127.0.0.1:8787`）に限定バインドし、Origin/CSRF検証、パストラバーサル防止、任意トークン認証（`AUTONOMOUS_GUI_TOKEN`）、ホスト絶対パスおよびPII非出力を100%強制する（確定済み仕様: ASM-002）。環境外脱獄検知時は該当ワーカーを即時停止・隔離する（確定済み仕様: ASM-003）。GUIからのデーモン制御APIはホワイトリスト検証済み引数のみを `shell=False` で起動してPID排他ロックにより二重起動を拒否し、リアルタイムログはホスト絶対パス・認証情報をマスクした上で最大200行のみ保持する（確定済み仕様: ASM-008）。加えて生データ監視機能（`SCR-013` / `GET /api/v1/raw-telemetry`）は完全読み取り専用の固定許可リストコマンド（`shell=False`・5秒タイムアウト）のみを実行し、`.gitignore` 対象の永続生ログ（コマンド500件・コンソール1,000行上限ローテーション）およびAPI応答のすべてからホスト絶対パス・認証トークン・シークレット値を常時マスク除去する。さらにローカルスタックDiff・操作API（`/api/v1/stack/*`）ではOrigin/Bearer認証境界・Git参照名の先頭ハイフン（オプション注入）防止・`shell=False`・差分200ファイル/200KB/2,000行上限・Q-09マスク・最下層以外公開拒否（`ERR-VAL-006`）・事前アカウント検証ゲート・並行操作排他ロック（`ERR-VAL-007`）・作業ツリー非汚染プレビューを強制する。加えてAPIトークン認証判定はURLデコード・正規化後のパス（`req_path`）に対して統一適用してエンコード経路での認証迂回を防止し、生データ監視ログの初期化API（`POST /api/v1/raw-telemetry/reset`）では厳格な `confirmed === true` 確認・境界検証・相対パス応答を強制するとともに、`unittest` 実行時の実環境生ログ汚染を境界検証先行の単一ガードで遮断する。また新規依存パッケージはすべてMIT・Apache-2.0・BSD・ISCの商用利用可能OSSのみに限定し、組み込みフォント資産はSIL OFL 1.1（`IBM Plex Sans JP`・`IBM Plex Mono`・`Zen Kaku Gothic New`）に限定して外部DBを要求しない（確定済み仕様: ASM-001） |
| 検証基準 | 異常系セキュリティ単体テスト（パストラバーサル・Origin不正・脱獄検知隔離）およびライセンス監査 |

# 5 制約事項

## 5.1 REQ-CON-001 Docker実行基盤制約

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 内容 | 開発環境におけるインストール、ビルド、テストはDockerコンテナ内で実行する。異なるCPUアーキテクチャ（`x86_64` / `arm64`）間で `node_modules/` や取得済みブラウザを持ち込まず、環境ごとに `npm ci` を再実行する。ベースイメージはマルチアーキテクチャ対応タグを維持し、外部エージェントCLI（`agy`・`claude`・`gh`・`ollama`）は本リポジトリの管理外とする |

## 5.2 REQ-CON-002 ライセンス制約

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | なし |
| 状態 | Approved |
| 後継ID | なし |
| 内容 | オンラインでスライドを自動生成するSaaS有料サービスとしての無断提供を制限する |
