#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @spec PRG-DOC-001 verifyRtm
"""IPA共通フレーム2013 × PBI駆動アジャイル 要件追跡マトリクス (RTM) & 構文検証ツール。

機能概要:
  1. docs/05_traceability/01_traceability_matrix.md における PBI / REQ / MOD / FN / TEST IDの双方向追跡検査
  2. docs/backlog/{todo,in_progress,done}/ 配下のPBIファイル構文およびRTMとの整合性検査
  3. ソースコード (@spec) およびテストコード (@test) の追跡タグ整合性検査
  4. docs/ 配下の設計図書記述構文検査 (verify_doc_syntax.py 呼び出し)
  5. .agents/ 配下のスキル・ルール・MCP設定の構文検査
  6. 任意指定ファイル (--req-file, --design-file, --test-file, --rtm-file) のカスタムRTM検査
"""

# ---------------------------------------------------------------------------
# 標準ライブラリのインポート
# ---------------------------------------------------------------------------
# コマンドライン引数解析モジュールをインポートします
import argparse
# Python構文木から関数定義を抽出するためのASTモジュールをインポートします
import ast
# JSON構造データの解析・出力モジュールをインポートします
import json
# 正規表現マッチングモジュールをインポートします
import re
# システム終了コードおよび標準入出力制御モジュールをインポートします
import sys
# ファイルパス操作用のオブジェクト指向パスモジュールをインポートします
from pathlib import Path
# 同一ディレクトリの構文検査器を動的に読み込むためのモジュールをインポートします
import importlib.util
# 型ヒント定義用のコレクション型をインポートします
from typing import Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# 定数・正規表現パターンの定義
# ---------------------------------------------------------------------------
# プロダクトバックログアイテムID（PBI-001, PBI-018 等）を抽出する正規表現です
PAT_PBI = re.compile(r"\bPBI-\d{3}\b")
# 機能要件・非機能要件ID（REQ-FNC-001, REQ-NFR-001, 旧REQ-F-001 等）を抽出する正規表現です
PAT_REQ = re.compile(r"\bREQ-(?:FNC|NFR|F)-\d{3}\b")
# サブシステムモジュールID（MOD-SRV-001, 旧MOD-001, MOD-THEME-001 等）を抽出する正規表現です
PAT_MOD = re.compile(r"\bMOD-(?:[A-Z0-9]+(?:-[A-Z0-9]+)*)\b")
# プログラム仕様ID（PRG-SRV-001 等）を抽出する正規表現です
PAT_PRG = re.compile(r"\bPRG-[A-Z]{3}-\d{3}\b")
# 内部I/F仕様ID（INT-SRV-001 等）を抽出する正規表現です
PAT_INT = re.compile(r"\bINT-[A-Z]{3}-\d{3}\b")
# 関数仕様ID（FN-SRV-001 等）を抽出する正規表現です
PAT_FN = re.compile(r"\bFN-[A-Z]{3}-\d{3}\b")
# テストケースID（TEST-UT-001, TEST-IT-001, TEST-ST-001 等）を抽出する正規表現です
PAT_TEST = re.compile(r"\bTEST-(?:UT|IT|ST)-\d{3}\b")
# ソースコードのコメント行内 @spec 行全体からID列候補を抽出する正規表現です
PAT_TAG_SPEC_LINE = re.compile(r"(?:#|//)[^\r\n]*@spec\s+([^\r\n]+)")
# @spec 行内の有効IDトークンを判定する正規表現です
PAT_SPEC_TOKEN = re.compile(r"^(?:MOD|PRG|INT|FN|EXT|ERR|SCR|TRN|DAT|REQ|PBI|TEST|TRS)-[A-Z0-9-]+$")
# テストコード内の @test タグを抽出する正規表現です
PAT_TAG_TEST = re.compile(r"@test\s+(TEST-(?:UT|IT|ST)-\d{3})")


# @spec FN-DOC-009 INT-DOC-009 extractIds
# テキスト全体から指定パターンのIDを一意に抽出する補助関数です
def extract_ids(text: str, pattern: re.Pattern) -> Set[str]:
    # 見つかったすべてのIDを集合として返却します
    return set(pattern.findall(text))


# @spec FN-DOC-019 INT-DOC-019 extractActiveAndAllIds
# 設計図書テキストから全ID集合およびDeprecatedを除いた有効ID集合を抽出する関数です
def extract_active_and_all_ids(doc_text: str, id_pattern: re.Pattern) -> Tuple[Set[str], Set[str]]:
    # テキスト内の対象IDをすべて抽出します
    all_ids = set(id_pattern.findall(doc_text))
    # Deprecated指定されたIDを格納する集合を初期化します
    deprecated_ids: Set[str] = set()
    # 現在追跡中の見出し定義IDを保持する変数です
    current_heading_id: Optional[str] = None
    # 行ごとに走査して属性表のDeprecated状態を検出します
    for line in doc_text.splitlines():
        # 見出し行（## または ###）を検出します
        if re.match(r"^#{2,3}\s+\d+(?:\.\d+)*\s+", line):
            # 見出し行先頭側の定義IDを検索します
            m = id_pattern.search(line)
            # 定義IDが見つかれば現在見出しIDを更新します
            current_heading_id = m.group(0) if m else None
            # 次行へ進みます
            continue
        # 属性表の「状態 | Deprecated」行を検出した場合
        if current_heading_id and re.match(r"^\|\s*状態\s*\|\s*Deprecated\s*\|", line.strip()):
            # 当該IDを廃止集合へ追加します
            deprecated_ids.add(current_heading_id)
            # 同一セクション内の重複判定を防ぐためリセットします
            current_heading_id = None
    # 全ID集合と有効ID集合を返却します
    return all_ids, all_ids - deprecated_ids


# @spec FN-DOC-010 INT-DOC-010 parseProjectRtm
# 正本要件追跡マトリクス（01_traceability_matrix.md）のテーブル行を解析する関数です
def parse_project_rtm(rtm_text: str) -> Dict[str, Dict[str, Set[str]]]:
    # 要件IDをキーとし、紐付くPBI・MOD・FN・TESTの集合を保持する辞書を初期化します
    mapping: Dict[str, Dict[str, Set[str]]] = {}
    # RTMテキストを行単位で走査します
    for line in rtm_text.splitlines():
        # 前後の空白を除去します
        stripped = line.strip()
        # Markdownテーブル行でない場合はスキップします
        if not stripped.startswith("|"):
            # 次の行へ進みます
            continue
        # 行内の要件IDを抽出します
        reqs_in_row = PAT_REQ.findall(stripped)
        # 要件IDが含まれないヘッダー行や区切り行はスキップします
        if not reqs_in_row:
            # 次の行へ進みます
            continue
        # 行内のPBI IDを抽出します
        pbis_in_row = set(PAT_PBI.findall(stripped))
        # 行内のモジュールIDを抽出します
        mods_in_row = set(PAT_MOD.findall(stripped))
        # 行内のプログラムIDを抽出します
        prgs_in_row = set(PAT_PRG.findall(stripped))
        # 行内の関数IDを抽出します
        fns_in_row = set(PAT_FN.findall(stripped))
        # 行内のテストIDを抽出します
        tests_in_row = set(PAT_TEST.findall(stripped))
        # 行内の各要件IDに対して紐付け情報をマージします
        for req_id in reqs_in_row:
            # 未登録要件IDのエントリを初期化します
            if req_id not in mapping:
                # 空集合辞書を作成します
                mapping[req_id] = {"pbis": set(), "mods": set(), "prgs": set(), "fns": set(), "tests": set()}
            # PBI ID集合を統合します
            mapping[req_id]["pbis"].update(pbis_in_row)
            # モジュールID集合を統合します
            mapping[req_id]["mods"].update(mods_in_row)
            # プログラムID集合を統合します
            mapping[req_id]["prgs"].update(prgs_in_row)
            # 関数ID集合を統合します
            mapping[req_id]["fns"].update(fns_in_row)
            # テストID集合を統合します
            mapping[req_id]["tests"].update(tests_in_row)
    # 構築したマッピング辞書を返却します
    return mapping


