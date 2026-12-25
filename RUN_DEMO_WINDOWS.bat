@echo off
rem Runs the project: double-click this file.
cd /d "%~dp0"
title GearShift: the two-way gearbox engine
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python is not installed.
  echo Install Python 3.10 or newer from https://www.python.org/downloads/
  echo During setup, tick "Add python.exe to PATH". Then double-click this file again.
  echo.
  pause
  exit /b 1
)
%PY% -c "import numpy" >nul 2>nul
if errorlevel 1 (
  echo Installing NumPy, needed once...
  %PY% -m pip install --quiet numpy pytest
)
echo.
set "PART="
choice /c YN /t 10 /d Y /m "Run the whole project? Y = yes (it starts by itself in 10 seconds), N = run one part"
if errorlevel 2 (
  echo The parts are: gearboxes, reciprocal, substitution, transforms, verify
  set /p "PART=Type one part name and press Enter: "
)
echo.
%PY% demo.py %PART%
echo.
echo To see which functions are written and run the tests: %PY% check_project.py
echo.
pause
