import os
from contextlib import asynccontextmanager
from pathlib import Path
import skops.io as sio

import mlflow.sklearn
import numpy as np
import yaml
from fastapi import FastAPI
from mlflow.tracking import MlflowClient
from pydantic import BaseModel, Field

SCIEZKA_KONFIGURACJI = Path(__file__).resolve().parent.parent / "config.yaml"

with open(SCIEZKA_KONFIGURACJI, encoding="utf-8") as plik:
    KONFIGURACJA = yaml.safe_load(plik)

MLFLOW_URI = os.getenv("MLFLOW_URI", KONFIGURACJA["mlflow"]["tracking_uri"])
NAZWA_MODELU = KONFIGURACJA["model"]["nazwa"]
ALIAS_MODELU = KONFIGURACJA["model"]["alias"]
LICZBA_CECH = KONFIGURACJA["model"]["liczba_cech"]


class ZadaniePredykcji(BaseModel):
    cechy: list[float] = Field(
        min_length=LICZBA_CECH,
        max_length=LICZBA_CECH,
        description="Wektor cech pojedynczej obserwacji",
    )


class OdpowiedzPredykcji(BaseModel):
    klasa: int = Field(description="Przewidziana etykieta klasy")
    prawdopodobienstwo: float = Field(
        ge=0.0,
        le=1.0,
        description="Prawdopodobienstwo przewidzianej klasy",
    )


class InformacjeOModelu(BaseModel):
    nazwa: str
    wersja: str
    metryki: dict[str, float]


class ZadaniePredykcjiBatch(BaseModel):
    obserwacje: list[ZadaniePredykcji] = Field(
        description="Lista obserwacji do predykcji"
    )


class OdpowiedzPredykcjiBatch(BaseModel):
    predykcje: list[OdpowiedzPredykcji] = Field(
        description="Lista wynikow predykcji"
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ladowanie modelu przy starcie aplikacji i sprzatanie przy zamknieciu."""
    mlflow.set_tracking_uri(MLFLOW_URI)

    app.state.model = mlflow.sklearn.load_model(
        f"models:/{NAZWA_MODELU}@{ALIAS_MODELU}"
        )
    yield
    app.state.model = None


app = FastAPI(
    title="API projektu semestralnego",
    description="Serwowanie modelu klasyfikacyjnego z rejestru MLflow",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    model_zaladowany = getattr(app.state, "model", None) is not None
    return {"status": "ok", "model_zaladowany": model_zaladowany}


@app.post("/predict", response_model=OdpowiedzPredykcji)
def predict(zadanie: ZadaniePredykcji):
    obserwacja = np.array(zadanie.cechy).reshape(1, -1)
    klasa = int(app.state.model.predict(obserwacja)[0])
    prawdopodobienstwa = app.state.model.predict_proba(obserwacja)[0]

    return OdpowiedzPredykcji(
        klasa=klasa,
        prawdopodobienstwo=float(prawdopodobienstwa[klasa]),
    )


@app.get("/model-info", response_model=InformacjeOModelu)
def model_info():
    client = MlflowClient()
    wersja_modelu = client.get_model_version_by_alias(NAZWA_MODELU, ALIAS_MODELU)
    run = client.get_run(wersja_modelu.run_id)

    return InformacjeOModelu(
        nazwa=NAZWA_MODELU,
        wersja=wersja_modelu.version,
        metryki=run.data.metrics,
    )


@app.post("/predict-batch", response_model=OdpowiedzPredykcjiBatch)
def predict_batch(zadanie: ZadaniePredykcjiBatch):
    X = np.array([obs.cechy for obs in zadanie.obserwacje])

    klasy = app.state.model.predict(X)
    prawdopodobienstwa = app.state.model.predict_proba(X)

    wyniki = []
    for i in range(len(klasy)):
        klasa = int(klasy[i])
        prawdopodobienstwo = float(prawdopodobienstwa[i][klasa])
        wyniki.append(
            OdpowiedzPredykcji(
                klasa=klasa,
                prawdopodobienstwo=prawdopodobienstwo,
            )
        )

    return OdpowiedzPredykcjiBatch(predykcje=wyniki)