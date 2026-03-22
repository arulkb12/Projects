# -*- coding: utf-8 -*-
import asyncio
import logging
import os

import pandas as pd
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert

from db.chroma import get_store_collection, get_offer_collection, get_campaign_collection
from models.db_models import Store, Offer, Campaign

logger = logging.getLogger(__name__)

STORE_COLUMN_MAP = {
    "Store_ID": "store_id",
    "Retailer_Name": "retailer_name",
    "Brand_Name": "brand_name",
    "Store_Name": "store_name",
    "Straße": "strasse",
    "Strasse": "strasse",
    "Stadt": "stadt",
    "Postleitzahl": "postleitzahl",
    "Bundesland": "bundesland",
    "GPS_Breitengrad": "gps_breitengrad",
    "GPS_Längengrad": "gps_laengengrad",
    "GPS_Laengengrad": "gps_laengengrad",
    "Öffnungszeiten": "oeffnungszeiten",
    "Oeffnungszeiten": "oeffnungszeiten",
    "Telefonnummer": "telefonnummer",
    "Store_Kategorie": "store_kategorie",
    "Store_Format": "store_format",
    "Einzugsgebiet_km": "einzugsgebiet_km",
    "Store_Größe": "store_groesse",
    "Store_Groesse": "store_groesse",
    "Status": "status",
    "Letzte_Aktualisierung": None,
}

OFFER_COLUMN_MAP = {
    "Angebot_ID": "angebot_id",
    "Store_ID": "store_id",
    "Retailer_Name": "retailer_name",
    "Brand_Name": "brand_name",
    "Angebot_Titel": "angebot_titel",
    "Produktname": "produktname",
    "Produktbeschreibung": "produktbeschreibung",
    "Hauptkategorie": "hauptkategorie",
    "Unterkategorie": "unterkategorie",
    "Regulärer_Preis_EUR": "regulaerer_preis",
    "Regulaerer_Preis_EUR": "regulaerer_preis",
    "Rabattierter_Preis_EUR": "rabattierter_preis",
    "Rabatt_Prozent": "rabatt_prozent",
    "Gültig_Von": "gueltig_von",
    "Gueltig_Von": "gueltig_von",
    "Gültig_Bis": "gueltig_bis",
    "Gueltig_Bis": "gueltig_bis",
    "Store_Verfügbarkeit": "store_verfuegbarkeit",
    "Store_Verfuegbarkeit": "store_verfuegbarkeit",
    "Lagerstatus": "lagerstatus",
    "Bild_URL": "bild_url",
    "EAN": "ean",
    "SKU": "sku",
    "Flyer_Seite": "flyer_seite",
    "Letzte_Aktualisierung": None,
}

CAMPAIGN_COLUMN_MAP = {
    "Kampagne_ID": "kampagne_id",
    "Retailer_Name": "retailer_name",
    "Brand_Name": "brand_name",
    "Kampagnen_Name": "kampagnen_name",
    "Dateityp": "dateityp",
    "Seitenanzahl": "seitenanzahl",
    "Kampagne_Start": "kampagne_start",
    "Kampagne_Ende": "kampagne_ende",
    "Zielregionen": "zielregionen",
    "Budget_EUR": "budget_eur",
    "Kampagnenziel": "kampagnenziel",
    "Reichweite_Ziel": "reichweite_ziel",
    "Angebote_Verlinkt": "angebote_verlinkt",
    "Status": "status",
    "Hochgeladen_Am": None,
    "Erstellt_Von": "erstellt_von",
}


def _build_store_text(row: dict) -> str:
    return (
        f"Store: {row.get('store_name')} | Retailer: {row.get('retailer_name')} ({row.get('brand_name')})\n"
        f"Address: {row.get('strasse')}, {row.get('stadt')} {row.get('postleitzahl')}, {row.get('bundesland')}\n"
        f"GPS: {row.get('gps_breitengrad')}, {row.get('gps_laengengrad')}\n"
        f"Hours: {row.get('oeffnungszeiten')} | Phone: {row.get('telefonnummer')}\n"
        f"Category: {row.get('store_kategorie')} | Format: {row.get('store_format')}\n"
        f"Catchment: {row.get('einzugsgebiet_km')}km | Size: {row.get('store_groesse')} | Status: {row.get('status')}"
    )


