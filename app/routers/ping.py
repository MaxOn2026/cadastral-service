from fastapi import APIRouter, Response, status

from app.schemas.responses import ErrorResponse

router = APIRouter(
    prefix="/ping",
)

@router.get('/', response_model= ErrorResponse)
async def ping(response: Response) -> ErrorResponse:
    response.status_code = status.HTTP_200_OK
    return ErrorResponse(
        message='pong',
        status_code=200
    )