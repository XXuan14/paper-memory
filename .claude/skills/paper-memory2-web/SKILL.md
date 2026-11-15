---
name: paper-memory2-web
description: Paper Memory 網站的手帳風視覺規格：色票、字型、deck.css 元件 class、版面限制、SVG 圖的畫法、品牌。寫或修改 docs/ 底下任何翻頁簡報（docs/papers/<slug>/index.html 論文導讀頁、docs/project/index.html 專案說明）時使用；paper-page 會先載入它。要在 deck.css 新增元件時也使用。
---

# paper-memory2-web：手帳風網頁視覺規格

這份 skill 只管網頁**長什麼樣**。

- 這份 skill 不管的部分：
  - 論文導讀頁有哪幾張 slide、每張對應 memory 的哪一節：見 `CLAUDE.md` §5.1–5.2。
  - 引用規則：見 §4.3、§6。
  - 產生流程：見 skill `paper-page`。
- 適用範圍：
  - 所有載入 `docs/assets/deck.css` 的翻頁簡報，也就是 `docs/papers/*/index.html` 和 `docs/project/index.html`。
  - 首頁 `docs/index.html` 由 `tools/build_index.py` 產生，樣式在 `home.css`，**不要手改**。

## 1. 設計語言

像一本貼滿便條的手帳。所有元件都由這幾個手法組成，新增東西時也照這個方向：

- **紙**：奶油色底加點點網格；卡片用 paper 白。
- **粗描邊**：元件外框用 `3px solid navy`，次要的用 `2px`；虛線框（`dashed`）代表便條或引文。
- **硬陰影**：陰影往右下偏移、不模糊，例如 `5px 5px 0 rgba(46,92,116,.13)`，也就是 `var(--sh)`／`var(--sh-s)`。
- **微旋轉**：標籤、貼紙、卡片、紙膠帶轉 ±0.4°–8°，看起來像手貼上去的。主要內容區不旋轉。
- **圓體字**：標題、標籤、按鈕用圓體字（`--round`），內文用 Noto Sans TC（`--body`）。
- **螢光筆**：重點用黃色底線 `.u` 標示，不靠粗體堆疊。
- **輪替配色**：同一組重複元件（卡片、條列、引文）依序換成 sky → blush → teal → amber，由 CSS 的 `nth-child` 自動處理，HTML 不用標顏色。

## 2. 色票與字型（定義在 `deck.css` 的 `:root`）

| token | 色碼 | 用途 |
|---|---|---|
| `--navy` | `#2E5C74` | 主色：標題、外框、箭頭 |
| `--blue` | `#5FA8C4` | 次標、藍字 `.hl`、標籤底 |
| `--sky` | `#8FCFE2` | 紙膠帶、輪替色 1 |
| `--sky-soft` | `#D6EEF6` | 淺底：chip、`.oneline`、使用者訊息 |
| `--blush` | `#F4B3BE` | 輪替色 2、`✦` 星號、手繪點線 |
| `--blush-soft` | `#FCE1E6` | 粉色淺底 |
| `--teal` | `#7CCBC9` | 輪替色 3 |
| `--yellow` | `#F7E6A8` | 螢光筆、cite chip、**新元件／重點** |
| `--paper` | `#FFFDF8` | 卡片底 |
| `--cream` | `#FCF8F0` | slide 底 |
| `--ink` | `#41505A` | 內文 |
| `--muted` `--faint` | `#5f6d76` `#8a979e` | 說明文字、註腳 |
| `--pink` `--amber` | `#E79AAA` `#E7B96B` | 只用在 CSS 的輪替色，**SVG 不能用** |

- 字型：`--round`＝M PLUS Rounded 1c，`--body`＝Noto Sans TC，`--mono` 用在 id、路徑、程式碼。字型由頁面 `<head>` 的 Google Fonts 連結載入，骨架見 `CLAUDE.md` §5.1。
- SVG 只能用這 10 色：navy、blue、sky、sky-soft、blush、blush-soft、teal、yellow、paper、ink。

## 3. 版面限制

