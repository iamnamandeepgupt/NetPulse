from copy import deepcopy


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self.devices: dict[str, dict] = {}
        self.alerts: list[dict] = []

    def add_device(self, device: dict) -> dict:
        device_copy = deepcopy(device)
        self.devices[device_copy["device_id"]] = device_copy
        return deepcopy(device_copy)

    def list_devices(self) -> list[dict]:
        return deepcopy(list(self.devices.values()))

    def get_device(self, device_id: str) -> dict | None:
        device = self.devices.get(device_id)
        return deepcopy(device) if device is not None else None

    def update_status(self, device_id: str, status: str) -> dict | None:
        device = self.devices.get(device_id)
        if device is None:
            return None
        device["status"] = status
        return deepcopy(device)

    def save_alert(self, alert: dict) -> dict:
        alert_copy = deepcopy(alert)
        self.alerts.append(alert_copy)
        return deepcopy(alert_copy)

    def list_alerts(self) -> list[dict]:
        return deepcopy(self.alerts)
