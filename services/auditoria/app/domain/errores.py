"""Taxonomía de errores del servicio.

Cada error lleva un código estable para el cliente, un mensaje legible y, cuando el rechazo
proviene de una regla de negocio, el identificador de la regla (por ejemplo ``RN-11``).
La capa ``api`` traduce cada clase a su código HTTP; el dominio no conoce HTTP.
"""


class ErrorDominio(Exception):
    """Error base de la aplicación."""

    codigo_por_defecto = "ERROR_DOMINIO"

    def __init__(self, mensaje: str, *, codigo: str | None = None, regla: str | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo or self.codigo_por_defecto
        self.regla = regla


class ErrorValidacion(ErrorDominio):
    """Los datos de entrada no cumplen el formato o el rango esperado."""

    codigo_por_defecto = "DATOS_INVALIDOS"


class ErrorReglaNegocio(ErrorDominio):
    """La operación viola una regla de negocio (Apéndice A)."""

    codigo_por_defecto = "REGLA_DE_NEGOCIO"


class ErrorConflicto(ErrorDominio):
    """La operación entra en conflicto con el estado actual (duplicados, estados inválidos)."""

    codigo_por_defecto = "CONFLICTO"


class ErrorNoEncontrado(ErrorDominio):
    """El recurso solicitado no existe o no pertenece al usuario."""

    codigo_por_defecto = "NO_ENCONTRADO"


class ErrorNoAutenticado(ErrorDominio):
    """Falta la sesión o el token es inválido o expiró."""

    codigo_por_defecto = "NO_AUTENTICADO"


class ErrorPermiso(ErrorDominio):
    """El usuario está autenticado, pero su rol no permite la operación."""

    codigo_por_defecto = "PERMISO_DENEGADO"


class ErrorServicioExterno(ErrorDominio):
    """Un servicio del que se depende no respondió o respondió con error."""

    codigo_por_defecto = "SERVICIO_NO_DISPONIBLE"
