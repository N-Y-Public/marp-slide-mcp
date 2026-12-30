---
name: ipa-pbi-orchestrator
description: >-
  Orchestrate PBI-driven agile development by executing the IPA Common Frame 2013
  quality cycle (requirements diff -> architecture/detail design diff -> implementation
  -> testing -> RTM validation) for a single Product Backlog Item (PBI-xxx.md). Use when
  creating a PBI from an issue/request or executing design, implementation, and testing
  for a PBI in docs/backlog/.
---

# IPA PBI駆動オーケストレータースキル (`ipa-pbi-orchestrator`)

本スキルは、**PBI（Product Backlog Item）駆動型アジャイル開発**の機動性と、**IPA共通フレーム2013（SLCP-JCF2013）** の厳格な品質保証サイクル（ミニ・ウォーターフォール）をハイブリッド統合する司令塔（Orchestrator）スキルである。
1つのPBIファイル（`docs/backlog/*/PBI-xxx*.md`）を起点として、**Stage A（PBI起票・独立補助レビュー・人間承認ゲート）** と **Stage B（既存のIPA各工程スキルを直列に呼び出す差分更新・規約準拠実装・テスト検証・RTM追跡性監査）** を厳格なゲート統制のもとで遂行する。
> **重要**: 手動開発モードでは Stage A 完了後に独立セッションの補助レビュー結果付きで人間に確認を求め、**人間の明示的承認なしに Stage B へ絶対に進まない**。24H365D自律デーモン稼働時のみ、独立審査エージェント（`ROLE-ARCH`）の判定により Stage A→B 移行を自動実施する（PR作成まで、最終 `main` マージは人間判断）。

> **基本信条**: 「マクロはPBI駆動のアジャイルで高速に回し、ミクロ（1つのPBI内部）はIPA共通フレームのV字/W字品質ゲートを1ミリも妥協せず通過させる。」

---

## 1. アーキテクチャ方針とテーラリング基準

### 1.1 マクロはアジャイル、ミクロはIPA準拠
- すべての機能追加・仕様変更・バグ修正は、定型構文のPBIファイル（`docs/backlog/todo/PBI-xxx_*.md`）を唯一の起点として開始する。
- PBIライフサイクルディレクトリ：
  - `docs/backlog/todo/` : 未着手PBI（`status: "todo"`）
  - `docs/backlog/in_progress/` : 設計・実装・テスト進行中PBI（`status: "designing" | "implementing" | "testing"`）
  - `docs/backlog/done/` : 完了・RTM監査通過済みPBI（`status: "done"`）

### 1.2 ドキュメントの「差分更新（Living Documentation）」原則
- PBIごとに毎回ゼロから別個の設計書を作るのではなく、既存のマスター設計書（要件定義書、方式設計書、詳細設計書、テスト仕様書、要件追跡マトリクス）に対して、**PBI単位で差分をインクリメンタルに追記・更新**する。

### 1.3 PBI種別（`type`）に応じたテーラリング（軽量化ゲート）

| PBI種別 (`type`) | 用途・対象 | 実行するIPAミクロ工程（テーラリング定義） |
| :--- | :--- | :--- |
| **`feature`**<br>（新機能） | 新規MCPツール、新規レイアウト、新規コンバーター機能等の追加 | **全工程を実施**:<br>1. 要件追加 (`REQ-*`) → 2. 方式・詳細設計更新 (`EXT-*`/`MOD-*`) → 3. 実装 → 4. 単体/結合/総合テスト (`TEST-*`) → 5. RTM更新 |
| **`enhancement`**<br>（改善） | 既存機能のパラメータ拡張、バリデーション強化、リサイズ閾値改善等 | **影響範囲の差分更新を実施**:<br>1. 既存要件/AC差分更新 (`REQ-*`) → 2. 影響する設計書の差分更新 (`MOD-*`) → 3. 実装 → 4. テスト更新・実行 (`TEST-*`) → 5. RTM更新 |
| **`bugfix`**<br>（バグ修正） | 既存仕様からの乖離修正、レイアウト崩れ修正、例外処理漏れ修正 | **軽量化ゲートを適用**:<br>1. 原因特定・既存詳細設計（`MOD-*`）との乖離確認（方式設計・結合テスト仕様とも変更不要時のみ `[B2-Arch]chore: N/A {理由}` 空コミット） → 2. 修正実装 → 3. 回帰テスト（`TEST-*`）追加・実行 → 4. RTM更新 |

