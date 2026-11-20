#!/usr/bin/env bash
# Vuelve el entorno de producción a una versión anterior.
# Uso: scripts/revertir.sh [vX.Y.Z]   (sin argumento: la versión previa registrada)
# Las migraciones son aditivas por convención (ver CONTRIBUTING.md); si una versión requiere
# deshacer cambios de esquema, restaura el respaldo previo con scripts/restaurar.sh.
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"

DESTINO="${1:-$(cat .version_produccion.anterior 2>/dev/null || true)}"
[ -n "$DESTINO" ] || { echo "✗ no hay versión anterior registrada; indícala: scripts/revertir.sh vX.Y.Z"; exit 1; }

echo "→ revirtiendo producción de $(cat .version_produccion 2>/dev/null || echo '?') a $DESTINO"
exec scripts/desplegar_produccion.sh "$DESTINO"
