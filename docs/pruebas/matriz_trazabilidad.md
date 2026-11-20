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

## Iteraciones siguientes

| Iteración | Requisitos | Reglas | Pruebas de aceptación | Estado |
|---|---|---|---|---|
| I1 | RF-01 a RF-05, RF-14, RNF-02, RNF-04, RNF-05 | RN-01 a RN-09, RN-20, RN-21 | PA-01, PA-02, PA-03; CP-01 a CP-05, CP-14, CP-R02, CP-R04, CP-R05 | ⏳ |
| I2 | RF-08, RF-11, RNF-01, RNF-03, RNF-08 | RN-06, RN-10, RN-11, RN-14 a RN-16, RN-18 | PA-04, PA-05; CP-08, CP-11, CP-R01, CP-R03, CP-R08 | ⏳ |
| I3 | RF-09, RF-10 | RN-15, RN-16 | CP-09, CP-10 | ⏳ |
| I4 | RF-06, RF-07, RF-12, RF-13, RF-15, RF-17 | RN-09 a RN-13, RN-17 a RN-19, RN-21 | PA-06 a PA-09; CP-06, CP-07, CP-12, CP-13, CP-15, CP-17, CP-R07 | ⏳ |
