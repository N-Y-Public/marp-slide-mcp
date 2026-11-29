---
name: marp-slides
description: Create, edit, inspect, and export presentation slides using Marp and the `marp-slide-mcp` MCP server tools (or direct Markdown fallback). Use when the user requests generating slide decks, inserting/updating/deleting slides, updating deck themes/settings, or converting documents/research into MBB-style professional Marp presentations.
---

# Marp Slides Skill

This skill provides comprehensive instructions and best practices for creating, modifying, and exporting high-quality presentation slides using the `marp-slide-mcp` MCP server tools and the corporate consulting theme (`themes/*.css`, defaulting to `themes/business-slide-theme.css`).

## Overview

The presentation workflow follows the **MBB (McKinsey, BCG, Bain) consulting standard**:
- **One Slide, One Message ("ワンスライド・ワンメッセージ")**: Focus on a single core takeaway per slide, with the body and charts strictly supporting that claim.
- **Pyramid Principle / Conclusion First**: Lead with the key claim in the dedicated message band.
- **Listener-Question-Driven Narrative Storyline ("聴衆疑問駆動型ナラティブ章立て・Q&A連鎖")**:
  - **Macro Narrative (Governing Thought + SCQA Progression)**: Never organize slides in writer-centric chronological order, effort/struggle order ("作業順・苦労順"), or disconnected feature catalogs. State the overarching conclusion (**Governing Thought / Core Message**) at the very beginning (Executive Summary), then structure chapters (`sectionDivider`) and slide sequence around the macro questions naturally arising in the listener's mind: **Why** (background, problem severity, root cause) $\rightarrow$ **What** (solution overview, comparison of alternatives) $\rightarrow$ **How** (architecture, mechanism, implementation plan) $\rightarrow$ **Impact** (quantitative ROI, risk mitigation, next steps).
  - **Micro Q&A Chaining (Page $N \rightarrow$ Page $N+1$)**: Between any two consecutive slides, identify the **Implicit Listener Question** triggered by reading Page $N$'s `claim` and `bodyContent` (e.g., *"Why can't existing methods solve this?"*, *"How does the proposed architecture actually work?"*, *"How will migration risks and costs be controlled?"*), and formulate Page $N+1$'s `claim` as the direct **Answer** to that question. Maintain a logical, objective business consulting tone (never novelistic or emotional prose).
- **Structured Content**: Utilize 2-column comparisons, image grids, Mermaid diagrams, tables, and code blocks rather than unstructured text walls.
- **Dual-Mode Execution**:
  1. **MCP Mode (Recommended & Default)**: Programmatic deck creation, master JSON management, and automated HTML/PDF compilation via `marp-slide-mcp`.
  2. **Direct Markdown Fallback**: Direct Markdown authoring in `slides/` with CLI/container compilation when MCP is unavailable or when raw files are requested.

---

## Core Workflow

```mermaid
flowchart TD
    A[User Request / Topic / Document] --> B["1. Analyze Governing Thought & Design Q&A Narrative Outline"]
    B --> C{marp-slide-mcp Available?}
    
    C -- Yes (Primary) --> D[2A. Generate Deck via MCP Tool]
    D --> E[3A. Review & Verify Rendered Artifacts in output/]
    E --> F{Iterative Edits Needed?}
    F -- Update Slide --> G[Call update_slide]
    F -- Add Slide --> H[Call insert_slide]
    F -- Remove Slide --> I[Call delete_slide]
    F -- Settings --> J[Call update_deck_settings]
    F -- Approved --> K[Done]
    G --> E
    H --> E
    I --> E
    J --> E

    C -- No / Manual Mode --> L[2B. Write Markdown directly to slides/]
    L --> M[3B. Compile via Docker / npm script]
    M --> K
```

### Step 1: Analyze & Outline (Listener-Question-Driven Narrative Design)
1. **Define the Governing Thought (Core Message)**:
   - Synthesize the single most important conclusion of the entire presentation and place it on the opening Executive Summary / Introduction slide (`normalSlides[0].claim`).
