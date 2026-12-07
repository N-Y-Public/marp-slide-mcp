// Model Context Protocol (MCP) SDK からサーバー本体クラスをインポートします
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
// 標準入出力（stdio）を使用したトランスポート層をインポートします
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
// データスキーマ定義およびバリデーション用のZodライブラリをインポートします
import { z } from "zod";
// 非同期ファイルシステム操作モジュールをインポートします
import * as fs from "fs/promises";
// ファイルパス操作モジュールをインポートします
import * as path from "path";
// ユニークID生成用の暗号化モジュールをインポートします
import crypto from "crypto";
// ESモジュールにおけるURLとファイルパスの相互変換関数をインポートします
import { fileURLToPath } from "url";
// 子プロセスを非同期実行するためのモジュールをインポートします
import { execFile } from "child_process";
// コールバック関数をPromise化するためのユーティリティをインポートします
import { promisify } from "util";
// Marp Coreライブラリ（Markdownからスライドを生成するエンジン）をインポートします
import { Marp } from "@marp-team/marp-core";
// ヘッドレスブラウザ制御用のPuppeteerをインポートします
import puppeteer from "puppeteer";
// Marpのカスタムエンジン設定をインポートします
// @ts-ignore
import marpConfig from "../marp.config.js";

// Marp CLI および Headless Chromium のサンドボックス制約回避フラグを確実に有効化します
if (!process.env.CHROME_NO_SANDBOX) {
  // 環境変数 CHROME_NO_SANDBOX を 1 に設定します
  process.env.CHROME_NO_SANDBOX = "1";
}

// @spec FN-SRV-001 INT-SRV-011 resolveChromiumPath
// CHROME_PATH が未設定の場合は Puppeteer のブラウザパスまたはシステム Chromium を自動補完します
if (!process.env.CHROME_PATH) {
  // Puppeteer 内蔵のブラウザパス取得を試みます
  try {
    // 実行可能ブラウザパスを取得します
    const pPath = puppeteer.executablePath();
    // 同期ファイルシステムモジュールをインポートします
    const fsSync = await import("fs");
    // パスが存在するか確認します
    if (fsSync.existsSync(pPath)) {
      // 環境変数 CHROME_PATH に設定します
      process.env.CHROME_PATH = pPath;
    }
  // 例外時は握りつぶして次の候補を探索します
  } catch (e) {}

  // 未設定の場合、Linux 環境（Docker Dev Container等）の Chromium パスを探索します
  if (!process.env.CHROME_PATH) {
    // キャッシュディレクトリの走査を試みます
    try {
      // 同期ファイルシステムモジュールをインポートします
      const fsSync = await import("fs");
      // Puppeteer のキャッシュベースディレクトリパスです
      const cacheBase = "/home/node/.cache/puppeteer/chrome";
      // ディレクトリが存在する場合
      if (fsSync.existsSync(cacheBase)) {
        // 保存されているバージョン一覧を取得します
        const versions = fsSync.readdirSync(cacheBase);
        // 各バージョンディレクトリを走査します
        for (const v of versions) {
          // Chrome 実行バイナリのパス候補を構築します
          const candidate = path.join(cacheBase, v, "chrome-linux64", "chrome");
          // 候補ファイルが存在する場合
          if (fsSync.existsSync(candidate)) {
            // 環境変数 CHROME_PATH に設定します
            process.env.CHROME_PATH = candidate;
            // 探索ループを終了します
            break;
          }
        }
      }
      // システム標準の Chromium パスが存在する場合はそれをフォールバックとして採用します
      if (!process.env.CHROME_PATH && process.platform === "linux" && fsSync.existsSync("/usr/bin/chromium")) {
        // 環境変数 CHROME_PATH に設定します
        process.env.CHROME_PATH = "/usr/bin/chromium";
      }
    // 探索失敗時は例外をキャッチします
    } catch (e) {}
  }
}

// 現在の実行ファイルパスを取得します
const __filename = fileURLToPath(import.meta.url);
// 現在の実行ディレクトリパスを取得します
const __dirname = path.dirname(__filename);
// プロジェクトルートディレクトリの絶対パスを解決します
const ROOT_DIR = path.resolve(__dirname, "..");
// スライド成果物を保存するベースディレクトリパス（slides/）です
const SLIDES_DIR = path.join(ROOT_DIR, "slides");
// 生成されたスライド成果物を保存する出力ディレクトリパスです（互換性維持用）
const OUTPUT_DIR = path.join(ROOT_DIR, "output");
// fileIdおよびfilenamePrefixで許可するUnicode安全識別子の正規表現です
const SAFE_IDENTIFIER_PATTERN = /^[\p{L}\p{N}_-]+$/u;
// Windows予約デバイス名（大小文字非区別）を検出する正規表現です
const WINDOWS_RESERVED_NAME_PATTERN = /^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$/i;
// NUL文字を含む制御文字（ASCII 0x00〜0x1f および 0x7f）を検出する正規表現です
const CONTROL_CHAR_PATTERN = /[\x00-\x1f\x7f]/;
// filenamePrefixの最大許容文字数です
const MAX_FILENAME_PREFIX_LENGTH = 100;
// fileIdの最大許容文字数です
const MAX_FILE_ID_LENGTH = 128;
// markdownPathで許可するファイル拡張子集合です
const ALLOWED_MARKDOWN_EXTENSIONS = new Set([".md", ".markdown"]);

// @spec FN-SRV-019 INT-SRV-020 validateSafeIdentifier
// 外部入力されたfileIdまたはfilenamePrefixが安全な識別子形式であることを検証する関数です
export function validateSafeIdentifier(value: string, fieldName: "fileId" | "filenamePrefix"): string {
  // フィールド種別に応じた最大許容文字数を決定します
  const maxLen = fieldName === "filenamePrefix" ? MAX_FILENAME_PREFIX_LENGTH : MAX_FILE_ID_LENGTH;
  // 文字列型・文字数範囲・許可文字集合・Windows予約デバイス名のすべてを検証します
  if (
    typeof value !== "string" ||
    value.length < 1 ||
    value.length > maxLen ||
    !SAFE_IDENTIFIER_PATTERN.test(value) ||
    WINDOWS_RESERVED_NAME_PATTERN.test(value)
  ) {
    // 入力生文字列やホストパスを露出せず定義済み入力検証エラーを送出します
    throw new Error(
      `[ERR-VAL-001] 不正な ${fieldName} が指定されました（使用可能文字: Unicode英数字・ハイフン・アンダースコア、最大${maxLen}文字、予約語不可）。`
    );
  }
  // 検証を通過した識別子文字列をそのまま返却します
  return value;
}

