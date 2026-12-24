---
pbi_id: "PBI-079"
title: "二次設定読込の黙認補完撤廃・ルートパス拒否・403判定共通化クリーンアップ"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [89]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-067", "TEST-IT-054", "TEST-UT-071", "TEST-UT-072"]
---

# [PBI-079] 二次設定読込の黙認補完撤廃・ルートパス拒否・403判定共通化クリーンアップ

> 関連 GitHub Issue: [#89 - enhancement: 二次設定読込の黙認補完撤廃・ルートパス拒否・403判定共通化クリーンアップ (PBI-079)](https://github.com/N-Y-Public/marp-slide-mcp/issues/89)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- マルチリポジトリの状態記録ファイル分離強制が完了した際の最終品質レビューで、副次的な設定読込処理やエラー判定の一部に軽微な重複・既定値補完・境界値の見直し候補が確認された。

### 作業内容
- レポート生成・生データ収集の副次的な設定読込に残る既定パス補完を整理し、共通の厳格設定検証経路へ統一する。
- 状態記録ファイルパスにプロジェクト最上位フォルダ自身を指す値が指定された場合にも、入力検証エラーとして拒否する境界検査を追加する。
- 管理画面の通常応答とリアルタイム通知応答で重複している権限拒否判定を共通処理へ統合する。
- 併せて、現在どこからも参照されていない古い状態保持領域の整理要否を確認する。

### 未対応時の影響・実害
- 通常の設定読込経路では問題ないものの、副次的な経路や特殊なパス入力・将来のエラー文言変更時に判定の食い違いや見落としが生じるリスクがわずかに残る。

### 実施による効果
- 設定検証・エラー応答の単一正本化がさらに徹底され、長期保守における変更漏れリスクとコードの重複を削減できる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発ハーネスの品質保守を行う開発者（`ROLE-DEV`）
- **〜したい (I want to):** `PBI-078` 最終レビューで記録された `SHOULD-2`〜`SHOULD-4`（二次設定読込の補完撤廃、`state_file_path` の `"."`/`"./"` 拒否、REST/SSE 403判定の共通ヘルパー化）を一括整理したい
- **なぜなら (So that):** 設定検証・パス境界・HTTPエラー写像の単一正本（SSOT）をさらに徹底するため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **`SHOULD-2`（二次設定読込の SSOT 統一・補完撤廃）:**
  - `scripts/generate_reports.py`:
    - `generate_daily_and_weekly_reports`（L634-663）の直 `json.loads` を `load_validated_autonomous_config(repo_root=resolved_root, default_factory=...)` 経由へ置換し、設定不在時のみ既定辞書（`daily_report`, `weekly_report`, `repositories[0].state_file_path: DEFAULT_STATE_FILE_REL`）を生成・検証する。
    - `_load_report_state`（L109-145）の `"docs/reports/daemon_state.json"` 既定補完と `resolve_configured_repo_path` 直接呼出を `resolve_active_state_file_path(repo_root=resolved_root, cfg=config)` へ置換し、`state_file_path` 欠落・空・空白・境界違反を `[ERR-VAL-006]`（`ValueError`）で Fail-Fast 拒否する。
  - `scripts/raw_telemetry_collector.py`（L1221-1238）:
    - `state_json_path is None` かつ `config_obj` に有効な `repositories` 配列が存在する場合は `resolve_active_state_file_path(repo_root=repo_root, cfg=config_obj)` を用いて `DEFAULT_STATE_FILE_REL` 補完を撤廃する。
    - `autonomous_config.json` 不在または `parse_error` 記録時のみ、テレメトリ画面で `parse_error` を安全表示するため `DEFAULT_STATE_FILE_REL` の読み取り専用フォールバックを維持する。
- **`SHOULD-3`（ルート自身パスの拒否）:**
  - `scripts/autonomous_config_ssot.py` の `validate_repositories_state_isolation`（L239-243 付近）において、`norm_rel == "."`（`"."` / `"./"` / `"./."` / `".\\"` / `"docs/.."` / `"docs\\.."`）を `ValueError("[ERR-VAL-006] ...")` で拒否する。エラー文言には HTTP `403` 写像4キーワード（`"許可ディレクトリ外"` / `"絶対パス"` / `"リポジトリルート外"` / `"制御文字(NUL)"`）を含めない（例: `"リポジトリルート自身は指定できません"`）ことで GUI API の HTTP `400` 応答を保証する。
  - 併せて `resolve_active_state_file_path`（L517-539）経由の直接呼出でも `candidate == root_resolved` を `[ERR-VAL-006]` 拒否する（`local_rel_path: "."` を正当許容する `resolve_safe_repo_rel_path` 本体は変更しない）。
- **`SHOULD-4`（HTTP `403` 写像判定の共通化）:**
  - `scripts/autonomous_gui_server.py` の REST ハンドラ（L4702-4706）と SSE ハンドラ（L4921-4925）で重複している HTTP `403` 写像判定（`"許可ディレクトリ外"` / `"絶対パス"` / `"リポジトリルート外"` / `"制御文字(NUL)"`）を単一ヘルパー関数（`_resolve_err_val_006_http_status(msg: str) -> int`）へ統合し、双方から呼び出す。
- **未使用廃止キー `repositories_state` の撤廃（`HC-79-01` 案B承認済）:**
  - `scripts/autonomous_daemon.py` L243 の `normalize_daemon_state` における `base["repositories_state"]` 初期化を廃止し、`base.pop("repositories_state", None)` で既存読込時の旧キーも除去する。
  - `docs/03_detail_design/05_file_format_specification.md` L252（`DAT-FIL-007-F01`）を削除する。

### 2.2 やらないこと (Out of Scope)
- 既存 `PBI-078` で確立した分離一意性ポリシーおよび `HC-78-01`〜`03` 案A仕様の変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `state_file_path` に `"."`・`"./"`・`".\\"`・`"docs/.."`・`"docs\\.."` を指定した `repositories[]` 設定, When `validate_repositories_state_isolation` / `validate_autonomous_config_schema` / `resolve_active_state_file_path` / `PUT /api/v1/config/repositories` を実行する, Then HTTP `403` キーワードを含まない `[ERR-VAL-006]`（GUI API は HTTP `400`）で拒否されること。
- [x] **AC-2:** Given `scripts/autonomous_gui_server.py` の REST ハンドラおよび SSE ハンドラ（`GET /api/v1/events`）, When パス境界・`制御文字(NUL)` 違反の `ERR-VAL-006` または重複/欠落/型不正/空/空白の入力検証違反の `ERR-VAL-006` が発生する, Then 双方とも共通ヘルパー `_resolve_err_val_006_http_status()` 経由で前者は HTTP `403`、後者は HTTP `400` を返し、判定キーワードの二重定義が `0` 件であること。
- [x] **AC-3:** Given `scripts/generate_reports.py`（`generate_daily_and_weekly_reports` および `_load_report_state`）, When `autonomous_config.json` が不正（重複・欠落・ルート脱出・破損JSON）である、または `config` 引数で `state_file_path` が欠落している, Then 黙認既定値補完せず `[ERR-VAL-006]`（`ValueError`）を送出すること。また設定不在時は `default_factory` 経由で正常に日週報を生成できること。
- [x] **AC-4:** Given `scripts/raw_telemetry_collector.py` において `autonomous_config.json` が正常存在し `state_json_path` が未指定の状態, When テレメトリ収集を実行する, Then `resolve_active_state_file_path()` 経由で厳格解決され、`config` に `parse_error` がある場合は `parse_error` を保持したスナップショット、設定不在時は空設定 `{}` のスナップショットを例外なく返すこと。
- [x] **AC-5:** Given 既存または新規の状態辞書（旧キー `"repositories_state": {"a": {}}` を含む）, When `normalize_daemon_state()` を実行する, Then 戻り値辞書に `"repositories_state"` キーが存在せず（`base.pop("repositories_state", None)`）、`05_file_format_specification.md` から `DAT-FIL-007-F01` 定義が削除されていること。
- [x] **AC-6:** Given 本 PBI の変更一式, When Docker コンテナ内で `npm run build`・関連 `unittest`・Q-09 差分検査・`verify_rtm.py` を実行する, Then すべて終了コード `0` で合格すること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `REQ-FNC-014`, `MOD-AUT-001`, `MOD-AUT-002`（`docs/02_basic_design/03_external_interface_specification.md` L511 `ERR-VAL-006`、`docs/03_detail_design/02_internal_interface_specification.md`、`docs/03_detail_design/03_program_specification.md`）
- **DB/外部IF変更の有無:** DB変更なし。`ERR-VAL-006` の発生条件に `state_file_path` のルート自身指定（`"."`/`"./"`/`"docs/.."`）を補足追記する。
- **承認済み人間判断事項（Stage A→B `HUMAN-CHECK` 確定）:**
  - **`HC-79-01`（案B承認済）:** 未使用廃止キー `repositories_state` を `normalize_daemon_state` から削除（`base.pop("repositories_state", None)` による読込時自動除去を含む）し、`docs/03_detail_design/05_file_format_specification.md`（`DAT-FIL-007-F01`）からも削除する。
- **Stage A→B 補助レビュー補足（`REV-PBI-079-SA-001` `SHOULD-4`）:**
  - `scripts/raw_telemetry_collector.py` L1188（非辞書JSON時の `parse_error` 未記録）および `scripts/autonomous_gui_server.py` L4986-4990（`_get_state_file_signature()` 例外の HTTP `403` ハードコード）は本 PBI の必須 AC 外とし、後続改善候補として管理する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC41`, `REQ-FNC-014-AC28`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `FN-AUT-216`, `FN-AUT-217`, `INT-AUT-216`, `INT-AUT-217`, `DAT-FIL-007`
- **追加・更新したテストID:** `TEST-ST-067`, `TEST-IT-054`, `TEST-UT-071`, `TEST-UT-072`
- **Stage B 最終独立レビュー:** `REV-PBI-079-SB-001`（`ROLE-QA`）-> `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD-1`〜`4`: `docs/backlog/todo/PBI-080_followup_ssot_edge_cases_and_frontmatter_sync.md` へ切り出し済み）
