from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_csv_returns_created_items(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert '"Заявка, з комою"' in response.text
    assert (Path("exports") / "items.csv").is_file()


def test_export_csv_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()

    response = client.get("/reports/export.csv", params={"filename": "../escape.csv"})

    assert response.status_code == 422
    assert not (tmp_path / "escape.csv").exists()
