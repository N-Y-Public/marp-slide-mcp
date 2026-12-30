// 24H365D自律開発運用監視GUI フロントエンドSPA (SCR-008〜SCR-011)

// 厳格モードでスクリプトを実行します
"use strict";

// アプリケーション全体で共有するクライアント状態です
const appState = {
  // 現在選択中のリポジトリフィルタIDです
  selectedRepoId: "ALL",
  // 最新のダッシュボードスナップショットデータです
  overview: null,
  // 取得済みレポート一覧配列です
  reports: [],
  // 現在SCR-009で表示中のレポートIDです
  selectedReportId: null,
  // 取得済み実行環境・監査ログデータです
  environmentsData: null,
  // 取得済み運用設定データです
  configData: null,
  // 現在開いているドロワー要素IDです
  activeDrawerId: null,
  // リアルタイム通知用のEventSourceインスタンスです
  eventSource: null,
  // SSE切断時のフォールバックポーリングタイマーIDです
  fallbackTimerId: null,
  // 24H365Dデーモンの最新稼働状態フラグです
  daemonRunning: false,
  // プロバイダ別の利用可能AIモデル・思考レベルカタログ辞書です
  providerCatalog: {},
  // 標準9工程キー配列です
  standardWorkflowStages: [
    "A-Plan",
    "A-Review",
    "B1-Req",
    "B2-Arch",
    "B3-Detail",
    "B4-Impl",
    "B5-Test",
    "B6-RTM",
    "B-Review",
  ],
  // 推奨ハイブリッドプリセット辞書です
  recommendedHybridPreset: {},
  // SCR-013で取得した最新の生データスナップショットです
  rawTelemetry: null,
  // SCR-013で現在選択中のタブ識別子です
  rawTelemetryTab: "commands",
  // SCR-013の自動更新タイマーIDです
  rawTelemetryTimerId: null,
  // SCR-009の現在表示モード（reportまたはstack）です
  scr009Mode: "report",
  // SCR-009マージキューで現在選択中のIssue番号です
  selectedStackIssue: null,
  // SCR-009マージキュー詳細パネルで現在選択中のタブ（diff/review/hc/comment）です
  localStackTab: "diff",
  // SCR-009の最新synced_state（6キー）を保持し入力・切替時のリセットを防止します
  lastSyncedState: {
    approved_ids: [],
    rejected_ids: [],
    priority_order: [],
    restack_requests: [],
    drop_stack_targets: [],
    resolved_hc_ids: [],
  },
  // 確認ダイアログで実行待機中のスタック操作情報です
  pendingStackConfirm: null,
  // 取得済みスタックDiff詳細のIssue別キャッシュです
  stackDiffByIssue: {},
};

