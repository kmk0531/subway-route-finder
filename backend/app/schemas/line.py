from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

class LineBase(BaseModel):
    name: str

class LineCreate(LineBase):
    pass

class LineUpdate(BaseModel):
    name: Optional[str] = None

class LineResponse(LineBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

