"""
F1 Race Strategy Simulator - Data Exploration Demo
===================================================
Simple demonstration of the normalized database structure
"""

import pandas as pd

print("="*70)
print("F1 RACE STRATEGY SIMULATOR - NORMALIZED DATA OVERVIEW")
print("="*70)

# Load all normalized tables
seasons = pd.read_csv('normalized_data/seasons.csv')
circuits = pd.read_csv('normalized_data/circuits.csv')
teams = pd.read_csv('normalized_data/teams.csv')
drivers = pd.read_csv('normalized_data/drivers.csv')
grand_prix = pd.read_csv('normalized_data/grand_prix.csv')
driver_seasons = pd.read_csv('normalized_data/driver_seasons.csv')
race_entries = pd.read_csv('normalized_data/race_entries.csv')
stints = pd.read_csv('normalized_data/stints.csv')
lap_times = pd.read_csv('normalized_data/lap_times.csv')
pit_stops = pd.read_csv('normalized_data/pit_stops.csv')

# =========================================================================
# 1. SHOW DATA OVERVIEW
# =========================================================================
print("\n1. DATABASE STRUCTURE OVERVIEW")
print("-" * 70)
print(f"Seasons:        {len(seasons):,} records")
print(f"Circuits:       {len(circuits):,} records")
print(f"Teams:          {len(teams):,} records")
print(f"Drivers:        {len(drivers):,} records")
print(f"Grand Prix:     {len(grand_prix):,} records")
print(f"Driver-Seasons: {len(driver_seasons):,} records")
print(f"Race Entries:   {len(race_entries):,} records")
print(f"Stints:         {len(stints):,} records")
print(f"Lap Times:      {len(lap_times):,} records")
print(f"Pit Stops:      {len(pit_stops):,} records")

# =========================================================================
# 2. SAMPLE REFERENCE DATA
# =========================================================================
print("\n2. AVAILABLE SEASONS")
print("-" * 70)
print(seasons.to_string(index=False))

print("\n3. AVAILABLE TEAMS (2021-2024)")
print("-" * 70)
print(teams.to_string(index=False))

print("\n4. SAMPLE CIRCUITS")
print("-" * 70)
print(circuits.head(10).to_string(index=False))

print("\n5. SAMPLE DRIVERS")
print("-" * 70)
print(drivers.head(10).to_string(index=False))

# =========================================================================
# 3. EXAMPLE: 2021 ABU DHABI GRAND PRIX ANALYSIS
# =========================================================================
print("\n" + "="*70)
print("EXAMPLE: 2021 ABU DHABI GRAND PRIX (The Famous Race!)")
print("="*70)

# Get the Grand Prix details
abu_dhabi_2021 = grand_prix.merge(seasons, on='season_id')
abu_dhabi_2021 = abu_dhabi_2021.merge(circuits, on='circuit_id')
abu_dhabi_2021 = abu_dhabi_2021[
    (abu_dhabi_2021['Year'] == 2021) & 
    (abu_dhabi_2021['gp_name'] == 'Abu Dhabi Grand Prix')
]

print("\n6. GRAND PRIX DETAILS")
print("-" * 70)
print(f"Race: {abu_dhabi_2021.iloc[0]['gp_name']}")
print(f"Circuit: {abu_dhabi_2021.iloc[0]['circuit_name']}")
print(f"Round: {abu_dhabi_2021.iloc[0]['round_number']}")
print(f"Season: {abu_dhabi_2021.iloc[0]['Year']}")
print(f"Air Temperature: {abu_dhabi_2021.iloc[0]['air_temp']:.1f}°C")
print(f"Track Temperature: {abu_dhabi_2021.iloc[0]['track_temp']:.1f}°C")
print(f"Weather: {abu_dhabi_2021.iloc[0]['weather']}")

# Get race entries
gp_id = abu_dhabi_2021.iloc[0]['gp_id']
race_entries_abu = race_entries[
    (race_entries['gp_id'] == gp_id) & 
    (race_entries['session'] == 'R')
]
race_entries_abu = race_entries_abu.merge(drivers, on='driver_id')
race_entries_abu = race_entries_abu.merge(teams, on='team_id')
race_entries_abu = race_entries_abu.sort_values('grid_position')

print("\n7. STARTING GRID (RACE SESSION)")
print("-" * 70)
print(race_entries_abu[['grid_position', 'driver_code', 'driver_number', 'team_name']].to_string(index=False))

# =========================================================================
# 4. TYRE STRATEGY ANALYSIS
# =========================================================================
print("\n8. TYRE STRATEGIES USED IN RACE")
print("-" * 70)

