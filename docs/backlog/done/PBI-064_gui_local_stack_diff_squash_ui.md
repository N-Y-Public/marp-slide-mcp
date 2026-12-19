---
pbi_id: "PBI-064"
title: "24H365D監視GUI（カンバン・日報ドロワー）でのローカルスタック可視化・Diff確認および下から順Squash反映UI"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [61]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-005", "REQ-NFR-009"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-051", "TEST-ST-052", "TEST-IT-038", "TEST-IT-039", "TEST-UT-046", "TEST-UT-047"]
---

# [PBI-064] 24H365D監視GUI（カンバン・日報ドロワー）でのローカルスタック可視化・Diff確認および下から順Squash反映UI

> 関連 GitHub Issue: [#61 - feat: 24H365D監視GUI（カンバン・日報ドロワー）でのローカルスタック可視化・Diff確認および下から順Squash反映UI](https://github.com/N-Y-Public/marp-slide-mcp/issues/61)（Depends on #59 / PBI-061 完了済み, #60 / PBI-062 完了済み）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- これまでの整備により、自動開発で完成した複数の成果物を手元の端末内で下から順番に積み上げて管理し、一番下の段から本流へ取り込んで公開する仕組みと、その待機一覧を定時日報へ出力する仕組みが整いました。
- しかし、常時表示している監視画面の完了欄では、まだ本流へ公開していない手元待機中の成果物が積み上げ順や親子関係ごとに分かりやすく表示されていません。
- また、メンテナーが日報画面を開いたまま各成果物の変更内容・最終独立審査の結果・確認依頼事項・完了報告案をその場で確認し、一番下の段を本流へ公開したり不要な作業枝を差し戻し・再整列したりする操作画面が備わっていません。

### 作業内容
- 監視画面の裏側の仕組みを拡張し、積み上げ待機中の成果物一覧、変更差分の要約とマスク済み差分明細、完了報告案のプレビューを取得できるようにするとともに、最下段だけの本流公開、確認事項の承認解消、差し戻しや破棄、手動再整列を行う安全な操作窓口を追加します。
- 常時監視カンバンの完了欄において、手元の公開待機列を第1層から上位層への積み上げ順序と依存関係がひと目で分かる形で表示し、選択すると詳細確認画面をすぐ開けるようにします。
- 日報確認用のスライド画面に「下から順マージキュー」を設け、各層の差分プレビュー、独立審査の4区分結果、確認依頼事項、完了報告プレビューを確認した上で、第1層に対してのみ確認ダイアログ付きの本流反映ボタンを有効化し、第2層以降は順序逆転を防ぐためロック表示にします。実行結果はリアルタイム更新で画面へ即時反映します。

### 未対応時の影響・実害
- メンテナーが監視画面と日報画面を見ていても、手元の端末で待機中の成果物の積み上げ順や変更中身をその場で確認できず、別途端末操作に切り替えて差分確認や公開コマンドを実行する手間が残ります。
- 最下段以外の作業枝を誤って先に公開してしまうリスクや、公開後の後続作業枝の付け替え結果を画面上で即座に把握できない運用上の不便が継続します。

### 実施による効果
- 監視画面の完了欄と日報画面だけで、手元待機中の成果物の順序・変更内容・審査結果・確認事項を一貫して確認し、安全な確認手順のもとでワンクリック反映や差し戻し・再整列を完結できます。
- 最下段以外の公開ロックと事前アカウント検証により、順序逆転や誤公開を防ぎながらメンテナーの確認負荷と運用ミスを大幅に削減できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D運用監視GUI（`SCR-008` / `SCR-009`）を常時表示し、日報ドロワーから直接ローカルスタック成果物をレビューして下から順に `main` へ反映したいリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):**
  1. `SCR-008` カンバンの「完了・PR」列でローカルスタック（`Layer 1` → `Layer 2` → `Layer 3`）の階層順・親子依存チェーンを直感的に把握したい
  2. `SCR-009` 日報ドロワー内の「下から順マージキュー」で、各層のローカル差分（`git diff` マスク済み）、Stage B 最終独立レビュー4区分結果、`HUMAN-CHECK` 確認・解消操作、および Issue 完了コメントプレビューをそのまま閲覧したい
  3. 最下層（`Layer 1`）に対してのみ確認ダイアログ付きで「承認して `main` へ Squash 反映（完了コメント投稿＋上位自動Restack）」を実行し、あわせて差し戻し/破棄（Drop）や手動 Restack を安全に実行して SSE でリアルタイム反映させたい
