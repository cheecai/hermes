#!/usr/bin/env python3
"""
探索数据：读取几天样本，了解数据格式、统计特征、涨跌停情况
"""
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path("/share/data")

# 至少3天数据
DATES = ["20240129", "20240130", "20240131"]


def load_day(date_str: str) -> pd.DataFrame:
    """加载单日数据"""
    fpath = DATA_DIR / date_str / "api_depth_new_20110.parquet"
    df = pd.read_parquet(fpath)
    return df


def explore():
    for date_str in DATES:
        print(f"\n{'='*60}")
        print(f"日期: {date_str}")
        print('='*60)

        df = load_day(date_str)

        # 基本信息
        print(f"\n--- 形状: {df.shape} (行数, 列数)")
        print(f"\n--- 列名:\n{df.columns.tolist()}")
        print(f"\n--- 数据类型:\n{df.dtypes}")

        # 样本行
        print(f"\n--- 前5行样本:")
        print(df.head())

        # recv_ts 时间范围和精度
        ts_col = df["recv_ts"]
        print(f"\n--- recv_ts 统计:")
        print(f"  最小值: {ts_col.min()}")
        print(f"  最大值: {ts_col.max()}")
        print(f"  范围(纳秒): {ts_col.max() - ts_col.min():,}")
        print(f"  范围(秒): {(ts_col.max() - ts_col.min()) / 1e9:.2f}")
        print(f"  是否单调递增: {ts_col.is_monotonic_increasing}")

        # 每天tick数量
        print(f"\n--- 当日 tick 行数: {len(df):,}")

        # bid/ask 价格分布
        bid_cols = [f"bid{i}_prc" for i in range(1, 6)]
        ask_cols = [f"ask{i}_prc" for i in range(1, 6)]
        print(f"\n--- Bid 价格 (bid1_prc) 统计:")
        print(df["bid1_prc"].describe())
        print(f"\n--- Ask 价格 (ask1_prc) 统计:")
        print(df["ask1_prc"].describe())

        # 涨跌停检测
        lu = df["lu"]   # 涨停价
        ld = df["ld"]   # 跌停价
        last = df["last_prc"]

        limit_up_hit = (last >= lu) | (df["bid1_prc"] >= lu)
        limit_down_hit = (last <= ld) | (df["ask1_prc"] <= ld)

        print(f"\n--- 涨跌停样本检测:")
        print(f"  触及涨停的 tick 数: {limit_up_hit.sum()}")
        print(f"  触及跌停的 tick 数: {limit_down_hit.sum()}")

        # 基本统计 describe
        print(f"\n--- last_prc 统计:")
        print(df["last_prc"].describe())
        print(f"\n--- volume 统计:")
        print(df["volume"].describe())
        print(f"\n--- turnover 统计:")
        print(df["turnover"].describe())


if __name__ == "__main__":
    explore()
