FROM apache/superset:4.1.1

USER root

RUN pip install --no-cache-dir clickhouse-connect psycopg2-binary

COPY --chown=superset:superset superset_config.py /app/superset_config.py

ENV SUPERSET_CONFIG_PATH=/app/superset_config.py

USER superset