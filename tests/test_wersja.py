import pytest

from src.wersja import normalizuj_wersje, pobierz_wersje


def test_pobierz_wersje():
    assert pobierz_wersje() == "1.0.0"


def test_normalizuj_wersje_poprawna():
    assert normalizuj_wersje("  1.0.1  ") == "1.0.1"


def test_normalizuj_wersje_pusta():
    with pytest.raises(ValueError):
        normalizuj_wersje("   ")