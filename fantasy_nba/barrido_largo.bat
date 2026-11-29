@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
echo ==== Barrido largo: ajuste de parametros + experimento final ====
echo Se puede cerrar y volver a abrir: continua donde se quedo.
".venv\Scripts\python.exe" barrido.py
echo.
echo Listo. Puedes cerrar esta ventana.
pause
