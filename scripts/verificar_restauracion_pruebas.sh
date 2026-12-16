#!/usr/bin/env bash
# Ejecutar solo contra un proyecto Compose de pruebas autorizado y desechable.
set -euo pipefail

cd "$(dirname "$0")/.."
: "${COMPOSE_PROJECT_NAME:?indica el proyecto Compose desechable de pruebas}"
case "$COMPOSE_PROJECT_NAME" in
  *-cierre-pruebas) ;;
  *) echo "El proyecto de restauración debe terminar en -cierre-pruebas." >&2; exit 1 ;;
esac

archivo=docker-compose.test.yml
compose=(docker compose -f "$archivo")
escritores=(ms-usuarios ms-orquestador ms-auditoria ms-estadisticas)
destino="$(mktemp -d)"
trap 'rm -f -- "$destino"/bd_{usuarios,juegos,auditoria}.dump "$destino/SHA256SUMS"; rmdir -- "$destino"' EXIT

huella() {
  local base="$1" tabla="$2"
  "${compose[@]}" exec -T "$base" sh -ec '
    psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "$1"
  ' sh "SELECT count(*), md5(string_agg(firma, '' ORDER BY firma))
        FROM (SELECT md5(to_jsonb(fila)::text) AS firma FROM $tabla fila) firmas"
}

"${compose[@]}" stop "${escritores[@]}"
antes_usuarios="$(huella bd_usuarios transaccion)"
antes_juegos="$(huella bd_juegos partida)"
antes_auditoria="$(huella bd_auditoria evento_auditoria)"
for huella_antes in "$antes_usuarios" "$antes_juegos" "$antes_auditoria"; do
  [[ "$huella_antes" =~ ^[1-9][0-9]*\|[0-9a-f]{32}$ ]]
done

bash scripts/respaldo.sh "$archivo" "$destino"
bash scripts/restaurar.sh "$destino" "$archivo"
[[ "$(huella bd_usuarios transaccion)" == "$antes_usuarios" ]]
[[ "$(huella bd_juegos partida)" == "$antes_juegos" ]]
[[ "$(huella bd_auditoria evento_auditoria)" == "$antes_auditoria" ]]
printf 'Filas preservadas: transacciones=%s partidas=%s auditoría=%s\n' \
  "${antes_usuarios%%|*}" "${antes_juegos%%|*}" "${antes_auditoria%%|*}"

"${compose[@]}" up -d --wait --wait-timeout 180
python -m tests.api.humo_entrega --restauracion
