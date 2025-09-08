# runner/booking.py
import os, csv, re, time
from typing import List, Dict, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ==== CONFIG (move to env later if you want) ====
ADMIN_EMAIL = "olga.pak@mygeorgian.ca"
ADMIN_PASSWORD = "3451427oO"

OUTPUT_DIR = r"C:\Users\sacbe\OneDrive\Desktop\HousingHarrington\automation\cancellation_tables"
# ===============================================

def _make_driver(headless: bool = True) -> webdriver.Chrome:
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1400,1000")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)

def _login_if_needed(driver: webdriver.Chrome) -> None:
    wait = WebDriverWait(driver, 20)
    try:
        email = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@type="email" or @name="email"]')))
        pwd   = driver.find_element(By.XPATH, '//input[@type="password" or @name="password"]')
        email.clear(); email.send_keys(ADMIN_EMAIL)
        pwd.clear();   pwd.send_keys(ADMIN_PASSWORD)
        try:
            driver.find_element(By.XPATH, '//button[@type="submit"]').click()
        except:
            driver.find_element(By.XPATH, '//input[@type="submit"]').click()
        time.sleep(2)
    except Exception:
        # already logged in
        pass

def _open_booking_modal_and_payments(driver: webdriver.Chrome, booking_id: str) -> None:
    """Open report page for ?s=<booking_id>, click row action → first link, switch to Payments tab."""
    url = f"https://www.harringtonhousing.com/admin/module/report/booking?s={booking_id}"
    driver.get(url)
    wait = WebDriverWait(driver, 25)
    wait.until(EC.presence_of_element_located((By.XPATH, '//table//tbody')))

    # Row action (first row, col 12) → first link
    btn = wait.until(EC.element_to_be_clickable((By.XPATH,
        '//*[@id="app"]/div[3]/div/div[6]/div[2]/div/table/tbody/tr/td[12]/div[1]/button'
    )))
    btn.click()
    link = wait.until(EC.element_to_be_clickable((By.XPATH,
        '//*[@id="app"]/div[3]/div/div[6]/div[2]/div/table/tbody/tr/td[12]/div[1]/div/a[1]'
    )))
    link.click()

    # Payments tab (4th tab or by text)
    try:
        tab = wait.until(EC.element_to_be_clickable((By.XPATH,
            '//div[starts-with(@id,"modal-booking-") and contains(@class,"show")]//ul//a[contains(normalize-space(.),"Payments")]'
        )))
        tab.click()
    except Exception:
        tab = wait.until(EC.element_to_be_clickable((By.XPATH,
            '//div[starts-with(@id,"modal-booking-") and contains(@class,"show")]//ul/li[4]/a'
        )))
        tab.click()

def _parse_ul_rows(driver: webdriver.Chrome, booking_id: str) -> List[Dict[str, str]]:
    """Scrape the list items at //*[@id='booking-payment-plan-api-<ID>']/div/div/div/div/ul"""
    wait = WebDriverWait(driver, 15)
    ul_xpath = f'//*[@id="booking-payment-plan-api-{booking_id}"]/div/div/div/div/ul'
    ul = wait.until(EC.presence_of_element_located((By.XPATH, ul_xpath)))

    rows = []
    for li in ul.find_elements(By.XPATH, "./li"):
        cols = li.find_elements(By.XPATH, './/div[contains(@class,"label")]')
        if len(cols) < 4:
            continue
        title = cols[0].text.strip()
        amount = cols[1].text.strip()
        paid   = cols[2].text.strip()
        due    = cols[3].text.strip()
        if not (title or amount or paid or due):
            continue
        rows.append({"title": title, "amount": amount, "paid": paid, "due_date": due})
    return rows

def _parse_totals(driver: webdriver.Chrome, booking_id: str) -> Dict[str, str]:
    """Totals (Total / Paid / Remain) appear below the table inside the same container; parse textually."""
    container = driver.find_element(By.XPATH,
        f'//*[@id="booking-payment-plan-api-{booking_id}"]'
    )
    text = container.text
    # very forgiving regexes
    def find(label):
        m = re.search(rf'{label}\s+([A-Z]?\$?[0-9,\.]+)', text, flags=re.I)
        return m.group(1) if m else ""
    return {"total": find("Total"), "paid": find("Paid"), "remain": find("Remain")}

def _save_csv(booking_id: str, rows: List[Dict[str,str]], totals: Dict[str,str]) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{booking_id}_table.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "Amount", "Paid", "Due Date"])
        for r in rows:
            writer.writerow([r["title"], r["amount"], r["paid"], r["due_date"]])
        writer.writerow([])
        writer.writerow(["Total", totals.get("total","")])
        writer.writerow(["Paid",  totals.get("paid","")])
        writer.writerow(["Remain",totals.get("remain","")])
    return path

def scrape_booking_payments(booking_id: str) -> Dict[str, Any]:
    """Public entrypoint: run Selenium, save CSV, return parsed data."""
    driver = _make_driver(headless=True)
    try:
        # touch report once to trigger possible login
        driver.get("https://www.harringtonhousing.com/admin/module/report/booking")
        _login_if_needed(driver)
        _open_booking_modal_and_payments(driver, booking_id)

        rows   = _parse_ul_rows(driver, booking_id)
        totals = _parse_totals(driver, booking_id)
        csv_path = _save_csv(booking_id, rows, totals)

        # Print to terminal for visibility
        print(f"\nBooking {booking_id} — Payments")
        for r in rows:
            print(f"{r['title']:<18} {r['amount']:<10} {r['paid']:<8} {r['due_date']}")
        print(f"Totals: Total={totals.get('total')}  Paid={totals.get('paid')}  Remain={totals.get('remain')}")
        print(f"Saved: {csv_path}\n")

        return {"booking_id": booking_id, "rows": rows, "totals": totals, "csv_path": csv_path}
    finally:
        driver.quit()
