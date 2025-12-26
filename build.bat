@echo off
echo ====================================
echo Game Translator - Build Script
echo ====================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.10+
    pause
    exit /b 1
)

echo [1/5] Checking Python installation...
python --version

REM Проверка виртуального окружения
if not exist "venv\" (
    echo.
    echo [2/5] Creating virtual environment...
    python -m venv venv
) else (
    echo.
    echo [2/5] Virtual environment already exists
)

REM Активация venv
echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat

REM Установка зависимостей
echo.
echo [4/5] Installing dependencies (this may take 5-10 minutes)...
pip install -r requirements.txt

REM Очистка старых сборок
if exist "dist\" (
    echo.
    echo Cleaning old builds...
    rmdir /s /q dist
)
if exist "build\" (
    rmdir /s /q build
)

REM Сборка с PyInstaller
echo.
echo [5/5] Building executable with PyInstaller...
echo This may take several minutes...
pyinstaller game_translator.spec --clean

REM Проверка результата
if exist "dist\GameTranslator\GameTranslator.exe" (
    echo.
    echo ====================================
    echo BUILD SUCCESSFUL!
    echo ====================================
    echo.
    echo Executable created: dist\GameTranslator\GameTranslator.exe
    echo Folder size:
    dir /s "dist\GameTranslator" | find "File(s)"
    echo.
    echo You can now copy the entire "dist\GameTranslator" folder to any Windows PC
    echo and run GameTranslator.exe (no Python installation needed!)
    echo.
) else (
    echo.
    echo ====================================
    echo BUILD FAILED!
    echo ====================================
    echo Please check the errors above.
)

echo.
pause
