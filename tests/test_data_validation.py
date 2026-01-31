import pandas as pd
import pytest

from data_validation import F1DataValidator


class DummyLoader:
    def __init__(self, datasets):
        self._datasets = datasets

    def get_all_datasets(self):
        return self._datasets


def make_df(data, columns=None):
    return pd.DataFrame(data, columns=columns)


def test_missing_values_handles_empty_df():
    datasets = {'empty': pd.DataFrame(columns=['a', 'b'])}
    loader = DummyLoader(datasets)
    v = F1DataValidator(loader)
    report = v.check_missing_values()
    assert report['empty']['total_missing'] == 0
    assert report['empty']['pct_missing'] == 0.0
    assert report['empty']['columns_with_missing'] == {}


def test_datetime_detection_in_data_types():
    df = pd.DataFrame({'ts': pd.to_datetime(['2020-01-01', '2020-01-02']), 'val': [1, 2]})
    datasets = {'x': df}
    loader = DummyLoader(datasets)
    v = F1DataValidator(loader)
    dt_report = v.check_data_types()
    assert 'ts' in dt_report['x']['datetime_cols']


def test_referential_integrity_detects_invalid_driver_and_team():
    drivers = pd.DataFrame({'driver_id': [1]})
    teams = pd.DataFrame({'team_id': [10]})
    race_entries = pd.DataFrame({'driver_id': [2, 1], 'team_id': [10, 11], 'gp_id': [100, 100]})
    grand_prix = pd.DataFrame({'gp_id': [100]})

    datasets = {
        'drivers': drivers,
        'teams': teams,
        'race_entries': race_entries,
        'grand_prix': grand_prix
    }
    loader = DummyLoader(datasets)
    v = F1DataValidator(loader)
    issues = v.check_referential_integrity()
    assert 'race_entries_invalid_driver_id' in issues
    assert 'race_entries_invalid_team_id' in issues


def test_duplicates_count():
    df = pd.DataFrame([{'a': 1}, {'a': 1}, {'a': 2}])
    datasets = {'t': df}
    loader = DummyLoader(datasets)
    v = F1DataValidator(loader)
    dup = v.check_duplicates()
    assert dup['t'] == 1


def test_numeric_ranges_detected():
    gp = pd.DataFrame({'track_temp': [0, 150], 'air_temp': [-200, 10]})
    re = pd.DataFrame({'grid_position': [0, 5]})
    lt = pd.DataFrame({'lap_time': [1.2, -0.5]})
    datasets = {'grand_prix': gp, 'race_entries': re, 'lap_times': lt}
    loader = DummyLoader(datasets)
    v = F1DataValidator(loader)
    anomalies = v.check_numeric_ranges()
    assert anomalies['invalid_track_temperatures'] == 1
    assert anomalies['invalid_air_temperatures'] == 1
    assert anomalies['invalid_grid_positions'] == 1
    assert anomalies['invalid_lap_times'] == 1
