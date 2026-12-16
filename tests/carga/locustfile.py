"""KPI-08: 50 jugadores simultáneos, 20 rondas válidas por jugador, p95 <= 2 s."""

import json
from collections import deque
from uuid import uuid4

from locust import HttpUser, events, task
from locust.exception import StopUser

from tests.carga.preparar import ARCHIVO, PARTIDAS, USUARIOS

RUTA = "/api/juegos/apuestas"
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
            if respuesta.status_code != 200 or respuesta.json().get("estado_partida") != "cerrada":
                respuesta.failure(f"Tirada no completada (HTTP {respuesta.status_code})")
        self.rondas += 1
        if self.rondas == PARTIDAS:
            raise StopUser()


@events.quitting.add_listener
def comprobar_kpi(environment, **_kwargs) -> None:
    estadisticas = environment.stats.get(RUTA, "POST")
    p95 = estadisticas.get_response_time_percentile(0.95)
    if estadisticas.num_requests != USUARIOS * PARTIDAS or estadisticas.num_failures or p95 > 2000:
        environment.process_exit_code = 1
