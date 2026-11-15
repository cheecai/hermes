# 剑桥经济面试补充题库 | Cambridge Economics — Supplementary Question Bank

> 本文件补充第一份题库（A-面试题库-Question-Bank.md），收录从 Tom Furber 题库、FOI 请求、
> Reddit/Student Room 2024–2025 申请季报告、各学院资源中新发掘的题目。

---

## 一、博弈论进阶 | Game Theory Extended

### G-1. Pirates & Gold（海盗分金 — 逆向归纳经典）

7 个海盗分 100 枚金币。规则：
1. 最年长的海盗提出分配方案
2. 所有海盗投票（提案者自己也投票）
3. ≥50% 同意则通过，否则提案者被扔下船，由次年长者重新提案
4. 海盗完全理性，优先级依次为：(1) 保命 (2) 拿最多金币 (3) 能多扔一个人就多扔

**最年长的海盗应该提出什么方案？**

> *提示：从 2 个海盗的情况开始逆向推理。*

---

### G-2. Witness Reporting a Crime（目击者报案博弈 — Tom Furber 原题）

一起犯罪发生在公共场所，有 n 个目击者。每个目击者可以选择报案或不报案。
- 如果报案：个人成本为 c，但只要有人报案，犯罪就会被破获，每个人都获得价值 v（v > c）
- 如果没人报案：大家都获得 0

(a) 什么时候单个人会报案？
(b) 两个目击者的纯策略纳什均衡是什么？
(c) n 个目击者，求混合策略纳什均衡中每个人报案的概率 p*。
(d) 至少一个人报案的概率是多少？随着 n 增加，这个概率怎么变化？（考虑"责任分散效应"）

> *提示：这是个经典的反公地悲剧 / bystander effect 模型。*

---

### G-3. Starbucks & McDonald's Clustering（霍特林模型）

为什么星巴克和麦当劳的店总是开得很近——在伦敦、东京、纽约，你经常能看到它们隔街相望？

> *提示：Hotelling's location model, spatial competition, median voter theorem analogue.*

---

## 二、宏观经济政策题 | Macro Policy (新)

### M-1. Minimum Wage Above Equilibrium

如果政府设定高于市场均衡的最低工资，劳动力市场会发生什么？

> *提示：标准模型预测失业，但注意 Card & Krueger 的实证挑战、买方垄断（monopsony）模型、以及不同劳动力市场结构的差异。*

### M-2. Stagflation Policy

"你如何应对通胀率上升同时失业率也在上升的局面？"

> *提示：供给冲击 → Phillips Curve 外移。货币政策 vs 财政政策的局限。1970s 石油危机的教训。*

### M-3. Reducing Inequality

"你会推出什么经济政策来减少英国的不平等？"

> *提示：税收（累进所得税、财富税）、转移支付（UBI）、教育投资、最低工资、工会力量。每种政策的 trade-off：效率 vs 公平，激励效应，政治可行性。*

### M-4. Tariff on Imports

"A country imposes a tariff on imported steel. Who gains and who loses?"

> *提示：国内生产者获益（生产者剩余增加），消费者受损（价格上升），政府获得关税收入。净福利损失（deadweight loss）。还要考虑：报复性关税、全球供应链、下游产业的竞争力。*

### M-5. Currency in a New Country

一个非洲新国家独立后引入自己的货币。国际市场如何决定它的价值？

> *提示：PPP（购买力平价）、利率平价、国际收支、政治稳定性/制度可信度、外汇储备。延伸到 impossible trinity（不可能三角）。*

### M-6. Currency Speculation

一个投机者如何通过货币投机获利？为什么固定汇率制度容易受到投机攻击？

> *提示：1992 年英镑 ERM 危机（George Soros）。不可能三角。央行为捍卫汇率需要消耗外汇储备或提高利率——两者都有极限。*

### M-7. Multiplier Effect

解释乘数效应。为什么政府支出增加 £1bn 可能使 GDP 增加超过 £1bn？

