# IPA共通フレーム2013（SLCP-JCF2013）× PBI駆動アジャイル 工程統制・品質ゲートルール (`ipa-process-gate`)

本ルールは、`claude-code-project-pack` の開発統制標準（V字/W字モデル・QCD基準・仮定管理・生成と検証の分離）を **「1つのPBI（Product Backlog Item）を正確に消化するためのミクロな品質保証サイクル（ミニ・ウォーターフォール）」** として再定義し、プロジェクト全体をPBI駆動アジャイルで高速かつ高品質に回すためのプロセス憲法である。

---

## 1. マクロはアジャイル、ミクロはIPA準拠（PBI駆動V字/W字モデル統制）

1. **PBI起点の原則**:
   - すべての機能追加（`feature`）・仕様改善（`enhancement`）・バグ修正（`bugfix`）は、定型構文のPBIファイル（`docs/backlog/{todo,in_progress,done}/PBI-xxx*.md`、雛形: `docs/templates/tpl_98_pbi_template.md`）を起点として開始する。
2. **ドキュメントの差分更新（Living Documentation）**:
   - PBIごとにゼロから別個の設計書を作るのではなく、既存のマスター設計書（要件定義書、方式設計書、詳細設計書、テスト仕様書、要件追跡マトリクス）に対して、**PBI単位で差分をインクリメンタルに追記・更新**する。
3. **1つのPBI内部におけるミクロ工程順序**:
   - `ipa-pbi-orchestrator` の統制下において、1つのPBIは以下の工程を順序通りに通過しなければならない（無断スキップ・逆行・黙認越境を厳禁とする）。

| 順序 | 工程名称 | 担当スキル | 必須成果物（差分更新対象テンプレート / 正本配置先） | 次工程移行ゲート条件（Exit Criteria） |
| :---: | :--- | :--- | :--- | :--- |
| **0** | **PBI起票・解析**<br>(Stage A / `[A-Plan]`) | `ipa-pbi-orchestrator` | ・`docs/templates/tpl_98_pbi_template.md`<br>（実体: `docs/backlog/todo/PBI-xxx*.md`） | ・ブランチ規約検査・是正済み、平易 `## 0. 解説`（4項目）・Why/What・GWT形式AC定義済み<br>・**手動時**: 独立セッション（`tpl_94` 6観点＋4区分レビュー）＋`review-gate` 実施後、**人間の明示的承認までStage B着手禁止（必ず停止）**<br>・**24H365D時**: `ROLE-ARCH` が `review-gate`＋`review_ai` で `PASS` 判定済み<br>・承認後に `[A-Plan]` コミットを1件作成済み |
| **1** | **要件定義（差分）**<br>(Stage B-1 / `[B1-Req]`) | `ipa-requirements-analyst`<br>・`ipa-qa-engineer` | ・`docs/01_requirements/`<br>・`docs/04_test/01_test_specification.md`（総合） | ・対象PBIの `REQ-*` 差分追記＋**総合テスト仕様（`TEST-ST-*`）同時編集**完了<br>・PBIの `related_req_ids`/`related_test_ids` 記録後、`[B1-Req]` コミットを1件作成済み |
| **2** | **方式設計（差分）**<br>(Stage B-2 / `[B2-Arch]`) | `ipa-system-architect`<br>・`ipa-qa-engineer` | ・`docs/02_basic_design/`<br>・`docs/04_test/01_test_specification.md`（結合） | ・構成図・外部I/F・エラーコード一覧（末尾未定義受け皿含む）差分更新＋**結合テスト仕様（`TEST-IT-*`）同時編集**完了（※設計・結合テスト仕様とも変更不要時のみ `chore: N/A {理由}` 空コミット）、`[B2-Arch]` コミット作成済み |
| **3** | **詳細設計（差分）**<br>(Stage B-3 / `[B3-Detail]`) | `ipa-detail-designer`<br>・`ipa-qa-engineer` | ・`docs/03_detail_design/`<br>・`docs/04_test/01_test_specification.md`（単体） | ・データモデル・`MOD-xxx`・関数仕様・単体テスト観点差分更新＋**単体テスト仕様（`TEST-UT-*`）同時編集**完了、`related_mod_ids`/`related_test_ids` 記録後、`[B3-Detail]` コミット作成済み |
| **4** | **実装・単体検証**<br>(Stage B-4 / `[B4-Impl]`) | `ipa-detail-designer`<br>（実装フェーズ） | ・`src/`, `pptx_converter/`, `themes/`, `marp.config.js` | ・詳細設計書の差分仕様と100%一致<br>・`docs/00_project_charter/02_coding_standards.md`（**全行直上平易コメント規則**）100%遵守<br>・Dockerコンテナ内ビルド（`npm run build`）エラー0件、完了時に `[B4-Impl]` コミットを1件作成済み |
| **5** | **テスト実装・実行**<br>(Stage B-5 / `[B5-Test]`) | `ipa-qa-engineer` | ・`tests/`（実装）<br>・`docs/04_test/02_test_report.md` | ・`[B1-Req]`〜`[B3-Detail]` で策定済みの `TEST-*` に対応するテストコード実装・Docker内実行・全件合格、成績書更新後に `[B5-Test]` コミット作成済み |
| **6** | **RTM更新・最終審査**<br>(Stage B-6 / `[B6-RTM]`) | `ipa-traceability-validator`<br>・`ipa-qa-engineer` | ・`docs/05_traceability/01_traceability_matrix.md`<br>・`docs/backlog/done/PBI-xxx*.md` | ・`verify_rtm.py` 断絶 **0件**後に `[B6-RTM]` コミットを作成（時点では `in_progress/` 維持）<br>・独立審査（`ROLE-QA`）`PASS` 後に `done/` 移動＆`Stage-B-Review-SHA` 付き `[B6-RTM]`＆`--require-terminal` 合格後に `detach` |

