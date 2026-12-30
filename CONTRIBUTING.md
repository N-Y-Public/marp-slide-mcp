# marp-slide-mcp コントリビューションガイド (Contributing Guidelines)

`marp-slide-mcp` プロジェクトへの関心と貢献をご検討いただき、誠にありがとうございます！
本プロジェクトはオープンソースソフトウェア（OSS）として公開されており、外部コントリビューター（人間）および自律AIエージェント（Antigravity, Cursor, Claude等）による開発参加を歓迎しています。

本ガイドラインは、すべてのコントリビューターが円滑・安全に開発へ参加し、高品質なコードとドキュメントを維持するための運用ルールを定めたものです。

---

## 1. 開発環境の絶対原則（Docker環境のみ）

> [!IMPORTANT]
> **ホストマシン上で直接ビルドやテストコマンドを実行しないでください。**
> 依存関係のインストール、TypeScriptのビルド、Marp変換、テスト、および検証スクリプトは、すべて Docker コンテナ内で実行します。

### 基本コマンド一覧
```bash
# 依存関係のインストール
docker compose run --rm app npm install

# TypeScript のビルド (型チェック・コンパイル)
docker compose run --rm app npm run build

# スライド PDF エクスポート検証
docker compose run --rm app npm run build:pdf

# スライド PPTX エクスポート検証
docker compose run --rm app npm run build:pptx

# 要件追跡性 (RTM) の自動監査
docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py
```
※ Windows PowerShell では `.\dev.ps1 run <command>`、Linux/macOS では `./dev.sh run <command>` もご利用いただけます。

### マルチアーキテクチャ運用・依存更新時の注意事項

- **環境別 `npm ci` の徹底**: `x86_64` と `ARM64` の間で `node_modules/` や取得済みブラウザを持ち込まず、アーキテクチャごとにクリーンな状態から `docker compose run --rm app npm ci` を再実行してください。
- **ベースイメージのマルチアーキ維持**: `.devcontainer/Dockerfile`（`mcr.microsoft.com/devcontainers/javascript-node:1-22-bookworm`）および `docker-compose.yml`（`ghcr.io/github/github-mcp-server:latest`）は `linux/amd64`・`linux/arm64` 両対応タグを維持し、単一アーキテクチャ専用タグやダイジェストへの誤固定を禁止します。
- **依存更新時の手動再検証チェックリスト**: `.github/workflows/ci-multiarch.yml` に加え、依存パッケージやベースイメージ更新時は以下 8 項目を確認してください（Linux ARM64 実測記録は `PBI-091` で追跡）。
  1. `docker compose build app`
  2. クリーン状態での `docker compose run --rm app npm ci`
  3. `docker compose run --rm app npm run build`
  4. `npm run test:toc-wrap`・`npm run test:cover-overflow`・`npm run test:element-sizing`・`npm run test:pptx-export`・`npm run test:path-traversal` および既存関連テスト 4 件
  5. `npm run build:pdf`（日本語フォント描画確認）および `npm run build:pptx`
  6. `verify_rtm.py` および `python3 -m unittest discover -s tests -p "test_*.py"`
  7. `serve-gui`（`GET /healthz`, `/api/v1/daemon/status`, `/api/v1/overview` HTTP `200`）および `scripts/autonomous_daemon.py --simulate-workers --once --no-github-fetch --no-sync-origin-main`
  8. `github-mcp` イメージのマルチアーキテクチャマニフェスト確認および起動確認

---

## 2. ブランチ運用および命名規則

すべての作業は、該当する GitHub Issue（および PBI）と紐付けたトピックブランチを作成して実施してください。

### ブランチ命名フォーマット
```text
{作業種別}/{各自のGitHubアカウント名またはAI名}/issue-{issue番号}/{作業説明ケバブケース}
```

- **作業種別 (`type`)**: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
- **アカウントまたはAI名**: あなたの GitHub ユーザー名（または作業を担当するAIエージェント名）
- **issue番号**: 関連する GitHub Issue の番号
- **作業説明**: ハイフン区切りの英語小文字（ケバブケース）

### 命名例
- 外部開発者（Aliceさん）による機能追加:
  `feat/alice/issue-2/github-standard-templates`
- 外部開発者（Bobさん）によるバグ修正:
  `fix/bob/issue-15/two-column-layout-overlap`
