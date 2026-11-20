# Contratos de las interfaces

Esquemas versionados (JSON Schema 2020-12 / OpenAPI) de las interfaces entre servicios.
Las pruebas `tests/contract/` de cada servicio validan que sus respuestas los cumplan.

| Carpeta | Interfaz | Realizada por | Iteración |
|---|---|---|---|
| `comun/` | `/salud` y formato de error | Todos los servicios y el gateway | I0 |
| `usuarios/` | IUsuarios | ms-usuarios | I1 |
| `auditoria/` | IAuditoria | ms-auditoria | I1 |
| `juego/` | IJuego | tragamonedas, ruleta, blackjack | I2-I3 |
| `orquestador/` | IOrquestadorJuegos | ms-orquestador | I2 |
| `estadisticas/` | IEstadisticas | ms-estadisticas | I4 |
| `identidad/` | IVerificacionIdentidad | mock-identidad | I1 |

Regla: un cambio incompatible en un contrato exige una nueva versión del esquema y la
actualización de todos los consumidores en el mismo PR.