---

## 2. 参照・更新対象ドキュメントおよび連携スキル

### PBIテンプレート・バックログおよびハンドオフテンプレート
- **PBI標準テンプレート**: `@[docs/templates/tpl_98_pbi_template.md](../../../docs/templates/tpl_98_pbi_template.md)`
- **工程間「成果報告・作業依頼書」テンプレート（全7種）**:
  - `docs/templates/tpl_87_handoff_a_plan_to_b1.md`（`A-Plan` 完了報告・独立レビュー / `B1-Req` 作業依頼書）
  - `docs/templates/tpl_88_handoff_b1_to_b2.md`（`B1-Req` 完了報告 / `B2-Arch` 作業依頼書）
  - `docs/templates/tpl_89_handoff_b2_to_b3.md`（`B2-Arch` 完了報告 / `B3-Detail` 作業依頼書）
  - `docs/templates/tpl_90_handoff_b3_to_b4.md`（`B3-Detail` 完了報告 / `B4-Impl` 作業依頼書）
  - `docs/templates/tpl_91_handoff_b4_to_b5.md`（`B4-Impl` 完了報告 / `B5-Test` 作業依頼書）
  - `docs/templates/tpl_92_handoff_b5_to_b6.md`（`B5-Test` 完了報告 / `B6-RTM`・最終独立レビュー作業依頼書）
  - `docs/templates/tpl_93_handoff_b6_review_report.md`（`B6-RTM`・最終独立レビュー完了報告 / `REJECT` 時差し戻し修正作業依頼書）
- **PBI管理ディレクトリ**: `docs/backlog/todo/`, `docs/backlog/in_progress/`, `docs/backlog/done/`
- **ハンドオフ文書配置先（`.gitignore` 対象・非汚染）**: `docs/reports/handoff/PBI-xxx/`（`01_a_plan_to_b1.md`〜`07_b6_review_report.md`）

### 順次呼び出す既存IPAスキル群
1. **要件定義（差分更新）**: `@[.agents/skills/ipa-requirements-analyst/SKILL.md](../ipa-requirements-analyst/SKILL.md)`
2. **方式設計（差分更新）**: `@[.agents/skills/ipa-system-architect/SKILL.md](../ipa-system-architect/SKILL.md)`
3. **詳細設計・実装（差分更新）**: `@[.agents/skills/ipa-detail-designer/SKILL.md](../ipa-detail-designer/SKILL.md)`
4. **テスト・品質監査（差分更新）**: `@[.agents/skills/ipa-qa-engineer/SKILL.md](../ipa-qa-engineer/SKILL.md)`
5. **トレーサビリティ検証**: `@[.agents/skills/ipa-traceability-validator/SKILL.md](../ipa-traceability-validator/SKILL.md)` (`verify_rtm.py`)
6. **工程統制ルール**: `@[.agents/rules/ipa-process-gate.md](../../rules/ipa-process-gate.md)`

---

## 3. 2段階の対話ワークフローと工程別独立エージェント実行仕様

Stage A（`A-Plan` / PBI独立レビュー）および Stage B の各工程（`B1-Req`, `B2-Arch`, `B3-Detail`, `B4-Impl`, `B5-Test`, `B6-RTM` / 最終独立レビュー）は、単一セッションで一気通貫実行する運用に加え、**工程ごとに全く別の独立エージェントセッション（クラウドLLM・ローカルLLM混在可）へ分割委譲して実行できる仕様**とする。

