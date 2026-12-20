---
type: concept
tags: [concept]
---
# Self-Attention

> 同一個序列裡的每個位置彼此計算關聯度，用加權和得到新的表示；任兩個位置之間只隔一步。

## 出現於
- [[transformer-2017]] — 核心運算，完全取代 RNN 的遞迴
- [[bert-2018]] — 用雙向 self-attention，每個 token 同時看左右文（GPT 只看左邊）
