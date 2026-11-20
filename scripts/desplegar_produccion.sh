#!/usr/bin/env bash
# Despliega una versión publicada en el entorno local de producción.
# Uso: scripts/desplegar_produccion.sh vX.Y.Z
#   1. respalda las bases (si el entorno ya existe);
#   2. descarga las imágenes de esa versión desde GHCR;
#   3. levanta el stack y espera a que esté sano;
#   4. registra la versión desplegada en .version_produccion (la usa revertir.sh).
set -euo pipefail

ETIQUETA="${1:?indica la versión, p. ej. v0.1.0}"
export VERSION="${ETIQUETA#v}"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"
COMPOSE="docker compose -f docker-compose.prod.yml"

: "${REGISTRO:?define REGISTRO=ghcr.io/<propietario> en .env o en el entorno}"

if $COMPOSE ps --status running --quiet bd_usuarios 2>/dev/null | grep -q .; then
  scripts/respaldo.sh docker-compose.prod.yml
fi

$COMPOSE pull
$COMPOSE up -d --remove-orphans --wait

[ -f .version_produccion ] && cp .version_produccion .version_produccion.anterior
echo "$ETIQUETA" > .version_produccion
echo "✓ producción en $ETIQUETA"
