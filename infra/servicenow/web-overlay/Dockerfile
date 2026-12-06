# Exact pre-trace live portal base: workflow47600796317, sourcec2aa5676.
# No engine, runner, or existing Teams staging image replacement.
FROM ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:d79d216537cc736081c78a4cd9ecd4bc2b8eadd28ca0b7eabcc935675fdf1787
LABEL org.opencontainers.image.source="https://github.com/bcsnpc/data-investigation-agent"
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_cloud_auth.py /app/scripts/investigator/demo_cloud_auth.py
COPY --chown=10001:10001 apps/servicenow-connector/service_identity.py /app/scripts/investigator/demo_service_identity.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_cloud_web.py /app/scripts/demo_cloud_web.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_report_routing.py /app/scripts/investigator/demo_report_routing.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/demo_admission_reporting.py /app/scripts/investigator/demo_admission_reporting.py
COPY --chown=10001:10001 infra/servicenow/web-overlay/patch_report_ui.py /tmp/patch_report_ui.py

COPY --chown=10001:10001 config/deployment/admission.json /app/config/deployment/admission.json
COPY --chown=10001:10001 scripts/investigator/admission_policy.py /app/scripts/investigator/admission_policy.py
COPY --chown=10001:10001 scripts/investigator/demo_runner.py /app/scripts/investigator/demo_runner.py
COPY --chown=10001:10001 scripts/investigator/demo_service.py /app/scripts/investigator/demo_service.py
COPY --chown=10001:10001 scripts/investigator/demo_cloud_budget.py /app/scripts/investigator/demo_cloud_budget.py
COPY --chown=10001:10001 scripts/investigator/demo_cloud_inputs.py /app/scripts/investigator/demo_cloud_inputs.py
COPY --chown=10001:10001 scripts/investigator/investigation_api.py /app/scripts/investigator/investigation_api.py
COPY --chown=10001:10001 scripts/demo_cloud_installation.py /app/scripts/demo_cloud_installation.py
COPY --chown=10001:10001 scripts/demo_native_installation.py /app/scripts/demo_native_installation.py
COPY --chown=10001:10001 scripts/investigator/adapters/demo_cloud_plan.py /app/scripts/investigator/adapters/demo_cloud_plan.py
COPY --chown=10001:10001 scripts/investigator/adapters/demo_cloud_captures.py /app/scripts/investigator/adapters/demo_cloud_captures.py
COPY --chown=10001:10001 apps/demo-kit/v4.js apps/demo-kit/demo.js apps/demo-kit/estate-routing.js /app/apps/demo-kit/
RUN python /tmp/patch_report_ui.py

COPY --chown=10001:10001 scripts/investigator/demo_teams_identity.py scripts/investigator/demo_cloud_history.py /app/scripts/investigator/

COPY --chown=10001:10001 scripts/investigator/adapters/estate_config_schema.py /app/scripts/investigator/adapters/estate_config_schema.py

COPY --chown=10001:10001 scripts/investigator/demo_inspector.py /app/scripts/investigator/demo_inspector.py
COPY --chown=10001:10001 apps/demo-kit/behind-scenes.html apps/demo-kit/inspector.js apps/demo-kit/inspector.css apps/demo-kit/inspector-code.json /app/apps/demo-kit/

COPY --chown=10001:10001 scripts/investigator/run_trace.py scripts/investigator/trace_error_gates.json /app/scripts/investigator/
COPY --chown=10001:10001 apps/demo-kit/run-trace-code-history.json apps/demo-kit/run-trace.html apps/demo-kit/run-trace.js apps/demo-kit/run-trace.css /app/apps/demo-kit/
