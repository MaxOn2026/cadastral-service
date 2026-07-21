from fastapi import APIRouter

router = APIRouter(
    prefix="/query",
    tags=["query"],
)

@router.get('/')
async def query(query: str):
    pass
    # добавляем в базу данных