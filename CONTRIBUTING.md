# Cómo contribuir

## Ramas

| Rama | Propósito | Cómo se actualiza |
|---|---|---|
| `feature/iN-<tarea>` | Una tarea de la iteración N (p. ej. `feature/i1-registro-jugador`). | Commits pequeños; PR hacia `dev`. |
| `dev` | Integración diaria. | Solo por PR con `ci-dev` en verde. |
| `test` | Validación completa de la iteración. | Solo por PR desde `dev` con `ci-test` en verde. |
| `main` | Versión estable y origen de producción. | Solo por PR desde `test`, con la prueba final en verde y confirmación del cliente académico. |

Nunca hagas push directo ni `--force` sobre `dev`, `test` o `main`.

## Commits

[Conventional Commits](https://www.conventionalcommits.org/es/) en español, con el
identificador de la historia o la regla cuando aplique:

```
feat(usuarios): validar dígito verificador de la cédula (RN-02, HU-01)
test(billetera): compra bloqueada al alcanzar el límite diario (RN-09)
ci: agregar pruebas de integración en la rama test
```

Tipos: `feat`, `fix`, `test`, `refactor`, `docs`, `ci`, `build`, `chore`, `perf`, `style`.
Un commit por unidad coherente (una prueba con su implementación, un endpoint, un componente,
una migración); cada commit deja el proyecto compilando y con las pruebas en verde.

## Reglas de código

- **TDD** para toda regla de negocio: prueba que falla → implementación mínima → refactor.
  Nombra las pruebas con el identificador que verifican (`test_rn11_...`, `test_pa04_...`).
- **Capas:** `api → application → domain`; `infrastructure` implementa los puertos. El dominio
  no importa FastAPI, SQLAlchemy ni httpx.
- **Nombres del dominio en español y exactamente como en el DER** (`estado_cuenta`,
  `saldo_promocional`, `Usuario`, `Billetera`). Docstrings y comentarios en español.
- **Tipado completo:** `mypy --strict` en Python y TypeScript `strict` en el frontend.
- **Errores** con el formato común `{"codigo", "mensaje", "regla"}`; todo rechazo por regla de
  negocio indica la regla.
- **Fechas** en UTC (`TIMESTAMP WITH TIME ZONE`); las reglas de las 00:00 usan
  `America/Guayaquil`.
- **Migraciones aditivas:** no borres ni renombres columnas en la misma versión que deja de
  usarlas, para que `scripts/revertir.sh` funcione sin restaurar respaldos.
- **Secretos** solo en variables de entorno o en `secretos/`; nunca en el repositorio.
- **Frontend:** la SPA no calcula premios, saldos ni resultados (RNF-03); solo `services/`
  llama a la API.
- **Cobertura mínima:** 80 % en billetera (ms-usuarios), juegos y auditoría; 70 % en el resto
  y en el frontend.

## Antes de abrir un PR

```bash
pre-commit install            # una vez
make lint test                # o los comandos equivalentes de cada carpeta
```

Actualiza `docs/pruebas/matriz_trazabilidad.md` si agregaste pruebas de requisitos.
