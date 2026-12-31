---
pbi_id: "PBI-095"
title: "Mistral Vibe CLIプロバイダの正式追加とプロバイダ定義・CLI解決・プロンプト安全性のSSOT堅牢化"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [97]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-079", "TEST-ST-080", "TEST-IT-065", "TEST-IT-066", "TEST-UT-085", "TEST-UT-086", "TEST-UT-087"]
---

# [PBI-095] Mistral Vibe CLIプロバイダの正式追加とプロバイダ定義・CLI解決・プロンプト安全性のSSOT堅牢化

> 関連 GitHub Issue: [#97 - feat: Mistral Vibe CLIプロバイダを追加しMistral 5 Flash／Nanoを工程別に選択可能にする](https://github.com/N-Y-Public/marp-slide-mcp/issues/97)

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

2026年12月に公開された新しい外部生成AIモデル2種類を、既存の公式コマンドライン実行ツール経由で自律開発基盤の選択肢へ加える要望が上がっている。現在は組み込み済みの連携先が8種類にとどまり、管理画面のリポジトリ既定・工程別割り当て・切り替え先のいずれでもこれら2モデルを選べない。また、既存の簡易上書き手段で代用すると、選べるモデルや思考段階の事前検証、管理画面での連動表示、導入前の診断案内、実行履歴の自動照合といった既存統制から外れてしまう。加えて、対象モデルは公開試験版として提供されており、データ保持条件や仕様変更のリスクを運用者へ明確に伝える必要がある。さらに、既存の基盤内には連携先一覧や実行コマンド名が複数箇所に分散して固定記述されており、今後の連携先追加でも不整合が起きやすい構造が残っている。

### 作業内容

自律開発ハーネスとしての堅牢性と単純さ、および定義の単一化を最優先とし、組み込み連携先を8種類から9種類へ拡張する。具体的には、新しい連携先とその2種類の試験版モデルおよび対応する思考段階3種類（低・高・最大）と既定値の組み合わせのみを正式登録し、未対応の思考段階や未登録モデルは設定保存・管理画面・工程検証の各経路で一律に拒否する。なお、起動画面はすでに重複入力を廃止し設定正本の読み取り専用概要表示へ一本化されているため、その単一正本原則を維持しつつ保存・再読込後の反映を確認する。併せて、既存基盤に散在する実行ファイル名の固定対応表や操作説明の古い一覧を、正本カタログからの自動導出へ統合して将来のズレを防止する。外部由来文字列（課題タイトル等）がコマンド解釈を壊す恐れへの安全策、導入診断での導入・認証確認案内、公開試験版としてのデータ取扱い注意書き、設計図書・追跡表・自動テストの更新までを一貫して整備する。なお、本作業環境には実機の外部ツール本体および有料契約が接続されていないため、実機での動作確認・既知不具合の再現確認・有料試験実行は未検証事項として切り出し、手動確認手順を文書化する。

### 未対応時の影響・実害

本対応を行わない場合、新モデルを試す運用者が統制外の簡易上書きを使うことになり、未対応の思考段階の誤指定による実行失敗、管理画面での設定不整合、導入不足や認証不足の原因見落としが発生する。また、公開試験版のデータ保持条件に関する注意が案内されないまま機密リポジトリで利用してしまう運用リスクが残る。さらに、連携先一覧の二重管理や外部文字列のコマンド展開リスクを放置すると、今後の連携先追加のたびに不具合が再発し、安全性の低下を招く。

### 実施による効果

運用者は既存の承認・監査・隔離・検証の統制を維持したまま、管理画面および設定ファイルの双方から新しい連携先と2種類のモデルを工程単位で安全に選択・保存・診断できるようになる。定義の単一化と外部文字列の安全な引き渡しにより、今後の連携先追加時の保守負担と設定不整合・実行事故のリスクを構造的に低減できる。また、公開試験版モデルの注意点と未検証項目の手動確認手順が明文化されるため、情報管理と導入判断の透明性が高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):**
  - メンテナー（24H365D自律開発デーモンと運用GUIで、リポジトリ既定・工程別 `stage_agents`・エスカレーション先のプロバイダ／モデル／思考レベルを選択する立場）
  - 外部コントリビューター（自身のMistralアカウント／APIキーで同じ構成を再現する立場）
  - AIエージェント（Stage A、Stage B分割6工程、独立レビュー2工程のワーカーとして起動される立場）
