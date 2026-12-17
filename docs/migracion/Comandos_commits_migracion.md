# Comandos de los 40 commits de migración

Ejecuten los bloques en **PowerShell**, desde la raíz del repositorio nuevo. Las rutas se resuelven desde la raíz del monorepo, con `frontend/`, `services/` y `.github/` al mismo nivel. Todos los archivos proceden del repositorio original de Casino Virtual.

[Plan e instrucciones de integración](Plan_commits_migracion.md) · [Inventario por commit](Inventario_commits_migracion.csv) · [Pull requests por iteración](Pull_requests_migracion.md)

En Fedora, Linux o Git Bash también puedes usar [el aplicador de I1 a I4](README.md).

## Preparación única · Marcos

Desde una carpeta nueva y vacía, inicializa Git. Sustituye la URL de ejemplo por la del repositorio nuevo, creado vacío en GitHub. El remoto `origen-migracion` aporta los objetos históricos para restaurar archivos específicos.

```powershell
git init -b dev
git remote add origin 'https://github.com/PROPIETARIO/REPO-NUEVO.git'
git remote add origen-migracion 'https://github.com/IMarcusDev/Proyecto_Miksinito_Preview.git'
git fetch --no-tags origen-migracion main
```

Ejecuta el bloque **I0-M1** en `dev`. Luego publica las tres ramas de base desde ese mismo primer commit.

```powershell
git branch test
git branch main
git push -u origin main
git push -u origin dev test
git switch -c migracion/i0-marcos dev
```

## Preparación única · Mateo

Clona el repositorio nuevo después de publicado **I0-M1**. Desde el clon ejecuta estos comandos para obtener los snapshots y crear tu rama sobre la misma base.

```powershell
git remote add origen-migracion 'https://github.com/IMarcusDev/Proyecto_Miksinito_Preview.git'
git fetch --no-tags origen-migracion main
git switch -c migracion/i0-mateo origin/dev
```

Después de I0-M1 ambos pueden ejecutar sus commits de I0 en paralelo. En las siguientes iteraciones cada persona crea su rama desde el cierre anterior en `origin/dev`. Copien los bloques en orden numérico dentro de cada rama. El ejemplo crea la rama de Marcos para I1.

```powershell
git fetch origin
git fetch --no-tags origen-migracion main
git switch -c migracion/i1-marcos origin/dev
```

Mateo usa el mismo comando de descarga y crea `migracion/i1-mateo` desde `origin/dev`. Descarguen `main` del repositorio anterior. Los SHA de I1 a I4 sirven como fuente para
restaurar rutas individuales. Las ramas personales se crean desde el `dev` del repositorio nuevo.

Cada bloque restaura las rutas del snapshot, ejecuta `git add` y crea el commit con el mensaje acordado. La segunda restauración aplica al índice los modos originales de Git. Las eliminaciones se preparan con `git add --all`. Empiecen cada bloque con el árbol de trabajo limpio.


## Iteración 0

### I0-M1 · Marcos Escobar

