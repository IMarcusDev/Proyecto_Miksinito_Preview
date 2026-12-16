# Prompt de desarrollo para Claude Code: Casino Virtual (ELKSINITO)

> **Cómo usar este archivo.** Copia el repositorio vacío, coloca este archivo en la raíz como `PROMPT_DESARROLLO.md`, copia en `docs/` los PDF de *Definición del proyecto y especificación de requisitos* y de *Diagramas UML y DER*, las imágenes de los diagramas y las pantallas del prototipo, y en Claude Code escribe: **"Lee PROMPT_DESARROLLO.md completo y empieza por la Iteración 0."** Claude Code trabaja una iteración a la vez y se detiene al final de cada una para preguntarte si continúa.

---

## 1. Rol y objetivo

Actúas como equipo de desarrollo DevOps (desarrollo, pruebas y operaciones) del proyecto **Casino Virtual (ELKSINITO)**, asignatura Construcción y Evolución del Software (ESPE, NRC 36846), equipo Marcos Escobar y Mateo Sosa, metodología **XP** con iteraciones de dos semanas.

Debes construir una **aplicación web SPA de casino con fichas virtuales y dinero simulado** (sin dinero real), con:

- **Frontend:** Vue 3.
- **Backend:** Python con **FastAPI**, en **arquitectura de microservicios** con un **API Gateway** dedicado.
- **Datos:** **PostgreSQL**, en **tres bases de datos independientes** levantadas con **Docker Compose**.
- **DevOps:** pipeline **CI/CD en GitHub Actions** que valida cada integración y promueve los cambios por las ramas `dev` → `test` → `main`.

Todo lo que construyas debe respetar las decisiones ya tomadas en la planificación y en los diagramas UML (casos de uso, DER, componentes, estados, objeto-estado y clases). **Las reglas de negocio del Apéndice A son la fuente de verdad: no inventes reglas ni cambies valores.** Si algo no está definido, pregunta (ver sección 10).

---

## 2. Reglas de trabajo obligatorias

### 2.1 Avance por iteraciones (control manual)

1. Trabaja **solo** en la iteración actual. No adelantes historias de iteraciones futuras.
2. Al iniciar cada iteración, muestra un **plan breve** (historias, tareas, pruebas y orden de commits) y, si la iteración tiene decisiones abiertas (sección 10), **pregúntalas antes de programar** la parte afectada, junto con tu propuesta.
3. Al terminar cada iteración ejecuta la **lista de cierre** (sección 9) y **detente**. Escribe exactamente:
   > **"Iteración N completada. ¿Deseas continuar con la Iteración N+1?"**

   No continúes hasta recibir una respuesta afirmativa explícita. Esta pausa es manual y obligatoria.
4. Mantén actualizado `CLAUDE.md` (lo creas en la Iteración 0) con las convenciones, la estructura del repositorio, los comandos y el estado de cada iteración, para que una sesión nueva pueda retomar el trabajo.

### 2.2 Commits progresivos

- Haz **commits pequeños y frecuentes durante toda la iteración**, no un único commit al final. Regla práctica: **un commit por cada unidad coherente** (una prueba con su implementación, un endpoint, un componente, una migración, un workflow).
- Cada commit debe dejar el proyecto compilando y con las pruebas existentes en verde.
- Formato **Conventional Commits** en español, con el identificador de la historia o requisito cuando aplique:
  - `feat(usuarios): validar dígito verificador de la cédula (RN-02, HU-01)`
  - `test(billetera): compra bloqueada al alcanzar el límite diario (RN-09)`
  - `ci: agregar pruebas de integración en la rama test`
  - Tipos permitidos: `feat`, `fix`, `test`, `refactor`, `docs`, `ci`, `build`, `chore`, `perf`, `style`.
- Haz `push` de la rama de trabajo después de cada grupo de commits para que el pipeline se ejecute con frecuencia (integración continua real, no al final).

### 2.3 Estrategia de ramas

| Rama | Propósito | Cómo se actualiza |
|---|---|---|
| `feature/iN-<tarea>` | Trabajo de una tarea (p. ej. `feature/i1-registro-jugador`). | Commits progresivos; PR hacia `dev`. |
| `dev` | Integración diaria del equipo. | Solo por PR desde `feature/*`, con el pipeline de dev en verde. |
| `test` | Validación completa de la iteración (QA). | Solo por PR desde `dev`, con el pipeline de test en verde. |
| `main` | Versión estable; origen de los releases y de producción. | Solo por PR desde `test`, con la prueba final en verde **y confirmación del usuario**. |

- Puedes fusionar `feature/*` → `dev` y `dev` → `test` cuando sus pipelines estén en verde.
- **No fusiones `test` → `main` sin la confirmación del usuario.** El despliegue a producción además requiere la aprobación manual del entorno `produccion` en GitHub.
- Nunca hagas `push` directo a `dev`, `test` ni `main`, ni uses `--force` sobre ellas.
- Al cerrar cada iteración, etiqueta la versión en `main`: `v0.1.0` (I1), `v0.2.0` (I2), `v0.3.0` (I3), `v0.4.0` (I4) y `v1.0.0` (cierre).

### 2.4 Calidad y buenas prácticas

- **TDD** para toda regla de negocio: primero la prueba que falla, luego la implementación mínima, luego el refactor.
- Principios **SOLID**, funciones cortas, nombres expresivos, sin código duplicado innecesario, sin código muerto.
- **Tipado completo** en Python (anotaciones en todo el código, `mypy --strict` en las capas de dominio y aplicación) y TypeScript en modo `strict` en el frontend.
- Linters y formateadores: `ruff` (lint y formato) y `mypy` en Python; `eslint` y `prettier` en el frontend. Configura `pre-commit` con estos chequeos y con `gitleaks`.
- **Nombres del dominio en español** y **exactamente como en el DER y el diagrama de clases** (tablas y columnas en `snake_case`: `estado_cuenta`, `saldo_promocional`; clases: `Usuario`, `Billetera`, `Partida`). El código de infraestructura puede usar nombres técnicos en inglés. Docstrings y comentarios en español.
- **Secretos** solo en variables de entorno. Versiona `.env.example`, nunca `.env`.
- Manejo de errores con códigos HTTP correctos y un formato de error común: `{"codigo": "LIMITE_DIARIO_ALCANZADO", "mensaje": "...", "regla": "RN-11"}`. Cada rechazo por regla de negocio indica la regla.
- Toda hora se guarda en **UTC** (`TIMESTAMP WITH TIME ZONE`) y se convierte a **America/Guayaquil** para las reglas que dependen de las 00:00 locales.

---

## 3. Contexto del producto

- **Roles:** jugador, administrador y auditor de cumplimiento (más el visitante sin sesión). Matriz de permisos en el Apéndice E.
- **Módulos (microservicios):** usuarios y billetera, orquestador de juegos, tragamonedas, ruleta, blackjack, auditoría y estadísticas.
- **Servicios externos simulados:** verificación de identidad (consulta de cédula y fecha de nacimiento) y correo (código de activación).
- **Fuera de alcance:** dinero real y pasarelas de pago, consulta real al Registro Civil, aplicaciones móviles, multijugador, más de tres juegos, inteligencia artificial y despliegue en un servidor público. "Producción" significa el entorno local de producción levantado con las imágenes publicadas (sección 7.3).
- **Navegador objetivo:** Google Chrome, de 360 px a 1920 px de ancho.
- **Prototipo:** pantallas J01 a J09 y A01 a A04 en `docs/prototipo/` y en Figma (`https://www.figma.com/design/bW1Zl1KDjMtWXllpRFWHOI/FIGMA_CasaApuestas.fig`).

---

## 4. Arquitectura

### 4.1 Vista general

```
                         ┌──────────────────────────┐
  Navegador (Chrome) ──► │ Caddy (HTTPS local, TLS) │
                         └────────────┬─────────────┘
                     /                │ /api/*
              ┌──────▼──────┐  ┌──────▼──────────────┐
              │ SPA Vue 3   │  │ API Gateway FastAPI │  ← único punto de entrada de la SPA
              └─────────────┘  └──┬───────┬───────┬──┴──────────┐
                                  │       │       │             │
                     IUsuarios    │  IOrquestador │ IAuditoria  │ IEstadisticas
                       ┌──────────▼┐  ┌───▼───────┴──┐  ┌───────▼───┐  ┌───▼──────────┐
                       │ms-usuarios│◄─┤ms-orquestador├─►│ms-auditoria│◄─┤ms-estadisticas│
                       └─┬───┬───┬─┘  └──┬───────────┘  └─────┬─────┘  └──────┬───────┘
          IVerificacion  │   │   │ICorreo│ IJuego (REST)       │               │
          Identidad      │   │   │       ├──► ms-tragamonedas  │ SQL           │ SQL
     ┌──────────────┐    │   │   │       ├──► ms-ruleta        ▼               ▼
     │mock-identidad│◄───┘   │   └─► Mailpit                ┌──────────────────────┐
     └──────────────┘        │ SQL   └──► ms-blackjack      │ bd_auditoria (PG #3) │
                     ┌───────▼────────┐  │ SQL              └──────────────────────┘
                     │bd_usuarios (#1)│  ▼
                     └────────────────┘ ┌──────────────┐
                                        │bd_juegos (#2)│
                                        └──────────────┘
```

- La **SPA solo habla con el API Gateway** (`/api/...`). El gateway valida el JWT, aplica CORS, límite de tasa básico, genera `X-Request-ID` y enruta al microservicio que corresponde.
- El **orquestador** es la puerta hacia los juegos: valida sesión, configuración vigente, rango y tiempo de sesión, coordina la billetera y llama al juego por la interfaz común **IJuego**.
- Cada microservicio es **independiente**: su propio código, `pyproject.toml`, `Dockerfile`, migraciones y pruebas. **No hay código compartido en tiempo de ejecución** ni acceso a la base de datos de otro servicio. Para no repetir trabajo, crea en la Iteración 0 una plantilla en `templates/microservicio/` y genera cada servicio a partir de ella.
- Comunicación entre servicios: **REST/JSON síncrono** con `httpx` (timeouts explícitos, reintentos con backoff solo en operaciones idempotentes y *circuit breaker* simple hacia los juegos y servicios externos).
- Interfaces y operaciones mínimas (del diagrama de componentes):

