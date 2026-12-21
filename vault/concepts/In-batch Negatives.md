---
type: concept
tags: [concept]
---
# In-batch Negatives

> 對比式訓練的技巧：同一個 batch 裡，別題的正確答案就拿來當這一題的負樣本，不必另外準備，batch 越大負樣本越多。

## 出現於
- [[dpr-2020]] — 訓練 dual-encoder 的關鍵，再加一個 BM25 hard negative 效果最好