- **〜したい (I want to):**
  - 組み込みプロバイダ `mistral-vibe`（表示名: `Mistral Vibe CLI (vibe)`）をSSOT同期の下で9件目として正式追加し、`mistral-5-flash` / `mistral-5-nano` と許可思考レベル `default` / `low` / `high` / `max` のみを全検証経路で安全に扱えるようにしたい。
  - 併せて、ハーネス内のプロバイダ関連のハードコード（CLIバイナリ先頭トークン判定辞書、GUI未取得時フォールバック配列、CLI `--agent-provider` ヘルプ文字列）と外部由来タイトル文字列のシェル展開リスクを、シンプルかつSSOT準拠の構造へ整理したい。
- **なぜなら (So that):**
  - `custom` プロバイダ上書きに頼らず、ホワイトリスト検証（`ERR-VAL-006`）・GUI連動選択（`SCR-011-C02` 集約）および正本サマリー反映（`SCR-012-C03`）・プリフライト導入/認証確認案内・`CHK-03` 抽出・監査台帳・独立レビューの既存統制を100%維持しつつ、Mistral 5 Flash／Nanoを安全に評価・運用でき、かつ将来のプロバイダ追加時のドリフトを排除できるため。

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

#### (A) プロバイダ定義追加とSSOT同期（9プロバイダ化）

1. **`mistral-vibe` プロファイルの正式登録（完全一致同期）**:
   - `scripts/autonomous_config.json`（`daemon.agent_providers`）および `scripts/autonomous_daemon.py`（`get_default_agent_providers()`）の双方に、以下の同一構造で `mistral-vibe` を追加する（組み込みプロバイダ総数は **8件 → 9件**）。
   - `display_name`: `"Mistral Vibe CLI (vibe)"`
   - `execution_mode`: `"cli"`
   - `env_var`: `"MISTRAL_VIBE_CLI_PATH"`（Vibe自身の `VIBE_*` 名前空間との衝突を回避）
   - `binary_candidates`: `["vibe", "vibe.exe", "vibe.cmd"]`
   - `_get_os_standard_cli_paths("mistral-vibe")` へ `uv tool install` の標準配置先（`~/.local/bin/vibe`、Windows `%USERPROFILE%\.local\bin\vibe.exe` / `vibe.cmd`）を追加する。
   - `default_model`: `"mistral-5-flash"`（※リポジトリ既定 `active_agent_provider` および推奨ハイブリッドプリセットは変更しない）
   - `default_thinking_level`: `"default"`（`--thinking` フラグを付与せずモデル既定 `high` に委譲）
   - `model_flag_template`: `'--model "{model_name}"'`
   - `thinking_level_flag_template`: `'--thinking "{thinking_level}"'`
   - `models`（全3件とも `thinking_levels: ["default", "low", "high", "max"]`, `default_thinking_level: "default"`）:
     - `{"id": "mistral-5-flash", "display_name": "Mistral 5 Flash (Preview)"}`
     - `{"id": "mistral-5-nano", "display_name": "Mistral 5 Nano (Preview)"}`
     - `{"id": "", "display_name": "CLI既定モデル"}`
   - 未対応思考レベル（`medium` / `xhigh` / `none` / `off`）および未登録モデルIDは、`validate_provider_model_and_thinking()`・`validate_stage_agents_config()`・`PUT /api/v1/config/repositories`（`EXT-AUT-004`）で `[ERR-VAL-006]` 拒否する。なお `validate_daemon_start_params()`（`scripts/daemon_process_manager.py` L173-186）は `HC-72-02` 案B-1 に従い `agent_provider` / `model_name` / `thinking_level` キー自体の送信を `unknown_keys` として `[ERR-VAL-006]` 拒否する現行契約を維持する（設定ファイル上での不正値サイレントフォールバック L309-334 の挙動は本PBIでは現行互換を維持し、`PUT` 境界・検証関数側で確実に拒否する）。
   - `install_guide` には、公式導入方法（`uv tool install mistral-vibe`）、サインインまたはAPIキー設定、Flash／Nano利用に有料プランが必要になり得ること、`vibe --version` での版確認、バイナリ検出のみでは認証状態・プラン可否を保証できないため対話起動 `/model` で確認すべき旨、Public Preview およびデータ収集オプトアウト／Zero Data Retention対象外である注意、APIキー・認証情報を設定・リポジトリ・ログへ保存しない注意を記載する。
   - **承認済み決定（`HC-97-01` 案A / 旧 `ASM-001`）**: `vibe` の実機 `/model` 出力を確認できないため、Issue #97記載および公開情報に基づくエイリアス `mistral-5-flash` / `mistral-5-nano` を暫定登録する（`mistral-5-0-flash` / `mistral-5-0-nano` 等の版付き表記との実機突合は手動確認項目として記録する）。
