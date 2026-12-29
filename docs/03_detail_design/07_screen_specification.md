---
id: DOC-DD-007
title: 画面仕様書
doc_type: detail_design
version: 1.15.0
status: Approved
date: 2026-12-28
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - detail-design
  - screen-specification
  - layout
---

# 1 本書の位置づけ

## 1.1 目的
「marp-slide-mcp」が提供する各スライド画面の見た目（レイアウト、寸法、部品配置、表示状態）、および24H365D自律開発運用監視GUI画面群（`SCR-008`〜`SCR-011`）の見た目と画面間の遷移関係を定める。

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
| 1.12.0 | 2026-12-19 | PBI-064 | `SCR-008`「完了・PR」列最上部へ専用「ローカル承認待ちスタック」階層グループ（`SCR-008-C08`）を追加し、`SCR-009` へ「下から順マージキュー（4タブ: Diff / Stage B 4区分 / HUMAN-CHECK / 完了コメントプレビュー）＆最下層限定Squash反映・確認ダイアログ・順序ロック・Drop/Restack操作」（`SCR-009-C07`）を追加（Approved） |
| 1.13.0 | 2026-12-19 | PBI-066 | `SCR-012-C02`/`C03` へ `stage_agents` ハイブリッド適用状態（設定工程数・使用プロバイダ概要）のサマリー表示および実使用プロバイダ集合統合プリフライト結果表示を反映（Approved） |
| 1.14.0 | 2026-12-25 | PBI-081 | `SCR-010` へ孤立セッション一括クリーンアップ操作・スタールバッジ・進行中Issueロック一覧（`SCR-010-C07`）・Liquid Glass インライン確認ダイアログ（`SCR-010-C08`）を追加し、`SCR-008-C04`/`C06` へスタール注意表示を追加（Approved） |
| 1.15.0 | 2026-12-28 | PBI-083 | `SCR-013-C01` へ「生ログ初期化」ボタンおよびインライン確認バー（`window.confirm` 不使用・対象選択 `all`/`commands`/`console`）を追加（Approved） |

# 2 画面遷移

## 2.1 画面遷移図
```mermaid
stateDiagram-v2
    [*] --> SCR_001_表紙
    SCR_001_表紙 --> SCR_003_目次 : ページ送り
    SCR_003_目次 --> SCR_002_通常 : 目次リンククリックまたはページ送り
    SCR_002_通常 --> SCR_004_2段組 : ページ送り
    SCR_004_2段組 --> SCR_005_画像並列 : ページ送り
    SCR_005_画像並列 --> SCR_006_会話 : ページ送り
    SCR_006_会話 --> SCR_007_ワイド : ページ送り
    SCR_007_ワイド --> [*] : デッキ終了

    state "24H365D運用監視GUI (計器盤カンバンとドロワー)" as OPS_GUI {
        [*] --> SCR_008_計器盤カンバン
        SCR_008_計器盤カンバン --> SCR_009_日報週報返答ドロワー : 要対応・日報計器「確認して返答」押下
        SCR_009_日報週報返答ドロワー --> SCR_008_計器盤カンバン : 保存反映または閉じる・Esc
        SCR_008_計器盤カンバン --> SCR_010_環境脱獄監視ドロワー : 実行環境・隔離計器またはカンバン環境ラベル押下
        SCR_010_環境脱獄監視ドロワー --> SCR_008_計器盤カンバン : 閉じる・Esc
        SCR_010_環境脱獄監視ドロワー --> SCR_010_環境脱獄監視ドロワー : 手動隔離・再審査実行後の即時更新
        SCR_008_計器盤カンバン --> SCR_011_運用設定ドロワー : ミニマルヘッダー右端設定ギア押下
        SCR_011_運用設定ドロワー --> SCR_008_計器盤カンバン : 保存反映または閉じる・Esc
        SCR_008_計器盤カンバン --> SCR_012_デーモン制御ドロワー : ヘッダー状態ピルまたは稼働パイプライン制御ボタン押下
        SCR_012_デーモン制御ドロワー --> SCR_008_計器盤カンバン : 閉じる・Esc
        SCR_012_デーモン制御ドロワー --> SCR_012_デーモン制御ドロワー : デーモン開始・安全終了・強制終了後の即時状態更新
        SCR_008_計器盤カンバン --> SCR_013_生データ検証ドロワー : ヘッダー生データ検証ボタン押下
        SCR_013_生データ検証ドロワー --> SCR_008_計器盤カンバン : 閉じる・Esc
        SCR_013_生データ検証ドロワー --> SCR_013_生データ検証ドロワー : タブ切替・手動更新・自動更新
    }
```

