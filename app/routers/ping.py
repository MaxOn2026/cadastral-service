"""
Роутер для проверки работоспособности сервера.

Содержит эндпоинт GET /ping для health-check.
"""

from fastapi import APIRouter, Response, status

from app.schemas.responses import ErrorResponse, PingResponse

router = APIRouter(
    prefix="/ping",
)


@router.get(
    '/',
    response_model= PingResponse,
    responses={
        200: {'description': 'pong'},
    }
)
async def ping(
        response: Response,
) -> PingResponse:
    """
    Проверка работоспособности сервера (health-check).
    
    Возвращает 200 OK если сервер запущен и работает.
    НЕ требует авторизации.
    
    Returns:
        Сообщение о статусе сервера.
    """
    response.status_code = status.HTTP_200_OK
    return PingResponse(
        message='pong',
        status_code=200
    )