---
title: "Attention Is All You Need"
short: "Transformer"
slug: transformer-2017
aliases: ["Transformer", "Attention Is All You Need"]
authors: ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit", "et al."]
year: 2017
venue: "NIPS 2017"
arxiv: "1706.03762"
mode: assist
read_date: 2026-11-15
oneliner: "拿掉 RNN 與 CNN，只用 attention 建 encoder-decoder：更能平行、訓練更快、翻譯更好。"
tags: [paper, attention, architecture, machine-translation]
concepts: ["[[Self-Attention]]", "[[Multi-Head Attention]]", "[[Positional Encoding]]", "[[Encoder-Decoder]]"]
builds_on: []
related: []
---
# Transformer（2017）— Attention Is All You Need

## 🎯 Core Idea
**一句話**：序列轉換不一定需要 RNN 或 CNN。只靠 attention 就能建出 encoder-decoder，而且更能平行化、訓練時間更短。[[#^p1-c6|p.1]]

RNN 要沿著序列位置一步一步計算，所以同一個訓練樣本內沒辦法平行，序列越長越吃虧。[[#^p2-c2|p.2]] Transformer 讓每個位置直接 attend 到所有位置，一層 self-attention 只需要常數個循序步驟就能連接任意兩個位置；RNN 則需要 O(n) 步。[[#^p6-c11|p.6]]

## 🔬 Research Method
1. **Encoder-Decoder 骨架**：encoder 疊 N = 6 層，每層是 multi-head self-attention 加上 position-wise FFN，外面再包 residual 和 LayerNorm。[[#^p3-c2|p.3]]
2. **Scaled Dot-Product Attention**：Q 和 K 做點積後除以 √d_k，經過 softmax 再對 V 加權。[[#^p4-c3|p.4]] 除以 √d_k 是為了避免點積太大，把 softmax 推進梯度極小的區域。[[#^p4-c6|p.4]]
3. **Multi-Head Attention**：8 個 head 在不同的表示子空間平行做 attention，最後串接起來。[[#^p5-c2|p.5]]
4. **Decoder masking**：遮住未來的位置，讓第 i 個位置的預測只能依賴 i 之前的輸出，維持 auto-regressive。[[#^p3-c3|p.3]]
5. **Positional Encoding**：模型沒有遞迴也沒有卷積，順序資訊要另外補，所以在 embedding 上加 sin/cos 位置編碼。[[#^p6-c3|p.6]]

## 📖 Story Line
- **問題**：序列建模與轉換（語言模型、機器翻譯）的主流是 RNN／LSTM 的 encoder-decoder。[[#^p2-c1|p.2]]
- **缺口**：RNN 的循序計算讓樣本內無法平行。[[#^p2-c2|p.2]] Attention 雖然已經很重要，但幾乎都是搭配 RNN 使用。[[#^p2-c3|p.2]]
- **方法**：Transformer 完全不用遞迴，只靠 attention 建立輸入與輸出之間的全域依賴。[[#^p2-c4|p.2]]
- **證據**：WMT14 英翻德拿到 28.4 BLEU，比包含 ensemble 在內的既有最佳結果高出 2 BLEU 以上。[[#^p8-c9|p.8]]
- **結論**：這是第一個完全基於 attention 的序列轉換模型。[[#^p10-c6|p.10]] 作者計畫把它延伸到影像、聲音等其他模態。[[#^p10-c8|p.10]]

## 💡 Takeaway
1. **用三把尺比較架構**：每層計算量、可平行的程度、長距離依賴的路徑長度。這是很好用的架構分析框架。[[#^p6-c9|p.6]] [[#^p6-c10|p.6]]
2. **小設計背後有理由**：√d_k 縮放是為了避免 softmax 飽和。讀方法時要一直追問「為什麼這樣設計」。[[#^p4-c6|p.4]]
3. **天下沒有白吃的午餐**：序列很長時，self-attention 要改成只看鄰近範圍（restricted），最長路徑就會變成 O(n/r)。這為後來的長文本研究埋下伏筆。[[#^p7-c1|p.7]]

## 🏆 Contribution
1. 提出 Transformer，第一個完全基於 attention、不使用遞迴層的序列轉換架構。[[#^p10-c6|p.10]]
2. 提出 scaled dot-product attention 和 multi-head attention 這兩個核心元件。[[#^p4-c3|p.4]] [[#^p5-c2|p.5]]
3. 翻譯品質達到 SOTA，訓練成本卻大幅下降：base 模型只訓練 12 小時（8 張 P100）。[[#^p8-c9|p.8]] [[#^p7-c6|p.7]]
4. 沒有針對任務調整，就能泛化到英文成分句法分析。[[#^p10-c4|p.10]]

## 📄 原文關鍵段落
> "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely." ^p1-c6

> "This inherently sequential nature precludes parallelization within training examples, which becomes critical at longer sequence lengths, as memory constraints limit batching across examples." ^p2-c2

> "We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients" ^p4-c6

> "Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. With a single attention head, averaging inhibits this." ^p5-c2

> "the big transformer model (Transformer (big) in Table 2) outperforms the best previously reported models (including ensembles) by more than 2.0 BLEU, establishing a new state-of-the-art BLEU score of 28.4." ^p8-c9

### 📎 其他引用出處
> "a self-attention layer connects all positions with a constant number of sequentially executed operations, whereas a recurrent layer requires O(n) sequential operations." ^p6-c11

> "Recurrent neural networks, long short-term memory [13] and gated recurrent [7] neural networks in particular, have been firmly established as state of the art approaches in sequence modeling and transduction problems" ^p2-c1

> "In all but a few cases [27], however, such attention mechanisms are used in conjunction with a recurrent network." ^p2-c3

> "In this work we propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies between input and output." ^p2-c4

> "The encoder is composed of a stack of N = 6 identical layers. Each layer has two sub-layers. The first is a multi-head self-attention mechanism, and the second is a simple, position-wise fully connected feed-forward network." ^p3-c2

> "This masking, combined with fact that the output embeddings are offset by one position, ensures that the predictions for position i can depend only on the known outputs at positions less than i." ^p3-c3

> "We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values." ^p4-c3

> "Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequence, we must inject some information about the relative or absolute position of the tokens in the sequence." ^p6-c3

> "One is the total computational complexity per layer. Another is the amount of computation that can be parallelized, as measured by the minimum number of sequential operations required." ^p6-c9

> "The third is the path length between long-range dependencies in the network." ^p6-c10

> "self-attention could be restricted to considering only a neighborhood of size r in the input sequence centered around the respective output position. This would increase the maximum path length to O(n/r)." ^p7-c1

> "We trained the base models for a total of 100,000 steps or 12 hours." ^p7-c6

> "Transformer (base model) 27.3 38.1 3.3 · 1018 Transformer (big) 28.4 41.8 2.3 · 1019" ^p8-c6

> "On the WMT 2014 English-to-French translation task, our big model achieves a BLEU score of 41.0" ^p8-c10

> "Our results in Table 4 show that despite the lack of task-specific tuning our model performs surprisingly well" ^p10-c4

> "In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used in encoder-decoder architectures with multi-headed self-attention." ^p10-c6

> "We plan to extend the Transformer to problems involving input and output modalities other than text and to investigate local, restricted attention mechanisms to efficiently handle large inputs and outputs such as images, audio and video." ^p10-c8

## 💬 討論紀錄
> 模式：assist（直接輔助）· 2026-11-15

- **使用者**：Demo 的 memory「全部用直接輔助模式」產生（AI 直接完成五個重點，並附上出處）。
- **AI 檢索紀錄**（`tools/retrieve.py transformer-2017 "<query>" -k 3`）：
  - Core Idea：`propose Transformer based solely on attention dispensing with recurrence` → p1-c6、p2-c4、p2-c7
  - Story Line（缺口）：`sequential nature precludes parallelization` → p2-c2、p6-c9、p2-c4
  - Method：`scaled dot-product attention queries keys values` → p4-c3、p4-c1、p4-c7
  - Method：`multi-head attention representation subspaces` → p5-c2、p4-c1、p5-c6
  - Method：`positional encoding sine cosine` → p6-c4、p6-c3、p9-c8
  - Takeaway：`path length long-range dependencies self-attention` → p6-c10、p6-c2、p6-c1
  - Contribution：`BLEU state of the art training cost` → p8-c1、p8-c10、p8-c9
  - 結論與未來方向：`future attention-based models other modalities` → p10-c8、p10-c6、p7-c1
- **AI 註記（讀數字要對表格）**：摘要寫英翻法 41.8 BLEU，[[#^p1-c6|p.1]] 但 6.1 節正文寫 41.0，[[#^p8-c10|p.8]] 表 2 的 Transformer (big) 則是 41.8。[[#^p8-c6|p.8]] 引用這個數字時以表格為準，並註明這個不一致。

## 🔗 知識關聯
- **Builds on**：vault 裡還沒有收錄它的前身。論文中提到的前作有 additive attention、ConvS2S、ByteNet 等（尚未收錄）。
- **Built upon by**：[[rag-2020]]。RAG 的生成器 BART 就是一個預訓練的 seq2seq transformer，並引用了本篇。
- **Built upon by**：[[bert-2018]]。BERT 的架構就是多層雙向的 Transformer encoder。
- **Concepts**：[[Self-Attention]] · [[Multi-Head Attention]] · [[Positional Encoding]] · [[Encoder-Decoder]]