// @spec FN-AUT-063 INT-AUT-063 escapeHtml
// HTML特殊文字を安全にエスケープしてXSSを防止する補助関数です
function escapeHtml(rawValue) {
  // nullまたはundefinedを空文字列へ正規化します
  const text = rawValue === null || rawValue === undefined ? "" : String(rawValue);
  // 危険文字をHTML実体参照へ置換して返却します
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// @spec FN-AUT-064 INT-AUT-064 getStoredGuiToken
// ブラウザのsessionStorageから任意Bearer認証トークンを取得する補助関数です
function getStoredGuiToken() {
  // sessionStorage利用可能時にトークンを読み込みます
  try {
    // 保持中のトークン文字列または空文字列を返却します
    return window.sessionStorage.getItem("autonomous_gui_token") || "";
  } catch (_err) {
    // ストレージ無効時は空文字列を返却します
    return "";
  }
}

// @spec FN-AUT-065 INT-AUT-065 apiFetchJson
// 認証ヘッダおよびJSONヘッダ付きでAPI呼び出しを実行する共通fetchラッパー関数です
async function apiFetchJson(url, options = {}) {
  // リクエストヘッダオブジェクトを初期化します
  const headers = Object.assign({ "Content-Type": "application/json" }, options.headers || {});
  // 任意トークンが入力されていればAuthorizationヘッダを付与します
  const token = getStoredGuiToken();
  // トークン文字列が存在する場合
  if (token) {
    // Bearerヘッダを設定します
    headers.Authorization = `Bearer ${token}`;
  }
  // 同一オリジンでfetchリクエストを送信します
  const resp = await fetch(url, Object.assign({}, options, { headers }));
  // JSONレスポンスを解析します
  const payload = await resp.json().catch(() => ({}));
  // HTTPエラー応答時はサーバーメッセージを含めて例外送出します
  if (!resp.ok) {
    // エラーコード付きのErrorを生成します
    throw new Error(payload.message || `HTTP ${resp.status}`);
  }
  // パース済みJSONデータを返却します
  return payload;
}

// @spec FN-AUT-066 INT-AUT-066 formatDuration
// 秒数を読みやすい分・秒または時間表記へ整形する補助関数です
function formatDuration(totalSeconds) {
  // 非負整数へ正規化します
  const sec = Math.max(0, Number(totalSeconds) || 0);
  // 1時間以上の場合
  if (sec >= 3600) {
    // 時間と分を算出します
    const hrs = Math.floor(sec / 3600);
    // 残り分を算出します
    const mins = Math.floor((sec % 3600) / 60);
    // 整形文字列を返却します
    return `${hrs}h ${mins}m`;
  }
  // 1分以上の場合
  if (sec >= 60) {
    // 分と秒を算出します
    const mins = Math.floor(sec / 60);
    // 残り秒を算出します
    const rem = sec % 60;
    // 整形文字列を返却します
    return `${mins}m ${String(rem).padStart(2, "0")}s`;
  }
  // 1分未満の場合は秒表記を返却します
  return `${sec}s`;
}

// @spec FN-AUT-067 INT-AUT-067 updateJstClock
// JST現在時刻表示を毎秒更新する関数です
function updateJstClock() {
  // 時計DOM要素を取得します
  const clockEl = document.getElementById("jst-clock");
  // 要素が存在しない場合は終了します
  if (!clockEl) {
    // 処理を終了します
    return;
  }
  // Asia/TokyoタイムゾーンでHH:MM:SS形式を生成します
  const nowStr = new Intl.DateTimeFormat("ja-JP", {
    timeZone: "Asia/Tokyo",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).format(new Date());
  // DOMテキストを更新します
  clockEl.textContent = `${nowStr} JST`;
}

// @spec FN-AUT-068 INT-AUT-068 getStatusLedClass
// 工程状態に応じたLEDクラス名を決定する補助関数です
function getStatusLedClass(stageStatus) {
  // エスカレーションまたは異常時は赤を返します
  if (stageStatus === "escalated" || stageStatus === "failed") {
    // 警告色クラスを返却します
    return "is-escape";
  }
  // 実行中または独立審査中の場合は青を返します
  if (stageStatus === "running" || stageStatus === "reviewing") {
    // 進行中クラスを返却します
    return "is-running";
  }
  // 完了・通過時は緑を返します
  if (stageStatus === "passed") {
    // 正常色クラスを返却します
    return "is-ok";
  }
  // 待機中はアンバー系を返します
  return "is-pending";
}

// @spec FN-AUT-069 INT-AUT-069 renderDashboardOverview
// SCR-008 コックピット全体の表示をスナップショットで最新化する関数です
function renderDashboardOverview(snapshot) {
  // スナップショットを状態へ保存します
  appState.overview = snapshot;
  // ヘッダーリポジトリ選択肢を更新します
  renderRepoFilterOptions(snapshot.repositories || []);

  // KPIと要対応サマリーを取得します
  const kpi = snapshot.kpi_summary || {};
  // 要対応レポートインボックス配列を取得します
  const pendingInbox = snapshot.pending_reports_inbox || [];
  // 承認待ちHUMAN-CHECK配列を取得します
  const pendingHumanChecks = snapshot.pending_human_checks || [];
  // 環境サマリーを取得します
  const sbx = snapshot.sandbox_summary || {};
  // 環境内訳を取得します
  const byEnv = sbx.by_env_type || {};

  // 1. SCR-008-C02 要対応・日報計器カードを更新します
  const reportCard = document.getElementById("scr-008-c02");
  // LED要素を取得します
  const reportLed = document.getElementById("gauge-report-led");
  // 件数表示要素を取得します
  const reportCountEl = document.getElementById("gauge-report-count");
  // 要約要素を取得します
  const reportSummaryEl = document.getElementById("gauge-report-summary");
  // 最新レポートバッジ要素を取得します
  const latestBadgeEl = document.getElementById("gauge-latest-report-badge");
  // 未対応件数をSSOT数値のまま取得します（0件時のfalsyフォールバックを防止）
  const pendingCount =
    typeof kpi.pending_decisions_count === "number"
      ? kpi.pending_decisions_count
      : pendingInbox.length + pendingHumanChecks.length;
  // 件数テキストを更新します
  reportCountEl.textContent = `${pendingCount} 件`;
  // 確認待ちが存在する場合
  if (pendingCount > 0) {
    // カード強調クラスを付与します
    reportCard.classList.add("has-action");
    // LEDをアンバーに設定します
    reportLed.className = "led-dot is-pending";
    // 先頭未対応レポートのIDと枠を表示します
    const headRep = pendingInbox[0];
    // 先頭HUMAN-CHECK項目を取得します
    const headHc = pendingHumanChecks[0];
    // 未対応レポートが存在する場合はその要約を表示します
    if (headRep) {
      // 1行要約を設定します
      reportSummaryEl.textContent = `${headRep.slot_label || headRep.report_id} に確認・判断依頼事項（${headRep.escalation_count || 1}件）があります。`;
      // バッジテキストを更新します
      latestBadgeEl.textContent = headRep.report_id;
    } else if (headHc) {
      // HUMAN-CHECK による要判断要約を設定します
      reportSummaryEl.textContent = `${headHc.id} (Issue #${headHc.issue_number}) の確認・判断待ちがあります: ${headHc.topic || ""}`;
      // バッジテキストに管理IDを設定します
      latestBadgeEl.textContent = headHc.id || "HUMAN-CHECK";
    } else {
      // 汎用要確認メッセージを設定します
      reportSummaryEl.textContent = `確認・判断待ち事項が ${pendingCount} 件あります。`;
      // バッジテキストを更新します
      latestBadgeEl.textContent = "要判断";
    }
  } else {
    // カード強調クラスを外します
    reportCard.classList.remove("has-action");
    // LEDを緑に設定します
    reportLed.className = "led-dot is-ok";
    // 静穏メッセージを出力します
    reportSummaryEl.textContent = "日報・週報の確認待ち事項はありません。";
    // 最新レポートがあればIDを表示します
    latestBadgeEl.textContent = snapshot.latest_report ? snapshot.latest_report.report_id : "レポート待機中";
  }

  // 2. SCR-008-C03 稼働パイプライン計器カードを更新します
  const activeWorkers = Number(kpi.active_workers_count || 0);
  // 並行上限総数を取得します
  const maxConc = Math.max(1, Number(kpi.max_concurrent_total || 1));
  // 稼働比バーの幅パーセンテージを算出します
  const barPct = Math.min(100, Math.round((activeWorkers / maxConc) * 100));
  // 稼働数テキストを更新します
  document.getElementById("gauge-pipeline-workers").textContent = `${activeWorkers} / ${maxConc} 並行`;
  // バー幅を更新します
  document.getElementById("gauge-pipeline-bar").style.width = `${barPct}%`;
  // 残存Issue数とOpen PR数を更新します
  document.getElementById("gauge-open-issues").textContent = `残存 Issue: ${Number(kpi.open_issues_count || 0)} 件`;
  // Open PR数を更新します
  document.getElementById("gauge-open-prs").textContent = `Open PR: ${Number(kpi.open_prs_count || 0)} 件`;

  // 3. SCR-008-C04 実行環境・隔離計器カードを更新します
  const sbxCard = document.getElementById("scr-008-c04");
  // 安全LED要素を取得します
  const sbxLed = document.getElementById("gauge-sandbox-led");
  // 安全状態見出し要素を取得します
  const sbxStatusEl = document.getElementById("gauge-sandbox-status");
  // 安全要約要素を取得します
  const sbxSummaryEl = document.getElementById("gauge-sandbox-summary");
  // 脱獄検知件数を取得します
  const escCount = Number(sbx.escape_detected_count || 0);
  // 実際に隔離されたセッション件数を取得します（未定義時は脱獄検知件数へフォールバックします）
  const quarCount = sbx.quarantined_count !== undefined ? Number(sbx.quarantined_count || 0) : escCount;
  // 注意件数を取得します
  const warnCount = Number(sbx.warning_count || 0);
  // 脱獄検知有無に応じて表示を切り替えます
  if (escCount > 0) {
    // 警告縁クラスを付与します
    sbxCard.classList.add("has-escape");
    // LEDを赤に設定します
    sbxLed.className = "led-dot is-escape";
    // 脱獄検知テキストを表示します
    sbxStatusEl.textContent = `脱獄検知 (${escCount}件)`;
    // 実隔離状態に応じて詳細誘導メッセージを切り替えます
    sbxSummaryEl.textContent =
      quarCount > 0
        ? "境界逸脱ワーカーを停止・隔離しました。詳細で証跡を確認してください。"
        : "境界逸脱・脱獄を検知しました（自動隔離OFF：手動隔離または設定確認が必要です）。";
  } else if (warnCount > 0) {
    // 警告縁クラスを外します
    sbxCard.classList.remove("has-escape");
    // LEDをアンバーに設定します
    sbxLed.className = "led-dot is-warn";
    // 注意稼働テキストを表示します
    sbxStatusEl.textContent = "ホスト許可稼働";
    // 要約を表示します
    sbxSummaryEl.textContent = "意図されたホストローカルCLIモードで稼働中です。";
  } else {
    // 警告縁クラスを外します
    sbxCard.classList.remove("has-escape");
    // LEDを緑に設定します
    sbxLed.className = "led-dot is-ok";
    // 安全表示を出します
    sbxStatusEl.textContent = "すべて安全";
    // 要約を表示します
    sbxSummaryEl.textContent = "4層境界チェック（Worktree / Docker / コマンド / アカウント）異常なし";
  }
  // 環境内訳カウントおよびスタール・孤立ロック件数を更新します
  const staleTotal = Number(sbx.stale_session_count || 0) + Number(sbx.orphan_lock_count || 0);
  // 脱獄検知・注意がない状態でスタールまたは孤立ロックが残存している場合は注意表示へ誘導します
  if (escCount === 0 && warnCount === 0 && staleTotal > 0) {
    // 注意稼働LEDを設定します
    sbxLed.className = "led-dot is-warn";
    // スタール件数見出しを表示します
    sbxStatusEl.textContent = `スタール (${staleTotal}件)`;
    // 詳細誘導メッセージを表示します
    sbxSummaryEl.textContent = "プロセス不在の孤立セッションまたは進行中ロックが残存しています。詳細から整理できます。";
  }
  // 環境内訳テキストを構築します
  const baseEnvText = `Local: ${Number(byEnv.local || 0)} · Docker: ${Number(byEnv.local_vm || 0)} · Cloud: ${Number(byEnv.cloud || 0)}`;
  // スタール件数がある場合は末尾へ付記します
  document.getElementById("gauge-env-counts").textContent =
    staleTotal > 0 ? `${baseEnvText} · スタール: ${staleTotal}` : baseEnvText;

  // 4. SCR-008-C05 4列ミニマルカンバンおよび完了・PR列のスタック階層グループを描画します
  renderKanbanLanes(snapshot.issue_cards || [], snapshot.local_stack || []);

  // 4.5 SCR-009が開いている場合はマージキュー件数と表示もリアルタイム同期します
  const stackCountEl = document.getElementById("scr-009-stack-count");
  // 件数バッジ要素が存在する場合のみ更新します
  if (stackCountEl) {
    // スタック層数を表示します
    stackCountEl.textContent = `${(snapshot.local_stack || []).length}件`;
  }
  // 日報ドロワーを開いている最中にSSE更新を受信した場合はキュー表示も最新化します
  if (appState.activeDrawerId === "scr-009" && appState.scr009Mode === "stack") {
    // 最新のスタック配列でキュー一覧を再描画します
    renderLocalStackQueuePanel(snapshot.local_stack || [], appState.selectedStackIssue, { skipFetch: true });
  }

  // 5. ヘッダーおよび計器のデーモン稼働状態表示を最新化します
  renderDaemonControlStatus(snapshot.daemon_status || {});
}

// @spec FN-AUT-070 INT-AUT-070 renderRepoFilterOptions
// ヘッダーのリポジトリ切替ドロップダウンを更新する関数です
function renderRepoFilterOptions(repositories) {
  // セレクト要素を取得します
  const selectEl = document.getElementById("repo-filter");
  // 要素が存在しない場合は終了します
  if (!selectEl) {
    // 終了します
    return;
  }
  // 現在選択値を退避します
  const prevVal = appState.selectedRepoId || "ALL";
  // 先頭に横断オプションを作成します
  let optsHtml = '<option value="ALL">すべてのリポジトリ</option>';
  // 各登録リポジトリを選択肢へ追加します
  for (const repo of repositories) {
    // 安全にエスケープしたリポジトリIDを作成します
    const rid = escapeHtml(repo.repo_id);
    // option要素を組み立てます
    optsHtml += `<option value="${rid}">${rid}</option>`;
  }
  // セレクトボックス内を更新します
  selectEl.innerHTML = optsHtml;
  // 以前の選択値を復元します
  selectEl.value = prevVal;
}

// @spec FN-AUT-183 INT-AUT-183 buildLocalStackKanbanGroupHtml
// SCR-008-C08「完了・PR」列最上部に表示するローカル承認待ちスタック階層グループHTMLを構築する関数です
function buildLocalStackKanbanGroupHtml(localStack) {
  // 配列でないか空の場合は空文字列を返却します
  if (!Array.isArray(localStack) || localStack.length === 0) {
    // 空文字列を返却します
    return "";
  }
  // 層ごとのカードHTMLを組み立てます
  const rowsHtml = localStack
    .map((layer, idx) => {
      // 層番号を決定します
      const layerNo = Number(layer.layer_number || idx + 1);
      // Issue番号を取得します
      const issueNo = Number(layer.issue_number || 0);
      // 分岐元ブランチ名を取得します
      const baseBr = String(layer.base_branch || "main");
      // スタックステータスを取得します
      const st = String(layer.status || "waiting_parent");
      // 公開可能判定フラグを取得します
      const isPub = Boolean(layer.publishable);
      // 状態に応じた日本語バッジ文字列を決定します
      let statusLabel = "Layer 1 反映待ち";
      // 状態別の強調クラスを決定します
      let cardClass = "";
      // 公開可能かつ最下層の場合
      if (isPub) {
        // 最下層公開可能ラベルを設定します
        statusLabel = "READY TO SQUASH";
        // 公開可能強調クラスを付与します
        cardClass = "is-publishable";
      } else if (st === "needs_review") {
        // 要確認ラベルを設定します
        statusLabel = "要確認 (HC)";
        // 警告強調クラスを付与します
        cardClass = "is-alert";
      } else if (st === "conflict") {
        // 競合ラベルを設定します
        statusLabel = "CONFLICT";
        // 警告強調クラスを付与します
        cardClass = "is-alert";
      }
      // 依存チェーン表示を組み立てます
      const chainText = `${baseBr} ← #${issueNo}`;
      // 変更規模文字列を取得します
      const diffStat = String(layer.diff_stat || "取得不可");
      // 1層分のクリック可能スタックカードHTMLを返却します
      return `
        <button type="button" class="local-stack-card-btn ${cardClass}" data-stack-issue="${escapeHtml(issueNo)}" title="日報ドロワーのマージキューで詳細確認">
          <div class="local-stack-card-top">
            <span>Layer ${escapeHtml(layerNo)} · #${escapeHtml(issueNo)}</span>
            <span class="micro-pill">${escapeHtml(statusLabel)}</span>
          </div>
          <div class="local-stack-card-sub">
            <span>${escapeHtml(chainText)}</span>
            <span class="mono-num">${escapeHtml(diffStat)}</span>
          </div>
        </button>
      `;
    })
    .join("");
  // スタック階層グループ全体をラップして返却します
  return `
    <div id="scr-008-c08" class="local-stack-kanban-group" data-stack-group="1">
      <div class="local-stack-group-header">
        <span>ローカル承認待ちスタック (下から順)</span>
        <span class="mono-num">${escapeHtml(localStack.length)}層</span>
      </div>
      ${rowsHtml}
    </div>
  `;
}

// @spec FN-AUT-071 INT-AUT-071 renderKanbanLanes
// 4列カンバンレーン（SCR-008-C05 / C06 / C08）を描画する関数です
function renderKanbanLanes(cards, localStack = []) {
  // 4つのレーンごとにカードを振り分けます
  const grouped = {
    waiting: [],
    design_review: [],
    implement_verify: [],
    done_pr: [],
  };
  // 各カードを対応する列配列へ格納します
  for (const card of cards) {
    // 列IDを取得し未定義時は待機列へフォールバックします
    const laneKey = grouped[card.kanban_column] ? card.kanban_column : "waiting";
    // 配列へ追加します
    grouped[laneKey].push(card);
  }

  // 完了・PR列のスタック階層グループHTMLを生成します
  const stackGroupHtml = buildLocalStackKanbanGroupHtml(localStack);

  // 4列を順番にDOM反映します
  for (const laneKey of Object.keys(grouped)) {
    // 列内配列を取得します
    const laneItems = grouped[laneKey];
    // 件数バッジ要素を更新します
    const countEl = document.getElementById(`lane-count-${laneKey}`);
    // 要素が存在すれば件数を書き込みます
    if (countEl) {
      // 件数を更新します
      countEl.textContent = String(laneItems.length);
    }
    // カードコンテナ要素を取得します
    const boxEl = document.getElementById(`lane-cards-${laneKey}`);
    // コンテナが存在しない場合はスキップします
    if (!boxEl) {
      // 次列へ進みます
      continue;
    }
    // カードが0件の場合は空メッセージ（完了・PR列でスタックがある場合はグループのみ）を表示します
    if (laneItems.length === 0) {
      // 完了・PR列にローカルスタックが存在する場合は階層グループを表示します
      if (laneKey === "done_pr" && stackGroupHtml) {
        // 階層グループHTMLを出力します
        boxEl.innerHTML = stackGroupHtml;
      } else {
        // プレースホルダを出力します
        boxEl.innerHTML = '<div class="lane-empty">該当Issueなし</div>';
      }
      // 次列へ進みます
      continue;
    }
    // 各カードのHTML（最大3行構成）を生成して結合します
    const cardsHtml = laneItems.map((card) => buildMinimalCardHtml(card)).join("");
    // 完了・PR列の場合は最上部にスタック階層グループを挿入します
    boxEl.innerHTML = laneKey === "done_pr" && stackGroupHtml ? `${stackGroupHtml}${cardsHtml}` : cardsHtml;
  }

  // カード内の環境ラベルボタンへクリック詳細遷移をバインドします
  document.querySelectorAll(".env-pill-btn[data-env-open]").forEach((btn) => {
    // クリック時にSCR-010を開くハンドラを登録します
    btn.addEventListener("click", (evt) => {
      // 親要素への伝播を止めます
      evt.stopPropagation();
      // 実行環境詳細ドロワーを開きます
      openDrawer("scr-010");
    });
  });

  // スタック階層カードクリック時にSCR-009の該当層へ遷移するイベントを登録します
  document.querySelectorAll(".local-stack-card-btn[data-stack-issue]").forEach((btn) => {
    // クリック時に該当Issueを選択してマージキュータブを開きます
    btn.addEventListener("click", () => {
      // 対象Issue番号を取得します
      const issueNo = Number(btn.getAttribute("data-stack-issue") || 0);
      // 選択Issueを更新します
      appState.selectedStackIssue = issueNo > 0 ? issueNo : null;
      // キュー表示モードへ切り替えてドロワーを開きます
      appState.scr009Mode = "stack";
      // SCR-009を開きます
      openDrawer("scr-009").catch(() => {});
    });
  });
}

// @spec FN-AUT-072 INT-AUT-072 buildMinimalCardHtml
// SCR-008-C06 最大3行ミニマルカードのHTML文字列をエスケープ安全に構築する関数です
function buildMinimalCardHtml(card) {
  // 状態LEDクラスを決定します
  const ledClass = getStatusLedClass(card.stage_status);
  // リポジトリ短縮名（repo名部分）を抽出します
  const repoShort = String(card.repo_id || "").split("/").pop() || "repo";
  // 関連PR番号の表示文字列をあらかじめ組み立てます
  const prBadgeText = card.pr_number
    ? (card.pr_state === "merged" ? `PR #${card.pr_number} (merged)` : `PR #${card.pr_number}`)
    : "";
  // 右上ステータス表示文字列を工程種別に応じて決定します
  let elapsedText = "待機中";
  // 完了済みステージの場合は過去の経過秒数よりPR情報または完了表記を優先します
  if (card.current_stage === "completed") {
    // PR番号が紐付く場合はPRバッジ、無い場合は完了を表示します
    elapsedText = prBadgeText || "完了";
  } else if (card.current_stage === "dod_pr") {
    // PR準備済みステージではPRバッジ、無ければ経過時間またはPR準備済を表示します
    elapsedText = prBadgeText || (card.elapsed_seconds > 0 ? formatDuration(card.elapsed_seconds) : "PR準備済");
  } else if (card.stage_b_review_status === "STAGE_B_REVIEW_ESCALATED" && !(card.elapsed_seconds > 0)) {
    // Stage B最終レビューでHUMAN-CHECK要判断が発生した場合は要判断を表示します
    elapsedText = "要判断";
  } else if (card.stage_b_review_status === "STAGE_B_REVIEW_REJECTED_SKIPPED" && !(card.elapsed_seconds > 0)) {
    // Stage B最終レビューで差し戻し上限超過した場合は隔離を表示します
    elapsedText = "隔離";
  } else if (card.current_stage === "stage_b_review" && !(card.elapsed_seconds > 0)) {
    // Stage B最終独立レビュー中は最終審査中を表示します
    elapsedText = "最終審査中";
  } else if (card.elapsed_seconds > 0) {
    // 進行中・審査中ステージでは経過時間を表示します
    elapsedText = formatDuration(card.elapsed_seconds);
  } else if (prBadgeText) {
    // 経過時間が0でもPRが紐付いている場合はPR表記を表示します
    elapsedText = prBadgeText;
  }
  // 思考レベルが既定以外の場合はモデル名へ括弧書きで付記します
  const thinkingBadge = card.thinking_level && card.thinking_level !== "default" ? String(card.thinking_level) : "";
  // モデル名表示文字列を組み立てます
  const modelDisplay = card.model_name
    ? (thinkingBadge ? `${card.model_name} (${thinkingBadge})` : String(card.model_name))
    : (thinkingBadge ? `CLI既定 (${thinkingBadge})` : "");
  // モデル名・ロール文字列を組み立てます（Stage B最終審査や状態ラベルがある場合は識別性を補います）
  const stageBadge = card.display_status && (card.current_stage === "stage_b_review" || card.stage_b_review_status) ? card.display_status : "";
  // 表示用の詳細メタテキストを組み立てます
  const modelText = [modelDisplay, card.agent_role, stageBadge].filter(Boolean).join(" · ") || card.current_stage || "open_queue";
  // 進捗率を0〜100に丸めます
  const pct = Math.max(0, Math.min(100, Number(card.progress_percent || 0)));
  // スタール状態のIssueカードには控えめなスタールマイクロバッジを付記します
  const staleBadgeHtml = card.is_stale ? '<span class="micro-pill stale-badge">スタール</span>' : "";
  // 3行カードを返却します
  return `
    <article class="issue-card">
      <div class="issue-card-row1">
        <div class="issue-id-group">
          <span class="led-dot ${escapeHtml(ledClass)}" aria-hidden="true"></span>
          <span class="issue-num-text">#${escapeHtml(card.issue_number)}</span>
          <span class="micro-pill">${escapeHtml(repoShort)}</span>
          ${staleBadgeHtml}
        </div>
        <span class="issue-elapsed">${escapeHtml(elapsedText)}</span>
      </div>
      <p class="issue-card-title">${escapeHtml(card.title)}</p>
      <div class="issue-card-row3">
        <div class="slim-progress-track" aria-hidden="true">
          <div class="slim-progress-fill" style="width: ${pct}%"></div>
        </div>
        <div class="issue-meta-line">
          <span>${escapeHtml(modelText)}</span>
          <button type="button" class="env-pill-btn" data-env-open="1" title="環境隔離詳細を開く">${escapeHtml(card.env_type || "-")}</button>
        </div>
      </div>
    </article>
  `;
}

// @spec FN-AUT-073 INT-AUT-073 renderSafeMarkdown
// 簡易的なXSS安全Markdown→HTML変換を行う補助関数です
function renderSafeMarkdown(mdText) {
  // 全文を最初にHTMLエスケープしてスクリプト実行を完全に阻止します
  const escaped = escapeHtml(mdText || "");
  // 行単位に分割して構造タグへ変換します
  const lines = escaped.split(/\r?\n/);
  // 出力HTML配列を初期化します
  const out = [];
  // 表レンダリング中フラグです
  let inTable = false;

  // 各行を順番に整形します
  for (const rawLine of lines) {
    // 前後空白を取り除きます
    const line = rawLine.trim();
    // Markdownテーブル行の場合
    if (line.startsWith("|") && line.endsWith("|")) {
      // 区切り行（| :--- |）はスキップします
      if (/^\|(?:\s*:?-+:?\s*\|)+$/.test(line)) {
        // 次行へ進みます
        continue;
      }
      // テーブル開始タグが未出力なら追加します
      if (!inTable) {
        // テーブルを開始します
        out.push("<table><tbody>");
        // フラグを立てます
        inTable = true;
      }
      // セル配列へ分割します
      const cells = line.slice(1, -1).split("|").map((c) => `<td>${c.trim()}</td>`).join("");
      // 行を追加します
      out.push(`<tr>${cells}</tr>`);
      // 次行へ進みます
      continue;
    }

    // テーブルブロックが終了した場合は閉じタグを出力します
    if (inTable) {
      // テーブルを閉じます
      out.push("</tbody></table>");
      // フラグを下げます
      inTable = false;
    }

    // 見出し行を変換します
    if (line.startsWith("### ")) {
      // h3要素を追加します
      out.push(`<h3>${line.slice(4)}</h3>`);
    } else if (line.startsWith("## ")) {
      // h2要素を追加します
      out.push(`<h2>${line.slice(3)}</h2>`);
    } else if (line.startsWith("# ")) {
      // h1要素を追加します
      out.push(`<h1>${line.slice(2)}</h1>`);
    } else if (line.startsWith("- ")) {
      // 箇条書き行を追加します
      out.push(`<div>• ${line.slice(2)}</div>`);
    } else if (line === "---") {
      // 水平線を追加します
      out.push("<hr />");
    } else if (line) {
      // 通常段落テキストを追加します
      out.push(`<p>${line}</p>`);
    }
  }
  // 末尾でテーブルが開いたままなら閉じます
  if (inTable) {
    // 閉じタグを追加します
    out.push("</tbody></table>");
  }
  // 結合した安全HTMLを返却します
  return out.join("\n");
}

// @spec FN-AUT-074 INT-AUT-074 loadAndRenderReportsDrawer
// SCR-009 用のレポートデータおよびローカルスタックマージキューを読み込んでドロワー内を描画する関数です
async function loadAndRenderReportsDrawer() {
  // モードタブ表示を現在状態に合わせて同期します
  switchScr009Mode(appState.scr009Mode || "report");
  // スナップショットのローカルスタックをキューパネルへ反映します
  const currentStack = (appState.overview && appState.overview.local_stack) || [];
  // キュー件数バッジを更新します
  const stackCountEl = document.getElementById("scr-009-stack-count");
  // 要素が存在する場合のみ件数を設定します
  if (stackCountEl) {
    // 層数を表示します
    stackCountEl.textContent = `${currentStack.length}件`;
  }
  // キュー描画を呼び出します（非同期でDiffも読み込みます）
  const queuePromise = renderLocalStackQueuePanel(currentStack, appState.selectedStackIssue);
  // APIからレポート一覧と現在状態を取得します
  const data = await apiFetchJson("/api/v1/reports?type=all");
  // レポート一覧を保持します
  appState.reports = data.reports || [];
  // 最新synced_stateを保持してチップ挿入・入力・レポート切替時のリセットを防ぎます
  appState.lastSyncedState = data.synced_state || appState.lastSyncedState;
  // セレクト要素を取得します
  const selEl = document.getElementById("report-selector");
  // レポートが1件も存在しない場合の表示を設定します
  if (appState.reports.length === 0) {
    // 空選択肢を設定します
    selEl.innerHTML = '<option value="">生成済みレポートなし</option>';
    // 本文を空メッセージにします
    document.getElementById("scr-009-c02").innerHTML = "<p>docs/reports/ 配下に日報・週報がまだ生成されていません。</p>";
    // 相対パス表示をハイフンにします
    document.getElementById("report-rel-path").textContent = "-";
    // 同期プレビューを更新します
    updateReplySyncPreview(appState.lastSyncedState || {});
    // キュー描画の完了を待機します
    await queuePromise;
    // 終了します
    return;
  }

  // 未返答レポートまたは先頭レポートをデフォルト選択します
  if (!appState.selectedReportId || !appState.reports.some((r) => r.report_id === appState.selectedReportId)) {
    // 未判断レポートを優先探索します
    const pendingFirst = appState.reports.find((r) => r.reply_status === "pending_decision");
    // 対象IDを設定します
    appState.selectedReportId = pendingFirst ? pendingFirst.report_id : appState.reports[0].report_id;
  }

  // セレクト選択肢を構築します
  selEl.innerHTML = appState.reports
    .map((r) => {
      // 種別と日付ラベルを組み立てます
      const badge = r.reply_status === "pending_decision" ? " [要対応]" : r.reply_status === "replied" ? " [返答済]" : "";
      // option要素を返却します
      return `<option value="${escapeHtml(r.report_id)}">${escapeHtml(r.report_id)} · ${escapeHtml(r.slot_label)}${badge}</option>`;
    })
    .join("");
  // 選択値を反映します
  selEl.value = appState.selectedReportId;
  // 選択中レポート本文を描画します
  renderSelectedReportBody(appState.lastSyncedState || {});
  // キュー描画の完了を待機します
  await queuePromise;
}

// @spec FN-AUT-184 INT-AUT-184 switchScr009Mode
// SCR-009内の表示モード（reportまたはstack）を切り替える補助関数です
function switchScr009Mode(modeName) {
  // 許可モードを判定します
  const target = modeName === "stack" ? "stack" : "report";
  // 状態を更新します
  appState.scr009Mode = target;
  // レポートペインとスタックキューペインを取得します
  const repPanel = document.getElementById("scr-009-report-panel");
  // スタックキューペインを取得します
  const stackPanel = document.getElementById("scr-009-c07");
  // レポートペイン表示を切り替えます
  if (repPanel) {
    // stack時は非表示にします
    repPanel.hidden = target !== "report";
  }
  // スタックキューペイン表示を切り替えます
  if (stackPanel) {
    // report時は非表示にします
    stackPanel.hidden = target !== "stack";
  }
  // タブボタンのアクティブ状態を更新します
  document.querySelectorAll(".scr009-mode-btn").forEach((btn) => {
    // モード一致を確認します
    const active = btn.getAttribute("data-scr009-mode") === target;
    // is-activeクラスを更新します
    btn.classList.toggle("is-active", active);
    // aria-selected属性を更新します
    btn.setAttribute("aria-selected", active ? "true" : "false");
  });
}

// @spec FN-AUT-184 INT-AUT-184 switchLocalStackDetailTab
// SCR-009-C07内の4詳細タブ（diff / review / hc / comment）を切り替える補助関数です
function switchLocalStackDetailTab(tabName) {
  // 許可されたタブ一覧を定義します
  const allowed = ["diff", "review", "hc", "comment"];
  // 未知値時はdiffへフォールバックします
  const target = allowed.includes(tabName) ? tabName : "diff";
  // 選択タブを状態へ保存します
  appState.localStackTab = target;
  // タブボタンのアクティブ表示を更新します
  document.querySelectorAll(".stack-tab-btn").forEach((btn) => {
    // 一致有無を判定します
    const active = btn.getAttribute("data-stack-tab") === target;
    // is-activeクラスを切り替えます
    btn.classList.toggle("is-active", active);
    // アクセシビリティ属性を更新します
    btn.setAttribute("aria-selected", active ? "true" : "false");
  });
  // タブパネル要素マップを走査します
  for (const key of allowed) {
    // 対象パネル要素を取得します
    const panelEl = document.getElementById(`stack-tab-panel-${key}`);
    // 存在する場合のみ表示を切り替えます
    if (panelEl) {
      // 選択タブのみ表示します
      panelEl.hidden = key !== target;
    }
  }
}

// @spec FN-AUT-184 INT-AUT-184 renderLocalStackQueuePanel
// SCR-009-C07の下から順マージキュー一覧・4タブ・公開ロック・Drop・Restackを描画制御する関数です
async function renderLocalStackQueuePanel(localStack, focusIssueNumber = null, options = {}) {
  // キューリスト要素を取得します
  const listEl = document.getElementById("stack-queue-list");
  // タイトル要素を取得します
  const titleEl = document.getElementById("stack-layer-title");
  // ステータスバッジ要素を取得します
  const badgeEl = document.getElementById("stack-layer-status-badge");
  // メタ行要素を取得します
  const metaEl = document.getElementById("stack-layer-meta");
  // 公開ボタン要素を取得します
  const pubBtn = document.getElementById("btn-stack-publish-bottom");
  // ロック説明要素を取得します
  const lockNoteEl = document.getElementById("stack-publish-lock-note");
  // 差し戻しボタン要素を取得します
  const dropBtn = document.getElementById("btn-stack-drop");
  // 確認ダイアログ要素を取得します
  const confirmBox = document.getElementById("stack-confirm-dialog");
  // キューUI要素が存在しない環境では早期終了します
  if (!listEl) {
    // 終了します
    return;
  }
  // 確認ダイアログを初期非表示にします
  if (confirmBox) {
    // 非表示化します
    confirmBox.hidden = true;
  }
  // 待機確認アクションをクリアします
  appState.pendingStackConfirm = null;
  // スタック配列を正規化します
  const stackArr = Array.isArray(localStack) ? localStack : [];
  // 空スタック時の表示を設定します
  if (stackArr.length === 0) {
    // 空メッセージを表示します
    listEl.innerHTML = '<div class="lane-empty">待機中のローカルスタックはありません。</div>';
    // タイトルを更新します
    if (titleEl) {
      // 待機なし表示にします
      titleEl.textContent = "ローカルスタックなし";
    }
    // バッジを更新します
    if (badgeEl) {
      // バッジをクリアします
      badgeEl.textContent = "-";
    }
    // メタ行をクリアします
    if (metaEl) {
      // メタ行をクリアします
      metaEl.textContent = "すべてのスタックが公開済みまたは未登録です。";
    }
    // 公開ボタンを無効化します
    if (pubBtn) {
      // 無効化します
      pubBtn.disabled = true;
    }
    // 差し戻しボタンを無効化します
    if (dropBtn) {
      // 無効化します
      dropBtn.disabled = true;
    }
    // ロック案内を更新します
    if (lockNoteEl) {
      // 空文字にします
      lockNoteEl.textContent = "";
    }
    // 詳細4タブ表示をクリアします
    renderLocalStackDetailTabs(null, null);
    // 終了します
    return;
  }

  // フォーカス対象Issueを決定します（未指定または不在時は先頭Layer 1を選択）
  const candIssue = Number(focusIssueNumber || appState.selectedStackIssue || 0);
  // 配列内で一致する層を探索します
  const selectedLayer = stackArr.find((x) => Number(x.issue_number) === candIssue) || stackArr[0];
  // 選択中Issue番号を状態へ保存します
  appState.selectedStackIssue = Number(selectedLayer.issue_number);

  // 左側キュー一覧HTMLを構築します
  listEl.innerHTML = stackArr
    .map((layer, idx) => {
      // 層番号を取得します
      const lNo = Number(layer.layer_number || idx + 1);
      // Issue番号を取得します
      const iNo = Number(layer.issue_number || 0);
      // 選択状態クラスを判定します
      const selCls = iNo === appState.selectedStackIssue ? "is-selected" : "";
      // 公開可否ラベルを決定します
      const stateTag = layer.publishable
        ? "READY TO SQUASH"
        : layer.status === "needs_review"
          ? "HUMAN-CHECK待ち"
          : layer.status === "conflict"
            ? "CONFLICT"
            : "Layer 1 反映待ち";
      // キュー項目ボタンHTMLを返却します
      return `
        <button type="button" class="stack-queue-item ${selCls}" data-queue-issue="${escapeHtml(iNo)}">
          <div class="local-stack-card-top">
            <span>Layer ${escapeHtml(lNo)} · #${escapeHtml(iNo)}</span>
            <span class="micro-pill">${escapeHtml(stateTag)}</span>
          </div>
          <div class="local-stack-card-sub">
            <span>${escapeHtml(layer.pbi_id || "-")}</span>
            <span class="mono-num">${escapeHtml(layer.diff_stat || "取得不可")}</span>
          </div>
        </button>
      `;
    })
    .join("");

  // キュー項目クリックイベントをバインドします
  listEl.querySelectorAll(".stack-queue-item[data-queue-issue]").forEach((btn) => {
    // クリック時に選択層を切り替えて再描画します
    btn.addEventListener("click", () => {
      // 対象Issue番号を取得します
      const targetNo = Number(btn.getAttribute("data-queue-issue") || 0);
      // 選択Issueを更新します
      appState.selectedStackIssue = targetNo;
      // パネルを再描画します
      renderLocalStackQueuePanel(stackArr, targetNo);
    });
  });

  // 選択中層のヘッダー情報とボタン活性・ロック表示を更新します
  const selLayerNo = Number(selectedLayer.layer_number || 1);
  // タイトルを更新します
  if (titleEl) {
    // 層番号・Issue・PBIを表示します
    titleEl.textContent = `Layer ${selLayerNo} · Issue #${selectedLayer.issue_number} (${selectedLayer.pbi_id || "-"})`;
  }
  // ステータスバッジを更新します
  if (badgeEl) {
    // ステータス文字列を設定します
    badgeEl.textContent = selectedLayer.publishable ? "READY TO SQUASH" : String(selectedLayer.status || "waiting_parent");
  }
  // メタ行を更新します
  if (metaEl) {
    // ブランチ親子関係と差分統計を表示します
    metaEl.textContent = `${selectedLayer.base_branch || "main"} ← ${selectedLayer.head_branch || "-"} · ${selectedLayer.diff_stat || "取得不可"}`;
  }
  // 差し戻しボタンを有効化します
  if (dropBtn) {
    // 有効化します
    dropBtn.disabled = false;
  }
  // 最下層かつ公開可能状態のみ公開ボタンを有効化します
  if (pubBtn) {
    // publishableのみ有効化します
    pubBtn.disabled = !Boolean(selectedLayer.publishable);
  }
  // 順序ロック案内文言を設定します
  if (lockNoteEl) {
    // 公開可能な最下層の場合
    if (selectedLayer.publishable) {
      // 公開可能ガイダンスを表示します
      lockNoteEl.textContent = "最下層（Layer 1）のため確認ダイアログ後に main へ Squash 反映できます。";
    } else if (selectedLayer.status === "needs_review") {
      // HUMAN-CHECK解消待ち案内を表示します
      lockNoteEl.textContent = "HUMAN-CHECK 解消待ち（ロック中）: HUMAN-CHECK タブで確認・解消してください。";
    } else if (selectedLayer.status === "conflict") {
      // 競合案内を表示します
      lockNoteEl.textContent = "競合解消待ち（ロック中）: 手動 Restack または差し戻しを行ってください。";
    } else {
      // Layer 2以降の順序ロック案内を表示します
      lockNoteEl.textContent = "Layer 1 反映待ち（ロック中）: 順序逆転を防ぐため下位層の公開完了まで実行できません。";
    }
  }

  // タブ表示状態を最新化します
  switchLocalStackDetailTab(appState.localStackTab || "diff");

  // キャッシュ済みDiffまたはAPIからDiff詳細を取得します
  const issueKey = String(selectedLayer.issue_number);
  // キャッシュ済みの詳細データを取得します
  let detailData = appState.stackDiffByIssue[issueKey] || null;
  // 先に既存キャッシュまたは選択層メタで描画します
  renderLocalStackDetailTabs(selectedLayer, detailData);
  // skipFetch未指定時のみAPIへ詳細取得します
  if (!options.skipFetch) {
    // Diff APIから最新詳細を取得します
    try {
      // GET /api/v1/stack/{issue_number}/diff を呼び出します
      detailData = await apiFetchJson(`/api/v1/stack/${encodeURIComponent(issueKey)}/diff`);
      // キャッシュへ保存します
      appState.stackDiffByIssue[issueKey] = detailData;
      // 取得中に別層へ切り替わっていなければ再描画します
      if (Number(appState.selectedStackIssue) === Number(selectedLayer.issue_number)) {
        // 4タブ詳細表示を更新します
        renderLocalStackDetailTabs(selectedLayer, detailData);
      }
    } catch (err) {
      // Diff取得失敗時は注意欄へエラーを表示します
      const noticeEl = document.getElementById("stack-diff-notice");
      // 注意要素が存在する場合
      if (noticeEl) {
        // 表示します
        noticeEl.hidden = false;
        // エラーメッセージを設定します
        noticeEl.textContent = `差分詳細の取得に失敗しました: ${err.message || err}`;
      }
    }
  }
}

// @spec FN-AUT-184 INT-AUT-184 renderLocalStackDetailTabs
// SCR-009-C07の4タブ（ローカルDiff / Stage B 4区分 / HUMAN-CHECK / 完了コメント案）の中身を描画する補助関数です
function renderLocalStackDetailTabs(layer, detailData) {
  // Diff注意欄要素を取得します
  const noticeEl = document.getElementById("stack-diff-notice");
  // 変更ファイル一覧要素を取得します
  const filesEl = document.getElementById("stack-diff-files");
  // Diff本文要素を取得します
  const diffPreEl = document.getElementById("stack-diff-text");
  // レビューパネル要素を取得します
  const revEl = document.getElementById("stack-review-panel");
  // HUMAN-CHECKパネル要素を取得します
  const hcEl = document.getElementById("stack-hc-panel");
  // 完了コメントプレビュー要素を取得します
  const cmtEl = document.getElementById("stack-comment-preview");
  // 層が未選択の場合は全タブを空表示にします
  if (!layer) {
    // 警告通知要素がある場合は非表示化して本文を消去します
    if (noticeEl) {
      // 通知枠を非表示にします
      noticeEl.hidden = true;
      // 通知文言を空にします
      noticeEl.textContent = "";
    }
    // 変更ファイル一覧要素がある場合は一覧HTMLを消去します
    if (filesEl) {
      // ファイル一覧HTMLを空にします
      filesEl.innerHTML = "";
    }
    // Diff本文要素がある場合はテキストを消去します
    if (diffPreEl) {
      // Diffテキストを空にします
      diffPreEl.textContent = "";
    }
    // レビューパネル要素がある場合はHTMLを消去します
    if (revEl) {
      // レビューHTMLを空にします
      revEl.innerHTML = "";
    }
    // HUMAN-CHECKパネル要素がある場合はHTMLを消去します
    if (hcEl) {
      // HC一覧HTMLを空にします
      hcEl.innerHTML = "";
    }
    // 完了コメントプレビュー要素がある場合は本文を消去します
    if (cmtEl) {
      // プレビュー文言を空にします
      cmtEl.textContent = "";
    }
    // 終了します
    return;
  }

  // 1. ローカルDiffタブを描画します
  if (noticeEl) {
    // 注意メッセージを組み立てます
    const notes = [];
    // 非Gitまたは差分取得不可の場合
    if (detailData && detailData.diff_available === false) {
      // 理由を追加します
      notes.push(detailData.unavailable_reason || "ローカル差分を取得できませんでした。");
    }
    // ファイル上限超過時
    if (detailData && detailData.files_truncated) {
      // 上限省略注記を追加します
      notes.push("変更ファイル一覧は上限（200件）で省略されています。");
    }
    // Diffサイズ上限超過時
    if (detailData && detailData.diff_truncated) {
      // サイズ省略注記を追加します
      notes.push(`統合Diffは上限（200KB / 2,000行）で省略されています（全 ${detailData.total_diff_lines || 0} 行）。`);
    }
    // 注記有無で表示を切り替えます
    noticeEl.hidden = notes.length === 0;
    // 注記文言を設定します
    noticeEl.textContent = notes.join(" ");
  }
  // 変更ファイル一覧を描画します
  if (filesEl) {
    // ファイル配列を取得します
    const files = (detailData && Array.isArray(detailData.files)) ? detailData.files : [];
    // ファイル行HTMLを出力します
    filesEl.innerHTML = files.length > 0
      ? files
          .map((f) => {
            // バイナリ表記か行増減表記かを決定します
            const statTxt = f.binary ? "binary" : `+${Number(f.added || 0)} / -${Number(f.deleted || 0)}`;
            // ファイル行を返却します
            return `<div class="mono-num"><span>${escapeHtml(f.path)}</span> (<span>${escapeHtml(statTxt)}</span>)</div>`;
          })
          .join("")
      : "<div>変更ファイル詳細なし（取得中または非Git環境）</div>";
  }
  // 統合Diff本文を描画します
  if (diffPreEl) {
    // Diff本文または代替メッセージを設定します
    diffPreEl.textContent = detailData
      ? (detailData.diff_text || "(差分テキストなし)")
      : "差分を読み込み中...";
  }

  // 2. Stage B 独立レビュー4区分タブを描画します
  if (revEl) {
    // サマリー辞書を取得します
    const sb = (detailData && detailData.stage_b_review_summary) || layer.stage_b_review_summary || {};
    // 判定文字列を取得します
    const dec = String(sb.decision || "未実施");
    // 4区分件数と要約を描画します
    revEl.innerHTML = `
      <p><strong>最終独立レビュー判定:</strong> <span class="micro-pill">${escapeHtml(dec)}</span></p>
      <ul>
        <li>MUST（ブロッカー）: ${escapeHtml(Number(sb.must_count || 0))} 件</li>
        <li>HUMAN-CHECK（要確認）: ${escapeHtml(Number(sb.human_check_count || 0))} 件</li>
        <li>SHOULD（推奨改善）: ${escapeHtml(Number(sb.should_count || 0))} 件</li>
        <li>NITS（軽微）: ${escapeHtml(Number(sb.nits_count || 0))} 件</li>
      </ul>
      <p>${escapeHtml(sb.summary || "サマリー記載なし")}</p>
    `;
  }

  // 3. HUMAN-CHECK 確認・解消タブを描画します
  if (hcEl) {
    // 未解消HC配列を取得します
    const pendingHcs = (detailData && Array.isArray(detailData.human_checks))
      ? detailData.human_checks
      : (Array.isArray(layer.human_checks) ? layer.human_checks : []);
    // 解消済みHC履歴配列を取得します
    const resolvedHcs = (detailData && Array.isArray(detailData.resolved_human_checks))
      ? detailData.resolved_human_checks
      : (Array.isArray(layer.resolved_human_checks) ? layer.resolved_human_checks : []);
    // 未解消HCカードHTMLを構築します
    const pendingHtml = pendingHcs.length > 0
      ? pendingHcs
          .map((hc) => {
            // 選択肢一覧を整形します
            const opts = Array.isArray(hc.options) ? hc.options.map((o) => escapeHtml(o)).join(" / ") : "-";
            // カードHTMLを返却します
            return `
              <article class="raw-inspector-card">
                <p><strong>${escapeHtml(hc.id || "HC")}</strong>: ${escapeHtml(hc.topic || "")}</p>
                <p>選択肢: ${opts}</p>
                <p>AI推奨案: ${escapeHtml(hc.recommendation || "-")}</p>
                <p>未決定時の影響: ${escapeHtml(hc.impact_if_undecided || "-")}</p>
              </article>
            `;
          })
          .join("") + `<button type="button" id="btn-stack-resolve-hc" class="solid-cta-btn" data-resolve-issue="${escapeHtml(layer.issue_number)}">未解消 HUMAN-CHECK を承認して解消する</button>`
      : "<p>未解消の HUMAN-CHECK はありません。</p>";
    // 解消済み履歴HTMLを構築します
    const resolvedHtml = resolvedHcs.length > 0
      ? `<hr /><p><strong>解消済み履歴 (${escapeHtml(resolvedHcs.length)}件)</strong></p><ul>${resolvedHcs.map((h) => `<li>${escapeHtml(h.id || "HC")}: ${escapeHtml(h.resolution_note || h.topic || "解消済み")}</li>`).join("")}</ul>`
      : "";
    // HCパネルへ反映します
    hcEl.innerHTML = `${pendingHtml}${resolvedHtml}`;
    // 解消ボタンイベントをバインドします
    const resolveBtn = document.getElementById("btn-stack-resolve-hc");
    // ボタンが存在する場合のみイベント登録します
    if (resolveBtn) {
      // クリック時にresolve-review APIを実行します
      resolveBtn.addEventListener("click", async () => {
        // 対象Issue番号を取得します
        const targetNo = Number(resolveBtn.getAttribute("data-resolve-issue") || 0);
        // 解消APIを実行します
        await executeStackGuiOperation(`/api/v1/stack/${encodeURIComponent(String(targetNo))}/resolve-review`, {
          resolution_note: "GUIの日報ドロワーから確認・承認解消",
        });
      });
    }
  }

  // 4. 完了コメント案プレビュータブを描画します
  if (cmtEl) {
    // 非汚染プレビュー文字列または読み込み中メッセージを設定します
    cmtEl.textContent = detailData
      ? (detailData.completion_comment_preview || "(完了コメントプレビューなし)")
      : "完了コメントプレビューを読み込み中...";
  }
}

// @spec FN-AUT-184 INT-AUT-184 executeStackGuiOperation
// スタック操作APIを実行してフィードバック・キャッシュ・画面全体を更新する共通補助関数です
async function executeStackGuiOperation(apiPath, payloadObj) {
  // フィードバック表示要素を取得します
  const fbEl = document.getElementById("stack-action-feedback");
  // API呼び出しを実行します
  try {
    // POSTリクエストを送信します
    const res = await apiFetchJson(apiPath, {
      method: "POST",
      body: JSON.stringify(payloadObj || {}),
    });
    // Diffキャッシュをクリアして最新化を促します
    appState.stackDiffByIssue = {};
    // フィードバック要素があれば成功メッセージを表示します
    if (fbEl) {
      // 成功クラスを設定します
      fbEl.className = "submit-feedback";
      // 結果メッセージを設定します
      fbEl.textContent = res.message || `操作を完了しました (${res.status || "OK"})`;
    }
    // 概要とレポート/キュー画面を再取得・再描画します
    await refreshOverview();
    // 最新のスタック一覧でキューパネルを再描画します
    const latestStack = (appState.overview && appState.overview.local_stack) || [];
    // キューパネルを再描画します
    await renderLocalStackQueuePanel(latestStack, appState.selectedStackIssue);
    // 操作結果オブジェクトを返却します
    return res;
  } catch (err) {
    // フィードバック要素があればエラーを表示します
    if (fbEl) {
      // エラークラスを設定します
      fbEl.className = "submit-feedback is-error";
      // エラーメッセージを設定します
      fbEl.textContent = err.message || "スタック操作に失敗しました";
    }
    // nullを返却します
    return null;
  }
}

// @spec FN-AUT-075 INT-AUT-075 renderSelectedReportBody
// SCR-009 で現在選択中のレポート本文と状態バッジを描画する関数です
function renderSelectedReportBody(baseSyncedState) {
  // 対象レポートを検索します
  const target = appState.reports.find((r) => r.report_id === appState.selectedReportId) || appState.reports[0];
  // 存在しない場合は終了します
  if (!target) {
    // 終了します
    return;
  }
  // 相対パス表示を更新します
  document.getElementById("report-rel-path").textContent = target.file_rel_path || "-";
  // 安全なMarkdownレンダリング結果を反映します
  document.getElementById("scr-009-c02").innerHTML = renderSafeMarkdown(target.markdown_body || "");

  // SCR-009-C06 ステータスバッジを更新します
  const badgeEl = document.getElementById("scr-009-c06");
  // 返答済みの場合
  if (target.reply_status === "replied") {
    // 緑ピルを設定します
    badgeEl.className = "status-pill is-ok";
    // 文言を設定します
    badgeEl.innerHTML = '<span class="led-dot" aria-hidden="true"></span>返答済み';
  } else if (target.reply_status === "pending_decision") {
    // アンバーピルを設定します
    badgeEl.className = "status-pill is-pending";
    // 文言を設定します
    badgeEl.innerHTML = '<span class="led-dot" aria-hidden="true"></span>判断待ち';
  } else {
    // 確認済みピルを設定します
    badgeEl.className = "status-pill is-ok";
    // 別経路解消済みフラグがある場合は補助ラベルを表示します
    const ackLabel = target.resolved_elsewhere ? "確認済み（別経路解消済）" : "確認済み";
    // 文言を設定します
    badgeEl.innerHTML = `<span class="led-dot" aria-hidden="true"></span>${ackLabel}`;
  }
  // 同期プレビューを更新します
  updateReplySyncPreview(baseSyncedState);
}

// @spec FN-AUT-076 INT-AUT-076 updateReplySyncPreview
// 入力欄の指示タグをバックエンド同一規則で解析して SCR-009-C05 同期プレビューを更新する関数です
function updateReplySyncPreview(baseSyncedState) {
  // プレビュー表示要素を取得します
  const preEl = document.getElementById("scr-009-c05");
  // 要素が無い場合は終了します
  if (!preEl) {
    // 終了します
    return;
  }
  // ベース状態オブジェクトを解決します（未指定時は保持中の最新synced_stateを参照）
  const base =
    baseSyncedState && typeof baseSyncedState === "object"
      ? baseSyncedState
      : (typeof appState !== "undefined" && appState.lastSyncedState) || {};
  // 入力欄の生テキストを取得します
  const rawDraft = (document.getElementById("reply-comment-input")?.value || "").trim();
  // コードフェンス（```...```）を除外します
  const noFences = rawDraft.replace(/```[\s\S]*?```/g, "");
  // 単一行・複数行のHTMLコメント（<!-- ... -->）を除外します
  const noHtmlComments = noFences.replace(/<!--[\s\S]*?-->/g, "");
  // 閉じタグ欠落コメント行および引用説明行（>開始行）を除外します
  const activeLines = noHtmlComments
    .split(/\r?\n/)
    .filter((line) => !line.trim().startsWith("<!--") && !line.trimStart().startsWith(">"));
  // インラインコードスパン（`...`）内の例示を除外します
  const cleanText = activeLines.join("\n").replace(/`[^`\r\n]*`/g, "");
  // プレースホルダ書式（ASM-xxx / PBI-xxx / HC-xx-01 / #xx 等）の除外正規表現です
  const placeholderIdRe = /^(?:[A-Za-z]+-[xXnN]{2,}(?:-\d+)?|#?[xX]{2,})$/;

  // 既存6キーを複製して状態リセットを防止します
  const approved = new Set(base.approved_ids || []);
  // 差し戻し集合を複製します
  const rejected = new Set(base.rejected_ids || []);
  // 優先順配列を複製します
  let priority = Array.from(base.priority_order || []);
  // 再スタック要求配列を複製します
  const restackRequests = Array.from(base.restack_requests || []);
  // スタック除外対象配列を複製します
  const dropStackTargets = Array.from(base.drop_stack_targets || []);
  // 解消済みHC ID集合を複製します
  const resolvedHcIds = new Set(base.resolved_hc_ids || []);

  // [APPROVE: ...] をプレビュー適用します
  for (const m of cleanText.matchAll(/\[APPROVE:\s*([A-Za-z0-9_,\s#-]+)\]/g)) {
    // カンマ区切り各IDを走査します
    for (const tok of m[1].split(",")) {
      // 前後空白を除去します
      const v = tok.trim();
      // 空文字列およびプレースホルダはスキップします
      if (!v || placeholderIdRe.test(v)) {
        // 次のトークンへ進みます
        continue;
      }
      // 承認追加・差戻削除します
      approved.add(v);
      // 差戻集合から除去します
      rejected.delete(v);
      // HC系IDはresolved_hc_idsへも同時反映します
      if (v.toUpperCase().startsWith("HC-")) {
        // 解消済みHC集合へ追加します
        resolvedHcIds.add(v);
      }
    }
  }
  // [REJECT: ...] をプレビュー適用します
  for (const m of cleanText.matchAll(/\[REJECT:\s*([A-Za-z0-9_,\s#-]+)\]/g)) {
    // カンマ区切り各IDを走査します
    for (const tok of m[1].split(",")) {
      // 前後空白を除去します
      const v = tok.trim();
      // 空文字列およびプレースホルダはスキップします
      if (!v || placeholderIdRe.test(v)) {
        // 次のトークンへ進みます
        continue;
      }
      // 差戻追加・承認削除します
      rejected.add(v);
      // 承認集合から除去します
      approved.delete(v);
    }
  }
  // [PRIORITY: ...] をプレビュー適用します
  for (const m of cleanText.matchAll(/\[PRIORITY:\s*([0-9#,\s]+)\]/g)) {
    // 優先Issue配列を組み立てます
    const parsedNums = [];
    // 各トークンから数値を抽出します
    for (const tok of m[1].split(",")) {
      // 数字文字列を取り出します
      const nm = tok.match(/(\d+)/);
      // 数字があれば追加します
      if (nm) {
        // 数値変換して重複回避します
        const numVal = Number(nm[1]);
        // 未追加なら格納します
        if (!parsedNums.includes(numVal)) {
          // 優先順位配列へ追加します
          parsedNums.push(numVal);
        }
      }
    }
    // 1件以上抽出できた場合は優先順位を上書きします
    if (parsedNums.length > 0) {
      // 上書きします
      priority = parsedNums;
    }
  }
  // [RESOLVE: ...] をプレビュー適用します
  for (const m of cleanText.matchAll(/\[RESOLVE:\s*([A-Za-z0-9_,\s#-]+)\]/g)) {
    // カンマ区切り各IDを走査します
    for (const tok of m[1].split(",")) {
      // 前後空白を除去します
      const v = tok.trim();
      // 空文字列およびプレースホルダはスキップします
      if (!v || placeholderIdRe.test(v)) {
        // 次のトークンへ進みます
        continue;
      }
      // 解消済みHC ID集合へ追加します
      resolvedHcIds.add(v);
    }
  }
  // [DROP: ...] をプレビュー適用します
  for (const m of cleanText.matchAll(/\[DROP:\s*([A-Za-z0-9_.,/\s#-]+)\]/g)) {
    // カンマ区切り各ターゲットを走査します
    for (const tok of m[1].split(",")) {
      // 前後空白を除去します
      const v = tok.trim();
      // 空文字列およびプレースホルダはスキップします
      if (!v || placeholderIdRe.test(v)) {
        // 次のトークンへ進みます
        continue;
      }
      // 未登録なら追加します
      if (!dropStackTargets.includes(v)) {
        // 除外対象配列へ追加します
        dropStackTargets.push(v);
      }
    }
  }
  // [RESTACK] および [RESTACK: #xx] をプレビュー適用します
  for (const m of cleanText.matchAll(/\[RESTACK(?::\s*([^\]]*))?\]/g)) {
    // 任意引数文字列を取得します
    const rawArg = m[1];
    // 引数なしの場合は全体再スタックとして扱います
    if (rawArg === undefined || !rawArg.trim()) {
      // 未登録ならALLを追加します
      if (!restackRequests.includes("ALL")) {
        // 全体再スタック要求を追加します
        restackRequests.push("ALL");
      }
      // 次のマッチへ進みます
      continue;
    }
    // 引数ありの場合はカンマ区切りトークンを走査します
    for (const tok of rawArg.split(",")) {
      // 前後空白を除去します
      const v = tok.trim();
      // 空文字列およびプレースホルダはスキップします
      if (!v || placeholderIdRe.test(v)) {
        // 次のトークンへ進みます
        continue;
      }
      // 未登録なら追加します
      if (!restackRequests.includes(v)) {
        // 再スタック要求配列へ追加します
        restackRequests.push(v);
      }
    }
  }

  // 整形済み6キー＋後方互換comment_persists_to_markdown JSONをプレビューへ表示します
  preEl.textContent = JSON.stringify(
    {
      approved_ids: Array.from(approved).sort(),
      rejected_ids: Array.from(rejected).sort(),
      priority_order: priority,
      restack_requests: restackRequests,
      drop_stack_targets: dropStackTargets,
      resolved_hc_ids: Array.from(resolvedHcIds).sort(),
      comment_persists_to_markdown: Boolean(rawDraft),
    },
    null,
    2
  );
}

// @spec FN-AUT-077 INT-AUT-077 buildBoundaryLedHtml
// 4層境界チェック状態を表すLEDドットHTML文字列を生成する補助関数です
function buildBoundaryLedHtml(layerObj) {
  // ステータス文字列を取得します
  const st = (layerObj && layerObj.status) || "OK";
  // ステータスに対応するLEDクラスを決定します
  const cls = st === "ESCAPE_DETECTED" ? "is-escape" : st === "WARNING" ? "is-warn" : "is-ok";
  // LEDアイコンHTML文字列を返却します
  return `<span class="led-dot ${cls}" title="${escapeHtml(st)}"></span>`;
}

// @spec FN-AUT-222 INT-AUT-222 getSelectedEnvRepoId
// 現在選択中のリポジトリフィルタ値（ALL時は空文字）を返す補助関数です
function _getSelectedEnvRepoId() {
  // フィルタセレクト値を取得します
  const selVal = String(document.getElementById("repo-filter")?.value || "ALL").trim();
  // ALLまたは空文字時は未指定として空文字を返します
  return !selVal || selVal === "ALL" ? "" : selVal;
}

// SCR-010-C08 インライン確認ダイアログで待機中の実行コールバックを保持します
let _pendingEnvConfirmAction = null;

// @spec FN-AUT-223 INT-AUT-223 openEnvConfirmDialog
// SCR-010-C08 インライン確認ダイアログを開く補助関数です（window.confirm不使用）
function openEnvConfirmDialog(message, onConfirm, defaultIncludeQuarantined = false) {
  // ダイアログ要素を取得します
  const dialogEl = document.getElementById("env-confirm-dialog");
  // メッセージ要素を取得します
  const msgEl = document.getElementById("env-confirm-message");
  // 隔離残骸包含チェックボックスを取得します
  const chkEl = document.getElementById("chk-env-include-quarantined");
  // 必須要素が存在しない場合は安全に中断します
  if (!dialogEl || !msgEl || !chkEl) {
    // 何もしません
    return;
  }
  // 確認メッセージを設定します
  msgEl.textContent = message;
  // チェックボックス初期状態を設定します
  chkEl.checked = Boolean(defaultIncludeQuarantined);
  // 実行待ちコールバックを保持します
  _pendingEnvConfirmAction = onConfirm;
  // ダイアログを表示します
  dialogEl.hidden = false;
}

// @spec FN-AUT-224 INT-AUT-224 closeEnvConfirmDialog
// SCR-010-C08 インライン確認ダイアログを閉じる補助関数です
function closeEnvConfirmDialog() {
  // ダイアログ要素を取得します
  const dialogEl = document.getElementById("env-confirm-dialog");
  // 要素が存在すれば非表示にします
  if (dialogEl) {
    // 非表示にします
    dialogEl.hidden = true;
  }
  // 実行待ちコールバックを破棄します
  _pendingEnvConfirmAction = null;
}

// @spec FN-AUT-225 INT-AUT-225 ensureEnvCleanupHandlersBound
// SCR-010 のクリーンアップ・確認ダイアログのイベントを1度だけ初期化します
function _ensureEnvCleanupHandlersBound() {
  // 一括クリーンアップボタンを取得します
  const cleanupBtn = document.getElementById("btn-cleanup-stale");
  // 既にバインド済みでなければ登録します
  if (cleanupBtn && !cleanupBtn.dataset.bound) {
    // バインド済みフラグを立てます
    cleanupBtn.dataset.bound = "1";
    // クリック時にインライン確認ダイアログを開きます
    cleanupBtn.addEventListener("click", () => {
      // 最新サマリーを取得します
      const sm = (appState.environmentsData && appState.environmentsData.summary) || {};
      // 既定回収件数を算出します
      const defCnt = Number(sm.stale_session_count || 0) + Number(sm.orphan_lock_count || 0);
      // 隔離残骸件数を取得します
      const qStaleCnt = Number(sm.quarantined_stale_count || 0);
      // 確認メッセージを構築します
      const msg =
        `終了済み・無効PIDの孤立セッション／ロック（既定対象: ${defCnt}件、隔離残骸: ${qStaleCnt}件）を整理します。` +
        "生存中プロセスおよび発行済みレポート履歴は保持されます。";
      // インライン確認ダイアログを開きます
      openEnvConfirmDialog(msg, async (includeQuarantined) => {
        // フィードバック要素を取得します
        const fbEl = document.getElementById("env-action-feedback");
        // 選択中リポジトリIDを取得します
        const activeRepoId = _getSelectedEnvRepoId();
        // 送信ボディを構築します（confirmed: true 必須）
        const reqBody = {
          confirmed: true,
          include_quarantined: Boolean(includeQuarantined),
          include_orphan_locks: true,
        };
        // 個別リポジトリ選択時はrepo_idを明示送信します
        if (activeRepoId) {
          // repo_idを設定します
          reqBody.repo_id = activeRepoId;
        }
        // クリーンアップAPIを呼び出します
        const res = await apiFetchJson("/api/v1/state/cleanup-stale", {
          method: "POST",
          body: JSON.stringify(reqBody),
        });
        // 結果フィードバックを表示します
        if (fbEl) {
          // 結果ステータスと件数を表示します
          fbEl.textContent =
            res.status === "NO_OP"
              ? "整理対象の孤立セッション／ロックはありませんでした。"
              : `クリーンアップ完了: セッション ${Number(res.cleaned_count || 0)}件 / 解放ロック ${(res.released_issues || []).length}件`;
        }
        // ドロワーとコックピットを再描画します
        await Promise.all([loadAndRenderEnvironmentsDrawer(), refreshOverview()]);
      });
    });
  }
  // 確認キャンセルボタンを取得します
  const cancelBtn = document.getElementById("btn-env-confirm-cancel");
  // 未バインドであれば登録します
  if (cancelBtn && !cancelBtn.dataset.bound) {
    // バインド済みフラグを立てます
    cancelBtn.dataset.bound = "1";
    // クリック時にダイアログを閉じます
    cancelBtn.addEventListener("click", () => closeEnvConfirmDialog());
  }
  // 確認実行ボタンを取得します
  const okBtn = document.getElementById("btn-env-confirm-ok");
  // 未バインドであれば登録します
  if (okBtn && !okBtn.dataset.bound) {
    // バインド済みフラグを立てます
    okBtn.dataset.bound = "1";
    // クリック時に待機中コールバックを実行します
    okBtn.addEventListener("click", async () => {
      // コールバックを退避します
      const actionFn = _pendingEnvConfirmAction;
      // チェックボックス状態を取得します
      const incQ = Boolean(document.getElementById("chk-env-include-quarantined")?.checked);
      // ダイアログを閉じます
      closeEnvConfirmDialog();
      // コールバックがあれば実行します
      if (actionFn) {
        // フィードバック要素を取得します
        const fbEl = document.getElementById("env-action-feedback");
        // 例外を捕捉してユーザーへ通知します
        try {
          // 実行します
          await actionFn(incQ);
        } catch (err) {
          // エラーメッセージをフィードバック領域へ表示します
          if (fbEl) {
            // メッセージを表示します
            fbEl.textContent = `操作エラー: ${err.message || err}`;
          }
        }
      }
    });
  }
}

// @spec FN-AUT-078 INT-AUT-078 loadAndRenderEnvironmentsDrawer
// SCR-010 実行環境・隔離詳細ドロワーを取得・描画する関数です
async function loadAndRenderEnvironmentsDrawer() {
  // クリーンアップおよびインライン確認ダイアログのイベントを初期化します
  _ensureEnvCleanupHandlersBound();
  // フィルタ値を取得します
  const envVal = document.getElementById("env-filter-type")?.value || "all";
  // 健全性フィルタ値を取得します
  const healthVal = document.getElementById("env-filter-health")?.value || "all";
  // 選択中リポジトリIDを取得します
  const activeRepoId = _getSelectedEnvRepoId();
  // クエリ文字列を構築します
  const repoQuery = activeRepoId ? `&repo_id=${encodeURIComponent(activeRepoId)}` : "";
  // 環境APIを呼び出します
  const data = await apiFetchJson(`/api/v1/environments?env=${encodeURIComponent(envVal)}&health=${encodeURIComponent(healthVal)}${repoQuery}`);
  // 状態を保持します
  appState.environmentsData = data;

  // サマリー数値を更新します
  const summaryObj = data.summary || {};
  // 環境区分別集計を取得します
  const byType = summaryObj.by_env_type || {};
  // 既定回収対象のスタール件数と孤立ロック件数を算出します
  const staleSessCnt = Number(summaryObj.stale_session_count || 0);
  // 隔離残骸件数を取得します
  const qStaleCnt = Number(summaryObj.quarantined_stale_count || 0);
  // セッション不在ロック件数を取得します
  const orphanLockCnt = Number(summaryObj.orphan_lock_count || 0);
  // 一括クリーンアップボタン要素とバッジ要素を取得します
  const cleanupBtnEl = document.getElementById("btn-cleanup-stale");
  // 件数バッジ要素を取得します
  const staleBadgeEl = document.getElementById("env-stale-count-badge");
  // 件数バッジへ既定回収件数を表示します
  if (staleBadgeEl) {
    // 既定回収対象合計を表示します
    staleBadgeEl.textContent = `${staleSessCnt + orphanLockCnt}件`;
  }
  // 既定回収対象と隔離残骸がともに0件時のみボタンを無効化します
  if (cleanupBtnEl) {
    // ボタン活性状態を更新します
    cleanupBtnEl.disabled = staleSessCnt + orphanLockCnt + qStaleCnt === 0;
  }
  // Local件数を更新します
  document.getElementById("env-count-local").textContent = String(byType.local || 0);
  // Local-VM件数を更新します
  document.getElementById("env-count-local-vm").textContent = String(byType.local_vm || 0);
  // Cloud件数を更新します
  document.getElementById("env-count-cloud").textContent = String(byType.cloud || 0);
  // Unknown（未記録・不正env_type）件数を更新し、1件以上時のみ表示します
  const unknownCountVal = Number(byType.unknown || 0);
  // Unknown件数表示要素を取得します
  const unknownCountEl = document.getElementById("env-count-unknown");
  // Unknownカード要素を取得します
  const unknownCardEl = document.getElementById("env-card-unknown");
  // 件数要素が存在する場合は値を更新します
  if (unknownCountEl) {
    // 欠損・非正規件数を表示します
    unknownCountEl.textContent = String(unknownCountVal);
  }
  // カード要素が存在する場合は件数に応じて表示を切り替えます
  if (unknownCardEl) {
    // 1件以上存在時のみ強調表示します
    unknownCardEl.hidden = unknownCountVal <= 0;
  }

  // ESCAPE_DETECTED バナー制御を行います
  const bannerEl = document.getElementById("scr-010-c01");
  // バナー見出し要素を取得します
  const bannerTitleEl = document.getElementById("escape-banner-title");
  // 監査ログ要素を取得します
  const auditDetailsEl = document.getElementById("scr-010-c06");
  // 脱獄検知セッションを探索します
  const escapedItems = (data.environments || []).filter((e) => e.health_status === "ESCAPE_DETECTED");
  // 検知有無でバナーとログ自動展開を切り替えます
  if (escapedItems.length > 0) {
    // バナーを表示します
    bannerEl.hidden = false;
    // 実際に隔離済みとなったセッションが含まれるか判定します
    const hasQuarantined = escapedItems.some((e) => Boolean(e.quarantined));
    // バナー見出し要素が存在する場合は隔離実態に応じて文言を切り替えます
    if (bannerTitleEl) {
      // 自動隔離ONで停止・隔離済みか自動隔離OFF検知のみかを反映します
      bannerTitleEl.textContent = hasQuarantined
        ? "[ERR-ENV-005] 実行環境の境界逸脱・脱獄を検知し対象ワーカーを停止・隔離しました"
        : "[ERR-ENV-005] 実行環境の境界逸脱・脱獄を検知しました（自動隔離OFF：手動隔離または設定確認が必要です）";
    }
    // 詳細理由テキストを設定します
    const firstEv = (escapedItems[0].escape_events && escapedItems[0].escape_events[0]) || {};
    // 要約を表示します
    document.getElementById("escape-banner-detail").textContent =
      firstEv.detail || `セッション ${escapedItems[0].session_id} で境界逸脱を検知しました。`;
    // 異常時は監査ログを自動展開します
    auditDetailsEl.open = true;
  } else {
    // バナーを非表示にします
    bannerEl.hidden = true;
    // 正常時は初期折りたたみとします
    auditDetailsEl.open = false;
  }

  // セッションテーブル本体を描画します
  const tbody = document.getElementById("env-sessions-tbody");
  // 全セッション行を生成します
  tbody.innerHTML = (data.environments || [])
    .map((sess) => {
      // 4層チェック各状態を取得します
      const bc = sess.boundary_checks || {};
      // 隔離・解除アクションボタンを決定します
      const actionBtn = sess.quarantined
        ? `<button type="button" class="secondary-glass-btn" data-quarantine-action="release" data-session-id="${escapeHtml(sess.session_id)}" data-issue-number="${escapeHtml(sess.issue_number)}">再審査・解除</button>`
        : `<button type="button" class="secondary-glass-btn" data-quarantine-action="quarantine" data-session-id="${escapeHtml(sess.session_id)}" data-issue-number="${escapeHtml(sess.issue_number)}">手動隔離</button>`;
      // スタール状態バッジを決定します
      const staleBadge = sess.is_stale
        ? (sess.cleanable_by_default
          ? ' <span class="micro-pill stale-badge">スタール（プロセス不在）</span>'
          : ' <span class="micro-pill stale-badge">隔離残骸（プロセス不在）</span>')
        : "";
      // 正整数Issue番号が紐づく場合はロック解除ボタンを併設します（生存PID時は無効化）
      const sessIssueNo = Number(sess.issue_number || 0);
      // ロック解除ボタンHTMLを組み立てます
      const releaseBtn =
        sessIssueNo > 0 && sess.session_id !== "daemon-control-plane"
          ? ` <button type="button" class="danger-glass-btn" data-release-issue="${escapeHtml(sessIssueNo)}" ${sess.is_pid_alive ? 'disabled title="生存中プロセスのため先に停止または隔離してください"' : ""}>ロック解除</button>`
          : "";
      // 1行分のHTMLを返却します
      return `
        <tr>
          <td class="mono-num">${escapeHtml(sess.session_id)}</td>
          <td>${escapeHtml(sess.repo_id)} #${escapeHtml(sess.issue_number)}</td>
          <td><span class="micro-pill">${escapeHtml(sess.env_type || "unknown")}</span></td>
          <td class="mono-num">${escapeHtml(sess.worktree_rel_path)}</td>
          <td>${buildBoundaryLedHtml(bc.worktree_containment)} ${buildBoundaryLedHtml(bc.docker_isolation)} ${buildBoundaryLedHtml(bc.command_safety)} ${buildBoundaryLedHtml(bc.identity_gate)}</td>
          <td>${escapeHtml(sess.runtime_state)}${staleBadge} ${actionBtn}${releaseBtn}</td>
        </tr>
      `;
    })
    .join("");

  // テーブル内の隔離・解除ボタンへイベントをバインドします
  tbody.querySelectorAll("button[data-quarantine-action]").forEach((btn) => {
    // クリック時にAPIへ隔離・解除リクエストを送ります
    btn.addEventListener("click", async () => {
      // セッションIDを取得します
      const sid = btn.getAttribute("data-session-id");
      // アクションを取得します
      const act = btn.getAttribute("data-quarantine-action");
      // Issue番号を取得します
      const issueNo = Number(btn.getAttribute("data-issue-number") || "0");
      // 隔離APIリクエストボディを構築します
      const qBody = {
        action: act,
        issue_number: issueNo,
        reason: act === "release" ? "GUIからの再審査・隔離解除" : "GUIからの手動隔離指示",
      };
      // 個別リポジトリ選択時はrepo_idを連携します
      if (activeRepoId) {
        // repo_idを設定します
        qBody.repo_id = activeRepoId;
      }
      // 隔離APIを呼び出します
      await apiFetchJson(`/api/v1/environments/${encodeURIComponent(sid)}/quarantine`, {
        method: "POST",
        body: JSON.stringify(qBody),
      });
      // ドロワーとコックピットを再描画します
      await Promise.all([loadAndRenderEnvironmentsDrawer(), refreshOverview()]);
    });
  });

  // SCR-010-C07 進行中Issueロック一覧テーブルを描画します
  const locksList = data.in_progress_locks || [];
  // ロック件数バッジを更新します
  const lockCountBadge = document.getElementById("env-lock-count-badge");
  // 要素が存在する場合は件数を反映します
  if (lockCountBadge) {
    // 件数を設定します
    lockCountBadge.textContent = `${locksList.length}件`;
  }
  // ロックテーブル本体要素を取得します
  const locksTbody = document.getElementById("env-locks-tbody");
  // 要素が存在する場合のみ描画します
  if (locksTbody) {
    // ロック0件時は案内行を表示します
    if (locksList.length === 0) {
      // 空メッセージ行を設定します
      locksTbody.innerHTML = '<tr><td colspan="5">進行中Issueロックはありません。</td></tr>';
    } else {
      // 各ロック行のHTMLを生成します
      locksTbody.innerHTML = locksList
        .map((lk) => {
          // 生存PIDがある場合は解除ボタンを無効化します（HC-81-02案B）
          const hasAlive = Number(lk.alive_session_count || 0) > 0;
          // 状態バッジを決定します
          let statusLabel = '<span class="micro-pill">稼働中</span>';
          // スタール理由別の表示ラベルを決定します
          if (lk.stale_reason === "no_active_session") {
            // セッション不在ロック表示です
            statusLabel = '<span class="micro-pill stale-badge">セッション不在</span>';
          } else if (lk.stale_reason === "quarantined_only") {
            // 隔離残骸のみ表示です
            statusLabel = '<span class="micro-pill stale-badge">隔離残骸（プロセス不在）</span>';
          } else if (lk.is_stale) {
            // プロセス不在スタール表示です
            statusLabel = '<span class="micro-pill stale-badge">スタール（プロセス不在）</span>';
          }
          // PID一覧文字列を構築します
          const pidsText = (lk.pids || []).length > 0 ? lk.pids.join(", ") : "-";
          // 1行分のHTMLを返却します
          return `
            <tr>
              <td class="mono-num">#${escapeHtml(lk.issue_number)}</td>
              <td>${statusLabel}</td>
              <td class="mono-num">${escapeHtml(lk.alive_session_count)} / ${escapeHtml(lk.stale_session_count)} / ${escapeHtml(lk.quarantined_stale_count)}</td>
              <td class="mono-num">${escapeHtml(pidsText)}</td>
              <td><button type="button" class="danger-glass-btn" data-release-issue="${escapeHtml(lk.issue_number)}" ${hasAlive ? 'disabled title="生存中プロセスのため先に停止または隔離してください"' : ""}>ロック解除</button></td>
            </tr>
          `;
        })
        .join("");
    }
  }

  // セッション表・ロック表双方の「ロック解除」ボタンへイベントをバインドします
  document.querySelectorAll("#scr-010 button[data-release-issue]").forEach((btn) => {
    // クリック時にインライン確認ダイアログ経由でロック解除を実行します
    btn.addEventListener("click", () => {
      // 対象Issue番号を取得します
      const relIssueNo = Number(btn.getAttribute("data-release-issue") || "0");
      // 不正番号時は中断します
      if (!(relIssueNo > 0)) {
        // 何もしません
        return;
      }
      // 確認ダイアログを開きます
      openEnvConfirmDialog(
        `Issue #${relIssueNo} の進行中ロックを解除します（OSプロセス停止は行いません）。`,
        async (includeQuarantined) => {
          // フィードバック要素を取得します
          const fbEl = document.getElementById("env-action-feedback");
          // リクエストボディを構築します
          const relBody = {
            include_quarantined: Boolean(includeQuarantined),
            reason: "GUIからの進行中ロック解除",
          };
          // 個別リポジトリ選択時はrepo_idを連携します
          if (activeRepoId) {
            // repo_idを設定します
            relBody.repo_id = activeRepoId;
          }
          // ロック解除APIを呼び出します
          const res = await apiFetchJson(`/api/v1/state/in-progress/${encodeURIComponent(relIssueNo)}/release`, {
            method: "POST",
            body: JSON.stringify(relBody),
          });
          // 結果フィードバックを表示します
          if (fbEl) {
            // 結果を表示します
            fbEl.textContent =
              res.status === "NO_OP"
                ? `Issue #${relIssueNo}: 削除対象なし（隔離残骸を保持しました）`
                : `Issue #${relIssueNo} のロック解除完了（削除セッション: ${Number(res.removed_session_count || 0)}件）`;
          }
          // ドロワーとコックピットを再描画します
          await Promise.all([loadAndRenderEnvironmentsDrawer(), refreshOverview()]);
        },
      );
    });
  });

  // マスク済み監査証跡ログを表示します
  const auditPre = document.getElementById("env-audit-log-pre");
  // イベント一覧を整形します
  const events = data.audit_events || [];
  // イベント有無に応じて出力を切り替えます
  auditPre.textContent =
    events.length > 0
      ? events.map((ev) => `[${ev.timestamp_jst}] [${ev.error_code}] ${ev.action} (${ev.session_id}): ${ev.detail}`).join("\n")
      : "監査イベントはありません。";
}

