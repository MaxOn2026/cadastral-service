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
    summary='Отправка запроса с кадастровым номером',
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
    if not request.cadastral_number:
        return ErrorResponse(
            message='Cadastral number required',
            status_code=400
        )
    params = [
        request.cadastral_number,
        request.latitude,
        request.longitude
    ]
    result = await service.process_query(*params)

    return QueryResponse(result=result, message='Query Processed')