Este es el primer commit real del repositorio. Se ejecuta directamente en `dev` antes de crear las ramas personales.

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.editorconfig'
    '.gitattributes'
    '.gitignore'
    'README.md'
    'VERSION'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'chore(repo): inicializar el monorepo casino virtual'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-M2 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'gateway/.dockerignore'
    'gateway/Dockerfile'
    'gateway/README.md'
    'gateway/app/__init__.py'
    'gateway/app/api/__init__.py'
    'gateway/app/api/dependencias.py'
    'gateway/app/api/errores.py'
    'gateway/app/api/proxy.py'
    'gateway/app/api/salud.py'
    'gateway/app/application/__init__.py'
    'gateway/app/application/enrutamiento.py'
    'gateway/app/application/salud.py'
    'gateway/app/application/salud_agregada.py'
    'gateway/app/application/seguridad.py'
    'gateway/app/domain/__init__.py'
    'gateway/app/domain/errores.py'
    'gateway/app/infrastructure/__init__.py'
    'gateway/app/infrastructure/configuracion.py'
    'gateway/app/infrastructure/http.py'
    'gateway/app/infrastructure/limite_tasa.py'
    'gateway/app/infrastructure/observabilidad.py'
    'gateway/app/infrastructure/proxy.py'
    'gateway/app/infrastructure/seguridad.py'
    'gateway/app/main.py'
    'gateway/docker-entrypoint.sh'
    'gateway/pyproject.toml'
    'gateway/tests/__init__.py'
    'gateway/tests/conftest.py'
    'gateway/tests/contract/__init__.py'
    'gateway/tests/contract/test_contratos_comunes.py'
    'gateway/tests/integration/__init__.py'
    'gateway/tests/unit/__init__.py'
    'gateway/tests/unit/test_enrutamiento.py'
    'gateway/tests/unit/test_errores.py'
    'gateway/tests/unit/test_limite_tasa.py'
    'gateway/tests/unit/test_observabilidad.py'
    'gateway/tests/unit/test_proxy.py'
    'gateway/tests/unit/test_salud.py'
    'gateway/tests/unit/test_salud_agregada.py'
    'gateway/tests/unit/test_seguridad.py'
    'gateway/tests/unit/test_singletons.py'
    'mocks/identidad/.dockerignore'
    'mocks/identidad/Dockerfile'
    'mocks/identidad/README.md'
    'mocks/identidad/app/__init__.py'
    'mocks/identidad/app/api/__init__.py'
    'mocks/identidad/app/api/dependencias.py'
    'mocks/identidad/app/api/errores.py'
    'mocks/identidad/app/api/salud.py'
    'mocks/identidad/app/application/__init__.py'
    'mocks/identidad/app/application/salud.py'
    'mocks/identidad/app/application/seguridad.py'
    'mocks/identidad/app/domain/__init__.py'
    'mocks/identidad/app/domain/errores.py'
    'mocks/identidad/app/infrastructure/__init__.py'
    'mocks/identidad/app/infrastructure/configuracion.py'
    'mocks/identidad/app/infrastructure/http.py'
    'mocks/identidad/app/infrastructure/observabilidad.py'
    'mocks/identidad/app/infrastructure/seguridad.py'
    'mocks/identidad/app/main.py'
    'mocks/identidad/docker-entrypoint.sh'
    'mocks/identidad/pyproject.toml'
    'mocks/identidad/tests/__init__.py'
    'mocks/identidad/tests/conftest.py'
    'mocks/identidad/tests/contract/__init__.py'
    'mocks/identidad/tests/contract/test_contratos_comunes.py'
    'mocks/identidad/tests/integration/__init__.py'
    'mocks/identidad/tests/unit/__init__.py'
    'mocks/identidad/tests/unit/test_errores.py'
    'mocks/identidad/tests/unit/test_observabilidad.py'
    'mocks/identidad/tests/unit/test_salud.py'
    'mocks/identidad/tests/unit/test_seguridad.py'
    'mocks/identidad/tests/unit/test_singletons.py'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(gateway): incorporar gateway y servicio simulado de identidad'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-M3 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.env.example'
    'docker-compose.prod.yml'
    'docker-compose.test.yml'
    'docker-compose.yml'
    'infra/caddy/Caddyfile'
    'infra/grafana/provisioning/dashboards/tableros.yml'
    'infra/grafana/provisioning/datasources/prometheus.yml'
    'infra/grafana/tableros/operacion.json'
    'infra/postgres/bd_auditoria/init.sql'
    'infra/postgres/bd_juegos/init.sql'
    'infra/postgres/bd_usuarios/init.sql'
    'infra/prometheus/prometheus.yml'
    'scripts/desplegar_produccion.sh'
    'scripts/esperar_salud.sh'
    'scripts/generar_secretos.py'
    'scripts/respaldo.sh'
    'scripts/restaurar.sh'
    'scripts/revertir.sh'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'build(infra): incorporar stack, observabilidad y scripts operativos'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-M4 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'contracts/README.md'
    'contracts/comun/error.schema.json'
    'contracts/comun/salud.schema.json'
    'pytest.ini'
    'tests/__init__.py'
    'tests/api/__init__.py'
    'tests/api/test_gateway_stack.py'
    'tests/carga/README.md'
    'tests/contrato/__init__.py'
    'tests/contrato/test_salud_servicios.py'
    'tests/e2e/.gitignore'
    'tests/e2e/package-lock.json'
    'tests/e2e/package.json'
    'tests/e2e/playwright.config.ts'
    'tests/e2e/pruebas/humo.spec.ts'
    'tests/e2e/tsconfig.json'
    'tests/entorno.py'
    'tests/infra/__init__.py'
    'tests/infra/test_aislamiento_bd.py'
    'tests/requirements.txt'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(stack): incorporar los contratos y las pruebas transversales base'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-M5 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'scripts/catalogo_ci.py'
    'scripts/generar_servicio.py'
    'scripts/servicios.toml'
    'services/auditoria/.dockerignore'
    'services/auditoria/Dockerfile'
    'services/auditoria/README.md'
    'services/auditoria/alembic.ini'
    'services/auditoria/app/__init__.py'
    'services/auditoria/app/api/__init__.py'
    'services/auditoria/app/api/dependencias.py'
    'services/auditoria/app/api/errores.py'
    'services/auditoria/app/api/salud.py'
    'services/auditoria/app/application/__init__.py'
    'services/auditoria/app/application/salud.py'
    'services/auditoria/app/application/seguridad.py'
    'services/auditoria/app/domain/__init__.py'
    'services/auditoria/app/domain/errores.py'
    'services/auditoria/app/infrastructure/__init__.py'
    'services/auditoria/app/infrastructure/bd.py'
    'services/auditoria/app/infrastructure/configuracion.py'
    'services/auditoria/app/infrastructure/http.py'
    'services/auditoria/app/infrastructure/modelos.py'
    'services/auditoria/app/infrastructure/observabilidad.py'
    'services/auditoria/app/infrastructure/seguridad.py'
    'services/auditoria/app/main.py'
    'services/auditoria/docker-entrypoint.sh'
    'services/auditoria/migrations/env.py'
    'services/auditoria/migrations/script.py.mako'
    'services/auditoria/migrations/versions/.gitkeep'
    'services/auditoria/pyproject.toml'
    'services/auditoria/tests/__init__.py'
    'services/auditoria/tests/conftest.py'
    'services/auditoria/tests/contract/__init__.py'
    'services/auditoria/tests/contract/test_contratos_comunes.py'
    'services/auditoria/tests/integration/__init__.py'
    'services/auditoria/tests/integration/test_bd_real.py'
    'services/auditoria/tests/unit/__init__.py'
    'services/auditoria/tests/unit/test_errores.py'
    'services/auditoria/tests/unit/test_observabilidad.py'
    'services/auditoria/tests/unit/test_salud.py'
    'services/auditoria/tests/unit/test_seguridad.py'
    'services/auditoria/tests/unit/test_singletons.py'
    'services/orquestador/.dockerignore'
    'services/orquestador/Dockerfile'
    'services/orquestador/README.md'
    'services/orquestador/alembic.ini'
    'services/orquestador/app/__init__.py'
    'services/orquestador/app/api/__init__.py'
    'services/orquestador/app/api/dependencias.py'
    'services/orquestador/app/api/errores.py'
    'services/orquestador/app/api/salud.py'
    'services/orquestador/app/application/__init__.py'
    'services/orquestador/app/application/salud.py'
    'services/orquestador/app/application/seguridad.py'
    'services/orquestador/app/domain/__init__.py'
    'services/orquestador/app/domain/errores.py'
    'services/orquestador/app/infrastructure/__init__.py'
    'services/orquestador/app/infrastructure/bd.py'
    'services/orquestador/app/infrastructure/configuracion.py'
    'services/orquestador/app/infrastructure/http.py'
    'services/orquestador/app/infrastructure/modelos.py'
    'services/orquestador/app/infrastructure/observabilidad.py'
    'services/orquestador/app/infrastructure/seguridad.py'
    'services/orquestador/app/main.py'
    'services/orquestador/docker-entrypoint.sh'
    'services/orquestador/migrations/env.py'
    'services/orquestador/migrations/script.py.mako'
    'services/orquestador/migrations/versions/.gitkeep'
    'services/orquestador/pyproject.toml'
    'services/orquestador/tests/__init__.py'
    'services/orquestador/tests/conftest.py'
    'services/orquestador/tests/contract/__init__.py'
    'services/orquestador/tests/contract/test_contratos_comunes.py'
    'services/orquestador/tests/integration/__init__.py'
    'services/orquestador/tests/integration/test_bd_real.py'
    'services/orquestador/tests/unit/__init__.py'
    'services/orquestador/tests/unit/test_errores.py'
    'services/orquestador/tests/unit/test_observabilidad.py'
    'services/orquestador/tests/unit/test_salud.py'
    'services/orquestador/tests/unit/test_seguridad.py'
    'services/orquestador/tests/unit/test_singletons.py'
    'services/usuarios/.dockerignore'
    'services/usuarios/Dockerfile'
    'services/usuarios/README.md'
    'services/usuarios/alembic.ini'
    'services/usuarios/app/__init__.py'
    'services/usuarios/app/api/__init__.py'
    'services/usuarios/app/api/dependencias.py'
    'services/usuarios/app/api/errores.py'
    'services/usuarios/app/api/salud.py'
    'services/usuarios/app/application/__init__.py'
    'services/usuarios/app/application/salud.py'
    'services/usuarios/app/application/seguridad.py'
    'services/usuarios/app/domain/__init__.py'
    'services/usuarios/app/domain/errores.py'
    'services/usuarios/app/infrastructure/__init__.py'
    'services/usuarios/app/infrastructure/bd.py'
    'services/usuarios/app/infrastructure/configuracion.py'
    'services/usuarios/app/infrastructure/http.py'
    'services/usuarios/app/infrastructure/modelos.py'
    'services/usuarios/app/infrastructure/observabilidad.py'
    'services/usuarios/app/infrastructure/seguridad.py'
    'services/usuarios/app/main.py'
    'services/usuarios/docker-entrypoint.sh'
    'services/usuarios/migrations/env.py'
    'services/usuarios/migrations/script.py.mako'
    'services/usuarios/migrations/versions/.gitkeep'
    'services/usuarios/pyproject.toml'
    'services/usuarios/tests/__init__.py'
    'services/usuarios/tests/conftest.py'
    'services/usuarios/tests/contract/__init__.py'
    'services/usuarios/tests/contract/test_contratos_comunes.py'
    'services/usuarios/tests/integration/__init__.py'
    'services/usuarios/tests/integration/test_bd_real.py'
    'services/usuarios/tests/unit/__init__.py'
    'services/usuarios/tests/unit/test_errores.py'
    'services/usuarios/tests/unit/test_observabilidad.py'
    'services/usuarios/tests/unit/test_salud.py'
    'services/usuarios/tests/unit/test_seguridad.py'
    'services/usuarios/tests/unit/test_singletons.py'
    'templates/microservicio/.dockerignore'
    'templates/microservicio/Dockerfile'
    'templates/microservicio/README.md'
    'templates/microservicio/alembic.ini'
    'templates/microservicio/app/__init__.py'
    'templates/microservicio/app/api/__init__.py'
    'templates/microservicio/app/api/dependencias.py'
    'templates/microservicio/app/api/errores.py'
    'templates/microservicio/app/api/salud.py'
    'templates/microservicio/app/application/__init__.py'
    'templates/microservicio/app/application/salud.py'
    'templates/microservicio/app/application/seguridad.py'
    'templates/microservicio/app/domain/__init__.py'
    'templates/microservicio/app/domain/errores.py'
    'templates/microservicio/app/infrastructure/__init__.py'
    'templates/microservicio/app/infrastructure/bd.py'
    'templates/microservicio/app/infrastructure/configuracion.py'
    'templates/microservicio/app/infrastructure/http.py'
    'templates/microservicio/app/infrastructure/modelos.py'
    'templates/microservicio/app/infrastructure/observabilidad.py'
    'templates/microservicio/app/infrastructure/seguridad.py'
    'templates/microservicio/app/main.py'
    'templates/microservicio/docker-entrypoint.sh'
    'templates/microservicio/migrations/env.py'
    'templates/microservicio/migrations/script.py.mako'
    'templates/microservicio/migrations/versions/.gitkeep'
    'templates/microservicio/pyproject.toml'
    'templates/microservicio/tests/__init__.py'
    'templates/microservicio/tests/conftest.py'
    'templates/microservicio/tests/contract/__init__.py'
    'templates/microservicio/tests/contract/test_contratos_comunes.py'
    'templates/microservicio/tests/integration/__init__.py'
    'templates/microservicio/tests/integration/test_bd_real.py'
    'templates/microservicio/tests/unit/__init__.py'
    'templates/microservicio/tests/unit/test_errores.py'
    'templates/microservicio/tests/unit/test_observabilidad.py'
    'templates/microservicio/tests/unit/test_salud.py'
    'templates/microservicio/tests/unit/test_seguridad.py'
    'templates/microservicio/tests/unit/test_singletons.py'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'build(servicios): incorporar plantilla y bases de usuarios, orquestacion y auditoria'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-T1 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'docs/diagramas/CU_SistemaGeneral.png'
    'docs/diagramas/DCL_SistemaGeneral.png'
    'docs/diagramas/DCL_vista1_usuarios_billetera.png'
    'docs/diagramas/DCL_vista2_juegos_auditoria.png'
    'docs/diagramas/DCP_SistemaGeneral.png'
    'docs/diagramas/DE_SistemaGeneral.png'
    'docs/diagramas/DOE_SistemaGeneral.png'
    'docs/requisitos/definicion_proyecto_y_requisitos.md'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'docs(diseno): incorporar requisitos y diagramas del proyecto'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-T2 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/blackjack/.dockerignore'
    'services/blackjack/Dockerfile'
    'services/blackjack/README.md'
    'services/blackjack/app/__init__.py'
    'services/blackjack/app/api/__init__.py'
    'services/blackjack/app/api/dependencias.py'
    'services/blackjack/app/api/errores.py'
    'services/blackjack/app/api/salud.py'
    'services/blackjack/app/application/__init__.py'
    'services/blackjack/app/application/salud.py'
    'services/blackjack/app/application/seguridad.py'
    'services/blackjack/app/domain/__init__.py'
    'services/blackjack/app/domain/errores.py'
    'services/blackjack/app/infrastructure/__init__.py'
    'services/blackjack/app/infrastructure/configuracion.py'
    'services/blackjack/app/infrastructure/http.py'
    'services/blackjack/app/infrastructure/observabilidad.py'
    'services/blackjack/app/infrastructure/seguridad.py'
    'services/blackjack/app/main.py'
    'services/blackjack/docker-entrypoint.sh'
    'services/blackjack/pyproject.toml'
    'services/blackjack/tests/__init__.py'
    'services/blackjack/tests/conftest.py'
    'services/blackjack/tests/contract/__init__.py'
    'services/blackjack/tests/contract/test_contratos_comunes.py'
    'services/blackjack/tests/integration/__init__.py'
    'services/blackjack/tests/unit/__init__.py'
    'services/blackjack/tests/unit/test_errores.py'
    'services/blackjack/tests/unit/test_observabilidad.py'
    'services/blackjack/tests/unit/test_salud.py'
    'services/blackjack/tests/unit/test_seguridad.py'
    'services/blackjack/tests/unit/test_singletons.py'
    'services/estadisticas/.dockerignore'
    'services/estadisticas/Dockerfile'
    'services/estadisticas/README.md'
    'services/estadisticas/alembic.ini'
    'services/estadisticas/app/__init__.py'
    'services/estadisticas/app/api/__init__.py'
    'services/estadisticas/app/api/dependencias.py'
    'services/estadisticas/app/api/errores.py'
    'services/estadisticas/app/api/salud.py'
    'services/estadisticas/app/application/__init__.py'
    'services/estadisticas/app/application/salud.py'
    'services/estadisticas/app/application/seguridad.py'
    'services/estadisticas/app/domain/__init__.py'
    'services/estadisticas/app/domain/errores.py'
    'services/estadisticas/app/infrastructure/__init__.py'
    'services/estadisticas/app/infrastructure/bd.py'
    'services/estadisticas/app/infrastructure/configuracion.py'
    'services/estadisticas/app/infrastructure/http.py'
    'services/estadisticas/app/infrastructure/modelos.py'
    'services/estadisticas/app/infrastructure/observabilidad.py'
    'services/estadisticas/app/infrastructure/seguridad.py'
    'services/estadisticas/app/main.py'
    'services/estadisticas/docker-entrypoint.sh'
    'services/estadisticas/migrations/env.py'
    'services/estadisticas/migrations/script.py.mako'
    'services/estadisticas/migrations/versions/.gitkeep'
    'services/estadisticas/pyproject.toml'
    'services/estadisticas/tests/__init__.py'
    'services/estadisticas/tests/conftest.py'
    'services/estadisticas/tests/contract/__init__.py'
    'services/estadisticas/tests/contract/test_contratos_comunes.py'
    'services/estadisticas/tests/integration/__init__.py'
    'services/estadisticas/tests/integration/test_bd_real.py'
    'services/estadisticas/tests/unit/__init__.py'
    'services/estadisticas/tests/unit/test_errores.py'
    'services/estadisticas/tests/unit/test_observabilidad.py'
    'services/estadisticas/tests/unit/test_salud.py'
    'services/estadisticas/tests/unit/test_seguridad.py'
    'services/estadisticas/tests/unit/test_singletons.py'
    'services/ruleta/.dockerignore'
    'services/ruleta/Dockerfile'
    'services/ruleta/README.md'
    'services/ruleta/app/__init__.py'
    'services/ruleta/app/api/__init__.py'
    'services/ruleta/app/api/dependencias.py'
    'services/ruleta/app/api/errores.py'
    'services/ruleta/app/api/salud.py'
    'services/ruleta/app/application/__init__.py'
    'services/ruleta/app/application/salud.py'
    'services/ruleta/app/application/seguridad.py'
    'services/ruleta/app/domain/__init__.py'
    'services/ruleta/app/domain/errores.py'
    'services/ruleta/app/infrastructure/__init__.py'
    'services/ruleta/app/infrastructure/configuracion.py'
    'services/ruleta/app/infrastructure/http.py'
    'services/ruleta/app/infrastructure/observabilidad.py'
    'services/ruleta/app/infrastructure/seguridad.py'
    'services/ruleta/app/main.py'
    'services/ruleta/docker-entrypoint.sh'
    'services/ruleta/pyproject.toml'
    'services/ruleta/tests/__init__.py'
    'services/ruleta/tests/conftest.py'
    'services/ruleta/tests/contract/__init__.py'
    'services/ruleta/tests/contract/test_contratos_comunes.py'
    'services/ruleta/tests/integration/__init__.py'
    'services/ruleta/tests/unit/__init__.py'
    'services/ruleta/tests/unit/test_errores.py'
    'services/ruleta/tests/unit/test_observabilidad.py'
    'services/ruleta/tests/unit/test_salud.py'
    'services/ruleta/tests/unit/test_seguridad.py'
    'services/ruleta/tests/unit/test_singletons.py'
    'services/tragamonedas/.dockerignore'
    'services/tragamonedas/Dockerfile'
    'services/tragamonedas/README.md'
    'services/tragamonedas/app/__init__.py'
    'services/tragamonedas/app/api/__init__.py'
    'services/tragamonedas/app/api/dependencias.py'
    'services/tragamonedas/app/api/errores.py'
    'services/tragamonedas/app/api/salud.py'
    'services/tragamonedas/app/application/__init__.py'
    'services/tragamonedas/app/application/salud.py'
    'services/tragamonedas/app/application/seguridad.py'
    'services/tragamonedas/app/domain/__init__.py'
    'services/tragamonedas/app/domain/errores.py'
    'services/tragamonedas/app/infrastructure/__init__.py'
    'services/tragamonedas/app/infrastructure/configuracion.py'
    'services/tragamonedas/app/infrastructure/http.py'
    'services/tragamonedas/app/infrastructure/observabilidad.py'
    'services/tragamonedas/app/infrastructure/seguridad.py'
    'services/tragamonedas/app/main.py'
    'services/tragamonedas/docker-entrypoint.sh'
    'services/tragamonedas/pyproject.toml'
    'services/tragamonedas/tests/__init__.py'
    'services/tragamonedas/tests/conftest.py'
    'services/tragamonedas/tests/contract/__init__.py'
    'services/tragamonedas/tests/contract/test_contratos_comunes.py'
    'services/tragamonedas/tests/integration/__init__.py'
    'services/tragamonedas/tests/unit/__init__.py'
    'services/tragamonedas/tests/unit/test_errores.py'
    'services/tragamonedas/tests/unit/test_observabilidad.py'
    'services/tragamonedas/tests/unit/test_salud.py'
    'services/tragamonedas/tests/unit/test_seguridad.py'
    'services/tragamonedas/tests/unit/test_singletons.py'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'build(motores): incorporar las bases de juegos y estadisticas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-T3 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/.dockerignore'
    'frontend/.gitignore'
    'frontend/.prettierrc.json'
    'frontend/Dockerfile'
    'frontend/README.md'
    'frontend/env.d.ts'
    'frontend/eslint.config.ts'
    'frontend/index.html'
    'frontend/nginx.conf'
    'frontend/package-lock.json'
    'frontend/package.json'
    'frontend/public/favicon.svg'
    'frontend/src/App.vue'
    'frontend/src/assets/estilos/base.css'
    'frontend/src/assets/estilos/tokens.css'
    'frontend/src/components/__tests__/componentes-base.spec.ts'
    'frontend/src/components/base/AvisoBanner.vue'
    'frontend/src/components/base/BotonBase.vue'
    'frontend/src/components/base/InsigniaEstado.vue'
    'frontend/src/components/estado/FilaServicio.vue'
    'frontend/src/components/layout/LayoutPublico.vue'
    'frontend/src/components/layout/PaginaAviso.vue'
    'frontend/src/components/marca/FichaCasino.vue'
    'frontend/src/components/marca/MarcaCasino.vue'
    'frontend/src/composables/__tests__/useSondeo.spec.ts'
    'frontend/src/composables/useSondeo.ts'
    'frontend/src/constants/servicios.ts'
    'frontend/src/main.ts'
    'frontend/src/router/__tests__/guardias.spec.ts'
    'frontend/src/router/__tests__/router.spec.ts'
    'frontend/src/router/guardias.ts'
    'frontend/src/router/index.ts'
    'frontend/src/router/meta.d.ts'
    'frontend/src/router/nombres.ts'
    'frontend/src/services/__tests__/http.spec.ts'
    'frontend/src/services/http.ts'
    'frontend/src/services/salud.ts'
    'frontend/src/stores/__tests__/sesion.spec.ts'
    'frontend/src/stores/sesion.ts'
    'frontend/src/types/api.ts'
    'frontend/src/types/sesion.ts'
    'frontend/src/utils/formato.ts'
    'frontend/src/views/AccesoDenegadoView.vue'
    'frontend/src/views/EstadoSistemaView.vue'
    'frontend/src/views/NoEncontradaView.vue'
    'frontend/src/views/__tests__/vistas.spec.ts'
    'frontend/tsconfig.app.json'
    'frontend/tsconfig.json'
    'frontend/tsconfig.node.json'
    'frontend/tsconfig.vitest.json'
    'frontend/vite.config.ts'
    'frontend/vitest.config.ts'
    'frontend/vitest.setup.ts'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): incorporar la aplicacion Vue y el estado del sistema'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-T4 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.github/workflows/_frontend.yml'
    '.github/workflows/_python.yml'
    '.github/workflows/cd-main.yml'
    '.github/workflows/ci-dev.yml'
    '.github/workflows/ci-test.yml'
    '.pre-commit-config.yaml'
    'Makefile'
    'cliff.toml'
    'commitlint.config.mjs'
    'ruff.toml'
    'scripts/precommit_mypy.py'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'ci: incorporar workflows y controles de calidad'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I0-T5 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'CLAUDE.md'
    'CONTRIBUTING.md'
    'docs/actas/iteracion-0.md'
    'docs/adr/ADR-001-fastapi.md'
    'docs/adr/ADR-002-api-gateway.md'
    'docs/adr/ADR-003-tres-bases-postgresql.md'
    'docs/adr/ADR-004-ramas-y-cicd.md'
    'docs/adr/ADR-005-singleton-pool-conexiones.md'
    'docs/devops/configuracion_github.md'
    'docs/devops/postmortem.md'
    'docs/prototipo/A01_Estadísticas.png'
    'docs/prototipo/A02_Usuarios.png'
    'docs/prototipo/A03_Configuración_de_juegos.png'
    'docs/prototipo/A04_Auditoría.png'
    'docs/prototipo/J01_Inicio_de_sesión.png'
    'docs/prototipo/J02_Registro.png'
    'docs/prototipo/J02b_Verificación_de_cuenta.png'
    'docs/prototipo/J03_Lobby.png'
    'docs/prototipo/J04_Billetera_-_Comprar_fichas.png'
    'docs/prototipo/J04b_Billetera_-_Canjear_fichas.png'
    'docs/prototipo/J05_Juego_responsable.png'
    'docs/prototipo/J06_Tragamonedas.png'
    'docs/prototipo/J07_Ruleta.png'
    'docs/prototipo/J08_Blackjack.png'
    'docs/prototipo/J09_Límite_alcanzado.png'
    'docs/pruebas/matriz_trazabilidad.md'
)
git --literal-pathspecs restore --source=dc2f4a0 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=dc2f4a0 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'docs: incorporar guias, prototipos del proyecto y acta de fundaciones'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

