# 补充题库 — 详细解答与 Think Aloud 示范
# Supplementary Questions — Worked Solutions

> 本文件为 D-补充题库 提供详细解答。重点仍然是**推理过程**而非标准答案。

---

## 一、图表绘制详解 | Graph Sketching — Full Walkthrough

### GS-1: y = x ln(x)

**定义域**: x > 0（ln(x) 只在正数域有定义）

**Think aloud**:
> "First, domain: x must be positive since ln(x) is only defined for x > 0."

> "As x → 0⁺: ln(x) → −∞, but x → 0. So we have 0 × (−∞), which is indeterminate. Let me use L'Hôpital or rewrite: x·ln(x) = ln(x)/(1/x). Both numerator and denominator → ±∞, so applying L'Hôpital: (1/x)/(−1/x²) = −x → 0. So as x → 0⁺, y → 0."

> "At x = 1: ln(1) = 0, so y = 0. This is an x-intercept."

> "As x → ∞: both x and ln(x) grow, so y → ∞."

> "Derivative: dy/dx = ln(x) + x·(1/x) = ln(x) + 1. Setting to 0: ln(x) = −1, so x = 1/e ≈ 0.368. At this point y = (1/e)·ln(1/e) = (1/e)·(−1) = −1/e ≈ −0.368. This is a minimum."

> "Second derivative: d²y/dx² = 1/x, always positive for x > 0. So the function is convex everywhere."

**图像特征**：
- 从 (0, 0) 出发（极限意义）
- 下降到极小值 (1/e, −1/e) ≈ (0.368, −0.368)
- 穿过 (1, 0)
- 之后单调递增，凸函数，趋向 +∞

---

### GS-2: y = sin(x)/x

**定义域**: x ≠ 0；但在 x → 0 时极限存在

**Think aloud**:
> "Domain: all x except 0. But the limit exists at 0."

> "As x → 0: This is a classic limit. sin(x)/x → 1. At x = 0 the function isn't defined but there's a removable discontinuity — the graph approaches the point (0, 1)."

> "Symmetry: sin(−x)/(−x) = −sin(x)/(−x) = sin(x)/x. So it's an even function. I only need to sketch the right half and mirror."

> "As x → ±∞: The numerator oscillates between ±1, denominator grows. So y → 0. The oscillation amplitude decays as 1/x."

> "Zeros: sin(x) = 0 at x = nπ (n ≠ 0). So zeros at x = π, 2π, 3π, …"

> "Local maxima/minima: Differentiate or just observe: the amplitude follows the envelope ±1/x."

**图像特征**：
- 偶函数，关于 y 轴对称
- (0, 1) 是可去不连续点（或画空心圈）
- 以 ±1/x 为包络线振荡
- 零点在 x = ±π, ±2π, ±3π…
- 著名函数：sinc function

---

### GS-3: y = 1/x + x

**定义域**: x ≠ 0

**Think aloud**:
> "Domain: all x except 0."

> "As x → 0⁺: 1/x → +∞, so y → +∞. As x → 0⁻: 1/x → −∞, so y → −∞. Vertical asymptote at x = 0."

> "As x → +∞: 1/x → 0, so y ≈ x. The line y = x is an oblique asymptote for large x."
> "As x → −∞: Same — y ≈ x."

> "Derivative: dy/dx = −1/x² + 1. Setting to 0: 1/x² = 1, so x² = 1, x = ±1."
> "At x = 1: y = 1 + 1 = 2. At x = −1: y = −1 + (−1) = −2."

> "Second derivative: d²y/dx² = 2/x³."
> "At x = 1: positive → minimum ✓"
> "At x = −1: negative → maximum ✓"

**图像特征**：
- 垂直渐近线 x = 0
- 斜渐近线 y = x
- 局部极小值 (1, 2)，局部极大值 (−1, −2)
- 第三象限和第一象限各一个分支

---

