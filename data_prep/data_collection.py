"""
F1 Race Strategy Simulator - Data Collection Script
====================================================
This script collects comprehensive race data for building a strategy simulator.

Key Features:
- Collects RACE data (not qualifying)
- Includes tire strategies and pit stops
- Captures lap-by-lap performance
- Tracks weather and track conditions
- Computes stint information
"""

import fastf1
import pandas as pd
from datetime import timedelta
import numpy as np

# Enable FastF1 cache for faster loading
fastf1.Cache.enable_cache('fastf1_cache')

def process_race_data(year, gp_name, save_path='f1_race_data.csv'):
    """
    Process complete race data for a Grand Prix
    
    Args:
        year: Season year (e.g., 2024)
        gp_name: Grand Prix name (e.g., 'Austrian Grand Prix')
        save_path: Path to save CSV file
    """
    
    print(f"\n{'='*80}")
    print(f"Loading {year} {gp_name}...")
    print(f"{'='*80}")
    
    # Load race session
    session = fastf1.get_session(year, gp_name, 'R')
    session.load()
    
    # Get weather data (one reading per session)
    weather_data = session.weather_data
    avg_air_temp = weather_data['AirTemp'].mean() if not weather_data.empty else None
    avg_track_temp = weather_data['TrackTemp'].mean() if not weather_data.empty else None
    
    # Initialize list to store all lap data
    all_laps_data = []
    
    # Get list of all drivers
    drivers = session.drivers
    print(f"Processing {len(drivers)} drivers...")
    
    for driver_num in drivers:
        try:
            driver = session.get_driver(driver_num)
            driver_laps = session.laps.pick_drivers(driver_num)
            
            if driver_laps.empty:
                continue
                
            driver_code = driver['Abbreviation']
            team_name = driver['TeamName']
            
            # Try to get grid position (might not always be available)
            # Get grid position from session results (most reliable source)
            try:
                grid_pos = session.results.loc[session.results['DriverNumber'] == driver_num, 'GridPosition'].values[0]
            except (IndexError, KeyError):
                grid_pos = None
            
            # Track stint information
            current_compound = None
            stint_number = 0
            lap_in_stint = 0
            stint_start_lap = 1
            
            print(f"  Processing {driver_code} ({team_name})...")
            
            for idx, lap in driver_laps.iterrows():
                lap_number = lap['LapNumber']
                
                # Detect stint change (tire compound change)
                if pd.notna(lap['Compound']) and lap['Compound'] != current_compound:
                    current_compound = lap['Compound']
                    stint_number += 1
                    lap_in_stint = 1
                    stint_start_lap = lap_number
                else:
                    lap_in_stint += 1
                
                # Detect pit stop (simplified - when tire compound changes or pit time exists)
                pit_stop = False
                pit_duration = None
                if pd.notna(lap['PitInTime']) or pd.notna(lap['PitOutTime']):
                    pit_stop = True
                    if pd.notna(lap['PitInTime']) and pd.notna(lap['PitOutTime']):
                        pit_duration = (lap['PitOutTime'] - lap['PitInTime']).total_seconds()
                
                # Build the data row
                lap_data = {
                    # Race Identification
                    'Year': year,
                    'GP_Name': gp_name,
                    'Circuit': session.event['Location'],
                    'Session': 'R',
                    
                    # Lap Information
                    'Lap_Number': lap_number,
                    
                    # Driver & Team
                    'Driver_Code': driver_code,
                    'Driver_Number': driver_num,
                    'Team': team_name,
                    
                    # Position Information
                    'Position': lap['Position'] if pd.notna(lap['Position']) else None,
                    'GridPosition': grid_pos,
                    
                    # Timing Data
                    'Lap_Time': lap['LapTime'].total_seconds() if pd.notna(lap['LapTime']) else None,
                    'Sector1_Time': lap['Sector1Time'].total_seconds() if pd.notna(lap['Sector1Time']) else None,
                    'Sector2_Time': lap['Sector2Time'].total_seconds() if pd.notna(lap['Sector2Time']) else None,
                    'Sector3_Time': lap['Sector3Time'].total_seconds() if pd.notna(lap['Sector3Time']) else None,
                    'Cumulative_Time': lap['Time'].total_seconds() if pd.notna(lap['Time']) else None,
                    
                    # Tire Strategy (CRITICAL FOR SIMULATOR)
                    'Tyre_Compound': lap['Compound'] if pd.notna(lap['Compound']) else None,
                    'Tyre_Life': lap['TyreLife'] if pd.notna(lap['TyreLife']) else None,
                    'Fresh_Tyre': lap['FreshTyre'] if pd.notna(lap['FreshTyre']) else None,
                    
                    # Pit Stop Information
                    'Pit_Stop': pit_stop,
                    'Pit_In_Time': lap['PitInTime'].total_seconds() if pd.notna(lap['PitInTime']) else None,
                    'Pit_Out_Time': lap['PitOutTime'].total_seconds() if pd.notna(lap['PitOutTime']) else None,
                    'Pit_Duration': pit_duration,
                    
                    # Stint Information (COMPUTED)
                    'Stint_Number': stint_number,
                    'Lap_In_Stint': lap_in_stint,
                    'Stint_Start_Lap': stint_start_lap,
                    
                    # Speed Traps
                    'Speed_FL': lap['SpeedFL'] if pd.notna(lap['SpeedFL']) else None,
                    'Speed_I1': lap['SpeedI1'] if pd.notna(lap['SpeedI1']) else None,
                    'Speed_I2': lap['SpeedI2'] if pd.notna(lap['SpeedI2']) else None,
                    'Speed_ST': lap['SpeedST'] if pd.notna(lap['SpeedST']) else None,
                    
                    # Track Status
                    'Track_Status': lap['TrackStatus'] if pd.notna(lap['TrackStatus']) else '1',  # 1 = normal
                    'Is_Personal_Best': lap['IsPersonalBest'] if pd.notna(lap['IsPersonalBest']) else False,
                    
                    # Weather Data
                    'Air_Temp': avg_air_temp,
                    'Track_Temp': avg_track_temp,
                    'Weather': 'Dry',  # You might need to determine this from track status
                    
                    # Lap Validity
                    'Deleted': not lap['IsAccurate'] if pd.notna(lap['IsAccurate']) else False,
                    'Deleted_Reason': '' if lap['IsAccurate'] else 'Track limits or other violation'
                }
                
                all_laps_data.append(lap_data)
                
        except Exception as e:
            print(f"  Error processing driver {driver_num}: {e}")
            continue
    
    # Convert to DataFrame
    df = pd.DataFrame(all_laps_data)
    
    # Add computed fields for strategy analysis
    df = add_computed_fields(df)
    
    # Save to CSV
    # Check if file exists to append or create new
    try:
        existing_df = pd.read_csv(save_path)
        df = pd.concat([existing_df, df], ignore_index=True)
        print(f"\nAppended data to existing file: {save_path}")
    except FileNotFoundError:
        print(f"\nCreated new file: {save_path}")
    
    df.to_csv(save_path, index=False)
    print(f"Total records in file: {len(df)}")
    print(f"{'='*80}\n")
    
    return df


