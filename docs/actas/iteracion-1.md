# Acta de cierre: Iteración 1 (Hito H-02)

- **Fecha:** 2026-11-20
- **Ramas:** `feature/i1-auditoria`, `feature/i1-usuarios`, `feature/i1-frontend` → `dev` → `test`
- **Versión:** `v0.1.0` (pendiente de la confirmación para `main`)
- **Participantes:** Marcos Escobar, Mateo Sosa
- **Decisión abierta resuelta:** D-01, cédula y fecha cifradas más hash para unicidad (ADR-006).

## Historias completadas

| Historia | Requisitos | Resultado |
|---|---|---|
| HU-01 Registro | RF-01, RF-02 | ✅ Validación en el orden de RF-02; identidad con timeout de 10 s y reintento en segundo plano; todo rechazo se audita. |
| HU-02 Activación | RF-03 | ✅ Código de 6 dígitos (hash con clave), 15 min, 5 intentos, reenvío; 150 promocionales una vez por cédula. |
| HU-03 Inicio de sesión | RF-04 | ✅ JWT RS256, bloqueo de 15 min al tercer intento, TOTP con enrolamiento para administrador y auditor, cierre a los 30 min de inactividad. |
| HU-04 Compra de fichas | RF-05 | ✅ Compra atómica con bloqueo de fila, comprobante, límite de 3 compras diarias hasta las 00:00 de Ecuador. |
| HU-05 Auditoría | RF-14 | ✅ Bitácora de solo inserción con hash encadenado, trigger y privilegios; consulta y verificación solo para el auditor. |

RNF cubiertos: RNF-02 (bcrypt, bloqueo, TOTP), RNF-04 (cifrado Fernet, cédula enmascarada,
consentimiento, HTTPS con Caddy) y RNF-05 (auditoría inalterable).

## Pruebas de aceptación

| PA | Escenario | Resultado |
|---|---|---|
| PA-01 | Aspirante de 20 años con cédula válida se registra y confirma el código | ✅ Cuenta activa con 150 promocionales; eventos de registro, código, activación, bono y acceso en la auditoría. |
| PA-02 | Aspirante de 17 años; cédula ya registrada | ✅ Rechazo con motivo y regla (RN-01 y RN-03) e intento auditado. |
| PA-03 | 12.500 fichas y 1 de 3 compras compra 2.500; variante con 3 de 3 | ✅ Saldo 15.000 y USD 250,00 en movimientos y auditoría; la variante queda bloqueada hasta las 00:00. |

Ejecutadas por API (`tests/api/test_i1_flujos.py`) y por la interfaz con Playwright a 360 y
1366 px por HTTPS (`tests/e2e/pruebas/i1-aceptacion.spec.ts`).

## Pruebas ejecutadas (local, stack de pruebas completo)

| Nivel | Resultado |
|---|---|
| Unitarias y contrato de los 9 servicios Python | 627 en verde. Cobertura: ms-usuarios 90,6 %, ms-auditoria 91,3 %, gateway 97,9 %, mock-identidad 98,2 % (umbrales 80 % y 70 %). |
| Integración de servicios con PostgreSQL real | 15 en verde (incluye 20 eventos concurrentes con cadena íntegra y la bitácora inmodificable incluso para el dueño de la tabla). |
| Transversales (infraestructura, contrato, API I0 e I1) | 61 en verde. |
| Frontend (Vitest) | 76 en verde; cobertura de líneas del 95 %. |
| E2E Playwright (humo I0 + aceptación I1, 360 y 1366 px) | 16 en verde. |
| Calidad | ruff, `mypy --strict`, ESLint, Prettier, vue-tsc, bandit y actionlint sin hallazgos. |
| Respaldo y restauración | ✅ Respaldo de las tres bases con datos de la iteración, restauración y nueva ejecución de las 61 pruebas transversales en verde. |

## KPI aplicables

| KPI | Resultado |
|---|---|
| KPI-01 Saldo = historial | 100 %: 6 compras concurrentes sobre la misma cuenta dejan exactamente 3 aceptadas y el saldo igual a la suma de las transacciones. |
| KPI-02 Operaciones críticas auditadas | 100 % de las operaciones de la iteración (registro aceptado o rechazado, código, activación, bono, acceso exitoso o fallido, bloqueo, compra y compra rechazada, cierre de sesión, consultas del auditor e intentos no autorizados). |
| KPI-05 Cobertura | Cumplida en todos los servicios y en el frontend. |
| KPI-03, KPI-04, KPI-06 a KPI-08 | No aplican en esta iteración (límites de juego, partidas y carga llegan en la I2 y la I4). |

## Defectos encontrados y corregidos durante la iteración

| Defecto | Detectado por | Corrección |
|---|---|---|
| La semilla de cuentas de prueba fallaba (`:fn` choca con `bindparams`) | Arranque del contenedor | `a05a2bc` |
| El gateway cortaba a los 5 s y el registro pendiente respondía 503 | Prueba API de identidad sin respuesta | `d8563ef` (timeout del proxy de 15 s) |
| `email-validator` rechaza el dominio `.local` de las cuentas de prueba | Prueba API con TOTP | `d6f85c5` |
| Desborde horizontal de 14 px del encabezado a 360 px | E2E de PA-03 (CP-R07) | `f1036d1` |

## Métricas de entrega

| Métrica | Valor |
|---|---|
| Commits de la iteración (sin merges) | 17 |
| Despliegues a producción | 0 (sin repositorio remoto todavía) |
| Pipelines remotos fallidos | No aplica |
| Tiempo medio de recuperación de los defectos locales | Menos de 15 min |

## Pendientes y observaciones

1. Publicar el repositorio en GitHub para ejecutar los pipelines reales (sigue pendiente desde la I0).
2. Actualizar el DER con los cambios de ADR-006 y el diagrama de componentes con el gateway (ADR-002).
3. Los límites configurables por el jugador (RF-07) llegan en la I4; en la I1 rige el valor por
   defecto de 3 compras diarias.
4. El caso de 17 años del mock (fecha 2009-08-15) cumple 18 el 2027-08-15.

## Decisión del cliente académico

- [ ] Aceptada
- [ ] Aceptada con observaciones
- [ ] Rechazada

Observaciones:
