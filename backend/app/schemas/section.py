from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

class SectionBase(BaseModel):
    line_id: int
    from_station_id: int
    to_station_id: int
    duration_minutes: int = Field(gt=0, description="소요 시간(분), 0보다 커야 함")

class SectionCreate(SectionBase):
    pass

class SectionUpdate(BaseModel):
    line_id: Optional[int] = None
    from_station_id: Optional[int] = None
    to_station_id: Optional[int] = None
    duration_minutes: Optional[int] = Field(default=None, gt=0)

class SectionResponse(SectionBase):
    id: int
    line_name: Optional[str] = None
    from_station_name: Optional[str] = None
    to_station_name: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

