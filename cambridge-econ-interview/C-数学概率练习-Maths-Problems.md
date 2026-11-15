# 剑桥经济面试 — 数学与概率专项练习
# Cambridge Economics Interview — Mathematics & Probability Practice Set

> 剑桥经济面试的数学部分非常硬核。你不会被要求做纯计算题，
> 而是**用数学工具分析经济问题**。本练习集覆盖六大类题型。

---

## 一、概率与期望 | Probability & Expectation

### P1. Fair Coin Until Heads

🇬🇧 You flip a fair coin repeatedly. On average, how many flips until the first heads?
🇨🇳 连续抛公平硬币，平均几次出现第一次正面？

<details>
<summary>💡 解答</summary>

**方法一：几何分布公式**
几何分布（成功概率 p）的期望 E[X] = 1/p。这里 p = 1/2，所以 E[X] = 2。

**方法二：递归法（面试最爱！）**
设期望次数为 E。
第一抛后：50% 得到正面（总共 1 次），50% 得到反面（用了 1 次，回到原点，还需 E 次）。
E = 0.5 × 1 + 0.5 × (1 + E)
E = 3E/2 ... ? 不对。
E = 1/2 + 1/2 + E/2
E = 1 + E/2
E/2 = 1 → E = 2

**答案：2 次。**
</details>

---

### P2. Biased Coin

🇬🇧 A biased coin lands heads with probability 1/3. What's the expected number of flips until the first heads?
🇨🇳 一枚硬币正面朝上的概率是 1/3。期望抛多少次出现第一次正面？

<details>
<summary>💡 解答</summary>

E[X] = 1/p = 1/(1/3) = **3 次**。

（递归法同样可验证：E = (1/3)(1) + (2/3)(1+E) → E = 1/3 + 2/3 + 2E/3 → E/3 = 1 → E = 3）

**延伸思考**：如果面试官接着问「最多抛 5 次，出现正面的概率是多少？」
P(at least one heads in 5) = 1 − P(all tails) = 1 − (2/3)^5 ≈ 1 − 0.132 ≈ **86.8%**
</details>

---

### P3. Dice Expected Value

🇬🇧 You roll a fair 6-sided die. If you roll a 6, you win £12. If you roll any other number, you win nothing. You can pay £X to play this game. For what values of X is the game favourable?
🇨🇳 掷公平 6 面骰子。掷到 6 赢 £12，其他数字赢 £0。花 £X 可以玩一次。X 取什么值划算？

<details>
<summary>💡 解答</summary>

Expected winnings = (1/6)(12) + (5/6)(0) = **£2**.

你应该支付 £X < £2 才有利。X = £2 时不亏不赚；X > £2 时亏损。

**延伸**：如果掷到 6 赢 £12，掷到 1 赢 £6，其他 £0？
E = (1/6)(12) + (1/6)(6) + (4/6)(0) = 2 + 1 = **£3**
</details>

---

### P4. Two Children Problem

🇬🇧 A family has two children. You learn that at least one is a boy. What is the probability that both are boys? (Assume P(boy) = P(girl) = 1/2, independent.)
🇨🇳 某家庭有两个孩子。你知道至少有一个是男孩。两个都是男孩的概率是多少？

<details>
<summary>💡 解答</summary>

样本空间（按出生顺序）：BB, BG, GB, GG（等概率，各 1/4）。

条件"至少一个男孩"排除 GG。剩余 3 种等可能情况：BB, BG, GB。
其中只有 BB 是两个男孩。

**P(BB \| at least one boy) = 1/3**，不是 1/2。

很多人的直觉答案是 1/2，因为他们错误地认为"另一个孩子是男是女独立于已知的信息"。但"至少一个男孩"这个条件改变了样本空间。

**延伸变体**：如果你知道**年长的那个**是男孩，两男概率 = 1/2（因为只需要年幼的是男孩）。

这类题目考的是条件概率的直觉。
</details>

---

### P5. Monty Hall

🇬🇧 You're on a game show. There are 3 doors: behind one is a car, behind the other two are goats. You pick door 1. The host, who knows what's behind each door, opens door 3 revealing a goat. He offers you the chance to switch to door 2. Should you switch?
🇨🇳 三门问题：三扇门，一扇后面有车，两扇有山羊。你选门 1。主持人（知道门后情况）打开门 3 是山羊，给你机会换到门 2。换还是不换？

<details>
<summary>💡 解答</summary>

