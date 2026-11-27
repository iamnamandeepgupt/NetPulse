import os
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.db.models import Base
from app.main import app
from app.repositories.mysql_device_repository import MySqlDeviceRepository
from app.routes.devices import get_repository
from app.services.device_service import DeviceAlreadyExistsError


DEVICE = {
    "device_id": "RTR-101",
    "name": "Branch Router",
    "device_type": "router",
    "ip_address": "192.168.10.1",
    "status": "online",
}


@pytest.fixture
def sessions(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, expire_on_commit=False)
    engine.dispose()


def test_repository_duplicate_and_rollback(sessions):
    with sessions() as session:
        repository = MySqlDeviceRepository(session)
        assert repository.add_device(DEVICE) == DEVICE
        with pytest.raises(DeviceAlreadyExistsError):
            repository.add_device(DEVICE)
        with pytest.raises(IntegrityError):
            repository.add_device({"device_id": "incomplete"})
        assert repository.list_devices() == [DEVICE]
        assert repository.update_status("missing", "offline") is None


def test_http_workflow_persists_across_sessions(sessions):
    def override_repository():
        with sessions() as session:
            yield MySqlDeviceRepository(session)

    app.dependency_overrides[get_repository] = override_repository
    try:
        with TestClient(app) as client:
            assert client.get("/health").json() == {"status": "ok"}
            assert client.post("/devices", json=DEVICE).status_code == 201
            assert client.post("/devices", json=DEVICE).status_code == 409
            assert client.get("/devices/missing").status_code == 404
            assert client.patch("/devices/missing/status", json={"status": "offline"}).status_code == 404
            for _ in range(2):
                assert client.patch("/devices/RTR-101/status", json={"status": "offline"}).status_code == 200
        with TestClient(app) as client:
            assert client.get("/devices/RTR-101").json()["status"] == "offline"
            alerts = client.get("/alerts").json()
            assert len(alerts) == 1
            assert alerts[0]["device_id"] == "RTR-101"
            assert alerts[0]["timestamp"].endswith("+00:00")
            offline = {**DEVICE, "device_id": "RTR-102", "status": "offline"}
            assert client.post("/devices", json=offline).status_code == 201
            assert len(client.get("/alerts").json()) == 1
    finally:
        app.dependency_overrides.pop(get_repository, None)


def test_migration_upgrade_and_downgrade(tmp_path):
    url = f"sqlite:///{tmp_path / 'migration.db'}"
    env = {**os.environ, "DATABASE_URL": url}

    def alembic(*arguments):
        subprocess.run([sys.executable, "-m", "alembic", *arguments], env=env, check=True)

    alembic("upgrade", "head")
    engine = create_engine(url)
    assert "location" in {column["name"] for column in inspect(engine).get_columns("devices")}
    alembic("check")
    alembic("downgrade", "-1")
    assert "location" not in {column["name"] for column in inspect(engine).get_columns("devices")}
    alembic("upgrade", "head")
    engine.dispose()