# CLAUDE.md — Paper Memory 論文記憶庫

> 這份文件是本專案的**規格書**。Claude Code（或 Codex，見 `AGENTS.md`）每次進到這個資料夾都要遵守。
> 目標：把「一篇陌生論文」穩定地變成「我的學習 memory（Obsidian）」和「一份手帳風導讀簡報（GitHub Pages）」。

---

## 1. 專案在做什麼

```
PDF ─► chunks（可引用段落） ─► 導讀（學習／直接輔助） ─► memory.md（Obsidian） ─► 導讀簡報（docs/）
                                                              └─► 跨論文知識圖譜（frontmatter 的連結）
```

| 模組 | 對應功能 | 產出 |
|---|---|---|
| Feature 1 導讀 | 釐清 5 個重點：core idea／research method／story line／takeaway／contribution | `vault/papers/<slug>.md` |
| Feature 2 知識庫 | Obsidian vault，論文 ↔ 概念 ↔ 論文 雙向連結 | `vault/` |
| Feature 3 Ask Me | 跨論文脈絡問答（**目前留空**，只輸出資料） | `docs/data/papers.json` |

**Single source of truth = `vault/papers/<slug>.md`。** 網頁是從 memory 衍生出來的；兩者衝突時以 memory 為準，改 memory 後重新產生網頁。

## 2. 目錄地圖

| 路徑 | 用途 | 誰寫 |
|---|---|---|
| `inbox/` | **放論文的入口**：使用者把 PDF 丟進來，說「處理 inbox」（gitignored，只保留 README） | 使用者 |
| `papers/<slug>/paper.pdf` | 已歸檔的原始 PDF（gitignored） | `tools/inbox.py archive` |
| `papers/<slug>/chunks.jsonl` | 段落 chunk，`{"id":"p3-c2","page":3,"text":...}`，**所有引用的唯一來源** | `tools/pdf2chunks.py` |
| `papers/<slug>/fulltext.md` | 全文，每段前標 `[p3-c2]`，給 AI 從頭讀 | `tools/pdf2chunks.py` |
| `vault/papers/<slug>.md` | 論文 memory（§4 schema） | AI（paper-reading skill） |
| `vault/concepts/<Concept>.md` | 概念節點 stub | AI |
| `vault/templates/paper-memory.md` | memory 樣板 | 固定 |
| `docs/papers/<slug>/index.html` | 導讀翻頁簡報（§5 規格） | AI（paper-page skill） |
| `docs/index.html`、`docs/data/papers.json` | 首頁卡片牆、Ask Me 資料 | `tools/build_index.py`（**不要手改**） |
| `docs/assets/deck.css`、`deck.js` | 共用元件與翻頁／引用邏輯 | 固定，改動要同步更新本文件 §5.3 |
| `tools/*.py` | `inbox`（入口／歸檔）、`pdf2chunks`（切段）、`retrieve`（BM25）、`sources`（填引用）、`build_index`（首頁）、`check`（驗證） | 固定 |
| `docs/project/index.html` | 「專案說明」簡報 | 手寫 |

## 3. 工作流程

0. **入口**：使用者把 PDF 丟進 `inbox/` 並說「處理 inbox」→ 使用 skill **`paper-inbox`**。它會對每一篇依序執行下面的 1–6，最後用 `python tools/inbox.py archive` 把 PDF 移到 `papers/<slug>/`。
1. **收到 PDF**（或使用者說「導讀這篇」）→ 使用 skill **`paper-reading`**。
   - 取 slug：`<短名>-<年份>`，小寫、用連字號，例如 `rag-2020`、`transformer-2017`。
   - `python tools/pdf2chunks.py papers/<slug>/paper.pdf --slug <slug>`
2. 問使用者要哪個模式：**學習（learn）** 或 **直接輔助（assist）**。流程見 skill。
3. 討論完 → 依 §4 寫 `vault/papers/<slug>.md`，並建立／更新概念 stub。
4. 使用 skill **`paper-page`** → 依 §5 產生 `docs/papers/<slug>/index.html` → `python tools/sources.py <slug>`。
5. `python tools/build_index.py` → 重新產生首頁與 `papers.json`。
6. `python tools/check.py <slug>` 必須 **0 error** 才算完成（見 §7）。

工具速查：

