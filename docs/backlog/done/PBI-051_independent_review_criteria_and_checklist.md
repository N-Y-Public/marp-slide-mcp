---
pbi_id: "PBI-051"
title: "独立レビュー判定基準（MUST/HUMAN-CHECK/SHOULD/NITS）の明確化と多観点チェックリスト標準化"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [56]
related_req_ids: ["REQ-FNC-009", "REQ-FNC-011", "REQ-FNC-013", "REQ-NFR-008"]
related_mod_ids: ["MOD-SKL-001", "MOD-AUT-001"]
related_test_ids: ["TEST-UT-028", "TEST-IT-024", "TEST-ST-036"]
---

# [PBI-051] 独立レビュー判定基準（MUST/HUMAN-CHECK/SHOULD/NITS）の明確化と多観点チェックリスト標準化

> 関連 GitHub Issue: [#56 - feat: 独立レビュー判定基準（MUST/HUMAN-CHECK/SHOULD/NITS）の明確化と多観点チェックリスト標準化](https://github.com/N-Y-Public/marp-slide-mcp/issues/56)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する。

### 背景
現在、開発作業の事前計画や成果物に対して独立した別視点の品質審査を実施しているものの、指摘の重み付け基準や境界条件が十分に明文化されていない。そのため、本来は着手や完了を止めるべき重大な抜け漏れや矛盾が、軽微な改善提案へ甘く分類されて通過してしまう懸念がある。また、審査結果の中に「人が方針を判断すべき確認事項」専用の整理欄がなく、自動開発の事前審査も形式面の確認にとどまっている。

### 作業内容
Issue #56 および PBI-051 に基づき、独立審査の指摘区分を4段階（着手を止める重大欠陥、人による判断が必要な確認事項、後続対応が必須の改善提案、任意の軽微な体裁指摘）へ厳格に定義し直す。併せて、審査時に確認すべき多観点の点検表と確認根拠の記入様式を共通ひな型として新設し、定時自動開発の事前審査においても形式点検に加えて内容面を深掘りする独立審査を併用し、人による判断が必要な事項を日報へ自動掲載する仕組みを整備する。

### 未対応時の影響・実害
重大な仕様矛盾や異常系考慮の漏れを見逃したまま実装が進むと、既存機能の破壊や後工程での大きな手戻りが発生する。さらに、担当者が審査結果のどこを見て意思決定すべきか一目で分からず、改善提案が記録されないまま放置されるリスクも継続する。

### 実施による効果
重大欠陥の甘い通過を構造的に防ぎ、人が確認すべき論点・選択肢・推奨案・未決定時の影響を専用の4点セットで明示できるため、承認判断の速度と品質保証の確実性を同時に高められる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** リポジトリメンテナー（`ROLE-MAINTAINER`）、および手動開発・24H365D自律開発で独立レビューを実施するAIレビュアーエージェント（`ROLE-ARCH` / `ROLE-QA`）
- **〜したい (I want to):**
  1. 独立レビュー指摘の4区分（`MUST` / `HUMAN-CHECK` / `SHOULD` / `NITS`）の判定基準・禁止事項・後続アクションをルールおよびスキルへ厳格に定義したい。
  2. Stage A→B（6観点）および Stage B 最終レビュー（7観点）の多観点チェックリストと「確認根拠（参照ファイル・箇所）＋判定」の表形式出力を標準テンプレート（`docs/templates/tpl_94_independent_review.md`）として整備したい。
  3. 24H365D自律開発デーモン（`scripts/autonomous_daemon.py` / `scripts/autonomous_config.json`）の Stage A→B 審査において、既存の静的構文チェック（`review-gate`）に加えて独立AIレビュアーセッション（`ROLE-ARCH`）を併用し、`MUST` 時差し戻し・`HUMAN-CHECK` 時 `ESCALATE` 遷移および日報セクション2への自動計上を実現したい。
- **なぜなら (So that):**
  - 現状の `.agents/rules/ipa-process-gate.md` では `Must` / `Should` / `Nits` の境界条件が未定義であるため、`MUST` に該当すべき重大欠陥や矛盾が `Should` や `Nits` へ甘く丸め込まれる問題を防ぐため。
  - `SHOULD`（放置禁止）と `NITS`（完全任意）の後続アクションを明確化し、メンテナーの対応判断負荷を下げるため。
  - 独立レビュアーの出力から「人間に確認してほしい事項（`HUMAN-CHECK`）」を専用形式で切り出し、手動確認時・24H365D日報エスカレーション時の意思決定ポイントを一目で把握可能にするため。
  - 24H365Dデーモンの Stage A→B 審査が静的正規表現チェックのみに留まっている課題を解消し、仕様深掘りレビューによる品質ゲートを実現するため。

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
- **1. レビュー指摘4区分の厳格定義とルール・スキル明文化:**
  - 更新対象: `.agents/rules/ipa-process-gate.md`（24,000バイト上限を厳守）、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/ipa-qa-engineer/SKILL.md`、および整合同期対象として `AGENTS.md` / `GEMINI.md` / `IPA_FRAMEWORK_SETUP.md`。
  - 旧表記統一: `.agents/rules/ipa-process-gate.md` 内の既存 `Must` / `Should` / `Nits` 表記を、新定義の `MUST` / `HUMAN-CHECK` / `SHOULD` / `NITS` 体系へ統一する。
  - **`MUST`（ブロッカー）**:
    - 要件・Issue記載事項の抜け漏れ、既存仕様・コードとの矛盾、異常系・境界値・エラー受け皿の欠落、セキュリティ/PII/絶対パス/破壊的変更リスク、規約・ビルド・テスト・RTM違反、実装不能な曖昧さ残存を該当対象と定義する。
    - 該当項目の `SHOULD` / `NITS` への格下げを禁止し、1件でも存在する場合は無条件で `REJECT`（不合格）とする。
  - **`HUMAN-CHECK`（人間に確認してほしい事項・新設）**:
    - 欠陥ではないがAI独断で決定すべきでない設計トレードオフ、仕様解釈、UX/運用方針、スコープ境界、仮定 `ASM-NNN` の採否を該当対象と定義する。
    - 必ず「①論点 ②選択肢 ③AI推奨案と理由 ④未決定時の影響」の4点セットで出力することを必須化する。
    - 手動開発モード時は人間確認を必須（承認まで Stage B 移行禁止）とし、24H365Dデーモンモード時は `ESCALATE` 遷移のうえ日報（`docs/templates/tpl_96_daily_report.md` セクション2）へ自動計上する。
  - **`SHOULD`（推奨改善・放置禁止）**:
    - 今回のACは満たすが保守性・拡張性・将来リスク上改善すべき点を該当対象と定義する。
    - 「今回対応」または「新規PBI（`docs/backlog/todo/`）/ Issue としてバックログへ切り出し」の二択を必須化し、記録なき見送り（放置）を禁止する。
  - **`NITS`（軽微・完全任意）**:
    - 実害のない微細な表現・体裁・好みレベルを該当対象と定義し、対応不要・バックログ起票不要と明記する。

- **2. 多観点レビューチェックリストおよび正本出力テンプレートの新設:**
  - 新設テンプレート: `docs/templates/tpl_94_independent_review.md`（`tpl_95`〜`tpl_98` と同系の運用成果物テンプレート形式とし、`doc_standard` キーは付与せず `verify_doc_syntax.py` による設計図書構文検査の対象外とする。併せて `tests/test_verify_doc_syntax.py` のテンプレート総数を `23` から `24` へ追従更新する）。
  - **Stage A→B 向け6観点**:
    1. 元Issue網羅性（課題・提案仕様・制約の漏れ有無）
    2. 既存コードベース実態整合性（ファイル・関数・テスト・設計書との矛盾有無）
    3. 境界値・異常系定義（上限/下限・エラー時挙動・未定義エラー受け皿の明記）
    4. セキュリティ・規約適合（Q-09 PII/絶対パス/パストラバーサル、ブランチ命名規約、`ipa-process-gate.md` の24,000バイト上限、`AGENTS.md`/`GEMINI.md` 完全一致）
    5. 曖昧さ4分類排除と `HUMAN-CHECK` 切り出し妥当性（【未定義】【多義】【暗黙】【矛盾】、禁止曖昧語、`ASM-NNN` 妥当性）
    6. ACの機械的テスト可能性（Given-When-Then形式と観測可能事実・数値基準の充足）
  - **Stage B 最終レビュー向け7観点**（手動開発モードの Phase 5/6 完了時および `ipa-qa-engineer` 第三者品質監査時に適用）:
    1. PBI・要件・AC完全充足性
    2. 設計書差分・記述規約整合性（`DOC-GOV-003` / `DOC-GOV-004`）
    3. 実装・コーディング規約準拠（全行直上平易コメント規則・`@spec`/`@test` タグ）
    4. 境界値・エラー空間閉鎖・回帰影響（7大観点・既存機能非破壊）
    5. セキュリティ・PII・絶対パス非混入（Q-09）
    6. DoD実測エビデンス完全性（`npm run build`, `unittest`, `verify_rtm.py` 全件数値検証）
    7. `SHOULD`/`NITS` 後続アクション完了・未解決 `HUMAN-CHECK`/`ASM-NNN` 残存ゼロ確認
  - 全観点で「**確認根拠（参照ファイル・箇所）＋判定**」の表形式記入を必須化し、確認根拠なしで「問題なし」と一言通過させることを禁止する。
  - 4区分指摘サマリー（`MUST` / `HUMAN-CHECK` / `SHOULD` / `NITS`）および総合判定（`PASS` / `REJECT` / `ESCALATE`）の標準出力形式を定義する。

- **3. 24H365Dデーモンの Stage A→B 審査への独立AIレビュアー併用対応:**
  - 更新対象: `scripts/autonomous_config.json`, `scripts/autonomous_daemon.py`, `scripts/autonomous_dev_loop.py`, `scripts/generate_reports.py`, `docs/02_basic_design/03_external_interface_specification.md`
  - **設定・プロバイダ同期（`autonomous_config.json`, `get_default_agent_providers()`, `load_autonomous_config()`）**:
    - `multi_agent_gate`（`autonomous_config.json` および `load_autonomous_config()` フォールバック辞書の双方）へ `enable_ai_stage_a_review: true` を追加する。
    - 組み込み4プロバイダ（`antigravity`, `claude-code`, `github-copilot`, `local-llm`）の `worker_commands` へ、既存の `review_gate` を後方互換で維持したまま独立AIレビュアー用コマンドテンプレート `review_ai` を追加同期する。
    - **Q-09 シェルインジェクション対策**: `review_ai` コマンドテンプレートには外部GitHub由来の未信頼文字列 `{issue_title}` を埋め込まず、境界検証済み `{pbi_path}`・整数 `{issue_number}`・`{pbi_id}`・`{reviewer_role}` のみを渡す（自己承認誤認を防ぐため `{drafter_role}` も独立表示と整合させる）。
  - **構造化レビュー結果パーサーおよびゲート統合（`autonomous_dev_loop.py` / `autonomous_daemon.py`）**:
    - 新規エラーコード `ERR-VAL-008`（AI独立レビュー出力不正・根拠欠落・解析失敗エラー）を定義する（既存の `ERR-VAL-005`・`ERR-VAL-006`・`ERR-VAL-007` と衝突させない）。
    - AIレビュアー出力の解析関数 `parse_independent_review_output(raw_text: str)` を新設する。出力内の ```json ... ``` ブロック（または生JSON）を優先解析し、必須キー（`decision`: `"PASS"|"REJECT"|"ESCALATE"`, `checklist`: 観点 `1..6` の配列で各要素に `perspective_id`, `evidence`, `judgment`, `must_items`, `human_check_items`, `should_items`, `nits_items`）を検証する。
    - **一言通過の機械的拒否**: `checklist` が観点 `1..6` を満たさない場合、またはいずれかの `evidence` が空もしくは定型句（`問題なし`, `異常なし`, `OK`, `LGTM`, `確認済み`, `-`, `N/A`）のみで具体的なファイルパス・行番号・記号参照を含まない場合、および `human_check_items` に4点セット（`topic`, `options`, `recommendation`, `impact_if_undecided`）のいずれかが欠落している場合、またはJSON解析不能時は、すべてフェイルクローズで `decision="REJECT"`（`[ERR-VAL-008]`）とする。
    - **Stage A→B ゲート実行順序と異常系・リトライ引継**:
      1. 静的機械検査 `evaluate_stage_a_to_b_gate()` を実行し、`REJECT`（`ERR-VAL-005` 含む）または `ESCALATE`（未承認 `ASM-NNN`）の場合は直ちに確定する。
      2. 静的検査が `PASS` かつ `enable_ai_stage_a_review == True` の場合、独立セッション（`reviewer_role`、`execute_stateless_worker_stage(stage_name="review_ai", ...)`）でAIレビューを実行し、`worker_history` へ `stage="review_ai"`, `agent_role=reviewer_role`, `session_destroyed=True` を記録する。
      3. `review_ai` 実行時に `cli_missing=True` または `returncode=127` の場合はリトライせず即中断し `CLI_AGENT_MISSING_SKIPPED`（`escalated_issues` 隔離）へ遷移する。その他の非ゼロ終了コード時は `[ERR-VAL-008]` 違反の `REJECT` として `max_stage_a_retry` 内のリトライ対象とする。
      4. `must_items` が1件以上または解析エラーにより `REJECT` となり `attempt < max_stage_a_retry` で再起票する場合、前回の `violations` / `must_items` 要約を `issue_info["review_feedback"]` へ格納して次回の `stage_a` 指示へ引き渡す（上限到達時は `GATE_REJECTED_SKIPPED`）。
      5. `must_items` が0件かつ `human_check_items` が1件以上の場合は `decision="ESCALATE"` として `escalated_issues` へ追加し、`daemon_state.json` へ構造化保存する。
  - **`HUMAN-CHECK` 状態スキーマと日報セクション2自動計上（`autonomous_daemon.py`, `generate_reports.py`）**:
    - `daemon_state.json` および `normalize_daemon_state()` へ `human_check_items`（要素: `id` [`HC-{issue_number}-{seq:02d}`], `issue_number`, `pbi_id`, `topic`, `options`, `recommendation`, `impact_if_undecided`, `status` [`"pending"|"approved"|"rejected"`]）を追加する。
    - `generate_daily_and_weekly_reports()` は任意引数 `state_dict: Optional[Dict[str, Any]] = None` を受け取り（省略時かつ `custom_context` に `escalation_rows` 未指定時は `daemon.state_file_path` を `resolve_configured_repo_path()` 経由で安全読込し、不在時は空状態フォールバック）、`check_and_emit_scheduled_reports()` からは `state_dict=norm_state` を渡す。
    - 日報セクション2（6列: `| 管理ID | 対象Issue / PBI | 種別 | 内容・背景 | AI推奨案 | 状態 |`）へ `status == "pending"` の `human_check_items` を自動出力し、`状態` 列に `"要判断（承認待ち）"` を出力して `autonomous_gui_server.py` の要判断検知と整合させる。
  - **既存テスト互換性と本番フェイルクローズの両立**:
    - 本番（`allow_builtin_fallback=False` かつ `worker_runner is None`）で `enable_ai_stage_a_review=True` の場合、`worker_commands` に `review_ai` が解決され、必須実行される（フェイルクローズ）。既存テストのうち `cfg["daemon"]["worker_commands"]` を `stage_a` / `stage_b` のみに手動上書きするテストケース（`tests/test_autonomous_dev_system.py`）は `enable_ai_stage_a_review: false` またはモック `review_ai` を付与して追従更新する。
    - テスト用注入コールバック互換として、`execute_master_daemon_cycle()` へ任意引数 `ai_review_runner` を追加し、`worker_runner` のみ注入され `ai_review_runner` が `None` のレガシーテストでは `review_ai` で `worker_runner` を呼び出さず互換動作を維持する（`allow_builtin_fallback=True` 時はシミュレーション `PASS` を返す）。

### 2.2 やらないこと (Out of Scope)
- 既存の `evaluate_stage_a_to_b_gate()` が実施する静的YAML Frontmatter・必須見出し・`## 0. 解説` 検査・GWT・Q-09・`ERR-VAL-005` 検証の削除や緩和。
- 既存の `worker_commands.review_gate` キーの削除または引数破壊的変更（既存単体テスト互換を維持する）。
- 24H365Dデーモンの `stage_b` 完了前7観点AI自動レビュー呼び出し（Stage B 7観点チェックリストは今回 `tpl_94_independent_review.md` および手動開発・`ipa-qa-engineer` 監査標準として定義し、24H365Dでの自動AI実行は Stage A→B の `review_ai` にスコープを限定する）。
- `HUMAN-CHECK` 承認（`[APPROVE: HC-xxx]`）後の `escalated_issues` 自動解除・Stage B 自動再投入ループの実装（本PBIでは `ESCALATE` 記録および日報セクション2計上までをスコープとし、自動復帰制御は後続拡張として分離する）。
- 24H365Dデーモンにおける DoD コマンド（`npm run build`, `unittest`, `verify_rtm.py`）の変更、および人間無承認での `main` 自動マージ。
- 過去の完了済みPBI（`docs/backlog/done/PBI-002`〜`PBI-050`）および過去の日報/週報ファイルの遡及改変。
- 新規外部NPM/PyPIパッケージの導入（Python標準ライブラリのみを使用する）。

### 2.3 曖昧さ4分類チェック結果（確定仕様）
- **【未定義】**:
  1. `docs/templates/tpl_94_independent_review.md` は `tpl_95`〜`tpl_98` と同一の運用成果物テンプレート形式（`doc_standard` キーなし）で配置する。
  2. AIレビュアー構造化出力の解析失敗・一言通過時のエラーコードは `ERR-VAL-008` を新規採番する。
  3. 24H365Dデーモンが記録する `HUMAN-CHECK` の管理ID書式は `HC-{issue_number}-{seq:02d}` とし、`daemon_state.json` の `human_check_items` 配列へ保存する。
- **【多義】**:
  - `SHOULD` 指摘のバックログ切り出しは、手動開発時は Stage B 完了報告または `docs/backlog/todo/PBI-xxx_*.md` 起票、24H365D時はレビュー結果サマリーまたは PR ドラフトの残課題欄への構造化記録を必須とし、記録なき見送りを禁止する。
- **【暗黙】**:
  1. `.agents/rules/ipa-process-gate.md` は `tests/test_stage_a_human_gate.py` により `24,000` バイト以下が強制されており、`AGENTS.md` と `GEMINI.md` は完全一致（`assertEqual`）が強制されている。
  2. `autonomous_daemon.py` の `shell=True` 展開における Q-09 セキュリティ確保のため、`review_ai` テンプレートには外部由来 `{issue_title}` を埋め込まない。
  3. `docs/templates/tpl_94_independent_review.md` 追加に伴い `tests/test_verify_doc_syntax.py` のテンプレート総数アサーション（`23` 件）を `24` 件へ追従更新する。
- **【矛盾】**:
  - 既存テスト（`tests/test_autonomous_dev_system.py` / `tests/test_autonomous_ops_gui.py`）は `stage_a` / `stage_b` のみのカスタム `worker_commands` や `worker_runner` を使用している。本番フェイルクローズと既存テスト互換を両立するため、本番（`worker_runner is None`）では `review_ai` を必須実行し、レガシーテスト設定および `ai_review_runner` 未指定の `worker_runner` テストでは後方互換を保つ設計とする。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [x] **AC-1:** Given `.agents/rules/ipa-process-gate.md`、`.agents/skills/ipa-pbi-orchestrator/SKILL.md`、`.agents/skills/ipa-qa-engineer/SKILL.md`、`IPA_FRAMEWORK_SETUP.md`、`AGENTS.md`、および `GEMINI.md` を検査する状態, When 4区分判定基準の記述を確認したとき, Then `MUST`（ブロッカー・格下げ禁止・1件で無条件 `REJECT`）・`HUMAN-CHECK`（4点セット出力・手動人間確認/24H365D日報計上）・`SHOULD`（今回対応または新規PBI/Issue切り出しの二択必須・放置禁止）・`NITS`（対応不要・バックログ起票不要）の全定義が明記され、旧 `Must`/`Should`/`Nits` 表記が新体系へ統一されており、かつ `ipa-process-gate.md` のファイルサイズが 24,000 バイト以下であり、`AGENTS.md` と `GEMINI.md` が完全一致していること。
- [x] **AC-2:** Given `docs/templates/tpl_94_independent_review.md` を検査する状態, When テンプレート構造を確認したとき, Then Stage A→B 向け6観点と Stage B 最終レビュー向け7観点のチェックリスト表が定義され、各観点に「確認根拠（参照ファイル・箇所）＋判定」列、確認根拠なしで「問題なし」と一言通過させることの禁止規定、4区分サマリー、および総合判定欄（`PASS`/`REJECT`/`ESCALATE`）が備わっていること。
- [x] **AC-3:** Given `scripts/autonomous_config.json`、`scripts/autonomous_daemon.py` の `get_default_agent_providers()` および `load_autonomous_config()` フォールバック辞書を検査する状態, When 設定値およびプロバイダ定義を比較したとき, Then すべての箇所で `multi_agent_gate.enable_ai_stage_a_review`（既定 `true`）が定義され、`antigravity` / `claude-code` / `github-copilot` / `local-llm` の `worker_commands` へ既存の `review_gate` を維持したまま `{issue_title}` を含まない `review_ai` コマンドテンプレートが同期定義されていること。
- [x] **AC-4:** Given 24H365Dデーモンで静的 `review-gate` が `PASS` した後、独立AIレビュアー（`ROLE-ARCH`）が `review_ai` ステージを実行する状態, When AIレビュー出力に `MUST` が1件以上含まれる場合、または確認根拠が定型句のみ（`"問題なし"`, `"異常なし"`, `"OK"`, `"LGTM"` 等）でファイル・箇所根拠を欠く場合・6観点不足・JSON解析不能・非ゼロ終了（`ERR-VAL-008`）が発生した場合, Then ゲート判定が `REJECT` となり `max_stage_a_retry` の範囲内で前回の `MUST`/違反要約を引き継いで `stage_a` 再起票が行われ、`cli_missing=True`/`returncode=127` 時は即座に `CLI_AGENT_MISSING_SKIPPED` へ隔離され、`worker_history` へ `stage="review_ai"`, `agent_role="ROLE-ARCH"`, `session_destroyed=True` が記録されること。
- [x] **AC-5:** Given 24H365Dデーモンで独立AIレビュアー（`ROLE-ARCH`）の出力に `MUST` が0件かつ `HUMAN-CHECK`（`topic`, `options`, `recommendation`, `impact_if_undecided` の4点セット）が1件以上含まれる状態, When `execute_master_daemon_cycle()` に続けて `check_and_emit_scheduled_reports()`（および `state_file_path` 読込を伴う `generate_daily_and_weekly_reports()`）を実行したとき, Then ゲート判定が `ESCALATE` となって対象Issueが `escalated_issues` と `daemon_state.json` の `human_check_items` へ保存され、生成された日報セクション2の6列表へ `HC-{issue}-{seq}`・論点・AI推奨案・状態 `"要判断（承認待ち）"` が自動計上されること。
- [x] **AC-6:** Given 24H365Dデーモンの既存テスト互換構成（`allow_builtin_fallback=True`、または `worker_runner` のみ注入、または `enable_ai_stage_a_review=False`）および独立AIレビュアー出力に `MUST` 0件・`HUMAN-CHECK` 0件・6観点全件に具体ファイル根拠付きの `PASS` 出力が返却される状態, When `execute_master_daemon_cycle()` を実行したとき, Then `PASS` 判定で Stage B へ移行して `ISSUE_COMPLETED` となり、既存の全テストスイートが破壊されないこと。
- [x] **AC-7:** Given `PBI-051` の設計図書差分更新・実装・テスト追加が完了した状態, When Docker コンテナ内で `npm run build`、`python3 -m unittest discover -s tests -p "test_*.py"`、および `python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` を実行したとき, Then ビルドエラー 0 件、テスト全件合格、RTM 断絶 0 件・設計図書構文違反 0 件（終了コード 0）となり、変更コードが全行直上平易コメント規則および Q-09（PII・ホスト絶対パス非混入）を満たすこと。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:**
  - `REQ-FNC-009`（業界標準GitHub運用・エージェント支援機能）、`REQ-FNC-011`（24H365D自律開発統制・定期レポート生成）、`REQ-FNC-013`（常駐Pythonオーケストレーター機能）、`REQ-NFR-008`（マルチエージェント相互牽制・生成と検証の分離統制）
  - `FNC-009`, `FNC-011`, `FNC-013`
  - `MOD-SKL-001`（スキル・ルール体系）、`MOD-AUT-001`（24H365D自律開発統制・レポーティングモジュール）
- **変更対象ファイル候補（Stage B）:**
  - `.agents/rules/ipa-process-gate.md`（24,000バイト上限遵守）
  - `.agents/skills/ipa-pbi-orchestrator/SKILL.md`
  - `.agents/skills/ipa-qa-engineer/SKILL.md`
  - `AGENTS.md`, `GEMINI.md`, `IPA_FRAMEWORK_SETUP.md`
  - `docs/templates/tpl_94_independent_review.md`（新規作成）
  - `scripts/autonomous_config.json`, `scripts/autonomous_dev_loop.py`, `scripts/autonomous_daemon.py`, `scripts/generate_reports.py`
  - `docs/01_requirements/01_requirements_specification.md`, `docs/02_basic_design/02_functional_specification.md`, `docs/02_basic_design/03_external_interface_specification.md`, `docs/03_detail_design/01_software_structure_design.md`, `docs/03_detail_design/02_internal_interface_specification.md`, `docs/03_detail_design/03_program_specification.md`, `docs/03_detail_design/06_data_structure_specification.md`, `docs/04_test/01_test_specification.md`, `docs/04_test/02_test_report.md`, `docs/05_traceability/01_traceability_matrix.md`
  - `tests/test_verify_doc_syntax.py`, `tests/test_autonomous_dev_system.py`, `tests/test_stage_a_human_gate.py`, `tests/test_autonomous_ops_gui.py`, `tests/test_independent_review_gate.py`
- **DB/外部IF変更の有無:** `scripts/autonomous_config.json` への任意設定追加（`multi_agent_gate.enable_ai_stage_a_review`, `worker_commands.review_ai`）、`daemon_state.json` への `human_check_items` 追加、および `ERR-VAL-008` 追加（既存キー・既存エラーコードとの 100% 後方互換性を維持）。既存 MCP ツール・PPTX コンバーター・Marp テーマへの影響はなし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-009`（`REQ-FNC-009-AC08` 追加）, `REQ-FNC-011`（`REQ-FNC-011-AC06` 追加）, `REQ-FNC-013`（`REQ-FNC-013-AC17` 追加）, `REQ-NFR-008`（4区分判定・多観点独立レビュー統制拡充）
- **追加・更新した設計書/モジュールID:** `MOD-SKL-001`, `MOD-AUT-001`（`PRG-SKL-001`, `PRG-AUT-001`, `PRG-AUT-002`, `PRG-AUT-003`, `FN-AUT-004`〜`007`, `FN-AUT-022`〜`024`, `FN-AUT-148`, `INT-AUT-002`, `INT-AUT-003`, `INT-AUT-019`, `INT-AUT-020`, `INT-AUT-037`, `INT-AUT-148`, `DAT-FIL-005-F03`/`F04`, `DAT-FIL-007-F06`, `DAT-TYP-011-F08`, `DAT-TYP-022`）
- **追加・更新したテストID:** `TEST-UT-028`, `TEST-IT-024`, `TEST-ST-036` (`TRS-UT-028-R01`, `TRS-IT-024-R01`, `TRS-ST-036-R01`)