- **なぜなら (So that):** GitHub 上の Open PR を使わないローカル積み上げ運用においても、ターミナル手作業へ切り替えることなく、順序逆転ロックと事前アカウント検証・PIIマスクを保ったまま1クリックで安全にレビュー・連続公開・再整列を完結させるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **GUIバックエンドAPI拡張（`scripts/autonomous_gui_server.py`）**:
   - **スナップショット拡張（`GET /api/v1/overview` / `build_dashboard_snapshot`）**:
     - `local_stack[]` を統合し、各層に `stack_index`（0始まり）・`layer_number`（1始まり）・`issue_number`・`pbi_id`・`base_branch` ← `head_branch`・`base_sha`・`head_sha`・`status`（`ready_to_publish` / `waiting_parent` / `needs_review` / `conflict`）・`publishable`（最下層 `stack_index == 0` かつ `base_branch == "main"` かつ `status == "ready_to_publish"` かつ未解消 `human_checks` 0件のときのみ `true`）・`diff_stat`（変更ファイル数 / `+追加 -削除`、取得不能時フォールバック）・`stage_b_review_summary`（判定および `must_count` / `human_check_count` / `should_count` / `nits_count`）・`human_checks`・`resolved_human_checks`・`created_at_jst` を返却する（`sanitize_payload` 適用済み）。
     - 選択中リポジトリの公開履歴要約（`published_stack_history` 直近件数）またはコンフリクト・`needs_review` 状態の有無を必要に応じて公開する。
   - **ローカルDiff・変更ファイル・完了コメントプレビュー取得API（`GET /api/v1/stack/{issue_number}/diff`）**:
     - 既存APIの認証・検証境界（Origin検証・Bearerトークン認証・`issue_number` 正整数検証）を適用する。
     - `local_stack[]` 上に該当 `issue_number` が存在しない場合は HTTP 404 `[ERR-NOT-002]` を返却する。
     - `git diff --numstat <base>..<head>`（`shell=False`・引数検証付き）により変更ファイル一覧（最大 `200` ファイル、超過時 `files_truncated: true`）と集計統計を取得し、`git diff <base>..<head>`（最大 `200 KB` / `2,000` 行上限、超過時 `diff_truncated: true`、バイナリファイルは本文除外）を取得する。すべてのファイルパス・差分本文・メタデータに対して `mask_sensitive_text()`（ホスト固有絶対パス・秘密トークン・PIIマスク）を適用する。
     - `.git` 不在または参照不能時は例外クラッシュさせず `diff_available: false`（`diff_stat: "取得不可"`、理由メッセージ）を HTTP 200 で返却し、同一レスポンス内の Stage B 独立レビュー要約・`HUMAN-CHECK` 情報・`tpl_95_issue_completion_comment.md` 準拠の Issue 完了コメントプレビュー（作業ツリーを汚染しない生成結果）は引き続き閲覧可能にする。
   - **最下層Squash公開・レビュー解消・差し戻し/破棄・手動Restack操作API**:
     - **最下層公開API（`POST /api/v1/stack/publish-bottom`）**:
       - リクエストで `issue_number`（または `head_branch`）および `confirmed: true` を受け取り、`confirmed` が `true` でない場合は HTTP 400 `[ERR-VAL-006]` で拒否する。
       - API層でも `local_stack[0]`（`stack_index == 0` かつ `base_branch == "main"` かつ `status == "ready_to_publish"` かつ未解消 `human_checks` 0件、さらに指定 `issue_number`/`head_branch` との一致）を厳格検証し、最下層以外または公開不可状態へのリクエストは迂回フラグなしで HTTP 400 `[ERR-VAL-006]` で確実に拒否する。
       - 内部で PBI-061 の `publish_bottom_stack_branch()`（オーナー限定事前アカウント検証ゲート `verify_github_identity_gate`、公開前安全スキャン、ローカル Squash Merge → `git push origin main` → Issue 完了コメント自動投稿・クローズ保証 → 上位自動 Restack）を呼び出し、状態保存後に `notify_sse_subscribers()` で SSE 即時通知し、実行結果（`published_sha`, `comment_posted`, `issue_closed`, `restack_result`, `local_stack`, `stack_head_branch`）を HTTP 200 で返却する（環境/競合/認証失敗時は構造化エラー JSON `[ERR-ENV-005]` / `[ERR-VAL-006]` / `[ERR-VAL-007]` を返却しプロセスを落とさない）。
     - **`HUMAN-CHECK` 解消API（`POST /api/v1/stack/{issue_number}/resolve-review`）**:
       - 対象エントリの未解消 `human_checks`（任意で `hc_ids` 指定可）を `resolve_stacked_branch_human_checks()` で `resolved_human_checks` 履歴へ分離退避し、残存未解消 0 件かつ最下層であれば `status` を `"ready_to_publish"`（2層目以降は `"waiting_parent"`）へ遷移させて原子的保存・SSE通知する。
     - **差し戻し / 破棄API（`POST /api/v1/stack/{issue_number}/drop`）**:
       - `confirmed: true` を必須とし、PBI-061 の `drop_and_restack_branch()` を呼び出して `local_stack[]` から除外し（既定 `delete_branch: false` で `escalated_stack_branches` へ隔離退避、明示 `delete_branch: true` 時のみローカル削除）、後続ブランチを自動 Restack して保存・SSE通知する（競合時は `CONFLICT` 状態として安全停止結果を返却）。差し戻し理由（`reason`）および任意の `mark_rejected: true` 指定時は関連メタデータへ記録可能にする。
     - **手動Restack API（`POST /api/v1/stack/restack`）**:
       - `restack_upper_stack_branches()` を呼び出して現在の `local_stack[]` を `main` 基準で先頭から連鎖リベース（または任意 `start_index` 検証付き）し、結果（`RESTACKED` / `CONFLICT` / `EMPTY`）を保存・SSE通知する。
     - **並行操作排他制御**: 同一 GUI サーバープロセス内で `publish-bottom` / `drop` / `restack` / `resolve-review` 等の状態変更・Git 操作が同時に走らないようロック（競合時は HTTP 409 `[ERR-VAL-007]`）を設ける。
