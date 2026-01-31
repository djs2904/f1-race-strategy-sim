import fastf1
import pandas as pd
import numpy as np
import os

# Create a cache folder for FastF1 so it runs faster next time
if not os.path.exists('cache'):
    os.makedirs('cache')
fastf1.Cache.enable_cache('cache')

def update_dataset(current_csv_path, year_to_fetch=2025):
    print(f"🔄 INITIALIZING DATA UPDATE FOR SEASON {year_to_fetch}...")
    
    # 1. Load Existing Data Schema
    try:
        existing_df = pd.read_csv(current_csv_path)
        required_columns = existing_df.columns.tolist()
        print(f"✅ Loaded existing dataset ({len(existing_df)} rows)")
    except FileNotFoundError:
        print("⚠️  Existing CSV not found. Will create new schema.")
        required_columns = [
            'entry_id', 'gp_id', 'driver_id', 'team_id', 'session', 'grid_position', 
            'driver_code', 'driver_number', 'team_name', 'season_id', 'round_number', 
            'gp_name', 'Year', 'avg_lap_time_overall', 'best_lap_time_overall', 
            'avg_speed_overall', 'circuit_id_pace', 'avg_lap_time_circuit', 
            'best_lap_time_circuit', 'lap_time_std_circuit', 'avg_speed_circuit', 
            'best_position', 'worst_position', 'avg_position', 'num_pit_stops', 
            'avg_pit_duration', 'temp_range', 'weather_code', 'total_laps_completed', 
            'avg_position_vs_grid', 'pit_stops_per_lap', 'final_position', 'points_scored'
        ]

    # 2. Fetch Schedule
    try:
        schedule = fastf1.get_event_schedule(year_to_fetch)
        # Filter for races that have already happened
        past_races = schedule[schedule['EventDate'] < pd.Timestamp.now()]
        print(f"📅 Found {len(past_races)} completed races in {year_to_fetch}")
    except Exception as e:
        print(f"❌ Error fetching schedule: {e}")
        return

    new_rows = []

    # 3. Loop Through Each Race
    for i, row in past_races.iterrows():
        round_num = row['RoundNumber']
        gp_name = row['EventName']
        
        print(f"\n📥 Downloading Round {round_num}: {gp_name}...")
        
        try:
            # Load Session Data
            session = fastf1.get_session(year_to_fetch, round_num, 'R')
            session.load(telemetry=False, weather=True, messages=False) # Laps & Weather only
            
            laps = session.laps
            results = session.results
            weather = session.weather_data
            
            # Weather Code Logic (Simple Approximation)
            # 1 = Dry, 2 = Wet (if rain > 0 at any point)
            is_wet = 1
            if not weather.empty and weather['Rainfall'].sum() > 0:
                is_wet = 2
            
            # Loop Drivers
            for driver in session.drivers:
                d_laps = laps.pick_driver(driver)
                d_res = results.loc[driver]
                
                if d_laps.empty:
                    continue
                
                # --- FEATURE CALCULATION ---
                
                # 1. Lap Times (Clean 'NaT' and outliers)
                clean_laps = d_laps.pick_quicklaps() # fastf1 built-in filtering
                if clean_laps.empty:
                    continue
                    
                avg_lap = clean_laps['LapTime'].dt.total_seconds().mean()
                best_lap = clean_laps['LapTime'].dt.total_seconds().min()
                std_lap = clean_laps['LapTime'].dt.total_seconds().std()
                
                # 2. Pit Stops
                pit_stops = d_laps[d_laps['PitOutTime'].notna()]
                num_pits = len(pit_stops)
                
                # 3. Grid vs Finish
                grid = d_res['GridPosition']
                finish = d_res['Position']
                points = d_res['Points']
                
                # 4. Construct Row
                # Note: 'entry_id', 'driver_id', etc. are simplified here.
                # In a real pipeline, you'd map these to your SQL DB IDs.
                new_row = {
                    'Year': year_to_fetch,
                    'gp_name': gp_name,
                    'round_number': round_num,
                    'driver_code': d_res['Abbreviation'],
                    'driver_number': d_res['DriverNumber'],
                    'team_name': d_res['TeamName'],
                    'grid_position': grid,
                    'final_position': finish,
                    'points_scored': points,
                    'avg_lap_time_circuit': avg_lap,
                    'best_lap_time_circuit': best_lap,
                    'lap_time_std_circuit': std_lap,
                    'total_laps_completed': len(d_laps),
                    'num_pit_stops': num_pits,
                    'weather_code': is_wet,
                    # Fill missing columns with defaults or NaNs
                    'entry_id': 9999, # Placeholder
                    'season_id': year_to_fetch,
                    'session': 'R'
                }
                
                # Ensure all columns exist
                for col in required_columns:
                    if col not in new_row:
                        new_row[col] = np.nan
                        
                new_rows.append(new_row)
                
            print(f"   ✅ Processed {len(session.drivers)} drivers.")
            
        except Exception as e:
            print(f"   ⚠️ Failed to process race: {e}")
            continue

    # 4. Merge and Save
    if new_rows:
        new_df = pd.DataFrame(new_rows)
        # Align columns
        new_df = new_df[required_columns]
        
        # Combine
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        
        # Remove duplicates (if run multiple times)
        combined_df.drop_duplicates(subset=['Year', 'round_number', 'driver_code'], keep='last', inplace=True)
        
        combined_df.to_csv(current_csv_path, index=False)
        print(f"\n🎉 SUCCESS! Added {len(new_rows)} new rows.")
        print(f"📄 Dataset updated: {current_csv_path}")
    else:
        print("\nℹ️  No new data found to add.")

if __name__ == "__main__":
    # Point this to your actual file location
    # Use 2024 to fetch last year's remaining races, or 2025 for upcoming
    update_dataset('feature_data/features_dataset_with_targets.csv', year_to_fetch=2025)