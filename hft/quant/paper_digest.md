# 📚 arXiv HFT Monitor — 2026-11-22

**Total:** 79 papers | 🆕 New: 0 | 🔥 34 | 📌 45 | ⚡ 0

---

## 🔥 Highly Relevant (5/5)

### [Algorithmic Market Making Can Lead to Rough Volatility Through the Order Book](https://arxiv.org/abs/2611.24028)
**Sai Niranjan Ramachandran** · cs.LG, q-fin.MF, q-fin.TR · 2026-11-18

> Existing work suggests that markets can show volatility with paths rougher than those of Brownian motion. In theory this can happen when the order flow is close to instability with memory that decays as a power law. However, it is not fully clear how such order flow could arise from the predominantly algorithmic market making that characterizes order book dynamics. We show one such consistent mech...

💡 The paper directly models limit order book dynamics via algorithmic market makers, order flow, and price impact, linking microstructure mechanisms to rough volatility with empirical validation on tick-level Binance order data.

### [Fine-Tuning an Order-Flow Foundation Model for Sub-Second Forecasting](https://arxiv.org/abs/2611.14117)
**Fedor Shabashev** · q-fin.TR · 2026-11-10

> Generative models have become the standard approach in language and vision. These models are typically pretrained first and then fine-tuned. Recent work demonstrates how to pretrain an autoregressive generative model on Level-3 order-flow data. However, to our knowledge, no one has fine-tuned such a model yet for downstream tasks.   Here we first pretrain a 300M-parameter generative model on Level...

💡 It directly models Level-3 order flow with a pretrained generative model for sub-second microprice return and volatility forecasting, targeting execution and market making applications.

### [Is price-impact decay statistically identifiable by propagator estimation? Diffusive prices force the inferred kernel to be transient and fine-tuned](https://arxiv.org/abs/2611.10574)
**Shunta Fujiwara, Yuki Sato, Kiyoshi Kanazawa** · q-fin.TR, cond-mat.stat-mech, physics.soc-ph · 2026-11-07

> Despite the long memory of market-order flow, price dynamics remain diffusive---a seemingly paradoxical coexistence known in econophysics as the diffusivity puzzle. The propagator model has long been regarded as a promising solution: price impact decays in time, finely balanced against the order-flow memory, and propagators inferred from data have been reported to be consistent with this fine bala...

💡 It directly addresses price-impact propagator estimation, order-flow long memory, and the identifiability of impact decay—core market microstructure and HFT modeling issues.

### [Towards Robust Reinforcement Learning Market Making: Lessons from Loss Function Experimentation](https://arxiv.org/abs/2611.09012)
**Siddharth Nand, Bora Guney** · cs.LG, q-fin.CP, q-fin.TR · 2026-11-06

> Market makers play a vital role in ensuring efficient trade within financial markets. Recent literature has delved into training market-making systems using reinforcement learning. This paper delves into the impact of various loss function formulations on risk management behavior within reinforcement-based market making. Through empirical evaluation, we contrast profit-maximizing strategies with r...

💡 The paper directly addresses reinforcement learning market making, loss function design for inventory/cash risk management, and practical algorithmic trading strategy refinement—core topics in HFT and microstructure research.

### [Does a Trading Policy Need to Know What It Trades? Microstructure Invariance and Zero-Shot Transfer of Execution Policies](https://arxiv.org/abs/2611.08701)
**Hieu Tran, Hong Yu** · cs.LG, cs.CE, q-fin.TR · 2026-11-05

> Execution algorithms are calibrated asset by asset, because the queues, trade rates and bid-ask spreads they face differ by orders of magnitude across assets. For reinforcement learning this is zero-shot generalisation across contexts of very different scales, and microstructure invariance proposes a normalisation fixed by theory: measured in each asset's own units of time, size and price, markets...

💡 It directly models limit order book execution (queue waiting vs. spread crossing) with RL policies on tick-level Nasdaq data, testing microstructure invariance, order flow features, and zero-shot transfer across assets and venues.

### [Beyond Anonymous Order Flow: Wallet Identity as a Feature for Short-Horizon Return Prediction](https://arxiv.org/abs/2611.05218)
**Jingqiu Ding, Daojing Zhai** · q-fin.TR, q-fin.ST · 2026-11-03

> Conventional public order-book data summarize trading without identifying the accounts behind it. Hyperliquid's Level-4 record also exposes persistent pseudonymous wallet addresses. We reconstruct full-depth books from consensus-ordered messages and evaluate wallet identity as a feature for short-horizon return prediction. The July 1-27, 2026 record covers 17.1 billion messages, 14.3 million aggre...

💡 It uses tick-level L4 order book reconstruction and wallet-level order flow to predict one-second returns, directly addressing microstructure, order flow, and short-horizon HFT signal research.

### [Calibration of Passive Market Impact with a Queue-Sensitive Propagator Model](https://arxiv.org/abs/2610.38442)
**Yadh Hafsi, Fabrizio Lillo, Grégoire Szymanski** · q-fin.TR, math.PR, q-fin.MF · 2026-10-28

> We develop a framework for calibrating passive market impact, defined as the price response to liquidity-providing limit orders, in contrast to the impact of liquidity-consuming market orders. We build on the model of Ouazzani Chahdi, Rosenbaum, and Szymanski (arxiv:2412.07461), which combines Hawkes-driven market-order flow with queue-reactive limit-order and cancellation dynamics. Within this mo...

💡 It directly models limit-order-book microstructure, queue dynamics, and passive market impact with high-frequency order-book calibration, making it core HFT/microstructure research.

### [Optimal Order Placement under a State-Dependent Hawkes Process Limit Order Book model](https://arxiv.org/abs/2610.37324)
**Jonathan Chávez Casillas, Li Gan** · q-fin.TR, q-fin.CP, q-fin.MF · 2026-10-27

> We study optimal quote placement for a market maker facing order flow modeled by a state-dependent Hawkes process. A block-based linear demand specification links market-order counts to execution volumes, providing the demand moments required by a continuous time discrete state dynamic programming formulation. Under a quadratic terminal inventory penalty, we characterize inventory-dependent quotes...

💡 Directly models optimal market-making quote placement in a limit order book using a state-dependent Hawkes process for order flow, with LOBSTER tick data and inventory-dependent quotes—core HFT/microstructure topics.

### [Event definition and the branching ratio: Hawkes estimates of price-change clustering in the consolidated quote feed](https://arxiv.org/abs/2610.36317)
**Hyoeun Lee** · q-fin.ST, q-fin.CP, q-fin.TR · 2026-10-26

> Hawkes models of price changes in the consolidated US quote feed find a sub-millisecond kernel component and a branching ratio near criticality. We show that in large-tick stocks the first is the feed's construction: half of NBBO changes are locks or depleted quotes, resolved within a millisecond, which the model reads as excitation. Defining the event as a mid-price level persisting for one milli...

💡 It directly analyzes Hawkes excitation in the consolidated quote feed at sub-millisecond/tick resolution, addressing event definition, quote dynamics, and branching-ratio estimation central to microstructure and HFT signal modeling.

### [Do Round Numbers Hold Prices? Occupation Densities and Depth-Conditioned Hazards in the Limit Order Book](https://arxiv.org/abs/2610.34787)
**Jiwon Jung, Kiseop Lee** · q-fin.TR, q-fin.ST · 2026-10-26

> Prices cluster at round numbers, a pattern often interpreted as evidence that these levels act as price barriers. This pattern also admits a mechanical explanation: more liquidity rests there, and prices take longer to leave deeper queues. Limit order book data allow us to distinguish these mechanisms through a tick-grid framework in which local time counts departures and level-wise volatility ref...

