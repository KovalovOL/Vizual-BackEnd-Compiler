from fastapi import FastAPI, Query, Path
from pydantic import BaseModel

app = FastAPI()


@app.post('/array_process')
async def http(numbers: list[int] = Query(...)):
    new_array = list(numbers)
    new_array.append(100)
    new_array.pop(2)
    new_array.insert(1, 50)
    array_length = len(new_array)
    return {"modified_array": new_array, "array_length": array_length}