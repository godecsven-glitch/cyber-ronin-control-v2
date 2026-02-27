@echo off
cd /d "C:\Users\godec\OneDrive\Documents\cyber-ronin-control"
set PYTHONPATH=.
set DATABASE_URL=postgresql://postgres:CyberRonin123!@34.79.25.151/cyber_ronin
echo Running migrations...
python -m alembic upgrade head
echo Starting server...
python -m uvicorn api.main:app --reload --port 8080
pause
