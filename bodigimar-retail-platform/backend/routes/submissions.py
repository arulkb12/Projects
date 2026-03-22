# -*- coding: utf-8 -*-
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from db.postgres import get_db
from models.db_models import Submission
from models.schemas import SubmissionResponse, PaginatedResponse

router = APIRouter(tags=["submissions"])


@router.get("/submissions", response_model=PaginatedResponse[SubmissionResponse])
async def list_submissions(
    page: int = 1,
    limit: int = 20,
    submission_type: Optional[str] = None,
    status: Optional[str] = None,
    retailer_name: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Submission).order_by(Submission.created_at.desc())
    count_query = select(func.count()).select_from(Submission)

    if submission_type:
        query = query.where(Submission.submission_type == submission_type)
        count_query = count_query.where(Submission.submission_type == submission_type)
    if status:
        query = query.where(Submission.status == status)
        count_query = count_query.where(Submission.status == status)
    if retailer_name:
        query = query.where(Submission.retailer_name.ilike(f"%{retailer_name}%"))
        count_query = count_query.where(Submission.retailer_name.ilike(f"%{retailer_name}%"))

    total = (await db.execute(count_query)).scalar()
    offset = (page - 1) * limit
    result = await db.execute(query.offset(offset).limit(limit))
    submissions = result.scalars().all()

    return PaginatedResponse(items=submissions, total=total, page=page, limit=limit)