## 2.2 画面遷移定義
| 遷移ID | 遷移元 | 遷移先 | 契機 | 条件 | 上位ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TRN-001` | `SCR-001` | `SCR-003` | ページ送り操作 | 目次スライドが存在する場合 | `FNC-004` |
| `TRN-002` | `SCR-001` | `SCR-002` | ページ送り操作 | 目次スライドが存在しない場合 | `FNC-001` |
| `TRN-003` | `SCR-003` | `SCR-002` | 目次リンク選択 | 該当ページが存在する場合 | `FNC-004` |
| `TRN-004` | `SCR-002` | `SCR-002` | ページ送り操作 | 次ページが存在する場合 | `FNC-001` |
| `TRN-005` | `SCR-008` | `SCR-009` | 要対応・日報計器カード（`SCR-008-C02`）の「確認して返答」または完了・PR列のローカルスタックカード（`SCR-008-C08`）押下 | GUIサーバー稼働時（スタックカード押下時は該当層を自動選択しキュータブを表示） | `FNC-014` |
| `TRN-006` | `SCR-009` | `SCR-008` | 返答保存・即時同期完了、閉じるボタン押下、または `Esc` キー押下 | ドロワー表示中 | `FNC-014` |
| `TRN-007` | `SCR-008` | `SCR-010` | 実行環境・隔離計器カード（`SCR-008-C04`）またはカンバンカード上の環境ラベル押下 | GUIサーバー稼働時 | `FNC-014` |
| `TRN-008` | `SCR-010` | `SCR-008` | 閉じるボタン押下または `Esc` キー押下 | ドロワー表示中 | `FNC-014` |
| `TRN-009` | `SCR-010` | `SCR-010` | ドロワー内での手動隔離または再審査実行後の画面即時更新 | 対象ワーカーが存在する場合 | `FNC-014` |
| `TRN-010` | `SCR-008` | `SCR-011` | ミニマルヘッダー帯（`SCR-008-C01`）右端の「設定」ギアアイコン押下 | GUIサーバー稼働時 | `FNC-014` |
| `TRN-011` | `SCR-011` | `SCR-008` | 設定保存・反映成功、閉じるボタン押下、または `Esc` キー押下 | ドロワー表示中 | `FNC-014` |
| `TRN-012` | `SCR-008` | `SCR-008` | SSEリアルタイムイベント受信による信号ランプ・進捗バー・経過時間の自動更新 | SSE接続確立中 | `FNC-014` |
| `TRN-013` | `SCR-008` | `SCR-012` | ヘッダーデーモン状態ピルまたは稼働パイプライン計器（`SCR-008-C03`）の制御ボタン押下 | GUIサーバー稼働時 | `FNC-015` |
| `TRN-014` | `SCR-012` | `SCR-008` | 閉じるボタン押下または `Esc` キー押下 | ドロワー表示中 | `FNC-015` |
| `TRN-015` | `SCR-012` | `SCR-012` | デーモン開始・安全終了・強制終了、GUIサーバー本体停止・再起動、またはログ手動更新後の状態再描画 | ドロワー表示中 | `FNC-015` |
| `TRN-016` | `SCR-008` | `SCR-013` | ヘッダー帯の「生データ検証」ボタン、または `SCR-010`/`SCR-012` の生データ検証導線押下 | GUIサーバー稼働時 | `FNC-016` |
| `TRN-017` | `SCR-013` | `SCR-008` | 閉じるボタン押下または `Esc` キー押下（自動更新タイマーを停止） | ドロワー表示中 | `FNC-016` |
| `TRN-018` | `SCR-013` | `SCR-013` | 5領域タブ切替、手動更新、または自動更新周期到達による再描画 | ドロワー表示中 | `FNC-016` |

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

#### 3.1.1.2 配置図
```mermaid
flowchart TB
    subgraph S1 ["SCR-001 表紙スライド全体"]
        C1["SCR-001-C01 バナー画像"]
        C2["SCR-001-C02 メインタイトル"]
        C3["SCR-001-C03 サブタイトル"]
        C4["SCR-001-C04 書誌メタ情報帯 (図書番号・所属・作成日)"]
        C5["SCR-001-C05 フッター帯 (下部40px)"]
    end
```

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

#### 3.2.1.2 配置図
```mermaid
flowchart TB
    subgraph S2 ["SCR-002 通常スライド全体"]
        C1["SCR-002-C01 スライドタイトル (y=20px)"]
        C2["SCR-002-C02 主張帯 (y=65px〜125px)"]
        C3["SCR-002-C03 図表タイトル (y=140px)"]
        C4["SCR-002-C04 本文・コンテンツ領域 (y=200px〜620px)"]
        C5["SCR-002-C05 出典・脚注 (y=635px)"]
        C6["SCR-002-C06 フッター帯・ページ番号 (y=680px〜720px)"]
    end
```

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

#### 3.3.1.2 配置図
```mermaid
flowchart TB
    subgraph S3 ["SCR-003 目次スライド全体"]
        C1["SCR-003-C01 目次タイトル (y=20px)"]
        C2["SCR-003-C02 目次リスト項目群 (ドットリーダー線 + ページ番号)"]
    end
```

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
| カラム幅 | 各列 48% 幅、カラム間ギャップ 4% |
| 配色・フォント | 通常スライドと同一 |

#### 3.4.1.2 配置図
```mermaid
flowchart TB
    subgraph S4 ["SCR-004 2段組スライド全体"]
        C1["SCR-004-C01 左カラム"]
        C2["SCR-004-C02 右カラム"]
    end
