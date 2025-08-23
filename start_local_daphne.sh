#!/usr/bin/env bash
set -euo pipefail

echo "[wplacid] Local Daphne starter"

# Load project .env.local if present
if [ -f .env.local ]; then
  echo "Loading .env.local"
  set -a
  # shellcheck disable=SC1091
  source .env.local
  set +a
fi

# Default to debug on if not set
export DJANGO_DEBUG=${DJANGO_DEBUG:-1}
echo "DJANGO_DEBUG=$DJANGO_DEBUG"

mkdir -p logs

# Check Redis availability; if not available, try docker fallback
TRY_DOCKER=0
if command -v redis-cli >/dev/null 2>&1; then
  if redis-cli ping >/dev/null 2>&1; then
    echo "Redis is responding locally"
  else
    echo "redis-cli present but no response from Redis"
    TRY_DOCKER=1
  fi
else
  TRY_DOCKER=1
fi

if [ "$TRY_DOCKER" -eq 1 ]; then
  if command -v docker >/dev/null 2>&1; then
    # Start a docker redis instance if not already running
    if [ -z "$(docker ps --filter name=redis-local --format '{{.Names}}')" ]; then
      echo "Starting Redis in Docker (redis-local)..."
      docker run -d --name redis-local -p 6379:6379 redis:7
      echo "Redis docker started"
    else
      echo "Redis docker container 'redis-local' is already running"
    fi
  else
    echo "Redis not reachable and Docker not available. Please start Redis and re-run the script."
    exit 1
  fi
fi

echo "Running migrations..."
python3 manage.py migrate

echo "Starting pixel_recharge in background (logs/pixel_recharge.log)..."
nohup python3 manage.py pixel_recharge > logs/pixel_recharge.log 2>&1 &

echo "Starting Daphne (ASGI)..."
echo "Access the app at: http://127.0.0.1:8000"
exec daphne -b 0.0.0.0 -p 8000 core.asgi:application
