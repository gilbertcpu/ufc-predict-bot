from ufcbot.predictor import Prediction

START_MESSAGE = (
    "Halo! Saya bot prediksi pertarungan UFC.\n"
    "Ketik /help untuk melihat cara pakai."
)

HELP_MESSAGE = (
    "Perintah yang tersedia:\n"
    "/start - Mulai bot\n"
    "/help - Tampilkan bantuan\n"
    "/predict Petarung A vs Petarung B - Prediksi hasil pertarungan\n\n"
    "Contoh: /predict Jon Jones vs Stipe Miocic"
)

PREDICT_EXAMPLE = "Contoh: /predict Jon Jones vs Stipe Miocic"


def format_prediction(prediction: Prediction) -> str:
    return (
        f"Prediksi: {prediction.winner} menang atas {prediction.loser}\n"
        f"Metode: {prediction.method}\n"
        f"Keyakinan: {prediction.confidence:.0%}"
    )


def format_error(reason: str) -> str:
    return f"{reason}\n{PREDICT_EXAMPLE}"