# Get all stints for this race
entry_ids = race_entries_abu['entry_id'].tolist()
race_stints = stints[stints['entry_id'].isin(entry_ids)]
race_stints = race_stints.merge(
    race_entries_abu[['entry_id', 'driver_code']], 
    on='entry_id'
)

# Calculate stint lengths
stint_lengths = lap_times[
    (lap_times['stint_id'].isin(race_stints['stint_id'])) &
    (lap_times['deleted'] == False)
].groupby('stint_id')['lap_in_stint'].max().reset_index()
stint_lengths.columns = ['stint_id', 'stint_length']

race_stints = race_stints.merge(stint_lengths, on='stint_id', how='left')
race_stints = race_stints.sort_values(['driver_code', 'stint_number'])

print(race_stints[[
    'driver_code', 'stint_number', 'tyre_compound', 
    'fresh_tyre', 'stint_start_lap', 'stint_length'
]].head(20).to_string(index=False))

# =========================================================================
# 5. PIT STOP ANALYSIS
# =========================================================================
print("\n9. PIT STOP STATISTICS")
print("-" * 70)

race_pit_stops = pit_stops[pit_stops['entry_id'].isin(entry_ids)]
race_pit_stops = race_pit_stops.merge(
    race_entries_abu[['entry_id', 'driver_code', 'team_name']], 
    on='entry_id'
)

pit_summary = race_pit_stops.groupby('team_name').agg({
    'pit_duration': ['count', 'mean', 'min', 'max']
}).round(3)
pit_summary.columns = ['Total Stops', 'Avg Duration', 'Fastest', 'Slowest']
pit_summary = pit_summary.sort_values('Avg Duration')

print(pit_summary.to_string())

# =========================================================================
# 6. LAP TIME ANALYSIS
# =========================================================================
print("\n10. FASTEST LAPS IN RACE")
print("-" * 70)

race_laps = lap_times[
    (lap_times['entry_id'].isin(entry_ids)) &
    (lap_times['deleted'] == False) &
    (lap_times['lap_time'].notna())
].copy()

race_laps = race_laps.merge(
    race_entries_abu[['entry_id', 'driver_code', 'team_name']], 
    on='entry_id'
)

fastest_laps = race_laps.nsmallest(10, 'lap_time')

print(fastest_laps[[
    'driver_code', 'team_name', 'lap_number', 
    'lap_time', 'position'
]].to_string(index=False))

# =========================================================================
# 7. TYRE COMPOUND PERFORMANCE
# =========================================================================
print("\n11. TYRE COMPOUND PERFORMANCE COMPARISON")
print("-" * 70)

race_laps = race_laps.merge(
    stints[['stint_id', 'tyre_compound']], 
    on='stint_id'
)

compound_perf = race_laps.groupby('tyre_compound').agg({
    'lap_time': ['count', 'mean', 'min', 'std']
}).round(3)
compound_perf.columns = ['Lap Count', 'Avg Lap Time', 'Best Lap', 'Std Dev']
compound_perf = compound_perf.sort_values('Avg Lap Time')

print(compound_perf.to_string())

# =========================================================================
# 8. POSITION CHANGES ANALYSIS
# =========================================================================
print("\n12. BIGGEST POSITION GAINERS/LOSERS")
print("-" * 70)

# Get final positions
final_positions = race_laps.sort_values('lap_number').groupby('entry_id').last()[
    ['position']
].reset_index()
final_positions.columns = ['entry_id', 'final_position']

position_changes = race_entries_abu[['entry_id', 'driver_code', 'grid_position']].merge(
    final_positions, on='entry_id'
)
position_changes['positions_gained'] = position_changes['grid_position'] - position_changes['final_position']
position_changes = position_changes.sort_values('positions_gained', ascending=False)

print(position_changes[[
    'driver_code', 'grid_position', 'final_position', 'positions_gained'
]].to_string(index=False))

# =========================================================================
# 9. DEGRADATION ANALYSIS
# =========================================================================
print("\n13. TYRE DEGRADATION BY COMPOUND")
print("-" * 70)

degradation_analysis = race_laps[race_laps['degradation_rate'].notna()].groupby(
    'tyre_compound'
)['degradation_rate'].agg(['mean', 'std', 'min', 'max']).round(6)
degradation_analysis.columns = ['Avg Degradation', 'Std Dev', 'Min', 'Max']

print(degradation_analysis.to_string())

print("\n" + "="*70)
print("DATA EXPLORATION COMPLETE!")
print("="*70)
print("\nKey Insights for Race Strategy Simulator:")
print("- All race data properly normalized into 10 related tables")
print("- Can query by year → round → driver → stint → lap")
print("- Tyre strategy, pit stops, and degradation data available")
print("- Perfect for simulating alternative strategies post-Q3")
print("="*70)
