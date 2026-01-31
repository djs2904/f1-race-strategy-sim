# 🚀 Quick Start Guide - F1 Strategy AI Pro v1.0

## Setup (5 minutes)

### 1. Navigate to Project

```bash
cd /Users/devshah/Downloads/f1
```

### 2. Activate Virtual Environment

```bash
source race/bin/activate
```

### 3. Install Dependencies (if not already installed)

```bash
pip install streamlit pandas numpy plotly fastf1 fastf1[cache]
```

### 4. Launch the App

```bash
streamlit run mvp/app_enhanced_v3.py
```

### 5. Open in Browser

The app will automatically open at `http://localhost:8501`

---

## User Guide

### Historical Data Analysis Mode

#### Step 1: Select a Race

- **Season**: Choose year (2021-2025 based on your data)
- **Driver**: Pick a driver (HAM, VER, LEC, etc.)
- **Circuit**: Select the grand prix

#### Step 2: Define Your Strategy

- **Starting Tire**: Soft (fast but short life), Medium (balanced), or Hard (durable)
- **Pit Stops**: Choose 1-3 stops
- **Pit Strategy**: For each stop, select which lap and which tire to switch to

#### Step 3: Run Simulation

Click **"🚀 RUN SIMULATION"** button

#### Step 4: Review Results

You'll see:

**📊 Comparison Results**

- Your race time vs AI race time
- Winner indicator (🎉 YOU WIN! / 🤖 AI WINS / 🤝 DEAD HEAT!)
- Detailed comparison metrics

**📈 Driver Performance Analysis** (NEW!)

- Driver name and team
- Qualifying delta (vs average)
- Race pace delta (vs average)
- Driver strengths
- Season statistics (if available)

**🧠 AI Strategy Explanation** (NEW!)

- Why the AI chose this strategy
- Stint-by-stint analysis
- Strategic reasoning for each pit stop
- Risk assessment
- Advantages of the strategy

**📊 Championship Contention** (Only in 2026 mode)

- Is this driver a title contender?
- Win probability percentage
- Best/Average/Worst case scenarios
- Final championship points for each scenario

**📊 Visual Analysis**

- 4-panel chart showing:
  - Race time evolution
  - Tire grip level
  - Individual lap times
  - Tire age progression

**📋 Strategy Comparison**

- Side-by-side comparison of your vs AI strategy
- Shows exact pit stop laps and tires

**🏁 Actual Results** (If historical data available)

- How your simulation compared to actual race
- Accuracy percentages

---

### 2026 Season Predictions Mode

#### Step 1: Select 2026 Race & Driver

- **Race**: Pick from 24-race 2026 calendar
- **Driver**: Choose from predicted 2026 grid
- Team auto-displays

#### Step 2: Define Your Prediction

- Set starting tire
- Add 1-3 pit stops with compounds
- View track map for circuit visualization

#### Step 3: Simulate

Click **"🔮 SIMULATE 2026"**

#### Step 4: Analyze Results

Same as historical mode, PLUS:

**🏆 Championship Contention** (NEW!)

- Whether this driver is a championship contender
- Win probability vs other drivers
- Championship scenarios
- How many races they can afford to lose

#### Step 5: Save Prediction (Optional)

- Enter your prediction details
- System saves for future comparison
- When 2026 actually happens, you can check accuracy!

---

## 🎮 Tips & Tricks

### Strategy Tips

1. **Undercut Windows**: Pit at ~25%, ~55%, or ~85% race progress for strategic advantage
2. **Tire Life**:
   - Soft: 8-15 laps at peak
   - Medium: 12-20 laps at peak
   - Hard: 15-25+ laps at peak
3. **One-Stop Races**: Medium → Hard is classic on most circuits
4. **Two-Stop Races**: Soft → Hard → Medium for aggressive pace

### Common Strategies

```
Conservative:   Hard start → Hard finish (no stops) or Medium → Hard
Balanced:       Medium → Hard (1 stop)
Aggressive:     Soft → Medium → Hard (2 stops)
Very Aggressive: Soft → Soft → Hard (2 stops, faster initial pace)
```

### Driver Selection

- **Faster Drivers**: Check their "Strengths" - use qualifying specialists on street circuits
- **Slower Drivers**: Conservative strategies often work better
- **Team Mates**: Compare their strategies for performance delta insights

---

## 🐛 Troubleshooting

### Issue: "Data unavailable" error

**Solution**: Ensure `features_dataset_with_targets.csv` is in the correct location:

- Try: `mvp/features_dataset_with_targets.csv`
- Or: `features_dataset_with_targets.csv` (root)

### Issue: App crashes after clicking "RUN SIMULATION"

**Solution**:

1. Check console for error message
2. Ensure all drivers in dropdown exist in dataset
3. Clear cache: `rm -rf f1_cache/`
4. Restart app

