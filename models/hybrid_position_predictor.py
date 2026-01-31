"""
Phase 2: F1 Position Predictor - ROBUST HYBRID
================================================
Improvements:
1. RELATIVE SCALING: Converts absolute times to Z-scores per race.
2. REGULARIZATION: Prevents overfitting via depth constraints.
3. EARLY STOPPING: Stops training when validation score drops.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.metrics import accuracy_score, mean_absolute_error
import joblib

def engineer_relative_features(df):
    """
    CRITICAL FIX: Convert absolute metrics to relative metrics per race.
    This allows 2021 data to be comparable to 2024 data.
    """
    print("\n🧪 Engineering Relative Features (Z-Scores)...")
    
    # Group by Race ID (assuming 'race_id' or 'Year' + 'gp_id' combo exists)
    # If you don't have race_id, create it:
    if 'race_id' not in df.columns:
        df['race_id'] = df['Year'].astype(str) + "_" + df['gp_id'].astype(str)

    # Calculate Z-scores for Lap Times within each race
    # (Value - RaceMean) / RaceStd
    groups = df.groupby('race_id')
    
    df['relative_avg_lap_time'] = groups['avg_lap_time_circuit'].transform(
        lambda x: (x - x.mean()) / (x.std() + 1e-6)
    )
    
    df['relative_grid_position'] = groups['grid_position'].transform(
        lambda x: (x - x.mean()) / (x.std() + 1e-6)
    )
    
    print("✅ Created 'relative_avg_lap_time' and 'relative_grid_position'")
    return df

def train_robust_models():
    # 1. Load Data
    df = pd.read_csv('/Users/devshah/Downloads/f1/features_dataset_with_targets.csv')
    df = df.dropna(subset=['final_position'])
    
    # 2. Apply Relative Feature Engineering
    df = engineer_relative_features(df)
    
    # 3. Select Features
    # Note: We use the RELATIVE features now, not the raw ones
    features = [
        'relative_grid_position', # Normalized grid spot
        'relative_avg_lap_time',  # Normalized pace
        'lap_time_std_circuit',   # Consistency (raw is okay here, but relative is better)
        'driver_id',
        'team_id',
        'avg_position'             # Use available feature instead of weather_code
    ]
    
    X = df[features].fillna(0)
    y = df['final_position']
    
    # 4. Temporal Split
    train_mask = df['Year'] < 2024
    test_mask = df['Year'] == 2024
    
    X_train, y_train = X[train_mask], y[train_mask]
    X_test, y_test = X[test_mask], y[test_mask]
    
    print(f"\nTraining Samples: {len(X_train)} | Test Samples: {len(X_test)}")

    # ==========================================
    # MODEL A: REGULARIZED GRADIENT BOOSTING
    # ==========================================
    print("\n🚀 Training Gradient Boosting (Regularized)...")
    gb_model = GradientBoostingClassifier(
        n_estimators=300,        # More trees
        learning_rate=0.01,      # Slower learning (Crucial for generalization)
        max_depth=3,             # Shallow trees to prevent memorization
        subsample=0.7,           # Train on random 70% of data per tree
        min_samples_leaf=10,     # Require 10 cars to make a split decision
        n_iter_no_change=20,     # Early stopping
        validation_fraction=0.15,
        random_state=42
    )
    
    gb_model.fit(X_train, y_train)
    
    # ==========================================
    # MODEL B: ROBUST RANDOM FOREST
    # ==========================================
    print("\n🌲 Training Random Forest (Robust)...")
    rf_model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,             # Hard limit on depth (prevents overfitting)
        min_samples_leaf=5,      # High leaf requirement
        max_features='sqrt',     # Only look at subset of features per split
        bootstrap=True,
        n_jobs=-1,
        random_state=42
    )
    
    rf_model.fit(X_train, y_train)
    
    # ==========================================
    # COMPARISON
    # ==========================================
    models = {'GradientBoosting': gb_model, 'RandomForest': rf_model}
    
    print("\n" + "="*60)
    print(f"{'Model':<20} | {'Train Acc':<10} | {'Test Acc':<10} | {'Gap':<10}")
    print("-" * 60)
    
    for name, model in models.items():
        train_pred = model.predict(X_train)
        test_pred = model.predict(X_test)
        
        tr_acc = accuracy_score(y_train, train_pred)
        te_acc = accuracy_score(y_test, test_pred)
        gap = tr_acc - te_acc
        
        print(f"{name:<20} | {tr_acc:.2%}     | {te_acc:.2%}     | {gap:.2%}")
        
        # Practical metric: Mean Absolute Error
        mae = mean_absolute_error(y_test, test_pred)
        print(f"   -> MAE: {mae:.2f} positions")

if __name__ == "__main__":
    train_robust_models()