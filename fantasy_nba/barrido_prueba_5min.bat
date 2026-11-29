@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
echo ==== Prueba del barrido largo: se detiene sola a los 5 minutos ====
".venv\Scripts\python.exe" barrido.py --horas 0.0833
echo.
echo Listo. Puedes cerrar esta ventana.
pause
