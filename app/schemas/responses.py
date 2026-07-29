"""
Схемы для стандартных ответов API.

Содержит модель для форматированных сообщений об ошибках.
"""

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """
    Стандартная схема для сообщений об ошибках.
    
    Используется для единообразного форматирования ошибок API.
    """
    error: bool = True
    message: str
    status_code: int
    detail: dict | None = None

    model_config = {
        'json_schema_extra': {
            'example': {
                'error': True,
                'message': 'Error message',
                'status_code': 404,
                'detail': 'Not found'
            }
        }
    }

class PingResponse(ErrorResponse):
    error: bool = False

    model_config = {
        'json_schema_extra': {
            'example': {
                'error': False,
                'message': 'Pong',
                'status_code': 200,
                'detail': 'Server is working'
            }
        }
    }