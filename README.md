# 🦉 Paper Memory 論文記憶庫

> 論文導讀 × 個人知識圖譜：用 Claude Code 原生 harness（CLAUDE.md＋Skills＋幾支 Python 小工具）打造的論文學習 workflow。

**🌐 Demo 網站：<https://imjimmylol.github.io/paper-memory/>**
（首頁有論文庫、互動知識圖譜和 Ask Me；每篇論文是一份手帳風翻頁簡報）

---

## 1. 這個專案在做什麼

讀論文有三個痛點：**讀不懂、讀完就忘、論文之間的關係看不見**。這個專案分成三個模組，對應這三個痛點：

| 模組 | 功能 | 產出 |
|---|---|---|
| **Feature 1 陌生論文導讀** | 丟一篇 PDF，AI 協助釐清 core idea／research method／story line／takeaway／contribution。有兩種模式：**學習**（一步一步引導）和**直接輔助**（AI 直接整理）。每句都附原文出處，類似 NotebookLM | `vault/papers/<slug>.md` |
| **Feature 2 個人知識庫** | memory 直接就是 Obsidian 筆記，論文 ↔ 概念 ↔ 論文 雙向連結 | `vault/` |
| **Feature 3 跨論文脈絡（Ask Me）** | 依 `builds_on`／`concepts` 建立圖譜，可以問某個議題的發展史和引用關聯。有三種問法：網頁查筆記、網頁 AI 聊天、MCP（§7） | `docs/index.html`、`docs/data/papers.json`、`tools/mcp_server.py` |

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
    F2 --> F3["Feature 3｜Ask Me<br/>首頁圖譜・查筆記・AI 聊天<br/>MCP → Claude／Gemini"]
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
├── .mcp.json                  Claude Code 的 MCP 設定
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
│   ├── mcp_server.py          MCP server：讓 Claude／Gemini 查筆記（只讀）
│   └── check.py               規格驗證
├── vault/                     ← 用 Obsidian 開這個資料夾
│   ├── papers/                每篇論文一份 memory
│   ├── concepts/              概念節點
│   └── templates/
├── docs/                      ← GitHub Pages
│   ├── index.html             首頁（build_index.py 產生）
│   ├── project/               專案說明簡報（概念圖）
│   ├── papers/<slug>/         每篇論文的導讀簡報
│   ├── data/papers.json       圖譜、查筆記、AI 聊天共用的資料
│   └── assets/                deck.*（簡報）・home.css・ask.js・chat.js（首頁）・vendor/（Claude SDK）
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

## 7. 問我的筆記：網頁和 MCP

| 問法 | 在哪裡 | 需要什麼 | 看得到的資料 |
|---|---|---|---|
| 📚 **查筆記** | 首頁 Ask Me | 什麼都不用 | 筆記的主張和短引文 |
| 💬 **AI 聊天** | 首頁 Ask Me | 自己的 Claude API key | 同上 |
| 🔌 **MCP** | Claude Code、Gemini | 把 repo 抓到本機 | 完整筆記，加上本機的論文原文 |

### 網頁：查筆記

用關鍵字比對筆記（中英文都可以），找出相關論文，再沿 `builds_on` 補上前身、排成時間軸。每一步都有 📄 原文出處，點開就能看。全部在瀏覽器裡計算，不經過 AI，所以只會找到筆記寫過的內容。

### 網頁：AI 聊天（自備 key）

網站沒有後端，所以由訪客貼上自己的 Claude API key，瀏覽器直接呼叫 Claude API（`claude-opus-5-5`）：

- key 只放在這個分頁的 `sessionStorage`，關掉分頁就消失。它只會送到 `api.anthropic.com`，頁面的 CSP 也只允許連到那裡。
- 費用算在訪客自己的帳號，每次回答後會顯示用了多少 tokens。建議使用設了額度上限的 key。
- AI 只拿得到 `papers.json` 裡的公開筆記和短引文。它標的出處如果在筆記裡找不到，會顯示成 ⚠️。
- 如果安全分類器誤擋了問題，API 會自動換一個模型重試（server-side fallback）。

### MCP：Claude Code 和 Gemini

