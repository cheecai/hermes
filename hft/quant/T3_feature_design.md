# T3: Feature Engineering Design

## Data Overview

- **Data Source**: `/share/data/` — A-share futures & options market depth
- **Main File**: `api_depth_new_20110.parquet` — high-frequency order book update stream
- **Snapshot File**: `api_depth_snap.parquet` — daily snapshot (1 row summary)
- **Data Granularity**: Tick-level (variable inter-arrival ~50–500ms for active contracts)
- **Contracts**: IF (CSI 300), IH (SSE 50), IC (CSI 500), IM (CSI 1000) futures; IO/HO/MO index options; TF/TS/TL government bond futures
- **Focus**: Main contracts only (highest open interest per underlying per session)
- **Sample (20240102)**: ~6.7M rows/day across all contracts

---

## 原始字段清单

### 1. 订单簿字段 (Market Depth / Order Book)

| 字段 | 类型 | 说明 |
|------|------|------|
| `bid1_prc ~ bid5_prc` | float64 | 买1~买5 档位价格 |
| `bid1_qty ~ bid5_qty` | int32 | 买1~买5 档位数量 |
| `ask1_prc ~ ask5_prc` | float64 | 卖1~卖5 档位价格 |
| `ask1_qty ~ ask5_qty` | int32 | 卖1~卖5 档位数量 |

### 2. 成交字段 (Trade)

| 字段 | 类型 | 说明 |
|------|------|------|
| `last_prc` | float64 | 最新成交价 |
| `volume` | int32 | 累计成交量 (日内) |
| `turnover` | float64 | 累计成交额 (日内) |

### 3. 持仓字段 (Position)

| 字段 | 类型 | 说明 |
|------|------|------|
| `oi` | float64 | Open Interest，持仓量 |
| `last_oi` | float64 | 前一日持仓量 |

### 4. 结算字段 (Settlement)

| 字段 | 类型 | 说明 |
|------|------|------|
| `settle` | float64 | 结算价 |
| `last_settle` | float64 | 前一日结算价 |
| `last_close` | float64 | 前一日收盘价 |
| `lu` | float64 | 涨停价 |
| `ld` | float64 | 跌停价 |
| `cur_delta` | float64 | 当前时刻 Delta（仅期权合约有值，期货为0或空） |
| `last_delta` | float64 | 前一日 Delta（仅期权合约） |

### 5. K线字段 (OHLCV)

| 字段 | 类型 | 说明 |
|------|------|------|
| `open` | float64 | 日内开盘价 |
| `high` | float64 | 日内最高价 |
| `low` | float64 | 日内最低价 |
| `close` | float64 | 当前最新价 (= last_prc) |

### 6. 时间戳字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `recv_ts` | uint64 | 接收时间戳 (纳秒epoch) |
| `time` | string | 交易时段时间 `HH:MM:SS` |
| `ms` | int32 | 毫秒级时间戳 (实际固定=100) |
| `trading_day` | string | 交易日期 |
| `seq` | uint64 | 消息序号 (仅 new_20110) |
| `port` | uint16 | 数据源端口标识 |

### 7. 标识字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `symbol` | string | 合约代码 |
| `settle_group_id` | string | 结算组ID |
| `settle_id` | int32 | 结算ID |

---

## 特征分类体系

### 类别 A: 价格特征 (Price Features)

#### A1. 绝对价格

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `price_last` | `last_prc` 即时值 | - | tick | 最新成交价 |
| `price_mid` | `(bid1_prc + ask1_prc) / 2` | - | tick | 买卖盘中间价 |
| `price_spread_pct` | `(ask1_prc - bid1_prc) / mid_prc * 100` | - | tick | 相对价差(%) |
| `price_spread_abs` | `ask1_prc - bid1_prc` | - | tick | 绝对价差 |
| `price_imbalance` | `(bid1_qty - ask1_qty) / (bid1_qty + ask1_qty)` | - | tick | 订单簿多空力量对比 |

#### A2. 价格变动

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `return_1s` | `(last_prc - last_prc_t-1s) / last_prc_t-1s` | 1s | tick | 1秒收益率 |
| `return_10s` | `(last_prc - last_prc_t-10s) / last_prc_t-10s` | 10s | tick | 10秒收益率 |
| `return_1m` | `(last_prc - last_prc_t-1min) / last_prc_t-1min` | 1min | 1min | 1分钟收益率 |
| `return_ohlc` | `(close - open) / open` | 日内 | daily | K线收益率 |
| `price_momentum_10s` | `return_1s` 的 10 期移动平均 | 10s | tick | 10秒动量 |
| `price_momentum_1m` | `return_1s` 的 60 期移动平均 | 1min | tick | 1分钟动量 |
| `price_accel` | `return_1s - return_1s_t-1s` | 1s | tick | 价格加速度 |

