# DPDP Shield
Privacy guard for LLM applications. It supports selected DPDP principles and does not claim compliance or certification. Use synthetic data only.

**Status: Phase 1 (foundation).** No detection or LLM features yet.

## Run with Docker
    ./scripts/setup-env.sh
    docker compose up --build -d
    curl http://127.0.0.1:4000/api/v1/health/ready
    docker compose down        # add -v to delete the database

## Tests (Node 22, Python 3.12)
    cd backend && npm ci && npm test
    cd ai-service && python3 -m venv .venv && . .venv/bin/activate
    pip install -r requirements-dev.txt && pytest

See `docs/API_SPEC.md` and `docs/ARCHITECTURE.md`.
