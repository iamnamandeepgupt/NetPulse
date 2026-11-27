from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.models import Alert, Device
from app.services.device_service import DeviceAlreadyExistsError


class MySqlDeviceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _device_dict(device: Device) -> dict:
        return {key: getattr(device, key) for key in (
            "device_id", "name", "device_type", "ip_address", "status"
        )}

    @staticmethod
    def _alert_dict(alert: Alert) -> dict:
        timestamp = alert.timestamp
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        return {"device_id": alert.device_id, "message": alert.message,
                "timestamp": timestamp.isoformat()}

    def add_device(self, device: dict) -> dict:
        record = Device(**device)
        self.session.add(record)
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            if self.session.get(Device, device["device_id"]) is not None:
                raise DeviceAlreadyExistsError(device["device_id"]) from exc
            raise
        except SQLAlchemyError:
            self.session.rollback()
            raise
        return self._device_dict(record)

    def list_devices(self) -> list[dict]:
        return [self._device_dict(device) for device in self.session.scalars(select(Device))]

    def get_device(self, device_id: str) -> dict | None:
        device = self.session.get(Device, device_id)
        return self._device_dict(device) if device is not None else None

    def update_status(self, device_id: str, status: str) -> dict | None:
        device = self.session.get(Device, device_id)
        if device is None:
            return None
        device.status = status
        try:
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
        return self._device_dict(device)

    def save_alert(self, alert: dict) -> dict:
        timestamp = datetime.fromisoformat(alert["timestamp"])
        if timestamp.tzinfo is not None:
            timestamp = timestamp.astimezone(timezone.utc).replace(tzinfo=None)
        record = Alert(device_id=alert["device_id"], message=alert["message"], timestamp=timestamp)
        self.session.add(record)
        try:
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
        return self._alert_dict(record)

    def list_alerts(self) -> list[dict]:
        return [self._alert_dict(alert) for alert in self.session.scalars(select(Alert).order_by(Alert.id))]