#### A3. 价格分布统计

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `price_std_10s` | `last_prc` 的 10 期滚动标准差 | 10s | tick | 短期波动率 |
| `price_std_1m` | `last_prc` 的 60 期滚动标准差 | 1min | tick | 中期波动率 |
| `price_high` | `high` 当前值 | 日内 | tick | 日内最高 |
| `price_low` | `low` 当前值 | 日内 | tick | 日内最低 |
| `price_range_daily` | `(high - low) / low * 100` | 日内 | daily | 日内振幅(%) |
| `price_position` | `(last_prc - low) / (high - low)` | 日内 | tick | 价格在日内高低点位置 |

---

### 类别 B: 订单簿特征 (Order Book Features)

#### B1. 档位汇聚特征

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `book_pressure_buy` | `bid1_qty / (bid1_qty + ask1_qty)` | - | tick | 买方压力 |
| `book_pressure_sell` | `ask1_qty / (bid1_qty + ask1_qty)` | - | tick | 卖方压力 |
| `book_imbalance_3` | Σ(bid1~3_qty) - Σ(ask1~3_qty) / Σ(bid1~3 + ask1~3)_qty | - | tick | 3档订单簿多空失衡 |
| `book_imbalance_5` | Σ(bid1~5_qty) - Σ(ask1~5_qty) / Σ(bid1~5 + ask1~5)_qty | - | tick | 5档订单簿多空失衡 |
| `book_depth_buy` | Σ(bid1~5_qty) | - | tick | 买方总深度 |
| `book_depth_sell` | Σ(ask1~5_qty) | - | tick | 卖方总深度 |
| `book_depth_ratio` | `depth_buy / depth_sell` | - | tick | 多空深度比 |
| `book_wall_buy` | `bid5_prc` 相对 `mid_prc` 的偏离(%) | - | tick | 远端买方墙位置 |
| `book_wall_sell` | `ask5_prc` 相对 `mid_prc` 的偏离(%) | - | tick | 远端卖方墙位置 |

#### B2. 档位间隔特征

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `spread_tick1` | `ask1_prc - bid1_prc` | - | tick | 1档买卖价差 |
| `spread_tick2` | `ask2_prc - bid2_prc` | - | tick | 2档价差 |
| `spread_tick5` | `ask5_prc - bid5_prc` | - | tick | 5档价差 |
| `spread_step_1to2_buy` | `bid1_prc - bid2_prc` | - | tick | 买方1-2档间隔 |
| `spread_step_1to2_ask` | `ask2_prc - ask1_prc` | - | tick | 卖方1-2档间隔 |
| `spread_step_4to5_buy` | `bid4_prc - bid5_prc` | - | tick | 买方4-5档间隔 |
| `spread_step_4to5_ask` | `ask5_prc - ask4_prc` | - | tick | 卖方4-5档间隔 |

#### B3. 订单簿变化特征

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `delta_bid1_qty` | `bid1_qty - bid1_qty_t-1` | 100ms | tick | 买1档数量变化 |
| `delta_ask1_qty` | `ask1_qty - ask1_qty_t-1` | 100ms | tick | 卖1档数量变化 |
| `delta_book_pressure` | `book_pressure_buy - book_pressure_buy_t-1` | 100ms | tick | 买方压力变化率 |
| `delta_mid_price` | `mid_prc - mid_prc_t-1` | 100ms | tick | 中价变化 |

#### B4. 订单簿斜率特征

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `book_slope_buy` | `(bid1_prc - bid5_prc) / 4` | - | tick | 买方斜率 (档位梯度) |
| `book_slope_sell` | `(ask5_prc - ask1_prc) / 4` | - | tick | 卖方斜率 |
| `book_curvature` | `slope_sell + slope_buy` | - | tick | 订单簿曲率 |

---

### 类别 C: 成交量特征 (Volume Features)

