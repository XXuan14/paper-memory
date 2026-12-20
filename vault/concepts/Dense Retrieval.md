---
type: concept
tags: [concept]
---
# Dense Retrieval

> 用神經網路把 query 和文件都編成向量，再用內積找最相近的文件（相對於 BM25 這類字詞比對）。

## 出現於
- [[rag-2020]] — 檢索器採用 DPR（BERT bi-encoder ＋ MIPS）
- [[dpr-2020]] — 提出 DPR：兩個 BERT 編碼器＋內積，大勝 BM25
