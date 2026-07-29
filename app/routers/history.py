"""
Роутер для получения истории запросов.

Содержит два эндпоинта для получения истории:
- GET /history — все запросы
- GET /history?cadastral_number=... — по кадастровому номеру
"""

from typing import Union

from fastapi import APIRouter, Depends, Query, Response, status

from app.dependencies import get_query_service, get_current_active_user
from app.schemas.query import HistoryResponse
from app.schemas.responses import ErrorResponse
from app.utils.validators import is_valid_cadastral_number

router = APIRouter(
    prefix='/history',
    tags=['history'],
)

@router.get(
    "/",
    response_model=Union[HistoryResponse, ErrorResponse],
    responses={
        200: {
            "description": "Query history",
            "model": HistoryResponse
        },
        400: {
            "description": "Parameters is not valid",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {
                        "error": True,
                        "message": "Cadastral number is not valid",
                        "status_code": 400,
                        "detail": None
                    }
                }
            }
        },
        404: {
            "description": "Records not found",
            "model": ErrorResponse
        }
    }
)
async def get_by_number(
        cadastral_number: str = Query(None),
        response: Response = None,
        limit: int = Query(100, ge=1, le=1000),
        service = Depends(get_query_service),
        current_user=Depends(get_current_active_user)
) -> Union[HistoryResponse, ErrorResponse]:
    """
    Получение истории запросов по кадастровому номеру / всей истории(с учетом лимита).

    Требует авторизацию через JWT-токен.

    Args:
        cadastral_number: Кадастровый номер для фильтрации.
        limit: Количество записей (1-1000).
        service: Сервис обработки запросов.
        current_user: Текущий авторизованный пользователь.

    Returns:
        История запросов по кадастровому номеру / всей истории(с учетом лимита).
    """
    result = await service.get_history_item(cadastral_number, limit)

    if not result:
        response.status_code = status.HTTP_404_NOT_FOUND
        return ErrorResponse(
            message='Records not found',
            status_code=404
        )

    if cadastral_number and not is_valid_cadastral_number(cadastral_number)[0]:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponse(
            message='Cadastral number is not valid',
            status_code=400
        )

    response.status_code = status.HTTP_200_OK
    return HistoryResponse(total=len(result), items=result)
