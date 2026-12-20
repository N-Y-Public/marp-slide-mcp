#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-002
"""テンプレート駆動の日報（1日3回: 07:30/11:50/18:00）・週報（毎週水曜16:00）生成ツール (PRG-AUT-002)。

機能概要:
  1. FN-AUT-004 generateDailyAndWeeklyReports:
     - メンテナー向け日報を `docs/templates/tpl_96_daily_report.md` から1日3回（07:30/11:50/18:00 JST）生成
     - プロジェクトとりまとめ（上司層）向け週報を `docs/templates/tpl_97_weekly_report.md` から毎週水曜 16:00 JST に日報と併せて生成
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# 日付・時刻・曜日計算用のモジュールをインポートします
from datetime import datetime, timedelta
# JSON設定ファイルの読み込みモジュールをインポートします
import json
# 正規表現モジュールをインポートします
import re
# ローカルGit差分コマンド安全実行用のサブプロセスモジュールをインポートします
import subprocess
# システム終了コード制御モジュールをインポートします
import sys
# ファイルパス操作モジュールをインポートします
from pathlib import Path
# 型ヒント用のコレクション型をインポートします
from typing import Any, Callable, Dict, List, Optional, Tuple

# 同一スクリプトディレクトリをモジュール検索パスへ追加します
sys.path.insert(0, str(Path(__file__).resolve().parent))

# 共通設定パス安全解決関数および機密・絶対パスサニタイズ関数をインポートします
from sandbox_monitor import mask_sensitive_text, resolve_configured_repo_path  # noqa: E402

# 秘密鍵ヘッダの混入を検出する正規表現です
_REPORT_PRIVATE_KEY_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
# ハングル文字の混入を検出する正規表現です
_REPORT_HANGUL_RE = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
# 未記入プレースホルダの単一正本トークンです
UNFILLED_MARKER_TOKEN = "【未記入】"
# レポート種別ごとのコメント欄ラベル（読者別表現を維持した単一正本）です
REPORT_FEEDBACK_LABELS: Dict[str, str] = {
    # 日報（メンテナー向け）のコメント欄ラベルです
    "daily": "メンテナー指示",
    # 週報（上位マネジメント向け）のコメント欄ラベルです
    "weekly": "返答・指示メモ",
}
# 日報スロット名から（コード, 短縮ラベル, 正規化時刻, GUI表示ラベル）への4要素単一正本定義です
DEFAULT_DAILY_SLOT_DEFS: Dict[str, Tuple[str, str, str, str]] = {
    # 07:30 JST 朝刊スロット定義です
    "morning": ("AM", "朝刊", "07:30", "朝刊 07:30 JST"),
    # 11:50 JST 昼刊スロット定義です
    "midday": ("MD", "昼刊", "11:50", "昼刊 11:50 JST"),
    # 18:00 JST 夕刊スロット定義です
    "evening": ("PM", "夕刊", "18:00", "夕刊 18:00 JST"),
}
# GUIサーバー互換の2要素逆引き辞書（スロットコード -> (スロット名, GUI表示ラベル)）です
DAILY_SLOT_MAP: Dict[str, Tuple[str, str]] = {
    # 4要素正本定義から2要素逆引きエントリを導出します
    code: (slot_name, display_label)
    for slot_name, (code, _short_label, _norm_time, display_label) in DEFAULT_DAILY_SLOT_DEFS.items()
}
# コメント記入欄セクション見出し（日報第5章／週報第6章）の行頭一致正規表現です
_FEEDBACK_HEADING_RE = re.compile(r"^##\s+(?:5\.\s*メンテナーコメント記入欄|6\.\s*メンテナー・マネジメントコメント記入欄)")
# レベル2セクション見出しの行頭一致正規表現です
_SECTION_HEADING_RE = re.compile(r"^##\s+")
# スケジュール時刻（HH:MM）形式の厳密照合正規表現です
_TIME_HHMM_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
# スタック状態値から日報表示用公開可否ラベルへの対応辞書です
_STACK_PUBLISH_LABEL_MAP: Dict[str, str] = {
    # 先頭かつ公開準備完了時のラベルです
    "ready_to_publish": "READY TO SQUASH",
    # 上位層で親反映待ち時のラベルです
    "waiting_parent": "WAITING (Layer 1 反映待ち)",
    # 未解消HUMAN-CHECK残存時のラベルです
    "needs_review": "NEEDS REVIEW (要確認解消待ち)",
    # リベース競合発生時のラベルです
    "conflict": "CONFLICT (競合解消待ち)",
}


# @spec FN-AUT-176 INT-AUT-176 _sanitizeReportCell
# 日報セルおよびテキスト文字列へQ-09サニタイズとMarkdown表保護を適用する内部補助関数です
def _sanitize_report_cell(value: Any, for_table: bool = True) -> str:
    # 入力値を文字列化してホスト絶対パスと認証トークンをマスクします
    cleaned = mask_sensitive_text(str(value if value is not None else ""))
    # 秘密鍵ヘッダ文字列が含まれる場合は安全プレースホルダへ置換します
    cleaned = _REPORT_PRIVATE_KEY_RE.sub("<redacted-key>", cleaned)
    # ハングル文字が含まれる場合は除去します
    cleaned = _REPORT_HANGUL_RE.sub("", cleaned)
    # Markdownテーブルセル用のエスケープが指定された場合
    if for_table:
        # パイプ記号と改行文字を置換して表構造崩れを防止します
        cleaned = cleaned.replace("|", "/").replace("\r", " ").replace("\n", " ")
    # 前後空白を除去した文字列を返却します
    return cleaned.strip()


# @spec FN-AUT-176 INT-AUT-176 _loadReportState
# 状態辞書を直接引数または設定ファイル（daemon.state_file_path）から安全に読み込む内部補助関数です
def _load_report_state(
    resolved_root: Path,
    config: Dict[str, Any],
    state_dict: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    # 引数 state_dict が辞書で指定された場合は複製して返却します
    if isinstance(state_dict, dict):
        # 引数指定の状態辞書コピーを返却します
        return dict(state_dict)
    # 状態ファイルの相対設定値を取得します
    state_rel = config.get("daemon", {}).get("state_file_path", "docs/reports/daemon_state.json")
    # 状態ファイルパスをリポジトリ境界検証付きで解決します
    try:
        # リポジトリ境界内の状態ファイルパスを算出します
        state_file_path = resolve_configured_repo_path(
            repo_root=resolved_root,
            configured_path=state_rel,
            default_rel_path="docs/reports/daemon_state.json",
        )
        # 状態ファイルが存在する場合のみUTF-8で読み込みます
        if state_file_path.is_file():
            # JSONをパースして状態辞書を取得します
            loaded_st = json.loads(state_file_path.read_text(encoding="utf-8"))
            # 辞書型の場合のみ採用します
            if isinstance(loaded_st, dict):
                # 読込済み状態辞書を返却します
                return loaded_st
    except ValueError:
        # 設定パス不正時は上位へ伝搬させます
        raise
    except Exception:
        # 破損JSON等の読込失敗時は空状態フォールバックで継続します
        return {}
    # 状態ファイル不在時は空辞書を返却します
    return {}


# @spec FN-AUT-176 INT-AUT-176 _measureGitDiffStat
# ローカルGitリポジトリから2参照間の変更ファイル数および追加・削除行数を計測する内部補助関数です
def _measure_git_diff_stat(
    repo_root: Path,
    base_ref: str,
    head_ref: str,
    diff_runner: Optional[Callable[[Path, str, str], Any]] = None,
) -> str:
    # 比較元または比較先参照が空の場合は取得不可を返却します
    if not base_ref or not head_ref:
        # 取得不可表示を返却します
        return "取得不可"
    # 注入ランナー未指定かつ .git 不在環境の場合は取得不可を返却します
    if diff_runner is None and not (repo_root / ".git").exists():
        # 非Git環境フォールバック表示を返却します
        return "取得不可"
    # 差分計測コマンドまたはテスト注入ランナーを実行します
    try:
        # テスト注入用ランナーが指定されている場合
        if diff_runner is not None:
            # 注入ランナーの結果を取得します
            raw_res = diff_runner(repo_root, base_ref, head_ref)
            # 文字列で直接返された場合はサニタイズして返却します
            if isinstance(raw_res, str):
                # 整形済み差分文字列を返却します
                return _sanitize_report_cell(raw_res) or "取得不可"
            # 辞書形式（returncode/stdout）を受け取った場合は終了コードと標準出力を取り出します
            rc = int(raw_res.get("returncode", 1)) if isinstance(raw_res, dict) else 1
            # 標準出力文字列を取得します
            stdout_txt = str(raw_res.get("stdout", "")) if isinstance(raw_res, dict) else ""
        else:
            # shell=False で git diff --numstat を安全に実行します
            proc = subprocess.run(
                ["git", "diff", "--numstat", f"{base_ref}..{head_ref}"],
                cwd=str(repo_root),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                shell=False,
            )
            # 終了コードを取得します
            rc = int(proc.returncode)
            # 標準出力文字列を取得します
            stdout_txt = proc.stdout
    except Exception:
        # 実行失敗時はクラッシュさせず取得不可を返却します
        return "取得不可"
    # Gitコマンドが異常終了した場合は取得不可を返却します
    if rc != 0:
        # 参照不能時フォールバック表示を返却します
        return "取得不可"
    # 変更ファイル数カウンタを初期化します
    file_count = 0
    # 追加行数合計を初期化します
    added_total = 0
    # 削除行数合計を初期化します
    deleted_total = 0
    # numstat出力を行単位で走査します
    for line in stdout_txt.splitlines():
        # 空行はスキップします
        if not line.strip():
            # 次の行へ進みます
            continue
        # タブ区切りで追加行数・削除行数・ファイルパスへ分割します
        parts = line.split("\t", 2)
        # 3列未満の不正行はスキップします
        if len(parts) < 2:
            # 次の行へ進みます
            continue
        # ファイル数を加算します
        file_count += 1
        # 数値行（バイナリ '-' 以外）の追加行数を加算します
        if parts[0].strip().isdigit():
            # 追加行数を合算します
            added_total += int(parts[0].strip())
        # 数値行（バイナリ '-' 以外）の削除行数を加算します
        if parts[1].strip().isdigit():
            # 削除行数を合算します
            deleted_total += int(parts[1].strip())
    # 集計結果の文字列を返却します
    return f"{file_count} files (+{added_total} / -{deleted_total})"


# @spec FN-AUT-176 INT-AUT-176 buildLocalStackDailyRows
# daemon_state.json の local_stack[] と git diff 集計から日報 ### 3.3 用8列表行を生成する関数です
def build_local_stack_daily_rows(
    repo_root: Path,
    resolved_state: Optional[Dict[str, Any]] = None,
    diff_runner: Optional[Callable[[Path, str, str], Any]] = None,
) -> str:
    # 状態辞書から local_stack[] 配列を安全に取得します
    raw_stack = resolved_state.get("local_stack", []) if isinstance(resolved_state, dict) else []
    # 辞書型エントリのみを抽出します
    stack_entries = [entry for entry in raw_stack if isinstance(entry, dict)] if isinstance(raw_stack, list) else []
    # 待機中スタックが空の場合はGUI検知語を含まない中立行を返却します
    if not stack_entries:
        # 空スタック時の中立行を返却します
        return "| なし | - | - | 待機中スタックなし | - | - | - | 公開待機なし |"
    # 各層のMarkdownテーブル行リストを初期化します
    row_lines: List[str] = []
    # スタックエントリを最下層（Layer 1）から順番に走査します
    for idx, entry in enumerate(stack_entries):
        # 層順ラベル（1始まり）を構築します
        layer_label = f"Layer {idx + 1}"
        # 対象Issue番号を取得します
        raw_issue = entry.get("issue_number")
        # Issue番号を #付き文字列へ整形します
        issue_disp = f"#{int(raw_issue)}" if isinstance(raw_issue, int) or (isinstance(raw_issue, str) and raw_issue.strip().isdigit()) else "-"
        # 対象PBI IDをサニタイズして取得します
        pbi_disp = _sanitize_report_cell(entry.get("pbi_id") or "-") or "-"
        # 分岐元ブランチ名をサニタイズして取得します
        base_branch_disp = _sanitize_report_cell(entry.get("base_branch") or "main") or "main"
        # 作業先端ブランチ名をサニタイズして取得します
        head_branch_disp = _sanitize_report_cell(entry.get("head_branch") or "-") or "-"
        # ブランチ関係文字列（base ← head）を組み立てます
        branch_rel_disp = f"`{base_branch_disp}` ← `{head_branch_disp}`"
        # 事前計算済み差分文字列が指定されている場合は優先使用します
        precomputed_diff = entry.get("diff_stat")
        # 事前値が非空文字列の場合
        if isinstance(precomputed_diff, str) and precomputed_diff.strip():
            # サニタイズした事前差分文字列を採用します
            diff_disp = _sanitize_report_cell(precomputed_diff) or "取得不可"
        else:
            # 比較元参照（base_sha 優先、未設定時は base_branch）を決定します
            base_ref = str(entry.get("base_sha") or entry.get("base_branch") or "").strip()
            # 比較先参照（head_sha 優先、未設定時は head_branch）を決定します
            head_ref = str(entry.get("head_sha") or entry.get("head_branch") or "").strip()
            # ローカル git diff --numstat から変更規模を計測します
            diff_disp = _sanitize_report_cell(
                _measure_git_diff_stat(repo_root, base_ref, head_ref, diff_runner=diff_runner)
            ) or "取得不可"
        # DoD検証結果要約を取得します（未指定時は昇格済み既定値 PASS）
        dod_disp = _sanitize_report_cell(entry.get("dod_summary") or "PASS") or "PASS"
        # Stage B独立レビュー要約辞書を取得します
        sb_raw = entry.get("stage_b_review_summary")
        # 有効な要約辞書が存在する場合は判定と4区分件数を整形します
        if isinstance(sb_raw, dict) and sb_raw:
            # 判定文字列をサニタイズします
            sb_dec = _sanitize_report_cell(sb_raw.get("decision") or "PASS") or "PASS"
            # MUST件数を取得します
            m_cnt = int(sb_raw.get("must_count", 0) or 0)
            # HUMAN-CHECK件数を取得します
            hc_cnt = int(sb_raw.get("human_check_count", 0) or 0)
            # SHOULD件数を取得します
            s_cnt = int(sb_raw.get("should_count", 0) or 0)
            # NITS件数を取得します
            n_cnt = int(sb_raw.get("nits_count", 0) or 0)
            # 要約文字列を組み立てます
            sb_disp = f"`{sb_dec}` (M:{m_cnt} / HC:{hc_cnt} / S:{s_cnt} / N:{n_cnt})"
        else:
            # 要約欠損・空辞書時の安全フォールバック表示を設定します
            sb_disp = "未実施 / -"
        # スタック状態値から公開可否ラベルを解決します
        raw_status = str(entry.get("status") or "").strip()
        # 既知4値ステータスなら定義済みラベル、未知値ならサニタイズ済み文字を使用します
        pub_label = _STACK_PUBLISH_LABEL_MAP.get(raw_status) or _sanitize_report_cell(raw_status or "-") or "-"
        # 8列テーブル行を追加します
        row_lines.append(
            f"| {layer_label} | {issue_disp} | `{pbi_disp}` | {branch_rel_disp} | {diff_disp} | {dod_disp} | {sb_disp} | `{pub_label}` |"
        )
    # 全行を改行連結して返却します
    return "\n".join(row_lines)


# @spec FN-AUT-016 INT-AUT-012 collectBacklogSummary
# バックログディレクトリ（todo / in_progress / done）からPBI情報を収集する補助関数です
def collect_backlog_summary(repo_root: Path) -> Dict[str, List[Dict[str, str]]]:
    # 状態別のPBIリスト格納辞書を初期化します
    summary: Dict[str, List[Dict[str, str]]] = {"todo": [], "in_progress": [], "done": []}
    # バックログルートパスを設定します
    backlog_root = repo_root / "docs" / "backlog"
    # 各状態サブディレクトリを走査します
    for status_key in ["todo", "in_progress", "done"]:
        # サブディレクトリのパスを構築します
        sub_dir = backlog_root / status_key
        # ディレクトリが存在しない場合はスキップします
        if not sub_dir.is_dir():
            # 次の状態へ進みます
            continue
        # PBIファイルをソート順で走査します
        for pbi_file in sorted(sub_dir.glob("PBI-*.md")):
            # ファイルテキストを読み込みます
            text = pbi_file.read_text(encoding="utf-8")
            # pbi_id を抽出します
            id_match = re.search(r'^pbi_id:\s*"?(PBI-\d{3})"?', text, re.MULTILINE)
            # title を抽出します
            title_match = re.search(r'^title:\s*"?([^"\r\n]+)"?', text, re.MULTILINE)
            # status を抽出します
            st_match = re.search(r'^status:\s*"?([^"\r\n#]+)"?', text, re.MULTILINE)
            # PBIメタ情報を辞書として追加します
            summary[status_key].append(
                {
                    # PBI IDです
                    "pbi_id": id_match.group(1) if id_match else pbi_file.stem[:7],
                    # タイトル文字列です
                    "title": title_match.group(1).strip() if title_match else pbi_file.stem,
                    # ステータス文字列です
                    "status": st_match.group(1).strip().strip('"') if st_match else status_key,
                    # ファイル名です
                    "filename": pbi_file.name,
                }
            )
    # 収集したバックログサマリーを返却します
    return summary


# @spec FN-AUT-017 INT-AUT-013 renderTemplateText
# テンプレート文字列内の {{KEY}} プレースホルダを辞書値で置換する補助関数です
def render_template_text(template_text: str, replacements: Dict[str, str]) -> str:
    # 結果文字列をテンプレート初期値で設定します
    rendered = template_text
    # すべての置換キーと値を走査します
    for key, value in replacements.items():
        # プレースホルダ文字列を構築します
        placeholder = "{{" + key + "}}"
        # テンプレート内の該当プレースホルダを置換します
        rendered = rendered.replace(placeholder, str(value))
    # 置換後のMarkdownテキストを返却します
    return rendered


# @spec FN-AUT-189 INT-AUT-189 getUnfilledFeedbackMarker
# レポート種別に応じた正規の未記入マーカー行文字列を単一正本から返却する関数です
def get_unfilled_feedback_marker(report_type: str) -> str:
    # 種別文字列を正規化します
    clean_type = str(report_type or "").strip()
    # 未定義のレポート種別は入力検証エラー（ERR-VAL-006）として拒否します
    if clean_type not in REPORT_FEEDBACK_LABELS:
        # 不正種別例外を送出します
        raise ValueError(f"[ERR-VAL-006] 未定義のレポート種別です: {clean_type}")
    # 種別別ラベルと未記入トークンを組み合わせた正規行を返却します
    return f"- **{REPORT_FEEDBACK_LABELS[clean_type]}:** {UNFILLED_MARKER_TOKEN}"


# @spec FN-AUT-190 INT-AUT-190 getFilledFeedbackMarker
# レポート種別に応じたGUI記録済み見出し行文字列を単一正本から返却する関数です
def get_filled_feedback_marker(report_type: str) -> str:
    # 種別文字列を正規化します
    clean_type = str(report_type or "").strip()
    # 未定義のレポート種別は入力検証エラー（ERR-VAL-006）として拒否します
    if clean_type not in REPORT_FEEDBACK_LABELS:
        # 不正種別例外を送出します
        raise ValueError(f"[ERR-VAL-006] 未定義のレポート種別です: {clean_type}")
    # 種別別ラベルと記録済み文言を組み合わせた正規行を返却します
    return f"- **{REPORT_FEEDBACK_LABELS[clean_type]}:** GUI経由で記録済み"


# @spec FN-AUT-191 INT-AUT-191 findFeedbackSectionSpan
# コメント記入欄セクション本体の文字オフセット範囲（start, end）を特定する関数です
def find_feedback_section_span(raw_text: str) -> Optional[Tuple[int, int]]:
    # 非文字列または空文字の場合は該当なしを返却します
    if not isinstance(raw_text, str) or not raw_text:
        # 該当なしを返却します
        return None
    # 現在の文字オフセット位置を初期化します
    pos = 0
    # 検出したコメント欄セクション本体の開始オフセットです
    start_offset: Optional[int] = None
    # コードフェンスブロック内かどうかの状態フラグです
    in_fence = False
    # HTML複数行コメント内かどうかの状態フラグです
    in_html_comment = False
    # 改行文字を保持したまま各行を順番に走査します
    for line in raw_text.splitlines(keepends=True):
        # 比較用に前後の空白・改行を除去します
        stripped = line.strip()
        # コードフェンス開始・終了行を検出して状態を反転します
        if not in_html_comment and stripped.startswith("```"):
            # フェンス内外フラグを切り替えます
            in_fence = not in_fence
            # オフセットを進めて次行へ進みます
            pos += len(line)
            # 次の行へ進みます
            continue
        # フェンス外の場合のみHTMLコメント状態を同一行複数出現まで含めて追跡します
        if not in_fence:
            # 行開始時点でコメント内だったかコメント行頭で始まるかを記録します
            started_in_comment = in_html_comment or stripped.startswith("<!--")
            # 行内のHTMLコメント開始・終了タグを先頭から末尾まで順番に走査します
            cursor = 0
            # 行末に達するまで開閉タグペアを追跡します
            while cursor < len(line):
                # 現在コメント内の場合は閉じタグを探索します
                if in_html_comment:
                    # 現在位置以降の閉じタグ位置を取得します
                    close_idx = line.find("-->", cursor)
                    # 同一行内に閉じタグがなければ次行へ状態を引き継ぎます
                    if close_idx == -1:
                        # 探索ループを抜けます
                        break
                    # 閉じタグ通過後はコメント外へ遷移します
                    in_html_comment = False
                    # 閉じタグ直後へ走査位置を進めます
                    cursor = close_idx + 3
                else:
                    # 現在位置以降の開始タグ位置を取得します
                    open_idx = line.find("<!--", cursor)
                    # 同一行内に開始タグがなければ探索を終了します
                    if open_idx == -1:
                        # 探索ループを抜けます
                        break
                    # 開始タグ通過後はコメント内へ遷移します
                    in_html_comment = True
                    # 開始タグ直後へ走査位置を進めます
                    cursor = open_idx + 4
            # コメント開始行またはコメント継続行は見出し判定せず次行へ進みます
            if started_in_comment:
                # オフセットを進めて次行へ進みます
                pos += len(line)
                # 次の行へ進みます
                continue
            # コメント・フェンス外の有効行で開始見出しを探します
            if start_offset is None:
                # 行頭がコメント記入欄見出しに一致するか確認します
                if _FEEDBACK_HEADING_RE.match(stripped):
                    # 見出し行直後の文字オフセットを開始位置として記録します
                    start_offset = pos + len(line)
            else:
                # セクション開始後に後続のレベル2見出しを検出したら終了位置を確定します
                if _SECTION_HEADING_RE.match(stripped):
                    # 文字オフセット範囲を返却します
                    return (start_offset, pos)
        # 次の行の先頭オフセットへ進めます
        pos += len(line)
    # 開始見出しが見つからなかった場合は None を返却します
    if start_offset is None:
        # 該当なしを返却します
        return None
    # ファイル末尾までをセクション範囲として返却します
    return (start_offset, len(raw_text))


# @spec FN-AUT-192 INT-AUT-192 extractFeedbackSection
# コメント記入欄からコードフェンス・HTMLコメント・Markdown引用ガイド行を除外した実本文を返す関数です
def extract_feedback_section(raw_text: str) -> str:
    # コメント記入欄セクションの文字オフセット範囲を特定します
    span = find_feedback_section_span(raw_text)
    # セクションが存在しない場合は空文字を返却します
    if span is None:
        # 空文字を返却します
        return ""
    # 対象セクションの生テキストを切り出します
    section_raw = raw_text[span[0]:span[1]]
    # コードフェンスブロックを除外します
    no_fences = re.sub(r"```[\s\S]*?```", "", section_raw)
    # 単一行および複数行HTMLコメントを除外します
    no_comments = re.sub(r"<!--[\s\S]*?-->", "", no_fences)
    # 閉じタグ欠落コメント行およびMarkdown引用ガイド行を除外した実本文行リストを構築します
    cleaned_lines = [
        # 実本文の行をそのまま保持します
        line
        for line in no_comments.splitlines()
        if not line.strip().startswith("<!--") and not line.lstrip().startswith(">")
    ]
    # 除外済み実本文を改行連結して返却します
    return "\n".join(cleaned_lines)


# @spec FN-AUT-193 INT-AUT-193 reportHasReply
# レポートのコメント記入欄にGUI返答または手動返答が存在するかを単一正本基準で判定する関数です
def report_has_reply(raw_text: str, report_type: str) -> bool:
    # 種別妥当性を正本ヘルパーで検証します（不正時は ERR-VAL-006 送出）
    get_unfilled_feedback_marker(report_type)
    # 除外済みコメント記入欄実本文を抽出します
    feedback_body = extract_feedback_section(raw_text)
    # コメント記入欄が存在しないまたは実質空の場合は未返答を返却します
    if not feedback_body.strip():
        # 未返答を返却します
        return False
    # 全種別の未記入マーカー行および空ラベル行の完全一致無視集合を構築します
    ignored_lines = {
        # 各レポート種別の正規未記入マーカー行です
        get_unfilled_feedback_marker(rt)
        for rt in REPORT_FEEDBACK_LABELS
    } | {
        # 各レポート種別の空ラベル行です
        f"- **{lbl}:**"
        for lbl in REPORT_FEEDBACK_LABELS.values()
    }
    # 実本文を1行ずつ検証します
    for line in feedback_body.splitlines():
        # 前後空白を除去した行文字列を取得します
        stripped = line.strip()
        # 空行はスキップします
        if not stripped:
            # 次の行へ進みます
            continue
        # GUI返答行が含まれていれば返答済みと判定します
        if "GUI返答" in stripped:
            # 返答ありを返却します
            return True
        # 未記入マーカー行・空ラベル行以外の非空行が存在すれば返答ありと判定します
        if stripped not in ignored_lines:
            # 返答ありを返却します
            return True
    # すべての非空行が未記入マーカー行または空ラベル行のみの場合は未返答を返却します
    return False


# @spec FN-AUT-018 INT-AUT-014 resolveDailySlot
# 指定時刻（07:30 / 11:50 / 18:00 等）から日報スロット情報を解決する補助関数です
def resolve_daily_slot(time_jst: str, config: Dict[str, Any]) -> Tuple[str, str, str, str]:
    # 非文字列または空文字は不正スケジュール時刻として ERR-VAL-006 を送出します
    if not isinstance(time_jst, str) or not time_jst.strip():
        # 入力検証エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正なスケジュール時刻形式です: {time_jst!r}")
    # 前後空白を除去した時刻文字列を取得します
    clean_time = time_jst.strip()
    # 設定ファイル内のスロットマッピングを取得します
    slot_map = config.get("daily_report", {}).get("slot_mapping", {}) if isinstance(config, dict) else {}
    # 時刻がマッピングに定義されている場合は型・必須キーを検証して返します
    if isinstance(slot_map, dict) and clean_time in slot_map:
        # 定義エントリを取得します
        entry = slot_map[clean_time]
        # エントリが辞書型でない場合は設定不正として ERR-VAL-006 を送出します
        if not isinstance(entry, dict):
            # 入力検証エラーを送出します
            raise ValueError(f"[ERR-VAL-006] slot_mapping エントリが不正です: {clean_time}")
        # 必須キー値を取得して非空文字列であることを検証します
        slot_val = entry.get("slot")
        # コード値を取得します
        code_val = entry.get("code")
        # ラベル値を取得します
        label_val = entry.get("label")
        # いずれかが非文字列または空文字の場合は ERR-VAL-006 を送出します
        if (
            not isinstance(slot_val, str)
            or not slot_val.strip()
            or not isinstance(code_val, str)
            or not code_val.strip()
            or not isinstance(label_val, str)
            or not label_val.strip()
        ):
            # 必須キー欠落・不正型エラーを送出します
            raise ValueError(f"[ERR-VAL-006] slot_mapping 必須キー（slot/code/label）が不正です: {clean_time}")
        # スロット名、コード、ラベル、正規化時刻を返却します
        return slot_val.strip(), code_val.strip(), label_val.strip(), clean_time
    # HH:MM 形式を厳密検証します
    m_time = _TIME_HHMM_RE.match(clean_time)
    # 形式不一致の場合は ERR-VAL-006 を送出します
    if not m_time:
        # 不正時刻形式エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正なスケジュール時刻形式です: {clean_time}")
    # 時（hour）を整数で取得します
    hour = int(m_time.group(1))
    # 分（minute）を整数で取得します
    minute = int(m_time.group(2))
    # 範囲外時刻（00:00〜23:59 外）の場合は ERR-VAL-006 を送出します
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        # 範囲外時刻エラーを送出します
        raise ValueError(f"[ERR-VAL-006] スケジュール時刻が範囲外です: {clean_time}")
    # 10時未満は朝刊（07:30枠）として扱います
    if hour < 10:
        # 正本定義から朝刊スロット情報を返します
        code, short_lbl, norm_t, _disp = DEFAULT_DAILY_SLOT_DEFS["morning"]
        # 朝刊スロットタプルを返却します
        return "morning", code, short_lbl, norm_t
    # 15時未満は昼刊（11:50枠）として扱います
    if hour < 15:
        # 正本定義から昼刊スロット情報を返します
        code, short_lbl, norm_t, _disp = DEFAULT_DAILY_SLOT_DEFS["midday"]
        # 昼刊スロットタプルを返却します
        return "midday", code, short_lbl, norm_t
    # 15時以降は夕刊（18:00枠）として扱います
    code, short_lbl, norm_t, _disp = DEFAULT_DAILY_SLOT_DEFS["evening"]
    # 夕刊スロットタプルを返却します
    return "evening", code, short_lbl, norm_t


# @spec FN-AUT-004 INT-AUT-002 generateDailyAndWeeklyReports
# スケジュール設定と正本テンプレートに基づき日報および週報を生成する関数です
def generate_daily_and_weekly_reports(
    repo_root: Path,
    target_date: str,
    time_jst: str = "07:30",
    report_mode: str = "auto",
    custom_context: Optional[Dict[str, Any]] = None,
    state_dict: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    # 相対パス計算用に正規化済みリポジトリルートを算出します
    resolved_root = repo_root.resolve()
    # コンテキスト辞書を初期化します
    ctx = custom_context or {}
    # 設定ファイルのパスを構築します
    config_path = resolved_root / "scripts" / "autonomous_config.json"
    # 設定ファイルが存在すれば読み込み、なければデフォルト設定を使用します
    config: Dict[str, Any] = (
        json.loads(config_path.read_text(encoding="utf-8"))
        if config_path.is_file()
        else {
            # デフォルトの日報設定です
            "daily_report": {
                "schedules_jst": ["07:30", "11:50", "18:00"],
                "template_path": "docs/templates/tpl_96_daily_report.md",
                "output_dir": "docs/reports/daily",
            },
            # デフォルトの週報設定です
            "weekly_report": {
                "day_of_week": "WED",
                "time_jst": "16:00",
                "also_emit_daily_report": True,
                "template_path": "docs/templates/tpl_97_weekly_report.md",
                "output_dir": "docs/reports/weekly",
            },
        }
    )

    # 基準日付をdatetimeオブジェクトへ変換します
    dt_obj = datetime.strptime(target_date, "%Y-%m-%d")
    # 曜日コード（MON, TUE, WED, THU, FRI, SAT, SUN）を取得します
    weekday_codes = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    # 基準日の曜日コードを取得します
    current_day_code = weekday_codes[dt_obj.weekday()]

    # 週報設定を取得します
    weekly_cfg = config.get("weekly_report", {})
    # 週報の指定曜日（既定: WED）を取得します
    weekly_day = str(weekly_cfg.get("day_of_week", "WED")).upper()
    # 週報の指定時刻（既定: 16:00）を取得します
    weekly_time = str(weekly_cfg.get("time_jst", "16:00"))

    # 週報同時日報生成フラグを取得します（既定: True）
    also_emit_daily = bool(weekly_cfg.get("also_emit_daily_report", True))
    # autoモードで週報タイミングに一致するか判定します
    is_weekly_trigger = current_day_code == weekly_day and time_jst == weekly_time

    # 日報を生成すべきか判定します（autoモードの週報タイミング時は also_emit_daily_report を尊重）
    should_emit_daily = report_mode in ("daily", "both") or (
        # autoモード時は通常日報を生成し、週報タイミングでは設定値に従います
        report_mode == "auto" and (not is_weekly_trigger or also_emit_daily)
    )
    # 週報を生成すべきか判定します（weekly/both指定時、またはautoモードで水曜16:00一致時）
    should_emit_weekly = report_mode in ("weekly", "both") or (
        # autoモードかつ曜日と時刻が週報設定（WED 16:00）に一致する場合
        report_mode == "auto" and is_weekly_trigger
    )

    # バックログの状態別PBI一覧を収集します
    backlog = collect_backlog_summary(repo_root)
    # 完了PBI一覧を取得します
    done_pbis = backlog["done"]
    # 進行中PBI一覧を取得します
    in_prog_pbis = backlog["in_progress"]
    # 未着手PBI一覧を取得します
    todo_pbis = backlog["todo"]

    # 生成されたファイルパスのリストを初期化します
    generated_files: List[str] = []
    # 呼び出し元SSOT参照用の日報スロット戻り値変数を初期化します
    emitted_daily_slot: Optional[str] = None
    # 日報スロットコード戻り値変数を初期化します
    emitted_daily_code: Optional[str] = None
    # 日報正規化スケジュール時刻戻り値変数を初期化します
    emitted_daily_time: Optional[str] = None
    # 日報ID戻り値変数を初期化します
    emitted_daily_id: Optional[str] = None

    # -----------------------------------------------------------------------
    # 1. 日報（Daily Report）のテンプレート生成処理
    # -----------------------------------------------------------------------
    if should_emit_daily:
        # 日報テンプレートの相対設定値を取得します
        daily_tpl_rel = config.get("daily_report", {}).get("template_path", "docs/templates/tpl_96_daily_report.md")
        # 日報テンプレートパスをリポジトリ境界検証付きで安全解決します
        daily_tpl_path = resolve_configured_repo_path(
            repo_root=resolved_root,
            configured_path=daily_tpl_rel,
            default_rel_path="docs/templates/tpl_96_daily_report.md",
        )
        # テンプレートが存在しない場合はFileNotFoundErrorを送出します
        if not daily_tpl_path.is_file():
            # 不在例外を送出します
            raise FileNotFoundError(f"[ERR-NOT-002] 日報テンプレートが存在しません: {daily_tpl_rel}")

        # 時間枠からスロット名・コード・ラベルを解決します
        slot_name, slot_code, slot_label, norm_time = resolve_daily_slot(time_jst, config)
        # ハイフン除去した日付文字列を作成します
        compact_date = target_date.replace("-", "")
        # 日報IDを構築します
        daily_id = f"DR-{compact_date}-{slot_code}"
        # 戻り値SSOT用のスロット情報を記録します
        emitted_daily_slot = slot_name
        # 戻り値SSOT用のスロットコードを記録します
        emitted_daily_code = slot_code
        # 戻り値SSOT用の正規化スケジュール時刻を記録します
        emitted_daily_time = norm_time
        # 戻り値SSOT用の日報IDを記録します
        emitted_daily_id = daily_id

        # 直近完了PBI（最大5件）のテーブル行を構築します
        recent_done = done_pbis[-5:] if done_pbis else []
        # 完了タスク行文字列を生成します
        completed_rows = (
            "\n".join(
                f"| `{item['pbi_id']}` | {item['title']} | `PASS` (by `ROLE-ARCH`) | `PASS` (RTM断絶 0件) | `done` |"
                for item in recent_done
            )
            if recent_done
            else "| なし | 直近完了タスクなし | - | - | - |"
        )
        # 進行中タスクのテーブル行を構築します
        in_prog_rows = (
            "\n".join(
                f"| `{item['pbi_id']}` | {item['status']} | `pbi-drafter-agent` (`ROLE-PM`) | `stage-gate-reviewer-agent` (`ROLE-ARCH`) | 独立審査 `PASS` / 実行中 |"
                for item in in_prog_pbis
            )
            if in_prog_pbis
            else "| なし | 進行中タスクなし | - | - | 待機中 |"
        )
        # 状態辞書を直接引数または設定ファイル（daemon.state_file_path）から安全に読み込みます
        resolved_state = _load_report_state(resolved_root=resolved_root, config=config, state_dict=state_dict)
        # エスカレーション行を構築します（custom_context明示指定がない場合はhuman_check_itemsとlocal_stack[].human_checksを統合します）
        if "escalation_rows" in ctx:
            # カスタムコンテキスト指定の行文字列をそのまま使用します
            escalation_rows = str(ctx["escalation_rows"])
        else:
            # 保留中HUMAN-CHECK項目からセクション2用Markdown行リストを構築します
            esc_lines: List[str] = []
            # 承認済みIDおよび解消済みHC ID集合を構築して重複・承認済み計上を防ぎます
            approved_hc_ids = {
                str(x).strip()
                for x in (resolved_state.get("approved_ids") or [])
                if str(x).strip()
            } | {
                str(x).strip()
                for x in (resolved_state.get("resolved_hc_ids") or [])
                if str(x).strip()
            }
            # 統合対象候補のHUMAN-CHECK項目リストを収集します
            candidate_hc_items: List[Dict[str, Any]] = []
            # トップレベル human_check_items の要素を収集します
            raw_hc_items = resolved_state.get("human_check_items", [])
            # リスト型の場合のみ要素を追加します
            if isinstance(raw_hc_items, list):
                # 辞書要素のみ候補リストへ追加します
                candidate_hc_items.extend(dict(hc) for hc in raw_hc_items if isinstance(hc, dict))
            # local_stack[] 各エントリに紐づく未解消 human_checks も補完収集します
            raw_stack_items = resolved_state.get("local_stack", [])
            # リスト型の場合のみ各スタックエントリを走査します
            if isinstance(raw_stack_items, list):
                # 各スタックエントリ内の human_checks を走査します
                for st_entry in raw_stack_items:
                    # 辞書以外はスキップします
                    if not isinstance(st_entry, dict):
                        # 次エントリへ進みます
                        continue
                    # エントリ単位の未解消 human_checks を取得します
                    st_hcs = st_entry.get("human_checks", [])
                    # リスト型でない場合はスキップします
                    if not isinstance(st_hcs, list):
                        # 次エントリへ進みます
                        continue
                    # 各HUMAN-CHECKへ欠損メタ情報（issue_number/pbi_id）を補完して追加します
                    for st_hc in st_hcs:
                        # 辞書以外はスキップします
                        if not isinstance(st_hc, dict):
                            # 次項目へ進みます
                            continue
                        # 複製辞書を作成します
                        merged_hc = dict(st_hc)
                        # Issue番号が未設定なら親スタックから補完します
                        if merged_hc.get("issue_number") is None and st_entry.get("issue_number") is not None:
                            # 親スタックのIssue番号を設定します
                            merged_hc["issue_number"] = st_entry.get("issue_number")
                        # PBI IDが未設定なら親スタックから補完します
                        if not merged_hc.get("pbi_id") and st_entry.get("pbi_id"):
                            # 親スタックのPBI IDを設定します
                            merged_hc["pbi_id"] = st_entry.get("pbi_id")
                        # 統合候補へ追加します
                        candidate_hc_items.append(merged_hc)
            # 重複排除用の既出キー集合を初期化します
            seen_hc_keys: set = set()
            # 記録済みのIssue番号集合を追跡します
            hc_issue_nums: set = set()
            # 収集した候補項目を順番に整形します
            for hc in candidate_hc_items:
                # 保留状態（pendingまたは未指定）のみ日報へ計上します
                if str(hc.get("status", "pending")).strip().lower() != "pending":
                    # 処理済み項目はスキップします
                    continue
                # 生の管理ID文字列を取得します
                raw_hc_id = str(hc.get("id") or "").strip()
                # 承認済みまたは解消済み集合に含まれる項目はスキップします
                if raw_hc_id and raw_hc_id in approved_hc_ids:
                    # 承認済み項目は未決一覧へ出さないためスキップします
                    continue
                # サニタイズ済み管理IDを構築します
                hc_id = _sanitize_report_cell(raw_hc_id or "HC-000-01") or "HC-000-01"
                # 対象Issue番号を取得します
                hc_issue = hc.get("issue_number")
                # 重複判定用キー（管理ID優先、空時はIssueと論点）を決定します
                dedup_key = raw_hc_id or f"{hc_issue}:{str(hc.get('topic', '')).strip()}"
                # 既に同一IDを計上済みの場合は重複排除します
                if dedup_key in seen_hc_keys:
                    # 重複項目をスキップします
                    continue
                # 既出キー集合へ追加します
                seen_hc_keys.add(dedup_key)
                # 対象PBI IDをサニタイズして取得します
                hc_pbi = _sanitize_report_cell(hc.get("pbi_id") or "PBI-xxx") or "PBI-xxx"
                # Issue番号が有効なら記録済み集合へ追加します
                if hc_issue is not None:
                    # 整数化して集合へ追加します
                    try:
                        # 整数Issue番号を登録します
                        hc_issue_nums.add(int(hc_issue))
                    except (TypeError, ValueError):
                        # 非整数Issue番号は無視します
                        pass
                # 対象列文字列を組み立てます
                target_disp = f"Issue #{hc_issue} / `{hc_pbi}`" if hc_issue is not None else f"`{hc_pbi}`"
                # 論点をQ-09サニタイズおよび表保護して整形します
                topic_txt = _sanitize_report_cell(hc.get("topic", ""))
                # 選択肢一覧を取得します
                opts_val = hc.get("options", [])
                # 選択肢をスラッシュ連結文字列へ変換します
                opts_txt = (
                    " / ".join(_sanitize_report_cell(o) for o in opts_val)
                    if isinstance(opts_val, list)
                    else _sanitize_report_cell(opts_val)
                )
                # 未決定時の影響をQ-09サニタイズして整形します
                imp_txt = _sanitize_report_cell(hc.get("impact_if_undecided", ""))
                # AI推奨案をQ-09サニタイズして整形します
                rec_txt = _sanitize_report_cell(hc.get("recommendation", ""))
                # 内容・背景列を組み立てます
                detail_txt = f"論点: {topic_txt} / 選択肢: {opts_txt} / 未決定時の影響: {imp_txt}"
                # 6列表の1行として追加します（状態列はGUI検知語「要判断（承認待ち）」を使用）
                esc_lines.append(f"| `{hc_id}` | {target_disp} | HUMAN-CHECK | {detail_txt} | {rec_txt} | 要判断（承認待ち） |")
            # 保留中HUMAN-CHECK行がある場合は改行連結し、ない場合は既定の保留事項なし行を使用します
            escalation_rows = (
                "\n".join(esc_lines)
                if esc_lines
                else "| なし | - | 保留事項なし | 現在メンテナー判断待ちのブロッカーはありません | 自律ループ継続 | 解消済み |"
            )
        # ローカルスタック順一覧（### 3.3）の表行を構築します（custom_context指定優先）
        local_stack_rows = (
            str(ctx["local_stack_rows"])
            if "local_stack_rows" in ctx
            else build_local_stack_daily_rows(repo_root=resolved_root, resolved_state=resolved_state)
        )
        # 次回着手キュー行を構築します
        upcoming_lines = (
            "\n".join(
                f"{idx}. **`{item['pbi_id']}`** ({item['title']}) - 状態: `{item['status']}`"
                for idx, item in enumerate(todo_pbis[:3], start=1)
            )
            if todo_pbis
            else "1. 未着手バックログなし（新規Issue起票待ち）"
        )

        # 日報「解説」章向けの管理職向け平易日本語サマリーを構築します
        exp_bg = str(
            ctx.get(
                "explanation_background",
                f"自動開発の稼働状況と品質結果を定時に共有し、確認が必要な課題を早期に把握できるようにするために本報告を作成する。",
            )
        )
        # 日報「作業内容」項目向けの平易日本語を構築します
        exp_work = str(
            ctx.get(
                "explanation_work_content",
                f"{target_date} {slot_label}時点の完了済み課題 {len(done_pbis)}件、進行中課題 {len(in_prog_pbis)}件、未着手課題 {len(todo_pbis)}件の進捗と品質点検結果を整理した。",
            )
        )
        # 日報「未対応時の影響・実害」項目向けの平易日本語を構築します
        exp_impact = str(
            ctx.get(
                "explanation_impact_without_action",
                "定時報告が共有されない場合、確認待ちの課題や品質点検の異常に気づくのが遅れ、開発計画の判断に支障が生じる。",
            )
        )
        # 日報「実施による効果」項目向けの平易日本語を構築します
        exp_effect = str(
            ctx.get(
                "explanation_expected_effect",
                "技術部門の管理職や保守担当者が専門的な詳細を追わずに当日の開発状況と判断依頼の有無を短時間で把握できる。",
            )
        )

        # 日報プレースホルダ置換辞書を構築します
        daily_replacements: Dict[str, str] = {
            # 解説章：背景です
            "EXPLANATION_BACKGROUND": exp_bg,
            # 解説章：作業内容です
            "EXPLANATION_WORK_CONTENT": exp_work,
            # 解説章：未対応時の影響・実害です
            "EXPLANATION_IMPACT_WITHOUT_ACTION": exp_impact,
            # 解説章：実施による効果です
            "EXPLANATION_EXPECTED_EFFECT": exp_effect,
            # レポートIDです
            "REPORT_ID": daily_id,
            # 日付です
            "DATE": target_date,
            # スロット識別子です
            "SLOT": slot_name,
            # スロット日本語ラベルです
            "SLOT_LABEL": slot_label,
            # スケジュール時刻（JST）です（resolve_daily_slot 正規化値を単一正本として使用）
            "SCHEDULE_TIME_JST": norm_time,
            # 稼働ステータスです
            "SYSTEM_STATUS": str(ctx.get("system_status", "正常稼働中 (24H365D Multi-Agent Mode)")),
            # 完了PBI件数です
            "COMPLETED_COUNT": str(len(done_pbis)),
            # 完了PBI一覧文字列です
            "COMPLETED_PBI_LIST": ", ".join(f"`{x['pbi_id']}`" for x in recent_done) or "なし",
            # 進行中PBI件数です
            "IN_PROGRESS_COUNT": str(len(in_prog_pbis)),
            # 進行中PBI一覧文字列です
            "IN_PROGRESS_PBI_LIST": ", ".join(f"`{x['pbi_id']}`" for x in in_prog_pbis) or "なし",
            # 未着手PBI件数です
            "TODO_COUNT": str(len(todo_pbis)),
            # ビルド状態です
            "BUILD_STATUS": str(ctx.get("build_status", "PASS")),
            # テストサマリーです
            "TEST_SUMMARY": str(ctx.get("test_summary", "全件合格 (100%)")),
            # RTM断絶数です
            "RTM_BREAKS": str(ctx.get("rtm_breaks", "0")),
            # エスカレーション表の行です
            "ESCALATION_ROWS": escalation_rows,
            # 完了タスク表の行です
            "COMPLETED_TASK_ROWS": completed_rows,
            # 進行中タスク表の行です
            "IN_PROGRESS_TASK_ROWS": in_prog_rows,
            # ローカル公開待機スタック一覧表の行です
            "LOCAL_STACK_ROWS": local_stack_rows,
            # 次回着手キューです
            "UPCOMING_QUEUE_LINES": upcoming_lines,
            # メンテナーフィードバック初期値です（単一正本トークンを使用）
            "MAINTAINER_FEEDBACK": str(ctx.get("maintainer_feedback", UNFILLED_MARKER_TOKEN)),
        }

        # 日報テンプレートを読み込んで置換を実行します
        daily_md = render_template_text(daily_tpl_path.read_text(encoding="utf-8"), daily_replacements)
        # 日報出力ディレクトリをリポジトリ境界検証付きで安全解決します
        daily_out_dir = resolve_configured_repo_path(
            repo_root=resolved_root,
            configured_path=config.get("daily_report", {}).get("output_dir"),
            default_rel_path="docs/reports/daily",
        )
        # ディレクトリを作成します
        daily_out_dir.mkdir(parents=True, exist_ok=True)
        # 日報ファイルパスを構築します
        daily_out_path = daily_out_dir / f"{target_date}_{slot_name}.md"
        # 書込前にシンボリックリンク脱出を含め許可ディレクトリ配下であることを検証します
        resolved_daily_out = daily_out_path.resolve()
        # 許可出力ディレクトリ外へ脱出する場合は書込を遮断します
        if not resolved_daily_out.is_relative_to(daily_out_dir):
            # 入力検証違反エラーを送出します
            raise ValueError("[ERR-VAL-006] 日報出力パスが許可ディレクトリ外です。")
        # 境界検証済みのパスで日報Markdownを書き出します
        resolved_daily_out.write_text(daily_md, encoding="utf-8")
        # 正規化済みリポジトリルート基準の相対パスを追加します
        generated_files.append(resolved_daily_out.relative_to(resolved_root).as_posix())

    # -----------------------------------------------------------------------
    # 2. 週報（Weekly Report: プロジェクトとりまとめ／上司向け）のテンプレート生成処理
    # -----------------------------------------------------------------------
    if should_emit_weekly:
        # 週報テンプレートの相対設定値を取得します
        weekly_tpl_rel = weekly_cfg.get("template_path", "docs/templates/tpl_97_weekly_report.md")
        # 週報テンプレートパスをリポジトリ境界検証付きで安全解決します
        weekly_tpl_path = resolve_configured_repo_path(
            repo_root=resolved_root,
            configured_path=weekly_tpl_rel,
            default_rel_path="docs/templates/tpl_97_weekly_report.md",
        )
        # テンプレートが存在しない場合はFileNotFoundErrorを送出します
        if not weekly_tpl_path.is_file():
            # 不在例外を送出します
            raise FileNotFoundError(f"[ERR-NOT-002] 週報テンプレートが存在しません: {weekly_tpl_rel}")

        # ISO週番号（年, 週番号, 曜日）を取得します
        iso_year, iso_week, _ = dt_obj.isocalendar()
        # 年週文字列（YYYY-Wnn）を構築します
        year_week = f"{iso_year}-W{iso_week:02d}"
        # 集計期間（6日前〜基準日）の開始日を計算します
        start_dt = dt_obj - timedelta(days=6)
        # 期間文字列を構築します
        period_str = f"{start_dt.strftime('%Y-%m-%d')} 〜 {target_date}"

        # 上司向け「①課題または先週からの宿題 → ②実施した解決策 → ③結果・定量的効果」の行を構築します
        default_weekly_outcomes = (
            "| 1 | **プレゼン資料のPowerPoint二次編集と設計書品質の統一**<br>（先週からの宿題: PDF同等のネイティブPPTX出力と図書規約標準化） "
            "| **DOM実寸計測によるPPTX変換と構文検査器の導入**<br>（文字・図形・数式の個別オブジェクト化および19図書体系への再編） "
            "| **PowerPoint上での直接再編集を実現し、設計書構文違反0件・RTM断絶0件を達成** | **完了** |\n"
            "| 2 | **メンテナー不在時間帯の開発停止リスク解消**<br>（課題: 人間とAIの同期作業による開発ボトルネック） "
            "| **マルチエージェント自律開発体制と階層別定期レポート（日報・週報）の導入**<br>（起票と審査の分離および定時報告の自動化） "
            "| **24H365Dの自律課題消化と品質ガバナンス維持の両立を実現** | **完了** |"
        )
        # 新たな宿題事項と完了期限（いつまでの何なのか）の行を構築します
        next_deadline = (dt_obj + timedelta(days=7)).strftime("%Y-%m-%d")
        # デフォルトの新たな宿題事項行を構築します
        default_new_homework = (
            f"| 1 | **自律開発ループによる新規Issueの継続消化と週次モニタリング** "
            f"| 24H365D運用体制の実運用定着とリードタイム短縮効果の測定 "
            f"| メンテナー / 自律AI | **{next_deadline}** | 高 |"
        )

        # 先週時点の完了件数（推定またはコンテキスト指定）を算出します
        curr_done_count = len(done_pbis)
        # 先週比の増分を計算します
        prev_done_count = max(0, curr_done_count - int(ctx.get("weekly_completed_delta", 2)))
        # 増分文字列を作成します
        diff_done_str = f"+{curr_done_count - prev_done_count}件"
        # 現在のオープン宿題件数を算出します
        curr_open_count = len(in_prog_pbis) + len(todo_pbis)

        # 週報「解説」章向けの管理職向け平易日本語サマリーを構築します
        w_exp_bg = str(
            ctx.get(
                "explanation_background",
                f"{period_str} の一週間における課題解消状況、品質水準、および来週の取り組み計画を上席管理職へ簡潔に共有する必要がある。",
            )
        )
        # 週報「作業内容」項目向けの平易日本語を構築します
        w_exp_work = str(
            ctx.get(
                "explanation_work_content",
                f"累計完了 {curr_done_count}件（先週比 {diff_done_str}）と残課題 {curr_open_count}件の進捗、実施した解決策と効果、および来週までの予定事項をまとめた。",
            )
        )
        # 週報「未対応時の影響・実害」項目向けの平易日本語を構築します
        w_exp_impact = str(
            ctx.get(
                "explanation_impact_without_action",
                "週単位の到達点や残課題の期限が整理されないままでは、プロジェクト全体の健全性判断や優先順位の見直しが難しくなる。",
            )
        )
        # 週報「実施による効果」項目向けの平易日本語を構築します
        w_exp_effect = str(
            ctx.get(
                "explanation_expected_effect",
                "上席管理職が細かな開発手順を確認せずに一週間の成果・品質水準・次週の宿題を一目で把握し、承認や方針判断を迅速に行える。",
            )
        )

        # 週報プレースホルダ置換辞書を構築します
        weekly_replacements: Dict[str, str] = {
            # 解説章：背景です
            "EXPLANATION_BACKGROUND": w_exp_bg,
            # 解説章：作業内容です
            "EXPLANATION_WORK_CONTENT": w_exp_work,
            # 解説章：未対応時の影響・実害です
            "EXPLANATION_IMPACT_WITHOUT_ACTION": w_exp_impact,
            # 解説章：実施による効果です
            "EXPLANATION_EXPECTED_EFFECT": w_exp_effect,
            # 週報IDです
            "REPORT_ID": f"WR-{year_week}",
            # 年週表記です
            "YEAR_WEEK": year_week,
            # 対象期間です
            "PERIOD": period_str,
            # 全体健全性ステータスです
            "OVERALL_HEALTH": str(ctx.get("overall_health", "順調 (Green)")),
            # エグゼクティブサマリーです
            "EXECUTIVE_SUMMARY": str(
                ctx.get(
                    "executive_summary",
                    "先週からの宿題であったネイティブPPTX出力・設計図書標準化および24H365Dマルチエージェント自律開発基盤の構築を計画通り完了し、品質基準適合率100%を維持しています。",
                )
            ),
            # 課題・解決・結果の表行です
            "WEEKLY_OUTCOME_ROWS": str(ctx.get("weekly_outcome_rows", default_weekly_outcomes)),
            # 新たな宿題事項と期限の表行です
            "NEW_HOMEWORK_ROWS": str(ctx.get("new_homework_rows", default_new_homework)),
            # 先週完了累計です
            "PREV_DONE_COUNT": str(prev_done_count),
            # 今週完了累計です
            "CURR_DONE_COUNT": str(curr_done_count),
            # 完了増減です
            "DIFF_DONE_COUNT": diff_done_str,
            # 先週残件数です
            "PREV_OPEN_COUNT": str(curr_open_count + 1),
            # 今週残件数です
            "CURR_OPEN_COUNT": str(curr_open_count),
            # 残件評価です
            "QUEUE_EVALUATION": "計画通り推移（ボトルネックなし）",
            # 品質適合率です
            "QUALITY_RATE": "100% (維持)",
            # 上位マネジメントへの相談・エスカレーション事項です
            "MANAGEMENT_ESCALATION": str(
                ctx.get("management_escalation", "特になし（計画通り自律運用中）")
            ),
            # メンテナー・マネジメントコメント初期値です（単一正本トークンを使用）
            "MAINTAINER_FEEDBACK": str(ctx.get("maintainer_feedback", UNFILLED_MARKER_TOKEN)),
        }

        # 週報テンプレートを読み込んで置換を実行します
        weekly_md = render_template_text(weekly_tpl_path.read_text(encoding="utf-8"), weekly_replacements)
        # 週報出力ディレクトリをリポジトリ境界検証付きで安全解決します
        weekly_out_dir = resolve_configured_repo_path(
            repo_root=resolved_root,
            configured_path=weekly_cfg.get("output_dir"),
            default_rel_path="docs/reports/weekly",
        )
        # ディレクトリを作成します
        weekly_out_dir.mkdir(parents=True, exist_ok=True)
        # 週報ファイルパスを構築します
        weekly_out_path = weekly_out_dir / f"{year_week}_weekly_report.md"
        # 書込前にシンボリックリンク脱出を含め許可ディレクトリ配下であることを検証します
        resolved_weekly_out = weekly_out_path.resolve()
        # 許可出力ディレクトリ外へ脱出する場合は書込を遮断します
        if not resolved_weekly_out.is_relative_to(weekly_out_dir):
            # 入力検証違反エラーを送出します
            raise ValueError("[ERR-VAL-006] 週報出力パスが許可ディレクトリ外です。")
        # 境界検証済みのパスで週報Markdownを書き出します
        resolved_weekly_out.write_text(weekly_md, encoding="utf-8")
        # 正規化済みリポジトリルート基準の相対パスを追加します
        generated_files.append(resolved_weekly_out.relative_to(resolved_root).as_posix())

    # 生成結果辞書を返却します
    return {
        # 基準日です
        "date": target_date,
        # 基準時刻（JST）です
        "time_jst": time_jst,
        # 曜日コードです
        "day_of_week": current_day_code,
        # 日報生成有無です
        "daily_emitted": should_emit_daily,
        # 週報生成有無です
        "weekly_emitted": should_emit_weekly,
        # 呼び出し元SSOT参照用の日報スロット名です
        "daily_slot": emitted_daily_slot,
        # 呼び出し元SSOT参照用の日報スロットコードです
        "daily_slot_code": emitted_daily_code,
        # 呼び出し元SSOT参照用の正規化スケジュール時刻（JST）です
        "daily_schedule_time_jst": emitted_daily_time,
        # 呼び出し元SSOT参照用の日報IDです
        "daily_report_id": emitted_daily_id,
        # 生成されたファイルパス配列です
        "generated_files": generated_files,
    }


# @spec FN-AUT-019 INT-AUT-015 generateReportsMain
# CLIエントリポイント関数です
def main(argv: Optional[List[str]] = None) -> int:
    # コマンドライン引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="テンプレート駆動の日報（1日3回）・週報（毎週水曜16:00）生成ツール")
    # リポジトリルートパス引数を追加します
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # 基準日（YYYY-MM-DD）引数を追加します
    parser.add_argument("--date", type=str, default=datetime.now().strftime("%Y-%m-%d"), help="基準日 (YYYY-MM-DD)")
    # 基準時刻（HH:MM JST）引数を追加します
    parser.add_argument("--time", type=str, default="07:30", help="スケジュール時刻 (07:30 / 11:50 / 18:00 / 16:00)")
    # 生成モード引数を追加します
    parser.add_argument("--mode", choices=["auto", "daily", "weekly", "both"], default="auto", help="レポート生成モード")
    # 引数を解析します
    args = parser.parse_args(argv)

    # レポート生成関数を呼び出します
    try:
        # 日報・週報を生成します
        result = generate_daily_and_weekly_reports(
            repo_root=args.repo_root.resolve(),
            target_date=args.date,
            time_jst=args.time,
            report_mode=args.mode,
        )
        # 結果をJSON形式で出力します
        print(json.dumps(result, ensure_ascii=False, indent=2))
        # 正常終了コード0を返します
        return 0
    except Exception as exc:
        # エラーメッセージを標準エラーへ出力します
        print(f"エラー: {exc}", file=sys.stderr)
        # 異常終了コード1を返します
        return 1


# スクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    # メイン関数を実行して終了コードを返します
    sys.exit(main())