2. **プロバイダ定義の既存ハードコード排除（SSOT単一導出）**:
   - `scripts/autonomous_daemon.py`（L6918, L6928, L6935-L6944, L7021）に重複ハードコードされた先頭バイナリ集合・`token_map` を廃止し、`daemon.agent_providers` と `get_default_agent_providers()` の `binary_candidates` から単一導出するヘルパー関数へ置き換える。その際、`str.split()[0]` によるスペース含み引用パスの誤分割を防ぎ（クォート対応の先頭トークン抽出）、`{cli_bin}` を優先判定し、候補名が万一複数プロバイダ間で重複した場合の優先順位（既定定義順で先勝ち）を明文化する。
   - `gui/app.js`（L2059）のカタログ未取得時8プロバイダ固定フォールバック配列を廃止し、`appState.providerCatalog` のみを正本として参照する（カタログ未取得時は選択中キーまたは空状態のみを表示し、ハードコード一覧を持たない設計へ単純化）。
   - `scripts/autonomous_dev_loop.py`（L2117）の `--agent-provider` ヘルプ文字列（現状5プロバイダのみ固定列挙）を、循環インポートが発生しないことを検証した上で `get_default_agent_providers().keys()`（または軽量共通定数）から動的導出する。
   - 既存コード内コメントに残る「8プロバイダ」表記（`scripts/autonomous_daemon.py` L730、`scripts/daemon_process_manager.py` L192）を実態へ同期する。
3. **GUI連動表示の現行単一正本原則（`PBI-063`）との整合整理**:
   - 元Issue #97 第4.1節は「デーモン起動ドロワーでの連動表示」に言及しているが、`SCR-012-C03`（`gui/index.html` L564-591）は `PBI-063` により重複選択欄が廃止済みであり、読み取り専用サマリー（`#daemon-summary-provider`, `#daemon-summary-model`, `#daemon-summary-thinking`）＋ `SCR-011` 誘導ボタンへ一本化されている。
   - 本PBIでは単一正本原則を維持し、`SCR-012-C03` へ重複入力欄を復活させない。連動選択UIは `SCR-011-C02`（リポジトリ既定・工程別 `stage_agents`・エスカレーション先）に集約し、保存・再読込後に `SCR-012-C03` の読み取り専用サマリーへ `mistral-vibe` / 選択モデル / 選択思考レベルが正しく反映されることを検証対象とする。

#### (B) ワーカーコマンド定義と実行安全性・統制整合

1. **全11キーの `worker_commands` 定義**:
   - 既存プロバイダと同一の全11キー（`stage_a`, `review_gate`, `review_ai`, `stage_b`, `stage_b1_req`〜`stage_b6_rtm`, `stage_b_review`）を定義し、プロンプト本文は既存プロバイダ共通の `_build_split_stage_worker_commands()` および `build_independent_review_prompt()` を流用する（SSOT維持）。
   - コマンド形式は、公開公式仕様（`mistralai/mistral-vibe` `docs/programmatic-mode.md`）で受理が確認されたフラグおよび `HC-97-03` 案B確定に基づき以下とする：
     - `"{cli_bin}"{model_args}{thinking_args} --trust --auto-approve --prompt-file "{prompt_file}"`
   - `--max-price` は設定側価格情報に依存し厳密な上限保証にならないため設定しない。
   - **承認済み決定（`HC-97-02` 案A / 旧 `ASM-002`）**: 本環境には `vibe` 実機が未導入のため、実機 `vibe --help` のフラグ順序、`--trust` が信頼済みフォルダへ永続登録されないこと、プロジェクト側 `.vibe/` 設定でモデル・ツール権限が上書きされないこと、管理者設定で `--auto-approve` が無効化された場合の非滞留ログ出力、および `mistralai/mistral-vibe#1993` 再現有無は「未検証・既知の制限」および任意手動スモーク手順として設計書・`README.md` へ記録する。
