from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, UniqueConstraint, func
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine("sqlite:///./petradar.db", echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, future=True)
Base = declarative_base()

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True)
    source = Column(String(50), index=True)
    source_id = Column(String(200), index=True)
    title = Column(Text, nullable=False)
    url = Column(Text, nullable=False)
    image = Column(Text, nullable=True)
    species = Column(String(50), index=True)
    status = Column(String(50), index=True)  # lost|found|unknown
    location_text = Column(Text, nullable=True)
    lat = Column(Float, nullable=True, index=True)
    lon = Column(Float, nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    post_time = Column(DateTime(timezone=True), index=True)
    __table_args__ = (UniqueConstraint('source', 'source_id', name='uq_source_sourceid'),)

def init_db():
    Base.metadata.create_all(bind=engine)
