---
pbi_id: "PBI-074"
title: "ID正規表現・Q-09衛生検査・PBI/AC検証・完了レジューム判定のSSOT統合"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [78]
related_req_ids: ["REQ-FNC-010", "REQ-FNC-013", "REQ-NFR-005", "REQ-NFR-007"]
related_mod_ids: ["MOD-DOC-001", "MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-063", "TEST-ST-064", "TEST-IT-050", "TEST-IT-051", "TEST-UT-064", "TEST-UT-065", "TEST-UT-066"]
---

# [PBI-074] ID正規表現・Q-09衛生検査・PBI/AC検証・完了レジューム判定のSSOT統合

> 関連 GitHub Issue: [#78 - fix: ID正規表現・Q-09ホストパス検出・PBI/AC検証・レジューム判定の複数スクリプト間矛盾バグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/78)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発基盤の品質ゲートでは、設計図書の識別子規則、機密・端末固有パス・許可外文字の混入防止、バックログ項目の記載要件、および完了状態の判定を、複数の検証処理とコミット前検査でそれぞれ個別に実装している。
- そのため、規則の正本と各検査処理の間で判定基準が食い違い、正しい識別子が追跡漏れになる事象、端末固有パスや秘密鍵や許可外文字がコミット前検査を素通りして後工程で初めて失敗する事象、および完了済みのバックログ項目が表記揺れによって完了再開されない事象が発生している。

### 作業内容
- 後方互換性よりも、自律開発基盤としての堅牢性とシンプルな設計を優先する方針のもと、識別子規則、混入防止の検出パターン、禁止曖昧語、バックログ項目検証、および完了状態判定の定義を単一の共通モジュールへ集約し、正本ルール文書から動的に読み込む構成へ統一する。
- コミット前検査、文書構文検査、追跡性検査、工程移行ゲート検査、公開前安全検査、引き継ぎ文書検査、レポート生成のマスク処理、および完了再開判定が、すべて同じ単一基準を呼び出すように変更する。
- 既に現行のマスター設計図書で使われていない旧互換の特例定義を整理し、表記揺れや本文誤一致による誤判定をなくす。

### 未対応時の影響・実害
- 正当な業務要件や制約事項、および連番が増えた新しい識別子が追跡検査から取りこぼされ、仕様とテストの整合保証が機能しないリスクが継続する。
- コミット時点で阻止されるべき端末固有パスや秘密鍵、許可外文字が作業履歴に混入し、後工程での手戻りや公開情報への漏洩リスクが高まる。
- 完了済み項目の再開判定が失敗すると、完了済みの開発作業を再実行する無駄や自律運用の停止が発生する。

### 実施による効果
- すべての品質検査と安全検査が唯一の正本ルールで一貫して動作し、工程間の判定矛盾および検査の抜け穴を構造的に解消できる。
- 重複していた検出パターンや検証分岐が単一モジュールへ集約されて見通しが良くなり、今後のルール変更時も1箇所の更新で全工程へ漏れなく反映できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律型コーディングエージェントハーネスを運用するリポジトリメンテナー（`ROLE-MAINTAINER`）、品質保証担当（`ROLE-QA`）、および各工程ワーカーエージェント
- **〜したい (I want to):** ID採番体系・Q-09衛生検査（ホスト固有絶対パス・秘密鍵ヘッダ・ハングル文字・認証トークン）・禁止曖昧語・PBI/AC構文・Stage B完了レジューム判定の検証ロジックを単一の正本モジュール（SSOT）および正本ルール文書動的読込へ統合したい
- **なぜなら (So that):** 後方互換の重複分岐や工程間の判定矛盾を排除し、違反の早期遮断（Fail-Fast）と正当な成果物の誤判定ゼロ化による堅牢でシンプルなハーネス基盤を実現するため

## 2. スコープと仕様概要 (What)
> **設計原則（メンテナー指示）**: **自立型コーディングエージェントハーネスとしての堅牢性とシンプルな設計を、後方互換性に対して優先する。** 旧互換の固定リスト・個別ハードコード正規表現・重複判定分岐は維持しない。
> ※ Issue #78 本文の行番号（`autonomous_daemon.py` L3519-L3521, L6181）は、現行HEADではそれぞれ L3823-L3825（`_PUBLISH_DIFF_HOST_PATH_RE`）, L6534-L6538（Stage B完了レジューム判定）に対応する。
> ※ Q-09自己抵触を避けるため、本書内ではホスト絶対パスやPEM秘密鍵ヘッダの具体リテラルをプレースホルダ／抽象表現で記載する。自動テストでの違反サンプル文字列はテストコード内で文字列連結生成する。

### 2.1 やること (In Scope)
1. **単一正本検証モジュール（`scripts/validation_rules_ssot.py`、標準ライブラリのみ依存）の新設**:
   - `scripts/autonomous_config_ssot.py` と同一パターン（循環インポート排除・最下層配置）で、以下の4領域の単一正本定義とCLIエントリポイントを提供する：
     1. **正本ルール文書動的ローダー**: `docs/00_project_charter/03_documentation_standard.md` の「禁止語リスト」および `docs/00_project_charter/04_id_numbering_rules.md` の「分類コード台帳」を読み込む `read_rule_table()`（現行 `verify_doc_syntax.py` L90 から移設・共用）。規約文書が存在しない場合や表が取得不能な場合は、無言フォールバックせず `[RULE-MISSING]` を含む `ValueError`（CLI実行時は終了コード `1`）で Fail-Closed 遮断する。
     2. **ID採番規則SSOT**: `04_id_numbering_rules.md` §2.1/§3.1 準拠の `FIXED_SUB`, `NO_SUB`, `LEDGER_KINDS`, `OWNER_TIERS`, `IGNORED_IDS`, `ID_PATTERN`、および派生正規表現（`PAT_PBI` 3〜4桁, `PAT_REQ` `BIZ|FNC|NFR|CON` + 3〜4桁, `PAT_MOD` / `PAT_PRG` / `PAT_INT` / `PAT_FN` 副種別2〜4文字 + 3〜4桁, `PAT_TEST` 3〜4桁, `PAT_TAG_TEST` 3〜4桁, `PAT_TAG_SPEC_LINE`, `PAT_SPEC_TOKEN`）と `judge_id()`。
     3. **Q-09衛生・機密検出・マスクSSOT（検出用とマスク用を責務分離導出）**:
        - 共通ルート接頭辞定数（Unix系 `Users`・`home`・`root` 領域接頭辞、および Windows系 全ドライブ文字＋バックスラッシュまたはスラッシュ区切り接頭辞。URLスキーム誤検知は否定後読み `(?<![A-Za-z0-9_])` で回避し、自己定義行の誤検知は文字列連結で回避）から、以下の2正規表現を単一ソースで分離導出する：
          - `HOST_PATH_PATTERN`（検出用）: 先頭セグメント一致で高速・網羅的に検出する（`[Q-09-PATH]`）。
          - `HOST_PATH_MASK_RE`（マスク用）: パス終端（空白・引用符・改行・括弧前）まで全体消費して `<masked-path>` へ置換し、パス後半（ユーザー名以降・ファイル名等）の露出を防ぐ（日本語ディレクトリ名を含む非空白文字も消費）。
        - `HANGUL_PATTERN`: Unicode Hangul 音節ブロック終端を含む `[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]`（`\ud7a3` / `\ud7af` 混在を統一）。
        - `PRIVATE_KEY_PATTERN`: PEM形式の秘密鍵開始マーカ（`BEGIN`〜`PRIVATE KEY` の区切り表記）を検出する正規表現。
        - `TOKEN_MASK_RE`: GitHub PAT（クラシック形式・Fine-grained形式）および `Bearer` 認証ヘッダ形式。
        - 共通走査関数 `scan_q09_violations(text)`（違反ラベル・行番号を返却）および stdin / staged-diff 検証用 CLI（`--check-added-lines`）。
     4. **PBI / AC 構造検証・完了判定SSOT**:
        - `parse_frontmatter()`（YAML Frontmatter を厳密に抽出し、本文への部分一致誤判定を根絶）。
        - `PBI_DIR_ALLOWED_STATUSES`, `REQUIRED_PBI_FM_KEYS`, `REQUIRED_PBI_HEADINGS`, `AC_LINE_PATTERN`, `AC_GWT_PATTERN`（単一行および次行継続の複数行 AC 記法を正規化したうえで `Given` → `When` → `Then` の出現順序を検査）。
        - `evaluate_pbi_ac_completion(content)`: Frontmatter `status` の厳密判定・達成済みAC（小文字 `x` または大文字 `X`）が1件以上・未達成AC（空白チェックボックス）が0件であることを一括判定。
        - `validate_pbi_content(..., rules_root: Optional[Path] = None)`: Frontmatter必須キー・値ドメイン（`pbi_id` 3〜4桁, `type`, `status`, `priority`, `related_issue_numbers`）、配置ディレクトリと `status` の整合、関連Issue引用ブロック整合、必須見出し、全AC行ごとの `Given→When→Then` 順序検証、正本 `rules_root` から動的読込した禁止曖昧語検査、Q-09衛生検査を一元実行。

2. **ID正規表現の統一（`verify_doc_syntax.py`, `verify_rtm.py`, および残存 `PBI-\d{3}` 4箇所［`HC-78-04`］）**:
   - `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py` L41-L77, L90 を `validation_rules_ssot.py` 参照へ切り替える。
   - `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` の個別ハードコード定義（L39-L57, L360 `PBI-\d{3}`, L1059-L1063 `verify_custom_files` の個別正規表現）を撤廃し、`validation_rules_ssot.py` の正規表現定数へ統一する。
   - `verify_custom_files()`（`verify_rtm.py` L1055-L1094）は前方追跡に加えて後方追跡（RTM内の未定義 `REQ`/`MOD`/`TEST` 参照エラー）も `PAT_REQ`/`PAT_MOD`/`PAT_TEST` 基準で統一検証する。
   - `verify_rtm.py` L41 の旧 `F` 副種別および L329 の旧互換集合（旧番号 `MOD-001`〜`004` および旧 `MOD-THEME-001`）を撤廃する（マスター設計書・全PBI Frontmatter ともに残存0件を確認済み）。
   - `REQ-BIZ-001`〜`004`（4件）・`REQ-CON-001`〜`002`（2件）が抽出対象に含まれることで発生する `docs/05_traceability/01_traceability_matrix.md` の追跡整合を、`HC-78-01` の決定に従って解消する。
   - 残存する 3桁固定 `PBI-\d{3}` ハードコード4箇所（`scripts/autonomous_dev_loop.py:356`, `scripts/generate_reports.py:333`, `scripts/autonomous_gui_server.py:1083`, `scripts/raw_telemetry_collector.py:1376`）を、`HC-78-04` の決定に従って `PAT_PBI`（3〜4桁）へ統一する。

3. **Q-09 検出・マスクロジックの統一（全6箇所＋`.githooks/pre-commit`）**:
   - `.githooks/pre-commit` L29 の旧 `FORBIDDEN_PATTERN` を廃止し、`git diff --cached -U0` の追加行を `python3`（不在時は `python`、いずれも不在時は明示エラーで終了コード `1` の Fail-Closed）経由で `scripts/validation_rules_ssot.py --check-added-lines` へ委譲し、ホスト絶対パス・秘密鍵・ハングル・認証トークンをコミット時点で一貫遮断する。
   - `scripts/autonomous_dev_loop.py` L60-L65（`HOST_PATH_PATTERN`, `HANGUL_PATTERN`）を `validation_rules_ssot.py` の再エクスポートへ置換し、`validate_document_file()`（L1650-L1721）も `scan_q09_violations()` を使用する。
   - `scripts/autonomous_daemon.py` L2405（ハングル置換）、L2505/L2509（`validate_handoff_report_file`、秘密鍵・トークン検査も同一関数で統合）、L3823-L3829（`_PUBLISH_DIFF_HOST_PATH_RE`, `_PUBLISH_PRIVATE_KEY_RE`, `_PUBLISH_HANGUL_RE`）を `validation_rules_ssot.py` 参照へ統一する。
   - `scripts/generate_reports.py` L43-L45（`_REPORT_PRIVATE_KEY_RE`, `_REPORT_HANGUL_RE`）および `_sanitize_report_cell()` を `validation_rules_ssot.py` 参照へ統一する。
   - `scripts/sandbox_monitor.py` L59-L68（`HOST_PATH_MASK_RE`, `TOKEN_MASK_RE`）を `validation_rules_ssot.py` のマスク用・トークン用定数参照へ統一する。

4. **PBI 検証ロジックおよび Stage B 完了レジューム判定の統一**:
   - `scripts/autonomous_dev_loop.py` L39-L58 のハードコード `FORBIDDEN_WORDS`（9語）を撤廃し、`validation_rules_ssot.py` 経由で `03_documentation_standard.md` §3.6「禁止語リスト」から動的読込する（読込失敗時は `[RULE-MISSING]` で Fail-Closed エラー）。
   - `evaluate_stage_a_to_b_gate()`（`autonomous_dev_loop.py` L291-L516）に省略可能な `rules_root: Optional[Path] = None` 引数を追加し、`verify_pbi_backlog()`（`verify_rtm.py` L312-L546）とともに `validation_rules_ssot.py` の共通 `validate_pbi_content()`（`status`/配置ディレクトリ整合、値ドメイン検証、禁止曖昧語、全AC `Given→When→Then` 順序、Q-09衛生）を共用するように統一する。
   - **過去完了PBIの現行基準統一（`HC-78-02` 案B承認済）**: `verify_rtm.py` L467 の `PBI-002`〜`049` 経過措置分岐を完全撤廃し、`docs/backlog/done/` 配下の `PBI-002`〜`049`（実測41件）すべてへ管理職向け平易 `## 0. 解説`（4項目）を付与する。あわせて現行基準に適合しない既存PBI記述（`PBI-007` の禁止語・見出し名、`PBI-012` の AC-3 `When`、`PBI-053` の複数行AC等は単一パーサー対応、その他 `validate_pbi_content()` 検査で検出される全箇所）を是正し、例外分岐 `0` 件を達成する。
   - `scripts/autonomous_daemon.py` L3022-L3030（`verify_stage_b_completion`）と L6534-L6538（Stage B完了済みレジューム判定）を、Frontmatter `status` の厳密解析と AC 達成正規表現判定を行う `evaluate_pbi_ac_completion()` へ一本化する（`AC-1` リテラル固定および本文部分一致 `status: "done"` 判定を完全撤廃）。

5. **既存テスト追従および新規回帰テスト追加**:
   - 新規単体・結合・総合テスト `tests/test_validation_rules_ssot.py` を追加し、以下を検証する：
     - `REQ-BIZ-*`/`REQ-CON-*`/2〜4文字副種別/4桁連番（`PBI-1000` 含む）の抽出・照合および `--mode custom`（`verify_custom_files()`）の前方・後方追跡検証。
     - `.githooks/pre-commit` の Unix系（`Users`/`home`/`root` 領域）・Windows系（別ドライブ `\` / `/` 双方）・秘密鍵・ハングル・認証トークン遮断、および Python 両不在時 Fail-Closed。
     - `validate_handoff_report_file()`, `_scan_publish_safety()`, `evaluate_stage_a_to_b_gate()`, `validate_document_file()`, `verify_doc_syntax.py`, `generate_reports._sanitize_report_cell()`, `sandbox_monitor.mask_sensitive_text()` の統一検出・全体消費マスク動作（後半パス露出0件）。
     - `evaluate_stage_a_to_b_gate()` と `verify_pbi_backlog()` の判定一致（動的禁止語・規約文書不在 `[RULE-MISSING]`・逆順AC・配置/`status` 不一致）。
     - 大文字 `[X]`・`AC-2` 先頭の完了 PBI レジューム採用と、本文偽 `status: "done"` の誤判定遮断。
   - 関連既存テスト（`test_autonomous_dev_system.py`, `test_verify_doc_syntax.py`, `test_commit_standard.py` ほか）の追従確認を行う。
   - ※ `SHOULD-1` として、`tests/` 配下の15ファイル超に分散している重複 Q-09 正規表現ヘルパーの `validation_rules_ssot.py` 参照化は、Stage B 完了時のフォローアップ切り出し（新規 `todo/` PBI 起票）で段階統一する。

### 2.2 やらないこと (Out of Scope)
- Marp MCP サーバー本体（`src/`）・カスタムエンジン（`marp.config.js`）・テーマ（`themes/`）・PPTX変換（`pptx_converter/`）への変更。
- `docs/00_project_charter/03_documentation_standard.md` の禁止語9語自体や `04_id_numbering_rules.md` のID体系定義自体の改定（正本として参照する）。
- 既存 `autonomous_config_ssot.py` の設定スキーマ・GUIサーバー仕様・デーモンPID管理仕様の変更。
- `.githooks/commit-msg` のコミットメッセージ7区分規格の変更。
- `tests/` 配下15ファイル超に分散するテスト内 Q-09 重複ヘルパーの一括置換（`SHOULD-1` として後続PBIへ切り出し）。
- 未着手バックログ `PBI-001_sample.md`, `PBI-057`, `PBI-069`, `PBI-071` の個別課題対応。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `REQ-BIZ-001`, `REQ-CON-001`, `REQ-FNC-1000`, `PRG-AB-001`, `INT-ABCD-1000`, `FN-AUT-1000`, `TEST-UT-1000`, `PBI-1000` および旧形式 `REQ-F-001`・`MOD-001` を含む検証用設計図書・RTM・カスタム検査ファイル・PBIが存在する, When `validation_rules_ssot.py` 参照へ統一された `verify_doc_syntax.py` および `verify_rtm.py`（`--mode docs` / `--mode custom` / 4桁 `PBI` 参照箇所含む）を実行する, Then 全8種の正当なIDが漏れなく抽出・照合され、旧 `REQ-F-001` は両スクリプトとも正当IDとして抽出・受理されず、旧 `MOD-001` は `verify_doc_syntax.py` で `[ID-PREFIX]` エラーかつ `verify_rtm.py` で正当IDとして受理されない（`valid_mods` 旧互換集合0件）。
- [x] **AC-2:** Given テストコード内で文字列連結生成した Unix系3種（`Users`/`home`/`root` 領域）・Windows系別ドライブ2種（`\` 区切り・`/` 区切り）・PEM秘密鍵開始マーカ・ハングル文字（`U+AC00`〜`U+D7AF`）・GitHub PAT の全8種違反サンプルを用意する, When `.githooks/pre-commit`, `validate_handoff_report_file()`, `_scan_publish_safety()`, `evaluate_stage_a_to_b_gate()`, `validate_document_file()`, `verify_doc_syntax.py`, `generate_reports._sanitize_report_cell()`, `sandbox_monitor.mask_sensitive_text()` を実行する, Then 検出系6箇所すべてが違反を遮断（非ゼロ終了・`REJECT`・`FAIL`・`ValueError`）し、マスク系2箇所はパス後半を含め全体置換して元パス断片残存 `0` 件・秘密鍵/トークン/ハングル残存 `0` 件となり、通常URL（`https://github.com/N-Y-Public/marp-slide-mcp`）に対する誤検知が `0` 件である。
- [x] **AC-3:** Given `03_documentation_standard.md` §3.6「禁止語リスト」へテスト用一時禁止語を追加した一時 `rules_root`（および規約文書を欠落させた一時 `rules_root`）、ならびに `Then ... When ... Given` 逆順AC・`status` と配置ディレクトリ不一致・本文のみの偽 `status: "done"` を含むPBIが存在する, When `evaluate_stage_a_to_b_gate(pbi_path, drafter, reviewer, rules_root=tmp_rules)` および `verify_pbi_backlog()` を実行する, Then 動的禁止語・逆順AC・配置/`status` 不一致のすべてを両関数が同一基準で不合格判定し、規約文書欠落時は `[RULE-MISSING]` で Fail-Closed エラーとなり、ハードコード `FORBIDDEN_WORDS` の残存件数が `0` 件である。
- [x] **AC-4:** Given `docs/backlog/done/` に Frontmatter が `status: "done"` で全ACが大文字 `- [X] **AC-2:**` のみの完了済みPBI（`AC-1` 不在）と、Frontmatter が `status: "implementing"` かつ本文に `status: "done"` の文字列のみを含む未完了PBIが存在する, When `verify_stage_b_completion()` および `execute_stateless_worker_stage()` の Stage B 完了レジューム判定を実行する, Then 前者は両関数とも完了として正常レジューム採用し、後者は両関数とも未完了として拒否する。
- [x] **AC-5:** Given `.githooks/pre-commit` を一時Gitリポジトリで実行する, When 追加行にQ-09違反を含めた状態で `git commit` を試行した場合、または `python3` と `python` の双方が不在の `PATH` 環境で実行した場合, Then 違反コミット・Python両不在時とも終了コード `1` でコミットが遮断され、`python3` 不在・`python` 存在時は `python` 経由で同一検証を実行し、相対パスのみかつ noreply メール設定時は終了コード `0` で通過する。
- [x] **AC-6:** Given 実装・テスト・RTM更新完了後, When Dockerコンテナ内で `npm run build`, `python3 -m unittest discover -s tests -p "test_*.py"`, および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行する, Then 3コマンドすべてが終了コード `0`（エラー・失敗・RTM断絶 `0` 件）で合格する。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-010`（設計図書記述規約・構文検査機能）、`REQ-FNC-013`（24H365D自律開発デーモン基盤機能）、`REQ-NFR-005`（セキュリティ・プライバシー）、`REQ-NFR-007`（設計図書の記述一貫性・追跡性）
  - `MOD-DOC-001`, `MOD-AUT-001`, `MOD-AUT-002`（`sandbox_monitor.py` / `autonomous_gui_server.py` / `raw_telemetry_collector.py` 参照更新）
  - `docs/03_detail_design/01_software_structure_design.md`, `02_internal_interface_specification.md`, `03_program_specification.md`, `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **変更対象ファイル:**
  - 新設: `scripts/validation_rules_ssot.py`
  - 更新: `.githooks/pre-commit`, `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`, `.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_daemon.py`, `scripts/generate_reports.py`, `scripts/sandbox_monitor.py`（および `HC-78-04` 案A承認時: `scripts/autonomous_gui_server.py`, `scripts/raw_telemetry_collector.py`）
  - テスト: `tests/test_validation_rules_ssot.py`（新規）および関連既存テスト（`test_autonomous_dev_system.py`, `test_verify_doc_syntax.py`, `test_commit_standard.py` ほか）
- **DB/外部IF変更の有無:** DB変更なし。内部モジュール `scripts/validation_rules_ssot.py`（および `.githooks/pre-commit` から呼ぶ検証CLI）を新設し、`evaluate_stage_a_to_b_gate()` に省略可能引数 `rules_root` を追加、さらに `verify_rtm.py`・`evaluate_stage_a_to_b_gate()`・`validate_handoff_report_file()`・`_scan_publish_safety()`・`verify_stage_b_completion()` の検証基準を厳格化・統一する。
- **人間に確認してほしい事項（`HUMAN-CHECK` 4点セット・承認済み）:**

| 管理ID | ① 論点 | ② 選択肢 | ③ AI推奨案と理由 | ④ 未決定時の影響 | 承認結果 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`HC-78-01`** | `verify_rtm.py` で新たに抽出対象となる `REQ-BIZ-001`〜`004` および `REQ-CON-001`〜`002`（計6件）の `01_traceability_matrix.md` における扱い（`REQ-CON-002` の `MOD`/`TEST` 割当と列名含む） | **案A:** `01_traceability_matrix.md`（現列名 `機能要件` を `要件` 等へ一般化含む）へ業務要件4件・制約事項2件の追跡行を追加し、全 `REQ-*` を例外なく同一ルールで前方・後方追跡する（`REQ-CON-002` は `MOD-SKL-001` / 規約確認テスト等へ明示紐付け）<br>**案B:** `PAT_REQ` は全4副種別抽出可としつつ、`verify_project_docs_rtm()` の前方追跡必須対象を `REQ-FNC`/`REQ-NFR` のみに限定する例外分岐を設ける | **案A推奨。** 例外分岐を作らず「定義された全 `REQ-*` は必ず RTM で追跡する」シンプルかつ堅牢な単一基準を徹底できる。 | `verify_rtm.py:214-225` で `REQ-BIZ-*`/`REQ-CON-*` が `[RTM-FORWARD-ERR]` となり、Exit Code `0` で通過できず AC-1/AC-6 の設計が確定しない。 | **案A承認済** |
| **`HC-78-02`** | `done/` 配下の既存過去PBI（`PBI-002`〜`049` 実測41件［欠番 `034`〜`040` 除く］の平易解説章免除、`PBI-007` の禁止語 `適切に` と見出し名ズレ、`PBI-012` の AC-3 `When` 欠落、`PBI-053` の複数行AC記法）への厳格検証適用方針 | **案A:** 解説章経過措置を `done/` 1箇所のみ明示保持し `PBI-007`・`PBI-012` を最小補正<br>**案B:** `PBI-002`〜`049` 実測41件すべてへ平易解説章を付与し、現行基準に属さない箇所を全件是正して検証コードから経過措置分岐を完全に `0` 件にする | **案A推奨（人間判断で案B採用）。** 案Bは全過去PBIが現行基準に完全統一され経過措置分岐が `0` 件となる。 | `verify_pbi_backlog()` 共通化後に既存 `done/` PBI で `verify_rtm.py` が不合格になるか、不要な例外分岐が残るか未確定のままとなる。 | **案B承認済** |
| **`HC-78-03`** | Q-09 ホスト絶対パス検出のWindows形式範囲と `.githooks/pre-commit` の Python 実行方針 | **案A:** Windows パスは全ドライブ文字の `\` と `/` の双方を共通ルート接頭辞から統一検出し（検出用と全体消費マスク用を分離導出）、`.githooks/pre-commit` はホスト `python3` → `python` → 両方不在時は明示エラーで終了コード `1`（Fail-Closed）で `scripts/validation_rules_ssot.py` を呼ぶ<br>**案B:** スラッシュ形式は誤検知懸念で除外して `\` のみ検出し、`.githooks/pre-commit` は Bash `grep -E` のまま正規表現を重複記述する | **案A推奨。** Git Bash・PowerShell・Python 出力ではスラッシュ形式も頻出し、Bash `grep` 重複記述は Issue #78 の根本原因（SSOT 分散）を再発させるため。 | 公開前スキャン・フック・ドキュメント検査間で検出境界が再分岐し、AC-2/AC-5 の判定が定まらない。 | **案A承認済** |
| **`HC-78-04`** | 残存する 3桁固定 `PBI-\d{3}` ハードコード4箇所（`autonomous_dev_loop.py:356`, `generate_reports.py:333`, `autonomous_gui_server.py:1083`, `raw_telemetry_collector.py:1376`）のスコープ扱い | **案A:** 本 PBI の In Scope に含め、`validation_rules_ssot.py` の `PAT_PBI`（3〜4桁）へ同時統一する<br>**案B:** 本 PBI では Out of Scope とし、後続 PBI へ切り出す | **案A推奨。** `PBI-1000` 対応（AC-1）を掲げる以上、実運用コード4箇所の取りこぼしを同時解消する方が変更量は最小で堅牢性が高い。 | `PBI-1000` 採番時にレポート集計・GUI既読判定・生テレメトリ参照が静かに破綻する。 | **案A承認済** |

- **曖昧さ4分類整理結果:**
  - 【未定義】: 規約文書不在時の Fail-Closed エラー契約（`[RULE-MISSING]`）、`evaluate_stage_a_to_b_gate()` の `rules_root` 注入手段、検出用/マスク用正規表現の責務分離、Python両不在時の `.githooks/pre-commit` 挙動、`verify_custom_files()` の後方追跡 → §2.1 #1〜#4 および `HC-78-03` で解消。
  - 【多義】: Issue #78 の「単一の正本モジュール（または正本ルール文書からの動的読込）」→ `autonomous_config_ssot.py` と同型の `scripts/validation_rules_ssot.py` がルール文書を動的読込するハイブリッドSSOT方式として一意定義。
  - 【暗黙】: 既存マスター要件定義書に `REQ-BIZ-*` 4件・`REQ-CON-*` 2件が存在すること、既存 `done/` に `PBI-007`（禁止語・見出しズレ）・`PBI-012`（`When` 欠落）・`PBI-053`（複数行AC）・`PBI-002`〜`049` 実測41件が存在すること、残存 `PBI-\d{3}` が4箇所あること → `HC-78-01`・`HC-78-02`・`HC-78-04` として可視化。
  - 【矛盾】: Issue #78 本文の `autonomous_daemon.py` 行番号ズレ、ハングル終端 `\ud7a3` vs `\ud7af`、旧 `PBI-074` ドラフトにおける `HC-78-03` と `AC-5` の `python` フォールバック矛盾および `48件` 誤記 → すべて実ファイル基準で補正済み。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-010`（`REQ-FNC-010-AC03` 更新, `REQ-FNC-010-AC04` 追加）, `REQ-FNC-013`（`REQ-FNC-013-AC38` 追加）, `REQ-NFR-005`, `REQ-NFR-007`
- **追加・更新した設計書/モジュールID:** `MOD-DOC-001`（`PRG-DOC-002`, `FN-DOC-021`〜`026`, `INT-DOC-021`〜`026`）, `MOD-AUT-001`, `MOD-AUT-002`
- **追加・更新したテストID:** `TEST-ST-063`, `TEST-ST-064`（`[B1-Req]` 同時追記）, `TEST-IT-050`, `TEST-IT-051`（`[B2-Arch]` 同時追記）, `TEST-UT-064`〜`TEST-UT-066`（`[B3-Detail]` 同時追記）
- **AC-6 実測証跡（Docker内）:** `npm run build` Exit `0`、`python3 -m unittest discover -s tests -p "test_*.py"` `Ran 237 tests in 344.689s, OK`（Exit `0`）、`verify_rtm.py` `RESULT: PASS`（断絶0件・Exit `0`）