**换！** 换门赢车的概率是 2/3，不换是 1/3。

直觉解释：
- 你最初选对的概率是 1/3（车在你选的门后面）。
- 主持人总是打开一扇有山羊的门（不是随机开）。
- 如果你最初选错了（概率 2/3），剩下的那扇未开的门后面一定是车。

更直观：想像 100 扇门，你选 1 扇（1% 概率对），主持人打开 98 扇山羊门，你换不换？

**面试要点**：考官不看你是不是知道答案，而看你能不能**清晰地解释为什么很多人觉得 1/2 是错的**。
</details>

---

## 二、弹性与微积分 | Elasticity & Calculus

### C1. Price Elasticity of Demand

🇬🇧 Demand is given by Q = 100 − 2P. Find the price elasticity of demand at P = 20. At what price is demand unit-elastic?
🇨🇳 需求函数 Q = 100 − 2P。求 P = 20 时的需求价格弹性。在什么价格下需求是单位弹性的？

<details>
<summary>💡 解答</summary>

Price elasticity: ε = (dQ/dP) × (P/Q)

dQ/dP = −2
Q = 100 − 2P

At P = 20: Q = 100 − 40 = 60
ε = (−2) × (20/60) = −40/60 = **−2/3 ≈ −0.67**

|ε| < 1 → demand is **inelastic** at P = 20.

**Unit elasticity** means |ε| = 1, i.e. ε = −1:
−2P/(100−2P) = −1
2P = 100 − 2P
4P = 100
**P = 25**

验证：P = 25 时 Q = 50，ε = −2 × 25/50 = −1 ✓

**延伸**：Revenue = P × Q = P(100−2P) = 100P − 2P²
dR/dP = 100 − 4P → 最大收入在 P = 25（单位弹性点！）
这验证了：总收入在单位弹性处最大化。
</details>

---

### C2. Constant Elasticity Demand

🇬🇧 Demand is Q = 100/P. What is the price elasticity? Is it constant? If the price increases by 10%, by what percentage does quantity demanded change?
🇨🇳 需求函数 Q = 100/P。价格弹性是多少？是恒定的吗？如果价格上涨 10%，需求量变化多少？

<details>
<summary>💡 解答</summary>

Q = 100 × P^(−1)

ε = (dQ/dP) × (P/Q)
dQ/dP = −100 × P^(−2)
ε = (−100/P²) × (P / (100/P))
= (−100/P²) × (P²/100)
= **−1**

弹性是恒定的（constant elasticity demand）。这是对数线性需求函数的特例。

价格上涨 10% → 需求量下降 10%（因为弹性为 −1，总支出 P×Q = 100 不变）。
</details>

---

### C3. Profit Maximisation

🇬🇧 A firm's total cost is TC = 100 + 2Q + 0.5Q². The market price is P = 50. What is the profit-maximising quantity? What is the maximum profit?
🇨🇳 某公司总成本 TC = 100 + 2Q + 0.5Q²。市场价格 P = 50。利润最大化产量？最大利润？

<details>
<summary>💡 解答</summary>

利润 π = Revenue − Cost = P × Q − (100 + 2Q + 0.5Q²)
π = 50Q − 100 − 2Q − 0.5Q² = 48Q − 100 − 0.5Q²

一阶条件：dπ/dQ = 48 − Q = 0 → **Q = 48**

最大利润：π = 48(48) − 100 − 0.5(48²)
= 2304 − 100 − 1152 = **£1,052**

**面试加分**：主动验证二阶条件：d²π/dQ² = −1 < 0 → 最大值 ✓
也可以用 MR = MC 方法：MR = 50, MC = dTC/dQ = 2 + Q → 50 = 2 + Q → Q = 48 ✓
</details>

---

### C4. Tax Incidence with Linear S&D

🇬🇧 Demand: Qd = 100 − P. Supply: Qs = −20 + 2P. The government imposes a per-unit tax of £6 on producers. What is the new equilibrium price paid by consumers? How much of the tax falls on consumers vs producers?
🇨🇳 需求 Qd = 100 − P，供给 Qs = −20 + 2P。政府对生产者征收每单位 £6 的税。消费者支付的新价格？税负如何在消费者和生产者之间分配？

<details>
<summary>💡 解答</summary>

**税前均衡**：100 − P = −20 + 2P → 120 = 3P → P = 40，Q = 60。

