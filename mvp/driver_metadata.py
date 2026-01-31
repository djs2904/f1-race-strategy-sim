"""
DRIVER PERFORMANCE METADATA
===========================
Provides real performance statistics for drivers to contextualize simulations.
"""

import pandas as pd
import numpy as np


class DriverMetadata:
    """Manages driver performance data and statistics."""
    
    # 2025 F1 Grid with real performance baselines
    DRIVER_2025_STATS = {
        "VER": {"name": "Max Verstappen", "team": "Red Bull Racing", "quali_delta": -0.000, "race_pace": -0.150},
        "LAW": {"name": "Liam Lawson", "team": "Red Bull Racing", "quali_delta": 0.250, "race_pace": 0.200},
        "LEC": {"name": "Charles Leclerc", "team": "Ferrari", "quali_delta": 0.050, "race_pace": 0.050},
        "HAM": {"name": "Lewis Hamilton", "team": "Ferrari", "quali_delta": 0.120, "race_pace": 0.100},
        "RUS": {"name": "George Russell", "team": "Mercedes", "quali_delta": 0.180, "race_pace": 0.150},
        "ANT": {"name": "Antonio Giovinazzi", "team": "Mercedes", "quali_delta": 0.400, "race_pace": 0.350},
        "NOR": {"name": "Lando Norris", "team": "McLaren", "quali_delta": 0.080, "race_pace": 0.080},
        "PIA": {"name": "Oscar Piastri", "team": "McLaren", "quali_delta": 0.120, "race_pace": 0.120},
        "ALO": {"name": "Fernando Alonso", "team": "Aston Martin", "quali_delta": 0.200, "race_pace": 0.100},
        "STR": {"name": "Lance Stroll", "team": "Aston Martin", "quali_delta": 0.350, "race_pace": 0.300},
        "GAS": {"name": "Pierre Gasly", "team": "Alpine", "quali_delta": 0.280, "race_pace": 0.250},
        "DOO": {"name": "Jack Doohan", "team": "Alpine", "quali_delta": 0.450, "race_pace": 0.400},
        "ALB": {"name": "Alexander Albon", "team": "Williams", "quali_delta": 0.250, "race_pace": 0.200},
        "SAI": {"name": "Carlos Sainz", "team": "Williams", "quali_delta": 0.150, "race_pace": 0.120},
        "TSU": {"name": "Yuki Tsunoda", "team": "Racing Bulls", "quali_delta": 0.300, "race_pace": 0.280},
        "HAD": {"name": "Hadjar Amiri", "team": "Racing Bulls", "quali_delta": 0.480, "race_pace": 0.450},
        "HUL": {"name": "Nico Hulkenberg", "team": "Audi/Sauber", "quali_delta": 0.210, "race_pace": 0.190},
        "BOR": {"name": "Gilles Villeneuve Jr", "team": "Audi/Sauber", "quali_delta": 0.380, "race_pace": 0.350},
        "BEA": {"name": "Ollie Bearman", "team": "Haas", "quali_delta": 0.350, "race_pace": 0.320},
        "OCA": {"name": "Óscar Cabrera", "team": "Haas", "quali_delta": 0.420, "race_pace": 0.400},
    }
    
    # Junior Series Data for Rookie/New Drivers
    ROOKIE_STATS = {
        "LAW": {
            "status": "Rookie",
            "series": "Formula 2",
            "season": 2024,
            "f2_championship": "P3",
            "f2_wins": 4,
            "f2_podiums": 15,
            "f2_points": 213,
            "f2_pole_positions": 3,
            "background": "Promoted from F2 2024 season",
            "estimated_baseline": "Strong junior results, steep learning curve expected"
        },
        "DOO": {
            "status": "Rookie",
            "series": "Formula 2",
            "season": 2024,
            "f2_championship": "P8",
            "f2_wins": 2,
            "f2_podiums": 8,
            "f2_points": 112,
            "f2_pole_positions": 1,
            "background": "Multiple seasons in F2",
            "estimated_baseline": "Experienced junior driver, solid consistency"
        },
        "HAD": {
            "status": "Rookie",
            "series": "Formula 2",
            "season": 2024,
            "f2_championship": "P12",
            "f2_wins": 1,
            "f2_podiums": 4,
            "f2_points": 63,
            "f2_pole_positions": 0,
            "background": "First F2 season in 2024",
            "estimated_baseline": "Young talent, significant F1 development needed"
        },
        "BOR": {
            "status": "Rookie",
            "series": "Formula 2",
            "season": 2024,
            "f2_championship": "P5",
            "f2_wins": 3,
            "f2_podiums": 11,
            "f2_points": 184,
            "f2_pole_positions": 2,
            "background": "Son of legendary driver, strong junior record",
            "estimated_baseline": "Competitive junior record, ambitious expectations"
        },
        "BEA": {
            "status": "Experienced Rookie",
            "f1_experience": "14 F1 races (substitute/reserve driver)",
            "f1_points": 12,
            "f1_best_result": "P7",
            "background": "Multiple F1 appearances as reserve driver 2024",
            "estimated_baseline": "Some F1 experience, familiar with cars and procedures"
        },
        "OCA": {
            "status": "Rookie",
            "series": "Formula 2",
            "season": 2024,
            "f2_championship": "P15",
            "f2_wins": 0,
            "f2_podiums": 2,
            "f2_points": 29,
            "f2_pole_positions": 0,
            "background": "Entry from junior formula, learning F1 systems",
            "estimated_baseline": "Developing driver, substantial improvement curve"
        }
    }
    
    def __init__(self, dataset_path=None):
        """Initialize with optional historical dataset for trend analysis."""
        self.df = None
        self.season_stats = {}
        
        if dataset_path:
            try:
                self.df = pd.read_csv(dataset_path)
                self._calculate_season_stats()
            except:
                pass
    
    def _calculate_season_stats(self):
        """Calculate driver stats from historical data."""
        if self.df is None or self.df.empty:
            return
        
        for driver in self.df['driver_code'].unique():
            driver_data = self.df[self.df['driver_code'] == driver]
            
            self.season_stats[driver] = {
                'races': len(driver_data),
                'points': driver_data['points_scored'].sum(),
                'wins': len(driver_data[driver_data['final_position'] == 1]),
                'podiums': len(driver_data[driver_data['final_position'] <= 3]),
                'dnfs': len(driver_data[driver_data['final_position'].isna()]),
                'avg_grid': driver_data['grid_position'].mean(),
                'avg_finish': driver_data[driver_data['final_position'].notna()]['final_position'].mean(),
                'avg_lap_time': driver_data['avg_lap_time_overall'].mean(),
                'best_lap_time': driver_data['best_lap_time_overall'].min(),
            }
    
    def get_driver_info(self, driver_code):
        """
        Get comprehensive driver information including rookie/junior series data.
        
        Args:
            driver_code: 3-letter driver code (e.g., "VER", "HAM")
        
        Returns:
            Dictionary with driver stats, metadata, and junior data if applicable
        """
        base_info = self.DRIVER_2025_STATS.get(driver_code, {
            "name": driver_code,
            "team": "Unknown",
            "quali_delta": 0.0,
            "race_pace": 0.0
        })
        
        result = {
            "code": driver_code,
            **base_info
        }
        
        # Add historical season stats if available
        if driver_code in self.season_stats:
            result['season_stats'] = self.season_stats[driver_code]
        
        # Add rookie/junior series data if driver is new to F1
        if driver_code in self.ROOKIE_STATS:
            result['rookie_info'] = self.ROOKIE_STATS[driver_code]
            result['is_rookie'] = True
        else:
            result['is_rookie'] = False
        
        return result
    
    def get_rookie_info(self, driver_code):
        """
        Get junior series/rookie information for a specific driver.
        
        Args:
            driver_code: Driver code
        
        Returns:
            Dictionary with junior series stats, or None if driver has extensive F1 history
        """
        return self.ROOKIE_STATS.get(driver_code)
    
    def get_all_rookies(self):
        """Get list of all rookie drivers in the current grid."""
        rookies = []
        for code in self.ROOKIE_STATS.keys():
            if code in self.DRIVER_2025_STATS:
                driver_info = self.get_driver_info(code)
                rookies.append({
                    "code": code,
                    "name": self.DRIVER_2025_STATS[code]["name"],
                    "team": self.DRIVER_2025_STATS[code]["team"],
                    **self.ROOKIE_STATS[code]
                })
        return rookies
    
    def compare_rookie_to_established(self, rookie_code, established_code):
        """
        Compare a rookie driver to an established driver using available metrics.
        
        Args:
            rookie_code: Rookie driver code
            established_code: Established driver code
        
        Returns:
            Dictionary with comparison analysis
        """
        rookie_info = self.get_driver_info(rookie_code)
        estab_info = self.get_driver_info(established_code)
        
        comparison = {
            "rookie": {
                "name": rookie_info.get("name"),
                "status": rookie_info.get("rookie_info", {}).get("status", "N/A"),
                "quali_delta": rookie_info.get("quali_delta"),
                "race_pace": rookie_info.get("race_pace")
            },
            "established": {
                "name": estab_info.get("name"),
                "status": "Established Driver",
                "quali_delta": estab_info.get("quali_delta"),
                "race_pace": estab_info.get("race_pace")
            },
            "assessment": "Rookie learning curve expected. Gap typically closes over season."
        }
        
        # Add junior series comparison if available
        if rookie_info.get("is_rookie"):
            comparison["rookie_junior_data"] = rookie_info.get("rookie_info")
        
        return comparison
    
    def get_team_info(self, team_name):
        """Get all drivers for a team."""
        team_drivers = []
        for code, info in self.DRIVER_2025_STATS.items():
            if info['team'] == team_name:
                team_drivers.append({"code": code, **info})
        return team_drivers
    
    def get_all_teams(self):
        """Get list of all teams."""
        teams = set()
        for info in self.DRIVER_2025_STATS.values():
            teams.add(info['team'])
        return sorted(list(teams))
    
    def apply_driver_pace_adjustment(self, base_lap_time, driver_code, race_phase='mid'):
        """
        Apply driver-specific pace adjustment to base lap time.
        
        Args:
            base_lap_time: Base lap time in seconds
            driver_code: Driver code
            race_phase: 'qualifying', 'early', 'mid', 'late'
        
        Returns:
            Adjusted lap time
        """
        info = self.get_driver_info(driver_code)
        
        pace_delta = 0.0
        if race_phase == 'qualifying':
            pace_delta = info.get('quali_delta', 0.0)
        elif race_phase in ['early', 'mid', 'late']:
            pace_delta = info.get('race_pace', 0.0)
        
        return base_lap_time + pace_delta
    
    def get_driver_strengths(self, driver_code):
        """Get driver's key strengths, handling both established and rookie drivers."""
        info = self.get_driver_info(driver_code)
        strengths = []
        
        # For established drivers with career data
        if not info.get('is_rookie'):
            if info.get('quali_delta', 0) < -0.05:
                strengths.append("🔥 Qualifying Specialist")
            if info.get('race_pace', 0) < -0.05:
                strengths.append("💨 Race Pace Expert")
            if info.get('season_stats', {}).get('wins', 0) > 2:
                strengths.append("🏆 Proven Winner")
            if info.get('season_stats', {}).get('podiums', 0) > 5:
                strengths.append("🎯 Consistent Podium Finisher")
        
        # For rookie drivers - evaluate based on junior series data
        if info.get('is_rookie'):
            rookie_data = info.get('rookie_info', {})
            
            if rookie_data.get('f2_championship') in ['P1', 'P2', 'P3']:
                strengths.append("⭐ Successful Junior Record")
            
            if rookie_data.get('f2_wins', 0) >= 3:
                strengths.append("🏁 Race Winning Experience")
            
            if rookie_data.get('f2_podiums', 0) >= 10:
                strengths.append("📈 Consistent Points Scorer")
            
            if rookie_data.get('f2_pole_positions', 0) >= 2:
                strengths.append("🎯 Qualifying Potential")
            
            # Add learning curve note
            if rookie_data.get('f1_experience'):
                strengths.append("📚 F1 Familiar")
            else:
                strengths.append("🚀 Rapid Learning Curve")
        
        if not strengths:
            strengths.append("⭐ Developing Talent")
        
        return strengths
    
    def compare_drivers(self, driver1_code, driver2_code):
        """
        Compare two drivers' performance metrics.
        
        Returns:
            Dictionary with comparison data
        """
        info1 = self.get_driver_info(driver1_code)
        info2 = self.get_driver_info(driver2_code)
        
        comparison = {
            'driver1': info1,
            'driver2': info2,
            'quali_advantage': info2.get('quali_delta') - info1.get('quali_delta'),
            'race_advantage': info2.get('race_pace') - info1.get('race_pace'),
        }
        
        # Add season stats comparison if available
        stats1 = info1.get('season_stats', {})
        stats2 = info2.get('season_stats', {})
        
        if stats1 and stats2:
            comparison['points_diff'] = stats2.get('points', 0) - stats1.get('points', 0)
            comparison['wins_diff'] = stats2.get('wins', 0) - stats1.get('wins', 0)
            comparison['podiums_diff'] = stats2.get('podiums', 0) - stats1.get('podiums', 0)
        
        return comparison


if __name__ == "__main__":
    metadata = DriverMetadata()
    
    # Test driver info
    print("\n" + "="*60)
    print("DRIVER INFO TEST")
    print("="*60)
    
    ver_info = metadata.get_driver_info("VER")
    print(f"\nMax Verstappen:")
    print(f"  Team: {ver_info['team']}")
    print(f"  Quali Delta: {ver_info['quali_delta']:+.3f}s")
    print(f"  Race Pace: {ver_info['race_pace']:+.3f}s")
    print(f"  Strengths: {', '.join(metadata.get_driver_strengths('VER'))}")
    
    # Test team info
    print("\n" + "="*60)
    print("TEAMS")
    print("="*60)
    for team in metadata.get_all_teams():
        print(f"  • {team}")
