@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    py -3 -m venv .venv
    if errorlevel 1 goto fail
)
.venv\Scripts\python.exe -c "import streamlit, pandas, numpy" >nul 2>&1
if errorlevel 1 (
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    if errorlevel 1 goto fail
)
echo Open http://localhost:8501 in your browser.
.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501
if errorlevel 1 goto fail
exit /b 0
:fail
echo Installation or startup failed. Check Python, Internet and README.md.
pause
exit /b 1
