"""Support directory Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HelplineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str
    description: str
    hours: str


class SupportCenterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    address: str
    phone: str
    city: str
    lat: float
    lng: float
    services: str