// @spec FN-SRV-020 INT-SRV-021 assertPathWithinBase
// 解決対象パスが許可ベースディレクトリ配下に厳密包含され、シンボリックリンク脱出がないことを検証する関数です
export async function assertPathWithinBase(targetPath: string, baseDir: string, boundaryLabel: string): Promise<string> {
  // 非文字列・空文字・NUL文字等の制御文字を入口で遮断します
  if (typeof targetPath !== "string" || targetPath.length === 0 || CONTROL_CHAR_PATTERN.test(targetPath)) {
    // ホスト絶対パスを露出せず境界検証エラーを送出します
    throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
  }
  // ベースディレクトリを正規化された絶対パスへ解決します
  const resolvedBase = path.resolve(baseDir);
  // 検証対象パスを正規化された絶対パスへ解決します
  const resolvedTarget = path.resolve(targetPath);
  // ベースディレクトリからの相対パスを算出して字句上の厳密包含を検証します
  const rel = path.relative(resolvedBase, resolvedTarget);
  // 同一ディレクトリ自身・親脱出・他ドライブ絶対パスの場合は拒否します
  if (
    rel === "" ||
    rel === ".." ||
    rel.startsWith(`..${path.sep}`) ||
    rel.startsWith("../") ||
    rel.startsWith("..\\") ||
    path.isAbsolute(rel)
  ) {
    // ホスト絶対パスを露出せず境界検証エラーを送出します
    throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
  }

  // ベースディレクトリのシンボリックリンク解決先を格納する変数です
  let realBase = "";
  // ベースディレクトリの実パス取得を試みます
  try {
    // ベースディレクトリのシンボリックリンクを展開した実パスを取得します
    realBase = await fs.realpath(resolvedBase);
  // エラー時の分岐です
  } catch (err: unknown) {
    // Node.jsファイルシステムエラーコードを取得します
    const code = (err as NodeJS.ErrnoException)?.code;
    // ベースディレクトリ自体が未作成（例: output/）の場合のみ字句検証通過済みパスを返却します
    if (code === "ENOENT") {
      // 未作成ベースディレクトリ配下の正規パスを返却します
      return resolvedTarget;
    }
    // その他の実パス解決失敗は境界検証エラーとして拒否します
    throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
  }

  // 相対パスを区切り文字で分割し空セグメントを除去します
  const segments = rel.split(/[\\/]+/).filter((seg) => seg.length > 0);
  // 走査中の現在パスをベースディレクトリで初期化します
  let currentPath = resolvedBase;
  // 最寄り既存親ディレクトリをベースディレクトリで初期化します
  let nearestExisting = resolvedBase;
  // 残余未存在セグメント開始位置を全セグメント数で初期化します
  let remainingStartIdx = segments.length;

  // 各パスセグメントを先頭から順に辿りシンボリックリンク脱出および壊れたリンクを検査します
  for (let i = 0; i < segments.length; i++) {
    // 次段セグメントを連結した検査パスを構築します
    currentPath = path.join(currentPath, segments[i]);
    // 現在のパスエントリに対するメタ情報取得を試みます
    try {
      // シンボリックリンク自体を判定するためlstatを実行します
      const stat = await fs.lstat(currentPath);
      // シンボリックリンクである場合はリンク先の境界包含を検証します
      if (stat.isSymbolicLink()) {
        // シンボリックリンクの解決先実パスを格納する変数です
        let resolvedSym = "";
        // シンボリックリンクのターゲット実パス解決を試みます
        try {
          // リンク先の実パスを取得します（壊れたリンク時はENOENTを送出します）
          resolvedSym = await fs.realpath(currentPath);
        // 壊れたシンボリックリンクや解決不能時は安全側で拒否します
        } catch {
          // シンボリックリンク脱出または壊れたリンクとして境界エラーを送出します
          throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
        }
        // 実ベースディレクトリからリンク先実パスへの相対パスを算出します
        const symRel = path.relative(realBase, resolvedSym);
        // リンク先が実ベースディレクトリ外へ脱出している場合は拒否します
        if (
          symRel === ".." ||
          symRel.startsWith(`..${path.sep}`) ||
          symRel.startsWith("../") ||
          symRel.startsWith("..\\") ||
          path.isAbsolute(symRel)
        ) {
          // 境界外シンボリックリンクとしてエラーを送出します
          throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
        }
      }
      // 存在するエントリを最寄り既存親ディレクトリとして更新します
      nearestExisting = currentPath;
    // エントリ未存在または非ディレクトリ途上時の分岐です
    } catch (err: unknown) {
      // 明示的に送出したERR-VAL-001エラーはそのまま再送出します
      if (err instanceof Error && err.message.includes("[ERR-VAL-001]")) {
        // 境界違反エラーを上位へ伝播します
        throw err;
      }
      // ファイルシステムエラーコードを取得します
      const code = (err as NodeJS.ErrnoException)?.code;
      // 対象パスが未作成（ENOENT/ENOTDIR）の場合は残余開始位置を記録して探索を終了します
      if (code === "ENOENT" || code === "ENOTDIR") {
        // 未存在セグメントの開始インデックスを記録します
        remainingStartIdx = i;
        // セグメント走査ループを終了します
        break;
      }
      // 予期しないファイルシステム状態も安全側で境界検証エラーとして拒否します
      throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
    }
  }

  // 最寄り既存親ディレクトリの展開済み実パスを格納する変数です
  let realAncestor = "";
  // 最寄り既存親ディレクトリの実パス取得を試みます
  try {
    // 既存祖先パスのシンボリックリンクを展開した実パスを取得します
    realAncestor = await fs.realpath(nearestExisting);
  // 解決失敗時は安全側で拒否します
  } catch {
    // 境界検証エラーを送出します
    throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
  }
  // 未存在の残余セグメント配列を切り出します
  const remainingSegments = segments.slice(remainingStartIdx);
  // 実パス解決済み祖先へ残余セグメントを再結合して実効パスを構築します
  const effectiveTarget = remainingSegments.length > 0 ? path.resolve(realAncestor, ...remainingSegments) : realAncestor;
  // 実ベースディレクトリから実効パスへの相対パスを算出します
  const realRel = path.relative(realBase, effectiveTarget);
  // 実効パスが実ベースディレクトリの厳密配下に収まっていない場合は拒否します
  if (
    realRel === "" ||
    realRel === ".." ||
    realRel.startsWith(`..${path.sep}`) ||
    realRel.startsWith("../") ||
    realRel.startsWith("..\\") ||
    path.isAbsolute(realRel)
  ) {
    // ホスト絶対パスを露出せず境界検証エラーを送出します
    throw new Error(`[ERR-VAL-001] 許可ディレクトリ（${boundaryLabel}）外のパス操作は許可されていません。`);
  }
  // すべての検証を通過した正規化済みパスを返却します
  return resolvedTarget;
}

// @spec FN-SRV-021 INT-SRV-022 resolveSafeMarkdownPath
// 外部入力されたmarkdownPathをROOT_DIR配下に安全解決し拡張子を検証する関数です
export async function resolveSafeMarkdownPath(markdownPath: string): Promise<string> {
  // 空文字・空白のみ・制御文字を含むmarkdownPathを拒否します
  if (typeof markdownPath !== "string" || markdownPath.trim().length === 0 || CONTROL_CHAR_PATTERN.test(markdownPath)) {
    // 定義済み入力検証エラーを送出します
    throw new Error("[ERR-VAL-001] 不正な markdownPath が指定されました（空文字・制御文字は使用できません）。");
  }
  // 絶対パスまたはROOT_DIR基準の相対パスを絶対パスへ正規化します
  const candidate = path.isAbsolute(markdownPath) ? path.resolve(markdownPath) : path.resolve(ROOT_DIR, markdownPath);
  // ROOT_DIR配下への厳密包含およびシンボリックリンク脱出防御を検証します
  const safePath = await assertPathWithinBase(candidate, ROOT_DIR, "ROOT_DIR");
  // ファイル拡張子を小文字で取得します
  const ext = path.extname(safePath).toLowerCase();
  // 許可されたMarkdown拡張子（.md または .markdown）であるか検証します
  if (!ALLOWED_MARKDOWN_EXTENSIONS.has(ext)) {
    // 非許可拡張子として入力検証エラーを送出します
    throw new Error("[ERR-VAL-001] markdownPath には .md または .markdown ファイルのみ指定できます。");
  }
  // 検証を通過した安全なMarkdown絶対パスを返却します
  return safePath;
}

// @spec FN-SRV-010 INT-SRV-004 ensureOutputDir
// 出力先ディレクトリが存在しない場合に自動生成する関数です
async function ensureOutputDir(dirPath: string = SLIDES_DIR) {
  // ディレクトリ作成を試みます
  try {
    // 再帰的にディレクトリを作成します
    await fs.mkdir(dirPath, { recursive: true });
  // 既に存在する場合などの例外を安全に処理します
  } catch (e) {}
}

// 表紙（タイトルスライド）のデータ構造スキーマを定義します
const TitleSlideSchema = z.object({
  // メインタイトル（36pt）の文字列です
  mainTitle: z.string().describe("メインタイトル（36pt）"),
  // サブタイトル（20pt）の文字列です
  subTitle: z.string().describe("サブタイトル（20pt）"),
  // 資料の図書番号または管理番号です
  bookNo: z.string().describe("図書番号"),
  // 発表者の所属・氏名・制作元等の情報です
  author: z.string().describe("所属・氏名・制作元等"),
  // 資料の作成日（任意）です
  date: z.string().optional().describe("作成日・日付（任意）"),
  // 著作権・コピーライト表記です（デフォルト値: © 2026 N-Y-Public）
  copyright: z.string().default("© 2026 N-Y-Public").describe("コピーライト"),
  // 資料の機密区分です（デフォルト値: CONFIDENTIAL）
  confidentiality: z.string().default("CONFIDENTIAL").describe("機密指定"),
});

// 2段組（左右2カラム）レイアウト用のデータスキーマを定義します
const TwoColumnContentSchema = z.object({
  // 左カラムに配置するMarkdownコンテンツです
  leftContent: z.string().describe("左カラムのMarkdownコンテンツ（テキスト、箇条書き、Mermaid図、コードブロック等）"),
  // 右カラムに配置するMarkdownコンテンツです
  rightContent: z.string().describe("右カラムのMarkdownコンテンツ（テキスト、箇条書き、Mermaid図、コードブロック等）"),
});

// 画像横並びグリッドレイアウト用の画像単体スキーマを定義します
const ImageGridItemSchema = z.object({
  // 画像ファイルの相対/絶対パスまたはWeb URLです
  imagePath: z.string().describe("画像ファイルのパスまたはURL（例: '../slides/sample.svg'）"),
  // 画像の下部に表示するキャプションテキスト（任意）です
  caption: z.string().optional().describe("画像下部に表示するタイトル/キャプション"),
  // 画像の代替テキスト（アクセシビリティ対応）です
  alt: z.string().optional().describe("画像の代替テキスト"),
});

// 中見出しスライドに含めるページタイトル項目のスキーマを定義します
const SectionPageItemSchema = z.object({
  // ページタイトル文字列です
  title: z.string().describe("ページタイトル"),
  // リンク先のスライドページ番号（任意）です
  pageNumber: z.number().int().positive().optional().describe("リンク先ページ番号（1始まり）"),
});

// 中見出しのレイアウトパターン種別を定義します
const SectionDividerPatternEnum = z.enum([
  // 当該章のタイトルのみが大きく中央左寄せに記述されるタイプです
  "title-only",
  // 当該章のタイトルと、属するページタイトル一覧が箇条書きされるタイプです
  "title-and-pages",
  // 全章のタイトル一覧が箇条書きされ、当該章は太字、他章は薄色で表示されるタイプです
  "all-chapters",
  // 全章タイトル一覧に加え、当該章の下にのみ属するページタイトル一覧が箇条書きされるタイプです
  "all-chapters-and-pages",
]);

