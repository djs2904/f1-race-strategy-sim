#!/bin/bash
# F1 Strategy AI Pro - Launch Script
# This script demonstrates different ways to run the application

echo "🏎️  F1 STRATEGY AI PRO - LAUNCHER"
echo "=================================="
echo ""
echo "Choose your preferred method:"
echo ""
echo "1) 🐳 Docker Compose (Recommended)"
echo "   docker-compose up"
echo ""
echo "2) 🐳 Docker Standalone"
echo "   docker build -t f1-strategy-ai ."
echo "   docker run -p 8501:8501 f1-strategy-ai"
echo ""
echo "3) 🐍 Python Direct"
echo "   pip install -r requirements.txt"
echo "   streamlit run mvp/app_enhanced_v3.py"
echo ""
echo "4) ☁️  Streamlit Cloud"
echo "   Push to GitHub and deploy to https://share.streamlit.io"
echo ""
echo "=================================="
echo "The app will open at: http://localhost:8501"
echo "=================================="
echo ""

# Auto-detect which method to use
if command -v docker-compose &> /dev/null; then
    read -p "Docker Compose found. Start with it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker-compose up
        exit 0
    fi
fi

if command -v python3 &> /dev/null; then
    read -p "Python found. Install and run directly? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        pip install -r requirements.txt
        streamlit run mvp/app_enhanced_v3.py
        exit 0
    fi
fi

echo "Please install Docker or Python 3.12+ to run this application."
echo "See README.md for more information."
