
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TicketStatus = Literal[
    "Open",
    "In Progress",
    "Closed",
    "Rejected",
]


class TicketCreate(BaseModel):
    employee_id: str = Field(min_length=1)
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=5)


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    employee_name: str
    title: str
    description: str
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
