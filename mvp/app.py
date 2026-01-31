import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from race_simulator_mvp import RaceSimulatorMVP
from strategy_optimizer import StrategyOptimizer

# Page Configuration
st.set_page_config(page_title="F1 Strategy AI", layout="wide")

# Title and Sidebar
st.title("🏎️ F1 Race Strategy AI")
st.sidebar.header("Strategy Settings")

# Initialize Logic
@st.cache_resource
def load_engine():
    sim = RaceSimulatorMVP()
    opt = StrategyOptimizer()
    return sim, opt

sim, opt = load_engine()

# --- SIDEBAR INPUTS ---
# 1. Select Driver & Track
drivers = sorted(sim.df['driver_code'].unique())
circuits = sorted(sim.df['gp_name'].unique())

selected_driver = st.sidebar.selectbox("Select Driver", drivers, index=drivers.index("HAM") if "HAM" in drivers else 0)
selected_circuit = st.sidebar.selectbox("Select Circuit", circuits, index=circuits.index("Abu Dhabi Grand Prix") if "Abu Dhabi Grand Prix" in circuits else 0)

# Get Scenario Data
scenario_df = sim.df[
    (sim.df['driver_code'] == selected_driver) & 
    (sim.df['gp_name'] == selected_circuit)
].sort_values('Year', ascending=False)

if not scenario_df.empty:
    scenario = scenario_df.iloc[0]
    st.sidebar.success(f"Loaded Data: {scenario['Year']} Season")
    
    # Strategy Inputs
    st.sidebar.subheader("Pit Stop Strategy")
    start_tyre = st.sidebar.radio("Starting Tyre", ["Soft", "Medium", "Hard"], index=1)
    
    pit_laps = st.sidebar.multiselect(
        "Pit Stop Laps", 
        options=list(range(1, int(scenario['total_laps_completed']))),
        default=[20]
    )
    
    pit_tyres = []
    for lap in pit_laps:
        tyre = st.sidebar.radio(f"Tyre after Lap {lap} Pit", ["Soft", "Medium", "Hard"], key=lap, index=2)
        pit_tyres.append(tyre)

    # --- MAIN DASHBOARD ---
    
    # Col 1: Race Info
    col1, col2, col3 = st.columns(3)
    col1.metric("Grid Position", f"P{int(scenario['grid_position'])}")
    col2.metric("Base Pace", f"{scenario['avg_lap_time_circuit']:.2f}s")
    col3.metric("Total Laps", int(scenario['total_laps_completed']))

    # Run Button
    if st.button("🚀 Run Simulation"):
        # Construct Strategy Object
        user_strategy = [{'lap': 0, 'compound': start_tyre}]
        
        # Sort pits by lap to be safe
        sorted_pits = sorted(zip(pit_laps, pit_tyres))
        for lap, tyre in sorted_pits:
            user_strategy.append({'lap': lap, 'compound': tyre})
            
        with st.spinner('Simulating Race & Optimizing AI...'):
            # 1. Run User Sim
            user_input = {
                "driver": scenario['driver_code'],
                "circuit": scenario['gp_name'],
                "grid_position": scenario['grid_position'],
                "pit_strategy": user_strategy
            }
            user_history = sim.simulate_race(user_input)
            user_time = user_history[-1]['total_time']
            
            # 2. Run AI Sim
            ai_strat, ai_time = opt.find_optimal_strategy(
                scenario['driver_code'], 
                scenario['gp_name'], 
                scenario['grid_position']
            )
            ai_input = {
                "driver": scenario['driver_code'],
                "circuit": scenario['gp_name'],
                "grid_position": scenario['grid_position'],
                "pit_strategy": ai_strat
            }
            ai_history = sim.simulate_race(ai_input)

        # --- RESULTS AREA ---
        st.subheader("🏁 Race Results")
        
        # Determine Winner
        diff = user_time - ai_time
        if diff < 0:
            st.success(f"🏆 You WON by {abs(diff):.2f} seconds!")
        else:
            st.error(f"❌ AI Won by {diff:.2f} seconds.")

        # Interactive Plot (Plotly)
        fig = go.Figure()
        
        # User Line
        fig.add_trace(go.Scatter(
            x=[x['lap'] for x in user_history],
            y=[x['total_time'] for x in user_history],
            mode='lines',
            name='Your Strategy',
            line=dict(color='blue', width=3)
        ))
        
        # AI Line
        fig.add_trace(go.Scatter(
            x=[x['lap'] for x in ai_history],
            y=[x['total_time'] for x in ai_history],
            mode='lines',
            name='AI Strategy',
            line=dict(color='red', width=3, dash='dash')
        ))
        
        fig.update_layout(
            title="Race Gap Evolution",
            xaxis_title="Lap",
            yaxis_title="Total Race Time (s)",
            hovermode="x unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Display AI Strategy Details
        with st.expander("See AI Strategy Details"):
            st.write(ai_strat)

else:
    st.error("No data found for this driver/track combination.")