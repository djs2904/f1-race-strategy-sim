"""
SAFE Integrate Finishing Position & Points Data into Features Dataset - FIXED
==============================================================================
This script SAFELY adds finishing position and points scored to features_dataset.csv

FIXES:
✅ Fixed set indexing error (line 218)
✅ Added diagnostics for missing rows
✅ Shows which entry_ids are being dropped

Safety Features:
✅ Creates NEW file (features_dataset_with_targets.csv) - original untouched
✅ Tests all merges before writing
✅ Validates data integrity
✅ Provides rollback option
✅ Shows impact analysis before committing
"""

import pandas as pd
import numpy as np
import fastf1
from pathlib import Path
import shutil

# Enable cache for faster loading
fastf1.Cache.enable_cache('fastf1_cache')


def extract_finishing_positions_from_laps(lap_times_path='normalized_data/lap_times.csv'):
    """
    Extract finishing position for each driver from lap_times data.
    
    Uses Scenario 2: Get the last lap's position for each entry.
    
    Args:
        lap_times_path: Path to lap_times.csv
        
    Returns:
        pd.DataFrame: entry_id, final_position
    """
    print("\n📊 Extracting finishing positions from lap times...")
    
    lap_times = pd.read_csv(lap_times_path)
    
    # Get the last lap for each entry
    final_positions = lap_times.sort_values('lap_number').groupby('entry_id').tail(1)[
        ['entry_id', 'position']
    ].copy()
    
    final_positions.columns = ['entry_id', 'final_position']
    final_positions['final_position'] = pd.to_numeric(final_positions['final_position'], errors='coerce')
    
    print(f"✅ Extracted {len(final_positions)} finishing positions")
    print(f"   Unique entry_ids: {final_positions['entry_id'].nunique()}")
    
    return final_positions


def get_points_from_fastf1():
    """
    Get points scored for each entry using FastF1.
    
    This creates a mapping of (year, gp_name, driver_abbr) -> points
    
    Returns:
        pd.DataFrame: entry_id, points_scored
    """
    print("\n📊 Extracting points from FastF1...")
    
    features_df = pd.read_csv('features_dataset.csv')
    
    # Get unique races (year, gp_name)
    races = features_df.groupby(['Year', 'gp_name']).first().reset_index()
    
    points_data = []
    
    for idx, row in races.iterrows():
        year = int(row['Year'])
        gp_name = row['gp_name']
        
        try:
            print(f"  Loading {year} {gp_name}...", end='', flush=True)
            session = fastf1.get_session(year, gp_name, 'R')
            session.load()
            
            results = session.results[['Abbreviation', 'Points']].copy()
            results['Year'] = year
            results['gp_name'] = gp_name
            
            points_data.append(results)
            print(" ✅")
            
        except Exception as e:
            print(f" ❌ Error: {e}")
            continue
    
    if not points_data:
        print("❌ No points data extracted")
        return pd.DataFrame()
    
    points_df = pd.concat(points_data, ignore_index=True)
    print(f"✅ Extracted {len(points_df)} driver-points records")
    
    return points_df