| Interfaz | Realizada por | Requerida por | Operaciones principales |
|---|---|---|---|
| IUsuarios | ms-usuarios | gateway (SPA), orquestador, estadísticas | `registrarUsuario`, `autenticar`, `consultarSaldo`, `registrarMovimiento` |
| IOrquestadorJuegos | ms-orquestador | gateway (SPA), estadísticas | `iniciarSesionJuego`, `registrarApuesta`, `consultarHistorial` |
| IJuego | tragamonedas, ruleta, blackjack | orquestador | `validarApuesta`, `generarResultado`, `calcularPremio` |
| IAuditoria | ms-auditoria | gateway (SPA), usuarios, orquestador | `registrarEvento`, `consultarBitacora` |
| IEstadisticas | ms-estadisticas | gateway (SPA) | `generarResumen`, `exportarReporte` |
| IVerificacionIdentidad | mock-identidad | ms-usuarios | `verificarIdentidad` |
| ICorreo | Mailpit (SMTP) | ms-usuarios | `enviarCorreo` |

### 4.2 Bases de datos (fragmentación ya definida)

| Base de datos | Microservicio propietario | Entidades | Referencias lógicas (sin FK física) |
|---|---|---|---|
| `bd_usuarios` | ms-usuarios | Persona, Usuario, Rol, UsuarioRol, CodigoActivacion, Billetera, PaqueteFichas, Transaccion, ParametroLimite, LimiteJuego, AlertaLimite, PausaJuego | `Transaccion.id_partida` → Partida |
| `bd_juegos` | ms-orquestador (los juegos no tienen estado ni base de datos) | Juego, ConfiguracionJuego, ReglaPago, SesionJuego, Partida, Apuesta | `SesionJuego.id_usuario` → Usuario |
| `bd_auditoria` | ms-auditoria (escritura de eventos) y ms-estadisticas (resúmenes y reportes) | TipoEvento, EventoAuditoria, ObservacionRevision, ReporteExportado, ResumenEstadistico | `id_usuario` → Usuario; `ResumenEstadistico.id_juego` → Juego |

- Cada base corre en **su propio contenedor PostgreSQL** con volumen, puerto y credenciales propias.
- Cada servicio se conecta con un **usuario de aplicación con privilegios mínimos**. En `bd_auditoria`, el usuario de ms-auditoria **no tiene permisos `UPDATE` ni `DELETE`** sobre `evento_auditoria`, y además un *trigger* rechaza cualquier `UPDATE` o `DELETE` (RN-20, RNF-05). ms-estadisticas usa otro usuario que solo lee eventos y escribe sus propias tablas.
- Migraciones con **Alembic** por servicio. Datos semilla por migración: roles, paquetes de fichas, parámetros de límite, tipos de evento, juegos, configuración inicial y tabla de pagos, y usuarios administrador y auditor de prueba.
- Modelo completo con tipos y restricciones en el **Apéndice B**. Respeta nombres, tipos, `CHECK`, `UNIQUE` y valores por defecto.

### 4.3 Arquitectura en capas de cada microservicio

```
services/<servicio>/
├── app/
│   ├── api/              # Capa de presentación: routers FastAPI, esquemas Pydantic de entrada/salida, dependencias
│   ├── application/      # Casos de uso / servicios de aplicación; orquestan dominio y puertos; sin FastAPI ni SQL
│   ├── domain/           # Entidades, value objects, reglas de negocio y máquinas de estado; Python puro, sin dependencias externas
│   ├── infrastructure/   # Repositorios SQLAlchemy, modelos ORM, clientes HTTP, correo, cifrado, configuración
│   └── main.py           # Composición de la aplicación (registro de routers, middlewares, ciclo de vida)
├── migrations/           # Alembic
├── tests/
│   ├── unit/             # Dominio y aplicación con dobles de prueba (sin red ni base de datos)
│   ├── integration/      # Repositorios y API contra PostgreSQL real
│   └── contract/         # Esquemas de las interfaces que consume o expone
├── Dockerfile            # Multi-stage, usuario no root, healthcheck
└── pyproject.toml
```

- **Regla de dependencia:** `api → application → domain`; `infrastructure` implementa los **puertos** (interfaces abstractas) que define `application`/`domain`. El dominio nunca importa FastAPI, SQLAlchemy ni httpx.
- Inyección de dependencias con `Depends` de FastAPI en la capa `api`.

**Frontend Vue 3 en capas:**

```
frontend/src/
├── views/        # Pantallas J01..J09 y A01..A04 (una vista por pantalla del prototipo)
├── components/   # Componentes reutilizables y de presentación, sin llamadas HTTP
├── stores/       # Pinia: estado de sesión, saldo, límites, juego actual
├── services/     # Clientes HTTP (Axios) hacia el gateway; único lugar con llamadas a la API
├── composables/  # Lógica reutilizable de UI
├── router/       # Rutas con guardias por rol y por estado de cuenta
└── types/        # Tipos TypeScript de las respuestas de la API
```

La SPA **no contiene lógica de negocio**: nunca calcula premios, saldos ni resultados; solo muestra lo que devuelve el servidor (RNF-03).

### 4.4 Patrones de diseño exigidos

| Patrón | Dónde y para qué |
|---|---|
| **Singleton** | Por microservicio: el **engine y el `sessionmaker` de SQLAlchemy** (pool de conexiones), la configuración (`Settings` con `@lru_cache`) y el cliente `httpx.AsyncClient`. **El singleton es el pool, no una conexión:** cada solicitud obtiene su propia sesión del pool y la cierra al terminar; una conexión compartida rompería las transacciones concurrentes (RN-16, RNF-03). |
| **Repository** | Acceso a datos por agregado (`UsuarioRepositorio`, `BilleteraRepositorio`, `PartidaRepositorio`), con interfaz en `application` e implementación en `infrastructure`. |
| **Unit of Work** | Transacción atómica por caso de uso (compra, apuesta, premio, canje): todo o nada (RF-11). |
| **Strategy** | Cada juego implementa la estrategia `Juego` (`generar_resultado`, `calcular_premio`); en la ruleta, cada tipo de apuesta (pleno, docena, columna, color, paridad, mitad) es una estrategia de liquidación. |
| **Registry / Factory** | El orquestador obtiene la URL de cada juego de la tabla `juego` (`ruta_servicio`) y crea el cliente `IJuego` correspondiente. **Agregar un juego nuevo = registrar una fila y desplegar su servicio, sin modificar los demás** (RNF-08). |
| **State** | Máquinas de estado de la cuenta y de la partida exactamente como el diagrama de estados (Apéndice C); toda transición inválida se rechaza en el dominio. |
| **Adapter** | Clientes del servicio de identidad y de correo detrás de puertos, para cambiar el mock por otro proveedor sin tocar la lógica. |
| **Observer / Publisher** | Publicación de eventos de auditoría desde cada caso de uso mediante un `PublicadorAuditoria` (puerto) implementado con el cliente de IAuditoria. |
| **API Gateway** | Punto único de entrada, autenticación y enrutamiento. |
| **Saga con compensación** | Flujo de apuesta entre orquestador y billetera (sección 4.6). |

### 4.5 Seguridad

- **Autenticación:** ms-usuarios emite **JWT firmados con RS256** (clave privada solo en ms-usuarios). El gateway valida firma y expiración, y **cada microservicio vuelve a validar el JWT** con la clave pública y comprueba **rol y pertenencia del recurso** en cada petición (defensa en profundidad, RNF-03). Entre servicios se usa además un token interno de servicio.
- **Sesión:** expira a los **30 minutos de inactividad**. Usa un token de acceso de vida corta, renovado por la SPA mientras haya actividad. El gateway consulta el estado de la cuenta (con caché de 30 s como máximo) para desconectar a un jugador suspendido (RF-12).
- **Contraseñas:** bcrypt; 10 o más caracteres con letras y números; bloqueo de **15 minutos tras 3 intentos fallidos** (RF-04, RNF-02).
- **Segundo factor** obligatorio para administrador y auditor: **TOTP** (`pyotp`), con enrolamiento en el primer acceso.
- **Datos personales (RNF-04):** cédula y fecha de nacimiento **cifradas en reposo** (AES-GCM o Fernet, clave por variable de entorno); la cédula se muestra enmascarada (solo los 4 últimos dígitos) en el panel; consentimiento explícito en el registro; tráfico por **HTTPS** mediante Caddy con certificado local.
- **Integridad (RNF-03):** resultados, premios y saldos solo en el servidor. Generación aleatoria con **`secrets.SystemRandom`** (criptográficamente segura). Validación de tipo, longitud y rango con Pydantic y consultas parametrizadas (ORM) contra inyección SQL.
- **Auditoría inalterable:** cada evento guarda `hash_anterior` y `hash_evento` (SHA-256 encadenado). Expón una verificación de la cadena (`verificarCadena`) para el auditor.
- **Imágenes Docker:** base `python:3.12-slim`, multi-stage, usuario no root y `HEALTHCHECK`.

### 4.6 Flujo de una apuesta (saga, regla RN-16)

1. La SPA envía la apuesta al gateway; el gateway la reenvía a `ms-orquestador`.
2. El orquestador valida la sesión de juego abierta, el juego habilitado, el rango de la **configuración vigente** (RN-14, RN-18) y el tiempo de sesión (RN-10, RN-11).
3. Crea la `Partida` en estado **En curso**, con su `id_configuracion`, y sus `Apuesta`.
4. Llama a `ms-usuarios` (`registrarMovimiento` tipo **apuesta**) con **clave de idempotencia = id_partida**. ms-usuarios, en **una sola transacción con `SELECT ... FOR UPDATE`** sobre la billetera, verifica el estado de la cuenta, la pausa, el saldo y el **límite diario de apuestas**, debita primero las **fichas promocionales** y luego las regulares (RN-06) y registra la alerta del 80 % o el bloqueo del 100 % si corresponde (RN-11).
5. El orquestador pide el resultado y el premio al juego por **IJuego**.
6. Si hay premio, llama a `registrarMovimiento` tipo **premio** (idempotente).
7. Cierra la partida (**Cerrada**) y publica los eventos de auditoría (apuesta, resultado y movimientos).
8. **Compensación:** si cualquier paso falla después del débito, la partida pasa a **Anulada** y se registra una transacción de **devolución** idempotente (RN-16).

