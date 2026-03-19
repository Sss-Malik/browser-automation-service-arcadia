from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, Enum, BigInteger
from app.db.session import Base
from datetime import datetime
from zoneinfo import ZoneInfo

def now_karachi():
    return datetime.now(ZoneInfo("Asia/Karachi"))

class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    login_url = Column(String(255), nullable=True)
    backend_url = Column(String(255), nullable=True)
    game_url = Column(String(255), nullable=False)
    username = Column(String(255), nullable=True)
    password = Column(String(255), nullable=True)
    thumbnail = Column(String(255), nullable=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=now_karachi)
    updated_at = Column(DateTime, default=now_karachi, onupdate=now_karachi)