### GS-4: y = eˣ/(1 − eˣ)

**定义域**: x ≠ 0（分母 1 − eˣ = 0 → eˣ = 1 → x = 0）

**Think aloud**:
> "Domain: all x except 0. At x = 0, the denominator is 0 so there's a vertical asymptote."

> "As x → 0⁺: eˣ → 1⁺, so 1 − eˣ → 0⁻. Numerator → 1. So y → −∞."
> "As x → 0⁻: eˣ → 1⁻, so 1 − eˣ → 0⁺. y → +∞."

> "As x → +∞: eˣ grows huge. y = eˣ/(1−eˣ) = −eˣ/(eˣ−1) ≈ −1. More precisely: divide top and bottom by eˣ: y = 1/(e^(−x) − 1). As x → ∞, e^(−x) → 0, so y → 1/(0−1) = −1. Horizontal asymptote at y = −1 (from below: approaching −1⁻)."

> "Actually wait, let me redo that. y = eˣ/(1−eˣ). As x → ∞: top dominates but both grow. Rewrite: y = −eˣ/(eˣ−1) = −(1 + 1/(eˣ−1)). As x → ∞, 1/(eˣ−1) → 0, so y → −1."

> "As x → −∞: eˣ → 0, so y → 0/(1−0) = 0. Horizontal asymptote at y = 0."

> "Derivative (optional during interview): d/dx using quotient rule = (eˣ(1−eˣ) − eˣ(−eˣ))/(1−eˣ)² = eˣ/(1−eˣ)². Always positive for x ≠ 0. So function is always increasing in each branch."

**图像特征**：
- 垂直渐近线 x = 0
- 水平渐近线 y = 0（x → −∞）和 y = −1（x → +∞）
- 严格递增
- 两个分支

---

### GS-5: y = (x−1)/x²

**定义域**: x ≠ 0

**Think aloud**:
> "As x → 0: numerator → −1, denominator → 0⁺. So y → −∞. Vertical asymptote at x = 0."

> "x-intercept: x − 1 = 0 → x = 1. So crosses at (1, 0)."

> "As x → +∞: y ≈ x/x² = 1/x → 0⁺."
> "As x → −∞: y ≈ x/x² = 1/x → 0⁻."

> "Derivative: y = (x−1)·x^(−2). dy/dx = 1·x^(−2) + (x−1)·(−2)x^(−3) = 1/x² − 2(x−1)/x³ = (x − 2x + 2)/x³ = (2 − x)/x³."

> "Critical point: dy/dx = 0 → x = 2. At x = 2: y = (2−1)/4 = 1/4."
> "For x < 0: x³ < 0, (2−x) > 0 → derivative negative → decreasing. But wait, for x slightly positive: 0 < x < 2: x³ > 0, (2−x) > 0 → derivative positive → increasing. x > 2: derivative negative → decreasing. So (2, 0.25) is a local maximum."

**图像特征**：
- 垂直渐近线 x = 0（y → −∞ 从两侧）
- 水平渐近线 y = 0
- x 截距 (1, 0)
- 局部极大值 (2, 1/4)

---

### GS-6: y = sin(x²)

**Think aloud**:
> "Domain: all real x. Even function: sin((−x)²) = sin(x²)."

> "This is NOT a periodic function. The argument x² grows quadratically, so the oscillations become more and more rapid as |x| increases."

> "At x = 0: sin(0) = 0."
> "Zeros: sin(x²) = 0 when x² = nπ, so x = ±√(nπ). For n = 1: x ≈ ±1.77. For n = 2: x ≈ ±2.51. For n = 3: x ≈ ±3.07. The spacing between zeros gets smaller and smaller."

> "Maxima: sin(x²) = 1 when x² = π/2 + 2nπ, so x = ±√(π/2 + 2nπ)."
> "The amplitude is always 1 (since sin oscillates between ±1), but the frequency increases without bound."