**Auditoría síncrona (RF-14):** el evento se registra antes de confirmar la operación; si el registro del evento falla, la operación se revierte.

---

## 5. Estrategia de pruebas ("todo se prueba")

Cada iteración entrega sus pruebas junto con el código. Ninguna historia se considera terminada sin pruebas automatizadas en verde.

| Nivel | Herramientas | Qué cubre | Dónde corre |
|---|---|---|---|
| Unitarias backend | `pytest`, `pytest-cov`, `pytest-asyncio` | Reglas de negocio del dominio, máquinas de estado, casos de uso con dobles de prueba. | Todas las ramas |
| Unitarias frontend | `vitest`, `@vue/test-utils` | Componentes, stores Pinia, guardias de ruta, formateo y validaciones de formulario. | Todas las ramas |
| Integración | `pytest` + PostgreSQL real (servicio de Docker Compose o `testcontainers`) | Repositorios, migraciones, transacciones, permisos del usuario de BD (auditoría sin UPDATE/DELETE). | `test` y `main` |
| Contrato | Esquemas Pydantic/OpenAPI versionados en `contracts/` | Que cada servicio cumpla las interfaces que expone y consume (IUsuarios, IJuego, IAuditoria...). | `test` y `main` |
| API end-to-end | `pytest` + `httpx` contra el gateway con todo el stack levantado | Flujos completos por el gateway, roles y pertenencia del recurso. | `test` y `main` |
| E2E de interfaz | **Playwright** (Chrome, 360 px y 1366 px) | Pruebas de aceptación PA-01 a PA-09 de la iteración. | `test` (las de la iteración) y `main` (todas) |
| Concurrencia | `pytest` + `asyncio` | 100 apuestas concurrentes sobre la misma cuenta: saldo nunca negativo y saldo = suma del historial (CP-11, CP-R03). | `test` y `main` |
| Rendimiento | **Locust** | 50 usuarios simultáneos, 20 partidas cada uno: percentil 95 ≤ 2 s (RNF-01, CP-R01). | `main` |
| Seguridad | `bandit`, `pip-audit`, `npm audit`, `gitleaks`, **Trivy** | Código, dependencias, secretos e imágenes. | `test` y `main` (gitleaks en todas) |
| Estadísticas del juego | `pytest` + prueba chi-cuadrado | Frecuencia de símbolos del tragamonedas y de números de la ruleta (CP-08). | `test` y `main` |

- **Cobertura mínima (RNF-08, KPI-05):** **80 %** en billetera (ms-usuarios), juegos y auditoría; **70 %** global por servicio. Si baja del umbral, el pipeline falla.
- Nombra las pruebas con el identificador que verifican: `test_rn11_bloquea_apuestas_al_100_por_ciento`, `test_cp05_compra_actualiza_saldo`, `test_pa04_...`.
- Mantén en `docs/pruebas/matriz_trazabilidad.md` la relación requisito → regla → prueba (CP/PA) → archivo de prueba, y actualízala en cada iteración.
- Datos de prueba: cédulas ecuatorianas válidas e inválidas conocidas, sembradas en el mock de identidad con fechas de nacimiento fijas (SUP-03), incluidas una persona de 17 años, una de 20 y una que no coincide.

---

## 6. Infraestructura local con Docker Compose

Archivos en la raíz o en `infra/`:

- **`docker-compose.yml` (desarrollo):**
  - `bd_usuarios`, `bd_juegos`, `bd_auditoria`: tres contenedores `postgres:16-alpine` independientes, cada uno con volumen nombrado, `healthcheck` (`pg_isready`), puerto propio (5433, 5434 y 5435 en el host) y script de inicio en `infra/postgres/<bd>/init.sql` que crea los usuarios de aplicación con privilegios mínimos.
  - `mock-identidad` (FastAPI pequeño con cédulas de prueba), `mailpit` (SMTP 1025 y web 8025).
  - `gateway` (8000), `ms-usuarios` (8001), `ms-orquestador` (8002), `ms-tragamonedas` (8003), `ms-ruleta` (8004), `ms-blackjack` (8005), `ms-auditoria` (8006), `ms-estadisticas` (8007).
  - `frontend` (Vite, 5173) y `caddy` (443, HTTPS local hacia la SPA y `/api` hacia el gateway).
  - Cada servicio depende de su base con `condition: service_healthy` y ejecuta sus migraciones al arrancar.
  - Perfil opcional `monitoreo` con Prometheus y Grafana (sección 7.5).
- **`docker-compose.test.yml`:** el mismo stack con bases efímeras (sin volúmenes) para el pipeline.
- **`docker-compose.prod.yml`:** usa las **imágenes publicadas en GHCR** con tag de versión, sin montar código, con `restart: unless-stopped`.
- **`.env.example`** con todas las variables (URLs de BD, claves JWT, clave de cifrado, SMTP, URLs internas).
- **`Makefile`** o scripts en `scripts/`: `make up`, `make down`, `make test`, `make test-integracion`, `make e2e`, `make carga`, `make lint`, `make respaldo`, `make restaurar`.
- **Respaldo (control de la tabla de vulnerabilidades):** `scripts/respaldo.sh` genera `pg_dump` de las tres bases y `scripts/restaurar.sh` las restaura; la prueba de restauración se ejecuta al cierre de cada iteración desde la I1.

---

## 7. Pipeline CI/CD con GitHub Actions

Principio: si falla el build, una prueba o un control obligatorio, **el pipeline se detiene y el equipo corrige antes de seguir** (prioridad: arreglar la construcción fallida). Usa filtros por ruta (`dorny/paths-filter`) para validar solo los servicios cambiados en `dev`, y el monorepo completo en `test` y `main`.

### 7.1 `ci-dev.yml`: cada push a `feature/**` y cada PR hacia `dev`

1. Validación de mensajes de commit (Conventional Commits) y `gitleaks`.
2. Por cada servicio cambiado (matriz): instalación de dependencias, `ruff check`, `ruff format --check`, `mypy`, **pruebas unitarias con cobertura** y umbral.
3. Frontend: `eslint`, `vue-tsc --noEmit`, `vitest --coverage`, `vite build`.
4. `docker build` de los servicios cambiados (sin publicar).
5. Publicación de los reportes de pruebas y de cobertura como artefactos y resumen en el PR.

### 7.2 `ci-test.yml`: PR de `dev` hacia `test` y push a `test`

1. Todo lo de `ci-dev.yml`, para **todos** los servicios.
2. Levantar `docker-compose.test.yml` y esperar los `healthcheck`.
3. Pruebas de **integración**, de **contrato** y **API end-to-end** por el gateway.
4. **E2E Playwright** de las pruebas de aceptación de la iteración en curso.
5. Prueba de **concurrencia** de la billetera (desde la I2).
6. Seguridad: `bandit`, `pip-audit`, `npm audit --audit-level=high`, `trivy fs`.
7. Verificación de que **la auditoría rechaza `UPDATE` y `DELETE`** con el usuario de la aplicación.

### 7.3 `cd-main.yml`: PR de `test` hacia `main` y push a `main` (prueba final y paso a producción)

**En el PR hacia `main` (prueba final):**

1. Regresión completa: unitarias, integración, contrato, API, **todas** las E2E (PA-01 a PA-09 disponibles hasta esa iteración) y concurrencia.
2. **Prueba de carga Locust** (desde la I2): 50 usuarios, umbral p95 ≤ 2 s; si no cumple, falla (KPI-08).
3. Build de todas las imágenes y **escaneo Trivy** (sin vulnerabilidades críticas).

**En el push a `main` (entrega continua):**

4. Publicación de las imágenes en **GitHub Container Registry** con tags `sha-<commit>` y `vX.Y.Z`.
5. Creación del **tag** y del **GitHub Release** con notas generadas a partir de los commits (`git-cliff` o equivalente) y el resumen de pruebas y cobertura.
6. Job `desplegar-produccion` con `environment: produccion` y **revisores requeridos** (aprobación manual, entrega continua): genera el paquete de despliegue (`docker-compose.prod.yml` + `.env` de producción desde secretos), lo levanta en el runner y ejecuta **pruebas de humo** (salud de todos los servicios, registro, inicio de sesión, compra y una partida).
7. `scripts/desplegar_produccion.sh vX.Y.Z` despliega esa versión en la máquina local de producción con las imágenes publicadas; `scripts/revertir.sh vX.Y.Z` vuelve a la versión anterior.

### 7.4 Configuración del repositorio

Documenta en `docs/devops/configuracion_github.md` (y, si el usuario tiene `gh` autenticado, ofrece los comandos) la protección de ramas: PR obligatorio, checks obligatorios por rama, sin push directo ni force push en `dev`, `test` y `main`; el entorno `produccion` con revisores requeridos; y los secretos necesarios.

### 7.5 Monitoreo y retroalimentación

- Cada servicio expone `/salud` (liveness y conexión a su BD) y `/metricas` (formato Prometheus con `prometheus-fastapi-instrumentator`).
- Logs en **JSON estructurado** con `X-Request-ID` propagado por el gateway a todos los servicios.
- Perfil `monitoreo` de Docker Compose con Prometheus y un tablero de Grafana: latencia p95 por endpoint, tasa de errores, apuestas por minuto y estado de cada servicio (base del KPI-08).
- Cultura sin culpas: plantilla `docs/devops/postmortem.md` (incidente, análisis de causa raíz, acción automatizada o corregida, lección compartida) y registro de cada fallo relevante del pipeline.
- Al cierre de cada iteración, registra en el acta las métricas de entrega: número de despliegues, tiempo desde el commit hasta `main`, pipelines fallidos y tiempo de recuperación.

---

## 8. Plan de iteraciones

Cada iteración tiene la misma estructura: objetivo, historias y requisitos, reglas que aplica, trabajo por capa, pruebas, cambios al pipeline, commits sugeridos y criterio de terminado. Los commits sugeridos son una guía del tamaño esperado; puedes dividirlos más.

