# -*- coding: utf-8 -*-
import uuid
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from agents.agent_runner import agent_runner
from db.postgres import get_db
from db.redis_client import get_redis, set_job_status
from models.db_models import Campaign, Submission
from models.schemas import (
    CampaignCreate,
    CampaignResponse,
    CampaignUpdate,
    PaginatedResponse,
)

router = APIRouter(tags=["campaigns"])


@router.get("/campaigns", response_model=PaginatedResponse[CampaignResponse])
async def list_campaigns(
    page: int = 1,
    limit: int = 20,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Campaign)
    count_query = select(func.count()).select_from(Campaign)
    if status:
        query = query.where(Campaign.status == status)
        count_query = count_query.where(Campaign.status == status)

    total = (await db.execute(count_query)).scalar()
    offset = (page - 1) * limit
    result = await db.execute(query.offset(offset).limit(limit))
    campaigns = result.scalars().all()
    return PaginatedResponse(items=campaigns, total=total, page=page, limit=limit)


@router.get("/campaigns/{kampagne_id}", response_model=CampaignResponse)
async def get_campaign(kampagne_id: str, db: AsyncSession = Depends(get_db)):
    campaign = await db.get(Campaign, kampagne_id)
    if not campaign:
        raise HTTPException(status_code=404, detail=f"Campaign {kampagne_id} not found")
    return campaign


@router.post("/campaigns/submit")
async def submit_campaign(
    data: CampaignCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    job_id = str(uuid.uuid4())

    submission = Submission(
        job_id=job_id,
        submission_type="campaign",
        retailer_name=data.retailer_name,
        status="pending",
        submitted_data=data.model_dump(),
    )
    db.add(submission)
    await db.commit()

    await set_job_status(redis, job_id, "pending")

    background_tasks.add_task(
        agent_runner.run_submission_pipeline,
        submission_type="campaign",
        data=data.model_dump(),
        job_id=job_id,
        redis_client=redis,
    )

    return {
        "job_id": job_id,
        "status": "pending",
        "message": "Submission received. Processing started.",
    }


@router.put("/campaigns/{kampagne_id}", response_model=CampaignResponse)
async def update_campaign(
    kampagne_id: str,
    data: CampaignUpdate,
    db: AsyncSession = Depends(get_db),
):
    campaign = await db.get(Campaign, kampagne_id)
    if not campaign:
        raise HTTPException(status_code=404, detail=f"Campaign {kampagne_id} not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(campaign, key, value)
    await db.commit()
    await db.refresh(campaign)
    return campaign