### 1.1 タスク開始時・Worktreeブランチ自動是正ルール (Task Initiation Protocol)
- Antigravity 2.0 等でWorktreeを作成してセッションを開始した際、自動採番された一時ブランチ名（`resolve_issue_eight` 等のフラットなsnake_case）がリポジトリ規約に違反している場合、エージェントはStep 0（PBI起票）の着手前に必ず `git branch --show-current` を検査すること。
- 規約違反を検知した場合は、対象Issue情報から規約準拠ブランチ名（`{type}/{author}/issue-{number}/{description}`）を自動導出し、直ちに `git branch -m <compliant_branch_name>` を実行して是正してからPBI作業を開始すること。

### 1.2 実行モード別 Stage A→Stage B 移行ゲート（手動開発 vs 24H365D自律デーモン）

| 比較軸 | 手動開発モード（対話セッションでの作業依頼時） | 24H365D自律デーモンモード（`autonomous_daemon.py` 実行時） |
| :--- | :--- | :--- |
| **作業工程** | Stage A（工程 0）→ 移行ゲート → Stage B（工程 1〜6） | **手動時と完全に同一**（Stage A → 移行ゲート → Stage B 工程 1〜6） |
| **Stage A 独立セッション審査** | 起票セッションと別コンテキストの独立セッション（`tpl_94` 6観点＋4区分レビュー）＋Docker 内 `review-gate` を**人間レビューの補助**として実施 | `ROLE-ARCH` が `evaluate_stage_a_to_b_gate`＋`review_ai`（6観点多観点レビュー）で審査（自己承認 `ERR-VAL-005`・根拠欠落 `ERR-VAL-008` 拒否） |
| **Stage B 移行許可** | **人間の明示的許可が必須**（`PASS` 時も必ず停止し、`HUMAN-CHECK` 4点セットと併せて人間確認を待つ） | 人間の明示的指示なしで `PASS` 時のみ自動移行（`HUMAN-CHECK`・未承認 `ASM-NNN` 時は `ESCALATE` 保留し日報へ自動計上） |
| **DoD・自律上限** | ビルド・テスト・`verify_rtm.py` および Stage B 最終独立審査合格後に `done/` 移動＆デタッチ（PR/マージは人間） | DoD（`npm run build`, `unittest`, `verify_rtm.py`）は現状不変＋DoD後に `stage_b_review`（`ROLE-QA`）必須実行。自律上限は **PR/PRドラフト作成まで**、`main` マージは人間判断 |

