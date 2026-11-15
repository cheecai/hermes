# T6: Review Report — HFT Signals Research Project

**Reviewer:** T6 Review Subagent
**Date:** 2026-05-15
**Last Updated:** 2026-05-15 (Bug Fix Supplement)
**Files Reviewed:**
- `T1_microstructure.md` (280 lines)
- `T2_signal_literature.md` (300 lines)
- `T3_feature_design.md` (383 lines)
- `T5_model_design.md` (339 lines)
- `coder/features.py` (133 lines → **FIXED**)
- `coder/pipeline.py` (173 lines → **UPDATED**)
- `coder/explore_data.py` (81 lines)

---

## Supplement: Bug Fixes Applied (2026-05-15)

The following issues were identified in this review and subsequently fixed.

### Bug #1 — VWAP Formula (CRITICAL)

**File:** `features.py`, line 66

**Original (WRONG):**
```python
vwap = (df["last_prc"] * df["volume"]) / (df["volume"] + 1e-9)
# This simplifies to last_prc — NOT VWAP
```

**Fixed:**
```python
vwap = df["turnover_delta"] / (df["volume_delta"] + 1e-9)
# turnover_delta and volume_delta are per-tick increments (computed by pipeline)
```

**Root cause:** Cumulative `volume` counter divided into `last_prc * volume` cancels to `last_prc`. The fix uses the delta columns (per-tick increments computed by `compute_deltas()` in pipeline) so that VWAP properly weights each trade by its volume.

---

### Bug #2 — Volume Imbalance (CRITICAL)

**File:** `features.py`, lines 104–105

**Original (WRONG):**
```python
up_vol = np.where(up_mask, df["volume"], 0)      # cumulative volume
down_vol = np.where(down_mask, df["volume"], 0)  # cumulative volume
```

**Fixed:**
```python
up_vol = np.where(up_mask, df["volume_delta"], 0.0)    # per-tick delta
down_vol = np.where(down_mask, df["volume_delta"], 0.0) # per-tick delta
```

**Root cause:** When `last_prc` is unchanged (flat tick), cumulative `volume` still increases but price doesn't move — these trades are being incorrectly classified as buy or sell based on stale price direction. Using `volume_delta` (per-tick incremental volume) fixes this.

---

### Fix #3 — compute_deltas() Added to pipeline.py (MISSING)

**File:** `pipeline.py`

`volume_delta` and `turnover_delta` columns were required by both `compute_vwap()` and `compute_volume_imbalance()` but did not exist in the pipeline. Added:

```python
def compute_deltas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["volume_delta"] = df.groupby(["symbol", "trading_day"])["volume"].diff().fillna(df["volume"])
    df["turnover_delta"] = df.groupby(["symbol", "trading_day"])["turnover"]).diff().fillna(df["turnover"])
    return df
```

Must be called **before** `resample_to_window()` to produce correct per-window totals on resampled data.

---

### Fix #4 — T3 Category F Removed (Options Greeks)

**File:** `T3_feature_design.md`

Category F (Delta/Greeks features) used `cur_delta` and `last_delta` fields which exist **only for options** (IO/HO/MO). For IF/IH/IC/IM futures, these fields are 0 or null. Category F was removed. Options are out of scope for this project.

---

### Fix #5 — Label Design Separated (T5 + T7 Updated)

**Files:** `T5_model_design.md`, `T7_research_report.md`

The original "Target 1 — Market-Making" used the same directional label (`sign(return)`) as "Target 2 — Directional". These were separated into:
- **Track A:** `return_T` (continuous regression) for directional signals
- **Track B:** `survival_T` (binary: killed/survived) for market-making signals

Key insight: a model that predicts price direction well does NOT predict quote survival well. The MM loss function is asymmetric (killed quotes have unbounded loss, spread capture is bounded at spread/2).

---

## Original Review Content

---

## 1. Methodology Review

### 1.1 T1 — Microstructure Analysis

**Coverage Assessment: GOOD**

T1 correctly covers all required A-share futures microstructure factors:

| Factor | T1 Coverage |
|--------|-------------|
| IF/IH/IC/IM contracts | ✅ Section 2 (contract specs) |
| T+0日内回转交易 | ✅ Section 4 |
| 涨跌停板制度 (±10%日常, ±20%特殊) | ✅ Section 5 |
| 主力合约轮转机制 | ✅ Section 6 |
| CTP接入与穿透式监管 | ✅ Section 8 |

**Minor gap:** T1 does not discuss the 2024 程序化交易报告制度 (300笔/秒 high-frequency definition) mentioned in T2 Section 5.3, though this is a regulatory footnote rather than core microstructure.

### 1.2 T2 — Literature Survey

**Coverage Assessment: MOSTLY ADEQUATE, 2–3 MISSING PAPERS**

