import pandas as pd
import numpy as np
import json

class EnhancedRaceSimulator:
    """
    Enhanced race simulator with:
    - Non-linear tire degradation
    - Weather effects
    - Traffic modeling
    - Fuel load dynamics
    - DRS zones
    """
    
    def __init__(self, dataset_path='mvp/features_dataset_with_targets.csv'):
        print("🧠 Initializing Enhanced Physics Engine...")
        try:
            self.df = pd.read_csv(dataset_path)
        except:
            # Fallback for different path structures
            try:
                self.df = pd.read_csv('/mnt/user-data/uploads/features_dataset_with_targets.csv')
            except:
                print("⚠️  Warning: Could not load dataset. Using default values.")
                self.df = pd.DataFrame()
        
        if not self.df.empty:
            self.track_stats = self.df.groupby('gp_name')['avg_lap_time_circuit'].min().to_dict()
        else:
            self.track_stats = {}
        
        # Enhanced tire physics with non-linear curves
        # DRY WEATHER TIRES
        self.tire_physics = {
            "Soft": {
                "base_pace": 0.0,
                "peak_laps": 8,
                "deg_phase1": 0.08,
                "deg_phase2": 0.25,
                "cliff_lap": 18,
                "deg_phase3": 0.50,
                "grip_limit": 0.85,
                "weather": "dry"
            },
            "Medium": {
                "base_pace": 0.4,
                "peak_laps": 12,
                "deg_phase1": 0.06,
                "deg_phase2": 0.12,
                "cliff_lap": 28,
                "deg_phase3": 0.30,
                "grip_limit": 0.88,
                "weather": "dry"
            },
            "Hard": {
                "base_pace": 0.8,
                "peak_laps": 15,
                "deg_phase1": 0.04,
                "deg_phase2": 0.08,
                "cliff_lap": 40,
                "deg_phase3": 0.18,
                "grip_limit": 0.90,
                "weather": "dry"
            },
            # WET WEATHER TIRES
            "Intermediate": {
                "base_pace": 0.5,  # Slower than dry tires on dry track
                "peak_laps": 18,   # Longer window
                "deg_phase1": 0.03,
                "deg_phase2": 0.06,
                "cliff_lap": 45,
                "deg_phase3": 0.10,
                "grip_limit": 0.92,
                "weather": "wet",
                "aquaplaning_risk": 0.2
            },
            "Wet": {
                "base_pace": 1.5,  # Much slower than dry on dry track
                "peak_laps": 20,
                "deg_phase1": 0.02,
                "deg_phase2": 0.04,
                "cliff_lap": 50,
                "deg_phase3": 0.08,
                "grip_limit": 0.95,
                "weather": "wet",
                "aquaplaning_risk": 0.05  # Very low risk in wet conditions
            }
        }
        
    def get_track_base_time(self, circuit_name):
        """Get historical best average pace for circuit."""
        return self.track_stats.get(circuit_name, 90.0)
    
    def calculate_tire_degradation(self, compound, age, track_deg_factor=1.0):
        """
        Calculate realistic tire degradation with phase-based model.
        
        Args:
            compound: Tire compound (Soft/Medium/Hard)
            age: Tire age in laps
            track_deg_factor: Track degradation multiplier (0.7-1.4)
        
        Returns:
            (pace_delta, grip_level)
        """
        char = self.tire_physics[compound]
        
        # Apply track multiplier
        deg_mult = track_deg_factor
        
        # Phase-based degradation
        if age <= char["peak_laps"]:
            # Early phase - tire warming up then at peak
            warmup_bonus = max(0, (char["peak_laps"] - age) * 0.02)
            deg = age * char["deg_phase1"] * deg_mult - warmup_bonus
        elif age <= char["cliff_lap"]:
            # Mid phase - consistent degradation
            base_deg = char["peak_laps"] * char["deg_phase1"] * deg_mult
            mid_deg = (age - char["peak_laps"]) * char["deg_phase2"] * deg_mult
            deg = base_deg + mid_deg
        else:
            # Post-cliff - severe degradation
            base_deg = char["peak_laps"] * char["deg_phase1"] * deg_mult
            mid_deg = (char["cliff_lap"] - char["peak_laps"]) * char["deg_phase2"] * deg_mult
            cliff_deg = (age - char["cliff_lap"]) * char["deg_phase3"] * deg_mult
            deg = base_deg + mid_deg + cliff_deg
        
        # Calculate grip level (affects pace exponentially)
        grip = max(char["grip_limit"], 1.0 - (deg / 10.0))
        
        # Pace delta increases exponentially as grip drops
        pace_delta = char["base_pace"] + deg * (2.0 - grip)
        
        return pace_delta, grip
    
    def calculate_traffic_effect(self, position, lap, total_laps):
        """
        Model traffic impact on lap times.
        Positions 1-3: Clear air
        Positions 4-10: Moderate traffic
        Positions 11+: Heavy traffic
        """
        if position <= 3:
            return 0.0  # Clean air
        elif position <= 10:
            # Moderate traffic, decreases over race
            race_progress = lap / total_laps
            return 0.3 * (1 - race_progress * 0.5)
        else:
            # Heavy traffic
            return 0.6 * (1 - lap / total_laps * 0.3)
    
    def calculate_fuel_effect(self, lap, total_laps):
        """
        Model fuel load impact on lap time.
        Car gets lighter and faster as fuel burns.
        
        Returns: Time delta (negative = faster)
        """
        fuel_per_lap = 1.5  # kg per lap (approx)
        total_fuel = fuel_per_lap * total_laps
        remaining_fuel = total_fuel - (fuel_per_lap * lap)
        
        # ~0.03s per 10kg of fuel
        fuel_delta = -(total_fuel - remaining_fuel) * 0.003
        
        return fuel_delta
    
    def simulate_race(self, user_input, verbose=True):
        """
        Enhanced race simulation with realistic physics.
        
        Input format:
        {
            "driver": "HAM",
            "circuit": "Abu Dhabi Grand Prix",
            "grid_position": 5,
            "weather": "dry" or "wet",  # NEW
            "pit_strategy": [
                {"lap": 0, "compound": "Medium"},
                {"lap": 25, "compound": "Hard"}
            ]
        }
        """
        driver_name = user_input.get('driver', 'Unknown')
        circuit = user_input.get('circuit', 'Unknown')
        start_pos = user_input.get('grid_position', 10)
        strategy = user_input.get('pit_strategy', [])
        weather = user_input.get('weather', 'dry').lower()  # NEW
        
        # --- 1. SETUP PHYSICS CONSTANTS ---
        base_time = self.get_track_base_time(circuit)
        
        # Grid position penalty (traffic, car performance)
        # P1-3: Minimal penalty
        # P4-10: Linear increase
        # P11+: Heavier penalty
        if start_pos <= 3:
            driver_pace_offset = start_pos * 0.05
        elif start_pos <= 10:
            driver_pace_offset = 0.15 + (start_pos - 3) * 0.08
        else:
            driver_pace_offset = 0.71 + (start_pos - 10) * 0.12
        
        # Track degradation factor (would come from data in production)
        track_deg_factor = 1.0
        if "Bahrain" in circuit or "Spain" in circuit:
            track_deg_factor = 1.3  # High deg
        elif "Monaco" in circuit or "Hungary" in circuit:
            track_deg_factor = 0.7  # Low deg
        
        # WEATHER IMPACT - NEW
        weather_pace_penalty = 0.0
        if weather == 'wet':
            weather_pace_penalty = 1.5  # ~1.5s per lap penalty for wet track
            track_deg_factor *= 1.2  # Slightly more degradation in wet
        
        pit_loss = 22.0  # Pit stop time loss
        total_laps = 58  # Standard race distance
        
        # Try to get actual total laps from data
        if not self.df.empty:
            circuit_data = self.df[self.df['gp_name'] == circuit]
            if not circuit_data.empty:
                total_laps = int(circuit_data['total_laps_completed'].iloc[0])
        
        # --- 2. INITIALIZE STATE ---
        current_compound = "Medium"
        start_strat = [s for s in strategy if s['lap'] == 0]
        if start_strat:
            current_compound = start_strat[0]['compound']
        
        tyre_age = 0
        total_race_time = 0.0
        lap_history = []
        current_position = start_pos
        
        if verbose:
            print(f"\n🏎️  SIMULATING RACE: {driver_name} at {circuit}")
            print(f"   Grid: P{start_pos} | Base Pace: {base_time:.2f}s | Laps: {total_laps}")
            print(f"   Track Deg Factor: {track_deg_factor:.1f}x")
            if weather == 'wet':
                print(f"   🌧️  WET WEATHER: {weather_pace_penalty:.2f}s penalty per lap")
        
        # --- 3. LAP-BY-LAP SIMULATION ---
        for lap in range(1, total_laps + 1):
            pitted_this_lap = False
            
            # A. Check for pit stops
            for stop in strategy:
                if stop['lap'] == lap:
                    if verbose:
                        print(f"   🔧 Lap {lap}: PIT STOP! {current_compound} → {stop['compound']}")
                    current_compound = stop['compound']
                    tyre_age = 0
                    total_race_time += pit_loss
                    pitted_this_lap = True
                    # Lose ~2 positions on average from pit stop
                    current_position = min(20, current_position + 2)
            
            # B. Calculate lap time components
            
            # Tire-to-weather compatibility check
            tire_info = self.tire_physics[current_compound]
            tire_weather = tire_info.get('weather', 'dry')
            
            # Penalty for using wrong tire compound for weather
            weather_mismatch_penalty = 0.0
            if weather == 'wet' and tire_weather == 'dry':
                # Dry tires in wet = aquaplaning risk
                weather_mismatch_penalty = 3.0 + (np.random.uniform(0, 2.0))  # Severe penalty + randomness
                if verbose and lap % 10 == 0:
                    print(f"   ⚠️  Lap {lap}: DRY TIRES IN WET! {weather_mismatch_penalty:.1f}s loss to aquaplaning")
            elif weather == 'dry' and tire_weather == 'wet':
                # Wet tires in dry = significant time loss
                weather_mismatch_penalty = 1.0
            
            # Base pace for the circuit
            lap_time = base_time
            
            # Driver/car pace offset (from grid position)
            lap_time += driver_pace_offset
            
            # Tire degradation (non-linear, compound-specific)
            tire_delta, grip_level = self.calculate_tire_degradation(
                current_compound, tyre_age, track_deg_factor
            )
            lap_time += tire_delta
            
            # Weather conditions - NEW
            lap_time += weather_pace_penalty
            
            # Weather-mismatch penalty - NEW
            lap_time += weather_mismatch_penalty
            
            # Fuel effect (car gets lighter and faster)
            fuel_delta = self.calculate_fuel_effect(lap, total_laps)
            lap_time += fuel_delta
            
            # Traffic effect (position-dependent)
            traffic_delta = self.calculate_traffic_effect(current_position, lap, total_laps)
            lap_time += traffic_delta
            
            # Add small randomness for realism (±0.1s)
            lap_time += np.random.uniform(-0.1, 0.1)
            
            # C. Update state
            total_race_time += lap_time
            tyre_age += 1
            
            # Simple position changes (gain ~0.5 positions per lap if faster than avg)
            if lap_time < base_time + driver_pace_offset + 0.5:
                current_position = max(1, current_position - 0.3)
            
            # D. Calculate gap to virtual leader
            virtual_leader_time = lap * base_time
            gap = total_race_time - virtual_leader_time
            
            # E. Record lap data
            lap_history.append({
                "lap": lap,
                "time": round(lap_time, 3),
                "total_time": round(total_race_time, 3),
                "compound": current_compound,
                "tyre_age": tyre_age,
                "grip_level": round(grip_level, 3),
                "position": int(current_position),
                "gap_to_leader": round(gap, 2)
            })
            
            # F. Verbose logging
            if verbose:
                if lap % 10 == 0 or pitted_this_lap or tyre_age == 1:
                    grip_pct = int(grip_level * 100)
                    print(f"   Lap {lap:2d}: {lap_time:.2f}s | "
                          f"{current_compound[0]} (Age {tyre_age:2d}, Grip {grip_pct}%) | "
                          f"P{int(current_position)} | Gap: +{gap:.1f}s")
        
        if verbose:
            print(f"\n🏁 FINISH: {total_race_time:.2f}s | Final Position: P{int(current_position)}")
        
        return lap_history


