# Matriz de trazabilidad: requisito → regla → prueba → archivo

Se actualiza al cerrar cada iteración. Estado: ✅ automatizada y en verde · ⏳ planificada.

## Iteración 0: fundaciones

| Requisito / decisión | Regla | Prueba | Archivo | Estado |
|---|---|---|---|---|
| Arquitectura de microservicios en capas (sección 4.3) | — | Calidad, `mypy --strict` y unitarias de la plantilla en los 9 servicios | `services/*/tests/unit/`, `gateway/tests/unit/`, `mocks/identidad/tests/unit/` | ✅ |
| `/salud` responde 200 con la BD conectada | RNF-08 | `test_salud_informa_la_base_de_datos_conectada` (BD real) | `services/{usuarios,orquestador,auditoria,estadisticas}/tests/integration/test_bd_real.py` | ✅ |
| Formato común de error con la regla | Sección 2.4 | `test_error_de_dominio_se_traduce_a_http`, `test_rechazo_por_regla_indica_la_regla` | `*/tests/unit/test_errores.py` | ✅ |
| Contrato común (`/salud`, error) | — | `test_salud_cumple_el_contrato`, `test_salud_y_error_cumplen_el_contrato` | `*/tests/contract/`, `tests/contrato/test_salud_servicios.py` | ✅ |
| Singleton del pool, no de la conexión | RN-16, RNF-03 | `test_cada_solicitud_obtiene_su_propia_sesion_del_pool` | `*/tests/unit/test_singletons.py` | ✅ |
| JWT RS256 y control por rol (preparado) | RNF-03, RN-21 | `test_token_rechazado`, `test_endpoint_protegido_rechaza_otro_rol` | `*/tests/unit/test_seguridad.py` | ✅ |
| El gateway enruta a cada servicio | ADR-002 | `test_cada_prefijo_se_enruta_a_su_servicio`, `test_el_gateway_llega_a_cada_servicio` | `gateway/tests/unit/test_enrutamiento.py`, `tests/api/test_gateway_stack.py` | ✅ |
| `X-Request-ID` propagado | Sección 7.5 | `test_reenvia_metodo_ruta_consulta_y_cuerpo`, `test_el_gateway_propaga_el_id_de_solicitud` | `gateway/tests/unit/test_proxy.py`, `tests/api/` | ✅ |
| El navegador no suplanta a un servicio | RNF-03 | `test_elimina_el_token_interno_enviado_por_el_navegador` | `gateway/tests/unit/test_proxy.py` | ✅ |
| Cada servicio solo se conecta a su base | ADR-003 | `test_ninguna_credencial_accede_a_otra_base` (16 combinaciones) | `tests/infra/test_aislamiento_bd.py` | ✅ |
| Auditoría sin `UPDATE`/`DELETE` (privilegios) | RN-20, RNF-05 | `test_auditoria_solo_inserta_y_lee_nunca_modifica_ni_borra` | `tests/infra/test_aislamiento_bd.py` | ✅ |
| Guardias por rol y estado de cuenta | Apéndice E, RN-04 | `resolverAcceso` (8 casos) | `frontend/src/router/__tests__/guardias.spec.ts` | ✅ |
| La SPA solo habla con el gateway | RNF-03 | `apunta al gateway y envía un X-Request-ID` | `frontend/src/services/__tests__/http.spec.ts` | ✅ |
| Pantallas sin desborde (base) | CP-R07 | `la pantalla de estado muestra los ocho servicios operativos` (360 y 1366 px) | `tests/e2e/pruebas/humo.spec.ts` | ✅ |

## Iteración 1: registro, acceso, compra de fichas y auditoría

