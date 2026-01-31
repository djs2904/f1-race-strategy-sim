import pandas as pd
import numpy as np
from pathlib import Path

# Read the original CSV
print("Reading original CSV file...")
df = pd.read_csv('/Users/devshah/Downloads/f1 1.18.48 PM/f1_race_data_complete.csv')
print(f"Total records: {len(df)}")

# Create output directory
output_dir = Path('normalized_data')
output_dir.mkdir(exist_ok=True)

# =============================================================================
# 1. SEASONS TABLE
# =============================================================================
print("\nCreating Seasons table...")
seasons_df = df[['Year']].drop_duplicates().sort_values('Year').reset_index(drop=True)
seasons_df['season_id'] = range(1, len(seasons_df) + 1)
seasons_df = seasons_df[['season_id', 'Year']]
seasons_df.to_csv(output_dir / 'seasons.csv', index=False)
print(f"Seasons: {len(seasons_df)} records")

# =============================================================================
# 2. CIRCUITS TABLE
# =============================================================================
print("\nCreating Circuits table...")
circuits_df = df[['Circuit']].drop_duplicates().sort_values('Circuit').reset_index(drop=True)
circuits_df['circuit_id'] = range(1, len(circuits_df) + 1)
circuits_df = circuits_df[['circuit_id', 'Circuit']]
circuits_df.columns = ['circuit_id', 'circuit_name']
circuits_df.to_csv(output_dir / 'circuits.csv', index=False)
print(f"Circuits: {len(circuits_df)} records")

# =============================================================================
# 3. TEAMS TABLE
# =============================================================================
print("\nCreating Teams table...")
teams_df = df[['Team']].drop_duplicates().sort_values('Team').reset_index(drop=True)
teams_df['team_id'] = range(1, len(teams_df) + 1)
teams_df = teams_df[['team_id', 'Team']]
teams_df.columns = ['team_id', 'team_name']
teams_df.to_csv(output_dir / 'teams.csv', index=False)
print(f"Teams: {len(teams_df)} records")

# =============================================================================
# 4. GRAND PRIX (RACES) TABLE
# =============================================================================
print("\nCreating Grand Prix table...")
# Merge with season_id and circuit_id
df_with_ids = df.merge(seasons_df, on='Year', how='left')
df_with_ids = df_with_ids.merge(circuits_df, left_on='Circuit', right_on='circuit_name', how='left')
df_with_ids = df_with_ids.merge(teams_df, left_on='Team', right_on='team_name', how='left')

# Create unique grand prix records
gp_cols = ['Year', 'GP_Name', 'Circuit', 'Air_Temp', 'Track_Temp', 'Weather']
grand_prix_df = df_with_ids[gp_cols + ['season_id', 'circuit_id']].drop_duplicates()

# Create round numbers per season
grand_prix_df = grand_prix_df.sort_values(['Year', 'GP_Name']).reset_index(drop=True)
grand_prix_df['round_number'] = grand_prix_df.groupby('Year').cumcount() + 1
grand_prix_df['gp_id'] = range(1, len(grand_prix_df) + 1)

grand_prix_df = grand_prix_df[[
    'gp_id', 'season_id', 'circuit_id', 'round_number', 
    'GP_Name', 'Air_Temp', 'Track_Temp', 'Weather'
]]
grand_prix_df.columns = [
    'gp_id', 'season_id', 'circuit_id', 'round_number',
    'gp_name', 'air_temp', 'track_temp', 'weather'
]
grand_prix_df.to_csv(output_dir / 'grand_prix.csv', index=False)
print(f"Grand Prix: {len(grand_prix_df)} records")

