"""
Data Validation Module for F1 ML Pipeline
Performs comprehensive data quality checks and referential integrity validation
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple
from data_loader import F1DataLoader


class F1DataValidator:
    """Data quality validation and integrity checking"""
    
    def __init__(self, loader: F1DataLoader):
        """
        Initialize validator with data loader
        
        Args:
            loader: F1DataLoader instance
        """
        self.loader = loader
        self.datasets = loader.get_all_datasets()
        self.validation_report = {}
    
    def check_missing_values(self) -> Dict[str, Dict]:
        """
        Check for missing values in all datasets
        
        Returns:
            Dictionary with missing value statistics
        """
        report = {}
        for name, df in self.datasets.items():
            n_rows, n_cols = df.shape
            if n_rows == 0 or n_cols == 0:
                report[name] = {
                    'total_missing': 0,
                    'pct_missing': 0.0,
                    'columns_with_missing': {},
                    'columns_pct_missing': {}
                }
                continue

            missing = df.isnull().sum()
            # Percent missing per column
            missing_pct = (missing / n_rows * 100).round(2)
            total_missing = int(missing.sum())
            pct_missing_total = round(total_missing / (n_rows * n_cols) * 100, 2)

            report[name] = {
                'total_missing': total_missing,
                'pct_missing': pct_missing_total,
                'columns_with_missing': missing[missing > 0].to_dict(),
                'columns_pct_missing': missing_pct[missing_pct > 0].to_dict()
            }
        return report
    
    def check_referential_integrity(self) -> Dict[str, List[str]]:
        """
        Validate foreign key relationships across datasets
        
        Returns:
            Dictionary with integrity check results and any issues found
        """
        issues = {}
        
        # Helper to get column set safely
        def _unique_set(ds_name: str, col: str):
            df = self.datasets.get(ds_name)
            if df is None or col not in df.columns:
                return set()
            return set(df[col].dropna().unique())

        # Check driver_id references
        valid_drivers = _unique_set('drivers', 'driver_id')
        for name in ['race_entries', 'driver_seasons']:
            df = self.datasets.get(name)
            if df is None or 'driver_id' not in df.columns:
                continue
            invalid = df[~df['driver_id'].isin(valid_drivers)]
            if len(invalid) > 0:
                issues[f"{name}_invalid_driver_id"] = invalid.index.tolist()

        # Check team_id references
        valid_teams = _unique_set('teams', 'team_id')
        for name in ['race_entries', 'driver_seasons']:
            df = self.datasets.get(name)
            if df is None or 'team_id' not in df.columns:
                continue
            invalid = df[~df['team_id'].isin(valid_teams)]
            if len(invalid) > 0:
                issues[f"{name}_invalid_team_id"] = invalid.index.tolist()

        # Check circuit_id references
        valid_circuits = _unique_set('circuits', 'circuit_id')
        gp = self.datasets.get('grand_prix')
        if gp is not None and 'circuit_id' in gp.columns:
            invalid = gp[~gp['circuit_id'].isin(valid_circuits)]
            if len(invalid) > 0:
                issues["gp_invalid_circuit_id"] = invalid.index.tolist()

        # Check season_id references
        valid_seasons = _unique_set('seasons', 'season_id')
        for name in ['grand_prix', 'driver_seasons']:
            df = self.datasets.get(name)
            if df is None or 'season_id' not in df.columns:
                continue
            invalid = df[~df['season_id'].isin(valid_seasons)]
            if len(invalid) > 0:
                issues[f"{name}_invalid_season_id"] = invalid.index.tolist()

        # Check gp_id references in race_entries
        valid_gps = _unique_set('grand_prix', 'gp_id')
        re = self.datasets.get('race_entries')
        if re is not None and 'gp_id' in re.columns:
            invalid = re[~re['gp_id'].isin(valid_gps)]
            if len(invalid) > 0:
                issues["race_entries_invalid_gp_id"] = invalid.index.tolist()

        return issues
    
    def check_data_types(self) -> Dict[str, Dict]:
        """
        Validate data types and identify potential type issues
        
        Returns:
            Dictionary with data type analysis
        """
        report = {}
        for name, df in self.datasets.items():
            # Convert dtypes to strings for better readability and serialization
            dtypes = df.dtypes.apply(lambda x: str(x)).to_dict()

            # Numeric and string columns
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            string_cols = df.select_dtypes(include=['object']).columns.tolist()

            # Robust datetime detection
            datetime_cols = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]

            report[name] = {
                'dtypes': dtypes,
                'numeric_cols': numeric_cols,
                'string_cols': string_cols,
                'datetime_cols': datetime_cols
            }
        return report
    
    def check_duplicates(self) -> Dict[str, int]:
        """
        Check for duplicate rows in each dataset
        
        Returns:
            Dictionary with duplicate counts
        """
        report = {}
        for name, df in self.datasets.items():
            duplicates = df.duplicated().sum()
            report[name] = duplicates
        return report
    
    def check_numeric_ranges(self) -> Dict[str, Dict]:
        """
        Check for anomalies in numeric values (negative temperatures, impossible positions, etc.)
        
        Returns:
            Dictionary with anomaly report
        """
        anomalies = {}
        
        # Check temperatures
        gp = self.datasets['grand_prix']
        if 'track_temp' in gp.columns:
            invalid_track_temp = gp[(gp['track_temp'] < -100) | (gp['track_temp'] > 100)]
            if len(invalid_track_temp) > 0:
                anomalies['invalid_track_temperatures'] = len(invalid_track_temp)
        
        if 'air_temp' in gp.columns:
            invalid_air_temp = gp[(gp['air_temp'] < -100) | (gp['air_temp'] > 100)]
            if len(invalid_air_temp) > 0:
                anomalies['invalid_air_temperatures'] = len(invalid_air_temp)
        
        # Check positions
        re = self.datasets['race_entries']
        if 'grid_position' in re.columns:
            invalid_grid = re[(re['grid_position'] < 1) | (re['grid_position'] > 30)]
            if len(invalid_grid) > 0:
                anomalies['invalid_grid_positions'] = len(invalid_grid)
        
        # Check lap times (should be positive)
        lt = self.datasets['lap_times']
        if 'lap_time' in lt.columns:
            invalid_lap_time = lt[lt['lap_time'] <= 0]
            if len(invalid_lap_time) > 0:
                anomalies['invalid_lap_times'] = len(invalid_lap_time)
        
        return anomalies
    
    def run_full_validation(self) -> Dict:
        """
        Run all validation checks and compile report
        
        Returns:
            Comprehensive validation report
        """
        print("\n" + "="*70)
        print("F1 DATA VALIDATION REPORT")
        print("="*70)
        
        # Missing values
        print("\n[1/5] CHECKING MISSING VALUES...")
        missing_report = self.check_missing_values()
        self.validation_report['missing_values'] = missing_report
        for name, stats in missing_report.items():
            if stats['total_missing'] > 0:
                print(f"  ⚠ {name}: {stats['total_missing']} missing values ({stats['pct_missing']}%)")
                for col, pct in stats['columns_pct_missing'].items():
                    print(f"    - {col}: {pct}%")
            else:
                print(f"  ✓ {name}: No missing values")
        
        # Referential integrity
        print("\n[2/5] CHECKING REFERENTIAL INTEGRITY...")
        integrity_issues = self.check_referential_integrity()
        self.validation_report['referential_integrity'] = integrity_issues
        if integrity_issues:
            print(f"  ⚠ Found {len(integrity_issues)} integrity issues:")
            for issue, indices in integrity_issues.items():
                print(f"    - {issue}: {len(indices)} records")
        else:
            print("  ✓ All referential integrity checks passed")
        
        # Data types
        print("\n[3/5] CHECKING DATA TYPES...")
        dtype_report = self.check_data_types()
        self.validation_report['data_types'] = dtype_report
        for name, stats in dtype_report.items():
            print(f"  ✓ {name}:")
            print(f"    - Numeric: {len(stats['numeric_cols'])}, String: {len(stats['string_cols'])}, DateTime: {len(stats['datetime_cols'])}")
        
        # Duplicates
        print("\n[4/5] CHECKING FOR DUPLICATES...")
        duplicates = self.check_duplicates()
        self.validation_report['duplicates'] = duplicates
        has_duplicates = False
        for name, count in duplicates.items():
            if count > 0:
                print(f"  ⚠ {name}: {count} duplicate rows")
                has_duplicates = True
        if not has_duplicates:
            print("  ✓ No duplicate rows found")
        
        # Numeric anomalies
        print("\n[5/5] CHECKING NUMERIC RANGES...")
        anomalies = self.check_numeric_ranges()
        self.validation_report['numeric_anomalies'] = anomalies
        if anomalies:
            print(f"  ⚠ Found {len(anomalies)} numeric anomalies:")
            for anomaly, count in anomalies.items():
                print(f"    - {anomaly}: {count} records")
        else:
            print("  ✓ No numeric anomalies detected")
        
        # Summary
        print("\n" + "="*70)
        print("VALIDATION SUMMARY")
        print("="*70)
        total_issues = len(integrity_issues) + sum(duplicates.values()) + len(anomalies)
        missing_total = sum(stats['total_missing'] for stats in missing_report.values())
        print(f"Total missing values across all datasets: {missing_total}")
        print(f"Total data integrity issues: {total_issues}")
        print("="*70 + "\n")
        
        return self.validation_report


def main():
    """Test the data validator"""
    loader = F1DataLoader("normalized_data")
    validator = F1DataValidator(loader)
    report = validator.run_full_validation()


if __name__ == "__main__":
    main()
