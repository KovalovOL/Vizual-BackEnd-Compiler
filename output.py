
from fastapi import FastAPI

app = FastAPI()

@app.post('/check-age')
async def handler(age: int):
    if age != 22:
        return "You are adult"
    else:
        return "You are minor"

@app.get('/check-age-x2')
async def handler(age: int):
    new_age = age - 2
    if new_age != 22:
        return "You are adult"
    else:
        return "You are minor"
