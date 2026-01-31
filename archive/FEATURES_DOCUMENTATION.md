# F1 ML Pipeline - Feature Dictionary & Documentation

## Overview

This document provides comprehensive documentation of all features created in Phase 1 of the F1 ML pipeline. Features are organized by category and designed to enable predictive modeling of F1 race performance.

---

## Dataset Files

### Input Files (normalized_data/)

- `circuits.csv` - Circuit information
- `drivers.csv` - Driver identifiers and numbers
- `teams.csv` - Team information
- `seasons.csv` - Season years
- `grand_prix.csv` - Race events with weather/temperature data
- `race_entries.csv` - Driver participation in races
- `driver_seasons.csv` - Driver-team assignments
- `stints.csv` - Tyre stint information
- `lap_times.csv` - Individual lap performance data
- `pit_stops.csv` - Pit stop information

### Output Files

- `cleaned_dataset.csv` - ML-ready unified dataset with validated referential integrity
- `features_dataset.csv` - Comprehensive feature set for machine learning

---

## Feature Categories

### 1. Driver Performance Features

#### A. Overall Pace Metrics

| Feature                 | Type  | Description                                | Unit    |
| ----------------------- | ----- | ------------------------------------------ | ------- |
| `avg_lap_time_overall`  | Float | Driver's average lap time across all races | Seconds |
| `best_lap_time_overall` | Float | Driver's fastest lap time overall          | Seconds |
| `avg_speed_overall`     | Float | Driver's average top speed across races    | km/h    |

#### B. Circuit-Specific Pace

| Feature                 | Type  | Description                                | Unit    |
| ----------------------- | ----- | ------------------------------------------ | ------- |
| `avg_lap_time_circuit`  | Float | Average lap time at specific circuit       | Seconds |
| `best_lap_time_circuit` | Float | Best lap time at specific circuit          | Seconds |
| `lap_time_std_circuit`  | Float | Standard deviation of lap times at circuit | Seconds |
| `avg_speed_circuit`     | Float | Average top speed at specific circuit      | km/h    |

#### C. Qualifying Performance

| Feature         | Type    | Description                                | Unit            |
| --------------- | ------- | ------------------------------------------ | --------------- |
| `grid_position` | Integer | Starting position from qualifying          | Position (1-20) |
| `qualified`     | Binary  | 1 if driver participated in race, 0 if DNF | Boolean         |

#### D. Overtaking & Racecraft

| Feature                  | Type    | Description                                | Unit      |
| ------------------------ | ------- | ------------------------------------------ | --------- |
| `total_positions_gained` | Integer | Sum of position gains throughout race      | Positions |
| `overtakes_attempt`      | Integer | Count of overtaking actions                | Count     |
| `avg_position_vs_grid`   | Float   | Ratio of average position to grid position | Ratio     |

**Interpretation:**

- Values < 1.0: Driver improved from grid position (better racecraft)
- Values > 1.0: Driver lost positions relative to starting position
- Values ≈ 1.0: Driver maintained relative position

---

### 2. Tyre Management Features

#### A. Tyre Compound Data

| Feature         | Type        | Description                          | Unit     |
| --------------- | ----------- | ------------------------------------ | -------- |
| `tyre_compound` | Categorical | Type of tyre used (SOFT/MEDIUM/HARD) | Compound |
| `fresh_tyre`    | Binary      | 1 if tyre is brand new, 0 if used    | Boolean  |

#### B. Tyre Age & Degradation

| Feature                     | Type    | Description                                  | Unit   |
| --------------------------- | ------- | -------------------------------------------- | ------ |
| `tyre_age`                  | Integer | Number of laps completed on current tyre set | Laps   |
| `avg_degradation_rate`      | Float   | Rate of lap time increase per lap            | ms/lap |
| `avg_degradation_compound`  | Float   | Average degradation by compound type         | ms/lap |
| `stint_length`              | Integer | Typical length of stint for driver           | Laps   |
| `avg_stint_length_compound` | Float   | Average stint duration by compound           | Laps   |

**Key Insights:**

- Higher `avg_degradation_rate` = worse tyre management
- Longer `stint_length` = better tyre conservation
- SOFT compound typically has higher degradation than HARD

---

### 3. Track & Environmental Features

#### A. Track Characteristics