2. **`--prompt-file` 最小契約と外部由来文字列のシェルクォート安全性（`HC-97-03` 案B確定）**:
   - 現状の `scripts/autonomous_daemon.py`（L7038）は `issue_title` 内の二重引用符のみ単一引用符へ置換しており、POSIX `shell=True`（L7202/L7224）の二重引用符内では `$`・`` ` ``・`\` が展開される脆弱性がある。
   - `mistral-vibe` の `--prompt-file` 方式採用時の最小契約を以下と定める：
     - `effective_template` が `{prompt_file}` を含む場合のみ、プロンプト本文をUTF-8の一時ファイル（`tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", prefix="marp_vibe_prompt_", suffix=".txt", delete=False)`）へ書き出し、そのパスを `{prompt_file}` へ展開する（プロンプト本文はシェルコマンド文字列へ一切展開しない）。
     - 一時ファイルは `try ... finally` で実行終了・例外・`SIGTERM` 時のいずれでも確実に削除する（削除失敗時は例外を握り潰さず警告ログ記録、SIGKILL 等の強制終了で残留した場合は OS 一時領域の接頭辞 `marp_vibe_prompt_*.txt` で手動清掃可能とする）。
     - **Q-09 保護**: `append_raw_command_audit()`（L7156, L7311）の `command_raw` および生コンソールログへホスト固有絶対パスやプロンプト本文を露出させないよう、監査記録時には一時ファイルパスを `<prompt_file>` プレースホルダへ置換（既存 `mask_sensitive_text` 併用）して記録する。`--model` および `--thinking` フラグはそのまま残るため `CHK-03`（`extract_worker_cli_model_and_thinking()`）の抽出契約は維持される。
     - **既存他プロバイダの扱い**: 本PBIでは変更最小化と回帰防止のため `mistral-vibe` のみを `--prompt-file` 方式とし、他プロバイダ横断の `shell=False` 化は後続 Issue **#106** へ切り出し済み。
3. **終了コード・JSON抽出・プリフライト・監査整合**:
   - 終了コード `0`（完了）、`1`（`usage_error`/`config_error`）、`2`（`infrastructure_failure`）、`3`（`turn_limit`/`token_limit`/`price_limit`/`deadline`/`terminated`/`length`/`refusal`）、および公式文書記載の `4`（`aborted`、`--agent-socket` 用）を既存の `returncode == 0` 成功判定・非ゼロ失敗/隔離/エスカレーション経路（`evaluate_independent_review_result()` L1941-1956、`review_ai` L9000-9050、`stage_b_review` L10145-10200）へ確実に接続し、非ゼロを成功扱いしないことをテスト検証する。
   - 独立レビュー2工程（`review_ai` / `stage_b_review`）で、最終出力から `parse_independent_review_output()`（`scripts/autonomous_dev_loop.py` L1595）および `evaluate_independent_review_result()`（L1929）を通じて既存契約の ` ```json ... ``` ` ブロックを抽出できることをモック実行で検証する。
   - プリフライト（`scripts/daemon_process_manager.py` L443-446, L524-526, L543-545）は、`cli_available == False` 時に空成功へフォールバックせず `install_guide` を含む案内を返し、かつ `cli_available == True` 時でも「バイナリ検出だけでは認証状態およびプランによるモデル利用可否を保証できないため、対話起動の `/model` で確認すること」を `cli_guidance` へ明記する。**承認済み決定（`HC-97-04` 案A / 旧 `ASM-004`）**: スキーマ追加を避け、既存 `install_guide` と `cli_guidance` のみで実現する。JSON/Python 二重定義の単一正本統合は後続 Issue **#105** へ切り出し済み。
   - `CHK-03` および生テレメトリ投影（`scripts/raw_telemetry_collector.py` L1335-1354, L2238-2371 + `scripts/autonomous_config_ssot.py` の `build_provider_cli_spec()` / `extract_worker_cli_model_and_thinking()`）は、`model_flag_template` と `thinking_level_flag_template` から `--model` / `--thinking` を正本駆動で抽出・照合し、プロンプト本文や認証情報を含めない既存性質を維持する。

