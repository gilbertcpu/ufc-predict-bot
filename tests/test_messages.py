from ufcbot.messages import format_error, format_prediction
from ufcbot.predictor import Prediction


def test_format_prediction():
    prediction = Prediction(winner="A", loser="B", method="KO/TKO", confidence=0.72)
    text = format_prediction(prediction)
    assert "A menang atas B" in text
    assert "KO/TKO" in text
    assert "72%" in text


def test_format_error_berisi_contoh():
    text = format_error("Nama petarung belum diisi.")
    assert "Nama petarung belum diisi." in text
    assert "/predict" in text