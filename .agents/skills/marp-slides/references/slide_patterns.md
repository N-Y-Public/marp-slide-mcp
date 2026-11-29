# Slide Design Patterns & Best Practices

This document provides reusable JSON structural patterns and **Listener-Question-Driven Narrative Storyline (`SCQA` & `Q&A Chaining`)** guidelines for the `marp-slide-mcp` tools.

---

## Narrative Storyline & Question-Answer Chaining (`SCQA` & `Q&A Chaining`)

High-impact consulting presentations maintain **One Slide, One Message** within each slide while connecting slides across the deck using **Listener-Question-Driven Narrative Flow** rather than writer-centric work order.

### 1. Macro Narrative Structure (`Governing Thought` + `Why -> What -> How -> Impact`)
1. **Opening Governing Thought (Executive Summary)**: State the single overarching conclusion of the entire deck on the first content slide.
2. **Macro Chapter Flow**: Group slides (using `sectionDivider` chapters for multi-section decks) around the sequence of macro questions triggered in the listener's mind:
   - **Why (Background & Root Cause)**: *Why is this conclusion necessary, and why can't we keep the status quo?*
   - **What (Solution & Comparative Evaluation)**: *What is the proposed solution, and why is it better than other options?*
   - **How (Architecture & Implementation Roadmap)**: *How does the solution work technically and operationally?*
   - **Impact (Quantitative ROI & Risk Mitigation)**: *What concrete business value does it deliver, and how are transition risks controlled?*

### 2. Micro Page-to-Page Q&A Chaining Protocol (`Page N -> Implicit Question -> Page N+1 Claim`)
For every consecutive pair of slides (Page $N$ and Page $N+1$):
- **Step A**: Inspect Page $N$'s `claim` and supporting `bodyContent`.
- **Step B**: Formulate the **Implicit Listener Question ($Q_N$)** that a skeptical decision-maker naturally asks after reading Page $N$.
- **Step C**: Write Page $N+1$'s `claim` as the direct, conclusion-first **Answer ($A_N$)** to $Q_N$.

### 3. Storyline Comparison: Writer-Centric (Bad例) vs. Listener-Question-Driven (Good例)

| Aspect | Writer-Centric Anti-Pattern (Bad例: 書き手目線の作業順・カタログ羅列) | Listener-Question-Driven Narrative (Good例: 聴衆疑問駆動のQ&A連鎖) |
| :--- | :--- | :--- |
| **Opening Slide** | Starts with generic background history or agenda definitions without stating the conclusion. | Opens with the **Governing Thought** (Executive Summary) stating the final recommendation and quantitative target. |
| **Chapter Ordering** | Ordered by the author's chronological work log, effort spent ("苦労順"), or system component catalog. | Ordered by the listener's cognitive questions: **Why** (Problem) $\rightarrow$ **What** (Solution) $\rightarrow$ **How** (Mechanism) $\rightarrow$ **Impact** (ROI & Risk). |
| **Page $N \rightarrow N+1$ Transition** | Disconnected topics ("Next, here is Feature B..."). The audience must guess why the slide is being shown. | **Q&A Chaining**: Page $N$ raises a natural question in the listener's mind; Page $N+1$'s `claim` directly answers that question. |
| **Tone & Style** | Either dry specification dumps or overly emotional/novelistic storytelling. | Logical, evidence-backed MBB consulting prose where narrative momentum comes purely from Question $\rightarrow$ Answer alignment. |

### 4. Concrete Multi-Slide Q&A Chaining Example

