---
id: DOC-DD-007
title: 画面仕様書
doc_type: detail_design
version: 2.1.0
status: Approved
date: 2026-12-31
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - screen-specification
  - layout
---

# 1 本書の位置づけ

## 1.1 目的

「marp-slide-mcp」が提供する各スライド画面（`SCR-001`〜`SCR-007`）の見た目（レイアウト、寸法、部品配置、表示状態）、および24H365D自律開発運用監視GUI画面群（`SCR-008`〜`SCR-013`）の見た目と画面間の遷移関係を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- 画面から呼び出す機能の振る舞い: [[02_functional_specification#1 本書の位置づけ|機能仕様書]]
- 画面部品に表示するデータの型・桁・値域形式: [[06_data_structure_specification#1 本書の位置づけ|データ構造仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 初版作成（旧機能仕様書LAY仕様からの独立移管） |
| 1.1.0 | 2026-11-29 | PBI-027 | 24H365D自律開発運用監視GUI画面仕様（SCR-008〜SCR-011）および画面遷移（TRN-005〜TRN-012）の追加（Approved） |
| 1.2.0 | 2026-11-30 | PBI-027 | フルHD（1920×1080）常時表示コックピット（SCR-008）＋オンデマンドスライドオーバードロワー（SCR-009〜SCR-011）へのUX刷新（Approved） |
| 1.3.0 | 2026-11-30 | PBI-027 | Apple/Linear風ミニマル計器盤カンバン（3信号計器＋4列カンバン＋最大3行カード）へのv3 UX刷新反映（Approved） |
| 1.4.0 | 2026-12-01 | PBI-027 | Liquid Glassマテリアルおよび商用利用可能日本語フォント（`IBM Plex Sans JP` / `IBM Plex Mono`, SIL OFL 1.1）採用反映（Approved） |
| 1.5.0 | 2026-12-02 | PBI-028 | デーモン起動前プリフライト確認・制御・リアルタイムログドロワー（SCR-012）および画面遷移（TRN-013〜TRN-015）の追加（Approved） |
| 1.6.0 | 2026-12-05 | PBI-031 | `SCR-010-C01` 脱獄警告帯の自動隔離ON/OFF別文言分岐仕様を追加（Approved） |
| 1.7.0 | 2026-12-07 | PBI-042 | `SCR-012-C07` 監視GUIサーバー本体制御パネル（PID・コード世代署名・実行モード表示および停止・再起動操作）の追加と `TRN-015` 更新（Approved） |
| 1.8.0 | 2026-12-07 | PBI-043 | `SCR-012-C03` および `SCR-011-C02` へのプロバイダ連動AIモデル・思考レベル選択UI追加、`SCR-008-C06` の思考レベル併記表示を反映（Approved） |
| 1.9.0 | 2026-12-08 | PBI-046 | 生データリアルタイム監視・真実性検証ドロワー（`SCR-013`）および画面遷移（`TRN-016`〜`TRN-018`）を追加（Approved） |
| 1.10.0 | 2026-12-14 | PBI-055 | `SCR-011-C02` へ `agent_providers_catalog` 動的プロバイダ選択肢（`hermes`/`pi`/`llama-server` 含む）、9工程別 `stage_agents` 設定パネル、および推奨ハイブリッドプリセットワンクリック適用UIを追加（Approved） |
| 1.11.0 | 2026-12-19 | PBI-063 | `SCR-011` へ `branch_strategy` 選択・ポーリング間隔・合算並行上限（`1〜10`）表示およびリポジトリ単位制約連動UIを追加し、`SCR-012-C03` の重複設定入力欄を廃止して正本設定サマリー＋`SCR-011` 誘導導線へ一本化（Approved） |
| 1.12.0 | 2026-12-19 | PBI-064 | `SCR-008`「完了・PR」列最上部へ専用「ローカル承認待ちスタック」階層グループ（`SCR-008-C08`）を追加し、`SCR-009` へ「下から順マージキュー＆最下層限定Squash反映」（`SCR-009-C07`）を追加（Approved） |
| 1.13.0 | 2026-12-19 | PBI-066 | `SCR-012-C02`/`C03` へ `stage_agents` ハイブリッド適用状態サマリーおよび実使用プロバイダ集合統合プリフライト結果表示を反映（Approved） |
| 1.14.0 | 2026-12-25 | PBI-081 | `SCR-010` へ孤立セッション一括クリーンアップ操作・スタールバッジ・進行中Issueロック一覧（`SCR-010-C07`）・Liquid Glass インライン確認ダイアログ（`SCR-010-C08`）を追加し、`SCR-008-C04`/`C06` へスタール注意表示を追加（Approved） |
| 1.15.0 | 2026-12-28 | PBI-083 | `SCR-013-C01` へ「生ログ初期化」ボタンおよびインライン確認バー（`window.confirm` 不使用・対象選択 `all`/`commands`/`console`）を追加（Approved） |
| 2.0.0 | 2026-12-29 | PBI-085 | 全13画面へ静的SVGワイヤーフレームと画面別直接遷移図を追加し、Mermaid配置図を廃止してSVGへ一本化。`## 2.2 画面遷移定義` を7列アトミック表へ刷新し `TRN-001`〜`TRN-047` をクリーン再採番（`SCR-010-C09` 新設・実GUI挙動同期・`## 1.1` / `## 2.1` 同期完了）（Approved） |
| 2.1.0 | 2026-12-31 | PBI-095 | `SCR-011-C02` の `buildProviderOptionsHtml()` における固定8件フォールバック配列廃止（`appState.providerCatalog` 単一正本・9プロバイダ `mistral-vibe` 含む）および `SCR-012-C03` 読み取り専用サマリー維持方針を追記（Approved） |

# 2 画面遷移

## 2.1 画面遷移図

```mermaid
stateDiagram-v2
    [*] --> SCR_001
    SCR_001 --> SCR_003 : TRN-001 ページ送り
    SCR_001 --> SCR_002 : TRN-002 ページ送り
    SCR_002 --> SCR_002 : TRN-003 ページ送り
    SCR_002 --> SCR_004 : TRN-004 ページ送り
    SCR_003 --> SCR_002 : TRN-005 目次リンク選択
    SCR_003 --> SCR_002 : TRN-006 ページ送り
    SCR_004 --> SCR_005 : TRN-007 ページ送り
    SCR_005 --> SCR_006 : TRN-008 ページ送り
    SCR_006 --> SCR_007 : TRN-009 ページ送り
    SCR_007 --> [*] : TRN-010 デッキ終了

    [*] --> SCR_008
    SCR_008 --> SCR_011 : TRN-011 設定ギア押下
    SCR_008 --> SCR_012 : TRN-012 状態ピル押下
    SCR_008 --> SCR_013 : TRN-013 生データ検証押下
    SCR_008 --> SCR_009 : TRN-014 確認して返答押下
    SCR_008 --> SCR_012 : TRN-015 デーモン管理押下
    SCR_008 --> SCR_010 : TRN-016 環境計器押下
    SCR_008 --> SCR_010 : TRN-017 環境ラベル押下
    SCR_008 --> SCR_009 : TRN-018 スタックカード押下
    SCR_008 --> SCR_008 : TRN-019 SSE自動更新
    SCR_009 --> SCR_008 : TRN-020 閉じる押下
    SCR_009 --> SCR_008 : TRN-021 Esc押下
    SCR_009 --> SCR_008 : TRN-022 背面クリック
    SCR_009 --> SCR_009 : TRN-023 返答保存再描画
    SCR_009 --> SCR_009 : TRN-024 キュー操作再描画
    SCR_010 --> SCR_008 : TRN-025 閉じる押下
    SCR_010 --> SCR_008 : TRN-026 Esc押下
    SCR_010 --> SCR_008 : TRN-027 背面クリック
    SCR_010 --> SCR_013 : TRN-028 裏取り検証押下
    SCR_010 --> SCR_010 : TRN-029 隔離解除再描画
    SCR_010 --> SCR_010 : TRN-030 確認実行再描画
    SCR_011 --> SCR_008 : TRN-031 閉じる押下
    SCR_011 --> SCR_008 : TRN-032 キャンセル押下
    SCR_011 --> SCR_008 : TRN-033 Esc押下
    SCR_011 --> SCR_008 : TRN-034 背面クリック
    SCR_011 --> SCR_011 : TRN-035 設定保存再描画
    SCR_012 --> SCR_008 : TRN-036 閉じる押下
    SCR_012 --> SCR_008 : TRN-037 Esc押下
    SCR_012 --> SCR_008 : TRN-038 背面クリック
    SCR_012 --> SCR_011 : TRN-039 運用設定開く
    SCR_012 --> SCR_013 : TRN-040 生データ検証開く
    SCR_012 --> SCR_012 : TRN-041 デーモン制御再描画
    SCR_012 --> SCR_012 : TRN-042 GUI本体制御再描画
    SCR_013 --> SCR_008 : TRN-043 閉じる押下
    SCR_013 --> SCR_008 : TRN-044 Esc押下
    SCR_013 --> SCR_008 : TRN-045 背面クリック
    SCR_013 --> SCR_013 : TRN-046 タブ検索再描画
    SCR_013 --> SCR_013 : TRN-047 自動更新周期到達
```

## 2.2 画面遷移定義

| 遷移ID | 遷移元画面 | 対象部品ID | 操作 | 遷移先画面 | 条件 | 上位ID |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `TRN-001` | `SCR-001` | `KEY:PageNext` | ページ送り操作 | `SCR-003` | 目次スライドが存在する場合 | `FNC-004` |
| `TRN-002` | `SCR-001` | `KEY:PageNext` | ページ送り操作 | `SCR-002` | 目次スライドが存在しない場合 | `FNC-001` |
| `TRN-003` | `SCR-002` | `KEY:PageNext` | ページ送り操作 | `SCR-002` | 次ページが通常スライドの場合 | `FNC-001` |
| `TRN-004` | `SCR-002` | `KEY:PageNext` | ページ送り操作 | `SCR-004` | 次ページが2段組スライドの場合 | `FNC-003` |
| `TRN-005` | `SCR-003` | `SCR-003-C02` | 目次リンク選択 | `SCR-002` | 該当ページが存在する場合 | `FNC-004` |
| `TRN-006` | `SCR-003` | `KEY:PageNext` | ページ送り操作 | `SCR-002` | 次ページが通常スライドの場合 | `FNC-004` |
| `TRN-007` | `SCR-004` | `KEY:PageNext` | ページ送り操作 | `SCR-005` | 次ページが画像並列スライドの場合 | `FNC-003` |
| `TRN-008` | `SCR-005` | `KEY:PageNext` | ページ送り操作 | `SCR-006` | 次ページが会話形式スライドの場合 | `FNC-003` |
| `TRN-009` | `SCR-006` | `KEY:PageNext` | ページ送り操作 | `SCR-007` | 次ページがワイドスライドの場合 | `FNC-003` |
| `TRN-010` | `SCR-007` | `KEY:PageNext` | デッキ終了操作 | `END` | 最終スライド表示時 | `FNC-003` |
| `TRN-011` | `SCR-008` | `SCR-008-C01` | ヘッダー設定ギア押下 | `SCR-011` | GUIサーバー稼働時 | `FNC-014` |
| `TRN-012` | `SCR-008` | `SCR-008-C01` | ヘッダーデーモン状態ピル押下 | `SCR-012` | GUIサーバー稼働時 | `FNC-015` |
| `TRN-013` | `SCR-008` | `SCR-008-C01` | ヘッダー「生データ検証」ボタン押下 | `SCR-013` | GUIサーバー稼働時 | `FNC-016` |
| `TRN-014` | `SCR-008` | `SCR-008-C02` | 「確認して返答」ボタン押下 | `SCR-009` | GUIサーバー稼働時 | `FNC-014` |
| `TRN-015` | `SCR-008` | `SCR-008-C03` | 「デーモン開始・管理」ボタン押下 | `SCR-012` | GUIサーバー稼働時 | `FNC-015` |
| `TRN-016` | `SCR-008` | `SCR-008-C04` | 実行環境・隔離計器カード押下 | `SCR-010` | GUIサーバー稼働時 | `FNC-014` |
| `TRN-017` | `SCR-008` | `SCR-008-C06` | カンバンカード環境ラベル押下 | `SCR-010` | GUIサーバー稼働時 | `FNC-014` |
| `TRN-018` | `SCR-008` | `SCR-008-C08` | ローカルスタック階層カード押下 | `SCR-009` | GUIサーバー稼働時（該当層自動選択） | `FNC-014` |
| `TRN-019` | `SCR-008` | `SYSTEM` | SSEリアルタイムイベント受信 | `SCR-008` | SSE接続確立中 | `FNC-014` |
| `TRN-020` | `SCR-009` | `SCR-009-C01` | 閉じるボタン押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-021` | `SCR-009` | `KEY:Escape` | `Esc` キー押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-022` | `SCR-009` | `OVERLAY` | 暗転背景クリック | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-023` | `SCR-009` | `SCR-009-C04` | 「保存してデーモンへ反映」押下 | `SCR-009` | レポート選択中かつ本文非空 | `FNC-014` |
| `TRN-024` | `SCR-009` | `SCR-009-C07` | マージキュータブ切替・層操作実行 | `SCR-009` | ドロワー表示中 | `FNC-014` |
| `TRN-025` | `SCR-010` | `SCR-010-C09` | 閉じるボタン押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-026` | `SCR-010` | `KEY:Escape` | `Esc` キー押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-027` | `SCR-010` | `OVERLAY` | 暗転背景クリック | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-028` | `SCR-010` | `SCR-010-C09` | 「生データで裏取り検証」押下 | `SCR-013` | ドロワー表示中（ホストタブ表示） | `FNC-016` |
| `TRN-029` | `SCR-010` | `SCR-010-C05` | 手動隔離・再審査・ロック解除実行 | `SCR-010` | 対象ワーカーまたはロック存在時 | `FNC-014` |
| `TRN-030` | `SCR-010` | `SCR-010-C08` | 確認ダイアログ「確認して実行」押下 | `SCR-010` | 確認ダイアログ表示中 | `FNC-014` |
| `TRN-031` | `SCR-011` | `SCR-011-C01` | 閉じるボタン押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-032` | `SCR-011` | `SCR-011-C05` | 「キャンセル」ボタン押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-033` | `SCR-011` | `KEY:Escape` | `Esc` キー押下 | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-034` | `SCR-011` | `OVERLAY` | 暗転背景クリック | `SCR-008` | ドロワー表示中 | `FNC-014` |
| `TRN-035` | `SCR-011` | `SCR-011-C05` | 「保存して反映」ボタン押下 | `SCR-011` | 入力検証合格時 | `FNC-014` |
| `TRN-036` | `SCR-012` | `SCR-012-C01` | 閉じるボタン押下 | `SCR-008` | ドロワー表示中 | `FNC-015` |
| `TRN-037` | `SCR-012` | `KEY:Escape` | `Esc` キー押下 | `SCR-008` | ドロワー表示中 | `FNC-015` |
| `TRN-038` | `SCR-012` | `OVERLAY` | 暗転背景クリック | `SCR-008` | ドロワー表示中 | `FNC-015` |
| `TRN-039` | `SCR-012` | `SCR-012-C03` | 「運用設定を開く」ボタン押下 | `SCR-011` | ドロワー表示中 | `FNC-015` |
| `TRN-040` | `SCR-012` | `SCR-012-C06` | 「生データ検証を開く」ボタン押下 | `SCR-013` | ドロワー表示中 | `FNC-016` |
| `TRN-041` | `SCR-012` | `SCR-012-C04` | デーモン開始・安全終了・強制終了押下 | `SCR-012` | ドロワー表示中 | `FNC-015` |
| `TRN-042` | `SCR-012` | `SCR-012-C07` | GUIサーバー再起動・終了押下 | `SCR-012` | 確認チェック適合時 | `FNC-015` |
| `TRN-043` | `SCR-013` | `SCR-013-C01` | 閉じるボタン押下 | `SCR-008` | ドロワー表示中（自動更新停止） | `FNC-016` |
| `TRN-044` | `SCR-013` | `KEY:Escape` | `Esc` キー押下 | `SCR-008` | ドロワー表示中（自動更新停止） | `FNC-016` |
| `TRN-045` | `SCR-013` | `OVERLAY` | 暗転背景クリック | `SCR-008` | ドロワー表示中（自動更新停止） | `FNC-016` |
| `TRN-046` | `SCR-013` | `SCR-013-C03` | 5領域タブ切替・検索入力 | `SCR-013` | ドロワー表示中 | `FNC-016` |
| `TRN-047` | `SCR-013` | `SYSTEM` | 自動更新周期到達 | `SCR-013` | 自動更新が5s/10s/30s時 | `FNC-016` |

# 3 画面仕様

## 3.1 SCR-001 表紙スライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | デッキ全体の表紙および書誌メタ情報の提示 |
| 表示条件 | スライド1ページ目（`section[data-marpit-pagination="1"]`） |

### 3.1.1 画面の見た目

#### 3.1.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | 上部マージン 220px（タイトル行数により150pxまで縮小）、左右 60px |
| 配色・フォント | 背景白（#ffffff）、フォント `BIZ UDGothic` / `Noto Sans CJK JP` |

#### 3.1.1.2 ワイヤーフレーム

![SCR-001 ワイヤーフレーム](./assets/wireframes/scr-001.svg)

### 3.1.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-001-C01` | バナー画像 | 画像 | 表紙右上のアクセント装飾 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F05]] | 右上固定（幅240px） |
| `SCR-001-C02` | メインタイトル | テキスト | プレゼンテーションの本題 | [[06_data_structure_specification#2.2 DAT-TYP-002 TitleSlide|DAT-TYP-002-F01]] | 中央上（36pt太字） |
| `SCR-001-C03` | サブタイトル | テキスト | 補足説明・副題 | [[06_data_structure_specification#2.2 DAT-TYP-002 TitleSlide|DAT-TYP-002-F02]] | タイトル直下（20pt） |
| `SCR-001-C04` | 書誌メタ情報 | テキスト | 図書番号、所属、作成日 | [[06_data_structure_specification#2.2 DAT-TYP-002 TitleSlide|DAT-TYP-002-F03]] | 下部固定（y=540px） |
| `SCR-001-C05` | フッター帯 | 矩形 | プライマリカラー帯 | [[06_data_structure_specification#2.1 DAT-TYP-001 SlideDeck|DAT-TYP-001-F03]] | 下端（y=680px〜720px） |

### 3.1.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 1行タイトル | タイトルが30文字以下 | 上部マージン220px、フォント36pt |
| 複数行タイトル | タイトルが3行以上 | 上部マージン150px、フォント24pt縮小 |

### 3.1.4 画面遷移図

```mermaid
stateDiagram-v2
    [*] --> SCR_001
    SCR_001 --> SCR_003 : TRN-001 ページ送り
    SCR_001 --> SCR_002 : TRN-002 ページ送り
```

## 3.2 SCR-002 通常スライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-001` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 単一の主張とコンテンツ（本文・図表）の提示 |
| 表示条件 | 2ページ目以降の通常スライド |

### 3.2.1 画面の見た目

#### 3.2.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | 上部マージン 200px、左右 60px、下部 60px |
| 配色・フォント | 主張欄背景（#f2f4f8）、アクセントボーダー（4px） |

#### 3.2.1.2 ワイヤーフレーム

![SCR-002 ワイヤーフレーム](./assets/wireframes/scr-002.svg)

### 3.2.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-002-C01` | スライドタイトル | テキスト | ページの主題 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] | 左上（28pt太字） |
| `SCR-002-C02` | 主張帯 | テキスト | 1スライド1主張の結論 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F02]] | タイトル直下帯領域 |
| `SCR-002-C03` | 図表タイトル | テキスト | 図表の補足説明 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F03]] | 主張帯直下（18pt） |
| `SCR-002-C04` | 本文領域 | コンテンツ | 段落、箇条書き、表、図 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | 本文枠内（18pt基準） |
| `SCR-002-C05` | 出典 | テキスト | データの引用元・注釈 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F07]] | フッター手前（12pt） |
| `SCR-002-C06` | ページ番号 | テキスト | 現在ページ / 総ページ数 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] | 右下フッター帯内 |

### 3.2.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 主張なし | `claim` が未指定 | 本文上端が y=120px へ繰り上がり領域拡大 |
| 図表タイトルなし | `chartTitle` が未指定 | 本文上端が y=160px へ繰り上がり領域拡大 |

### 3.2.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_001 --> SCR_002 : TRN-002 ページ送り
    SCR_002 --> SCR_002 : TRN-003 ページ送り
    SCR_002 --> SCR_004 : TRN-004 ページ送り
    SCR_003 --> SCR_002 : TRN-005 目次リンク選択
    SCR_003 --> SCR_002 : TRN-006 ページ送り
```

## 3.3 SCR-003 目次スライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-004` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 全通常スライドのタイトルとページ番号リンクの一覧提示 |
| 表示条件 | `<!-- _class: toc -->` 指定時または自動生成時 |

### 3.3.1 画面の見た目

#### 3.3.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | 上部マージン 120px、左右 60px、下部 60px |
| 配色・フォント | ドットリーダー線（3px dotted）、ページ番号右寄せ |

#### 3.3.1.2 ワイヤーフレーム

![SCR-003 ワイヤーフレーム](./assets/wireframes/scr-003.svg)

### 3.3.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-003-C01` | 目次タイトル | テキスト | 「目次」または「Table of Contents」 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] | 左上固定 |
| `SCR-003-C02` | 目次項目リスト | リスト | スライドタイトルとページリンク | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] | 最大12項目を縦並び整列 |

### 3.3.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 1ページ目次 | 項目数が12項目以下 | 単一ページで完結 |
| 分割目次 | 項目数が13項目以上 | 13項目以降を「目次 (続き)」として次スライドに分割 |

### 3.3.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_001 --> SCR_003 : TRN-001 ページ送り
    SCR_003 --> SCR_002 : TRN-005 目次リンク選択
    SCR_003 --> SCR_002 : TRN-006 ページ送り
```

## 3.4 SCR-004 2段組スライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-003` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 左右2列に分割したコンテンツの対比表示 |
| 表示条件 | `<!-- _class: columns-2 -->` 指定時 |

### 3.4.1 画面の見た目

#### 3.4.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | カラム間ギャップ 4%、外周余白は通常スライドと同一（左右 60px、下部 60px） |
| カラム幅 | 各列 48% 幅、カラム間ギャップ 4% |
| 配色・フォント | 通常スライドと同一 |

#### 3.4.1.2 ワイヤーフレーム

![SCR-004 ワイヤーフレーム](./assets/wireframes/scr-004.svg)

### 3.4.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-004-C01` | 左カラム | コンテンツ | 左側の対比内容 | [[06_data_structure_specification#2.4 DAT-TYP-004 TwoColumns|DAT-TYP-004-F01]] | 左列（幅48%） |
| `SCR-004-C02` | 右カラム | コンテンツ | 右側の対比内容 | [[06_data_structure_specification#2.4 DAT-TYP-004 TwoColumns|DAT-TYP-004-F02]] | 右列（幅48%） |

### 3.4.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 標準 | 通常の2段組 | 左右均等分割 |

### 3.4.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_002 --> SCR_004 : TRN-004 ページ送り
    SCR_004 --> SCR_005 : TRN-007 ページ送り
```

## 3.5 SCR-005 画像並列スライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-003` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 複数画像（2〜4枚）の横並びグリッド表示 |
| 表示条件 | `<!-- _class: images-2 -->`〜`images-4` 指定時 |

### 3.5.1 画面の見た目

#### 3.5.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | グリッド間ギャップ 2%〜4%、外周余白は通常スライドと同一（左右 60px、下部 60px） |
| グリッド配置 | 2枚時は各48%、3枚時は各31%、4枚時は各23% |
| 配色・フォント | 画像枠シャドウ、直下太字キャプション（14pt） |

#### 3.5.1.2 ワイヤーフレーム

![SCR-005 ワイヤーフレーム](./assets/wireframes/scr-005.svg)

### 3.5.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-005-C01` | 画像グリッド | グリッド | 画像とキャプションの組 | [[06_data_structure_specification#2.5 DAT-TYP-005 ImageGridItem|DAT-TYP-005]] | 横一列等幅均等配置 |

### 3.5.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 2枚並列 | `images-2` | 2列グリッド |
| 3枚並列 | `images-3` | 3列グリッド |
| 4枚並列 | `images-4` | 4列グリッド |

### 3.5.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_004 --> SCR_005 : TRN-007 ページ送り
    SCR_005 --> SCR_006 : TRN-008 ページ送り
```

## 3.6 SCR-006 会話形式スライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-003` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 発言者アイコンと吹き出しによる会話タイムラインの提示 |
| 表示条件 | `<!-- _class: conversation-content -->` 指定時 |

### 3.6.1 画面の見た目

#### 3.6.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | 吹き出し内パディング 12px、角丸 8px、外周余白は通常スライドと同一（左右 60px、下部 60px） |
| 吹き出し余白 | パディング 12px、角丸 8px |
| 配色・フォント | 吹き出し背景（`color-mix` による薄いプライマリ色） |

#### 3.6.1.2 ワイヤーフレーム

![SCR-006 ワイヤーフレーム](./assets/wireframes/scr-006.svg)

### 3.6.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-006-C01` | アイコン・発言者 | 画像・テキスト | 発言者の識別表示 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | 左側配置（幅60px） |
| `SCR-006-C02` | 吹き出し | 矩形・テキスト | 発言テキスト | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | アイコン右側吹き出し |

### 3.6.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 標準 | 箇条書き構文 | 交互または順次タイムライン表示 |

### 3.6.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_005 --> SCR_006 : TRN-008 ページ送り
    SCR_006 --> SCR_007 : TRN-009 ページ送り
```

## 3.7 SCR-007 ワイドコンテンツスライド

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-003` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 主張帯を排し画面全域を使用した巨大図表の表示 |
| 表示条件 | `<!-- _class: wide-content -->` 指定時 |

### 3.7.1 画面の見た目

#### 3.7.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | 960px × 720px (4:3) または 1280px × 720px (16:9) |
| 余白 | 上部マージン 80px、左右 40px、下部 50px |
| 配色・フォント | 通常スライドと同一 |

#### 3.7.1.2 ワイヤーフレーム

![SCR-007 ワイヤーフレーム](./assets/wireframes/scr-007.svg)

### 3.7.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-007-C01` | スライドタイトル | テキスト | 主題 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] | 左上固定 |
| `SCR-007-C02` | 広域コンテンツ | コンテンツ | 表やMermaid図 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | 画面全域（高さ570px） |

### 3.7.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 標準 | `wide-content` 指定 | 主張帯を非表示とし本文領域を上部へ拡大 |

### 3.7.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_006 --> SCR_007 : TRN-009 ページ送り
    SCR_007 --> [*] : TRN-010 デッキ終了
```

## 3.8 SCR-008 フルHD常時監視コックピット（計器盤カンバン）

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | Apple・Linear風の余白と低文字密度の計器盤カンバン構成により、フルHDモニター常時表示のまま「いま自分が対応すべきことがあるか」「稼働中Issueの進捗・モデル・経過時間」「環境・隔離の安全性」を文字を読まず信号ランプと進捗バーで即座に判別できるようにする |
| 表示条件 | GUIルートURL（`http://127.0.0.1:8787/`）アクセス時 |

### 3.8.1 画面の見た目

#### 3.8.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD固定基準 `1920px × 1080px`（左サイドバーなし・縦横スクロールなし・4列均等カンバン構成） |
| 余白 | ミニマルヘッダー高さ `56px`、外周余白 `32px`〜`40px`、計器カード3列間ギャップ `24px`、カンバン4列間ギャップ `24px`、カード内余白 `16px` |
| 配色・フォント | Liquid Glass仕様: 背面パール・オーロラ拡散グラデーション（`#dbeafe`・`#ede9fe`・`#cffafe`・`#f8fafc`）、半透明ガラス面、主インク `#0f172a`、補助 `#64748b`、信号LED（正常 `#10b981`・進行 `#3b82f6`・要対応 `#f59e0b`・脱獄検知 `#ef4444`）。フォント: `'IBM Plex Sans JP', 'Zen Kaku Gothic New', sans-serif`（SIL OFL 1.1）および `'IBM Plex Mono', monospace` |

#### 3.8.1.2 ワイヤーフレーム

![SCR-008 ワイヤーフレーム](./assets/wireframes/scr-008.svg)

### 3.8.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-008-C01` | ミニマルヘッダー帯 | ヘッダー帯 | ブランド名、リポジトリ切替プルダウン、実デーモン連動制御ピル（`● デーモン稼働中` / `○ デーモン停止中`）、SSE稼働ピル、JST時刻、「生データ検証」ボタン（`#btn-open-raw-telemetry`）、設定ギア | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F01]] | 画面最上部全幅（高さ `56px`） |
| `SCR-008-C02` | 要対応・日報計器カード | 計器カード | メンテナー対応要否の主役ゲージ（信号ドット、未対応件数、1行要約、「確認して返答」ボタン） | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F08]] | 上段計器ストリップ左（3列均等） |
| `SCR-008-C03` | 稼働パイプライン計器カード | 計器カード | 稼働ワーカー数/並行上限、細進捗バー、残存Issue数、Open PR数、「デーモン開始・管理」ボタン | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F03]] | 上段計器ストリップ中央（3列均等） |
| `SCR-008-C04` | 実行環境・隔離計器カード | 計器カード | 隔離安全ランプ（`● すべて安全` または `● 脱獄検知`）、`Local` / `Docker` / `Cloud` 稼働件数、スタール/孤立ロック件数 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F08]] | 上段計器ストリップ右（3列均等） |
| `SCR-008-C05` | 4列ミニマルカンバン | カンバンボード | `待機`・`設計・審査`・`実装・検証`・`完了・PR` の4列と各列件数バッジ | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F05]] | 下段メイン領域（4列均等・横スクロールなし） |
| `SCR-008-C06` | ミニマルIssueカード | カード | 1行目:状態ドット+Issue番号+リポジトリ名+経過時間 / 2行目:タイトル / 3行目:進捗バー+モデル・ロール・環境・スタールマイクロバッジ（最大3行） | [[06_data_structure_specification#2.13 DAT-TYP-013 IssuePipelineCard|DAT-TYP-013]] | 各カンバン列内縦並び（角丸 `12px`, 余白 `16px`） |
| `SCR-008-C07` | SSE自動同期制御 | 状態インジケータ | 信号ランプ・進捗バー・経過時間のバックグラウンド自動同期制御 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F07]] | 非表示コントローラ（ヘッダーランプ連動） |
| `SCR-008-C08` | ローカル承認待ちスタック階層グループ | スタック階層カード群 | `Layer 1`→`Layer 2`→`Layer 3` の積上順、依存チェーン（`main ← #xx`）、4値状態バッジ、変更規模、クリック時の `SCR-009` 該当層遷移 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F10]] | `完了・PR` 列（`#lane-cards-done_pr`）最上部 |

