# T5: Model Selection & Prediction Framework Design

## 1. Prediction Targets

Three separate label designs — one for directional signals, two for market-making sub-strategies.

---

### 1a. Directional Signal: Forward Return

```
label_return_{T} = (mid_price_{t+T} - mid_price_t) / mid_price_t
```

- `mid_price = (bid1_prc + ask1_prc) / 2`
- `T` ∈ {3s, 6s, 9s, 15s, 30s, 60s}
- Used as continuous regression target OR binned into 5 quintiles for classification
- Separate models per horizon

---

### 1b. Market-Making Signal: Quote Survival (Side-Agnostic)

Core question: *after I post a quote, will price move against me before I can unwind?*

```
# For a quote posted at bid (going long):
adverse_move_down_{T} = max(0, ask1_prc_{t+T} - bid1_prc_t)

# For a quote posted at ask (going short):
adverse_move_up_{T} = max(0, bid1_prc_t - ask1_prc_{t+T})
```

```
label_mm_survival_{T} = -1 if adverse_move > threshold
                        =  0 if adverse_move <= threshold
```

- Threshold = half-spread (break-even for market-maker)
- T = expected holding period (use 3s, 6s for short-horizon MM)
- This is a **binary classification**: quote is "killed" vs "survives"

Alternative continuous label:
```
label_mm_pnl_{T} = spread/2 - adverse_move_{T}
```
- Positive = profitable quote, negative = adverse selection loss
- Regression target; threshold 0 separates profitable/killed

---

### 1c. Market-Making Signal: Directional Conditional (Side-Aware)

For selective MM: only post quotes when you have a directional view.

```
# Condition: when model predicts UP, post bid (not ask)
label_mm_cond_{T} = 1 if (pred_direction == UP and bid_filled and mid_{t+T} > bid_prc_t)
                   = 0 otherwise
```

Combined PnL model:
```
mm_pnl = Σ (spread/2) * fill_indicator
       - Σ |mid_{t+T} - fill_prc| * position_size
       * indicator(pred_direction_correct)
```

Key insight: **spread capture and directional prediction are complementary**. A market-maker with accurate directional signals can avoid posting quotes on the wrong side (anti-quote avoidance).

---

### Label Design Summary

| Signal Type | Label | Model Type | Metric |
|---|---|---|---|
| Directional | `return_{t→t+T}` (continuous) | Regression | IC, Rank IC, Sharpe |
| MM: Quote Survival | `survived / killed` (binary) | Classification | Accuracy, F1, AUC |
| MM: Directional Cond. | `pnl > 0` (binary) or `pnl` (continuous) | Both | Realized Sharpe |

**Do NOT use the same label for directional and market-making models.** A directional model trained on `return` will optimize for magnitude, not for quote survival probability. The market-maker's loss function is fundamentally asymmetric: a large adverse move (killed quote) costs more than an equal favorable move (spread capture is capped at spread/2 per side).

---

### 1d. Extended Label Designs (Literature-Derived)

**A. Fee-Adjusted Directional Label**

Pure directional labels generate excessive "flat" noise. Apply a fee threshold to isolate meaningful moves:

```python
fee_IF = 0.00023   # IF/IH one-way
fee_IC = 0.000345  # IC/IM one-way

label =  1 if return_T >  fee
       = -1 if return_T < -fee
       =  0 otherwise
```

Threshold of 1-2x fee separates signal from tick-level noise. (Source: arXiv:2503.09988, Chinese futures HFT label imbalance study)

**B. Quote Survival + Post-Fill Return Joint Label (4-class)**

Albers et al. (2025) discovered a negative correlation between fill probability and post-fill returns — the more likely a quote fills, the worse its subsequent return. A 4-class joint label captures both dimensions:

```
label_joint:
  "killed_long"    : adverse_down_T > spread/2
  "killed_short"   : adverse_up_T > spread/2
  "survived_long"  : adverse_down_T ≤ spread/2
  "survived_short" : adverse_up_T ≤ spread/2
```

Train a single model to predict all four classes. The MM decision becomes: given predicted class probabilities, compute expected PnL for each action (quote bid / quote ask / no quote).

**C. Reversal Label**

When OBI predicts the wrong direction, this is paradoxically the best time to quote — "false signal" fills have high fill probability AND favorable mean reversion:

```python
label_reversal = 1 if (OBI_t > 0 and mid_T < mid_t) or (OBI_t < 0 and mid_T > mid_t)
                = 0 otherwise
```

Use as auxiliary label alongside standard directional. Ensemble: if directional model and reversal model agree, confidence is high; if they disagree, use reversal prediction for MM (Albers 2025).

**D. Queue Position Proxy Label**

