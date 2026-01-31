"""
HISTORICAL RACE DATA MANAGER
==============================
Fetches and manages actual F1 race results for comparison with AI predictions.
Works with your existing features_dataset_with_targets.csv structure.
"""

import pandas as pd
import numpy as np
import os

class RaceResultsManager:
    """
    Manages historical F1 race results for comparison with simulations.
    Extracts actual race times and positions from the dataset.
    """
    
    def __init__(self, dataset_path=None):
        """
        Initialize with F1 dataset.
        
        Args:
            dataset_path: Path to features_dataset_with_targets.csv
        """
        self.df = None
        
        # Try to load dataset
        possible_paths = [
            dataset_path,
            'mvp/features_dataset_with_targets.csv',
            'features_dataset_with_targets.csv',
            'enhanced_mvp/features_dataset_with_targets.csv',
            '/mnt/user-data/uploads/features_dataset_with_targets.csv'
        ]
        
        for path in possible_paths:
            if path is None:
                continue
            try:
                if os.path.exists(path):
                    self.df = pd.read_csv(path)
                    print(f"✅ Race Results Manager: Loaded {len(self.df)} race entries")
                    break
            except Exception as e:
                continue
        
        if self.df is None:
            print("⚠️  Race Results Manager: No dataset available - historical comparisons disabled")
    
    def get_race_result(self, driver_code, circuit_name, year=None):
        """
        Get actual race result for a specific driver/circuit/year combination.
        
        Args:
            driver_code: Driver code (e.g., "HAM", "VER")
            circuit_name: Circuit name (e.g., "Abu Dhabi Grand Prix")
            year: Season year (if None, uses most recent)
        
        Returns:
            Dictionary with race result data or None if not found
        """
        if self.df is None:
            return None
        
        # Filter data
        mask = (self.df['driver_code'] == driver_code) & (self.df['gp_name'] == circuit_name)
        
        if year is not None:
            mask = mask & (self.df['Year'] == year)
        
        results = self.df[mask]
        
        if results.empty:
            return None
        
        # Get most recent if multiple years match
        result = results.sort_values('Year', ascending=False).iloc[0]
        
        # Calculate approximate race time
        # Total race time ≈ avg_lap_time * total_laps
        total_laps = result['total_laps_completed']
        avg_lap = result['avg_lap_time_overall']
        estimated_race_time = avg_lap * total_laps
        
        # Account for pit stops (each stop adds ~22-25 seconds)
        num_stops = result['num_pit_stops']
        pit_time = num_stops * 23.0  # Average pit stop loss
        
        total_race_time = estimated_race_time + pit_time
        
        return {
            'driver': driver_code,
            'circuit': circuit_name,
            'year': int(result['Year']),
            'grid_position': int(result['grid_position']),
            'final_position': int(result['final_position']) if pd.notna(result['final_position']) else None,
            'points_scored': float(result['points_scored']) if pd.notna(result['points_scored']) else 0.0,
            'total_laps': int(total_laps),
            'avg_lap_time': float(avg_lap),
            'best_lap_time': float(result['best_lap_time_overall']),
            'num_pit_stops': int(num_stops),
            'estimated_race_time': round(total_race_time, 2),
            'avg_position': float(result['avg_position']),
            'weather': 'Dry' if result['weather_code'] == 1 else 'Wet',
            'position_change': int(result['final_position']) - int(result['grid_position']) if pd.notna(result['final_position']) else None
        }
    
    def get_race_leaderboard(self, circuit_name, year):
        """
        Get full race leaderboard for a specific race.
        
        Args:
            circuit_name: Circuit name
            year: Season year
        
        Returns:
            DataFrame with all drivers' results for that race
        """
        if self.df is None:
            return None
        
        race_data = self.df[(self.df['gp_name'] == circuit_name) & (self.df['Year'] == year)]
        
        if race_data.empty:
            return None
        
        # Sort by final position
        race_data = race_data.sort_values('final_position')
        
        # Create leaderboard
        leaderboard = []
        
        for _, row in race_data.iterrows():
            total_laps = row['total_laps_completed']
            avg_lap = row['avg_lap_time_overall']
            num_stops = row['num_pit_stops']
            
            estimated_time = (avg_lap * total_laps) + (num_stops * 23.0)
            
            leaderboard.append({
                'Position': int(row['final_position']) if pd.notna(row['final_position']) else 'DNF',
                'Driver': row['driver_code'],
                'Team': row['team_name'],
                'Grid': int(row['grid_position']),
                'Laps': int(total_laps),
                'Time': f"{estimated_time:.2f}s",
                'Stops': int(num_stops),
                'Points': int(row['points_scored']) if pd.notna(row['points_scored']) else 0
            })
        
        return pd.DataFrame(leaderboard)
    
    def compare_with_actual(self, simulation_time, driver_code, circuit_name, year=None):
        """
        Compare simulated race time with actual historical result.
        
        Args:
            simulation_time: Your simulated race time in seconds
            driver_code: Driver code
            circuit_name: Circuit name
            year: Season year
        
        Returns:
            Dictionary with comparison metrics
        """
        actual = self.get_race_result(driver_code, circuit_name, year)
        
        if actual is None:
            return {
                'status': 'no_data',
                'message': 'No historical data available for comparison'
            }
        
        actual_time = actual['estimated_race_time']
        time_diff = simulation_time - actual_time
        percent_diff = (time_diff / actual_time) * 100
        
        # Determine accuracy rating
        if abs(percent_diff) < 1.0:
            accuracy = 'Excellent'
            emoji = '🎯'
        elif abs(percent_diff) < 3.0:
            accuracy = 'Good'
            emoji = '✅'
        elif abs(percent_diff) < 5.0:
            accuracy = 'Fair'
            emoji = '⚠️'
        else:
            accuracy = 'Poor'
            emoji = '❌'
        
        return {
            'status': 'success',
            'actual_result': actual,
            'simulated_time': simulation_time,
            'actual_time': actual_time,
            'time_difference': time_diff,
            'percent_difference': percent_diff,
            'accuracy_rating': accuracy,
            'accuracy_emoji': emoji,
            'faster_than_actual': time_diff < 0,
            'position_change': actual['position_change']
        }
    
    def get_driver_season_stats(self, driver_code, year):
        """
        Get season statistics for a driver.
        
        Args:
            driver_code: Driver code
            year: Season year
        
        Returns:
            Dictionary with season stats
        """
        if self.df is None:
            return None
        
        driver_data = self.df[(self.df['driver_code'] == driver_code) & (self.df['Year'] == year)]
        
        if driver_data.empty:
            return None
        
        # Calculate stats
        total_points = driver_data['points_scored'].sum()
        avg_grid = driver_data['grid_position'].mean()
        avg_finish = driver_data[driver_data['final_position'].notna()]['final_position'].mean()
        podiums = len(driver_data[driver_data['final_position'] <= 3])
        wins = len(driver_data[driver_data['final_position'] == 1])
        races = len(driver_data)
        dnfs = len(driver_data[driver_data['final_position'].isna()])
        
        return {
            'driver': driver_code,
            'year': year,
            'races': races,
            'points': int(total_points),
            'wins': wins,
            'podiums': podiums,
            'dnfs': dnfs,
            'avg_grid': round(avg_grid, 1),
            'avg_finish': round(avg_finish, 1) if not pd.isna(avg_finish) else None,
            'completion_rate': round((1 - dnfs/races) * 100, 1)
        }
    
    def get_available_combinations(self):
        """
        Get all available driver/circuit/year combinations in the dataset.
        
        Returns:
            DataFrame with available data
        """
        if self.df is None:
            return None
        
        combos = self.df[['driver_code', 'gp_name', 'Year']].drop_duplicates()
        combos = combos.sort_values(['Year', 'gp_name', 'driver_code'], ascending=[False, True, True])
        
        return combos
    
    def is_data_available(self):
        """Check if dataset is loaded."""
        return self.df is not None and not self.df.empty


