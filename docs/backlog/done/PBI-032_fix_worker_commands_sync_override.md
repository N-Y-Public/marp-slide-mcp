---
pbi_id: "PBI-032"
title: "autonomous_config.jsonのトップレベルworker_commands二重定義によるプロバイダ別stage_aプロンプト上書き・同期ズレの是正"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [43]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-UT-016", "TEST-ST-024"]
---

# [PBI-032] autonomous_config.jsonのトップレベルworker_commands二重定義によるプロバイダ別stage_aプロンプト上書き・同期ズレの是正

> 関連 GitHub Issue: [#43 - fix: autonomous_config.jsonのトップレベルworker_commandsによるプロバイダ別stage_aプロンプト上書き・同期ズレの是正](https://github.com/N-Y-Public/marp-slide-mcp/issues/43)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 共通設定の二重定義により古い作業指示が新しいプロバイダ別指示を上書きし、必須記載漏れが生じていた。

### 作業内容
- プロバイダ別の設定定義を唯一の正本とし、既定状態で古い共通定義による上書きが起きない構造へ解消する。

### 未対応時の影響・実害
- 規約更新を行っても現場の作業指示へ反映されず、再発的な記載漏れを起こす。

### 実施による効果
- 設定の同期ずれを根絶し、常に最新の運用規約が作業指示へ確実に届く。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモン（`scripts/autonomous_daemon.py`）をデフォルトプロバイダ（`antigravity`）および複数 CLI エージェントプロバイダで運用するメンテナー
- **〜したい (I want to):** `scripts/autonomous_config.json` におけるトップレベル `daemon.worker_commands` と `daemon.agent_providers.*.worker_commands` の二重定義を解消し、既定状態ではプロバイダ別定義を唯一の正本（SSOT）として参照し、トップレベル `daemon.worker_commands` はユーザーカスタム上書き専用とすることで、全組み込みプロバイダの `stage_a` プロンプトに最新の規約指示（`related_issue_numbers` および `'> 関連 GitHub Issue:'` 引用ブロック付与）が確実に展開されるようにしたい
- **なぜなら (So that):** `resolve_worker_command_templates()` がデフォルトプロバイダ選択時にトップレベル `daemon.worker_commands` を優先上書きする実装であるにもかかわらず、`scripts/autonomous_config.json` に古いトップレベル `daemon.worker_commands.stage_a` が重複記載されていたため、Issue #35 で追加した `'> 関連 GitHub Issue:'` 引用ブロック付与指示が上書き欠落する同期ズレ（Issue #43）を根本解消し、将来の設定・実装間ドリフトを自動テストで防止するため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - デーモンの設定ファイル（`scripts/autonomous_config.json`）には、AI への命令文（`worker_commands`）を書く場所が **(A) AI ごとの標準メニュー欄（`agent_providers.<AI名>.worker_commands`）** と **(B) ユーザー専用のカスタム上書き欄（トップレベルの `daemon.worker_commands`）** の 2 か所存在する。
   - デーモンは標準 AI（`antigravity`）で動く際、「まず (A) を読み込み、次に (B) に記載があれば (B) で上書きする」仕組みになっている。
   - 本来 (B) は初期状態で空であるべきだが、(A) と同じ内容が二重に書かれていたため、Issue #35 で (A) のみに追記した「`> 関連 GitHub Issue:` 引用ブロックを付ける」指示が、古いままの (B) によって上書きされ消えてしまっていた。また、他プロバイダ（`github-copilot`, `local-llm`）の `stage_a` および設定ファイル不在時の Python 側フォールバック辞書にも同様のズレが存在していた。
2. **実害:**
   - `review-gate` は PBI に `> 関連 GitHub Issue:` 行がないと不合格（`REJECT`）とするため、古い指示で動いたワーカーが審査で弾かれやすくなる。なお、既存の `main` ブランチにある全 31 件の完了・サンプル PBI（`PBI-001`〜`PBI-031`）はすべて `related_issue_numbers` と `> 関連 GitHub Issue:` を具備しており、本バグによる `main` の品質未達事例は発生していない。
3. **どう直すか（対応方針）:**
   - **(B) トップレベルの `daemon.worker_commands` の初期値を空 `{}` に統一**し、(A) を唯一の正本（SSOT）とすることで普段の上書き消滅を構造的に防ぐ（ユーザーが (B) を書いた場合の上書き互換性は維持する）。
   - **全組み込み 4 プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）と Python 側既定辞書を 1 文字の差異もなく一致**させ、さらに **自動テスト（`TEST-UT-016` / `TEST-ST-024`）** で設定間のズレや欠落を再発防止する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. `scripts/autonomous_config.json` の二重定義解消（SSOT化）と全組み込みプロバイダ同期:**
  - トップレベル `daemon.worker_commands` の既定値を空オブジェクト `{}` とし、ユーザーによるカスタム上書き専用フィールド（および `custom` プロバイダ用設定先）として位置づける。
  - `daemon.agent_providers` 配下の全組み込み非カスタムプロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）の `worker_commands.stage_a` に、`docs/backlog/todo/{pbi_id}_*.md` 起票・`related_issue_numbers: [{issue_number}]` 付与・`'> 関連 GitHub Issue:'` 引用ブロック付与・`[A-Plan]docs: ...` コミット指示を漏れなく揃える。
- **2. `scripts/autonomous_daemon.py` の既定定義・フォールバック整合（`FN-AUT-023`, `FN-AUT-024`, `FN-AUT-028`）:**
  - `get_default_agent_providers()`（`FN-AUT-023`）の全組み込みプロバイダ定義を `scripts/autonomous_config.json` の `daemon.agent_providers` と完全一致させる。
  - `load_autonomous_config()`（`FN-AUT-024`）の設定ファイル不在時フォールバック辞書でも `daemon.worker_commands` の既定値を `{}` とし、コード内の二重定義を排除する。
  - `resolve_worker_command_templates()`（`FN-AUT-028`）の優先解決仕様（既定時はプロバイダ別定義を展開し、`daemon.worker_commands` に非空キーが明示設定された場合のみユーザーカスタム上書きとして優先適用）を維持・詳細設計書へ明記する。
- **3. 既存テスト追従と再発防止回帰テスト追加（`tests/test_commit_standard.py`, `tests/test_autonomous_dev_system.py`）:**
  - `tests/test_commit_standard.py` 内のトップレベル `daemon.worker_commands` 直接参照検証を、`resolve_worker_command_templates(REPO_ROOT)` および全組み込みプロバイダ定義の検証へ更新する。
  - 再発防止回帰テストを追加し、(a) `scripts/autonomous_config.json` のトップレベル `daemon.worker_commands == {}`、(b) JSON の `agent_providers` と `get_default_agent_providers()` の完全一致、(c) 全組み込み4プロバイダの `resolve_worker_command_templates()` 出力における `related_issue_numbers`・`'> 関連 GitHub Issue:'`・`[A-Plan]`・`[B1-Req]〜[B6-RTM]` 包含、(d) トップレベル `daemon.worker_commands` 明示指定時のユーザーカスタム上書き維持（デフォルトプロバイダおよび `custom` プロバイダ）、(e) 設定ファイル不在時フォールバック動作を自動検証する。
- **4. 設計図書・テスト図書・RTM の差分更新:**
  - `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`）、`docs/03_detail_design/02_internal_interface_specification.md`（`INT-AUT-019`, `INT-AUT-020`, `INT-AUT-024`）、`docs/03_detail_design/03_program_specification.md`（`FN-AUT-023`, `FN-AUT-024`, `FN-AUT-028`）、`docs/03_detail_design/05_file_format_specification.md`（`DAT-FIL-005-F04`）、`docs/04_test/01_test_specification.md`、`docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md` を差分更新する（方式設計書は変更不要のため Stage B-2 は `[B2-Arch]chore: N/A` 空コミット）。

### 2.2 やらないこと (Out of Scope)
- `daemon.dod_commands` の内容変更および DoD 実行ロジックの変更。
- `AUTONOMOUS_AGENT_PROVIDER` 環境変数名や組み込みプロバイダ種別一覧（`antigravity`, `claude-code`, `github-copilot`, `local-llm`, `custom`）の追加・削除。
- トップレベル `daemon.worker_commands` によるユーザーカスタム上書き機能の廃止（後方互換性を維持する）。
- MCP サーバー本体（`src/`）、PPTX コンバーター（`pptx_converter/`）、GUI 画面構成（`gui/`）への変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config.json` の既定設定（トップレベル `daemon.worker_commands` が空 `{}` かつ `active_agent_provider` が `"antigravity"`）の状態において, When `resolve_worker_command_templates(REPO_ROOT, "antigravity")` および `resolve_worker_command_templates(REPO_ROOT)` を実行したとき, Then 返却される `stage_a` テンプレートが `daemon.agent_providers.antigravity.worker_commands.stage_a` と完全一致し、`related_issue_numbers: [{issue_number}]`、`'> 関連 GitHub Issue:'` 引用ブロック付与指示、および `[A-Plan]` コミット指示をすべて含むこと。
- [x] **AC-2:** Given `scripts/autonomous_config.json` の `daemon.agent_providers` および `scripts/autonomous_daemon.py` の `get_default_agent_providers()` が定義された状態において, When 全組み込み非カスタムプロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）の定義一致と `resolve_worker_command_templates()` の返却値を検査したとき, Then JSON と Python のプロバイダ定義が完全一致し、全4プロバイダの `stage_a` に `related_issue_numbers: [{issue_number}]`・`'> 関連 GitHub Issue:'`・`[A-Plan]` が含まれ、`stage_b` に `[B1-Req]〜[B6-RTM]` が含まれること。
- [x] **AC-3:** Given 一時リポジトリの `scripts/autonomous_config.json` においてトップレベル `daemon.worker_commands` にカスタムコマンド（`stage_a` のみ、または `stage_a`・`stage_b` 双方）が明示設定された状態において, When デフォルトプロバイダ（`antigravity`）および `custom` プロバイダで `resolve_worker_command_templates()` を実行したとき, Then 明示設定されたキーはトップレベルのカスタムコマンドが優先適用され、デフォルトプロバイダで未指定のキー（`review_gate`）はプロバイダ既定定義から補完されること。
- [x] **AC-4:** Given `scripts/autonomous_config.json` が存在しない一時ディレクトリにおいて, When `load_autonomous_config()` および `resolve_worker_command_templates()` を実行したとき, Then フォールバック設定の `daemon.worker_commands` が空辞書 `{}` であり、`resolve_worker_command_templates()` が `get_default_agent_providers()["antigravity"]["worker_commands"]` と完全一致する辞書を返却すること。
- [x] **AC-5:** Given `PBI-032` の設計図書差分更新・規約準拠実装・回帰テスト追加が完了した状態において, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存および追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`（`REQ-FNC-013-AC06`） / `MOD-AUT-001` / `PRG-AUT-003` / `FN-AUT-023`, `FN-AUT-024`, `FN-AUT-028` / `INT-AUT-019`, `INT-AUT-020`, `INT-AUT-024` / `DAT-FIL-005-F04`
- **変更対象ファイル候補:** `scripts/autonomous_config.json`, `scripts/autonomous_daemon.py`, `tests/test_autonomous_dev_system.py`, `tests/test_commit_standard.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/05_file_format_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** なし（`scripts/autonomous_config.json` の既定値正規化および内部設定同期のバグ修正。ユーザーによる `daemon.worker_commands` カスタム上書き互換性は維持）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013`（`REQ-FNC-013-AC08` 追加）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `PRG-AUT-003`, `FN-AUT-023`, `FN-AUT-024`, `FN-AUT-028`, `INT-AUT-019`, `INT-AUT-020`, `INT-AUT-024`, `DAT-FIL-005-F04`
- **追加・更新したテストID:** `TEST-UT-016` (`TRS-UT-016-R01`), `TEST-ST-024` (`TRS-ST-024-R01`)