// 中見出しスライドのデータ構造スキーマを定義します
const SectionDividerSchema = z.object({
  // 中見出しのレイアウトパターンです
  pattern: SectionDividerPatternEnum.describe("中見出しパターン"),
  // 当該章のタイトルです
  chapterTitle: z.string().describe("当該章のタイトル"),
  // 当該章に属するページタイトル配列（任意）です
  chapterPages: z.array(SectionPageItemSchema).optional().describe("当該章に属するページタイトル配列"),
  // 全章のタイトル配列（all-chapters系パターン用、任意）です
  allChapters: z.array(z.string()).optional().describe("全章のタイトル配列"),
  // カレント章のインデックス（0始まり、任意）です
  currentChapterIndex: z.number().int().nonnegative().optional().describe("カレント章のインデックス（0始まり）"),
});

// 2枚目以降の通常コンテンツスライドのデータスキーマを定義します
const NormalSlideSchema = z.object({
  // ページタイトル（最大60文字）です
  pageTitle: z.string().max(60).describe("ページタイトル（60文字以内）"),
  // スライドの主要な主張（グレー帯部分、最大250文字）です
  claim: z.string().max(250).default(" ").describe("ページ主張（250文字以内。箇条書きも可。wide-content時は空文字または省略可）"),
  // 主張の補足タイトルまたは図表タイトル（最大60文字）です
  chartTitle: z.string().max(60).default(" ").describe("主張補足タイトル / 図表タイトル（60文字以内）"),
  // 本文Markdownコンテンツです（直接記述する場合に使用）
  bodyContent: z.string().max(1500).optional().describe("本文（直接Markdownを記述する場合。twoColumnsやimageGridを指定する場合は省略可）"),
  // 2段組レイアウト用の構造化コンテンツです
  twoColumns: TwoColumnContentSchema.optional().describe("2段組レイアウト用の構造化コンテンツ（指定時は自動でcolumns-2クラスと2カラムMarkdownが適用されます）"),
  // 画像横並びレイアウト用の画像配列です
  imageGrid: z.array(ImageGridItemSchema).optional().describe("画像横並びレイアウト用の画像配列（指定時は自動でimages-Nクラスと画像Markdownが適用されます）"),
  // 中見出し（セクションディバイダー）レイアウト用の構造化コンテンツです
  sectionDivider: SectionDividerSchema.optional().describe("中見出し（セクションディバイダー）レイアウト用の構造化コンテンツ"),
  // 図表の出典や脚注情報（任意）です
  source: z.string().optional().describe("図表出典（任意）"),
  // 著作権・コピーライト表記です（デフォルト値: © 2026 N-Y-Public）
  copyright: z.string().default("© 2026 N-Y-Public").describe("コピーライト"),
  // 機密区分表記です（デフォルト値: CONFIDENTIAL）
  confidentiality: z.string().default("CONFIDENTIAL").describe("機密指定"),
  // スライドに適用するカスタムCSSクラス配列です
  classes: z.array(z.string()).optional().describe(
    "適用するCSSクラス配列。例: ['wide-content', 'table-4', 'text-3']\n" +
    "レイアウト: 'wide-content', 'conversation-content', 'toc', 'columns-2' (2段組), 'images-2' (画像2枚並列), 'images-3' (画像3枚並列)\n" +
    "サイズ調整（1〜10段階。1が最大・標準、数字が大きいほど縮小、10が極小）: 'table-1'〜'table-10', 'text-1'〜'text-10', 'mermaid-1'〜'mermaid-10', 'img-1'〜'img-10', 'code-1'〜'code-10', 'claim-1'〜'claim-8' 等（従来の 'table-sm', 'dense' 等も互換維持）"
  ),
});

// スライドデッキ全体（表紙＋通常スライド群）のデータスキーマを定義します
const SlideDeckSchema = z.object({
  // スライドのアスペクト比（4:3 または 16:9、デフォルトは 4:3）です
  size: z.enum(["4:3", "16:9"]).default("4:3").optional().describe("スライドの比率（'4:3' または '16:9'。デフォルトは '4:3'）"),
  // 全ページ共通のヘッダーロゴ画像パスです
  logoPath: z.string().optional().describe("ヘッダーロゴ画像のパス"),
  // 表紙バナー画像（URL、相対パス、Base64 Data URI、または 'none'）です
  banner: z.string().optional().describe("表紙バナー画像の指定（Web URL、相対パス、Base64 Data URI、または 'none' でバナー非表示）"),
  // 全体のテーマカラー（例: '#1f497d', '#2e7d32'）です
  themeColor: z.string().optional().describe("スライドのテーマカラー（例: '#1f497d', '#2e7d32'）"),
  // 表紙スライドのデータです
  titleSlide: TitleSlideSchema,
  // 2枚目以降の通常スライド配列です
  normalSlides: z.array(NormalSlideSchema),
});

// スライドデッキのTypeScript型定義を推論します
type SlideDeck = z.infer<typeof SlideDeckSchema>;

// @spec FN-SRV-009 INT-SRV-019 resolveSectionDividerSlide
// 中見出しスライド（セクションディバイダー）の構造化定義からHTML本文および適用クラスを生成する関数です
export function resolveSectionDividerSlide(divider: z.infer<typeof SectionDividerSchema>): { bodyContent: string; classes: string[] } {
  // 基本クラス配列を初期化します
  const classes: string[] = ["section-divider"];
  // パターン種別に応じた専用クラスを追加します
  classes.push(`pattern-${divider.pattern}`);
  // 生成するHTML本文の行配列を初期化します
  const lines: string[] = [];

  // 1. title-only パターンの場合
  if (divider.pattern === "title-only") {
    // 章タイトルコンテナの開始タグを追加します
    lines.push('<div class="chapter-header-main">');
    // テーマ共通のh1-h6隠蔽ルールを回避するためdivタグで章タイトルの大見出し要素を追加します
    lines.push(`  <div class="chapter-title">${divider.chapterTitle}</div>`);
    // 章タイトルコンテナの終了タグを追加します
    lines.push("</div>");
  // 2. title-and-pages パターンの場合
  } else if (divider.pattern === "title-and-pages") {
    // 章タイトルコンテナの開始タグを追加します
    lines.push('<div class="chapter-header-main">');
    // テーマ共通のh1-h6隠蔽ルールを回避するためdivタグで章タイトルの大見出し要素を追加します
    lines.push(`  <div class="chapter-title">${divider.chapterTitle}</div>`);
    // 章タイトルコンテナの終了タグを追加します
    lines.push("</div>");
    // ページ一覧が存在する場合
    if (divider.chapterPages && divider.chapterPages.length > 0) {
      // ページ一覧リストの開始タグを追加します
      lines.push('<ul class="chapter-pages-list">');
      // 各ページ項目を走査します
      for (const p of divider.chapterPages) {
        // ページ番号の有無に応じてリンクHTMLタグまたはプレーンテキストを生成します
        const linkHtml = p.pageNumber !== undefined ? `<a href="#${p.pageNumber}">${p.title}</a>` : p.title;
        // リスト項目タグを追加します
        lines.push(`  <li>${linkHtml}</li>`);
      }
      // ページ一覧リストの終了タグを追加します
      lines.push("</ul>");
    }
  // 3. all-chapters パターンの場合
  } else if (divider.pattern === "all-chapters") {
    // 全章タイトル配列を取得します
    const chapters = divider.allChapters || (divider.chapterTitle ? [divider.chapterTitle] : []);
    // カレント章のインデックスを解決します
    const currIdx = divider.currentChapterIndex !== undefined ? divider.currentChapterIndex : chapters.indexOf(divider.chapterTitle);
    // 全章一覧リストの開始タグを追加します
    lines.push('<ul class="all-chapters-list">');
    // 各章を走査します
    for (let i = 0; i < chapters.length; i++) {
      // 章タイトルを取得します
      const ch = chapters[i];
      // カレント章であるか判定します
      if (i === currIdx || ch === divider.chapterTitle) {
        // カレント章は強調リスト項目として追加します
        lines.push(`  <li class="active-chapter"><strong>${ch}</strong></li>`);
      // 他の章である場合
      } else {
        // 他章は薄色リスト項目として追加します
        lines.push(`  <li class="dim">${ch}</li>`);
      }
    }
    // 全章一覧リストの終了タグを追加します
    lines.push("</ul>");
  // 4. all-chapters-and-pages パターンの場合
  } else if (divider.pattern === "all-chapters-and-pages") {
    // 全章タイトル配列を取得します
    const chapters = divider.allChapters || (divider.chapterTitle ? [divider.chapterTitle] : []);
    // カレント章のインデックスを解決します
    const currIdx = divider.currentChapterIndex !== undefined ? divider.currentChapterIndex : chapters.indexOf(divider.chapterTitle);
    // 全章一覧リストの開始タグを追加します
    lines.push('<ul class="all-chapters-list">');
    // 各章を走査します
    for (let i = 0; i < chapters.length; i++) {
      // 章タイトルを取得します
      const ch = chapters[i];
      // カレント章であるか判定します
      if (i === currIdx || ch === divider.chapterTitle) {
        // カレント章の開始タグを追加します
        lines.push('  <li class="active-chapter">');
        // カレント章タイトルを太字タグで追加します
        lines.push(`    <strong>${ch}</strong>`);
        // 当該章に属するページ一覧が存在する場合
        if (divider.chapterPages && divider.chapterPages.length > 0) {
          // サブページ一覧リストの開始タグを追加します
          lines.push('    <ul class="chapter-pages-list">');
          // 各ページ項目を走査します
          for (const p of divider.chapterPages) {
            // ページ番号の有無に応じてリンクHTMLタグまたはプレーンテキストを生成します
            const linkHtml = p.pageNumber !== undefined ? `<a href="#${p.pageNumber}">${p.title}</a>` : p.title;
            // リスト項目タグを追加します
            lines.push(`      <li>${linkHtml}</li>`);
          }
          // サブページ一覧リストの終了タグを追加します
          lines.push("    </ul>");
        }
        // カレント章の終了タグを追加します
        lines.push("  </li>");
      // 他の章である場合
      } else {
        // 他章は薄色リスト項目として追加します
        lines.push(`  <li class="dim">${ch}</li>`);
      }
    }
    // 全章一覧リストの終了タグを追加します
    lines.push("</ul>");
  }

  // 結合されたHTML本文とクラス配列を返却します
  return { bodyContent: lines.join("\n"), classes };
}