### 1.3 生成AI運用時のコミットタイミングおよびコミットメッセージ規格
- **タイミング**: Stage A→B ゲート到達時（`[A-Plan]`）および Stage B 各フェーズ完了時（`[B1-Req]`, `[B2-Arch]`, `[B3-Detail]`, `[B4-Impl]`, `[B5-Test]`, `[B6-RTM]`）に、1フェーズにつき1コミットを実行する。Stage A 指摘修正時は `git commit --amend` を行わず追加の `[A-Plan]docs: ...` コミットを作成する。
- **書式**: 1行目件名を `[{タイミング記号}]{性質記号}: {コミット概要日本語}` とする。性質記号は `feat`, `fix`, `docs`, `refactor`, `test`, `chore` の6種別とし、`]` 直後の空白とスコープ `(...)` は付与しない。
- **変更なし時**: 設計図書・対応テスト仕様書（`[B1-Req]`=総合、`[B2-Arch]`=結合、`[B3-Detail]`=単体）の**双方**に変更不要な場合のみ、性質記号を `chore`、概要を `N/A {変更がない理由の説明}` とし、`git commit --allow-empty` で空コミットを作成する（回帰テスト仕様追記等いずれかに変更があれば通常コミット）。
- **機械検証と2層分離**: `.githooks/commit-msg` が上記書式およびリポジトリオーナー専用の `main` 公開用 `[Squash]{性質記号}: ...` を検査する（外部コラボレーターは PR 経由マージのみ許可、`Merge ` / `Revert ` は自動通過、手動時は `SKIP_COMMIT_MSG_CHECK=1` 回避可、生成AI運用時は禁止）。

### 1.4 PBI種別（`type`）に応じたテーラリング（軽量化ゲート）
- **`feature`（新機能）**: 全工程（要件追加 → 方式・詳細設計更新 → 実装 → テスト → RTM更新）を実施。
- **`enhancement`（改善）**: 影響する設計書の差分更新 → 実装 → テスト → RTM更新を実施。
- **`bugfix`（バグ修正）**: 原因特定・詳細設計との乖離確認 → 修正実装 → 回帰テスト追加 → RTM更新を実施（方式設計変更なし時は `[B2-Arch]chore: N/A {理由}` 空コミットを記録）。

### 1.5 工程別独立エージェント実行と「成果報告・作業依頼書」引き継ぎプロトコル
- **工程別独立実行**: Stage A（`A-Plan` / PBI独立レビュー）および Stage B 各工程（`B1-Req`〜`B6-RTM` / 最終独立レビュー）は、単一セッション一括完走に限らず**工程ごとに独立したエージェントセッション**（クラウドLLM・ローカルLLM混在可）で分割実行できる仕様とする。
- **ハンドオフ文書（7種テンプレート）と非汚染配置**: 工程間の受け渡しおよび最終独立レビュー `REJECT` 時の修正工程差し戻しには `docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md` を使用する。生成された文書は `docs/reports/handoff/PBI-xxx/` 配下へ配置し、`.gitignore` 対象としてリポジトリへコミットせず非汚染を維持する（詳細手順は `ipa-pbi-orchestrator/SKILL.md` を正本とする）。

---

## 2. 【最重要】PBI駆動・Stage A人間承認＆実装前設計書差分ゲート

> [!CAUTION]
> **1. 手動開発モードでは、Stage A（`PBI-xxx.md` 起票＋独立セッション補助レビュー）の完了後に必ず停止し、人間の明示的な承認指示なしに Stage B（工程 1〜5：設計書差分更新・実装・テスト）へ進んではならない。**
> **2. 実装コードの変更は、対象となる `PBI-xxx.md` が人間（または24H365D時は独立審査エージェント）に承認され、かつ詳細設計書の差分更新が完了している場合のみ許可する。**

