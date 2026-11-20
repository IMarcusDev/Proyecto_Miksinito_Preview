# ADR-003: Tres bases PostgreSQL independientes y referencias lógicas

- **Estado:** aceptada
- **Fecha:** 2026-11-20
- **Iteración:** I0

## Contexto

La fragmentación del DER ya define tres bases: `bd_usuarios`, `bd_juegos` y `bd_auditoria`.
Los microservicios deben ser independientes y la bitácora de auditoría debe ser inalterable
(RN-20, RNF-05).

## Decisión

- **Un contenedor `postgres:16-alpine` por base**, con volumen, puerto (5433, 5434, 5435) y
  credenciales propias. Ningún servicio accede a la base de otro.
- **Referencias lógicas** entre bases (sin FK física): `Transaccion.id_partida`,
  `SesionJuego.id_usuario`, `EventoAuditoria.id_usuario`, `ResumenEstadistico.id_juego`.
  La consistencia se mantiene con la saga del flujo de apuesta y la idempotencia por
  `id_partida`.
- **Dos usuarios por servicio** (`infra/postgres/<bd>/init.sql`):
  - `migrador_<servicio>`: dueño del esquema; solo lo usa Alembic al arrancar.
  - `app_<servicio>`: atiende solicitudes; solo DML sobre las tablas del migrador (privilegios
    por defecto), sin DDL.
- **`bd_auditoria` compartida** por ms-auditoria y ms-estadisticas con usuarios separados:
  - `app_auditoria`: solo `SELECT` e `INSERT` (nunca `UPDATE` ni `DELETE`). En la I1 se suma
    un trigger que rechaza `UPDATE`/`DELETE` sobre `evento_auditoria` y el hash encadenado.
  - `app_estadisticas`: lee las tablas de auditoría y escribe solo las suyas.
  - Cada servicio usa su propia tabla de versiones de Alembic (`alembic_version_<servicio>`).
- `CONNECTION LIMIT` por usuario de aplicación y `REVOKE ALL ... FROM PUBLIC`.

## Verificación

`tests/infra/test_aislamiento_bd.py` (pipeline de test): cada credencial entra solo a su base,
ninguna accede a otra, el usuario de aplicación no ejecuta DDL, auditoría no modifica ni borra,
estadísticas no escribe eventos y auditoría no lee las tablas de estadísticas.

## Consecuencias

- Sin JOIN entre dominios: los reportes (I4) se arman por las interfaces IUsuarios e
  IOrquestadorJuegos, nunca leyendo otra base.
- Respaldos por base (`scripts/respaldo.sh`) conservando los dueños para que Alembic pueda
  seguir migrando después de una restauración.
- Pendiente de la I1 (decisión D-01): la cédula cifrada no cabe en `VARCHAR(10) UNIQUE`; la
  propuesta de columnas `cedula_cifrada` + `cedula_hash` se documentará en un ADR propio.
