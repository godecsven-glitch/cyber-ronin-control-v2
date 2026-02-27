@echo off
cd /d "C:\Users\godec\OneDrive\Documents\cyber-ronin-control"
set PYTHONPATH=.

:: Check if Railway CLI has a DB URL
railway variables get DATABASE_URL >nul 2>&1
if %errorlevel% == 0 (
    echo Using Railway database...
    for /f "tokens=*" %%a in ('railway variables get DATABASE_URL') do set DATABASE_URL=%%a
) else (
    echo Using local SQLite database...
    set DATABASE_URL=sqlite:///./cyber_ronin.db
)

echo Starting server on http://localhost:8080
python -m uvicorn api.main:app --reload --port 8080