// @spec FN-SRV-011 INT-SRV-001 resolveSlideContent
// スライド本文およびクラスの解決（構造化データと直接指定の統合）を行う関数です
export function resolveSlideContent(slide: z.infer<typeof NormalSlideSchema>): { bodyContent: string; classes: string[] } {
  // 指定されたクラス配列をコピーして初期化します
  let classes = slide.classes ? [...slide.classes] : [];
  // 本文文字列を取得します
  let body = slide.bodyContent || "";

  // 中見出し（セクションディバイダー）レイアウトが指定されている場合
  if (slide.sectionDivider) {
    // 中見出し解決関数を実行して本文とクラスを生成します
    const resolvedDivider = resolveSectionDividerSlide(slide.sectionDivider);
    // 本文を中見出しコンテンツで設定します
    body = resolvedDivider.bodyContent;
    // 生成された各クラスを走査します
    for (const cls of resolvedDivider.classes) {
      // 未登録クラスであれば追加します
      if (!classes.includes(cls)) {
        // クラス配列へ追加します
        classes.push(cls);
      }
    }
  // 2段組（左右2カラム）レイアウトが指定されている場合
  } else if (slide.twoColumns) {
    // 2カラム用クラスが未付与であれば追加します
    if (!classes.includes("columns-2") && !classes.includes("layout-2col")) {
      // columns-2 クラスを追加します
      classes.push("columns-2");
    }
    // 左カラムの各行をインデント整形します
    const leftLines = slide.twoColumns.leftContent.trim().split("\n").map((l, idx) => idx === 0 ? l : `  ${l}`).join("\n");
    // 右カラムの各行をインデント整形します
    const rightLines = slide.twoColumns.rightContent.trim().split("\n").map((l, idx) => idx === 0 ? l : `  ${l}`).join("\n");
    // 左右カラムをMarkdownの箇条書き構造として結合します
    body = `- ${leftLines}\n\n- ${rightLines}`;
  // 画像横並びグリッドレイアウトが指定されている場合
  } else if (slide.imageGrid && slide.imageGrid.length > 0) {
    // 画像枚数をカウントします
    const count = slide.imageGrid.length;
    // 枚数に応じたCSSクラス名を決定します（2〜4枚は専用クラス、それ以外は共通行クラス）
    const imgClass = count >= 2 && count <= 4 ? `images-${count}` : "images-row";
    // 画像配置クラスが未指定であれば追加します
    if (!classes.some(c => c.startsWith("images-"))) {
      // クラス配列に追加します
      classes.push(imgClass);
    }
    // 各画像をMarkdown画像記法に整形して結合します
    body = slide.imageGrid.map(item => {
      // 代替テキストを取得します
      const alt = item.alt || "";
      // キャプションが存在する場合は太字テキストを付与します
      const cap = item.caption ? `\n  **${item.caption}**` : "";
      // 箇条書き画像構文として整形します
      return `- ![${alt}](${item.imagePath})${cap}`;
    // 段落ごとに空行で区切ります
    }).join("\n\n");
  }

  // ページタイトルの前後空白を除去して小文字化した文字列を取得します
  const normalizedTitle = slide.pageTitle.trim().toLowerCase();
  // ページタイトルが目次に該当するか判定します
  const isTocTitle = normalizedTitle === "目次" || normalizedTitle === "table of contents";
  // 本文および構造化コンテンツがすべて空であるか判定します
  const isBodyEmpty = !body.trim() && !slide.twoColumns && (!slide.imageGrid || slide.imageGrid.length === 0);
  // 目次タイトルかつ本文が空で、tocクラスが未指定の場合は自動付与します
  if (isTocTitle && isBodyEmpty && !classes.includes("toc")) {
    // 自動目次生成用のtocクラスを追加します
    classes.push("toc");
  }

  // 解決された本文とクラス配列を返却します
  return { bodyContent: body, classes };
}

// @spec FN-SRV-012 INT-SRV-002 generateMarpMarkdown
// スライドデッキ構造化データからMarp形式のMarkdownテキストを生成する関数です
export function generateMarpMarkdown(deck: SlideDeck): string {
  // ヘッダーロゴ指定がある場合はMarpのheaderディレクティブを生成します
  const headerDirective = deck.logoPath ? `\nheader: '![](${deck.logoPath})'` : "";
  
  // スタイル定義（テーマカラー & バナー）のCSSプロパティ配列を初期化します
  const rootStyles: string[] = [];
  // テーマカラーが指定されている場合
  if (deck.themeColor) {
    // --primary-color CSS変数を定義します
    rootStyles.push(`  --primary-color: ${deck.themeColor};`);
  }
  // バナー指定が存在する場合
  if (deck.banner !== undefined && deck.banner !== null) {
    // 余白を除去します
    const trimmed = deck.banner.trim();
    // none の場合はバナー非表示プロパティを設定します
    if (trimmed.toLowerCase() === "none") {
      // バナー画像をnoneに設定します
      rootStyles.push(`  --banner-image: none;`);
    // url(...) 形式または data: 形式の場合
    } else if (trimmed.startsWith("url(") || trimmed.startsWith("data:")) {
      // 既にurl()で囲まれていればそのまま、data:ならurl()で囲みます
      const bannerVal = trimmed.startsWith("url(") ? trimmed : `url('${trimmed}')`;
      // --banner-image CSS変数を設定します
      rootStyles.push(`  --banner-image: ${bannerVal};`);
    // 相対パス等の場合はurl()形式に整形して設定します
    } else {
      // --banner-image CSS変数を設定します
      rootStyles.push(`  --banner-image: url('${trimmed}');`);
    }
  }
  // カスタムスタイル定義が存在する場合は :root ブロックを構築します
  const customStyles = rootStyles.length > 0 ? `\n\n:root {\n${rootStyles.join("\n")}\n}` : "";
  // 作成日が指定されている場合は日付セクション文字列を構築します
  const dateSection = deck.titleSlide.date ? `\n#### 作成日\n${deck.titleSlide.date}\n` : "";
  // アスペクト比の値を取得します（未指定時は 4:3）
  const sizeValue = deck.size || "4:3";

  // スライド冒頭のフロントマターおよび表紙スライドMarkdownを生成します
  let md = `---
marp: true
theme: business-slide
size: ${sizeValue}
paginate: true${headerDirective}
---

<style>
@import '../../themes/business-slide-theme.css';${customStyles}
</style>

<script defer src="../../themes/vendor/mermaid.min.js"></script>
<script defer src="../../themes/vendor/marp-mermaid-loader.js"></script>

# タイトル
${deck.titleSlide.mainTitle}

## サブタイトル
${deck.titleSlide.subTitle}

### 図書番号
${deck.titleSlide.bookNo}

### 所属・氏名・制作元等
${deck.titleSlide.author}
${dateSection}
###### コピーライト
${deck.titleSlide.copyright || "© 2026 N-Y-Public"}

###### 機密指定
${deck.titleSlide.confidentiality || "CONFIDENTIAL"}
`;

  // 通常スライドが1枚以上存在する場合のみ改ページ区切り線を出力します
  if (deck.normalSlides.length > 0) {
    // 次のスライドへ遷移するための改ページ区切り記号を追加します
    md += `\n---\n\n`;
  }

  // 2枚目以降の通常スライドを順次Markdownに追加します
  for (let i = 0; i < deck.normalSlides.length; i++) {
    // 現在の対象スライドを取得します
    const slide = deck.normalSlides[i];
    // 本文および適用クラスを解決します
    const { bodyContent, classes } = resolveSlideContent(slide);
    // クラス指定が存在する場合
    if (classes.length > 0) {
      // Marpクラスディレクティブを挿入します
      md += `<!-- _class: ${classes.join(" ")} -->\n\n`;
    }
    // スライド各セクションのMarkdownを組み立てます
    md += `# ページタイトル
${slide.pageTitle}

## ページ主張
${slide.claim || " "}

### 主張補足タイトル
${slide.chartTitle || " "}

#### 本文
${bodyContent}

##### 図表出典
${slide.source || " "}

###### コピーライト
${slide.copyright || "© 2026 N-Y-Public"}

###### 機密指定
${slide.confidentiality || "CONFIDENTIAL"}
`;
    // 最終スライドでなければ改ページ記号（---）を挿入します
    if (i < deck.normalSlides.length - 1) {
      // 改ページ記号を追加します
      md += `\n---\n`;
    }
  }
  // 完成したMarkdownテキストを返却します
  return md;
}

