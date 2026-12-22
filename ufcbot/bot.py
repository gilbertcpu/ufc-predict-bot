import logging
import os
import time

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from ufcbot.messages import (
    HELP_MESSAGE,
    START_MESSAGE,
    format_chat_id,
    format_error,
    format_prediction,
)
from ufcbot.parser import ParseError, parse_predict_args
from ufcbot.predictor import PredictorClient, PredictorError

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    # LOG_LEVEL=DEBUG bisa dipakai saat mencari bug, default INFO
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
# httpx mencatat URL request yang berisi token bot, jadi log-nya dikurangi
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(START_MESSAGE)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE)


async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(format_chat_id(update.effective_chat.id))


async def predict_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = " ".join(context.args)
    try:
        fighter_a, fighter_b, weight_class = parse_predict_args(text)
    except ParseError as error:
        await update.message.reply_text(format_error(str(error)))
        return

    logger.info("Prediksi diminta: %s vs %s (kelas: %s)", fighter_a, fighter_b, weight_class)
    client: PredictorClient = context.bot_data["predictor"]
    started = time.perf_counter()
    try:
        prediction = await client.predict(fighter_a, fighter_b, weight_class)
    except PredictorError as error:
        logger.warning("Prediksi gagal setelah %.0f ms: %s", elapsed_ms(started), error)
        await update.message.reply_text(str(error))
        return
    logger.info(
        "Prediksi selesai dalam %.0f ms: %s menang (%.0f%%, %s, %s)",
        elapsed_ms(started),
        prediction.winner,
        prediction.confidence * 100,
        prediction.method,
        prediction.weight_class,
    )
    await update.message.reply_text(format_prediction(prediction))


def elapsed_ms(started: float) -> float:
    return (time.perf_counter() - started) * 1000


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Error yang tidak tertangkap: catat di log, lalu tetap balas pengguna."""
    logger.error("Error saat memproses update", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "Maaf, terjadi kesalahan saat memproses perintahmu. Coba lagi nanti."
        )


def main() -> None:
    load_dotenv()
    # strip() membuang spasi atau enter yang tidak sengaja ikut tersalin
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN belum diatur. Salin .env.example menjadi .env lalu isi tokennya."
        )

    predictor_url = os.getenv("PREDICTOR_URL", "http://localhost:8000")

    app = Application.builder().token(token).build()
    app.bot_data["predictor"] = PredictorClient(predictor_url)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("predict", predict_command))
    app.add_handler(CommandHandler("id", id_command))
    app.add_error_handler(on_error)

    logger.info("Bot berjalan, API model: %s. Tekan Ctrl+C untuk berhenti.", predictor_url)
    app.run_polling()


if __name__ == "__main__":
    main()