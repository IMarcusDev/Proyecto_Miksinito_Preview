# ADR-006: Cédula y fecha de nacimiento cifradas, con hash para unicidad (D-01)

- **Estado:** aceptada (decisión D-01 confirmada por el equipo el 2026-11-20)
- **Fecha:** 2026-11-20
- **Iteración:** I1

## Contexto

El DER define `persona.cedula VARCHAR(10) UNIQUE` y `fecha_nacimiento DATE`, pero RNF-04 exige
cifrarlas en reposo. Un valor cifrado no cabe en `VARCHAR(10)` y, como el cifrado usa un vector
aleatorio, dos cifrados de la misma cédula son distintos: un `UNIQUE` sobre ellos no detecta
duplicados (RN-03) ni permite comprobar el bono una sola vez por cédula (RN-05).

## Decisión

Cambios al DER en `bd_usuarios`:

| Tabla | DER original | Implementación | Motivo |
|---|---|---|---|
| `persona` | `cedula VARCHAR(10) UNIQUE` | `cedula_cifrada TEXT` (Fernet) | Cifrado en reposo (RNF-04). |
| `persona` | (no existe) | `cedula_hash CHAR(64) UNIQUE` (HMAC-SHA256 con clave) | Duplicados (RN-03) y bono único (RN-05) sin descifrar. |
| `persona` | (no existe) | `cedula_ultimos4 CHAR(4)` | Mostrar la cédula enmascarada (`******5675`) en el panel sin descifrar. |
| `persona` | `fecha_nacimiento DATE` | `fecha_nacimiento_cifrada TEXT` (Fernet) | Cifrado en reposo (RNF-04). |
| `usuario` | (no existe) | `totp_secreto_cifrado TEXT NULL` (Fernet) | Segundo factor del administrador y del auditor (RNF-02). |
| `codigo_activacion` | `codigo_hash` | HMAC-SHA256 con clave y el `id_usuario` como contexto | Un millón de códigos posibles: sin clave, un hash simple se invierte por fuerza bruta. |

- **Claves:** `CLAVE_CIFRADO_DATOS` (Fernet, base64 de 32 bytes) y `CLAVE_HMAC`, solo por
  variables de entorno (generadas por `scripts/generar_secretos.py`). Perder la clave Fernet
  hace ilegibles los datos cifrados; respáldala fuera del repositorio.
- **Separación de dominios del HMAC:** `cedula:<valor>` y `codigo:<id_usuario>:<valor>`.
- La edad se valida antes de cifrar (RN-01); el reintento diferido de verificación descifra la
  cédula y la fecha solo dentro de ms-usuarios.

## Alternativas descartadas

| Opción | Motivo |
|---|---|
| `pgcrypto` en la base | La clave viaja en cada consulta SQL y puede quedar en los logs de PostgreSQL. |
| Mantener la cédula en claro | Incumple RNF-04 y CP-R04. |

## Consecuencias

- **Actualizar el DER y el diccionario de datos** con las columnas de la tabla anterior.
- CP-R04 se verifica inspeccionando `bd_usuarios` (`tests/api/test_i1_flujos.py`): ni la cédula
  ni la fecha aparecen en claro.
- Rotar `CLAVE_HMAC` exige recalcular `cedula_hash` (script de mantenimiento futuro).
