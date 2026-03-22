# Bodigimar Retail Platform

A full-stack retail campaign data management platform for **Bodigimar** — a German digital media and marketing technology company.

## Overview

The platform eliminates manual toil by allowing retailers to submit store, offer, and campaign data through an interactive UI. AutoGen agents process, validate, and store the data, then automatically notify the Bodigimar media team via email upon task completion.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Material UI v5 |
| Backend | Python 3.11 + FastAPI 0.111 |
| Agents | pyautogen 0.2.25 |
| Structured DB | PostgreSQL 15 |
| Vector DB | ChromaDB |
| Cache / Queue | Redis 7 |
| Email | Gmail API via Google OAuth2 |

## Quick Start

### 1. Prerequisites
- Docker + Docker Compose installed
- OpenAI API key
- Google Cloud project with Gmail API enabled

### 2. Setup environment
```bash
cp .env.example .env
# Edit .env and fill in:
# - OPENAI_API_KEY
# - GOOGLE_CLIENT_ID
# - GOOGLE_CLIENT_SECRET
# - GMAIL_SENDER
# - GMAIL_RECIPIENT
```

### 3. Add master data
```bash
cp /path/to/Bodigimar_Retailer_Master_Data_DE.xlsx backend/data/
```

### 4. Start all services
```bash
docker-compose up -d --build
```

### 5. Authenticate Gmail (first time only)
Open in browser: http://localhost:8000/auth/google
Complete the Google OAuth2 flow. The refresh token is automatically saved.

## Services

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| ChromaDB | http://localhost:8001 |

## Agent Pipeline

```
UserProxy (orchestrator)
  ├── IntakeAgent       — Parses raw form submission into clean JSON
  ├── ValidatorAgent    — Validates completeness + business rules
  ├── UpdaterAgent      — Upserts to PostgreSQL + ChromaDB
  └── EmailAgent        — Composes German email + sends via Gmail API
```

## Health Check
```bash
curl http://localhost:8000/health
```

## Project Structure

```
bodigimar-retail-platform/
├── backend/          # FastAPI + AutoGen agents
├── frontend/         # React + MUI UI
├── nginx/            # Reverse proxy config
├── docker-compose.yml
└── .env.example
```
