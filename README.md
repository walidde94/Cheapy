# Cheapy

Cheapy is a proof-of-concept marketplace platform that ingests merchant offers, recommends the most relevant results to shoppers, and tracks cost-per-click (CPC) billing events. The project is organised as a FastAPI backend, a Next.js frontend, and a Celery-based background task runner for retraining the recommendation model.

## Project structure

```
backend/               FastAPI application, SQLModel data layer, Celery tasks, tests
frontend/              Next.js UI that consumes the Cheapy APIs
.github/workflows/     Continuous integration pipelines
Makefile               Convenience commands for local development
```

## Getting started

### Prerequisites

* Python 3.11+
* Node.js 20+
* Redis (for Celery background jobs)

### Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`. Use the interactive docs at `/docs` to explore endpoints.

### Frontend setup

```bash
cd frontend
npm install
npm run dev
```

The Next.js app will run at `http://localhost:3000` and automatically proxies API requests to the backend via the `NEXT_PUBLIC_API_BASE_URL` environment variable.

### Background tasks

Cheapy schedules periodic recommendation refreshes via Celery. Run the worker after starting Redis:

```bash
# Start Redis locally or via Docker first
redis-server

# In another terminal
cd backend
source .venv/bin/activate
celery -A app.services.tasks.celery_app worker --beat --loglevel=info
```

The included `refresh_recommendations` task retrains the TF-IDF model on a schedule defined in your Celery beat configuration.

## Data model overview

* **Merchant** – seller profile containing contact information and associated offers.
* **Offer** – individual product listing with pricing, availability, metadata payload, and timestamps.
* **ClickEvent** – shopper click record storing the query context and CPC charge.
* **BillingLedger** – aggregate spend per merchant updated by click events.

The schema is managed via SQLModel (SQLAlchemy + Pydantic) and persists to SQLite by default.

## Key backend capabilities

* Offer ingestion API (`POST /offers`, `PUT /offers/{id}`) with validation and automatic recommendation model refresh.
* Recommendation endpoint (`GET /offers/recommendations`) backed by a TF-IDF embedding model.
* Click tracking API (`POST /clicks`) that creates CPC events and updates merchant billing ledgers.
* Background Celery task that retrains the recommender using the latest offers.

## Frontend features

* Search landing page with keyword entry and price/availability filters.
* Offer list component that renders recommendation results and invokes CPC tracking before redirecting shoppers to merchant sites.
* Offer detail page that deep-links to specific listings while preserving click tracking.

## Testing & linting

Run the automated checks locally:

```bash
# Backend tests and linting
make test
make lint

# Frontend linting
cd frontend
npm run lint
```

Continuous integration executes the same checks via GitHub Actions on every push and pull request.

## Deployment strategy

1. **Containerisation** – Package backend, frontend, and Celery worker into Docker images. A sample approach is to use multi-stage builds for the Next.js static bundle and a slim Python runtime for FastAPI.
2. **Orchestration** – Deploy containers to a managed Kubernetes cluster (e.g., AWS EKS, GCP GKE, or Azure AKS). Use separate deployments for the API, frontend, and worker, fronted by an Ingress controller.
3. **Database & caching** – Use a managed Postgres instance for persistence and managed Redis for Celery broker/beat.
4. **Environment management** – Configure secrets (database URLs, API keys, Redis credentials) via Kubernetes Secrets or a cloud secret manager. Expose runtime configuration (e.g., `NEXT_PUBLIC_API_BASE_URL`) through environment variables.
5. **Observability** – Instrument with OpenTelemetry or similar tooling for request metrics and integrate with a logging stack (e.g., ELK, Datadog).

## Onboarding new sellers

1. Collect merchant details (name, contact email, website) and create a `Merchant` record via admin tooling or direct database insertion.
2. Provide the merchant with API credentials (API key or OAuth token) for authenticated access to the offer ingestion endpoints.
3. Share the offer ingestion specification (`POST /offers`, `PUT /offers/{id}`) including required fields, metadata conventions, and CPC guidelines.
4. Establish billing terms, ensuring CPC values are sent as part of click tracking or stored in offer metadata.
5. Monitor onboarding via analytics dashboards that expose offer counts, approval status, and click-through spend.

## Additional resources

* FastAPI docs – https://fastapi.tiangolo.com/
* Next.js docs – https://nextjs.org/docs
* Celery docs – https://docs.celeryq.dev/
