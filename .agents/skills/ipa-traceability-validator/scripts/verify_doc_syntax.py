#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""設計図書 記述構文検査器 (PRG-DOC-001)。

機能概要:
  docs/ 配下の設計図書のうち、Frontmatter に doc_standard キーを持つ図書だけを対象に、
  03_documentation_standard.md と 04_id_numbering_rules.md の規約への適合を検査する。
  さらに画面仕様書 (DOC-DD-007) に対しては tpl_07_screen_specification.md を正本スキーマとした
  必須項目網羅、静的SVG安全性・部品ID双方向一致、方向付き画面遷移タプル双方向一致、
  および実GUI実装とのクロスチェックを Fail-Closed で実行する。
  違反は固有のエラーコード付きで報告し、違反時1、規約・入力異常時2を返す。
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# JSON出力用モジュールをインポートします
import json
# 正規表現モジュールをインポートします
import re
# 終了コード制御用モジュールをインポートします
import sys
# XML解析モジュール（SVG静的構造検証用）をインポートします
import xml.etree.ElementTree as ET
# パス操作用モジュールをインポートします
from pathlib import Path
# 型ヒント用の型をインポートします
from typing import Any, Dict, List, Optional, Set, Tuple

# リポジトリの scripts/ ディレクトリを検索パスへ追加して SSOT モジュールを読み込みます
_SCRIPTS_DIR = str(Path(__file__).resolve().parents[4] / "scripts")
# 検索パスに未登録の場合のみ追加します
if _SCRIPTS_DIR not in sys.path:
    # scriptsディレクトリを検索パス先頭へ挿入します
    sys.path.insert(0, _SCRIPTS_DIR)

# ID採番規則・Q-09衛生・規約表動的読込を単一正本モジュールから読み込みます
from validation_rules_ssot import (  # noqa: E402
    FIXED_SUB,
    HOST_PATH_PATTERN as PATH_PATTERN,
    ID_PATTERN,
    IGNORED_IDS,
    LEDGER_KINDS,
    NO_SUB,
    OWNER_TIERS,
    TIERS,
    judge_id,
    read_rule_table,
)

# ---------------------------------------------------------------------------
# 定数の定義
# ---------------------------------------------------------------------------
# Frontmatter の必須キー（9種）を定義します
FM_KEYS = ["id", "title", "doc_type", "version", "status", "date", "author", "doc_standard", "tags"]
# doc_type に使用できる値の集合を定義します
DOC_TYPES = {"charter", "standard", "requirements", "basic_design", "detail_design", "test", "traceability", "template", "index"}
# status に使用できる値の集合を定義します
STATUSES = {"Draft", "Review", "Approved", "Deprecated"}
# 第1章の固定見出し（レベルと本文）の一覧を定義します
CH1_HEADINGS = [(1, "1 本書の位置づけ"), (2, "1.1 目的"), (2, "1.2 記述対象"), (2, "1.3 記述対象外と参照先"), (2, "1.4 改版履歴")]
# Obsidianリンクの正規表現を定義します（テーブル内のエスケープ \| にも対応）
WIKILINK_PATTERN = re.compile(r"\[\[([^\]|#]*)(?:#([^\]|\\]*))?(?:\\?\|[^\]]*)?\]\]")
# docs内図書へのMarkdown相対リンクの正規表現を定義します
MDLINK_PATTERN = re.compile(r"\]\((?!https?://|mailto:|#)[^)\s]*\.md(?:#[^)]*)?\)")
# インラインコードの正規表現を定義します
INLINE_CODE_PATTERN = re.compile(r"`[^`]*`")
# 検査対象外とするdocs直下のサブディレクトリ名の集合を定義します
EXCLUDED_DIRS = {"backlog", "legacy"}
# ワイヤーフレームSVGファイルサイズの上限バイト数（512KB）を定義します
MAX_SVG_BYTES = 524288
# Markdown画像リンク抽出用の共通正規表現を定義します
MD_IMAGE_LINK_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
# ワイヤーフレームSVG格納先の基準相対ディレクトリを定義します（SSOT）
WIREFRAME_REL_DIR = "./assets/wireframes"
# 画面仕様書雛形に必須となるワイヤーフレーム画像プレースホルダパスを導出します
WIREFRAME_PLACEHOLDER_PATH = f"{WIREFRAME_REL_DIR}/scr-nnn.svg"
# 遷移図Mermaidブロックで必須となる先頭宣言行を定義します
STATE_DIAGRAM_HEADER = "stateDiagram-v2"
# SVG部品ID双方向比較を抑止する致命エラーコード接頭辞を定義します
SVG_FATAL_ERROR_CODES = ("[SCR-SVG-MISSING]", "[SCR-SVG-UNSAFE]")
# 直後に正規表現リテラルが開始し得るJavaScript予約語集合を定義します
JS_REGEX_PREFIX_KEYWORDS = {
    "return",
    "case",
    "throw",
    "typeof",
    "void",
    "delete",
    "in",
    "instanceof",
    "new",
    "of",
    "yield",
    "await",
    "do",
    "else",
}
# 非部品操作の許可対象部品ID予約語（閉じた集合・HC-085-03案A）を定義します
ALLOWED_NON_COMPONENT_TARGETS = {"SYSTEM", "KEY:Escape", "KEY:PageNext", "OVERLAY"}
# SVG許可名前空間を定義します
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
# 画面ID書式の正規表現を定義します
SCREEN_ID_RE = re.compile(r"^SCR-\d{3,4}$")
# 画面部品ID書式の正規表現を定義します
COMPONENT_ID_RE = re.compile(r"^SCR-\d{3,4}-C\d{2}$")
# 遷移ID書式の正規表現を定義します
TRN_ID_RE = re.compile(r"^TRN-\d{3,4}$")
# SVG内の禁止URIスキームを検出する正規表現を定義します
FORBIDDEN_URI_RE = re.compile(r"(?:javascript|vbscript|data)\s*:", re.IGNORECASE)
# CSS内の @import 宣言を検出する正規表現を定義します
CSS_IMPORT_RE = re.compile(r"@import\b", re.IGNORECASE)
# CSS内の url(...) 参照を抽出する正規表現を定義します
CSS_URL_RE = re.compile(r"url\(\s*['\"]?([^)'\"]*)['\"]?\s*\)", re.IGNORECASE)


# @spec FN-DOC-003 INT-DOC-003 parseFrontmatter
# Frontmatter を解析し、キー辞書と本文開始行番号（0始まり）を返す関数です
def parse_frontmatter(lines: List[str]) -> Tuple[Dict[str, str], int]:
    # 先頭が区切り線でなければ Frontmatter なしとして返します
    if not lines or lines[0].strip() != "---":
        # 空辞書と本文開始位置0を返却します
        return {}, 0
    # 終端の区切り線を探索します
    for end in range(1, len(lines)):
        # 終端の区切り線が見つかった場合の処理です
        if lines[end].strip() == "---":
            # キーと値の辞書を初期化します
            data: Dict[str, str] = {}
            # Frontmatter内の各行を走査します
            for row in lines[1:end]:
                # トップレベルの「キー: 値」形式の行を判定します
                matched = re.match(r"^([A-Za-z_]+):\s*(.*)$", row)
                # 一致した場合のみ辞書へ登録します
                if matched:
                    # 値の前後の引用符と空白を除去して登録します
                    data[matched.group(1)] = matched.group(2).strip().strip('"').strip("'")
            # 辞書と本文開始位置を返却します
            return data, end + 1
    # 終端が見つからない場合は Frontmatter なしとして返します
    return {}, 0


# @spec FN-DOC-004 INT-DOC-004 computeFenceFlags
# 各行がフェンスドコードブロック内かどうかのフラグ列を返す関数です
def compute_fence_flags(lines: List[str], start: int) -> List[bool]:
    # 全行分のフラグを False で初期化します
    flags = [False] * len(lines)
    # コードブロック内かどうかの状態を初期化します
    in_fence = False
    # 本文開始行以降を走査します
    for idx in range(start, len(lines)):
        # フェンス行の場合の処理です
        if lines[idx].lstrip().startswith(("```", "~~~")):
            # フェンス行自体もコード扱いにします
            flags[idx] = True
            # フェンス状態を反転します
            in_fence = not in_fence
        else:
            # 通常行は現在のフェンス状態を記録します
            flags[idx] = in_fence
    # フラグ列を返却します
    return flags


# @spec FN-DOC-005 INT-DOC-005 listHeadings
# 図書の見出し本文（番号付き文字列）の一覧を返す関数です
def list_headings(path: Path) -> List[str]:
    # 図書を行に分割します
    lines = path.read_text(encoding="utf-8").splitlines()
    # 本文開始位置を取得します
    _, start = parse_frontmatter(lines)
    # コードブロック内判定を取得します
    flags = compute_fence_flags(lines, start)
    # 見出し本文を格納するリストを初期化します
    result: List[str] = []
    # 本文行を走査します
    for idx in range(start, len(lines)):
        # コードブロック外の見出し行を判定します
        matched = re.match(r"^#{1,6} (.*)$", lines[idx])
        # 見出し行であれば本文を追加します
        if matched and not flags[idx]:
            # 見出し本文を追加します
            result.append(matched.group(1).strip())
    # 見出し一覧を返却します
    return result