### 3.8.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 静穏稼働 (`ALL_CLEAR`) | 要確認レポート0件かつ境界異常0件 | 全計器が白基調＋緑ドットで静穏表示 |
| 要判断 (`ACTION_REQUIRED`) | `pending_reports_inbox` に未返答・要判断が1件以上 | `SCR-008-C02` にアンバードット（`#f59e0b`）とCTAを強調表示 |
| 脱獄検知 (`ESCAPE_ALERT`) | `sandbox_summary` の異常件数が1件以上 | `SCR-008-C04` のランプが赤色（`#ef4444`）へ変化 |

### 3.8.4 画面遷移図

```mermaid
stateDiagram-v2
    [*] --> SCR_008
    SCR_008 --> SCR_011 : TRN-011 設定ギア押下
    SCR_008 --> SCR_012 : TRN-012 状態ピル押下
    SCR_008 --> SCR_013 : TRN-013 生データ検証押下
    SCR_008 --> SCR_009 : TRN-014 確認して返答押下
    SCR_008 --> SCR_012 : TRN-015 デーモン管理押下
    SCR_008 --> SCR_010 : TRN-016 環境計器押下
    SCR_008 --> SCR_010 : TRN-017 環境ラベル押下
    SCR_008 --> SCR_009 : TRN-018 スタックカード押下
    SCR_008 --> SCR_008 : TRN-019 SSE自動更新
    SCR_009 --> SCR_008 : TRN-020 閉じる押下
    SCR_009 --> SCR_008 : TRN-021 Esc押下
    SCR_009 --> SCR_008 : TRN-022 背面クリック
    SCR_010 --> SCR_008 : TRN-025 閉じる押下
    SCR_010 --> SCR_008 : TRN-026 Esc押下
    SCR_010 --> SCR_008 : TRN-027 背面クリック
    SCR_011 --> SCR_008 : TRN-031 閉じる押下
    SCR_011 --> SCR_008 : TRN-032 キャンセル押下
    SCR_011 --> SCR_008 : TRN-033 Esc押下
    SCR_011 --> SCR_008 : TRN-034 背面クリック
    SCR_012 --> SCR_008 : TRN-036 閉じる押下
    SCR_012 --> SCR_008 : TRN-037 Esc押下
    SCR_012 --> SCR_008 : TRN-038 背面クリック
    SCR_013 --> SCR_008 : TRN-043 閉じる押下
    SCR_013 --> SCR_008 : TRN-044 Esc押下
    SCR_013 --> SCR_008 : TRN-045 背面クリック
```

