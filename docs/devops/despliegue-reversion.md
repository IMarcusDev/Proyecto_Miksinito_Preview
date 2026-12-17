# Despliegue y reversión

## Publicar y aprobar una versión

1. Comprueba en el PR a `main` la regresión completa, CP-R01, restauración, integridad de auditoría y seguridad. La integración requiere la aprobación del cliente académico.
2. Al integrar en `main`, `cd-main` publica las imágenes de GHCR, el tag y el GitHub Release según `VERSION`.
3. En **Actions → cd-main → Run workflow**, selecciona `main` e introduce la etiqueta publicada en `etiqueta`. La acción comprueba que el tag pertenece al commit de la ejecución. Si hay revisores del entorno `produccion`, estos deben aprobar el job. [Configuración de GitHub](configuracion_github.md)
4. Revisa el humo de HTTPS, portada, registro, activación por Mailpit privado, inicio de sesión, compra y partida. El runner levanta un stack efímero con las imágenes publicadas. Revisa su resumen y el resultado de los pasos antes de dar por validada la entrega.

## Ejecutar en un host persistente

Usa el Compose publicado con la versión, un `.env` propio, el par de claves JWT y acceso de lectura al registro. Conserva las claves de cifrado y HMAC junto con el respaldo según el procedimiento de custodia.

```bash
export REGISTRO=ghcr.io/propietario
bash scripts/desplegar_produccion.sh v1.0.0
```

El script respalda las bases si ya existe un stack, espera los healthchecks y registra la versión desplegada en `.version_produccion`. Confirma el estado abriendo `https://localhost/api/salud` desde el host.

## Revertir

Identifica la última versión sana en `.version_produccion.anterior` o en GitHub Releases. Conserva el respaldo previo y el de la versión activa.

```bash
bash scripts/revertir.sh v0.4.0
```

Si una migración dejó el esquema incompatible con la versión anterior, aísla el tráfico y detén los procesos que escriben en las tres bases. Valida el respaldo y prueba la recuperación en un stack de recuperación antes del cambio. Para restaurar con el Compose persistente, exporta `VERSION` y `REGISTRO` del stack y ejecuta `bash scripts/restaurar.sh respaldos/<fecha> docker-compose.prod.yml`. Vuelve a levantar los servicios y confirma salud, saldos, partidas e integridad de la bitácora antes de reabrir el tráfico.