1. **実装着手の絶対前提条件**:
   - 対象となる `PBI-xxx.md` が `docs/backlog/` に存在し、対応する要件ID（`REQ-*`）およびモジュールID（`MOD-*`）がPBIのFrontmatter（`related_req_ids`, `related_mod_ids`）とマスター設計書（`docs/01_requirements/`〜`docs/03_detail_design/` または `docs/templates/`）に差分反映済みであること。
   - 入出力データ構造（Zodスキーマ / TypeScript型定義）、正常系・準正常系・異常系（未定義エラーの受け皿）の振る舞いが詳細設計書に明文化されていること。

2. **PBI・設計書差分不在時の強制差し戻しアクション**:
   - ユーザーから直接コード変更を指示された場合であっても、対応する `PBI-xxx.md` または詳細設計書の差分更新が完了していない場合は、**直ちにソースコード編集を行ってはならない**。
   - 先に `PBI-xxx.md` の起票および上流〜下流の設計書差分更新（要件定義 → 方式設計 → 詳細設計の差分）を実施してから実装へ進むこと。

3. **越境ルール（Boundary-Crossing Control）**:
   - 宣言された現在工程の外の作業（例：PBI合意前のコード変更、実装中の要件スコープ変更）を行う必要がある場合は、**黙って越境することを禁ずる**。
   - 必ず作業着手前に「現在の工程は［工程Y］ですが、［工程X］の作業へ越境しますか？」とユーザーに確認し、承認と越境理由をPBIまたはコミット履歴に残すこと（**越えるのは可、黙って越えるのが不可**）。

---

## 3. 迂回不能な4大ガードレール（Guardrails）

1. **データモデル・スキーマの統制**:
   - 主要データモデル（`SlideDeck`, `NormalSlideSchema` 等）やファイル構造の変更は、必ず `ipa-detail-designer` により影響範囲（参照する全MCPツール・コンバーター・テーマ）を機械的に列挙し、設計書を差分更新してから実装する。
2. **アーキテクチャ・新規依存パッケージ審査**:
   - 新規NPMパッケージや新しい設計パターンの導入は、`ipa-system-architect` の審査（既存標準機能で実現できない証明、ライセンス適合性、保守容易性、撤退容易性）を通過しなければならない。既存機構で実現可能な場合は原則却下とする。
3. **セキュリティ・プライバシー統制（Q-09）**:
   - ファイルパス操作（パストラバーサル防止）、外部プロセス起動、コマンド引数処理に触れる変更はセキュリティ観点を必須とする。
   - 成果物・PBI・設計書・テストエビデンス・コミット履歴への**個人実名およびホストOS固有絶対パス（`/Users/...`, `C:\path\to\...` 等）の混入は0件**でなければならない。
   - **事前アカウント検証ゲート（Pre-Execution Identity Gate）**: GitHub MCPツール等を用いた外部書き込み操作（Issue/PR作成、コメント、プッシュ等）を行う際は、必ず事前に `get_me` を実行して認証アカウントを機械検証すること。検証基準は環境変数 `EXPECTED_GITHUB_LOGIN`（未設定時はメンテナーデフォルト `N-Y-Public`）とし、ID検証は `EXPECTED_GITHUB_ID` 指定時（未指定かつデフォルト名の場合は `330902043`）に照合する。不一致時や未認証時は直ちに処理を中断し、意図しない別アカウントでの外部発信を物理的に阻止すること。
