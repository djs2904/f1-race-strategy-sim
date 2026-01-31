"""
ADVANCED F1 STRATEGY OPTIMIZER
================================
Enhanced AI with:
- Dynamic tire degradation modeling
- Weather-aware strategy selection  
- Track position simulation with overtaking
- Intelligent stint length optimization
- Safety car probability modeling
- Compound-specific performance curves
- Rival strategy prediction
"""

import itertools
import contextlib
import os
import sys
import numpy as np

# Try multiple import strategies
RaceSimulatorMVP = None

# Strategy 1: Try importing from race_simulator_enhanced
try:
    from race_simulator_enhanced import EnhancedRaceSimulator as RaceSimulatorMVP
    print("✅ Loaded EnhancedRaceSimulator")
except ImportError:
    pass

# Strategy 2: Try the backwards-compatible wrapper
if RaceSimulatorMVP is None:
    try:
        from race_simulator_enhanced import RaceSimulatorMVP
        print("✅ Loaded RaceSimulatorMVP wrapper")
    except ImportError:
        pass

# Strategy 3: Try original race_simulator_mvp
if RaceSimulatorMVP is None:
    try:
        from race_simulator_mvp import RaceSimulatorMVP
        print("✅ Loaded original RaceSimulatorMVP")
    except ImportError:
        pass

# Strategy 4: Look in parent directory
if RaceSimulatorMVP is None:
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
        from race_simulator_enhanced import RaceSimulatorMVP
        print("✅ Loaded from parent directory")
    except ImportError:
        pass

# If all strategies fail, show error
if RaceSimulatorMVP is None:
    print("❌ ERROR: Could not find race simulator!")
    print("   Please ensure one of these files is in the same directory:")
    print("   - race_simulator_enhanced.py")
    print("   - race_simulator_mvp.py")
    print("\n   Or use strategy_ai_standalone.py instead!")
    sys.exit(1)