# =============================================================================
# 5. DRIVERS TABLE
# =============================================================================
print("\nCreating Drivers table...")
# Get unique driver records with their team per season
drivers_base = df_with_ids[['Driver_Code', 'Driver_Number']].drop_duplicates()
drivers_base['driver_id'] = range(1, len(drivers_base) + 1)
drivers_base = drivers_base[['driver_id', 'Driver_Code', 'Driver_Number']]
drivers_base.columns = ['driver_id', 'driver_code', 'driver_number']
drivers_base.to_csv(output_dir / 'drivers.csv', index=False)
print(f"Drivers: {len(drivers_base)} records")

# =============================================================================
# 6. DRIVER_SEASONS TABLE (Many-to-Many: Drivers and Teams per Season)
# =============================================================================
print("\nCreating Driver Seasons table...")
df_with_ids = df_with_ids.merge(drivers_base, left_on='Driver_Code', right_on='driver_code', how='left')
df_with_ids = df_with_ids.merge(
    grand_prix_df[['season_id', 'circuit_id', 'gp_name', 'gp_id']], 
    left_on=['season_id', 'circuit_id', 'GP_Name'],
    right_on=['season_id', 'circuit_id', 'gp_name'],
    how='left'
)

driver_seasons = df_with_ids[['driver_id', 'season_id', 'team_id']].drop_duplicates()
driver_seasons['driver_season_id'] = range(1, len(driver_seasons) + 1)
driver_seasons = driver_seasons[['driver_season_id', 'driver_id', 'season_id', 'team_id']]
driver_seasons.to_csv(output_dir / 'driver_seasons.csv', index=False)
print(f"Driver Seasons: {len(driver_seasons)} records")

# =============================================================================
# 7. RACE ENTRIES TABLE (Driver participation in specific GP)
# =============================================================================
print("\nCreating Race Entries table...")
race_entries = df_with_ids[[
    'gp_id', 'driver_id', 'team_id', 'Session', 'GridPosition'
]].drop_duplicates()

race_entries['entry_id'] = range(1, len(race_entries) + 1)
race_entries = race_entries[[
    'entry_id', 'gp_id', 'driver_id', 'team_id', 'Session', 'GridPosition'
]]
race_entries.columns = [
    'entry_id', 'gp_id', 'driver_id', 'team_id', 'session', 'grid_position'
]
race_entries.to_csv(output_dir / 'race_entries.csv', index=False)
print(f"Race Entries: {len(race_entries)} records")

# Merge entry_id back
df_with_ids = df_with_ids.merge(
    race_entries,
    left_on=['gp_id', 'driver_id', 'team_id', 'Session', 'GridPosition'],
    right_on=['gp_id', 'driver_id', 'team_id', 'session', 'grid_position'],
    how='left'
)

# =============================================================================
# 8. STINTS TABLE
# =============================================================================
print("\nCreating Stints table...")
stints = df_with_ids[[
    'entry_id', 'Stint_Number', 'Stint_Start_Lap', 'Tyre_Compound', 'Fresh_Tyre'
]].drop_duplicates()

stints['stint_id'] = range(1, len(stints) + 1)
stints = stints[[
    'stint_id', 'entry_id', 'Stint_Number', 'Stint_Start_Lap', 
    'Tyre_Compound', 'Fresh_Tyre'
]]
stints.columns = [
    'stint_id', 'entry_id', 'stint_number', 'stint_start_lap',
    'tyre_compound', 'fresh_tyre'
]
stints.to_csv(output_dir / 'stints.csv', index=False)
print(f"Stints: {len(stints)} records")

# Merge stint_id back
df_with_ids = df_with_ids.merge(
    stints,
    left_on=['entry_id', 'Stint_Number', 'Stint_Start_Lap', 'Tyre_Compound', 'Fresh_Tyre'],
    right_on=['entry_id', 'stint_number', 'stint_start_lap', 'tyre_compound', 'fresh_tyre'],
    how='left'
)

