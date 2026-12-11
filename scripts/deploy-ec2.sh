#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose pull
docker compose up --build -d --remove-orphans

for attempt in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:5000/health >/dev/null; then
    echo "Deployment healthy"
    exit 0
  fi
  sleep 2
done

docker compose ps
docker compose logs --tail=100
exit 1