#### (C) Preview注意喚起・既知問題記録・文書/テスト/RTM同期

1. **Previewモデル注意喚起と実機スモーク手順の文書化**:
   - `README.md` および運用GUI導入案内（`install_guide`）に、以下の4項目を過不足なく明記する：
     1. Mistral 5 Flash／NanoはPublic Previewであり、挙動・価格・提供条件が予告なしに変わり得ること。
     2. データ収集オプトアウト／Zero Data Retentionの対象外とされるため、非公開リポジトリや機密情報を含む作業前に最新公式条件を確認すること。
     3. 参照したVibe CLI文書バージョン（`v3.2.9` 公開時点 2026-12-23、実機確認未了）およびモデルエイリアス確認日（2026-12-30、実機 `/model` 未確認）。
     4. 有料利用を伴うため通常CIでは実行しない任意の実機スモークテスト手順（Flash／Nano双方の選択と少なくとも1工程実行、`vibe --help`、`--trust` 非永続/非上書き確認、管理者 `--auto-approve` 無効化時挙動、`#1993` コンパクション確認）。
   - **既知問題 `mistralai/mistral-vibe#1993`（および関連 `#1992`）の扱い**:
     - 本環境では実機・API契約不在のため `mistralai/mistral-vibe#1993`（長時間実行コンパクション時の `reasoning_effort: none` によるFlash 400エラー）の再現確認は実施不可。公開検索上でも解消確認が得られていないため、「未検証・既知の制限」として設計書・`README.md` に明記し、実機確認時の確認手順（再現有無・最低対応バージョン・回避策）を記録する。黙って解決済み／成功扱いにしない。
2. **設計図書・RTM・既存テストの9プロバイダ同期**:
   - 要件定義書・基本設計書（構成/機能/外部I/F）・詳細設計書（構造/内部I/F/プログラム/画面仕様）・テスト仕様書・テスト成績書・RTMをPBI工程順に差分更新し、「8プロバイダ」「全8種」等の件数・一覧記述を実態（9プロバイダ）へ同期する。
   - 既存テストを更新し、全9プロバイダのSSOT一致および新規境界/異常/セキュリティ観点を検証する：
     - `tests/test_per_stage_agent_selection.py`（L102-105 の8件固定集合を9件へ更新）
     - `tests/test_autonomous_config_ssot.py`（L261 等の8件固定検証を9件へ更新）
     - `tests/test_autonomous_dev_system.py`（L2023 の4プロバイダ固定ループを全非カスタムプロバイダへ拡張、L2622-2625 の8件固定集合を9件へ更新）
     - `tests/test_hybrid_split_stage_workflow.py`（L239 に `mistral-vibe` を追加）
     - `tests/test_env_type_and_chk03_ssot.py`（`mistral-vibe` の `--model`/`--thinking` 抽出・照合を追加）
     - `tests/test_preserve_stage_agents_on_gui_daemon_start.py`（プリフライト・サマリー反映の回帰確認）
     - `mistral-vibe` 専用の単体・結合・セキュリティテスト（新規追加または該当テストファイルへ追記）
   - 後続バックログ切り出し（`SHOULD-5`）：① `daemon.agent_providers` の JSON/Python 二重管理の単一正本統合（Issue **#105** 起票済み）、② 全CLIプロバイダ横断の `shell=False` 実行化（Issue **#106** 起票済み）。

### 2.2 やらないこと (Out of Scope)

- MCPサーバー本体（`src/index.ts`）への変更、およびMistral VibeをMCPクライアントとして接続する手順整備。
- Mistral APIへの直接HTTP接続プロバイダ（`llama-server` 方式の新設）およびオープンウェイトのローカル実行構成。
- リポジトリ既定プロバイダ（`active_agent_provider`）および推奨ハイブリッドプリセットへの `mistral-vibe` 組み込み。
- `SCR-012-C03`（デーモン起動ドロワー）への重複プロバイダ／モデル／思考レベル選択欄の復活（`PBI-063` の単一正本原則により読み取り専用サマリー維持）。
- 利用量・費用上限の管理基盤そのもの（`--max-price` の盲目的設定含む）。
- 全CLIプロバイダ横断の `shell=False` 化（Issue **#106** へ切り出し済み）および JSON/Python 二重定義の単一ファイル化（Issue **#105** へ切り出し済み）。
- 本環境（`vibe` 未導入・APIキー未設定）での実機有料スモークテストの自動実行。