- メンテナー環境（Antigravity 2.0）による作業:
  `feat/antigravity-2.0/issue-2/github-standard-templates`

### 2.1 Worktree ディレクトリ命名規則
Gitの仕様上、ブランチ名に含まれるスラッシュ（`/`）はローカルファイルシステム上でパス区切り文字として解釈されます。Git Worktreeを明示的に作成・配置する際は、スラッシュをアンダースコア（`_`）に置換したファイルシステム安全な名称を使用してください：
```text
{作業種別}_{各自のGitHubアカウント名またはAI名}_issue-{issue番号}_{作業説明ケバブケース}
```
例: `fix_antigravity-2.0_issue-8_worktree-branch-naming-compliance`

### 2.2 Google Antigravity 2.0 Worktree連携とブランチ自動是正
Google Antigravity 2.0 で「Worktree」を選択して新しいセッションを開始した場合、初期プロンプトから簡易スラッグ（`resolve_issue_eight` 等のフラットなsnake_case）が一時的に自動採番されます。
本リポジトリで動作する自律AIエージェントは、**タスク開始時プロトコル（Task Initiation Protocol）** に従い、セッション開始時に現在のブランチ名を自動検査し、リポジトリ規約に合致する正式ブランチ名（例: `fix/antigravity-2.0/issue-8/worktree-branch-naming-compliance`）へと `git branch -m` で即座に是正して作業を進めます。

---

## 3. コミット作法・著作権・プライバシー保護

### 3.1 コミット Author と著作権の尊重
- **各自のアカウントでコミットしてください**:
  - コミットの著作権およびコントリビューターとしてのクレジットは、作業を行った各コントリビューター自身に正しく帰属します。
  - 特定のアカウント名（メンテナーのアカウント等）を強制することは一切ありません。
- **GitHub noreply メールの利用推奨（プライバシー保護）**:
  - 個人・私用のメールアドレスを公開Git履歴に残したくない場合は、GitHubが提供するプライベートメール（`<id>+<username>@users.noreply.github.com`）の設定を推奨します：
    ```bash
    git config user.name "Your GitHub Username"
    git config user.email "ID+Username@users.noreply.github.com"
    ```

### 3.2 セキュリティ・ホスト絶対パスの完全排除
- **ホスト環境固有の絶対パス混入禁止**:
  - ログ、ドキュメント、テストエビデンス、コードコメントに `/home/...` や `C:\path\to\...` などのローカル絶対パスを含めないでください。リポジトリルートからの相対パス（`./docs/...`）や `<repo>` プレースホルダーを使用してください。
- **機密情報の排除**:
  - APIキー、トークン（PAT）、パスワード、秘密鍵、`.env` ファイルを絶対にコミットしないでください。

### 3.3 AIエージェント利用時の安全装置（Pre-Execution Identity Gate）
本リポジトリでは、Antigravity（`.agents/plugins/marp-slide-mcp-tools/`）および Claude Code（`.mcp.json`）の双方が `docker compose run --rm -T github-mcp` 経由で GitHub MCP を起動する構成を備えています。自律AIエージェント（Antigravity, Cursor, Claude等）にGitHub操作を行わせる場合、エージェントは外部書き込み前に必ず `get_me` で認証アカウントを検証します。
- **各自環境での設定**:
  外部コントリビューターが開発を行う場合は、環境変数 `EXPECTED_GITHUB_LOGIN`（および任意で `EXPECTED_GITHUB_ID`）にご自身のGitHubユーザー名を設定してください。
  ```bash
  # Windows (PowerShell)
  [Environment]::SetEnvironmentVariable('EXPECTED_GITHUB_LOGIN', 'your-github-username', 'User')

  # Linux / macOS (bash / zsh)
  export EXPECTED_GITHUB_LOGIN="your-github-username"
  ```
- **未設定時の挙動**: 未指定時はメンテナーデフォルト（`N-Y-Public`）として照合されるため、外部開発者環境では外部書き込み操作が安全に遮断（ABORT）されます。

### 3.4 コミットタイミング・コミットメッセージ規約と Git フック設定
生成AI（Antigravity, Claude Code 等）を用いて保守作業を行う場合は、作業工程ごとの追跡性を維持するため、以下の7区分コミットタイミングおよびコミットメッセージ規格を適用します。

