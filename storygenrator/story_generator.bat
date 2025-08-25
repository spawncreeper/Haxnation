@echo off
title Haxnation Story Generator - Complete Setup
color 0A

:: Set root project directory
set ROOT=D:\spawn\Haxnation\CodeBytes\storygenrator
cd /d "%ROOT%"

echo.
echo ========================================
echo   🎭 HAXNATION STORY GENERATOR SETUP 🎭
echo ========================================
echo.

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

echo ✅ Python found
echo.

:: Install requirements
echo 📦 Installing Python packages...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install requirements
    pause
    exit /b 1
)

echo ✅ Packages installed
echo.

:: Setup directories
echo 📁 Setting up project directories...
python src\directory_setup.py
if errorlevel 1 (
    echo ❌ Failed to setup directories
    pause
    exit /b 1
)

echo ✅ Directories ready
echo.

:: Check for assets
echo 🎨 Checking for required assets...
if not exist "assets\backgrounds\*.png" if not exist "assets\backgrounds\*.jpg" (
    echo ⚠️  No background images found in assets\backgrounds\
    echo Please add PNG or JPG background images before generating stories
    echo.
)

if not exist "assets\logos\*.png" if not exist "assets\logos\*.jpg" (
    echo ⚠️  No logo found in assets\logos\
    echo Please add your Haxnation logo before generating stories
    echo.
)

:: Check CSV source
if not exist "D:\spawn\Haxnation\CodeBytes\bleepingcrawler\bleeping_articles.csv" (
    echo ⚠️  CSV source not found. Please ensure your scraper has generated data.
    echo Expected location: D:\spawn\Haxnation\CodeBytes\bleepingcrawler\bleeping_articles.csv
    echo.
)

echo.
echo ========================================
echo          🎉 SETUP COMPLETE! 🎉
echo ========================================
echo.
echo Ready to generate Instagram stories!
echo.
echo Available options:
echo 1. Generate one story:     python src\main.py --single
echo 2. Generate multiple:      python src\main.py --batch 5
echo 3. Generate all:           python src\main.py --all
echo.

pause

:menu
cls
echo.
echo ========================================
echo     🎭 HAXNATION STORY GENERATOR 🎭
echo ========================================
echo.
echo 1. Generate Single Story
echo 2. Generate Multiple Stories (Batch)
echo 3. Generate All Unprocessed Stories
echo 4. Quick Single Story
echo 5. View Output Folder
echo 6. View Logs
echo 7. Clean/Archive Old Stories
echo 8. Exit
echo.
set /p choice="Enter your choice (1-8): "

if "%choice%"=="1" goto generate_one
if "%choice%"=="2" goto generate_batch
if "%choice%"=="3" goto generate_all
if "%choice%"=="4" goto quick_story
if "%choice%"=="5" goto open_output
if "%choice%"=="6" goto show_logs
if "%choice%"=="7" goto archive
if "%choice%"=="8" goto exit
echo Invalid choice. Please try again.
timeout /t 2 >nul
goto menu

:generate_one
echo.
echo 📱 Generating single story...
python src\main.py --single
echo.
pause
goto menu

:generate_batch
echo.
set /p count="How many stories to generate? "
if "%count%"=="" set count=5
echo 📱 Generating %count% stories...
python src\main.py --batch %count%
echo.
pause
goto menu

:generate_all
echo.
echo 📱 Generating ALL unprocessed stories...
echo This may take a while depending on your data size.
set /p confirm="Continue? (y/N): "
if /i not "%confirm%"=="y" goto menu
python src\main.py --all
echo.
pause
goto menu

:quick_story
echo.
echo ⚡ Quick story generation...
python src\main.py --single --quick
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Story generated successfully!
    explorer "output\stories"
) else (
    echo.
    echo ❌ Error generating story. Check logs for details.
)
timeout /t 3 >nul
goto menu

:open_output
explorer "output\stories"
goto menu

:show_logs
if exist "logs\storygen.log" (
    notepad "logs\storygen.log"
) else (
    echo No log file found yet.
    timeout /t 2 >nul
)
goto menu

:archive
echo.
echo 🗂️ Archiving old stories...
if not exist "src\archive.py" (
    echo Archive script not found. Creating stories archive...
    if not exist "output\archive" mkdir "output\archive"
    move "output\stories\*.png" "output\archive\" 2>nul
    move "output\stories\*.json" "output\archive\" 2>nul
    echo ✅ Stories moved to archive folder.
) else (
    python src\archive.py
)
pause
goto menu

:exit
echo.
echo Thanks for using Haxnation Story Generator! 🎉
echo.
echo Generated stories: output\stories\
echo Thumbnails: output\thumbnails\
echo Logs: logs\
echo.
timeout /t 3 >nul
exit

:error
echo.
echo ❌ An error occurred. Please check:
echo 1. Python is installed and in PATH
echo 2. All required packages are installed
echo 3. CSV source file exists
echo 4. Background images are in assets\backgrounds\
echo 5. Logo is in assets\logos\
echo.
pause
exit /b 1