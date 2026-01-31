# 🏎️ F1 Race Strategy AI Pro v3.0

An advanced Formula 1 race strategy simulator with AI-powered pit stop optimization, championship prediction, and real-time race simulation.

![Streamlit](https://img.shields.io/badge/Streamlit-1.53-FF4B4B?style=flat&logo=streamlit)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🚀 Quick Start

### Option 1: Docker (Recommended)

The easiest way to run the application with all dependencies pre-configured.

#### Using Docker Compose:
```bash
git clone https://github.com/yourusername/f1-strategy-ai.git
cd f1-strategy-ai
docker-compose up
```

Then open your browser to: **http://localhost:8501**

#### Using Docker directly:
```bash
docker build -t f1-strategy-ai .
docker run -p 8501:8501 f1-strategy-ai
```

### Option 2: Local Installation

#### Prerequisites:
- Python 3.12+
- pip (Python package manager)

#### Installation Steps:

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/f1-strategy-ai.git
cd f1-strategy-ai
```

2. **Create a virtual environment (optional but recommended):**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the Streamlit application:**
```bash
streamlit run mvp/app_enhanced_v3.py
```

The application will automatically open in your browser at **http://localhost:8501**

## 📋 Requirements

See [requirements.txt](requirements.txt) for the complete list. Key dependencies:

- **streamlit** - Web application framework
- **pandas** - Data manipulation
- **plotly** - Interactive visualizations
- **fastf1** - F1 telemetry and data
- **scikit-learn** - Machine learning models
- **numpy** - Numerical computing

## 🎯 Features

### Core Capabilities

- **🏁 Race Simulation** - Simulate complete F1 races with realistic physics
- **⛽ Pit Strategy Optimization** - Find optimal pit stop strategies
- **📊 Strategy Analysis** - Detailed explanation of pit stop decisions
- **🏎️ Driver Performance** - Real F1 driver statistics and metadata
- **🗺️ Track Visualizations** - Beautiful track maps from FastF1
- **🏆 Championship Predictions** - Predict 2026 season outcomes
- **🎮 Interactive UI** - User-friendly Streamlit interface

### Available Modules

- `app_enhanced_v3.py` - Main Streamlit application
- `race_simulator_enhanced.py` - Advanced race simulation engine
- `strategy_optimizer_advanced.py` - AI pit strategy optimizer
- `track_visualizer.py` - Circuit visualization
- `driver_metadata.py` - Driver performance data
- `championship_tracker.py` - Season standings and predictions
- `season_2026_predictor.py` - 2026 season predictions
- `race_results_manager.py` - Historical race data management
- `strategy_explainer.py` - Human-readable strategy explanations

## 📊 Dataset

The application uses F1 historical data for:
- Driver performance baselines
- Track characteristics
- Historical race results
- Weather impact modeling

Data is fetched from:
- **FastF1** - Live F1 telemetry and session data
- **Local CSV** - Historical race data (features_dataset_with_targets.csv)

## 🤖 How It Works

### Race Simulation Flow

1. **Input Stage**
   - Select driver, circuit, and grid position
   - Input custom pit strategy or let AI optimize

2. **Simulation Stage**
   - Non-linear tire degradation modeling
   - Traffic and fuel load effects
   - DRS zone advantages
   - Weather impact calculation

3. **Analysis Stage**
   - Generate detailed performance metrics
   - Compare with historical data
   - Explain strategic decisions
   - Suggest alternatives

### Tire Physics Model

The simulator uses realistic tire degradation curves:
- **Soft**: Fastest pace, shortest lifespan (~8 peak laps)
- **Medium**: Balanced performance (~12 peak laps)
- **Hard**: Durable, lower pace (~15 peak laps)
- **Intermediate/Wet**: Weather-dependent performance

## 🔧 Configuration

### Streamlit Settings

Create a `.streamlit/config.toml` file to customize:

```toml
[server]
headless = true
port = 8501
address = 0.0.0.0

[theme]
primaryColor = "#667eea"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
```

### Environment Variables

```bash
# Optional: Cache directory
export CACHE_DIR="f1_cache"

# Optional: Streamlit settings
export STREAMLIT_SERVER_HEADLESS=true
```

## 📈 Usage Examples

### Example 1: Find Optimal Strategy
```bash
streamlit run mvp/app_enhanced_v3.py
# Navigate to "Strategy Optimizer" tab
# Select: HAM, Abu Dhabi, Grid Position 5
# Click "Find Optimal Strategy"
```

### Example 2: Analyze Driver Performance
```bash
# All driver stats are available in the app
# Compare performance across different circuits
# Review 2025 grid statistics
```

### Example 3: Predict 2026 Season
```bash
# Use Season Predictor tab
# Create predictions for each race
# Track accuracy as season progresses
```

## 🐛 Troubleshooting

### Port Already in Use
If port 8501 is busy:
```bash
streamlit run mvp/app_enhanced_v3.py --server.port 8502
```

### Cache Issues
Clear Streamlit and FastF1 cache:
```bash
rm -rf ~/.streamlit
rm -rf f1_cache
rm -rf fastf1_cache
```

### Module Not Found Error
Ensure you're in the correct directory:
```bash
cd /path/to/f1-strategy-ai
pip install -r requirements.txt
streamlit run mvp/app_enhanced_v3.py
```

### Docker Issues

**Container won't start:**
```bash
# Check logs
docker logs f1-strategy-ai

# Rebuild without cache
docker build --no-cache -t f1-strategy-ai .
```

**Permission denied:**
```bash
chmod +x Dockerfile
docker-compose up --build
```

## 📖 Documentation

### Module Documentation

Each module contains detailed docstrings. View in Python:
```python
from mvp.app_enhanced_v3 import *
help(EnhancedRaceSimulator)
```

### Strategy Optimizer

The HybridOptimizer uses intelligent heuristics combined with simulation:
- Evaluates 100+ pit stop combinations
- Ranks by predicted race time
- Provides robustness analysis for top strategies

### Dataset Structure

The features_dataset_with_targets.csv contains:
- Driver performance metrics (2021-2025)
- Circuit-specific data
- Weather conditions
- Race outcomes

## 🎓 Learning Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [FastF1 Documentation](https://theoehrly.github.io/FastF1/)
- [F1 Technical Regulations 2026](https://www.formula1.com/en/latest/article.f1-2026-technical-regulations-explained.html)

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This simulator is for educational and entertainment purposes. Predictions are based on historical data and may not reflect actual race outcomes. Real Formula 1 racing involves many unpredictable variables.

## 🏁 Support

- **Issues**: Open an issue on GitHub
- **Questions**: Start a discussion
- **Suggestions**: Submit a feature request

---

**Happy simulating! 🏎️⚡**

*Last Updated: January 31, 2026*
