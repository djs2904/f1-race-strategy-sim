"""
Data Loader Module for F1 ML Pipeline
Handles unified loading and basic integration of normalized CSV files
"""

import pandas as pd
import os
from pathlib import Path
from typing import Dict, Tuple, Optional


class F1DataLoader:
    """Unified data loading class for F1 normalized datasets"""
    
    def __init__(self, data_dir: str = "normalized_data"):
        """
        Initialize the data loader
        
        Args:
            data_dir: Path to the normalized_data directory
        """
        self.data_dir = Path(data_dir)
        self.datasets = {}
        self.load_all_datasets()
    
    def load_all_datasets(self) -> Dict[str, pd.DataFrame]:
        """
        Load all normalized CSV files
        
        Returns:
            Dictionary mapping dataset names to DataFrames
        """
        csv_files = {
            'circuits': 'circuits.csv',
            'driver_seasons': 'driver_seasons.csv',
            'drivers': 'drivers.csv',
            'grand_prix': 'grand_prix.csv',
            'lap_times': 'lap_times.csv',
            'pit_stops': 'pit_stops.csv',
            'race_entries': 'race_entries.csv',
            'seasons': 'seasons.csv',
            'stints': 'stints.csv',
            'teams': 'teams.csv'
        }
        
        for name, filename in csv_files.items():
            filepath = self.data_dir / filename
            if filepath.exists():
                try:
                    df = pd.read_csv(filepath)
                    # Clean column names - strip whitespace and newlines
                    df.columns = df.columns.str.strip()
                    self.datasets[name] = df
                    print(f"✓ Loaded {name}: {self.datasets[name].shape[0]} rows × {self.datasets[name].shape[1]} columns")
                except Exception as e:
                    print(f"✗ Error loading {name}: {str(e)}")
            else:
                print(f"✗ File not found: {filepath}")
        
        return self.datasets
    
    def get_dataset(self, name: str) -> Optional[pd.DataFrame]:
        """
        Retrieve a specific dataset
        
        Args:
            name: Name of the dataset
            
        Returns:
            DataFrame or None if not found
        """
        return self.datasets.get(name)
    
    def get_all_datasets(self) -> Dict[str, pd.DataFrame]:
        """Get all loaded datasets"""
        return self.datasets
    
    def create_unified_race_view(self) -> pd.DataFrame:
        """
        Create a unified dataset combining race, driver, team, and circuit information
        
        Returns:
            Merged DataFrame with comprehensive race data
        """
        # Start with race entries
        unified = self.datasets['race_entries'].copy()
        
        # Join drivers (we have driver_id directly in race_entries)
        unified = unified.merge(
            self.datasets['drivers'][['driver_id', 'driver_code', 'driver_number']],
            on='driver_id',
            how='left'
        )
        
        # Join teams (we have team_id directly in race_entries)
        unified = unified.merge(
            self.datasets['teams'][['team_id', 'team_name']],
            on='team_id',
            how='left'
        )
        
        # Join Grand Prix info
        unified = unified.merge(
            self.datasets['grand_prix'][['gp_id', 'season_id', 'circuit_id', 'round_number', 
                                          'gp_name', 'air_temp', 'track_temp', 'weather']],
            on='gp_id',
            how='left'
        )
        
        # Join circuit info
        unified = unified.merge(
            self.datasets['circuits'][['circuit_id', 'circuit_name']],
            on='circuit_id',
            how='left'
        )
        
        # Join season info
        unified = unified.merge(
            self.datasets['seasons'][['season_id', 'Year']],
            on='season_id',
            how='left'
        )
        
        print(f"✓ Created unified race view: {unified.shape[0]} rows × {unified.shape[1]} columns")
        return unified
    
    def get_dataset_info(self) -> Dict:
        """
        Get information about all loaded datasets
        
        Returns:
            Dictionary with dataset statistics
        """
        info = {}
        for name, df in self.datasets.items():
            info[name] = {
                'rows': df.shape[0],
                'columns': df.shape[1],
                'columns_list': df.columns.tolist(),
                'dtypes': df.dtypes.to_dict(),
                'missing_values': df.isnull().sum().to_dict()
            }
        return info
    
    def print_dataset_info(self):
        """Print detailed information about all datasets"""
        info = self.get_dataset_info()
        for name, stats in info.items():
            print(f"\n{'='*60}")
            print(f"Dataset: {name.upper()}")
            print(f"{'='*60}")
            print(f"Shape: {stats['rows']} rows × {stats['columns']} columns")
            print(f"\nColumns: {', '.join(stats['columns_list'])}")
            print(f"\nData Types:\n{pd.Series(stats['dtypes'])}")
            print(f"\nMissing Values:\n{pd.Series(stats['missing_values'])}")


def main():
    """Test the data loader"""
    loader = F1DataLoader("normalized_data")
    
    print("\n" + "="*60)
    print("F1 DATA LOADER - DATASET SUMMARY")
    print("="*60)
    
    # Print dataset info
    loader.print_dataset_info()
    
    # Create unified view
    print("\n" + "="*60)
    print("CREATING UNIFIED RACE VIEW")
    print("="*60)
    unified = loader.create_unified_race_view()
    print(f"\nUnified view columns: {unified.columns.tolist()}")
    print(f"\nFirst 5 rows of unified view:")
    print(unified.head())


if __name__ == "__main__":
    main()
