from typing import List
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy import String

from .Base import Base
from .Command import Command


class Device(Base):
    __tablename__ = "device"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    commands: Mapped[List["Command"]] = relationship(
        back_populates="device",
        cascade="all, delete-orphan",
        lazy="selectin")
