from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.sql import select, or_, func
from datetime import date, timedelta

from starlette import status

from ..db.models import Contact
from ..schemas.contacts import ContactCreate, ContactUpdate

def create_contact(db: Session, contact: ContactCreate) -> Contact:
    new_contact = Contact(**contact.model_dump())
    db.add(new_contact)
    try:
        db.commit()
        db.refresh(new_contact)
        return new_contact
    except IntegrityError:
        db.rollback()  # rollback the failed transaction
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contact with this email already exists"
        )

    return new_contact

def get_contact(db: Session, contact_id: int):
    return db.get(Contact, contact_id)

def list_contacts(
    db: Session,
    search: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    skip: int = 0,
    limit: int = 100
) -> list[Contact]:
    query = select(Contact)
    if search:
        like = f"%{search}%"
        query = query.where(
            or_(
                Contact.first_name.ilike(like),
                Contact.last_name.ilike(like),
                Contact.email.ilike(like),
            )
        )
    if first_name:
        query = query.where(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        query = query.where(Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        query = query.where(Contact.email.ilike(f"%{email}%"))
    query = query.offset(skip).limit(limit)
    return db.execute(query).scalars().all()

def update_contact(db: Session, contact_id: int, data: ContactUpdate) -> Contact | None:
    obj = db.get(Contact, contact_id)
    if not obj:
        return None
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj

def delete_contact(db: Session, contact_id: int) -> bool:
    obj = db.get(Contact, contact_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True

def birthdays_next_7_days(db: Session) -> list[Contact]:
    today = date.today()
    end = today + timedelta(days=7)

    doy = func.extract("doy", Contact.birthday)
    t_doy = func.extract("doy", func.make_date(2000, today.month, today.day))
    e_doy = func.extract("doy", func.make_date(2000, end.month, end.day))

    if end.year == today.year:
        cond = (doy >= t_doy) & (doy <= e_doy)
    else:
        cond = (doy >= t_doy) | (doy <= e_doy)

    return db.execute(select(Contact).where(Contact.birthday.is_not(None), cond)).scalars().all()