```

### 3.4.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-004-C01` | 左カラム | コンテンツ | 左側の対比内容 | [[06_data_structure_specification#2.4 DAT-TYP-004 TwoColumns|DAT-TYP-004-F01]] | 左列（幅48%） |
| `SCR-004-C02` | 右カラム | コンテンツ | 右側の対比内容 | [[06_data_structure_specification#2.4 DAT-TYP-004 TwoColumns|DAT-TYP-004-F02]] | 右列（幅48%） |

### 3.4.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 標準 | 通常の2段組 | 左右均等分割 |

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
| グリッド配置 | 2枚時は各48%、3枚時は各31%、4枚時は各23% |
| 配色・フォント | 画像枠シャドウ、直下太字キャプション（14pt） |

#### 3.5.1.2 配置図
```mermaid
flowchart TB
    subgraph S5 ["SCR-005 画像並列スライド全体"]
        C1["SCR-005-C01 画像グリッド領域"]
    end
```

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
| 吹き出し余白 | パディング 12px、角丸 8px |
| 配色・フォント | 吹き出し背景（`color-mix` による薄いプライマリ色） |

#### 3.6.1.2 配置図
```mermaid
flowchart TB
    subgraph S6 ["SCR-006 会話形式スライド全体"]
        C1["SCR-006-C01 発言者アイコン"]
        C2["SCR-006-C02 吹き出し発言内容"]
    end
```

### 3.6.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-006-C01` | アイコン・発言者 | 画像・テキスト | 発言者の識別表示 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | 左側配置（幅60px） |
| `SCR-006-C02` | 吹き出し | 矩形・テキスト | 発言テキスト | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | アイコン右側吹き出し |

### 3.6.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 標準 | 箇条書き構文 | 交互または順次タイムライン表示 |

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

#### 3.7.1.2 配置図
```mermaid
flowchart TB
    subgraph S7 ["SCR-007 ワイドコンテンツスライド全体"]
        C1["SCR-007-C01 スライドタイトル (y=20px)"]
        C2["SCR-007-C02 広域コンテンツ領域 (y=80px〜650px)"]
    end
```

### 3.7.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-007-C01` | スライドタイトル | テキスト | 主題 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F01]] | 左上固定 |
| `SCR-007-C02` | 広域コンテンツ | コンテンツ | 表やMermaid図 | [[06_data_structure_specification#2.3 DAT-TYP-003 NormalSlide|DAT-TYP-003-F04]] | 画面全域（高さ570px） |

### 3.7.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 標準 | `wide-content` 指定 | 主張帯を非表示とし本文領域を上部へ拡大 |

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
| 配色・フォント | Liquid Glass仕様: 背面パール・オーロラ拡散グラデーション（`#dbeafe`・`#ede9fe`・`#cffafe`・`#f8fafc`）、半透明ガラス面（カード `rgba(255,255,255,0.72)`、計器・列 `rgba(255,255,255,0.34〜0.60)`、`backdrop-filter: blur(24px) saturate(180%)`、上辺反射光 `inset 0 1px 0 rgba(255,255,255,0.88)`、角丸 `16px`/`20px`）、主インク `#0f172a`、補助 `#64748b`、信号LED（正常 `#10b981`・進行 `#3b82f6`・要対応 `#f59e0b`・脱獄検知 `#ef4444`）。フォント: `'IBM Plex Sans JP', 'Zen Kaku Gothic New', sans-serif`（SIL OFL 1.1）および計器数値・タイマー `'IBM Plex Mono', monospace` (`tabular-nums`, SIL OFL 1.1) |

#### 3.8.1.2 配置図
```mermaid
flowchart TB
    subgraph S8 ["SCR-008 フルHD常時監視コックピット (計器盤カンバン 1920x1080)"]
        HDR8["SCR-008-C01 ミニマルヘッダー帯 (56px: リポジトリ切替・稼働ランプ・JST時刻・設定ギアの4要素のみ)"]
        G_ACT["SCR-008-C02 要対応・日報計器カード (主役: 信号ランプ・要対応件数・1クリック確認ボタン)"]
        G_PIP["SCR-008-C03 稼働パイプライン計器カード (並行数・進捗バー・残存Issue/PR数)"]
        G_SBX["SCR-008-C04 実行環境・隔離計器カード (安全ランプ・Local/Docker/Cloud件数・詳細起動)"]
        KAN8["SCR-008-C05 4列ミニマル計器盤カンバン (待機 / 設計・審査 / 実装・検証 / 完了・PR)"]
        STK8["SCR-008-C08 完了・PR列上部 ローカル承認待ちスタック階層グループ (Layer 1->2->3)"]
        CRD8["SCR-008-C06 ミニマルIssueカード (最大3行: 状態ドット+番号+経過時間 / タイトル / 進捗バー+モデル・ロール・環境)"]
        SSE8["SCR-008-C07 SSE自動同期制御 (信号ランプ・進捗バー・経過時間の自動更新)"]
    end
```

### 3.8.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-008-C01` | ミニマルヘッダー帯 | ヘッダー帯 | ブランド名、リポジトリ切替プルダウン、実デーモン連動制御ピル（`● デーモン稼働中` / `○ デーモン停止中`）、JST時刻、設定ギア | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F01]] | 画面最上部全幅（高さ `56px`） |
| `SCR-008-C02` | 要対応・日報計器カード | 計器カード | メンテナー対応要否の主役ゲージ（信号ドット、未対応件数、1行要約、「確認して返答 →」ボタン） | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F08]] | 上段計器ストリップ左（3列均等） |
| `SCR-008-C03` | 稼働パイプライン計器カード | 計器カード | 稼働ワーカー数/並行上限、細進捗バー、残存Issue数、Open PR数、および1クリック「デーモン開始・終了」起動ボタン | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F03]] | 上段計器ストリップ中央（3列均等） |
| `SCR-008-C04` | 実行環境・隔離計器カード | 計器カード | 隔離安全ランプ（`● すべて安全` または `● 脱獄検知`）、`Local` / `Docker` / `Cloud` 稼働件数、およびスタール/孤立ロック件数（1件以上時のみ注意表示） | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F08]] | 上段計器ストリップ右（3列均等） |
| `SCR-008-C05` | 4列ミニマルカンバン | カンバンボード | `待機`・`設計・審査`・`実装・検証`・`完了・PR` の4列と各列件数バッジ | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F05]] | 下段メイン領域（4列均等・横スクロールなし） |
| `SCR-008-C06` | ミニマルIssueカード | カード | 1行目:状態ドット+Issue番号+リポジトリ名+経過時間 / 2行目:タイトル / 3行目:進捗バー+モデル（`default` 以外の思考レベル併用表示）・ロール・環境・スタールマイクロバッジ（`is_stale` 時）（最大3行） | [[06_data_structure_specification#2.13 DAT-TYP-013 IssuePipelineCard|DAT-TYP-013]] | 各カンバン列内縦並び（角丸 `12px`, 余白 `16px`） |
| `SCR-008-C07` | SSE自動同期制御 | 状態インジケータ | 信号ランプ・進捗バー・経過時間のバックグラウンド自動同期制御 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F07]] | 非表示コントローラ（ヘッダーランプ連動） |
| `SCR-008-C08` | ローカル承認待ちスタック階層グループ | スタック階層カード群 | `Layer 1`→`Layer 2`→`Layer 3` の積上順、依存チェーン（`main ← #xx`）、4値状態バッジ、変更規模、クリック時の `SCR-009` 該当層遷移 | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F10]] | `完了・PR` 列（`#lane-cards-done_pr`）最上部 |

