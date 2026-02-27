@echo off
REM Legal RAG Chatbot - Startup Script for Windows
REM This script sets up and runs the Flask API and Streamlit app

setlocal enabledelayedexpansion

cls
echo.
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║          Legal RAG Chatbot - Local Development Setup              ║
echo ╚════════════════════════════════════════════════════════════════════╝
echo.

REM Check if .env file exists
if not exist .env (
    echo ⚠️  .env file not found!
    echo.
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo ⚠️  IMPORTANT: Edit .env and add your GROQ_API_KEY
    echo    Then run this script again.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist .venv (
    echo ℹ  Creating Python virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo ✗ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✓ Virtual environment created
)

REM Activate virtual environment
echo ℹ  Activating virtual environment...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ✗ Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

REM Install dependencies
echo.
echo ℹ  Checking and installing dependencies...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Warning: Some packages may not have installed correctly
)
echo ✓ Dependencies installed

REM Check if data directories exist
if not exist data\pdf mkdir data\pdf
if not exist data\text_files mkdir data\text_files
if not exist data\vector_store mkdir data\vector_store
echo ✓ Data directories ready

REM Display menu
:menu
cls
echo.
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║                     Legal RAG Chatbot - Menu                       ║
echo ╚════════════════════════════════════════════════════════════════════╝
echo.
echo   1. Run Flask API (Port 5000)
echo   2. Run Streamlit Web App (Port 8501)
echo   3. Run Both (Flask API + Streamlit)
echo   4. Run Tests
echo   5. Show API Documentation
echo   6. Exit
echo.
set /p choice="Select an option (1-6): "

if "%choice%"=="1" goto flask
if "%choice%"=="2" goto streamlit
if "%choice%"=="3" goto both
if "%choice%"=="4" goto tests
if "%choice%"=="5" goto docs
if "%choice%"=="6" goto end

echo ✗ Invalid option
timeout /t 2 >nul
goto menu

:flask
cls
echo ℹ  Starting Flask API...
echo.
echo 🚀 Flask API running at: http://localhost:5000
echo    Health Check: http://localhost:5000/health
echo    API Docs: See DEPLOYMENT_GUIDE.md
echo.
echo Press Ctrl+C to stop the server
echo.
python app.py
goto menu

:streamlit
cls
echo ℹ  Starting Streamlit app...
echo.
echo 🚀 Streamlit running at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.
streamlit run streamlit_app.py --logger.level=error
goto menu

:both
cls
echo ℹ  Starting Flask API and Streamlit...
echo.
echo 📌 NOTE: This will open two terminal windows
echo.
echo Starting Flask API in new window...
start cmd /k "cd %CD% && call .venv\Scripts\activate.bat && python app.py"

timeout /t 3 >nul

echo Starting Streamlit in new window...
start cmd /k "cd %CD% && call .venv\Scripts\activate.bat && streamlit run streamlit_app.py"

echo.
echo ✓ Both services started!
echo.
echo Flask API: http://localhost:5000
echo Streamlit: http://localhost:8501
echo.
echo Press Enter to return to menu...
pause >nul
goto menu

:tests
cls
echo ℹ  Running API Tests...
echo.
echo Make sure Flask API is running on port 5000!
echo.
timeout /t 3 >nul
python test_api.py
echo.
echo Press Enter to return to menu...
pause >nul
goto menu

:docs
cls
echo.
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║                      API Documentation                            ║
echo ╚════════════════════════════════════════════════════════════════════╝
echo.
echo Flask API Endpoints:
echo ────────────────────────────────────────────────────────────────────
echo.
echo 1. Health Check
echo    GET /health
echo    Returns: Status of the API
echo.
echo 2. Query Legal Documents
echo    POST /api/query
echo    Body: { "question": "Your legal question", "top_k": 5 }
echo    Returns: Legal answer with sources
echo.
echo 3. Chat (with sources)
echo    POST /api/chat
echo    Body: { "message": "Your message", "include_sources": true }
echo    Returns: Answer with source documents
echo.
echo 4. Retrieve Documents Only
echo    POST /api/retrieve
echo    Body: { "query": "search term", "top_k": 5 }
echo    Returns: Relevant documents without LLM generation
echo.
echo 5. Document Information
echo    GET /api/documents
echo    Returns: Number of indexed documents
echo.
echo 6. Status
echo    GET /api/status
echo    Returns: Chatbot status and configuration
echo.
echo ────────────────────────────────────────────────────────────────────
echo.
echo For detailed documentation, see: DEPLOYMENT_GUIDE.md
echo.
echo Press Enter to return to menu...
pause >nul
goto menu

:end
echo.
echo ✓ Thank you for using Legal RAG Chatbot!
echo.
pause
exit /b 0
