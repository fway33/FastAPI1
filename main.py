# FastAPI practice 1

from fastapi import FastAPI, HTTPException, status, Path, Depends
from typing import Optional, List
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
#from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, declarative_base

app = FastAPI(title="Integration with SQL")

# Database setup
engine = create_engine("sqlite:///users.db", connect_args={"check_same_thread": False}, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Model -- like a database table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    role = Column(String(100), nullable=True)

Base.metadata.create_all(engine)

#Pydantic module (Dataclass)-- what we send and receive
class UserCreate(BaseModel):
    name: str
    email: str
    role: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        from_attributes = True

# Function to get the db
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

get_db()




#Endpoint /
@app.get("/")
def root():
    return {"message": "Welcome to the world of FastAPI with SQL"}

# GET Users
@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    return user


# 127.0.0.1:8000/users/2
# Create a User
@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="User already exists")

    # Create new user
    new_user = User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user



# 127.0.0.1:8000
# Update a User
@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")

    for field, value in user.dict().items():
        setattr(db_user, field, value)

    db.commit()
    db.refresh(db_user)
    return db_user

# Delete a User
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")

    db.delete(db_user)
    db.commit()

    return {"message": "User successfully deleted"}

@app.get("/users/", response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    return db.query(User).all()






# # 127.0.0.1:8000/users/search?frank
# # Get All Users
# @app.get("/user/search/")
# def search_by_name(name: Optional[str] = None):
#     if not name:
#         return {"message:", "Name parameter is required"}
#
#     for user in users.values():
#         if user["name"] == name:
#             return user
#
#     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
#
