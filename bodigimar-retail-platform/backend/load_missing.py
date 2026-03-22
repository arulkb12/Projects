# -*- coding: utf-8 -*-
import asyncio
import sys
sys.path.insert(0, '/app')

import pandas as pd
from sqlalchemy.dialects.postgresql import insert as pg_insert
from db.postgres import AsyncSessionLocal, init_db
from db.chroma import get_offer_collection, get_campaign_collection
from models.db_models import Offer, Campaign

OFFER_COLUMN_MAP = {
    "Angebot_ID": "angebot_id", "Store_ID": "store_id", "Retailer_Name": "retailer_name",
    "Brand_Name": "brand_name", "Angebot_Titel": "angebot_titel", "Produktname": "produktname",
    "Produktbeschreibung": "produktbeschreibung", "Hauptkategorie": "hauptkategorie",
    "Unterkategorie": "unterkategorie",
    "Regulärer_Preis_EUR": "regulaerer_preis", "Regulaerer_Preis_EUR": "regulaerer_preis",
    "Rabattierter_Preis_EUR": "rabattierter_preis", "Rabatt_Prozent": "rabatt_prozent",
    "Gültig_Von": "gueltig_von", "Gueltig_Von": "gueltig_von",
    "Gültig_Bis": "gueltig_bis", "Gueltig_Bis": "gueltig_bis",
    "Store_Verfügbarkeit": "store_verfuegbarkeit", "Store_Verfuegbarkeit": "store_verfuegbarkeit",
    "Lagerstatus": "lagerstatus", "Bild_URL": "bild_url",
    "EAN": "ean", "SKU": "sku", "Flyer_Seite": "flyer_seite",
    "Letzte_Aktualisierung": None,
}

CAMPAIGN_COLUMN_MAP = {
    "Kampagne_ID": "kampagne_id", "Retailer_Name": "retailer_name", "Brand_Name": "brand_name",
    "Kampagnen_Name": "kampagnen_name", "Dateityp": "dateityp", "Seitenanzahl": "seitenanzahl",
    "Kampagne_Start": "kampagne_start", "Kampagne_Ende": "kampagne_ende",
    "Zielregionen": "zielregionen", "Budget_EUR": "budget_eur", "Kampagnenziel": "kampagnenziel",
    "Reichweite_Ziel": "reichweite_ziel", "Angebote_Verlinkt": "angebote_verlinkt",
    "Status": "status", "Hochgeladen_Am": None, "Erstellt_Von": "erstellt_von",
}

OFFER_STR_COLS = {"angebot_id", "store_id", "retailer_name", "brand_name", "angebot_titel",
                  "produktname", "produktbeschreibung", "hauptkategorie", "unterkategorie",
                  "rabatt_prozent", "gueltig_von", "gueltig_bis", "store_verfuegbarkeit",
                  "lagerstatus", "bild_url", "ean", "sku"}
CAMPAIGN_STR_COLS = {"kampagne_id", "retailer_name", "brand_name", "kampagnen_name",
                     "dateityp", "kampagne_start", "kampagne_ende", "zielregionen",
                     "kampagnenziel", "reichweite_ziel", "status", "erstellt_von"}


def to_str(v):
    if v is None:
        return None
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v)


def apply_map(df, col_map):
    rename = {k: v for k, v in col_map.items() if v and k in df.columns}
    drop = [k for k, v in col_map.items() if v is None and k in df.columns]
    df = df.rename(columns=rename).drop(columns=drop, errors="ignore")
    df = df.where(pd.notna(df), None)
    return df


async def main():
    await init_db()
    sheets = pd.read_excel("data/Bodigimar_Retailer_Master_Data_DE.xlsx", sheet_name=None)

    # --- OFFERS ---
    offer_df = apply_map(sheets["Offer & Product Information"], OFFER_COLUMN_MAP)
    offer_col = get_offer_collection()
    async with AsyncSessionLocal() as db:
        n = 0
        for row in offer_df.to_dict(orient="records"):
            if not row.get("angebot_id"):
                continue
            for col in OFFER_STR_COLS:
                if col in row:
                    row[col] = to_str(row[col])
            stmt = pg_insert(Offer).values(**row).on_conflict_do_update(
                index_elements=["angebot_id"],
                set_={k: v for k, v in row.items() if k != "angebot_id"},
            )
            await db.execute(stmt)
            text = f"Offer: {row.get('angebot_titel')} | Product: {row.get('produktname')}"
            offer_col.upsert(
                ids=[str(row["angebot_id"])],
                documents=[text],
                metadatas=[{k: str(v) for k, v in row.items() if v is not None}],
            )
            n += 1
        await db.commit()
    print(f"[DataLoader] Loaded {n} offers into PostgreSQL + ChromaDB")

    # --- CAMPAIGNS ---
    camp_df = apply_map(sheets["Campaign Data"], CAMPAIGN_COLUMN_MAP)
    campaign_col = get_campaign_collection()
    async with AsyncSessionLocal() as db:
        n = 0
        for row in camp_df.to_dict(orient="records"):
            if not row.get("kampagne_id"):
                continue
            for col in CAMPAIGN_STR_COLS:
                if col in row:
                    row[col] = to_str(row[col])
            stmt = pg_insert(Campaign).values(**row).on_conflict_do_update(
                index_elements=["kampagne_id"],
                set_={k: v for k, v in row.items() if k != "kampagne_id"},
            )
            await db.execute(stmt)
            text = f"Campaign: {row.get('kampagnen_name')} | Retailer: {row.get('retailer_name')}"
            campaign_col.upsert(
                ids=[str(row["kampagne_id"])],
                documents=[text],
                metadatas=[{k: str(v) for k, v in row.items() if v is not None}],
            )
            n += 1
        await db.commit()
    print(f"[DataLoader] Loaded {n} campaigns into PostgreSQL + ChromaDB")


asyncio.run(main())
