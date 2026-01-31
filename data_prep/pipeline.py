"""
Data Pipeline for F1 ML Project - Phase 1
Runs full data loading, validation, feature engineering, and dataset generation
"""

import pandas as pd
import sys
from pathlib import Path
from data_loader import F1DataLoader
from data_validation import F1DataValidator
from feature_engineering import F1FeatureEngineer


def generate_cleaned_dataset(loader: F1DataLoader, validator: F1DataValidator) -> pd.DataFrame:
    """
    Generate ML-ready cleaned dataset with referential integrity
    
    Args:
        loader: Data loader instance
        validator: Data validator instance
        
    Returns:
        Cleaned dataset ready for ML
    """
    print("\n" + "="*70)
    print("GENERATING CLEANED DATASET")
    print("="*70)
    
    # Create unified view
    cleaned = loader.create_unified_race_view()
    
    # Get integrity issues from validation
    integrity_issues = validator.validation_report.get('referential_integrity', {})
    
    # Remove rows with integrity issues
    if integrity_issues:
        print(f"\n⚠ Removing {sum(len(v) for v in integrity_issues.values())} rows with referential integrity issues")
        for issue_type, indices in integrity_issues.items():
            cleaned = cleaned.drop(cleaned.index[indices], errors='ignore')
    
    # Handle missing values
    print(f"\nHandling missing values...")
    missing_info = validator.validation_report.get('missing_values', {})
    
    # For race_entries derived data, drop rows with missing critical fields
    critical_cols = ['driver_id', 'team_id', 'gp_id', 'circuit_id', 'season_id']
    initial_rows = len(cleaned)
    cleaned = cleaned.dropna(subset=critical_cols, how='any')
    print(f"  Removed {initial_rows - len(cleaned)} rows with missing critical values")
    
    # Forward fill for temperature and other optional fields
    numeric_fill_cols = ['air_temp', 'track_temp']
    for col in numeric_fill_cols:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].fillna(cleaned[col].median())
    
    # Fill categorical weather with mode
    if 'weather' in cleaned.columns:
        cleaned['weather'] = cleaned['weather'].fillna(cleaned['weather'].mode()[0] if not cleaned['weather'].mode().empty else 'Unknown')
    
    # Remove duplicates
    initial_rows = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    print(f"  Removed {initial_rows - len(cleaned)} duplicate rows")
    
    # Data type optimization
    print(f"\nOptimizing data types...")
    for col in cleaned.columns:
        if cleaned[col].dtype == 'float64':
            # Try to convert to int if no decimals
            if cleaned[col].dropna().apply(lambda x: x == int(x)).all():
                cleaned[col] = cleaned[col].fillna(-1).astype(int)
        elif cleaned[col].dtype == 'object':
            # Convert low-cardinality strings to category
            if cleaned[col].nunique() < 50:
                cleaned[col] = cleaned[col].astype('category')
    
    # Final statistics
    print(f"\n{'='*70}")
    print(f"CLEANED DATASET SUMMARY")
    print(f"{'='*70}")
    print(f"Shape: {cleaned.shape[0]} rows × {cleaned.shape[1]} columns")
    print(f"Memory usage: {cleaned.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    print(f"\nColumn breakdown:")
    print(f"  Numeric: {len(cleaned.select_dtypes(include=['number']).columns)}")
    print(f"  Categorical: {len(cleaned.select_dtypes(include=['category']).columns)}")
    print(f"  String: {len(cleaned.select_dtypes(include=['object']).columns)}")
    print(f"  DateTime: {len(cleaned.select_dtypes(include=['datetime']).columns)}")
    
    print(f"\nColumns in cleaned dataset:")
    for col in cleaned.columns:
        print(f"  - {col} ({cleaned[col].dtype})")
    
    return cleaned


def generate_features_dataset(engineer: F1FeatureEngineer, cleaned: pd.DataFrame) -> pd.DataFrame:
    """
    Generate comprehensive feature dataset for ML training
    
    Args:
        engineer: Feature engineer instance
        cleaned: Cleaned dataset
        
    Returns:
        Feature-rich dataset for ML
    """
    print("\n" + "="*70)
    print("GENERATING FEATURES DATASET")
    print("="*70)
    
    # Build features
    features = engineer.build_unified_feature_set()
    
    # Ensure we only use entries from cleaned dataset
    valid_entries = set(cleaned['entry_id'].dropna().unique())
    features = features[features['entry_id'].isin(valid_entries)].copy()
    
    # Fill NaN values strategically
    print(f"\nHandling NaN values in features...")
    
    # Numeric columns - fill with median
    numeric_cols = features.select_dtypes(include=['float64', 'int64']).columns
    for col in numeric_cols:
        if features[col].isnull().any():
            median_val = features[col].median()
            features[col] = features[col].fillna(median_val)
    
    # Fill categorical columns - fill with 'Unknown'
    object_cols = features.select_dtypes(include=['object']).columns
    for col in object_cols:
        if features[col].isnull().any():
            features[col] = features[col].fillna('Unknown')
    
    # Clean up duplicate columns from multiple merges
    print(f"Cleaning up duplicate columns...")
    cols_to_drop = []
    for col in features.columns:
        if col.endswith('_x') or col.endswith('_y'):
            cols_to_drop.append(col)
    if cols_to_drop:
        features = features.drop(columns=cols_to_drop)
        print(f"  Removed {len(cols_to_drop)} duplicate columns")
    
    # Create additional derived features
    print(f"Creating derived features...")
    
    # Performance ratio (qual vs race)
    if 'grid_position' in features.columns:
        features['avg_position_vs_grid'] = (features.get('avg_position', 0) / 
                                           (features['grid_position'] + 1)).fillna(1.0)
    
    # Pit stop efficiency
    if 'num_pit_stops' in features.columns and 'total_laps_completed' in features.columns:
        features['pit_stops_per_lap'] = (features['num_pit_stops'] / 
                                        (features['total_laps_completed'] + 1)).fillna(0)
    
    # Temperature severity
    if 'track_temp' in features.columns:
        features['temp_extreme'] = (features['track_temp'] - features['track_temp'].mean()).abs()
    
    # Final statistics
    print(f"\n{'='*70}")
    print(f"FEATURES DATASET SUMMARY")
    print(f"{'='*70}")
    print(f"Shape: {features.shape[0]} rows × {features.shape[1]} columns")
    print(f"Memory usage: {features.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    print(f"\nMissing values after feature engineering:")
    missing = features.isnull().sum()
    if missing.sum() > 0:
        for col, count in missing[missing > 0].items():
            pct = count / len(features) * 100
            print(f"  - {col}: {count} ({pct:.2f}%)")
    else:
        print("  ✓ No missing values")
    
    print(f"\nFeature categories:")
    summary = engineer.get_feature_summary()
    for category, cols in summary.items():
        available = [c for c in cols if c in features.columns]
        print(f"  {category}: {len(available)}/{len(cols)} features available")
    
    return features


def main():
    """Main pipeline execution"""
    
    print("\n" + "="*70)
    print(" "*15 + "F1 ML PIPELINE - PHASE 1")
    print(" "*10 + "Data Preparation & Feature Engineering")
    print("="*70)
    
    try:
        # Step 1: Load data
        print("\nSTEP 1: Loading Data")
        print("-"*70)
        loader = F1DataLoader("normalized_data")
        
        # Step 2: Validate data
        print("\nSTEP 2: Validating Data")
        print("-"*70)
        validator = F1DataValidator(loader)
        validation_report = validator.run_full_validation()
        
        # Step 3: Generate cleaned dataset
        print("\nSTEP 3: Generating Cleaned Dataset")
        print("-"*70)
        cleaned = generate_cleaned_dataset(loader, validator)
        cleaned_path = "cleaned_dataset.csv"
        cleaned.to_csv(cleaned_path, index=False)
        print(f"\n✓ Saved cleaned dataset to: {cleaned_path}")
        
        # Step 4: Feature engineering
        print("\nSTEP 4: Feature Engineering")
        print("-"*70)
        engineer = F1FeatureEngineer(loader)
        
        # Step 5: Generate features dataset
        print("\nSTEP 5: Generating Features Dataset")
        print("-"*70)
        features = generate_features_dataset(engineer, cleaned)
        features_path = "features_dataset.csv"
        features.to_csv(features_path, index=False)
        print(f"\n✓ Saved features dataset to: {features_path}")
        
        # Summary
        print("\n" + "="*70)
        print("PIPELINE EXECUTION SUMMARY")
        print("="*70)
        print(f"\n✓ All steps completed successfully!")
        print(f"\nOutputs generated:")
        print(f"  1. cleaned_dataset.csv - {cleaned.shape[0]} rows × {cleaned.shape[1]} columns")
        print(f"  2. features_dataset.csv - {features.shape[0]} rows × {features.shape[1]} columns")
        print(f"\nYou can now proceed with:")
        print(f"  - Feature selection and dimensionality reduction")
        print(f"  - Model training and hyperparameter tuning")
        print(f"  - Cross-validation and performance evaluation")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Pipeline failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
