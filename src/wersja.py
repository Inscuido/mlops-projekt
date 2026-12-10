"""Informacja o wersji uslugi predykcyjnej."""

WERSJA_API = "1.0.0"


def pobierz_wersje() -> str:
    """Zwraca numer wersji uslugi."""
    return WERSJA_API


def normalizuj_wersje(wersja: str) -> str:
    """Zwraca przyciety numer wersji lub rzuca ValueError dla pustej wartosci."""
    oczyszczona = wersja.strip()
    if not oczyszczona:
        raise ValueError("Numer wersji nie moze byc pusty")
    return oczyszczona