- **コミットタイミング（7区分・1フェーズ1コミット）**:
  - `[A-Plan]`（Stage A→Bゲート到達時）、`[B1-Req]`（要件定義差分）、`[B2-Arch]`（方式設計差分）、`[B3-Detail]`（詳細設計差分）、`[B4-Impl]`（実装・ビルド検証）、`[B5-Test]`（テスト作成・実行）、`[B6-RTM]`（RTM更新・完了）
- **コミットメッセージ書式**:
  - 通常時: `[{タイミング記号}]{性質記号}: {コミット概要日本語}`（性質記号: `feat` / `fix` / `docs` / `refactor` / `test` / `chore`、`]` 直後に空白なし）
  - 例: `[B4-Impl]feat: commit-msgフックおよびガバナンス文書へ7区分コミット規格を実装`
  - 変更なし時: `[{タイミング記号}]chore: N/A {変更がない理由の説明}`（`git commit --allow-empty` で空コミットを作成）
  - 例: `[B2-Arch]chore: N/A 変更対象外のため方式設計の更新なし`
- **Git フックの有効化と外部コントリビューターへの配慮（2層分離）**:
  - 開発環境では `git config core.hooksPath .githooks` により `.githooks/pre-commit` および `.githooks/commit-msg` を有効化します。
  - 外部コントリビューター（人間）が手動コミットを行う場合は生成AI向けタイミング記号を強制しません。フック有効環境で手動コミットする場合は `SKIP_COMMIT_MSG_CHECK=1` を指定して回避できます（生成AI運用時は回避禁止）。`Merge ` / `Revert ` コミットは自動通過します。なお `[Squash]{性質記号}: ...` によるローカル Squash マージおよび `main` への直接公開はリポジトリオーナー（メンテナー）専用であり、外部コラボレーターは Pull Request 経由でのマージのみ許可されます。

---

## 4. PBI駆動アジャイル × IPA品質ゲート

本プロジェクトは、**PBI駆動アジャイル（マクロ）** と **IPA共通フレーム2013（SLCP-JCF2013）品質ゲート（ミクロ）** を採用しています。

1. **PBI起点の開発**:
   - 機能追加や仕様変更は、`docs/backlog/todo/PBI-xxx_*.md`（雛形: `docs/templates/tpl_98_pbi_template.md`）の作成から開始します。冒頭の `## 0. 解説` には、実装作業から離れた技術部門の管理職が承認判断できる平易な言葉で4項目（背景・作業内容・未対応時の影響・実害・実施による効果）を記述してください。
2. **設計書の差分更新（Living Documentation）**:
   - ゼロから巨大な別個の設計書を作るのではなく、既存のマスター設計書（`docs/01_requirements/`, `docs/02_basic_design/`, `docs/03_detail_design/` 等）に対して差分を追記・更新します。
3. **全行直上平易コメント規則**:
   - ソースコードを変更・追加する場合は、すべての実行コード行の直上に平易な日本語コメントを記述する規則（`docs/00_project_charter/02_coding_standards.md`）を100%遵守してください。
4. **要件追跡マトリクス (RTM) の整合**:
   - 設計やコードを変更した際は、`docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行し、トレーサビリティ断絶が0件であることを確認してください。

---

## 5. Pull Request の提出手順

1. 最新の `main` ブランチから前述の命名規則に従ってトピックブランチを作成します。
2. 変更を実装し、ローカル（Docker環境）でビルドおよびテストを実行します。
   - `docker compose run --rm app npm run build`
   - `docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`
3. 変更をコミットし、ご自身のForkまたはリポジトリへPushします。
4. GitHub上で Pull Request を作成します。
   - PRテンプレート（`.github/pull_request_template.md`）の各項目（冒頭 `## 0. 解説` の4項目、関連Issue、変更概要、検証内容、チェックリスト）を記入してください。
   - Issue完了コメント作成時は `docs/templates/tpl_95_issue_completion_comment.md`（`## 1. 解説` 4項目）を使用し、投稿前に `docker compose run --rm app python3 scripts/autonomous_dev_loop.py validate-doc --doc-type {pr|issue-comment} --file <path>` で検証できます。
5. メンテナーおよび自動CIによるレビューを受け、必要に応じて修正を行ってください。

ご不明な点があれば、お気軽に Issue を起票してお問い合わせください。
素晴らしいコントリビューションをお待ちしています！
