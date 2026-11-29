/* =====================================================================
   FantasyNBA — esquema para SQL Server (T-SQL)
   Proyecto ICC390 · Optimizador evolutivo de intercambios en Fantasy NBA

   Ejecutar completo en SSMS / Azure Data Studio, o con:
       sqlcmd -S localhost -E -i sql\01_crear_bd.sql
   Es idempotente: borra y recrea las tablas (¡se pierden los datos!).
   ===================================================================== */

IF DB_ID('FantasyNBA') IS NULL
    CREATE DATABASE FantasyNBA;
GO
USE FantasyNBA;
GO

/* ---------- Borrado en orden inverso de dependencias ---------- */
DROP VIEW  IF EXISTS v_agentes_libres;
DROP VIEW  IF EXISTS v_proyeccion_total;
DROP VIEW  IF EXISTS v_promedios_temporada;
DROP TABLE IF EXISTS evaluaciones;
DROP TABLE IF EXISTS rosters;
DROP TABLE IF EXISTS equipos_fantasy;
DROP TABLE IF EXISTS proyecciones;
DROP TABLE IF EXISTS estadisticas_partido;
DROP TABLE IF EXISTS partidos;
DROP TABLE IF EXISTS semanas;
DROP TABLE IF EXISTS slot_posicion;
DROP TABLE IF EXISTS slots;
DROP TABLE IF EXISTS jugador_posicion;
DROP TABLE IF EXISTS posiciones;
DROP TABLE IF EXISTS jugadores;
DROP TABLE IF EXISTS equipos_nba;
DROP TABLE IF EXISTS parametros;
GO

/* =====================================================================
   1. Datos reales de la NBA (los llena cargar_datos.py)
   ===================================================================== */

CREATE TABLE equipos_nba (
    team_id      INT           NOT NULL PRIMARY KEY,   -- id de stats.nba.com
    abreviatura  VARCHAR(3)    NOT NULL,
    ciudad       NVARCHAR(50)  NULL,
    nombre       NVARCHAR(50)  NULL
);

CREATE TABLE jugadores (
    player_id     INT           NOT NULL PRIMARY KEY,  -- PERSON_ID de stats.nba.com
    nombre        NVARCHAR(100) NOT NULL,
    team_id       INT           NULL REFERENCES equipos_nba(team_id),
    posicion_nba  VARCHAR(10)   NULL,                  -- tal como la da la NBA: G, F, C, G-F, F-C...
    activo        BIT           NOT NULL DEFAULT 1,
    actualizado   DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);

/* Posiciones de fantasy y elegibilidad de cada jugador.
   La NBA solo publica G/F/C, así que el script hace una aproximación
   (G→PG,SG; F→SF,PF; C→C; G-F→SG,SF; F-C→PF,C). Se puede corregir a mano. */
CREATE TABLE posiciones (
    posicion VARCHAR(4) NOT NULL PRIMARY KEY
);
INSERT INTO posiciones VALUES ('PG'),('SG'),('SF'),('PF'),('C');

CREATE TABLE jugador_posicion (
    player_id INT        NOT NULL REFERENCES jugadores(player_id),
    posicion  VARCHAR(4) NOT NULL REFERENCES posiciones(posicion),
    PRIMARY KEY (player_id, posicion)
);

/* Los 10 puestos titulares y qué posiciones acepta cada uno. */
CREATE TABLE slots (
    slot_id INT        NOT NULL PRIMARY KEY,
    slot    VARCHAR(4) NOT NULL
);
INSERT INTO slots VALUES (1,'PG'),(2,'SG'),(3,'G'),(4,'SF'),(5,'PF'),
                         (6,'F'),(7,'C'),(8,'C'),(9,'UTIL'),(10,'UTIL');

