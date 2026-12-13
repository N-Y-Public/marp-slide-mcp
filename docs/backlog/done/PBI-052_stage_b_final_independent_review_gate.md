---
pbi_id: "PBI-052"
title: "Stage B最終段階における独立セッション品質レビューゲートの導入（手動開発・24H365Dデーモン両対応）"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [57]
related_req_ids: ["REQ-FNC-009", "REQ-FNC-011", "REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-008"]
related_mod_ids: ["MOD-SKL-001", "MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-029", "TEST-IT-025", "TEST-ST-037"]
---

# [PBI-052] Stage B最終段階における独立セッション品質レビューゲートの導入（手動開発・24H365Dデーモン両対応）

> 関連 GitHub Issue: [#57 - feat: Stage B最終段階における独立セッション品質レビューゲートの導入（手動開発・24H365Dデーモン両対応）](https://github.com/N-Y-Public/marp-slide-mcp/issues/57)（Depends on #56 / PBI-051 完了済み）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する。

### 背景
開発の前段（計画・起票）には、作成者とは別の担当者による独立した審査がすでにある。しかし、設計・実装・テスト・記録を終えた最終段階には、作業した本人と別視点の最終点検がない。手作業の開発では同じ担当者が最後まで走り切ってそのまま完了させ、夜間の自動開発でも完了前の確認は機械的な合否チェックだけである。このため、形だけで中身の薄い試験、設計書と実物のずれ、不要な変更の混入が機械検査をすり抜け、そのまま公開されるおそれがある。

### 作業内容
完了確定の直前に、作業とは切り離された別担当（品質保証役・設計責任役）による最終審査を必ず挟む。審査は既存の4段階の指摘区分と7項目の点検表で行い、重大欠陥があれば完了を認めず修正と再確認へ差し戻す。人が判断すべき事項は、手作業時は完了報告で明示し、自動開発時は日報の確認依頼欄へ自動掲載する。自動開発の仕組みには、この最終審査を機械検査と完了確定の間に組み込み、審査結果の要約を記録して日報や監視画面で参照できるようにする。

### 未対応時の影響・実害
機械検査に通る一方で中身に不備のある成果が、第三者の目を通らずに完了扱いとなり、公開後の不具合や手戻り、品質への信頼低下につながる。「作る人と確かめる人を分ける」という運用方針が、最も重要な出口で守られない状態が続く。

### 実施による効果
完了前に別視点の点検が必ず入ることで、見落としの流出を構造的に減らせる。人の判断が必要な論点が完了報告や日報にまとまるため、メンテナーは短時間で最終判断できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** リポジトリメンテナー（`ROLE-MAINTAINER`）、および手動開発・24H365D自律開発を実行する `ROLE-DEV` / `ROLE-QA` / `ROLE-ARCH`
- **〜したい (I want to):** Stage B の完了確定前に、実装セッションと分離した独立セッションによる最終品質レビュー（7観点・4区分）を必須ゲートとして実行したい。
- **なぜなら (So that):** 「生成と検証の分離（Q-01 / Q-11）」を最終出口でも担保し、機械検査（build / unittest / `verify_rtm.py`）では検出できないテスト形骸化・設計⇔実装の意味的乖離・不要差分混入を防ぐため。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. プロセス規定追加**（`.agents/rules/ipa-process-gate.md` ※24,000バイト上限厳守、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/ipa-qa-engineer/SKILL.md`、同期対象 `AGENTS.md` / `GEMINI.md`（完全一致）/ `IPA_FRAMEWORK_SETUP.md`）:
  - `[B6-RTM]` コミット後・PBI の `done/` 移動および `git checkout --detach` の前に、別コンテキストの独立セッション（手動時 `invoke_subagent`、デーモン時 新規ステートレスCLIワーカー）を Stage B 最終審査ロール（既定 `ROLE-QA`。Stage A→B ゲートの `ROLE-ARCH` とは別ロール設定）として必須起動する。`PASS` 後に初めて PBI を `done/` へ移動（`status: "done"`）し、完了コミット（`[B6-RTM]docs: ...`）後に `detach` する。
  - `docs/templates/tpl_94_independent_review.md` の Stage B 最終レビュー7観点（①PBI・要件・AC完全充足とテスト裏取り ②設計書⇔コード⇔テスト3点一致 ③コーディング規約・全行直上コメント ④`git diff` 全体のセキュリティ・PII・不要差分 ⑤回帰影響・エッジケース・Docker/Windows差 ⑥7区分コミット・DoD・RTM証跡 ⑦公開前 `HUMAN-CHECK`）と4区分（`MUST` / `HUMAN-CHECK` / `SHOULD` / `NITS`）で審査し、全観点を「確認根拠＋判定」で記入する。
  - **実施位置の確定と既存記述の置換（M-1是正）**: 現行の「`[B6-RTM]` コミット作成前に7観点を確認」（`ipa-pbi-orchestrator/SKILL.md` Phase 6 手順4・L160 チェックリスト、`ipa-qa-engineer/SKILL.md` L101〜117、`tpl_94` §2.2 の「Phase 5/6 完了時」）を、HC-2 の確定事項（`[B6-RTM]` 後に審査し `PASS` 後に `done/` 移動）へ**置換**する（新旧記述の併存を禁止）。
  - **手動時の差し戻し手順（M-2是正）**: `MUST` 時は `git commit --amend` を使わず、是正に対応する追加コミット（`[B4-Impl]` / `[B5-Test]` / `[B6-RTM]` 書式）を積み、`verify_rtm.py` と DoD を再実行して独立セッションで再審査する。再審査は最大2回とし、超過時は未解決 `MUST` を完了報告へ明示して人間へ引き渡す。
  - 判定制御: `MUST` ≥1 件で完了拒否（`REJECT`）し修正・再検証ループへ差し戻す（24H365D はリトライ上限超過でエスカレーション）。`HUMAN-CHECK` は手動時は完了報告へ明示、24H365D は日報セクション2へ自動計上。`SHOULD` は「今回修正」または「バックログ切り出し」を明記。
- **2. 24H365Dデーモン拡張**（`scripts/autonomous_daemon.py`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_config.json`, `scripts/autonomous_gui_server.py`, 必要に応じ `scripts/generate_reports.py`）:
  - 4プロバイダの `worker_commands` へ `stage_b_review` を追加（`review_gate` / `review_ai` と同様に `{issue_title}` を埋め込まない Q-09 準拠テンプレート。`review_ai` と同一の時済構造を共通ヘルパーで生成して共化）。`multi_agent_gate` に `enable_ai_stage_b_review`（既定 `true`）、`max_stage_b_review_retry`（既定 `2`）、`stage_b_reviewer_role`（既定 `ROLE-QA`。Stage A→B の `reviewer_role`（`ROLE-ARCH`）とは別ロール設定）を追加。
  - **共通化方針（HC-4）**: 解析関数 `parse_independent_review_output`、HUMAN-CHECK 登録処理、審査結果→ゲート判定変換、`tpl_94`、SKILL の審査手順は Stage A と Stage B で共通化し、審査ロール・観点数・工程名のみをパラメータで分離する。
  - **`done/` 移動の延期（HC-2）**: Stage B ワーカーは PBI を `in_progress/`（`status: "testing"`、全AC `[x]`）のまま完了とし、`verify_stage_b_completion` は `done/` と `in_progress/` の双方を受理する（既存の done 直行テストと後方互換）。独立レビュー `PASS`（または無効化時）に、デーモンが PBI を `done/` へ移動し `status: "done"` へ更新する（新設関数）。
  - **組込位置**: 既存 Step 7（DoD検証）合格後・Step 8（アイデンティティゲート）前（外部書込直前の関門より前に PASS を要求する）。`verify_stage_b_completion`（`ERR-VAL-005` 空完了検査）の後に配置し、再実装後は再検査する。
  - **パーサー拡張方式（M-2是正）**: `parse_independent_review_output(raw_text, review_phase="stage_a_to_b")` へ任意引数を追加する。既定（`stage_a_to_b`）は従来どおり観点 1..6 固定で後方互換、`stage_b_final` では観点 1..7 を必須とする。不正出力は `ERR-VAL-008` で `REJECT`（フェイルクローズ）。`tpl_94` §4 の JSON 契約に `stage_b_final`（7観点）例を追加する。
  - **Stage B 差し戻しループ（M-2是正・新設）**: `REJECT` かつ `attempt < max_stage_b_review_retry`（既定 2）の場合、前回の `must_items` / 違反要約を `issue_info["review_feedback"]` へ格納して `stage_b` ワーカーを再実行し、`verify_stage_b_completion` と DoD を再実行してから再審査する。上限超過時は状態名 `STAGE_B_REVIEW_REJECTED_SKIPPED` で `escalated_issues` へ隔離する。`MUST` 0件・`HUMAN-CHECK` 1件以上は `STAGE_B_REVIEW_ESCALATED`（`escalated_issues` ＋ `human_check_items` 計上）、`cli_missing=True` / `returncode=127` は既存 `CLI_AGENT_MISSING_SKIPPED` へ即時隔離する。いずれも `ISSUE_COMPLETED` にしない。
  - **GUI 対応（M-3是正）**: `autonomous_gui_server.py` の工程表示（`current_stage` / `worker_history` の stage 分岐）で `stage_b_review` を識別表示し、`STAGE_B_REVIEW_*` 状態を要判断・隔離として表示する。
  - 審査結果サマリー（判定・4区分件数・要点）を `daemon_state.json` と `worker_history`（`stage="stage_b_review"`, `agent_role`, `session_destroyed=True`）へ記録し、日報・GUI から参照可能にする。`HUMAN-CHECK` は既存 `human_check_items` へ計上。
  - 既存テスト互換: `worker_runner` のみ注入・`allow_builtin_fallback=True`・`enable_ai_stage_b_review=false` では既存挙動を維持（シミュレーション時は具体根拠付き `PASS` を返す）。
- **3. 設計図書・テスト・RTM 差分更新**（Stage B-1〜B-6 の各工程で、要件・方式・詳細設計・テスト仕様・RTM、`tests/` を追従）。

### 2.2 やらないこと (Out of Scope)
- PBI-051 で導入済みの Stage A→B 審査（`review_gate` / `review_ai`）の変更・緩和、および `worker_commands.review_gate` / `review_ai` キーの削除・破壊的変更。
- `dod_commands`（`npm run build`, `unittest`, `verify_rtm.py`）の変更、人間無承認での `main` 自動マージ。
- `HUMAN-CHECK` 承認後の自動再投入ループ（後続拡張）。
- 過去の完了済み PBI・日報/週報の遡及改変、新規外部パッケージの導入。

### 2.3 曖昧さ4分類チェック結果
- **【未定義】** 最終審査の差し戻し回数上限: 既存 `max_stage_a_retry` と別に `max_stage_b_review_retry`（既定 2）を新設する案。→ HUMAN-CHECK-1。
- **【多義】** 「完了後」の起点: 手動時は `[B6-RTM]` コミット後・`done/` 移動前、デーモン時は DoD 合格後・`done/` 移動前と定義する（HC-2 確定、S-1 反映）。手動時の再審査上限も `max_stage_b_review_retry`（=2）と同一方針である（S-2 反映）。`review_ai` 工程の GUI 表示不備が見つかった場合は本 PBI 対象外として新規 Issue へ切り出す（S-4 反映）。
- **【暗黙】** `ipa-process-gate.md` 24,000 バイト上限、`AGENTS.md` と `GEMINI.md` の完全一致、`tests/test_verify_doc_syntax.py` 等の件数アサーションへの影響確認が必要。
- **【矛盾】** PBI-051 は「24H365D の Stage B 前 AI 自動レビューは Out of Scope」としていたが、本 PBI で Stage B **後**の最終審査として別途スコープ化する（矛盾なし・Depends on #56）。

### 2.4 人間確認事項の決定記録 (HUMAN-CHECK 確定)
> 人間（`ROLE-MAINTAINER`）が Stage A レビュー後に以下のとおり決定した。未決の `HUMAN-CHECK` は 0 件。
- **HC-1 差し戻し上限【確定】**: 新設 `max_stage_b_review_retry` = **2**。手動開発の再審査上限も同じ値（最大2回）・同じ名称の方針として扱う。
- **HC-2 審査位置【確定】**: 独立レビューは `[B6-RTM]` コミット**後**に実施する。ただし **PBI の `done/` 移動（`status: "done"` 化）は独立レビュー `PASS` 後に初めて行う**。`[B6-RTM]` 時点の PBI は `docs/backlog/in_progress/`（`status: "testing"`、全 AC `[x]`）に置く。`MUST` 発生時は `done/` 移動前なので PBI 再移動は不要で、追加コミットで是正し再審査する。
- **HC-3 容量配分【確定】**: 詳細は各 SKILL（`ipa-pbi-orchestrator` / `ipa-qa-engineer`）に置き、`ipa-process-gate.md` には要点のみ追記する（24,000 バイト上限厳守）。
- **HC-4 審査ロール【確定】**: Stage A→B ゲートの審査ロール（`reviewer_role`、既定 `ROLE-ARCH`）と、Stage B 最終審査のロール（新設 `stage_b_reviewer_role`、既定 `ROLE-QA`）は**別のロール設定**として分離する（将来それぞれ別の役割へ拡張しうるため）。一方、解析関数・コマンドテンプレートの構造・HUMAN-CHECK 登録処理・テンプレート `tpl_94`・SKILL の審査手順は**共通化**する。

## 3. 受け入れ基準 (Acceptance Criteria)
- [x] **AC-1:** Given `ipa-process-gate.md`・`ipa-pbi-orchestrator`・`ipa-qa-engineer` の各 SKILL/ルール・`IPA_FRAMEWORK_SETUP.md`・`AGENTS.md`・`GEMINI.md`, When Stage B 最終独立レビュー規定を確認したとき, Then 現行の「`[B6-RTM]` コミット作成前に確認」記述（`ipa-pbi-orchestrator` Phase 6 手順4・チェックリスト、`ipa-qa-engineer` Stage B 7観点節、`tpl_94` §2.2）が HC-2 の確定位置（`[B6-RTM]` 後に審査し、`PASS` 後にこそ PBI を `done/` へ移動）へ新旧併存なく統一され、「独立セッション必須起動」「7観点・4区分での審査」「`MUST` 1件以上で完了拒否・差し戻し」「`HUMAN-CHECK` の完了報告明示／日報計上」「`SHOULD` の今回修正または切り出し明記」がすべて記載され、`ipa-process-gate.md` が 24,000 バイト以下で `AGENTS.md` と `GEMINI.md` が完全一致であること。
- [x] **AC-2:** Given `autonomous_config.json`・`get_default_agent_providers()`・`load_autonomous_config()` フォールバック, When 設定を比較したとき, Then 4プロバイダ全てで `stage_b_review`（`{issue_title}` 非含有）と `multi_agent_gate.enable_ai_stage_b_review`（既定 `true`）・`max_stage_b_review_retry`（既定 `2`）・`stage_b_reviewer_role`（既定 `ROLE-QA`、Stage A→B の `reviewer_role` = `ROLE-ARCH` とは別キー）が同期定義され、既存 `review_gate` / `review_ai` が不変であること。
- [x] **AC-3:** Given DoD が全件合格した Stage B 完了直後のデーモンサイクル, When `stage_b_review` の出力に `MUST` が1件以上、または7観点不足・定型句のみの根拠・4点セット欠落・不正JSON・非ゼロ終了がある, Then `[ERR-VAL-008]` または `MUST` により `REJECT` となり `ISSUE_COMPLETED` に遷移せず、`max_stage_b_review_retry`（既定2）回までは `review_feedback` を引き継いで `stage_b` 再実行・`ERR-VAL-005` 再検査・DoD 再実行・再審査を行い、上限超過時は `STAGE_B_REVIEW_REJECTED_SKIPPED` として `escalated_issues` へ隔離されること。`cli_missing=True` / `returncode=127` の場合は即時 `CLI_AGENT_MISSING_SKIPPED` へ隔離されること。
- [x] **AC-4:** Given `stage_b_review` が `MUST` 0件・`HUMAN-CHECK` 1件以上（4点セット付き）を返す状態, When サイクルと日報生成を実行したとき, Then `STAGE_B_REVIEW_ESCALATED`（`ESCALATE`）となり `human_check_items` に保存され、日報セクション2に `"要判断（承認待ち）"` として計上されること。
- [x] **AC-5:** Given `stage_b_review` が全7観点に具体根拠付き `PASS` を返す状態, When サイクルを実行したとき, Then `ISSUE_COMPLETED` となり、PBI が `in_progress/` から `done/`（`status: "done"`）へレビュー `PASS` 後に初めて移動され、`daemon_state.json` と `worker_history` に判定・4区分件数・要点と `stage="stage_b_review"`, `session_destroyed=True` が記録されること。
- [x] **AC-6:** Given 既存互換構成（`worker_runner` のみ注入、`allow_builtin_fallback=True`、または `enable_ai_stage_b_review=false`）, When サイクルを実行したとき, Then 従来どおり完走し既存テストスイートが全件合格すること。
- [x] **AC-7:** Given PBI-052 の全差分が完了した状態, When Docker コンテナ内で `npm run build`・`python3 -m unittest discover -s tests -p "test_*.py"`・`verify_rtm.py` を実行したとき, Then ビルドエラー0件・全テスト合格・RTM断絶0件（終了コード 0）で、変更コードが全行直上平易コメント規則と Q-09（PII・絶対パス非混入）を満たすこと。
- [x] **AC-8:** Given `parse_independent_review_output`, When 既定引数（`stage_a_to_b`）で観点1..6、`review_phase="stage_b_final"` で観点1..7の出力と、観点7を欠く Stage B 出力（6観点のみ）を与えたとき, Then 前者は正常解析（既存 `review_ai` テストが無変更で合格）され、後者は `[ERR-VAL-008]` `REJECT` となり、`tpl_94` §4 に7観点 JSON 例が存在すること。
- [x] **AC-9:** Given 監視GUI（`autonomous_gui_server.py`）に `stage_b_review` 実行中および `STAGE_B_REVIEW_*` 状態の `daemon_state.json` を与えた状態, When 工程表示・要判断表示を取得したとき, Then `stage_b_review` が独立工程として識別され、`STAGE_B_REVIEW_ESCALATED` が要判断、`STAGE_B_REVIEW_REJECTED_SKIPPED` が隔離として表示されること。
- [x] **AC-10:** Given Stage B ワーカーが PBI を `in_progress/`（`status: "testing"`、全AC `[x]`）のまま完了した状態, When `verify_stage_b_completion` を実行し、続けて独立レビュー `PASS`（または `enable_ai_stage_b_review=false`）を迎えたとき, Then 検査は合格となり（`done/` 直行の既存パターンも引き続き合格）、`PASS` 後に限り PBI が `done/` へ移動して `status: "done"` になり、`REJECT`/`ESCALATE` 時は `in_progress/` のままであること。
- [x] **AC-11:** Given Stage A→B ゲート用 `reviewer_role` と Stage B 最終審査用 `stage_b_reviewer_role` が別々の設定として与えられた状態, When デーモンサイクルを実行したとき, Then `worker_history` の `review_ai` は `reviewer_role`、`stage_b_review` は `stage_b_reviewer_role` で記録され、両者は共通の解析関数・HUMAN-CHECK 登録処理を共有していること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-009`, `REQ-FNC-011`, `REQ-FNC-013`, `REQ-NFR-008`／`MOD-SKL-001`, `MOD-AUT-001`（PBI-051 の `FN-AUT-148` 解析関数、`INT-AUT-*`、`DAT-FIL-005`/`007` の拡張）。
- **変更対象ファイル候補（Stage B）:** `.agents/rules/ipa-process-gate.md`, `.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `.agents/skills/ipa-qa-engineer/SKILL.md`, `AGENTS.md`, `GEMINI.md`, `IPA_FRAMEWORK_SETUP.md`, `docs/templates/tpl_94_independent_review.md`（出力契約の7観点対応）, `scripts/autonomous_*.py`, `scripts/autonomous_config.json`, `scripts/generate_reports.py`, `docs/01_requirements`〜`docs/05_traceability` 各設計図書, `tests/`。
- **DB/外部IF変更の有無:** `autonomous_config.json` への任意キー追加（`worker_commands.stage_b_review`, `multi_agent_gate.enable_ai_stage_b_review`）と `daemon_state.json` への審査サマリー追加のみ。既存キー・エラーコードとは後方互換。既存 MCP ツール・PPTX コンバーター・Marp テーマへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009`（`REQ-FNC-009-AC09` 追加）, `REQ-FNC-011`（`REQ-FNC-011-AC07` 追加）, `REQ-FNC-013`（`REQ-FNC-013-AC18` 追加）, `REQ-FNC-014`（`REQ-FNC-014-AC14` 追加）, `REQ-NFR-008`（Stage B 最終独立審査要求を拡充）
- **追加・更新した設計書/モジュールID:** `MOD-SKL-001`, `MOD-AUT-001`, `MOD-AUT-002`（`FN-AUT-148` 更新、`FN-AUT-149`〜`FN-AUT-152` 新設、`INT-AUT-148`〜`INT-AUT-152`、`FN-AUT-006`/`007`/`008`/`023`/`024`/`047`/`069`/`072`/`105`、`INT-AUT-004`/`045`/`069`/`072`、`DAT-FIL-005-F03`/`F04`、`DAT-FIL-007-F03`、`DAT-TYP-011-F02`、`DAT-TYP-012-F03`/`F09`、`DAT-TYP-013-F07`/`F14`〜`F16`、`DAT-TYP-022-F02`）
- **追加・更新したテストID:** `TEST-UT-029`, `TEST-IT-025`, `TEST-ST-037` (`TRS-UT-029-R01`, `TRS-IT-025-R01`, `TRS-ST-037-R01`)
- **Stage B 最終独立レビュー記録 (`ROLE-QA`):** 初回審査（`REJECT`: `MUST-1` MOD-AUT-002詳細設計・RTM差分補完、`SHOULD-1`〜`3`、`NITS-1`）をリトライ1回目（`[B3-Detail]`〜`[B6-RTM]` 追加コミット）で是正し、再審査にて 7観点すべて `PASS`（`MUST`: 0件、`HUMAN-CHECK`: 0件、`NITS`: 0件、`SHOULD-3`: 別 Issue 切り出し管理対象として `02_test_report.md` 記載済み）を受領後に `done/` へ移動確定。
