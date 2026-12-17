"""Adaptadores de los puertos de ms-usuarios (patrón Adapter).

Cambiar el mock de identidad o Mailpit por otro proveedor solo requiere otro adaptador.
"""

import asyncio
import hashlib
import hmac
import logging
import time
from dataclasses import asdict
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from uuid import UUID, uuid4

import aiosmtplib
import bcrypt
import httpx
import jwt
import pyotp
from cryptography.fernet import Fernet, InvalidToken

from app.application.puertos import EventoAuditoria, ResultadoIdentidad, TokenEmitido
from app.application.seguridad import Rol
from app.domain.errores import ErrorServicioExterno

_registro = logging.getLogger(__name__)


# ------------------------------------------------------------------ RNF-04 cifrado
class CifradorFernet:
    """Fernet (AES-128-CBC + HMAC) para datos personales; HMAC-SHA256 para búsquedas."""

    def __init__(self, clave_cifrado: str, clave_hmac: str) -> None:
        if not clave_cifrado or not clave_hmac:
            raise RuntimeError("Faltan CLAVE_CIFRADO_DATOS o CLAVE_HMAC (RNF-04).")
        self._fernet = Fernet(clave_cifrado.encode())
        self._clave_hmac = clave_hmac.encode()

    def cifrar(self, texto: str) -> str:
        return self._fernet.encrypt(texto.encode()).decode()

    def descifrar(self, cifrado: str) -> str:
        try:
            return self._fernet.decrypt(cifrado.encode()).decode()
        except InvalidToken as error:
            raise RuntimeError("No se pudo descifrar el dato: clave incorrecta.") from error

    def _hmac(self, contexto: str, valor: str) -> str:
        return hmac.new(
            self._clave_hmac, f"{contexto}:{valor}".encode(), hashlib.sha256
        ).hexdigest()

    def hash_cedula(self, cedula: str) -> str:
        return self._hmac("cedula", cedula)

    def hash_codigo(self, id_usuario: UUID, codigo: str) -> str:
        return self._hmac(f"codigo:{id_usuario}", codigo)


# ------------------------------------------------------------------ RNF-02 contraseñas
class HasherBcrypt:
    """bcrypt con sal por contraseña; se ejecuta en un hilo para no bloquear el bucle."""

    def __init__(self, rondas: int = 12) -> None:
        self._rondas = rondas

    async def generar(self, contrasena: str) -> str:
        sal = bcrypt.gensalt(self._rondas)
        resultado = await asyncio.to_thread(bcrypt.hashpw, contrasena.encode(), sal)
        return resultado.decode()

    async def verificar(self, contrasena: str, hash_guardado: str) -> bool:
        return await asyncio.to_thread(bcrypt.checkpw, contrasena.encode(), hash_guardado.encode())


# ------------------------------------------------------------------ JWT y TOTP
class EmisorJwt:
    """JWT RS256 firmado con la clave privada (solo ms-usuarios la tiene)."""

    def __init__(self, clave_privada: str, emisor: str, minutos: int) -> None:
        self._clave = clave_privada
        self._emisor = emisor
        self._duracion = timedelta(minutes=minutos)

    def emitir(self, id_usuario: UUID, rol: Rol, ahora: datetime) -> TokenEmitido:
        if not self._clave:
            raise RuntimeError("Falta la clave privada JWT (JWT_CLAVE_PRIVADA_ARCHIVO).")
        expira = ahora + self._duracion
        datos = {
            "sub": str(id_usuario),
            "rol": rol,
            "iss": self._emisor,
            "iat": ahora.timestamp(),
            "exp": expira,
            "jti": uuid4().hex,
        }
        return TokenEmitido(jwt.encode(datos, self._clave, algorithm="RS256"), expira)


class TotpPyotp:
    def __init__(self, emisor: str) -> None:
        self._emisor = emisor

    def nuevo_secreto(self) -> str:
        return pyotp.random_base32()

    def uri(self, secreto: str, correo: str) -> str:
        return pyotp.TOTP(secreto).provisioning_uri(name=correo, issuer_name=self._emisor)

    def verificar(self, secreto: str, codigo: str, ahora: datetime) -> bool:
        if not secreto or not codigo.isdigit():
            return False
        return pyotp.TOTP(secreto).verify(codigo, for_time=ahora, valid_window=1)


