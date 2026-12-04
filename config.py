"""Central configuration: paths, brand palette, region mapping."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
VIS = ROOT / "visualizations"
REPORTS = ROOT / "reports"

RAW_FILES = {
    "aggregated_transaction": RAW / "aggregated_transaction.csv",
    "aggregated_user": RAW / "aggregated_user.csv",
    "map_transaction": RAW / "map_transaction.csv",
    "map_user": RAW / "map_user.csv",
    "top_transaction": RAW / "top_transaction.csv",
    "top_user": RAW / "top_user.csv",
}

# PhonePe-inspired palette
PURPLE, DEEP_PURPLE, NAVY = "#5F259F", "#3B1670", "#0F1B3D"
LIGHT_GREY, MID_GREY, WHITE, ACCENT = "#F2F2F7", "#9A9AB0", "#FFFFFF", "#A77BDB"
PALETTE = [PURPLE, "#8A4FD6", ACCENT, NAVY, "#4A5A8A", "#C9B3EA", MID_GREY, "#2E7D6B"]

# Analyst-defined geographic grouping (NOT part of the source data; documented in README).
REGION_MAP = {
    "North": ["Delhi", "Haryana", "Himachal Pradesh", "Punjab", "Rajasthan", "Uttarakhand",
              "Chandigarh", "Jammu & Kashmir", "Ladakh"],
    "Central": ["Chhattisgarh", "Madhya Pradesh", "Uttar Pradesh"],
    "East": ["Bihar", "Jharkhand", "Odisha", "West Bengal"],
    "West": ["Goa", "Gujarat", "Maharashtra", "Dadra & Nagar Haveli & Daman & Diu"],
    "South": ["Andhra Pradesh", "Karnataka", "Kerala", "Tamil Nadu", "Telangana", "Puducherry"],
    "North-East": ["Arunachal Pradesh", "Assam", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
                   "Sikkim", "Tripura"],
    "Islands": ["Andaman & Nicobar Islands", "Lakshadweep"],
}
STATE_TO_REGION = {s: r for r, states in REGION_MAP.items() for s in states}