💡 The paper directly models limit order book dynamics, depth-conditioned departure hazards, and tick-grid price clustering, making it highly applicable to microstructure and HFT research on queue position and LOB modeling.

### [Tracking High-Frequency Trading Activity in China and Its Effects on Market Quality](https://arxiv.org/abs/2610.33400)
**Li Guo, Frank Weikai Li, Ding Qi et al.** · q-fin.TR · 2026-10-24

> We develop a new order-level proxy for high-frequency trading (HFT) activity based on precise order placement and study its effects on market quality. With quotes updating multiple times per second, millisecond-level order-book access makes high-frequency traders more likely to submit active exact-match orders, defined as limit orders priced exactly at the prevailing best opposite-side quote. Usin...

💡 It develops a tick-level order-book proxy for HFT using millisecond data, validating it against quote updates, order imbalance, cancellation speed, short-horizon return prediction, and price impact/adverse selection—directly core to microstructure and HFT research.

### [Optimal Size in Market Making under State-Dependent Hawkes Process](https://arxiv.org/abs/2610.31903)
**Jonathan Chávez Casillas, Li Gan** · q-fin.TR, q-fin.CP, q-fin.MF · 2026-10-22

> We study market making with a parametric model of executed volume that accounts for quote placement and state-dependent order flow. Executed volume is expressed as the product of an average order size, an exponential demand function, and a Prony-series multiplier depending on quote depth, market-order count constructed from a state-dependent Hawkes model. An approximation result for finite Prony s...

💡 It directly models market making with state-dependent Hawkes order flow, quote placement, executed volume, and inventory control using limit-order-book data, making it core microstructure/HFT research.

### [Intraday Forecasting Ability and Liquidity Provision of Institutional Traders](https://arxiv.org/abs/2610.31141)
**Xinlei Hao, Jiajun Guo, Jussi Keppo et al.** · q-fin.TR, q-fin.GN, q-fin.ST · 2026-10-22

> This study uses a high-frequency dataset from a stock exchange to examine how forecasting ability and liquidity provision relate to institutional traders' proprietary intraday profitability. We discover persistent forecasting abilities among traders. Specifically, we demonstrate that hypothetical flow-following strategies based on the execution flows of these skillful traders yield annualized Shar...

💡 Uses high-frequency exchange data to study intraday forecasting, execution flow, passive/aggressive liquidity provision, and matched-position P&L—directly relevant to HFT and microstructure research.

### [Understanding the Inner Workings of a State-Space Foundation Model for Limit Order Books](https://arxiv.org/abs/2610.28753)
**Valentin Mohl, Alexandre Bismuth, Aramis Marti-Shahandeh et al.** · q-fin.TR, cs.LG · 2026-10-20

> Autoregressive foundation models offer state-of-the-art capabilities to simulate the market by generating the message flow of limit order books (LOBs). Yet, without understanding their inner workings, research directions are hard to narrow and practical use in real-world trading environments remains uncertain. This study therefore asks what these models actually learn about market microstructure. ...

💡 It directly analyzes a state-space model trained on LOB message streams, showing decodable order-flow imbalance and steerable microstructure representations—core to HFT signal and LOB modeling research.

### [LOB-Impact Benchmark: Emergent Market Impact in Generative Limit Order Book Models](https://arxiv.org/abs/2610.27100)
**George Nigmatulin, Valentin Mohl, Sascha Frey et al.** · q-fin.TR, cs.LG · 2026-10-19

> Realistic market impact is essential for generative limit order book (LOB) models to serve as world models for trading agents. If a simulator misprices this mechanism, agents learn policies that are optimal in the simulator but wrong in the real market. Existing metrics assess generated streams purely through distributional comparison with historical data, leaving counterfactual response to an age...

💡 Directly addresses limit order book modeling, metaorder injection, market impact laws, and execution-style order flow in generative LOB simulators—core microstructure and HFT topics.

### [Cooperative Multi-Agent Reinforcement Learning for Market Making on Prediction-Market Order Books](https://arxiv.org/abs/2610.26789)
**Skander Lejmi** · stat.ML, cs.LG, cs.MA · 2026-10-19

> A market maker provides liquidity by quoting prices to buy and sell an asset, earning the spread while managing inventory risk. We study market makers trained with multi-agent reinforcement learning on prediction markets, specifically Polymarket, whose thin order books pose distinct challenges. Three challenges underpin this research: adverse selection may cause a policy trained on real data to st...

💡 Directly applies multi-agent RL to market making on reconstructed L2 order book data with order-level flow, inventory risk, adverse selection, and reward shaping—core HFT/microstructure topics.

### [Probabilistic Limit Order Book Forecasting with Conditional Diffusion Models](https://arxiv.org/abs/2610.25495)
**Junyu Chen, Franklin Liu, Moshu Xu et al.** · cs.LG, econ.EM, q-fin.TR · 2026-10-18

> Modeling limit order book (LOB) dynamics is central to market forecasting and execution-strategy evaluation. While diffusion models achieve strong empirical performance, existing LOB snapshot models typically lack a learned recurrent encoder and formal statistical guarantees. We introduce LOBGrad, a conditional DDPM framework for probabilistic LOB forecasting that combines an autoregressive RNN en...

💡 The paper directly models limit order book dynamics with tick-level probabilistic forecasting, order book queue metrics, and microstructure stylized facts, making it core HFT/microstructure research.

### [Cross-product Modelling in Continuous Intraday Electricity Markets via Hawkes Processes](https://arxiv.org/abs/2610.23619)
**Ayoub Jhabli, Tarek Alskaif, Kwabena E. Bennin et al.** · q-fin.TR · 2026-10-16

> As renewable energy integration accelerates, intraday continuous (IDC) electricity markets have become essential for short-term balancing. However, the simultaneous trading of overlapping contracts with varying granularities creates complex, hidden liquidity dependencies that are critical to market stability but remain poorly understood. This paper proposes a multivariate State-Dependent Hawkes Pr...

💡 Uses level 3 LOB tick data to model order flow cross-excitation, queue imbalance, and spread dynamics in continuous intraday markets, directly applicable to microstructure and HFT research.

### [OrderFlowDiT: Transport-Regularized Diffusion Transformer for Probabilistic Limit-Order Supply Forecasting](https://arxiv.org/abs/2610.22727)
**Jung Hun Phee, Tucker Balch** · cs.LG, cs.AI, q-fin.TR · 2026-10-15

> We study the conditional distribution of limit-order volume submitted over the next five minutes, given the current order book and recent order flow. The task requires capturing price placement, total volume, and predictive uncertainty jointly. Coordinate-wise diffusion losses do not explicitly account for price displacement, while normalizing fields to unit mass removes information about total vo...

💡 It directly models limit-order book volume-at-price fields at five-minute horizons with order flow conditioning, order book imbalance, and price impact geometry, making it core microstructure and HFT-relevant.

### [How Much Screening Buys a Second? Speed, Selection, and the Maker's Spread](https://arxiv.org/abs/2610.21510)
**Aleksei Adadurov, Eduard Airapetian, Anton Chtepine et al.** · q-fin.TR, q-fin.MF · 2026-10-15

> We study the spread a liquidity provider needs to break even against counterparties that can exploit a stale quote, and we place two defenses on a single scale: repricing sooner and screening informed flow. A break-even condition pins down the exact screening rate at which a slower maker matches a faster unscreened venue: the selection that buys back the extra staleness. The result requires only a...

