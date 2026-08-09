from importlib import import_module
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient


router_module = import_module("cognee.api.v1.skills.routers.get_skills_router")
remember_module = import_module("cognee.api.v1.remember")


def _client(monkeypatch):
    app = FastAPI()
    app.include_router(router_module.get_skills_router(), prefix="/api/v1/skills")
    app.dependency_overrides[router_module.get_authenticated_user] = lambda: SimpleNamespace(
        id="user-1", tenant_id=None
    )
    monkeypatch.setattr(router_module, "send_telemetry", lambda *args, **kwargs: None)
    return TestClient(app)


def test_skill_ingest_maps_invalid_payload_to_bad_request(monkeypatch):
    async def fail(*args, **kwargs):
        raise ValueError("missing skill procedure")

    monkeypatch.setattr(remember_module, "remember", fail)

    response = _client(monkeypatch).post(
        "/api/v1/skills",
        json={"skills_text": "bad", "dataset_name": "skills"},
    )

    assert response.status_code == 400
    assert response.json() == {"error": "Invalid skill", "detail": "missing skill procedure"}


def test_skill_ingest_maps_pipeline_failure_to_internal_error(monkeypatch):
    async def fail(*args, **kwargs):
        raise RuntimeError("graph backend unavailable")

    monkeypatch.setattr(remember_module, "remember", fail)

    response = _client(monkeypatch).post(
        "/api/v1/skills",
        json={"skills_text": "valid-looking", "dataset_name": "skills"},
    )

    assert response.status_code == 500
    assert response.json() == {
        "error": "Skill ingestion failed",
        "detail": "RuntimeError: graph backend unavailable",
    }
