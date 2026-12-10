FROM nginx:1.27-alpine

RUN rm -f /etc/nginx/conf.d/default.conf
COPY microservices/gateway/nginx.conf /etc/nginx/conf.d/ecoraee.conf
COPY frontend/vanilla /usr/share/nginx/html/app

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1:8080/health || exit 1
