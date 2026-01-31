"""
PHASE 1: Baseline Position Predictor (Updated for 2025 Data)
============================================================
Goal: Predict final position using ONLY pre-race data.
Strategy: Use Qualifying (Grid) + Historical Form + Car Performance.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, mean_absolute_error
import joblib

def train_baseline_predictor():
    print("⏳ Loading Data for Phase 1 (Strict Baseline)...")
    # Ensure this points to your UPDATED csv
    df = pd.read_csv('mvp/features_dataset_with_targets.csv')
    
    # 1. CLEANING
    df = df.dropna(subset=['final_position'])
    df = df.sort_values(['Year', 'round_number'])
    
    # 2. FEATURE ENGINEERING (Strict Pre-Race Only)
    print("🛠️  Engineering Pre-Race Features...")
    
    # A. Driver's Skill at this specific track (Historical)
    df['historical_track_pos'] = df.groupby(['driver_id', 'circuit_id_pace'])['final_position'].transform(
        lambda x: x.shift(1).expanding().mean()
    )
    
    # B. Driver's Current Form (Season Momentum)
    df['season_momentum'] = df.groupby(['Year', 'driver_id'])['final_position'].transform(
        lambda x: x.shift(1).rolling(3, min_periods=1).mean()
    )
    
    # C. Team Performance (Car Strength)
    df['team_form'] = df.groupby('team_id')['points_scored'].transform(
        lambda x: x.shift(1).rolling(5, min_periods=1).mean()
    )
    
    # 3. FILL MISSING VALUES
    df['historical_track_pos'] = df['historical_track_pos'].fillna(df['grid_position']) 
    df['season_momentum'] = df['season_momentum'].fillna(df['grid_position'])
    df['team_form'] = df['team_form'].fillna(0)
    
    # 4. SELECT FEATURES
    features = [
        'grid_position', 'historical_track_pos', 'season_momentum', 
        'team_form', 'weather_code', 'driver_id', 'team_id', 'Year'
    ]
    
    X = df[features]
    y = df['final_position']
    
    # 5. SPLIT DATA (UPDATED FOR 2025)
    print("📅 Splitting Data (Train: 2021-2024, Test: 2025)...")
    
    # FIX: Train on everything BEFORE 2025, Test ON 2025
    train_mask = df['Year'] < 2025
    test_mask = df['Year'] == 2025
    
    X_train, y_train = X[train_mask], y[train_mask]
    X_test, y_test = X[test_mask], y[test_mask]
    
    print(f"   Training samples: {len(X_train)}")
    print(f"   Test samples: {len(X_test)}")
    
    if len(X_test) == 0:
        print("⚠️  WARNING: No 2025 data found in 'test_mask'. Check your CSV 'Year' column!")
        return

    # 6. TRAIN MODEL
    print("\n🧠 Training Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # 7. EVALUATE
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)
    
    diff = np.abs(preds - y_test)
    within_3 = np.mean(diff <= 3)
    
    print("\n" + "="*40)
    print("PHASE 1 RESULTS (2025 VALIDATION)")
    print("="*40)
    print(f"✅ Exact Accuracy:    {acc:.2%}")
    print(f"✅ Within ±3 Pos:     {within_3:.2%} (Target > 60%)")
    print(f"✅ Mean Abs Error:    {mae:.2f} positions")
    
    # 8. SAVE MODEL
    joblib.dump(model, 'mvp/position_model.pkl') # Saving directly to MVP folder now
    print("\n💾 Model saved as 'mvp/position_model.pkl'")

if __name__ == "__main__":
    train_baseline_predictor()