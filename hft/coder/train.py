#!/usr/bin/env python3
"""
HFT Signal Research - Model Training Script
Walk-forward time-series validation for directional and market-making signals.
"""

import argparse
import numpy as np
import pandas as pd
import warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, classification_report, accuracy_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import lightgbm as lgb
import xgboost as xgb


def pearsonr_np(x, y):
    """Compute Pearson correlation using numpy."""
    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)
    if len(x) < 2 or len(y) < 2:
        return np.nan, np.nan
    mx, my = np.mean(x), np.mean(y)
    x, y = x - mx, y - my
    num = np.sum(x * y)
    den = np.sqrt(np.sum(x**2) * np.sum(y**2))
    if den == 0:
        return np.nan, np.nan
    return num / den, np.nan


def spearmanr_np(x, y):
    """Compute Spearman correlation using pandas."""
    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)
    if len(x) < 2 or len(y) < 2:
        return np.nan, np.nan
    # Use pandas for rank correlation
    df = pd.DataFrame({'x': x, 'y': y})
    return df['x'].corr(df['y'], method='spearman'), np.nan


def calculate_vif(X):
    """Compute VIF for each feature using correlation matrix inverse."""
    corr = X.corr().values
    try:
        L = np.linalg.cholesky(corr)
        inv_corr = np.linalg.inv(L).T @ np.linalg.inv(L)
    except np.linalg.LinAlgError:
        eigenvalues, eigenvectors = np.linalg.eigh(corr)
        eigenvalues = np.maximum(eigenvalues, 1e-10)
        inv_corr = eigenvectors @ np.diag(1.0 / eigenvalues) @ eigenvectors.T
    diag_inv = np.diag(inv_corr)
    r_squared = 1 - 1.0 / diag_inv
    vif = 1.0 / (1 - r_squared)
    return pd.Series(vif, index=X.columns)


def select_uncorrelated(X, corr_threshold=0.8):
    """Greedy selection: pick features with low mutual correlation."""
    selected = []
    remaining = list(X.columns)
    while remaining:
        # Pick feature with lowest mean correlation to already-selected
        best = None
        best_score = float('inf')
        for f in remaining:
            if not selected:
                best = f
                break
            corr_vals = [abs(X[f].corr(X[s])) for s in selected]
            mean_corr = np.mean(corr_vals)
            if mean_corr < best_score:
                best_score = mean_corr
                best = f
        selected.append(best)
        remaining.remove(best)
        # Remove features with correlation > threshold to the newly selected
        to_remove = [f for f in remaining if abs(X[f].corr(X[best])) > corr_threshold]
        for f in to_remove:
            remaining.remove(f)
    return selected


warnings.filterwarnings('ignore')

# Feature and label columns
FEATURES = ['obi', 'spread', 'mid_price', 'vwap', 'micro_breadth',
            'volume_imbalance', 'price_impact', 'gofi', 'log_gofi',
            'micro_price', 'vwap_imbalance', 'price_accel', 'spread_std',
            'rv', 'reversal_prob', 'queue_depth_ratio_bid',
            'queue_depth_ratio_ask', 'queue_imbalance', 'flip_score',
            'flip_velocity', 'flip_sustained', 't_vwap',
            'log_price_momentum', 'log_volume_momentum']

# Models configuration
MODELS_CONFIG = {
    'LightGBM': lambda: lgb.LGBMClassifier(
        objective='multiclass',
        num_class=3,
        n_estimators=100,
        learning_rate=0.1,
        max_depth=6,
        num_leaves=31,
        random_state=42,
        verbose=-1
    ),
    'XGBoost': lambda: xgb.XGBClassifier(
        objective='multi:softprob',
        num_class=3,
        n_estimators=100,
        learning_rate=0.1,
        max_depth=6,
        random_state=42,
        verbosity=0
    ),
    'MLP': lambda: MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation='relu',
        solver='adam',
        max_iter=200,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.1
    ),
    'LogisticRegression': lambda: LogisticRegression(
        solver='lbfgs',
        max_iter=500,
        random_state=42
    )
}


