@echo off
setlocal
cd /d "%~dp0"

echo ============================================================================
echo  LOAN INTELLIGENCE - Launching Credit Risk & Portfolio Analytics Dashboard
echo ============================================================================
echo.

if exist ".venv\Scripts\python.exe" (
    call ".venv\Scripts\activate.bat"
    set "PY_CMD=.venv\Scripts\python.exe"
) else (
    set "PY_CMD=python"
)

if not exist "app\streamlit_app.py" (
    echo [ERROR] app\streamlit_app.py not found in project root.
    pause
    exit /b 1
)

if not exist "data\processed\loans_analytics_ready.csv" (
    echo [INFO] Processed dataset missing. Running pipeline first...
    %PY_CMD% -m src.run_pipeline
)

if not exist "database\loan_analytics.db" (
    echo [INFO] SQLite database missing. Rebuilding warehouse...
    %PY_CMD% -m src.database
)

echo Starting Streamlit server at http://127.0.0.1:8501 ...
start "" "http://localhost:8501"
%PY_CMD% -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.port 8501
endlocal
