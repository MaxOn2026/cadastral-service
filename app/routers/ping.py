from fastapi import APIRouter

router = APIRouter(
    prefix="/ping",
)

@router.get('/')
async def ping() -> dict[str, str]:
    return {"status": "ok"}