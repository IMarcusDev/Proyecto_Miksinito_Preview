# ADR-007 · Probabilidades del tragamonedas

**Estado:** Aceptado. El usuario confirmó D-02 y la distribución equiprobable de la versión inicial.

**Alcance:** HU-06, RF-08 y RN-15.

El prompt fija los pagos de tres 7, tres BAR, tres A o K, dos símbolos iguales y ningún símbolo repetido. D-02 define la probabilidad de cada símbolo y el pago de los triples de Q y J.

La propuesta del prompt usa tres rodillos independientes con seis símbolos equiprobables (`7`, `BAR`, `A`, `K`, `Q` y `J`). Cada triple de Q o J acredita dos veces la apuesta. Los pagos de la tabla ya expresan el total acreditado.

| Resultado | Combinaciones ordenadas | Acreditación por ficha apostada |
| --- | ---: | ---: |
| Tres 7 | 1 | 50 |
| Tres BAR | 1 | 20 |
| Tres A o tres K | 2 | 10 |
| Tres Q o tres J | 2 | 2 |
| Exactamente dos símbolos iguales | 90 | 2 |
| Tres símbolos distintos | 120 | 0 |

Hay `6³ = 216` combinaciones equiprobables. Se cuentan `6 × 5 × 3 = 90` pares exactos al elegir el símbolo repetido, el símbolo distinto y la posición de este último. El retorno teórico es `(50 + 20 + 2 × 10 + 2 × 2 + 90 × 2) / 216 = 126,85 %`. En promedio, el juego acredita 126,85 fichas por cada 100 fichas apostadas con esta distribución.

La distribución que se confirme debe quedar asociada a la versión de la configuración de la partida (RN-18). CP-08 comprobará los multiplicadores y la frecuencia de símbolos frente a dicha distribución.