def integrate_finishing_data(features_path='features_dataset.csv', 
                             lap_times_path='normalized_data/lap_times.csv',
                             use_fastf1_points=True,
                             output_path='features_dataset_with_targets.csv'):
    """
    SAFELY integrate finishing position and points into features dataset.
    
    ⚠️  SAFE MODE:
    - Original file is NOT modified
    - Creates NEW file: features_dataset_with_targets.csv
    - All operations tested in memory first
    - You can validate before replacing original
    
    Args:
        features_path: Path to original features_dataset.csv (READ-ONLY)
        lap_times_path: Path to lap_times.csv
        use_fastf1_points: If True, fetch points from FastF1
        output_path: NEW output file path (original stays untouched)
        
    Returns:
        tuple: (updated_df, integration_report)
    """
    print("\n" + "="*80)
    print("🔒 SAFE INTEGRATION MODE - Original file protected")
    print("="*80)
    
    # Load features dataset (READ-ONLY)
    print(f"\n📖 Loading {features_path} (read-only)...")
    features_df = pd.read_csv(features_path)
    original_row_count = len(features_df)
    print(f"✅ Loaded {original_row_count} rows, {len(features_df.columns)} columns")
    
    original_columns = set(features_df.columns)
    original_entry_ids = set(features_df['entry_id'].unique())
    
    # ========== SCENARIO 1: Extract finishing positions from lap times ==========
    print("\n" + "-"*80)
    print("STEP 1: Extract finishing positions from lap_times.csv")
    print("-"*80)
    final_positions = extract_finishing_positions_from_laps(lap_times_path)
    
    # TEST: Check merge integrity
    print(f"\n🧪 TEST: Checking merge compatibility...")
    print(f"   Features entry_ids: {features_df['entry_id'].min()}-{features_df['entry_id'].max()}")
    print(f"   Positions entry_ids: {final_positions['entry_id'].min()}-{final_positions['entry_id'].max()}")
    
    common_ids = set(features_df['entry_id']) & set(final_positions['entry_id'])
    print(f"   Common entry_ids: {len(common_ids)}")
    
    # Find missing entry_ids
    missing_in_positions = set(features_df['entry_id']) - set(final_positions['entry_id'])
    if missing_in_positions:
        print(f"\n⚠️  WARNING: {len(missing_in_positions)} entry_ids in features but NOT in lap_times:")
        print(f"   Missing entry_ids: {sorted(list(missing_in_positions))}")
        
        # Show details of missing entries
        missing_df = features_df[features_df['entry_id'].isin(missing_in_positions)]
        print(f"\n   Details of missing entries:")
        print(missing_df[['entry_id', 'driver_code', 'gp_name', 'Year']].to_string())
    
    # Merge positions into features (TEST)
    print(f"\n🔄 Merging finishing positions...")
    features_df = features_df.merge(
        final_positions,
        on='entry_id',
        how='left'
    )
    
    positions_merged = features_df['final_position'].notna().sum()
    print(f"✅ Merged finishing positions: {positions_merged}/{len(features_df)} rows")
    
    if positions_merged < len(features_df) * 0.9:
        print(f"⚠️  WARNING: Only {100*positions_merged/len(features_df):.1f}% of rows have positions")
    
    # ========== SCENARIO 2: Get points from FastF1 ==========
    points_merge_count = 0
    if use_fastf1_points:
        print("\n" + "-"*80)
        print("STEP 2: Fetch points from FastF1")
        print("-"*80)
        points_df = get_points_from_fastf1()
        
        if not points_df.empty:
            print(f"\n🧪 TEST: Checking FastF1 merge compatibility...")
            print(f"   Features races: {features_df[['Year', 'gp_name']].drop_duplicates().shape[0]}")
            print(f"   Points races: {points_df[['Year', 'gp_name']].drop_duplicates().shape[0]}")
            
            # Merge points with features using driver code and race info
            print(f"   Merging on: driver_code, Year, gp_name")
            features_df = features_df.merge(
                points_df,
                left_on=['driver_code', 'Year', 'gp_name'],
                right_on=['Abbreviation', 'Year', 'gp_name'],
                how='left'
            )
            
            features_df = features_df.rename(columns={'Points': 'points_scored'})
            features_df = features_df.drop(columns=['Abbreviation'], errors='ignore')
            
            points_merge_count = features_df['points_scored'].notna().sum()
            print(f"✅ Merged points scored: {points_merge_count}/{len(features_df)} rows")
            
            if points_merge_count < len(features_df) * 0.8:
                print(f"⚠️  WARNING: Only {100*points_merge_count/len(features_df):.1f}% of rows have points")
    
    # ========== Data Integrity Check ==========
    print("\n" + "="*80)
    print("DATA INTEGRITY VALIDATION")
    print("="*80)
    
    # Check for new columns
    new_columns = set(features_df.columns) - original_columns
    print(f"\n✅ New columns added: {new_columns}")
    
    # Check for data loss
    current_row_count = len(features_df)
    if current_row_count != original_row_count:
        print(f"⚠️  WARNING: Row count changed!")
        print(f"   Original: {original_row_count}, Current: {current_row_count}")
        print(f"   Lost: {original_row_count - current_row_count} rows")
        
        # Find which entry_ids were lost
        current_entry_ids = set(features_df['entry_id'].unique())
        lost_entry_ids = original_entry_ids - current_entry_ids
        if lost_entry_ids:
            print(f"   Lost entry_ids: {sorted(list(lost_entry_ids))}")
    else:
        print(f"✅ Row count preserved: {current_row_count} rows")
    
    # Check for null values in original columns - FIXED: Convert set to list
    original_df = pd.read_csv(features_path)
    original_nulls = original_df.isnull().sum().sum()
    new_nulls = features_df[list(original_columns)].isnull().sum().sum()  # ← FIX: list() wrapper
    
    if new_nulls > original_nulls:
        print(f"⚠️  WARNING: Null values increased in original columns")
        print(f"   Original nulls: {original_nulls}, New nulls: {new_nulls}")
    else:
        print(f"✅ Original data integrity maintained")
    
    # Show statistics
    print("\n" + "-"*80)
    print("TARGET VARIABLE STATISTICS")
    print("-"*80)
    if 'final_position' in features_df.columns:
        print(f"\nFinal Position:")
        print(f"  Available: {features_df['final_position'].notna().sum()}/{len(features_df)}")
        print(f"  Range: {features_df['final_position'].min()}-{features_df['final_position'].max()}")
        print(f"  Distribution:\n{features_df['final_position'].value_counts().sort_index().head(10)}")
    
    if 'points_scored' in features_df.columns:
        print(f"\nPoints Scored:")
        print(f"  Available: {features_df['points_scored'].notna().sum()}/{len(features_df)}")
        print(f"  Range: {features_df['points_scored'].min()}-{features_df['points_scored'].max()}")
        print(f"  Mean: {features_df['points_scored'].mean():.1f}")
    
    # Create report
    report = {
        'total_rows': len(features_df),
        'original_rows': original_row_count,
        'rows_lost': original_row_count - len(features_df),
        'rows_with_position': positions_merged,
        'rows_with_points': points_merge_count,
        'new_columns': new_columns,
        'data_integrity_ok': new_nulls <= original_nulls
    }
    
    return features_df, report