def _build_offer_text(row: dict) -> str:
    return (
        f"Offer: {row.get('angebot_titel')} | Product: {row.get('produktname')}\n"
        f"Category: {row.get('hauptkategorie')} > {row.get('unterkategorie')}\n"
        f"Price: EUR{row.get('regulaerer_preis')} -> EUR{row.get('rabattierter_preis')} ({row.get('rabatt_prozent')} off)\n"
        f"Valid: {row.get('gueltig_von')} to {row.get('gueltig_bis')}\n"
        f"Availability: {row.get('store_verfuegbarkeit')} | Stock: {row.get('lagerstatus')}\n"
        f"EAN: {row.get('ean')} | SKU: {row.get('sku')}"
    )


def _build_campaign_text(row: dict) -> str:
    return (
        f"Campaign: {row.get('kampagnen_name')} | Retailer: {row.get('retailer_name')}\n"
        f"Type: {row.get('dateityp')} | Pages: {row.get('seitenanzahl')}\n"
        f"Duration: {row.get('kampagne_start')} to {row.get('kampagne_ende')}\n"
        f"Regions: {row.get('zielregionen')} | Budget: EUR{row.get('budget_eur')}\n"
        f"Objective: {row.get('kampagnenziel')} | Target Reach: {row.get('reichweite_ziel')}\n"
        f"Linked Offers: {row.get('angebote_verlinkt')} | Status: {row.get('status')}"
    )


STORE_STR_COLS = ["store_id", "retailer_name", "brand_name", "store_name", "strasse",
                  "stadt", "postleitzahl", "bundesland", "oeffnungszeiten", "telefonnummer",
                  "store_kategorie", "store_format", "store_groesse", "status"]
OFFER_STR_COLS = ["angebot_id", "store_id", "retailer_name", "brand_name", "angebot_titel",
                  "produktname", "produktbeschreibung", "hauptkategorie", "unterkategorie",
                  "rabatt_prozent", "gueltig_von", "gueltig_bis", "store_verfuegbarkeit",
                  "lagerstatus", "bild_url", "ean", "sku"]
CAMPAIGN_STR_COLS = ["kampagne_id", "retailer_name", "brand_name", "kampagnen_name",
                     "dateityp", "kampagne_start", "kampagne_ende", "zielregionen",
                     "kampagnenziel", "reichweite_ziel", "status", "erstellt_von"]


def _apply_column_map(df: pd.DataFrame, column_map: dict, str_cols: list = None) -> pd.DataFrame:
    rename = {k: v for k, v in column_map.items() if v is not None and k in df.columns}
    drop = [k for k, v in column_map.items() if v is None and k in df.columns]
    df = df.rename(columns=rename)
    df = df.drop(columns=drop, errors="ignore")
    df = df.where(pd.notna(df), None)
    # Coerce VARCHAR columns to str to avoid int/float type errors from Excel
    if str_cols:
        for col in str_cols:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: str(int(x)) if isinstance(x, float) and x == int(x) else (str(x) if x is not None else None))
    return df


