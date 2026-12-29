---
pbi_id: "PBI-086"
title: "画面仕様書構文検査器のテンプレート自己検証・遷移図宣言検証・二次ノイズ抑止・SVG亜種防御強化"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [50, 96]
related_req_ids: ["REQ-NFR-007"]
related_mod_ids: ["MOD-DOC-001"]
related_test_ids: ["TEST-UT-076", "TEST-IT-057", "TEST-ST-070"]
---

# [PBI-086] 画面仕様書構文検査器のテンプレート自己検証・遷移図宣言検証・二次ノイズ抑止・SVG亜種防御強化

> 関連 GitHub Issue:
> - [#50 - docs: 画面仕様書の各画面パートへsvg形式のワイヤーフレーム（画面の見た目）項と当該画面を中心とした前後の画面への画面遷移図項を追加](https://github.com/N-Y-Public/marp-slide-mcp/issues/50)
> - [#96 - enhancement: 画面仕様書構文検査器のテンプレート自己検証・遷移図宣言検証・二次ノイズ抑止・SVG亜種防御強化 (PBI-086)](https://github.com/N-Y-Public/marp-slide-mcp/issues/96)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 画面仕様書の画像および画面遷移図に対する自動検査の最終品質審査において、受け入れ条件はすべて合格したものの、将来の改変ミスをより早く防ぐための改善提案4点が抽出された。
- 現時点の実害は存在しない強化項目であるが、自律開発基盤の堅牢性と保守時の分かりやすさを高めるため、単一の正本ルールに基づく構造へ整理した上で対応する。

### 作業内容
- 雛形文書自身の更新ミスを検知できるよう、画像参照の記入例および画面遷移図の形式宣言が存在することを確認する自己検査を追加する。
- 画面遷移図のコード領域が正規の形式宣言で始まっていることを必須検査とし、空の記述・別形式の記述・閉じ忘れ・複数混在を最初の段階で遮断し、後続の連鎖エラーを出さないようにする。
- 静的画像が不正または読み込み不能だった場合に、後続の部品ID不一致エラーが連鎖的に出力されないよう比較処理をスキップする。
- 動的アニメーション系の禁止要素を2種類追加し、画面側の遷移呼び出し検出についてコメント箇所や処理の定義のみの箇所を除外した精密判定（または単一の共通呼び出し経路への一本化）へ改善する。
- 上記の検査ルールに関する照合規則・予約値・エラー種別を単一の共通定義へ集約し、雛形検査・規約文書・実仕様書検査の判定基準を統一する。

### 未対応時の影響・実害
- 将来、雛形文書や遷移図の宣言行を誤って変更した場合に、自動検査での早期検知が遅れる余地が残る。
- 静的画像に構文エラーが発生した際に、根本原因以外の部品不足エラーが併せて出力され、修正箇所の特定に手間取る可能性がある。
- 動的アニメーション系の亜種要素や、定義のみで未使用の関数名に対して誤検知・検知漏れが発生する余地が残る。

### 実施による効果
- 雛形と図の記述形式に対する自動防御がさらに強固になり、誤編集の混入を即座に防げる。
- 異常検出時のエラー出力が原因箇所のみに絞られ、自律開発エージェントや保守担当者の修正速度が向上する。
- 判定ルールを単一の定義へ集約することで、将来の仕様追加時における二重修正や判定の食い違いを防げる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスおよび設計図書品質監査（`ROLE-QA`）の保守担当者
- **〜したい (I want to):** `PBI-085` 最終独立レビュー（`REV-085-SB-001`）で切り出された `SHOULD-1`〜`SHOULD-4` および `NITS-2` を、単一正本（SSOT）・堅牢性・シンプルさ優先の方針で実装したい
- **なぜなら (So that):** テンプレート自己検証・遷移図宣言検証・エラーノイズ抑止・SVG亜種多層防御・GUI呼び出し検出の精度を高め、判定ロジックの重複を排除するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **SSOT 定数・共通ヘルパーの集約（`verify_doc_syntax.py`）:**
   - Markdown画像リンク抽出正規表現 `MD_IMAGE_LINK_RE`（`r"!\[[^\]]*\]\(([^)]+)\)"`）、ワイヤーフレーム基準ディレクトリ相対パス `WIREFRAME_REL_DIR`（`"./assets/wireframes"`）、雛形プレースホルダ相対パス `WIREFRAME_PLACEHOLDER_PATH = f"{WIREFRAME_REL_DIR}/scr-nnn.svg"`、遷移図ヘッダ定数 `STATE_DIAGRAM_HEADER`（`"stateDiagram-v2"`）、および部品ID比較を抑止するSVG致命エラーコードタプル `SVG_FATAL_ERROR_CODES`（`("[SCR-SVG-MISSING]", "[SCR-SVG-UNSAFE]")`）を単一定義とする。
   - `validate_wireframe_svg()` の `expected_rel`・`base_dir`・`candidate` はすべて `WIREFRAME_REL_DIR` から導出し、パス文字列の二重リテラルを排除する。
   - 静的SVG禁止要素一覧は `FORBIDDEN_SVG_TAGS` ハードコード定数を廃止し、`03_documentation_standard.md` の `## 3.7 静的SVG禁止要素リスト` 表から既存の `read_rule_table()`（`PRG-DOC-002`）で動的読込し（`None` または空集合時は `[RULE-MISSING]` 終了コード `2` で Fail-Closed 遮断）、`check_docs()` → `check_screen_specification()` → `validate_wireframe_svg()` へ必須引数として引き渡す（フォールバック集合なし・完全SSOT）。
   - Mermaid ブロック抽出ヘルパー `extract_mermaid_blocks()`（`FN-DOC-032`）を新設し、`load_screen_spec_schema()` と `check_screen_specification()` の双方で共通利用する。開始フェンス（```` ```mermaid ```` または `~~~mermaid`）と同一記号（```` ``` ```` または `~~~`）の終了フェンスのみを対として認識し、ブロック一覧と未閉じ/異種フェンス終了異常フラグを返却する。
   - 先頭非空行が `STATE_DIAGRAM_HEADER`（`stateDiagram-v2`）であるかの判定を `parse_state_diagram_edges()` へ集約し、宣言エラーメッセージ内にも `STATE_DIAGRAM_HEADER` 定数を埋め込む。
2. **`SHOULD-1`（テンプレート自己検証）:**
   - `load_screen_spec_schema()` で雛形 `tpl_07_screen_specification.md` 自身の以下3点を検証し、1つでも欠落・不正（未閉じ・複数ブロック含む）な場合は `None` を返却して `[RULE-MISSING]`（終了コード `2`）で Fail-Closed 遮断する。
     - `3.1.1.2 ワイヤーフレーム`（`sub_1.2`）に `MD_IMAGE_LINK_RE` で抽出した画像リンクがちょうど1件存在し、値が `WIREFRAME_PLACEHOLDER_PATH` に完全一致すること。
     - `2.1 画面遷移図`（`2.1`）に単一かつ閉じられた Mermaid ブロックが存在し、その先頭非空行が `STATE_DIAGRAM_HEADER` に完全一致すること。
     - `3.1.4 画面遷移図`（`sub_4`）に単一かつ閉じられた Mermaid ブロックが存在し、その先頭非空行が `STATE_DIAGRAM_HEADER` に完全一致すること。
3. **`SHOULD-2`（遷移図宣言検証・境界明確化・二次ノイズ抑止）:**
   - `extract_mermaid_blocks()` の結果に基づき以下4境界を厳密に区別する。
     - Mermaid ブロック `0` 件: 従来どおり `[TPL-HEADING-MISSING]` を報告する。
     - Mermaid ブロック `2` 件以上、または終了フェンス不一致/未閉じ: `[SCR-TRN-INVALID]` を報告し、当該ブロックに対するエッジ比較および `[SCR-TRN-MISSING]` / `[SCR-TRN-EXTRA]` 出力を抑止する。
     - Mermaid ブロック `1` 件かつ中身が空（非空行 `0` 件）または先頭非空行が `STATE_DIAGRAM_HEADER` 以外（例: `flowchart TD`、`sequenceDiagram`、`stateDiagram`）: `parse_state_diagram_edges()` が後続行を走査せず単一の宣言エラー（`f"先頭宣言不正: 必須 '{STATE_DIAGRAM_HEADER}' がありません"`）のみを返却する。呼び出し元は `[SCR-TRN-INVALID]`（終了コード `1`）を報告し、当該図に対する `[SCR-TRN-MISSING]` / `[SCR-TRN-EXTRA]` の連鎖出力を抑止する。
     - 正常な `stateDiagram-v2` ブロック: 従来どおりエッジ解析・方向付きタプル双方向比較を実施する。
4. **`SHOULD-3`（SVG二次ノイズ抑止）:**
   - `check_screen_specification()` のSVG検証結果分岐において、`any(e.startswith(SVG_FATAL_ERROR_CODES) for e in svg_errs)` が真（`[SCR-SVG-MISSING]` または `[SCR-SVG-UNSAFE]` が先頭コードとして1件以上存在）の場合は部品ID双方向比較をスキップし、二次ノイズの `[SCR-SVG-COMP-MISSING]` および比較由来の `[SCR-SVG-COMP-EXTRA]` を出力しない。
   - `validate_wireframe_svg()` 自身による `PATH_PATTERN` 違反（Q-09）は他のXML内セキュリティ違反（禁止要素・属性・URI等）と併せて一括報告するため早期リターンしない仕様を維持する。XMLパース不能・0バイト・サイズ超過・DTD違反時は従来どおり早期リターンする。
5. **`SHOULD-4`（SVG亜種防御・GUI検出精密化・SSOT一本化）:**
   - `03_documentation_standard.md` の `## 3.7 静的SVG禁止要素リスト` に `animatetransform` と `animatemotion` を含む9種（`script`, `foreignobject`, `animate`, `animatetransform`, `animatemotion`, `set`, `iframe`, `embed`, `object`）を正本定義し、既存の `## 3.7 未確定事項のマーカー` を `## 3.8 未確定事項のマーカー` へ連番繰り下げする（`tpl_03_documentation_standard.md` も同期更新）。
   - `check_gui_screen_cross_ref()` では、`gui/app.js` から遷移先を抽出する前に、文字列リテラル（`'...'` / `"..."` / `` `...` ``、改行時の `'...'`/`"..."` リセット対応・エスケープ対応）および正規表現リテラル（`/ ... /flags`、文字クラス `[...]` 内 `/` 対応）を保持したまま、単一行コメント（`//...`）とブロックコメント（`/*...*/`）を空白置換する字句走査ヘルパー `strip_js_comments()`（`FN-DOC-033`）を適用する（`gui/app.js:81-82` の `.replace(/"/g, "&quot;")` / `.replace(/'/g, "&#39;")` で破綻しないこと）。
   - **`HC-86-01` 案A確定:** `gui/app.js:4085` が既に `await openDrawer("scr-013");` を直接呼出しているため、`openRawTelemetryDrawer` 固有検出を廃止し、コメント除去後の `openDrawer("scr-nnn")` 抽出のみに一本化する。
6. **`NITS-2`（回帰テストケース拡充）:**
   - `tests/test_verify_doc_syntax.py` の `unsafe_samples` へ `<set/>`、外部 `xlink:href`、`<animateTransform/>`、`<animateMotion/>` の個別テストケースを追加する。
7. **設計書・規約・テスト仕様・RTMの同期更新:**
   - `docs/00_project_charter/03_documentation_standard.md`（§3.5.4 参照先更新・`## 3.7 静的SVG禁止要素リスト` 表新設・`## 3.8 未確定事項のマーカー` 繰り下げ）および `docs/templates/tpl_03_documentation_standard.md` 同期。
   - `docs/03_detail_design/02_internal_interface_specification.md`（`INT-DOC-028`/`030`/`031` 差分更新、`INT-DOC-032`/`033` 追加）。
   - `docs/03_detail_design/03_program_specification.md`（`FN-DOC-027`〜`031` 差分更新、`FN-DOC-032`/`033` 追加）。
   - `docs/04_test/01_test_specification.md`（`TEST-UT-076` 禁止要素9種・動的読込等差分更新、`TEST-IT-057`/`TEST-ST-070` 整合確認）。
   - `docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md`。

### 2.2 やらないこと (Out of Scope)
- `PBI-085` で整備済みの `docs/03_detail_design/07_screen_specification.md` 全13画面および `docs/03_detail_design/assets/wireframes/scr-001.svg`〜`scr-013.svg` の内容・レイアウト変更。
- `gui/app.js` および `gui/index.html` の実装変更（`gui/app.js:4075-4086` の `openRawTelemetryDrawer()` は既に L4085 で `await openDrawer("scr-013");` を呼ぶタブ切替ラッパーであるため、呼出元3箇所へのインライン展開は行わない）。
- `docs/templates/tpl_07_screen_specification.md` 本体の書式変更（現行テンプレート L34-35, L67, L80-81 は既に自己検証要件を満たしている）。

### 2.3 曖昧さ4分類チェック結果
- **【未定義】:** 解消済み — テンプレート自己検証3条件、Mermaid 4境界（0件/複数・未閉じ/空・宣言不正/正常）のエラーコードと連鎖抑止、SVG致命エラーの `startswith` 判定、`PATH_PATTERN` の一括報告方針、JS字句走査の正規表現リテラル・改行リセット仕様、静的SVG禁止要素表の空集合/不在時のFail-Closed終了コード（`[RULE-MISSING]`=`2`、その他=`1`）をすべて明文化した。
- **【多義】:** 解消済み — 禁止曖昧語を排除し、件数・完全一致・終了コードで定義した。
- **【暗黙】:** 解消済み — 現行 `gui/app.js:4085` で `await openDrawer("scr-013");` が既に呼ばれていること、`gui/app.js:81-82` に `.replace(/"/g, "&quot;")` / `.replace(/'/g, "&#39;")` が存在すること、および `07_screen_specification.md` の全14 Mermaid ブロックが `stateDiagram-v2` 開始であることを実コード確認済み。
- **【矛盾】:** 解消済み — `HC-86-01`（案A）・`HC-86-02`（案A）の承認により、上位規約・コード・設計書・テスト仕様の完全SSOT化方針で統一した。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `tpl_07_screen_specification.md` から `3.1.1.2` のSVG画像プレースホルダ `./assets/wireframes/scr-nnn.svg` を除去・別パスへ変更した一時雛形、または `2.1` もしくは `3.1.4` の `stateDiagram-v2` 宣言を除去・別記法（`flowchart TD`）・未閉じ・複数ブロックへ変更した一時雛形、または `03_documentation_standard.md` から `## 3.7 静的SVG禁止要素リスト` 表を削除・空表化した一時規約, When `load_screen_spec_schema()` および `verify_doc_syntax.py` を実行する, Then `[RULE-MISSING]` を出力して終了コード `2` で Fail-Closed 遮断すること。
- [x] **AC-2:** Given `2.1` または `3.1.4` に (a) `flowchart TD` で始まる Mermaid ブロック、(b) 非空行が `0` 件の空 Mermaid ブロック、(c) 終了フェンスなしの未閉じ（または異種フェンス混在）ブロック、(d) 複数 Mermaid ブロックのいずれかを含む一時画面仕様書, When `verify_doc_syntax.py` を実行する, Then 全ケースで `[SCR-TRN-INVALID]` を検出して終了コード `1` を返し、かつ後続の `エッジ構文不正` および当該ブロック由来の `[SCR-TRN-MISSING]` / `[SCR-TRN-EXTRA]` 二次ノイズが `0` 件であること。
- [x] **AC-3:** Given XML構文エラー、`0` バイト、または禁止要素 `<script>` を含むSVGを参照する一時画面仕様書, When `verify_doc_syntax.py` を実行する, Then `[SCR-SVG-UNSAFE]` のみが報告され、二次ノイズの `[SCR-SVG-COMP-MISSING]` が `0` 件であること。
- [x] **AC-4:** Given `03_documentation_standard.md` の `## 3.7 静的SVG禁止要素リスト` から動的読込された禁止要素集合と、`<animateTransform/>`・`<animateMotion/>`・`<set/>`・外部 `xlink:href` を個別に含むSVG群, When `validate_wireframe_svg()` を実行する, Then 全4ケースすべてが `[SCR-SVG-UNSAFE]` で遮断されること。
- [x] **AC-5:** Given 一時 `gui/app.js` に `.replace(/"/g, "&quot;")` および `.replace(/'/g, "&#39;")` を含め、非実呼出（`// openDrawer("scr-013");`、`/* openDrawer("scr-013"); */`、`"openDrawer('scr-013')"`、`"https://example.com"`）または実呼出（`await openDrawer("scr-013");`）を用意した状態, When `SCR-013` 遷移欠落仕様書に対して `check_gui_screen_cross_ref()` を実行する, Then 非実呼出ケースでは `[SCR-TRN-MISSING]` が `0` 件となり、実呼出ありケースのみ `SCR-013` の `[SCR-TRN-MISSING]` が `1` 件検出されること。
- [x] **AC-6:** Given リポジトリ実ファイルに対する検証一式, When Docker コンテナ内で `python3 -m unittest tests.test_verify_doc_syntax -v`、`python3 .agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行する, Then 全件合格かつ終了コード `0` を返すこと。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-NFR-007`（上位規約 `docs/00_project_charter/03_documentation_standard.md` §3.5.4・新設 §3.7・§3.8、`docs/templates/tpl_03_documentation_standard.md`）
  - `MOD-DOC-001` / `PRG-DOC-001`（`docs/03_detail_design/02_internal_interface_specification.md` `INT-DOC-028`/`030`/`031` 差分・`INT-DOC-032`/`033` 追加、`docs/03_detail_design/03_program_specification.md` `FN-DOC-027`〜`031` 差分・`FN-DOC-032`/`033` 追加、`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`）
  - `TEST-UT-076`（`docs/04_test/01_test_specification.md:209`、`tests/test_verify_doc_syntax.py`）、`TEST-IT-057` / `TEST-ST-070` 整合確認
  - `docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md`
- **DB/外部IF変更の有無:** なし。
- **SSOT設計メモ:**
  - `verify_doc_syntax.py` 内の定数 `MD_IMAGE_LINK_RE`, `WIREFRAME_REL_DIR`, `WIREFRAME_PLACEHOLDER_PATH`, `STATE_DIAGRAM_HEADER`, `SVG_FATAL_ERROR_CODES` へ集約し、禁止SVG要素は `03_documentation_standard.md` `## 3.7 静的SVG禁止要素リスト` から `read_rule_table()` で動的読込する。
  - `extract_mermaid_blocks()`（`FN-DOC-032`）によりフェンス対（```` ``` ```` / `~~~`）の抽出と異常（未閉じ・異種終了・複数）判定を `load_screen_spec_schema()` / `check_screen_specification()` で単一化する。
  - `check_screen_specification()` でのSVG部品ID比較抑止は `e.startswith(SVG_FATAL_ERROR_CODES)` で行う。
  - `validate_wireframe_svg()` の `PATH_PATTERN` 違反は他違反との一括検出のため早期リターンしない。
  - `strip_js_comments()`（`FN-DOC-033`）は文字列リテラル・正規表現リテラル・改行リセットを扱う軽量字句走査とし、URL内 `//` や `gui/app.js:81-82` のような正規表現内クォートで破綻させない。
- **独立レビュー（`REV-086-SA-001`）`HUMAN-CHECK` 決定記録:**

| 管理ID | ① 論点 | 決定方針 | 理由 |
| :--- | :--- | :--- | :--- |
| **`HC-86-01`** | `openRawTelemetryDrawer` 固有検出の存廃 | **案A採用（人間承認済）** | `gui/app.js:4085` が既に `await openDrawer("scr-013");` を直接呼出しており、コメント除去後 `openDrawer("scr-nnn")` 一本化が SSOT かつ最もシンプル。 |
| **`HC-86-02`** | 静的SVG禁止要素9種のSSOT化方式 | **案A採用（人間承認済）** | `03_documentation_standard.md` に `## 3.7 静的SVG禁止要素リスト` 表を新設し、既存 `read_rule_table()` で Fail-Closed 動的読込することで完全 SSOT を実現。 |

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-NFR-007`（差分、`03_documentation_standard.md` §3.7 `静的SVG禁止要素リスト` 表新設、`tpl_03_documentation_standard.md` 同期）
- **追加・更新した設計書/モジュールID:** `MOD-DOC-001` / `PRG-DOC-001`（`02_internal_interface_specification.md`: `INT-DOC-028`/`030`/`031` 差分・`INT-DOC-032`/`033` 追加、`03_program_specification.md`: `FN-DOC-027`〜`031` 差分・`FN-DOC-032`/`033` 追加）
- **追加・更新したテストID:** `TEST-ST-070`（`[B1-Req]`）、`TEST-IT-057`（`[B2-Arch]`）、`TEST-UT-076`（`[B3-Detail]`）
- **独立レビュー記録:** Stage A→B `REV-086-SA-001`（`ROLE-ARCH`、`HC-86-01`/`HC-86-02` 案A承認反映・`review-gate` `PASS`）／Stage B 最終 `REV-086-SB-001`（`ROLE-QA`、`PASS`、`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD-1`〜`4`・`NITS-1`/`3` 今回対応済み / `NITS-2` 現行非該当のため任意見送り）
