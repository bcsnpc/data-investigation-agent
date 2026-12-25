# Preserve the deployed portal and update the ticket scope/budget presentation.
FROM ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:51defc4f37d11ed5e8e01513659e3e8fa008f9fff2ec7045ce426ce0babdfbf0
LABEL org.opencontainers.image.source="https://github.com/bcsnpc/data-investigation-agent"
COPY --chown=10001:10001 apps/demo-kit/v4.js /app/apps/demo-kit/v4.js
COPY --chown=10001:10001 apps/demo-kit/demo.css /app/apps/demo-kit/demo.css
COPY --chown=10001:10001 scripts/demo_cloud_installation.py /app/scripts/demo_cloud_installation.py
COPY --chown=10001:10001 scripts/investigator/demo_service.py scripts/investigator/demo_cloud_runs.py /app/scripts/investigator/
COPY --chown=10001:10001 scripts/investigator/demo_cloud_service.py scripts/investigator/demo_cloud_stop.py scripts/investigator/demo_admission_reporting.py /app/scripts/investigator/
COPY --chown=10001:10001 scripts/demo_native_installation.py /app/scripts/
COPY --chown=10001:10001 scripts/investigator/ticket_continuation.py scripts/investigator/demo_cloud_inputs.py /app/scripts/investigator/
COPY --chown=10001:10001 scripts/investigator/adapters/demo_cloud_plan.py /app/scripts/investigator/adapters/
COPY --chown=10001:10001 scripts/investigator/adapters/demo_cloud_transport.py /app/scripts/investigator/adapters/
COPY --chown=10001:10001 scripts/investigator/demo_projection.py scripts/investigator/ticket_target_confirmation.py scripts/investigator/admission_policy.py scripts/investigator/build_phase_policy.json /app/scripts/investigator/
COPY --chown=10001:10001 config/deployment/admission.json /app/config/deployment/admission.json
COPY --chown=10001:10001 infra/servicenow/web-overlay/patch_report_ui.py /tmp/patch_report_ui.py
RUN python /tmp/patch_report_ui.py
