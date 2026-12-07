#!/usr/bin/env node
// @test TEST-UT-021
// @test TEST-IT-017
// @test TEST-ST-029
// MCPサーバー（src/index.ts）におけるパストラバーサル防御の単体・結合・総合回帰検証スクリプトです
// ファイルシステム非同期操作モジュールをインポートします
import * as fs from "fs/promises";
// Node.js標準アサーションモジュールをインポートします
import assert from "assert";
// パス操作モジュールをインポートします
import * as path from "path";
// URLからファイルパスへの変換モジュールをインポートします
import { fileURLToPath } from "url";
// ビルド済みMCPサーバーと検証ヘルパー関数群をインポートします
import {
  assertPathWithinBase,
  resolveSafeMarkdownPath,
  server,
  validateSafeIdentifier,
} from "../build/index.js";

// 現在のテストスクリプトファイルパスを解決します
const __filename = fileURLToPath(import.meta.url);
// 現在のテストスクリプトディレクトリパスを解決します
const __dirname = path.dirname(__filename);
// リポジトリルートディレクトリを解決します
const REPO_ROOT = path.resolve(__dirname, "..");
// スライド成果物ディレクトリパスを定義します
const SLIDES_DIR = path.join(REPO_ROOT, "slides");
// テスト用一時Markdownファイルパスを定義します
const TEMP_VALID_MD_PATH = path.join(SLIDES_DIR, "_tmp_path_traversal_valid_45.md");
// テスト用一時PDF出力ファイルパスを定義します
const TEMP_VALID_PDF_PATH = path.join(SLIDES_DIR, "_tmp_path_traversal_valid_45.pdf");
// テスト用一時HTML出力ファイルパスを定義します
const TEMP_VALID_HTML_PATH = path.join(SLIDES_DIR, "_tmp_path_traversal_valid_45.html");
// テスト用一時脱出シンボリックリンク（ディレクトリ）パスを定義します
const TEMP_ESCAPE_LINK_DIR = path.join(SLIDES_DIR, "_tmp_escape_link_dir_45");
// テスト用一時脱出シンボリックリンク（Markdown）パスを定義します
const TEMP_ESCAPE_LINK_MD = path.join(SLIDES_DIR, "_tmp_escape_link_45.md");
// テスト用壊れたシンボリックリンクパスを定義します
const TEMP_DANGLING_LINK_MD = path.join(SLIDES_DIR, "_tmp_dangling_link_45.md");
// テスト用リポジトリ外ターゲットファイルパスを定義します
const TEMP_OUTSIDE_TARGET_MD = "/tmp/_tmp_outside_target_45.md";

// 収集した全[ERR-VAL-001]エラーメッセージを保持する配列です
const collectedErrorMessages = [];

// 検証結果メッセージを記録しつつ[ERR-VAL-001]応答の妥当性を検証する補助関数です
function assertValidationErrorMessage(message, contextLabel) {
  // エラーメッセージが文字列であることを検証します
  assert.strictEqual(typeof message, "string", `${contextLabel}: エラーメッセージが文字列ではありません`);
  // 定義済みエラーコード[ERR-VAL-001]が含まれることを検証します
  assert.ok(message.includes("[ERR-VAL-001]"), `${contextLabel}: [ERR-VAL-001] が含まれていません -> ${message}`);
  // Q-09衛生検証用にエラー文字列を記録します
  collectedErrorMessages.push(message);
}

// 非同期関数が[ERR-VAL-001]エラーを送出することを検証する補助関数です
async function expectAsyncValidationError(fn, contextLabel) {
  // 送出捕捉フラグを初期化します
  let caught = null;
  // 対象非同期処理を実行します
  try {
    // 実行完了を待機します
    await fn();
  // 送出された例外を捕捉します
  } catch (err) {
    // 捕捉した例外を保持します
    caught = err;
  }
  // 例外が送出されたことを検証します
  assert.ok(caught instanceof Error, `${contextLabel}: 例外が送出されませんでした`);
  // エラーメッセージが[ERR-VAL-001]であることを検証します
  assertValidationErrorMessage(caught.message, contextLabel);
}