## 3.9 SCR-009 日報・週報閲覧および即時返答ドロワー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 計器盤カンバンの文脈を保ったまま、日報（`07:30` / `11:50` / `18:00 JST`）および週報（毎週水曜 `16:00 JST`）の閲覧とコメント・指示タグ返答、および下から順マージキュー操作を行う |
| 表示条件 | `SCR-008-C02` の「確認して返答」押下時、または `SCR-008-C08` のスタックカード押下時 |

### 3.9.1 画面の見た目

#### 3.9.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `70%` [`1344px`]） |
| 余白 | ドロワー内周余白 `32px`、ヘッダー高さ `56px`、左Markdown本文ペイン `56%`、右返答コンソールペイン `44%`、ペイン間余白 `24px` |
| 配色・フォント | Liquid Glassドロワー仕様: `rgba(255,255,255,0.80)`、保存CTA `#0f172a`、本文 `'IBM Plex Sans JP', sans-serif`、同期プレビュー `'IBM Plex Mono', monospace` |

#### 3.9.1.2 ワイヤーフレーム

![SCR-009 ワイヤーフレーム](./assets/wireframes/scr-009.svg)

### 3.9.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-009-C01` | ドロワーヘッダー・切替器 | ヘッダー | タイトル、種別切替プルダウン、`✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F01]] | ドロワー最上部（高さ `56px`） |
| `SCR-009-C02` | Markdown本文ビューア | 本文表示枠 | エグゼクティブサマリー、要確認事項カード、審査サマリー | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F08]] | ドロワー左列（幅 `56%`） |
| `SCR-009-C03` | ワンクリック指示プリセット | チップ群 | `[APPROVE: ...]`・`[REJECT: ...]`・`[PRIORITY: #xx]` のワンクリック挿入チップ | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F09]] | ドロワー右列上部 |
| `SCR-009-C04` | コメント・返答フォーム | フォーム | 自由記述・指示タグ入力欄と「保存してデーモンへ反映」ボタン | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F09]] | ドロワー右列中央 |
| `SCR-009-C05` | 状態JSON同期プレビュー | コード表示枠 | `approved_ids`・`rejected_ids`・`priority_order` のリアルタイムプレビュー | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F06]] | ドロワー右列下部 |
| `SCR-009-C06` | 返答ステータスバッジ | バッジ | 「判断待ち」「返答済み」「確認済み」状態表示 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F07]] | ヘッダー内 |
| `SCR-009-C07` | 下から順マージキューパネル | タブ切替＋承認・公開コンソール | 「日報・週報＆返答」切替タブ、層一覧、4タブ（Diff/Stage B/HC/完了コメント）、最下層限定Squash公開ボタン、Drop、手動Restackボタン | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] | ドロワー上部切替タブおよびマージキュー領域 |

