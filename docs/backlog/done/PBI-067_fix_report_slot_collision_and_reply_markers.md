---
pbi_id: "PBI-067"
title: "日報・週報のスロット衝突（水曜16:00 vs 18:00上書き）解消と未記入マーカー・slotキーのSSOT統一"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [73]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-055", "TEST-IT-042", "TEST-UT-052", "TEST-UT-053"]
---

# [PBI-067] 日報・週報のスロット衝突（水曜16:00 vs 18:00上書き）解消と未記入マーカー・slotキーのSSOT統一

> 関連 GitHub Issue: [#73 - fix: 日報・週報のスロット衝突(水曜16:00 vs 18:00上書き)と未記入マーカー/slotキー不一致による日報返答未反映バグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/73)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自動開発では、毎日3回の定時日報（朝・昼・夕）と毎週水曜夕方の週報を作成し、管理画面から返答や指示を記入できる運用を行っています。
- しかし、水曜日の16時に週報と一緒に作る夕刊日報と、18時に定時で作る夕刊日報が同じ保存先を共有しており、16時発行済みという記録が18時枠と結びついていないため、18時になると既存の夕刊日報が上書きされてしまいます。
- また、日報のひな型で使われている時間枠の項目名や未記入を示す文言と、管理画面側の読み取り・書き戻し処理が見ている文言が食い違っており、日報へ返答しても未記入の表示が残ってしまう不整合が発生しています。

### 作業内容
- 水曜16時の週報とあわせて作る夕刊日報を「18時の夕刊枠の前倒し発行」として単一の管理規則に統一し、18時到達時や18時以降の初回起動時にも夕刊日報が二重発行・上書きされないよう改修します。さらに、既に返答が書き込まれた日報ファイルが存在する場合は自動発行処理で上書きせず保護する安全弁を設けます。
- 日報・週報の時間枠項目名（朝・昼・夕の区分）および未記入表示の定義を1か所の正本に集約し、作成処理・管理画面の表示・管理画面からの返答保存・自動上書き防止のすべてが同じ正本を参照するように統一します。
- 改修内容に対して、水曜16時と18時の競合、18時以降の初回起動、既返答日報の上書き保護、日報・週報双方の返答反映と未記入表示解消を確認する回帰テストを追加します。

### 未対応時の影響・実害
- 毎週水曜日の16時から18時の間に担当者が夕刊日報へ承認・優先度変更・指示コメントを記入しても、18時を迎えた時点で日報の内容が指示ごと上書きされて失われ、管理画面上の返答済み表示と実文書の内容が食い違います。
- 日報へ管理画面から返答しても未記入の表示が文書内に残り続けるため、文書単体を確認した際に「未返答のまま放置されている」と誤認する運用上の混乱が生じます。

### 実施による効果
- 水曜日の週報発行時間帯に夕刊日報へ記入した指示やコメントが18時の定時処理で消えることがなくなり、管理記録と実文書の一貫性が確実に保たれます。
- 日報・週報の区分識別や未記入表示のルールが1か所に統一されることで、管理画面からの返答保存時に未記入表示が確実に解消され、今後のひな型・画面改修時の食い違い再発も構造的に防止できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D 自律開発デーモンおよび監視 GUI（`SCR-009`）を用いて日報・週報を確認し、承認・優先度変更・指示コメントを返答するリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):**
  1. 水曜 `16:00` JST の週報付随日報と `18:00` JST の定時夕刊のスロット識別を単一の正規規約へ統一し、16:00〜18:00 に記入した返答コメントが `18:00` の自動生成で上書き消失しないようにしたい
  2. `18:00` JST 以降の初回起動時や過去状態の `emitted_reports` 欠落時であっても、既発行または既返答の夕刊ファイルが上書きされない堅牢な保護機構を持ちたい
  3. 日報・週報の Frontmatter `slot` キーおよびコメント欄の未記入マーカー定義を単一正本（SSOT）へ集約し、GUI（`SCR-009`）からの返答保存時に日報でも確実に未記入マーカーが解消され、かつ `slot_label`・`reply_status` が正しく判定されるようにしたい