### Iteración 0: Fundaciones DevOps (sin funcionalidad de negocio)

**Objetivo:** dejar listo el esqueleto en capas, la infraestructura con las tres bases y el pipeline de las tres ramas, de modo que la I1 solo agregue funcionalidad.

**Trabajo:**

1. Monorepo con la estructura:
   ```
   casino-virtual/
   ├── frontend/                 # Vue 3 + Vite + TypeScript + Pinia + Vue Router + Axios
   ├── gateway/                  # API Gateway FastAPI
   ├── services/
   │   ├── usuarios/  orquestador/  tragamonedas/  ruleta/  blackjack/  auditoria/  estadisticas/
   ├── mocks/identidad/          # Servicio simulado de verificación de identidad
   ├── templates/microservicio/  # Plantilla en capas de la que se generan los servicios
   ├── contracts/                # Esquemas de las interfaces (OpenAPI/JSON Schema)
   ├── infra/                    # postgres/<bd>/init.sql, caddy/, prometheus/, grafana/
   ├── tests/e2e/                # Playwright
   ├── tests/carga/              # Locust
   ├── scripts/
   ├── docs/                     # adr/, actas/, devops/, pruebas/, prototipo/, diagramas/
   ├── .github/workflows/        # ci-dev.yml, ci-test.yml, cd-main.yml
   ├── docker-compose.yml  docker-compose.test.yml  docker-compose.prod.yml
   ├── .env.example  Makefile  .pre-commit-config.yaml  CLAUDE.md  README.md  CONTRIBUTING.md
   ```
2. Plantilla de microservicio con las cuatro capas, `Settings` singleton, **engine y sessionmaker singleton**, middleware de `X-Request-ID`, logs JSON, manejo de errores común, `/salud`, `/metricas`, Alembic configurado, `Dockerfile` multi-stage y pruebas de ejemplo. Genera los siete servicios y el gateway a partir de ella (sin endpoints de negocio).
3. Docker Compose de desarrollo, de pruebas y de producción (sección 6), con las **tres bases PostgreSQL** y sus usuarios de privilegios mínimos.
4. Gateway con enrutamiento por prefijo (`/api/usuarios`, `/api/billetera`, `/api/juegos`, `/api/auditoria`, `/api/estadisticas`), CORS, propagación de `X-Request-ID` y validación de JWT preparada (aún sin emisor).
5. Frontend: proyecto Vue 3 con TypeScript estricto, router con guardias por rol (sin pantallas de negocio), cliente Axios único hacia `/api`, layout base con la paleta del prototipo y pantalla de estado que muestra `/salud` de los servicios.
6. Workflows `ci-dev.yml`, `ci-test.yml` y `cd-main.yml` funcionando con las pruebas de humo; `pre-commit` con ruff, mypy, eslint, prettier y gitleaks.
7. Ramas `dev` y `test` creadas desde `main`; `docs/devops/configuracion_github.md` con la protección de ramas y el entorno `produccion`.
8. ADR en `docs/adr/`: ADR-001 FastAPI; ADR-002 API Gateway dedicado (incluye la nota de que el diagrama de componentes debe actualizarse para mostrarlo); ADR-003 tres bases PostgreSQL y referencias lógicas; ADR-004 estrategia de ramas y CI/CD; ADR-005 singleton del pool de conexiones.
9. `CLAUDE.md` y `README.md` con cómo levantar el entorno, correr pruebas y el flujo de ramas.

**Pruebas:** `/salud` de cada servicio responde 200 con su BD conectada; el gateway enruta a cada servicio; prueba de integración que confirma que cada servicio solo puede conectarse a su propia base; el frontend compila y su prueba de humo pasa.

**Commits sugeridos:** `chore: estructura del monorepo` → `build: plantilla de microservicio en capas` → `build: servicios generados desde la plantilla` → `build(infra): docker compose con tres bases postgres` → `feat(gateway): enrutamiento y request id` → `feat(frontend): proyecto vue 3 base` → `ci: pipeline de dev` → `ci: pipeline de test` → `ci: pipeline de main y entorno produccion` → `docs: adr y claude.md`.

**Terminado cuando:** `make up` levanta todo el stack sano; los tres pipelines están en verde; `main` tiene el tag `v0.0.1`.

---

### Iteración 1: Registro, acceso, compra de fichas y auditoría (Hito H-02)

**Historias:** HU-01 (registro, RF-01 y RF-02), HU-02 (activación, RF-03), HU-03 (inicio de sesión, RF-04), HU-04 (compra, RF-05), HU-05 (auditoría, RF-14). **RNF:** RNF-02, RNF-04 y RNF-05.

**Reglas que se implementan:** RN-01 a RN-08, RN-09 con el valor por defecto de 3 compras diarias (la configuración por el jugador llega en la I4), RN-20 y RN-21 en su parte de control de acceso.

**ms-usuarios (bd_usuarios):**
- Migraciones de Persona, Usuario, Rol, UsuarioRol, CodigoActivacion, Billetera, PaqueteFichas, Transaccion, ParametroLimite, LimiteJuego, AlertaLimite y PausaJuego (todas, aunque algunas se usen después), con semillas: roles (`jugador`, `administrador`, `auditor_cumplimiento`), paquetes 500/1.000/2.500/5.000 con precio = fichas × 0,10, parámetros de límite (compras 1-5 por defecto 3; apuesta diaria 100-5.000 por defecto 2.000; sesión 30-240 min por defecto 120) y un administrador y un auditor de prueba con TOTP.
- Dominio: validación del **dígito verificador de la cédula ecuatoriana** (módulo 10), mayoría de edad a la fecha del registro, unicidad de cédula y correo, política de contraseña, máquina de estados de la cuenta (Apéndice C).
- Registro (RF-01, RF-02): orden de validaciones → formato → dígito verificador → edad → duplicados → servicio de identidad (timeout 10 s; si no responde, la cuenta queda **Pendiente de verificación** y se reintenta en segundo plano). Toda denegación se audita.
- Activación (RF-03): código de 6 dígitos guardado como hash, vigencia 15 min, máximo 5 intentos, reenvío; al activar, crea la billetera y acredita **150 fichas promocionales una sola vez por cédula** (transacción tipo `bono`).
- Autenticación (RF-04): JWT RS256, bloqueo de 15 min al tercer intento fallido, `ultimo_acceso`, TOTP para administrador y auditor, expiración por inactividad de 30 min.
- Billetera (RF-05): compra de paquete en **una transacción** con bloqueo de fila, acreditación de fichas regulares, `saldo_resultante`, comprobante, rechazo si la cuenta no está activa o está en pausa y **bloqueo al llegar a 3 compras del día hasta las 00:00 de Ecuador**. Consulta de saldo (regular y promocional) e historial de movimientos.
- Cifrado de cédula y fecha de nacimiento (ver decisión abierta D-01).

**ms-auditoria (bd_auditoria):** TipoEvento (semilla) y EventoAuditoria de **solo inserción** con hash encadenado, trigger anti UPDATE/DELETE, usuario de BD sin esos privilegios, `registrarEvento` (solo servicios internos) y `consultarBitacora` (solo auditor). Eventos de esta iteración: registro aceptado o rechazado, activación, acceso exitoso o fallido, bloqueo por intentos, compra y bono.

**Gateway:** rutas públicas (registro, activación, inicio de sesión, tabla de pagos) y protegidas por rol.

**Frontend:** J01 Inicio de sesión (con paso TOTP para administrador y auditor), J02 Registro (con consentimiento obligatorio), J02b Verificación de cuenta y código, J03 Lobby básico (saldo regular y promocional; juegos visibles como "próximamente") y J04 Compra de fichas con comprobante y mensaje de límite alcanzado. Guardias: un visitante no compra ni juega; una cuenta inactiva no accede al lobby.

**Pruebas:** CP-01 a CP-05, CP-14, CP-R02 (fuerza bruta y contraseñas sin texto plano), CP-R04 (cédula cifrada y enmascarada), CP-R05 (auditoría inalterable desde cada rol y desde la BD); E2E de **PA-01, PA-02 y PA-03**. Casos obligatorios: aspirante de 17 años rechazado y auditado; cédula duplicada; dígito verificador inválido; servicio de identidad sin respuesta; código vencido y quinto intento; compra de 2.500 fichas con 12.500 de saldo y 1 de 3 compras usadas → saldo 15.000 y USD 250,00; cuarta compra del día bloqueada.

**Commits sugeridos (ejemplo):** `test(usuarios): digito verificador de cedula (RN-02)` → `feat(usuarios): validar cedula` → `feat(usuarios): registro con verificacion de identidad (RF-02)` → `feat(usuarios): activacion por codigo y bono (RN-04, RN-05)` → `feat(usuarios): autenticacion jwt y bloqueo por intentos (RF-04)` → `feat(auditoria): eventos de solo insercion con hash encadenado` → `feat(billetera): compra de paquetes (RF-05)` → `feat(frontend): pantallas J01, J02 y J02b` → `feat(frontend): lobby y compra J03, J04` → `test(e2e): PA-01 a PA-03`.

**Terminado cuando:** PA-01 a PA-03 aprobadas; cobertura cumplida; KPI-01 (saldo = historial) al 100 %; cada operación crítica de la iteración tiene su evento (KPI-02); release `v0.1.0`.

---

### Iteración 2: Orquestador, tragamonedas y actualización del saldo (Hito H-03)

**Historias:** HU-06 (RF-08 y RF-11). **RNF:** RNF-01, RNF-03 y RNF-08.

**Reglas:** RN-06 (consumo de promocionales primero), RN-10 y RN-11 con los valores por defecto (2.000 fichas diarias y 120 minutos de sesión; la configuración por el jugador llega en la I4), RN-14, RN-15, RN-16 y RN-18 (partida ligada a la configuración vigente).

**ms-orquestador (bd_juegos):** migraciones de Juego, ConfiguracionJuego, ReglaPago, SesionJuego, Partida y Apuesta, con semilla de los tres juegos (ruleta y blackjack deshabilitados hasta la I3) y la configuración inicial con la tabla de pagos. `iniciarSesionJuego`, `registrarApuesta` con la **saga de la sección 4.6**, cierre de sesión por tiempo, `consultarHistorial`, máquina de estados de la partida y registro de juegos por `ruta_servicio` (Registry).

