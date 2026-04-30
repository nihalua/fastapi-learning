from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ApplicationStatus(str, Enum):
    applied = "applied"
    interview = "interview"
    rejected = "rejected"
    offer = "offer"
    accepted = "accepted"


class ApplicationCreate(BaseModel):
    company: str = Field(..., max_length=200)
    position: str = Field(..., max_length=200)
    applied_date: date
    status: ApplicationStatus = ApplicationStatus.applied
    source: Optional[str] = Field(default=None, max_length=100)
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    company: Optional[str] = Field(default=None, max_length=200)
    position: Optional[str] = Field(default=None, max_length=200)
    applied_date: Optional[date] = None
    status: Optional[ApplicationStatus] = None
    source: Optional[str] = Field(default=None, max_length=100)
    notes: Optional[str] = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    position: str
    applied_date: date
    status: ApplicationStatus
    source: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class StatsResponse(BaseModel):
    applied: int = 0
    interview: int = 0
    rejected: int = 0
    offer: int = 0
    accepted: int = 0
