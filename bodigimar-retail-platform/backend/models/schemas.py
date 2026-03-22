# -*- coding: utf-8 -*-
from datetime import datetime
from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


# ── Store Schemas ──────────────────────────────────────────────────────────────

class StoreCreate(BaseModel):
    store_id: Optional[str] = None
    retailer_name: str
    brand_name: str
    store_name: str
    strasse: str
    stadt: str
    postleitzahl: str
    bundesland: str
    gps_breitengrad: Optional[float] = None
    gps_laengengrad: Optional[float] = None
    oeffnungszeiten: Optional[str] = None
    telefonnummer: Optional[str] = None
    store_kategorie: Optional[str] = None
    store_format: Optional[str] = None
    einzugsgebiet_km: Optional[int] = None
    store_groesse: Optional[str] = None
    status: Optional[str] = "Aktiv"


class StoreUpdate(BaseModel):
    retailer_name: Optional[str] = None
    brand_name: Optional[str] = None
    store_name: Optional[str] = None
    strasse: Optional[str] = None
    stadt: Optional[str] = None
    postleitzahl: Optional[str] = None
    bundesland: Optional[str] = None
    gps_breitengrad: Optional[float] = None
    gps_laengengrad: Optional[float] = None
    oeffnungszeiten: Optional[str] = None
    telefonnummer: Optional[str] = None
    store_kategorie: Optional[str] = None
    store_format: Optional[str] = None
    einzugsgebiet_km: Optional[int] = None
    store_groesse: Optional[str] = None
    status: Optional[str] = None


class StoreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    store_id: str
    retailer_name: str
    brand_name: str
    store_name: str
    strasse: str
    stadt: str
    postleitzahl: str
    bundesland: str
    gps_breitengrad: Optional[float] = None
    gps_laengengrad: Optional[float] = None
    oeffnungszeiten: Optional[str] = None
    telefonnummer: Optional[str] = None
    store_kategorie: Optional[str] = None
    store_format: Optional[str] = None
    einzugsgebiet_km: Optional[int] = None
    store_groesse: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ── Offer Schemas ──────────────────────────────────────────────────────────────

class OfferCreate(BaseModel):
    angebot_id: Optional[str] = None
    store_id: Optional[str] = None
    retailer_name: str
    brand_name: str
    angebot_titel: str
    produktname: str
    produktbeschreibung: Optional[str] = None
    hauptkategorie: Optional[str] = None
    unterkategorie: Optional[str] = None
    regulaerer_preis: Optional[float] = None
    rabattierter_preis: Optional[float] = None
    rabatt_prozent: Optional[str] = None
    gueltig_von: Optional[str] = None
    gueltig_bis: Optional[str] = None
    store_verfuegbarkeit: Optional[str] = None
    lagerstatus: Optional[str] = None
    bild_url: Optional[str] = None
    ean: Optional[str] = None
    sku: Optional[str] = None
    flyer_seite: Optional[int] = None


class OfferUpdate(BaseModel):
    store_id: Optional[str] = None
    retailer_name: Optional[str] = None
    brand_name: Optional[str] = None
    angebot_titel: Optional[str] = None
    produktname: Optional[str] = None
    produktbeschreibung: Optional[str] = None
    hauptkategorie: Optional[str] = None
    unterkategorie: Optional[str] = None
    regulaerer_preis: Optional[float] = None
    rabattierter_preis: Optional[float] = None
    rabatt_prozent: Optional[str] = None
    gueltig_von: Optional[str] = None
    gueltig_bis: Optional[str] = None
    store_verfuegbarkeit: Optional[str] = None
    lagerstatus: Optional[str] = None
    bild_url: Optional[str] = None
    ean: Optional[str] = None
    sku: Optional[str] = None
    flyer_seite: Optional[int] = None


class OfferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    angebot_id: str
    store_id: Optional[str] = None
    retailer_name: str
    brand_name: str
    angebot_titel: str
    produktname: str
    produktbeschreibung: Optional[str] = None
    hauptkategorie: Optional[str] = None
    unterkategorie: Optional[str] = None
    regulaerer_preis: Optional[float] = None
    rabattierter_preis: Optional[float] = None
    rabatt_prozent: Optional[str] = None
    gueltig_von: Optional[str] = None
    gueltig_bis: Optional[str] = None
    store_verfuegbarkeit: Optional[str] = None
    lagerstatus: Optional[str] = None
    bild_url: Optional[str] = None
    ean: Optional[str] = None
    sku: Optional[str] = None
    flyer_seite: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ── Campaign Schemas ───────────────────────────────────────────────────────────

class CampaignCreate(BaseModel):
    kampagne_id: Optional[str] = None
    retailer_name: str
    brand_name: str
    kampagnen_name: str
    dateityp: Optional[str] = None
    seitenanzahl: Optional[int] = None
    kampagne_start: Optional[str] = None
    kampagne_ende: Optional[str] = None
    zielregionen: Optional[str] = None
    budget_eur: Optional[int] = None
    kampagnenziel: Optional[str] = None
    reichweite_ziel: Optional[str] = None
    angebote_verlinkt: Optional[int] = None
    status: Optional[str] = None
    erstellt_von: Optional[str] = None


class CampaignUpdate(BaseModel):
    retailer_name: Optional[str] = None
    brand_name: Optional[str] = None
    kampagnen_name: Optional[str] = None
    dateityp: Optional[str] = None
    seitenanzahl: Optional[int] = None
    kampagne_start: Optional[str] = None
    kampagne_ende: Optional[str] = None
    zielregionen: Optional[str] = None
    budget_eur: Optional[int] = None
    kampagnenziel: Optional[str] = None
    reichweite_ziel: Optional[str] = None
    angebote_verlinkt: Optional[int] = None
    status: Optional[str] = None
    erstellt_von: Optional[str] = None


class CampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    kampagne_id: str
    retailer_name: str
    brand_name: str
    kampagnen_name: str
    dateityp: Optional[str] = None
    seitenanzahl: Optional[int] = None
    kampagne_start: Optional[str] = None
    kampagne_ende: Optional[str] = None
    zielregionen: Optional[str] = None
    budget_eur: Optional[int] = None
    kampagnenziel: Optional[str] = None
    reichweite_ziel: Optional[str] = None
    angebote_verlinkt: Optional[int] = None
    status: Optional[str] = None
    erstellt_von: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ── Submission Schemas ─────────────────────────────────────────────────────────

class SubmissionCreate(BaseModel):
    job_id: str
    submission_type: str
    retailer_name: Optional[str] = None
    status: str = "pending"
    submitted_data: Optional[dict] = None


class SubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: str
    submission_type: str
    retailer_name: Optional[str] = None
    status: str
    submitted_data: Optional[dict] = None
    validation_report: Optional[dict] = None
    agent_log: Optional[str] = None
    email_sent: bool = False
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ── Job Status ─────────────────────────────────────────────────────────────────

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    message: Optional[str] = None
    agent_log: Optional[str] = None
    email_sent: Optional[bool] = None
    created_at: Optional[datetime] = None


# ── Paginated Response ─────────────────────────────────────────────────────────

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    limit: int


# ── Health Response ────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    postgres: str
    chromadb: str
    redis: str
    timestamp: datetime
