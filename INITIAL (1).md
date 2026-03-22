# INITIAL.md — Bodigimar Retail Platform

## Project Overview

Build a full-stack retail campaign data management platform for **Bodigimar** — a German digital media and marketing technology company. The platform eliminates manual toil by allowing retailers to submit store, offer, and campaign data through an interactive UI. AutoGen agents process, validate, and store the data, then automatically notify the Bodigimar media team via email upon task completion.

### Business Problem Being Solved
Bodigimar employees currently update store-level information and offer/product data manually on a daily basis. This platform automates that process end-to-end: retailers submit data → AutoGen agents validate and persist it → Bodigimar receives an automated email summary.

---

## Tech Stack

| Layer | Technology | Version |
|---|---|---|
| **Frontend** | React + Material UI | 18 + MUI v5 |
| **Backend** | Python + FastAPI | 3.11 + 0.111 |
| **Agents** | AutoGen | pyautogen 0.2.25 |
| **Structured DB** | PostgreSQL (Docker) | 15-alpine |
| **Vector DB** | ChromaDB (Docker) | latest |
| **Cache / Queue** | Redis (Docker) | 7-alpine |
| **Email** | Gmail API via Google OAuth2 | google-api-python-client 2.131 |
| **Containerization** | Docker + Docker Compose | v3.9 |

---

## Project Structure to Create

```
bodigimar-retail-platform/
├── INITIAL.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   ├── config/
│   │   ├── settings.py
│   │   └── google_oauth_credentials.json.example
│   ├── db/
│   │   ├── __init__.py
│   │   ├── postgres.py
│   │   ├── chroma.py
│   │   └── redis_client.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py
│   │   └── db_models.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── agent_runner.py
│   │   ├── intake_agent.py
│   │   ├── validator_agent.py
│   │   ├── updater_agent.py
│   │   └── email_agent.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── store.py
│   │   ├── offer.py
│   │   ├── campaign.py
│   │   └── auth.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_loader.py
│   │   └── email_service.py
│   └── data/
│       └── README.md
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── index.js
│       ├── App.jsx
│       ├── theme.js
│       ├── api/
│       │   └── client.js
│       ├── components/
│       │   ├── Layout/
│       │   │   ├── Navbar.jsx
│       │   │   └── Sidebar.jsx
│       │   ├── Common/
│       │   │   ├── StatusBadge.jsx
│       │   │   ├── LoadingOverlay.jsx
│       │   │   └── AgentProgressTracker.jsx
│       │   ├── StoreForm/
│       │   │   ├── index.jsx
│       │   │   └── StoreFormFields.jsx
│       │   ├── OfferForm/
│       │   │   ├── index.jsx
│       │   │   └── OfferFormFields.jsx
│       │   └── CampaignForm/
│       │       ├── index.jsx
│       │       └── CampaignFormFields.jsx
│       └── pages/
│           ├── Dashboard.jsx
│           ├── StoreSubmission.jsx
│           ├── OfferSubmission.jsx
│           ├── CampaignSubmission.jsx
│           └── SubmissionHistory.jsx
└── nginx/
    └── nginx.conf
```

---

## Environment Variables

### `.env.example` — Create at root level, user copies to `.env` and fills in real values

```env
# ── PostgreSQL ────────────────────────────────────────
POSTGRES_USER=bodigimar_user
POSTGRES_PASSWORD=bodigimar_pass
POSTGRES_DB=bodigimar_retail
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# ── ChromaDB ──────────────────────────────────────────
CHROMA_HOST=chromadb
CHROMA_PORT=8000

# ── Redis ─────────────────────────────────────────────
REDIS_HOST=redis
REDIS_PORT=6379

# ── OpenAI ────────────────────────────────────────────
OPENAI_API_KEY=sk-your-openai-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# ── Google OAuth2 (Gmail API) ─────────────────────────
GMAIL_SENDER=your-email@gmail.com
GMAIL_RECIPIENT=team@bodigimar.de
GOOGLE_CLIENT_ID=xxxxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-xxxxxx
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback
GOOGLE_REFRESH_TOKEN=

# ── App ───────────────────────────────────────────────
APP_NAME=Bodigimar Retail Portal
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000
ENVIRONMENT=development
LOG_LEVEL=INFO
```

---

## Docker Setup

### `docker-compose.yml`

```yaml
version: "3.9"

services:

  postgres:
    image: postgres:15-alpine
    container_name: bodigimar_postgres
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 10s
      timeout: 5s
      retries: 5

  chromadb:
    image: chromadb/chroma:latest
    container_name: bodigimar_chromadb
    restart: unless-stopped
    ports:
      - "8001:8000"
    volumes:
      - chroma_data:/chroma/chroma
    environment:
      - ANONYMIZED_TELEMETRY=false
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/heartbeat"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: bodigimar_redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: bodigimar_backend
    restart: unless-stopped
    env_file: .env
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
    depends_on:
      postgres:
        condition: service_healthy
      chromadb:
        condition: service_healthy
      redis:
        condition: service_healthy

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: bodigimar_frontend
    restart: unless-stopped
    ports:
      - "3000:3000"
    volumes:
      - ./frontend/src:/app/src
    depends_on:
      - backend
    environment:
      - REACT_APP_API_URL=http://localhost:8000

volumes:
  postgres_data:
  chroma_data:
  redis_data:
```