// MCP stdio 通信（JSON-RPC）の保護：ログ出力を stderr にリダイレクトします
console.log = (...args: any[]) => {
  // 標準エラー出力へログを書き出します
  process.stderr.write(args.map((a) => (typeof a === "object" ? JSON.stringify(a) : String(a))).join(" ") + "\n");
};
// infoログも同様に stderr へリダイレクトします
console.info = (...args: any[]) => {
  // 標準エラー出力へログを書き出します
  process.stderr.write(args.map((a) => (typeof a === "object" ? JSON.stringify(a) : String(a))).join(" ") + "\n");
};

// Marp CLI モジュールをインポートします
import { marpCli } from "@marp-team/marp-cli";

// @spec FN-SRV-013 INT-SRV-005 runMarpCliSafe
// Marp CLI 出力の安全実行ラッパー（stdout の完全保護）関数です
async function runMarpCliSafe(args: string[]): Promise<number> {
  // 元の stdout.write 関数を退避します
  const origStdoutWrite = process.stdout.write;
  // 安全な実行ブロックを開始します
  try {
    // marpCli 実行中のすべての stdout 出力を stderr にバイパスします
    process.stdout.write = ((chunk: any, encoding?: any, callback?: any) => {
      // 標準エラー出力へバイパスします
      return process.stderr.write(chunk, encoding, callback);
    // 型安全のためのキャストです
    }) as any;

    // Marp CLI を実行して終了コードを返却します
    return await marpCli(args);
  // エラー発生時のハンドリングです
  } catch (err) {
    // 標準エラー出力にエラー内容を書き込みます
    process.stderr.write(`marpCli error: ${err}\n`);
    // エラーを再スローします
    throw err;
  // 処理終了時のクリーンアップです
  } finally {
    // 退避していた元の stdout.write を復元します
    process.stdout.write = origStdoutWrite;
  }
}

// @spec FN-SRV-014 INT-SRV-006 renderMarkdownToHtmlAndPdf
// Marp CLI による公式高精度 PDF/HTML 出力関数です
async function renderMarkdownToHtmlAndPdf(mdFilepath: string, htmlFilepath: string, pdfFilepath: string) {
  // marp.config.js の絶対パスを解決します
  const configPath = path.join(ROOT_DIR, "marp.config.js");
  // business-slide-theme.css の絶対パスを解決します
  const themePath = path.join(ROOT_DIR, "themes", "business-slide-theme.css");

  // 1. PDF出力 (Marp CLI を安全に実行)
  await runMarpCliSafe([
    // 入力Markdownファイルパス
    mdFilepath,
    // カスタム設定ファイル引数
    "--config-file", configPath,
    // テーマスタイルシート引数
    "--theme-set", themePath,
    // HTMLタグの許可オプション
    "--html",
    // ローカルファイルアクセスの許可オプション
    "--allow-local-files",
    // PDF出力モード指定
    "--pdf",
    // 出力先ファイルパス引数
    "--output", pdfFilepath,
    // 非対話実行時の標準入力待機を防止するオプションです
    "--no-stdin",
  ]);

  // 2. HTML出力 (Marp CLI を安全に実行)
  await runMarpCliSafe([
    // 入力Markdownファイルパス
    mdFilepath,
    // カスタム設定ファイル引数
    "--config-file", configPath,
    // テーマスタイルシート引数
    "--theme-set", themePath,
    // HTMLタグの許可オプション
    "--html",
    // ローカルファイルアクセスの許可オプション
    "--allow-local-files",
    // 出力先ファイルパス引数
    "--output", htmlFilepath,
    // 非対話実行時の標準入力待機を防止するオプションです
    "--no-stdin",
  ]);
}

// execFileをPromise化した非同期実行関数を定義します
const execFileAsync = promisify(execFile);

// @spec FN-SRV-015 INT-SRV-007 renderMarkdownToPptx
// カスタムPPTXコンバーター（pptx_converter/convert.js）を安全に実行してPPTXを出力する関数です
async function renderMarkdownToPptx(mdFilepath: string, pptxFilepath: string) {
  // 入力Markdownファイルの存在確認を行います
  await fs.access(mdFilepath);
  // PPTX変換スクリプト（pptx_converter/convert.js）の絶対パスを解決します
  const converterScriptPath = path.join(ROOT_DIR, "pptx_converter", "convert.js");
  // 子プロセスとしてPPTX変換スクリプトを実行し、stdoutがMCP通信に混入しないよう分離します
  const { stdout, stderr } = await execFileAsync(
    // 現在のNode.js実行バイナリパスを指定します
    process.execPath,
    // 変換スクリプトパス、入力Markdownパス、出力PPTXパスを引数として渡します
    [converterScriptPath, mdFilepath, pptxFilepath],
    // プロジェクトルートを作業ディレクトリとし、バッファ上限を拡張します
    { cwd: ROOT_DIR, maxBuffer: 50 * 1024 * 1024 }
  );
  // 子プロセスの標準出力がある場合はMCPの標準エラー出力へ退避記録します
  if (stdout) {
    // 標準エラー出力へログを書き出します
    process.stderr.write(stdout);
  }
  // 子プロセスの標準エラー出力がある場合も標準エラー出力へ記録します
  if (stderr) {
    // 標準エラー出力へエラーログを書き出します
    process.stderr.write(stderr);
  }
}

// @spec FN-SRV-016 INT-SRV-008 saveDeckAndRebuild
// JSONマスター保存とPDF/HTML再ビルド共通処理関数です
async function saveDeckAndRebuild(fileId: string, deck: SlideDeck) {
  // 保存対象fileIdが安全な識別子形式であることを検証します
  const safeFileId = validateSafeIdentifier(fileId, "fileId");
  // 資料ごとの専用ディレクトリ（slides/<fileId>/）がSLIDES_DIR配下に収まることを検証します
  const deckDir = await assertPathWithinBase(path.join(SLIDES_DIR, safeFileId), SLIDES_DIR, "SLIDES_DIR");
  // 保存先JSONファイルパスを構築してSLIDES_DIR配下包含を検証します
  const jsonFilepath = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.json`), SLIDES_DIR, "SLIDES_DIR");
  // 保存先Markdownファイルパスを構築してSLIDES_DIR配下包含を検証します
  const mdFilepath = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.md`), SLIDES_DIR, "SLIDES_DIR");
  // 保存先PDFファイルパスを構築してSLIDES_DIR配下包含を検証します
  const pdfFilepath = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.pdf`), SLIDES_DIR, "SLIDES_DIR");
  // 保存先HTMLファイルパスを構築してSLIDES_DIR配下包含を検証します
  const htmlFilepath = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.html`), SLIDES_DIR, "SLIDES_DIR");

  // 境界検証通過後にのみ出力先ディレクトリを自動作成します
  await ensureOutputDir(deckDir);

  // 1. JSON保存（マスターデータ）
  await fs.writeFile(jsonFilepath, JSON.stringify(deck, null, 2), "utf-8");

  // 2. Markdown生成・保存
  const markdownContent = generateMarpMarkdown(deck);
  // Markdownファイルを出力先に保存します
  await fs.writeFile(mdFilepath, markdownContent, "utf-8");

  // 3. Marp CLI による HTML / PDF 生成
  await renderMarkdownToHtmlAndPdf(mdFilepath, htmlFilepath, pdfFilepath);

  // 各種生成パス情報をオブジェクトとして返却します
  return { fileId: safeFileId, deckDir, jsonFilepath, mdFilepath, pdfFilepath, htmlFilepath };
}

// @spec FN-SRV-017 INT-SRV-009 loadDeck
// 保存されたJSONマスターデータからスライドデッキを読み込む関数です
async function loadDeck(fileId: string): Promise<SlideDeck> {
  // 読込対象fileIdが安全な識別子形式であることを検証します
  const safeFileId = validateSafeIdentifier(fileId, "fileId");
  // 1. 専用ディレクトリ slides/<fileId>/<fileId>.json の境界包含をcatch外で事前検証します
  const primaryJson = await assertPathWithinBase(
    path.join(SLIDES_DIR, safeFileId, `${safeFileId}.json`),
    SLIDES_DIR,
    "SLIDES_DIR"
  );
  // 2. 従来の平坦配置 slides/<fileId>.json の境界包含をcatch外で事前検証します
  const fallbackSlides = await assertPathWithinBase(path.join(SLIDES_DIR, `${safeFileId}.json`), SLIDES_DIR, "SLIDES_DIR");
  // 3. 従来の output/<fileId>.json の境界包含をcatch外で事前検証します
  const fallbackOutput = await assertPathWithinBase(path.join(OUTPUT_DIR, `${safeFileId}.json`), OUTPUT_DIR, "OUTPUT_DIR");

  // 最終採用JSONパスを専用ディレクトリ優先で初期化します
  let jsonFilepath = primaryJson;
  // 専用ディレクトリ内の存在確認を試みます
  try {
    // ファイルへのアクセス可否を確認します
    await fs.access(jsonFilepath);
  // 見つからない場合は従来の平坦配置へフォールバックします
  } catch {
    // 平坦配置でのアクセス確認を試みます
    try {
      // ファイルへのアクセス可否を確認します
      await fs.access(fallbackSlides);
      // アクセス可能な場合はパスを更新します
      jsonFilepath = fallbackSlides;
    // それでも見つからない場合は従来のoutputディレクトリを参照します
    } catch {
      // outputディレクトリ配下のパスを設定します
      jsonFilepath = fallbackOutput;
    }
  }
  // JSONファイルを非同期で読み込みます
  const data = await fs.readFile(jsonFilepath, "utf-8");
  // JSONをパースして型キャストして返却します
  return JSON.parse(data) as SlideDeck;
}

