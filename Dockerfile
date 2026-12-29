FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

LABEL org.opencontainers.image.source="https://github.com/xiaoguo123456/qc-meteo" \
      org.opencontainers.image.description="Qingchuan Meteo zero-dependency stdio MCP proxy and CLI" \
      org.opencontainers.image.licenses="MIT"

WORKDIR /app

COPY qc_meteo /app/qc_meteo
COPY qc_meteo/cli.py /usr/local/bin/qc-meteo
COPY glama.json mcp.json server.json LICENSE README.md /app/

RUN chmod +x /usr/local/bin/qc-meteo \
    && useradd --create-home --shell /usr/sbin/nologin mcpuser

USER mcpuser

ENTRYPOINT ["python3", "-u", "-m", "qc_meteo.mcp_stdio"]
