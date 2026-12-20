from ufcbot.predictor import Prediction, predict


def test_mengembalikan_prediction():
    result = predict("Jon Jones", "Stipe Miocic")
    assert isinstance(result, Prediction)


def test_pemenang_salah_satu_petarung():
    result = predict("Jon Jones", "Stipe Miocic")
    assert {result.winner, result.loser} == {"Jon Jones", "Stipe Miocic"}


def test_keyakinan_antara_0_dan_1():
    result = predict("Jon Jones", "Stipe Miocic")
    assert 0 <= result.confidence <= 1