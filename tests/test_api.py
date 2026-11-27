from fastapi.testclient import TestClient

from src.api import app

# KOMENTARZ DO ZADANIA:
# W testach uzyskujemy model poprzez bezpośrednie podstawienie
# do app.state obiektu zastępczego.
# Nie korzystamy z konstrukcji "with TestClient(app)",
# któraby wywołała mechanizm lifespan.
# Drugie rozwiązanie zachowuje pełną niezależność testów od usług zewnętrznych.

class ZastepczyModel:
    def predict(self, X):
        return [0] * len(X)
        
    def predict_proba(self, X):
        return [[0.9, 0.1]] * len(X)

client = TestClient(app)
app.state.model = ZastepczyModel()

def test_health():
    """Test 1: Punkt /health musi dzialac poprawnie."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["model_zaladowany"] is True

def test_predict_poprawny():
    """Test 2: Poprawna predykcja - 30 cech."""
    payload = {"cechy": [0.0] * 30}
    response = client.post("/predict", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert "klasa" in data
    assert "prawdopodobienstwo" in data
    assert data["klasa"] == 0

def test_predict_odrzucenie_niepoprawnych_danych():
    """Test 3: Odrzucenie zbyt krotkiego wektora danych (kod 422)."""
    payload = {"cechy": [1.0, 2.0, 3.0]}
    response = client.post("/predict", json=payload)
    
    assert response.status_code == 422


def test_predict_batch_poprawny():
    """Test 4: Poprawna predykcja dla paczki danych (batch)."""
    # Wysyłamy paczkę zawierającą dwie obserwacje
    payload = {
        "obserwacje": [
            {"cechy": [0.0] * 30},
            {"cechy": [1.0] * 30}
        ]
    }
    response = client.post("/predict-batch", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert "predykcje" in data
    assert len(data["predykcje"]) == 2
    
    assert data["predykcje"][0]["klasa"] == 0
    assert data["predykcje"][0]["prawdopodobienstwo"] == 0.9