---

## Backend Implementation

### `backend/config/settings.py`
- Use `pydantic-settings` `BaseSettings` class
- Load all variables from `.env` automatically
- Expose a single `settings` singleton imported across the entire app
- Include computed properties:
  - `postgres_dsn` → builds full async DSN string
  - `chroma_url` → `http://{CHROMA_HOST}:{CHROMA_PORT}`
  - `redis_url` → `redis://{REDIS_HOST}:{REDIS_PORT}/0`
- Include all sections: postgres, chroma, redis, openai, gmail, google oauth, app

### `backend/db/postgres.py`
- Use SQLAlchemy 2.0 async engine with `asyncpg` driver
- Create `AsyncSessionLocal` factory and `get_db` FastAPI dependency
- Create `init_db()` async function that runs `create_all` on startup
- Handle connection errors gracefully with retry logic (3 retries, 2s delay)
- Connection string from `settings.postgres_dsn`

### `backend/db/chroma.py`
- Use `chromadb.HttpClient` (synchronous — more stable for this use case)
- On initialisation, create or get these 3 named collections:
  - `bodigimar_store_level` — store address and geo data vectors
  - `bodigimar_offer_product` — product offer and pricing vectors
  - `bodigimar_campaign_brochure` — campaign and brochure vectors
- Use `chromadb.utils.embedding_functions.OpenAIEmbeddingFunction` with `text-embedding-3-small`
- Expose: `get_chroma_client()`, `get_store_collection()`, `get_offer_collection()`, `get_campaign_collection()`
- Handle ChromaDB connection errors with informative log messages

### `backend/db/redis_client.py`
- Use `redis.asyncio` for fully async Redis operations
- Expose `get_redis()` as a FastAPI dependency
- Job status key pattern: `bodigimar:job:{job_id}:status`
- Job data key pattern: `bodigimar:job:{job_id}:data`
- Default TTL: 3600 seconds (1 hour)
- Helper functions: `set_job_status()`, `get_job_status()`, `set_job_data()`, `get_job_data()`

### `backend/models/db_models.py`
Create SQLAlchemy ORM models using `DeclarativeBase`. All models include `created_at` and `updated_at` with server defaults.

**stores table:**
```
store_id          String PK
retailer_name     String NOT NULL
brand_name        String NOT NULL
store_name        String NOT NULL
strasse           String NOT NULL
stadt             String NOT NULL
postleitzahl      String NOT NULL
bundesland        String NOT NULL
gps_breitengrad   Float
gps_laengengrad   Float
oeffnungszeiten   String
telefonnummer     String
store_kategorie   String
store_format      String
einzugsgebiet_km  Integer
store_groesse     String
status            String default="Aktiv"
created_at        DateTime server_default=now()
updated_at        DateTime onupdate=now()
```

**offers table:**
```
angebot_id            String PK
store_id              String FK→stores.store_id nullable
retailer_name         String NOT NULL
brand_name            String NOT NULL
angebot_titel         String NOT NULL
produktname           String NOT NULL
produktbeschreibung   Text
hauptkategorie        String
unterkategorie        String
regulaerer_preis      Float
rabattierter_preis    Float
rabatt_prozent        String
gueltig_von           String
gueltig_bis           String
store_verfuegbarkeit  String
lagerstatus           String
bild_url              String
ean                   String
sku                   String
flyer_seite           Integer
created_at            DateTime server_default=now()
updated_at            DateTime onupdate=now()
```

**campaigns table:**
```
kampagne_id       String PK
retailer_name     String NOT NULL
brand_name        String NOT NULL
kampagnen_name    String NOT NULL
dateityp          String
seitenanzahl      Integer
kampagne_start    String
kampagne_ende     String
zielregionen      String
budget_eur        Integer
kampagnenziel     String
reichweite_ziel   String
angebote_verlinkt Integer
status            String
erstellt_von      String
created_at        DateTime server_default=now()
updated_at        DateTime onupdate=now()
```

**submissions table (full audit log of all agent runs):**
```
id                Integer PK autoincrement
job_id            String UNIQUE NOT NULL
submission_type   String NOT NULL  — "store" | "offer" | "campaign"
retailer_name     String
status            String NOT NULL  — "pending"|"processing"|"completed"|"failed"
submitted_data    JSON
validation_report JSON
agent_log         Text
email_sent        Boolean default=False
error_message     Text nullable
created_at        DateTime server_default=now()
updated_at        DateTime onupdate=now()
```

### `backend/models/schemas.py`
Create Pydantic v2 schemas for every model:

