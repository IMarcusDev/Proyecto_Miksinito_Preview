# syntax=docker/dockerfile:1.7
# Construcción de los estáticos con Node y entrega con nginx sin privilegios (puerto 8080).
FROM node:22-alpine AS construccion
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN npm run build-only

FROM nginx/nginx-unprivileged:1.30-alpine3.24 AS ejecucion
COPY --chown=nginx:nginx nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=construccion --chown=nginx:nginx /app/dist /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/salud.txt || exit 1
