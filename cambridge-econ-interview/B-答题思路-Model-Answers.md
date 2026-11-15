# 精选面试题答题思路 + Think Aloud 示范
# Selected Interview Questions — Model Approaches & Think-Aloud Walkthroughs

> 本文件挑选 8 道最具代表性的剑桥经济面试题，展示面试官期望的推理过程。
> 重点不是"标准答案"，而是**你拿到问题后怎么想、怎么说、怎么画图**。

---

## 题目 1：囚徒困境广告博弈 | Prisoner's Dilemma (博弈论经典)

### 问题

Two firms, A and B, each choose whether to advertise. Payoffs (A, B) in £m:

| | B advertises | B does NOT |
|---|---|---|
| A advertises | (3, 3) | (7, 1) |
| A does NOT | (1, 7) | (5, 5) |

What is the equilibrium? Is it efficient?

两家公司 A 和 B，各自选择是否投广告。收益矩阵（A, B）如下（单位 £m）。均衡是什么？是否有效率？

### 🧠 Think Aloud 示范

> "Okay, let me look at this payoff matrix. So we have two firms, each deciding whether to advertise or not. I want to find the Nash equilibrium — that's where neither player can improve their payoff by unilaterally changing their strategy."

> "Let me think from Firm A's perspective first. If B advertises: A gets £3m by advertising, £1m by not advertising. So A should advertise. If B does NOT advertise: A gets £7m by advertising, £5m by not. Again, A should advertise. So no matter what B does, advertising gives A a strictly higher payoff — **advertising is a dominant strategy for A**."
>
> "By symmetry, the same applies to B. So both have a dominant strategy to advertise."
>
> "The Nash equilibrium is therefore (Advertise, Advertise) — each earns £3m."
>
> "Now, is this efficient? Let me check. If neither advertised, they'd each get £5m, which is better for both. So the Nash equilibrium is **Pareto-inefficient** — individually rational behaviour leads to a collectively worse outcome. This is a classic prisoner's dilemma."
>
> "*I could also think about real-world applications. Advertising is actually a great example — firms spend billions on ads that largely cancel each other out, but no single firm can afford to stop. Cigarette advertising bans are interesting: when the US banned TV cigarette ads in 1971, tobacco companies' profits actually rose because they were freed from the prisoner's dilemma. Arms races work the same way.*"

> "*If the interviewer pushes further: What if this game is played repeatedly?* In a repeated game, firms might sustain cooperation through strategies like tit-for-tat — 'I won't advertise if you don't, but if you cheat I'll advertise forever.' This requires the future to matter enough (low discount rate) and for cheating to be detectable."

### 面试官看什么

- ✅ 正确使用"dominant strategy"和"Nash equilibrium"两个术语
- ✅ 自发指出 Pareto-inefficiency
- ✅ 能延伸到 repeated game / 现实案例（广告禁令、军备竞赛）
- ✅ 被追问时能调整推理

---

## 题目 2：Sugar Tax | 糖税为什么可能无效 (微观·弹性)

### 问题

Why might a tax on sugar-sweetened drinks fail to reduce obesity?

对含糖饮料征税为什么可能无法降低肥胖率？

### 🧠 Think Aloud 示范

> "Let me break this down. The policy logic is: tax → higher price → lower quantity consumed → fewer calories → less obesity. I need to think about each link in this chain and where it might break."

> "**First, elasticity.** A tax only reduces quantity demanded if demand is price-elastic. But for sugary drinks, demand might be quite inelastic — habitual consumers, people with few available substitutes, or lower-income households where these drinks are a cheap source of calories. If demand is inelastic, the price goes up a lot but quantity barely changes. The tax mainly transfers money from consumers to the government, without much behavioural change."
>
> "*Let me draw a quick supply-demand diagram in my head: steep demand curve, tax shifts supply up, price rises substantially, quantity falls only slightly.*"

> "**Second, substitution.** Even if people drink fewer sugary sodas, they might switch to fruit juice (still high sugar), chocolate bars, or other untaxed high-calorie products. Total calorie intake might not change. The tax is narrowly targeted at one product category."
>
> "**Third, equity.** This tax is regressive — it takes a larger share of income from poorer households. That's an important distributional concern even if the health outcome were achieved."
>
> "**Fourth, and maybe most fundamentally, obesity is multifactorial.** It's about diet, yes, but also about physical activity, food deserts, marketing to children, stress, sleep, genetics. A single price instrument can't fix a complex public health problem."

> "So my conclusion wouldn't be 'the tax definitely fails,' but rather: the tax alone is unlikely to achieve the goal unless demand is elastic enough, substitution is managed, and complementary policies address the other drivers of obesity. Mexico's sugar tax, for example, did reduce purchases by about 5-8%, which is meaningful but modest."