### 2.3 曖昧さ4分類の整理と `HUMAN-CHECK` 決定記録

| 分類 | 検出内容 | 確定結果（旧仮定ID） |
| :--- | :--- | :--- |
| **【未定義】** | `vibe` 実機未導入のため `/model` が返す正確なエイリアス（`mistral-5-flash` vs `mistral-5-0-flash`）と `vibe --help` のフラグ順序が未確定 | `HC-97-01` 案A確定（旧 `ASM-001` 解消） |
| **【暗黙】** | `--trust` 非永続性、`.vibe/` 非上書き、管理者 `--auto-approve` 無効化時挙動、`#1993` 解消有無が実機未検証 | `HC-97-02` 案A確定（旧 `ASM-002` 解消） |
| **【矛盾】** | `scripts/autonomous_daemon.py` L7038 の二重引用符置換だけでは POSIX `shell=True` の `$`・`` ` `` 展開を防げず、Issue #97 3.5節の安全性要件を満たせない | `HC-97-03` 案B確定（旧 `ASM-003` 解消、後続 #106） |
| **【多義】** | JSON/Python完全一致契約の継続範囲、およびプリフライト認証確認注意のスキーマ格納方式（既存 `install_guide`/`cli_guidance` 活用 vs 新規キー追加） | `HC-97-04` 案A確定（旧 `ASM-004` 解消、後続 #105） |

- `HC-97-01` **案A確定**: モデルエイリアスは暫定で `mistral-5-flash` / `mistral-5-nano` とし、実機 `/model` 突合後に必要なら差分更新する。
- `HC-97-02` **案A確定**: 実機未検証4項目（`vibe --help`、`--trust` 非永続/非上書き、管理者 `--auto-approve` 無効時ログ、`#1993` 再現有無）は既知の制限および任意手動確認手順として記録する。
- `HC-97-03` **案B確定**: `mistral-vibe` のプロンプト引き渡しはシェル展開を構造的に遮断する一時ファイル `--prompt-file` 方式（`try ... finally` 削除・監査ログ `<prompt_file>` マスク）とし、他プロバイダの `shell=False` 化は Issue #106 へ切り出し済み。
- `HC-97-04` **案A確定**: JSON/Python完全一致契約は維持（単一正本統合は Issue #105 へ切り出し済み）し、プリフライトの認証・プラン確認注意は新規スキーマキーを追加せず既存 `install_guide` および `cli_guidance` で提示する。

## 3. 受け入れ基準 (Acceptance Criteria)

> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。

