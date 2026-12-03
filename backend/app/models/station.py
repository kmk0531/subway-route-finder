from datetime import datetime, timezone
from sqlalchemy import Column, Integer, BigInteger, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

# SQLite에서는 INTEGER PRIMARY KEY가 AUTOINCREMENT의 유일한 대상이므로 BigInteger with variant 사용
IdType = BigInteger().with_variant(Integer, "sqlite")

def utc_now():
    return datetime.now(timezone.utc)

class Line(Base):
    __tablename__ = "lines"

    id = Column(IdType, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    # Relationships
    line_stations = relationship("LineStation", back_populates="line", cascade="all, delete-orphan")
    sections = relationship("Section", back_populates="line", cascade="all, delete-orphan")

class Station(Base):
    __tablename__ = "stations"

    id = Column(IdType, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    # Relationships
    line_stations = relationship("LineStation", back_populates="station", cascade="all, delete-orphan")
    outgoing_sections = relationship("Section", foreign_keys="[Section.from_station_id]", back_populates="from_station", cascade="all, delete-orphan")
    incoming_sections = relationship("Section", foreign_keys="[Section.to_station_id]", back_populates="to_station", cascade="all, delete-orphan")

class LineStation(Base):
    __tablename__ = "line_stations"

    id = Column(IdType, primary_key=True, index=True, autoincrement=True)
    line_id = Column(IdType, ForeignKey("lines.id", ondelete="CASCADE"), nullable=False)
    station_id = Column(IdType, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False)
    station_order = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        UniqueConstraint("line_id", "station_id", name="uq_line_station"),
    )

    # Relationships
    line = relationship("Line", back_populates="line_stations")
    station = relationship("Station", back_populates="line_stations")

class Section(Base):
    __tablename__ = "sections"

    id = Column(IdType, primary_key=True, index=True, autoincrement=True)
    line_id = Column(IdType, ForeignKey("lines.id", ondelete="CASCADE"), nullable=False)
    from_station_id = Column(IdType, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    to_station_id = Column(IdType, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    duration_minutes = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        UniqueConstraint("line_id", "from_station_id", "to_station_id", name="uq_section_direction"),
    )

    # Relationships
    line = relationship("Line", back_populates="sections")
    from_station = relationship("Station", foreign_keys=[from_station_id], back_populates="outgoing_sections")
    to_station = relationship("Station", foreign_keys=[to_station_id], back_populates="incoming_sections")
