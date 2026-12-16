# Casino Virtual (ELKSINITO)

Aplicación web SPA de casino con **fichas virtuales y dinero simulado** (sin dinero real):
tragamonedas, ruleta europea y blackjack, con verificación de edad, billetera, límites de juego
responsable, administración y auditoría inalterable.

Construcción y Evolución del Software, ESPE (NRC 36846). Equipo: Marcos Escobar y Mateo Sosa.
Metodología XP con iteraciones de dos semanas.

## Arquitectura

```
Navegador ─► Caddy (HTTPS) ─┬─ /      ─► SPA Vue 3
                            └─ /api/* ─► API Gateway ─┬─► ms-usuarios ───► bd_usuarios (PG #1)
                                                      ├─► ms-orquestador ─► bd_juegos  (PG #2)
                                                      │      └─► tragamonedas · ruleta · blackjack (IJuego)
                                                      ├─► ms-auditoria ──┐
                                                      └─► ms-estadisticas ┴► bd_auditoria (PG #3)
```

| Componente | Tecnología | Puerto |
|---|---|---|
| SPA | Vue 3, TypeScript, Pinia, Vue Router, Axios | 5173 (dev) |
| API Gateway | FastAPI | 8000 |
| Microservicios | FastAPI en capas, SQLAlchemy async, Alembic | 8001-8007 |
| Servicio de identidad simulado | FastAPI | 8009 |
| Bases de datos | 3 × PostgreSQL 16 | 5433, 5434, 5435 |
| Correo de desarrollo | Mailpit | 1025 (SMTP), 8025 (web) |
| Proxy HTTPS | Caddy | 443 |
| Monitoreo (perfil) | Prometheus, Grafana | 9090, 3000 |

Decisiones de arquitectura en [`docs/adr/`](docs/adr/). Requisitos y diagramas en
[`docs/requisitos/`](docs/requisitos/) y [`docs/diagramas/`](docs/diagramas/).
La [arquitectura final](docs/diagramas/arquitectura-final.md) documenta los servicios, el DER
vigente y las dependencias de despliegue.

## Puesta en marcha

Requisitos: Docker con Compose v2, Python 3.12 o superior, Node 22 o superior.

```bash
python -m pip install cryptography        # solo para generar los secretos
python scripts/generar_secretos.py        # crea .env y secretos/ (claves RS256)
docker compose up -d --build              # o: make up
scripts/esperar_salud.sh                  # espera a que /api/salud informe todo sano
```

- Aplicación: <https://localhost> (acepta el certificado local o ejecuta
  `docker compose exec caddy caddy trust`).
- Estado de los servicios: <https://localhost/estado>.
- Correos de activación: <http://localhost:8025> (Mailpit).
- Cuentas de prueba: el administrador y el auditor están en `.env` (`ADMIN_PRUEBA_*`,
  `AUDITOR_PRUEBA_*`); agrega su secreto TOTP a una app autenticadora. Para registrar
  jugadores usa las cédulas de `mocks/identidad/README.md`.
- Monitoreo: `docker compose --profile monitoreo up -d` → Grafana en <http://localhost:3000>.

## Pruebas

| Nivel | Comando |
|---|---|
| Unitarias + contrato de un servicio | `cd services/usuarios && pip install -e ".[dev]" && pytest -m "not integracion" --cov` |
| Frontend | `cd frontend && npm ci && npm run test:unit -- --run --coverage` |
| Stack de pruebas | `docker compose -f docker-compose.test.yml up -d --build --wait` |
| Integración, contrato y API | `pip install -r tests/requirements.txt && PRUEBAS_INTEGRACION=1 pytest` |
| E2E (Playwright) | `cd tests/e2e && npm ci && npx playwright install chromium && npx playwright test` |
| Todo (Linux/macOS o Git Bash con make) | `make lint test test-integracion test-api e2e` |

## Flujo de trabajo

`feature/iN-<tarea>` → PR a `dev` → PR a `test` → PR a `main` (con confirmación del cliente
académico) → tag `vX.Y.Z` e imágenes en GHCR. El despliegue se autoriza mediante una ejecución
manual desde `main`. Consulta la [guía de entrega y reversión](docs/devops/despliegue-reversion.md),
la [matriz de trazabilidad](docs/pruebas/matriz_trazabilidad.md) y el [acta de cierre](docs/actas/cierre.md).

## Operación

| Tarea | Comando |
|---|---|
| Respaldo de las tres bases | `scripts/respaldo.sh` |
| Restauración | `scripts/restaurar.sh respaldos/<fecha>` |
| Desplegar una versión publicada | `scripts/desplegar_produccion.sh v1.0.0` una vez publicada |
| Volver a la versión anterior | `scripts/revertir.sh` |
| Nuevo microservicio desde la plantilla | agregarlo a `scripts/servicios.toml` y `python scripts/generar_servicio.py <nombre>` |
