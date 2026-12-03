from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict

class StationBase(BaseModel):
    name: str

class StationCreate(StationBase):
    line_ids: Optional[List[int]] = None

class StationUpdate(BaseModel):
    name: Optional[str] = None
    line_ids: Optional[List[int]] = None

class StationResponse(StationBase):
    id: int
    line: str = ""
    lines: List[str] = []
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

