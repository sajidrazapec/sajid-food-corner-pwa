# Production image: build static site, serve with hardened nginx.   docker build -t restaurant-site .
FROM node:26-alpine AS build
WORKDIR /app
COPY package.json ./
COPY scripts ./scripts
COPY src ./src
COPY config ./config
ARG BUILD_VERSION=docker
ENV BUILD_VERSION=$BUILD_VERSION
RUN node scripts/build.mjs && node scripts/check.mjs

FROM nginx:1.27-alpine
RUN rm -rf /usr/share/nginx/html/*
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1/version.json >/dev/null || exit 1