**ms-usuarios:** `registrarMovimiento` para `apuesta`, `premio` y `devolucion` con idempotencia por `id_partida`, consumo promocional primero, validación atómica de saldo y límite diario de apuestas, alerta al 80 % y bloqueo al 100 % hasta las 00:00 de Ecuador (registrados en AlertaLimite y en auditoría).

**ms-tragamonedas (sin BD):** implementa **IJuego**: tres rodillos generados con `secrets.SystemRandom`, apuesta de **10 a 500 fichas**; pagos: tres 7 = 50× la apuesta; tres BAR = 20×; tres A o tres K = 10×; dos símbolos iguales = 2×; sin coincidencias = pierde (los pagos "veces la apuesta" no devuelven la apuesta aparte). Símbolos y probabilidades: decisión abierta D-02.

**Frontend:** J06 Tragamonedas (apuesta, animación de rodillos con el resultado que envía el servidor, premio y saldo actualizado), historial de movimientos en la billetera, lobby con el tragamonedas habilitado y alerta del 80 % cuando el servidor la indique.

**Pruebas:** CP-08 (incluida la frecuencia de símbolos con chi-cuadrado), CP-11 y CP-R03 (100 apuestas concurrentes; petición con monto o premio alterado; identificador de otro usuario), CP-R01 (Locust en `main`), CP-R08 (un juego de prueba registrado sin modificar otros servicios). E2E de **PA-04** (12.500 fichas, apuesta de 50, tres 7 → saldo 14.950; historial con -50 y +2.500) y **PA-05** (apuesta mayor al máximo o al saldo → rechazada, saldo sin cambio). Prueba de compensación: falla del juego después del débito → partida Anulada y devolución.

**Pipeline:** activar en `test` la prueba de concurrencia y en `main` la prueba de carga y el perfil de monitoreo.

**Terminado cuando:** PA-04 y PA-05 aprobadas; p95 ≤ 2 s; 0 saldos negativos; release `v0.2.0`.

---

### Iteración 3: Ruleta europea y blackjack (Hito H-04)

**Historias:** HU-07 (RF-09) y HU-08 (RF-10), integradas al orquestador (TI-13).

**ms-ruleta (sin BD, IJuego):**
- Números del 0 al 36 (colores estándar de la ruleta europea). Apuestas: pleno, docena, columna, rojo/negro, par/impar, 1-18/19-36; varias apuestas por partida con un **total de 20 a 1.000 fichas**.
- Pagos con devolución de la apuesta (RN-16): pleno 35 a 1 (acredita 36× la apuesta), docena o columna 2 a 1 (3×), externas 1 a 1 (2×). **Si sale el 0, se pierden las apuestas externas.**
- Caso de aceptación: 25 fichas al 17 y 50 al rojo; sale el 17 rojo → se acreditan 1.000 fichas y el saldo neto aumenta 925.
- Cada tipo de apuesta es una estrategia de liquidación (Strategy).

**ms-blackjack (sin BD, IJuego):**
- Una mano contra la banca, apuesta de **25 a 800 fichas**, acciones **pedir carta** y **plantarse**; la banca pide hasta 16 y se planta con 17.
- Pagos: mano ganadora 1 a 1 (acredita 2×), blackjack natural 3 a 2 (apuesta 100 → acredita 250), empate devuelve la apuesta, más de 21 o mano inferior pierde.
- El servicio es **sin estado**: el orquestador guarda en `bd_juegos` el estado de la mano y el orden del mazo (nunca se envía el mazo al cliente) y lo pasa en cada acción. Si la sesión se interrumpe, la mano se **anula y se devuelve la apuesta**. Detalles en la decisión D-04.

**ms-orquestador:** habilita ruleta y blackjack; soporta varias apuestas por partida y las transiciones `pedir carta` (En curso → En curso) de la máquina de estados.

**Frontend:** J07 Ruleta (tablero, fichas por apuesta, total, liquidación por apuesta) y J08 Blackjack (mano del jugador y de la banca, botones pedir y plantarse, reglas de la mesa). Ambas con el saldo actualizado tras cada partida.

**Pruebas:** CP-09 (incluido el caso del 0 y la frecuencia de números), CP-10 (natural, empate, pasarse de 21, reglas de la banca e interrupción con devolución), pruebas de integración orquestador-juegos y prueba de contrato IJuego común a los tres juegos. E2E de una partida completa de cada juego.

**Terminado cuando:** los tres juegos operan por el orquestador; regresión de PA-01 a PA-05 en verde; release `v0.3.0`.

---

### Iteración 4: Juego responsable, canje, administración, estadísticas y auditor (Hito H-05)

**Historias:** HU-09 (RF-07), HU-10 (RF-06), HU-11 (RF-12 y RF-13), HU-12 (RF-15) y HU-13 (RF-17). RF-16 (Could) solo si sobra capacidad, previa consulta.

**Reglas:** RN-09 a RN-13, RN-17, RN-18, RN-19 y RN-21.

- **Límites (RF-07, ms-usuarios + orquestador):** configuración de compras diarias (1-5), apuesta diaria (100-5.000) y tiempo de sesión (30-240 min); **reducción inmediata y aumento a las 24 h** (`valor_pendiente`, `fecha_vigencia_cambio`); alerta al 80 % y bloqueo al 100 % hasta las 00:00 de Ecuador; el límite de tiempo **cierra la sesión de juego**; durante el bloqueo solo se consulta saldo y se canjean fichas regulares. **Pausa** de 24 h, 7 d o 30 d que no se puede anular antes de su fin; durante la pausa no se compra ni se juega.
- **Canje (RF-06):** solo fichas regulares, mínimo 100, sin partidas En curso, a USD 0,10 por ficha, con comprobante y evento de auditoría. Caso: 14.800 regulares y 150 promocionales, canje de 5.000 → 9.800 regulares, USD 500,00, promocionales sin cambio.
- **Gestión de usuarios (RF-12):** búsqueda de jugadores con **cédula enmascarada**, suspender o reactivar con motivo; el jugador suspendido es desconectado; **no existe ninguna operación para modificar saldos ni resultados** (RN-19).
- **Configuración de juegos (RF-13, RN-18):** habilitar o deshabilitar juegos, nuevos rangos y tabla de pagos como **nueva versión** de `ConfiguracionJuego` (mínimo < máximo, multiplicadores > 0), aplicada solo a partidas nuevas, publicada al jugador y auditada con los valores anterior y nuevo.
- **Estadísticas (RF-15, ms-estadisticas):** usuarios registrados, partidas por juego y por día, fichas compradas, apostadas y pagadas, retorno al jugador; filtros hoy, 7 y 30 días; mensaje "Sin datos" si no hay actividad; resúmenes en `ResumenEstadistico`, obtenidos por IUsuarios e IOrquestadorJuegos (nunca leyendo otra base).
- **Auditor (RF-17, RN-21):** filtros por usuario, tipo de evento y fecha; exportación **CSV y PDF** registrada en `ReporteExportado`; revisión de alertas, bloqueos y pausas; observaciones de revisión; verificación de la cadena de hashes; **solo lectura**: todo intento de modificación se rechaza y se audita, y sus consultas y exportaciones también quedan en auditoría. El administrador no puede consultar la auditoría.

**Frontend:** J05 Juego responsable, J09 Límite alcanzado, J04b Canje, A01 Estadísticas, A02 Usuarios, A03 Configuración de juegos y A04 Auditoría; menús y rutas según el rol.

**Pruebas:** CP-06, CP-07, CP-12, CP-13, CP-15, CP-16 (si aplica), CP-17 y CP-R07 (pantallas sin superposición en 360, 1366 y 1920 px con Playwright); E2E de **PA-06, PA-07, PA-08 y PA-09**; KPI-03 (100 % de bloqueos correctos).

**Terminado cuando:** PA-01 a PA-09 en verde en `main`; release `v0.4.0`.

---

### Iteración de cierre: Versión candidata (Hito H-06)

TI-19: regresión completa, prueba de carga final, prueba de respaldo y restauración, revisión de seguridad (Trivy, pip-audit, npm audit sin hallazgos altos o críticos), verificación de la cadena de auditoría, actualización de `README.md`, `docs/` (arquitectura final, matriz de trazabilidad, guía de despliegue y reversión) y release **`v1.0.0`** desplegado en el entorno `produccion` con aprobación manual.

---

## 9. Lista de cierre de cada iteración

1. Todas las historias de la iteración con sus pruebas en verde y la cobertura sobre el umbral.
2. PR `dev` → `test` con `ci-test.yml` en verde y fusión.
3. PR `test` → `main` con la prueba final en verde. **Pregunta al usuario antes de fusionar en `main`.**
4. Tag `vX.Y.Z` y GitHub Release con notas; recordatorio al usuario para aprobar el despliegue del entorno `produccion`.
5. Prueba de respaldo y restauración (desde la I1).
6. Acta en `docs/actas/iteracion-N.md`: historias completadas, pruebas de aceptación ejecutadas y resultado, KPI-01 a KPI-08 aplicables, defectos abiertos, métricas de entrega del pipeline y espacio para la decisión del cliente académico (aceptada, aceptada con observaciones o rechazada).
7. `CLAUDE.md` y la matriz de trazabilidad actualizados.
8. Resumen breve al usuario y la pregunta: **"Iteración N completada. ¿Deseas continuar con la Iteración N+1?"**. Espera la respuesta.

---

## 10. Decisiones abiertas (pregúntalas al iniciar la iteración indicada)

No están definidas en la planificación. Presenta tu propuesta y espera la confirmación del usuario antes de implementarlas.

