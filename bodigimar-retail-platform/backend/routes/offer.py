# -*- coding: utf-8 -*-
import uuid
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from agents.agent_runner import agent_runner
from db.postgres import get_db
from db.redis_client import get_redis, set_job_status
from models.db_models import Offer, Submission
from models.schemas import (
    OfferCreate,
    OfferResponse,
    OfferUpdate,
    PaginatedResponse,
)

router = APIRouter(tags=["offers"])


@router.get("/offers", response_model=PaginatedResponse[OfferResponse])
async def list_offers(
    page: int = 1,
    limit: int = 20,
    store_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Offer)
    count_query = select(func.count()).select_from(Offer)
    if store_id:
        query = query.where(Offer.store_id == store_id)
        count_query = count_query.where(Offer.store_id == store_id)

    total = (await db.execute(count_query)).scalar()
    offset = (page - 1) * limit
    result = await db.execute(query.offset(offset).limit(limit))
    offers = result.scalars().all()
    return PaginatedResponse(items=offers, total=total, page=page, limit=limit)


@router.get("/offers/{angebot_id}", response_model=OfferResponse)
async def get_offer(angebot_id: str, db: AsyncSession = Depends(get_db)):
    offer = await db.get(Offer, angebot_id)
    if not offer:
        raise HTTPException(status_code=404, detail=f"Offer {angebot_id} not found")
    return offer


@router.post("/offers/submit")
async def submit_offer(
    data: OfferCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    job_id = str(uuid.uuid4())

    submission = Submission(
        job_id=job_id,
        submission_type="offer",
        retailer_name=data.retailer_name,
        status="pending",
        submitted_data=data.model_dump(),
    )
    db.add(submission)
    await db.commit()

    await set_job_status(redis, job_id, "pending")

    background_tasks.add_task(
        agent_runner.run_submission_pipeline,
        submission_type="offer",
        data=data.model_dump(),
        job_id=job_id,
        redis_client=redis,
    )

    return {
        "job_id": job_id,
        "status": "pending",
        "message": "Submission received. Processing started.",
    }


@router.put("/offers/{angebot_id}", response_model=OfferResponse)
async def update_offer(
    angebot_id: str,
    data: OfferUpdate,
    db: AsyncSession = Depends(get_db),
):
    offer = await db.get(Offer, angebot_id)
    if not offer:
        raise HTTPException(status_code=404, detail=f"Offer {angebot_id} not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(offer, key, value)
    await db.commit()
    await db.refresh(offer)
    return offer
