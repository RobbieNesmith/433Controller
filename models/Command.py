from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy import String
from typing import TYPE_CHECKING

from .Base import Base
if TYPE_CHECKING:
    from .Device import Device


class Command(Base):
    __tablename__ = "command"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    pulse_length: Mapped[int]
    short_length: Mapped[int]
    long_length: Mapped[int]
    command: Mapped[str] = mapped_column(String(64))
    device_id: Mapped[int] = mapped_column(ForeignKey("device.id"))
    device: Mapped["Device"] = relationship(
        back_populates="commands",
        lazy="selectin")
