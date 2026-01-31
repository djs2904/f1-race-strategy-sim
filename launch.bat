@echo off
REM F1 Strategy AI Pro - Launch Script for Windows
REM This script demonstrates different ways to run the application

echo.
echo ========================================
echo    ^(^) F1 STRATEGY AI PRO - LAUNCHER
echo ========================================
echo.
echo Choose your preferred method:
echo.
echo 1) Docker Compose (Recommended^)
echo    docker-compose up
echo.
echo 2) Docker Standalone
echo    docker build -t f1-strategy-ai .
echo    docker run -p 8501:8501 f1-strategy-ai
echo.
echo 3) Python Direct
echo    pip install -r requirements.txt
echo    streamlit run mvp/app_enhanced_v3.py
echo.
echo 4) Streamlit Cloud
echo    Push to GitHub and deploy to https://share.streamlit.io
echo.
echo ========================================
echo The app will open at: http://localhost:8501
echo ========================================
echo.

REM Check for docker-compose
where docker-compose >nul 2>nul
if %errorlevel% == 0 (
    set /p choice="Docker Compose found. Start with it? (y/n): "
    if /i "%choice%"=="y" (
        docker-compose up
        goto :eof
    )
)

REM Check for python
where python >nul 2>nul
if %errorlevel% == 0 (
    set /p choice="Python found. Install and run directly? (y/n): "
    if /i "%choice%"=="y" (
        pip install -r requirements.txt
        streamlit run mvp/app_enhanced_v3.py
        goto :eof
    )
)

echo Please install Docker or Python 3.12+ to run this application.
echo See README.md for more information.
pause
