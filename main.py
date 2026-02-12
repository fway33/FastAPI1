# FastAPI practice 1

from fastapi import FastAPI, HTTPException, status, Path
from typing import Optional
from pydantic import BaseModel

app = FastAPI()

# Real world this would be a database....
users = {
    1: {
        "name": "Frank",
        "website": "www.wayfarerconsulting.com",
        "age": 67,
        "role": "Chief cook and bottle waster"
    }
}

# Base pydantic models -- ensures types
class User(BaseModel):
    name: str
    website: str
    age: int
    role: str
# Bae pydantic model for update user -- ensures types, but allows optional
class UpdateUser(BaseModel):
    name: Optional[str] = None
    website: Optional[str] = None
    age: Optional[int] = None
    role: Optional[str] = None

#Endpoint /
@app.get("/")
def root():
    return {"message": "Welcome to the world of FastAPI"}

# GET Users
@app.get("/users/{user_id}")
def get_user(user_id: int = Path(..., description="The id of the user to retrieve",
                                 gt=0)):
    if user_id not in users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    return users[user_id]

# 127.0.0.1:8000/users/2
# Create a User
@app.post("/users/{user_id}", status_code=status.HTTP_201_CREATED)
def crate_user(user_id: int, user: User):
    if user_id in users:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="User already exists")
    users[user_id] = user.model_dump()
    return user
# 127.0.0.1:8000
# Update a User
@app.put("/users/{user_id}")
def update_user(user_id: int, user: UpdateUser):
    if user_id not in users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")

    current_user = users[user_id]
    if user.name is not None:
        current_user["name"] = user.name
    if user.website is not None:
        current_user["website"] = user.website
    if user.age is not None:
        current_user["age"] = user.age
    if user.role is not None:
        current_user["role"] = user.role

    return current_user

# Delete a User
@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    deleted_user = users.pop(user_id)
    return {"message": "User successfully deleted", "delete_user": deleted_user}

# 127.0.0.1:8000/users/search?frank
# Search for a user
@app.get("/user/search/")
def search_by_name(name: Optional[str] = None):
    if not name:
        return {"message:", "Name parameter is required"}

    for user in users.values():
        if user["name"] == name:
            return user

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")