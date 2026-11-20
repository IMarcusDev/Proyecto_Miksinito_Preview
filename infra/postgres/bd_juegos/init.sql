-- bd_juegos (PostgreSQL #2). Propietario: ms-orquestador (los juegos no tienen base de datos).
-- Se ejecuta una sola vez, al crear el volumen, con el superusuario del contenedor.
--   migrador_orquestador: dueño del esquema; solo lo usa Alembic al arrancar el servicio.
--   app_orquestador:      atiende solicitudes; solo DML sobre las tablas del migrador.
\set ON_ERROR_STOP on
\getenv clave_migrador CLAVE_MIGRADOR_ORQUESTADOR
\getenv clave_app CLAVE_APP_ORQUESTADOR

CREATE ROLE migrador_orquestador LOGIN PASSWORD :'clave_migrador';
CREATE ROLE app_orquestador LOGIN PASSWORD :'clave_app' CONNECTION LIMIT 40;

REVOKE ALL ON DATABASE bd_juegos FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE bd_juegos TO migrador_orquestador;
GRANT CONNECT ON DATABASE bd_juegos TO app_orquestador;

REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO migrador_orquestador;
GRANT USAGE ON SCHEMA public TO app_orquestador;

ALTER DEFAULT PRIVILEGES FOR ROLE migrador_orquestador IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_orquestador;
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_orquestador IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO app_orquestador;
