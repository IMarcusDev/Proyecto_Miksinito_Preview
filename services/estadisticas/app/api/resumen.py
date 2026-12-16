"""Consultas de agregados operativos y persistencia de resúmenes (RF-15)."""

import asyncio
import json
from datetime import UTC, date, datetime, time, timedelta, timezone
from typing import Annotated, Literal

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel, TypeAdapter, ValidationError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencias import requiere_roles
from app.application.seguridad import UsuarioAutenticado
from app.domain.errores import ErrorServicioExterno
from app.infrastructure.bd import obtener_sesion
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import obtener_cliente_http

router = APIRouter(prefix="/estadisticas")
ECUADOR = timezone(timedelta(hours=-5))


class DatosUsuarios(BaseModel):
    usuarios_registrados: int
    fichas_compradas: int


class PartidasDia(BaseModel):
    fecha: date
    juego: str
    partidas: int
    apostadas: int
    pagadas: int


class Resumen(DatosUsuarios):
    partidas: list[PartidasDia]
    fichas_apostadas: int
    fichas_pagadas: int
    retorno_porcentaje: float | None
    sin_datos: bool


async def _obtener[T](url: str, modelo: TypeAdapter[T], parametros: dict[str, str]) -> T:
    try:
        respuesta = await obtener_cliente_http().get(
            f"{url.rstrip('/')}/interno/estadisticas", params=parametros
        )
        respuesta.raise_for_status()
        return modelo.validate_json(respuesta.content)
    except (httpx.HTTPError, ValidationError) as error:
        raise ErrorServicioExterno("No se pudieron obtener los datos del período.") from error


@router.get("/resumen")
async def resumen(
    _: Annotated[
        UsuarioAutenticado, Depends(requiere_roles("administrador", "auditor_cumplimiento"))
    ],
    db: Annotated[AsyncSession, Depends(obtener_sesion)],
    dias: Literal["1", "7", "30"] = "1",
) -> Resumen:
    ahora = datetime.now(UTC)
    hoy = ahora.astimezone(ECUADOR).date()
    fecha_inicio = hoy - timedelta(days=int(dias) - 1)
    desde = datetime.combine(fecha_inicio, time.min, ECUADOR)
    parametros = {"desde": desde.isoformat(), "hasta": ahora.isoformat()}
    config = obtener_configuracion()
    usuarios, partidas = await asyncio.gather(
        _obtener(config.url_ms_usuarios, TypeAdapter(DatosUsuarios), parametros),
        _obtener(config.url_ms_orquestador, TypeAdapter(list[PartidasDia]), parametros),
    )
    apostadas = sum(p.apostadas for p in partidas)
    pagadas = sum(p.pagadas for p in partidas)
    resultado = Resumen(
        **usuarios.model_dump(),
        partidas=partidas,
        fichas_apostadas=apostadas,
        fichas_pagadas=pagadas,
        retorno_porcentaje=round(100 * pagadas / apostadas, 2) if apostadas else None,
        sin_datos=not (usuarios.usuarios_registrados or usuarios.fichas_compradas or partidas),
    )
    async with db.begin():
        await db.execute(
            text("""
            INSERT INTO resumen_estadistico (dias, fecha_corte, calculado_en, datos)
            VALUES (:dias, :hoy, :ahora, CAST(:datos AS jsonb))
            ON CONFLICT (dias, fecha_corte) DO UPDATE
            SET calculado_en = excluded.calculado_en, datos = excluded.datos
            WHERE resumen_estadistico.calculado_en < excluded.calculado_en
        """),
            {
                "dias": int(dias),
                "hoy": hoy,
                "ahora": ahora,
                "datos": json.dumps(resultado.model_dump(mode="json")),
            },
        )
    return resultado
