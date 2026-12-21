---
pbi_id: "PBI-072"
title: "環境区分(env_type/env_policy)値体系のSSOT統一と生テレメトリ検証(CHK-03)の正本参照化"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [76]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014", "REQ-FNC-015"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-059", "TEST-ST-060", "TEST-IT-047", "TEST-IT-048", "TEST-UT-058", "TEST-UT-059", "TEST-UT-060"]
---

# [PBI-072] 環境区分(env_type/env_policy)値体系のSSOT統一と生テレメトリ検証(CHK-03)の正本参照化

> 関連 GitHub Issue: [#76 - fix: 環境区分(env_type/env_policy)値体系の不一致と生テレメトリ検証(CHK-03)の独自照合乖離バグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/76)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発基盤の実行環境区分について、裏側の処理が記録する値と、境界監視および管理画面が受理・集計する値の語彙が食い違っています。このため、セッション側の実際の実行環境が正しく評価されず、監視側プロセスの環境判定で上書きされる問題が起きています。
- また、実行環境の実測値が欠損している場面で、期待される設定ポリシー値をそのまま実測値の代わりとして扱う箇所があり、本来であれば違反や異常として検知すべき環境が適合扱いになる恐れがあります。
- さらに、記録データの整合チェックにおける使用モデル・思考レベルの照合処理が、工程別のハイブリッド設定や複数の外部ツール・ローカル実行方式に対応しておらず、正常稼働時の誤検知や未検査のまま通過する問題が発生しています。

### 作業内容
- 実行環境区分と環境ポリシーの語彙を単一の正規値体系へ統一し、旧来の独自表記や不正な値を無言で受け入れず即座に拒否または異常検知できる、シンプルで堅牢な構造へ整理します。
- 実測の実行環境区分が欠損または不正な場合に、期待ポリシーで穴埋めして適合扱いにしたり監視側の環境で上書きしたりする処理を撤廃し、画面表示でも未記録状態を誤認なく可視化します。
- 記録データの整合チェックが、工程別のエージェント設定および設定ファイルに定義された全プロバイダの起動定義を唯一の基準として照合するよう改善し、工程名と使用プロバイダの証跡を実実行ログへ確実に記録します。
- 境界値・不正値・工程別設定・全実行方式を網羅する自動テストを追加し、設計書と追跡性一覧を最新化します。

### 未対応時の影響・実害
- 実行環境の実測結果が監視側の環境で上書きされたりポリシー値で偽装されたりするため、隔離ルール違反のワーカー実行を見逃すセキュリティリスクが残ります。
- 工程ごとに異なるAIモデルやローカル実行基盤を切り替えて自律開発を回した場合に、誤った不一致警告が多発して監視の信頼性が損なわれるか、逆に設定と異なるモデルの無断実行を検知できません。

### 実施による効果
- 後方互換の曖昧な変換層や独自フォールバックを持たない設定定義の一本化により、環境隔離チェックとモデル監査の誤検知・見逃しを構造的に排除できます。
- 新しいAIプロバイダを追加した際にも設定ファイル側の定義だけで整合チェックが追従できるようになり、自律開発基盤のシンプルさ・堅牢性・監査信頼性が向上します。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発ハーネスを運用・監査するリポジトリメンテナー（`ROLE-MAINTAINER`）および品質保証担当（`ROLE-QA`）
- **〜したい (I want to):** 後方互換の変換層や独自フォールバックを持たせず、実行環境区分（`env_type` / `env_policy`）の正規語彙と生テレメトリ自己整合検証（`CHK-03`）の比較基準・コマンド抽出規則を単一正本（`scripts/autonomous_config_ssot.py` および `scripts/autonomous_config.json`）へ一本化したい
- **なぜなら (So that):** 環境隔離監視の上書き・ポリシー偽装および `CHK-03` の `stage_agents` 誤検知・他プロバイダ未検査スルーを構造的に排除し、シンプルで堅牢な自律開発ハーネスを実現するため

## 2. スコープと仕様概要 (What)
> 設計方針: メンテナー指示に基づき、**後方互換性よりも自律開発ハーネスとしてのシンプルさと堅牢性（Fail-Fast / Fail-Closed / SSOT）を最優先**する。

### 2.1 やること (In Scope)
1. **実行環境区分（`env_type` / `env_policy`）の3値SSOT統一と非正規値の廃止（Fail-Fast）**:
   - `scripts/autonomous_config_ssot.py` に正規語彙定数 `VALID_ENV_TYPES = ("local", "local-vm", "cloud")` および厳格検証関数 `validate_env_type(raw_env, field_name="env_policy")` を追加する。
     - **検証規則（境界値・異常系）**:
       - **キー省略時（呼び出し元で `"env_policy" not in entry`）**: 既存設定および最小テスト設定（例: `tests/test_raw_telemetry_monitoring.py` L467）との整合として既定値 `"local-vm"` を適用する。
       - **明示指定時（`"env_policy" in entry`）**: `None`（JSON `null`）・非文字列・空文字・空白のみ・大文字混入（例: `"LOCAL-VM"`、厳密一致のみ許可）・語彙外（`"docker-container"`, `"local-http"` 等）はすべて `[ERR-VAL-006]` で Fail-Fast 拒否する。前後空白付き文字列は `strip()` した上で厳密一致判定し、一致した場合のみ正規値を返す（または前後空白込みで拒否してもよいが、本PBIでは `strip()` 後に空文字・大小文字不一致・語彙外を `[ERR-VAL-006]` 拒否に統一）。
   - `validate_autonomous_config_schema()` で `"env_policy" in entry` の場合に `validate_env_type(entry["env_policy"], field_name=f"repositories[{idx}].env_policy")` を必須実行する。
   - `scripts/autonomous_gui_server.py` の `load_gui_config()`（L280 付近）でも `"env_policy" in entry` 時は `validate_env_type()` を適用し、キー省略時のみ `"local-vm"` を採用する（無検証 `str()` 変換を廃止）。
   - `scripts/autonomous_gui_server.py` の `_update_repositories_config()`（L3592 付近）にある不正 `env_policy` の無言 `"local-vm"` 上書きを廃止し、キー省略時のみ `"local-vm"`、明示指定時は `validate_env_type()` による `[ERR-VAL-006]`（HTTP 400）拒否へ変更する。
   - `scripts/autonomous_daemon.py` の `_resolve_cycle_stage_context()`（L6876-6970 付近）による独自値 `"local-http"` / `"docker-container"` の生成を廃止する。
     - `env_type`（実行場所: `local` / `local-vm` / `cloud`）と `execution_mode`（呼び出し方式: `cli` / `http`）の責務を分離する。
     - `default_env_type` を `validate_env_type(default_env_type, field_name="env_type")` で検証した上で、返却辞書の `"env_type"` には検証済み正規値を設定し、`"execution_mode"` キー（値域 `"cli"` または `"http"`、`stage_cfg` 解決時以外は `"cli"`）を別キーとして保持する（コンテナ内か否かはサイクル開始時の `classify_execution_environment()` で既に `local-vm` と判定済みであり、独自値 `"docker-container"` や `"local-http"` は一切生成しない）。
   - `scripts/sandbox_monitor.py` の `classify_execution_environment()`（L122-146 付近）は `VALID_ENV_TYPES` を正本参照する。
     - `env_override is None`: 従来通り実行環境を自動判定（`cloud` / `local-vm` / `local`）。
     - `env_override is not None`: `validate_env_type(env_override, field_name="env_type")` で厳格検証し、正規3値のみそのまま返却、非正規値（`"docker-container"`, `"local-http"`, `""`, `"invalid"`, 非文字列）は**無言再プローブせず `[ERR-VAL-006]` を送出して Fail-Fast** する。
   - `GET /api/v1/environments`（`scripts/autonomous_gui_server.py` L4143, L4201 付近）の `env` クエリパラメータについて、`env="all"` / `"unknown"` / `VALID_ENV_TYPES` 以外の不正値が指定された場合は無言で空配列を返さず `[ERR-VAL-006]`（HTTP 400）で拒否する（`SHOULD-3` 今回対応）。

2. **`env_policy` による実測 `env_type` 偽装・監視側上書きの完全撤廃（Fail-Closed）**:
   - `scripts/autonomous_gui_server.py` L1350 付近（`_evaluate_sessions_with_auto_quarantine`）において、`repo_entry.get("env_policy", "local-vm")` を `env_override` へ流し込む処理を完全廃止する。
   - 稼働中セッション `sess.get("env_type")` の検証ルール（`HC-76-01` 案A確定）:
     - `sess.get("env_type")` が文字列かつ `VALID_ENV_TYPES` に含まれる場合: `env_override=raw_sess_env` として `inspect_worker_environment()` を呼び出す。
     - 欠損（キー不在・`None`・空文字）または非正規値（`"local-http"`, `"docker-container"`, 未知文字列, 非文字列）の場合: **`env_policy` フォールバックも監視側プロセス環境での上書きも行わず**、`env_type="unknown"` をそのまま保持する。同時に既存の4層 `boundary_checks["docker_isolation"]`（`gui/app.js` L1554 の既存4LED契約をそのまま活用し新キーを増やさない）へ `ESCAPE_DETECTED`（`[ERR-ENV-005]`）を記録し Fail-Closed 隔離対象とする。`sandbox_monitor.inspect_worker_environment()` に `invalid_env_type_reason: Optional[str] = None` 相当の明確な経路（または `env_override` に欠損/不正を検知した際の専用ガード）を設け、`classify_execution_environment()` 自体の Fail-Fast 仕様と整合させる。
   - `by_env_type` 集計（`scripts/autonomous_gui_server.py` L2264-2268, L4215-4219）および `SCR-010` 表示（`gui/app.js` L1493-1499, L1552）:
     - `by_env_type` に `"unknown"` カウントキーを追加し、`unknown` 件数が 0 件以外のとき `SCR-010` に誤計上なく反映する。
     - `gui/app.js` L1552 の `env_type` バッジは `sess.env_type || "unknown"` をそのまま表示する。
   - `scripts/autonomous_gui_server.py` L2078 付近（カンバンカード生成）の `env_policy` フォールバックを廃止し、有効な `VALID_ENV_TYPES` 以外の値は `"unknown"` とする。`gui/app.js` L604 の `card.env_type || "local-vm"` も `card.env_type || "-"` へ改める。
   - 併せて `scripts/autonomous_gui_server.py` L2158, L4191 の冗長な `env_override=classify_execution_environment()` を `env_override=None` へ整理する（`NITS-2`）。

3. **標準9工程マッピング・プロバイダCLI解析・期待値解決のSSOT集約**:
   - `scripts/autonomous_config_ssot.py` に以下を集約し、循環インポートなしで `autonomous_daemon.py` と `raw_telemetry_collector.py` の双方から再利用する（`NITS-3` 反映）:
     - **`WORKFLOW_STAGE_TO_WORKER_STAGE`**（9工程順序の正本）および逆引き生成 **`WORKER_STAGE_TO_WORKFLOW_STAGE`**（`autonomous_daemon.py` L308-330 はインポート参照へ一本化）。
     - **`build_provider_cli_spec(provider_cfg)`**: 生プロバイダ定義（`autonomous_config.json` の `daemon.agent_providers.<name>`）から軽量な共通CLI仕様辞書 `{execution_mode, model_flag_template, thinking_level_flag_template, default_model, uses_positional_local_model}` を導出する単一関数。
       - `uses_positional_local_model`: `provider_cfg.get("worker_commands", {})` のいずれかのテンプレート文字列に `re.search(r"\brun\s+\{local_model_name\}", tpl)` が一致する場合に `True`（`local-llm` が該当）。
       - `extract_worker_cli_model_and_thinking()` は生プロバイダ定義辞書・軽量仕様辞書のいずれを受け取っても同一契約で動作する。
     - **`extract_worker_cli_model_and_thinking(command_raw, provider_cfg)`**:
       - `provider_cfg` が `None` または非辞書の場合は `{"model_name": "", "thinking_level": "", "model_extractable": False, "thinking_extractable": False}` を安全返却する。
       - **規則A（`execution_mode == "http"` かつ `command_raw.lstrip().startswith("HTTP POST ")`）**: `r"^HTTP\s+POST\s+\S+\s+\(([^)]*)\)\s*$"` でモデル名を抽出（括弧内が空文字 `()` の場合は `model_name=""`、`model_extractable=True`）。※ `worker_cmd_template` 明示指定により HTTP プロバイダが CLI 実行された場合（`autonomous_daemon.py` L6093-6097）は規則B/Cへフォールスルーして CLI フラグを検査する。
       - **規則B（`model_flag_template` 非空）**: `re.escape()` でテンプレートの固定文字をエスケープした上で、`\{model_name\}` を値キャプチャ（`"(?P<val_dq>[^"]+)"|'(?P<val_sq>[^']+)'|(?P<val_bare>\S+)`）へ置換する。またテンプレート内の ` ` を `\s+` に、フラグ直後のスペースと `=` の両方を許容する（例: `--model "Orchestrator (Gemini 4 Neon)"`、`--model="sonnet"`、`--llm-model foo`、`--llm-model="my model"` のすべてを抽出可能）。テンプレートに `{model_name}` を含む場合のみ `model_extractable=True`。
       - **規則C（`model_flag_template` が空かつ `uses_positional_local_model == True`）**: `r"\brun\s+(?:\"([^\"]+)\"|'([^']+)'|(\S+))"` で位置引数モデル名を抽出し、`model_extractable=True`。
       - **規則D（`thinking_level_flag_template` 非空）**: 規則Bと同じ `re.escape()` ベース正規表現変換で `\{thinking_level\}` を抽出し、`thinking_extractable=True`（`--effort`, `--thinking`, 将来追加フラグすべてに自動対応）。
     - **`resolve_expected_stage_agent(repo_cfg, provider_catalog, startup_opts, stage_key)`**:
       - **実コード `autonomous_daemon.resolve_stage_agent_config()`（L1693-1755）および `validate_stage_agents_config()`（L1410-1486）と完全に同一の優先規則**へ揃える（`MUST-1` 解消）:
         1. `stage_key` が標準9工程かつ `repo_cfg.get("stage_agents")` 内に定義されている場合: **`startup_opts` を継承せず**、工程上書き定義を正本として期待値 `{agent_provider, model_name, thinking_level, source: "stage_override"}` を解決する（未指定 `agent_provider` は `repo_cfg.active_agent_provider`、未指定 `model_name` は当該プロバイダの `default_model`、未指定 `thinking_level` は `"default"`）。
         2. `stage_key` が `stage_agents` 未定義、または汎用 `"stage_b"` / 空文字など標準9工程外の場合: `startup_opts`（`agent_provider`, `model_name`, `thinking_level`）→ `repo_cfg`（`active_agent_provider`, `model_name`, `thinking_level`）の順で期待値 `{..., source: "startup_or_repository_default"}` を解決する。

4. **監査台帳（`raw_command_audit.jsonl`）の証跡拡張と `CHK-03` 正本照合化**:
   - `scripts/raw_telemetry_collector.py` の `append_raw_command_audit()` に任意引数 `stage_key: str = ""` および `agent_provider: str = ""` を追加し、マスク済みで記録する。
   - `scripts/autonomous_daemon.py` の `execute_stateless_worker_stage()`（L6355 / L6482 付近）から、`stage_key=str(target_wf_stage or stage_name)` および `agent_provider=resolved_provider_for_cli`（L6089, L6121, L6525 に実在する変数名）を渡して監査台帳へ記録する。
   - `scripts/raw_telemetry_collector.py` L1182-1193 の `config_obj["daemon"]` 抽出処理に、`build_provider_cli_spec()` で生成した軽量辞書 `agent_providers` を含める（プロンプト本文は含めない）。
   - `scripts/raw_telemetry_collector.py` L1373-1379 の最新AIワーカーコマンド抽出フィルタを厳格化し、`category == "worker_review_gate"` 等の非AIワーカーコマンド（`worker_stage_a`, `worker_review_ai`, `worker_stage_b`, `worker_stage_b1_req`〜`worker_stage_b6_rtm`, `worker_stage_b_review` 以外）を `latest_worker_command` の選定対象から除外する（`MUST-3a` 解消）。
   - `scripts/raw_telemetry_collector.py` の `CHK-03`（L2067-2135 付近）を以下の通り整理する:
     1. `config_obj.get("parse_error")` が存在する場合（設定ファイル破損・不正 `env_policy`・廃止重複キー混入等）は、無言 `MATCH` にせず **`MISMATCH`** を返却し `parse_error` の要旨を `detail` へ明示する（`MUST-3e` 解消）。
     2. `stage_key` は `latest_worker.get("stage_key")` → 無ければ `category`（`worker_<name>`）から `WORKER_STAGE_TO_WORKFLOW_STAGE` で導出（汎用 `worker_stage_b` の場合は `"stage_b"`）。
     3. 期待値は `resolve_expected_stage_agent()` で算出する。なお `local-llm` かつ `expected_model == ""` の場合は `autonomous_daemon.py` L1369 と同一規則で `provider_cfg.get("default_model", "codellama")` を期待実効モデルとして扱う（`MUST-3b` 解消）。`llama-server` かつ `expected_model == ""` の場合は括弧内空 `()` を正常一致とみなす（`MUST-3c` 解消）。
     4. 実測値は `extract_worker_cli_model_and_thinking(command_raw, provider_cfg)` で抽出する。
     5. 照合判定:
        - OS実PID引数（`live_flags.model_name`）と起動オプション（`opt_model`）の不一致 → `MISMATCH`（既存 `tests/test_raw_telemetry_monitoring.py` L413/L438 回帰維持）。
        - 実測モデルが抽出できた場合で、`expected_model` が非空かつ不一致 → `MISMATCH`（また `llama-server` で `expected_model == ""` なのに実測モデルが非空のときも `MISMATCH`）。
        - 実測思考レベルが抽出できた場合で、`expected_thinking` が `""` / `"default"` 以外かつ不一致 → `MISMATCH`。
        - 期待モデルが非空かつ `model_extractable == True` であるにもかかわらず実測モデルが空（未抽出・欠落・破損）の場合 → **`MISMATCH`**（`HC-76-02` 案A確定）。
        - 期待思考レベルが `""` / `"default"` 以外かつ `thinking_extractable == True` であるにもかかわらず実測思考レベルが空の場合 → **`MISMATCH`**（`HC-76-02` 案A確定）。
        - ワーカー実行実績もOS稼働も無い場合 → `MATCH`（待機中）。
        - `gui_claim` / `raw_evidence` / `detail` に照合対象の `stage_key` と `provider` を明記する。

5. **単体・結合・総合テストの整備と既存テスト追従**:
   - `VALID_ENV_TYPES` 3値統一・`env_policy` 省略/null/空/空白/大文字/非正規値 `[ERR-VAL-006]` 拒否・`load_gui_config()`・`PUT /api/v1/config/repositories`・`GET /api/v1/environments?env=<invalid>`・`_resolve_cycle_stage_context()` の `execution_mode` 分離と非正規値非出力・`env_policy` 非フォールバック（`env_type="unknown"`・`by_env_type.unknown`・`HC-76-01` 確定判定）・`CHK-03` の `stage_agents` 切替（`startup_opts` 非継承確認含む）・`pi` `--thinking`・`local-llm`（明示モデル & 空モデル `codellama` 展開）・`llama-server`（明示モデル & 空モデル `()` & `worker_cmd_template` CLI化）・スペース含むモデル名・カスタムテンプレート・`worker_review_gate` 除外・`config_obj.parse_error` 検知・未抽出時検知（`HC-76-02`）を自動検証する。

### 2.2 やらないこと (Out of Scope)
- `scripts/raw_telemetry_collector.py` のプローブ観測スコープ名 **`execution_scope`**（`"docker-container"` / `"host-windows"` / `"host-linux"`）の変更。これはワーカーの `env_type` とは別概念であり、既存仕様および `tests/test_raw_telemetry_monitoring.py` L376/L441 の契約を維持する。
- 旧非正規 `env_type` 値（`"local-http"`, `"docker-container"`）を `"local"` / `"local-vm"` へ暗黙変換する後方互換マッピングの維持（シンプルさ・堅牢性優先のため廃止・Fail-Fast とする）。
- `docs/backlog/todo/PBI-071_followup_ssot_hardening_from_pbi070.md`、`PBI-069`、`PBI-057` の対応。
- `raw_command_audit.jsonl` の旧レコードに対するバッチマイグレーション処理（`category` からの導出のみで対応）。
- `autonomous_daemon.py` L6904-6908 の `except ValueError:` フォールバック整理（`SHOULD-1`: 別PBIへ切り出し記録）および `append_raw_command_audit()` への `model_name` / `thinking_level` 直接記録拡張（`SHOULD-2`: 別PBIへ切り出し記録）。
- Marp MCP サーバー（`src/`）、スライドテーマ（`themes/`）、PPTX コンバーター（`pptx_converter/`）への変更。
- 新規外部 PyPI / NPM パッケージの導入（Python 標準ライブラリのみで完結）。

### 2.3 曖昧さ4分類チェック結果
- **【矛盾】1. `env_type` 値体系の不一致**: `autonomous_daemon.py`（L6939）が `"local-http"` / `"docker-container"` を出力する一方、`sandbox_monitor.py`（L128）と `autonomous_gui_server.py`（L2264-2268, L4215-4219）と `gui/app.js` は3値しか扱わない。→ `VALID_ENV_TYPES` 3値へ統一し `execution_mode`（`cli` / `http`）と分離する。
- **【矛盾】2. `env_policy` 偽装と監視側環境での上書き**: `autonomous_gui_server.py`（L1350, L2078）が期待ポリシーを実測値へ流し込んでおり、また欠損時に `classify_execution_environment(env_override=None)` を呼ぶとGUIサーバー側の環境で上書きされてしまう。→ フォールバックも再プローブ上書きも全廃し、`env_type="unknown"` 保持＋`docker_isolation` 異常検知＋`by_env_type.unknown` 計上へ統一する（`HC-76-01`）。
- **【矛盾】3. `stage_agents` 解決優先順位**: 旧ドラフトの「`startup_opts` を `stage_agents` へ継承」は実コード `resolve_stage_agent_config()` と矛盾していた。→ `stage_agents` 定義時は `startup_opts` 非継承、未定義時のみ `startup_opts` → `repo_cfg` とすることで実コードと完全一致させる。
- **【未定義】4. 異常系境界（`env_policy` 省略/null/空白/大小文字、`worker_review_gate` 混入、空モデル、`stage_b`、`config_obj.parse_error`、カスタムテンプレートのスペース/クォート/`=`）**: 第2.1節 1〜4 項へ全件明文化済み。
- **【暗黙】5. `execution_scope` と `env_type` の用語境界**: プローブ範囲 `execution_scope="docker-container"` は別概念のため維持することを明記。
- **【多義】6. Issue #76 記載行番号と現行 HEAD の差分**: `PBI-070`（`6926bc2`）反映済みのため実コード位置（`autonomous_daemon.py` L6939、`autonomous_gui_server.py` L280/L1350/L2078/L3592/L4143、`raw_telemetry_collector.py` L1178-1196/L1373-1379/L2067-2135、`sandbox_monitor.py` L122-146）に基づき整理した。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD 決定記録）
> 独立再レビュー（`REV-PBI-072-SA-R2`）後、メンテナー（`ROLE-MAINTAINER`）が **`HC-76-01` および `HC-76-02` の双方を案A** で確定し、`SHOULD-1`（#86）・`SHOULD-2`（#87）の Issue 切り出しと Stage B 着手を許可した。未決の `HUMAN-CHECK` および未承認の `ASM-*` は 0 件。

| 管理ID | 確定決定 | 確定内容 |
| :--- | :--- | :--- |
| **`HC-76-01`** | **案A 確定** | 稼働中セッション `active_sessions[].env_type` が欠損または非正規値だった場合、監視側環境で上書きせず `env_type="unknown"` を保持し、既存 `boundary_checks["docker_isolation"]` で `ESCAPE_DETECTED`（`[ERR-ENV-005]`）の Fail-Closed 隔離対象とし、`by_env_type.unknown` に計上する。 |
| **`HC-76-02`** | **案A 確定** | `CHK-03` で対象AIワーカー実コマンド（`worker_review_gate` 等除外済み）から期待モデル（非空）または期待思考レベル（非 `default`）を抽出できない場合は、未検査スルーせず **`MISMATCH`** と判定する。 |

### 2.5 `SHOULD` 指摘の対応方針（放置禁止）
- **`SHOULD-1`（Issue切り出し済み）**: `scripts/autonomous_daemon.py` L6904-6908 の `except ValueError:` 無言フォールバック見直し → [#86](https://github.com/N-Y-Public/marp-slide-mcp/issues/86)
- **`SHOULD-2`（Issue切り出し済み）**: `append_raw_command_audit()` への実効 `model_name` / `thinking_level` 直接記録拡張 → [#87](https://github.com/N-Y-Public/marp-slide-mcp/issues/87)
- **`SHOULD-3`（今回対応）**: `docs/02_basic_design/03_external_interface_specification.md` の `ERR-VAL-006` 拡充と `GET /api/v1/environments?env=<invalid>` の HTTP 400 検証を本 PBI のスコープへ含めた。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `scripts/autonomous_config_ssot.py` の `VALID_ENV_TYPES` が `("local", "local-vm", "cloud")` に定義された状態, When (a) `autonomous_daemon._resolve_cycle_stage_context()` を `execution_mode="http"`・コンテナ内・ホスト上の各条件で実行したとき（および非正規 `default_env_type` を渡したとき）, (b) `validate_autonomous_config_schema()` / `load_gui_config()` / `PUT /api/v1/config/repositories` へ省略 `env_policy` または不正 `env_policy`（`null`, `""`, `"   "`, `"LOCAL-VM"`, `"docker-container"`, `"local-http"`, `123`）を渡したとき, (c) `GET /api/v1/environments?env=docker-container` を呼び出したとき, Then (a) は `"local-http"` や `"docker-container"` を一切返さず `"env_type"` に正規3値・`"execution_mode"` に `"cli"` または `"http"` を返却し（非正規 `default_env_type` は `[ERR-VAL-006]`）、(b) は省略時のみ `"local-vm"` を採用し明示不正値はすべて `[ERR-VAL-006]`（HTTP 400）で拒否し、(c) は `[ERR-VAL-006]`（HTTP 400）を返すこと。
- [x] **AC-2:** Given `scripts/sandbox_monitor.py` の `classify_execution_environment()`, When (a) `env_override=None` で呼び出したとき, (b) `env_override` に正規3値（`"local"`, `"local-vm"`, `"cloud"`）を渡したとき, (c) `env_override` に非正規値（`"docker-container"`, `"local-http"`, `""`, `"LOCAL-VM"`, `"invalid"`, 非文字列）を渡したとき, Then (a) は実行環境を自動判定し、(b) は指定値をそのまま返し、(c) は呼び出し元プロセスの環境を再プローブせず `[ERR-VAL-006]` を送出すること。
- [x] **AC-3:** Given `active_sessions[]` のセッションで `env_type` が欠損・空文字・非正規値であり、かつ `repositories[].env_policy` が `"local-vm"` である状態, When `autonomous_gui_server.py` のダッシュボード集計・`GET /api/v1/environments`・カンバンカード構築を実行したとき, Then `env_policy` も監視側プロセスの環境判定もセッションの `env_type` へ流し込まれず、環境監視では `env_type="unknown"` / `by_env_type.unknown` 計上 / `boundary_checks["docker_isolation"]` が `ESCAPE_DETECTED`（`[ERR-ENV-005]`、Fail-Closed隔離、`HC-76-01` 案A確定）となり、カンバンカードおよび `gui/app.js` は `"local-vm"` と誤認表示せず `"unknown"` / `"-"` を表示すること。
- [x] **AC-4:** Given `repositories[0]` が `antigravity` / `model_name="gemini-4-neon"` / `thinking_level="high"`（かつ `startup_opts` も同値）で `stage_agents["B3-Detail"]` に `pi` / `model_name="ternary-bonsai-2.5-27b"`（`thinking_level` 省略→`pi` 既定 `"default"`）および `stage_agents["B4-Impl"]` に `pi` / `model_name="ternary-bonsai-2.5-27b"` / `thinking_level="medium"` が設定された状態, When `CHK-03` を (a) `B3-Detail` 実コマンド `--model "ternary-bonsai-2.5-27b"`（`--thinking` なし）, (b) `B4-Impl` 実コマンド `--model "ternary-bonsai-2.5-27b" --thinking "medium"`, (c) `B4-Impl` 実コマンド `--model "ternary-bonsai-2.5-27b" --thinking "low"` で実行したとき, Then `resolve_expected_stage_agent()` は `stage_agents` 定義時に `startup_opts` を継承せず、(a) と (b) は **`MATCH`**、(c) は **`MISMATCH`** を返すこと。
- [x] **AC-5:** Given プロバイダ定義が `autonomous_config.json`（または `build_provider_cli_spec()` 軽量投影）に存在する状態, When `extract_worker_cli_model_and_thinking()` および `CHK-03` を以下の各ケースで実行したとき: (a) `local-llm` 明示モデル `ollama run qwen2.5-coder "..."` vs 不一致 `deepseek-r1`、(b) `local-llm` 空モデル（`default_model="codellama"` 展開）`ollama run codellama "..."`、(c) `llama-server` 明示モデル `HTTP POST http://127.0.0.1:8080/v1 (ternary-bonsai-2.5-27b)` vs 空モデル `HTTP POST http://127.0.0.1:8080/v1 ()`、(d) 値内スペース・`=` 区切り・クォート有無（例: `--model "Orchestrator (Gemini 4 Neon)"`、`--model="sonnet"`、`--llm-model custom-x`、`--reason=high` のカスタムテンプレート）、(e) `provider_cfg=None`, Then (a)〜(d) は正確に値抽出・一致/不一致判定を行い、(e) は例外を出さず `model_extractable=False, thinking_extractable=False` を返すこと。
- [x] **AC-6:** Given `config_obj.get("parse_error")` が存在する場合、または対象AIワーカー実コマンド（`worker_review_gate` 除外後）から期待モデル（非空かつ `model_extractable=True`）・期待思考レベル（非 `default` かつ `thinking_extractable=True`）が抽出できない状態, When `CHK-03` を実行したとき, Then `parse_error` 時は無言 `MATCH` にせず **`MISMATCH`** を返し、未抽出時は **`MISMATCH`**（`HC-76-02` 案A確定）を返すこと。
- [x] **AC-7:** Given `autonomous_daemon.py` の `execute_stateless_worker_stage()` がワーカーを実行する状態, When `append_raw_command_audit()` で開始/完了レコードが書き込まれたとき, Then レコードに `stage_key` と `agent_provider`（`resolved_provider_for_cli`）がマスク済みで記録され、`worker_review_gate` が `latest_worker_command` から除外され、かつ既存テスト（OS実PID `--model-name opus` 不一致で `MISMATCH`、`execution_scope="docker-container"` 維持）が破壊されないこと。
- [x] **AC-8:** Given `PBI-072` の設計書差分・全行直上平易コメント規則準拠実装・新規/更新テスト・RTM更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべて終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`）
  - 基本設計: `docs/02_basic_design/02_functional_specification.md`, `03_external_interface_specification.md`（`EXT-AUT-003`, `EXT-AUT-004`, `EXT-AUT-005`, `ERR-VAL-006`, `ERR-ENV-005`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`（`MOD-AUT-001`, `MOD-AUT-002`）, `02_internal_interface_specification.md`, `03_program_specification.md`, `05_file_format_specification.md`, `06_data_structure_specification.md`, `07_screen_specification.md`（`SCR-010`, `SCR-013`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **影響するソースコード・フロントエンド・テスト:**
  - Python: `scripts/autonomous_config_ssot.py`, `scripts/sandbox_monitor.py`, `scripts/autonomous_daemon.py`, `scripts/autonomous_gui_server.py`, `scripts/raw_telemetry_collector.py`
  - SPA: `gui/app.js`（L604, L1493-1499, L1552）
  - テスト: `tests/test_autonomous_config_ssot.py`, `tests/test_autonomous_ops_gui.py`, `tests/test_raw_telemetry_monitoring.py`, `tests/test_hybrid_split_stage_workflow.py`（および必要に応じ新規テスト）
- **DB/外部IF変更の有無:** `env_type` / `env_policy` の非正規値（`"local-http"`, `"docker-container"`）を廃止し3値へ統一する破壊的整理（後方互換なし）。`GET /api/v1/environments` の不正 `env` クエリは HTTP 400 `[ERR-VAL-006]`、`by_env_type` に `unknown` を追加。`GET /api/v1/raw-telemetry` 内部の `config_raw.daemon.agent_providers`（軽量CLI仕様投影）および `raw_command_audit.jsonl` の任意項目（`stage_key`, `agent_provider`）を追加する。Marp MCP サーバー（`src/`）・テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC36`, `REQ-FNC-014-AC25`, `REQ-FNC-015-AC14`（`REQ-FNC-013`, `REQ-FNC-014`, `REQ-FNC-015`）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`（`PRG-AUT-010`, `FN-AUT-205`〜`208`, `INT-AUT-205`〜`208`）
- **追加・更新したテストID:** `TEST-ST-059`, `TEST-ST-060`（`[B1-Req]`）、`TEST-IT-047`, `TEST-IT-048`（`[B2-Arch]`）、`TEST-UT-058`, `TEST-UT-059`, `TEST-UT-060`（`[B3-Detail]`）