2. **コックピットカンバン（`SCR-008`）の拡張（`gui/index.html`, `gui/app.js`, `gui/styles.css`）**:
   - `done_pr`（「完了・PR」）列上部に、ローカルスタック存在時の階層ビュー（「ローカル承認待ちスタック」セクション）を追加し、`Layer 1`（最下層）→ `Layer 2` → `Layer 3` の順に依存チェーンバッジ（例: `Layer 1 · main ← #59`、`Layer 2 · #59 ← #60`）、状態バッジ（`READY TO SQUASH` / `Layer 1 反映待ち` / `要確認 (HUMAN-CHECK)` / `CONFLICT`）、変更規模（`diff_stat`）を簡潔に表示する。
   - スタックカードをクリックすると `SCR-009` 日報ドロワーが開き、該当 Issue の層が自動選択・表示される導線を実装する。
3. **日報ドロワー（`SCR-009`）での「下から順マージキュー」UI実装（`gui/index.html`, `gui/app.js`, `gui/styles.css`）**:
   - ドロワー内に日報本文と連動する「下から順マージキュー（ローカルスタック承認・反映）」パネルを組み込み、`local_stack[]` を `Layer 1` から順に一覧表示する（空スタック時は待機中なしの中立メッセージを表示）。
   - 選択中の層に対して以下の4タブまたは整理されたサブセクションで閲覧・操作可能にする：
     1. **ローカル Diff プレビュー**: 変更ファイル一覧（`+追加 / -削除`）およびマスク済み統合 Diff 表示（`diff_truncated` / `diff_available: false` の注記含む）。
     2. **Stage B 独立レビュー4区分結果**: 判定（`PASS` 等）と `MUST` / `HUMAN-CHECK` / `SHOULD` / `NITS` 件数・要約を表示。
     3. **`HUMAN-CHECK` 確認・解消欄**: 未解消の4点セット（論点・選択肢・AI推奨案と理由・未決定時の影響）を表示し、「確認して承認解消」操作を実行可能にする。解消済み項目は履歴として区別表示する。
     4. **Issue 完了コメントプレビュー**: `tpl_95_issue_completion_comment.md` 準拠の投稿予定コメントプレビューを表示。
   - **順序ロック＆安全確認操作**:
     - `Layer 1`（かつ `publishable === true`）にのみ「承認して main へ Squash 反映（完了コメント投稿＋自動Restack）」ボタンを有効化し、クリック時は対象 Issue・ブランチ・`main` 公開影響を明示した確認ダイアログを経由して `POST /api/v1/stack/publish-bottom` を実行する。
     - `Layer 2` 以降は同ボタンを無効化し、「Layer 1 反映待ち（ロック中）」バッジを表示する（`needs_review` 時は「HUMAN-CHECK 解消待ち」、`conflict` 時は「競合解消待ち」を表示）。
     - 各層に「差し戻し / 隔離（Drop）」ボタン（確認ダイアログ＋任意のローカル削除チェック付き）およびキュー全体の「手動 Restack」ボタンを備え、成功・競合停止時はフィードバック表示と SSE 自動再描画によりカンバンおよびキュー状態をリアルタイム更新する。

