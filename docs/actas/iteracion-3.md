# Acta de validación de la Iteración 3 · Hito H-04

- **Rama** · `feature/i3-ruleta-blackjack`
- **Versión de entrega prevista** · `v0.3.0`

## Alcance

- **HU-07 · RF-09.** La ruleta europea acepta pleno, docena, columna, color, paridad y mitades. El orquestador valida las selecciones antes del débito y conserva el pago de cada apuesta. En el caso de referencia se apostaron 25 fichas al 17 y 50 al negro. Con el 17 negro se acreditaron 1.000 fichas y el saldo neto aumentó 925.
- **HU-08 · RF-10.** Blackjack permite pedir carta, plantarse y abandonar la mano. El orquestador guarda el mazo y reanuda la mano abierta. Si se cierra la sesión durante la mano, la partida se anula y se devuelve la apuesta. La regla de naturales, la carta oculta de la banca y el redondeo de premios se documentaron en [ADR-009](../adr/ADR-009-reglas-y-estado-de-blackjack.md).
- **TI-13.** El lobby habilita J07 y J08 mediante el catálogo. Las partidas nuevas se liquidan con la saga de billetera y auditoría del orquestador.

## Evidencia local

| Prueba | Resultado |
|---|---|
| CP-09 y CP-10 | Aprobadas. Se validaron el cero y las frecuencias de ruleta, los naturales, el empate, las manos pasadas, la banca en 17 y la devolución por interrupción. |
| Pruebas transversales | 68 aprobadas sobre Docker y PostgreSQL, incluidas las de integración de ambos juegos. |
| Playwright | 24 aprobadas por HTTPS a 360 y 1366 px, incluida la regresión de PA-01 a PA-05. |
| Vitest | 80 aprobadas. Cobertura de líneas del 84,82 %. |
| Cobertura del orquestador | 82,33 % con el umbral del repositorio. |
| Respaldo y restauración | Se restauraron las tres bases en copias separadas. Coincidieron 155 movimientos, 119 partidas y 418 eventos de auditoría. |
| CP-R01 · Regresión de carga | 1.000 partidas de tragamonedas con 50 jugadores y cero fallos. El p95 local de 2,5 s supera el límite de 2 s. |

## Entrega

Quedan pendientes la integración remota y la publicación de `v0.3.0` con la confirmación del usuario para `main`.

## Decisión del cliente académico

- [ ] Aceptada
- [ ] Aceptada con observaciones
- [ ] Rechazada