```bash
python tools/inbox.py list                                # 看 inbox 裡有哪些待處理的 PDF
python tools/inbox.py archive inbox/<f>.pdf --slug <slug> # check 通過後歸檔到 papers/<slug>/
python tools/retrieve.py <slug> "query in English" -k 5   # BM25 找出處
python tools/retrieve.py <slug> --id p3-c2                # 看某段全文
python tools/sources.py <slug>      # 自動填簡報的 sources 區塊
python tools/check.py <slug>        # 或 --all
python -m http.server -d docs 8000  # 本機預覽
```

## 4. Memory schema（`vault/papers/<slug>.md`）

### 4.1 Frontmatter（YAML，全部必填，沒有就寫空 list）

```yaml
---
title: "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"   # 原文標題
short: "RAG"                         # 卡片與簡報用的短名
slug: rag-2020
aliases: ["RAG", "Retrieval-Augmented Generation"]   # Obsidian 用
authors: ["Patrick Lewis", "Ethan Perez", "..."]     # 太多可只列前 4 位＋"et al."
year: 2020
venue: "NeurIPS 2020"
arxiv: "2005.11401"
mode: assist                         # learn | assist
read_date: 2026-11-15
oneliner: "≤ 50 字的繁中一句話：這篇在做什麼、為什麼重要"
tags: [paper, retrieval, generation] # 英文小寫；第一個固定是 paper
concepts: ["[[Dense Retrieval]]", "[[Parametric vs Non-parametric Memory]]"]
builds_on: ["[[transformer-2017]]"]  # 這篇「直接建立在」哪些已在 vault 的論文上（Feature 3 的邊）
related: []                          # 相關但非直接繼承
---
```

### 4.2 固定章節（標題文字與順序都不能改）

| 章節 | 內容要求 |
|---|---|
| `## 🎯 Core Idea` | 一句話主張（≤ 60 字）＋ 2–3 句解釋 |
| `## 🔬 Research Method` | 方法的 3–5 個步驟或元件，用條列 |
| `## 📖 Story Line` | 恰好 5 點：**問題 → 缺口 → 方法 → 證據 → 結論** |
| `## 💡 Takeaway` | 3 點「讀完我帶走什麼」（可以是觀念、技巧、限制） |
| `## 🏆 Contribution` | 3–4 點作者宣稱／實際做到的貢獻 |
| `## 📄 原文關鍵段落` | 3–5 段最關鍵的逐字引文（§4.3）；正文引用到的其他段落放在子標題 `### 📎 其他引用出處` 底下 |
| `## 💬 討論紀錄` | 真實發生的問答紀錄（§4.4） |
| `## 🔗 知識關聯` | builds_on／related 論文各一句「為什麼相關」、概念連結 |

### 4.3 引用格式（NotebookLM 式，Obsidian 可點擊）

- 原文段落以 block id 標記，**id 就是 chunk id**：

  ```markdown
  > "We introduce RAG models where the parametric memory is a pre-trained seq2seq model ..." ^p1-c5
  ```

- 正文的每個主張後面接引用：`[[#^p1-c5|p.1]]`（Obsidian 點了會跳到上面那段）。
- **每個 Core Idea／Method／Story Line／Takeaway／Contribution 的條目至少一個引用。**
- 引文可以只取 chunk 的一部分，但必須**逐字**（連字號、空白差異可忽略）；省略處用 ` ... `。
- 正文用到的每個 `[[#^id]]` 都必須在本檔有對應的 block。不屬於 3–5 段關鍵段落的，放到 `### 📎 其他引用出處`，引文可以較短（≤ 200 字元）。
- 跨論文的 `builds_on` 最好有證據：在 🔗 知識關聯 引用本篇提到那篇論文的段落，例如參考文獻條目。

### 4.4 討論紀錄

- 第一行註明模式與日期：`> 模式：assist（直接輔助）· 2026-11-15`
- learn 模式：照實記錄「AI 的引導問題 → 使用者的回答（原話）→ AI 的回饋＋引用」。
- assist 模式：記錄使用者的請求，以及 AI 每一題用了哪個 `retrieve.py` query、命中哪些 chunk。
- **只記真實發生過的事，不可以編造使用者說過的話。**

## 5. 導讀簡報規格（`docs/papers/<slug>/index.html`）

