---
pbi_id: "PBI-041"
title: "日報指示スキャンのテンプレート例示誤検出およびGUI日報要対応誤判定の解消"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [41]
related_req_ids: ["REQ-FNC-011", "REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-UT-018", "TEST-IT-014", "TEST-ST-026"]
---

# [PBI-041] 日報指示スキャンのテンプレート例示誤検出およびGUI日報要対応誤判定の解消

> 関連 GitHub Issue: [#41 - fix: 日報指示スキャンがテンプレート例示(ASM-xxx/PBI-xxx)を誤検出し旧サンプル日報が要対応扱いになる不具合](https://github.com/N-Y-Public/marp-slide-mcp/issues/41)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 日報の指示読み取り処理がひな型の例示記号を誤検出し、保留がない過去日報まで要対応扱いになっていた。

### 作業内容
- 引用説明行・コード例・未置換の例示記号を判定対象から除外し、実際の保留案件のみを検知するよう修正する。

### 未対応時の影響・実害
- 管理画面が常に要対応の誤警報状態となり、本当に判断が必要な案件が埋もれる。

### 実施による効果
- 状態記録の汚染と誤警報が解消し、重要な判断依頼だけを正確に把握できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモン（`scripts/autonomous_daemon.py`）および運用監視 GUI（`scripts/autonomous_gui_server.py`）を運用するメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 日報・週報のメンテナー指示スキャン（`apply_maintainer_feedback()`）および監視 GUI の日報要対応判定（`_parse_report_file()`）において、テンプレート由来の引用説明行・コード片・未置換プレースホルダ例示（`ASM-xxx`, `PBI-xxx`, `#xx`）を解析・要対応判定の対象外とし、旧サンプル日報（`docs/reports/daily/2026-11-07_*.md`）を含め真にエスカレーションが無い日報が誤って要対応扱いにならないようにしたい
- **なぜなら (So that):** デーモン状態ファイル（`daemon_state.json`）の `approved_ids`・`rejected_ids` がプレースホルダ文字列（`ASM-xxx`, `PBI-xxx`）で汚染される事象と、監視 GUI の総合信号レベル（`global_signal_level`）が常時 `ACTION_REQUIRED` へ張り付く誤警報を根本解消し、真の判断依頼事項のみを正確に検知できるため

### 問題と対応策の平易な要約
1. **何が起きているか（背景と原因）:**
   - **原因 1（日報指示スキャンの例示誤検出）:** `scripts/autonomous_dev_loop.py` の `apply_maintainer_feedback()`（`FN-AUT-003`）は `<!--` 開始の HTML コメント行のみを除外しており、Markdown 引用行（`>` 開始の説明文）およびインラインコード（`` `...` ``）を除外していない。このため、`docs/templates/tpl_96_daily_report.md` 21 行目および `docs/reports/daily/2026-11-07_*.md` 21 行目の説明文 `> ...（\`[APPROVE: ASM-xxx]\`, \`[REJECT: PBI-xxx]\`, \`[PRIORITY: #xx]\`）...` や、`docs/templates/tpl_97_weekly_report.md` 44 行目の説明文 `> ...承認（\`[APPROVE: ASM-001]\`）・差し戻し（\`[REJECT: PBI-xxx]\`）・優先度変更（\`[PRIORITY: #xx]\`）...` が実指示として誤抽出され、`daemon_state.json` の `approved_ids` へ `ASM-xxx`、`rejected_ids` へ `PBI-xxx` が毎サイクル混入している。
   - **原因 2（GUI の日報要対応誤判定）:** `scripts/autonomous_gui_server.py` の `_parse_report_file()`（`FN-AUT-048`）は引用説明文を除外せず生テキスト全体へ `"ASM-" in raw_text` および `re.findall(r"(?:ESCALATE|承認待ち|要判断|ASM-\d{3})", raw_text)` を適用している。このため、保留事項 0 件（「保留事項なし」「解消済み」）である `docs/reports/daily/2026-11-07_{morning,midday,evening}.md` や新規生成日報でも、21 行目の例示 `` `[APPROVE: ASM-xxx]` `` が `"ASM-"` に常時ヒットして `reply_status = "pending_decision"` と誤判定され、`build_dashboard_snapshot()` の `global_signal_level` が常時 `ACTION_REQUIRED` に固定されている。また週報テンプレート 44 行目の例示 `` `[APPROVE: ASM-001]` `` も `ASM-\d{3}` へ誤ヒットする。
2. **実害:**
   - `daemon_state.json` の `approved_ids: ["ASM-xxx"]`・`rejected_ids: ["PBI-xxx"]` が常時汚染され、日報スキャンログに偽の承認・差し戻し ID が表示される。
   - 監視 GUI ダッシュボードで、保留事項 0 件の旧サンプル日報 3 件および通常日報がすべて「要対応（`pending_decision`）」扱いとなり、真のエスカレーションが存在しない平常時でも `ALL_CLEAR` にならない。
3. **どう直すか（対応方針）:**
   - ①`apply_maintainer_feedback()`（`FN-AUT-003`）にて、HTML コメント（`<!-- ... -->`）に加えて Markdown 引用行（`>` 開始行）、コードフェンス（```` ``` ```` 内）、およびインラインコードスパン（`` `...` `` 内）を指示抽出対象から除外し、さらにプレースホルダ書式の ID（例: `ASM-xxx`, `PBI-xxx`, `ISSUE-xxx` のように末尾・識別部が `x` 反復の未置換例示トークン）を明示的に無視する。
   - ②`_parse_report_file()`（`FN-AUT-048`）にて、HTML コメント・Markdown 引用行（`>` 開始行）・コードフェンスを除外した実本文に対してエスカレーションおよび確定仮定 ID（`ASM-\d{3}`）を検出し、粗い部分一致 `"ASM-" in raw_text` による誤判定を廃止する（表セル内の実仮定 ID `` `ASM-001` `` や「要判断」「ESCALATE」「承認待ち」は従来通り 100% 検出する）。
   - ③日報・週報の実スキャンと GUI スナップショット判定（旧サンプル日報 `docs/reports/daily/2026-11-07_*.md` 3 件および新規生成日報・週報を含む）に関する回帰テストを追加し、既存テスト全件合格と RTM 整合性を確認する。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. 日報・週報メンテナー指示パーサーのテンプレート例示・プレースホルダ除外（`scripts/autonomous_dev_loop.py` / `FN-AUT-003`）:**
  - `apply_maintainer_feedback()` の前処理で、単一行・複数行の HTML コメント（`<!-- ... -->`）、コードフェンスブロック（```` ``` ... ``` ````）、Markdown 引用行（行頭空白後の `>` 開始行）、およびインラインコードスパン（`` `...` ``）を指示ディレクティブ解析対象から除外する。
  - `[APPROVE: ...]`・`[REJECT: ...]` の抽出トークンから、プレースホルダ書式（大文字小文字を区別せず `xxx` / `xx` のプレースホルダを含む `ASM-xxx`・`PBI-xxx`・`ISSUE-xxx` 形式のトークン）をフィルタ除外する。
  - 通常のメンテナー記入行（例: `- **メンテナー指示:** [APPROVE: ASM-001, PBI-019] [REJECT: PBI-020] [PRIORITY: #22, #15]`）および GUI 返答追記行（例: `- **[2026-12-02 16:05 JST | GUI返答 (ROLE-MAINTAINER)]:** [APPROVE: ASM-001]`）は 100% 後方互換で抽出・反映する。
- **2. GUI レポート要対応判定のテンプレート引用除外および確定仮定 ID 基準化（`scripts/autonomous_gui_server.py` / `FN-AUT-048`）:**
  - `_parse_report_file()` のエスカレーション件数算出および `reply_status` 判定において、HTML コメント・コードフェンス・Markdown 引用行（`>` 開始行）を除外した本文を対象に `ESCALATE`・`承認待ち`・`要判断`・`ASM-\d{3}` を検出する。
  - 515 行目の粗い部分一致 `"ASM-" in raw_text` 判定を廃止し、実本文に未解決エスカレーションまたは確定仮定 ID（`ASM-\d{3}`）が 1 件以上存在する場合のみ `pending_decision` とし、0 件かつ未返答の日報・週報は `acknowledged` とする。
  - `docs/reports/daily/2026-11-07_{morning,midday,evening}.md`（旧サンプル日報 3 件）および `docs/reports/weekly/2026-W46_weekly_report.md` を実ファイルとして読み込んだ際に、いずれも `escalation_count == 0` かつ `reply_status == "acknowledged"` となり、`build_dashboard_snapshot()` が真の保留事項なし状態で `global_signal_level == "ALL_CLEAR"` を返すことを保証する。
- **3. 回帰テストの追加（`tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`）:**
  - テンプレート例示行（日報 21 行目・週報 44 行目）、プレースホルダ直書き（`[APPROVE: ASM-xxx]`, `[REJECT: PBI-xxx]`）、および旧サンプル日報 3 件に対する `apply_maintainer_feedback()`・`scan_and_apply_daily_feedbacks()`・`_parse_report_file()`・`build_dashboard_snapshot()` の回帰テストを追加する。
  - 表セル内に実仮定 ID `` `ASM-001` `` を含む真の要判断日報が引き続き `escalation_count >= 1`・`reply_status == "pending_decision"`・`global_signal_level == "ACTION_REQUIRED"` として検知される回帰テストを検証する。
- **4. 設計図書・テスト図書・RTM の差分更新:**
  - `docs/01_requirements/01_requirements_specification.md`、`docs/03_detail_design/02_internal_interface_specification.md`、`docs/03_detail_design/03_program_specification.md`、`docs/04_test/01_test_specification.md`、`docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md` を差分更新する（方式設計書は変更不要のため Stage B-2 は `[B2-Arch]chore: N/A` 空コミット）。

### 2.2 やらないこと (Out of Scope)
- 日報・週報テンプレート（`docs/templates/tpl_96_daily_report.md`, `docs/templates/tpl_97_weekly_report.md`）の必須章構成および Frontmatter スキーマの変更。
- 旧サンプル日報（`docs/reports/daily/2026-11-07_*.md`）の物理削除（パーサー側・判定側の恒久修正により既存レポートおよび将来レポートの双方で再発を防止する）。
- MCP サーバー本体（`src/`）、PPTX コンバーター（`pptx_converter/`）、監視 GUI フロントエンド（`gui/`）への変更。
- 監視 GUI の REST/SSE API レスポンススキーマ（`DAT-TYP-012`）の破壊的変更。

### 2.3 曖昧さ4分類チェック結果（仕様確定事項）
- **【未定義】**:
  1. 除外対象のテンプレート例示・非指示テキストを、①HTML コメント（`<!-- ... -->`）、②コードフェンスブロック（```` ``` ... ``` ````）、③Markdown 引用行（`>` 開始行）、④インラインコードスパン（`` `...` ``、ただし `apply_maintainer_feedback()` のディレクティブ抽出対象に適用し、`_parse_report_file()` の表セル内 `` `ASM-001` `` 検出は維持）、⑤プレースホルダ書式 ID（`^[A-Za-z]+-[xX]{2,}$` に一致する `ASM-xxx`・`PBI-xxx` 形式トークン）の 5 種別へ明確化する。
  2. `_parse_report_file()` で未解決エスカレーションが 0 件かつ未返答の場合の `reply_status` は `"acknowledged"` と確定する。
- **【多義】**:
  - 「テンプレート例示の誤検出」の対象範囲を、日報テンプレート 21 行目（`[APPROVE: ASM-xxx]`, `[REJECT: PBI-xxx]`, `[PRIORITY: #xx]`）および週報テンプレート 44 行目（`[APPROVE: ASM-001]`, `[REJECT: PBI-xxx]`, `[PRIORITY: #xx]`）の双方として一意に定義する。
- **【暗黙】**:
  - 既存テスト（`tests/test_autonomous_ops_gui.py` 304 行目）の要判断日報テーブル行 `| \`PBI-027\` | \`ASM-001\` | 要判断承認待ち | ... |` のように、実運用日報のテーブルセル内では確定仮定 ID がバッククォートで囲まれて記述される。そのため `_parse_report_file()` ではインラインコード全体を除去せず、HTML コメント・コードフェンス・`>` 引用行を除去した上で正規表現 `ASM-\d{3}` により確定仮定 ID のみを検出する前提を明文化する。
- **【矛盾】**:
  - `docs/reports/daily/2026-11-07_*.md` のセクション 2 に「保留事項なし」「解消済み」と明記されているにもかかわらず、同一ファイル 21 行目の引用説明文に含まれる `ASM-xxx` によって `_parse_report_file()` が `pending_decision` と判定していた仕様矛盾を解消する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 日報テンプレート（`tpl_96_daily_report.md`）由来の引用説明行 `` > ...（`[APPROVE: ASM-xxx]`, `[REJECT: PBI-xxx]`, `[PRIORITY: #xx]`）... `` または週報テンプレート（`tpl_97_weekly_report.md`）由来の引用説明行 `` > ...承認（`[APPROVE: ASM-001]`）・差し戻し（`[REJECT: PBI-xxx]`）・優先度変更（`[PRIORITY: #xx]`）... `` を含みメンテナー指示が `【未記入】` のレポート本文, When `apply_maintainer_feedback()` または `scan_and_apply_daily_feedbacks()` を実行したとき, Then `approved_ids`・`rejected_ids`・`priority_order` はいずれも空配列 `[]` のままであり、`ASM-xxx`・`PBI-xxx`・`ASM-001` が 1 件も誤抽出されないこと。
- [x] **AC-2:** Given 非引用行にプレースホルダ指示 `[APPROVE: ASM-xxx] [REJECT: PBI-xxx]` と実指示 `[APPROVE: ASM-001, PBI-019] [REJECT: PBI-020] [PRIORITY: #22, #15]` およびインラインコード内例示 `` `[APPROVE: PBI-999]` `` が混在するテキスト, When `apply_maintainer_feedback()` を実行したとき, Then プレースホルダ ID（`ASM-xxx`, `PBI-xxx`）およびインラインコード内例示（`PBI-999`）は除外され、実指示のみが `approved_ids: ["ASM-001", "PBI-019"]`・`rejected_ids: ["PBI-020"]`・`priority_order: [22, 15]` として反映されること。
- [x] **AC-3:** Given 保留事項 0 件（「保留事項なし」「解消済み」）かつ引用説明行に `ASM-xxx` を含む旧サンプル日報 3 件（`docs/reports/daily/2026-11-07_{morning,midday,evening}.md`）および新規テンプレート生成日報・週報（エスカレーションなし）が配置された環境, When `_parse_report_file()` および `build_dashboard_snapshot()` を実行したとき, Then 当該日報・週報はすべて `escalation_count == 0` かつ `reply_status == "acknowledged"` と判定され、`pending_reports` は 0 件となり、脱獄検知がない平常時の `global_signal_level` が `"ALL_CLEAR"` となること。
- [x] **AC-4:** Given セクション 2 のテーブル行に確定仮定 ID `` | `PBI-041` | `ASM-001` | 要判断承認待ち | ... | `` を含み未返答の日報が存在する環境, When `_parse_report_file()` および `build_dashboard_snapshot()` を実行したとき, Then 当該日報は `escalation_count >= 1` かつ `reply_status == "pending_decision"` と判定され、`pending_reports` へ計上されるとともに `global_signal_level` が `"ACTION_REQUIRED"` となること。
- [x] **AC-5:** Given `PBI-041` の設計図書差分更新・規約準拠実装・回帰テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、既存および追加テスト全件合格、トレーサビリティ断絶 0 件・設計図書構文違反 0 件（終了コード 0）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-011` (`REQ-FNC-011-AC04`)・`REQ-FNC-013` (`REQ-FNC-013-AC02`)・`REQ-FNC-014` (`REQ-FNC-014-AC02`) / `MOD-AUT-001`, `MOD-AUT-002` / `PRG-AUT-001`（`FN-AUT-003` / `INT-AUT-011`）・`PRG-AUT-003`（`FN-AUT-036` / `INT-AUT-032`）・`PRG-AUT-004`（`FN-AUT-048` / `INT-AUT-046`, `FN-AUT-008` / `INT-AUT-004`） / `DAT-FIL-006`
- **変更対象ファイル候補（Stage B）:** `scripts/autonomous_dev_loop.py`, `scripts/autonomous_gui_server.py`, `tests/test_autonomous_dev_system.py`, `tests/test_autonomous_ops_gui.py`, `docs/01_requirements/01_requirements_specification.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** なし（既存 CLI オプション・GUI REST/SSE API 契約およびレポート Markdown テンプレート構造を 100% 維持。指示パーサーと要対応判定ロジックの精度修正のみ）

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-011`, `REQ-FNC-013`（`REQ-FNC-013-AC10` 追加）, `REQ-FNC-014`（`REQ-FNC-014-AC09` 追加）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `PRG-AUT-001`（`FN-AUT-003` / `INT-AUT-011`）, `PRG-AUT-004`（`FN-AUT-048` / `INT-AUT-046`）
- **追加・更新したテストID:** `TEST-UT-018` (`TRS-UT-018-R01`), `TEST-IT-014` (`TRS-IT-014-R01`), `TEST-ST-026` (`TRS-ST-026-R01`)
