from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from database import get_session
from auth import get_current_user_id
from models import TodoItem, TodoItemCreate, TodoItemUpdate, TodoList

router = APIRouter(tags=["Items"])

@router.post("/lists/{list_id}/items", response_model=TodoItem, status_code=status.HTTP_201_CREATED)
def add_item_to_list(
    list_id: int,
    item_in: TodoItemCreate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Add a new item to a specific list owned by the user."""
    # Verify list ownership first
    list_stmt = select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user_id)
    todo_list = session.exec(list_stmt).first()
    if not todo_list:
        raise HTTPException(status_code=404, detail="List not found")

    new_item = TodoItem(list_id=list_id, text=item_in.text, is_done=False)
    session.add(new_item)
    session.commit()
    session.refresh(new_item)
    return new_item

@router.patch("/items/{item_id}", response_model=TodoItem)
def update_item(
    item_id: int,
    item_update: TodoItemUpdate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Update item text or toggle is_done status."""
    # Join with TodoList to enforce user security boundary
    statement = select(TodoItem).join(TodoList).where(
        TodoItem.id == item_id,
        TodoList.user_id == user_id
    )
    item = session.exec(statement).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if item_update.text is not None:
        item.text = item_update.text
    if item_update.is_done is not None:
        item.is_done = item_update.is_done

    session.add(item)
    session.commit()
    session.refresh(item)
    return item

@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    """Delete an item from a list."""
    statement = select(TodoItem).join(TodoList).where(
        TodoItem.id == item_id,
        TodoList.user_id == user_id
    )
    item = session.exec(statement).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    session.delete(item)
    session.commit()
    return None
