
from fastapi import FastAPI

app = FastAPI()

@app.post('/check-age')
async def handler(age: int):
    if age >= 22:
        return 'You are adult'
    else:
        return 'You are minor'
