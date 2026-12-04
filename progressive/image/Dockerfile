FROM sarseg-web:9984bc57
ARG RELEASE=v1
ARG FAULT=false
ENV SARSEG_VERSION=${RELEASE}
LABEL org.opencontainers.image.title="SARSEG progressive delivery lab"
LABEL edu.sarseg.release=${RELEASE}
COPY Caddyfile /etc/caddy/Caddyfile
COPY fault.caddy /etc/caddy/fault.caddy
RUN sed -i "s|__RELEASE__|${RELEASE}|g" /etc/caddy/Caddyfile \
 && if [ "$FAULT" = "true" ]; then sed -i 's|#FAULT_HANDLER|import /etc/caddy/fault.caddy|' /etc/caddy/Caddyfile; fi \
 && sed -i "s|</body>|<aside style='position:fixed;bottom:12px;right:16px;z-index:99999;background:#102a43;color:white;padding:10px 18px;border-radius:8px;font:600 14px sans-serif'>SARSEG - ${RELEASE} - laboratorio local</aside></body>|" /srv/index.html \
 && caddy validate --config /etc/caddy/Caddyfile
EXPOSE 8080