# ------------------------------------------------------------------ circuit breaker
class CircuitBreaker:
    """Tras ``umbral`` fallas seguidas, falla de inmediato durante ``espera`` segundos."""

    def __init__(self, umbral: int = 5, espera: float = 30.0) -> None:
        self._umbral = umbral
        self._espera = espera
        self._fallas = 0
        self._abierto_hasta = 0.0

    def verificar_disponible(self, servicio: str) -> None:
        if time.monotonic() < self._abierto_hasta:
            raise ErrorServicioExterno(f"{servicio} no está disponible (circuito abierto).")

    def exito(self) -> None:
        self._fallas = 0

    def falla(self) -> None:
        self._fallas += 1
        if self._fallas >= self._umbral:
            self._abierto_hasta = time.monotonic() + self._espera
            self._fallas = 0


# ------------------------------------------------------------------ servicios externos
class ClienteIdentidadHttp:
    """IVerificacionIdentidad (contracts/identidad). Timeout de 10 s (RF-02)."""

    def __init__(
        self, cliente: httpx.AsyncClient, url: str, timeout: float, circuito: CircuitBreaker
    ) -> None:
        self._cliente = cliente
        self._url = url.rstrip("/")
        self._timeout = timeout
        self._circuito = circuito

    async def verificar(self, cedula: str, fecha_nacimiento: date) -> ResultadoIdentidad:
        self._circuito.verificar_disponible("El servicio de identidad")
        try:
            respuesta = await self._cliente.post(
                f"{self._url}/identidad/verificaciones",
                json={"cedula": cedula, "fecha_nacimiento": fecha_nacimiento.isoformat()},
                timeout=self._timeout,
            )
            respuesta.raise_for_status()
            datos = respuesta.json()
        except (httpx.HTTPError, ValueError) as error:
            self._circuito.falla()
            raise ErrorServicioExterno("El servicio de identidad no respondió.") from error
        self._circuito.exito()
        return ResultadoIdentidad(bool(datos["coincide"]), datos.get("motivo"))


class CorreoSmtp:
    """ICorreo sobre SMTP (Mailpit en desarrollo)."""

    def __init__(self, host: str, puerto: int, remitente: str) -> None:
        self._host = host
        self._puerto = puerto
        self._remitente = remitente

    async def enviar_codigo(self, correo: str, nombre: str, codigo: str) -> None:
        mensaje = EmailMessage()
        mensaje["From"] = f"Casino Virtual <{self._remitente}>"
        mensaje["To"] = correo
        mensaje["Subject"] = f"{codigo} es tu código de activación"
        mensaje.set_content(
            f"Hola, {nombre}:\n\n"
            f"Tu código para activar la cuenta en Casino Virtual es {codigo}.\n"
            "Vence en 15 minutos y admite 5 intentos.\n\n"
            "Si no solicitaste esta cuenta, ignora este correo.\n"
            "Plataforma exclusiva para mayores de 18 años. Las fichas son ficticias."
        )
        await aiosmtplib.send(mensaje, hostname=self._host, port=self._puerto, timeout=10)


class PublicadorAuditoriaHttp:
    """Patrón Observer/Publisher: publica cada operación crítica en IAuditoria (RF-14)."""

    def __init__(self, cliente: httpx.AsyncClient, url: str) -> None:
        self._cliente = cliente
        self._url = url.rstrip("/")

    async def publicar(self, evento: EventoAuditoria) -> None:
        cuerpo = {k: v for k, v in asdict(evento).items() if v is not None}
        if "id_usuario" in cuerpo:
            cuerpo["id_usuario"] = str(cuerpo["id_usuario"])
        try:
            respuesta = await self._cliente.post(f"{self._url}/auditoria/eventos", json=cuerpo)
            respuesta.raise_for_status()
        except httpx.HTTPError as error:
            _registro.error("no se pudo registrar el evento de auditoría %s", evento.tipo_evento)
            raise ErrorServicioExterno(
                "No se pudo registrar la operación en la auditoría; se revirtió.",
                codigo="AUDITORIA_NO_DISPONIBLE",
                regla="RN-20",
            ) from error
