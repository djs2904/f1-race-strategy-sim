import sys

# Read the file
with open('data_collection.py', 'r') as f:
    content = f.read()

# Define the old code block
old_code = '''    print(f"Found {len(races)} race events for {year}")
    
    successful = 0
    failed = 0
    
    for idx, race in races.iterrows():
        try:
            gp_name = race['EventName']
            process_race_data(year, gp_name, save_path)
            successful += 1
        except Exception as e:
            print(f"\\nFailed to process {race['EventName']}: {e}")
            failed += 1
            continue
    
    print(f"\\n{'='*80}")
    print(f"SEASON {year} COMPLETE")
    print(f"Successful: {successful} | Failed: {failed}")
    print(f"{'='*80}\\n")'''

# Define the new code block
new_code = '''    print(f"Found {len(races)} race events for {year}")
    
    # Load existing data to skip races already processed
    existing_races = set()
    try:
        existing_df = pd.read_csv(save_path)
        existing_races = set(zip(existing_df['Year'], existing_df['GP_Name']))
        print(f"Found {len(existing_races)} existing races in {save_path}")
    except FileNotFoundError:
        print(f"No existing file found, creating new one")
    
    successful = 0
    failed = 0
    skipped = 0
    
    for idx, race in races.iterrows():
        try:
            gp_name = race['EventName']
            
            # Skip if race already exists
            if (year, gp_name) in existing_races:
                print(f"Skipping {year} {gp_name} (already in CSV)")
                skipped += 1
                continue
            
            process_race_data(year, gp_name, save_path)
            successful += 1
        except Exception as e:
            print(f"\\nFailed to process {race['EventName']}: {e}")
            failed += 1
            continue
    
    print(f"\\n{'='*80}")
    print(f"SEASON {year} COMPLETE")
    print(f"Successful: {successful} | Failed: {failed} | Skipped: {skipped}")
    print(f"{'='*80}\\n")'''

# Replace the code
if old_code in content:
    content = content.replace(old_code, new_code)
    print("✓ Successfully updated collect_season_data function")
else:
    print("✗ Could not find the exact code block to replace")
    sys.exit(1)

# Write the file back
with open('data_collection.py', 'w') as f:
    f.write(content)

print("✓ File saved successfully")