# @spec FN-DOC-032 INT-DOC-032 extractMermaidBlocks
# 指定行範囲から同一フェンス記号対で閉じられたMermaidブロック一覧と異常フラグを抽出する関数です
def extract_mermaid_blocks(lines: List[str], start: int, end: int) -> Tuple[List[List[str]], bool]:
    # 抽出したMermaidブロック一覧を初期化します
    blocks: List[List[str]] = []
    # 現在収集中のブロック行リストを初期化します
    current_lines: List[str] = []
    # フェンス文字（バッククォートまたはチルダ）を初期化します
    fence_char = ""
    # フェンス開始記号の長さを初期化します
    fence_len = 0
    # 現在ブロックがMermaidかどうかのフラグを初期化します
    in_mermaid = False
    # 未閉じまたは異種フェンス終了の異常フラグを初期化します
    has_error = False
    # 指定範囲の各行を順に走査します
    for idx in range(start, end):
        # 前後空白を除いた行文字列を取得します
        stripped = lines[idx].strip()
        # フェンス外の場合は開始フェンスを判定します
        if not fence_char:
            # 開始フェンス（長さ3以上の同一記号）を照合します
            open_m = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
            # 開始フェンスに一致した場合の処理です
            if open_m:
                # 開始記号文字列を取得します
                marker = open_m.group(1)
                # 記号文字を記録します
                fence_char = marker[0]
                # 記号長を記録します
                fence_len = len(marker)
                # 言語指定の最初のトークンを小文字で取得します
                info_tokens = open_m.group(2).strip().lower().split()
                # Mermaidブロック開始かどうかを判定します
                in_mermaid = bool(info_tokens) and info_tokens[0] == "mermaid"
                # 収集バッファを初期化します
                current_lines = []
            # 次の行へ進みます
            continue
        # フェンス内の場合は終了フェンスを判定します
        close_m = re.match(r"^(`{3,}|~{3,})\s*$", stripped)
        # 終了フェンス候補行に一致した場合の処理です
        if close_m:
            # 終了記号文字列を取得します
            close_marker = close_m.group(1)
            # 同一記号かつ開始長以上であれば正常終了とします
            if close_marker[0] == fence_char and len(close_marker) >= fence_len:
                # Mermaidブロックであれば結果一覧へ追加します
                if in_mermaid:
                    # 収集した行リストを登録します
                    blocks.append(current_lines)
                # フェンス状態をリセットします
                fence_char = ""
                # フェンス長をリセットします
                fence_len = 0
                # Mermaidフラグをリセットします
                in_mermaid = False
                # 収集バッファをリセットします
                current_lines = []
                # 次の行へ進みます
                continue
            # 異種記号フェンスで閉じようとしたMermaidブロックは異常扱いとします
            if in_mermaid:
                # フェンス異常フラグを立てます
                has_error = True
        # Mermaidブロック内の本文行を記録します
        if in_mermaid:
            # 元のインデントを保って追加します
            current_lines.append(lines[idx])
    # 範囲終端までMermaidブロックが閉じられていなければ異常とします
    if fence_char and in_mermaid:
        # 未閉じ異常フラグを立てます
        has_error = True
    # ブロック一覧と異常フラグを返却します
    return blocks, has_error


# @spec FN-DOC-033 INT-DOC-033 stripJsComments
# 文字列リテラルと正規表現リテラルを保護しつつJavaScriptのコメントを空白置換する関数です
def strip_js_comments(js_text: str, keep_only_screen_literals: bool = False) -> str:
    # 出力文字バッファを初期化します
    out: List[str] = []
    # 入力文字列の長さを取得します
    length = len(js_text)
    # 走査位置を初期化します
    idx = 0
    # 直前の非空白文字を記録します
    last_sig = ""
    # 直前の識別子語を記録します
    last_word = ""
    # 文字列末尾まで1文字ずつ走査します
    while idx < length:
        # 現在文字を取得します
        ch = js_text[idx]
        # 次文字を取得します（末尾なら空文字）
        nxt = js_text[idx + 1] if idx + 1 < length else ""
        # 単一行コメント開始の判定です
        if ch == "/" and nxt == "/":
            # 改行直前までコメントとして読み飛ばします
            idx += 2
            # 改行が出るまで空白へ置換します
            while idx < length and js_text[idx] != "\n":
                # 空白を出力します
                out.append(" ")
                # 次位置へ進めます
                idx += 1
            # 次のループへ進みます
            continue
        # ブロックコメント開始の判定です
        if ch == "/" and nxt == "*":
            # 開始2文字を空白へ置換します
            out.append("  ")
            # 位置を2文字進めます
            idx += 2
            # 終端記号まで走査します
            while idx < length:
                # 終端記号を検出したら終了します
                if js_text[idx] == "*" and idx + 1 < length and js_text[idx + 1] == "/":
                    # 終端2文字を空白へ置換します
                    out.append("  ")
                    # 位置を2文字進めます
                    idx += 2
                    # ループを抜けます
                    break
                # 改行は行番号維持のためそのまま保持します
                out.append("\n" if js_text[idx] == "\n" else " ")
                # 次位置へ進めます
                idx += 1
            # 次のループへ進みます
            continue
        # 文字列リテラルまたはテンプレートリテラルの判定です
        if ch in ("'", '"', "`"):
            # 開始引用符を保持します
            quote = ch
            # 文字列トークン収集バッファを初期化します
            lit_buf: List[str] = [ch]
            # 次位置へ進めます
            idx += 1
            # 閉じ引用符まで保護して収集します
            while idx < length:
                # 文字列内文字を取得します
                sch = js_text[idx]
                # バックスラッシュエスケープを2文字まとめて保護します
                if sch == "\\" and idx + 1 < length:
                    # エスケープ2文字をそのまま収集します
                    lit_buf.append(js_text[idx : idx + 2])
                    # 位置を2文字進めます
                    idx += 2
                    # 次の文字へ進みます
                    continue
                # 単一/二重引用符は改行で強制リセットして破綻を防ぎます
                if quote != "`" and sch == "\n":
                    # 改行を収集します
                    lit_buf.append(sch)
                    # 次位置へ進めます
                    idx += 1
                    # 保護状態を抜けます
                    break
                # 文字をそのまま収集します
                lit_buf.append(sch)
                # 次位置へ進めます
                idx += 1
                # 閉じ引用符に到達したら終了します
                if sch == quote:
                    # 保護状態を抜けます
                    break
            # 収集したリテラル文字列を結合します
            lit_text = "".join(lit_buf)
            # 遷移先抽出モードでは画面IDリテラル以外を空文字列へ置換し誤検知を防ぎます
            if keep_only_screen_literals:
                # 閉じ引用符付きの画面ID文字列（"scr-nnn" 等）かどうかを判定します
                inner = lit_text[1:-1] if len(lit_text) >= 2 and lit_text[-1] == quote else ""
                # 画面IDリテラルのみそのまま保持し、それ以外は空リテラルへ置換します（SCREEN_ID_RE再利用でSSOT化）
                out.append(lit_text if SCREEN_ID_RE.fullmatch(inner.upper()) else f"{quote}{quote}")
            else:
                # 通常モードではリテラルをそのまま保持します
                out.append(lit_text)
            # 直前の有意文字を引用符として記録します
            last_sig = quote
            # 識別子状態をクリアします
            last_word = ""
            # 次のループへ進みます
            continue
        # 正規表現リテラル開始候補を直前トークンから判定します
        if ch == "/" and (
            last_sig == ""
            or last_sig in "(=,[!&|?:;{}~+-*%"
            or last_word in JS_REGEX_PREFIX_KEYWORDS
        ):
            # 開始スラッシュを出力します
            out.append(ch)
            # 次位置へ進めます
            idx += 1
            # 文字クラス内フラグを初期化します
            in_class = False
            # 正規表現終端または改行まで保護して出力します
            while idx < length:
                # 正規表現内文字を取得します
                rch = js_text[idx]
                # バックスラッシュエスケープを2文字まとめて保護します
                if rch == "\\" and idx + 1 < length:
                    # エスケープ2文字を出力します
                    out.append(js_text[idx : idx + 2])
                    # 位置を2文字進めます
                    idx += 2
                    # 次の文字へ進みます
                    continue
                # 改行に到達したら安全リセットして破綻を防ぎます
                if rch == "\n":
                    # 改行を出力します
                    out.append(rch)
                    # 次位置へ進めます
                    idx += 1
                    # 保護状態を抜けます
                    break
                # 文字クラス開始を検知します
                if rch == "[":
                    # 文字クラス内フラグを立てます
                    in_class = True
                elif rch == "]":
                    # 文字クラス内フラグを降ろします
                    in_class = False
                # 文字をそのまま出力します
                out.append(rch)
                # 次位置へ進めます
                idx += 1
                # 文字クラス外の終端スラッシュで終了します
                if rch == "/" and not in_class:
                    # 後続の正規表現フラグ文字をそのまま消費します
                    while idx < length and js_text[idx].isalpha():
                        # フラグ文字を出力します
                        out.append(js_text[idx])
                        # 次位置へ進めます
                        idx += 1
                    # 保護状態を抜けます
                    break
            # 直前の有意文字を終端スラッシュとして記録します
            last_sig = "/"
            # 識別子状態をクリアします
            last_word = ""
            # 次のループへ進みます
            continue
        # 通常文字をそのまま出力します
        out.append(ch)
        # 識別子構成文字であれば直前語へ蓄積します
        if ch.isalnum() or ch in ("_", "$"):
            # 直前文字も識別子なら連結し、それ以外は新規開始します
            last_word = (last_word + ch) if (last_sig and (last_sig.isalnum() or last_sig in ("_", "$"))) else ch
            # 直前有意文字を更新します
            last_sig = ch
        elif not ch.isspace():
            # 記号文字を有意文字として記録します
            last_sig = ch
            # 識別子状態をクリアします
            last_word = ""
        # 次位置へ進めます
        idx += 1
    # 結合したコメント除去済み文字列を返却します
    return "".join(out)


