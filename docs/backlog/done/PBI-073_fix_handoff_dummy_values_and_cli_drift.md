---
pbi_id: "PBI-073"
title: "ハンドオフ文書生成の固定ダミー値撤廃・未記入マーカー検証強化とスキル/CLI定義のSSOT統一"
type: "bugfix" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [77]
related_req_ids: ["REQ-FNC-013"]
related_mod_ids: ["MOD-AUT-001"]
related_test_ids: ["TEST-ST-061", "TEST-ST-062", "TEST-IT-049", "TEST-UT-061", "TEST-UT-062", "TEST-UT-063"]
---

# [PBI-073] ハンドオフ文書生成の固定ダミー値撤廃・未記入マーカー検証強化とスキル/CLI定義のSSOT統一

> 関連 GitHub Issue: [#77 - fix: ハンドオフ文書生成時の固定ダミー値注入・検査不整合およびスキル/CLIオプション定義乖離バグ](https://github.com/N-Y-Public/marp-slide-mcp/issues/77)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 自律開発基盤の工程分割リレー方式では、工程をまたいで次の担当作業者へ引き継ぎ書を自動作成・検証して作業を渡します。
- ところが現在、引き継ぎ書の作成元が対象案件の実績データ（要件番号・設計番号・変更行範囲・テスト件数・最終確認結果等）を渡しておらず、作成処理が別案件の固定ダミー値や未実測の合格判定・合格数値を自動で穴埋めしています。
- さらに、引き継ぎ書の自動検査が「未記入」マーカーを検知できないため、誤った別案件の情報が入ったまま検査に合格し、次工程の作業者へ誤った指示が引き継がれます。
- 加えて、開発支援の手順書・スキル定義・テンプレート・運用ルール・検証ツールの間で、存在しないコマンドオプション、廃止済みの報告書項目、既に削除された古いフォルダパス、実在しない設計書名、および旧番号体系の記述が残存しており、正本仕様との食い違いが起きています。

### 作業内容
- 後方互換性よりも、自律開発基盤としての堅牢性・安定性・シンプルさを最優先とする方針のもと、引き継ぎ書作成処理から別案件固定のダミー値、未実測の合格判定・件数、定型完了文言、および未定義項目の無言穴埋めをすべて撤廃します。
- 対象のバックログ項目・変更差分（コミット済み差分を含む）・検証実行結果の実測値から正確な値を抽出して埋め込み、必須の証跡が欠落した場合はフォルダやファイルを作る前に即座にエラーとして遮断します。
- 引き継ぎ書の自動検査に「未記入」マーカーの残存検知を追加し、最終確認後の引き継ぎ書検査に失敗した場合も無言で通過させず確実に異常隔離へ遷移させます。
- 検証ツールの手順書と運用ガイドに残っている存在しないオプション記述を現行仕様に揃え、テスト成績書のサマリー項目・スキル定義・テンプレート・運用ルールに残っている廃止項目・不在パス・不在設計書名・旧番号体系・省略ルールの食い違いを現行の正本仕様へ統一します。
- 影響する既存テスト群および新規テストを実証跡ベースへ整え、自動テストと追跡性一覧を最新化します。

### 未対応時の影響・実害
- 工程分割リレー方式で自律開発を実行すると、対象案件とは無関係な要件・設計・行範囲・合格判定・合格件数が引き継ぎ書に混入し、コンテキストが限られた後続作業者が誤った箇所を参照・修正する品質事故や手戻りが発生します。
- 手順書やスキル定義の記述通りに検証ツールを実行すると即座にオプションエラーで停止し、廃止項目や不在ファイル名の参照によってAIエージェントおよび開発者の判断が混乱します。

### 実施による効果
- 引き継ぎ書に常に実案件の正確な証跡のみが記載され、欠落時はファイル生成前に即座に停止して偽証跡の伝播を構造的に排除できるため、工程分割リレー方式の堅牢性と信頼性が向上します。
- 後方互換のための曖昧な穴埋め分岐を持たないシンプルな構造となり、スキル定義・テンプレート・運用ルール・検証ツールの記述が現行正本と一致して、コマンドエラーや仕様誤認による手戻りを解消できます。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 工程分割リレー方式で自律開発基盤を運用するリポジトリメンテナー（`ROLE-MAINTAINER`）、品質保証担当（`ROLE-QA`）、および各工程担当エージェント
- **〜したい (I want to):** 後方互換の穴埋め分岐を持たず、ハンドオフ文書生成時の固定ダミー値・偽合格値注入と未記入検査漏れを完全に解消するとともに、検証ツール CLI オプション・テスト成績書サマリー項目・スキル・テンプレート・運用ルールの記述を現行正本（SSOT）へ統一したい
- **なぜなら (So that):** 別案件 ID・偽の行範囲・偽の `PASS` 判定・偽の合格件数が後続ワーカーへ引き継がれる偽証跡事故と、存在しないオプションや不在パス・不在ファイル名・旧 ID 体系による実行エラーおよび誤認を構造的に排除するため

## 2. スコープと仕様概要 (What)
> **設計原則（メンテナー指示）**: **後方互換性よりも、自律コーディングハーネスとしての堅牢性・安定性・シンプルさ（Fail-Fast / Fail-Closed / SSOT）を最優先**する。無言フォールバックや別案件固定値の穴埋め分岐は一切維持しない。
> ※ Issue #77 本文の `scripts/autonomous_daemon.py` 行番号（`L7989-L8004`, `L8314-L8331`）は現行コードでは `L8299-8314`, `L8658-8675`, `L9052-9074` に対応し、本文の `validate_handoff_report_file`（`L2289-L2297`）は現行コードでは `L2202-2300`（検査本体 `L2276-2293`）に対応する。

### 2.1 やること (In Scope)
1. **ハンドオフ文書生成時の全ダミー値・偽 `PASS` 値・定型完了文言フォールバックの完全撤廃 (`scripts/autonomous_daemon.py` L2032-2197)**:
   - `generate_stage_handoff_report()` から、以下の無言フォールバック・偽装値・catch-all 穴埋めをすべて撤廃する：
     - **パス・リスト `empty_label`（L2083, L2091/2095/2097/2099）**: `pbi_rel_raw` 既定 `docs/backlog/in_progress/{safe_pbi_id}.md`、`変更対象ファイル記録済み`、`docs/03_detail_design/ 差分確認済み`、`src/ および scripts/ 対象ファイル`、`tests/ 対象テスト`
     - **基本メタ・偽判定・偽件数（L2105, L2107-2108, L2112-2119）**: `STATUS="ready"`, `PBI_TYPE="enhancement"`, `COMMIT_HASH="HEAD"`, `REVIEW_GATE_DECISION="PASS"`, `INDEPENDENT_REVIEW_DECISION="PASS"`, `REVIEW_DECISION="PASS"`, `REVIEW_ATTEMPT="1"`, `MUST_COUNT=0`, `HUMAN_CHECK_COUNT=0`, `SHOULD_COUNT=0`, `NITS_COUNT=0`
     - **固定 ID・固定参照（L2120-2129, L2152, L2154, L2168）**: `APPROVED_DECISIONS="承認済み方針に基づき進行"`, `"REQ-FNC-013"`, `"ADR-013"`, `"MOD-AUT-001"`, `"TEST-UT-034"`, `"該当TEST-ST"` / `"該当TEST-IT"` / `"該当TEST-UT"` / `"該当TRS"`, `BASE_REF="HEAD"`, `B6_RTM_COMMIT_HASH="HEAD"`
     - **固定行範囲（L2130-2142）**: 13 種の `*_LINE_RANGE` に対する `"1-120"`
     - **定型完了文言（L2143-2146, L2171, L2173-2175）**: `REQ_DIFF_SUMMARY`, `ARCH_DIRECTION_NOTES`, `API_BOUNDARY_SUMMARY`, `DETAIL_DESIGN_SUMMARY`, `REWORK_TARGET_STAGE="なし（PASS）"`, `SEVEN_PERSPECTIVE_EVIDENCE_SUMMARY="7観点すべての根拠と実証跡を確認済み"`, `TARGET_REWORK_FILES_AND_LINES="修正不要（PASS）"`, `RELATED_DESIGN_AND_TEST_REFS` 固定パス
     - **未実測の合格・件数・固定設定（L2155-2167）**: `BUILD_EXIT_CODE=0`, `BUILD_ERROR_COUNT=0`, `TEST_COMMANDS` 固定値, `TEST_EXIT_CODE=0`, `PLANNED_COUNT=1`, `EXECUTED_COUNT=1`, `PASSED_COUNT=1`, `FAILED_COUNT=0`, `COVERAGE_RATE="100%"`, `MAX_SELF_DEBUG_RETRIES=3`, `RTM_EXIT_CODE=0`, `RTM_GAPS_COUNT=0`
     - **未知プレースホルダ catch-all（L2184）**: `"該当なし"` フォールバックを廃止し、テンプレート内の未定義 `{{KEY}}` 検知時は `[ERR-VAL-008]` `ValueError` を送出する。
   - **検証先行（ディレクトリ・ファイル非作成 Fail-Fast）**: `handoff_dir.mkdir()`（L2068）をテンプレート読み込み・全必須証跡キー検証・プレースホルダ展開完了後へ移動し、検証失敗時はディレクトリや偽証跡ファイルを一切生成せず `[ERR-VAL-008]` を含む `ValueError` を送出する。
   - **遷移元 `from_stage`（全 7 種）別必須キー契約の明確化**: テンプレート（`tpl_87`〜`tpl_93` および不在時フォールバック `_build_fallback_handoff_template()` L1973-2027）が実際に参照する `{{KEY}}` の集合から、遷移元別の必須証跡キー集合を定数定義する。欠落・`None`・空文字（ただし数値 `0` は有効実測値として受理）はすべて `[ERR-VAL-008]` で拒否する。工程上変更が存在しない正当ケース（例: `B2-Arch` の設計変更なし）のみ、呼び出し元が明示的な実証文字列（例: `"N/A（変更なし）"`）を渡して充足させる。

2. **実証跡抽出ヘルパー整備と呼び出し元 3 箇所からの SSOT 引き渡し (`scripts/autonomous_daemon.py`)**:
   - **Git 実差分抽出**: `_collect_repo_diff_snapshot()`（L6966-6989、`git status --porcelain` のみ）を補完または拡張し、ベース参照〜`HEAD` のコミット済み差分と未コミット差分の双方から、実コミットハッシュ（`git rev-parse --short HEAD`）・変更ファイル一覧・対象ドキュメント（要件/方式/詳細/テスト仕様/成績書/RTM）の実変更行範囲（`git diff --unified=0` ベース）を抽出する。
   - **DoD 実測値抽出**: `run_configured_dod_commands()`（L5161-5166）が `(bool, str)` のみ返す既存ギャップを解消するため、構造化結果（コマンド別終了コード、ビルドエラー数、`unittest` 出力から解析した総数・合格数・不合格数、`verify_rtm.py` 出力から解析した断絶件数）を返却する共通関数（または拡張辞書）を整備し、後段ハンドオフ生成へ実測値を渡す。
   - **PBI・レビュー証跡抽出**: 対象 PBI の Frontmatter / 本文から `pbi_type`, `status`, `related_req_ids`, `related_mod_ids`, `related_test_ids`、レビュー結果から判定・試行回数・4 区分件数・7 観点根拠要約・`HUMAN-CHECK` 4 点セット・差し戻し先を抽出する。
   - **呼び出し元 3 箇所すべて（L8299-8314, L8658-8675, L9052-9074）への実証跡引き渡し**:
     1. `A-Plan` → `B1-Req` (`01_a_plan_to_b1.md`)
     2. `B1-Req`〜`B5-Test` → 次工程 (`02_b1_to_b2.md`〜`06_b5_to_b6.md`)
     3. `Stage-B-Review` → 完了/人間確認/差し戻し先 (`07_b6_review_report.md`)
   - **`Stage-B-Review` 検証失敗時の単一確定挙動（L9083 付近）**: `hf07_val.get("decision") != "PASS"` の場合、無言スキップや不完全な差し戻し採用を行わず、**即座に違反内容ログを記録し `current_handoff_path = None` へクリアした上で `STAGE_B_SPLIT_FAILED_SKIPPED` 隔離ステータスへ遷移して終了する**。
   - **`_build_fallback_handoff_template()`（L1973-2027）の同期**: `tpl_87`〜`tpl_93` のプレースホルダ定義変更と同時に整合させ、フォールバック経路でも矛盾が出ないようにする。

3. **ハンドオフ文書プレースホルダ検証の強化 (`scripts/autonomous_daemon.py` L2202-2300)**:
   - `scripts/autonomous_daemon.py` L106-113 は既に `scripts/generate_reports.py` を片方向インポート済み（`generate_reports.py` L36-40 は `autonomous_daemon` を参照していないため循環インポートは存在しない）。既存のインポート文へ `UNFILLED_MARKER_TOKEN`（`"【未記入】"`, `generate_reports.py` L47）を直接追加する。
   - `validate_handoff_report_file()` に `UNFILLED_MARKER_TOKEN`（`"【未記入】"`）の残存検査を追加し、検知時は `[ERR-VAL-008]` を含む `violations` とともに `decision == "FAIL"` を返す。

4. **スキル・ドキュメント・テンプレート・検証ツール CLI 定義の SSOT 統一**:
   - **`verify_rtm.py --mode templates` の乖離解消**:
     - 現行 `verify_rtm.py` L1103/L1143-1196 は `all`（正本 RTM＋PBI＋コードタグ＋構文＋Antigravity 構成＋解説章検査）/ `docs`（正本 RTM＋構文検査のみ）/ `code` / `custom` の 4 モードであり、`docs/templates/` 専用モードは存在しない。
     - `.agents/skills/ipa-traceability-validator/SKILL.md` L83 および `IPA_FRAMEWORK_SETUP.md` L109 の `--mode templates` を、下記 `HC-77-01` の方針に従い現行有効モードと正確な説明へ統一する。
   - **テスト成績書サマリー項目の統一（正本 4 行基準）**:
     - 正本 `docs/templates/tpl_02_test_report.md` および `docs/04_test/02_test_report.md` のサマリー表 4 指標（`総テストケース数`, `合格件数`, `不合格件数`, `トレーサビリティ断絶件数`）へ、以下の現行記述（廃止項目: `消化率`, `スキップ`, `実行時間`, `不具合密度`）を統一する：
       - `.agents/skills/ipa-qa-engineer/SKILL.md` L108
       - `.agents/skills/ipa-pbi-orchestrator/SKILL.md` L176
       - `.agents/rules/ipa-process-gate.md` L113（実測 23,286 / 24,000 bytes・残余裕 714 bytes を厳守）
       - `docs/templates/tpl_91_handoff_b4_to_b5.md` L52
       - `docs/templates/tpl_92_handoff_b5_to_b6.md` L23（`{{COVERAGE_RATE}}` 撤去または実測数値化・二重 `%` 解消。`HC-77-02` 参照）
       - `IPA_FRAMEWORK_SETUP.md` L20
   - **不在パス `docs/legacy/`・不在設計書名・旧テンプレート名・旧 ID 体系・`bugfix` 省略表記の整理**:
     - `AGENTS.md` L122, L124, L130, L155 および `GEMINI.md` L122, L124, L130, L155（実測各 23,001 bytes・完全バイト一致を維持）:
       - `docs/legacy/templates/05_software_design.md` → `docs/templates/tpl_01_software_structure_design.md` 等現行正本
       - `tpl_01_system_architecture_design.md` → 実在正本 `tpl_01_system_architecture.md`
       - `REQ-F-xxx` → `REQ-FNC-xxx`
       - `bugfix` 時「方式設計等はスキップ可」→ `ipa-process-gate.md` 準拠（双方不要時のみ `[B2-Arch]chore: N/A {理由}` 空コミット）
     - `.agents/skills/ipa-requirements-analyst/SKILL.md` L4, L23, L37-40, L60, L110（`docs/legacy/templates/...`、`REQ-F-xxx`、`Q-ID` → 現行正本・`REQ-FNC-xxx`・`ASM-NNN`）
     - `.agents/skills/ipa-system-architect/SKILL.md` L23, L33, L39, L51, L71（不在 `01_system_architecture_design.md` / `tpl_01_system_architecture_design.md`、`REQ-F-*`、`bugfix` スキップ可表記 → 現行正本）
     - `.agents/skills/ipa-detail-designer/SKILL.md` L81（`MOD-001` → `MOD-XXX-001` 例示）
     - `.agents/skills/ipa-qa-engineer/SKILL.md` L47, L68（不在 `01_system_architecture_design.md`、`REQ-F-*` → 現行正本）
     - `.agents/skills/ipa-traceability-validator/SKILL.md` L44（不在 `01_system_architecture_design.md` → 現行正本 `01_system_architecture.md`）
     - `.agents/skills/ipa-pbi-orchestrator/SKILL.md` L39（`bugfix` 時「方式設計等はスキップ可」表記 → 現行規約）
     - `IPA_FRAMEWORK_SETUP.md` L18, L19, L71-77, L91-95, L142（`【仮定: Q-xxx】`、旧テンプレートファイル名 `01_business_requirements.md`〜`99_traceability_matrix.md`、`REQ-F-xxx`、`bugfix` スキップ可表記 → 現行正本。L236 の導入当時エビデンスの扱いは `HC-77-03` 参照）

5. **影響する既存テスト 11 ファイル（54 箇所）への追従と新規テスト追加**:
   - `execute_master_daemon_cycle()` を呼び出す既存テスト 11 ファイル（`test_autonomous_dev_system.py`: 12, `test_autonomous_ops_gui.py`: 7, `test_hybrid_split_stage_workflow.py`: 6, `test_local_stacked_branch.py`: 6, `test_stage_b_final_review_gate.py`: 5, `test_daily_report_local_stack.py`: 4, `test_gui_concurrency_single_config_source.py`: 4, `test_independent_review_gate.py`: 4, `test_human_check_escalation_ssot.py`: 3, `test_preserve_stage_agents_on_gui_daemon_start.py`: 2, `test_publish_and_restack.py`: 1）を点検し、`split` モードの新 Fail-Fast 契約に合わせて必要なテストフィクスチャ（実 Git 初期化・実測 DoD 応答等）を追従更新する（`HC-77-04` 参照）。
   - 特に `tests/test_hybrid_split_stage_workflow.py` の `_prepare_test_repo()`（L58-111）、L282-347、および `TEST-ST-043`（L817-878）を追従対象へ含める。
   - ダミー値非注入・ディレクトリ先行非作成・`[ERR-VAL-008]` 送出・`【未記入】` 残存 `FAIL`・`Stage-B-Review` 不合格隔離・実 Git/DoD 抽出・CLI オプション一致・ドキュメント整合（`AGENTS.md` / `GEMINI.md` バイト一致、`ipa-process-gate.md` 24KB 上限維持含む）を検証する自動テストを追加する。

### 2.2 やらないこと (Out of Scope)
- `scripts/generate_reports.py` の `UNFILLED_MARKER_TOKEN` 定義そのものや日報・週報の未記入運用仕様の変更。
- `docs/templates/tpl_02_test_report.md` および `docs/04_test/02_test_report.md` のサマリー表 4 行構造そのものの変更（正本として維持する）。
- `docs/backlog/todo/` の他 PBI（`PBI-001_sample.md`, `PBI-057`, `PBI-069`, `PBI-071`）の対応。
- 過去の完了済み PBI（`docs/backlog/done/`）や過去改版履歴の遡及書き換え。
- Marp MCP サーバー本体（`src/`）・テーマ（`themes/`）・PPTX 変換（`pptx_converter/`）への変更。
- `verify_rtm.py` の既存有効モード（`all`, `docs`, `code`, `custom`）の互換性破壊。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `generate_stage_handoff_report()` に対して対象遷移元 `from_stage` の必須証跡キー（固定ダミー値・偽 `PASS`・固定行範囲・未実測件数・未知プレースホルダに該当する全キーを含む）が未指定・空文字・`None` で渡される, When `generate_stage_handoff_report()` を実行する, Then `"REQ-FNC-013"` / `"ADR-013"` / `"MOD-AUT-001"` / `"TEST-UT-034"` / `"1-120"` / `"HEAD"` / `"PASS"` / `"該当なし"` や未実測の `0` / `1` / `"100%"` が一切注入されず、`[ERR-VAL-008]` を含む `ValueError` が送出され、対象ハンドオフディレクトリおよびファイルが新規作成されない。
- [x] **AC-2:** Given `split` モードの `execute_master_daemon_cycle()` が `.git` を持つリポジトリ上で実 PBI・実 Git 差分（コミット済み含む）・実測 DoD 結果を用いて `A-Plan`→`B1-Req`→`B2-Arch`→`B3-Detail`→`B4-Impl`→`B5-Test`→`B6-RTM`→`Stage-B-Review` を実行する, When 各遷移のハンドオフ文書（`01_a_plan_to_b1.md`〜`07_b6_review_report.md`）が生成される, Then 全文書に対象 PBI 由来の実 ID・実コミットハッシュ・実変更ファイル・実変更行範囲・実テスト件数が記載され、別案件固定値が含まれず、`validate_handoff_report_file()` が `decision == "PASS"` を返す。
- [x] **AC-3:** Given `validate_handoff_report_file()` に `"【未記入】"`（`UNFILLED_MARKER_TOKEN`）を含むハンドオフ文書、または `{{...}}` / `【TBD】` / `\bTBD\b` を含むハンドオフ文書が渡される, When `validate_handoff_report_file()` を実行する, Then `decision == "FAIL"` が返却され、`violations` に `[ERR-VAL-008]` を含む未記入・未決定マーカー違反メッセージが含まれる。
- [x] **AC-4:** Given `Stage-B-Review` 終了時に生成された `07_b6_review_report.md` の検証結果が `FAIL` となる, When `execute_master_daemon_cycle()` が後続処理を実行する, Then 違反内容が記録され、`current_handoff_path` がクリアされた上で、`STAGE_B_SPLIT_FAILED_SKIPPED` 隔離ステータスへ遷移して終了する（無言スキップおよび不完全差し戻し採用が `0` 件）。
- [x] **AC-5:** Given `.agents/skills/ipa-traceability-validator/SKILL.md` および `IPA_FRAMEWORK_SETUP.md` に記載された `verify_rtm.py` 実行例コマンドを抽出する, When 各 `--mode` 指定値を `verify_rtm.py` L1103 の有効選択肢（`all`, `docs`, `code`, `custom`）および Docker コンテナ内実行で検証する, Then `--mode templates` の残存件数が `0` 件であり、`--mode` 説明が L1143-1196 の実挙動と一致し、記載コマンドがすべて終了コード `2`（argparse エラー）なしで受理される。
- [x] **AC-6:** Given `AGENTS.md`, `GEMINI.md`, `.agents/rules/ipa-process-gate.md`, `.agents/skills/*/SKILL.md`, `docs/templates/tpl_91_handoff_b4_to_b5.md`, `docs/templates/tpl_92_handoff_b5_to_b6.md`, `IPA_FRAMEWORK_SETUP.md` を検査する, When 正本定義との整合チェックを実行する, Then (a) `AGENTS.md` と `GEMINI.md` が完全バイト一致し、`.agents/rules/ipa-process-gate.md` が `24,000` バイト以内である、(b) 現行仕様箇所において `docs/legacy/` および不在設計書名（`01_system_architecture_design.md` / `tpl_01_system_architecture_design.md`）の残存件数が `0` 件である、(c) テスト成績書サマリー表の項目定義としての廃止語（`スキップ` / `実行時間` / `不具合密度` / 廃止された `消化率` 要求）の残存件数が `0` 件である（ただし「失敗テストのスキップ禁止」「無断スキップ禁止」等の禁止規約文脈は除外）、(d) 現行仕様・手順・一覧箇所において `REQ-F-xxx` / `REQ-F-*` / `MOD-001` / `Q-ID` / `Q-xxx` / 旧テンプレート名（`01_business_requirements.md`〜`99_traceability_matrix.md`）の残存件数が `0` 件である。
- [x] **AC-7:** Given Stage B 実装完了後に Docker コンテナ内でビルド・全自動テスト（追従済みの既存 11 ファイル含む）・トレーサビリティ検証を実行する, When `npm run build`, `python3 -m unittest discover -s tests -p "test_*.py"`, および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行する, Then 3 コマンドすべてが終了コード `0` で合格する。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-013`, `MOD-AUT-001`（`scripts/autonomous_daemon.py`）, `docs/03_detail_design/03_program_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
- **対象テンプレート・ルール・スキル:**
  - `AGENTS.md`, `GEMINI.md`, `IPA_FRAMEWORK_SETUP.md`
  - `.agents/rules/ipa-process-gate.md`
  - `.agents/skills/ipa-traceability-validator/SKILL.md`
  - `.agents/skills/ipa-qa-engineer/SKILL.md`
  - `.agents/skills/ipa-pbi-orchestrator/SKILL.md`
  - `.agents/skills/ipa-requirements-analyst/SKILL.md`
  - `.agents/skills/ipa-system-architect/SKILL.md`
  - `.agents/skills/ipa-detail-designer/SKILL.md`
  - `docs/templates/tpl_91_handoff_b4_to_b5.md`, `docs/templates/tpl_92_handoff_b5_to_b6.md`
- **影響し得る既存テスト（11 ファイル・54 箇所）:**
  - `tests/test_autonomous_dev_system.py`（12）, `tests/test_autonomous_ops_gui.py`（7）, `tests/test_hybrid_split_stage_workflow.py`（6）, `tests/test_local_stacked_branch.py`（6）, `tests/test_stage_b_final_review_gate.py`（5）, `tests/test_daily_report_local_stack.py`（4）, `tests/test_gui_concurrency_single_config_source.py`（4）, `tests/test_independent_review_gate.py`（4）, `tests/test_human_check_escalation_ssot.py`（3）, `tests/test_preserve_stage_agents_on_gui_daemon_start.py`（2）, `tests/test_publish_and_restack.py`（1）
- **DB/外部IF変更の有無:** DB 変更なし。`generate_stage_handoff_report()`（必須証跡欠落時 `[ERR-VAL-008]` `ValueError`・検証前 `mkdir` 廃止）および `validate_handoff_report_file()`（`UNFILLED_MARKER_TOKEN` 検査追加）の契約が厳格化される。
- **人間に確認してほしい事項（`HUMAN-CHECK` 4 点セット・承認済み）:**

| 管理ID | ① 論点 | ② 選択肢 | ③ AI推奨案と理由 | ④ 未決定時の影響 | 承認結果 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`HC-77-01`** | `verify_rtm.py --mode templates`（`ipa-traceability-validator/SKILL.md` L83, `IPA_FRAMEWORK_SETUP.md` L109）の解消方針 | **案A:** ドキュメント側を現行有効モード（`--mode docs`＝正本設計図書 RTM＋構文検査のみ、`--mode all`＝PBI・テンプレート解説章含む全体検査）のコマンドと正確な説明へ修正する<br>**案B:** `verify_rtm.py` に `docs/templates/` 専用検査モード `--mode templates` を新規実装する | **案A推奨。** 堅牢性・シンプルさ優先の方針に合致し、余計な新規モード分岐を増やさずに実挙動（`L1143-1196`）へ SSOT 統一できる。 | 手順書記載のコマンドが `argparse` エラー（exit code 2）で失敗し続け、AC-5 の実装・テスト方針が確定しない。 | **案A承認済** |
| **`HC-77-02`** | `tpl_92_handoff_b5_to_b6.md` L23 の `消化率 {{COVERAGE_RATE}}%` の扱い | **案A:** `消化率 {{COVERAGE_RATE}}%` を撤去し、正本 4 指標（総テストケース数・合格件数・不合格件数・トレーサビリティ断絶件数）へ完全統一する<br>**案B:** 消化率表示のみ残し、実測計算値（`%` なし数値）を渡して二重 `%%` のみ解消する | **案A推奨。** 正本 `tpl_02_test_report.md` と同一指標への SSOT 完全統一となり、未定義指標と `100%%` 表示バグを同時に根絶できる。 | `tpl_92` と `generate_stage_handoff_report()` の必須キー契約が確定せず、AC-1/AC-6 の検証条件が揺らぐ。 | **案A承認済** |
| **`HC-77-03`** | `IPA_FRAMEWORK_SETUP.md` L236 の導入当時エビデンス（旧 ID `REQ-F-001`〜`003`, `MOD-001`〜`003` を含む）の扱い | **案A:** 「導入当時の歴史的実行記録」である旨の注記を付してそのまま保全し、現行一覧・手順・コマンド部のみ正本化する<br>**案B:** 現行の `verify_rtm.py` 実行結果・現行 ID 体系で L236 を上書き更新する | **案A推奨。** 過去実行証跡の改ざん防止と、現行仕様の誤認防止を両立できる。 | AC-6 の検査対象範囲（L236 を除外するか検査対象に含めるか）が曖昧になり、テスト判定が定まらない。 | **案A承認済** |
| **`HC-77-04`** | `.git` 非存在一時リポジトリ・`--simulate-workers`・モック `dod_checker` 注入時のハンドオフ証跡契約 | **案A:** 特例フォールバック分岐を一切作らず、既存テスト群側を実 Git 初期化＋明示的な実測値供給へ整え、本番・テスト共通で単一 Fail-Fast 契約へ一本化する<br>**案B:** `--simulate-workers` / テスト注入時のみ明示文字列（例: `N/A (simulate)`）でハンドオフ生成を通過させる分岐を残す | **案A推奨。** メンテナー指示「後方互換性よりも堅牢性・安定性・シンプルさ優先」に完全合致し、本番経路とテスト経路の乖離（すり抜け温床）を根絶できる。 | 既存 11 テストファイルの追従方針および `generate_stage_handoff_report()` の分岐構造が確定せず、AC-2 の設計が定まらない。 | **案A承認済** |

- **曖昧さ4分類整理結果:**
  - 【未定義】: 遷移元 `from_stage`（全 7 種）別必須キー集合、`Stage-B-Review` 検証失敗時挙動、Git コミット済み差分と DoD 実測値の取得元 → §2.1 #1〜#2 で単一仕様として解消。
  - 【多義】: `IPA_FRAMEWORK_SETUP.md` L236 の歴史記録の扱い、および「スキップ」語の禁止規約文脈との区別 → `HC-77-03` 分離と `AC-6 (c)` 対象限定で解消。
  - 【暗黙】: 既存 11 テストファイル（54 箇所）における `.git` 非存在・`--simulate-workers` 前提 → 影響範囲列挙と `HC-77-04` で解消。
  - 【矛盾】: `tpl_92` L23（`{{COVERAGE_RATE}}%`）と `autonomous_daemon.py` L2163（`"100%"`）の二重 `%`、不在ファイル名 `01_system_architecture_design.md`、旧行番号ズレ → 実ファイル実態へ補正し `HC-77-02` で解消方針を確認。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-013-AC37`
- **追加・更新した設計書/モジュールID:** `MOD-AUT-001`, `PRG-AUT-003`, `FN-AUT-163`, `FN-AUT-164`, `FN-AUT-209`, `FN-AUT-210`, `FN-AUT-211`, `INT-AUT-209`, `INT-AUT-210`, `INT-AUT-211`
- **追加・更新したテストID:** `TEST-ST-061`, `TEST-ST-062`, `TEST-IT-049`, `TEST-UT-061`, `TEST-UT-062`, `TEST-UT-063`