2. **Structure Macro Chapters via Listener Questions (`Why -> What -> How -> Impact`)**:
   - Reject writer-centric ordering (chronological work logs, order of difficulty, or flat feature lists).
   - Organize chapters (using `sectionDivider` slides where helpful) along the listener's natural cognitive progression:
     - **Conclusion (Governing Thought)**: What is the overarching recommendation and expected outcome?
     - **Why (Situation & Complication)**: Why is this urgent now, and why do current approaches fail?
     - **What (Strategic Solution & Evaluation)**: What is the chosen solution, and why is it superior to alternatives?
     - **How (Architecture & Execution Plan)**: How does the mechanism work, and how will it be implemented step by step?
     - **Impact (ROI, Risk Mitigation & Next Steps)**: What are the quantitative benefits, how are risks controlled, and what decision is needed today?
3. **Chain Micro Slides via Page-to-Page Q&A (`Question-Answer Chaining`)**:
   - For every transition from Page $N$ to Page $N+1$:
     1. Read Page $N$'s `claim` and supporting `bodyContent`.
     2. Identify the **Implicit Listener Question ($Q_N$)** that naturally arises in the audience's mind after seeing Page $N$.
     3. Write Page $N+1$'s `claim` as the direct, conclusion-first **Answer ($A_N$)** to $Q_N$.
   - See [Slide Patterns & Best Practices](./references/slide_patterns.md) for Bad vs. Good storyline comparison tables and Q&A chaining examples.
4. **Determine Aspect Ratio & Theme**:
   - `4:3` (Default, 960x720): Standard projector, document/print format.
   - `16:9` (Wide, 1280x720): Modern widescreen display, PC presentation, wide tables or 2-column layouts.
   - Select an appropriate theme color (e.g., Corporate Navy `#1f497d`, Forest Green `#2e7d32`, Crimson `#881b34`, Dark Slate `#2c3e50`).
5. **Select Optimal Visual Layout per Slide**:
   - Allocate 1 core claim per slide and choose the most effective body layout (`bodyContent`, `twoColumns`, `imageGrid`, Mermaid, or Table) to prove that slide's claim.

---

### Step 2A: Generate Slide Deck via MCP (Primary Route)
When `marp-slide-mcp` is active in the environment, call `generate_slide_deck` (via `call_mcp_tool` with `ServerName: "marp-slide-mcp"` or direct tool call):

```json
{
  "filenamePrefix": "proposal",
  "size": "16:9",
  "themeColor": "#1f497d",
  "logoPath": "../slides/N-Y-Public_Logo.jpg",
  "titleSlide": {
    "mainTitle": "次世代プラットフォーム戦略構想",
    "subTitle": "デジタル変革による事業成長のロードマップ",
    "bookNo": "DOC-2026-001",
    "author": "戦略推進部 / 担当者名",
    "date": "2026年9月1日",
    "copyright": "© 2026 N-Y-Public",
    "confidentiality": "CONFIDENTIAL"
  },
  "normalSlides": [
    {
      "pageTitle": "エグゼクティブサマリ",
      "claim": "市場拡大の好機を捉え、向こう3年でデジタル基盤刷新と収益多角化を同時達成する",
      "chartTitle": "戦略の全体像と期待効果",
      "twoColumns": {
        "leftContent": "### 現状の課題\n- レガシーシステムの維持コスト増大\n- 部門間データ分断による意思決定遅延\n- 新規サービス立ち上げリードタイムの長期化",
        "rightContent": "### 推進施策\n- **クラウドネイティブ基盤移行**\n- **全社データレイク統合**\n- **APIファーストによるアジャイル開発**"
      },
      "source": "出所: 社内戦略検討ワーキンググループまとめ"
    }
  ]
}
```