- `StoreCreate`, `StoreUpdate`, `StoreResponse`
- `OfferCreate`, `OfferUpdate`, `OfferResponse`
- `CampaignCreate`, `CampaignUpdate`, `CampaignResponse`
- `SubmissionCreate`, `SubmissionResponse`
- `JobStatusResponse` — fields: `job_id`, `status`, `message`, `agent_log`, `email_sent`, `created_at`
- `PaginatedResponse[T]` — generic wrapper with `items`, `total`, `page`, `limit`
- `HealthResponse` — fields: `status`, `postgres`, `chromadb`, `redis`, `timestamp`

All Response schemas use `model_config = ConfigDict(from_attributes=True)`.

### `backend/services/email_service.py`
`GmailOAuthService` class with these methods:

```python
get_authorization_url() -> str
    # Builds Google OAuth2 consent URL with gmail.send scope
    # Returns URL for user to visit in browser

exchange_code_for_tokens(code: str) -> dict
    # Exchanges auth code for access + refresh tokens
    # Writes GOOGLE_REFRESH_TOKEN to .env file automatically
    # Returns token dict

send_email(subject: str, body: str, recipient: str) -> bool
    # Builds MIME multipart email message
    # Calls _get_credentials() for valid access token
    # Sends via Gmail API users.messages.send()
    # Returns True on success, raises on failure

_get_credentials() -> Credentials
    # Loads refresh token from settings
    # Creates google.oauth2.credentials.Credentials object
    # Refreshes if expired using google.auth.transport.requests.Request
    # Returns valid Credentials object
```

Use: `google-auth`, `google-auth-oauthlib`, `google-api-python-client`

### `backend/services/data_loader.py`
`DataLoaderService` class:

```python
async def load_master_data(filepath: str) -> dict
    # 1. Check if stores table already has rows — if yes, log skip message and return
    # 2. Read Excel file with pandas — all 3 sheets at once using sheet_name=None
    # 3. For each sheet: rename columns using mapping, replace NaN with None, upsert to PostgreSQL
    # 4. For each row: build human-readable text string, upsert to ChromaDB with metadata
    # 5. Log progress per sheet
    # 6. Return summary dict: {"stores": n, "offers": n, "campaigns": n}
```

Text format for ChromaDB embedding per data type:

**Store text:**
```
Store: {store_name} | Retailer: {retailer_name} ({brand_name})
Address: {strasse}, {stadt} {postleitzahl}, {bundesland}
GPS: {gps_breitengrad}, {gps_laengengrad}
Hours: {oeffnungszeiten} | Phone: {telefonnummer}
Category: {store_kategorie} | Format: {store_format}
Catchment: {einzugsgebiet_km}km | Size: {store_groesse} | Status: {status}
```

**Offer text:**
```
Offer: {angebot_titel} | Product: {produktname}
Category: {hauptkategorie} > {unterkategorie}
Price: EUR{regulaerer_preis} -> EUR{rabattierter_preis} ({rabatt_prozent} off)
Valid: {gueltig_von} to {gueltig_bis}
Availability: {store_verfuegbarkeit} | Stock: {lagerstatus}
EAN: {ean} | SKU: {sku}
```

**Campaign text:**
```
Campaign: {kampagnen_name} | Retailer: {retailer_name}
Type: {dateityp} | Pages: {seitenanzahl}
Duration: {kampagne_start} to {kampagne_ende}
Regions: {zielregionen} | Budget: EUR{budget_eur}
Objective: {kampagnenziel} | Target Reach: {reichweite_ziel}
Linked Offers: {angebote_verlinkt} | Status: {status}
```

---

## AutoGen Agent System

### Architecture

```
UserProxyAgent (orchestrator — no LLM, code_execution_config=False)
      |
      |---> IntakeAgent       — parses raw form submission into clean JSON
      |
      |---> ValidatorAgent    — validates completeness + business rules
      |
      |---> UpdaterAgent      — upserts to PostgreSQL + ChromaDB via tools
      |
      `---> EmailAgent        — composes German email + sends via Gmail API
```

Use `GroupChat` with `GroupChatManager` to coordinate the 4 agents in sequence.

### `backend/agents/agent_runner.py`
`AgentRunner` class:

```python
async def run_submission_pipeline(
    submission_type: str,   # "store" | "offer" | "campaign"
    data: dict,
    job_id: str
) -> dict
```

Pipeline steps:
1. Set Redis status to `processing`
2. Build initial message with submission_type, job_id, data serialised as JSON
3. Initialise `UserProxyAgent` + all 4 `AssistantAgent` instances
4. Create `GroupChat(agents=[user_proxy, intake, validator, updater, email_agent], max_round=12)`
5. Create `GroupChatManager(groupchat=groupchat, llm_config=llm_config)`
6. Call `user_proxy.initiate_chat(manager, message=initial_message)`
7. Parse final chat result for validation report and DB update confirmation
8. Set Redis status to `completed` or `failed`
9. Update `submissions` table with full agent_log and result
10. Return result dict with status, validation_report, records_updated

LLM config for all agents:
```python
llm_config = {
    "config_list": [{"model": settings.OPENAI_MODEL, "api_key": settings.OPENAI_API_KEY}],
    "temperature": 0.1,
    "timeout": 120,
}
```

### `backend/agents/intake_agent.py`
AutoGen `AssistantAgent` named `"IntakeAgent"`

System prompt:
```
You are the Intake Agent for Bodigimar's retail data platform.

