"""
Diagnostic Script: Find Missing Rows
=====================================
This script investigates why 2 rows are being lost in the merge.
"""

import pandas as pd

def investigate_missing_rows():
    """Find which entry_ids exist in features but not in lap_times"""
    
    print("\n" + "="*80)
    print("INVESTIGATING MISSING ROWS")
    print("="*80)
    
    # Load datasets
    print("\n📖 Loading datasets...")
    features_df = pd.read_csv('features_dataset.csv')
    lap_times = pd.read_csv('normalized_data/lap_times.csv')
    
    print(f"   Features: {len(features_df)} rows, {features_df['entry_id'].nunique()} unique entry_ids")
    print(f"   Lap times: {len(lap_times)} rows, {lap_times['entry_id'].nunique()} unique entry_ids")
    
    # Find entry_ids in features
    features_entry_ids = set(features_df['entry_id'].unique())
    lap_times_entry_ids = set(lap_times['entry_id'].unique())
    
    # Find the difference
    missing_in_laps = features_entry_ids - lap_times_entry_ids
    missing_in_features = lap_times_entry_ids - features_entry_ids
    
    print(f"\n🔍 Analysis:")
    print(f"   Entry IDs in features but NOT in lap_times: {len(missing_in_laps)}")
    print(f"   Entry IDs in lap_times but NOT in features: {len(missing_in_features)}")
    
    if missing_in_laps:
        print(f"\n⚠️  These entry_ids are in features_dataset but have NO lap time data:")
        print(f"   {sorted(list(missing_in_laps))}")
        
        # Show details
        print(f"\n   Details of entries without lap times:")
        missing_df = features_df[features_df['entry_id'].isin(missing_in_laps)]
        print(missing_df[['entry_id', 'driver_code', 'driver_number', 'gp_name', 
                         'Year', 'grid_position', 'team_name']].to_string())
        
        print(f"\n❓ Possible reasons:")
        print(f"   1. Drivers who DNS (Did Not Start) - qualified but didn't race")
        print(f"   2. Drivers who DNF'd on lap 0 (formation lap crash)")
        print(f"   3. Data collection error in lap_times.csv")
        print(f"   4. Duplicate entry_ids in features_dataset")
    
    if missing_in_features:
        print(f"\n⚠️  These entry_ids are in lap_times but NOT in features:")
        print(f"   {sorted(list(missing_in_features))}")
    
    # Check if features has duplicates
    print(f"\n🔍 Checking for duplicate entry_ids in features_dataset...")
    duplicates = features_df[features_df.duplicated(subset=['entry_id'], keep=False)]
    if len(duplicates) > 0:
        print(f"   ⚠️  Found {len(duplicates)} duplicate entries!")
        print(duplicates[['entry_id', 'driver_code', 'gp_name', 'Year']].to_string())
    else:
        print(f"   ✅ No duplicates found")
    
    # Recommended action
    print(f"\n" + "="*80)
    print("RECOMMENDED ACTION")
    print("="*80)
    if missing_in_laps:
        print(f"""
The {len(missing_in_laps)} missing entry_ids likely represent drivers who:
- Qualified but didn't start the race (DNS)
- Crashed before completing a lap
- Have missing lap time data

OPTIONS:
1. Keep these rows with final_position = NaN (handle in modeling)
2. Remove these rows (cleaner dataset, lose 2 data points)
3. Investigate raw data to see if lap times exist elsewhere

For Phase 1, I recommend OPTION 1: Keep rows with NaN final_position.
We can filter them out during model training if needed.
""")
    
    return missing_in_laps, missing_in_features


if __name__ == "__main__":
    missing_in_laps, missing_in_features = investigate_missing_rows()
    
    print(f"\n" + "="*80)
    print(f"✅ Diagnostic complete")
    print(f"="*80)