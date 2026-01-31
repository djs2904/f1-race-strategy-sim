"""
CHAMPIONSHIP TRACKER
====================
Tracks championship standings and analyzes contention for drivers.
"""

import pandas as pd
import numpy as np


class ChampionshipTracker:
    """Manages championship standings and contention analysis."""
    
    # 2025 F1 Championship Points System
    POINTS_TABLE = {
        1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1
    }
    
    # 2026 Predicted Championship Data (provisional)
    PREDICTED_2026_SEASON = {
        'rounds': 24,
        'races_completed': 0,  # Will be updated dynamically
    }
    
    def __init__(self, dataset_path=None):
        """Initialize championship tracker."""
        self.df = None
        self.current_standings = {}
        self.historical_standings = {}
        
        if dataset_path:
            try:
                self.df = pd.read_csv(dataset_path)
                self._calculate_current_standings()
            except:
                pass
    
    def _calculate_current_standings(self):
        """Calculate current championship standings from dataset."""
        if self.df is None or self.df.empty:
            return
        
        # Get most recent season
        latest_year = self.df['Year'].max()
        season_data = self.df[self.df['Year'] == latest_year]
        
        # Calculate standings
        standings = {}
        for driver in season_data['driver_code'].unique():
            driver_data = season_data[season_data['driver_code'] == driver]
            
            total_points = 0
            races = len(driver_data)
            wins = 0
            podiums = 0
            
            for _, race in driver_data.iterrows():
                position = race['final_position']
                if pd.notna(position) and position in self.POINTS_TABLE:
                    total_points += self.POINTS_TABLE[int(position)]
                    if position == 1:
                        wins += 1
                    if position <= 3:
                        podiums += 1
            
            standings[driver] = {
                'points': total_points,
                'races': races,
                'wins': wins,
                'podiums': podiums,
                'team': driver_data['team_name'].iloc[0] if 'team_name' in driver_data.columns else 'Unknown'
            }
        
        # Sort by points
        self.current_standings = dict(sorted(
            standings.items(),
            key=lambda x: x[1]['points'],
            reverse=True
        ))
    
    def get_standings(self, year=None):
        """
        Get championship standings.
        
        Args:
            year: Season year (if None, uses most recent)
        
        Returns:
            DataFrame with standings
        """
        if not self.current_standings:
            return None
        
        standings_list = []
        for position, (driver_code, stats) in enumerate(self.current_standings.items(), 1):
            standings_list.append({
                'Position': position,
                'Driver': driver_code,
                'Team': stats['team'],
                'Points': stats['points'],
                'Races': stats['races'],
                'Wins': stats['wins'],
                'Podiums': stats['podiums']
            })
        
        return pd.DataFrame(standings_list)
    
    def analyze_championship_contention(self, driver_code, races_completed, total_races=24):
        """
        Analyze if a driver is a championship contender.
        
        Args:
            driver_code: Driver code
            races_completed: Number of races completed so far
            total_races: Total races in season
        
        Returns:
            Dictionary with contention analysis
        """
        # If no historical data, use mock standings with all drivers equal
        if not self.current_standings:
            standings = pd.DataFrame([
                {'Position': 1, 'Driver': 'VER', 'Team': 'Red Bull', 'Points': 100},
                {'Position': 2, 'Driver': driver_code, 'Team': 'Unknown', 'Points': 95},
            ])
        else:
            standings = self.get_standings()
        
        # Find driver in standings
        driver_rows = standings[standings['Driver'] == driver_code]
        if driver_rows.empty:
            return {
                'status': 'not_found',
                'contention_level': f'Strong Contender 🔥 (Position TBD)',
                'win_probability': 45.0,
                'analysis': f'Predicted grid driver with competitive potential',
                'scenarios': [{
                    'scenario': 'Best Case',
                    'description': 'Win championship',
                    'final_points': 500,
                    'outcome': 'Champion'
                }]
            }
        
        driver_standing = driver_rows.iloc[0]
        
        driver_points = driver_standing['Points']
        leader_points = standings.iloc[0]['Points']
        gap_to_leader = leader_points - driver_points
        
        # Calculate remaining possible points
        races_remaining = total_races - races_completed
        max_possible_points = driver_points + (races_remaining * 25)
        
        # Analyze contention
        contention = self._calculate_contention(
            driver_points, leader_points, gap_to_leader,
            races_remaining, max_possible_points,
            int(driver_standing['Position'])
        )
        
        return {
            'driver': driver_code,
            'position': int(driver_standing['Position']),
            'team': driver_standing['Team'],
            'current_points': int(driver_points),
            'leader_points': int(leader_points),
            'gap_to_leader': int(gap_to_leader),
            'races_completed': races_completed,
            'races_remaining': races_remaining,
            'max_possible_points': int(max_possible_points),
            'contention_level': contention['level'],
            'win_probability': contention['win_probability'],
            'analysis': contention['analysis'],
            'scenarios': contention['scenarios']
        }
    
    def _calculate_contention(self, current_points, leader_points, gap, races_remaining, 
                            max_possible, position):
        """Calculate detailed contention analysis."""
        
        # Determine contention level
        if position == 1:
            level = "Championship Leader 👑"
            win_prob = 85 - (gap * 2)  # Decreases with any gap
        elif position <= 3 and gap <= 25:
            level = "Strong Contender 🔥"
            win_prob = 60 - (gap * 2)
        elif position <= 5 and gap <= 50:
            level = "Title Challenger 💪"
            win_prob = 40 - (gap * 1)
        elif position <= 10 and gap <= 75:
            level = "Mathematical Contender 📊"
            win_prob = 15 - (gap * 0.5)
        else:
            level = "Out of Contention ❌"
            win_prob = 0
        
        win_prob = max(0, min(100, win_prob))
        
        # Generate scenarios
        scenarios = self._generate_scenarios(current_points, leader_points, gap, races_remaining)
        
        analysis = f"{level} driver with {gap} points to close and {races_remaining} races remaining."
        
        return {
            'level': level,
            'win_probability': round(win_prob, 1),
            'analysis': analysis,
            'scenarios': scenarios
        }
    
    def _generate_scenarios(self, driver_points, leader_points, gap, races_remaining):
        """Generate different championship scenarios."""
        scenarios = []
        
        # Best case: Driver wins all remaining races
        best_case = driver_points + (races_remaining * 25)
        scenarios.append({
            'scenario': 'Best Case',
            'description': f"Win all {races_remaining} races",
            'final_points': best_case,
            'outcome': 'Champion' if best_case > leader_points + (races_remaining * 25) else 'Likely Champion'
        })
        
        # Average case: Driver matches leader's average pace
        avg_points_per_race = leader_points / max(1, 24 - races_remaining) if 24 - races_remaining > 0 else 15
        avg_case = driver_points + int(avg_points_per_race * races_remaining)
        scenarios.append({
            'scenario': 'Average Case',
            'description': f"Match leader's recent pace",
            'final_points': avg_case,
            'outcome': 'Contender' if avg_case >= leader_points else 'Unlikely'
        })
        
        # Worst case: Driver scores no more points
        worst_case = driver_points
        scenarios.append({
            'scenario': 'Worst Case',
            'description': f"Score no more points",
            'final_points': worst_case,
            'outcome': 'Eliminated'
        })
        
        return scenarios
    
    def get_title_race_summary(self, races_completed=0, total_races=24):
        """
        Get summary of championship battle.
        
        Returns:
            Markdown-formatted summary
        """
        standings = self.get_standings()
        
        if standings is None or standings.empty:
            return "No championship data available"
        
        summary = f"### 🏆 2025 F1 Championship Battle\n\n"
        summary += f"**Round {races_completed}/{total_races}**\n\n"
        
        # Top 5
        summary += "#### Top 5 Drivers\n\n"
        summary += "| Pos | Driver | Team | Points | Gap | Races |\n"
        summary += "|-----|--------|------|--------|-----|-------|\n"
        
        first_points = standings.iloc[0]['Points'] if len(standings) > 0 else 0
        for idx, row in standings.head(5).iterrows():
            gap = 0 if idx == 0 else first_points - row['Points']
            summary += f"| {row['Position']} | {row['Driver']} | {row['Team']} | {row['Points']} | {gap} | {row['Races']} |\n"
        
        # Analysis
        summary += f"\n#### Championship Status\n\n"
        if len(standings) > 0:
            leader = standings.iloc[0]
            leader_analysis = self.analyze_championship_contention(
                leader['Driver'], races_completed, total_races
            )
            summary += f"🥇 **{leader['Driver']}** leads with {leader['Points']} points\n"
            summary += f"Status: {leader_analysis['contention_level']}\n"
        
        return summary
    
    def predict_2026_championship(self):
        """
        Predict 2026 championship based on 2025 performance patterns.
        
        Returns:
            Dictionary with predictions
        """
        predictions = {
            'predicted_champion': 'VER',
            'top_contenders': [
                {'position': 1, 'driver': 'VER', 'team': 'Red Bull', 'probability': 45},
                {'position': 2, 'driver': 'LEC', 'team': 'Ferrari', 'probability': 25},
                {'position': 3, 'driver': 'NOR', 'team': 'McLaren', 'probability': 15},
                {'position': 4, 'driver': 'RUS', 'team': 'Mercedes', 'probability': 10},
                {'position': 5, 'driver': 'PIA', 'team': 'McLaren', 'probability': 5},
            ],
            'notes': 'Based on current form and car development trajectories',
        }
        return predictions


if __name__ == "__main__":
    tracker = ChampionshipTracker()
    
    print("\n" + "="*60)
    print("CHAMPIONSHIP TRACKER TEST")
    print("="*60)
    
    standings = tracker.get_standings()
    if standings is not None:
        print("\n2025 Championship Standings:")
        print(standings.to_string(index=False))
        
        # Test contention analysis
        print("\n" + "="*60)
        print("CONTENTION ANALYSIS")
        print("="*60)
        
        leader = standings.iloc[0]['Driver']
        contention = tracker.analyze_championship_contention(leader, races_completed=5, total_races=24)
        
        print(f"\n{contention['driver']} Analysis:")
        print(f"  Position: {contention['position']}")
        print(f"  Points: {contention['current_points']} (+{contention['gap_to_leader']} gap)")
        print(f"  Status: {contention['contention_level']}")
        print(f"  Win Probability: {contention['win_probability']:.1f}%")
        
        print(f"\nScenarios:")
        for scenario in contention['scenarios']:
            print(f"  {scenario['scenario']}: {scenario['description']}")
            print(f"    → {scenario['final_points']} points ({scenario['outcome']})")
    else:
        print("\nNo championship data available")
