from sqlalchemy import String, Integer, Date, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base

class Contact(Base):
    __tablename__ = "contacts"
    __table_args__ = (UniqueConstraint("email", name="uq_contacts_email"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    first_name: Mapped[str] = mapped_column(String(80))
    last_name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    phone: Mapped[str] = mapped_column(String(32))
    birthday: Mapped[Date] = mapped_column(Date)
    extra: Mapped[str | None] = mapped_column(Text, nullable=True)