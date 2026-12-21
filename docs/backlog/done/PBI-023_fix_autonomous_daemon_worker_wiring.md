---
pbi_id: "PBI-023"
title: "常駐オーケストレーターにおける汎用CLIエージェントプロバイダ配線・フェイルファスト統制・ホスト連携方式の是正"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [26]
related_req_ids: ["REQ-FNC-013", "REQ-NFR-008"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-009", "TEST-ST-015"]
---

# [PBI-023] 常駐オーケストレーターにおける汎用CLIエージェントプロバイダ配線・フェイルファスト統制・ホスト連携方式の是正

> 関連 GitHub Issue: [#26 - fix: autonomous daemon bypasses Antigravity CLI and falls back to empty-success mock stubs (#25)](https://github.com/N-Y-Public/marp-slide-mcp/issues/26)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 常駐統制プログラムで実作業ツールの配線が抜け、未実行のまま空の成果物で完了扱いになる重大不具合があった。

### 作業内容
- 複数の外部実行ツールを切り替え可能な設定配線へ統一し、未導入や失敗時は即座に異常停止・保留する安全動作へ改める。

### 未対応時の影響・実害
- 中身のない成果物が完了扱いとなり、品質事故と信頼喪失を引き起こす。

### 実施による効果
- 確実に実作業ツールを呼び出して検証できる、特定製品に依存しない堅牢な基盤になる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 本リポジトリの24H365D自律開発運用を実施するメンテナーおよび多様なAIツールを利用するコントリビューター
- **〜したい (I want to):** 常駐オーケストレーターデーモン（`scripts/autonomous_daemon.py`）において、`scripts/autonomous_config.json` に定義された `worker_commands`（`stage_a`, `stage_b`）および `dod_commands` を実行パイプラインへ完全に配線し、Antigravity CLI（`agy`）のみならず将来的に Claude Code（`claude`）、GitHub Copilot CLI（`gh` / `github-copilot-cli`）、ローカル生成AI（`ollama` / カスタムCLI）等の任意のCLIエージェントへ切り替え可能なプラガブル・プロバイダ拡張性を持たせるとともに、ワーカー未設定・CLI未検出・実行失敗時の空振り成功（`returncode: 0` のモックスタブへの暗黙フォールバック）を廃止してフェイルファストで保留・通知させたい
- **なぜなら (So that):** AIエージェントによる実際のPBI起票・設計・実装・テストが行われないまま空のPBIおよび中身のないPRドラフトが生成されてIssueが完了扱いとなる重大バグ（Issue #26）を根絶し、かつ特定のAIベンダーにロックインされない汎用的な自律開発基盤を確立するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 汎用CLIエージェント・プロバイダ抽象化と `worker_commands` / `dod_commands` の完全配線 (`scripts/autonomous_daemon.py`, `scripts/autonomous_config.json`)**:
  - `autonomous_config.json` の `daemon` セクションに `active_agent_provider`（既定値: `"antigravity"`）および `agent_providers` 辞書（`antigravity`, `claude-code`, `github-copilot`, `local-llm`, `custom` 等のプロファイル定義：実行バイナリ候補、環境変数オーバーライド名、インストール案内メッセージ、`stage_a` / `stage_b` コマンドテンプレート）を追加する。
  - CLI引数 `--agent-provider <name>` または環境変数 `AUTONOMOUS_AGENT_PROVIDER` により、コード変更なしで任意のCLIエージェント（Antigravity `agy`、Claude Code `claude`、GitHub Copilot `gh`、ローカル生成AI `ollama` 等）を選択・実行できるプラガブル機構（`resolve_agent_cli_executable` および `resolve_worker_command_templates`）を実装する。
  - `execute_master_daemon_cycle` および `run_master_orchestrator_daemon` において、選択されたプロバイダまたは `worker_commands` のテンプレートを `execute_stateless_worker_stage` へ確実に引き渡し、Stage A完了後に `docs/backlog/todo/` または `docs/backlog/in_progress/` から対象PBIファイルを自動解決する。また Stage B 完了後に `dod_commands` を順次実行する標準DoDチェッカー（`run_configured_dod_commands`）を配線する。
- **2. 空振り成功判定の禁止（フェイルファスト統制）およびCLI未導入時の明示通知**:
  - `execute_stateless_worker_stage` において、本番実行モード（`allow_builtin_fallback=False` が既定値）では、`worker_runner` も `worker_cmd_template` も解決できない場合、または指定されたCLIエージェントのバイナリが存在しない・非ゼロ終了コードを返した場合に、内蔵モック（`_default_stage_a_drafter` や空の `returncode: 0`）へ暗黙フォールバックせず、非ゼロ終了コード（`127` またはプロセス終了コード）と導入案内付きの明確なエラーメッセージを返却する。
  - Stage A または Stage B ワーカーが失敗した場合、または有効なPBIファイルが生成されなかった場合は、PRドラフト生成を物理的に阻止し、当該Issueを `escalated_issues` に隔離して次のサイクルへ安全に遷移する。
  - 単体テスト・オフラインドライラン用途に限り、`--simulate-workers` フラグ（または `allow_builtin_fallback=True` / `worker_runner` 注入）が明示指定された場合のみ内蔵シミュレーションワーカーを動作させる。
- **3. ホスト・Dockerハイブリッド実行連携と運用取扱説明書スライドの更新 (`dev.ps1`, `dev.sh`, `slides/D01-000002_24H365D自律開発運用取扱説明書`)**:
  - コンテナ外（ホストOS）にインストールされたCLIエージェント（`agy` 等）から直接デーモンを起動しつつ、DoD検証コマンドをDockerコンテナ経由または環境に応じて自動実行できるように構成し、取扱説明書スライド（`D01-000002_24H365D自律開発運用取扱説明書.md`）およびPDFを更新する。

### 2.2 やらないこと (Out of Scope)
- Dockerイメージ内部へのプロプライエタリな商用CLIバイナリ自体の同梱。
- 人間の承認を経ない `main` ブランチへの直接Push・自動マージ。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` に複数のCLIエージェントプロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm` 等）および `worker_commands`・`dod_commands` が定義された環境において、When 常駐オーケストレーターがタスク実行サイクルを処理したとき、Then 選択されたプロバイダの `stage_a` および `stage_b` コマンドテンプレートに `{cli_bin}`, `{issue_number}`, `{pbi_id}`, `{pbi_path}`, `{agent_role}` が展開されて外部ワーカープロセスが起動され、Stage B完了後に `dod_commands` が順次実行されること。
- [x] **AC-2:** Given 本番実行モード（`--simulate-workers` 未指定）において、When ワーカーコマンドが未設定の場合、または対象CLIエージェントのバイナリが存在せず未検出（終了コード `127`）もしくはサブプロセスが非ゼロ終了コードを返したとき、Then 空の成功（`returncode: 0`）や内蔵スタブPBIへフォールバックせず、CLI未導入の旨と導入案内を含む明示的なエラーログが出力され、PRドラフトを生成することなく当該Issueが `escalated_issues` に安全に隔離されること。
- [x] **AC-3:** Given 任意のCLIエージェントプロバイダ指定（`--agent-provider` または環境変数オーバーライド）およびオフライン検証用の `--simulate-workers` 指定環境において、When プロバイダ解決・デーモン実行・Docker内ビルド・PDF生成・全自動テスト・`verify_rtm.py` を実行したとき、Then 各プロバイダの実行パス解決とコマンド展開および `--simulate-workers` 明示指定時のシミュレーション動作が正常に機能し、全テスト合格・トレーサビリティ断絶0件（終了コード0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `docs/01_requirements/01_requirements_specification.md` (`REQ-FNC-013`)
  - `docs/02_basic_design/02_functional_specification.md` (`FNC-013`), `03_external_interface_specification.md` (`EXT-CLI-005`)
  - `docs/03_detail_design/03_program_specification.md` (`PRG-AUT-003`, `FN-AUT-006`, `FN-AUT-007`), `05_file_format_specification.md` (`DAT-FIL-005`)
  - `docs/04_test/01_test_specification.md`, `02_test_report.md` (`TEST-UT-009`, `TEST-ST-015`)
  - `docs/05_traceability/01_traceability_matrix.md`
  - `slides/D01-000002_24H365D自律開発運用取扱説明書/D01-000002_24H365D自律開発運用取扱説明書.md` および `.pdf`
- **DB/外部IF変更の有無:**
  - `scripts/autonomous_daemon.py` および `scripts/autonomous_dev_loop.py run-daemon` に `--agent-provider`, `--simulate-workers` オプションおよびワーカー・DoDコマンド自動配線を実装

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`, `REQ-NFR-008`
- **追加・更新した設計書/モジュールID:** `FNC-013`, `EXT-CLI-005`, `MOD-AUT-001`, `PRG-AUT-003`, `FN-AUT-006`, `FN-AUT-007`, `DAT-FIL-005`
- **追加・更新したテストID:** `TEST-UT-009`, `TEST-ST-015`