### 面试官看什么

- ✅ 不满足于"有效/无效"的二元回答
- ✅ 用弹性概念做定量推理，而不是泛泛而谈
- ✅ 提到替代效应和公平性（distributional consequences）
- ✅ 能举墨西哥糖税等真实案例
- ✅ 给出 nuanced 结论而不是站队

---

## 题目 3：Rent Control | 租金管制 (微观·供需)

### 问题

What happens to the market for rental housing if the government introduces a rent cap below the market equilibrium?

政府设定低于市场均衡的租金上限，会对租赁住房市场产生什么影响？

### 🧠 Think Aloud 示范

> "Let me draw this. Start with a standard supply-demand diagram for rental housing. The market equilibrium is at price P* and quantity Q*."

> "The government sets a rent cap at P_cap, which is below P*. At this lower price, what happens? Quantity demanded increases — more people want to rent because it's cheaper. But quantity supplied falls — some landlords exit the market, convert to owner-occupation, or maybe switch to short-term lets like Airbnb. So we get **excess demand**: at P_cap, the quantity people want to rent exceeds what landlords are willing to supply."

> "Now, I want to distinguish **short-run vs long-run effects**. In the short run, the housing stock is fixed — supply is inelastic. The main effect is a transfer from landlords to existing tenants who get lower rents. Some tenants may be displaced if landlords evict and convert, but supply doesn't change much immediately."
>
> "In the long run, though, supply becomes more elastic. Builders stop constructing new rental units because the return is too low. Existing landlords underinvest in maintenance — why fix the boiler if you're losing money? Quality deteriorates. A black market may emerge — 'key money' or under-the-table payments to landlords. The outcome can be: fewer rental units, worse quality, and the very renters the policy was meant to help are worse off."
>
> "There's also a labour mobility angle: if workers can't find affordable rental housing near job centres, the policy might reduce labour market efficiency."

> "*If the interviewer asks 'so are all rent controls bad?'* — I'd say: It depends on design. Modern rent stabilisation policies (like in Germany or some US cities) don't cap initial rents — they limit annual increases. This preserves the incentive to build while protecting existing tenants from sudden displacement. The devil is in the details."

### 面试官看什么

- ✅ 画图！供需图是这道题的骨架
- ✅ 区分短期和长期
- ✅ 不只说"短缺"，而是说出短缺的二级效应（质量下降、黑市、劳动力流动）
- ✅ 被追问时能量化 nuanced 立场

---

## 题目 4：Interest Rates & Inflation | 加息为何压不住通胀 (宏观)

### 问题

Why might higher interest rates fail to bring inflation down quickly? (UK 2022–2024 context)

加息为什么可能无法迅速压低通胀？（以英国 2022–2024 为背景）

### 🧠 Think Aloud 示范

> "This question is asking me to think about the **transmission mechanism** of monetary policy — how does raising the Bank Rate actually translate into lower inflation? And what can go wrong?"

> "**Channel 1: Borrowing costs.** Higher rates → mortgages and loans become more expensive → households and firms cut spending → aggregate demand falls → downward pressure on prices. But there's a lag. In the UK, many mortgages are fixed-rate — a two-year or five-year fix. So a rate rise today doesn't hit those households until their fix expires, which could be years away. The Bank of England's own estimate is that monetary policy takes **up to two years** to have its full effect."

> "**Channel 2: Exchange rate.** Higher rates → pound strengthens → imports cheaper → lower imported inflation. But this channel is also slow and uncertain — the pound is driven by many factors besides interest rates."

> "**Channel 3: Asset prices and wealth.** Higher rates → bond and equity prices fall → households feel poorer → spend less. Again, lagged and uncertain."

> "Now here's the really important point. This whole transmission framework assumes inflation is **demand-driven**. But much of the UK's 2022–23 inflation was **supply-driven**: energy price shocks from the Ukraine war, global supply chain disruption, labour shortages post-Brexit. Raising interest rates reduces **demand** but doesn't fix the **supply constraint**. It's like treating a supply problem with a demand tool — you can slow the economy, but you haven't addressed what's actually causing the price increases."

> "**There's also the expectations channel.** If workers and firms expect high inflation to persist, they build it into wage demands and price-setting — a wage-price spiral. Once expectations become entrenched, they're not easily dislodged by modest rate increases. This is why central bankers talk so much about 'credibility' and 'anchoring expectations.'"

> "So my summary would be: higher rates can eventually bring down demand-driven inflation, but (1) the lags are long and variable, (2) they're less effective against supply shocks, and (3) entrenched expectations may require larger, more painful rate increases."

### 面试官看什么

