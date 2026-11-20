# Tareas del proyecto. En Windows: usa Git Bash con `make` (winget install ezwinports.make)
# o ejecuta directamente los comandos de cada objetivo.
SHELL := bash
.DEFAULT_GOAL := ayuda

SERVICIOS := services/usuarios services/orquestador services/tragamonedas services/ruleta \
             services/blackjack services/auditoria services/estadisticas gateway mocks/identidad
COMPOSE := docker compose
COMPOSE_TEST := docker compose -f docker-compose.test.yml
PY ?= python

.PHONY: ayuda secretos up down logs ps reconstruir lint test test-integracion test-contrato \
        test-api e2e carga respaldo restaurar monitoreo generar-servicio instalar

ayuda: ## Muestra esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[33m%-18s\033[0m %s\n", $$1, $$2}'

secretos: ## Genera .env y secretos/ (no sobrescribe)
	$(PY) scripts/generar_secretos.py

.env: secretos

up: .env ## Levanta el stack de desarrollo y espera a que esté sano
	$(COMPOSE) up -d --build
	scripts/esperar_salud.sh

down: ## Detiene el stack (conserva los datos)
	$(COMPOSE) down

logs: ## Sigue los logs de todos los servicios
	$(COMPOSE) logs -f --tail=100

ps: ## Estado de los contenedores
	$(COMPOSE) ps

monitoreo: ## Levanta Prometheus (9090) y Grafana (3000)
	$(COMPOSE) --profile monitoreo up -d

instalar: ## Instala dependencias de desarrollo de cada servicio y del frontend
	@for s in $(SERVICIOS); do (cd $$s && $(PY) -m pip install -q -e ".[dev]") || exit 1; done
	cd frontend && npm ci

lint: ## ruff, mypy, eslint, vue-tsc y prettier
	@for s in $(SERVICIOS); do echo "→ $$s"; (cd $$s && ruff check . && ruff format --check . && mypy) || exit 1; done
	cd frontend && npm run lint:check && npm run type-check && npm run format:check

test: ## Pruebas unitarias (con umbral de cobertura) de todos los servicios y del frontend
	@for s in $(SERVICIOS); do echo "→ $$s"; (cd $$s && $(PY) -m pytest -q -m "not integracion" --cov) || exit 1; done
	cd frontend && npm run test:unit -- --run --coverage

test-integracion: .env ## Integración contra PostgreSQL real (requiere el stack de pruebas)
	$(COMPOSE_TEST) up -d --build --wait
	PRUEBAS_INTEGRACION=1 $(PY) -m pytest tests/infra -q
	@for s in services/usuarios services/orquestador services/auditoria services/estadisticas; do \
	  (cd $$s && PRUEBAS_INTEGRACION=1 $(PY) -m pytest -q -m integracion) || exit 1; done

test-contrato: ## Contratos de las interfaces (contracts/)
	@for s in $(SERVICIOS); do (cd $$s && $(PY) -m pytest -q -m contrato) || exit 1; done

test-api: .env ## API end-to-end por el gateway (requiere el stack de pruebas)
	$(PY) -m pytest tests/api -q

e2e: ## Pruebas E2E de interfaz con Playwright (requiere el stack de pruebas)
	cd tests/e2e && npx playwright test

carga: ## Prueba de carga Locust (desde la I2)
	locust -f tests/carga/locustfile.py --headless -u 50 -r 10 -t 2m --host https://localhost

respaldo: ## Respaldo de las tres bases (pg_dump)
	scripts/respaldo.sh

restaurar: ## Restaura un respaldo: make restaurar ORIGEN=respaldos/<fecha>
	scripts/restaurar.sh $(ORIGEN)

generar-servicio: ## Genera un servicio del catálogo: make generar-servicio NOMBRE=ruleta
	$(PY) scripts/generar_servicio.py $(NOMBRE)