### 3.9.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 要判断レポート表示時 | `escalation_count` が1件以上 | 「判断待ち」アンバーピルを表示し、判断依頼カードをアンバー細枠で表示 |
| 返答保存・同期完了 | `POST /api/v1/reports/{id}/reply` 成功時 | `SCR-009-C06` が緑ドット「返答済み」へ変わりドロワー内再描画する |
| 自由記述のみ送信 | 入力テキストに指示タグを含まない | Markdownコメント欄へ追記保存し `approved_ids` は変更しない |

### 3.9.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_008 --> SCR_009 : TRN-014 確認して返答押下
    SCR_008 --> SCR_009 : TRN-018 スタックカード押下
    SCR_009 --> SCR_008 : TRN-020 閉じる押下
    SCR_009 --> SCR_008 : TRN-021 Esc押下
    SCR_009 --> SCR_008 : TRN-022 背面クリック
    SCR_009 --> SCR_009 : TRN-023 返答保存再描画
    SCR_009 --> SCR_009 : TRN-024 キュー操作再描画
```

## 3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 全ワーカーの実行環境（`local` / `local-vm` / `cloud`）、4層境界検査結果、手動隔離・再審査・一括クリーンアップ・ロック解除、およびマスク済み監査証跡ログを詳細表示する |
| 表示条件 | `SCR-008-C04` 計器カード押下時または `SCR-008-C06` カード環境ラベル押下時 |

### 3.10.1 画面の見た目

#### 3.10.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `72%` [`1382px`]） |
| 余白 | ドロワー内周余白 `32px`、3区分カード横3列（間隔 `16px`）、ワーカー行高さ `48px`、監査ログ最大高さ `220px` |
| 配色・フォント | Liquid Glassドロワー仕様: `rgba(255,255,255,0.80)`、脱獄バナー `rgba(254,226,226,0.72)`・`#ef4444` ドット、監査ログ `rgba(15,23,42,0.88)` |

