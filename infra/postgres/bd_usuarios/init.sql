-- bd_usuarios (PostgreSQL #1). Propietario: ms-usuarios.
-- Se ejecuta una sola vez, al crear el volumen, con el superusuario del contenedor.
--   migrador_usuarios: dueño del esquema; solo lo usa Alembic al arrancar el servicio.
--   app_usuarios:      atiende solicitudes; solo DML sobre las tablas del migrador.
\set ON_ERROR_STOP on
\getenv clave_migrador CLAVE_MIGRADOR_USUARIOS
\getenv clave_app CLAVE_APP_USUARIOS

CREATE ROLE migrador_usuarios LOGIN PASSWORD :'clave_migrador';
CREATE ROLE app_usuarios LOGIN PASSWORD :'clave_app' CONNECTION LIMIT 40;

REVOKE ALL ON DATABASE bd_usuarios FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE bd_usuarios TO migrador_usuarios;
GRANT CONNECT ON DATABASE bd_usuarios TO app_usuarios;

REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO migrador_usuarios;
GRANT USAGE ON SCHEMA public TO app_usuarios;

ALTER DEFAULT PRIVILEGES FOR ROLE migrador_usuarios IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_usuarios;
ALTER DEFAULT PRIVILEGES FOR ROLE migrador_usuarios IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO app_usuarios;