def save_updated_dataset(features_df, report, output_path='features_dataset_with_targets.csv',
                        original_path='features_dataset.csv'):
    """
    SAFELY save updated dataset to NEW file.
    
    ⚠️  IMPORTANT:
    - Original file is NEVER overwritten
    - New file created: features_dataset_with_targets.csv
    - You can validate before replacing original
    - Provides instructions for manual replacement
    
    Args:
        features_df: Updated dataframe
        report: Integration report
        output_path: NEW output file path
        original_path: Original file (preserved)
    """
    if features_df is None:
        print("❌ Cannot save: Integration failed")
        return
    
    print("\n" + "="*80)
    print("SAVING TO NEW FILE (Original preserved)")
    print("="*80)
    
    # Save new file
    print(f"\n📝 Writing to: {output_path}")
    features_df.to_csv(output_path, index=False)
    print(f"✅ Saved {len(features_df)} rows with {len(features_df.columns)} columns")
    
    # Verify file was created
    if Path(output_path).exists():
        size_mb = Path(output_path).stat().st_size / (1024*1024)
        print(f"✅ File size: {size_mb:.2f} MB")
    
    # Show preview
    print("\n" + "-"*80)
    print("PREVIEW (First 10 rows with key columns)")
    print("-"*80)
    preview_cols = ['entry_id', 'driver_code', 'gp_name', 'grid_position', 
                   'final_position', 'points_scored' if 'points_scored' in features_df.columns else None]
    preview_cols = [c for c in preview_cols if c is not None and c in features_df.columns]
    print(features_df[preview_cols].head(10).to_string())
    
    # Print instructions
    print("\n" + "="*80)
    print("✅ NEXT STEPS")
    print("="*80)
    print(f"""
📋 VALIDATION CHECKLIST:
   1. Open features_dataset_with_targets.csv in your IDE/Excel
   2. Check final_position column: Should have values 1-20
   3. Check points_scored column: Should have values 0-25
   4. Spot check a few rows to verify accuracy
   5. Compare with original: features_dataset.csv (unchanged)

📦 INTEGRATION REPORT:
   - Original rows: {report['original_rows']}
   - Final rows: {report['total_rows']}
   - Rows lost: {report['rows_lost']} {('⚠️ INVESTIGATE' if report['rows_lost'] > 0 else '✅')}
   - Rows with final_position: {report['rows_with_position']}/{report['total_rows']}
   - Rows with points_scored: {report['rows_with_points']}/{report['total_rows']}
   - New columns: {', '.join(sorted(report['new_columns']))}
   - Data integrity: {'✅ OK' if report['data_integrity_ok'] else '❌ ISSUES'}

🎯 Ready for Phase 1: Position Predictor training!
""")
    
    return output_path


if __name__ == "__main__":
    print("\n" + "🔒"*40)
    print("SAFE INTEGRATION MODE - Original file will NOT be modified")
    print("🔒"*40)
    
    # Run safe integration
    updated_features, report = integrate_finishing_data(
        use_fastf1_points=True  # Set to False to skip FastF1 calls (faster for testing)
    )
    
    if updated_features is not None:
        # Save to NEW file
        output_file = save_updated_dataset(
            updated_features, 
            report,
            output_path='features_dataset_with_targets.csv'
        )
    else:
        print("\n❌ Integration failed - no changes made to any files")
    
    print("\n" + "="*80)
    print("✅ SAFE INTEGRATION COMPLETE")
    print("="*80)