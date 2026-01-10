from fastapi import FastAPI, Query, Path
from pydantic import BaseModel
from output.db_ops import create_table, insert, select, delete

app = FastAPI()

class Create_user_httpBody(BaseModel):
    username: str
    email: str

class Update_user_httpBody(BaseModel):
    username: str
    email: str

class Create_post_httpBody(BaseModel):
    user_id: int
    title: str
    content: str

class Add_comment_httpBody(BaseModel):
    user_id: int
    content: str

class Like_post_httpBody(BaseModel):
    user_id: int


@app.on_event("startup")
def __system_startup():
    create_table('users', {'id': 'INTEGER', 'username': 'TEXT', 'email': 'TEXT', 'is_active': 'BOOLEAN', 'created_at': 'TEXT'})
    create_table('posts', {'id': 'INTEGER', 'user_id': 'INTEGER', 'title': 'TEXT', 'content': 'TEXT', 'published': 'BOOLEAN', 'created_at': 'TEXT'})
    create_table('comments', {'id': 'INTEGER', 'post_id': 'INTEGER', 'user_id': 'INTEGER', 'content': 'TEXT', 'created_at': 'TEXT'})
    create_table('likes', {'post_id': 'INTEGER', 'user_id': 'INTEGER', 'created_at': 'TEXT'})
    insert('users', {'id': 1, 'username': 'admin', 'email': 'admin@blog.com', 'is_active': True, 'created_at': '2024-01-01 00:00:00'})


@app.post('/users')
async def create_user_http(body: Create_user_httpBody):
    new_id = 1000 + 1
    timestamp_dict = { "now": "2024-01-01 00:00:00" }
    created_at = timestamp_dict["now"]
    insert('users', {'id': new_id, 'username': body.username, 'email': body.email, 'is_active': True, 'created_at': created_at})
    return {"status": "created", "id": new_id, "username": body.username, "email": body.email}

@app.get('/users')
async def get_all_users_http():
    users_list = select('users', where=None)
    total_users = len(users_list)
    return {"users": users_list, "total": total_users}

@app.get('/users/{id}')
async def get_user_by_id_http(id: int = Path(...)):
    found_users = select('users', where=f"id = {id}")
    user = found_users[0] if 0 < len(found_users) else None
    if user != None:
        return {"status": "found", "user": user}
    else:
        return {"error": "User not found"}

@app.put('/users/{id}')
async def update_user_http(body: Update_user_httpBody, id: int = Path(...)):
    user_to_update = select('users', where=f"id = {id}")
    existing_user = user_to_update[0] if 0 < len(user_to_update) else None
    if existing_user != None:
        delete('users', where=f"id = {id}")
        insert('users', {'id': id, 'username': body.username, 'email': body.email, 'is_active': True, 'created_at': '2024-01-01 00:00:00'})
        return {"status": "updated", "id": id, "username": body.username, "email": body.email}
    else:
        return {"error": "User not found for update"}

@app.delete('/users/{id}')
async def delete_user_http(id: int = Path(...)):
    delete('users', where=f"id = {id}")
    return {"status": "deleted", "id": id}

@app.post('/posts')
async def create_post_http(body: Create_post_httpBody):
    post_id = 100 + 1
    insert('posts', {'id': post_id, 'user_id': body.user_id, 'title': body.title, 'content': body.content, 'published': True, 'created_at': '2024-01-01 00:00:00'})
    return {"status": "created", "id": post_id, "title": body.title, "user_id": body.user_id}

@app.get('/posts')
async def get_all_posts_http():
    posts_list = select('posts', where=None)
    published_posts = list(posts_list)
    published_count = len(published_posts)
    return {"posts": published_posts, "count": published_count}

@app.get('/posts/{id}')
async def get_post_by_id_http(id: int = Path(...)):
    found_posts = select('posts', where=f"id = {id}")
    post = found_posts[0] if 0 < len(found_posts) else None
    if post != None:
        return {"status": "found", "post": post}
    else:
        return {"error": "Post not found"}

@app.get('/users/{id}/posts')
async def get_user_posts_http(id: int = Path(...)):
    user_posts = select('posts', where=f"user_id = {id}")
    user_posts_count = len(user_posts)
    return {"user_id": id, "posts": user_posts, "count": user_posts_count}

@app.post('/posts/{id}/comments')
async def add_comment_http(body: Add_comment_httpBody, id: int = Path(...)):
    comment_id = 500 + 1
    insert('comments', {'id': comment_id, 'post_id': id, 'user_id': body.user_id, 'content': body.content, 'created_at': '2024-01-01 00:00:00'})
    return {"status": "added", "comment_id": comment_id, "post_id": id, "user_id": body.user_id}

@app.get('/posts/{id}/comments')
async def get_post_comments_http(id: int = Path(...)):
    post_comments = select('comments', where=f"post_id = {id}")
    comments_count = len(post_comments)
    return {"post_id": id, "comments": post_comments, "count": comments_count}

@app.post('/posts/{id}/like')
async def like_post_http(body: Like_post_httpBody, id: int = Path(...)):
    insert('likes', {'post_id': id, 'user_id': body.user_id, 'created_at': '2024-01-01 00:00:00'})
    return {"status": "liked", "post_id": id, "user_id": body.user_id}

@app.get('/posts/{id}/likes')
async def get_post_likes_http(id: int = Path(...)):
    likes_list = select('likes', where=f"post_id = {id}")
    likes_count = len(likes_list)
    return {"post_id": id, "likes_count": likes_count}

@app.get('/stats')
async def get_stats_http():
    all_users = select('users', where=None)
    all_posts = select('posts', where=None)
    all_comments = select('comments', where=None)
    all_likes = select('likes', where=None)
    total_users_count = len(all_users)
    total_posts_count = len(all_posts)
    total_comments_count = len(all_comments)
    total_likes_count = len(all_likes)
    return {"users": total_users_count, "posts": total_posts_count, "comments": total_comments_count, "likes": total_likes_count}