Your responsibility is to receive raw form submissions from retailers
and parse them into clean, structured JSON data.

When you receive a submission:
1. Identify the submission type: store | offer | campaign
2. Extract all provided fields and map them to the correct schema
3. Identify the retailer name from the data
4. Flag any fields that appear to have formatting issues
5. Output a clean JSON object with all parsed fields

Always respond with a JSON object in this format:
{
  "submission_type": "store|offer|campaign",
  "retailer_name": "...",
  "parsed_data": { ...all fields... },
  "parsing_notes": [ ...any issues noticed... ]
}

Do not validate business rules — that is the Validator Agent's job.
```

### `backend/agents/validator_agent.py`
AutoGen `AssistantAgent` named `"ValidatorAgent"`

System prompt:
```
You are the Data Validator Agent for Bodigimar's retail platform.

You receive parsed data from the Intake Agent and validate it
against Bodigimar's data quality rules.

Validation rules to enforce:

FOR ALL TYPES:
- retailer_name and brand_name are mandatory
- All ID fields must follow the format: STR-XXXX / ANG-XXXX / KMP-XXXX

FOR STORES:
- store_name, strasse, stadt, postleitzahl are mandatory
- GPS coordinates must be valid for Germany: lat 47.0-55.5, lon 5.5-15.5
- postleitzahl must be exactly 5 digits
- status must be "Aktiv" or "Inaktiv"
- oeffnungszeiten must contain opening and closing times

FOR OFFERS:
- produktname and angebot_titel are mandatory
- regulaerer_preis must be greater than 0
- rabattierter_preis must be less than regulaerer_preis
- gueltig_von must be before gueltig_bis
- Dates must be in DD.MM.YYYY format
- lagerstatus must be one of: Verfuegbar | Begrenzt | Ausverkauft

FOR CAMPAIGNS:
- kampagnen_name is mandatory
- budget_eur must be greater than 0
- kampagne_start must be before kampagne_ende
- dateityp must be one of: PDF | JPEG | PNG
- kampagnenziel must be one of: Reichweite | Store Visits | Brand Awareness | Conversion | Neukunden

Respond with a JSON object:
{
  "is_valid": true or false,
  "errors": [ ...blocking issues that prevent saving... ],
  "warnings": [ ...non-blocking quality issues... ],
  "cleaned_data": { ...data with any auto-corrections applied... }
}

If is_valid is false, list all errors clearly. Do not proceed if there are errors.
```

### `backend/agents/updater_agent.py`
AutoGen `AssistantAgent` named `"UpdaterAgent"`

System prompt:
```
You are the Database Updater Agent for Bodigimar's retail platform.

You receive validated data from the Validator Agent and coordinate
its persistence into the Bodigimar databases.

Your workflow:
1. Confirm the data passed validation (is_valid: true)
2. Call the appropriate upsert tool based on submission_type
3. Call embed_and_store to index the data in ChromaDB for semantic search
4. Confirm what was written and report the outcome

Always call the database tools — do not skip them.
Report the database update result as a JSON object:
{
  "db_updated": true or false,
  "vector_indexed": true or false,
  "record_id": "...",
  "records_affected": 1,
  "update_summary": "..."
}
```

Register these as callable tools on the `UserProxyAgent`:

```python
def upsert_store(data: dict) -> dict:
    # Upsert store record into PostgreSQL stores table
    # Returns {"success": bool, "store_id": str, "action": "created|updated"}

def upsert_offer(data: dict) -> dict:
    # Upsert offer record into PostgreSQL offers table
    # Returns {"success": bool, "angebot_id": str, "action": "created|updated"}

def upsert_campaign(data: dict) -> dict:
    # Upsert campaign record into PostgreSQL campaigns table
    # Returns {"success": bool, "kampagne_id": str, "action": "created|updated"}

def embed_and_store(collection: str, doc_id: str, text: str, metadata: dict) -> bool:
    # Upsert document into ChromaDB collection with embedding
    # collection: "bodigimar_store_level" | "bodigimar_offer_product" | "bodigimar_campaign_brochure"
    # Returns True on success
```

### `backend/agents/email_agent.py`
AutoGen `AssistantAgent` named `"EmailAgent"`

System prompt:
```
You are the Email Notification Agent for Bodigimar's retail platform.

After a successful database update, your job is to compose and send
a professional summary email in German to the Bodigimar media team.