- ✅ 说出具体传导渠道（借贷、汇率、财富效应）
- ✅ 区分 demand-driven vs supply-driven inflation
- ✅ 提到 transmission lags 和固定利率房贷
- ✅ 提到 expectations / 工资-物价螺旋
- ✅ 用 2022-24 真实背景印证

---

## 题目 5：Correlation ≠ Causation | 上大学导致高收入? (批判思维)

### 问题

If Gordon Brown took a report showing that people who go to university earn more than those who do not, and then proclaimed that "going to university causes you to earn more" — how would you respond?

如果戈登·布朗拿出一份报告说「上大学的人比没上大学的赚得多」，然后宣称「上大学导致你赚得更多」——你怎么回应？

### 🧠 Think Aloud 示范

> "This is fundamentally a question about the difference between correlation and causation. The data shows a positive correlation between university attendance and earnings. But does university attendance **cause** higher earnings? Not necessarily."

> "The main problem is **selection bias**. The people who go to university are not a random sample of the population. They're likely to have higher prior academic ability, more family resources, more ambition, better social networks. Any of these could drive higher earnings even without university."

> "Think about it: if we could run a controlled experiment — randomly assign some people to university and others not — would the earnings gap be the same as the raw correlation? Almost certainly not. The raw gap overstates the causal effect."

> "Another point: **ability bias**. More able people self-select into university. Their higher earnings partly reflect this underlying ability, not the education itself. This is the classic problem in labour economics — estimating the returns to schooling while controlling for ability. Studies that use instrumental variables (like compulsory schooling age changes, or distance to nearest college) tend to find positive but smaller effects than the raw correlation."

> "I'd also mention **heterogeneity**: the return varies enormously by institution, subject, and individual. An Oxford PPE graduate and someone who did a one-year course at a low-ranked institution are both in the 'went to university' category, but their outcomes differ vastly. Aggregating masks important variation."

> "So my response to Gordon Brown would be: the correlation exists, and university likely does raise earnings on average, but the magnitude in this report is exaggerated because it doesn't account for selection effects, ability bias, and heterogeneity."

### 面试官看什么

- ✅ 直接说出"correlation ≠ causation"
- ✅ 用 selection bias 和 ability bias 做结构化的分析
- ✅ 提到 instrumental variables 等计量方法（加分项）
- ✅ 指出 heterogeneity，不把"上大学"当同质化事件

---

## 题目 6：Coin Flip | 硬币抛掷期望值 (概率)

### 问题

You flip a fair coin repeatedly. On average, how many flips does it take to get your first heads?

连续抛一枚公平硬币，平均需要抛多少次才能出现第一次正面？

### 🧠 Think Aloud 示范

> "Let me think about this step by step. Each flip is independent, with P(heads) = 1/2. I want the expected number of flips until the first success."

> "**Approach 1: Using the definition of expectation.** The probability that the first heads occurs on exactly the k-th flip is: P(X = k) = (1/2)^(k-1) × (1/2) = (1/2)^k. That is, k-1 tails followed by one heads. This is the geometric distribution."

> "The expected value is: E[X] = Σ k × P(X=k) = Σ k × (1/2)^k from k=1 to ∞."
>
> "I know from memory that for a geometric distribution with success probability p, E[X] = 1/p. Here p = 1/2, so E[X] = 2."

> "**Approach 2: Clever trick using recursion.** Let E be the expected number of flips. After one flip: with probability 1/2, we get heads — done in 1 flip. With probability 1/2, we get tails — we've used 1 flip and are back where we started, so expected remaining is still E. So:"
>
> "E = (1/2)(1) + (1/2)(1 + E)"
> "E = 1/2 + 1/2 + E/2"
> "E = 1 + E/2"
> "E/2 = 1"
> "E = 2"

> "So on average, 2 flips. The interviewers would probably like the recursive approach because it shows you can reason from first principles rather than just recalling a formula."

> "*If they extend the question: What if the coin is biased, P(heads) = p?* Then E = 1/p. For a coin biased 1/3 towards heads, on average 3 flips. Makes intuitive sense — the less likely heads is, the longer you wait."
>
> "*What about the variance?* For geometric distribution, Var(X) = (1-p)/p². For a fair coin, Var = 2. The standard deviation is √2 ≈ 1.41 flips."

### 面试官看什么

- ✅ 用 **两种方法** 解题（定义法 + 递归法），展示灵活性
- ✅ 递归法体现第一性原理推理
- ✅ 提到 geometric distribution 并与公式呼应
- ✅ 被扩展时能处理 biased coin 和 variance

---

## 题目 7：Two Envelopes | 两个信封问题 (概率悖论)

### 问题

You have two envelopes. One contains twice as much money as the other. You pick one, open it, and find £100. You may now switch to the other envelope. Should you? Why or why not?

