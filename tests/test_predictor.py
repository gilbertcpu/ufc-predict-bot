import asyncio

import httpx
import pytest

from ufcbot.predictor import (
    MAX_ERROR_LENGTH,
    Prediction,
    PredictorClient,
    PredictorError,
    from_api,
)

RESPON_API = {
    "fighter_a": "Islam Makhachev",
    "fighter_b": "Arman Tsarukyan",
    "weight_class": "Lightweight",
    "winner": "Islam Makhachev",
    "winner_probability": 0.63,
    "method": "Decision",
    "method_probability": 0.48,
    "warnings": [],
}


def buat_client(handler):
    return PredictorClient("http://api", transport=httpx.MockTransport(handler))


def test_from_api_menentukan_pemenang_dan_yang_kalah():
    result = from_api(RESPON_API)
    assert isinstance(result, Prediction)
    assert result.winner == "Islam Makhachev"
    assert result.loser == "Arman Tsarukyan"
    assert result.method == "Decision"


def test_from_api_jika_petarung_b_menang():
    result = from_api({**RESPON_API, "winner": "Arman Tsarukyan"})
    assert result.loser == "Islam Makhachev"


def test_keyakinan_antara_0_dan_1():
    result = from_api(RESPON_API)
    assert 0 <= result.confidence <= 1
    assert 0 <= result.method_confidence <= 1


def test_mengirim_kelas_hanya_jika_diisi():
    payloads = []

    def handler(request):
        payloads.append(request.read())
        return httpx.Response(200, json=RESPON_API)

    client = buat_client(handler)
    asyncio.run(client.predict("Islam Makhachev", "Arman Tsarukyan"))
    asyncio.run(client.predict("Islam Makhachev", "Arman Tsarukyan", "Lightweight"))
    assert b"weight_class" not in payloads[0]
    assert b'"weight_class":"Lightweight"' in payloads[1].replace(b" ", b"")


def test_nama_tidak_ditemukan_diteruskan_ke_pengguna():
    def handler(request):
        return httpx.Response(422, json={"detail": "'Jon Jnes' tidak ditemukan. Mirip: []"})

    with pytest.raises(PredictorError, match="tidak ditemukan"):
        asyncio.run(buat_client(handler).predict("Jon Jnes", "Stipe Miocic"))


def test_api_mati_memberi_pesan_yang_jelas():
    def handler(request):
        raise httpx.ConnectError("connection refused")

    with pytest.raises(PredictorError, match="tidak tersedia"):
        asyncio.run(buat_client(handler).predict("A", "B"))


def test_api_error_500():
    def handler(request):
        return httpx.Response(500, text="Internal Server Error")

    with pytest.raises(PredictorError, match="bermasalah"):
        asyncio.run(buat_client(handler).predict("A", "B"))


def test_pesan_error_yang_terlalu_panjang_dipotong():
    def handler(request):
        return httpx.Response(422, json={"detail": "Kelas tidak dikenal. " + "x" * 5000})

    with pytest.raises(PredictorError) as error:
        asyncio.run(buat_client(handler).predict("A", "B", "Super Hulk"))
    assert len(str(error.value)) <= MAX_ERROR_LENGTH + 3
    assert str(error.value).startswith("Kelas tidak dikenal.")
