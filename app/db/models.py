from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, Enum, BigInteger, JSON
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


class FreePlay(Base):
    __tablename__ = 'freeplays'

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Keeping IDs as plain integers (no foreign key constraints)
    user_id = Column(Integer, nullable=False)
    game_id = Column(Integer, nullable=True)

    source = Column(
        Enum('signup', 'referral', 'spin', 'manual', name='source_enum'),
        nullable=False
    )

    status = Column(
        Enum('pending', 'failed', 'success', 'in-progress', name='status_enum'),
        nullable=False,
        default='pending'
    )

    amount = Column(BigInteger, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GameRecharge(Base):
    __tablename__ = "game_recharges"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    wallet_transaction_id = Column(String(255))

    user_id = Column(BigInteger)
    game_id = Column(BigInteger)

    type = Column(Enum('recharge', 'freeplay', name='game_recharge_type'), nullable=False, default='recharge')

    original_amount = Column(BigInteger)
    bonus_amount = Column(BigInteger, default=0)
    bonus_type = Column(String, default="regular")

    game_recharge_metadata = Column("metadata", JSON, nullable=True)

    final_requested_amount = Column(BigInteger)

    status = Column(Enum('pending', 'failed', 'success', name='status_enum'), nullable=False, default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)