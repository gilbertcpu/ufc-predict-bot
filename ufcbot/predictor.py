from dataclasses import dataclass


@dataclass(frozen=True)
class Prediction:
    winner: str
    loser: str
    method: str
    confidence: float


def predict(fighter_a: str, fighter_b: str) -> Prediction:
    """Prediksi dummy. Akan diganti dengan model UFC predictor di Fase 5."""
    return Prediction(
        winner=fighter_a,
        loser=fighter_b,
        method="Decision",
        confidence=1.5,
    )