@echo off
echo ========================================
echo Voice Classification System Installer
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found. Starting installation...
echo.

REM Upgrade pip first
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install using the Windows installation script
echo Running Windows-specific installation...
python install_windows.py

echo.
echo Installation complete!
echo.
echo To run the voice classifier:
echo   python voice_classifier.py
echo.
echo To test your setup:
echo   python test_setup.py
echo.
pause

