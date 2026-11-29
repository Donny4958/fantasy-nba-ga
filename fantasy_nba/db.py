"""Utilidades de conexión a SQL Server con pyodbc."""
from contextlib import contextmanager

import pyodbc

import config


def conectar() -> pyodbc.Connection:
    return pyodbc.connect(config.cadena_conexion(), autocommit=False)


@contextmanager
def conexion():
    cn = conectar()
    try:
        yield cn
        cn.commit()
    except Exception:
        cn.rollback()
        raise
    finally:
        cn.close()


def consulta(cn, sql: str, *params) -> list[dict]:
    cur = cn.cursor()
    cur.execute(sql, *params)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, fila)) for fila in cur.fetchall()]


def insertar(cn, tabla: str, columnas: list[str], filas: list[tuple]) -> int:
    if not filas:
        return 0
    cur = cn.cursor()
    cur.fast_executemany = True
    marcas = ",".join("?" * len(columnas))
    cur.executemany(f"INSERT INTO {tabla} ({','.join(columnas)}) VALUES ({marcas})", filas)
    return len(filas)


def upsert(cn, tabla: str, columnas: list[str], llaves: list[str], filas: list[tuple]) -> int:
    """Inserta o actualiza usando una tabla temporal + MERGE."""
    if not filas:
        return 0
    cur = cn.cursor()
    tmp = f"#tmp_{tabla}"
    cur.execute(f"IF OBJECT_ID('tempdb..{tmp}') IS NOT NULL DROP TABLE {tmp};")
    cur.execute(f"SELECT TOP 0 {','.join(columnas)} INTO {tmp} FROM {tabla};")
    insertar(cn, tmp, columnas, filas)
    on = " AND ".join(f"t.{k}=s.{k}" for k in llaves)
    no_llave = [c for c in columnas if c not in llaves]
    upd = ", ".join(f"t.{c}=s.{c}" for c in no_llave)
    sql = (f"MERGE {tabla} AS t USING {tmp} AS s ON {on} "
           + (f"WHEN MATCHED THEN UPDATE SET {upd} " if upd else "")
           + f"WHEN NOT MATCHED THEN INSERT ({','.join(columnas)}) "
           f"VALUES ({','.join('s.' + c for c in columnas)});")
    cur.execute(sql)
    cur.execute(f"DROP TABLE {tmp};")
    return len(filas)


def parametros(cn) -> dict[str, float]:
    return {r["clave"]: float(r["valor"]) for r in consulta(cn, "SELECT clave, valor FROM parametros")}