class DataLoaderService:
    async def load_master_data(self, filepath: str, db: AsyncSession) -> dict:
        if not os.path.exists(filepath):
            logger.warning(f"[DataLoader] File not found: {filepath}. Skipping.")
            return {"stores": 0, "offers": 0, "campaigns": 0}

        result = await db.execute(select(func.count()).select_from(Store))
        count = result.scalar()
        if count and count > 0:
            logger.info("[DataLoader] Master data already loaded. Skipping.")
            return {"stores": 0, "offers": 0, "campaigns": 0}

        logger.info("[DataLoader] Loading Bodigimar master data from Excel...")

        loop = asyncio.get_event_loop()
        sheets = await loop.run_in_executor(
            None,
            lambda: pd.read_excel(filepath, sheet_name=None),
        )

        summary = {"stores": 0, "offers": 0, "campaigns": 0}

        sheet_names = list(sheets.keys())

        # Load stores
        stores_sheet = next(
            (s for s in sheet_names if "store" in s.lower() or "level" in s.lower()), sheet_names[0]
        )
        df_stores = _apply_column_map(sheets[stores_sheet], STORE_COLUMN_MAP, STORE_STR_COLS)
        store_records = df_stores.to_dict(orient="records")
        store_col = await loop.run_in_executor(None, get_store_collection)

        for row in store_records:
            if not row.get("store_id"):
                continue
            stmt = pg_insert(Store).values(**row).on_conflict_do_update(
                index_elements=["store_id"],
                set_={k: v for k, v in row.items() if k != "store_id"},
            )
            await db.execute(stmt)
            text = _build_store_text(row)
            metadata = {k: str(v) for k, v in row.items() if v is not None}
            await loop.run_in_executor(
                None,
                lambda: store_col.upsert(
                    ids=[str(row["store_id"])],
                    documents=[text],
                    metadatas=[metadata],
                ),
            )

        await db.commit()
        summary["stores"] = len(store_records)
        logger.info(f"[DataLoader] Loaded {summary['stores']} records into PostgreSQL + ChromaDB (stores)")

        # Load offers
        offers_sheet = next(
            (s for s in sheet_names if "offer" in s.lower() or "angebot" in s.lower() or "product" in s.lower()),
            sheet_names[1] if len(sheet_names) > 1 else None,
        )
        if offers_sheet:
            df_offers = _apply_column_map(sheets[offers_sheet], OFFER_COLUMN_MAP, OFFER_STR_COLS)
            offer_records = df_offers.to_dict(orient="records")
            offer_col = await loop.run_in_executor(None, get_offer_collection)

            for row in offer_records:
                if not row.get("angebot_id"):
                    continue
                stmt = pg_insert(Offer).values(**row).on_conflict_do_update(
                    index_elements=["angebot_id"],
                    set_={k: v for k, v in row.items() if k != "angebot_id"},
                )
                await db.execute(stmt)
                text = _build_offer_text(row)
                metadata = {k: str(v) for k, v in row.items() if v is not None}
                await loop.run_in_executor(
                    None,
                    lambda: offer_col.upsert(
                        ids=[str(row["angebot_id"])],
                        documents=[text],
                        metadatas=[metadata],
                    ),
                )

            await db.commit()
            summary["offers"] = len(offer_records)
            logger.info(f"[DataLoader] Loaded {summary['offers']} records into PostgreSQL + ChromaDB (offers)")

        # Load campaigns
        campaigns_sheet = next(
            (s for s in sheet_names if "campaign" in s.lower() or "kampagne" in s.lower()),
            sheet_names[2] if len(sheet_names) > 2 else None,
        )
        if campaigns_sheet:
            df_campaigns = _apply_column_map(sheets[campaigns_sheet], CAMPAIGN_COLUMN_MAP, CAMPAIGN_STR_COLS)
            campaign_records = df_campaigns.to_dict(orient="records")
            campaign_col = await loop.run_in_executor(None, get_campaign_collection)

            for row in campaign_records:
                if not row.get("kampagne_id"):
                    continue
                stmt = pg_insert(Campaign).values(**row).on_conflict_do_update(
                    index_elements=["kampagne_id"],
                    set_={k: v for k, v in row.items() if k != "kampagne_id"},
                )
                await db.execute(stmt)
                text = _build_campaign_text(row)
                metadata = {k: str(v) for k, v in row.items() if v is not None}
                await loop.run_in_executor(
                    None,
                    lambda: campaign_col.upsert(
                        ids=[str(row["kampagne_id"])],
                        documents=[text],
                        metadatas=[metadata],
                    ),
                )

            await db.commit()
            summary["campaigns"] = len(campaign_records)
            logger.info(f"[DataLoader] Loaded {summary['campaigns']} records into PostgreSQL + ChromaDB (campaigns)")

        logger.info(
            f"[DataLoader] Master data load complete: {summary['stores']} stores, "
            f"{summary['offers']} offers, {summary['campaigns']} campaigns"
        )
        return summary


data_loader_service = DataLoaderService()
