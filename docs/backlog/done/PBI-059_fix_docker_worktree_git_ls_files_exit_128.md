---
pbi_id: "PBI-059"
title: "Dockerコンテナ＋Git worktree環境での git ls-files exit 128 テスト失敗の解消"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [63]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-ST-025", "TEST-UT-037"]
---

# [PBI-059] Dockerコンテナ＋Git worktree環境での git ls-files exit 128 テスト失敗の解消

> 関連 GitHub Issue: [#63 - fix: Dockerコンテナ＋Git worktree環境で test_runtime_artifacts_excluded_and_git_working_tree_stays_clean が git ls-files exit 128 で失敗する問題の解消](https://github.com/N-Y-Public/marp-slide-mcp/issues/63)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
自動テストを一括実行する際、開発用の作業ツリー（worktree）をそのままコンテナ環境へ取り込んで実行すると、リポジトリ管理情報の参照先がコンテナ外を指しているため、管理情報の照会処理がエラー終了する不具合が報告されている。この影響により、他のテストが正常であっても全体の一括テスト実行が失敗判定となっていた。

### 作業内容
コンテナ環境からリポジトリ管理情報の参照先へ到達できない特殊な作業ツリー構成を判別し、管理情報の照会に失敗した場合でも本来確認すべき除外設定や隔離環境での非汚染検証を継続できるようテストの判定分岐を修正する。一方で、管理情報自体が破損している場合の構成異常といった真の異常は見逃さずエラーとして検知する仕組みを維持する。

### 未対応時の影響・実害
作業ツリーを用いたコンテナ内での一括テスト検証が毎回失敗し、完了条件の機械判定や品質確認の手戻りが発生する。

### 実施による効果
通常の作業環境だけでなく、作業ツリーを用いたコンテナ環境でも一括テストが誤失敗せず完走するようになり、開発および自動検証の信頼性が向上する。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 開発者および 24H365D 自律開発・DoD 自動テストを実行するエージェント（`ROLE-DEV` / `ROLE-QA`）
- **〜したい (I want to):** Git worktree をマウントした Docker コンテナ環境下でも、`TestRuntimeArtifactsGitNonPollutionSystem.test_runtime_artifacts_excluded_and_git_working_tree_stays_clean`（`TEST-ST-025`）が `git ls-files` の終了コード `128` で誤失敗せず完走するようにしたい。
- **なぜなら (So that):** Issue #57（`PBI-052`）の最終品質レビュー `SHOULD-3` として指摘された実行環境依存の不具合を解消し、DoD の一括テスト実行（`unittest discover`）を worktree 環境でも安定通過させるため。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 原因特定と判定分岐の実装**（`tests/test_autonomous_dev_system.py` の `TestRuntimeArtifactsGitNonPollutionSystem.test_runtime_artifacts_excluded_and_git_working_tree_stays_clean`）:
  - `REPO_ROOT` 上で実行する `git -c safe.directory=* ls-files docs/reports/daemon_state.json docs/reports/pr_drafts` について、`.git` がファイル（worktree ポインタ `gitdir:` 形式）であり、かつコンテナ内などから参照先 `gitdir` へ到達不能なため終了コード `128` で失敗する環境を判別する（例: `check=False` で結果を受け取り、到達不能な worktree `.git` 環境に該当する場合のみ `git ls-files` の検証をスキップして `.gitkeep` 実在確認へフォールバックし、それ以外の失敗は `CalledProcessError` として明示的に失敗させる）。
  - 上記フォールバック時も、ステップ1（`.gitignore` ルール検証）、ステップ3（隔離一時 `git init` リポジトリでの1サイクル実行と `git status --porcelain` 非汚染検証）、ステップ4（Q-09 静的検査）は省略せず必ず実行する。
- **2. 設計書・テスト仕様書・テスト成績書・RTM の差分更新**:
  - 既存の要件（`REQ-FNC-013`）・モジュール（`MOD-AUT-001`）・テスト仕様（`TEST-ST-025`）および `docs/03_detail_design/`・`docs/04_test/01_test_specification.md`・`docs/04_test/02_test_report.md`（v1.28.0 §2.1 注記の解消反映）・`docs/05_traceability/01_traceability_matrix.md` を必要箇所のみ差分更新する（方式設計に変更がない場合は `[B2-Arch]chore: N/A ...` で記録）。
  - 到達不能な worktree `.git` 環境でのフォールバック分岐および真の異常時（`CalledProcessError` 送出）の単体検証観点も必要に応じて追加・検証する。

### 2.2 やらないこと (Out of Scope)
- 本番プロダクションコード（`src/`, `scripts/autonomous_daemon.py` 等）の挙動変更。
- `.gitignore` 除外ルールの緩和や、隔離一時 `git init` リポジトリでの非汚染検証（ステップ3）の省略。
- Docker コンテナ側へのホスト親 `.git` ディレクトリの追加マウント要求（`docker-compose.yml` の変更）。

### 2.3 曖昧さ4分類チェック結果
- **【未定義】** `git ls-files` が `returncode != 0` となった場合の許容条件と異常系の切り分け: 「`REPO_ROOT / ".git"` が通常ファイル（`is_file()`）であり、`gitdir:` 先ディレクトリがコンテナ内から存在確認できない（到達不能な worktree 環境）かつ `returncode == 128`」のときのみフォールバックを許可し、それ以外の `returncode != 0` はすべて `CalledProcessError` を送出する仕様として定義する。
- **【多義】** 「到達不能な worktree `.git` 環境」の判定基準: `.git` ファイル内の `gitdir:` プレフィックス行からパスを抽出し、相対パスの場合は `REPO_ROOT` 基準で解決した上で存在確認（`not resolved_gitdir.exists()`）を行うことで機械的に判定可能とする（`gitdir:` プレフィックス不在時はフォールバック対象外とし、`CalledProcessError` を送出する）。
- **【暗黙】** フォールバック時でも `docs/reports/pr_drafts/.gitkeep` が実在することの確認、および一時 `git init` リポジトリでの `git status --porcelain` 検証は維持される。
- **【矛盾】** 既存の通常クローン環境・CI環境での `git ls-files` 検証とは矛盾しない（`is_file()` でない通常 `.git` ディレクトリや、`gitdir` 到達可能な worktree 環境では従来どおり `git ls-files` が実行・検証される）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 通常クローン環境または `gitdir` へ到達可能な環境上の `REPO_ROOT`, When `TestRuntimeArtifactsGitNonPollutionSystem.test_runtime_artifacts_excluded_and_git_working_tree_stays_clean` を実行する, Then `git ls-files` が終了コード `0` で成功し、`daemon_state.json` と `PR_issue_*.md` が未追跡・`docs/reports/pr_drafts/.gitkeep` が追跡済みであることが検証されて合格すること。
- [x] **AC-2:** Given Git worktree の `.git` ファイルがコンテナ内から到達不能な `gitdir` を指している Docker コンテナ環境, When `docker compose run --rm app python3 -m unittest discover -s tests -p "test_*.py" -v`（または対象テスト）を実行する, Then `git ls-files` の終了コード `128` によってテストが誤失敗せず、`.gitignore` 検査・`.gitkeep` 実在確認・隔離一時 Git リポジトリでの1サイクル実行後 `git status --porcelain` 非汚染検証・Q-09 静的検査がすべて実行されて `OK`（終了コード `0`）となること。
- [x] **AC-3:** Given 到達不能な worktree `.git` 環境ではないにもかかわらず `git ls-files` が非ゼロ終了コード（例: `128` や `1`）を返す異常状態, When 判定処理を実行する, Then エラーをサイレントに無視せず `subprocess.CalledProcessError` を送出して失敗を検知できること。
- [x] **AC-4:** Given 修正後のテストコードおよび設計書差分一式, When Docker コンテナ内で `verify_rtm.py` および Q-09 チェックを実行する, Then `verify_rtm.py` が終了コード `0` で合格し、変更対象ファイルにホスト絶対パス・PII・ハングル文字が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `MOD-AUT-001`, `TEST-ST-025`（`docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`）
- **DB/外部IF変更の有無:** なし（テストコードおよび設計・テストドキュメント差分のみ）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC09` のテスト仕様整合）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`（`docs/03_detail_design/01_software_structure_design.md` v1.22.0）
- **追加・更新したテストID:** `TEST-ST-025`（総合テスト仕様差分更新・Docker worktree 検証合格）、`TEST-UT-037`（単体テスト仕様新規追加・Docker 検証合格）
