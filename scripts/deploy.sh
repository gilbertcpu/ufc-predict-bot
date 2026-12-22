#!/usr/bin/env bash
# Deploy satu container bot. Dipakai oleh job staging dan production di deploy.yml.
#
# Variabel wajib: IMAGE, CONTAINER, TELEGRAM_BOT_TOKEN
# Variabel opsional: API_CONTAINER (default ufc-api), NETWORK (default ufcnet)
set -euo pipefail

: "${IMAGE:?IMAGE belum diatur}"
: "${CONTAINER:?CONTAINER belum diatur}"
: "${TELEGRAM_BOT_TOKEN:?TELEGRAM_BOT_TOKEN belum diatur}"
API_CONTAINER="${API_CONTAINER:-ufc-api}"
NETWORK="${NETWORK:-ufcnet}"

echo "== 1. Cek API model ($API_CONTAINER) sehat sebelum deploy"
# Status diambil dari HEALTHCHECK di Dockerfile API. Tunggu maksimal 60 detik
# kalau container API baru saja dinyalakan (status masih "starting").
health="tidak-ada"
for _ in $(seq 1 12); do
  health=$(docker inspect -f '{{.State.Health.Status}}' "$API_CONTAINER" 2>/dev/null || echo "tidak-ada")
  [ "$health" = "healthy" ] && break
  sleep 5
done
echo "Status $API_CONTAINER: $health"
if [ "$health" != "healthy" ]; then
  echo "::error::API model tidak sehat ($health). Deploy dibatalkan, bot lama tetap berjalan."
  exit 1
fi

echo "== 2. Jalankan container baru"
docker pull "$IMAGE"
docker network create "$NETWORK" 2>/dev/null || true
docker rm -f "$CONTAINER" 2>/dev/null || true
# --log-opt: log dipotong per 10 MB dan disimpan maksimal 3 file, supaya disk tidak penuh
docker run -d --name "$CONTAINER" --restart unless-stopped \
  --network "$NETWORK" -e PREDICTOR_URL="http://$API_CONTAINER:8000" \
  -e TELEGRAM_BOT_TOKEN \
  --log-opt max-size=10m --log-opt max-file=3 \
  "$IMAGE"

echo "== 3. Health check bot"
sleep 20
state=$(docker inspect -f '{{.State.Running}} {{.RestartCount}}' "$CONTAINER")
echo "Running dan RestartCount: $state"
docker logs --tail 20 "$CONTAINER"
if [ "$state" != "true 0" ]; then
  echo "::error::Container $CONTAINER tidak berjalan stabil."
  exit 1
fi

echo "== 4. Cek bot bisa menghubungi API dari dalam container"
docker exec "$CONTAINER" python -c \
  "import os, httpx; httpx.get(os.environ['PREDICTOR_URL'] + '/health', timeout=5).raise_for_status()"
echo "Deploy $CONTAINER berhasil: $IMAGE"
