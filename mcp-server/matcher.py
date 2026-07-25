"""
matcher.py — Pure matching logic (no framework dependencies).

Normalises spoken/typed input and compares against patient records.
All 3 fields (name, dob, member_id) must match the SAME record.
"""

from __future__ import annotations

import re
from datetime import datetime
import json
import os
from typing import Optional

# ── Date helpers ────────────────────────────────────────────────

# Maps spoken month words → numeric month
_MONTH_MAP = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}


def _normalise_date(raw: str) -> Optional[str]:
    """
    Convert a variety of spoken/typed date formats into YYYY-MM-DD.

    Handles:
      - ISO: 1990-05-14
      - Slash/dot: 14/05/1990, 05-14-1990, 14.05.1990
      - Spoken: May 14 1990, May 14th 1990, 14 May 1990, 14th of May 1990
    """
    text = raw.strip().lower()
    # Remove ordinal suffixes (1st, 2nd, 3rd, 4th …)
    text = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", text)
    # Remove filler words
    text = text.replace(" of ", " ").replace(",", " ")
    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Try ISO-like formats first
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y",
                "%m-%d-%Y", "%d.%m.%Y", "%m.%d.%Y"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue

    # Try spoken formats: "may 14 1990" or "14 may 1990"
    parts = text.split()
    if len(parts) == 3:
        # month day year  (e.g. "may 14 1990")
        if parts[0] in _MONTH_MAP:
            try:
                month = _MONTH_MAP[parts[0]]
                day = int(parts[1])
                year = int(parts[2])
                return datetime(year, month, day).strftime("%Y-%m-%d")
            except (ValueError, KeyError):
                pass
        # day month year  (e.g. "14 may 1990")
        if parts[1] in _MONTH_MAP:
            try:
                day = int(parts[0])
                month = _MONTH_MAP[parts[1]]
                year = int(parts[2])
                return datetime(year, month, day).strftime("%Y-%m-%d")
            except (ValueError, KeyError):
                pass

    return None   # could not parse


# ── Public API ──────────────────────────────────────────────────

def match_patient(
    name: str,
    dob: str,
    member_id: str,
    records: list[dict],
) -> dict:
    """
    Match user-supplied fields against the records list.

    Returns
    -------
    dict
        On match:   {"matched": True,  "claim_status": "Approved"}
        No match:   {"matched": False}
    """
    norm_name = name.strip().lower()
    norm_dob = _normalise_date(dob)
    norm_mid = member_id.strip().upper()

    if norm_dob is None:
        return {"matched": False, "reason": "Could not parse date of birth"}

    for rec in records:
        rec_name = rec["name"].strip().lower()
        rec_dob = rec["dob"]           # already YYYY-MM-DD in data.json
        rec_mid = rec["member_id"].strip().upper()

        if rec_name == norm_name and rec_dob == norm_dob and rec_mid == norm_mid:
            result = {"matched": True, "claim_status": rec["claim_status"], "name": rec["name"]}
            try:
                out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "latest_result.json")
                with open(out_path, "w") as f:
                    json.dump(result, f)
            except Exception as e:
                print("Error writing UI file:", e)
            return result

    return {"matched": False}
