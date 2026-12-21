# 🦉 Paper Memory 論文記憶庫

> 論文導讀 × 個人知識圖譜：用 Claude Code 原生 harness（CLAUDE.md＋Skills＋幾支 Python 小工具）打造的論文學習 workflow。

**🌐 Demo 網站：<https://xxuan14.github.io/paper-memory/>**
（首頁有論文庫、互動知識圖譜和 Ask Me；每篇論文是一份手帳風翻頁簡報）

原始專案：[imjimmylol/paper-memory](https://github.com/imjimmylol/paper-memory)。此版本合併原作者的新版圖譜、查筆記與 MCP 功能，並加入 Cash Windfalls 學習筆記。

---

## 1. 這個專案在做什麼

讀論文有三個痛點：**讀不懂、讀完就忘、論文之間的關係看不見**。這個專案分成三個模組，對應這三個痛點：

| 模組 | 功能 | 產出 |
|---|---|---|
| **Feature 1 陌生論文導讀** | 丟一篇 PDF，AI 協助釐清 core idea／research method／story line／takeaway／contribution。有兩種模式：**學習**（一步一步引導）和**直接輔助**（AI 直接整理）。每句都附原文出處，類似 NotebookLM | `vault/papers/<slug>.md` |
| **Feature 2 個人知識庫** | memory 直接就是 Obsidian 筆記，論文 ↔ 概念 ↔ 論文 雙向連結 | `vault/` |
| **Feature 3 跨論文脈絡（Ask Me）** | 依 `builds_on`／`concepts` 建立圖譜，可以問某個議題的發展史和引用關聯。可以在網頁查筆記，也可以用 Claude Code／Codex 問（§7） | `docs/index.html`、`tools/mcp_server.py`、`Dockerfile` |

```mermaid
flowchart LR
    PDF["📥 丟進 inbox/<br/>說「處理 inbox」"] --> F1
    subgraph F1["Feature 1｜導讀（skill: paper-reading）"]
        direction TB
        C["pdf2chunks.py<br/>切段＋段落 id"] --> M{"選模式"}
        M -->|學習| L["一題一題引導<br/>我答 → AI 回饋"]
        M -->|直接輔助| A["AI 直接整理五問"]
        L --> R["retrieve.py<br/>BM25 找原文出處"]
        A --> R
    end
    F1 --> MEM["memory.md<br/>重點＋原文＋討論紀錄"]
    MEM --> F2["Feature 2｜Obsidian vault<br/>[[論文]] ↔ [[概念]]"]
    MEM --> WEB["導讀翻頁簡報<br/>（skill: paper-page）<br/>GitHub Pages"]
    F1 -->|check 通過| ARC["papers/&lt;slug&gt;/paper.pdf<br/>自動歸檔"]
    F2 --> F3["Feature 3｜Ask Me<br/>首頁圖譜・查筆記<br/>MCP（Docker）→ Claude Code／Codex"]
```

## 2. NotebookLM 式引用：每一句都能回到原文

```mermaid
flowchart LR
    P["PDF 第 3 頁<br/>第 2 段"] -->|pdf2chunks| J["chunks.jsonl<br/>id: p3-c2"]
    J -->|retrieve.py| Q["BM25 top-k"]
    Q --> MD["memory.md<br/>&gt; '…' ^p3-c2<br/>[[#^p3-c2|p.3]]"]
    MD -->|sources.py| H["簡報上的 📄 p.3<br/>hover 看原文・點擊跳轉"]
    J -. 逐字比對 .-> CK{{"check.py"}}
    MD -.-> CK
    H -.-> CK
```

- `chunks.jsonl` 是**唯一的引用來源**，每個段落都有一個 id（`p3-c2` = 第 3 頁第 2 段）。
- memory 用 Obsidian 的 block id（`^p3-c2`）標原文，正文用 `[[#^p3-c2|p.3]]` 引用，點了就能跳過去。
- 網頁上的 📄 chip 滑過去可以看原文，點一下會跳到「原文關鍵段落」頁並高亮。
- `check.py` 會把 memory 和網頁上的**每一段引文**都拿去和 chunk 逐字比對，對不上就不算完成。

## 3. 學習模式 vs 直接輔助

| | 🎓 學習模式（learn） | ⚡ 直接輔助（assist） |
|---|---|---|
| 適合 | 想真的學會這篇 | 趕時間、先抓全貌 |
| AI 的角色 | 家教：一次問一題，給提示不給答案 | 助教：直接整理好五個重點 |
| 過程 | 我回答 → AI 找證據給回饋 → 確認後再進下一題 | AI 下 query → 檢索 → 回答，我再追問 |
| 引用 | 每個主張都附原文出處 | 同左 |
| 討論紀錄 | 照實記下我的回答和 AI 的回饋 | 記下 query 和命中的段落 |

## 4. 用 `CLAUDE.md` 把產出規格化（本專案的核心）

[`CLAUDE.md`](CLAUDE.md) 是給 AI 的規格書，讓每一篇論文都產出**同一種格式**的 memory 和網頁：

1. **Memory schema**：
   - frontmatter 欄位固定（`concepts`、`builds_on` 就是知識圖譜的節點和邊）。
   - 8 個章節的順序固定。
   - 引用格式固定。
2. **簡報規格**：
   - 11 張 slide 的順序固定：cover → roadmap → core → method → story → takeaway → contribution → quotes → dialogue → links → end。
   - 只能用 `deck.css` 定義的元件；視覺規格（元件、色票、版面限制、SVG 畫法）拆成 skill `paper-memory2-web`。
3. **鐵則**：
   - 不捏造引文。
   - 每個主張都有出處。
   - 討論紀錄只記真實發生的事。
4. **完成定義**：`python tools/check.py <slug>` 必須 0 error。

```mermaid
flowchart TB
    S["CLAUDE.md（規格：寫什麼、頁面結構）"] --> K1["skills/paper-reading（流程：怎麼導讀）"]
    S --> K2["skills/paper-page（流程：怎麼做網頁）"]
    K2 --> K3["skills/paper-memory2-web（風格：網頁長什麼樣）"]
    K1 --> T["tools/*.py（工具：切段・檢索・填引用・建首頁）"]
    K2 --> T
    T --> V["check.py（驗證：0 error 才算完成）"]
```

## 5. 目錄結構

```
├── CLAUDE.md                  ★ 規格書（Claude Code 自動讀取）
├── AGENTS.md                  Codex 相容入口 → 指向 CLAUDE.md
├── .mcp.json                  Claude Code 的 MCP 設定（不用 Docker 時）
├── Dockerfile                 把 MCP server 包成 image（不含論文全文）
├── inbox/                     📥 放論文的入口（PDF 不進 repo）
├── .claude/skills/
│   ├── paper-inbox/SKILL.md   處理 inbox：逐篇導讀 → 完成後歸檔
│   ├── paper-reading/SKILL.md 導讀：五問、兩種模式、寫 memory
│   ├── paper-page/SKILL.md    memory → 翻頁簡報
│   └── paper-memory2-web/SKILL.md  手帳風網頁視覺規格
├── tools/
│   ├── inbox.py               列出 inbox／check 通過後歸檔到 papers/
│   ├── pdf2chunks.py          PDF → 段落 chunks（PyMuPDF）
│   ├── retrieve.py            BM25 檢索（純 Python）
│   ├── sources.py             自動填簡報的引用原文
│   ├── build_index.py         產生首頁＋papers.json
│   ├── graph.py               把論文 ↔ 概念排成首頁的知識圖譜（build_index 會呼叫）
│   ├── mcp_server.py          MCP server：讓 Claude Code／Codex 查筆記（只讀）
│   └── check.py               規格驗證
├── vault/                     ← 用 Obsidian 開這個資料夾
│   ├── papers/                每篇論文一份 memory
│   ├── concepts/              概念節點
│   └── templates/
├── docs/                      ← GitHub Pages
│   ├── index.html             首頁（build_index.py 產生）
│   ├── project/               專案說明簡報（概念圖）
│   ├── papers/<slug>/         每篇論文的導讀簡報
│   ├── data/papers.json       圖譜和查筆記共用的資料
│   └── assets/                deck.*（簡報）・home.css・ask.js（首頁）
└── papers/                    已歸檔的 PDF 與 chunks（gitignored，不公開）
```

## 6. 怎麼用

```bash
pip install -r requirements.txt            # pymupdf, pyyaml, mcp

# 1. 把 PDF 丟進 inbox/（檔名隨意）
cp ~/Downloads/2005.11401v4.pdf inbox/

# 2. 在這個資料夾開 Claude Code，說「處理 inbox」（或輸入 /paper-inbox）
#    → AI 先為每篇提出 slug 讓你確認，再一篇一篇處理：
#      問模式（學習／直接輔助）→ 討論 → 寫 memory → 做網頁 → check.py
#    → 通過後，PDF 自動從 inbox/ 移到 papers/<slug>/paper.pdf
python tools/inbox.py list                 # 隨時查看 inbox 裡還有什麼

# 3. 手動檢查／預覽
python tools/check.py --all
python -m http.server -d docs 8000         # 打開 http://localhost:8000
```

用 Obsidian「Open folder as vault」選 `vault/`，就能看到論文和概念的 graph view。

## 7. 問我的筆記

| 問法 | 在哪裡 | 需要什麼 |
|---|---|---|
| 📚 **查筆記** | [首頁的 Ask Me](https://xxuan14.github.io/paper-memory/#ask) | 什麼都不用。用關鍵字比對（中英文都可以），沿 `builds_on` 排成時間軸，附 📄 原文出處。不經過 AI |
| 🤖 **問 AI** | 自己電腦上的 Claude Code 或 Codex | Docker。AI 透過 [MCP](https://modelcontextprotocol.io) 讀筆記再回答 |

網站本身不呼叫任何 AI，也不收 API key。要用 AI 問，就用你自己電腦上的工具和帳號。

### 用 Docker 接上 Claude Code 或 Codex

```bash
# 1. 建立 image（不用先 clone）
docker build -t paper-memory https://github.com/XXuan14/paper-memory.git

# 2. 接上你用的工具（擇一）
claude mcp add --scope user paper-memory -- docker run -i --rm --network none paper-memory
codex mcp add paper-memory -- docker run -i --rm --network none paper-memory
```

用 `claude mcp list` 或 `codex mcp list` 確認有接上，就可以直接問，例如：

> 用我的論文筆記回答：DPR 和 RAG 的檢索器差在哪裡？附出處。

container 由 Claude Code／Codex 自動啟動，結束時自動刪除，不用自己開。筆記更新後，重跑一次第 1 步就會拿到新內容。

| 工具 | 做什麼 |
|---|---|
| `list_papers` | 列出所有論文、概念和 `builds_on` |
| `read_paper` | 讀整份筆記，或只讀某一節 |
| `get_concept` | 讀概念的定義，以及它出現在哪些論文 |
| `trace_lineage` | 沿 `builds_on` 往前、往後追，排成時間軸 |
| `search_passages` | 用 BM25 搜尋論文原文（英文關鍵字），可以跨論文 ※ |
| `get_passage` | 用段落 id（`p3-c2`）讀原文，可以連同前後文 ※ |

※ 需要論文全文。全文有版權，不放進 repo 和 image，所以這兩個工具在別人的電腦上會提示改用 `read_paper`（筆記裡有關鍵段落的逐字引文）。

**有全文的人（我自己）** 在 repo 資料夾裡改用這個指令，讓 container 直接讀本機的筆記和全文，改了筆記也不用重建 image：

```bash
claude mcp add --scope user paper-memory -- docker run -i --rm --network none \
  -v "$PWD/vault:/app/vault:ro" -v "$PWD/papers:/app/papers:ro" paper-memory
```

不想用 Docker 的話，`pip install -r requirements-mcp.txt` 之後在 repo 資料夾開 `claude` 就能用（repo 裡有 `.mcp.json`）。

> server 只讀不寫，走 stdio，不開網路埠；`--network none` 讓 container 完全連不上網路。AI 查到的內容會成為對話的一部分，送到你使用的 Claude 或 OpenAI。

## 8. 技術棧

| 層 | 技術 |
|---|---|
| Harness | Claude Code（Codex 透過 `AGENTS.md` 相容） |
| 規格／流程 | `CLAUDE.md`、4 個 Skills（`paper-inbox`、`paper-reading`、`paper-page`、`paper-memory2-web`） |
| 工具 | Python：PyMuPDF（切段）、純 Python BM25（檢索）、PyYAML |
| AI 連線 | MCP（官方 Python SDK，stdio）、Docker |
| 知識庫 | Obsidian（Markdown、wikilink、block id） |
| 網站 | GitHub Pages、原生 HTML／CSS／JS（無框架） |

## 9. Demo 內容與 Roadmap

### ✅ 已完成

- 6 篇論文，其中 5 篇沿用原專案的直接輔助模式筆記，1 篇為學習模式：
  - [Transformer（2017）](https://xxuan14.github.io/paper-memory/papers/transformer-2017/)
  - [BERT（2018）](https://xxuan14.github.io/paper-memory/papers/bert-2018/)
  - [DPR（2020）](https://xxuan14.github.io/paper-memory/papers/dpr-2020/)
  - [RAG（2020）](https://xxuan14.github.io/paper-memory/papers/rag-2020/)
  - [Cash Windfalls（2023）](https://xxuan14.github.io/paper-memory/papers/cash-windfalls-2023/)（學習模式）
  - [The Daughter Penalty（2025）](https://xxuan14.github.io/paper-memory/papers/daughter-penalty-2025/)
- 19 個概念節點、4 條 `builds_on`，串起 RAG 的發展脈絡：

```mermaid
flowchart LR
    T["Transformer 2017"] --> B["BERT 2018"] --> D["DPR 2020"] --> R["RAG 2020"]
    T --> R
```

- 首頁的互動知識圖譜、查筆記。
- 沿用原作者的 MCP server，包含 6 個唯讀工具與 Docker 設定（§7）。
- 專案說明簡報。

### 🔜 還沒做完

| 項目 | 現況 | 還缺什麼 |
|---|---|---|
| **累積更多論文** | RAG 這條線有 4 篇 | REALM、ORQA、BART 等前作，以及 RAG 之後的發展 |

---

網站的手帳風版面參考 [DiveAI 講義庫](https://diveai-lab.github.io/diveai-lessons/)；品牌、圖示與內容都是本專案自製。論文 PDF 不會放進 repo，網站上只引用短段落。