### 3.8.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 静穏稼働 (`ALL_CLEAR`) | 要確認レポート0件かつ境界異常0件 | 全計器が白基調＋緑ドット（`● すべて安全` / `要対応 0 件`）で静穏表示 |
| 要判断 (`ACTION_REQUIRED`) | `pending_reports_inbox` に未返答・要判断が1件以上 | `SCR-008-C02` にアンバードット（`#f59e0b`）と「確認して返答 →」CTAを強調表示 |
| 脱獄検知 (`ESCAPE_ALERT`) | `sandbox_summary` の異常件数が1件以上 | `SCR-008-C04` のランプが赤色（`#ef4444` `● 脱獄検知`）へ即時変化しクリックで `SCR-010` を開く |

## 3.9 SCR-009 日報・週報閲覧および即時返答ドロワー
| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 計器盤カンバンの文脈を保ったまま、必要時のみ1クリックで開くスライドオーバードロワー上で日報（`07:30` / `11:50` / `18:00 JST`）および週報（毎週水曜 `16:00 JST`）の閲覧とコメント・指示タグ返答および `daemon_state.json` 即時同期を行う |
| 表示条件 | `SCR-008-C02` 要対応・日報計器カードの「確認して返答」押下時 |

### 3.9.1 画面の見た目

#### 3.9.1.1 寸法と余白
| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `70%` [`1344px`]、左 `30%` は半透明暗転背景 `rgba(15,23,42,0.35)` で `SCR-008` を表示） |
| 余白 | ドロワー内周余白 `32px`、ヘッダー高さ `56px`、左Markdown本文ペイン `56%`、右返答コンソールペイン `44%`、ペイン間余白 `24px` |
| 配色・フォント | Liquid Glassドロワー仕様: 半透明すりガラス面 `rgba(255,255,255,0.80)`（`backdrop-filter: blur(32px) saturate(190%)`、上・左縁スペキュラ境界 `1px solid rgba(255,255,255,0.90)`、左角丸 `24px`）、保存CTA `#0f172a`、本文 `'IBM Plex Sans JP', 'Zen Kaku Gothic New', sans-serif`、同期プレビュー `'IBM Plex Mono', monospace` |

#### 3.9.1.2 配置図
```mermaid
flowchart LR
    subgraph S9 ["SCR-009 日報・週報閲覧および即時返答ドロワー (右70%幅)"]
        BGD9["左30%: 背景SCR-008暗転オーバーレイ (Esc / クリックで復帰)"]
        HDR9["SCR-009-C01 ドロワーヘッダー (対象レポート切替・閉じるEscボタン)"]
        MD9["SCR-009-C02 レポートMarkdown本文ビューア (左56%: サマリー・判断依頼・審査記録)"]
        CHIP9["SCR-009-C03 ワンクリック指示プリセット ([APPROVE]/[REJECT]/[PRIORITY])"]
        FORM9["SCR-009-C04 自由記述コメント・指示タグ入力フォーム & 保存CTAボタン"]
        PREV9["SCR-009-C05 daemon_state.json 同期プレビュー & SCR-009-C06 反映状態バッジ"]
        QUE9["SCR-009-C07 下から順マージキュー (層一覧 / 4タブ: Diff・Stage B・HC・完了コメントプレビュー / 最下層公開・ロック・Drop・Restack)"]
    end
```