- **なぜなら (So that):** 自律開発ハーネスとしての最小・シンプルな構造（既存3スロット体系と読者別ラベル互換）を維持したまま、状態と実ファイル（Markdown）の乖離および返答消失リスクを構造的に排除するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **`scripts/generate_reports.py` へのレポート識別・未記入マーカー・返答検出 SSOT の集約（循環インポート非発生の単方向依存）:**
   - **SSOT 定数・ヘルパー新設**:
     - `UNFILLED_MARKER_TOKEN = "【未記入】"`
     - `REPORT_FEEDBACK_LABELS: Dict[str, str] = {"daily": "メンテナー指示", "weekly": "返答・指示メモ"}`
     - `DEFAULT_DAILY_SLOT_DEFS`: `slot_name` (`"morning"` / `"midday"` / `"evening"`) → `(slot_code, label, norm_time, display_label)` の4要素タプル正本定義（`morning`: `("AM", "朝刊", "07:30", "朝刊 07:30 JST")` 等）および既存 `autonomous_gui_server.py` 互換の2要素タプル逆引き用 `DAILY_SLOT_MAP`（`slot_code` → `(slot_name, display_label)`）。
     - `get_unfilled_feedback_marker(report_type: str) -> str`: 種別に応じた正規未記入行（日報: `"- **メンテナー指示:** 【未記入】"`、週報: `"- **返答・指示メモ:** 【未記入】"`）を返す。`report_type` が `"daily"` / `"weekly"` 以外の場合は `ValueError("[ERR-VAL-006] 未定義のレポート種別です: ...")` を送出し、サイレント誤判定を防止する。
     - `get_filled_feedback_marker(report_type: str) -> str`: 種別に応じた記録済み見出し行（日報: `"- **メンテナー指示:** GUI経由で記録済み"`、週報: `"- **返答・指示メモ:** GUI経由で記録済み"`）を返す。`report_type` が `"daily"` / `"weekly"` 以外の場合は `ValueError("[ERR-VAL-006] ...")` を送出する。
     - `find_feedback_section_span(raw_text: str) -> Optional[Tuple[int, int]]` および `extract_feedback_section(raw_text: str) -> str`:
       - コードフェンス（```` ```...``` ````）および HTML コメント（`<!-- ... -->`、閉じタグ欠落行含む）を位置ずれなしで扱うか行単位走査で除外し、行頭一致のコメント記入欄見出し（`^##\s+(?:5\.\s*メンテナーコメント記入欄|6\.\s*メンテナー・マネジメントコメント記入欄)`）から次の `^##\s+` 見出し直前（またはファイル末尾）までを対象範囲とする。
       - `extract_feedback_section()` では上記範囲からさらに Markdown 引用ガイド行（`line.lstrip().startswith(">")`、`tpl_97_weekly_report.md` L59 等）を除外した実本文のみを返す。
     - `report_has_reply(raw_text: str, report_type: str) -> bool`:
       - `report_type` が `"daily"` / `"weekly"` 以外の場合は `ValueError("[ERR-VAL-006] ...")` を送出する。
       - `extract_feedback_section(raw_text)` の結果に対して、① `"GUI返答"` を含む行が存在する（セクション内限定）、または ② 非空行（`.strip()`）のうち、全種別の正規未記入マーカー行（`get_unfilled_feedback_marker(t)`）および空ラベル行（`f"- **{label}:**"`）のいずれにも完全一致しない行が存在する、場合に `True` を返す（未返答日報・引用ガイド行付き未返答週報はいずれも `False`）。
       - これにより、未記入行を残したまま末尾に `- **メンテナー指示:** [APPROVE: ...]` が手動追記されたケースでも人間データ保護のため `True` を返し、逆に返答コメント本文中に `"【未記入】"` という単語が含まれていても誤って `False` に判定しない。
   - **`resolve_daily_slot(time_jst: str, config: Dict[str, Any]) -> Tuple[str, str, str, str]` の境界値堅牢化**:
     - `time_jst` が非文字列または空文字の場合は `ValueError("[ERR-VAL-006] 不正なスケジュール時刻形式です: ...")` を送出する。
     - `clean_time = time_jst.strip()` で `config["daily_report"]["slot_mapping"]`（カスタムキー含む）に完全一致するか照合し、一致エントリが辞書かつ必須キー（`slot`, `code`, `label`）が非空文字列であることを検証した上で `(slot, code, label, clean_time)` を返す（型・必須キー不正時は `ValueError("[ERR-VAL-006] ...")` で正規化）。
     - `slot_mapping` に未登録の場合は `^(\d{1,2}):(\d{2})$` かつ `0 <= hour <= 23`・`0 <= minute <= 59` を検証し、不正形式・範囲外は `ValueError("[ERR-VAL-006] 不正なスケジュール時刻形式です: ...")` を送出する。有効時刻は `<10` → `morning/AM/朝刊/07:30`、`<15` → `midday/MD/昼刊/11:50`、`>=15` → `evening/PM/夕刊/18:00` へ解決する。
   - **`generate_daily_and_weekly_reports()` の SSOT 統一と死に設定解消**:
     - `daily_replacements["SCHEDULE_TIME_JST"]` のハードコード `("07:30", "11:50", "18:00")` を `norm_time` に統一する（`slot_mapping` 一致時は `time_jst` そのもの、`16:00` 等のフォールバック時は `"18:00"` となる）。
     - `daily_replacements["MAINTAINER_FEEDBACK"]` と `weekly_replacements["MAINTAINER_FEEDBACK"]` の既定値に `UNFILLED_MARKER_TOKEN` を使用する。
     - `report_mode == "auto"` かつ週報タイミング時に `weekly_cfg.get("also_emit_daily_report", True)` を参照して付随日報生成有無を制御する（`report_mode == "both"` は明示指定として従来どおり両方生成、`report_mode == "weekly"` は週報のみ、`report_mode == "daily"` は日報のみ）。
     - 戻り値辞書へ `daily_slot`（`slot_name` または `None`）、`daily_slot_code`（`slot_code` または `None`）、`daily_schedule_time_jst`（`norm_time` または `None`）、`daily_report_id`（`daily_id` または `None`）を追加し、呼び出し元がスロット丸め規則を重複実装せずに済むようにする。