## Iteración 1

### I1-M1 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/usuarios/app/application/acceso.py'
    'services/usuarios/app/application/billetera.py'
    'services/usuarios/app/application/cuentas.py'
    'services/usuarios/app/application/puertos.py'
    'services/usuarios/app/domain/activacion.py'
    'services/usuarios/app/domain/billetera.py'
    'services/usuarios/app/domain/cuenta.py'
    'services/usuarios/app/domain/identidad.py'
    'services/usuarios/tests/unit/test_casos_de_uso.py'
    'services/usuarios/tests/unit/test_dominio.py'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(usuarios): implementar el dominio y los casos de uso de cuentas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-M2 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/usuarios/app/api/billetera.py'
    'services/usuarios/app/api/composicion.py'
    'services/usuarios/app/api/cuentas.py'
    'services/usuarios/app/infrastructure/adaptadores.py'
    'services/usuarios/app/infrastructure/configuracion.py'
    'services/usuarios/app/infrastructure/modelos.py'
    'services/usuarios/app/infrastructure/repositorios.py'
    'services/usuarios/app/main.py'
    'services/usuarios/migrations/versions/.gitkeep'
    'services/usuarios/migrations/versions/20261120_0001_modelo_usuarios.py'
    'services/usuarios/migrations/versions/20261120_0002_cuentas_de_prueba.py'
    'services/usuarios/pyproject.toml'
    'services/usuarios/tests/dobles.py'
    'services/usuarios/tests/unit/test_adaptadores.py'
    'services/usuarios/tests/unit/test_api_usuarios.py'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
