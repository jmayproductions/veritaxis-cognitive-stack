from __future__ import annotations

from sqlalchemy import Column, DateTime, Integer, String, Text, Float, create_engine, func
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./osint_events.db"

engine = create_engine(
  DATABASE_URL,
  connect_args={"check_same_thread": False},
  future=True,
  echo=False
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


class EventNode(Base):
  __tablename__ = "event_nodes"

  id = Column(String, primary_key=True, index=True)
  title = Column(String(200), nullable=False, index=True)
  summary = Column(Text, nullable=True)
  timestamp = Column(DateTime(timezone=True), nullable=True)
  location_lat = Column(Float, nullable=True)
  location_lon = Column(Float, nullable=True)
  confidence = Column(Float, default=0.5)
  tags = Column(Text, nullable=True)  # JSON string of tag array
  links = Column(Text, nullable=True)  # JSON string of links array
  media_files = Column(Text, nullable=True)  # JSON string of file paths
  position_x = Column(Float, default=0.0)
  position_y = Column(Float, default=0.0)
  created_at = Column(DateTime(timezone=True), server_default=func.now())
  updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Graph(Base):
  __tablename__ = "graphs"

  id = Column(Integer, primary_key=True, index=True)
  name = Column(String(100), nullable=False, index=True)
  description = Column(String(255), nullable=True)
  json_data = Column(Text, nullable=False)
  created_at = Column(DateTime(timezone=True), server_default=func.now())
  updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


def init_db() -> None:
  Base.metadata.create_all(bind=engine)