# @spec FN-DOC-027 INT-DOC-027 loadScreenSpecSchema
# 画面仕様書雛形（tpl_07_screen_specification.md）から必須構造・表列定義を動的抽出し自己検証する関数です
def load_screen_spec_schema(template_path: Path) -> Optional[Dict[str, Any]]:
    # 雛形ファイルが存在しない場合は解析不能として返します
    if not template_path.is_file():
        # None を返却します
        return None
    # UTF-8 読込を試行します
    try:
        # 雛形行一覧を読み込みます
        lines = template_path.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        # 読込不能時は None を返却します
        return None
    # Frontmatterと本文開始位置を解析します
    fm, start = parse_frontmatter(lines)
    # 雛形IDとdoc_typeの整合を確認します
    if fm.get("id") != "TPL-DD-007" or fm.get("doc_type") != "template":
        # 正本雛形でない場合は None を返却します
        return None
    # フェンス状態を取得します
    flags = compute_fence_flags(lines, start)
    # 抽出するスキーマ項目を初期化します
    ch2_headings: List[str] = []
    # 画面パート内サブ見出し（相対レベル, 末尾番号, タイトル）を保持します
    screen_subheadings: List[Tuple[int, str, str]] = []
    # 表ヘッダ（キー → 列リスト）を保持します
    table_headers: Dict[str, List[str]] = {}
    # 属性表必須キー一覧を保持します
    attr_keys: List[str] = []
    # 寸法表必須行一覧を保持します
    size_keys: List[str] = []
    # 自己検証用: 3.1.1.2 ワイヤーフレーム節の画像リンク一覧を保持します
    placeholder_links: List[str] = []
    # 自己検証用: 各対象セクションの開始・終了行範囲を保持します
    section_spans: Dict[str, List[int]] = {}
    # 現在の追跡セクションキーを初期化します
    current_key = ""
    # 行を順に走査します
    for idx in range(start, len(lines)):
        # フェンス内はスキップします
        if flags[idx]:
            # 次の行へ進みます
            continue
        # 行文字列を取得します
        line = lines[idx].strip()
        # 見出し行を判定します
        head = re.match(r"^(#{1,6}) (.*)$", line)
        # 見出し行の場合に追跡キーとスキーマ配列を更新します
        if head:
            # 追跡中のセクション終端行を確定します
            if current_key in section_spans and len(section_spans[current_key]) == 1:
                # 現在見出し直前を終端として記録します
                section_spans[current_key].append(idx)
            # 見出しレベルを取得します
            level = len(head.group(1))
            # 見出し本文を取得します
            text = head.group(2).strip()
            # 第2章の節見出しを収集します
            if level == 2 and text.startswith(("2.1 ", "2.2 ")):
                # 見出し文字列を記録します
                ch2_headings.append(text)
                # 現在セクションキーを設定します
                current_key = text.split(" ", 1)[0]
                # 2.1 の範囲開始を記録します
                if current_key == "2.1":
                    # 開始行インデックスを記録します
                    section_spans["2.1"] = [idx + 1]
                # 次の行へ進みます
                continue
            # 画面パート定義見出しを判定します
            if level == 2 and re.match(r"^3\.1 SCR-NNN\b", text):
                # 属性表セクションへ切り替えます
                current_key = "screen_attr"
                # 次の行へ進みます
                continue
            # 画面パート配下のサブ見出しを収集します
            sub_match = re.match(r"^3\.1\.(\d+(?:\.\d+)?) (.+)$", text)
            # 画面サブ見出しに一致する場合の処理です
            if sub_match:
                # 末尾番号を取得します
                suffix = sub_match.group(1)
                # タイトル文字列を取得します
                title = sub_match.group(2).strip()
                # サブ見出し定義を記録します
                screen_subheadings.append((level, suffix, title))
                # 現在セクションキーを更新します
                current_key = f"sub_{suffix}"
                # 3.1.4 の範囲開始を記録します
                if current_key == "sub_4":
                    # 開始行インデックスを記録します
                    section_spans["sub_4"] = [idx + 1]
                # 次の行へ進みます
                continue
            # その他見出しでは追跡キーを解除します
            current_key = ""
            # 次の行へ進みます
            continue
        # 3.1.1.2 ワイヤーフレーム節の画像リンクプレースホルダを収集します
        if current_key == "sub_1.2":
            # 共通正規表現で画像リンクを走査します
            for img_m in MD_IMAGE_LINK_RE.finditer(line):
                # リンク先文字列を収集します
                placeholder_links.append(img_m.group(1).strip())
        # Markdown表行のみ解析します
        if not line.startswith("|"):
            # 次の行へ進みます
            continue
        # セル文字列を分解します
        cells = [c.strip() for c in line.strip("|").split("|")]
        # 区切り行はスキップします
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            # 次の行へ進みます
            continue
        # まだヘッダ未登録の表キーであればヘッダ列として登録します
        if current_key in ("2.2", "sub_2", "sub_3") and current_key not in table_headers:
            # 列名リストを登録します
            table_headers[current_key] = cells
            # 次の行へ進みます
            continue
        # 属性表および寸法表のデータ行から必須項目キーを抽出します
        if current_key == "screen_attr" and len(cells) >= 2 and cells[0] != "項目":
            # 属性必須キーを追加します
            attr_keys.append(cells[0])
        elif current_key == "sub_1.1" and len(cells) >= 2 and cells[0] != "項目":
            # 寸法必須行キーを追加します
            size_keys.append(cells[0])
    # ファイル末尾まで開いていた追跡セクションの終端を確定します
    if current_key in section_spans and len(section_spans[current_key]) == 1:
        # 末尾インデックスを終端として記録します
        section_spans[current_key].append(len(lines))
    # 必須スキーマ要素が揃っているか検証します
    if (
        len(ch2_headings) < 2
        or "2.2" not in table_headers
        or "sub_2" not in table_headers
        or "sub_3" not in table_headers
        or not screen_subheadings
        or not attr_keys
        or not size_keys
    ):
        # 雛形不完全として None を返却します
        return None
    # 自己検証1: 3.1.1.2 にプレースホルダSVG画像リンクがちょうど1件完全一致で存在すること
    if placeholder_links != [WIREFRAME_PLACEHOLDER_PATH]:
        # 雛形画像プレースホルダ異常として None を返却します
        return None
    # 自己検証2: 2.1 と 3.1.4 の双方に単一・閉じ済み stateDiagram-v2 ブロックが存在すること
    for sec_key in ("2.1", "sub_4"):
        # 対象セクション範囲を取得します
        span = section_spans.get(sec_key)
        # 範囲未取得または未確定の場合は不完全とします
        if not span or len(span) != 2:
            # None を返却します
            return None
        # 共通抽出ヘルパーでMermaidブロックを取得します
        sec_blocks, sec_err = extract_mermaid_blocks(lines, span[0], span[1])
        # フェンス異常またはブロック数が1件以外の場合は不完全とします
        if sec_err or len(sec_blocks) != 1:
            # None を返却します
            return None
        # 先頭非空行が正本ヘッダと完全一致することを確認します
        first_nonempty = next((ln.strip() for ln in sec_blocks[0] if ln.strip()), "")
        # 先頭宣言不一致の場合は不完全とします
        if first_nonempty != STATE_DIAGRAM_HEADER:
            # None を返却します
            return None
    # 構築したスキーマ辞書を返却します
    return {
        "ch2_headings": ch2_headings,
        "screen_subheadings": screen_subheadings,
        "table_headers": table_headers,
        "attr_keys": attr_keys,
        "size_keys": size_keys,
    }


# @spec FN-DOC-028 INT-DOC-028 validateWireframeSvg
# ワイヤーフレームSVGリンクのパス安全性・XML/XSS安全性・Q-09・data-component-id集合を検証する関数です
def validate_wireframe_svg(
    screen_id: str,
    svg_link: str,
    spec_dir: Path,
    forbidden_svg_tags: Set[str],
) -> Tuple[List[str], Set[str]]:
    # エラーリストを初期化します
    errors: List[str] = []
    # 抽出済み部品ID集合を初期化します
    comp_ids: Set[str] = set()
    # 画面番号部分を抽出します
    num_match = re.fullmatch(r"SCR-(\d{3,4})", screen_id)
    # 期待ファイル名（小文字ゼロ埋め）を構築します
    expected_name = f"scr-{num_match.group(1)}.svg" if num_match else ""
    # 期待相対パス文字列を共通定数から構築します
    expected_rel = f"{WIREFRAME_REL_DIR}/{expected_name}"
    # リンク文字列を前後空白除去して取得します
    clean_link = svg_link.strip()
    # URLエンコードされた親ディレクトリ参照や相対パス逸脱を含めて厳密一致判定します
    if (
        not expected_name
        or re.search(r"%2e%2e", clean_link, re.IGNORECASE)
        or clean_link != expected_rel
    ):
        # パス不正または別画面SVGリンクとして遮断します
        errors.append(
            f"[SCR-SVG-MISSING] {screen_id} のSVGリンク '{clean_link}' が規約パス '{expected_rel}' と一致しません。"
        )
        # エラーを返却します
        return errors, comp_ids
    # 基準相対ディレクトリ定数からパスセグメント配列を単一導出します
    rel_parts = [p for p in WIREFRAME_REL_DIR.split("/") if p not in ("", ".")]
    # 許可基準ディレクトリを実パス解決します
    base_dir = spec_dir.joinpath(*rel_parts).resolve()
    # 対象SVG候補パスを組み立てます
    candidate = spec_dir.joinpath(*rel_parts, expected_name)
    # 実在確認およびシンボリックリンク脱出検証を行います
    try:
        # 対象SVGを実パス解決します
        resolved = candidate.resolve()
        # 基準ディレクトリ配下かつ通常ファイルであることを確認します
        if not resolved.is_relative_to(base_dir) or not resolved.is_file():
            # 不在または脱出エラーを追加します
            errors.append(f"[SCR-SVG-MISSING] {screen_id} のSVGファイル '{expected_rel}' が存在しないか許可領域外です。")
            # エラーを返却します
            return errors, comp_ids
        # ファイルサイズを取得します
        size_bytes = resolved.stat().st_size
    except OSError as exc:
        # ファイルアクセス異常を記録します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' を参照できません: {exc}")
        # エラーを返却します
        return errors, comp_ids
    # ファイルサイズ境界（1〜524,288バイト）を検証します
    if size_bytes <= 0 or size_bytes > MAX_SVG_BYTES:
        # サイズ範囲外エラーを追加します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' サイズが上限範囲外です ({size_bytes} bytes)。")
        # エラーを返却します
        return errors, comp_ids
    # UTF-8でSVG全文を読み込みます
    try:
        # テキスト読込を実行します
        raw_text = resolved.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        # デコード異常・読込異常を記録します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のUTF-8読込に失敗しました: {exc}")
        # エラーを返却します
        return errors, comp_ids
    # XMLパース前にDTD宣言（<!DOCTYPE / <!ENTITY）を拒否します
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", raw_text, re.IGNORECASE):
        # DTD宣言違反エラーを追加します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' に禁止されたDTD/ENTITY宣言が含まれています。")
        # エラーを返却します
        return errors, comp_ids
    # ホスト絶対パス混入（Q-09）を検査します（他違反との一括報告のため早期リターンしません）
    if PATH_PATTERN.search(raw_text):
        # ホスト絶対パス違反を追加します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' にホスト絶対パスが含まれています。")
    # XML構文を解析します
    try:
        # XMLツリーを構築します
        root = ET.fromstring(raw_text)
    except ET.ParseError as exc:
        # XML構文不正エラーを追加します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のXML構文が不正です: {exc}")
        # エラーを返却します
        return errors, comp_ids
    # ルート要素が許可されたSVG名前空間かつsvgタグであるか判定します
    if root.tag not in ("svg", f"{{{SVG_NAMESPACE}}}svg"):
        # ルート要素不正エラーを追加します
        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のルート要素 '{root.tag}' は許可されていません。")
        # エラーを返却します
        return errors, comp_ids
    # 全要素を走査して危険要素・属性・CSS・URI・部品IDを検査します
    for elem in root.iter():
        # 名前空間を剥がした要素ローカル名（小文字）を取得します
        local_tag = elem.tag.rsplit("}", 1)[-1].lower()
        # 正本規約表から動的読込した禁止要素を拒否します
        if local_tag in forbidden_svg_tags:
            # 禁止要素エラーを追加します
            errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' に禁止要素 '<{local_tag}>' が含まれています。")
        # style要素内の @import や外部 url(...) を拒否します
        if local_tag == "style" and elem.text:
            # @import を検査します
            if CSS_IMPORT_RE.search(elem.text):
                # CSSインポート違反を追加します
                errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のstyle要素に @import が含まれています。")
            # 禁止URIスキームを検査します
            if FORBIDDEN_URI_RE.search(elem.text):
                # 禁止URI違反を追加します
                errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のstyle要素に禁止URIが含まれています。")
            # url(...) 参照を走査します
            for url_match in CSS_URL_RE.finditer(elem.text):
                # 非内部アンカーの外部参照を拒否します
                if not url_match.group(1).strip().startswith("#"):
                    # 外部CSS URL参照違反を追加します
                    errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のstyle要素に外部 url() 参照が含まれています。")
        # 全属性を走査します
        for attr_key, attr_val in elem.attrib.items():
            # 名前空間を剥がした属性ローカル名（小文字）を取得します
            local_attr = attr_key.rsplit("}", 1)[-1].lower()
            # 値文字列を取得します
            val = str(attr_val or "").strip()
            # on* イベント属性を拒否します
            if local_attr.startswith("on"):
                # イベント属性違反を追加します
                errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' に禁止イベント属性 '{local_attr}' が含まれています。")
            # 任意属性値の禁止URIスキームを拒否します
            if FORBIDDEN_URI_RE.search(val):
                # 禁止URI違反を追加します
                errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' の属性 '{local_attr}' に禁止URIが含まれています。")
            # href / xlink:href は内部アンカーのみ許可します
            if local_attr == "href" and val and not val.startswith("#"):
                # 外部リンク違反を追加します
                errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' に外部 href 参照が含まれています。")
            # style属性内の @import や外部 url(...) を拒否します
            if local_attr == "style":
                # @import を検査します
                if CSS_IMPORT_RE.search(val):
                    # インラインstyle @import違反を追加します
                    errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のstyle属性に @import が含まれています。")
                # url(...) を走査します
                for url_match in CSS_URL_RE.finditer(val):
                    # 外部URL参照を拒否します
                    if not url_match.group(1).strip().startswith("#"):
                        # インラインstyle外部URL違反を追加します
                        errors.append(f"[SCR-SVG-UNSAFE] {screen_id} のSVG '{expected_name}' のstyle属性に外部 url() 参照が含まれています。")
            # data-component-id 属性を収集・検証します
            if local_attr == "data-component-id":
                # 空文字または規約外文字列を拒否します
                if not COMPONENT_ID_RE.fullmatch(val):
                    # 部品ID規約違反を追加します
                    errors.append(f"[SCR-SVG-COMP-EXTRA] {screen_id} のSVG '{expected_name}' に規約外の data-component-id '{val}' があります。")
                # 同一SVG内の重複IDを拒否します
                elif val in comp_ids:
                    # 重複ID違反を追加します
                    errors.append(f"[SCR-SVG-COMP-EXTRA] {screen_id} のSVG '{expected_name}' 内で data-component-id '{val}' が重複しています。")
                else:
                    # 有効な部品IDを記録します
                    comp_ids.add(val)
    # 検証結果と抽出済み部品ID集合を返却します
    return errors, comp_ids