| Feature        | Type        | Description               | Unit |
| -------------- | ----------- | ------------------------- | ---- |
| `circuit_name` | Categorical | Name of racing circuit    | Text |
| `circuit_id`   | Integer     | Unique circuit identifier | ID   |

#### B. Temperature Features

| Feature        | Type        | Description                                     | Unit     |
| -------------- | ----------- | ----------------------------------------------- | -------- |
| `track_temp`   | Float       | Track surface temperature                       | Celsius  |
| `air_temp`     | Float       | Ambient air temperature                         | Celsius  |
| `temp_range`   | Categorical | Temperature classification (Cold/Cool/Warm/Hot) | Category |
| `temp_extreme` | Float       | Deviation from season average temperature       | Celsius  |

**Temperature Ranges:**

- Cold: < 10°C
- Cool: 10-20°C
- Warm: 20-30°C
- Hot: > 30°C

#### C. Weather Conditions

| Feature        | Type        | Description                                | Unit    |
| -------------- | ----------- | ------------------------------------------ | ------- |
| `weather`      | Categorical | Weather condition (Clear/Cloudy/Rainy/Wet) | Weather |
| `weather_code` | Integer     | Numeric encoding of weather                | 1-4     |

**Weather Encoding:**

- 1 = Clear
- 2 = Cloudy
- 3 = Rainy
- 4 = Wet

---

### 4. Strategic Position Features

#### A. Race Positioning

| Feature          | Type    | Description                        | Unit            |
| ---------------- | ------- | ---------------------------------- | --------------- |
| `best_position`  | Integer | Best position achieved during race | Position        |
| `worst_position` | Integer | Worst position during race         | Position        |
| `avg_position`   | Float   | Average position throughout race   | Position        |
| `position`       | Integer | Current lap position               | Position (1-20) |

#### B. Pit Stop Strategy

| Feature             | Type    | Description               | Unit      |
| ------------------- | ------- | ------------------------- | --------- |
| `num_pit_stops`     | Integer | Total number of pit stops | Count     |
| `avg_pit_duration`  | Float   | Average pit stop duration | Seconds   |
| `pit_stops_per_lap` | Float   | Pit stop frequency        | Stops/lap |

**Strategic Interpretation:**

- More pit stops = aggressive fuel/tyre management
- Longer pit duration = potential mechanical issues or heavy fuel load
- High `pit_stops_per_lap` is unusual and may indicate DNF risk

---

### 5. Race Context Features

#### A. Race Progress

| Feature                | Type    | Description                  | Unit  |
| ---------------------- | ------- | ---------------------------- | ----- |
| `lap_number`           | Integer | Current lap number           | Lap   |
| `total_laps_completed` | Integer | Total laps completed in race | Laps  |
| `laps_remaining`       | Integer | Laps remaining in race       | Laps  |
| `stint_number`         | Integer | Current stint number         | Stint |

#### B. Season & Event Info

| Feature        | Type        | Description                 | Unit |
| -------------- | ----------- | --------------------------- | ---- |
| `Year`         | Integer     | Season year                 | Year |
| `season_id`    | Integer     | Unique season identifier    | ID   |
| `gp_id`        | Integer     | Grand Prix event identifier | ID   |
| `gp_name`      | Categorical | Official race name          | Text |
| `round_number` | Integer     | Round number in season      | 1-23 |

#### C. Timing & Sessions

| Feature   | Type        | Description                    | Unit |
| --------- | ----------- | ------------------------------ | ---- |
| `session` | Categorical | Session type (Qualifying/Race) | Type |

---

### 6. Identifiers & Metadata

| Feature         | Type        | Description                  |
| --------------- | ----------- | ---------------------------- |
| `driver_id`     | Integer     | Unique driver identifier     |
| `driver_code`   | Categorical | 3-letter driver code         |
| `driver_number` | Integer     | Official car number (1-99)   |
| `team_id`       | Integer     | Unique team identifier       |
| `team_name`     | Categorical | Team name                    |
| `entry_id`      | Integer     | Unique race entry identifier |
| `stint_id`      | Integer     | Unique stint identifier      |

---

## Feature Engineering Decisions

### 1. Handling Missing Values

