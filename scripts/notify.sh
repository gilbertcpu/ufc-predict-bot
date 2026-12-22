#!/usr/bin/env bash
# Kirim notifikasi hasil deploy ke Telegram.
#
# Pemakaian: scripts/notify.sh <status> <environment>
# Variabel: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, IMAGE, dan variabel bawaan GitHub Actions.
# Kalau TELEGRAM_CHAT_ID kosong, notifikasi dilewati tanpa menggagalkan deploy.
set -uo pipefail

status="${1:?status (success/failure/cancelled)}"
env_name="${2:?nama environment}"

if [ -z "${TELEGRAM_CHAT_ID:-}" ]; then
  echo "::notice::TELEGRAM_CHAT_ID belum diatur, notifikasi dilewati."
  exit 0
fi

case "$status" in
  success) icon="✅"; label="berhasil" ;;
  failure) icon="❌"; label="GAGAL" ;;
  *) icon="⚠️"; label="$status" ;;
esac

tag="${IMAGE:-?}"
tag="${tag##*:}"
run_url="${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-}/actions/runs/${GITHUB_RUN_ID:-}"
text="$icon Deploy $env_name $label
Versi: ${GITHUB_REF_NAME:-?} ($tag)
Oleh: ${GITHUB_ACTOR:-?}
Log: $run_url"

# Token ada di URL, jadi jangan pakai curl -v. GitHub juga menyamarkan secret di log.
code=$(curl -sS -o /dev/null -w '%{http_code}' \
  "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
  --data-urlencode "text=${text}" \
  --data-urlencode "disable_web_page_preview=true")
if [ "$code" != "200" ]; then
  # Gagal kirim notifikasi tidak boleh menggagalkan deploy
  echo "::warning::Notifikasi Telegram gagal (HTTP $code). Sudahkah kamu /start bot ini?"
fi