💡 It directly models maker spread economics, stale-quote picking-off, repricing latency, and informed-flow screening in a limit-order-book/AMM context with tick-level data, making it core microstructure and HFT-relevant.

### [StochLOB: Heavy-Tailed Score Matching for Robust Limit Order Book Trend Prediction](https://arxiv.org/abs/2610.21081)
**Arshia Abolghasemi, Seyed Reza Tavakoli, Parsa Naderi et al.** · cs.LG, q-fin.TR, stat.ML · 2026-10-15

> Score-based diffusion methods usually perturb data with Brownian Gaussian noise, corresponding to a light-tailed forward stochastic differential equation (SDE). For market time series this SDE can be a poor abstraction: limit order book (LOB) order flow is heavy-tailed, bursty, and occasionally jump-like. We study STOCHLOB, a training-only score-matching framework that changes the forward diffusio...

💡 It directly models limit order book dynamics with heavy-tailed order flow and evaluates intraday LOB trend prediction on tick-level Coinbase data, squarely within microstructure and HFT signal research.

### [Neural Estimation of Irreversibility in Real and Simulated Limit Order Book Paths](https://arxiv.org/abs/2610.16151)
**Hyeonjun Yeo, Doohwi Cha, Yoontae Hwang** · q-fin.TR · 2026-10-12

> A path indistinguishable from its own reverse carries no arrow of time, so time irreversibility is a necessary condition for a directed mechanism to be readable from trajectories alone. In finance it has been measured only on scalar series such as returns and volatility. We define the irreversibility rate of a coarse-grained limit order book path as the forward-to-reverse log-density ratio per eve...

💡 It directly analyzes limit order book paths from market-by-order tick data, quantifying order-sensitive temporal asymmetry and validating order book simulators, which is core microstructure and HFT-relevant research.

### [Exact Phase-Type Point Processes for Certified Measurement and Prediction of Event Streams](https://arxiv.org/abs/2610.14948)
**Sayak Dutta** · cs.LG, q-fin.ST, q-fin.TR · 2026-10-10

> Temporal point processes are used both to measure market mechanisms, for example how fast prices absorb news and how much of the reaction is the market responding to itself, and to predict the next event. We show that one algebraic object, the phase-type (Erlang-chain) state space, serves both purposes with exact likelihoods. For measurement, we build a multiscale phase-type Hawkes process whose p...

💡 The paper directly models event streams with Hawkes/phase-type point processes, applies them to LOBSTER order-book data and intraday price absorption around macro releases, and provides closed-form intensities/compensators relevant to HFT signal and microstructure modeling.

### [Market Impact Estimation via Causal Foundation Models](https://arxiv.org/abs/2610.12537)
**Dennis Thumm, Ying Chen** · cs.LG, cs.CE, q-fin.TR · 2026-10-08

> When a trader executes a large order, the relevant question is not \emph{what will the price be?} but \emph{what would the price have been had I not traded?} Market impact is thus a causal quantity, yet classical models (Almgren--Chriss, propagators) regress price on flow, which is biased whenever informed flow moves prices through information as well as trading. We present a proof-of-concept \emp...

💡 It directly models market impact and metaorder execution via causal estimation on limit-order-book data (ABIDES, Nasdaq, crypto perps), addressing price impact, order flow confounding, and counterfactual execution—core microstructure/HFT concerns.

### [Latent Continuum of Regimes in Limit Order Book Dynamics](https://arxiv.org/abs/2610.05740)
**Anjali Thawait** · q-fin.TR, q-fin.CP, q-fin.MF · 2026-10-05

> Market-regime models typically assume a finite set of discrete latent states. We examine whether high frequency limit-order-book dynamics exhibit distinct regime separation or apparent regimes result from discretising an underlying continuum, analysing deep limit-order book data for EURO STOXX 50 index futures across 987 clean trading days from 2022 to 2025 using 30, 45 and 60-second aggregation w...

💡 The paper directly models limit order book dynamics at 30-60 second aggregation using covariance-state geometry and latent regime structure, with explicit forecasting of LOB states at intraday horizons, making it highly applicable to microstructure and HFT research.

### [Priority Gas Auction Cadence and Searcher Competition: Evidence from Flashblocks on Base](https://arxiv.org/abs/2610.03922)
**Pranay Anchuri, Edward W. Felten, Akaki Mamageishvili** · cs.CE, cs.GT, q-fin.TR · 2026-10-02

> Flashblocks divide a block's priority gas auction into shorter sequential auctions that commit transaction order before the block is complete. We ask how this auction cadence affects bidding and competition among automated arbitrageurs, or searchers. In July 2025 Base replaced a single 2 s auction with ten 200 ms auctions. We use this change to estimate the searcher response from on-chain data alo...

💡 It directly studies priority gas auction cadence, searcher bidding competition, latency-based ordering, and micro-auction dynamics at 200ms timescales—core HFT/microstructure concerns in on-chain markets.

### [Packets, Transactions and Queues: Design Principles for HFT Systems from a Measurement Study of CME Market Data](https://arxiv.org/abs/2609.32848)
**Vincent Maciejewski** · q-fin.TR, cs.DC, cs.PF · 2026-09-26

> HFT systems are conventionally built as a single-threaded event loop, on the rule that every thread hop adds latency. We test that rule against a measurement study of more than a year of CME market data for the NQ front-month contract, following every packet and matching-engine transaction through the feed's two exchange timestamps, and checking the results against a live production receiver. Pack...

💡 It directly analyzes CME market data packet/transaction timing, queueing, and latency at microsecond scale to derive HFT system design principles, squarely within microstructure and HFT infrastructure research.

### [Agentic Limit Order Books: Phase Transitions and Market Impact](https://arxiv.org/abs/2609.31260)
**Jan Rosenzweig** · q-fin.TR, cs.AI, q-fin.CP · 2026-09-25

> We investigate the systemic macroscopic dynamics emerging from Limit Order Books (LOBs) populated exclusively by autonomous reinforcement-learning agentic traders. By formalizing agent interactions within a microscopic order-matching engine, we examine two fundamental quantitative phenomena: equilibrium phase transitions in order flow regime shifts, and the structural dynamics of market impact. We...

💡 The paper directly models limit order book dynamics, order flow regime shifts, and market impact with agentic traders, squarely within microstructure and HFT research scope.

### [TensorLOB: Structure-Preserving Tensor Learning for Limit Order Book Forecasting](https://arxiv.org/abs/2611.02866)
**Yuxuan Gu, Danilo Mandic** · cs.LG, q-fin.ST · 2026-11-02

> The limit order book (LOB) records outstanding buy and sell orders across multiple price levels. Its state evolves over time across market side, price level, and order attribute, naturally forming a multiway structure. However, existing LOB models typically flatten these dimensions into a matrix model, thus obscuring the existing structural relationships. Starting from first principles and the mar...

💡 It directly models limit order book structure (side, price level, order attribute) for short-horizon LOB forecasting on tick-level FI-2010 data, squarely within microstructure and HFT signal research.

### [Herding or Racing? Decomposing Cross-Account Order-Flow Persistence in On-Chain Markets](https://arxiv.org/abs/2611.02616)
**Yichong Bai** · cs.CE, q-fin.CP · 2026-11-02

> Most of the autocorrelation in trade signs on decentralized exchanges comes from pairs of trades sent by different wallets. For Uniswap v3, this has been read as herding dominating order splitting -- the reverse of what equity markets show. We show that this herding share mixes two quantities: the probability $p$ that consecutive orders come from the same account, which is small when thousands of ...

