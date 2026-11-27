from app.events import create_offline_alert
from app.repositories.device_repository import InMemoryDeviceRepository


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: InMemoryDeviceRepository) -> None:
        self.repository = repository

    def register(self, device) -> dict:
        if self.repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(device.device_id)

        stored_device = self.repository.add_device(device.model_dump())
        if stored_device["status"] == "offline":
            return stored_device
        return stored_device

    def list(self) -> list[dict]:
        return self.repository.list_devices()

    def get(self, device_id: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: str) -> dict:
        current = self.repository.get_device(device_id)
        if current is None:
            raise DeviceNotFoundError(device_id)

        if current["status"] == "online" and status == "offline":
            updated = self.repository.update_status(device_id, status)
            create_offline_alert(self.repository, device_id)
            return updated

        return self.repository.update_status(device_id, status)
