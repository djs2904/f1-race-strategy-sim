"""
F1 Race Strategy Simulator - Sample Query Library
==================================================
This module provides example queries for working with the normalized F1 database.
Perfect for building the post-Q3 Race Strategy Simulator.
"""

import pandas as pd
from typing import Optional, List, Dict, Any

class F1RaceStrategyQueries:
    """
    Collection of queries for F1 Race Strategy Simulator
    
    Usage with pandas and normalized CSV files:
        queries = F1RaceStrategyQueries(csv_folder='normalized_data/')
    """
    
    def __init__(self, csv_folder='normalized_data/'):
        self.csv_folder = csv_folder
        
        # Load all tables into memory
        self.seasons = pd.read_csv(f'{csv_folder}seasons.csv')
        self.circuits = pd.read_csv(f'{csv_folder}circuits.csv')
        self.grand_prix = pd.read_csv(f'{csv_folder}grand_prix.csv')
        self.drivers = pd.read_csv(f'{csv_folder}drivers.csv')
        self.teams = pd.read_csv(f'{csv_folder}teams.csv')
        self.race_entries = pd.read_csv(f'{csv_folder}race_entries.csv')
        self.stints = pd.read_csv(f'{csv_folder}stints.csv')
        self.lap_times = pd.read_csv(f'{csv_folder}lap_times.csv')
        self.pit_stops = pd.read_csv(f'{csv_folder}pit_stops.csv')
        self.driver_seasons = pd.read_csv(f'{csv_folder}driver_seasons.csv')
        
        print(f"Loaded normalized F1 database from {csv_folder}")
    
    def get_qualifying_results(self, year: int, gp_name: str, session: str = 'Q') -> pd.DataFrame:
        """
        Get qualifying results for a specific Grand Prix
        
        Args:
            year: Season year
            gp_name: Grand Prix name
            session: Session type (Q for qualifying, R for race)
        
        Returns:
            DataFrame with qualifying results sorted by grid position
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return pd.DataFrame()
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            if gp.empty:
                return pd.DataFrame()
            gp_id = gp['gp_id'].values[0]
            
            # Get race entries for this GP
            entries = self.race_entries[(self.race_entries['gp_id'] == gp_id) & 
                                       (self.race_entries['session'] == session)]
            
            if entries.empty:
                return pd.DataFrame()
            
            # Join with driver and team info
            result = entries.merge(self.drivers, on='driver_id')
            result = result.merge(self.teams, on='team_id')
            
            # Get best lap time for each driver
            lap_times_best = self.lap_times.groupby('entry_id')['lap_time'].min().reset_index()
            result = result.merge(lap_times_best, on='entry_id', how='left')
            
            # Select and rename columns
            result = result[['grid_position', 'driver_code', 'driver_id', 'team_name', 'lap_time']]
            result.columns = ['grid_position', 'driver_code', 'driver_number', 'team_name', 'best_lap_time']
            
            return result.sort_values('grid_position')
            
        except Exception as e:
            print(f"Error in get_qualifying_results: {e}")
            return pd.DataFrame()
    
    def get_race_weather_conditions(self, year: int, gp_name: str) -> Dict[str, Any]:
        """
        Get weather conditions during the race
        
        Args:
            year: Season year
            gp_name: Grand Prix name
        
        Returns:
            Dictionary with weather data
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return {}
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix with weather data
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            
            if gp.empty:
                return {}
            
            gp_row = gp.iloc[0]
            
            # Get circuit name
            circuit = self.circuits[self.circuits['circuit_id'] == gp_row['circuit_id']]
            circuit_name = circuit['circuit_name'].values[0] if not circuit.empty else 'Unknown'
            
            weather = {
                'gp_name': gp_name,
                'year': year,
                'circuit': circuit_name,
                'air_temp': gp_row['air_temp'],
                'track_temp': gp_row['track_temp'],
                'weather': gp_row['weather']
            }
            
            return weather
            
        except Exception as e:
            print(f"Error in get_race_weather_conditions: {e}")
            return {}
    
    def get_tire_degradation_by_compound(self, year: int, gp_name: str, compound: str) -> pd.DataFrame:
        """
        Get tire degradation rates by compound for a race
        
        Args:
            year: Season year
            gp_name: Grand Prix name
            compound: Tire compound (Soft, Medium, Hard)
        
        Returns:
            DataFrame with degradation data
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return pd.DataFrame()
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            if gp.empty:
                return pd.DataFrame()
            gp_id = gp['gp_id'].values[0]
            
            # Get race entries
            entries = self.race_entries[self.race_entries['gp_id'] == gp_id]
            
            # Get stints with specific compound
            stints_df = self.stints[(self.stints['entry_id'].isin(entries['entry_id'])) & 
                                    (self.stints['tyre_compound'] == compound)]
            
            if stints_df.empty:
                return pd.DataFrame()
            
            # Get lap times for these stints
            laps = self.lap_times[self.lap_times['stint_id'].isin(stints_df['stint_id'])]
            
            # Merge with driver info
            result = laps.merge(stints_df[['stint_id', 'tyre_compound']], on='stint_id')
            result = result.merge(entries[['entry_id', 'driver_id']], on='entry_id')
            result = result.merge(self.drivers[['driver_id', 'driver_code']], on='driver_id')
            
            # Aggregate by driver
            result = result.groupby('driver_code').agg({
                'tyre_life': 'max',
                'degradation_rate': 'mean',
                'lap_time': ['min', 'max', 'mean']
            }).reset_index()
            
            return result
            
        except Exception as e:
            print(f"Error in get_tire_degradation_by_compound: {e}")
            return pd.DataFrame()
    
    def get_pit_stop_analysis(self, year: int, gp_name: str) -> pd.DataFrame:
        """
        Analyze pit stop strategies for a race
        
        Args:
            year: Season year
            gp_name: Grand Prix name
        
        Returns:
            DataFrame with pit stop analysis
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return pd.DataFrame()
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            if gp.empty:
                return pd.DataFrame()
            gp_id = gp['gp_id'].values[0]
            
            # Get race entries
            entries = self.race_entries[self.race_entries['gp_id'] == gp_id]
            
            # Get pit stops for this race
            pit_stops_df = self.pit_stops[self.pit_stops['entry_id'].isin(entries['entry_id'])]
            
            if pit_stops_df.empty:
                return pd.DataFrame()
            
            # Merge with stint info to get tire compound
            pit_stops_df = pit_stops_df.merge(self.stints[['stint_id', 'tyre_compound']], on='stint_id')
            
            # Merge with driver info
            pit_stops_df = pit_stops_df.merge(entries[['entry_id', 'driver_id']], on='entry_id')
            pit_stops_df = pit_stops_df.merge(self.drivers[['driver_id', 'driver_code']], on='driver_id')
            
            # Create lap windows
            pit_stops_df['lap_window'] = (pit_stops_df['lap_number'] // 5) * 5
            
            # Select relevant columns
            result = pit_stops_df[['driver_code', 'lap_number', 'tyre_compound', 'pit_duration']].copy()
            result.columns = ['driver_code', 'lap_number', 'tyre_compound', 'pit_duration']
            
            return result.sort_values(['lap_number', 'driver_code'])
            
        except Exception as e:
            print(f"Error in get_pit_stop_analysis: {e}")
            return pd.DataFrame()
    
    def get_driver_position_changes(self, year: int, gp_name: str, driver_code: str) -> pd.DataFrame:
        """
        Track position changes throughout the race for a specific driver
        
        Args:
            year: Season year
            gp_name: Grand Prix name
            driver_code: Driver code (e.g., 'VER', 'HAM')
        
        Returns:
            DataFrame with position changes over laps
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return pd.DataFrame()
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            if gp.empty:
                return pd.DataFrame()
            gp_id = gp['gp_id'].values[0]
            
            # Get driver
            driver = self.drivers[self.drivers['driver_code'] == driver_code]
            if driver.empty:
                return pd.DataFrame()
            driver_id = driver['driver_id'].values[0]
            
            # Get race entry
            entry = self.race_entries[(self.race_entries['gp_id'] == gp_id) & 
                                      (self.race_entries['driver_id'] == driver_id)]
            if entry.empty:
                return pd.DataFrame()
            entry_id = entry['entry_id'].values[0]
            grid_pos = entry['grid_position'].values[0]
            
            # Get lap times
            laps = self.lap_times[self.lap_times['entry_id'] == entry_id]
            
            # Get stint info for tire compounds
            laps = laps.merge(self.stints[['stint_id', 'tyre_compound']], on='stint_id')
            
            # Calculate position changes
            result = laps[['lap_number', 'position', 'lap_time', 'tyre_compound']].copy()
            result['grid_to_current'] = grid_pos - result['position']
            
            return result.sort_values('lap_number')
            
        except Exception as e:
            print(f"Error in get_driver_position_changes: {e}")
            return pd.DataFrame()
    
    def get_tyre_strategy_comparison(self, year: int, gp_name: str) -> pd.DataFrame:
        """
        Compare tire strategies used by drivers in a race
        
        Args:
            year: Season year
            gp_name: Grand Prix name
        
        Returns:
            DataFrame with tire strategies
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return pd.DataFrame()
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            if gp.empty:
                return pd.DataFrame()
            gp_id = gp['gp_id'].values[0]
            
            # Get race entries
            entries = self.race_entries[self.race_entries['gp_id'] == gp_id]
            
            # Get final positions for each driver
            final_positions = self.lap_times[self.lap_times['entry_id'].isin(entries['entry_id'])].groupby('entry_id')['position'].last().reset_index()
            
            # Get tire strategies (sequence of compounds)
            strategies = self.stints[self.stints['entry_id'].isin(entries['entry_id'])].groupby('entry_id').agg({
                'tyre_compound': lambda x: ' -> '.join(x.dropna().unique())
            }).reset_index()
            strategies.columns = ['entry_id', 'tyre_strategy']
            
            # Merge everything
            result = entries.merge(self.drivers, on='driver_id')
            result = result.merge(final_positions, on='entry_id')
            result = result.merge(strategies, on='entry_id')
            result = result.merge(self.lap_times[self.lap_times['entry_id'].isin(entries['entry_id'])].groupby('entry_id')['positions_gained'].first().reset_index(), on='entry_id')
            
            # Select and rename columns
            result = result[['driver_code', 'grid_position', 'position', 'tyre_strategy', 'positions_gained']]
            result.columns = ['driver_code', 'grid_position', 'final_position', 'tyre_strategy', 'positions_gained']
            
            return result.sort_values('final_position')
            
        except Exception as e:
            print(f"Error in get_tyre_strategy_comparison: {e}")
            return pd.DataFrame()
    
    def get_grand_prix_details(self, year: int, gp_name: str) -> Dict[str, Any]:
        """
        Get detailed information about a Grand Prix including round number
        
        Args:
            year: Season year
            gp_name: Grand Prix name
        
        Returns:
            Dictionary with Grand Prix details
        """
        try:
            seasons_df = pd.read_csv('normalized_data/seasons.csv')
            season_map = dict(zip(seasons_df['Year'], seasons_df['season_id']))
            season_id = season_map.get(year)
            
            if season_id is None:
                return {}
            
            gp_df = pd.read_csv('normalized_data/grand_prix.csv')
            gp_data = gp_df[(gp_df['season_id'] == season_id) & (gp_df['gp_name'] == gp_name)]
            
            if gp_data.empty:
                return {}
            
            circuit_id = gp_data['circuit_id'].iloc[0]
            circuit_df = pd.read_csv('normalized_data/circuits.csv')
            circuit_info = circuit_df[circuit_df['circuit_id'] == circuit_id]
            
            details = {
                'gp_name': gp_name,
                'circuit': circuit_info['circuit_name'].iloc[0] if not circuit_info.empty else 'Unknown',
                'round': int(gp_data['round_number'].iloc[0]),
                'season': year,
                'air_temp': gp_data['air_temp'].iloc[0],
                'track_temp': gp_data['track_temp'].iloc[0],
                'weather': gp_data['weather'].iloc[0]
            }
            
            # Add context about the race in the season
            total_races = len(gp_df[gp_df['season_id'] == season_id])
            if details['round'] == total_races:
                details['context'] = f"{gp_name} was the final race of the {year} season"
            elif details['round'] == 1:
                details['context'] = f"{gp_name} was the opening race of the {year} season"
            else:
                details['context'] = f"{gp_name} was round {details['round']} of {total_races} in the {year} season"
            
            return details
            
        except Exception as e:
            print(f"Error in get_grand_prix_details: {e}")
            return {}
    
    def get_season_calendar(self, year: int) -> pd.DataFrame:
        """
        Get the full season calendar sorted by round number
        
        Args:
            year: Season year
        
        Returns:
            DataFrame with season calendar in proper order
        """
        try:
            seasons_df = pd.read_csv('normalized_data/seasons.csv')
            season_map = dict(zip(seasons_df['Year'], seasons_df['season_id']))
            season_id = season_map.get(year)
            
            if season_id is None:
                return pd.DataFrame()
            
            gp_df = pd.read_csv('normalized_data/grand_prix.csv')
            circuit_df = pd.read_csv('normalized_data/circuits.csv')
            
            # Filter for this season and sort by round
            season_gps = gp_df[gp_df['season_id'] == season_id].copy()
            season_gps = season_gps.sort_values('round_number').reset_index(drop=True)
            
            # Merge with circuit info
            result = season_gps.merge(circuit_df, on='circuit_id', how='left')
            result = result[['round_number', 'gp_name', 'circuit_name', 'weather', 'air_temp', 'track_temp']]
            result.columns = ['round', 'gp_name', 'circuit', 'weather', 'air_temp', 'track_temp']
            
            return result
            
        except Exception as e:
            print(f"Error in get_season_calendar: {e}")
            return pd.DataFrame()

    def get_sector_performance(self, year: int, gp_name: str, driver_code: str) -> pd.DataFrame:
        """
        Get sector performance data for a driver in a race
        
        Args:
            year: Season year
            gp_name: Grand Prix name
            driver_code: Driver code
        
        Returns:
            DataFrame with sector performance
        """
        try:
            # Get season ID
            season = self.seasons[self.seasons['Year'] == year]
            if season.empty:
                return pd.DataFrame()
            season_id = season['season_id'].values[0]
            
            # Get Grand Prix
            gp = self.grand_prix[(self.grand_prix['season_id'] == season_id) & 
                                 (self.grand_prix['gp_name'] == gp_name)]
            if gp.empty:
                return pd.DataFrame()
            gp_id = gp['gp_id'].values[0]
            
            # Get driver
            driver = self.drivers[self.drivers['driver_code'] == driver_code]
            if driver.empty:
                return pd.DataFrame()
            driver_id = driver['driver_id'].values[0]
            
            # Get race entry
            entry = self.race_entries[(self.race_entries['gp_id'] == gp_id) & 
                                      (self.race_entries['driver_id'] == driver_id)]
            if entry.empty:
                return pd.DataFrame()
            entry_id = entry['entry_id'].values[0]
            
            # Get lap times with sector data
            laps = self.lap_times[self.lap_times['entry_id'] == entry_id]
            laps = laps.merge(self.stints[['stint_id', 'tyre_compound']], on='stint_id')
            
            result = laps[['lap_number', 'sector1_time', 'sector2_time', 'sector3_time', 'lap_time', 'tyre_compound']].copy()
            
            return result
            
        except Exception as e:
            print(f"Error in get_sector_performance: {e}")
            return pd.DataFrame()


if __name__ == "__main__":
    """
    Example usage of the query library
    """
    print("="*70)
    print("F1 RACE STRATEGY SIMULATOR - EXAMPLE QUERIES")
    print("="*70)
    
    # Initialize queries
    # Initialize queries
    queries = F1RaceStrategyQueries('normalized_data/')
    
    # Example 0: Grand Prix Details
    print("\n0. GRAND PRIX DETAILS")
    print("-"*70)
    gp_details = queries.get_grand_prix_details(2021, 'Abu Dhabi Grand Prix')
    for key, value in gp_details.items():
        if key == 'context':
            print(f"\n{value}")
        else:
            print(f"  {key}: {value}")
    
    # Example 0b: Season Calendar (showing proper round order)
    print("\n0b. 2021 SEASON CALENDAR (Sorted by Round)")
    print("-"*70)
    calendar = queries.get_season_calendar(2021)
    print(calendar.to_string(index=False))
    
    
    # Example 1: Qualifying Results
    print("\n1. QUALIFYING RESULTS (Post-Q3)")
    print("-"*70)
    q3_results = queries.get_qualifying_results(2021, 'Abu Dhabi Grand Prix', 'Q')
    print(q3_results.head())
    
    # Example 2: Race Weather Conditions
    print("\n2. RACE WEATHER CONDITIONS")
    print("-"*70)
    weather = queries.get_race_weather_conditions(2021, 'Abu Dhabi Grand Prix')
    for key, value in weather.items():
        print(f"  {key}: {value}")
    
    # Example 3: Tire Degradation by Compound
    print("\n3. TIRE DEGRADATION ANALYSIS")
    print("-"*70)
    degradation = queries.get_tire_degradation_by_compound(2021, 'Abu Dhabi Grand Prix', 'Soft')
    print(degradation.head())
    
    # Example 4: Pit Stop Analysis
    print("\n4. PIT STOP ANALYSIS")
    print("-"*70)
    pit_stops = queries.get_pit_stop_analysis(2021, 'Abu Dhabi Grand Prix')
    print(pit_stops.head())
    
    # Example 5: Driver Position Changes
    print("\n5. DRIVER POSITION CHANGES")
    print("-"*70)
    position_changes = queries.get_driver_position_changes(2021, 'Abu Dhabi Grand Prix', 'VER')
    print(position_changes.head(10))
    
    # Example 6: Tire Strategy Comparison
    print("\n6. TIRE STRATEGY COMPARISON")
    print("-"*70)
    strategies = queries.get_tyre_strategy_comparison(2021, 'Abu Dhabi Grand Prix')
    print(strategies)
    
    # Example 7: Sector Performance
    print("\n7. SECTOR PERFORMANCE")
    print("-"*70)
    sectors = queries.get_sector_performance(2021, 'Abu Dhabi Grand Prix', 'VER')
    print(sectors.head(10))
    
    print("\n" + "="*70)
    print("✓ Query examples complete!")
    print("="*70)
