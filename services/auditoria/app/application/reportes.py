"""Serialización de reportes de la bitácora."""

import csv
from io import BytesIO, StringIO
from textwrap import wrap

from app.domain.bitacora import EventoAuditoria


def _celda_csv(valor: object) -> str:
    texto = "" if valor is None else str(valor)
    if texto.lstrip().startswith(("=", "+", "-", "@")) or texto.startswith(("\t", "\r", "\n")):
        return "'" + texto
    return texto


def exportar_csv(eventos: list[EventoAuditoria]) -> bytes:
    archivo = StringIO(newline="")
    escritor = csv.writer(archivo)
    campos = tuple(EventoAuditoria.__dataclass_fields__)
    escritor.writerow(campos)
    escritor.writerows(
        [_celda_csv(getattr(evento, campo)) for campo in campos] for evento in eventos
    )
    return archivo.getvalue().encode("utf-8-sig")


def _literal_pdf(texto: str) -> bytes:
    escapado = texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return escapado.encode("cp1252", errors="replace")


def exportar_pdf(eventos: list[EventoAuditoria]) -> bytes:
    """PDF de texto paginado con una fuente estándar y referencias a los eventos."""
    lineas: list[str] = []
    for evento in eventos:
        lineas.extend(
            wrap(
                f"{evento.fecha_evento.isoformat()} | {evento.tipo_evento} | "
                f"{evento.descripcion_evento}",
                width=94,
            )
        )
        lineas.extend(
            [
                f"Evento: {evento.id_evento} | IP: {evento.ip_origen}",
                f"Usuario: {evento.id_usuario or 'Sistema'}",
                f"Hash: {evento.hash_evento}",
            ]
        )
        for etiqueta, detalle in (
            ("Antes", evento.datos_anteriores),
            ("Después", evento.datos_nuevos),
        ):
            if detalle:
                lineas.extend(wrap(f"{etiqueta}: {detalle}", width=94))
        lineas.append("")
    if not lineas:
        lineas = ["Sin eventos para los filtros seleccionados."]
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
    ]
    paginas: list[str] = []
    for inicio in range(0, len(lineas), 53):
        pagina = len(objetos) + 1
        paginas.append(f"{pagina} 0 R")
        comandos = b"BT /F1 9 Tf 13 TL 44 794 Td (Bitacora de auditoria) Tj T* T* "
        comandos += b"".join(
            b"(" + _literal_pdf(linea) + b") Tj T* " for linea in lineas[inicio : inicio + 53]
        )
        comandos += b"ET"
        objetos.extend(
            [
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources "
                f"<< /Font << /F1 3 0 R >> >> /Contents {pagina + 1} 0 R >>".encode(),
                f"<< /Length {len(comandos)} >>\nstream\n".encode() + comandos + b"\nendstream",
            ]
        )
    objetos[1] = f"<< /Type /Pages /Kids [{' '.join(paginas)}] /Count {len(paginas)} >>".encode()
    salida = BytesIO()
    salida.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    posiciones = []
    for numero, objeto in enumerate(objetos, 1):
        posiciones.append(salida.tell())
        salida.write(f"{numero} 0 obj\n".encode() + objeto + b"\nendobj\n")
    inicio_tabla = salida.tell()
    cantidad = len(objetos) + 1
    salida.write(f"xref\n0 {cantidad}\n0000000000 65535 f \n".encode())
    for posicion in posiciones:
        salida.write(f"{posicion:010d} 00000 n \n".encode())
    salida.write(
        f"trailer\n<< /Size {cantidad} /Root 1 0 R >>\nstartxref\n{inicio_tabla}\n%%EOF\n".encode()
    )
    return salida.getvalue()
