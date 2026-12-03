from typing import List, Optional
from pydantic import BaseModel

class CSVRowError(BaseModel):
    row_number: int
    raw_data: Optional[str] = None
    reason: str

class CSVUploadResponse(BaseModel):
    total_rows: int
    success_count: int
    failed_count: int
    errors: List[CSVRowError] = []
    message: str

