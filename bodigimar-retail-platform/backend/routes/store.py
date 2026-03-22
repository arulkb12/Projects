# -*- coding: utf-8 -*-
import uuid
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from agents.agent_runner import agent_runner
from db.postgres import get_db
from db.redis_client import get_redis, set_job_status
from models.db_models import Store, Submission
from models.schemas import (
    StoreCreate,
    StoreResponse,
    StoreUpdate,
    PaginatedResponse,
)

router = APIRouter(tags=["stores"])


@router.get("/stores", response_model=PaginatedResponse[StoreResponse])
async def list_stores(
    page: int = 1,
    limit: int = 20,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Store)
    count_query = select(func.count()).select_from(Store)
    if status:
        query = query.where(Store.status == status)
        count_query = count_query.where(Store.status == status)

    total = (await db.execute(count_query)).scalar()
    offset = (page - 1) * limit
    result = await db.execute(query.offset(offset).limit(limit))
    stores = result.scalars().all()
    return PaginatedResponse(items=stores, total=total, page=page, limit=limit)


@router.get("/stores/{store_id}", response_model=StoreResponse)
async def get_store(store_id: str, db: AsyncSession = Depends(get_db)):
    store = await db.get(Store, store_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Store {store_id} not found")
    return store


@router.post("/stores/submit")
async def submit_store(
    data: StoreCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    job_id = str(uuid.uuid4())

    submission = Submission(
        job_id=job_id,
        submission_type="store",
        retailer_name=data.retailer_name,
        status="pending",
        submitted_data=data.model_dump(),
    )
    db.add(submission)
    await db.commit()

    await set_job_status(redis, job_id, "pending")

    background_tasks.add_task(
        agent_runner.run_submission_pipeline,
        submission_type="store",
        data=data.model_dump(),
        job_id=job_id,
        redis_client=redis,
    )

    return {
        "job_id": job_id,
        "status": "pending",
        "message": "Submission received. Processing started.",
    }


@router.put("/stores/{store_id}", response_model=StoreResponse)
async def update_store(
    store_id: str,
    data: StoreUpdate,
    db: AsyncSession = Depends(get_db),
):
    store = await db.get(Store, store_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Store {store_id} not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(store, key, value)
    await db.commit()
    await db.refresh(store)
    return store


@router.delete("/stores/{store_id}")
async def delete_store(store_id: str, db: AsyncSession = Depends(get_db)):
    store = await db.get(Store, store_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Store {store_id} not found")
    store.status = "Inaktiv"
    await db.commit()
    return {"message": f"Store {store_id} set to Inaktiv"}
