"""
Pydantic-схемы для запросов кадастровых данных.

Содержит модели для валидации входных данных, ответов и истории запросов.
"""

from datetime import datetime
import re
from pydantic import BaseModel, Field, field_validator


class QueryRequest(BaseModel):
    """Входные данные для кадастрового запроса."""
    cadastral_number: str = Field(
        pattern=r'^\d{2}:\d{2}:\d{5,9}:\d{2,3}$',
        description="cadastral number, example: 77:01:0001001:1234",
        min_length=5,
        max_length=50
    )
    longitude: float = Field(
        ge=-180,
        le=180,
        description="longitude, example: 37.6173",
    )
    latitude: float = Field(
        ge=-90,
        le=90,
        description="latitude, example: 55.7558",
    )

    @field_validator('longitude')
    @classmethod
    def validate_longitude(cls, v: float) -> float:
        if not re.match(r'^-?(?:180|[1]?\d{1,2})(?:\.\d+)?$', str(v)):
            raise ValueError('longitude must be in format like 37.6173')
        return v

    @field_validator('latitude')
    @classmethod
    def validate_latitude(cls, v: float) -> float:
        if not re.match(r'^-?(?:90|[1-8]?\d)(?:\.\d+)?$', str(v)):
            raise ValueError('latitude must be in format like 55.7558')
        return v


class QueryResponse(BaseModel):
    """Ответ на кадастровый запрос."""
    result: bool
    message: str = "Query successful"

    model_config = {
        'json_schema_extra': {
            'example': {
                'result': True,
                'message': 'Query successful',
                'status_code': 200,
                'detail': None
            }
        }
    }


class HistoryItem(BaseModel):
    """Одна запись в истории запросов."""
    id: int
    cadastral_number: str
    longitude: float
    latitude: float
    created_at: datetime
    result: bool

    model_config = {
        'from_attributes': True
    }


class HistoryResponse(BaseModel):
    """Ответ с историей запросов."""
    total: int
    items: list[HistoryItem]

    model_config = {
        'json_schema_extra': {
            'example': {
                'total': 100,
                'status_code': 200,
                'items': [
                    {
                        "id": 1,
                        "cadastral_number": "77:01:0001001:1234",
                        "latitude": 55.7558,
                        "longitude": 37.6173,
                        "result": True,
                        "created_at": "2024-01-01T12:00:00"
                    }
                ]
            }
        }
    }

class ResultResponse(BaseModel):
    """Ответ после эмуляции сервера"""
    result: bool

    model_config = {
        'json_schema_extra': {
            'example': {
                'result': True,
            }
        }
    }