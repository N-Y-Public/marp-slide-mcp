// ファイルシステム同期操作モジュールをインポートします
import fs from 'fs';

// Linuxコンテナ標準のChromium実行バイナリパス定数です
export const DEFAULT_LINUX_CHROMIUM_PATH = '/usr/bin/chromium';

// @spec FN-SRV-001 INT-SRV-011 resolveChromiumPath
// 単一SSOT契約に基づきChromium実行バイナリパスを解決する関数です
export function resolveChromiumPath(options = {}) {
  // 参照する環境変数オブジェクトを取得します（未指定時はprocess.env）
  const env = options.env || process.env;
  // 対象プラットフォーム識別子を取得します（未指定時はprocess.platform）
  const platform = options.platform || process.platform;
  // Linux既定Chromiumパスを取得します（未指定時は/usr/bin/chromium）
  const defaultLinuxPath = options.defaultLinuxPath ?? DEFAULT_LINUX_CHROMIUM_PATH;

  // 環境変数CHROME_PATHをトリムして取得します
  const explicitChromePath = typeof env.CHROME_PATH === 'string' ? env.CHROME_PATH.trim() : '';
  // 環境変数PUPPETEER_EXECUTABLE_PATHをトリムして取得します
  const explicitPuppeteerPath = typeof env.PUPPETEER_EXECUTABLE_PATH === 'string' ? env.PUPPETEER_EXECUTABLE_PATH.trim() : '';

  // 検証対象候補パスを初期化します
  let candidatePath = '';
  // 検証元ラベル文字列を初期化します
  let sourceLabel = '';

  // 優先順位1: CHROME_PATHが明示指定されている場合は次順位へフォールバックせず検査対象に固定します
  if (explicitChromePath) {
    // 候補パスにCHROME_PATHを採用します
    candidatePath = explicitChromePath;
    // エラー表示ラベルにCHROME_PATHを設定します
    sourceLabel = 'CHROME_PATH';
  // 優先順位2: PUPPETEER_EXECUTABLE_PATHが明示指定されている場合は検査対象に固定します
  } else if (explicitPuppeteerPath) {
    // 候補パスにPUPPETEER_EXECUTABLE_PATHを採用します
    candidatePath = explicitPuppeteerPath;
    // エラー表示ラベルにPUPPETEER_EXECUTABLE_PATHを設定します
    sourceLabel = 'PUPPETEER_EXECUTABLE_PATH';
  // 優先順位3: 両環境変数が未設定かつLinux環境の場合のみ標準パスを検査対象とします
  } else if (platform === 'linux' && typeof defaultLinuxPath === 'string' && defaultLinuxPath.trim()) {
    // 候補パスにLinux標準Chromiumパスを採用します
    candidatePath = defaultLinuxPath.trim();
    // エラー表示ラベルに標準パス識別子を設定します
    sourceLabel = 'LINUX_DEFAULT_CHROMIUM';
  // いずれにも該当しない場合はFail-ClosedでERR-ENV-004を送出します
  } else {
    // 未設定エラーを送出します
    throw new Error('[ERR-ENV-004] Chromium実行バイナリが未設定または未検出です。CHROME_PATH または PUPPETEER_EXECUTABLE_PATH を明示指定してください。');
  }

  // ファイル属性の格納用変数を初期化します
  let stat;
  // 候補パスのファイル属性取得を試みます
  try {
    // シンボリックリンク解決後のファイル属性を取得します
    stat = fs.statSync(candidatePath);
  // 存在しない・アクセス不可などの場合はエラーを送出します
  } catch (err) {
    // 原因コード付きでERR-ENV-004エラーを送出します
    throw new Error(`[ERR-ENV-004] ${sourceLabel} で指定されたChromiumバイナリにアクセスできません: ${candidatePath}`);
  }
  // 通常ファイルであることを確認します（ディレクトリ等は拒否します）
  if (!stat.isFile()) {
    // 非ファイル指定としてERR-ENV-004エラーを送出します
    throw new Error(`[ERR-ENV-004] ${sourceLabel} で指定されたパスは通常ファイルではありません: ${candidatePath}`);
  }
  // 非Windows環境では実行可能権限ビットも検証します
  if (platform !== 'win32') {
    // 実行可能権限の検査を試みます
    try {
      // 対象ファイルに対する実行権限を確認します
      fs.accessSync(candidatePath, fs.constants.X_OK);
    // 実行権限がない場合はエラーを送出します
    } catch (err) {
      // 実行不可としてERR-ENV-004エラーを送出します
      throw new Error(`[ERR-ENV-004] ${sourceLabel} で指定されたChromiumバイナリに実行権限がありません: ${candidatePath}`);
    }
  }
  // 検証済みパスを返却します
  return candidatePath;
}
