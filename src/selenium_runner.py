from datetime import datetime
from pathlib import Path
import time
from urllib.parse import urlparse


def get_default_mock_url():
    mock_path = Path(__file__).resolve().parent.parent / "mock_site" / "index.html"
    return mock_path.as_uri()


def _is_safe_local_url(url):
    parsed = urlparse(url)
    return parsed.scheme == "file" or (
        parsed.scheme in {"http", "https"} and parsed.hostname in {"localhost", "127.0.0.1"}
    )


def run_selenium_demo(journey, passengers_df, target_url=None, step_delay=0.4, keep_open=True, log_fn=None):
    url = target_url or get_default_mock_url()
    if not _is_safe_local_url(url):
        raise ValueError("Safety check: only local mock URLs (file://, localhost, 127.0.0.1) are allowed.")

    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import Select, WebDriverWait

    logs = []

    def log(msg):
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
        logs.append(line)
        print(line)
        if log_fn:
            log_fn(line)

    options = Options()
    if keep_open:
        options.add_experimental_option("detach", True)
    options.add_argument("--start-maximized")

    log("Launching Chrome via Selenium Manager...")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)

    def fill(el_id, value):
        el = wait.until(EC.visibility_of_element_located((By.ID, el_id)))
        el.clear()
        el.send_keys(str(value))

    def set_date(el_id, iso_date):
        el = wait.until(EC.visibility_of_element_located((By.ID, el_id)))
        driver.execute_script(
            "arguments[0].value = arguments[1];"
            "arguments[0].dispatchEvent(new Event('input', { bubbles: true }));"
            "arguments[0].dispatchEvent(new Event('change', { bubbles: true }));",
            el, str(iso_date),
        )

    def pick(el_id, text):
        el = wait.until(EC.visibility_of_element_located((By.ID, el_id)))
        Select(el).select_by_visible_text(str(text))

    log(f"Opening {url}")
    driver.get(url)
    time.sleep(step_delay)

    # Step 1: Journey & Quota
    log("Filling Step 1: Journey details...")
    fill("train_number", journey.get("Train Number", ""))
    fill("source_station", journey.get("Source Station", ""))
    fill("destination_station", journey.get("Destination Station", ""))
    set_date("journey_date", journey.get("Journey Date", ""))
    pick("travel_class", str(journey.get("Class", "SL")).upper())
    pick("quota", str(journey.get("Quota", "TATKAL")).upper())
    time.sleep(step_delay)

    driver.find_element(By.ID, "btn-to-step2").click()
    log("Moved to Step 2: Passengers.")
    time.sleep(step_delay)

    # Step 2: Passengers
    for idx, pax in enumerate(passengers_df.to_dict(orient="records"), start=1):
        if idx > 1:
            driver.find_element(By.ID, "btn-add-passenger").click()
            time.sleep(step_delay)
        log(f"Filling Passenger {idx}: {pax.get('Name', '')}")
        fill(f"pax_name_{idx}", pax.get("Name", ""))
        fill(f"pax_age_{idx}", pax.get("Age", ""))
        pick(f"pax_gender_{idx}", pax.get("Gender", "Male"))
        pick(f"pax_berth_{idx}", pax.get("Berth Preference", "No Preference"))
        pick(f"pax_food_{idx}", pax.get("Food Choice", "No Food"))
        time.sleep(step_delay)

    if journey.get("Mobile"):
        fill("contact_mobile", journey["Mobile"])
    if journey.get("Email"):
        fill("contact_email", journey["Email"])
    time.sleep(step_delay)

    driver.find_element(By.ID, "btn-to-step3").click()
    log("STOPPED at Step 3 (Manual Review). Check the box and confirm manually in Chrome!")

    if not keep_open:
        time.sleep(2)
        driver.quit()

    return logs