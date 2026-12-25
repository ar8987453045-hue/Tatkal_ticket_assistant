import time


def build_summary_text(journey, passengers_df):
    lines = [
        "=== DEMO BOOKING SUMMARY (FROM EXCEL) ===",
        f"Train Number : {journey.get('Train Number', '')}",
        f"Route        : {journey.get('Source Station', '')} -> {journey.get('Destination Station', '')}",
        f"Journey Date : {journey.get('Journey Date', '')}",
        f"Class / Quota: {journey.get('Class', '')} / {journey.get('Quota', '')}",
        f"Mobile       : {journey.get('Mobile', '')}",
        f"Email        : {journey.get('Email', '')}",
        "",
        "--- Passengers ---",
    ]
    for i, row in passengers_df.reset_index(drop=True).iterrows():
        lines.append(
            f"{i + 1}. {row.get('Name', '')} | Age: {row.get('Age', '')} | "
            f"{row.get('Gender', '')} | Berth: {row.get('Berth Preference', '')} | "
            f"Food: {row.get('Food Choice', '')}"
        )
    return "\n".join(lines)


def build_tab_sequence(journey):
    return [
        str(journey.get("Train Number", "")),
        str(journey.get("Source Station", "")),
        str(journey.get("Destination Station", "")),
        str(journey.get("Journey Date", "")),
    ]


def type_text_into_active_window(text, countdown=5, interval=0.02, on_status=None):
    import pyautogui

    pyautogui.FAILSAFE = True  # Move mouse to TOP-LEFT corner to abort instantly!
    pyautogui.PAUSE = 0.15

    for sec in range(countdown, 0, -1):
        if on_status:
            on_status(f"Click into Notepad now... starting in {sec}s")
        time.sleep(1)

    if on_status:
        on_status("Typing... (slam mouse to TOP-LEFT corner to abort)")
    pyautogui.write(text, interval=interval)


def type_fields_with_tab(fields, countdown=5, interval=0.03, on_status=None):
    import pyautogui

    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.2

    for sec in range(countdown, 0, -1):
        if on_status:
            on_status(f"Click the first input field now... starting in {sec}s")
        time.sleep(1)

    for i, val in enumerate(fields):
        if on_status:
            on_status(f"Typing field {i + 1}/{len(fields)}: {val}")
        pyautogui.write(str(val), interval=interval)
        if i < len(fields) - 1:
            pyautogui.press("tab")