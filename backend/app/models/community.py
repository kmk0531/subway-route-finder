from datetime import datetime, timezone
from sqlalchemy import Column, Integer, BigInteger, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.station import IdType, utc_now

class StationPost(Base):
    __tablename__ = "station_posts"

    id = Column(IdType, primary_key=True, index=True, autoincrement=True)
    station_id = Column(IdType, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(20), nullable=False, default="꿀팁", index=True)  # "맛집", "꿀팁", "기타"
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    author_name = Column(String(50), nullable=False)
    likes_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # Relationships
    station = relationship("Station")
    comments = relationship("StationComment", back_populates="post", cascade="all, delete-orphan")

class StationComment(Base):
    __tablename__ = "station_comments"

    id = Column(IdType, primary_key=True, index=True, autoincrement=True)
    post_id = Column(IdType, ForeignKey("station_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    author_name = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    # Relationships
    post = relationship("StationPost", back_populates="comments")