| Requisito | Reglas | Prueba (CP / PA) | Archivos | Estado |
|---|---|---|---|---|
| RF-01 Registrar jugador | RN-01, RNF-04 | CP-01: registro pendiente; sin consentimiento no se registra | `services/usuarios/tests/unit/test_casos_de_uso.py` (`test_pa01_cp01_*`, `test_cp01_*`), `frontend/src/views/__tests__/vistas-i1.spec.ts` | ✅ |
| RF-02 Verificar identidad y edad | RN-01, RN-02, RN-03 | CP-02: 17 años, cédula inválida, duplicada, identidad sin respuesta | `test_dominio.py` (`test_rn02_*`, `test_rn01_*`), `test_casos_de_uso.py` (`test_pa02_*`, `test_cp02_*`), `tests/api/test_i1_flujos.py` | ✅ |
| RF-03 Activar la cuenta | RN-04, RN-05 | CP-03: código correcto, vencido, 5 intentos, reenvío; bono único por cédula | `test_casos_de_uso.py` (`test_cp03_*`, `test_rn04_*`, `test_rn05_*`), `tests/api/test_i1_flujos.py::test_cp03_*` | ✅ |
| RF-04 Autenticar | RNF-02 | CP-04: acceso; bloqueo de 15 min al tercer intento; TOTP | `test_casos_de_uso.py` (`test_cp04_*`, `test_rnf02_*`), `tests/api/test_i1_flujos.py` | ✅ |
| RF-05 Comprar fichas | RN-07, RN-08, RN-09 | CP-05 y PA-03: 12.500 + 2.500 = 15.000, USD 250,00; cuarta compra bloqueada hasta las 00:00 | `test_dominio.py` (`test_rn07_*`, `test_rn08_*`, `test_rn09_*`), `test_casos_de_uso.py` (`test_pa03_*`), `tests/api/test_i1_flujos.py::test_pa03_*`, `tests/e2e/pruebas/i1-aceptacion.spec.ts` | ✅ |
| RF-14 Auditoría | RN-20 | CP-14: cada operación crítica con usuario, fecha, IP y detalle; si la auditoría falla, la operación se revierte | `services/auditoria/tests/unit/test_bitacora.py`, `test_casos_de_uso.py::test_rf14_*`, `test_adaptadores.py::test_rf14_*` | ✅ |
| RNF-02 Seguridad (autenticación) | — | CP-R02: fuerza bruta y 0 contraseñas en claro | `tests/api/test_i1_flujos.py::test_cpr02_*`, `test_adaptadores.py::test_cpr02_*` | ✅ |
| RNF-04 Privacidad | — | CP-R04: cédula y fecha cifradas en la BD; enmascaradas en la API | `tests/api/test_i1_flujos.py::test_cpr04_*`, `test_adaptadores.py::test_cpr04_*` | ✅ |
| RNF-05 Auditabilidad | RN-20, RN-21 | CP-R05: sin UPDATE/DELETE/TRUNCATE desde la app ni desde el dueño (trigger); intento de otro rol rechazado y auditado; cadena íntegra | `services/auditoria/tests/integration/test_bitacora_real.py`, `test_api_eventos.py`, `tests/api/test_i1_flujos.py::test_cpr05_*` | ✅ |
| KPI-01 Saldo = historial | RN-16 (base) | Compras concurrentes respetan el límite y el saldo coincide con las transacciones | `tests/api/test_i1_flujos.py::test_kpi01_*`, `test_casos_de_uso.py::test_kpi01_*` | ✅ |
| PA-01 a PA-03 por la interfaz | — | E2E Playwright a 360 y 1366 px | `tests/e2e/pruebas/i1-aceptacion.spec.ts` | ✅ |

## Iteración 2: tragamonedas y saldo

| Requisito | Reglas | Prueba | Archivos | Estado |
|---|---|---|---|---|
| RF-08 Jugar tragamonedas | RN-14, RN-15, RN-18, D-02 | CP-08, pagos de las 216 combinaciones y chi-cuadrado por rodillo | `services/tragamonedas/tests/unit/test_rodillos.py`, `services/tragamonedas/tests/contract/test_ijuego.py` | ✅ |
| RF-11 Actualizar saldo e historial | RN-06, RN-16, D-03 | PA-04, tres 7 dejan un saldo de 14.950 y movimientos de −50 y +2.500 | `tests/e2e/pruebas/i2-aceptacion.spec.ts`, `tests/api/test_i2_apuestas.py` | ✅ |
| RNF-03 Integridad de apuestas | RN-10, RN-11, RN-14, RN-16 | PA-05, CP-11 y CP-R03, 100 apuestas, saldo conciliado, campos y sesión ajena rechazados | `tests/api/test_i2_apuestas.py`, `tests/e2e/pruebas/i2-aceptacion.spec.ts` | ✅ |
| Compensación de partida | RN-16 | Interrupción tras el débito anula la partida y devuelve ambos tipos de ficha | `tests/api/test_i2_apuestas.py`, `services/orquestador/tests/unit/test_partidas.py` | ✅ |
| RNF-08 Extender el catálogo | RN-18 | CP-R08, juego de prueba registrado sin modificar el orquestador | `tests/api/test_i2_apuestas.py` | ✅ |
| RNF-01 Rendimiento | KPI-08 | CP-R01, 50 jugadores y 20 partidas por cuenta con p95 ≤ 2 s | `tests/carga/locustfile.py`, `.github/workflows/cd-main.yml` | ✅ I4 en GitHub, 1.000 apuestas, cero fallos y p95 de 2.000 ms |

