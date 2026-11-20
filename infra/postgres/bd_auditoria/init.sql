-- bd_auditoria (PostgreSQL #3). Compartida por ms-auditoria y ms-estadisticas con usuarios separados.
-- Se ejecuta una sola vez, al crear el volumen, con el superusuario del contenedor.
--
--   migrador_auditoria:    dueño de las tablas de auditoría (Alembic de ms-auditoria).
--   app_auditoria:         SOLO SELECT e INSERT: la bitácora es de solo inserción (RN-20, RNF-05).
--                          Nunca recibe UPDATE ni DELETE; además, un trigger los rechaza (I1).
--   migrador_estadisticas: dueño de las tablas de resúmenes (Alembic de ms-estadisticas).
--   app_estadisticas:      lee los eventos y escribe solo sus propias tablas.
\set ON_ERROR_STOP on
\getenv clave_migrador_auditoria CLAVE_MIGRADOR_AUDITORIA
\getenv clave_app_auditoria CLAVE_APP_AUDITORIA
\getenv clave_migrador_estadisticas CLAVE_MIGRADOR_ESTADISTICAS
\getenv clave_app_estadisticas CLAVE_APP_ESTADISTICAS

CREATE ROLE migrador_auditoria LOGIN PASSWORD :'clave_migrador_auditoria';
CREATE ROLE app_auditoria LOGIN PASSWORD :'clave_app_auditoria' CONNECTION LIMIT 40;
CREATE ROLE migrador_estadisticas LOGIN PASSWORD :'clave_migrador_estadisticas';
CREATE ROLE app_estadisticas LOGIN PASSWORD :'clave_app_estadisticas' CONNECTION LIMIT 20;

REVOKE ALL ON DATABASE bd_auditoria FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE bd_auditoria TO migrador_auditoria, migrador_estadisticas;
GRANT CONNECT ON DATABASE bd_auditoria TO app_auditoria, app_estadisticas;

REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO migrador_auditoria, migrador_estadisticas;
GRANT USAGE ON SCHEMA public TO app_auditoria, app_estadisticas;

-- Tablas de auditoría: inserción y lectura para ms-auditoria; lectura para ms-estadisticas.
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_auditoria IN SCHEMA public
  GRANT SELECT, INSERT ON TABLES TO app_auditoria;
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_auditoria IN SCHEMA public
  GRANT SELECT ON TABLES TO app_estadisticas;
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_auditoria IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO app_auditoria;

-- Tablas de estadísticas: DML completo solo para ms-estadisticas.
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_estadisticas IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_estadisticas;
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_estadisticas IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO app_estadisticas;
