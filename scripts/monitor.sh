#!/usr/bin/env bash
# Cek kesehatan semua layanan di Mac. Keluar dengan kode 1 kalau ada yang bermasalah.
set -uo pipefail

API_CONTAINER="${API_CONTAINER:-ufc-api}"
BOTS="${BOTS:-ufcbot-staging ufcbot-production}"
problems=0

health=$(docker inspect -f '{{.State.Health.Status}}' "$API_CONTAINER" 2>/dev/null || echo "tidak-ada")
echo "$API_CONTAINER: $health"
if [ "$health" != "healthy" ]; then
  echo "::error::API model $API_CONTAINER tidak sehat ($health)"
  problems=$((problems + 1))
fi

for bot in $BOTS; do
  state=$(docker inspect -f '{{.State.Status}} restart={{.RestartCount}}' "$bot" 2>/dev/null || echo "tidak-ada")
  echo "$bot: $state"
  case "$state" in
    running*) ;;
    *)
      echo "::error::Bot $bot tidak berjalan ($state)"
      problems=$((problems + 1))
      ;;
  esac
done

# Uji prediksi sungguhan dari dalam container bot production, lewat network ufcnet
if docker exec ufcbot-production python -c "
import os, httpx
r = httpx.post(os.environ['PREDICTOR_URL'] + '/predict', timeout=10,
               json={'fighter_a': 'Islam Makhachev', 'fighter_b': 'Arman Tsarukyan'})
r.raise_for_status()
print('Contoh prediksi:', r.json()['winner'], round(r.json()['winner_probability'], 3))
"; then
  :
else
  echo "::error::Prediksi contoh gagal"
  problems=$((problems + 1))
fi

if [ "$problems" -gt 0 ]; then
  echo "Ada $problems masalah."
  exit 1
fi
echo "Semua layanan sehat."
