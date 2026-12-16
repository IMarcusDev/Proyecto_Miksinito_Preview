#!/usr/bin/env bash
# Respaldo lógico (pg_dump, formato custom) de las tres bases de datos.
# Uso: scripts/respaldo.sh [archivo-compose] [destino] → respaldos/<fecha-hora>/<bd>.dump
set -euo pipefail

COMPOSE_ARCHIVO="${1:-docker-compose.yml}"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"
# shellcheck disable=SC1091
set -a; [ -f .env ] && . ./.env; set +a

DESTINO="${2:-respaldos/$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$DESTINO"

for bd in bd_usuarios bd_juegos bd_auditoria; do
  echo "→ respaldando $bd"
  docker compose -f "$COMPOSE_ARCHIVO" exec -T "$bd" \
    pg_dump -U "${PG_ADMIN_USUARIO:-postgres_admin}" -d "$bd" --format=custom \
    > "$DESTINO/$bd.dump"
done

( cd "$DESTINO" && sha256sum ./*.dump > SHA256SUMS )
echo "✓ respaldo completo en $DESTINO"
