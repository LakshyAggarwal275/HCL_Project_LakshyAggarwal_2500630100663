@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ============================================================================
echo  LOAN INTELLIGENCE - Project No. 6 Setup Script (Windows 11)
echo  Submitted by Lakshy Aggarwal (2500320100663, CSE-22)
echo ============================================================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3 is not installed or not on PATH. Please install Python 3.10+ first.
    pause
    exit /b 1
)

python --version

if not exist ".venv\Scripts\python.exe" (
    echo [1/5] Creating virtual environment in .venv ...
    python -m venv .venv
)

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
    set "PY_CMD=.venv\Scripts\python.exe"
) else (
    set "PY_CMD=python"
)

echo [2/5] Installing Python dependencies via python -m pip ...
%PY_CMD% -m pip install --upgrade pip
%PY_CMD% -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Dependency installation failed.
    pause
    exit /b 1
)

echo [3/5] Executing complete ETL, SQL, BI, Chart, and PDF Pipeline ...
%PY_CMD% -m src.run_pipeline
if errorlevel 1 (
    echo [ERROR] Pipeline execution failed.
    pause
    exit /b 1
)

echo [4/5] Running automated Pytest verification suite ...
%PY_CMD% -m pytest tests/ -v
if errorlevel 1 (
    echo [WARNING] Some tests reported issues. Check reports\test_results.csv.
)

echo.
echo [5/5] Setup completed! Run run_project.bat to launch LOAN INTELLIGENCE.
pause
endlocal
