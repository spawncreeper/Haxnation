@echo off
title Story Generator Statistics
color 0E

set ROOT=D:\spawn\Haxnation\CodeBytes\storygenrator
cd /d %ROOT%

echo.
echo ========================================
echo   📊 STORY GENERATOR STATISTICS 📊
echo ========================================
echo.

:: Run the detailed stats script
python src/stats.py --detailed

echo.
echo ========================================
echo   📂 TRACKING FILE SUMMARY (Last 10) 
echo ========================================
echo.

:: Run inline Python for processed_records.csv
python - <<PY
import os, pandas as pd
track = r"%ROOT%\data\tracking\processed_records.csv".replace("%ROOT%", r"%ROOT%")
track = track.replace("%ROOT%", r"D:\spawn\Haxnation\CodeBytes\storygenrator")

if not os.path.exists(track):
    print("⚠️  No processed_records.csv found.")
else:
    try:
        df = pd.read_csv(track)
        print(df.tail(10).to_string(index=False))
        print("\nTotal stories in record:", len(df))
    except Exception as e:
        print("⚠️ Error reading processed_records.csv:", e)
PY

echo.
echo Press any key to open output folder...
pause > nul
explorer "output\stories"
