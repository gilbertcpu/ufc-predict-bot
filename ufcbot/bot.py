import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from ufcbot.messages import HELP_MESSAGE, START_MESSAGE, format_error, format_prediction
from ufcbot.parser import ParseError, parse_matchup
from ufcbot.predictor import predict

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
# httpx mencatat URL request yang berisi token bot, jadi log-nya dikurangi
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(START_MESSAGE)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE)


async def predict_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = " ".join(context.args)
    try:
        fighter_a, fighter_b = parse_matchup(text)
    except ParseError as error:
        await update.message.reply_text(format_error(str(error)))
        return

    logger.info("Prediksi diminta: %s vs %s", fighter_a, fighter_b)
    prediction = predict(fighter_a, fighter_b)
    await update.message.reply_text(format_prediction(prediction))


def main() -> None:
    load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN belum diatur. Salin .env.example menjadi .env lalu isi tokennya."
        )

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("predict", predict_command))

    logger.info("Bot berjalan. Tekan Ctrl+C untuk berhenti.")
    app.run_polling()


if __name__ == "__main__":
    main()