### Issue: Track map shows "Data unavailable"

**Solution**:

- This is normal if FastF1 hasn't cached data yet
- App will work without track map
- First load of a circuit takes 30 seconds to fetch

### Issue: "No module named 'driver_metadata'"

**Solution**:

```bash
cd /Users/devshah/Downloads/f1
# Check files exist:
ls -la mvp/driver_metadata.py
ls -la mvp/strategy_explainer.py
ls -la mvp/championship_tracker.py
```

---

## 📊 Understanding the Results

### Race Time

- Measured in seconds
- Includes: lap times + pit stop time losses
- Lower is better

### Grip Level

- 0-100% representation
- Shows tire degradation over race
- Fresh tires = high grip, worn = low grip

### Lap Times

- Individual lap duration
- Varies based on: tire age, fuel load, traffic
- Look for "cliff" where tires degrade suddenly

### Tire Age

- How many laps on current tires
- Resets at 0 after pit stop
- Correlates with grip level

---

## 🎯 Advanced Features

### Driver Comparison

Check "Advanced Options" → Compare two drivers side-by-side

- Qualifying pace delta
- Race pace delta
- Season statistics comparison

### AI Strategy Counts

Adjust "AI strategies" slider (50-500)

- More strategies = better optimization but slower
- 200 is recommended balance

### Show/Hide Features

- Toggle track map
- Compare with actual results
- Customize advanced options

---

## 📈 Data Insights

### What "Quali Delta" Means

Example: VER has -0.150s quali delta

- This means VER qualifies **0.15 seconds FASTER** than average
- Used in qualifying simulations
- Critical for street circuits (Monaco, Singapore)

### What "Race Pace" Means

Example: LEC has +0.050s race pace

- This means LEC's race pace is **0.05 seconds SLOWER** than average
- Compounds over a full race (57 laps = +2.85s total)
- Different from qualifying (tire warm-up, fuel loads, etc.)

### Championship Win Probability

- 🏆 >70%: Practically champion
- 🔥 40-70%: Strong contender, can still lose
- 💪 20-40%: Mathematical chance, needs help
- 📊 <20%: Very unlikely but possible
- ❌ <1%: Eliminated

---

## 🔄 Workflow Example

**Scenario**: Simulate Lewis Hamilton at Abu Dhabi 2021

### Setup

1. Mode: Historical Data Analysis
2. Season: 2021
3. Driver: HAM
4. Circuit: Abu Dhabi Grand Prix

### Strategy

1. Starting Tire: **Medium** (defensive, matches real strategy)
2. Pit Stops: **1**
3. Stop 1 Lap: **25**
4. Stop 1 Tire: **Hard**

### Result Analysis

- Check if simulation matches historical 5280.5s race time
- Read driver metadata showing Hamilton's strengths
- Review AI's strategy explanation
- See why AI chose different stop timing

### Iterate

- Try different pit laps (20, 22, 25, 28, 30)
- Try different tires (Soft start, Hard start, etc.)
- Compare all to AI recommendations

---

## 📱 System Requirements

- **Python**: 3.9+
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 2GB (for FastF1 cache)
- **Browser**: Chrome, Firefox, Safari (modern version)

---

## ⚡ Performance Tips

### Speed Up Load Times

1. Data loads once at startup (caching enabled)
2. Subsequent simulations are faster
3. First track map load is slowest (FastF1 cache)
4. Subsequent tracks load from cache

### Faster Simulations

- Use fewer AI strategies (50-100 vs 500)
- Disable track map
- Disable actual results comparison

### Free Up Memory

- Close other browser tabs
- Restart app if it gets slow
- Clear cache: `rm -rf f1_cache/`

---

## 📞 Getting Help

### Error in Terminal?

1. Read the error message
2. Check file paths are correct
3. Ensure Python version 3.9+
4. Verify all imports work: `python3 -c "import streamlit; import fastf1"`

### App Stuck?

- Press Ctrl+C to stop
- Check "Rerun always" option is unchecked
- Clear Streamlit cache: `streamlit cache clear`

### Still Stuck?

- Delete cache: `rm -rf ~/.streamlit/ f1_cache/`
- Restart: `streamlit run mvp/app_enhanced_v3.py --logger.level=debug`

---

## ✅ Checklist for First Run

- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip list | grep streamlit`)
- [ ] In correct directory (`pwd` shows `/f1`)
- [ ] Data file exists (`ls mvp/features_dataset_with_targets.csv`)
- [ ] All modules created (`ls mvp/*.py`)
- [ ] No syntax errors (`python3 -m py_compile mvp/*.py`)
- [ ] App launches without error (`streamlit run mvp/app_enhanced_v3.py`)
- [ ] Can select race, driver, circuit
- [ ] Simulation runs without crashing

---

**Version**: 1.0  
**Last Updated**: January 29, 2026  
**Status**: ✅ Ready for Production