| Page | Slide Role / Title | `claim` (Answer to Previous Page's Question) | Supporting Body Summary | Implicit Listener Question Triggered ($Q_N \rightarrow$ Next Page) |
| :---: | :--- | :--- | :--- | :--- |
| **P.2** | **Executive Summary**<br>(Governing Thought) | 全社業務プロセスのAI自律化とデータ基盤統合により、3年で営業利益率+4.5ptを達成する | 3大推進柱と2028年度定量目標（利益率12.7%、工数12万時間削減） | **Q1 (Why)**: *「目標は魅力的だが、なぜ現行システムの延長では達成できないのか？根本課題は何か？」* |
| **P.3** | **現状の構造的課題**<br>(Why / Complication) | 事業部ごとのサイロ化DBと手動バッチ連携が意思決定遅延と保守費高騰の根本原因である | As-Isの部門分断構造と年間保守工数浪費の内訳データ | **Q2 (What)**: *「そのサイロ化を解消するために、具体的にどのようなアーキテクチャへ刷新するのか？」* |
| **P.4** | **ターゲットアーキテクチャ**<br>(What / Solution) | クラウドネイティブ統合データレイクとMCPエージェント連携により、俊敏性と統制を両立する | 顧客接点・イベントハブ・統合データレイクの3層システム構成図 | **Q3 (Why this option?)**: *「他社パッケージやスクラッチ開発と比べて、なぜその基盤構成が最適と言えるのか？」* |
| **P.5** | **ソリューション比較評価**<br>(What / Justification) | 導入速度・3年累計TCO・AI親和性の総合評価において、オープン標準統合基盤が最適である | 提案基盤 vs 従来型パッケージ vs スクラッチ開発の4軸評価マトリクス | **Q4 (How & Risk)**: *「優位性は理解したが、業務を止めずにどうやって移行し、リスクをどう抑えるのか？」* |
| **P.6** | **段階的移行計画とリスク対策**<br>(How & Impact) | 3フェーズの段階的移行と並行稼働ゲート統制により、業務停止ゼロで2028年度の本番完遂を実現する | Phase 1〜3の移行ロードマップとフォールバック統制策 | *(Listener's key questions resolved $\rightarrow$ Ready for decision approval)* |

---

## Pattern 1: 2-Column Comparison (`twoColumns`)

Used for As-Is vs To-Be comparisons, architecture vs implementation, or contrasting alternatives.

```json
{
  "pageTitle": "現行課題と目指すべき姿の比較",
  "claim": "個別最適化されたサイロ型システムから、全社統合API基盤への移行により運用負荷を半減させる",
  "chartTitle": "システムアーキテクチャの変革ロードマップ",
  "twoColumns": {
    "leftContent": "### As-Is（現状の課題）\n- 各事業部でデータベースが分散・サイロ化\n- バッチ連携中心でリアルタイム連携が不可\n- 保守運用要員が分散し属人化が深刻",
    "rightContent": "### To-Be（目指すべき姿）\n- **統合データレイク & イベント駆動基盤**\n- **REST / GraphQL APIによるリアルタイム連携**\n- **IaC & CI/CD自動化による共通プラットフォーム化**"
  },
  "source": "出所: ITアーキテクチャ刷新検討会 調査資料"
}
```

---

## Pattern 2: Multi-Image Grid (`imageGrid`)

Used for comparing multiple visual assets, UI mockups, or analytical charts side-by-side with captions.

```json
{
  "pageTitle": "主要KPIの推移と改善実績",
  "claim": "新規施策導入後、アクティブユーザー率とコンバージョン率が前年同期比で大幅に伸長",
  "chartTitle": "月次主要指標の推移グラフ（2025Q1〜2026Q2）",
  "imageGrid": [
    {
      "imagePath": "../slides/sample.svg",
      "caption": "MAU（月間アクティブユーザー数）推移",
      "alt": "MAU推移グラフ"
    },
    {
      "imagePath": "../slides/normal_page_demo.svg",
      "caption": "CVR（有料プラン転換率）推移",
      "alt": "CVR推移グラフ"
    }
  ],
  "source": "出所: マーケティング分析ダッシュボード集計値"
}
```

---

## Pattern 3: Mermaid Diagrams (`mermaid-sm`)

Used for system workflows, state machines, sequence diagrams, and architecture flows.

```json
{
  "pageTitle": "自動化パイプラインの全体フロー",
  "claim": "イベントトリガーからデプロイ・通知までを完全自律化し、リードタイムを90%削減",
  "chartTitle": "CI/CD & MCP エージェント連携フロー",
  "classes": ["mermaid-sm"],
  "bodyContent": "```mermaid\nflowchart LR\n    User([ユーザー要求]) --> Agent[Antigravity エージェント]\n    Agent --> MCP[Marp MCP サーバー]\n    MCP --> Engine[Marp CLI / Puppeteer]\n    Engine --> Output[(PDF / HTML / MD)]\n    Output --> Notify[ユーザー完了通知]\n```",
  "source": "作成: 開発チーム技術仕様書"
}
```

---

## Pattern 4: Structured Data Table (`table-sm`)

Used for multi-dimensional comparison matrices, evaluation criteria, or schedules.

```json
{
  "pageTitle": "ソリューション比較評価",
  "claim": "機能要件、セキュリティ、コストの総合評価において、プランBが最適と判断",
  "chartTitle": "選定候補ツールの機能・コスト比較マトリクス",
  "classes": ["table-sm"],
  "bodyContent": "| 評価項目 | 従来手法 (Plan A) | 提案手法 (Plan B) | 外部SaaS (Plan C) |\n| :--- | :--- | :--- | :--- |\n| **導入初期費用** | 低（既存資産流用） | 中（基盤構築） | 高（初期ライセンス） |\n| **運用月額コスト** | 高（人的工数依存） | **極小（自動化）** | 中（サブスクリプション） |\n| **セキュリティ** | △（個別管理） | **◎（統制ポリシー適用）** | ○（クラウド標準） |\n| **カスタマイズ性** | ×（レガシー制約） | **◎（OSSベース拡張）** | △（API制約） |",
  "source": "出所: ベンダー選定委員会 評価結果"
}
```

---

## Pattern 5: Wide Content Deep Dive (`wide-content`)

Used when you need maximum vertical space for complex diagrams or detailed data without a claim band.

```json
{
  "pageTitle": "データモデリング ER図詳細",
  "claim": " ",
  "chartTitle": "エンティティ関係図（受注・在庫・決済ドメイン）",
  "classes": ["wide-content", "mermaid-sm"],
  "bodyContent": "```mermaid\nerDiagram\n    CUSTOMER ||--o{ ORDER : places\n    ORDER ||--|{ ORDER_ITEM : contains\n    PRODUCT ||--o{ ORDER_ITEM : ordered_in\n    ORDER ||--|| PAYMENT : paid_by\n```"
}
```

---

## Pattern 6: Conversation / Voice of Customer (`conversation-content`)

Used for stakeholder interviews, customer feedback quotes, or persona debates.

```json
{
  "pageTitle": "ユーザーインタビューから得られた示唆",
  "claim": "操作性の複雑さと処理速度の遅延が、既存ユーザーの最大の離脱要因となっている",
  "chartTitle": "利用部門からの主なフィードバック抜粋",
  "classes": ["conversation-content"],
  "bodyContent": "- **営業企画部 A氏**\n  初期設定の手順が多すぎて、新入社員への教育コストが非常に重い。\n- **情報システム部 B氏**\n  ログの追跡性が低く、障害発生時の原因究明に丸一日かかってしまう。\n- **経営企画部 C氏**\n  リアルタイムに集計データが閲覧できず、月次報告の準備に時間が取られている。"
}
```
