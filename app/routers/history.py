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
                "model": ErrorResponse
            },
            404: {
                "description": "Records not found",
                "model": ErrorResponse
            }
        }
)
async def get_history(
        response: Response = None,
        limit: int = Query(100, ge=1, le=1000),
        service = Depends(get_query_service),
        current_user=Depends(get_current_active_user)
) -> Union[HistoryResponse, ErrorResponse]:
    result = await service.get_history()[:limit]

    if not result:
        response.status_code = status.HTTP_404_NOT_FOUND
        return ErrorResponse(
            message='Records not found',
            status_code=404
        )

    response.status_code = status.HTTP_200_OK
    return HistoryResponse(total=len(result), items=result)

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
            "model": ErrorResponse
        },
        404: {
            "description": "Records not found",
            "model": ErrorResponse
        }
    }
)
async def get_by_number(
        response: Response = None,
        cadastral_number: str = Query(None),
        limit: int = Query(100, ge=1, le=1000),
        service = Depends(get_query_service),
        current_user=Depends(get_current_active_user)
) -> Union[HistoryResponse, ErrorResponse]:

    if is_valid_cadastral_number(cadastral_number)[0]:
        result = await service.get_history_item(cadastral_number)[:limit]

        if not result:
            response.status_code = status.HTTP_404_NOT_FOUND
            return ErrorResponse(
                message='Records not found',
                status_code=404
            )

        response.status_code = status.HTTP_200_OK
        return HistoryResponse(total=len(result), items=result)
    else:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponse(
            message='Cadastral number is not valid',
            status_code=400
        )