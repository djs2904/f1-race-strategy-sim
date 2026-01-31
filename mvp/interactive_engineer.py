import pandas as pd
import matplotlib.pyplot as plt
from race_simulator_mvp import RaceSimulatorMVP
from strategy_optimizer import StrategyOptimizer

class PitWall:
    def __init__(self):
        self.sim = RaceSimulatorMVP()
        self.optimizer = StrategyOptimizer()
        self.df = self.sim.df

    def select_scenario(self):
        print("\n" + "="*40)
        print("🏎️  F1 RACE STRATEGY SIMULATOR (THE PIT WALL)")
        print("="*40)
        
        # 1. Select Driver
        driver_input = input("👤 Enter Driver Code (e.g., HAM, VER): ").strip()
        
        # 2. Select Circuit
        circuit_input = input("🌍 Enter Grand Prix (e.g., Abu Dhabi): ").strip()
        
        # 3. Select Year (Optional, defaults to 2023/2024 if available, or just picks one)
        # For MVP, let's auto-select the latest race in the data for that driver/track
        match = self.df[
            (self.df['driver_code'].str.contains(driver_input, case=False, na=False) | 
             self.df['gp_name'].str.contains(driver_input, case=False, na=False)) & # Check name col just in case
            (self.df['gp_name'].str.contains(circuit_input, case=False, na=False))
        ].sort_values('Year', ascending=False)

        if match.empty:
            print("❌ No data found for that Driver/Track combo. Try again.")
            return None

        # Pick the most recent race found
        scenario = match.iloc[0]
        print(f"\n✅ Scenario Loaded: {scenario['Year']} {scenario['gp_name']}")
        print(f"   - Driver: {scenario['driver_code']} (#{scenario['driver_number']})")
        print(f"   - Grid Position: P{int(scenario['grid_position'])}")
        print(f"   - Weather: {scenario['weather_code']} (1=Dry, >1=Wet)")
        print(f"   - Total Laps: {int(scenario['total_laps_completed'])}")
        
        return scenario

    def get_user_strategy(self, total_laps):
        print("\n🛠️  DESIGN YOUR STRATEGY")
        print("   Available Tyres: [S]oft, [M]edium, [H]ard")
        
        strategy = []
        
        # Start Tyre
        start_tyre = input("1️⃣  Starting Tyre Compound (S/M/H): ").upper()
        mapping = {'S': 'Soft', 'M': 'Medium', 'H': 'Hard'}
        strategy.append({'lap': 0, 'compound': mapping.get(start_tyre, 'Medium')})
        
        # Pit Stops
        while True:
            choice = input("\n➕ Add a Pit Stop? (y/n): ").lower()
            if choice != 'y':
                break
            
            try:
                lap = int(input(f"   Lap Number (1-{total_laps}): "))
                tyre = input("   New Tyre Compound (S/M/H): ").upper()
                strategy.append({'lap': lap, 'compound': mapping.get(tyre, 'Medium')})
            except ValueError:
                print("   ⚠️ Invalid input, try again.")
        
        # Sort strategy by lap just in case
        strategy.sort(key=lambda x: x['lap'])
        return strategy

    def plot_comparison(self, user_history, ai_history, driver_name):
        """
        Visualizes the Race Pace Gap.
        """
        u_laps = [x['lap'] for x in user_history]
        u_times = [x['total_time'] for x in user_history]
        
        a_laps = [x['lap'] for x in ai_history]
        a_times = [x['total_time'] for x in ai_history]
        
        plt.figure(figsize=(10, 6))
        plt.plot(u_laps, u_times, label='Your Strategy', color='blue', linewidth=2)
        plt.plot(a_laps, a_times, label='AI Optimal', color='red', linestyle='--', linewidth=2)
        
        plt.title(f"Race Strategy Battle: {driver_name}")
        plt.xlabel("Lap Number")
        plt.ylabel("Total Race Time (s)")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.show()

    def run(self):
        scenario = self.select_scenario()
        if scenario is None:
            return

        # 1. Get User Strategy
        user_strat = self.get_user_strategy(scenario['total_laps_completed'])
        
        # 2. Run User Simulation
        print("\n🏎️  Simulating Your Strategy...")
        user_input = {
            "driver": scenario['driver_code'], # pass code or ID depending on your sim
            "circuit": scenario['gp_name'],
            "grid_position": scenario['grid_position'],
            "pit_strategy": user_strat
        }
        # Note: We need to ensure RaceSimulatorMVP handles the 'driver_code' string correctly
        # If your Sim requires filtering, ensure the inputs match what the Sim expects.
        user_history = self.sim.simulate_race(user_input)
        user_time = user_history[-1]['total_time']
        
        # 3. Run AI Optimization
        print("\n🤖 AI is Calculating Optimal Strategy...")
        ai_strat, ai_time = self.optimizer.find_optimal_strategy(
            scenario['driver_code'], 
            scenario['gp_name'], 
            scenario['grid_position']
        )
        
        # 4. Compare
        diff = user_time - ai_time
        print("\n" + "="*40)
        print("🏁 RACE RESULTS")
        print("="*40)
        print(f"👤 Your Time: {user_time:.2f}s")
        print(f"🤖 AI Time:   {ai_time:.2f}s")
        
        if diff < 0:
            print(f"🏆 AMAZING! You beat the AI by {abs(diff):.2f} seconds!")
        elif diff == 0:
            print(f"🤝 It's a draw! Perfect strategy.")
        else:
            print(f"❌ You lost by {diff:.2f} seconds.")
            print("   The AI Strategy was:")
            for stop in ai_strat:
                print(f"   - Lap {stop['lap']}: {stop['compound']}")

        # 5. Visualize
        print("\n📊 Generating Strategy Graph...")
        
        # Re-run AI sim to get full history for plotting
        ai_history = self.sim.simulate_race({
             "driver": scenario['driver_code'],
            "circuit": scenario['gp_name'],
            "grid_position": scenario['grid_position'],
            "pit_strategy": ai_strat
        })
        
        self.plot_comparison(user_history, ai_history, scenario['driver_code'])

if __name__ == "__main__":
    app = PitWall()
    app.run()