### 5.1 骨架（照抄，只改中間的 slides 和 sources）

```html
<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{short}｜Paper Memory</title>
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;500;700;800&family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/deck.css">
</head><body>
<a class="home" href="../../">← 論文庫</a>
<div class="stage" id="stage"><div class="deck">
  <!-- slides：§5.2 -->
</div></div>
<script type="application/json" id="sources">{ "p1-c5": {"page": 1, "text": "逐字引文"} }</script>
<script src="../../assets/deck.js"></script>
</body></html>
```

- 第一張 slide 要加 `active`。翻頁導覽列、頁碼、引用 tooltip 都由 `deck.js` 自動產生，**不要手寫**。
- `sources` 必須包含頁面上所有 `.cite` 和 `.qt` 用到的 id，`text` 必須逐字取自 chunks。**不要手寫**，寫完 slides 之後執行 `python tools/sources.py <slug>` 自動填入：優先取 memory 的引文，沒有的才取 chunk 原文。

### 5.2 Slide 順序（`data-sec` 必填，順序固定）

| # | `data-sec` | 內容 | 對應 memory |
|---|---|---|---|
| 1 | `cover` | `.brandrow`、`.badge`（論文導讀・模式）、`h1`=short、`.sub`=原文標題、`.meta`=作者·venue、`.chips`=tags、`.buddy`＋`.speech`（一句 hook） | frontmatter |
| 2 | `roadmap` | `.jmap` 五站（Core Idea／Method／Story Line／Takeaway／Contribution）＋ `.note-dash`：一句話 | `oneliner` |
| 3 | `core` | `.part`「1／5 Core Idea」、`.statement`（附 cite）、一個 `.qt`、`.oneline` | 🎯 |
| 4 | `method` | `.part`「2／5」、`.figure` 內放 **一張 inline SVG 方法圖**（或 `.steps`）＋ 2–3 個附 cite 的重點 | 🔬 |
| 5 | `story` | `.part`「3／5」、`.steps.story` 五格：問題→缺口→方法→證據→結論 | 📖 |
| 6 | `takeaway` | `.part`「4／5」、`.cards` 三張 | 💡 |
| 7 | `contribution` | `.part`「5／5」、`.rules` 3–4 條 | 🏆 |
| 8 | `quotes` | `.quotes.two`（雙欄）內放關鍵段落的 `.qt[data-id]`，3–5 個。可以只顯示節錄，但必須逐字；點 cite 會跳到這頁並高亮 | 📄 |
| 9 | `dialogue` | `.chat` 3–6 則 `.msg`（`.me` 使用者／`.ai`／`.act` 工具動作），標模式 | 💬 |
| 10 | `links` | `.twocol`：左＝相關論文（`a.plink`），右＝概念 `.chips` ＋ Obsidian 路徑 | 🔗 |
| 11 | `end` | 收尾一句話（`h1`＋`.sub`） | — |

- 內容太多時，可以在 `method` 後面加 `method-2`、在 `takeaway` 前面加 `extra`，**最多加 2 張**。
- 版面固定為 1180×664：
  - 每張 slide 的可見文字 ≤ 260 個中文字（`quotes` 頁 ≤ 900 字元）。
  - `h2` ≤ 18 字。
  - 不要出現捲軸。

### 5.3 元件（只能用 `deck.css` 裡有的 class）