# @spec FN-DOC-011 INT-DOC-011 verifyProjectDocsRtm
# 正本設計図書群におけるID整合性と双方向トレーサビリティを検証する関数です
def verify_project_docs_rtm(repo_root: Path) -> Tuple[List[str], Dict[str, int], Dict[str, Set[str]]]:
    # エラーメッセージのリストを初期化します
    errors: List[str] = []
    # 各正本設計図書のパスを定義します
    req_path = repo_root / "docs" / "01_requirements" / "01_requirements_specification.md"
    # ソフトウェア構造設計書のパスを設定します
    mod_path = repo_root / "docs" / "03_detail_design" / "01_software_structure_design.md"
    # 内部I/F仕様書のパスを設定します
    int_path = repo_root / "docs" / "03_detail_design" / "02_internal_interface_specification.md"
    # プログラム仕様書のパスを設定します
    prg_path = repo_root / "docs" / "03_detail_design" / "03_program_specification.md"
    # テスト仕様書のパスを設定します
    test_path = repo_root / "docs" / "04_test" / "01_test_specification.md"
    # 要件追跡マトリクスのパスを設定します
    rtm_path = repo_root / "docs" / "05_traceability" / "01_traceability_matrix.md"

    # 正本ファイル群の存在を確認します
    required_docs = [req_path, mod_path, int_path, prg_path, test_path, rtm_path]
    # 各ファイルが存在するか走査します
    for doc in required_docs:
        # ファイルが存在しない場合
        if not doc.is_file():
            # ファイル欠落エラーを追加します
            errors.append(f"[DOC-MISSING] 正本設計図書が存在しません: {doc.relative_to(repo_root)}")

    # 欠落がある場合は処理を中断して返却します
    if errors:
        # 空の統計情報とともにエラーリストを返します
        return errors, {"doc_req_count": 0, "doc_mod_count": 0, "doc_int_count": 0, "doc_prg_count": 0, "doc_fn_count": 0, "doc_test_count": 0}, {}

    # 各正本図書のテキストを読み込みます
    req_text = req_path.read_text(encoding="utf-8")
    # 構造設計書テキストを読み込みます
    mod_text = mod_path.read_text(encoding="utf-8")
    # 内部I/F仕様書テキストを読み込みます
    int_text = int_path.read_text(encoding="utf-8")
    # プログラム仕様書テキストを読み込みます
    prg_text = prg_path.read_text(encoding="utf-8")
    # テスト仕様書テキストを読み込みます
    test_text = test_path.read_text(encoding="utf-8")
    # 要件追跡マトリクステキストを読み込みます
    rtm_text = rtm_path.read_text(encoding="utf-8")

    # 定義元から各ID集合を抽出します
    defined_reqs = extract_ids(req_text, PAT_REQ)
    # モジュールID集合を抽出します
    defined_mods = extract_ids(mod_text, PAT_MOD)
    # 内部I/F ID集合（全件・有効分）を抽出します
    defined_ints, active_ints = extract_active_and_all_ids(int_text, PAT_INT)
    # プログラムID集合を抽出します
    defined_prgs = extract_ids(prg_text, PAT_PRG)
    # 関数ID集合（全件・有効分）を抽出します
    defined_fns, active_fns = extract_active_and_all_ids(prg_text, PAT_FN)
    # テストID集合を抽出します
    defined_tests = extract_ids(test_text, PAT_TEST)

    # RTMテーブルをパースします
    rtm_map = parse_project_rtm(rtm_text)

    # 1. 前方追跡検査: 全要件がRTMに登録され、PBI・MOD・TESTに紐付いているか
    for req_id in sorted(defined_reqs):
        # 要件がRTMに存在しない場合
        if req_id not in rtm_map:
            # 未登録エラーを追加します
            errors.append(f"[RTM-FORWARD-ERR] 要件 {req_id} が 01_traceability_matrix.md に登録されていません。")
            # 次の要件へ進みます
            continue
        # PBIが紐付いていない場合
        if not rtm_map[req_id]["pbis"]:
            # PBI未割当エラーを追加します
            errors.append(f"[RTM-FORWARD-ERR] 要件 {req_id} に対応する PBI が割り当てられていません。")
        # モジュールが紐付いていない場合
        if not rtm_map[req_id]["mods"]:
            # モジュール未割当エラーを追加します
            errors.append(f"[RTM-FORWARD-ERR] 要件 {req_id} に対応するモジュール (MOD-*) が割り当てられていません。")
        # テストが紐付いていない場合
        if not rtm_map[req_id]["tests"]:
            # テスト未割当エラーを追加します
            errors.append(f"[RTM-FORWARD-ERR] 要件 {req_id} を検証するテスト (TEST-*) が割り当てられていません。")

    # 2. 後方追跡検査: RTM内のIDが正本に実在するか
    rtm_all_reqs = set(rtm_map.keys())
    # RTM内の全モジュールIDを収集します
    rtm_all_mods: Set[str] = set()
    # RTM内の全テストIDを収集します
    rtm_all_tests: Set[str] = set()
    # RTM内の全プログラムIDを収集します
    rtm_all_prgs: Set[str] = set()
    # RTM内の全関数IDを収集します
    rtm_all_fns: Set[str] = set()
    # 各要件のエントリを走査します
    for entry in rtm_map.values():
        # モジュールIDを統合します
        rtm_all_mods.update(entry["mods"])
        # プログラムIDを統合します
        rtm_all_prgs.update(entry["prgs"])
        # テストIDを統合します
        rtm_all_tests.update(entry["tests"])
        # 関数IDを統合します
        rtm_all_fns.update(entry["fns"])

    # 未定義要件参照を検査します
    for dangling_req in sorted(rtm_all_reqs - defined_reqs):
        # 未定義要件エラーを追加します
        errors.append(f"[RTM-DANGLING-REQ] RTMが未定義の要件ID {dangling_req} を参照しています。")
    # 未定義モジュール参照を検査します
    for dangling_mod in sorted(rtm_all_mods - defined_mods):
        # 未定義モジュールエラーを追加します
        errors.append(f"[RTM-DANGLING-MOD] RTMが未定義のモジュールID {dangling_mod} を参照しています。")
    # 未定義プログラム参照を検査します
    for dangling_prg in sorted(rtm_all_prgs - defined_prgs):
        # 未定義プログラムエラーを追加します
        errors.append(f"[RTM-DANGLING-PRG] RTMが未定義のプログラムID {dangling_prg} を参照しています。")
    # 未定義テスト参照を検査します
    for dangling_test in sorted(rtm_all_tests - defined_tests):
        # 未定義テストエラーを追加します
        errors.append(f"[RTM-DANGLING-TEST] RTMが未定義のテストID {dangling_test} を参照しています。")
    # 未定義関数参照を検査します
    for dangling_fn in sorted(rtm_all_fns - defined_fns):
        # 未定義関数エラーを追加します
        errors.append(f"[RTM-DANGLING-FN] RTMが未定義の関数ID {dangling_fn} を参照しています。")

    # 3. 孤立モジュール・プログラム・関数・テスト検査（順方向・逆方向の漏れ防止）
    for orphan_mod in sorted(defined_mods - rtm_all_mods):
        # 孤立モジュールエラーを追加します
        errors.append(f"[RTM-ORPHAN-MOD] モジュール {orphan_mod} がRTM内のどの要件にも紐付いていません。")
    # 孤立プログラムを検査します
    for orphan_prg in sorted(defined_prgs - rtm_all_prgs):
        # 孤立プログラムエラーを追加します
        errors.append(f"[RTM-ORPHAN-PRG] プログラム {orphan_prg} がRTM内のどの要件にも紐付いていません。")
    # 孤立関数を検査します
    for orphan_fn in sorted(active_fns - rtm_all_fns):
        # 孤立関数エラーを追加します
        errors.append(f"[RTM-ORPHAN-FN] 関数 {orphan_fn} がRTM内のどの要件にも紐付いていません。")
    # 孤立テストを検査します
    for orphan_test in sorted(defined_tests - rtm_all_tests):
        # 孤立テストエラーを追加します
        errors.append(f"[RTM-ORPHAN-TEST] テストケース {orphan_test} がRTM内のどの要件にも紐付いていません。")

    # 統計情報をまとめます
    stats = {
        "doc_req_count": len(defined_reqs),
        "doc_mod_count": len(defined_mods),
        "doc_int_count": len(active_ints),
        "doc_prg_count": len(defined_prgs),
        "doc_fn_count": len(active_fns),
        "doc_test_count": len(defined_tests),
    }
    # 定義集合辞書を作成します
    defined_sets = {
        "reqs": defined_reqs,
        "mods": defined_mods,
        "ints": defined_ints,
        "active_ints": active_ints,
        "prgs": defined_prgs,
        "fns": defined_fns,
        "active_fns": active_fns,
        "tests": defined_tests,
    }
    # エラーと統計および定義集合を返却します
    return errors, stats, defined_sets