💡 It directly analyzes order-flow persistence, cross-account sign correlation, and arbitrage-driven co-movement at block-level granularity in on-chain markets, with implications for price impact and liquidity provider losses—core microstructure and HFT topics.

### [Reinforcement Learning with Hawkes-Structured Networks for Market Making](https://arxiv.org/abs/2610.16524)
**Fernando Acero, Philipp Plank, Yufei Zhang** · cs.LG, q-fin.CP · 2026-10-12

> Market making under realistic order-flow dynamics is challenging due to the clustered, self-exciting nature of order arrivals, which are naturally modeled by non-Markovian Hawkes processes. We propose a model-free reinforcement learning (RL) framework for market making with general Hawkes order-flow dynamics. We first establish non-asymptotic performance bounds that quantify the loss incurred by a...

💡 The paper directly addresses market making with Hawkes-modeled order flow, RL-based quoting policies, and order arrival intensity estimation, all core to HFT and microstructure research.

### [Event History Over Scale: Compact Transformers for Low-Latency Limit Order Book Forecasting](https://arxiv.org/abs/2610.02917)
**David Schaurecker, Lasse B. Strand, Kevin O'Sullivan et al.** · q-fin.CP, cs.CE · 2026-10-02

> Short-horizon price-trend prediction from limit order books in equity and intraday electricity markets requires models that combine predictive quality with low single-sample latency and a small serialized model size to keep pace with rapid and continuous market updates. We introduce MBOFormer, a 7,203-parameter causal transformer, and MBOFusion, a 14,371-parameter extension with a slow temporal-co...

💡 It directly models market-by-order (level-3) event histories for short-horizon LOB forecasting with sub-millisecond latency and tiny model size, squarely targeting HFT-relevant microstructure prediction and deployment constraints.

### [A Spread-Gated Hawkes-Flocking Model for Best Bid and Ask Dynamics, with an Application to Limit Order Placement](https://arxiv.org/abs/2609.36631)
**Hyoeun Lee, Kiseop Lee** · q-fin.CP, q-fin.MF · 2026-09-29

> We study the joint dynamics of the best bid and ask prices with a spread-gated Hawkes-flocking model. The model tracks four types of best-quote movements: spread-narrowing movements are switched off when the spread is at its one-tick minimum, and a cross-side excitation term, whose activation depends on the prevailing spread, links the two sides of the book. We show that the process is non-explosi...

💡 The paper directly models best bid/ask quote dynamics with a Hawkes-flocking process on intraday LOB data and derives optimal limit order placement, squarely addressing microstructure, order book dynamics, and execution.

### [Stochastic Modelling of High-frequency (HF) Crypto Limit Order Book (LOB) with General Compound Marked Hawkes Process](https://arxiv.org/abs/2611.20839)
**Mine Caglar, Serhat Guldogan, Anatoliy Swishchuk** · q-fin.MF, math.PR · 2026-11-16

> The paper is devoted to the stochastic modelling of high-frequency crypto Limit Order Book (LOB) with general compound marked Hawkes process (GCMHP). We consider marked Hawkes process in a general form. LLN and FCLTs with stochastic and constant centralization are stated. Numerical example for high-frequency LOB dataset for BTC (bitcoin) based on sources from HF crypto LOB data is presented as wel...

💡 The paper directly models high-frequency crypto limit order books using marked Hawkes processes, squarely addressing LOB modeling and microstructure dynamics at tick scale.

## 📌 Relevant (4/5)

### [Trading Before a Committed Rebalance](https://arxiv.org/abs/2611.25762)
**Khizar Qureshi** · q-fin.TR, math.OC, q-fin.MF · 2026-11-19

> An institution must complete a portfolio adjustment, but traders who prepare inventory for it can choose whether to participate. We study how public forecasts affect the institution's cost in a Bayesian execution game with optional activation, transient impact, and uniform-price terminal completion. The curvature of equilibrium cost as a function of the posterior target mean determines the value o...

💡 It models strategic pre-positioning and inventory supply around anticipated institutional rebalances with transient price impact and Bayesian execution games, directly relevant to market microstructure and execution/price-impact research, though it is theoretical and lacks tick-level HFT signal or LOB modeling.

### [Improving Algorithmic Trading for BESS on Intraday Electricity Markets through Distributional Price Forecasts](https://arxiv.org/abs/2611.17170)
**Simon Hirsch, David Schaurecker, David Wozabal** · q-fin.ST, q-fin.CP, q-fin.TR · 2026-11-12

> Grid-scale battery energy storage systems (BESS) are becoming increasingly important in short-term energy markets, where they help balance fluctuations in variable renewable generation. In many countries, the continuous intraday market is the most important wholesale market for BESS to monetize their flexibility. In this paper, we propose an extension to the myopic rolling intrinsic policy that in...

💡 It uses limit order book dynamics and high-frequency intraday simulation for short-term price forecasting and trading optimization, directly engaging microstructure features though in an electricity market rather than equities.

### [Deep Learning for Operator Maps in Optimal Liquidation](https://arxiv.org/abs/2611.14245)
**Ryan Donnelly, Luca Galimberti, Brian Healy et al.** · q-fin.TR, math.PR · 2026-11-10