CREATE TABLE slot_posicion (
    slot_id  INT        NOT NULL REFERENCES slots(slot_id),
    posicion VARCHAR(4) NOT NULL REFERENCES posiciones(posicion),
    PRIMARY KEY (slot_id, posicion)
);
INSERT INTO slot_posicion VALUES
 (1,'PG'),(2,'SG'),(3,'PG'),(3,'SG'),(4,'SF'),(5,'PF'),(6,'SF'),(6,'PF'),(7,'C'),(8,'C'),
 (9,'PG'),(9,'SG'),(9,'SF'),(9,'PF'),(9,'C'),(10,'PG'),(10,'SG'),(10,'SF'),(10,'PF'),(10,'C');

/* Semanas de fantasy, lunes a domingo. Las llena cargar_datos.py (semana 1 = 19-oct-2026). */
CREATE TABLE semanas (
    semana      INT  NOT NULL PRIMARY KEY,
    inicio      DATE NOT NULL,
    fin         DATE NOT NULL,
    es_playoff  BIT  NOT NULL DEFAULT 0
);

/* Calendario de temporada regular (sirve para contar partidos por semana). */
CREATE TABLE partidos (
    game_id       VARCHAR(12) NOT NULL PRIMARY KEY,
    temporada     VARCHAR(7)  NOT NULL,              -- '2026-27'
    fecha         DATE        NOT NULL,
    local_id      INT         NOT NULL REFERENCES equipos_nba(team_id),
    visitante_id  INT         NOT NULL REFERENCES equipos_nba(team_id)
);
CREATE INDEX ix_partidos_fecha ON partidos(fecha);

/* Una fila por jugador por partido jugado (temporada actual y la anterior).
   puntos_fantasy usa los pesos por defecto de ESPN de la ficha. */
CREATE TABLE estadisticas_partido (
    player_id  INT          NOT NULL REFERENCES jugadores(player_id),
    game_id    VARCHAR(12)  NOT NULL,
    temporada  VARCHAR(7)   NOT NULL,
    fecha      DATE         NOT NULL,
    team_id    INT          NULL,
    minutos    DECIMAL(5,1) NULL,
    pts  SMALLINT NOT NULL, fg3m SMALLINT NOT NULL, fgm SMALLINT NOT NULL, fga SMALLINT NOT NULL,
    ftm  SMALLINT NOT NULL, fta  SMALLINT NOT NULL, reb SMALLINT NOT NULL, ast SMALLINT NOT NULL,
    stl  SMALLINT NOT NULL, blk  SMALLINT NOT NULL, tov SMALLINT NOT NULL,
    puntos_fantasy AS (pts + fg3m + 2*fgm - fga + ftm - fta + reb + 2*ast + 4*stl + 4*blk - 2*tov) PERSISTED,
    PRIMARY KEY (player_id, game_id)
);
CREATE INDEX ix_est_temporada ON estadisticas_partido(temporada, player_id);

/* p_{i,w}: puntos proyectados del jugador i en la semana w. */
CREATE TABLE proyecciones (
    player_id        INT          NOT NULL REFERENCES jugadores(player_id),
    semana           INT          NOT NULL REFERENCES semanas(semana),
    partidos         TINYINT      NOT NULL,          -- partidos de su equipo esa semana
    fp_por_partido   DECIMAL(6,2) NOT NULL,          -- promedio ajustado
    participacion    DECIMAL(4,3) NOT NULL,          -- fracción esperada de partidos jugados
    puntos           DECIMAL(7,2) NOT NULL,          -- = partidos * participacion * fp_por_partido
    generado         DATETIME2    NOT NULL DEFAULT SYSUTCDATETIME(),
    PRIMARY KEY (player_id, semana)
);

/* =====================================================================
   2. Liga simulada estilo Sleeper (la llena cargar_datos.py liga)
   ===================================================================== */

CREATE TABLE equipos_fantasy (
    equipo_id    INT          NOT NULL PRIMARY KEY,
    nombre       NVARCHAR(50) NOT NULL,
    es_nuestro   BIT          NOT NULL DEFAULT 0,
    orden_draft  INT          NULL
);

