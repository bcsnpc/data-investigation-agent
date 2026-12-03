FROM node:24-bookworm-slim AS node
FROM python:3.13-slim-bookworm
COPY --from=node /usr/local/bin/node /usr/local/bin/node
WORKDIR /app
COPY apps/teams-bot/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 10001 --create-home dia
COPY apps/teams-bot/main.py apps/teams-bot/service.py apps/teams-bot/api.py apps/teams-bot/cards.cjs apps/teams-bot/ux.py apps/teams-bot/saved-questions.json /app/apps/teams-bot/
COPY apps/demo-kit/v4.js /app/apps/demo-kit/v4.js
USER 10001
EXPOSE 3978
CMD ["python", "apps/teams-bot/main.py"]
