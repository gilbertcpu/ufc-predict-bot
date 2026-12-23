#!/usr/bin/env bash
# Cek kesehatan layanan di Mac. Keluar dengan kode 1 kalau ada masalah.
set -uo pipefail

API_CONTAINER="${API_CONTAINER:-ufc-api}"
BOT_CONTAINER="${BOT_CONTAINER:-ufcbot-production}"
problems=0

echo "== Docker"
if ! docker info >/dev/null; then
  echo "::error::Docker tidak berjalan. Buka Docker Desktop."
  exit 1
fi

echo "== API model"
health=$(docker inspect -f '{{.State.Health.Status}}' "$API_CONTAINER" || echo "tidak-ada")
echo "$API_CONTAINER: $health"
if [ "$health" != "healthy" ]; then
  echo "::error::$API_CONTAINER tidak sehat ($health)"
  problems=$((problems + 1))
fi

echo "== Bot"
state=$(docker inspect -f '{{.State.Status}} restart={{.RestartCount}}' "$BOT_CONTAINER" || echo "tidak-ada")
echo "$BOT_CONTAINER: $state"
case "$state" in
  running*) ;;
  *) echo "::error::$BOT_CONTAINER tidak berjalan ($state)"; problems=$((problems + 1)) ;;
esac

echo "== Prediksi contoh dari dalam container bot"
if ! docker exec "$BOT_CONTAINER" python -c "
import os, httpx
r = httpx.post(os.environ['PREDICTOR_URL'] + '/predict', timeout=10,
               json={'fighter_a': 'Islam Makhachev', 'fighter_b': 'Arman Tsarukyan'})
r.raise_for_status()
print('Hasil:', r.json()['winner'], round(r.json()['winner_probability'], 3))
"; then
  echo "::error::Prediksi contoh gagal"
  problems=$((problems + 1))
fi

if [ "$problems" -gt 0 ]; then
  echo "Ada $problems masalah."
  exit 1
fi
echo "Semua layanan sehat."