| ID | Iteración | Pregunta | Propuesta por defecto |
|---|---|---|---|
| D-01 | I1 | El DER define `cedula VARCHAR(10) UNIQUE`, pero RNF-04 exige cifrarla en reposo y un valor cifrado no cabe ni se puede indexar en ese tipo. | Columnas `cedula_cifrada` (texto cifrado) y `cedula_hash` (HMAC-SHA256, `UNIQUE`, para detectar duplicados) y `fecha_nacimiento_cifrada`; documentar el cambio en un ADR para actualizar el DER. |
| D-02 | I2 | Símbolos y probabilidades del tragamonedas (la tabla solo nombra 7, BAR, A y K) y si "tres símbolos iguales" sin premio propio pagan como "dos iguales". | Seis símbolos equiprobables (7, BAR, A, K, Q, J); tres Q o tres J pagan 2×; reportar el retorno al jugador teórico en el ADR antes de fijarlo. |
| D-03 | I2 | Si una apuesta mezcla fichas promocionales y regulares, ¿cómo se reparte el premio? (RN-06 dice que el premio de fichas promocionales es promocional). | Reparto proporcional a la porción promocional y regular de la apuesta, con redondeo hacia abajo en la parte promocional. |
| D-04 | I3 | Blackjack: número de barajas y caso de blackjack natural de la banca. | Una baraja de 52 cartas barajada por mano; natural contra natural = empate; la banca revela su segunda carta al final. |
| D-05 | I4 | ¿El límite diario de apuestas cuenta también las fichas promocionales? | Sí: cuenta el total apostado, sin importar el tipo de ficha. |

**D-05, decisión confirmada:** el límite diario cuenta solo las fichas regulares. Véase [ADR-010](docs/adr/ADR-010-limite-diario-de-fichas-regulares.md).

---

## Apéndice A. Reglas de negocio (fuente de verdad)

| ID | Regla | Acción si no se cumple | Responsable |
|---|---|---|---|
| RN-01 | Solo crean cuenta personas de 18 años o más según la fecha de nacimiento. | Rechazo con motivo; intento en auditoría. | ms-usuarios |
| RN-02 | Cédula de 10 dígitos con dígito verificador válido, confirmada por el servicio de identidad con fecha de nacimiento coincidente. | Rechazo. Si el servicio no responde, registro pendiente y cuenta sin activar. | ms-usuarios + identidad |
| RN-03 | Una cédula y un correo solo se asocian a una cuenta. | Rechazo por cuenta duplicada. | ms-usuarios |
| RN-04 | Activación con código de 6 dígitos al correo, válido 15 min, máximo 5 intentos. | Se puede pedir un código nuevo. Una cuenta inactiva no compra ni juega. | ms-usuarios + correo |
| RN-05 | Al activar se acreditan 150 fichas promocionales, una sola vez por cédula. | Si la cédula ya recibió el bono, no se acredita. | ms-usuarios |
| RN-06 | Las fichas promocionales solo sirven para apostar y se consumen antes que las regulares; los premios obtenidos con ellas son promocionales. | No se pueden canjear. | ms-usuarios |
| RN-07 | 1 ficha = USD 0,10 simulados, en compra y en canje. | No aplica. | ms-usuarios |
| RN-08 | Paquetes de 500, 1.000, 2.500 o 5.000 fichas. | Otros montos se rechazan. | ms-usuarios |
| RN-09 | Límite diario de compras entre 1 y 5 (defecto 3). | Al alcanzarlo, compras bloqueadas hasta las 00:00. | ms-usuarios |
| RN-10 | Límite diario de apuestas entre 100 y 5.000 fichas (defecto 2.000) y tiempo máximo de sesión entre 30 y 240 min (defecto 120). | Valores fuera de rango se rechazan. | ms-usuarios + orquestador |
| RN-11 | Al 80 % de un límite, alerta. Al 100 %, bloqueo de apuestas o compras hasta las 00:00 (hora de Ecuador) o cierre de la sesión de juego si el límite es de tiempo. | Durante el bloqueo solo se consulta saldo y se canjean fichas regulares. | ms-usuarios + orquestador |
| RN-12 | Reducir un límite aplica de inmediato; aumentarlo aplica 24 h después de la solicitud. | No aplica. | ms-usuarios |
| RN-13 | Pausa de la cuenta de 24 h, 7 d o 30 d. | Durante la pausa no compra ni juega; no se puede anular antes del vencimiento. | ms-usuarios |
| RN-14 | Cada apuesta entre el mínimo y el máximo del juego, sin superar el saldo ni el límite diario. | Rechazo con motivo. | orquestador + ms-usuarios |
| RN-15 | Resultado aleatorio en el servidor; premio según la tabla de pagos publicada. | No aplica. | servicios de juego |
| RN-16 | Al cerrar la partida se descuenta la apuesta y, si gana, se acredita el premio. En pagos "a 1" también se devuelve la apuesta. | Partida interrumpida: se anula y se devuelve la apuesta. | orquestador + ms-usuarios |
| RN-17 | Solo se canjean fichas regulares, mínimo 100, sin partidas en curso. | Rechazo con motivo. | ms-usuarios |
| RN-18 | El administrador cambia rangos y tabla de pagos de forma anticipada: se publican y aplican a partidas nuevas. | Las partidas en curso conservan sus condiciones. | orquestador |
| RN-19 | El administrador suspende o reactiva cuentas, pero no modifica saldos ni resultados. | No aplica. | ms-usuarios |
| RN-20 | Toda operación crítica (acceso, compra, canje, apuesta, resultado, alerta o bloqueo, suspensión, cambio de configuración) se audita con fecha, hora, usuario, IP y detalle. | Los registros no se editan ni eliminan. | ms-auditoria |
| RN-21 | El auditor tiene solo lectura sobre auditoría, estadísticas y casos de juego responsable, y revisa los cambios del administrador. | No modifica cuentas, configuraciones ni saldos; el intento se rechaza y se audita. | Control de acceso |

**Tabla de pagos inicial (semilla de `regla_pago`):**

| Juego | Combinación o apuesta | Pago | Fichas acreditadas por 1 ficha apostada |
|---|---|---|---|
| Tragamonedas | Tres 7 | 50 veces la apuesta | 50 |
| Tragamonedas | Tres BAR | 20 veces la apuesta | 20 |
| Tragamonedas | Tres A o tres K | 10 veces la apuesta | 10 |
| Tragamonedas | Dos símbolos iguales | 2 veces la apuesta | 2 |
| Tragamonedas | Sin coincidencias | Pierde | 0 |
| Ruleta europea | Pleno | 35 a 1 | 36 |
| Ruleta europea | Docena o columna | 2 a 1 | 3 |
| Ruleta europea | Rojo/negro, par/impar, 1-18/19-36 | 1 a 1 | 2 |
| Ruleta europea | Sale el 0 | Se pierden las apuestas externas | 0 |
| Blackjack | Mano ganadora | 1 a 1 | 2 |
| Blackjack | Blackjack natural | 3 a 2 | 2,5 |
| Blackjack | Empate | Devuelve la apuesta | 1 |
| Blackjack | Más de 21 o menor que la banca | Pierde | 0 |

**Rangos de apuesta iniciales:** tragamonedas 10-500 por partida; ruleta 20-1.000 en total por partida; blackjack 25-800 por mano.

**Otros valores fijos:** contraseña de 10 o más caracteres con letras y números; bloqueo de 15 min tras 3 intentos; sesión inactiva 30 min; código de activación de 6 dígitos, 15 min y 5 intentos; timeout del servicio de identidad 10 s; zona horaria America/Guayaquil.

---

## Apéndice B. Modelo de datos (DER)

Tipos y restricciones del diccionario de datos. Todas las claves primarias son UUID. "FK lógica" significa referencia entre bases de datos distintas, sin restricción física.

### `bd_usuarios` (ms-usuarios)

**Persona** (`persona`): Datos personales verificados de quien usa el sistema, separados de las credenciales de acceso.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_persona | UUID | PK | Identificador único de la persona. |
| cedula | VARCHAR(10) | UNIQUE, NOT NULL | Cédula ecuatoriana de 10 dígitos con dígito verificador válido (RN-02, RN-03). |
| nombres | VARCHAR(60) | NOT NULL | Nombres de la persona. |
| apellidos | VARCHAR(60) | NOT NULL | Apellidos de la persona. |
| fecha_nacimiento | DATE | NOT NULL | Fecha de nacimiento; debe acreditar 18 años o más al registrarse (RN-01). |
| estado_verificacion | VARCHAR(20) | NOT NULL | Pendiente, verificada o rechazada según el servicio de verificación de identidad. |
| fecha_verificacion | TIMESTAMP | NULL | Fecha y hora de la respuesta del servicio de verificación. |

**Usuario** (`usuario`): Perfil de acceso de una persona: credenciales, estado de la cuenta y controles de autenticación.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_usuario | UUID | PK | Identificador único del usuario. |
| id_persona | UUID | FK, UNIQUE, NOT NULL | Persona asociada al usuario (relación 1 a 1). |
| correo | VARCHAR(100) | UNIQUE, NOT NULL | Correo de acceso y de envío del código de activación (RN-03). |
| nombre_usuario | VARCHAR(40) | UNIQUE, NOT NULL | Alias visible dentro de la aplicación. |
| contrasena_hash | VARCHAR(255) | NOT NULL | Hash con sal (bcrypt) de la contraseña; no se almacena texto plano (RNF-02). |
| estado_cuenta | VARCHAR(20) | NOT NULL | Pendiente de verificación, pendiente de activación, activa, bloqueada, pausada, suspendida o rechazada. |
| intentos_fallidos | SMALLINT | NOT NULL, DEFAULT 0 | Intentos de acceso fallidos consecutivos; al tercero la cuenta se bloquea 15 minutos (RF-04). |
| segundo_factor | BOOLEAN | NOT NULL | Indica si el usuario debe validar un segundo factor (administrador y auditor). |
| consentimiento_datos | BOOLEAN | NOT NULL | Aceptación del tratamiento de datos personales (LOPDP). |
| fecha_registro | TIMESTAMP | NOT NULL | Fecha y hora de creación del usuario. |
| ultimo_acceso | TIMESTAMP | NULL | Fecha y hora del último inicio de sesión exitoso. |
| bloqueo_hasta | TIMESTAMP | NULL | Fin del bloqueo temporal por intentos fallidos. |

**Rol** (`rol`): Catálogo de roles del sistema.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_rol | UUID | PK | Identificador único del rol. |
| nombre_rol | VARCHAR(30) | UNIQUE, NOT NULL | Jugador, administrador o auditor de cumplimiento. |
| descripcion_rol | VARCHAR(200) | NULL | Alcance de los permisos del rol. |

