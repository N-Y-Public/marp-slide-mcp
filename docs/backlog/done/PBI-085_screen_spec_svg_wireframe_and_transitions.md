---
pbi_id: "PBI-085"
title: "画面仕様書のSVGワイヤーフレーム・画面別遷移図追加とテンプレート駆動双方向検査の厳格化"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [50]
related_req_ids: ["REQ-NFR-007"]
related_mod_ids: ["MOD-DOC-001"]
related_test_ids: ["TEST-UT-004", "TEST-ST-010", "TEST-ST-070", "TEST-IT-057", "TEST-UT-076"]
---

# [PBI-085] 画面仕様書のSVGワイヤーフレーム・画面別遷移図追加とテンプレート駆動双方向検査の厳格化

> 関連 GitHub Issue: [#50 - docs: 画面仕様書の各画面パートへsvg形式のワイヤーフレーム（画面の見た目）項と当該画面を中心とした前後の画面への画面遷移図項を追加](https://github.com/N-Y-Public/marp-slide-mcp/issues/50)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 現在の画面仕様書は、文字による配置説明と簡易な箱図だけで構成されており、画面上の全構成物の見た目や、各画面からどの操作でどの画面へ移動するかの全体像をひと目で把握しづらい状態である。
- また、遷移一覧には複数の操作元や遷移元画面を1件の番号にまとめた記述、実際の画面挙動との食い違い、および運用監視画面に存在する移動操作の記載漏れが残っている。
- さらに、雛形に定義した必須項目や表構成が実際の仕様書にすべて書かれているかを機械的に確かめる仕組みが存在せず、図書更新時の抜け漏れを防げない課題がある。

### 作業内容
- 設計図書の記述ルールと画面仕様書の雛形を改訂し、全画面共通で「画面の見た目を示す静的画像（ワイヤーフレーム）」と「その画面を中心とした前後の画面遷移図」を必須項目として定める。
- 画面遷移の一覧表を「1つの番号につき1つの操作元と1つの移動先」に整理し、全体遷移図と画面仕様書の冒頭説明も含めて実際の画面挙動と食い違いのない状態へ更新する。
- 全13画面の静的ワイヤーフレーム画像と画面別遷移図を整備し、二重管理を避けて簡潔な構成へ一本化する。
- 自動構文検査を強化し、雛形の必須項目網羅、画像の安全性と部品の対応一致、画面遷移図の矢印方向を含む遷移一覧表との過不足ゼロを自動で検証して違反を即時遮断できるようにする。

### 未対応時の影響・実害
- 新しい画面や操作を追加した際に、仕様書と実際の画面の間で見た目や画面移動の食い違いが継続し、レビューや保守の手戻りが増える。
- 自律開発エージェントが仕様書を更新する際、必須項目の書き漏れや不正な形式の混入を自動検査で止められず、品質のばらつきが生じる。

### 実施による効果
- どの画面を見ても、すべての構成物の配置と前後の移動関係が即座に理解できるようになり、設計承認や保守作業の判断速度が向上する。
- 雛形を唯一の基準とした自動検査により、項目漏れ・安全性上の懸念・表と図の不一致を機械的にゼロ件へ維持でき、自律開発の堅牢性と保守のシンプルさが高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 画面仕様書をレビュー・保守するメンテナーおよび自律開発ハーネス
- **〜したい (I want to):** 全13画面（`SCR-001`〜`SCR-013`）の仕様パートに「構成物を網羅した静的SVGワイヤーフレーム」と「当該画面中心の直接遷移図（全遷移へ遷移IDおよび方向付与）」を追加し、テンプレート駆動かつ双方向の整合検査器をFail-Closedで強化したい
- **なぜなら (So that):** 後方互換シムや二重保守を排した単一正本（SSOT）構造のもとで、画面の見た目・部品・遷移の乖離と項目漏れを自動検査で確実に防ぎ、自律開発ハーネスとしての堅牢性とシンプルさを高めるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **設計図書記述標準の改訂（矛盾解消・リンク規定補足）**:
   - `docs/00_project_charter/03_documentation_standard.md` §3.5.4「4. 図はMermaid記法のみで描く。」を改訂し、画面仕様書のワイヤーフレームに限りリポジトリ内の安全な静的SVGファイルを必須許可する。
   - §4.2「`docs/` 内の図書へのMarkdown相対リンクを使わない」へ、`.svg` の静的画像資産は図書リンク禁止の対象外である旨を補足する（`MDLINK_PATTERN` の `.md` 限定挙動との整合を明文化する）。
   - 静的SVGの安全制約（`<!DOCTYPE` / `<!ENTITY` DTD宣言、`<script>` / `<foreignObject>` / `<animate>` / `<set>` / `<iframe>` / `<embed>` / `<object>`、イベント属性 `on*`、外部 `href` / `xlink:href`、`<style>` または `style=` 内の `@import` / 外部 `url(...)`、`javascript:` / `vbscript:` / `data:` URI、ホスト絶対パスの全面禁止）を規約へ明記する。
2. **画面仕様書テンプレート（単一スキーマ正本）の刷新**:
   - `docs/templates/tpl_07_screen_specification.md` を唯一の正本（SSOT）として以下の構造へ更新する（後方互換の旧見出し・旧列構成は残さない）。
     - `## 2.2 画面遷移定義`: 1行 = 1遷移IDのアトミック表（7列: `遷移ID | 遷移元画面 | 対象部品ID | 操作 | 遷移先画面 | 条件 | 上位ID`）へ刷新する。
     - `### 3.1.1 画面の見た目`: `#### 3.1.1.1 寸法と余白`、`#### 3.1.1.2 ワイヤーフレーム`（静的SVG画像リンク `![...](./assets/wireframes/scr-nnn.svg)` 必須）。旧Mermaid `flowchart` 配置図は廃止し、SVGへ一本化する（`HC-085-02` 案A確定）。
     - `### 3.1.2 画面部品`: 列 `部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置` を維持し、全操作対象部品（ボタン・リンク・コンボボックス・カード・タブ・ダイアログ・ヘッダー）へ一意の部品IDを振る。
     - `### 3.1.3 表示状態`: 列 `状態 | 表示条件 | 見た目の差分` を維持する。
     - `### 3.1.4 画面遷移図`: 当該画面を中心とし、当該画面が遷移元または遷移先となる直接遷移（自己遷移含む）を全件列挙するMermaid `stateDiagram-v2` ブロックを必須化する。ノード識別子は `SCR_NNN`（終了状態は `[*]` または `END`）に固定し、全エッジは `<遷移元ノード> --> <遷移先ノード> : TRN-NNN <操作要約>` の書式とする。
3. **正本画面仕様書（`docs/03_detail_design/07_screen_specification.md`）および全13画面SVGの整備**:
   - 冒頭 `## 1.1 目的` の記述（現在 `SCR-008〜SCR-011` で陳腐化）を `SCR-008〜SCR-013` へ更新する。
   - `docs/03_detail_design/assets/wireframes/scr-001.svg`〜`scr-013.svg`（3桁ゼロ埋め小文字、`SCR-1000` 以降は `scr-1000.svg` の4桁小文字）の静的SVGワイヤーフレーム13件を新規作成する。各SVGにはレイアウト枠および該当画面部品表の全構成物を描画し、各部品要素またはグループ要素（`<g>` グルーピング推奨）へ一意の `data-component-id="SCR-NNN-Cnn"` 属性を重複なく付与する（`viewBox` は画面寸法基準、ルート要素は `<svg xmlns="http://www.w3.org/2000/svg">` または無名前空間 `<svg>`、外部リソース参照禁止）。
     - 注記: `SCR-011` においてDOM上 `#scr-011-c02` 外側に配置されている `#btn-add-repo`・`#cfg-branch-strategy`・`#cfg-poll-interval` は、仕様書既存定義（`07_screen_specification.md` L573）どおりSVG上で `SCR-011-C02` に包含させて整合させる。
   - `## 2.2 画面遷移定義` を新7列アトミック形式へ再編し、`gui/index.html`・`gui/app.js` の実挙動およびスライド画面の遷移網羅を正本化する（`HC-085-01` 案A確定：外部参照 `0` 件確認済みのため `SCR-001`〜`SCR-013` 順に `TRN-001`〜連番でクリーン再採番し、`DOC-GOV-004` §2.2 へ承認済み移行PBI下での例外条件を1行追記する。`HC-085-03` 案A確定：終了先は `END` 固定、非部品操作の `対象部品ID` は `{SYSTEM, KEY:Escape, KEY:PageNext, OVERLAY}` のみ許可する）：
     - 既存の複数起点混在（`TRN-005`: `SCR-008-C02` / `SCR-008-C08`、`TRN-007`: `SCR-008-C04` / `SCR-008-C06`、`TRN-013`: `SCR-008-C01` / `SCR-008-C03`、`TRN-016`: `SCR-008` / `SCR-010` / `SCR-012`）を1遷移ID = 1遷移元画面・1対象部品・1操作・1遷移先画面へ分離する。
     - **実コードとの矛盾解消（`gui/app.js` L3097-3143 / L3348-3447）**: 現行 `TRN-006` の「返答保存」および `TRN-011` の「設定保存」は `closeAllDrawers()` を呼ばず画面内再描画を行うため、閉じる操作（`→ SCR-008`）と分離して自己遷移（`SCR-009 → SCR-009`、`SCR-011 → SCR-011`）として正確に定義する。
     - **欠落している画面部品・直接遷移の補完**:
       - `SCR-008-C01` の `#btn-open-raw-telemetry`（`gui/index.html` L51）を部品説明へ明記し、`SCR-008 → SCR-013` 遷移を紐付ける。
       - `SCR-010` ヘッダー（`gui/index.html` L295-301、閉じるボタンと `#btn-open-raw-from-env`）へ新規部品IDを採番・追加し、`SCR-010 → SCR-008` および `SCR-010 → SCR-013` を紐付ける。
       - `SCR-011-C05` の「キャンセル」ボタン（`gui/index.html` L506）による `SCR-011 → SCR-008` 閉鎖遷移を明記する。
       - `SCR-012-C03` の `#btn-open-settings-from-daemon`（`gui/index.html` L563）による `SCR-012 → SCR-011` 遷移を追加する。
       - `SCR-012-C06` の `#btn-open-raw-from-daemon`（`gui/index.html` L653）を部品説明へ明記し、`SCR-012 → SCR-013` 遷移を紐付ける。
       - `#drawer-backdrop` クリック（`gui/app.js` L2886）および `Escape` キー（`gui/app.js` L2893）による `SCR-009`〜`SCR-013` → `SCR-008` の閉鎖遷移を統一ルールで網羅する。
       - スライド画面 `SCR-001`〜`SCR-007` 間の直接遷移（`2.1` にある `SCR-002 → SCR-004`、`SCR-004 → SCR-005`、`SCR-005 → SCR-006`、`SCR-006 → SCR-007`、`SCR-007 → END`、および `SCR-001 → SCR-002`、`SCR-002 → SCR-002`）を漏れなく登録する。
   - `## 2.1 画面遷移図` を `## 2.2 画面遷移定義` と一致するよう同期更新する（欠落していた `TRN-002` / `TRN-004` / `SCR-012 → SCR-011` / `SCR-010 → SCR-013` / `SCR-012 → SCR-013` および自己遷移 `SCR-009` / `SCR-011` を反映し、エッジラベルへ `TRN-NNN` を付与する）。
   - `SCR-001`〜`SCR-013` の全13パートを刷新後のテンプレート構造（`3.x.1.2 ワイヤーフレーム` および `3.x.4 画面遷移図`）へ完全移行する。
4. **テンプレート駆動・双方向整合チェッカー（`verify_doc_syntax.py`）の強化**:
   - **スキーマ正本と実仕様書の明確な分離（自己検査誤爆の防止）**:
     - `docs/templates/tpl_07_screen_specification.md`（`id: TPL-DD-007` かつ `doc_type == "template"`）は**スキーマ正本**として扱い、実仕様書向けインスタンス検査（SVG実在・部品一致・遷移一致・`【TBD】` 禁止）は適用しない。テンプレート自身に対しては通常の構文検査（Frontmatter・見出し番号・リンク・禁止語・Q-09）に加えて、スキーマ解析可能性（必須章・`SCR-NNN` サンプルパート・表ヘッダ・SVG画像プレースホルダ構文・`stateDiagram-v2` フェンス存在）のみを検証する。
     - インスタンス検査対象は、`doc_type == "detail_design"` かつ `id == "DOC-DD-007"`（または同一 `id` のテスト用画面仕様書ファイル）に限定する。
   - ハードコード二重管理を避け、`tpl_07_screen_specification.md` から以下を実行時に動的取得し、対象画面仕様書の**全画面パート**に対して漏れなく検証する（Fail-Closed）：
     - 必須章・サブ見出し構造（`2.1`・`2.2`、および各 `SCR-NNN` 配下の `3.x.1`〜`3.x.4`・`3.x.1.1`〜`3.x.1.2`）
     - 各表の必須ヘッダ列名・列順（`2.2 画面遷移定義`、`3.x.2 画面部品`、`3.x.3 表示状態`）
     - `SCR-NNN` 直下属性表の必須項目キー（`上位ID`, `状態`, `後継ID`, `目的`, `表示条件`）および `3.x.1.1 寸法と余白` の必須行項目（`画面サイズ`, `余白`, `配色・フォント`）
   - 以下の固有エラーコードによる厳格検査を追加する（旧形式へのフォールバック・警告緩和は設けない）：
     - `[TPL-HEADING-MISSING]`: テンプレート必須見出し・画面パート内サブ見出し・属性表必須キー・`3.x.1.1` 必須行・`3.x.4` Mermaidコードフェンスの欠落、廃止済み見出し `配置図` の残存、または `DOC-DD-007` 内の `【TBD】` 残存。
     - `[TPL-TABLE-MISMATCH]`: テンプレート定義の表ヘッダ列名・列順との不一致。
     - `[SCR-SVG-MISSING]`: `ワイヤーフレーム` 節のSVG画像リンク欠落、リンク先ファイル名と親 `SCR-NNN` の不一致（厳密に `./assets/wireframes/scr-<nnn>.svg` であること）、`%2e%2e` 含むパストラバーサル、シンボリックリンクによる基準ディレクトリ外脱出、または対象SVGファイル不在。
     - `[SCR-SVG-UNSAFE]`: SVGファイルサイズ `0` バイトまたは `512KB`（`524,288` バイト）超過、XMLパース前の生テキストにおける `<!DOCTYPE` / `<!ENTITY` 混入、XML構文不正、ルート要素が `{http://www.w3.org/2000/svg}svg` または無名前空間 `svg` 以外、禁止要素（`script`, `foreignObject`, `animate`, `set`, `iframe`, `embed`, `object`）、`on*` イベント属性、外部 `href` / `xlink:href`、`<style>` または `style=` 属性内の `@import` / 外部 `url(...)`、`javascript:` / `vbscript:` / `data:` URI、またはホスト絶対パス混入。
     - `[SCR-SVG-COMP-MISSING]`: 当該画面の画面部品表にある `SCR-NNN-Cnn` がSVG内 `data-component-id` に存在しない。
     - `[SCR-SVG-COMP-EXTRA]`: SVG内 `data-component-id` が画面部品表に存在しない、空文字または規約正規表現 `^SCR-\d{3,4}-C\d{2}$` 不一致、または同一SVG内で同一 `data-component-id` が重複している。
     - `[SCR-TRN-INVALID]`: `2.2 画面遷移定義` における `TRN-NNN` 重複、1行内の複数画面・複数部品混在、未定義 `SCR-NNN` 参照、不正な `遷移先画面`（定義済み `SCR-NNN` と `END` 以外）、遷移元画面に属さない `SCR-NNN-Cnn` 参照、または許可集合 `{SYSTEM, KEY:Escape, KEY:PageNext, OVERLAY}` 外の `対象部品ID` トークン。
     - `[SCR-TRN-MISSING]`: `3.x.4 画面遷移図`（または `2.1 画面遷移図`）に、`2.2` から導出される該当エッジタプル `(遷移元ノード, 遷移先ノード, TRN-NNN)` が欠落している。
     - `[SCR-TRN-EXTRA]`: `3.x.4 画面遷移図`（または `2.1 画面遷移図`）に、`2.2` に存在しない `TRN-NNN`、逆向き矢印・誤遷移先による不一致エッジタプル、または当該画面を端点としない無関係エッジが存在する。
     - **再発防止クロスチェック（実GUI実装ドリフト検出）**: リポジトリに `gui/index.html`・`gui/app.js` が存在する場合、`data-screen-id="SCR-NNN"` が仕様書定義画面集合と一致し、`gui/app.js` 内の `openDrawer("scr-nnn")` / `openRawTelemetryDrawer(...)` が示す遷移先画面が `2.2 画面遷移定義` の遷移先として存在することを常時検証する（欠落時は `[SCR-TRN-MISSING]`、未定義画面参照は `[SCR-TRN-INVALID]` で遮断する）。
   - **異常系・終了コード規約（確定）**:
     - 入力ディレクトリ不在・規約図書（`03_documentation_standard.md`, `04_id_numbering_rules.md`, `tpl_07_screen_specification.md`）不在または解析不能時は、`[RULE-MISSING]`（ディレクトリ不在時は標準エラー出力）を出力して終了コード `2` で停止する。
     - 検査対象 `DOC-DD-007` において `SCR-NNN` パートが `0` 件の場合は `[TPL-HEADING-MISSING]` を出力して終了コード `1` で遮断する。
     - 対象図書・SVGファイルのUTF-8デコード不正・`OSError` 読込不能は握りつぶさず `[SCR-SVG-UNSAFE]` または `[DOC-READ-ERR]` を出力して終了コード `1` で遮断する。
     - 上記検査違反が `1` 件以上の場合はすべて終了コード `1`、違反 `0` 件の場合のみ終了コード `0` を返す。
5. **既存テスト・関連設計書の同期更新**:
   - `tests/test_verify_doc_syntax.py` の `test_templates_complete` を新テンプレート見出し・列定義へ更新し、`test_no_host_path_in_added_files` の走査対象へ `docs/03_detail_design/assets/wireframes/*.svg` を追加する。
   - `tests/test_verify_doc_syntax.py` に、9種エラーコード（`[TPL-HEADING-MISSING]`, `[TPL-TABLE-MISMATCH]`, `[SCR-SVG-MISSING]`, `[SCR-SVG-UNSAFE]`, `[SCR-SVG-COMP-MISSING]`, `[SCR-SVG-COMP-EXTRA]`, `[SCR-TRN-INVALID]`, `[SCR-TRN-MISSING]`, `[SCR-TRN-EXTRA]`）、境界値・セキュリティ（`0` バイト / `512KB` 超、`<!DOCTYPE` / `<!ENTITY`、`<style>@import`、外部 `url()`、`data:` / `vbscript:`、`<animate>` / `<iframe>` / `<embed>` / `<object>`、`%2e%2e`、symlink脱出、別画面SVGリンク、`data-component-id` 重複、逆向き遷移エッジ、不正予約語、`tpl_07` 不在時の終了コード `2`、`SCR-NNN` 0件、UTF-8不正）の単体テストおよび実リポジトリ総合検査を追加する。
   - `docs/01_requirements/01_requirements_specification.md`、`docs/03_detail_design/01_software_structure_design.md`、`docs/03_detail_design/02_internal_interface_specification.md`、`docs/03_detail_design/03_program_specification.md`、`docs/04_test/01_test_specification.md`、`docs/04_test/02_test_report.md`、`docs/05_traceability/01_traceability_matrix.md` を差分更新する。

### 2.2 やらないこと (Out of Scope)
- `gui/index.html` / `gui/app.js` / `gui/styles.css` およびスライド生成エンジン（`src/`, `marp.config.js`, `themes/`）の振る舞い変更（本PBIは仕様書・SVG資産・規約・テンプレート・検査器・テストの整備のみを行う）。
- `DOC-DD-007` 以外の他図書（`DOC-REQ-001`〜`DOC-DD-006`）に対する個別固有チェックロジック追加（見出し・表ヘッダ抽出ヘルパーは将来転用可能な簡潔な構成にする）。
- PNG/JPEG等のラスター画像生成や外部ツール（Figma・Playwright）への新規依存パッケージ導入。
- 後方互換維持のための旧見出し・旧6列遷移表・Mermaid配置図フォールバックモードの実装。

### 2.3 曖昧さ4分類の整理と `HUMAN-CHECK` 確認事項（4点セット）
| 分類 | 検出箇所 | 内容と本PBIでの整理方針 |
| :--- | :--- | :--- |
| **【矛盾】** | `03_documentation_standard.md` §3.5.4 | 「図はMermaid記法のみで描く。」とIssue #50の「ワイヤーフレームSVG画像」が衝突 → 規約図書を改訂し、画面仕様書のワイヤーフレームのみ静的SVGを必須許可する。 |
| **【矛盾】** | `07_screen_specification.md` `TRN-006`/`TRN-011` と `gui/app.js` | 既存仕様書は保存完了を `→ SCR-008` と記しているが、実コード `gui/app.js` L3097-3143 / L3348-3447 は `closeAllDrawers()` を呼ばない自己遷移である → 実コードへ合わせて自己遷移へ分離する。 |
| **【未定義】** | SVG内構成物と部品表の対応識別方式 | 人手・AIの双方で検証可能にするため、`data-component-id="SCR-NNN-Cnn"` 属性（一意・重複禁止）を標準規約とする。 |
| **【未定義】** | 画面別遷移図の方向範囲とエッジ検証 | Issue #50タイトル「前後の画面への画面遷移図」および本文「直接遷移できる全画面への画面遷移図」を満たすため、「当該画面が遷移元となる発遷移＋遷移先となる着遷移＋自己遷移」の全直接エッジを収録し、`(遷移元ノード, 遷移先ノード, TRN-NNN)` タプルで双方向検証する。 |
| **【多義】** | 既存混在遷移ID（`TRN-005`/`007`/`013`/`016`）の採番方針 | `HC-085-01` 案Aで確定（クリーン再採番＋`DOC-GOV-004` 例外追記＋再発防止クロスチェック導入）。 |
| **【暗黙】** | 二重保守の排除（Mermaid配置図の存廃） | `HC-085-02` 案Aで確定（Mermaid配置図を廃止し静的SVGワイヤーフレームへ一本化）。 |
| **【暗黙】** | 非部品操作の `対象部品ID` 予約語と終了先 `END` | `HC-085-03` 案Aで確定（終了先 `END` 固定、`{SYSTEM, KEY:Escape, KEY:PageNext, OVERLAY}`）。 |

#### 人間承認済み決定記録（2026-12-29）
- **`HC-085-01` → 案A 承認済み:** 外部参照 `0` 件確認済みのため、`TRN-001`〜連番でクリーン再採番し、`DOC-GOV-004` §2.2 へ承認済み移行PBI・外部参照 `0` 件限定の例外条件を1行追記する。あわせて再発防止策として、`verify_doc_syntax.py` へテンプレート駆動必須項目検証・タプル双方向一致・`gui/` 実コードクロスチェックを常時導入する。
- **`HC-085-02` → 案A 承認済み:** 既存 `#### 3.x.1.2 配置図`（Mermaid `flowchart` 全13箇所）を廃止し、`#### 3.x.1.2 ワイヤーフレーム`（静的SVG画像）へ一本化する。
- **`HC-085-03` → 案A 承認済み:** 終了先は `END` 固定、`対象部品ID` は定義済み `SCR-NNN-Cnn` または閉じた集合 `{SYSTEM, KEY:Escape, KEY:PageNext, OVERLAY}` のみ許可する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docs/00_project_charter/03_documentation_standard.md` が改訂済みである状態, When §3.5.4 および §4.2 を確認する, Then 画面仕様書のワイヤーフレームに限り安全な静的SVGファイルを必須許可する規定、禁止要素・属性・URI（`<!DOCTYPE` / `<!ENTITY` / `<script>` / `<foreignObject>` / `<animate>` / `<set>` / `<iframe>` / `<embed>` / `<object>` / `on*` / 外部 `href`・`xlink:href` / `@import` / 外部 `url(...)` / `javascript:`・`vbscript:`・`data:` URI / ホスト絶対パス）、および `.svg` 相対画像リンク許可の補足が明記されていること。
- [x] **AC-2:** Given `docs/templates/tpl_07_screen_specification.md`（`TPL-DD-007`, `doc_type: template`）が刷新済みである状態, When `verify_doc_syntax.py` をリポジトリ全体に対して実行する, Then テンプレートに `2.2 画面遷移定義` の7列ヘッダ（`遷移ID | 遷移元画面 | 対象部品ID | 操作 | 遷移先画面 | 条件 | 上位ID`）、`3.1.1.2 ワイヤーフレーム`（SVG画像リンク）、および `3.1.4 画面遷移図`（Mermaid `stateDiagram-v2`）が定義されており、かつテンプレート自身がインスタンス検査の誤爆（`[SCR-SVG-MISSING]`・`[SCR-TRN-MISSING]`・`[TPL-HEADING-MISSING]`）を起こさず違反 `0` 件であること。
- [x] **AC-3:** Given `docs/03_detail_design/07_screen_specification.md`（`DOC-DD-007`）に全13画面（`SCR-001`〜`SCR-013`）が記載され、`## 1.1 目的` が `SCR-008〜SCR-013` へ更新された状態, When `docs/03_detail_design/assets/wireframes/scr-001.svg`〜`scr-013.svg` を検証する, Then 全13ファイルが存在し、XML妥当・ルート要素許可名前空間適合・サイズ `1` バイト以上 `524,288` バイト以下・危険要素/DTD/CSS外部参照/禁止URI `0` 件・ホスト絶対パス `0` 件・同一SVG内 `data-component-id` 重複 `0` 件であり、各画面の部品表にある全部品IDとSVG内 `data-component-id` 属性集合が双方向で完全一致すること。
- [x] **AC-4:** Given `docs/03_detail_design/07_screen_specification.md` の `2.1 画面遷移図`、`2.2 画面遷移定義`、および全13画面の `3.x.4 画面遷移図` が整備された状態, When 整合検査を実行する, Then 全遷移行が1遷移ID = 1遷移元画面・1対象部品・1操作・1遷移先画面に分離され、`gui/app.js` 実装上の遷移（返答保存自己遷移 `SCR-009 → SCR-009`、設定保存自己遷移 `SCR-011 → SCR-011`、`SCR-008-C01` 生データ検証ボタン → `SCR-013`、`SCR-010` ヘッダー → `SCR-008` / `SCR-013`、`SCR-011-C05` キャンセル → `SCR-008`、`SCR-012-C03` → `SCR-011`、`SCR-012-C06` → `SCR-013`、背面クリックおよび `Escape` 閉鎖 → `SCR-008`）とスライド遷移（`SCR-001`〜`SCR-007` → `END`）が漏れなく登録され、かつ `2.1` および全13画面 `3.x.4` の `(遷移元ノード, 遷移先ノード, TRN-NNN)` タプル集合が `2.2` の定義と方向を含めて双方向で完全一致すること。
- [x] **AC-5:** Given 一時ディレクトリに違反別テストケース（必須見出し欠落、廃止見出し `配置図` 残存、属性表必須キー欠落、`3.x.1.1` 必須行欠落、`【TBD】` 残存、表ヘッダ不一致、SVG欠落、別画面SVGリンク、`%2e%2e` パストラバーサル、シンボリックリンク脱出、SVG `0` バイト / `524,289` バイト、`<!DOCTYPE` / `<!ENTITY`、`<script>` / `<foreignObject>` / `<animate>` / `<iframe>` / `<embed>` / `<object>`、`on*` 属性、外部 `href` / `xlink:href`、`<style>@import`、外部 `url(...)`、`data:` / `vbscript:` / `javascript:` URI、SVG部品ID欠落/余剰/重複/規約外、遷移定義複数画面混在、不正予約語/終了先、逆向き矢印・誤遷移先エッジ、画面遷移図 `TRN-NNN` 欠落/余剰、`SCR-NNN` 0件、UTF-8不正）を配置した状態, When `verify_doc_syntax.py` を実行する, Then 各ケースで対応する固有エラーコード（`[TPL-HEADING-MISSING]`, `[TPL-TABLE-MISMATCH]`, `[SCR-SVG-MISSING]`, `[SCR-SVG-UNSAFE]`, `[SCR-SVG-COMP-MISSING]`, `[SCR-SVG-COMP-EXTRA]`, `[SCR-TRN-INVALID]`, `[SCR-TRN-MISSING]`, `[SCR-TRN-EXTRA]`, `[DOC-READ-ERR]`）が検出され終了コード `1` を返し、`tpl_07_screen_specification.md` 不在時は `[RULE-MISSING]` を出力し終了コード `2` を返すこと。
- [x] **AC-6:** Given テンプレート更新・全13画面SVG追加・検査器拡張・テスト更新（`test_no_host_path_in_added_files` へのSVG走査追加を含む）が完了した状態, When Docker コンテナ内で `python3 -m unittest tests.test_verify_doc_syntax -v` および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行する, Then すべてのテストが合格し、トレーサビリティ断絶・構文違反がともに `0` 件かつ終了コード `0` であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `docs/00_project_charter/03_documentation_standard.md`（§3.5.4 図記法規定・§4.2 SVG資産補足）
  - `docs/00_project_charter/04_id_numbering_rules.md`（`HC-085-01` 案A確定に伴う §2.2 例外1行追記）
  - `docs/templates/tpl_07_screen_specification.md`（画面仕様書テンプレート正本刷新）
  - `docs/03_detail_design/07_screen_specification.md`（冒頭 `1.1`、`2.1`、`2.2`、全13画面刷新）
  - `docs/03_detail_design/assets/wireframes/scr-001.svg`〜`scr-013.svg`（新規静的SVG資産13件）
  - `.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`（テンプレート駆動見出し・表検証およびSVG・遷移タプル双方向検証の追加）
  - `docs/01_requirements/01_requirements_specification.md`（`REQ-NFR-007` 差分）
  - `docs/03_detail_design/01_software_structure_design.md`（`MOD-DOC-001` 責務差分）
  - `docs/03_detail_design/02_internal_interface_specification.md`・`docs/03_detail_design/03_program_specification.md`（新規補助関数の `INT-DOC-*` / `FN-DOC-*` 追加）
  - `docs/04_test/01_test_specification.md`・`docs/04_test/02_test_report.md`・`docs/05_traceability/01_traceability_matrix.md`
  - `tests/test_verify_doc_syntax.py`（旧見出し期待値更新・SVG Q-09走査追加・新規検証テスト追加）
- **DB/外部IF変更の有無:** なし（MCPツール・GUI HTTP API・永続ファイルスキーマの変更は伴わない）。
- **セキュリティ・プライバシー（Q-09）:** 全SVGからDTD宣言・危険要素・イベント属性・外部リソース参照・禁止URI・ホスト絶対パスを排除し、XMLパース前後の多層チェックで Fail-Closed 遮断する。
- **既存参照先行確認結果:** 全リポジトリ横断検索において、`TRN-\d{3}` の外部参照は `0` 件、`tests/` 内の影響箇所は `tests/test_verify_doc_syntax.py` L157 のみ、`scripts/autonomous_daemon.py` L2199 `HANDOFF_DOC_LINE_RANGE_TARGETS` はファイルパスのみ参照であることを確認済み。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-NFR-007`（差分更新完了）
- **追加・更新した設計書/モジュールID:** `MOD-DOC-001` / `PRG-DOC-001` / `INT-DOC-027`〜`031` / `FN-DOC-027`〜`031`（完了）
- **追加・更新したテストID:** `TEST-ST-070`、`TEST-IT-057`、`TEST-UT-076`（完了）
- **最終独立レビュー記録:** `REV-085-SB-001`（`ROLE-QA` / `PASS`、`MUST`: 0件、`HUMAN-CHECK`: 0件、`SHOULD`: 4件 → `PBI-086` へ切り出し済み）
