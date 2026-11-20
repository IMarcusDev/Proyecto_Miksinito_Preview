#!/bin/sh
# Ejecuta las migraciones (si el servicio tiene base de datos) y arranca el proceso indicado.
set -eu

if [ "${EJECUTAR_MIGRACIONES:-1}" = "1" ] && [ -f alembic.ini ]; then
  echo '{"nivel":"INFO","mensaje":"aplicando migraciones"}'
  alembic upgrade head
fi

exec "$@"
