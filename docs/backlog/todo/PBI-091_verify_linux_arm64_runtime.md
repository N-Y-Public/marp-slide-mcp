---
pbi_id: "PBI-091"
title: "Linux ARM64実機・CI全8項目完走検証と検証済み昇格"
type: "enhancement" # feature | enhancement | bugfix
status: "todo" # todo | designing | implementing | testing | done
priority: "medium" # high | medium | low
related_issue_numbers: [100]
related_req_ids: ["REQ-NFR-006", "REQ-CON-001"]
related_mod_ids: ["MOD-INF-001"]
related_test_ids: []
---

# [PBI-091] Linux ARM64実機・CI全8項目完走検証と検証済み昇格

> 関連 GitHub Issue: [#100 - feat: Linux ARM64（aarch64）環境でビルド・テスト・PDF/PPTX生成が完走するよう対応する](https://github.com/N-Y-Public/marp-slide-mcp/issues/100)（`PBI-090` / `HC-100-04` 案2より切り出し）

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

先の対応で、標準ブラウザを単一構成へ整理し、自動検証と設定ファイル、対応環境一覧を整備した。ただし、作業環境が x86 系のみであったため、Arm 系の実機や自動検証環境における全項目の実動確認が未実施のまま残っている。

### 作業内容

Arm 系の実機またはクラウド自動検証環境で、環境構築から資料生成、品質検証、補助画面の起動確認、関連サービスの確認まで全 8 項目を実施し、その結果を検証記録として保存する。全項目の合格を確認した上で、対応環境一覧の Arm 系区分を「検証済み」へ更新する。

### 未対応時の影響・実害

Arm 系サーバーへの移行判断に必要な実測根拠が不足した状態が続き、本番相当の常駐運用へ安心して切り替えられない。

### 実施による効果

実測結果と所要時間、不具合発生時の対処内容が証跡として残り、無料枠や低価格帯の Arm 系サーバーへの移行判断を確実に完了できる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** メンテナー（Arm サーバーへの常駐移行を判断する立場）および外部コントリビューター
- **〜したい (I want to):** `linux/arm64` ネイティブ環境（GitHub Actions `ubuntu-24.04-arm` または ARM64 実機）で完走検証 8 項目を実行し、検証記録を残したい
- **なぜなら (So that):** `PBI-090` で「動く見込みだが未検証」と整理した Linux ARM64 区分を、客観的エビデンスに基づき「検証済み」へ昇格させるため

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

- `linux/arm64` ネイティブ環境で以下 8 項目を実行し、環境種別・所要時間・失敗と対処を記録する。
  1. Docker イメージビルド（`.devcontainer/Dockerfile`）
  2. クリーン `npm ci`（x86 側 `node_modules/` を持ち込まないこと）
  3. `npm run build`
  4. 検証テスト一式（`test:toc-wrap`・`test:cover-overflow`・`test:element-sizing`・`test:pptx-export`・`test:path-traversal`＋既存関連テスト 4 件）
  5. PDF 生成（`npm run build:pdf`、日本語 CJK フォント描画確認含む）および PPTX 生成（`npm run build:pptx`）
  6. `verify_rtm.py` および `python3 -m unittest`
  7. `serve-gui`（`GET /healthz`, `/api/v1/daemon/status`, `/api/v1/overview` HTTP `200`）および `scripts/autonomous_daemon.py --simulate-workers --once --no-github-fetch --no-sync-origin-main`
  8. `github-mcp` サービスの `linux/arm64` 起動確認
- `README.md`・`docs/01_requirements/01_requirements_specification.md`（`REQ-NFR-006`）・`docs/02_basic_design/01_system_architecture.md` の Linux ARM64 区分を「検証済み」へ更新する。

### 2.2 やらないこと (Out of Scope)

- QEMU エミュレーション結果を「検証済み」の根拠として採用すること。
- 外部エージェント CLI ツールの Arm64 バイナリ同梱・改変。

## 3. 受け入れ基準 (Acceptance Criteria)

- [ ] **AC-1:** Given `linux/arm64` ネイティブ環境（`ubuntu-24.04-arm` または ARM64 実機）が準備された状態, When 完走検証項目 1〜8 を実行した時, Then 全 8 項目が終了コード `0` で合格し、環境・所要時間・結果が `docs/04_test/02_test_report.md` へ記録されていること。
- [ ] **AC-2:** Given 全 8 項目が合格した状態, When `README.md` および設計書を確認した時, Then Linux ARM64 区分が実測根拠付きで「検証済み」へ更新され、ホスト固有絶対パス・個人情報・秘密情報の混入が 0 件であること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計:** `REQ-NFR-006`, `REQ-CON-001`, `docs/02_basic_design/01_system_architecture.md`, `docs/04_test/02_test_report.md`, `README.md`
- **DB/外部IF変更の有無:** なし。

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** （着手時に記入）
- **追加・更新した設計書/モジュールID:** （着手時に記入）
- **追加・更新したテストID:** （着手時に記入）
