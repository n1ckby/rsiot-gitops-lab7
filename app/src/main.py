import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger("uvicorn.error")


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    type: str = Field(min_length=1, max_length=50)
    status: str = "online"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.mode = os.getenv("DEVICE_MODE", "")
    has_secret = bool(os.getenv("DB_PASSWORD"))
    app.state.ready = app.state.mode == "validate" and has_secret
    logger.info(
        "Start STU_ID=%s STU_VARIANT=%s DEVICE_MODE=%s secret_present=%s",
        os.getenv("STU_ID"), os.getenv("STU_VARIANT"), app.state.mode, has_secret,
    )
    yield
    app.state.ready = False
    logger.info("SmartHome stopped")


app = FastAPI(title="SmartHome Devices", lifespan=lifespan)


@app.get("/health/live")
def live():
    return {"status": "alive"}


@app.get("/health/ready")
def ready():
    if not app.state.ready:
        raise HTTPException(503, "Configuration incomplete")
    return {"status": "ready", "version": os.getenv("APP_VERSION", "dev")}


@app.post("/devices/validate")
def validate_device(device: DeviceCreate):
    ready()
    return {"valid": True, "device": device}


@app.get("/release")
def release():
    return {"app": "alerts", "message": "alerts v2", "commit": os.getenv("APP_VERSION", "dev")}