**图像特征**：
- 偶函数
- 通过原点
- 在原点附近缓慢振荡，远离原点时振荡越来越快
- 包络线始终在 ±1
- 著名函数：Fresnel-type oscillation

---

### GS-7: y = sin(x) + cos(x)

**Think aloud**:
> "I can rewrite this using the trig identity: sin(x) + cos(x) = √2·sin(x + π/4)."

> "Derivation: R·sin(x + φ) = R(sin x cos φ + cos x sin φ). We need R cos φ = 1 and R sin φ = 1. So R²(cos²φ + sin²φ) = R² = 2 → R = √2. Then tan φ = 1 → φ = π/4."

> "So y = √2·sin(x + π/4). This is just a sine wave with amplitude √2 ≈ 1.414 and phase shift −π/4 (shifted left by π/4)."

> "Period: 2π. Max: √2. Min: −√2."
> "Zeros: x + π/4 = nπ → x = nπ − π/4."

**图像特征**：
- 标准正弦波，振幅 √2 ≈ 1.414
- 向左平移 π/4
- 周期 2π

---

### GS-8: y = sin²(x) + cos²(x)

**Think aloud**:
> "Wait — I know this identity! sin²(x) + cos²(x) = 1 for all x."

> "...So this is just the horizontal line y = 1."

> "There's literally nothing to sketch — it's a flat line. This is a famous interview trap: the interviewer wants to see if you panic and start differentiating and finding asymptotes before you recognise the identity."

> "If I want to show my thought process: I'd say 'Let me check — sin²x + cos²x... that's the Pythagorean identity, always equals 1. So the graph is just y = 1, a horizontal line through y = 1 for all x.'"

**图像特征**：
- y = 1，所有 x。
- **面试官的陷阱**。如果你开始求导、找渐近线，说明你没有先停下来思考。
- 教训：**先观察，再动手。**

---

### GS-9: y² = (x−1)x², x ≥ 0

**Think aloud**:
> "This is an implicit function. Let me solve for y: y = ±x√(x−1)."

> "First, the square root requires x−1 ≥ 0, so x ≥ 1. But the problem also specifies x ≥ 0, so domain is x ≥ 1."

> "At x = 1: y = ±1·√0 = 0. The two branches meet at (1, 0)."

> "As x → ∞: y ≈ ±x√x = ±x^(3/2) → ±∞. Both branches grow superlinearly."

> "For x > 1: both the positive branch y = x√(x−1) and negative branch y = −x√(x−1) exist. The graph is symmetric about the x-axis."

> "Derivative (positive branch): y = x(x−1)^(1/2). dy/dx = (x−1)^(1/2) + x·(1/2)(x−1)^(−1/2) · 1 = √(x−1) + x/(2√(x−1)) = (2(x−1) + x)/(2√(x−1)) = (3x−2)/(2√(x−1))."

> "For x > 1: denominator positive. Numerator positive when x > 2/3, which holds for all x ≥ 1. So dy/dx > 0 for x > 1 — strictly increasing after the starting point."

**图像特征**：
- 定义域 x ≥ 1
- 关于 x 轴对称（上下两支）
- 两支都从 (1, 0) 出发
- 正支严格递增（导数始终正）
- x 很大时增长像 x^(3/2)

---

### GS-10: y = 7 + 3cos(2x + π/2)

**Think aloud**:
> "This is a transformed cosine. Let me identify the transformations in order."

> "Standard cos(x): amplitude 1, period 2π, centred on x-axis."

> "cos(2x): the 2 compresses the period to π (period = 2π/2 = π)."

> "cos(2x + π/2) = cos[2(x + π/4)]. The phase shift is −π/4 (shifted left by π/4)."

> "3cos(…): amplitude becomes 3. So it oscillates between −3 and +3."

> "7 + …: vertical shift up by 7. So the function oscillates between 7−3 = 4 and 7+3 = 10."

