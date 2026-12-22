import re

_VS_PATTERN = re.compile(r"\s+vs\.?\s+", flags=re.IGNORECASE)


class ParseError(ValueError):
    """Input /predict tidak sesuai format."""


def parse_matchup(text: str) -> tuple[str, str]:
    """Ubah 'Petarung A vs Petarung B' menjadi ('Petarung A', 'Petarung B')."""
    if not text or not text.strip():
        raise ParseError("Nama petarung belum diisi.")

    parts = _VS_PATTERN.split(text.strip())
    if len(parts) != 2:
        raise ParseError("Gunakan format: Petarung A vs Petarung B")

    fighter_a, fighter_b = (" ".join(part.split()) for part in parts)
    if fighter_a.lower() == fighter_b.lower():
        raise ParseError("Kedua petarung tidak boleh sama.")

    return fighter_a, fighter_b


def parse_predict_args(text: str) -> tuple[str, str, str | None]:
    """Ubah 'A vs B' atau 'A vs B @ Kelas' menjadi (A, B, kelas atau None)."""
    matchup, _, weight_class = (text or "").partition("@")
    fighter_a, fighter_b = parse_matchup(matchup)
    weight_class = " ".join(weight_class.split()) or None
    return fighter_a, fighter_b, weight_class