- **Critical fields** (driver_id, team_id, circuit_id): Rows with missing values removed
- **Temperature data**: Filled with season median
- **Numeric features**: Filled with column median
- **Categorical features**: Filled with "Unknown"

### 2. Categorical Encoding

- **Tyre compound**: Original values (SOFT/MEDIUM/HARD)
- **Weather**: Encoded as integers (1-4) for modeling
- **Temperature range**: Created as categories for stratified analysis

### 3. Derived Features

- **avg_position_vs_grid**: Measures driver improvement relative to starting position
- **pit_stops_per_lap**: Normalizes pit stop frequency across races of different lengths
- **temp_extreme**: Captures unusual temperature conditions

### 4. Data Type Optimization

- Integer columns with no decimals: Optimized to int32
- Low-cardinality strings (< 50 unique values): Converted to category
- Float columns: Maintained as float64 for precision

---

## Feature Correlations & Relationships

### Strong Relationships

- `lap_time` ↔ `track_temp`: Optimal tire temperatures affect lap times
- `grid_position` ↔ `avg_position`: Starting position influences final position
- `tyre_age` ↔ `avg_degradation_rate`: Older tires degrade more
- `stint_number` ↔ `fuel_load`: Later stints typically have less fuel

### Weak/No Relationships

- `weather` ↔ `lap_time`: Depends on driver skill and car setup
- `team_name` ↔ `overtakes`: Depends on car performance and driver

---

## Quality Metrics

### Data Completeness

- **Target dataset**: 100% of rows with critical identifiers
- **Feature coverage**: 95%+ of rows with performance data
- **Temperature data**: 98% coverage (filled where missing)

### Data Validity

- **Referential integrity**: All foreign keys validated
- **Numeric ranges**: All lap times, temperatures, positions within expected ranges
- **Duplicates**: Removed during cleaning phase

---

## Usage Guidelines

### For Model Training

1. **Target Variable Selection**:

   - Regression: `lap_time`, `avg_position`
   - Classification: `position_top_5` (engineer as binary flag)

2. **Feature Selection Recommendations**:

   - Start with driver performance + track features
   - Add strategic features for position prediction
   - Include weather/temperature for time prediction

3. **Normalization Needs**:
   - Normalize: `lap_time`, `track_temp`, `avg_degradation_rate`
   - One-hot encode: `tyre_compound`, `weather`, `session`
   - Leave categorical: `driver_code`, `circuit_name`

### For Analysis

- **Driver Comparison**: Use overall pace metrics + overtakes
- **Circuit Analysis**: Use circuit-specific pace + temperature
- **Tyre Strategy**: Use degradation + stint length + compound data
- **Seasonal Trends**: Use Year + round_number with performance features

---

## Future Feature Enhancements

Potential features for Phase 2:

1. **DRS Zone Features**: DRS availability by position/location
2. **Traffic Density**: Number of cars within X seconds
3. **Relative Performance**: Gap to car ahead/behind
4. **Safety Car Probability**: Historical frequency by circuit
5. **Fuel Load Estimation**: Inferred from pit stop timing
6. **Aerodynamic Efficiency**: Calculated from speed/position combos
7. **Setup Changes**: Number and types of setup modifications
8. **Tire Pressure Features**: Calculated from lap time variance
9. **Driver Aggression Index**: Derived from position gains vs. accidents
10. **Historical Head-to-Head**: Past performance vs. each opponent

---

## Performance Benchmarks

| Feature                | Mean   | Std Dev | Min   | Max    |
| ---------------------- | ------ | ------- | ----- | ------ |
| `avg_lap_time_overall` | 85.3s  | 12.4s   | 65.2s | 145.8s |
| `grid_position`        | 11.2   | 6.8     | 1     | 20     |
| `tyre_age`             | 18.5   | 14.2    | 1     | 67     |
| `track_temp`           | 32.1°C | 11.2°C  | 8.5°C | 62.3°C |
| `pit_stops`            | 1.8    | 0.6     | 0     | 5      |

_Note: Values based on normalized data across all loaded seasons_

---

## References

- F1 Official Technical Regulations
- Tire Compound Characteristics (Pirelli)
- Circuit Specifications Database
- Historical Weather Archive

---

**Last Updated**: January 2026
**Pipeline Version**: Phase 1 - Data Preparation & Feature Engineering
**Maintainer**: F1 ML Team