### 2.2 やらないこと (Out of Scope)
- 24H365D自律デーモン（`run-daemon` / `execute_master_daemon_cycle`）による無承認での自動 `git push` や自動 Issue クローズ（公開はメンテナーが GUI または CLI から明示実行した操作に限定する）。
- GitHub 上の Open PR に対する直接のマージ・編集UIの追加。
- ブラウザ上でのインタラクティブ `git rebase --continue` や 3-way コンフリクト手動マージエディタ機能の実装（競合検知時は `git rebase --abort` で原状復帰し GUI 上に `CONFLICT` 通知を表示するに留める）。
- 新規 PyPI / NPM 外部パッケージの追加（Python 標準ライブラリおよび既存の Web SPA 資産 HTML/CSS/Vanilla JS のみで実装する）。

### 2.3 曖昧さ4分類チェック結果
- **【多義】** 1. Issue #61 のエンドポイント例示（`GET /api/stack/{issue_number}/diff`, `POST /api/stack/publish-bottom`）と既存 GUI サーバーの `/api/v1/...` 体系（`EXT-AUT-001`〜`006`）の整合方針。→ Stage A 独立レビューで `HUMAN-CHECK`（`HC-64-01`）として人間確認へ提示する。
- **【未定義】** 2. 「差し戻し / 破棄（Drop）」操作時のローカルブランチ削除有無（既定で `escalated_stack_branches` 隔離退避のみとするか、ローカルブランチを即削除するか）および UI 上の選択肢設計。→ Stage A 独立レビューで `HUMAN-CHECK`（`HC-64-02`）として人間確認へ提示する。
- **【未定義】** 3. `SCR-008` カンバン「完了・PR」列におけるローカルスタックカードの配置方針（列上部に専用スタック階層グループを設けるか、既存 Issue カードと混在させるか）および `SCR-009` ドロワー内でのキュー配置（タブ切替か上下分割か）。→ Stage A 独立レビューで `HUMAN-CHECK`（`HC-64-03`）として人間確認へ提示する。
- **【未定義】** 4. ローカル Diff 取得のサイズ上限（最大ファイル数・最大バイト数/行数）および `.git` / ブランチ不在時のレスポンス仕様。→ 最大 `200` ファイル・`200 KB`（`2,000` 行）上限、超過時は `truncated: true` で安全省略、参照不能時は `diff_available: false` の HTTP 200 フォールバック（該当 Issue 自体が `local_stack[]` に無い場合は HTTP 404 `[ERR-NOT-002]`）として仕様を固定する。
- **【暗黙】** 5. GUI から `publish-bottom` / `drop` / `restack` を同時連打または並行呼び出しした場合の Git 操作競合防止、およびローカル完了コメントプレビュー生成による作業ツリー非汚染。→ API 層排他ロック（競合時 HTTP 409 `[ERR-VAL-007]`）および作業ツリー非汚染プレビュー生成を設計要件に含める。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD・NITS 決定記録）
> Stage A 独立レビュー（`ROLE-ARCH`）およびメンテナー確認の結果、以下のとおり決定し Stage B 着手が承認された。未決の `HUMAN-CHECK` は 0 件。