// 思考レベル識別子に対する日本語表示ラベル対応表です
const THINKING_LEVEL_LABELS = {
  // 既定値ラベルです
  default: "既定 (default)",
  // 低レベルラベルです
  low: "低 (low)",
  // 中レベルラベルです
  medium: "中 (medium)",
  // 高レベルラベルです
  high: "高 (high)",
  // 超高レベルラベルです
  xhigh: "超高 (xhigh)",
  // 最大レベルラベルです
  max: "最大 (max)",
};

// @spec FN-AUT-159 INT-AUT-159 syncModelAndThinkingElements
// モデル・思考レベルselect要素を指定プロバイダのカタログに同期する共通ヘルパー関数です
function _syncModelAndThinkingElements(
  providerName,
  modelEl,
  thinkingEl,
  preferredModel,
  preferredThinking,
  allowInherit = false
) {
  // モデルまたは思考レベル要素が存在しない場合は終了します
  if (!modelEl || !thinkingEl) {
    // 早期リターンします
    return;
  }
  // 継承モードかつプロバイダが空文字の場合は既定継承表示として固定します
  if (allowInherit && !String(providerName || "").trim()) {
    // モデルselectへ継承選択肢を設定します
    modelEl.innerHTML = '<option value="">(リポジトリ既定を継承)</option>';
    // モデルselectを無効化します
    modelEl.disabled = true;
    // 思考レベルselectへ継承選択肢を設定します
    thinkingEl.innerHTML = '<option value="">(リポジトリ既定を継承)</option>';
    // 思考レベルselectを無効化します
    thinkingEl.disabled = true;
    // 処理を終了します
    return;
  }
  // 継承以外の選択時はモデルselectを有効化します
  modelEl.disabled = false;
  // カタログ辞書を取得します
  const catalog = appState.providerCatalog || {};
  // プロバイダプロファイルを取得します
  const profile = catalog[String(providerName || "antigravity")] || null;
  // プロバイダ定義のモデル一覧を解決します
  const models =
    profile && Array.isArray(profile.models) && profile.models.length > 0
      ? profile.models
      : [{ id: "", display_name: "CLI既定モデル", thinking_levels: ["default"], default_thinking_level: "default" }];

  // モデルselectの子要素を初期化します
  modelEl.innerHTML = "";
  // 各モデルoptionを生成します
  models.forEach((m) => {
    // option要素を生成します
    const opt = document.createElement("option");
    // モデルIDを値へ設定します
    opt.value = String(m.id || "");
    // モデル表示名を設定します
    opt.textContent = String(m.display_name || m.id || "CLI既定モデル");
    // モデルselectへ追加します
    modelEl.appendChild(opt);
  });

  // 優先指定モデルが選択肢に含まれるか確認します
  const hasPreferredModel =
    preferredModel !== undefined &&
    preferredModel !== null &&
    models.some((m) => String(m.id || "") === String(preferredModel));
  // プロバイダ既定モデルが選択肢に含まれるか確認します
  const hasProfileDefault =
    profile &&
    profile.default_model !== undefined &&
    models.some((m) => String(m.id || "") === String(profile.default_model || ""));
  // 選択モデルIDを確定します
  const resolvedModel = hasPreferredModel
    ? String(preferredModel)
    : (hasProfileDefault ? String(profile.default_model || "") : String(models[0].id || ""));
  // モデルselectの値を反映します
  modelEl.value = resolvedModel;

  // 一致モデルの思考レベル一覧を取得します
  const matchedModel = models.find((m) => String(m.id || "") === resolvedModel) || models[0];
  // 許可されている思考レベル一覧を確定します
  const levels =
    Array.isArray(matchedModel.thinking_levels) && matchedModel.thinking_levels.length > 0
      ? matchedModel.thinking_levels
      : ["default"];

  // 思考レベルselectの子要素を初期化します
  thinkingEl.innerHTML = "";
  // 各許可レベルをoptionとして追加します
  levels.forEach((lv) => {
    // レベル識別子を文字列化します
    const lvKey = String(lv || "default");
    // option要素を生成します
    const opt = document.createElement("option");
    // 識別子を値として設定します
    opt.value = lvKey;
    // 表示ラベルを設定します
    opt.textContent = THINKING_LEVEL_LABELS[lvKey] || lvKey;
    // セレクトへ追加します
    thinkingEl.appendChild(opt);
  });

  // 優先指定の思考レベルが有効であれば設定し、無効時はモデル既定を採用します
  const hasPreferredThinking = preferredThinking && levels.includes(String(preferredThinking));
  // モデル既定思考レベルを取得します
  const modelDefaultThinking = String(matchedModel.default_thinking_level || levels[0]);
  // 適用思考レベルを決定します
  const resolvedThinking = hasPreferredThinking
    ? String(preferredThinking)
    : (levels.includes(modelDefaultThinking) ? modelDefaultThinking : String(levels[0]));
  // 思考レベルselectの値を反映します
  thinkingEl.value = resolvedThinking;
  // 選択肢が1件以下の場合は固定表示として無効化します
  thinkingEl.disabled = levels.length <= 1;
}