Core OBI/microstructure papers present:
- ✅ Cont et al. (2010, 2014) — OBI price impact model
- ✅ Su et al. (2021) — GOFI/log-GOFI for A-shares
- ✅ Markwick (2022) — OFI实战计算
- ✅ 中信建投/光大/天风/招商 (2017–2025) — A-share HFT因子

**Missing papers that should be cited:**
1. **Stoikov, S. (2008)** — the saga continuation "The Agent's Dilemma in a Limit Order Book" is mentioned in passing but not properly cited as a theoretical anchor for the market-making model in T5 Section 2.
2. **Lee, C.M.C. & Ready, M.J. (1991)** — the standard tick test for trade direction inference (up-tick/down-tick) is absent. This is essential for computing volume imbalance (up-volume vs down-volume) from snapshot data where directional trade flow must be inferred.
3. **Biais, B., Hillion, P. & Spatt, C. (1995)** — "Order Flow and Transaction Prices" — foundational for understanding how order book dynamics predict price changes in limit order markets.

**Missing topics:**
- No discussion of **queue priority** (price-time priority) and its effect on liquidity
- No coverage of **adverse selection cost** models for market makers (the Glosten-Milgrom 1985 model)

### 1.3 T3 — Feature Computability

**Coverage Assessment: SERIOUS INCONSISTENCY + MINOR UNIMPLEMENTABLE FEATURES**

**Critical inconsistency — data source mismatch:**

T3 Section "数据概述" explicitly states:
> 样本合约: `HO2401-C-2000` (WTI原油期权，虚值Call，行权价2000)
> 合约类型: WTI 原油期权，具备期权 Greeks 字段 (`delta`)，可构建期权专属特征

But T1 covers only 中金所股指期货 (IF/IH/IC/IM). T5 Section 7c specifies:
> A-share futures tick = 0.2 points

**These are incompatible.** WTI options and A-share futures have entirely different tick sizes, contract multipliers, Greeks fields, and market microstructure. The `cur_delta` and `last_delta` fields in T3 Section F make sense for options but not for futures. T3 acknowledges in its own footer (line 369):
> "在本次工作目录下 (`/home/claw/hermes/hft/quant/`) 未发现 T1 和 T2 的分析报告文件" — but those files now exist and confirm A-share futures, contradicting T3's WTI oil options framing.

**Uncomputable features:**

| Feature | Problem |
|---------|---------|
| `vol_per_trade` = `vol_delta / max(1, trade_count)` | `trade_count` is NOT in the data schema (Section 2, lines 27–32). Volume is cumulative per day, not per-trade. |
| `limit_up_prob` / `limit_down_prob` | Listed as "布林带/波动率模型估算" — not actually computed. No model specified. |
| `book_curvature` = `slope_sell + slope_buy` | Uses raw sum of slopes but T2 has no literature support for this specific formula |

**Features that ARE well-linked to T2:**
- `book_imbalance_3/5` ← OBI from T2 Section 1
- `book_pressure_buy/sell` ← VAMP from T2 Section 2.3
- `price_momentum` features ← Section 3 momentum/reversal mechanisms

### 1.4 T5 — Prediction Target & Evaluation

**Coverage Assessment: GOOD**

| Aspect | Assessment |
|--------|------------|
| Prediction target (`mid_price_{t+T} - mid_price_t`) | ✅ Reasonable, literature-aligned |
| 6 horizons (3s/6s/9s/15s/30s/60s) | ✅ Consistent with T2 signal decay (Section 5: "核心信号窗口 30秒~2分钟") |
| Time-based train/val/test split | ✅ No data leakage, chronological |
| IC > 0.05 threshold | ✅ Appropriate |
| Overfitting prevention | ✅ Early stopping (50 rounds), regularization, min_child_samples=100 |
| Flat threshold per tick size | ✅ Correctly differentiated (0.1 for IF/IH, 0.2 for IC/IM) |

**Minor issue:** T5 Section 7a mentions `is_limit_up`/`is_limit_down` binary indicators but these are not listed in T3 features. Ensure they are added.

---

## 2. Code Skeleton Review

### 2.1 features.py

**Critical bug — VWAP formula is wrong (line 66):**

```python
vwap = (df["last_prc"] * df["volume"]) / (df["volume"] + 1e-9)
```

This divides `last_prc * volume` by `volume`, which simplifies to `last_prc`. This is NOT VWAP. The correct formula requires per-trade price×volume summation:

```python
# Correct approach: vwap needs per-tick price-times-volume delta
# Since data only has cumulative volume/turnover:
# vwap_t = (turnover_end - turnover_start) / (volume_end - volume_start)
# NOT (last_prc * volume) / volume
```

The pipeline already tracks `turnover` and `volume` as cumulative counters. Per-window VWAP should be `(Δturnover) / (Δvolume)`.

