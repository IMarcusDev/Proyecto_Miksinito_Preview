# Plan de commits para migrar Casino Virtual

Marcos Escobar y Mateo Sosa tendrán **20 commits cada uno**, con el mismo número en cada iteración. Marcos crea y publica el primer commit real del repositorio. Desde esa base, ambos pueden preparar en paralelo el resto de I0 y las iteraciones siguientes. El inventario asigna cada ruta a una sola persona dentro de cada iteración y reserva los archivos compartidos, como el router y los workflows, para un único responsable por ronda.

[Inventario por commit y ruta](Inventario_commits_migracion.csv)

[Comandos de PowerShell para los 40 commits](Comandos_commits_migracion.md) · [Títulos, textos y comandos de los 10 PR](Pull_requests_migracion.md)

## Puntos de corte

| Iteración | Snapshot que se copia | Marcos | Mateo |
|---|---|---:|---:|
| I0 · Fundaciones DevOps | `dc2f4a0365c8d68894b95199e5f3803a1ce770d6` | 5 | 5 |
| I1 · Registro, acceso, compra y auditoría | `6b955737ac02123cc3098ee4c0f549b8f1829527` | 4 | 4 |
| I2 · Orquestador y tragamonedas | `4628cbbd85a83653d43d940251ecfd5c9e991241` | 4 | 4 |
| I3 · Ruleta y blackjack | `c711c6fff7df91bc4ad7bcab14399a3927e6096a` | 3 | 3 |
| I4 · Juego responsable, gestión y estabilización | `cb120043ce840ccc3f06c779492a153b5ba9940a` | 4 | 4 |
| **Total** | | **20** | **20** |

I0 parte de un repositorio vacío y comienza con `I0-M1`. Los snapshots de I1 a I4 están disponibles en el historial de `main` del repositorio anterior. Se basan en los cierres históricos `2d4b57d`, `a3a871c`, `17766ed` y `23c7a09`, con las correcciones de compatibilidad incorporadas durante I0 en el repositorio nuevo.

Los snapshots conservan el prefijo de GHCR, las etiquetas OCI, el despliegue manual, el pin de Trivy, los puertos dinámicos de pruebas y el nginx ya usado en I0. El filtro E2E elige la iteración correspondiente. I1 incorpora el ajuste de Bandit para las dos direcciones que representan un cliente sin IP disponible. Desde I2, CP-R01 conserva su carga y el límite de 2.000 ms.

El alcance comprende **639 rutas** del proyecto versionado en `casino-virtual/`. Las rutas de esa carpeta pasan directamente a la raíz del nuevo repositorio. Los materiales de trabajo externos, incluidos `Anexos/`, `Prototipo_v2/`, el taller y los prompts, quedan fuera. También se omiten las copias versionadas `docs/requisitos/Grupo6_Taller2_1.docx` y `PROMPT_DESARROLLO.md`. Se conservan los requisitos en Markdown y las imágenes de referencia propias del proyecto en `docs/diagramas/` y `docs/prototipo/`.

## I0 · Fundaciones DevOps

| Marcos Escobar | Mateo Sosa |
|---|---|
| **I0-M1** Inicialización real con README, versión y reglas de Git y EditorConfig. | **I0-T1** Requisitos en Markdown y diagramas del proyecto. |
| **I0-M2** Gateway y mock de identidad, con sus pruebas base. | **I0-T2** Bases de tragamonedas, ruleta, blackjack y estadísticas. |
| **I0-M3** Compose, Caddy, PostgreSQL, observabilidad y scripts de operación. | **I0-T3** Aplicación Vue y pantalla de estado. |
| **I0-M4** Contratos comunes y pruebas transversales y de humo. | **I0-T4** Workflows, validadores de commits y configuración de desarrollo. |
| **I0-M5** Plantilla, generador, catálogo de servicios y bases de usuarios, orquestación y auditoría. | **I0-T5** Guías, ADR iniciales, imágenes de referencia del prototipo y acta de I0. |

`I0-M1` usa el mensaje `chore(repo): inicializar el monorepo casino virtual` y registra `.editorconfig`, `.gitattributes`, `.gitignore`, `README.md` y `VERSION`. Marcos publica `dev`, `test` y `main` desde ese primer commit. El resto de I0 se prepara en las dos ramas personales. Marcos concentra el stack y Mateo sus workflows. Revisen ambos juntos antes de ejecutar la validación de CI.

## I1 · Registro, acceso, compra y auditoría

| Marcos Escobar | Mateo Sosa |
|---|---|
| **I1-M1** Dominio, casos de uso y pruebas de cuentas y billetera. | **I1-T1** Bitácora encadenada, contrato, migración y pruebas de auditoría. |
| **I1-M2** API de usuarios, adaptadores, persistencia, migraciones y pruebas asociadas. | **I1-T2** Componentes y pantallas J01, J02, J02b, J03 y J04. |
| **I1-M3** Mock de identidad, rutas del gateway y configuración del stack. | **I1-T3** Router, sesión, servicios, tipos y utilidades del frontend. |
| **I1-M4** Pruebas API de registro, activación, acceso y compra. | **I1-T4** Playwright, workflow de aceptación, ADR-006, acta y trazabilidad. |

