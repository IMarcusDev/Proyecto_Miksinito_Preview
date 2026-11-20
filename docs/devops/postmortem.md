# Plantilla de postmortem (cultura sin culpas)

> Copia esta plantilla en `docs/devops/postmortems/AAAA-MM-DD-<titulo>.md`. Describe hechos y
> sistemas, no personas. El objetivo es que el mismo fallo no vuelva a ocurrir.

## Resumen

- **Fecha y hora (America/Guayaquil):**
- **Duración:**
- **Detectado por:** pipeline / prueba / monitoreo / usuario
- **Impacto:** qué dejó de funcionar y para quién.
- **Severidad:** alta / media / baja

## Línea de tiempo

| Hora | Evento |
|---|---|
| | |

## Análisis de causa raíz

¿Qué pasó? ¿Por qué pasó? (5 porqués). ¿Por qué no lo detectó antes una prueba o un control?

## Acción correctiva

| Acción | Tipo (automatizada / corregida / documentada) | Responsable | Estado |
|---|---|---|---|
| | | | |

Prioriza acciones automatizadas: una prueba que reproduce el fallo, un check en el pipeline o
una alerta en Grafana.

## Lección compartida

Una o dos frases que el equipo deba recordar.

---

# Registro de fallos relevantes del pipeline

| Fecha | Workflow / job | Causa | Tiempo de recuperación | Postmortem |
|---|---|---|---|---|
| 2026-11-20 | local (I0) | `pg_restore --no-owner` dejaba las tablas a nombre del superusuario; las migraciones posteriores habrían fallado. Detectado al verificar el respaldo. | 10 min | No requerido (corregido en `d01515c`) |