Real queue position is unavailable, but can be approximated:

```python
queue_proxy = bid1_qty / (bid1_qty + ask1_qty)

label_queue = 1   if queue_proxy > 0.7  # deep bid side
            = 0   if queue_proxy < 0.3  # deep ask side
            = 0.5 otherwise
```

Front-of-queue position (low queue_proxy on opposite side) predicts better post-fill returns. (Source: Kearns & Nevmyvaka 2013)

**E. Multi-Horizon Stacked Label**

Validate across multiple horizons to reduce single-tick noise:

```python
label_stacked = sign(return_3s + return_6s + return_9s)
```

When 3 consecutive short horizons agree, the signal is stronger. Use as auxiliary or filter: only trade when 2/3 horizons agree.

---

### Label Design Summary

| Signal Type | Label | Model Type | Metric |
|---|---|---|---|
| Directional | `return_T` (continuous) | Regression | IC, Rank IC, Sharpe |
| Directional | `sign(return_T) ± fee` (3-class) | Classification | Macro F1, Hit Rate |
| MM: Quote Survival | `survived / killed` (binary) | Classification | AUC, Accuracy, F1 |
| MM: Quote Survival | `pnl = spread/2 - adverse` (continuous) | Regression | Realized Sharpe |
| MM: Joint | 4-class (killed/survived × long/short) | Classification | Expected PnL per action |
| MM: Reversal | `reversal_T` (binary) | Classification | AUC + auxiliary |
| MM: Queue | `queue_proxy` tier (3-class) | Classification | Fill rate improvement |
| Stacked | `sign(return_3s+return_6s+return_9s)` (3-class) | Classification | Noise reduction |

---

## 2. Candidate Models

### 2a. LightGBM (Primary Workhorse)

**Why:** Fast training on tabular features, handles feature interactions automatically, native GPU support, works well with heterogenous feature scales.

**Configuration:**
```python
params = {
    "objective": "multiclass",  # 3-class: down/flat/up
    "num_class": 3,
    "metric": "multi_logloss",
    "boosting_type": "gbdt",
    "num_leaves": 63,
    "learning_rate": 0.05,
    "feature_fraction": 0.7,
    "bagging_fraction": 0.8,
    "bagging_freq": 5,
    "min_child_samples": 100,  # prevent overfit on noisy tick data
    "lambda_l1": 0.1,
    "lambda_l2": 1.0,
    "max_depth": 8,
    "n_estimators": 500,
    "early_stopping_rounds": 50,
    "verbose": -1,
}
```

Also train a regression variant for return prediction (objective=`regression`, metric=`rmse`).

### 2b. XGBoost (Ensemble Diversity)

**Why:** Different tree-building algorithm (exact vs histogram) gives uncorrelated predictions for ensemble.

**Configuration:**
```python
params = {
    "objective": "multi:softprob",
    "num_class": 3,
    "eval_metric": "mlogloss",
    "tree_method": "hist",  # GPU: "gpu_hist"
    "max_depth": 6,
    "learning_rate": 0.05,
    "colsample_bytree": 0.7,
    "subsample": 0.8,
    "reg_alpha": 0.1,
    "reg_lambda": 1.0,
    "min_child_weight": 100,
    "n_estimators": 500,
    "early_stopping_rounds": 50,
}
```

### 2c. 2-Layer MLP (Non-Linear Interactions)

**Why:** Captures feature interactions that tree models may miss. Light enough to train fast on large tick datasets.

**Configuration:**
```python
import torch.nn as nn

model = nn.Sequential(
    nn.Linear(n_features, 256),
    nn.ReLU(),
    nn.BatchNorm1d(256),
    nn.Dropout(0.3),
    nn.Linear(256, 128),
    nn.ReLU(),
    nn.BatchNorm1d(128),
    nn.Dropout(0.2),
    nn.Linear(128, 3),  # 3-class output
)
# Optimizer: AdamW, lr=1e-3, weight_decay=1e-4
# Scheduler: CosineAnnealingLR
# Batch size: 4096
# Epochs: 50 with early stopping
```

### 2d. Logistic Regression (Baseline)

**Why:** Linear baseline to measure how much non-linear models actually add. If LGBM only marginally beats LR, the signal-to-noise is low.

```python
from sklearn.linear_model import LogisticRegression

model = LogisticRegression(
    C=0.1,
    penalty="l2",
    max_iter=1000,
    class_weight="balanced",
)
```

---

## 3. Train / Validation / Test Split

### Time-Based Split (No Random Shuffle)

```
Train:  2024-01-02  →  2024-01-31
Val:    2024-02-01  →  2024-02-15
Test:   2024-02-19  →  2024-03-06
```

