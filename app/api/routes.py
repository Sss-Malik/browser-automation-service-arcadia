"""
FastAPI routes. Each endpoint validates input, enqueues a Celery task,
and returns the task ID immediately.
"""

from fastapi import APIRouter, HTTPException
from celery.result import AsyncResult

from app.api.schemas import (
    CreateRequest,
    RechargeRequest,
    WithdrawRequest,
    ResetPasswordRequest,
    FreeplayRequest,
    TaskResponse,
    TaskResultResponse,
)
from app.api.dependencies import validate_backend_name
from app.tasks.create import create_task
from app.tasks.recharge import recharge_task
from app.tasks.withdraw import withdraw_task
from app.tasks.reset_password import reset_password_task
from app.tasks.freeplay import freeplay_task

router = APIRouter()


# ── Action Endpoints ────────────────────────────────────────────

@router.post("/create", response_model=TaskResponse)
async def create_accounts(req: CreateRequest):
    validate_backend_name(req.backend_name)
    result = create_task.apply_async(
        args=[req.backend_name, req.number_of_accounts],
        queue=req.backend_name,
    )
    return TaskResponse(task_id=result.id)


@router.post("/recharge", response_model=TaskResponse)
async def recharge_account(req: RechargeRequest):
    validate_backend_name(req.backend_name)
    result = recharge_task.apply_async(
        args=[req.backend_name, req.username, req.amount],
        queue=req.backend_name,
    )
    return TaskResponse(task_id=result.id)


@router.post("/withdraw", response_model=TaskResponse)
async def withdraw_account(req: WithdrawRequest):
    validate_backend_name(req.backend_name)
    result = withdraw_task.apply_async(
        args=[req.backend_name, req.username, req.amount],
        queue=req.backend_name,
    )
    return TaskResponse(task_id=result.id)


@router.post("/reset-password", response_model=TaskResponse)
async def reset_password(req: ResetPasswordRequest):
    validate_backend_name(req.backend_name)
    result = reset_password_task.apply_async(
        args=[req.backend_name, req.username],
        queue=req.backend_name,
    )
    return TaskResponse(task_id=result.id)


@router.post("/freeplay", response_model=TaskResponse)
async def freeplay(req: FreeplayRequest):
    validate_backend_name(req.backend_name)
    result = freeplay_task.apply_async(
        args=[req.backend_name, req.username, req.amount],
        queue=req.backend_name,
    )
    return TaskResponse(task_id=result.id)


# ── Task Status ─────────────────────────────────────────────────

@router.get("/task/{task_id}", response_model=TaskResultResponse)
async def get_task_result(task_id: str):
    """Poll for the result of a previously enqueued task."""
    result = AsyncResult(task_id)
    response = TaskResultResponse(
        task_id=task_id,
        status=result.status,
        result=result.result if result.ready() else None,
    )
    return response