# @spec FN-DOC-029 INT-DOC-029 parseStateDiagramEdges
# Mermaid stateDiagram-v2 ブロックから (遷移元, 遷移先, TRN-NNN) タプル集合を抽出する関数です
def parse_state_diagram_edges(mermaid_lines: List[str]) -> Tuple[Set[Tuple[str, str, str]], List[str]]:
    # 先頭の非空行を取得します
    first_nonempty = next((ln.strip() for ln in mermaid_lines if ln.strip()), "")
    # 先頭非空行が正本ヘッダと完全一致しない場合は後続行を走査せず早期リターンします
    if first_nonempty != STATE_DIAGRAM_HEADER:
        # 宣言不正エラーのみを返却しエッジ構文不正の二次ノイズを抑止します
        return set(), [f"先頭宣言不正: 必須 '{STATE_DIAGRAM_HEADER}' がありません"]
    # 有効エッジタプル集合を初期化します
    edges: Set[Tuple[str, str, str]] = set()
    # 不正エッジ行の説明リストを初期化します
    invalid_lines: List[str] = []
    # 各行を走査します
    for raw_line in mermaid_lines:
        # 前後空白を除去します
        stripped = raw_line.strip()
        # 遷移矢印を含まない行はスキップします
        if "-->" not in stripped:
            # 次の行へ進みます
            continue
        # 矢印行を (遷移元, 遷移先, 任意ラベル) へ分解します
        matched = re.match(r"^(\[\*\]|[A-Za-z0-9_]+)\s*-->\s*(\[\*\]|[A-Za-z0-9_]+)(?:\s*:\s*(.*))?$", stripped)
        # 基本書式に一致しない場合は不正行として記録します
        if not matched:
            # 不正エッジを追加します
            invalid_lines.append(f"エッジ構文不正: {stripped}")
            # 次の行へ進みます
            continue
        # 遷移元ノード・遷移先ノード・ラベルを取り出します
        raw_src, raw_dst = matched.group(1), matched.group(2)
        # ラベル文字列を取得します
        label = (matched.group(3) or "").strip()
        # 開始状態 [*] --> SCR_NNN（ラベルなし）は比較対象外とします
        if raw_src == "[*]" and not label and re.fullmatch(r"SCR_\d{3,4}", raw_dst):
            # 次の行へ進みます
            continue
        # 終了状態 [*] を END へ正規化し、SCR_NNN を SCR-NNN へ正規化します
        norm_src = "END" if raw_src == "[*]" else raw_src.replace("_", "-")
        # 遷移先ノードも同様に正規化します
        norm_dst = "END" if raw_dst == "[*]" else raw_dst.replace("_", "-")
        # 遷移元は実画面IDのみ許可します
        if not SCREEN_ID_RE.fullmatch(norm_src):
            # 遷移元ノード不正を記録します
            invalid_lines.append(f"遷移元ノード不正: {stripped}")
            # 次の行へ進みます
            continue
        # 遷移先は実画面IDまたは END のみ許可します
        if not (SCREEN_ID_RE.fullmatch(norm_dst) or norm_dst == "END"):
            # 遷移先ノード不正を記録します
            invalid_lines.append(f"遷移先ノード不正: {stripped}")
            # 次の行へ進みます
            continue
        # ラベル先頭から TRN-NNN を抽出します
        trn_match = re.match(r"^(TRN-\d{3,4})\b", label)
        # TRN-NNN ラベル欠落は不正行とします
        if not trn_match:
            # ラベル欠落を記録します
            invalid_lines.append(f"TRN-NNN ラベル欠落: {stripped}")
            # 次の行へ進みます
            continue
        # 正規化エッジタプルを追加します
        edges.add((norm_src, norm_dst, trn_match.group(1)))
    # エッジ集合と不正行リストを返却します
    return edges, invalid_lines