> *提示：初始支出 → 收入 → 消费 → 更多收入……边际消费倾向（MPC）决定了乘数的大小。也要讨论挤出效应（crowding out）和开放经济中的漏出（进口）。*

---

## 三、完全服务型经济体 | All-Service Economy

### S-1. Service-Only Economy

"一个经济体完全建立在服务业之上，可能吗？"

> *提示：比较优势 → 可以通过贸易获取实物商品（新加坡、香港模式）。但需要考虑：粮食安全、能源依赖、全球供应链中断风险。小国可行，大国难。*

### S-2. The Cheque on the Tropical Island

"A man pays for his holiday at a hotel on a tropical island by writing a cheque. The hotel owner uses the cheque to pay his butcher, who uses it to pay the farmer, who uses it to pay the hotel owner for a stay. The cheque circulates indefinitely — no one ever cashes it. Has anyone actually paid for the holiday?"

> *提示：**货币的本质**——这张支票成了岛上的内部货币。只要大家接受它作为支付手段，它就具有货币功能。引申：法定货币（fiat money）的本质、货币流通速度（velocity of circulation）。这是一道经典的"货币哲学"题。*

---

## 四、图表绘制题 | Graph Sketching（剑桥面试必考）

以下图表题来自历年面试报告和 Oxbridge 备考文献：

| # | 函数 | 关键特征 |
|---|------|---------|
| GS-1 | y = x ln(x) | x → 0⁺ 时 y → 0；x=1 时 y=0；极小值在 x=1/e |
| GS-2 | y = sin(x)/x | x → 0 时 y → 1（sinc 函数）；随 x 增大振幅衰减；偶函数 |
| GS-3 | y = 1/x + x | x → 0⁺ 渐近 +∞；极小值在 x=1；渐近线 y=x |
| GS-4 | y = eˣ/(1 − eˣ) | x → −∞ 时 y → 0；x → 0⁻ 时 y → −∞；x → 0⁺ 时 y → +∞ |
| GS-5 | y = (x−1)/x² | x → 0 时 ±∞；x=1 截 x 轴；x → ±∞ 时 y → 0 |
| GS-6 | y = sin(x²) | 频率随 \|x\| 增大而增加（不是周期函数！） |
| GS-7 | y = sin(x) + cos(x) | 可化为 √2·sin(x+π/4)；振幅 √2 |
| GS-8 | y = sin²(x) + cos²(x) | **恒等于 1**！面试官的陷阱——先让你紧张地分析一通，然后发现它就是个常数 |
| GS-9 | y² = (x−1)x² (x ≥ 0) | 隐函数；y = ±x√(x−1)；定义域 x ≥ 1；x=1 时 y=0 |
| GS-10 | y = 7 + 3cos(2x + π/2) | 三角函数变换；振幅 3，垂直平移 +7，周期 π，相位移动 −π/4 |

### 图绘策略（面试官想看到的）

1. **定义域**（Domain）—— 先确定 x 的定义范围
2. **截距**（Intercepts）—— x=0 时 y？y=0 时 x？
3. **渐近线**（Asymptotes）—— x → ±∞ 和分母为 0 的点
4. **对称性**（Symmetry）—— 偶函数/奇函数？
5. **导数**（Derivative）—— 单调性和极值点
6. **二阶导数**—— 凹凸性、拐点
7. **关键点**—— x=0, x=1, x=e, x=π…代入求值

> **重要**：面试时不要默默画图——要把每一步推理说出来！

---

## 五、CEO Pay & Inequality（Tom Furber 原题）

### 问题

CEO 的薪酬在过去几十年里相较普通工人大幅增长。为什么？这是好事还是坏事？政府应该干预吗？

> *提示：*
> - **为什么？** → 全球化（市场扩张，CEO 的边际产出增加）、自动化、工会力量下降、金融化、超级明星效应（winner-take-all markets）
> - **好事？** → 吸引顶尖人才，激励机制
> - **坏事？** → 贫富差距扩大，社会撕裂，可能并不反映真实生产力
> - **是否干预？** → 最高薪酬上限（如 2013 年瑞士公投）、累进税制、公司治理改革；但干预可能：人才外流、企业迁出