#### C1. 成交量计数

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `vol_delta` | `volume - volume_t-1` | 100ms | tick | 单笔成交量增量 |
| `vol_cum_1s` | Σ`vol_delta` | 1s | tick | 1秒累计成交量 |
| `vol_cum_10s` | Σ`vol_delta` | 10s | tick | 10秒累计成交量 |
| `vol_cum_1m` | Σ`vol_delta` | 1min | tick | 1分钟累计成交量 |
| `vol_ma_10s` | `vol_cum_1s` 的 10 期移动平均 | 10s | tick | 成交量10秒均线 |
| `vol_ma_1m` | `vol_cum_1s` 的 60 期移动平均 | 1min | tick | 成交量1分钟均线 |

#### C2. 成交额特征

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `turnover_delta` | `turnover - turnover_t-1` | 100ms | tick | 单笔成交额增量 |
| `turnover_cum_1s` | Σ`turnover_delta` | 1s | tick | 1秒累计成交额 |
| `vwap_1s` | `turnover_cum_1s / vol_cum_1s` | 1s | tick | 1秒成交量加权平均价 |
| `vwap_10s` | `turnover_cum_10s / vol_cum_10s` | 10s | tick | 10秒VWAP |
| `vwap_1m` | `turnover_cum_1m / vol_cum_1m` | 1min | tick | 1分钟VWAP |

#### C3. 成交量分布

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `vol_per_trade` | `vol_delta / max(1, trade_count)` | 100ms | tick | 均笔成交量 |
| `vol_std_10s` | `vol_delta` 的 10 期滚动标准差 | 10s | tick | 成交量波动率 |
| `vol_skew_10s` | `vol_delta` 的 10 期滚动偏度 | 10s | tick | 成交量偏度 |

---

### 类别 D: 持仓特征 (Open Interest Features)

#### D1. 持仓水平

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `oi_level` | `oi` 即时值 | - | tick | 当前持仓量 |
| `oi_change` | `oi - last_oi` | 日内 | tick | 相对前一日持仓变化 |
| `oi_change_pct` | `(oi - last_oi) / last_oi * 100` | 日内 | daily | 持仓变化率(%) |
| `oi_to_vol_ratio` | `oi / volume` | 日内 | daily | 持仓/成交量比 (持仓周期指标) |

#### D2. 持仓变动速率

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `oi_velocity_1m` | `oi` 的 1 分钟变化率 | 1min | tick | 持仓变化速率 |
| `oi_velocity_10m` | `oi` 的 10 分钟变化率 | 10min | tick | 持仓变化速率 |

---

### 类别 E: 波动率特征 (Volatility Features)

#### E1. 已实现波动率

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `rv_10s` | Σ`return_1s^2` 的平方根 | 10s | tick | 10秒已实现波动率 |
| `rv_1m` | Σ`return_1s^2` 的平方根 | 1min | tick | 1分钟已实现波动率 |
| `rv_5m` | Σ`return_1s^2` 的平方根 | 5min | tick | 5分钟已实现波动率 |
| `rv_10m` | Σ`return_1s^2` 的平方根 | 10min | tick | 10分钟已实现波动率 |
| `rv_1d` | Σ`return_1s^2` 的平方根 | 日内 | daily | 日内已实现波动率 |

#### E2. 波动率统计

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `vol_of_vol` | `rv_10s` 的 10 期滚动标准差 | 10s | tick | 波动率波动 |
| `vol_percentile_1m` | `rv_1m` 在过去 1 小时的分位数 | 1hour | tick | 波动率相对位置 |
| `vol_skew_1m` | `return_1s` 的 60 期滚动偏度 | 1min | tick | 收益分布偏度 |
| `vol_kurt_1m` | `return_1s` 的 60 期滚动峰度 | 1min | tick | 收益分布峰度 |

---

### 类别 G: 市场结构特征 (Market Structure)

#### G1. 涨跌停相关

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `dist_to_limit_up` | `(lu - last_prc) / lu * 100` | - | tick | 距涨停价距离(%) |
| `dist_to_limit_down` | `(last_prc - ld) / ld * 100` | - | tick | 距跌停价距离(%) |
| `limit_up_prob` | 布林带 / 波动率模型估算 | - | tick | 接近涨停概率 |
| `limit_down_prob` | 布林带 / 波动率模型估算 | - | tick | 接近跌停概率 |

#### G2. 时间特征

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `time_to_close` | 距离收盘的秒数 | - | tick | 剩余交易时间 |
| `is_open_auction` | `time` 是否在开盘集合竞价时段 | - | tick | 开盘竞价标识 |
| `is_close_auction` | `time` 是否在收盘集合竞价时段 | - | tick | 收盘竞价标识 |
| `is_lunch` | `time` 是否在午间休市时段 | - | tick | 午休标识 |