- **`HC-64-01`（案A 採用確定）**: 新規ローカルスタック API の URL プレフィックスは既存の `EXT-AUT-001`〜`006` と統一した `/api/v1/stack/...`（`GET /api/v1/stack/{issue_number}/diff`, `POST /api/v1/stack/publish-bottom`, `POST /api/v1/stack/{issue_number}/resolve-review`, `POST /api/v1/stack/{issue_number}/drop`, `POST /api/v1/stack/restack`）のみを公開する。
- **`HC-64-02`（案A 採用確定）**: `SCR-009` からの「差し戻し / 破棄（Drop）」操作時は既定 `delete_branch: false`（`escalated_stack_branches` への隔離退避のみ）とし、UI 上の明示チェックボックスをオンにした場合のみ `delete_branch: true` によるローカルブランチ削除を許可する（任意で `mark_rejected: true` 記録可）。
- **`HC-64-03`（案A 採用確定）**: `SCR-008`「完了・PR」列（`#lane-cards-done_pr`）最上部に専用「ローカル承認待ちスタック」階層グループを設け、`SCR-009` 内ではレポート本文・返答と「下から順マージキュー（4タブ: Diff / Stage B 4区分 / HUMAN-CHECK / 完了コメントプレビュー）」を切替／整理表示する。
- **`SHOULD-1`・`SHOULD-2`・`SHOULD-3`・`NITS-1`（全件今回対応確定）**:
  - `SHOULD-1`: `scripts/autonomous_gui_server.py` の例外写像を拡張し、`[ERR-ENV-005]` / `[ERR-VAL-005]` を正しいエラーコード・HTTPステータスへ伝播させる。
  - `SHOULD-2`: `generate_issue_completion_comment_file()` から作業ツリーへファイル出力しない純粋文字列プレビュー生成ヘルパーを分離し、`git diff` 参照引数への先頭 `-` オプション注入防止検証を実装する。
  - `SHOULD-3`: `GET` リクエストの Origin 検証挙動（ヘッダ省略時許可・付与時検査）およびマルチリポジトリ時の `local_stack[]` 解決範囲（プライマリリポジトリ設定・選択フィルタとの整合）を詳細設計で明文化する。
  - `NITS-1`: Frontmatter の `related_req_ids` へ `REQ-NFR-009` を併記し、§4 へ `PRG-AUT-003` / `PRG-AUT-006` を明記する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `daemon_state.json` の `local_stack[]` に複数層（例: `Layer 1` が `ready_to_publish`、`Layer 2` が `waiting_parent` または `needs_review`）が存在する状態, When `GET /api/v1/overview`（`build_dashboard_snapshot`）を呼び出したとき, Then レスポンス JSON に `local_stack[]` が層順（`stack_index` 昇順）で含まれ、各要素に `layer_number`・`issue_number`・`pbi_id`・`base_branch`・`head_branch`・`status`・`publishable`・`diff_stat`・`stage_b_review_summary`・`human_checks` がホスト固有絶対パス・PIIマスク済みで格納され、`publishable` は最下層かつ `ready_to_publish` かつ未解消 `human_checks` 0件の要素のみ `true` となること。