---

## 六、Land Economy / 交叉题目 | Cross-Disciplinary

以下几题来自 Cambridge Land Economy 面试，但经济申请者也常被问：

### LE-1. Greed — Good or Bad?

"贪婪是好事还是坏事？"

> *提示：Adam Smith 的"看不见的手"（自利 → 公共利益）vs Gordon Gekko 的"Greed is good"。区分 productive greed（创业激励）和 destructive greed（2008 金融危机）。制度设计：如何引导自利走向对社会有益的方向。*

### LE-2. Cambridge Transport Policy

"你会为剑桥设计什么样的交通政策？"

> *提示：拥堵收费（congestion charge）、自行车基础设施、公共交通补贴。外部性（externalities）——拥堵、污染。Pigouvian tax。回应式题目：面试官会追问实施细节和反对意见。*

### LE-3. Why Traffic Congestion in Cities?

"为什么城市交通总是拥堵？经济学可以给什么解决方案？"

> *提示：道路是公共品/共有资源 → 过度使用的悲剧。边际私人成本 < 边际社会成本。解决方案：拥堵收费（新加坡 ERP、伦敦 Congestion Charge）、增加供给的局限（induced demand）。*

---

## 七、Pre-Reading / Article Discussion 题

面试前常给一篇经济学文章让你读（10–20分钟），然后面试中讨论。

### 典型结构

1. "Summarise the author's main argument in your own words."
2. "What assumptions does the author make? Are they reasonable?"
3. "What evidence does the author present? Is it convincing?"
4. "What would you challenge in this argument?"
5. "How does this relate to topics you've studied?"

### 文章主题举例

- 最低工资的实证研究（Card & Krueger）
- 碳税 vs 碳交易
- 量化宽松的分配效应
- 人工智能对劳动力市场的影响
- 自由放任 vs 工业政策

---

## 八、面试形式最新变化（2025–2026）

| 要素 | 详情 |
|------|------|
| **入学考试** | TMUA（Test of Mathematics for University Admission）取代了 ECAA，所有经济申请人必考 |
| **面试结构** | 部分学院采取"invigilated session"——给你半小时独立做题，然后在后续面试中讨论你的答案 |
| **线上 vs 线下** | 取决于学院和申请者所在地。UK-based 大部分要求线下，海外一般线上 |
| **池系统** | 你可能会被第二所学院面试（pool interview），这是正常流程，不代表表现差 |

---

## 🎯 这些新题与第一份题库的关系

| 原题库覆盖 | 本补充新增 |
|------------|-----------|
| 微观：糖税、租金管制、垄断、弹性 | 最低工资、关税、Hotelling 模型、服务型经济 |
| 宏观：加息vs通胀、GDP、利率 | 不平等政策、物价螺旋、货币本质、乘数效应 |
| 博弈：囚徒困境、最后通牒 | 海盗分金、目击者报案、混合策略 |
| 数学：期望、贝叶斯、赌徒破产 | **10 道图表绘制题**（含陷阱题 sin²+cos²） |
| 批判思维：相关性≠因果、NHS伦理 | 贪婪的善恶、交通拥堵的经济学 |
| — | Pre-reading / article discussion 题 |
| — | CEO pay、货币投机、ERM 危机 |

---

## 📊 使用建议

- **图表绘制（GS-1 到 GS-10）**：每天画 1–2 张，练到不看答案能完整推导
- **海盗分金（G-1）**：先自己做（从 2 个海盗倒推），再看答案——这是逆向归纳的最佳练习题
- **目击者报案（G-2）**：混合策略纳什均衡的经典示范
- **支票岛（S-2）**：看似简单，但能带出货币的本质，面试官很喜欢这种"一题涉深"的问题
- **GS-8**：面试结束后你会记住这道题一辈子 😄
