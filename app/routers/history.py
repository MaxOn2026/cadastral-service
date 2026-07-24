from fastapi import APIRouter, Depends, Query
from pydantic import ValidationError

from app.dependencies import get_query_service
from app.schemas.query import HistoryResponse
from app.utils.validators import is_valid_cadastral_number

router = APIRouter(
    prefix='/history',
    tags=['history'],
)

@router.get("/", response_model=HistoryResponse)
async def get_history(
        limit: int = Query(100, ge=1, le=1000),
        service = Depends(get_query_service),
) -> HistoryResponse:
    result = await service.get_history()[:limit]

    return HistoryResponse(total=len(result), items=result)

@router.get("/", response_model=HistoryResponse)
async def get_by_number(
        cadastral_number: str = Query(None),
        limit: int = Query(100, ge=1, le=1000),
        service = Depends(get_query_service)
) -> HistoryResponse:

    if is_valid_cadastral_number(cadastral_number)[0]:
        result = await service.get_history_item(cadastral_number)[:limit]

        return HistoryResponse(total=len(result), items=result)
    else:
        raise ValidationError