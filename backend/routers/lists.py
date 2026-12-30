from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from database import get_session
from models import TodoList, TodoItem, ListCreate, ListUpdate, ListRead, ListDetailRead, ItemRead
from auth import get_current_user_id

router = APIRouter(prefix="/api/lists", tags=["Lists"])

@router.get("", response_model=List[ListRead])
def get_user_lists(
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Fetch all lists belonging strictly to the authenticated user.
    Includes open item and total item counters.
    """
    statement = select(TodoList).where(TodoList.user_id == user_id).order_by(TodoList.created_at.desc())
    lists = session.exec(statement).all()

    result = []
    for lst in lists:
        total_items = len(lst.items)
        open_items = sum(1 for item in lst.items if not item.is_done)
        result.append(
            ListRead(
                id=lst.id,
                title=lst.title,
                user_id=lst.user_id,
                created_at=lst.created_at,
                open_item_count=open_items,
                total_item_count=total_items
            )
        )
    return result

@router.post("", response_model=ListRead, status_code=status.HTTP_201_CREATED)
def create_list(
    payload: ListCreate,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Create a new list for the authenticated user.
    """
    new_list = TodoList(
        title=payload.title.strip(),
        user_id=user_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    session.add(new_list)
    session.commit()
    session.refresh(new_list)

    return ListRead(
        id=new_list.id,
        title=new_list.title,
        user_id=new_list.user_id,
        created_at=new_list.created_at,
        open_item_count=0,
        total_item_count=0
    )

@router.get("/{list_id}", response_model=ListDetailRead)
def get_list_detail(
    list_id: int,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Get a single list and its items.
    Enforces multi-tenant boundary: returns 404 if list doesn't belong to the user.
    """
    todo_list = session.get(TodoList, list_id)
    if not todo_list or todo_list.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )

    items = [
        ItemRead(
            id=item.id,
            list_id=item.list_id,
            text=item.text,
            is_done=item.is_done,
            created_at=item.created_at
        )
        for item in sorted(todo_list.items, key=lambda x: x.created_at)
    ]
    open_items = sum(1 for item in items if not item.is_done)

    return ListDetailRead(
        id=todo_list.id,
        title=todo_list.title,
        user_id=todo_list.user_id,
        created_at=todo_list.created_at,
        open_item_count=open_items,
        items=items
    )

@router.patch("/{list_id}", response_model=ListRead)
def rename_list(
    list_id: int,
    payload: ListUpdate,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Rename a list owned by the user.
    """
    todo_list = session.get(TodoList, list_id)
    if not todo_list or todo_list.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )

    todo_list.title = payload.title.strip()
    todo_list.updated_at = datetime.now(timezone.utc)
    session.add(todo_list)
    session.commit()
    session.refresh(todo_list)

    total_items = len(todo_list.items)
    open_items = sum(1 for item in todo_list.items if not item.is_done)

    return ListRead(
        id=todo_list.id,
        title=todo_list.title,
        user_id=todo_list.user_id,
        created_at=todo_list.created_at,
        open_item_count=open_items,
        total_item_count=total_items
    )

@router.delete("/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(
    list_id: int,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Delete a list and all associated items.
    Enforces ownership check.
    """
    todo_list = session.get(TodoList, list_id)
    if not todo_list or todo_list.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )

    session.delete(todo_list)
    session.commit()
    return None