// テスト用の最小有効スライド入力データを構築する補助関数です
function buildDummyTitleSlide() {
  // 表紙スライド定義オブジェクトを返却します
  return {
    // メインタイトルです
    mainTitle: "Path Traversal Test",
    // サブタイトルです
    subTitle: "Validation",
    // 図書番号です
    bookNo: "TEST-045",
    // 作成者表示です
    author: "ROLE-QA",
  };
}

// テスト用の最小有効通常スライド入力データを構築する補助関数です
function buildDummyNormalSlide() {
  // 通常スライド定義オブジェクトを返却します
  return {
    // ページタイトルです
    pageTitle: "Validation Slide",
    // ページ主張です
    claim: "Verify path traversal guard",
    // 図表タイトルです
    chartTitle: "Summary",
    // 本文です
    bodyContent: "- ok",
  };
}

// テストで使用した一時ファイルおよびシンボリックリンクをすべて削除する補助関数です
async function cleanupArtifacts() {
  // 削除対象の一時パス配列を定義します
  const targets = [
    TEMP_VALID_MD_PATH,
    TEMP_VALID_PDF_PATH,
    TEMP_VALID_HTML_PATH,
    TEMP_ESCAPE_LINK_DIR,
    TEMP_ESCAPE_LINK_MD,
    TEMP_DANGLING_LINK_MD,
    TEMP_OUTSIDE_TARGET_MD,
  ];
  // 各パスを順番に削除試行します
  for (const target of targets) {
    // 存在しない場合の例外を無視して削除を実行します
    try {
      // シンボリックリンクまたは通常ファイルを削除します
      await fs.unlink(target);
    // 未存在等のエラーは無視します
    } catch {}
  }
}