2. **`scripts/autonomous_daemon.py`（`check_and_emit_scheduled_reports`）のスロット重複統合と既返答保護:**
   - **変更対象**: `check_and_emit_scheduled_reports()`
   - **単一正規キーによる重複防止**:
     - 1. 日報スケジュール枠（`daily_schedules`）走査時、`sched_time` の出力先パスを `resolve_configured_repo_path`＋`resolve_daily_slot` で解決し、読込前に `resolve().is_relative_to(daily_dir)` でディレクトリ境界を検証する。`slot_key = f"{date_str}_{sched_time}_daily"` が未発行でも、境界内既存ファイルが存在し `report_has_reply(existing_text, "daily")` が `True` であれば上書きを絶対に行わず `emitted_set.add(slot_key)` のみ行ってスキップする。
     - 2. 週報枠（`day_code == weekly_day and time_str >= weekly_time`）到達かつ `weekly_key = f"{date_str}_{weekly_time}_weekly"` 未発行時:
       - `also_emit_daily = bool(config.get("weekly_report", {}).get("also_emit_daily_report", True))` を取得する。
       - `paired_slot_name, _, _, paired_norm_time = resolve_daily_slot(weekly_time, config)` で付随日報が属する正規スロットを解決し、`paired_daily_key = f"{date_str}_{paired_norm_time}_daily"` を得る。
       - 既存ファイル `{daily_dir}/{date_str}_{paired_slot_name}.md` の読込前にも `resolve().is_relative_to(daily_dir)` で境界検証を行う。
       - `not also_emit_daily`、`paired_daily_key in emitted_set`、または境界内既存ファイルが存在し `report_has_reply(existing_text, "daily")` が `True` の**いずれか**に該当する場合は、`effective_mode = "weekly"` で週報のみを生成する（既発行・既返答の夕刊ファイルを絶対に上書きしない）。
       - 上記のいずれにも該当しない場合のみ、`effective_mode = "both"` で週報＋付随夕刊を生成し、返却値 `res.get("daily_schedule_time_jst")` 由来の正規キー（フォールバックは `paired_daily_key`）を `emitted_set` に追加する。
       - `also_emit_daily` が `True` で既に `report_has_reply` が `True` だった場合も、`paired_daily_key` を `emitted_set` に追加して以降の再判定を冪等化する。
       - いずれの経路でも `emitted_set.add(weekly_key)` を記録する。
   - **結果として解消される全シナリオ**:
     - 水曜 `16:00` 発行 → 16:00〜18:00 に返答 → `18:00` 到達: `paired_daily_key`（`{date}_18:00_daily`）登録済みのため再生成スキップ、返答保持。
     - 水曜 `18:05` 初回起動: 1. で `{date}_18:00_daily` 発行・登録 → 2. で `paired_daily_key in emitted_set` 判定となり `effective_mode="weekly"` で週報のみ生成（直前生成の夕刊を上書きしない）。
     - 過去状態移行（`{date}_16:00_weekly` のみ登録・`{date}_18:00_daily` 未登録・既返答 `evening.md` 存在）: 1. の `report_has_reply` ガードで上書きせずスキップし、`{date}_18:00_daily` を登録。
     - `also_emit_daily_report: false` 設定時: 水曜 `16:00` は週報のみ発行、`18:00` に通常どおり夕刊を1回だけ発行。

