import fastf1 as f1
import fastf1.plotting as f1plt
import matplotlib.pyplot as plt
import pandas as pd

# Setup plotting
f1plt.setup_mpl(misc_mpl_mods=False, color_scheme='fastf1')

# 1. Load Data
year, event = 2025, 'Qatar'
race = f1.get_session(year, event, 'R')
quali = f1.get_session(year, event, 'Q')
race.load(telemetry=False)
quali.load(telemetry=False)

# 2. Driver Performance DataFrame
# Combine Race and Quali results efficiently
race_results = race.results[['Abbreviation', 'TeamName', 'Position', 'GridPosition', 'Points', 'Status']].copy()
quali_times = quali.results[['Abbreviation', 'Q1', 'Q2', 'Q3']]

driver_stats = pd.merge(race_results, quali_times, on='Abbreviation', how='left')
driver_stats['PositionChange'] = driver_stats['GridPosition'] - driver_stats['Position']

# 3. Lap Data Cleaning
# Filter once, use many times
clean_laps = race.laps.pick_wo_box().pick_accurate().copy()
clean_laps['LapTimeSeconds'] = clean_laps['LapTime'].dt.total_seconds()

# 4. Global Tire Degradation Analysis
# Group by Compound and Age to see how tires fall off
degradation = clean_laps.groupby(['Compound', 'TyreLife']).agg({
    'LapTimeSeconds': ['mean', 'std', 'count']
}).reset_index()

# Flatten the multi-index columns
degradation.columns = ['Compound', 'TyreLife', 'MeanTime', 'StdDev', 'Count']

# 5. Visualization
fig, ax = plt.subplots(figsize=(12, 7))

for compound in degradation['Compound'].unique():
    # Only plot data where we have at least 3 cars providing data for reliability
    df_plot = degradation[(degradation['Compound'] == compound) & (degradation['Count'] >= 3)]
    
    if not df_plot.empty:
        color = f1plt.get_compound_color(compound, session=race)
        
        ax.plot(df_plot['TyreLife'], df_plot['MeanTime'], 
                label=compound, color=color, marker='o', markersize=4)
        
        ax.fill_between(df_plot['TyreLife'], 
                        df_plot['MeanTime'] - df_plot['StdDev'],
                        df_plot['MeanTime'] + df_plot['StdDev'],
                        color=color, alpha=0.15)

ax.set_title(f'Tire Degradation Profile: {event} {year}', fontsize=14)
ax.set_xlabel('Tire Age (Laps)')
ax.set_ylabel('Lap Time (Seconds)')
ax.legend()
ax.grid(True, linestyle='--', alpha=0.6)

# Focus the Y-axis on the competitive range (ignoring extreme outliers)
y_min = degradation['MeanTime'].quantile(0.05)
y_max = degradation['MeanTime'].quantile(0.95)
ax.set_ylim([y_min - 1, y_max + 1])

plt.tight_layout()
plt.show()

# 6. Quick Insight: Strategy Summary
stint_summary = clean_laps.groupby(['Driver', 'Stint', 'Compound']).agg({
    'LapNumber': 'count',
    'LapTimeSeconds': 'mean'
}).rename(columns={'LapNumber': 'LapsInStint', 'LapTimeSeconds': 'AvgPace'})

print("\n--- Strategy & Pace Summary ---")
print(stint_summary.head(15))