# @spec FN-DOC-030 INT-DOC-030 checkScreenSpecification
# 画面仕様書 (DOC-DD-007) をテンプレートスキーマ・SVG・遷移タプルで厳格検査する関数です
def check_screen_specification(
    path: Path,
    rel: str,
    lines: List[str],
    start: int,
    schema: Dict[str, Any],
    forbidden_svg_tags: Set[str],
) -> Tuple[List[str], Dict[str, Any]]:
    # エラーリストを初期化します
    errors: List[str] = []
    # フェンス判定を取得します
    flags = compute_fence_flags(lines, start)
    # 廃止済み見出し（配置図）および 【TBD】 残存を検査します
    for idx in range(start, len(lines)):
        # フェンス内は除外します
        if flags[idx]:
            # 次の行へ進みます
            continue
        # 行番号と行文字列を取得します
        lineno = idx + 1
        # 行文字列を取得します
        line = lines[idx]
        # 廃止済み見出し「配置図」の残存を遮断します
        if re.match(r"^#{1,6}\s+\d+(?:\.\d+)*\s+配置図\s*$", line.strip()):
            # 廃止見出し残存エラーを追加します
            errors.append(f"[TPL-HEADING-MISSING] {rel}:{lineno} 廃止済み見出し '配置図' が残存しています（ワイヤーフレームへ一本化）。")
        # DOC-DD-007 内の未記入マーカー 【TBD】 残存を遮断します
        if "【TBD】" in line:
            # 未記入残存エラーを追加します
            errors.append(f"[TPL-HEADING-MISSING] {rel}:{lineno} 実仕様書に未記入マーカー '【TBD】' が残存しています。")

    # 第2章見出し・2.1 セクション範囲・2.2 遷移定義表行を収集します
    ch2_found: Set[str] = set()
    # 2.1 セクション範囲（開始, 終了）を保持します
    ch21_span: List[int] = []
    # 2.2 の表ヘッダとデータ行を保持します
    trn_table_header: Optional[List[str]] = None
    # 2.2 のデータ行（行番号, セル配列）を保持します
    trn_table_rows: List[Tuple[int, List[str]]] = []
    # 画面パートごとの開始・終了インデックス辞書を保持します
    screen_spans: List[Tuple[str, str, int, int]] = []
    # 第2章追跡状態を初期化します
    cur_ch2 = ""
    # 画面見出し位置リストを初期化します
    raw_screen_heads: List[Tuple[str, str, int]] = []
    # 本文を走査して第2章要素と画面見出しを収集します
    for idx in range(start, len(lines)):
        # フェンス内はスキップします
        if flags[idx]:
            # 次の行へ進みます
            continue
        # 前後空白を除いた行文字列を取得します
        stripped = lines[idx].strip()
        # 見出し行を判定します
        head = re.match(r"^(#{1,6}) (.*)$", stripped)
        # 見出し行の場合の処理です
        if head:
            # 2.1 セクション追跡中なら現在見出し直前で範囲を確定します
            if cur_ch2 == "2.1" and len(ch21_span) == 1:
                # 終端行インデックスを記録します
                ch21_span.append(idx)
            # レベルと本文を取得します
            level = len(head.group(1))
            # 見出し本文を取得します
            text = head.group(2).strip()
            # 第2章節見出しを記録します
            if level == 2 and text in schema["ch2_headings"]:
                # 発見済み集合へ追加します
                ch2_found.add(text)
                # 追跡セクションを更新します
                cur_ch2 = text.split(" ", 1)[0]
                # 2.1 の開始位置を記録します
                if cur_ch2 == "2.1":
                    # 開始行インデックスを保持します
                    ch21_span = [idx + 1]
                # 次の行へ進みます
                continue
            # 画面見出し（## 3.x SCR-NNN ...）を検出します
            scr_m = re.match(r"^(\d+\.\d+)\s+(SCR-\d{3,4})\b", text)
            # 画面見出しに一致する場合の処理です
            if level == 2 and scr_m:
                # 第2章追跡を解除します
                cur_ch2 = ""
                # 画面見出し位置を記録します
                raw_screen_heads.append((scr_m.group(1), scr_m.group(2), idx))
                # 次の行へ進みます
                continue
            # 他章見出しでは第2章追跡を解除します
            if level <= 2:
                # 追跡状態を初期化します
                cur_ch2 = ""
            # 次の行へ進みます
            continue
        # 2.2 画面遷移定義テーブルを収集します
        if cur_ch2 == "2.2" and stripped.startswith("|"):
            # セル配列に分解します
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            # 区切り行はスキップします
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                # 次の行へ進みます
                continue
            # 最初の表行をヘッダとして記録します
            if trn_table_header is None:
                # ヘッダ列を格納します
                trn_table_header = cells
            else:
                # データ行を記録します
                trn_table_rows.append((idx + 1, cells))
    # 末尾まで2.1が続いていた場合の終端確定です
    if cur_ch2 == "2.1" and len(ch21_span) == 1:
        # ファイル末尾を終端とします
        ch21_span.append(len(lines))

    # 第2章必須見出しの存在を検査します
    for needed_h in schema["ch2_headings"]:
        # 欠落時はエラーとします
        if needed_h not in ch2_found:
            # 必須見出し欠落エラーを追加します
            errors.append(f"[TPL-HEADING-MISSING] {rel}:1 必須見出し '## {needed_h}' がありません。")
    # 2.1 Mermaidブロック抽出結果を初期化します
    ov_blocks: List[List[str]] = []
    # 2.1 ブロック構造が正常（比較対象）かどうかのフラグを初期化します
    ov_valid = False
    # 2.1 セクションが存在する場合にブロック抽出と4境界検査を行います
    if len(ch21_span) == 2:
        # 共通抽出ヘルパーでMermaidブロック一覧と異常フラグを取得します
        ov_blocks, ov_fence_err = extract_mermaid_blocks(lines, ch21_span[0], ch21_span[1])
        # 未閉じ・異種フェンス終了または複数ブロック時は比較を抑止します
        if ov_fence_err:
            # フェンス不整合エラーを記録します
            errors.append(f"[SCR-TRN-INVALID] {rel}:1 '## 2.1 画面遷移図' のMermaidフェンスが未閉じまたは異種記号です。")
        elif len(ov_blocks) >= 2:
            # 複数ブロックエラーを記録します
            errors.append(f"[SCR-TRN-INVALID] {rel}:1 '## 2.1 画面遷移図' のMermaidブロックは1件のみ許可されます（現在 {len(ov_blocks)} 件）。")
        elif len(ov_blocks) == 0:
            # ブロック0件エラーを記録します
            errors.append(f"[TPL-HEADING-MISSING] {rel}:1 '## 2.1 画面遷移図' に Mermaid {STATE_DIAGRAM_HEADER} がありません。")
        else:
            # 単一ブロックを比較対象として許可します
            ov_valid = True
    # 2.2 表ヘッダ列名・列順を検査します
    if trn_table_header != schema["table_headers"]["2.2"]:
        # 表ヘッダ不一致エラーを追加します
        errors.append(f"[TPL-TABLE-MISMATCH] {rel}:1 '## 2.2 画面遷移定義' の表ヘッダが雛形 {schema['table_headers']['2.2']} と一致しません。")
    # 画面セクション範囲を確定します
    for pos, (sec_no, scr_id, s_idx) in enumerate(raw_screen_heads):
        # 次画面見出し直前またはファイル末尾を終端とします
        e_idx = raw_screen_heads[pos + 1][2] if pos + 1 < len(raw_screen_heads) else len(lines)
        # 範囲を登録します
        screen_spans.append((sec_no, scr_id, s_idx, e_idx))
    # 画面パート0件の場合はエラーとします
    if not screen_spans:
        # 画面0件エラーを追加します
        errors.append(f"[TPL-HEADING-MISSING] {rel}:1 画面パート（SCR-NNN）が1件も定義されていません。")
        # 空情報とともに返却します
        return errors, {"screens": set(), "dest_screens": set()}

    # 全画面のID集合と画面別部品ID辞書を初期化します
    all_screens: Set[str] = {scr_id for _, scr_id, _, _ in screen_spans}
    # 画面ごとの定義済み部品ID集合を保持します
    screen_components: Dict[str, Set[str]] = {}
    # 画面ごとの 3.x.4 遷移図エッジ集合（比較抑止時は None）を保持します
    screen_diagram_edges: Dict[str, Optional[Set[Tuple[str, str, str]]]] = {}

    # 各画面パートを個別に検証します
    for sec_no, scr_id, s_idx, e_idx in screen_spans:
        # 当該画面のサブ見出し発見辞書を初期化します
        sub_found: Set[Tuple[int, str, str]] = set()
        # 当該画面の属性表キー集合を初期化します
        attr_found: Set[str] = set()
        # 当該画面の寸法表行キー集合を初期化します
        size_found: Set[str] = set()
        # 部品表・表示状態表ヘッダを初期化します
        comp_header: Optional[List[str]] = None
        # 表示状態表ヘッダを初期化します
        state_header: Optional[List[str]] = None
        # 当該画面の部品ID集合を初期化します
        comp_ids: Set[str] = set()
        # SVG画像リンク一覧を初期化します
        svg_links: List[str] = []
        # 3.x.4 セクション範囲を保持します
        sub4_span: List[int] = []
        # 現在追跡中の画面内セクションキーを初期化します
        sub_key = "attr"
        # 画面パート内行を走査します
        for idx in range(s_idx + 1, e_idx):
            # コードブロック内行はスキップします
            if flags[idx]:
                # 次の行へ進みます
                continue
            # 行文字列を取得します
            stripped = lines[idx].strip()
            # サブ見出し行を判定します
            head = re.match(r"^(#{3,6}) (.*)$", stripped)
            # サブ見出しの場合の処理です
            if head:
                # 3.x.4 追跡中であれば直前で範囲を確定します
                if sub_key == "sub_4" and len(sub4_span) == 1:
                    # 終端行インデックスを記録します
                    sub4_span.append(idx)
                # レベルと本文を取得します
                lvl = len(head.group(1))
                # 見出し本文を取得します
                htext = head.group(2).strip()
                # 親節番号プレフィックスに合致するか判定します
                sm = re.match(rf"^{re.escape(sec_no)}\.(\d+(?:\.\d+)?) (.+)$", htext)
                # 一致する場合は発見集合と追跡キーを更新します
                if sm:
                    # サブ番号とタイトルを取得します
                    suffix, title = sm.group(1), sm.group(2).strip()
                    # 発見集合へ追加します
                    sub_found.add((lvl, suffix, title))
                    # 追跡キーを更新します
                    sub_key = f"sub_{suffix}"
                    # 3.x.4 の開始位置を記録します
                    if sub_key == "sub_4":
                        # 開始行インデックスを保持します
                        sub4_span = [idx + 1]
                else:
                    # 不明サブ見出しでは追跡キーを解除します
                    sub_key = ""
                # 次の行へ進みます
                continue
            # 3.x.1.2 ワイヤーフレーム節のSVG画像リンクを共通正規表現で抽出します
            if sub_key == "sub_1.2":
                # Markdown画像構文を走査します
                for img_m in MD_IMAGE_LINK_RE.finditer(stripped):
                    # リンク先文字列を収集します
                    svg_links.append(img_m.group(1).strip())
            # Markdown表行を処理します
            if not stripped.startswith("|"):
                # 次の行へ進みます
                continue
            # セル配列に分解します
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            # 区切り行はスキップします
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                # 次の行へ進みます
                continue
            # 属性表・寸法表・部品表・表示状態表を分岐処理します
            if sub_key == "attr" and len(cells) >= 2 and cells[0] != "項目":
                # 属性キーを記録します
                attr_found.add(cells[0])
            elif sub_key == "sub_1.1" and len(cells) >= 2 and cells[0] != "項目":
                # 寸法行キーを記録します
                size_found.add(cells[0])
            elif sub_key == "sub_2":
                # 最初の行はヘッダ、以降は部品データ行とします
                if comp_header is None:
                    # ヘッダ列を記録します
                    comp_header = cells
                elif cells:
                    # 第1列から部品IDを抽出します
                    cid = cells[0].strip("`").strip()
                    # 書式一致時は登録します
                    if COMPONENT_ID_RE.fullmatch(cid):
                        # 部品ID集合へ登録します
                        comp_ids.add(cid)
            elif sub_key == "sub_3" and state_header is None:
                # 表示状態表ヘッダを記録します
                state_header = cells
        # 画面パート末尾まで3.x.4が続いていた場合の終端確定です
        if sub_key == "sub_4" and len(sub4_span) == 1:
            # 画面パート終端を記録します
            sub4_span.append(e_idx)

        # テンプレート定義の全必須サブ見出しを検査します
        for lvl, suffix, title in schema["screen_subheadings"]:
            # 欠落時はエラーとします
            if (lvl, suffix, title) not in sub_found:
                # サブ見出し欠落エラーを追加します
                errors.append(f"[TPL-HEADING-MISSING] {rel}:{s_idx + 1} {scr_id} に必須見出し '{'#' * lvl} {sec_no}.{suffix} {title}' がありません。")
        # 属性表必須キーを検査します
        for req_k in schema["attr_keys"]:
            # 欠落時はエラーとします
            if req_k not in attr_found:
                # 属性キー欠落エラーを追加します
                errors.append(f"[TPL-HEADING-MISSING] {rel}:{s_idx + 1} {scr_id} の属性表に必須項目 '{req_k}' がありません。")
        # 寸法表必須行を検査します
        for req_s in schema["size_keys"]:
            # 欠落時はエラーとします
            if req_s not in size_found:
                # 寸法行欠落エラーを追加します
                errors.append(f"[TPL-HEADING-MISSING] {rel}:{s_idx + 1} {scr_id} の寸法表に必須行 '{req_s}' がありません。")
        # 画面部品表ヘッダ列を検査します
        if comp_header != schema["table_headers"]["sub_2"]:
            # ヘッダ不一致エラーを追加します
            errors.append(f"[TPL-TABLE-MISMATCH] {rel}:{s_idx + 1} {scr_id} の画面部品表ヘッダが雛形と一致しません。")
        # 表示状態表ヘッダ列を検査します
        if state_header != schema["table_headers"]["sub_3"]:
            # ヘッダ不一致エラーを追加します
            errors.append(f"[TPL-TABLE-MISMATCH] {rel}:{s_idx + 1} {scr_id} の表示状態表ヘッダが雛形と一致しません。")
        # 部品ID集合を保存します
        screen_components[scr_id] = comp_ids

        # ワイヤーフレームSVGの存在・安全性・部品ID双方向一致を検査します
        if len(svg_links) != 1:
            # 0件または複数リンクはエラーとします
            errors.append(f"[SCR-SVG-MISSING] {rel}:{s_idx + 1} {scr_id} のワイヤーフレーム節にSVG画像リンクがちょうど1件必要です（現在 {len(svg_links)} 件）。")
        else:
            # SVG検証を実行します（正本規約表から動的読込した禁止要素集合を必須引き渡し）
            svg_errs, svg_comps = validate_wireframe_svg(scr_id, svg_links[0], path.parent, forbidden_svg_tags)
            # 検証エラーを集約します
            errors.extend(svg_errs)
            # SVG致命エラーが先頭コードに1件でもなければ部品ID双方向比較を実施します
            if not any(e.startswith(SVG_FATAL_ERROR_CODES) for e in svg_errs):
                # 部品表にあってSVGにないIDを検出します
                for missing_cid in sorted(comp_ids - svg_comps):
                    # SVG部品ID欠落エラーを追加します
                    errors.append(f"[SCR-SVG-COMP-MISSING] {rel}:{s_idx + 1} {scr_id} の部品 '{missing_cid}' がSVGの data-component-id にありません。")
                # SVGにあって部品表にないIDを検出します
                for extra_cid in sorted(svg_comps - comp_ids):
                    # SVG余剰部品IDエラーを追加します
                    errors.append(f"[SCR-SVG-COMP-EXTRA] {rel}:{s_idx + 1} {scr_id} のSVG内 data-component-id '{extra_cid}' が画面部品表にありません。")

        # 3.x.4 画面遷移図のMermaidフェンスとエッジを4境界で検査します
        if len(sub4_span) != 2:
            # 見出し欠落済みの場合は比較を抑止します
            screen_diagram_edges[scr_id] = None
        else:
            # 共通抽出ヘルパーでMermaidブロック一覧と異常フラグを取得します
            scr_blocks, scr_fence_err = extract_mermaid_blocks(lines, sub4_span[0], sub4_span[1])
            # 未閉じ・異種フェンス終了または複数ブロック時は比較を抑止します
            if scr_fence_err:
                # フェンス不整合エラーを記録します
                errors.append(f"[SCR-TRN-INVALID] {rel}:{s_idx + 1} {scr_id} '{sec_no}.4 画面遷移図' のMermaidフェンスが未閉じまたは異種記号です。")
                # 後続の欠落/余剰連鎖を抑止します
                screen_diagram_edges[scr_id] = None
            elif len(scr_blocks) >= 2:
                # 複数ブロックエラーを記録します
                errors.append(f"[SCR-TRN-INVALID] {rel}:{s_idx + 1} {scr_id} '{sec_no}.4 画面遷移図' のMermaidブロックは1件のみ許可されます（現在 {len(scr_blocks)} 件）。")
                # 後続の欠落/余剰連鎖を抑止します
                screen_diagram_edges[scr_id] = None
            elif len(scr_blocks) == 0:
                # ブロック0件エラーを記録します
                errors.append(f"[TPL-HEADING-MISSING] {rel}:{s_idx + 1} {scr_id} の '{sec_no}.4 画面遷移図' に Mermaid {STATE_DIAGRAM_HEADER} がありません。")
                # 後続の欠落/余剰連鎖を抑止します
                screen_diagram_edges[scr_id] = None
            else:
                # 画面別遷移図エッジを解析します
                scr_edges, bad_lines = parse_state_diagram_edges(scr_blocks[0])
                # 不正エッジ行をエラーへ変換します
                for bline in bad_lines:
                    # 不正エッジエラーを追加します
                    errors.append(f"[SCR-TRN-INVALID] {rel}:{s_idx + 1} {scr_id} 画面遷移図の {bline}")
                # 先頭宣言不正時は後続の欠落/余剰連鎖を抑止します
                if any(b.startswith("先頭宣言不正:") for b in bad_lines):
                    # 比較抑止マーカーを設定します
                    screen_diagram_edges[scr_id] = None
                else:
                    # 抽出済みエッジを保存します
                    screen_diagram_edges[scr_id] = scr_edges

    # 2.2 画面遷移定義の全行をアトミック性・参照整合で検査します
    seen_trns: Set[str] = set()
    # 期待される全エッジタプル集合（2.2正本）を初期化します
    expected_edges: Set[Tuple[str, str, str]] = set()
    # 画面別の期待遷移先集合（GUIクロスチェック用）を初期化します
    dest_screens: Set[str] = set()
    # 各データ行を走査します
    for lineno, cells in trn_table_rows:
        # 7列完全一致を要求します
        if len(cells) != 7:
            # 列数違反エラーを追加します
            errors.append(f"[SCR-TRN-INVALID] {rel}:{lineno} 画面遷移定義行は7列必須です（現在 {len(cells)} 列）。")
            # 次の行へ進みます
            continue
        # 各列値をバッククォート除去して取得します
        trn_id, src_scr, target_item, _op, dst_scr, _cond, _parent = [c.strip("`").strip() for c in cells]
        # 遷移ID書式・重複を検証します
        if not TRN_ID_RE.fullmatch(trn_id) or trn_id in seen_trns:
            # 遷移ID違反を追加します
            errors.append(f"[SCR-TRN-INVALID] {rel}:{lineno} 遷移ID '{trn_id}' が不正または重複しています。")
            # 次の行へ進みます
            continue
        # 既出遷移IDへ登録します
        seen_trns.add(trn_id)
        # 遷移元画面の単一実在を検証します
        if not SCREEN_ID_RE.fullmatch(src_scr) or src_scr not in all_screens:
            # 遷移元不正エラーを追加します
            errors.append(f"[SCR-TRN-INVALID] {rel}:{lineno} {trn_id} の遷移元画面 '{src_scr}' が未定義または複数混在です。")
            # 次の行へ進みます
            continue
        # 遷移先画面の単一実在（または END）を検証します
        if not (dst_scr == "END" or (SCREEN_ID_RE.fullmatch(dst_scr) and dst_scr in all_screens)):
            # 遷移先不正エラーを追加します
            errors.append(f"[SCR-TRN-INVALID] {rel}:{lineno} {trn_id} の遷移先画面 '{dst_scr}' が未定義または複数混在です。")
            # 次の行へ進みます
            continue
        # 対象部品IDが遷移元所属の実部品または閉じた予約語4種であることを検証します
        valid_src_comps = screen_components.get(src_scr, set())
        # 許可集合外ならエラーとします
        if target_item not in ALLOWED_NON_COMPONENT_TARGETS and target_item not in valid_src_comps:
            # 対象部品ID不正エラーを追加します
            errors.append(f"[SCR-TRN-INVALID] {rel}:{lineno} {trn_id} の対象部品ID '{target_item}' が {src_scr} の部品表にも予約語集合にも存在しません。")
            # 次の行へ進みます
            continue
        # 正常エッジとして記録します
        expected_edges.add((src_scr, dst_scr, trn_id))
        # 実画面遷移先を記録します
        if dst_scr != "END":
            # 遷移先画面集合へ追加します
            dest_screens.add(dst_scr)

    # 2.1 全体遷移図と 2.2 遷移定義の方向付きタプル双方向一致を検査します
    if ov_valid:
        # 2.1 エッジを解析します
        ov_edges, ov_bad = parse_state_diagram_edges(ov_blocks[0])
        # 不正行を報告します
        for bline in ov_bad:
            # 不正エッジエラーを追加します
            errors.append(f"[SCR-TRN-INVALID] {rel}:1 2.1 画面遷移図の {bline}")
        # 先頭宣言不正時は後続の欠落/余剰連鎖を抑止します
        if not any(b.startswith("先頭宣言不正:") for b in ov_bad):
            # 2.2 にあって 2.1 に欠落するエッジを報告します
            for edge in sorted(expected_edges - ov_edges):
                # 欠落エラーを追加します
                errors.append(f"[SCR-TRN-MISSING] {rel}:1 2.1 画面遷移図に遷移エッジ {edge[0]} --> {edge[1]} : {edge[2]} がありません。")
            # 2.1 にあって 2.2 にない（または方向逆転・誤端点）エッジを報告します
            for edge in sorted(ov_edges - expected_edges):
                # 余剰/不一致エラーを追加します
                errors.append(f"[SCR-TRN-EXTRA] {rel}:1 2.1 画面遷移図に未定義または方向不一致の遷移エッジ {edge[0]} --> {edge[1]} : {edge[2]} があります。")

    # 各 3.x.4 画面別遷移図と 2.2 定義の双方向一致を検査します
    for _, scr_id, s_idx, _ in screen_spans:
        # 当該画面の遷移図エッジ集合を取得します（比較抑止時は None）
        local_actual = screen_diagram_edges.get(scr_id)
        # フェンス異常・ブロック数異常・先頭宣言不正時は連鎖を抑止します
        if local_actual is None:
            # 次の画面へ進みます
            continue
        # 当該画面が遷移元または遷移先（自己遷移含む）となる期待エッジ集合を抽出します
        local_expected = {e for e in expected_edges if e[0] == scr_id or e[1] == scr_id}
        # 欠落エッジを検出します
        for edge in sorted(local_expected - local_actual):
            # 欠落エラーを追加します
            errors.append(f"[SCR-TRN-MISSING] {rel}:{s_idx + 1} {scr_id} の画面遷移図に {edge[0]} --> {edge[1]} : {edge[2]} がありません。")
        # 余剰・逆向き・無関係エッジを検出します
        for edge in sorted(local_actual - local_expected):
            # 余剰/不一致エラーを追加します
            errors.append(f"[SCR-TRN-EXTRA] {rel}:{s_idx + 1} {scr_id} の画面遷移図に未定義または方向不一致の {edge[0]} --> {edge[1]} : {edge[2]} があります。")

    # エラー一覧とGUIクロスチェック用サマリー情報を返却します
    return errors, {"screens": all_screens, "dest_screens": dest_screens}


