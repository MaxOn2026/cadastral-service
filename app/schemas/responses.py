from pydantic import BaseModel

class ErrorResponse(BaseModel):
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