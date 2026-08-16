@echo off
echo ============================================================
echo Indian Stock Trading Bot - Setup Script
echo ============================================================
echo.

echo [1/4] Creating virtual environment...
py -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.10+
    echo Download from: https://python.org
    pause
    exit /b 1
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate

echo [3/4] Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [4/4] Verifying installation...
py -c "import yfinance, pandas, numpy; print('All packages installed successfully!')"

echo.
echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo To run backtests:
echo   py main.py --backtest-india
echo.
echo To run live alerts (during market hours):
echo   py main.py --alerts
echo.
pause