3. **`scripts/autonomous_gui_server.py` の `slot` キー・未記入マーカー・返答判定の SSOT 統一:**
   - **変更対象**: `DAILY_SLOT_MAP`、`_parse_report_file()`、`append_report_reply_and_sync_state()`
   - **`generate_reports.py` から SSOT を import**（`DAILY_SLOT_MAP`, `DEFAULT_DAILY_SLOT_DEFS`, `REPORT_FEEDBACK_LABELS`, `get_filled_feedback_marker`, `get_unfilled_feedback_marker`, `report_has_reply` 等）。
   - **`_parse_report_file()` の `slot` キー正本化**:
     - Frontmatter の `slot` キー（例: `"morning"`, `"midday"`, `"evening"`）を優先参照し、`DEFAULT_DAILY_SLOT_DEFS` から `slot_code` と `slot_label` を導出する。
     - 後方互換フォールバックとして `slot` 不在または未知値時のみ `_fm_val("slot_code")` を参照し、さらに空であれば `report_id`（`DR-...`）の末尾コードから補完する。
     - 返答状態判定 `has_manual_reply` を `report_has_reply(raw_text, report_type)` へ委譲し、コメント本文に `"【未記入】"` という単語が含まれていても未記入マーカー行が解消済みなら正しく `"replied"` と判定する。
   - **`append_report_reply_and_sync_state()` の未記入マーカー解消統一**:
     - `find_feedback_section_span()` によりコメント記入欄セクション範囲（見出し以降・後続 `## ` 見出し直前まで）を特定し、置換対象をセクション内へ限定する（本文中の引用等で同一文字列が含まれても本文側を誤破壊しない）。
     - セクション内で `r_type` に応じた正規マーカー（`get_unfilled_feedback_marker(r_type)`）を探し、`get_filled_feedback_marker(r_type)`＋改行＋返答行へ置換する。
     - 互換フォールバックとして、対象種別のマーカーが見つからない場合は他種別（`REPORT_FEEDBACK_LABELS` の残りのキー）の未記入マーカーもセクション内で検査し、置換時は元のラベル（`get_filled_feedback_marker(other_type)`）を保持して `【未記入】` を確実に解消する。
     - 2回目以降の返答（未記入マーカー不在時）は従来どおりコメントセクション末尾（セクション終端直前）へ追記する。
     - 未定義の例外や破損ファイル時は既存のエラー受け皿（`ERR-VAL-006` / `ERR-NOT-002`）を維持する。

