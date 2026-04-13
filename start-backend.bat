@echo off
echo ============================================
echo   AI SEO Platform - Starting Backend
echo ============================================

cd /d "%~dp0backend"

IF NOT EXIST "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo Starting FastAPI server at http://localhost:8000
echo Swagger docs: http://localhost:8000/docs
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
