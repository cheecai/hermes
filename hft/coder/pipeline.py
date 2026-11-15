#!/usr/bin/env python3
"""
主处理流程：遍历所有日期数据，计算特征并输出到 parquet
"""
import pandas as pd
import numpy as np
from pathlib import Path
from features import (
    compute_obi,
    compute_spread,
    compute_midprice,
    compute_vwap,
    compute_micro_breadth,
    compute_volume_imbalance,
    compute_price_impact,
    compute_labels,
    compute_gofi,
    compute_log_gofi,
    compute_micro_price,
    compute_vwap_imbalance,
    compute_limit_proximity,
    compute_oi_features,
    compute_queue_proxy,
    compute_flip_signal,
    compute_reversal_signal,
    compute_price_accel,
    compute_spread_std,
    compute_rv,
    compute_t_vwap,
    compute_log_price_momentum,
    compute_log_volume_momentum,
)

DATA_DIR = Path("/share/data")
OUTPUT_DIR = Path("/home/claw/hermes/hft/coder/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Filter: only Chinese futures IF / IH / IC / IM
FUTURE_PREFIXES = ("IF", "IH", "IC", "IM")


def get_all_dates() -> list[str]:
    """获取所有有数据的日期目录（按日期字符串排序）"""
    dates = []
    for d in DATA_DIR.iterdir():
        if d.is_dir() and d.name.isdigit() and len(d.name) == 8:
            dates.append(d.name)
    return sorted(dates)


def compute_deltas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute per-tick deltas for volume and turnover.
    Must be called on raw tick data BEFORE resampling.
    """
    df = df.copy()
    group_cols = ["symbol"]
    if "trading_day" in df.columns:
        group_cols = ["symbol", "trading_day"]
    elif "date" in df.columns:
        group_cols = ["symbol", "date"]
    df["cur_qty"] = df.groupby(group_cols)["volume"].diff().fillna(df["volume"])
    df["cur_amt"] = df.groupby(group_cols)["turnover"].diff().fillna(df["turnover"])
    return df


def resample_to_window(df: pd.DataFrame, freq: str = "1s") -> pd.DataFrame:
    """
    Resample tick data to fixed time windows.
    freq: '1s', '10s', '1min'
    Aggregation rules: price cols -> last, volume/turnover cols -> sum
    """
    df = df.copy()
    df["ts"] = pd.to_datetime(df["recv_ts"], unit="ns")
    df = df.set_index("ts")

    # delta cols must be summed (not cumulative volume/turnover)
    delta_sum_cols = ["cur_qty", "cur_amt"]
    # cumulative cols: summed (to get window totals)
    cum_sum_cols = ["volume", "turnover"]
    # price cols: last value
    price_cols = ["open", "high", "low", "close", "last_prc", "settle",
                  "bid1_prc", "bid2_prc", "bid3_prc", "bid4_prc", "bid5_prc",
                  "ask1_prc", "ask2_prc", "ask3_prc", "ask4_prc", "ask5_prc"]
    price_cols = [c for c in price_cols if c in df.columns]
    # bid/ask qty: summed
    bid_qty_cols = [f"bid{i}_qty" for i in range(1, 6)]
    ask_qty_cols = [f"ask{i}_qty" for i in range(1, 6)]
    qty_sum_cols = [c for c in bid_qty_cols + ask_qty_cols if c in df.columns]

    agg_dict = {}
    for c in cum_sum_cols + delta_sum_cols:
        if c in df.columns:
            agg_dict[c] = "sum"
    for c in price_cols + qty_sum_cols:
        if c in df.columns:
            agg_dict[c] = "last"

    resampled = df.resample(freq).agg(agg_dict)
    resampled = resampled.dropna(how="all")

    # Filter out rows where ALL price columns are NaN
    # (these are 1s buckets with zero ticks for a symbol)
    price_cols_in_agg = [c for c in price_cols if c in resampled.columns]
    if price_cols_in_agg:
        resampled = resampled.dropna(subset=price_cols_in_agg, how="all")

    result = resampled.reset_index()
    if "ts" in result.columns:
        result["recv_ts"] = result["ts"].values.astype(np.int64)
        result = result.drop(columns=["ts"])

    return result


def compute_features_for_df(df: pd.DataFrame, window: int = 10) -> pd.DataFrame:
    """
    对单日 DataFrame 计算所有特征
    window: 滚动窗口大小（tick数）
    """
    feat = pd.DataFrame(index=df.index)

    feat["obi"] = compute_obi(df, window=window)
    feat["spread"] = compute_spread(df, window=window)
    feat["mid_price"] = compute_midprice(df, window=1)  # 中价直接用当前值
    feat["vwap"] = compute_vwap(df, window=window)
    feat["micro_breadth"] = compute_micro_breadth(df, window=window)
    feat["volume_imbalance"] = compute_volume_imbalance(df, window=window)
    feat["price_impact"] = compute_price_impact(df, window=window)

    # ---- Version 2.0 new features ----
    feat["gofi"] = compute_gofi(df, window=window)
    feat["log_gofi"] = compute_log_gofi(df, window=window)
    feat["micro_price"] = compute_micro_price(df, window=window)
    feat["vwap_imbalance"] = compute_vwap_imbalance(df, window=window)
    feat["price_accel"] = compute_price_accel(df, window=window)
    feat["spread_std"] = compute_spread_std(df, window=window)
    feat["rv"] = compute_rv(df, window=window)
    feat["reversal_prob"] = compute_reversal_signal(df, window=window)

    # ---- HK Hit Signal new features ----
    feat["t_vwap"] = compute_t_vwap(df, window=window)
    feat["log_price_momentum"] = compute_log_price_momentum(df, window=window)
    feat["log_volume_momentum"] = compute_log_volume_momentum(df, window=window)

    # DataFrame-returning features (merge column-wise)
    # Only compute limit_proximity if lu/ld columns exist
    if "lu" in df.columns and "ld" in df.columns:
        limit_feats = compute_limit_proximity(df)
        for col in limit_feats.columns:
            feat[col] = limit_feats[col]

    # Only compute OI features if oi/last_oi columns exist
    if "oi" in df.columns and "last_oi" in df.columns:
        oi_feats = compute_oi_features(df, window=window)
        for col in oi_feats.columns:
            feat[col] = oi_feats[col]

    queue_feats = compute_queue_proxy(df)
    for col in queue_feats.columns:
        feat[col] = queue_feats[col]

    flip_feats = compute_flip_signal(df, window=window)
    for col in flip_feats.columns:
        feat[col] = flip_feats[col]

    # 原始关键列也保留
    feat["last_prc"] = df["last_prc"]
    feat["volume"] = df["volume"]
    feat["turnover"] = df["turnover"]
    feat["recv_ts"] = df["recv_ts"]

    return feat


def process_date(date_str: str, freq: str = "1s", window: int = 10) -> pd.DataFrame:
    """
    处理单个日期：加载 -> 过滤期货 -> 聚合 -> 特征计算 -> 标签计算
    """
    fpath = DATA_DIR / date_str / "api_depth_new_20110.parquet"
    if not fpath.exists():
        print(f"[跳过] 文件不存在: {fpath}")
        return pd.DataFrame()

    df = pd.read_parquet(fpath)

    # Filter: only IF/IH/IC/IM futures
    mask = df["symbol"].str.startswith(FUTURE_PREFIXES, na=False)
    df = df[mask]
    print(f"  Raw ticks (IF/IH/IC/IM): {len(df):,}")

    if df.empty:
        return pd.DataFrame()

    # Compute volume/turnover deltas BEFORE resampling
    df = compute_deltas(df)

    # Resample to fixed time windows
    df_agg = resample_to_window(df, freq=freq)
    print(f"  聚合后行数 ({freq}): {len(df_agg):,}")

    # 计算特征
    feats = compute_features_for_df(df_agg, window=window)
    feats["date"] = date_str

    # 计算标签
    labels = compute_labels(df_agg, fee_rate=0.0003, T3=3, T6=6)
    # merge label dict columns into feats
    feats["label_dir_T"] = labels["label_dir_T"].values
    feats["label_survival_T"] = labels["label_survival_T"].values
    feats["return_T"] = labels["return_T"].values

    return feats


def run(freq: str = "1s", window: int = 10, max_dates: int = None):
    """
    主流程
    freq: 聚合频率 ('1s', '10s', '1min', 'multi')
    window: 滚动窗口大小
    max_dates: 最多处理多少天（None表示全部）
    """
    dates = get_all_dates()
    if max_dates:
        dates = dates[:max_dates]

    print(f"待处理日期数: {len(dates)}")
    print(f"聚合频率: {freq}, 滚动窗口: {window}")

    # Determine which frequencies to process
    if freq == "multi":
        freq_list = ["1s", "10s", "1min"]
    else:
        freq_list = [freq]

    all_feats_by_freq = {f: [] for f in freq_list}

    for i, d in enumerate(dates):
        print(f"[{i+1}/{len(dates)}] 处理 {d} ...")
        try:
            feat = process_date(d, freq=freq_list[0], window=window)
            if not feat.empty:
                if freq == "multi":
                    # For multi, we reprocess each date for each frequency
                    for f in freq_list:
                        feat_f = process_date(d, freq=f, window=window)
                        if not feat_f.empty:
                            all_feats_by_freq[f].append(feat_f)
                else:
                    all_feats_by_freq[freq_list[0]].append(feat)
        except Exception as e:
            print(f"  错误: {e}")

    # Write output per frequency
    for f, feats_list in all_feats_by_freq.items():
        if feats_list:
            result = pd.concat(feats_list, ignore_index=True)
            out_path = OUTPUT_DIR / f"features_{f}.parquet"
            result.to_parquet(out_path, index=False)
            print(f"\n输出已保存: {out_path}")
            print(f"总行数: {len(result):,}")
            print(f"列名: {result.columns.tolist()}")
        else:
            print(f"\n[{f}] 没有有效数据输出")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="HFT 特征计算流程")
    parser.add_argument("--freq", default="1s", choices=["1s", "10s", "1min", "multi"],
                        help="时间窗口聚合频率 ('multi' 输出 1s/10s/1min 三个文件)")
    parser.add_argument("--window", type=int, default=10,
                        help="滚动窗口大小（tick数）")
    parser.add_argument("--max_dates", type=int, default=None,
                        help="最多处理天数")

    args = parser.parse_args()
    run(freq=args.freq, window=args.window, max_dates=args.max_dates)
