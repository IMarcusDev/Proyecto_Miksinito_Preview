# Acta de cierre: Iteración 0 (Fundaciones DevOps)

- **Fecha:** 2026-11-20
- **Rama:** `feature/i0-fundaciones` → `dev` → `test`
- **Versión:** `v0.0.1` (tag en `main`)
- **Participantes:** Marcos Escobar, Mateo Sosa

## Objetivo

Dejar listo el esqueleto en capas, la infraestructura con las tres bases y el pipeline de las
tres ramas, de modo que la I1 solo agregue funcionalidad. No incluye historias de usuario.

## Entregables

| # | Entregable | Estado |
|---|---|---|
| 1 | Monorepo con la estructura de la sección 8 | ✅ |
| 2 | Plantilla de microservicio en capas y 9 servicios generados (7 microservicios, gateway y mock) | ✅ |
| 3 | Docker Compose de desarrollo, pruebas y producción con 3 PostgreSQL y usuarios de privilegios mínimos | ✅ |
| 4 | Gateway: enrutamiento por prefijo, CORS, límite de tasa, `X-Request-ID`, JWT preparado, `/api/salud` | ✅ |
| 5 | Frontend Vue 3 con TS estricto, sistema de diseño del prototipo, guardias por rol y pantalla de estado | ✅ |
| 6 | Workflows `ci-dev`, `ci-test`, `cd-main` y `pre-commit` | ✅ escritos y validados con actionlint · ⚠️ sin ejecutar en GitHub (no hay remoto) |
| 7 | Ramas `dev` y `test`; `docs/devops/configuracion_github.md` | ✅ |
| 8 | ADR-001 a ADR-005 | ✅ |
| 9 | `CLAUDE.md`, `README.md` y `CONTRIBUTING.md` | ✅ |

## Pruebas ejecutadas (local, Docker 29.9, Python 3.14 / imágenes 3.12, Node 24)

| Nivel | Resultado |
|---|---|
| Unitarias y contrato de los 9 servicios Python | 461 en verde; cobertura del 94 % al 98 % (umbrales: 80 % y 70 %) |
| Integración de cada servicio con su base real | 8 en verde |
| Infraestructura: aislamiento y privilegios de BD | 30 en verde (8 accesos propios, 16 cruzados denegados, DDL denegado, auditoría sin UPDATE/DELETE) |
| Contrato sobre el stack desplegado | 9 en verde |
| API end-to-end por el gateway | 10 en verde (incluye el enrutamiento a cada servicio con JWT válido) |
| Frontend (Vitest) | 40 en verde; cobertura del 98,5 % (umbral 70 %) |
| E2E Playwright por HTTPS con Caddy, a 360 y 1366 px | 6 en verde |
| Calidad | ruff, ruff format, `mypy --strict`, ESLint, Prettier, vue-tsc y bandit sin hallazgos |
| Respaldo y restauración | Verificados; conservan los dueños de las tablas |

## KPI aplicables

En la I0 no hay operaciones de negocio: KPI-01 a KPI-04 y KPI-06/07 no aplican.
KPI-05 (cobertura) se cumple en todos los servicios y en el frontend. KPI-08 (p95 ≤ 2 s) se
medirá con Locust desde la I2; en el stack local, `/api/salud` responde en menos de 20 ms
por servicio.

## Métricas de entrega del pipeline

| Métrica | Valor |
|---|---|
| Despliegues a producción | 0 (pendiente de publicar el repositorio y aprobar `produccion`) |
| Tiempo desde el primer commit hasta `main` | Mismo día (2026-11-20), tras la confirmación del usuario |
| Pipelines fallidos | No aplica (sin ejecuciones remotas) |
| Fallos detectados y corregidos localmente | 1 (`pg_restore --no-owner`, ver `docs/devops/postmortem.md`) |

## Defectos y pendientes abiertos

1. Publicar el repositorio en GitHub, aplicar la protección de ramas y crear el entorno
   `produccion` (`docs/devops/configuracion_github.md`); luego, primera ejecución real de los
   pipelines.
2. Actualizar el diagrama de componentes con el API Gateway (ADR-002).
3. Activación progresiva en el pipeline: trigger de auditoría (I1), concurrencia y Locust (I2).

## Decisión del cliente académico

- [ ] Aceptada
- [ ] Aceptada con observaciones
- [ ] Rechazada

Observaciones:
