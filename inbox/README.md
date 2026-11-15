# 📥 inbox

把論文 PDF 丟進這個資料夾，然後在 Claude Code 說：

> 處理 inbox

也可以直接輸入 `/paper-inbox`。

每一篇都會依序處理：

1. 取 slug，跟你確認
2. 導讀：學習或直接輔助模式
3. 寫 memory
4. 產生導讀簡報

全部完成，並且 `check.py` 通過之後，PDF 才會從這裡**移到 `papers/<slug>/paper.pdf` 歸檔**。

- 處理到一半中斷的 PDF 會留在這裡，下次可以繼續。
- 這個資料夾裡的 PDF 不會被 git 追蹤，因為版權考量不公開。
