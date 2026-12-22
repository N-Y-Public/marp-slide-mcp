---
pbi_id: "PBI-078"
title: "マルチリポジトリ状態ファイル分離のSSOT強制と共有衝突防御の簡素化"
type: "enhancement" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [88]
related_req_ids: ["REQ-FNC-013", "REQ-FNC-014"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-066", "TEST-IT-053", "TEST-UT-069", "TEST-UT-070"]
---

# [PBI-078] マルチリポジトリ状態ファイル分離のSSOT強制と共有衝突防御の簡素化

> 関連 GitHub Issue: [#88 - enhancement: マルチリポジトリ運用時の daemon_state.json 共有衝突を排除する状態分離強制または repo_id スコープ統一](https://github.com/N-Y-Public/marp-slide-mcp/issues/88)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発基盤は複数の対象プロジェクト（リポジトリ）を同時に管理できる設計になっており、各プロジェクト専用の進捗記録ファイルを分ける前提で拡張されてきた。
- しかし、設定検査の仕組みが「複数プロジェクトに同じ記録ファイルが割り当てられていないか」や「同じプロジェクト識別子が重複登録されていないか」を起動時に拒否していないため、誤設定時に別プロジェクトの同一番号の課題が1つのファイル内で衝突する恐れがある。
- 前回の不具合対応では暫定安全策として、別プロジェクトの稼働記録を横断確認して誤削除を防ぐ複雑な保護処理を組み込んだが、構造的な原因が残っているため保守が煩雑化している。

### 作業内容
- 複数プロジェクト構成において「1プロジェクトにつき固有の進捗記録ファイルを1つ持つ」という単一原則をシステム全体で強制する。
- 設定読み込み時・管理画面からの設定更新時・状態ファイル解決時のすべてで共通の検証処理を通し、プロジェクト識別子の重複、記録ファイルパスの重複（表記ゆれ・大文字小文字差・別名リンクを含む）、および不正・空パスを即座にエラーとして拒否する。
- 重複パスを黙って1つに統合する従来の挙動を廃止し、設定不備を確実に表面化させる。
- 分離が構造的に保証されたことを前提に、前回暫定導入した別プロジェクト横断の保護処理と、管理画面側の重複した禁止項目定義を整理・簡素化する。

### 未対応時の影響・実害
- 複数プロジェクトで誤って同一の進捗記録ファイルを共有した場合、あるプロジェクトでの課題完了・進行中解除・保留・承認待ち状態が別プロジェクトの同一番号の課題を上書きし、作業の二重実行や誤終了・進行停止を招く。
- 暫定の横断保護処理が残ることで、自律開発基盤本体および管理画面の両方で余計な判定分岐を抱え続け、今後の障害調査や機能拡張のコストが高止まりする。

### 実施による効果
- プロジェクト間の進捗データ衝突が設定検証段階で確実に遮断され、誤設定のまま稼働してデータを破損させるリスクを根絶できる。
- 状態記録の構造をシンプルに保ったまま暫定的な保護分岐を撤廃でき、自律開発基盤の堅牢性と保守性を同時に高められる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 24H365D自律開発ハーネスを複数リポジトリ構成で運用するリポジトリメンテナー（`ROLE-MAINTAINER`）および開発者（`ROLE-DEV`）
- **〜したい (I want to):** `repositories[]` における `repo_id` と状態ファイルパス（`state_file_path`）の1対1分離を単一正本（SSOT）で起動時・設定更新時・状態解決時に Fail-Fast 強制し、共有衝突前提の暫定横断防御を撤廃したい
- **なぜなら (So that):** 後方互換性よりも自律開発ハーネスとしての堅牢性とシンプルさを優先する方針のもと、別リポジトリの同一 Issue 番号衝突（例: `repo-A #41` と `repo-B #41`）を構造的に排除し、状態スキーマの二重スコープ化と保守複雑化を防ぐため

## 2. スコープと仕様概要 (What)
> **設計方針（推奨: 方針A — 状態ファイル分離の強制）:**
> 既存基盤（`PBI-070`）は既に `repositories[].state_file_path` を状態ファイル分離の SSOT として確立している。**方針B（`daemon_state.json` 全フィールドの `repo_id` スコープ化）** は、ファイル単位と辞書キー単位の冗長な二重スコープを生む上、本体・GUI・CLI・テレメトリ・レポート・フロントエンドおよび15以上のテスト群（計300箇所以上）への大規模破壊的変更を伴いシンプルさを損なうため採用しない。本 PBI では **方針A** を採用し、`autonomous_config_ssot.py` へ Fail-Fast 一意性検証を集約した上で、共有前提の黙認重複排除と `HC-76-02` 暫定横断防御を撤廃する。なお方式採否および細部境界は `HUMAN-CHECK`（`HC-78-01`〜`HC-78-03`）で確定する。

### 2.1 やること (In Scope)
1. **SSOT 一意性・分離検証ヘルパーの新設（`scripts/autonomous_config_ssot.py`）**:
   - `validate_autonomous_config_schema(cfg, require_repositories=True, repo_root=None)` に任意の `repo_root: Optional[Path] = None` を追加し、全 `repositories[]` エントリに対する以下の Fail-Fast 検証（`ValueError("[ERR-VAL-006] ...")`）を共通ヘルパーとして一元実装する：
     - **`repo_id` の重複禁止**: `repo_id.strip().casefold()` で重複を検査し、全 `repositories[]` 内で同一 `repo_id` が2件以上存在する場合は `[ERR-VAL-006]` を送出する（`enabled: false` を含む全エントリ対象）。併せて参照側（`resolve_active_repository_config`、`reconcile_closed_in_progress_issues`、`build_dashboard_snapshot`）の `repo_id` 比較も `.casefold()` 統一要否を Stage B-3 詳細設計で明文化する。
     - **`state_file_path` の厳格検証**: 全 `repositories[]` エントリ（`enabled: false` 含む）で非空文字列必須とし、欠落・`None`・非文字列・空文字・空白のみを `[ERR-VAL-006]` で拒否する（`HC-78-02` 案A承認済）。NUL文字・POSIX/Windows 絶対パス・`..` によるリポジトリルート外脱出を `[ERR-VAL-006]` で拒否する。なお `scripts/autonomous_config_ssot.py` L391 の NUL 制御文字エラー文言は `scripts/autonomous_gui_server.py` L4698 / `scripts/sandbox_monitor.py` L752 と揃えて `"制御文字(NUL)"` を含めることで HTTP 403 写像を統一する。
     - **`state_file_path` の一意性強制**: `repo_root is None` の場合は `raw_path.replace("\\", "/")` を `posixpath.normpath(...)` で正規化し、結果が `".."` または `"../"` で始まるルート外脱出は `[ERR-VAL-006]` で拒否する（`docs/reports/../reports/a.json` のようなルート内正規化は許容し `docs/reports/a.json` と衝突検知する）。その上で `.casefold()` 比較し、`repo_root` 指定時は `resolve_safe_repo_rel_path` の解決結果（シンボリックリンク実体含む）の `.casefold()` も併用比較して、表記ゆれ（`./`, `\\`, `..`, 大小文字差, シンボリックリンク別名）を含む共有衝突を全 `repositories[]` エントリ間で `[ERR-VAL-006]` 拒否する。
   - `load_validated_autonomous_config` ではファイル読込経路（L279）および `default_factory()` 検証経路（L286）の双方から `repo_root=repo_root` を渡す。
2. **黙認重複排除・黙認フォールバックの廃止（`scripts/autonomous_config_ssot.py`）**:
   - `resolve_safe_repo_rel_path`（L371-403）に `allow_default: bool = True` 等を導入し、`HC-78-02` 案A承認時は `state_file_path` 解決経路から `allow_default=False` を渡して `None`/空文字/空白の黙認既定値補完を廃止する。
   - `resolve_unique_state_file_paths`（L430-479）では、`enabled_only` フィルタ前に**全 `repositories[]` エントリ**に対する型検査（非辞書要素の `[ERR-VAL-006]` 拒否）・`repo_id`/`state_file_path` 一意性検証を実行し、同一パスを静かに重複排除する挙動を廃止する（全件 `enabled: false` 時の先頭要素暗黙フォールバック L475-477 も `enabled_only=True` 時は空リスト返却または `[ERR-VAL-006]` の明示契約へ整理する）。
   - `HC-78-02` 案A承認時、`resolve_active_state_file_path`（L408-425）の `DEFAULT_STATE_FILE_REL` 黙認補完も廃止し、欠落時は `[ERR-VAL-006]` を送出する。
3. **GUI 設定更新 API の SSOT 検証一本化（`scripts/autonomous_gui_server.py`）**:
   - `PUT /api/v1/config/repositories`（ルートハンドラ L4540-4556、実装 `_update_repositories_config` L3572-3825）において、L3690 の黙認既定値補完および `str()` 強制変換を廃止し、**正規化前の生入力 `body_obj["repositories"]`** に対して `validate_autonomous_config_schema(..., repo_root=repo_root)` を実行する。これにより欠落・`None`・非文字列・空文字・空白のみ・`repo_id` 重複・`state_file_path` 共有衝突（HTTP 400）および絶対パス・ルート外脱出・NUL制御文字（HTTP 403）を保存前に拒否する。
   - L3769 の廃止済み7キーのハードコードタプルを `autonomous_config_ssot.DEPRECATED_DAEMON_KEYS` 参照へ置換し、二重定義を解消する。
4. **暫定横断保護ロジック（`HC-76-02` 案B）の簡素化（`scripts/autonomous_daemon.py` / `scripts/autonomous_gui_server.py`）**:
   - `reconcile_closed_in_progress_issues`（`scripts/autonomous_daemon.py` L5499-5555）において、状態ファイルが単一 `repo_id` 専用であることを前提に、異 `repo_id` のセッションを横断保護する分岐を撤廃し、自 `target_repo_id`（または `repo_id` 未設定）のみを評価するよう簡素化する。
   - `build_dashboard_snapshot`（`scripts/autonomous_gui_server.py` L1901-1981）の `alive_running_issues_all_repos` による異 `repo_id` 横断保護分岐を撤廃し、自 `repo_id`（または `repo_id` 未設定）の `alive_sessions_by_issue` のみで保護判定するシンプルな構造へ整理する。
   - 異 `repo_id` セッションが状態ファイルに混入していた場合は、自リポジトリの保護集合に含めず、監査証跡保護のためセッション記録自体は削除せず保持する（`HC-78-03` 案A承認済）。
5. **設計書差分更新およびテスト更新・追加**:
   - 要件・方式・詳細・テスト仕様・RTM を差分更新し、共有パスを期待していた既存テスト（`tests/test_autonomous_config_ssot.py` L173-189 等）および `HC-76-02` 横断保護を検証していたテスト（`tests/test_autonomous_dev_system.py` L4428-4476、`tests/test_autonomous_ops_gui.py` L3447-3490）を新仕様へ更新し、境界値・異常系テストを追加する。

### 2.2 やらないこと (Out of Scope)
- 方針B（`daemon_state.json` の `in_progress_issues` / `completed_issues` / `escalated_issues` / `priority_order` / `pending_escalations` / `pending_pbi_approvals` 全フィールドの `repo_id` スコープ化）。
- `normalize_daemon_state` 内の未使用フィールド `repositories_state`（`scripts/autonomous_daemon.py` L244）の削除（別 PBI またはクリーンアップ課題として切り出し可能）。
- 既存 `scripts/autonomous_daemon.py` の `execute_master_daemon_cycle` / `reconcile_closed_in_progress_issues` における `open_issues_authoritative` 判定や `quarantined`/`runtime_state != "RUNNING"` 監査証跡保護ルールの変更。
- GUI からの `daemon_state.json` への外部クローズ解放書込（`HC-76-03` 案Aを維持）。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `repositories[]` に2件以上のエントリが含まれ、同一 `repo_id`（前後空白・大文字小文字差を含む）が重複している設定, When `validate_autonomous_config_schema` / `load_validated_autonomous_config` / GUI `PUT /api/v1/config/repositories` のいずれかを実行する, Then `[ERR-VAL-006]` を含む `ValueError`（GUI API は HTTP 400）で Fail-Fast 拒否され、設定ファイルが上書きされないこと。
- [x] **AC-2:** Given `repositories[]` に2件以上のエントリ（`enabled: false` を含む）が存在し、同一 `state_file_path` または表記ゆれ（`./docs/reports/a.json` と `docs/reports/a.json`、`docs\\reports\\a.json`、`docs/reports/../reports/a.json`、大文字小文字差 `A.json` と `a.json`、または `repo_root` 指定時の同一実体シンボリックリンク）を指す設定, When `validate_autonomous_config_schema` / `load_validated_autonomous_config` / `resolve_unique_state_file_paths`（`enabled_only=True` および `False`） / GUI `PUT /api/v1/config/repositories` を実行する, Then 静かに重複排除されず `[ERR-VAL-006]` を含む `ValueError`（GUI API は HTTP 400）で拒否されること。
- [x] **AC-3:** Given `repositories[]` のいずれかのエントリで `state_file_path` が欠落（`HC-78-02` 承認仕様に従う）、`None`、非文字列、空文字、空白のみ（入力検証系）、または NUL文字含有、絶対パス（POSIX/Windows）、`..` によるリポジトリルート外脱出（パス境界セキュリティ系、`repo_root=None` 時含む）である設定, When `validate_autonomous_config_schema` / `load_validated_autonomous_config` / GUI `PUT /api/v1/config/repositories` を実行する, Then `[ERR-VAL-006]` を含む `ValueError`（GUI API は入力検証系で HTTP 400、パス境界セキュリティ系で HTTP 403）で拒否されること。
- [x] **AC-4:** Given `repositories[]` の全エントリ（例: `repo-A` と `repo-B`）が一意な `repo_id` と一意かつ安全な `state_file_path`（例: `docs/reports/state_a.json`, `docs/reports/state_b.json`）を持つ設定, When `load_validated_autonomous_config`・`resolve_unique_state_file_paths`（`enabled_only=True` および `False`）・GUI `PUT /api/v1/config/repositories` を実行する, Then 例外なく通過して各エントリ固有の解決済み `Path` リストが順序保持で返却され、GUI API が HTTP 200 で正常保存すること（併せて `DEPRECATED_DAEMON_KEYS` をテストで差し替えた際に重複除去が追従すること、または静的検査でハードコード7キータプルが `0` 件であることを検証すること）。
- [x] **AC-5:** Given `reconcile_closed_in_progress_issues` が `open_issues_authoritative=True` で実行され、状態ファイル内に `target_repo_id`（例: `N-Y-Public/marp-slide-mcp`）以外の `repo_id` を持つ生存 `RUNNING` セッションが存在し、自 `repo_id` の生存 `RUNNING` セッションが存在しない状態, When 突合解放を実行する, Then `HC-76-02` 横断保護による誤維持が起きず対象 Issue が解放され、異 `repo_id` のセッション記録自体は監査証跡保護のため削除されず保持されること（自 `repo_id` または `repo_id` 未設定の生存 `RUNNING` セッション・隔離済み・非 `RUNNING`・`completed_issues`・`escalated_issues` は引き続き保護されること）。
- [x] **AC-6:** Given GUI サーバー `build_dashboard_snapshot` が `open_issues_online=True` で実行され、自 `repo_id` の生存 `RUNNING` セッションはなく異 `repo_id` の生存 `RUNNING` セッションのみが存在する状態, When スナップショットを構築する, Then `alive_running_issues_all_repos` による異 `repo_id` 横断保護が撤廃されており、自 `repo_id` の進行中件数・稼働ワーカー件数に異 `repo_id` セッション由来の保護が行われないこと（自 `repo_id` 混在の生存側優先保護および隔離済み監査表示保護は維持されること）。
- [x] **AC-7:** Given 本 PBI の変更一式, When Docker コンテナ内で関連 `unittest` および `verify_rtm.py` を実行する, Then 更新済みテスト・新規テストを含む全件が終了コード `0` で合格し、変更箇所に Q-09 衛生違反（個人実名・ホスト絶対パス・秘密鍵・ハングル文字）が `0` 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-013`（常駐Pythonオーケストレーター・状態管理）、`REQ-FNC-014`（GUI監視スナップショット整合）、`REQ-NFR-001`（堅牢性・障害防止）
  - `MOD-AUT-001`（`scripts/autonomous_daemon.py`）、`MOD-AUT-002`（`scripts/autonomous_gui_server.py`）、`scripts/autonomous_config_ssot.py`
  - 既存 `docs/02_basic_design/03_external_interface_specification.md` L510 の `ERR-VAL-006` 発生条件へ「`repositories[]` の `repo_id` 重複・`state_file_path` 欠落/不正/共有衝突」を追記する。
- **DB/外部IF変更の有無:**
  - DB変更なし。
  - `validate_autonomous_config_schema` に任意引数 `repo_root: Optional[Path] = None` を追加する。
  - `resolve_unique_state_file_paths` は重複黙認をやめ、共有衝突時に `ValueError("[ERR-VAL-006] ...")` を送出する破壊的変更（堅牢性・SSOT優先）となる。
  - `PUT /api/v1/config/repositories`（`EXT-AUT-004`）は入力検証違反（重複・欠落・型不正・空文字・空白のみ）で HTTP 400 (`ERR-VAL-006`)、パス境界セキュリティ違反（絶対パス・リポジトリルート外脱出・`制御文字(NUL)`）で HTTP 403 (`ERR-VAL-006`) を返す（`scripts/autonomous_gui_server.py` L4695-4702 準拠）。
  - `daemon_state.json` のJSONスキーマ自体は変更しない（単一リポジトリ単位のシンプル構造を維持）。
- **既存テスト・コードへの影響調査（実測）:**
  - `tests/test_autonomous_config_ssot.py` L173-189: `enabled-a` と `enabled-b` が `docs/reports/shared.json` を共有して重複排除2件になることを検証中 → `[ERR-VAL-006]` 拒否検証へ更新が必要。
  - `tests/test_autonomous_dev_system.py` L4428-4476: Issue 42 の異 `repo_id`（`other/repo`）生存 `RUNNING` 保護（`HC-76-02` 案B）を検証中 → `HC-78-03` 確定仕様へ更新が必要。
  - `tests/test_autonomous_ops_gui.py` L3447-3490: Issue 44 の異 `repo_id`（`other/repo`）生存 `RUNNING` 保護（`HC-76-02` 案B）を検証中 → `HC-78-03` 確定仕様へ更新が必要。
  - `tests/*.py` 内で `"repositories": [` を定義する箇所が 49 箇所存在（多くは1件構成）。`HC-78-02` で `state_file_path` 全件必須化を採用する場合、Stage B-4/B-5 で AST 等を用いて省略フィクスチャを精密列挙し全件整合させる。
  - `scripts/autonomous_gui_server.py` L3769 の廃止キーハードコードタプルを `DEPRECATED_DAEMON_KEYS` へ置換する。
  - `scripts/autonomous_daemon.py` L244 の `repositories_state` はリポジトリ全体で参照が正規化行1箇所のみの未使用キー（本PBIスコープ外、後続整理候補）。
  - 周辺呼出元の整理確認対象（Stage B 設計・実装で点検）:
    - `scripts/raw_telemetry_collector.py` L1190（`validate_autonomous_config_schema` へ `repo_root` 引渡し）、L1228（`DEFAULT_STATE_FILE_REL` 黙認補完）
    - `scripts/autonomous_gui_server.py` L293・L1607-1611（`state_file_path` 黙認補完）
    - `scripts/generate_reports.py` L121（`load_validated_autonomous_config` 未経由読込・`DEFAULT_STATE_FILE_REL` 補完）
    - `scripts/autonomous_daemon.py` L74（`validate_autonomous_config_schema` 未使用 import）
    - `scripts/autonomous_config_ssot.py` L391（`"制御文字(NUL)"` 文言統一）
- **承認済み人間判断事項（Stage A→B `HUMAN-CHECK` 確定: 全件 案A 承認済）:**
  - **`HC-78-01`（案A承認済）:** Issue #88 の抜本対策として方針A（`repositories[].state_file_path` 一意性・分離を Fail-Fast 強制し、`HC-76-02` 暫定横断保護を撤廃）を採用する。
  - **`HC-78-02`（案A承認済）:** 全 `repositories[]` エントリ（`enabled: false` 含む）で `state_file_path` を非空文字列必須＋一意性強制し、黙認既定値フォールバックを全廃する。
  - **`HC-78-03`（案A承認済）:** 単一状態ファイル内に異 `repo_id` セッションが混入していた場合は、自 `repo_id` の保護集合に含めず、監査証跡保護のためセッション記録自体は削除せず保持する。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC40`, `REQ-FNC-014-AC27`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `MOD-AUT-002`, `FN-AUT-199`〜`202`, `FN-AUT-215`, `FN-AUT-216`, `INT-AUT-199`, `INT-AUT-200`, `INT-AUT-201`, `INT-AUT-202`, `INT-AUT-215`, `INT-AUT-216`
- **追加・更新したテストID:** `TEST-ST-066`, `TEST-IT-053`, `TEST-UT-069`, `TEST-UT-070`
- **Stage B 最終独立レビュー:** `REV-PBI-078-SB-001`（`ROLE-QA`）-> `PASS`（`MUST`: 0件 / `HUMAN-CHECK`: 0件 / `SHOULD-1`: 今回対応済み / `SHOULD-2`〜`4`: `docs/backlog/todo/PBI-079_followup_state_isolation_ssot_cleanup.md` へ切り出し済み）
