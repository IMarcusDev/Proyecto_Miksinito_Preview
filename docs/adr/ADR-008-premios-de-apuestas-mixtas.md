# ADR-008 · Reparto de premios de apuestas mixtas

**Estado:** Aceptado. El usuario confirmó D-03 para la Iteración 2.

El débito consume primero las fichas promocionales. Si se apuesta con ambos tipos de ficha, el premio promocional se calcula con `premio × fichas_promocionales_apostadas // fichas_totales_apostadas`. La división entera redondea hacia abajo y la parte regular recibe el resto. Así se acredita siempre exactamente el premio calculado por el juego, incluso si la proporción produce una fracción de ficha.

Por ejemplo, una apuesta de 10 fichas que consume 3 promocionales y obtiene un premio de 101 acredita 30 promocionales y 71 regulares. Una devolución por anulación repone las cantidades originales de cada tipo.

La billetera obtiene el reparto del débito guardado con `id_partida`. Registra cada tipo de ficha como un movimiento independiente dentro de la misma transacción y conserva iguales los resultados de un reintento. La clave de unicidad incluye la partida, el tipo de transacción y el tipo de ficha.