### 3.1 工程間「成果報告・作業依頼書（ハンドオフ文書）」引き継ぎプロトコル
1. **配置場所と非汚染ライフサイクル**:
   - 各工程の完了時に、担当エージェントは次工程用のハンドオフ文書を `docs/reports/handoff/PBI-xxx/` 配下（`01_a_plan_to_b1.md`〜`07_b6_review_report.md`）へ生成する。
   - `docs/reports/handoff/` は `.gitignore` に登録されており、Git リポジトリ（作業ツリー・コミット履歴）を一切汚染しない作業インターフェースとして管理する。
2. **必須 4 セクション構造（64K枠等ローカルLLM配慮）**:
   - 全テンプレートは共通 Frontmatter（`template_id: "TPL-GOV-087".."TPL-GOV-093"`, `doc_type: "handoff_report"`, `pbi_id`, `from_stage`, `to_stage`, `author_role`, `target_role`, `status`, `created_at_jst`）および以下 4 セクションを備える：
     1. `## 1. 前工程の完了証跡`: 確定コミットハッシュ/メッセージ、更新ファイル、関連 ID（`REQ-*`, `MOD-*`, `TEST-*` 等）、ビルド・テスト実測値。
     2. `## 2. 次工程の入力ファイル一覧（局所化対象）`: コンテキスト長に制約のあるローカルLLM（例：64K枠の27Bモデル）でも過不足なく読めるよう、参照すべき相対パスと行範囲を最小限に限定して指定。
     3. `## 3. 実施依頼内容・完了条件（Exit Criteria）`: 次工程の作業手順および機械的に検証可能な完了条件。
     4. `## 4. 制約事項・引き継ぎ注意事項`: Q-09（PII・ホスト絶対パス禁止）、Docker 実行原則、規約遵守、越境禁止。
3. **工程間対応表および `REJECT` 時差し戻し導線**:
   - `A-Plan` 承認後 → `tpl_87_handoff_a_plan_to_b1.md` (`01_a_plan_to_b1.md`) → `B1-Req`
   - `B1-Req` 完了後 → `tpl_88_handoff_b1_to_b2.md` (`02_b1_to_b2.md`) → `B2-Arch`
   - `B2-Arch` 完了後 → `tpl_89_handoff_b2_to_b3.md` (`03_b2_to_b3.md`) → `B3-Detail`
   - `B3-Detail` 完了後 → `tpl_90_handoff_b3_to_b4.md` (`04_b3_to_b4.md`) → `B4-Impl`
   - `B4-Impl` 完了後 → `tpl_91_handoff_b4_to_b5.md` (`05_b4_to_b5.md`) → `B5-Test`（Docker内自己デバッグ反復・詰まり時エスカレーション条件を含む）
   - `B5-Test` 完了後 → `tpl_92_handoff_b5_to_b6.md` (`06_b5_to_b6.md`) → `B6-RTM` / Stage B 最終独立レビュー（テスト成績・エスカレーション有無を含む）
   - Stage B 最終独立レビュー完了後 → `tpl_93_handoff_b6_review_report.md` (`07_b6_review_report.md`) → **`PASS` 時は `done/` 移動・確定、`REJECT`（`MUST` ≥1件）時は修正対象工程（`B4-Impl` / `B5-Test` / `B6-RTM` 等）へ差し戻し作業依頼書として引き継ぐ**。

