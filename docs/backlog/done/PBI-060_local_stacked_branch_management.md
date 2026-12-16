---
pbi_id: "PBI-060"
title: "24H365Dデーモンにおけるローカル完結Stacked Branch連鎖管理とスタック台帳構築"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [58]
related_req_ids: ["REQ-FNC-013", "REQ-NFR-005"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-ST-045", "TEST-IT-032", "TEST-UT-038", "TEST-UT-039"]
---

# [PBI-060] 24H365Dデーモンにおけるローカル完結Stacked Branch連鎖管理とスタック台帳構築

> 関連 GitHub Issue: [#58 - feat: 24H365Dデーモンにおけるローカル完結Stacked Branch連鎖管理とスタック台帳構築](https://github.com/N-Y-Public/marp-slide-mcp/issues/58)（Depends on #57 / PBI-052 完了済み）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 現在の夜間自動開発の仕組みでは、複数の課題を連続して処理する際に、それぞれの作業用枝分かれを順番につなぎ合わせて管理する機能が組み込まれていません。
- 本プロジェクトでは、変更のたびに設計書や追跡表、テスト成績書へ連番や追記を行う運用をとっているため、各課題を大元の本流から別々に切り出して進めると、複数の成果物を取り込む際に必ず内容が衝突してしまいます。
- さらに、自動開発の試行錯誤が残った作業履歴をそのまま外部の公開サーバーへ送信して公開提案を作成すると、後から整理・削除を行っても公開履歴上に途中の試行錯誤が残ってしまうおそれがあります。

### 作業内容
- 自動開発中の作成・検証・複数課題の積み上げをすべて手元の端末内だけで完結させ、外部の公開サーバーへは一切送信しない運用基盤を構築します。
- 設定ファイルに手元積み上げ運用のモードと単一列の制約を追加し、並行作業による連番や追跡表の衝突を仕組みの上で防ぎます。
- 状態管理ファイルに積み上げ順序や前後のつながり、検査結果、人が確認すべき事項、提案下書きの位置を記録する台帳を設けます。
- 新しい課題に着手する際は、積み上げが空なら最新の本流から、既に積み上げがある場合は直前に正常完了した作業の先端から新しい枝分かれを自動作成します。途中の課題が検査不合格や判断待ちで保留となった場合は、その作業を積み上げの先端へ昇格させずに隔離して元の正常な先端へ戻し、次の課題が壊れた成果物の上に積まれないようにします。

### 未対応時の影響・実害
- 複数の課題を連続で自動処理した場合、後続の取り込み時に設計書・追跡表・採番の衝突が毎回発生し、メンテナーが手動で一つずつ修正し直す負荷が残ります。
- 途中経過の試行錯誤を誤って公開サーバーへ送信するリスクを構造的に排除できず、公開リポジトリの履歴品質と安全性が損なわれます。

### 実施による効果
- 複数の課題をコンフリクトなしで手元に連続蓄積でき、メンテナーは翌朝に審査済みの連鎖成果物と提案下書きを確認した上で安全な手順で公開できます。
- 自律実行中の外部サーバーへの自動送信と公開提案の自動作成を完全に遮断することで、公開履歴への試行錯誤の露出を未然に防ぎます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** パブリックOSSリポジトリ上で24H365D自律開発デーモンを運用するリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 24H365D自律開発デーモンが複数Issueを連続処理する際、GitHub（`origin`）へ一切PushせずローカルGitのみで直前の正常完了スタック先端ブランチから順番に規約準拠ブランチを分岐・積み上げ、スタック台帳（`local_stack[]`）へ永続化し、失敗・保留Issueを先端へ昇格させず安全に隔離／ロールバックできるようにしたい
- **なぜなら (So that):** Living Documentation（PBI連番、`REQ-*`/`MOD-*`/`TEST-*`、`docs/05_traceability/01_traceability_matrix.md`、テスト仕様書・成績書）の衝突を構造的に防ぎつつ、試行錯誤コミットの公開リポジトリ流出リスクを完全に排除するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **ローカルスタック運用設定の追加と制約強制**（`scripts/autonomous_config.json`, `scripts/autonomous_daemon.py` の `load_autonomous_config()`）:
   - `daemon.branch_strategy`（既定値: `"local_stacked"`、退避互換値: `"current_branch"`。未定義値は `[ERR-VAL-006]` 拒否）および `daemon.sync_origin_main`（既定値: `true`）を追加する。
   - `branch_strategy == "local_stacked"` 有効時は、連番・RTM衝突を防ぐため `max_concurrent_issues == 1` を必須制約として起動時およびサイクル実行時に検証し、`max_concurrent_issues > 1` が指定された場合は `[ERR-VAL-006]` で拒否する。
   - デーモン自律実行中はリモート（`origin`）への `git push` コマンドおよび GitHub API による PR 作成・外部書込操作を一切実行しない（読み取り専用 Issue 取得とローカル PR ドラフト生成までを自律上限とする）。
2. **ローカルスタック台帳（`local_stack[]`）の永続化と正規化**（`scripts/autonomous_daemon.py`, `daemon_state.json`）:
   - `normalize_daemon_state()` および `daemon_state.json` に `local_stack[]`（およびスタック先端追跡情報・隔離履歴）を追加する。
   - `local_stack[]` の各エントリには Issue #58 指定の全12フィールドを保持する：
     - `stack_index`（0始まり整数連番）
     - `issue_number`（整数）
     - `pbi_id`（`PBI-NNN` 文字列）
     - `head_branch`（ローカル作業ブランチ名）
     - `base_branch`（分岐元ブランチ名、`main` または親 `head_branch`）
     - `base_sha`（分岐元コミットSHA）
     - `head_sha`（完了時先端コミットSHA）
     - `status`（`"ready_to_publish"` | `"waiting_parent"` | `"needs_review"` | `"conflict"` の4値列挙）
     - `stage_b_review_summary`（Stage B 最終独立レビューの判定・4区分件数・要点）
     - `human_checks`（当該Issueに紐づく `HUMAN-CHECK` 項目一覧）
     - `pr_draft_path`（生成済みPRドラフトの相対パス）
     - `created_at_jst`（JST ISO8601 作成日時）
3. **直前正常ブランチからの自動分岐・7区分コミット維持・失敗時隔離／ロールバック**（`scripts/autonomous_daemon.py`）:
   - **分岐元解決**: `branch_strategy == "local_stacked"` かつリポジトリが Git 管理下（`.git` 存在時）において、新規Issue着手時に `local_stack[]` が空なら最新 `main`（`sync_origin_main: true` の既定時は `git fetch origin main` ＋ fast-forward 同期を試行し、オフラインや `origin` 不在時は警告ログを出力してローカル `main` へ安全フォールバック）から、`local_stack[]` に正常完了エントリが存在すれば**直前の正常完了スタック先端ブランチ（`stack_head_branch`）**をベースとして確定する。
   - **ローカルブランチ作成**: 規約準拠ブランチ名（`{type}/antigravity-2.0/issue-{num}/{slug}`、`select_next_priority_issue` 導出の `compliant_branch_name` を利用、既存同名ブランチ衝突時は安全に一意化または再利用判定）をローカル作成・チェックアウトする。
   - **7区分コミット整合と完了時コミット確定（`SHOULD-1` 対応）**: ローカルブランチ上で `[A-Plan]`〜`[B6-RTM]` の7区分コミット規約を維持し、`finalize_pbi_to_done()` による `done/` 移動・`status: "done"` 更新後も `[B6-RTM]docs: ...` でローカルコミットして作業ツリーをクリーン化した上で `head_sha` を確定する。
   - **成功時昇格と `status` 判定（`HC-60-03` 案A確定）**: DoD 合格および Stage B 最終独立レビュー `PASS`（かつ事前アカウント検証ゲート通過・`done/` 移動コミット確定）後に、`head_sha` を確定して `local_stack[]` へ新規エントリを追記し、`stack_head_branch` を更新する。先頭（`base_branch == "main"`）かつ `human_checks` 0件は `"ready_to_publish"`、2件目以降は `"waiting_parent"`、`human_checks` あり完了時は `"needs_review"`、競合検知時は `"conflict"` を設定する。
   - **失敗・保留時隔離／ロールバック（`HC-60-01` 案A・`SHOULD-3` 対応）**: Stage A 失敗・ゲート `REJECT`/`ESCALATE`・`PBI_APPROVAL_PENDING`・Stage B 分割工程失敗・DoD 失敗・Stage B 最終独立レビュー `REJECT`/`ESCALATE`・Step 8 `IDENTITY_GATE_ABORTED`・Step 9 `finalize_pbi_to_done` 例外等により正常完了しなかった場合、失敗ブランチは調査用にローカル残置（未コミット変更があれば一時退避または破棄して作業ツリーをクリーン化）し、`local_stack[]` 先端へは昇格させず直前の正常スタック先端（空時は `main`）へチェックアウト復帰して隔離し、次サイクルの別Issueが壊れた成果物の上に積まれないことを保証する。
   - **異常系・境界条件（`HC-60-04` 案A・`SHOULD-3` 対応）**: `.git` 非存在の一時テストディレクトリでは実 Git ブランチ操作を安全スキップし既存テスト互換を維持する。`branch_strategy` 未定義値は `[ERR-VAL-006]` 拒否、Git コマンド異常終了・未コミット汚染・コンフリクト検知時は `[ERR-ENV-005]` または該当ステータス（`conflict`）として安全停止・隔離する。

### 2.2 やらないこと (Out of Scope)
- 人間承認後の `git push` および GitHub 上への Stacked PR 一括作成・マージ自動実行（人間の承認・手動/別コマンド公開フェーズの対象であり、24H365D自律実行範囲外）。
- 監視GUI（`autonomous_gui_server.py` / `gui/`）上のスタック専用可視化パネル追加および日報/週報テンプレート拡張（別 Issue として切り出し予定）。
- 新規 PyPI / NPM 外部パッケージの追加（Python 標準ライブラリおよび既存の `git` CLI のみで実装する）。
- `PBI-057`（`docs/backlog/todo/` 既存）や完了済み PBI の変更。

### 2.3 曖昧さ4分類チェック結果
- **【未定義】** 1. 失敗・保留（`ESCALATED`）発生時のローカルブランチ処置（調査用に残置して隔離するか、`git branch -D` で完全削除するか）。→ `HC-60-01` として人間確認事項へ整理。
- **【未定義】** 2. `local_stack[]` 空状態における `main` と `origin/main` の自動同期（`git fetch`）の要否・失敗時フォールバック。→ `HC-60-02` として人間確認事項へ整理。
- **【多義】** 3. `local_stack[].status` 4種（`ready_to_publish` / `waiting_parent` / `needs_review` / `conflict`）の付与条件と、`HUMAN-CHECK` 発生時（保留時）に台帳へ入れるか否か。→ `HC-60-03` として人間確認事項へ整理。
- **【暗黙】** 4. 既存の非Gitテストディレクトリ（`.git` 不在の `tmp_path`）や `branch_strategy` 未指定設定との後方互換性。→ `HC-60-04` として人間確認事項へ整理。
- **【矛盾】** 5. `select_next_priority_issue` はすでに `compliant_branch_name` を導出しているが、`execute_master_daemon_cycle` が実際にはブランチ作成せずカレントブランチ上で作業していた不整合。→ 本 PBI により実際のローカルブランチ分岐・切替・台帳記録を実装して解消する。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD 決定記録）
> Stage A 独立レビュー後、メンテナー（`ROLE-MAINTAINER`）が以下のとおり決定し Stage B 着手を承認した。未決の `HUMAN-CHECK` は 0 件。

- **`HC-60-01`（案A 採用確定）**: 失敗・保留（`ESCALATED`）発生時は、失敗ブランチ自体は調査用にローカルへ残置（未コミット変更を退避または破棄してクリーン化）し、`local_stack[]` 先端へは昇格させず、作業ツリーを直前の正常スタック先端（空時は `main`）へチェックアウト復帰して隔離する。
- **`HC-60-02`（案B 採用確定）**: スタック空時は既定（`daemon.sync_origin_main: true`）で `git fetch origin main` ＋ fast-forward 同期のみ試行し、オフラインや `origin` 不在時は警告ログを出力してローカル `main` へ安全フォールバックする（`git push` は一切行わない）。
- **`HC-60-03`（案A 採用確定）**: `local_stack[].status` は、先頭（`base_branch == "main"`）かつレビュー `PASS`（`human_checks` 0件）を `"ready_to_publish"`、2件目以降（親ブランチが未マージでスタック上に存在）を `"waiting_parent"`、`human_checks` あり完了時を `"needs_review"`、親子間競合検知時を `"conflict"` とする（未完了/`ESCALATE` ブランチは `local_stack[]` に昇格させない）。
- **`HC-60-04`（案A 採用確定）**: `daemon.branch_strategy` 既定値は `"local_stacked"`（退避用 `"current_branch"` 許可）とし、`.git` 存在時は実 Git 分岐・切替・ロールバックを実行、`.git` 不在の一時ディレクトリでは実 Git コマンドを安全スキップして既存テスト互換を維持する。
- **`SHOULD-1`・`SHOULD-3`（今回対応確定）**: `finalize_pbi_to_done()` 後のローカルコミット＆クリーン作業ツリー保証、ならびに未定義 `branch_strategy` 値の `[ERR-VAL-006]` 拒否と Step 8-9 異常系（`IDENTITY_GATE_ABORTED` / `finalize_pbi_to_done` 例外）の隔離ロールバック境界を本 PBI で設計・実装する。
- **`SHOULD-2`（別 Issue #69 へ切り出し確定）**: GUI 側（起動パラメータ検証・設定保存 API・画面）での並行数制約連動は [Issue #69](https://github.com/N-Y-Public/marp-slide-mcp/issues/69) として切り出し済み（別 Issue では「GUI から並行数を変更可能にしつつ、GUI からの変更は唯一の変更口に入力するファイルを変更する方式」で実装する）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` および `load_autonomous_config()`・`get_default_agent_providers()` が読み込まれる状態, When `branch_strategy` 設定を参照および検証したとき, Then 既定値 `"local_stacked"` が定義されており、`branch_strategy == "local_stacked"` かつ `max_concurrent_issues > 1` の構成に対して `[ERR-VAL-006]` の検証エラーが返却されること。
- [x] **AC-2:** Given Git 管理リポジトリ（`.git` 存在）かつ `local_stack[]` が空の状態, When 1件目の Issue を正常完了（DoD 合格・Stage B 最終独立レビュー `PASS`）させたとき, Then `main` をベースとして `{type}/antigravity-2.0/issue-{num}/{slug}` 形式のローカルブランチが作成されて7区分コミットが積まれ、完了後に `daemon_state.json` の `local_stack[]` へ `stack_index: 0` と指定12フィールドすべてが永続化され、`git push` および GitHub PR 作成は 0 回であること。
- [x] **AC-3:** Given `local_stack[]` に1件目の正常完了ブランチ（`stack_head_branch`）が存在する状態, When 2件目の連続する Issue に着手して正常完了させたとき, Then `main` ではなく1件目の `head_branch`（`stack_head_branch`）を `base_branch` / `base_sha` として2件目のローカルブランチが分岐作成され、`local_stack[]` に `stack_index: 1`（`status: "waiting_parent"`）として連鎖追記されること。
- [x] **AC-4:** Given `local_stack[]` に1件目の正常完了ブランチが存在する状態で2件目の Issue が Stage A 失敗・DoD 失敗・Stage B 最終独立レビュー `REJECT`/`ESCALATE` のいずれかで中断した状態, When 失敗・保留隔離処理が実行されたとき, Then 2件目のブランチは `local_stack[]` の先端へ昇格されず隔離・ロールバックされ、作業ツリーは1件目の `head_branch`（`stack_head_branch`）へ安全に復帰し、続く3件目の Issue が1件目の正常先端から分岐作成されること。
- [x] **AC-5:** Given デーモンサイクル実行中の全工程（Stage A, Stage B, DoD, 最終レビュー, PRドラフト生成）, When 実行された Git 操作・外部API呼び出しを監査したとき, Then リモート `origin` への `git push` および GitHubへの Pull Request 作成が一切呼び出されないこと。
- [x] **AC-6:** Given PBI-060 の設計図書差分・全行直上平易コメント規則準拠実装・単体/結合/総合テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-NFR-005`）
  - 基本設計: `docs/02_basic_design/01_system_architecture.md`, `02_functional_specification.md`（`FNC-013`）, `03_external_interface_specification.md`（`EXT-CLI-003` / `EXT-CLI-005` / `ERR-VAL-006` / `ERR-ENV-005`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`（`MOD-AUT-001` / `PRG-AUT-003`）, `05_file_format_specification.md`（`DAT-FIL-005` / `DAT-FIL-007`）, `06_data_structure_specification.md`（`DAT-TYP-011` 等 + スタックエントリ型新設）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** `scripts/autonomous_config.json` への `daemon.branch_strategy` 等設定キー追加、および `daemon_state.json` への `local_stack[]`・`stack_head_branch` 等フィールド追加（既存状態ファイルとは `normalize_daemon_state` で後方互換維持）。MCP ツール・Marp テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013` (`REQ-FNC-013-AC23`, `REQ-FNC-013-AC24`), `REQ-NFR-005`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` (`FN-AUT-007`, `FN-AUT-022`, `FN-AUT-024`, `FN-AUT-039`, `FN-AUT-167`〜`FN-AUT-171`, `INT-AUT-167`〜`INT-AUT-171`, `DAT-TYP-011-F10`〜`F12`, `DAT-TYP-025`, `DAT-FIL-005-F04`, `DAT-FIL-007-F07`〜`F09`)
- **追加・更新したテストID:** `TEST-ST-045`（`[B1-Req]` 同時追記）, `TEST-IT-032`（`[B2-Arch]` 同時追記）, `TEST-UT-038`, `TEST-UT-039`（`[B3-Detail]` 同時追記）
- **Stage B 最終独立レビュー結果（`ROLE-QA` / `tpl_94_independent_review.md` §2.2）:**
  - 初回審査（`a46bee3` 時点）: `PASS`（7観点全 `PASS`、`MUST`: 0件、`HUMAN-CHECK`: 0件、`SHOULD`: 0件、`NITS`: 3件）
  - 再審査（`REV-PBI060-STAGEB-02` / `cf007ce` 時点）: `PASS`（7観点全 `PASS`、`MUST`: 0件、`HUMAN-CHECK`: 0件、`SHOULD`: 2件、`NITS`: 3件。`SHOULD-1`: 本 `[B6-RTM]` コミットでテスト成績書・PBI記録を更新確定、`SHOULD-2`: 再発防止用の恒久対策を新規バグ [Issue #70](https://github.com/N-Y-Public/marp-slide-mcp/issues/70) へ切り出し済み）
- **Stage A `SHOULD` 事項の最終処置:** `SHOULD-1`・`SHOULD-3` は本 PBI で実装・検証完了、`SHOULD-2`（GUI 側並行数制御連動）は [Issue #69](https://github.com/N-Y-Public/marp-slide-mcp/issues/69) へ切り出し済み
