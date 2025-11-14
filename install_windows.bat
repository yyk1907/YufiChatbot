@echo off
REM Yufi Chatbot - Windows Installation Script
REM This script helps automate the installation process on Windows

echo ========================================
echo Yufi Chatbot - Windows Installation
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.10 from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python is installed
python --version
echo.

REM Check Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Detected Python version: %PYTHON_VERSION%
echo.

REM Upgrade pip
echo ========================================
echo Step 1: Upgrading pip...
echo ========================================
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo [WARNING] Failed to upgrade pip, continuing anyway...
)
echo.

REM Install PyTorch CPU version first
echo ========================================
echo Step 2: Installing PyTorch CPU version...
echo ========================================
echo This may take a few minutes...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install PyTorch!
    echo Please check your internet connection and try again.
    pause
    exit /b 1
)
echo [OK] PyTorch installed successfully
echo.

REM Install other dependencies
echo ========================================
echo Step 3: Installing other dependencies...
echo ========================================
pip install chromadb sentence-transformers google-generativeai PyPDF2 python-docx
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies!
    pause
    exit /b 1
)
echo [OK] All dependencies installed
echo.

REM Verify installations
echo ========================================
echo Step 4: Verifying installations...
echo ========================================

python -c "import torch; print('PyTorch version:', torch.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] PyTorch import failed!
    echo.
    echo This usually means you need to install Visual C++ Redistributables.
    echo Please see TROUBLESHOOTING.md for detailed instructions.
    echo.
    echo Download Visual C++ Redistributables from:
    echo https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist
    pause
    exit /b 1
)

python -c "from sentence_transformers import SentenceTransformer; print('sentence-transformers: OK')" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] sentence-transformers import failed!
    echo Please see TROUBLESHOOTING.md for help.
    pause
    exit /b 1
)

python -c "import chromadb; print('chromadb: OK')" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] chromadb import failed!
    pause
    exit /b 1
)

python -c "import google.generativeai; print('google-generativeai: OK')" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] google-generativeai import failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Configure your Gemini API key in apiv4.py
echo 2. Run: python apiv4.py
echo 3. Open http://127.0.0.1:8000 in your browser
echo.
echo If you encounter any errors, please check TROUBLESHOOTING.md
echo.
pause