$rutasVersionadas = @(
    'services/usuarios/app/api/billetera.py'
    'services/usuarios/app/api/composicion.py'
    'services/usuarios/app/api/cuentas.py'
    'services/usuarios/app/infrastructure/adaptadores.py'
    'services/usuarios/app/infrastructure/configuracion.py'
    'services/usuarios/app/infrastructure/modelos.py'
    'services/usuarios/app/infrastructure/repositorios.py'
    'services/usuarios/app/main.py'
    'services/usuarios/migrations/versions/20261120_0001_modelo_usuarios.py'
    'services/usuarios/migrations/versions/20261120_0002_cuentas_de_prueba.py'
    'services/usuarios/pyproject.toml'
    'services/usuarios/tests/dobles.py'
    'services/usuarios/tests/unit/test_adaptadores.py'
    'services/usuarios/tests/unit/test_api_usuarios.py'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutasVersionadas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(usuarios): incorporar la API, persistencia y migraciones de cuentas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-M3 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.env.example'
    'docker-compose.prod.yml'
    'docker-compose.test.yml'
    'docker-compose.yml'
    'gateway/app/application/enrutamiento.py'
    'gateway/app/infrastructure/configuracion.py'
    'gateway/app/infrastructure/proxy.py'
    'gateway/tests/unit/test_enrutamiento.py'
    'mocks/identidad/README.md'
    'mocks/identidad/app/api/verificaciones.py'
    'mocks/identidad/app/domain/registro_civil.py'
    'mocks/identidad/app/infrastructure/configuracion.py'
    'mocks/identidad/app/main.py'
    'mocks/identidad/tests/unit/test_registro_civil.py'
    'scripts/generar_secretos.py'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(gateway): integrar identidad simulada, rutas y configuracion del stack'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-M4 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'tests/api/test_i1_flujos.py'
    'tests/api/utilidades_i1.py'
    'tests/requirements.txt'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(api): verificar registro, activacion, acceso y compra'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-T1 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'contracts/auditoria/registrar_evento.schema.json'
    'services/auditoria/app/api/eventos.py'
    'services/auditoria/app/application/bitacora.py'
    'services/auditoria/app/domain/bitacora.py'
    'services/auditoria/app/domain/catalogo.py'
    'services/auditoria/app/infrastructure/modelos.py'
    'services/auditoria/app/infrastructure/repositorio.py'
    'services/auditoria/app/main.py'
    'services/auditoria/migrations/versions/.gitkeep'
    'services/auditoria/migrations/versions/20261120_0001_bitacora.py'
    'services/auditoria/pyproject.toml'
    'services/auditoria/tests/contract/test_contratos_comunes.py'
    'services/auditoria/tests/dobles.py'
    'services/auditoria/tests/integration/test_bitacora_real.py'
    'services/auditoria/tests/unit/test_api_eventos.py'
    'services/auditoria/tests/unit/test_bitacora.py'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
$rutasVersionadas = @(
    'contracts/auditoria/registrar_evento.schema.json'
    'services/auditoria/app/api/eventos.py'
    'services/auditoria/app/application/bitacora.py'
    'services/auditoria/app/domain/bitacora.py'
    'services/auditoria/app/domain/catalogo.py'
    'services/auditoria/app/infrastructure/modelos.py'
    'services/auditoria/app/infrastructure/repositorio.py'
    'services/auditoria/app/main.py'
    'services/auditoria/migrations/versions/20261120_0001_bitacora.py'
    'services/auditoria/pyproject.toml'
    'services/auditoria/tests/contract/test_contratos_comunes.py'
    'services/auditoria/tests/dobles.py'
    'services/auditoria/tests/integration/test_bitacora_real.py'
    'services/auditoria/tests/unit/test_api_eventos.py'
    'services/auditoria/tests/unit/test_bitacora.py'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutasVersionadas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(auditoria): incorporar bitacora encadenada y su contrato'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-T2 · Mateo Sosa

`PanelRolView.vue` existe en el snapshot corregido de I1 y se retira en I4. Para preparar I1-T2
usa el SHA indicado. Si ya intentaste ejecutar `git add`, vuelve a preparar las 16 rutas desde
ese snapshot para que todos los archivos correspondan a I1.

#### Bash (Fedora, Linux o Git Bash)

Ejecuta desde la raíz del repositorio nuevo, en `migracion/i1-mateo`, después de I1-T1.

```bash
snapshot=6b955737ac02123cc3098ee4c0f549b8f1829527
rutas=(
  'frontend/src/components/__tests__/formularios.spec.ts'
  'frontend/src/components/base/BarraProgreso.vue'
  'frontend/src/components/base/CampoTexto.vue'
  'frontend/src/components/base/CasillaVerificacion.vue'
  'frontend/src/components/base/EntradaCodigo.vue'
  'frontend/src/components/layout/LayoutAutenticacion.vue'
  'frontend/src/components/layout/LayoutJugador.vue'
  'frontend/src/components/lobby/TarjetaJuego.vue'
  'frontend/src/components/marca/IlustracionMesa.vue'
  'frontend/src/views/BilleteraView.vue'
  'frontend/src/views/InicioSesionView.vue'
  'frontend/src/views/LobbyView.vue'
  'frontend/src/views/PanelRolView.vue'
  'frontend/src/views/RegistroView.vue'
  'frontend/src/views/VerificacionView.vue'
  'frontend/src/views/__tests__/vistas-i1.spec.ts'
)

git fetch --no-tags https://github.com/IMarcusDev/Proyecto_Miksinito_Preview.git refs/heads/main &&
git --literal-pathspecs restore --source="$snapshot" --staged --worktree -- "${rutas[@]}" &&
git diff --cached --name-status
```

Después de revisar que el índice solo contiene esas 16 rutas, crea el commit:

```bash
git commit -m 'feat(frontend): incorporar componentes y pantallas de cuentas y billetera'
```

#### PowerShell

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/components/__tests__/formularios.spec.ts'
    'frontend/src/components/base/BarraProgreso.vue'
    'frontend/src/components/base/CampoTexto.vue'
    'frontend/src/components/base/CasillaVerificacion.vue'
    'frontend/src/components/base/EntradaCodigo.vue'
    'frontend/src/components/layout/LayoutAutenticacion.vue'
    'frontend/src/components/layout/LayoutJugador.vue'
    'frontend/src/components/lobby/TarjetaJuego.vue'
    'frontend/src/components/marca/IlustracionMesa.vue'
    'frontend/src/views/BilleteraView.vue'
    'frontend/src/views/InicioSesionView.vue'
    'frontend/src/views/LobbyView.vue'
    'frontend/src/views/PanelRolView.vue'
    'frontend/src/views/RegistroView.vue'
    'frontend/src/views/VerificacionView.vue'
    'frontend/src/views/__tests__/vistas-i1.spec.ts'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): incorporar componentes y pantallas de cuentas y billetera'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-T3 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/App.vue'
    'frontend/src/composables/useRenovacionPorActividad.ts'
    'frontend/src/main.ts'
    'frontend/src/router/__tests__/router.spec.ts'
    'frontend/src/router/index.ts'
    'frontend/src/router/nombres.ts'
    'frontend/src/services/billetera.ts'
    'frontend/src/services/http.ts'
    'frontend/src/services/usuarios.ts'
    'frontend/src/stores/__tests__/sesion.spec.ts'
    'frontend/src/stores/billetera.ts'
    'frontend/src/stores/sesion.ts'
    'frontend/src/types/usuarios.ts'
    'frontend/src/utils/errores.ts'
    'frontend/src/utils/formato.ts'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): conectar sesion, rutas y servicios de cuentas y billetera'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I1-T4 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.github/workflows/ci-test.yml'
    'CLAUDE.md'
    'README.md'
    'VERSION'
    'docs/actas/iteracion-1.md'
    'docs/adr/ADR-006-cifrado-de-datos-personales.md'
    'docs/pruebas/matriz_trazabilidad.md'
    'tests/e2e/apoyo/stack.ts'
    'tests/e2e/package-lock.json'
    'tests/e2e/package.json'
    'tests/e2e/pruebas/humo.spec.ts'
    'tests/e2e/pruebas/i1-aceptacion.spec.ts'
)
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=6b955737ac02123cc3098ee4c0f549b8f1829527 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(e2e): incorporar la aceptacion y documentar la iteracion 1'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

