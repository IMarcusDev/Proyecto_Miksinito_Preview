# ADR-009 · Reparto y estado de blackjack

**Estado** · Aceptado en D-04.

Cada mano comienza con una baraja de 52 cartas barajada en el servidor. Dos blackjacks naturales empatan. Si la mano sigue abierta, el jugador ve solo la primera carta de la banca. La banca pide carta mientras suma menos de 17 y se planta con cualquier 17, incluido el 17 suave.

El orquestador guarda el mazo restante y las manos completas en `bd_juegos`. El servicio de blackjack recibe ese estado por la interfaz interna y devuelve una proyección pública con las cartas visibles. Cada acción comprueba la revisión de la mano. Reintentar una acción ya aplicada devuelve el estado actual de la partida sin repartir otra carta.

El pago de 3 a 2 de un natural acredita dos fichas y media por cada ficha apostada, incluida la devolución de la apuesta. Como la billetera maneja fichas enteras, una apuesta impar redondea la acreditación hacia abajo. Al abandonar la mano o cerrar la sesión con una mano abierta, la saga devuelve la apuesta en los tipos de ficha originales.
