from datetime import date, timedelta
from io import BytesIO
import re

import pandas as pd

JOURNEY_COLUMNS = [
    "Train Number", "Source Station", "Destination Station",
    "Journey Date", "Class", "Quota", "Mobile", "Email",
]
PASSENGER_COLUMNS = ["Name", "Age", "Gender", "Berth Preference", "Food Choice"]

VALID_CLASSES = ["SL", "3A", "3E", "2A", "1A", "CC", "2S"]
VALID_QUOTAS = ["TATKAL", "GENERAL", "PREMIUM TATKAL", "LADIES"]
VALID_GENDERS = ["Male", "Female", "Other"]
VALID_BERTHS = ["No Preference", "Lower", "Middle", "Upper", "Side Lower", "Side Upper"]
VALID_FOOD = ["No Food", "Veg", "Non-Veg"]


def get_sample_data():
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    journey = {
        "Train Number": "12951",
        "Source Station": "NDLS",
        "Destination Station": "MMCT",
        "Journey Date": tomorrow,
        "Class": "3A",
        "Quota": "TATKAL",
        "Mobile": "9876543210",
        "Email": "demo@example.com",
    }
    passengers = pd.DataFrame([
        {"Name": "Aarav Sharma", "Age": 22, "Gender": "Male", "Berth Preference": "Side Lower", "Food Choice": "Veg"},
        {"Name": "Diya Verma", "Age": 21, "Gender": "Female", "Berth Preference": "Lower", "Food Choice": "Veg"},
    ], columns=PASSENGER_COLUMNS)
    return journey, passengers


def _clean_str(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    if isinstance(val, float) and val.is_integer():
        return str(int(val))
    return str(val).strip()


def _clean_date(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    try:
        return pd.to_datetime(val).strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return _clean_str(val)


def export_booking_to_excel_bytes(journey, passengers_df):
    buf = BytesIO()
    j_df = pd.DataFrame([{c: journey.get(c, "") for c in JOURNEY_COLUMNS}])
    p_df = passengers_df.reindex(columns=PASSENGER_COLUMNS).copy()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        j_df.to_excel(writer, sheet_name="Journey", index=False)
        p_df.to_excel(writer, sheet_name="Passengers", index=False)
    return buf.getvalue()


def generate_template_bytes():
    journey, passengers = get_sample_data()
    return export_booking_to_excel_bytes(journey, passengers)


def load_booking_excel(file_source):
    try:
        sheets = pd.read_excel(file_source, sheet_name=None, dtype=object)
    except Exception as exc:
        return {}, pd.DataFrame(columns=PASSENGER_COLUMNS), [f"Could not read Excel: {exc}"]

    if "Journey" not in sheets or "Passengers" not in sheets:
        return {}, pd.DataFrame(columns=PASSENGER_COLUMNS), ["Excel must contain 'Journey' and 'Passengers' sheets."]
    if sheets["Journey"].empty:
        return {}, pd.DataFrame(columns=PASSENGER_COLUMNS), ["'Journey' sheet is empty."]

    row0 = sheets["Journey"].iloc[0]
    journey = {}
    for col in JOURNEY_COLUMNS:
        raw = row0[col] if col in sheets["Journey"].columns else ""
        if col == "Journey Date":
            journey[col] = _clean_date(raw)
        elif col in {"Source Station", "Destination Station", "Class", "Quota"}:
            journey[col] = _clean_str(raw).upper()
        else:
            journey[col] = _clean_str(raw)

    pax_rows = []
    p_raw = sheets["Passengers"]
    for _, row in p_raw.iterrows():
        name = _clean_str(row["Name"]) if "Name" in p_raw.columns else ""
        age_str = _clean_str(row["Age"]) if "Age" in p_raw.columns else ""
        if not name and not age_str:
            continue
        pax_rows.append({
            "Name": name,
            "Age": int(float(age_str)) if age_str.replace(".", "", 1).isdigit() else age_str,
            "Gender": _clean_str(row["Gender"]) if "Gender" in p_raw.columns else "Male",
            "Berth Preference": _clean_str(row["Berth Preference"]) if "Berth Preference" in p_raw.columns else "No Preference",
            "Food Choice": _clean_str(row["Food Choice"]) if "Food Choice" in p_raw.columns else "No Food",
        })
    return journey, pd.DataFrame(pax_rows, columns=PASSENGER_COLUMNS), []


def validate_booking(journey, passengers_df):
    issues = []
    if not re.fullmatch(r"\d{5}", _clean_str(journey.get("Train Number"))):
        issues.append("Train Number must be exactly 5 digits (e.g., 12951).")
    if not _clean_str(journey.get("Source Station")):
        issues.append("Source Station is required.")
    if not _clean_str(journey.get("Destination Station")):
        issues.append("Destination Station is required.")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", _clean_date(journey.get("Journey Date"))):
        issues.append("Journey Date must be YYYY-MM-DD.")
    if _clean_str(journey.get("Class")).upper() not in VALID_CLASSES:
        issues.append(f"Class must be one of: {', '.join(VALID_CLASSES)}.")
    quota = _clean_str(journey.get("Quota")).upper()
    if quota not in VALID_QUOTAS:
        issues.append(f"Quota must be one of: {', '.join(VALID_QUOTAS)}.")
    mobile = _clean_str(journey.get("Mobile"))
    if mobile and not re.fullmatch(r"\d{10}", mobile):
        issues.append("Mobile must be 10 digits.")

    if passengers_df.empty:
        issues.append("Add at least 1 passenger.")
    else:
        max_pax = 4 if quota in {"TATKAL", "PREMIUM TATKAL"} else 6
        if len(passengers_df) > max_pax:
            issues.append(f"{quota} allows max {max_pax} passengers in this demo.")
        for i, row in passengers_df.reset_index(drop=True).iterrows():
            if not _clean_str(row.get("Name")):
                issues.append(f"Passenger {i + 1}: Name is required.")
            try:
                age = int(float(row.get("Age")))
                if not (1 <= age <= 120):
                    issues.append(f"Passenger {i + 1}: Age must be 1-120.")
            except (ValueError, TypeError):
                issues.append(f"Passenger {i + 1}: Invalid age.")
    return issues