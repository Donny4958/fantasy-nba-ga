"""Configuración general. Se puede sobreescribir con variables de entorno."""
import os
from datetime import date

# --- Conexión a SQL Server -------------------------------------------------
# Autenticación de Windows (Trusted_Connection). Para usuario/contraseña,
# define FNBA_UID y FNBA_PWD como variables de entorno.
SQL_DRIVER = os.getenv("FNBA_DRIVER")                    # None = detectar el más nuevo instalado
SQL_SERVER = os.getenv("FNBA_SERVER", "localhost")      # p. ej. "localhost\\SQLEXPRESS"
SQL_DB = os.getenv("FNBA_DB", "FantasyNBA")
SQL_UID = os.getenv("FNBA_UID")
SQL_PWD = os.getenv("FNBA_PWD")

# --- Temporada --------------------------------------------------------------
TEMPORADA = "2026-27"
TEMPORADA_PREVIA = "2025-26"
INICIO_SEMANA_1 = date(2026, 10, 19)   # lunes; la temporada empieza el martes 20-oct
NUM_SEMANAS = 25
SEMANAS_PLAYOFF = {23, 24, 25}         # 22-mar a 11-abr-2027

# --- Puntuación ESPN (debe coincidir con la columna calculada del SQL) -------
PESOS = {"pts": 1, "fg3m": 1, "fgm": 2, "fga": -1, "ftm": 1, "fta": -1,
         "reb": 1, "ast": 2, "stl": 4, "blk": 4, "tov": -2}

# --- nba_api ----------------------------------------------------------------
NBA_TIMEOUT = 60       # segundos por petición
NBA_PAUSA = 1.5        # pausa entre peticiones para no ser bloqueados

SEMILLA_LIGA = int(os.getenv("FNBA_SEMILLA", "390"))


def driver_odbc() -> str:
    """Elige el ODBC Driver for SQL Server más nuevo que esté instalado."""
    if SQL_DRIVER:
        return SQL_DRIVER
    import pyodbc
    candidatos = sorted((d for d in pyodbc.drivers() if d.startswith("ODBC Driver") and "SQL Server" in d),
                        key=lambda d: int("".join(c for c in d if c.isdigit()) or 0))
    if not candidatos:
        raise RuntimeError("No hay 'ODBC Driver for SQL Server' instalado. Descarga el 18 desde "
                           "https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server")
    return candidatos[-1]


def cadena_conexion() -> str:
    # Igual que en SSMS: Cifrar = Obligatorio + Certificado de servidor de confianza
    base = (f"DRIVER={{{driver_odbc()}}};SERVER={SQL_SERVER};DATABASE={SQL_DB};"
            "Encrypt=yes;TrustServerCertificate=yes;")
    if SQL_UID:
        return base + f"UID={SQL_UID};PWD={SQL_PWD};"
    return base + "Trusted_Connection=yes;"
