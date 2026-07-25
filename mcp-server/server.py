"""
MCP Server — exposes get_patient_records and match_patient tools
for the ElevenLabs Conversational AI agent.

Run with: python server.py
"""

import os
import json
import httpx
from mcp.server.fastmcp import FastMCP
from matcher import match_patient as _match

# ── Configuration ────────────────────────────────────────────
MOCK_API_URL = os.getenv("MOCK_API_URL", "http://localhost:8001")

# Initialise MCP server
mcp = FastMCP(
    name="claim-status-mcp",
    host="0.0.0.0",
    port=8002,
    instructions=(
        "This MCP server provides tools to look up patient insurance claim "
        "statuses. Use get_patient_records to fetch all records at the start "
        "of a conversation, then use match_patient to verify a caller's "
        "identity and retrieve their claim status."
    ),
)

# ── In-memory cache of records (refreshed per-conversation) ──
_cached_records: list[dict] = []


# ── Tool 1: Fetch all patient records ────────────────────────

@mcp.tool()
async def get_patient_records() -> str:
    """
    Fetch all patient/claim records from the mock API.

    Call this tool once at the very beginning of the conversation
    to load the records into context. Returns a JSON array of
    patient objects, each containing: name, dob, member_id,
    claim_status.
    """
    global _cached_records
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{MOCK_API_URL}/records")
            resp.raise_for_status()

        _cached_records = resp.json()
        return json.dumps(_cached_records, indent=2)

    except httpx.HTTPError as exc:
        return json.dumps({
            "error": True,
            "message": f"Could not reach the backend API: {exc}",
        })


# ── Tool 2: Match a patient ─────────────────────────────────

@mcp.tool()
async def match_patient_tool(name: str, dob: str, member_id: str) -> str:
    """
    Verify a patient's identity and return their claim status.

    Parameters
    ----------
    name : str
        The patient's full name as spoken by the caller.
    dob : str
        The patient's date of birth as spoken (e.g. "May 14th 1990"
        or "1990-05-14").
    member_id : str
        The patient's Member ID (e.g. "MEM10234").

    Returns a JSON object:
      - On match:   {"matched": true,  "claim_status": "Approved"}
      - No match:   {"matched": false}

    All 3 fields must match the SAME record for a positive match.
    Call this tool only AFTER you have collected all 3 pieces of
    information from the caller.
    """
    # If records haven't been fetched yet, try fetching now
    if not _cached_records:
        await get_patient_records()

    result = _match(name, dob, member_id, _cached_records)
    return json.dumps(result)


# ── Entry point ──────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run(transport="sse")
