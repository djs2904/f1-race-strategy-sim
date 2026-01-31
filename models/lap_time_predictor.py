import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBRegressor
from sklearn.metrics import (
    mean_absolute_error, 
    mean_squared_error, 
    r2_score
)
import pickle
from pathlib import Path
import torch

class LapTimePredictor:
    """
    Predicts lap time for next lap given current race conditions
    Handles year-specific drivers and circuits
    
    Target Performance:
    - MAE < 0.5 seconds (ideally < 0.3 seconds)
    - R² > 0.85
    """
    
    def __init__(self, year=None):
        self.model = None
        self.year = year
        self.valid_drivers = set()  # Drivers active in this year
        self.valid_circuits = set()  # Circuits used in this year
        self.label_encoders = {}    # Store encoders for categorical features
        
        self.feature_columns = [
            'driver_code',         # Driver abbreviation (e.g., ALO, VER, HAM)
            'team_id',             # Which team
            'circuit_id_pace',     # Which circuit
            'grid_position',       # Starting position
            'avg_speed_overall',   # Driver's average speed
            'total_laps_completed',# How many laps done
            'weather_code',        # Weather conditions
            'Year'                 # Season year
        ]
        
        # This is what we're predicting
        self.target = 'avg_lap_time_circuit'
    
    def _build_year_metadata(self, df):
        """
        Extract valid drivers and circuits for the selected year
        
        Args:
            df: DataFrame with training data
        """
        if self.year is not None:
            year_df = df[df['Year'] == self.year]
        else:
            year_df = df
        
        self.valid_drivers = set(year_df['driver_code'].unique())
        self.valid_circuits = set(year_df['circuit_id_pace'].unique())
        
        print(f"📊 Year metadata (Year={self.year}):")
        print(f"   Valid drivers: {sorted(self.valid_drivers)}")
        print(f"   Valid circuits: {len(self.valid_circuits)}")
    
    def prepare_features(self, df):
        """
        Prepare features for training, filtered by year
        Encodes categorical features (driver_code) to numeric
        
        Args:
            df: DataFrame with features
            
        Returns:
            X: Features matrix (numeric)
            y: Target vector
        """
        print(f"\n📊 Preparing features...")
        
        # Filter by year if specified
        if self.year is not None:
            df = df[df['Year'] == self.year].copy()
            print(f"   Filtered to Year {self.year}: {len(df)} rows")
        
        # Check which features are available
        available_features = [col for col in self.feature_columns if col in df.columns]
        missing_features = [col for col in self.feature_columns if col not in df.columns]
        
        if missing_features:
            print(f"⚠️  Warning: Missing features: {missing_features}")
        
        print(f"✅ Using features: {available_features}")
        
        # Create clean dataset
        df_clean = df[available_features + [self.target]].dropna()
        
        print(f"📈 Dataset size: {len(df_clean)} rows (after removing NaN)")
        
        X = df_clean[available_features].copy()
        y = df_clean[self.target]
        
        # Encode categorical features (driver_code)
        if 'driver_code' in X.columns:
            if 'driver_code' not in self.label_encoders:
                self.label_encoders['driver_code'] = LabelEncoder()
                X['driver_code'] = self.label_encoders['driver_code'].fit_transform(X['driver_code'])
            else:
                X['driver_code'] = self.label_encoders['driver_code'].transform(X['driver_code'])
            print(f"✅ Encoded driver_code: {len(self.label_encoders['driver_code'].classes_)} unique drivers")
        
        return X, y
    
    def train_model(self, df):
        """
        Train the lap time prediction model
        
        Args:
            df: DataFrame with training data
            
        Returns:
            dict: Performance metrics (mae, rmse, r2)
        """
        print(f"\n{'='*70}")
        print(f"🏎️  TRAINING LAP TIME PREDICTION MODEL")
        print(f"{'='*70}")
        
        # Build metadata about valid drivers/circuits for this year
        self._build_year_metadata(df)
        
        # Step 1: Prepare features
        X, y = self.prepare_features(df)
        
        # Step 2: Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=0.2,
            random_state=42
        )
        
        print(f"\n📊 Split data:")
        print(f"  Train: {len(X_train)} samples")
        print(f"  Test:  {len(X_test)} samples")
        
        # Step 3: Train model with GPU support if available
        gpu_available = torch.cuda.is_available()
        tree_method = 'gpu_hist' if gpu_available else 'hist'
        device = 'cuda' if gpu_available else 'cpu'
        
        self.model = XGBRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=6,
            random_state=42,
            n_jobs=-1,
            tree_method=tree_method,
            device=device
        )
        
        print(f"\n🔧 Training XGBRegressor on {device.upper()}...")
        self.model.fit(X_train, y_train)
        print(f"✅ Training complete!")
        
        # Step 4: Evaluate
        y_pred = self.model.predict(X_test)
        
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n{'='*70}")
        print(f"📊 MODEL PERFORMANCE")
        print(f"{'='*70}")
        print(f"  Mean Absolute Error (MAE):  {mae:.3f} seconds")
        print(f"  Root Mean Squared Error:     {rmse:.3f} seconds")
        print(f"  R² Score:                    {r2:.3f}")
        
        if mae < 0.5:
            print(f"\n✅ SUCCESS: MAE < 0.5s (target met!)")
        else:
            print(f"\n⚠️  WARNING: MAE > 0.5s (needs improvement)")
        
        if r2 > 0.85:
            print(f"✅ SUCCESS: R² > 0.85 (target met!)")
        else:
            print(f"⚠️  WARNING: R² < 0.85 (needs improvement)")
        
        print(f"{'='*70}\n")
        
        return {
            'mae': mae,
            'rmse': rmse,
            'r2': r2
        }
    
    def predict(self, features):
        """
        Predict lap time for given features
        Encodes categorical features to match training encoding
        
        Args:
            features: DataFrame or array with feature values
            
        Returns:
            Predicted lap times (seconds)
        """
        if self.model is None:
            raise ValueError("Model not trained! Call train_model() first.")
        
        # Make a copy to avoid modifying original
        X = features.copy() if isinstance(features, pd.DataFrame) else features
        
        # Encode categorical features using trained encoders
        if isinstance(X, pd.DataFrame) and 'driver_code' in X.columns:
            if 'driver_code' in self.label_encoders:
                X['driver_code'] = self.label_encoders['driver_code'].transform(X['driver_code'])
        
        # Validate if drivers and circuits are known (optional check)
        if isinstance(features, pd.DataFrame) and 'driver_code' in features.columns and len(self.valid_drivers) > 0:
            unknown_drivers = set(features['driver_code'].unique()) - self.valid_drivers
            if unknown_drivers:
                print(f"⚠️  Warning: Unknown drivers for this year: {sorted(unknown_drivers)}")
        
        if isinstance(features, pd.DataFrame) and 'circuit_id_pace' in features.columns and len(self.valid_circuits) > 0:
            unknown_circuits = set(features['circuit_id_pace'].unique()) - self.valid_circuits
            if unknown_circuits:
                print(f"⚠️  Warning: Unknown circuits for this year: {sorted(unknown_circuits)}")
        
        return self.model.predict(X)
    
    def save_model(self, filepath='trained_models/lap_time_model.pkl'):
        """
        Save trained model to disk
        
        Args:
            filepath: Where to save the model
        """
        Path(filepath).parent.mkdir(exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(self.model, f)
        
        print(f"💾 Model saved to: {filepath}")
    
    def load_model(self, filepath='trained_models/lap_time_model.pkl'):
        """
        Load trained model from disk
        
        Args:
            filepath: Where to load the model from
        """
        with open(filepath, 'rb') as f:
            self.model = pickle.load(f)
        
        print(f"📂 Model loaded from: {filepath}")
    
    def train_on_multiple_years(self, df, years):
        """
        Train on combined data from multiple years
        
        Args:
            df: DataFrame with all data
            years: List of years to include (e.g., [2021, 2022, 2023])
            
        Returns:
            dict: Performance metrics
        """
        print(f"\n{'='*70}")
        print(f"🏎️  TRAINING ON COMBINED YEARS: {years}")
        print(f"{'='*70}")
        
        # Filter to specified years
        df_filtered = df[df['Year'].isin(years)].copy()
        print(f"📊 Combined data from {len(years)} years: {len(df_filtered)} rows")
        
        # Temporarily set year to None for combined training
        original_year = self.year
        self.year = None
        
        # Train on combined data
        metrics = self.train_model(df_filtered)
        
        # Restore year setting
        self.year = original_year
        
        return metrics
    
    def evaluate_on_year(self, df, year):
        """
        Evaluate trained model on a specific year
        
        Args:
            df: DataFrame with all data
            year: Year to evaluate on
            
        Returns:
            dict: Performance metrics (mae, rmse, r2) on that year
        """
        if self.model is None:
            raise ValueError("Model not trained! Call train_model() first.")
        
        print(f"\n{'='*70}")
        print(f"📊 EVALUATING ON YEAR {year}")
        print(f"{'='*70}")
        
        # Filter to specified year
        df_year = df[df['Year'] == year].copy()
        print(f"📈 Evaluating on {len(df_year)} rows from {year}")
        
        # Prepare features without filtering by model's year
        available_features = [col for col in self.feature_columns if col in df_year.columns]
        df_clean = df_year[available_features + [self.target]].dropna()
        
        # Remove rows with unknown drivers
        if 'driver_code' in df_clean.columns and 'driver_code' in self.label_encoders:
            known_drivers = set(self.label_encoders['driver_code'].classes_)
            unknown_mask = ~df_clean['driver_code'].isin(known_drivers)
            unknown_count = unknown_mask.sum()
            if unknown_count > 0:
                print(f"⚠️  Removing {unknown_count} rows with unknown drivers")
                df_clean = df_clean[~unknown_mask]
        
        print(f"📊 Clean dataset: {len(df_clean)} rows (after removing NaN and unknown drivers)")
        
        X = df_clean[available_features].copy()
        y = df_clean[self.target]
        
        # Encode categorical features using trained encoders
        if 'driver_code' in X.columns and 'driver_code' in self.label_encoders:
            X['driver_code'] = self.label_encoders['driver_code'].transform(X['driver_code'])
        
        # Make predictions
        y_pred = self.model.predict(X)
        
        # Calculate metrics
        mae = mean_absolute_error(y, y_pred)
        rmse = np.sqrt(mean_squared_error(y, y_pred))
        r2 = r2_score(y, y_pred)
        
        print(f"\n{'='*70}")
        print(f"📊 EVALUATION RESULTS FOR {year}")
        print(f"{'='*70}")
        print(f"  Mean Absolute Error (MAE):  {mae:.3f} seconds")
        print(f"  Root Mean Squared Error:     {rmse:.3f} seconds")
        print(f"  R² Score:                    {r2:.3f}")
        print(f"{'='*70}\n")
        
        return {
            'year': year,
            'mae': mae,
            'rmse': rmse,
            'r2': r2,
            'samples': len(df_clean)
        }
    
    def predict_with_details(self, features):
        """
        Predict lap time and show details
        
        Args:
            features: DataFrame with feature values
            
        Returns:
            dict: Predictions with actual values and errors if available
        """
        if self.model is None:
            raise ValueError("Model not trained! Call train_model() first.")
        
        predictions = self.model.predict(features)
        
        result = {
            'predicted': predictions,
            'features': features.copy(),
            'errors': None
        }
        
        # Calculate errors if target available
        if self.target in features.columns:
            actual = features[self.target].values
            errors = np.abs(predictions - actual)
            result['actual'] = actual
            result['errors'] = errors
        
        return result


def check_gpu_availability():
    """
    Check if GPU is available for training
    
    Returns:
        dict: GPU availability info
    """
    gpu_info = {
        'cuda_available': torch.cuda.is_available(),
        'cuda_version': torch.version.cuda if torch.cuda.is_available() else None,
        'device_count': torch.cuda.device_count() if torch.cuda.is_available() else 0,
        'device_name': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    }
    
    return gpu_info


def main():
    """
    Main execution - Train models year-by-year and evaluate on future year
    
    Strategy:
    - Train on historical years (2021-2023)
    - Evaluate on target year (2024)
    - Compare predictions with actual values
    """
    
    print("\n" + "="*70)
    print(" "*10 + "LAP TIME PREDICTOR - YEAR-BY-YEAR TRAINING")
    print("="*70)
    
    # Check GPU availability
    print("\n🔧 Checking GPU availability...")
    gpu_info = check_gpu_availability()
    print(f"   CUDA Available: {gpu_info['cuda_available']}")
    if gpu_info['cuda_available']:
        print(f"   CUDA Version: {gpu_info['cuda_version']}")
        print(f"   Device Count: {gpu_info['device_count']}")
        print(f"   Device Name: {gpu_info['device_name']}")
    else:
        print(f"   ⚠️  GPU not available - using CPU for training")
    
    # Load dataset
    print("\n📂 Loading dataset...")
    try:
        df = pd.read_csv('../features_dataset.csv')
    except FileNotFoundError:
        print("❌ Error: features_dataset.csv not found")
        print("   Please ensure you're running from the models/ directory")
        return
    
    print(f"✅ Loaded {len(df)} rows")
    print(f"   Available years: {sorted(df['Year'].unique())}")
    
    # Get available years
    available_years = sorted(df['Year'].unique())
    if len(available_years) < 2:
        print("❌ Error: Need at least 2 years of data")
        return
    
    # Strategy: Use all years except last one for training
    training_years = available_years[:-1]
    test_year = available_years[-1]
    
    print(f"\n{'='*70}")
    print(f"📊 TRAINING STRATEGY")
    print(f"{'='*70}")
    print(f"Training years: {training_years}")
    print(f"Test year: {test_year}")
    
    # Step 1: Train model on combined historical data
    print(f"\n{'='*70}")
    print(f"🏎️  STEP 1: TRAINING ON COMBINED HISTORICAL DATA")
    print(f"{'='*70}")
    
    predictor = LapTimePredictor(year=None)
    train_metrics = predictor.train_on_multiple_years(df, years=training_years)
    
    # Save the model
    model_path = f'trained_models/lap_time_predictor_{min(training_years)}_{max(training_years)}.pkl'
    predictor.save_model(model_path)
    
    # Step 2: Evaluate on each year separately to see performance progression
    print(f"\n{'='*70}")
    print(f"📊 STEP 2: YEAR-BY-YEAR EVALUATION ON TRAINING DATA")
    print(f"{'='*70}")
    
    eval_results = []
    for year in training_years:
        result = predictor.evaluate_on_year(df, year)
        eval_results.append(result)
    
    # Step 3: Test on future year
    print(f"\n{'='*70}")
    print(f"🎯 STEP 3: EVALUATING ON TEST YEAR {test_year}")
    print(f"{'='*70}")
    
    test_result = predictor.evaluate_on_year(df, test_year)
    eval_results.append(test_result)
    
    # Step 4: Detailed analysis
    print(f"\n{'='*70}")
    print(f"📈 DETAILED ANALYSIS ON {test_year}")
    print(f"{'='*70}")
    
    # Get 2024 data
    df_test = df[df['Year'] == test_year].copy()
    available_features = [col for col in predictor.feature_columns if col in df_test.columns]
    df_test_clean = df_test[available_features + [predictor.target]].dropna()
    
    # Remove rows with unknown drivers
    if 'driver_code' in df_test_clean.columns and 'driver_code' in predictor.label_encoders:
        known_drivers = set(predictor.label_encoders['driver_code'].classes_)
        unknown_mask = ~df_test_clean['driver_code'].isin(known_drivers)
        unknown_count = unknown_mask.sum()
        if unknown_count > 0:
            print(f"⚠️  Removing {unknown_count} rows with unknown drivers")
            df_test_clean = df_test_clean[~unknown_mask]
    
    X_test = df_test_clean[available_features].copy()
    y_test = df_test_clean[predictor.target]
    
    # Make predictions with details
    predictions = predictor.predict(X_test)
    errors = np.abs(predictions - y_test.values)
    
    print(f"\nPrediction Statistics:")
    print(f"  Total Predictions: {len(predictions)}")
    print(f"  Mean Error: {errors.mean():.3f} seconds")
    print(f"  Std Dev: {errors.std():.3f} seconds")
    print(f"  Median Error: {np.median(errors):.3f} seconds")
    print(f"  Min Error: {errors.min():.3f} seconds")
    print(f"  Max Error: {errors.max():.3f} seconds")
    
    # Accuracy buckets
    print(f"\nAccuracy Buckets:")
    print(f"  Within 0.5s: {(errors < 0.5).sum() / len(errors) * 100:.1f}%")
    print(f"  Within 1.0s: {(errors < 1.0).sum() / len(errors) * 100:.1f}%")
    print(f"  Within 1.5s: {(errors < 1.5).sum() / len(errors) * 100:.1f}%")
    print(f"  Within 2.0s: {(errors < 2.0).sum() / len(errors) * 100:.1f}%")
    
    # Show sample predictions
    print(f"\nSample Predictions (first 5):")
    print(f"{'Actual':<10} {'Predicted':<12} {'Error':<10}")
    print(f"{'-'*32}")
    for i in range(min(5, len(predictions))):
        print(f"{y_test.values[i]:<10.3f} {predictions[i]:<12.3f} {errors[i]:<10.3f}")
    
    # Step 5: Summary
    print(f"\n{'='*70}")
    print(f"📊 SUMMARY")
    print(f"{'='*70}")
    
    results_df = pd.DataFrame(eval_results)
    print(f"\nEvaluation Results:")
    print(results_df.to_string(index=False))
    
    print(f"\n✅ Model successfully trained and evaluated!")
    print(f"   Model saved to: {model_path}")
    
    print(f"\n{'='*70}\n")
    
    return predictor, eval_results


if __name__ == "__main__":
    predictor, results = main()