#### G3. 结算相关

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `settle_diff` | `last_prc - settle` | - | tick | 相对结算价偏差 |
| `settle_diff_pct` | `(last_prc - settle) / settle * 100` | - | tick | 结算价偏差(%) |
| `last_close_diff` | `last_prc - last_close` | - | tick | 相对昨收偏差 |
| `last_close_diff_pct` | `(last_prc - last_close) / last_close * 100` | - | tick | 昨收偏差(%) |

---

### 类别 H: A股期货专属特征 (A-Share Futures Specific)

#### H1. T+0 反转信号

| 特征名 | 公式 | 窗口 | 周期建议 | 实现状态 |
|--------|------|------|----------|----------|
| `flip_score_1m` | 统计买入→卖出或卖出→买入学列互换次数 / 总交易次数 | 1min | tick | NOT YET |
| `flip_velocity_1m` | `flip_score_1m` 相对前一分钟的变化率 | 1min | tick | NOT YET |
| `flip_avg_holding_ticks` | 每组开平仓的持续tick数的滚动均值 | 1min | tick | NOT YET |
| `flip_sustained_ratio` | 连续3次以上反向交易次数 / 总翻转次数 | 1min | tick | NOT YET |
| `flip_intra_liquidity` | 翻转期间的成交量 / 非翻转期间成交量 | 1min | tick | NOT YET |

**说明**: A股期货实行T+0日内回转交易制度，允许同一交易日内多次开平仓。该特征族捕捉交易者的短期翻转行为模式，高频翻转往往预示短期趋势反转或流动性需求。

#### H2. 涨跌停接近度特征

| 特征名 | 公式 | 窗口 | 周期建议 | 实现状态 |
|--------|------|------|----------|----------|
| `limit_proximity_up` | `(lu - last_prc) / lu * 100`，即 `dist_to_limit_up` | - | tick | implemented (同 G1) |
| `limit_proximity_down` | `(last_prc - ld) / ld * 100`，即 `dist_to_limit_down` | - | tick | implemented (同 G1) |
| `limit_approach_speed_1m` | `limit_proximity` 的1分钟变化率（负值表示快速逼近涨停/跌停） | 1min | tick | NOT YET |
| `limit_approach_accel` | `limit_approach_speed` 的1分钟加速度 | 1min | tick | NOT YET |
| `limit_imbalance_at_proximity` | 当 `limit_proximity < 2%` 时的 `book_imbalance_5` 值 | - | tick | NOT YET |
| `limit_volume_surge` | 涨跌幅超过8%后的成交量相对前期均值的倍数 | 1min | tick | NOT YET |
| `limit_locked_prob` | 基于波动率与距涨跌停距离估算的锁板概率 | 10min | tick | NOT YET |

**说明**: A股期货日涨跌幅限制为±10%（IF/IH/IC/IM各不同，IM/IC波动更大）。价格接近涨跌停时流动性急剧变化，特征用于捕捉极端市场状态下的价格发现与套利机会。

#### H3. 持仓量(OI)派生特征

| 特征名 | 公式 | 窗口 | 周期建议 | 实现状态 |
|--------|------|------|----------|----------|
| `oi_velocity_1m` | `oi` 的1分钟变化率 | 1min | tick | implemented |
| `oi_velocity_10m` | `oi` 的10分钟变化率 | 10min | tick | implemented |
| `oi_velocity_30m` | `oi` 的30分钟变化率 | 30min | tick | NOT YET |
| `oi_accel_1m` | `oi_velocity_1m` 的1分钟变化率（持仓加速度） | 1min | tick | NOT YET |
| `oi_to_volume_ratio_1m` | OI净变化量 / 1分钟内成交量 | 1min | tick | NOT YET |
| `oi_net_direction` | `sign(oi - last_oi)` 指示持仓增加(+1)或减少(-1) | 日内 | tick | NOT YET |
| `oi_large_change_flag` | OI单分钟变化超过历史5分钟均值2倍标准差时为1 | 5min | tick | NOT YET |
| `oi_mean_reversion_1m` | 持仓变化与价格变化的比值，用于判断套保压力 | 1min | tick | NOT YET |

**说明**: 持仓量变化反映市场参与者的净头寸方向。结合成交量可判断是主动开仓还是被动平仓，对短期价格变动有预测意义。

#### H4. Reversal信号（均值回复机会）

