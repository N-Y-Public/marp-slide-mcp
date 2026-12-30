# Antigravity Agent Guidelines & Project Rules

This repository is a public Open Source Software (OSS) project for `marp-slide-mcp`.
All AI agents operating in **Antigravity 2.0** and **Antigravity IDE** MUST strictly follow the rules defined in this document.

---

## 1. CRITICAL MANDATE: Docker Development Environment Only

> [!IMPORTANT]
> **NEVER execute development commands directly on the host machine.**
> All installations, builds, type checking, tests, Marp conversions, and script executions MUST run inside the Docker container.

### Execution Policy
- **Antigravity IDE**: Open and operate within the DevContainer (`ms-vscode-remote.remote-containers`).
- **Antigravity 2.0 / Terminal Commands**: When executing shell commands from the host, always route them through Docker Compose:

```bash
# General command execution
docker compose run --rm app <command>

# Or use the provided helper scripts:
# Windows (PowerShell):
.\dev.ps1 run npm run build
.\dev.ps1 run npm run build:pdf

# Linux / Mac / WSL (Bash):
./dev.sh run npm run build
./dev.sh run npm run build:pdf
```

### Standard Automated Development Workflow
- **Dependency installation**: `docker compose run --rm app npm install`
- **TypeScript Build**: `docker compose run --rm app npm run build`
- **Slide PDF Export**: `docker compose run --rm app npm run build:pdf`
- **Slide PPTX Export**: `docker compose run --rm app npm run build:pptx`
- **Start MCP Server**: `docker compose run --rm app npm run start`
- **Traceability Matrix Audit**: `docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`

---

## 2. OSS Privacy & Identity Protection

> [!CAUTION]
> **NO PERSONAL IDENTIFIABLE INFORMATION (PII) OR LOCAL HOST PATHS.**
> This repository is publicly published on GitHub (`https://github.com/N-Y-Public/marp-slide-mcp`).

1. **Git Author / Committer Identity**:
   - Name: `N-Y-Public`
   - Email: `330902043+N-Y-Public@users.noreply.github.com`
   - Never use personal names or private email addresses.
   - The `.githooks/pre-commit` hook automatically enforces this policy.
   - In all design documents, review records, and test reports, use role IDs (e.g., `ROLE-PM`, `ROLE-ARCH`, `ROLE-DEV`, `ROLE-QA`) or `N-Y-Public`—never personal real names.

2. **No Local Host Paths**:
   - Never commit or log host-specific absolute paths (such as `/Users/...`, `/home/...`, or `C:\path\to\...`).
   - Always use relative paths from the repository root (e.g. `./slides/...`, `./src/...`, `./docs/...`) or `<repo>` placeholders in test evidence.

3. **No Secrets / Credentials**:
   - Never commit `.env`, API keys, tokens, or credential files.
   - Refer to `.gitignore` for excluded patterns.

4. **Pre-Execution Identity Gate (GitHub Operations)**:
   - Before executing any mutating GitHub operations (creating issues, PRs, comments, branches, or pushes) via GitHub MCP tools or GitHub API, all AI agents **MUST** first execute `get_me` to verify the authenticated user identity.
   - Enforced Identity Criterion:
     - Expected Account Login: `process.env.EXPECTED_GITHUB_LOGIN || "N-Y-Public"`.
     - Expected Account ID: If `EXPECTED_GITHUB_ID` is set, verify `id.toString() === process.env.EXPECTED_GITHUB_ID`. If unset and the login is the default `"N-Y-Public"`, enforce `id === 330902043`.
   - If `login` does NOT match the expected account or the check fails, the agent MUST immediately abort the operation and report the identity mismatch blocker to the user. Never perform GitHub write operations under unverified or mismatched accounts.

---

## 3. Project Architecture & Manual Source Integration

1. **Source Code Structure**:
   - Source files (TypeScript MCP server, custom Marp business themes, PPTX converter, slide templates, prompts, IPA design docs) are managed under `src/`, `themes/`, `slides/`, `templates/`, `prompts/`, `pptx_converter/`, and `docs/`.
   - The container image contains Node.js 22 LTS, Python 3, headless Chromium, Japanese CJK fonts (`fonts-noto-cjk`), and Puppeteer dependencies to guarantee pixel-perfect Marp PDF exports.

