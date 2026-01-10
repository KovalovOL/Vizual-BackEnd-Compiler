from fastapi import FastAPI, Query, Path
from pydantic import BaseModel
from output.db_ops import create_table, insert, select, delete

app = FastAPI()


@app.get('/hello')
async def http():
    create_table('users', {'id': 'INTEGER', 'username': 'TEXT', 'is_active': 'BOOLEAN'})
    insert('users', {'id': 'body.id', 'username': 'body.username', 'is_active': 'True'})
    users_list = select('users', columns=None, where=None)
    delete('users', where=f'id = body.id')
    return users_list