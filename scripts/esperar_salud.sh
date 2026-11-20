#!/usr/bin/env bash
# Espera a que el gateway informe todos los servicios sanos en /api/salud.
# Uso: scripts/esperar_salud.sh [url-base] [segundos-maximos]
set -euo pipefail

URL="${1:-http://localhost:8000}/api/salud"
LIMITE="${2:-180}"
inicio=$(date +%s)

until respuesta=$(curl -fsS "$URL" 2>/dev/null) && echo "$respuesta" | grep -q '"estado":"ok"'; do
  if (( $(date +%s) - inicio > LIMITE )); then
    echo "✗ el stack no quedó sano en ${LIMITE}s"
    echo "${respuesta:-sin respuesta}"
    exit 1
  fi
  sleep 3
done
echo "✓ stack sano: $respuesta"
