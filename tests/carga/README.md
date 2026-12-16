# Prueba de carga (Locust)

CP-R01 mide 50 jugadores simultáneos con 20 partidas por jugador, 1.000 respuestas válidas y p95 ≤ 2 s (RNF-01, KPI-08). El trabajo **Carga de apuestas** de `cd-main.yml` lo ejecuta sobre el stack de pruebas.

```bash
docker compose -f docker-compose.test.yml up -d --build --wait
python -m pip install -r tests/requirements.txt locust
python -m tests.carga.preparar
python -m locust -f tests/carga/locustfile.py --headless -u 50 -r 50 -t 60s --host http://localhost:8000
```

La preparación registra y activa cuentas sintéticas en Mailpit. Durante la medición se envían solo apuestas de 10 fichas a través del gateway.
