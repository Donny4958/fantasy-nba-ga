@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
echo ==== Experimento completo segun la ficha (varias horas; se puede cerrar y continuar) ====
".venv\Scripts\python.exe" experimento_final.py
echo.
echo Listo. Puedes cerrar esta ventana.
pause