> "So: a cosine wave with amplitude 3, period π, centred at y = 7, shifted left by π/4."

> "Max: 10 at x = −π/4 + nπ. Min: 4 at x = π/4 + nπ (or −π/4 + π/2 + nπ)."
> "Actually let me verify: cos(2x+π/2) = 1 when 2x+π/2 = 2nπ → x = nπ − π/4."
> "cos(2x+π/2) = −1 when 2x+π/2 = π + 2nπ → x = π/4 + nπ."

**图像特征**：
- 中心线 y = 7
- 振幅 3（y ∈ [4, 10]）
- 周期 π
- 标准余弦形状

---

### 图表题总结

| 题号 | 类型 | 面试考察点 |
|------|------|-----------|
| GS-1 | x·ln(x) | L'Hôpital 处理不定式 |
| GS-2 | sin(x)/x | 极限、奇偶性、包络线 |
| GS-3 | 1/x + x | 垂直渐近线、斜渐近线 |
| GS-4 | eˣ/(1−eˣ) | 两个水平渐近线 |
| GS-5 | (x−1)/x² | 商函数求导 |
| GS-6 | sin(x²) | 非周期函数、频率递增 |
| GS-7 | sin(x)+cos(x) | 三角恒等变换 |
| GS-8 | sin²+cos² | **陷阱：常数函数** |
| GS-9 | y² = … | 隐函数、定义域 |
| GS-10 | 三角函数变换 | 振幅+周期+相位+平移 |

---

## 二、海盗分金详解 | Pirates & Gold — G-1

### 问题重述
7 个海盗（按年龄排序：P1 最年长 → P7 最年轻），分 100 金币。P1 提案，全体投票，≥50% 通过。不通过则 P1 被扔下船，P2 提案，以此类推。海盗优先级：(1) 活命 (2) 最多金币 (3) 多扔人。

### Think Aloud 解答

> "This is a backward induction problem. Let me start from the simplest case and build up."

> "**2 个海盗（P6, P7）：** P6 提案。他自己一票就是 50%（2 人中 1 票），刚好 ≥50%。所以 P6 可以给 P7 0 金币，全部 100 给自己。P7 没办法——他投反对也只有 1 票（50%），不通过需要 >50% 反对。方案通过。分配：(100, 0)。"

> "等等，让我重新确认：≥50% 同意则通过。2 人：P6 投自己（1 票同意，1 票反对）= 50%，通过。对。"

> "**3 个海盗（P5, P6, P7）：** P5 提案。他需要至少 2 票（包括自己）。他自己的票 + 还需要 1 票。P6 在 2 人情况下拿 100，所以 P6 只有在收到至少 101 金币时才愿意帮 P5 —— 不可能！所以 P5 不能争取 P6。但 P7 在 2 人情况下拿 0。P5 给 P7 1 个金币，P7 就会同意（比 0 好）。分配：(99, 0, 1)。P5 + P7 = 2/3 票 → 通过。"

> "**4 个海盗（P4, P5, P6, P7）：** P4 需要 2 票（共 4 人，≥50% = 2）。他自己一票 + 需要 1 票。在 3 人情况下：(P5=99, P6=0, P7=1)。P5 拿很多，争取不了。P6 拿 0，给 1 金币就行。分配：(99, 0, 1, 0)。P4 + P6 = 2/4 → 通过。"

> "**5 个海盗（P3, P4, P5, P6, P7）：** P3 需要 3 票（5 人中 ≥50% = 3）。自己 + 需要 2 票。在 4 人情况下：(P4=99, P5=0, P6=1, P7=0)。P4 拿很多，不争取。P5 和 P7 各拿 0，各给 1 金币。分配：(98, 0, 1, 0, 1)。P3 + P5 + P7 = 3/5 → 通过。"