// @spec FN-AUT-160 INT-AUT-160 buildProviderOptionsHtml
// カタログ辞書からプロバイダ選択用option HTML文字列を動的生成する共通ヘルパー関数です
function buildProviderOptionsHtml(selectedProvider, includeInheritOption = false, inheritLabel = "(既定を継承)") {
  // カタログ辞書を取得します
  const catalog = appState.providerCatalog || {};
  // カタログ登録キー一覧を取得し、未取得時は標準8種をフォールバック候補とします
  const keys =
    Object.keys(catalog).length > 0
      ? Object.keys(catalog)
      : ["antigravity", "hermes", "pi", "llama-server", "claude-code", "github-copilot", "local-llm", "custom"];
  // 選択中プロバイダが非空かつキー一覧に存在しない場合は末尾に補完します
  const selKey = String(selectedProvider || "").trim();
  // 補完済みキー配列を生成します
  const finalKeys = selKey && !keys.includes(selKey) ? [...keys, selKey] : keys;
  // HTML片の配列を初期化します
  const opts = [];
  // 継承選択肢が有効な場合は先頭へ追加します
  if (includeInheritOption) {
    // 空値オプションを追加します
    opts.push(`<option value="" ${selKey === "" ? "selected" : ""}>${escapeHtml(inheritLabel)}</option>`);
  }
  // 各プロバイダキーのoptionを生成します
  finalKeys.forEach((pKey) => {
    // カタログの表示名を取得します
    const dispName = (catalog[pKey] && catalog[pKey].display_name) || pKey;
    // 選択状態属性を判定します
    const isSel = selKey === pKey ? "selected" : "";
    // option HTMLを追加します
    opts.push(`<option value="${escapeHtml(pKey)}" ${isSel}>${escapeHtml(dispName)}</option>`);
  });
  // HTML文字列として結合返却します
  return opts.join("");
}

// 9工程表示ラベル定義マップです
const WORKFLOW_STAGE_LABELS = {
  "A-Plan": "A-Plan (PBI起票)",
  "A-Review": "A-Review (PBI独立レビュー)",
  "B1-Req": "B1-Req (要件・総合テスト)",
  "B2-Arch": "B2-Arch (基本設計・結合テスト)",
  "B3-Detail": "B3-Detail (詳細設計・単体テスト)",
  "B4-Impl": "B4-Impl (実装)",
  "B5-Test": "B5-Test (テスト・自己デバッグ)",
  "B6-RTM": "B6-RTM (RTM・整合検証)",
  "B-Review": "B-Review (最終独立レビュー)",
};

// @spec FN-AUT-161 INT-AUT-161 getFallbackRecommendedHybridPreset
// 推奨ハイブリッドプリセット（HC-55-02 案A準拠）のフォールバック定義を返す補助関数です
function getFallbackRecommendedHybridPreset() {
  // バックエンドから取得済みであればそれを複製返却します
  if (appState.recommendedHybridPreset && Object.keys(appState.recommendedHybridPreset).length > 0) {
    // ディープコピーして返却します
    return JSON.parse(JSON.stringify(appState.recommendedHybridPreset));
  }
  // フォールバック用の推奨ハイブリッドプリセット定義を返却します
  return {
    "A-Plan": { agent_provider: "antigravity", model_name: "gemini-4-neon", thinking_level: "medium" },
    "A-Review": { agent_provider: "hermes", model_name: "ternary-bonsai-2.5-27b", thinking_level: "default" },
    "B1-Req": { agent_provider: "antigravity", model_name: "gemini-4-neon", thinking_level: "high" },
    "B2-Arch": { agent_provider: "antigravity", model_name: "gemini-4-neon", thinking_level: "high" },
    "B3-Detail": {
      agent_provider: "hermes",
      model_name: "ternary-bonsai-2.5-27b",
      thinking_level: "default",
      execution_options: { context_window_tokens: 65536 },
    },
    "B4-Impl": {
      agent_provider: "hermes",
      model_name: "ternary-bonsai-2.5-27b",
      thinking_level: "default",
      execution_options: { require_docker_isolation: true },
    },
    "B5-Test": {
      agent_provider: "hermes",
      model_name: "ternary-bonsai-2.5-27b",
      thinking_level: "default",
      execution_options: {
        require_docker_isolation: true,
        escalation_agent_provider: "antigravity",
        escalation_model_name: "gemini-4-neon",
        escalation_thinking_level: "medium",
        escalation_retry_threshold: 3,
      },
    },
    "B6-RTM": { agent_provider: "hermes", model_name: "ternary-bonsai-2.5-27b", thinking_level: "default" },
    "B-Review": { agent_provider: "hermes", model_name: "ternary-bonsai-2.5-27b", thinking_level: "default" },
  };
}

// @spec FN-AUT-121 INT-AUT-121 populateDaemonModelAndThinkingSelectors
// SCR-012 のモデル選択肢および思考レベル選択肢をプロバイダカタログから連動生成する互換残置関数です（PBI-063でSCR-012重複入力は廃止されたため要素不在時は安全終了します）
function populateDaemonModelAndThinkingSelectors(provider, preferredModel, preferredThinking) {
  // プロバイダ選択要素を取得します
  const providerSelect = document.getElementById("daemon-opt-provider");
  // モデル選択要素を取得します
  const modelSelect = document.getElementById("daemon-opt-model");
  // 思考レベル選択要素を取得します
  const thinkingSelect = document.getElementById("daemon-opt-thinking");
  // 対象要素がDOMに存在しない場合は処理を終了します
  if (!modelSelect || !thinkingSelect) {
    // 早期リターンします
    return;
  }
  // カタログが読み込まれている場合は起動プロバイダ一覧も動的同期します
  if (providerSelect && appState.providerCatalog && Object.keys(appState.providerCatalog).length > 0) {
    // 現在の選択値を維持してoptionHTMLを更新します
    providerSelect.innerHTML = buildProviderOptionsHtml(provider || providerSelect.value, false);
  }
  // 共通ヘルパーへ委譲してモデル・思考レベル選択肢を同期します
  _syncModelAndThinkingElements(provider, modelSelect, thinkingSelect, preferredModel, preferredThinking, false);
}

// @spec FN-AUT-122 INT-AUT-122 syncRepoCardModelAndThinkingSelects
// SCR-011-C02 の個別リポジトリ設定カード内のモデル・思考レベルセレクトを同期更新する関数です
function syncRepoCardModelAndThinkingSelects(cardEl, preferredModel, preferredThinking) {
  // カード要素が存在しない場合は終了します
  if (!cardEl) {
    // 早期リターンします
    return;
  }
  // カード内のプロバイダselectを取得します
  const providerEl = cardEl.querySelector(".cfg-repo-provider");
  // カード内のモデルselectを取得します
  const modelEl = cardEl.querySelector(".cfg-repo-model");
  // カード内の思考レベルselectを取得します
  const thinkingEl = cardEl.querySelector(".cfg-repo-thinking");
  // いずれかの要素が欠けている場合は処理を終了します
  if (!providerEl || !modelEl || !thinkingEl) {
    // 早期リターンします
    return;
  }
  // 共通ヘルパーへ委譲してモデル・思考レベル選択肢を同期します
  _syncModelAndThinkingElements(
    String(providerEl.value || "antigravity"),
    modelEl,
    thinkingEl,
    preferredModel,
    preferredThinking,
    false
  );
}

// @spec FN-AUT-157 INT-AUT-157 renderRepoStageAgentsSection
// SCR-011-C02 カード内の9工程別エージェント設定パネルを描画・同期し推奨プリセット適用イベントを接続する関数です
function renderRepoStageAgentsSection(cardEl, stageAgentsMap) {
  // コンテナ要素を取得します
  const hostEl = cardEl ? cardEl.querySelector(".stage-agents-container") : null;
  // コンテナが存在しない場合は終了します
  if (!hostEl) {
    // 早期リターンします
    return;
  }
  // 標準9工程キー配列を取得します
  const stages = Array.isArray(appState.standardWorkflowStages) && appState.standardWorkflowStages.length > 0
    ? appState.standardWorkflowStages
    : ["A-Plan", "A-Review", "B1-Req", "B2-Arch", "B3-Detail", "B4-Impl", "B5-Test", "B6-RTM", "B-Review"];
  // 入力マップを正規化します
  const safeMap = stageAgentsMap && typeof stageAgentsMap === "object" ? stageAgentsMap : {};
  // 上書き件数を算出します
  const overrideCount = Object.keys(safeMap).length;
  // 各工程行HTMLを生成します
  const rowsHtml = stages
    .map((stageKey) => {
      // 当該工程の設定エントリを取得します
      const cfgItem = safeMap[stageKey] && typeof safeMap[stageKey] === "object" ? safeMap[stageKey] : {};
      // 実行オプションを取得します
      const execOpts = cfgItem.execution_options && typeof cfgItem.execution_options === "object" ? cfgItem.execution_options : {};
      // プロバイダ識別子を取得します
      const provVal = String(cfgItem.agent_provider || "");
      // エスカレーション先プロバイダを取得します
      const escProvVal = String(execOpts.escalation_agent_provider || "");
      // コンテキスト枠値を取得します
      const ctxVal = execOpts.context_window_tokens !== undefined && execOpts.context_window_tokens !== null ? String(execOpts.context_window_tokens) : "";
      // リトライ閾値を取得します
      const thrVal = execOpts.escalation_retry_threshold !== undefined && execOpts.escalation_retry_threshold !== null ? String(execOpts.escalation_retry_threshold) : "";
      // 接続先URL値を取得します
      const epVal = String(execOpts.endpoint_url || "");
      // Docker隔離チェック状態を取得します
      const dockerChecked = Boolean(execOpts.require_docker_isolation);
      // 工程行HTMLを返却します
      return `
        <div class="stage-agent-row" data-stage-key="${escapeHtml(stageKey)}">
          <div class="stage-agent-main">
            <span class="stage-agent-label">${escapeHtml(WORKFLOW_STAGE_LABELS[stageKey] || stageKey)}</span>
            <select class="glass-select cfg-stage-provider" aria-label="${escapeHtml(stageKey)} プロバイダ">
              ${buildProviderOptionsHtml(provVal, true, "(リポジトリ既定を継承)")}
            </select>
            <select class="glass-select cfg-stage-model" aria-label="${escapeHtml(stageKey)} モデル"></select>
            <select class="glass-select cfg-stage-thinking" aria-label="${escapeHtml(stageKey)} 思考レベル"></select>
          </div>
          <div class="stage-agent-options">
            <input type="text" class="glass-input cfg-stage-endpoint-url" value="${escapeHtml(epVal)}" placeholder="endpoint_url (例: http://127.0.0.1:8080/v1)" title="HTTP実行時接続先URL上書き" />
            <input type="number" class="glass-input cfg-stage-ctx-tokens" min="1024" max="2097152" value="${escapeHtml(ctxVal)}" placeholder="context上限" title="context_window_tokens (1024〜2097152)" />
            <label class="check-row stage-docker-check">
              <input type="checkbox" class="cfg-stage-docker-iso" ${dockerChecked ? "checked" : ""} />
              <span>Docker隔離</span>
            </label>
            <select class="glass-select cfg-stage-esc-provider" title="エスカレーション先プロバイダ">
              ${buildProviderOptionsHtml(escProvVal, true, "(エスカレーションなし)")}
            </select>
            <select class="glass-select cfg-stage-esc-model" title="エスカレーション先モデル"></select>
            <select class="glass-select cfg-stage-esc-thinking" title="エスカレーション先思考レベル"></select>
            <input type="number" class="glass-input cfg-stage-esc-threshold" min="1" max="10" value="${escapeHtml(thrVal)}" placeholder="閾値(1-10)" title="escalation_retry_threshold (1〜10)" />
          </div>
        </div>
      `;
    })
    .join("");

  // 折りたたみコンテナ全体を描画します
  hostEl.innerHTML = `
    <details class="stage-agents-details" ${overrideCount > 0 ? "open" : ""}>
      <summary class="stage-agents-summary">
        <span>工程別AIエージェント割り当て (Stage A・Stage B 9工程: 上書き ${overrideCount}件)</span>
        <span class="stage-agents-actions">
          <button type="button" class="secondary-glass-btn btn-apply-hybrid-preset">推奨ハイブリッドプリセット適用</button>
          <button type="button" class="secondary-glass-btn btn-reset-stage-agents">すべて既定へ戻す</button>
        </span>
      </summary>
      <div class="stage-agents-grid">${rowsHtml}</div>
    </details>
  `;

  // 各工程行のセレクト候補初期化と連動イベント登録を行います
  const rowEls = Array.from(hostEl.querySelectorAll(".stage-agent-row"));
  // 全行を順番に初期化します
  rowEls.forEach((rowEl) => {
    // 対象工程キーを取得します
    const stageKey = rowEl.getAttribute("data-stage-key") || "";
    // 初期設定エントリを取得します
    const cfgItem = safeMap[stageKey] && typeof safeMap[stageKey] === "object" ? safeMap[stageKey] : {};
    // 初期オプションを取得します
    const execOpts = cfgItem.execution_options && typeof cfgItem.execution_options === "object" ? cfgItem.execution_options : {};
    // 工程プロバイダ・モデル・思考レベル要素を取得します
    const provSel = rowEl.querySelector(".cfg-stage-provider");
    // 工程モデルselectを取得します
    const modelSel = rowEl.querySelector(".cfg-stage-model");
    // 工程思考レベルselectを取得します
    const thinkSel = rowEl.querySelector(".cfg-stage-thinking");
    // エスカレーション先プロバイダ・モデル・思考レベル要素を取得します
    const escProvSel = rowEl.querySelector(".cfg-stage-esc-provider");
    // エスカレーション先モデルselectを取得します
    const escModelSel = rowEl.querySelector(".cfg-stage-esc-model");
    // エスカレーション先思考レベルselectを取得します
    const escThinkSel = rowEl.querySelector(".cfg-stage-esc-thinking");

    // 工程モデル・思考レベル初期値を反映します
    _syncModelAndThinkingElements(
      provSel ? provSel.value : "",
      modelSel,
      thinkSel,
      cfgItem.model_name,
      cfgItem.thinking_level,
      true
    );
    // エスカレーション先モデル・思考レベル初期値を反映します
    _syncModelAndThinkingElements(
      escProvSel ? escProvSel.value : "",
      escModelSel,
      escThinkSel,
      execOpts.escalation_model_name,
      execOpts.escalation_thinking_level,
      true
    );

    // 工程プロバイダ変更時にモデル・思考レベルを再同期します
    if (provSel) {
      // 変更イベントを登録します
      provSel.addEventListener("change", () => {
        // モデル・思考レベルを新プロバイダ既定へ切り替えます
        _syncModelAndThinkingElements(provSel.value, modelSel, thinkSel, undefined, undefined, true);
      });
    }
    // 工程モデル変更時に思考レベル候補を再同期します
    if (modelSel) {
      // 変更イベントを登録します
      modelSel.addEventListener("change", () => {
        // 選択モデルに対応する思考レベルへ更新します
        _syncModelAndThinkingElements(
          provSel ? provSel.value : "",
          modelSel,
          thinkSel,
          modelSel.value,
          thinkSel ? thinkSel.value : undefined,
          true
        );
      });
    }
    // エスカレーション先プロバイダ変更時にエスカレーションモデル・思考レベルを再同期します
    if (escProvSel) {
      // 変更イベントを登録します
      escProvSel.addEventListener("change", () => {
        // 新プロバイダ既定へ切り替えます
        _syncModelAndThinkingElements(escProvSel.value, escModelSel, escThinkSel, undefined, undefined, true);
      });
    }
    // エスカレーション先モデル変更時に思考レベル候補を再同期します
    if (escModelSel) {
      // 変更イベントを登録します
      escModelSel.addEventListener("change", () => {
        // 選択モデルに対応する思考レベルへ更新します
        _syncModelAndThinkingElements(
          escProvSel ? escProvSel.value : "",
          escModelSel,
          escThinkSel,
          escModelSel.value,
          escThinkSel ? escThinkSel.value : undefined,
          true
        );
      });
    }
  });

  // 推奨ハイブリッドプリセット適用ボタンを接続します
  const presetBtn = hostEl.querySelector(".btn-apply-hybrid-preset");
  // ボタンが存在する場合にクリックイベントを登録します
  if (presetBtn) {
    // クリック時に推奨ハイブリッドプリセットをこのカードへ反映します
    presetBtn.addEventListener("click", (evt) => {
      // summary の開閉トグル伝播を止めます
      evt.preventDefault();
      // 親イベント伝播を停止します
      evt.stopPropagation();
      // 推奨ハイブリッドプリセットを取得して再描画します
      renderRepoStageAgentsSection(cardEl, getFallbackRecommendedHybridPreset());
      // 詳細パネルを明示的に開きます
      const det = hostEl.querySelector(".stage-agents-details");
      // 要素が存在すれば開きます
      if (det) {
        // open属性を設定します
        det.open = true;
      }
    });
  }

  // リセットボタンを接続します
  const resetBtn = hostEl.querySelector(".btn-reset-stage-agents");
  // ボタンが存在する場合にクリックイベントを登録します
  if (resetBtn) {
    // クリック時にすべての工程上書きをクリアして既定継承へ戻します
    resetBtn.addEventListener("click", (evt) => {
      // summary の開閉トグル伝播を止めます
      evt.preventDefault();
      // 親イベント伝播を停止します
      evt.stopPropagation();
      // 空マップで工程セクションを再描画します
      renderRepoStageAgentsSection(cardEl, {});
    });
  }
}

// @spec FN-AUT-079 INT-AUT-079 loadAndRenderSettingsDrawer
// SCR-011 運用設定ドロワーを取得・描画する関数です
async function loadAndRenderSettingsDrawer() {
  // 設定APIから現在設定を取得します
  const cfg = await apiFetchJson("/api/v1/config");
  // 設定データを保持します
  appState.configData = cfg;
  // カタログ辞書が返却されていればクライアント状態へ同期します
  if (cfg && cfg.agent_providers_catalog && typeof cfg.agent_providers_catalog === "object") {
    // プロバイダ別モデル・思考レベルカタログを更新します
    appState.providerCatalog = cfg.agent_providers_catalog;
  }
  // 標準9工程キー配列が返却されていれば同期します
  if (cfg && Array.isArray(cfg.standard_workflow_stages) && cfg.standard_workflow_stages.length > 0) {
    // 標準工程一覧を更新します
    appState.standardWorkflowStages = cfg.standard_workflow_stages;
  }
  // 推奨ハイブリッドプリセットが返却されていれば同期します
  if (cfg && cfg.recommended_hybrid_preset && typeof cfg.recommended_hybrid_preset === "object") {
    // プリセット辞書を更新します
    appState.recommendedHybridPreset = cfg.recommended_hybrid_preset;
  }
  // デーモン全体運用ポリシー（ブランチ戦略・ポーリング間隔）を取得します
  const daemonCfg = (cfg && cfg.daemon) || {};
  // ブランチ戦略セレクト要素を取得します
  const strategySel = document.getElementById("cfg-branch-strategy");
  // 要素が存在する場合のみ保存済みブランチ戦略を反映します
  if (strategySel) {
    // ブランチ戦略を設定します（既定: local_stacked）
    strategySel.value = String(daemonCfg.branch_strategy || "local_stacked");
  }
  // ポーリング間隔入力要素を取得します
  const pollInput = document.getElementById("cfg-poll-interval");
  // 要素が存在する場合のみ保存済みポーリング間隔を反映します
  if (pollInput) {
    // ポーリング間隔秒数を設定します
    pollInput.value = String(daemonCfg.poll_interval_seconds !== undefined ? daemonCfg.poll_interval_seconds : 30);
  }
  // リポジトリ設定カード一覧を描画します
  renderRepoSettingsList(cfg.repositories || []);
  // ブランチ戦略・合算上限のUI制約を同期適用します
  syncConcurrencyPolicyConstraints();

  // 日報・週報スケジュールとアカウント検証表示を更新します
  const dailyArr = (cfg.daily_report && cfg.daily_report.schedules_jst) || ["07:30", "11:50", "18:00"];
  // 日報ラベルを設定します
  document.getElementById("cfg-daily-schedule").textContent = `${dailyArr.join(" / ")} JST`;
  // 週報ラベルを設定します
  const wk = cfg.weekly_report || {};
  // 週報曜日と時刻を表示します
  document.getElementById("cfg-weekly-schedule").textContent = `${wk.day_of_week || "WED"} ${wk.time_jst || "16:00"} JST`;
  // アカウント検証ゲート表示を更新します
  const idGate = cfg.identity_gate || {};
  // アカウント名を表示します
  document.getElementById("cfg-identity-gate").innerHTML = `<span class="led-dot" aria-hidden="true"></span>${escapeHtml(idGate.expected_github_login || "N-Y-Public")}`;

  // 環境監視チェックボックスを反映します
  const sbx = cfg.sandbox_monitor || {};
  // Docker隔離強制チェックを反映します
  document.getElementById("cfg-require-docker").checked = Boolean(sbx.require_docker_isolation);
  // ホスト許可チェックを反映します
  document.getElementById("cfg-allow-host-local").checked = Boolean(sbx.allow_host_local_mode);
  // 自動隔離チェックを反映します
  document.getElementById("cfg-auto-quarantine").checked = Boolean(sbx.auto_quarantine_on_escape);

  // バインド情報を更新します
  const gCfg = cfg.gui_server || {};
  // ホスト・ポート・トークン有効化状態を表示します（欠損時は旧固定値を誤表示しない）
  document.getElementById("cfg-server-bind-info").textContent =
    `Bind: ${gCfg.host || "-"}:${gCfg.port || "-"} · Origin検証: 有効 · 認証トークン環境設定: ${gCfg.token_configured ? "有効" : "任意未設定"}`;
  // 保存フィードバックをクリアします
  document.getElementById("cfg-save-feedback").textContent = "";
}