> We analyze the solution map of a optimal execution problem in which price dynamics are subject to a general transient impact kernel. Given the structure of the optimal trading strategy derived by Abi Jaber and Neuman in \cite{https://doi.org/10.1111/mafi.12465}, we show that the strategy is locally Lipschitz continuous with respect to the underlying model parameters governing temporary and transie...

💡 It directly addresses optimal execution with transient market impact kernels and neural-network approximations of the optimal strategy map, which is core to execution algorithms and price impact modeling in microstructure.

### [Optimal Trading Speed on Blockchain](https://arxiv.org/abs/2611.13616)
**Ruizhe Jia, Shihao Yu** · q-fin.TR, econ.GN · 2026-11-10

> On blockchain-based exchanges, faster blocks weaken the priority-fee competition among arbitrageurs and shift rents from the block producer to them. Equilibrium liquidity peaks at an interior block speed; beyond a threshold, an active liquidity provider cream-skims and passive capital shrinks. Evidence from the Base Flashblocks upgrade, a tenfold block-speed increase, confirms the predictions. Pri...

💡 It models arbitrage and liquidity provision dynamics on blockchain exchanges with priority-fee competition, block-speed effects on spreads and toxic flow—directly analogous to latency arbitrage, market making, and price impact in microstructure, though in a blockchain rather than traditional LOB setting.

### [Making sense of rule 605](https://arxiv.org/abs/2611.13365)
**Peter B. Lerner** · q-fin.TR, q-fin.GN, q-fin.ST · 2026-11-09

> The paper analyzes monthly reports of two companies: one market maker, Virtu, and one broker-dealer, SoHo, in the period between January 2021 and March 2024. The predictive power of standard methods for the probability laws of stock orders- linear regression and LSTM- is poor, despite their probability laws being relatively stable. However, the month-to-month correlations are highly stable and pre...

💡 Analyzes order routing, execution quality, and order flow distributions from Rule 605 reports (Virtu/SoHo), directly touching market microstructure and execution dynamics though at monthly rather than tick-level granularity.

### [Optimal execution in a fractional setting with reinforcement learning](https://arxiv.org/abs/2611.11373)
**Matthieu Garcin, Jiang Pu, Thomas Verrier** · q-fin.TR, q-fin.CP, q-fin.ST · 2026-11-08

> We consider the problem of optimal liquidation with linear market impact, as in the seminal work of Almgren and Chriss, but with an asset driven by a fractional Brownian motion. For $H \neq 1/2$, we observe that the deterministic solution given by Almgren and Chriss is no longer optimal. We develop a strategy to exploit the information induced by the correlation between price increments. The strat...

💡 It addresses optimal execution with market impact and reinforcement learning, directly relevant to execution algorithms and price impact models, though the fractional Brownian motion framing is somewhat theoretical rather than tick-level empirical.

### [The End-of-Day Reversal After 2019: A Pre-Registered Test on S&P 500 Stocks Excluding Heavily Traded Names](https://arxiv.org/abs/2611.09286)
**Alex Vidovich, Zivana Zerjal** · q-fin.ST, q-fin.TR · 2026-11-06

> Baltussen, Da and Soebhag (2025) document an end-of-day reversal in U.S. stocks through December 2019: intraday losers outperform intraday winners over the last half hour of trading. We test it on later data, on point-in-time S&P 500 members excluding about 80 heavily traded stocks we had examined in earlier, unpublished work. Under a private pre-registration, the 2016-2019 data had to reproduce t...

💡 It studies intraday end-of-day reversal using last-trade-to-close timing and dollar-volume weighting, directly touching intraday return predictability, order flow, and closing auction microstructure relevant to HFT execution and short-horizon signals.

### [Price-Volume Correlations Are Always Zero](https://arxiv.org/abs/2611.08528)
**Victor Olkhov** · econ.EM, q-fin.PM, q-fin.PR · 2026-11-04

> We argue that the use of the empirical time series of values, volumes, and prices of consecutive trades made during the averaging interval to calculate the price-volume correlation in a way that follows the definition of correlation always gives zero correlation. We show that the usual expression for the empirical calculation of the correlation misleads the researchers and doesn't fulfill the defi...

💡 It directly addresses trade-level price-volume correlation calculations and trade classification issues in microstructure data, though it is a methodological critique rather than an HFT signal or LOB model.

### [Learning AI Agents, Market Makers, and Stress in Automated Markets](https://arxiv.org/abs/2611.01799)
**Irene Aldridge** · econ.EM, cs.LG, econ.TH · 2026-11-01

> Automated markets increasingly route order flow from learning trading agents through automated market makers (AMMs). We model trader archetypes as AI agents defined by their reward functions and analyze the feedback they create on a constant-product AMM. Herd-dominated and arbitrage-dominated markets of equal size have identical return distributions and turnover, so no rule based on volatility, va...

💡 Models AI trading agents and automated market maker feedback with order flow, spread dynamics, liquidity fragility, and maker-taker pricing—core microstructure themes, though in an AMM/crypto context rather than classic LOB/HFT.

### [Non-Convex Market Makers: Coherence without Convexity, Friction, and Parallel Composition](https://arxiv.org/abs/2611.00502)
**Peter Cotton** · q-fin.MF, q-fin.TR · 2026-10-31

> Cost-function market makers are always assumed convex, and convexity is not what makes them coherent. For a path-independent maker the exact no-arbitrage condition is a chord condition, that every chord slope of the cost lie in the convex hull of payoffs; convexity enters the standard axiomatics through a separate requirement, monotone information incorporation, and dropping it leaves coherent non...

💡 It provides a rigorous microstructure-theoretic treatment of market maker coherence, bid-ask spreads, no-trade intervals, and consolidated limit order book aggregation, directly relevant to market making and LOB modeling though framed in prediction-market cost-function terms rather than HFT empirics.

### [Early-Buyer Groups and Fast-Wallet Teams on a Bonding-Curve Launchpad: A Prospective Measurement Study of pump.fun on Solana](https://arxiv.org/abs/2610.39458)
**Fail Gafarov** · physics.soc-ph, cs.SI, q-fin.TR · 2026-10-29

> We study coordinated groups of wallets on a bonding-curve launchpad (pump.fun on Solana), using a complete record of 200\,443 token launches, 15\,854\,121 curve trades and 51\,025\,958 SOL transfers over 88.3 hours. A prospective, multi-channel discovery procedure (co-buying, shared funding, joint signing, transfers, consolidation) yields 23\,710 wallet groups. Without ground-truth labels we valid...

💡 It analyzes intraday tick-level trade and wallet-level order flow on a launchpad, addressing coordinated wallet groups, early-buyer signals, and short-horizon price paths—relevant to microstructure and HFT-style signal evaluation, though limited to a niche crypto bonding-curve venue rather than classic LOB modeling.

### [Equilibria and Learning in Competitive Market Making](https://arxiv.org/abs/2610.30891)
**Matteo Onger, Luigi Foscari** · cs.GT, cs.LG, q-fin.TR · 2026-10-22

> We propose a market-making game played among $N \ge 2$ strategic market makers and a single non-strategic representative trader. In a continuous quote space, standard finite-game arguments do not apply, while non-convex and discontinuous payoffs rule out classical continuous existence results and complicate learning. Nonetheless, we characterize pure-strategy Nash equilibria (PSNEs) and show that ...

💡 The paper models strategic market makers' equilibrium bid-ask spreads and learning dynamics in a limit-order-style quote space, directly addressing market making, spread dynamics, and price impact—core microstructure topics—though it is theoretical/simulation-based rather than empirical tick-data HFT.

### [From Alpha to Execution: Trading Horizons, Regimes, and Schedules under Concave Impact and Hurst Scaling](https://arxiv.org/abs/2610.23749)
**Dnyanesh Kulkarni, Revant Nayar** · q-fin.TR, math.OC, q-fin.MF · 2026-10-16

> Classical execution models assume linear impact, diffusive prices, and an exogenous horizon. We study execution under concave power-law impact and Hurst-scaled price fluctuations, and make two contributions.   First, we choose the execution horizon by maximizing the Sharpe ratio of the trade's realized P&L. Price moves during the execution window are part of that P&L, so executing more slowly redu...

💡 It directly addresses optimal execution scheduling under concave market impact and Hurst-scaled price dynamics, which is core microstructure/execution-algorithm research, though it is theoretical rather than tick-data/HFT-signal empirical work.

### [Combinatorial Arbitrage in Prediction Markets](https://arxiv.org/abs/2610.23517)
**Hongjian Shi, Daojing Zhai** · q-fin.TR, q-fin.CP · 2026-10-16

> We develop a framework to identify and quantify arbitrage across logically related prediction-market contracts. We prove that prices outside the convex hull of admissible payoff vectors admit arbitrage and identify optimal arbitrage portfolios through integer programming. Using venue metadata and semantic analysis of resolution criteria, we recover 1.9 million logical relations and compile them in...

💡 It analyzes arbitrage across logically related contracts using full-depth order book replay and execution against resting orders, which is directly relevant to microstructure and cross-venue arbitrage, though it focuses on prediction markets rather than classic HFT signals like order book imbalance or latency.

### [Where Backtests and Live Trading Part Ways: Six Defects from One Intraday System](https://arxiv.org/abs/2610.21846)
**Alex Vidovich, Zivana Zerjal** · q-fin.ST, q-fin.TR · 2026-10-15

> Backtests of intraday strategies can drift away from what the live system actually does; in our case, the drift never showed in summary statistics. We report six defects found while running one intraday US equity system live and comparing its live days with their backtest replay. Three came from data: a default feed that carried a small fraction of real opening volume, historical prices adjusted f...

💡 It directly addresses intraday equity system implementation defects (data feeds, timestamp handling, order sizing, config-to-execution gaps) that are core to live-vs-backtest fidelity in HFT/microstructure research, though it lacks explicit LOB/imbalance/impact modeling.

### [Diffusive Market Impact: A Consistent Microfoundation](https://arxiv.org/abs/2610.11691)
**Julius F. Bonart** · q-fin.TR, q-fin.MF · 2026-10-08

> Structural price diffusivity explains many empirical regularities of market impact including the ``square-root law'' and its crossover to a linear regime for low trading rates \citep{bonart2026diffusive}. One of its central predictions is that an information-neutral trading strategy generates a diffusive impact state. We microfound this result in an economy with a trader and many arbitrageurs who ...

💡 It provides a microfounded model of price impact and diffusive impact states with arbitrageurs, directly relevant to market impact models and order flow dynamics, though it is theoretical rather than tick-level empirical HFT work.

### [On Bonart's interpretation of the Square-Root Impact Law](https://arxiv.org/abs/2610.10053)
**J. -P. Bouchaud, I. Mastromatteo, B. Toth** · q-fin.TR, cond-mat.stat-mech · 2026-10-07

> The square-root impact law (SRIL), $I = Yσ\sqrt{Q/V}$, bundles two facts that a single mechanism must explain at once: a shape (impact proportional to square-root of traded volume $Q$) and an amplitude ($Y=O(1)$, independent of the participation rate $\varphi$). Bonart has recently proposed an elegant solution: if realized and counterfactual prices are both diffusive, information-neutral impact mu...

💡 The paper directly engages market impact models, metaorder execution, and propagator/transient impact dynamics central to microstructure and execution research, though it is theoretical rather than empirical HFT signal work.

### [Modelling Regime Shifts in Continuous Intraday Electricity Markets with State-dependent Hawkes Processes](https://arxiv.org/abs/2610.08169)
**Ayoub Jhabli, Tarek AlSkaif, Kwabena E. Bennin et al.** · q-fin.TR · 2026-10-06

> The growing importance of intraday trading in Europe, driven by the increasing penetration of renewable energy sources, has led to higher volatility and periods of market stress. Understanding how order flow behaves under varying liquidity conditions requires models that adapt to the state of the market. This paper proposes a multivariate state-dependent Hawkes process to model the flow of orders ...

💡 It models intraday order flow with state-dependent Hawkes processes conditioned on LOB spread, volume, and volatility regimes, directly engaging microstructure dynamics though focused on electricity markets rather than equities/HFT latency.

### [A Finite Bid--Ask Spread from Replenishment Displaced from the Quote](https://arxiv.org/abs/2610.07985)
**Christopher Angstmann, Derick Diana, Tim Gebbie** · q-fin.TR, physics.soc-ph · 2026-10-06

> We give a unified analytic account of a finite bid--ask spread in a two-field reaction--diffusion order book. The model retains separate bid and ask densities in operational time, with diffusion, cancellation, reaction and external order creation. On the symmetric equal-coefficient branch, the imbalance field determines the reaction price, while the total standing density carries the spread geomet...

💡 It models bid-ask spread formation, order book densities, replenishment, and price impact in a reaction-diffusion LOB framework, directly engaging microstructure mechanisms though analytically rather than with tick data or HFT signals.

### [Measuring Trade Direction in a Prediction Market: Settlement Ground Truth and Trading-Cost Measurement on Polymarket](https://arxiv.org/abs/2610.06412)
**Philipp D. Dubach** · q-fin.TR, econ.EM · 2026-10-05

> Trade-sign errors can change measured trading costs even when classification accuracy is high. We validate the side of Polymarket's public trade prints against the taker leg of each print's on-chain settlement. On twelve selected days between April and August 2026, spanning both exchange generations, 92.1% to 100.0% of prints match a settled taker leg, with exact side and token agreement on all 24...

💡 It directly addresses trade classification (Lee-Ready, tick test, bulk volume) and spread/impact measurement with tick-level settlement data, though on a prediction market rather than an equity LOB, limiting direct HFT applicability.

### [Mixture-of-Experts for Cryptocurrency Order Execution: Training Stability, Tail Risk, and Failure Modes](https://arxiv.org/abs/2610.03369)
**Alexander Ardaiz, Varun Budati, Ali Habibnia** · q-fin.TR, cs.LG · 2026-10-02

> Deep reinforcement-learning policies for order execution can vary substantially across training seeds, so apparent architectural gains may reflect favourable training realisations rather than reproducible properties of the architecture. We evaluate vanilla Double Deep Q-Learning (DDQL), K-means-partitioned mixtures of DDQL experts at $K \in \{2, 4, 8\}$, and dense networks parameter-matched to the...

💡 It studies RL-based order execution on 5-minute BTC/USDT limit order book data with implementation shortfall, tail risk, and training stability, directly engaging execution algorithms and LOB microstructure though at a coarser 5-minute aggregation rather than tick-level HFT signals.

### [Beyond Supra-Competitive Outcomes: Collusive Behaviour in Deep Reinforcement Learning for Optimal Execution Games](https://arxiv.org/abs/2610.00619)
**Christos Spyridon Koulouris, Carlo Campajola** · q-fin.TR, cs.AI · 2026-09-30

> In this paper, we extend earlier findings of supra-competitive outcomes in optimal-execution games by identifying a learned punitive mechanism that deters deviations and provides behavioural evidence of collusion. We investigate this mechanism in a two-player, finite-horizon Almgren-Chriss liquidation game. Independent proximal policy optimisation agents with access to within-episode price and act...

💡 It studies multi-agent RL for optimal execution (Almgren-Chriss liquidation), directly touching intraday trading strategy, price impact, and strategic order flow dynamics relevant to microstructure and algorithmic execution research.

### [A Generalized Langevin Model of Latent Liquidity and Concave Price Impact](https://arxiv.org/abs/2609.37872)
**Andrey Itkin** · q-fin.TR, q-fin.CP, q-fin.MF · 2026-09-29

> We model market impact as the response to submitted order flow net of counterflow from latent traders, activated when price displacements from the level that would prevail without the order exceed individual thresholds. Order flow depletes this pool, and a generalized Langevin equation governs its recovery over several time scales. Its memory kernels are finite sums of exponentials, so its Markovi...

💡 It models order flow, latent liquidity, and concave/square-root price impact with multi-timescale memory kernels, directly engaging market impact and liquidity microstructure theory though without tick-level empirical calibration or HFT signal testing.

### [When Hedging Changes the Payoff: Option Replication with Price Impact and Execution Costs](https://arxiv.org/abs/2609.36257)
**David Itkin, Leandro Sánchez-Betancourt** · q-fin.MF, math.PR, q-fin.TR · 2026-09-28

> Hedging a derivative by trading the underlying asset changes the payoff that the hedging intended to replicate. We study this phenomenon when trading generates price impact and execution costs. In a binomial model, we characterize replication through a fixed-point equation. In continuous time, we derive a nonlinear pricing PDE whose implicit terminal condition captures the nature of the moving tar...

💡 It models hedging with price impact and execution costs, deriving nonlinear PDEs and linking underlying LOB shape to option spreads—directly relevant to market impact and microstructure, though not tick-level HFT signals.

### [Evolution of Market Microstructure in the Age of AI](https://arxiv.org/abs/2609.33058)
**Irene Aldridge** · econ.EM, cs.GT, q-fin.GN · 2026-09-27

> Market microstructure studies how trading rules turn orders into prices and allocations. Those rules have been rebuilt repeatedly: for floor traders, electronic limit order books and high-frequency trading, batch auctions and dark pools, blockchains run by automated market makers and block builders, and now AI agents that discover, pay for, and compete over resources. This survey traces that evolu...

💡 Survey directly covers HFT, limit order books, AMMs, MEV/transaction ordering, and algorithmic collusion—core microstructure topics—though it is a broad conceptual survey rather than a tick-data empirical study.

### [How Much Must a Private Mempool Hide? Exact Leakage Thresholds for Sandwich Attacks](https://arxiv.org/abs/2609.31379)
**Tingyi Lin, Jiazhuo Li, Ruoran Lai** · cs.GT, cs.CR, q-fin.TR · 2026-09-25

> Private and encrypted mempools hide pending transactions to stop sandwich attacks and other forms of maximal extractable value (MEV), but what they hide is rarely everything: a transaction's pair, direction, and a coarse range for its size can still leak. How much leakage makes sandwiching pay? We answer exactly for a fee-free constant-product automated market maker, the pricing rule behind Uniswa...

💡 It models MEV/sandwich attacks on AMMs with leakage thresholds and auction dynamics, directly relevant to microstructure and HFT-adjacent MEV extraction, though focused on DEX/AMM rather than traditional LOB.

### [Which Past Matters? Training History and Multi-Forecast Horizon in Equity Transformers](https://arxiv.org/abs/2611.23126)
**Chariton Chalvatzis** · q-fin.ST, cs.LG, q-fin.CP · 2026-11-17

> More historical data can improve estimation while introducing relationships that transfer poorly to current market conditions. We therefore examine how training quantity and historical selection interact with forecast horizon in intraday equity prediction. We deploy twelve configurations which combine four sampling and validation policies with 6, 12 and 24 month training quantities under a fixed c...

💡 It studies intraday equity return prediction with a Transformer across 5-120 minute horizons using walk-forward refits, directly touching short-horizon forecasting and training-window design relevant to HFT signal research, though it lacks order book, trade classification, or microstructure features.

### [Neural Realized Measures: Forecast-Supervised Intraday Aggregation for Volatility Forecasting](https://arxiv.org/abs/2611.07287)
**Brian Sing Fan Chan, Jennifer So Kuen Chan** · q-fin.ST, stat.ML · 2026-11-05

> High-frequency volatility forecasting typically separates measurement from prediction: intraday observations are first compressed into a daily realized measure using a fixed aggregation rule, and the resulting statistic is then passed to a forecasting model. This conventional pipeline therefore treats measure construction as forecast-agnostic preprocessing. We ask whether the aggregation stage its...

💡 It uses intraday five-minute data and bar-level attribution for volatility forecasting, directly engaging realized measures and intraday aggregation relevant to microstructure, though it targets daily volatility forecasting rather than tick-level HFT signals or order book dynamics.

### [How market volatility responds to a preceding price trend: a lag-resolved measurement in cryptocurrencies and equities](https://arxiv.org/abs/2611.04533)
**Gulsah Bicki, Taylan Akdogan** · q-fin.ST · 2026-11-03

> We quantify the response of market volatility to a preceding price trend as a function of lag at minute resolution. The asymmetry of the response is investigated. The sample consists of trades in three of the largest cryptocurrencies on a single exchange and in three large US stocks and the S&P 500 exchange-traded fund between 2020 and 2026. For the cryptocurrencies the asymmetry is positive, matc...

💡 It analyzes minute-resolution trade data and lag-resolved volatility-trend asymmetry (leverage effect, time-reversal decomposition) in crypto and equities, directly touching intraday dynamics and price-impact/volatility microstructure, though it lacks LOB, order flow, or HFT signal specifics.

### [Compiling and forecasting implied volatility surfaces via survey sampling, tempered inverse-probability sequence learning, and causal activity clocks](https://arxiv.org/abs/2610.33438)
**Deepak Bastola, Eli Prushansky** · stat.AP, q-fin.ST · 2026-10-24

> Compiling implied volatility (IV) surfaces and forecasting derivative risk from high-frequency equity and options feeds requires addressing contract heterogeneity, schema shifts, volatility clustering, and non-stationary trading activity. Using a split-adjusted NVIDIA (NVDA) equity and options panel (2018-2025), this study integrates finite-population survey sampling, tempered inverse-probability ...

💡 It uses high-frequency equity/options feeds, intraday activity clocks, and IV surface forecasting with sequence models, touching microstructure-relevant timescales though focused on volatility surface construction rather than core LOB/HFT signals.

### [Common Signals, Spurious Cross-Excitation, and Identification in Multivariate Hawkes Processes](https://arxiv.org/abs/2610.19428)
**Jiwon Jung, Kiseop Lee** · stat.ME, q-fin.ST · 2026-10-14

> Multivariate Hawkes models are widely used to measure endogenous interactions in event data, but latent common signals can generate apparent excitation even without structural interaction. We characterize the resulting linear projection and construct stable, nonnegative Hawkes processes that share the mean intensity and Bartlett spectrum of common-signal models despite having different excitation ...

💡 It develops identification and estimation theory for multivariate Hawkes processes—the core statistical tool for modeling self- and cross-excitation in high-frequency trade/order-flow event data—with a crypto transaction application, though it is methodological rather than directly about LOB dynamics or HFT signals.

### [Nyström Attention Matches Full Attention for Cross-Sectional Stock Prediction](https://arxiv.org/abs/2609.08106)
**Kunhan Guo** · cs.LG, q-fin.ST · 2026-09-08

> MASTER's inter-stock multi-head attention -- the module responsible for modeling cross-sectional stock relationships -- accounts for 42.5% of model parameters and 25% of predictive value. We systematically decompose this module and uncover a surprising structure: the learned attention is near-uniform (perplexity 278/300), yet forcing exact uniformity eliminates all cross-sectional discrimination. ...

💡 Directly applicable to microstructure via low-rank attention for cross-sectional stock prediction, with relevance to order flow and LOB modeling, though not focused on tick-level HFT signals.

### [Regimes in the Order Flow](https://arxiv.org/abs/2609.07989)
**Ramzi Jebali** · q-fin.TR, q-fin.CP, q-fin.MF · 2026-09-07

> Financial markets alternate between periods of relative stability and instability, with structural breaks marking the transitions between these regimes. Identifying such breaks in real time is a central requirement for any trading or risk system operating at high frequency. This report studies Bayesian Online Changepoint Detection (BOCPD) and two extensions proposed in the literature, and applies ...

💡 Directly applies real-time Bayesian changepoint detection to signed order flow, a core microstructure signal for regime shifts in high-frequency trading.

### [Evaluating the Predictive Validity of ICT's Accumulation-Manipulation-Distribution (AMD) Model on CME E-Mini NASDAQ-100 Futures](https://arxiv.org/abs/2610.35887)
**Veer Taylor** · stat.AP, q-fin.ST, q-fin.TR · 2026-09-07

> To our knowledge, this paper provides the first systematic quantitative evaluation of the ICT Accumulation-Manipulation-Distribution (AMD) model on CME E-Mini NASDAQ-100 futures (NQ). The AMD model proposes that institutional participants structure intraday price delivery in three phases: overnight accumulation in the Asian session, a deliberate false breakout during London, and directional delive...

💡 It tests intraday order-flow/liquidity-pool hypotheses on 15-minute futures data with session-based timing, false-breakout detection, and regime-conditional signal validity—directly relevant to microstructure and short-horizon prediction, though limited by coarse 15-min bars and no LOB/tick-level data.

### [Filtering without recursion and some of its uses in financial economics](https://arxiv.org/abs/2609.07207)
**Simon Donker van Heel, Neil Shephard** · econ.EM, q-fin.ST, stat.ME · 2026-09-07

> We develop a filter for time series, defined at each time $t$ as the minimizer of a discounted convex combination of observed and expected losses. The filter can be estimated by simulation to an arbitrary level of accuracy in $O(1)$ flops at each time point $t$ and can be run for all values $t=1,...,T$ in parallel. These methods are applied to robustly compute a preaveraged price process from the ...

💡 Directly applies to high-frequency trade-level data (1.5M trades/day) for robust preaveraged price estimation and volatility signature analysis, addressing microstructure noise with non-linear filtering.

### [Optimal Stratified Allocation for Rare-Event Onset Forecasting in Dependent Sequences](https://arxiv.org/abs/2609.04420)
**Jaskaran Singh** · math.ST, q-fin.ST, stat.ML · 2026-09-03

> Let a finite population of n labelled examples carry a class-weighted loss, with pi*n in a rare positive class weighted by N0/N1. We study estimation of total risk from a subsample K << n under designs allocating K0 and K1 draws to the two strata.   We derive the exact finite-population variance of the weighted risk estimator under class-conditional sampling without replacement and solve for the o...

💡 Directly applies stratified sampling theory to rare-event onset forecasting in financial price regimes, with explicit relevance to intraday/event-driven microstructure prediction and design-based efficiency analysis.

### [Modeling Trade Durations under Temporal Granularity Effects in Forex Markets](https://arxiv.org/abs/2609.02660)
**Vladimír Holý** · q-fin.ST · 2026-09-02

> Trade durations in high-frequency foreign exchange data exhibit increased occurrence near integer values. To address this empirical phenomenon, we propose the granularity-adjusted autoregressive conditional duration (GA-ACD) model. It is based on a novel two-component mixture distribution consisting of a standard generalized gamma component for regular durations and a second component that locally...

💡 Directly models trade durations in FX tick data with a novel ACD extension, relevant to intraday dynamics and microstructure, though not focused on LOB or HFT signals.

### [End-to-End Neural Shrinkage of Indefinite Pairwise Correlation Matrices for Small-Cap-Inclusive Portfolios](https://arxiv.org/abs/2608.30446)
**Christian Bongiorno, Lorenzo Villassero** · q-fin.PM, cs.LG, q-fin.ST · 2026-08-31

> Small-cap-inclusive equity universes contain recently listed and intermittently traded securities, so enforcing a common look-back discards a substantial fraction of the available information. Pairwise-complete estimation preserves the longest overlap for each asset pair, but the resulting correlation matrix can be indefinite because its entries are computed on different samples. This prevents dir...

💡 Directly applicable to microstructure via covariance estimation for portfolio optimization with market impact and execution frictions, though it focuses on daily rebalancing rather than tick-level HFT signals.

### [Risk-Sensitive Reinforcement Learning for an Options Market Maker: An Empirical Study with Real S&P 500 Options](https://arxiv.org/abs/2611.10956)
**Jacky Chen, Ing-Haw Cheng, John Hull et al.** · q-fin.RM, cs.LG, q-fin.CP · 2026-11-07

> Options market makers absorb client order flow and must hedge the resulting inventory risk under trading frictions. We study whether an option hedging reinforcement learning (RL) agent trained on historical market data outperforms three alternatives in tail-risk protection: (i) traditional delta hedging, (ii) simple hedge-ratio rules, and (iii) the same agent trained in simulated markets. Most RL ...

💡 It studies an options market maker hedging inventory risk with RL on real intraday-ish option data, touching market making, price impact/frictions, and risk management, though it focuses on hedging policy rather than LOB dynamics or HFT signals.

### [Introducing the CZAR Loss: A Tailored Objective Function for Financial Log-Return Predictions](https://arxiv.org/abs/2609.36061)
**Joel Pfeffer, J. M. Diederik Kruijssen, Florian Stecker et al.** · cs.LG, cs.CE, q-fin.CP · 2026-09-28

> In quantitative finance, standard regression losses are misaligned with the economics of return prediction. As the conditional mean of financial log-returns is close to zero, symmetric losses such as the mean squared and mean absolute errors make the constant zero forecast a near-optimal solution, penalizing models with genuine but noisy directional skill. This applies both during training, where ...

💡 It proposes a loss function for intraday return prediction with directional accuracy and LightGBM experiments on BTC tick-level data, directly relevant to HFT signal modeling though not order-book-specific.

### [Mean Field Games of Optimal Trading with an SPDE Model of the Limit Order Book](https://arxiv.org/abs/2610.38988)
**Hanchao Liu, Dena Firoozi** · q-fin.MF · 2026-10-28

> We develop a mean field game model for optimal trading in which the interaction among traders is mediated by the dynamics of the limit order book. The bid- and ask-side order densities are modelled as stochastic processes with values in infinite-dimensional function spaces that solve stochastic partial differential equations (SPDEs) with stochastic order submission rates and multiplicative infinit...

💡 It models limit order book dynamics with order flow, price impact, and strategic trading via mean field games, directly engaging microstructure themes though at a theoretical/aggregate rather than empirical tick-data level.

### [Bias correcting transaction cost models for characteristic function based estimators](https://arxiv.org/abs/2610.25445)
**Abhik Rana, Sarvesh Ravichandran Iyer, Sandeep Juneja** · q-fin.MF, stat.AP · 2026-10-18

> Effective transaction cost is a necessary step for devising any competing financial trading strategy in the absence of quote data. Classically, Roll's model estimated the transaction cost using the first order autocovariance of the difference between daily transaction prices, while Hasbrouck's Bayesian approach used iterative posterior simulation. However, Roll's model fails when the first order a...

💡 It develops bias-corrected characteristic-function estimators for effective transaction cost/spread from price data, directly addressing bid-ask spread estimation and trade price dynamics central to microstructure research.

### [Optimal Trading Filters and the Value of Predictive Signals](https://arxiv.org/abs/2610.24558)
**Matteo Smerlak** · q-fin.MF, math.OC, physics.soc-ph · 2026-10-17

> The value of a forecast depends on its accuracy, but also on its actionability. In trading, an investor must translate return forecasts into positions while accounting for trading costs and the lingering impact of earlier trades. We solve the stationary quadratic trading problem with transient price impact using tools from prediction theory: Wiener-Hopf factorization gives the optimal policy as th...

💡 It develops optimal trading filters under transient price impact and derives execution policies from predictive signals, directly engaging market impact models and execution algorithm design relevant to microstructure and HFT.

### [Convex Modeling of Price Cross-Impact over Time](https://arxiv.org/abs/2609.04712)
**Vincent Yinjun-Wang, Madeleine Udell** · math.OC, q-fin.CP, q-fin.PM · 2026-09-04

> Transaction costs can make or break a trading strategy, particularly in relative-value trading of commodity and macro markets, where edges are a few basis points. Price impact is a central component of transaction cost. Price impact models usually include self-impact (a trade in a contract moves that contract's price) but omit two well-documented effects: cross-impact (a trade in one contract also...

💡 Directly addresses transient and cross-impact in multi-asset futures trading over days, relevant to execution cost modeling and market impact research, though not tick-level HFT.

### [The Market's Conditioning Representation: Equilibrium, Crowding, and Convention Multiplicity](https://arxiv.org/abs/2608.18299)
**Alejandro Rodriguez Dominguez** · q-fin.PM · 2026-08-18

> Asset-pricing models typically condition on a fixed information set. This paper endogenises the market's conditioning architecture by allowing portfolios to choose representations whose induced exposures affect prices. Capital allocated across representations determines aggregate positions and the clearing premium, while price feedback changes representation value and, through causal certification...

💡 Directly applicable to microstructure via representation crowding, cross-impact, and price feedback, though it focuses on equilibrium conventions rather than tick-level HFT signals.


---
_Generated: 2026-11-22 00:05_