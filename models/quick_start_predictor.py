"""
QUICK START: Position Predictor
Copy this file to your models/ directory and run it!

Usage:
    python quick_start_predictor.py
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import pickle
from pathlib import Path


print("\n" + "="*70)
print(" "*20 + "🏎️  F1 POSITION PREDICTOR")
print(" "*15 + "Quick Start Learning Example")
print("="*70)

# ============================================================================
# STEP 1: Load Data
# ============================================================================
print("\n[STEP 1] Loading data...")

# TODO: Adjust this path if needed
df = pd.read_csv('../cleaned_dataset.csv')  # If running from models/
# df = pd.read_csv('cleaned_dataset.csv')   # If running from root

print(f"✅ Loaded {len(df)} rows")
print(f"   Columns: {list(df.columns)}")

# ============================================================================
# STEP 2: Select Features
# ============================================================================
print("\n[STEP 2] Selecting features...")

# These are the inputs (X) that help predict the output (y)
features = [
    'driver_id',    # Different drivers have different skills
    'team_id',      # Team determines car quality
    'circuit_id',   # Some drivers excel at specific tracks
    'track_temp',   # Temperature affects car setup
    'Year'          # Cars improve over time
]

target = 'grid_position'  # This is what we want to predict (y)

# Check if all features exist
available_features = [f for f in features if f in df.columns]
print(f"✅ Using {len(available_features)} features:")
for f in available_features:
    print(f"   - {f}")

# ============================================================================
# STEP 3: Clean Data (Remove NaN)
# ============================================================================
print("\n[STEP 3] Cleaning data...")

df_clean = df[available_features + [target]].dropna()
print(f"✅ Clean dataset: {len(df_clean)} rows (removed {len(df) - len(df_clean)} with NaN)")

# ============================================================================
# STEP 4: Prepare X and y
# ============================================================================
print("\n[STEP 4] Preparing X (features) and y (target)...")

X = df_clean[available_features]  # Input features
y = df_clean[target]               # Output target

print(f"✅ X shape: {X.shape} (rows x features)")
print(f"✅ y shape: {y.shape} (rows)")

# ============================================================================
# STEP 5: Split into Train and Test Sets
# ============================================================================
print("\n[STEP 5] Splitting into train/test sets...")

# 80% for training, 20% for testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42  # For reproducibility
)

print(f"✅ Train: {len(X_train)} samples ({len(X_train)/len(X)*100:.1f}%)")
print(f"✅ Test:  {len(X_test)} samples ({len(X_test)/len(X)*100:.1f}%)")

# ============================================================================
# STEP 6: Create and Train Model
# ============================================================================
print("\n[STEP 6] Training XGBoost model...")
print("   (This may take 10-30 seconds...)")

model = XGBRegressor(
    n_estimators=100,    # Build 100 trees
    learning_rate=0.1,   # Step size for learning
    max_depth=6,         # How complex each tree can be
    random_state=42,
    n_jobs=-1            # Use all CPU cores
)

# THE MAGIC HAPPENS HERE:
model.fit(X_train, y_train)

print("✅ Training complete!")

# ============================================================================
# STEP 7: Make Predictions
# ============================================================================
print("\n[STEP 7] Making predictions on test set...")

y_pred = model.predict(X_test)

print(f"✅ Generated {len(y_pred)} predictions")
print(f"\nExample predictions vs actual:")
print(f"   Predicted: {y_pred[:5]}")
print(f"   Actual:    {y_test.iloc[:5].values}")

# ============================================================================
# STEP 8: Evaluate Performance
# ============================================================================
print("\n[STEP 8] Evaluating model performance...")

mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n{'='*70}")
print(f"📊 RESULTS")
print(f"{'='*70}")
print(f"  Mean Absolute Error (MAE): {mae:.2f} positions")
print(f"  R² Score:                  {r2:.3f}")
print(f"\n💡 What does this mean?")
print(f"  • On average, predictions are off by {mae:.2f} positions")
print(f"  • Model explains {r2*100:.1f}% of variance in positions")

# Interpretation
if mae < 2.0:
    print(f"\n✅ EXCELLENT! Very accurate predictions.")
elif mae < 3.5:
    print(f"\n✅ GOOD! Reasonably accurate predictions.")
elif mae < 5.0:
    print(f"\n⚠️  OKAY. Could be improved with more features.")
else:
    print(f"\n❌ NEEDS WORK. Try adding more features or tuning hyperparameters.")

print(f"{'='*70}")

# ============================================================================
# STEP 9: Feature Importance
# ============================================================================
print("\n[STEP 9] Analyzing feature importance...")

feature_importance = sorted(
    zip(available_features, model.feature_importances_),
    key=lambda x: x[1],
    reverse=True
)

print(f"\n📊 Most Important Features:")
for i, (feature, importance) in enumerate(feature_importance, 1):
    bar = '█' * int(importance * 50)
    print(f"  {i}. {feature:15s} {bar} {importance:.4f}")

# ============================================================================
# STEP 10: Save Model
# ============================================================================
print("\n[STEP 10] Saving model...")

# Create directory if needed
Path('trained_models').mkdir(exist_ok=True)

# Save model and feature list
with open('trained_models/position_model.pkl', 'wb') as f:
    pickle.dump({
        'model': model,
        'features': available_features,
        'metrics': {'mae': mae, 'r2': r2}
    }, f)

print(f"💾 Model saved to: trained_models/position_model.pkl")

# ============================================================================
# BONUS: Test on Specific Examples
# ============================================================================
print("\n" + "="*70)
print("🧪 BONUS: Testing on Specific Examples")
print("="*70)

# Get 3 random examples
test_examples = df_clean.sample(3, random_state=42)

for idx, row in test_examples.iterrows():
    # Prepare features for this example
    example_features = row[available_features].to_frame().T
    
    # Make prediction
    prediction = model.predict(example_features)[0]
    actual = row[target]
    error = abs(prediction - actual)
    
    print(f"\nExample {idx}:")
    print(f"  Driver: {row['driver_code'] if 'driver_code' in row else 'Unknown'}")
    print(f"  Team:   {row['team_name'] if 'team_name' in row else 'Unknown'}")
    print(f"  Predicted Position: P{prediction:.1f}")
    print(f"  Actual Position:    P{int(actual)}")
    print(f"  Error:              {error:.2f} positions {'✅' if error < 2 else '⚠️' if error < 4 else '❌'}")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "="*70)
print("✅ QUICK START COMPLETE!")
print("="*70)
print(f"\n📝 Summary:")
print(f"  • Trained model on {len(X_train)} examples")
print(f"  • Tested on {len(X_test)} examples")
print(f"  • Achieved MAE of {mae:.2f} positions")
print(f"  • Achieved R² of {r2:.3f}")
print(f"  • Saved model for future use")

print(f"\n🎯 Next Steps:")
print(f"  1. Try adding more features (e.g., air_temp, weather)")
print(f"  2. Experiment with hyperparameters")
print(f"  3. Move on to Step 2: Degradation Predictor")
print(f"  4. Read STEP1_LEARNING_GUIDE.md for deeper understanding")

print("\n" + "="*70 + "\n")