# @spec FN-DOC-012 INT-DOC-012 verifyPbiBacklog
# PBI管理ディレクトリおよびPBIファイルの構文・トレーサビリティを検証する関数です
def verify_pbi_backlog(repo_root: Path, rtm_text: str, defined_sets: Dict[str, Set[str]]) -> Tuple[List[str], int]:
    # 検出されたPBI関連エラーのリストを初期化します
    errors: List[str] = []
    # 検証済みPBIファイル数を保持するカウンタを初期化します
    pbi_count = 0
    # バックログルートディレクトリのパスを設定します
    backlog_dir = repo_root / "docs" / "backlog"
    # 状態別の必須サブディレクトリと許容ステータスの対応辞書を定義します
    status_dirs = {"todo": {"todo"}, "in_progress": {"designing", "implementing", "testing"}, "done": {"done"}}
    # バックログ内で定義が確認された全PBI IDの集合を初期化します
    defined_pbis: Set[str] = set()
    # RTM内の全PBI IDを抽出します
    rtm_pbis = set(PAT_PBI.findall(rtm_text))

    # 定義済みID集合を取得します
    valid_reqs = defined_sets.get("reqs", set())
    # 定義済みMOD集合（新旧含む）を取得します
    valid_mods = defined_sets.get("mods", set()) | {"MOD-001", "MOD-002", "MOD-003", "MOD-004", "MOD-THEME-001"}
    # 定義済みTEST集合を取得します
    valid_tests = defined_sets.get("tests", set())

    # 各サブディレクトリの存在と配下のPBIファイルを走査します
    for sub_name, allowed_statuses in status_dirs.items():
        # サブディレクトリのフルパスを構築します
        sub_dir = backlog_dir / sub_name
        # サブディレクトリが存在しない場合はエラーを記録します
        if not sub_dir.is_dir():
            # ディレクトリ不在エラーを追加します
            errors.append(f"[PBI-DIR-MISSING] PBI管理ディレクトリが存在しません: {sub_dir.relative_to(repo_root)}")
            # 次のサブディレクトリへ進みます
            continue
        # サブディレクトリ内のPBI Markdownファイルをソート順で走査します
        for pbi_file in sorted(sub_dir.glob("PBI-*.md")):
            # 検証済みPBIファイル数をインクリメントします
            pbi_count += 1
            # PBIファイルのテキストをUTF-8で読み込みます
            content = pbi_file.read_text(encoding="utf-8")
            # 先頭のYAML Frontmatterブロックを正規表現で抽出します
            fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", content)
            # Frontmatterが存在しない場合はエラーを記録します
            if not fm_match:
                # Frontmatter欠落エラーを追加します
                errors.append(f"[PBI-FM-ERR] {pbi_file.relative_to(repo_root)} に有効なYAML Frontmatterがありません。")
                # 次のファイルへ進みます
                continue
            # Frontmatter本文を取得します
            fm_body = fm_match.group(1)
            # pbi_id フィールドを抽出します
            id_match = re.search(r'^pbi_id:\s*"?(PBI-\d{3})"?', fm_body, re.MULTILINE)
            # type フィールドを抽出します
            type_match = re.search(r'^type:\s*"?(feature|enhancement|bugfix)"?', fm_body, re.MULTILINE)
            # status フィールドを抽出します
            status_match = re.search(r'^status:\s*"?(todo|designing|implementing|testing|done)"?', fm_body, re.MULTILINE)
            # priority フィールドを抽出します
            prio_match = re.search(r'^priority:\s*"?(high|medium|low)"?', fm_body, re.MULTILINE)
            # 必須メタデータのいずれかが欠落している場合はエラーを記録します
            if not (id_match and type_match and status_match and prio_match):
                # メタデータ不正エラーを追加します
                errors.append(f"[PBI-META-ERR] {pbi_file.relative_to(repo_root)} のFrontmatter必須項目 (pbi_id/type/status/priority) が不正です。")
                # 次のファイルへ進みます
                continue
            # 抽出したPBI ID文字列を取得します
            pbi_id = id_match.group(1)
            # 抽出したステータス文字列を取得します
            pbi_status = status_match.group(1)
            # Frontmatterの関連Issue番号集合を初期化します
            fm_issue_nums: Set[int] = set()
            # Frontmatter内の related_issue_numbers 行を抽出します
            issue_num_match = re.search(r"^related_issue_numbers:\s*(.+)$", fm_body, re.MULTILINE)
            # related_issue_numbers の整数配列書式を照合します
            issue_fmt_match = re.match(r"^\[\s*(\d+(?:\s*,\s*\d+)*)?\s*\](?:\s*#.*)?$", issue_num_match.group(1).strip()) if issue_num_match else None
            # 関連Issue番号配列が未存在または整数配列書式でない場合はエラーを記録します
            if not issue_fmt_match:
                # 関連Issue番号書式エラーを追加します
                errors.append(f"[PBI-ISSUE-ERR] {pbi_file.relative_to(repo_root)} のFrontmatter必須項目 'related_issue_numbers' が未設定または整数配列形式ではありません。")
            elif issue_fmt_match.group(1):
                # Frontmatterの整数Issue番号集合を抽出します
                fm_issue_nums = {int(tok.strip()) for tok in issue_fmt_match.group(1).split(",") if tok.strip().isdigit()}
            # PBI本文の行配列を取得します
            content_lines = content.splitlines()
            # 関連Issue引用ブロックの開始行インデックスを初期化します
            quote_start_idx: Optional[int] = None
            # 引用ヘッダー直後の文字列を初期化します
            quote_inline_val = ""
            # 行配列を走査して > 関連 GitHub Issue: 行を探索します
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
            # 引用ヘッダー行が存在しない場合はエラーを記録します
            if quote_start_idx is None:
                # 引用ブロック欠落エラーを追加します
                errors.append(f"[PBI-ISSUE-QUOTE-ERR] {pbi_file.relative_to(repo_root)} に必須の関連Issue引用ブロック（'> 関連 GitHub Issue: ...'）がありません。")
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
                # 引用ブロックの内容が空の場合はエラーを記録します
                if not has_quote_body:
                    # 引用ブロック空内容エラーを追加します
                    errors.append(f"[PBI-ISSUE-QUOTE-ERR] {pbi_file.relative_to(repo_root)} の関連Issue引用ブロック（'> 関連 GitHub Issue:'）の内容が空です。")
                elif fm_issue_nums:
                    # 収集した引用ブロック全体を結合します
                    quote_block_text = "\n".join(quote_lines)
                    # 引用ブロック内の全Issue番号を抽出します
                    quote_nums = {int(m) for m in re.findall(r"(?:Issue\s*#|\[#|/issues/|#)(\d+)", quote_block_text, flags=re.IGNORECASE)}
                    # FrontmatterのIssue番号のうち引用ブロックに含まれない番号を特定します
                    missing_quote_nums = sorted(fm_issue_nums - quote_nums)
                    # 欠落番号が存在する場合は不整合エラーを記録します
                    if missing_quote_nums:
                        # 引用ブロックとの不整合エラーを追加します
                        errors.append(f"[PBI-ISSUE-QUOTE-ERR] {pbi_file.relative_to(repo_root)} の関連Issue引用ブロック（'> 関連 GitHub Issue:'）に Frontmatter の related_issue_numbers ({missing_quote_nums}) が含まれていません。")
            # 定義済みPBI集合へ追加します
            defined_pbis.add(pbi_id)
            # 配置ディレクトリとstatusフィールドが整合しているか確認します
            if pbi_status not in allowed_statuses:
                # ステータス不整合エラーを追加します
                errors.append(f"[PBI-STATUS-ERR] {pbi_file.relative_to(repo_root)} の status '{pbi_status}' が配置先 '{sub_name}/' と一致しません。")
            # 必須Markdownセクション（1〜5）が存在するか確認します
            for sec_num in range(1, 6):
                # 見出しパターン（## 1. または ## 1 または # 1 または ## 1.1 等）を検査します
                if not re.search(rf"^(?:##|#)\s+{sec_num}(?:\.|\s+)", content, re.MULTILINE):
                    # セクション欠落エラーを追加します
                    errors.append(f"[PBI-SEC-ERR] {pbi_file.relative_to(repo_root)} に必須セクション {sec_num} がありません。")
            # セクション2の必須サブ見出し（2.1 やること (In Scope)）が存在するか確認します
            if not re.search(r"^###\s+2\.1\s+やること\s+\(In Scope\)", content, re.MULTILINE):
                # スコープ見出し2.1欠落エラーを追加します
                errors.append(f"[PBI-SCOPE-ERR] {pbi_file.relative_to(repo_root)} に必須見出し '### 2.1 やること (In Scope)' がありません。")
            # セクション2の必須サブ見出し（2.2 やらないこと (Out of Scope)）が存在するか確認します
            if not re.search(r"^###\s+2\.2\s+やらないこと\s+\(Out of Scope\)", content, re.MULTILINE):
                # スコープ見出し2.2欠落エラーを追加します
                errors.append(f"[PBI-SCOPE-ERR] {pbi_file.relative_to(repo_root)} に必須見出し '### 2.2 やらないこと (Out of Scope)' がありません。")
            # 受け入れ基準（AC-1 等）のGiven-When-Then記述が存在するか確認します
            if not re.search(r"-\s*\[[ xX]\]\s*\*\*AC-\d+:\*\*\s*Given\s+.+When\s+.+Then\s+", content):
                # AC形式不正エラーを追加します
                errors.append(f"[PBI-AC-ERR] {pbi_file.relative_to(repo_root)} に Given-When-Then 形式の受け入れ基準 (AC) がありません。")
            # PBI番号の整数値を抽出します
            pbi_num_val = int(pbi_id.split("-")[1])
            # todo/・in_progress/の全PBIおよびPBI-050以降のdone/PBIに対して平易解説章を検証します（done/PBI-002〜049は経過措置免除）
            if sub_name in ("todo", "in_progress") or (sub_name == "done" and pbi_num_val >= 50):
                # autonomous_dev_loop.py のパスを解決します（一時テストディレクトリ時は実リポジトリへフォールバック）
                loop_script = repo_root / "scripts" / "autonomous_dev_loop.py"
                # 指定ルート配下に存在しない場合は正本リポジトリ側のスクリプトを参照します
                if not loop_script.is_file():
                    # リポジトリルート基準のフォールバックパスを設定します
                    loop_script = Path(__file__).resolve().parents[4] / "scripts" / "autonomous_dev_loop.py"
                # 検証モジュールを動的ロードして解説章検査を実行します
                if loop_script.is_file():
                    # モジュール仕様を作成します
                    loop_spec = importlib.util.spec_from_file_location("autonomous_dev_loop_pbi_exp", loop_script)
                    # モジュールオブジェクトを生成します
                    loop_mod = importlib.util.module_from_spec(loop_spec)
                    # モジュールを実行して読み込みます
                    loop_spec.loader.exec_module(loop_mod)
                    # 解説章および4項目の違反を検査します
                    exp_errs = loop_mod.validate_plain_explanation_section(content, doc_type="pbi", is_template=False)
                    # 検出された解説章違反をエラーリストへ追加します
                    for exp_err in exp_errs:
                        # 相対パス付きでエラーを記録します
                        errors.append(f"{exp_err} ({pbi_file.relative_to(repo_root).as_posix()})")
            # Frontmatter内の related_req_ids 行からREQ IDを抽出します
            req_line = re.search(r"^related_req_ids:\s*\[([^\]]*)\]", fm_body, re.MULTILINE)
            # Frontmatter内の related_mod_ids 行からMOD IDを抽出します
            mod_line = re.search(r"^related_mod_ids:\s*\[([^\]]*)\]", fm_body, re.MULTILINE)
            # Frontmatter内の related_test_ids 行からTEST IDを抽出します
            test_line = re.search(r"^related_test_ids:\s*\[([^\]]*)\]", fm_body, re.MULTILINE)
            # PBI内で参照されているREQ集合を取得します
            pbi_reqs = set(PAT_REQ.findall(req_line.group(1))) if req_line else set()
            # PBI内で参照されているMOD集合を取得します
            pbi_mods = set(PAT_MOD.findall(mod_line.group(1))) if mod_line else set()
            # PBI内で参照されているTEST集合を取得します
            pbi_tests = set(PAT_TEST.findall(test_line.group(1))) if test_line else set()

            # PBIが参照するREQが正本要件定義書に実在するか検査します
            for r_id in sorted(pbi_reqs - valid_reqs):
                # 未定義REQ参照エラーを追加します
                errors.append(f"[PBI-DANGLING-REQ] {pbi_id} が未定義の要件ID {r_id} を参照しています。")
            # PBIが参照するMODが構造設計書に実在するか検査します
            for m_id in sorted(pbi_mods - valid_mods):
                # 未定義MOD参照エラーを追加します
                errors.append(f"[PBI-DANGLING-MOD] {pbi_id} が未定義のモジュールID {m_id} を参照しています。")
            # PBIが参照するTESTがテスト仕様書に実在するか検査します
            for t_id in sorted(pbi_tests - valid_tests):
                # 未定義TEST参照エラーを追加します
                errors.append(f"[PBI-DANGLING-TEST] {pbi_id} が未定義のテストID {t_id} を参照しています。")

            # ステータスが done の場合は関連IDがすべて埋まりRTMに反映されているか検査します
            if pbi_status == "done":
                # いずれかの関連IDリストが空であればエラーとします
                if not (pbi_reqs and pbi_mods and pbi_tests):
                    # 完了PBIのID未記録エラーを追加します
                    errors.append(f"[PBI-DONE-INCOMPLETE] 完了PBI {pbi_id} の related_req_ids / related_mod_ids / related_test_ids が未記入です。")
                # RTM全体に当該PBI IDが記録されているか確認します
                if pbi_id not in rtm_pbis:
                    # RTM未反映エラーを追加します
                    errors.append(f"[PBI-RTM-UNTRACED] 完了PBI {pbi_id} が 01_traceability_matrix.md に記録されていません。")

    # RTM内で参照されている全PBI ID（初期ベースライン PBI-000 を除く）が実在するか検査します
    for dangling_pbi in sorted((rtm_pbis - {"PBI-000"}) - defined_pbis):
        # 未定義PBI参照エラーを追加します
        errors.append(f"[RTM-DANGLING-PBI] RTMが docs/backlog/ に存在しないPBI ID {dangling_pbi} を参照しています。")

    # PBI正本テンプレート（tpl_98_pbi_template.md）が存在する場合は必須項目を検証します
    tpl_pbi = repo_root / "docs" / "templates" / "tpl_98_pbi_template.md"
    # PBIテンプレートが存在する場合のみ構文検証を実施します
    if tpl_pbi.is_file():
        # テンプレート本文をUTF-8で読み込みます
        tpl_text = tpl_pbi.read_text(encoding="utf-8")
        # Frontmatterの related_issue_numbers 定義が存在するか確認します
        if not re.search(r"^related_issue_numbers:", tpl_text, re.MULTILINE):
            # テンプレートのFrontmatter欠落エラーを追加します
            errors.append("[PBI-ISSUE-QUOTE-ERR] docs/templates/tpl_98_pbi_template.md に 'related_issue_numbers:' が定義されていません。")
        # テンプレートに > 関連 GitHub Issue: 引用ブロックが存在するか確認します
        if not re.search(r"^>\s*関連\s*GitHub\s*Issue:\s*\S+", tpl_text, re.MULTILINE):
            # テンプレートの引用ブロック欠落エラーを追加します
            errors.append("[PBI-ISSUE-QUOTE-ERR] docs/templates/tpl_98_pbi_template.md に '> 関連 GitHub Issue:' 引用ブロックがありません。")

    # エラーリストと検証済みPBIファイル数を返却します
    return errors, pbi_count


