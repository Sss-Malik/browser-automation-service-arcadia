"""
FastAPI routes. Each endpoint validates input, enqueues an arq job,
and returns the job ID immediately.
"""

from fastapi import APIRouter, Request, Depends
from arq.jobs import Job, JobStatus

from app.api.schemas import (
    CreateRequest,
    RechargeRequest,
    WithdrawRequest,
    ResetPasswordRequest,
    FreeplayRequest,
    TaskResponse,
    ReadAccountRequest,
    TaskResultResponse,
)
from app.api.dependencies import validate_backend_name
from app.core.auth import verify_request_signature
router = APIRouter()

# Map arq JobStatus to simple string status for the API response
_STATUS_MAP = {
    JobStatus.deferred: "queued",
    JobStatus.queued: "queued",
    JobStatus.in_progress: "in_progress",
    JobStatus.complete: "complete",
    JobStatus.not_found: "not_found",
}


# ── Action Endpoints ────────────────────────────────────────────

@router.post("/create", response_model=TaskResponse, dependencies=[Depends(verify_request_signature)])
async def create_accounts(req: CreateRequest, request: Request):
    validate_backend_name(req.backend_name)
    job = await request.app.state.arq_pool.enqueue_job(
        "create_task",
        req.backend_name, req.number_of_accounts, req.full_name, req.user_id,
        _queue_name=req.backend_name,
    )
    return TaskResponse(task_id=job.job_id)


@router.post("/recharge", response_model=TaskResponse, dependencies=[Depends(verify_request_signature)])
async def recharge_account(req: RechargeRequest, request: Request):
    validate_backend_name(req.backend_name)
    job = await request.app.state.arq_pool.enqueue_job(
        "recharge_task",
        req.backend_name, req.username, req.user_id, req.amount, req.transaction_id,
        _queue_name=req.backend_name,
    )
    return TaskResponse(task_id=job.job_id)


@router.post("/withdraw", response_model=TaskResponse, dependencies=[Depends(verify_request_signature)])
async def withdraw_account(req: WithdrawRequest, request: Request):
    validate_backend_name(req.backend_name)
    job = await request.app.state.arq_pool.enqueue_job(
        "withdraw_task",
        req.backend_name, req.username, req.amount, req.user_id, req.redeem_id,
        _queue_name=req.backend_name,
    )
    return TaskResponse(task_id=job.job_id)


@router.post("/reset-password", response_model=TaskResponse, dependencies=[Depends(verify_request_signature)])
async def reset_password(req: ResetPasswordRequest, request: Request):
    validate_backend_name(req.backend_name)
    job = await request.app.state.arq_pool.enqueue_job(
        "reset_password_task",
        req.backend_name, req.username, req.user_id, req.reset_password_id,
        _queue_name=req.backend_name,
    )
    return TaskResponse(task_id=job.job_id)

@router.post("/read", response_model=TaskResponse, dependencies=[Depends(verify_request_signature)])
async def reset_password(req: ReadAccountRequest, request: Request):
    validate_backend_name(req.backend_name)
    job = await request.app.state.arq_pool.enqueue_job(
        "read_task",
        req.backend_name, req.username, req.user_id, req.read_id,
        _queue_name=req.backend_name,
    )
    return TaskResponse(task_id=job.job_id)


@router.post("/freeplay", response_model=TaskResponse, dependencies=[Depends(verify_request_signature)])
async def freeplay(req: FreeplayRequest, request: Request):
    validate_backend_name(req.backend_name)
    job = await request.app.state.arq_pool.enqueue_job(
        "freeplay_task",
        req.backend_name, req.username, req.amount, req.user_id, req.freeplay_id,
        _queue_name=req.backend_name,
    )
    return TaskResponse(task_id=job.job_id)


# ── Task Status ─────────────────────────────────────────────────

@router.get("/task/{task_id}", response_model=TaskResultResponse)
async def get_task_result(task_id: str, request: Request):
    """Poll for the result of a previously enqueued job."""
    job = Job(task_id, redis=request.app.state.arq_pool)
    status = await job.status()

    if status == JobStatus.not_found:
        return TaskResultResponse(task_id=task_id, status="not_found")

    if status != JobStatus.complete:
        return TaskResultResponse(
            task_id=task_id,
            status=_STATUS_MAP.get(status, "unknown"),
        )

    info = await job.info()
    result = info.result if info.success else {"error": str(info.result)}
    return TaskResultResponse(
        task_id=task_id,
        status="complete",
        result=result,
    )
