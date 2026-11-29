@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
echo ==== Experimento completo: 5 configuraciones x 10 semillas ====
".venv\Scripts\python.exe" correr.py
echo.
echo Listo. Puedes cerrar esta ventana.
pause
