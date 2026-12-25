@echo off
rem Builds GearShift_LG7_Presentation.pptx (30 editable PowerPoint slides) and opens it.
cd /d "%~dp0"
title GearShift LG-7 - Build PowerPoint Slides

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python is not installed.
  echo Install Python 3.10 or newer from https://www.python.org/downloads/
  echo During setup, tick "Add python.exe to PATH".
  pause
  exit /b 1
)

echo Checking required packages (python-pptx, matplotlib, numpy)...
%PY% -c "import pptx, matplotlib, numpy" >nul 2>nul
if errorlevel 1 (
  echo Installing python-pptx, matplotlib, and numpy...
  %PY% -m pip install --quiet python-pptx matplotlib numpy
  if errorlevel 1 (
    echo Failed to install packages. Try running:
    echo   %PY% -m pip install python-pptx matplotlib numpy
    pause
    exit /b 1
  )
)

echo Building GearShift_LG7_Presentation.pptx ...
%PY% slides\build_pptx.py
if errorlevel 1 (
  echo.
  echo Build failed. See error above.
  pause
  exit /b 1
)

echo.
echo Done! Opening slides\GearShift_LG7_Presentation.pptx ...
start "" "%~dp0slides\GearShift_LG7_Presentation.pptx"
pause