#### 3.10.1.2 ワイヤーフレーム

![SCR-010 ワイヤーフレーム](./assets/wireframes/scr-010.svg)

### 3.10.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-010-C01` | 脱獄警告帯 | インライン通知 | `ESCAPE_DETECTED` 発生時の検知理由・`ERR-ENV-005`・隔離状態に応じた見出し | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F08]] | ドロワー最上部 |
| `SCR-010-C02` | 環境3区分サマリー | カード3枚 | `local`・`local-vm`・`cloud` 別の稼働数、隔離数、ポリシー準拠状態 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F05]] | 警告帯直下横3列 |
| `SCR-010-C03` | 環境・健全性フィルタ | フィルタバー | 環境区分セレクト・健全性セレクトおよび「孤立セッションを一括クリーンアップ」ボタン | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F01]] | リスト上部 |
| `SCR-010-C04` | 4層境界ステータスリスト | テーブル | セッションID、リポジトリ・Issue、環境区分、相対パス、4層信号ドット、スタールバッジ | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F09]] | 中央領域（行高 `48px`） |
| `SCR-010-C05` | 隔離・解除操作アクション | ボタン | 「手動隔離」「再審査・解除」および「ロック解除」ボタン | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F06]] | 警告帯・リスト操作列 |
| `SCR-010-C06` | 折りたたみ監査ログ | ログパネル | 普段は折りたたまれたJST監査証跡ログ | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F10]] | ドロワー下部 |
| `SCR-010-C07` | 進行中Issueロック一覧 | テーブル | `in_progress_locks[]` の各Issue状態、生存/死亡PID件数、ロック解除ボタン | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] | セッション表直下 |
| `SCR-010-C08` | インライン確認ダイアログ | 確認パネル | `window.confirm` 不使用のLiquid Glass確認UI（件数・チェックボックス・キャンセル・確認して実行） | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] | フィルタバー直下（操作時のみ展開） |
| `SCR-010-C09` | ドロワー操作ヘッダー | ヘッダー | タイトル、「生データで裏取り検証」ボタン（`#btn-open-raw-from-env`）、`✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F01]] | ドロワー最上部（高さ `56px`） |

### 3.10.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 全セッション正常 | `ESCAPE_DETECTED` 件数が0件 | `SCR-010-C01` を非表示とし監査ログを初期折りたたみ状態にする |
| 脱獄・境界逸脱検知 | `health_status === 'ESCAPE_DETECTED'` が1件以上 | `SCR-010-C01` を赤細枠インライン通知として表示し監査ログを自動展開する |

### 3.10.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_008 --> SCR_010 : TRN-016 環境計器押下
    SCR_008 --> SCR_010 : TRN-017 環境ラベル押下
    SCR_010 --> SCR_008 : TRN-025 閉じる押下
    SCR_010 --> SCR_008 : TRN-026 Esc押下
    SCR_010 --> SCR_008 : TRN-027 背面クリック
    SCR_010 --> SCR_013 : TRN-028 裏取り検証押下
    SCR_010 --> SCR_010 : TRN-029 隔離解除再描画
    SCR_010 --> SCR_010 : TRN-030 確認実行再描画
```

