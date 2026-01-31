"""
Feature Engineering Module for F1 ML Pipeline
Creates comprehensive features for machine learning models
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from data_loader import F1DataLoader
import warnings

warnings.filterwarnings('ignore')


class F1FeatureEngineer:
    """Feature engineering and creation pipeline for F1 data"""
    
    def __init__(self, loader: F1DataLoader):
        """
        Initialize feature engineer with data loader
        
        Args:
            loader: F1DataLoader instance
        """
        self.loader = loader
        self.datasets = loader.get_all_datasets()
        self.unified_df = None
        self.features_df = None
    
    # ===== DRIVER FEATURES =====
    
    def create_driver_pace_features(self) -> pd.DataFrame:
        """
        Create driver pace and performance features
        
        Returns:
            DataFrame with driver performance metrics
        """
        driver_pace = pd.DataFrame()
        
        # Merge lap times with driver and circuit info
        lap_data = self.datasets['lap_times'].copy()
        entries = self.datasets['race_entries'].copy()
        gp = self.datasets['grand_prix'].copy()
        drivers = self.datasets['drivers'].copy()
        circuits = self.datasets['circuits'].copy()
        
        # Merge to get driver and circuit info
        lap_data = lap_data.merge(entries[['entry_id', 'driver_id', 'gp_id']], on='entry_id', how='left')
        lap_data = lap_data.merge(gp[['gp_id', 'circuit_id']], on='gp_id', how='left')
        lap_data = lap_data.merge(circuits[['circuit_id', 'circuit_name']], on='circuit_id', how='left')
        
        # Calculate average lap time by driver and circuit
        driver_circuit_pace = lap_data.groupby(['driver_id', 'circuit_id']).agg({
            'lap_time': ['mean', 'min', 'std'],
            'speed_fl': 'mean'
        }).reset_index()
        driver_circuit_pace.columns = ['driver_id', 'circuit_id', 
                                       'avg_lap_time_circuit', 'best_lap_time_circuit', 
                                       'lap_time_std_circuit', 'avg_speed_circuit']
        
        # Overall driver average pace
        driver_overall_pace = lap_data.groupby('driver_id').agg({
            'lap_time': ['mean', 'min'],
            'speed_fl': 'mean'
        }).reset_index()
        driver_overall_pace.columns = ['driver_id', 'avg_lap_time_overall', 'best_lap_time_overall', 'avg_speed_overall']
        
        return driver_circuit_pace, driver_overall_pace
    
    def create_driver_qualifying_vs_race_features(self) -> pd.DataFrame:
        """
        Calculate qualifying vs race pace differential
        
        Returns:
            DataFrame with pace differentials
        """
        entries = self.datasets['race_entries'].copy()
        
        # Use grid_position as qualifying indicator
        comparison = entries[['driver_id', 'gp_id', 'grid_position', 'session']].copy()
        comparison['qualified'] = (comparison['grid_position'].notna()).astype(int)
        
        return comparison
    
    def create_overtaking_features(self) -> pd.DataFrame:
        """
        Calculate overtaking success rate
        
        Returns:
            DataFrame with overtaking metrics
        """
        lap_times = self.datasets['lap_times'].copy()
        entries = self.datasets['race_entries'].copy()
        
        # Merge to get driver and gp info
        lap_times = lap_times.merge(entries[['entry_id', 'driver_id', 'gp_id']], 
                                    on='entry_id', how='left', suffixes=('_lap', '_entry'))
        
        # Use gp_id from entry (it's the authoritative source)
        if 'gp_id_entry' in lap_times.columns:
            lap_times['gp_id'] = lap_times['gp_id_entry']
            lap_times = lap_times.drop(columns=['gp_id_lap', 'gp_id_entry'], errors='ignore')
        
        # Calculate positions gained per lap
        overtakes = lap_times.groupby(['driver_id', 'gp_id']).agg({
            'positions_gained': 'sum'
        }).reset_index()
        overtakes.columns = ['driver_id', 'gp_id', 'total_positions_gained']
        
        # Success rate (positive position changes)
        overtakes_by_group = lap_times.groupby(['driver_id', 'gp_id'])['positions_gained'].apply(
            lambda x: (x > 0).sum()
        ).reset_index()
        overtakes_by_group.columns = ['driver_id', 'gp_id', 'overtakes_attempt']
        overtakes = overtakes.merge(overtakes_by_group, on=['driver_id', 'gp_id'], how='left')
        
        return overtakes
    
    def create_tyre_degradation_features(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Calculate tyre management and degradation handling
        
        Returns:
            Tuple of DataFrames with tyre degradation metrics
        """
        lap_times = self.datasets['lap_times'].copy()
        stints = self.datasets['stints'].copy()
        entries = self.datasets['race_entries'].copy()
        
        # Merge data: stints has entry_id, so merge stints -> lap_times with suffixes
        stint_data = stints.merge(lap_times, on=['stint_id', 'entry_id'], how='inner', 
                                  suffixes=('_stint', '_lap'))
        stint_data = stint_data.merge(entries[['entry_id', 'driver_id']], on='entry_id', how='left')
        
        # Use tyre_compound from stints (prefer the stint version if both exist)
        if 'tyre_compound_stint' in stint_data.columns and 'tyre_compound_lap' in stint_data.columns:
            stint_data['tyre_compound'] = stint_data['tyre_compound_stint'].fillna(stint_data['tyre_compound_lap'])
        elif 'tyre_compound_stint' not in stint_data.columns and 'tyre_compound_lap' in stint_data.columns:
            stint_data['tyre_compound'] = stint_data['tyre_compound_lap']
        
        # Calculate degradation rate per stint
        degradation = stint_data.groupby(['driver_id', 'stint_id', 'tyre_compound']).agg({
            'degradation_rate': 'mean',
            'lap_in_stint': 'max'
        }).reset_index()
        degradation.columns = ['driver_id', 'stint_id', 'tyre_compound', 'avg_degradation_rate', 'stint_length']
        
        # Average degradation by compound
        compound_degradation = degradation.groupby(['driver_id', 'tyre_compound']).agg({
            'avg_degradation_rate': 'mean',
            'stint_length': 'mean'
        }).reset_index()
        compound_degradation.columns = ['driver_id', 'tyre_compound', 'avg_degradation_compound', 'avg_stint_length_compound']
        
        return degradation, compound_degradation
    
    # ===== TYRE FEATURES =====
    
    def create_tyre_features(self) -> pd.DataFrame:
        """
        Create tyre-related features
        
        Returns:
            DataFrame with tyre metrics
        """
        stints = self.datasets['stints'].copy()
        lap_times = self.datasets['lap_times'].copy()
        
        # Basic tyre info
        tyre_basic = stints[['stint_id', 'tyre_compound', 'fresh_tyre']].copy()
        
        # Tyre age (laps on current set)
        tyre_age = lap_times.groupby('stint_id').agg({
            'lap_in_stint': 'max'
        }).reset_index()
        tyre_age.columns = ['stint_id', 'tyre_age']
        
        # Merge
        tyre_features = tyre_basic.merge(tyre_age, on='stint_id', how='left')
        
        return tyre_features
    
    # ===== TRACK FEATURES =====
    
    def create_track_features(self) -> pd.DataFrame:
        """
        Create track and weather characteristics
        
        Returns:
            DataFrame with track metrics
        """
        gp = self.datasets['grand_prix'].copy()
        circuits = self.datasets['circuits'].copy()
        
        # Merge circuit with GP data
        track_features = gp[['gp_id', 'circuit_id', 'air_temp', 'track_temp', 'weather']].copy()
        track_features = track_features.merge(circuits[['circuit_id', 'circuit_name']], on='circuit_id', how='left')
        
        # Temperature categories
        track_features['temp_range'] = pd.cut(track_features['track_temp'], 
                                             bins=[-np.inf, 10, 20, 30, np.inf],
                                             labels=['Cold', 'Cool', 'Warm', 'Hot'])
        
        # Weather encoding
        weather_map = {'Clear': 1, 'Cloudy': 2, 'Rainy': 3, 'Wet': 4}
        track_features['weather_code'] = track_features['weather'].map(weather_map).fillna(1)
        
        return track_features
    
    # ===== STRATEGIC FEATURES =====
    
    def create_strategic_features(self) -> pd.DataFrame:
        """
        Create race strategy and position-based features
        
        Returns:
            DataFrame with strategic metrics
        """
        lap_times = self.datasets['lap_times'].copy()
        entries = self.datasets['race_entries'].copy()
        pit_stops = self.datasets['pit_stops'].copy()
        
        # Merge to get driver info
        strategy_data = lap_times.merge(entries[['entry_id', 'driver_id', 'gp_id']], on='entry_id', how='left')
        
        # Current position tracking
        position_features = strategy_data.groupby(['entry_id']).agg({
            'position': ['min', 'max', 'mean']
        }).reset_index()
        position_features.columns = ['entry_id', 'best_position', 'worst_position', 'avg_position']
        
        # Pit stop info
        pit_info = pit_stops.groupby('entry_id').agg({
            'pit_stop_id': 'count',
            'pit_duration': 'mean'
        }).reset_index()
        pit_info.columns = ['entry_id', 'num_pit_stops', 'avg_pit_duration']
        
        # Merge
        strategy = position_features.merge(pit_info, on='entry_id', how='left')
        strategy['num_pit_stops'] = strategy['num_pit_stops'].fillna(0)
        strategy['avg_pit_duration'] = strategy['avg_pit_duration'].fillna(0)
        
        return strategy
    
    # ===== RACE CONTEXT FEATURES =====
    
    def create_race_context_features(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Create race-specific context features
        
        Returns:
            Tuple of DataFrames with race context
        """
        lap_times = self.datasets['lap_times'].copy()
        stints = self.datasets['stints'].copy()
        gp = self.datasets['grand_prix'].copy()
        
        # Get max laps per race
        race_laps = lap_times.groupby('entry_id').agg({
            'lap_number': 'max'
        }).reset_index()
        race_laps.columns = ['entry_id', 'total_laps_completed']
        
        # Merge stints with lap_times to get stint laps
        stint_lap_data = stints.merge(
            lap_times.groupby('stint_id')['lap_number'].max().reset_index(),
            on='stint_id', how='left'
        )
        stint_info = stint_lap_data[['stint_id', 'entry_id', 'stint_number', 'lap_number']].copy()
        stint_info.columns = ['stint_id', 'entry_id', 'stint_number', 'laps_in_stint']
        
        return race_laps, stint_info
    
    def build_unified_feature_set(self) -> pd.DataFrame:
        """
        Build comprehensive feature dataset from all components
        
        Returns:
            Complete feature engineering DataFrame
        """
        print("\n" + "="*70)
        print("FEATURE ENGINEERING PIPELINE")
        print("="*70)
        
        # Start with unified view
        print("\n[1/7] Creating unified race view...")
        unified = self.loader.create_unified_race_view()
        
        # Driver features
        print("[2/7] Creating driver features...")
        driver_pace_circuit, driver_pace_overall = self.create_driver_pace_features()
        driver_qual_race = self.create_driver_qualifying_vs_race_features()
        overtakes = self.create_overtaking_features()
        degradation, degradation_compound = self.create_tyre_degradation_features()
        
        # Tyre features
        print("[3/7] Creating tyre features...")
        tyre_features = self.create_tyre_features()
        
        # Track features
        print("[4/7] Creating track features...")
        track_features = self.create_track_features()
        
        # Strategic features
        print("[5/7] Creating strategic features...")
        strategy = self.create_strategic_features()
        
        # Race context
        print("[6/7] Creating race context features...")
        race_laps, stint_info = self.create_race_context_features()
        
        # Merge all features
        print("[7/7] Merging all features...")
        features = unified.copy()
        
        # Add driver pace features
        features = features.merge(driver_pace_overall, on='driver_id', how='left')
        features = features.merge(
            driver_pace_circuit.rename(columns={'circuit_id': 'circuit_id_pace'}),
            left_on=['driver_id', 'circuit_id'],
            right_on=['driver_id', 'circuit_id_pace'],
            how='left'
        )
        
        # Add position strategy
        features = features.merge(strategy, on='entry_id', how='left')
        
        # Add track features
        features = features.merge(track_features, on='gp_id', how='left')
        
        # Add race context
        features = features.merge(race_laps, on='entry_id', how='left')
        
        self.features_df = features
        
        print(f"\n✓ Feature engineering complete!")
        print(f"  Total features created: {features.shape[1]}")
        print(f"  Total records: {features.shape[0]}")
        
        return features
    
    def get_feature_summary(self) -> Dict[str, List[str]]:
        """
        Get summary of all created features
        
        Returns:
            Dictionary mapping feature categories to column names
        """
        feature_categories = {
            'driver_performance': [
                'avg_lap_time_overall', 'best_lap_time_overall', 'avg_speed_overall',
                'avg_lap_time_circuit', 'best_lap_time_circuit', 'avg_speed_circuit'
            ],
            'qualifying': ['grid_position', 'qualified'],
            'overtaking': ['total_positions_gained', 'overtakes_attempt'],
            'tyre_management': ['avg_degradation_rate', 'stint_length'],
            'position_strategy': ['best_position', 'worst_position', 'avg_position', 
                                 'num_pit_stops', 'avg_pit_duration'],
            'track_conditions': ['air_temp', 'track_temp', 'weather', 'weather_code', 'temp_range'],
            'race_context': ['total_laps_completed', 'Year']
        }
        return feature_categories


def main():
    """Test the feature engineer"""
    loader = F1DataLoader("normalized_data")
    engineer = F1FeatureEngineer(loader)
    features = engineer.build_unified_feature_set()
    
    print("\nFeature Summary:")
    summary = engineer.get_feature_summary()
    for category, cols in summary.items():
        print(f"  {category}: {len(cols)} features")
    
    print(f"\nFeatures DataFrame shape: {features.shape}")
    print(f"\nFirst few rows:")
    print(features.head())


if __name__ == "__main__":
    main()
