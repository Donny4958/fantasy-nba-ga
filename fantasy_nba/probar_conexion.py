"""Verifica que Python pueda conectarse a SQL Server.  Uso:  python probar_conexion.py"""
import sys

import pyodbc

import config

print("Drivers ODBC instalados:", [d for d in pyodbc.drivers() if "SQL Server" in d] or "ninguno")
try:
    print("Usando:", config.driver_odbc())
except RuntimeError as e:
    sys.exit(f"ERROR: {e}")

cad = config.cadena_conexion().replace(f"DATABASE={config.SQL_DB};", "DATABASE=master;")
print("Servidor:", config.SQL_SERVER)
try:
    cn = pyodbc.connect(cad, timeout=10)
except pyodbc.Error as e:
    sys.exit(f"ERROR al conectar: {e}\n\nRevisa que el servicio SQL Server esté encendido y el nombre del "
             "servidor sea el mismo que usas en SSMS (variable FNBA_SERVER).")
cur = cn.cursor()
print("Conectado a:", cur.execute("SELECT @@SERVERNAME, @@VERSION").fetchone()[0])
existe = cur.execute("SELECT DB_ID(?)", config.SQL_DB).fetchone()[0]
print(f"Base {config.SQL_DB}:", "ya existe" if existe else "todavía no existe (corre: python cargar_datos.py esquema)")
cn.close()
print("OK")
