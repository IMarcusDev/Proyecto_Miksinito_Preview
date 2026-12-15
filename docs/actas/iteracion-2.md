# Acta de validación de la Iteración 2 · Hito H-03

- **Fecha** · 2026-12-15
- **Rama** · `feature/i2-orquestador`
- **Versión prevista** · `v0.2.0`

## Alcance implementado

HU-06 cubre RF-08 y RF-11. El orquestador registra la configuración vigente con cada partida y recupera las fases pendientes. La billetera debita primero las fichas promocionales, protege los saldos con bloqueo de fila y confirma el historial y los movimientos en la misma transacción. El límite diario inicial es de 2.000 fichas hasta las 00:00 de Ecuador. El servidor señala el 80 % y cierra las sesiones de juego tras 120 minutos.

El tragamonedas usa seis símbolos independientes equiprobables. Los triples de Q y J pagan 2× y el retorno teórico es del 126,85 %. Los premios mixtos se reparten en proporción a la apuesta, con redondeo hacia abajo de la parte promocional. La devolución restaura las cantidades originales por tipo de ficha. [ADR-007](../adr/ADR-007-probabilidades-tragamonedas.md) · [ADR-008](../adr/ADR-008-premios-de-apuestas-mixtas.md)

## Evidencia local

| Prueba | Resultado |
|---|---|
| PA-04 y PA-05 | Aprobadas por HTTPS a 360 y 1366 px. Tres 7 en una apuesta de 50 dejan 14.950 fichas desde 12.500. Las apuestas fuera del rango o sin saldo se rechazan. |
| CP-08 | Coinciden los pagos de las 216 combinaciones. La frecuencia de cada rodillo supera la prueba de chi-cuadrado. |
| CP-11 y CP-R03 | 100 apuestas simultáneas de 50 fichas sobre una cuenta dejan 40 partidas válidas, 0 saldos negativos y un historial conciliado. Se rechazan premio enviado por el cliente e identificador de sesión ajeno. |
| CP-R08 | Un juego determinista registrado en `bd_juegos` responde a través de IJuego sin cambios en el orquestador. |
| CP-R01 · KPI-08 | 1.000 de 1.000 partidas válidas con 50 jugadores y 0 errores. p95 de 5,0 s frente al máximo de 2 s. |
| Compensación | Al fallar IJuego después del débito se anula la partida y se restituyen las fichas de los dos tipos. |
| Restauración | Las tres copias se restauraron en bases separadas. Coincidieron 1.710 movimientos, 1.192 partidas y 4.143 eventos de auditoría con las bases de origen. |

## Estado de entrega

CP-R01 queda abierto por latencia. El pipeline de `main` incluye la prueba de carga con Locust y el perfil de monitoreo. Los pipelines de GitHub quedan pendientes de publicación. Durante las pruebas locales se usaron servicios Python en el host y PostgreSQL y Mailpit en Docker tras fallar una descarga de dependencias al construir las imágenes.

## Decisión del cliente académico

- [ ] Aceptada
- [ ] Aceptada con observaciones
- [ ] Rechazada
