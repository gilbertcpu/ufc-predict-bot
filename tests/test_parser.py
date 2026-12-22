import pytest

from ufcbot.parser import ParseError, parse_matchup, parse_predict_args


def test_format_normal():
    assert parse_matchup("Jon Jones vs Stipe Miocic") == ("Jon Jones", "Stipe Miocic")


def test_vs_huruf_besar_dan_titik():
    assert parse_matchup("Jon Jones VS. Stipe Miocic") == ("Jon Jones", "Stipe Miocic")


def test_spasi_berlebih_dirapikan():
    assert parse_matchup("  Jon   Jones   vs   Stipe Miocic ") == ("Jon Jones", "Stipe Miocic")


@pytest.mark.parametrize("text", ["", "   "])
def test_input_kosong(text):
    with pytest.raises(ParseError):
        parse_matchup(text)


@pytest.mark.parametrize("text", ["Jon Jones", "Jon Jones vs", "vs Stipe Miocic", "A vs B vs C"])
def test_format_salah(text):
    with pytest.raises(ParseError):
        parse_matchup(text)


def test_petarung_sama():
    with pytest.raises(ParseError):
        parse_matchup("Jon Jones vs jon jones")

def test_tanpa_kelas():
    assert parse_predict_args("Jon Jones vs Stipe Miocic") == ("Jon Jones", "Stipe Miocic", None)


def test_dengan_kelas():
    assert parse_predict_args("Jon Jones vs Stipe Miocic @  Heavyweight ") == (
        "Jon Jones",
        "Stipe Miocic",
        "Heavyweight",
    )


def test_kelas_kosong_dianggap_tidak_diisi():
    assert parse_predict_args("Jon Jones vs Stipe Miocic @") == ("Jon Jones", "Stipe Miocic", None)


def test_kelas_tanpa_petarung():
    with pytest.raises(ParseError):
        parse_predict_args("@ Heavyweight")
