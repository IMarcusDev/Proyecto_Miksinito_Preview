#!/usr/bin/env bash
set -euo pipefail

if (( $# < 1 || $# > 2 )) || [[ -n "${2:-}" && "$2" != --restaurar-rutas ]]; then
  printf 'Uso: %s I1-T2 [--restaurar-rutas]\n' "$0" >&2
  exit 2
fi

case "$1" in
  I1-M1)
    rama=migracion/i1-marcos
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='feat(usuarios): implementar el dominio y los casos de uso de cuentas'
    rutas=(
      services/usuarios/app/application/acceso.py
      services/usuarios/app/application/billetera.py
      services/usuarios/app/application/cuentas.py
      services/usuarios/app/application/puertos.py
      services/usuarios/app/domain/activacion.py
      services/usuarios/app/domain/billetera.py
      services/usuarios/app/domain/cuenta.py
      services/usuarios/app/domain/identidad.py
      services/usuarios/tests/unit/test_casos_de_uso.py
      services/usuarios/tests/unit/test_dominio.py
    )
    ;;
  I1-M2)
    rama=migracion/i1-marcos
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='feat(usuarios): incorporar la API, persistencia y migraciones de cuentas'
    rutas=(
      services/usuarios/app/api/billetera.py
      services/usuarios/app/api/composicion.py
      services/usuarios/app/api/cuentas.py
      services/usuarios/app/infrastructure/adaptadores.py
      services/usuarios/app/infrastructure/configuracion.py
      services/usuarios/app/infrastructure/modelos.py
      services/usuarios/app/infrastructure/repositorios.py
      services/usuarios/app/main.py
      services/usuarios/migrations/versions/.gitkeep
      services/usuarios/migrations/versions/20261120_0001_modelo_usuarios.py
      services/usuarios/migrations/versions/20261120_0002_cuentas_de_prueba.py
      services/usuarios/pyproject.toml
      services/usuarios/tests/dobles.py
      services/usuarios/tests/unit/test_adaptadores.py
      services/usuarios/tests/unit/test_api_usuarios.py
    )
    ;;
  I1-M3)
    rama=migracion/i1-marcos
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='feat(gateway): integrar identidad simulada, rutas y configuracion del stack'
    rutas=(
      .env.example
      docker-compose.prod.yml
      docker-compose.test.yml
      docker-compose.yml
      gateway/app/application/enrutamiento.py
      gateway/app/infrastructure/configuracion.py
      gateway/app/infrastructure/proxy.py
      gateway/tests/unit/test_enrutamiento.py
      mocks/identidad/README.md
      mocks/identidad/app/api/verificaciones.py
      mocks/identidad/app/domain/registro_civil.py
      mocks/identidad/app/infrastructure/configuracion.py
      mocks/identidad/app/main.py
      mocks/identidad/tests/unit/test_registro_civil.py
      scripts/generar_secretos.py
    )
    ;;
  I1-M4)
    rama=migracion/i1-marcos
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='test(api): verificar registro, activacion, acceso y compra'
    rutas=(
      tests/api/test_i1_flujos.py
      tests/api/utilidades_i1.py
      tests/requirements.txt
    )
    ;;
  I1-T1)
    rama=migracion/i1-mateo
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='feat(auditoria): incorporar bitacora encadenada y su contrato'
    rutas=(
      contracts/auditoria/registrar_evento.schema.json
      services/auditoria/app/api/eventos.py
      services/auditoria/app/application/bitacora.py
      services/auditoria/app/domain/bitacora.py
      services/auditoria/app/domain/catalogo.py
      services/auditoria/app/infrastructure/modelos.py
      services/auditoria/app/infrastructure/repositorio.py
      services/auditoria/app/main.py
      services/auditoria/migrations/versions/.gitkeep
      services/auditoria/migrations/versions/20261120_0001_bitacora.py
      services/auditoria/pyproject.toml
      services/auditoria/tests/contract/test_contratos_comunes.py
      services/auditoria/tests/dobles.py
      services/auditoria/tests/integration/test_bitacora_real.py
      services/auditoria/tests/unit/test_api_eventos.py
      services/auditoria/tests/unit/test_bitacora.py
    )
    ;;
  I1-T2)
    rama=migracion/i1-mateo
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='feat(frontend): incorporar componentes y pantallas de cuentas y billetera'
    rutas=(
      frontend/src/components/__tests__/formularios.spec.ts
      frontend/src/components/base/BarraProgreso.vue
      frontend/src/components/base/CampoTexto.vue
      frontend/src/components/base/CasillaVerificacion.vue
      frontend/src/components/base/EntradaCodigo.vue
      frontend/src/components/layout/LayoutAutenticacion.vue
      frontend/src/components/layout/LayoutJugador.vue
      frontend/src/components/lobby/TarjetaJuego.vue
      frontend/src/components/marca/IlustracionMesa.vue
      frontend/src/views/BilleteraView.vue
      frontend/src/views/InicioSesionView.vue
      frontend/src/views/LobbyView.vue
      frontend/src/views/PanelRolView.vue
      frontend/src/views/RegistroView.vue
      frontend/src/views/VerificacionView.vue
      frontend/src/views/__tests__/vistas-i1.spec.ts
    )
    ;;
  I1-T3)
    rama=migracion/i1-mateo
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='feat(frontend): conectar sesion, rutas y servicios de cuentas y billetera'
    rutas=(
      frontend/src/App.vue
      frontend/src/composables/useRenovacionPorActividad.ts
      frontend/src/main.ts
      frontend/src/router/__tests__/router.spec.ts
      frontend/src/router/index.ts
      frontend/src/router/nombres.ts
      frontend/src/services/billetera.ts
      frontend/src/services/http.ts
      frontend/src/services/usuarios.ts
      frontend/src/stores/__tests__/sesion.spec.ts
      frontend/src/stores/billetera.ts
      frontend/src/stores/sesion.ts
      frontend/src/types/usuarios.ts
      frontend/src/utils/errores.ts
      frontend/src/utils/formato.ts
    )
    ;;
  I1-T4)
    rama=migracion/i1-mateo
    snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
    mensaje='test(e2e): incorporar la aceptacion y documentar la iteracion 1'
    rutas=(
      .github/workflows/ci-test.yml
      CLAUDE.md
      README.md
      VERSION
      docs/actas/iteracion-1.md
      docs/adr/ADR-006-cifrado-de-datos-personales.md
      docs/pruebas/matriz_trazabilidad.md
      tests/e2e/apoyo/stack.ts
      tests/e2e/package-lock.json
      tests/e2e/package.json
      tests/e2e/pruebas/humo.spec.ts
      tests/e2e/pruebas/i1-aceptacion.spec.ts
    )
    ;;
  I2-M1)
    rama=migracion/i2-marcos
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='feat(orquestador): incorporar catalogo y persistencia de partidas'
    rutas=(
      services/orquestador/app/infrastructure/consultas.py
      services/orquestador/app/infrastructure/modelos.py
      services/orquestador/migrations/versions/20261215_0001_catalogo_y_partidas.py
      services/orquestador/migrations/versions/20261215_0002_saga.py
    )
    ;;
  I2-M2)
    rama=migracion/i2-marcos
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='feat(orquestador): incorporar saga de apuestas y acceso a motores'
    rutas=(
      services/orquestador/app/api/juegos.py
      services/orquestador/app/application/partidas.py
      services/orquestador/app/infrastructure/configuracion.py
      services/orquestador/app/infrastructure/juegos_http.py
      services/orquestador/app/main.py
      services/orquestador/tests/unit/test_partidas.py
    )
    ;;
  I2-M3)
    rama=migracion/i2-marcos
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='test(carga): incorporar CP-R01 y su ejecucion en CI'
    rutas=(
      .github/workflows/cd-main.yml
      .github/workflows/ci-test.yml
      docker-compose.test.yml
      tests/carga/README.md
      tests/carga/locustfile.py
      tests/carga/preparar.py
    )
    ;;
  I2-M4)
    rama=migracion/i2-marcos
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='test(api): verificar compensacion, concurrencia y resultado de apuestas'
    rutas=(
      tests/api/test_i2_apuestas.py
      tests/api/utilidades_i1.py
      tests/contrato/servidor_juego.py
    )
    ;;
  I2-T1)
    rama=migracion/i2-mateo
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='feat(billetera): incorporar movimientos de juego y premios mixtos'
    rutas=(
      services/usuarios/app/api/movimientos_juego.py
      services/usuarios/app/application/movimientos_juego.py
      services/usuarios/app/application/puertos.py
      services/usuarios/app/infrastructure/repositorios.py
      services/usuarios/app/main.py
      services/usuarios/migrations/versions/20261215_0003_idempotencia_partida.py
      services/usuarios/tests/unit/test_premio_mixto.py
    )
    ;;
  I2-T2)
    rama=migracion/i2-mateo
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='feat(tragamonedas): incorporar motor, contratos y reglas de premios'
    rutas=(
      contracts/juego/resolver_apuesta.schema.json
      contracts/juego/resultado_apuesta.schema.json
      docs/adr/ADR-007-probabilidades-tragamonedas.md
      docs/adr/ADR-008-premios-de-apuestas-mixtas.md
      services/tragamonedas/app/api/juego.py
      services/tragamonedas/app/domain/rodillos.py
      services/tragamonedas/app/main.py
      services/tragamonedas/tests/contract/test_ijuego.py
      services/tragamonedas/tests/unit/test_rodillos.py
    )
    ;;
  I2-T3)
    rama=migracion/i2-mateo
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='feat(frontend): incorporar tragamonedas e historial de billetera'
    rutas=(
      frontend/src/components/billetera/HistorialBilletera.vue
      frontend/src/components/lobby/TarjetaJuego.vue
      frontend/src/router/index.ts
      frontend/src/router/nombres.ts
      frontend/src/services/billetera.ts
      frontend/src/services/juegos.ts
      frontend/src/types/usuarios.ts
      frontend/src/views/BilleteraView.vue
      frontend/src/views/LobbyView.vue
      frontend/src/views/TragamonedasView.vue
      frontend/src/views/__tests__/vistas-i1.spec.ts
    )
    ;;
  I2-T4)
    rama=migracion/i2-mateo
    snapshot=4628cbbd85a83653d43d940251ecfd5c9e991241
    mensaje='test(e2e): verificar tragamonedas y documentar la iteracion 2'
    rutas=(
      CLAUDE.md
      VERSION
      docs/actas/iteracion-2.md
      docs/pruebas/matriz_trazabilidad.md
      tests/e2e/apoyo/stack.ts
      tests/e2e/pruebas/i1-aceptacion.spec.ts
      tests/e2e/pruebas/i2-aceptacion.spec.ts
    )
    ;;
  I3-M1)
    rama=migracion/i3-marcos
    snapshot=c711c6fff7df91bc4ad7bcab14399a3927e6096a
    mensaje='feat(orquestador): integrar sesiones y resultados de ruleta y blackjack'
    rutas=(
      contracts/juego/resolver_apuesta.schema.json
      contracts/juego/resultado_apuesta.schema.json
      services/orquestador/app/api/juegos.py
      services/orquestador/app/application/partidas.py
      services/orquestador/app/infrastructure/juegos_http.py
      services/orquestador/app/infrastructure/modelos.py
      services/orquestador/migrations/versions/20261216_0003_ruleta.py
      services/orquestador/migrations/versions/20261216_0004_blackjack.py
      services/orquestador/tests/unit/test_partidas.py
    )
    ;;
  I3-M2)
    rama=migracion/i3-marcos
    snapshot=c711c6fff7df91bc4ad7bcab14399a3927e6096a
    mensaje='feat(ruleta): incorporar el motor europeo y sus pruebas'
    rutas=(
      services/ruleta/app/api/juego.py
      services/ruleta/app/domain/rueda.py
      services/ruleta/app/main.py
      services/ruleta/tests/unit/test_ruleta.py
      tests/api/test_i3_ruleta.py
      tests/e2e/pruebas/i3-ruleta.spec.ts
    )
    ;;
  I3-M3)
    rama=migracion/i3-marcos
    snapshot=c711c6fff7df91bc4ad7bcab14399a3927e6096a
    mensaje='ci: incorporar comprobaciones y documentar el cierre de la iteracion 3'
    rutas=(
      .github/workflows/ci-test.yml
      CLAUDE.md
      VERSION
      commitlint.config.mjs
      docs/actas/iteracion-3.md
      docs/adr/ADR-009-reglas-y-estado-de-blackjack.md
      docs/pruebas/matriz_trazabilidad.md
    )
    ;;
  I3-T1)
    rama=migracion/i3-mateo
    snapshot=c711c6fff7df91bc4ad7bcab14399a3927e6096a
    mensaje='feat(blackjack): incorporar el motor y sus pruebas'
    rutas=(
      services/blackjack/app/api/juego.py
      services/blackjack/app/domain/cartas.py
      services/blackjack/app/main.py
      services/blackjack/tests/unit/test_manos.py
      tests/api/test_i3_blackjack.py
      tests/e2e/pruebas/i3-blackjack.spec.ts
    )
    ;;
  I3-T2)
    rama=migracion/i3-mateo
    snapshot=c711c6fff7df91bc4ad7bcab14399a3927e6096a
    mensaje='feat(frontend): incorporar las vistas de ruleta y blackjack'
    rutas=(
      frontend/src/views/BlackjackView.vue
      frontend/src/views/RuletaView.vue
    )
    ;;
  I3-T3)
    rama=migracion/i3-mateo
    snapshot=c711c6fff7df91bc4ad7bcab14399a3927e6096a
    mensaje='feat(frontend): habilitar rutas, servicios y pruebas de las mesas'
    rutas=(
      frontend/src/components/lobby/TarjetaJuego.vue
      frontend/src/router/index.ts
      frontend/src/router/nombres.ts
      frontend/src/services/juegos.ts
      frontend/src/views/LobbyView.vue
      frontend/src/views/__tests__/vistas-i3.spec.ts
    )
    ;;
  I4-M1)
    rama=migracion/i4-marcos
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='feat(usuarios): incorporar canje, controles de juego y gestion de cuentas'
    rutas=(
      services/usuarios/app/api/administracion.py
      services/usuarios/app/api/composicion.py
      services/usuarios/app/api/dependencias.py
      services/usuarios/app/api/juego_responsable.py
      services/usuarios/app/api/movimientos_juego.py
      services/usuarios/app/application/billetera.py
      services/usuarios/app/application/movimientos_juego.py
      services/usuarios/app/application/puertos.py
      services/usuarios/app/infrastructure/adaptadores.py
      services/usuarios/app/infrastructure/http.py
      services/usuarios/app/infrastructure/modelos.py
      services/usuarios/app/infrastructure/repositorios.py
      services/usuarios/app/main.py
      services/usuarios/migrations/versions/20261216_0004_revocacion.py
      services/usuarios/tests/dobles.py
      services/usuarios/tests/unit/test_casos_de_uso.py
    )
    ;;
  I4-M2)
    rama=migracion/i4-marcos
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='feat(orquestador): incorporar gestion de juegos y optimizar apuestas'
    rutas=(
      services/orquestador/app/api/dependencias.py
      services/orquestador/app/api/estadisticas.py
      services/orquestador/app/api/juegos.py
      services/orquestador/app/application/partidas.py
      services/orquestador/app/infrastructure/bd.py
      services/orquestador/app/infrastructure/http.py
      services/orquestador/app/infrastructure/juegos_http.py
      services/orquestador/app/infrastructure/modelos.py
      services/orquestador/app/main.py
      services/orquestador/migrations/versions/20261216_0005_aviso_sesion.py
      services/orquestador/tests/unit/test_partidas.py
    )
    ;;
  I4-M3)
    rama=migracion/i4-marcos
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='feat(frontend): incorporar canje, limites y juego responsable'
    rutas=(
      frontend/src/components/billetera/AvisoLimiteApuesta.vue
      frontend/src/components/layout/LayoutJugador.vue
      frontend/src/services/billetera.ts
      frontend/src/services/juegoResponsable.ts
      frontend/src/views/BilleteraView.vue
      frontend/src/views/BlackjackView.vue
      frontend/src/views/CanjeView.vue
      frontend/src/views/JuegoResponsableView.vue
      frontend/src/views/LimiteAlcanzadoView.vue
      frontend/src/views/RuletaView.vue
      frontend/src/views/TragamonedasView.vue
    )
    ;;
  I4-M4)
    rama=migracion/i4-marcos
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='test(carga): estabilizar CP-R01 y el stack HTTPS en CI'
    rutas=(
      .github/workflows/ci-test.yml
      tests/api/test_i2_apuestas.py
      tests/api/test_i3_blackjack.py
      tests/api/test_i4_juego_responsable.py
      tests/carga/locustfile.py
    )
    ;;
  I4-T1)
    rama=migracion/i4-mateo
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='feat(auditoria): incorporar consultas, reportes y nueva migracion'
    rutas=(
      services/auditoria/app/api/dependencias.py
      services/auditoria/app/api/eventos.py
      services/auditoria/app/application/bitacora.py
      services/auditoria/app/application/reportes.py
      services/auditoria/app/domain/catalogo.py
      services/auditoria/app/infrastructure/repositorio.py
      services/auditoria/migrations/versions/20261216_0002_reportes.py
      services/auditoria/tests/dobles.py
      services/auditoria/tests/unit/test_api_eventos.py
    )
    ;;
  I4-T2)
    rama=migracion/i4-mateo
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='feat(estadisticas): incorporar resumen y autorizacion en gateway'
    rutas=(
      gateway/app/api/dependencias.py
      gateway/app/api/proxy.py
      gateway/app/application/seguridad.py
      gateway/app/infrastructure/http.py
      gateway/app/infrastructure/proxy.py
      gateway/app/infrastructure/seguridad.py
      gateway/tests/unit/test_seguridad.py
      services/estadisticas/app/api/resumen.py
      services/estadisticas/app/infrastructure/configuracion.py
      services/estadisticas/app/main.py
      services/estadisticas/migrations/versions/20261216_0001_resumen.py
      tests/api/test_gateway_stack.py
    )
    ;;
  I4-T3)
    rama=migracion/i4-mateo
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='feat(frontend): incorporar paneles de gestion y conectar las rutas'
    rutas=(
      frontend/src/components/layout/LayoutGestion.vue
      frontend/src/router/index.ts
      frontend/src/router/nombres.ts
      frontend/src/services/auditoria.ts
      frontend/src/services/gestion.ts
      frontend/src/views/AdminJuegosView.vue
      frontend/src/views/AdminUsuariosView.vue
      frontend/src/views/AuditoriaView.vue
      frontend/src/views/EstadisticasView.vue
      frontend/src/views/PanelRolView.vue
      frontend/src/views/__tests__/vistas-i1.spec.ts
      frontend/src/views/__tests__/vistas-i4.spec.ts
    )
    ;;
  I4-T4)
    rama=migracion/i4-mateo
    snapshot=cb120043ce840ccc3f06c779492a153b5ba9940a
    mensaje='test(e2e): verificar gestion por rol y documentar la iteracion 4'
    rutas=(
      CLAUDE.md
      VERSION
      docs/actas/iteracion-4.md
      docs/adr/ADR-010-limite-diario-de-fichas-regulares.md
      docs/pruebas/matriz_trazabilidad.md
      tests/api/test_i4_gestion.py
      tests/e2e/apoyo/stack.ts
      tests/e2e/playwright.config.ts
      tests/e2e/pruebas/i4-aceptacion.spec.ts
    )
    ;;
  *) printf 'Identificador de commit desconocido: %s\n' "$1" >&2; exit 2 ;;
