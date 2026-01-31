import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from race_simulator_enhanced import EnhancedRaceSimulator
from strategy_optimizer_advanced import HybridOptimizer
import numpy as np
import contextlib
import io

# Page Configuration
st.set_page_config(page_title="F1 Strategy AI Pro", layout="wide", page_icon="🏎️")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .stAlert {
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<div class="main-header">🏎️ F1 Race Strategy AI Pro</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Strategy Settings")
    st.markdown("---")

# Initialize Engine
@st.cache_resource
def load_engine():
    """Load the simulator and optimizer with shared dataset path."""
    dataset_path = 'mvp/features_dataset_with_targets.csv'
    
    # Try multiple paths
    import os
    possible_paths = [
        'mvp/features_dataset_with_targets.csv',
        'features_dataset_with_targets.csv',
        'enhanced_mvp/features_dataset_with_targets.csv',
    ]
    
    dataset_path = None
    for path in possible_paths:
        if os.path.exists(path):
            dataset_path = path
            break
    
    sim = EnhancedRaceSimulator(dataset_path)
    opt = HybridOptimizer(dataset_path)
    return sim, opt

with st.spinner('🔧 Loading AI Engine...'):
    sim, opt = load_engine()

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.subheader("🏁 Race Setup")
    
    # Get available data
    if not sim.df.empty:
        # Get unique years
        available_years = sorted(sim.df['Year'].unique(), reverse=True)
        
        # Year selection
        selected_year = st.selectbox(
            "📅 Season Year",
            available_years,
            index=0,
            help="Select which season's data to use for simulation"
        )
        
        # Filter by year
        year_df = sim.df[sim.df['Year'] == selected_year]
        
        drivers = sorted(year_df['driver_code'].unique())
        circuits = sorted(year_df['gp_name'].unique())
        
        st.info(f"📊 Using {selected_year} season data ({len(year_df)} races)")
    else:
        selected_year = 2024
        drivers = ["HAM", "VER", "LEC", "SAI", "NOR"]
        circuits = ["Abu Dhabi Grand Prix", "Monaco Grand Prix", "Silverstone"]
        st.warning("⚠️ No dataset found - using defaults")
    
    selected_driver = st.selectbox(
        "🏎️ Driver", 
        drivers, 
        index=drivers.index("HAM") if "HAM" in drivers else 0
    )
    
    selected_circuit = st.selectbox(
        "🏁 Circuit", 
        circuits, 
        index=circuits.index("Abu Dhabi Grand Prix") if "Abu Dhabi Grand Prix" in circuits else 0
    )
    
    # Get scenario data for selected year
    if not sim.df.empty:
        scenario_df = sim.df[
            (sim.df['driver_code'] == selected_driver) & 
            (sim.df['gp_name'] == selected_circuit) &
            (sim.df['Year'] == selected_year)
        ]
        
        if not scenario_df.empty:
            scenario = scenario_df.iloc[0]
            st.success(f"✅ Data loaded")
            total_laps = int(scenario['total_laps_completed'])
        else:
            scenario = None
            total_laps = 58
            st.warning("⚠️ No data for this combination")
    else:
        scenario = None
        total_laps = 58
    
    st.markdown("---")
    
    # Strategy Configuration
    st.subheader("🛞 Your Strategy")
    
    start_tyre = st.radio(
        "Starting Tyre", 
        ["Soft", "Medium", "Hard"], 
        index=1,
        horizontal=True
    )
    
    num_stops = st.slider("Number of Pit Stops", 1, 3, 1)
    
    pit_laps = []
    pit_tyres = []
    
    for i in range(num_stops):
        col1, col2 = st.columns(2)
        with col1:
            lap = st.number_input(
                f"Stop {i+1} Lap",
                min_value=5,
                max_value=total_laps-5,
                value=min(20 + i*20, total_laps-5),
                key=f"lap_{i}"
            )
            pit_laps.append(lap)
        
        with col2:
            tyre = st.selectbox(
                f"New Tyre",
                ["Soft", "Medium", "Hard"],
                index=2,
                key=f"tyre_{i}"
            )
            pit_tyres.append(tyre)
    
    st.markdown("---")
    
    # Advanced Options
    with st.expander("🔧 Advanced Options"):
        verbose_mode = st.checkbox("Show detailed logs", value=False)
        num_strategies = st.slider(
            "AI Strategies to test",
            min_value=50,
            max_value=500,
            value=200,
            step=50,
            help="More strategies = better optimization but slower"
        )

# --- MAIN DASHBOARD ---

# Display race info if available
if scenario is not None:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📍 Grid Position", f"P{int(scenario['grid_position'])}")
    with col2:
        st.metric("⏱️ Base Pace", f"{scenario['avg_lap_time_circuit']:.2f}s")
    with col3:
        st.metric("🏁 Total Laps", int(scenario['total_laps_completed']))
    with col4:
        weather_emoji = "☀️" if scenario['weather_code'] == 1 else "🌧️"
        st.metric("🌤️ Weather", f"{weather_emoji} Code {int(scenario['weather_code'])}")

st.markdown("---")

# Run Simulation Button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    run_button = st.button("🚀 RUN RACE SIMULATION", use_container_width=True, type="primary")

if run_button:
    if scenario is None:
        # Use default values
        grid_pos = 10
        circuit = selected_circuit
        driver = selected_driver
    else:
        grid_pos = scenario['grid_position']
        circuit = scenario['gp_name']
        driver = scenario['driver_code']
    
    # Construct user strategy
    user_strategy = [{'lap': 0, 'compound': start_tyre}]
    for lap, tyre in sorted(zip(pit_laps, pit_tyres)):
        user_strategy.append({'lap': int(lap), 'compound': tyre})
    
    # Progress indicators
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Run simulations
    status_text.text("🏎️ Simulating your strategy...")
    progress_bar.progress(25)
    
    user_input = {
        "driver": driver,
        "circuit": circuit,
        "grid_position": grid_pos,
        "pit_strategy": user_strategy
    }
    
    user_history = sim.simulate_race(user_input, verbose=False)
    user_time = user_history[-1]['total_time']
    
    status_text.text("🤖 AI calculating optimal strategy (this may take 15-30 seconds)...")
    progress_bar.progress(50)
    
    # Run AI optimization with proper output capture
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        ai_strat, ai_time = opt.find_optimal_strategy(driver, circuit, grid_pos)
    
    # Check if AI result is reasonable
    if abs(ai_time - user_time) > 300:  # More than 5 minutes difference
        st.warning("⚠️ AI optimization may have issues. Re-running with verbose mode...")
        ai_strat, ai_time = opt.find_optimal_strategy(driver, circuit, grid_pos)
    
    progress_bar.progress(75)
    status_text.text("🤖 Simulating AI strategy...")
    
    ai_input = {
        "driver": driver,
        "circuit": circuit,
        "grid_position": grid_pos,
        "pit_strategy": ai_strat
    }
    
    ai_history = sim.simulate_race(ai_input, verbose=False)
    ai_final_time = ai_history[-1]['total_time']
    
    progress_bar.progress(100)
    status_text.empty()
    progress_bar.empty()
    
    # --- VALIDATION CHECK ---
    # If there's a huge discrepancy, show a warning
    time_diff = abs(user_time - ai_final_time)
    
    if time_diff > 120:  # More than 2 minutes difference
        st.warning(f"""
        ⚠️ **Large Time Difference Detected ({time_diff:.0f}s)**
        
        This might indicate:
        - One strategy had significantly more pit stops
        - Tire degradation differences are extreme
        - The AI found a very aggressive/conservative strategy
        
        **Your Strategy:** {len([s for s in user_strategy if s['lap'] > 0])} stop(s)
        **AI Strategy:** {len([s for s in ai_strat if s['lap'] > 0])} stop(s)
        """)
    
    # --- RESULTS SECTION ---
    st.markdown("## 🏁 Race Results")
    
    # Winner announcement
    diff = user_time - ai_final_time
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if diff < -2:  # You're more than 2 seconds faster
            st.success(f"### 🏆 YOU WIN!")
            st.metric("Victory Margin", f"{abs(diff):.2f} seconds", delta=f"{abs(diff):.2f}s faster")
        elif diff > 2:  # AI is more than 2 seconds faster
            st.error(f"### 🤖 AI WINS")
            st.metric("Time Gap", f"{diff:.2f} seconds", delta=f"-{diff:.2f}s slower", delta_color="inverse")
        else:  # Within 2 seconds
            st.info("### 🤝 DEAD HEAT!")
            st.metric("Time Difference", f"{abs(diff):.2f} seconds")
            st.caption("Strategies are essentially equal!")
    
    # Show actual times for transparency
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Your Total Time", f"{user_time:.2f}s")
    with col2:
        st.metric("AI Total Time", f"{ai_final_time:.2f}s")
    
    st.markdown("---")
    
    # Create comprehensive visualization
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Race Time Evolution', 'Tire Performance', 
                       'Lap Time Comparison', 'Tire Age Over Time'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # 1. Race Time Evolution (Main Plot)
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in user_history],
            y=[x['total_time'] for x in user_history],
            mode='lines',
            name='Your Strategy',
            line=dict(color='#3b82f6', width=3),
            hovertemplate='Lap %{x}<br>Total: %{y:.2f}s<extra></extra>'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in ai_history],
            y=[x['total_time'] for x in ai_history],
            mode='lines',
            name='AI Strategy',
            line=dict(color='#ef4444', width=3, dash='dash'),
            hovertemplate='Lap %{x}<br>Total: %{y:.2f}s<extra></extra>'
        ),
        row=1, col=1
    )
    
    # 2. Tire Grip Levels
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in user_history],
            y=[x['grip_level'] * 100 for x in user_history],
            mode='lines',
            name='Your Grip %',
            line=dict(color='#3b82f6', width=2),
            showlegend=False
        ),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in ai_history],
            y=[x['grip_level'] * 100 for x in ai_history],
            mode='lines',
            name='AI Grip %',
            line=dict(color='#ef4444', width=2, dash='dash'),
            showlegend=False
        ),
        row=1, col=2
    )
    
    # 3. Lap Times
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in user_history],
            y=[x['time'] for x in user_history],
            mode='lines',
            name='Your Lap Times',
            line=dict(color='#3b82f6', width=2),
            showlegend=False
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in ai_history],
            y=[x['time'] for x in ai_history],
            mode='lines',
            name='AI Lap Times',
            line=dict(color='#ef4444', width=2, dash='dash'),
            showlegend=False
        ),
        row=2, col=1
    )
    
    # 4. Tire Age
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in user_history],
            y=[x['tyre_age'] for x in user_history],
            mode='lines',
            name='Your Tire Age',
            line=dict(color='#3b82f6', width=2),
            showlegend=False
        ),
        row=2, col=2
    )
    
    fig.add_trace(
        go.Scatter(
            x=[x['lap'] for x in ai_history],
            y=[x['tyre_age'] for x in ai_history],
            mode='lines',
            name='AI Tire Age',
            line=dict(color='#ef4444', width=2, dash='dash'),
            showlegend=False
        ),
        row=2, col=2
    )
    
    # Update layout
    fig.update_xaxes(title_text="Lap", row=2, col=1)
    fig.update_xaxes(title_text="Lap", row=2, col=2)
    fig.update_yaxes(title_text="Total Time (s)", row=1, col=1)
    fig.update_yaxes(title_text="Grip %", row=1, col=2)
    fig.update_yaxes(title_text="Lap Time (s)", row=2, col=1)
    fig.update_yaxes(title_text="Tire Age (laps)", row=2, col=2)
    
    fig.update_layout(
        height=800,
        showlegend=True,
        hovermode='x unified',
        template='plotly_white'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Strategy Comparison Table
    st.markdown("### 📋 Strategy Comparison")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Your Strategy**")
        your_strat_df = pd.DataFrame(user_strategy)
        your_strat_df['lap'] = your_strat_df['lap'].apply(lambda x: 'Start' if x == 0 else f'Lap {x}')
        st.dataframe(your_strat_df, hide_index=True, use_container_width=True)
        
        # Calculate stint lengths
        stints = []
        for i in range(len(user_strategy)):
            if i == len(user_strategy) - 1:
                stint_length = total_laps - user_strategy[i]['lap']
            else:
                stint_length = user_strategy[i+1]['lap'] - user_strategy[i]['lap']
            stints.append(stint_length)
        
        st.markdown(f"**Stint Lengths:** {' + '.join([str(s) for s in stints])} laps")
    
    with col2:
        st.markdown("**AI Optimal Strategy**")
        ai_strat_df = pd.DataFrame(ai_strat)
        ai_strat_df['lap'] = ai_strat_df['lap'].apply(lambda x: 'Start' if x == 0 else f'Lap {x}')
        st.dataframe(ai_strat_df, hide_index=True, use_container_width=True)
        
        # Calculate AI stint lengths
        ai_stints = []
        for i in range(len(ai_strat)):
            if i == len(ai_strat) - 1:
                stint_length = total_laps - ai_strat[i]['lap']
            else:
                stint_length = ai_strat[i+1]['lap'] - ai_strat[i]['lap']
            ai_stints.append(stint_length)
        
        st.markdown(f"**Stint Lengths:** {' + '.join([str(s) for s in ai_stints])} laps")
    
    # Performance Insights
    with st.expander("🔍 Performance Insights", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            avg_lap_user = np.mean([x['time'] for x in user_history])
            avg_lap_ai = np.mean([x['time'] for x in ai_history])
            st.metric("Avg Lap Time (You)", f"{avg_lap_user:.2f}s")
            st.metric("Avg Lap Time (AI)", f"{avg_lap_ai:.2f}s")
            delta_avg = avg_lap_user - avg_lap_ai
            if abs(delta_avg) > 0.1:
                st.caption(f"{'🟢 AI faster' if delta_avg > 0 else '🔵 You faster'} by {abs(delta_avg):.2f}s/lap")
        
        with col2:
            final_grip_user = user_history[-1]['grip_level']
            final_grip_ai = ai_history[-1]['grip_level']
            st.metric("Final Tire Grip (You)", f"{final_grip_user*100:.0f}%")
            st.metric("Final Tire Grip (AI)", f"{final_grip_ai*100:.0f}%")
            if final_grip_user < 0.85:
                st.caption("⚠️ Your tires were very worn")
            if final_grip_ai < 0.85:
                st.caption("⚠️ AI tires were very worn")
        
        with col3:
            num_stops_user = len([s for s in user_strategy if s['lap'] > 0])
            num_stops_ai = len([s for s in ai_strat if s['lap'] > 0])
            st.metric("Your Pit Stops", num_stops_user)
            st.metric("AI Pit Stops", num_stops_ai)
            if num_stops_user != num_stops_ai:
                st.caption(f"Different strategies: {num_stops_user} vs {num_stops_ai} stops")

else:
    # Show instructions
    st.info(f"""
    ### 👋 Welcome to F1 Strategy AI Pro!
    
    **Current Setup:**
    - 🏎️ Driver: **{selected_driver if 'selected_driver' in locals() else 'Not selected'}**
    - 🏁 Circuit: **{selected_circuit if 'selected_circuit' in locals() else 'Not selected'}**
    - 📅 Season: **{selected_year if 'selected_year' in locals() else 'Not selected'}**
    
    This advanced race simulator uses:
    - **Non-linear tire degradation models** (realistic wear curves)
    - **Intelligent AI optimization** (tests 200+ strategies)
    - **Realistic physics** (fuel load, traffic, grip levels)
    - **Multi-year data support** (experiment with different seasons)
    
    **How to use:**
    1. Select season year (different years have different regulations/performance)
    2. Choose your driver and circuit
    3. Configure your pit strategy in the sidebar
    4. Click "RUN RACE SIMULATION" to battle the AI!
    
    Can you beat the AI? 🏆
    """)

# Footer
st.markdown("---")
st.markdown(f"""
<div style='text-align: center; color: #666;'>
    <p>Powered by Advanced AI Strategy Optimization | Enhanced Physics Engine v2.0</p>
    <p>Season: {selected_year if 'selected_year' in locals() else 'N/A'} | 
       Strategies Tested: {num_strategies if 'num_strategies' in locals() else '200+'}</p>
</div>
""", unsafe_allow_html=True)