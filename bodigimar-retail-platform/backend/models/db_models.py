# -*- coding: utf-8 -*-
from datetime import datetime
from sqlalchemy import (
    String, Text, Float, Integer, Boolean, JSON, DateTime, func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Store(Base):
    __tablename__ = "stores"

    store_id: Mapped[str] = mapped_column(String, primary_key=True)
    retailer_name: Mapped[str] = mapped_column(String, nullable=False)
    brand_name: Mapped[str] = mapped_column(String, nullable=False)
    store_name: Mapped[str] = mapped_column(String, nullable=False)
    strasse: Mapped[str] = mapped_column(String, nullable=False)
    stadt: Mapped[str] = mapped_column(String, nullable=False)
    postleitzahl: Mapped[str] = mapped_column(String, nullable=False)
    bundesland: Mapped[str] = mapped_column(String, nullable=False)
    gps_breitengrad: Mapped[float | None] = mapped_column(Float, nullable=True)
    gps_laengengrad: Mapped[float | None] = mapped_column(Float, nullable=True)
    oeffnungszeiten: Mapped[str | None] = mapped_column(String, nullable=True)
    telefonnummer: Mapped[str | None] = mapped_column(String, nullable=True)
    store_kategorie: Mapped[str | None] = mapped_column(String, nullable=True)
    store_format: Mapped[str | None] = mapped_column(String, nullable=True)
    einzugsgebiet_km: Mapped[int | None] = mapped_column(Integer, nullable=True)
    store_groesse: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="Aktiv")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), nullable=True)


class Offer(Base):
    __tablename__ = "offers"

    angebot_id: Mapped[str] = mapped_column(String, primary_key=True)
    store_id: Mapped[str | None] = mapped_column(String, nullable=True)
    retailer_name: Mapped[str] = mapped_column(String, nullable=False)
    brand_name: Mapped[str] = mapped_column(String, nullable=False)
    angebot_titel: Mapped[str] = mapped_column(String, nullable=False)
    produktname: Mapped[str] = mapped_column(String, nullable=False)
    produktbeschreibung: Mapped[str | None] = mapped_column(Text, nullable=True)
    hauptkategorie: Mapped[str | None] = mapped_column(String, nullable=True)
    unterkategorie: Mapped[str | None] = mapped_column(String, nullable=True)
    regulaerer_preis: Mapped[float | None] = mapped_column(Float, nullable=True)
    rabattierter_preis: Mapped[float | None] = mapped_column(Float, nullable=True)
    rabatt_prozent: Mapped[str | None] = mapped_column(String, nullable=True)
    gueltig_von: Mapped[str | None] = mapped_column(String, nullable=True)
    gueltig_bis: Mapped[str | None] = mapped_column(String, nullable=True)
    store_verfuegbarkeit: Mapped[str | None] = mapped_column(String, nullable=True)
    lagerstatus: Mapped[str | None] = mapped_column(String, nullable=True)
    bild_url: Mapped[str | None] = mapped_column(String, nullable=True)
    ean: Mapped[str | None] = mapped_column(String, nullable=True)
    sku: Mapped[str | None] = mapped_column(String, nullable=True)
    flyer_seite: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), nullable=True)


class Campaign(Base):
    __tablename__ = "campaigns"

    kampagne_id: Mapped[str] = mapped_column(String, primary_key=True)
    retailer_name: Mapped[str] = mapped_column(String, nullable=False)
    brand_name: Mapped[str] = mapped_column(String, nullable=False)
    kampagnen_name: Mapped[str] = mapped_column(String, nullable=False)
    dateityp: Mapped[str | None] = mapped_column(String, nullable=True)
    seitenanzahl: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kampagne_start: Mapped[str | None] = mapped_column(String, nullable=True)
    kampagne_ende: Mapped[str | None] = mapped_column(String, nullable=True)
    zielregionen: Mapped[str | None] = mapped_column(String, nullable=True)
    budget_eur: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kampagnenziel: Mapped[str | None] = mapped_column(String, nullable=True)
    reichweite_ziel: Mapped[str | None] = mapped_column(String, nullable=True)
    angebote_verlinkt: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str | None] = mapped_column(String, nullable=True)
    erstellt_von: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), nullable=True)


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    submission_type: Mapped[str] = mapped_column(String, nullable=False)
    retailer_name: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False, default="pending")
    submitted_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    validation_report: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    agent_log: Mapped[str | None] = mapped_column(Text, nullable=True)
    email_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), nullable=True)