2. **Automated Verification Before Commit**:
   - Always ensure TypeScript compiles cleanly: `docker compose run --rm app npm run build`
   - Verify slide export renders properly if slide changes occur: `docker compose run --rm app npm run build:pdf`
   - Verify requirement-to-test traceability when design or implementation changes occur: `docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`

---

## 4. IPA Common Frame 2013 (SLCP-JCF2013) × PBI-Driven Agile Governance

This repository adopts a hybrid development governance framework combining **PBI-driven Agile development (Macro)** with **IPA Common Frame 2013 (SLCP-JCF2013) V-Model / W-Model quality gates (Micro)** (derived from `claude-code-project-pack` and optimized for Antigravity 2.0). Detailed gate criteria are enforced via `@[ipa-process-gate.md](.agents/rules/ipa-process-gate.md)`.

### 4.1 PBI-Driven Micro-Waterfall Sequence & Implementation Gate

All new feature development (`feature`), enhancements (`enhancement`), and bug fixes (`bugfix`) MUST start from a structured PBI file (`docs/backlog/*/PBI-xxx*.md`) and execute the five-stage IPA micro-cycle orchestrated by `ipa-pbi-orchestrator`:

```mermaid
flowchart LR
    P0["0. Stage A: PBI起票・解析<br>[A-Plan]"] --> P1["1. 要件+総合テスト仕様<br>[B1-Req]"]
    P1 --> P2["2. 方式設計+結合テスト仕様<br>[B2-Arch]"]
    P2 --> P3["3. 詳細設計+単体テスト仕様<br>[B3-Detail]"]
    P3 -->|PBI設計差分ゲート| P4["4. 実装・ビルド<br>[B4-Impl]"]
    P4 --> P5["5. テスト実装・実行<br>[B5-Test]"]
    P5 --> P6["6. RTM更新・完了<br>[B6-RTM]"]
    P6 -.->|PBI↔REQ↔MOD↔TEST検証| P0
```

