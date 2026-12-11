
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MeetingStatus = Literal[
    "Scheduled",
    "Completed",
    "Cancelled",
]


class MeetingCreate(BaseModel):
    employee_id: str = Field(min_length=1)
    title: str = Field(min_length=3, max_length=150)
    description: str | None = None
    meeting_date: datetime


class MeetingStatusUpdate(BaseModel):
    status: MeetingStatus


class MeetingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    employee_name: str
    title: str
    description: str | None
    meeting_date: datetime
    status: MeetingStatus
    created_at: datetime