El servicio de usuarios y el de auditoría quedan en ramas distintas. La aceptación conjunta verifica el contrato de eventos, la activación y la compra.

## I2 · Orquestador y tragamonedas

| Marcos Escobar | Mateo Sosa |
|---|---|
| **I2-M1** Esquema, migraciones y consultas del catálogo y las partidas. | **I2-T1** Movimientos de juego de billetera y premios mixtos. |
| **I2-M2** Saga de apuestas, clientes internos, API y pruebas unitarias. | **I2-T2** Motor de tragamonedas, contratos y ADR-007/008. |
| **I2-M3** Escenario de carga CP-R01, Compose de pruebas y CI. | **I2-T3** Interfaz de tragamonedas e historial de billetera. |
| **I2-M4** Pruebas de compensación y concurrencia y servidor de contrato. | **I2-T4** Playwright, acta, versión y trazabilidad. |

La saga, el motor y la billetera se integran mediante los contratos de resolución y movimientos. Validar el flujo completo con ambas ramas incorporadas.

## I3 · Ruleta y blackjack

| Marcos Escobar | Mateo Sosa |
|---|---|
| **I3-M1** Orquestación, migraciones y contratos comunes de ruleta y blackjack. | **I3-T1** Motor de blackjack y sus pruebas unitarias, API y E2E. |
| **I3-M2** Motor de ruleta y sus pruebas unitarias, API y E2E. | **I3-T2** Vistas de las mesas de ruleta y blackjack. |
| **I3-M3** Workflow, comprobación de commits, ADR-009, acta y versión. | **I3-T3** Rutas, cliente de juegos, lobby y pruebas Vue de las mesas. |

Mateo mantiene el router completo y Marcos el contrato común. Cada motor tiene sus propios archivos y pruebas unitarias.

## I4 · Juego responsable, gestión y estabilización

| Marcos Escobar | Mateo Sosa |
|---|---|
| **I4-M1** Canje, límites, revocación y gestión de cuentas en usuarios. | **I4-T1** API y persistencia de consultas y reportes de auditoría. |
| **I4-M2** Reglas de juego responsable, gestión de juegos y optimizaciones del orquestador. | **I4-T2** Resumen de estadísticas, autorización en gateway y su prueba transversal. |
| **I4-M3** Vistas y componentes del jugador para canje, límites, avisos y juego responsable. | **I4-T3** Paneles de administrador y auditor, router común, retiro del panel provisional y pruebas Vue. |
| **I4-M4** Estabilización de HTTPS y CP-R01, workflows y pruebas API de apuestas y límites. | **I4-T4** Aceptación de gestión por rol, Playwright, ADR-010, acta, versión y trazabilidad. |

Mateo incorpora las rutas de las pantallas que importa Marcos. Ambos pueden preparar sus commits con independencia de la otra rama. La compilación de la SPA y la prueba de carga se ejecutan sobre el resultado conjunto.

## Cómo ejecutar la migración

1. Marcos inicializa `dev`, trae los objetos históricos del repositorio anterior y ejecuta `I0-M1`. Publica `dev`, `test` y `main` desde ese commit. Mateo clona el repositorio nuevo y trae los mismos objetos históricos.
2. Para el resto de I0, ambos crean sus ramas desde `I0-M1`. En cada iteración siguiente crean las ramas personales desde el **mismo cierre anterior en `dev`**, por ejemplo `migracion/i2-marcos` y `migracion/i2-mateo`. Cada persona ejecuta sus commits en orden numérico con las rutas y el mensaje exacto del CSV. El repositorio anterior conserva la autoría del desarrollo original.
3. Para cada commit, restauren del snapshot las filas `A` y `M` y retiren las filas `D`. Revisen `git diff --cached --name-status` antes de confirmar. Los cambios de `VERSION` y de archivos que reaparecen en otra iteración corresponden al snapshot de esa ronda.
4. Cuando ambas ramas estén listas, apliquen sus commits en una rama de integración, respetando el orden interno de cada persona. Pueden usar `cherry-pick` para mantener los commits y su autoría en un historial lineal. La prueba de integración se hace con las dos contribuciones presentes. Esa rama integrada será la base de la siguiente iteración.
5. Comparen el árbol integrado con el snapshot correspondiente. Desde I1 las exclusiones ya están aplicadas en el árbol fuente. Por ejemplo, para I4 usen `git diff --exit-code cb120043ce840ccc3f06c779492a153b5ba9940a HEAD -- .`. Ejecuten las pruebas de esa iteración sobre el árbol integrado antes de avanzar.

El CSV usa UTF-8 y delimitador de punto y coma. `A` significa alta, `M` modificación y `D` eliminación. El inventario cubre las eliminaciones históricas, incluido `PanelRolView.vue` en I4. Los archivos de entorno locales, credenciales, dependencias instaladas, respaldos de ejecución y metadatos de herramientas quedan fuera de los commits de migración.

Se comprobó que ambos órdenes de aplicación, Marcos primero o Mateo primero, producen las mismas rutas, modos y contenidos versionados de cada snapshot. La verificación de cada rama por separado puede requerir stubs o servicios de la otra rama, por lo que el criterio de aceptación se aplica al cierre integrado.
