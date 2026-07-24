from fastapi import APIRouter, Depends
from app.schemas.query import QueryRequest, QueryResponse
from app.dependencies import get_query_service
from app.services.query_service import QueryService


router = APIRouter(
    prefix="/query",
    tags=["queries"],
)

@router.post(
    '/',
    response_model=QueryResponse,
    summary='Отправка запроса с кадастровым номером'
)
async def process_query(
        request: QueryRequest,
        service: QueryService = Depends(get_query_service)
):
    params = [
        request.cadastral_number,
        request.latitude,
        request.longitude
    ]
    result = await service.process_query(*params)

    return QueryResponse(result=result, message='Query Processed')
