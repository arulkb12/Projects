# -*- coding: utf-8 -*-
import asyncio
import json
import logging
import uuid
from datetime import datetime

import autogen
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session

from config.settings import settings
from db.chroma import get_store_collection, get_offer_collection, get_campaign_collection
from db.postgres import AsyncSessionLocal
from db.redis_client import set_job_status
from models.db_models import Store, Offer, Campaign, Submission
from services.email_service import gmail_service

from agents.intake_agent import create_intake_agent
from agents.validator_agent import create_validator_agent
from agents.updater_agent import create_updater_agent
from agents.email_agent import create_email_agent

logger = logging.getLogger(__name__)

# Synchronous SQLAlchemy engine for tool calls (AutoGen tools must be sync)
_sync_engine = None
_SyncSession = None


def _get_sync_session() -> Session:
    global _sync_engine, _SyncSession
    if _sync_engine is None:
        sync_dsn = settings.postgres_dsn.replace("+asyncpg", "")
        _sync_engine = create_engine(sync_dsn, echo=False)
        _SyncSession = sessionmaker(bind=_sync_engine)
    return _SyncSession()


# ── Tool definitions for LLM ───────────────────────────────────────────────────

TOOL_DEFINITIONS = [
    {
        "name": "upsert_store",
        "description": "Upsert a store record into PostgreSQL stores table",
        "parameters": {
            "type": "object",
            "properties": {
                "data": {"type": "object", "description": "Store data dict with all fields"}
            },
            "required": ["data"],
        },
    },
    {
        "name": "upsert_offer",
        "description": "Upsert an offer record into PostgreSQL offers table",
        "parameters": {
            "type": "object",
            "properties": {
                "data": {"type": "object", "description": "Offer data dict with all fields"}
            },
            "required": ["data"],
        },
    },
    {
        "name": "upsert_campaign",
        "description": "Upsert a campaign record into PostgreSQL campaigns table",
        "parameters": {
            "type": "object",
            "properties": {
                "data": {"type": "object", "description": "Campaign data dict with all fields"}
            },
            "required": ["data"],
        },
    },
    {
        "name": "embed_and_store",
        "description": "Upsert a document into a ChromaDB collection with embedding",
        "parameters": {
            "type": "object",
            "properties": {
                "collection": {"type": "string", "description": "Collection name: bodigimar_store_level | bodigimar_offer_product | bodigimar_campaign_brochure"},
                "doc_id": {"type": "string", "description": "Unique document ID"},
                "text": {"type": "string", "description": "Text content to embed"},
                "metadata": {"type": "object", "description": "Metadata dict"},
            },
            "required": ["collection", "doc_id", "text", "metadata"],
        },
    },
    {
        "name": "send_summary_email",
        "description": "Send a German summary email to the Bodigimar team via Gmail API",
        "parameters": {
            "type": "object",
            "properties": {
                "subject": {"type": "string", "description": "Email subject"},
                "body": {"type": "string", "description": "Email body in German"},
            },
            "required": ["subject", "body"],
        },
    },
]

UPDATER_TOOLS = TOOL_DEFINITIONS[:4]   # upsert_* + embed_and_store
EMAIL_TOOLS = TOOL_DEFINITIONS[4:]      # send_summary_email


# ── Sync tool implementations ──────────────────────────────────────────────────