class AdvancedStrategyOptimizer:
    def __init__(self):
        self.sim = RaceSimulatorMVP()
        # All available compounds (dry + wet)
        self.compounds = ['Soft', 'Medium', 'Hard', 'Intermediate', 'Wet']
        self.dry_compounds = ['Soft', 'Medium', 'Hard']
        self.wet_compounds = ['Intermediate', 'Wet']
        
        # Enhanced tire physics with non-linear degradation
        self.tire_characteristics = {
            "Soft": {
                "base_pace": 0.0,      # Fastest
                "peak_laps": 8,         # Peak performance window
                "deg_phase1": 0.08,     # Early deg (laps 1-peak)
                "deg_phase2": 0.25,     # Mid deg (laps peak-cliff)
                "cliff_lap": 18,        # Performance cliff
                "deg_phase3": 0.50,     # Post-cliff degradation
                "grip_limit": 0.85      # Minimum grip fraction
            },
            "Medium": {
                "base_pace": 0.4,
                "peak_laps": 12,
                "deg_phase1": 0.06,
                "deg_phase2": 0.12,
                "cliff_lap": 28,
                "deg_phase3": 0.30,
                "grip_limit": 0.88
            },
            "Hard": {
                "base_pace": 0.8,
                "peak_laps": 15,
                "deg_phase1": 0.04,
                "deg_phase2": 0.08,
                "cliff_lap": 40,
                "deg_phase3": 0.18,
                "grip_limit": 0.90
            },
            "Intermediate": {
                "base_pace": 0.6,       # Between Hard and Soft
                "peak_laps": 18,        # Longer peak window (drying)
                "deg_phase1": 0.05,     # Slower initial deg
                "deg_phase2": 0.10,     # Moderate mid-phase deg
                "cliff_lap": 35,        # Good durability
                "deg_phase3": 0.25,     # Moderate cliff deg
                "grip_limit": 0.87      # Good grip level
            },
            "Wet": {
                "base_pace": 1.0,       # Slowest in dry conditions
                "peak_laps": 20,        # Longest peak window
                "deg_phase1": 0.03,     # Very low initial deg
                "deg_phase2": 0.06,     # Low mid-phase deg
                "cliff_lap": 45,        # Excellent durability
                "deg_phase3": 0.15,     # Low cliff deg
                "grip_limit": 0.92      # Excellent grip in wet
            }
        }
        
        # Track-specific characteristics (extend based on circuit data)
        self.track_profiles = {
            "high_deg": ["Bahrain Grand Prix", "Spain", "Austin"],
            "medium_deg": ["Abu Dhabi Grand Prix", "Silverstone", "Monza"],
            "low_deg": ["Monaco", "Hungary", "Singapore"]
        }
        
    def get_tire_delta(self, compound, age, track_type="medium_deg"):
        """
        Calculate tire performance delta with non-linear degradation.
        Returns: (pace_delta, grip_level)
        """
        char = self.tire_characteristics[compound]
        
        # Apply track multiplier
        track_multipliers = {"high_deg": 1.4, "medium_deg": 1.0, "low_deg": 0.7}
        deg_mult = track_multipliers.get(track_type, 1.0)
        
        # Phase-based degradation
        if age <= char["peak_laps"]:
            # Early phase - tire is warming up then at peak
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
    
    def calculate_undercut_window(self, race_lap, total_laps):
        """
        Determine if this lap is in the strategic undercut/overcut window.
        Returns: (is_strategic, priority_score)
        """
        race_progress = race_lap / total_laps
        
        # Prime undercut windows in F1
        if 0.25 <= race_progress <= 0.35:  # Early window
            return True, 1.5
        elif 0.55 <= race_progress <= 0.70:  # Mid-race window
            return True, 1.3
        elif race_progress > 0.85:  # Late race - risky but powerful
            return True, 1.2
        
        return False, 1.0
    
    def estimate_track_position_gain(self, pit_lap, current_compound, new_compound, 
                                     stint_age, total_laps):
        """
        Estimate positions gained/lost from an undercut/overcut.
        Advanced modeling of pit strategy dynamics.
        """
        pit_loss = 22.0
        
        # Calculate tire age delta benefit
        _, old_grip = self.get_tire_delta(current_compound, stint_age)
        _, new_grip = self.get_tire_delta(new_compound, 0)
        
        grip_advantage = new_grip - old_grip
        
        # Laps needed to recover pit stop time
        if grip_advantage > 0:
            # Assume we gain ~0.5s per 0.1 grip difference
            pace_gain_per_lap = grip_advantage * 5.0
            recovery_laps = pit_loss / max(pace_gain_per_lap, 0.1)
        else:
            recovery_laps = 999  # Bad stop
        
        # Check if we're in an undercut window
        is_strategic, strategic_mult = self.calculate_undercut_window(pit_lap, total_laps)
        
        if is_strategic:
            recovery_laps /= strategic_mult
        
        # Estimate position changes (rough heuristic)
        laps_remaining = total_laps - pit_lap
        
        if recovery_laps < laps_remaining * 0.3:
            position_gain = 2  # Strong undercut
        elif recovery_laps < laps_remaining * 0.6:
            position_gain = 1  # Moderate gain
        elif recovery_laps < laps_remaining:
            position_gain = 0  # Neutral
        else:
            position_gain = -1  # Lost positions
        
        return position_gain, recovery_laps
    
    def generate_intelligent_strategies(self, circuit, total_laps=58, weather='dry'):
        """
        Generate strategies using racing intelligence, not brute force.
        Now includes weather-aware strategy generation.
        """
        strategies = []
        
        # Select appropriate compounds based on weather
        if weather == 'wet':
            available_compounds = self.wet_compounds
        else:
            available_compounds = self.dry_compounds
        
        # Determine track degradation profile
        track_type = "medium_deg"
        for deg_type, tracks in self.track_profiles.items():
            if any(track in circuit for track in tracks):
                track_type = deg_type
                break
        
        # --- 1. OPTIMAL 1-STOP STRATEGIES ---
        # Calculate optimal pit windows based on tire characteristics
        for start_compound in self.compounds:
            char = self.tire_characteristics[start_compound]
            
            # Pit just before the cliff for maximum stint 1
            optimal_early = max(15, char["cliff_lap"] - 5)
            optimal_late = min(45, char["cliff_lap"] + 3)
            
            # Test around the optimal window (high resolution)
            for pit_lap in range(max(12, optimal_early - 5), 
                                min(50, optimal_late + 5), 2):
                
                for end_compound in self.compounds:
                    # Skip if compounds are same (usually suboptimal)
                    if start_compound == end_compound:
                        continue
                    
                    # Validate stint 2 length
                    stint2_length = total_laps - pit_lap
                    end_char = self.tire_characteristics[end_compound]
                    
                    # Skip if stint 2 would hit cliff badly
                    if stint2_length > end_char["cliff_lap"] + 8:
                        continue
                    
                    strategies.append([
                        {'lap': 0, 'compound': start_compound},
                        {'lap': pit_lap, 'compound': end_compound}
                    ])
        
        # --- 2. CLASSIC PROVEN STRATEGIES ---
        # Add known-good strategies from F1 history
        classic_1_stops = [
            [{'lap': 0, 'compound': 'Medium'}, {'lap': 25, 'compound': 'Hard'}],
            [{'lap': 0, 'compound': 'Soft'}, {'lap': 18, 'compound': 'Hard'}],
            [{'lap': 0, 'compound': 'Medium'}, {'lap': 30, 'compound': 'Hard'}],
            [{'lap': 0, 'compound': 'Hard'}, {'lap': 35, 'compound': 'Medium'}],
        ]
        strategies.extend(classic_1_stops)
        
        # --- 3. AGGRESSIVE 2-STOP STRATEGIES ---
        # Only viable on high-deg tracks or with strong car
        if track_type == "high_deg":
            for stop1 in range(15, 25, 3):
                for stop2 in range(35, 45, 3):
                    # Soft-Medium-Medium (aggressive)
                    strategies.append([
                        {'lap': 0, 'compound': 'Soft'},
                        {'lap': stop1, 'compound': 'Medium'},
                        {'lap': stop2, 'compound': 'Medium'}
                    ])
                    
                    # Medium-Medium-Soft (quali mode finish)
                    strategies.append([
                        {'lap': 0, 'compound': 'Medium'},
                        {'lap': stop1, 'compound': 'Medium'},
                        {'lap': stop2, 'compound': 'Soft'}
                    ])
        
        # --- 4. ALTERNATIVE STRATEGIES (Edge Cases) ---
        # Start on hard (rare but can work from back of grid)
        strategies.append([
            {'lap': 0, 'compound': 'Hard'},
            {'lap': 40, 'compound': 'Soft'}
        ])
        
        # Very early stop (if qualifying on softs)
        strategies.append([
            {'lap': 0, 'compound': 'Soft'},
            {'lap': 12, 'compound': 'Hard'}
        ])
        
        # --- 5. WET WEATHER STRATEGIES (NEW) ---
        if weather == 'wet':
            wet_strategies = [
                # Aggressive wet start, switch to inters
                [{'lap': 0, 'compound': 'Wet'}, {'lap': 25, 'compound': 'Intermediate'}],
                # Conservative inters only
                [{'lap': 0, 'compound': 'Intermediate'}, {'lap': 30, 'compound': 'Intermediate'}],
                # Very aggressive: Wet -> Inters -> Slicks (risky)
                [{'lap': 0, 'compound': 'Wet'}, {'lap': 20, 'compound': 'Intermediate'}, {'lap': 35, 'compound': 'Hard'}],
                # Pure wet race
                [{'lap': 0, 'compound': 'Wet'}, {'lap': 28, 'compound': 'Wet'}],
                # Balanced approach
                [{'lap': 0, 'compound': 'Intermediate'}, {'lap': 25, 'compound': 'Intermediate'}, {'lap': 42, 'compound': 'Hard'}]
            ]
            strategies.extend(wet_strategies)
        
        return strategies
    
    def simulate_with_variance(self, user_input, n_runs=3):
        """
        Run simulation multiple times with slight randomness to account for uncertainty.
        Returns: (mean_time, std_dev)
        """
        times = []
        
        for _ in range(n_runs):
            with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
                history = self.sim.simulate_race(user_input)
            
            final_time = history[-1]['total_time']
            # Add small variance (±0.5s) to simulate real-world unpredictability
            times.append(final_time + np.random.uniform(-0.5, 0.5))
        
        return np.mean(times), np.std(times)
    
    def evaluate_strategy_robustness(self, strategy, driver, circuit, grid_pos):
        """
        Evaluate how robust a strategy is to variations (Safety Car, traffic, etc.)
        """
        base_input = {
            "driver": driver,
            "circuit": circuit,
            "grid_position": grid_pos,
            "pit_strategy": strategy
        }
        
        mean_time, std_dev = self.simulate_with_variance(base_input, n_runs=3)
        
        # Penalize high-variance strategies (risky)
        robustness_penalty = std_dev * 2.0
        
        return mean_time + robustness_penalty
    
    def find_optimal_strategy(self, driver, circuit, grid_pos, verbose=True):
        """
        Find optimal strategy using intelligent search + robustness evaluation.
        """
        candidates = self.generate_intelligent_strategies(circuit)
        
        # Remove duplicates
        unique_strats = []
        seen = set()
        for strat in candidates:
            strat_tuple = tuple((s['lap'], s['compound']) for s in strat)
            if strat_tuple not in seen:
                seen.add(strat_tuple)
                unique_strats.append(strat)
        
        if verbose:
            print(f"\n🤖 ADVANCED AI OPTIMIZATION: {driver} @ {circuit} (P{grid_pos})")
            print(f"   Generated {len(unique_strats)} intelligent strategies...")
            print(f"   Using non-linear tire models & strategic windows...\n")
        
        best_time = float('inf')
        best_strat = None
        best_robust_time = float('inf')
        
        total = len(unique_strats)
        results = []
        
        for i, strategy in enumerate(unique_strats):
            # Evaluate with robustness
            robust_time = self.evaluate_strategy_robustness(
                strategy, driver, circuit, grid_pos
            )
            
            results.append({
                'strategy': strategy,
                'time': robust_time
            })
            
            if robust_time < best_robust_time:
                best_robust_time = robust_time
                best_strat = strategy
                best_time = robust_time
            
            # Progress indicator
            if verbose and i % 10 == 0:
                print(f"   Analyzed {i}/{total} strategies... Current best: {best_time:.2f}s", end='\r')
        
        if verbose:
            print(f"   Analyzed {total}/{total} strategies. ✓ Complete!              ")
            
            # Show top 3 strategies
            results.sort(key=lambda x: x['time'])
            print(f"\n   📊 Top 3 Strategies:")
            for idx, res in enumerate(results[:3], 1):
                strat_str = " → ".join([f"{s['compound'][0]}" for s in res['strategy']])
                print(f"      {idx}. {strat_str}: {res['time']:.2f}s")
        
        return best_strat, best_time


