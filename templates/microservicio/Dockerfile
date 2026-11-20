# syntax=docker/dockerfile:1.7
# Imagen multi-stage: la etapa de construcción instala dependencias en un venv;
# la de ejecución copia solo el venv y el código, y corre con un usuario sin privilegios.
ARG PYTHON_VERSION=3.12

FROM python:${PYTHON_VERSION}-slim AS construccion
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /construccion
COPY pyproject.toml .
RUN python -m venv /opt/venv \
 && python -c "import tomllib; print('\n'.join(tomllib.load(open('pyproject.toml','rb'))['project']['dependencies']))" > requisitos.txt \
 && /opt/venv/bin/pip install -r requisitos.txt

FROM python:${PYTHON_VERSION}-slim AS ejecucion
ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PUERTO=__PUERTO__
RUN groupadd --system app && useradd --system --gid app --home-dir /srv --no-create-home app
WORKDIR /srv
COPY --from=construccion /opt/venv /opt/venv
COPY --chown=app:app --chmod=755 docker-entrypoint.sh ./
# <bd>
COPY --chown=app:app alembic.ini ./
COPY --chown=app:app migrations ./migrations
# </bd>
COPY --chown=app:app app ./app
USER app
EXPOSE __PUERTO__
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ['PUERTO'] + '/salud', timeout=2)" || exit 1
ENTRYPOINT ["./docker-entrypoint.sh"]
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PUERTO} --proxy-headers --forwarded-allow-ips='*' --no-access-log"]