```mermaid
flowchart LR
    subgraph StageA ["Stage A: PBI起票・独立補助レビュー・人間承認ゲート [A-Plan]"]
        U1["ユーザー指示:<br>『Issue #xxx に対応せよ』"] --> P0["PBI作成<br>(todo/PBI-xxx.md)"]
        P0 --> R0["独立セッション補助レビュー<br>(別サブエージェント + review-gate)"]
        R0 --> U2["人間レビュー依頼 & 強制停止<br>(承認後に [A-Plan] コミット)"]
    end

    subgraph StageB ["Stage B: PBIオーケストレーション実行フェーズ [B1-Req]〜[B6-RTM]"]
        U2 -->|『問題ない。設計・実装・テストまで完了させよ』| S0["Input解析 & in_progress移動"]
        S0 --> S1["Phase 1: 要件+総合テスト仕様<br>[B1-Req] コミット"]
        S1 --> S2["Phase 2: 方式設計+結合テスト仕様<br>[B2-Arch] コミット"]
        S2 --> S3["Phase 3: 詳細設計+単体テスト仕様<br>[B3-Detail] コミット"]
        S3 --> S4["Phase 4: 実装 & Build<br>[B4-Impl] コミット"]
        S4 --> S5["Phase 5: テスト実装・実行・成績書<br>[B5-Test] コミット"]
        S5 --> S6["Phase 6: RTM更新<br>[B6-RTM] コミット"]
        S6 --> R1["Stage B 最終独立レビュー<br>(別セッション ROLE-QA 7観点・4区分)"]
        R1 -->|PASS| D1["done/ 移動 & 確定コミット<br>git checkout --detach"]
        R1 -->|MUST ≥1| S4
    end
```

### Stage A: Issue・要求からのPBI起票・独立補助レビュー・承認ゲートフェーズ (`[A-Plan]`)
ユーザーから「Issue #xxx に対応せよ」または機能要望が提示された場合（手動開発モード）、または24H365D自律ループによりIssueが選定された場合：
0. **タスク開始時プロトコル（ブランチ自動検査・是正）**:
   セッション開始時、必ず現在のブランチ名（`git branch --show-current`）を確認する。Antigravity 2.0 等の自動採番による規約外ブランチ名（`resolve_issue_xxx` 等）の場合、直ちに `git branch -m <compliant_branch_name>`（例: `fix/antigravity-2.0/issue-8/worktree-branch-naming-compliance`）を実行して是正してからPBI起票を行う。
1. **PBI起票のみの実施（設計書・コード編集の禁止）**:
   直ちに設計書やコードを編集せず、`docs/templates/tpl_98_pbi_template.md` のフォーマットに従い `docs/backlog/todo/PBI-xxx_<slug>.md` を作成し、冒頭 `## 0. 解説` に技術部門の管理職が承認判断できる平易な4項目（`### 背景`, `### 作業内容`, `### 未対応時の影響・実害`, `### 実施による効果`）を実装詳細なしで記述した上で、曖昧さ4分類（【未定義】【多義】【暗黙】【矛盾】）を検出・整理する。
2. **独立セッションによる補助レビュー（手動開発モード時）**:
   手動開発モードでは人間への提示前に、起票セッションとはコンテキストを分離した独立セッション（Antigravity 2.0 では `invoke_subagent` による独立レビュアーサブエージェント）を起動し、`docs/templates/tpl_94_independent_review.md` の Stage A→B 6観点チェックリスト（確認根拠表の記入必須・根拠なしの一言通過禁止）および4区分判定基準（`MUST`［格下げ禁止・1件で無条件 `REJECT`］/`HUMAN-CHECK`［①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響の4点セット］/`SHOULD`［今回対応または新規PBI/Issue切り出し必須で放置禁止］/`NITS`［対応・起票不要の完全任意］）でレビューを実施し、さらに Docker 内で `autonomous_dev_loop.py review-gate --pbi docs/backlog/todo/PBI-xxx_*.md --drafter ROLE-PM --reviewer ROLE-ARCH` を実行する。`MUST` 指摘があれば Stage A 内で是正する。
3. **【強制停止ゲート】人間へのレビュー依頼（手動開発モード時）**:
   手動開発モードでは、作成した PBI と独立セッションの補助レビュー結果（6観点根拠表および `HUMAN-CHECK` 4点セットを含む）を人間レビューの補助情報として提示し、**ここで必ずツール実行を停止して人間の承認待ちとする**（Stage A 停止中は Worktree デタッチを行わない）。独立セッションが `PASS` を返した場合であっても、人間から「問題ない。Stage B まで完了させよ」等の明示的な移行許可を受領するまで Stage B（第4章 Phase 1〜6）へ絶対に進まない。また、レビュー指摘で PBI を修正した後に Stage A→B ゲートへ到達した際も、`git commit --amend` は使用せず追加の `[A-Plan]docs: ...` コミットを作成する。
