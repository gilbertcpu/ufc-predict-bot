"""Klien HTTP untuk API model UFC predictor (repo ufc-mlops-predictor)."""

from dataclasses import dataclass

import httpx

MAX_ERROR_LENGTH = 500


class PredictorError(Exception):
    """Gagal mendapatkan prediksi. Pesannya aman ditampilkan ke pengguna."""


@dataclass(frozen=True)
class Prediction:
    winner: str
    loser: str
    method: str
    confidence: float
    method_confidence: float
    weight_class: str
    warnings: tuple[str, ...] = ()


def from_api(data: dict) -> Prediction:
    """Ubah respons JSON /predict menjadi Prediction."""
    winner = data["winner"]
    loser = data["fighter_b"] if winner == data["fighter_a"] else data["fighter_a"]
    return Prediction(
        winner=winner,
        loser=loser,
        method=data["method"],
        confidence=data["winner_probability"],
        method_confidence=data["method_probability"],
        weight_class=data["weight_class"],
        warnings=tuple(data.get("warnings", [])),
    )


class PredictorClient:
    def __init__(self, base_url: str, timeout: float = 10.0, transport=None):
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout, transport=transport)

    async def predict(
        self, fighter_a: str, fighter_b: str, weight_class: str | None = None
    ) -> Prediction:
        payload = {"fighter_a": fighter_a, "fighter_b": fighter_b}
        if weight_class:
            payload["weight_class"] = weight_class
        try:
            response = await self._client.post("/predict", json=payload)
        except httpx.HTTPError as error:
            raise PredictorError("Layanan prediksi sedang tidak tersedia. Coba lagi nanti.") from error

        if response.status_code == 422:
            raise PredictorError(_detail(response))
        if response.status_code != 200:
            raise PredictorError("Layanan prediksi sedang bermasalah. Coba lagi nanti.")
        return from_api(response.json())

    async def close(self) -> None:
        await self._client.aclose()


def _detail(response: httpx.Response) -> str:
    """Pesan error dari API: string dari model, atau daftar error validasi FastAPI."""
    detail = response.json().get("detail", "Input tidak valid.")
    if not isinstance(detail, str):
        return "Input tidak valid."
    if len(detail) > MAX_ERROR_LENGTH:
        return detail[:MAX_ERROR_LENGTH] + "..."
    return detail