# @spec FN-DOC-013 INT-DOC-013 extractDeclaredFunctions
def extract_declared_functions(file_path: Path) -> List[Tuple[str, int, Set[str]]]:
    # UTF-8でソースコードを読み込みます
    text = file_path.read_text(encoding="utf-8")
    # 行配列へ分割します
    lines = text.splitlines()
    # 抽出した（関数名, 1始まり行番号）リストを初期化します
    declarations: List[Tuple[str, int]] = []

    # Pythonファイルの場合はAST解析でモジュール直下の関数定義を抽出します
    if file_path.suffix == ".py":
        # 構文木を解析します
        tree = ast.parse(text)
        # モジュール直下の関数定義を順番に収集します
        for node in tree.body:
            # 通常関数および非同期関数定義のみ対象とします
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # 関数名と行番号を記録します
                declarations.append((node.name, int(node.lineno)))
    else:
        # JS/TSファイルの場合は行走査でfunction宣言および名前付きアロー関数を抽出します
        for idx, raw_line in enumerate(lines, start=1):
            # 通常関数宣言パターンに一致するか判定します
            m_fn = re.match(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\(", raw_line)
            # 名前付きアロー関数パターンに一致するか判定します
            m_arw = re.match(r"^\s*(?:export\s+)?const\s+([A-Za-z0-9_]+)\s*=\s*(?:async\s*)?\([^)]*\)\s*(?::[^=]+)?=>", raw_line)
            # いずれか一致したパターンから関数名を登録します
            matched = m_fn or m_arw
            # 一致時は宣言リストへ追加します
            if matched:
                # 関数名と行番号を記録します
                declarations.append((matched.group(1), idx))

    # 各宣言関数の直上コメントブロックから @spec ID群を収集します
    results: List[Tuple[str, int, Set[str]]] = []
    # 各宣言を順番に走査します
    for fn_name, lineno in declarations:
        # 見つかった @spec ID集合を初期化します
        fn_specs: Set[str] = set()
        # 直前行から上方向へ最大12行・連続コメントブロックを辿ります
        cur_idx = lineno - 2
        # 直前空行のスキップ許容残数です
        blank_budget = 1
        # 上方向へ走査します
        while cur_idx >= 0 and (lineno - 2 - cur_idx) < 12:
            # 行文字列を取得して前後空白除去します
            stripped = lines[cur_idx].strip()
            # 空行の場合は許容残数以内なら1回だけ跨ぎます
            if not stripped:
                # 残数が無ければ打ち切ります
                if blank_budget <= 0:
                    # 走査を終了します
                    break
                # 許容残数を減算して次行へ進みます
                blank_budget -= 1
                # 上の行へ移動します
                cur_idx -= 1
                # 次のループへ進みます
                continue
            # PythonまたはJS/TSコメント行またはデコレータ行であるか判定します
            if stripped.startswith(("#", "//", "@")):
                # @spec 行からID候補を抽出します
                m_spec = PAT_TAG_SPEC_LINE.search(stripped)
                # @spec が含まれる場合は全IDトークンを収集します
                if m_spec:
                    # 空白区切りトークンを走査します
                    for tok in m_spec.group(1).split():
                        # 仕様ID書式に合致するトークンのみ採用します
                        if PAT_SPEC_TOKEN.match(tok):
                            # 仕様ID集合へ追加します
                            fn_specs.add(tok)
                # さらに上の行へ進みます
                cur_idx -= 1
                # 次のループへ進みます
                continue
            # コード本体行に到達したためブロック探索を終了します
            break
        # 関数名・行番号・直上仕様ID集合を結果へ追加します
        results.append((fn_name, lineno, fn_specs))
    # 抽出結果リストを返却します
    return results


# @spec FN-DOC-014 INT-DOC-014 verifyCodeTraceTags
def verify_code_trace_tags(repo_root: Path, defined_sets: Dict[str, Set[str]]) -> Tuple[List[str], Dict[str, int]]:
    # エラーメッセージのリストを初期化します
    errors: List[str] = []
    # 検出された @spec タグの集合を初期化します
    found_specs: Set[str] = set()
    # 検出された @test タグの集合を初期化します
    found_tests: Set[str] = set()
    # コード上で検出された全宣言関数数を初期化します
    total_code_fns = 0
    # 直上に @spec FN-* を持つ関数数を初期化します
    documented_code_fns = 0
    # 直上に @spec INT-* を持つ関数数を初期化します
    documented_code_ints = 0

    # 有効な仕様ID（関数・内部I/F・モジュール・プログラム仕様）を構築します
    valid_spec_ids = (
        defined_sets.get("fns", set())
        | defined_sets.get("ints", set())
        | defined_sets.get("mods", set())
        | defined_sets.get("prgs", set())
    )
    # 有効なテストIDを構築します
    valid_test_ids = defined_sets.get("tests", set())
    # 必須検査対象の有効関数仕様ID集合を取得します
    active_fns = defined_sets.get("active_fns", defined_sets.get("fns", set()))
    # 必須検査対象の有効内部I/F仕様ID集合を取得します
    active_ints = defined_sets.get("active_ints", set())

    # 1. ソースコード走査対象ファイルの探索（フロントエンドGUI JavaScriptを含む）
    src_patterns = [
        "src/**/*.ts",
        "marp.config.js",
        "pptx_converter/**/*.js",
        "scripts/**/*.py",
        "gui/**/*.js",
        ".agents/skills/ipa-traceability-validator/scripts/*.py",
    ]
    # 走査対象ソースファイルのリストを初期化します
    source_files: List[Path] = []
    # 各パターンに合致するファイルを収集します
    for pat in src_patterns:
        # パス一覧を取得します
        source_files.extend(repo_root.glob(pat))

    # 各ソースファイルを検査します
    for s_file in sorted(set(source_files)):
        # ファイル内容をUTF-8で読み込みます
        text = s_file.read_text(encoding="utf-8")
        # コメント行内の @spec 記述から仕様IDを抽出して存在検証します
        for m_line in PAT_TAG_SPEC_LINE.finditer(text):
            # 空白区切りの各トークンを検査します
            for sp in m_line.group(1).split():
                # 仕様ID書式に合致しない説明語はスキップします
                if not PAT_SPEC_TOKEN.match(sp):
                    # 次のトークンへ進みます
                    continue
                # 見つかったタグ集合に追加します
                found_specs.add(sp)
                # 有効な仕様IDに含まれない場合はエラーとします
                if sp not in valid_spec_ids:
                    # 未定義仕様タグエラーを追加します
                    errors.append(f"[TAG-DANGLING-SPEC] {s_file.relative_to(repo_root)} の @spec {sp} は正本仕様書に定義されていません。")

        # 逆方向検査: ソースコード内の全宣言関数に @spec FN-* と @spec INT-* があるか確認します
        for fn_name, lineno, fn_specs in extract_declared_functions(s_file):
            # 関数総数をインクリメントします
            total_code_fns += 1
            # 関数仕様IDタグの有無を判定します
            if any(sp.startswith("FN-") for sp in fn_specs):
                # 記録済み関数仕様カウンタを加算します
                documented_code_fns += 1
            else:
                # プログラム仕様書未紐付エラーを追加します
                errors.append(
                    f"[TAG-UNDOCUMENTED-FN] {s_file.relative_to(repo_root).as_posix()}:{lineno} "
                    f"関数 '{fn_name}' の直上に @spec FN-* タグがありません。"
                )
            # 内部I/F仕様IDタグの有無を判定します
            if any(sp.startswith("INT-") for sp in fn_specs):
                # 記録済み内部I/F仕様カウンタを加算します
                documented_code_ints += 1
            else:
                # 内部I/F仕様書未紐付エラーを追加します
                errors.append(
                    f"[TAG-UNDOCUMENTED-INT] {s_file.relative_to(repo_root).as_posix()}:{lineno} "
                    f"関数 '{fn_name}' の直上に @spec INT-* タグがありません。"
                )

    # 2. 順方向検査: 定義済み有効関数（FN-*）および内部I/F（INT-*）がすべて実装されているか検証します
    for missing_fn in sorted(active_fns - found_specs):
        # 実装欠落エラーを追加します
        errors.append(f"[TAG-UNIMPLEMENTED-FN] プログラム仕様書の関数 {missing_fn} に対する @spec タグがソースコードに存在しません。")
    # 内部I/F仕様書の有効IDがすべてソースコード上に存在するか検査します
    for missing_int in sorted(active_ints - found_specs):
        # 内部I/F実装欠落エラーを追加します
        errors.append(f"[TAG-UNIMPLEMENTED-INT] 内部I/F仕様書のI/F {missing_int} に対する @spec タグがソースコードに存在しません。")

    # 3. テストコード走査対象ファイルの探索
    test_patterns = ["tests/**/*.py", "tests/**/*.js"]
    # 走査対象テストファイルのリストを初期化します
    test_files: List[Path] = []
    # 各パターンに合致するファイルを収集します
    for pat in test_patterns:
        # パス一覧を取得します
        test_files.extend(repo_root.glob(pat))

    # 各テストファイルを検査します
    for t_file in sorted(set(test_files)):
        # ファイル内容をUTF-8で読み込みます
        text = t_file.read_text(encoding="utf-8")
        # @test タグを抽出します
        tests = PAT_TAG_TEST.findall(text)
        # 各testタグを検査します
        for tt in tests:
            # 見つかったテストタグ集合に追加します
            found_tests.add(tt)
            # 有効なテストIDに含まれない場合はエラーとします
            if tt not in valid_test_ids:
                # 未定義テストタグエラーを追加します
                errors.append(f"[TAG-DANGLING-TEST] {t_file.relative_to(repo_root)} の @test {tt} はテスト仕様書に定義されていません。")

    # 統計情報をまとめます
    stats = {
        "tagged_specs": len(found_specs),
        "tagged_tests": len(found_tests),
        "verified_fns": len(active_fns & found_specs),
        "verified_ints": len(active_ints & found_specs),
        "code_functions": total_code_fns,
        "documented_code_fns": documented_code_fns,
        "documented_code_ints": documented_code_ints,
    }
    # エラーリストと統計情報を返却します
    return errors, stats


# @spec FN-DOC-015 INT-DOC-015 verifyDocSyntaxFiles
# 設計図書の記述構文検査器 (verify_doc_syntax.py) を呼び出して構文違反を集計する関数です
def verify_doc_syntax_files(repo_root: Path) -> Tuple[List[str], Dict[str, int]]:
    # 同一ディレクトリの構文検査器のパスを組み立てます
    script = Path(__file__).resolve().parent / "verify_doc_syntax.py"
    # 構文検査器が存在しない場合はエラーとして返します
    if not script.is_file():
        # 検査器不在エラーと空の統計を返却します
        return ["[DOCSYN-MISSING] verify_doc_syntax.py が存在しません。"], {"doc_syntax_files": 0}
    # 構文検査器をモジュールとして読み込む仕様を作成します
    spec = importlib.util.spec_from_file_location("verify_doc_syntax", script)
    # モジュールオブジェクトを生成します
    module = importlib.util.module_from_spec(spec)
    # 構文検査器モジュールを実行して読み込みます
    spec.loader.exec_module(module)
    # docs配下を検査して結果をそのまま返却します
    return module.check_docs(repo_root / "docs", repo_root / "docs")


# @spec FN-DOC-016 INT-DOC-016 verifyAntigravityConfigs
# Antigravity 2.0 用のスキル (SKILL.md)・ルール・MCP設定の構文を検証する関数です
def verify_antigravity_configs(repo_root: Path) -> Tuple[List[str], int]:
    # 構文エラーリストを初期化します
    errors: List[str] = []
    # 検証したスキル・ルールファイル数をカウントする変数を初期化します
    checked_count = 0

    # 1. .agents/rules/ipa-process-gate.md の存在とサイズ上限（24KB未満）を検査します
    gate_rule = repo_root / ".agents" / "rules" / "ipa-process-gate.md"
    # ルールファイルが存在するか確認します
    if not gate_rule.is_file():
        # ルール不在エラーを記録します
        errors.append("[AGY-RULE-ERR] .agents/rules/ipa-process-gate.md が存在しません。")
    else:
        # 検査ファイル数をインクリメントします
        checked_count += 1
        # ファイルサイズ（バイト数）を取得します
        size_bytes = gate_rule.stat().st_size
        # Antigravityのルール上限（24,000バイト）を超えていないか検証します
        if size_bytes > 24000:
            # サイズ超過エラーを記録します
            errors.append(f"[AGY-RULE-SIZE] ipa-process-gate.md が24KB上限を超えています ({size_bytes} bytes)。")

    # 2. .agents/skills/*/SKILL.md のYAML Frontmatter構文検査を行います
    skills_dir = repo_root / ".agents" / "skills"
    # 必須スキル名のリスト（PBIオーケストレーターを含む6種のIPAスキル）を定義します
    required_skills = [
        "ipa-pbi-orchestrator",
        "ipa-requirements-analyst",
        "ipa-system-architect",
        "ipa-detail-designer",
        "ipa-qa-engineer",
        "ipa-traceability-validator",
    ]
    # 各必須スキルが存在するかチェックします
    for skill_name in required_skills:
        # SKILL.md のパスを構築します
        skill_path = skills_dir / skill_name / "SKILL.md"
        # ファイルが存在しない場合はエラーを記録します
        if not skill_path.is_file():
            # 不足スキルエラーを追加します
            errors.append(f"[AGY-SKILL-MISSING] 必須スキル定義が存在しません: .agents/skills/{skill_name}/SKILL.md")

    # 存在するすべての SKILL.md に対してYAML Frontmatterを検証します
    if skills_dir.is_dir():
        # SKILL.md をソート順で走査します
        for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
            # 検査ファイル数をインクリメントします
            checked_count += 1
            # ファイル内容をUTF-8で読み込みます
            content = skill_file.read_text(encoding="utf-8")
            # 先頭が --- で始まるYAML Frontmatterブロックを持つか正規表現で検査します
            fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", content)
            # Frontmatterが存在しない場合はエラーとします
            if not fm_match:
                # Frontmatter欠落エラーを追加します
                errors.append(f"[AGY-SKILL-FM] {skill_file.relative_to(repo_root)} に有効なYAML Frontmatterがありません。")
                # 次のファイルへ進みます
                continue
            # Frontmatter本文を取得します
            fm_body = fm_match.group(1)
            # name フィールドが定義されているか確認します
            name_match = re.search(r"^name:\s*([a-z0-9-]+)\s*$", fm_body, re.MULTILINE)
            # description フィールドが定義されているか確認します
            desc_match = re.search(r"^description:\s*(.+)$", fm_body, re.MULTILINE)
            # name が不正またはディレクトリ名と不一致の場合はエラーとします
            if not name_match or name_match.group(1) != skill_file.parent.name:
                # name不一致エラーを追加します
                errors.append(f"[AGY-SKILL-NAME] {skill_file.relative_to(repo_root)} の name がディレクトリ名 ({skill_file.parent.name}) と一致しません。")
            # description が存在しない場合はエラーとします
            if not desc_match:
                # description欠落エラーを追加します
                errors.append(f"[AGY-SKILL-DESC] {skill_file.relative_to(repo_root)} に description がありません。")

    # 3. .agents/mcp_config.json のJSON構文検査を行います
    mcp_cfg = repo_root / ".agents" / "mcp_config.json"
    # ファイルが存在するか確認します
    if not mcp_cfg.is_file():
        # mcp_config.json 不在エラーを追加します
        errors.append("[AGY-MCP-MISSING] .agents/mcp_config.json が存在しません。")
    else:
        # 検査ファイル数をインクリメントします
        checked_count += 1
        # JSONとしてパース可能か検証します
        try:
            # JSONファイルを読み込みます
            mcp_data = json.loads(mcp_cfg.read_text(encoding="utf-8"))
            # mcpServers キーが辞書として存在するか確認します
            if not isinstance(mcp_data.get("mcpServers"), dict):
                # スキーマ不正エラーを追加します
                errors.append("[AGY-MCP-SCHEMA] .agents/mcp_config.json に 'mcpServers' オブジェクトがありません。")
        except Exception as exc:
            # JSONパースエラーを追加します
            errors.append(f"[AGY-MCP-JSON] .agents/mcp_config.json のJSON構文エラー: {exc}")

    # 4. .agents/plugins/*/plugin.json および mcp_config.json の構文・環境変数罠検査を行います
    plugins_dir = repo_root / ".agents" / "plugins"
    # プラグインディレクトリが存在するか確認します
    if plugins_dir.is_dir():
        # 各プラグインディレクトリをソート順で走査します
        for plugin_dir in sorted(p for p in plugins_dir.iterdir() if p.is_dir()):
            # plugin.json のパスを組み立てます
            plugin_manifest = plugin_dir / "plugin.json"
            # plugin.json が存在するか確認します
            if not plugin_manifest.is_file():
                # マニフェスト欠落エラーを追加します
                errors.append(f"[AGY-PLUGIN-MISSING] {plugin_dir.relative_to(repo_root)} に plugin.json がありません。")
                # 次のプラグインへ進みます
                continue
            # 検査ファイル数をインクリメントします
            checked_count += 1
            # plugin.json をJSONとして解析します
            try:
                # マニフェストを読み込みます
                manifest_data = json.loads(plugin_manifest.read_text(encoding="utf-8"))
                # name フィールドがディレクトリ名と一致するか検証します
                if manifest_data.get("name") != plugin_dir.name:
                    # プラグイン名不一致エラーを追加します
                    errors.append(f"[AGY-PLUGIN-NAME] {plugin_manifest.relative_to(repo_root)} の name がディレクトリ名 ({plugin_dir.name}) と一致しません。")
            except Exception as exc:
                # マニフェストJSON構文エラーを追加します
                errors.append(f"[AGY-PLUGIN-JSON] {plugin_manifest.relative_to(repo_root)} のJSON構文エラー: {exc}")
            # プラグイン内の mcp_config.json パスを組み立てます
            plugin_mcp = plugin_dir / "mcp_config.json"
            # プラグインに mcp_config.json が存在する場合に検査します
            if plugin_mcp.is_file():
                # 検査ファイル数をインクリメントします
                checked_count += 1
                # mcp_config.json をJSONとして解析します
                try:
                    # プラグインMCP設定を読み込みます
                    pmcp_data = json.loads(plugin_mcp.read_text(encoding="utf-8"))
                    # mcpServers 辞書を取得します
                    p_servers = pmcp_data.get("mcpServers")
                    # mcpServers が辞書でない場合はエラーとします
                    if not isinstance(p_servers, dict):
                        # スキーマ不正エラーを追加します
                        errors.append(f"[AGY-PLUGIN-MCP-SCHEMA] {plugin_mcp.relative_to(repo_root)} に 'mcpServers' オブジェクトがありません。")
                    else:
                        # 各サーバー定義の環境変数マップを走査します
                        for srv_name, srv_cfg in p_servers.items():
                            # サーバー定義の env 辞書を取得します
                            srv_env = srv_cfg.get("env") if isinstance(srv_cfg, dict) else None
                            # env が辞書の場合に展開されないプレースホルダーを検査します
                            if isinstance(srv_env, dict):
                                # 各環境変数エントリを走査します
                                for env_key, env_val in srv_env.items():
                                    # ${env:...} 形式のリテラル混入を検出します
                                    if isinstance(env_val, str) and "${env:" in env_val:
                                        # リテラル環境変数罠エラーを追加します
                                        errors.append(f"[AGY-PLUGIN-ENV] {plugin_mcp.relative_to(repo_root)} ({srv_name}.env.{env_key}) に展開されない '${{env:...}}' 記述が含まれています。")
                except Exception as exc:
                    # プラグインMCP JSON構文エラーを追加します
                    errors.append(f"[AGY-PLUGIN-MCP-JSON] {plugin_mcp.relative_to(repo_root)} のJSON構文エラー: {exc}")

    # 5. Claude Code 用リポジトリルート .mcp.json の構文検査を行います
    claude_mcp = repo_root / ".mcp.json"
    # .mcp.json が存在する場合に検証します
    if claude_mcp.is_file():
        # 検査ファイル数をインクリメントします
        checked_count += 1
        # .mcp.json をJSONとして解析します
        try:
            # Claude MCP設定を読み込みます
            cmcp_data = json.loads(claude_mcp.read_text(encoding="utf-8"))
            # mcpServers キーが辞書として存在するか確認します
            if not isinstance(cmcp_data.get("mcpServers"), dict):
                # スキーマ不正エラーを追加します
                errors.append("[CLAUDE-MCP-SCHEMA] .mcp.json に 'mcpServers' オブジェクトがありません。")
        except Exception as exc:
            # JSONパースエラーを追加します
            errors.append(f"[CLAUDE-MCP-JSON] .mcp.json のJSON構文エラー: {exc}")

    # エラーリストと検査済みファイル数を返却します
    return errors, checked_count


# @spec FN-DOC-020 INT-DOC-020 verifyExplanationDocuments
# 全5種ドキュメントひな型およびレポート・ドラフト群の平易「解説」章を検証する関数です
def verify_explanation_documents(repo_root: Path) -> Tuple[List[str], int]:
    # 検出されたエラーのリストを初期化します
    errors: List[str] = []
    # 検査済みファイル件数カウンタを初期化します
    checked_count = 0
    # 共通解説章検査ロジックを含むスクリプトパスを組み立てます
    loop_script = repo_root / "scripts" / "autonomous_dev_loop.py"
    # スクリプトが存在しない場合はエラーを返却します
    if not loop_script.is_file():
        # スクリプト不在エラーを記録します
        return ["[EXP-VALIDATOR-MISSING] scripts/autonomous_dev_loop.py が存在しません。"], 0
    # 検査モジュール仕様を作成します
    loop_spec = importlib.util.spec_from_file_location("autonomous_dev_loop_exp", loop_script)
    # 検査モジュールオブジェクトを生成します
    loop_mod = importlib.util.module_from_spec(loop_spec)
    # 検査モジュールを実行して読み込みます
    loop_spec.loader.exec_module(loop_mod)

    # 1. 全5種ひな型ファイルの存在および構造を検査します
    template_targets = [
        # PBI標準テンプレートです
        (repo_root / "docs" / "templates" / "tpl_98_pbi_template.md", "pbi"),
        # PR標準テンプレートです
        (repo_root / ".github" / "pull_request_template.md", "pr"),
        # Issue完了コメント標準テンプレートです
        (repo_root / "docs" / "templates" / "tpl_95_issue_completion_comment.md", "issue-comment"),
        # 日報標準テンプレートです
        (repo_root / "docs" / "templates" / "tpl_96_daily_report.md", "daily-report"),
        # 週報標準テンプレートです
        (repo_root / "docs" / "templates" / "tpl_97_weekly_report.md", "weekly-report"),
    ]
    # 各ひな型を順番に検査します
    for tpl_path, doc_type in template_targets:
        # ひな型ファイルが存在しない場合はエラーとします
        if not tpl_path.is_file():
            # ひな型不在エラーを記録します
            errors.append(f"[EXP-TPL-MISSING] 必須テンプレートが存在しません: {tpl_path.relative_to(repo_root).as_posix()}")
            # 次のひな型へ進みます
            continue
        # 検査件数を加算します
        checked_count += 1
        # ひな型検査モードで検証を実行します
        res = loop_mod.validate_document_file(tpl_path, doc_type=doc_type, is_template=True)
        # 違反が見つかった場合はファイル名付きでエラーへ追加します
        for err in res.get("violations", []):
            # 違反メッセージを記録します
            errors.append(f"{err} ({tpl_path.relative_to(repo_root).as_posix()})")

    # 2. 実ドキュメント（日報・週報・存在時はPRおよびIssue完了コメントドラフト）を検査します
    real_targets: List[Tuple[Path, str]] = []
    # 日報ディレクトリパスを構築します
    daily_dir = repo_root / "docs" / "reports" / "daily"
    # 日報ディレクトリが存在する場合は全Markdownを収集します
    if daily_dir.is_dir():
        # 日報ファイル一覧を追加します
        real_targets.extend((p, "daily-report") for p in sorted(daily_dir.glob("*.md")))
    # 週報ディレクトリパスを構築します
    weekly_dir = repo_root / "docs" / "reports" / "weekly"
    # 週報ディレクトリが存在する場合は全Markdownを収集します
    if weekly_dir.is_dir():
        # 週報ファイル一覧を追加します
        real_targets.extend((p, "weekly-report") for p in sorted(weekly_dir.glob("*.md")))
    # PRおよびIssue完了コメントドラフトディレクトリパスを構築します
    drafts_dir = repo_root / "docs" / "reports" / "pr_drafts"
    # ドラフトディレクトリが存在する場合は生成済みPRおよび完了コメントを収集します
    if drafts_dir.is_dir():
        # PRドラフト一覧を追加します
        real_targets.extend((p, "pr") for p in sorted(drafts_dir.glob("PR_issue_*.md")))
        # Issue完了コメントドラフト一覧を追加します
        real_targets.extend((p, "issue-comment") for p in sorted(drafts_dir.glob("ISSUE_COMMENT_*.md")))

    # 各実ドキュメントを順番に検査します
    for doc_path, doc_type in real_targets:
        # 検査件数を加算します
        checked_count += 1
        # 実文書検査モードで検証を実行します
        res = loop_mod.validate_document_file(doc_path, doc_type=doc_type, is_template=False)
        # 違反が見つかった場合は相対パス付きでエラーへ追加します
        for err in res.get("violations", []):
            # 違反メッセージを記録します
            errors.append(f"{err} ({doc_path.relative_to(repo_root).as_posix()})")

    # 検出エラー一覧と検査件数を返却します
    return errors, checked_count


# @spec FN-DOC-017 INT-DOC-017 verifyCustomFiles
# カスタム指定されたファイル群に対するRTM検査を実行する関数です
def verify_custom_files(req_file: Path, design_file: Path, test_file: Path, rtm_file: Path) -> Tuple[List[str], Dict[str, int]]:
    # エラーリストを初期化します
    errors: List[str] = []
    # 汎用要件ID正規表現を定義します
    pat_req = re.compile(r"\bREQ-[A-Z0-9-]+\b")
    # 汎用モジュールID正規表現を定義します
    pat_mod = re.compile(r"\bMOD-[A-Z0-9-]+\b")
    # 汎用テストID正規表現を定義します
    pat_test = re.compile(r"\bTEST-[A-Z0-9-]+\b")

    # 各ファイルを読み込んでID集合を抽出します
    defined_reqs = extract_ids(req_file.read_text(encoding="utf-8"), pat_req)
    # 設計書からMOD ID集合を抽出します
    defined_mods = extract_ids(design_file.read_text(encoding="utf-8"), pat_mod)
    # テスト仕様書からTEST ID集合を抽出します
    defined_tests = extract_ids(test_file.read_text(encoding="utf-8"), pat_test)
    # RTMファイルを解析します
    rtm_map = parse_project_rtm(rtm_file.read_text(encoding="utf-8"))

    # 定義済みREQの前方追跡を検証します
    for req_id in sorted(defined_reqs):
        # RTMに未登録の場合をチェックします
        if req_id not in rtm_map:
            # エラーを追加します
            errors.append(f"[CUSTOM-RTM-ERR] 要件 {req_id} がRTMに存在しません。")
            # 次の要件へ進みます
            continue
        # MODまたはTESTが欠落している場合をチェックします
        if not rtm_map[req_id]["mods"] or not rtm_map[req_id]["tests"]:
            # エラーを追加します
            errors.append(f"[CUSTOM-RTM-ERR] 要件 {req_id} の MOD または TEST 紐付けが不足しています。")

    # 統計情報を返却します
    stats = {
        "req_count": len(defined_reqs),
        "mod_count": len(defined_mods),
        "test_count": len(defined_tests),
    }
    # エラーと統計を返します
    return errors, stats


# @spec FN-DOC-018 INT-DOC-018 verifyRtmMain
# メインエントリポイント関数を定義します
def main(argv: Optional[List[str]] = None) -> int:
    # コマンドライン引数パーサーを初期化します
    parser = argparse.ArgumentParser(description="IPA共通フレーム2013 × PBI駆動アジャイル 要件追跡マトリクス (RTM) & 構文検証ツール")
    # 検査モード選択オプションを追加します
    parser.add_argument("--mode", choices=["all", "docs", "code", "custom"], default="all", help="検証対象モード (デフォルト: all)")
    # 出力フォーマット選択オプションを追加します
    parser.add_argument("--format", choices=["text", "json", "markdown"], default="text", help="レポート出力形式 (デフォルト: text)")
    # カスタム検査用の要件ファイルパス引数を追加します
    parser.add_argument("--req-file", type=Path, help="カスタム検証用の機能要件ファイルパス")
    # カスタム検査用の設計ファイルパス引数を追加します
    parser.add_argument("--design-file", type=Path, help="カスタム検証用の詳細設計ファイルパス")
    # カスタム検査用のテスト仕様ファイルパス引数を追加します
    parser.add_argument("--test-file", type=Path, help="カスタム検証用のテスト仕様ファイルパス")
    # カスタム検査用のRTMファイルパス引数を追加します
    parser.add_argument("--rtm-file", type=Path, help="カスタム検証用のRTMファイルパス")

    # 引数を解析します
    args = parser.parse_args(argv)
    # スクリプト位置（.agents/skills/ipa-traceability-validator/scripts/verify_rtm.py）からリポジトリルートを解決します
    repo_root = Path(__file__).resolve().parents[4]

    # 全エラーを格納するリストを初期化します
    all_errors: List[str] = []
    # 全統計情報を格納する辞書を初期化します
    summary_stats: Dict[str, int] = {}

    # カスタムモードが選択された場合の処理を実行します
    if args.mode == "custom":
        # 4つのファイル引数がすべて指定されているか確認します
        if not (args.req_file and args.design_file and args.test_file and args.rtm_file):
            # 引数不足エラーを標準エラー出力に表示します
            print("エラー: --mode custom 時は --req-file, --design-file, --test-file, --rtm-file が必須です。", file=sys.stderr)
            # 終了コード2を返します
            return 2
        # カスタムファイル検証を実行します
        c_errors, c_stats = verify_custom_files(args.req_file, args.design_file, args.test_file, args.rtm_file)
        # エラーと統計を集約します
        all_errors.extend(c_errors)
        # 統計を更新します
        summary_stats.update(c_stats)

    # all または docs モードの場合に正本設計図書RTM検証を実行します
    defined_sets: Dict[str, Set[str]] = {}
    # docsまたはallモードを判定します
    if args.mode in ("all", "docs", "code"):
        # 正本設計図書RTM検証を呼び出します
        d_errors, d_stats, defined_sets = verify_project_docs_rtm(repo_root)
        # エラーリストへ追加します
        all_errors.extend(d_errors)
        # 統計辞書へ追加します
        summary_stats.update(d_stats)

    # all モードの場合に PBIバックログ検証を実行します
    if args.mode == "all":
        # RTMテキストを取得します
        rtm_doc = repo_root / "docs" / "05_traceability" / "01_traceability_matrix.md"
        # RTMテキストを読み込みます
        rtm_text = rtm_doc.read_text(encoding="utf-8") if rtm_doc.is_file() else ""
        # PBIバックログ検証を呼び出します
        p_errors, pbi_count = verify_pbi_backlog(repo_root, rtm_text, defined_sets)
        # エラーリストへ追加します
        all_errors.extend(p_errors)
        # 統計辞書へ追加します
        summary_stats["pbi_count"] = pbi_count

    # all または code モードの場合にソースコード追跡タグ検査を実行します
    if args.mode in ("all", "code"):
        # コード追跡タグ検証を呼び出します
        tag_errors, tag_stats = verify_code_trace_tags(repo_root, defined_sets)
        # エラーリストへ追加します
        all_errors.extend(tag_errors)
        # 統計辞書へ追加します
        summary_stats.update(tag_stats)

    # all または docs モードの場合に設計図書の記述構文検査を実行します
    if args.mode in ("all", "docs"):
        # 設計図書構文検査を呼び出します
        s_errors, s_stats = verify_doc_syntax_files(repo_root)
        # エラーリストへ追加します
        all_errors.extend(s_errors)
        # 統計辞書へ追加します
        summary_stats.update(s_stats)

    # all モードの場合に Antigravity 2.0 構成ファイルの構文検査を実行します
    if args.mode == "all":
        # スキル・ルール・MCP設定検査を呼び出します
        a_errors, checked_files = verify_antigravity_configs(repo_root)
        # エラーリストへ追加します
        all_errors.extend(a_errors)
        # 検査済み構成ファイル数を統計へ記録します
        summary_stats["agy_config_files"] = checked_files
        # 5種ひな型およびレポート・ドラフトの平易「解説」章検査を実行します
        e_errors, exp_checked = verify_explanation_documents(repo_root)
        # エラーリストへ追加します
        all_errors.extend(e_errors)
        # 検査済み解説章対象ファイル数を統計へ記録します
        summary_stats["explanation_checked_files"] = exp_checked

    # 合否ステータス文字列を決定します
    status_str = "PASS" if not all_errors else "FAIL"

    # JSON形式での出力が指定された場合の処理です
    if args.format == "json":
        # JSONオブジェクトを構築して標準出力へ表示します
        print(json.dumps({"status": status_str, "error_count": len(all_errors), "stats": summary_stats, "errors": all_errors}, ensure_ascii=False, indent=2))
    # Markdown形式での出力が指定された場合の処理です
    elif args.format == "markdown":
        # Markdown見出しを出力します
        print("# IPA × PBI駆動アジャイル トレーサビリティ (RTM) & 構文検証レポート")
        # 総合判定を出力します
        print(f"\n- **総合判定**: `{status_str}` (不整合・エラー件数: `{len(all_errors)}` 件)")
        # 統計テーブルのヘッダーを出力します
        print("\n| 検証項目 | 検出・検証数 |")
        # テーブル区切り行を出力します
        print("| :--- | :---: |")
        # 各統計値をテーブル行として出力します
        for k, v in summary_stats.items():
            # キーと値を整形して出力します
            print(f"| `{k}` | {v} |")
        # エラーがある場合は一覧を出力します
        if all_errors:
            # エラーセクション見出しを出力します
            print("\n## 検出された不整合一覧")
            # 各エラーを箇条書きで出力します
            for err in all_errors:
                # エラー行を出力します
                print(f"- {err}")
    # デフォルトのテキスト形式で出力する場合の処理です
    else:
        # ヘッダー区切り線を出力します
        print("=" * 72)
        # タイトルを出力します
        print(" IPA Common Frame 2013 x PBI-Driven Agile Traceability (RTM) Audit Report")
        # ヘッダー区切り線を出力します
        print("=" * 72)
        # 正本設計図書統計がある場合は表示します
        if "doc_req_count" in summary_stats:
            # 正本設計図書のREQ/MOD/INT/PRG/FN/TEST件数を表示します
            print(
                f" [Project RTM  ] REQ: {summary_stats['doc_req_count']} | MOD: {summary_stats['doc_mod_count']} "
                f"| INT: {summary_stats.get('doc_int_count', 0)} | PRG: {summary_stats.get('doc_prg_count', 0)} "
                f"| FN: {summary_stats['doc_fn_count']} | TEST: {summary_stats['doc_test_count']}"
            )
        # PBI統計がある場合は表示します
        if "pbi_count" in summary_stats:
            # PBI数を表示します
            print(f" [PBI Backlog  ] Verified PBIs: {summary_stats['pbi_count']}")
        # コード追跡タグ統計がある場合は表示します
        if "tagged_specs" in summary_stats:
            # 双方向（順方向・逆方向）の検証統計を表示します
            print(
                f" [Code Tags    ] @spec: {summary_stats['tagged_specs']} | @test: {summary_stats['tagged_tests']} "
                f"| Fwd FN/INT: {summary_stats['verified_fns']}/{summary_stats.get('verified_ints', 0)} "
                f"| Rev CodeFns(FN/INT): {summary_stats.get('documented_code_fns', 0)}/{summary_stats.get('documented_code_ints', 0)}/{summary_stats.get('code_functions', 0)}"
            )
        # 設計図書構文検査の対象件数がある場合は表示します
        if "doc_syntax_files" in summary_stats:
            # 構文検査の対象図書数を表示します
            print(f" [Doc Syntax   ] Verified Standard-Conforming Docs: {summary_stats['doc_syntax_files']}")
        # Antigravity構成検証件数がある場合は表示します
        if "agy_config_files" in summary_stats:
            # 検査済みスキル・ルール・MCPファイル数を表示します
            print(f" [Antigravity  ] Verified Config/Skill/Rule Files: {summary_stats['agy_config_files']}")
        # 平易解説章検証件数がある場合は表示します
        if "explanation_checked_files" in summary_stats:
            # 検査済み解説章対象ファイル数を表示します
            print(f" [Explanations ] Verified Templates & Reports: {summary_stats['explanation_checked_files']}")
        # 区切り線を出力します
        print("-" * 72)
        # エラーが0件の場合の成功メッセージを表示します
        if not all_errors:
            # 成功メッセージを出力します
            print(" RESULT: PASS (0 traceability breaks, 0 PBI/config syntax errors)")
            # フッター区切り線を出力します
            print("=" * 72)
        else:
            # 失敗メッセージとエラー件数を出力します
            print(f" RESULT: FAIL ({len(all_errors)} issues detected)")
            # 各エラー詳細を出力します
            for err in all_errors:
                # エラー項目をインデント付きで表示します
                print(f"   - {err}")
            # フッター区切り線を出力します
            print("=" * 72)

    # エラーがなければ終了コード0、エラーがあれば終了コード1を返します
    return 0 if not all_errors else 1


# スクリプトが直接実行された場合にmain関数を呼び出します
if __name__ == "__main__":
    # 終了コードを渡してプロセスを終了します
    sys.exit(main())
