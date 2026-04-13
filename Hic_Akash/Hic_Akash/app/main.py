from fastapi import FastAPI

from app.api.v1 import vms
from app.config import settings
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="REST API for managing OpenStack VM lifecycle operations",
)

app.include_router(vms.router, prefix="/api/v1")