4. **24H365D自律運用時のマルチエージェントStage A→Stage B移行ゲート審査（例外ルート）**:
   `scripts/autonomous_daemon.py`（または `autonomous_dev_loop.py run-daemon`）による24H365D自律開発運用時のみ、作業工程は手動時と同一のまま、Stage AからStage Bへの移行ゲートの判断を**起票エージェント（`pbi-drafter-agent` / `ROLE-PM`）とは異なる独立した厳格なレビュアーエージェント（`stage-gate-reviewer-agent` / `ROLE-ARCH`）**が実施する。静的検査（`evaluate_stage_a_to_b_gate`、自己承認 `ERR-VAL-005` 拒否）通過後、`multi_agent_gate.enable_ai_stage_a_review` が有効であれば独立セッション（`review_ai`）による `tpl_94_independent_review.md` 6観点レビューを併用し、`MUST` または `ERR-VAL-008` 時は `review_feedback` を引き継いで再起票、`HUMAN-CHECK`・未承認 `ASM-NNN` 時は `ESCALATE` として日報セクション2へ自動計上し、`PASS` 時のみ人間の明示的指示なしで `[A-Plan]` コミット後に Stage B へ移行する。なお、24H365D時の DoD（`npm run build`, `unittest`, `verify_rtm.py`）は現状のまま不変とし、AIの自律作業上限は PR（または PR ドラフト）まで、最終的な `main` マージは必ず人間の判断とする。
5. **定型テンプレートによる日報（1日3回）・週報（毎週水曜16:00）の発行**:
   - **日報**: 毎日 `07:30`（朝刊）、`11:50`（昼刊）、`18:00`（夕刊）の3回、必ず正本テンプレート `docs/templates/tpl_96_daily_report.md`（`## 0. 解説` 4項目含む）を用いてメンテナー向けに生成する（`scripts/generate_reports.py`）。
   - **週報**: 毎週水曜日 `16:00` に日報と併せて、必ず正本テンプレート `docs/templates/tpl_97_weekly_report.md`（`## 0. 解説` 4項目含む）を用いてプロジェクトとりまとめ（メンテナーの上司層）向けに生成する。週報は細かな実装詳細ではなく「何が課題または先週からの宿題で、どのような解決を行って、結果がどうで、新たな宿題事項はいつまでの何なのか」が一目でわかる構成とする。