// @spec FN-AUT-178 INT-AUT-178 syncConcurrencyPolicyConstraints
// SCR-011のブランチ戦略と有効リポジトリ合算並行上限（1〜10）に応じてカード入力制約と表示バッジを同期する補助関数です
function syncConcurrencyPolicyConstraints() {
  // ブランチ戦略セレクト要素を取得します
  const strategySel = document.getElementById("cfg-branch-strategy");
  // 現在のブランチ戦略文字列を確定します
  const strategy = strategySel ? String(strategySel.value || "local_stacked") : "local_stacked";
  // 合計並行数バッジ要素を取得します
  const badgeEl = document.getElementById("cfg-total-concurrency-badge");
  // 戦略説明ノート要素を取得します
  const noteEl = document.getElementById("cfg-branch-strategy-note");
  // 全リポジトリカード要素を取得します
  const cards = Array.from(document.querySelectorAll(".repo-setting-card"));
  // 有効リポジトリ合算並行数を初期化します
  let totalEnabledConc = 0;

  // 各カードへ戦略別の最大値・ロック状態および合算計算を適用します
  cards.forEach((card) => {
    // 並行上限入力要素を取得します
    const concEl = card.querySelector(".cfg-repo-conc");
    // 有効フラグチェックボックス要素を取得します
    const enabledEl = card.querySelector(".cfg-repo-enabled");
    // 並行入力要素が存在しない場合はスキップします
    if (!concEl) {
      // 次のカードへ進みます
      return;
    }
    // 当該リポジトリが有効かどうかを判定します
    const isEnabled = enabledEl ? Boolean(enabledEl.checked) : true;
    // ローカルスタック戦略かつ有効リポジトリの場合は各リポジトリ1件固定とします
    if (strategy === "local_stacked" && isEnabled) {
      // 最大値属性を1へ制限します
      concEl.max = "1";
      // 値を1へ固定します
      concEl.value = "1";
      // 編集不可状態へ切り替えます
      concEl.disabled = true;
      // ロック理由をツールチップで案内します
      concEl.title = "local_stacked 有効時は連番・RTM衝突防止のため 1 固定です";
    } else {
      // 無効リポジトリ時は 1〜10 編集を許可します
      concEl.max = "10";
      // 入力制限を解除します
      concEl.disabled = false;
      // 範囲説明ツールチップを設定します
      concEl.title = "最大並行Issue数 (1〜10、全有効リポジトリ合計最大10)";
    }
    // 有効リポジトリのみ合算並行数へ加算します
    if (isEnabled) {
      // 入力数値を整数として取得します
      const val = Number(concEl.value || "1");
      // 有効な正数の場合のみ合算します
      if (Number.isFinite(val) && val > 0) {
        // 合算カウンターへ加算します
        totalEnabledConc += Math.trunc(val);
      }
    }
  });

  // 合算並行数バッジがDOMに存在する場合は表示を更新します
  if (badgeEl) {
    // 合算値とPC保護上限10を表示します
    badgeEl.textContent = `有効合計並行数: ${totalEnabledConc} / 10`;
    // 上限超過時はエラー警告スタイルを付与します
    badgeEl.className = totalEnabledConc > 10 ? "micro-pill mono-num is-error" : "micro-pill mono-num";
  }
  // 説明ノート要素が存在する場合は状況別メッセージを更新します
  if (noteEl) {
    // 合算上限超過時は即時修正を促します
    if (totalEnabledConc > 10) {
      // 上限超過警告を表示します
      noteEl.textContent = `警告: 全有効リポジトリの並行数合計 (${totalEnabledConc}) が PC 物理リソース保護上限 10 を超過しています。保存前に 10 以下へ調整してください。`;
    } else {
      // ローカルスタック時の仕様を案内します（PBI-094: local_stacked固定）
      noteEl.textContent = "local_stacked 有効時は各有効リポジトリ内で同時処理できるのは 1 Issue までです（異なる有効リポジトリ間は合算最大 10 まで並行可能）。";
    }
  }
}

// @spec FN-AUT-080 INT-AUT-080 renderRepoSettingsList
// SCR-011-C02 のリポジトリ設定カード群を描画する関数です
function renderRepoSettingsList(repos) {
  // リストコンテナ要素を取得します
  const container = document.getElementById("scr-011-c02");
  // 各リポジトリの編集カードを構築します
  container.innerHTML = repos
    .map(
      (repo, idx) => `
      <div class="repo-setting-card" data-repo-idx="${idx}">
        <input type="text" class="glass-input cfg-repo-id" value="${escapeHtml(repo.repo_id)}" placeholder="owner/repo" />
        <input type="number" class="glass-input cfg-repo-conc" min="1" max="10" value="${escapeHtml(repo.max_concurrent_issues)}" title="最大並行Issue数 (1〜10)" />
        <select class="glass-select cfg-repo-provider" aria-label="CLIエージェントプロバイダ">
          ${buildProviderOptionsHtml(repo.active_agent_provider || "antigravity", false)}
        </select>
        <select class="glass-select cfg-repo-model" aria-label="AIモデル"></select>
        <select class="glass-select cfg-repo-thinking" aria-label="思考レベル"></select>
        <select class="glass-select cfg-repo-env">
          <option value="local-vm" ${repo.env_policy === "local-vm" ? "selected" : ""}>local-vm</option>
          <option value="local" ${repo.env_policy === "local" ? "selected" : ""}>local</option>
          <option value="cloud" ${repo.env_policy === "cloud" ? "selected" : ""}>cloud</option>
        </select>
        <label class="check-row">
          <input type="checkbox" class="cfg-repo-enabled" ${repo.enabled ? "checked" : ""} />
          <span>有効</span>
        </label>
        <div class="stage-agents-container"></div>
      </div>
    `
    )
    .join("");

  // 描画された各カードに対してモデル・思考レベル選択肢を初期化し変更イベントを登録します
  const cards = Array.from(container.querySelectorAll(".repo-setting-card"));
  // 各カードを順番に初期化します
  cards.forEach((card, idx) => {
    // 元のリポジトリ設定オブジェクトを取得します
    const repoItem = repos[idx] || {};
    // モデルおよび思考レベルセレクトへカタログ候補を反映します
    syncRepoCardModelAndThinkingSelects(card, repoItem.model_name, repoItem.thinking_level);
    // 工程別エージェント設定パネルを描画・同期します
    renderRepoStageAgentsSection(card, repoItem.stage_agents || {});
    // プロバイダ変更時にモデル・思考レベルを既定値へ連動更新します
    const providerSel = card.querySelector(".cfg-repo-provider");
    // モデル変更時に思考レベル候補を再計算します
    const modelSel = card.querySelector(".cfg-repo-model");
    // 思考レベルselectを取得します
    const thinkingSel = card.querySelector(".cfg-repo-thinking");
    // 並行数入力要素を取得します
    const concEl = card.querySelector(".cfg-repo-conc");
    // 有効チェックボックス要素を取得します
    const enabledEl = card.querySelector(".cfg-repo-enabled");
    // プロバイダ要素が存在する場合はchangeリスナーを登録します
    if (providerSel) {
      // プロバイダ変更時の連動ハンドラです
      providerSel.addEventListener("change", () => {
        // 新しいプロバイダの既定モデル・思考レベルへ切り替えます
        syncRepoCardModelAndThinkingSelects(card, undefined, undefined);
      });
    }
    // モデル要素が存在する場合はchangeリスナーを登録します
    if (modelSel) {
      // モデル変更時の連動ハンドラです
      modelSel.addEventListener("change", () => {
        // 選択モデルに合わせて思考レベル候補を更新します
        syncRepoCardModelAndThinkingSelects(card, modelSel.value, thinkingSel ? thinkingSel.value : undefined);
      });
    }
    // 並行数入力値変更時に合計値と戦略制約を再計算します
    if (concEl) {
      // 並行数入力変更ハンドラを登録します
      concEl.addEventListener("input", () => {
        // 合算ゲージと戦略制約を即時再評価します
        syncConcurrencyPolicyConstraints();
      });
    }
    // 有効フラグ切替時に戦略制約と合算値を再計算します
    if (enabledEl) {
      // 有効状態変更ハンドラを登録します
      enabledEl.addEventListener("change", () => {
        // 合算ゲージと戦略制約を即時再評価します
        syncConcurrencyPolicyConstraints();
      });
    }
  });
  // カード描画直後に現在のブランチ戦略制約と合算バッジを反映します
  syncConcurrencyPolicyConstraints();
}

// @spec FN-AUT-081 INT-AUT-081 openDrawer
// 指定IDのスライドオーバードロワーを開く共通制御関数です
async function openDrawer(drawerId) {
  // 既に開いているドロワーがあれば閉じます
  closeAllDrawers();
  // 背景暗転オーバーレイを表示します
  document.getElementById("drawer-backdrop").hidden = false;
  // 対象ドロワー要素を取得して表示します
  const targetEl = document.getElementById(drawerId);
  // 要素が存在する場合
  if (targetEl) {
    // 非表示属性を解除します
    targetEl.hidden = false;
    // アクティブドロワーIDを更新します
    appState.activeDrawerId = drawerId;
  }
  // ドロワーごとの最新データ読み込みを実行します
  if (drawerId === "scr-009") {
    // レポート一覧と本文を読み込みます
    await loadAndRenderReportsDrawer();
  } else if (drawerId === "scr-010") {
    // 実行環境詳細を読み込みます
    await loadAndRenderEnvironmentsDrawer();
  } else if (drawerId === "scr-011") {
    // 運用設定を読み込みます
    await loadAndRenderSettingsDrawer();
  } else if (drawerId === "scr-012") {
    // デーモン起動前プリフライト診断と制御パネルを読み込みます
    await loadAndRenderDaemonDrawer();
  } else if (drawerId === "scr-013") {
    // 生データ監視・真実性検証スナップショットを読み込みます
    await loadAndRenderRawTelemetry();
  }
}

// @spec FN-AUT-082 INT-AUT-082 closeAllDrawers
// 開いている全ドロワーを閉じてSCR-008へ戻る関数です
function closeAllDrawers() {
  // 生データドロワーのバックグラウンド自動更新タイマーを確実に停止します
  stopRawTelemetryAutoRefresh();
  // 背景オーバーレイを隠します
  document.getElementById("drawer-backdrop").hidden = true;
  // すべてのドロワー要素を非表示にします
  document.querySelectorAll(".glass-drawer").forEach((el) => {
    // hidden属性を付与します
    el.hidden = true;
  });
  // アクティブドロワーIDをクリアします
  appState.activeDrawerId = null;
}

// @spec FN-AUT-083 INT-AUT-083 refreshOverview
// オーバービューAPIから最新スナップショットを取得して画面更新する関数です
async function refreshOverview() {
  // リポジトリフィルタクエリを組み立てます
  const repoParam = encodeURIComponent(appState.selectedRepoId || "ALL");
  // スナップショットを取得して描画します
  const snapshot = await apiFetchJson(`/api/v1/overview?repo=${repoParam}`);
  // コックピットを再描画します
  renderDashboardOverview(snapshot);
}

// @spec FN-AUT-084 INT-AUT-084 connectSseStream
// fetchストリーミング(/api/v1/events)接続をBearer認証ヘッダ付きで確立し、切断時はポーリングへ縮退する関数です
function connectSseStream() {
  // 既存SSE接続があれば中断します
  if (appState.sseAbortController) {
    // 既存ストリームを中断します
    appState.sseAbortController.abort();
    // 参照をクリアします
    appState.sseAbortController = null;
  }
  // フォールバックタイマーがあれば停止します
  if (appState.fallbackTimerId) {
    // タイマーを解除します
    clearInterval(appState.fallbackTimerId);
    appState.fallbackTimerId = null;
  }
  // クエリパラメータを組み立てます（トークンはクエリ文字列へ含めません）
  const repoParam = encodeURIComponent(appState.selectedRepoId || "ALL");
  // 中断用コントローラを生成します（未対応環境ではnullで縮退します）
  const controller = typeof AbortController === "function" ? new AbortController() : null;
  // 状態へ保持します
  appState.sseAbortController = controller;
  // セッションストレージのBearerトークンを共通ヘルパー（autonomous_gui_token）で取得します
  const bearerToken = getStoredGuiToken();
  // Authorizationヘッダ辞書を組み立てます
  const reqHeaders = bearerToken ? { Authorization: `Bearer ${bearerToken}` } : {};
  // @spec FN-AUT-084 INT-AUT-084 startPollingFallback
  // 切断時フォールバック起動ヘルパーです
  const startPollingFallback = () => {
    // ステータス表示を同期待機へ変更します
    const statusEl = document.getElementById("sse-status-text");
    if (statusEl) {
      statusEl.textContent = "再接続中";
    }
    // ポーリングが未起動であれば5秒間隔で縮退取得を開始します
    if (!appState.fallbackTimerId) {
      // フォールバックポーリングを開始します
      appState.fallbackTimerId = setInterval(() => {
        // オーバービュー再取得を試行します
        refreshOverview().catch(() => {});
      }, 5000);
    }
  };
  // fetch非対応環境ではポーリングへ縮退します
  if (typeof fetch !== "function") {
    // フォールバック起動です
    startPollingFallback();
    // 早期終了です
    return;
  }
  // fetchオプション辞書を組み立てます
  const fetchOpts = controller ? { headers: reqHeaders, signal: controller.signal } : { headers: reqHeaders };
  // fetchストリーミングでSSEエンドポイントへ接続します
  fetch(`/api/v1/events?repo=${repoParam}`, fetchOpts)
    .then(async (resp) => {
      // 非200応答時はポーリングへ縮退します
      if (!resp.ok || !resp.body) {
        throw new Error(`SSE HTTP ${resp.status}`);
      }
      // レスポンスストリームリーダーを取得します
      const reader = resp.body.getReader();
      // UTF-8デコーダーを生成します
      const decoder = new TextDecoder("utf-8");
      // 受信バッファを初期化します
      let buffer = "";
      // ストリーム終端まで継続読込します
      while (true) {
        // 次チャンクを読み込みます
        const { value, done } = await reader.read();
        // 終端到達時はポーリング縮退に切り替えます
        if (done) {
          startPollingFallback();
          break;
        }
        // チャンク文字列をデコードして連結します
        buffer += decoder.decode(value, { stream: true });
        // SSEイベント区切り（空行）で分割します
        const blocks = buffer.split("\n\n");
        // 未完了の末尾断片を保持します
        buffer = blocks.pop() || "";
        // 各完了イベント塊を処理します
        for (const block of blocks) {
          // snapshotイベントかつdata行を含む場合に描画更新します
          if (block.includes("event: snapshot") && block.includes("data:")) {
            // data行を抽出します
            const dataLine = block.split("\n").find((l) => l.startsWith("data:"));
            // 存在する場合のみJSONパースします
            if (dataLine) {
              // 接続ステータスを稼働中に保ちます
              const statusEl = document.getElementById("sse-status-text");
              if (statusEl) {
                statusEl.textContent = "稼働中";
              }
              try {
                // 受信JSONを解析します
                const snap = JSON.parse(dataLine.slice(5).trim());
                // 画面を更新します
                renderDashboardOverview(snap);
              } catch (_err) {
                // 不正イベントは無視します
              }
            }
          }
        }
      }
    })
    .catch((err) => {
      // 意図的中断以外の切断時のみポーリングへ縮退します
      if (!err || err.name !== "AbortError") {
        startPollingFallback();
      }
    });
}

