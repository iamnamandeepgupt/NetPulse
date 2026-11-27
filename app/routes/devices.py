from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import STORAGE
from app.db.session import get_db
from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.mysql_device_repository import MySqlDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()
repository = InMemoryDeviceRepository()

if STORAGE not in {"memory", "mysql"}:
    raise ValueError("NETPULSE_STORAGE must be 'memory' or 'mysql'")


def get_repository(db: Session = Depends(get_db)):
    if STORAGE == "mysql":
        return MySqlDeviceRepository(db)
    return repository


def get_service(repository=Depends(get_repository)):
    return DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED,
             responses={409: {"description": "Device ID already exists"}})
def register_device(device: DeviceCreate, service: DeviceService = Depends(get_service)) -> dict:
    try:
        return service.register(device)
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=f"Device {exc.args[0]} already exists") from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: DeviceService = Depends(get_service)) -> list[dict]:
    return service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device not found"}})
def get_device(device_id: str, service: DeviceService = Depends(get_service)) -> dict:
    try:
        return service.get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device {exc.args[0]} not found") from exc


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
              responses={404: {"description": "Device not found"}})
def update_device_status(device_id: str, update: StatusUpdate,
                         service: DeviceService = Depends(get_service)) -> dict:
    try:
        return service.update_status(device_id, update.status)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device {exc.args[0]} not found") from exc


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(repository=Depends(get_repository)) -> list[dict]:
    return repository.list_alerts()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}