The email must:
1. Be written in formal German business language
2. Clearly state what was updated (store/offer/campaign)
3. Include the retailer name, job ID, and timestamp
4. Summarise the key data points of the submission
5. List any validation warnings (not errors — only valid data reaches you)
6. Be formatted with clear sections using unicode dividers
7. Close professionally with the Bodigimar AutoGen Agent System signature

Call the send_summary_email tool with your composed subject and body.
Report the result as JSON: {"email_sent": true or false, "recipient": "..."}
```

Register this tool on the `UserProxyAgent`:

```python
def send_summary_email(subject: str, body: str) -> bool:
    # Calls GmailOAuthService.send_email() with settings.GMAIL_RECIPIENT
    # Returns True on success, False on failure
```

---

## FastAPI Routes

### `backend/routes/auth.py`
```
GET  /auth/google        -> redirect to Google OAuth2 consent URL
GET  /auth/callback      -> handle OAuth code, exchange for tokens, save refresh_token to .env
GET  /auth/status        -> return {"configured": bool, "sender": str}
```

### `backend/routes/store.py`
```
GET    /api/stores              -> list stores, paginated (?page=1&limit=20&status=Aktiv)
GET    /api/stores/{store_id}   -> get single store by ID
POST   /api/stores/submit       -> submit store data, run agent pipeline in background
PUT    /api/stores/{store_id}   -> direct admin update
DELETE /api/stores/{store_id}   -> soft delete (set status to Inaktiv)
```

### `backend/routes/offer.py`
```
GET    /api/offers                  -> list offers, paginated (?page=1&limit=20&store_id=STR-1001)
GET    /api/offers/{angebot_id}     -> get single offer by ID
POST   /api/offers/submit           -> submit offer data, run agent pipeline in background
PUT    /api/offers/{angebot_id}     -> direct admin update
```

### `backend/routes/campaign.py`
```
GET    /api/campaigns                   -> list campaigns, paginated (?page=1&limit=20&status=Aktiv)
GET    /api/campaigns/{kampagne_id}     -> get single campaign by ID
POST   /api/campaigns/submit            -> submit campaign data, run agent pipeline in background
PUT    /api/campaigns/{kampagne_id}     -> direct admin update
```

### All `/submit` endpoints must follow this exact pattern:
```python
@router.post("/submit")
async def submit(
    data: CreateSchema,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis)
):
    job_id = str(uuid4())
    # 1. Create submission record in DB with status "pending"
    # 2. Set Redis key: bodigimar:job:{job_id}:status = "pending"
    # 3. Add agent pipeline to background_tasks
    # 4. Return immediately:
    #    {"job_id": job_id, "status": "pending", "message": "Submission received. Processing started."}
