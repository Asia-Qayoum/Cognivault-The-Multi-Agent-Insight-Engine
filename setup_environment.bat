@echo off
echo Setting up Multi-Agent AI Knowledge Companion Environment
echo.

echo Checking Python version...
python --version
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10 or higher.
    pause
    exit /b 1
)

echo.
echo Creating .env file if it doesn't exist...
if not exist .env (
    copy .env.example .env 2>nul
    if errorlevel 1 (
        echo WARNING: .env.example not found. Please create .env manually.
    ) else (
        echo .env file created from .env.example
        echo IMPORTANT: Please edit .env and add your API keys!
    )
) else (
    echo .env file already exists.
)

echo.
echo Installing/updating dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Creating necessary directories...
if not exist uploads mkdir uploads
if not exist vector_db mkdir vector_db
if not exist database mkdir database
if not exist database\memories mkdir database\memories

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file and add your OPENAI_API_KEY and JINA_API_KEY
echo 2. Run backend: python main.py
echo 3. Run frontend: streamlit run frontend/streamlit_app.py
echo.
pause

