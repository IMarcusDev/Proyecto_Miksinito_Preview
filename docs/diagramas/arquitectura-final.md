# Arquitectura final

El navegador usa una sola entrada HTTPS. Caddy sirve la SPA y dirige `/api/*` al gateway. El gateway enruta por prefijo, valida el JWT y el rol, limita la tasa y propaga el identificador de la solicitud.

```mermaid
flowchart LR
  N[Navegador] -->|HTTPS| C[Caddy]
  C -->|SPA| F[Vue 3]
  C -->|/api| G[Gateway FastAPI]
  G --> U[Usuarios y billetera]
  G --> O[Orquestador]
  G --> A[Auditoría]
  G --> E[Estadísticas]
  U --> I[Identidad simulada]
  U --> M[SMTP / Mailpit]
  O --> U
  O --> J[Tragamonedas, ruleta y blackjack]
  U --> A
  O --> A
  E --> U
  E --> O
  U --> BU[(bd_usuarios)]
  O --> BJ[(bd_juegos)]
  A --> BA[(bd_auditoria)]
  E --> BA
```

- **Usuarios.** `persona` almacena la cédula y la fecha de nacimiento cifradas. `cedula_hash` tiene un índice único y permite detectar duplicados con HMAC. Una persona se vincula a su usuario, y la billetera se vincula a transacciones, límites y pausas. [ADR-006](../adr/ADR-006-cifrado-de-datos-personales.md)
- **Juegos.** El catálogo vincula un juego con sus versiones de configuración y reglas de pago. Una sesión agrupa partidas y cada partida tiene sus apuestas. La saga conserva fases, estado y clave de idempotencia. El motor se selecciona por `ruta_servicio`, y blackjack persiste el estado necesario para reanudar la mano. [ADR-009](../adr/ADR-009-reglas-y-estado-de-blackjack.md)
- **Auditoría y estadísticas.** La bitácora vincula tipos de evento y hashes consecutivos. Un trigger y los permisos SQL impiden modificar o borrar eventos. Estadísticas se conecta a la misma instancia de PostgreSQL con roles propios y consulta datos de usuarios y juegos por API. [ADR-003](../adr/ADR-003-tres-bases-postgresql.md)

Los modelos y las migraciones de cada servicio describen el esquema vigente. Las imágenes de UML y del DER en esta carpeta conservan el diseño de referencia anterior a los ADR de implementación.
