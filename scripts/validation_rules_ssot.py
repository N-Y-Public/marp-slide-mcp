#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-DOC-002
"""検証ルールSSOT共通モジュール (PRG-DOC-002)。

ID採番規則、Q-09衛生・機密検出および全体消費マスク、正本規約図書からの
動的ルール読込、PBI/AC検証、およびStage B完了判定を一元提供する最下層共通モジュール。
循環インポートを構造的に防ぐため、Python標準ライブラリのみに依存する。
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールを読み込みます
import argparse
# テストコード固定パス静的検査用の構文木モジュールを読み込みます
import ast
# 正規表現マッチングモジュールを読み込みます
import re
# Git履歴・ツリー検査用のサブプロセス実行モジュールを読み込みます
import subprocess
# 標準入出力および終了コード制御モジュールを読み込みます
import sys
# オブジェクト指向パス操作モジュールを読み込みます
from pathlib import Path
# 型アノテーション定義を読み込みます
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# ID採番規則 SSOT 定数（04_id_numbering_rules.md §2.1 / §3.1 / §4.1 準拠）
# ---------------------------------------------------------------------------
# 図書階層コードの集合を定義します
TIERS: Set[str] = {"IDX", "GOV", "REQ", "BD", "DD", "TST", "RTM"}
# 固定の副種別を持つID種別と、その許可副種別集合を定義します
FIXED_SUB: Dict[str, Set[str]] = {
    # 要件IDの副種別（業務・機能・非機能・制約）を定義します
    "REQ": {"BIZ", "FNC", "NFR", "CON"},
    # データ形式IDの副種別を定義します
    "DAT": {"DBT", "FIL", "TYP"},
    # テストケースIDの副種別を定義します
    "TEST": {"UT", "IT", "ST"},
    # テスト結果IDの副種別を定義します
    "TRS": {"UT", "IT", "ST"},
    # 図書IDの副種別を定義します
    "DOC": TIERS,
    # 雛形IDの副種別を定義します
    "TPL": TIERS,
}
# 副種別を持たないID種別の集合を定義します
NO_SUB: Set[str] = {"PBI", "ADR", "FNC", "SCR", "TRN", "ASM"}
# 分類コード台帳の分類コードを副種別に使うID種別の集合を定義します
LEDGER_KINDS: Set[str] = {"EXT", "ERR", "MOD", "CLS", "INT", "PRG", "FN"}
# ID種別ごとの定義元図書階層を定義します
OWNER_TIERS: Dict[str, Set[str]] = {
    # 要件IDは要件定義書で定義します
    "REQ": {"REQ"},
    # 方式判断記録・機能・外部I/F・エラーは基本設計で定義します
    "ADR": {"BD"},
    "FNC": {"BD"},
    "EXT": {"BD"},
    "ERR": {"BD"},
    # 画面・遷移・モジュール・クラス・内部I/F・プログラム・関数・データ形式は詳細設計で定義します
    "SCR": {"DD"},
    "TRN": {"DD"},
    "MOD": {"DD"},
    "CLS": {"DD"},
    "INT": {"DD"},
    "PRG": {"DD"},
    "FN": {"DD"},
    "DAT": {"DD"},
    # テストケース・テスト結果はテスト図書で定義します
    "TEST": {"TST"},
    "TRS": {"TST"},
    # 図書IDは索引で定義します
    "DOC": {"IDX"},
}
# 検査から除外する、ID形式に見えるが規約対象外の語を定義します
IGNORED_IDS: Set[str] = {"SHA-256", "SHA-384", "SHA-512", "AES-256", "ECMA-376"}
# 設計図書全体のID形式正規表現（種別・副種別2〜4文字・連番3〜4桁・子ID接尾辞）です
ID_PATTERN: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z0-9-])([A-Z]{2,5})(?:-([A-Z]{2,4}))?-(\d{3,4})((?:-(?:AC|IN|OUT|F|R|C)\d{2})*)(?![A-Za-z0-9-])"
)
# PBI識別子（3〜4桁）を抽出する正規表現です
PAT_PBI: re.Pattern[str] = re.compile(r"\bPBI-\d{3,4}\b")
# 要件ID（BIZ/FNC/NFR/CON + 3〜4桁）を抽出する正規表現です
PAT_REQ: re.Pattern[str] = re.compile(r"\bREQ-(?:BIZ|FNC|NFR|CON)-\d{3,4}\b")
# モジュールID（副種別2〜4文字 + 3〜4桁）を抽出する正規表現です
PAT_MOD: re.Pattern[str] = re.compile(r"\bMOD-[A-Z]{2,4}-\d{3,4}\b")
# プログラム仕様ID（副種別2〜4文字 + 3〜4桁）を抽出する正規表現です
PAT_PRG: re.Pattern[str] = re.compile(r"\bPRG-[A-Z]{2,4}-\d{3,4}\b")
# 内部I/F仕様ID（副種別2〜4文字 + 3〜4桁）を抽出する正規表現です
PAT_INT: re.Pattern[str] = re.compile(r"\bINT-[A-Z]{2,4}-\d{3,4}\b")
# 関数仕様ID（副種別2〜4文字 + 3〜4桁）を抽出する正規表現です
PAT_FN: re.Pattern[str] = re.compile(r"\bFN-[A-Z]{2,4}-\d{3,4}\b")
# テストケースID（UT/IT/ST + 3〜4桁）を抽出する正規表現です
PAT_TEST: re.Pattern[str] = re.compile(r"\bTEST-(?:UT|IT|ST)-\d{3,4}\b")
# ソースコードコメント行内 @spec 行全体からID列候補を抽出する正規表現です
PAT_TAG_SPEC_LINE: re.Pattern[str] = re.compile(r"(?:#|//)[^\r\n]*@spec\s+([^\r\n]+)")
# @spec 行内の有効IDトークンを判定する正規表現です
PAT_SPEC_TOKEN: re.Pattern[str] = re.compile(
    r"^(?:MOD|PRG|INT|FN|EXT|ERR|SCR|TRN|DAT|REQ|PBI|TEST|TRS)-[A-Z0-9-]+$"
)
# テストコード内の @test タグを抽出する正規表現です
PAT_TAG_TEST: re.Pattern[str] = re.compile(r"@test\s+(TEST-(?:UT|IT|ST)-\d{3,4})")

# ---------------------------------------------------------------------------
# Q-09 衛生・機密検出および全体消費マスク SSOT 定数
# ---------------------------------------------------------------------------
# 自己定義行のQ-09誤検知を避けるため文字列連結で共通ルート接頭辞を構築します
_HOST_PATH_ROOT_PREFIX: str = (
    "(?:"
    + "/Us" + "ers/"
    + "|/ho" + "me/[A-Za-z0-9_.-]+"
    + "|/ro" + "ot/"
    + "|(?<![A-Za-z0-9_])[A-Za-z]:" + r"[/\\]"
    + ")"
)
# ホスト絶対パス検出用正規表現です（先頭セグメント一致で網羅検出しURLスキームを除外します）
HOST_PATH_PATTERN: re.Pattern[str] = re.compile(
    _HOST_PATH_ROOT_PREFIX + r"[^\s\"'`<>|()\[\]{},;:/\\]"
)
# ホスト絶対パスマスク用正規表現です（空白・引用符・括弧前まで全体消費し後半露出を防ぎます）
HOST_PATH_MASK_RE: re.Pattern[str] = re.compile(
    _HOST_PATH_ROOT_PREFIX + r"[^\s\"'`<>|()\[\]{},;]*"
)
# ハングル文字（音節ブロック終端 U+D7AF 含む・互換Jamo）検出用正規表現です
HANGUL_PATTERN: re.Pattern[str] = re.compile(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]")
# PEM形式の秘密鍵開始マーカ検出用正規表現です（文字列連結で自己検知を回避します）
PRIVATE_KEY_PATTERN: re.Pattern[str] = re.compile(
    "-----BE" + "GIN [A-Z0-9 ]*PRI" + "VATE KEY-----"
)
# GitHub PAT および Bearer 認証トークン検出・マスク用正規表現です
TOKEN_MASK_RE: re.Pattern[str] = re.compile(
    r"(?:ghp_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{10,}|Bearer\s+[A-Za-z0-9._-]{8,})"
)

# ---------------------------------------------------------------------------
# PBI / AC 構造検証・完了判定 SSOT 定数
# ---------------------------------------------------------------------------
# PBI配置ディレクトリと許容status値集合の対応定義です
PBI_DIR_ALLOWED_STATUSES: Dict[str, Set[str]] = {
    # 未着手ディレクトリは todo のみ許可します
    "todo": {"todo"},
    # 進行中ディレクトリは designing/implementing/testing を許可します
    "in_progress": {"designing", "implementing", "testing"},
    # 完了ディレクトリは done のみ許可します
    "done": {"done"},
}
# PBI Frontmatter必須キー一覧です
REQUIRED_PBI_FM_KEYS: List[str] = [
    # PBI識別子です
    "pbi_id",
    # タイトルです
    "title",
    # 種別です
    "type",
    # ステータスです
    "status",
    # 優先度です
    "priority",
    # 関連Issue番号配列です
    "related_issue_numbers",
    # 関連要件ID配列です
    "related_req_ids",
    # 関連モジュールID配列です
    "related_mod_ids",
    # 関連テストID配列です
    "related_test_ids",
]
# PBI必須見出し一覧です
REQUIRED_PBI_HEADINGS: List[str] = [
    # 第1章見出しです
    "## 1. ユーザーストーリー / 背景 (Why & Who)",
    # 第2章見出しです
    "## 2. スコープと仕様概要 (What)",
    # 第2.1節見出しです
    "### 2.1 やること (In Scope)",
    # 第2.2節見出しです
    "### 2.2 やらないこと (Out of Scope)",
    # 第3章見出しです
    "## 3. 受け入れ基準 (Acceptance Criteria)",
    # 第4章見出しです
    "## 4. 影響範囲・技術的メモ (Impact & Notes)",
    # 第5章見出しです
    "## 5. 実行ログ・トレーサビリティ記録 (AI記入欄)",
]
# PBI Frontmatterの各enumフィールド許可値です
VALID_PBI_TYPES: Set[str] = {"feature", "enhancement", "bugfix"}
# PBI statusフィールドの許可値集合です
VALID_PBI_STATUSES: Set[str] = {"todo", "designing", "implementing", "testing", "done"}
# PBI priorityフィールドの許可値集合です
VALID_PBI_PRIORITIES: Set[str] = {"high", "medium", "low"}
# AC定義行の開始パターン（チェックボックス大小x対応）です
AC_LINE_PATTERN: re.Pattern[str] = re.compile(r"^-\s*\[([ xX])\]\s*\*\*AC-(\d+):\*\*(.*)$")
# AC本文の Given→When→Then 出現順序検査パターンです
AC_GWT_PATTERN: re.Pattern[str] = re.compile(r"\bGiven\b.+\bWhen\b.+\bThen\b", re.DOTALL)


# @spec FN-DOC-021 INT-DOC-021 _defaultRulesRoot
# リポジトリルートのdocsディレクトリを規定解決する補助関数です
def _default_rules_root() -> Path:
    # scripts/validation_rules_ssot.py から1階層上の docs/ を返します
    return Path(__file__).resolve().parents[1] / "docs"


# ---------------------------------------------------------------------------
# 正本ルール図書動的ローダー
# ---------------------------------------------------------------------------
# @spec FN-DOC-002 INT-DOC-002 readRuleTable
# 規約表（指定見出し章のMarkdown表第1列のバッククォート付き語）を読み出す互換関数です
def read_rule_table(path: Path, heading_keyword: str) -> Optional[Set[str]]:
    # 規約図書が存在しない場合は None を返却します
    if not path.is_file():
        # 取得不能を返します
        return None
    # 抽出した規約語集合を初期化します
    values: Set[str] = set()
    # 対象章の内外フラグを初期化します
    in_section = False
    # コードブロック内外フラグを初期化します
    in_fence = False
    # 図書を行単位で走査します
    for line in path.read_text(encoding="utf-8").splitlines():
        # コードフェンス開始・終了行を判定します
        if line.lstrip().startswith(("```", "~~~")):
            # フェンス状態を反転します
            in_fence = not in_fence
            # 次の行へ進みます
            continue
        # フェンス内は走査対象外とします
        if in_fence:
            # 次の行へ進みます
            continue
        # 見出し行なら対象章の内外を更新します
        if re.match(r"^#{1,6} ", line):
            # キーワード一致で章の内外を切り替えます
            in_section = heading_keyword in line
            # 次の行へ進みます
            continue
        # 対象章内の表行のみ解析します
        if in_section and line.startswith("|"):
            # 第1列セルを取り出します
            first_cell = line.strip().strip("|").split("|")[0].strip()
            # バッククォートで囲まれた語のみ採用します
            matched = re.fullmatch(r"`([^`]+)`", first_cell)
            # 一致したら集合へ追加します
            if matched:
                # 規約語を登録します
                values.add(matched.group(1))
    # 集計結果を返却します
    return values


# @spec FN-DOC-021 INT-DOC-021 loadRuleTableStrict
# 正本規約表を読み込み、不在・空集合時は [RULE-MISSING] ValueError を送出する関数です
def load_rule_table_strict(path: Path, heading_keyword: str) -> Set[str]:
    # 共通の規約表パーサーを呼び出します
    values = read_rule_table(path, heading_keyword)
    # 規約図書不在または対象語が空集合の場合は Fail-Closed で例外送出します
    if not values:
        # 規約不在エラーを送出します
        raise ValueError(
            f"[RULE-MISSING] 規約図書 '{path.name}' の章 '{heading_keyword}' から規約表を読み込めません。"
        )
    # 検証済み規約語集合を返却します
    return values


# @spec FN-DOC-021 INT-DOC-021 loadForbiddenWords
# 正本禁止語リストを rules_root から厳格読込する補助関数です
def load_forbidden_words(rules_root: Optional[Path] = None) -> Set[str]:
    # 規定ルールルートを解決します
    root = rules_root if rules_root is not None else _default_rules_root()
    # 03_documentation_standard.md の禁止語リストを厳格読込します
    return load_rule_table_strict(root / "00_project_charter" / "03_documentation_standard.md", "禁止語リスト")


# @spec FN-DOC-021 INT-DOC-021 loadClassificationLedger
# 正本分類コード台帳を rules_root から厳格読込する補助関数です
def load_classification_ledger(rules_root: Optional[Path] = None) -> Set[str]:
    # 規定ルールルートを解決します
    root = rules_root if rules_root is not None else _default_rules_root()
    # 04_id_numbering_rules.md の分類コード台帳を厳格読込します
    return load_rule_table_strict(root / "00_project_charter" / "04_id_numbering_rules.md", "分類コード台帳")


# @spec FN-DOC-006 INT-DOC-006 judgeId
# ID文字列が種別・副種別の規約に適合するか判定し、不適合理由を返す共通関数です
def judge_id(match: "re.Match[str]", ledger: Set[str]) -> Optional[str]:
    # ID全体文字列を取得します
    full = match.group(0)
    # 規約対象外の語は適合扱いとします
    if full in IGNORED_IDS:
        # 問題なしを返します
        return None
    # 種別と副種別を取得します
    kind, sub = match.group(1), match.group(2)
    # 副種別を持たない種別の場合です
    if kind in NO_SUB:
        # 副種別が付いていれば不適合です
        return f"種別 {kind} は副種別を持たない" if sub else None
    # 固定副種別を持つ種別の場合です
    if kind in FIXED_SUB:
        # 許可集合に含まれていれば適合です
        return None if sub in FIXED_SUB[kind] else f"種別 {kind} の副種別 '{sub}' は未登録"
    # 分類コード台帳を使う種別の場合です
    if kind in LEDGER_KINDS:
        # 台帳登録済みであれば適合です
        return None if sub in ledger else f"種別 {kind} の分類コード '{sub}' は台帳に未登録"
    # 未登録種別は不適合とします
    return f"種別 '{kind}' は未登録"


# ---------------------------------------------------------------------------
# Q-09 衛生・機密検出 SSOT 関数
# ---------------------------------------------------------------------------
# @spec FN-DOC-022 INT-DOC-022 scanQ09Violations
# テキストを行単位走査し、Q-09統一禁止パターン違反一覧を返す関数です
def scan_q09_violations(text: str, check_tokens: bool = True) -> List[Tuple[int, str, str]]:
    # 検出された（1始まり行番号, 種別コード, 説明文）一覧を初期化します
    violations: List[Tuple[int, str, str]] = []
    # 全行を行番号付きで走査します
    for lineno, line in enumerate(text.splitlines(), start=1):
        # ホスト固有絶対パスの混入を検査します
        if HOST_PATH_PATTERN.search(line):
            # ホスト絶対パス違反を追加します
            violations.append((lineno, "Q-09-PATH", "ホスト固有絶対パスが含まれています。"))
        # PEM秘密鍵ヘッダの混入を検査します
        if PRIVATE_KEY_PATTERN.search(line):
            # 秘密鍵ヘッダ違反を追加します
            violations.append((lineno, "Q-09-KEY", "秘密鍵ヘッダが含まれています。"))
        # ハングル文字の混入を検査します
        if HANGUL_PATTERN.search(line):
            # 非許可文字混入違反を追加します
            violations.append((lineno, "Q-09-CHAR", "韓国語（ハングル文字）が混入しています。"))
        # 認証トークン・PAT検査が有効な場合のみ照合します
        if check_tokens and TOKEN_MASK_RE.search(line):
            # 認証トークン混入違反を追加します
            violations.append((lineno, "Q-09-TOKEN", "認証トークンまたはPATパターンが含まれています。"))
    # 違反一覧を返却します
    return violations


# ---------------------------------------------------------------------------
# PBI Frontmatter / AC 解析・検証・完了判定 SSOT 関数
# ---------------------------------------------------------------------------
# @spec FN-DOC-023 INT-DOC-023 parsePbiFrontmatter
# 先頭YAML Frontmatterを厳密に解析し、(辞書, 本文開始行番号, 生Frontmatter本文) を返す関数です
def parse_pbi_frontmatter(content: str) -> Tuple[Dict[str, str], int, str]:
    # テキストを行配列へ分割します
    lines = content.splitlines()
    # 先頭行が区切り線でなければFrontmatterなしとして返します
    if not lines or lines[0].strip() != "---":
        # 空結果を返却します
        return {}, 0, ""
    # 2行目以降で終端区切り線を探索します
    for end in range(1, len(lines)):
        # 終端区切り線を発見した場合
        if lines[end].strip() == "---":
            # 解析済みキー辞書を初期化します
            data: Dict[str, str] = {}
            # Frontmatter内の各行を切り出します
            fm_lines = lines[1:end]
            # 行ごとにキー・値ペアを抽出します
            for row in fm_lines:
                # トップレベルの key: value 行を照合します
                matched = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", row)
                # 一致した場合のみ処理します
                if matched:
                    # 値本体から行末YAMLコメントを除去します（引用符内 # は簡易保持）
                    raw_val = matched.group(2).strip()
                    # 引用符非含有または閉じ引用符後のみコメントを切り落とします
                    cleaned_val = re.sub(r"\s+#.*$", "", raw_val).strip()
                    # 前後の二重/単一引用符を除去して辞書へ格納します
                    data[matched.group(1)] = cleaned_val.strip('"').strip("'")
            # 辞書・本文開始インデックス・生本文を返却します
            return data, end + 1, "\n".join(fm_lines)
    # 終端が見つからない場合はFrontmatterなしとして返します
    return {}, 0, ""


# @spec FN-DOC-025 INT-DOC-025 extractPbiAcEntries
# 単一行および複数行継続のACエントリ一覧を正規化抽出する関数です
def extract_pbi_ac_entries(content: str) -> List[Dict[str, Any]]:
    # 本文開始位置を取得します
    _, body_start, _ = parse_pbi_frontmatter(content)
    # 全行配列を取得します
    lines = content.splitlines()
    # 抽出済みACエントリリストを初期化します
    entries: List[Dict[str, Any]] = []
    # 現在組み立て中のACエントリを保持します
    current: Optional[Dict[str, Any]] = None
    # 本文行のみ走査します
    for idx in range(body_start, len(lines)):
        # 行文字列を取得します
        line = lines[idx]
        # 前後空白を除いた文字列を取得します
        stripped = line.strip()
        # AC開始行であるか照合します
        ac_match = AC_LINE_PATTERN.match(stripped)
        # 新しいAC開始行が見つかった場合
        if ac_match:
            # 直前ACがあれば確定します
            if current is not None:
                # エントリをリストへ追加します
                entries.append(current)
            # 新しいACエントリ辞書を生成します
            current = {
                # チェックボックス文字（' ', 'x', 'X'）です
                "mark": ac_match.group(1),
                # AC番号文字列です
                "ac_num": ac_match.group(2),
                # 開始行番号（1始まり）です
                "line_no": idx + 1,
                # AC本文パーツ一覧です
                "parts": [ac_match.group(3).strip()] if ac_match.group(3).strip() else [],
            }
            # 次の行へ進みます
            continue
        # 組み立て中ACの継続行判定を行います
        if current is not None:
            # 見出し・別箇条書き・空行ならAC継続を終了します
            if not stripped or stripped.startswith(("#", "- ", "* ", "|", "---", ">")):
                # 現在ACを確定します
                entries.append(current)
                # 状態をリセットします
                current = None
            else:
                # インデント継続行をAC本文へ連結します
                current["parts"].append(stripped)
    # ループ末尾に未確定ACが残っていれば確定します
    if current is not None:
        # エントリをリストへ追加します
        entries.append(current)
    # パーツを単一スペース結合して正規化テキストを付与します
    for entry in entries:
        # 結合済みAC本文を格納します
        entry["body"] = " ".join(entry.pop("parts")).strip()
    # 抽出済みAC一覧を返却します
    return entries


# @spec FN-DOC-024 INT-DOC-024 evaluatePbiAcCompletion
# PBI Frontmatter status 厳密一致と全AC達成状況を単一基準で判定する関数です
def evaluate_pbi_ac_completion(
    content: str,
    expected_statuses: Set[str],
) -> Tuple[bool, Dict[str, Any]]:
    # 先頭Frontmatterのみを厳密解析します（本文中の status 誤一致を排除します）
    fm_data, _, _ = parse_pbi_frontmatter(content)
    # Frontmatterの status 値を取得します
    actual_status = fm_data.get("status", "")
    # statusが許容集合に含まれるか判定します
    is_valid_status = actual_status in expected_statuses
    # 全ACエントリを正規化抽出します
    ac_entries = extract_pbi_ac_entries(content)
    # 達成済み（x/X）AC件数を集計します
    checked_count = sum(1 for item in ac_entries if item["mark"] in ("x", "X"))
    # 未達成（空白）AC件数を集計します
    unchecked_count = sum(1 for item in ac_entries if item["mark"] == " ")
    # 完了可否を単一基準で算出します
    is_complete = is_valid_status and checked_count >= 1 and unchecked_count == 0
    # 判定詳細辞書を返却します
    return is_complete, {
        # 実際のFrontmatter status値です
        "status": actual_status,
        # status一致フラグです
        "is_valid_status": is_valid_status,
        # 達成済みAC件数です
        "checked_count": checked_count,
        # 未達成AC件数です
        "unchecked_count": unchecked_count,
        # 全AC件数です
        "total_ac_count": len(ac_entries),
    }


# @spec FN-DOC-025 INT-DOC-025 validatePbiContent
# PBIの構造・値ドメイン・配置整合・引用・全AC順序・動的禁止語・Q-09を一括検証する関数です
def validate_pbi_content(
    content: str,
    dir_name: Optional[str] = None,
    rules_root: Optional[Path] = None,
) -> Dict[str, Any]:
    # 違反メッセージリストを初期化します
    violations: List[str] = []
    # Frontmatterを厳密解析します
    fm_data, _, fm_body = parse_pbi_frontmatter(content)
    # PBI IDおよびstatusの初期値を設定します
    pbi_id = "UNKNOWN"
    # statusの初期値を設定します
    pbi_status = ""
    # Frontmatter関連Issue番号集合を初期化します
    fm_issue_nums: Set[int] = set()

    # 1. Frontmatter必須キー・値ドメイン検証
    if not fm_body:
        # Frontmatter欠落エラーを記録します
        violations.append("[PBI-FM-ERR] 有効なYAML Frontmatterが存在しません。")
    else:
        # 必須9キーすべての存在を検査します
        for req_key in REQUIRED_PBI_FM_KEYS:
            # キーが行頭に存在しない場合
            if not re.search(rf"^{re.escape(req_key)}:", fm_body, re.MULTILINE):
                # 必須キー欠落エラーを記録します
                violations.append(f"[PBI-FM-KEY] Frontmatter必須キー '{req_key}' が欠落しています。")
        # pbi_id の書式（3〜4桁）を検証します
        raw_pbi_id = fm_data.get("pbi_id", "")
        # 正規表現に完全一致する場合のみ採用します
        if re.fullmatch(r"PBI-\d{3,4}", raw_pbi_id):
            # 抽出したPBI IDを設定します
            pbi_id = raw_pbi_id
        else:
            # 不正IDエラーを記録します
            violations.append(f"[PBI-META-ERR] Frontmatter 'pbi_id' が不正です: '{raw_pbi_id}'")
        # type の許可値ドメインを検証します
        raw_type = fm_data.get("type", "")
        # 許可値外であればエラーとします
        if raw_type not in VALID_PBI_TYPES:
            # type不正エラーを記録します
            violations.append(f"[PBI-META-ERR] Frontmatter 'type' が不正です: '{raw_type}'")
        # status の許可値ドメインを検証します
        pbi_status = fm_data.get("status", "")
        # 許可値外であればエラーとします
        if pbi_status not in VALID_PBI_STATUSES:
            # status不正エラーを記録します
            violations.append(f"[PBI-META-ERR] Frontmatter 'status' が不正です: '{pbi_status}'")
        # priority の許可値ドメインを検証します
        raw_prio = fm_data.get("priority", "")
        # 許可値外であればエラーとします
        if raw_prio not in VALID_PBI_PRIORITIES:
            # priority不正エラーを記録します
            violations.append(f"[PBI-META-ERR] Frontmatter 'priority' が不正です: '{raw_prio}'")
        # 配置ディレクトリ指定時は status との整合性を検査します
        if dir_name in PBI_DIR_ALLOWED_STATUSES and pbi_status in VALID_PBI_STATUSES:
            # 許可集合に含まれなければ不整合エラーとします
            if pbi_status not in PBI_DIR_ALLOWED_STATUSES[dir_name]:
                # 配置/status不整合エラーを記録します
                violations.append(
                    f"[PBI-STATUS-ERR] status '{pbi_status}' が配置先 '{dir_name}/' と一致しません。"
                )
        # related_issue_numbers の整数配列書式を検証します
        issue_nums_match = re.search(r"^related_issue_numbers:\s*(.+)$", fm_body, re.MULTILINE)
        # 行が存在する場合のみ書式照合します
        if issue_nums_match:
            # 値文字列を取得します
            raw_issue_val = issue_nums_match.group(1).strip()
            # 整数配列書式に一致するか確認します
            fmt_match = re.match(r"^\[\s*(\d+(?:\s*,\s*\d+)*)?\s*\](?:\s*#.*)?$", raw_issue_val)
            # 不正書式であればエラーとします
            if not fmt_match:
                # related_issue_numbers書式エラーを記録します
                violations.append(
                    "[PBI-FM-ISSUE] Frontmatterキー 'related_issue_numbers' は整数配列（例: [35] または []）形式で記述してください。"
                )
            elif fmt_match.group(1):
                # 整数Issue番号集合を抽出します
                fm_issue_nums = {
                    int(tok.strip()) for tok in fmt_match.group(1).split(",") if tok.strip().isdigit()
                }

    # 2. 必須関連Issue引用ブロックの検証
    content_lines = content.splitlines()
    # 引用ブロック開始インデックスを初期化します
    quote_start_idx: Optional[int] = None
    # ヘッダー直後テキストを初期化します
    quote_inline_val = ""
    # 全行から引用ヘッダーを探索します
    for idx, line in enumerate(content_lines):
        # 引用ヘッダー行と一致するか判定します
        m_quote = re.match(r"^>\s*関連\s*GitHub\s*Issue:(.*)$", line)
        # 一致した場合は位置を記録して終了します
        if m_quote:
            # 開始行インデックスを記録します
            quote_start_idx = idx
            # ヘッダー直後テキストを記録します
            quote_inline_val = m_quote.group(1).strip()
            # 最初の引用ブロックのみ検証します
            break
    # 引用ブロックが存在しない場合
    if quote_start_idx is None:
        # 引用ブロック欠落エラーを記録します
        violations.append("[PBI-ISSUE-QUOTE] 必須の関連Issue引用ブロック（'> 関連 GitHub Issue: ...'）が存在しません。")
    else:
        # 連続引用行を収集します
        quote_lines = [content_lines[quote_start_idx]]
        # 次行インデックスを初期化します
        next_q_idx = quote_start_idx + 1
        # 連続する引用行を結合します
        while next_q_idx < len(content_lines) and content_lines[next_q_idx].lstrip().startswith(">"):
            # 継続行を追加します
            quote_lines.append(content_lines[next_q_idx])
            # 次行へ進みます
            next_q_idx += 1
        # 非空内容の有無を判定します
        has_quote_body = bool(quote_inline_val) or any(
            re.sub(r"^>\s*", "", ql).strip() for ql in quote_lines[1:]
        )
        # 内容が空の場合は違反を記録します
        if not has_quote_body:
            # 引用ブロック空エラーを記録します
            violations.append("[PBI-ISSUE-QUOTE] 関連Issue引用ブロック（'> 関連 GitHub Issue:'）の内容が空です。")
        elif fm_issue_nums:
            # 引用ブロック全文を結合します
            quote_block_text = "\n".join(quote_lines)
            # 引用内の全Issue番号を抽出します
            quote_nums = {
                int(m)
                for m in re.findall(r"(?:Issue\s*#|\[#|/issues/|#)(\d+)", quote_block_text, flags=re.IGNORECASE)
            }
            # 欠落しているIssue番号を特定します
            missing_quote_nums = sorted(fm_issue_nums - quote_nums)
            # 欠落がある場合は不整合エラーを記録します
            if missing_quote_nums:
                # 引用不整合エラーを記録します
                violations.append(
                    f"[PBI-ISSUE-QUOTE] 関連Issue引用ブロック（'> 関連 GitHub Issue:'）に Frontmatter の related_issue_numbers ({missing_quote_nums}) が含まれていません。"
                )

    # 3. 必須見出し検証
    for req_heading in REQUIRED_PBI_HEADINGS:
        # 必須見出しが存在しない場合
        if req_heading not in content:
            # 見出し欠落エラーを記録します
            violations.append(f"[PBI-HDG-ERR] 必須見出し '{req_heading}' が存在しません。")

    # 4. 正本禁止語リストの動的読込（Fail-Closed）
    forbidden_words: Set[str] = set()
    # 規約図書読込を試行します
    try:
        # 正本禁止語リストを読み込みます
        forbidden_words = load_forbidden_words(rules_root=rules_root)
    except ValueError as exc:
        # 読込不能時は [RULE-MISSING] 違反として遮断します
        violations.append(str(exc))

    # 5. 全ACの Given→When→Then 順序および禁止曖昧語検査
    ac_entries = extract_pbi_ac_entries(content)
    # ACが1件も存在しない場合
    if not ac_entries:
        # AC未定義エラーを記録します
        violations.append("[PBI-AC-EMPTY] 受け入れ基準（AC-1〜）が1件も定義されていません。")
    else:
        # 全ACを1件ずつ厳格検証します
        for entry in ac_entries:
            # 正規化済みAC本文を取得します
            ac_body = entry["body"]
            # Given → When → Then の出現順序を検査します
            if not AC_GWT_PATTERN.search(ac_body):
                # AC形式・順序違反エラーを記録します
                violations.append(
                    f"[PBI-AC-GWT] AC-{entry['ac_num']} がGiven→When→Then順序形式を満たしていません: {ac_body[:60]}..."
                )
            # インラインコードを除いた平文で禁止語を検査します
            plain_ac = re.sub(r"`[^`]*`", "", ac_body)
            # 動的読込された禁止語を走査します
            for word in sorted(forbidden_words):
                # 禁止語が検出された場合
                if word in plain_ac:
                    # 禁止曖昧語エラーを記録します
                    violations.append(
                        f"[PBI-AC-FORBIDDEN] AC-{entry['ac_num']} 内に禁止曖昧語 '{word}' が含まれています。"
                    )

    # 6. Q-09衛生・機密検査（統一パターン）
    for lineno, code, desc in scan_q09_violations(content, check_tokens=True):
        # 行番号・コード付きで違反を記録します
        violations.append(f"[{code}] {lineno}行目に{desc}")

    # 検証結果サマリー辞書を返却します
    return {
        # 抽出したPBI IDです
        "pbi_id": pbi_id,
        # 抽出したstatusです
        "pbi_status": pbi_status,
        # Frontmatter辞書です
        "fm_data": fm_data,
        # 生Frontmatter本文です
        "fm_body": fm_body,
        # 関連Issue番号集合です
        "fm_issue_nums": fm_issue_nums,
        # 検出された全違反リストです
        "violations": violations,
    }


# ---------------------------------------------------------------------------
# .githooks/pre-commit 委譲 CLI エントリポイント
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# PBI配置パス動的解決・固定参照静的禁止・[B6-RTM]終端/再審査鮮度ゲート (PBI-089)
# ---------------------------------------------------------------------------
# PBI識別子（3〜4桁）に完全一致する正規表現を定義します
PBI_ID_STRICT_RE: re.Pattern[str] = re.compile(r"^PBI-\d{3,4}$")
# バックログ状態ディレクトリの探索順序を定義します
PBI_LIFECYCLE_DIRS: Tuple[str, ...] = ("done", "in_progress", "todo")
# テストコード内の固定PBI配置パスリテラルを検出する正規表現を定義します
HARDCODED_PBI_PATH_RE: re.Pattern[str] = re.compile(
    r"(?:^|[\\/])docs[\\/]backlog[\\/](?:todo|in_progress|done)[\\/]PBI-\d+"
)
# コミット件名先頭の7区分タイミング記号を抽出する正規表現を定義します
STAGE_TAG_RE: re.Pattern[str] = re.compile(
    r"^\[(A-Plan|B1-Req|B2-Arch|B3-Detail|B4-Impl|B5-Test|B6-RTM)\]"
)
# 前工程タグ集合（B6-RTM以外の6区分）を定義します
PRE_B6_TAGS: Set[str] = {"A-Plan", "B1-Req", "B2-Arch", "B3-Detail", "B4-Impl", "B5-Test"}
# 最終[B6-RTM]コミット本文の独立レビューSHAトレーラーを抽出する正規表現を定義します
STAGE_REVIEW_SHA_TRAILER_RE: re.Pattern[str] = re.compile(
    r"^Stage-B-Review-SHA:\s*([0-9a-fA-F]{40})\s*$",
    re.MULTILINE,
)
# done/ 配下のPBIファイルパスを判定する正規表現を定義します
DONE_PBI_REL_PATH_RE: re.Pattern[str] = re.compile(
    r"^docs/backlog/done/PBI-\d{3,4}(?:_.*)?\.md$"
)
# 既定の実行時レポート除外ディレクトリ一覧を定義します
DEFAULT_EXCLUDED_RUNTIME_REPORT_DIRS: Tuple[str, ...] = (
    "docs/reports/daily",
    "docs/reports/weekly",
)
# 40桁小文字hexコミットSHAを検証する正規表現を定義します
HEX_SHA40_RE: re.Pattern[str] = re.compile(r"^[0-9a-f]{40}$")


# @spec FN-DOC-035 INT-DOC-035 _compile_pbi_filename_re
# 対象PBI IDに厳密一致するファイル名正規表現を生成する内部補助関数です
def _compile_pbi_filename_re(pbi_id: str) -> re.Pattern[str]:
    # 識別子形式を厳格検証します
    if not isinstance(pbi_id, str) or not PBI_ID_STRICT_RE.match(pbi_id.strip()):
        # 不正なPBI ID形式エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正な pbi_id 形式です（期待: ^PBI-\\d{{3,4}}$）: {pbi_id!r}")
    # 正規化したPBI IDを取得します
    clean_id = pbi_id.strip()
    # PBI-001 と PBI-0010 の前方一致衝突を防ぐ完全一致正規表現を返却します
    return re.compile(rf"^{re.escape(clean_id)}(?:_.*)?\.md$")


# @spec FN-DOC-035 INT-DOC-035 resolvePbiPath
# docs/backlog/{done,in_progress,todo} から対象PBIを一意に解決するSSOT関数です
def resolve_pbi_path(repo_root: Path, pbi_id: str) -> Path:
    # 厳密ファイル名正規表現を取得します（不正IDは ERR-VAL-006 を送出します）
    name_re = _compile_pbi_filename_re(pbi_id)
    # 空白除去済みのPBI IDを保持します
    clean_id = pbi_id.strip()
    # バックログルートディレクトリを構築します
    backlog_root = repo_root / "docs" / "backlog"
    # 全3ディレクトリから一致候補を収集します（早期returnせず横断で重複を検知します）
    matches: List[Path] = []
    # done / in_progress / todo を順に走査します
    for sub_name in PBI_LIFECYCLE_DIRS:
        # 状態サブディレクトリパスを構築します
        sub_dir = backlog_root / sub_name
        # ディレクトリが存在しない場合は読み飛ばします
        if not sub_dir.is_dir():
            # 次のディレクトリへ進みます
            continue
        # 配下のMarkdownファイルをソート順で走査します
        for cand in sorted(sub_dir.glob("PBI-*.md")):
            # 厳密ID一致するファイルのみ候補へ追加します
            if name_re.match(cand.name):
                # 一致パスをリストへ記録します
                matches.append(cand)
    # 1件も存在しない場合は不在エラーを送出します
    if not matches:
        # 不在例外を明示コード付きで送出します
        raise FileNotFoundError(f"[PBI-NOT-FOUND] 対象 PBI が見つかりません: {clean_id}")
    # 複数件存在する場合はFail-Closedで重複エラーを送出します
    if len(matches) >= 2:
        # 表示用の相対POSIXパス一覧を組み立てます
        dup_list = ", ".join(m.relative_to(repo_root).as_posix() for m in matches)
        # 重複例外を送出します
        raise ValueError(f"[PBI-DUP] 対象 PBI {clean_id} が複数箇所に重複存在します: {dup_list}")
    # 一意に特定できたPBIパスを返却します
    return matches[0]


# @spec FN-DOC-036 INT-DOC-036 _extract_div_path_parts
# BinOp(/) 連結式からリポジトリルート基準フラグと文字列連結表現を取り出す内部補助関数です
def _extract_div_path_parts(node: ast.AST) -> Tuple[Optional[str], List[ast.AST]]:
    # 連結要素リストを初期化します
    parts: List[ast.AST] = []
    # 現在ノードを代入します
    cur: ast.AST = node
    # 左結合の除算（Path / ...）を辿ります
    while isinstance(cur, ast.BinOp) and isinstance(cur.op, ast.Div):
        # 右辺要素を蓄積します
        parts.append(cur.right)
        # 左辺へ辿ります
        cur = cur.left
    # 要素順を左→右へ反転します
    parts.reverse()
    # 基底が単純変数名の場合はその変数名を返却します
    if isinstance(cur, ast.Name):
        # 基底名と要素リストを返却します
        return cur.id, parts
    # Path(__file__) 起算のルート解決式も検出対象として識別します
    if isinstance(cur, ast.Call) and isinstance(cur.func, ast.Attribute) and cur.func.attr == "resolve":
        # 擬似基底名として __FILE_ROOT__ を返却します
        return "__FILE_ROOT__", parts
    # その他（一時ディレクトリ式等）は基底なしとします
    return None, parts


# @spec FN-DOC-036 INT-DOC-036 _collect_string_constants
# ASTノード内の文字列定数一覧を再帰抽出する内部補助関数です
def _collect_string_constants(node: ast.AST) -> List[str]:
    # 抽出文字列リストを初期化します
    values: List[str] = []
    # 文字列定数の場合はそのまま追加します
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        # 定数文字列を記録します
        values.append(node.value)
    # 三項演算子の両分岐を辿ります
    elif isinstance(node, ast.IfExp):
        # 真側分岐を収集します
        values.extend(_collect_string_constants(node.body))
        # 偽側分岐を収集します
        values.extend(_collect_string_constants(node.orelse))
    # タプルまたはリスト要素を辿ります
    elif isinstance(node, (ast.Tuple, ast.List)):
        # 各要素を走査します
        for elt in node.elts:
            # 再帰的に収集します
            values.extend(_collect_string_constants(elt))
    # 収集した文字列一覧を返却します
    return values


# @spec FN-DOC-036 INT-DOC-036 findHardcodedLivePbiPaths
# tests/*.py をAST静的走査して実リポジトリPBIの固定配置パス参照を検出するSSOT関数です
def find_hardcoded_live_pbi_paths(repo_root: Path) -> List[str]:
    # 検出違反一覧を初期化します
    violations: List[str] = []
    # テストディレクトリのパスを構築します
    tests_dir = repo_root / "tests"
    # testsディレクトリ不在時は違反なしとして返却します
    if not tests_dir.is_dir():
        # 空リストを返却します
        return violations
    # 実リポジトリルートを表す変数名集合を定義します
    live_root_names: Set[str] = {"REPO_ROOT", "PROJECT_ROOT", "ROOT_DIR", "__FILE_ROOT__"}
    # tests配下のPythonテストファイルをソート順で走査します
    for test_file in sorted(tests_dir.glob("*.py")):
        # 表示用相対POSIXパスを取得します
        rel_path = test_file.relative_to(repo_root).as_posix()
        # UTF-8でソース全文を読み込みます
        source_text = test_file.read_text(encoding="utf-8")
        # 構文木へ解析します
        try:
            # AST解析を実行します
            tree = ast.parse(source_text, filename=rel_path)
        except SyntaxError as syn_exc:
            # 構文エラーも明確な違反として記録します
            violations.append(f"[TEST-HARDCODED-PBI-PATH] {rel_path}:{syn_exc.lineno or 1} AST解析エラー: {syn_exc.msg}")
            # 次ファイルへ進みます
            continue
        # 同一行の重複報告を防ぐ集合を初期化します
        flagged_lines: Set[int] = set()
        # 代入文・for文の固定パス変数束縛を収集します
        var_hardcoded: Dict[str, Tuple[int, str]] = {}
        # まず単純代入とループ変数で固定PBI配置パスを含む変数を収集します
        for node in ast.walk(tree):
            # 代入文（例: pbi_rel = "docs/backlog/done/PBI-055.md"）を検査します
            if isinstance(node, ast.Assign):
                # 右辺内の固定PBIパスリテラルを探します
                hit_vals = [v for v in _collect_string_constants(node.value) if HARDCODED_PBI_PATH_RE.search(v)]
                # 該当リテラルがある場合のみ左辺変数へ記録します
                if hit_vals:
                    # 各代入先を走査します
                    for tgt in node.targets:
                        # 単純変数名の場合のみ記録します
                        if isinstance(tgt, ast.Name):
                            # 変数名と検出行・値を記憶します
                            var_hardcoded[tgt.id] = (node.lineno, hit_vals[0])
            # for文（例: for rel_path in ("docs/backlog/in_progress/PBI-060.md",):）を検査します
            elif isinstance(node, ast.For) and isinstance(node.target, ast.Name):
                # iterable内の固定PBIパスリテラルを探します
                hit_vals = [v for v in _collect_string_constants(node.iter) if HARDCODED_PBI_PATH_RE.search(v)]
                # 該当リテラルがある場合のみループ変数へ記録します
                if hit_vals:
                    # ループ変数と検出行・値を記憶します
                    var_hardcoded[node.target.id] = (node.lineno, hit_vals[0])
        # REPO_ROOT / ... の全連結式を検査します
        for node in ast.walk(tree):
            # 除算演算子のみを起点に検査します
            if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)):
                # 除算以外はスキップします
                continue
            # 基底変数名と連結要素を取得します
            base_name, parts = _extract_div_path_parts(node)
            # 実リポジトリルート基準でない連結（tmp_root 等）はスキップします
            if base_name not in live_root_names:
                # 対象外のためスキップします
                continue
            # 連結リテラルを / で結合したパス文字列を構築します
            lit_segs: List[str] = []
            # 全連結要素を走査します
            for part in parts:
                # 文字列定数なら連結要素へ追加します
                if isinstance(part, ast.Constant) and isinstance(part.value, str):
                    # 文字列セグメントを追加します
                    lit_segs.append(part.value)
                # 固定PBIパスが代入された変数参照の場合も検出します
                elif isinstance(part, ast.Name) and part.id in var_hardcoded:
                    # 変数経由の検出行と値を取得します
                    ref_line, ref_val = var_hardcoded[part.id]
                    # 同一行の重複報告を防止します
                    if ref_line not in flagged_lines:
                        # 違反行として記録します
                        flagged_lines.add(ref_line)
                        # 違反メッセージを追加します
                        violations.append(
                            f"[TEST-HARDCODED-PBI-PATH] {rel_path}:{ref_line} 実リポジトリ PBI 配置パスを固定参照しています ({ref_val})。resolve_pbi_path() を使用してください。"
                        )
            # リテラル連結結果を結合します
            joined_lit = "/".join(seg.strip("/") for seg in lit_segs if seg.strip("/"))
            # 固定PBI配置パスに一致する場合は違反として報告します
            if HARDCODED_PBI_PATH_RE.search(joined_lit) and node.lineno not in flagged_lines:
                # 違反行として記録します
                flagged_lines.add(node.lineno)
                # 違反メッセージを追加します
                violations.append(
                    f"[TEST-HARDCODED-PBI-PATH] {rel_path}:{node.lineno} 実リポジトリ PBI 配置パスを固定参照しています ({joined_lit})。resolve_pbi_path() を使用してください。"
                )
    # 検出した全違反メッセージを返却します
    return violations


# @spec FN-DOC-037 INT-DOC-037 _extract_stage_b_review_sha
# コミット本文テキストから Stage-B-Review-SHA トレーラーの40桁hex値を抽出する内部補助関数です
def _extract_stage_b_review_sha(body_text: str) -> str:
    # トレーラー行の全一致を取得します
    found = STAGE_REVIEW_SHA_TRAILER_RE.findall(body_text or "")
    # 複数指定がある場合は最新（末尾）行を採用し小文字化します
    return found[-1].lower() if found else ""


# @spec FN-DOC-037 INT-DOC-037 evaluateStageTerminalState
# コミット列と対象PBI状態から[B6-RTM]終端・工程逆転・再審査鮮度を純粋判定するSSOT関数です
def evaluate_stage_terminal_state(
    commits: List[Dict[str, Any]],
    require_terminal: bool = False,
    target_pbi_files: Optional[List[Dict[str, str]]] = None,
    active_pbi_id: Optional[str] = None,
    worktree_dirty_lines: Optional[List[str]] = None,
) -> Dict[str, Any]:
    # 違反メッセージ一覧を初期化します
    violations: List[str] = []
    # 1. 作業ツリークリーン検査（呼び出し側で除外済み行リストが渡された場合）
    dirty_list = [ln for ln in (worktree_dirty_lines or []) if str(ln).strip()]
    # 非除外の未コミット変更が残っている場合は不合格とします
    if dirty_list:
        # 作業ツリー汚れ違反を追加します
        violations.append(
            f"[STAGE-WORKTREE-DIRTY] 作業ツリーに未コミット変更が {len(dirty_list)} 件残存しています。"
        )
    # 2. コミット列からタグ・位置インデックス・逆転有無を走査します
    sha_to_idx: Dict[str, int] = {}
    # 各コミットのタグ名リストを初期化します
    tags: List[Optional[str]] = []
    # [B6-RTM]またはdone/移動コミットの存在フラグを初期化します
    has_b6_or_done = False
    # 最初の[B6-RTM]またはdone/移動コミット位置を初期化します
    first_b6_or_done_idx: Optional[int] = None
    # 最新の前工程（A-Plan〜B5-Test）コミット位置を初期化します
    latest_pre_b6_idx: Optional[int] = None
    # 最新の[B6-RTM]コミット位置を初期化します
    latest_b6_idx: Optional[int] = None
    # 逆転（B6/done後に前工程コミット出現）フラグを初期化します
    has_reversal = False
    # 入力コミット列を最古→最新で走査します
    for idx, cm in enumerate(commits):
        # フルSHAを小文字正規化します
        cm_sha = str(cm.get("sha") or "").strip().lower()
        # 有効SHAを位置マップへ登録します
        if cm_sha:
            # 位置インデックスを記憶します
            sha_to_idx[cm_sha] = idx
        # 件名1行目を取得します
        subject = str(cm.get("subject") or "").strip()
        # マージ・リバートコミットはタグ判定から除外します
        if subject.startswith("Merge ") or subject.startswith("Revert "):
            # 除外マーカーNoneを記録します
            tags.append(None)
            # 次のコミットへ進みます
            continue
        # 7区分タグの一致を確認します
        m_tag = STAGE_TAG_RE.match(subject)
        # タグ名を取り出します
        tag = m_tag.group(1) if m_tag else None
        # タグ一覧へ追加します
        tags.append(tag)
        # 変更パス一覧を取得します
        changed_paths = [str(p).replace("\\", "/").lstrip("./") for p in (cm.get("changed_paths") or [])]
        # done/ 配下PBIファイルの変更・移動を含むか判定します
        touches_done_pbi = any(DONE_PBI_REL_PATH_RE.match(p) for p in changed_paths)
        # 前工程タグが出現した場合の位置と逆転有無を記録します
        if tag in PRE_B6_TAGS:
            # 最新前工程インデックスを更新します
            latest_pre_b6_idx = idx
            # 既に[B6-RTM]またはdone/移動が存在すれば工程逆転フラグを立てます
            if first_b6_or_done_idx is not None:
                # 逆転発生を記録します
                has_reversal = True
        # [B6-RTM]またはdone/移動コミットを検出した場合
        if tag == "B6-RTM" or touches_done_pbi:
            # 存在フラグを有効化します
            has_b6_or_done = True
            # 初回位置を保持します
            if first_b6_or_done_idx is None:
                # 初回インデックスを設定します
                first_b6_or_done_idx = idx
        # [B6-RTM]タグ位置を更新します
        if tag == "B6-RTM":
            # 最新[B6-RTM]位置を記憶します
            latest_b6_idx = idx
    # 先端コミット情報を取り出します
    head_sha = str(commits[-1].get("sha") or "").strip().lower() if commits else ""
    # 先端コミット件名を取り出します
    head_subject = str(commits[-1].get("subject") or "").strip() if commits else ""
    # 先端コミットタグを取り出します
    head_tag = tags[-1] if tags else None
    # 最終[B6-RTM]コミットのトレーラーSHAを保持する変数を初期化します
    reviewed_sha = ""
    # 3. コミット空判定（require_terminal=True のみ厳格拒否）
    if not commits:
        # 厳格終端モード時は空差分を拒否します
        if require_terminal:
            # 空コミット列違反を追加します
            violations.append("[STAGE-EMPTY] base_ref..target_ref にコミットが存在しません。")
    else:
        # 4. 終端タグ判定（require_terminal=True または B6/done 出現済みの場合）
        if require_terminal and head_tag != "B6-RTM":
            # 最終コミット非[B6-RTM]違反を追加します
            violations.append(
                f"[STAGE-NOT-TERMINATED] 完了終端コミットは [B6-RTM] である必要があります（現在先端: {head_subject}）。"
            )
        elif (not require_terminal) and has_b6_or_done and head_tag is not None and head_tag != "B6-RTM":
            # B6/done 後の前工程放置を通常モードでも即座に検出します
            violations.append(
                f"[STAGE-NOT-TERMINATED] [B6-RTM] または done/ 移動後に非 [B6-RTM] コミットが先端にあります（現在先端: {head_subject}）。回復 [B6-RTM] → ROLE-QA再審査 → トレーラー付き最終 [B6-RTM] を実施してください。"
            )
        elif (not require_terminal) and has_b6_or_done and head_tag is None and not (
            head_subject.startswith("Merge ") or head_subject.startswith("Revert ")
        ):
            # 無タグコミットが B6/done 後に積まれた場合も検出します
            violations.append(
                f"[STAGE-NOT-TERMINATED] [B6-RTM] または done/ 移動後に無タグコミットが先端にあります（現在先端: {head_subject}）。"
            )
        # 5. require_terminal=True 時の Stage-B-Review-SHA トレーラー厳格鮮度検証
        if require_terminal and head_tag == "B6-RTM" and latest_b6_idx == len(commits) - 1:
            # 最終[B6-RTM]コミットからトレーラーSHAを抽出します
            reviewed_sha = str(commits[latest_b6_idx].get("review_sha") or "").strip().lower()
            # 欠落または40桁hex不正時のエラーコードを逆転有無で決定します
            if not HEX_SHA40_RE.match(reviewed_sha):
                # 逆転あり時は未再審査エラーとします
                err_code = "STAGE-REVERSAL-UNREVIEWED" if has_reversal else "STAGE-REVIEW-SHA-MISSING"
                # 違反メッセージを追加します
                violations.append(
                    f"[{err_code}] 最終 [B6-RTM] コミットに有効な 40 桁 hex の Stage-B-Review-SHA トレーラーがありません。"
                )
            else:
                # 対象コミット範囲内でのインデックスを照合します
                rev_idx = sha_to_idx.get(reviewed_sha)
                # 範囲外（別ブランチ・shallow欠落・存在しないSHA）の場合は拒否します
                if rev_idx is None:
                    # 範囲外違反を追加します
                    violations.append(
                        f"[STAGE-REVIEW-SHA-MISSING] Stage-B-Review-SHA ({reviewed_sha[:12]}) が base_ref..target_ref 内に存在しません。"
                    )
                # 自己参照または未来位置の場合は拒否します
                elif rev_idx >= latest_b6_idx:
                    # 上限違反（自己SHA参照不可）を追加します
                    violations.append(
                        f"[STAGE-REVIEW-SHA-MISSING] Stage-B-Review-SHA ({reviewed_sha[:12]}) は最終 [B6-RTM] より前のコミットを指す必要があります。"
                    )
                # 最新の前工程修正コミットより古い場合は再審査漏れとして拒否します
                elif latest_pre_b6_idx is not None and rev_idx < latest_pre_b6_idx:
                    # 逆転あり時は未再審査エラーとします
                    err_code = "STAGE-REVERSAL-UNREVIEWED" if has_reversal else "STAGE-REVIEW-SHA-MISSING"
                    # 再審査漏れ違反を追加します
                    violations.append(
                        f"[{err_code}] Stage-B-Review-SHA ({reviewed_sha[:12]}) が最新の前工程修正コミットより古いため、最新修正に対する再審査が必要です。"
                    )
    # 6. require_terminal=True かつ active_pbi_id 指定時の target_ref 内 done/ PBI 完了整合検査
    if require_terminal and active_pbi_id:
        # PBI識別子の書式を検証します
        _compile_pbi_filename_re(active_pbi_id)
        # 提供された対象PBIファイル群を取得します
        pbi_entries = list(target_pbi_files or [])
        # done/ 配下の該当PBI一覧を抽出します
        done_entries = [e for e in pbi_entries if e.get("dir_name") == "done"]
        # 他ディレクトリ（todo/in_progress）の該当PBI一覧を抽出します
        other_entries = [e for e in pbi_entries if e.get("dir_name") != "done"]
        # done/ に一意存在しない場合または他ディレクトリに重複残存する場合は不合格とします
        if len(done_entries) != 1 or other_entries:
            # 配置不整合違反を追加します
            violations.append(
                f"[STAGE-DONE-PBI-INVALID] 対象 PBI {active_pbi_id} が target_ref の docs/backlog/done/ に一意に存在しません（done={len(done_entries)}件, 他={len(other_entries)}件）。"
            )
        else:
            # done/ PBI本文を取得します
            done_body = str(done_entries[0].get("content") or "")
            # SSOT完了判定（Frontmatter status == done かつ全AC [xX]）を実行します
            is_ok, detail = evaluate_pbi_ac_completion(done_body, expected_statuses={"done"})
            # 未完了の場合は不合格とします
            if not is_ok:
                # 完了要件未達違反を追加します
                violations.append(
                    f"[STAGE-DONE-PBI-INVALID] 対象 PBI {active_pbi_id} が完了条件を満たしていません（status={detail.get('status')!r}, checked={detail.get('checked_count')}, unchecked={detail.get('unchecked_count')}）。"
                )
    # 総合判定文字列を決定します
    decision = "PASS" if not violations else "FAIL"
    # 判定結果辞書を返却します
    return {
        # 合否結果です
        "decision": decision,
        # 検出した違反一覧です
        "violations": violations,
        # 先端コミットSHAです
        "head_sha": head_sha,
        # 有効トレーラーSHAです
        "reviewed_sha": reviewed_sha,
        # B6-RTMまたはdone/出現フラグです
        "has_b6_or_done": has_b6_or_done,
        # 工程逆転検出フラグです
        "has_reversal": has_reversal,
        # 検査コミット件数です
        "commit_count": len(commits),
    }


# @spec FN-DOC-038 INT-DOC-038 _run_terminal_git_cmd
# 既定または注入git_runnerでGitコマンドを実行し辞書形式で返す内部補助関数です
def _run_terminal_git_cmd(
    repo_root: Path,
    args: List[str],
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # DI注入されたgit_runnerがある場合はそれを呼び出します
    if git_runner is not None:
        # モックまたはカスタムランナーを実行します
        raw = git_runner(repo_root, args)
        # 辞書形式返却をそのまま正規化します
        if isinstance(raw, dict):
            # 標準化された結果辞書を返却します
            return {
                "returncode": int(raw.get("returncode", 0)),
                "stdout": str(raw.get("stdout") or ""),
                "stderr": str(raw.get("stderr") or ""),
            }
        # CompletedProcess形式を辞書化します
        return {
            "returncode": int(getattr(raw, "returncode", 0)),
            "stdout": str(getattr(raw, "stdout", "") or ""),
            "stderr": str(getattr(raw, "stderr", "") or ""),
        }
    # 実gitサブプロセスをshell=Falseで安全実行します
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    # 結果を辞書形式で返却します
    return {"returncode": int(proc.returncode), "stdout": proc.stdout or "", "stderr": proc.stderr or ""}


# @spec FN-DOC-038 INT-DOC-038 _filter_dirty_porcelain
# git status --porcelain 出力から除外レポートディレクトリ以外の変更行を抽出する内部補助関数です
def _filter_dirty_porcelain(porcelain_stdout: str, excluded_dirs: Tuple[str, ...]) -> List[str]:
    # 非除外変更行リストを初期化します
    dirty_lines: List[str] = []
    # 各ステータス行を検査します
    for raw_line in porcelain_stdout.splitlines():
        # 空行をスキップします
        if not raw_line.strip():
            # 次行へ進みます
            continue
        # 先頭XY+空白を除いたパス表現を取得します
        path_part = raw_line[3:].strip() if len(raw_line) >= 3 else raw_line.strip()
        # リネーム行は変更先パスを採用します
        if " -> " in path_part:
            # 右辺パスを取り出します
            path_part = path_part.split(" -> ")[-1].strip()
        # POSIX形式へ正規化します
        norm_path = path_part.strip('"').replace("\\", "/").lstrip("./").rstrip("/")
        # 除外レポートディレクトリ配下ならスキップします
        if any(norm_path == ex or norm_path.startswith(f"{ex}/") for ex in excluded_dirs):
            # 除外対象として読み飛ばします
            continue
        # 実作業変更行として追加します
        dirty_lines.append(raw_line)
    # 非除外変更行リストを返却します
    return dirty_lines


# @spec FN-DOC-038 INT-DOC-038 verifyBranchTerminalState
# Git履歴およびtarget_refコミットツリーを読み取って終端・再審査鮮度ゲートを実行するSSOTアダプタです
def verify_branch_terminal_state(
    repo_root: Path,
    base_ref: Optional[str] = None,
    target_ref: str = "HEAD",
    require_terminal: bool = False,
    require_clean: bool = False,
    pbi_id: Optional[str] = None,
    excluded_report_dirs: Optional[Tuple[str, ...]] = None,
    git_runner: Optional[Callable[[Path, List[str]], Any]] = None,
) -> Dict[str, Any]:
    # 対象参照の文字列を正規化します
    clean_target = (target_ref or "HEAD").strip()
    # 先頭ハイフン付き参照名（Gitオプション注入）を拒否します
    if not clean_target or clean_target.startswith("-"):
        # 不正参照名エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正な target_ref です: {target_ref!r}")
    # 明示指定のbase_refも同様に先頭ハイフンを拒否します
    explicit_base = base_ref is not None and str(base_ref).strip() != ""
    # 正規化したbase_ref文字列を保持します
    clean_base = str(base_ref).strip() if explicit_base else ""
    # 明示base_refの先頭ハイフンを拒否します
    if explicit_base and clean_base.startswith("-"):
        # 不正参照名エラーを送出します
        raise ValueError(f"[ERR-VAL-006] 不正な base_ref です: {base_ref!r}")
    # pbi_id指定時は厳密形式検証を先行実施します
    name_re = _compile_pbi_filename_re(pbi_id) if pbi_id else None
    # target_refの実在を確認します
    t_chk = _run_terminal_git_cmd(repo_root, ["rev-parse", "--verify", f"{clean_target}^{{commit}}"], git_runner=git_runner)
    # 対象参照が解決不能な場合は環境エラーを送出します
    if t_chk["returncode"] != 0:
        # 参照不在エラーを送出します
        raise ValueError(f"[ERR-ENV-005] target_ref '{clean_target}' を解決できません: {t_chk['stderr'].strip()}")
    # base_refを解決します（未指定時は main → origin/main の順）
    resolved_base = ""
    # 明示base_ref指定時はそのまま検証します
    if explicit_base:
        # 明示base_refの存在を検証します
        b_chk = _run_terminal_git_cmd(repo_root, ["rev-parse", "--verify", f"{clean_base}^{{commit}}"], git_runner=git_runner)
        # 存在しない場合はFail-Closedで拒否します
        if b_chk["returncode"] != 0:
            # 基底不在エラーを送出します
            raise ValueError(f"[ERR-ENV-005] base_ref '{clean_base}' を解決できません: {b_chk['stderr'].strip()}")
        # 解決済みbase_refを設定します
        resolved_base = clean_base
    else:
        # 自動候補（main → origin/main）を順に確認します
        for cand_base in ("main", "origin/main"):
            # 候補参照の実在を検証します
            b_chk = _run_terminal_git_cmd(repo_root, ["rev-parse", "--verify", f"{cand_base}^{{commit}}"], git_runner=git_runner)
            # 見つかったら採用します
            if b_chk["returncode"] == 0:
                # 解決済みbase_refを設定します
                resolved_base = cand_base
                # ループを抜けます
                break
        # 双方不在時の挙動をrequire_terminalで分岐します
        if not resolved_base:
            # 厳格終端モードではFail-Closedで環境エラーを送出します
            if require_terminal:
                # 基底不在エラーを送出します
                raise ValueError("[ERR-ENV-005] 比較基底参照（main / origin/main）が解決できません。")
            # 通常モードでは検査対象外としてスキップ通過します
            return {
                "decision": "PASS",
                "skipped": True,
                "base_ref": "",
                "target_ref": clean_target,
                "commit_count": 0,
                "violations": [],
                "head_sha": t_chk["stdout"].strip().lower(),
                "reviewed_sha": "",
                "has_b6_or_done": False,
                "has_reversal": False,
            }
    # base_ref..target_ref の全コミット情報を一意区切り文字付きで取得します
    rec_sep = "\x1e"
    # フィールド区切り文字を定義します
    fld_sep = "\x1f"
    # git log フォーマット文字列を構築します
    log_fmt = f"{rec_sep}%H{fld_sep}%s{fld_sep}%b{fld_sep}"
    # 最古→最新順でコミット履歴と変更パスを取得します
    log_res = _run_terminal_git_cmd(
        repo_root,
        ["log", "--reverse", f"--format={log_fmt}", "--name-only", f"{resolved_base}..{clean_target}"],
        git_runner=git_runner,
    )
    # git log失敗時はFail-Closedで環境エラーを送出します
    if log_res["returncode"] != 0:
        # 履歴取得エラーを送出します
        raise ValueError(
            f"[ERR-ENV-005] git log '{resolved_base}..{clean_target}' に失敗しました: {log_res['stderr'].strip()}"
        )
    # 取得文字列からコミット辞書リストを復元します
    commits: List[Dict[str, Any]] = []
    # レコード区切りで分割します
    for raw_rec in (log_res["stdout"] or "").split(rec_sep):
        # 空要素をスキップします
        if not raw_rec.strip():
            # 次のレコードへ進みます
            continue
        # フィールド区切りで4要素に分割します
        f_parts = raw_rec.split(fld_sep, 3)
        # 最低限SHAと件名がなければスキップします
        if len(f_parts) < 2:
            # 次のレコードへ進みます
            continue
        # コミットSHAを小文字化します
        cm_sha = f_parts[0].strip().lower()
        # 件名1行目を取得します
        cm_subj = f_parts[1].strip()
        # 本文テキストを取得します
        cm_body = f_parts[2] if len(f_parts) >= 3 else ""
        # 変更パス一覧を行分割して抽出します
        cm_paths = [ln.strip() for ln in (f_parts[3] if len(f_parts) >= 4 else "").splitlines() if ln.strip()]
        # 構造化コミット辞書を追記します
        commits.append(
            {
                "sha": cm_sha,
                "subject": cm_subj,
                "changed_paths": cm_paths,
                "review_sha": _extract_stage_b_review_sha(cm_body),
            }
        )
    # 通常モードかつ差分0件（main上など）の場合は対象外としてスキップ通過します
    if (not require_terminal) and (not require_clean) and not commits:
        # スキップ合格結果を返却します
        return {
            "decision": "PASS",
            "skipped": True,
            "base_ref": resolved_base,
            "target_ref": clean_target,
            "commit_count": 0,
            "violations": [],
            "head_sha": t_chk["stdout"].strip().lower(),
            "reviewed_sha": "",
            "has_b6_or_done": False,
            "has_reversal": False,
        }
    # require_clean指定時は除外ディレクトリ適用後の作業ツリー汚れ行を収集します
    dirty_lines: List[str] = []
    # 作業ツリー検査フラグが真の場合のみ実行します
    if require_clean:
        # 未追跡ファイル含む作業ツリー状態を取得します
        st_res = _run_terminal_git_cmd(repo_root, ["status", "--porcelain", "-uall"], git_runner=git_runner)
        # 状態取得失敗時は環境エラーを送出します
        if st_res["returncode"] != 0:
            # 状態取得エラーを送出します
            raise ValueError(f"[ERR-ENV-005] git status に失敗しました: {st_res['stderr'].strip()}")
        # 適用する除外レポートディレクトリ群を決定します
        eff_excluded = excluded_report_dirs if excluded_report_dirs is not None else DEFAULT_EXCLUDED_RUNTIME_REPORT_DIRS
        # 非除外変更行のみ抽出します
        dirty_lines = _filter_dirty_porcelain(st_res["stdout"], eff_excluded)
    # require_terminal=True かつ pbi_id 指定時は target_ref コミットツリーから対象PBI群を取得します
    target_pbi_files: Optional[List[Dict[str, str]]] = None
    # 作業ツリーではなく必ずコミットツリーを参照します（main上公開審査での偽不在を防止）
    if require_terminal and name_re is not None:
        # 対象PBI一覧を初期化します
        target_pbi_files = []
        # target_ref 配下の docs/backlog/ 全ファイル名を列挙します
        ls_res = _run_terminal_git_cmd(
            repo_root,
            ["ls-tree", "-r", "--name-only", clean_target, "--", "docs/backlog/"],
            git_runner=git_runner,
        )
        # 列挙成功時のみ各ファイルを検査します
        if ls_res["returncode"] == 0:
            # 各相対パスを走査します
            for rel_p in (ls_res["stdout"] or "").splitlines():
                # POSIX正規化します
                norm_p = rel_p.strip().replace("\\", "/")
                # 3段構成（docs/backlog/{sub}/{name}）か確認します
                segs = norm_p.split("/")
                # 対象階層かつ厳密PBI名一致のもののみ内容を取得します
                if len(segs) == 4 and segs[2] in PBI_LIFECYCLE_DIRS and name_re.match(segs[3]):
                    # コミットツリーから本文を読み出します
                    show_res = _run_terminal_git_cmd(
                        repo_root,
                        ["show", f"{clean_target}:{norm_p}"],
                        git_runner=git_runner,
                    )
                    # 取得成功時のみエントリへ追加します
                    if show_res["returncode"] == 0:
                        # 対象PBI情報を記録します
                        target_pbi_files.append(
                            {"path": norm_p, "dir_name": segs[2], "content": show_res["stdout"]}
                        )
    # 純粋判定関数へ委譲して結果を取得します
    verdict = evaluate_stage_terminal_state(
        commits=commits,
        require_terminal=require_terminal,
        target_pbi_files=target_pbi_files,
        active_pbi_id=pbi_id.strip() if pbi_id else None,
        worktree_dirty_lines=dirty_lines if require_clean else None,
    )
    # 参照・スキップ情報を付与して返却します
    verdict["skipped"] = False
    # 解決済みbase_refを記録します
    verdict["base_ref"] = resolved_base
    # 検証対象target_refを記録します
    verdict["target_ref"] = clean_target
    # 最終結果を返却します
    return verdict


# @spec FN-DOC-026 INT-DOC-026 validationRulesSsotMain
# 標準入力の unified diff 追加行に対してQ-09違反検査を実行するCLI関数です
def main(argv: Optional[List[str]] = None) -> int:
    # 引数パーサーを構築します
    parser = argparse.ArgumentParser(description="検証ルールSSOT共通CLI（Q-09差分検査）")
    # git diff --cached -U0 追加行検査モードフラグを追加します
    parser.add_argument(
        "--check-added-lines",
        action="store_true",
        help="標準入力の unified diff 追加行に対して Q-09 統一検査を実行します",
    )
    # 引数を解析します
    args = parser.parse_args(argv)
    # 必須モードフラグが指定されていない場合はエラー終了します
    if not args.check_added_lines:
        # 使い方を標準エラーへ出力します
        print("[ERR-VAL-006] --check-added-lines オプションを指定してください。", file=sys.stderr)
        # 終了コード1を返却します
        return 1
    # 標準入力から差分全文を読み込みます（UTF-8置換モードでバイナリ混在耐性を確保します）
    raw_diff = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    # 追加行（+ で始まり +++ でない行）のみを抽出します
    added_lines = [
        line[1:]
        for line in raw_diff.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]
    # 追加行が空であれば即座に合格終了します
    if not added_lines:
        # 終了コード0を返却します
        return 0
    # 統一Q-09スキャンを実行します
    findings = scan_q09_violations("\n".join(added_lines), check_tokens=True)
    # 違反が1件以上ある場合は機密本文を出さずに遮断します
    if findings:
        # 遮断メッセージヘッダを標準エラーへ出力します
        print(f"[Q-09-BLOCKED] ステージング追加行に Q-09 違反を {len(findings)} 件検出しました。", file=sys.stderr)
        # 先頭最大10件の種別と説明のみ出力します（秘密値そのものは非露出）
        for idx, code, desc in findings[:10]:
            # 個別違反サマリーを出力します
            print(f"  - added_line:{idx} [{code}] {desc}", file=sys.stderr)
        # 終了コード1でコミットを遮断します
        return 1
    # 違反0件のため終了コード0を返却します
    return 0


# 直接実行された場合のみCLIエントリポイントを呼び出します
if __name__ == "__main__":
    # 終了コードを渡してプロセスを終了します
    sys.exit(main())
