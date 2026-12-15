"""IJuego determinista para PA-04 y fallos reproducibles. Solo se monta en Compose de pruebas."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class JuegoPrueba(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        if self.path != "/interno/juego/resolver":
            self.send_error(503)
            return
        entrada = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if not entrada["minimo"] <= entrada["monto"] <= entrada["maximo"]:
            self.send_error(422)
            return
        cuerpo = json.dumps({"resultado": ["7", "7", "7"], "premio": 50 * entrada["monto"]})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(cuerpo.encode())


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8010), JuegoPrueba).serve_forever()  # noqa: S104
