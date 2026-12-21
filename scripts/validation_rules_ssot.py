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
# 正規表現マッチングモジュールを読み込みます
import re
# 標準入出力および終了コード制御モジュールを読み込みます
import sys
# オブジェクト指向パス操作モジュールを読み込みます
from pathlib import Path
# 型アノテーション定義を読み込みます
from typing import Any, Dict, List, Optional, Set, Tuple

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