| 特征名 | 公式 | 窗口 | 周期建议 | 实现状态 |
|--------|------|------|----------|----------|
| `obi_error_1m` | `obi_signal_1m - actual_return_1m`，OBI预测值与实际收益的误差 | 1min | 1min | NOT YET |
| `obi_error_ma_5m` | `obi_error_1m` 的5期移动平均（平滑误差序列） | 5min | tick | NOT YET |
| `reversal_prob_1m` | 当 `obi_error_1m > 0` 且价格已连续N次向同一方向移动时的反转条件概率 | 1min | 1min | NOT YET |
| `reversal_strength_1m` | 布林带收口程度与 `obi_error` 的乘积，用于量化均值回复动能 | 1min | 1min | NOT YET |
| `reversal_breadth_1m` | 订单簿5档买卖盘深度比偏离均值程度，作为流动性储备信号 | 1min | tick | NOT YET |
| `contrarian_return_1m` | 基于 `obi_error` 符号反向开仓的预期收益估计 | 1min | 1min | NOT YET |

**说明**: 来自 Albers (2025) 论文"Order Flow Imbalance and Mean Reversion in High-Frequency Markets"。OBI在预测短期收益时存在系统性误差，该误差具有均值回复特性，为反向交易提供机会。当OBI预测与实际价格走势出现持续背离时，往往预示短期均值回复机会。

#### H5. 队列位置近似（Queue Position Proxy）

| 特征名 | 公式 | 窗口 | 周期建议 | 实现状态 |
|--------|------|------|----------|----------|
| `queue_ahead_bid1_ratio` | `bid1_qty / avg_bid1_qty_10s`，当前买一量相对历史均值的比例 | 10s | tick | NOT YET |
| `queue_ahead_ask1_ratio` | `ask1_qty / avg_ask1_qty_10s`，当前卖一量相对历史均值的比例 | 10s | tick | NOT YET |
| `queue_depth_ratio_3` | `(bid1_qty + bid2_qty) / (ask1_qty + ask2_qty)`，作为排队优势近似 | - | tick | NOT YET |
| `queue_fill_prob_1m` | 基于历史成交率估算的档位成交概率 | 1min | tick | NOT YET |
| `queue_imbalance_trend` | `queue_depth_ratio_3` 的10期趋势（正值表示买方排队优势扩大） | 10s | tick | NOT YET |
| `effective_queue_len_bid` | `Σ(bid_i_qty * i)` 档位加权深度，模拟队列长度 | - | tick | NOT YET |
| `effective_queue_len_ask` | `Σ(ask_i_qty * i)` 档位加权深度，模拟队列长度 | - | tick | NOT YET |

**说明**: A股期货市场无原生队列位置数据，档位深度比例可作为队列位置近似。当某一侧的档位数量相对历史均值异常增加时，可能表示大单在排队等待成交，对价格变动有预测意义。

---

### 类别 I: 流动性特征 (Liquidity Features)

#### H1. 市场深度与流动性比率

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `liquidity_bid_1s` | `Σ(bid1_qty * bid1_prc)` | - | tick | 买盘深度金额 |
| `liquidity_ask_1s` | `Σ(ask1_qty * ask1_prc)` | - | tick | 卖盘深度金额 |
| `liquidity_ratio` | `liquidity_bid_1s / liquidity_ask_1s` | - | tick | 多空流动性比 |
| `liq_adjusted_spread` | `(ask1_prc*bid1_qty - bid1_prc*ask1_qty) / (bid1_qty + ask1_qty) / mid_prc` | - | tick | 流动性调整价差 |

#### H2. Amihud 流动性

| 特征名 | 定义 | 窗口 | 周期建议 | 说明 |
|--------|------|------|----------|------|
| `amihud_1m` | `|return_1s| / turnover_delta_cum_1m` | 1min | tick | Amihud 非流动性指标 |
| `amihud_10m` | `|return_10s| / turnover_delta_cum_10m` | 10min | tick | Amihud 10分钟版本 |

---

## 数据质量处理方案

### 1. 缺失值处理

| 场景 | 处理策略 |
|------|----------|
| `symbol` 为空 | 删除该记录 (合约标识丢失无法使用) |
| `last_prc` 为 0 | 若 `volume > 0` 则用前值填充，否则标记为无效 |
| `bid*_prc` 或 `ask*_prc` 为 0 | 仅在对应档位 `qty = 0` 时合理，否则前值填充 |
| `bid*_qty` 或 `ask*_qty` 为 0 | 合理情况 (档位为空)，保留 |
| `volume` / `turnover` 初始为 0 | 合理 (开盘前无成交) |
| `oi` 为 NaN | 前值填充，或在 `oi_change` 计算中忽略 |

