from sqlmodel import SQLModel, create_engine, Session, Field, Relationship
from typing import List, Optional
from datetime import datetime

sqlite_file_name = "pinterest.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password_hash: str
    
    comments: List["Comment"] = Relationship(back_populates="user")
    likes: List["Like"] = Relationship(back_populates="user")

class Image(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    s3_key: str
    url: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    comments: List["Comment"] = Relationship(back_populates="image")
    likes: List["Like"] = Relationship(back_populates="image")

class Comment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    user_id: int = Field(foreign_key="user.id")
    image_id: int = Field(foreign_key="image.id")
    
    user: User = Relationship(back_populates="comments")
    image: Image = Relationship(back_populates="comments")

class Like(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    image_id: int = Field(foreign_key="image.id")
    
    user: User = Relationship(back_populates="likes")
    image: Image = Relationship(back_populates="likes")

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session