- [x] **AC-1:** Given `scripts/autonomous_config.json` と `get_default_agent_providers()` が読み込まれた状態, When 両者の `agent_providers` 定義を比較する, Then `mistral-vibe` を含む全9プロバイダ定義（全11キーの `worker_commands`, `models`, `thinking_levels`, `env_var: "MISTRAL_VIBE_CLI_PATH"`, `binary_candidates: ["vibe", "vibe.exe", "vibe.cmd"]`, `model_flag_template`, `thinking_level_flag_template`, `install_guide`）が1文字の差異もなく完全一致する。
- [x] **AC-2:** Given `mistral-vibe` がプロバイダとして選択された状態, When `SCR-011-C02` および `PUT /api/v1/config/repositories` でリポジトリ既定・工程別 `stage_agents`・エスカレーション先に `mistral-5-flash` または `mistral-5-nano`（あるいは `""`）と `default` / `low` / `high` / `max` を設定・保存・再読込し `SCR-012-C03` を表示する, Then 検証エラー0件で保存・再読込され、リポジトリ既定プロバイダや推奨ハイブリッドプリセットは既存値のまま変化せず、`SCR-012-C03` は重複入力を持たない読み取り専用サマリー（`#daemon-summary-provider`, `#daemon-summary-model`, `#daemon-summary-thinking`）へ設定値を正しく反映する。
- [x] **AC-3:** Given `mistral-vibe` が指定された状態, When (a) 未対応思考レベル（`medium`, `xhigh`, `none`, `off`）または未登録モデルID（`"unknown-model"`）を `validate_provider_model_and_thinking()`・`validate_stage_agents_config()`・`PUT /api/v1/config/repositories` へ渡し、(b) `validate_daemon_start_params()` へ廃止済みキー `agent_provider` / `model_name` / `thinking_level` を渡す, Then (a)(b) の全経路で `[ERR-VAL-006]` により拒否され、GUIカタログ上にも未対応思考レベル選択肢は表示されない。
- [x] **AC-4:** Given `mistral-vibe` のモックバイナリが利用可能な状態, When 全11キー（`stage_a`, `review_gate`, `review_ai`, `stage_b`, `stage_b1_req`〜`stage_b6_rtm`, `stage_b_review`）のワーカーコマンドを生成・モック実行する, Then `mistral-5-flash`/`high` 指定時は `--model "mistral-5-flash"` と `--thinking "high"` が展開され、`""`/`default` 指定時は対応フラグが省略され、`--max-price` は含まれず、既存契約の必須指示文言が `--prompt-file` が指す一時ファイル本文（`--prompt` 選択時はコマンド文字列）に含まれ、実行終了後に一時ファイルが削除されている。
- [x] **AC-5:** Given Issueタイトルに次の8種の危険入力（二重引用符 `"`・単一引用符 `'`・`$HOME`・バッククォート `` `echo x` ``・コマンド置換 `$(echo injected)`・セミコロン `;`・パイプ `|`・改行 `\n`）を含む状態, When `mistral-vibe` の `stage_a` ワーカーをモック実行する, Then シェルコマンドの破損および意図しないコマンド実行（注入マーカーファイル生成）が0件で、元のタイトル文字列が欠損せず一時ファイル本文（または安全エスケープ済みプロンプト）へ渡される。
- [x] **AC-6:** Given `mistral-vibe` ワーカーのモック実行が終了コード `1`・`2`・`3`・`4` を返す状態、または `review_ai` / `stage_b_review` が構造化JSONブロックを返す状態, When デーモンが結果を処理する, Then 非ゼロ終了コードはいずれも成功扱いにならず失敗/隔離/エスカレーション経路へ接続され、終了コード `0` の独立レビュー出力からは `parse_independent_review_output()` および `evaluate_independent_review_result()` により `review_ai`（観点1〜6）および `stage_b_review`（観点1〜7）の契約JSONが正常抽出される。
- [x] **AC-7:** Given `mistral-vibe` が未導入の状態または導入済みの状態, When `GET /api/v1/daemon/status`（`?provider=mistral-vibe` および工程割当あり）と `build_daemon_preflight_report()` を実行する, Then 未導入時は空成功へフォールバックせず `cli_available: false` と導入案内（`uv tool install mistral-vibe`、`MISTRAL_VIBE_CLI_PATH`、`vibe --version`）を返し、導入済み時も `cli_guidance` に「バイナリ検出だけでは認証状態・プラン利用可否を保証できないため対話起動の `/model` で確認する」旨を含み、応答・ログに認証情報およびホスト絶対パスが0件である。
- [x] **AC-8:** Given `mistral-vibe` の実行監査レコード（`raw_command_audit.jsonl`）と設定軽量投影（`build_provider_cli_spec()`）, When `CHK-03`（`extract_worker_cli_model_and_thinking()`）を実行する, Then `--model` および `--thinking` の値が正本テンプレート駆動で正確に抽出・照合され、投影・監査データにプロンプト本文・認証情報・一時ファイルのホスト固有絶対パス（`<prompt_file>` へマスク済み）が混入しない。
- [x] **AC-9:** Given `scripts/autonomous_daemon.py`・`gui/app.js`・`scripts/autonomous_dev_loop.py` のSSOT単一導出改修後の状態, When ソースコードを静的検証および単体テストする, Then ハードコードされたバイナリ先頭トークン辞書（`token_map`）・`gui/app.js` の8プロバイダ固定配列・`--agent-provider` の固定5件ヘルプ文字列・`8プロバイダ` の旧コメントが排除され、正本プロバイダ定義から全9プロバイダが動的導出され、循環インポートなしで `--help` が終了コード `0` で動作する。
- [x] **AC-10:** Given `README.md` および設計図書群が更新された状態, When 記載内容とテスト・RTMを検証する, Then `README.md` と `install_guide` に「Public Previewの注意」「データ収集オプトアウト／Zero Data Retention対象外の注意」「参照CLIバージョン `v3.2.9` およびエイリアス確認日 `2026-12-30`」「`mistralai/mistral-vibe#1993` 未検証・既知制限」「任意の実機スモークテスト手順」の5項目が記載され、PII・秘密情報・ホスト絶対パス混入が0件、Docker内 `python3 -m unittest discover -s tests -p "test_*.py"`・`npm run build`・`verify_rtm.py` がすべて終了コード `0`（断絶0件）となる。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:**
  - `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014` 差分）
  - `docs/02_basic_design/01_system_architecture.md`, `02_functional_specification.md`, `03_external_interface_specification.md`（9プロバイダ表記・`EXT-AUT-004`/`005`/`006`・`ERR-VAL-006`/`ERR-ENV-004` 差分）
  - `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`, `07_screen_specification.md`（プロバイダSSOT導出・`mistral-vibe`・`--prompt-file` 最小契約・プリフライト案内差分）
  - `docs/04_test/01_test_specification.md`, `02_test_report.md`
  - `docs/05_traceability/01_traceability_matrix.md`
