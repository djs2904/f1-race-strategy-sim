import pandas as pd
import os

# Check all CSV files in normalized_data
csv_files = [
    'race_entries.csv',
    'driver_seasons.csv',
    'drivers.csv',
    'grand_prix.csv',
    'seasons.csv',
    'circuits.csv',
    'teams.csv',
    'lap_times.csv',
    'pit_stops.csv',
    'stints.csv'
]

print("="*80)
print("CSV STRUCTURE CHECK")
print("="*80)

for filename in csv_files:
    filepath = f'normalized_data/{filename}'
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        print(f"\n{filename}:")
        print(f"  Shape: {df.shape[0]} rows × {df.shape[1]} columns")
        print(f"  Columns: {df.columns.tolist()}")
        if df.shape[0] > 0:
            print(f"  First row: {df.iloc[0].to_dict()}")
    else:
        print(f"\n{filename}: NOT FOUND")
