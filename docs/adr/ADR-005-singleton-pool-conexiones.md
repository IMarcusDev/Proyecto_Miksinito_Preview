# ADR-005: Singleton del pool de conexiones, no de la conexión

- **Estado:** aceptada
- **Fecha:** 2026-11-20
- **Iteración:** I0

## Contexto

El patrón Singleton está exigido por el diseño. Aplicado ingenuamente a "la conexión a la base
de datos", una única conexión compartida mezclaría las transacciones de solicitudes
concurrentes: dos apuestas simultáneas sobre la misma billetera compartirían `BEGIN/COMMIT`,
rompiendo la atomicidad (RF-11, RN-16) y el `SELECT ... FOR UPDATE` (RNF-03).

## Decisión

Por proceso existe **una sola instancia** (con `functools.lru_cache`) de:

| Recurso | Módulo | Por qué es único |
|---|---|---|
| `Configuracion` (pydantic-settings) | `infrastructure/configuracion.py` | Lee el entorno una vez. |
| `AsyncEngine` + `async_sessionmaker` | `infrastructure/bd.py` | **Es el pool**: reutiliza conexiones físicas. |
| `httpx.AsyncClient` | `infrastructure/http.py` | Reutiliza conexiones keep-alive entre servicios. |

Cada solicitud obtiene **su propia `AsyncSession`** del pool con la dependencia
`obtener_sesion()`, y la cierra (devolviendo la conexión) al terminar. La unidad de trabajo de
cada caso de uso (compra, apuesta, premio, canje) es una transacción de esa sesión.

En el gateway, el cliente del proxy es otro singleton que **no** adjunta el token interno de
servicio.

## Verificación

`tests/unit/test_singletons.py` en cada servicio: motor y fábrica únicos, sesiones distintas
sobre el mismo motor, liberación del pool y del cliente al apagar (`lifespan`).

## Consecuencias

- `pool_size=10`, `max_overflow=5` y `pool_pre_ping=True` configurables por entorno; el
  `CONNECTION LIMIT` del usuario de BD (ADR-003) acota el total.
- Las pruebas reinician los singletons con `cache_clear()` para aislar la configuración.