esac

cd "$(git rev-parse --show-toplevel)"
origen=$(git remote get-url origin)
case "${origen%.git}" in
  https://github.com/IMarcusDev/Proyecto_Mikasinito_Final|git@github.com:IMarcusDev/Proyecto_Mikasinito_Final|ssh://git@github.com/IMarcusDev/Proyecto_Mikasinito_Final) ;;
  *) printf 'Ejecuta desde un clon del repositorio nuevo Proyecto_Mikasinito_Final.\n' >&2; exit 1 ;;
esac

if [[ "$(git branch --show-current)" != "$rama" ]]; then
  printf 'Cambia primero a la rama %s.\n' "$rama" >&2
  exit 1
fi
if ! git cat-file -e "$snapshot^{commit}" 2>/dev/null; then
  printf 'Descarga primero main del repositorio deprecado.\n' >&2
  exit 1
fi
if git log "origin/dev..HEAD" --format=%s | grep -Fx -- "$mensaje" >/dev/null; then
  printf 'La rama personal ya contiene este commit.\n' >&2
  exit 1
fi

exclusiones=()
for ruta in "${rutas[@]}"; do
  exclusiones+=(":(exclude,literal)$ruta")
done
if ! git diff --cached --quiet -- . "${exclusiones[@]}"; then
  printf 'Revisa los archivos preparados fuera de este commit.\n' >&2
  exit 1
fi
if [[ "${2:-}" != --restaurar-rutas ]] &&
   [[ -n "$(git --literal-pathspecs status --porcelain -- "${rutas[@]}")" ]]; then
  printf 'Hay cambios locales en las rutas del bloque. Revisa esos cambios antes de usar --restaurar-rutas.\n' >&2
  exit 1
fi

git --literal-pathspecs restore --source="$snapshot" --staged --worktree -- "${rutas[@]}"
git --literal-pathspecs diff --cached --exit-code "$snapshot" -- "${rutas[@]}"
git diff --cached --name-status
git commit -m "$mensaje"
