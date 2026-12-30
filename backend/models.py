from datetime import datetime, timezone
from typing import Optional, List as PyList
from sqlmodel import SQLModel, Field, Relationship

# --- Database Models ---

class TodoList(SQLModel, table=True):
    __tablename__ = "todolists"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True, min_length=1, max_length=100)
    user_id: str = Field(index=True)  # Auth0 'sub' claim (e.g. 'auth0|123456')
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    items: PyList["TodoItem"] = Relationship(
        back_populates="todo_list",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class TodoItem(SQLModel, table=True):
    __tablename__ = "todoitems"

    id: Optional[int] = Field(default=None, primary_key=True)
    list_id: int = Field(foreign_key="todolists.id", index=True)
    text: str = Field(min_length=1, max_length=255)
    is_done: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    todo_list: Optional[TodoList] = Relationship(back_populates="items")


# --- Request & Response Schemas ---

class ListCreate(SQLModel):
    title: str = Field(min_length=1, max_length=100)

class ListUpdate(SQLModel):
    title: str = Field(min_length=1, max_length=100)

class ItemCreate(SQLModel):
    text: str = Field(min_length=1, max_length=255)

class ItemUpdate(SQLModel):
    text: Optional[str] = Field(default=None, min_length=1, max_length=255)
    is_done: Optional[bool] = None

class ItemRead(SQLModel):
    id: int
    list_id: int
    text: str
    is_done: bool
    created_at: datetime

class ListRead(SQLModel):
    id: int
    title: str
    user_id: str
    created_at: datetime
    open_item_count: int = 0
    total_item_count: int = 0

class ListDetailRead(SQLModel):
    id: int
    title: str
    user_id: str
    created_at: datetime
    open_item_count: int
    items: PyList[ItemRead] = []
