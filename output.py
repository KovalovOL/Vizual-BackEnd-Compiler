from fastapi import FastAPI, Query, Path
from pydantic import BaseModel

app = FastAPI()

class HttpBody(BaseModel):
    id: int
    username: str


@app.post('/use_dict')
async def http(body: HttpBody):
    user_dict = { body.id: body.username }
    user_dict["is_active"] = True
    username_value = user_dict[body.id]
    return {"message": "Hello", "dict": user_dict, "username_value": username_value}