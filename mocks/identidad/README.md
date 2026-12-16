# mock-identidad

Servicio simulado de verificación de identidad (IVerificacionIdentidad, SUP-03). Puerto 8009.
No consulta el Registro Civil real (fuera de alcance).

`POST /identidad/verificaciones` con `{"cedula": "...", "fecha_nacimiento": "AAAA-MM-DD"}`
responde `{"coincide": bool, "motivo": null | "NO_ENCONTRADA" | "FECHA_NO_COINCIDE"}`.

| Cédula | Caso | Fecha registrada |
|---|---|---|
| 1712345675 | Ana Torres, 20 años (PA-01) | 2006-05-14 |
| 1723456784 | Aspirante de 17 años (PA-02; ms-usuarios lo rechaza antes por edad) | 2009-08-15 |
| 1734567892 | No coincide (envía otra fecha) | 1990-01-01 |
| 1745678902 | **No responde a tiempo**: tarda `RETARDO_SIN_RESPUESTA_SEGUNDOS` (15 s) | — |
| 1756789010 | Adulto para el caso de cédula duplicada | 1985-03-20 |
| 1103551113 | Administrador de prueba | 1984-02-10 |
| 1700000001 | Auditor de prueba | 1979-07-23 |

**Población sintética:** toda cédula válida de Guayas (prefijo `09`) se confirma con la fecha
enviada, para pruebas E2E repetibles y de carga. Cualquier otra cédula responde
`NO_ENCONTRADA`.

> La persona de 17 años cumple 18 el 2027-08-15: a partir de esa fecha, cambia su fecha en el
> catálogo y en las pruebas para conservar el caso.
