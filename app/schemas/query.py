from datetime import datetime
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    cadastral_number: str = Field(
        pattern=r'^\d{2}:\d{2}:\d{5,9}:\d{2,3}$',
        description="cadastral number, example: 77:01:0001001:1234",
        min_length=5,
        max_length=50
    )
    longitude: float = Field(
        pattern=r'^-?(?:180|[1]?\d{1,2})(?:\.\d+)?$',
        ge=-180,
        le=180,
        description="longitude, example: 37.6173",
    )
    latitude: float = Field(
        pattern=r'^-?(?:90|[1-8]?\d)(?:\.\d+)?$',
        ge=-90,
        le=90,
        description="latitude, example: 55.7558",
    )


class QueryResponse(BaseModel):
    result: bool
    message: str = "Query successful"


class HistoryItem(BaseModel):
    id: int
    cadastral_number: str
    longitude: float
    latitude: float
    created_at: datetime
    result: bool

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    total: int
    items: list[HistoryItem]