- **実装・文書変更予定ファイル（Stage B-4以降）:**
  - `scripts/autonomous_config.json`
  - `scripts/autonomous_daemon.py`
  - `scripts/daemon_process_manager.py`
  - `scripts/autonomous_dev_loop.py`
  - `gui/app.js`
  - `README.md`
  - `tests/test_per_stage_agent_selection.py`
  - `tests/test_autonomous_config_ssot.py`
  - `tests/test_autonomous_dev_system.py`
  - `tests/test_hybrid_split_stage_workflow.py`
  - `tests/test_env_type_and_chk03_ssot.py`
  - `tests/test_preserve_stage_agents_on_gui_daemon_start.py`
  - （新規または追記）`mistral-vibe` 専用単体・結合・セキュリティテスト
- **DB/外部IF変更の有無:**
  - DB変更なし。
  - 外部CLI連携先（`mistral-vibe` / 環境変数 `MISTRAL_VIBE_CLI_PATH`）を追加。既存APIエンドポイント構造および `daemon.agent_providers` スキーマは維持し、カタログ・プリフライト応答に9件目および認証確認案内を反映。
- **実環境制約:**
  - 本作業VMには `vibe` バイナリおよびMistral有料アカウントが存在しないため、実機検証はモック実行と公開公式仕様（`mistralai/mistral-vibe` `v3.2.9` / `docs/programmatic-mode.md`）で担保し、実機必須項目は未検証・任意手動手順として明示する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **Stage A 独立レビュー履歴:** `REV-SA-PBI-095-001`（`REJECT`：`MUST-1`〜`3`・`SHOULD-1`〜`4` 是正済み）→ `REV-SA-PBI-095-002`（`REJECT`：`MUST-4` `build_daemon_preflight_report()` 是正済み）→ **人間承認完了**（`HC-97-01` 案A、`HC-97-02` 案A、`HC-97-03` 案B［後続 #106］、`HC-97-04` 案A［後続 #105］）
- **Stage B 最終独立レビュー履歴:** `REV-SB-PBI-095-001`（`ROLE-QA` / `REJECT`：`befb117`、`MUST-1`〜`3`・`SHOULD-1`・`NITS-2` を追加コミット `f95d722`・`6ede357`・回復 `8d55e44` で是正）→ `REV-SB-PBI-095-002`（`ROLE-QA` / **`PASS`**、審査対象 `8d55e44094250c5707b68ad82486b6394f3a3193`、`MUST=0`, `HUMAN-CHECK=0`, `SHOULD=1`［既存 Issue `#106`］, `NITS=2`）
- **追加・更新した要件ID:** `REQ-FNC-013-AC45`, `REQ-FNC-014-AC32`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`（`INT-AUT-240`〜`241`, `FN-AUT-240`〜`241`, `ADR-020`）
- **追加・更新したテストID:** `TEST-ST-079`, `TEST-ST-080`, `TEST-IT-065`, `TEST-IT-066`, `TEST-UT-085`, `TEST-UT-086`, `TEST-UT-087`