## Iteración 2

### I2-M1 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/orquestador/app/infrastructure/consultas.py'
    'services/orquestador/app/infrastructure/modelos.py'
    'services/orquestador/migrations/versions/20261215_0001_catalogo_y_partidas.py'
    'services/orquestador/migrations/versions/20261215_0002_saga.py'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(orquestador): incorporar catalogo y persistencia de partidas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-M2 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/orquestador/app/api/juegos.py'
    'services/orquestador/app/application/partidas.py'
    'services/orquestador/app/infrastructure/configuracion.py'
    'services/orquestador/app/infrastructure/juegos_http.py'
    'services/orquestador/app/main.py'
    'services/orquestador/tests/unit/test_partidas.py'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(orquestador): incorporar saga de apuestas y acceso a motores'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-M3 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.github/workflows/cd-main.yml'
    '.github/workflows/ci-test.yml'
    'docker-compose.test.yml'
    'tests/carga/README.md'
    'tests/carga/locustfile.py'
    'tests/carga/preparar.py'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(carga): incorporar CP-R01 y su ejecucion en CI'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-M4 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'tests/api/test_i2_apuestas.py'
    'tests/api/utilidades_i1.py'
    'tests/contrato/servidor_juego.py'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(api): verificar compensacion, concurrencia y resultado de apuestas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-T1 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/usuarios/app/api/movimientos_juego.py'
    'services/usuarios/app/application/movimientos_juego.py'
    'services/usuarios/app/application/puertos.py'
    'services/usuarios/app/infrastructure/repositorios.py'
    'services/usuarios/app/main.py'
    'services/usuarios/migrations/versions/20261215_0003_idempotencia_partida.py'
    'services/usuarios/tests/unit/test_premio_mixto.py'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(billetera): incorporar movimientos de juego y premios mixtos'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-T2 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'contracts/juego/resolver_apuesta.schema.json'
    'contracts/juego/resultado_apuesta.schema.json'
    'docs/adr/ADR-007-probabilidades-tragamonedas.md'
    'docs/adr/ADR-008-premios-de-apuestas-mixtas.md'
    'services/tragamonedas/app/api/juego.py'
    'services/tragamonedas/app/domain/rodillos.py'
    'services/tragamonedas/app/main.py'
    'services/tragamonedas/tests/contract/test_ijuego.py'
    'services/tragamonedas/tests/unit/test_rodillos.py'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(tragamonedas): incorporar motor, contratos y reglas de premios'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-T3 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/components/billetera/HistorialBilletera.vue'
    'frontend/src/components/lobby/TarjetaJuego.vue'
    'frontend/src/router/index.ts'
    'frontend/src/router/nombres.ts'
    'frontend/src/services/billetera.ts'
    'frontend/src/services/juegos.ts'
    'frontend/src/types/usuarios.ts'
    'frontend/src/views/BilleteraView.vue'
    'frontend/src/views/LobbyView.vue'
    'frontend/src/views/TragamonedasView.vue'
    'frontend/src/views/__tests__/vistas-i1.spec.ts'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): incorporar tragamonedas e historial de billetera'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I2-T4 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'CLAUDE.md'
    'VERSION'
    'docs/actas/iteracion-2.md'
    'docs/pruebas/matriz_trazabilidad.md'
    'tests/e2e/apoyo/stack.ts'
    'tests/e2e/pruebas/i1-aceptacion.spec.ts'
    'tests/e2e/pruebas/i2-aceptacion.spec.ts'
)
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=4628cbbd85a83653d43d940251ecfd5c9e991241 --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(e2e): verificar tragamonedas y documentar la iteracion 2'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

