import streamlit as st

from src.excel_handler import (
    VALID_BERTHS, VALID_CLASSES, VALID_FOOD, VALID_GENDERS, VALID_QUOTAS,
    export_booking_to_excel_bytes, generate_template_bytes,
    get_sample_data, load_booking_excel, validate_booking,
)
from src.pyautogui_helper import (
    build_summary_text, build_tab_sequence,
    type_fields_with_tab, type_text_into_active_window,
)
from src.selenium_runner import get_default_mock_url, run_selenium_demo

st.set_page_config(page_title="Tatkal Booking Assistant (Demo)", page_icon="🚆", layout="wide")
st.title("🚆 Excel-Driven Booking Assistant (Local Demo)")
st.warning(
    "Educational demo only: automates the local `mock_site/index.html` simulator "
    "and stops at manual review. Does NOT target IRCTC or bypass CAPTCHAs/payments."
)

if "journey" not in st.session_state:
    st.session_state.journey, st.session_state.passengers = get_sample_data()
if "last_sig" not in st.session_state:
    st.session_state.last_sig = None
if "logs" not in st.session_state:
    st.session_state.logs = []

# --- Sidebar ---
with st.sidebar:
    st.header("Excel File")
    st.download_button(
        "Download Sample Excel",
        data=generate_template_bytes(),
        file_name="sample_booking.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch",
    )
    uploaded = st.file_uploader("Upload filled .xlsx", type=["xlsx"])
    if uploaded is not None:
        sig = (uploaded.name, uploaded.size)
        if sig != st.session_state.last_sig:
            j_load, p_load, errs = load_booking_excel(uploaded)
            if errs:
                for e in errs:
                    st.error(e)
            else:
                st.session_state.journey, st.session_state.passengers = j_load, p_load
                st.session_state.last_sig = sig
                st.success(f"Loaded {uploaded.name}!")

    if st.button("Reset to Sample Data", use_container_width=True):
        st.session_state.journey, st.session_state.passengers = get_sample_data()
        st.session_state.last_sig = None
        st.rerun()

    st.divider()
    step_delay = st.slider("Selenium step delay (sec)", 0.0, 2.0, 0.4, 0.1)
    keep_open = st.checkbox("Keep Chrome open at manual step", value=True)

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["Excel Data & Validation", "Selenium Auto-Fill", "PyAutoGUI Helper"])

with tab1:
    j = st.session_state.journey
    c1, c2, c3, c4 = st.columns(4)
    train_no = c1.text_input("Train Number", j.get("Train Number", ""))
    src = c2.text_input("Source Station", j.get("Source Station", ""))
    dst = c3.text_input("Destination Station", j.get("Destination Station", ""))
    jdate = c4.text_input("Journey Date (YYYY-MM-DD)", j.get("Journey Date", ""))

    c5, c6, c7, c8 = st.columns(4)
    cls_val = j.get("Class", "3A").upper()
    q_val = j.get("Quota", "TATKAL").upper()
    tclass = c5.selectbox("Class", VALID_CLASSES, index=VALID_CLASSES.index(cls_val) if cls_val in VALID_CLASSES else 0)
    quota = c6.selectbox("Quota", VALID_QUOTAS, index=VALID_QUOTAS.index(q_val) if q_val in VALID_QUOTAS else 0)
    mobile = c7.text_input("Mobile", j.get("Mobile", ""))
    email = c8.text_input("Email", j.get("Email", ""))

    updated_j = {
        "Train Number": train_no.strip(),
        "Source Station": src.strip().upper(),
        "Destination Station": dst.strip().upper(),
        "Journey Date": jdate.strip(),
        "Class": tclass,
        "Quota": quota,
        "Mobile": mobile.strip(),
        "Email": email.strip(),
    }
    st.session_state.journey = updated_j

    st.subheader("Passengers")
    edited_p = st.data_editor(
        st.session_state.passengers,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Gender": st.column_config.SelectboxColumn("Gender", options=VALID_GENDERS),
            "Berth Preference": st.column_config.SelectboxColumn("Berth Preference", options=VALID_BERTHS),
            "Food Choice": st.column_config.SelectboxColumn("Food Choice", options=VALID_FOOD),
        },
    )
    st.session_state.passengers = edited_p

    issues = validate_booking(updated_j, edited_p)
    if issues:
        for iss in issues:
            st.error(iss)
    else:
        st.success("All details look valid and ready!")

    st.download_button(
        "Export Edited Data to Excel",
        data=export_booking_to_excel_bytes(updated_j, edited_p),
        file_name="updated_booking.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

with tab2:
    url = get_default_mock_url()
    st.code(url)
    issues = validate_booking(st.session_state.journey, st.session_state.passengers)
    if st.button("Run Selenium Demo Flow", type="primary", disabled=bool(issues)):
        st.session_state.logs = []
        box = st.empty()
        def push_log(line):
            st.session_state.logs.append(line)
            box.code("\n".join(st.session_state.logs))
        try:
            with st.spinner("Running Selenium..."):
                run_selenium_demo(
                    st.session_state.journey,
                    st.session_state.passengers,
                    target_url=url,
                    step_delay=step_delay,
                    keep_open=keep_open,
                    log_fn=push_log,
                )
            st.success("Done! Review and confirm manually in Chrome.")
        except Exception as exc:
            st.error(f"Error: {exc}")
    elif st.session_state.logs:
        st.code("\n".join(st.session_state.logs))

with tab3:
    st.info("Safety: `FAILSAFE = True` — move your mouse to the top-left corner to abort immediately.")
    countdown = st.slider("Countdown (seconds)", 3, 10, 5)
    summary = build_summary_text(st.session_state.journey, st.session_state.passengers)
    st.code(summary)
    if st.button("Type Summary into Notepad (Demo)"):
        status = st.empty()
        try:
            type_text_into_active_window(summary, countdown=countdown, on_status=status.info)
            status.success("Finished typing!")
        except Exception as exc:
            status.error(f"Stopped: {exc}")

    fields = build_tab_sequence(st.session_state.journey)
    st.code("  [TAB]  ".join(fields))
    if st.button("Type 4 Journey Fields with TAB"):
        status2 = st.empty()
        try:
            type_fields_with_tab(fields, countdown=countdown, on_status=status2.info)
            status2.success("Finished Tab-sequence!")
        except Exception as exc:
            status2.error(f"Stopped: {exc}")