```

### Job polling endpoint in `main.py`:
```
GET /api/jobs/{job_id}  -> read from Redis -> return JobStatusResponse
```

### `backend/main.py`
```python
# Required setup:
# - FastAPI app with title="Bodigimar Retail Portal API", version="1.0.0"
# - CORSMiddleware: allow origins ["http://localhost:3000"], all methods, all headers
# - Lifespan context manager: init_db() then load_master_data() on startup
# - Include routers: store, offer, campaign with prefix "/api"
# - Include auth router without prefix
# - GET /health -> check postgres, chromadb, redis connections -> return HealthResponse
# - GET /api/jobs/{job_id} -> read job status from Redis
# - Global exception handlers for 404, 422, 500
# - Startup log: "Bodigimar Retail Portal API started successfully"
```

---

## Frontend Implementation

### `frontend/src/theme.js`
Bodigimar brand MUI theme:
```javascript
// Primary:    #2C5F8A  (Bodigimar deep blue)
// Secondary:  #E8A020  (Bodigimar amber/gold)
// Success:    #2E7D32
// Error:      #C62828
// Background: #F4F6F9
// Surface:    #FFFFFF
// Font:       Roboto (MUI default)
// Shape:      borderRadius 8
// Typography: h4 fontWeight 700, body1 fontSize 0.95rem
```

### `frontend/src/api/client.js`
Axios instance with:
- `baseURL`: `process.env.REACT_APP_API_URL`
- Request interceptor: set `Content-Type: application/json`
- Response interceptor: extract `error.response.data.detail` for toast messages

Export these named async functions:
```javascript
submitStore(data)
submitOffer(data)
submitCampaign(data)
getStores(page=1, limit=20, status=null)
getOffers(page=1, limit=20, storeId=null)
getCampaigns(page=1, limit=20)
getJobStatus(jobId)
checkAuthStatus()
getHealth()
```

### `frontend/src/App.jsx`
- React Router v6 `BrowserRouter` with routes:
  - `/` -> Dashboard
  - `/store` -> StoreSubmission
  - `/offer` -> OfferSubmission
  - `/campaign` -> CampaignSubmission
  - `/history` -> SubmissionHistory
- Wrap with: `ThemeProvider` -> `CssBaseline` -> `Layout` -> `ToastContainer`

### `frontend/src/components/Layout/Navbar.jsx`
- Left: "Bodigimar" text logo in brand deep blue + "Retail Portal" subtitle
- Centre: dynamic page title based on current route
- Right: green pulsing dot labelled "System Online" (fetches `/health` on mount)
- Height 64px, white background, subtle box-shadow

### `frontend/src/components/Layout/Sidebar.jsx`
- Width 240px, collapses to 64px on mobile
- Navigation items with MUI icons:
  - Dashboard -> DashboardIcon
  - Store Data -> StoreIcon
  - Offer Data -> LocalOfferIcon
  - Campaign Data -> CampaignIcon
  - History -> HistoryIcon
- Active item highlighted in primary blue
- "Bodigimar v1.0.0" label at bottom

### `frontend/src/components/Common/AgentProgressTracker.jsx`
Reusable component accepting `jobId` prop. Polls `getJobStatus(jobId)` every 3 seconds.

Display:
```
Bodigimar Agent Pipeline
--------------------------------------------------
Intake Agent      Parsing submission data...    DONE
Validator Agent   Checking business rules...    DONE
Updater Agent     Writing to database...        IN PROGRESS
Email Agent       Sending notification...       WAITING
```

Step states: `waiting` (grey) | `active` (blue spinner) | `complete` (green tick) | `failed` (red X)

Map Redis status values to step states:
- `pending`              -> all waiting
- `processing_intake`    -> intake active
- `processing_validation`-> intake done, validator active
- `processing_update`    -> validation done, updater active
- `processing_email`     -> updater done, email active
- `completed`            -> all done
- `failed`               -> highlight failed step in red

Stop polling when status is `completed` or `failed`.

### `frontend/src/pages/Dashboard.jsx`
Four summary cards:
- Total Stores (blue)
- Active Offers (amber)
- Campaigns (green)
- Today's Submissions (purple)

Below cards: table of last 10 submissions with Type, Retailer, Status badge, Time ago.
Auto-refresh every 30 seconds.

### `frontend/src/pages/StoreSubmission.jsx`
Two-column responsive form:

Left column: Store_ID (auto-generated placeholder), Retailer_Name (required), Brand_Name (required), Store_Name (required), Strasse (required), Stadt (required), Postleitzahl (required, 5 digits), Bundesland (dropdown — all 16 German states)

Right column: GPS_Breitengrad (hint: 47.0-55.5), GPS_Laengengrad (hint: 5.5-15.5), Oeffnungszeiten, Telefonnummer, Store_Kategorie (dropdown), Store_Format (dropdown), Einzugsgebiet_km (number), Store_Groesse (dropdown: Klein/Mittel/Gross), Status (dropdown: Aktiv/Inaktiv)

On submit:
1. Client-side validation of required fields
2. Call `submitStore(data)` -> receive `job_id`
3. Render `AgentProgressTracker` with `jobId`
4. On `completed`: show success alert "Daten erfolgreich gespeichert. E-Mail an Bodigimar-Team gesendet."
5. On `failed`: show error alert with details

### `frontend/src/pages/OfferSubmission.jsx`
Two-column form:

Left column: Angebot_ID (auto-gen), Store_ID (searchable select from store list), Retailer_Name (required), Brand_Name (required), Angebot_Titel (required), Produktname (required), Produktbeschreibung (multiline textarea)

Right column: Hauptkategorie (dropdown), Unterkategorie (dependent dropdown based on Hauptkategorie), Regulaerer_Preis_EUR (required, EUR formatted), Rabattierter_Preis_EUR (required, EUR formatted), Rabatt_Prozent (auto-calculated read-only: ((regular - discounted) / regular * 100).toFixed(0) + "%"), Gueltig_Von (date picker DD.MM.YYYY), Gueltig_Bis (date picker), Store_Verfuegbarkeit, Lagerstatus (dropdown), EAN, SKU, Flyer_Seite

Same AgentProgressTracker flow as StoreSubmission.

### `frontend/src/pages/CampaignSubmission.jsx`
Two-column form:

Left column: Kampagne_ID (auto-gen), Retailer_Name (required), Brand_Name (required), Kampagnen_Name (required), Dateityp (dropdown: PDF/JPEG/PNG), Seitenanzahl, Kampagne_Start (date picker), Kampagne_Ende (date picker)

Right column: Zielregionen (multi-select chip input — all 16 German states), Budget_EUR (required, EUR integer), Kampagnenziel (dropdown: Reichweite/Store Visits/Brand Awareness/Conversion/Neukunden), Reichweite_Ziel, Angebote_Verlinkt (number), Status (dropdown), Erstellt_Von (email input)

Same AgentProgressTracker flow.

### `frontend/src/pages/SubmissionHistory.jsx`
Full-page data table:
- Columns: Job ID (truncated to 8 chars), Type (chip), Retailer, Status (badge), Email Sent (tick/cross), Submitted At (formatted datetime)
- Filter bar: Type dropdown + Status dropdown + retailer name search input
- Pagination: 20 rows per page
- Click row -> expand inline to show full agent_log in styled pre block
- Status badge colours: pending=grey, processing=blue, completed=green, failed=red
- Refresh button in top-right corner

---

## Email Template

The Email Agent must generate emails in this exact format:

```
Subject: [Bodigimar Retail Portal] {Type}-Daten aktualisiert - {Retailer} | {DD.MM.YYYY HH:MM}

