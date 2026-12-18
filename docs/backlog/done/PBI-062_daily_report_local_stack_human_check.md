---
pbi_id: "PBI-062"
title: "日報テンプレートおよびレポート生成へのローカルスタック順承認待ち一覧・HUMAN-CHECK・差分サマリー連携"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [60]
related_req_ids: ["REQ-FNC-011", "REQ-FNC-013", "REQ-FNC-014", "REQ-NFR-005"]
related_mod_ids: ["MOD-AUT-001", "MOD-AUT-002"]
related_test_ids: ["TEST-ST-048", "TEST-ST-049", "TEST-IT-035", "TEST-IT-036", "TEST-UT-042", "TEST-UT-043"]
---

# [PBI-062] 日報テンプレートおよびレポート生成へのローカルスタック順承認待ち一覧・HUMAN-CHECK・差分サマリー連携

> 関連 GitHub Issue: [#60 - feat: 日報テンプレートおよびレポート生成へのローカルスタック順承認待ち一覧・HUMAN-CHECK・差分サマリー連携](https://github.com/N-Y-Public/marp-slide-mcp/issues/60)（Depends on #59 / PBI-061 完了済み）

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- これまでの一連の整備により、自動開発で完成した複数の成果物を手元の端末内で順番に積み上げて管理し、一番下の段から順番に本流へ取り込んで公開する仕組みが整いました。
- しかし、毎日定時に発行される日報には作業項目ごとの完了・進行一覧しか出力されておらず、手元に積み上がった成果物の公開順番、各成果物の変更規模、品質点検と独立審査の要約、および一番下の段が公開可能な状態にあるかが一覧で確認できません。
- また、確認が必要な判断事項の整理結果と、日報コメント欄から積み上げ成果物の差し戻し・除外・再整列を指示する仕組みを連携させ、非同期での承認とやり直しを円滑に回せるようにする必要があります。

### 作業内容
- 日報のひな型を拡張し、手元に積み上がっている公開待機中の成果物を下から順番に並べた一覧表を追加して、課題番号・作業枝のつながり・変更規模・品質点検結果・独立審査結果・公開可否を一目で確認できるようにします。
- 日報の自動作成処理を更新し、積み上げ台帳と手元の変更差分記録から上記の情報および未判断の確認事項を自動集計して反映できるようにします。その際、端末固有のフォルダ位置や個人情報・機密情報が日報へ混入しないよう保護します。
- 日報のコメント記入欄から、従来の承認・差し戻し・優先順位指示に加えて、積み上げられた作業枝の除外や再整列を指示できる記法を追加し、自動開発サイクル側で重複実行を防ぎながら安全に反映できるようにします。

### 未対応時の影響・実害
- メンテナーが毎日受け取る日報だけでは「どの課題から順に公開すべきか」「どの作業枝にどれだけの変更が含まれているか」「判断待ち項目が残っているか」を把握できず、端末で個別に状態や差分を調べ直す手間が残ります。
- 日報経由で特定の積み上げ成果物を除外したり積み直したりする指示ができず、手作業での運用負荷と公開順序の判断ミスが起こりやすくなります。

### 実施による効果
- 朝・昼・夕の日報を見るだけで、手元の公開待機列の順番・変更規模・審査状況・判断依頼事項をまとめて把握でき、下から順の公開判断を迷わず行えます。
- 日報へのコメント記入だけで確認事項の承認から積み上げ成果物の除外・再整列までを非同期に指示でき、保守運用の効率と安全性が向上します。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 1日3回の日報を通じて24H365D自律開発の成果物を確認し、下から順に公開判断や差し戻し指示を行うリポジトリメンテナー（`ROLE-MAINTAINER`）
- **〜したい (I want to):** 日報（`docs/templates/tpl_96_daily_report.md` 準拠）に `local_stack[]` の層順（Layer 1, 2, 3...）・Issue番号・PBI ID・ブランチ関係（`base ← head`）・変更ファイル数/行数（`git diff --numstat` / `--shortstat`）・DoD結果・Stage B最終独立レビュー要約・公開可否が自動出力され、未解消の `HUMAN-CHECK` 4点セットと非同期指示ディレクティブ（`[RESTACK]`, `[DROP: #xx]` 等）を安全に連携させたい
- **なぜなら (So that):** 日報Markdown自体を非同期レビューおよび監査証跡の正本として機能させ、メンテナーがローカル操作なしに公開順序・品質・要判断事項の全体像を把握し、差し戻し・破棄・再スタックを安全に指示できるようにするため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **日報テンプレート（`docs/templates/tpl_96_daily_report.md`）の拡張（`HC-62-01` 案A確定）**:
   - **ローカルスタック順一覧セクションの追加**: `## 5. メンテナーコメント記入欄 (Maintainer Feedback)` の章番号および既存セクション構成の後方互換を維持するため、`## 3. 自律開発実績・マルチエージェント審査記録` 配下に `### 3.3 ローカル公開待機スタック一覧 (Local Stack Queue)` として `local_stack[]` の各エントリを層順（`Layer 1`, `Layer 2`, ...）で出力する表を追加する。列構成は「層順 | Issue番号 | PBI ID | ブランチ関係（`base ← head`） | 変更規模（ファイル数 / +行数 -行数） | DoD結果 | Stage B独立レビュー結果 | 公開可否」とする。
   - **公開可否ラベル定義（4値ステータス対応）**:
     - `status == "ready_to_publish"`（最下層 `stack_index == 0` かつ未解消 `human_checks` 0件）: `READY TO SQUASH`
     - `status == "waiting_parent"`（2件目以降）: `WAITING (Layer 1 反映待ち)`
     - `status == "needs_review"`（未解消 `HUMAN-CHECK` 残存）: `NEEDS REVIEW (要確認解消待ち)`
     - `status == "conflict"`（リベース競合状態）: `CONFLICT (競合解消待ち)`
   - **空スタック時フォールバック行・見出し衛生**: 見出しおよび空スタック行には GUI 検知語（`承認待ち` / `要判断` / `ESCALATE`）を含めず、空時は `| なし | - | - | 待機中スタックなし | - | - | - | 公開待機なし |` を出力する。
   - **セクション5コメント例の拡充**: HTMLコメント例（`<!-- 例: ... -->`）へ `[DROP: #xx]` / `[RESTACK]` / `[RESOLVE: HC-xx-01]` の書式例を追加し、テンプレート自体は `apply_maintainer_feedback()` で誤検出0件を維持する。
2. **日報生成ロジック（`scripts/generate_reports.py`, `scripts/autonomous_daemon.py`）の拡張（`SHOULD-2` 反映）**:
   - **`local_stack[]` 読み取りとローカル `git diff` サマリー集計**:
     - 循環インポート回避のため `generate_reports.py` から `autonomous_daemon.py` をインポートせず、`sandbox_monitor.mask_sensitive_text()`＋`subprocess.run(..., shell=False)` で `git diff --numstat` を安全実行する。
     - `state_dict` または `daemon_state.json` から `local_stack[]` を読み取り、各エントリの `base_sha`..`head_sha`（または `base_branch`..`head_branch`）に対して `git diff --numstat` を実行し、変更ファイル数と追加/削除行数（例: `4 files (+120 / -18)`）を算出する（エントリまたは `custom_context` に事前値があれば優先し、`.git` 不在・参照不能ブランチ/SHA・Git失敗時は例外停止せず `取得不可` へ安全フォールバックする）。
     - `DoD結果` はエントリの `dod_summary`（未設定時は昇格済み既定値 `PASS`）を出力し、`Stage B独立レビュー結果` は `stage_b_review_summary` から判定と4区分件数（例: `PASS (M:0 / HC:0 / S:1 / N:0)`、欠損・空辞書時は `未実施` / `-`）を整形出力する。
   - **`HUMAN-CHECK` 項目の統合・重複排除・承認済み除外**:
     - セクション2「メンテナーへの確認・判断依頼事項」へ、トップレベル `human_check_items[]`（`status == "pending"`）に加えて `local_stack[].human_checks[]` の未解消項目を統合出力する（`id` 基準で重複排除し、`approved_ids` へ登録済みのIDは未決一覧から除外する）。4点セット（論点・選択肢・推奨案・未決定時の影響）を確実に表示する。
   - **Q-09 サニタイズと Markdown 表保護**:
     - ブランチ名・変更規模・レビュー要約・`HUMAN-CHECK` 全項目に対してホスト固有絶対パス・秘密情報・ハングル文字のサニタイズおよびテーブル区切り文字（`|`→`/`）・改行除去を徹底する。
3. **非同期指示ディレクティブ（`scripts/autonomous_dev_loop.py`, `scripts/autonomous_daemon.py`, `scripts/autonomous_gui_server.py`）の拡張（`HC-62-02` 案A・`SHOULD-3`/`4` 反映）**:
   - **`apply_maintainer_feedback()` のディレクティブ解析拡張**:
     - 既存の `[APPROVE: ...]` / `[REJECT: ...]` / `[PRIORITY: ...]` に加え、`[RESTACK]`（および `[RESTACK: #xx]`）・`[DROP: #xx]`（カンマ区切り複数Issue番号やブランチ名対応）・`[RESOLVE: <ID>]` を解析し、テンプレートのHTMLコメント・コードブロック・引用行（`>`）・インラインコード・プレースホルダ（`placeholder_id_re` に `HC-xx-01` 等の形式を追加）を除外した上で状態辞書（`restack_requests` / `drop_stack_targets` / `resolved_hc_ids` / `restack_requested` 等）へ記録する。
   - **デーモンサイクルでの冪等実行・安全連携**:
     - `normalize_daemon_state()` へ新設状態キーの正規化を追加し、`execute_master_daemon_cycle()` の日報スキャン直後に、未処理の `[APPROVE: HC-xxx]` / `[RESOLVE: HC-xxx]`・`[DROP: #xx]`・`[RESTACK]` をレポートファイル/ID＋指示指紋粒度の重複実行防止台帳（`processed_stack_directives`）で1回限り安全実行する（別日の日報での再 `[RESTACK]` は許容）。
     - `resolve_stacked_branch_human_checks()` へ特定 `hc_id` のみ解消するオプション（残存 `HC` が 0 件になった場合のみ `needs_review` 解除）を追加する。
     - `[DROP: #xx]` は安全側既定値 `delete_branch=False` で `escalated_stack_branches` へ隔離退避し後続を再スタックする。存在しない Issue/ブランチ指定や競合発生時はデーモン全体をクラッシュさせず警告ログ＋エスカレーション記録へ安全フォールバックする。
   - **GUI（`scripts/autonomous_gui_server.py`）互換維持**:
     - 空スタック・未決 `HUMAN-CHECK` 0件時の生成日報が引き続き `reply_status == "acknowledged"`（`escalation_count == 0`）と判定されることを保証し、`DIRECTIVE_TAG_RE` が引数なし `[RESTACK]` を含む `RESTACK|DROP|RESOLVE` を捕捉するよう拡張する。

### 2.2 やらないこと (Out of Scope)
- 24H365D自律デーモンサイクル内での自動 `git push` や自動 `publish-stack` 実行（公開操作は引き続きメンテナー手動実行に限定する）。
- 週報テンプレート（`docs/templates/tpl_97_weekly_report.md`）への `local_stack[]` 詳細表追加（技術詳細を避ける上席管理職向け週報の責務外とする）。
- 監視GUI（`gui/`）のフロントエンド画面レイアウト刷新や新規ローカルスタック操作ボタンの追加（別Issueの責務とする）。
- 新規 PyPI / NPM 外部パッケージの追加。

### 2.3 曖昧さ4分類チェック結果
- **【未定義】** 1. `docs/templates/tpl_96_daily_report.md` における「ローカルスタック一覧」セクションの配置位置と、GUI側（`scripts/autonomous_gui_server.py`）の「要対応 (`pending_decision`)」判定との干渉回避方針（見出しや定型文に「承認待ち」語を含めると空スタック時でも全日報が `pending_decision` になる問題、および `## 5. メンテナーコメント記入欄` 番号維持の要否）。→ Stage A 独立レビューで `HUMAN-CHECK` 候補（`HC-62-01`）として整理する。
- **【多義】** 2. 日報コメント欄の `[DROP: #xx]`・`[RESTACK]`・`[RESOLVE: ...]` ディレクティブの実行タイミングと削除境界（次回デーモンサイクルで自動的に隔離退避 `delete_branch=False`＋再スタックを実行するか、状態記録のみでメンテナーの CLI 実行を待つか、および過去日報再スキャン時の重複実行防止）。→ `HC-62-02` として整理する。
- **【未定義】** 3. `local_stack[]` エントリに `dod_summary` フィールドが未格納の既存データ、および `.git` 非存在またはブランチ/SHA不在時の `git diff --numstat` 取得失敗時フォールバック表示値。→ `dod_summary` 未指定時は `PASS`（昇格前DoD合格済み前提）、差分取得不可時は `取得不可` と明記する。
- **【暗黙】** 4. トップレベル `human_check_items[]` と `local_stack[].human_checks[]` の重複計上、および `[APPROVE: HC-xxx]` が記載された後に `needs_review` エントリのステータスが更新されないまま残る不整合。→ `id` 基準での統合重複排除と `approved_ids` 連動による自動 `resolve_stacked_branch_human_checks()` 呼び出しで解消する。

### 2.4 確定方針（人間承認済み HUMAN-CHECK・SHOULD 決定記録）
> Stage A 独立レビュー（`REV-PBI062-SA`）後、メンテナー（`ROLE-MAINTAINER`）が以下のとおり決定し Stage B 着手を承認した。未決の `HUMAN-CHECK` は 0 件。

- **`HC-62-01`（案A 採用確定）**: 日報テンプレート（`docs/templates/tpl_96_daily_report.md`）の「ローカル公開待機スタック一覧」セクションは、`## 3. 自律開発実績・マルチエージェント審査記録` 配下の `### 3.3 ローカル公開待機スタック一覧 (Local Stack Queue)` として配置し、`## 5. メンテナーコメント記入欄` の章番号と `scripts/autonomous_gui_server.py` の既存見出し判定互換を維持しつつ、見出しおよび空スタック行から GUI 検知語（`承認待ち` / `要判断` / `ESCALATE`）を除外する。
- **`HC-62-02`（案A 採用確定）**: 日報コメント欄の非同期スタック操作ディレクティブ（`[DROP: #xx]` / `[RESTACK]` / `[RESOLVE: ...]` / `[APPROVE: HC-xxx]`）は、`execute_master_daemon_cycle()` の日報スキャン直後に `processed_stack_directives` による冪等性保証付きで自動実行する。`[DROP: #xx]` は安全側既定値 `delete_branch=False`（`escalated_stack_branches` への隔離退避のみ・ローカルブランチ非削除）とし、競合時は `git rebase --abort`＋エスカレーション記録で安全停止する。
- **`SHOULD-1`・`SHOULD-2`・`SHOULD-3`・`SHOULD-4`（全件今回対応確定）**: 影響設計/RTM ID（`REQ-FNC-011`, `REQ-FNC-014`, `FNC-011`, `FNC-014`, `EXT-CLI-004`, `EXT-CLI-005`, `MOD-AUT-002`, `PRG-AUT-004`）の同期、循環インポート回避（`generate_reports.py` から `autonomous_daemon.py` 非インポート）＋`stage_b_review_summary` 欠損フォールバック、`placeholder_id_re` / `DIRECTIVE_TAG_RE` / `normalize_daemon_state()` 拡張、ならびにレポート単位＋指示指紋粒度の重複防止キーと `resolve_stacked_branch_human_checks()` の個別 `hc_id` 解消オプションをすべて本 PBI で設計・実装する。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `docs/templates/tpl_96_daily_report.md` と `generate_daily_and_weekly_reports()` が定義され、`daemon_state.json` の `local_stack[]` に複数層（例: `stack_index: 0` が `ready_to_publish`、`stack_index: 1` が `waiting_parent`、または `needs_review` / `conflict`）が存在する状態, When 日報を生成したとき, Then 日報内にローカルスタック一覧表が `Layer 1`, `Layer 2`... の昇順で出力され、Issue番号・PBI ID・`base ← head` ブランチ関係・変更ファイル数/行数（`git diff` 連携、非Gitや参照不能時は `取得不可`）・DoD結果・Stage B独立レビュー結果・公開可否（最下層のみ `READY TO SQUASH`、上位層は `WAITING (Layer 1 反映待ち)` 等）が正確に表示されること。
- [x] **AC-2:** Given `local_stack[]` が空かつ `human_check_items[]` に未解消項目が存在しない状態, When `generate_daily_and_weekly_reports()` で日報を生成し `autonomous_gui_server.py` のレポート解析関数で検査したとき, Then テンプレート内プレースホルダ残存は 0 件であり、GUI 判定は `reply_status == "acknowledged"` かつ `escalation_count == 0` となること。
- [x] **AC-3:** Given `human_check_items[]`（`status == "pending"`）および `local_stack[].human_checks[]` に未解消の `HUMAN-CHECK` 項目（同一 `id` 重複および `approved_ids` 登録済み項目が混在する状態を含む）が存在する状態, When 日報を生成したとき, Then セクション2へ重複および承認済み項目が除外された上で未解消 `HUMAN-CHECK` の4点セット（論点・選択肢・推奨案・未決定時の影響）が欠落なく出力され、ホスト固有絶対パス・秘密トークン・ハングル文字が 0 件であること。
- [x] **AC-4:** Given 日報コメント欄またはフィードバックテキストに `[RESTACK]`、`[DROP: #xx]`、`[RESOLVE: HC-xx-01]`、および既存の `[APPROVE: ...]` / `[REJECT: ...]` / `[PRIORITY: ...]` が記載された状態（テンプレート例示のHTMLコメント・引用行・インラインコード・プレースホルダ混在を含む）, When `apply_maintainer_feedback()` を実行したとき, Then 例示・プレースホルダは誤検出 0 件で無視され、実指示のみが正確に抽出・反映されること。
- [x] **AC-5:** Given `daemon_state.json` の `local_stack[]` に `needs_review` や複数積上ブランチが存在し、日報に `[APPROVE: HC-xx-01]` / `[RESOLVE: ...]` / `[DROP: #xx]` / `[RESTACK]` が記載された状態, When `execute_master_daemon_cycle()`（またはスタック指示処理）を複数サイクル連続で実行したとき, Then 1回目のサイクルでのみ対象エントリの解消・隔離退避（`escalated_stack_branches` 登録）・後続 Restack が安全に実行されて `processed_stack_directives` へ記録され、2回目以降のサイクルでは同一日報を再スキャンしても重複実行・エラー停止せず冪等性を保つこと。
- [x] **AC-6:** Given PBI-062 の設計図書差分・全行直上平易コメント規則準拠実装・単体/結合/総合テスト・RTM 更新が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then すべてのコマンドが終了コード `0`（ビルドエラー0件・全テスト合格・RTM断絶0件）で合格し、全変更ファイルにホスト絶対パス・PII・ハングル文字が 0 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - 要件定義: `docs/01_requirements/01_requirements_specification.md`（`REQ-FNC-011`, `REQ-FNC-013`, `REQ-FNC-014`, `REQ-NFR-005`）
  - 基本設計: `docs/02_basic_design/02_functional_specification.md`（`FNC-011`, `FNC-013`, `FNC-014`）, `03_external_interface_specification.md`（`EXT-CLI-003`, `EXT-CLI-004`, `EXT-CLI-005` 等）
  - 詳細設計: `docs/03_detail_design/02_internal_interface_specification.md`, `03_program_specification.md`（`MOD-AUT-001` / `MOD-AUT-002` / `PRG-AUT-001` / `PRG-AUT-002` / `PRG-AUT-003` / `PRG-AUT-004`）, `05_file_format_specification.md`（`DAT-FIL-007`）, `06_data_structure_specification.md`（`DAT-TYP-011` / `DAT-TYP-025`）
  - テスト・追跡: `docs/04_test/01_test_specification.md`, `02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
  - 実装・テンプレート対象: `docs/templates/tpl_96_daily_report.md`, `scripts/generate_reports.py`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_daemon.py`, `scripts/autonomous_gui_server.py`
- **DB/外部IF変更の有無:** `docs/templates/tpl_96_daily_report.md` へのローカルスタック一覧セクション・プレースホルダ追加、`apply_maintainer_feedback()` の非同期指示ディレクティブ（`[RESTACK]` / `[DROP: ...]` / `[RESOLVE: ...]`）追加、および `daemon_state.json` への重複実行防止履歴フィールド追加（後方互換維持）。MCP ツール・Marp テーマ・PPTX コンバーターへの影響なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-011` (`REQ-FNC-011-AC08`), `REQ-FNC-013` (`REQ-FNC-013-AC28`), `REQ-FNC-014` (`REQ-FNC-014-AC18`), `REQ-NFR-005`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001` (`PRG-AUT-001` / `PRG-AUT-002` / `PRG-AUT-003`, `FN-AUT-003`, `FN-AUT-004`, `FN-AUT-022`, `FN-AUT-036`, `FN-AUT-039`, `FN-AUT-172`, `FN-AUT-176`, `FN-AUT-177`, `INT-AUT-002`, `INT-AUT-003`, `INT-AUT-011`, `INT-AUT-018`, `INT-AUT-172`, `INT-AUT-176`, `INT-AUT-177`, `DAT-FIL-006-F05`, `DAT-FIL-007-F11`, `DAT-TYP-011-F14`, `DAT-TYP-025-F14`), `MOD-AUT-002` (`PRG-AUT-004`, `FN-AUT-048`, `INT-AUT-046`)
- **追加・更新したテストID:** `TEST-ST-048`, `TEST-ST-049`（`[B1-Req]` 同時追記）、`TEST-IT-035`, `TEST-IT-036`（`[B2-Arch]` 同時追記）、`TEST-UT-042`, `TEST-UT-043`（`[B3-Detail]` 同時追記）
- **Stage B 最終独立品質レビュー（ROLE-QA）:** 2026-12-18 実施、`decision: "PASS"`（`MUST=0件`, `HUMAN-CHECK=0件`, `SHOULD=0件`, `NITS=3件` — `execute_master_daemon_cycle()` の `errors` 単独時即時保存検討、`resolve_stacked_branch_human_checks()` コメント表現差、`git diff --numstat` の `--` 防御検討/テストブロックコメント形式）
- **RTM整合・完了判定:** `verify_rtm.py` PASS（断絶 0 件）・`npm run build` Exit 0・`unittest` 全件合格を確認し `docs/backlog/done/` へ移動完了
