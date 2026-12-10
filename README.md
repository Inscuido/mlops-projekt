99488

## Porównanie rozmiarów obrazów Docker (Lab 6 – Ćwiczenie samodzielne 1)

| Wariant obrazu | Tag | Rozmiar (`SIZE`) | Uwagi |
| :--- | :--- | :--- | :--- |
| Jednoetapowy | `projekt-api:0.1` | *[wpisz rozmiar z `docker images`]* | Zawiera m.in. pamięć podręczną i metadane z etapu instalacji zależności |
| Wieloetapowy (multi-stage) | `projekt-api:0.2` | *[wpisz rozmiar z `docker images`]* | Zawiera wyłącznie przeniesione pakiety, konfigurację i kod aplikacji |

**Źródło różnicy:** W budowie wieloetapowej zależności instalowane są w etapie pośrednim (`builder`), a do finalnego obrazu kopiowane są jedynie gotowe pakiety z katalogu `/install` wraz z kodem i konfiguracją. Cache `pip` oraz artefakty pośrednie z etapu budowania zostają odrzucone, co zmniejsza rozmiar obrazu oraz ogranicza powierzchnię ataku..