**UsuarioRol** (`usuario_rol`): Tabla intermedia que resuelve la relación N a M entre usuarios y roles.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_usuario_rol | UUID | PK | Identificador único de la asignación. |
| id_usuario | UUID | FK, NOT NULL | Usuario al que se asigna el rol; UNIQUE junto con id_rol. |
| id_rol | UUID | FK, NOT NULL | Rol asignado. |
| fecha_asignacion | TIMESTAMP | NOT NULL | Fecha y hora de la asignación. |
| estado_asignacion | VARCHAR(20) | NOT NULL | Vigente o revocada; un rol revocado no otorga permisos. |

**CodigoActivacion** (`codigo_activacion`): Códigos de 6 dígitos enviados al correo para activar la cuenta (RN-04).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_codigo | UUID | PK | Identificador único del código. |
| id_usuario | UUID | FK, NOT NULL | Usuario que recibe el código. |
| codigo_hash | VARCHAR(255) | NOT NULL | Hash del código; el valor en claro solo viaja en el correo. |
| fecha_emision | TIMESTAMP | NOT NULL | Fecha y hora de envío. |
| fecha_expiracion | TIMESTAMP | NOT NULL | Fecha de emisión más 15 minutos. |
| intentos_codigo | SMALLINT | NOT NULL, CHECK (0 a 5) | Intentos de validación usados; máximo 5. |
| utilizado | BOOLEAN | NOT NULL | Indica si el código ya activó la cuenta. |

**Billetera** (`billetera`): Saldo de fichas del jugador, separado en fichas regulares y promocionales.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_billetera | UUID | PK | Identificador único de la billetera. |
| id_usuario | UUID | FK, UNIQUE, NOT NULL | Jugador propietario; un jugador tiene una sola billetera. |
| saldo_regular | INTEGER | NOT NULL, CHECK (>= 0) | Fichas compradas o ganadas con fichas regulares; son canjeables. |
| saldo_promocional | INTEGER | NOT NULL, CHECK (>= 0) | Fichas de bono; solo sirven para apostar (RN-06). |
| fecha_actualizacion | TIMESTAMP | NOT NULL | Fecha y hora del último movimiento. |

**PaqueteFichas** (`paquete_fichas`): Catálogo de paquetes de compra (RN-08).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_paquete | UUID | PK | Identificador único del paquete. |
| cantidad_fichas | INTEGER | UNIQUE, NOT NULL | 500, 1.000, 2.500 o 5.000 fichas. |
| precio_simulado | DECIMAL(10,2) | NOT NULL | Precio en dinero simulado (1 ficha = USD 0,10). |
| paquete_activo | BOOLEAN | NOT NULL | Indica si el paquete se ofrece al jugador. |

**Transaccion** (`transaccion`): Movimiento de fichas de una billetera; cada fila es inmutable.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_transaccion | UUID | PK | Identificador único de la transacción. |
| id_billetera | UUID | FK, NOT NULL | Billetera afectada. |
| id_paquete | UUID | FK, NULL | Paquete comprado; solo en transacciones de compra. |
| id_partida | UUID | FK lógica, NULL | Partida que originó la apuesta, el premio o la devolución (BD Juegos). |
| tipo_transaccion | VARCHAR(20) | NOT NULL | Compra, canje, bono, apuesta, premio o devolución. |
| tipo_ficha | VARCHAR(15) | NOT NULL | Regular o promocional. |
| monto_fichas | INTEGER | NOT NULL, CHECK (> 0) | Cantidad de fichas del movimiento. |
| valor_simulado | DECIMAL(10,2) | NULL | Valor en dinero simulado en compras y canjes. |
| saldo_resultante | INTEGER | NOT NULL | Saldo del tipo de ficha después del movimiento. |
| fecha_transaccion | TIMESTAMP | NOT NULL | Fecha y hora del movimiento. |

**ParametroLimite** (`parametro_limite`): Rangos permitidos y valores por defecto de cada tipo de límite (RN-09, RN-10).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_parametro | UUID | PK | Identificador único del parámetro. |
| tipo_limite | VARCHAR(30) | UNIQUE, NOT NULL | Compras diarias, apuesta diaria o tiempo de sesión. |
| unidad | VARCHAR(15) | NOT NULL | Compras, fichas o minutos. |
| valor_minimo | INTEGER | NOT NULL | Valor mínimo permitido (1, 100 o 30). |
| valor_maximo | INTEGER | NOT NULL | Valor máximo permitido (5, 5.000 o 240). |
| valor_defecto | INTEGER | NOT NULL | Valor inicial (3, 2.000 o 120). |

**LimiteJuego** (`limite_juego`): Límite de juego responsable configurado por un jugador.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_limite | UUID | PK | Identificador único del límite. |
| id_usuario | UUID | FK, NOT NULL | Jugador que configura el límite; UNIQUE junto con id_parametro. |
| id_parametro | UUID | FK, NOT NULL | Tipo de límite y su rango. |
| valor_limite | INTEGER | NOT NULL | Valor vigente dentro del rango del parámetro. |
| valor_pendiente | INTEGER | NULL | Aumento solicitado que se aplica 24 horas después (RN-12). |
| fecha_vigencia_cambio | TIMESTAMP | NULL | Momento en que el aumento pendiente entra en vigencia. |
| fecha_actualizacion | TIMESTAMP | NOT NULL | Fecha y hora del último cambio. |

**AlertaLimite** (`alerta_limite`): Alertas al 80 % y bloqueos al 100 % de un límite (RN-11).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_alerta | UUID | PK | Identificador único de la alerta. |
| id_limite | UUID | FK, NOT NULL | Límite que generó la alerta. |
| porcentaje_consumo | SMALLINT | NOT NULL, CHECK (80 o 100) | Porcentaje del límite alcanzado. |
| accion_aplicada | VARCHAR(20) | NOT NULL | Alerta, bloqueo hasta las 00:00 o cierre de sesión. |
| fecha_alerta | TIMESTAMP | NOT NULL | Fecha y hora de la alerta. |

**PausaJuego** (`pausa_juego`): Pausas voluntarias de la cuenta (RN-13).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_pausa | UUID | PK | Identificador único de la pausa. |
| id_usuario | UUID | FK, NOT NULL | Jugador que solicita la pausa. |
| duracion | VARCHAR(10) | NOT NULL | 24 horas, 7 días o 30 días. |
| fecha_inicio | TIMESTAMP | NOT NULL | Inicio de la pausa. |
| fecha_fin | TIMESTAMP | NOT NULL | Vencimiento de la pausa; no se puede anular antes. |


### `bd_juegos` (ms-orquestador; los juegos no tienen base de datos)

**Juego** (`juego`): Catálogo de juegos registrados en el orquestador.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_juego | UUID | PK | Identificador único del juego. |
| nombre_juego | VARCHAR(40) | UNIQUE, NOT NULL | Tragamonedas, ruleta europea o blackjack. |
| tipo_juego | VARCHAR(20) | NOT NULL | Categoría del juego (máquina, mesa o cartas). |
| ruta_servicio | VARCHAR(200) | NOT NULL | Dirección del microservicio que el orquestador invoca. |
| habilitado | BOOLEAN | NOT NULL | Indica si el juego acepta partidas nuevas. |

**ConfiguracionJuego** (`configuracion_juego`): Versión de los rangos de apuesta de un juego (RN-18).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_configuracion | UUID | PK | Identificador único de la configuración. |
| id_juego | UUID | FK, NOT NULL | Juego configurado. |
| apuesta_minima | INTEGER | NOT NULL, CHECK (> 0) | Apuesta mínima por partida. |
| apuesta_maxima | INTEGER | NOT NULL, CHECK (>= apuesta_minima) | Apuesta máxima por partida. |
| version_config | SMALLINT | NOT NULL | Número de versión; UNIQUE junto con id_juego. |
| fecha_vigencia | TIMESTAMP | NOT NULL | Desde cuándo aplica a partidas nuevas. |
| vigente | BOOLEAN | NOT NULL | Solo una configuración vigente por juego. |

**ReglaPago** (`regla_pago`): Filas de la tabla de pagos de una configuración.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_regla_pago | UUID | PK | Identificador único de la regla. |
| id_configuracion | UUID | FK, NOT NULL | Configuración a la que pertenece. |
| combinacion | VARCHAR(50) | NOT NULL | Combinación o tipo de apuesta (7-7-7, pleno, docena, blackjack). |
| multiplicador | DECIMAL(6,2) | NOT NULL, CHECK (> 0) | Pago de la combinación (x50, 35 a 1, 3 a 2). |
| descripcion_regla | VARCHAR(200) | NULL | Texto publicado al jugador. |

**SesionJuego** (`sesion_juego`): Sesión de juego de un jugador; controla el tiempo máximo de sesión.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_sesion | UUID | PK | Identificador único de la sesión. |
| id_usuario | UUID | FK lógica, NOT NULL | Jugador que inicia la sesión (BD Usuarios). |
| fecha_inicio | TIMESTAMP | NOT NULL | Inicio de la sesión. |
| fecha_fin | TIMESTAMP | NULL | Cierre de la sesión. |
| minutos_jugados | SMALLINT | NOT NULL | Minutos acumulados para el límite de tiempo. |
| estado_sesion | VARCHAR(20) | NOT NULL | Abierta, cerrada por el jugador o cerrada por límite. |

**Partida** (`partida`): Partida de un juego dentro de una sesión.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_partida | UUID | PK | Identificador único de la partida. |
| id_sesion | UUID | FK, NOT NULL | Sesión en la que se juega. |
| id_configuracion | UUID | FK, NOT NULL | Configuración vigente al iniciar la partida (RN-18). |
| estado_partida | VARCHAR(20) | NOT NULL | En curso, cerrada o anulada. |
| resultado | VARCHAR(200) | NULL | Resultado generado en el servidor (símbolos, número o manos). |
| monto_apostado | INTEGER | NOT NULL, CHECK (> 0) | Total apostado en la partida. |
| monto_premio | INTEGER | NOT NULL, DEFAULT 0 | Premio acreditado; 0 si no hubo premio. |
| fecha_inicio | TIMESTAMP | NOT NULL | Inicio de la partida. |
| fecha_cierre | TIMESTAMP | NULL | Cierre o anulación de la partida. |

