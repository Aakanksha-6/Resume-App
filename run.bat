@echo off
echo ======================================
echo   Resume Analyzer - PWA Edition
echo ======================================
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv\Scripts\activate" (
    echo  Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate

REM Upgrade pip
python -m pip install --upgrade pip >nul 2>&1

REM Install dependencies
echo  Installing dependencies...
pip install -r requirements.txt >nul 2>&1
echo  Dependencies installed!
echo.

REM Run PWA setup (patches Streamlit for PWA support)
echo  Setting up PWA...
python pwa_setup.py
echo.

REM Run Streamlit app
echo  Starting Resume Analyzer...
echo  The app will open in your browser.
echo  You can install it as a PWA from the browser menu!
echo.
streamlit run resume_analyzer_ui.py --server.port 8501

pause