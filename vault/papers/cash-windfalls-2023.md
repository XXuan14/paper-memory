---
title: "Do Cash Windfalls Affect Wages? Evidence from R&D Grants to Small Firms"
short: "Cash Windfalls"
slug: cash-windfalls-2023
aliases: ["Cash Windfalls", "Do Cash Windfalls Affect Wages?"]
authors: ["Sabrina T. Howell", "J. David Brown"]
year: 2023
venue: "The Review of Financial Studies 36(5)"
arxiv: ""
mode: learn
read_date: 2026-12-20
oneliner: "研發補助讓原有員工加薪，年資越長收益越大，支持企業內部的隱性股權融資。"
tags: [paper, economics, corporate-finance, wages, causal-inference]
concepts: ["[[Natural Experiment]]", "[[Regression Discontinuity Design]]", "[[Implicit Equity Financing]]", "[[Backloaded Wage Contracts]]", "[[Rent Sharing]]"]
builds_on: []
related: ["[[daughter-penalty-2025]]"]
---
# Cash Windfalls（2023）— Do Cash Windfalls Affect Wages? Evidence from R&D Grants to Small Firms

## 🎯 Core Idea
**一句話**：財務受限企業可透過遞延薪資向員工取得隱性融資，並在財務狀況改善後給予員工補償。[[#^p27-c6|p.27]]

作者估計研發補助使員工平均年收入立即增加 2.9%。[[#^p1-c2|p.1]] 加薪集中於原有員工，效果隨年資線性增加，支持隱性股權融資（Implicit Equity Financing）的解釋。[[#^p37-c5|p.37]]

## 🔬 Research Method
1. **資料**：美國能源部（DOE）SBIR 研發補助申請資料（1995–2013），連結 Census Bureau 企業與員工行政資料及 IRS W-2 年收入。[[#^p2-c3|p.2]]
2. **制度**：評審先在各細分科技競賽內排名，中央辦公室再決定補助門檻；評審排名時不知道門檻。[[#^p6-c4|p.6]] 補助資金取得後，支出用途沒有事後監督。[[#^p6-c3|p.6]]
3. **因果識別**：採斷點迴歸設計（RDD），利用門檻兩側的企業估計局部處理效果，並檢查排名操縱及基期特徵的連續性。[[#^p12-c7|p.12]]
4. **縱貫比較**：比較獲補助與未獲補助企業在補助前後的薪資變化；排名是離散變數，因此結合差異中的差異（DiD）的思路以強化識別。[[#^p13-c4|p.13]] [[#^p14-c10|p.14]]
5. **辨別機制**：比較原有員工與新進員工、不同年資的薪資反應，並檢查後續成長、生產力能否解釋結果。[[#^p37-c5|p.37]]

## 📖 Story Line
- **問題**：企業獲得一次性外生現金流入後，員工薪資會如何改變？[[#^p1-c2|p.1]]
- **缺口**：既有文獻難以區分生產力提升、利潤分享與遞延薪資契約等可能機制。[[#^p2-c2|p.2]]
- **方法**：利用政府研發補助的排名門檻與員工縱貫資料辨識現金流效果。[[#^p12-c7|p.12]] [[#^p14-c10|p.14]]
- **證據**：年收入平均立即增加 2.9%，受益集中於原有員工，且效果隨年資線性增加。[[#^p1-c2|p.1]] [[#^p37-c5|p.37]]
- **結論**：企業可透過遞延薪資取得隱性股權融資，待支付能力改善時回饋員工；生產力成長不足以完整解釋薪資變化。[[#^p27-c6|p.27]] [[#^p37-c5|p.37]]

## 💡 Takeaway
1. **隱性股權融資**：可以從企業融資的角度理解員工願意接受較低初始薪資的原因，以及現金流好轉時的補償。[[#^p27-c6|p.27]]
2. **檢查內生性**：使用 RDD 時須檢查排名是否可能遭操縱、門檻如何形成，以及基期特徵是否連續。此案例以先排名後定門檻的程序支持識別。[[#^p12-c7|p.12]] [[#^p6-c4|p.6]] [[#^p7-c5|p.7]]
3. **外部效度**（AI 補充，使用者認同）：樣本主要為能源相關小型科技企業，推廣至大型或財務不受限企業時須審慎。[[#^p7-c1|p.7]] [[#^p37-c5|p.37]]

## 🏆 Contribution
1. **現金流的因果證據**：以補助作為一次性現金流衝擊，估計平均員工年收入立即成長 2.9%。[[#^p1-c2|p.1]]
2. **新機制**：提出企業內部的隱性股權融資，員工先犧牲薪資，再於企業價值與支付能力改善時取得回報。[[#^p27-c6|p.27]]
3. **辨識機制的異質性證據**：原有員工受益，且年資越長效果越大；生產力與成長不足以完整解釋此薪資反應，為利潤分享研究提供動態契約視角。[[#^p37-c5|p.37]] [[#^p5-c5|p.5]]

## 📄 原文關鍵段落
> "In a regression discontinuity design, we find that the grant immediately increases average annual employee-level earnings by 2.9%. This benefit accrues only to incumbent employees and rises with job tenure." ^p1-c2

> "Thus far, it has been difficult to disentangle the effects on wages of productivity growth from profit-sharing (Card et al. 2018) or to test for evidence of backloaded wage contracts." ^p2-c2

> "We approximate this using a regression discontinuity (RD) design, which estimates a local average treatment effect around a cutoff in a running variable. ... The primary concern is whether firm ranks are manipulated around the cutoff" ^p12-c7

> "Through backloaded wage contracts, the financially constrained firm funds its growth by providing implicit equity to employees, initially underpaying them and then paying them more when the firm’s value and ability to pay improve." ^p27-c6

> "We show that the cash flow shock increases wages only among incumbent employees, and this effect increases linearly in job tenure. While the one-time shock may have permanent effects, growth and productivity increases do not fully explain the effects on wages." ^p37-c5

### 📎 其他引用出處
> "We use applications between 1995 and 2013 ... Small Business Innovation Research (SBIR) grants. ... employee-level Internal Revenue Service (IRS) W-2 annual earnings data." ^p2-c3

> "The firm proposes to use the grant for R&D in its application, but there is no monitoring or enforcement once the firm receives the lump sum." ^p6-c3

> "The program official does not know the award cutoff (the number of grants in a competition) when she conducts the ranking. ... which determines the cutoff." ^p6-c4

> "Many can be described as high-tech startups. A drawback is that the sample is not representative of all U.S. firms (we discuss representativeness below)." ^p7-c1

> "the cutoff decision is exogenous to the ranking process. ... Observable variables do not predict competition cutoffs." ^p7-c5

> "PostAwardi,j,t is the interaction between Posti,j,t and Awardi,j." ^p13-c4

> "a panel setting can add a differences-in-differences aspect to the RD design, enabling the much weaker condition of local continuity in differences" ^p14-c10

> "This enables us to present the novel insight that observations of “profit-sharing” may in part reflect the dynamic nature of backloaded wage contracts." ^p5-c5

> "The firm should also “owe” the most to the incumbent employees who have been at the firm the longest." ^p28-c3

## 💬 討論紀錄
> 模式：learn（學習）· 2026-12-20

使用者要求依序提問五個導讀重點，等本人回答後再回饋，每個主要主張附原文段落 ID。

### 第 1 題｜Story Line
**AI 提問**：作者認為過去研究企業與員工薪資關係時，有什麼尚未解決的問題？這篇論文想填補什麼研究缺口？

**使用者原話**

> 當企業獲得一筆外生的現金流入時，員工的薪資會不會上升？
> 如果薪資真的上升了，這是因為生產力提升，還是單純因為企業公司手頭現金變多、財務壓力減輕，所以多給員工薪水?
> 現有文獻的局限，難以區分「生產力提升」帶來的加薪與純粹的「利潤分享」 。

**AI 回饋**：正確掌握研究缺口；另補充作者也想檢驗遞延薪資契約。[[#^p2-c2|p.2]]

**雙方確認的定稿**：本研究探討外生現金流入如何影響員工薪資，藉此區分生產力提升、利潤分享與遞延薪資契約等可能機制。[[#^p2-c2|p.2]]

### 第 2 題｜Core Idea
**AI 提問**：如果只能用一句話向同學解釋這篇論文最核心的發現，你會怎麼說？

**使用者原話**

> 受約束的企業可能先「欠」員工工資，待資金充裕時再償還 ，而員工相信公司賺錢後會補償他。
> 企業獲得補助後，員工平均年薪會立刻上升，幅度約落在 3% 左右。

**AI 回饋**：機制與增幅理解正確，精確數字為 2.9%。[[#^p1-c2|p.1]] 受益集中在原有員工並隨年資增加；作者認為未來回報隨企業財務狀況變化，近似隱性股權融資。[[#^p28-c3|p.28]] [[#^p27-c6|p.27]]

**雙方確認的定稿**：財務受限企業可透過遞延薪資向員工取得隱性融資，並在財務狀況改善後給予員工補償。[[#^p27-c6|p.27]]

### 第 3 題｜Research Method
**AI 提問**：作者如何利用政府研發補助，估計現金流入對員工薪資的因果效果？

**使用者原話**

> 利用RDD比較小型科技業，用有沒有得到補助在門檻附近前後的排名比較，判斷補助的因果效果

**AI 回饋**：抓到 RDD 核心；補充門檻兩側可比較的企業，以及運用縱貫資料比較補助前後之薪資變化。[[#^p12-c7|p.12]] [[#^p14-c10|p.14]]

**雙方確認的定稿**：利用政府補助的排名門檻，比較獲補助與未獲補助企業前後的薪資變化，估計現金流入的因果效果。[[#^p12-c7|p.12]] [[#^p14-c10|p.14]]

### 第 4 題｜Contribution
**AI 提問**：相較於過去的企業薪資研究，這篇論文提出了什麼新的觀點？你認為哪一項實證發現最能支持這個觀點？

**使用者原話**

> 現金流衝擊對薪資影響的直接因果證據，實驗結果證實，即使不涉及生產力變動，單純的現金流入也會直接帶動員工薪資成長約 2.9%
> 提出「隱性股權融資」機制，且回報與員工的「年資」呈線性正相關

**AI 回饋**：抓到兩項研究貢獻；將「不涉及生產力變動」修正為「生產力提升不足以解釋初期薪資變化」。[[#^p37-c5|p.37]]

**雙方確認的定稿**：提供現金流衝擊使員工年薪平均增加 2.9% 的因果證據，並提出隱性股權融資機制，解釋加薪集中於原有員工且隨年資線性增加的現象。[[#^p1-c2|p.1]] [[#^p37-c5|p.37]]

### 第 5 題｜Takeaway
**AI 提問**：讀完這篇論文後，你學到了哪些可以應用於其他經濟或財務研究的觀念與方法？這篇研究又有哪些限制？

**使用者原話**

> 1. 隱性股權融資機制
> 2. 補助的評審可能對某些產業有偏好，是內生決定的

**AI 回饋**：評審偏好涉及內生性；評審確實有排名裁量權，但制度是先排名、再由中央辦公室決定門檻，藉此降低門檻附近的選擇偏誤。[[#^p6-c4|p.6]] [[#^p7-c5|p.7]] AI 另補充樣本的外部效度限制。[[#^p7-c1|p.7]]

**雙方確認的定稿**：隱性股權融資提供理解企業融資與薪資決策的新視角；RDD 需要檢查門檻外生性與排名操縱的可能性；樣本主要為小型科技公司，須審慎推廣結果。[[#^p27-c6|p.27]] [[#^p12-c7|p.12]] [[#^p7-c1|p.7]]

## 🔗 知識關聯
- **Builds on**：目前 vault 內無直接繼承的論文。
- **Related**：[[daughter-penalty-2025]] — 兩篇皆以準實驗研究收入變化與因果機制；本篇利用補助排名門檻，該篇利用第一胎性別近乎隨機的特性。[[#^p12-c7|p.12]]
- **Concepts**：[[Natural Experiment]]、[[Regression Discontinuity Design]]、[[Implicit Equity Financing]]、[[Backloaded Wage Contracts]]、[[Rent Sharing]]。