- 舞台固定 **1180×664**。`deck.js` 會依視窗大小等比縮放，不要改這兩個尺寸。
- 每張 slide 的可見文字 **≤ 260 個中文字**；`data-sec="quotes"` 的引文頁 ≤ 900 字元。SVG、`<script>` 內的文字不計。`check.py` 超過會給 warning。
- `h2` ≤ 18 字。超過會換行，把下面的內容擠出版面。
- **不能出現捲軸，也不能溢出。** 內容放不下時拆成兩張，不要縮字級。
- 內容一律放在 `<div class="pad">` 裡；右下角有 `.buddy` 時改用 `.pad.r`，把右側 250px 留給吉祥物。

## 4. 元件（只能用這些 class）

| 元件 | 寫法 |
|---|---|
| 紙膠帶 | `<div class="tape tl"></div>`：顏色 `b`/`y`/`t`（預設 sky），位置 `tl`/`tr`/`tc`；每張 slide 1–2 條 |
| 版心 | `<div class="pad">`；右下有 `.buddy` 時改用 `<div class="pad r">` |
| 標題 | `<h2><span class="star">✦</span> 標題</h2><div class="hand"></div>` |
| 段落標籤 | `<span class="part">1／5 Core Idea</span>` |
| 螢光筆 | `<span class="u">重點</span>`；藍字 `<span class="hl">`；navy 粗體 `<b class="nv">` |
| 引用 chip | `<a class="cite" data-ref="p3-c2">p.3</a>`，緊跟在主張後面 |
| 大字主張 | `<p class="statement">…</p>`；說明 `<p class="lead">…</p>`；底部重點框 `<div class="oneline">…</div>`；小字註腳 `<p class="small">` |
| 引文 | `<div class="qt" data-id="p3-c2"><span class="src">p.3 · p3-c2</span>"…"</div>`：多個放在 `.quotes`（單欄）或 `.quotes.two`（雙欄）；可以加 `<span class="zh">繁中註解</span>`。顯示文字（不含 `.src`／`.zh`）必須逐字 |
| 路線圖 | `.jmap > .station > .dot + .lbl + .sb`（五站，顏色自動輪替） |
| 流程 | `.steps > .st > .lbl + p`，中間放 `<div class="sarrow">→</div>`；重點格加 `.st.key`（黃底）；Story Line 用 `.steps.story` |
| 卡片 | `.cards`（三欄）／`.cards.two` > `.card > .sticker + h3 + p` |
| 條列 | `.rules > .ri > .box + div > b + span` |
| 表格 | `<table class="tbl">`；格內程式碼用 `<code>` |
| 對話 | `.chat > .msg.me / .msg.ai / .msg.act > .who` |
| 虛線便條 | `.note-dash`（`.pink`／`.teal`）`> .t + p` |
| 圖 | `<div class="figure"><svg viewBox="…">…</svg><div class="cap">說明</div></div>` |
| 圖＋重點並排 | `.split`（左寬右窄；`.split.even` 等寬）> `.figure` ＋ `.kw > .k > b + span` |
| 雙欄 | `.twocol > .panel (.p2) > .pt + h3 + ul > li` |
| 論文連結 | `<a class="plink" href="../<slug>/">RAG 2020</a>`；尚無網頁的論文用 `<span class="plink off">` |
| 路徑 | `<span class="path">vault/papers/rag-2020.md</span>` |
| 標籤 | `.chips > .chip`（`.chip.p` 粉色、`.chip.y` 黃色） |
| 程式碼框 | `<div class="codebox">`，內文保留換行；`.h` 標題、`.k` 關鍵字、`.c` 註解。專案說明頁用 |
| 品牌列 | `.brandrow > .logo(🦉) + div > b + small` |
| 吉祥物 | `<div class="buddy">🦉</div>` ＋ `<div class="speech">…</div>`。只放在 cover／end；內頁使用時要搭配 `.pad.r`，並改用 `.buddy.sm` |

- **不要寫 inline `style=`。** `check.py` 會對 SVG 以外的 `style=` 給 warning。
- 下面這些由 `deck.js` 自動產生，**不要手寫**：
  - 翻頁導覽列 `.nav`
  - 頁碼 `.pageno`
  - 引用 tooltip `.cite-tip`
  - 「回到引用處」按鈕
