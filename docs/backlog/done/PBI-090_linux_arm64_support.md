---
pbi_id: "PBI-090"
title: "Linux ARM64対応・単一ブラウザSSOT化および旧互換パス廃止"
type: "feature" # feature | enhancement | bugfix
status: "done" # todo | designing | implementing | testing | done
priority: "high" # high | medium | low
related_issue_numbers: [100]
related_req_ids: ["REQ-NFR-001", "REQ-NFR-006", "REQ-CON-001"]
related_mod_ids: ["MOD-SRV-001", "MOD-PPT-001", "MOD-INF-001"]
related_test_ids: ["TEST-ST-073", "TEST-IT-060", "TEST-UT-079"]
---

# [PBI-090] Linux ARM64対応・単一ブラウザSSOT化および旧互換パス廃止

> 関連 GitHub Issue: [#100 - feat: Linux ARM64（aarch64）環境でビルド・テスト・PDF/PPTX生成が完走するよう対応する](https://github.com/N-Y-Public/marp-slide-mcp/issues/100)

## 0. 解説

> 実装作業から離れている技術部門の管理職が内容を正しく理解し、当該図書の承認可否を判断できる粒度で記述する（関数名・引数・ソースコードパス・コードブロック等の実装詳細は記載しない）。

### 背景

自律開発の常駐先候補として、無料枠や低価格帯で提供される Arm 系サーバーの採用が検討されている。また、Apple Silicon 搭載端末や Arm 系クラウド環境で開発に参加する利用者も増えている。しかし現状では、自動検証用のブラウザ取得設定が x86 系前提の古い方式のままであり、Arm 環境では不要な実行ファイルの取得やテスト失敗が起きる見込みとなっている。さらに、対応環境の一覧や継続的な自動検証、異なる環境間での依存ファイル持ち込み防止の注意書きも整備されていないため、Arm 対応を公式に宣言できる状態ではない。

### 作業内容

コンテナ内に導入済みの標準ブラウザを資料生成と自動検証の双方で共通利用する単純な単一構成へ整理し、古い環境変数や x86 専用の探索処理といった後方互換向けの冗長な分岐を廃止する。あわせて、資料生成・変換・品質検証・自律開発の補助画面と模擬実行・関連サービスの起動確認を含む検証項目を標準化し、x86 環境での回帰確認と Arm 環境向けの継続検査手段、ならびに対応環境一覧と導入手順の注意事項を文書として整備する。

### 未対応時の影響・実害

Arm 系サーバーや Apple Silicon 端末で自動検証や資料変換を実行すると、ブラウザの互換エラーにより品質検証が停止し、常駐環境の選択肢が x86 サーバーに限定される。また、不要なブラウザの二重取得によって構築時間の増大や容量浪費が継続し、今後の更新で片方の環境だけが破損しても気付けないリスクが残る。

### 実施による効果

一つの標準ブラウザへ統一し古い互換分岐を削ることで、自律開発基盤の仕組みが単純かつ堅牢になり、外部ダウンロード障害の影響を受けない安定した環境構築が可能になる。さらに、x86 と Arm の双方に対応方針・検証記録・継続検査手段が揃うことで、無料枠サーバーへの移行判断と外部コントリビューターの開発参加を安全に進められる。

## 1. ユーザーストーリー / 背景 (Why & Who)

- **として (As a):** メンテナー（Oracle Cloud Always Free の Ampere A1 等の Arm サーバーを自律開発デーモンの常駐先候補とする立場）、外部コントリビューター（Apple Silicon Mac・AWS Graviton・Raspberry Pi 等の Arm 環境で開発・検証する立場）、および AI エージェント（Arm 環境の Docker 隔離サンドボックスで検証を実行する立場）
- **〜したい (I want to):**
  1. ブラウザ実行基盤を apt 版 Chromium（マルチアーキテクチャ対応）の単一構成（SSOT）へ統一し、非推奨の環境変数および x86-64 前提の固定キャッシュ探索を廃止したい。
  2. Linux ARM64（aarch64）および x86_64 の双方で、Docker ビルド・`npm ci`・TypeScript ビルド・検証テスト一式・PDF/PPTX 生成・RTM 検証スクリプト・運用 GUI 起動／デーモン模擬実行・`github-mcp` 起動の 8 項目の完走検証手順と証跡管理を確立したい。
  3. 継続的なマルチアーキテクチャ破損検出手段（CI 定義および手動検証チェックリスト）、対応プラットフォーム表、環境別 `npm ci` 注意書き、および管理外ツール確認観点を明文化したい。
- **なぜなら (So that):** 後方互換性よりも自律開発ハーネスの堅牢性とシンプルさを優先してブラウザ二重管理・環境差異・サイレント失敗を排除し、Arm 常駐サーバーへの移行判断を根拠ある状態で確定させるため

## 2. スコープと仕様概要 (What)

### 2.1 やること (In Scope)

#### (A) ブラウザ取得・解決方式の単一 SSOT 化（推奨: 案B / 後方互換廃止）

- Issue #100 の案A（Puppeteer `25.11.0+` へのメジャー更新＋Chrome for Testing 取得維持）と案B（`PUPPETEER_SKIP_DOWNLOAD=true`＋`PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium`＋`CHROME_PATH=/usr/bin/chromium` による apt 版 Chromium 単一化）を比較し、以下の理由から **案B を推奨案** として方式設計書（ADR）へ記録する（最終採否は `HUMAN-CHECK` `HC-100-01` で確認する）。
  - 単一バイナリ統一により、Marp CLI（PDF 生成）と Puppeteer（PPTX 変換・DOM 検証テスト）の描画エンジン差異を構造的に排除できる。
  - `npm ci` 時の外部 CDN ダウンロード（約 300〜500 MB 相当の不要な Chrome 取得）を完全に廃止でき、隔離サンドボックス・低帯域環境・Arm サーバーでの構築時間短縮とオフライン耐性が向上する。
  - Puppeteer のメジャー更新に伴う破壊的変更リスクを回避しつつ、Debian bookworm が公式配布する `amd64` / `arm64` 両対応の `chromium` パッケージを活用できる。
  - 併せて、`@marp-team/marp-cli@3.4.0` の推移的依存である `puppeteer-core@21.4.1` のブラウザ解決経路（`npx marp` 実行時は `CHROME_PATH` を参照する仕様）を ADR および検証記録へ明記し、Puppeteer 本体との二重経路が片側だけ破損しないよう統制する（`SHOULD-1`）。
- **後方互換廃止（シンプル化・Fail-Closed 化）**:
  - `.devcontainer/Dockerfile`・`docker-compose.yml`・`.devcontainer/devcontainer.json` の 3 ファイル間で、以下 **5 環境変数すべて** を完全一致させる。
    - `CHROME_PATH=/usr/bin/chromium`
    - `CHROME_NO_SANDBOX=1`
    - `PUPPETEER_SKIP_DOWNLOAD=true`
    - `PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium`
    - `PUPPETEER_ARGS=--no-sandbox --disable-setuid-sandbox`（JSON/Dockerfile のクォート表記差異を除き値文字列が完全一致すること）
  - `.devcontainer/Dockerfile` および `docker-compose.yml` から非推奨環境変数 `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD` を完全削除する。
  - `src/index.ts`（`FN-SRV-001`）および `pptx_converter/convert.js` に重複している「コンテナ内 `.cache/puppeteer/chrome` 配下の `chrome-linux64/chrome` 固定走査」を完全削除する（x86-64 専用ディレクトリ名のハードコード排除）。
  - `src/index.ts` L22 の不要 `import puppeteer` は、他箇所で未使用であることを Stage B-4 で確認の上で削除する（`npm run build` と全テストで確認）。
  - `src/index.ts` から `.cache/puppeteer/chrome` 固定文字列を削除したことに伴い、`tests/verify_mcp_path_traversal.js` の該当パス除外規定（L377）を削除し Q-09 検査を厳格化する。

#### (B) 単一ブラウザ解決モジュール（SSOT）と Fail-Closed 契約・遅延評価

- **配置パスと `tsconfig.json` 整合**:
  - 本番 2 箇所（`src/index.ts`、`pptx_converter/convert.js`）と Puppeteer 直接起動テスト 3 件が共有する単一 ESM モジュールとして **`scripts/resolve_browser.js`**（ゼロ外部依存・ビルド不要の純 ESM、`package.json` の `"type": "module"` 準拠）を新設する。
  - `tsconfig.json`（`rootDir: "./src"`, `outDir: "./build"`, `module: "NodeNext"`）の設定は変更せず、`scripts/resolve_browser.d.ts`（または型宣言）を配置して `src/index.ts` から型安全に `../scripts/resolve_browser.js` を参照する。これにより `build/index.js`・`pptx_converter/convert.js`・`tests/verify_*.js` のすべてが単一実装を共有し、事前 `tsc` 未実行時でも JS テスト・PPTX 変換が動作する。
- **唯一のブラウザ解決規則（本体・テスト完全統一）**:
  1. `process.env.CHROME_PATH` が非空（トリム後）の場合、そのパスを検証する。**通常ファイルとして実在し、かつ実行可能権限（Linux/macOS は `fs.constants.X_OK`）を満たせばそのパスを返す。非実在・ディレクトリ・実行不可のいずれかであれば次順位へフォールバックせず即座に `[ERR-ENV-004]` を含むエラーを送出する（Fail-Closed）。**
  2. `CHROME_PATH` が未設定で `process.env.PUPPETEER_EXECUTABLE_PATH` が非空（トリム後）の場合、同一の検証を行い、無効であれば即座に `[ERR-ENV-004]` を含むエラーを送出する（Fail-Closed）。
  3. 上記 2 環境変数が **いずれも未設定** の場合のみ、Linux 環境（`process.platform === "linux"`）では `/usr/bin/chromium` を同一検証し、有効であれば返す。
  4. いずれでも解決できない場合は、外部ダウンロードや `puppeteer.executablePath()` やキャッシュ走査を行わず、即座に `[ERR-ENV-004]` を含むエラーを送出する（Fail-Closed）。
  *(非 Linux ホスト直実行時の扱いに関する最終確認は `HC-100-02` へ切り出す。)*
- **`src/index.ts` における `ERR-ENV-004` 発火タイミングと終了コード伝播**:
  - `src/index.ts` のモジュールトップレベルでの強制例外送出は行わない（ブラウザ不要の `tests/verify_mcp_path_traversal.js`・`tests/verify_pptx_export.js`・`tests/test_section_divider.py` による `build/index.js` インポートを破壊しないため）。
  - ブラウザ解決は `renderMarkdownToHtmlAndPdf()` 呼び出し時（遅延評価）に実行し、解決したパスを `process.env.CHROME_PATH` へ設定した上で Marp CLI を呼び出す。
  - `renderMarkdownToHtmlAndPdf()` は `runMarpCliSafe()` の戻り値終了コードを必ず検証し、非ゼロ終了コードの場合は `[ERR-ENV-004]` または明確なエラーコード付き例外を送出する（現行の戻り値無視を解消）。また `export_to_pdf` の catch 節は例外メッセージ内の `[ERR-ENV-004]` をそのまま保持して返却する。
  - `pptx_converter/convert.js` でも同一 `resolveChromiumPath()` を呼び出し、解決失敗時は `[ERR-ENV-004]` 付き例外を送出して非ゼロ終了する。
- **Puppeteer 直接起動テスト 3 件すべての共通モジュール利用**（Issue #100 記載の 2 件に加え、調査で特定した 3 件目を含む）:
  - `tests/verify_toc_wrap.js`
  - `tests/verify_cover_title_overflow.js`
  - `tests/verify_element_sizing.js`（Issue #100 本文では未記載だが `puppeteer.launch()` を `executablePath` 未指定で呼ぶ 3 件目のテスト）
  - 3 件すべてで `scripts/resolve_browser.js` の `resolveChromiumPath()` から得た実在バイナリパスを `puppeteer.launch({ executablePath, ... })` へ明示渡しし、`Marp CLI` 実行時にも `CHROME_PATH` が同一パスを向く状態を保つ。
  - `package.json` への `test:element-sizing` スクリプト追加（既存 `test:toc-wrap` / `test:cover-overflow` と揃える）を実施する（`SHOULD-3`）。

#### (C) マルチアーキテクチャ前提の検証と設定整合テスト

- 事前調査（`docker buildx imagetools inspect`）により、以下 2 イメージが `linux/amd64` および `linux/arm64` の双方を提供していることを確認済みである。
  - `mcr.microsoft.com/devcontainers/javascript-node:1-22-bookworm`
  - `ghcr.io/github/github-mcp-server:latest`
- `.devcontainer/Dockerfile` および `docker-compose.yml` に、マルチアーキテクチャ対応タグの維持必須・単一アーキテクチャ専用タグまたはダイジェスト固定禁止のコメントを明記する。
- Python 単体テスト **`tests/test_multiarch_browser_config.py`**（`NITS-1` 反映）を追加し、以下を機械検査する。
  - `.devcontainer/Dockerfile`・`docker-compose.yml`・`.devcontainer/devcontainer.json` 間で 5 環境変数（`CHROME_PATH`・`CHROME_NO_SANDBOX`・`PUPPETEER_SKIP_DOWNLOAD`・`PUPPETEER_EXECUTABLE_PATH`・`PUPPETEER_ARGS`）が一致し、非推奨 `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD` が 0 件であること。
  - `src/index.ts`・`pptx_converter/convert.js`・`tests/verify_mcp_path_traversal.js` に `.cache/puppeteer/chrome` および `chrome-linux64` の固定走査・除外規定が残存しないこと。
  - `tests/verify_toc_wrap.js`・`tests/verify_cover_title_overflow.js`・`tests/verify_element_sizing.js` が `scripts/resolve_browser.js` 経由で明示 `executablePath` を渡すこと。
  - `scripts/resolve_browser.js` の単体挙動（正常系、明示 `CHROME_PATH` 非実在/ディレクトリ時の即時 `[ERR-ENV-004]` Fail-Closed、明示 `PUPPETEER_EXECUTABLE_PATH` 無効時の即時 `[ERR-ENV-004]` Fail-Closed、両者未指定かつフォールバック先不在シミュレーション時の `[ERR-ENV-004]` Fail-Closed）を Node サブプロセスで検証すること。
- 既存関連テスト 4 件（`tests/test_section_divider.py` L53/L315、`tests/test_narrative_storyline_skill.py` L185、`tests/verify_worktree_mcp.js` L49、`tests/verify_blank_page_pdf_fix.js` L84）を回帰確認対象へ明記し、Fail-Closed 化に伴う影響がないことを検証する（`SHOULD-2`）。

#### (D) Linux ARM64 / x86_64 完走検証 8 項目の定義・実施と検証記録

1. Docker イメージビルド（`.devcontainer/Dockerfile`）
2. `npm ci`（x86 側 `node_modules/` を持ち込まないクリーン状態）
3. `npm run build`（TypeScript コンパイル）
4. 検証テスト一式（`npm run test:toc-wrap`・`npm run test:cover-overflow`・`npm run test:element-sizing`・`npm run test:pptx-export`・`npm run test:path-traversal`）および既存関連テスト 4 件（`test_section_divider.py`・`test_narrative_storyline_skill.py`・`verify_worktree_mcp.js`・`verify_blank_page_pdf_fix.js`）
5. PDF 生成（`npm run build:pdf` 相当、日本語 CJK フォント描画確認を含む）および PPTX 生成（`npm run build:pptx`）
6. RTM 検証を含む Python スクリプト（`python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` および `python3 -m unittest`）
7. 運用 GUI 起動・ヘルスチェック応答（`scripts/autonomous_dev_loop.py serve-gui` 起動後、`GET /healthz` および `GET /api/v1/daemon/status` または `GET /api/v1/overview` の HTTP `200` 応答）およびデーモン模擬 1 工程完走（`scripts/autonomous_daemon.py --simulate-workers` を用いた dry-run / simulate 実行）
8. `github-mcp` サービスのイメージ Arm64 マニフェスト確認および起動確認（PAT 未設定環境での非対話起動可否・失敗時は理由を検証記録へ明記、`SHOULD-3`）

- 本作業実行環境は `x86_64`（`qemu-aarch64` 未登録）であるため、`x86_64` 回帰確認は本環境で実測し、Linux ARM64 実測は GitHub Actions `ubuntu-24.04-arm` ランナーまたは外部 ARM64 実機で実施する運用手順・検証記録を整備する（完了タイミングは `HC-100-04` で確認する）。

#### (E) 継続的検出手段・対応プラットフォーム表・導入注意事項の文書化

- 継続的検出手段として、マルチアーキテクチャ CI ワークフロー（`.github/workflows/ci-multiarch.yml`: `ubuntu-latest` と `ubuntu-24.04-arm` のマトリクス）案および依存更新時の手動再検証チェックリストを整備する（CI ファイル新設の採否は `HC-100-03` で確認する）。
- `README.md`・`CONTRIBUTING.md`・方式設計書へ以下を追加する。
  - 対応プラットフォーム表（対象: Linux x86_64、Linux ARM64、Windows＋Docker、macOS Apple Silicon＋Docker）。各行を「検証済み」「動く見込みだが未検証」「非対応」の 3 区分で厳密に区別する。
  - 異なるアーキテクチャ間で `node_modules/` や取得済みブラウザを持ち込まず、環境ごとに `npm ci` を再実行する注意書き。
  - エージェント CLI ツール（`agy`・`claude`・`gh`・`ollama`）は本リポジトリの管理外である旨と、Arm 版導入時の確認観点（公式 Linux ARM64 配布の有無、認証セッション維持可否）。
  - ベースイメージのマルチアーキテクチャ前提と、単一アーキテクチャ固定の禁止注意書き。

### 2.2 やらないこと (Out of Scope)

- QEMU / `docker run --platform linux/amd64` エミュレーションを Arm サーバーの標準運用方式として採用すること（緊急退避手段として文書言及のみ行う）。
- Arm 環境で Puppeteer 検証テストをスキップすること。
- 外部エージェント CLI ツール（`agy`・`claude`・`gh`・`ollama`）自体の Arm64 バイナリ同梱・ビルド・認証機構改変。
- `github-mcp-server` 公式 Docker イメージ内部の改変。
- 既存スライドテーマのデザイン変更や MCP ツール I/F の変更。
- `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD` や `.cache/puppeteer/chrome` 固定走査の後方互換維持。
- `.devcontainer/Dockerfile` L25-57 に列挙された個別共有ライブラリの Debian リリース向け棚卸し（`SHOULD-4` として Arm64 実測後に別 PBI/Issue へ切り出す）。

### 2.3 曖昧さ4分類の事前点検

| 分類 | 検出事項 | 解消方針（推奨案・確認先） |
| :--- | :--- | :--- |
| 【未定義】 | Puppeteer 方式（案A / 案B）の未決定 | 案B（apt 版 Chromium 一本化）を推奨し、設計書記録の最終判断を `HC-100-01` へ切り出す |
| 【未定義】 | 非 Linux ホスト直実行時のブラウザ解決フォールバック範囲 | `CHROME_PATH` / `PUPPETEER_EXECUTABLE_PATH` の明示指定を契約とし、暗黙走査と `puppeteer.executablePath()` を廃止（最終確認を `HC-100-02` へ切り出す） |
| 【未定義】 | 明示環境変数に非実在・ディレクトリ・実行権限なしパスが設定された場合の挙動 | 次順位へフォールバックせず即時 `[ERR-ENV-004]` Fail-Closed とする仕様を §2.1(B) で確定 |
| 【未定義】 | `src/index.ts` の `ERR-ENV-004` 発火タイミングと `runMarpCliSafe()` 終了コード扱い | トップレベル非送出（`renderMarkdownToHtmlAndPdf()` 遅延評価）および非ゼロ終了コード伝播を §2.1(B) で確定 |
| 【未定義】 | 継続的検出手段（GitHub Actions `ubuntu-24.04-arm` 導入有無） | 現在 `.github/workflows/` が未存在のため、新規ワークフロー追加と手動チェックリスト併設の採否を `HC-100-03` へ切り出す |
| 【暗黙】 | 実行環境が `x86_64` のみであり、本セッション単体では ARM64 実機ランタイム実行ができない制約 | `x86_64` 完走証跡と ARM64 未実測ステータスを分離し、完了判定の扱いを `HC-100-04` へ切り出す |
| 【矛盾】 | Issue #100 は Puppeteer 直接起動テストを 2 件と記載しているが、実コードには `tests/verify_element_sizing.js` を含む 3 件が存在する | 3 件すべてを `scripts/resolve_browser.js` 経由へ統一する対象に含めて確定 |
| 【矛盾】 | 旧設計要件（`REQ-NFR-001` の 4 段階フォールバック、`02_coding_standards.md` の多重フォールバック規定・`puppeteer.executablePath()` 例、`ipa-system-architect/SKILL.md` の多段階探索記述）と単一 SSOT・Fail-Closed 方針が衝突する | §4 影響範囲へ全件明記し、Stage B-1〜B-3 で一貫改訂する |
| 【多義】 | 旧名 `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD` の「整理」方針 | 後方互換維持は行わず、Dockerfile・Compose・ドキュメントから完全削除して `PUPPETEER_SKIP_DOWNLOAD=true` へ統一する |

## 3. 受け入れ基準 (Acceptance Criteria)

> テスト仕様書（`TEST-xxx`）の直接のインプットとなる条件をGiven-When-Then形式で記述する。

- [x] **AC-1:** Given `.devcontainer/Dockerfile`・`docker-compose.yml`・`.devcontainer/devcontainer.json` が更新された状態, When 全設定ファイルの環境変数定義およびベースイメージ記述を検査した時, Then `CHROME_PATH=/usr/bin/chromium`・`CHROME_NO_SANDBOX=1`・`PUPPETEER_SKIP_DOWNLOAD=true`・`PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium`・`PUPPETEER_ARGS=--no-sandbox --disable-setuid-sandbox` の 5 項目すべてが 3 ファイルで一致し、非推奨 `PUPPETEER_SKIP_CHROMIUM_DOWNLOAD` の出現件数が 0 件であり、かつマルチアーキテクチャ維持必須の注記が記載されていること。
- [x] **AC-2:** Given `scripts/resolve_browser.js`（単一 SSOT）・`scripts/resolve_browser.d.ts`・`src/index.ts`・`pptx_converter/convert.js`・`tests/verify_mcp_path_traversal.js` が更新された状態, When 静的参照とブラウザ解決・エラー伝播を検査した時, Then `.cache/puppeteer/chrome` および `chrome-linux64` の出現件数が 0 件となり、ブラウザ不要テストによる `build/index.js` の `import` が成功しつつ、`CHROME_PATH` または `PUPPETEER_EXECUTABLE_PATH` に非実在パスまたはディレクトリを指定した条件では `scripts/resolve_browser.js`・`renderMarkdownToHtmlAndPdf()`・`pptx_converter/convert.js` のすべてが次順位へフォールバックせず `[ERR-ENV-004]` を含むエラーで即時失敗すること。
- [x] **AC-3:** Given `tests/verify_toc_wrap.js`・`tests/verify_cover_title_overflow.js`・`tests/verify_element_sizing.js` が `scripts/resolve_browser.js` 経由の明示 `executablePath` 指定へ更新され、`package.json` に `test:element-sizing` が追加された状態, When `PUPPETEER_SKIP_DOWNLOAD=true` かつ `PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium` の Docker コンテナ内で 3 テストを実行した時, Then 3 テストすべてが終了コード `0` で合格し、さらに `CHROME_PATH=/nonexistent/chromium`（または `PUPPETEER_EXECUTABLE_PATH=/nonexistent/chromium`）を指定した異常系実行では `/usr/bin/chromium` へのフォールバックおよび外部ダウンロードを行わず `[ERR-ENV-004]` を出力して非ゼロ終了コードで即時失敗すること。
- [x] **AC-4:** Given Linux x86_64 の Docker コンテナ環境で `node_modules/` 未存在の状態, When 以下 8 項目（1. Docker ビルド、2. `npm ci`、3. `npm run build`、4. `test:toc-wrap`・`test:cover-overflow`・`test:element-sizing`・`test:pptx-export`・`test:path-traversal` および既存関連テスト 4 件、5. PDF 生成 `build:pdf` 相当と PPTX 生成 `build:pptx`、6. `verify_rtm.py` と `python3 -m unittest`、7. `serve-gui` 起動後の `GET /healthz` および `GET /api/v1/daemon/status` または `GET /api/v1/overview` の HTTP `200` と `scripts/autonomous_daemon.py --simulate-workers` の 1 工程完走、8. `github-mcp` イメージマニフェスト確認および PAT 有無に応じた起動確認記録）を実行した時, Then 全対象項目（PAT 不在時の `github-mcp` 認証依存部分を除く理由明記項目を除く全件）が終了コード `0` で完走し、回帰不具合が 0 件であること。
- [x] **AC-5:** Given Linux ARM64 検証手順書・検証記録・継続的検査手段（CI ワークフローまたはチェックリスト）・`README.md`・`CONTRIBUTING.md`・設計書（`REQ-NFR-001`・`REQ-NFR-006`・`REQ-CON-001`・`ERR-ENV-004`・`FN-SRV-001`・ADR・`02_coding_standards.md`）・`.agents/skills/ipa-system-architect/SKILL.md` が更新された状態, When 文書および検証記録を検査した時, Then 案A／案B の選択理由（`puppeteer-core@21.4.1` の `marp-cli` 経路説明含む）、対応プラットフォーム表（3 区分明記）、環境別 `npm ci` 再実行の注意書き、管理外エージェント CLI の確認観点、検証項目 1〜8 の結果（未実測項目はその旨を明記）、および `SHOULD-4` 切り出し記録が記載され、かつホスト絶対パス・個人情報・秘密情報の混入が 0 件であること。
- [x] **AC-6:** Given `HC-100-04` 案2が承認された状態, When 対応プラットフォーム表およびフォローアップバックログ（`docs/backlog/todo/`）を検査した時, Then Linux ARM64 区分が「動く見込みだが未検証」と明記され、ARM64 実機／CI（`ubuntu-24.04-arm`）での全 8 項目実測と「検証済み」昇格が別 PBI（`PBI-091`）として切り出され、`SHOULD-4`（`Dockerfile` 個別共有ライブラリ棚卸し）が別 PBI（`PBI-092`）として切り出されていること。

## 4. 影響範囲・技術的メモ (Impact & Notes)

- **影響する既存要件/設計（直接矛盾箇所を含む）:**
  - `docs/01_requirements/01_requirements_specification.md`:
    - `REQ-NFR-001`（L542-543: 現行「Chromium探索4段階フォールバック」「`CHROME_PATH` 未指定状態でのビルド成功」を単一 SSOT・Fail-Closed 契約へ改訂）
    - `REQ-NFR-006`（L589-598: マルチアーキテクチャ対応・単一ブラウザ SSOT・ベースイメージ条件を追記）
    - `REQ-CON-001`（L635: Docker 実行基盤のマルチアーキテクチャ前提・環境別 `npm ci` 制約を追記）
  - `docs/02_basic_design/01_system_architecture.md`: ランタイム構成および新規 ADR（案A/案B 比較、`marp-cli` 推移的依存 `puppeteer-core@21.4.1` の `CHROME_PATH` 経路明記、後方互換廃止判断）
  - `docs/02_basic_design/03_external_interface_specification.md`: `ERR-ENV-004`（L612）の対象 I/F へ `export_to_pptx`（PPTX 変換 CLI 含む）を追加し、明示指定パス無効時 Fail-Closed・遅延評価仕様を追記
  - `docs/03_detail_design/03_program_specification.md`: `FN-SRV-001`（L109-142）を `scripts/resolve_browser.js` 共有仕様・遅延評価・`runMarpCliSafe()` 終了コード伝播へ改訂し、`pptx_converter/convert.js` も同期更新
  - `docs/00_project_charter/02_coding_standards.md`: L68-76 の `puppeteer.executablePath()` コード例を `resolveChromiumPath()` 例へ置換し、L81 の「環境差分に対して多重のフォールバック機構を設ける」を Fail-Closed 優先方針（明示指定無効時は即時失敗、未指定時のみ標準パス解決）へ改訂
  - `.agents/skills/ipa-system-architect/SKILL.md`: L73 の「多段階ブラウザ探索等」記述を単一ブラウザ SSOT・Fail-Closed 方針へ同期更新
  - `docs/04_test/01_test_specification.md` / `02_test_report.md`
  - `docs/05_traceability/01_traceability_matrix.md`
  - `README.md` / `CONTRIBUTING.md`
- **変更予定ファイル候補:**
  - `.devcontainer/Dockerfile`
  - `.devcontainer/devcontainer.json`
  - `docker-compose.yml`
  - `package.json`（`test:element-sizing` スクリプト追加）
  - `scripts/resolve_browser.js`（新規・ゼロ依存純 ESM 単一解決 SSOT）
  - `scripts/resolve_browser.d.ts`（新規・`scripts/resolve_browser.js` 用型宣言、`tsconfig.json` 無変更）
  - `src/index.ts`（遅延評価、`runMarpCliSafe()` 終了コード伝播、`[ERR-ENV-004]` 保持、不要 `import puppeteer` 削除確認）
  - `pptx_converter/convert.js`（`scripts/resolve_browser.js` 利用）
  - `tests/verify_toc_wrap.js`
  - `tests/verify_cover_title_overflow.js`
  - `tests/verify_element_sizing.js`
  - `tests/verify_mcp_path_traversal.js`（L377 旧コンテナキャッシュ除外規定削除）
  - `tests/test_multiarch_browser_config.py`（新規・5 環境変数一致・固定走査非残存・Fail-Closed 単体検証）
  - `.github/workflows/ci-multiarch.yml`（`HC-100-03` 案1承認により新設）
  - `docs/00_project_charter/02_coding_standards.md`
  - `.agents/skills/ipa-system-architect/SKILL.md`
- **回帰確認対象とする既存テスト 4 件:**
  - `tests/test_section_divider.py`（L45, L53, L315）
  - `tests/test_narrative_storyline_skill.py`（L185）
  - `tests/verify_worktree_mcp.js`（L49）
  - `tests/verify_blank_page_pdf_fix.js`（L84）
- **DB/外部IF変更の有無:** DB 変更なし。MCP ツール I/F 変更なし。コンテナ環境変数契約のみ正規化（`PUPPETEER_SKIP_CHROMIUM_DOWNLOAD` 廃止、`PUPPETEER_SKIP_DOWNLOAD` / `PUPPETEER_EXECUTABLE_PATH` 統一）。`ERR-ENV-004` の対象 I/F へ `export_to_pptx` を追加。
- **確認済みの外部イメージ・依存事実（2026-12-30 実測）:**
  - `mcr.microsoft.com/devcontainers/javascript-node:1-22-bookworm`: `linux/amd64` および `linux/arm64` 対応
  - `ghcr.io/github/github-mcp-server:latest`: `linux/amd64` および `linux/arm64` 対応
  - `package-lock.json` の現行 Puppeteer バージョン: `24.43.1`（`engines.node: ">=18"`）
  - `package-lock.json` には `@marp-team/marp-cli@3.4.0` の推移的依存 `puppeteer-core@21.4.1` が存在する
  - `scripts/autonomous_gui_server.py`: `GET /healthz`（L4974）、`GET /api/v1/daemon/status`（L5038）、`GET /api/v1/overview`（L5158）
  - `scripts/autonomous_daemon.py`: `--simulate-workers`（L11380）
- **人間確認事項（確定済み）:**
  - `HC-100-01`: **案B 確定**（apt 版 Chromium 一本化・`PUPPETEER_SKIP_DOWNLOAD=true`・`PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium`）
  - `HC-100-02`: **案1 確定**（明示指定契約・無効時即時 `[ERR-ENV-004]` Fail-Closed・`puppeteer.executablePath()` と旧キャッシュ走査を完全廃止）
  - `HC-100-03`: **案1 確定**（`.github/workflows/ci-multiarch.yml` 新設＋手動再検証チェックリスト併設）
  - `HC-100-04`: **案2 確定**（Linux ARM64 は「動く見込みだが未検証」表記で先行クローズし、ARM64 実測 8 項目は別 PBI へ切り出し）
- **バックログ切り出し予定:**
  - `PBI-091`（`HC-100-04` 案2）: Linux ARM64 実機／CI（`ubuntu-24.04-arm`）全 8 項目完走検証と「検証済み」昇格
  - `PBI-092`（`SHOULD-4`）: `.devcontainer/Dockerfile` L25-57 に列挙された個別共有ライブラリ（`libasound2`, `libgcc1` 等）の将来 Debian リリース向け棚卸し
  - `PBI-093`（`REV-PBI-090-SB-01` `SHOULD-1`）: `tests/verify_pptx_export.js` の公式デッキ 21 枚 TOC 分割・Mermaid ページ期待値乖離是正

## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)

- **追加・更新した要件ID:** `REQ-NFR-001`, `REQ-NFR-006`, `REQ-CON-001`
- **追加・更新した設計書/モジュールID:** `MOD-SRV-001`, `MOD-PPT-001`, `MOD-INF-001`, `ADR-018`, `ERR-ENV-004`, `FN-SRV-001`, `FN-SRV-014`, `DOC-GOV-002`（`02_coding_standards.md`）, `.agents/skills/ipa-system-architect/SKILL.md`
- **追加・更新したテストID:** `TEST-UT-079`, `TEST-IT-060`, `TEST-ST-073`（結果ID: `TRS-UT-079-R01`, `TRS-IT-060-R01`, `TRS-ST-073-R01`）
- **Stage A 補助レビュー:**
  - 第 1 回（`REV-PBI-090-SA-01` / `ROLE-ARCH`）: `REJECT`（`MUST` 3 件・`HUMAN-CHECK` 4 件・`SHOULD` 4 件・`NITS` 2 件）→ `MUST-1`〜`MUST-3`・`SHOULD-1`〜`SHOULD-3`・`NITS-1`〜`NITS-2` を反映し、`SHOULD-4` を切り出し予定へ記録済み。
  - 第 2 回（`REV-PBI-090-SA-02` / `ROLE-ARCH`）: `ESCALATE`（`MUST` 0 件・`HUMAN-CHECK` 4 件・未処理 `SHOULD` 0 件・`NITS` 2 件）。Docker 内 `review-gate` および `validate-doc --doc-type pbi` ともに `PASS`（違反 0 件）。
  - 人間承認（2026-12-30 JST）: `HC-100-01`=案B、`HC-100-02`=案1、`HC-100-03`=案1、`HC-100-04`=案2 として確定し Stage B 移行承認済み。
- **Stage B 最終独立レビュー:**
  - 第 1 回（`REV-PBI-090-SB-01` / `ROLE-QA`）: `REJECT`（`MUST` 2 件・`HUMAN-CHECK` 0 件・`SHOULD` 2 件・`NITS` 4 件）→ `MUST-1`（RTM §2.2 集計 `363/363/0`・`212/212/0`）・`MUST-2`（`TRS-ST-073-R01` の `[B6-RTM]` 後検証結果反映）・`SHOULD-1`（`PBI-093` 切り出し）・`SHOULD-2`（`--no-github-fetch --no-sync-origin-main` 明示付与）・`NITS-1`/`NITS-2` を是正済み。
  - 第 2 回（`REV-PBI-090-SB-02` / `ROLE-QA`）: **`PASS`**（`MUST` 0 件・`HUMAN-CHECK` 0 件・`SHOULD` 0 件・`NITS` 3 件、審査対象 40 桁 SHA: `fcc8f32a60ad9562d31ab6534df4efaa17aaa967`）。`docs/backlog/done/` へ移動確定済み。
