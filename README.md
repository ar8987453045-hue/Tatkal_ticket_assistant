# Tatkal Ticket Booking Assistant (Local Educational Demo)

An Excel-driven Python automation demo built with **Streamlit**, **pandas / openpyxl**, **Selenium**, and **PyAutoGUI**.

> **Disclaimer:** Automated booking bots on live IRCTC violate IRCTC's Terms of Service and can violate Section 143 of the Indian Railways Act.  
> This project strictly targets the bundled **local mock booking simulator** (`mock_site/index.html`), does **not** bypass CAPTCHAs or payment gates, and pauses at a **manual human review** checkpoint.

## Features
- **Excel Integration:** Download a sample `.xlsx` template, upload your own (`Journey` + `Passengers` sheets), edit live, validate, and export back to `.xlsx`.
- **Streamlit Dashboard:** Clean 3-tab web interface (`app.py`).
- **Selenium Auto-Fill (Local Only):** Opens Chrome and fills the local demo portal from Excel data, stopping at Step 3 for manual confirmation.
- **PyAutoGUI Helper (Local Only):** Safe keyboard typing demos (`FAILSAFE = True`) for Notepad summaries and Tab-sequence input.

## Project Structure
```text
Tatkal_ticket/
├── app.py                     # Streamlit dashboard
├── generate_sample_excel.py   # Creates data/sample_booking.xlsx
├── requirements.txt
├── mock_site/
│   └── index.html             # Local demo booking simulator
└── src/
    ├── __init__.py
    ├── excel_handler.py       # Excel load, validate, export
    ├── selenium_runner.py     # Chrome auto-fill (local-only guard)
    └── pyautogui_helper.py    # Safe PyAutoGUI keyboard helper
```

## Run Locally (Windows / VS Code)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate_sample_excel.py
streamlit run app.py
```
Then open `http://localhost:8501`.

> **Note:** When hosted on Streamlit Community Cloud, Excel upload, editing, validation, and export work online. **Selenium** and **PyAutoGUI** only work when run locally on your own computer.