## Iteración 3: ruleta europea y blackjack

| Requisito | Reglas | Prueba | Archivos | Estado |
|---|---|---|---|---|
| RF-09 Jugar ruleta europea | RN-14 a RN-16 | CP-09, frecuencia de los 37 números, caso del cero y pagos por apuesta | `services/ruleta/tests/unit/test_ruleta.py`, `tests/api/test_i3_ruleta.py` | ✅ |
| RF-10 Jugar blackjack | RN-14 a RN-16, D-04 | CP-10, naturales, empate, mano pasada, banca en 17, carta oculta y devolución por cierre de sesión | `services/blackjack/tests/unit/test_manos.py`, `tests/api/test_i3_blackjack.py` | ✅ |
| RF-11 Actualizar saldo e historial | RN-06, RN-16, RN-18 | Reintentos de una misma partida y revisión de mano, liquidación de varias apuestas y rechazo de revisiones obsoletas | `services/orquestador/tests/unit/test_partidas.py`, `tests/api/test_i3_*.py` | ✅ |
| J07 Ruleta y J08 Blackjack | RF-09, RF-10 | Partidas completas y actualización del saldo por HTTPS a 360 y 1366 px | `tests/e2e/pruebas/i3-*.spec.ts` | ✅ |

## Iteración 4 · Juego responsable, administración y auditoría

| Requisito | Regla | Prueba | Evidencia |
|---|---|---|---|
| RF-06 · Canje | RN-07 | CP-06, PA-06, canje idempotente y partida en curso | `tests/api/test_i4_juego_responsable.py`, `tests/api/test_i3_blackjack.py`, `tests/e2e/pruebas/i4-aceptacion.spec.ts` |
| RF-07 · Límites y pausa | RN-10 a RN-13, D-05 | CP-07, PA-07, reducción, aumento diferido, pausa y concurrencia | `tests/api/test_i4_juego_responsable.py`, `tests/api/test_i2_apuestas.py`, `tests/e2e/pruebas/i4-aceptacion.spec.ts` |
| RF-12 y RF-13 · Administración | RN-18, RN-19 | CP-12, CP-13, PA-08, cédula enmascarada, suspensión y nueva versión | `tests/api/test_i4_gestion.py`, `services/orquestador/tests/unit/test_partidas.py` |
| RF-15 · Estadísticas | — | CP-15, agregados y permisos por período | `tests/api/test_i4_gestion.py`, `frontend/src/views/__tests__/vistas-i4.spec.ts` |
| RF-17 · Auditoría | RN-20, RN-21 | CP-17, PA-09, filtros, observaciones, exportaciones e intentos denegados | `tests/api/test_i4_gestion.py`, `services/auditoria/tests/unit/test_api_eventos.py` |
| RNF-07 · Compatibilidad | — | CP-R07, pantallas de la iteración a 360, 1366 y 1920 px | `tests/e2e/pruebas/i4-aceptacion.spec.ts` |

## Cierre · TI-19

| Control | Verificación de la candidata | Evidencia |
|---|---|---|
| Regresión PA-01 a PA-09 y cobertura | Suite completa, incluyendo API, Playwright y umbrales por servicio | `.github/workflows/ci-test.yml`, [acta de cierre](../actas/cierre.md) |
| CP-R01 / KPI-08 | 50 jugadores, 1.000 apuestas, cero fallos y p95 ≤ 2 s | `tests/carga/locustfile.py` |
| Respaldo y restauración | SHA-256 de los dumps y comparación de filas de transacciones, partidas y auditoría en un stack desechable | `scripts/verificar_restauracion_pruebas.sh` |
| RNF-05 / CP-R05 | Restricciones SQL y verificación de integridad por HTTPS con el auditor tras restaurar | `services/auditoria/tests/integration/test_bitacora_real.py`, `tests/api/humo_entrega.py --restauracion` |
| Revisión de seguridad | Gitleaks, Bandit, pip-audit, npm audit y Trivy | `.github/workflows/ci-test.yml`, `.github/workflows/cd-main.yml` |
| Publicación y humo | Versión publicada desde main y humo de salud, registro, activación, sesión, compra y partida por HTTPS en un runner | `.github/workflows/cd-main.yml`, `tests/api/humo_entrega.py` |
