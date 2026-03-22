# -*- coding: utf-8 -*-
import logging
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

from config.settings import settings

logger = logging.getLogger(__name__)

_client = None
_embedding_fn = None

STORE_COLLECTION = "bodigimar_store_level"
OFFER_COLLECTION = "bodigimar_offer_product"
CAMPAIGN_COLLECTION = "bodigimar_campaign_brochure"


def _get_embedding_fn():
    global _embedding_fn
    if _embedding_fn is None:
        _embedding_fn = OpenAIEmbeddingFunction(
            api_key=settings.OPENAI_API_KEY,
            model_name=settings.OPENAI_EMBEDDING_MODEL,
        )
    return _embedding_fn


def get_chroma_client() -> chromadb.HttpClient:
    global _client
    if _client is None:
        try:
            _client = chromadb.HttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT,
            )
            _client.heartbeat()
            logger.info("[ChromaDB] Connected successfully.")
        except Exception as e:
            logger.error(f"[ChromaDB] Connection failed: {e}")
            raise
    return _client


def get_store_collection():
    try:
        client = get_chroma_client()
        return client.get_or_create_collection(
            name=STORE_COLLECTION,
            embedding_function=_get_embedding_fn(),
            metadata={"description": "Store address and geo data vectors"},
        )
    except Exception as e:
        logger.error(f"[ChromaDB] Failed to get store collection: {e}")
        raise


def get_offer_collection():
    try:
        client = get_chroma_client()
        return client.get_or_create_collection(
            name=OFFER_COLLECTION,
            embedding_function=_get_embedding_fn(),
            metadata={"description": "Product offer and pricing vectors"},
        )
    except Exception as e:
        logger.error(f"[ChromaDB] Failed to get offer collection: {e}")
        raise


def get_campaign_collection():
    try:
        client = get_chroma_client()
        return client.get_or_create_collection(
            name=CAMPAIGN_COLLECTION,
            embedding_function=_get_embedding_fn(),
            metadata={"description": "Campaign and brochure vectors"},
        )
    except Exception as e:
        logger.error(f"[ChromaDB] Failed to get campaign collection: {e}")
        raise