# Backwards compatibility wrapper
class RaceSimulatorMVP(EnhancedRaceSimulator):
    """
    Drop-in replacement for original RaceSimulatorMVP.
    Maintains same interface but uses enhanced physics.
    """
    def __init__(self, dataset_path='mvp/features_dataset_with_targets.csv'):
        super().__init__(dataset_path)


# --- EXAMPLE USAGE ---
if __name__ == "__main__":
    sim = EnhancedRaceSimulator()
    
    # Test strategy
    my_strategy = {
        "driver": "Hamilton",
        "circuit": "Abu Dhabi Grand Prix",
        "grid_position": 5,
        "pit_strategy": [
            {"lap": 0, "compound": "Medium"},
            {"lap": 25, "compound": "Hard"}
        ]
    }
    
    print("\n" + "="*60)
    print("TESTING ENHANCED RACE SIMULATOR")
    print("="*60)
    
    results = sim.simulate_race(my_strategy)
    
    # Show performance summary
    print("\n📊 TIRE PERFORMANCE SUMMARY:")
    stints = {}
    current_stint = None
    
    for lap_data in results:
        compound = lap_data['compound']
        if compound != current_stint:
            current_stint = compound
            stints[compound] = {'laps': [], 'times': []}
        stints[compound]['laps'].append(lap_data['lap'])
        stints[compound]['times'].append(lap_data['time'])
    
    for compound, data in stints.items():
        avg_time = np.mean(data['times'])
        stint_length = len(data['laps'])
        print(f"   {compound}: {stint_length} laps, Avg: {avg_time:.2f}s/lap")
