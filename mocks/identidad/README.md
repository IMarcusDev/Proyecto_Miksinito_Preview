# mock-identidad

Servicio simulado de verificación de identidad (IVerificacionIdentidad). Puerto 8009. Generado desde `templates/microservicio/`.

## Capas

| Carpeta | Responsabilidad |
|---|---|
| `app/api/` | Routers FastAPI, esquemas Pydantic, dependencias y control de acceso. |
| `app/application/` | Casos de uso y puertos (interfaces). Sin FastAPI ni SQL. |
| `app/domain/` | Entidades, reglas de negocio y máquinas de estado. Python puro. |
| `app/infrastructure/` | Adaptadores: configuración, BD, HTTP, seguridad, observabilidad. |

Regla de dependencia: `api → application → domain`; `infrastructure` implementa los puertos.

## Comandos

```bash
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
ruff check . && ruff format --check . && mypy
pytest tests/unit --cov                          # unitarias con umbral de cobertura
PRUEBAS_INTEGRACION=1 pytest -m integracion      # requiere `docker compose up`
```
