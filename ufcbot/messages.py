from ufcbot.predictor import Prediction

START_MESSAGE = (
    "Halo! Saya bot prediksi pertarungan UFC.\n"
    "Ketik /help untuk melihat cara pakai."
)

HELP_MESSAGE = (
    "Perintah yang tersedia:\n"
    "/start - Mulai bot\n"
    "/help - Tampilkan bantuan\n"
    "/predict Petarung A vs Petarung B - Prediksi hasil pertarungan\n"
    "/id - Tampilkan chat ID kamu\n\n"
    "Kelas berat boleh ditambahkan setelah @. Tanpa @, dipakai kelas terakhir petarung A.\n\n"
    "Contoh:\n"
    "/predict Islam Makhachev vs Arman Tsarukyan\n"
    "/predict Jon Jones vs Stipe Miocic @ Heavyweight"
)

PREDICT_EXAMPLE = "Contoh: /predict Islam Makhachev vs Arman Tsarukyan"


def format_prediction(prediction: Prediction) -> str:
    lines = [
        f"Prediksi: {prediction.winner} menang atas {prediction.loser}",
        f"Keyakinan: {prediction.confidence:.0%}",
        f"Metode: {prediction.method} ({prediction.method_confidence:.0%})",
        f"Kelas: {prediction.weight_class}",
    ]
    if prediction.warnings:
        lines.append("")
        lines.append("Catatan:")
        lines.extend(f"- {warning}" for warning in prediction.warnings)
    return "\n".join(lines)


def format_error(reason: str) -> str:
    return f"{reason}\n{PREDICT_EXAMPLE}"


def format_chat_id(chat_id: int) -> str:
    return (
        f"Chat ID kamu: {chat_id}\n"
        "Simpan angka ini sebagai secret TELEGRAM_CHAT_ID di GitHub "
        "untuk menerima notifikasi deploy."
    )
