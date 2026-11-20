# ADR-004: Estrategia de ramas y CI/CD con GitHub Actions

- **Estado:** aceptada
- **Fecha:** 2026-11-20
- **Iteración:** I0

## Contexto

El proceso es XP con iteraciones de dos semanas, integración continua real y promoción de los
cambios por ambientes. Producción es un entorno local levantado con las imágenes publicadas.

## Decisión

### Ramas

`feature/iN-<tarea>` → `dev` → `test` → `main`, siempre por PR y con el pipeline de la rama en
verde. Sin push directo ni `--force` sobre `dev`, `test` y `main` (protección de ramas y
hook `no-commit-to-branch`). La fusión `test → main` requiere confirmación del cliente
académico; cada iteración se etiqueta en `main` (`v0.N.0`, `v1.0.0` al cierre).

### Pipelines

| Workflow | Disparador | Alcance |
|---|---|---|
| `ci-dev.yml` | push a `feature/**`, PR a `dev` | Commits convencionales, gitleaks, calidad y unitarias **solo de lo cambiado** (`dorny/paths-filter`), `docker build`. |
| `ci-test.yml` | PR a `test`, push a `test` | Todo el monorepo; stack de pruebas; integración, contrato, API, E2E de la iteración; bandit, pip-audit, npm audit, trivy fs. |
| `cd-main.yml` | PR a `main` | Regresión completa (reutiliza `ci-test.yml` con todas las E2E), imágenes y Trivy. |
| `cd-main.yml` | push a `main` | GHCR (`sha-<commit>` y `X.Y.Z`), tag y Release (git-cliff), despliegue al entorno `produccion` con revisores requeridos y pruebas de humo. |

- Flujos reutilizables `_python.yml` y `_frontend.yml`: un solo lugar para los pasos de calidad.
- El catálogo de servicios del pipeline sale de `scripts/servicios.toml` (misma fuente que el
  generador de servicios).
- La versión publicada se toma del archivo `VERSION`; si el tag ya existe no se publica otro.

## Consecuencias

- Un fallo detiene el pipeline: la prioridad del equipo es arreglar la construcción.
- La entrega es **continua con aprobación manual** (entrega, no despliegue continuo).
- Se activan por iteración: concurrencia de la billetera en `test` (I2), Locust en `main` (I2)
  y la verificación del trigger de auditoría (I1).