4. **設計図書差分・回帰テスト・RTM の更新:**
   - 要件定義書・方式設計書（変更不要時は `chore: N/A` または `DAT-FIL-006` 等整合）・詳細設計書（`03_program_specification.md`, `05_file_format_specification.md`, `02_internal_interface_specification.md`）・テスト仕様書/成績書・RTM を差分更新する。
   - 回帰テストとして以下を網羅する：
     - 水曜 `16:00` 週報＋付随夕刊発行 → GUI返答追記 → `18:00` サイクル再実行で夕刊ファイルが上書きされず返答本文と `report_replies` が完全一致すること。
     - 水曜 `18:05` 初回起動で夕刊と週報が1回ずつ生成され、週報処理が直前生成の夕刊を上書きしないこと。
     - 過去状態互換（`{date}_16:00_weekly` のみ登録・既返答 `evening.md` 存在・`{date}_18:00_daily` 未登録）で `18:00` 実行しても既返答ファイルが上書き保護されること。
     - `also_emit_daily_report: false` 時に水曜 `16:00` は週報のみ、`18:00` に夕刊1回のみ発行されること。
     - 日報（`tpl_96_daily_report.md` 由来）および週報（`tpl_97_weekly_report.md` 由来）の両方に対して GUI 返答保存後、`- **メンテナー指示:** 【未記入】` / `- **返答・指示メモ:** 【未記入】` が残存せず、それぞれ `GUI経由で記録済み`＋返答行へ置換されること。
     - `state["report_replies"]` が空の状態でも、GUI 返答保存後の日報 Markdown 単体で `_parse_report_file()` が `reply_status == "replied"` を返すこと。さらに返答コメント本文中に「`【未記入】`の表記について」等の語句を含んでいても `replied` と正しく判定されること。
     - `_parse_report_file()` が Frontmatter の `slot: "morning" | "midday" | "evening"` を正しく解析して対応する `slot_label`（「朝刊 07:30 JST」等）を返すこと（`report_id` がカスタム値で末尾コード推定に頼らないケースでも動作すること）。
     - `resolve_daily_slot()` に対する不正時刻文字列入力の異常系検証。
     - `test_no_circular_imports_across_report_and_daemon_modules` による循環インポート非発生確認。

### 2.2 やらないこと (Out of Scope)
- 既存 MCP サーバー（`src/`）、Marp テーマ（`themes/`）、PPTX コンバーター（`pptx_converter/`）の変更。
- 日報・週報の 3 スロット体系（`AM` / `MD` / `PM`）自体の増設・ファイル命名規則（`YYYY-MM-DD_{morning|midday|evening}.md`）や `REPORT_ID_RE` の変更。
- `tpl_96_daily_report.md` と `tpl_97_weekly_report.md` の読者別日本語ラベル文言（`メンテナー指示` / `返答・指示メモ`）の変更。
- `gui/app.js` や `gui/index.html` の UI レイアウト変更（既存の `slot_label` / `reply_status` 契約をそのまま維持）。
- 新規 PyPI / NPM パッケージの追加。

### 2.3 曖昧さ4分類チェック結果
- **【矛盾】** 1. **水曜 `16:00` 付随夕刊と `18:00` 定時夕刊の扱い（よりシンプル・堅牢な設計を採用）**:
  - 案A（採用）: 既存 3 スロット体系（`morning/AM`, `midday/MD`, `evening/PM`）を維持し、水曜 `16:00` の付随日報を「夕刊枠（`evening` / `18:00`）の前倒し発行」として単一正規キー（`{date}_18:00_daily`）で統合管理し、既発行・既返答ファイルの上書きを二重防止する。
  - 案B（不採用）: 水曜 `16:00` の付随日報を独立した第 4 スロット（例: `wed_weekly`）へ分離する（ID 正規表現・GUI・設計書・既存テストへの波及が大きく複雑化する）。
- **【矛盾】** 2. **日報・週報の未記入マーカー統一方式（よりシンプル・堅牢な設計を採用）**:
  - 案Y（採用）: `tpl_96_daily_report.md`（「メンテナー指示」）と `tpl_97_weekly_report.md`（「返答・指示メモ」）の読者別ラベルおよび既存テスト・既生成ファイルを維持し、`scripts/generate_reports.py` の SSOT 定数・ヘルパーへ集約する。
  - 案X（不採用）: 両テンプレートのラベル文言自体を同一文字列へ書き換える（過去生成済み日報と既存テスト互換のためフォールバックが二重に残る）。
- **【未定義】** 3. **過去状態（`{date}_16:00_weekly` のみ記録・`{date}_18:00_daily` 未記録）および `18:00` 以降初回起動時の挙動**:
  - 案: `check_and_emit_scheduled_reports()` に「既存ファイルの返答有無検査（`report_has_reply`）」と「週報前の `paired_daily_key` 既発行確認」を組み込み、いずれの経路でも既発行・既返答ファイルを保護する。
- **【未定義】** 4. **`resolve_daily_slot()` へ不正な時刻文字列が渡された場合の挙動**:
  - 案: `HH:MM` 形式（`00:00`〜`23:59`）外または非文字列を `[ERR-VAL-006]`（`ValueError`）として明示拒否し、黙って `07:30` に丸めるサイレント破損を排除する（`slot_mapping` に登録済みの正規キーはそのまま通過）。
- **【暗黙】** 5. **`weekly_report.also_emit_daily_report` 設定値の扱い**:
  - 現行 `generate_reports.py` および `autonomous_daemon.py` では設定ファイルに `also_emit_daily_report: true` が定義されているものの参照されていなかった。今回これを尊重し、`false` 設定時は水曜 `16:00` に週報のみを発行し、`18:00` に通常の夕刊を発行する。
- **【未定義】** 6. **Frontmatter の正本キー名（`slot` vs `slot_code`）**:
  - `docs/templates/tpl_96_daily_report.md` および `docs/03_detail_design/05_file_format_specification.md`（L225）は `slot: "morning"` であり、`slot` が正本である。GUI サーバー側を `slot` 優先へ是正し、`slot_code` は後方互換フォールバックとしてのみ参照する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given 水曜日の `16:00` JST 以前で `evening` 日報が未発行の状態, When `check_and_emit_scheduled_reports()` を水曜 `16:00` JST で実行し、生成された `DR-{YYYYMMDD}-PM`（`{date}_evening.md`）へ GUI から返答コメントを保存した後に、同日 `18:00` JST で再度 `check_and_emit_scheduled_reports()` を実行したとき, Then `16:00` 実行時点で `emitted_reports` に `{date}_16:00_weekly` と `{date}_18:00_daily` の双方が記録され、`18:00` 実行時の新規生成ファイル配列が空 `[]` となり、`{date}_evening.md` の返答コメント本文および `daemon_state.json` の `report_replies`（`"replied"`）が完全に一致して保持されること。