# @spec FN-DOC-031 INT-DOC-031 checkGuiScreenCrossRef
# 実GUI実装（gui/index.html, gui/app.js）と画面仕様書の画面ID・遷移先乖離を検証する関数です
def check_gui_screen_cross_ref(repo_root: Path, screen_info: Dict[str, Any]) -> List[str]:
    # エラーリストを初期化します
    errors: List[str] = []
    # 実GUIファイルのパスを組み立てます
    html_path = repo_root / "gui" / "index.html"
    # フロントエンドJSのパスを組み立てます
    js_path = repo_root / "gui" / "app.js"
    # いずれかが不在の場合はGUIなし環境（一時テスト等）としてスキップします
    if not (html_path.is_file() and js_path.is_file()):
        # 空エラーリストを返却します
        return errors
    # 両ファイルをUTF-8で読み込みます
    try:
        # HTML本文を読み込みます
        html_text = html_path.read_text(encoding="utf-8")
        # JS本文を読み込みます
        js_text = js_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        # 読込異常をエラーとして返却します
        return [f"[DOC-READ-ERR] gui/ 配下の読込に失敗しました: {exc}"]
    # 画面仕様書で定義済みの画面ID集合を取得します
    spec_screens: Set[str] = screen_info.get("screens", set())
    # 画面仕様書2.2で遷移先として登録済みの画面ID集合を取得します
    spec_dests: Set[str] = screen_info.get("dest_screens", set())
    # HTML内の data-screen-id が仕様書にすべて定義されているか検査します
    for scr_id in sorted(set(re.findall(r'data-screen-id="(SCR-\d{3,4})"', html_text))):
        # 未定義画面IDならエラーとします
        if scr_id not in spec_screens:
            # 未定義画面エラーを追加します
            errors.append(f"[SCR-TRN-INVALID] gui/index.html の data-screen-id '{scr_id}' が画面仕様書に未定義です。")
    # コメントおよび非画面ID文字列リテラルを除去して誤検知を防ぎます（HC-86-01案A）
    clean_js = strip_js_comments(js_text, keep_only_screen_literals=True)
    # JS内の openDrawer("scr-nnn") 単一経路呼び出し先が2.2の遷移先に存在するか検査します（HC-86-01案A）
    gui_targets: Set[str] = {m.upper() for m in re.findall(r'openDrawer\(\s*["\'](scr-\d{3,4})["\']\s*\)', clean_js, re.IGNORECASE)}
    # 仕様書2.2に欠落している実GUI遷移先を検出します
    for target_scr in sorted(gui_targets - spec_dests):
        # 遷移欠落エラーを追加します
        errors.append(f"[SCR-TRN-MISSING] gui/app.js が遷移する '{target_scr}' が画面仕様書 2.2 画面遷移定義の遷移先にありません。")
    # 検出エラー一覧を返却します
    return errors


