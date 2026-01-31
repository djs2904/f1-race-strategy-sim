# Quick Start Guide - F1 Strategy AI Pro v3.0

## 🚀 Fastest Way to Get Started

### Using Docker (30 seconds)
```bash
docker-compose up
```
Open browser to: **http://localhost:8501**

### Using Python (2 minutes)
```bash
git clone https://github.com/yourusername/f1-strategy-ai.git
cd f1-strategy-ai
pip install -r requirements.txt
streamlit run mvp/app_enhanced_v3.py
```

## 📊 First Steps in the App

### 1️⃣ Try the Strategy Optimizer
- **Tab:** "Strategy Optimizer"
- **Driver:** Select any (e.g., "Max Verstappen")
- **Circuit:** Choose from 2025 calendar
- **Grid Position:** 1-20
- **Click:** "Find Optimal Strategy"

### 2️⃣ Simulate a Custom Race
- **Tab:** "Race Simulator"
- **Input:** Your pit strategy manually
- **View:** Lap-by-lap simulation results

### 3️⃣ Check Driver Stats
- **Tab:** "Driver Performance"
- **View:** 2025 grid statistics
- **Compare:** Driver vs driver performance

### 4️⃣ Make 2026 Predictions
- **Tab:** "Season Predictor"
- **Create:** Predictions for future races
- **Track:** Accuracy when results are available

## 🐛 Troubleshooting

**"Port 8501 already in use?"**
```bash
streamlit run mvp/app_enhanced_v3.py --server.port 8502
```

**"Module not found?"**
```bash
pip install -r requirements.txt
```

**"Docker won't start?"**
```bash
docker-compose down
docker-compose up --build
```

## 📈 Example Workflows

### Workflow 1: Find Best Strategy
1. Strategy Optimizer tab
2. Select driver/circuit
3. Click "Find Optimal Strategy"
4. Compare different pit strategies
5. View predicted race time

### Workflow 2: Compare Drivers
1. Driver Performance tab
2. Select two drivers
3. View side-by-side comparison
4. Check strengths/weaknesses

### Workflow 3: Learn Strategy
1. Race Simulator tab
2. Input custom strategy
3. View explanation in "Strategy Explainer"
4. Understand tire degradation effects

## 💡 Pro Tips

- **Cache Data:** FastF1 caches data for faster loads
- **Try Extremes:** Test aggressive vs conservative strategies
- **Check Weather:** Strategy changes with wet weather
- **Use Comparisons:** See how your strategy compares to AI

## 📚 Full Documentation

See [README.md](README.md) for comprehensive documentation.

---

**Ready to optimize? Launch the app now!** 🏎️⚡