def load_and_prepare_data(path):
    """Load parquet data and prepare features/labels."""
    df = pd.read_parquet(path)
    
    # Ensure index is unique and reset
    df = df.reset_index(drop=True)
    
    # Convert date to string if needed
    if 'date' in df.columns:
        df['date'] = df['date'].astype(str)
    
    # Filter to required columns
    base_cols = FEATURES + ['date', 'label_dir_T', 'label_survival_T', 'return_T']
    cols_exist = [c for c in base_cols if c in df.columns]
    df = df[cols_exist].copy()
    
    # Add spread and mid_price for PnL calculation if available (avoid duplicates)
    for col in ['spread', 'mid_price']:
        if col in df.columns and col not in df.columns:
            df[col] = df[col]
    
    # Drop rows with NaN or inf in features
    for col in FEATURES + ['label_dir_T', 'label_survival_T', 'return_T']:
        if col in df.columns:
            df = df[df[col].notna()]
            if df[col].dtype != object:
                df = df[~np.isinf(df[col])]

    # Also clip extreme values in features to prevent inf in XGBoost
    for col in FEATURES:
        if col in df.columns:
            lower, upper = df[col].quantile(0.001), df[col].quantile(0.999)
            df[col] = df[col].clip(lower, upper)
    
    # Ensure unique index after filtering
    df = df.reset_index(drop=True)
    
    return df


def filter_by_dates(df, dates):
    """Filter dataframe by list of dates."""
    if isinstance(dates, str):
        dates = [dates]
    mask = df['date'].isin(dates)
    return df[mask]


def compute_track_a_metrics(y_true_dir, proba_long, return_T):
    """Compute directional (Track A) metrics."""
    metrics = {}
    
    # IC: Pearson correlation between proba[:,2] (long class) and actual return
    if len(y_true_dir) > 10:
        ic, ic_pval = pearsonr_np(proba_long, return_T.astype(float))
        rank_ic, ric_pval = spearmanr_np(proba_long, return_T.astype(float))
        metrics['IC'] = ic
        metrics['Rank_IC'] = rank_ic
    else:
        metrics['IC'] = np.nan
        metrics['Rank_IC'] = np.nan
    
    # Accuracy per class
    if len(y_true_dir) > 10:
        preds = np.zeros_like(proba_long)
        # For 3-class: argmax of probabilities
        metrics['Accuracy'] = np.nan
    else:
        metrics['IC'] = np.nan
        metrics['Rank_IC'] = np.nan
        metrics['Accuracy'] = np.nan
    
    return metrics


def compute_track_b_metrics(y_true_surv, proba_surv_one):
    """Compute market-making (Track B) metrics."""
    metrics = {}
    
    if len(y_true_surv) > 10:
        try:
            auc = roc_auc_score(y_true_surv, proba_surv_one)
            metrics['AUC'] = auc
        except:
            metrics['AUC'] = np.nan
        
        # Precision/Recall for survival class (label=1)
        preds_binary = (proba_surv_one >= 0.5).astype(int)
        true_pos = ((preds_binary == 1) & (y_true_surv == 1)).sum()
        pred_pos = (preds_binary == 1).sum()
        actual_pos = (y_true_surv == 1).sum()
        
        metrics['Precision'] = true_pos / pred_pos if pred_pos > 0 else np.nan
        metrics['Recall'] = true_pos / actual_pos if actual_pos > 0 else np.nan
    else:
        metrics['AUC'] = np.nan
        metrics['Precision'] = np.nan
        metrics['Recall'] = np.nan
    
    return metrics


def compute_survival_pnl(df_val, proba_surv_one):
    """
    Simulated P&L for market-making strategy.
    PnL = spread/2 - |mid_future - mid_current| for each predicted survival=1
    """
    if 'spread' not in df_val.columns or 'mid_price' not in df_val.columns:
        return np.nan
    
    preds_survive = (proba_surv_one >= 0.5).astype(int)
    if preds_survive.sum() == 0:
        return np.nan
    
    # PnL = spread/2 - |mid_future - mid_current|
    # For simulation: spread/2 is the credit earned, |return_T| * mid_price is the price risk
    spread_credit = df_val['spread'].values / 2
    price_risk = np.abs(df_val['return_T'].values * df_val['mid_price'].values)
    
    # Only count when predicted survival = 1
    pnl = np.where(preds_survive == 1, spread_credit - price_risk, 0)
    
    return np.sum(pnl)


