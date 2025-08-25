@echo off
title Haxnation Story Generator - All-in-One
color 0A

:: Set root project directory
set ROOT=D:\spawn\Haxnation\CodeBytes\storygenrator
cd /d %ROOT%

:: Initial setup (only runs once per start)
echo Installing requirements...
python -m pip install -r requirements.txt

echo Setting up directories...
python src\directory_setup.py

echo.
echo ========================================
echo   🎭 HAXNATION STORY GENERATOR (ALL) 🎭
echo ========================================
echo Ready. Use the menu below.
pause

:menu
cls
echo.
echo ========================================
echo   🎭 HAXNATION STORY GENERATOR (ALL) 🎭
echo ========================================
echo.
echo 1. Generate Single Story
echo 2. Generate Multiple Stories
echo 3. Quick Story (One-Shot)
echo 4. View Statistics  
echo 5. Archive Old Stories
echo 6. Open Output Folder
echo 7. View Logs
echo 8. Exit
echo.
set /p choice="Enter your choice (1-8): "

if "%choice%"=="1" goto generate_one
if "%choice%"=="2" goto generate_multiple
if "%choice%"=="3" goto quick_story
if "%choice%"=="4" goto show_stats
if "%choice%"=="5" goto archive
if "%choice%"=="6" goto open_output
if "%choice%"=="7" goto show_logs
if "%choice%"=="8" goto exit
goto menu

:generate_one
echo.
echo Generating single story...
python src\main.py --single
pause
goto menu

:generate_multiple
echo.
set /p count="How many stories to generate? "
echo Generating %count% stories...
python src\main.py --batch %count%
pause
goto menu

:quick_story
echo.
echo ⚡ Quick Story Generation ⚡
python src\main.py --single --quick

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Story generated successfully!
    explorer "output\stories"
) else (
    echo.
    echo ❌ Error generating story. Check logs for details.
    timeout /t 3 >nul
)
pause
goto menu

:show_stats
echo.
echo Loading statistics...
python src\stats.py
pause
goto menu

:archive
echo.
echo Archiving old stories...
python src\archive.py
pause
goto menu

:open_output
explorer "output\stories"
goto menu

:show_logs
notepad "logs\story_generator.log"
goto menu

:exit
echo.
echo Thanks for using Haxnation Story Generator!
timeout /t 2 >nul
exit
