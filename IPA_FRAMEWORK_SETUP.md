# IPA共通フレーム2013（SLCP-JCF2013）準拠開発基盤 導入・運用ガイド (`IPA_FRAMEWORK_SETUP.md`)

> **関連GitHub Issue**: [#4 feat: Issue起点PBI駆動型アジャイル開発とIPA品質保証サイクルのハイブリッド統合基盤の導入](https://github.com/N-Y-Public/marp-slide-mcp/issues/4)

本ドキュメントは、`CT-masato-hino/claude-code-project-pack` で定義されている「IPA共通フレーム2013（SLCP-JCF2013）に準拠した開発統制・サブエージェント群・QCD品質基準」を解析し、**Antigravity 2.0** の標準アーキテクチャ（`AGENTS.md`, `.agents/rules/`, `.agents/skills/`, `.agents/plugins/`, `.agents/mcp_config.json`, `docs/templates/`）および Claude Code 用プロジェクト設定（`.mcp.json`）へ最適化して導入した結果をまとめたセットアップ・運用ガイドである。

---

## 1. 作業結果サマリー

### 1.1 参照元（`claude-code-project-pack`）から移植・最適化した中核仕組み

| 参照元の仕組み (`claude-code-project-pack`) | Antigravity 2.0 での実装先 | 移植・最適化の内容 |
| :--- | :--- | :--- |
| **憲法・全体統制 (`CLAUDE.md.template`)** | `AGENTS.md` / `GEMINI.md` | 既存のDocker環境限定実行ルール・OSSプライバシー保護ルールを維持したまま、第4章としてIPA共通フレーム2013 × PBI駆動アジャイルのハイブリッド工程統制・QCDゲート・スキルカタログを統合。 |
| **PBI駆動オーケストレーション（ハイブリッド統合）** | `ipa-pbi-orchestrator`<br>`docs/backlog/{todo,in_progress,done}/`<br>`tpl_98_pbi_template.md` | 「マクロはPBI駆動アジャイル、ミクロはIPA準拠（ミニ・ウォーターフォール）」として再定義。1つのPBIを起点に要件・設計の差分更新（Living Documentation）から実装・テスト・RTM更新までを一気通貫で自動実行。 |
| **工程順序統制・PBIゲート (`leader.md` / `deliverables-catalog.md`)** | `.agents/rules/ipa-process-gate.md` | **「実装コードの変更は、対象となる `PBI-xxx.md` が存在し、かつそのPBIに対応する詳細設計書の差分更新が完了している場合のみ許可する」** というPBI駆動ゲートおよび種別テーラリング（`feature` / `enhancement` / `bugfix`）を明文化。 |
| **曖昧さ4分類検出・仮定管理 (`assumption-management.md`)** | `.agents/rules/ipa-process-gate.md`<br>`ipa-requirements-analyst` | 【未定義】【多義】【暗黙】【矛盾】の4分類検出、推奨案付き質問形式、未確定箇所への `【仮定: ASM-NNN】` マーカー埋め込みルールを実装。 |
| **エラー空間の閉鎖 (`api-designer.md` / `test-planning`)** | `ipa-system-architect`<br>`tpl_01_system_architecture.md` | 外部I/Fエラーコード一覧において準正常系を全行採番し、最終行に受け皿「上記以外（未定義エラー: `ERR-SYS-999`）」を必須化。 |
| **生成と検証の分離・定量判定 (`qcd-standards.md`)** | `ipa-qa-engineer`<br>`tpl_02_test_report.md` | 数値サマリー表（総テストケース数/合格件数/不合格件数/トレーサビリティ断絶件数）のない定性合否宣言を無効化し、PBIの受入基準（AC）を直接インプットとするテスト仕様差分策定を標準化。 |
| **PBI対応トレーサビリティ機械監査 (`Q-03` / `audit_pack.py`)** | `ipa-traceability-validator`<br>`scripts/verify_rtm.py` | `PBI-*` ↔ `REQ-*` ↔ `MOD-*` ↔ `TEST-*` の双方向整合性、`docs/backlog/` 内のPBI構文・ステータス整合、および `.agents/` 構成ファイルの構文を自動検査するPythonスクリプトを実装。 |

---

## 2. 配備されたディレクトリ・ファイル構成

```text
.
├── AGENTS.md                                # 全社・プロジェクト標準の統制方針（Docker原則 + PBI駆動IPA統制）
├── GEMINI.md                                # AGENTS.md と同期されたワークスペースルール
├── IPA_FRAMEWORK_SETUP.md                   # 本セットアップ・運用ガイド
├── .agents/
│   ├── rules/
│   │   └── ipa-process-gate.md              # PBI駆動工程ゲート・差分更新・テーラリングルール
│   ├── skills/
│   │   ├── ipa-pbi-orchestrator/            # 【司令塔】1つのPBIを起点に全IPAスキルを直列実行するスキル
│   │   │   └── SKILL.md
│   │   ├── ipa-requirements-analyst/        # 要件定義（PBIからの差分追記・業務/機能/非機能）担当スキル
│   │   │   └── SKILL.md
│   │   ├── ipa-system-architect/            # 方式設計（構成・外部IF差分・エラー空間閉鎖）担当スキル
│   │   │   └── SKILL.md
│   │   ├── ipa-detail-designer/             # 詳細設計（ER図・MOD採番・内部ロジック差分・実装統制）担当スキル
│   │   │   └── SKILL.md
│   │   ├── ipa-qa-engineer/                 # 単体/結合/総合テスト仕様差分策定・品質監査スキル
│   │   │   └── SKILL.md
│   │   ├── ipa-traceability-validator/      # PBI/REQ/MOD/TESTの双方向追跡性検証スキル
│   │   │   ├── SKILL.md
│   │   │   └── scripts/verify_rtm.py        # PBI構文・ID整合性・Antigravity構文を検査する自動化スクリプト
│   │   └── marp-slides/                     # 既存のMarpビジネススライド生成スキル（共存）
│   │       └── SKILL.md
│   ├── plugins/
│   │   └── marp-slide-mcp-tools/            # Antigravity自動認識用Docker MCPプラグイン（plugin.json / mcp_config.json）
│   └── mcp_config.json                      # 互換用MCP構成定義（.mcp.json は Claude Code 用）
└── docs/
    ├── README.md                            # 設計図書統合インデックス & 完全RTM（PBI_IDカラム対応済）
    ├── backlog/                             # PBI（プロダクトバックログアイテム）管理ディレクトリ
    │   ├── todo/                            # 未着手PBI（status: "todo"）
    │   │   └── PBI-001_sample.md            # サンプルPBI（スピーカーノート任意付与・取得機能の改善）
    │   ├── in_progress/                     # 進行中PBI（status: "designing" | "implementing" | "testing"）
    │   └── done/                            # 完了・RTM監査通過済みPBI（status: "done"）
    ├── templates/                           # IPA共通フレーム2013 × PBI駆動 設計書Markdown雛形一式
    │   ├── tpl_87_handoff_a_plan_to_b1.md   # A-Plan完了・独立レビュー / B1-Req作業依頼書
    │   ├── tpl_88_handoff_b1_to_b2.md       # B1-Req完了 / B2-Arch作業依頼書
    │   ├── tpl_89_handoff_b2_to_b3.md       # B2-Arch完了 / B3-Detail作業依頼書
    │   ├── tpl_90_handoff_b3_to_b4.md       # B3-Detail完了 / B4-Impl作業依頼書
    │   ├── tpl_91_handoff_b4_to_b5.md       # B4-Impl完了 / B5-Test作業依頼書
    │   ├── tpl_92_handoff_b5_to_b6.md       # B5-Test完了 / B6-RTM・最終レビュー作業依頼書
    │   ├── tpl_93_handoff_b6_review_report.md # B6-RTM・最終レビュー完了報告 / Reject時差し戻し依頼書
    │   ├── tpl_94_independent_review.md     # 独立レビュー4区分・多観点チェックリスト正本
    │   ├── tpl_98_pbi_template.md           # PBI定義標準テンプレート（YAML Frontmatter + 5セクション構文）
    │   ├── tpl_01_requirements_specification.md # 要件定義書テンプレート（REQ-FNC-xxx / REQ-NFR-xxx・AC付き）
    │   ├── tpl_01_system_architecture.md        # システム方式設計テンプレート（Mermaid構成図、基盤環境）
    │   ├── tpl_01_software_structure_design.md  # ソフトウェア構造設計テンプレート（MOD-XXX-xxx一覧）
    │   ├── tpl_01_test_specification.md         # テスト仕様書テンプレート（TEST-UT/IT/ST-xxx）
    │   ├── tpl_02_test_report.md                # テスト成績書テンプレート（4行数値サマリー・結果表）
    │   └── tpl_01_traceability_matrix.md        # 要件追跡表テンプレート（PBI ↔ REQ ↔ MOD ↔ TEST）
    ├── 00_project_charter/                  # プロジェクト憲章・コーディング規約（全行直上平易コメント規則）
    ├── 01_requirements/                     # プロジェクト正本：要件定義書
    ├── 02_basic_design/                     # プロジェクト正本：機能仕様書・外部I/F仕様書
    └── 03_detail_design/                    # プロジェクト正本：構造設計書・内部I/F仕様書・プログラム仕様書
```

---

## 3. スキル一覧とテンプレート対応表

| スキル名 | 対応する役割・IPA工程 | 動作モード（Living Documentation） | 参照・更新対象テンプレート (`docs/templates/`) |
| :--- | :--- | :--- | :--- |
| **`ipa-pbi-orchestrator`** | **PBI駆動オーケストレーター**<br>（全体司令塔・テーラリング） | `PBI-xxx.md` を解析し、種別（`feature` / `enhancement` / `bugfix`）に応じてStep 1〜5を直列実行しステータスと配置先を遷移させる | ・`tpl_98_pbi_template.md`<br>・`docs/backlog/{todo,in_progress,done}/` |
| **`ipa-requirements-analyst`** | 要件定義プロセス<br>（業務・機能・非機能） | PBIのWhy/What/ACをマスター要件定義書へ差分追記し、`related_req_ids` をPBIに記録 | ・`tpl_01_requirements_specification.md`<br>・`tpl_01_traceability_matrix.md` |
| **`ipa-system-architect`** | システム方式設計プロセス<br>（基本設計・外部設計） | 影響する構成・外部I/F・エラーコード一覧をマスター方式設計書へ差分追記（双方変更不要時のみ `[B2-Arch]chore: N/A`） | ・`tpl_01_system_architecture.md`<br>・`tpl_03_external_interface_specification.md` |
| **`ipa-detail-designer`** | ソフトウェア詳細設計・実装<br>（内部設計・製造） | データモデル・モジュール（`MOD-*`）・内部ロジックを差分更新し、`related_mod_ids` 記録後に規約準拠実装 | ・`tpl_01_software_structure_design.md`<br>・`tpl_03_program_specification.md`<br>・`docs/00_project_charter/02_coding_standards.md` |
| **`ipa-qa-engineer`** | 単体・結合・総合テスト<br>および品質保証プロセス | PBIの受入基準（AC）を網羅する `TEST-*` を差分追記・Docker内実行し、`related_test_ids` を記録 | ・`tpl_01_test_specification.md`<br>・`tpl_02_test_report.md` |
| **`ipa-traceability-validator`** | 監査・追跡性検証プロセス<br>（工程ゲート Q-03） | RTMの `PBI_ID` カラムを更新し、`verify_rtm.py` で `PBI ↔ REQ ↔ MOD ↔ TEST` の完全性を機械検証 | ・`tpl_01_traceability_matrix.md`<br>・`scripts/verify_rtm.py` |

---

## 4. 開発実行コマンド例（Docker環境限定）

本リポジトリのルール（`AGENTS.md` 第1項）に基づき、すべての検証・ビルドコマンドは **Docker Compose 経由でコンテナ内実行** します。

### 4.1 トレーサビリティ検証 & PBI/Antigravity構文監査 (`verify_rtm.py`)
```bash
# 全体検証（PBIバックログ + テンプレートRTM + 正本設計書RTM + .agents/スキル・ルール構文検査）
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py

# 正本設計図書RTMと記述構文のみを検証（PBI・コードタグ・テンプレート解説章含む全体検査は引数なし / --mode all）
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py --mode docs

# Markdown形式の監査レポートを出力
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py --format markdown

# JSON形式の監査結果を出力（CI連携用）
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py --format json
```

### 4.2 TypeScriptビルド・スライド出力検証
```bash
# TypeScript (MCPサーバー) のコンパイル検証
docker compose run --rm app npm run build

# Marp スライド PDF 出力検証
docker compose run --rm app npm run build:pdf

# ネイティブ編集可能 PPTX 出力検証
docker compose run --rm app npm run build:pptx
```

---

## 5. PBI駆動アジャイル開発の運用フロー（PBIの書き方・AI実行指示コマンド例）

### 5.1 ハイブリッド設計思想（マクロはアジャイル、ミクロはIPA準拠）
1. **PBI起点の開発統制**:
   - 機能追加・仕様変更・バグ修正はすべて定型構文のPBIファイル（`docs/backlog/todo/PBI-xxx_*.md`）を起点として開始します。
2. **ドキュメントの差分更新（Living Documentation）**:
   - PBIごとに毎回ゼロから巨大な設計書を作るのではなく、既存のマスター設計書（要件定義書、方式設計書、詳細設計書、テスト仕様書、RTM）に対してPBI単位で**差分を追記・更新**します。
3. **PBI種別（`type`）に応じたテーラリング（軽量化ゲート）**:
   - `feature`（新機能）: 全工程（要件追加 → 方式・詳細設計差分更新 → 実装 → 単体/結合/総合テスト → RTM更新）を実施。
   - `enhancement`（改善）: 影響する設計書の差分更新 → 実装 → テスト → RTM更新を実施。
   - `bugfix`（バグ修正）: 原因特定・詳細設計との乖離確認 → 修正実装 → 回帰テスト追加 → RTM更新を実施（方式設計・結合テスト仕様とも変更不要時のみ `[B2-Arch]chore: N/A {理由}` 空コミット）。

### 5.2 PBIファイルの書き方（`docs/templates/tpl_98_pbi_template.md`）
PBIファイルは、機械可読性とAIの解釈精度を最大化するため、**YAML Frontmatter + 厳密な5つのMarkdownセクション**で記述します（サンプル: [`docs/backlog/todo/PBI-001_sample.md`](docs/backlog/todo/PBI-001_sample.md)）：

- **YAML Frontmatter**:
  - `pbi_id`: `"PBI-001"` 形式の一意ID
  - `title`: PBIの簡潔なタイトル
  - `type`: `"feature"` | `"enhancement"` | `"bugfix"`
  - `status`: `"todo"`（未着手）→ `"designing"`（設計中）→ `"implementing"`（実装中）→ `"testing"`（テスト中）→ `"done"`（完了）
  - `priority`: `"high"` | `"medium"` | `"low"`
  - `related_req_ids`, `related_mod_ids`, `related_test_ids`: 関連する `REQ-*`, `MOD-*`, `TEST-*` の配列（AIが各工程で自動記録・更新）
- **必須Markdownセクション（`## 0. 解説` および `## 1.` 〜 `## 5.`）**:
  0. `## 0. 解説`（管理職向け平易記述: `### 背景`, `### 作業内容`, `### 未対応時の影響・実害`, `### 実施による効果`）
  1. `## 1. ユーザーストーリー / 背景 (Why & Who)`（As a / I want to / So that）
  2. `## 2. スコープと仕様概要 (What)`（In Scope / Out of Scope）
  3. `## 3. 受け入れ基準 (Acceptance Criteria)`（`- [ ] **AC-1:** Given ..., When ..., Then ...` 形式）
  4. `## 4. 影響範囲・技術的メモ (Impact & Notes)`
  5. `## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)`

### 5.3 日常のアジャイル開発ワークフローとAIへの実行指示コマンド例

普段の開発は、以下のシンプルな4ステップで完結します：

#### ステップ1: 人間が GitHub Issue を起票する（または要望を整理する）

#### ステップ2: Antigravity に PBI の作成を指示する
```text
Issue #xxx に対応せよ
```
（または要望を直接伝える場合：）
```text
通常スライドに発表者ノート（speakerNotes）を付与・取得できるようにしたい。PBIを作成して確認を求めよ。
```
- **AIの動作（Stage A / `[A-Plan]`）**: `docs/templates/tpl_98_pbi_template.md` に従い、`docs/backlog/todo/PBI-xxx_*.md`（冒頭 `## 0. 解説` 4項目の平易記述 + Why / What / Given-When-Then形式のAC）を作成し、起票セッションとは分離された独立セッション（`docs/templates/tpl_94_independent_review.md` の6観点チェックリスト・根拠表必須・`MUST`/`HUMAN-CHECK`/`SHOULD`/`NITS` 4区分判定）＋ Docker 内 `autonomous_dev_loop.py review-gate` による補助レビューを実施した上で、その結果（`HUMAN-CHECK` 4点セット含む）を添えて人間に内容確認を求め、**人間の明示的許可が出るまで必ず停止**します（独立セッションが `PASS` でも自動進行しません。承認受領後に `[A-Plan]docs: ...` コミットを作成します）。なお、PR本文（`.github/pull_request_template.md`）・Issue完了コメント（`docs/templates/tpl_95_issue_completion_comment.md`）・日報（`tpl_96_daily_report.md`）・週報（`tpl_97_weekly_report.md`）の解説章も `autonomous_dev_loop.py validate-doc` で単体検査できます。

#### ステップ3: PBI確認後、Antigravity に設計〜実装〜テストの一気通貫実行を指示する
```text
問題ない。設計・実装・テストまで完了させよ。
```
（特定のPBIファイルを指定して実行させる場合：）
```text
docs/backlog/todo/PBI-001_sample.md について、ipa-pbi-orchestrator スキルに従い設計・実装・テスト・RTM更新まで完了させよ。
```
- **AIの動作（Stage B: `ipa-pbi-orchestrator` による工程別パイプライン / `[B1-Req]`〜`[B6-RTM]`）**:
  Stage A（`A-Plan`/PBI独立レビュー）および Stage B の各工程（`B1-Req`〜`B6-RTM`/最終独立レビュー）は、単一セッション一括完走だけでなく**工程ごとに独立したエージェントセッションで分割実行**できる仕様です。工程間は `docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md` の成果報告・作業依頼書（実体は `.gitignore` 対象の `docs/reports/handoff/PBI-xxx/` へ配置してリポジトリ非汚染）により、完了証跡・局所化入力範囲・完了条件・制約事項を引き継ぎます。
  1. **Input解析 & Phase 1 (要件反映＋総合テスト仕様 / `[B1-Req]`)**: `PBI-xxx.md` のステータスを `designing` に更新し、`docs/backlog/in_progress/` へ移動。`ipa-requirements-analyst` によりマスター要件定義書を差分更新し、同時に `docs/04_test/01_test_specification.md` の総合テスト仕様（`TEST-ST-*`）を編集して `REQ-*` と `TEST-ST-*` をPBIに記録し `[B1-Req]` コミットを作成。
  2. **Phase 2 (方式設計差分＋結合テスト仕様 / `[B2-Arch]`)**: `ipa-system-architect` によりマスター基本・方式設計書を差分更新し、同時に `01_test_specification.md` の結合テスト仕様（`TEST-IT-*`）を編集して `[B2-Arch]` コミットを作成（設計・結合テスト仕様とも変更なし時のみ `[B2-Arch]chore: N/A {理由}` の `--allow-empty` 空コミット）。
  3. **Phase 3 (詳細設計差分＋単体テスト仕様 / `[B3-Detail]`)**: `ipa-detail-designer` によりマスター詳細設計書を差分更新し、同時に `01_test_specification.md` の単体テスト仕様（`TEST-UT-*`）を編集して `MOD-*` と `TEST-UT-*` をPBIに記録し `[B3-Detail]` コミットを作成。
  4. **Phase 4 (実装・ビルド検証 / `[B4-Impl]`)**: ステータスを `implementing` に更新し、「全行直上平易コメント規則」を遵守してコードを実装、Docker内で `npm run build` を検証して `[B4-Impl]` コミットを作成。
  5. **Phase 5 (テスト実装・実行 / `[B5-Test]`)**: ステータスを `testing` に更新し、`ipa-qa-engineer` により `[B1-Req]`〜`[B3-Detail]` で策定済みの `TEST-*` に対応するテストコードを実装・実行、テスト成績書を更新して `[B5-Test]` コミットを作成。
  6. **Phase 6 (RTM更新と Stage B 最終独立レビュー / `[B6-RTM]`)**: `01_traceability_matrix.md` の `PBI` カラムを更新し、Docker内で `verify_rtm.py` を実行して追跡性断絶 `0件` を確認後、`[B6-RTM]` コミットを作成（時点では PBI を `in_progress/` の `status: testing` に維持）。その後 `done/` 移動および `detach` 直前に独立セッション（既定 `ROLE-QA`、Stage A→B の `ROLE-ARCH` とは別ロール設定）で `tpl_94_independent_review.md` Stage B 最終7観点・4区分レビュー（`MUST` 1件以上で完了拒否し追加コミットで是正・最大2回再審査、`HUMAN-CHECK` 完了報告明示、`SHOULD` 今回修正または切り出し明記）を実施し、`PASS` 後に初めて `status: "done"`・`docs/backlog/done/` 移動・確定コミット後に `git checkout --detach` を実行。

#### ステップ4: 人間が変更差分（またはプルリクエスト）をレビューする
- 変更されたマスター設計書の差分、ソースコード、テスト結果、7区分コミット履歴、および `docs/backlog/done/PBI-xxx.md` のトレーサビリティ記録を確認します。

### 5.4 手動開発時 vs 24H365D自律デーモン開発時の工程表・合否判定基準

手動開発モードと 24H365D 自律デーモンモード（`scripts/autonomous_daemon.py`）では、**作業工程（Stage A `[A-Plan]` → 移行ゲート → Stage B Phase 1〜6 `[B1-Req]`〜`[B6-RTM]` → DoD → PR）は完全に同一**であり、**Stage A→Stage B 移行ゲートの承認主体のみ**が異なります。24H365D 時の DoD 定義は変更せず、最終的な `main` マージは双方とも人間の判断となります。

| 工程 | 実行主体（手動 / 24H365D） | 必須成果物 | 合否判定基準・判定手段 |
| :--- | :--- | :--- | :--- |
| **0. Stage A: PBI起票・解析 (`[A-Plan]`)** | 手動: 対話エージェント<br>24H365D: `stage_a` ワーカー（`ROLE-PM`） | `docs/backlog/todo/PBI-xxx_*.md` | ・タスク開始時プロトコル（`git branch -m` によるブランチ規約是正）完了<br>・`tpl_98` 準拠（Frontmatter 8項目、5章、GWT形式AC、禁止曖昧語 0件、Q-09 違反 0件）<br>・レビュー承認後 `[A-Plan]` コミット作成（修正時は `--amend` せず追加コミット） |
| **0.5 Stage A→B 移行ゲート** | 手動: 独立セッション補助レビュー ＋ **人間承認**<br>24H365D: 独立審査エージェント（`ROLE-ARCH`） | レビュー結果 / ゲート判定（`tpl_94` 6観点＋4区分） | ・**手動時**: 別コンテキストの独立セッション（`tpl_94_independent_review.md` 6観点・根拠表必須・`MUST`/`HUMAN-CHECK`/`SHOULD`/`NITS` 4区分）＋ Docker 内 `review-gate` を**人間レビューの補助**として実行後、**人間が明示的に移行許可**した場合のみ合格（自動移行禁止）<br>・**24H365D時**: `evaluate_stage_a_to_b_gate` が自己承認（`ERR-VAL-005`）を拒否し、`review_ai`（`parse_independent_review_output`）が根拠表6観点・`MUST` 0件（根拠欠落は `ERR-VAL-008` `REJECT`）を確認して `PASS` 判定時のみ移行（`REJECT` は最大2回再起票、`HUMAN-CHECK`・`ASM-NNN` 時は `ESCALATE` 保留し日報セクション2へ自動計上） |
| **1. 要件定義（差分＋総合テスト仕様 / `[B1-Req]`）** | `ipa-requirements-analyst`<br>・`ipa-qa-engineer` | `docs/01_requirements/01_requirements_specification.md`<br>`docs/04_test/01_test_specification.md`（`TEST-ST-*`） | ・`REQ-*` と GWT 形式 AC の追記（`bugfix` は既存要件特定）、未確定事項の `【仮定: ASM-NNN】` 化、**総合テスト仕様（`TEST-ST-*`）同時編集**、PBI `related_req_ids`/`related_test_ids` 記録、`[B1-Req]` コミット作成 |
| **2. 方式設計（差分＋結合テスト仕様 / `[B2-Arch]`）** | `ipa-system-architect`<br>・`ipa-qa-engineer` | `docs/02_basic_design/*.md`<br>`docs/04_test/01_test_specification.md`（`TEST-IT-*`） | ・機能の振る舞い・外部I/F（`EXT-*`）・エラーコード一覧更新＋**結合テスト仕様（`TEST-IT-*`）同時編集**（設計・結合テスト仕様とも変更なし時のみ `[B2-Arch]chore: N/A {理由}` の `--allow-empty` 空コミット作成） |
| **3. 詳細設計（差分＋単体テスト仕様 / `[B3-Detail]`）** | `ipa-detail-designer`<br>・`ipa-qa-engineer` | `docs/03_detail_design/*.md`<br>`docs/04_test/01_test_specification.md`（`TEST-UT-*`） | ・影響調査、`MOD-*`/`PRG-*`/`FN-*` 差分更新、**単体テスト仕様（`TEST-UT-*`）同時編集**、PBI `related_mod_ids`/`related_test_ids` 記録、`[B3-Detail]` コミット作成（**実装前設計書差分ゲートの通過条件**） |
| **4. 実装・ビルド検証 (`[B4-Impl]`)** | `ipa-detail-designer`（`ROLE-DEV`） | `src/`, `scripts/`, `.agents/`, `docs/` 等 | ・全行直上平易コメント規則・`@spec` タグ遵守<br>・Docker 内 `npm run build` 終了コード `0`（コンパイルエラー 0件）、`[B4-Impl]` コミット作成 |
| **5. テスト実装・実行 (`[B5-Test]`)** | `ipa-qa-engineer` | `tests/`, `docs/04_test/02_test_report.md` | ・`[B1-Req]`〜`[B3-Detail]` で策定済みの `TEST-*` に対応するテストコード実装・実行・全件合格・テスト成績書数値サマリー更新、`[B5-Test]` コミット作成 |
| **6. RTM・DoD (`[B6-RTM]`)** | `ipa-traceability-validator`<br>（24H365D時はデーモン本体が `dod_commands` を独立実行） | `docs/05_traceability/01_traceability_matrix.md`, `docs/backlog/in_progress/PBI-xxx_*.md` | ・24H365D DoD（不変）: `npm run build`, `unittest`, `verify_rtm.py` がすべて終了コード `0`<br>・PBI 全 AC `[x]`、`status: "testing"`（`in_progress/` 維持）、`[B6-RTM]` コミット作成 |
| **6.5 Stage B 最終独立レビューゲート** | 手動: 独立セッション（既定 `ROLE-QA`）<br>24H365D: `stage_b_review` ワーカー（`stage_b_reviewer_role`、既定 `ROLE-QA`） | レビュー結果（`tpl_94` 7観点・4区分）・`docs/backlog/done/PBI-xxx_*.md` | ・Stage A→B（`ROLE-ARCH`）とは別ロール設定の独立セッションで7観点・根拠表必須・4区分審査を実施し、`PASS` 後に初めて `done/` 移動（`status: "done"`）＆`detach`（`MUST` は `max_stage_b_review_retry`=2回まで差し戻し・超過時は引き渡しまたは `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離、`HUMAN-CHECK` は完了報告明示または `STAGE_B_REVIEW_ESCALATED` 日報計上、`SHOULD` は今回修正または切り出し明記） |
| **7. PR作成・`main`マージ** | 手動: Worktreeデタッチ → 人間PR/マージ<br>24H365D: `verify_github_identity_gate` → PRドラフト生成（**PRまでがAI上限**） | `docs/reports/pr_drafts/PR_*.md` / GitHub PR | ・事前アカウント検証ゲート（`N-Y-Public` / `330902043`）通過<br>・**最終的な `main` ブランチへのマージ判断は人間が実施** |

### 5.5 工程分割ハイブリッドリレー運用（クラウドLLM・ローカルLLM併用）

24H365D自律デーモン（`scripts/autonomous_daemon.py` / `scripts/autonomous_dev_loop.py run-daemon`）は、既定モード `daemon.stage_execution_mode: "split"` により Stage B を単一ワーカーではなく **`B1-Req` → `B2-Arch` → `B3-Detail` → `B4-Impl` → `B5-Test` → `B6-RTM`** の6工程独立セッションとしてリレー実行します（明示的に `--stage-execution-mode legacy_single` または設定ファイル指定時のみ旧単一 `stage_b` 退避経路を使用可能）。

1. **推奨ハイブリッド分担設定の適用**:
   - 監視GUI（`SCR-011`）の「推奨ハイブリッドプリセット適用」または `scripts/autonomous_config.json` の `repositories[].stage_agents` により、上流（`A-Plan`, `B1-Req`, `B2-Arch`）をクラウドLLM（例: `antigravity` / `gemini-4-neon`）、PBI審査・下流・最終審査（`A-Review`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`, `B-Review`）をローカルLLM（例: `hermes` / `ternary-bonsai-2.5-27b`）へ割り当てます。
2. **成果報告・作業依頼書の自動受け渡しと検証**:
   - 各工程境界でオーケストレーターが `docs/reports/handoff/PBI-xxx/` 配下へ `01_a_plan_to_b1.md`〜`07_b6_review_report.md` を自動生成し、必須Frontmatter・4セクション・未置換プレースホルダ0件・Q-09検証を通過したパスを環境変数 `AUTONOMOUS_HANDOFF_PATH` および `{handoff_path}` で次工程へ渡します。
   - `multi_agent_gate.require_human_pbi_approval: true`（既定 `false`）または `--require-human-pbi-approval` 指定時は、`A-Review` 通過後に `PBI_APPROVAL_PENDING` として一時待機し、日報・GUIで `[APPROVE: PBI-xxx]` を指示すると次サイクルから `B1-Req` を再開します。
3. **`B5-Test` ローカル自己デバッグ反復とクラウドLLMエスカレーション**:
   - `B5-Test` でビルド・テスト検証が失敗した場合、設定された `escalation_retry_threshold`（既定 `3` 回、`1`〜`10`）まではローカルLLMのみで失敗詳細を引き継いで反復修正し、連続失敗が上限に達した時点でのみ `escalation_agent_provider` / `escalation_model_name` へ自動エスカレーションして記録を残します。
4. **二層Docker隔離と `B-Review` 差し戻し再リレー**:
   - `B4-Impl` / `B5-Test` 等の `require_docker_isolation: true` 工程では、AIワーカー呼出はホストCLI/HTTP・ビルドとテスト検証コマンドは `docker compose run --rm app` 隔離で実行されます。`B6-RTM`・`dod` 後の `B-Review`（`stage_b_review`）で `REJECT` が出た場合は `07_b6_review_report.md` を生成し、指定された差し戻し先工程（`B4-Impl` / `B5-Test` / `B6-RTM` 等）から再リレーします。

---

## 6. 検証結果エビデンス（導入時の歴史的実行記録）

> [!NOTE]
> 以下は Issue #4 初期導入時点（現行 `DOC-GOV-003` / `DOC-GOV-004` 正本ID体系への移行前）の歴史的実行記録です。現行の正本設計図書・ID体系・テンプレート検証は `verify_rtm.py`（引数なし / `--mode all`）を実行してください。

Dockerコンテナ内での検証スクリプトおよびTypeScriptビルド実行結果：

- **`verify_rtm.py` 実行結果**:
  - テンプレート＆PBI RTM検査: `PBI: 1件` (`PBI-001_sample.md` + 初期ベースライン `PBI-000`), `REQ: 9件` (`REQ-F-001`〜`003`, `REQ-NFR-001`〜`006`), `MOD: 3件` (`MOD-001`〜`003`), `TEST: 8件` (`TEST-UT-001`〜`003`, `TEST-IT-001`〜`002`, `TEST-ST-001`〜`003`) → **PBI↔REQ↔MOD↔TEST 双方向追跡率 100%（断絶 0件）**
  - プロジェクト正本設計図書検査: `REQ-FNC: 7件`, `MOD: 4件`, `PRG: 4件` → **完全一致（断絶 0件）**
  - Antigravity 2.0 / Claude Code 構成ファイル検査: `.agents/rules/ipa-process-gate.md`, `.agents/skills/*/SKILL.md`, `.agents/plugins/marp-slide-mcp-tools/{plugin.json,mcp_config.json}`, `.agents/mcp_config.json`, `.mcp.json` → **構文エラー 0件**
  - 終了コード: `0 (PASS)`

---

## 7. Antigravity 2.0 Worktree 連携統制と IDE でのシームレス確認手順

### 7.1 なぜブランチ重複エラーが発生するのか
Git の Worktree 機構では、「1つのブランチは同時に2つ以上の作業ディレクトリ（Worktree）でチェックアウトできない」という排他ロック仕様があります。
Antigravity 2.0 はタスクごとに独立した Worktree（`.../worktrees/<repo>/<branch>`）を作成して開発を行うため、タスク完了時にエージェントが作業ツリーのブランチを保持したままだと、Antigravity IDE（メインリポジトリ / DevContainer）側で当該ブランチへ `git checkout` しようとした際に以下のエラーが発生します：

```text
fatal: '<branch>' is already used by worktree at '...'
```

### 7.2 解決策：タスク完了プロトコル（HEAD のデタッチ）
`AGENTS.md` / `GEMINI.md` 第5章に規定された **タスク完了プロトコル** により、エージェントはコミット完了後に必ず自身の Worktree をデタッチ（`git checkout --detach`）します。
これにより：
- コミット内容やブランチの実体は完全に維持されたまま、ブランチ名の排他ロックのみが即座に解放されます。
- Antigravity IDE（DevContainer / ホスト環境）側で、一切のエラーなしに目的のブランチをシームレスに `git checkout <branch>` して確認できます。

### 7.3 過去の未デタッチ Worktree を一括解放するコマンド
もし過去のタスクによってブランチがロックされた Worktree が残っている場合は、以下のコマンドで一括解放できます：

```powershell
# Windows (PowerShell):
.\dev.ps1 unlock-worktrees

# Linux / Mac / WSL (Bash):
./dev.sh unlock-worktrees
```

