#!/usr/bin/env bash
# Restaura las tres bases desde un respaldo de scripts/respaldo.sh.
# Uso: scripts/restaurar.sh respaldos/<fecha-hora> [archivo-compose]
# Verifica las sumas SHA-256 antes de tocar las bases. Conserva los dueños (migrador_*): los
# roles existen en cada contenedor gracias a init.sql, y así Alembic puede seguir migrando.
set -euo pipefail

ORIGEN="${1:?indica la carpeta del respaldo, p. ej. respaldos/20261120T120000Z}"
COMPOSE_ARCHIVO="${2:-docker-compose.yml}"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"
# shellcheck disable=SC1091
set -a; [ -f .env ] && . ./.env; set +a

( cd "$ORIGEN" && sha256sum --check --quiet SHA256SUMS )

for bd in bd_usuarios bd_juegos bd_auditoria; do
  echo "→ restaurando $bd"
  docker compose -f "$COMPOSE_ARCHIVO" exec -T "$bd" \
    pg_restore -U "${PG_ADMIN_USUARIO:-postgres_admin}" -d "$bd" --clean --if-exists \
    --single-transaction < "$ORIGEN/$bd.dump"
done
echo "✓ restauración completa desde $ORIGEN"
