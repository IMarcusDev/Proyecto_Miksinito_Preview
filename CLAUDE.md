# CLAUDE.md: Casino Virtual (ELKSINITO)

Guía para retomar el trabajo en una sesión nueva. **Fuente de verdad del alcance y de las
reglas de negocio:** `PROMPT_DESARROLLO.md` (Apéndice A: reglas; B: DER; C: estados; D: PA;
E: permisos). Requisitos completos: `docs/requisitos/definicion_proyecto_y_requisitos.md`.

## Forma de trabajo (obligatoria)

1. Una iteración a la vez. Al iniciar: plan breve y **preguntar las decisiones abiertas**
   (sección 10 del prompt) antes de programar la parte afectada.
2. Commits pequeños en Conventional Commits en español, en `feature/iN-<tarea>`.
3. Al cerrar: lista de cierre (sección 9), acta en `docs/actas/`, actualizar este archivo y la
   matriz de trazabilidad, y escribir exactamente
   **"Iteración N completada. ¿Deseas continuar con la Iteración N+1?"**. Esperar respuesta.
4. **Nunca fusionar `test → main` ni etiquetar sin confirmación del usuario.**

## Estado de las iteraciones

| Iteración | Estado | Versión | Notas |
|---|---|---|---|
| I0 Fundaciones DevOps | Terminada y fusionada en `dev`, `test` y `main` (confirmado por el usuario el 2026-11-20) | `v0.0.1` (tag local) | Sin remoto: los pipelines están escritos y validados con actionlint, pero aún no se ejecutaron en GitHub. |
| I1 Registro, acceso, compra, auditoría | Terminada y fusionada en `dev`, `test` y `main` | `v0.1.0` (tag local) | D-01 resuelta: cifrado + hash (ADR-006). |
| I2 Orquestador y tragamonedas | Publicada en `main` | `v0.2.0` | D-02 y D-03 confirmadas en ADR-007 y ADR-008. |
| I3 Ruleta y blackjack | Integrada en `main` | `v0.3.0` | D-04 confirmada en ADR-009. |
| I4 Juego responsable, admin, auditor | Publicada en `main` | `v0.4.0` | D-05 confirmada en ADR-010. CP-R01 aprobado en GitHub con 1.000 apuestas, cero fallos y p95 de 2.000 ms. |
| Cierre | Candidata en validación | `v1.0.0` | Evidencia y aprobación de entrega en `docs/actas/cierre.md`. |

## Estructura

```
frontend/            SPA Vue 3 (views=pantallas J/A, components, stores, services, router, types)
gateway/             API Gateway (enrutamiento /api/<prefijo>, JWT, CORS, tasa, /api/salud)
services/<svc>/      usuarios, orquestador, tragamonedas, ruleta, blackjack, auditoria, estadisticas
mocks/identidad/     Servicio simulado de identidad (cédulas de prueba en la I1)
templates/microservicio/  Plantilla en capas; marcadores __X__ y bloques # <bd> / # <sin-bd>
contracts/           JSON Schema de las interfaces (comun/ en I0)
infra/               postgres/<bd>/init.sql, caddy/, prometheus/, grafana/
tests/infra|api|contrato   Pruebas transversales contra el stack (pytest.ini en la raíz)
tests/e2e/           Playwright (pruebas/*.spec.ts; describe "Iteración N: ...")
scripts/             servicios.toml (catálogo), generar_servicio.py, generar_secretos.py,
                     respaldo/restaurar/desplegar_produccion/revertir/esperar_salud .sh
docs/                adr/, actas/, devops/, pruebas/, prototipo/, diagramas/, requisitos/
```

Cada servicio: `app/{api,application,domain,infrastructure}`, `migrations/` (si tiene BD),
`tests/{unit,integration,contract}`, `Dockerfile`, `pyproject.toml` (ruff, mypy strict, pytest,
cobertura). El gateway agrega `application/enrutamiento.py`, `application/salud_agregada.py`,
`infrastructure/{proxy,limite_tasa}.py` y `api/proxy.py`.

## Convenciones clave

- **Iteración 2 (juegos):** el orquestador expone `/juegos/{catalogo,sesiones,apuestas,historial}`.
  `id_partida` es la clave de reintento del cliente y la saga persiste cada fase. El motor de juego se
  resuelve desde `juego.ruta_servicio` e implementa `/interno/juego/resolver`. La billetera añade
  `/interno/billetera/movimientos` y confirma cada débito, premio o devolución junto con su historial.
  Las rutas internas requieren el token de servicio.