4. **生成と検証の分離（Q-01 / Q-11）および24H365Dマルチエージェント相互牽制**:
   - 実装・設計を行った同一ステップの自己申告だけで「完了」としてはならない。必ず `ipa-qa-engineer` の観点および `ipa-traceability-validator` の検証スクリプト（`verify_rtm.py`）による客観的検査を通過させること。
   - **Stage A→Stage B 独立レビュアー審査の強制**: 24H365D自律開発運用において、Stage A（PBI起票・解析）からStage B（設計・実装・テスト）への移行ゲート判断は、**必ずStage Aを実行したエージェント（`ROLE-PM`）とは異なる独立したレビュアーエージェント（`stage-gate-reviewer-agent` / `ROLE-ARCH`）**が実施すること（同一エージェントによる自己承認は物理的に拒否する）。
   - **Stage B 最終独立セッション品質レビューゲート（手動・24H365D共通要点）**: `[B6-RTM]` コミット完了後・PBI の `done/` 移動および `detach` 直前に、実装セッションと別コンテキストの独立セッション（手動は `invoke_subagent`、24H365Dは DoD 後の `stage_b_review` ワーカー）を Stage B 最終審査ロール（`stage_b_reviewer_role`、既定 `ROLE-QA`。Stage A→B の `ROLE-ARCH` とは別ロール設定）として必須起動し、`tpl_94_independent_review.md` の7観点・4区分で審査する。`MUST` ≥1件で完了拒否し差し戻す（`max_stage_b_review_retry`=2回上限。手動は追加コミット、24H365Dは超過時 `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離）。`HUMAN-CHECK` は手動時は完了報告明示、24H365D時は `STAGE_B_REVIEW_ESCALATED` として日報計上し、`SHOULD` は今回修正または切り出しを明記、`PASS` 後に初めて `done/` へ移動する（手順詳細は `ipa-pbi-orchestrator` / `ipa-qa-engineer` SKILL を正本とする）。
   - **テンプレート駆動の日報（1日3回）・週報（毎週水曜16:00）・平易解説章統制**:
     - PBI・PR本文・日報・週報（`## 0. 解説`）およびIssue完了コメント（`## 1. 解説`、`tpl_95_issue_completion_comment.md`）には、管理職向け平易4項目（`背景`・`作業内容`・`未対応時の影響・実害`・`実施による効果`）を記載し、`verify_rtm.py` / `review-gate` / `validate-doc` で検証する。
     - 日報は毎日 `07:30`・`11:50`・`18:00`（JST）の3回、正本テンプレート（`docs/templates/tpl_96_daily_report.md`）からメンテナー向けに生成する。
     - 週報は毎週水曜日 `16:00`（JST）に日報と併せて、正本テンプレート（`docs/templates/tpl_97_weekly_report.md`）からプロジェクトとりまとめ（上司層）向けに「課題または先週からの宿題・解決策・結果・新たな宿題事項と完了期限」が一目でわかる形で生成する。

---

## 4. 曖昧さ検出と仮定管理（Assumption Management）

1. **曖昧さ4分類の強制検出**:
   - **【未定義】**: 境界値、文字数上限、エラー時挙動、文字コード、デフォルト値の欠落。
   - **【多義】**: 「適宜」「原則として」「速やかに」「〜など」等の複数解釈が可能な記述。
   - **【暗黙】**: 明記されていないが実装・運用に不可欠な前提条件。
   - **【矛盾】**: 要件間、非機能要件、または既存実装仕様との衝突。
2. **仮定マーカーの埋め込み**:
   - 未確定事項を抱えたまま暫定進行する場合は、AIが勝手に仕様を捏造せず、必ず推奨案を添えてユーザーへ確認する。
   - 暫定仮定で進める合意を得た箇所には `【仮定: ASM-NNN】` マーカーをPBI・設計書・テスト仕様書・コード内に埋め込み、確定時に `grep` で全件特定・解消できるようにする（仮定の多段積みは2段まで）。

---

## 5. 品質ループの停止基準と進捗定義（QCD運用原則）

1. **数値なしの合否宣言は無効**:
   - ゲート判定やテスト報告において、「問題ありません」「テスト合格」といった定性表現のみの報告を認めない。必ず「PBI-001 全ACトレース完了（断絶0件）」「テスト 8/8件合格（不合格0件・断絶0件、`MUST`指摘0件）」のように**基準IDと実測数値**を伴って報告すること。
