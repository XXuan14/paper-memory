---
title: "The Daughter Penalty"
short: "Daughter Penalty"
slug: daughter-penalty-2025
aliases: ["Daughter Penalty", "The Daughter Penalty"]
authors: ["Sonia Bhalotra", "Damian Clarke", "Angelina Nazarova"]
year: 2025
venue: "IZA DP No. 17817"
arxiv: ""
mode: assist
read_date: 2026-11-15
oneliner: "第一胎是女兒時，英國媽媽的收入損失比生兒子時大得多：女兒讓家庭分工變得更傳統。"
tags: [paper, economics, gender, child-penalty, causal-inference]
concepts: ["[[Child Penalty]]", "[[Event Study]]", "[[Natural Experiment]]", "[[Gender Norms]]"]
builds_on: []
related: []
---
# Daughter Penalty（2025）— The Daughter Penalty

## 🎯 Core Idea
**一句話**：生小孩之後，母親相對父親的收入損失（child penalty）在第一胎是**女兒**時更大，作者稱為 daughter penalty。[[#^p39-c2|p.39]]

Child penalty 指的是生小孩對母親的影響相對於父親的差距。[[#^p4-c1|p.4]] 作者利用「第一胎性別近乎隨機」的特性，比較第一胎是女兒和是兒子的家庭。[[#^p4-c2|p.4]] 生產後五年平均下來，生兒子的母親收入少了約 3%，生女兒的母親少了約 26%。[[#^p4-c3|p.4]]

## 🔬 Research Method
1. **資料**：英國家戶追蹤調查（UKHLS）。[[#^p8-c4|p.8]] 取 2009–2019 共十波的平衡面板，只納入在樣本期間內才第一次當父母的人。[[#^p9-c2|p.9]] 合計 7,480 個 parent×year 觀測值。[[#^p9-c3|p.9]]
2. **識別策略**：在「已經決定生小孩」的條件下，把第一胎性別視為隨機。[[#^p4-c2|p.4]] 生產前的家長特徵，在 5% 顯著水準下都無法拒絕兩組相等。[[#^p13-c1|p.13]]
3. **模型**：以 Kleven et al.（2019b）的 child penalty event-study 模型為基準。[[#^p14-c4|p.14]] 女兒組、兒子組分開估計，再用一個與孩子性別交互的合併模型，直接檢定兩組係數是否相同。[[#^p16-c13|p.16]]
4. **Daughter penalty 的定義**：child penalty 本身已經是「母減父」的差，再取「女兒減兒子」的差。[[#^p4-c3|p.4]] [[#^p22-c3|p.22]]
5. **進一步看家裡發生什麼**：家務與育兒分工、性別態度、後續生育、婚姻滿意度、心理健康（SF12）。[[#^p5-c2|p.5]] [[#^p6-c3|p.6]]

## 📖 Story Line
- **問題**：生小孩之後，母親的勞動市場損失遠大於父親，也就是 child penalty。[[#^p4-c1|p.4]]
- **缺口**：既有的估計都假設，不論生的是女兒還是兒子，第一代的 child penalty 都一樣。[[#^p5-c1|p.5]]
- **方法**：利用第一胎性別的隨機性，搭配 UKHLS 的 event study，比較女兒和兒子的家庭。[[#^p4-c2|p.4]]
- **證據**：收入 penalty 是 3% 對 26%，就業 penalty 是 6% 對 20%。[[#^p4-c3|p.4]] 生女兒後，家務分工的差距擴大 43%；生兒子後只擴大 27%。[[#^p5-c3|p.5]]
- **結論**：女兒的出生強化了家庭內的傳統性別分工，[[#^p39-c2|p.39]] 這可能是性別規範代代相傳的一個機制。[[#^p7-c3|p.7]]

## 💡 Takeaway
1. **自然實驗的思路**：找一個近乎隨機的變因（孩子性別）就能做因果推論，再用生產前的平衡檢定說服讀者。[[#^p4-c2|p.4]] [[#^p13-c1|p.13]]
2. **差上加差能消掉干擾**：child penalty 文獻常被質疑「生小孩的時機不是隨機的」，但比較女兒和兒子可以減輕這個疑慮。[[#^p7-c1|p.7]]
3. **資料的取捨**：行政資料樣本大，但沒有家務、心理健康這些變數；調查資料樣本小，卻能「看進家裡」。[[#^p7-c4|p.7]] 也因此有些結果不夠精確，解讀時要保守。[[#^p5-c2|p.5]]

## 🏆 Contribution
1. **新證據**：第一次指出英國的 child penalty（收入與就業）會隨第一胎性別而不同。[[#^p6-c4|p.6]]
2. **看進家裡**：daughter penalty 也反映在家務與育兒負擔、更高的後續生育機率、父親的婚姻滿意度，以及母親的心理健康上。[[#^p7-c2|p.7]]
3. **提出機制**：daughter penalty 可能是性別規範代間傳遞的一個機制。[[#^p7-c3|p.7]]
4. **反直覺的異質性**：大學學歷父母的 child penalty 比較小，daughter penalty 卻比較大；性別觀念較進步的父母也一樣。[[#^p7-c5|p.7]] [[#^p39-c2|p.39]]

## 📄 原文關鍵段落
> "This study identifies a daughter penalty which is essentially a larger child penalty on earnings when the child is a daughter rather than a son." ^p39-c2

> "Averaged over the five years after birth, we estimate that the earnings penalty is approximately 3% among mothers of sons and 26% among mothers of daughters. This is mirrored in differential employment rates. The employment penalty is approximately 6% for mothers of sons and 20% for mothers of daughters." ^p4-c3

> "All existing estimates constrain the child penalty in the first generation to be the same when daughters and sons are born." ^p5-c1

> "Our identification strategy is based on the assumption that the gender of the firstborn child is random conditional on the decision to have a child, to defend which we show balance on a rich set of predetermined characteristics between families with a firstborn son vs. a firstborn daughter." ^p4-c2

> "the daughter penalty (or, put differently, the larger child penalty associated with daughters relative to sons) is a potential mechanism for the inter-generational transmission of norms." ^p7-c3

### 📎 其他引用出處
> "IZA Discussion Papers often represent preliminary work and are circulated to encourage discussion." ^p2-c3

> "The impact of childbirth on the outcomes of the mother relative to the father is called the child penalty" ^p4-c1

> "we remove ethnic minorities from the data as the UKHLS oversamples them and we wish to avoid that manipulation of child sex through sex-selective abortion among Asians affects our findings for the broader population." ^p4-c5

> "Although event study estimates for some of these additional outcomes are imprecise, they reveal a fairly consistent pattern whereby families make a number of correlated adjustments that point in the direction of mothers taking on a more traditional home-maker role when a daughter (rather than a son) is born." ^p5-c2

> "Following the birth of a first son, the gap between mothers and fathers in the share of household chores they report doing alone increases by 27%. However, following the birth of daughters, this gap is estimated to increase by 43%." ^p5-c3

> "fathers of daughters are significantly more satisfied with their relationships than fathers of sons. ... mothers of girls suffer a larger drop in mental health than mothers of boys, while the mental health of the father is largely invariant to child gender." ^p6-c3

> "our primary contribution is that we provide new evidence showing that the child penalty in earnings and employment in the UK varies with the gender of the first born child." ^p6-c4

> "Concerns that arise in the child penalty literature over the identifying assumption that the timing of birth is idiosyncratic (Melentyeva and Riedel (2023), Bensnes et al. (2023)) are mitigated in our setting by our differencing between boy and girl births." ^p7-c1

> "Our second contribution is to show that the daughter penalty on earnings is mirrored in a daughter penalty in the burden of housework and childcare, with an increase in the chances of continued fertility, improved marital satisfaction among fathers, and deterioration of mental health among mothers." ^p7-c2

> "Our data constrain us with relatively small sample sizes, but they contain this additional information." ^p7-c4

> "while the child penalty is smaller among degree-educated parents, the daughter penalty is larger." ^p7-c5

> "This survey has been conducted in a representative sample of UK households across 13 waves between 2009 and 2023." ^p8-c4

> "In our analysis, we focus on the period before the pandemic, thus our sample consists of ten waves over the period from 2009 to 2019." ^p9-c2

> "The balanced sample includes 7,480 parent×year observations of individuals who have at least one child during the sample period." ^p9-c3

> "We cannot reject equality across child gender at the 5% level in all variables considered, and for a single variable (whether an individual has a degree), observe a marginally statistical difference across samples." ^p13-c1

> "We begin by estimating the canonical child penalty model of Kleven et al. (2019b)." ^p14-c4

> "While we could proceed with separate models, we implement this joint model as it provides a simple direct test of coefficient equality." ^p16-c13

> "Figure 3 panel (a) shows that a mother's earnings and the likelihood of employment declines significantly more following a daughter than following a son." ^p22-c3

## 💬 討論紀錄
> 模式：assist（直接輔助）· 2026-11-15

- **使用者**：用 `/paper-inbox` 處理 inbox，確認 slug 為 `daughter-penalty-2025`，選擇「直接輔助」模式。
- **AI 閱讀範圍**：直接通讀了 Introduction（p.4–8）、資料與樣本（p.8–9、p.13）、實證策略（p.14–17）、主要結果（p.21–22）和 Conclusion（p.39），再用檢索補出處。
- **AI 檢索紀錄**（`tools/retrieve.py daughter-penalty-2025 "<query>" -k 3~4`）：
  - Method（識別）：`first born girl random identification balance predetermined characteristics` → p4-c2、p16-c1、p3-c4
  - Method（檢定）：`pooled model interacted gender of the birth daughter penalty test` → p4-c2、p21-c2、p22-c3
  - Method（樣本）：`sample size number of parents mothers fathers` → p67-c14、p23-c1、p26-c8（命中的都是附錄表格，改用下一個 query）
  - Method（樣本）：`final sample consists of individuals births` → p9-c2、p9-c6、p12-c5
  - 證據：`daughter penalty earnings 26% mothers of daughters` → p4-c3、p36-c17、p35-c5
  - 證據：`child penalty earnings employment results mothers fathers` → p35-c4、p55-c2、p19-c1
  - Takeaway（限制）：`imprecise underpowered small sample limitation` → p7-c4、p9-c3、p48-c1
  - 其他結果：`mental health SF12 mothers of daughters drop` → p6-c3、p49-c26、p49-c53
  - 其他結果：`news sources voted conservative gender attitudes index` → p6-c1、p11-c3、p53-c6
  - 方法背景：`event study approach Kleven` → p42-c3、p4-c2、p17-c5
- **AI 註記（文件性質）**：這是 IZA Discussion Paper，屬於初步研究，還沒經過期刊定稿。[[#^p2-c3|p.2]]
- **AI 註記（解讀範圍）**：
  - 主要分析排除了少數族裔，結論適用的是英國的白人多數家庭。[[#^p4-c5|p.4]]
  - 家務、態度等延伸結果的估計不夠精確，作者自己也這麼說。[[#^p5-c2|p.5]]
- **AI 註記（工具）**：這份 PDF 的摘要是逐行排版，pdf2chunks 把它切成一行一段，所以引用都改用 Introduction 和 Conclusion 的完整段落。

## 🔗 知識關聯
- **Builds on**：vault 裡還沒有收錄它的前作。
  - 方法直接沿用 Kleven et al.（2019b）的 child penalty event study（尚未收錄）。[[#^p14-c4|p.14]]
  - 動機來自 Kleven et al.（2019a）：child penalty 會從父母傳給女兒（尚未收錄）。
- **與 vault 的關係**：這是 vault 裡第一篇經濟學論文，和 Transformer、RAG 沒有直接的引用關係。
- **Concepts**：[[Child Penalty]] · [[Event Study]] · [[Natural Experiment]] · [[Gender Norms]]
