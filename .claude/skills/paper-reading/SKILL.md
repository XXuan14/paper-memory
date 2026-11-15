---
name: paper-reading
description: 論文導讀。使用者丟了一篇論文 PDF、說「導讀這篇／幫我讀這篇論文」，或要釐清某篇論文的 core idea／method／story line／takeaway／contribution 時使用。支援學習模式（一步一步引導）與直接輔助模式（AI 直接整理並附原文出處），最後寫成 Obsidian memory。
---

# paper-reading：陌生論文導讀

開始前先讀 `CLAUDE.md` 的 §4（memory schema）和 §6（鐵則）。

## Step 0｜準備論文

1. 決定 slug（`<短名>-<年份>`）。
2. 依 PDF 的位置分兩種情況：
   - **PDF 在 `inbox/`**：改走 skill **`paper-inbox`**。切段時直接讀 inbox 裡的檔案，最後由 `tools/inbox.py archive` 歸檔，**中途不要移動 PDF**。
   - **其他位置**（例如使用者直接拖進終端機的路徑）：先把 PDF 複製到 `papers/<slug>/paper.pdf`，再執行 `python tools/pdf2chunks.py papers/<slug>/paper.pdf --slug <slug>`。
3. 讀 `papers/<slug>/fulltext.md`：至少讀完 Abstract、Introduction、Method、Experiments 的結論段和 Conclusion。
4. 看一下 `vault/papers/` 已經有哪些論文，之後判斷 `builds_on`／`related` 時會用到。

## Step 1｜問模式

用一個問題問使用者，選項有兩個：

- **學習模式（learn）**：我一題一題問你，你自己想，我給回饋和原文證據。適合要真的學會的時候。
- **直接輔助（assist）**：我直接整理好五個重點，每句都附原文出處（像 NotebookLM）。適合趕時間、先抓全貌的時候。

## Step 2A｜學習模式

依序處理五個導讀問題。**一次只問一題**，問完就停下來等使用者回答。

| # | 重點 | 引導問題（可依論文調整措辭） |
|---|---|---|
| 1 | Story Line | 「先看 Abstract 和 Intro：作者覺得現有方法**哪裡不夠好**？他們想解決什麼問題？」 |
| 2 | Core Idea | 「如果只能用一句話跟同學解釋這篇的核心想法，你會怎麼說？」 |
| 3 | Research Method | 「看方法章節／架構圖：資料從輸入到輸出經過哪幾個元件？哪一個是新的？」 |
| 4 | Contribution | 「作者宣稱的貢獻有哪些？你覺得哪一個實驗最能支持它？」 |
| 5 | Takeaway | 「讀完之後，有什麼觀念或技巧是你**可以帶走用在別的地方**的？有什麼限制？」 |

每一題都照這個循環走：

1. 先提問；可以順便指出「去看第幾頁的哪一段」，但**不給答案**。
2. 使用者回答之後，用 `python tools/retrieve.py <slug> "<英文 query>" -k 3` 找證據。
3. 給回饋：
   - 先說哪裡對了，再說哪裡漏了或誤解了。
   - 附 1–2 個原文出處（`p.X`＋引文）。
   - 若方向偏了，給提示，讓使用者再試一次，最多兩輪。
4. 雙方都同意之後，把定稿寫成一句話，進下一題。
5. 把每一輪的問答**照實**記到討論紀錄：使用者的話保留原文，可以去掉贅字。

## Step 2B｜直接輔助模式

1. 對五個重點分別下 1–3 個英文 retrieval query，例如：
   - Core Idea：`"we propose"`、`"main contribution"`
   - Method：`"architecture"`、`"model consists of"`、`"training objective"`
   - Story Line：`"however existing"`、`"limitation"`、`"results show"`
   - Contribution：`"we show"`、`"state of the art"`、`"ablation"`
   - Takeaway：`"discussion"`、`"future work"`、`"limitation"`
2. 用 BM25 的結果，再加上你自己讀全文的理解，寫出五個重點。**每一句主張後面都附 chunk id**。
3. 回覆給使用者時，像 NotebookLM 那樣附上出處：

   ```
   🎯 Core Idea：RAG 把預訓練 seq2seq 當參數記憶、把 Wikipedia 向量索引當非參數記憶，端到端一起微調。[p1-c5]
   ```

4. 問使用者有沒有要追問或修改的地方。有追問就回答（同樣附出處），並記進討論紀錄。
5. 討論紀錄要記下：使用者的請求、每一題用了哪些 query、命中哪些 chunk。

## Step 3｜寫 memory（1.2.3）

1. 以 `vault/templates/paper-memory.md` 為樣板，寫入 `vault/papers/<slug>.md`，格式完全照 CLAUDE.md §4。
2. 「原文關鍵段落」挑 3–6 段最關鍵的原文，優先順序：
   1. 摘要裡的主張
   2. 方法的定義
   3. 最重要的數字結果
   4. 作者自己說的限制或未來方向
3. 處理概念連結：對 frontmatter 裡的每個 `concepts`，檢查 `vault/concepts/<Concept>.md`。
   - 不存在就用下面的 stub 格式建立。
   - 已存在就在「出現於」底下補一行這篇論文。

```markdown
---
type: concept
tags: [concept]
---
# <Concept>

> 一句話定義（繁中）

## 出現於
- [[<slug>]] — 這個概念在這篇扮演的角色（一句話）
```

4. 判斷 `builds_on`：只填 vault 裡已經存在、而且這篇**直接使用或改良**的論文。其他有關但不是直接繼承的放 `related`。

## Step 4｜交棒

memory 寫好後，接著執行 skill **`paper-page`** 產生網頁。完成後回報：

- memory 的路徑
- 網頁的路徑
- `check.py` 的結果
