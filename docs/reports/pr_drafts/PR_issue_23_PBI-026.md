## 1. 関連Issue / PBI
- 関連 Issue: Closes #23
- 関連 PBI: `docs/backlog/done/PBI-026_rebase_issue_23_narrative_storyline_pr.md`

## 2. 変更概要 (Summary of Changes)
- [PBI-026] Issue #23 の「聴衆疑問駆動型（全体結論起点 SCQA 展開・ページ間 Q&A 連鎖）ナラティブ章立て構成機能」を最新 `main`（`44aaa7b`）基準へ取り込み、ID 重複（`PBI-026`, `TEST-IT-008`, `TEST-ST-018`）と設計図書 7 ファイルの競合を解消して PR 作成可能状態を整備しました。
- `.agents/skills/marp-slides/SKILL.md`、`.agents/skills/marp-slides/references/slide_patterns.md`、`.agents/skills/marp-slides/examples/sample_deck_payload.json`、`prompts/mcp_slide_generator.md` を更新しました。
- `tests/test_narrative_storyline_skill.py` を追加し、要件・基本設計・詳細設計・テスト仕様・テスト成績書・RTM を差分更新しました。

## 3. 変更種別 (Type of Change)
- [x] `feat`: 新機能の追加
- [x] `docs`: ドキュメント・設計書の更新
- [x] `test`: テストコード・テスト仕様の追加/修正

## 4. 検証内容・エビデンス (Verification)
- [x] TypeScript ビルド検証: `docker compose run --rm app npm run build` (エラー0件)
- [x] 全自動テスト検証: `docker compose run --rm app python3 -m unittest discover -s tests -p "test_*.py"` (全件合格)
- [x] RTM トレーサビリティ検証 (設計・実装変更時): `docker compose run --rm app python3 .agents/skills/ipa-traceability-validator/scripts/verify_rtm.py` (断絶0件・構文違反0件)

## 5. コントリビューター確認事項 (Contributor Checklist)
- [x] **プライバシー保護**: コミット履歴や変更差分にホスト固有の絶対パス（`/home/...`, `C:\path\to\...` 等）が含まれていないこと
- [x] **機密保護**: APIキー、パーソナルアクセストークン（PAT）、パスワード等の機密情報が含まれていないこと
- [x] **コーディング規約**: すべての新規・修正コードに「全行直上平易コメント」が付与されていること（`docs/00_project_charter/02_coding_standards.md` 準拠）
- [x] **Living Documentation**: 影響する設計書（`docs/`）の差分更新が完了していること
- [x] **Git Author**: 適切なGitコミッター名・メールアドレス（プライバシー保護目的の場合はGitHubのnoreplyメール推奨）が設定されていること