- **Iteración 1 (cuentas):** ms-usuarios expone `/usuarios/{registro,activacion,activacion/reenvio,
  sesion,sesion/renovar,sesion/cierre,yo}` y `/billetera/{saldo,paquetes,compras,movimientos}`.
  Los casos de uso viven en `app/application/{cuentas,acceso,billetera}.py` con puertos en
  `puertos.py`; la unidad de trabajo SQL está en `infrastructure/repositorios.py` y los
  adaptadores (Fernet+HMAC, bcrypt, JWT, TOTP, identidad, SMTP, auditoría) en `adaptadores.py`.
  Toda operación crítica publica su evento ANTES de confirmar (RF-14).
- **Cuentas de prueba:** `ADMIN_PRUEBA_*` y `AUDITOR_PRUEBA_*` en `.env` (correo, clave y secreto
  TOTP base32); la migración 0002 de ms-usuarios las siembra. Códigos de activación en Mailpit
  (`http://localhost:8025`, API `/api/v1/search`).
- **Cédulas de prueba:** ver `mocks/identidad/README.md` (cédulas `09…` válidas = población
  sintética que siempre se confirma).

- Rutas: el gateway reenvía `/api/<prefijo>/<resto>` a `<servicio>/<prefijo>/<resto>`; cada
  servicio monta sus routers bajo su prefijo (`/usuarios`, `/billetera`, `/juegos`,
  `/auditoria`, `/estadisticas`). Rutas públicas: `RUTAS_PUBLICAS` en el gateway.
- Errores: subclases de `app.domain.errores.ErrorDominio` con `codigo` y `regla`; la capa api
  las traduce (422 regla/validación, 409 conflicto, 404, 401, 403, 503).
- BD: `migrador_<svc>` (Alembic, `URL_BD_MIGRACION`) y `app_<svc>` (`URL_BD`). Tabla de
  versiones `alembic_version_<svc>`. Nunca DDL con el usuario de aplicación.
- Singletons con `lru_cache`: configuración, motor + sessionmaker (pool) y cliente httpx; una
  sesión por solicitud (`obtener_sesion`).
- Llamadas entre servicios con `obtener_cliente_http()` (propaga `X-Request-ID` y
  `X-Token-Servicio`); endpoints internos protegidos con `requiere_servicio_interno`.
- Frontend: tokens en `src/assets/estilos/tokens.css` (paño `#0b110e`, mesa `#141e19`,
  oro `#d4af37`; Cinzel para titulares, Inter para la interfaz). Nombres de ruta en
  `src/router/nombres.ts`; meta `publica | soloVisitante | roles | requiereCuentaActiva`.

## Comandos

```bash
python scripts/generar_secretos.py                    # .env + secretos/ (una vez)
docker compose up -d --build                          # desarrollo (recarga en caliente)
docker compose -f docker-compose.test.yml up -d --build --wait   # stack de pruebas
cd services/<svc> && pytest -m "not integracion" --cov && ruff check . && mypy
PRUEBAS_INTEGRACION=1 pytest                          # raíz: tests/infra, api, contrato
cd tests/e2e && npx playwright test                   # URL_BASE=https://localhost por defecto
python scripts/generar_servicio.py <nombre>           # nuevo servicio del catálogo
```

### Particularidades de esta máquina (Windows)

- La ruta contiene `&` (`Construccion&Evol`): **los scripts de npm (`npm run …`, `npx`) fallan**
  porque cmd.exe interpreta el `&`. Usa `node node_modules/<pkg>/…` (eslint:
  `bin/eslint.js`, vitest: `vitest.mjs`, vue-tsc: `bin/vue-tsc.js`, vite: `bin/vite.js`,
  prettier: `bin/prettier.cjs`, playwright: `@playwright/test/cli.js`).
- No hay `make` ni `gh`. Python local 3.14 en `.venv/` (raíz) con las dependencias de todos los
  servicios; las imágenes usan 3.12.
- La consola usa cp1252: evita imprimir caracteres fuera de Latin-1 (p. ej. `→`) en scripts
  Python que se ejecuten localmente.