**Minor issue — `volume_imbalance` (line 104–105):**

```python
up_vol = np.where(up_mask, df["volume"], 0)
down_vol = np.where(down_mask, df["volume"], 0)
```

This uses cumulative `volume` directly rather than `vol_delta` (tick-by-tick trade size). When `last_prc` is unchanged (flat tick), `volume` still increases due to the cumulative nature. The correct approach is to use `vol_delta = volume.diff()` and then split `vol_delta` by direction.

**Minor issue — `compute_spread` (line 39):**

`spread = df["ask1_prc"] - df["bid1_prc"]` — if both are zero simultaneously (pre-market rows), this produces zero spread with no warning.

### 2.2 pipeline.py

**Critical issue — turnover resampling (lines 44, 57–59):**

```python
sum_cols = ["volume", "turnover"]  # line 44
agg_dict[c] = "sum"  # lines 57–59
```

`volume` is a cumulative counter that resets each day, so summing within a resample window gives total volume — this is correct. However, `turnover` (cumulative notional) summed across a window overstates dollar volume if there are multiple ticks. More importantly, the **code does NOT produce per-window turnover deltas** needed for correct VWAP in features.py. The feature computation in features.py line 66 uses `last_prc * volume` which does not recover from this correctly.

**Potential look-ahead bias in `resample_to_window`:**

The aggregation uses `last` for price columns (bid/ask prices). For a 1-second window ending at time T, taking the last price in that window is correct — it uses only information available up to T. No look-ahead detected here.

**State reset between days:** The pipeline calls `get_all_dates()` sorted, processes each day separately, and concatenates at the end. Stateful features (rolling windows) would be reset per day since `process_date` is called independently per day. This is correct.

### 2.3 Look-Ahead Bias Assessment

| Source | Risk |
|--------|------|
| Features (features.py) | ✅ All use current or lagged values |
| Labels (T5 Section 1) | ✅ `mid_price_{t+T}` uses future window T — this is correct for supervised learning |
| Rolling windows | ✅ Window parameter passed to rolling(), no future leakage within window |
| resample_to_window | ✅ Uses `last` for prices (information available at end of window, not beyond) |

**No look-ahead bias detected in feature construction logic.** Labels inherently use future information by design (forecasting).

---

## 3. Consistency Review

### 3.1 T3 Features vs T2 Literature

| T2 Finding | T3 Feature | Alignment |
|------------|------------|-----------|
| OBI能解释约40-80%短期价格变动 | `book_imbalance_3/5` (Section B1) | ✅ Directly implemented |
| log-GOFI最优(R² 83-86%) | **NOT implemented** — only basic OBI | ❌ Missing |
| Micro-Price/VAMP | `book_pressure_buy/sell` (Section B1) | ✅ Conceptually aligned |
| 价格动量/反转共存 | `return_1s`, `price_momentum_10s` (Section A2) | ✅ Implemented |
| Amihud非流动性指标 | `amihud_1m` (Section H2) | ✅ Implemented |
| 持仓量(OI)变化信息 | `oi_velocity_1m/10m` (Section D2) | ✅ Implemented |
| 主力资金流信号半衰期5~30分钟 | No explicit multi-scale OI feature | ⚠️ Could add OI momentum at 5m/15m |
| 高频撤单行为信号价值 | No cancellation/withdrawal feature | ❌ Data lacks order-level withdrawal data |

**Missing feature set:** GOFI/log-GOFI (Su et al. 2021) is cited in T2 Section 1.2 as the best performer for A-shares (R² 83-86%), but features.py has no GOFI implementation. This is the most impactful missing feature.

### 3.2 T5 Model Suitability for T3 Features

| Model | Suitability |
|-------|-------------|
| LightGBM (GBDT) | ✅ Good for mixed-scale features; handles noisy tick-level data |
| XGBoost | ✅ Good diversity for ensemble |
| 2-Layer MLP | ✅ Can capture non-linear interactions between OBI + momentum |
| Logistic Regression | ✅ Correct as linear baseline |

**Issue:** T5 Section 5 says "Maximum 50 features per model (from ~100+ in T3)". But features.py only implements 7 features. There is a large gap between T3's 100+ designed features and the skeleton code's 7 implemented features.

### 3.3 6-Horizon Design vs Signal Decay Literature

T2 Section 5 states:
> OBI/OFI原始信号半衰期：约 **3~10秒**（30秒快照窗口内衰减最快）
> 量价反转信号半衰期：约 **1~3分钟**
> 主力资金流信号半衰期：约 **5~30分钟**

