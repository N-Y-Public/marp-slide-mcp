---
pbi_id: "PBI-056"
title: "GUIサーバー初期設定の旧デフォルトモデル表記整理"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [68, 66] # Issue #68 (Issue #66 の Stage A 独立レビュー SHOULD-2 からの切り出し)
related_req_ids: ["REQ-FNC-014-AC17"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-ST-044", "TEST-UT-036"]
---

# [PBI-056] GUIサーバー初期設定の旧デフォルトモデル表記整理

> 関連 GitHub Issue: [#68 - fix: autonomous_gui_server.py 内のハードコード既定値 "Gemini 3.8" とカタログホワイトリストの不整合整理](https://github.com/N-Y-Public/marp-slide-mcp/issues/68)（[#66](https://github.com/N-Y-Public/marp-slide-mcp/issues/66) の Stage A 独立レビュー `SHOULD-2` からの切り出し）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 設定画面が利用する管理サーバーの既定値および設定欠落時の補完処理において、現在主流のプロバイダカタログに存在しない旧名称のモデル名が固定値として残存しています。

### 作業内容
- 管理サーバーが設定欠落時に補完する既定モデル名を、現行のプロバイダ定義が持つ標準モデルと整合した名称へ統一し、関連する自動テストとの整合性を確認します。

### 未対応時の影響・実害
- 新規環境やモデル名項目を省略した設定ファイルで画面を開いた際、現在のプルダウン候補に存在しないモデル名が表示され、利用者の混乱や誤設定を招くおそれがあります。

### 実施による効果
- 初期設定および欠落補完時の既定モデル名が現行カタログと一致し、画面表示の不整合と設定ミスのリスクを解消できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発システム運用者
- **〜したい (I want to):** 管理サーバーの既定リポジトリ設定および設定欠落補完で参照される既定モデル名を、現在登録されている標準プロバイダカタログ上のモデル名と一致させたい
- **なぜなら (So that):** 旧名称が画面上に露出することによる混乱や、実在しないモデル名指定に起因する設定不整合を防止できるため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- `scripts/autonomous_gui_server.py`（`load_gui_config` 内 L193・L219、および L1182 のフォールバック参照を含む）における旧既定モデル名 `"Gemini 3.8"` のハードコードを、現行デフォルトプロバイダ（`get_default_agent_providers` / `scripts/autonomous_config.json`）の `default_model`（`""`）またはカタログ上の有効な既定モデルを動的解決・補完する形へ整理する。
- `repositories` 未定義・空配列時、`model_name` 省略時、およびプロバイダカタログに存在しない未知プロバイダ指定時のフォールバック値（`""`）を明確化する。
- 既存テスト（`tests/test_autonomous_ops_gui.py` および `tests/test_gui_desktop_launcher_and_daemon_control.py` を含む回帰テスト）への影響を確認し、必要に応じて期待値を更新する。

### 2.2 やらないこと (Out of Scope)
- 工程別エージェント設定スキーマおよびハイブリッドプリセット仕様の変更（`PBI-055` のスコープ）。
- 新規プロバイダや新規HTTP APIの追加。
- `scripts/autonomous_daemon.py` の既存レガシー互換フォールバック処理（L4994 付近）の削除。

## 3. 受け入れ基準 (Acceptance Criteria)
- [x] **AC-1:** Given `repositories` が空または未定義、あるいは `model_name` を省略したリポジトリ設定で `load_gui_config` を実行したとき, When 返却された設定辞書を参照する, Then `repositories[*].model_name` が `"Gemini 3.8"` ではなく、現行デフォルトプロバイダのカタログに存在する有効な既定モデル名（`default_model` 相当）で補完される。
- [x] **AC-2:** Given プロバイダカタログに存在しない未知のプロバイダ名が指定され、かつ `model_name` が省略された設定で `load_gui_config` を実行したとき, When 返却された設定辞書を参照する, Then 例外を送出せず安全なフォールバック値（`""`）で補完される。
- [x] **AC-3:** Given GUI設定サーバーおよび既存単体テスト一式をDocker内で実行したとき, When 全テストを評価する, Then 既定モデル変更による既存テストの失敗が 0 件（終了コード `0`）である。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `MOD-AUT-002`（GUI運用APIサーバー）、`FNC-013`（AIエージェントプロバイダおよび思考レベル管理）。
- **DB/外部IF変更の有無:** なし（既定値の整合のみ）。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-014-AC17`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-002`（`PRG-AUT-004`: `FN-AUT-042`, `FN-AUT-110`）
- **追加・更新したテストID:** `TEST-UT-036`, `TEST-ST-044`
