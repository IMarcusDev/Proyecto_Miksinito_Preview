# Pull requests de migración por iteración

Primero se integran las ramas personales en dev y se abre un PR de dev a test. Después de fusionarlo y validar test, se abre el PR de test a main. Registra la aprobación antes de fusionar a main. Usa el método **Create a merge commit** en las promociones para conservar los SHA de los commits y su ascendencia entre iteraciones. Los commits de fusión se cuentan aparte de los 40 de contenido.

[Comandos de los 40 commits](Comandos_commits_migracion.md) · [Plan de migración](Plan_commits_migracion.md)

## Publicar e integrar las ramas personales

Cada persona publica su rama después de ejecutar sus bloques.

```powershell
$rama = git branch --show-current
if (-not $rama) { throw 'Abre la rama personal antes de publicar.' }
git push -u origin $rama
```

Luego la persona que coordina la iteración integra ambos grupos. El ejemplo usa I0 y parte de dev en la base común. Para las siguientes rondas actualiza el valor de $ronda. Si dev está protegida y exige PR, crea una rama de integración desde origin/dev y sube esa rama para revisión.

```powershell
git fetch origin
if ($LASTEXITCODE -ne 0) { throw 'Falló git fetch.' }
git switch dev
if ($LASTEXITCODE -ne 0) { throw 'Falló el cambio a dev.' }
git merge --ff-only origin/dev
if ($LASTEXITCODE -ne 0) { throw 'Las referencias de dev requieren revisión.' }
$base = git rev-parse HEAD
$ronda = 'i0'
git cherry-pick "${base}..origin/migracion/${ronda}-marcos"
if ($LASTEXITCODE -ne 0) { throw 'Revisa la integración de Marcos.' }
git cherry-pick "${base}..origin/migracion/${ronda}-mateo"
if ($LASTEXITCODE -ne 0) { throw 'Revisa la integración de Mateo.' }
git push origin dev
```

Las ramas del ejemplo se llaman migracion/i0-marcos y migracion/i0-mateo. Marcos publica dev, test y main desde I0-M1, que ya forma parte de la asignación de I0. El cherry-pick de las ramas personales importa los nueve commits restantes de esa ronda. En las siguientes iteraciones ambos crean sus ramas desde el mismo dev del cierre anterior.

## Función para abrir los PR

Pega esta función una vez en PowerShell con GitHub CLI autenticado. Cada bloque siguiente abre un solo PR. Para usar la interfaz web de GitHub, copia el título y el texto entre las marcas de la variable $cuerpo.

```powershell
function New-PrMigracion {
    param([string]$Base, [string]$Head, [string]$Titulo, [string]$Cuerpo)
    $url = git remote get-url origin
    if ($LASTEXITCODE -ne 0 -or $url -notmatch '^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)(?<repo>[^/]+/[^/]+)$') {
        throw 'Configura origin con la URL del repositorio nuevo.'
    }
    $repo = $Matches.repo -replace '\.git$', ''
    if ($repo -ieq 'IMarcusDev/Proyecto_Miksinito_Preview') {
        throw 'origin apunta al repositorio anterior. Usa el repositorio nuevo.'
    }
    $archivo = New-TemporaryFile
    try {
        [IO.File]::WriteAllText($archivo.FullName, $Cuerpo, [Text.UTF8Encoding]::new($false))
        gh pr create --repo $repo --base $Base --head $Head --title $Titulo --body-file $archivo.FullName
        if ($LASTEXITCODE -ne 0) { throw 'GitHub no pudo abrir el PR.' }
    } finally {
        Remove-Item -LiteralPath $archivo.FullName
    }
}
```

## I0 · Fundaciones DevOps

### dev → test

```powershell
$cuerpo = @'
## Alcance

Completa la inicialización del monorepo con los servicios base, el gateway, el mock de identidad, Vue, Compose, PostgreSQL, observabilidad y la documentación del proyecto.

## Validación

- [ ] Comprobar salud del stack, aislamiento de bases de datos y prueba de humo HTTPS.
- [ ] Cotejar el árbol con dc2f4a0 según las exclusiones del plan de migración.
'@
New-PrMigracion -Base test -Head dev -Titulo 'chore(migracion): integrar I0 Fundaciones DevOps en test' -Cuerpo $cuerpo
```

### test → main

```powershell
$cuerpo = @'
## Entrega

Promueve la estructura del proyecto y sus fundaciones de infraestructura y CI.

## Antes de fusionar

- [ ] Confirmar los checks de test, el humo HTTPS y la configuración de las variables y secretos del repositorio nuevo.
- [ ] Registrar la aprobación para promover I0 a main.
'@
New-PrMigracion -Base main -Head test -Titulo 'chore(migracion): promover I0 Fundaciones DevOps a main' -Cuerpo $cuerpo
```