| Horizon | Alignment with T2 |
|---------|------------------|
| 3s | ✅ In OBI fastest-decay zone (3-10s) |
| 6s | ✅ In OBI fastest-decay zone |
| 9s | ✅ In OBI fastest-decay zone |
| 15s | ✅ End of OBI decay zone |
| 30s | ✅ Optimal window (T2: "以30秒~2分钟作为核心信号窗口") |
| 60s | ✅ Within reversal stable zone (1-3 min) |

**Design is coherent.** The 30s and 60s horizons are most justified by literature. Shorter horizons (3s/6s) are exploratory.

**Issue with 5-minute features in T3 (rv_5m, oi_velocity_10m):** These exceed the "2分钟以上信号需叠加其他因子验证" guidance. Not a bug but worth noting.

---

## 4. Specific Improvements

### Section 1 — Methodology

1. **T3/T1 data source mismatch (CRITICAL):** T3 Section 1 calls the data "WTI原油期权 (HO2401-C-2000)" with Greeks fields. T1 describes A-share futures (IF/IH/IC/IM). These are incompatible. Resolution: Reconcile to a single data source. If the actual data is A-share futures (as T1/T5 assert), remove all options-specific features (F: Delta/Greeks) from T3 and update the data description.

2. **GOFI/log-GOFI not implemented:** T2 Section 1.2 documents log-GOFI as the best-performing OBI variant for A-shares (R² 83-86%). Neither features.py nor T3 includes this. Implementation priority: HIGH. Formula from Su et al. (2021):
   ```
   GOFI = Σ (ΔB_n - ΔA_n)
   ΔB_n = m_b^n × (b_n - b_{n-1}) + Σ (q_{n,i}^b - q_{n-1,i}^b)
   ```

3. **Missing trade_count field:** `vol_per_trade` in T3 Section C3 requires `trade_count`. This field does not exist in the data schema (Section 2 of T3, lines 27–32). Either: (a) remove the feature, or (b) compute it as `vol_delta` (volume diff) which approximates per-trade volume if tick frequency is high enough.

### Section 2 — Code

4. **VWAP formula bug in features.py line 66:** The current formula `(last_prc * volume) / (volume + 1e-9)` equals `last_prc`, not VWAP. Fix by computing turnover delta per window:
   ```python
   # In features.py — for a pre-aggregated window:
   turnover_delta = df["turnover"].diff()
   volume_delta = df["volume"].diff()
   vwap = turnover_delta / (volume_delta + 1e-9)
   ```

5. **Turnover resampling in pipeline.py:** The `sum` aggregation for `turnover` accumulates cumulative turnover, not per-window dollar volume. The features.py VWAP bug compounds this. Fix: Add `turnover_delta` to the aggregation as a `diff` (not sum), or compute per-window turnover delta in features.

6. **Add GOFI and Micro-Price features:** Add to features.py:
   - `compute_gofi(df, window)` based on Su et al. 2021
   - `compute_micro_price(df)` using `bid1_qty * ask1_prc + ask1_qty * bid1_prc) / (bid1_qty + ask1_qty)`

### Section 3 — Consistency

7. **Feature count gap:** T3 designs 100+ features; features.py implements 7. For T5's model selection to be meaningful, at minimum implement the core feature groups (A: price, B: order book OBI/VAMP/GOFI, C: volume delta, D: OI) — target ~25-30 features before feature selection in T5 pipeline.

8. **T2 missing tick-test citation:** Add Lee & Ready (1991) as the method for inferring trade direction from tick data. This is required for `volume_imbalance` to be correctly computed when only snapshot (not full order-level) data is available.

9. **Limit-up/limit-down feature missing from T3 features list:** T5 Section 7a references `is_limit_up` and `is_limit_down` flags, but T3 Section G1 defines only `dist_to_limit_up/down` (distance features). Add binary `is_limit_up` / `is_limit_down` indicators to T3 and implement in features.py.

---

## Summary

| Area | Rating | Key Action |
|------|--------|------------|
| T1 Microstructure | ✅ Good | No change needed |
| T2 Literature | ⚠️ Adequate | Add Lee-Ready (1991), Stoikov (2009), GOFI citation |
| T3 Features | ❌ Inconsistent | Reconcile WTI options vs A-share futures data source |
| T5 Model Design | ✅ Good | Add `is_limit_up/down` features |
| features.py | ❌ Bug (VWAP) + incomplete | Fix VWAP, add GOFI, add Micro-Price |
| pipeline.py | ⚠️ Resampling issue | Fix turnover delta handling |
| Look-ahead bias | ✅ Clean | No future leakage detected |
| Cross-document consistency | ⚠️ Needs work | Resolve T3 data source mismatch; bridge feature count gap |

**Overall:** The methodology and model design are sound. The primary risk is the T3/T1/T5 data source inconsistency (WTI options vs A-share futures) and the VWAP formula bug. The feature implementation is severely incomplete relative to T3's 100+ design, which limits the T5 model evaluation from being meaningful.
