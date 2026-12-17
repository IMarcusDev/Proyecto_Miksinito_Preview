# Acta de validación de la Iteración 4 · Hito H-05

- **Rama** · `feature/i4-juego-responsable`
- **Versión prevista** · `v0.4.0`

## Alcance

- **HU-09 · RF-07.** Límites de compras, apuesta regular y tiempo de sesión. Las reducciones son inmediatas, los aumentos esperan 24 horas y el consumo diario se reinicia a las 00:00 de Ecuador. El jugador puede activar pausas irrevocables de 24 horas, 7 días o 30 días. [ADR-010](../adr/ADR-010-limite-diario-de-fichas-regulares.md).
- **HU-10 · RF-06.** Canje idempotente desde 100 fichas regulares, a USD 0,10 simulados por ficha, con comprobante y registro en la bitácora. El orquestador serializa el canje con el inicio de apuestas y comprueba que no haya partidas en curso.
- **HU-11 · RF-12 y RF-13.** Búsqueda con cédula enmascarada, cambio de estado con motivo y revocación persistente de tokens al suspender. El catálogo publica reglas nuevas por versión y cada partida conserva su configuración original.
- **HU-12 · RF-15.** Resúmenes por período de hoy, 7 o 30 días para administrador y auditor. Los indicadores se obtienen por interfaces internas de usuarios y orquestador.
- **HU-13 · RF-17.** Filtros por usuario, tipo de evento y fechas, exportaciones CSV y PDF, observaciones vinculadas al evento original y verificación de la cadena. Los intentos de modificar la bitácora o de suspender una cuenta sin permiso quedan auditados.

## Evidencia local

| Prueba | Resultado |
|---|---|
| PA-06 | Canje de 5.000 sobre 14.800 fichas regulares. Saldo final de 9.800, comprobante de USD 500,00 y saldo promocional conservado. |
| PA-07 | Alerta al apostar 1.600 fichas regulares y rechazo después de consumir 2.000. También se probó la pausa y el aumento diferido. |
| PA-08 | La suspensión revoca el token anterior incluso tras reactivar. La configuración del juego obtiene una versión nueva y el jugador recibe los nuevos valores en el catálogo. |
| PA-09 | El reporte incluye los eventos del filtro y la bitácora conserva su integridad al registrar observaciones e intentos no autorizados. |
| Pruebas transversales | 72 aprobadas en Docker y PostgreSQL. En la prueba concurrente se aceptaron 40 de 100 apuestas de 50 fichas regulares, con 2.000 fichas computadas y saldo conciliado. |
| Playwright · CP-R07 | 36 pruebas por HTTPS. Las pantallas de Iteración 4 se ejecutaron a 360, 1366 y 1920 px. |
| Vitest | 87 pruebas, 86,15 % de líneas y 82,30 % de ramas. |
| Cobertura de servicios modificados | Billetera y usuarios 80,01 %, orquestador 80,92 %, auditoría 81,60 %, estadísticas 92,40 % y gateway 95,02 %. |
| Respaldo y restauración | Coincidieron los recuentos de 2.249 movimientos, 1.460 partidas y 5.594 eventos entre las bases originales y sus copias temporales. |
| CP-R01 · Carga | 1.000 apuestas con 50 jugadores y cero fallos. El p95 local final fue 2,8 s, por encima del objetivo de 2 s. |

## Entrega

El [PR #11](https://github.com/IMarcusDev/Proyecto_Miksinito_Preview/pull/11) se abrió como borrador hacia `dev`. Quedan pendientes la validación del umbral de rendimiento y la entrega por `test` y `main`, con confirmación previa para publicar `v0.4.0`.

## Decisión del cliente académico

- [ ] Aceptada
- [ ] Aceptada con observaciones
- [ ] Rechazada
