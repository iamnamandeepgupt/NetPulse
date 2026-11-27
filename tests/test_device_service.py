import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


def make_repository_and_service():
    repository = InMemoryDeviceRepository()
    return repository, DeviceService(repository)


def make_device(status="online", device_id="RTR-101"):
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status=status,
    )


def test_registration():
    _, service = make_repository_and_service()
    result = service.register(make_device())
    assert result["device_id"] == "RTR-101"
    assert result["status"] == "online"


def test_duplicate_registration():
    _, service = make_repository_and_service()
    service.register(make_device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_missing_device():
    _, service = make_repository_and_service()
    with pytest.raises(DeviceNotFoundError):
        service.get("RTR-404")


def test_initial_offline_registration_creates_no_alert():
    repository, service = make_repository_and_service()
    service.register(make_device(status="offline"))
    assert repository.list_alerts() == []


def test_online_to_offline_creates_one_alert():
    repository, service = make_repository_and_service()
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    alerts = repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"


def test_repeated_offline_creates_no_second_alert():
    repository, service = make_repository_and_service()
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    assert len(repository.list_alerts()) == 1
