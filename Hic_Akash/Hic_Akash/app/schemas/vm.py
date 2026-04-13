from datetime import datetime

from pydantic import BaseModel, Field


class VMCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["web-server-01"])
    flavor: str = Field(..., min_length=1, max_length=100, examples=["m1.small"])
    image: str = Field(..., min_length=1, max_length=255, examples=["ubuntu-22.04"])


class VMResponse(BaseModel):
    id: str
    name: str
    flavor: str
    image: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class VMListResponse(BaseModel):
    vms: list[VMResponse]
    count: int


class VMActionResponse(BaseModel):
    id: str
    status: str
    message: str
