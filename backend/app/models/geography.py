"""
Shiksha Nigrani - Geographic Hierarchy Models
States -> Districts -> Blocks -> Panchayats -> Localities
"""
import uuid
from typing import List, Optional
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class State(Base, TimestampMixin):
    __tablename__ = "states"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code: Mapped[str] = mapped_column(String(10), unique=True, index=True, nullable=False)  # e.g., "BR"
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)  # "Bihar"

    districts: Mapped[List["District"]] = relationship("District", back_populates="state", cascade="all, delete-orphan")


class District(Base, TimestampMixin):
    __tablename__ = "districts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    state_id: Mapped[str] = mapped_column(String(36), ForeignKey("states.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)  # "Patna"
    code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    state: Mapped["State"] = relationship("State", back_populates="districts")
    blocks: Mapped[List["Block"]] = relationship("Block", back_populates="district", cascade="all, delete-orphan")


class Block(Base, TimestampMixin):
    __tablename__ = "blocks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    district_id: Mapped[str] = mapped_column(String(36), ForeignKey("districts.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    district: Mapped["District"] = relationship("District", back_populates="blocks")
    panchayats: Mapped[List["Panchayat"]] = relationship("Panchayat", back_populates="block", cascade="all, delete-orphan")


class Panchayat(Base, TimestampMixin):
    __tablename__ = "panchayats"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    block_id: Mapped[str] = mapped_column(String(36), ForeignKey("blocks.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    area_type: Mapped[str] = mapped_column(String(20), default="Rural")  # Rural, Urban

    block: Mapped["Block"] = relationship("Block", back_populates="panchayats")
    schools: Mapped[List["School"]] = relationship("School", back_populates="panchayat")
