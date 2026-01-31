import pandas as pd
import numpy as np
import json

class RaceSimulatorMVP:
    def __init__(self, dataset_path='mvp/features_dataset_with_targets.csv'):
        print("🧠 Initializing Physics Engine...")
        self.df = pd.read_csv(dataset_path)
        # Calculate track baselines (fastest avg lap per circuit from history)
        self.track_stats = self.df.groupby('gp_name')['avg_lap_time_circuit'].min().to_dict()
        
    def get_track_base_time(self, circuit_name):
        # Return historical best average pace, or default to 90s if unknown
        return self.track_stats.get(circuit_name, 90.0)

    def simulate_race(self, user_input):
        """
        Simulate a race lap-by-lap based on strategy.
        Input: dict matching your JSON structure
        """
        driver_name = user_input.get('driver', 'Unknown')
        circuit = user_input.get('circuit', 'Unknown')
        start_pos = user_input.get('grid_position', 10)
        strategy = user_input.get('pit_strategy', [])
        
        # --- 1. SETUP PHYSICS CONSTANTS ---
        base_time = self.get_track_base_time(circuit)
        
        # Penalty: P1 is fast, P20 starts ~2s slower per lap due to traffic/car diff
        driver_pace_offset = (start_pos - 1) * 0.1
        
        # Tyre Physics Estimates (Delta to Softs, Deg per lap)
        tyre_physics = {
            "Soft":   {"pace": 0.0, "deg": 0.15},
            "Medium": {"pace": 0.5, "deg": 0.10},
            "Hard":   {"pace": 1.0, "deg": 0.05}
        }
        
        pit_loss = 22.0 # Average pit loss time
        total_laps = 58 # Default race distance
        
        # --- 2. INITIALIZE STATE ---
        current_compound = "Soft" # Default
        # Check if strategy defines start tyre
        start_strat = [s for s in strategy if s['lap'] == 0]
        if start_strat:
            current_compound = start_strat[0]['compound']
            
        tyre_age = 0
        total_race_time = 0.0
        lap_history = []
        
        print(f"\n🏎️  SIMULATING RACE: {driver_name} at {circuit}")
        print(f"   Start P{start_pos} | Base Pace: {base_time:.2f}s")
        
        # --- 3. RUN LAPS ---
        for lap in range(1, total_laps + 1):
            pitted_this_lap = False
            
            # A. Check Strategy for Pit Stops
            for stop in strategy:
                if stop['lap'] == lap:
                    print(f"   🛠️  Lap {lap}: BOX BOX! Switching to {stop['compound']}")
                    current_compound = stop['compound']
                    tyre_age = 0
                    total_race_time += pit_loss
                    pitted_this_lap = True
            
            # B. Calculate Lap Time (The Math)
            # Time = Base + DriverOffset + TyrePace + (Age * Deg) - (FuelBurn * Lap)
            
            # Fuel effect: Car gets lighter (~0.05s faster per lap)
            fuel_effect = (total_laps - lap) * 0.05
            
            # Tyre effect
            stats = tyre_physics.get(current_compound, tyre_physics["Medium"])
            tyre_pace = stats['pace']
            tyre_deg = tyre_age * stats['deg']
            
            lap_time = base_time + driver_pace_offset + tyre_pace + tyre_deg + fuel_effect
            
            if pitted_this_lap:
                lap_time += pit_loss # Add to log for this lap

            # C. Update State
            total_race_time += lap_time
            tyre_age += 1
            
            # D. Simple Position Estimate (Gap to a virtual leader running constant pace)
            # (In Phase 3, we will simulate 19 rivals for accuracy)
            virtual_leader_time = lap * base_time
            gap = total_race_time - virtual_leader_time
            
            lap_history.append({
                "lap": lap,
                "time": round(lap_time, 3),
                "total_time": round(total_race_time, 3),
                "compound": current_compound,
                "gap_to_leader": round(gap, 2)
            })
            
            if lap % 10 == 0 or pitted_this_lap:
                print(f"   Lap {lap}: {lap_time:.2f}s ({current_compound}, Age {tyre_age}) | Gap: +{gap:.1f}s")

        print(f"🏁 Finish Time: {total_race_time:.2f}s")
        return lap_history

# --- EXAMPLE USAGE ---
if __name__ == "__main__":
    sim = RaceSimulatorMVP()
    
    # User's Strategy Input
    my_strategy = {
        "driver": "Hamilton",
        "circuit": "Abu Dhabi Grand Prix",
        "grid_position": 5,
        "pit_strategy": [
            {"lap": 0, "compound": "Medium"},  # Start on Medium
            {"lap": 20, "compound": "Hard"},   # Pit Lap 20 for Hard
            {"lap": 45, "compound": "Soft"}    # Pit Lap 45 for "Glory Run"
        ]
    }
    
    results = sim.simulate_race(my_strategy)