**征稅后**：生产者实际收到 Ps，消费者支付 Pd = Ps + 6。
新供给曲线（用消费者价格表示）：Qs = −20 + 2(P − 6) = −20 + 2P − 12 = −32 + 2P

新均衡：100 − P = −32 + 2P → 132 = 3P → **P_consumer = 44**，Q = 56。

**税负分配**：
- 消费者多付：44 − 40 = **£4**（66.7%）
- 生产者少收：40 − (44 − 6) = 40 − 38 = **£2**（33.3%）
- 税负比例 = 供给弹性 / 需求弹性。供给更陡（弹性更小），所以生产者承担较少？不对...
- 需求弹性 εd = −1 × (40/60) = −0.67；供给弹性 εs = 2 × (40/60) = 1.33
- 规则：税负更多落在弹性较小的一方。需求更缺乏弹性 → 消费者承担更多 ✓

**面试要点**：画图！税楔插入供需图，标出消费者价格、生产者价格和税楔，比公式更有说服力。
</details>

---

## 三、博弈论中的数学 | Game Theory Mathematics

### G1. Mixed Strategy Equilibrium

🇬🇧 Two players simultaneously show 1 or 2 fingers. If the sum is even, Player 1 wins £1 from Player 2. If the sum is odd, Player 2 wins £1 from Player 1. Find the Nash equilibrium.
🇨🇳 两人同时伸 1 或 2 根手指。和为偶数，玩家 1 赢 £1；和为奇数，玩家 2 赢 £1。求纳什均衡。

<details>
<summary>💡 解答</summary>

收益矩阵（Player 1 的收益）：

| P1 \ P2 | 1 | 2 |
|---------|---|---|
| 1       | +1 (1+1=2, even) | −1 (1+2=3, odd) |
| 2       | −1 (2+1=3, odd) | +1 (2+2=4, even) |

没有纯策略均衡（在纯策略中两人永远换）。这是零和博弈 — Matching Pennies 的变体。

设 P1 以概率 p 出 1，(1−p) 出 2。
要使 P2 无差异：
P1 出 1 时 P2 期望：(−1)p + (1)(1−p) = −p + 1 − p = 1 − 2p
P1 出 2 时 P2 期望：(1)p + (−1)(1−p) = p − 1 + p = 2p − 1

令两者相等（否则 P2 会偏向一方，P1 就暴露了）：
1 − 2p = 2p − 1 → 2 = 4p → **p = 1/2**

所以混合策略均衡：**双方以各 50% 概率出 1 和 2**。每人期望收益 = 0。

**这是著名的 Matching Pennies 博弈**，面试常考。
</details>

---

### G2. Cournot Duopoly

🇬🇧 Two firms compete in quantities (Cournot). Market demand: P = 100 − Q, where Q = q₁ + q₂. Each firm has MC = 0. Find the Nash equilibrium quantities and price.
🇨🇳 两家公司进行产量竞争（古诺模型）。市场需求 P = 100 − Q，其中 Q = q₁ + q₂。边际成本 MC = 0。求纳什均衡产量和价格。

<details>
<summary>💡 解答</summary>

Firm 1 的利润：π₁ = P × q₁ = (100 − q₁ − q₂) × q₁
= 100q₁ − q₁² − q₁q₂

一阶条件（FOC）：∂π₁/∂q₁ = 100 − 2q₁ − q₂ = 0
→ **反应函数**：q₁ = (100 − q₂)/2

由对称性，q₂ = (100 − q₁)/2。

代入：q₁ = (100 − (100 − q₁)/2)/2 = (100 − 50 + q₁/2)/2 = (50 + q₁/2)/2 = 25 + q₁/4
3q₁/4 = 25 → **q₁ = 100/3 ≈ 33.3** = q₂

总产量 Q = 200/3 ≈ 66.7
价格 P = 100 − 200/3 = **100/3 ≈ 33.3**

**比较**：
- 垄断（q₁ + q₂ 联合最大化）：Q = 50, P = 50, π = 2500
- Cournot 双头：Q = 66.7, P = 33.3, 总 π ≈ 2222
- 完全竞争：P = MC = 0, Q = 100, π = 0

**面试要点**：推导反应函数，画图比较不同市场结构，展示 intuitive understanding 而不只是套公式。
</details>

---

## 四、图形与数据分析 | Graphs & Data

### D1. Interpreting an Unfamiliar Graph

