---
pbi_id: "PBI-061"
title: "最下層スタックのローカルSquashマージ・main公開・Issue完了コメント拡充自動投稿および上位自動Restackエンジン"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [59]
related_req_ids: ["REQ-FNC-013", "REQ-NFR-005"]
related_mod_ids: ["MOD-AUT-001", "MOD-SKL-001"]
related_test_ids: ["TEST-ST-046", "TEST-ST-047", "TEST-IT-033", "TEST-IT-034", "TEST-UT-040", "TEST-UT-041"]
---

# [PBI-061] 最下層スタックのローカルSquashマージ・main公開・Issue完了コメント拡充自動投稿および上位自動Restackエンジン

> 関連 GitHub Issue: [#59 - feat: 最下層スタックのローカルSquashマージ・main公開・Issue完了コメント自動投稿および上位自動Restackエンジン](https://github.com/N-Y-Public/marp-slide-mcp/issues/59)（Depends on #58 / PBI-060 完了済み）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 前段階の仕組みにより、自動開発で完成した複数の成果物を手元の端末内で順番に積み上げて管理できるようになりました。しかし、積み上がった成果物を一番下の段から順に安全に本流へ取り込んで公開する仕組みと、公開後に残りの段を新しい本流へ自動で追従させる仕組みがまだ備わっていません。
- また、課題完了時に投稿するコメントのひな型は存在しますが、公開時の記録番号や変更点の要約、独立品質審査の結果、後続課題への切り出し有無といった実施内容の全体像をひと目で確認できる要素が不足しています。
- さらに、現在の公開前点検ルールでは本流公開用に一つにまとめたコミットの書式が許可されていないため、公開時の規約整合も必要です。

### 作業内容
- 課題完了コメントの標準ひな型を拡充し、従来の管理職向け平易解説に加えて、公開時の記録番号、実施した変更の要点、各種検証の結果、独立品質審査の判定と後続課題の有無、情報漏えい防止の確認事項を網羅して分かりやすく提示できるようにします。
- 積み上げ台帳の一番下の段だけを対象として、アカウント検証と個人情報・機密情報の点検を通過した場合に限り、途中の試行錯誤を排除した単一の完成コミットとして本流へ取り込んで公開し、対象課題へ完了コメントを自動投稿して確実に完了状態へ移行する公開エンジンを構築します。
- 一番下の段を公開した後、上に残っている後続の作業枝を新しい本流の先端へ順番に自動追従させ、競合が発生した場合は安全に元の状態へ戻して保留記録を残す仕組みと、途中の作業枝を取り除いて再整列する手順を整備します。
- 公開用のまとめコミット書式をコミット検査ルールと運用文書へ追加し、作業中の履歴統制と矛盾しない形で公開運用を行えるようにします。

### 未対応時の影響・実害
- メンテナーが手作業で一番下の段をまとめて本流へ反映し、完了コメントを手作成して残りの作業枝を一つずつ付け替える必要が残り、公開順序の誤りや付け替え時の操作ミスによる手戻りが発生します。
- 課題完了時の報告内容が簡素なままとなり、後から課題を見返した関係者や管理職が「何を変更し、どの審査を経て公開されたか」を把握しにくくなります。

### 実施による効果
- 途中の試行錯誤を外部へ一切見せず、審査済みの完成品だけを下から順番に安全に本流へ公開できるようになります。
- 拡充された完了コメントの自動投稿と後続作業枝の自動追従により、メンテナーの公開作業負荷と操作ミスを大幅に削減できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** ローカルで積み上がった24H365D開発の成果物を下から順に安全に `main` へ公開したいリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** `local_stack[]` の最下層エントリ（`b1`）のみを事前安全ゲート通過後にローカル Squash Merge で1件のクリーンなコミットにまとめて `origin/main` へ公開し、実施内容・検証結果・独立レビュー結果が分かりやすく拡充された `docs/templates/tpl_95_issue_completion_comment.md` 準拠の完了コメントを対象 Issue へ自動投稿してクローズ保証した上で、残存する上位スタック（`b2`, `b3`...）を新しい `main` 上へ自動連鎖リベース（Restack）したい
- **なぜなら (So that):** 試行錯誤の履歴をパブリックリポジトリへ一切露出させず、順序誤りや手動リベースミスを防ぎながら連続公開と完了報告のトレーサビリティを確実に担保するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **Issue完了コメント正本テンプレート（`docs/templates/tpl_95_issue_completion_comment.md`）の要素拡充と生成・検証追従**:
   - 既存の `## 1. 解説`（管理職向け平易4項目: `背景` / `作業内容` / `未対応時の影響・実害` / `実施による効果`）を先頭に維持し、`validate-doc --doc-type issue-comment` との完全互換を保つ。
   - 実施内容がより分かりやすく伝わるよう、以下のセクション・要素を追加拡充する：
     - 関連成果物・公開情報（関連 Issue `#{{ISSUE_NUMBER}}`、関連 PBI `` `{{PBI_REL_PATH}}` ``、関連 PR `#{{PR_NUMBER}}`、公開ブランチ `{{TARGET_BRANCH}}`、公開コミットSHA `` `{{PUBLISHED_COMMIT_SHA}}` ``）
     - 実施内容・変更概要（変更種別・実施内容サマリー `{{CHANGE_SUMMARY}}`、主な変更対象領域 `{{CHANGED_AREAS}}`）
     - 検証結果・エビデンスサマリー（ビルド検証 `{{BUILD_STATUS}}`、自動テスト検証 `{{TEST_SUMMARY}}`、トレーサビリティ検証 `{{RTM_SUMMARY}}`）
     - Stage B 最終独立レビュー・後続事項（レビュー判定 `{{STAGE_B_REVIEW_DECISION}}`、4区分指摘件数 `{{STAGE_B_REVIEW_COUNTS}}`、`SHOULD` 切り出し有無・後続事項 `{{SHOULD_FOLLOWUPS}}`）
     - セキュリティ・プライバシー確認事項（ホスト固有絶対パス・PII・機密情報非混入の保証 `{{Q09_COMPLIANCE_NOTE}}`）
   - `scripts/autonomous_daemon.py` の `generate_issue_completion_comment_file()` を拡張し、既存5引数呼び出しとの後方互換（新設引数の安全な既定値設定と未置換プレースホルダ0件保証）を保ちつつ、公開エンジンから渡される実SHA・変更サマリー・検証実測値・Stage B 独立レビュー結果・`SHOULD` 切り出し有無を反映可能にする。また投稿前に `validate_document_file(..., doc_type="issue-comment")` を通過することを必須とする。
2. **最下層スタック限定・ローカル Squash マージ＆`main` 公開エンジン**（`scripts/autonomous_daemon.py` および `scripts/autonomous_dev_loop.py` CLI サブコマンド `publish-stack`）:
   - **順序・状態ガード**: `local_stack[]` 先頭（`stack_index == 0` かつ `base_branch == "main"`）のみ公開許可。上位層（`stack_index > 0` or `base_branch != "main"`）や `status` が `"ready_to_publish"` 以外（`"waiting_parent"` / `"needs_review"` / `"conflict"`）の直接公開は迂回フラグを設けず `[ERR-VAL-006]` / `[ERR-ENV-005]` で物理拒否する。また `local_stack[]` 空時や作業ツリー未コミット汚染時も拒否し、`needs_review` エントリは別途解消操作（`resolve-stack-review` による未解消 `human_checks` の `resolved_human_checks` 履歴退避および `status` の `"ready_to_publish"` または `"waiting_parent"` への遷移）を経た後のみ公開可能とする。
   - **公開前安全ゲート**:
     1. **オーナー限定・事前アカウント検証ゲート**: GitHub REST API (`GET /user`) で認証アカウントを取得し、`verify_github_identity_gate` によるオーナー照合（既定 `N-Y-Public` / ID `330902043`）およびトークン存在確認を通過した場合のみ実行する（不一致時は `[IDENTITY-GATE-ABORT]` として中断）。ローカル Squash ＆ `main` 直接公開はリポジトリオーナー専用とし、外部コラボレーターは PR 経由マージのみ許可する。
     2. **秘密情報・PII・パス検査**: 公開前コミット設定（`git config user.email` の `noreply` 確認）、対象ブランチ差分（`git diff main...<head_branch>` の追加行に対する `.githooks/pre-commit` / `TOKEN_MASK_RE` 準拠の誤検知を抑えたホスト固有絶対パス・秘密鍵・PAT検査）、生成済み完了コメント、およびコミットメッセージに対する PII・絶対パス・ハングル文字・秘密情報の最終スキャンを通過した場合のみ公開を実行する。
   - **ローカル Squash Merge ＆ Push ＆ Issue完了コメント投稿・クローズ保証**:
     - ローカル `main` へチェックアウトして（`sync_origin_main` 有効時は `git fetch origin main` ＋ `git merge --ff-only origin/main` を試行し、非 fast-forward 乖離時は `[ERR-ENV-005]` で安全停止）、`git merge --squash <b1.head_branch>` を実行する（競合検知時は `git reset --hard HEAD` でクリーン化し `b1.status = "conflict"` を記録して停止）。
     - 1行目 `[Squash]{性質記号}: {summary} (#{issue_num})`（性質記号は `head_branch` 種別等から導出する `feat|fix|docs|refactor|test|chore`）、本文に `Closes #{issue_num}` および `PBI: {pbi_rel_path}` を含む単一コミットを作成して `published_sha` を取得し、公開専用ランナー経由で `git push origin main` を実行する（`push` 失敗時は `git reset --hard <pre_publish_main_sha>` でローカル `main` を原状復帰し、24H365D自律サイクル内の `_run_local_git_cmd` による `push` 全面禁止は一切緩和しない）。
     - Push 完了後、`tpl_95_issue_completion_comment.md` を埋めた完了コメントを `validate-doc` 検証（`## 1. 解説` 外の未置換 `{{...}}` 検査含む）した上で GitHub REST API（`POST /repos/{owner}/{repo}/issues/{issue_number}/comments`）で対象 Issue に自動投稿する。投稿後に Issue 状態を確認し、`open` のまま残っている場合は `PATCH /repos/{owner}/{repo}/issues/{issue_number}`（`state: "closed"`）を実行して確実なクローズを保証する（Push 成功後に API 投稿のみ失敗した場合は公開済み SHA を台帳へ記録して二重 Squash 公開を防止する）。
     - 公開成功かつ後続 Restack の基準 SHA 退避（または Restack 完了）後に、公開済み `b1` のローカルブランチを削除（`git branch -D`）し、`local_stack[0]` を取り除いて公開履歴台帳へ記録する。
3. **上位スタックの自動連鎖リベース（Restack）・Drop/Rework・ロールバック安全機構**:
   - **公開後自動 Restack**: `b1` 公開後に残存する `b2`, `b3`... を順次 `git rebase --onto <new_parent_branch> <old_base_sha> <target_head_branch>` で新しい `main` 上へ連鎖更新し、`local_stack[]` 各エントリの `stack_index`（0始まり再採番）・`base_branch`・`base_sha`・`head_sha`・`status`（未解消 `human_checks` が残る場合は `"needs_review"`、そうでなければ新先頭は `"ready_to_publish"`、2件目以降は `"waiting_parent"`）および `stack_head_branch` を更新して `daemon_state.json` へ原子的保存する。
   - **コンフリクト時安全復帰**: `git rebase --onto` 中にコンフリクトを検知した場合は即座に `git rebase --abort` を実行して作業ツリーをクリーン化し、該当エントリの `status` を `"conflict"` に更新して後続エントリのリベースを停止し、安全に `main`（または直前正常先端）へチェックアウト復帰してエスカレーション記録を残す（`[ERR-ENV-005]`）。
   - **途中ブランチの破棄・差し戻し（Drop / Rework）時再スタック**: CLI サブコマンド（`drop-stack-branch` / `restack-stack` / `resolve-stack-review`）および内部関数を提供し、指定された途中エントリ（`b_k`）を `local_stack[]` から除去（既定では `escalated_stack_branches` へ隔離退避し、`--delete-branch` 明示時のみローカル削除）した上で、後続の `b_{k+1}` 以降を `b_k` の親ブランチ（先頭なら `main`、2件目以降なら `b_{k-1}.head_branch`）へ `git rebase --onto` で安全に再接続し、末尾削除時は `stack_head_branch` を正確に残存末尾へ再計算する。
   - **台帳昇格時の未解消/解消済み分離**: 完了時の `execute_master_daemon_cycle` では、`human_check_items` のうち `status == "pending"` かつ `approved_ids` 未承認のみを未解消 `human_checks` として扱い、解消・承認済みの項目は `resolved_human_checks` 履歴へ分離記録して誤った `"needs_review"` 化を防止する。
4. **`.githooks/commit-msg` の `[Squash]` 書式対応とガバナンス文書同期**:
   - `.githooks/commit-msg` の許可パターンへ `Squash` タイミング記号を追加し（`^\[(A-Plan|B1-Req|B2-Arch|B3-Detail|B4-Impl|B5-Test|B6-RTM|Squash)\](feat|fix|docs|refactor|test|chore): (.+)$`）、既存の7区分および `N/A` 検証・`Merge ` / `Revert ` 通過仕様を維持したままリポジトリオーナー専用の `main` 公開用 Squash コミットを正式許可する。
   - `.agents/skills/github-workflows/SKILL.md`、`.agents/rules/ipa-process-gate.md`、`AGENTS.md` / `GEMINI.md` を更新同期する（`ipa-process-gate.md` 24,000バイト上限および `AGENTS.md == GEMINI.md` 一致を維持し、オーナー専用 Squash と外部コラボレーター PR 経由限定ポリシーを明記する）。

### 2.2 やらないこと (Out of Scope)
- 24H365D自律デーモンサイクル（`run-daemon` / `execute_master_daemon_cycle`）内での自動 `git push` および自動 Issue クローズ（24H365D自律実行上限はローカル完了＋PRドラフト生成までとし、公開はメンテナー起動の公開コマンド/フェーズに限定する）。
- 監視GUI（`scripts/autonomous_gui_server.py` / `gui/`）の画面・API追加（GUIからの公開ボタン連携は別 Issue の責務とする）。
- 新規 PyPI / NPM 外部パッケージの追加（Python 標準ライブラリ `urllib.request` / `subprocess` と既存 `git` CLI のみで実装する）。

### 2.3 曖昧さ4分類チェック結果
- **【多義】** 1. 既存の `docs/templates/tpl_95_issue_completion_comment.md` に対して「実施内容がより分かりやすい完了コメントとなるように」追加するセクション構成と粒度（Issue #59 列挙要素＋変更概要・Q-09保証の全6章構成とするか、最小追記に留めるか）。→ Stage A 独立レビューで `HUMAN-CHECK` 候補（`HC-61-01`）として4点セットで人間確認へ提示する。
- **【未定義】** 2. `.githooks/commit-msg` で許可する `main` 公開用 Squash コミット件名フォーマット（`[Squash]{性質記号}: {概要} (#{Issue番号})` を追加許可するか、既存の `Merge branch ... (squash): ...` のみとするか）。→ `HC-61-02` として人間確認へ提示する。
- **【未定義】** 3. 公開完了後のローカル済みブランチ `b1` の削除要否、および `status == "needs_review"`（`HUMAN-CHECK` 付与）エントリに対する公開許可条件。→ `HC-61-03` として人間確認へ提示する。
- **【暗黙】** 4. 24H365D自律サイクル中に `push` を遮断する `_run_local_git_cmd` と、メンテナー実行の公開エンジンにおける `git push` 許可境界の分離、およびテスト時のモック注入（`git_runner` / `urlopen_fn` / `identity_fetcher`）によるオフライン再現性。→ 公開専用関数内で事前アカウント検証＋安全スキャン通過時のみ `push` を許可する設計として明文化する。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD 決定記録）
> Stage A 独立レビュー後、メンテナー（`ROLE-MAINTAINER`）が以下のとおり決定し Stage B 着手を承認した。未決の `HUMAN-CHECK` は 0 件。

- **`HC-61-01`（案A 採用確定）**: `docs/templates/tpl_95_issue_completion_comment.md` は先頭 `## 1. 解説`（管理職向け平易4項目）を維持し、`## 2. 関連成果物・公開情報`（Issue/PBI/PR/公開ブランチ/公開SHA）・`## 3. 実施内容・変更概要`・`## 4. 検証結果・エビデンスサマリー`・`## 5. Stage B 最終独立レビュー・後続事項`・`## 6. セキュリティ・プライバシー確認事項` の6章構成へ拡充する。
- **`HC-61-02`（案A＋オーナー専用ポリシー採用確定）**: `.githooks/commit-msg` に `Squash` タイミング記号を追加し `[Squash]{feat|fix|docs|refactor|test|chore}: {概要} (#{Issue番号})` を許可する。ただし、ローカル Squash ＆ `main` 直接公開は公開リポジトリオーナー（事前アカウント検証ゲートを通過したメンテナー）専用とし、外部コラボレーターは PR 経由のマージのみ許可する運用を明記する。
- **`HC-61-03`（確定方針）**: 公開完了後のローカル `b1` ブランチは正常完了後に `git branch -D` で削除する。また、`status == "needs_review"` のまま `main` へ公開することは迂回フラグを含め一切禁止し、解消・承認時は過去の `HUMAN-CHECK` 実績を `resolved_human_checks` / `human_check_items[].status="resolved"` 等へ分離保持した上で、現在 `status` を `"ready_to_publish"`（または `"waiting_parent"`）へ正式遷移させてから公開する。
- **`SHOULD-1`・`SHOULD-2`・`SHOULD-3`（すべて今回対応確定）**: `issue-comment` の全章未置換 `{{...}}` 検証、空スタック/`merge --squash` 競合/`push` 失敗ロールバック/二重公開防止/`b1` 削除順/末尾 Drop 時 `stack_head_branch` 再計算の異常系明文化、および誤検知回避正規表現＋ `ipa-process-gate.md` 24,000 バイト上限内同期をすべて本 PBI で実施する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docs/templates/tpl_95_issue_completion_comment.md` と `generate_issue_completion_comment_file()` が定義された状態, When 既存の5引数または公開情報（公開コミットSHA・変更概要・検証件数・Stage B 独立レビュー結果・`SHOULD` 切り出し有無・Q-09確認）付きでコメント生成および `validate-doc --doc-type issue-comment` を実行したとき, Then テンプレート検査と実コメント検査の双方が未置換プレースホルダ0件・終了コード `0` で `PASS` し、追加した全要素が欠落なく出力されること。
- [x] **AC-2:** Given `local_stack[]` に複数エントリ（`b1`, `b2`）が存在する状態, When 先頭以外（`stack_index > 0` または `base_branch != "main"`）の公開要求、または `status` が `"ready_to_publish"` 以外（`"waiting_parent"` / `"needs_review"` / `"conflict"`）の公開要求、あるいは事前アカウント検証（`verify_github_identity_gate`）やトークン不在・`noreply` メール未設定・PII/ホスト固有絶対パス/秘密情報スキャンのいずれかに違反する状態で公開処理を実行したとき, Then `git push origin main` および GitHub API 書き込みは 0 回で即座に拒否（`[ERR-VAL-006]` / `[ERR-ENV-005]` / `[IDENTITY-GATE-ABORT]`）され、ローカル `main` およびスタック台帳が汚染されないこと。
- [x] **AC-3:** Given `local_stack[0]`（`b1`）が事前アカウント検証と公開前安全スキャンを通過した状態（および過去に `needs_review` だった場合は `resolve-stack-review` により `resolved_human_checks` 履歴へ分離され `status == "ready_to_publish"` へ遷移済みの状態）, When 最下層スタック公開処理を実行したとき, Then ローカル `main` 上に `[Squash]{性質記号}: ...` と `Closes #{issue_number}` を含む単一 Squash コミットが作成されて `git push origin main` され、拡充済みテンプレート準拠かつ `validate-doc` 合格の完了コメントが対象 Issue へ投稿されるとともに Issue クローズ状態が保証され、公開済みローカル `b1` ブランチ削除と台帳先頭除去が行われること（また `push` 失敗時はローカル `main` が公開前 SHA へロールバックされること）。
- [x] **AC-4:** Given `b1` の `main` 公開後に上位スタック（`b2`, `b3`）が残存する状態, When 自動 Restack または途中ブランチの Drop/Rework 再スタックを実行したとき, Then 競合なし時は `git rebase --onto` により `b2` が新 `main` 基準（`stack_index: 0`, `status: "ready_to_publish"` または `"needs_review"`）・`b3` が新 `b2` 基準（`stack_index: 1`）へ更新され `local_stack[]` の `base_branch`/`base_sha`/`head_sha`/`stack_head_branch` が同期されること。コンフリクト発生時は即座に `git rebase --abort` で原状復帰し、該当エントリを `status: "conflict"` として後続リベースを停止・記録すること。
- [x] **AC-5:** Given `.githooks/commit-msg` と運用統制文書（`.agents/skills/github-workflows/SKILL.md`・`.agents/rules/ipa-process-gate.md`・`AGENTS.md`・`GEMINI.md`）が更新された状態, When `[Squash]feat: ...`・7区分メッセージ・規約外メッセージを `.githooks/commit-msg` へ渡して検査し、併せて `AGENTS.md == GEMINI.md` および `ipa-process-gate.md` ファイルサイズを検証したとき, Then `[Squash]` と7区分は終了コード `0`・規約外と不正 `N/A` は終了コード `1` となり、`AGENTS.md` と `GEMINI.md` が完全一致かつ `ipa-process-gate.md` が 24,000 バイト以下であること。
- [x] **AC-6:** Given PBI-061 の設計図書差分・全行直上平易コメント規則準拠実装・単体/結合/総合テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格し、全変更ファイルにホスト絶対パス・PII・ハングル文字が 0 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-NFR-005` 等）
  - 基本設計: `docs/02_basic_design/01_system_architecture.md`, `02_functional_specification.md`（`FNC-013`）, `03_external_interface_specification.md`（`EXT-CLI-003` / `ERR-VAL-006` / `ERR-ENV-005`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`（`MOD-AUT-001` / `PRG-AUT-001` / `PRG-AUT-003` / `PRG-SKL-001`）, `05_file_format_specification.md`（`DAT-FIL-007`）, `06_data_structure_specification.md`（`DAT-TYP-025` 等）
  - テンプレート・フック・運用文書: `docs/templates/tpl_95_issue_completion_comment.md`, `.githooks/commit-msg`, `.agents/skills/github-workflows/SKILL.md`, `.agents/rules/ipa-process-gate.md`, `AGENTS.md`, `GEMINI.md`
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** `scripts/autonomous_dev_loop.py`（`EXT-CLI-003`）への `publish-stack` / `restack-stack` / `drop-stack-branch` サブコマンド追加、`docs/templates/tpl_95_issue_completion_comment.md` のセクション拡充、および `.githooks/commit-msg` の `[Squash]` 許可拡張。`daemon_state.json` は既存 `local_stack[]` に加えて公開履歴記録フィールド（後方互換維持）を追加予定。MCP ツール・Marp テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013` (`REQ-FNC-013-AC25`, `REQ-FNC-013-AC26`, `REQ-FNC-013-AC27`), `REQ-NFR-005`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` (`FN-AUT-015`, `FN-AUT-146`, `FN-AUT-147`, `FN-AUT-170`, `FN-AUT-172`〜`FN-AUT-175`, `INT-AUT-146`/`147`/`172`〜`175`, `DAT-FIL-007-F06`〜`F10`, `DAT-FIL-013`, `DAT-TYP-011-F13`, `DAT-TYP-025-F13`), `MOD-SKL-001` (`PRG-SKL-001`)
- **追加・更新したテストID:** `TEST-ST-046`, `TEST-ST-047`（`[B1-Req]` 同時追記）、`TEST-IT-033`, `TEST-IT-034`（`[B2-Arch]` 同時追記）、`TEST-UT-040`, `TEST-UT-041`（`[B3-Detail]` 同時追記）
- **Stage A 独立レビュー・確定事項の最終処置:** `HC-61-01`（案A 6章化）・`HC-61-02`（案A＋オーナー限定 `[Squash]`）・`HC-61-03`（`b1` 削除＋`needs_review` 直接公開禁止＆`resolved_human_checks` 分離保持）、および `Stage A SHOULD-1〜3` はすべて今回実装・検証完了（未決事項 0件）。
- **Stage B 最終独立品質レビュー（1回目 `REJECT`）の是正処置:**
  - `MUST-1`（`05_file_format_specification.md` への `## 2.13 DAT-FIL-013` 本文追記）: 是正完了。
  - `MUST-2`（`02_test_report.md` `TRS-ST-047-R01` 確定実測値反映・`PBI-061` `AC-6` チェック更新）: 是正完了（Docker `npm run build` rc=0 / `unittest` 161件 OK / `verify_rtm.py` 0断絶）。
  - `SHOULD-1`（`INT-AUT-146`/`147`・`EXT-CLI-003-IN04` の仕様同期）: 今回対応完了。
  - `SHOULD-2`（`publish_bottom_stack_branch` の `human_checks` 非空時二重防御・`sync_origin_main` `fetch` 失敗時明示停止＋単体テスト追加）: 今回対応完了。
  - `NITS-1`: 今回追記により対応完了。`NITS-2`: 複数行辞書リテラル内キー単位コメントの均一化は軽微体裁のため必要時に別リファクタリング扱い（機能・規約違反なし）。
- **Stage B 最終独立品質レビュー（再審査 1/2・`ROLE-QA`）:** 判定=`PASS`（`MUST=0 / HUMAN-CHECK=0 / SHOULD=0 / NITS=1`）。全7観点通過および `verify_rtm.py` 0断絶確認済みのため、`docs/backlog/done/` へ完了確定移動。
