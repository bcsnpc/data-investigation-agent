FROM node:22-bookworm-slim AS renderer
FROM python:3.13-slim-bookworm
LABEL org.opencontainers.image.source="https://github.com/bcsnpc/data-investigation-agent"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONUTF8=1
WORKDIR /app
COPY --from=renderer /usr/local/bin/node /usr/local/bin/node
COPY infra/servicenow/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd --uid 10001 --create-home dia
COPY apps/servicenow-connector/ /app/apps/servicenow-connector/
COPY apps/demo-kit/v4.js /app/apps/demo-kit/v4.js
COPY scripts/investigator/admission_policy.py /app/scripts/investigator/admission_policy.py
COPY config/deployment/admission.json /app/config/deployment/admission.json
ENV PYTHONPATH=/app/scripts
USER 10001:10001
EXPOSE 8080
WORKDIR /app/apps/servicenow-connector
ENTRYPOINT ["uvicorn", "runtime:cloud_app", "--factory", "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
