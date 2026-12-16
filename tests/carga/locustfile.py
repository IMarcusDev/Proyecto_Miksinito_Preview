"""KPI-08: 50 jugadores simultáneos, 20 rondas válidas por jugador, p95 <= 2 s."""

import json
import logging
from collections import deque
from uuid import uuid4

from locust import HttpUser, events, task
from locust.exception import StopUser

from tests.carga.preparar import ARCHIVO, PARTIDAS, USUARIOS

RUTA = "/api/juegos/apuestas"
UMBRAL_P95_MS = 2000
registro = logging.getLogger(__name__)
jugadores = deque(json.loads(ARCHIVO.read_text(encoding="utf-8")))


class Jugador(HttpUser):
    def on_start(self) -> None:
        self.datos = jugadores.popleft()
        self.rondas = 0

    @task
    def jugar(self) -> None:
        with self.client.post(
            RUTA,
            headers=self.datos["cabecera"],
            json={
                "id_partida": str(uuid4()),
                "id_juego": self.datos["juego"],
                "id_sesion": self.datos["sesion"],
                "monto": 10,
            },
            catch_response=True,
        ) as respuesta:
            try:
                cuerpo = respuesta.json()
            except ValueError:
                cuerpo = {}
            if not isinstance(cuerpo, dict):
                cuerpo = {}
            if respuesta.status_code != 200 or cuerpo.get("estado_partida") != "cerrada":
                motivo = cuerpo.get("codigo") or cuerpo.get("estado_partida") or "sin código"
                respuesta.failure(f"Tirada no completada (HTTP {respuesta.status_code}, {motivo})")
        self.rondas += 1
        if self.rondas == PARTIDAS:
            raise StopUser()


@events.quitting.add_listener
def comprobar_kpi(environment, **_kwargs) -> None:
    estadisticas = environment.stats.get(RUTA, "POST")
    p95 = estadisticas.get_response_time_percentile(0.95)
    esperadas = USUARIOS * PARTIDAS
    incumple = (
        estadisticas.num_requests != esperadas
        or estadisticas.num_failures > 0
        or p95 > UMBRAL_P95_MS
    )
    informar = registro.error if incumple else registro.info
    informar(
        "CP-R01: %d/%d apuestas, %d fallos, p95=%d ms (máximo %d ms).",
        estadisticas.num_requests,
        esperadas,
        estadisticas.num_failures,
        p95,
        UMBRAL_P95_MS,
    )
    if incumple:
        environment.process_exit_code = 1
