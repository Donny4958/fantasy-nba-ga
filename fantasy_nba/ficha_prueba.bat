@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
echo ==== Prueba corta del experimento segun la ficha (unos minutos) ====
".venv\Scripts\python.exe" experimento_final.py --semillas 1 --presupuesto 2000 --sens-semillas 1 --sens-presupuesto 1000 --carpeta ficha_prueba
echo.
echo Listo. Puedes cerrar esta ventana.
pause