// MCPサーバーインスタンスを新規作成して初期化します
const server = new McpServer({
  // サーバーの名称を定義します
  name: "custom-marp-deck-manager",
  // サーバーのバージョン番号を定義します
  version: "1.0.0",
});

// @spec FN-SRV-002 INT-SRV-012 generateSlideDeck
// 1. 新規スライドデッキ作成ツールを登録します
server.tool(
  // ツール名を指定します
  "generate_slide_deck",
  // ツールの説明文を記述します
  "スライド全体の構造化データを受け取り、新規にMarkdownとPDFを生成します。",
  // 引数パラメータのスキーマ定義です
  {
    // 表紙の入力スキーマです
    titleSlide: TitleSlideSchema.describe("表紙の情報"),
    // 2枚目以降のスライド配列スキーマです
    normalSlides: z.array(NormalSlideSchema).describe("2枚目以降の通常スライド配列"),
    // スライド比率の選択肢スキーマです
    size: z.enum(["4:3", "16:9"]).optional().describe("スライドの縦横比率（'4:3' または '16:9'。デフォルト: '4:3'）"),
    // 共通ヘッダーロゴのパススキーマです
    logoPath: z.string().optional().describe("共通ヘッダーロゴのパス（例: '../slides/N-Y-Public_Logo.jpg'）"),
    // テーマカラースキーマです
    themeColor: z.string().optional().describe("スライドのテーマカラー（HEX値またはCSS色指定。例: '#1f497d', '#2e7d32'）"),
    // ファイル名プレフィックススキーマです
    filenamePrefix: z.string().optional().describe("ファイル名プレフィックス"),
  },
  // ツールの実行ハンドラー関数です
  async ({ titleSlide, normalSlides, size, logoPath, themeColor, filenamePrefix }) => {
    // 処理ブロックを開始します
    try {
      // filenamePrefix指定時は安全識別子検証を行い、未指定時のみ既定値 'slide' を採用します
      const prefix = filenamePrefix === undefined ? "slide" : validateSafeIdentifier(filenamePrefix, "filenamePrefix");
      // ランダム文字列を付与したファイルIDを生成しfileId形式でも再検証します
      const fileId = validateSafeIdentifier(`${prefix}-${crypto.randomBytes(4).toString("hex")}`, "fileId");
      // デッキオブジェクトを構築します
      const deck: SlideDeck = { size: size || "4:3", logoPath, themeColor, titleSlide, normalSlides };
      // マスター保存とMarpレンダリングを実行します
      const res = await saveDeckAndRebuild(fileId, deck);

      // 実行結果レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{
          // テキスト種別です
          type: "text",
          // 成功メッセージと各種成果物パスです
          text: `スライド作成成功\n\nSlide ID: ${res.fileId}\nHTML: ${res.htmlFilepath}\nPDF: ${res.pdfFilepath}\nMarkdown: ${res.mdFilepath}\nJSON: ${res.jsonFilepath}`
        }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `作成エラー: ${e.message}` }], isError: true };
    }
  }
);

// @spec FN-SRV-003 INT-SRV-013 getSlideDeck
// 2. スライドデッキの構成確認ツールを登録します
server.tool(
  // ツール名を指定します
  "get_slide_deck",
  // ツールの説明文を記述します
  "指定IDのスライド構成（各ページ番号、タイトル、主張、本文、クラス、バナー設定等）を取得します。",
  // 引数パラメータのスキーマ定義です
  { fileId: z.string().describe("スライドID") },
  // ツールの実行ハンドラー関数です
  async ({ fileId }) => {
    // 処理ブロックを開始します
    try {
      // 入力されたfileIdが安全な識別子形式であることを検証します
      const safeFileId = validateSafeIdentifier(fileId, "fileId");
      // 指定されたIDのデッキデータをロードします
      const deck = await loadDeck(safeFileId);
      // スライド全体のサマリーオブジェクトを構築します
      const summary = {
        // スライドIDです
        slideId: safeFileId,
        // スライド比率です
        size: deck.size || "4:3",
        // ロゴパスです
        logoPath: deck.logoPath,
        // バナー指定です
        banner: deck.banner,
        // テーマカラーです
        themeColor: deck.themeColor,
        // 総ページ数です
        totalPages: deck.normalSlides.length + 1,
        // 表紙情報です
        titleSlide: deck.titleSlide,
        // 各スライドページの構成情報です
        pages: deck.normalSlides.map((s, idx) => ({
          // ページ番号（表紙が1のため +2）
          pageNumber: idx + 2,
          // ページタイトル
          pageTitle: s.pageTitle,
          // 主張テキスト
          claim: s.claim,
          // 図表タイトル
          chartTitle: s.chartTitle,
          // 適用クラス配列
          classes: s.classes,
          // 本文コンテンツ
          bodyContent: s.bodyContent,
          // 2段組コンテンツ
          twoColumns: s.twoColumns,
          // 画像グリッド
          imageGrid: s.imageGrid,
        })),
      };
      // 整形したJSONテキストをレスポンスとして返却します
      return { content: [{ type: "text", text: JSON.stringify(summary, null, 2) }] };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `取得エラー: ${e.message}` }], isError: true };
    }
  }
);

// @spec FN-SRV-004 INT-SRV-014 insertSlide
// 3. 指定位置へのスライド新規挿入ツールを登録します
server.tool(
  // ツール名を指定します
  "insert_slide",
  // ツールの説明文を記述します
  "指定ページ番号の後ろに新しいスライドを1枚挿入し、PDFを再ビルドします。",
  // 引数パラメータのスキーマ定義です
  {
    // 対象スライドIDです
    fileId: z.string().describe("対象のスライドID"),
    // 挿入位置のページ番号です
    insertAfterPage: z.number().describe("何ページ目の直後に挿入するか（表紙の直後なら1）"),
    // 挿入するスライドデータです
    newSlide: NormalSlideSchema.describe("挿入するスライドデータ"),
  },
  // ツールの実行ハンドラー関数です
  async ({ fileId, insertAfterPage, newSlide }) => {
    // 処理ブロックを開始します
    try {
      // 入力されたfileIdが安全な識別子形式であることを検証します
      const safeFileId = validateSafeIdentifier(fileId, "fileId");
      // デッキデータをロードします
      const deck = await loadDeck(safeFileId);
      // 配列内の挿入インデックスを算出します
      const targetIndex = Math.max(0, Math.min(insertAfterPage - 1, deck.normalSlides.length));
      // スライド配列に新しいスライドを挿入します
      deck.normalSlides.splice(targetIndex, 0, newSlide);
      // マスター保存とMarp再レンダリングを実行します
      const res = await saveDeckAndRebuild(safeFileId, deck);

      // 完了レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{ type: "text", text: `挿入完了（全${deck.normalSlides.length + 1}ページ）\nHTML: ${res.htmlFilepath}\nPDF: ${res.pdfFilepath}` }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `挿入エラー: ${e.message}` }], isError: true };
    }
  }
);

// @spec FN-SRV-005 INT-SRV-015 updateSlide
// 4. 指定ページ内容の更新・編集ツールを登録します
server.tool(
  // ツール名を指定します
  "update_slide",
  // ツールの説明文を記述します
  "指定ページ番号のスライド内容を更新し、PDFを再ビルドします。",
  // 引数パラメータのスキーマ定義です
  {
    // 対象スライドIDです
    fileId: z.string().describe("対象のスライドID"),
    // 編集対象のページ番号です
    targetPageNumber: z.number().describe("編集対象のページ番号（2以上）"),
    // 更新後のスライドデータです
    updatedSlide: NormalSlideSchema.describe("更新後のスライドデータ"),
  },
  // ツールの実行ハンドラー関数です
  async ({ fileId, targetPageNumber, updatedSlide }) => {
    // 処理ブロックを開始します
    try {
      // 入力されたfileIdが安全な識別子形式であることを検証します
      const safeFileId = validateSafeIdentifier(fileId, "fileId");
      // デッキデータをロードします
      const deck = await loadDeck(safeFileId);
      // 配列のインデックス番号を算出します（ページ番号 - 2）
      const targetIndex = targetPageNumber - 2;
      // 範囲外のページ番号が指定された場合はエラーを投げます
      if (targetIndex < 0 || targetIndex >= deck.normalSlides.length) {
        // 例外をスローします
        throw new Error(`指定ページ番号 ${targetPageNumber} が存在しません。`);
      }
      // 指定インデックスのスライド内容を上書き更新します
      deck.normalSlides[targetIndex] = updatedSlide;
      // マスター保存とMarp再レンダリングを実行します
      const res = await saveDeckAndRebuild(safeFileId, deck);

      // 完了レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{ type: "text", text: `${targetPageNumber}ページ目を更新しました。\nHTML: ${res.htmlFilepath}\nPDF: ${res.pdfFilepath}` }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `更新エラー: ${e.message}` }], isError: true };
    }
  }
);