> [!IMPORTANT]
> **Stage A → Stage B 移行ゲート分岐（手動開発 vs 24H365D自律デーモン）**:
> - **手動開発モード（対話セッションでの「Issue #xxx に対応せよ」等の依頼時）**:
>   1. Stage A（ブランチ是正 ＋ `docs/backlog/todo/PBI-xxx_*.md` への `## 0. 解説` 4項目・平易記述を含む起票）を完了したら、**起票セッションとは分離された別コンテキストの独立セッション（`docs/templates/tpl_94_independent_review.md` の6観点チェックリスト・根拠表必須・`MUST`/`HUMAN-CHECK`/`SHOULD`/`NITS` 4区分判定）および Docker 内 `autonomous_dev_loop.py review-gate` による補助レビュー**を実施する（`MUST` は格下げ禁止で1件でも無条件 `REJECT`、`HUMAN-CHECK` は4点セット必須、`SHOULD` は今回対応または新規PBI/Issue切り出し必須、`NITS` は任意）。
>   2. 独立レビュー結果（`HUMAN-CHECK` 4点セットを含む）を**人間レビューの補助情報**として添えた上で人間に PBI レビューを依頼し、**必ずツール実行を停止する**。独立レビューが `PASS` であっても、**人間から明示的な承認指示（「問題ない」「Stage Bへ進め」等）を受領するまで Stage B（フェーズ 1〜6）へ絶対に進まないこと**。
> - **24H365D自律デーモンモード（`scripts/autonomous_daemon.py` / `run-daemon` 実行時）**:
>   - 作業工程は手動時と完全に同一としつつ、この場合のみ Stage A→Stage B 移行を独立審査エージェント（`ROLE-ARCH` による `evaluate_stage_a_to_b_gate` ＋ `review_ai` 独立AI多観点レビュー併用）が人間の明示的指示なしで判定・進行する（`HUMAN-CHECK` 時は `ESCALATE` 遷移し日報セクション2へ自動計上）。さらに Stage B（DoD 検証後）も独立審査エージェント（`stage_b_reviewer_role`、既定 `ROLE-QA`。`ROLE-ARCH` とは別ロール設定）による `stage_b_review`（7観点・4区分）を必須実行し、`PASS` 後にのみ `done/` 移動および PR ドラフト生成へ進む（`MUST` 時は `max_stage_b_review_retry`=2回まで差し戻し・超過時 `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離、`HUMAN-CHECK` 時は `STAGE_B_REVIEW_ESCALATED` として日報計上、`SHOULD` は今回修正または切り出し明記）。24H365D時の DoD（`npm run build`, `unittest`, `verify_rtm.py`）は現状のまま不変とし、AIの自律作業上限は **PR作成（またはPRドラフト生成）まで**、最終的な `main` マージは必ず人間の判断とする。
>
> **生成AI運用時の7区分コミットタイミング・メッセージ規格 (`.githooks/commit-msg`)**:
> - **タイミング**: Stage A→B ゲート到達時（`[A-Plan]`）および Stage B 各フェーズ完了時（`[B1-Req]`, `[B2-Arch]`, `[B3-Detail]`, `[B4-Impl]`, `[B5-Test]`, `[B6-RTM]`）に、1フェーズにつき1コミットを実行する。Stage A レビュー指摘の反映時は `git commit --amend` を行わず追加の `[A-Plan]docs: ...` コミットを作成する。
> - **書式**: 1行目件名を `[{タイミング記号}]{性質記号}: {コミット概要日本語}` とする（性質記号: `feat` / `fix` / `docs` / `refactor` / `test` / `chore`、`]` 直後の空白・スコープ表記なし）。変更がないタイミングでは `[{タイミング記号}]chore: N/A {変更がない理由の説明}` として `git commit --allow-empty` で空コミットを作成する。
> - **機械検証と2層分離**: `.githooks/commit-msg` が規約適合およびリポジトリオーナー専用の `main` 公開用 `[Squash]{性質記号}: ...` を検査する（外部コラボレーターは PR 経由マージのみ許可、`Merge ` / `Revert ` は自動通過、外部コントリビューターの手動作業時は `SKIP_COMMIT_MSG_CHECK=1` で回避可能、生成AI運用時は回避禁止）。
>
> **工程別独立エージェント実行とハンドオフ文書プロトコル (`tpl_87`〜`tpl_93`)**:
> - Stage A（`A-Plan`/PBI独立レビュー）および Stage B 各工程（`B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM`/最終独立レビュー）は、工程ごとに独立したエージェントセッション（クラウドLLM・ローカルLLM混在可）で分割実行できる仕様とする。
> - 工程間の引き継ぎおよび最終独立レビュー `REJECT` 時の修正工程への差し戻しには、`docs/templates/tpl_87_handoff_a_plan_to_b1.md`〜`tpl_93_handoff_b6_review_report.md`（全7種：前工程完了証跡・64K枠等ローカルLLM向け局所化入力一覧・Exit Criteria・制約事項を完備）を用い、実体は `docs/reports/handoff/PBI-xxx/` 配下に配置して `.gitignore` によりリポジトリ非汚染（コミット対象外）とする。
>
> **PBI駆動・実装前設計書差分レビュー強制原則 (PBI Pre-Implementation Design Gate)**:
> **実装コード（`src/`, `pptx_converter/`, `themes/`, `marp.config.js`）の変更は、対象となる `PBI-xxx.md` が存在し、かつそのPBIに対応する詳細設計書（`docs/03_detail_design/` または `docs/templates/tpl_01_software_structure_design.md`）の差分更新が完了している場合のみ許可する。**
> - **Living Documentation（差分更新原則）**: PBIごとにゼロから巨大な設計書を作るのではなく、既存のマスター設計書に対してPBI単位で差分を追記・更新する。
> - **PBI種別テーラリング**: `feature`（全工程実施）、`enhancement`（影響設計書の差分更新＋実装＋テスト＋RTM）、`bugfix`（原因特定・詳細設計乖離確認＋修正実装＋回帰テスト＋RTM、方式設計・結合テスト仕様とも変更不要時のみ `[B2-Arch]chore: N/A {理由}` 空コミット）。
> - **越境ルール**: 宣言された現在工程の外の作業を行う必要がある場合は、黙って越境せず、必ずユーザー（承認者）へ「現在の工程はXですが、工程Yの作業へ越境しますか？」と確認し、合意と理由を記録してから着手すること。

### 4.2 Ambiguity & Assumption Control (曖昧さ排除・仮定管理)

1. **テスト可能な要件・PBI受入基準記述**:
   - PBIの受入基準（AC）および機能要件（`REQ-FNC-xxx`）は、`Given（前提）/ When（操作）/ Then（観測可能な期待結果）` 形式で記述する。「適切に」「速やかに」「使いやすく」等の曖昧表現は禁止する。
2. **曖昧さ4分類の検出とエスカレーション**:
   - 要件や仕様に **【未定義】【多義】【暗黙】【矛盾】** を発見した場合は、AIの独断で仕様を捏造せず、推奨案付きの選択肢形式でユーザーへ確認を行う。
3. **仮定マーカー (`【仮定: ASM-NNN】`)**:
   - 未確定事項を残したまま暫定進行が承認された場合は、PBI・設計書・テスト仕様書・コードコメントの該当箇所に `【仮定: ASM-NNN】` を明記し、確定時に機械検索（grep）で確実に巻き戻せる状態を保つ。仮定の多段積みは最大2段までとし、3段目は必ず人間へエスカレーションする。

### 4.3 Quality Gates (QCD基準) & Separation of Concerns

| ゲートID | 統制項目 | 合否基準（デフォルト確定値） | 担当スキル / 検証手段 |
| :--- | :--- | :--- | :--- |
| **Q-01 / Q-11** | 生成と検証の分離 | 設計書・コードの作成と品質監査・RTM検証を分離（自己申告のみの完了禁止） | `ipa-qa-engineer` / `ipa-traceability-validator` |
| **Q-02** | 設計・コード`MUST`指摘残存 | 重大欠陥（`MUST`指摘）・ビルドエラー残存 **0件**（格下げ禁止・`SHOULD`放置 **0件**） | `docker compose run --rm app npm run build` / `tpl_94_independent_review.md` |
| **Q-03** | トレーサビリティ断絶 | `PBI-*` ↔ `REQ-*` ↔ `MOD-*` ↔ `TEST-*` の孤立・未定義参照 **0件** | `verify_rtm.py` による自動検査 |
| **Q-06** | エラー空間の閉鎖 | 準正常系（定義済みエラーコード）と異常系受け皿（「上記以外（未定義エラー）」）の明記 | `ipa-system-architect` / `ipa-qa-engineer` |
| **Q-09** | セキュリティ・PII保護 | Critical/High脆弱性 **0件**、実名・ローカル絶対パス混入 **0件** | `.githooks/pre-commit` / 静的監査 |
| **Q-10** | コーディング規約準拠 | `docs/00_project_charter/02_coding_standards.md`（**全行直上平易コメント規則**）100%遵守 | `ipa-detail-designer` / `ipa-qa-engineer` |
| **D-01** | 進捗完了定義（0/100原則） | PBI・成果物の完了は「RTM検証・レビュー確認済み（100%）」のみ。「90%完了」等の曖昧報告は無効 | 全工程共通 |

### 4.4 Antigravity 2.0 Specialized Skills & Templates Catalog

| 工程 / 領域 | スキル名 (`.agents/skills/`) | 役割・責務 | 参照・更新対象テンプレート (`docs/templates/`) | 既存成果物配置先 (`docs/`) |
| :--- | :--- | :--- | :--- | :--- |
| **工程統制ルール** | `@[ipa-process-gate](.agents/rules/ipa-process-gate.md)` | PBI駆動V字/W字工程順序の強制、実装前設計差分ゲート判定、越境管理、QCD基準審査 | 全テンプレート共通 | `docs/README.md` |
| **0. PBI統制司令塔** | `ipa-pbi-orchestrator` | PBI起票・解析（`## 0. 解説` 4項目含む）、4区分独立レビュー統制、工程別独立実行・7種ハンドオフ連携、Step 1〜5（要件→設計差分→実装→テスト→RTM）の直列実行 | `tpl_98_pbi_template.md`, `tpl_95_issue_completion_comment.md`, `tpl_94_independent_review.md`, `tpl_87`〜`tpl_93` | `docs/backlog/{todo,in_progress,done}/`, `docs/reports/handoff/` (`.gitignore`) |
| **1. 要件定義(差分)** | `ipa-requirements-analyst` | PBIに基づく業務/機能要件（`REQ-FNC-*`）・AC差分追記、IPA非機能要求グレード6大項目定義、**総合テスト仕様（`TEST-ST-*`）同時編集** | `tpl_01_requirements_specification.md` | `docs/01_requirements/` |
| **2. 方式設計(差分)** | `ipa-system-architect` | システム構成（Mermaid）、基盤環境、外部I/F差分更新、エラーコード空間閉鎖、方式審査、**結合テスト仕様（`TEST-IT-*`）同時編集** | `tpl_01_system_architecture.md` | `docs/02_basic_design/` |
| **3. 詳細設計(差分)** | `ipa-detail-designer` | ER図・データモデル、モジュール分割（`MOD-*`）、内部I/F・処理論理の差分更新、**単体テスト仕様（`TEST-UT-*`）同時編集**、規約準拠実装 | `tpl_01_software_structure_design.md` | `docs/03_detail_design/` |
| **4. 品質保証・テスト** | `ipa-qa-engineer` | `[B1-Req]`〜`[B3-Detail]` で設計図書と同時編集する単体/結合/総合テスト仕様（`TEST-*`）策定、`[B5-Test]` でのテスト実装・実行・成績書記録、`[B6-RTM]` 後・`done/` 移動前の独立セッション Stage B 7観点レビュー（既定 `ROLE-QA`、4区分判定） | `tpl_01_test_specification.md`, `tpl_94_independent_review.md` | `docs/04_test/` |
| **5. 追跡性検証** | `ipa-traceability-validator` | `PBI` ↔ `REQ` ↔ `MOD` ↔ `TEST` の双方向RTM更新・`verify_rtm.py` による機械的整合性検証 | `tpl_01_traceability_matrix.md` | `docs/05_traceability/` |
| **プレゼン生成** | `marp-slides` | 設計図書・要件定義・レビュー報告書のMBB標準Marpスライド自動生成・PDF/PPTX出力 | `templates/スライド*_テンプレ.md` | `slides/` |

