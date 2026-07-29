"""
Роутер для эмуляции внешнего сервера.

Содержит эндпоинт GET /result, который эмулирует внешний сервер,
возвращающий случайный результат с задержкой до 60 секунд.
"""

from fastapi import APIRouter, Depends
import asyncio
import random

from app.dependencies import get_current_active_user
from app.schemas.query import ResultResponse

router = APIRouter(
    prefix="/result",
)


@router.get(
    "/",
    response_model=ResultResponse,
)
async def get_result(current_user=Depends(get_current_active_user)) -> ResultResponse:
    """
    Эмуляция внешнего сервера.
    
    Возвращает случайный результат (True/False) с задержкой 1-60 секунд.
    
    Требует авторизацию через JWT-токен.
    
    Returns:
        Словарь с результатом запроса.
    """
    await asyncio.sleep(random.randint(1, 60))

    return ResultResponse(result=random.choice([True, False]))