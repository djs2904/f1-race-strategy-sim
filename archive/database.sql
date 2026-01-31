-- =====================================================================
-- F1 RACE STRATEGY SIMULATOR - NORMALIZED DATABASE SCHEMA
-- =====================================================================
-- This schema supports the Race Strategy Simulator for post-Q3 analysis
-- Hierarchy: YEAR → ROUND (Grand Prix) → DRIVER → LAP DATA
-- =====================================================================

-- =====================================================================
-- 1. DIMENSION TABLES (Reference Data)
-- =====================================================================

-- Seasons Table
CREATE TABLE seasons (
    season_id INT PRIMARY KEY AUTO_INCREMENT,
    year INT NOT NULL UNIQUE,
    INDEX idx_year (year)
);

-- Circuits Table
CREATE TABLE circuits (
    circuit_id INT PRIMARY KEY AUTO_INCREMENT,
    circuit_name VARCHAR(100) NOT NULL UNIQUE,
    INDEX idx_circuit_name (circuit_name)
);

-- Teams Table
CREATE TABLE teams (
    team_id INT PRIMARY KEY AUTO_INCREMENT,
    team_name VARCHAR(100) NOT NULL UNIQUE,
    INDEX idx_team_name (team_name)
);

-- Drivers Table
CREATE TABLE drivers (
    driver_id INT PRIMARY KEY AUTO_INCREMENT,
    driver_code VARCHAR(3) NOT NULL,
    driver_number INT NOT NULL,
    UNIQUE KEY unique_driver (driver_code, driver_number),
    INDEX idx_driver_code (driver_code)
);

-- =====================================================================
-- 2. GRAND PRIX TABLE (Race Events)
-- =====================================================================

CREATE TABLE grand_prix (
    gp_id INT PRIMARY KEY AUTO_INCREMENT,
    season_id INT NOT NULL,
    circuit_id INT NOT NULL,
    round_number INT NOT NULL,
    gp_name VARCHAR(100) NOT NULL,
    air_temp DECIMAL(5,2),
    track_temp DECIMAL(5,2),
    weather VARCHAR(50),
    
    FOREIGN KEY (season_id) REFERENCES seasons(season_id),
    FOREIGN KEY (circuit_id) REFERENCES circuits(circuit_id),
    UNIQUE KEY unique_gp (season_id, round_number),
    INDEX idx_season_round (season_id, round_number),
    INDEX idx_gp_name (gp_name)
);

-- =====================================================================
-- 3. BRIDGE TABLES (Relationships)
-- =====================================================================

