@echo off
title FinSight-AI (Network Mode)

cd /d "%~dp0"

REM Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  [!] Error: Python is not installed or not in PATH!
    echo.
    echo      Please download and install Python from:
    echo      https://www.python.org/downloads/
    echo.
    echo      * IMPORTANT: Check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

python launcher.py --network

if %errorlevel% neq 0 (
    echo.
    echo  [!] Application exited with an error. Please check the logs above.
    pause
)
