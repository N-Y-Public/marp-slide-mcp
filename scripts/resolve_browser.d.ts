// 単一SSOTブラウザ解決モジュール（scripts/resolve_browser.js）の隣接型宣言です
// ブラウザ解決関数のオプション型を定義します
export interface ResolveChromiumOptions {
  // 参照対象の環境変数マップ（省略時はprocess.env）です
  env?: NodeJS.ProcessEnv;
  // 判定対象プラットフォーム識別子（省略時はprocess.platform）です
  platform?: NodeJS.Platform;
  // Linux既定Chromium実行ファイルパス（省略時は/usr/bin/chromium）です
  defaultLinuxPath?: string;
}

// Linux標準Chromium実行ファイルパス定数を宣言します
export const DEFAULT_LINUX_CHROMIUM_PATH: string;

// Chromium実行バイナリパスをFail-Closedで解決する関数シグネチャを宣言します
export function resolveChromiumPath(options?: ResolveChromiumOptions): string;
