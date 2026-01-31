"""
2026 SEASON PREDICTOR
======================
Allows users to make predictions for the 2026 F1 season.
Stores predictions and compares them when actual results are available.
"""

import json
import os
from datetime import datetime
import pandas as pd

class Season2026Predictor:
    """
    Handles user predictions for the 2026 F1 season.
    Stores predictions locally and allows comparison with actual results.
    """
    
    def __init__(self, predictions_file='predictions_2026.json'):
        """
        Initialize predictor with 2026 calendar and regulations.
        
        Args:
            predictions_file: Path to store user predictions
        """
        self.predictions_file = predictions_file
        self.predictions = self._load_predictions()
        
        # Try to fetch from fastf1 first, fall back to hardcoded calendar
        self.calendar_2026 = self._fetch_2026_calendar()
        
        # 2026 Regulations Overview (new engine regulations)
        self.regulations_2026 = {
            "power_unit": "New hybrid era - 50/50 split between ICE and electrical power",
            "drag_reduction": "Active aerodynamics replacing DRS",
            "fuel": "100% sustainable fuels",
            "cost_cap": "Further reduced vs 2025",
            "key_changes": [
                "Smaller, lighter cars (30kg reduction target)",
                "Increased electrical power (350kW from MGU-K)",
                "Manual override mode for overtaking",
                "Revised safety car procedures",
                "Mandatory minimum pitstop time"
            ]
        }
        
        # Predicted 2026 grid (subject to change)
        self.predicted_grid_2026 = {
            "Red Bull Racing": ["VER", "LAW"],  # Verstappen + Lawson
            "Ferrari": ["LEC", "HAM"],  # Hamilton moves to Ferrari
            "Mercedes": ["RUS", "ANT"],  # Russell + Antonelli
            "McLaren": ["NOR", "PIA"],
            "Aston Martin": ["ALO", "STR"],  # Alonso + Stroll
            "Alpine": ["GAS", "DOO"],  # Gasly + Doohan
            "Williams": ["ALB", "SAI"],  # Sainz to Williams
            "RB": ["TSU", "HAD"],  # Tsunoda + Hadjar
            "Sauber/Audi": ["HUL", "BOR"],  # Audi enters - Hulkenberg + Bortoleto
            "Haas": ["BEA", "OCA"]  # Bearman + Ocon
        }
        
        # Standard F1 lap counts by circuit (2026 provisional - TBC)
        # Lap counts are based on 2025 values. Official 2026 lap counts will be 
        # confirmed by FIA closer to the season start. Subject to change.
        self.circuit_lap_counts = {
            "Albert Park Circuit": 58,
            "Shanghai International Circuit": 56,
            "Suzuka Circuit": 53,
            "Bahrain International Circuit": 57,
            "Jeddah Corniche Circuit": 50,
            "Miami International Autodrome": 62,
            "Circuit Gilles Villeneuve": 70,
            "Circuit de Monaco": 78,
            "Circuit de Barcelona-Catalunya": 66,
            "Red Bull Ring": 71,
            "Silverstone Circuit": 52,
            "Circuit de Spa-Francorchamps": 44,
            "Hungaroring": 70,
            "Circuit Zandvoort": 72,
            "Autodromo Nazionale di Monza": 53,
            "Madring Street Circuit": 57,
            "Baku City Circuit": 51,
            "Marina Bay Street Circuit": 61,
            "Circuit of the Americas": 56,
            "Autódromo Hermanos Rodríguez": 71,
            "Interlagos Circuit": 71,
            "Las Vegas Strip Circuit": 62,
            "Lusail International Circuit": 57,
            "Yas Marina Circuit": 58
        }
    
    def _load_predictions(self):
        """Load existing predictions from file"""
        if os.path.exists(self.predictions_file):
            try:
                with open(self.predictions_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _fetch_2026_calendar(self):
        """
        Try to fetch 2026 calendar from fastf1, fallback to hardcoded with lap counts.
        """
        try:
            import fastf1
            # Try to get 2026 season calendar
            events = fastf1.get_calendar(2026)
            calendar = []
            for idx, event in events.iterrows():
                if pd.notna(event.get('Date')):
                    race_name = event.get('EventName', f"Round {idx+1}")
                    circuit = event.get('Circuit', '')
                    laps = self.circuit_lap_counts.get(circuit, 58)  # Default to 58
                    
                    calendar.append({
                        "round": idx + 1,
                        "race": race_name,
                        "date": str(event.get('Date', '')).split()[0],
                        "circuit": circuit,
                        "laps": laps
                    })
            return calendar if calendar else self._get_default_2026_calendar()
        except Exception as e:
            print(f"⚠️  Could not fetch 2026 calendar from fastf1: {str(e)[:50]}")
        
        return self._get_default_2026_calendar()
    
    def _get_default_2026_calendar(self):
        """
        Official 2026 calendar from Formula1.com.
        Lap counts are based on 2025 values and marked as "TBC - Subject to Change"
        Official lap counts will be confirmed closer to the season.
        """
        return [
            {"round": 1, "race": "Australian Grand Prix", "date": "2026-03-08", "circuit": "Albert Park Circuit", "laps": 58, "lap_status": "TBC"},
            {"round": 2, "race": "Chinese Grand Prix", "date": "2026-03-15", "circuit": "Shanghai International Circuit", "laps": 56, "lap_status": "TBC"},
            {"round": 3, "race": "Japanese Grand Prix", "date": "2026-03-29", "circuit": "Suzuka Circuit", "laps": 53, "lap_status": "TBC"},
            {"round": 4, "race": "Bahrain Grand Prix", "date": "2026-04-12", "circuit": "Bahrain International Circuit", "laps": 57, "lap_status": "TBC"},
            {"round": 5, "race": "Saudi Arabian Grand Prix", "date": "2026-04-19", "circuit": "Jeddah Corniche Circuit", "laps": 50, "lap_status": "TBC"},
            {"round": 6, "race": "Miami Grand Prix", "date": "2026-05-03", "circuit": "Miami International Autodrome", "laps": 62, "lap_status": "TBC"},
            {"round": 7, "race": "Canadian Grand Prix", "date": "2026-05-24", "circuit": "Circuit Gilles Villeneuve", "laps": 70, "lap_status": "TBC"},
            {"round": 8, "race": "Monaco Grand Prix", "date": "2026-06-07", "circuit": "Circuit de Monaco", "laps": 78, "lap_status": "TBC"},
            {"round": 9, "race": "Barcelona-Catalunya Grand Prix", "date": "2026-06-14", "circuit": "Circuit de Barcelona-Catalunya", "laps": 66, "lap_status": "TBC"},
            {"round": 10, "race": "Austrian Grand Prix", "date": "2026-06-28", "circuit": "Red Bull Ring", "laps": 71, "lap_status": "TBC"},
            {"round": 11, "race": "British Grand Prix", "date": "2026-07-05", "circuit": "Silverstone Circuit", "laps": 52, "lap_status": "TBC"},
            {"round": 12, "race": "Belgian Grand Prix", "date": "2026-07-19", "circuit": "Circuit de Spa-Francorchamps", "laps": 44, "lap_status": "TBC"},
            {"round": 13, "race": "Hungarian Grand Prix", "date": "2026-07-26", "circuit": "Hungaroring", "laps": 70, "lap_status": "TBC"},
            {"round": 14, "race": "Dutch Grand Prix", "date": "2026-08-23", "circuit": "Circuit Zandvoort", "laps": 72, "lap_status": "TBC"},
            {"round": 15, "race": "Italian Grand Prix", "date": "2026-09-06", "circuit": "Autodromo Nazionale di Monza", "laps": 53, "lap_status": "TBC"},
            {"round": 16, "race": "Madrid Grand Prix", "date": "2026-09-13", "circuit": "Madring Street Circuit", "laps": 57, "lap_status": "TBC"},
            {"round": 17, "race": "Azerbaijan Grand Prix", "date": "2026-09-26", "circuit": "Baku City Circuit", "laps": 51, "lap_status": "TBC"},
            {"round": 18, "race": "Singapore Grand Prix", "date": "2026-10-11", "circuit": "Marina Bay Street Circuit", "laps": 61, "lap_status": "TBC"},
            {"round": 19, "race": "United States Grand Prix", "date": "2026-10-25", "circuit": "Circuit of the Americas", "laps": 56, "lap_status": "TBC"},
            {"round": 20, "race": "Mexico City Grand Prix", "date": "2026-11-01", "circuit": "Autódromo Hermanos Rodríguez", "laps": 71, "lap_status": "TBC"},
            {"round": 21, "race": "São Paulo Grand Prix", "date": "2026-11-08", "circuit": "Interlagos Circuit", "laps": 71, "lap_status": "TBC"},
            {"round": 22, "race": "Las Vegas Grand Prix", "date": "2026-11-21", "circuit": "Las Vegas Strip Circuit", "laps": 62, "lap_status": "TBC"},
            {"round": 23, "race": "Qatar Grand Prix", "date": "2026-11-29", "circuit": "Lusail International Circuit", "laps": 57, "lap_status": "TBC"},
            {"round": 24, "race": "Abu Dhabi Grand Prix", "date": "2026-12-06", "circuit": "Yas Marina Circuit", "laps": 58, "lap_status": "TBC"}
        ]
    
    def _save_predictions(self):
        """Save predictions to file"""
        with open(self.predictions_file, 'w') as f:
            json.dump(self.predictions, f, indent=2)
    
    def get_calendar(self):
        """Get the 2026 F1 calendar"""
        return pd.DataFrame(self.calendar_2026)
    
    def get_predicted_drivers(self):
        """Get predicted 2026 driver lineup"""
        drivers = []
        for team, team_drivers in self.predicted_grid_2026.items():
            for driver in team_drivers:
                drivers.append({"team": team, "driver": driver})
        return pd.DataFrame(drivers)
    
    def get_regulations_info(self):
        """Get 2026 regulations information"""
        return self.regulations_2026
    
    def create_race_prediction(self, user_id, race_name, prediction_data):
        """
        Store a race prediction.
        
        Args:
            user_id: Unique identifier for the user
            race_name: Name of the race
            prediction_data: Dictionary containing:
                - driver: Driver code
                - predicted_position: Predicted finish position
                - predicted_strategy: Pit strategy prediction
                - predicted_pole: Predicted pole position winner
                - weather_prediction: Weather prediction
                - notes: Optional user notes
        
        Returns:
            Dictionary with prediction ID and confirmation
        """
        if user_id not in self.predictions:
            self.predictions[user_id] = {}
        
        prediction_id = f"{race_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        prediction_entry = {
            "prediction_id": prediction_id,
            "race_name": race_name,
            "timestamp": datetime.now().isoformat(),
            "driver": prediction_data.get('driver'),
            "predicted_position": prediction_data.get('predicted_position'),
            "predicted_strategy": prediction_data.get('predicted_strategy'),
            "predicted_pole": prediction_data.get('predicted_pole'),
            "weather_prediction": prediction_data.get('weather_prediction', 'Dry'),
            "notes": prediction_data.get('notes', ''),
            "simulated_time": prediction_data.get('simulated_time'),
            "ai_optimal_strategy": prediction_data.get('ai_optimal_strategy'),
            "status": "pending"  # pending, correct, incorrect
        }
        
        self.predictions[user_id][prediction_id] = prediction_entry
        self._save_predictions()
        
        return {
            "success": True,
            "prediction_id": prediction_id,
            "message": f"Prediction saved for {race_name}!"
        }
    
    def get_user_predictions(self, user_id):
        """
        Get all predictions for a user.
        
        Args:
            user_id: User identifier
        
        Returns:
            List of predictions
        """
        return self.predictions.get(user_id, {})
    
    def compare_prediction_with_result(self, prediction_id, user_id, actual_result):
        """
        Compare prediction with actual race result.
        
        Args:
            prediction_id: Prediction identifier
            user_id: User identifier
            actual_result: Dictionary with actual race data
        
        Returns:
            Dictionary with comparison analysis
        """
        if user_id not in self.predictions:
            return {"error": "User not found"}
        
        if prediction_id not in self.predictions[user_id]:
            return {"error": "Prediction not found"}
        
        prediction = self.predictions[user_id][prediction_id]
        
        # Compare position
        predicted_pos = prediction['predicted_position']
        actual_pos = actual_result.get('final_position')
        
        position_accuracy = abs(predicted_pos - actual_pos) if actual_pos else None
        
        # Compare strategy accuracy
        pred_strategy = prediction.get('predicted_strategy', [])
        actual_strategy = actual_result.get('actual_strategy', [])
        
        strategy_match = self._compare_strategies(pred_strategy, actual_strategy)
        
        # Calculate accuracy score (0-100)
        accuracy_score = 0
        
        if position_accuracy is not None:
            # Position accuracy (max 40 points)
            if position_accuracy == 0:
                accuracy_score += 40
            elif position_accuracy == 1:
                accuracy_score += 30
            elif position_accuracy == 2:
                accuracy_score += 20
            elif position_accuracy <= 4:
                accuracy_score += 10
        
        # Strategy accuracy (max 30 points)
        accuracy_score += strategy_match * 30
        
        # Pole prediction accuracy (max 15 points)
        if prediction.get('predicted_pole') == actual_result.get('pole_sitter'):
            accuracy_score += 15
        
        # Weather prediction accuracy (max 15 points)
        if prediction.get('weather_prediction') == actual_result.get('actual_weather'):
            accuracy_score += 15
        
        # Update prediction status
        if accuracy_score >= 70:
            self.predictions[user_id][prediction_id]['status'] = 'excellent'
        elif accuracy_score >= 50:
            self.predictions[user_id][prediction_id]['status'] = 'good'
        elif accuracy_score >= 30:
            self.predictions[user_id][prediction_id]['status'] = 'fair'
        else:
            self.predictions[user_id][prediction_id]['status'] = 'poor'
        
        self.predictions[user_id][prediction_id]['accuracy_score'] = accuracy_score
        self.predictions[user_id][prediction_id]['actual_result'] = actual_result
        self._save_predictions()
        
        return {
            "prediction": prediction,
            "actual": actual_result,
            "position_accuracy": position_accuracy,
            "strategy_match": strategy_match,
            "accuracy_score": accuracy_score,
            "grade": self.predictions[user_id][prediction_id]['status']
        }
    
    def _compare_strategies(self, predicted, actual):
        """
        Compare predicted strategy with actual strategy.
        
        Returns:
            Float between 0 and 1 indicating similarity
        """
        if not predicted or not actual:
            return 0.0
        
        score = 0.0
        
        # Compare number of stops
        pred_stops = len([s for s in predicted if s.get('lap', 0) > 0])
        actual_stops = len([s for s in actual if s.get('lap', 0) > 0])
        
        if pred_stops == actual_stops:
            score += 0.5
        
        # Compare compounds used
        pred_compounds = set([s.get('compound') for s in predicted])
        actual_compounds = set([s.get('compound') for s in actual])
        
        compound_match = len(pred_compounds & actual_compounds) / len(pred_compounds | actual_compounds)
        score += 0.5 * compound_match
        
        return score
    
    def get_season_predictions_summary(self, user_id):
        """
        Get summary of all season predictions.
        
        Args:
            user_id: User identifier
        
        Returns:
            Dictionary with season statistics
        """
        user_preds = self.get_user_predictions(user_id)
        
        if not user_preds:
            return None
        
        total = len(user_preds)
        completed = len([p for p in user_preds.values() if p['status'] != 'pending'])
        excellent = len([p for p in user_preds.values() if p['status'] == 'excellent'])
        good = len([p for p in user_preds.values() if p['status'] == 'good'])
        
        avg_score = 0
        if completed > 0:
            scores = [p.get('accuracy_score', 0) for p in user_preds.values() if 'accuracy_score' in p]
            avg_score = sum(scores) / len(scores) if scores else 0
        
        return {
            "total_predictions": total,
            "completed": completed,
            "pending": total - completed,
            "excellent_predictions": excellent,
            "good_predictions": good,
            "average_accuracy": round(avg_score, 1),
            "prediction_rate": round((completed / total) * 100, 1) if total > 0 else 0
        }
    
    def export_predictions(self, user_id, format='csv'):
        """
        Export user predictions to CSV or JSON.
        
        Args:
            user_id: User identifier
            format: 'csv' or 'json'
        
        Returns:
            DataFrame (for CSV) or dict (for JSON)
        """
        user_preds = self.get_user_predictions(user_id)
        
        if not user_preds:
            return None
        
        if format == 'csv':
            # Convert to DataFrame
            pred_list = []
            for pred_id, pred in user_preds.items():
                pred_list.append({
                    'Prediction ID': pred_id,
                    'Race': pred['race_name'],
                    'Date': pred['timestamp'],
                    'Driver': pred['driver'],
                    'Predicted Position': pred['predicted_position'],
                    'Status': pred['status'],
                    'Accuracy Score': pred.get('accuracy_score', 'N/A')
                })
            return pd.DataFrame(pred_list)
        else:
            return user_preds


