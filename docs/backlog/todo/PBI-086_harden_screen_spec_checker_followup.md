---
pbi_id: "PBI-086"
title: "画面仕様書構文検査器のテンプレート自己検証・遷移図宣言検証・二次ノイズ抑止・SVG亜種防御強化"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [50]
related_req_ids: ["REQ-NFR-007"]
related_mod_ids: ["MOD-DOC-001"]
related_test_ids: ["TEST-UT-076"]
---

# [PBI-086] 画面仕様書構文検査器のテンプレート自己検証・遷移図宣言検証・二次ノイズ抑止・SVG亜種防御強化

> 関連 GitHub Issue: [#50 - docs: 画面仕様書の各画面パートへsvg形式のワイヤーフレーム（画面の見た目）項と当該画面を中心とした前後の画面への画面遷移図項を追加](https://github.com/N-Y-Public/marp-slide-mcp/issues/50)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 画面仕様書の画像および画面遷移図に対する自動検査の最終品質審査において、今回の受け入れ条件はすべて合格したものの、将来の改変ミスをより早く防ぐための改善提案4点が抽出された。
- 現時点の実害は存在しない軽微な強化項目であるため、後続の改善項目として計画的に管理する。

### 作業内容
- 雛形文書自身の更新ミスを検知できるよう、画像参照の記入例および画面遷移図の形式宣言が存在するかの自己検査を追加する。
- 画面遷移図のコード領域が正規の形式宣言で始まっているかを厳密に確かめる検査を追加する。
- 静的画像が不正または読み込み不能だった場合に、後続の部品ID不一致エラーが連鎖的に出力されないよう表示を抑止する。
- 動的アニメーション系の追加禁止要素の検討と、画面遷移先の呼び出し箇所を検出する処理の精密化を行う。

### 未対応時の影響・実害
- 将来、雛形文書や遷移図の宣言行を誤って変更した場合に、自動検査での早期検知が遅れる余地が残る。
- 静的画像に構文エラーが発生した際に、根本原因以外の部品不足エラーが併せて出力され、修正箇所の特定に手間取る可能性がある。

### 実施による効果
- 雛形と図の記述形式に対する自動防御がさらに強固になり、誤編集の混入を即座に防げる。
- 異常検出時のエラー出力が原因箇所のみに絞られ、自律開発エージェントや保守担当者の修正速度が向上する。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスおよび設計図書品質監査（`ROLE-QA`）の保守担当者
- **〜したい (I want to):** `PBI-085` 最終独立レビュー（`REV-085-SB-001`）で切り出された `SHOULD-1`〜`SHOULD-4` を後続改善として実装したい
- **なぜなら (So that):** テンプレート自己検証・遷移図宣言検証・エラーノイズ抑止・SVG亜種多層防御をさらに強化するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **`SHOULD-1`:** `load_screen_spec_schema()` で雛形 `tpl_07_screen_specification.md` 自身の `3.1.1.2 ワイヤーフレーム` にSVG画像プレースホルダ構文 `![...](./assets/wireframes/scr-nnn.svg)` が存在し、`2.1`/`3.1.4` に `stateDiagram-v2` フェンスが存在することを検証する。
2. **`SHOULD-2`:** `parse_state_diagram_edges()` にて Mermaid コードブロックの先頭非空行が `stateDiagram-v2` であることを必須検証する。
3. **`SHOULD-3`:** `check_screen_specification()` のSVG検証結果分岐において、`[SCR-SVG-MISSING]` だけでなく `[SCR-SVG-UNSAFE]` 発生時も部品ID双方向比較を抑止し、二次ノイズの `[SCR-SVG-COMP-MISSING]` 出力を防ぐ。
4. **`SHOULD-4`:** `FORBIDDEN_SVG_TAGS` への `animatetransform` / `animatemotion` 追加検討および `check_gui_screen_cross_ref()` の `openRawTelemetryDrawer(` 検出精密化（関数定義行を除外した呼び出し検出）を実施する。
5. 任意確認（`REV-085-SB-001` `NITS-2`）: `tests/test_verify_doc_syntax.py` の `unsafe_samples` へ `<set/>` と `xlink:href` の個別テストケースを追加する。

### 2.2 やらないこと (Out of Scope)
- `PBI-085` で整備済みの `07_screen_specification.md` 全13画面および `scr-001.svg`〜`scr-013.svg` のレイアウト変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `tpl_07_screen_specification.md` からSVG画像プレースホルダまたは `stateDiagram-v2` 宣言を除去した一時雛形, When `load_screen_spec_schema()` を実行する, Then `None` を返し `[RULE-MISSING]` 終了コード `2` で遮断されること。
- [ ] **AC-2:** Given `flowchart TD` で始まるMermaidブロックを含む一時画面仕様書, When `verify_doc_syntax.py` を実行する, Then `[SCR-TRN-INVALID]` を検出し終了コード `1` を返すこと。
- [ ] **AC-3:** Given XML構文エラーまたは `0` バイトのSVGを含む一時画面仕様書, When `verify_doc_syntax.py` を実行する, Then `[SCR-SVG-UNSAFE]` のみが報告され、二次ノイズの `[SCR-SVG-COMP-MISSING]` が `0` 件であること。
- [ ] **AC-4:** Given `gui/app.js` に関数定義のみ存在し呼び出しが `0` 件のモック状態, When `check_gui_screen_cross_ref()` を実行する, Then 未呼び出しの関数定義に誤反応せず、呼び出しありの場合のみ `SCR-013` 遷移欠落を検出すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-NFR-007`、`MOD-DOC-001` / `PRG-DOC-001`（`.agents/skills/ipa-traceability-validator/scripts/verify_doc_syntax.py`）、`TEST-UT-076`（`tests/test_verify_doc_syntax.py`）。
- **DB/外部IF変更の有無:** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