def upsert_store(data: dict) -> dict:
    db = _get_sync_session()
    try:
        store_id = data.get("store_id") or f"STR-{uuid.uuid4().hex[:4].upper()}"
        data["store_id"] = store_id
        existing = db.get(Store, store_id)
        if existing:
            for k, v in data.items():
                if hasattr(existing, k):
                    setattr(existing, k, v)
            action = "updated"
        else:
            db.add(Store(**{k: v for k, v in data.items() if hasattr(Store, k)}))
            action = "created"
        db.commit()
        logger.info(f"[UpdaterAgent] Store {store_id} {action}")
        return {"success": True, "store_id": store_id, "action": action}
    except Exception as e:
        db.rollback()
        logger.error(f"[UpdaterAgent] upsert_store failed: {e}")
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def upsert_offer(data: dict) -> dict:
    db = _get_sync_session()
    try:
        angebot_id = data.get("angebot_id") or f"ANG-{uuid.uuid4().hex[:4].upper()}"
        data["angebot_id"] = angebot_id
        existing = db.get(Offer, angebot_id)
        if existing:
            for k, v in data.items():
                if hasattr(existing, k):
                    setattr(existing, k, v)
            action = "updated"
        else:
            db.add(Offer(**{k: v for k, v in data.items() if hasattr(Offer, k)}))
            action = "created"
        db.commit()
        logger.info(f"[UpdaterAgent] Offer {angebot_id} {action}")
        return {"success": True, "angebot_id": angebot_id, "action": action}
    except Exception as e:
        db.rollback()
        logger.error(f"[UpdaterAgent] upsert_offer failed: {e}")
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def upsert_campaign(data: dict) -> dict:
    db = _get_sync_session()
    try:
        kampagne_id = data.get("kampagne_id") or f"KMP-{uuid.uuid4().hex[:4].upper()}"
        data["kampagne_id"] = kampagne_id
        existing = db.get(Campaign, kampagne_id)
        if existing:
            for k, v in data.items():
                if hasattr(existing, k):
                    setattr(existing, k, v)
            action = "updated"
        else:
            db.add(Campaign(**{k: v for k, v in data.items() if hasattr(Campaign, k)}))
            action = "created"
        db.commit()
        logger.info(f"[UpdaterAgent] Campaign {kampagne_id} {action}")
        return {"success": True, "kampagne_id": kampagne_id, "action": action}
    except Exception as e:
        db.rollback()
        logger.error(f"[UpdaterAgent] upsert_campaign failed: {e}")
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def embed_and_store(collection: str, doc_id: str, text: str, metadata: dict) -> bool:
    try:
        if collection == "bodigimar_store_level":
            col = get_store_collection()
        elif collection == "bodigimar_offer_product":
            col = get_offer_collection()
        else:
            col = get_campaign_collection()
        safe_meta = {k: str(v) for k, v in metadata.items() if v is not None}
        col.upsert(ids=[str(doc_id)], documents=[text], metadatas=[safe_meta])
        logger.info(f"[UpdaterAgent] Embedded {doc_id} into {collection}")
        return True
    except Exception as e:
        logger.error(f"[UpdaterAgent] embed_and_store failed: {e}")
        return False


def send_summary_email(subject: str, body: str) -> bool:
    try:
        result = gmail_service.send_email(subject, body, settings.GMAIL_RECIPIENT)
        logger.info(f"[EmailAgent] Email sent: {subject}")
        return result
    except Exception as e:
        logger.error(f"[EmailAgent] send_summary_email failed: {e}")
        return False


FUNCTION_MAP = {
    "upsert_store": upsert_store,
    "upsert_offer": upsert_offer,
    "upsert_campaign": upsert_campaign,
    "embed_and_store": embed_and_store,
    "send_summary_email": send_summary_email,
}


# ── Agent Runner ───────────────────────────────────────────────────────────────

class AgentRunner:

    async def run_submission_pipeline(
        self,
        submission_type: str,
        data: dict,
        job_id: str,
        redis_client=None,
    ) -> dict:
        loop = asyncio.get_event_loop()

        if redis_client:
            await set_job_status(redis_client, job_id, "processing_intake")

        base_llm_config = {
            "config_list": [
                {"model": settings.OPENAI_MODEL, "api_key": settings.OPENAI_API_KEY}
            ],
            "temperature": 0.1,
            "timeout": 120,
        }

        updater_llm_config = {**base_llm_config, "functions": UPDATER_TOOLS}
        email_llm_config = {**base_llm_config, "functions": EMAIL_TOOLS}

        initial_message = json.dumps(
            {
                "task": "Process retail data submission",
                "submission_type": submission_type,
                "job_id": job_id,
                "data": data,
                "instructions": (
                    "Step 1 - IntakeAgent: Parse and structure the data. "
                    "Step 2 - ValidatorAgent: Validate the parsed data. "
                    "Step 3 - UpdaterAgent: If valid, call upsert tool then embed_and_store. "
                    "Step 4 - EmailAgent: Call send_summary_email with a German summary."
                ),
            },
            ensure_ascii=False,
            indent=2,
        )

        user_proxy = autogen.UserProxyAgent(
            name="UserProxy",
            human_input_mode="NEVER",
            max_consecutive_auto_reply=12,
            code_execution_config=False,
            function_map=FUNCTION_MAP,
        )

        intake_agent = create_intake_agent(base_llm_config)
        validator_agent = create_validator_agent(base_llm_config)
        updater_agent = create_updater_agent(updater_llm_config)
        email_agent = create_email_agent(email_llm_config)

        groupchat = autogen.GroupChat(
            agents=[user_proxy, intake_agent, validator_agent, updater_agent, email_agent],
            messages=[],
            max_round=16,
        )
        manager = autogen.GroupChatManager(
            groupchat=groupchat,
            llm_config=base_llm_config,
        )

        if redis_client:
            await set_job_status(redis_client, job_id, "processing_validation")

        try:
            await loop.run_in_executor(
                None,
                lambda: user_proxy.initiate_chat(manager, message=initial_message),
            )
        except Exception as e:
            logger.error(f"[AgentRunner] Chat failed: {e}")
            if redis_client:
                await set_job_status(redis_client, job_id, "failed")
            await self._update_submission(job_id, "failed", None, str(e), str(e), False)
            return {"status": "failed", "error": str(e)}

        chat_log = json.dumps(groupchat.messages, ensure_ascii=False)
        validation_report = self._extract_json_from_log(groupchat.messages, "is_valid")
        email_sent = self._extract_email_status(groupchat.messages)

        if redis_client:
            await set_job_status(redis_client, job_id, "completed")

        await self._update_submission(job_id, "completed", validation_report, chat_log, None, email_sent)

        return {
            "status": "completed",
            "validation_report": validation_report,
            "email_sent": email_sent,
            "records_updated": 1,
        }

    def _extract_json_from_log(self, messages: list, key: str) -> dict | None:
        for msg in reversed(messages):
            content = msg.get("content", "") or ""
            if isinstance(content, str) and key in content:
                try:
                    start = content.find("{")
                    end = content.rfind("}") + 1
                    if start >= 0 and end > start:
                        return json.loads(content[start:end])
                except Exception:
                    pass
        return None

    def _extract_email_status(self, messages: list) -> bool:
        for msg in reversed(messages):
            # Check function/tool result messages from send_summary_email
            if msg.get("name") == "send_summary_email":
                content = msg.get("content", "") or ""
                if content.strip() in ("True", "true"):
                    return True
                if content.strip() in ("False", "false"):
                    return False
            # Also check for JSON {"email_sent": ...} in assistant messages
            content = msg.get("content", "") or ""
            if isinstance(content, str) and "email_sent" in content:
                try:
                    start = content.find("{")
                    end = content.rfind("}") + 1
                    if start >= 0 and end > start:
                        result = json.loads(content[start:end])
                        return result.get("email_sent", False)
                except Exception:
                    pass
        return False

    async def _update_submission(
        self,
        job_id: str,
        status: str,
        validation_report: dict | None,
        agent_log: str,
        error_message: str | None,
        email_sent: bool,
    ) -> None:
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select
            result = await db.execute(
                select(Submission).where(Submission.job_id == job_id)
            )
            submission = result.scalar_one_or_none()
            if submission:
                submission.status = status
                submission.validation_report = validation_report
                submission.agent_log = agent_log
                submission.error_message = error_message
                submission.email_sent = email_sent
                await db.commit()


agent_runner = AgentRunner()