| 元件 | 寫法 |
|---|---|
| 紙膠帶 | `<div class="tape tl"></div>`：顏色 `b`/`y`/`t`，位置 `tl`/`tr`/`tc` |
| 版心 | `<div class="pad">`；右下有 `.buddy` 時改用 `<div class="pad r">` |
| 標題 | `<h2><span class="star">✦</span> 標題</h2><div class="hand"></div>` |
| 段落標籤 | `<span class="part">1／5 Core Idea</span>` |
| 螢光筆 | `<span class="u">重點</span>`；藍字 `<span class="hl">` |
| 引用 chip | `<a class="cite" data-ref="p3-c2">p.3</a>`，緊跟在主張後面 |
| 大字主張 | `<p class="statement">…</p>`；說明 `<p class="lead">…</p>`；底部重點框 `<div class="oneline">…</div>` |
| 引文 | `<div class="qt" data-id="p3-c2"><span class="src">p.3 · p3-c2</span>"…"</div>`：多個放在 `.quotes`（單欄）或 `.quotes.two`（雙欄）；可以加 `<span class="zh">繁中註解</span>`。顯示文字（不含 `.src`／`.zh`）必須逐字 |
| 路線圖 | `.jmap > .station > .dot + .lbl + .sb` |
| 流程 | `.steps > .st > .lbl + p`，中間放 `<div class="sarrow">→</div>`；Story Line 用 `.steps.story` |
| 卡片 | `.cards`（三欄）／`.cards.two` > `.card > .sticker + h3 + p` |
| 條列 | `.rules > .ri > .box + div > b + span` |
| 表格 | `<table class="tbl">` |
| 對話 | `.chat > .msg.me / .msg.ai / .msg.act > .who` |
| 虛線便條 | `.note-dash`（`.pink`／`.teal`）`> .t + p` |
| 圖 | `<div class="figure"><svg viewBox="…">…</svg><div class="cap">說明</div></div>` |
| 圖＋重點並排 | `.split`（左寬右窄；`.split.even` 等寬）> `.figure` ＋ `.kw > .k > b + span` |
| 雙欄 | `.twocol > .panel (.p2) > .pt + h3 + ul > li` |
| 論文連結 | `<a class="plink" href="../<slug>/">RAG 2020</a>`；尚無網頁的論文用 `<span class="plink off">` |
| 路徑 | `<span class="path">vault/papers/rag-2020.md</span>` |
| 標籤 | `.chips > .chip`（`.chip.p` 粉色、`.chip.y` 黃色） |
| 品牌列 | `.brandrow > .logo(🦉) + div > b + small` |
| 吉祥物 | `<div class="buddy">🦉</div>` ＋ `<div class="speech">…</div>`。只放在 cover／end；內頁使用時要搭配 `.pad.r`，並改用 `.buddy.sm` |

- 不要寫 inline `style=`。SVG 用屬性上色，只能用這些顏色：
  - navy `#2E5C74`、blue `#5FA8C4`、sky `#8FCFE2`、sky-soft `#D6EEF6`
  - blush `#F4B3BE`、blush-soft `#FCE1E6`、teal `#7CCBC9`、yellow `#F7E6A8`
  - paper `#FFFDF8`、ink `#41505A`
- SVG 文字：`font-family="M PLUS Rounded 1c, Noto Sans TC, sans-serif"`，字級 ≥ 14。

## 6. 鐵則

1. **不捏造引文。** 引文只能從 `chunks.jsonl` 複製；不確定就跑 `retrieve.py` 查。找不到出處的主張就不要寫。
2. **每個主張都有出處**（§4.3）。數字（BLEU、準確率…）一定要附 cite。
3. **討論紀錄只記真實發生的事**，並標明模式。
4. **語言**：內容用繁體中文，專有名詞保留英文（Self-Attention、BM25…）。引文保持原文。
5. **品牌**：只沿用手帳風的視覺語言，品牌是「Paper Memory 論文記憶庫」🦉。不要使用其他網站的 logo、吉祥物圖片或名稱。
6. **不公開全文**：`papers/` 被 gitignore；網站上只放短引文（每段 ≤ 400 字元）。
7. 不手改 `docs/index.html` 與 `docs/data/papers.json`，一律用 `build_index.py` 產生。

## 7. 完成定義（Definition of Done）

- [ ] `vault/papers/<slug>.md` frontmatter 齊全，8 個章節齊全，每個 block id 都存在於 chunks，引文逐字吻合。
- [ ] 正文裡每個 `[[#^id]]` 都指向本檔中存在的 block。
- [ ] `docs/papers/<slug>/index.html` 必要的 `data-sec` 齊全且順序正確；每個 `.cite`／`.qt` 的 id 都在 `sources` 裡；`sources` 逐字吻合。
- [ ] memory 的「原文關鍵段落」全部出現在頁面的 `sources`。
- [ ] `python tools/build_index.py` 已執行；`python tools/check.py <slug>` → `0 error`。
- [ ] `vault/concepts/` 裡 frontmatter `concepts` 列出的每個概念都有 stub，且 stub 的「出現於」列出這篇。
- [ ] PDF 來自 inbox 時，已經用 `tools/inbox.py archive` 歸檔，inbox 裡不再留有這篇。
