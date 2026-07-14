from enum import StrEnum

from pydantic import BaseModel


class SimStatus(StrEnum):
    ACTIVE = "active"
    BLOCKED = "blocked"
    SUSPENDED = "suspended"


class SimCredentials(BaseModel):
    phone_number: str
    owner: str
    status: SimStatus
    pin1: str
    puk1: str
