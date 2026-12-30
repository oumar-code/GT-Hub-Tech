from typing import List as PyList
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from database import get_session
from auth import get_current_user_id
from models import TodoList, TodoListCreate, TodoListUpdate, TodoListResponse, TodoItem

router = APIRouter(tags=["Lists"])

@router.get("/lists", response_model=PyList[TodoListResponse])
def get_user_lists(
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Retrieve all lists belonging to the current user."""
    statement = select(TodoList).where(TodoList.user_id == user_id)
    lists = session.exec(statement).all()
    
    response = []
    for l in lists:
        open_count = sum(1 for item in l.items if not item.is_done)
        response.append(
            TodoListResponse(
                id=l.id,
                title=l.title,
                user_id=l.user_id,
                created_at=l.created_at,
                open_items_count=open_count,
                items=l.items
            )
        )
    return response

@router.post("/lists", response_model=TodoListResponse, status_code=status.HTTP_201_CREATED)
def create_list(
    list_in: TodoListCreate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Create a new to-do list for the logged-in user."""
    new_list = TodoList(title=list_in.title, user_id=user_id)
    session.add(new_list)
    session.commit()
    session.refresh(new_list)
    return TodoListResponse(
        id=new_list.id,
        title=new_list.title,
        user_id=new_list.user_id,
        created_at=new_list.created_at,
        open_items_count=0,
        items=[]
    )

@router.get("/lists/{list_id}", response_model=TodoListResponse)
def get_list_detail(
    list_id: int,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Get a specific list and its items (enforces user ownership)."""
    statement = select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user_id)
    todo_list = session.exec(statement).first()
    if not todo_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    open_count = sum(1 for item in todo_list.items if not item.is_done)
    return TodoListResponse(
        id=todo_list.id,
        title=todo_list.title,
        user_id=todo_list.user_id,
        created_at=todo_list.created_at,
        open_items_count=open_count,
        items=todo_list.items
    )

@router.patch("/lists/{list_id}", response_model=TodoListResponse)
def rename_list(
    list_id: int,
    list_update: TodoListUpdate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Rename a to-do list."""
    statement = select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user_id)
    todo_list = session.exec(statement).first()
    if not todo_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    if list_update.title is not None:
        todo_list.title = list_update.title

    session.add(todo_list)
    session.commit()
    session.refresh(todo_list)

    open_count = sum(1 for item in todo_list.items if not item.is_done)
    return TodoListResponse(
        id=todo_list.id,
        title=todo_list.title,
        user_id=todo_list.user_id,
        created_at=todo_list.created_at,
        open_items_count=open_count,
        items=todo_list.items
    )

@router.delete("/lists/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(
    list_id: int,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Delete a list and all its associated items."""
    statement = select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user_id)
    todo_list = session.exec(statement).first()
    if not todo_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    session.delete(todo_list)
    session.commit()
    return None