// @spec FN-SRV-006 INT-SRV-016 deleteSlide
// 5. 指定ページのスライド削除ツールを登録します
server.tool(
  // ツール名を指定します
  "delete_slide",
  // ツールの説明文を記述します
  "指定ページ番号のスライドを削除し、PDFを再ビルドします。",
  // 引数パラメータのスキーマ定義です
  {
    // 対象スライドIDです
    fileId: z.string().describe("対象のスライドID"),
    // 削除対象のページ番号です
    targetPageNumber: z.number().describe("削除対象のページ番号（2以上）"),
  },
  // ツールの実行ハンドラー関数です
  async ({ fileId, targetPageNumber }) => {
    // 処理ブロックを開始します
    try {
      // 入力されたfileIdが安全な識別子形式であることを検証します
      const safeFileId = validateSafeIdentifier(fileId, "fileId");
      // デッキデータをロードします
      const deck = await loadDeck(safeFileId);
      // 配列のインデックス番号を算出します
      const targetIndex = targetPageNumber - 2;
      // 範囲外のページ番号が指定された場合はエラーを投げます
      if (targetIndex < 0 || targetIndex >= deck.normalSlides.length) {
        // 例外をスローします
        throw new Error(`指定ページ番号 ${targetPageNumber} が存在しません。`);
      }
      // 対象スライドを配列から削除します
      deck.normalSlides.splice(targetIndex, 1);
      // マスター保存とMarp再レンダリングを実行します
      const res = await saveDeckAndRebuild(safeFileId, deck);

      // 完了レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{ type: "text", text: `${targetPageNumber}ページ目を削除しました（全${deck.normalSlides.length + 1}ページ）。\nHTML: ${res.htmlFilepath}\nPDF: ${res.pdfFilepath}` }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `削除エラー: ${e.message}` }], isError: true };
    }
  }
);

// 6. デッキ全体設定（ロゴ・バナー・テーマカラー・表紙・比率）の更新ツールを登録します
server.tool(
  // ツール名を指定します
  "update_deck_settings",
  // ツールの説明文を記述します
  "スライドデッキ全体の設定（比率、ロゴ画像パス、表紙バナー、テーマカラー、表紙情報）を更新し、PDF/HTML/Markdownを再ビルドします。",
  // 引数パラメータのスキーマ定義です
  {
    // 対象スライドIDです
    fileId: z.string().describe("対象のスライドID"),
    // スライド比率です
    size: z.enum(["4:3", "16:9"]).optional().describe("スライドの縦横比率（'4:3' または '16:9'）"),
    // ヘッダーロゴ画像のパスです
    logoPath: z.string().optional().describe("ヘッダーロゴ画像のパス（例: '../slides/N-Y-Public_Logo.jpg'）"),
    // 表紙バナー画像です
    banner: z.string().optional().describe("表紙バナー画像の指定（Web URL、相対パス、Base64 Data URI、または 'none' でバナー非表示）"),
    // スライドのテーマカラーです
    themeColor: z.string().optional().describe("スライドのテーマカラー（例: '#1f497d'）"),
    // 表紙の情報オブジェクトです
    titleSlide: TitleSlideSchema.optional().describe("表紙の情報（更新する場合）"),
  },
  // ツールの実行ハンドラー関数です
  async ({ fileId, size, logoPath, banner, themeColor, titleSlide }) => {
    // 処理ブロックを開始します
    try {
      // 入力されたfileIdが安全な識別子形式であることを検証します
      const safeFileId = validateSafeIdentifier(fileId, "fileId");
      // デッキデータをロードします
      const deck = await loadDeck(safeFileId);
      // 各設定値が存在する場合のみ上書きします
      if (size !== undefined) deck.size = size;
      // ロゴパスを更新します
      if (logoPath !== undefined) deck.logoPath = logoPath;
      // バナー画像を更新します
      if (banner !== undefined) deck.banner = banner;
      // テーマカラーを更新します
      if (themeColor !== undefined) deck.themeColor = themeColor;
      // 表紙情報を更新します
      if (titleSlide !== undefined) deck.titleSlide = titleSlide;
      // マスター保存とMarp再レンダリングを実行します
      const res = await saveDeckAndRebuild(safeFileId, deck);

      // 完了レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{
          // テキスト種別です
          type: "text",
          // 成功メッセージと各種ファイルパスです
          text: `デッキ設定を更新しました。\nSlide ID: ${res.fileId}\nHTML: ${res.htmlFilepath}\nPDF: ${res.pdfFilepath}\nMarkdown: ${res.mdFilepath}\nJSON: ${res.jsonFilepath}`,
        }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `デッキ設定更新エラー: ${e.message}` }], isError: true };
    }
  }
);