### Stage B: 承認後の一気通貫オーケストレーション実行フェーズ
- **手動開発モード**: ユーザーから「問題ない。設計・実装・テストまで完了させよ」等の**明示的な承認指示を受領した場合のみ**、Stage A の成果物を `[A-Plan]` コミット（`[A-Plan]docs: ...`）として確定した上で、次節（第4章）の **Phase 1〜Phase 6** を順序通りに実行し、各フェーズ完了ごとに1コミットを作成する。
- **24H365D自律デーモンモード**: 独立審査エージェント（`ROLE-ARCH`）が `PASS` と判定した場合のみ、`[A-Plan]` コミット後に `stage_b` ワーカーを起動して第4章を実行し、DoD（Step 7）合格後に Stage B 最終審査ロール（`stage_b_reviewer_role`、既定 `ROLE-QA`）の独立セッション `stage_b_review` で7観点・4区分審査を実施し、`PASS` 後にのみ `done/` 移動および PR ドラフト生成へ進む（`REJECT` は `max_stage_b_review_retry` = 2回まで `review_feedback` 引継で再実装・上限超過時は `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離、`HUMAN-CHECK` は `STAGE_B_REVIEW_ESCALATED` として `human_check_items` 登録・日報セクション2計上）。

---

## 4. オーケストレーターの実行フロー定義（必須手順・7区分コミット連動）

> **コミット規約**: すべてのフェーズ完了時に `[{タイミング記号}]{性質記号}: {コミット概要日本語}`（性質記号: `feat` / `fix` / `docs` / `refactor` / `test` / `chore`）で1コミットを作成する。変更が0件のフェーズは `[{タイミング記号}]chore: N/A {変更がない理由の説明}` として `git commit --allow-empty` を実行する。

### 0. Input解析（着手・ステータス遷移）
1. 指定された `PBI-xxx.md` を読み込み、YAML Frontmatterの `type`（`feature` / `enhancement` / `bugfix`）、優先度、およびセクション3の「受け入れ基準（AC）」を解析する。
2. Frontmatterの `status` を `"designing"` に更新し、ファイルを `docs/backlog/todo/` から `docs/backlog/in_progress/` へ移動する。

### Phase 1 (`[B1-Req]`): 要件反映＋総合テスト仕様同時編集 (`ipa-requirements-analyst` / `ipa-qa-engineer` 基準)
1. `type: "feature"` または `"enhancement"` の場合：
   - PBIのユーザーストーリーと受け入れ基準（AC）をマスターの要件定義書（`docs/01_requirements/01_requirements_specification.md`）へ差分追記または更新し、新規または更新対象の要件ID（`REQ-FNC-*` / `REQ-NFR-*`）を確定する。
2. `type: "bugfix"` の場合：
   - 修正対象が本来満たすべき既存の要件ID（`REQ-*`）を特定する（必要時はACを差分追記）。
3. **V字モデル同時編集（総合テスト仕様）**:
   - 上記要件定義の差分と同一フェーズ内で、`docs/04_test/01_test_specification.md` の総合テスト仕様（`TEST-ST-*`）を同時に差分追記・更新する（設計・総合テスト仕様とも変更不要時のみ `chore: N/A {理由}` 空コミット）。
4. 確定した `REQ-*` IDと `TEST-ST-*` IDをPBIファイルのFrontmatter（`related_req_ids`, `related_test_ids`）および「5. 実行ログ・トレーサビリティ記録」に記録し、完了時に `[B1-Req]` コミットを作成する。

### Phase 2 (`[B2-Arch]`): 方式設計差分反映＋結合テスト仕様同時編集 (`ipa-system-architect` / `ipa-qa-engineer` 基準)
1. `type: "feature"` または `"enhancement"`（外部I/Fまたは方式変更あり）の場合：
   - 方式設計書（`docs/02_basic_design/`）に機能の振る舞い・外部I/F（`EXT-*`）・エラーコード一覧（末尾の未定義エラー受け皿含む）の差分を追記するとともに、`docs/04_test/01_test_specification.md` の結合テスト仕様（`TEST-IT-*`）を同時に差分追記・更新し、`[B2-Arch]` コミットを作成する。
2. `type: "bugfix"` または方式設計への変更不要時：
   - 結合テスト仕様（`TEST-IT-*`）への回帰テスト追記等がある場合は通常コミットで `01_test_specification.md` を更新し、方式設計・結合テスト仕様の**双方**に変更がない場合のみ `[B2-Arch]chore: N/A {変更がない理由の説明}` として `git commit --allow-empty` を実行する。

### Phase 3 (`[B3-Detail]`): 詳細設計差分反映＋単体テスト仕様同時編集 (`ipa-detail-designer` / `ipa-qa-engineer` 基準)
1. 詳細設計書（`docs/03_detail_design/`）にデータモデル・モジュール定義（`MOD-*`）・内部関数（`FN-*`）・単体テスト観点の差分を追記する（`bugfix` 時は原因特定と詳細設計書の乖離確認・エッジケース補正を実施）。
2. **V字モデル同時編集（単体テスト仕様）**:
   - 上記詳細設計の差分と同一フェーズ内で、`docs/04_test/01_test_specification.md` の単体テスト仕様（`TEST-UT-*`）および改版履歴を同時に差分追記・更新する（設計・単体テスト仕様とも変更不要時のみ `chore: N/A {理由}` 空コミット）。
3. 対象モジュールID（`MOD-*`）と `TEST-UT-*` IDをPBIファイルのFrontmatter（`related_mod_ids`, `related_test_ids`）および「5. 実行ログ・トレーサビリティ記録」に記録し、完了時に `[B3-Detail]` コミットを作成する。

### Phase 4 (`[B4-Impl]`): 実装・ビルド検証 (`ipa-detail-designer` 実装統制基準)
1. **PBI駆動ゲート確認**: 対象 `PBI-xxx.md` が存在し、かつ Phase 3 までの詳細設計書の差分更新が完了していることを確認する。
2. PBIファイルのFrontmatterの `status` を `"implementing"` に変更する。
3. 更新された詳細設計書および `@[docs/00_project_charter/02_coding_standards.md](../../../docs/00_project_charter/02_coding_standards.md)`（**全行直上平易コメント規則**）を100%遵守してソースコードを実装・修正する。
4. Dockerコンテナ内でビルド検証を実行し、コンパイルエラーが **0件** であることを確認した上で `[B4-Impl]` コミットを作成する：
   ```bash
   docker compose run --rm app npm run build
   ```

### Phase 5 (`[B5-Test]`): テスト実装・実行 (`ipa-qa-engineer` 基準)
1. PBIファイルのFrontmatterの `status` を `"testing"` に変更する。
2. `[B1-Req]`〜`[B3-Detail]` で `docs/04_test/01_test_specification.md` へ同時編集済みのテスト仕様（`TEST-ST-*`, `TEST-IT-*`, `TEST-UT-*`）に対応するテストコードの作成・更新およびDockerコンテナ内での検証を実行する（実装結果に伴う必要時のテスト仕様微調整を含む）。
3. テスト成績書（`docs/04_test/02_test_report.md`）の数値サマリー表（総テストケース数/合格件数/不合格件数/トレーサビリティ断絶件数）を最新の実測値に更新する。
4. 検証済み `TEST-*` IDがPBIファイルのFrontmatter（`related_test_ids`）および「5. 実行ログ・トレーサビリティ記録」に漏れなく記録されていることを確認し、PBI内の全 `[ ] AC-*` チェックボックスを `[x]` に更新した上で `[B5-Test]` コミットを作成する。

### Phase 6 (`[B6-RTM]`): RTM更新と Stage B 最終独立レビュー (`ipa-traceability-validator` / `ipa-qa-engineer` 連携)
1. 要件追跡マトリクス（`docs/05_traceability/01_traceability_matrix.md`）の該当行に `PBI_ID`（`PBI-xxx`）、`REQ-*`, `MOD-*`, `TEST-*` の対応を追記・更新する。
2. この時点の PBI はまだ `docs/backlog/in_progress/`（`status: "testing"`、全AC `[x]`）のまま維持し、`done/` への移動は次手順の最終独立レビュー `PASS` 後まで後置する。
3. Dockerコンテナ内で自動検証スクリプト `verify_rtm.py` を実行し、`PBI-xxx` ↔ `REQ-xxx` ↔ `MOD-xxx` ↔ `TEST-xxx` の双方向追跡性が完全に取れていること（断絶 **0件**、Exit Code `0`）を確認した上で、`[B6-RTM]` コミットを作成する：
   ```bash
   docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py
   ```
4. **Stage B 最終独立レビューゲート（`[B6-RTM]` 完了後・`done/` 移動および `detach` 直前）**:
   実装セッションからコンテキストを分離した独立セッション（手動時は `invoke_subagent`、24H365D時は新規ステートレスCLIワーカー `stage_b_review`）を Stage B 最終審査ロール（既定 `ROLE-QA`。Stage A→B の `ROLE-ARCH` とは別ロール設定）として必須起動し、`docs/templates/tpl_94_independent_review.md` の Stage B 最終レビュー7観点・4区分基準（確認根拠表必須・一言通過禁止）で審査する（審査手順・共通解析契約は Stage A→B と共通化し、観点数・ロールのみを分離）：
   - **`MUST` ≥1件時**: 完了を拒否（`REJECT`）し、`tpl_93_handoff_b6_review_report.md` 準拠の完了報告書（`docs/reports/handoff/PBI-xxx/07_b6_review_report.md`：差し戻し先工程・是正必須事項・対象ファイル・再審査残回数）を出力した上で、修正担当エージェントへ引き継ぐ。`git commit --amend` を使わず追加の是正コミット（`[B4-Impl]`/`[B5-Test]` 等）→ build/`unittest` → 回復 `[B6-RTM]`（トレーラーなし）→ `verify_rtm.py`（既定モード）→ `ROLE-QA` 再審査（`<S_new>`）→ `Stage-B-Review-SHA: <S_new>` 付き最終 `[B6-RTM]`（差分0件時は `--allow-empty`）の手順で是正する（再審査上限 `max_stage_b_review_retry` = 2回。超過時は未解決 `MUST` を完了報告へ明示し人間へ引き渡す／24H365D時は `STAGE_B_REVIEW_REJECTED_SKIPPED` 隔離）。
   - **`HUMAN-CHECK` 存在時**: 手動開発では完了報告へ4点セット（①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響）を明示して人間の判断を仰ぎ（`done/` 移動は保留または指示に従う）、24H365Dでは `STAGE_B_REVIEW_ESCALATED` として `human_check_items` 登録・日報セクション2へ自動計上する。
   - **`SHOULD` 存在時**: 「今回修正」または「新規PBI（`docs/backlog/todo/`）/ Issue へのバックログ切り出し」を必ず明記し放置を禁止する。
   - **`PASS` 時**: 審査対象コミットの 40 桁 SHA（`<S_review>`）を記録し、初めて PBI の `status` を `"done"` に変更して `docs/backlog/done/` へ移動し、本文に `Stage-B-Review-SHA: <S_review>` トレーラーを含む最終確定コミット（`[B6-RTM]docs: ...`、差分0件時は `--allow-empty`）を作成する。続いて `verify_rtm.py --require-terminal --pbi-id PBI-xxx`（または `autonomous_dev_loop.py verify-terminal --require-clean --pbi-id PBI-xxx`）の Exit Code `0` を確認した後にのみ `git checkout --detach` で Worktree をデタッチし、完了レポートをユーザーへ出力する。

---

## 5. 完了判定チェックリスト（Definition of Done）

- [ ] 対象PBIファイルが `docs/templates/tpl_98_pbi_template.md` のYAML Frontmatter、`## 0. 解説`（4項目・平易記述）、および全5セクション構文に準拠しているか。
- [ ] PBIの `related_req_ids`, `related_mod_ids`, `related_test_ids` に実在するIDが漏れなく記録されているか。
- [ ] マスター設計書（要件定義・方式設計・詳細設計・テスト仕様・RTM）の差分更新が完了しているか。
- [ ] 変更したソースコードが「全行直上平易コメント規則」を100%遵守し、Docker内ビルド（`npm run build`）が成功しているか。
- [ ] `[B6-RTM]` 後の Stage A→B（6観点）および Stage B 最終独立セッションレビュー（7観点・既定 `ROLE-QA`）が `docs/templates/tpl_94_independent_review.md` の4区分基準および確認根拠表に従って完了し、`MUST` 0件・`SHOULD` 放置 0件、`HUMAN-CHECK` の完了報告明示／日報計上、`PASS` 後の `docs/backlog/done/` 移動が完了しているか。
- [ ] `verify_rtm.py` が `PBI_ID` を含むトレーサビリティ検査で `PASS (Exit Code 0)` となっているか。

> **設計図書の記述規約**: 設計図書の記述は `docs/00_project_charter/03_documentation_standard.md`（`DOC-GOV-003`）と `docs/00_project_charter/04_id_numbering_rules.md`（`DOC-GOV-004`）に従い、図書別の章構造は `docs/templates/tpl_*.md` を正本とする。規約適合は `verify_doc_syntax.py`（`verify_rtm.py` から呼び出し）で機械検査する。