### 3.9.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-009-C01` | ドロワーヘッダー・切替器 | ヘッダー | 選択中レポートID、種別切替プルダウン（他の日報・週報へ移動）、`✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F01]] | ドロワー最上部（高さ `56px`） |
| `SCR-009-C02` | Markdown本文ビューア | 本文表示枠 | エグゼクティブサマリー、要確認事項カード（AI推奨案含む）、マルチエージェント審査サマリー | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F08]] | ドロワー左列（幅 `56%`） |
| `SCR-009-C03` | ワンクリック指示プリセット | チップ群 | `[APPROVE: ...]`・`[REJECT: ...]`・`[PRIORITY: #xx]` をコメント欄へワンクリック挿入 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F09]] | ドロワー右列上部 |
| `SCR-009-C04` | コメント・返答フォーム | フォーム | 自由記述・指示タグ入力欄と「保存してデーモンへ反映」ボタン | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F09]] | ドロワー右列中央 |
| `SCR-009-C05` | 状態JSON同期プレビュー | コード表示枠 | 送信内容が反映される `approved_ids`・`rejected_ids`・`priority_order` のリアルタイムプレビュー | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F06]] | ドロワー右列下部 |
| `SCR-009-C06` | 返答ステータスバッジ | バッジ | 当該レポートの「判断待ち」「返答済み」「確認済み」状態表示 | [[06_data_structure_specification#2.14 DAT-TYP-014 ReportSummaryAndReply|DAT-TYP-014-F07]] | ヘッダー内 |
| `SCR-009-C07` | 下から順マージキューパネル | タブ切替＋承認・公開コンソール | 「レポート本文・返答」との切替タブ、`Layer 1`〜一覧、選択層の4タブ（ローカルDiff / Stage B 4区分 / `HUMAN-CHECK` 確認・解消 / 完了コメントプレビュー）、最下層（`publishable === true`）のみ有効な確認ダイアログ付きSquash公開ボタン（`Layer 2` 以降は「Layer 1 反映待ち（ロック中）」）、差し戻し/破棄ボタン（任意削除チェック付き）、および手動Restackボタン | [[06_data_structure_specification#2.26 DAT-TYP-026 LocalStackDiffResponse|DAT-TYP-026]] | ドロワー上部切替タブおよびマージキュー領域 |

### 3.9.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 要判断レポート表示時 | `escalation_count` が1件以上 | 「判断待ち」アンバーピルを表示し、判断依頼カードをアンバー細枠で表示 |
| 返答保存・同期完了 | `POST /api/v1/reports/{id}/reply` 成功時 | `SCR-009-C06` が緑ドット「返答済み」へ変わり、背景 `SCR-008-C02` の要対応件数も即時減算 |
| 自由記述のみ送信 | 入力テキストに `[APPROVE]`・`[REJECT]`・`[PRIORITY]` を含まない | Markdownコメント欄へ追記保存し、`approved_ids` 配列は変更せず `返答済み` へ遷移 |

## 3.10 SCR-010 実行環境・隔離および脱獄監視詳細ドロワー
| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 普段はトップ画面の信号ランプのみに集約されている全ワーカーの実行環境（`local` / `local-vm` / `cloud`）、4層境界検査結果、手動隔離・再審査操作、および折りたたみ可能なマスク済み監査証跡ログを詳細表示する |
| 表示条件 | `SCR-008-C04` 実行環境・隔離計器カードまたはカンバンカード上の環境ラベルクリック時 |

### 3.10.1 画面の見た目

#### 3.10.1.1 寸法と余白
| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `72%` [`1382px`]、左 `28%` は暗転背景 `SCR-008`） |
| 余白 | ドロワー内周余白 `32px`、3区分カード横3列（間隔 `16px`）、ワーカー行高さ `48px`、折りたたみ監査ログ領域最大高さ `220px` |
| 配色・フォント | Liquid Glassドロワー仕様: 半透明すりガラス面 `rgba(255,255,255,0.80)`（`backdrop-filter: blur(32px) saturate(190%)`、左角丸 `24px`）、脱獄バナー `rgba(254,226,226,0.72)`・`1px solid #fca5a5`・`#ef4444` LEDドット、監査ログパネル `rgba(15,23,42,0.88)`＋`'IBM Plex Mono', monospace`、本文 `'IBM Plex Sans JP', 'Zen Kaku Gothic New', sans-serif` |

#### 3.10.1.2 配置図
```mermaid
flowchart TB
    subgraph S10 ["SCR-010 実行環境・隔離および脱獄監視詳細ドロワー (右72%幅)"]
        HDR10["ドロワーヘッダー (閉じるEsc)"]
        ALT10["SCR-010-C01 ESCAPE_DETECTED インライン警告帯 (異常時のみ最上部表示)"]
        ENV10["SCR-010-C02 実行環境3区分サマリー (Local / Docker / Cloud)"]
        FLT10["SCR-010-C03 環境・健全性フィルタ"]
        TBL10["SCR-010-C04 ワーカー4層境界ステータスリスト (Worktree / Docker / コマンド / アカウント)"]
        ACT10["SCR-010-C05 手動隔離・再審査アクションボタン"]
        LOG10["SCR-010-C06 折りたたみ式マスク済みJST監査証跡ログ"]
    end
```

### 3.10.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-010-C01` | 脱獄警告帯 | インライン通知 | `ESCAPE_DETECTED` 発生時の検知理由・`ERR-ENV-005`・隔離状態に応じた見出し（「対象ワーカーを停止・隔離しました」または「自動隔離OFF：手動隔離または設定確認が必要です」） | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F08]] | ドロワー最上部 |
| `SCR-010-C02` | 環境3区分サマリー | カード3枚 | `local`・`local-vm`・`cloud` 別の稼働数、隔離数、ポリシー準拠状態 | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F05]] | 警告帯直下横3列 |
| `SCR-010-C03` | 環境・健全性フィルタ | フィルタバー | `すべて`・`正常`・`注意`・`隔離済み` 切替および「孤立セッションを一括クリーンアップ」ボタン（既定回収件数バッジ付き） | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F01]] | リスト上部 |
| `SCR-010-C04` | 4層境界ステータスリスト | テーブル | セッションID、リポジトリ・Issue、環境区分、マスク相対パス、4層信号ドット、スタールバッジ（「スタール（プロセス不在）」/「隔離残骸（プロセス不在）」） | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F09]] | 中央領域（行高 `48px`） |
| `SCR-010-C05` | 隔離・解除操作アクション | ボタン | 「手動隔離」「再審査・解除」および対象Issue「ロック解除」ボタン（生存PID残存時は無効化） | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F06]] | 警告帯・リスト操作列 |
| `SCR-010-C06` | 折りたたみ監査ログ | ログパネル | 普段は折りたたまれ必要時のみ展開できるJST監査証跡ログ | [[06_data_structure_specification#2.15 DAT-TYP-015 EnvironmentSandboxStatus|DAT-TYP-015-F10]] | ドロワー下部 |
| `SCR-010-C07` | 進行中Issueロック一覧 | テーブル | `in_progress_locks[]` の各Issue状態（「稼働中」/「スタール（プロセス不在）」/「セッション不在」/「隔離残骸（プロセス不在）」）、生存/死亡PID件数、および「ロック解除」ボタン | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] | セッション表直下 |
| `SCR-010-C08` | インライン確認ダイアログ | 確認パネル | `window.confirm` 不使用のLiquid Glass確認UI（対象件数・Issue番号・`include_quarantined` チェックボックス・キャンセル／確認して実行） | [[06_data_structure_specification#2.28 DAT-TYP-028 InProgressLockEntry|DAT-TYP-028]] | フィルタバー直下（操作時のみ展開） |

### 3.10.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 全セッション正常 | `ESCAPE_DETECTED` 件数が0件 | `SCR-010-C01` を非表示（または緑ドット正常1行表示）とし監査ログを初期折りたたみ状態にする |
| 脱獄・境界逸脱検知 | `health_status === 'ESCAPE_DETECTED'` が1件以上 | `SCR-010-C01` を赤細枠インライン通知として表示（`quarantined === true` 存在時は「対象ワーカーを停止・隔離しました」、全員 `quarantined === false` 時は「自動隔離OFF：手動隔離または設定確認が必要です」）し、監査ログを自動展開する |

## 3.11 SCR-011 マルチリポジトリ・並行度・運用設定ドロワー
| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-014` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | ヘッダーのギアアイコンから1クリックで開き、複数リポジトリ監視対象（`repositories[]`）、リポジトリ別最大同時並行Issue数（`max_concurrent_issues`）、CLIプロバイダ、事前アカウント検証状態、定時レポートスケジュール、およびGUIセキュリティ設定を管理する |
| 表示条件 | `SCR-008-C01` ミニマルヘッダー帯右端の「設定」ギアアイコン押下時 |

### 3.11.1 画面の見た目

#### 3.11.1.1 寸法と余白
| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `66%` [`1267px`]、左 `34%` は暗転背景 `SCR-008`） |
| 余白 | ドロワー内周余白 `32px`、設定グループ間区切り線 `1px solid #e2e8f0`、固定フッター高さ `64px` |
| 配色・フォント | Liquid Glassドロワー仕様: 半透明すりガラス面 `rgba(255,255,255,0.80)`（`backdrop-filter: blur(32px) saturate(190%)`、左角丸 `24px`）、保存CTA `#0f172a`、アカウント検証済ピル（緑LEDドット＋半透明ガラス背景）、本文 `'IBM Plex Sans JP', 'Zen Kaku Gothic New', sans-serif`、アドレス・時刻 `'IBM Plex Mono', monospace` |

#### 3.11.1.2 配置図
```mermaid
flowchart TB
    subgraph S11 ["SCR-011 マルチリポジトリ・並行度・運用設定ドロワー (右66%幅)"]
        HDR11["SCR-011-C01 ドロワーヘッダー (運用設定・閉じるEsc)"]
        REP11["SCR-011-C02 監視リポジトリと並行上限設定リスト (repositories[])"]
        SCH11["SCR-011-C03 定時レポートスケジュール設定セクション"]
        SEC11["SCR-011-C04 ローカルサーバー・セキュリティ統制セクション"]
        FTR11["SCR-011-C05 スティッキーフッター (キャンセル / 保存して反映)"]
    end
```

### 3.11.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-011-C01` | ドロワー操作ヘッダー | ヘッダー | タイトル「運用設定」と `✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] | ドロワー最上部 |
| `SCR-011-C02` | 監視リポジトリ設定群 | カードリスト＋統制バー | `daemon.branch_strategy` 選択（`local_stacked` [既定・各リポジトリ1固定] / `current_branch` [各1〜10可]）、`poll_interval_seconds`（`5〜3600`）、全有効リポジトリ合算並行上限メータ（`N / 10`）、各リポジトリの `owner/repo`・有効トグル・`max_concurrent_issues` 数値指定（`local_stacked` 時は `1` 制約＋注記）、`agent_providers_catalog` 動的生成CLI/HTTPプロバイダ・連動モデル・連動思考レベル、9工程別 `stage_agents` 設定パネル（プロバイダ・モデル・思考レベル・`endpoint_url`・`context_window_tokens`・Docker隔離・エスカレーション先）、推奨ハイブリッドプリセット適用ボタン、環境ポリシー、アカウント検証ピル | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F06]] | 第1セクション |
| `SCR-011-C03` | レポートスケジュール群 | 情報ブロック | 日報3枠（`07:30`/`11:50`/`18:00`）・週報（水曜`16:00`）とテンプレート相対パス | [[05_file_format_specification#2.5 DAT-FIL-005 AutonomousConfigFile|DAT-FIL-005-F01]] | 第2セクション |
| `SCR-011-C04` | セキュリティ統制設定群 | フォームブロック | バインドアドレス（`127.0.0.1:8787`）、Origin検証トグル、`AUTONOMOUS_GUI_TOKEN` 状態、脱獄時自動隔離トグル | [[06_data_structure_specification#2.16 DAT-TYP-016 GuiServerConfig|DAT-TYP-016-F01]] | 第3セクション |
| `SCR-011-C05` | スティッキーフッター | 操作帯 | 最終同期時刻、キャンセルボタン、「保存して反映」主CTAボタン | [[06_data_structure_specification#2.12 DAT-TYP-012 MultiRepoDashboardOverview|DAT-TYP-012-F02]] | ドロワー最下部固定 |

### 3.11.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 単一リポジトリ既定構成 | `repositories[]` が `N-Y-Public/marp-slide-mcp` の1件かつ `branch_strategy = 'local_stacked'`（`max_concurrent_issues = 1`） | 既定行に「既定リポジトリ」ピルを表示し、並行数入力を `1` 制約・単一スタック制約メッセージを表示 |
| マルチリポジトリ・並行許容構成 | `repositories[]` が2件以上または `branch_strategy = 'current_branch'`（`max_concurrent_issues >= 2`） | 全有効リポジトリ行の並行上限合算値（`N / 10`）を表示し、稼働中保存時は `#cfg-save-feedback` へ次回サイクル／再起動後反映案内を表示 |

## 3.12 SCR-012 デーモン起動前プリフライト確認・制御・リアルタイムログドロワー
| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-015` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | 心理的ハードルを下げて安全に24H365Dデーモンを起動・終了できるよう、起動前のプリフライト安全確認（アカウント検証・CLI検出可否・実行モード・安全上限）、1クリック開始・安全終了、ウィンドウ閉鎖時のバックグラウンド継続説明、および折りたたみ式マスク済みリアルタイムログを提供する |
| 表示条件 | `SCR-008-C01` ヘッダー状態ピルまたは `SCR-008-C03` 稼働パイプライン計器の制御ボタン押下時 |

### 3.12.1 画面の見た目

#### 3.12.1.1 寸法と余白
| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（幅 `66%` [`1267px`]、左 `34%` は暗転背景 `SCR-008`） |
| 余白 | ドロワー内周余白 `32px`、ヘッダー高さ `56px`、プリフライトカード3列間隔 `14px`、折りたたみログ最大高さ `220px` |
| 配色・フォント | Liquid Glassドロワー仕様: 半透明すりガラス面 `rgba(255,255,255,0.84)`（`backdrop-filter: blur(32px) saturate(190%)`、左角丸 `24px`）、開始CTA `#0f172a`、安全終了ボタン `#fef3c7`/`#92400e`、強制終了ボタン `#fee2e2`/`#b91c1c`、ログパネル `rgba(15,23,42,0.90)`＋`'IBM Plex Mono', monospace`、本文 `'IBM Plex Sans JP', 'Zen Kaku Gothic New', sans-serif` |

#### 3.12.1.2 配置図
```mermaid
flowchart TB
    subgraph S12 ["SCR-012 デーモン起動前プリフライト確認・制御ドロワー (右66%幅)"]
        HDR12["SCR-012-C01 ドロワーヘッダー (実状態バッジ / 閉じるEsc)"]
        PRE12["SCR-012-C02 起動前プリフライト安心チェックカード (CLI検出・アカウント検証・安全上限)"]
        OPT12["SCR-012-C03 起動パラメータサマリー (正本読取専用表示 + SCR-011誘導 + 実行時フラグ)"]
        ACT12["SCR-012-C04 1クリック制御ボタン帯 (開始 / 安全終了 / タイムアウト時確認付き強制終了)"]
        INF12["SCR-012-C05 バックグラウンド継続稼働案内バナー"]
        SRV12["SCR-012-C07 監視GUIサーバー本体制御パネル (PID / コード世代 / 停止・再起動)"]
        LOG12["SCR-012-C06 折りたたみ式マスク済みリアルタイムデーモンログ (最大200行)"]
    end
```

### 3.12.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-012-C01` | ドロワー操作ヘッダー | ヘッダー | タイトル「24H365D デーモン起動・終了管理」、実稼働状態バッジ、`✕ 閉じる Esc` ボタン | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F02]] | ドロワー最上部（高さ `56px`） |
| `SCR-012-C02` | プリフライト安心診断群 | カードグリッド | 実行環境モード、事前アカウント検証ゲート状態、実使用プロバイダ集合（または既定プロバイダ）の統合CLI/HTTP検出状態・不足工程ガイド、Docker DoDブリッジ、安全上限表示 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F08]] | 第1セクション |
| `SCR-012-C03` | 起動設定サマリー・実行時フラグ | サマリー＋フォーム | 唯一の変更口設定ファイル（`scripts/autonomous_config.json`）から読込んだ正本設定サマリー（`stage_agents` 有効時は設定工程数と使用プロバイダ概要・未設定時は単一既定プロバイダ/モデル/思考レベル、ポーリング間隔、`branch_strategy`、並行数、`SCR-011` 設定画面を開く誘導ボタン）と、実行時フラグ（シミュレーション試験モード切替・GitHub監視有無）のみを配置し、重複設定入力欄は持たない | [[06_data_structure_specification#2.18 DAT-TYP-018 DaemonControlRequest|DAT-TYP-018]] | 第2セクション |
| `SCR-012-C04` | 制御アクション帯 | ボタン群 | 「24H365D デーモンを開始」「安全に終了（グレースフル停止）」「強制終了（15秒超過確認後）」 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F01]] | 第3セクション |
| `SCR-012-C05` | バックグラウンド継続案内 | 情報バナー | GUIウィンドウを閉じてもバックグラウンドデーモンが稼働継続し、アイコン再クリックで再接続できる旨の案内 | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F04]] | 第4セクション |
| `SCR-012-C07` | 監視GUIサーバー本体制御パネル | 制御セクション | GUIサーバーのPID・`code_signature`・`execution_mode` 表示、デーモン稼働中確認チェック、デーモン先行停止チェック、「GUIサーバーを再起動」「GUIサーバーを終了」ボタン | [[06_data_structure_specification#2.19 DAT-TYP-019 GuiServerHealthStatus|DAT-TYP-019]] | 第5セクション |
| `SCR-012-C06` | 折りたたみログパネル | ログ枠 | ホスト絶対パス・トークンをマスク済みの最新デーモンログ（最大200行）と更新ボタン | [[06_data_structure_specification#2.17 DAT-TYP-017 DaemonControlStatus|DAT-TYP-017-F09]] | ドロワー下部 |

### 3.12.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 停止中 (`STOPPED`) | `state === 'STOPPED'` | 開始ボタンを有効、安全終了ボタンを無効とし、プリフライト確認結果と安全上限を強調表示 |
| 稼働中 (`RUNNING`) | `state === 'RUNNING'` | PID・起動時刻・選択オプションを表示し、開始ボタンを無効、安全終了ボタンを有効化 |
| 停止処理中 (`STOPPING`) | `state === 'STOPPING'` | 進行中サイクル完了待機中を表示し、15秒超過時（`can_force_stop === true`）のみ確認チェック付き強制終了ボタンを有効化 |
| CLI未検出・Docker/Cloud環境 | `preflight.cli_available === false` | CLI未検出理由と導入案内を表示し、シミュレーション試験モードへのワンクリック切替を強調表示 |

## 3.13 SCR-013 生データリアルタイム監視・真実性検証ドロワー
| 項目 | 内容 |
| :--- | :--- |
| 上位ID | `FNC-016` |
| 状態 | Approved |
| 後継ID | なし |
| 目的 | `SCR-008` の簡潔さを損なわず、GUI表示が実体と一致しているかをメンテナーが生データ（コマンド台帳・PowerShell/コンソール出力・Docker諸条件・生成AI/Git履歴/GitHub API時刻・ホストPC負荷/プロセス/通信）および7軸クロスチェック・プローブ証跡から直接判断できるようにする |
| 表示条件 | `SCR-008-C01` ヘッダーの「生データ検証」ボタン、または `SCR-010`/`SCR-012` の生データ検証ボタン押下時 |

### 3.13.1 画面の見た目

#### 3.13.1.1 寸法と余白
| 項目 | 値 |
| :--- | :--- |
| 画面サイズ | フルHD `1920px × 1080px` 上の右スライドオーバードロワー（既定幅 `88%`、全幅 `100%` 切替可能） |
| 余白 | ドロワー内周余白 `28px`、ヘッダー高さ `56px`、7軸クロスチェックグリッド間隔 `10px`、等幅ターミナル最大高さ `440px` |
| 配色・フォント | Liquid Glassドロワー仕様: 半透明すりガラス面 `rgba(255,255,255,0.88)`（`backdrop-filter: blur(32px) saturate(190%)`）、ダークターミナル背景 `rgba(15,23,42,0.94)`＋`'IBM Plex Mono', monospace`、判定バッジ（`MATCH` 緑 `#10b981`・`WARN` 黄 `#f59e0b`・`MISMATCH` 赤 `#ef4444`・`UNAVAILABLE` 灰 `#64748b`） |

#### 3.13.1.2 配置図
```mermaid
flowchart TB
    subgraph S13 ["SCR-013 生データリアルタイム監視・真実性検証ドロワー (右88%幅 / 全幅切替)"]
        HDR13["SCR-013-C01 ドロワーヘッダー (手動更新・自動更新周期・JSON保存・全幅切替・閉じるEsc)"]
        CHK13["SCR-013-C02 7軸真実性クロスチェック表 (CHK-01〜CHK-07)"]
        TAB13["SCR-013-C03 5領域タブ切替 & キーワード検索バー"]
        CMD13["SCR-013-C04 実実行コマンド台帳 (stdout/stderr展開)"]
        CON13["SCR-013-C05 PowerShell・コンソール生出力ターミナル (チャネル絞込・Tail Follow・コピー)"]
        DOC_AI13["SCR-013-C06 Docker諸条件 & 生成AI・Git・GitHub API鮮度インスペクタ"]
        HST13["SCR-013-C07 ホストPC実行スコープ警告・CPU/メモリ・プロセス・通信インスペクタ"]
    end
```

### 3.13.2 画面部品
| 部品ID | 名称 | 種別 | 表示内容の意味 | 形式参照 | 配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-013-C01` | ドロワーヘッダー・制御帯 | ヘッダー | タイトル「生データリアルタイム監視・真実性検証」、実行スコープピル、最終収集JST時刻、手動更新、自動更新セレクト（OFF/5s/10s/30s）、JSONエクスポート、生ログ初期化ボタン＋インライン確認バー（対象 `all`/`commands`/`console`・キャンセル・実行、`window.confirm` 不使用）、全幅切替、`✕ 閉じる Esc` | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] | ドロワー最上部（高さ `56px`＋確認バー展開時直下） |
| `SCR-013-C02` | 7軸真実性クロスチェック表 | カードグリッド | `CHK-01`〜`CHK-07`（PID実在＆`--simulate-workers`、`state` 鮮度、モデル/思考レベル3点照合、Docker隔離諸条件、ホスト安全性、直近 `git log` vs カンバン、GitHub API実レスポンス時刻）の一致/乖離判定とクリック時該当タブ誘導 | [[06_data_structure_specification#2.21 DAT-TYP-021 TruthVerificationCheckItem|DAT-TYP-021]] | 第1セクション |
| `SCR-013-C03` | タブ・検索制御帯 | タブバー | 5領域タブ（実行コマンド / コンソール生出力 / Docker生状態 / 生成AI・Git・GitHub API / ホストPC）と即時キーワードフィルタ入力 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020]] | 第2セクション |
| `SCR-013-C04` | 実実行コマンド台帳パネル | テーブル・展開枠 | 時刻・カテゴリ・状態・PID・`rc`・所要ms・マスク済み実コマンド列と、行ごとの生 `stdout`/`stderr` 展開領域 | [[05_file_format_specification#2.10 DAT-FIL-010 RawCommandAuditJsonlFile|DAT-FIL-010]] | コマンドタブ内 |
| `SCR-013-C05` | コンソール生出力ターミナル | ログターミナル | `daemon`/`worker`/`dod`/`launcher` チャネル別フィルタ、Tail Follow切替、コピー機能付きのダーク等幅生ログビュー | [[05_file_format_specification#2.11 DAT-FIL-011 RawConsoleOutputLogFile|DAT-FIL-011]] | コンソールタブ内 |
| `SCR-013-C06` | Docker・生成AI・Git・APIインスペクタ | インスペクタ | Docker `info`/`ps`/`top`/`stats`/`inspect` 諸条件（`Privileged`・`docker.sock` 強調）、生成AI 3点照合、直近 `git log -n 10`・Worktree・GitHub API実レスポンス時刻・各プローブ証跡 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F06]] | Dockerタブ / AIタブ内 |
| `SCR-013-C07` | ホストPC生データインスペクタ | インスペクタ | `execution_scope`（`docker-container` 時はホストモード案内バナー表示）、CPU/メモリ実測値、上位100プロセス（`CommandLine` 制限区別）、`LISTEN` と外部 `ESTABLISHED` ネットワーク接続一覧・プローブ証跡 | [[06_data_structure_specification#2.20 DAT-TYP-020 RawTelemetrySnapshot|DAT-TYP-020-F08]] | ホストPCタブ内 |

### 3.13.3 表示状態
| 状態 | 表示条件 | 見た目の差分 |
| :--- | :--- | :--- |
| 全軸一致 (`MATCH`) | `CHK-01`〜`CHK-07` に `MISMATCH`/`WARN` がない | クロスチェックカードが緑基調で表示され、全プローブ証跡が `OK` バッジになる |
| 乖離・警戒検知 (`MISMATCH` / `WARN`) | いずれかの軸が `MISMATCH` または `WARN` | 該当カードを赤または黄枠で強調し、GUI主張値と実測生根拠値を並べて表示する |
| コンテナ隔離スコープ (`docker-container`) | `execution_scope === 'docker-container'` | ホストPCタブおよびヘッダーに「コンテナ内取得のためホスト本体監視は `-Mode host` で起動」の案内バナーを表示する |