2. **D-01 進捗の0/100原則**:
   - PBIおよび成果物の進捗は「未完了（0%）」か「完了条件を全て満たし `verify_rtm.py` 確認済み（100%）」の二値のみで判定する。「90%完了」「ほぼ完了」は仕掛品（0%）として扱う。
3. **照合型ループと改善型ループの分離（自己増殖防止）**:
   - 工程完了ゲートに接続してよいのは**照合型基準**（`MUST` ブロッカー0件、ビルド成功、RTM断絶0件）のみである。
   - 「より良くできる」という**改善型提案**（`SHOULD`/`NITS`）を理由に工程完了を止めてはならない。ただし `SHOULD` は「今回対応」または「新規PBI/Issue切り出し」の二択を必須とし、記録なき放置を禁止する。
4. **独立レビュー指摘4区分と多観点チェックリスト標準（`tpl_94_independent_review.md`）**:
   - **`MUST`（ブロッカー）**: 要件・Issue抜け漏れ、既存仕様・コード矛盾、異常系・境界値・エラー受け皿欠落、Q-09/破壊的変更リスク、規約・ビルド・テスト・RTM違反、実装不能な曖昧さ残存。`SHOULD`/`NITS` への格下げを禁止し、1件でも無条件 `REJECT` とする。
   - **`HUMAN-CHECK`（要人間確認）**: 欠陥ではないがAI独断で決めるべきでない設計トレードオフ・仕様解釈・UX/運用方針・スコープ境界・`ASM-NNN` 採否。「①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響」の4点セットで出力し、手動時は人間確認必須、24H365D時は `ESCALATE` 遷移のうえ日報セクション2へ自動計上する。
   - **`SHOULD`（推奨改善・放置禁止）**: ACは満たすが保守性・拡張性・将来リスク上改善すべき点。「今回対応」または「新規PBI（`docs/backlog/todo/`）/ Issue 切り出し」の二択を必須とする。
   - **`NITS`（軽微・完全任意）**: 実害のない微細な表現・好みレベル。対応不要・バックログ起票不要とする。
   - **確認根拠表の必須化**: Stage A→B（6観点）および Stage B 最終レビュー（7観点）では、全観点で「確認根拠（参照ファイル・箇所）＋判定」を表形式記入し、確認根拠なしの「問題なし」一言通過を禁止する（違反時は `ERR-VAL-008`）。

---

## 6. 工程ゲート判定フォーマット（必須出力様式）

各PBIの完了時、および実装着手前の設計レビュー時には、以下のフォーマットでゲート判定を出力すること：

```markdown
## 工程ゲート判定: [対象PBI ID / 対象工程名] → [次工程名 / 完了 (DONE)]
- **判定結果**: 承認 (PASS) / 条件付き承認 (CONDITIONAL PASS) / 差し戻し (REJECT) / 要人間判断 (ESCALATE)
- **対象PBI**: `PBI-xxx` (`type: feature | enhancement | bugfix`, `status: ...`)
- **検証根拠・実測値 (QCD基準)**:
  - Q-02 (`MUST`指摘・ビルドエラー): X件
  - Q-03 (トレーサビリティ断絶): PBI↔REQ↔MOD↔TEST 不一致 X件
  - Q-09 (PII・絶対パス・セキュリティ違反): X件
- **確認済み成果物・差分更新パス**:
  - `docs/backlog/.../PBI-xxx.md`
  - `docs/...`
- **残存する仮定 (ASM-ID) / 積み残し条件**:
  - （なければ「なし」と明記）
- **次工程への実行指示**:
  - （次に実行すべきスキル・作業内容）
```

> **設計図書の記述規約**: 設計図書の記述は `docs/00_project_charter/03_documentation_standard.md`（`DOC-GOV-003`）と `docs/00_project_charter/04_id_numbering_rules.md`（`DOC-GOV-004`）に従い、図書別の章構造は `docs/templates/tpl_*.md` を正本とする。規約適合は `verify_doc_syntax.py`（`verify_rtm.py` から呼び出し）で機械検査する。
