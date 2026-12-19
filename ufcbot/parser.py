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