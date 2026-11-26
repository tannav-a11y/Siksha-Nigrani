# Shiksha Nigrani - Local Development & Test Automation Script (PowerShell)
param (
    [string]$Command = "help"
)

$VENV_PYTHON = "d:\Siksha Nigrani\backend\.venv\Scripts\python.exe"
$VENV_ALEMBIC = "d:\Siksha Nigrani\backend\.venv\Scripts\alembic.exe"

switch ($Command.ToLower()) {
    "migrate" {
        Write-Host "Running Alembic migrations..." -ForegroundColor Cyan
        Set-Location "d:\Siksha Nigrani\backend"
        & $VENV_ALEMBIC upgrade head
    }
    "seed" {
        Write-Host "Seeding Patna Pilot baseline data..." -ForegroundColor Cyan
        & $VENV_PYTHON "d:\Siksha Nigrani\backend\app\seed\run_seed.py"
    }
    "test" {
        Write-Host "Executing full automated test suite..." -ForegroundColor Cyan
        & $VENV_PYTHON "d:\Siksha Nigrani\backend\tests\run_all_tests.py"
    }
    "start" {
        Write-Host "Starting Shiksha Nigrani Unified Platform on http://127.0.0.1:8000 ..." -ForegroundColor Green
        Set-Location "d:\Siksha Nigrani\backend"
        & $VENV_PYTHON -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
    }
    default {
        Write-Host "=========================================" -ForegroundColor Cyan
        Write-Host "  Shiksha Nigrani (शिक्षा निगरानी) CLI" -ForegroundColor White
        Write-Host "=========================================" -ForegroundColor Cyan
        Write-Host "Available commands:"
        Write-Host "  .\run.ps1 migrate   - Apply database migrations"
        Write-Host "  .\run.ps1 seed      - Seed 3 Patna pilot schools, roles, budget"
        Write-Host "  .\run.ps1 test      - Run 48 comprehensive automated tests"
        Write-Host "  .\run.ps1 start     - Launch FastAPI + Web client on port 8000"
    }
}