#### Verification & Iteration with MCP
- Artifacts generated: `output/<slideId>.json`, `.md`, `.html`, `.pdf`.
- Use granular tools for subsequent edits:
  - **`get_slide_deck`**: Inspect current slide structure and page numbers.
  - **`update_slide`**: Update title, claim, or body of page `N` (`targetPageNumber >= 2`).
  - **`insert_slide`**: Insert a new slide after page `N` (`insertAfterPage >= 1`).
  - **`delete_slide`**: Delete page `N` (`targetPageNumber >= 2`).
  - **`update_deck_settings`**: Update theme color, size ratio, logo path, or title slide metadata.
  - **`export_to_pdf`**: Re-export PDF from `fileId` or custom Markdown path.
  - **`export_to_pptx`**: Export native editable PowerPoint (`.pptx`) from `fileId` or custom Markdown path.

---

### Step 2B: Direct Markdown Fallback (When MCP is Unavailable)
If the MCP server is not registered in the host agent environment or the user asks to save raw files under `slides/`:

1. Identify the active CSS theme in `themes/` (default: `themes/business-slide-theme.css`).
2. Create dedicated directory `slides/<deck_name>/` and author `slides/<deck_name>/<deck_name>.md` with frontmatter, style imports (`@import '../../themes/business-slide-theme.css'`), and anchor headings (see [Theme Guidelines](./references/theme_guidelines.md)).
3. Compile inside Docker sandbox container:
   ```bash
   docker exec -u node -w /workspaces/Marp <container_id> npm run build:pdf
   ```
   Or export via Marp CLI directly:
   ```bash
   docker exec -u node -w /workspaces/Marp <container_id> npx @marp-team/marp-cli slides/<deck_name>/<deck_name>.md --theme-set themes/business-slide-theme.css --pdf --allow-local-files -o slides/<deck_name>/<deck_name>.pdf
   ```

---

## Layout Rules & Constraints Quick Reference

| Element | Heading Anchor | Character / Line Guidelines | Notes |
| :--- | :--- | :--- | :--- |
| **Page Title** | `# ページタイトル` | **40–60 chars** (1–2 lines) | Top-left aligned. Subtitle/badge style supported. |
| **Page Claim** | `## ページ主張` | **Max 250 chars** (3–5 bullet lines) | Displayed in upper gray band. Can omit in `wide-content`. |
| **Chart Title** | `### 主張補足タイトル` | **Max 60 chars** (1 line) | Section header placed directly above the body area. |
| **Body Content** | `#### 本文` | **Max 1,500 chars** (10–15 lines) | Supports text, bullets, 2-column, image grid, Mermaid, tables, code. |
| **Source / Footnote**| `##### 図表出典` | **Max 100 chars** (1 line) | Bottom-right aligned above footer. |
| **Copyright** | `###### コピーライト` | Default: `© 2026 N-Y-Public` | Bottom-left footer. |
| **Confidentiality** | `###### 機密指定` | Default: `CONFIDENTIAL` | Bottom-right footer. |

> [!IMPORTANT]
> The theme uses Markdown headings purely as **positioning anchors**. The text of `# ...` is hidden by CSS. The actual text must be placed on the line immediately following the anchor heading.

---

## Portability & Theme Discovery

- **Theme Naming**: The standard theme is located in `themes/` (e.g. `themes/business-slide-theme.css`). Agents and users can inspect `themes/*.css` to adapt the `@import` path and `theme:` name accordingly.
- **Client Agnostic**: In addition to Antigravity, this skill and the underlying MCP server work with any MCP-compatible environment (Claude Desktop, Cursor, etc.). See [MCP Tools Reference](./references/mcp_tools.md) for configuration snippets.

---

## Detailed References

For comprehensive documentation, consult the following references:
- **[Theme & Layout Guidelines](./references/theme_guidelines.md)**: Deep dive into CSS mechanics, classes, sizing, anchor mappings, and direct Markdown templates.
- **[MCP Tools Reference](./references/mcp_tools.md)**: Full parameter schemas, constraints, client configuration examples, and call samples for all 7 MCP tools.
- **[Slide Patterns & Best Practices](./references/slide_patterns.md)**: Ready-to-use patterns for 2-column layouts, image grids, Mermaid diagrams, tables, and conversation cards.
- **[Sample Payload Example](./examples/sample_deck_payload.json)**: Complete multi-slide JSON payload for `generate_slide_deck`.