- `deck.js` 要求的結構：
  - `.stage#stage > .deck > section.slide`，第一張 slide 加 `active`。
  - `.cite[data-ref]` 從 `<script id="sources">` 取引文；點下去會跳到同 id 的 `.qt[data-id]` 並高亮。

## 5. SVG 圖的畫法

現有三篇論文的 method 圖都照這套畫，新的圖也一樣：

```html
<svg viewBox="0 0 600 336" font-family="M PLUS Rounded 1c, Noto Sans TC, sans-serif" font-weight="800" text-anchor="middle">
<defs><marker id="ah-<短名>" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#2E5C74"/></marker></defs>
<rect x="…" y="…" width="…" height="…" rx="12" fill="#D6EEF6" stroke="#2E5C74" stroke-width="2.5"/>
<text x="…" y="…" font-size="16" fill="#2E5C74">元件名</text>
<text x="…" y="…" font-size="14" fill="#41505A" font-weight="500">一行說明</text>
<line … stroke="#2E5C74" stroke-width="3" marker-end="url(#ah-<短名>)"/>
</svg>
```

- **元件**畫成圓角矩形（`rx` 10–14），用 navy 外框，`stroke-width` 2.5。底色用 sky-soft、blush-soft 或 paper。
- **資料流**用 navy 箭頭，`stroke-width` 3。marker 的 `id` 要加上該頁的短名（例如 `ah-rag`），避免兩頁的 id 撞名。
- **這篇的新元件**用 yellow `#F7E6A8` 底、外框加粗到 3，並在 `.cap` 說明「黃色 = …」。
- **文字**：
  - 元件名用 16、navy、粗體。
  - 說明用 14、ink、`font-weight="500"`。
  - 箭頭旁的註記用 14、blue。
  - 字級一律 ≥ 14。
  - 內容用英文術語或短中文。
- 顏色只能用 §2 列的 10 色，並且寫成 SVG 屬性（`fill=`、`stroke=`），不要寫 `style=`。
- 寬度交給 `.figure svg{width:100%}` 處理，只要設好 `viewBox`。單獨放的圖用 600 寬左右；放在 `.split` 左欄也一樣。
- 改畫原文的 Figure 時，在 `.cap` 註明「依原文 Figure N 簡化重繪」。

## 6. 品牌

- 品牌是「Paper Memory 論文記憶庫」🦉（`CLAUDE.md` §6 鐵則 5）。只沿用手帳風的視覺語言，**不要使用其他網站的 logo、吉祥物圖片或名稱**。
- 封面要放 `.brandrow`；吉祥物 🦉 只放在 cover／end（規則見 §4）。
- `<title>` 格式：`{短名}｜Paper Memory`。

## 7. 新增元件

現有 class 真的不夠用時才新增：

1. 加到 `docs/assets/deck.css` 對應的 `/* ── … ── */` 區塊。
2. 只用 `:root` 的 token（`var(--navy)` 等），不要寫死新的色碼。
3. 照 §1 的手法：3px navy 描邊、硬陰影、必要時微旋轉、標題用 `--round`。
4. **同步更新本 skill §4 的元件表。** 這張表是唯一的元件清單，`deck.css` 第一行的註解也指向這裡。
5. 用新元件的那一頁，用 `python -m http.server -d docs 8000` 打開看一次。

## 8. 交出前自我檢查

- [ ] 沒有 inline `style=`（SVG 屬性除外），只用了 §4 的 class。
- [ ] 每頁 ≤ 260 字（引文頁 ≤ 900），`h2` ≤ 18 字，打開看沒有溢出或捲軸。
- [ ] SVG：字級 ≥ 14、只用 10 色、新元件用黃底，並在 `.cap` 說明。
- [ ] 吉祥物只出現在 cover／end，或內頁用了 `.pad.r` ＋ `.buddy.sm`。
- [ ] 沒有手寫 `.nav`、`.pageno`、tooltip；第一張 slide 有 `active`。