class SignalEval:
    """Probability-rank based backtest evaluation.
    
    Instead of price-crossing trade flags (which fail when proba[:,2] is a
    probability [0,1] not a price displacement), we use probability quantile signals:
    
    - signal_long: top Q% of proba[:,2] (model most confident in long)
    - signal_short: bottom Q% of proba[:,0] (model most confident in short)
    
    Metrics:
    - direACC: accuracy of directional signals vs label
    - signal_rate: what fraction of data gets signals
    - lift: how much better signal accuracy is vs prior probability
    """
    
    def __init__(self, df_val, used_features, long_q=0.2, short_q=0.2):
        self.df = df_val.copy()
        self.features = used_features
        self.long_q = long_q
        self.short_q = short_q
    
    def evaluate(self, proba, model_name, date):
        """Compute backtest metrics using probability quantile signals.
        
        Args:
            proba: (n_samples, 3) array of class probabilities [P(class0), P(class1), P(class2)]
            model_name: model identifier
            date: validation date
        """
        df = self.df.copy()
        n = len(df)
        
        # class probabilities
        p0 = proba[:, 0]   # short
        p2 = proba[:, 2]   # long
        
        # label ground truth
        label = df['label_dir_T'].values if 'label_dir_T' in df.columns else np.zeros(n, dtype=int)
        
        # === Signal: top Q% most confident longs ===
        long_threshold = np.quantile(p2, 1.0 - self.long_q)
        is_long_signal = p2 >= long_threshold
        
        # === Signal: top Q% most confident shorts ===
        short_threshold = np.quantile(p0, 1.0 - self.short_q)
        is_short_signal = p0 >= short_threshold
        
        # Count signals
        n_long = is_long_signal.sum()
        n_short = is_short_signal.sum()
        
        # True positives
        true_long = (is_long_signal & (label == 2)).sum()   # predicted long, actually long
        true_short = (is_short_signal & (label == 0)).sum()  # predicted short, actually short
        
        # Accuracy within signal groups
        acc_long = true_long / n_long if n_long > 0 else 0.0
        acc_short = true_short / n_short if n_short > 0 else 0.0
        
        # Overall directional accuracy
        n_signals = n_long + n_short
        dire_acc = (true_long + true_short) / n_signals if n_signals > 0 else 0.0
        
        # Lift vs prior: baseline is random = (n_long * prior_long + n_short * prior_short) / n_signals
        prior_long = (label == 2).mean()
        prior_short = (label == 0).mean()
        baseline_acc = (n_long * prior_long + n_short * prior_short) / (n_signals + 1e-9)
        lift = (dire_acc - baseline_acc) / (baseline_acc + 1e-9)
        
        # Mean probability of signaled longs (sanity check: should be >> prior)
        mean_p2_signaled = p2[is_long_signal].mean() if n_long > 0 else 0.0
        mean_p2_prior = p2.mean()
        
        return {
            'model': model_name,
            'date': date,
            'direACC': dire_acc,
            'direACC_long': acc_long,
            'direACC_short': acc_short,
            'pred_long': int(n_long),
            'pred_short': int(n_short),
            'signal_rate': n_signals / n,
            'lift_vs_prior': lift,
            'mean_p2_signaled': mean_p2_signaled,
        }


