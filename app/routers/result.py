from fastapi import APIRouter
import asyncio
import random

router = APIRouter(
    prefix="/result",
)


@router.get("/")
async def get_result():
    await asyncio.sleep(random.randint(1, 60))

    return {'result': random.choice([True, False])}