# =============================================================================
# 9. LAP TIMES TABLE (Main fact table)
# =============================================================================
print("\nCreating Lap Times table...")
lap_times = df_with_ids[[
    'entry_id', 'stint_id', 'Lap_Number', 'Position', 'Lap_Time',
    'Sector1_Time', 'Sector2_Time', 'Sector3_Time', 'Cumulative_Time',
    'Tyre_Life', 'Lap_In_Stint', 'Speed_FL', 'Speed_I1', 'Speed_I2', 'Speed_ST',
    'Track_Status', 'Is_Personal_Best', 'Deleted', 'Deleted_Reason',
    'Time_Delta_First_Lap_Stint', 'Degradation_Rate', 'Positions_Gained',
    'Gap_To_Leader'
]].copy()

lap_times['lap_id'] = range(1, len(lap_times) + 1)
lap_times = lap_times[[
    'lap_id', 'entry_id', 'stint_id', 'Lap_Number', 'Position', 'Lap_Time',
    'Sector1_Time', 'Sector2_Time', 'Sector3_Time', 'Cumulative_Time',
    'Tyre_Life', 'Lap_In_Stint', 'Speed_FL', 'Speed_I1', 'Speed_I2', 'Speed_ST',
    'Track_Status', 'Is_Personal_Best', 'Deleted', 'Deleted_Reason',
    'Time_Delta_First_Lap_Stint', 'Degradation_Rate', 'Positions_Gained',
    'Gap_To_Leader'
]]
lap_times.columns = [
    'lap_id', 'entry_id', 'stint_id', 'lap_number', 'position', 'lap_time',
    'sector1_time', 'sector2_time', 'sector3_time', 'cumulative_time',
    'tyre_life', 'lap_in_stint', 'speed_fl', 'speed_i1', 'speed_i2', 'speed_st',
    'track_status', 'is_personal_best', 'deleted', 'deleted_reason',
    'time_delta_first_lap_stint', 'degradation_rate', 'positions_gained',
    'gap_to_leader'
]
lap_times.to_csv(output_dir / 'lap_times.csv', index=False)
print(f"Lap Times: {len(lap_times)} records")

# =============================================================================
# 10. PIT STOPS TABLE
# =============================================================================
print("\nCreating Pit Stops table...")
pit_stops = df_with_ids[df_with_ids['Pit_Stop'] == True][[
    'entry_id', 'stint_id', 'Lap_Number', 'Pit_In_Time', 'Pit_Out_Time', 'Pit_Duration'
]].copy()

pit_stops['pit_stop_id'] = range(1, len(pit_stops) + 1)
pit_stops = pit_stops[[
    'pit_stop_id', 'entry_id', 'stint_id', 'Lap_Number',
    'Pit_In_Time', 'Pit_Out_Time', 'Pit_Duration'
]]
pit_stops.columns = [
    'pit_stop_id', 'entry_id', 'stint_id', 'lap_number',
    'pit_in_time', 'pit_out_time', 'pit_duration'
]
pit_stops.to_csv(output_dir / 'pit_stops.csv', index=False)
print(f"Pit Stops: {len(pit_stops)} records")

# =============================================================================
# Summary
# =============================================================================
print("\n" + "="*70)
print("NORMALIZATION COMPLETE!")
print("="*70)
print(f"\nGenerated tables:")
print(f"  1. seasons.csv          - {len(seasons_df):,} records")
print(f"  2. circuits.csv         - {len(circuits_df):,} records")
print(f"  3. teams.csv            - {len(teams_df):,} records")
print(f"  4. drivers.csv          - {len(drivers_base):,} records")
print(f"  5. grand_prix.csv       - {len(grand_prix_df):,} records")
print(f"  6. driver_seasons.csv   - {len(driver_seasons):,} records")
print(f"  7. race_entries.csv     - {len(race_entries):,} records")
print(f"  8. stints.csv           - {len(stints):,} records")
print(f"  9. lap_times.csv        - {len(lap_times):,} records")
print(f" 10. pit_stops.csv        - {len(pit_stops):,} records")
print(f"\nTotal original records: {len(df):,}")
print(f"Files saved to: {output_dir}")