-- Driver Seasons (tracks which team a driver raced for in each season)
CREATE TABLE driver_seasons (
    driver_season_id INT PRIMARY KEY AUTO_INCREMENT,
    driver_id INT NOT NULL,
    season_id INT NOT NULL,
    team_id INT NOT NULL,
    
    FOREIGN KEY (driver_id) REFERENCES drivers(driver_id),
    FOREIGN KEY (season_id) REFERENCES seasons(season_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    UNIQUE KEY unique_driver_season (driver_id, season_id),
    INDEX idx_driver_season (driver_id, season_id),
    INDEX idx_team_season (team_id, season_id)
);

-- Race Entries (driver participation in specific GP and session)
CREATE TABLE race_entries (
    entry_id INT PRIMARY KEY AUTO_INCREMENT,
    gp_id INT NOT NULL,
    driver_id INT NOT NULL,
    team_id INT NOT NULL,
    session VARCHAR(10) NOT NULL,  -- Q1, Q2, Q3, R (Race)
    grid_position INT,
    
    FOREIGN KEY (gp_id) REFERENCES grand_prix(gp_id),
    FOREIGN KEY (driver_id) REFERENCES drivers(driver_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    UNIQUE KEY unique_entry (gp_id, driver_id, session),
    INDEX idx_gp_session (gp_id, session),
    INDEX idx_driver_gp (driver_id, gp_id)
);

-- =====================================================================
-- 4. STINT TABLE (Tyre Strategy)
-- =====================================================================

CREATE TABLE stints (
    stint_id INT PRIMARY KEY AUTO_INCREMENT,
    entry_id INT NOT NULL,
    stint_number INT NOT NULL,
    stint_start_lap INT NOT NULL,
    tyre_compound VARCHAR(20),
    fresh_tyre BOOLEAN,
    
    FOREIGN KEY (entry_id) REFERENCES race_entries(entry_id),
    UNIQUE KEY unique_stint (entry_id, stint_number),
    INDEX idx_entry_stint (entry_id, stint_number),
    INDEX idx_tyre_compound (tyre_compound)
);

-- =====================================================================
-- 5. FACT TABLES (Telemetry and Performance Data)
-- =====================================================================

-- Lap Times (main fact table with all telemetry)
CREATE TABLE lap_times (
    lap_id INT PRIMARY KEY AUTO_INCREMENT,
    entry_id INT NOT NULL,
    stint_id INT NOT NULL,
    lap_number INT NOT NULL,
    position INT,
    lap_time DECIMAL(8,3),
    sector1_time DECIMAL(8,3),
    sector2_time DECIMAL(8,3),
    sector3_time DECIMAL(8,3),
    cumulative_time DECIMAL(12,3),
    tyre_life INT,
    lap_in_stint INT,
    speed_fl DECIMAL(6,2),  -- Finish Line speed
    speed_i1 DECIMAL(6,2),  -- Intermediate 1 speed
    speed_i2 DECIMAL(6,2),  -- Intermediate 2 speed
    speed_st DECIMAL(6,2),  -- Speed trap
    track_status INT,       -- Track conditions (1=Green, 2=Yellow, etc.)
    is_personal_best BOOLEAN,
    deleted BOOLEAN,
    deleted_reason VARCHAR(100),
    time_delta_first_lap_stint DECIMAL(10,3),
    degradation_rate DECIMAL(10,6),
    positions_gained INT,
    gap_to_leader DECIMAL(10,3),
    
    FOREIGN KEY (entry_id) REFERENCES race_entries(entry_id),
    FOREIGN KEY (stint_id) REFERENCES stints(stint_id),
    INDEX idx_entry_lap (entry_id, lap_number),
    INDEX idx_stint_lap (stint_id, lap_number),
    INDEX idx_position (position),
    INDEX idx_lap_time (lap_time),
    INDEX idx_deleted (deleted)
);

-- Pit Stops
CREATE TABLE pit_stops (
    pit_stop_id INT PRIMARY KEY AUTO_INCREMENT,
    entry_id INT NOT NULL,
    stint_id INT NOT NULL,
    lap_number INT NOT NULL,
    pit_in_time DECIMAL(12,3),
    pit_out_time DECIMAL(12,3),
    pit_duration DECIMAL(8,3),
    
    FOREIGN KEY (entry_id) REFERENCES race_entries(entry_id),
    FOREIGN KEY (stint_id) REFERENCES stints(stint_id),
    INDEX idx_entry_pitstop (entry_id, lap_number),
    INDEX idx_pit_duration (pit_duration)
);

-- =====================================================================
-- USEFUL VIEWS FOR RACE STRATEGY SIMULATOR
-- =====================================================================

-- View: Complete Race Data (denormalized for easy querying)
CREATE VIEW vw_complete_race_data AS
SELECT 
    s.year,
    gp.round_number,
    gp.gp_name,
    c.circuit_name,
    d.driver_code,
    d.driver_number,
    t.team_name,
    re.session,
    re.grid_position,
    lt.lap_number,
    lt.position,
    lt.lap_time,
    lt.sector1_time,
    lt.sector2_time,
    lt.sector3_time,
    st.tyre_compound,
    st.tyre_life,
    st.stint_number,
    lt.degradation_rate,
    lt.gap_to_leader,
    gp.air_temp,
    gp.track_temp,
    gp.weather
FROM lap_times lt
JOIN race_entries re ON lt.entry_id = re.entry_id
JOIN stints st ON lt.stint_id = st.stint_id
JOIN grand_prix gp ON re.gp_id = gp.gp_id
JOIN seasons s ON gp.season_id = s.season_id
JOIN circuits c ON gp.circuit_id = c.circuit_id
JOIN drivers d ON re.driver_id = d.driver_id
JOIN teams t ON re.team_id = t.team_id
WHERE lt.deleted = FALSE;

-- View: Stint Performance Summary
CREATE VIEW vw_stint_performance AS
SELECT 
    st.stint_id,
    re.gp_id,
    d.driver_code,
    st.stint_number,
    st.tyre_compound,
    st.fresh_tyre,
    COUNT(lt.lap_id) as total_laps,
    AVG(lt.lap_time) as avg_lap_time,
    MIN(lt.lap_time) as best_lap_time,
    MAX(lt.lap_time) as worst_lap_time,
    AVG(lt.degradation_rate) as avg_degradation_rate,
    MAX(st.tyre_life) as max_tyre_life
FROM stints st
JOIN race_entries re ON st.entry_id = re.entry_id
JOIN drivers d ON re.driver_id = d.driver_id
JOIN lap_times lt ON st.stint_id = lt.stint_id
WHERE lt.deleted = FALSE
GROUP BY st.stint_id, re.gp_id, d.driver_code, st.stint_number, 
         st.tyre_compound, st.fresh_tyre;

-- View: Pit Stop Analysis
CREATE VIEW vw_pitstop_analysis AS
SELECT 
    s.year,
    gp.gp_name,
    d.driver_code,
    t.team_name,
    ps.lap_number as pit_lap,
    ps.pit_duration,
    st_before.tyre_compound as tyre_before,
    st_after.tyre_compound as tyre_after,
    re.session
FROM pit_stops ps
JOIN race_entries re ON ps.entry_id = re.entry_id
JOIN stints st_before ON ps.stint_id = st_before.stint_id
LEFT JOIN stints st_after ON ps.entry_id = st_after.entry_id 
    AND st_after.stint_number = st_before.stint_number + 1
JOIN grand_prix gp ON re.gp_id = gp.gp_id
JOIN seasons s ON gp.season_id = s.season_id
JOIN drivers d ON re.driver_id = d.driver_id
JOIN teams t ON re.team_id = t.team_id;

-- View: Grid vs Final Position Analysis
CREATE VIEW vw_position_changes AS
SELECT 
    s.year,
    gp.gp_name,
    d.driver_code,
    t.team_name,
    re.grid_position,
    (SELECT position 
     FROM lap_times lt2 
     WHERE lt2.entry_id = re.entry_id 
       AND lt2.deleted = FALSE 
     ORDER BY lt2.lap_number DESC 
     LIMIT 1) as final_position,
    (SELECT MAX(positions_gained)
     FROM lap_times lt3
     WHERE lt3.entry_id = re.entry_id) as max_positions_gained
FROM race_entries re
JOIN grand_prix gp ON re.gp_id = gp.gp_id
JOIN seasons s ON gp.season_id = s.season_id
JOIN drivers d ON re.driver_id = d.driver_id
JOIN teams t ON re.team_id = t.team_id
WHERE re.session = 'R';

-- =====================================================================
-- INDEXES FOR RACE STRATEGY SIMULATOR QUERIES
-- =====================================================================

-- Additional composite indexes for common query patterns
CREATE INDEX idx_lap_entry_stint_lap ON lap_times(entry_id, stint_id, lap_number);
CREATE INDEX idx_stint_compound_fresh ON stints(tyre_compound, fresh_tyre);
CREATE INDEX idx_gp_season_round ON grand_prix(season_id, round_number);
CREATE INDEX idx_entry_gp_driver ON race_entries(gp_id, driver_id);

-- =====================================================================
-- SAMPLE QUERIES FOR RACE STRATEGY SIMULATOR
-- =====================================================================

/*
-- Query 1: Get all lap times for a specific driver in a specific race
SELECT * FROM vw_complete_race_data
WHERE year = 2021 
  AND gp_name = 'Abu Dhabi Grand Prix'
  AND driver_code = 'HAM'
  AND session = 'R'
ORDER BY lap_number;

-- Query 2: Compare tyre strategies for top 3 finishers
SELECT driver_code, stint_number, tyre_compound, total_laps, avg_lap_time
FROM vw_stint_performance
WHERE gp_id = (SELECT gp_id FROM grand_prix WHERE gp_name = 'Abu Dhabi Grand Prix' AND season_id = 1)
  AND driver_code IN (
    SELECT driver_code FROM vw_position_changes 
    WHERE gp_name = 'Abu Dhabi Grand Prix' AND final_position <= 3
  )
ORDER BY driver_code, stint_number;

-- Query 3: Analyze pit stop performance by team
SELECT team_name, 
       COUNT(*) as total_pitstops,
       AVG(pit_duration) as avg_pit_duration,
       MIN(pit_duration) as fastest_pit,
       MAX(pit_duration) as slowest_pit
FROM vw_pitstop_analysis
WHERE year = 2021
GROUP BY team_name
ORDER BY avg_pit_duration;

-- Query 4: Tyre degradation analysis
SELECT tyre_compound,
       AVG(avg_degradation_rate) as avg_degradation,
       AVG(avg_lap_time) as avg_lap_time,
       AVG(max_tyre_life) as avg_stint_length
FROM vw_stint_performance sp
JOIN race_entries re ON sp.gp_id = re.gp_id
WHERE re.session = 'R'
GROUP BY tyre_compound;
*/