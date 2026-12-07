
@echo off
cd /d "%~dp0"

echo Starting AI Sentiment Analyzer...
echo.

call venv\Scripts\activate.bat

python app.py

pause
