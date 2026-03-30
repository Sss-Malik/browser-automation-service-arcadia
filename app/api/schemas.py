"""
Pydantic request/response schemas for all API endpoints.
"""

from pydantic import BaseModel, Field

# ── Request Models ──────────────────────────────────────────────

class CreateRequest(BaseModel):
    user_id: int = Field(..., example=1)
    backend_name: str = Field(..., examples=["orionstars"])
    full_name: str = Field(..., examples=["John Doe"])
    number_of_accounts: int = Field(default=1, ge=1, le=1)


class RechargeRequest(BaseModel):
    user_id: int = Field(..., example=1)
    backend_name: str = Field(..., examples=["orionstars"])
    username: str = Field(..., examples=["abc123"])
    amount: int = Field(..., gt=0, examples=[5])
    transaction_id: str = Field(..., example=["3f22ec24-ce10-4413-93ae-54550dda819e"])


class WithdrawRequest(BaseModel):
    user_id: int = Field(..., example=1)
    backend_name: str = Field(..., examples=["orionstars"])
    username: str = Field(..., examples=["abc123"])
    amount: int = Field(..., gt=0, examples=[5])
    redeem_id: int


class ResetPasswordRequest(BaseModel):
    user_id: int = Field(..., example=1)
    backend_name: str = Field(..., examples=["orionstars"])
    username: str = Field(..., examples=["abc123"])
    reset_password_id: int = Field(..., example=1)

class ReadAccountRequest(BaseModel):
    user_id: int = Field(..., example=1)
    backend_name: str = Field(..., examples=["orionstars"])
    username: str = Field(..., examples=["abc123"])
    read_id: int



class FreeplayRequest(BaseModel):
    user_id: int = Field(..., example=1)
    backend_name: str = Field(..., examples=["orionstars"])
    username: str = Field(..., examples=["abc123"])
    amount: int = Field(..., gt=0, examples=[5])
    freeplay_id: int = Field(..., example=1)


# ── Response Models ─────────────────────────────────────────────

class TaskResponse(BaseModel):
    """Returned immediately when a task is enqueued."""
    task_id: str
    status: str = "queued"


class TaskResultResponse(BaseModel):
    """Returned when polling for a task result."""
    task_id: str
    status: str
    result: dict | None = None
