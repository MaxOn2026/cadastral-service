"""
Роутер для обработки кадастровых запросов.

Содержит эндпоинт POST /query для отправки запроса по кадастровому номеру.
"""

from fastapi import APIRouter, Depends

from app.schemas.query import QueryRequest, QueryResponse
from app.dependencies import get_query_service, get_current_active_user
from app.schemas.responses import ErrorResponse
from app.services.query_service import QueryService


router = APIRouter(
    prefix="/query",
    tags=["queries"],
)


@router.post(
    '/',
    response_model=QueryResponse,
    summary='Processing a query with cadastral number',
    responses={
        200: {
            "description": "Processed query",
            "model": QueryResponse
        },
        400: {
            "description": "Parameters is not valid",
            "model": ErrorResponse
        }
    }
)
async def process_query(
        request: QueryRequest,
        service: QueryService = Depends(get_query_service),
        current_user=Depends(get_current_active_user)
):
    """
    Обработка кадастрового запроса.
    
    Сохраняет запрос в БД, эмулирует обращение к внешнему серверу
    (задержка 1-60 секунд), возвращает результат.
    
    Требует авторизацию через JWT-токен.
    
    Args:
        request: Данные запроса (cadastral_number, latitude, longitude).
        service: Сервис обработки запросов.
        current_user: Текущий авторизованный пользователь.
    
    Returns:
        Результат запроса (True/False).
    """
    params = [
        request.cadastral_number,
        request.latitude,
        request.longitude
    ]
    result = await service.process_query(*params)

    return QueryResponse(result=result, message='Query Processed')
