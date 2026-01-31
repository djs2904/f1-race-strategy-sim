import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from race_simulator_enhanced import EnhancedRaceSimulator
from strategy_optimizer_advanced import HybridOptimizer
from track_visualizer import TrackVisualizer
from race_results_manager import RaceResultsManager
from season_2026_predictor import Season2026Predictor
from driver_metadata import DriverMetadata
from strategy_explainer import StrategyExplainer
from championship_tracker import ChampionshipTracker
import numpy as np
import contextlib
import io

# Page Configuration
st.set_page_config(page_title="F1 Strategy AI Pro v3.0", layout="wide", page_icon="🏎️")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .comparison-box {
        border: 2px solid #e5e7eb;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: #f9fafb;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<div class="main-header">🏎️ F1 Race Strategy AI Pro v3.0</div>', unsafe_allow_html=True)

# Initialize Engines
@st.cache_resource
def load_engines():
    """Load all engines and managers."""
    import os
    
    # Find dataset
    possible_paths = [
        'mvp/features_dataset_with_targets.csv',
        'features_dataset_with_targets.csv',
        'enhanced_mvp/features_dataset_with_targets.csv',
        '/mnt/user-data/uploads/features_dataset_with_targets.csv'
    ]
    
    dataset_path = None
    for path in possible_paths:
        if os.path.exists(path):
            dataset_path = path
            break
    
    sim = EnhancedRaceSimulator(dataset_path)
    opt = HybridOptimizer(dataset_path)
    viz = TrackVisualizer()
    results_mgr = RaceResultsManager(dataset_path)
    predictor_2026 = Season2026Predictor()
    driver_meta = DriverMetadata(dataset_path)
    explainer = StrategyExplainer()
    championship = ChampionshipTracker(dataset_path)
    
    return sim, opt, viz, results_mgr, predictor_2026, driver_meta, explainer, championship

with st.spinner('🔧 Loading AI Engine...'):
    sim, opt, viz, results_mgr, predictor_2026, driver_meta, explainer, championship = load_engines()

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Control Panel")
    st.markdown("---")
    
    # Mode Selection
    mode = st.radio(
        "🎯 Select Mode",
        ["Historical Data Analysis", "2026 Season Predictions"],
        help="Choose between analyzing historical races or making 2026 predictions"
    )
    
    st.markdown("---")
    
    if mode == "Historical Data Analysis":
        st.subheader("🏁 Historical Race Setup")
        
        # Get available data
        if not sim.df.empty:
            available_years = sorted(sim.df['Year'].unique(), reverse=True)
            
            selected_year = st.selectbox(
                "📅 Season Year",
                available_years,
                index=0
            )
            
            year_df = sim.df[sim.df['Year'] == selected_year]
            drivers = sorted(year_df['driver_code'].unique())
            circuits = sorted(year_df['gp_name'].unique())
            
            st.info(f"📊 {selected_year} ({len(year_df)} races)")
        else:
            selected_year = 2024
            drivers = ["HAM", "VER", "LEC"]
            circuits = ["Abu Dhabi Grand Prix"]
            st.warning("⚠️ Using defaults")
        
        selected_driver = st.selectbox("🏎️ Driver", drivers)
        selected_circuit = st.selectbox("🏁 Circuit", circuits)
        
        # Get scenario data
        scenario = None
        total_laps = 58
        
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
                st.warning("⚠️ No data")
        
    else:  # 2026 Mode
        st.subheader("🔮 2026 Prediction")
        
        calendar_2026 = predictor_2026.get_calendar()
        selected_race_2026 = st.selectbox("🏁 2026 Race", calendar_2026['race'].tolist())
        race_info = calendar_2026[calendar_2026['race'] == selected_race_2026].iloc[0]
        
        drivers_2026 = predictor_2026.get_predicted_drivers()
        selected_driver = st.selectbox("🏎️ Driver", sorted(drivers_2026['driver'].unique()))
        driver_team = drivers_2026[drivers_2026['driver'] == selected_driver]['team'].iloc[0]
        st.caption(f"Team: {driver_team}")
        
        selected_circuit = selected_race_2026
        total_laps = int(race_info.get('laps', 58))  # Use actual lap count from calendar
        scenario = None
    
    st.markdown("---")
    
    # Strategy Configuration
    st.subheader("🛞 Your Strategy")
    
    # Weather Selection
    weather = st.radio("🌤️ Weather", ["☀️ Dry", "🌧️ Wet"], horizontal=True)
    weather_condition = "dry" if weather == "☀️ Dry" else "wet"
    
    if weather_condition == "wet":
        st.info("💧 Wet conditions detected! Intermediate and Wet compounds available.")
        available_tyres = ["Soft", "Medium", "Hard", "Intermediate", "Wet"]
    else:
        available_tyres = ["Soft", "Medium", "Hard"]
    
    start_tyre = st.radio("Starting Tyre", available_tyres, index=1, horizontal=True)
    num_stops = st.slider("Pit Stops", 1, 3, 1)
    
    pit_laps = []
    pit_tyres = []
    
    for i in range(num_stops):
        col1, col2 = st.columns(2)
        with col1:
            lap = st.number_input(f"Stop {i+1} Lap", min_value=5, max_value=total_laps-5,
                                 value=min(20 + i*20, total_laps-5), key=f"lap_{i}")
            pit_laps.append(lap)
        with col2:
            tyre = st.selectbox(f"New Tyre", available_tyres, index=2, key=f"tyre_{i}")
            pit_tyres.append(tyre)
    
    st.markdown("---")
    
    # Advanced Options
    with st.expander("🔧 Advanced Options"):
        show_track_map = st.checkbox("Show track map", value=True)
        show_actual_results = st.checkbox("Compare with actual results", value=True)
        num_strategies = st.slider("AI strategies", 50, 500, 200, 50)

# --- MAIN DASHBOARD ---

# Track Map
if mode == "Historical Data Analysis" and show_track_map:
    st.subheader(f"🗺️ {selected_circuit}")
    
    circuit_mapping = {
        "Abu Dhabi Grand Prix": "Abu Dhabi",
        "Monaco Grand Prix": "Monaco",
        "British Grand Prix": "Silverstone",
        "Bahrain Grand Prix": "Bahrain",
        "Spanish Grand Prix": "Spain",
        "Hungarian Grand Prix": "Hungary",
        "Italian Grand Prix": "Monza",
        "Belgian Grand Prix": "Belgium",
        "Singapore Grand Prix": "Singapore",
        "Japanese Grand Prix": "Japan",
        "United States Grand Prix": "United States",
        "Mexican Grand Prix": "Mexico City",
        "Brazilian Grand Prix": "Brazil",
        "Australian Grand Prix": "Australia",
        "Austrian Grand Prix": "Austria",
        "Canadian Grand Prix": "Canada",
        "Saudi Arabian Grand Prix": "Saudi Arabia",
        "Miami Grand Prix": "Miami",
        "Azerbaijan Grand Prix": "Azerbaijan",
        "Dutch Grand Prix": "Netherlands",
        "Qatar Grand Prix": "Qatar",
        "Las Vegas Grand Prix": "Las Vegas"
    }
    
    fastf1_name = circuit_mapping.get(selected_circuit, selected_circuit)
    
    try:
        track_fig = viz.create_track_visualization(fastf1_name, selected_year, show_corners=True)
        st.plotly_chart(track_fig, use_container_width=True)
    except Exception as e:
        st.warning(f"⚠️ Track map unavailable")
    
    st.markdown("---")

# Race Info
if mode == "Historical Data Analysis":
    if scenario is not None:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📍 Grid", f"P{int(scenario['grid_position'])}")
        with col2:
            st.metric("⏱️ Base Pace", f"{scenario['avg_lap_time_circuit']:.2f}s")
        with col3:
            st.metric("🏁 Laps", int(scenario['total_laps_completed']))
        with col4:
            st.metric("🌤️ Weather", "☀️ Dry" if scenario['weather_code'] == 1 else "🌧️ Wet")
else:
    st.subheader(f"🔮 {selected_race_2026}")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📅 Date", race_info['date'])
    with col2:
        st.metric("🏁 Circuit", race_info['circuit'].split()[-2] if len(race_info['circuit'].split()) > 2 else race_info['circuit'])
    with col3:
        st.metric("📊 Laps", int(race_info.get('laps', 58)))

st.markdown("---")

# Run Button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    button_text = "🚀 RUN SIMULATION" if mode == "Historical Data Analysis" else "🔮 SIMULATE 2026"
    run_button = st.button(button_text, use_container_width=True, type="primary")

if run_button:
    # Fixed: Proper None check for pandas Series
    if mode == "Historical Data Analysis" and scenario is not None:
        grid_pos = scenario['grid_position']
    else:
        grid_pos = 10
    
    user_strategy = [{'lap': 0, 'compound': start_tyre}]
    for lap, tyre in sorted(zip(pit_laps, pit_tyres)):
        user_strategy.append({'lap': int(lap), 'compound': tyre})
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("🏎️ Simulating...")
    progress_bar.progress(25)
    
    user_input = {
        "driver": selected_driver,
        "circuit": selected_circuit,
        "grid_position": grid_pos,
        "weather": weather_condition,
        "pit_strategy": user_strategy
    }
    
    user_history = sim.simulate_race(user_input, verbose=False)
    user_time = user_history[-1]['total_time']
    
    status_text.text("🤖 AI optimizing...")
    progress_bar.progress(50)
    
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        ai_strat, ai_best_time = opt.find_optimal_strategy(selected_driver, selected_circuit, grid_pos)
    
    progress_bar.progress(75)
    
    ai_input = user_input.copy()
    ai_input['pit_strategy'] = ai_strat
    ai_history = sim.simulate_race(ai_input, verbose=False)
    ai_final_time = ai_history[-1]['total_time']
    
    progress_bar.progress(100)
    status_text.text("✅ Complete!")
    
    st.markdown("---")
    
    # Results
    diff = user_time - ai_final_time
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if diff < -2:
            st.success("### 🎉 YOU WIN!")
            st.metric("Advantage", f"{abs(diff):.2f}s", delta=f"{diff:.2f}s faster")
        elif diff > 2:
            st.error("### 🤖 AI WINS")
            st.metric("Gap", f"{diff:.2f}s", delta=f"-{diff:.2f}s slower", delta_color="inverse")
        else:
            st.info("### 🤝 DEAD HEAT!")
            st.metric("Difference", f"{abs(diff):.2f}s")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Your Time", f"{user_time:.2f}s")
    with col2:
        st.metric("AI Time", f"{ai_final_time:.2f}s")
    
    # Actual Results Comparison
    if mode == "Historical Data Analysis" and show_actual_results and results_mgr.is_data_available():
        st.markdown("---")
        st.subheader("📊 vs Actual Race")
        
        actual = results_mgr.get_race_result(selected_driver, selected_circuit, selected_year)
        
        if actual:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown('<div class="comparison-box">', unsafe_allow_html=True)
                st.write("**Your Sim**")
                st.metric("Time", f"{user_time:.2f}s")
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col2:
                st.markdown('<div class="comparison-box">', unsafe_allow_html=True)
                st.write("**AI Sim**")
                st.metric("Time", f"{ai_final_time:.2f}s")
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col3:
                st.markdown('<div class="comparison-box">', unsafe_allow_html=True)
                st.write("**Actual**")
                st.metric("Time", f"{actual['estimated_race_time']:.2f}s")
                st.metric("Position", f"P{actual['final_position']}")
                st.markdown('</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            your_diff = abs(user_time - actual['estimated_race_time'])
            ai_diff = abs(ai_final_time - actual['estimated_race_time'])
            
            with col1:
                accuracy = ((1 - (your_diff / actual['estimated_race_time'])) * 100)
                st.metric("Your Accuracy", f"{max(0, accuracy):.1f}%")
            with col2:
                ai_accuracy = ((1 - (ai_diff / actual['estimated_race_time'])) * 100)
                st.metric("AI Accuracy", f"{max(0, ai_accuracy):.1f}%")
            
            with st.expander("🏁 Actual Details"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"Grid: P{actual['grid_position']}")
                    st.write(f"Finish: P{actual['final_position']}")
                with col2:
                    st.write(f"Stops: {actual['num_pit_stops']}")
                    st.write(f"Weather: {actual['weather']}")
                with col3:
                    st.write(f"Best: {actual['best_lap_time']:.2f}s")
                    st.write(f"Points: {actual['points_scored']}")
    
    # 2026 Predictions Save
    if mode == "2026 Season Predictions":
        st.markdown("---")
        st.subheader("💾 Save Prediction")
        
        with st.form("save_pred"):
            user_id = st.text_input("Username", "user_default")
            pred_pos = st.number_input("Predicted Finish", 1, 20, 5)
            pred_pole = st.selectbox("Predicted Pole", sorted(predictor_2026.get_predicted_drivers()['driver'].unique()))
            weather = st.radio("Weather", ["Dry", "Wet"], horizontal=True)
            notes = st.text_area("Notes", "")
            
            if st.form_submit_button("💾 Save"):
                pred_data = {
                    "driver": selected_driver,
                    "predicted_position": pred_pos,
                    "predicted_strategy": user_strategy,
                    "predicted_pole": pred_pole,
                    "weather_prediction": weather,
                    "notes": notes,
                    "simulated_time": user_time,
                    "ai_optimal_strategy": ai_strat
                }
                
                result = predictor_2026.create_race_prediction(user_id, selected_race_2026, pred_data)
                if result['success']:
                    st.success(f"✅ {result['message']}")
    
    st.markdown("---")
    
    # Charts
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Race Time', 'Tire Grip', 'Lap Times', 'Tire Age')
    )
    
    fig.add_trace(go.Scatter(x=[x['lap'] for x in user_history], y=[x['total_time'] for x in user_history],
                             mode='lines', name='You', line=dict(color='#3b82f6', width=3)), row=1, col=1)
    fig.add_trace(go.Scatter(x=[x['lap'] for x in ai_history], y=[x['total_time'] for x in ai_history],
                             mode='lines', name='AI', line=dict(color='#ef4444', width=3, dash='dash')), row=1, col=1)
    
    fig.add_trace(go.Scatter(x=[x['lap'] for x in user_history], y=[x['grip_level']*100 for x in user_history],
                             mode='lines', line=dict(color='#3b82f6', width=2), showlegend=False), row=1, col=2)
    fig.add_trace(go.Scatter(x=[x['lap'] for x in ai_history], y=[x['grip_level']*100 for x in ai_history],
                             mode='lines', line=dict(color='#ef4444', width=2, dash='dash'), showlegend=False), row=1, col=2)
    
    fig.add_trace(go.Scatter(x=[x['lap'] for x in user_history], y=[x['time'] for x in user_history],
                             mode='lines', line=dict(color='#3b82f6', width=2), showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=[x['lap'] for x in ai_history], y=[x['time'] for x in ai_history],
                             mode='lines', line=dict(color='#ef4444', width=2, dash='dash'), showlegend=False), row=2, col=1)
    
    fig.add_trace(go.Scatter(x=[x['lap'] for x in user_history], y=[x['tyre_age'] for x in user_history],
                             mode='lines', line=dict(color='#3b82f6', width=2), showlegend=False), row=2, col=2)
    fig.add_trace(go.Scatter(x=[x['lap'] for x in ai_history], y=[x['tyre_age'] for x in ai_history],
                             mode='lines', line=dict(color='#ef4444', width=2, dash='dash'), showlegend=False), row=2, col=2)
    
    fig.update_layout(height=800, showlegend=True, hovermode='x unified', template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)
    
    # Strategy Table
    st.markdown("### 📋 Strategies")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Your Strategy**")
        df = pd.DataFrame(user_strategy)
        df['lap'] = df['lap'].apply(lambda x: 'Start' if x == 0 else f'Lap {x}')
        st.dataframe(df, hide_index=True, use_container_width=True)
    
    with col2:
        st.markdown("**AI Strategy**")
        df = pd.DataFrame(ai_strat)
        df['lap'] = df['lap'].apply(lambda x: 'Start' if x == 0 else f'Lap {x}')
        st.dataframe(df, hide_index=True, use_container_width=True)
    
    # ========== NEW FEATURES ==========
    st.markdown("---")
    
    # 1. DRIVER PERFORMANCE METADATA
    st.markdown("### 🏎️ Driver Performance Analysis")
    
    driver_info = driver_meta.get_driver_info(selected_driver)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("👤 Driver", driver_info.get('name', selected_driver))
        st.metric("🏁 Team", driver_info.get('team', 'Unknown'))
    with col2:
        quali_delta = driver_info.get('quali_delta', 0)
        st.metric("⏱️ Quali Delta", f"{quali_delta:+.3f}s", 
                 help="Qualifying pace vs grid average (negative = faster)")
    with col3:
        race_pace = driver_info.get('race_pace', 0)
        st.metric("💨 Race Pace", f"{race_pace:+.3f}s",
                 help="Race pace vs grid average (negative = faster)")
    
    # Driver Strengths
    strengths = driver_meta.get_driver_strengths(selected_driver)
    st.markdown(f"**Strengths**: {' • '.join(strengths)}")
    
    # Season stats if available
    if 'season_stats' in driver_info:
        stats = driver_info['season_stats']
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🎯 Points", int(stats.get('points', 0)))
        with col2:
            st.metric("🏆 Wins", int(stats.get('wins', 0)))
        with col3:
            st.metric("🥊 Podiums", int(stats.get('podiums', 0)))
        with col4:
            st.metric("📊 Races", int(stats.get('races', 0)))
    
    st.markdown("---")
    
    # 2. AI STRATEGY EXPLANATION
    st.markdown("### 🧠 Why The AI Chose This Strategy")
    
    explanation = explainer.explain_pit_strategy(ai_strat, total_laps, selected_circuit)
    
    # Overview
    st.markdown(f"**Strategic Overview**: {explanation['overview']}")
    
    # Stint-by-stint analysis
    with st.expander("📋 Stint-by-Stint Analysis", expanded=True):
        for stint in explanation['stint_analysis']:
            compound_emoji = {"Soft": "🔴", "Medium": "🟡", "Hard": "⚪"}.get(stint['compound'], "")
            st.write(f"**{compound_emoji} Stint {stint['number']}** ({stint['compound']})")
            st.write(f"Laps {stint['start_lap']}-{stint['end_lap']} ({stint['length']} laps)")
            st.write(f"*{stint['analysis']}*")
            st.divider()
    
    # Strategic reasoning
    with st.expander("💡 Strategic Reasoning", expanded=True):
        for i, reason in enumerate(explanation['strategic_reasoning'], 1):
            st.markdown(f"{i}. {reason}")
    
    # Risk assessment
    with st.expander("⚠️ Risk Assessment", expanded=False):
        for risk in explanation['risk_factors']:
            if risk.startswith("✅"):
                st.success(risk)
            else:
                st.warning(risk)
    
    # Advantages
    with st.expander("✅ Strategic Advantages", expanded=False):
        for adv in explanation['advantages']:
            st.info(adv)
    
    st.markdown("---")
    
    # 3. CHAMPIONSHIP TRACKER (for 2026 predictions only)
    if mode == "2026 Season Predictions":
        st.markdown("### 🏆 2026 Championship Contention")
        
        # Get 2026 standings (if available)
        champ_analysis = championship.analyze_championship_contention(
            selected_driver, races_completed=0, total_races=24
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📊 Contention Level", champ_analysis['contention_level'].split()[0])
        with col2:
            st.metric("🎯 Win Probability", f"{champ_analysis['win_probability']:.0f}%")
        with col3:
            st.metric("📈 Max Points", f"{champ_analysis['max_possible_points']}")
        
        st.markdown(champ_analysis['analysis'])
        
        # Scenarios
        with st.expander("📊 Championship Scenarios", expanded=False):
            scenario_data = []
            for scenario in champ_analysis['scenarios']:
                scenario_data.append({
                    'Scenario': scenario['scenario'],
                    'Description': scenario['description'],
                    'Final Points': scenario['final_points'],
                    'Outcome': scenario['outcome']
                })
            st.dataframe(pd.DataFrame(scenario_data), hide_index=True, use_container_width=True)

else:
    # Welcome
    if mode == "Historical Data Analysis":
        st.info(f"""
        ### 👋 F1 Strategy AI Pro v3.0
        
        **New Features:**
        - 🗺️ Real track maps from FastF1
        - 📊 Compare with actual race results
        - 🔮 2026 season predictions
        
        **Setup:** {selected_driver} at {selected_circuit} ({selected_year})
        
        Click RUN to begin! 🏆
        """)
    else:
        st.info("""
        ### 🔮 2026 Season Predictions
        
        Make predictions for the 2026 season with new regulations!
        - 50/50 hybrid power split
        - Active aerodynamics
        - Sustainable fuels
        
        Simulate, predict, and track your accuracy! 📈
        """)

# Footer
st.markdown("---")
st.markdown(f"""
<div style='text-align: center; color: #666;'>
    <p><strong>F1 Strategy AI Pro v3.0</strong></p>
    <p>Data: {"✅" if not sim.df.empty else "❌"} | 
       Results: {"✅" if results_mgr.is_data_available() else "❌"}</p>
</div>
""", unsafe_allow_html=True)