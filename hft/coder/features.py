#!/usr/bin/env python3
"""
特征计算函数库
每个函数接受 DataFrame 和窗口参数，返回 Series
"""
# Version: 2.0 — 2026-05-15 — GOFI, log-GOFI, micro-price, limit-proximity, OI-derived, queue-proxy, T+0-flip, reversal signals added

import pandas as pd
import numpy as np
import struct
from typing import Union


def compute_obi(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    订单簿失衡 (Order Book Imbalance)
    OBI = (sum(bid_qty) - sum(ask_qty)) / (sum(bid_qty) + sum(ask_qty))
    正值表示买方压力，负值表示卖方压力
    """
    # bid/ask 各5档
    bid_qty_cols = [f"bid{i}_qty" for i in range(1, 6)]
    ask_qty_cols = [f"ask{i}_qty" for i in range(1, 6)]

    bid_total = df[bid_qty_cols].sum(axis=1)
    ask_total = df[ask_qty_cols].sum(axis=1)

    obi = (bid_total - ask_total) / (bid_total + ask_total + 1e-9)

    # 滚动窗口聚合（取均值）
    if window > 1:
        obi = obi.rolling(window=window, min_periods=1).mean()

    return obi.rename("obi")


def compute_spread(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    买卖价差 (Bid-Ask Spread)
    spread = ask1_prc - bid1_prc
    也可以用相对价差: spread / mid_price
    """
    spread = df["ask1_prc"] - df["bid1_prc"]

    if window > 1:
        spread = spread.rolling(window=window, min_periods=1).mean()

    return spread.rename("spread")


def compute_midprice(df: pd.DataFrame, window: int = 1) -> pd.Series:
    """
    中价 (Mid Price)
    mid = (bid1_prc + ask1_prc) / 2
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0

    if window > 1:
        mid = mid.rolling(window=window, min_periods=1).mean()

    return mid.rename("mid_price")


def compute_vwap(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    Volume Weighted Average Price (VWAP)
    VWAP = sum(price * cur_qty) / sum(cur_qty)
    Uses cur_amt / cur_qty to avoid cumulative-volume bias.
    Requires df to contain cur_amt and cur_qty columns
    (computed by pipeline before calling this function).
    """
    vwap = df["cur_amt"] / (df["cur_qty"] + 1e-9)

    if window > 1:
        vwap = vwap.rolling(window=window, min_periods=1).mean()

    return vwap.rename("vwap")


def compute_micro_breadth(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    盘口宽度变化 (Micro Breadth)
    盘口宽度 = ask1_prc - bid1_prc（与 spread 类似）
    这里衡量宽度变化的趋势
    """
    breadth = df["ask1_prc"] - df["bid1_prc"]

    if window > 1:
        breadth_change = breadth.diff().rolling(window=window, min_periods=1).sum()
    else:
        breadth_change = breadth.diff()

    return breadth_change.rename("micro_breadth")


def compute_volume_imbalance(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    Volume Imbalance (VI)
    VI = (up_volume - down_volume) / (up_volume + down_volume)
    Uses volume_delta (per-tick incremental volume) to infer trade direction:
    - price goes up => buy-initiated tick => add to up_vol
    - price goes down => sell-initiated tick => add to down_vol
    Requires df to contain volume_delta column (computed by pipeline).
    """
    price_delta = df["last_prc"].diff()
    up_mask = price_delta > 0
    down_mask = price_delta < 0

    # Use cur_qty (not cumulative volume)
    up_vol = np.where(up_mask, df["cur_qty"], 0.0)
    down_vol = np.where(down_mask, df["cur_qty"], 0.0)

    up_vol_sum = pd.Series(up_vol, index=df.index).rolling(window=window, min_periods=1).sum()
    down_vol_sum = pd.Series(down_vol, index=df.index).rolling(window=window, min_periods=1).sum()

    vi = (up_vol_sum - down_vol_sum) / (up_vol_sum + down_vol_sum + 1e-9)

    return vi.rename("volume_imbalance")


def compute_price_impact(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    价格冲击估算 (Price Impact)
    估算单位成交量对价格的冲击
    简化版: impact = spread / (bid_qty + ask_qty)
    或者用 delta(mid_price) / volume
    """
    bid_qty_cols = [f"bid{i}_qty" for i in range(1, 6)]
    ask_qty_cols = [f"ask{i}_qty" for i in range(1, 6)]

    total_qty = df[bid_qty_cols].sum(axis=1) + df[ask_qty_cols].sum(axis=1)
    spread = df["ask1_prc"] - df["bid1_prc"]

    impact = spread / (total_qty + 1e-9)

    if window > 1:
        impact = impact.rolling(window=window, min_periods=1).mean()

    return impact.rename("price_impact")


def compute_labels(df: pd.DataFrame, horizon: int = 5) -> pd.DataFrame:
    """
    计算未来收益标签（多空方向 + 强度）
    horizon: 前向窗口大小（tick数）
    Returns DataFrame with columns:
        label_dir:  1 = long, -1 = short, 0 = flat
        label_ret:  未来 horizon 期的收益率（相对）
        label_rank: 收益率分箱（0-4，4=最强多）
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    ret = mid.pct_change(horizon).fillna(0.0)

    label_dir = pd.Series(0, index=df.index)
    label_dir[ret > 0.0005] = 1
    label_dir[ret < -0.0005] = -1

    label_rank = pd.cut(
        ret,
        bins=[-np.inf, -0.001, -0.0002, 0.0002, 0.001, np.inf],
        labels=[0, 1, 2, 3, 4],
    ).astype(float).fillna(2).astype(int)

    return pd.DataFrame(
        {"label_dir": label_dir.values, "label_ret": ret.values, "label_rank": label_rank.values},
        index=df.index,
    )


def compute_labels(
    df: pd.DataFrame,
    fee_rate: float = 0.0003,
    T3: int = 3,
    T6: int = 6,
) -> dict:
    """
    Compute fee-adjusted labels for HFT signal training.

    Args:
        df: DataFrame with columns: last_prc, ask1_prc, bid1_prc
        fee_rate: round-trip fee rate (default 3e-4 = 0.03%)
        T3: forward window in seconds for 3s labels (default 3)
        T6: forward window in seconds for 6s labels (default 6)

    Returns:
        dict with keys:
            return_T: fee-adjusted mid-price return over T6 forward window
            label_dir_T: 3-class directional label (0=short, 1=neutral, 2=long)
            label_survival_T: binary survival label (1=still in profit at T3/T6)
            label_pnl_T: continuous fee-adjusted PnL at T3 and T6
    """
    mid = (df["ask1_prc"] + df["bid1_prc"]) / 2.0
    last_prc = df["last_prc"]

    # half-spread (one-way fee)
    half_spread = (df["ask1_prc"] - df["bid1_prc"]) / 2.0
    half_spread_pct = half_spread / (mid + 1e-9)
    one_way_fee = fee_rate  # e.g. 3e-4
    total_cost = half_spread_pct + one_way_fee  # round-trip cost in fraction

    # Forward returns (mid price at t+T6 - mid price at t) / mid price at t
    ret_t3 = mid.shift(-T3) / (mid + 1e-9) - 1.0
    ret_t6 = mid.shift(-T6) / (mid + 1e-9) - 1.0

    # Fee-adjusted returns
    ret_t3_adj = ret_t3 - total_cost
    ret_t6_adj = ret_t6 - total_cost

    # 3-class directional label for T6 horizon
    # 0 = short (ret < -total_cost)
    # 1 = neutral (-total_cost <= ret <= total_cost)
    # 2 = long (ret > total_cost)
    label_dir = pd.Series(1, index=df.index)  # neutral default
    label_dir[ret_t6_adj > total_cost] = 2     # long
    label_dir[ret_t6_adj < -total_cost] = 0    # short

    # Binary survival: 1 if fee-adjusted return still positive (still in profit)
    # For long position at T3
    survival_t3 = (ret_t3_adj > 0).astype(int)
    # For long position at T6
    survival_t6 = (ret_t6_adj > 0).astype(int)

    # label_survival_T = survival_t3 AND survival_t6 (still profitable at both horizons)
    label_survival = (survival_t3 & survival_t6).astype(int)

    # Continuous PnL (fee-adjusted)
    # PnL for a long position held from t to t+T3 and t+T6
    pnl_t3 = ret_t3_adj
    pnl_t6 = ret_t6_adj
    # Combine as a 2-column DataFrame encoded as single series (multiply for clarity)
    label_pnl = pd.DataFrame({"pnl_3s": pnl_t3, "pnl_6s": pnl_t6}, index=df.index)

    return {
        "return_T": ret_t6_adj.rename("return_T"),
        "label_dir_T": label_dir.rename("label_dir_T"),
        "label_survival_T": label_survival.rename("label_survival_T"),
        "label_pnl_T": label_pnl,
    }


# =============================================================================
# Version 2.0 — New Feature Functions (2026-05-15)
# =============================================================================

def compute_gofi(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    GOFI = Σ (ΔB_n - ΔA_n)
    ΔB_n = bid_qty_n × (bid_prc_n - bid_prc_{n-1}) + (bid_qty_n - bid_qty_{n-1}) × bid_prc_n
    Simplified: ΔB_n = bid_qty_n × Δbid_prc + bid_prc_n × Δbid_qty
    Same for ΔA_n with ask sides.
    Returns GOFI (raw, not log).
    """
    bid_qty = df["bid1_qty"]
    ask_qty = df["ask1_qty"]
    bid_prc = df["bid1_prc"]
    ask_prc = df["ask1_prc"]

    # Price deltas
    delta_bid_prc = bid_prc.diff()
    delta_ask_prc = ask_prc.diff()

    # Quantity deltas
    delta_bid_qty = bid_qty.diff()
    delta_ask_qty = ask_qty.diff()

    # GOFI components (simplified formula)
    delta_B = bid_qty * delta_bid_prc + bid_prc * delta_bid_qty
    delta_A = ask_qty * delta_ask_prc + ask_prc * delta_ask_qty

    gofi = (delta_B - delta_A).rolling(window=window, min_periods=1).sum()

    return gofi.rename("gofi")


def compute_log_gofi(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    log-GOFI: sign(GOFI) × log(|GOFI| + 1)
    """
    gofi = compute_gofi(df, window=window)
    sign = np.sign(gofi)
    log_val = np.log(np.abs(gofi) + 1)
    return (sign * log_val).rename("log_gofi")


def compute_micro_price(df: pd.DataFrame, window: int = 1) -> pd.Series:
    """
    micro_price = (bid1_qty × ask1_prc + ask1_qty × bid1_prc) / (bid1_qty + ask1_qty)
    Weights the mid by queue depth on each side.
    """
    bid1_qty = df["bid1_qty"]
    ask1_qty = df["ask1_qty"]
    bid1_prc = df["bid1_prc"]
    ask1_prc = df["ask1_prc"]

    micro_price = (bid1_qty * ask1_prc + ask1_qty * bid1_prc) / (bid1_qty + ask1_qty + 1e-9)

    if window > 1:
        micro_price = micro_price.rolling(window=window, min_periods=1).mean()

    return micro_price.rename("micro_price")


def compute_vwap_imbalance(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    (vwap - mid) / spread — signed deviation of VWAP from mid
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    vwap = df["cur_amt"] / (df["cur_qty"] + 1e-9)
    spread = df["ask1_prc"] - df["bid1_prc"]

    vwap_imbalance = (vwap - mid) / (spread + 1e-9)

    if window > 1:
        vwap_imbalance = vwap_imbalance.rolling(window=window, min_periods=1).mean()

    return vwap_imbalance.rename("vwap_imbalance")


def compute_limit_proximity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Returns DataFrame with columns:
    - limit_approach_up: (lu - mid) / lu — distance to upper limit as fraction (0=mid at limit)
    - limit_approach_dn: (mid - ld) / ld — distance to lower limit as fraction
    - limit_speed_up: diff(limit_approach_up) — approaching upper limit speed
    - limit_speed_dn: diff(limit_approach_dn) — approaching lower limit speed
    Requires lu (upper limit), ld (lower limit), mid in df.
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    lu = df["lu"]  # upper limit
    ld = df["ld"]  # lower limit

    limit_approach_up = (lu - mid) / (lu + 1e-9)
    limit_approach_dn = (mid - ld) / (ld + 1e-9)

    limit_speed_up = limit_approach_up.diff()
    limit_speed_dn = limit_approach_dn.diff()

    return pd.DataFrame({
        "limit_approach_up": limit_approach_up,
        "limit_approach_dn": limit_approach_dn,
        "limit_speed_up": limit_speed_up,
        "limit_speed_dn": limit_speed_dn,
    }, index=df.index)


def compute_oi_features(df: pd.DataFrame, window: int = 60) -> pd.DataFrame:
    """
    Returns DataFrame with columns:
    - oi_accel: diff(oi_velocity) — acceleration of OI change
    - oi_net_direction: sign(oi_change) — +1 / -1 / 0
    - oi_large_change: (oi_change_pct > 5%) binary flag
    - oi_to_volume_ratio: oi / (volume_delta + 1e-9)
    Requires oi, last_oi, volume_delta in df.
    """
    oi = df["oi"]
    last_oi = df["last_oi"]
    volume_delta = df["volume_delta"]

    oi_change = oi - last_oi
    oi_velocity = oi_change.rolling(window=window, min_periods=1).mean()
    oi_accel = oi_velocity.diff()

    oi_net_direction = np.sign(oi_change)

    oi_change_pct = (oi_change / (last_oi + 1e-9)).abs()
    oi_large_change = (oi_change_pct > 0.05).astype(int)

    oi_to_volume_ratio = oi / (df["cur_qty"].abs() + 1e-9)

    return pd.DataFrame({
        "oi_accel": oi_accel,
        "oi_net_direction": oi_net_direction,
        "oi_large_change": oi_large_change,
        "oi_to_volume_ratio": oi_to_volume_ratio,
    }, index=df.index)


def compute_queue_proxy(df: pd.DataFrame) -> pd.DataFrame:
    """
    Returns DataFrame with columns:
    - queue_depth_ratio_bid: bid1_qty / (bid1_qty + bid2_qty + bid3_qty) — how much of top-3 queue is at best bid
    - queue_depth_ratio_ask: ask1_qty / (ask1_qty + ask2_qty + ask3_qty)
    - queue_imbalance: (queue_depth_ratio_bid - queue_depth_ratio_ask) / (queue_depth_ratio_bid + queue_depth_ratio_ask + 1e-9)
    """
    bid1_qty = df["bid1_qty"]
    bid2_qty = df["bid2_qty"]
    bid3_qty = df["bid3_qty"]
    ask1_qty = df["ask1_qty"]
    ask2_qty = df["ask2_qty"]
    ask3_qty = df["ask3_qty"]

    bid_top3 = bid1_qty + bid2_qty + bid3_qty
    ask_top3 = ask1_qty + ask2_qty + ask3_qty

    queue_depth_ratio_bid = bid1_qty / (bid_top3 + 1e-9)
    queue_depth_ratio_ask = ask1_qty / (ask_top3 + 1e-9)

    queue_imbalance = (queue_depth_ratio_bid - queue_depth_ratio_ask) / (
        queue_depth_ratio_bid + queue_depth_ratio_ask + 1e-9
    )

    return pd.DataFrame({
        "queue_depth_ratio_bid": queue_depth_ratio_bid,
        "queue_depth_ratio_ask": queue_depth_ratio_ask,
        "queue_imbalance": queue_imbalance,
    }, index=df.index)


def compute_flip_signal(df: pd.DataFrame, window: int = 60) -> pd.DataFrame:
    """
    Returns DataFrame with columns:
    - flip_score: count of sign changes in return over window / window — flip frequency
    - flip_velocity: diff(flip_score) — acceleration of flipping
    - flip_sustained: fraction of window where |return| > fee threshold without reverting
    Requires return column (mid price return).
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    ret = mid.pct_change().fillna(0.0)

    # Sign of return
    sign_ret = np.sign(ret)

    # Sign changes: 1 where sign flips from previous
    sign_change = (sign_ret != sign_ret.shift(1)).astype(int)

    # Flip score: rolling fraction of sign changes
    flip_score = sign_change.rolling(window=window, min_periods=1).sum() / window

    # Flip velocity
    flip_velocity = flip_score.diff()

    # Fee threshold (simplified: 3e-4 round-trip = 1.5e-4 one-way)
    fee_threshold = 0.00015
    sustained_mask = ret.abs() > fee_threshold

    # Sustained: return doesn't immediately revert (|ret| stays above threshold for a streak)
    # Simplified: fraction of window where |return| > threshold
    flip_sustained = sustained_mask.rolling(window=window, min_periods=1).mean()

    return pd.DataFrame({
        "flip_score": flip_score,
        "flip_velocity": flip_velocity,
        "flip_sustained": flip_sustained,
    }, index=df.index)


def compute_reversal_signal(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    reversal_prob = P(price reverts | OBI predicted wrong direction)
    Simplified: when obi and price move in opposite directions → reversal opportunity
    obi_error = sign(Δmid) != sign(obi) — OBI prediction error
    reversal_prob = rolling_mean(obi_error ∧ |Δmid| > threshold) / rolling_mean(obi_error)
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    delta_mid = mid.diff()

    # Compute OBI
    bid_qty_cols = [f"bid{i}_qty" for i in range(1, 6)]
    ask_qty_cols = [f"ask{i}_qty" for i in range(1, 6)]
    bid_total = df[bid_qty_cols].sum(axis=1)
    ask_total = df[ask_qty_cols].sum(axis=1)
    obi = (bid_total - ask_total) / (bid_total + ask_total + 1e-9)

    # OBI prediction error: sign of OBI doesn't match sign of price move
    obi_error = (np.sign(delta_mid) != np.sign(obi)).astype(int)

    # Threshold for meaningful move
    threshold = 0.0001  # 1 tick
    large_move = (np.abs(delta_mid) > threshold).astype(int)

    # Reversal opportunity: OBI error AND large move
    reversal_opp = obi_error & large_move

    # Reversal probability
    reversal_prob = reversal_opp.rolling(window=window, min_periods=1).mean() / (
        obi_error.rolling(window=window, min_periods=1).mean() + 1e-9
    )

    return reversal_prob.rename("reversal_prob")


def compute_price_accel(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    diff(diff(mid_price)) — second derivative of price
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    price_accel = mid.diff().diff()

    if window > 1:
        price_accel = price_accel.rolling(window=window, min_periods=1).mean()

    return price_accel.rename("price_accel")


def compute_spread_std(df: pd.DataFrame, window: int = 60) -> pd.Series:
    """
    rolling std of spread over window
    """
    spread = df["ask1_prc"] - df["bid1_prc"]
    spread_std = spread.rolling(window=window, min_periods=1).std()

    return spread_std.rename("spread_std")


def compute_rv(df: pd.DataFrame, window: int = 60) -> pd.Series:
    """
    realized volatility = sqrt(sum(return^2) over window)
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    ret = mid.pct_change().fillna(0.0)

    rv = np.sqrt((ret ** 2).rolling(window=window, min_periods=1).sum())

    return rv.rename("rv")


# =============================================================================
# HK Hit Signal — FastLog + Log-Ratio Features + t_vwap
# =============================================================================

class FastLog:
    LN2 = 0.6931471805599453
    TWO_POW_52 = 4503599627370496.0
    ONE_MINUS_EPS = 0.9999
    ONE_PLUS_EPS = 1.0001

    @staticmethod
    def fast_log_poly(z):
        c4 = 0.119524; c3 = 0.334067; c2 = -0.498699; c1 = 0.999993
        p = c4 * z + c3; p = p * z + c2; p = p * z + c1
        return p * z

    @staticmethod
    def fast_log(x):
        if isinstance(x, pd.Series):
            return x.apply(FastLog.fast_log)
        if x <= 0.0:
            return -float('inf')
        packed = struct.pack('d', x)
        u = struct.unpack('Q', packed)[0]
        exponent = (u >> 52) & 0x7FF - 1023
        if x > FastLog.ONE_MINUS_EPS and x < FastLog.ONE_PLUS_EPS:
            if u == 0x3FF0000000000000:
                return 0.0
            y = x - 1.0
            return y * (1.0 - y * (0.5 - y * (0.333333 - 0.25 * y)))
        mantissa_bits = u & 0xFFFFFFFFFFFFF
        mantissa = 1.0 + mantissa_bits / FastLog.TWO_POW_52
        return FastLog.fast_log_poly(mantissa - 1.0) + exponent * FastLog.LN2


def compute_t_vwap(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    Volume-tiered VWAP: compute the price at which cumulative volume
    reaches targetvol (default 3 contracts).
    For each row, find the weighted average price of trades up to targetvol.
    This requires bid/ask volume columns. Uses cur_qty if available.
    Falls back to: vwap = cur_amt / (cur_qty + 1e-9) if unavailable.
    """
    # Simplified: use cur_amt / cur_qty as approximation
    # HK version:逐档累加直到成交量达到targetvol
    # Our data: use rolling window of cur_amt/cur_qty
    t_vwap = df["cur_amt"] / (df["cur_qty"] + 1e-9) if "cur_qty" in df.columns else df["cur_amt"] / (df["cur_qty"] + 1e-9)
    if window > 1:
        t_vwap = t_vwap.rolling(window=window, min_periods=1).mean()
    return t_vwap.rename("t_vwap")


def compute_log_price_momentum(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    Log ratio of price momentum — HK-style T_V10 equivalent.
    """
    mid = (df["bid1_prc"] + df["ask1_prc"]) / 2.0
    mom = mid.pct_change(1)
    mom_ma = mom.rolling(window=window, min_periods=1).mean()
    ratio = mom_ma / (mom_ma.shift(1) + 1e-9)
    # Clip ratio to avoid overflow/underflow and handle negative/zero values
    ratio = ratio.clip(-1e6, 1e6)
    log_mom = ratio.apply(lambda x: FastLog.fast_log(x) * 0.5 if x > 1e-9 else 0.0)
    log_mom = log_mom.replace([np.inf, -np.inf], 0.0)
    return log_mom.fillna(0).rename("log_price_momentum")


def compute_log_volume_momentum(df: pd.DataFrame, window: int = 10) -> pd.Series:
    """
    Log ratio of volume — HK-style T_V09 equivalent using cur_qty.
    """
    vol = df["cur_qty"] if "cur_qty" in df.columns else df["cur_qty"]
    vol_ma = vol.rolling(window=window, min_periods=1).mean()
    ratio = vol_ma / (vol_ma.shift(1) + 1e-9)
    ratio = ratio.clip(-1e6, 1e6)
    log_vol = ratio.apply(lambda x: FastLog.fast_log(x) * 0.5 if x > 1e-9 else 0.0)
    log_vol = log_vol.replace([np.inf, -np.inf], 0.0)
    return log_vol.fillna(0).rename("log_volume_momentum")
