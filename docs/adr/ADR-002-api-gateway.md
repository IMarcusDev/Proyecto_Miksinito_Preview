# ADR-002: API Gateway dedicado como único punto de entrada de la SPA

- **Estado:** aceptada
- **Fecha:** 2026-11-20
- **Iteración:** I0

## Contexto

La SPA necesita consumir cuatro microservicios (usuarios/billetera, orquestador, auditoría y
estadísticas). Exponerlos directamente obligaría a repetir CORS, límite de tasa, validación del
JWT y trazabilidad en cada uno, y filtraría la topología interna al navegador.

## Decisión

Un servicio **`gateway`** (FastAPI, puerto 8000) es el único destino de la SPA (`/api/*`):

| Prefijo público | Servicio | Ruta reenviada |
|---|---|---|
| `/api/usuarios/...` | ms-usuarios | `/usuarios/...` |
| `/api/billetera/...` | ms-usuarios | `/billetera/...` |
| `/api/juegos/...` | ms-orquestador | `/juegos/...` |
| `/api/auditoria/...` | ms-auditoria | `/auditoria/...` |
| `/api/estadisticas/...` | ms-estadisticas | `/estadisticas/...` |

Cada microservicio publica sus endpoints bajo su propio prefijo, de modo que el gateway solo
quita `/api`. Responsabilidades del gateway:

1. **Autenticación:** valida firma RS256, emisor y expiración del JWT. Las rutas son privadas
   por defecto; las públicas (registro, activación, inicio de sesión, tabla de pagos) se
   declaran explícitamente en `RUTAS_PUBLICAS` (I1).
2. **CORS** restringido a los orígenes de la SPA y **límite de tasa** por IP.
3. **`X-Request-ID`**: lo genera (o acepta si es seguro) y lo propaga; descarta los
   `X-Forwarded-*` y el `X-Token-Servicio` enviados por el cliente.
4. **`/api/salud`**: salud agregada de los ocho servicios (pantalla de estado y despliegue).

Los juegos **no** se publican: solo el orquestador los invoca (IJuego).

## Consecuencias

- **Defensa en profundidad:** cada microservicio vuelve a validar el JWT y comprueba rol y
  pertenencia del recurso; el gateway no inyecta cabeceras de identidad.
- El gateway es un punto único de falla; mitigado con `restart: unless-stopped`,
  `HEALTHCHECK` y su ausencia de estado (puede escalar horizontalmente; el límite de tasa
  en memoria se movería a Redis si hubiera varias réplicas).
- **El diagrama de componentes debe actualizarse** para mostrar el componente API Gateway
  entre la SPA y las interfaces IUsuarios, IOrquestadorJuegos, IAuditoria e IEstadisticas.
