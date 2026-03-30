from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, Enum, BigInteger, JSON, Numeric, Text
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


class GameRead(Base):
    __tablename__ = "game_reads"

    id = Column(BigInteger, primary_key=True, autoincrement=True)

    user_id = Column(BigInteger)
    game_id = Column(BigInteger)

    current_balance = Column(Numeric(12, 2), nullable=True)

    status = Column(
        Enum('pending', 'failed', 'success', name='status_enum'),
        default='pending'
    )

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GameRedeem(Base):
    __tablename__ = "game_redeems"

    id = Column(BigInteger, primary_key=True, autoincrement=True)

    user_id = Column(BigInteger)
    game_id = Column(BigInteger)

    requested_amount = Column(BigInteger)
    redeemed_amount = Column(BigInteger, nullable=True)

    status = Column(
        Enum('pending', 'approved', 'rejected', 'success', 'failed', name='status_enum'),
        default='pending'
    )

    last_recharge_type = Column(
        Enum('recharge', 'freeplay', name='last_recharge_type'),
    )

    last_recharge_amount = Column(BigInteger)
    last_recharge_bonus = Column(BigInteger)

    game_balance_at_request = Column(Numeric(12, 2))

    min_limit = Column(BigInteger)
    max_limit = Column(BigInteger)

    admin_notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GameResetPassword(Base):
    __tablename__ = "game_reset_passwords"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger)
    game_id = Column(BigInteger)

    status = Column(
        Enum('pending', 'success', 'failed', name='status_enum'),
        default='pending'
    )

    old_password = Column(String, nullable=True)
    new_password = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