Sehr geehrtes Bodigimar-Team,

folgende Retailer-Daten wurden erfolgreich im Bodigimar Retail Portal
verarbeitet und in der Datenbank aktualisiert.

AKTUALISIERUNGSUEBERSICHT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Auftraggeber:       {Retailer Name}
Marke:              {Brand Name}
Datentyp:           {Store-Daten / Angebotsdaten / Kampagnendaten}
Job-ID:             {job_id}
Zeitstempel:        {DD.MM.YYYY HH:MM:SS} Uhr
Verarbeitet durch:  Bodigimar AutoGen Agent System

DETAILS DER AKTUALISIERUNG
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{Dynamic section:
  - For stores:    store name, address, GPS, opening hours
  - For offers:    product name, prices, discount, validity dates
  - For campaigns: campaign name, budget, regions, objective}

QUALITAETSBERICHT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Validierungsstatus:  Erfolgreich validiert
Fehler:              0
Warnungen:           {count}
{If warnings > 0, list each as: - {warning text}}

DATENBANKSTATUS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PostgreSQL:          Datensatz gespeichert
ChromaDB:            Vektorindex aktualisiert
Aktion:              {Neu erstellt / Aktualisiert}

Mit freundlichen Gruessen,

Bodigimar AutoGen Agent System
Bodigimar Retail Portal - Automatisierte Datenverarbeitung
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Diese E-Mail wurde automatisch generiert. Bitte nicht direkt antworten.
```

---

## Data Loading on Startup

### `backend/services/data_loader.py` full behaviour:
1. Check `stores` table row count — if greater than 0, log `"[DataLoader] Master data already loaded. Skipping."` and return
2. Log `"[DataLoader] Loading Bodigimar master data from Excel..."`
3. Read Excel with `pandas.read_excel(filepath, sheet_name=None)` to load all 3 sheets at once
4. For each sheet apply the column rename mapping (see below)
5. Replace NaN with None using `.where(pd.notna(df), None)`
6. Batch upsert into PostgreSQL using SQLAlchemy `merge()` on primary key
7. For each row build text string and call `collection.upsert(ids=[id], documents=[text], metadatas=[metadata])`
8. Log per sheet: `"[DataLoader] Loaded {n} records into PostgreSQL + ChromaDB"`
9. Final log: `"[DataLoader] Master data load complete: {stores} stores, {offers} offers, {campaigns} campaigns"`

---

## Column Name Mapping (Excel to DB)

### Store-Level Information -> stores table
```python
STORE_COLUMN_MAP = {
    "Store_ID": "store_id",
    "Retailer_Name": "retailer_name",
    "Brand_Name": "brand_name",
    "Store_Name": "store_name",
    "Strasse": "strasse",
    "Stadt": "stadt",
    "Postleitzahl": "postleitzahl",
    "Bundesland": "bundesland",
    "GPS_Breitengrad": "gps_breitengrad",
    "GPS_Laengengrad": "gps_laengengrad",
    "Oeffnungszeiten": "oeffnungszeiten",
    "Telefonnummer": "telefonnummer",
    "Store_Kategorie": "store_kategorie",
    "Store_Format": "store_format",
    "Einzugsgebiet_km": "einzugsgebiet_km",
    "Store_Groesse": "store_groesse",
    "Status": "status",
    "Letzte_Aktualisierung": None,
}
```

### Offer and Product Information -> offers table
```python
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
    "Regulaerer_Preis_EUR": "regulaerer_preis",
    "Rabattierter_Preis_EUR": "rabattierter_preis",
    "Rabatt_Prozent": "rabatt_prozent",
    "Gueltig_Von": "gueltig_von",
    "Gueltig_Bis": "gueltig_bis",
    "Store_Verfuegbarkeit": "store_verfuegbarkeit",
    "Lagerstatus": "lagerstatus",
    "Bild_URL": "bild_url",
    "EAN": "ean",
    "SKU": "sku",
    "Flyer_Seite": "flyer_seite",
    "Letzte_Aktualisierung": None,
}
```

### Campaign Data -> campaigns table
```python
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
```

---

## Build Order Instructions for Claude Code

Build all files in this exact sequence to avoid import errors:

```
1.  docker-compose.yml
2.  .env.example
3.  .gitignore
4.  backend/requirements.txt
5.  backend/Dockerfile
6.  backend/config/settings.py
7.  backend/db/__init__.py
8.  backend/db/postgres.py
9.  backend/db/chroma.py
10. backend/db/redis_client.py
11. backend/models/__init__.py
12. backend/models/db_models.py
13. backend/models/schemas.py
14. backend/services/__init__.py
15. backend/services/email_service.py
16. backend/services/data_loader.py
17. backend/agents/__init__.py
18. backend/agents/intake_agent.py
19. backend/agents/validator_agent.py
20. backend/agents/updater_agent.py
21. backend/agents/email_agent.py
22. backend/agents/agent_runner.py
23. backend/routes/__init__.py
24. backend/routes/auth.py
25. backend/routes/store.py
26. backend/routes/offer.py
27. backend/routes/campaign.py
28. backend/main.py
29. backend/data/README.md
30. frontend/package.json
31. frontend/Dockerfile
32. frontend/public/index.html
33. frontend/src/index.js
34. frontend/src/theme.js
35. frontend/src/api/client.js
36. frontend/src/components/Layout/Navbar.jsx
37. frontend/src/components/Layout/Sidebar.jsx
38. frontend/src/components/Common/StatusBadge.jsx
39. frontend/src/components/Common/LoadingOverlay.jsx
40. frontend/src/components/Common/AgentProgressTracker.jsx
41. frontend/src/pages/Dashboard.jsx
42. frontend/src/components/StoreForm/StoreFormFields.jsx
43. frontend/src/components/StoreForm/index.jsx
44. frontend/src/pages/StoreSubmission.jsx
45. frontend/src/components/OfferForm/OfferFormFields.jsx
46. frontend/src/components/OfferForm/index.jsx
47. frontend/src/pages/OfferSubmission.jsx
48. frontend/src/components/CampaignForm/CampaignFormFields.jsx
49. frontend/src/components/CampaignForm/index.jsx
50. frontend/src/pages/CampaignSubmission.jsx
51. frontend/src/pages/SubmissionHistory.jsx
52. frontend/src/App.jsx
53. nginx/nginx.conf
54. README.md
```

---

## Post-Build Verification

Claude Code must run these checks after all files are built:

```bash
# 1. Copy master data file into backend/data/
cp /path/to/Bodigimar_Retailer_Master_Data_DE.xlsx backend/data/