def add_computed_fields(df):
    """
    Add computed fields useful for strategy simulation
    """
    
    # Sort by driver and lap number
    df = df.sort_values(['Driver_Code', 'Lap_Number']).reset_index(drop=True)
    
    # Compute tire degradation within each stint
    df['Time_Delta_First_Lap_Stint'] = None
    df['Degradation_Rate'] = None
    
    for driver in df['Driver_Code'].unique():
        driver_mask = df['Driver_Code'] == driver
        driver_data = df[driver_mask].copy()
        
        for stint in driver_data['Stint_Number'].unique():
            stint_mask = (df['Driver_Code'] == driver) & (df['Stint_Number'] == stint)
            stint_data = df[stint_mask]
            
            if len(stint_data) > 0:
                # Get first valid lap time in stint
                first_lap_time = stint_data[stint_data['Lap_Time'].notna()]['Lap_Time'].iloc[0] if not stint_data[stint_data['Lap_Time'].notna()].empty else None
                
                if first_lap_time:
                    # Calculate delta to first lap
                    df.loc[stint_mask, 'Time_Delta_First_Lap_Stint'] = df.loc[stint_mask, 'Lap_Time'] - first_lap_time
                    
                    # Simple degradation rate (seconds per lap in stint)
                    if len(stint_data) > 1:
                        df.loc[stint_mask, 'Degradation_Rate'] = df.loc[stint_mask, 'Time_Delta_First_Lap_Stint'] / df.loc[stint_mask, 'Lap_In_Stint']
    
    # Compute positions gained/lost from grid
    df['Positions_Gained'] = df['GridPosition'] - df['Position']
    
    # Compute gaps (simplified - would need more complex logic for accurate gaps)
    df['Gap_To_Leader'] = None  # Would need leader's cumulative time
    
    return df