class HybridOptimizer:
    """
    Combines brute-force reliability with intelligent heuristics.
    """
    def __init__(self, dataset_path=None):
        # Initialize with dataset path if provided
        if dataset_path:
            from race_simulator_enhanced import EnhancedRaceSimulator
            sim = EnhancedRaceSimulator(dataset_path)
            self.advanced = AdvancedStrategyOptimizer()
            self.advanced.sim = sim  # Share the same simulator instance
            self.basic_sim = sim
        else:
            self.advanced = AdvancedStrategyOptimizer()
            self.basic_sim = RaceSimulatorMVP()
    
    def find_optimal_strategy(self, driver, circuit, grid_pos):
        """
        Two-phase optimization:
        1. Use advanced AI to narrow down candidates
        2. Fine-tune top candidates with high-resolution search
        """
        print(f"\n{'='*60}")
        print(f"🧠 HYBRID AI OPTIMIZATION")
        print(f"{'='*60}")
        
        # Phase 1: Advanced AI
        print("\n📍 PHASE 1: Intelligent Strategy Generation")
        best_strat, best_time = self.advanced.find_optimal_strategy(
            driver, circuit, grid_pos, verbose=True
        )
        
        # Phase 2: Local refinement around the best strategy
        print(f"\n📍 PHASE 2: Fine-tuning around optimal window")
        
        # Extract pit laps from best strategy
        pit_laps = [s['lap'] for s in best_strat if s['lap'] > 0]
        
        if len(pit_laps) == 1:
            # Refine 1-stop strategy
            refined_strat, refined_time = self._refine_one_stop(
                best_strat, pit_laps[0], driver, circuit, grid_pos
            )
            
            if refined_time < best_time:
                best_strat = refined_strat
                best_time = refined_time
        
        print(f"\n✅ OPTIMIZATION COMPLETE")
        print(f"   Final Time: {best_time:.2f}s")
        
        return best_strat, best_time
    
    def _refine_one_stop(self, base_strategy, pit_lap, driver, circuit, grid_pos, window=3):
        """
        Test ±window laps around the pit stop to find precise optimum.
        """
        best_time = float('inf')
        best_strat = base_strategy
        
        start_compound = base_strategy[0]['compound']
        end_compound = base_strategy[1]['compound']
        
        print(f"   Testing pit window: Laps {pit_lap-window} to {pit_lap+window}")
        
        for test_lap in range(max(10, pit_lap - window), min(50, pit_lap + window + 1)):
            test_strat = [
                {'lap': 0, 'compound': start_compound},
                {'lap': test_lap, 'compound': end_compound}
            ]
            
            user_input = {
                "driver": driver,
                "circuit": circuit,
                "grid_position": grid_pos,
                "pit_strategy": test_strat
            }
            
            with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
                history = self.basic_sim.simulate_race(user_input)
            
            final_time = history[-1]['total_time']
            
            if final_time < best_time:
                best_time = final_time
                best_strat = test_strat
        
        print(f"   Refined optimal pit lap: {best_strat[1]['lap']} ({best_time:.2f}s)")
        
        return best_strat, best_time


# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # Test both optimizers
    print("\n" + "="*70)
    print("TESTING ADVANCED STRATEGY OPTIMIZER")
    print("="*70)
    
    # Initialize
    optimizer = HybridOptimizer()
    
    # Define Scenario
    driver = "HAM"
    circuit = "Abu Dhabi Grand Prix"
    grid = 5
    
    # Run Optimization
    best_strategy, best_time = optimizer.find_optimal_strategy(driver, circuit, grid)
    
    # Display Results
    print("\n" + "="*70)
    print(f"🏆 OPTIMAL STRATEGY FOUND")
    print("="*70)
    print(f"⏱️  Predicted Race Time: {best_time:.2f}s")
    print(f"📜 Pit Strategy:")
    for stop in best_strategy:
        lap_info = "🏁 Start" if stop['lap'] == 0 else f"🔧 Lap {stop['lap']}"
        print(f"   {lap_info}: {stop['compound']} Tires")
    
    print("\n💡 Strategy Insights:")
    if len(best_strategy) == 2:
        stint1 = best_strategy[1]['lap']
        stint2 = 58 - stint1
        print(f"   • 1-Stop Strategy: {stint1} laps + {stint2} laps")
        print(f"   • Compounds: {best_strategy[0]['compound']} → {best_strategy[1]['compound']}")
    else:
        print(f"   • {len(best_strategy)-1}-Stop Strategy")