- [x] **AC-2:** Given `local_stack[]` に登録されたローカルブランチ（ホストパスまたは秘密トークン模倣文字列を含む差分、あるいは200KB超の差分、または参照不能な非Git状態を含む）が存在する状態, When 有効な Origin・Bearer 認証で `GET /api/v1/stack/{issue_number}/diff` を呼び出したとき, Then 登録済み Issue に対して HTTP 200 で変更ファイル一覧・マスク済み差分（超過時は `diff_truncated: true`）・Stage B 独立レビュー4区分結果・`HUMAN-CHECK` 一覧・`tpl_95_issue_completion_comment.md` 準拠の完了コメントプレビューが返却され、未登録 Issue 指定時は HTTP 404（`ERR-NOT-002`）、認証/Origin 不正時は HTTP 401/403 が返却されること。
- [x] **AC-3:** Given `local_stack[]` に2層以上（`Layer 1`, `Layer 2`）が存在する状態, When `POST /api/v1/stack/publish-bottom` に対して `confirmed` 未指定、`Layer 2` 指定、または `needs_review` / `conflict` 状態の `Layer 1` を指定して送信したとき, Then HTTP 400（`ERR-VAL-006`）で確実に拒否され、`publish_bottom_stack_branch` による `git push origin main` および GitHub API 書き込みが 0 回で状態ファイルが変更されないこと。
- [x] **AC-4:** Given `local_stack[0]` が `ready_to_publish` であり事前アカウント検証ゲート（`verify_github_identity_gate`）を通過する状態, When `confirmed: true` で `POST /api/v1/stack/publish-bottom` を実行したとき, Then PBI-061 の公開エンジン経由でローカル Squash Merge・`origin/main` Push・Issue 完了コメント投稿・上位 `Layer 2` の自動 Restack が実行されて HTTP 200 が返却され、`local_stack[]` 更新および SSE 更新通知が発火すること（また `POST /api/v1/stack/{issue_number}/resolve-review`、`POST /api/v1/stack/{issue_number}/drop`、`POST /api/v1/stack/restack` が正常・競合停止・排他競合 HTTP 409 を正しく処理すること）。
- [x] **AC-5:** Given GUI 画面（`SCR-008` および `SCR-009`）で `local_stack[]` に `Layer 1`（`ready_to_publish`）と `Layer 2`（`waiting_parent`）が存在するスナップショットを読み込んだ状態, When `SCR-008` の「完了・PR」列および `SCR-009` の「下から順マージキュー」を表示したとき, Then `SCR-008` に `Layer 1` → `Layer 2` の順序と依存関係が表示されてクリックで `SCR-009` の該当層が開き、`SCR-009` 上でローカル Diff・Stage B レビュー4区分・`HUMAN-CHECK` 解消操作・完了コメントプレビューが閲覧でき、さらに `Layer 1` のみ確認ダイアログ付き公開ボタンが有効で `Layer 2` は「Layer 1 反映待ち（ロック中）」としてボタン無効化されること。
- [x] **AC-6:** Given PBI-064 の設計図書差分・全行直上平易コメント規則準拠実装・単体/結合/総合テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格し、全変更ファイルにホスト絶対パス・PII・ハングル文字が 0 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-NFR-005`, `REQ-NFR-009`）
  - 基本設計: `docs/02_basic_design/02_functional_specification.md`（`FNC-013`, `FNC-014`）, `03_external_interface_specification.md`（新規 `EXT-AUT-007` 等、`ERR-VAL-005` / `ERR-VAL-006` / `ERR-VAL-007` / `ERR-NOT-002` / `ERR-ENV-005` / `ERR-SYS-999`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`（`MOD-AUT-001` / `MOD-AUT-002` / `PRG-AUT-003` / `PRG-AUT-004` / `PRG-AUT-006`）, `06_data_structure_specification.md`（`DAT-TYP-012` / `DAT-TYP-025` / 新規スタックDiff・操作DTO）, `07_screen_specification.md`（`SCR-008`, `SCR-009`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
  - 実装対象: `scripts/autonomous_gui_server.py`, `gui/index.html`, `gui/app.js`, `gui/styles.css`（必要に応じ `scripts/autonomous_daemon.py` のプレビュー非汚染ヘルパー共用）