- **No random shuffle.** Time-series data has autocorrelation; shuffling leaks future information into training.
- **Val set used for:** hyperparameter tuning, early stopping, feature selection.
- **Test set used for:** final evaluation ONLY. Never touch until final report.
- **Walk-forward expansion** optional: retrain on full history periodically.

### Per-Day Internal Split

Within each trading day:
```
09:30 - 11:30  → morning session train chunk
11:30 - 13:00  → excluded (lunch, no data)
13:00 - 15:00  → afternoon session
```
Do NOT mix morning and afternoon sessions across days arbitrarily.

---

## 4. Evaluation Metrics

### 4a. IC-Based Metrics (Primary)

| Metric | Formula | Threshold |
|--------|---------|-----------|
| IC (Pearson) | `corr(predicted_return, actual_return)` | > 0.05 |
| Rank IC (Spearman) | `spearmanr(predicted_rank, actual_rank)` | > 0.05 |
| IC Std | `std(IC over rolling 20 days)` | < IC mean (stable > noisy) |
| IC t-stat | `mean(IC) / (std(IC) / sqrt(n))` | > 2.0 (statistically significant) |

**IC must be computed per day, then averaged.** Do not compute IC on pooled predictions.

### 4b. Classification Metrics (Secondary)

| Metric | Formula | Notes |
|--------|---------|-------|
| Accuracy | `#correct / #total` | Only meaningful vs. random baseline |
| Macro F1 | Per-class F1 averaged | Handles class imbalance |
| Confusion Matrix | 3x3 (down/flat/up) | Shows which class is misclassified |
| Baseline Accuracy | `max(class_frequency)` | Model must beat this |

### 4c. Directional Trading Metrics

| Metric | Formula | Notes |
|--------|---------|-------|
| Long-Short Sharpe | `mean(long_ret) - mean(short_ret) / std(diff)` | Per quantile |
| Long-Only Sharpe | `mean(long_ret) / std(long_ret)` | If only going long |
| Hit Rate | `% of predicted_up that actually went up` | Per quintile |

### 4d. Market-Making Metrics (For Simulated P&L)

| Metric | Formula | Notes |
|--------|---------|-------|
| Spread Capture | `mean((bid_fill - mid_next) * indicator_up)` | P&L from quote |
| Adverse Selection | `mean((mid_next - ask_fill) * indicator_ask_filled)` | Anti-quote P&L |
| Net P&L | Spread Capture - Adverse Selection | Core MM metric |
| Quote Kill Rate | `% of quotes killed within T seconds` | Binary label accuracy |
| Fill Rate | `% of posted quotes that get filled` | Affects gross P&L |
| Realized Sharpe | `mean(daily_pnl) / std(daily_pnl)` | End-to-end strategy metric |

**Adverse selection is the dominant cost in market-making.** A model that predicts quote survival (Section 1b) is more directly useful than a model that predicts price direction — the MM loss function is NOT symmetric around zero. |

---

## 5. Feature Importance Analysis

### 5a. LightGBM Native Importance

```python
importance = model.feature_importances_
importance_df = pd.DataFrame({
    "feature": feature_names,
    "importance": importance,
    "importance_pct": importance / importance.sum() * 100,
}).sort_values("importance_pct", ascending=False)
```

Report top-20 features per horizon.

### 5b. Permutation Importance

More reliable than split-based importance. Permute each feature, measure degradation in OOS IC.

### 5c. SHAP Values

```python
import shap
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_val)
```

Identify interaction effects: if `book_imbalance + price_momentum` has high SHAP, the interaction matters.

### 5d. Feature Removal Test

For each feature group (A/B/C/D...), remove the entire group and measure IC degradation. If IC drops < 0.005, the group is not contributing.

Feature groups:
- A: Price (return, momentum, std)
- B: Order Book (OBI, spread, depth)
- C: Volume (delta, vwap, cum)
- D: Open Interest
- E: Volatility (rv, skew, kurt)
- F: Market Structure (limit distance, time)
- G: Liquidity (Amihud, depth amount)

---

## 6. Overfitting Prevention

### 6a. Regularization (LGBM/XGB)

- `lambda_l1 = 0.1`, `lambda_l2 = 1.0`
- `min_child_samples = 100` (tick data is noisy, require large leaf samples)
- `feature_fraction = 0.7`, `bagging_fraction = 0.8` (subsample features + rows)
- `max_depth = 8` (LightGBM), `max_depth = 6` (XGBoost)

### 6b. Early Stopping

- OOS validation loss monitored every round
- Stop if no improvement for 50 consecutive rounds
- Never use train loss for early stopping (train loss always decreases)

### 6c. Feature Count Control