CREATE TABLE rosters (
    equipo_id INT NOT NULL REFERENCES equipos_fantasy(equipo_id),
    player_id INT NOT NULL REFERENCES jugadores(player_id),
    ronda     INT NULL,
    PRIMARY KEY (equipo_id, player_id),
    CONSTRAINT uq_roster_jugador UNIQUE (player_id)   -- un jugador solo puede estar en un equipo
);

/* =====================================================================
   3. Parámetros del modelo (editables)
   ===================================================================== */

CREATE TABLE parametros (
    clave        VARCHAR(30)   NOT NULL PRIMARY KEY,
    valor        DECIMAL(10,4) NOT NULL,
    descripcion  NVARCHAR(200) NULL
);
INSERT INTO parametros (clave, valor, descripcion) VALUES
 ('w_c',           3,    N'Semana actual: se evalúa de w_c a la última semana'),
 ('ultima_semana', 25,   N'Última semana de la temporada de fantasy'),
 ('alpha_p',       1.2,  N'Peso de las semanas de playoff (alpha_n se calcula)'),
 ('lambda',        2,    N'Aversión a la pérdida en el término de riesgo de f1'),
 ('max_tratos',    3,    N'Tratos por solución'),
 ('max_jugadores', 3,    N'Jugadores por lado en un trato'),
 ('tam_roster',    13,   N'10 titulares + 3 banca'),
 ('num_equipos',   12,   N'Equipos en la liga simulada'),
 ('sesgo_r',       0.3,  N'Sesgo r (ver sesgos.py)'),
 ('sesgo_rho',     0.05, N'Sesgo rho'),
 ('sesgo_rho_ult', 0.15, N'Sesgo rho para los 4 últimos'),
 ('sesgo_kappa',   0.3,  N'Sesgo kappa (efecto dotación)'),
 ('sesgo_eta',     5,    N'Sesgo eta (puntos)'),
 ('sesgo_a',       0.1,  N'Sesgo a'),
 ('k_previa',      10,   N'Partidos "virtuales" de la temporada previa al promediar'),
 ('part_previa',   0.9,  N'Participación a priori (fracción de partidos jugados)'),
 ('k_part',        8,    N'Peso de la participación a priori');

/* Bitácora opcional de evaluaciones hechas en la calculadora */
CREATE TABLE evaluaciones (
    id           INT IDENTITY(1,1) PRIMARY KEY,
    creado       DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME(),
    tratos_json  NVARCHAR(MAX)  NOT NULL,
    f1           DECIMAL(9,2)   NULL,
    f2           DECIMAL(9,2)   NULL,
    cv           DECIMAL(9,2)   NULL
);
GO

/* =====================================================================
   4. Vistas de apoyo
   ===================================================================== */

CREATE VIEW v_promedios_temporada AS
SELECT e.player_id, e.temporada,
       COUNT(*)                         AS partidos_jugados,
       AVG(CAST(e.puntos_fantasy AS FLOAT)) AS fp_promedio,
       AVG(CAST(e.minutos AS FLOAT))    AS min_promedio
FROM estadisticas_partido e
GROUP BY e.player_id, e.temporada;
GO

CREATE VIEW v_proyeccion_total AS
SELECT p.player_id, SUM(p.puntos) AS puntos_resto
FROM proyecciones p
WHERE p.semana >= (SELECT CAST(valor AS INT) FROM parametros WHERE clave = 'w_c')
GROUP BY p.player_id;
GO

CREATE VIEW v_agentes_libres AS
SELECT j.player_id, j.nombre, j.team_id, j.posicion_nba, t.puntos_resto
FROM jugadores j
LEFT JOIN v_proyeccion_total t ON t.player_id = j.player_id
WHERE j.activo = 1
  AND NOT EXISTS (SELECT 1 FROM rosters r WHERE r.player_id = j.player_id);
GO

PRINT 'Base FantasyNBA creada.';
