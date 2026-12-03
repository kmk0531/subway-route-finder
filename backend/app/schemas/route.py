from typing import List
from pydantic import BaseModel, Field, ConfigDict

class PathNode(BaseModel):
    station: str
    line: str

class TransferNode(BaseModel):
    station: str
    from_line: str = Field(..., serialization_alias="from", validation_alias="from")
    to_line: str = Field(..., serialization_alias="to", validation_alias="to")

    model_config = ConfigDict(populate_by_name=True)

class RouteResponse(BaseModel):
    totalTime: int
    totalStops: int
    path: List[PathNode]
    transfers: List[TransferNode]
