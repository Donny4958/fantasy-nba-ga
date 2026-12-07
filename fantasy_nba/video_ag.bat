@echo off
REM Una corrida del NSGA-II para el video (liga 1, semilla 1, 50,000 evaluaciones).
REM Sin SQL Server: video_ag.bat --demo
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python ejecutar_ag.py %*
pause
