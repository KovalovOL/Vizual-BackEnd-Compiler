
from fastapi import FastAPI, APIRouter

app = FastAPI()
router = APIRouter()

@router.get("/hello")
async def handler():
    return 'Hello world'

app.include_router(router)