## 3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 複数リポジトリ監視対象（`repositories[]`）、並行上限、CLIプロバイダ、工程別エージェント設定、定時レポートスケジュール、およびGUIセキュリティ設定を管理する |
| 表示条件 | `SCR-008-C01` 設定ギア押下時または `SCR-012-C03` 「運用設定を開く」押下時 |

### 3.11.1 画面の見た目

#### 3.11.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `66%` [`1267px`]） |
| 余白 | ドロワー内周余白 `32px`、設定グループ間区切り線 `1px solid #e2e8f0`、固定フッター高さ `64px` |
| 配色・フォント | Liquid Glassドロワー仕様: `rgba(255,255,255,0.80)`、保存CTA `#0f172a`、本文 `'IBM Plex Sans JP', sans-serif` |

#### 3.11.1.2 ワイヤーフレーム

![SCR-011 ワイヤーフレーム](./assets/wireframes/scr-011.svg)

### 3.11.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-011-C01` | ドロワー操作ヘッダー | ヘッダー | タイトル「マルチリポジトリ・並行度・運用設定」と `✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] | ドロワー最上部 |
| `SCR-011-C02` | 監視リポジトリ設定群 | カードリスト＋統制バー | `branch_strategy` 選択、ポーリング間隔、合算並行上限メータ、`+ リポジトリを追加` ボタン、各リポジトリの有効トグル・並行数・プロバイダ/モデル/思考レベル・9工程別 `stage_agents` パネル・推奨プリセット | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] | 第1セクション |
| `SCR-011-C03` | レポートスケジュール群 | 情報ブロック | 日報3枠（`07:30`/`11:50`/`18:00`）・週報（水曜`16:00`）・事前アカウント検証ゲート状態 | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F01]] | 第2セクション |
| `SCR-011-C04` | セキュリティ統制設定群 | フォームブロック | Docker隔離強制、ホストローカルCLI許可、自動隔離トグル、任意Bearerトークン入力欄、Bind/Origin情報 | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F01]] | 第3セクション |
| `SCR-011-C05` | スティッキーフッター | 操作帯 | 保存結果フィードバック、「キャンセル」ボタン、「保存して反映」主CTAボタン | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F02]] | ドロワー最下部固定 |