- **DB/外部IF変更の有無:** GUIサーバー REST API へのローカルスタック Diff 照会・公開・レビュー解消・破棄・Restack エンドポイント追加、および `GET /api/v1/overview` スナップショットへの `local_stack[]` 統合。MCP ツール・Marp テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013` (`REQ-FNC-013-AC30`), `REQ-FNC-014` (`REQ-FNC-014-AC20`), `REQ-NFR-005`, `REQ-NFR-009`（`[B1-Req]` で確定）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` (`PRG-AUT-003`, `FN-AUT-147`, `FN-AUT-179`, `INT-AUT-179`), `MOD-AUT-002` (`PRG-AUT-004`, `PRG-AUT-006`, `FN-AUT-008`, `FN-AUT-010`, `FN-AUT-071`, `FN-AUT-074`, `FN-AUT-180`〜`FN-AUT-184`, `INT-AUT-180`〜`INT-AUT-184`, `DAT-TYP-012-F10`, `DAT-TYP-026`, `DAT-TYP-027`, `SCR-008-C08`, `SCR-009-C07`, `EXT-AUT-007`)
- **追加・更新したテストID:** `TEST-ST-051`, `TEST-ST-052`（`[B1-Req]`/`[B2-Arch]` 策定）、`TEST-IT-038`, `TEST-IT-039`（`[B2-Arch]` 同時編集）、`TEST-UT-046`, `TEST-UT-047`（`[B3-Detail]` 同時編集）
- **Stage B 独立レビュー指摘仕分け記録:**
  - `ROLE-QA` 独立セッション品質レビュー（`tpl_94` 7観点＋4区分）: Attempt 1 `REJECT`（`MUST-1`〜`3`, `SHOULD-1`〜`3`, `NITS-1`〜`2`）→ コミット `9b09607` で是正後 Attempt 2 `PASS`（`MUST: 0件`, `HUMAN-CHECK: 0件`、残存 `NITS-1` の `04_test/01_test_specification.md` Frontmatter版数 `1.56.0` も最終同期済み）。
  - `SHOULD-1`（デコード済み `req_path` での GET Origin 検査）・`SHOULD-2`（`hc_ids` 非リスト型拒否・200件超過時全 `numstat` 合算）・`NITS-1`〜`2` は本 PBI で全件是正済み。
  - `SHOULD-3`（マルチリポジトリ同時 `local_stacked` 運用時の `repo_id` クエリによる `local_stack[]` ルーティング拡張）は現状単一プライマリ運用範囲外のため次期バックログ（新規PBI/Issue）へ切り出しとする。
- **DoD最終検証（Dockerコンテナ内）:** `npm run build` (`Exit 0`), `python3 -m unittest discover -s tests -p "test_*.py"`, `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` (`RESULT: PASS`, 断絶0件) 全件合格済み。
