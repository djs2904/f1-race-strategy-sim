import pandas as pd

# Check race_entries columns
race_entries = pd.read_csv('normalized_data/race_entries.csv')
print("race_entries columns:", race_entries.columns.tolist())
# Should see: entry_id, gp_id, driver_season_id, session_type, ...
# Should NOT see: driver_id, team_id (these come from driver_seasons!)

# Check driver_seasons columns
driver_seasons = pd.read_csv('normalized_data/driver_seasons.csv')
print("driver_seasons columns:", driver_seasons.columns.tolist())
# Should see: driver_season_id, season_id, driver_id, team_id

# Check driver_seasons columns
drivers = pd.read_csv('normalized_data/drivers.csv')
print("drivers columns:", drivers.columns.tolist())
# Should see: driver_season_id, season_id, driver_id, team_id

# Check grand_prix columns
grand_prix = pd.read_csv('normalized_data/grand_prix.csv')
print("grand_prix columns:", grand_prix.columns.tolist())
# Should see: event_name (NOT gp_name)

# Check seasons columns
seasons = pd.read_csv('normalized_data/seasons.csv')
print("seasons columns:", seasons.columns.tolist())
# Should see: year (confirm if uppercase or lowercase)