> "**6 个海盗（P2, P3, P4, P5, P6, P7）：** P2 需要 3 票（6 人中 ≥50% = 3）。自己 + 需要 2 票。在 5 人情况下：(P3=98, P4=0, P5=1, P6=0, P7=1)。P3 拿很多。P4 和 P6 各拿 0，各给 1。分配：(98, 0, 1, 0, 1, 0)。P2 + P4 + P6 = 3/6 → 通过。"

> "**7 个海盗（P1 → P7）：** P1 需要 4 票（7 人中 ≥50% = 4，即 ceil(7/2) = 4）。自己 + 需要 3 票。在 6 人情况下：(P2=98, P3=0, P4=1, P5=0, P6=1, P7=0)。P2 拿很多。P3、P5、P7 各拿 0，各给 1 金币。"

> "**最终方案：(97, 0, 1, 0, 1, 0, 1)。** P1 + P3 + P5 + P7 = 4/7 ≥ 50% ✓。"

> "规律：n 个海盗时，最年长者给自己 100 − floor((n−1)/2)，给所有与他自己不同奇偶性的海盗各 1 金币。"

### 面试官看什么
- 立刻识别出逆向归纳
- 从最简单情况开始——不是直接解 7 人
- 准确理解 ≥50% 投票规则
- 边推理边说，清晰标注每一步

---

## 三、目击者报案博弈 | Witness Reporting — G-2

### (a) 单人何时报案？

单个目击者：报案获得 v − c，不报案获得 0。报案当且仅当 **v > c**。

### (b) 两人纯策略均衡

收益矩阵（每个格：(目击者1收益, 目击者2收益)）：

| 1 \ 2 | Report | Don't Report |
|--------|--------|--------------|
| Report | (v−c, v−c) | (v−c, v) |
| Don't | (v, v−c) | (0, 0) |

> 假定 v > c。
> - 如果对方 report：我不 report 更好（v > v−c）
> - 如果对方 don't report：我 report 更好（v−c > 0）
> - 没有纯策略对称均衡。两个纯策略非对称均衡：(Report, Don't) 和 (Don't, Report)。

### (c) n 人混合策略均衡

设每个目击者独立以概率 p 报案。

对任一人，期望收益：
- 报案：v − c（确定获得）
- 不报案：v × P(至少有一人报案 \| 我不报案) + 0 × P(没人报案)

P(至少一人报案 \| 我不报案) = 1 − P(其他 n−1 人都不报案) = 1 − (1−p)^(n−1)

所以不报案的期望收益 = v·[1 − (1−p)^(n−1)]

在混合策略均衡中，每个人对报案和不报案无差异：
v − c = v·[1 − (1−p)^(n−1)]
v − c = v − v·(1−p)^(n−1)
**p* = 1 − (c/v)^(1/(n−1))**

### (d) 至少一人报案的概率

P(至少一人报案) = 1 − P(所有人都不报) = 1 − (1−p*)ⁿ

代入 p*：1 − (1−p*)ⁿ = 1 − [(c/v)^(1/(n−1))]ⁿ = 1 − (c/v)^(n/(n−1))

随着 n → ∞，n/(n−1) → 1，所以概率趋近于 **1 − c/v**。

> 关键洞察：即使有很多目击者，犯罪被报案的概率也不会趋近于 100%！存在"责任分散"效应——人越多，每个人越觉得"别人会报的"。这与现实中的 bystander effect 高度吻合。

---

## 四、星巴克聚集 | Starbucks Clustering — G-3

### Think Aloud

> "This is a spatial competition problem. In a simplified model along a straight street (Hotelling's linear city), two competing firms face a trade-off: if they locate at opposite ends, they each capture their half of the market but lose customers in the middle. If they both locate at the centre, they split the market evenly but maximise access to all customers."

> "The Nash equilibrium is for both to locate at the centre — minimum differentiation. It's the same logic as political parties converging to the median voter in a two-party system."