# Example usage
if __name__ == "__main__":
    predictor = Season2026Predictor()
    
    # Show 2026 calendar
    print("\n" + "="*60)
    print("2026 F1 SEASON CALENDAR")
    print("="*60)
    print(predictor.get_calendar().to_string(index=False))
    
    # Show predicted grid
    print("\n" + "="*60)
    print("PREDICTED 2026 DRIVER LINEUP")
    print("="*60)
    print(predictor.get_predicted_drivers().to_string(index=False))
    
    # Show regulations
    print("\n" + "="*60)
    print("2026 TECHNICAL REGULATIONS")
    print("="*60)
    regs = predictor.get_regulations_info()
    print(f"Power Unit: {regs['power_unit']}")
    print(f"Drag Reduction: {regs['drag_reduction']}")
    print(f"Fuel: {regs['fuel']}")
    print("\nKey Changes:")
    for change in regs['key_changes']:
        print(f"  • {change}")
    
    # Test prediction creation
    print("\n" + "="*60)
    print("CREATING TEST PREDICTION")
    print("="*60)
    
    test_prediction = {
        "driver": "VER",
        "predicted_position": 1,
        "predicted_strategy": [
            {"lap": 0, "compound": "Medium"},
            {"lap": 25, "compound": "Hard"}
        ],
        "predicted_pole": "VER",
        "weather_prediction": "Dry",
        "notes": "Verstappen to dominate opening race",
        "simulated_time": 5280.5
    }
    
    result = predictor.create_race_prediction(
        user_id="test_user",
        race_name="Bahrain Grand Prix",
        prediction_data=test_prediction
    )
    
    print(f"✅ {result['message']}")
    print(f"   Prediction ID: {result['prediction_id']}")