## Iteración 3

### I3-M1 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'contracts/juego/resolver_apuesta.schema.json'
    'contracts/juego/resultado_apuesta.schema.json'
    'services/orquestador/app/api/juegos.py'
    'services/orquestador/app/application/partidas.py'
    'services/orquestador/app/infrastructure/juegos_http.py'
    'services/orquestador/app/infrastructure/modelos.py'
    'services/orquestador/migrations/versions/20261216_0003_ruleta.py'
    'services/orquestador/migrations/versions/20261216_0004_blackjack.py'
    'services/orquestador/tests/unit/test_partidas.py'
)
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(orquestador): integrar sesiones y resultados de ruleta y blackjack'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I3-M2 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/ruleta/app/api/juego.py'
    'services/ruleta/app/domain/rueda.py'
    'services/ruleta/app/main.py'
    'services/ruleta/tests/unit/test_ruleta.py'
    'tests/api/test_i3_ruleta.py'
    'tests/e2e/pruebas/i3-ruleta.spec.ts'
)
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(ruleta): incorporar el motor europeo y sus pruebas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I3-M3 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.github/workflows/ci-test.yml'
    'CLAUDE.md'
    'VERSION'
    'commitlint.config.mjs'
    'docs/actas/iteracion-3.md'
    'docs/adr/ADR-009-reglas-y-estado-de-blackjack.md'
    'docs/pruebas/matriz_trazabilidad.md'
)
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'ci: incorporar comprobaciones y documentar el cierre de la iteracion 3'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I3-T1 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/blackjack/app/api/juego.py'
    'services/blackjack/app/domain/cartas.py'
    'services/blackjack/app/main.py'
    'services/blackjack/tests/unit/test_manos.py'
    'tests/api/test_i3_blackjack.py'
    'tests/e2e/pruebas/i3-blackjack.spec.ts'
)
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(blackjack): incorporar el motor y sus pruebas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I3-T2 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/views/BlackjackView.vue'
    'frontend/src/views/RuletaView.vue'
)
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): incorporar las vistas de ruleta y blackjack'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I3-T3 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/components/lobby/TarjetaJuego.vue'
    'frontend/src/router/index.ts'
    'frontend/src/router/nombres.ts'
    'frontend/src/services/juegos.ts'
    'frontend/src/views/LobbyView.vue'
    'frontend/src/views/__tests__/vistas-i3.spec.ts'
)
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=c711c6fff7df91bc4ad7bcab14399a3927e6096a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): habilitar rutas, servicios y pruebas de las mesas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