# 運用テンプレート（tpl_87〜tpl_98）の相対パス判定正規表現を定義します
OP_TEMPLATE_RE = re.compile(r"^templates/tpl_(?:8[7-9]|9[0-8])_.*\.md$")


# @spec FN-DOC-034 INT-DOC-034 checkHeadingBlankLines
# 見出し行（# 〜 ######）直後の空行が厳密に1行かを検査する関数です（EOF・コードブロック・Frontmatter除外）
def check_heading_blank_lines(lines: List[str], start: int, flags: List[bool], rel: str) -> List[str]:
    # 検出した空行違反メッセージの一覧を初期化します
    blank_errors: List[str] = []
    # 本文開始行から末尾まで1行ずつ走査します
    for idx in range(start, len(lines)):
        # フェンスドコードブロック内の行は検査対象外とします
        if flags[idx]:
            # 次の行へ進みます
            continue
        # ATX見出し行（#〜###### + 半角スペース）に一致するか判定します
        if not re.match(r"^(#{1,6}) (.*)$", lines[idx]):
            # 見出し以外の行は読み飛ばします
            continue
        # 見出し直後に続く連続空行数を数えるカウンタを初期化します
        blank_count = 0
        # 次の非空行の位置を探すインデックスを初期化します
        next_idx = idx + 1
        # 空行が続くあいだインデックスと空行数を進めます
        while next_idx < len(lines) and lines[next_idx].strip() == "":
            # 連続空行数を1増やします
            blank_count += 1
            # 確認位置を次の行へ進めます
            next_idx += 1
        # 見出しの後に非空行が存在しない（ファイル末尾EOF）場合は違反としません
        if next_idx >= len(lines):
            # 次の行へ進みます
            continue
        # 空行数が厳密に1行でない（0行または2行以上）場合は違反として記録します
        if blank_count != 1:
            # 行番号（1始まり）と現在の空行数を添えてエラーを追加します
            blank_errors.append(f"[HDG-BLANKLINE] {rel}:{idx + 1} 見出し直後は空行を厳密に1行にしてください（現在 {blank_count} 行）。")
    # 検出した違反一覧を返却します
    return blank_errors


# @spec FN-DOC-007 INT-DOC-007 checkFile
# 1つの図書を検査し、エラー一覧とID定義一覧を返す関数です
def check_file(path: Path, rel: str, stems: Dict[str, Path], forbidden: Set[str], ledger: Set[str]) -> Tuple[List[str], List[Tuple[str, int]]]:
    # エラーメッセージのリストを初期化します
    errors: List[str] = []
    # ID定義（ID, 行番号）のリストを初期化します
    defs: List[Tuple[str, int]] = []
    # 図書を行に分割します
    lines = path.read_text(encoding="utf-8").splitlines()
    # Frontmatterと本文開始位置を取得します
    fm, start = parse_frontmatter(lines)
    # コードブロック内判定を取得します
    flags = compute_fence_flags(lines, start)
    # 見出し直後の厳密な空行1行規則を検査して結果を追加します
    errors.extend(check_heading_blank_lines(lines, start, flags, rel))

    # 必須キーの存在を検査します
    for key in FM_KEYS:
        # キーが欠落していればエラーとします
        if key not in fm:
            # 欠落エラーを追加します
            errors.append(f"[FM-MISSING] {rel}:1 Frontmatter必須キー '{key}' がありません。")
    # versionの書式を検査します
    if "version" in fm and not re.fullmatch(r"\d+\.\d+\.\d+", fm["version"]):
        # 書式エラーを追加します
        errors.append(f"[FM-VALUE] {rel}:1 version '{fm['version']}' がSemVer形式ではありません。")
    # statusの値を検査します
    if "status" in fm and fm["status"] not in STATUSES:
        # 値エラーを追加します
        errors.append(f"[FM-VALUE] {rel}:1 status '{fm['status']}' は許可値ではありません。")
    # dateの書式を検査します
    if "date" in fm and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fm["date"]):
        # 書式エラーを追加します
        errors.append(f"[FM-VALUE] {rel}:1 date '{fm['date']}' がYYYY-MM-DD形式ではありません。")
    # doc_typeの値を検査します
    if "doc_type" in fm and fm["doc_type"] not in DOC_TYPES:
        # 値エラーを追加します
        errors.append(f"[FM-VALUE] {rel}:1 doc_type '{fm['doc_type']}' は許可値ではありません。")

    # 図書階層コードを図書IDから取得します
    tier_match = re.match(r"^(?:DOC|TPL)-([A-Z]+)-\d+", fm.get("id", ""))
    # 階層コード（取得できなければ空文字）を設定します
    tier = tier_match.group(1) if tier_match else ""
    # 見出し番号カウンタを初期化します
    counters: List[int] = []
    # 直前の見出しレベルを初期化します
    prev_level = 0
    # 検出した見出し（レベル, 本文）の一覧を初期化します
    seen_headings: List[Tuple[int, str]] = []

    # 本文行を1行ずつ走査します
    for idx in range(start, len(lines)):
        # 行文字列を取得します
        line = lines[idx]
        # 行番号（1始まり）を取得します
        lineno = idx + 1
        # ホスト絶対パスはコードブロック内も含めて検査します
        if PATH_PATTERN.search(line):
            # 絶対パスエラーを追加します
            errors.append(f"[PII-PATH] {rel}:{lineno} ホスト絶対パスが含まれています。")
        # コードブロック内の行は以降の検査から除外します
        if flags[idx]:
            # 次の行へ進みます
            continue
        # 見出し行かどうかを判定します
        head = re.match(r"^(#{1,6}) (.*)$", line)
        # 見出し行の検査処理です
        if head:
            # 見出しレベルを取得します
            level = len(head.group(1))
            # 見出し本文を取得します
            text = head.group(2).strip()
            # 見出しの記録へ追加します
            seen_headings.append((level, text))
            # 番号書式に適合するか判定します
            num_match = re.match(r"^(\d+(?:\.\d+){%d}) (\S.*)$" % (level - 1), text)
            # 解析済み番号リストを取得します（書式不正なら空）
            nums = [int(n) for n in num_match.group(1).split(".")] if num_match else []
            # 書式不正の場合の処理です
            if not num_match:
                # 書式エラーを追加します
                errors.append(f"[HDG-FORMAT] {rel}:{lineno} 見出しが章節項番号の書式に適合しません: {text}")
            # 階層飛ばしの場合の処理です
            if level > prev_level + 1:
                # 階層飛ばしエラーを追加します
                errors.append(f"[HDG-SKIP] {rel}:{lineno} 見出しレベルが直前から2段以上深くなっています: {text}")
                # 番号が解析できれば実番号、できなければ補完値でカウンタを更新します
                counters = nums if nums else counters + [1] * (level - len(counters))
            else:
                # 期待番号（直前の同階層+1、親が進んだ場合は1）を計算します
                expected = counters[: level - 1] + [(counters[level - 1] + 1) if len(counters) >= level else 1]
                # 書式適合かつ期待番号と不一致なら連番エラーとします
                if nums and nums != expected:
                    # 連番エラーを追加します
                    errors.append(f"[HDG-SEQ] {rel}:{lineno} 見出し番号が連番ではありません（期待 {'.'.join(map(str, expected))}）: {text}")
                # 違反の波及を避けるため期待番号をカウンタとして採用します
                counters = expected
            # 直前の見出しレベルを更新します
            prev_level = level
            # 見出しによるID定義を判定します（番号の後ろの先頭語）
            def_match = re.match(r"^\d+(?:\.\d+)*\s+[`*]*" + ID_PATTERN.pattern, text)
            # 見出し定義型のIDがあれば定義として記録します
            if def_match:
                # 定義されたID文字列を取り出します
                defs.append((re.search(ID_PATTERN, text).group(0), lineno))
        else:
            # 表の第1列によるID定義を判定します
            row_match = re.match(r"^\|\s*[*`]*" + ID_PATTERN.pattern + r"[*`]*\s*\|", line)
            # 表定義型のIDがあれば定義として記録します
            if row_match:
                # 定義されたID文字列を取り出します
                defs.append((re.search(ID_PATTERN, line).group(0), lineno))

        # インラインコードを除いた行を作成します
        plain = INLINE_CODE_PATTERN.sub("", line)
        # ID形式の文字列を走査して規約適合を検査します
        for id_match in ID_PATTERN.finditer(line):
            # 不適合の理由を判定します
            reason = judge_id(id_match, ledger)
            # 不適合であればエラーとします
            if reason:
                # ID書式エラーを追加します
                errors.append(f"[ID-PREFIX] {rel}:{lineno} {id_match.group(0)}: {reason}")
        # Obsidianリンクを走査して実在を検査します
        for link in WIKILINK_PATTERN.finditer(plain):
            # リンク先ファイル名（空なら同一図書、テーブル内エスケープ由来の末尾バックスラッシュを除去）を取得します
            target_stem = link.group(1).strip().rstrip("\\").strip()
            # リンク先見出しを取得します（テーブル内エスケープ由来の末尾バックスラッシュを除去）
            target_heading = (link.group(2) or "").strip().rstrip("\\").strip()
            # リンク先ファイルのパスを解決します
            target_path = path if not target_stem else stems.get(target_stem)
            # ファイルが解決できない場合の処理です
            if target_path is None:
                # 未解決エラーを追加します
                errors.append(f"[LNK-UNRESOLVED] {rel}:{lineno} リンク先ファイル '{target_stem}' が存在しません。")
            # 見出し指定があり、見出しが実在しない場合の処理です
            elif target_heading and target_heading not in list_headings(target_path):
                # 未解決エラーを追加します
                errors.append(f"[LNK-UNRESOLVED] {rel}:{lineno} リンク先見出し '{target_heading}' が {target_path.name} に存在しません。")
        # docs内図書へのMarkdown相対リンクを検査します
        if MDLINK_PATTERN.search(plain):
            # 相対リンクエラーを追加します
            errors.append(f"[LNK-MDREL] {rel}:{lineno} docs内図書へのMarkdown相対リンクは禁止です。")
        # 禁止語を検査します
        for word in sorted(forbidden):
            # 禁止語が含まれていればエラーとします
            if word in plain:
                # 禁止語エラーを追加します
                errors.append(f"[WRD-FORBIDDEN] {rel}:{lineno} 禁止語 '{word}' が含まれています。")

    # 第1章の固定見出しを検査します
    for level, text in CH1_HEADINGS:
        # 固定見出しが存在しなければエラーとします
        if (level, text) not in seen_headings:
            # 第1章欠落エラーを追加します
            errors.append(f"[CH1-MISSING] {rel}:1 第1章の固定見出し '{'#' * level} {text}' がありません。")

    # 定義元図書の違反を検査します
    for def_id, lineno in defs:
        # ID種別（接頭辞）を取得します
        kind = def_id.split("-")[0]
        # 定義元階層が規定されている種別で、図書階層が一致しなければエラーとします
        if kind in OWNER_TIERS and tier not in OWNER_TIERS[kind]:
            # 定義元違反エラーを追加します
            errors.append(f"[ID-OWNER] {rel}:{lineno} {def_id} は階層 {sorted(OWNER_TIERS[kind])} の図書で定義する必要があります。")
    # エラーとID定義を返却します
    return errors, defs