---

## 5. Worktree 運用統制・タスクライフサイクルプロトコル

Antigravity 2.0 はタスクごとに独立した Git Worktree を作成して自律開発を行います。一方、開発者・レビュー担当者は Antigravity IDE（メインリポジトリ / DevContainer）側で成果物を直接確認・検証します。両者をシームレスかつ規約準拠で連携させるため、**エージェントはタスク開始時およびタスク完了時に以下のプロトコルを順序通りに完遂すること**。

### 5.1 タスク開始時プロトコル (Task Initiation Protocol) & ブランチ自動是正
1. **ブランチ命名規約の自動検査**:
   - Worktree作成時、Antigravity 2.0 はユーザーの初期指示（例: `Issue #8 に対応せよ`）から簡易スラッグ（`resolve_issue_eight` 等のフラットなsnake_case）を自動採番してブランチを生成する。これは本リポジトリの統一ブランチ命名規約（`{作業種別}/{アカウント名またはAI名}/issue-{issue番号}/{作業説明ケバブケース}`）に反する。
   - したがって、エージェントはセッション開始時（PBI着手・初期化フェーズ）、必ず現在のブランチ名（`git branch --show-current`）を検査すること。
2. **規約準拠ブランチ名への即座改名 (`git branch -m`)**:
   - 現在のブランチ名がリポジトリ規約に合致しない場合、エージェントは対象Issue情報に基づき規約準拠のブランチ名を自動導出し、直ちに `git branch -m <compliant_branch_name>` を実行して是正すること。
   - **ブランチ名フォーマット**:
     ```text
     {作業種別}/{アカウント名またはAI名}/issue-{issue番号}/{作業説明ケバブケース}
     ```
     - 作業種別 (`type`): `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
     - アカウントまたはAI名: 各自のGitHubアカウント名、またはAI識別子（`process.env.EXPECTED_GITHUB_LOGIN || "antigravity-2.0"`）
     - issue番号: 関連するGitHub Issue番号（例: `issue-8`）
     - 作業説明: ハイフン区切りの英語小文字（ケバブケース）
     - 指定例: `fix/antigravity-2.0/issue-8/worktree-branch-naming-compliance`
3. **Worktree ディレクトリ命名規約**:
   - ディレクトリパスにおける `/` の制約を考慮し、Worktreeディレクトリ名はブランチ名のスラッシュをアンダースコアに置換した `{作業種別}_{アカウント名またはAI名}_issue-{issue番号}_{作業説明ケバブケース}` をファイルシステム安全な標準形式とする。

### 5.2 タスク完了プロトコル (Task Completion Protocol) & Worktree 連携統制
1. **Git コミットの一元化（7区分規約遵守）**:
   - Stage A→B ゲート到達時（`[A-Plan]`）および Stage B 各フェーズ完了時（`[B1-Req]`〜`[B6-RTM]`）に、`[{タイミング記号}]{性質記号}: {コミット概要日本語}` 形式（設計図書・対応テスト仕様書の双方に変更なし時のみ `chore: N/A {理由}` の `--allow-empty` 空コミット）で各1コミットを作成する。
   - コミットはエージェント側のホスト環境（Worktree）から行い、コンテナ内と二重にコミットを作らない。

2. **Stage B 最終独立レビューと Worktree ブランチ排他ロックの解放 (最重要)**:
   - Git の仕様により「1つのブランチは同時に2つ以上の Worktree でチェックアウトできない」ため、Stage A 停止中は Worktree をデタッチせず維持する。Stage B では `[B6-RTM]` コミット完了後・`done/` 移動および `detach` 直前に、実装セッションと分離した独立セッション（`invoke_subagent` / 既定 `ROLE-QA`、Stage A→B の `ROLE-ARCH` とは別ロール設定）で `tpl_94_independent_review.md` の Stage B 7観点・4区分レビューを必須実施し、`MUST` ≥1件なら完了拒否し追加コミットで是正・再審査（最大 `max_stage_b_review_retry`=2回）、`HUMAN-CHECK` は完了報告明示、`SHOULD` は今回修正または切り出し明記、`PASS` 後に初めて PBI を `docs/backlog/done/` へ移動し、審査対象 40 桁 SHA を本文トレーラー `Stage-B-Review-SHA: <40-hex>` として含めた最終 `[B6-RTM]` コミットと `verify_rtm.py --require-terminal --pbi-id PBI-xxx` 合格の後に **必ず自身の Worktree の HEAD をデタッチ（`git checkout --detach`）すること**。
   - これにより、ユーザーが Antigravity IDE（メインリポジトリ / DevContainer）側で即座に作業ブランチ（`git checkout <branch>`）をチェックアウトして成果物を確認・検証できるようになる。
   - デタッチ後もコミットやブランチ実体は完全に保持され、一切のデータ損失は発生しない。

3. **ユーザーへの再開・確認案内**:
   - ユーザーが Antigravity IDE 側でスムーズに成果物を確認できるよう、対象ブランチ名および IDE での確認手順を回答内に明確に案内すること。


> **設計図書の記述規約**: 設計図書の記述は `docs/00_project_charter/03_documentation_standard.md`（`DOC-GOV-003`）と `docs/00_project_charter/04_id_numbering_rules.md`（`DOC-GOV-004`）に従い、図書別の章構造は `docs/templates/tpl_*.md` を正本とする。規約適合は `verify_doc_syntax.py`（`verify_rtm.py` から呼び出し）で機械検査する。
