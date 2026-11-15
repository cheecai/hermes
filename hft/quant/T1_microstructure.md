# T1: Market Microstructure & A-Share Futures Contract Specifications

## 1. Contract Specifications

### 1.1 Index Futures Overview

| | IF (CSI 300) | IH (SSE 50) | IC (CSI 500) | IM (CSI 1000) |
|---|---|---|---|---|
| Underlying | CSI 300 Index | SSE 50 Index | CSI 500 Index | CSI 1000 Index |
| Tick Size | 0.2 points | 0.2 points | 0.2 points | 0.2 points |
| Point Value | CNY 300/point | CNY 300/point | CNY 200/point | CNY 200/point |
| Daily Limit | ±10% | ±10% | ±10% | ±10% |
| Contract Months | Current, next, next 2 quarters | Current, next, next 2 quarters | Current, next, next 2 quarters | Current, next, next 2 quarters |
| Settlement | Cash settlement | Cash settlement | Cash settlement | Cash settlement |
| Final Settlement Price | Last 2h VWAP | Last 2h VWAP | Last 2h VWAP | Last 2h VWAP |

### 1.2 Contract Multipliers & Trading Units

- **IF / IH**: CNY 300 per index point
  - 1 tick = 0.2 points = CNY 60
  - Example: IF trades at 4000 → CNY 1,200,000 notional per contract
- **IC / IM**: CNY 200 per index point
  - 1 tick = 0.2 points = CNY 40

### 1.3 Settlement Mechanics

- **Daily Settlement**: Mark-to-market at `settle` price (computed by exchange, ~16:30)
- **Final Settlement**: Cash settlement on expiry date
  - Settlement price = VWAP of last 2 trading hours
  - No physical delivery
- **Last Trading Day**: The third Friday of contract month (or prior business day if holiday)

---

## 2. Trading Hours

### 2.1 Regular Session

| Session | Time | Notes |
|---------|------|-------|
| Opening Auction | 09:25 – 09:30 | Price discovery, no trading |
| Continuous Trading (AM) | 09:30 – 11:30 | Main morning session |
| Lunch Break | 11:30 – 13:00 | No trading |
| Continuous Trading (PM) | 13:00 – 15:00 | Main afternoon session |
| Close | 15:00 | End of day |

**No night session** for index futures (unlike commodity futures).

### 2.2 Data Characteristics at Open/Close

- **09:25–09:30**: Opening auction — orders matched once, no continuous flow during this window
- **09:30**: Opening auction result disseminated, first continuous tick
- **11:30–13:00**: Lunch break — no data (gap in `recv_ts`)
- **15:00**: Close — last continuous tick, then no data until next day 09:25

**Implication for signal design**: Treat auction periods separately. Do not compute rolling features (e.g., OBI, volatility) across the lunch break gap without timestamp adjustment.

---

## 3. T+0 Settlement Rules

- Intraday positions can be closed and reopened unlimited times
- Each trade incurs commission fee + exchange fee
- **No overnight position restriction** (unlike A-share stock T+1)
- Large intraday volume possible; high-frequency strategies can flip positions instantly

**Signal implication**: Intraday reversal signals are more actionable since no T+1 restriction on flipping.

---

## 4. Price Limits (Limit Up / Limit Down)

### 4.1 Daily Price Limits

- **Routine**: ±10% from previous settlement (`settle` price)
- **New contract / Expiry day**: ±20% (expansion period)
- `lu` = limit up price = `settle * 1.10` (or 1.20 on special days)
- `ld` = limit down price = `settle * 0.90` (or 0.80 on special days)

### 4.2 Limit States & Order Book Implications

When `last_prc == lu` (limit up):
- Bid side: No more buy orders can be placed (bid1_qty may be exhausted or bid price at/near lu)
- Ask side: Large queue of sell orders
- Interpretation: Bullish sentiment exhausted, upside liquidity dried up
- OBI: Completely skewed (numerator → 0, or ask fills completely)
- Strategy signal: `is_limit_up = True` suppresses OBI-based predictions

