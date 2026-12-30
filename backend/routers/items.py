from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from database import get_session
from models import TodoList, TodoItem, ItemCreate, ItemUpdate, ItemRead
from auth import get_current_user_id

router = APIRouter(prefix="/api", tags=["Items"])

@router.post("/lists/{list_id}/items", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def add_item_to_list(
    list_id: int,
    payload: ItemCreate,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Add a new item to a specific list owned by the user.
    """
    todo_list = session.get(TodoList, list_id)
    if not todo_list or todo_list.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )

    new_item = TodoItem(
        list_id=list_id,
        text=payload.text.strip(),
        is_done=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    session.add(new_item)
    session.commit()
    session.refresh(new_item)

    return ItemRead(
        id=new_item.id,
        list_id=new_item.list_id,
        text=new_item.text,
        is_done=new_item.is_done,
        created_at=new_item.created_at
    )

@router.patch("/items/{item_id}", response_model=ItemRead)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Update item text or toggle completion state.
    Enforces multi-tenant ownership check via parent list.
    """
    item = session.get(TodoItem, item_id)
    if not item or not item.todo_list or item.todo_list.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    if payload.text is not None:
        item.text = payload.text.strip()
    if payload.is_done is not None:
        item.is_done = payload.is_done

    item.updated_at = datetime.now(timezone.utc)
    session.add(item)
    session.commit()
    session.refresh(item)

    return ItemRead(
        id=item.id,
        list_id=item.list_id,
        text=item.text,
        is_done=item.is_done,
        created_at=item.created_at
    )

@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    """
    Delete an item from a list.
    Enforces ownership check.
    """
    item = session.get(TodoItem, item_id)
    if not item or not item.todo_list or item.todo_list.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    session.delete(item)
    session.commit()
    return None
