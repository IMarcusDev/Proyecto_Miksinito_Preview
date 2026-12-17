# Configuración del repositorio en GitHub

Pasos únicos para que los pipelines y la protección de ramas funcionen como describe ADR-004.
Si tienes `gh` autenticado (`gh auth login`), los comandos de abajo lo hacen por ti; sustituye
`PROPIETARIO/REPO`.

## 1. Publicar el repositorio

```bash
gh repo create PROPIETARIO/casino-virtual --private --source . --remote origin
git push -u origin main dev test
git push origin feature/i0-fundaciones
```

## 2. Protección de ramas

| Rama | PR obligatorio | Aprobaciones | Checks obligatorios | Push directo / force push |
|---|---|---|---|---|
| `dev` | Sí | 1 | `ci-dev / Resumen` | No / No |
| `test` | Sí | 1 | `ci-test / Integración, contrato, API y E2E`, `ci-test / Seguridad (bandit, pip-audit, npm audit, trivy)` | No / No |
| `main` | Sí | 1 (cliente académico o representante) | `cd-main / Regresión completa / Integración, contrato, API y E2E`, `cd-main / Imagen *` | No / No |

```bash
proteger() {  # $1 = rama, $2.. = checks obligatorios
  local rama=$1; shift
  local checks; checks=$(printf '"%s",' "$@"); checks="[${checks%,}]"
  gh api -X PUT "repos/PROPIETARIO/REPO/branches/$rama/protection" --input - <<EOF
{
  "required_status_checks": { "strict": true, "contexts": $checks },
  "enforce_admins": true,
  "required_pull_request_reviews": { "required_approving_review_count": 1 },
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_linear_history": false
}
EOF
}
proteger dev  "Resumen"
proteger test "Integración, contrato, API y E2E" "Seguridad (bandit, pip-audit, npm audit, trivy)"
proteger main "Regresión completa / Integración, contrato, API y E2E"
```

> Los nombres de los checks aparecen tras la primera ejecución de cada workflow; si GitHub
> muestra otro nombre, usa exactamente ese.

## 3. Entorno `produccion` (aprobación manual)

```bash
gh api -X PUT "repos/PROPIETARIO/REPO/environments/produccion" --input - <<'EOF'
{
  "reviewers": [{ "type": "User", "id": ID_DEL_REVISOR }],
  "deployment_branch_policy": { "protected_branches": true, "custom_branch_policies": false }
}
EOF
```

`ID_DEL_REVISOR` se obtiene con `gh api users/<usuario> --jq .id`. Una vez publicado el Release
desde `main`, abre **Actions → cd-main → Run workflow**, elige `main` y escribe su etiqueta.
GitHub pide la aprobación adicional de los revisores si el entorno los tiene configurados.

## 4. Secretos y variables

| Nombre | Tipo | Dónde | Uso |
|---|---|---|---|
| `ENV_PRODUCCION` | Secreto | Entorno `produccion` | Contenido completo del `.env` de producción (ver `.env.example`). |
| `JWT_PRIVADA_PEM` | Secreto | Entorno `produccion` | Clave privada RS256 (solo ms-usuarios). |
| `JWT_PUBLICA_PEM` | Secreto | Entorno `produccion` | Clave pública RS256. |
| `E2E_ITERACION` | Variable | Repositorio | Filtro de las E2E de la iteración en `ci-test` (p. ej. `Iteración 1`). |

Las imágenes se publican en `ghcr.io/<propietario>/proyecto-mikasinito-final-<servicio>`.
El workflow vincula cada paquete al repositorio mediante la etiqueta OCI de origen y declara los
permisos `packages: write` y `contents: write` en los jobs que los usan.

```bash
gh secret set ENV_PRODUCCION --env produccion < .env.produccion
gh secret set JWT_PRIVADA_PEM --env produccion < secretos/jwt_privada.pem
gh secret set JWT_PUBLICA_PEM --env produccion < secretos/jwt_publica.pem
gh variable set E2E_ITERACION --body "Iteración 1"
```

## 5. Desarrollo local

```bash
pip install pre-commit && pre-commit install   # instala también el hook commit-msg
```