def run_walk_forward_validation(df, args):
    """Run walk-forward time-series validation."""
    
    # Get unique dates sorted
    dates = sorted(df['date'].unique())
    n_dates = len(dates)
    
    print(f"Total dates: {n_dates}")
    print(f"Date range: {dates[0]} to {dates[-1]}")
    
    # Apply max_train_days limit if specified
    if args.max_train_days is not None:
        max_date_idx = min(n_dates, args.max_train_days + 30)  # Keep at least 30 days for validation
        dates = dates[:max_date_idx]
        n_dates = len(dates)
        print(f"Limited to {args.max_train_days} train days + validation, total {n_dates} dates")
    
    # Minimum train size: 20 days
    train_window = 30  # Default train window
    min_train_window = 20  # Minimum train window for limited data
    
    # Adjust train window if we don't have enough dates
    effective_train_window = min(train_window, n_dates - 2)  # Keep at least 2 for val/test
    effective_train_window = max(effective_train_window, min_train_window)
    first_val_idx = effective_train_window
    
    if n_dates < first_val_idx + 1:
        print(f"Not enough dates: need at least {first_val_idx + 1}, got {n_dates}")
        # Try with smaller window
        if n_dates >= 3:  # At minimum we need 3 dates
            effective_train_window = 2
            first_val_idx = 2
            print(f"Using minimum train window of {effective_train_window}")
        else:
            return []
    
    results = []
    
    # Track scaler for MLP and LogisticRegression
    scaler = StandardScaler()
    
    for i in range(first_val_idx, n_dates):
        val_date = dates[i]
        train_dates = dates[i - effective_train_window:i]
        
        # Get train and validation data
        df_train = filter_by_dates(df, train_dates)
        df_val = filter_by_dates(df, [val_date])
        
        if len(df_train) < 100 or len(df_val) < 10:
            continue
        
        # Factor selection step
        if args.select_factors and len(FEATURES) > 5:
            try:
                X_train_df = df_train[FEATURES]
                vif_vals = calculate_vif(X_train_df)
                good_vif = vif_vals[vif_vals < 10.0].index.tolist()
                selected = select_uncorrelated(X_train_df[good_vif], corr_threshold=0.8)
                used_features = selected
                print(f"  Factor selection: {len(FEATURES)} -> {len(selected)} features")
            except Exception as e:
                print(f"  Factor selection failed ({e}), using all features")
                used_features = FEATURES
        else:
            used_features = FEATURES

        X_train = df_train[used_features].values
        y_train_dir = df_train['label_dir_T'].values
        y_train_surv = df_train['label_survival_T'].values
        return_train = df_train['return_T'].values
        
        X_val = df_val[used_features].values
        y_val_dir = df_val['label_dir_T'].values
        y_val_surv = df_val['label_survival_T'].values
        return_val = df_val['return_T'].values
        
        # Fit scaler on training data
        scaler.fit(X_train)
        X_train_scaled = scaler.transform(X_train)
        X_val_scaled = scaler.transform(X_val)
        
        for model_name, model_fn in MODELS_CONFIG.items():
            try:
                # Clone model for each iteration
                model = model_fn()
                
                # Use scaled features for MLP and LogisticRegression
                if model_name in ['MLP', 'LogisticRegression']:
                    model.fit(X_train_scaled, y_train_dir)
                    proba = model.predict_proba(X_val_scaled)
                else:
                    model.fit(X_train, y_train_dir)
                    proba = model.predict_proba(X_val)
                
                # Track A: Directional predictions
                if args.track in ['A', 'both']:
                    # For multiclass, proba[:,2] is probability of long class (class 2)
                    # IC uses probability of long class vs actual return
                    ic_metrics = compute_track_a_metrics(y_val_dir, proba[:, 2], return_val)
                    
                    # Accuracy
                    preds_dir = np.argmax(proba, axis=1)
                    acc = accuracy_score(y_val_dir, preds_dir)
                    ic_metrics['Accuracy'] = acc
                    
                    # Per-class accuracy
                    for cls in [0, 1, 2]:
                        mask = y_val_dir == cls
                        if mask.sum() > 0:
                            ic_metrics[f'Acc_Class_{cls}'] = (preds_dir[mask] == cls).mean()
                        else:
                            ic_metrics[f'Acc_Class_{cls}'] = np.nan
                else:
                    ic_metrics = {'IC': np.nan, 'Rank_IC': np.nan, 'Accuracy': np.nan}
                
                # Track B: Survival predictions
                if args.track in ['B', 'both']:
                    # Train separate model for survival prediction
                    surv_model = model_fn()
                    if model_name in ['MLP', 'LogisticRegression']:
                        surv_model.fit(X_train_scaled, y_train_surv)
                        proba_surv = surv_model.predict_proba(X_val_scaled)
                    else:
                        surv_model.fit(X_train, y_train_surv)
                        proba_surv = surv_model.predict_proba(X_val)
                    
                    # Probability of survival class (class 1)
                    surv_metrics = compute_track_b_metrics(y_val_surv, proba_surv[:, 1])
                    
                    # Simulated P&L
                    pnl = compute_survival_pnl(df_val, proba_surv[:, 1])
                    surv_metrics['PnL'] = pnl
                else:
                    surv_metrics = {'AUC': np.nan, 'Precision': np.nan, 'Recall': np.nan, 'PnL': np.nan}
                
                result = {
                    'model': model_name,
                    'date': val_date,
                    'train_size': len(df_train),
                    'val_size': len(df_val),
                    **ic_metrics,  # already has 'IC', 'Rank_IC', 'Accuracy', etc.
                    **surv_metrics   # already has 'AUC', 'Precision', 'Recall', 'PnL'
                }
                
                # Add SignalEval backtest
                signale_eval = SignalEval(df_val, used_features)
                se_result = signale_eval.evaluate(proba, model_name, val_date)
                result = {**result, **se_result}
                
                results.append(result)
                
            except Exception as e:
                print(f"Error with {model_name} on {val_date}: {e}")
                continue
        
        if (i - first_val_idx + 1) % 5 == 0:
            print(f"Processed {i - first_val_idx + 1}/{n_dates - first_val_idx} validation steps")
    
    return results


