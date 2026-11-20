# ADR-001: FastAPI como framework de los microservicios

- **Estado:** aceptada
- **Fecha:** 2026-11-20
- **Iteración:** I0

## Contexto

El backend es un conjunto de microservicios Python (usuarios y billetera, orquestador, tres
juegos, auditoría, estadísticas, gateway y el mock de identidad). Se necesita validación
estricta de entradas (RNF-03), documentación OpenAPI para los contratos, E/S asíncrona para
las llamadas entre servicios y a PostgreSQL, y tipado completo verificable con `mypy --strict`.

## Decisión

Usar **FastAPI** (sobre Starlette y Pydantic v2) con **Uvicorn**, SQLAlchemy 2 asíncrono
(`asyncpg`), Alembic y `httpx.AsyncClient`. Cada servicio sigue la arquitectura en capas
`api → application → domain` con `infrastructure` implementando los puertos.

## Alternativas consideradas

| Opción | Motivo de descarte |
|---|---|
| Django + DRF | Monolítico por diseño; ORM síncrono y más peso por servicio. |
| Flask | Sin validación ni asincronía nativas; habría que ensamblar varias piezas. |
| Litestar | Comunidad y documentación menores para el equipo. |

## Consecuencias

- Pydantic valida tipo, longitud y rango en el borde de la API; el dominio permanece en
  Python puro y no importa FastAPI.
- OpenAPI se genera solo; los esquemas versionados viven en `contracts/`.
- Inyección de dependencias con `Depends` (y `Annotated`) en la capa `api`, sustituible en
  las pruebas con `app.dependency_overrides`.
- La documentación interactiva (`/docs`) se desactiva en `ENTORNO=produccion`.
