# Preserve the exact deployed portal; replace only its ticket-page script.
FROM ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:51defc4f37d11ed5e8e01513659e3e8fa008f9fff2ec7045ce426ce0babdfbf0
LABEL org.opencontainers.image.source="https://github.com/bcsnpc/data-investigation-agent"
COPY --chown=10001:10001 apps/demo-kit/v4.js /app/apps/demo-kit/v4.js
COPY --chown=10001:10001 scripts/investigator/demo_projection.py scripts/investigator/ticket_target_confirmation.py /app/scripts/investigator/
COPY --chown=10001:10001 infra/servicenow/web-overlay/patch_report_ui.py /tmp/patch_report_ui.py
RUN python /tmp/patch_report_ui.py