When `last_prc == ld` (limit down):
- Ask side: No more sell orders
- Bid side: Large queue of buy orders
- Interpretation: Bearish sentiment exhausted, downside liquidity dried up
- Same suppression logic applies

### 4.3 Rollover Period Dynamics

- During last 3 trading days before expiry, open interest shifts from front month to next
- Volume spikes, bid-ask spread may widen
- Front month contract becomes illiquid; next/quarter month takes over
- **Action**: Filter by trading volume. Only trade/use data from the contract with highest open interest.

---

## 5. Order Book Structure

### 5.1 Available Data Fields

The `api_depth_new_20110.parquet` contains:

```
bid1_prc, bid1_qty  (5 levels)
ask1_prc, ask1_qty  (5 levels)
last_prc           — last traded price
volume             — cumulative volume for the day
turnover           — cumulative turnover for the day
oi                 — open interest
recv_ts            — nanosecond-level receive timestamp
time               — human-readable HH:MM:SS
symbol             — contract code (IF2401, IC2406, etc.)
```

### 5.2 Order Book Implications for Signals

- **5-level depth** allows OBI computation at multiple levels (level 1, 3, 5)
- **Nanosecond recv_ts** allows precise event-time analysis (not just exchange time)
- **OI field** enables main contract detection (contract with highest OI = current main contract)
- **No trade direction field** — cannot directly infer whether each trade was buyer- or seller-initiated
  - Workaround: Infer from mid-price movement after trade: if `last_prc > mid_prc` after trade, likely buy-initiated

---

## 6. Main Contract Identification

For a given underlying (IF/IH/IC/IM), multiple contract months trade simultaneously. The **main contract** (主力合约) is the one with highest open interest.

**Detection from data:**
```python
main_if = df[df['symbol'].str.startswith('IF')].groupby('symbol')['oi'].last().idxmax()
```

**Rollover detection:**
```python
# If front-month OI drops >30% while next-month OI rises, rollover is happening
```

**Signal design implication**: Compute features only on the current main contract. Mixing front and back contracts contaminates time series.

---

## 7. CTP & Market Data Interface Context

CTP (Comprehensive Transaction Platform) is the standard front-end API for CFFEX (China Financial Futures Exchange).

### 7.1 Data Delivery Characteristics

- Exchange → CTP → User (typically < 1ms latency)
- `recv_ts` in our data is the receive timestamp (local), not necessarily exchange matching time
- For signal latency analysis: compare `recv_ts` deltas between consecutive ticks
- Typical inter-tick interval for active IF: ~50–500ms (during continuous trading)

### 7.2 Implications for HFT Signal Design

- Signals computed at tick frequency must account for variable inter-arrival time
- Aggregation windows (3s/6s/9s/15s/30s/60s) smooth out tick timing noise
- Use `recv_ts` (not `time`) for precise windowing

---

## 8. Signal Design Implications Summary

| Microstructure Factor | Impact on Signal Design |
|----------------------|------------------------|
| T+0 intraday flipping | Reversal signals more actionable; no overnight hold bias |
| ±10% daily limit | Limit-up/down states suppress OBI; add binary indicators |
| 5-level order book | Compute multi-level OBI (L1, L3, L5) |
| No trade direction | Infer from mid-price post-trade movement |
| Opening auction 09:25–09:30 | Exclude from continuous-trading model or flag separately |
| Lunch gap 11:30–13:00 | Reset rolling windows across gap; don't span gap |
| Main contract rollover | Filter by OI to identify main contract; discard illiquid contracts |
| Tick size 0.2 pts | Quantize returns to multiples of 0.2 |
| Point value IF/IH=300, IC/IM=200 | Normalize P&L by contract multiplier for comparison |

---

## 9. Relevant Literature on A-Share Futures Microstructure

- **Cont et al. (2014)**: Order flow inertia and OBI as predictors — applicable to A-share order book
- **Su et al. (2021)**: GOFI/log-GOFI features on CSI 500 stocks — directly relevant to IC/IM
- **光大证券 (Everbright Securities) HFT Factor Series**: A-share specific microstructure factors
- **中信建投 (CICC)**: Main contract selection and rollover factor research