- Maximum 50 features per model (from the ~100+ in T3, select top by univariate IC first)
- Adding features past ~30 typically hurts on noisy tick data

### 6d. In-Sample vs. OOS Monitoring

Train model on train split. Plot train IC vs. val IC per epoch/round. If train IC >> val IC, overfitting. Acceptable gap: train IC < 1.5x val IC.

### 6e. Cross-Validation for Time Series

Use `TimeSeriesSplit` from sklearn with 5 folds. Each fold: earlier period for train, later period for test. Average metrics across folds.

```python
from sklearn.model_selection import TimeSeriesSplit
tscv = TimeSeriesSplit(n_splits=5)
for train_idx, val_idx in tscv.split(X):
    # train on train_idx, evaluate on val_idx
```

### 6f. Statistical Significance

Require IC t-statistic > 2.0 on test set. An IC of 0.06 with high variance is not a reliable signal.

---

## 7. A-Share Futures Specific Considerations

### 7a. Limit Up / Down Events

- During limit-up (bid side exhausted) or limit-down (ask side exhausted): standard OBI is meaningless
- Add binary indicators: `is_limit_up`, `is_limit_down` (distance to lu/ld < 0.5%)
- During these states, suppress predictions or use separate model

### 7b. Main Contract Rollover

- IF/IC/IM have monthly/quarterly rollovers
- Build features on `symbol` level; for multi-contract analysis, normalize by contract multiplier
- Flag rollover periods (last 3 trading days before expiry)

### 7c. Tick Size Effect

- A-share futures tick = 0.2 points
- Quantize returns: `return_quantized = round(return / tick_size) * tick_size`
- For classification, use quantized returns as labels

### 7d. Trading Hours

- 09:25-09:30: opening auction (very different microstructure — include `is_auction` flag)
- 09:30-11:30, 13:00-15:00: continuous trading
- 15:00+: no data (ignore)
- Exclude auction period from main model training, or train separate auction model

---

## 8. Model Training Pipeline Summary

### Track A: Directional Models

```
For each horizon T in [3s, 6s, 9s, 15s, 30s, 60s]:
    1. Compute label: mid_return_{T}
    2. Feature selection: compute univariate IC, keep top 30 features with IC > 0.01
    3. Train/Val/Test time split (walk-forward)
    4. For each model in [LR, LGBM, XGB, MLP]:
        a. Hyperparameter tuning on Val set
        b. Train with early stopping on Val
        c. Evaluate: IC, Rank IC, Accuracy, Sharpe
    5. Ensemble: equal-weight average of LGBM + XGB + MLP (if all IC > 0.05)
    6. Final evaluation on Test set
    7. Report: IC, Rank IC, Sharpe per horizon, per model
```

### Track B: Market-Making Models

```
For each horizon T in [3s, 6s]:
    1. Compute label: quote_survival_{T} (binary: killed/survived)
    2. Feature selection: compute univariate AUC, keep top 30 features
    3. Train/Val/Test time split
    4. For each model in [LR, LGBM, XGB, MLP]:
        a. Train on label_market_making
        b. Evaluate: AUC, Accuracy, F1, Kill Rate
    5. Ensemble if multiple models pass threshold
    6. Compute simulated MM P&L: spread/2 - adverse_move_{T}
    7. Report realized Sharpe per model
```

**Track B uses a shorter horizon** (3s, 6s) because MM quotes are typically filled within seconds and the adverse selection window is short. Track A (directional) uses all six horizons.

---

## 9. Success Criteria

### Track A (Directional): IC-Based

| Condition | Pass? |
|-----------|-------|
| At least one model with IC > 0.05 at 3s horizon | Required |
| At least one model with Rank IC > 0.05 at any horizon | Required |
| Ensemble outperforms best single model by > 0.01 IC | Desired |
| IC t-stat on test set > 2.0 | Required |
| Train IC / Val IC < 1.5x (no severe overfit) | Required |
| Feature removal test: no single group reduces IC by > 0.03 | Desired |

### Track B (Market-Making): P&L-Based

| Condition | Pass? |
|-----------|-------|
| At least one model with AUC > 0.55 for quote survival | Required |
| Simulated Net P&L > 0 (spread capture > adverse selection) | Required |
| Realized Sharpe > 0.5 on test set | Desired |
| Kill Rate < 50% (model beats random) | Required |

**Track B success is measured in simulated P&L, not IC.** A high AUC model that predicts survival accurately but has poor directional signals may still produce negative MM P&L if adverse selection dominates. The final judge is always the realized P&L.

---

## 10. Output Files

- `~/hermes/hft/quant/T5_model_design.md` — this document
- `~/hermes/hft/quant/T5_done.txt` — completion marker
