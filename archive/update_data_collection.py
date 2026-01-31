import re

# Read the file
with open('data_collection.py', 'r') as f:
    content = f.read()

# Find and replace the main block
old_code = """if __name__ == "__main__":
    \"\"\"
    Usage Examples:
    \"\"\"
    
    # Example 1: Collect a single race
    # process_race_data(2024, 'Austrian Grand Prix', 'f1_race_data.csv')
    
    # Example 2: Collect entire 2024 season
    # collect_season_data(2024, 'f1_race_data.csv')
    
    # Example 3: Collect multiple seasons for comprehensive dataset
    for year in [2021, 2022, 2023, 2024]:
        collect_season_data(year, 'f1_race_data_complete.csv')
    
    print("\\n✓ Data collection complete!")
    print("You now have a comprehensive dataset for building your Race Strategy Simulator")"""

new_code = """if __name__ == "__main__":
    \"\"\"
    Usage Examples:
    \"\"\"
    
    # Example 1: Collect a single race
    # process_race_data(2024, 'Austrian Grand Prix', 'f1_race_data.csv')
    
    # Example 2: Collect entire 2024 season
    # collect_season_data(2024, 'f1_race_data.csv')
    
    # Example 3: Collect multiple seasons for comprehensive dataset
    for year in [2021, 2022, 2023, 2024]:
        collect_season_data(year, 'f1_race_data_complete.csv')
    
    # Sort by year to ensure chronological order
    df = pd.read_csv('f1_race_data_complete.csv')
    df = df.sort_values(['Year', 'GP_Name']).reset_index(drop=True)
    df.to_csv('f1_race_data_complete.csv', index=False)
    print(f"Sorted data by Year and GP_Name")
    
    print("\\n✓ Data collection complete!")
    print("You now have a comprehensive dataset for building your Race Strategy Simulator")"""

content = content.replace(old_code, new_code)

# Write the file back
with open('data_collection.py', 'w') as f:
    f.write(content)

print("File updated successfully!")