// @spec FN-SRV-007 INT-SRV-017 exportToPdf
// 7. PDF出力専用ツールを登録します
server.tool(
  // ツール名を指定します
  "export_to_pdf",
  // ツールの説明文を記述します
  "指定したスライドIDまたはMarkdownファイルからPDF（およびHTML）を出力します。",
  // 引数パラメータのスキーマ定義です
  {
    // スライドIDです（任意）
    fileId: z.string().optional().describe("スライドID（例: 'slide-c71a2252'）"),
    // Markdownファイルパスです（任意）
    markdownPath: z.string().optional().describe("Markdownファイルの相対または絶対パス（fileId未指定時に使用）"),
  },
  // ツールの実行ハンドラー関数です
  async ({ fileId, markdownPath }) => {
    // 処理ブロックを開始します
    try {
      // fileId引数が明示指定されているか判定します
      const hasFileId = fileId !== undefined;
      // markdownPath引数が明示指定されているか判定します
      const hasMarkdownPath = markdownPath !== undefined;
      // 両方未指定の場合は入力検証エラーを送出します
      if (!hasFileId && !hasMarkdownPath) {
        // 定義済みエラーを送出します
        throw new Error("[ERR-VAL-001] fileId または markdownPath のいずれかを指定してください。");
      }
      // 両方同時指定された場合は排他エラーを送出します
      if (hasFileId && hasMarkdownPath) {
        // 定義済みエラーを送出します
        throw new Error("[ERR-VAL-001] fileId と markdownPath は同時に指定できません。");
      }

      // Markdownファイルパス変数を初期化します
      let targetMdPath = "";
      // PDFファイルパス変数を初期化します
      let targetPdfPath = "";
      // HTMLファイルパス変数を初期化します
      let targetHtmlPath = "";

      // スライドIDが指定された場合
      if (hasFileId) {
        // fileIdが安全な識別子形式であることを検証します
        const safeFileId = validateSafeIdentifier(fileId, "fileId");
        // slides/<fileId>/ 配下の専用ディレクトリ境界を事前検証します
        const deckDir = await assertPathWithinBase(path.join(SLIDES_DIR, safeFileId), SLIDES_DIR, "SLIDES_DIR");
        // 専用ディレクトリ配下のMarkdownパス境界を事前検証します
        const primaryMd = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.md`), SLIDES_DIR, "SLIDES_DIR");
        // 専用ディレクトリ配下のPDF出力パス境界を事前検証します
        const primaryPdf = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.pdf`), SLIDES_DIR, "SLIDES_DIR");
        // 専用ディレクトリ配下のHTML出力パス境界を事前検証します
        const primaryHtml = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.html`), SLIDES_DIR, "SLIDES_DIR");
        // 従来の output/ 配下候補の境界をcatch外で事前検証します
        const outputMd = await assertPathWithinBase(path.join(OUTPUT_DIR, `${safeFileId}.md`), OUTPUT_DIR, "OUTPUT_DIR");
        // output/ 配下PDF候補の境界を事前検証します
        const outputPdf = await assertPathWithinBase(path.join(OUTPUT_DIR, `${safeFileId}.pdf`), OUTPUT_DIR, "OUTPUT_DIR");
        // output/ 配下HTML候補の境界を事前検証します
        const outputHtml = await assertPathWithinBase(path.join(OUTPUT_DIR, `${safeFileId}.html`), OUTPUT_DIR, "OUTPUT_DIR");
        // 平坦な slides/ 配下候補の境界をcatch外で事前検証します
        const flatMd = await assertPathWithinBase(path.join(SLIDES_DIR, `${safeFileId}.md`), SLIDES_DIR, "SLIDES_DIR");
        // 平坦な slides/ 配下PDF候補の境界を事前検証します
        const flatPdf = await assertPathWithinBase(path.join(SLIDES_DIR, `${safeFileId}.pdf`), SLIDES_DIR, "SLIDES_DIR");
        // 平坦な slides/ 配下HTML候補の境界を事前検証します
        const flatHtml = await assertPathWithinBase(path.join(SLIDES_DIR, `${safeFileId}.html`), SLIDES_DIR, "SLIDES_DIR");

        // すべての境界検証通過後にのみ既定出力ディレクトリを確保します
        await ensureOutputDir();
        // 専用ディレクトリパスを初期候補として設定します
        targetMdPath = primaryMd;
        // 専用ディレクトリPDFパスを初期候補として設定します
        targetPdfPath = primaryPdf;
        // 専用ディレクトリHTMLパスを初期候補として設定します
        targetHtmlPath = primaryHtml;

        // 専用ディレクトリ内のMarkdown存在確認を試みます
        try {
          // Markdownファイルへのアクセス可否を確認します
          await fs.access(targetMdPath);
          // 出力先ディレクトリを確保します
          await ensureOutputDir(deckDir);
        // 存在しない場合は従来のoutputまたは平坦slidesディレクトリへフォールバックします
        } catch {
          // output配下のアクセス確認を試みます
          try {
            // ファイルへのアクセス可否を確認します
            await fs.access(outputMd);
            // output配下のMarkdownパスを採用します
            targetMdPath = outputMd;
            // output配下のPDFパスを設定します
            targetPdfPath = outputPdf;
            // output配下のHTMLパスを設定します
            targetHtmlPath = outputHtml;
          // outputにも存在しない場合は平坦なslidesディレクトリを参照します
          } catch {
            // 平坦slides配下のMarkdownパスを設定します
            targetMdPath = flatMd;
            // 平坦slides配下のPDFパスを設定します
            targetPdfPath = flatPdf;
            // 平坦slides配下のHTMLパスを設定します
            targetHtmlPath = flatHtml;
          }
        }
      // Markdownパスが直接指定された場合
      } else {
        // ROOT_DIR境界・シンボリックリンク・拡張子を検証してMarkdownパスを解決します
        targetMdPath = await resolveSafeMarkdownPath(markdownPath as string);
        // パスを要素分解します
        const parsed = path.parse(targetMdPath);
        // 入力Markdownと同階層のPDF出力パスもROOT_DIR配下であることを検証します
        targetPdfPath = await assertPathWithinBase(path.join(parsed.dir, `${parsed.name}.pdf`), ROOT_DIR, "ROOT_DIR");
        // 入力Markdownと同階層のHTML出力パスもROOT_DIR配下であることを検証します
        targetHtmlPath = await assertPathWithinBase(path.join(parsed.dir, `${parsed.name}.html`), ROOT_DIR, "ROOT_DIR");
        // 出力ディレクトリを確保します
        await ensureOutputDir();
      }

      // Marp CLI によるレンダリングを実行します
      await renderMarkdownToHtmlAndPdf(targetMdPath, targetHtmlPath, targetPdfPath);

      // 完了レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{
          // テキスト種別です
          type: "text",
          // 成功メッセージと各種パスです
          text: `PDF出力成功\n\nPDF: ${targetPdfPath}\nHTML: ${targetHtmlPath}\nMarkdown: ${targetMdPath}`,
        }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `PDF出力エラー: ${e.message}` }], isError: true };
    }
  }
);

// @spec FN-SRV-008 INT-SRV-018 exportToPptx
// 8. PPTX出力専用ツールを登録します
server.tool(
  // ツール名を指定します
  "export_to_pptx",
  // ツールの説明文を記述します
  "指定したスライドIDまたはMarkdownファイルからネイティブ編集可能なPowerPoint（.pptx）を出力します。",
  // 引数パラメータのスキーマ定義です
  {
    // スライドIDです（任意）
    fileId: z.string().optional().describe("スライドID（例: 'slide-c71a2252'）"),
    // Markdownファイルパスです（任意）
    markdownPath: z.string().optional().describe("Markdownファイルの相対または絶対パス（fileId未指定時に使用）"),
  },
  // ツールの実行ハンドラー関数です
  async ({ fileId, markdownPath }) => {
    // 処理ブロックを開始します
    try {
      // fileId引数が明示指定されているか判定します
      const hasFileId = fileId !== undefined;
      // markdownPath引数が明示指定されているか判定します
      const hasMarkdownPath = markdownPath !== undefined;
      // 両方未指定の場合は入力検証エラーを送出します
      if (!hasFileId && !hasMarkdownPath) {
        // 定義済みエラーを送出します
        throw new Error("[ERR-VAL-001] fileId または markdownPath のいずれかを指定してください。");
      }
      // 両方同時指定された場合は排他エラーを送出します
      if (hasFileId && hasMarkdownPath) {
        // 定義済みエラーを送出します
        throw new Error("[ERR-VAL-001] fileId と markdownPath は同時に指定できません。");
      }

      // Markdownファイルパス変数を初期化します
      let targetMdPath = "";
      // PPTXファイルパス変数を初期化します
      let targetPptxPath = "";

      // スライドIDが指定された場合
      if (hasFileId) {
        // fileIdが安全な識別子形式であることを検証します
        const safeFileId = validateSafeIdentifier(fileId, "fileId");
        // slides/<fileId>/ 配下の専用ディレクトリ境界を事前検証します
        const deckDir = await assertPathWithinBase(path.join(SLIDES_DIR, safeFileId), SLIDES_DIR, "SLIDES_DIR");
        // 専用ディレクトリ配下のMarkdownパス境界を事前検証します
        const primaryMd = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.md`), SLIDES_DIR, "SLIDES_DIR");
        // 専用ディレクトリ配下のPPTX出力パス境界を事前検証します
        const primaryPptx = await assertPathWithinBase(path.join(deckDir, `${safeFileId}.pptx`), SLIDES_DIR, "SLIDES_DIR");
        // 従来の output/ 配下候補の境界をcatch外で事前検証します
        const outputMd = await assertPathWithinBase(path.join(OUTPUT_DIR, `${safeFileId}.md`), OUTPUT_DIR, "OUTPUT_DIR");
        // output/ 配下PPTX候補の境界を事前検証します
        const outputPptx = await assertPathWithinBase(path.join(OUTPUT_DIR, `${safeFileId}.pptx`), OUTPUT_DIR, "OUTPUT_DIR");
        // 平坦な slides/ 配下候補の境界をcatch外で事前検証します
        const flatMd = await assertPathWithinBase(path.join(SLIDES_DIR, `${safeFileId}.md`), SLIDES_DIR, "SLIDES_DIR");
        // 平坦な slides/ 配下PPTX候補の境界を事前検証します
        const flatPptx = await assertPathWithinBase(path.join(SLIDES_DIR, `${safeFileId}.pptx`), SLIDES_DIR, "SLIDES_DIR");

        // すべての境界検証通過後にのみ既定出力ディレクトリを確保します
        await ensureOutputDir();
        // 専用ディレクトリパスを初期候補として設定します
        targetMdPath = primaryMd;
        // 専用ディレクトリPPTXパスを初期候補として設定します
        targetPptxPath = primaryPptx;

        // 専用ディレクトリ内のMarkdown存在確認を試みます
        try {
          // Markdownファイルへのアクセス可否を確認します
          await fs.access(targetMdPath);
          // 出力先ディレクトリを確保します
          await ensureOutputDir(deckDir);
        // 存在しない場合は従来のoutputまたは平坦slidesディレクトリへフォールバックします
        } catch {
          // output配下のアクセス確認を試みます
          try {
            // ファイルへのアクセス可否を確認します
            await fs.access(outputMd);
            // output配下のMarkdownパスを採用します
            targetMdPath = outputMd;
            // output配下のPPTXパスを設定します
            targetPptxPath = outputPptx;
          // outputにも存在しない場合は平坦なslidesディレクトリを参照します
          } catch {
            // 平坦slides配下のMarkdownパスを設定します
            targetMdPath = flatMd;
            // 平坦slides配下のPPTXパスを設定します
            targetPptxPath = flatPptx;
          }
        }
      // Markdownパスが直接指定された場合
      } else {
        // ROOT_DIR境界・シンボリックリンク・拡張子を検証してMarkdownパスを解決します
        targetMdPath = await resolveSafeMarkdownPath(markdownPath as string);
        // パスを要素分解します
        const parsed = path.parse(targetMdPath);
        // 入力Markdownと同階層のPPTX出力パスもROOT_DIR配下であることを検証します
        targetPptxPath = await assertPathWithinBase(path.join(parsed.dir, `${parsed.name}.pptx`), ROOT_DIR, "ROOT_DIR");
        // 出力ディレクトリを確保します
        await ensureOutputDir();
      }

      // カスタムPPTXコンバーターによるネイティブPPTX生成を実行します
      await renderMarkdownToPptx(targetMdPath, targetPptxPath);

      // 完了レスポンスを返却します
      return {
        // コンテンツ配列です
        content: [{
          // テキスト種別です
          type: "text",
          // 成功メッセージと各種パスです
          text: `PPTX出力成功\n\nPPTX: ${targetPptxPath}\nMarkdown: ${targetMdPath}`,
        }],
      };
    // エラーハンドリングです
    } catch (e: any) {
      // エラーレスポンスを返却します
      return { content: [{ type: "text", text: `PPTX出力エラー: ${e.message}` }], isError: true };
    }
  }
);

// テストや外部モジュール連携用にサーバーインスタンスおよびスキーマ・関数をエクスポートします
export { server, SectionDividerSchema, NormalSlideSchema, SlideDeckSchema };

// @spec FN-SRV-018 INT-SRV-010 mcpServerMain
// サーバーメイン起動関数です
async function main() {
  // 標準入出力トランスポートを作成します
  const transport = new StdioServerTransport();
  // サーバーにトランスポートを接続してリスニングを開始します
  await server.connect(transport);
}

// 直接実行された場合にサーバーを起動します
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  // メイン関数を実行し、致命的エラー時はプロセスを終了します
  main().catch((err) => {
    // 標準エラー出力にエラーを出力します
    console.error("Fatal MCP Server Error:", err);
    // 異常終了ステータスでプロセスを終了します
    process.exit(1);
  });
}
