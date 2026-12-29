---
pbi_id: "PBI-084"
title: "生ログ保護ガードの例外時安全側化およびAST静的回帰走査・3テスト前後ハッシュ検証の強化"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "low" # high | medium | low
related_issue_numbers: [51]
related_req_ids: ["REQ-FNC-016"]
related_mod_ids: ["MOD-AUT-002"]
related_test_ids: ["TEST-UT-075"]
---

# [PBI-084] 生ログ保護ガードの例外時安全側化およびAST静的回帰走査・3テスト前後ハッシュ検証の強化

> 関連 GitHub Issue: [#51 - feat: 単体テスト実行時のモック記録が実環境の生データ監視ログへ混入しないよう分離・隔離する](https://github.com/N-Y-Public/marp-slide-mcp/issues/51)

## 0. 解説
> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景
- 先行対応（Issue #51）の最終独立品質レビューにおいて、実環境の生ログ汚染を防ぐ仕組みおよび自動検査自体は合格したものの、将来の保守性や検出精度をさらに高めるための改善提案2点が抽出された。
- これらは現時点の実害を伴わない軽微な強化項目であるため、後続のバックログ項目として確実に管理する。

### 作業内容
- テスト実行時に実環境の生ログへの書込を防ぐ安全装置において、対象場所の確認中に想定外の例外が発生した場合でも書込を許可せず安全側へ倒すように改善する。
- 自動テスト内の誤った生ログ書込を検出する静的検査を、別名代入の順序変更や型注釈付き代入を含む多様な記述パターンにも対応できるよう強化する。
- 修正対象の既存テスト群を直接実行した前後で実環境の生ログが一切変化していないことを自動比較する専用テスト、および仕様書の記述整合を整備する。

### 未対応時の影響・実害
- 特殊な書き方のテストコードが将来追加された場合、静的検査での検出漏れが起こる可能性がある。
- 対象パスの確認中に稀な例外が発生した場合、安全装置が誤って書込を許可してしまう余地が残る。

### 実施による効果
- テスト実行時の実環境生ログ汚染に対する防御網と検出網の堅牢性がさらに向上する。
- 仕様書と自動テストの1対1対応関係が完全に一致し、品質監査の明確性が高まる。

## 1. ユーザーストーリー / 背景 (Why & Who)
- **として (As a):** 自律開発コーディングハーネスおよび品質監査（`ROLE-QA`）の保守担当者
- **〜したい (I want to):** `PBI-083` 最終独立レビュー（`REV-PBI-083-SB-001`）で切り出された `SHOULD-1` および `SHOULD-3` を後続改善として計画的に強化したい
- **なぜなら (So that):** 回帰検出漏れとパス解決例外時の Fail-Open リスクを将来にわたって排除し、`TEST-UT-075` 仕様と実装テストの1対1整合性を保つため

## 2. スコープと仕様概要 (What)
### 2.1 やること (In Scope)
1. **`SHOULD-1` 対応:** `TEST-UT-075` 記載の「修正対象3テスト関数実行前後の実リポジトリ生ログ2ファイル SHA-256 不変比較」専用テストメソッドを `tests/test_raw_telemetry_monitoring.py` へ追加（または仕様文言との1対1整合整理）する。
2. **`SHOULD-3` 対応:**
   - `tests/test_raw_telemetry_monitoring.py` の `ast` 静的走査を拡張し、`ast.AnnAssign`・不動点別名伝播・`Path(REPO_ROOT)` 等のラップ呼び出しも検出対象化する。
   - `scripts/raw_telemetry_collector.py` の `_should_suppress_raw_telemetry_write()` 内パス解決例外時（`return None`）の Fail-Open 挙動を見直し、テスト実行時は安全側（抑止）へ倒す設計へ改善する。
3. **任意検討（`PBI-083` `NITS-1` / `NITS-3` 相当）:** `03_program_specification.md` L339 の set/tuple 表記統一および `bad_bodies` への `{"confirmed": "true"}` 追加を同時整備可能。

### 2.2 やらないこと (Out of Scope)
- `PBI-083` で導入済みの `AUTONOMOUS_DISABLE_RAW_TELEMETRY` / `reset_raw_telemetry_logs` / `POST /api/v1/raw-telemetry/reset` / `SCR-013` UI の基本仕様変更。

## 3. 受け入れ基準 (Acceptance Criteria)
> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。
- [ ] **AC-1:** Given `unittest` 実行時に `_should_suppress_raw_telemetry_write()` 内でパス解決例外を模擬した状態, When `append_raw_command_audit()` / `append_raw_console_line()` を呼び出す, Then 例外時に Fail-Open で実環境へ書き込まず安全側へ処理されること。
- [ ] **AC-2:** Given `ast.AnnAssign`・逆順別名代入・`Path(REPO_ROOT)` ラップを含むサンプルテストAST, When 拡張後の `ast` 静的走査を実行する, Then 当該違反パターンが漏れなく検出され、現行 `tests/*.py` に対する走査違反が `0` 件であること。
- [ ] **AC-3:** Given 修正対象3テストを直接実行する自動検証テストが追加された状態, When Docker 内で対象テストおよび `verify_rtm.py` を実行する, Then 実リポジトリ生ログ2ファイルの存在・サイズ・SHA-256 が完全一致し、終了コード `0` であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)
- **影響する既存要件/設計:** `REQ-FNC-016`、`MOD-AUT-002` / `PRG-AUT-009`（`scripts/raw_telemetry_collector.py`）、`TEST-UT-075`（`tests/test_raw_telemetry_monitoring.py`）。
- **DB/外部IF変更の有無:** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)
- **追加・更新した要件ID:** `REQ-FNC-016`（参照のみ・起票時点）
- **追加・更新した設計書/モジュールID:** `MOD-AUT-002`（参照のみ・起票時点）
- **追加・更新したテストID:** `TEST-UT-075`（参照のみ・起票時点）