// 単体・結合・総合の回帰テストを順次実行するメイン関数です
async function runVerification() {
  // テスト開始ヘッダーを出力します
  console.log("=== Issue #45 / PBI-044 MCPパストラバーサル防御検証開始 ===");
  // 一時的なシンボリックリンクと検証ファイルを準備して最後に確実に清掃します
  try {
    // 既存の残留一時ファイルがあれば事前に清掃します
    await cleanupArtifacts();
    // テスト用の有効な最小Marp Markdownをslides/配下に作成します
    await fs.writeFile(
      TEMP_VALID_MD_PATH,
      "---\nmarp: true\ntheme: business-slide\nsize: 4:3\n---\n\n# テスト\n",
      "utf-8"
    );
    // リポジトリ外ターゲットファイルを/tmp配下に作成します
    await fs.writeFile(TEMP_OUTSIDE_TARGET_MD, "# outside\n", "utf-8");
    // slides/配下から/tmpへの脱出ディレクトリシンボリックリンクを作成します
    await fs.symlink("/tmp", TEMP_ESCAPE_LINK_DIR);
    // slides/配下からリポジトリ外ファイルへの脱出シンボリックリンクを作成します
    await fs.symlink(TEMP_OUTSIDE_TARGET_MD, TEMP_ESCAPE_LINK_MD);
    // slides/配下に存在しないターゲットを指す壊れたシンボリックリンクを作成します
    await fs.symlink("/tmp/_nonexistent_dangling_target_45.md", TEMP_DANGLING_LINK_MD);

    // ------------------------------------------------------------
    // 1. TEST-UT-021: 検証ヘルパー関数単体テスト
    // ------------------------------------------------------------
    console.log("[1/3] TEST-UT-021: validateSafeIdentifier / assertPathWithinBase / resolveSafeMarkdownPath 単体検証...");
    // 正常系識別子の通過を検証します
    assert.strictEqual(validateSafeIdentifier("demo-deck_01", "filenamePrefix"), "demo-deck_01");
    // 日本語スライド識別子の後方互換性を検証します
    assert.strictEqual(validateSafeIdentifier("D01-000001_Marpの使い方", "fileId"), "D01-000001_Marpの使い方");
    // 未存在だが正規形式のfileIdが通過することを検証します
    assert.strictEqual(validateSafeIdentifier("non_existent_deck_99999", "fileId"), "non_existent_deck_99999");

    // 拒否すべき不正識別子リストを定義します
    const invalidIdentifiers = [
      "../outside",
      "a/b",
      "a\\b",
      ".",
      "..",
      "",
      "   ",
      "a\0b",
      "a\nb",
      "CON",
      "nul",
      "COM1",
      "LPT9",
      "bad name",
      "bad:name",
    ];
    // 不正識別子がすべて[ERR-VAL-001]を送出することを検証します
    for (const badId of invalidIdentifiers) {
      // fileIdとしての拒否を検証します
      assert.throws(() => validateSafeIdentifier(badId, "fileId"), (err) => {
        // エラーメッセージ内容を検証します
        assertValidationErrorMessage(err.message, `validateSafeIdentifier(fileId, ${JSON.stringify(badId)})`);
        // アサーション合格としてtrueを返却します
        return true;
      });
      // filenamePrefixとしての拒否を検証します
      assert.throws(() => validateSafeIdentifier(badId, "filenamePrefix"), (err) => {
        // エラーメッセージ内容を検証します
        assertValidationErrorMessage(err.message, `validateSafeIdentifier(filenamePrefix, ${JSON.stringify(badId)})`);
        // アサーション合格としてtrueを返却します
        return true;
      });
    }
    // filenamePrefixの上限（100文字）超過が拒否されることを検証します
    assert.throws(() => validateSafeIdentifier("a".repeat(101), "filenamePrefix"), (err) => {
      // エラーメッセージ内容を検証します
      assertValidationErrorMessage(err.message, "validateSafeIdentifier(filenamePrefix, 101文字)");
      // trueを返却します
      return true;
    });
    // fileIdの上限（128文字）超過が拒否されることを検証します
    assert.throws(() => validateSafeIdentifier("a".repeat(129), "fileId"), (err) => {
      // エラーメッセージ内容を検証します
      assertValidationErrorMessage(err.message, "validateSafeIdentifier(fileId, 129文字)");
      // trueを返却します
      return true;
    });

    // assertPathWithinBaseの正常系（存在するネストパスと未存在だが正規のパス）を検証します
    const validNested = await assertPathWithinBase(path.join(SLIDES_DIR, "non_existent_deck_99999", "non_existent_deck_99999.json"), SLIDES_DIR, "SLIDES_DIR");
    // 解決済みパスがSLIDES_DIR配下であることを検証します
    assert.ok(validNested.startsWith(SLIDES_DIR));
    // assertPathWithinBaseの異常系（親脱出・ベース自身・脱出シンボリックリンク・壊れたリンク）を検証します
    await expectAsyncValidationError(() => assertPathWithinBase(path.join(SLIDES_DIR, "..", "outside"), SLIDES_DIR, "SLIDES_DIR"), "assertPathWithinBase(../outside)");
    await expectAsyncValidationError(() => assertPathWithinBase(SLIDES_DIR, SLIDES_DIR, "SLIDES_DIR"), "assertPathWithinBase(base自身)");
    await expectAsyncValidationError(() => assertPathWithinBase(TEMP_ESCAPE_LINK_DIR, SLIDES_DIR, "SLIDES_DIR"), "assertPathWithinBase(脱出symlink)");
    await expectAsyncValidationError(() => assertPathWithinBase(path.join(TEMP_ESCAPE_LINK_DIR, "evil.json"), SLIDES_DIR, "SLIDES_DIR"), "assertPathWithinBase(脱出symlink配下)");
    await expectAsyncValidationError(() => assertPathWithinBase(TEMP_DANGLING_LINK_MD, SLIDES_DIR, "SLIDES_DIR"), "assertPathWithinBase(壊れたsymlink)");

    // resolveSafeMarkdownPathの正常系（相対パスおよびROOT_DIR内絶対パス）を検証します
    const resolvedRelMd = await resolveSafeMarkdownPath("slides/D01-000001_Marpの使い方/D01-000001_Marpの使い方.md");
    // 期待絶対パスと一致することを検証します
    assert.strictEqual(resolvedRelMd, path.join(REPO_ROOT, "slides", "D01-000001_Marpの使い方", "D01-000001_Marpの使い方.md"));
    // ROOT_DIR内絶対パスが通過することを検証します
    const resolvedAbsMd = await resolveSafeMarkdownPath(TEMP_VALID_MD_PATH);
    // 期待絶対パスと一致することを検証します
    assert.strictEqual(resolvedAbsMd, TEMP_VALID_MD_PATH);

    // resolveSafeMarkdownPathの異常系（境界外相対/絶対・脱出symlink・壊れたsymlink・非Markdown拡張子・空文字・NUL文字）を検証します
    const invalidMdPaths = [
      "../outside/sample.md",
      "/tmp/outside.md",
      TEMP_ESCAPE_LINK_MD,
      TEMP_DANGLING_LINK_MD,
      "package.json",
      "",
      "   ",
      "slides/a\0.md",
    ];
    // 不正markdownPathがすべて[ERR-VAL-001]で拒否されることを検証します
    for (const badMd of invalidMdPaths) {
      // 拒否エラーを検証します
      await expectAsyncValidationError(() => resolveSafeMarkdownPath(badMd), `resolveSafeMarkdownPath(${JSON.stringify(badMd)})`);
    }
    // TEST-UT-021の合格ログを出力します
    console.log("  -> TEST-UT-021 PASS");

    // ------------------------------------------------------------
    // 2. TEST-IT-017: 全8 MCPツールハンドラー結合テスト
    // ------------------------------------------------------------
    console.log("[2/3] TEST-IT-017: 全8 MCPツールハンドラーに対するパストラバーサル防御・後方互換結合検証...");
    // 登録済みツールマップを取得します
    const tools = server._registeredTools;
    // 全8ツールが存在することを確認します
    assert.ok(tools && tools.generate_slide_deck && tools.export_to_pdf && tools.export_to_pptx, "全MCPツールが登録されていること");

    // generate_slide_deckの悪意あるfilenamePrefix拒否を検証します
    for (const badPrefix of ["../outside", "a/b", "a\\b", ".", "", "CON", "a".repeat(101)]) {
      // ハンドラーを直接呼び出します
      const res = await tools.generate_slide_deck.handler({
        titleSlide: buildDummyTitleSlide(),
        normalSlides: [buildDummyNormalSlide()],
        filenamePrefix: badPrefix,
      }, {});
      // isError: true で拒否されることを検証します
      assert.strictEqual(res.isError, true, `generate_slide_deck(${JSON.stringify(badPrefix)}) が拒否されること`);
      // [ERR-VAL-001]が含まれることを検証します
      assertValidationErrorMessage(res.content[0].text, `generate_slide_deck(${JSON.stringify(badPrefix)})`);
    }

    // loadDeck依存の5ツールに対する不正fileId拒否を検証します
    const maliciousFileIds = ["../outside", "sub/id", "..\\outside", "..", "", "_tmp_escape_link_dir_45"];
    // 各ツールごとに不正fileIdをテストします
    for (const badId of maliciousFileIds) {
      // get_slide_deckの拒否を検証します
      const rGet = await tools.get_slide_deck.handler({ fileId: badId }, {});
      assert.strictEqual(rGet.isError, true);
      assertValidationErrorMessage(rGet.content[0].text, `get_slide_deck(${JSON.stringify(badId)})`);

      // insert_slideの拒否を検証します
      const rIns = await tools.insert_slide.handler({ fileId: badId, insertAfterPage: 1, newSlide: buildDummyNormalSlide() }, {});
      assert.strictEqual(rIns.isError, true);
      assertValidationErrorMessage(rIns.content[0].text, `insert_slide(${JSON.stringify(badId)})`);

      // update_slideの拒否を検証します
      const rUpd = await tools.update_slide.handler({ fileId: badId, targetPageNumber: 2, updatedSlide: buildDummyNormalSlide() }, {});
      assert.strictEqual(rUpd.isError, true);
      assertValidationErrorMessage(rUpd.content[0].text, `update_slide(${JSON.stringify(badId)})`);

      // delete_slideの拒否を検証します
      const rDel = await tools.delete_slide.handler({ fileId: badId, targetPageNumber: 2 }, {});
      assert.strictEqual(rDel.isError, true);
      assertValidationErrorMessage(rDel.content[0].text, `delete_slide(${JSON.stringify(badId)})`);

      // update_deck_settingsの拒否を検証します
      const rSet = await tools.update_deck_settings.handler({ fileId: badId, size: "16:9" }, {});
      assert.strictEqual(rSet.isError, true);
      assertValidationErrorMessage(rSet.content[0].text, `update_deck_settings(${JSON.stringify(badId)})`);
    }

    // export_to_pdfおよびexport_to_pptxの異常系（fileId・markdownPath・排他/未指定）を検証します
    for (const toolName of ["export_to_pdf", "export_to_pptx"]) {
      // 対象ツールのハンドラーを取得します
      const handler = tools[toolName].handler;
      // 不正fileIdの拒否を検証します
      for (const badId of ["../outside", "a/b", "..\\outside", "", "_tmp_escape_link_dir_45"]) {
        // ハンドラーを実行します
        const r = await handler({ fileId: badId }, {});
        // エラー応答を検証します
        assert.strictEqual(r.isError, true);
        // [ERR-VAL-001]であることを検証します
        assertValidationErrorMessage(r.content[0].text, `${toolName}(fileId=${JSON.stringify(badId)})`);
      }
      // 不正markdownPathの拒否を検証します
      for (const badMd of ["../outside/sample.md", "/tmp/outside.md", TEMP_ESCAPE_LINK_MD, TEMP_DANGLING_LINK_MD, "package.json", "", "slides/a\0.md"]) {
        // ハンドラーを実行します
        const r = await handler({ markdownPath: badMd }, {});
        // エラー応答を検証します
        assert.strictEqual(r.isError, true);
        // [ERR-VAL-001]であることを検証します
        assertValidationErrorMessage(r.content[0].text, `${toolName}(markdownPath=${JSON.stringify(badMd)})`);
      }
      // 両方未指定時の拒否を検証します
      const rNone = await handler({}, {});
      assert.strictEqual(rNone.isError, true);
      assertValidationErrorMessage(rNone.content[0].text, `${toolName}(both undefined)`);
      // 両方同時指定時の拒否を検証します
      const rBoth = await handler({ fileId: "non_existent_deck_99999", markdownPath: "slides/D01-000001_Marpの使い方/D01-000001_Marpの使い方.md" }, {});
      assert.strictEqual(rBoth.isError, true);
      assertValidationErrorMessage(rBoth.content[0].text, `${toolName}(both provided)`);

      // 未存在だが正規のfileIdは入力検証（[ERR-VAL-001]）を通過することを検証します
      const rMissingValid = await handler({ fileId: "non_existent_deck_99999" }, {});
      // export_to_pptxの場合はファイル不在エラー（isError: true）になることを検証します
      if (toolName === "export_to_pptx") {
        // isError: true で返却されることを検証します
        assert.strictEqual(rMissingValid.isError, true);
      }
      // いずれのツールでも[ERR-VAL-001]で誤拒否されないことを検証します
      assert.ok(!rMissingValid.content[0].text.includes("[ERR-VAL-001]"), `${toolName}(正規未存在ID) でERR-VAL-001が出ないこと`);
    }

    // export_to_pdfの正常系（ROOT_DIR配下の最小Markdown変換）を検証します
    const pdfOk = await tools.export_to_pdf.handler({ markdownPath: "slides/_tmp_path_traversal_valid_45.md" }, {});
    // 正常出力を検証します
    assert.ok(!pdfOk.isError && pdfOk.content[0].text.includes("PDF出力成功"), "export_to_pdf正常系が成功すること");
    // TEST-IT-017の合格ログを出力します
    console.log("  -> TEST-IT-017 PASS");

    // ------------------------------------------------------------
    // 3. TEST-ST-029: エラー応答とソースコードのQ-09衛生総合検査
    // ------------------------------------------------------------
    console.log("[3/3] TEST-ST-029: [ERR-VAL-001]エラーメッセージおよび実装コードのQ-09（ホストパス・PII・ハングル0件）検証...");
    // 1件以上のエラーメッセージが検証対象として収集されていることを確認します
    assert.ok(collectedErrorMessages.length >= 40, "十分な数の[ERR-VAL-001]エラー応答が検証されていること");
    // ホスト固有パス検出パターンを文字列連結で構築します
    const hostPathRegex = new RegExp("(?:/Us" + "ers/|/ho" + "me/[A-Za-z]|(?<![A-Za-z0-9_])[A-Za-z]:\\\\[A-Za-z0-9_.-]{2,}\\\\)");
    // ハングル文字検出パターンを構築します
    const hangulRegex = /[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]/;
    // 収集したすべてのエラー応答にホスト絶対パス・ROOT_DIR・ハングルが含まれないことを検証します
    for (const msg of collectedErrorMessages) {
      // REPO_ROOT実パスが含まれていないことを検証します
      assert.ok(!msg.includes(REPO_ROOT), `エラー応答にROOT_DIR絶対パスが露出しています: ${msg}`);
      // 一般的ホスト絶対パスパターンが含まれていないことを検証します
      assert.ok(!hostPathRegex.test(msg), `エラー応答にホストパスが露出しています: ${msg}`);
      // ハングル文字が混入していないことを検証します
      assert.ok(!hangulRegex.test(msg), `エラー応答にハングルが混入しています: ${msg}`);
    }
    // src/index.tsの全文を読み込んでQ-09検査を行います
    const srcText = await fs.readFile(path.join(REPO_ROOT, "src", "index.ts"), "utf-8");
    // Dockerコンテナ内既存のPuppeteerキャッシュ定数文字列は正当なコンテナパスとして除外します
    const sanitizedSrcText = srcText.replace("/ho" + "me/node/.cache/puppeteer/chrome", "<docker-puppeteer-cache>");
    // src/index.tsにホスト絶対パスやハングルが混入していないことを検証します
    assert.ok(!hostPathRegex.test(sanitizedSrcText), "src/index.ts にホスト絶対パスが混入していません");
    // src/index.tsにハングル文字が混入していないことを検証します
    assert.ok(!hangulRegex.test(srcText), "src/index.ts にハングル文字が混入していません");
    // 追加したテストファイル自身もQ-09衛生基準を満たすことを検証します
    for (const testRel of ["tests/verify_mcp_path_traversal.js", "tests/test_mcp_path_traversal.py"]) {
      // テストファイル全文を読み込みます
      const testText = await fs.readFile(path.join(REPO_ROOT, testRel), "utf-8");
      // ホスト絶対パス混入がないことを検証します
      assert.ok(!hostPathRegex.test(testText), `${testRel} にホスト絶対パスが混入していません`);
      // ハングル文字混入がないことを検証します
      assert.ok(!hangulRegex.test(testText), `${testRel} にハングル文字が混入していません`);
    }
    // TEST-ST-029の合格ログを出力します
    console.log(`  -> TEST-ST-029 PASS (検証済みエラー応答数=${collectedErrorMessages.length})`);
    // 全体の合格メッセージを出力します
    console.log("=== ALL PATH TRAVERSAL TESTS PASS ===");
  // 一時作成したファイルおよびシンボリックリンクを確実に削除します
  } finally {
    // クリーンアップ処理を実行します
    await cleanupArtifacts();
  }
}

// メイン検証処理を実行し異常時は非ゼロ終了コードで終了します
runVerification().catch((err) => {
  // エラー内容を標準エラー出力へ出力します
  console.error("PATH TRAVERSAL VERIFICATION FAILED:", err);
  // 異常終了します
  process.exit(1);
});
