# Guía de migración de Casino Virtual

Esta carpeta está en `main` del repositorio deprecado. La migración se ejecuta desde
el repositorio nuevo [Proyecto_Mikasinito_Final](https://github.com/IMarcusDev/Proyecto_Mikasinito_Final).

| Iteración | Fuente de los commits |
|---|---|
| I0 | `dc2f4a0365c8d68894b95199e5f3803a1ce770d6` |
| I1 | `6b955737ac02123cc3098ee4c0f549b8f1829527` |
| I2 | `4628cbbd85a83653d43d940251ecfd5c9e991241` |
| I3 | `c711c6fff7df91bc4ad7bcab14399a3927e6096a` |
| I4 | `cb120043ce840ccc3f06c779492a153b5ba9940a` |

Git descarga todos los snapshots al traer `main`. Cada bloque usa el SHA de su
iteración para recuperar las rutas que le corresponden. Por ejemplo, el
[panel provisional de I1](https://github.com/IMarcusDev/Proyecto_Miksinito_Preview/blob/6b955737ac02123cc3098ee4c0f549b8f1829527/frontend/src/views/PanelRolView.vue)
se agrega en I1-T2 y se retira en I4-T3.

## Bash en Fedora, Linux o Git Bash

Desde la raíz del repositorio nuevo, descarga las fuentes y guarda el aplicador en un
archivo temporal. Los comandos sirven aunque todavía no hayas agregado el remoto
`origen-migracion`.

```bash
git fetch --no-tags https://github.com/IMarcusDev/Proyecto_Miksinito_Preview.git main &&
aplicador=$(mktemp) &&
git show "FETCH_HEAD:docs/migracion/aplicar_commit.sh" > "$aplicador"
```

Si ya estás en `migracion/i1-mateo` y terminaste I1-T1, continúa con I1-T2:

```bash
bash "$aplicador" I1-T2
```

Si copiaste a mano archivos para I1-T2, revisa tus cambios con `git status`. Cuando
quieras reemplazar las rutas de ese bloque con las versiones exactas de I1, ejecuta:

```bash
bash "$aplicador" I1-T2 --restaurar-rutas
```

Cada ejecución prepara y crea un solo commit. Completa los bloques en orden:

| Iteración | Marcos Escobar | Mateo Sosa |
|---|---|---|
| I1 | I1-M1 a I1-M4 | I1-T1 a I1-T4 |
| I2 | I2-M1 a I2-M4 | I2-T1 a I2-T4 |
| I3 | I3-M1 a I3-M3 | I3-T1 a I3-T3 |
| I4 | I4-M1 a I4-M4 | I4-T1 a I4-T4 |

Las ramas personales se crean desde `origin/dev` del repo nuevo. Si ya tienes una rama
con commits, continúa desde esa rama. Para crear una nueva, este ejemplo usa la de
Mateo para I1:

```bash
git fetch origin
git switch -c migracion/i1-mateo origin/dev
```

Al completar tus bloques, publica tu rama y abre el PR a `dev`. La promoción a
`test` se hace con ambas contribuciones integradas.

```bash
git push -u origin "$(git branch --show-current)"
```

## Material completo

- [Plan y puntos de corte](Plan_commits_migracion.md)
- [Comandos de PowerShell, incluida la inicialización de I0](Comandos_commits_migracion.md)
- [Inventario de rutas por commit](Inventario_commits_migracion.csv)
- [Títulos y descripciones de los PR](Pull_requests_migracion.md)
