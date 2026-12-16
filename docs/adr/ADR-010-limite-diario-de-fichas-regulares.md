# ADR-010 · Límite diario de apuestas sobre fichas regulares

**Estado** · Aceptado en D-05.

El límite diario suma las fichas regulares que se debitan en las apuestas del jugador desde las 00:00 de Ecuador. Una apuesta mixta consume la parte regular después de usar el saldo promocional disponible. Los premios y las devoluciones se conservan como movimientos independientes. Al alcanzar el límite, se rechazan nuevas apuestas y compras hasta el siguiente día de Ecuador.

Las compras, las apuestas y los cambios de límites usan el bloqueo de fila de la billetera. Los aumentos rigen a las 24 horas de la solicitud y las reducciones rigen de inmediato. La consulta usa el historial existente, que conserva una fila por tipo de ficha para cada apuesta, sin migrar los movimientos históricos.
