import itertools
import contextlib
import os
from race_simulator_mvp import RaceSimulatorMVP

class StrategyOptimizer:
    def __init__(self):
        self.sim = RaceSimulatorMVP()
        # Define available compounds
        self.compounds = ['Soft', 'Medium', 'Hard']

    def generate_candidate_strategies(self):
        strategies = []

        # --- A. 1-STOP STRATEGIES (High Resolution) ---
        # NOW: Check EVERY lap from 15 to 50
        # WAS: range(20, 45, 5)
        for pit_lap in range(15, 50, 1): 
            # Test classic strategies (Medium -> Hard, Soft -> Hard)
            strategies.append([{'lap': 0, 'compound': 'Medium'}, {'lap': pit_lap, 'compound': 'Hard'}])
            strategies.append([{'lap': 0, 'compound': 'Soft'}, {'lap': pit_lap, 'compound': 'Hard'}])
            
            # Test aggressive strategies (Soft -> Medium)
            strategies.append([{'lap': 0, 'compound': 'Soft'}, {'lap': pit_lap, 'compound': 'Medium'}])

        # --- B. 2-STOP STRATEGIES ---
        # Keep these as checks for big shifts
        for stop1 in [15, 20, 25]:
            for stop2 in [35, 40, 45]:
                strategies.append([
                    {'lap': 0, 'compound': 'Soft'},
                    {'lap': stop1, 'compound': 'Hard'},
                    {'lap': stop2, 'compound': 'Medium'}
                ])

        return strategies

    def find_optimal_strategy(self, driver, circuit, grid_pos):
        candidates = self.generate_candidate_strategies()
        best_time = float('inf')
        best_strat = None
        
        print(f"\n🤖 OPTIMIZING STRATEGY: {driver} @ {circuit} (P{grid_pos})")
        print(f"   Testing {len(candidates)} permutations...")

        # Progress bar animation
        total = len(candidates)
        
        for i, strategy in enumerate(candidates):
            # Construct Input
            user_input = {
                "driver": driver,
                "circuit": circuit,
                "grid_position": grid_pos,
                "pit_strategy": strategy
            }

            # Run Simulation SILENTLY (capture output to hidden file)
            with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
                history = self.sim.simulate_race(user_input)
            
            # Get total race time from the last lap
            final_time = history[-1]['total_time']
            
            # Check if this is the new best
            if final_time < best_time:
                best_time = final_time
                best_strat = strategy
                
            # Simple progress indicator
            if i % 5 == 0:
                print(f"   Processed {i}/{total} strategies...", end='\r')

        print(f"   Processed {total}/{total} strategies. Done!      ")
        return best_strat, best_time

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    optimizer = StrategyOptimizer()
    
    # Define Scenario
    driver = "Hamilton"
    circuit = "Abu Dhabi Grand Prix"
    grid = 5
    
    # 1. Run Optimization
    best_strategy, best_time = optimizer.find_optimal_strategy(driver, circuit, grid)
    
    # 2. Display Results
    print("\n" + "="*50)
    print(f"🏆 OPTIMAL STRATEGY FOUND")
    print("="*50)
    print(f"⏱️  Total Race Time: {best_time:.2f}s")
    print("📜 Strategy:")
    for stop in best_strategy:
        lap_info = "Start" if stop['lap'] == 0 else f"Lap {stop['lap']}"
        print(f"   - {lap_info:<10}: {stop['compound']}")
    
    print("\n👇 RUNNING DETAILED SIMULATION OF WINNING STRATEGY 👇")
    
    # 3. Re-run the simulation with the winner to see the logs
    optimizer.sim.simulate_race({
        "driver": driver,
        "circuit": circuit,
        "grid_position": grid,
        "pit_strategy": best_strategy
    })