- [x] **AC-2:** Given 水曜日の `18:05` JST に初回起動する状態、または `{date}_16:00_weekly` のみ記録済み・`{date}_18:00_daily` 未記録かつ既返答の `{date}_evening.md` が存在する状態, When `check_and_emit_scheduled_reports()` を実行したとき, Then 初回起動時は `18:00` 夕刊と `16:00` 週報がそれぞれ上書き衝突なく1回だけ生成され（`16:00` 側が直前生成の夕刊を上書きしない）、既返答ファイル存在時は上書きされず `emitted_reports` へ `{date}_18:00_daily` が補完登録されること。また `also_emit_daily_report: false` 設定時は水曜 `16:00` に週報のみが発行され `18:00` に夕刊が1回だけ発行されること。
- [x] **AC-3:** Given `tpl_96_daily_report.md` 由来の未返答日報（`- **メンテナー指示:** 【未記入】`）および `tpl_97_weekly_report.md` 由来の未返答週報（引用ガイド行 `> ※GUIダッシュボードまたは直接編集で、...` および `- **返答・指示メモ:** 【未記入】`）が存在する状態, When 返答前と `append_report_reply_and_sync_state()` による GUI 返答保存後のそれぞれで `report_has_reply()` および `_parse_report_file()`（`state["report_replies"]` が空の状態を含む）を実行したとき, Then 返答前は日報・週報ともに `report_has_reply() == False` かつ `reply_status != "replied"` であり、返答後は日報・週報ともに未記入マーカー行が `GUI経由で記録済み`＋返答行へ置換されてコメント記入欄内の未記入マーカー行が 0 件となり、返答本文に `"【未記入】"` の語句を含んでいても `reply_status == "replied"` を返すこと。
- [x] **AC-4:** Given Frontmatter に `slot: "morning"` / `"midday"` / `"evening"` が記載された日報ファイル（`report_id` が末尾コード推定に頼らないケースを含む）が存在する状態, When `_parse_report_file()` を実行したとき, Then `slot` キーから正規に `slot_label`（「朝刊 07:30 JST」/「昼刊 11:50 JST」/「夕刊 18:00 JST」）が解決され、さらに `resolve_daily_slot()` へ不正時刻文字列（例: `"99:99"`, `"invalid"`, `""`）が渡された場合は `ValueError`（`[ERR-VAL-006]`）で拒否されること。
- [x] **AC-5:** Given `PBI-067` の設計図書差分・全行直上平易コメント規則準拠実装・回帰テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`（循環インポート非発生テスト含む）、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー 0 件・全テスト合格・RTM 断絶 0 件・Q-09 ホスト絶対パス／PII／ハングル文字混入 0 件）となること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-013`, `REQ-FNC-014`）
  - 方式設計: `docs/02_basic_design/02_functional_specification.md`（`FNC-013`, `FNC-014`）
  - 詳細設計: `docs/03_detail_design/01_software_structure_design.md`（`MOD-AUT-001`, `MOD-AUT-002`）, `02_internal_interface_specification.md`, `03_program_specification.md`（`PRG-AUT-002`, `PRG-AUT-003`, `PRG-AUT-004`）, `05_file_format_specification.md`（`DAT-FIL-006` への `slot` 等項目追記含む）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **変更対象予定コード:**
  - `scripts/generate_reports.py`（SSOT 定数・ヘルパー定義、`resolve_daily_slot` 境界検証、`generate_daily_and_weekly_reports` の `norm_time` / `also_emit_daily_report` / 戻り値拡張）
  - `scripts/autonomous_daemon.py`（`check_and_emit_scheduled_reports` の正規キー統合・既返答上書き保護）
  - `scripts/autonomous_gui_server.py`（`DAILY_SLOT_MAP`, `_parse_report_file`, `append_report_reply_and_sync_state` の SSOT 参照統一）
- **依存方向・循環インポート安全性:**
  - `scripts/generate_reports.py` は `sandbox_monitor` のみ参照する最下層ユーティリティであり、`autonomous_daemon.py` および `autonomous_gui_server.py` から単方向（DAG）で参照するため循環インポートは発生しない。
