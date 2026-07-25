"""
Mock API — simulates a real backend serving patient/claim records.
Run with: uvicorn app:app --reload --port 8001
"""

import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Claim Status Mock API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path(__file__).parent / "data.json"


def _load_records() -> list[dict]:
    """Read records fresh from disk each time (easy to edit while running)."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/records")
def get_records():
    """Return all patient/claim records as a JSON array."""
    return _load_records()


@app.get("/health")
def health_check():
    """Simple health-check endpoint."""
    return {"status": "ok"}