### 2. 异常值处理

| 场景 | 检测方法 | 处理策略 |
|------|----------|----------|
| `spread_tick1` > 10x 正常值 | 固定阈值或 `z-score > 10` | 标记为极端市场状态，从训练集剔除或单独建模 |
| `vol_delta` 突增 100x | 滚动 `z-score > 10` | 检查是否数据错误，是则剔除 |
| `last_prc` 超出 `[ld, lu]` | 硬约束检查 | 记录并用边界值替代 |
| `cur_delta` 超出 `[-1, 1]` | 硬约束检查 | 期权 Delta 理论范围，异常标记 |
| `book_imbalance` 超出 `[-1, 1]` | 硬约束检查 | 数值截断至 `[-1, 1]` |

### 3. 数据同步与对齐

- **时间戳对齐**: `recv_ts` (纳秒) 是最精确的时间基准，`time` + `ms` 可做可读性展示
- **消息去重**: 基于 `seq` 字段 (仅 `api_depth_new_20110` 有) 进行去重，`seq` 相同的记录只保留最后一条
- **交易日对齐**: 不同交易日的 `volume` 和 `turnover` 从 0 重新计数，需按 `trading_day` 分组处理
- **快照 vs 流数据**: `api_depth_snap` 仅含 1 条汇总记录，用于日初初始化；实际特征计算以 `api_depth_new_20110` 为主

### 4. 前值依赖处理 (Stateful Features)

以下特征依赖历史状态，需要在实时计算时维护状态:

| 特征类型 | 示例 | 处理方式 |
|----------|------|----------|
| 滚动窗口聚合 | `price_std_10s`, `rv_1m` | 使用 `rolling(n).std()` 缓存环形缓冲区 |
| 累计统计 | `vol_cum_1s`, `turnover_cum_1m` | 每个新 tick 更新，使用 `ewm` 指数加权更平滑 |
| 回报率基期 | `return_1s` 需要前一时刻价格 | 维护 `last_prc_dict[symbol]` 字典 |
| 订单簿变化 | `delta_bid1_qty` | 维护 `prev_bid1_qty_dict[symbol]` |

**注意**: 每日 `trading_day` 切换时需重置所有 stateful 状态。

---

## 特征周期推荐汇总

| 特征类别 | 推荐计算周期 | 说明 |
|----------|-------------|------|
| 价格类 (return, momentum) | 1s, 10s, 1min | HFT 主要信号来源在 1s~10s |
| 订单簿类 (imbalance, pressure) | 100ms (tick), 1s | 最高频率，100ms 档位更新 |
| 成交量类 (vol cum, vwap) | 1s, 10s, 1min | 1s 聚合可消除 100ms 噪声 |
| 已实现波动率 | 10s, 1min, 5min | 10s 用于 ultra-short 波动预测 |
| 持仓类 | 1min, 10min, daily | OI 变化较慢，高频意义有限 |
| 流动性类 | 1s, 10s | Amihud 指标需要足够成交量支撑 |

---

## 结合 T1/T2 结论说明

> **注**: 在本次工作目录下未发现 T1 和 T2 的分析报告文件（可能尚未写入或在其他目录）。

基于数据实际情况，特征方案重点参考了以下发现：

1. **数据结构**: 订单簿为 5 档深度 (`bid1~5`, `ask1~5`) + 成交 + 持仓，字段完整度高
2. **数据频率**: Tick 级（variable inter-arrival），适合 tick~1min 级别特征
3. **合约类型**: IF/IH/IC/IM 股指期货（主力连续合约）为核心；IO/HO/MO 指数期权有 Greeks 字段（仅期权部分可用）
4. **数据量级**: 单日 ~6.7M 条，5档订单簿，适合大规模特征回溯计算
5. **主要噪声源**: `recv_ts` 存在 0 值记录（开盘前初始化），`symbol` 偶发为空，需要清洗
6. **cur_delta 字段**: 仅期权（IO/HO/MO）有值，期货（IF/IH/IC/IM）该字段为 0 或空。**期货信号研究不使用 delta 特征**

---

## 输出文件

- **本文档**: `/home/claw/hermes/hft/quant/T3_feature_design.md`
