import asyncio
from fastapi import APIRouter
from services.news_service import haal_nieuws
router = APIRouter(prefix="/api/news")
@router.get("")
async def news():
    return await asyncio.to_thread(haal_nieuws)
