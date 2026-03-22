# -*- coding: utf-8 -*-
import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config.settings import settings
from db.postgres import init_db, AsyncSessionLocal
from db.redis_client import get_job_status
from models.schemas import HealthResponse, JobStatusResponse
from routes import auth, store, offer, campaign, submissions
from services.data_loader import data_loader_service

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL, "INFO"))
logger = logging.getLogger(__name__)

MASTER_DATA_PATH = "data/Bodigimar_Retailer_Master_Data_DE.xlsx"


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Bodigimar Retail Portal API...")
    await init_db()

    try:
        async with AsyncSessionLocal() as db:
            await data_loader_service.load_master_data(MASTER_DATA_PATH, db)
    except Exception as e:
        logger.warning(f"[Startup] Data loader skipped: {e}")

    logger.info("Bodigimar Retail Portal API started successfully")
    yield
    logger.info("Shutting down Bodigimar Retail Portal API...")


app = FastAPI(
    title="Bodigimar Retail Portal API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(store.router, prefix="/api")
app.include_router(offer.router, prefix="/api")
app.include_router(campaign.router, prefix="/api")
app.include_router(submissions.router, prefix="/api")
app.include_router(auth.router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    from db.postgres import engine
    from db.chroma import get_chroma_client
    import redis.asyncio as aioredis

    postgres_status = "ok"
    chroma_status = "ok"
    redis_status = "ok"

    try:
        async with engine.connect() as conn:
            await conn.execute(__import__("sqlalchemy").text("SELECT 1"))
    except Exception as e:
        postgres_status = f"error: {e}"

    try:
        client = get_chroma_client()
        client.heartbeat()
    except Exception as e:
        chroma_status = f"error: {e}"

    try:
        r = aioredis.from_url(settings.redis_url, decode_responses=True)
        await r.ping()
        await r.aclose()
    except Exception as e:
        redis_status = f"error: {e}"

    overall = "ok" if all(
        s == "ok" for s in [postgres_status, chroma_status, redis_status]
    ) else "degraded"

    return HealthResponse(
        status=overall,
        postgres=postgres_status,
        chromadb=chroma_status,
        redis=redis_status,
        timestamp=datetime.utcnow(),
    )


@app.get("/api/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job(job_id: str):
    import redis.asyncio as aioredis

    r = aioredis.from_url(settings.redis_url, decode_responses=True)
    try:
        status = await get_job_status(r, job_id)
        if status is None:
            async with AsyncSessionLocal() as db:
                from sqlalchemy import select
                from models.db_models import Submission
                result = await db.execute(
                    select(Submission).where(Submission.job_id == job_id)
                )
                submission = result.scalar_one_or_none()
                if submission:
                    return JobStatusResponse(
                        job_id=job_id,
                        status=submission.status,
                        agent_log=submission.agent_log,
                        email_sent=submission.email_sent,
                        created_at=submission.created_at,
                    )
            return JSONResponse(status_code=404, content={"detail": f"Job {job_id} not found"})

        return JobStatusResponse(job_id=job_id, status=status)
    finally:
        await r.aclose()


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(status_code=404, content={"detail": "Resource not found"})


@app.exception_handler(422)
async def validation_error_handler(request: Request, exc):
    return JSONResponse(status_code=422, content={"detail": "Validation error", "errors": str(exc)})


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
