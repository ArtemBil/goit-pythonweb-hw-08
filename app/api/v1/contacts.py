from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.connect import session, engine
from app.db.base import Base
from app.schemas.contacts import ContactCreate, ContactUpdate, ContactRead
from app.repositories.contacts import (
    create_contact, get_contact, list_contacts, update_contact,
    delete_contact, birthdays_next_7_days
)

router = APIRouter(tags=["contacts"], prefix="/contacts")

Base.metadata.create_all(bind=engine)

def get_db():
    db = session
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
def create_contact_ep(payload: ContactCreate, db: Session = Depends(get_db)):
    return create_contact(db, payload)

@router.get("/", response_model=list[ContactRead])
def list_contacts_ep(
    db: Session = Depends(get_db),
    search: str | None = Query(default=None, description="free text: first_name/last_name/email"),
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    skip: int = 0,
    limit: int = Query(100, le=500)
):
    return list_contacts(db, search, first_name, last_name, email, skip, limit)

@router.get("/{contact_id}", response_model=ContactRead)
def get_contact_ep(contact_id: int, db: Session = Depends(get_db)):
    obj = get_contact(db, contact_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    return obj

@router.put("/{contact_id}", response_model=ContactRead)
def update_contact_ep(contact_id: int, payload: ContactUpdate, db: Session = Depends(get_db)):
    obj = update_contact(db, contact_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    return obj

@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact_ep(contact_id: int, db: Session = Depends(get_db)):
    ok = delete_contact(db, contact_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Contact not found")
    return

@router.get("/upcoming/birthdays", response_model=list[ContactRead])
def birthdays_next_7_days_ep(db: Session = Depends(get_db)):
    return birthdays_next_7_days(db)