## Iteración 4

### I4-M1 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/usuarios/app/api/administracion.py'
    'services/usuarios/app/api/composicion.py'
    'services/usuarios/app/api/dependencias.py'
    'services/usuarios/app/api/juego_responsable.py'
    'services/usuarios/app/api/movimientos_juego.py'
    'services/usuarios/app/application/billetera.py'
    'services/usuarios/app/application/movimientos_juego.py'
    'services/usuarios/app/application/puertos.py'
    'services/usuarios/app/infrastructure/adaptadores.py'
    'services/usuarios/app/infrastructure/http.py'
    'services/usuarios/app/infrastructure/modelos.py'
    'services/usuarios/app/infrastructure/repositorios.py'
    'services/usuarios/app/main.py'
    'services/usuarios/migrations/versions/20261216_0004_revocacion.py'
    'services/usuarios/tests/dobles.py'
    'services/usuarios/tests/unit/test_casos_de_uso.py'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(usuarios): incorporar canje, controles de juego y gestion de cuentas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-M2 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/orquestador/app/api/dependencias.py'
    'services/orquestador/app/api/estadisticas.py'
    'services/orquestador/app/api/juegos.py'
    'services/orquestador/app/application/partidas.py'
    'services/orquestador/app/infrastructure/bd.py'
    'services/orquestador/app/infrastructure/http.py'
    'services/orquestador/app/infrastructure/juegos_http.py'
    'services/orquestador/app/infrastructure/modelos.py'
    'services/orquestador/app/main.py'
    'services/orquestador/migrations/versions/20261216_0005_aviso_sesion.py'
    'services/orquestador/tests/unit/test_partidas.py'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(orquestador): incorporar gestion de juegos y optimizar apuestas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-M3 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/components/billetera/AvisoLimiteApuesta.vue'
    'frontend/src/components/layout/LayoutJugador.vue'
    'frontend/src/services/billetera.ts'
    'frontend/src/services/juegoResponsable.ts'
    'frontend/src/views/BilleteraView.vue'
    'frontend/src/views/BlackjackView.vue'
    'frontend/src/views/CanjeView.vue'
    'frontend/src/views/JuegoResponsableView.vue'
    'frontend/src/views/LimiteAlcanzadoView.vue'
    'frontend/src/views/RuletaView.vue'
    'frontend/src/views/TragamonedasView.vue'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): incorporar canje, limites y juego responsable'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-M4 · Marcos Escobar

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    '.github/workflows/ci-test.yml'
    'tests/api/test_i2_apuestas.py'
    'tests/api/test_i3_blackjack.py'
    'tests/api/test_i4_juego_responsable.py'
    'tests/carga/locustfile.py'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(carga): estabilizar CP-R01 y el stack HTTPS en CI'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-T1 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'services/auditoria/app/api/dependencias.py'
    'services/auditoria/app/api/eventos.py'
    'services/auditoria/app/application/bitacora.py'
    'services/auditoria/app/application/reportes.py'
    'services/auditoria/app/domain/catalogo.py'
    'services/auditoria/app/infrastructure/repositorio.py'
    'services/auditoria/migrations/versions/20261216_0002_reportes.py'
    'services/auditoria/tests/dobles.py'
    'services/auditoria/tests/unit/test_api_eventos.py'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(auditoria): incorporar consultas, reportes y nueva migracion'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-T2 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'gateway/app/api/dependencias.py'
    'gateway/app/api/proxy.py'
    'gateway/app/application/seguridad.py'
    'gateway/app/infrastructure/http.py'
    'gateway/app/infrastructure/proxy.py'
    'gateway/app/infrastructure/seguridad.py'
    'gateway/tests/unit/test_seguridad.py'
    'services/estadisticas/app/api/resumen.py'
    'services/estadisticas/app/infrastructure/configuracion.py'
    'services/estadisticas/app/main.py'
    'services/estadisticas/migrations/versions/20261216_0001_resumen.py'
    'tests/api/test_gateway_stack.py'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(estadisticas): incorporar resumen y autorizacion en gateway'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-T3 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'frontend/src/components/layout/LayoutGestion.vue'
    'frontend/src/router/index.ts'
    'frontend/src/router/nombres.ts'
    'frontend/src/services/auditoria.ts'
    'frontend/src/services/gestion.ts'
    'frontend/src/views/AdminJuegosView.vue'
    'frontend/src/views/AdminUsuariosView.vue'
    'frontend/src/views/AuditoriaView.vue'
    'frontend/src/views/EstadisticasView.vue'
    'frontend/src/views/PanelRolView.vue'
    'frontend/src/views/__tests__/vistas-i1.spec.ts'
    'frontend/src/views/__tests__/vistas-i4.spec.ts'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
