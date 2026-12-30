---
id: DOC-GOV-002
title: コーディング規約
doc_type: standard
version: 1.2.0
status: Approved
date: 2026-12-30
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - coding-standards
  - typescript
  - css
  - marp
  - governance
---

# 1 本書の位置づけ

## 1.1 目的

本プロジェクトで開発および保守される全ソースコードに対する統一的な記述規範を定める。

## 1.2 記述対象

記述対象は [[03_documentation_standard#2.1 図書一覧|図書一覧]] の本書の行に従う。

## 1.3 記述対象外と参照先

- 図書体系および共通記述構文: [[03_documentation_standard#1 本書の位置づけ|設計図書記述標準]]
- ID体系およびコード内追跡タグ規則: [[04_id_numbering_rules#4.3 ソースコードへの追跡タグ|ID附番規則]]
- プログラム仕様: [[03_program_specification#1 本書の位置づけ|プログラム仕様書]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-11-04 | PBI-016 | 規約 DOC-GOV-003 準拠への再編 |
| 1.1.0 | 2026-12-03 | PBI-029 | 2.1 命名規則へ生成AI運用時の7区分コミットメッセージ規約を追記 |
| 1.2.0 | 2026-12-30 | PBI-094 | 3.4 Bash スクリプト規約（`set -euo pipefail`・全変数クォート・Fail-Closed・Q-09遵守）を追記 |

# 2 共通規約

## 2.1 命名規則

| 識別子種別 | 規則 | 例 |
| :--- | :--- | :--- |
| ファイル名 (TS/JS) | `kebab-case` または `camelCase` | `index.ts`, `convert.js` |
| ファイル名 (CSS) | `kebab-case` | `business-slide-theme.css` |
| クラス名・型名 | `PascalCase` | `McpServer`, `SlideDeck` |
| 関数名・メソッド名 | `camelCase`（動詞開始） | `generateMarpMarkdown` |
| 変数名・引数名 | `camelCase` | `pageTitle`, `leftContent` |
| 定数名 (グローバル) | `UPPER_SNAKE_CASE` | `ROOT_DIR`, `SLIDES_DIR` |
| CSSクラス名 | `kebab-case` | `.columns-2`, `.table-1` |
| CSSカスタムプロパティ | `--kebab-case` | `--primary-color` |
| MCPツール名 | `snake_case` | `generate_slide_deck` |
| Gitブランチ名 | `{種別}/{アカウントまたはAI名}/issue-{番号}/{説明}` | `feat/antigravity-2.0/issue-2/github-standard-templates` |
| Worktreeディレクトリ名 | `{種別}_{アカウントまたはAI名}_issue-{番号}_{説明}` | `fix_antigravity-2.0_issue-8_worktree-branch-naming-compliance` |
| コミットメッセージ（生成AI通常） | `[{A-Plan\|B1-Req\|B2-Arch\|B3-Detail\|B4-Impl\|B5-Test\|B6-RTM}]{feat\|fix\|docs\|refactor\|test\|chore}: {概要日本語}` | `[B4-Impl]feat: commit-msgフックを新規実装` |
| コミットメッセージ（変更なし） | `[{A-Plan\|B1-Req\|B2-Arch\|B3-Detail\|B4-Impl\|B5-Test\|B6-RTM}]chore: N/A {変更がない理由の説明}` | `[B2-Arch]chore: N/A 変更不要のため方式設計の更新なし` |

## 2.2 コメント規則

1. **全行直上平易コメント規則**:
   実行コードおよび宣言の全行に対して、その直上の行に平易な日本語による説明コメント（`// ...` または `/* ... */`）を付与する。
2. **意図の明文化**:
   処理の内容だけでなく理由を記載する。
3. **記述例**:
```typescript
// 単一SSOTモジュール経由でChromium実行バイナリパスを解決します
const chromePath = resolveChromiumPath();
// 解決済みパスをMarp CLI向け環境変数へ設定します
process.env.CHROME_PATH = chromePath;
```

## 2.3 エラー処理

1. 外部からの入力データはバリデーションを行い、不正値に対してはエラーメッセージを返却する。
2. 実行環境・ブラウザパス等の明示指定値が無効な場合は暗黙フォールバックせず即時 Fail-Closed で失敗させ、未指定時のみ単一の標準解決契約（`scripts/resolve_browser.js` 等）を適用する。
3. `try-catch` 節において、意図的な握りつぶしを除き、エラー内容を記録する。

# 3 言語別規約

## 3.1 TypeScriptおよびJavaScript

1. **モジュール形式**:
   ES Modules（`import` / `export`）を使用する。
2. **型定義**:
   `any` 型の使用を禁止する。未確定の外部入力には `unknown` を用い、Zodスキーマで型を検証する。
3. **非同期処理**:
   `async` / `await` を使用する。
4. **不変性**:
   変数宣言は `const` を基本とし、再代入が必要な場合のみ `let` を使用する。

## 3.2 CSS

1. **変数駆動設計**:
   色、余白、フォントサイズ等の設定値は、ハードコードせず `:root` で定義されたCSS変数を参照する。
2. **Marp特有の階層構造の維持**:
   スライドのルート要素は `section` とする。
3. **サイズ単位**:
   フォントサイズは `pt` 単位、レイアウト余白や幅は `px` または `%`、`calc()` を使用する。

## 3.3 Markdown

1. **見出しアンカー規則の遵守**:
   表紙（`#` タイトル、`##` サブタイトル）、通常スライド（`#` ページタイトル、`##` 主張、`###` 図表タイトル、`####` 本文、`#####` 出典、`######` コピーライト）の見出し構造に従う。
2. **共通ディレクティブ**:
   フロントマターに `marp: true`, `theme: business-slide`, `size: 4:3`（または `16:9`）, `paginate: true` を指定する。

## 3.4 Bash スクリプト（ops/oci/*.sh 等）

1. **厳格実行モード必須**: 冒頭に `#!/usr/bin/env bash` および `set -euo pipefail` を必ず記載する。
2. **変数展開のクォート強制**: すべての変数参照を二重クォート（`"$VAR"`）で囲み、空白・特殊文字による意図しない分割・展開を防ぐ。
3. **Fail-Closed および一時領域清掃**: 必須コマンド・設定・検証が失敗した場合は黙って続行せず明示エラーを標準エラー出力へ出して非ゼロ終了する。一時ディレクトリを作成した場合は `trap` で終了時に確実に削除する。
4. **全行直上平易コメントと Q-09 遵守**: 処理意図を示す直上コメントを記載し、アカウント固有 ID・IP・トークン・ホスト固有絶対パスを一切含めない。

# 4 追跡タグの記載

## 4.1 タグの書式と位置

1. 関数・クラス・プログラムの実装箇所の直上コメントに `@spec <ID>` を記載する。
2. テストコードのテスト単位の直上コメントに `@test <ID>` を記載する。
3. 追跡タグの記述詳細は [[04_id_numbering_rules#4.3 ソースコードへの追跡タグ|ソースコードへの追跡タグ]] に従う。
