FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONUTF8=1 PYTHONPATH=/app/scripts
WORKDIR /app
COPY infra/demo-web/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd --uid 10001 --create-home web && mkdir -p /work/demo-web && chown -R web:web /work
COPY --chown=web:web scripts /app/scripts
COPY --chown=web:web apps/demo-kit /app/apps/demo-kit
COPY --chown=web:web infra/demo-web /app/infra/demo-web
COPY config/deployment /app/config/deployment
COPY web-files.json /app/web-files.json
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["python","/app/scripts/demo_cloud_web.py"]