// @spec FN-AUT-085 INT-AUT-085 initAutonomousOpsGui
// 画面のUIイベントリスナーと初期データロードを登録する初期化関数です
function initAutonomousOpsGui() {
  // JST時計の初回表示と毎秒更新を設定します
  updateJstClock();
  // 1秒周期のタイマーを開始します
  setInterval(updateJstClock, 1000);

  // ヘッダーのリポジトリ切替時に再取得とSSE再接続を行います
  document.getElementById("repo-filter").addEventListener("change", (evt) => {
    // 選択中リポジトリIDを更新します
    appState.selectedRepoId = evt.target.value || "ALL";
    // スナップショット再取得とSSE再接続を実行します
    refreshOverview().catch(() => {});
    connectSseStream();
  });

  // 計器カードからのドロワー起動を登録します
  document.getElementById("btn-open-reports").addEventListener("click", () => {
    // 日報・週報ドロワーを開きます
    openDrawer("scr-009").catch(() => {});
  });
  // 実行環境計器カードのクリックとキーボードEnter起動を登録します
  const envCard = document.getElementById("scr-008-c04");
  // クリック時に環境詳細ドロワーを開きます
  envCard.addEventListener("click", () => openDrawer("scr-010").catch(() => {}));
  // Enterキー押下時も同様に開きます
  envCard.addEventListener("keydown", (evt) => {
    // EnterまたはSpaceキー押下時に開きます
    if (evt.key === "Enter" || evt.key === " ") {
      // デフォルトスクロールを抑止します
      evt.preventDefault();
      // 環境詳細ドロワーを開きます
      openDrawer("scr-010").catch(() => {});
    }
  });
  // 設定ギアボタンで設定ドロワーを開きます
  document.getElementById("btn-open-settings").addEventListener("click", () => {
    // 設定ドロワーを開きます
    openDrawer("scr-011").catch(() => {});
  });
  // ヘッダーのデーモン状態ピルでSCR-012ドロワーを開きます
  const hdrDaemonBtn = document.getElementById("btn-open-daemon-control");
  // ボタンが存在する場合のみイベント登録します
  if (hdrDaemonBtn) {
    // クリック時にデーモン制御ドロワーを開きます
    hdrDaemonBtn.addEventListener("click", () => openDrawer("scr-012").catch(() => {}));
  }
  // 稼働パイプライン計器カードのデーモン制御ボタンでSCR-012ドロワーを開きます
  const pipeDaemonBtn = document.getElementById("btn-pipeline-daemon-control");
  // ボタンが存在する場合のみイベント登録します
  if (pipeDaemonBtn) {
    // クリック時にデーモン制御ドロワーを開きます
    pipeDaemonBtn.addEventListener("click", () => openDrawer("scr-012").catch(() => {}));
  }
  // SCR-012 デーモン開始ボタンへ起動ハンドラを登録します
  const startDaemonBtn = document.getElementById("btn-daemon-start");
  // ボタンが存在する場合のみイベント登録します
  if (startDaemonBtn) {
    // クリック時にデーモン起動処理を実行します
    startDaemonBtn.addEventListener("click", (evt) => handleDaemonStartSubmit(evt).catch(() => {}));
  }
  // SCR-012 デーモン安全終了ボタンへ停止ハンドラを登録します
  const stopDaemonBtn = document.getElementById("btn-daemon-stop");
  // ボタンが存在する場合のみイベント登録します
  if (stopDaemonBtn) {
    // クリック時にグレースフル停止処理を実行します
    stopDaemonBtn.addEventListener("click", () => handleDaemonStopClick(false).catch(() => {}));
  }
  // SCR-012 デーモン強制終了ボタンへ強制停止ハンドラを登録します
  const forceStopBtn = document.getElementById("btn-daemon-force-stop");
  // ボタンが存在する場合のみイベント登録します
  if (forceStopBtn) {
    // クリック時に確認付き強制終了を実行します
    forceStopBtn.addEventListener("click", () => handleDaemonStopClick(true).catch(() => {}));
  }
  // SCR-012-C07 GUIサーバー再起動ボタンへ再起動ハンドラを登録します
  const restartGuiBtn = document.getElementById("btn-gui-server-restart");
  // ボタンが存在する場合のみイベント登録します
  if (restartGuiBtn) {
    // クリック時にGUIサーバー再起動処理を実行します
    restartGuiBtn.addEventListener("click", () => handleGuiServerControlClick("restart").catch(() => {}));
  }
  // SCR-012-C07 GUIサーバー終了ボタンへ停止ハンドラを登録します
  const shutdownGuiBtn = document.getElementById("btn-gui-server-shutdown");
  // ボタンが存在する場合のみイベント登録します
  if (shutdownGuiBtn) {
    // クリック時にGUIサーバー停止処理を実行します
    shutdownGuiBtn.addEventListener("click", () => handleGuiServerControlClick("shutdown").catch(() => {}));
  }
  // SCR-012 ログ更新ボタンで最新ログを再読込します
  const refreshLogsBtn = document.getElementById("btn-daemon-refresh-logs");
  // ボタンが存在する場合のみイベント登録します
  if (refreshLogsBtn) {
    // クリック時にイベント伝播を止めてデーモン状態を再取得します
    refreshLogsBtn.addEventListener("click", (evt) => {
      // summaryの折りたたみトグルを誤作動させないよう伝播を抑止します
      evt.preventDefault();
      // 伝播を停止します
      evt.stopPropagation();
      // ドロワーデータを再取得します
      loadAndRenderDaemonDrawer().catch(() => {});
    });
  }
  // SCR-011 ブランチ戦略切替時に各リポジトリ並行上限ロック状態と合算バッジを即時同期します
  const cfgStrategySel = document.getElementById("cfg-branch-strategy");
  // セレクト要素が存在する場合のみ変更リスナーを登録します
  if (cfgStrategySel) {
    // 戦略変更時の同期ハンドラを登録します
    cfgStrategySel.addEventListener("change", () => {
      // 制約と合算バッジを即時再計算します
      syncConcurrencyPolicyConstraints();
    });
  }
  // SCR-012 正本設定サマリーからSCR-011運用設定ドロワーへ直接遷移するボタンを登録します
  const btnOpenSettingsFromDaemon = document.getElementById("btn-open-settings-from-daemon");
  // ボタンが存在する場合のみクリックイベントを登録します
  if (btnOpenSettingsFromDaemon) {
    // クリック時に唯一の編集画面 SCR-011 を開きます
    btnOpenSettingsFromDaemon.addEventListener("click", () => {
      // SCR-011 運用設定ドロワーを開きます
      openDrawer("scr-011").catch(() => {});
    });
  }

  // ドロワー閉じるボタンおよび背景クリック・Escキーで閉じます
  document.getElementById("drawer-backdrop").addEventListener("click", closeAllDrawers);
  // 各閉じるボタンをバインドします
  document.querySelectorAll("[data-close-drawer]").forEach((btn) => {
    // クリック時に閉じます
    btn.addEventListener("click", closeAllDrawers);
  });
  // Escキー押下時に現在開いているドロワーを閉じます
  document.addEventListener("keydown", (evt) => {
    // Escapeキー押下かつドロワー表示中の場合
    if (evt.key === "Escape" && appState.activeDrawerId) {
      // ドロワーを閉じます
      closeAllDrawers();
    }
  });
  // SCR-008 ヘッダー・SCR-010・SCR-012 からの生データ検証ドロワー起動を登録します
  const btnOpenRaw = document.getElementById("btn-open-raw-telemetry");
  // ヘッダーボタンが存在する場合にクリックイベントを登録します
  if (btnOpenRaw) {
    // クリック時にSCR-013を開きます
    btnOpenRaw.addEventListener("click", () => openRawTelemetryDrawer("commands").catch(() => {}));
  }
  // SCR-010内の生データ導線ボタンを取得します
  const btnOpenRawEnv = document.getElementById("btn-open-raw-from-env");
  // ボタンが存在する場合にクリックイベントを登録します
  if (btnOpenRawEnv) {
    // クリック時にSCR-013のホスト/Docker検証を開きます
    btnOpenRawEnv.addEventListener("click", () => openRawTelemetryDrawer("host").catch(() => {}));
  }
  // SCR-012内の生データ導線ボタンを取得します
  const btnOpenRawDaemon = document.getElementById("btn-open-raw-from-daemon");
  // ボタンが存在する場合にクリックイベントを登録します
  if (btnOpenRawDaemon) {
    // summary開閉を阻害せずSCR-013のコマンドタブを開きます
    btnOpenRawDaemon.addEventListener("click", (evt) => {
      // デフォルト動作を抑止します
      evt.preventDefault();
      // 伝播を停止します
      evt.stopPropagation();
      // SCR-013のコマンドタブを開きます
      openRawTelemetryDrawer("commands").catch(() => {});
    });
  }
  // SCR-013 手動更新ボタンを登録します
  const btnRawRefresh = document.getElementById("btn-raw-refresh");
  // ボタンが存在する場合のみイベント登録します
  if (btnRawRefresh) {
    // クリック時に生データスナップショットを再取得します
    btnRawRefresh.addEventListener("click", () => loadAndRenderRawTelemetry().catch(() => {}));
  }
  // SCR-013 JSONエクスポートボタンを登録します
  const btnRawExport = document.getElementById("btn-raw-export");
  // ボタンが存在する場合のみイベント登録します
  if (btnRawExport) {
    // クリック時にJSONダウンロードを実行します
    btnRawExport.addEventListener("click", () => exportRawTelemetryJson());
  }
  // SCR-013 生ログ初期化ボタンを登録します
  const btnRawReset = document.getElementById("btn-raw-reset");
  // ボタンが存在する場合のみインライン確認バー表示を登録します
  if (btnRawReset) {
    // クリック時にインライン確認バーを開きます
    btnRawReset.addEventListener("click", () => openRawResetConfirmDialog("all"));
  }
  // SCR-013 生ログ初期化キャンセルボタンを登録します
  const btnRawResetCancel = document.getElementById("btn-raw-reset-cancel");
  // ボタンが存在する場合のみ確認バー非表示処理を登録します
  if (btnRawResetCancel) {
    // クリック時に確認バーを閉じます
    btnRawResetCancel.addEventListener("click", () => {
      // 確認バー要素を取得します
      const bar = document.getElementById("raw-reset-confirm-bar");
      // 存在すれば非表示にします
      if (bar) bar.hidden = true;
    });
  }
  // SCR-013 生ログ初期化確定ボタンを登録します
  const btnRawResetConfirm = document.getElementById("btn-raw-reset-confirm");
  // ボタンが存在する場合のみAPI送信処理を登録します
  if (btnRawResetConfirm) {
    // クリック時にconfirmed: true付きで初期化APIを実行します
    btnRawResetConfirm.addEventListener("click", () => submitRawTelemetryReset().catch(() => {}));
  }
  // SCR-013 全幅切替ボタンを登録します
  const btnRawFullscreen = document.getElementById("btn-raw-fullscreen");
  // ボタンが存在する場合のみイベント登録します
  if (btnRawFullscreen) {
    // クリック時にdrawer-fullscreenクラスをトグルします
    btnRawFullscreen.addEventListener("click", () => {
      // SCR-013要素を取得します
      const scr13 = document.getElementById("scr-013");
      // 要素が存在すれば全幅クラスを切り替えます
      if (scr13) {
        // 全幅クラスをトグルします
        scr13.classList.toggle("drawer-fullscreen");
      }
    });
  }
  // SCR-013 自動更新セレクトボックスを登録します
  const rawAutoSelect = document.getElementById("raw-auto-refresh-select");
  // セレクトが存在する場合のみイベント登録します
  if (rawAutoSelect) {
    // 間隔変更時にタイマーを再設定します
    rawAutoSelect.addEventListener("change", (evt) => {
      // 既存タイマーをまず停止します
      stopRawTelemetryAutoRefresh();
      // 選択秒数を数値化します
      const sec = Number(evt.target.value || "0");
      // 1秒以上かつSCR-013表示中の場合のみ定期タイマーを起動します
      if (sec > 0 && appState.activeDrawerId === "scr-013") {
        // 指定秒数周期で再取得を実行します
        appState.rawTelemetryTimerId = window.setInterval(() => {
          // ドロワーが閉じられていれば安全停止します
          if (appState.activeDrawerId !== "scr-013") {
            // タイマーを停止します
            stopRawTelemetryAutoRefresh();
            // 終了します
            return;
          }
          // 最新スナップショットを再取得します
          loadAndRenderRawTelemetry().catch(() => {});
        }, sec * 1000);
      }
    });
  }
  // SCR-013 5領域タブボタン群を登録します
  document.querySelectorAll(".raw-tab-btn").forEach((tabBtn) => {
    // クリック時にタブ切り替えを実行します
    tabBtn.addEventListener("click", () => {
      // data-raw-tab属性値でタブを切り替えます
      switchRawTelemetryTab(tabBtn.getAttribute("data-raw-tab") || "commands");
    });
  });
  // SCR-013 キーワード検索入力変更時の再描画を登録します
  const rawSearchEl = document.getElementById("raw-search-input");
  // 入力要素が存在する場合のみ登録します
  if (rawSearchEl) {
    // 入力ごとに保持中データへ検索フィルタを再適用します
    rawSearchEl.addEventListener("input", () => {
      // スナップショットが存在すれば再描画します
      if (appState.rawTelemetry) {
        // クライアント側フィルタを即時再描画します
        renderRawTelemetryView(appState.rawTelemetry);
      }
    });
  }
  // SCR-013 コンソールチャネル絞込セレクト変更時の再描画を登録します
  const rawChannelEl = document.getElementById("raw-console-channel");
  // セレクトが存在する場合のみ登録します
  if (rawChannelEl) {
    // チャネル変更時に再描画します
    rawChannelEl.addEventListener("change", () => {
      // スナップショットが存在すれば再描画します
      if (appState.rawTelemetry) {
        // フィルタ結果を再描画します
        renderRawTelemetryView(appState.rawTelemetry);
      }
    });
  }
  // SCR-013 コンソールコピーボタンを登録します
  const btnCopyConsole = document.getElementById("btn-raw-copy-console");
  // ボタンが存在する場合のみ登録します
  if (btnCopyConsole) {
    // クリック時にクリップボードへコピーします
    btnCopyConsole.addEventListener("click", () => {
      // コンソール出力テキストを取得します
      const preEl = document.getElementById("raw-console-pre");
      // フィードバック表示要素を取得します
      const fbEl = document.getElementById("raw-fetch-feedback");
      // テキストがありClipboard APIが使える場合にコピーします
      if (preEl && navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        // クリップボードへ書き込みます
        navigator.clipboard.writeText(preEl.textContent || "").then(() => {
          // コピー完了通知を表示します
          if (fbEl) { fbEl.textContent = "コンソール出力をコピーしました"; }
        }).catch(() => {});
      }
    });
  }

  // SCR-009 レポート切替イベントを設定します
  document.getElementById("report-selector").addEventListener("change", (evt) => {
    // 選択中レポートIDを更新します
    appState.selectedReportId = evt.target.value;
    // 最新synced_stateを保持したまま本文を再描画します
    renderSelectedReportBody(appState.lastSyncedState || {});
  });

  // SCR-009 ワンクリック指示チップボタンの挿入を登録します
  document.querySelectorAll(".preset-chip").forEach((chip) => {
    // クリック時にテキストエリアへ指示タグを追記します
    chip.addEventListener("click", () => {
      // タグ文字列を取得します
      const tag = chip.getAttribute("data-tag") || "";
      // テキストエリアを取得します
      const ta = document.getElementById("reply-comment-input");
      // 既存文字列の末尾へスペース付きで挿入します
      ta.value = ta.value.trim() ? `${ta.value.trim()} ${tag}` : `${tag} `;
      // 入力欄へフォーカスを当てます
      ta.focus();
      // 最新synced_stateを保持したまま同期プレビューを即時更新します
      updateReplySyncPreview(appState.lastSyncedState || {});
    });
  });

  // SCR-009 テキスト入力ごとに同期プレビューをリアルタイム更新します
  document.getElementById("reply-comment-input").addEventListener("input", () => {
    // 最新synced_stateを保持したままプレビューを再計算します
    updateReplySyncPreview(appState.lastSyncedState || {});
  });

  // SCR-009 返答送信フォームを登録します
  document.getElementById("scr-009-c04").addEventListener("submit", async (evt) => {
    // 標準フォーム送信を抑止します
    evt.preventDefault();
    // 送信先レポートIDと本文を取得します
    const repId = appState.selectedReportId;
    // 入力テキストを取得します
    const commentText = document.getElementById("reply-comment-input").value.trim();
    // 結果表示要素を取得します
    const statusEl = document.getElementById("reply-submit-status");
    // レポート未選択または空欄時はメッセージを出します
    if (!repId || !commentText) {
      // エラー通知色を設定します
      statusEl.className = "submit-feedback is-error";
      // エラー内容を表示します
      statusEl.textContent = "レポート選択とコメント入力が必要です。";
      // 終了します
      return;
    }
    // APIへPOST送信します
    try {
      // 返答保存・状態同期リクエストを実行します
      const res = await apiFetchJson(`/api/v1/reports/${encodeURIComponent(repId)}/reply`, {
        method: "POST",
        body: JSON.stringify({ comment_text: commentText, author: "ROLE-MAINTAINER" }),
      });
      // 成功ステータスを表示します
      statusEl.className = "submit-feedback";
      // 保存・同期完了メッセージを表示します
      statusEl.textContent = "Markdown保存・デーモン同期完了";
      // 入力欄をクリアします
      document.getElementById("reply-comment-input").value = "";
      // ドロワーおよびコックピットを即時再描画します
      await Promise.all([loadAndRenderReportsDrawer(), refreshOverview()]);
      // 最新同期状態をプレビューへ反映します
      if (res.reply_payload && res.reply_payload.synced_state) {
        // 保持中の最新synced_stateを更新します
        appState.lastSyncedState = res.reply_payload.synced_state;
        // 同期済み状態をプレビューへ表示します
        updateReplySyncPreview(appState.lastSyncedState);
      }
    } catch (err) {
      // 失敗メッセージを赤文字表示します
      statusEl.className = "submit-feedback is-error";
      // エラーメッセージを出力します
      statusEl.textContent = err.message || "送信に失敗しました";
    }
  });

  // SCR-009 モード切替タブ（日報本文・返答 / 下から順マージキュー）を登録します
  document.querySelectorAll(".scr009-mode-btn[data-scr009-mode]").forEach((btn) => {
    // クリック時に表示モードを切り替えます
    btn.addEventListener("click", () => {
      // 対象モードを取得します
      const modeName = btn.getAttribute("data-scr009-mode") || "report";
      // モードを切り替えます
      switchScr009Mode(modeName);
      // マージキュー選択時は最新スタック描画を実行します
      if (modeName === "stack") {
        // 現在スナップショットのスタックを取得します
        const stackNow = (appState.overview && appState.overview.local_stack) || [];
        // キューパネルを描画します
        renderLocalStackQueuePanel(stackNow, appState.selectedStackIssue);
      }
    });
  });

  // SCR-009-C07 詳細4タブ切替イベントを登録します
  document.querySelectorAll(".stack-tab-btn[data-stack-tab]").forEach((btn) => {
    // クリック時に該当詳細タブを表示します
    btn.addEventListener("click", () => {
      // タブ名を取得して切り替えます
      switchLocalStackDetailTab(btn.getAttribute("data-stack-tab") || "diff");
    });
  });

  // SCR-009-C07 最下層Squash公開ボタン（確認ダイアログ起動）を登録します
  const pubBottomBtn = document.getElementById("btn-stack-publish-bottom");
  // ボタンが存在する場合のみイベント登録します
  if (pubBottomBtn) {
    // クリック時に誤操作防止の確認ダイアログを表示します
    pubBottomBtn.addEventListener("click", () => {
      // 選択中のスタック層を確認します
      const stackNow = (appState.overview && appState.overview.local_stack) || [];
      // 選択Issueの一致層を検索します
      const layer = stackNow.find((x) => Number(x.issue_number) === Number(appState.selectedStackIssue));
      // 公開可能状態でない場合は何もしません
      if (!layer || !layer.publishable) {
        // 終了します
        return;
      }
      // 確認待機アクションを設定します
      appState.pendingStackConfirm = {
        apiPath: "/api/v1/stack/publish-bottom",
        payload: {
          confirmed: true,
          issue_number: Number(layer.issue_number),
          head_branch: String(layer.head_branch || ""),
        },
      };
      // 確認ダイアログメッセージを設定します
      const msgEl = document.getElementById("stack-confirm-message");
      // ダイアログコンテナを取得します
      const dlgEl = document.getElementById("stack-confirm-dialog");
      // メッセージを設定します
      if (msgEl) {
        // 公開対象と影響内容を明記します
        msgEl.textContent = `Layer 1 (Issue #${layer.issue_number} / ${layer.head_branch}) を main へ Squash マージして公開し、完了コメント自動投稿および上位自動Restackを実行します。よろしいですか？`;
      }
      // ダイアログを表示します
      if (dlgEl) {
        // hiddenを解除します
        dlgEl.hidden = false;
      }
    });
  }

  // SCR-009-C07 差し戻し / 隔離（Drop）ボタン（確認ダイアログ起動）を登録します
  const dropLayerBtn = document.getElementById("btn-stack-drop");
  // ボタンが存在する場合のみイベント登録します
  if (dropLayerBtn) {
    // クリック時に確認ダイアログを表示します
    dropLayerBtn.addEventListener("click", () => {
      // 対象Issue番号を取得します
      const issueNo = Number(appState.selectedStackIssue || 0);
      // 対象が無効なら終了します
      if (issueNo <= 0) {
        // 終了します
        return;
      }
      // ローカルブランチ削除チェック状態を取得します
      const delChk = document.getElementById("chk-stack-drop-delete");
      // 削除フラグを決定します
      const delBranch = Boolean(delChk && delChk.checked);
      // 理由入力値を取得します
      const reasonEl = document.getElementById("stack-drop-reason");
      // 理由文字列を決定します
      const reasonTxt = (reasonEl && reasonEl.value ? reasonEl.value.trim() : "") || "GUIから差し戻し・隔離";
      // 確認待機アクションを設定します
      appState.pendingStackConfirm = {
        apiPath: `/api/v1/stack/${encodeURIComponent(String(issueNo))}/drop`,
        payload: {
          confirmed: true,
          delete_branch: delBranch,
          reason: reasonTxt,
          mark_rejected: true,
        },
      };
      // 確認ダイアログメッセージを設定します
      const msgEl = document.getElementById("stack-confirm-message");
      // ダイアログコンテナを取得します
      const dlgEl = document.getElementById("stack-confirm-dialog");
      // メッセージを設定します
      if (msgEl) {
        // 削除有無を明記した確認メッセージを表示します
        msgEl.textContent = delBranch
          ? `Issue #${issueNo} をスタックから破棄し、ローカルブランチも完全削除して後続をRestackします。よろしいですか？`
          : `Issue #${issueNo} をスタックから除外・隔離退避（ローカルブランチは保持）して後続をRestackします。よろしいですか？`;
      }
      // ダイアログを表示します
      if (dlgEl) {
        // hiddenを解除します
        dlgEl.hidden = false;
      }
    });
  }

  // SCR-009-C07 確認ダイアログ「キャンセル」「確認して実行」イベントを登録します
  const confirmCancelBtn = document.getElementById("btn-stack-confirm-cancel");
  // キャンセルボタンが存在する場合
  if (confirmCancelBtn) {
    // クリック時にダイアログを閉じて待機操作を破棄します
    confirmCancelBtn.addEventListener("click", () => {
      // 待機操作をクリアします
      appState.pendingStackConfirm = null;
      // ダイアログを隠します
      const dlgEl = document.getElementById("stack-confirm-dialog");
      // 要素が存在すれば非表示にします
      if (dlgEl) {
        // hiddenを設定します
        dlgEl.hidden = true;
      }
    });
  }
  // 確定実行ボタンを取得します
  const confirmOkBtn = document.getElementById("btn-stack-confirm-ok");
  // 確定ボタンが存在する場合
  if (confirmOkBtn) {
    // クリック時に待機中スタック操作を実行します
    confirmOkBtn.addEventListener("click", async () => {
      // 待機中の操作を取得します
      const pending = appState.pendingStackConfirm;
      // 待機状態をリセットします
      appState.pendingStackConfirm = null;
      // ダイアログを閉じます
      const dlgEl = document.getElementById("stack-confirm-dialog");
      // 要素が存在すれば非表示にします
      if (dlgEl) {
        // hiddenを設定します
        dlgEl.hidden = true;
      }
      // 待機操作が無ければ終了します
      if (!pending) {
        // 終了します
        return;
      }
      // スタック操作APIを実行します
      await executeStackGuiOperation(pending.apiPath, pending.payload);
    });
  }

  // SCR-009-C07 手動Restackボタンイベントを登録します
  const manualRestackBtn = document.getElementById("btn-stack-manual-restack");
  // ボタンが存在する場合のみイベント登録します
  if (manualRestackBtn) {
    // クリック時に手動Restack APIを実行します
    manualRestackBtn.addEventListener("click", async () => {
      // 手動Restackを実行します
      await executeStackGuiOperation("/api/v1/stack/restack", { start_index: 0 });
    });
  }

  // SCR-010 フィルタ変更時に環境一覧を再取得します
  document.getElementById("env-filter-type").addEventListener("change", () => {
    // 環境一覧を再描画します
    loadAndRenderEnvironmentsDrawer().catch(() => {});
  });
  // 健全性フィルタ変更時に環境一覧を再取得します
  document.getElementById("env-filter-health").addEventListener("change", () => {
    // 環境一覧を再描画します
    loadAndRenderEnvironmentsDrawer().catch(() => {});
  });

  // SCR-011 リポジトリ追加ボタンを登録します
  document.getElementById("btn-add-repo").addEventListener("click", () => {
    // 現在画面上のカード配列を読み取って新規空白カードを追加します
    const currentRepos = collectRepoSettingsFromDom();
    // 新規エントリを末尾へ加えます
    currentRepos.push({
      repo_id: "owner/new-repo",
      enabled: true,
      max_concurrent_issues: 1,
      active_agent_provider: "antigravity",
      model_name: "",
      thinking_level: "default",
      env_policy: "local-vm",
    });
    // リストを再描画します
    renderRepoSettingsList(currentRepos);
  });

  // SCR-011 保存して反映ボタンを登録します
  document.getElementById("btn-save-config").addEventListener("click", async () => {
    // 保存フィードバック要素を取得します
    const fbEl = document.getElementById("cfg-save-feedback");
    // 任意トークンが入力されていればsessionStorageへ保持します
    const tokInput = document.getElementById("cfg-gui-token-input").value.trim();
    // 入力があれば保存します
    if (tokInput) {
      // sessionStorageへ保存します
      window.sessionStorage.setItem("autonomous_gui_token", tokInput);
    }
    // ブランチ戦略およびポーリング間隔入力値を取得します
    const strategySel = document.getElementById("cfg-branch-strategy");
    // 選択中のブランチ戦略文字列を確定します
    const branchStrategy = strategySel ? String(strategySel.value || "local_stacked") : "local_stacked";
    // ポーリング間隔入力要素を取得します
    const pollInput = document.getElementById("cfg-poll-interval");
    // ポーリング間隔数値を取得します
    const pollSeconds = Number(pollInput ? pollInput.value : "30");
    // フォームからリポジトリ配列を収集します
    const reposPayload = collectRepoSettingsFromDom();
    // 有効リポジトリの合算並行数を計算します
    const totalEnabled = reposPayload
      .filter((r) => Boolean(r.enabled))
      .reduce((acc, r) => acc + Number(r.max_concurrent_issues || 0), 0);
    // クライアント側でも即時フィードバック用事前検証（範囲・戦略単位・合算10上限）を実施します
    if (!Number.isFinite(pollSeconds) || pollSeconds < 5 || pollSeconds > 3600) {
      // エラー状態を設定します
      fbEl.className = "submit-feedback is-error";
      // ポーリング間隔範囲エラーを表示します
      fbEl.textContent = "[ERR-VAL-006] poll_interval_seconds は 5〜3600 の数値で指定してください。";
      // 送信を中断します
      return;
    }
    // 各リポジトリの並行数整数・範囲および local_stacked 制約を検査します
    for (const repoEntry of reposPayload) {
      // 厳密整数および 1〜10 範囲を検査します
      if (!Number.isInteger(repoEntry.max_concurrent_issues) || repoEntry.max_concurrent_issues < 1 || repoEntry.max_concurrent_issues > 10) {
        // エラー状態を設定します
        fbEl.className = "submit-feedback is-error";
        // 個別範囲エラーを表示します
        fbEl.textContent = "[ERR-VAL-006] 各リポジトリの max_concurrent_issues は 1〜10 の整数で指定してください。";
        // 送信を中断します
        return;
      }
      // local_stacked 有効時は有効な各リポジトリの並行数を 1 のみに制限します
      if (branchStrategy === "local_stacked" && repoEntry.enabled && repoEntry.max_concurrent_issues > 1) {
        // エラー状態を設定します
        fbEl.className = "submit-feedback is-error";
        // 戦略違反エラーを表示します
        fbEl.textContent = "[ERR-VAL-006] branch_strategy='local_stacked' の場合、有効リポジトリの max_concurrent_issues は 1 のみ許可されます。";
        // 送信を中断します
        return;
      }
    }
    // 全有効リポジトリ合算上限（10）超過時は保存を抑止して即時警告します
    if (totalEnabled > 10) {
      // エラー状態を設定します
      fbEl.className = "submit-feedback is-error";
      // 物理リソース保護上限超過エラーを表示します
      fbEl.textContent = `[ERR-VAL-006] PC物理リソース保護のため、全有効リポジトリの max_concurrent_issues 合計 (${totalEnabled}) は 10 以下にしてください。`;
      // 送信を中断します
      return;
    }
    // フォームからリポジトリ配列・daemon共通設定および環境ポリシーを組み立てます
    const payload = {
      daemon: {
        branch_strategy: branchStrategy,
        poll_interval_seconds: pollSeconds,
      },
      repositories: reposPayload,
      sandbox_monitor: {
        require_docker_isolation: document.getElementById("cfg-require-docker").checked,
        allow_host_local_mode: document.getElementById("cfg-allow-host-local").checked,
        auto_quarantine_on_escape: document.getElementById("cfg-auto-quarantine").checked,
      },
    };
    // PUT API で設定を永続化します
    try {
      // 更新リクエストを実行します
      const res = await apiFetchJson("/api/v1/config/repositories", {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      // 成功フィードバックを表示します
      fbEl.className = "submit-feedback";
      // デーモン稼働有無に応じたサーバー返却案内文言または標準完了文言を設定します
      fbEl.textContent =
        (res && res.apply_notice) ||
        (appState.daemonRunning
          ? "設定を保存しました。現在デーモンが稼働中のため、変更内容の反映には次サイクルまたはデーモン再起動が必要です。"
          : "設定を保存しリアルタイム反映しました。");
      // コックピット全体を更新します
      await refreshOverview();
    } catch (err) {
      // エラー通知を表示します
      fbEl.className = "submit-feedback is-error";
      // 詳細メッセージを表示します
      fbEl.textContent = err.message || "保存に失敗しました";
    }
  });

  // 初回スナップショット読込とSSE接続を開始します
  refreshOverview().catch(() => {});
  // SSE購読を開始します
  connectSseStream();
}

// @spec FN-AUT-086 INT-AUT-086 collectRepoSettingsFromDom
// SCR-011 DOM上から編集中のリポジトリ設定配列を収集する補助関数です
function collectRepoSettingsFromDom() {
  // 全カード要素を配列化します
  const cards = Array.from(document.querySelectorAll(".repo-setting-card"));
  // 各カードの入力値を抽出してオブジェクト配列へ変換します
  return cards.map((card) => {
    // モデルselect要素を取得します
    const modelSel = card.querySelector(".cfg-repo-model");
    // 思考レベルselect要素を取得します
    const thinkingSel = card.querySelector(".cfg-repo-thinking");
    // 工程別設定マップを収集します
    const stageAgents = {};
    // カード内の工程行を走査します
    Array.from(card.querySelectorAll(".stage-agent-row")).forEach((rowEl) => {
      // 対象工程キーを取得します
      const stageKey = rowEl.getAttribute("data-stage-key") || "";
      // キーが空の場合はスキップします
      if (!stageKey) {
        // 次の行へ進みます
        return;
      }
      // 工程プロバイダを取得します
      const provEl = rowEl.querySelector(".cfg-stage-provider");
      // 工程モデルを取得します
      const stModelEl = rowEl.querySelector(".cfg-stage-model");
      // 工程思考レベルを取得します
      const stThinkEl = rowEl.querySelector(".cfg-stage-thinking");
      // 接続先URLを取得します
      const epEl = rowEl.querySelector(".cfg-stage-endpoint-url");
      // コンテキスト枠上限を取得します
      const ctxEl = rowEl.querySelector(".cfg-stage-ctx-tokens");
      // Docker隔離チェックを取得します
      const dockerEl = rowEl.querySelector(".cfg-stage-docker-iso");
      // エスカレーション先プロバイダを取得します
      const escProvEl = rowEl.querySelector(".cfg-stage-esc-provider");
      // エスカレーション先モデルを取得します
      const escModelEl = rowEl.querySelector(".cfg-stage-esc-model");
      // エスカレーション先思考レベルを取得します
      const escThinkEl = rowEl.querySelector(".cfg-stage-esc-thinking");
      // エスカレーション閾値を取得します
      const escThrEl = rowEl.querySelector(".cfg-stage-esc-threshold");

      // 工程プロバイダ文字列を取得します
      const provStr = provEl ? String(provEl.value || "").trim() : "";
      // オプションオブジェクトを組み立てます
      const execOpts = {};
      // 接続先URLが非空であれば格納します
      const epStr = epEl ? String(epEl.value || "").trim() : "";
      // 非空URLを設定します
      if (epStr) {
        // endpoint_url を設定します
        execOpts.endpoint_url = epStr;
      }
      // コンテキスト枠上限入力値を取得します
      const ctxStr = ctxEl ? String(ctxEl.value || "").trim() : "";
      // 非空数値であれば整数化して設定します
      if (ctxStr) {
        // context_window_tokens を設定します
        execOpts.context_window_tokens = Number(ctxStr);
      }
      // Docker隔離がチェックされていれば設定します
      if (dockerEl && dockerEl.checked) {
        // require_docker_isolation を設定します
        execOpts.require_docker_isolation = true;
      }
      // エスカレーション先プロバイダを取得します
      const escProvStr = escProvEl ? String(escProvEl.value || "").trim() : "";
      // エスカレーション先が指定されている場合は関連フィールドを設定します
      if (escProvStr) {
        // escalation_agent_provider を設定します
        execOpts.escalation_agent_provider = escProvStr;
        // escalation_model_name を設定します
        execOpts.escalation_model_name = escModelEl ? String(escModelEl.value || "") : "";
        // escalation_thinking_level を設定します
        execOpts.escalation_thinking_level = escThinkEl ? String(escThinkEl.value || "default") : "default";
      }
      // エスカレーションリトライ閾値を取得します
      const thrStr = escThrEl ? String(escThrEl.value || "").trim() : "";
      // 非空数値であれば整数化して設定します
      if (thrStr) {
        // escalation_retry_threshold を設定します
        execOpts.escalation_retry_threshold = Number(thrStr);
      }

      // プロバイダも実行オプションも空の場合は継承扱いとして省略します
      if (!provStr && Object.keys(execOpts).length === 0) {
        // 省略します
        return;
      }
      // 工程設定エントリを構築します
      const stageEntry = {
        agent_provider: provStr,
        model_name: stModelEl ? String(stModelEl.value || "") : "",
        thinking_level: stThinkEl ? String(stThinkEl.value || "default") : "default",
      };
      // 実行オプションが1件以上ある場合のみ付与します
      if (Object.keys(execOpts).length > 0) {
        // execution_options を付与します
        stageEntry.execution_options = execOpts;
      }
      // 工程マップへ登録します
      stageAgents[stageKey] = stageEntry;
    });
    // 正規化済みリポジトリ設定オブジェクトを返却します
    return {
      repo_id: card.querySelector(".cfg-repo-id").value.trim(),
      max_concurrent_issues: Number(card.querySelector(".cfg-repo-conc").value || "1"),
      active_agent_provider: card.querySelector(".cfg-repo-provider").value,
      model_name: modelSel ? modelSel.value : "",
      thinking_level: thinkingSel ? thinkingSel.value : "default",
      env_policy: card.querySelector(".cfg-repo-env").value,
      enabled: card.querySelector(".cfg-repo-enabled").checked,
      stage_agents: stageAgents,
    };
  });
}

// @spec FN-AUT-099 INT-AUT-099 renderDaemonControlStatus
// SCR-008ヘッダーのデーモン状態ピルと計器ボタン表示を実稼働状態で更新する関数です
function renderDaemonControlStatus(daemonStatus) {
  // 入力状態オブジェクトを正規化します
  const st = daemonStatus || {};
  // 状態文字列（RUNNING / STOPPING / STOPPED）を解決します
  const stateCode = String(st.state || (st.running ? "RUNNING" : "STOPPED"));
  // ヘッダーピル要素群を取得します
  const pillEl = document.getElementById("btn-open-daemon-control");
  // LED要素を取得します
  const ledEl = document.getElementById("daemon-status-led");
  // テキストラベル要素を取得します
  const textEl = document.getElementById("daemon-status-text");
  // 計器内ボタン要素を取得します
  const pipeBtn = document.getElementById("btn-pipeline-daemon-control");

  // ヘッダー要素が存在する場合に表示を切り替えます
  if (pillEl && ledEl && textEl) {
    // 状態コードに応じて表示色と文言を決定します
    if (stateCode === "RUNNING") {
      // 稼働中ピルスタイルを設定します
      pillEl.className = "status-pill is-ok daemon-pill-btn";
      // 緑色LEDを設定します
      ledEl.className = "led-dot is-ok";
      // 稼働中テキストを表示します
      textEl.textContent = st.pid ? `デーモン稼働中 (PID:${st.pid})` : "デーモン稼働中";
    } else if (stateCode === "STOPPING") {
      // 停止処理中ピルスタイルを設定します
      pillEl.className = "status-pill is-pending daemon-pill-btn";
      // 青色LEDを設定します
      ledEl.className = "led-dot is-running";
      // 停止待機中テキストを表示します
      textEl.textContent = "デーモン停止中…";
    } else {
      // 停止中ピルスタイルを設定します
      pillEl.className = "status-pill is-pending daemon-pill-btn";
      // アンバーLEDを設定します
      ledEl.className = "led-dot is-pending";
      // 停止中テキストを表示します
      textEl.textContent = "デーモン停止中";
    }
  }

  // 稼働パイプライン計器のボタン文言も実状態へ連動させます
  if (pipeBtn) {
    // 稼働中なら管理・終了、停止中なら開始・管理と表示します
    pipeBtn.textContent = stateCode === "RUNNING" ? "デーモン管理・終了 →" : "デーモン開始・管理 →";
  }
}

// @spec FN-AUT-100 INT-AUT-100 loadAndRenderDaemonDrawer
// SCR-012 デーモン起動前プリフライト診断・正本設定サマリー（読み取り専用）・マスク済みログを描画する関数です
async function loadAndRenderDaemonDrawer(overrideProvider) {
  // プレビュー対象プロバイダ指定がある場合はクエリ付きURLを組み立てます
  const hasOverride = typeof overrideProvider === "string" && overrideProvider.trim().length > 0;
  // ステータス取得エンドポイントURLを決定します
  const statusUrl = hasOverride
    ? `/api/v1/daemon/status?provider=${encodeURIComponent(overrideProvider.trim())}`
    : "/api/v1/daemon/status";
  // デーモン制御ステータス・正本設定サマリー・GUIサーバーヘルス情報を並列取得します
  const [data, cfgData, healthData] = await Promise.all([
    apiFetchJson(statusUrl),
    apiFetchJson("/api/v1/config").catch(() => null),
    apiFetchJson("/healthz").catch(() => null),
  ]);
  // 取得した最新設定をクライアント状態へキャッシュします
  if (cfgData && typeof cfgData === "object") {
    // 設定データを保持します
    appState.configData = cfgData;
  }
  // プリフライト辞書にモデルカタログが含まれていればクライアント状態へ同期します
  const preForCatalog = data.preflight || {};
  // カタログが辞書であれば保持します
  if (preForCatalog.provider_catalog && typeof preForCatalog.provider_catalog === "object") {
    // プロバイダ別モデル・思考レベルカタログを更新します
    appState.providerCatalog = preForCatalog.provider_catalog;
  }
  // 状態コードを取得します
  const stateCode = String(data.state || "STOPPED");
  // クライアント状態へデーモン稼働有無を反映します
  appState.daemonRunning = Boolean(data.running);
  // ヘッダーピルと計器ボタン表示も同期更新します
  renderDaemonControlStatus(data);

  // SCR-012-C07 監視GUIサーバー本体情報（PID・コード世代・実行モード）を更新します
  const guiPidEl = document.getElementById("gui-server-pid");
  // コード世代署名表示要素を取得します
  const guiSigEl = document.getElementById("gui-server-code-sig");
  // GUI実行モード表示要素を取得します
  const guiModeEl = document.getElementById("gui-server-exec-mode");
  // PID要素が存在する場合は値を反映します
  if (guiPidEl) {
    // PID数値を設定します
    guiPidEl.textContent = healthData && healthData.pid ? String(healthData.pid) : "-";
  }
  // コード世代署名要素が存在する場合は値を反映します
  if (guiSigEl) {
    // 署名文字列を設定します
    guiSigEl.textContent = healthData && healthData.code_signature ? String(healthData.code_signature) : "-";
  }
  // 実行モード要素が存在する場合は値を反映します
  if (guiModeEl) {
    // 実行モードを設定します
    guiModeEl.textContent = healthData && healthData.execution_mode ? String(healthData.execution_mode) : "-";
  }

  // ドロワーヘッダー内の状態バッジを更新します
  const dPill = document.getElementById("daemon-drawer-state-pill");
  // LED要素を取得します
  const dLed = document.getElementById("daemon-drawer-state-led");
  // 状態文字要素を取得します
  const dLabel = document.getElementById("daemon-drawer-state-label");
  // PIDバッジ要素を取得します
  const pidBadge = document.getElementById("daemon-drawer-pid-badge");
  // 状態文字を設定します
  dLabel.textContent = stateCode;
  // PID表示を更新します
  pidBadge.textContent = data.pid ? `PID: ${data.pid}` : "PID: -";
  // 状態別にバッジ色を切り替えます
  if (stateCode === "RUNNING") {
    // 稼働中色を設定します
    dPill.className = "status-pill is-ok";
    // 緑LEDを設定します
    dLed.className = "led-dot is-ok";
  } else if (stateCode === "STOPPING") {
    // 停止処理中色を設定します
    dPill.className = "status-pill is-pending";
    // 青LEDを設定します
    dLed.className = "led-dot is-running";
  } else {
    // 停止中色を設定します
    dPill.className = "status-pill is-pending";
    // アンバーLEDを設定します
    dLed.className = "led-dot is-pending";
  }

  // プリフライト診断カード群を描画します
  const pre = data.preflight || {};
  // 実行モードを表示します
  document.getElementById("preflight-exec-mode").textContent = String(pre.execution_mode || "host-hybrid");
  // 事前アカウント検証期待アカウントを表示します
  const idGate = pre.identity_gate || {};
  // ログイン名を表示します
  document.getElementById("preflight-identity-gate").textContent = String(idGate.expected_github_login || "N-Y-Public");
  // CLI検出状態を表示します（9工程実使用プロバイダ統合判定に対応）
  const stagePreList = Array.isArray(pre.stage_agents_preflight) ? pre.stage_agents_preflight : [];
  // 未検出プロバイダ一覧を抽出します
  const missingStageProvs = stagePreList.filter((item) => item && !item.available).map((item) => String(item.provider || ""));
  // 利用可能か否かと複数プロバイダ構成かに応じてステータス文言を決定します
  if (pre.cli_available) {
    // 複数実使用プロバイダ構成時は全プロバイダ名を表示し、単一時も既定形式で表示します
    document.getElementById("preflight-cli-status").textContent =
      stagePreList.length > 1
        ? `全利用可能 (${stagePreList.map((item) => item.provider).join(", ")})`
        : `検出済み (${pre.agent_provider})`;
  } else {
    // 未検出プロバイダ一覧があればそれを表示し、なければ代表プロバイダを表示します
    const missingLabel = missingStageProvs.length > 0 ? missingStageProvs.join(", ") : String(pre.agent_provider || "-");
    // 未検出ステータス文言を設定します
    document.getElementById("preflight-cli-status").textContent = `未検出 (${missingLabel})`;
  }
  // Docker DoD利用可否を表示します
  document.getElementById("preflight-docker-status").textContent = pre.docker_dod_available ? "利用可能" : "未検出";
  // GitHubトークン設定状態を表示します
  document.getElementById("preflight-token-status").textContent = pre.github_token_configured ? "設定済み" : "未設定";
  // 安全上限文言を表示します
  document.getElementById("preflight-safety-limit").textContent = String(pre.safety_boundary || "PR作成まで（main自動マージなし）");
  // プリフライトガイダンスを表示します
  document.getElementById("preflight-guidance-banner").textContent = String(pre.cli_guidance || "");

  // 開始・安全終了・強制終了ボタンの活性状態を制御します
  const startBtn = document.getElementById("btn-daemon-start");
  // 安全終了ボタンを取得します
  const stopBtn = document.getElementById("btn-daemon-stop");
  // 強制終了確認チェックボックスラッパーを取得します
  const forceWrap = document.getElementById("daemon-force-confirm-wrap");
  // 強制終了ボタンを取得します
  const forceBtn = document.getElementById("btn-daemon-force-stop");
  // 稼働中は開始ボタンを無効化し終了ボタンを有効化します
  startBtn.disabled = Boolean(data.running);
  // 停止中は終了ボタンを無効化します
  stopBtn.disabled = !Boolean(data.running);
  // 15秒タイムアウト超過時のみ強制終了UIを露出させます
  const canForce = Boolean(data.can_force_stop);
  // 確認ラッパーの表示を切り替えます
  forceWrap.hidden = !canForce;
  // 強制終了ボタンの表示を切り替えます
  forceBtn.hidden = !canForce;
  // 強制終了ボタンを活性化します
  forceBtn.disabled = !canForce;

  // 正本設定ファイル（GET /api/v1/config）および稼働中オプションから読み取り専用サマリーを描画します
  const opts = data.started_options || {};
  // 正本daemon設定セクションを取得します
  const cfgDaemon = (cfgData && cfgData.daemon) || {};
  // 対象リポジトリID候補を解決します（repositories[]を唯一の正本として参照）
  const targetRepoIdForSummary = String(opts.github_repo || "");
  // 設定内のリポジトリ配列を取得します
  const cfgReposList = (cfgData && Array.isArray(cfgData.repositories) && cfgData.repositories) || [];
  // 概要内のリポジトリ配列を取得します
  const ovReposList =
    (appState.overview && Array.isArray(appState.overview.repositories) && appState.overview.repositories) || [];
  // 対象リポジトリ一致を優先してプライマリリポジトリ設定を解決します
  const primaryRepoCfg =
    (targetRepoIdForSummary && cfgReposList.find((r) => r && String(r.repo_id || "") === targetRepoIdForSummary)) ||
    cfgReposList.find((r) => r && r.enabled !== false) ||
    cfgReposList[0] ||
    (targetRepoIdForSummary && ovReposList.find((r) => r && String(r.repo_id || "") === targetRepoIdForSummary)) ||
    ovReposList[0] ||
    null;
  // 有効な監視対象リポジトリ名を取得します（未取得・欠損時は非誤認表示"-"）
  const summaryRepo = String((primaryRepoCfg && primaryRepoCfg.repo_id) || opts.github_repo || "-");
  // 有効なブランチ戦略を取得します
  const summaryStrategy = String(cfgDaemon.branch_strategy || "local_stacked");
  // 有効合算並行数および単一上限を取得します
  const summaryTotalConc =
    cfgDaemon.total_enabled_concurrency !== undefined
      ? Number(cfgDaemon.total_enabled_concurrency)
      : Number(opts.max_concurrent_issues || (primaryRepoCfg && primaryRepoCfg.max_concurrent_issues) || 1);
  // 全体物理上限を取得します
  const summaryMaxCap = Number(cfgDaemon.max_total_concurrent_issues || 10);
  // ポーリング間隔秒数を取得します
  const summaryPoll = Number(opts.poll_interval_seconds || cfgDaemon.poll_interval_seconds || 30);
  // 既定プロバイダ名をrepositories[]正本から取得します
  const baseSummaryProvider = String(opts.agent_provider || (primaryRepoCfg && primaryRepoCfg.active_agent_provider) || pre.agent_provider || "-");
  // 既定モデル名をrepositories[]正本から取得します
  const baseSummaryModel = String((opts.model_name !== undefined ? opts.model_name : (primaryRepoCfg && primaryRepoCfg.model_name)) || "(CLI既定)");
  // 既定思考レベルをrepositories[]正本から取得します
  const baseSummaryThinking = String(opts.thinking_level || (primaryRepoCfg && primaryRepoCfg.thinking_level) || "default");
  // リポジトリの工程別ハイブリッド設定（stage_agents）を抽出します
  const stageAgentsCfg =
    primaryRepoCfg && primaryRepoCfg.stage_agents && typeof primaryRepoCfg.stage_agents === "object"
      ? primaryRepoCfg.stage_agents
      : {};
  // 有効なプロバイダ指定を含む工程設定一覧を抽出します
  const activeStageEntries = Object.entries(stageAgentsCfg).filter(
    ([, stCfg]) => stCfg && typeof stCfg === "object" && String(stCfg.agent_provider || "").trim().length > 0
  );
  // 工程別ハイブリッド設定が1件以上有効な場合はハイブリッドサマリーを表示し、未設定時は単一既定表示とします
  let summaryProvider = baseSummaryProvider;
  // サマリー表示用モデル文字列を初期化します
  let summaryModel = baseSummaryModel;
  // サマリー表示用思考レベル文字列を初期化します
  let summaryThinking = baseSummaryThinking;
  // 工程別ハイブリッド設定が有効な場合の表示を組み立てます
  if (activeStageEntries.length > 0) {
    // 工程別設定で使用されるユニークプロバイダ一覧を抽出します
    const uniqueStageProviders = [];
    // 各工程のエントリを走査して重複なしリストを構築します
    activeStageEntries.forEach(([, stCfg]) => {
      // プロバイダ識別子をトリム取得します
      const provName = String(stCfg.agent_provider || "").trim();
      // 未登録プロバイダであれば追加します
      if (provName && !uniqueStageProviders.includes(provName)) {
        // 一覧へ追加します
        uniqueStageProviders.push(provName);
      }
    });
    // ハイブリッド設定有効数と使用プロバイダ概要を設定します
    summaryProvider = `9工程ハイブリッド (${activeStageEntries.length}工程有効: ${uniqueStageProviders.join(", ")})`;
    // 既定継承プロバイダ・モデル情報を表示します
    summaryModel = `既定継承: ${baseSummaryProvider} / ${baseSummaryModel}`;
    // 既定思考レベル情報を表示します
    summaryThinking = `既定思考: ${baseSummaryThinking}`;
  }

  // 各読み取り専用サマリー要素を取得して更新します
  const sumRepoEl = document.getElementById("daemon-summary-repo");
  // 戦略表示要素を取得します
  const sumStratEl = document.getElementById("daemon-summary-branch-strategy");
  // 並行数表示要素を取得します
  const sumConcEl = document.getElementById("daemon-summary-conc");
  // ポーリング間隔表示要素を取得します
  const sumPollEl = document.getElementById("daemon-summary-poll");
  // プロバイダ表示要素を取得します
  const sumProvEl = document.getElementById("daemon-summary-provider");
  // モデル表示要素を取得します
  const sumModelEl = document.getElementById("daemon-summary-model");
  // 思考レベル表示要素を取得します
  const sumThinkEl = document.getElementById("daemon-summary-thinking");
  // 要素が存在する場合のみテキストを更新します
  if (sumRepoEl) {
    // リポジトリ名を設定します
    sumRepoEl.textContent = summaryRepo;
  }
  // 戦略要素が存在する場合のみテキストを更新します
  if (sumStratEl) {
    // ブランチ戦略を設定します
    sumStratEl.textContent = summaryStrategy;
  }
  // 並行数要素が存在する場合のみテキストを更新します
  if (sumConcEl) {
    // 合算並行数と全体上限を表示します
    sumConcEl.textContent = `${summaryTotalConc} (全体上限 ${summaryMaxCap})`;
  }
  // ポーリング間隔要素が存在する場合のみテキストを更新します
  if (sumPollEl) {
    // ポーリング間隔を設定します
    sumPollEl.textContent = `${summaryPoll}秒`;
  }
  // プロバイダ要素が存在する場合のみテキストを更新します
  if (sumProvEl) {
    // プロバイダ名を設定します
    sumProvEl.textContent = summaryProvider;
  }
  // モデル要素が存在する場合のみテキストを更新します
  if (sumModelEl) {
    // モデル名を設定します
    sumModelEl.textContent = summaryModel;
  }
  // 思考レベル要素が存在する場合のみテキストを更新します
  if (sumThinkEl) {
    // 思考レベルを設定します
    sumThinkEl.textContent = summaryThinking;
  }

  // 停止中かつCLI未検出の場合はシミュレーション試験モードを推奨選択します
  const simEl = document.getElementById("daemon-opt-simulate");
  // シミュレーションチェック要素が存在する場合のみ更新します
  if (simEl) {
    // 未稼働かつ推奨フラグが立っている場合はONにします
    if (!data.running && typeof opts.simulate_workers !== "boolean" && pre.simulate_recommended) {
      // シミュレーションモードをオンにします
      simEl.checked = true;
    } else if (typeof opts.simulate_workers === "boolean") {
      // 起動中オプションを反映します
      simEl.checked = Boolean(opts.simulate_workers);
    }
  }
  // GitHub監視フラグ要素を取得します
  const fetchEl = document.getElementById("daemon-opt-fetch-github");
  // 起動中オプションに値があればチェック状態へ反映します
  if (fetchEl && typeof opts.fetch_github === "boolean") {
    // GitHub監視フラグを設定します
    fetchEl.checked = Boolean(opts.fetch_github);
  }

  // マスク済みリアルタイムログ（最大200行）を表示します
  const logPre = document.getElementById("daemon-logs-pre");
  // ログ配列を取得します
  const logs = Array.isArray(data.recent_logs) ? data.recent_logs : [];
  // ログ行の有無に応じてテキストを更新します
  logPre.textContent = logs.length > 0 ? logs.join("\n") : "デーモンのログはまだありません。";
}

// @spec FN-AUT-101 INT-AUT-101 handleDaemonStartSubmit
// SCR-012から今回実行フラグのみを送信し正本設定ファイル値でデーモンを開始する関数です
async function handleDaemonStartSubmit(evt) {
  // デフォルトのフォーム送信を抑止します
  if (evt && typeof evt.preventDefault === "function") {
    // イベントキャンセルします
    evt.preventDefault();
  }
  // フィードバック表示要素を取得します
  const fbEl = document.getElementById("daemon-control-feedback");
  // シミュレーションチェック要素を取得します
  const simEl = document.getElementById("daemon-opt-simulate");
  // GitHub監視フラグ要素を取得します
  const fetchEl = document.getElementById("daemon-opt-fetch-github");
  // 正本設定ファイル（scripts/autonomous_config.json）を上書きせず今回実行フラグのみを送信します
  const payload = {
    simulate_workers: Boolean(simEl && simEl.checked),
    fetch_github: Boolean(fetchEl ? fetchEl.checked : true),
  };
  // デーモン起動APIを呼び出します
  try {
    // POST /api/v1/daemon/start を送信します
    const res = await apiFetchJson("/api/v1/daemon/start", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    // 正常フィードバック色を設定します
    fbEl.className = "submit-feedback";
    // 起動成功メッセージを表示します
    fbEl.textContent = `24H365D デーモンを起動しました (PID: ${res.pid || "-"})`;
    // ドロワーおよびコックピット表示を更新します
    await Promise.all([loadAndRenderDaemonDrawer(), refreshOverview()]);
  } catch (err) {
    // エラー色を設定します
    fbEl.className = "submit-feedback is-error";
    // エラー詳細を表示します
    fbEl.textContent = err.message || "デーモン起動に失敗しました";
  }
}

// @spec FN-AUT-102 INT-AUT-102 handleDaemonStopClick
// SCR-012からグレースフル停止または確認付き強制終了を実行する関数です
async function handleDaemonStopClick(forceFlag) {
  // フィードバック表示要素を取得します
  const fbEl = document.getElementById("daemon-control-feedback");
  // 強制終了時は確認チェックボックスのチェックを必須検証します
  const confirmed = forceFlag ? document.getElementById("chk-daemon-force-confirm").checked : false;
  // 強制終了なのに未チェックの場合は送信せず案内を表示します
  if (forceFlag && !confirmed) {
    // エラー色を設定します
    fbEl.className = "submit-feedback is-error";
    // 確認チェック要求メッセージを表示します
    fbEl.textContent = "強制終了を実行するには確認チェックボックスをオンにしてください。";
    // 処理を終了します
    return;
  }
  // デーモン停止APIを呼び出します
  try {
    // POST /api/v1/daemon/stop を送信します
    const res = await apiFetchJson("/api/v1/daemon/stop", {
      method: "POST",
      body: JSON.stringify({ force: Boolean(forceFlag), confirmed: Boolean(confirmed) }),
    });
    // 正常フィードバック色を設定します
    fbEl.className = "submit-feedback";
    // 停止結果メッセージを表示します
    fbEl.textContent = res.state === "STOPPED" ? "デーモンを安全に終了しました。" : "グレースフル停止を要求しました（完了待機中）。";
    // 強制確認チェックをリセットします
    document.getElementById("chk-daemon-force-confirm").checked = false;
    // ドロワーおよびコックピット表示を更新します
    await Promise.all([loadAndRenderDaemonDrawer(), refreshOverview()]);
  } catch (err) {
    // エラー色を設定します
    fbEl.className = "submit-feedback is-error";
    // エラー詳細を表示します
    fbEl.textContent = err.message || "デーモン停止に失敗しました";
  }
}

// @spec FN-AUT-117 INT-AUT-117 handleGuiServerControlClick
// SCR-012-C07からGUIサーバー本体の再起動または安全停止を実行する関数です
async function handleGuiServerControlClick(action) {
  // フィードバック表示要素を取得します
  const fbEl = document.getElementById("gui-server-control-feedback");
  // 誤停止防止確認チェック状態を取得します
  const confirmChecked = Boolean(document.getElementById("chk-gui-server-confirm")?.checked);
  // デーモン先行停止チェック状態を取得します
  const stopDaemonChecked = Boolean(document.getElementById("chk-gui-server-stop-daemon")?.checked);
  // デーモン稼働中に確認チェックがオフの場合は送信せず確認要求を表示します
  if (appState.daemonRunning && !confirmChecked && !stopDaemonChecked) {
    // エラー色を設定します
    fbEl.className = "submit-feedback is-error";
    // 誤停止防止案内メッセージを表示します
    fbEl.textContent = "デーモン稼働中のため、GUIサーバー制御を許可する確認チェックをオンにしてください。";
    // API呼び出しを行わず終了します
    return;
  }
  // 操作に応じた送信ペイロードを構築します
  const payload = {
    confirmed: Boolean(confirmChecked || stopDaemonChecked || !appState.daemonRunning),
    stop_daemon_first: stopDaemonChecked,
  };
  // GUIサーバー制御APIを呼び出します
  try {
    // POST /api/v1/server/{action} を送信します
    const res = await apiFetchJson(`/api/v1/server/${action}`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    // 正常フィードバック色を設定します
    fbEl.className = "submit-feedback";
    // 再起動操作時は新サーバーの起動完了まで /healthz を再接続ポーリングします
    if (action === "restart") {
      // 再起動待機メッセージを表示します
      fbEl.textContent = `GUI サーバーを再起動しています (旧PID: ${res.pid || "-"})...`;
      // 最大15秒間（0.6秒×25回）再接続を試行します
      for (let attempt = 0; attempt < 25; attempt += 1) {
        // 新プロセスの起動完了まで待機します
        await new Promise((resolve) => window.setTimeout(resolve, 600));
        // 新サーバーへ疎通確認します
        try {
          // ヘルスチェックJSONを取得します
          const nextHealth = await apiFetchJson("/healthz");
          // 新プロセスIDに切り替わったか確認します
          if (nextHealth && nextHealth.status === "ok" && (!res.pid || nextHealth.pid !== res.pid || attempt >= 2)) {
            // 再起動完了メッセージを表示します
            fbEl.textContent = `GUI サーバーを再起動しました (PID: ${nextHealth.pid || "-"}, 署名: ${nextHealth.code_signature || "-"})`;
            // 確認チェックをリセットします
            const chkConfirm = document.getElementById("chk-gui-server-confirm");
            // 要素があればオフへ戻します
            if (chkConfirm) { chkConfirm.checked = false; }
            // ドロワーとコックピット表示を最新化します
            await Promise.all([loadAndRenderDaemonDrawer(), refreshOverview()]);
            // 処理を完了します
            return;
          }
        } catch (_retryErr) {
          // 起動移行中の接続拒否は無視して次試行へ進みます
        }
      }
      // 待機上限到達時の案内を表示します
      fbEl.textContent = "再起動を要求しました。数秒後に画面を再読込してください。";
      // 処理を終了します
      return;
    }
    // 終了操作時はサーバー停止完了メッセージを案内します
    fbEl.textContent = "GUI サーバーを安全に終了しました。再接続するにはランチャーから再度起動してください。";
  } catch (err) {
    // エラー色を設定します
    fbEl.className = "submit-feedback is-error";
    // エラー詳細を表示します
    fbEl.textContent = err.message || "GUI サーバーの制御に失敗しました";
  }
}

// @spec FN-AUT-135 INT-AUT-135 openRawTelemetryDrawer
// SCR-013ドロワーを開き、指定タブを選択して生データ取得・描画を開始する関数です
async function openRawTelemetryDrawer(initialTab) {
  // 有効な初期タブ指定があれば先に状態へ反映します
  if (initialTab) {
    // タブを切り替えます
    switchRawTelemetryTab(initialTab);
  } else {
    // 既定タブを表示状態へ揃えます
    switchRawTelemetryTab(appState.rawTelemetryTab || "commands");
  }
  // 共通ドロワーオープン関数でSCR-013を表示し初回データ取得を実行します
  await openDrawer("scr-013");
}

// @spec FN-AUT-136 INT-AUT-136 stopRawTelemetryAutoRefresh
// SCR-013ドロワー閉鎖または自動更新OFF時に定期ポーリングタイマーを確実に停止する関数です
function stopRawTelemetryAutoRefresh() {
  // タイマーが稼働中であれば解除してnullへ戻します
  if (appState.rawTelemetryTimerId !== null) {
    // インターバルタイマーを解除します
    clearInterval(appState.rawTelemetryTimerId);
    // 状態変数をクリアします
    appState.rawTelemetryTimerId = null;
  }
  // 自動更新セレクトが存在する場合はドロワー閉鎖時にOFFへ戻します
  const selEl = document.getElementById("raw-auto-refresh-select");
  // ドロワー非表示中に値が残っていればOFFへリセットします
  if (selEl && appState.activeDrawerId !== "scr-013") {
    // OFF値へ戻します
    selEl.value = "0";
  }
}

// @spec FN-AUT-137 INT-AUT-137 loadAndRenderRawTelemetry
// GET /api/v1/raw-telemetryを呼び出して取得結果を状態保存しSCR-013全体を再描画する関数です
async function loadAndRenderRawTelemetry() {
  // フィードバック表示要素を取得します
  const fbEl = document.getElementById("raw-fetch-feedback");
  // 取得中メッセージを表示します
  if (fbEl) {
    // 正常色へ戻します
    fbEl.className = "submit-feedback";
    // 取得中状態を表示します
    fbEl.textContent = "生データ収集プローブ実行中...";
  }
  // 読み取り専用生データ監視APIを呼び出します
  try {
    // 統合生データスナップショットを取得します
    const data = await apiFetchJson("/api/v1/raw-telemetry?sections=all&console_lines=300&command_limit=150");
    // クライアント状態へ最新スナップショットを保持します
    appState.rawTelemetry = data;
    // SCR-013の全領域を描画します
    renderRawTelemetryView(data);
    // 完了フィードバックを表示します
    if (fbEl) {
      // 正常色を設定します
      fbEl.className = "submit-feedback";
      // 取得完了メッセージを設定します
      fbEl.textContent = `最新取得完了 (${data.collected_at_jst || "-"})`;
    }
  } catch (err) {
    // エラー時のフィードバックを表示します
    if (fbEl) {
      // エラー色へ変更します
      fbEl.className = "submit-feedback is-error";
      // エラー詳細を表示します
      fbEl.textContent = err.message || "生データの取得に失敗しました";
    }
  }
}

// @spec FN-AUT-138 INT-AUT-138 renderRawTelemetryView
// 7軸真実性クロスチェックと5領域生データをXSSエスケープ・検索フィルタ付きで描画する関数です
function renderRawTelemetryView(data) {
  // 入力データが空の場合は何もしません
  if (!data || typeof data !== "object") {
    // 処理を終了します
    return;
  }
  // 検索キーワードを小文字で取得します
  const kwInput = document.getElementById("raw-search-input");
  // 正規化した検索語を取得します
  const kw = kwInput ? String(kwInput.value || "").trim().toLowerCase() : "";

  // 1. ヘッダーの実行スコープと最終収集時刻を更新します
  const scopePill = document.getElementById("raw-scope-pill");
  // 要素があればスコープ名を表示します
  if (scopePill) {
    // 実行スコープを設定します
    scopePill.textContent = `scope: ${data.execution_scope || "-"}`;
  }
  // 最終取得時刻ピルを更新します
  const collectedEl = document.getElementById("raw-collected-at");
  // 要素があればJST時刻を表示します
  if (collectedEl) {
    // 取得時刻を設定します
    collectedEl.textContent = `取得時刻: ${data.collected_at_jst || "-"}`;
  }

  // 2. 7軸真実性クロスチェック表を描画します
  const checksGrid = document.getElementById("raw-truth-checks-grid");
  // グリッド要素が存在する場合にカード群を生成します
  if (checksGrid) {
    // クロスチェック配列を取得します
    const checks = Array.isArray(data.truth_checks) ? data.truth_checks : [];
    // 各軸カードのHTMLを構築します
    checksGrid.innerHTML = checks
      .map((chk) => {
        // 判定ステータスを小文字クラス名へ変換します
        const stLower = String(chk.status || "UNAVAILABLE").toLowerCase();
        // クリック時に該当詳細タブへ遷移するカードHTMLを返却します
        return `<article class="raw-truth-card is-${escapeHtml(stLower)}" data-jump-tab="${escapeHtml(chk.target_tab || "ai")}">
          <div class="raw-truth-head">
            <span class="mono-num">${escapeHtml(chk.check_id || "-")}</span>
            <span class="raw-status-badge is-${escapeHtml(stLower)}">${escapeHtml(chk.status || "-")}</span>
          </div>
          <div class="raw-truth-label">${escapeHtml(chk.label || "-")}</div>
          <div class="raw-truth-kv"><strong>GUI主張:</strong> <span class="mono-num">${escapeHtml(chk.gui_claim || "-")}</span></div>
          <div class="raw-truth-kv"><strong>生根拠:</strong> <span class="mono-num">${escapeHtml(chk.raw_evidence || "-")}</span></div>
          <div class="raw-truth-detail">${escapeHtml(chk.detail || "")}</div>
        </article>`;
      })
      .join("");
    // 各カードクリックで該当タブへ誘導するイベントを付与します
    checksGrid.querySelectorAll(".raw-truth-card").forEach((cardEl) => {
      // クリック時にtarget_tabへ切り替えます
      cardEl.addEventListener("click", () => {
        // ジャンプ先タブ名を取得して切り替えます
        switchRawTelemetryTab(cardEl.getAttribute("data-jump-tab") || "ai");
      });
    });
  }

  // 3. 実実行コマンド台帳を描画します
  const cmdData = data.commands || {};
  // メタ情報要素を更新します
  const cmdMetaEl = document.getElementById("raw-commands-meta");
  // 要素が存在する場合
  if (cmdMetaEl) {
    // 台帳ファイルメタを表示します
    cmdMetaEl.textContent = `ファイル: ${cmdData.rel_path || "-"} | 記録件数: ${cmdData.total_entries || 0}件 | 最終更新: ${cmdData.mtime_jst || "-"}`;
  }
  // コマンドテーブルボディを更新します
  const cmdTbody = document.getElementById("raw-commands-tbody");
  // テーブル要素が存在する場合
  if (cmdTbody) {
    // コマンド配列から検索キーワード一致分を抽出します
    const entries = (Array.isArray(cmdData.entries) ? cmdData.entries : []).filter((row) => {
      // 検索語なしなら全件通過します
      if (!kw) { return true; }
      // 結合文字列で部分一致判定します
      return `${row.category || ""} ${row.command_raw || ""} ${row.stdout_raw || ""} ${row.stderr_raw || ""}`.toLowerCase().includes(kw);
    });
    // 行が存在しない場合の表示です
    if (entries.length === 0) {
      // 空メッセージ行を設定します
      cmdTbody.innerHTML = '<tr><td colspan="7">該当する実実行コマンド記録はありません。</td></tr>';
    } else {
      // 各コマンド行をエスケープ構築します
      cmdTbody.innerHTML = entries
        .map((row) => {
          // 出力有無を判定します
          const outCombined = [
            row.stdout_raw ? `[stdout]\n${row.stdout_raw}` : "",
            row.stderr_raw ? `[stderr]\n${row.stderr_raw}` : "",
          ].filter(Boolean).join("\n\n");
          // テーブル行HTMLを返却します
          return `<tr>
            <td class="mono-num">${escapeHtml(row.seq)}</td>
            <td class="mono-num">${escapeHtml(row.timestamp_jst || "-")}</td>
            <td><span class="micro-pill">${escapeHtml(row.category || "-")}</span></td>
            <td class="mono-num">${escapeHtml(row.status || "-")} / rc=${escapeHtml(row.returncode === null || row.returncode === undefined ? "-" : row.returncode)} / ${escapeHtml(row.duration_ms === null || row.duration_ms === undefined ? "-" : row.duration_ms + "ms")}</td>
            <td class="mono-num">${escapeHtml(row.pid || "-")}</td>
            <td class="mono-num raw-cmd-cell">${escapeHtml(row.command_raw || "-")}</td>
            <td>${outCombined ? `<details><summary>出力を表示 (${outCombined.length}文字)</summary><pre class="raw-inline-pre">${escapeHtml(outCombined)}</pre></details>` : "<span class='mono-sub'>なし</span>"}</td>
          </tr>`;
        })
        .join("");
    }
  }

  // 4. コンソール生出力ターミナルを描画します
  const conData = data.console || {};
  // 選択中チャネルフィルタを取得します
  const chSel = document.getElementById("raw-console-channel");
  // チャネル名を取得します
  const chFilter = chSel ? String(chSel.value || "all") : "all";
  // コンソール行配列を取得してチャネル・キーワードで絞り込みます
  const conLines = (Array.isArray(conData.lines) ? conData.lines : []).filter((ln) => {
    // チャネル一致確認です
    if (chFilter !== "all" && String(ln.channel || "") !== chFilter) { return false; }
    // 検索語一致確認です
    if (kw && !String(ln.raw_line || "").toLowerCase().includes(kw)) { return false; }
    // 一致した行を残します
    return true;
  });
  // メタ情報要素を更新します
  const conMetaEl = document.getElementById("raw-console-meta");
  // 要素が存在する場合
  if (conMetaEl) {
    // 行数とファイル更新時刻を表示します
    conMetaEl.textContent = `表示: ${conLines.length} / 総記録: ${conData.total_lines || 0}行 | 更新: ${conData.mtime_jst || "-"}`;
  }
  // コンソールターミナル表示要素を更新します
  const conPre = document.getElementById("raw-console-pre");
  // 要素が存在する場合
  if (conPre) {
    // 絞り込んだ行を改行結合してテキスト設定します（XSS安全なtextContent）
    conPre.textContent = conLines.length > 0 ? conLines.map((ln) => ln.raw_line).join("\n") : "該当するコンソール生出力はありません。";
    // Tail Followが有効なら最下部へ自動スクロールします
    const tailChk = document.getElementById("chk-raw-tail-follow");
    // チェックがオンの場合はスクロール位置を末尾に合わせます
    if (tailChk && tailChk.checked) {
      // 最下部へスクロールします
      conPre.scrollTop = conPre.scrollHeight;
    }
  }

  // 5. Docker生ステータス・諸条件を描画します
  const dockerView = document.getElementById("raw-docker-view");
  // 要素が存在する場合
  if (dockerView) {
    // Dockerデータオブジェクトを取得します
    const dData = data.docker || {};
    // プローブ証跡一覧をHTML化します
    const dProbesHtml = Object.entries(dData.probes || {})
      .map(([pKey, pMeta]) => `<div class="raw-probe-row"><span class="mono-num">${escapeHtml(pKey)}</span> <span class="raw-status-badge is-${escapeHtml(String(pMeta.status || "error").toLowerCase())}">${escapeHtml(pMeta.status || "-")}</span> <span class="mono-num">rc=${escapeHtml(pMeta.returncode)} ${escapeHtml(pMeta.duration_ms)}ms</span> <code class="mono-num">${escapeHtml(pMeta.executed_command || "-")}</code> ${pMeta.error_detail ? `<span class="submit-feedback is-error">${escapeHtml(pMeta.error_detail)}</span>` : ""}</div>`)
      .join("");
    // 各コンテナ詳細カードを検索フィルタ付きで生成します
    const containersHtml = (Array.isArray(dData.containers) ? dData.containers : [])
      .filter((c) => !kw || JSON.stringify(c).toLowerCase().includes(kw))
      .map((c) => {
        // 諸条件オブジェクトを取得します
        const cond = c.conditions || {};
        // 特権またはdocker.sock警告バッジを判定します
        const secAlert = cond.privileged || cond.docker_sock_mounted ? "is-mismatch" : "is-match";
        // コンテナカードHTMLを返却します
        return `<article class="raw-inspector-card">
          <div class="raw-card-head">
            <strong>${escapeHtml(c.name || c.short_id)} (${escapeHtml(c.short_id)})</strong>
            <span class="micro-pill">${escapeHtml(c.image || "-")}</span>
            <span class="raw-status-badge ${secAlert}">Privileged=${escapeHtml(cond.privileged)} · docker.sock=${escapeHtml(cond.docker_sock_mounted)}</span>
          </div>
          <div class="raw-kv-grid mono-num">
            <span>State: ${escapeHtml(c.state)} (${escapeHtml(c.status)})</span>
            <span>NetworkMode: ${escapeHtml(cond.network_mode || "-")}</span>
            <span>PidMode: ${escapeHtml(cond.pid_mode || "-")}</span>
            <span>User: ${escapeHtml(cond.user || "-")}</span>
            <span>CPU/Mem Stats: ${escapeHtml(c.stats && c.stats.CPUPerc ? `${c.stats.CPUPerc} / ${c.stats.MemUsage || "-"}` : "-")}</span>
            <span>EnvKeys: ${escapeHtml(Array.isArray(cond.env_keys) ? cond.env_keys.join(", ") : "-")}</span>
          </div>
          <details><summary>docker top (実稼働プロセス生出力)</summary><pre class="raw-inline-pre">${escapeHtml(c.top_raw || "(なし)")}</pre></details>
          <details><summary>docker inspect 諸条件・Mounts・生JSON</summary><pre class="raw-inline-pre">${escapeHtml(JSON.stringify(c.inspect_raw || {}, null, 2))}</pre></details>
        </article>`;
      })
      .join("");
    // Dockerセクション全体のHTMLを流し込みます
    dockerView.innerHTML = `
      <article class="raw-inspector-card">
        <h4>プローブ実行証跡・Dockerサマリー (稼働 ${escapeHtml(dData.running_count || 0)} / 全 ${escapeHtml(dData.total_count || 0)} 件)</h4>
        ${dProbesHtml || "<p class='mono-sub'>プローブ記録なし</p>"}
        <details><summary>docker ps -a --no-trunc 生出力</summary><pre class="raw-inline-pre">${escapeHtml(dData.ps_table_raw || "(取得なし)")}</pre></details>
      </article>
      ${containersHtml || "<article class='raw-inspector-card'><p class='mono-sub'>稼働中コンテナ詳細はありません。</p></article>"}
    `;
  }

  // 6. 生成AI・Git履歴・GitHub API鮮度インスペクタを描画します
  const aiView = document.getElementById("raw-ai-view");
  // 要素が存在する場合
  if (aiView) {
    // AI・Git・APIデータを取得します
    const aData = data.ai_and_git || {};
    // Git情報を取得します
    const gitObj = aData.git || {};
    // GitHub API情報を取得します
    const ghObj = aData.github_api || {};
    // 直近コミット行HTMLを生成します
    const commitsHtml = (Array.isArray(gitObj.recent_commits) ? gitObj.recent_commits : [])
      .filter((cm) => !kw || `${cm.short_hash} ${cm.subject} ${cm.author}`.toLowerCase().includes(kw))
      .map((cm) => `<tr><td class="mono-num">${escapeHtml(cm.short_hash)}</td><td class="mono-num">${escapeHtml(cm.committed_at)}</td><td>${escapeHtml(cm.phase_tag || "-")}</td><td>${escapeHtml(cm.subject)}</td></tr>`)
      .join("");
    // GitHub APIエンドポイント別テーブル行HTMLを生成します
    const ghRowsHtml = Object.entries(ghObj.entries || {})
      .map(([k, v]) => `<tr><td class="mono-num">${escapeHtml(k)}</td><td class="mono-num">${escapeHtml(v.last_fetched_at_jst || "-")}</td><td class="mono-num">${escapeHtml(v.age_seconds)}s (TTL ${escapeHtml(v.ttl_seconds)}s)</td><td class="mono-num">live=${escapeHtml(v.live_fetch_count)} / cache=${escapeHtml(v.cache_hit_count)}</td><td class="mono-num">${escapeHtml(v.last_item_count)}件 (${escapeHtml(v.last_duration_ms)}ms)</td><td>${escapeHtml(v.last_error || "なし")}</td></tr>`)
      .join("");
    // AIセクション全体のHTMLを描画します
    aiView.innerHTML = `
      <article class="raw-inspector-card">
        <h4>OS実PID照合・生成AI設定・状態ファイル鮮度</h4>
        <div class="raw-kv-grid mono-num">
          <span>実PID: ${escapeHtml((aData.live_pid || {}).pid || "-")} (生存=${escapeHtml((aData.live_pid || {}).alive)})</span>
          <span>実CLIフラグ: ${escapeHtml(JSON.stringify((aData.live_pid || {}).parsed_flags || {}))}</span>
          <span>state鮮度: ${escapeHtml((aData.state_freshness || {}).mtime_jst || "-")} (${escapeHtml((aData.state_freshness || {}).age_seconds)}s / sha256=${escapeHtml((aData.state_freshness || {}).sha256_prefix || "-")})</span>
          <span>最新ワーカーCLI: ${escapeHtml((aData.latest_worker_command || {}).command_raw || "(記録なし)")}</span>
        </div>
        <details><summary>OS実コマンドライン・daemon.pid.json・autonomous_config.json・daemon_state.json 生データ</summary><pre class="raw-inline-pre">${escapeHtml(JSON.stringify({ live_pid: aData.live_pid, pid_lock: aData.pid_lock, config_raw: aData.config_raw, state_raw: aData.state_raw }, null, 2))}</pre></details>
      </article>
      <article class="raw-inspector-card">
        <h4>GitHub API 実レスポンス時刻・キャッシュ鮮度</h4>
        <div class="table-wrap"><table class="env-table"><thead><tr><th>API対象</th><th>最終実取得時刻(JST)</th><th>経過秒 / TTL</th><th>live / cache回数</th><th>件数 / 所要</th><th>直近エラー</th></tr></thead><tbody>${ghRowsHtml || "<tr><td colspan='6'>GUIサーバー起動後のGitHub API取得実績はまだありません。</td></tr>"}</tbody></table></div>
      </article>
      <article class="raw-inspector-card">
        <h4>直近 git log -n 10・ブランチ (${escapeHtml(gitObj.branch || "-")})・作業ツリー差分 (${escapeHtml(gitObj.status_changed_count || 0)}件)</h4>
        <div class="table-wrap"><table class="env-table"><thead><tr><th>Hash</th><th>日時</th><th>フェーズ</th><th>コミット件名</th></tr></thead><tbody>${commitsHtml || "<tr><td colspan='4'>コミット履歴がありません。</td></tr>"}</tbody></table></div>
        <details><summary>git worktree list / git status --short 生出力</summary><pre class="raw-inline-pre">${escapeHtml((gitObj.worktree_list_raw || "") + "\n---\n" + (gitObj.status_short_raw || "(clean)"))}</pre></details>
      </article>
    `;
  }

  // 7. ホストPC生ステータスを描画します
  const hostBanner = document.getElementById("raw-host-scope-banner");
  // スコープ警告バナー要素を更新します
  const hData = data.host || {};
  // バナー要素が存在する場合
  if (hostBanner) {
    // コンテナ内警告メッセージの有無で表示制御します
    if (hData.scope_warning) {
      // バナーを表示して警告文を設定します
      hostBanner.hidden = false;
      hostBanner.textContent = hData.scope_warning;
    } else {
      // ホスト直接実行時は非表示とします
      hostBanner.hidden = true;
      hostBanner.textContent = "";
    }
  }
  // ホストビュー要素を更新します
  const hostView = document.getElementById("raw-host-view");
  // 要素が存在する場合
  if (hostView) {
    // CPU・メモリオブジェクトを取得します
    const cm = hData.cpu_memory || {};
    // プロセス一覧を検索語フィルタ付きで生成します
    const procRows = (Array.isArray(hData.processes) ? hData.processes : [])
      .filter((p) => !kw || `${p.pid} ${p.name || ""} ${p.user || ""} ${p.command || ""}`.toLowerCase().includes(kw))
      .map((p) => `<tr><td class="mono-num">${escapeHtml(p.pid)}</td><td class="mono-num">${escapeHtml(p.user || p.name || "-")}</td><td class="mono-num">${escapeHtml(p.cpu_percent === null || p.cpu_percent === undefined ? "-" : p.cpu_percent + "%")}</td><td class="mono-num">${escapeHtml(p.mem_mb !== undefined ? p.mem_mb + "MB" : (p.mem_percent !== undefined ? p.mem_percent + "%" : "-"))}</td><td class="mono-num raw-cmd-cell">${escapeHtml(p.command || "-")}</td></tr>`)
      .join("");
    // 外部接続一覧を生成します
    const extRows = (Array.isArray(hData.external_connections) ? hData.external_connections : [])
      .filter((c) => !kw || `${c.local} ${c.remote} ${c.state} ${c.pid || ""}`.toLowerCase().includes(kw))
      .map((c) => `<tr><td class="mono-num">${escapeHtml(c.proto)}</td><td class="mono-num">${escapeHtml(c.state)}</td><td class="mono-num">${escapeHtml(c.local)}</td><td class="mono-num">${escapeHtml(c.remote)}</td><td class="mono-num">${escapeHtml(c.pid || "-")}</td></tr>`)
      .join("");
    // LISTENポート一覧を生成します
    const listenRows = (Array.isArray(hData.listen_ports) ? hData.listen_ports : [])
      .filter((c) => !kw || `${c.local} ${c.state} ${c.pid || ""}`.toLowerCase().includes(kw))
      .map((c) => `<tr><td class="mono-num">${escapeHtml(c.proto)}</td><td class="mono-num">${escapeHtml(c.local)}</td><td class="mono-num">${escapeHtml(c.pid || "-")}</td></tr>`)
      .join("");
    // ホストプローブ証跡を生成します
    const hProbesHtml = Object.entries(hData.probes || {})
      .map(([k, v]) => `<div class="raw-probe-row"><span class="mono-num">${escapeHtml(k)}</span> <span class="raw-status-badge is-${escapeHtml(String(v.status || "error").toLowerCase())}">${escapeHtml(v.status || "-")}</span> <span class="mono-num">rc=${escapeHtml(v.returncode)} ${escapeHtml(v.duration_ms)}ms</span> <code class="mono-num">${escapeHtml(v.executed_command || "-")}</code></div>`)
      .join("");
    // ホストPCセクション全体のHTMLを描画します
    hostView.innerHTML = `
      <article class="raw-inspector-card">
        <h4>CPU・メモリ実測値 (${escapeHtml(hData.execution_scope || "-")})</h4>
        <div class="raw-kv-grid mono-num">
          <span>CPU利用率: ${escapeHtml(cm.cpu_percent === null || cm.cpu_percent === undefined ? "-" : cm.cpu_percent + "%")}</span>
          <span>メモリ使用: ${escapeHtml(cm.mem_used_mb || "-")} / ${escapeHtml(cm.mem_total_mb || "-")} MB (${escapeHtml(cm.mem_percent || "-")}%)</span>
          <span>LoadAvg: ${escapeHtml(Array.isArray(cm.load_avg) && cm.load_avg.length ? cm.load_avg.join(", ") : "-")}</span>
          <span>稼働秒数: ${escapeHtml(cm.uptime_seconds || "-")}</span>
        </div>
        ${hProbesHtml}
      </article>
      <article class="raw-inspector-card">
        <h4>外部通信接続 (非ループバック ESTABLISHED/SYN_SENT: ${escapeHtml((hData.external_connections || []).length)}件) & 待機ポート (LISTEN: ${escapeHtml((hData.listen_ports || []).length)}件)</h4>
        <div class="table-wrap"><table class="env-table"><thead><tr><th>Proto</th><th>状態</th><th>ローカル</th><th>外部宛先</th><th>PID</th></tr></thead><tbody>${extRows || "<tr><td colspan='5'>非ループバック外部接続は検出されませんでした。</td></tr>"}</tbody></table></div>
        <details><summary>LISTEN待機ポート一覧 (${escapeHtml((hData.listen_ports || []).length)}件) & ネットワーク生出力</summary><div class="table-wrap"><table class="env-table"><thead><tr><th>Proto</th><th>ローカル待機アドレス</th><th>PID</th></tr></thead><tbody>${listenRows || "<tr><td colspan='3'>LISTENポートなし</td></tr>"}</tbody></table></div><pre class="raw-inline-pre">${escapeHtml(hData.network_raw || "(生出力なし)")}</pre></details>
      </article>
      <article class="raw-inspector-card">
        <h4>稼働プロセス一覧（上位 ${escapeHtml(hData.processes_count || 0)} 件）</h4>
        <div class="table-wrap"><table class="env-table"><thead><tr><th>PID</th><th>User/Name</th><th>CPU</th><th>Mem</th><th>コマンドライン（マスク済み）</th></tr></thead><tbody>${procRows || "<tr><td colspan='5'>該当プロセスなし</td></tr>"}</tbody></table></div>
        <details><summary>OSシステム情報・プロセス生出力</summary><pre class="raw-inline-pre">${escapeHtml((hData.system_raw || "") + "\n---\n" + (hData.processes_raw || ""))}</pre></details>
      </article>
    `;
  }
}

// @spec FN-AUT-139 INT-AUT-139 exportRawTelemetryJson
// 取得済みのマスク済み生データスナップショットJSONをファイルとしてローカルダウンロード保存する関数です
function exportRawTelemetryJson() {
  // 未取得時はフィードバックを出して中断します
  if (!appState.rawTelemetry) {
    // フィードバック要素を取得します
    const fbEl = document.getElementById("raw-fetch-feedback");
    // 要素があれば案内を表示します
    if (fbEl) {
      // エラー色にします
      fbEl.className = "submit-feedback is-error";
      // 未取得メッセージを設定します
      fbEl.textContent = "保存対象の生データがまだ取得されていません。";
    }
    // 処理を中断します
    return;
  }
  // 整形済みJSON文字列からBlobを生成します
  const jsonText = JSON.stringify(appState.rawTelemetry, null, 2);
  // UTF-8 JSON Blobを作成します
  const blob = new Blob([jsonText], { type: "application/json;charset=utf-8" });
  // 一時ダウンロードURLを生成します
  const url = URL.createObjectURL(blob);
  // 一時アンカー要素を生成します
  const link = document.createElement("a");
  // タイムスタンプ付きファイル名を設定します
  const tsSafe = String(appState.rawTelemetry.collected_at_jst || "snapshot").replace(/[:+]/g, "-");
  // ダウンロード属性を設定します
  link.href = url;
  // 保存ファイル名を設定します
  link.download = `raw-telemetry-${tsSafe}.json`;
  // DOMへ一時追加してクリック起動します
  document.body.appendChild(link);
  // ダウンロードを発火します
  link.click();
  // DOMから一時アンカーを除去します
  document.body.removeChild(link);
  // オブジェクトURLを解放します
  URL.revokeObjectURL(url);
}

// @spec FN-AUT-140 INT-AUT-140 switchRawTelemetryTab
// SCR-013内の5領域タブ（commands/console/docker/ai/host）を切り替える関数です
function switchRawTelemetryTab(tabName) {
  // 許可タブ一覧を定義します
  const allowed = ["commands", "console", "docker", "ai", "host"];
  // 未知タブ名の場合は既定タブへフォールバックします
  const target = allowed.includes(tabName) ? tabName : "commands";
  // 現在選択中タブ状態を更新します
  appState.rawTelemetryTab = target;
  // タブボタンのアクティブ表示とaria-selectedを更新します
  document.querySelectorAll(".raw-tab-btn").forEach((btn) => {
    // 一致有無を判定します
    const active = btn.getAttribute("data-raw-tab") === target;
    // is-activeクラスを切り替えます
    btn.classList.toggle("is-active", active);
    // アクセシビリティ属性を更新します
    btn.setAttribute("aria-selected", active ? "true" : "false");
  });
  // タブパネルのhidden属性を切り替えます
  document.querySelectorAll(".raw-tab-panel").forEach((panel) => {
    // 対象タブ名に一致するパネルのみ表示します
    const show = panel.getAttribute("data-raw-panel") === target;
    // hidden属性を設定します
    panel.hidden = !show;
  });
}

// @spec FN-AUT-230 INT-AUT-230 openRawResetConfirmDialog
// SCR-013のインライン生ログ初期化確認バーを表示し対象選択を初期化する関数です
function openRawResetConfirmDialog(initialTarget) {
  // 確認バー要素を取得します
  const barEl = document.getElementById("raw-reset-confirm-bar");
  // 要素が存在しない場合は安全に終了します
  if (!barEl) return;
  // 対象セレクトボックス要素を取得します
  const selEl = document.getElementById("raw-reset-target");
  // 許可対象一覧を定義します
  const allowedTargets = ["all", "commands", "console"];
  // 初期対象値を正規化します
  const safeTarget = allowedTargets.includes(String(initialTarget || "")) ? String(initialTarget) : "all";
  // セレクトボックスが存在すれば初期値を設定します
  if (selEl) selEl.value = safeTarget;
  // 確認バーを表示状態にします
  barEl.hidden = false;
}

// @spec FN-AUT-231 INT-AUT-231 submitRawTelemetryReset
// SCR-013からPOST /api/v1/raw-telemetry/resetを呼び出してローカル生ログを初期化し再描画する関数です
async function submitRawTelemetryReset() {
  // 確認バー要素を取得します
  const barEl = document.getElementById("raw-reset-confirm-bar");
  // 対象セレクト要素を取得します
  const selEl = document.getElementById("raw-reset-target");
  // 実行ボタン要素を取得します
  const okBtn = document.getElementById("btn-raw-reset-confirm");
  // フィードバック表示要素を取得します
  const fbEl = document.getElementById("raw-fetch-feedback");
  // 送信する対象識別子を決定します
  const target = selEl && selEl.value ? String(selEl.value) : "all";
  // 二重送信防止のため実行ボタンを一時無効化します
  if (okBtn) okBtn.disabled = true;
  // API送信とUI反映を例外保護下で実行します
  try {
    // 厳格なconfirmed: true付きで生ログ初期化APIを呼び出します
    const res = await apiFetchJson("/api/v1/raw-telemetry/reset", {
      // POSTメソッドを指定します
      method: "POST",
      // JSONリクエスト本文を設定します
      body: JSON.stringify({ confirmed: true, target }),
    });
    // 確認バーを閉じます
    if (barEl) barEl.hidden = true;
    // 削除件数をフィードバック欄へ表示します
    if (fbEl) {
      // 削除済み配列長を算出します
      const delCount = Array.isArray(res.deleted_files) ? res.deleted_files.length : 0;
      // 正常完了メッセージを設定します
      fbEl.textContent = `生ログ初期化完了 (${target}: 削除 ${delCount}件)`;
    }
    // 初期化後の最新スナップショットを再取得して描画します
    await loadAndRenderRawTelemetry();
  } catch (err) {
    // 失敗時はエラーメッセージをフィードバック欄へ表示します
    if (fbEl) {
      // 例外メッセージを安全に表示します
      fbEl.textContent = `生ログ初期化失敗: ${err && err.message ? err.message : String(err)}`;
    }
  } finally {
    // 実行ボタンを再び有効化します
    if (okBtn) okBtn.disabled = false;
  }
}

// DOM構築完了後にGUIアプリケーションを初期化します
document.addEventListener("DOMContentLoaded", initAutonomousOpsGui);