## I1 · Cuentas y auditoría

### dev → test

```powershell
$cuerpo = @'
## Alcance

Importa registro, activación, acceso, compra, bitácora encadenada, cifrado de datos personales y pantallas J01 a J04.

## Validación

- [ ] Ejecutar PA-01 a PA-03 por API e interfaz y verificar la bitácora y el tope diario de compras.
- [ ] Cotejar el árbol versionado con el snapshot corregido de I1, 6b95573.
'@
New-PrMigracion -Base test -Head dev -Titulo 'chore(migracion): integrar I1 Cuentas y auditoría en test' -Cuerpo $cuerpo
```

### test → main

```powershell
$cuerpo = @'
## Entrega

Promueve los flujos de cuentas y billetera con auditoría de operaciones críticas.

## Antes de fusionar

- [ ] Confirmar los checks de integración, las migraciones y la regresión de PA-01 a PA-03.
- [ ] Registrar la aprobación para promover I1 a main.
'@
New-PrMigracion -Base main -Head test -Titulo 'chore(migracion): promover I1 Cuentas y auditoría a main' -Cuerpo $cuerpo
```

## I2 · Orquestador y tragamonedas

### dev → test

```powershell
$cuerpo = @'
## Alcance

Importa catálogo, saga de apuestas, tragamonedas, premios mixtos, historial de billetera y el escenario CP-R01.

## Validación

- [ ] Verificar compensación, concurrencia, idempotencia y aceptación por interfaz. Registrar el resultado de CP-R01 para este corte histórico.
- [ ] Cotejar el árbol versionado con el snapshot corregido de I2, 4628cbb.
'@
New-PrMigracion -Base test -Head dev -Titulo 'chore(migracion): integrar I2 Orquestador y tragamonedas en test' -Cuerpo $cuerpo
```

### test → main

```powershell
$cuerpo = @'
## Entrega

Promueve apuestas de tragamonedas con movimientos idempotentes y premios mixtos.

## Antes de fusionar

- [ ] Confirmar los checks de contratos, billetera y aceptación. Registrar el resultado de CP-R01 y las desviaciones del corte histórico si las hubiera.
- [ ] Registrar la aprobación para promover I2 a main.
'@
New-PrMigracion -Base main -Head test -Titulo 'chore(migracion): promover I2 Orquestador y tragamonedas a main' -Cuerpo $cuerpo
```

## I3 · Ruleta y blackjack

### dev → test

```powershell
$cuerpo = @'
## Alcance

Importa motores, mesas, migraciones y contratos de ruleta europea y blackjack, con las reglas del ADR-009.

## Validación

- [ ] Ejecutar las pruebas unitarias, API y Playwright de ambos juegos.
- [ ] Cotejar el árbol versionado con el snapshot corregido de I3, c711c6f.
'@
New-PrMigracion -Base test -Head dev -Titulo 'chore(migracion): integrar I3 Ruleta y blackjack en test' -Cuerpo $cuerpo
```

### test → main

```powershell
$cuerpo = @'
## Entrega

Promueve ruleta y blackjack integrados con el orquestador, la billetera y la interfaz del jugador.

## Antes de fusionar

- [ ] Confirmar la regresión de los tres juegos y el resultado de las migraciones de catálogo y partidas.
- [ ] Registrar la aprobación para promover I3 a main.
'@
New-PrMigracion -Base main -Head test -Titulo 'chore(migracion): promover I3 Ruleta y blackjack a main' -Cuerpo $cuerpo
```

## I4 · Juego responsable y gestión

### dev → test

```powershell
$cuerpo = @'
## Alcance

Importa canje, límites sobre fichas regulares, gestión por rol, estadísticas y auditoría. Incluye los arreglos de puertos HTTPS y de CP-R01.

## Validación

- [ ] Validar permisos, canje, límites, pausa y regresión de integración, contrato, API y E2E.
- [ ] Cotejar el árbol versionado con el snapshot corregido de I4, cb12004.
'@
New-PrMigracion -Base test -Head dev -Titulo 'chore(migracion): integrar I4 Juego responsable y gestión en test' -Cuerpo $cuerpo
```

### test → main

```powershell
$cuerpo = @'
## Entrega

Promueve juego responsable y gestión por rol con las correcciones finales de HTTPS y rendimiento de apuestas.

## Antes de fusionar

- [ ] Confirmar regresión, seguridad e imágenes. Verificar CP-R01 con 1.000 apuestas, 0 fallos y p95 de hasta 2.000 ms.
- [ ] Registrar la aprobación para promover I4 a main.
'@
New-PrMigracion -Base main -Head test -Titulo 'chore(migracion): promover I4 Juego responsable y gestión a main' -Cuerpo $cuerpo
```