# Example usage and testing
if __name__ == "__main__":
    print("\n" + "="*60)
    print("TESTING RACE RESULTS MANAGER")
    print("="*60)
    
    # Initialize manager
    manager = RaceResultsManager()
    
    if manager.is_data_available():
        print(f"\n✅ Dataset loaded successfully!")
        print(f"   Total entries: {len(manager.df)}")
        print(f"   Years: {sorted(manager.df['Year'].unique())}")
        print(f"   Drivers: {len(manager.df['driver_code'].unique())}")
        print(f"   Circuits: {len(manager.df['gp_name'].unique())}")
        
        # Test getting a race result
        print("\n" + "="*60)
        print("TEST 1: Get Race Result")
        print("="*60)
        
        result = manager.get_race_result("HAM", "Abu Dhabi Grand Prix", 2021)
        
        if result:
            print(f"\n🏎️  {result['driver']} at {result['circuit']} ({result['year']})")
            print(f"   Grid: P{result['grid_position']} → Finish: P{result['final_position']}")
            print(f"   Estimated Race Time: {result['estimated_race_time']:.2f}s")
            print(f"   Avg Lap: {result['avg_lap_time']:.2f}s | Best Lap: {result['best_lap_time']:.2f}s")
            print(f"   Pit Stops: {result['num_pit_stops']} | Weather: {result['weather']}")
            print(f"   Points Scored: {result['points_scored']}")
            print(f"   Position Change: {result['position_change']:+d} positions")
        else:
            print("   ❌ No data found")
        
        # Test comparison
        print("\n" + "="*60)
        print("TEST 2: Simulation Comparison")
        print("="*60)
        
        simulated_time = 5350.0  # Example simulated race time
        comparison = manager.compare_with_actual(simulated_time, "HAM", "Abu Dhabi Grand Prix", 2021)
        
        if comparison['status'] == 'success':
            comp = comparison
            print(f"\n{comp['accuracy_emoji']} Accuracy Rating: {comp['accuracy_rating']}")
            print(f"   Simulated: {comp['simulated_time']:.2f}s")
            print(f"   Actual: {comp['actual_time']:.2f}s")
            print(f"   Difference: {comp['time_difference']:+.2f}s ({comp['percent_difference']:+.1f}%)")
            
            if comp['faster_than_actual']:
                print(f"   ✨ Your strategy was faster than the actual race!")
            else:
                print(f"   📊 Your strategy was slower than the actual race.")
        
        # Test season stats
        print("\n" + "="*60)
        print("TEST 3: Season Statistics")
        print("="*60)
        
        stats = manager.get_driver_season_stats("HAM", 2021)
        
        if stats:
            print(f"\n📊 {stats['driver']} - {stats['year']} Season")
            print(f"   Races: {stats['races']} | Points: {stats['points']}")
            print(f"   Wins: {stats['wins']} | Podiums: {stats['podiums']}")
            print(f"   DNFs: {stats['dnfs']} | Completion: {stats['completion_rate']}%")
            print(f"   Avg Grid: P{stats['avg_grid']} | Avg Finish: P{stats['avg_finish']}")
        
        # Test leaderboard
        print("\n" + "="*60)
        print("TEST 4: Race Leaderboard")
        print("="*60)
        
        leaderboard = manager.get_race_leaderboard("Abu Dhabi Grand Prix", 2021)
        
        if leaderboard is not None:
            print(f"\n🏁 Abu Dhabi Grand Prix 2021 Results:\n")
            print(leaderboard.head(10).to_string(index=False))
    
    else:
        print("\n❌ No dataset available - cannot run tests")
    
    print("\n" + "="*60)
    print("TESTS COMPLETE")
    print("="*60)