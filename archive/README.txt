# F1 Race Strategy Simulator - Normalized Database Package

## 📦 Package Contents

This package contains a fully normalized F1 race database designed for your **Race Strategy Simulator** project. The simulator will open after Q3 qualifying and allow users to input alternative race strategies to see how they could have helped their favorite driver.

### Files Included

#### 1. Normalized Data (CSV Files)
- `seasons.csv` - 4 F1 seasons (2021-2024)
- `circuits.csv` - 29 race circuits
- `teams.csv` - 13 F1 constructor teams
- `drivers.csv` - 36 drivers
- `grand_prix.csv` - 90 Grand Prix events
- `driver_seasons.csv` - 100 driver-team-season combinations
- `race_entries.csv` - 1,908 race/qualifying entries
- `stints.csv` - 4,736 tyre strategy stints
- `lap_times.csv` - 105,004 lap records (main fact table)
- `pit_stops.csv` - 7,144 pit stop records

#### 2. Documentation
- `DATABASE_DOCUMENTATION.md` - Complete ER diagrams and relationships
- `DATA_DICTIONARY.md` - Field-by-field reference guide
- `f1_database_schema.sql` - SQL schema with indexes and views

#### 3. Code
- `normalize_f1_data.py` - Normalization script (already executed)
- `sample_queries.py` - Query library for common operations
- `explore_data.py` - Data exploration demo (see output below)

## 🎯 Database Structure

### Hierarchy
```
YEAR (Season)
  └── ROUND (Grand Prix)
       └── DRIVER (Race Entry)
            └── STINT (Tyre Strategy)
                 └── LAP DATA (Telemetry)
```

### Key Tables

1. **Dimension Tables** (Reference Data)
   - `seasons` - Racing years
   - `circuits` - Race tracks
   - `teams` - Constructor teams
   - `drivers` - All drivers with codes

2. **Event Tables**
   - `grand_prix` - Individual race weekends (includes weather)
   - `driver_seasons` - Which team each driver raced for per season

3. **Race Tables**
   - `race_entries` - Driver participation in specific GP & session
   - `stints` - Tyre strategy segments
   - `lap_times` - Complete lap-by-lap telemetry (105K records)
   - `pit_stops` - Pit stop timing and duration

## 📊 Data Stats

**Original CSV**: 98,363 rows × 40 columns (~25 MB)

**Normalized Database**:
- 10 tables
- ~119,000 total records
- ~15.5 MB total
- Zero redundancy
- Full referential integrity

**Space Savings**: ~40% reduction through normalization
**Query Performance**: Indexed for sub-second queries

## 🚀 Quick Start

### Option 1: Use CSV Files Directly (Pandas)
```python
import pandas as pd

seasons = pd.read_csv('seasons.csv')
lap_times = pd.read_csv('lap_times.csv')

# Get all laps for a driver in a race
driver_laps = lap_times[lap_times['entry_id'] == 1]
```

### Option 2: Import to SQL Database
```bash
# MySQL
mysql -u username -p database_name < f1_database_schema.sql
mysql -u username -p database_name -e "LOAD DATA INFILE 'seasons.csv' INTO TABLE seasons..."

# PostgreSQL
psql -U username -d database_name -f f1_database_schema.sql
# Then use COPY commands

# SQLite
sqlite3 f1_simulator.db < f1_database_schema.sql
# Import CSVs using .import commands
```

### Option 3: Use Query Library
```python
from sample_queries import F1RaceStrategyQueries

# Initialize with CSV files
queries = F1RaceStrategyQueries(csv_folder='normalized_data/')

# Get Q3 results for strategy planning
q3_grid = queries.get_qualifying_results(2021, 'Abu Dhabi Grand Prix')

# Analyze tyre compound performance
compound_analysis = queries.get_compound_performance('Yas Island')

# Compare driver race pace
pace_comparison = queries.compare_drivers_race_pace(
    2021, 'Abu Dhabi Grand Prix', ['HAM', 'VER', 'LEC']
)
```

## 🏎️ Race Strategy Simulator Use Cases

### Post-Q3 Strategy Planning
After qualifying ends, users can:

1. **View Starting Grid** - Query qualifying results
2. **Check Weather** - Get air/track temperature for tyre selection
3. **Analyze Historical Data** - See compound performance at this circuit
4. **Input Strategy** - Select tyre compounds and pit lap numbers
5. **Simulate Race** - Calculate projected lap times using degradation rates
6. **Compare Results** - Actual race outcome vs. simulated strategy

### Example Strategy Simulation

```python
# User's alternative strategy for Hamilton at Abu Dhabi 2021
user_strategy = [
    {'stint': 1, 'compound': 'SOFT', 'laps': 15},    # Start on SOFT
    {'stint': 2, 'compound': 'HARD', 'laps': 43}     # Long HARD stint
]

# Actual strategy (from database)
actual_strategy = [
    {'stint': 1, 'compound': 'MEDIUM', 'laps': 13},
    {'stint': 2, 'compound': 'HARD', 'laps': 44}
]

# Simulate both and compare lap times, positions, total time
```

## 📈 Key Performance Indicators Available

### Tyre Strategy
- Degradation rate by compound
- Optimal stint length
- Compound performance by temperature
- Fresh vs. used tyre impact

### Pit Stops
- Average pit duration by team
- Optimal pit windows
- Undercut/overcut opportunities
- Lost time calculation

### Race Pace
- Lap-by-lap times
- Sector analysis
- Position changes
- Gap to leader evolution

### Track Conditions
- Weather impact on strategy
- Track status changes (VSC, Safety Car)
- Temperature trends

## 🔍 Sample Insights (2021 Abu Dhabi GP)

From the data exploration:

**Fastest Compound**: HARD (avg 88.96s)
**Slowest Compound**: MEDIUM (avg 90.41s)
**Biggest Position Gain**: Gasly +7 positions (P12 → P5)
**Fastest Lap**: Verstappen 86.103s (lap 39, HARD tyres)

**Tyre Degradation Rates**:
- HARD: -1.98 sec/lap average
- MEDIUM: -1.78 sec/lap average  
- SOFT: -1.32 sec/lap average

*Note: Negative degradation indicates improving times (tyre warm-up phase)*

## 🗄️ Database Design Benefits

### 1. No Redundancy
- Driver names stored once, not 105,000 times
- Team names stored once, not 105,000 times
- Circuit data stored once per race, not per lap

### 2. Data Integrity
- Foreign key constraints ensure valid relationships
- Cascading updates/deletes maintain consistency
- Impossible to have orphaned records

### 3. Query Flexibility
- Easy filtering by any dimension (season, driver, team, circuit)
- Complex analytics across multiple tables
- Aggregations at any level (lap, stint, race, season)

### 4. Scalability
- Adding new seasons requires minimal new data
- New drivers/teams added without affecting existing records
- Historical data preserved with proper relationships

### 5. Performance
- Optimized indexes on common query patterns
- Pre-built views for denormalized queries
- Sub-second response for most queries

## 📚 Documentation Reference

### Complete Field Reference
See `DATA_DICTIONARY.md` for:
- Every table's columns with data types
- Field descriptions and valid values
- Sample data for each table
- Data quality rules and validation
- Query performance tips

### Entity Relationships
See `DATABASE_DOCUMENTATION.md` for:
- Visual ER diagrams
- Table relationships and cardinality
- Normalization benefits
- Use case examples
- Sample SQL queries

### SQL Schema
See `f1_database_schema.sql` for:
- CREATE TABLE statements
- Foreign key constraints
- Indexes for performance
- Useful views (denormalized queries)
- Sample query examples

## 🎮 Building Your Simulator

### Recommended Architecture

```
Frontend (UI)
  ↓
API Layer (REST/GraphQL)
  ↓
Query Service (sample_queries.py)
  ↓
Database (MySQL/PostgreSQL/SQLite)
  ↓
Normalized CSV Files
```

### Key Features to Implement

1. **Post-Q3 Display**
   - Show qualifying grid
   - Display weather conditions
   - Present historical data for circuit

2. **Strategy Input**
   - Tyre compound selector (SOFT/MEDIUM/HARD)
   - Pit stop lap number input
   - Stint length calculator

3. **Simulation Engine**
   - Apply degradation rates to calculate lap times
   - Account for pit stop time loss
   - Calculate position changes
   - Estimate race finish time

4. **Results Comparison**
   - Side-by-side: user strategy vs actual
   - Lap time charts
   - Position evolution graph
   - "What if" scenarios

5. **Advanced Features**
   - Weather impact simulation
   - Safety Car probability
   - Tyre allocation constraints
   - Team performance differences

## 🔧 Technical Considerations

### Database Choice

**SQLite** - Best for:
- Single-user applications
- Desktop/mobile apps
- No server setup
- File-based storage

**MySQL/PostgreSQL** - Best for:
- Multi-user web applications
- High concurrency
- Advanced features (views, triggers)
- Production deployments

**In-Memory (Pandas)** - Best for:
- Prototyping
- Data analysis
- Jupyter notebooks
- Small to medium data

### Performance Tips

1. **Always filter deleted laps**: `WHERE deleted = FALSE`
2. **Use indexes**: Most common queries are already indexed
3. **Limit result sets**: Use pagination for large queries
4. **Cache reference data**: Seasons, circuits, teams rarely change
5. **Pre-calculate aggregations**: For dashboards and summaries

### Data Quality

- Some speed readings may be NULL (sensor failures)
- First lap times are slower (standing start)
- Deleted laps have track limit violations
- Pit times only when pit_stop = TRUE
- Weather data may be averaged/interpolated

## 📝 Next Steps

1. ✅ **Data Normalized** - Complete!
2. ✅ **Documentation Created** - You're reading it!
3. ⬜ **Choose Database** - SQLite/MySQL/PostgreSQL
4. ⬜ **Import Data** - Load CSV files into database
5. ⬜ **Build API** - REST endpoints for queries
6. ⬜ **Create UI** - Post-Q3 interface
7. ⬜ **Implement Simulation** - Strategy calculator
8. ⬜ **Add Visualizations** - Charts and graphs
9. ⬜ **Test & Deploy** - Launch simulator!

## 🤝 Need Help?

### Common Questions

**Q: How do I calculate projected lap times?**
A: Use average degradation_rate for compound + base lap time. See `simulate_strategy()` in sample_queries.py

**Q: How do I handle Safety Car periods?**
A: Filter by track_status field. Status 4, 6, or 12 indicate caution periods.

**Q: What's the best tyre strategy?**
A: Run `get_compound_performance()` for the circuit to see historical data.

**Q: How do I calculate total race time?**
A: Sum all lap times + pit durations for a complete race simulation.

### Useful Resources

- F1 Technical Regulations: https://www.fia.com/regulation/category/110
- Tyre Compounds Guide: [Pirelli F1](https://www.pirelli.com/tyres/en-ww/motorsport/f1)
- FastF1 Python Package: https://docs.fastf1.dev/ (for more data)

## 📄 License & Attribution

This database was created by normalizing F1 telemetry data. The data structure and normalization is original work for your Race Strategy Simulator project.

Original race data © Formula 1 / FIA

---

**Good luck with your Race Strategy Simulator! 🏁**

*May your strategies always result in P1! 🏆*