### 3.11.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 単一リポジトリ既定構成 | `local_stacked` かつ有効リポジトリ1件 | 並行数入力を `1` 制約とし注記を表示 |
| マルチリポジトリ・並行許容構成 | 有効リポジトリ2件以上または `current_branch` | 合算並行上限（`N / 10`）を表示し保存時はドロワー内フィードバックを表示 |

### 3.11.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_008 --> SCR_011 : TRN-011 設定ギア押下
    SCR_011 --> SCR_008 : TRN-031 閉じる押下
    SCR_011 --> SCR_008 : TRN-032 キャンセル押下
    SCR_011 --> SCR_008 : TRN-033 Esc押下
    SCR_011 --> SCR_008 : TRN-034 背面クリック
    SCR_011 --> SCR_011 : TRN-035 設定保存再描画
    SCR_012 --> SCR_011 : TRN-039 運用設定開く
```

## 3.12 SCR-012 デーモン起動前プリフライト確認・制御・リアルタイムログドロワー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-015` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 起動前プリフライト確認、1クリック開始・安全終了・強制終了、バックグラウンド継続説明、GUIサーバー本体制御、およびマスク済みリアルタイムログを提供する |
| 表示条件 | `SCR-008-C01` ヘッダー状態ピルまたは `SCR-008-C03` 制御ボタン押下時 |

### 3.12.1 画面の見た目

#### 3.12.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `66%` [`1267px`]） |
| 余白 | ドロワー内周余白 `32px`、ヘッダー高さ `56px`、プリフライトカード3列間隔 `14px`、折りたたみログ最大高さ `220px` |
| 配色・フォント | Liquid Glassドロワー仕様: `rgba(255,255,255,0.84)`、開始CTA `#0f172a`、安全終了 `#fef3c7`、強制終了 `#fee2e2`、ログパネル `rgba(15,23,42,0.90)` |

#### 3.12.1.2 ワイヤーフレーム

![SCR-012 ワイヤーフレーム](./assets/wireframes/scr-012.svg)

