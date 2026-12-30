---
pbi_id: "PBI-089"
title: "PBI配置パスの動的解決SSOT化および[B6-RTM]終端・再審査ゲートの機械強制（後方互換廃止）"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [70]
related_req_ids: ["REQ-FNC-009", "REQ-FNC-010", "REQ-FNC-011", "REQ-FNC-013", "REQ-NFR-007", "REQ-NFR-008"]
related_mod_ids: ["MOD-AUT-001", "MOD-DOC-001", "MOD-SKL-001"]
related_test_ids: ["TEST-ST-072", "TEST-IT-059", "TEST-UT-078"]
---

# [PBI-089] PBI配置パスの動的解決SSOT化および[B6-RTM]終端・再審査ゲートの機械強制（後方互換廃止）

> 関連 GitHub Issue: [#70 - fix: PBIのdone/移動後修正により[B5-Test]コミットが[B6-RTM]の後ろに積まれ未再審査のまま完了終端となる工程整合バグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/70)

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

案件管理文書の完了移動後に自動テストを再実行した際、途中の作業場所を固定参照していたテストが失敗し、その修正コミットが最終工程の後ろに追加されたまま独立審査の再実施と最終確定作業を省略して完了扱いになる不具合が発生した。現行の自動検証・自律開発制御には、こうした工程順序の逆転や再審査漏れを機械的に遮断する仕組みが欠けており、さらに過去の暫定互換仕様が残ることで判定経路が複雑化している。

### 作業内容

案件管理文書の配置先を状態に応じて一意に特定する共通処理を整備し、実リポジトリの文書を独自方式で参照している自動テストを共通処理へ置き換えるとともに、固定パス参照を自動検証で禁止する。あわせて、最終工程や完了移動の後に前工程の修正コミットが積まれた場合、最新の修正を対象とした独立審査の再実施と最終確定コミットの記録が揃うまで完了・公開・作業終了を機械的に遮断する共通ゲートを導入する。旧来の「審査前でも完了配置を許容する」後方互換仕様は廃止し、厳格かつ単純な単一ルールへ統一する。

### 未対応時の影響・実害

完了移動のたびにテスト破損が再発し、手戻りと修正漏れが繰り返される。さらに、最終審査を通過していない修正がそのまま完了扱い・本流公開候補となり、自律開発の品質保証と変更履歴の信頼性が損なわれる。

### 実施による効果

文書の移動に伴うテスト破損を構造的に防止でき、再審査漏れや工程順序の逆転を自動検査で確実に止められる。過去の互換分岐を削って単一ルールへ集約することで、自律開発基盤自体の保守性と堅牢性が高まり、手動開発と自動運用の双方で一貫した完了品質を維持できる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** 自律開発ハーネスを運用・保守する開発者（`ROLE-DEV`）、品質保証審査者（`ROLE-QA`）、およびリポジトリオーナー
- **〜したい (I want to):**
  1. テストおよびハーネス本体の PBI パス解決を単一正本（SSOT）ヘルパーへ統一し、実リポジトリ PBI の固定配置パス参照を静的検査で禁止したい。
  2. `[B6-RTM]` または `docs/backlog/done/` 移動後に前工程コミットが追加された場合、または最終独立レビュー証跡（`Stage-B-Review-SHA`）が最新の前工程コミットを網羅していない場合に、完了・デタッチ・ローカル Squash 公開を機械的に拒否したい。
  3. 審査前の `done/` 直接配置を許す旧後方互換分岐（検証・確定移動・レジュームの3箇所）を廃止し、シンプルかつ Fail-Closed な単一ライフサイクルへ統一したい。
- **なぜなら (So that):** Issue #70 の再発（非 `[B6-RTM]` 終端・未再審査のままの完了）を 100% 機械的に阻止し、自律開発ハーネスの堅牢性と保守性を後方互換性より優先して高めるため

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

#### (A) PBI パス解決 SSOT 化・厳格一致・固定パス参照の静的禁止

1. `scripts/validation_rules_ssot.py` に単一正本ヘルパー `resolve_pbi_path(repo_root: Path, pbi_id: str) -> Path` を追加する。
   - `pbi_id` は `^PBI-\d{3,4}$` に厳密一致することを検証し、不一致は `ValueError("[ERR-VAL-006] ...")` を送出する。
   - `docs/backlog/{done,in_progress,todo}` 配下から `^{pbi_id}(?:_.*)?\.md$` に完全一致するファイルを探索する（`glob(f"{pbi_id}*.md")` 由来の `PBI-001` と `PBI-0010` の前方一致衝突を排除）。
   - 0 件時は `FileNotFoundError("[PBI-NOT-FOUND] ...")`、2 件以上（複数ディレクトリまたぎ含む）は `ValueError("[PBI-DUP] ...")` で Fail-Closed に拒否し、先頭要素の黙認選択を廃止する。
2. `tests/` 内の実リポジトリ PBI アドホック解決箇所を `resolve_pbi_path(REPO_ROOT, "PBI-xxx")` へ統一する。
   - `tests/test_local_stacked_branch.py`（`PBI-060`：現在アドホックループで動的解決済みの箇所を SSOT へ置換）
   - `tests/test_per_stage_agent_selection.py`（`PBI-055`：アドホック三項分岐を置換）
   - `tests/test_preserve_stage_agents_on_gui_daemon_start.py`（`PBI-066`：アドホック三項分岐を置換）
   - `tests/test_stage_a_human_gate.py` L104, L108（`PBI-025`, `PBI-050` のアドホック `glob("**/PBI-*.md")` を置換）
   - `tests/test_autonomous_dev_system.py` L186（実リポジトリ PBI のアドホック `glob` を確認・置換対象に含める）
3. `scripts/validation_rules_ssot.py` に `find_hardcoded_live_pbi_paths(repo_root: Path) -> List[str]`（`tests/*.py` の AST 静的走査）を追加し、`.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`（`--mode all` および `--mode code`）から呼び出す。
   - テストコード内で `REPO_ROOT` に連結または実リポジトリ相対パス検査リストとして参照される `docs/backlog/(todo|in_progress|done)/PBI-\d+` リテラルを検出し、`[TEST-HARDCODED-PBI-PATH]` として不合格（終了コード `1`）にする。
   - 一時ディレクトリ（`tmp_root` 等）へのモック配置や、実リポジトリ I/O を伴わない文字列フィクスチャ（`generate_pr_draft_file(pbi_rel_path=...)` 入力・レビューJSONの `evidence` 文字列）は誤検知しない構造とする。
4. `scripts/autonomous_daemon.py` 内の全 `glob(f"{pbi_id}*.md")` による PBI 探索を厳密ID正規表現（`^{pbi_id}(?:_.*)?\.md$`）一致へ統一する。
   - `verify_stage_b_completion()`（`in_progress/` のみ対象・重複時は `[PBI-DUP]` で `False, "[ERR-VAL-005] ..."` または例外ではなく `False, "[PBI-DUP] ..."` を返却）
   - `finalize_pbi_to_done()`（`in_progress/` のみ対象・重複時は `ValueError("[PBI-DUP] ...")` を送出）
   - `discover_generated_pbi_path()`（L2877-2921：`issue_number` による `_pbi_matches_issue()` フィルタを先に適用し、同一 `issue_number` に厳密一致する候補が 2 件以上ある場合のみ `ValueError("[PBI-DUP] ...")` で拒否する。これにより `tests/test_autonomous_dev_system.py:1043,1050,1108-1114` の「同一 `PBI-023` 番号で異なる `issue_number`（#23 と #26）を共存させるテスト」の判別契約を維持しつつ、前方一致衝突と同一 Issue の黙認 `[0]` 選択を排除する）
   - `publish_bottom_stack_branch()`（L4645）および Step 9 パス解決（L10483）：`target_ref` コミットツリー基準の厳密探索へ統一し、重複時は `[PBI-DUP]` で拒否する。

#### (B) 旧後方互換バイパスの廃止（Fail-Closed 単一ライフサイクル）

1. `verify_stage_b_completion()` から「`docs/backlog/done/` かつ `status: "done"` を事前受理する後方互換分岐」を削除する。
   - Stage B 完了（Step 7 / `stage_b_review` 前）の有効状態は **`docs/backlog/in_progress/` かつ `status: "testing"` かつ全 AC `[x]` のみ** に一本化し、既に `done/` に置かれている場合は `False` および `[ERR-VAL-005]` で拒否する。
2. `finalize_pbi_to_done()` から「`in_progress/` 不在時に無言で `None` を返す旧レガシー分岐」を削除する。
   - `in_progress/` に一意の厳密一致 PBI が存在しない場合、または `done/` に既に同名/同一ID PBI が存在する場合は、`ValueError("[ERR-VAL-005] ...")` で拒否する。
3. `execute_stateless_worker_stage()`（L6878-6888）から「Stage B 時に `done/` 配下の `status: "done"` PBI を冪等レジューム採用する旧分岐」を削除する。
   - これにより `verify_stage_b_completion()`・`finalize_pbi_to_done()`・`execute_stateless_worker_stage()` の 3 箇所が単一基準（`in_progress/` + `testing` → 独立レビュー `PASS` → `done/`）で完全一致する（`HC-89-02` 推奨案 A）。
4. 上記契約変更および `Stage-B-Review-SHA` 契約追従に伴い更新する既存テスト一覧：
   - `tests/test_stage_b_final_review_gate.py`（L385：`done/` 再検証が `ERR-VAL-005` 拒否となる新契約へ更新）
   - `tests/test_validation_rules_ssot.py`（L404-451：`verify_stage_b_completion` と `execute_stateless_worker_stage` 双方の `done/` 拒否整合へ更新）
   - `tests/test_autonomous_dev_system.py`（L1864-1885：`done_30` が旧「空完了」ではなく `done/` 事前配置禁止の `[ERR-VAL-005]` で拒否される新契約へ更新）
   - `tests/test_gui_local_stack_squash_ui.py`（L678-710：Layer 1/2/3 モック履歴に `done/` PBI と `Stage-B-Review-SHA` トレーラーを付与して新契約へ追従）
   - `tests/test_publish_and_restack.py`（新設 `Stage-B-Review-SHA` トレーラーおよび `target_ref` 内 `done/` PBI 契約への追従、L528-546/L579-599 モック `git_runner` 整合）

#### (C) `[B6-RTM]` 終端・工程逆転・再審査鮮度の単一SSOTゲート

1. `scripts/validation_rules_ssot.py` に純粋判定関数 `evaluate_stage_terminal_state(commits, require_terminal=False, target_pbi_files=None, active_pbi_id=None, worktree_dirty_lines=None)` および Git 読取アダプタ `verify_branch_terminal_state(repo_root, base_ref=None, target_ref="HEAD", require_terminal=False, require_clean=False, pbi_id=None, excluded_report_dirs=None, git_runner=None)` を追加する。
   - **オプション `git_runner` DI 対応**: `publish_bottom_stack_branch()` 等の既存モックテストと統一できるよう `git_runner` 注入を受け付ける。
   - **対象コミット範囲の解決**: `base_ref..target_ref`（時系列昇順：最古→最新）。`base_ref` 省略時は `main`、不在時は `origin/main` を自動選択する。
     - `main`・`origin/main` 双方不在または shallow clone 等で比較基底・対象参照が解決不能な場合：`require_terminal=True` または明示 `--base-ref` 指定時は `[ERR-ENV-005]` で Fail-Closed に拒否する。既定 `verify_rtm.py`（`require_terminal=False`）で `target_ref == "HEAD"` が `main` 上かつ差分 0 件の場合は対象外として通過させる。detached HEAD 時は `--base-ref` または `main`→`origin/main` を使用し、差分 0 件なら既定モードは通過、`require_terminal=True` は `[STAGE-EMPTY]` で拒否する。
   - **コミット情報の抽出**: `sha`（40桁小文字hex）、`subject`（1行目）、`changed_paths`（変更・移動先パス一覧）、`review_sha`（コミット本文トレーラー `Stage-B-Review-SHA: <40-hex>`）。`Merge ` / `Revert ` コミットはタグ判定から除外する。
   - **`target_ref` 基準の PBI 検証（`publish_bottom_stack_branch()` 偽拒否防止）**:
     - `require_terminal=True` かつ `pbi_id` 指定時は、作業ツリーではなく **必ず `<target_ref>` のコミットツリー**（`git ls-tree -r --name-only <target_ref> -- docs/backlog/` および `git show <target_ref>:<path>`）から対象 PBI を厳密解決する。これにより `main` チェックアウト状態で `head_branch` を公開審査する `publish_bottom_stack_branch()` でも偽 `[PBI-NOT-FOUND]` が発生しない。
   - **作業ツリークリーン判定の SSOT 整合**:
     - `excluded_report_dirs` には既存 SSOT（`scripts/autonomous_daemon.py` の `_get_excluded_runtime_report_dirs()` が返す `docs/reports/daily`, `docs/reports/weekly` および設定 `output_dir`）を使用し、一律 `docs/reports/` 除外を行わない。呼び出し側が省略した場合の既定値は `("docs/reports/daily", "docs/reports/weekly")` とする。
   - **判定ルール（単一集合・無条件バイパスフラグなし）**:
     - `[STAGE-EMPTY]`（`require_terminal=True` 時）: `base_ref..target_ref` が 0 件の場合は不合格。
     - `[STAGE-WORKTREE-DIRTY]`（`require_clean=True` 時）: 上記除外ディレクトリ以外の未コミット変更行が残存する場合は不合格。
     - `[STAGE-NOT-TERMINATED]`: `require_terminal=True` 時、または `base_ref..target_ref` 内に `[B6-RTM]` コミットもしくは `docs/backlog/done/PBI-*.md` 変更コミットが 1 件以上存在する場合、最新（`target_ref` 先端）コミット件名が `[B6-RTM]` で始まらなければ不合格。
     - `[STAGE-REVERSAL-UNREVIEWED]`（`require_terminal=True` 時）: `[B6-RTM]` コミットまたは `docs/backlog/done/PBI-*.md` 変更コミットより**後**に前工程タグ（`[A-Plan]`, `[B1-Req]`, `[B2-Arch]`, `[B3-Detail]`, `[B4-Impl]`, `[B5-Test]`）のコミットが存在する場合、最新の前工程コミット位置 `latest_pre_b6_idx` 以上かつ最終 `[B6-RTM]` コミット**未満**（`latest_pre_b6_idx <= idx(review_sha) < final_b6_idx`：自己SHA参照は不可）を指す 40 桁 hex の `Stage-B-Review-SHA` トレーラーが最終 `[B6-RTM]` コミットに存在しなければ不合格。
     - `[STAGE-REVIEW-SHA-MISSING]`（`require_terminal=True` 時）: 最新 `[B6-RTM]` コミットに有効な 40 桁 hex の `Stage-B-Review-SHA` トレーラーが存在しない、対象コミットが `base_ref..target_ref` 内に存在しない（shallow clone 欠落含む）、または `idx(review_sha) < latest_pre_b6_idx` もしくは `idx(review_sha) >= final_b6_idx` の場合は不合格。
     - `[STAGE-DONE-PBI-INVALID]`（`require_terminal=True` かつ `pbi_id` 指定時）: `<target_ref>` コミットツリー内の `docs/backlog/done/` に対象 PBI が一意に存在せず（他ディレクトリ重複・欠落含む）、または Frontmatter `status: "done"` かつ全 AC `[x]` を満たさない場合は不合格。
   - **差し戻し・手直し時の正規手順（デッドロックなし・`--amend` 禁止を維持）**:
     1. 修正を前工程タグ（例: `[B5-Test]fix: ...`）で追加コミットする（`.githooks/commit-msg` が警告付きで許可）。
     2. ビルド（`npm run build`）および全自動テスト（`unittest`）を実行して合格させる。
     3. 整合回復用の `[B6-RTM]docs: ...` コミット（トレーラーなし；差分 0 件時は `--allow-empty`）を作成する。
     4. `verify_rtm.py`（既定モード、`require_terminal=False`）を実行する。`HEAD` が `[B6-RTM]` のため `[STAGE-NOT-TERMINATED]` にならずに全 RTM/構文/AST 検証を通過する。
     5. 最新 `HEAD`（上記回復 `[B6-RTM]` の 40 桁 SHA `<S_new>`）に対して独立セッション（`ROLE-QA`、7観点）の Stage B 最終レビューを再実施して `PASS` を取得する。
     6. トレーラー `Stage-B-Review-SHA: <S_new>` を本文に含む最終 `[B6-RTM]docs: ...` コミット（差分 0 件時は `--allow-empty`）を作成する。
     7. `verify_rtm.py --require-terminal`（および `autonomous_dev_loop.py verify-terminal`）が終了コード `0` を返した後にのみ `git checkout --detach` または公開を実行する。
2. 各ゲートおよび終了コード契約への統合：
   - `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`（`PRG-DOC-001` 拡張）：
     - `--mode all` 実行時に `verify_branch_terminal_state(..., require_terminal=False)` を実行する（`B1-Req`〜`B5-Test` 進行中、回復 `[B6-RTM]` 直後、および `main` 上差分 0 件時は通過し、`[B6-RTM]` / `done/` 出現後の非 `[B6-RTM]` 先端は `[STAGE-NOT-TERMINATED]` で即座に検出）。
     - `--require-terminal` および任意の `--base-ref` / `--pbi-id` オプションを追加し、終端・`Stage-B-Review-SHA`・作業ツリークリーン性・`target_ref` 内 `done/` PBI 完了状態の完全検証を実行する。
     - 終了コード契約：`0`（全検査合格）、`1`（検証違反・終端違反・`[ERR-ENV-005]` 含む）、`2`（CLI 引数不正、`verify_rtm.py:1051` と整合）。
   - `scripts/autonomous_dev_loop.py`（`EXT-CLI-003` 拡張）：
     - サブコマンド `verify-terminal`（`--repo-root`, `--base-ref`, `--target-ref`, `--pbi-id`, `--require-clean`）を追加する。
     - 終了コード契約：`0`（合格）、`1`（ゲート違反）、`2`（Git 環境異常 `[ERR-ENV-005]`・引数不正 `[ERR-VAL-006]`）。
   - `scripts/autonomous_daemon.py`：
     - **`enable_ai_stage_b_review: false` の扱い（`HC-89-03` 推奨案 A）**: 本番 `local_stacked` モード（`allow_builtin_fallback=False` かつ `worker_runner is None`）で `enable_ai_stage_b_review: false` が設定された場合は、無審査公開を防ぐため設定検証またはサイクル開始時に `[ERR-VAL-006]` で Fail-Closed 拒否する。
     - **Step 7.5（`stage_b_review`）**: 審査直前の `HEAD` 40 桁 SHA を `reviewed_head_sha` として捕捉する。
     - **`commit_finalized_pbi_changes()`（L3578-3618）**: `reviewed_head_sha: str` 引数を追加する。アクティブスタック時（`branch_ctx.get("active")`）は 40 桁 hex 必須（未指定・不正時は `ValueError("[ERR-VAL-005]")`）とし、`docs/backlog` 差分 0 件時でも `--allow-empty` で `[B6-RTM]` コミットを必ず作成して本文へ `Stage-B-Review-SHA: <reviewed_head_sha>` トレーラーを付与する（トレーラー消失を構造的に防止）。
     - **Step 9 確定直後**: `commit_finalized_pbi_changes()` 直後に `verify_branch_terminal_state(..., require_terminal=True, require_clean=True, pbi_id=pbi_id, excluded_report_dirs=_get_excluded_runtime_report_dirs(repo_root), git_runner=git_runner)` を必須実行し、不合格時は `local_stack` へ昇格せず `STACK_BRANCH_FAILED_SKIPPED` へ隔離する。
     - **`publish_bottom_stack_branch()`**: `git merge --squash` 前に `verify_branch_terminal_state(repo_root, base_ref="main", target_ref=head_branch, require_terminal=True, pbi_id=pbi_id, excluded_report_dirs=_get_excluded_runtime_report_dirs(repo_root), git_runner=git_runner)` を実行し、不合格時は `[ERR-VAL-005]` で公開拒否する。
   - `.githooks/commit-msg`：
     - 差し戻し修正を阻害しないよう前工程コミット自体は受理しつつ、直前 `HEAD` が `[B6-RTM]` で始まる状態で `[A-Plan]`〜`[B5-Test]` をコミットした場合に、再レビュー（`ROLE-QA`）と最終 `[B6-RTM]`（`Stage-B-Review-SHA:`）が必須である警告を標準エラー出力へ表示する。
3. ガバナンス文書・スキル・テンプレート同期：
   - `.agents/rules/ipa-process-gate.md`, `.agents/skills/ipa-pbi-orchestrator/SKILL.md`, `.agents/skills/ipa-qa-engineer/SKILL.md`, `.agents/skills/ipa-traceability-validator/SKILL.md`, `docs/templates/tpl_94_independent_review.md`, `AGENTS.md`, `GEMINI.md` に新ゲート（`Stage-B-Review-SHA` トレーラー、差し戻し手順、`verify_rtm.py --require-terminal`、`resolve_pbi_path` 使用規約）を反映する。
   - **ルールファイルサイズ上限対策**: `.agents/rules/ipa-process-gate.md` は現在 **23,293 bytes** で `verify_rtm.py:708` の **24,000 bytes 上限まで残り 707 bytes** のため、詳細手順は `SKILL.md` / `tpl_94` へ委譲し、ルール本文への追記は簡潔差分に収め（必要時は冗長表現を整理）、常に `<= 24,000 bytes` を維持する。
   - `AGENTS.md` と `GEMINI.md` の完全同期を維持する。

### 2.2 やらないこと (Out of Scope)

- `docs/backlog/todo/PBI-075_unify_test_q09_regex_helpers.md` が担当する Q-09 正規表現ヘルパー重複解消そのもの。
- `scripts/generate_reports.py:329` の `PBI-*.md` 走査および `allocate_pbi_id_for_issue()` の重複管理ルール整理（Stage A 独立レビュー `SHOULD-4` として別 PBI へ切り出し）。
- `.githooks/commit-msg` による前工程修正コミットそのものの全面禁止（`--amend` 禁止を維持し、修正コミット作成を妨げない）。
- `verify_rtm.py` への無条件バイパスフラグ（`--skip-terminal-check` 等）の追加（抜穴を作らない）。
- `docs/backlog/done/` の過去完了済み PBI ファイルや過去 `main` の `[Squash]` コミット履歴の書き換え。
- 24H365D デーモンの自律上限変更（PR/ドラフト作成まで、`main` マージは人間判断を維持）。

## 3. 受け入れ基準 (Acceptance Criteria)

> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。

- [x] **AC-1:** Given `docs/backlog/{todo,in_progress,done}` に `PBI-060_...md` がいずれか 1 箇所のみ存在し、`PBI-0600_...md` が別ファイルで存在する状態, When `resolve_pbi_path(repo_root, "PBI-060")` を呼び出す, Then `PBI-0600` を誤一致せず `PBI-060_...md` の `Path` を一意に返却すること。
- [x] **AC-2:** Given 対象 `PBI-999` が 0 件の場合、同一または複数ディレクトリに 2 件重複存在する場合、または不正形式（`"PBI-1"`, `"../PBI-060"` 等）が渡された場合, When `resolve_pbi_path()` を呼び出す, Then 0 件は `FileNotFoundError("[PBI-NOT-FOUND]")`、重複は `ValueError("[PBI-DUP]")`、不正形式は `ValueError("[ERR-VAL-006]")` を送出して Fail-Closed に拒否すること（また `discover_generated_pbi_path()` は異なる `issue_number` 共存の `PBI-023` を判別しつつ、同一 `issue_number` 重複は `[PBI-DUP]` で拒否すること）。
- [x] **AC-3:** Given `tests/` 配下の対象テストファイル（`test_local_stacked_branch.py`, `test_per_stage_agent_selection.py`, `test_preserve_stage_agents_on_gui_daemon_start.py`, `test_stage_a_human_gate.py`, `test_autonomous_dev_system.py` L186）が `resolve_pbi_path()` へ移行された状態, When `find_hardcoded_live_pbi_paths(repo_root)` および `verify_rtm.py --mode code` を実行する, Then 違反 `0` 件（終了コード `0`）となり、かつ一時テストファイルに `REPO_ROOT / "docs/backlog/in_progress/PBI-099_x.md"` を注入した場合は `[TEST-HARDCODED-PBI-PATH]` が検出されること（一時ディレクトリ `tmp_root` 参照および文字列フィクスチャは誤検知 `0` 件）。
- [x] **AC-4:** Given `docs/backlog/done/` に `status: "done"` かつ全 AC `[x]` の PBI が配置されている状態（旧後方互換ケース）, When `verify_stage_b_completion()` および `execute_stateless_worker_stage(stage_name="stage_b")` を呼び出す, Then 双方とも `done/` を受理せず（`verify_stage_b_completion()` は `False, "[ERR-VAL-005]"`、`execute_stateless_worker_stage()` は `resumed` 採用せず）`docs/backlog/in_progress/` かつ `status: "testing"` かつ全 AC `[x]` のみ受理すること。
- [x] **AC-5:** Given `docs/backlog/in_progress/` に対象 PBI が存在しない状態、または `done/` に既に同名/同一ID PBI が存在する状態, When `finalize_pbi_to_done()` を呼び出す, Then 無言 `None` 返却を行わず `ValueError("[ERR-VAL-005]")` を送出すること。
- [x] **AC-6:** Given 作業ブランチ上のコミット列 `base_ref..HEAD` が `[A-Plan]` → `[B1-Req]`..`[B5-Test]` → `[B6-RTM]` → `[B5-Test]fix`（Issue #70 再現履歴）である状態, When `verify_rtm.py`（既定モード）および `autonomous_dev_loop.py verify-terminal` を実行する, Then `[STAGE-NOT-TERMINATED]` が検出され終了コード `1` で拒否されること。
- [x] **AC-7:** Given `[B6-RTM]`（`done/` 移動含む）の後に `[B5-Test]fix` が積まれ、さらに `Stage-B-Review-SHA` を持たない、または `[B5-Test]fix` より古い SHA・最終 `[B6-RTM]` 自身の SHA・`base_ref..target_ref` 外の SHA を持つ `[B6-RTM]` が末尾に追加された状態, When `verify_rtm.py --require-terminal` および `verify-terminal` を実行する, Then `[STAGE-REVERSAL-UNREVIEWED]` または `[STAGE-REVIEW-SHA-MISSING]` が検出され終了コード `1` で拒否されること。
- [x] **AC-8:** Given `[B5-Test]fix` の後に回復 `[B6-RTM]`（トレーラーなし）→ `verify_rtm.py`（既定モード）合格 → 独立レビュー対象 `<S_new>`（当該回復 `[B6-RTM]` の 40 桁 SHA）→ トレーラー `Stage-B-Review-SHA: <S_new>` 付き最終 `[B6-RTM]`（差分 0 件時は `--allow-empty`）が積まれ、対象 PBI が `target_ref` 内の `docs/backlog/done/`（`status: "done"`、全 AC `[x]`）かつ除外レポートディレクトリ（`_get_excluded_runtime_report_dirs()` 準拠）以外の作業ツリーがクリーンな状態, When `verify_rtm.py --require-terminal` および `verify-terminal` を実行する, Then 違反 `0` 件・終了コード `0` で合格すること。
- [x] **AC-9:** Given `[B1-Req]`〜`[B5-Test]` の途中段階（`[B6-RTM]` および `docs/backlog/done/` 変更が 0 件）、差し戻し後の回復 `[B6-RTM]` 直後（トレーラー付与前）、または `main` 上で `base_ref..HEAD` が 0 件の状態, When `verify_rtm.py`（既定モード）を実行する, Then 終端チェックにより誤って失敗せず終了コード `0` となること（ただし `--require-terminal` 時は `[STAGE-EMPTY]` / `[STAGE-NOT-TERMINATED]` / `[STAGE-REVIEW-SHA-MISSING]` で終了コード `1`）。
- [x] **AC-10:** Given 24H365D デーモン本番 `local_stacked` モード実行時, When `enable_ai_stage_b_review: false` を指定するまたは Step 7.5（`stage_b_review`）が `PASS` した後に Step 9 の `commit_finalized_pbi_changes()` が実行される, Then 無効設定は `[ERR-VAL-006]` で拒否され、`PASS` 時は `docs/backlog` 差分有無にかかわらず `Stage-B-Review-SHA: <Step 7.5直前HEADの40桁SHA>` 付き `[B6-RTM]` コミット（差分 0 件時は `--allow-empty`）が作成され、直後の終端検証に失敗した場合は `local_stack` へ昇格されず `STACK_BRANCH_FAILED_SKIPPED` へ隔離されること。
- [x] **AC-11:** Given `main` チェックアウト状態で `publish_bottom_stack_branch()` が呼び出された状態, When `main..head_branch` が正常（`head_branch` コミットツリー内 `docs/backlog/done/PBI-xxx*.md` 完了・`Stage-B-Review-SHA` 適合）または異常（`[B5-Test]` 終端・`Stage-B-Review-SHA` 不整合・`head_branch` 内 PBI 未完了）で公開を実行する, Then 正常時は偽 `[PBI-NOT-FOUND]` なく公開が成功し、異常時は `git merge --squash` 前に `ValueError("[ERR-VAL-005]")` で拒否され `main` および `origin/main` が一切変更されないこと。
- [x] **AC-12:** Given `.githooks/commit-msg` が有効なリポジトリで直前 `HEAD` が `[B6-RTM]` コミットである状態, When `[B5-Test]fix: ...` をコミットする, Then コミット自体は終了コード `0` で許可され、かつ再審査と最終 `[B6-RTM]`（`Stage-B-Review-SHA:`）が必須である警告が標準エラー出力に表示されること。
- [x] **AC-13:** Given `PBI-089` の全設計書差分更新・実装・テスト・`AGENTS.md`/`GEMINI.md` 同期・ガバナンス文書更新が完了し、`.agents/rules/ipa-process-gate.md` が `24,000 bytes` 以下である状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、`verify_rtm.py --require-terminal` を実行し、全追加・更新ファイルの Q-09（ホスト絶対パス・PII・秘密情報・ハングル混入）を検査する, Then 全コマンドが終了コード `0`、Q-09 違反 `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:** `REQ-FNC-009`, `REQ-FNC-010`, `REQ-FNC-011`, `REQ-FNC-013`, `REQ-NFR-007`, `REQ-NFR-008`, `MOD-AUT-001`, `MOD-DOC-001`, `MOD-SKL-001`（Stage B-1〜B-3 で詳細仕様・`FN-*`/`INT-*`/`TEST-*` を差分反映）。
- **DB/外部IF変更の有無:**
  - DB 変更なし。
  - CLI 外部 I/F 拡張: `scripts/autonomous_dev_loop.py verify-terminal`（`EXT-CLI-003` 拡張）および `verify_rtm.py --require-terminal` / `--base-ref` / `--pbi-id`（`PRG-DOC-001` 拡張。※`EXT-CLI-004` は `generate_reports` 割当済みのため流用しない）。
  - 内部コミット規約追加: 最終 `[B6-RTM]` コミット本文トレーラー `Stage-B-Review-SHA: <40-hex>`。
- **後方互換性の意図的廃止（ユーザー方針に基づく設計判断）:**
  - `verify_stage_b_completion()` による `docs/backlog/done/` 事前受理の廃止。
  - `finalize_pbi_to_done()` による `in_progress/` 不在時の無言 `None` 返却の廃止。
  - `execute_stateless_worker_stage()`（L6878-6888）による Stage B `done/` 冪等レジュームの廃止（`HC-89-02` 確認対象）。
  - `glob(f"{pbi_id}*.md")` による前方一致衝突および同一 Issue 重複時の先頭 `[0]` 黙認選択の廃止。
  - 本番 `local_stacked` モードにおける `enable_ai_stage_b_review: false` の許容廃止（`HC-89-03` 確認対象）。
- **既存テスト更新内訳:**
  - 旧後方互換契約廃止に伴う更新: `tests/test_stage_b_final_review_gate.py`、`tests/test_validation_rules_ssot.py`、`tests/test_autonomous_dev_system.py`（L1864-1885 `done_30`）。
  - 新設 `Stage-B-Review-SHA` トレーラー・`target_ref` 内 `done/` PBI 契約への追従: `tests/test_publish_and_restack.py`、`tests/test_gui_local_stack_squash_ui.py`（L678-710, E2E L1440-1470）、`tests/test_local_stacked_branch.py`（L363 `reviewed_head_sha` 引数追従含む）。
  - Stage B `done/` 冪等レジューム削除追従（`SHOULD-6`）: `tests/test_autonomous_dev_system.py`（L1116-1148）。
  - 厳格ライフサイクル（`in_progress/testing` → 独立レビュー `PASS` → `done/`）追従: `tests/test_autonomous_dev_system.py`（`mock_cli_agent.py`, `_abs_path_worker`）、`tests/test_autonomous_ops_gui.py`、`tests/test_hybrid_split_stage_workflow.py`、`tests/test_independent_review_gate.py`（`PBI-091`→`PBI-056` ID整合含む）、`tests/test_stage_b_final_review_gate.py`（`mock_legacy_worker`）、`tests/test_handoff_dummy_values_and_cli_drift.py`（`.gitignore`追加・事前レビューコミット）。
  - 実リポジトリ PBI パス解決 SSOT 統一: `tests/test_local_stacked_branch.py`、`tests/test_per_stage_agent_selection.py`、`tests/test_preserve_stage_agents_on_gui_daemon_start.py`、`tests/test_stage_a_human_gate.py`、`tests/test_autonomous_dev_system.py`（L186, L1720, L1746）、`tests/test_plain_explanation_section.py`（L342）。
- **確定済みトレードオフ（人間承認済み: `HC-89-01`〜`HC-89-03` すべて案A）:**
  - `HC-89-01`（承認: **案A**）: Step 9（`done/` 移動・`[B6-RTM]` 確定直後）は `verify_branch_terminal_state` ＋ `verify_rtm.py --require-terminal`（AST 静的検査含む）のみ実行し、`unittest` 全件の再実行は行わない。
  - `HC-89-02`（承認: **案A**）: `verify_stage_b_completion()`・`finalize_pbi_to_done()`・`execute_stateless_worker_stage()`（L6878-6888）の3箇所すべてで `done/` 事前受理・無言 `None`・`done/` 冪等レジュームを完全廃止し、`in_progress/` + `testing` に統一する。
  - `HC-89-03`（承認: **案A**）: 手動・自律共通で `--require-terminal` 時に `Stage-B-Review-SHA: <40-hex>` トレーラーを必須化し、本番 `local_stacked` モードでの `enable_ai_stage_b_review: false` も `[ERR-VAL-006]` で Fail-Closed 拒否する。
- **Stage A 独立レビュー `SHOULD` / `NITS` 対応方針:**
  - `SHOULD-4`（切り出し済み）: `scripts/generate_reports.py:329` の `PBI-*.md` 走査および `allocate_pbi_id_for_issue()` の重複管理・4桁切り詰めバグは GitHub Issue [#98](https://github.com/N-Y-Public/marp-slide-mcp/issues/98)（`bug` ラベル）へ切り出し済み。
  - `SHOULD-6`（今回対応）: `tests/test_autonomous_dev_system.py:1116-1148` を Stage B-5 更新対象へ追加。
  - `SHOULD-7`（今回対応）: `discover_generated_pbi_path()` は `todo` / `in_progress` / `done` の3ディレクトリすべてを走査・`_pbi_matches_issue()` フィルタ後に重複判定（`[PBI-DUP]`）を行う。
  - `NITS-4`（今回対応）: `tests/test_local_stacked_branch.py` L363 の `reviewed_head_sha` 引数追従を上記テスト更新内訳へ明記済み。
- **曖昧さ4分類の自己点検:**
  - 【未定義】: 0件（エラーコード、40桁hex条件、`base_ref`/`target_ref` 解決、除外ディレクトリ SSOT、終了コード契約 `0/1/2`、空差分時 `--allow-empty`、ルールファイル 24,000 bytes 制約を明文化済み）。
  - 【多義】: 0件（`原則として`・`適宜`・`速やかに` 等の曖昧表現を本文・ACから排除済み）。
  - 【暗黙】: 0件（`--amend` 禁止を維持した差し戻し手順、`Merge`/`Revert` 除外、`PBI-023` 複数 Issue 共存テスト互換、`git_runner` DI 対応を明記済み）。
  - 【矛盾】: 0件（`EXT-CLI-004` 衝突解消、`target_ref` コミットツリー参照、回復 `[B6-RTM]` と `verify_rtm.py` 順序整合、`< final_b6_idx` 上限厳密化を完了済み）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** `REQ-FNC-009`（`REQ-FNC-009-AC12` 追記）
- **追加・更新した設計書/モジュールID:** `EXT-CLI-003`（`EXT-CLI-003-IN06` 追記）, `MOD-DOC-001`, `MOD-AUT-001`, `MOD-SKL-001`, `PRG-DOC-002`（`FN-DOC-035`〜`038`, `INT-DOC-035`〜`038` 追記）
- **追加・更新したテストID:** `TEST-UT-078`（`TRS-UT-078-R01`）, `TEST-IT-059`（`TRS-IT-059-R01`）, `TEST-ST-072`（`TRS-ST-072-R01`）
- **Stage B 最終独立レビュー記録:** `REV-SB-PBI089-001`（対象SHA: `c9ea216e736807fcf45b993f15e43fd943c57140` / 審査ロール: `ROLE-QA`）判定 `PASS`（`MUST: 0件 / HUMAN-CHECK: 0件 / SHOULD: 4件 / NITS: 2件`）
  - `SHOULD-3`（今回対応）: `docs/04_test/02_test_report.md`（`TRS-ST-072-R01`）の文言を実績値へ確定更新済み。
  - `SHOULD-1`・`SHOULD-2`・`SHOULD-4`（バックログ切り出し）: 次期保守Issue/PBI（AC-10/11異常系直接回帰テスト、`autonomous_gui_server.py` 残存 `glob`、`INT-DOC-035.3` 例外表記およびコメント補完）へ切り出し予定。
