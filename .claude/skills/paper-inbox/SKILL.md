---
name: paper-inbox
description: 處理 inbox/ 裡的論文 PDF。使用者說「處理 inbox」「inbox 有新論文」「看一下 inbox」，或輸入 /paper-inbox 時使用：逐篇導讀並產生 memory 與簡報，完成後把 PDF 從 inbox/ 歸檔到 papers/<slug>/。
---

# paper-inbox：處理 inbox/

`inbox/` 是放論文的入口。使用者把 PDF 丟進去，這個 skill 會逐篇跑完整個導讀流程，最後把 PDF 歸檔到 `papers/`。

## Step 1｜看 inbox 裡有什麼

```bash
python tools/inbox.py list
```

- 如果 inbox 是空的，告訴使用者把 PDF 丟進 `inbox/`，然後結束。
- 標成「⚠ 與已歸檔的 X 相同」的檔案是重複丟入，不需要再導讀。直接執行 `python tools/inbox.py archive inbox/<file> --slug X` 清掉副本。

## Step 2｜取 slug，跟使用者確認一次

依照每篇第一頁的開頭（標題、年份、會議），按 CLAUDE.md §3 的規則提出 slug（`<短名>-<年份>`）。把「檔名 → slug」和處理順序**一次列出來**，讓使用者確認或修改。

如果 `papers/<slug>/chunks.jsonl` 或 `vault/papers/<slug>.md` 已經存在，代表上次處理到一半就中斷了。問使用者要**接續**還是**重來**。

## Step 3｜一次處理一篇（不要平行處理）

每一篇依序做：

1. **切段**：直接讀 inbox 裡的檔案，**先不要移動它**。
   ```bash
   python tools/pdf2chunks.py inbox/<file>.pdf --slug <slug>
   ```
2. **導讀**：執行 skill **`paper-reading`**。Step 0 的切段已經完成，從讀 `fulltext.md` 開始，接著問模式、討論，最後寫 memory。
3. **做網頁**：執行 skill **`paper-page`**。
4. **歸檔**：
   ```bash
   python tools/inbox.py archive inbox/<file>.pdf --slug <slug>
   ```
   - 它會先跑 `check.py`。0 error 才會把 PDF 移到 `papers/<slug>/paper.pdf`，並在 `meta.json` 記下原始檔名和歸檔日期。
   - 如果失敗，PDF 會留在 inbox。修好 error 之後再執行一次 archive。
5. **回報並詢問**：告訴使用者 memory 和網頁的路徑，再問要不要繼續下一篇。使用者說先停，就停在這裡；剩下的 PDF 留在 inbox，下次可以接著處理。

## Step 4｜全部處理完

1. 再跑一次 `python tools/inbox.py list`，確認 inbox 已經清空。
2. 提醒使用者：要 `git commit` 加上 `git push`，網站才會更新。**除非使用者要求，不要自己 push。**