🇬🇧 [Interviewer draws an indifference curve map with two goods and a budget line, but doesn't label the axes.] What do you see? What does this tell us?
🇨🇳 [面试官画了一张无差异曲线图和预算线，但不标注坐标轴。] 你看到了什么？这告诉我们什么？

<details>
<summary>💡 思路</summary>

这是一道概念理解题，考的是你能不能从不熟悉的视觉表达中提取经济含义。

**Think aloud 思路**：
1. 描述图形：我看到一组向下倾斜的凸曲线（indifference curves），以及一条向下倾斜的直线（budget constraint）。
2. 解释含义：曲线代表消费者的偏好——每条曲线上各点的效用相同，越远离原点的曲线代表越高效用。直线表示给定收入和价格下的可行消费组合。
3. 找到最优点：切点处 MRS = 价格比，这是消费者效用最大化的选择。
4. 延伸：如果一种商品价格变化，预算线旋转，切点移动，可以推导需求曲线。

**面试官会追问**：
- "如果一种商品是劣等品（inferior good），图会怎么变？" → 收入扩张路径向后弯曲
- "如果两种商品是完全替代品呢？" → 直线无差异曲线，角点解
</details>

---

### D2. The Laffer Curve

🇬🇧 [Interviewer draws a hump-shaped curve with tax rate on x-axis and tax revenue on y-axis.] Explain what this is. Why does it have this shape? What are the policy implications?
🇨🇳 [面试官画了一个驼峰形曲线，横轴税率，纵轴税收。] 解释这是什么，为什么是这个形状，政策含义是什么？

<details>
<summary>💡 思路</summary>

- 这就是 **拉弗曲线（Laffer Curve）**。
- 两个极端：税率为 0% → 税收为 0；税率为 100% → 没人工作，税收也是 0。
- 中间某个税率最大化税收。
- 经济直觉：税率提高有双重效应——（1）每单位税基的税收增加（直接效应），（2）税基缩小（因为人们减少工作/投资/报税）。在低税率时（1）主导；在高税率时（2）主导。
- 政策含义：在某些情况下，**降低税率可能增加税收**——这是 Reaganomics 和 supply-side economics 的理论基石。
- 批判：我们不知道经济体当前在拉弗曲线上的哪个位置（峰值左边还是右边）。大多数实证研究表明峰值可能在 50–70% 左右，而大多数发达国家的最高边际税率远低于此。
</details>

---

## 五、费米估算 | Fermi Problems

### F1. London to New York

🇬🇧 Estimate the distance from London to New York.
🇨🇳 估算伦敦到纽约的距离。

<details>
<summary>💡 思路</summary>

**方法**：拆解为已知量。
- 机会A：坐过这条线的大概知道飞行时间约 7–8 小时，飞机巡航速度 ~900 km/h → ≈ 6,300–7,200 km。
- 机会B：伦敦到纽约跨 5 个时区，每个时区在赤道约 1,670 km，但在北纬 40–50 度需要乘以 cos(45°) ≈ 0.7。5 × 1670 × 0.7 ≈ 5,800 km。
- 实际值：约 5,570 km。两种方法都还不错。

**面试官看什么**：
- 会拆解问题（decompose the problem）
- 用已知的锚点做推理（飞行时间、时区、纬度）
- 不害怕给出近似值，并且愿意检查合理性
</details>

---

### F2. Market Size

🇬🇧 Approximately how many pizzas are sold in the UK each year?
🇨🇳 英国一年大约卖出多少张披萨？

<details>
<summary>💡 思路</summary>

UK 人口 ≈ 67 million。

拆解：
- 假设平均每人每 2 周吃 1 张披萨 → 26 张/人/年
- 但约 30% 的人几乎不吃披萨（婴儿、老人），剩下 ~47 million
- 47M × 26 ≈ 1.2 billion 张/年

验证：但这可能偏高。保守一点，算平均每人每月 1 张 → 67M × 12 = 804M；再考虑实际消费分布...就说 **5 亿到 10 亿之间**。

**面试官追问**："你如何验证这个估算？"
- 查找 Domino's UK年报（公开数据）
- Supermarket 零售数据
- 面粉消耗量自上而下估计

**核心**：展示 structured thinking，不是追求精确。
</details>

---

## 六、进阶概率 | Advanced Probability

### A1. Conditional Probability & Bayes

🇬🇧 1% of the population has a disease. A test for the disease is 95% accurate (meaning: if you have the disease, the test is positive 95% of the time; if you don't have it, the test is negative 95% of the time). You test positive. What is the probability you actually have the disease?
🇨🇳 1% 的人口患有某疾病。检测 95% 准确（患病的 95% 测出阳性，没病的 95% 测出阴性）。你检测为阳性，实际患病的概率？

<details>
<summary>💡 解答</summary>

用贝叶斯公式，但也需要直觉。

假设 10,000 人：
- 100 人患病（1%）。其中 95 人测出阳性。
- 9,900 人没病。其中 5%（495 人）测出阳性（假阳性）。

总阳性：95 + 495 = 590 人。
其中真正患病：95 / 590 ≈ **16.1%**。

大多数人猜 95%，这是**基础概率忽略（base rate neglect）**——一个经典认知偏误。

贝叶斯公式：
P(Disease \| Positive) = [P(Positive \| Disease) × P(Disease)] / P(Positive)
= [0.95 × 0.01] / [0.95 × 0.01 + 0.05 × 0.99]
= 0.0095 / (0.0095 + 0.0495) = 0.0095 / 0.059 = **16.1%**

**面试加分**：能解释为什么直觉会错（base rate neglect），并用贝叶斯和自然频率两种方法推导。
</details>

---

### A2. Random Walk / Gambler's Ruin

🇬🇧 You start with £10 and flip a fair coin repeatedly. Each heads wins £1, each tails loses £1. You stop when you reach £20 or £0. What is the probability you reach £20?
🇨🇳 你从 £10 开始，反复抛公平硬币。正面赢 £1，反面输 £1。到达 £20 或 £0 时停止。到达 £20 的概率是多少？

<details>
<summary>💡 解答</summary>

典型的赌徒破产问题（Gambler's Ruin）。

对于公平博弈，从 i 开始，两端为 a 和 b，到达 b 的概率 = (i − a)/(b − a)。

这里：a = 0, b = 20, i = 10。
P(reach 20) = 10/20 = **50%**（直觉上对称 —— 开始于中间）。

如果从 £5 开始 → P = 5/20 = 25%。
如果从 £15 开始 → P = 15/20 = 75%。

**延伸**：如果硬币不公平（正面概率 p ≠ 0.5），公式变为：
P = (1 − ((1−p)/p)^i) / (1 − ((1−p)/p)^b)

**面试要点**：能用对称性直觉推导出 50%，被追问时能给出一般公式。
</details>

---

### A3. Birthday Problem

🇬🇧 In a room of 23 people, what is the probability that at least two share the same birthday? (Ignore leap years, assume 365 equally likely birthdays.)
🇨🇳 23 人的房间里，至少两人生日相同的概率？（忽略闰年，假设 365 天等概率。）

<details>
<summary>💡 解答</summary>

P(at least one shared birthday) = 1 − P(all different)

P(all different for n people) = (365/365) × (364/365) × (363/365) × ... × (365−n+1)/365

n = 23:
= 1 × (364/365) × (363/365) × ... × (343/365)
≈ 0.493

**P ≈ 1 − 0.493 = 50.7%**

23 人就超过 50%！这违反大多数人的直觉（通常猜 183/365 ≈ 50%，即 183 人需要）。

**关键直觉**：不是比较"某个人跟我同生日"，而是比较**任何两个人**之间的配对——23 人共有 C(23,2) = 253 对可能的配对。

**面试加分**：能快速估算，用近似公式 P ≈ 1 − e^(−n²/(2×365))，n=23 → 1 − e^(−529/730) ≈ 1 − 0.484 = 51.6%（近似值，方向对）。
</details>

---

## 📊 难度分级

| 级别 | 题目 | 建议 |
|------|------|------|
| 🟢 基础 | P1, P2, P3, C1, F1 | 必须秒答 |
| 🟡 中等 | P4, P5, C2, C3, C4, G1, F2 | 练到流畅 |
| 🔴 挑战 | A1, A2, A3, G2, D1, D2 | 争取能完成 |

---

## 🎯 面试中的数学表现清单

- [ ] 边算边说——不要闷头写，嘴里讲出每一步
- [ ] 主动验证——算完弹性，反算一下 revenue 看是否合理
- [ ] 画图——概率树、供需图、博弈矩阵，能画就画
- [ ] 检查极端值——P=0 时 Q 应该多少？P→∞ 呢？用极端值验证
- [ ] 接受提示——面试官暗示你算错了，不要慌，重新推理
- [ ] 联系经济学直觉——算完弹性，说一下"这意味着需求对价格变化不敏感，所以..."