**Apuesta** (`apuesta`): Apuesta individual de una partida; la ruleta admite varias por partida.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_apuesta | UUID | PK | Identificador único de la apuesta. |
| id_partida | UUID | FK, NOT NULL | Partida a la que pertenece. |
| tipo_apuesta | VARCHAR(30) | NOT NULL | Línea, pleno, docena, columna, color o mano. |
| seleccion | VARCHAR(50) | NOT NULL | Número, docena o casilla elegida. |
| monto_apuesta | INTEGER | NOT NULL, CHECK (> 0) | Fichas apostadas. |
| monto_pago | INTEGER | NOT NULL, DEFAULT 0 | Fichas pagadas por la apuesta. |


### `bd_auditoria` (ms-auditoria y ms-estadisticas)

**TipoEvento** (`tipo_evento`): Catálogo de eventos auditables (RN-20).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_tipo_evento | UUID | PK | Identificador único del tipo de evento. |
| nombre_evento | VARCHAR(50) | UNIQUE, NOT NULL | Acceso, compra, canje, apuesta, resultado, alerta, suspensión o cambio de configuración. |
| modulo_origen | VARCHAR(30) | NOT NULL | Microservicio que emite el evento. |
| criticidad | VARCHAR(10) | NOT NULL | Alta, media o baja. |

**EventoAuditoria** (`evento_auditoria`): Registro de solo inserción de cada operación crítica.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_evento | UUID | PK | Identificador único del evento. |
| id_tipo_evento | UUID | FK, NOT NULL | Tipo del evento. |
| id_usuario | UUID | FK lógica, NULL | Usuario que ejecuta la acción; nulo en eventos del sistema (BD Usuarios). |
| fecha_evento | TIMESTAMP | NOT NULL | Fecha y hora del evento. |
| descripcion_evento | VARCHAR(500) | NOT NULL | Detalle legible de la operación. |
| datos_anteriores | TEXT | NULL | Estado previo del dato modificado (JSON). |
| datos_nuevos | TEXT | NULL | Estado posterior del dato modificado (JSON). |
| ip_origen | VARCHAR(45) | NOT NULL | Dirección IPv4 o IPv6 de origen. |
| hash_anterior | VARCHAR(64) | NOT NULL | Hash del evento previo; encadena los registros. |
| hash_evento | VARCHAR(64) | UNIQUE, NOT NULL | Hash SHA-256 del evento; permite detectar alteraciones. |

**ObservacionRevision** (`observacion_revision`): Observaciones del auditor de cumplimiento sobre un evento (RF-17).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_observacion | UUID | PK | Identificador único de la observación. |
| id_evento | UUID | FK, NOT NULL | Evento revisado. |
| id_usuario | UUID | FK lógica, NOT NULL | Auditor que registra la observación (BD Usuarios). |
| texto_observacion | VARCHAR(500) | NOT NULL | Contenido de la observación. |
| estado_revision | VARCHAR(20) | NOT NULL | Abierta o cerrada. |
| fecha_observacion | TIMESTAMP | NOT NULL | Fecha y hora del registro. |

**ReporteExportado** (`reporte_exportado`): Reportes de auditoría exportados por el auditor.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_reporte | UUID | PK | Identificador único del reporte. |
| id_usuario | UUID | FK lógica, NOT NULL | Auditor que exporta (BD Usuarios). |
| filtros_aplicados | VARCHAR(500) | NOT NULL | Usuario, tipo de evento y período usados en la consulta. |
| formato | VARCHAR(10) | NOT NULL | CSV o PDF. |
| total_eventos | INTEGER | NOT NULL | Cantidad de eventos incluidos. |
| fecha_generacion | TIMESTAMP | NOT NULL | Fecha y hora de la exportación. |

**ResumenEstadistico** (`resumen_estadistico`): Indicadores consolidados por juego y período (RF-15).

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id_resumen | UUID | PK | Identificador único del resumen. |
| id_juego | UUID | FK lógica, NULL | Juego resumido; nulo para el total general (BD Juegos). |
| periodo_inicio | DATE | NOT NULL | Inicio del período. |
| periodo_fin | DATE | NOT NULL | Fin del período. |
| usuarios_activos | INTEGER | NOT NULL | Jugadores con al menos una partida en el período. |
| partidas_jugadas | INTEGER | NOT NULL | Partidas cerradas en el período. |
| fichas_apostadas | BIGINT | NOT NULL | Total de fichas apostadas. |
| fichas_pagadas | BIGINT | NOT NULL | Total de fichas pagadas en premios. |
| retorno_jugador | DECIMAL(5,2) | NOT NULL | Fichas pagadas / fichas apostadas × 100. |

---

## Apéndice C. Máquinas de estado (diagrama de estados)

Los nombres de los estados coinciden con los valores de `usuario.estado_cuenta` y `partida.estado_partida`.

**Cuenta de usuario**

| Origen | Evento [condición] | Destino | Regla |
|---|---|---|---|
| Inicial | registrar | Pendiente de verificación | RN-02 |
| Pendiente de verificación | respuesta de verificación [identidad confirmada y edad ≥ 18] | Pendiente de activación | RN-01, RN-04 |
| Pendiente de verificación | respuesta de verificación [identidad rechazada, menor de edad o cuenta duplicada] | Rechazada | RN-01 a RN-03 |
| Rechazada | notificar rechazo | Final | RN-01 a RN-03 |
| Pendiente de activación | validar código [código vigente] | Activa | RN-04, RN-05 |
| Pendiente de activación | solicitar nuevo código [código vencido o 5 intentos] | Pendiente de activación | RN-04 |
| Activa | acceso fallido [intentos = 3] | Bloqueada | RF-04 |
| Bloqueada | fin del bloqueo [15 minutos] | Activa | RF-04 |
| Activa | solicitar pausa [24 h, 7 d o 30 d] | Pausada | RN-13 |
| Pausada | fin de la pausa | Activa | RN-13 |
| Activa | suspender [motivo registrado] | Suspendida | RN-19 |
| Suspendida | reactivar | Activa | RN-19 |

**Partida**

| Origen | Evento [condición] | Destino | Regla |
|---|---|---|---|
| Inicial | apuesta aceptada [rango, saldo y límite válidos] | En curso | RN-14 |
| En curso | pedir carta [blackjack] | En curso | RF-10 |
| En curso | resultado calculado | Cerrada | RN-15 |
| En curso | interrupción o falla | Anulada | RN-16 |
| Cerrada | liquidar partida | Final | RN-15, RN-16 |
| Anulada | devolver apuesta | Final | RN-16 |

Ninguna partida Cerrada o Anulada vuelve a En curso. Cualquier otra transición se rechaza en el dominio.

---

## Apéndice D. Pruebas de aceptación

| ID | Escenario | Resultado esperado | Iteración |
|---|---|---|---|
| PA-01 | Aspirante de 20 años con cédula válida no registrada envía el formulario y confirma el código. | Cuenta activa con 150 fichas promocionales; eventos de registro y activación en auditoría. | I1 |
| PA-02 | Aspirante de 17 años o con cédula ya registrada. | Registro rechazado con motivo; intento en auditoría. | I1 |
| PA-03 | Jugador con 12.500 fichas y 1 de 3 compras usadas compra 2.500; variante con 3 de 3 compras usadas. | Saldo 15.000 y compra de USD 250,00 en movimientos y auditoría; en la variante, compra bloqueada hasta las 00:00. | I1 |
| PA-04 | Jugador con 12.500 fichas apuesta 50 en tragamonedas y obtiene tres 7. | Saldo final 14.950; historial con -50 y +2.500. | I2 |
| PA-05 | Apuesta mayor al máximo del juego o al saldo disponible. | Rechazada con motivo; saldo sin cambio. | I2 |
| PA-06 | Jugador con 14.800 fichas regulares y 150 promocionales canjea 5.000. | Saldo regular 9.800, USD 500,00 acreditados, promocionales sin cambio. | I4 |
| PA-07 | Jugador con límite de 2.000 apuesta hasta 1.600 y luego hasta 2.000. | Alerta al llegar a 1.600 y bloqueo de apuestas hasta las 00:00 al llegar a 2.000. | I4 |
| PA-08 | Administrador suspende una cuenta y cambia la apuesta máxima de la ruleta. | El suspendido no ingresa; el cambio aplica a partidas nuevas; ambas acciones en auditoría. | I4 |
| PA-09 | Auditor filtra los eventos de un jugador, exporta el reporte e intenta suspender una cuenta. | Reporte con todos los eventos del filtro; suspensión rechazada y registrada en auditoría. | I4 |

Casos de prueba de requisitos: CP-01 a CP-17 (uno por RF) y CP-R01 a CP-R08 (uno por RNF), con los escenarios descritos en las fichas de requisitos de `docs/`.

---

## Apéndice E. Roles y permisos

| Rol | Ver | Crear o ejecutar | Modificar o aprobar | Restricciones |
|---|---|---|---|---|
| Visitante | Inicio y tabla de pagos. | Registro. | Nada. | No compra ni juega. |
| Jugador | Su perfil, saldo, movimientos, historial de partidas y límites. | Comprar y canjear fichas, apostar, configurar límites, pausar la cuenta. | Correo, contraseña y reducción inmediata de límites. | No ve datos de otros jugadores ni la auditoría; no elimina su historial. |
| Administrador | Usuarios (cédula enmascarada) y estadísticas. | Configuración de juegos y límites por defecto. | Suspender o reactivar cuentas; rangos y tabla de pagos (RN-18). | No modifica saldos ni resultados; no consulta, edita ni elimina la auditoría; segundo factor obligatorio; no tiene billetera. |
| Auditor de cumplimiento | Auditoría completa (incluidas las acciones del administrador), estadísticas, alertas, bloqueos y pausas. | Exportar reportes y registrar observaciones. | Nada. | Solo lectura; sus consultas y exportaciones se auditan; segundo factor obligatorio; no tiene billetera. |

---

**Primera acción:** confirma que leíste este documento, revisa los archivos de `docs/` si existen y comienza la **Iteración 0** mostrando su plan.