def print_summary_table(results, args):
    """Print summary statistics table."""
    if not results:
        print("No results to summarize")
        return
    
    df_results = pd.DataFrame(results)
    
    # Group by model and compute means
    summary_cols = ['IC', 'Rank_IC', 'Accuracy', 'AUC', 'Precision', 'Recall']
    
    summary = df_results.groupby('model')[summary_cols].mean()
    
    # Compute Sharpe ratio for Track B PnL
    pnl_by_model = df_results.groupby('model')['PnL'].apply(
        lambda x: np.mean(x) / np.std(x) * np.sqrt(252) if np.std(x) > 0 else np.nan
    )
    summary['Sharpe_TrackB'] = pnl_by_model
    
    print("\n" + "="*80)
    print("SUMMARY TABLE")
    print("="*80)
    print(f"{'Model':<20} {'Mean_IC':>10} {'Mean_RankIC':>12} {'Mean_AUC':>10} {'Sharpe(TrackB)':>15}")
    print("-"*80)
    
    for model in summary.index:
        row = summary.loc[model]
        print(f"{model:<20} {row['IC']:>10.4f} {row['Rank_IC']:>12.4f} {row['AUC']:>10.4f} {row['Sharpe_TrackB']:>15.4f}")
    
    print("="*80)
    
    # Print IC time series
    if args.track in ['A', 'both']:
        print("\nWALK-FORWARD IC TIME SERIES")
        print("-"*80)
        ic_pivot = df_results.pivot(index='date', columns='model', values='IC')
        print(ic_pivot.to_string())
        print("-"*80)
    
    # SignalEval — Directional Accuracy
    se_cols = ['model','date','direACC','direACC_long','direACC_short','pred_long','pred_short','signal_rate','lift_vs_prior']
    if all(c in df_results.columns for c in se_cols):
        print("\nSIGNAL EVAL — DIRECTIONAL ACCURACY")
        print("-"*80)
        pivot = df_results[se_cols].pivot(index='date', columns='model', values='direACC')
        print(pivot.to_string())
        print("\nModel mean direACC:")
        print(df_results.groupby('model')['direACC'].mean().round(4))


def save_results(results, output_path):
    """Save results to parquet file."""
    if not results:
        print("No results to save")
        return
    
    df_results = pd.DataFrame(results)
    df_results.to_parquet(output_path, index=False)
    print(f"\nResults saved to {output_path}")
    print(f"Shape: {df_results.shape}")


def main():
    parser = argparse.ArgumentParser(description='HFT Signal Model Training')
    parser.add_argument('--max_train_days', type=int, default=None,
                        help='Maximum training days for debugging (default: None = all)')
    parser.add_argument('--track', type=str, default='both',
                        choices=['A', 'B', 'both'],
                        help='Track to evaluate: A (directional), B (survival), both (default)')
    parser.add_argument('--data_path', type=str, 
                        default='output/features_1s.parquet',
                        help='Path to features parquet file')
    parser.add_argument('--output_path', type=str,
                        default='output/train_results.parquet',
                        help='Path to save results')
    parser.add_argument('--select_factors', action='store_true',
                        help='Enable VIF + correlation factor selection')
    
    args = parser.parse_args()
    
    print("="*80)
    print("HFT SIGNAL RESEARCH - MODEL TRAINING")
    print("="*80)
    print(f"Track: {args.track}")
    print(f"Max train days: {args.max_train_days}")
    print(f"Data path: {args.data_path}")
    
    # Load data
    print("\nLoading data...")
    df = load_and_prepare_data(args.data_path)
    print(f"Loaded {len(df)} rows")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Unique dates: {df['date'].nunique()}")
    
    # Run walk-forward validation
    print("\nRunning walk-forward validation...")
    results = run_walk_forward_validation(df, args)
    
    # Print summary
    print_summary_table(results, args)
    
    # Save results
    save_results(results, args.output_path)
    
    print("\nDone!")


if __name__ == '__main__':
    main()