### 3.12.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-012-C01` | ドロワー操作ヘッダー | ヘッダー | タイトル、実稼働状態バッジ、PIDバッジ、`✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F02]] | ドロワー最上部（高さ `56px`） |
| `SCR-012-C02` | プリフライト安心診断群 | カードグリッド | 実行環境モード、事前アカウント検証ゲート、CLI検出状態、Docker DoDブリッジ、APIトークン、安全上限 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F08]] | 第1セクション |
| `SCR-012-C03` | 起動設定サマリー・実行時フラグ | サマリー＋フォーム | 正本設定読取専用サマリー、「運用設定を開く（SCR-011）」ボタン（`#btn-open-settings-from-daemon`）、シミュレーション試験モードおよびGitHub監視フラグ | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] | 第2セクション |
| `SCR-012-C04` | 制御アクション帯 | ボタン群 | 「24H365D デーモンを開始」「安全に終了」「強制終了を実行」 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F01]] | 第3セクション |
| `SCR-012-C05` | バックグラウンド継続案内 | 情報バナー | ウィンドウ閉鎖後もバックグラウンド稼働継続する旨の案内 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F04]] | 第4セクション |
| `SCR-012-C06` | 折りたたみログパネル | ログ枠 | マスク済み最新デーモンログ（最大200行）、「ログ更新」ボタン、「生データ検証を開く」ボタン（`#btn-open-raw-from-daemon`） | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F09]] | ドロワー下部 |
| `SCR-012-C07` | 監視GUIサーバー本体制御パネル | 制御セクション | PID・コード世代署名・実行モード表示、確認チェックボックス2種、「GUIサーバーを再起動」「GUIサーバーを終了」ボタン | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] | 第5セクション |

### 3.12.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 停止中 (`STOPPED`) | `state === 'STOPPED'` | 開始ボタンを有効、安全終了ボタンを無効化 |
| 稼働中 (`RUNNING`) | `state === 'RUNNING'` | PID・起動時刻を表示し、開始ボタンを無効、安全終了ボタンを有効化 |
| 停止処理中 (`STOPPING`) | `state === 'STOPPING'` | 15秒超過時のみ確認チェック付き強制終了ボタンを有効化 |
| CLI未検出 | `preflight.cli_available === false` | CLI未検出理由とシミュレーション試験モード切替を強調表示 |

### 3.12.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_008 --> SCR_012 : TRN-012 状態ピル押下
    SCR_008 --> SCR_012 : TRN-015 デーモン管理押下
    SCR_012 --> SCR_008 : TRN-036 閉じる押下
    SCR_012 --> SCR_008 : TRN-037 Esc押下
    SCR_012 --> SCR_008 : TRN-038 背面クリック
    SCR_012 --> SCR_011 : TRN-039 運用設定開く
    SCR_012 --> SCR_013 : TRN-040 生データ検証開く
    SCR_012 --> SCR_012 : TRN-041 デーモン制御再描画
    SCR_012 --> SCR_012 : TRN-042 GUI本体制御再描画
```

## 3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー

| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-016` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | GUI表示が実体と一致しているかを、生データ（コマンド台帳・コンソール生出力・Docker諸条件・生成AI/Git履歴/API時刻・ホストPC負荷）と7軸クロスチェックから検証する |
| 表示条件 | `SCR-008-C01` ヘッダーボタン、`SCR-010-C09` ボタン、または `SCR-012-C06` ボタン押下時 |

### 3.13.1 画面の見た目

#### 3.13.1.1 寸法と余白

| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（既定幅 `88%`、全幅 `100%` 切替可） |
| 余白 | ドロワー内周余白 `28px`、ヘッダー高さ `56px`、7軸クロスチェックグリッド間隔 `10px`、等幅ターミナル最大高さ `440px` |
| 配色・フォント | Liquid Glassドロワー仕様: `rgba(255,255,255,0.88)`、ダークターミナル `rgba(15,23,42,0.94)`、判定バッジ（`MATCH` 緑・`WARN` 黄・`MISMATCH` 赤・`UNAVAILABLE` 灰） |

#### 3.13.1.2 ワイヤーフレーム

![SCR-013 ワイヤーフレーム](./assets/wireframes/scr-013.svg)

### 3.13.2 画面部品

| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-013-C01` | ドロワーヘッダー・制御帯 | ヘッダー | タイトル、スコープピル、最終収集時刻、自動更新セレクト、手動更新、JSON保存、生ログ初期化ボタン＋インライン確認バー、全幅切替、`✕ 閉じる Esc` | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] | ドロワー最上部（高さ `56px`） |
| `SCR-013-C02` | 7軸真実性クロスチェック表 | カードグリッド | `CHK-01`〜`CHK-07` の一致/乖離判定カード群 | [[06_data_structure_specification#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] | 第1セクション |
| `SCR-013-C03` | タブ・検索制御帯 | タブバー | 5領域タブ切替ボタンと即時キーワードフィルタ入力欄 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] | 第2セクション |
| `SCR-013-C04` | 実実行コマンド台帳パネル | テーブル・展開枠 | 時刻・カテゴリ・状態・PID・`rc`・所要ms・マスク済みコマンド列と生 `stdout`/`stderr` | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] | コマンドタブ内 |
| `SCR-013-C05` | コンソール生出力ターミナル | ログターミナル | チャネル絞込、Tail Followチェックボックス、コピーボタン、ダーク等幅ログビュー | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] | コンソールタブ内 |
| `SCR-013-C06` | Docker・生成AI・Git・APIインスペクタ | インスペクタ | Docker諸条件、生成AI 3点照合、直近 `git log`、GitHub API時刻 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F06]] | Dockerタブ / AIタブ内 |
| `SCR-013-C07` | ホストPC生データインスペクタ | インスペクタ | `execution_scope` 案内バナー、CPU/メモリ、プロセス、ネットワーク接続一覧 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F08]] | ホストPCタブ内 |

### 3.13.3 表示状態

| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 全軸一致 (`MATCH`) | `CHK-01`〜`CHK-07` に `MISMATCH`/`WARN` がない | クロスチェックカードが緑基調で表示される |
| 乖離・警戒検知 (`MISMATCH` / `WARN`) | いずれかの軸が `MISMATCH` または `WARN` | 該当カードを赤または黄枠で強調表示する |
| コンテナ隔離スコープ (`docker-container`) | `execution_scope === 'docker-container'` | ホストPCタブに `-Mode host` 起動案内バナーを表示する |

### 3.13.4 画面遷移図

```mermaid
stateDiagram-v2
    SCR_008 --> SCR_013 : TRN-013 生データ検証押下
    SCR_010 --> SCR_013 : TRN-028 裏取り検証押下
    SCR_012 --> SCR_013 : TRN-040 生データ検証開く
    SCR_013 --> SCR_008 : TRN-043 閉じる押下
    SCR_013 --> SCR_008 : TRN-044 Esc押下
    SCR_013 --> SCR_008 : TRN-045 背面クリック
    SCR_013 --> SCR_013 : TRN-046 タブ検索再描画
    SCR_013 --> SCR_013 : TRN-047 自動更新周期到達
```