def collect_season_data(year, save_path='f1_race_data.csv'):
    """
    Collect data for an entire season
    
    Args:
        year: Season year (2022, 2023, or 2024)
        save_path: Path to save CSV file
    """
    
    print(f"\n{'='*80}")
    print(f"COLLECTING DATA FOR {year} SEASON")
    print(f"{'='*80}")
    
    # Get the event schedule for the year
    schedule = fastf1.get_event_schedule(year)
    
    # Filter for Grand Prix events (exclude testing, sprint qualifiers shown separately, etc.)
    races = schedule[schedule['EventFormat'] != 'testing']
    
    print(f"Found {len(races)} race events for {year}")
    
    # Load existing data to skip races already processed
    existing_races = set()
    try:
        existing_df = pd.read_csv(save_path)
        existing_races = set(zip(existing_df['Year'], existing_df['GP_Name']))
        print(f"Found {len(existing_races)} existing races in {save_path}")
    except FileNotFoundError:
        print(f"No existing file found, creating new one")
    
    successful = 0
    failed = 0
    skipped = 0
    
    for idx, race in races.iterrows():
        try:
            gp_name = race['EventName']
            
            # Skip if race already exists
            if (year, gp_name) in existing_races:
                print(f"Skipping {year} {gp_name} (already in CSV)")
                skipped += 1
                continue
            
            process_race_data(year, gp_name, save_path)
            successful += 1
        except Exception as e:
            print(f"\nFailed to process {race['EventName']}: {e}")
            failed += 1
            continue
    
    print(f"\n{'='*80}")
    print(f"SEASON {year} COMPLETE")
    print(f"Successful: {successful} | Failed: {failed} | Skipped: {skipped}")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    """
    Usage Examples:
    """
    
    # Example 1: Collect a single race
    # process_race_data(2024, 'Austrian Grand Prix', 'f1_race_data.csv')
    
    # Example 2: Collect entire 2024 season
    # collect_season_data(2024, 'f1_race_data.csv')
    
    # Example 3: Collect multiple seasons for comprehensive dataset
    for year in [2021, 2022, 2023, 2024]:
        collect_season_data(year, 'f1_race_data_complete.csv')
    
    # Sort by year to ensure chronological order
    df = pd.read_csv('f1_race_data_complete.csv')
    df = df.sort_values(['Year', 'GP_Name']).reset_index(drop=True)
    df.to_csv('f1_race_data_complete.csv', index=False)
    print(f"Sorted data by Year and GP_Name")
    
    print("\n✓ Data collection complete!")
    print("You now have a comprehensive dataset for building your Race Strategy Simulator")