# @spec FN-DOC-001 INT-DOC-001 verifyDocSyntax
# 規約図書を読み込んで docs 配下の対象図書全体を検査する関数です
def check_docs(docs_root: Path, rules_root: Path) -> Tuple[List[str], Dict[str, int]]:
    # エラーリストを初期化します
    errors: List[str] = []
    # 禁止語を規約図書から読み込みます
    forbidden = read_rule_table(rules_root / "00_project_charter" / "03_documentation_standard.md", "禁止語リスト")
    # 分類コード台帳を規約図書から読み込みます
    ledger = read_rule_table(rules_root / "00_project_charter" / "04_id_numbering_rules.md", "分類コード台帳")
    # 静的SVG禁止要素リストを正本規約図書から動的読込します（HC-86-02案A・完全SSOT）
    raw_svg_tags = read_rule_table(rules_root / "00_project_charter" / "03_documentation_standard.md", "静的SVG禁止要素リスト")
    # 読込成功時は大文字小文字表記ゆれに備えて全要素を小文字へ正規化します
    forbidden_svg_tags = {tag.lower() for tag in raw_svg_tags} if raw_svg_tags is not None else None
    # 画面仕様書雛形（TPL-DD-007）からスキーマを読み込みます
    screen_schema = load_screen_spec_schema(rules_root / "templates" / "tpl_07_screen_specification.md")
    # 欠落または空の規約項目名を収集して診断性を高めます
    missing_rules: List[str] = []
    # 禁止語リスト欠落を記録します
    if forbidden is None:
        # 欠落項目名を追加します
        missing_rules.append("03_documentation_standard.md(禁止語リスト)")
    # 分類コード台帳欠落を記録します
    if ledger is None:
        # 欠落項目名を追加します
        missing_rules.append("04_id_numbering_rules.md(分類コード台帳)")
    # 静的SVG禁止要素リスト欠落・空表を記録します
    if not forbidden_svg_tags:
        # 欠落項目名を追加します
        missing_rules.append("03_documentation_standard.md(静的SVG禁止要素リスト)")
    # 画面仕様書雛形スキーマ欠落・自己検証異常を記録します
    if screen_schema is None:
        # 欠落項目名を追加します
        missing_rules.append("tpl_07_screen_specification.md(スキーマ/自己検証)")
    # いずれかが取得できない場合は規約不在エラーとして返します
    if missing_rules:
        # 欠落箇所を明示した規約不在エラーを返却します
        return [f"[RULE-MISSING] 規約表またはスキーマを読み込めません: {', '.join(missing_rules)}"], {"doc_syntax_files": 0}
    # 全図書のファイル名（拡張子なし）から実パスへの索引を作成します
    stems = {p.stem: p for p in sorted(docs_root.rglob("*.md"))}
    # 対象図書の件数を初期化します
    count = 0
    # 全図書横断のID定義記録（ID→場所）を初期化します
    seen: Dict[str, str] = {}
    # docs配下の全Markdownを走査します
    for path in sorted(docs_root.rglob("*.md")):
        # 検査対象外ディレクトリ配下はスキップします
        if EXCLUDED_DIRS & set(path.relative_to(docs_root).parts):
            # 次の図書へ進みます
            continue
        # 表示用の相対パスを作成します
        rel = path.relative_to(docs_root).as_posix()
        # UTF-8 読込を実行します（異常時は握りつぶさず報告）
        try:
            # 図書の全行を読み込みます
            head_lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError) as exc:
            # 読込不能エラーを追加します
            errors.append(f"[DOC-READ-ERR] {rel}:1 図書のUTF-8読込に失敗しました: {exc}")
            # 次の図書へ進みます
            continue
        # Frontmatterを解析します
        fm, start = parse_frontmatter(head_lines)
        # doc_standard を持たない図書の扱いを分岐します
        if "doc_standard" not in fm:
            # 運用テンプレート（tpl_87〜tpl_98）は見出し直後空行1行規則のみ単独検査します
            if OP_TEMPLATE_RE.match(rel):
                # フェンスドコードブロック内判定を取得します
                op_flags = compute_fence_flags(head_lines, start)
                # 見出し直後空行1行規則の違反を集約します
                errors.extend(check_heading_blank_lines(head_lines, start, op_flags, rel))
            # 既存のFrontmatter・章番号・ID規則は適用せず次の図書へ進みます
            continue
        # 対象図書数を加算します
        count += 1
        # 図書を検査します
        file_errors, defs = check_file(path, rel, stems, forbidden, ledger)
        # 図書内のエラーを集約します
        errors.extend(file_errors)
        # 実画面仕様書 (DOC-DD-007 / detail_design) に対してのみインスタンス検証とGUIクロスチェックを実行します
        if fm.get("id") == "DOC-DD-007" and fm.get("doc_type") == "detail_design":
            # 画面仕様書固有の厳格検証を実行します
            scr_errors, scr_info = check_screen_specification(path, rel, head_lines, start, screen_schema, forbidden_svg_tags)
            # 画面仕様書エラーを集約します
            errors.extend(scr_errors)
            # 実GUI実装が存在する場合は乖離クロスチェックを実行します
            errors.extend(check_gui_screen_cross_ref(docs_root.parent, scr_info))
        # ID定義の二重定義を検査します
        for def_id, lineno in defs:
            # 既に定義済みであれば二重定義エラーとします
            if def_id in seen:
                # 二重定義エラーを追加します
                errors.append(f"[ID-DUP] {rel}:{lineno} {def_id} は {seen[def_id]} で既に定義されています。")
            else:
                # 初出のIDは定義場所を記録します
                seen[def_id] = f"{rel}:{lineno}"
    # エラーと統計を返却します
    return errors, {"doc_syntax_files": count}


# @spec FN-DOC-008 INT-DOC-008 verifyDocSyntaxMain
# メインエントリポイント関数です
def main(argv: Optional[List[str]] = None) -> int:
    # 引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="設計図書 記述構文検査器")
    # 検査対象のdocsルートを指定する引数を追加します
    parser.add_argument("--docs-root", type=Path, default=Path(__file__).resolve().parents[4] / "docs", help="検査対象のdocsディレクトリ")
    # 規約図書を含むdocsルートを指定する引数を追加します
    parser.add_argument("--rules-root", type=Path, default=Path(__file__).resolve().parents[4] / "docs", help="規約図書を含むdocsディレクトリ")
    # 出力形式を指定する引数を追加します
    parser.add_argument("--format", choices=["text", "json"], default="text", help="出力形式")
    # 引数を解析します
    args = parser.parse_args(argv)
    # docsルートの存在を確認します
    if not args.docs_root.is_dir():
        # 入力異常を標準エラーへ出力します
        print(f"エラー: {args.docs_root.name} ディレクトリが存在しません。", file=sys.stderr)
        # 入出力異常の終了コードを返却します
        return 2
    # 検査を実行します
    errors, stats = check_docs(args.docs_root, args.rules_root)
    # JSON形式の出力処理です
    if args.format == "json":
        # 結果をJSONで出力します
        print(json.dumps({"status": "PASS" if not errors else "FAIL", "error_count": len(errors), "stats": stats, "errors": errors}, ensure_ascii=False, indent=2))
    else:
        # 検査対象図書数を出力します
        print(f"[verify_doc_syntax] 対象図書: {stats['doc_syntax_files']} 件")
        # 各エラーを出力します
        for err in errors:
            # エラー行を出力します
            print(err)
        # 総合判定を出力します
        print(f"RESULT: {'PASS' if not errors else 'FAIL'} ({len(errors)} violations)")
    # 規約図書・雛形不在時は終了コード2を返却します
    if any(err.startswith("[RULE-MISSING]") for err in errors):
        # 入出力/規約異常の終了コード2を返します
        return 2
    # 違反の有無で終了コードを返却します
    return 0 if not errors else 1


# スクリプトとして実行された場合のみメイン関数を呼び出します
if __name__ == "__main__":
    # 終了コードを指定してプロセスを終了します
    sys.exit(main())