`tools/mcp_server.py` 把記憶庫包成 [MCP](https://modelcontextprotocol.io) 工具，Claude 和 Gemini 讀的是同一份 `vault/`。改了筆記不用重啟，下次提問就會讀到新內容。

| 工具 | 做什麼 |
|---|---|
| `list_papers` | 列出所有論文、概念和 `builds_on` |
| `read_paper` | 讀整份筆記，或只讀某一節 |
| `search_passages` | 用 BM25 搜尋原文（英文關鍵字），可以跨論文 |
| `get_passage` | 用段落 id（`p3-c2`）讀原文，可以連同前後文 |
| `get_concept` | 讀概念的定義，以及它出現在哪些論文 |
| `trace_lineage` | 沿 `builds_on` 往前、往後追，排成時間軸 |

先安裝套件：`pip install -r requirements.txt`（需要 Python 3.11 以上）。

- **Claude Code**：repo 裡已經有 `.mcp.json`。在這個資料夾開 `claude`，第一次會問要不要啟用 `paper-memory`，同意即可；輸入 `/mcp` 可以看連線狀態。
- **Gemini（Antigravity）**：把下面的設定加進 `~/.gemini/config/mcp_config.json`。
- **Gemini CLI**：把同一段設定加進 `~/.gemini/settings.json`。

```json
{
  "mcpServers": {
    "paper-memory": {
      "command": "/絕對路徑/python",
      "args": ["/絕對路徑/paper-memory/tools/mcp_server.py"]
    }
  }
}
```

`command` 填 `which python` 顯示的路徑。接好之後就可以問，例如：「Retrieval 是怎麼走進生成模型的？用我的論文筆記回答，附出處。」

> server 只讀不寫，也不開網路埠。不過 AI 查到的筆記和原文段落會成為對話內容，送到你使用的 Claude 或 Gemini。
> 論文原文（`papers/`）不進 repo，所以剛 clone 下來時 `search_passages` 和 `get_passage` 查不到東西；其他工具可以正常使用。

## 8. 技術棧

| 層 | 技術 |
|---|---|
| Harness | Claude Code（Codex 透過 `AGENTS.md` 相容） |
| 規格／流程 | `CLAUDE.md`、4 個 Skills（`paper-inbox`、`paper-reading`、`paper-page`、`paper-memory2-web`） |
| 工具 | Python：PyMuPDF（切段）、純 Python BM25（檢索）、PyYAML |
| AI 連線 | MCP（官方 Python SDK，本機 stdio） |
| 知識庫 | Obsidian（Markdown、wikilink、block id） |
| 網站 | GitHub Pages、原生 HTML／CSS／JS（無框架） |
| 網頁 AI 聊天 | 官方 Claude TypeScript SDK，已打包成 `docs/assets/vendor/anthropic-sdk.js`（打開 AI 聊天並送出問題時才載入） |

更新 SDK：在任意資料夾執行下面的指令，再用產生的檔案換掉 `vendor/anthropic-sdk.js`（保留第一行註解，改版本號）。

```bash
npm i @anthropic-ai/sdk esbuild
echo 'export { default } from "@anthropic-ai/sdk";' > entry.js
npx esbuild entry.js --bundle --format=esm --minify --platform=browser --outfile=anthropic-sdk.js
```

## 9. Demo 內容與 Roadmap

### ✅ 已完成

- 5 篇論文，都用**直接輔助模式**產生：
  - [Transformer（2017）](https://imjimmylol.github.io/paper-memory/papers/transformer-2017/)
  - [BERT（2018）](https://imjimmylol.github.io/paper-memory/papers/bert-2018/)
  - [DPR（2020）](https://imjimmylol.github.io/paper-memory/papers/dpr-2020/)
  - [RAG（2020）](https://imjimmylol.github.io/paper-memory/papers/rag-2020/)
  - [The Daughter Penalty（2025）](https://imjimmylol.github.io/paper-memory/papers/daughter-penalty-2025/)
- 15 個概念節點、4 條 `builds_on`，串成一條完整的脈絡：

```mermaid
flowchart LR
    T["Transformer 2017"] --> B["BERT 2018"] --> D["DPR 2020"] --> R["RAG 2020"]
    T --> R
```

- 首頁的互動知識圖譜、查筆記、AI 聊天（§7）。
- MCP server：6 個唯讀工具（§7）。
- 專案說明簡報。

### 🔜 還沒做完

| 項目 | 現況 | 還缺什麼 |
|---|---|---|
| **學習模式實測** | 流程寫好了，但 5 篇都是 assist | 需要我本人一題一題回答，AI 不能代答。把 PDF 丟進 `inbox/`，說「處理 inbox，用學習模式」就能開始 |
| **AI 聊天用真的 key 實測** | 畫面和錯誤處理用模擬回應測過，也確認瀏覽器連得到 API | 用有額度的 key 實際問幾題，看回答品質和費用 |
| **Gemini 端的 MCP 實測** | Claude Code 已實測可用 | 在 Gemini 加上 §7 的設定，問一題確認 |
| **累積更多論文** | RAG 這條線有 4 篇 | REALM、ORQA、BART 等前作，以及 RAG 之後的發展 |

---

網站的手帳風版面參考 [DiveAI 講義庫](https://diveai-lab.github.io/diveai-lessons/)；品牌、圖示與內容都是本專案自製。論文 PDF 不會放進 repo，網站上只引用短段落。
