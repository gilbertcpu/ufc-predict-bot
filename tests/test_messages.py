from ufcbot.messages import HELP_MESSAGE, format_chat_id, format_error, format_prediction
from ufcbot.predictor import Prediction


def buat_prediction(warnings=()):
    return Prediction(
        winner="A",
        loser="B",
        method="KO/TKO",
        confidence=0.72,
        method_confidence=0.41,
        weight_class="Lightweight",
        warnings=warnings,
    )


def test_format_prediction():
    text = format_prediction(buat_prediction())
    assert "A menang atas B" in text
    assert "72%" in text
    assert "KO/TKO (41%)" in text
    assert "Lightweight" in text
    assert "Catatan" not in text


def test_format_prediction_dengan_catatan():
    text = format_prediction(buat_prediction(warnings=("A: debutan UFC, profil kosong",)))
    assert "Catatan:" in text
    assert "- A: debutan UFC, profil kosong" in text


def test_format_error_berisi_contoh():
    text = format_error("Nama petarung belum diisi.")
    assert "Nama petarung belum diisi." in text
    assert "/predict" in text


def test_format_chat_id():
    text = format_chat_id(123456789)
    assert "123456789" in text
    assert "TELEGRAM_CHAT_ID" in text


def test_help_menyebut_perintah_id():
    assert "/id" in HELP_MESSAGE
