import pandas as pd
import numpy as np
import pytest
from feature_engineering import F1FeatureEngineer


class DummyLoader:
    def __init__(self, datasets):
        self._datasets = datasets

    def get_all_datasets(self):
        return self._datasets
    
    def create_unified_race_view(self):
        return pd.DataFrame({
            'entry_id': [1, 2],
            'gp_id': [1, 1],
            'driver_id': [1, 2],
            'team_id': [1, 1]
        })


def test_driver_pace_features():
    """Test driver pace feature creation"""
    lap_times = pd.DataFrame({
        'entry_id': [1, 1, 2, 2],
        'stint_id': [1, 1, 2, 2],
        'lap_time': [100.5, 100.3, 101.2, 101.0],
        'speed_fl': [300, 301, 299, 298]
    })
    
    race_entries = pd.DataFrame({
        'entry_id': [1, 2],
        'driver_id': [1, 2],
        'gp_id': [1, 1],
        'circuit_id': [1, 1]
    })
    
    grand_prix = pd.DataFrame({
        'gp_id': [1],
        'circuit_id': [1]
    })
    
    circuits = pd.DataFrame({
        'circuit_id': [1],
        'circuit_name': ['Monaco']
    })
    
    datasets = {
        'lap_times': lap_times,
        'race_entries': race_entries,
        'grand_prix': grand_prix,
        'circuits': circuits,
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'stints': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    circuit_pace, overall_pace = engineer.create_driver_pace_features()
    
    assert not circuit_pace.empty
    assert not overall_pace.empty
    assert 'avg_lap_time_overall' in overall_pace.columns
    assert 'best_lap_time_overall' in overall_pace.columns


def test_overtaking_features():
    """Test overtaking feature creation"""
    lap_times = pd.DataFrame({
        'entry_id': [1, 1, 2, 2],
        'positions_gained': [1, 1, -1, 0],
        'gp_id': [1, 1, 1, 1]
    })
    
    race_entries = pd.DataFrame({
        'entry_id': [1, 2],
        'driver_id': [1, 2],
        'gp_id': [1, 1]
    })
    
    datasets = {
        'lap_times': lap_times,
        'race_entries': race_entries,
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'grand_prix': pd.DataFrame(),
        'circuits': pd.DataFrame(),
        'stints': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    overtakes = engineer.create_overtaking_features()
    
    assert not overtakes.empty
    assert 'total_positions_gained' in overtakes.columns
    assert 'overtakes_attempt' in overtakes.columns
    assert overtakes[overtakes['driver_id'] == 1]['total_positions_gained'].values[0] == 2


def test_tyre_degradation_features():
    """Test tyre degradation feature creation"""
    lap_times = pd.DataFrame({
        'entry_id': [1, 1, 2, 2],
        'stint_id': [1, 1, 2, 2],
        'lap_in_stint': [1, 2, 1, 2],
        'degradation_rate': [0.1, 0.15, 0.12, 0.14],
        'tyre_compound': ['soft', 'soft', 'medium', 'medium']
    })
    
    stints = pd.DataFrame({
        'stint_id': [1, 2],
        'entry_id': [1, 2],
        'stint_number': [1, 1],
        'tyre_compound': ['soft', 'medium'],
        'fresh_tyre': [1, 1]
    })
    
    race_entries = pd.DataFrame({
        'entry_id': [1, 2],
        'driver_id': [1, 2]
    })
    
    datasets = {
        'lap_times': lap_times,
        'stints': stints,
        'race_entries': race_entries,
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'grand_prix': pd.DataFrame(),
        'circuits': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    degradation, compound_deg = engineer.create_tyre_degradation_features()
    
    assert not degradation.empty
    assert not compound_deg.empty
    assert 'avg_degradation_rate' in degradation.columns
    assert 'stint_length' in degradation.columns


def test_tyre_features():
    """Test basic tyre feature creation"""
    stints = pd.DataFrame({
        'stint_id': [1, 2],
        'tyre_compound': ['soft', 'hard'],
        'fresh_tyre': [1, 0]
    })
    
    lap_times = pd.DataFrame({
        'stint_id': [1, 1, 2, 2],
        'lap_in_stint': [1, 5, 1, 10]
    })
    
    datasets = {
        'stints': stints,
        'lap_times': lap_times,
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'grand_prix': pd.DataFrame(),
        'circuits': pd.DataFrame(),
        'race_entries': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    tyre_feat = engineer.create_tyre_features()
    
    assert not tyre_feat.empty
    assert 'tyre_age' in tyre_feat.columns
    assert 'tyre_compound' in tyre_feat.columns


def test_track_features():
    """Test track feature creation"""
    gp = pd.DataFrame({
        'gp_id': [1, 2],
        'circuit_id': [1, 2],
        'air_temp': [20.0, 15.0],
        'track_temp': [35.0, 25.0],
        'weather': ['Clear', 'Rainy']
    })
    
    circuits = pd.DataFrame({
        'circuit_id': [1, 2],
        'circuit_name': ['Monaco', 'Monza']
    })
    
    datasets = {
        'grand_prix': gp,
        'circuits': circuits,
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'race_entries': pd.DataFrame(),
        'stints': pd.DataFrame(),
        'lap_times': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    track_feat = engineer.create_track_features()
    
    assert not track_feat.empty
    assert 'weather_code' in track_feat.columns
    assert 'temp_range' in track_feat.columns
    assert track_feat[track_feat['gp_id'] == 1]['weather_code'].values[0] == 1.0  # Clear
    assert track_feat[track_feat['gp_id'] == 2]['weather_code'].values[0] == 3.0  # Rainy


def test_strategic_features():
    """Test strategic feature creation"""
    lap_times = pd.DataFrame({
        'entry_id': [1, 1, 2, 2],
        'position': [5, 4, 1, 2],
        'gp_id': [1, 1, 1, 1]
    })
    
    race_entries = pd.DataFrame({
        'entry_id': [1, 2],
        'driver_id': [1, 2],
        'gp_id': [1, 1]
    })
    
    pit_stops = pd.DataFrame({
        'entry_id': [1, 1, 2],
        'pit_stop_id': [1, 2, 1],
        'pit_duration': [3.5, 3.6, 3.4]
    })
    
    datasets = {
        'lap_times': lap_times,
        'race_entries': race_entries,
        'pit_stops': pit_stops,
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'grand_prix': pd.DataFrame(),
        'circuits': pd.DataFrame(),
        'stints': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    strategy = engineer.create_strategic_features()
    
    assert not strategy.empty
    assert 'best_position' in strategy.columns
    assert 'num_pit_stops' in strategy.columns
    assert strategy[strategy['entry_id'] == 1]['num_pit_stops'].values[0] == 2


def test_race_context_features():
    """Test race context feature creation"""
    lap_times = pd.DataFrame({
        'entry_id': [1, 1, 1, 2, 2],
        'stint_id': [1, 1, 2, 3, 3],
        'lap_number': [1, 2, 3, 1, 2]
    })
    
    stints = pd.DataFrame({
        'stint_id': [1, 2, 3],
        'entry_id': [1, 1, 2],
        'stint_number': [1, 2, 1]
    })
    
    datasets = {
        'lap_times': lap_times,
        'stints': stints,
        'grand_prix': pd.DataFrame(),
        'drivers': pd.DataFrame({'driver_id': [1, 2]}),
        'race_entries': pd.DataFrame(),
        'circuits': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    race_laps, stint_info = engineer.create_race_context_features()
    
    assert not race_laps.empty
    assert 'total_laps_completed' in race_laps.columns
    assert race_laps[race_laps['entry_id'] == 1]['total_laps_completed'].values[0] == 3


def test_feature_summary():
    """Test feature summary generation"""
    datasets = {
        'lap_times': pd.DataFrame(),
        'race_entries': pd.DataFrame(),
        'drivers': pd.DataFrame(),
        'grand_prix': pd.DataFrame(),
        'circuits': pd.DataFrame(),
        'stints': pd.DataFrame(),
        'pit_stops': pd.DataFrame(),
        'seasons': pd.DataFrame(),
        'teams': pd.DataFrame()
    }
    
    loader = DummyLoader(datasets)
    engineer = F1FeatureEngineer(loader)
    summary = engineer.get_feature_summary()
    
    assert 'driver_performance' in summary
    assert 'tyre_management' in summary
    assert 'position_strategy' in summary
    assert 'track_conditions' in summary