$rutasVersionadas = @(
    'frontend/src/components/layout/LayoutGestion.vue'
    'frontend/src/router/index.ts'
    'frontend/src/router/nombres.ts'
    'frontend/src/services/auditoria.ts'
    'frontend/src/services/gestion.ts'
    'frontend/src/views/AdminJuegosView.vue'
    'frontend/src/views/AdminUsuariosView.vue'
    'frontend/src/views/AuditoriaView.vue'
    'frontend/src/views/EstadisticasView.vue'
    'frontend/src/views/__tests__/vistas-i1.spec.ts'
    'frontend/src/views/__tests__/vistas-i4.spec.ts'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutasVersionadas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'feat(frontend): incorporar paneles de gestion y conectar las rutas'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```

### I4-T4 · Mateo Sosa

```powershell
if (git status --porcelain) { throw 'El árbol de trabajo debe estar limpio al iniciar este bloque.' }
$rutas = @(
    'CLAUDE.md'
    'VERSION'
    'docs/actas/iteracion-4.md'
    'docs/adr/ADR-010-limite-diario-de-fichas-regulares.md'
    'docs/pruebas/matriz_trazabilidad.md'
    'tests/api/test_i4_gestion.py'
    'tests/e2e/apoyo/stack.ts'
    'tests/e2e/playwright.config.ts'
    'tests/e2e/pruebas/i4-aceptacion.spec.ts'
)
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --worktree -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del snapshot.' }
git --literal-pathspecs add --all --force -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló git add.' }
git --literal-pathspecs restore --source=cb120043ce840ccc3f06c779492a153b5ba9940a --staged -- @rutas
if ($LASTEXITCODE -ne 0) { throw 'Falló la restauración del índice.' }
git diff --cached --name-status
git commit -m 'test(e2e): verificar gestion por rol y documentar la iteracion 4'
if ($LASTEXITCODE -ne 0) { throw 'Falló git commit.' }
```