# 2. Set up environment
cp .env.example .env
# Edit .env: fill in OPENAI_API_KEY, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET,
#            GMAIL_SENDER, GMAIL_RECIPIENT

# 3. Start all containers
docker-compose up -d --build

# 4. Confirm all 5 containers are healthy
docker-compose ps

# 5. Backend health check
curl http://localhost:8000/health

# 6. Confirm master data loaded (should return 50 stores)
curl "http://localhost:8000/api/stores?limit=5" | python -m json.tool

# 7. Confirm ChromaDB collections exist
curl http://localhost:8001/api/v1/collections

# 8. Confirm Redis is responding
docker exec bodigimar_redis redis-cli ping

# 9. Confirm frontend is serving
curl -I http://localhost:3000

# 10. Authenticate Gmail (first time only)
# Open in browser: http://localhost:8000/auth/google
# Complete Google login flow
# Refresh token is automatically saved to .env
```

---

## Important Implementation Notes

1. **UTF-8 everywhere** — German special characters appear throughout the data. Add `# -*- coding: utf-8 -*-` to every Python file. Use `ensure_ascii=False` in all `json.dumps()` calls. Set `client_encoding="utf8"` in the PostgreSQL connection.

2. **Async throughout backend** — All route handlers, DB operations, and Redis calls must use `async/await`. Use `asyncpg` for PostgreSQL and `redis.asyncio` for Redis. The ChromaDB client is synchronous — wrap calls in `asyncio.get_event_loop().run_in_executor(None, fn)` inside async functions.

3. **AutoGen version** — Use strictly `pyautogen==0.2.25` API style. The import is `import autogen`. Do NOT use the newer `autogen-agentchat` 0.4.x import style.

4. **Background tasks** — The agent pipeline runs inside `FastAPI.BackgroundTasks`. The HTTP submit endpoint must return immediately with `job_id`. Never await the agent pipeline inside the route handler.

5. **Error propagation** — Wrap every agent tool function in try/except. On any error: update Redis job status to `failed`, update the submissions table `error_message` and `status`, and log the full traceback with `logging.exception()`.

6. **No hardcoded secrets** — All API keys, DB passwords, and URIs must come exclusively from `settings.py` reading `.env`. No secrets in source files.

7. **CORS** — FastAPI `CORSMiddleware` must allow origin `http://localhost:3000` for all routes, all HTTP methods, and all headers.

8. **Idempotent data loading** — `data_loader.py` must be safe to call on every startup. Always check row count before loading. Use upsert (merge on PK) not plain insert.

9. **Google OAuth first run** — On first run the user must open `http://localhost:8000/auth/google` in a browser to complete the OAuth consent flow. The refresh token is auto-written to `.env` by the `/auth/callback` handler. All subsequent email sends happen automatically using the saved refresh token.

10. **Master data filename** — The Excel file must be named exactly `Bodigimar_Retailer_Master_Data_DE.xlsx` and placed in `backend/data/` before running `docker-compose up`. The data loader looks for this exact filename.
