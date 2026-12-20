#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-AUT-001
"""24H365D自律開発マルチエージェント統制オーケストレーター (PRG-AUT-001)。

機能概要:
  1. FN-AUT-001 selectNextPriorityIssue: 未対応Issue群から依存関係と優先度に基づき次タスクを選定
  2. FN-AUT-002 evaluateStageAToBGate: 起票エージェントとは異なる独立審査エージェントによるStage A→Bゲート審査
  3. FN-AUT-003 applyMaintainerFeedback: 日報等に記述されたメンテナーの非同期指示コメントを状態管理へ反映
  4. GitHub外部書き込み前の事前アカウント検証ゲート (Pre-Execution Identity Gate)
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# 指示指紋生成用のハッシュモジュールをインポートします
import hashlib
# JSON構造データの入出力モジュールをインポートします
import json
# 環境変数取得用のOSモジュールをインポートします
import os
# 正規表現マッチングモジュールをインポートします
import re
# システム終了コード制御モジュールをインポートします
import sys
# 日時およびタイムゾーン計算用の標準モジュールをインポートします
from datetime import datetime, timedelta, timezone
# ファイルパス操作用のオブジェクト指向パスモジュールをインポートします
from pathlib import Path
# 型ヒント用のコレクション型をインポートします
from typing import Any, Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# 定数・正規表現パターンの定義
# ---------------------------------------------------------------------------
# 設計図書記述標準（DOC-GOV-003）で定義された禁止曖昧語の集合です
FORBIDDEN_WORDS: Set[str] = {
    # 判断基準が不明な語です
    "適宜",
    # 例外条件が不明な語です
    "原則として",
    # 時間基準が不明な語です
    "速やかに",
    # 適否基準が不明な語です
    "適切に",
    # 量基準が不明な語です
    "十分な",
    # 範囲が不明な語です
    "など",
    # 数値化できない誇張語です
    "極めて",
    # 数値化できない誇張語です
    "比類なき",
    # 主観評価語です
    "美しく",
}
# ホスト固有絶対パスを検出する正規表現です（文字列連結で直書きを回避します）
HOST_PATH_PATTERN = re.compile(
    # Unix系およびWindows系の絶対パスパターンを結合します
    "(?:/Us" + "ers/|/ho" + "me/[A-Za-z]|(?<![A-Za-z0-9_])[A-Za-z]:" + r"\\[A-Za-z0-9_.-]{2,}\\" + ")"
)
# ハングル文字（U+AC00〜U+D7A3, U+1100〜U+11FF, U+3130〜U+318F）の混入を検出する正規表現です
HANGUL_PATTERN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")
# PBIテンプレート（tpl_98_pbi_template.md）で必須となるFrontmatterキー一覧です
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
# PBIファイルで必須となる見出し一覧です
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
# 5種対象ドキュメント別の必須「解説」章見出しを定義します
EXPLANATION_DOC_HEADINGS: Dict[str, str] = {
    # PBIの解説章見出しです
    "pbi": "## 0. 解説",
    # PR本文の解説章見出しです
    "pr": "## 0. 解説",
    # Issue完了コメントの解説章見出しです
    "issue-comment": "## 1. 解説",
    # 日報の解説章見出しです
    "daily-report": "## 0. 解説",
    # 週報の解説章見出しです
    "weekly-report": "## 0. 解説",
}
# 解説章配下に必須となる4つの統一項目見出しです
REQUIRED_EXPLANATION_SUBHEADINGS: List[str] = [
    # 背景項目の見出しです
    "### 背景",
    # 作業内容項目の見出しです
    "### 作業内容",
    # 未対応時の影響・実害項目の見出しです
    "### 未対応時の影響・実害",
    # 実施による効果項目の見出しです
    "### 実施による効果",
]
# 解説章内で禁止する低水準実装用語のタプルです
TECHNICAL_JARGON_TERMS: Tuple[str, ...] = (
    # 関数引数の言及を検出する語です
    "関数の引数",
    # メソッド引数の言及を検出する語です
    "メソッドの引数",
    # 引数の言及を検出する語です
    "引数",
    # 戻り値の言及を検出する語です
    "戻り値",
    # コールバックの言及を検出する語です
    "コールバック",
    # ミューテーションの言及を検出する語です
    "ミューテーション",
    # スタックトレースの言及を検出する語です
    "スタックトレース",
    # 例外クラスの言及を検出する語です
    "例外クラス",
    # 正規表現の言及を検出する語です
    "正規表現",
    # JSON-RPCプロトコル名の言及を検出する語です
    "JSON-RPC",
    # 標準出力名の言及を検出する語です
    "stdout",
    # 標準エラー出力名の言及を検出する語です
    "stderr",
    # AST用語の言及を検出する語です
    "AST",
    # 検証ライブラリ名の言及を検出する語です
    "Zod",
)
# 解説章内で禁止する関数呼出記法（name(...)）を検出する正規表現です
FUNC_CALL_PATTERN = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\(")
# 解説章内で禁止するソースコードパスおよびソースファイル拡張子表記を検出する正規表現です
SOURCE_PATH_PATTERN = re.compile(
    # リポジトリ内ソースパスまたは拡張子付きファイル名を照合します
    r"(?:\b(?:src|scripts|gui|tests|pptx_converter|themes)/[A-Za-z0-9_./-]+|\b[A-Za-z0-9_-]+\.(?:py|ts|tsx|js|jsx|css|json|yml|yaml|sh|ps1)\b)"
)
# 未置換プレースホルダおよび未記入マーカーを検出する正規表現です
UNFILLED_PLACEHOLDER_PATTERN = re.compile(r"(?:\{\{[A-Z0-9_]+\}\}|【TBD】|【未記入】)")


# @spec FN-AUT-013 INT-AUT-007 slugifyTitle
# スラッグ文字列を英小文字とハイフンのみのケバブケースへ正規化する補助関数です
def slugify_title(title: str, issue_number: int) -> str:
    # 英数字以外をハイフンに置換して小文字化します
    ascii_slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    # 先頭のコミットプレフィックス（feat-, fix- 等）を除去します
    ascii_slug = re.sub(r"^(?:feat|fix|docs|refactor|test|chore)-+", "", ascii_slug)
    # 有効な長さのASCIIスラッグが得られた場合は先頭40文字を返します
    if len(ascii_slug) >= 4:
        # 40文字以内で末尾ハイフンを除いて返却します
        return ascii_slug[:40].strip("-")
    # 日本語のみのタイトル等の場合はissue番号ベースのスラッグを返します
    return f"autonomous-task-{issue_number}"


# @spec FN-AUT-001 INT-AUT-010 selectNextPriorityIssue
# 未対応Issue群から依存関係と優先度ラベルに基づいて次タスクを選定する関数です
def select_next_priority_issue(
    issues: List[Dict[str, Any]],
    state: Optional[Dict[str, Any]] = None,
    ai_actor: str = "antigravity-2.0",
) -> Optional[Dict[str, Any]]:
    # 状態辞書が未指定の場合は空辞書で初期化します
    current_state = state or {}
    # メンテナー指示による優先Issue番号リストを取得します
    priority_overrides: List[int] = [int(x) for x in current_state.get("priority_order", [])]
    # 完了済みIssue番号の集合を取得します
    closed_numbers: Set[int] = {
        # クローズ状態のIssue番号を収集します
        int(item["number"]) for item in issues if str(item.get("state", "open")).lower() == "closed"
    }
    # 着手可能な候補リストを初期化します
    candidates: List[Tuple[Tuple[int, int, int], Dict[str, Any]]] = []

    # 入力された各Issueを走査します
    for issue in issues:
        # オープン状態でないIssueはスキップします
        if str(issue.get("state", "open")).lower() != "open":
            # 次のIssueへ進みます
            continue
        # Issue番号を整数として取得します
        issue_num = int(issue["number"])
        # ブロック元Issue番号リストを取得します
        blocked_by = [int(b) for b in issue.get("blocked_by", [])]
        # 未クローズのIssueによってブロックされているか判定します
        unresolved_blockers = [b for b in blocked_by if b not in closed_numbers]
        # 未解決のブロッカーが存在する場合は着手対象から除外します
        if unresolved_blockers:
            # 次のIssueへ進みます
            continue

        # ラベル名の集合を小文字で抽出します
        raw_labels = issue.get("labels", [])
        # ラベルが辞書形式でも文字列形式でも扱えるように正規化します
        labels: Set[str] = {
            # 辞書ならnameキー、文字列ならそのまま小文字化します
            (lbl.get("name", "") if isinstance(lbl, dict) else str(lbl)).lower()
            for lbl in raw_labels
        }

        # メンテナー優先指定がある場合の順位スコアを計算します
        override_rank = priority_overrides.index(issue_num) if issue_num in priority_overrides else 9999
        # ラベルに基づく優先度ランク（小さいほど高優先）を初期化します
        label_rank = 50
        # 最優先ラベル（priority:high または critical）がある場合
        if "priority:high" in labels or "critical" in labels:
            # 最上位ランクを設定します
            label_rank = 10
        # バグ修正ラベル（bug または bugfix）がある場合
        elif "bug" in labels or "bugfix" in labels:
            # 第2位ランクを設定します
            label_rank = 20
        # 新機能ラベル（feature または feat）がある場合
        elif "feature" in labels or "feat" in labels:
            # 第3位ランクを設定します
            label_rank = 30
        # 改善ラベル（enhancement）がある場合
        elif "enhancement" in labels:
            # 第4位ランクを設定します
            label_rank = 40

        # ブランチ種別プレフィックスを決定します
        branch_type = "fix" if ("bug" in labels or "bugfix" in labels) else "feat"
        # Issueタイトルを取得します
        title = str(issue.get("title", f"issue-{issue_num}"))
        # 規約準拠のスラッグを生成します
        slug = str(issue.get("slug") or slugify_title(title, issue_num))
        # リポジトリ規約準拠のブランチ名を構築します
        branch_name = f"{branch_type}/{ai_actor}/issue-{issue_num}/{slug}"

        # 選定結果オブジェクトを構築します
        selected_info: Dict[str, Any] = {
            # Issue番号です
            "issue_number": issue_num,
            # Issueタイトルです
            "title": title,
            # 導出されたブランチ種別です
            "branch_type": branch_type,
            # 規約準拠ブランチ名です
            "compliant_branch_name": branch_name,
            # Worktreeディレクトリ推奨名です
            "worktree_dir_name": branch_name.replace("/", "_"),
            # 優先度スコアタプルです
            "priority_key": [override_rank, label_rank, issue_num],
        }
        # ソートキーとともに候補リストへ追加します
        candidates.append(((override_rank, label_rank, issue_num), selected_info))

    # 着手可能な候補が1件もない場合は None を返します
    if not candidates:
        # 候補なしを返却します
        return None

    # 優先度キーの昇順で候補をソートします
    candidates.sort(key=lambda item: item[0])
    # 最優先のIssue情報を返却します
    return candidates[0][1]


# @spec FN-AUT-002 INT-AUT-001 evaluateStageAToBGate
# Stage A起票エージェントとは異なる独立審査エージェントがPBIのStage B移行可否を判定する関数です
def evaluate_stage_a_to_b_gate(
    pbi_path: Path,
    drafter_agent_id: str,
    reviewer_agent_id: str,
    approved_assumptions: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    # 違反メッセージのリストを初期化します
    violations: List[str] = []
    # エスカレーション項目（人間判断待ち仮定）のリストを初期化します
    escalations: List[str] = []
    # 承認済み仮定ID集合を初期化します
    approved_asm = approved_assumptions or set()

    # 起票エージェントIDを前後空白除去して取得します
    clean_drafter = (drafter_agent_id or "").strip()
    # 審査エージェントIDを前後空白除去して取得します
    clean_reviewer = (reviewer_agent_id or "").strip()

    # 1. マルチエージェント分離検証（同一エージェントによる自己承認の絶対拒否）
    if not clean_drafter or not clean_reviewer:
        # エージェントID欠落エラーを記録します
        violations.append("[ERR-VAL-005] 起票エージェントIDまたは審査エージェントIDが指定されていません。")
    elif clean_drafter == clean_reviewer:
        # 同一エージェントによる自己承認違反を記録します
        violations.append(
            f"[ERR-VAL-005] Stage A起票エージェント ({clean_drafter}) とStage A→B審査エージェント ({clean_reviewer}) が同一です。別エージェントによる独立審査が必須です。"
        )

    # PBIファイルが存在しない場合は直ちにREJECTを返します
    if not pbi_path.is_file():
        # ファイル不在エラーを追加します
        violations.append(f"[ERR-NOT-002] 審査対象のPBIファイルが存在しません: {pbi_path.name}")
        # REJECT判定辞書を返却します
        return {
            # PBI識別子は不明とします
            "pbi_id": "UNKNOWN",
            # 起票エージェントIDです
            "drafter_agent_id": clean_drafter,
            # 審査エージェントIDです
            "reviewer_agent_id": clean_reviewer,
            # 判定結果はREJECTです
            "decision": "REJECT",
            # 違反リストです
            "violations": violations,
            # エスカレーションリストです
            "escalations": escalations,
        }

    # PBI全文をUTF-8で読み込みます
    content = pbi_path.read_text(encoding="utf-8")
    # PBI IDの初期値を設定します
    pbi_id = "UNKNOWN"
    # Frontmatterの関連Issue番号集合を初期化します
    fm_issue_nums: Set[int] = set()

    # 2. YAML Frontmatter の検証
    fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", content)
    # Frontmatterが存在しない場合
    if not fm_match:
        # Frontmatter欠落違反を記録します
        violations.append("[PBI-FM-ERR] 有効なYAML Frontmatterが存在しません。")
    else:
        # Frontmatter本文を取得します
        fm_body = fm_match.group(1)
        # pbi_id を抽出します
        id_match = re.search(r'^pbi_id:\s*"?(PBI-\d{3})"?', fm_body, re.MULTILINE)
        # pbi_id が取得できた場合は記録します
        if id_match:
            # PBI IDを更新します
            pbi_id = id_match.group(1)
        # 必須キーがすべて存在するか走査します
        for req_key in REQUIRED_PBI_FM_KEYS:
            # キーが行頭に存在するか検査します
            if not re.search(rf"^{re.escape(req_key)}:", fm_body, re.MULTILINE):
                # 必須キー欠落違反を記録します
                violations.append(f"[PBI-FM-KEY] Frontmatter必須キー '{req_key}' が欠落しています。")
        # related_issue_numbers 行が存在する場合は整数配列書式であることを検証します
        issue_nums_match = re.search(r"^related_issue_numbers:\s*(.+)$", fm_body, re.MULTILINE)
        # related_issue_numbers 行が定義されている場合
        if issue_nums_match:
            # 値部分から行末コメントを除去して書式検査します
            raw_issue_val = issue_nums_match.group(1).strip()
            # 整数配列書式の正規表現照合結果を取得します
            fmt_match = re.match(r"^\[\s*(\d+(?:\s*,\s*\d+)*)?\s*\](?:\s*#.*)?$", raw_issue_val)
            # 整数配列書式に適合しない場合は違反を記録します
            if not fmt_match:
                # related_issue_numbers 書式違反を記録します
                violations.append("[PBI-FM-ISSUE] Frontmatterキー 'related_issue_numbers' は整数配列（例: [35] または []）形式で記述してください。")
            elif fmt_match.group(1):
                # Frontmatterの整数Issue番号集合を抽出します
                fm_issue_nums = {int(tok.strip()) for tok in fmt_match.group(1).split(",") if tok.strip().isdigit()}

    # 2.5 必須引用ブロック（> 関連 GitHub Issue:）の有無・非空・Frontmatter整合性を検証します
    content_lines = content.splitlines()
    # 引用ヘッダー行インデックスを初期化します
    quote_start_idx: Optional[int] = None
    # ヘッダー行直後の値文字列を初期化します
    quote_inline_val = ""
    # 行配列を走査して引用ヘッダー行を探索します
    for idx, line in enumerate(content_lines):
        # 関連 GitHub Issue 引用ヘッダー行に一致するか判定します
        m_quote = re.match(r"^>\s*関連\s*GitHub\s*Issue:(.*)$", line)
        # 一致した場合は位置とヘッダー直後文字列を記録して走査を終了します
        if m_quote:
            # 開始行インデックスを記録します
            quote_start_idx = idx
            # ヘッダー直後の文字列を保持します
            quote_inline_val = m_quote.group(1).strip()
            # 最初の引用ブロックのみ検証するためループを抜けます
            break
    # 引用ヘッダー行が存在しない場合は違反を記録します
    if quote_start_idx is None:
        # 引用ブロック欠落違反を記録します
        violations.append("[PBI-ISSUE-QUOTE] 必須の関連Issue引用ブロック（'> 関連 GitHub Issue: ...'）が存在しません。")
    else:
        # 引用ヘッダー行を含む連続引用行リストを初期化します
        quote_lines = [content_lines[quote_start_idx]]
        # 次行インデックスを設定します
        next_q_idx = quote_start_idx + 1
        # 連続する引用行を追加収集します
        while next_q_idx < len(content_lines) and content_lines[next_q_idx].lstrip().startswith(">"):
            # 継続引用行を追加します
            quote_lines.append(content_lines[next_q_idx])
            # 次の行へ進みます
            next_q_idx += 1
        # ヘッダー直後文字列または継続引用行本文に非空内容が存在するか判定します
        has_quote_body = bool(quote_inline_val) or any(re.sub(r"^>\s*", "", ql).strip() for ql in quote_lines[1:])
        # 引用ブロックの内容が空の場合は違反を記録します
        if not has_quote_body:
            # 引用ブロック空内容違反を記録します
            violations.append("[PBI-ISSUE-QUOTE] 関連Issue引用ブロック（'> 関連 GitHub Issue:'）の内容が空です。")
        elif fm_issue_nums:
            # 収集した引用ブロック全体を結合します
            quote_block_text = "\n".join(quote_lines)
            # 引用ブロック内の全Issue番号を抽出します
            quote_nums = {int(m) for m in re.findall(r"(?:Issue\s*#|\[#|/issues/|#)(\d+)", quote_block_text, flags=re.IGNORECASE)}
            # FrontmatterのIssue番号のうち引用ブロックに含まれない番号を特定します
            missing_quote_nums = sorted(fm_issue_nums - quote_nums)
            # 欠落番号が存在する場合は不整合違反を記録します
            if missing_quote_nums:
                # 引用ブロックとの不整合違反を記録します
                violations.append(f"[PBI-ISSUE-QUOTE] 関連Issue引用ブロック（'> 関連 GitHub Issue:'）に Frontmatter の related_issue_numbers ({missing_quote_nums}) が含まれていません。")

    # 3. 必須章節構造（tpl_98_pbi_template.md 準拠）の検証
    for req_heading in REQUIRED_PBI_HEADINGS:
        # 見出しが本文中に存在するか確認します
        if req_heading not in content:
            # 見出し欠落違反を記録します
            violations.append(f"[PBI-HDG-ERR] 必須見出し '{req_heading}' が存在しません。")

    # 3.5 平易「解説」章および統一4項目の検証（管理職向け平易表現チェックを含む）
    violations.extend(validate_plain_explanation_section(content, doc_type="pbi", is_template=False))

    # 4. 受け入れ基準（AC）の Given-When-Then 形式および禁止曖昧語検査
    ac_lines = [
        # AC定義行を抽出します
        line.strip()
        for line in content.splitlines()
        if re.match(r"^-\s*\[[ xX]\]\s*\*\*AC-\d+:\*\*", line.strip())
    ]
    # ACが1件も定義されていない場合
    if not ac_lines:
        # AC未定義違反を記録します
        violations.append("[PBI-AC-EMPTY] 受け入れ基準（AC-1〜）が1件も定義されていません。")
    else:
        # 各AC行についてGiven/When/Thenと禁止語を検査します
        for ac_line in ac_lines:
            # Given / When / Then の全キーワードが含まれるか確認します
            if not ("Given" in ac_line and "When" in ac_line and "Then" in ac_line):
                # Given-When-Then形式違反を記録します
                violations.append(f"[PBI-AC-GWT] ACがGiven-When-Then形式を満たしていません: {ac_line[:60]}...")
            # インラインコードを除いたテキストを作成します
            plain_ac = re.sub(r"`[^`]*`", "", ac_line)
            # 禁止曖昧語が含まれていないか走査します
            for word in sorted(FORBIDDEN_WORDS):
                # 禁止語が検出された場合
                if word in plain_ac:
                    # 禁止語違反を記録します
                    violations.append(f"[PBI-AC-FORBIDDEN] AC内に禁止曖昧語 '{word}' が含まれています。")

    # 5. セキュリティ・プライバシー・異文字（ホスト絶対パス・韓国語ハングル）検査
    for idx, line in enumerate(content.splitlines(), start=1):
        # ホスト絶対パスが含まれる場合
        if HOST_PATH_PATTERN.search(line):
            # 絶対パス混入違反を記録します
            violations.append(f"[Q-09-PATH] {idx}行目にホスト固有絶対パスが含まれています。")
        # ハングル文字が含まれる場合
        if HANGUL_PATTERN.search(line):
            # 非日本語文字混入違反を記録します
            violations.append(f"[Q-09-CHAR] {idx}行目に韓国語（ハングル文字）が混入しています。")

    # 6. 未承認の仮定マーカー（【仮定: ASM-NNN】）の検出とエスカレーション判定
    asm_matches = set(re.findall(r"【仮定:\s*(ASM-\d{3})】", content))
    # 未承認の仮定IDを抽出します
    unapproved_asm = sorted(asm_matches - approved_asm)
    # 未承認の仮定が残存している場合
    for asm_id in unapproved_asm:
        # エスカレーションリストへ追加します
        escalations.append(f"未承認の仮定マーカー {asm_id} が残存しています（メンテナー承認待ち）。")

    # 判定結果を決定します（違反があればREJECT、違反なしで未承認仮定があればESCALATE、すべてクリアならPASS）
    if violations:
        # 違反ありのためREJECTとします
        decision = "REJECT"
    elif escalations:
        # 人間判断待ちのためESCALATEとします
        decision = "ESCALATE"
    else:
        # 全基準合格のためPASSとします
        decision = "PASS"

    # ゲート審査結果辞書を返却します
    return {
        # 対象PBI IDです
        "pbi_id": pbi_id,
        # Stage A起票エージェントIDです
        "drafter_agent_id": clean_drafter,
        # Stage A→B独立審査エージェントIDです
        "reviewer_agent_id": clean_reviewer,
        # ゲート判定結果（PASS / REJECT / ESCALATE）です
        "decision": decision,
        # 検出された違反リストです
        "violations": violations,
        # 検出されたエスカレーション事項リストです
        "escalations": escalations,
        # 未承認の仮定ID一覧です
        "unapproved_assumptions": unapproved_asm,
    }


# 日本標準時（JST: UTC+9）タイムゾーン定数を定義します
_DEV_LOOP_JST = timezone(timedelta(hours=9))
# 自動解除を許可しない非対象隔離ステータスコード集合を定義します
NON_RELEASABLE_ESCALATION_STATUSES: Set[str] = {
    "CLI_AGENT_MISSING_SKIPPED",
    "STAGE_A_FAILED_SKIPPED",
    "GATE_REJECTED_SKIPPED",
    "STACK_BRANCH_FAILED_SKIPPED",
    "STAGE_B_SPLIT_FAILED_SKIPPED",
    "STAGE_B_TEST_FAILED_SKIPPED",
    "STAGE_B_REVIEW_REJECTED_SKIPPED",
    "DOD_FAILED_SKIPPED",
    "IDENTITY_GATE_ABORTED",
    "FINALIZE_PBI_FAILED",
}


# @spec FN-AUT-195 INT-AUT-195 _safeIntValue
# 値をbool除外で安全に整数変換する内部補助関数です
def _safe_int_value(value: Any) -> Optional[int]:
    # bool型は整数扱いしないため除外します
    if isinstance(value, bool):
        # Noneを返却します
        return None
    # 整数または数値文字列を安全に変換します
    try:
        # 整数化した値を返却します
        return int(value)
    except (TypeError, ValueError):
        # 変換不能時はNoneを返却します
        return None


# @spec FN-AUT-194 INT-AUT-194 recalculateStackHeadAndIndices
# local_stack配列のstack_index・status・stack_head_branchを再計算する単一共通関数です
def recalculate_stack_head_and_indices(state: Dict[str, Any]) -> str:
    # スタック台帳配列を安全に取得します
    raw_stack = state.get("local_stack")
    # リスト型でない場合は空リストで初期化します
    if not isinstance(raw_stack, list):
        # 空リストを設定します
        raw_stack = []
        # 状態辞書へ格納します
        state["local_stack"] = raw_stack
    # 有効な辞書エントリのみを抽出して保持します
    local_stack = [entry for entry in raw_stack if isinstance(entry, dict)]
    # 不正要素が混入していた場合は有効要素のみで置き換えます
    if len(local_stack) != len(raw_stack):
        # 浄化済み配列を再格納します
        state["local_stack"] = local_stack
    # 各エントリのインデックスと状態を再評価します
    for idx, entry in enumerate(local_stack):
        # 0始まりの連番インデックスを再設定します
        entry["stack_index"] = idx
        # 未解消のHUMAN-CHECK一覧を安全に抽出します
        raw_hcs = entry.get("human_checks")
        # 辞書要素のみを未解消件数判定の対象とします
        unresolved_hc = [x for x in raw_hcs if isinstance(x, dict)] if isinstance(raw_hcs, list) else []
        # 現在のステータス文字列を取得します
        cur_status = str(entry.get("status") or "")
        # conflict状態は自動で上書きせず保持します
        if cur_status == "conflict":
            # 次エントリへ進みます
            continue
        # 未解消HUMAN-CHECKが残っている場合はneeds_reviewを設定します
        if unresolved_hc:
            # 人間確認待ち状態を設定します
            entry["status"] = "needs_review"
        # 先頭位置の場合は公開可能状態を設定します
        elif idx == 0:
            # 公開可能状態を設定します
            entry["status"] = "ready_to_publish"
        # 2件目以降は親取り込み待ち状態を設定します
        else:
            # 親待ち状態を設定します
            entry["status"] = "waiting_parent"
    # 新しい正常スタック先端ブランチ名を算出します
    new_head = str(local_stack[-1].get("head_branch") or "") if local_stack else ""
    # 状態辞書のstack_head_branchを更新します
    state["stack_head_branch"] = new_head
    # 更新後の先端ブランチ名を返却します
    return new_head


# @spec FN-AUT-195 INT-AUT-195 getPendingHumanChecks
# human_check_itemsとlocal_stack[].human_checksを統合し重複排除・承認/解消除外済み未解消HC一覧を返すSSOT関数です
def get_pending_human_checks(state: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    # 状態辞書が辞書でない場合は空リストを返却します
    if not isinstance(state, dict):
        # 空リストを返却します
        return []
    # 承認済みIDおよび解消済みHC IDの統合集合を構築します
    raw_approved = state.get("approved_ids") if isinstance(state.get("approved_ids"), list) else []
    # 解消済みHC ID配列を安全に取得します
    raw_resolved = state.get("resolved_hc_ids") if isinstance(state.get("resolved_hc_ids"), list) else []
    # 除外対象ID集合を生成します
    excluded_ids: Set[str] = {
        str(x).strip() for x in raw_approved if str(x).strip()
    } | {
        str(x).strip() for x in raw_resolved if str(x).strip()
    }
    # 統合候補リストを初期化します
    candidates: List[Dict[str, Any]] = []
    # トップレベル human_check_items を収集します
    raw_top = state.get("human_check_items")
    # リスト型の場合のみ辞書要素を複製追加します
    if isinstance(raw_top, list):
        # 辞書要素のみを追加します
        candidates.extend(dict(hc) for hc in raw_top if isinstance(hc, dict))
    # local_stack[].human_checks を補完収集します
    raw_stack = state.get("local_stack")
    # リスト型の場合のみ各スタックエントリを走査します
    if isinstance(raw_stack, list):
        # 各スタックエントリを走査します
        for st_entry in raw_stack:
            # 辞書以外はスキップします
            if not isinstance(st_entry, dict):
                # 次エントリへ進みます
                continue
            # エントリの未解消 human_checks を取得します
            st_hcs = st_entry.get("human_checks")
            # リスト型でない場合はスキップします
            if not isinstance(st_hcs, list):
                # 次エントリへ進みます
                continue
            # 各項目に親スタックの欠損メタ情報を補完します
            for st_hc in st_hcs:
                # 辞書以外はスキップします
                if not isinstance(st_hc, dict):
                    # 次項目へ進みます
                    continue
                # 複製辞書を作成します
                merged = dict(st_hc)
                # Issue番号欠損時は親スタックから補完します
                if merged.get("issue_number") is None and st_entry.get("issue_number") is not None:
                    # 親スタックのIssue番号を転記します
                    merged["issue_number"] = st_entry.get("issue_number")
                # PBI ID欠損時は親スタックから補完します
                if not merged.get("pbi_id") and st_entry.get("pbi_id"):
                    # 親スタックのPBI IDを転記します
                    merged["pbi_id"] = st_entry.get("pbi_id")
                # 候補リストへ追加します
                candidates.append(merged)
    # 重複排除済み結果リストを初期化します
    results: List[Dict[str, Any]] = []
    # 既出キー集合を初期化します
    seen_keys: Set[str] = set()
    # 候補項目を順番にフィルタ・正規化します
    for hc in candidates:
        # ステータス文字列を正規化します（未指定時はpending扱いとします）
        st_val = str(hc.get("status", "pending")).strip().lower()
        # pending以外（resolved等）は除外します
        if st_val and st_val != "pending":
            # 次項目へ進みます
            continue
        # 管理ID文字列を正規化します
        raw_id = str(hc.get("id") or "").strip()
        # 承認済み・解消済み集合に含まれるIDは除外します
        if raw_id and raw_id in excluded_ids:
            # 次項目へ進みます
            continue
        # Issue番号を安全に整数化します（非整数時は0とします）
        issue_no = _safe_int_value(hc.get("issue_number"))
        # 論点文字列を取得します
        topic_text = str(hc.get("topic", "")).strip()
        # 重複判定キーを決定します（管理ID優先、空時はIssueと論点）
        dedup_key = raw_id or f"{issue_no if issue_no is not None else ''}:{topic_text}"
        # 既出キーは重複排除します
        if dedup_key in seen_keys:
            # 次項目へ進みます
            continue
        # 既出キー集合へ記録します
        seen_keys.add(dedup_key)
        # 出力項目辞書を正規化して複製します
        item_out = dict(hc)
        # ステータスをpendingで統一します
        item_out["status"] = "pending"
        # Issue番号を正規化します（None時はそのまま保持または0）
        if issue_no is not None:
            # 整数値で格納します
            item_out["issue_number"] = issue_no
        # 結果リストへ追加します
        results.append(item_out)
    # 統合・重複排除済みの未解消HC一覧を返却します
    return results


# @spec FN-AUT-196 INT-AUT-196 getLivePendingDecisions
# daemon_state.jsonの3ソースのみからユニークID基準のライブ未決案件一覧を返すSSOT関数です
def get_live_pending_decisions(state: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    # 状態辞書が辞書でない場合は空リストを返却します
    if not isinstance(state, dict):
        # 空リストを返却します
        return []
    # 承認済みID集合を構築します
    raw_approved = state.get("approved_ids") if isinstance(state.get("approved_ids"), list) else []
    # 文字列化した承認済みID集合を作成します
    approved_set: Set[str] = {str(x).strip() for x in raw_approved if str(x).strip()}
    # 結果リストと既出ID集合を初期化します
    decisions: List[Dict[str, Any]] = []
    # 重複防止用ID集合を初期化します
    seen_ids: Set[str] = set()

    # 1. 未解消 HUMAN-CHECK を追加します
    for hc in get_pending_human_checks(state):
        # 管理ID文字列を取得します
        hc_id = str(hc.get("id") or "").strip()
        # Issue番号を安全取得します
        issue_no = _safe_int_value(hc.get("issue_number")) or 0
        # 論点文字列を取得します
        topic_txt = str(hc.get("topic") or "").strip()
        # 重複排除キーを決定します
        key = hc_id or f"HC:{issue_no}:{topic_txt}"
        # 既出キーはスキップします
        if key in seen_ids:
            # 次項目へ進みます
            continue
        # 既出集合へ追加します
        seen_ids.add(key)
        # 未決レコードを追加します
        decisions.append(
            {
                "id": hc_id or key,
                "kind": "human_check",
                "issue_number": issue_no,
                "pbi_id": str(hc.get("pbi_id") or "").strip(),
                "topic": topic_txt,
                "recommendation": str(hc.get("recommendation") or "").strip(),
            }
        )

    # 2. pending_escalations 内の未承認仮定 ASM-NNN を追加します
    pending_esc = state.get("pending_escalations")
    # 辞書型の場合のみ走査します
    if isinstance(pending_esc, dict):
        # キーを昇順走査して決定論的順序を保ちます
        for issue_key in sorted(pending_esc.keys(), key=lambda x: str(x)):
            # メタ辞書を取得します
            meta = pending_esc.get(issue_key)
            # 辞書でない場合はスキップします
            if not isinstance(meta, dict):
                # 次エントリへ進みます
                continue
            # 保留理由種別を正規化します
            r_type = str(meta.get("reason_type") or "").strip().lower()
            # assumption または mixed のみASM収集対象とします
            if r_type not in ("assumption", "mixed"):
                # 次エントリへ進みます
                continue
            # 必須承認ID配列を安全取得します
            req_ids = meta.get("required_ids") if isinstance(meta.get("required_ids"), list) else []
            # Issue番号を安全取得します
            issue_no = _safe_int_value(issue_key) or 0
            # 各必要IDから未承認のASM-NNNを抽出します
            for raw_req in req_ids:
                # 文字列を正規化します
                req_id = str(raw_req or "").strip()
                # ASM-接頭辞でない、承認済み、または既出の場合はスキップします
                if not req_id.upper().startswith("ASM-") or req_id in approved_set or req_id in seen_ids:
                    # 次IDへ進みます
                    continue
                # 既出集合へ登録します
                seen_ids.add(req_id)
                # 未決レコードを追加します
                decisions.append(
                    {
                        "id": req_id,
                        "kind": "assumption",
                        "issue_number": issue_no,
                        "pbi_id": str(meta.get("pbi_id") or "").strip(),
                        "topic": f"未承認の仮定 {req_id} の採否判断",
                        "recommendation": "",
                    }
                )

    # 3. pending_pbi_approvals 内の未承認 PBI を追加します（non_releasable除外）
    pending_pbi_map = state.get("pending_pbi_approvals")
    # 辞書型の場合のみ走査します
    if isinstance(pending_pbi_map, dict):
        # キーを昇順走査します
        for issue_key in sorted(pending_pbi_map.keys(), key=lambda x: str(x)):
            # メタ辞書を取得します
            meta = pending_pbi_map.get(issue_key)
            # 文字列形式も後方互換として許容します
            if isinstance(meta, str):
                # 辞書形式へラップします
                meta = {"pbi_id": meta, "approved": False}
            # 辞書でない場合はスキップします
            if not isinstance(meta, dict):
                # 次エントリへ進みます
                continue
            # 既に承認済みの場合はスキップします
            if bool(meta.get("approved")):
                # 次エントリへ進みます
                continue
            # non_releasable隔離中は自動解除対象外のためスキップします
            esc_meta = pending_esc.get(str(issue_key)) if isinstance(pending_esc, dict) else None
            # 種別がnon_releasableならスキップします
            if isinstance(esc_meta, dict) and str(esc_meta.get("reason_type") or "").strip().lower() == "non_releasable":
                # 次エントリへ進みます
                continue
            # 対象PBI IDとIssueキーを取得します
            pbi_id = str(meta.get("pbi_id") or "").strip()
            # Issue番号文字列を正規化します
            key_str = str(issue_key).strip()
            # 承認済み集合にいずれかの識別子が含まれているか判定します
            if (pbi_id and pbi_id in approved_set) or key_str in approved_set or f"#{key_str}" in approved_set:
                # 既に承認済みのためスキップします
                continue
            # 識別IDを決定します
            dec_id = pbi_id or f"ISSUE-{key_str}"
            # 既出IDなら重複排除します
            if dec_id in seen_ids:
                # 次エントリへ進みます
                continue
            # 既出集合へ登録します
            seen_ids.add(dec_id)
            # 未決レコードを追加します
            decisions.append(
                {
                    "id": dec_id,
                    "kind": "pbi_approval",
                    "issue_number": _safe_int_value(key_str) or 0,
                    "pbi_id": pbi_id,
                    "topic": f"PBI {dec_id} の Stage B 着手承認待ち",
                    "recommendation": "",
                }
            )
    # 統合・重複排除済みのライブ未決案件一覧を返却します
    return decisions


# @spec FN-AUT-197 INT-AUT-197 resolveHumanChecksInState
# トップレベルhuman_check_itemsとlocal_stack[].human_checksを単一ロジックで整合解消するSSOT関数です
def resolve_human_checks_in_state(
    state: Dict[str, Any],
    target_ids: Optional[Set[str]] = None,
    issue_number: Optional[int] = None,
    resolution_note: str = "Resolved by maintainer",
    now_jst: Optional[datetime] = None,
    raise_on_conflict: bool = False,
) -> Dict[str, Any]:
    # 解消基準JST時刻文字列を決定します
    resolved_dt = (now_jst or datetime.now(_DEV_LOOP_JST)).isoformat(timespec="seconds")
    # 既存の承認済み・解消済みID集合を安全取得します
    approved_set: Set[str] = {
        str(x).strip()
        for x in (state.get("approved_ids") if isinstance(state.get("approved_ids"), list) else [])
        if str(x).strip()
    }
    # 既存の解消済みHC ID集合を安全取得します
    resolved_hc_set: Set[str] = {
        str(x).strip()
        for x in (state.get("resolved_hc_ids") if isinstance(state.get("resolved_hc_ids"), list) else [])
        if str(x).strip()
    }
    # local_stack[].resolved_human_checks 由来の既解消IDも収集して同期対象とします
    raw_stack = state.get("local_stack")
    # 履歴由来の既解消ID集合を初期化します
    history_resolved_ids: Set[str] = set()
    # リスト型の場合のみ走査します
    if isinstance(raw_stack, list):
        # 各スタックエントリを走査します
        for entry in raw_stack:
            # 辞書以外はスキップします
            if not isinstance(entry, dict):
                # 次エントリへ進みます
                continue
            # 解消済み履歴配列を取得します
            r_hist = entry.get("resolved_human_checks")
            # リスト型の場合のみIDを収集します
            if isinstance(r_hist, list):
                # 各履歴項目を走査します
                for r_item in r_hist:
                    # 辞書かつID非空の場合に追加します
                    if isinstance(r_item, dict):
                        # 管理IDを正規化します
                        rh_id = str(r_item.get("id") or "").strip()
                        # 非空なら集合へ追加します
                        if rh_id:
                            # 履歴由来IDを追加します
                            history_resolved_ids.add(rh_id)
    # フィルタID集合を決定します（None時は既存承認済み・解消済み・履歴由来を全対象とします）
    if target_ids is None:
        # 既解消ID集合全体を対象とします
        filter_ids: Optional[Set[str]] = (approved_set | resolved_hc_set | history_resolved_ids) if issue_number is None else None
    else:
        # 明示指定されたID集合を正規化します
        filter_ids = {str(x).strip() for x in target_ids if str(x).strip()}
    # 対象Issue番号を安全整数化します
    target_issue_int = _safe_int_value(issue_number) if issue_number is not None else None
    # 今回解消した件数カウンタを初期化します
    resolved_now_count = 0
    # 今回解消されたID集合を初期化します
    resolved_now_ids: Set[str] = set()
    # conflict状態のため安全スキップしたIssue番号リストを初期化します
    skipped_conflict_issues: List[int] = []
    # 最終対象エントリ参照を保持します
    matched_entry: Optional[Dict[str, Any]] = None

    # 1. local_stack[] 内の該当エントリを解消遷移させます
    if isinstance(raw_stack, list):
        # インデックス付きで各スタックエントリを走査します
        for idx, entry in enumerate(raw_stack):
            # 辞書以外はスキップします
            if not isinstance(entry, dict):
                # 次エントリへ進みます
                continue
            # エントリのIssue番号を安全取得します
            entry_issue = _safe_int_value(entry.get("issue_number"))
            # Issue限定指定がある場合は一致エントリのみ処理します
            if target_issue_int is not None and entry_issue != target_issue_int:
                # 次エントリへ進みます
                continue
            # 現在の未解消human_checks配列を安全取得します
            raw_pending = entry.get("human_checks")
            # 辞書要素のみ複製して走査します
            pending_checks = [dict(x) for x in raw_pending if isinstance(x, dict)] if isinstance(raw_pending, list) else []
            # 既存の解消履歴配列を安全取得します
            raw_hist = entry.get("resolved_human_checks")
            # 辞書要素のみ複製します
            resolved_history = [dict(x) for x in raw_hist if isinstance(x, dict)] if isinstance(raw_hist, list) else []
            # 現在のエントリステータスを取得します
            cur_status = str(entry.get("status") or "")
            # conflict状態時の境界処理を行います
            if cur_status == "conflict":
                # 直接API/CLI呼出時は既存契約どおりValueErrorを送出します
                if raise_on_conflict:
                    # 競合拒否エラーを送出します
                    raise ValueError("[ERR-VAL-006] status == 'conflict' のエントリは resolve-stack-review で解消できません。")
                # 一括同期時は対象IDを持つ場合のみスキップ記録して継続します
                if entry_issue is not None:
                    # スキップIssue番号を記録します
                    skipped_conflict_issues.append(entry_issue)
                # 次エントリへ進みます
                continue
            # 対象エントリ参照を記録します
            matched_entry = entry
            # 残存リストを初期化します
            remaining_checks: List[Dict[str, Any]] = []
            # このエントリで解消が発生したか追跡します
            entry_changed = False
            # 各未解消HCをフィルタ条件に従って振り分けます
            for hc_item in pending_checks:
                # 管理IDを正規化します
                item_id = str(hc_item.get("id") or "").strip()
                # 全件解消またはフィルタ一致時のみ解消します
                should_resolve = (filter_ids is None) or (bool(item_id) and item_id in filter_ids)
                # 条件一致時はresolvedへ更新して履歴へ移動します
                if should_resolve:
                    # ステータスをresolvedへ更新します
                    hc_item["status"] = "resolved"
                    # 解消時刻を常時付与します
                    hc_item["resolved_at_jst"] = resolved_dt
                    # 解消メモを記録します
                    hc_item["resolution_note"] = str(resolution_note or "")
                    # 解消履歴へ追加します
                    resolved_history.append(hc_item)
                    # 件数を加算します
                    resolved_now_count += 1
                    # 変更フラグを立てます
                    entry_changed = True
                    # IDが非空なら記録します
                    if item_id:
                        # 今回解消ID集合へ追加します
                        resolved_now_ids.add(item_id)
                else:
                    # 未一致項目は残存リストへ保持します
                    remaining_checks.append(hc_item)
            # 変更があった場合またはIssue限定指定時はエントリを更新します
            if entry_changed or target_issue_int is not None:
                # 残存HC配列を更新します
                entry["human_checks"] = remaining_checks
                # 解消履歴配列を更新します
                entry["resolved_human_checks"] = resolved_history
                # needs_review の場合のみ残存0件時に正規ステータスへ遷移します（他ステータスは非破壊）
                if cur_status == "needs_review" and not remaining_checks:
                    # 先頭ならready_to_publish、後続ならwaiting_parentへ遷移します
                    entry["status"] = "ready_to_publish" if idx == 0 else "waiting_parent"

    # 同期すべき解消ID集合を統合します（今回解消ID＋履歴由来ID＋明示指定ID）
    sync_target_ids: Set[str] = set(resolved_now_ids) | set(history_resolved_ids)
    # フィルタ指定が非Noneのときもトップレベル一致確認用に統合します
    if filter_ids is not None:
        # フィルタID集合を含めます
        sync_target_ids |= filter_ids

    # 2. トップレベル human_check_items の一致項目を resolved へ同期更新します
    raw_top_hcs = state.get("human_check_items")
    # リスト型の場合のみ走査します
    if isinstance(raw_top_hcs, list):
        # 各トップレベルHC項目を走査します
        for top_hc in raw_top_hcs:
            # 辞書以外はスキップします
            if not isinstance(top_hc, dict):
                # 次項目へ進みます
                continue
            # 管理IDを正規化します
            top_id = str(top_hc.get("id") or "").strip()
            # Issue番号を安全整数化します
            top_issue = _safe_int_value(top_hc.get("issue_number"))
            # 更新対象かどうか判定します
            should_mark = (
                (target_issue_int is not None and top_issue == target_issue_int and (filter_ids is None or top_id in filter_ids))
                or (bool(top_id) and top_id in sync_target_ids)
            )
            # 条件一致時のみresolvedへ更新します
            if should_mark:
                # 既にresolvedでない場合のみ解消件数と時刻を更新します
                if str(top_hc.get("status") or "").strip().lower() != "resolved":
                    # 解消時刻を付与します
                    top_hc["resolved_at_jst"] = resolved_dt
                elif not top_hc.get("resolved_at_jst"):
                    # 欠損している解消時刻を補完します
                    top_hc["resolved_at_jst"] = resolved_dt
                # ステータスをresolvedへ更新します
                top_hc["status"] = "resolved"
                # IDが非空なら記録集合へ追加します
                if top_id:
                    # 今回解消ID集合へ追加します
                    resolved_now_ids.add(top_id)

    # 3. resolved_hc_ids および approved_ids を重複排除・ソート同期します
    if resolved_now_ids or history_resolved_ids:
        # 解消IDをすべてresolved_hc_idsへ統合します
        resolved_hc_set |= resolved_now_ids | history_resolved_ids
        # HC解消IDがIssue限定解消または履歴由来で発生した場合approved_idsへも統合します
        if target_issue_int is not None or history_resolved_ids:
            # 承認済み集合へ統合します
            approved_set |= resolved_now_ids | history_resolved_ids
        # ソート済みリストで状態辞書を更新します
        state["resolved_hc_ids"] = sorted(resolved_hc_set)
        # ソート済みリストで承認済み配列を更新します
        state["approved_ids"] = sorted(approved_set)

    # 4. スタック全体の連番と先端を再計算します（local_stack存在時のみ）
    if isinstance(raw_stack, list):
        # 単一共通コアで再計算します
        recalculate_stack_head_and_indices(state)

    # 解消結果辞書を返却します
    return {
        "resolved_count": resolved_now_count,
        "resolved_ids": sorted(resolved_now_ids),
        "skipped_conflict_issues": skipped_conflict_issues,
        "entry": matched_entry,
        "new_entry_status": str(matched_entry.get("status") or "") if isinstance(matched_entry, dict) else "",
    }


# @spec FN-AUT-198 INT-AUT-198 reconcileEscalatedIssues
# escalated_issuesの保留解除をpending_escalations最優先・フェイルクローズ原則で一元判定するSSOT関数です
def reconcile_escalated_issues(state: Dict[str, Any]) -> List[int]:
    # escalated_issues がリストでない場合は空リストを返却します
    raw_esc = state.get("escalated_issues")
    # リスト型チェックを行います
    if not isinstance(raw_esc, list):
        # 空リストを返却します
        return []
    # 承認済みIDおよび解消済みHC IDの統合集合を構築します
    approved_set: Set[str] = {
        str(x).strip()
        for x in (state.get("approved_ids") if isinstance(state.get("approved_ids"), list) else [])
        if str(x).strip()
    }
    # 解消済みHC ID集合を構築します
    resolved_hc_set: Set[str] = {
        str(x).strip()
        for x in (state.get("resolved_hc_ids") if isinstance(state.get("resolved_hc_ids"), list) else [])
        if str(x).strip()
    }
    # 統合解消済み集合を作成します
    satisfied_ids: Set[str] = approved_set | resolved_hc_set
    # 現在の未解消HCを持つIssue番号集合を算出します
    pending_hc_issues: Set[int] = set()
    # 未解消HC一覧をSSOTヘルパーから取得します
    for p_hc in get_pending_human_checks(state):
        # Issue番号を安全変換します
        p_num = _safe_int_value(p_hc.get("issue_number"))
        # 有効なIssue番号を記録します
        if p_num is not None:
            # 集合へ追加します
            pending_hc_issues.add(p_num)

    # pending_escalations と pending_pbi_approvals マップを取得します
    pending_esc = state.get("pending_escalations") if isinstance(state.get("pending_escalations"), dict) else {}
    # pending_pbi_approvals を取得します
    pending_pbi = state.get("pending_pbi_approvals") if isinstance(state.get("pending_pbi_approvals"), dict) else {}

    # 後方互換条件3用に各Issueの最新非対象隔離ステータスを抽出します
    def _has_non_releasable_history(issue_no: int) -> bool:
        # stage_b_review_results の最新記録を確認します
        sb_list = state.get("stage_b_review_results")
        # リスト型の場合に該当Issueの最新記録を検査します
        if isinstance(sb_list, list):
            # 該当Issueの全記録を抽出します
            matched_sb = [
                r for r in sb_list
                if isinstance(r, dict) and _safe_int_value(r.get("issue_number")) == issue_no
            ]
            # 最新記録が非対象隔離コードであればTrueを返却します
            if matched_sb and str(matched_sb[-1].get("outcome_status") or "").strip() in NON_RELEASABLE_ESCALATION_STATUSES:
                # 隔離履歴ありとして返却します
                return True
        # worker_history の最新記録を確認します
        wh_list = state.get("worker_history")
        # リスト型の場合に該当Issueの最新記録を検査します
        if isinstance(wh_list, list):
            # 該当Issueの全記録を抽出します
            matched_wh = [
                h for h in wh_list
                if isinstance(h, dict) and _safe_int_value(h.get("issue_number")) == issue_no
            ]
            # 最新記録のstatusまたはoutcome_statusを確認します
            if matched_wh:
                # 候補ステータス文字列を取得します
                last_h = matched_wh[-1]
                # どちらかが非対象隔離コードならTrueを返却します
                if (
                    str(last_h.get("outcome_status") or "").strip() in NON_RELEASABLE_ESCALATION_STATUSES
                    or str(last_h.get("status") or "").strip() in NON_RELEASABLE_ESCALATION_STATUSES
                ):
                    # 隔離履歴ありとして返却します
                    return True
        # escalated_stack_branches の退避履歴を確認します
        esb_list = state.get("escalated_stack_branches")
        # リスト型の場合に該当Issueの最新記録を検査します
        if isinstance(esb_list, list):
            # 該当Issueの全退避記録を抽出します
            matched_esb = [
                e for e in esb_list
                if isinstance(e, dict) and _safe_int_value(e.get("issue_number")) == issue_no
            ]
            # 退避記録が存在し非対象隔離コードを含む場合はTrueを返却します
            if matched_esb:
                # 退避理由とoutcome_statusを確認します
                last_esb = matched_esb[-1]
                # 退避理由文字列を取得します
                reason_txt = str(last_esb.get("reason") or "")
                # outcome_statusまたはreasonに隔離コードが含まれればTrueとします
                if (
                    str(last_esb.get("outcome_status") or "").strip() in NON_RELEASABLE_ESCALATION_STATUSES
                    or any(code in reason_txt for code in NON_RELEASABLE_ESCALATION_STATUSES)
                ):
                    # 隔離履歴ありとして返却します
                    return True
        # 非対象隔離履歴なしと判定します
        return False

    # トップレベル human_check_items に紐づくIssue番号集合を構築します
    top_hc_issues: Set[int] = set()
    # リスト型の場合のみ走査します
    if isinstance(state.get("human_check_items"), list):
        # 各項目からIssue番号を収集します
        for hc_it in state["human_check_items"]:
            # 辞書要素のみ検査します
            if isinstance(hc_it, dict):
                # 安全に整数化します
                hc_num = _safe_int_value(hc_it.get("issue_number"))
                # 有効なら集合へ追加します
                if hc_num is not None:
                    # 登録します
                    top_hc_issues.add(hc_num)

    # 解除されたIssue番号リストと残存リストを初期化します
    released_issues: List[int] = []
    # 保持するIssueリストを初期化します
    kept_issues: List[Any] = []
    # escalated_issues 内の各要素を評価します
    for raw_item in raw_esc:
        # 整数変換できない不正要素は例外を送出せず無視します
        issue_no = _safe_int_value(raw_item)
        # 無効値はスキップします
        if issue_no is None:
            # 次要素へ進みます
            continue
        # 文字列キーを構築します
        issue_key = str(issue_no)
        # 解除判定フラグをFalseで初期化します（フェイルクローズ）
        should_release = False

        # 条件1（最優先）: pending_escalations に登録ありの場合
        if issue_key in pending_esc:
            # 保留メタ辞書を取得します
            esc_meta = pending_esc.get(issue_key)
            # 辞書型かつ許可種別であるか確認します
            if isinstance(esc_meta, dict):
                # 保留理由種別を取得します
                r_type = str(esc_meta.get("reason_type") or "").strip().lower()
                # 必須ID配列を取得します
                req_ids_raw = esc_meta.get("required_ids")
                # 非空文字列配列として正規化します
                req_ids = [str(x).strip() for x in req_ids_raw if str(x).strip()] if isinstance(req_ids_raw, list) else []
                # 許可種別かつ全必要ID解消済みかつ当該Issueの未解消HCが0件のみ解除します
                if (
                    r_type in ("assumption", "human_check", "mixed")
                    and bool(req_ids)
                    and all(rid in satisfied_ids for rid in req_ids)
                    and issue_no not in pending_hc_issues
                ):
                    # 解除許可とします
                    should_release = True
        # 条件2: pending_escalations 未登録かつ pending_pbi_approvals に登録ありの場合
        elif issue_key in pending_pbi:
            # 承認待機メタ情報を取得します
            p_meta = pending_pbi.get(issue_key)
            # 辞書型の場合のみ照合します
            if isinstance(p_meta, dict):
                # 対象PBI IDを取得します
                pbi_id = str(p_meta.get("pbi_id") or "").strip()
                # 承認済み集合に含まれるか判定します
                if (pbi_id and pbi_id in approved_set) or issue_key in approved_set or f"#{issue_key}" in approved_set:
                    # 承認済みフラグをTrueに更新します
                    p_meta["approved"] = True
                    # 解除許可とします
                    should_release = True
        # 条件3: 後方互換経路（双方未登録の既存状態データ）
        else:
            # 紐づくHCが存在し未解消HCが0件かつ非対象隔離履歴がない場合のみ解除します
            if issue_no in top_hc_issues and issue_no not in pending_hc_issues and not _has_non_releasable_history(issue_no):
                # 解除許可とします
                should_release = True

        # 判定に応じて解除または保持へ振り分けます
        if should_release:
            # 解除済みリストへ追加します
            released_issues.append(issue_no)
            # 解除完了した pending_escalations エントリを削除します
            if isinstance(state.get("pending_escalations"), dict):
                # キーが存在すれば安全削除します
                state["pending_escalations"].pop(issue_key, None)
        else:
            # 重複なく保持リストへ追加します
            if issue_no not in kept_issues:
                # 保持します
                kept_issues.append(issue_no)

    # 更新後の escalated_issues をソート保存します
    state["escalated_issues"] = sorted(kept_issues)
    # 解除されたIssue番号一覧を返却します
    return sorted(released_issues)


# @spec FN-AUT-003 INT-AUT-011 applyMaintainerFeedback
# 日報やコメントに記述されたメンテナーの非同期指示を解析して状態辞書へ即時反映する関数です
def apply_maintainer_feedback(
    feedback_text: str,
    current_state: Optional[Dict[str, Any]] = None,
    source_id: str = "",
    now_jst: Optional[datetime] = None,
) -> Dict[str, Any]:
    # 既存状態をコピーまたは新規初期化します
    state: Dict[str, Any] = dict(current_state or {})
    # 承認済みIDリストを集合として取得します
    approved_ids: Set[str] = set(state.get("approved_ids", []))
    # 差し戻しIDリストを集合として取得します
    rejected_ids: Set[str] = set(state.get("rejected_ids", []))
    # 優先Issue番号リストを取得します
    priority_order: List[int] = [int(x) for x in state.get("priority_order", [])]
    # 既存の再スタック要求一覧を取得します
    restack_requests: List[str] = [str(x) for x in state.get("restack_requests", []) if str(x).strip()]
    # 既存のスタック除外対象一覧を取得します
    drop_stack_targets: List[str] = [str(x) for x in state.get("drop_stack_targets", []) if str(x).strip()]
    # 既存の解消済みHC ID集合を取得します
    resolved_hc_ids: Set[str] = {str(x).strip() for x in state.get("resolved_hc_ids", []) if str(x).strip()}
    # 既に処理完了したスタック指示指紋の集合を取得します
    processed_keys: Set[str] = {str(x).strip() for x in state.get("processed_stack_directives", []) if str(x).strip()}
    # 未処理スタック指示キューを複製します
    pending_directives: List[Dict[str, str]] = [
        dict(x) for x in state.get("pending_stack_directives", []) if isinstance(x, dict)
    ]
    # キュー内の既存指紋集合を構築します
    pending_key_set: Set[str] = {str(x.get("directive_key") or "").strip() for x in pending_directives}

    # テンプレート例示のコードブロック（```...```）を解析対象から除外します
    no_fences = re.sub(r"```[\s\S]*?```", "", feedback_text)
    # 単一行および複数行のHTMLコメント（<!-- ... -->）を解析対象から除外します
    no_html_comments = re.sub(r"<!--[\s\S]*?-->", "", no_fences)
    # 閉じタグ欠落コメント行およびMarkdown引用説明行（>開始行）を除外した有効行を抽出します
    active_lines = [
        # コメント開始行と引用行以外の有効行のみを残します
        line
        for line in no_html_comments.splitlines()
        if not line.strip().startswith("<!--") and not line.lstrip().startswith(">")
    ]
    # 有効行を結合した上でインラインコードスパン（`...`）内の例示を除去します
    clean_text = re.sub(r"`[^`\r\n]*`", "", "\n".join(active_lines))
    # プレースホルダ書式（ASM-xxx / PBI-xxx / HC-xx-01 / #xx 等）を除外する正規表現を定義します
    placeholder_id_re = re.compile(r"^(?:[A-Za-z]+-[xXnN]{2,}(?:-\d+)?|#?[xX]{2,})$")
    # レポート単位の指紋プレフィックスを決定します（未指定時は本文ダイジェストを使用します）
    src_tag = (source_id or "").strip() or f"inline:{hashlib.sha256(clean_text.encode('utf-8')).hexdigest()[:12]}"
    # 種別ごとの同一テキスト内発生順カウンタを初期化します
    occ_counters: Dict[str, int] = {}

    # 未処理スタック指示を重複なくキューへ登録する内部補助処理です
    def _enqueue_stack_directive(kind: str, target: str) -> None:
        # 同一テキスト内での種別別出現連番を加算します
        occ_counters[kind] = occ_counters.get(kind, 0) + 1
        # レポート単位＋指示種別＋対象＋連番の指紋キーを生成します
        d_key = f"{src_tag}:{kind}:{target}:{occ_counters[kind]}"
        # 処理済みでも待機中でもない新規指示のみキューへ追加します
        if d_key not in processed_keys and d_key not in pending_key_set:
            # 指示エントリを追加します
            pending_directives.append(
                {
                    "directive_key": d_key,
                    "kind": kind,
                    "target": target,
                    "source_id": src_tag,
                }
            )
            # 待機集合へキーを記録します
            pending_key_set.add(d_key)

    # 1. [APPROVE: <ID>] ディレクティブを抽出します
    for match in re.finditer(r"\[APPROVE:\s*([A-Za-z0-9_,\s#-]+)\]", clean_text):
        # カンマ区切りの各IDを走査します
        for token in match.group(1).split(","):
            # 前後の空白を除去します
            item_id = token.strip()
            # 空文字列およびプレースホルダ表記は誤検出防止のためスキップします
            if not item_id or placeholder_id_re.match(item_id):
                # 次のトークンへ進みます
                continue
            # 承認集合へ追加します
            approved_ids.add(item_id)
            # 差し戻し集合から削除します
            rejected_ids.discard(item_id)
            # HC系IDの場合はスタック上のHUMAN-CHECK自動解消対象としても登録します
            if item_id.upper().startswith("HC-"):
                # 解消済みHC ID集合へ追加します
                resolved_hc_ids.add(item_id)
                # スタック指示キューへ追加します
                _enqueue_stack_directive("RESOLVE_HC", item_id)

    # 2. [REJECT: <ID>] ディレクティブを抽出します
    for match in re.finditer(r"\[REJECT:\s*([A-Za-z0-9_,\s#-]+)\]", clean_text):
        # カンマ区切りの各IDを走査します
        for token in match.group(1).split(","):
            # 前後の空白を除去します
            item_id = token.strip()
            # 空文字列およびプレースホルダ表記は誤検出防止のためスキップします
            if not item_id or placeholder_id_re.match(item_id):
                # 次のトークンへ進みます
                continue
            # 差し戻し集合へ追加します
            rejected_ids.add(item_id)
            # 承認集合から削除します
            approved_ids.discard(item_id)

    # 3. [PRIORITY: #22, #25] ディレクティブを抽出します
    for match in re.finditer(r"\[PRIORITY:\s*([0-9#,\s]+)\]", clean_text):
        # 新しい優先順位リストを初期化します
        new_order: List[int] = []
        # カンマ区切りの各トークンを走査します
        for token in match.group(1).split(","):
            # 数字部分を抽出します
            num_match = re.search(r"(\d+)", token)
            # 数字が存在すれば整数化してリストへ追加します
            if num_match:
                # Issue番号を整数に変換します
                issue_no = int(num_match.group(1))
                # 重複していなければ追加します
                if issue_no not in new_order:
                    # 優先リストへ追加します
                    new_order.append(issue_no)
        # 有効な優先指定があれば更新します
        if new_order:
            # 優先順序を上書きします
            priority_order = new_order

    # 4. [RESOLVE: <HC_ID>] ディレクティブを抽出します
    for match in re.finditer(r"\[RESOLVE:\s*([A-Za-z0-9_,\s#-]+)\]", clean_text):
        # カンマ区切りの各IDを走査します
        for token in match.group(1).split(","):
            # 前後の空白を除去します
            hc_tok = token.strip()
            # 空文字列およびプレースホルダ表記は誤検出防止のためスキップします
            if not hc_tok or placeholder_id_re.match(hc_tok):
                # 次のトークンへ進みます
                continue
            # 解消対象HC集合へ追加します
            resolved_hc_ids.add(hc_tok)
            # スタック指示キューへ追加します
            _enqueue_stack_directive("RESOLVE_HC", hc_tok)

    # 5. [DROP: <#xx / branch>] ディレクティブを抽出します
    for match in re.finditer(r"\[DROP:\s*([A-Za-z0-9_.,/\s#-]+)\]", clean_text):
        # カンマ区切りの各ターゲットを走査します
        for token in match.group(1).split(","):
            # 前後の空白を除去します
            drop_tok = token.strip()
            # 空文字列およびプレースホルダ表記は誤検出防止のためスキップします
            if not drop_tok or placeholder_id_re.match(drop_tok):
                # 次のトークンへ進みます
                continue
            # 未登録であればスタック除外対象一覧へ追加します
            if drop_tok not in drop_stack_targets:
                # 除外対象リストへ追加します
                drop_stack_targets.append(drop_tok)
            # スタック指示キューへ追加します
            _enqueue_stack_directive("DROP", drop_tok)

    # 6. [RESTACK] および [RESTACK: #xx] ディレクティブを抽出します
    for match in re.finditer(r"\[RESTACK(?::\s*([^\]]*))?\]", clean_text):
        # コロン以降の任意ターゲット文字列を取得します
        raw_arg = match.group(1)
        # 引数なし（[RESTACK]）の場合は全体再スタックとして登録します
        if raw_arg is None or not raw_arg.strip():
            # 全体再スタック要求を記録します
            if "ALL" not in restack_requests:
                # リストへ追加します
                restack_requests.append("ALL")
            # スタック指示キューへ追加します
            _enqueue_stack_directive("RESTACK", "ALL")
            # 次のマッチへ進みます
            continue
        # 引数ありの場合はカンマ区切りトークンからプレースホルダを除外します
        for token in raw_arg.split(","):
            # 前後の空白を除去します
            rst_tok = token.strip()
            # 空文字列およびプレースホルダ表記はスキップします
            if not rst_tok or placeholder_id_re.match(rst_tok):
                # 次のトークンへ進みます
                continue
            # 未登録であれば再スタック要求リストへ追加します
            if rst_tok not in restack_requests:
                # リストへ追加します
                restack_requests.append(rst_tok)
            # スタック指示キューへ追加します
            _enqueue_stack_directive("RESTACK", rst_tok)

    # 更新された承認済みIDリストをソートして格納します
    state["approved_ids"] = sorted(approved_ids)
    # 更新された差し戻しIDリストをソートして格納します
    state["rejected_ids"] = sorted(rejected_ids)
    # 更新された優先Issue番号リストを格納します
    state["priority_order"] = priority_order
    # 更新された再スタック要求リストを格納します
    state["restack_requests"] = restack_requests
    # 更新されたスタック除外対象リストを格納します
    state["drop_stack_targets"] = drop_stack_targets
    # 更新された解消済みHC IDリストをソートして格納します
    state["resolved_hc_ids"] = sorted(resolved_hc_ids)
    # 更新された未処理スタック指示キューを格納します
    state["pending_stack_directives"] = pending_directives
    # 処理済みスタック指示台帳をソート保持します
    state["processed_stack_directives"] = sorted(processed_keys)
    # HC系IDの承認・解消指示が含まれている場合は即時SSOT解消を適用します（conflict時は安全スキップ）
    if resolved_hc_ids:
        # トップレベルHCとスタックHCを同一ヘルパーで整合解消します
        resolve_human_checks_in_state(
            state=state,
            target_ids=resolved_hc_ids,
            resolution_note="Resolved immediately via maintainer feedback",
            now_jst=now_jst,
            raise_on_conflict=False,
        )
    # 承認・解消結果に基づき保留解除可能な escalated_issues を即時整合解除します
    reconcile_escalated_issues(state)
    # 更新後の状態辞書を返却します
    return state


# @spec FN-AUT-145 INT-AUT-145 validatePlainExplanationSection
# 5種対象ドキュメントの平易「解説」章・4項目・非空・未置換プレースホルダ・低水準実装詳細を検証する関数です
def validate_plain_explanation_section(
    content: str,
    doc_type: str,
    is_template: bool = False,
) -> List[str]:
    # 検出された違反メッセージ一覧を初期化します
    violations: List[str] = []
    # 文書種別の妥当性を確認します
    if doc_type not in EXPLANATION_DOC_HEADINGS:
        # 未対応種別エラーを追加して返却します
        violations.append(f"[ERR-VAL-006] 未対応の文書種別です: {doc_type}")
        # 違反一覧を返却します
        return violations

    # 対象文書種別に期待される解説章見出しを取得します
    expected_heading = EXPLANATION_DOC_HEADINGS[doc_type]
    # 本文を行単位へ分割します
    lines = content.splitlines()
    # 解説章見出しの開始行インデックスを初期化します
    sec_start_idx: Optional[int] = None
    # 行配列を走査して解説章見出しを探索します
    for idx, raw_line in enumerate(lines):
        # 期待見出しと一致するか判定します
        if raw_line.strip() == expected_heading:
            # 開始行インデックスを記録します
            sec_start_idx = idx
            # 最初の見出し位置で探索を終了します
            break

    # 解説章見出しが見つからない場合は即座に違反を記録して返却します
    if sec_start_idx is None:
        # 解説章欠落エラーを追加します
        violations.append(f"[EXP-SEC-MISSING] 必須の解説章見出し '{expected_heading}' が存在しません。")
        # 違反一覧を返却します
        return violations

    # 次の同レベル見出し（## ...）までの終了位置を探索します
    sec_end_idx = len(lines)
    # 開始行の次行から走査します
    for idx in range(sec_start_idx + 1, len(lines)):
        # レベル2以上の別章見出しを検出した場合
        if re.match(r"^##\s+", lines[idx].strip()):
            # 解説章領域の終端として記録します
            sec_end_idx = idx
            # 終端探索を終了します
            break

    # 解説章領域の行配列を切り出します
    section_lines = lines[sec_start_idx + 1 : sec_end_idx]
    # 解説章全体のQ-09（ホスト絶対パス・ハングル文字）を検査します
    for offset, raw_line in enumerate(section_lines, start=sec_start_idx + 2):
        # ホスト固有絶対パスが含まれるか判定します
        if HOST_PATH_PATTERN.search(raw_line):
            # 絶対パス混入違反を追加します
            violations.append(f"[Q-09-PATH] 解説章の {offset} 行目にホスト固有絶対パスが含まれています。")
        # ハングル文字が含まれるか判定します
        if HANGUL_PATTERN.search(raw_line):
            # ハングル混入違反を追加します
            violations.append(f"[Q-09-CHAR] 解説章の {offset} 行目に韓国語（ハングル文字）が混入しています。")

    # 各サブ見出し配下の行一覧を保持する辞書を初期化します
    sub_blocks: Dict[str, List[str]] = {}
    # 現在追跡中のサブ見出し名を初期化します
    current_sub: Optional[str] = None
    # 解説章内の行を走査して4項目を切り出します
    for raw_line in section_lines:
        # 前後空白を除去した行文字列を取得します
        stripped_line = raw_line.strip()
        # レベル3見出し行であるか判定します
        if stripped_line.startswith("### "):
            # 追跡対象サブ見出しを更新します
            current_sub = stripped_line
            # 当該サブ見出しの行リストを初期化します
            sub_blocks.setdefault(current_sub, [])
            # 次の行へ進みます
            continue
        # サブ見出し配下の行であれば収集します
        if current_sub is not None:
            # 行をリストへ追加します
            sub_blocks[current_sub].append(raw_line)

    # 必須4項目がすべて存在するか検査します
    for req_sub in REQUIRED_EXPLANATION_SUBHEADINGS:
        # サブ見出しが欠落している場合
        if req_sub not in sub_blocks:
            # 必須項目欠落違反を追加します
            violations.append(f"[EXP-ITEM-MISSING] 解説章に必須項目 '{req_sub}' が存在しません。")

    # ひな型検査モードの場合は構造・Q-09確認のみで終了します
    if is_template:
        # 違反一覧を返却します
        return violations

    # 実文書の場合は各必須項目の非空・プレースホルダ・平易度・禁止語を検査します
    for req_sub in REQUIRED_EXPLANATION_SUBHEADINGS:
        # 項目自体が欠落している場合はスキップします
        if req_sub not in sub_blocks:
            # 次の項目へ進みます
            continue
        # 項目配下の行配列を取得します
        item_lines = sub_blocks[req_sub]
        # フェンスドコードブロックの混入を検出します
        if any(ln.lstrip().startswith(("```", "~~~")) for ln in item_lines):
            # コードブロック混入を低水準実装詳細エラーとして記録します
            violations.append(f"[EXP-TOO-TECHNICAL] 解説項目 '{req_sub}' にコードブロックが含まれています。")
        # 項目行を結合して複数行HTMLコメントを除去します
        no_html_block = re.sub(r"<!--[\s\S]*?-->", "", "\n".join(item_lines))
        # 閉じタグ欠落コメント行およびガイド引用行を除外した有効行を抽出します
        effective_lines = [
            # 有効本文行のみを残します
            ln
            for ln in no_html_block.splitlines()
            if not ln.strip().startswith("<!--") and not ln.lstrip().startswith(">")
        ]
        # 有効本文を結合した文字列を作成します
        effective_text = "\n".join(effective_lines)
        # 未置換プレースホルダまたは未記入マーカーが残存しているか検査します
        if UNFILLED_PLACEHOLDER_PATTERN.search(effective_text):
            # 未置換プレースホルダ違反を追加します
            violations.append(f"[EXP-PLACEHOLDER] 解説項目 '{req_sub}' に未記入または未置換プレースホルダが残存しています。")
        # プレースホルダおよび箇条書き記号を除いた実質テキストを算出します
        cleaned_body = UNFILLED_PLACEHOLDER_PATTERN.sub("", effective_text)
        # 箇条書き記号と空白を除去した文字列長を確認します
        meaningful_chars = re.sub(r"(?:^|\n)\s*(?:[-*]|\d+\.)\s*", "", cleaned_body).strip()
        # 実質テキストが空であるか検査します
        if not meaningful_chars:
            # 空欄違反を追加します
            violations.append(f"[EXP-ITEM-EMPTY] 解説項目 '{req_sub}' の記述内容が空です。")
            # 空欄時は以降の内容検査をスキップします
            continue
        # 関数呼出記法（name(...)）が含まれているか検査します
        m_call = FUNC_CALL_PATTERN.search(effective_text)
        # 関数呼出記法を検出した場合
        if m_call:
            # 低水準実装詳細エラーを追加します
            violations.append(f"[EXP-TOO-TECHNICAL] 解説項目 '{req_sub}' に関数呼出記法 '{m_call.group(0)})' が含まれています。")
        # ソースコードパスまたはソースファイル拡張子が含まれているか検査します
        m_path = SOURCE_PATH_PATTERN.search(effective_text)
        # ソースコードパスを検出した場合
        if m_path:
            # 低水準実装詳細エラーを追加します
            violations.append(f"[EXP-TOO-TECHNICAL] 解説項目 '{req_sub}' にソースファイル記述 '{m_path.group(0)}' が含まれています。")
        # 低水準実装用語が含まれているか走査します
        for term in TECHNICAL_JARGON_TERMS:
            # 用語が本文中に含まれるか判定します
            if term in effective_text:
                # 低水準実装用語エラーを追加します
                violations.append(f"[EXP-TOO-TECHNICAL] 解説項目 '{req_sub}' に難解な実装用語 '{term}' が含まれています。")
        # インラインコードを除いた平文で禁止曖昧語を検査します
        plain_item_text = re.sub(r"`[^`]*`", "", effective_text)
        # 禁止曖昧語を走査します
        for word in sorted(FORBIDDEN_WORDS):
            # 禁止語が検出された場合
            if word in plain_item_text:
                # 禁止曖昧語エラーを追加します
                violations.append(f"[EXP-FORBIDDEN-WORD] 解説項目 '{req_sub}' に禁止曖昧語 '{word}' が含まれています。")

    # 検出した違反一覧を返却します
    return violations


# @spec FN-AUT-146 INT-AUT-146 validateDocumentFile
# 指定された5種ドキュメントファイルを読み込み、解説章およびQ-09基準を検証して結果辞書を返す関数です
def validate_document_file(
    file_path: Path,
    doc_type: str,
    is_template: bool = False,
) -> Dict[str, Any]:
    # 違反リストを初期化します
    violations: List[str] = []
    # 文書種別の妥当性を検証します
    if doc_type not in EXPLANATION_DOC_HEADINGS:
        # 未対応文書種別エラーを記録します
        violations.append(f"[ERR-VAL-006] 未対応の文書種別です: {doc_type}")
        # 失敗結果辞書を返却します
        return {
            # 文書種別です
            "doc_type": doc_type,
            # 対象ファイル名です
            "file": file_path.name,
            # 判定結果です
            "decision": "FAIL",
            # 違反一覧です
            "violations": violations,
        }
    # 対象ファイルが存在するか確認します
    if not file_path.is_file():
        # ファイル不在エラーを記録します
        violations.append(f"[ERR-NOT-002] 検査対象ファイルが存在しません: {file_path.name}")
        # 失敗結果辞書を返却します
        return {
            # 文書種別です
            "doc_type": doc_type,
            # 対象ファイル名です
            "file": file_path.name,
            # 判定結果です
            "decision": "FAIL",
            # 違反一覧です
            "violations": violations,
        }
    # ファイル全文をUTF-8で読み込みます
    content = file_path.read_text(encoding="utf-8")
    # 解説章および4項目の検証を実行します
    violations.extend(validate_plain_explanation_section(content, doc_type=doc_type, is_template=is_template))
    # 文書全体のQ-09（ホスト絶対パス・ハングル文字）検査を実行します
    for idx, raw_line in enumerate(content.splitlines(), start=1):
        # ホスト固有絶対パスが含まれる場合
        if HOST_PATH_PATTERN.search(raw_line):
            # 絶対パス違反を追加します
            violations.append(f"[Q-09-PATH] {idx}行目にホスト固有絶対パスが含まれています。")
        # ハングル文字が含まれる場合
        if HANGUL_PATTERN.search(raw_line):
            # ハングル混入違反を追加します
            violations.append(f"[Q-09-CHAR] {idx}行目に韓国語（ハングル文字）が混入しています。")
        # 実 Issue 完了コメントの場合は全章（## 2. 以降含む）で未置換 {{...}} プレースホルダを検査します
        if doc_type == "issue-comment" and not is_template:
            # 未置換の波括弧プレースホルダを検索します
            for m_unfilled in re.finditer(r"\{\{[A-Z0-9_]+\}\}", raw_line):
                # 未置換プレースホルダ残存違反を追加します
                violations.append(
                    f"[EXP-PLACEHOLDER] Issue完了コメントの {idx} 行目に未置換プレースホルダ '{m_unfilled.group(0)}' が残存しています。"
                )
    # 重複メッセージを出現順で除去します
    deduped = list(dict.fromkeys(violations))
    # 構造化された検証結果を返却します
    return {
        # 文書種別です
        "doc_type": doc_type,
        # 対象ファイル名です
        "file": file_path.name,
        # 違反0件ならPASS、1件以上ならFAILとします
        "decision": "PASS" if not deduped else "FAIL",
        # 違反一覧です
        "violations": deduped,
    }


# 独立レビュー確認根拠で単独使用（一言通過）を禁止する定型句の集合です
TRIVIAL_REVIEW_EVIDENCE_PHRASES: Set[str] = {
    # 問題なしの定型句です
    "問題なし",
    # 問題ありませんの定型句です
    "問題ありません",
    # 異常なしの定型句です
    "異常なし",
    # 異常ありませんの定型句です
    "異常ありません",
    # なしの定型句です
    "なし",
    # 特になしの定型句です
    "特になし",
    # OKの定型句です
    "ok",
    # LGTMの定型句です
    "lgtm",
    # PASSの定型句です
    "pass",
    # 確認済みの定型句です
    "確認済み",
    # 確認済の定型句です
    "確認済",
    # 妥当の定型句です
    "妥当",
    # 良好の定型句です
    "良好",
    # 該当なしの記号表記です
    "n/a",
    # naの表記です
    "na",
    # noneの表記です
    "none",
}


# @spec FN-AUT-148 INT-AUT-148 parseIndependentReviewOutput
# 独立AIレビュアーの出力から構造化JSONを抽出し、審査工程別の観点根拠表・4区分指摘を検証して判定結果を返す関数です
def parse_independent_review_output(raw_text: str, review_phase: str = "stage_a_to_b") -> Dict[str, Any]:
    # 審査工程ごとの必須観点ID集合を決定します（Stage A→B は1..6、Stage B 最終は1..7）
    required_pids: Set[int] = set(range(1, 8)) if review_phase == "stage_b_final" else set(range(1, 7))
    # 構文・根拠違反メッセージのリストを初期化します
    violations: List[str] = []
    # 生テキストを前後空白除去して取得します
    cleaned = (raw_text or "").strip()
    # 出力が空の場合はフェイルクローズで即座にREJECTを返却します
    if not cleaned:
        # 出力空違反を記録します
        violations.append("[ERR-VAL-008] 独立AIレビュアーの出力が空のためフェイルクローズでREJECTとします。")
        # REJECT結果辞書を返却します
        return {
            "decision": "REJECT",
            "checklist": [],
            "must_items": [],
            "human_check_items": [],
            "should_items": [],
            "nits_items": [],
            "violations": violations,
        }

    # 抽出対象のJSON文字列候補リストを初期化します
    json_candidates: List[str] = []
    # フェンスドJSONブロック（```json ... ```）をすべて抽出します
    fenced_blocks = re.findall(r"```(?:json)?\s*\r?\n([\s\S]*?)\r?\n```", cleaned, flags=re.IGNORECASE)
    # フェンスドブロックが見つかった場合は末尾を優先候補として追加します
    for blk in reversed(fenced_blocks):
        # 空白除去して候補リストへ追加します
        json_candidates.append(blk.strip())
    # 全文そのものも候補へ追加します
    json_candidates.append(cleaned)
    # 先頭 '{' から末尾 '}' までの部分文字列もフォールバック候補へ追加します
    first_brace = cleaned.find("{")
    # 末尾の閉じ波括弧位置を検索します
    last_brace = cleaned.rfind("}")
    # 有効な波括弧範囲が存在する場合は候補へ追加します
    if first_brace != -1 and last_brace > first_brace:
        # 切り出したJSON候補文字列を追加します
        json_candidates.append(cleaned[first_brace : last_brace + 1])

    # パース済み辞書を保持する変数を初期化します
    parsed_obj: Optional[Dict[str, Any]] = None
    # 候補を順番にJSONパースします
    for cand in json_candidates:
        # JSONパースを試行します
        try:
            # パース結果を取得します
            loaded = json.loads(cand)
            # 辞書型が得られた場合のみ採用してループを抜けます
            if isinstance(loaded, dict):
                # 解析済み辞書を設定します
                parsed_obj = loaded
                # ループを終了します
                break
        except Exception:
            # 次の候補を試行します
            continue

    # 有効なJSON辞書が得られなかった場合はフェイルクローズでREJECTを返却します
    if parsed_obj is None:
        # JSON解析失敗違反を記録します
        violations.append("[ERR-VAL-008] 独立AIレビュアーの出力から有効なJSONオブジェクトを解析できませんでした。")
        # REJECT結果辞書を返却します
        return {
            "decision": "REJECT",
            "checklist": [],
            "must_items": [],
            "human_check_items": [],
            "should_items": [],
            "nits_items": [],
            "violations": violations,
        }

    # 必須トップレベルキー（checklist, must_items, human_check_items, should_items, nits_items）の存在と型を検査します
    raw_decision = str(parsed_obj.get("decision", "")).strip().upper()
    # 判定値が許可値（PASS / REJECT / ESCALATE）以外の場合は違反を記録します
    if raw_decision not in ("PASS", "REJECT", "ESCALATE"):
        # 判定値不正違反を記録します
        violations.append(f"[ERR-VAL-008] decision が不正値です: '{raw_decision or '未定義'}'")

    # 4区分配列キーがすべてlist型で定義されているか検査します
    for list_key in ("checklist", "must_items", "human_check_items", "should_items", "nits_items"):
        # キー欠落または非list型の場合は違反を記録します
        if list_key not in parsed_obj or not isinstance(parsed_obj.get(list_key), list):
            # リストキー欠落違反を記録します
            violations.append(f"[ERR-VAL-008] 必須フィールド '{list_key}' が欠落しているか配列ではありません。")

    # 各配列を安全に取り出します
    checklist_raw = parsed_obj.get("checklist") if isinstance(parsed_obj.get("checklist"), list) else []
    # MUST指摘配列を取り出して型検査・正規化します（文字列要素もタイトル辞書へ変換し欠落を防ぎます）
    must_items: List[Dict[str, Any]] = []
    # MUST生配列を走査します
    for m_idx, m_raw in enumerate(parsed_obj.get("must_items") if isinstance(parsed_obj.get("must_items"), list) else [], start=1):
        # 辞書形式かつ非空の場合
        if isinstance(m_raw, dict) and any(str(v).strip() for v in m_raw.values()):
            # 辞書をそのまま格納します
            must_items.append(dict(m_raw))
        # 非空文字列の場合
        elif isinstance(m_raw, str) and m_raw.strip():
            # タイトルと理由を持つ辞書へ正規化します
            must_items.append({"title": m_raw.strip(), "reason": m_raw.strip()})
        else:
            # 空要素または不正型の場合は違反を記録します
            violations.append(f"[ERR-VAL-008] must_items[{m_idx}] が空または不正形式です。")
    # HUMAN-CHECK項目配列を取り出して辞書型を検査します
    human_check_items: List[Dict[str, Any]] = []
    # HUMAN-CHECK生配列を走査します
    for h_raw_idx, h_raw in enumerate(parsed_obj.get("human_check_items") if isinstance(parsed_obj.get("human_check_items"), list) else [], start=1):
        # 辞書型の場合は格納します
        if isinstance(h_raw, dict):
            # 辞書コピーを追加します
            human_check_items.append(dict(h_raw))
        else:
            # 非辞書要素の場合は違反を記録します
            violations.append(f"[ERR-VAL-008] human_check_items[{h_raw_idx}] が辞書形式ではありません。")
    # SHOULD項目配列を取り出して辞書型を検査します
    should_items: List[Dict[str, Any]] = []
    # SHOULD生配列を走査します
    for s_raw_idx, s_raw in enumerate(parsed_obj.get("should_items") if isinstance(parsed_obj.get("should_items"), list) else [], start=1):
        # 辞書型の場合は格納します
        if isinstance(s_raw, dict):
            # 辞書コピーを追加します
            should_items.append(dict(s_raw))
        else:
            # 非辞書要素の場合は後続アクション欠落として違反を記録します
            violations.append(f"[ERR-VAL-008] should_items[{s_raw_idx}] が辞書形式ではありません（後続アクション必須）。")
    # NITS項目配列を取り出して正規化します
    nits_items: List[Dict[str, Any]] = []
    # NITS生配列を走査します
    for n_raw in parsed_obj.get("nits_items") if isinstance(parsed_obj.get("nits_items"), list) else []:
        # 辞書型の場合はそのまま追加します
        if isinstance(n_raw, dict):
            # 辞書コピーを追加します
            nits_items.append(dict(n_raw))
        # 非空文字列の場合はタイトル辞書へ変換します
        elif isinstance(n_raw, str) and n_raw.strip():
            # 正規化辞書を追加します
            nits_items.append({"title": n_raw.strip()})

    # 必須6観点（perspective_id: 1..6）の網羅性と確認根拠の一言通過禁止を検査します
    seen_perspectives: Set[int] = set()
    # 正規化済みチェックリスト配列を初期化します
    normalized_checklist: List[Dict[str, Any]] = []
    # チェックリスト要素を順番に検証します
    for idx, entry in enumerate(checklist_raw, start=1):
        # 要素が辞書型でない場合は違反を記録します
        if not isinstance(entry, dict):
            # 要素型不正違反を記録します
            violations.append(f"[ERR-VAL-008] checklist[{idx}] が辞書形式ではありません。")
            # 次の要素へ進みます
            continue
        # 観点IDを整数へ変換します
        try:
            # perspective_id を整数化します
            pid = int(entry.get("perspective_id", 0))
        except Exception:
            # 変換失敗時は0を設定します
            pid = 0
        # 観点IDが審査工程の必須観点範囲外の場合は違反を記録します
        if pid not in required_pids:
            # 観点ID範囲外違反を記録します
            violations.append(
                f"[ERR-VAL-008] checklist[{idx}] の perspective_id が1〜{max(required_pids)}の範囲外です: {entry.get('perspective_id')}"
            )
        else:
            # 確認済み観点ID集合へ追加します
            seen_perspectives.add(pid)
        # 判定値を正規化します
        judgment = str(entry.get("judgment", "")).strip().upper()
        # 許可された判定値以外の場合は違反を記録します
        if judgment not in ("PASS", "MUST", "HUMAN-CHECK", "SHOULD"):
            # 観点判定不正違反を記録します
            violations.append(f"[ERR-VAL-008] 観点 {pid or idx} の judgment が不正です: '{judgment or '未定義'}'")
        # 確認根拠文字列を取得します
        evidence = str(entry.get("evidence", "")).strip()
        # 確認根拠が空の場合
        if not evidence:
            # 根拠空欄違反を記録します
            violations.append(f"[ERR-VAL-008] 観点 {pid or idx} の確認根拠（evidence）が空です（一言通過禁止）。")
        else:
            # 句読点や空白・括弧・記号を取り除いて定型句のみの通過を判定します
            stripped_ev = re.sub(r"[\s。、.,!！?？()（）\[\]`'\-]+", "", evidence.lower())
            # 定型句のみに該当するか、またはファイル・箇所参照なく極端に短い場合
            has_ref_marker = bool(re.search(r"(?:[/.:#]|L\d+|PBI-|AC-|REQ-|MOD-|FN-|EXT-|ERR-)", evidence))
            # 定型句一致または参照情報欠落の短文かを判定します
            if stripped_ev in TRIVIAL_REVIEW_EVIDENCE_PHRASES or (len(stripped_ev) < 6 and not has_ref_marker):
                # 一言通過禁止違反を記録します
                violations.append(
                    f"[ERR-VAL-008] 観点 {pid or idx} の確認根拠が定型句のみ（'{evidence}'）であり、参照ファイル・箇所根拠が欠落しています。"
                )
        # 正規化済みエントリを格納します
        normalized_checklist.append(
            {
                "perspective_id": pid,
                "perspective_name": str(entry.get("perspective_name", "")).strip(),
                "evidence": evidence,
                "judgment": judgment,
            }
        )

    # 必須観点のうち不足している観点IDを算出します
    missing_pids = sorted(required_pids - seen_perspectives)
    # 欠落観点がある場合は違反を記録します
    if missing_pids:
        # 審査工程ラベルを決定します
        phase_label = "Stage B 最終" if review_phase == "stage_b_final" else "Stage A→B"
        # 観点不足違反を記録します
        violations.append(
            f"[ERR-VAL-008] {phase_label} 必須{len(required_pids)}観点のうち未記入の観点があります: {missing_pids}"
        )

    # HUMAN-CHECK 項目の必須4点セット（topic, options, recommendation, impact_if_undecided）を検査します
    for h_idx, h_item in enumerate(human_check_items, start=1):
        # 論点（topic）の非空を確認します
        h_topic = str(h_item.get("topic", "")).strip()
        # 選択肢（options）が非空リストまたは非空文字列であることを確認します
        raw_opts = h_item.get("options")
        # 選択肢文字列リストへ正規化します
        norm_opts = [str(o).strip() for o in raw_opts if str(o).strip()] if isinstance(raw_opts, list) else ([str(raw_opts).strip()] if raw_opts and str(raw_opts).strip() else [])
        # AI推奨案と理由（recommendation）の非空を確認します
        h_rec = str(h_item.get("recommendation", "")).strip()
        # 未決定時の影響（impact_if_undecided）の非空を確認します
        h_imp = str(h_item.get("impact_if_undecided", "")).strip()
        # 4点セットのいずれかが欠落している場合は違反を記録します
        if not (h_topic and norm_opts and h_rec and h_imp):
            # 4点セット欠落違反を記録します
            violations.append(
                f"[ERR-VAL-008] human_check_items[{h_idx}] に必須4点セット（topic / options / recommendation / impact_if_undecided）のいずれかが欠落しています。"
            )

    # SHOULD 項目の後続アクション（今回対応 / バックログ切り出し）非空を検査します
    for s_idx, s_item in enumerate(should_items, start=1):
        # actionフィールドを取得します
        s_action = str(s_item.get("action", "")).strip()
        # actionが空の場合は放置禁止違反を記録します
        if not s_action:
            # SHOULDアクション欠落違反を記録します
            violations.append(f"[ERR-VAL-008] should_items[{s_idx}] に後続アクション（今回対応 / バックログ切り出し）が指定されていません。")

    # ESCALATE判定なのにHUMAN-CHECK項目が空の場合は不整合違反を記録します
    if raw_decision == "ESCALATE" and not human_check_items:
        # ESCALATE根拠欠落違反を記録します
        violations.append("[ERR-VAL-008] decision='ESCALATE' ですが human_check_items が空です。")

    # 総合ゲート判定を決定します（違反ありまたはMUST1件以上またはREJECT指定はすべてREJECT）
    if violations or must_items or raw_decision == "REJECT":
        # 最終判定をREJECTとします
        final_decision = "REJECT"
    # HUMAN-CHECKが1件以上存在する場合はESCALATEとします
    elif human_check_items or raw_decision == "ESCALATE":
        # 最終判定をESCALATEとします
        final_decision = "ESCALATE"
    else:
        # 全観点根拠付きでPASSとします
        final_decision = "PASS"

    # 構造化された独立レビュー解析結果を返却します
    return {
        "decision": final_decision,
        "checklist": normalized_checklist,
        "must_items": must_items,
        "human_check_items": human_check_items,
        "should_items": should_items,
        "nits_items": nits_items,
        "violations": violations,
    }


# @spec FN-AUT-149 INT-AUT-149 registerHumanCheckItems
# 独立レビュー結果（Stage A→B／Stage B 最終の共通）の HUMAN-CHECK 4点セットを状態辞書へ重複なく登録する関数です
def register_human_check_items(
    curr_state: Dict[str, Any],
    parsed_review: Dict[str, Any],
    issue_number: int,
    pbi_id: str,
) -> List[str]:
    # 状態辞書に human_check_items リストが存在しない場合は初期化します
    if not isinstance(curr_state.get("human_check_items"), list):
        # 空リストを初期設定します
        curr_state["human_check_items"] = []
    # 既存のHUMAN-CHECK管理ID集合を抽出します
    existing_hc_ids = {
        str(x.get("id", ""))
        for x in curr_state["human_check_items"]
        if isinstance(x, dict)
    }
    # 今回登録した項目の要約リストを初期化します
    esc_msgs: List[str] = []
    # 解析済みHUMAN-CHECK項目を1件ずつ走査して登録します
    for hc_seq, hc_raw in enumerate(parsed_review.get("human_check_items", []), start=1):
        # 辞書形式でない不正要素は安全のためスキップします
        if not isinstance(hc_raw, dict):
            # 次の項目へ進みます
            continue
        # 生の管理ID文字列を取得します
        raw_hc_id = str(hc_raw.get("id", "")).strip()
        # HC-接頭辞を持つ場合はそのまま採用し、無い場合は標準採番を適用します
        hc_id = raw_hc_id if raw_hc_id.startswith("HC-") else f"HC-{issue_number}-{hc_seq:02d}"
        # 論点文字列を整形します
        topic_text = str(hc_raw.get("topic", "")).strip()
        # 既存IDと重複しない場合のみ状態辞書へ新規登録します
        if hc_id not in existing_hc_ids:
            # 選択肢フィールドをリスト形式へ正規化します
            raw_opts = hc_raw.get("options")
            # リストの場合は文字列配列化、非リストの場合は単一要素配列とします
            norm_opts = (
                [str(o) for o in raw_opts]
                if isinstance(raw_opts, list)
                else [str(raw_opts or "").strip()]
            )
            # 構造化HUMAN-CHECKレコードを状態辞書へ追記します
            curr_state["human_check_items"].append(
                {
                    "id": hc_id,
                    "issue_number": issue_number,
                    "pbi_id": pbi_id,
                    "topic": topic_text,
                    "options": norm_opts,
                    "recommendation": str(hc_raw.get("recommendation", "")).strip(),
                    "impact_if_undecided": str(hc_raw.get("impact_if_undecided", "")).strip(),
                    "status": "pending",
                }
            )
            # 重複防止集合へ登録済みIDを追加します
            existing_hc_ids.add(hc_id)
        # 呼び出し元向け要約文字列を追加します
        esc_msgs.append(f"{hc_id}: {topic_text}")
    # 登録済み要約文字列リストを返却します
    return esc_msgs


# @spec FN-AUT-150 INT-AUT-150 evaluateIndependentReviewResult
# 独立レビューワーカー実行結果を審査工程別の共通ロジックで PASS/REJECT/ESCALATE ゲート判定辞書へ変換する関数です
def evaluate_independent_review_result(
    review_res: Dict[str, Any],
    review_phase: str,
    curr_state: Dict[str, Any],
    issue_number: int,
    pbi_id: str,
    drafter_role: str,
    reviewer_role: str,
) -> Dict[str, Any]:
    # 審査工程に応じたラベル名を取得します
    stage_label = "stage_b_review" if review_phase == "stage_b_final" else "review_ai"
    # ワーカーの終了コードを取得します
    rc = int(review_res.get("returncode", 0) or 0)
    # 非ゼロ終了コード時は ERR-VAL-008 の REJECT として扱います
    if rc != 0:
        # 異常終了詳細文字列を抽出します
        detail = str(review_res.get("stderr") or review_res.get("stdout") or "").strip()
        # 非ゼロ終了違反メッセージを構築します
        ai_err_msg = f"[ERR-VAL-008] 独立AIレビュー（{stage_label}）が非ゼロ終了しました (returncode={rc}): {detail}".strip()
        # REJECT判定辞書を返却します
        return {
            "pbi_id": pbi_id,
            "drafter_agent_id": drafter_role,
            "reviewer_agent_id": reviewer_role,
            "decision": "REJECT",
            "violations": [ai_err_msg],
            "escalations": [],
        }

    # 標準出力から構造化レビューJSONを審査工程に合わせて厳格解析します
    parsed_ai = parse_independent_review_output(
        str(review_res.get("stdout", "") or ""),
        review_phase=review_phase,
    )
    # 解析失敗または MUST 指摘存在により REJECT の場合
    if parsed_ai["decision"] == "REJECT":
        # 構文違反と MUST 指摘メッセージを結合します
        ai_violations = list(parsed_ai.get("violations", [])) + [
            f"[MUST] {m.get('id', 'MUST')}: {m.get('title', '')} ({m.get('reason', '')})"
            for m in parsed_ai.get("must_items", [])
        ]
        # REJECT判定辞書を返却します
        return {
            "pbi_id": pbi_id,
            "drafter_agent_id": drafter_role,
            "reviewer_agent_id": reviewer_role,
            "decision": "REJECT",
            "violations": ai_violations or [f"[ERR-VAL-008] 独立AIレビュー（{stage_label}）がREJECTを返却しました。"],
            "escalations": [],
            "independent_review": parsed_ai,
        }

    # HUMAN-CHECK 項目が存在し ESCALATE の場合
    if parsed_ai["decision"] == "ESCALATE":
        # 共通登録関数で human_check_items へ重複なく追記します
        esc_msgs = register_human_check_items(
            curr_state=curr_state,
            parsed_review=parsed_ai,
            issue_number=issue_number,
            pbi_id=pbi_id,
        )
        # ESCALATE判定辞書を返却します
        return {
            "pbi_id": pbi_id,
            "drafter_agent_id": drafter_role,
            "reviewer_agent_id": reviewer_role,
            "decision": "ESCALATE",
            "violations": [],
            "escalations": esc_msgs,
            "independent_review": parsed_ai,
        }

    # 全必須観点に具体根拠がある PASS 判定辞書を返却します
    return {
        "pbi_id": pbi_id,
        "drafter_agent_id": drafter_role,
        "reviewer_agent_id": reviewer_role,
        "decision": "PASS",
        "violations": [],
        "escalations": [],
        "independent_review": parsed_ai,
    }


# @spec FN-AUT-151 INT-AUT-151 buildIndependentReviewPrompt
# 独立レビュー用ワーカーコマンドに埋め込む Q-09 準拠（外部由来 issue_title 非含有）プロンプト文を審査工程別に生成する関数です
def build_independent_review_prompt(review_phase: str) -> str:
    # Stage A→B 6観点レビュープロンプトを返却します（既存 review_ai 互換）
    if review_phase == "stage_a_to_b":
        # Q-09安全プレースホルダのみで構成した Stage A→B 審査指示文を返却します
        return (
            "独立審査ロール {reviewer_role} として {pbi_path} (Issue #{issue_number} / {pbi_id}) を "
            "docs/templates/tpl_94_independent_review.md の Stage A->B 6観点チェックリストと4区分基準"
            "（MUST/HUMAN-CHECK/SHOULD/NITS）で精査し、第4章契約のJSONブロックのみを標準出力へ出力せよ"
        )
    # Stage B 最終7観点レビュープロンプトを返却します
    if review_phase == "stage_b_final":
        # Q-09安全プレースホルダのみで構成した Stage B 最終審査指示文を返却します
        return (
            "独立審査ロール {reviewer_role} として {pbi_path} (Issue #{issue_number} / {pbi_id}) を "
            "docs/templates/tpl_94_independent_review.md の Stage B 最終レビュー7観点チェックリストと4区分基準"
            "（MUST/HUMAN-CHECK/SHOULD/NITS）で精査し、review_phase=stage_b_final 用の第4章契約JSONブロック"
            "（perspective_id 1..7）のみを標準出力へ出力せよ"
        )
    # 未知の審査工程が指定された場合は ERR-VAL-006 エラーを送出します
    raise ValueError(f"[ERR-VAL-006] 未定義の review_phase が指定されました: {review_phase}")


# @spec FN-AUT-014 INT-AUT-008 verifyGithubIdentityGate
# 事前アカウント検証ゲート（Pre-Execution Identity Gate）を検証する関数です
def verify_github_identity_gate(
    actual_login: str,
    actual_id: Optional[int] = None,
    expected_login: Optional[str] = None,
    expected_id: Optional[int] = None,
) -> Tuple[bool, str]:
    # 期待されるログイン名を環境変数または既定値（N-Y-Public）から決定します
    target_login = expected_login or os.environ.get("EXPECTED_GITHUB_LOGIN") or "N-Y-Public"
    # 期待されるアカウントIDを環境変数または既定値（330902043）から決定します
    env_id = os.environ.get("EXPECTED_GITHUB_ID")
    # 期待IDの整数値を算出します
    target_id = expected_id if expected_id is not None else (int(env_id) if env_id else (330902043 if target_login == "N-Y-Public" else None))

    # 実際のログイン名が未指定または期待値と不一致の場合
    if not actual_login or actual_login != target_login:
        # 不一致エラーメッセージを返します
        return False, f"[IDENTITY-GATE-ABORT] GitHubアカウント不一致: 期待={target_login}, 実際={actual_login or '未認証'}"
    # 期待IDが定義されており、実際のIDと不一致の場合
    if target_id is not None and actual_id is not None and int(actual_id) != int(target_id):
        # ID不一致エラーメッセージを返します
        return False, f"[IDENTITY-GATE-ABORT] GitHub ID不一致: 期待={target_id}, 実際={actual_id}"
    # 検証成功メッセージを返します
    return True, f"[IDENTITY-GATE-PASS] 認証アカウント確認完了: {actual_login}"


# @spec FN-AUT-015 INT-AUT-009 autonomousDevLoopMain
# CLIエントリポイント関数です
def main(argv: Optional[List[str]] = None) -> int:
    # コマンドライン引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="24H365D自律開発マルチエージェント統制オーケストレーター")
    # サブコマンド定義を追加します
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. select-issue サブコマンドを定義します
    p_select = subparsers.add_parser("select-issue", help="未対応Issueから最優先タスクを選定します")
    # Issue一覧JSONファイルのパス引数を追加します
    p_select.add_argument("--issues-json", type=Path, required=True, help="Issue配列を含むJSONファイル")
    # 状態JSONファイルのパス引数を追加します
    p_select.add_argument("--state-json", type=Path, default=None, help="自律開発状態JSONファイル")

    # 2. review-gate サブコマンドを定義します
    p_gate = subparsers.add_parser("review-gate", help="Stage A→B 独立エージェント移行ゲート審査を実行します")
    # 審査対象PBIファイルパス引数を追加します
    p_gate.add_argument("--pbi", type=Path, required=True, help="審査対象のPBIファイルパス")
    # 起票エージェントID引数を追加します
    p_gate.add_argument("--drafter", type=str, required=True, help="Stage Aを実行した起票エージェントID")
    # 審査エージェントID引数を追加します
    p_gate.add_argument("--reviewer", type=str, required=True, help="Stage A→Bを審査する独立レビュアーエージェントID")

    # 3. apply-feedback サブコマンドを定義します
    p_fb = subparsers.add_parser("apply-feedback", help="日報のメンテナー指示コメントを解析して状態へ反映します")
    # 日報またはフィードバックファイルのパス引数を追加します
    p_fb.add_argument("--report", type=Path, required=True, help="日報Markdownファイルパス")
    # 状態保存先JSONファイルのパス引数を追加します
    p_fb.add_argument("--state-json", type=Path, default=None, help="更新対象の状態JSONファイルパス")

    # 4. run-daemon サブコマンドを定義します
    p_daemon = subparsers.add_parser("run-daemon", help="常駐Pythonオーケストレーターデーモンを起動します")
    # リポジトリルートパス引数を追加します
    p_daemon.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # Issue一覧JSONファイルパス引数を追加します（省略時はGitHub APIから自動取得）
    p_daemon.add_argument(
        "--issues-json",
        type=Path,
        default=None,
        help="ローカルIssue配列JSONファイルパス（省略時はGitHub Open Issueを自動監視・取得）",
    )
    # 監視対象のGitHubリポジトリ引数を追加します
    p_daemon.add_argument("--github-repo", type=str, default=None, help="監視対象のGitHubリポジトリ（例: N-Y-Public/marp-slide-mcp）")
    # GitHub API自動取得を無効化するフラグ引数を追加します
    p_daemon.add_argument("--no-github-fetch", action="store_true", help="GitHub REST APIからのIssue自動取得を無効化します")
    # 1度に並行して取り組む最大Issue数引数を追加します（未指定時は設定ファイル正本参照）
    p_daemon.add_argument("--max-concurrent-issues", type=int, default=None, help="1度に並行して取り組む最大Issue数（省略時は設定ファイル参照）")
    # 使用するCLIエージェントプロバイダ名引数を追加します
    p_daemon.add_argument(
        "--agent-provider",
        type=str,
        default=None,
        help="使用するCLIエージェントプロバイダ名（antigravity | claude-code | github-copilot | local-llm | custom）",
    )
    # 使用するAIモデル名引数を追加します
    p_daemon.add_argument(
        "--model-name",
        type=str,
        default=None,
        help="選択されたプロバイダで使用するAIモデル識別子（省略時はプロバイダ既定）",
    )
    # 使用する思考レベル引数を追加します
    p_daemon.add_argument(
        "--thinking-level",
        type=str,
        default=None,
        help="推論思考レベル（default | low | medium | high | xhigh | max）",
    )
    # オフライン検証・テスト用のシミュレーションワーカー許可フラグを追加します
    p_daemon.add_argument(
        "--simulate-workers",
        action="store_true",
        help="外部CLIエージェントを呼ばず内蔵シミュレーションワーカーを実行します（オフライン検証・テスト用）",
    )
    # 状態保存先JSONファイルパス引数を追加します
    p_daemon.add_argument("--state-json", type=Path, default=None, help="デーモン状態保存先JSONファイルパス")
    # 最大反復回数引数を追加します
    p_daemon.add_argument("--max-iterations", type=int, default=None, help="最大サイクル反復回数")
    # 1サイクル実行フラグを追加します
    p_daemon.add_argument("--once", action="store_true", help="1サイクルのみ実行して終了します")
    # ポーリング間隔秒数引数を追加します（未指定時は設定ファイル正本参照）
    p_daemon.add_argument("--poll-interval", type=float, default=None, help="サイクル間の待機秒数（省略時は設定ファイル参照）")
    # 起票ロールID引数を追加します
    p_daemon.add_argument("--drafter", type=str, default="ROLE-PM", help="Stage A起票エージェントロールID")
    # 審査ロールID引数を追加します
    p_daemon.add_argument("--reviewer", type=str, default="ROLE-ARCH", help="Stage A→B独立審査エージェントロールID")
    # ブランチ戦略上書き引数を追加します（未指定時は設定ファイル正本参照）
    p_daemon.add_argument("--branch-strategy", type=str, default=None, help="ブランチ戦略の上書き指定（省略時は設定ファイル参照）")
    # 空スタック開始時のorigin/main自動同期を無効化するフラグを追加します
    p_daemon.add_argument(
        "--no-sync-origin-main",
        action="store_true",
        help="空スタック時の origin/main 自動同期（git fetch + fast-forward）を無効化します",
    )
    # 進捗ログ出力を抑制するフラグを追加します
    p_daemon.add_argument("--quiet", action="store_true", help="リアルタイム進捗ログ出力を抑制します")
    # 工程分割実行モード指定引数を追加します（既定: split、退避: legacy_single）
    p_daemon.add_argument(
        "--stage-execution-mode",
        type=str,
        choices=["split", "legacy_single"],
        default=None,
        help="Stage Bの実行方式（split: 工程分割リレー既定 / legacy_single: 単一ワーカー退避）",
    )
    # 24H365D実行時にStage A後の人間PBI承認待ちゲートを有効化するフラグ引数を追加します
    p_daemon.add_argument(
        "--require-human-pbi-approval",
        action="store_true",
        default=None,
        help="A-Review合格後に[APPROVE: PBI-xxx]指示受領まで待機するゲートを有効化します",
    )

    # 5. serve-gui サブコマンド（EXT-CLI-006）を定義します
    p_gui = subparsers.add_parser("serve-gui", help="24H365D運用監視Web GUIダッシュボードサーバーを起動します")
    # リポジトリルートパス引数を追加します
    p_gui.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # バインドホストアドレス引数を追加します（未指定時はautonomous_config.jsonのgui_server.host正本参照）
    p_gui.add_argument("--host", type=str, default=None, help="リッスンホストアドレス (省略時は設定ファイル gui_server.host 参照)")
    # バインドポート番号引数を追加します（未指定時はautonomous_config.jsonのgui_server.port正本参照）
    p_gui.add_argument("--port", type=int, default=None, help="リッスンポート番号 (省略時は設定ファイル gui_server.port 参照)")
    # 状態JSONファイルパス引数を追加します
    p_gui.add_argument("--state-json", type=Path, default=None, help="デーモン状態JSONファイルパス")
    # GitHub API自動取得を無効化するフラグ引数を追加します
    p_gui.add_argument("--no-github-fetch", action="store_true", help="GitHub REST APIからのIssue・PR自動取得を無効化します")

    # 6. validate-doc サブコマンド（5種ドキュメント平易解説章検査）を定義します
    p_vdoc = subparsers.add_parser("validate-doc", help="5種ドキュメント（PBI/PR/Issue完了コメント/日報/週報）の平易解説章を検証します")
    # 検証対象の文書種別引数を追加します
    p_vdoc.add_argument(
        "--doc-type",
        choices=sorted(EXPLANATION_DOC_HEADINGS.keys()),
        required=True,
        help="対象ドキュメント種別 (pbi | pr | issue-comment | daily-report | weekly-report)",
    )
    # 検証対象ファイルパス引数を追加します
    p_vdoc.add_argument("--file", type=Path, required=True, help="検証対象のMarkdownファイルパス")
    # ひな型検査モードフラグ引数を追加します
    p_vdoc.add_argument("--template", action="store_true", help="ひな型（テンプレート）として構造のみ検査します")

    # 7. publish-stack サブコマンド（オーナー専用最下層スタックローカルSquash公開）を定義します
    p_pub = subparsers.add_parser("publish-stack", help="リポジトリオーナー専用で最下層スタックをローカルSquashマージしmainへ公開します")
    # リポジトリルートパス引数を追加します
    p_pub.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # 状態JSONファイルパス引数を追加します
    p_pub.add_argument("--state-json", type=Path, default=None, help="デーモン状態JSONファイルパス")
    # 公開前のorigin/main同期を無効化するフラグを追加します
    p_pub.add_argument("--no-sync-origin-main", action="store_true", help="公開前の origin/main fast-forward 同期を無効化します")

    # 8. restack-stack サブコマンド（上位スタック連鎖リベース）を定義します
    p_rst = subparsers.add_parser("restack-stack", help="残存する上位スタックブランチを新しい基準ブランチへ順次リベース追従します")
    # リポジトリルートパス引数を追加します
    p_rst.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # 状態JSONファイルパス引数を追加します
    p_rst.add_argument("--state-json", type=Path, default=None, help="デーモン状態JSONファイルパス")
    # 新しい親基準ブランチ名引数を追加します
    p_rst.add_argument("--base-branch", type=str, default="main", help="先頭ブランチの新しい基準親ブランチ名 (既定: main)")
    # 旧親基準SHA引数を追加します
    p_rst.add_argument("--old-base-sha", type=str, default="", help="リベース前の旧親コミットSHA (任意)")

    # 9. drop-stack-branch サブコマンド（途中ブランチ破棄・再スタック）を定義します
    p_drp = subparsers.add_parser("drop-stack-branch", help="指定スタックブランチを除外隔離（または削除）して後続ブランチを再スタックします")
    # リポジトリルートパス引数を追加します
    p_drp.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # 状態JSONファイルパス引数を追加します
    p_drp.add_argument("--state-json", type=Path, default=None, help="デーモン状態JSONファイルパス")
    # 対象Issue番号引数を追加します
    p_drp.add_argument("--issue", type=int, default=None, help="除外対象のIssue番号")
    # 対象ブランチ名引数を追加します
    p_drp.add_argument("--branch", type=str, default=None, help="除外対象のローカルブランチ名")
    # ローカルブランチを削除するオプションを追加します
    p_drp.add_argument("--delete-branch", action="store_true", help="除外したローカルブランチを git branch -D で削除します")
    # 隔離理由メモ引数を追加します
    p_drp.add_argument("--reason", type=str, default="Dropped by maintainer", help="隔離記録へ残す理由文字列")

    # 10. resolve-stack-review サブコマンド（needs_review状態分離解消）を定義します
    p_res = subparsers.add_parser("resolve-stack-review", help="needs_review エントリのHUMAN-CHECKを解消済み履歴へ分離し公開可能状態へ遷移させます")
    # リポジトリルートパス引数を追加します
    p_res.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="リポジトリルートパス")
    # 状態JSONファイルパス引数を追加します
    p_res.add_argument("--state-json", type=Path, default=None, help="デーモン状態JSONファイルパス")
    # 対象Issue番号引数を追加します
    p_res.add_argument("--issue", type=int, default=None, help="解消対象のIssue番号")
    # 対象ブランチ名引数を追加します
    p_res.add_argument("--branch", type=str, default=None, help="解消対象のローカルブランチ名")
    # 解消メモ引数を追加します
    p_res.add_argument("--note", type=str, default="Reviewed and resolved by maintainer", help="解消履歴へ記録する確認メモ")

    # 引数を解析します
    args = parser.parse_args(argv)

    # select-issue コマンドの処理です
    if args.command == "select-issue":
        # Issue JSONを読み込みます
        issues_data = json.loads(args.issues_json.read_text(encoding="utf-8"))
        # 状態JSONが存在すれば読み込みます
        state_data = json.loads(args.state_json.read_text(encoding="utf-8")) if (args.state_json and args.state_json.is_file()) else {}
        # 優先Issue選定関数を実行します
        selected = select_next_priority_issue(issues_data, state_data)
        # 結果をJSON形式で標準出力へ表示します
        print(json.dumps({"selected": selected}, ensure_ascii=False, indent=2))
        # 正常終了コード0を返します
        return 0

    # review-gate コマンドの処理です
    if args.command == "review-gate":
        # Stage A→Bゲート審査関数を実行します
        result = evaluate_stage_a_to_b_gate(args.pbi, args.drafter, args.reviewer)
        # 審査結果をJSON形式で標準出力へ表示します
        print(json.dumps(result, ensure_ascii=False, indent=2))
        # PASSなら0、それ以外（REJECT/ESCALATE）なら1を返します
        return 0 if result["decision"] == "PASS" else 1

    # apply-feedback コマンドの処理です
    if args.command == "apply-feedback":
        # レポートテキストを読み込みます
        report_text = args.report.read_text(encoding="utf-8")
        # 既存状態を読み込みます
        current_state = json.loads(args.state_json.read_text(encoding="utf-8")) if (args.state_json and args.state_json.is_file()) else {}
        # フィードバック解析関数を実行します
        updated = apply_maintainer_feedback(report_text, current_state)
        # 保存先が指定されていればJSONとして書き出します
        if args.state_json:
            # 親ディレクトリを作成します
            args.state_json.parent.mkdir(parents=True, exist_ok=True)
            # 更新後の状態をファイルへ保存します
            args.state_json.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # 結果を標準出力へ表示します
        print(json.dumps(updated, ensure_ascii=False, indent=2))
        # 正常終了コード0を返します
        return 0

    # run-daemon コマンドの処理です
    if args.command == "run-daemon":
        # 同一ディレクトリの常駐デーモン関数群およびSSOT設定解決関数を動的にインポートします
        from autonomous_config_ssot import resolve_active_state_file_path
        from autonomous_daemon import load_autonomous_config, run_master_orchestrator_daemon
        # リポジトリルートを絶対パスへ解決します
        repo_root = args.repo_root.resolve()
        # --issues-json が指定され実在すれば読み込み、未指定時はNone（GitHub自動取得）とします
        issues_data = (
            json.loads(args.issues_json.read_text(encoding="utf-8"))
            if (args.issues_json and args.issues_json.is_file())
            else None
        )
        # 設定ファイルを読み込んで省略引数の正本値を参照します
        cfg = load_autonomous_config(repo_root)
        # 引数で明示指定された場合はそのまま使用し、未指定時はrepositories[]正本から安全解決します
        state_path = resolve_active_state_file_path(
            repo_root=repo_root,
            cfg=cfg,
            repo_id=args.github_repo,
            state_json_path=args.state_json,
        )
        # ポーリング間隔未指定時は設定ファイルの daemon.poll_interval_seconds を正本参照します
        eff_poll_interval = (
            float(args.poll_interval)
            if args.poll_interval is not None
            else float(cfg.get("daemon", {}).get("poll_interval_seconds", 30))
        )
        # 最大反復回数を決定します
        max_iter = 1 if args.once else args.max_iterations
        # 常駐デーモンを検証エラーおよび二重起動競合を捕捉しながら実行します
        try:
            # 常駐デーモンを実行します
            daemon_res = run_master_orchestrator_daemon(
                repo_root=repo_root,
                issues=issues_data,
                state_json_path=state_path,
                max_iterations=max_iter,
                poll_interval_seconds=eff_poll_interval,
                drafter_role=args.drafter,
                reviewer_role=args.reviewer,
                max_concurrent_issues=args.max_concurrent_issues,
                github_repo=args.github_repo,
                fetch_github_issues=not args.no_github_fetch,
                agent_provider=args.agent_provider,
                model_name=args.model_name,
                thinking_level=args.thinking_level,
                allow_builtin_fallback=args.simulate_workers,
                verbose=not args.quiet,
                stage_execution_mode=args.stage_execution_mode,
                require_human_pbi_approval=args.require_human_pbi_approval,
                branch_strategy=args.branch_strategy,
                sync_origin_main=False if args.no_sync_origin_main else None,
            )
        except (ValueError, RuntimeError) as daemon_exc:
            # 入力検証エラーまたは二重起動競合（ERR-VAL-007）を標準エラー出力へ通知し終了コード2を返却します
            print(str(daemon_exc), file=sys.stderr, flush=True)
            # 検証・競合エラー終了コード2を返却します
            return 2
        # 実行結果をJSON出力します
        print(json.dumps(daemon_res, ensure_ascii=False, indent=2))
        # 正常終了コード0を返します
        return 0

    # serve-gui コマンドの処理です
    if args.command == "serve-gui":
        # 同一ディレクトリのGUIサーバー起動関数を動的にインポートします
        from autonomous_gui_server import serve_gui
        # リポジトリルートを絶対パスへ解決します
        repo_root = args.repo_root.resolve()
        # 運用監視GUIサーバーを起動します
        return serve_gui(
            repo_root=repo_root,
            host=args.host,
            port=args.port,
            state_json_path=args.state_json,
            fetch_github=not args.no_github_fetch,
        )

    # validate-doc コマンドの処理です
    if args.command == "validate-doc":
        # 5種ドキュメント解説章検査関数を実行します
        vdoc_res = validate_document_file(args.file, args.doc_type, is_template=args.template)
        # 検証結果をJSON形式で標準出力へ表示します
        print(json.dumps(vdoc_res, ensure_ascii=False, indent=2))
        # PASSなら0、FAILなら1を返します
        return 0 if vdoc_res["decision"] == "PASS" else 1

    # スタック公開・Restack・Drop・解消サブコマンドの共通処理です
    if args.command in ("publish-stack", "restack-stack", "drop-stack-branch", "resolve-stack-review"):
        # デーモンモジュールから状態管理および公開・Restack関数群を遅延インポートします
        from autonomous_config_ssot import resolve_active_state_file_path
        from autonomous_daemon import (
            _atomic_write_json,
            drop_and_restack_branch,
            load_autonomous_config,
            normalize_daemon_state,
            publish_bottom_stack_branch,
            resolve_stacked_branch_human_checks,
            restack_upper_stack_branches,
        )
        # リポジトリルートを正規化解決します
        repo_root = args.repo_root.resolve()
        # 状態ファイルパスを明示指定またはrepositories[]正本から安全解決します
        if args.state_json is not None:
            # 明示指定された状態ファイルパスを使用します
            state_path = args.state_json
        else:
            # 自律設定ファイルを読み込みます
            cfg = load_autonomous_config(repo_root)
            # リポジトリルート配下へrepositories[]正本の状態ファイルパスを安全解決します
            state_path = resolve_active_state_file_path(
                repo_root=repo_root,
                cfg=cfg,
            )
        # 既存状態ファイルを読み込み正規化します
        raw_state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
        # 正規化済み状態辞書を構築します
        curr_state = normalize_daemon_state(raw_state)
        # 実行中の検証・境界例外を捕捉して終了コード2で通知します
        try:
            # 最下層スタック公開コマンドの分岐です
            if args.command == "publish-stack":
                # 最下層スタックのSquash公開と上位Restackを実行します
                cmd_res = publish_bottom_stack_branch(
                    repo_root=repo_root,
                    state=curr_state,
                    state_json_path=state_path,
                    sync_origin_main=not args.no_sync_origin_main,
                )
            # 上位スタック連鎖リベースコマンドの分岐です
            elif args.command == "restack-stack":
                # 残存上位スタックの連鎖リベースを実行します
                cmd_res = restack_upper_stack_branches(
                    repo_root=repo_root,
                    state=curr_state,
                    new_root_base_branch=args.base_branch,
                    initial_old_base_sha=args.old_base_sha,
                    state_json_path=state_path,
                )
            # 途中ブランチ除外・再スタックコマンドの分岐です
            elif args.command == "drop-stack-branch":
                # 指定ブランチの除外隔離（または削除）と後続再スタックを実行します
                cmd_res = drop_and_restack_branch(
                    repo_root=repo_root,
                    state=curr_state,
                    issue_number=args.issue,
                    head_branch=args.branch,
                    delete_branch=args.delete_branch,
                    reason=args.reason,
                    state_json_path=state_path,
                )
            # needs_review 状態分離解消コマンドの分岐です
            else:
                # 未解消HUMAN-CHECKを履歴分離し状態遷移を実行します
                cmd_res = resolve_stacked_branch_human_checks(
                    state=curr_state,
                    issue_number=args.issue,
                    head_branch=args.branch,
                    resolution_note=args.note,
                )
                # 解消後の状態を状態ファイルへ原子的に保存します
                _atomic_write_json(state_path, curr_state)
        except ValueError as stack_exc:
            # 検証・環境境界エラーを標準エラー出力へ表示します
            print(str(stack_exc), file=sys.stderr, flush=True)
            # 検証エラー終了コード2を返却します
            return 2
        # 実行結果辞書をJSON形式で標準出力へ表示します
        print(json.dumps(cmd_res, ensure_ascii=False, indent=2))
        # コンフリクト発生時は終了コード1、それ以外は0を返却します
        if isinstance(cmd_res, dict) and (
            cmd_res.get("status") == "CONFLICT"
            or (isinstance(cmd_res.get("restack_result"), dict) and cmd_res["restack_result"].get("status") == "CONFLICT")
        ):
            # コンフリクト検知終了コード1を返却します
            return 1
        # 正常終了コード0を返却します
        return 0

    # 未知コマンド時は終了コード1を返します
    return 1


# スクリプト直接実行時のエントリポイントです
if __name__ == "__main__":
    # メイン関数を実行して終了コードを返します
    sys.exit(main())