- **DB/外部IF変更の有無:** 外部 HTTP API エンドポイント・JSON スキーマ・MCP ツール（`src/`）・Marp テーマ（`themes/`）・PPTX コンバーター（`pptx_converter/`）への破壊的変更なし。テンプレートファイル（`tpl_96_daily_report.md`, `tpl_97_weekly_report.md`）も既存互換のまま維持する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **Stage A 独立レビュー履歴（`ROLE-ARCH`）:** 初回 `REJECT`（`MUST-1`〜`MUST-4`、`SHOULD-1`〜`SHOULD-4`、`NITS-1`〜`NITS-2`、`HUMAN-CHECK`: 0件）を受領し、禁止曖昧語「など」除去・`extract_feedback_section()` 引用行除外および `AC-3` ネガティブケース追記・`ERR-VAL-006` 一本化と `slot_mapping` 検証・`PRG-AUT-002/003/004` 是正・コメント欄内限定置換および `is_relative_to` 境界検証を反映済み（カスタム異時刻 `slot_mapping` 重複防止は任意バックログ切り出し候補として記録）。
- **追加・更新した要件ID:** `REQ-FNC-013-AC33`, `REQ-FNC-014-AC22`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002` (`FN-AUT-004`, `FN-AUT-005`, `FN-AUT-009`, `FN-AUT-018`, `FN-AUT-048`, `FN-AUT-189`〜`FN-AUT-193`, `INT-AUT-002`, `INT-AUT-005`, `INT-AUT-014`, `INT-AUT-046`, `INT-AUT-189`〜`INT-AUT-193`, `DAT-FIL-006`)
- **追加・更新したテストID:** `TEST-ST-055`（`[B1-Req]` 同時編集）、`TEST-IT-042`（`[B2-Arch]` 同時編集）、`TEST-UT-052`, `TEST-UT-053`（`[B3-Detail]` 同時編集）
- **Stage B-5 テスト実行結果:** `tests/test_report_slot_and_reply_ssot.py` を実装し、Docker 内 `unittest`（関連 3 スイート計 53 テスト: `Ran 53 tests in 7.384s, OK`）・`npm run build`（Exit `0`）・全テストスイート `python3 -m unittest discover -s tests -p "test_*.py"`（`Ran 204 tests in 378.338s`, 203/204 合格。残1件 `test_verify_rtm_full` は `[B6-RTM]` 更新未実施に伴う `FN-AUT-189..193` / `TEST-UT-052/053` / `TEST-IT-042` / `TEST-ST-055` の9件のみであり、`[B6-RTM]` 更新直後に再実行合格を確認予定）を実測記録。`docs/04_test/02_test_report.md`（v1.42.0）へ `TRS-UT-052-R01`, `TRS-UT-053-R01`, `TRS-IT-042-R01`, `TRS-ST-055-R01` を記録済み。
- **Stage B-6 RTM更新・検証結果:** `docs/05_traceability/01_traceability_matrix.md`（v1.43.0）へ `PBI-067` 追跡行（60 PBI / 268 FN / 269 INT / 287 コード関数 / 150 テストケース）を追加し、Docker 内 `verify_rtm.py`（`RESULT: PASS`, 断絶 `0` 件・37図書 0違反・`268/269/287` 関数一致）および `tests.test_verify_doc_syntax`（`Ran 11 tests in 61.304s, OK`、`test_verify_rtm_full` 合格）を実測確認。
- **Stage B 最終独立レビュー結果（`ROLE-QA` 独立セッション / `REV-PBI-067-SB-01`）:** `docs/templates/tpl_94_independent_review.md` §2.2 の全 7 観点監査にて **`PASS`**（`MUST`: 0 件, `HUMAN-CHECK`: 0 件, `SHOULD`: 1 件［`SHOULD-1`: `schedules_jst` にカスタム異時刻を設定した場合の `slot_key` と `paired_daily_key` の正規化統合 → **バックログ切り出し**（GitHub Issue #84 として起票済み）］, `NITS`: 4 件［`NITS-1`: 検証済み `resolved_*_out` 直接書込、`NITS-2`: 重複 `@spec` 行整理、`NITS-3`: §4 予定メモ表記整合、`NITS-4`: 同一行複数HTMLコメント特殊ケース］）。`PASS` 判定に基づき `done/` へ完了移行。
- **完了後追加反映（`NITS-1`/`NITS-2`/`NITS-4`）:** ユーザー承認に基づき `scripts/generate_reports.py`（`7dc0486`）へ `NITS-1`/`NITS-2`/`NITS-4` を反映し、`tests/test_report_slot_and_reply_ssot.py`（`c310100`）へ同一行複数HTMLコメント未閉じケースの境界テストを追加。新規 ID 追加・削除なし（`FN: 268`, `INT: 269`, `TEST: 150`, `PBI: 60` 不変）。Docker 内 `py_compile`（Exit `0`）・関連 3 スイート 53 テスト（`Ran 53 tests in 7.627s, OK`）・`verify_rtm.py`（`RESULT: PASS`, 断絶 `0` 件・`@spec: 546`・`CodeFns: 287/287/287`）を再確認済み。