你有两个信封，其中一个的钱是另一个的两倍。你选了一个，打开发现 £100。你可以换到另一个信封。你应该换吗？为什么？

### 🧠 Think Aloud 示范

> "This is the classic two envelopes problem, and there's a seductive but wrong argument."

> "**The seductive argument:** The other envelope contains either £50 or £200, each with probability 1/2. Expected value of switching = (1/2)(50) + (1/2)(200) = £125. Since £125 > £100, you should switch!"
>
> "But wait — this argument would say you should switch **no matter what amount you see in the first envelope**. If you open and see £X, the other has either £X/2 or £2X, expected value = 1.25X. So you'd always want to switch. But then why even look? You'd switch before opening! And by symmetry, after switching you'd want to switch again. That's impossible — it suggests there's no stable decision. So something is wrong."
>
> "**What's the flaw?** The error is in assuming that given you see £100, £50 and £200 are equally likely. This assumption requires a **prior distribution** over the possible amounts in the envelopes. If the prior is improper (e.g., uniform over all positive amounts), the conditional probabilities aren't well-defined. For the '1.25X' argument to hold, we need Pr(small \| £100) = Pr(large \| £100) = 1/2 — and this doesn't hold for any proper prior."
>
> "**The resolution:** Once you specify an actual prior distribution for the amounts, you can compute the correct conditional expectation. In most reasonable priors, there is either no expected gain from switching, or switching is advantageous for some observed amounts and disadvantageous for others — but the unconditional expectation of switching is zero."

> "So my answer: the 'always switch' argument is a paradox driven by an implicit improper prior. With a proper prior, whether to switch depends on the specifics — and for many priors, you're indifferent."

### 面试官看什么

- ✅ 能识别 paradox
- ✅ 指出错误假设（improper prior / 条件概率不成立）
- ✅ 不会掉进"1.25X 所以永远换"的陷阱
- ✅ 展示关于先验分布的推理

---

## 题目 8：NHS Spending on the Elderly | NHS 花钱维持老人生命 (经济伦理)

### 问题

What is the point of using NHS money to keep old people alive?

用 NHS 的钱维持老年人生命有什么意义？

### 🧠 Think Aloud 示范

> "This question is pushing me to think about resource allocation under scarcity — which is fundamentally what economics is about. The NHS has a finite budget. Every pound spent on extending an elderly person's life is a pound not spent on something else — younger patients, preventive care, mental health, new drugs. This is **opportunity cost**."

> "One way to frame it is through a **cost-effectiveness lens**. The NHS uses a metric called QALYs — Quality-Adjusted Life Years. An intervention that gives someone 1 extra year of healthy life scores 1 QALY. NICE (the National Institute for Health and Care Excellence) typically recommends treatments that cost less than £20,000–30,000 per QALY. So in principle, we'd compare the cost per QALY of elder care versus alternative uses. But this is uncomfortable — it seems to value old lives less than young ones."

> "But there are other perspectives. A **rights-based view** says every life has equal value, regardless of age or productivity. Society has made a social contract: we pay taxes when we're young and healthy, and the NHS cares for us when we're old and sick. Breaking that contract would undermine the whole system's legitimacy."

> "There's also a **practical argument**: many elderly people provide childcare, volunteering, mentorship — their economic contribution doesn't stop when they stop working. And families value the time they have with elderly relatives in ways that don't show up in QALY calculations."

> "I don't think there's a single correct answer. The question is really testing whether I can articulate the trade-offs clearly, acknowledge different ethical frameworks, and sit with the discomfort rather than reaching for a simple answer."

### 面试官看什么

- ✅ 立刻抓住核心：scarcity + opportunity cost
- ✅ 提到 QALYs 和 NICE 的 cost-effectiveness 阈值
- ✅ 引入多个视角：功利主义、权利本位、社会契约
- ✅ 承认问题的困难性和伦理张力，不急于给出简单答案
- ✅ 展示你读过、思考过（这是区分好学生的关键）

---

## 🎯 贯穿所有题目的核心策略

| 原则 | 说明 |
|------|------|
| **Think aloud** | 把脑子里的思考过程说出来。卡住了就说"I'm thinking about..."
| **Draw everything** | 供需图、博弈矩阵、概率树 — 边画边说
| **Use economic vocabulary** | 用对术语：elasticity, opportunity cost, Nash equilibrium, selection bias...
| **Distinguish short-run vs long-run** | 面试官最爱追问"and in the long run?"
| **Accept prompts gracefully** | 面试官给你 hints 不是因为你错了，是在看你能不能被教
| **Show enthusiasm** | 说到你感兴趣的地方，眼睛会亮，考官也会被感染
| **It's a conversation, not an exam** | 好的面试像一场 tutorial —— 有来有往，不是单向答题