> "In the real world, the story is richer. Starbucks and McDonald's clustering is partly about foot traffic: they both want to be in high-density areas. But there's also a complementarity effect: McDonald's benefits from Starbucks bringing coffee drinkers to the area, and vice versa. They're not pure substitutes."

> "Also think about search costs: if you want a coffee and see two coffee shops next to each other, you don't need to walk further to compare. This clustering reduces consumer search costs."

---

## 五、支票岛 | Cheque Island — S-2

### Think Aloud

> "This is a beautiful question about the nature of money. The cheque circulates without ever being cashed — it functions as a medium of exchange, a unit of account, and a store of value. That's exactly what money does."

> "Has anyone paid for the holiday? In a sense, no — no real resources have been transferred from the tourist to the hotel owner. But in another sense, yes — everyone in the chain has satisfied their obligations using the cheque as payment."

> "The deeper point: this is an allegory for fiat money. The pound notes in your wallet have no intrinsic value — they're just paper. They have value because everyone in the economy accepts them as payment, and they circulate indefinitely. The cheque on this island is the same: it's a social convention, a shared belief. Once everyone believes it's money, it IS money."

> "You can also think about it in terms of balance sheets: each person in the chain simultaneously has an asset (the cheque) and a liability (the obligation). The cheque circulates to settle liabilities without any 'real' resource transfer. In a pure credit economy, this is how all transactions work — no cash needed."

---

## 六、宏观经济政策精选

### M-1: Minimum Wage Above Equilibrium

> "The standard competitive model predicts: a binding minimum wage above equilibrium creates a surplus of labour — unemployment — because Qs > Qd."
>
> "But the empirical evidence (Card & Krueger, 1994) challenged this. Their study of fast-food restaurants in New Jersey vs Pennsylvania found no significant employment reduction after a minimum wage increase. Why?"
>
> "- **Monopsony power**: if employers have market power in labour markets, they can pay below competitive levels. A minimum wage can actually increase employment in a monopsony setting."
>
> "- **Efficiency wages**: higher wages → lower turnover, higher productivity → offset the cost."
>
> "- **Price pass-through**: firms raise prices slightly, demand barely changes → employment stable."
>
> "So the real answer is nuanced: in competitive, low-margin sectors, minimum wages likely reduce employment. In concentrated, high-turnover sectors, the effect may be small or even positive. The devil is in the empirics."

### M-5: Currency in a New Country

> "How is a currency valued? Several frameworks:"
>
> "1. **Purchasing Power Parity (PPP)**: the exchange rate should equalise the price of an identical basket of goods across countries. Long-run anchor."
>
> "2. **Interest Rate Parity**: if the new country's interest rates are higher, capital flows in, currency appreciates. Short-to-medium term driver."
>
> "3. **Balance of payments**: persistent current account deficits → downward pressure. Surpluses → upward pressure."
>
> "4. **Institutional credibility**: a new country's currency needs belief in its central bank's independence, fiscal discipline, and rule of law. Hyperinflation cases (Zimbabwe, Venezuela) show what happens when credibility collapses."
>
> "5. **Foreign reserves**: without sufficient reserves, the country can't defend the currency against speculative attacks."

---

## 七、题目使用建议

| 重要性 | 题目 | 理由 |
|--------|------|------|
| ⭐⭐⭐ | 图表绘制 GS-1~GS-10 | 面试必考，每天练 1-2 道 |
| ⭐⭐⭐ | 海盗分金 G-1 | 逆向归纳最佳练习题，剑桥极爱 |
| ⭐⭐⭐ | 支票岛 S-2 | 货币本质，一题涉深 |
| ⭐⭐ | 目击者报案 G-2 | 混合策略+责任分散，Tom Furber 经典 |
| ⭐⭐ | 最低工资 M-1 | 政策题经典，区分好学生和普通学生 |
| ⭐⭐ | 星巴克聚集 G-3 | 空间竞争，Hotelling 应用 |
| ⭐ | 新国货币 M-5 | 多框架综合，展示广度 |
