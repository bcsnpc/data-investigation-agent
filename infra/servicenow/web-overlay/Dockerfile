# Exact live portal base: workflow47179346487, source06e5a8b6.
# No engine, runner, or existing Teams staging image replacement.
FROM ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:20f249563d681d07ac9a27778bee97b16c95776218e94dac6ff60acd928e97c8
LABEL org.opencontainers.image.source="https://github.com/bcsnpc/data-investigation-agent"
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_cloud_auth.py /app/scripts/investigator/demo_cloud_auth.py
COPY --chown=10001:10001 apps/servicenow-connector/service_identity.py /app/scripts/investigator/demo_service_identity.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_cloud_web.py /app/scripts/demo_cloud_web.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_report_routing.py /app/scripts/investigator/demo_report_routing.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_admission_reporting.py /app/scripts/investigator/demo_admission_reporting.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/patch_report_ui.py /tmp/patch_report_ui.py
RUN python /tmp/patch_report_ui.py
