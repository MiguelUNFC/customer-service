from pathlib import Path
from datetime import datetime
import re
import yaml
from typing import List, Tuple, Dict, Any

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ---------------------------- CONFIG ---------------------------------
PORTAL_URL = "https://capreit.residentonline.ca/"
FAST_WAIT = 25

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
YAML_IN  = DATA_DIR / "credentials.yaml"       # read from here
YAML_OUT = DATA_DIR / "credentials.yaml.bak"   # write updates here

# Pre-login/landing close
PRE_CLOSE_BTN_XPATH = "//*[@id='close-button']/div/span"

# Tile to open News/Notices
NOTICES_TILE_XPATH  = "//*[@id='root']/div[2]/div[2]/div/div/div/div/div[1]/div[6]/div[2]/div/div"

# Card list base; we probe .../div[i] until it stops existing
CARD_BASE = "/html/body/div[3]/div[2]/div[3]/div/div/div/div/div/div"

# For each card index i:
def title_xpath(i): return f"{CARD_BASE}[{i}]/div/div[1]/span[1]"          # your corrected title
def date_xpath(i):  return f"{CARD_BASE}[{i}]/div/div[1]/span[2]/div/div/p" # your corrected date
def body_xpath(i):  return f"{CARD_BASE}[{i}]/div/div[2]/div/p"             # your corrected body/details

# Post actions (best effort)
POST_CLOSE_MODAL  = "/html/body/div[3]/div[2]/div[4]/button/div/span/span"
HEADER_MENU_BTN   = "//*[@id='root']/div[2]/div[1]/header/div/div/button/div/div[2]"
HEADER_MENU_ITEM6 = "//*[@id='root']/div[2]/div[1]/header/div/div/div/div/div/ul/li[6]/span[2]"
# ---------------------------------------------------------------------


# ---------- YAML helpers ----------
def load_yaml(path: Path) -> Dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))

def list_user_nodes(doc: Dict[str, Any]) -> List[Tuple[str, Dict[str, Any]]]:
    """
    Returns a list of (label_chain, user_node_dict) for every user
    that has 'email' and 'password'. label_chain like 'Eglinton > 411-HC02'.
    """
    out: List[Tuple[str, Dict[str, Any]]] = []

    def walk(node, chain):
        if isinstance(node, dict):
            if "email" in node and "password" in node:
                out.append((" > ".join(chain), node))
                return
            for k, v in node.items():
                walk(v, chain + [str(k)])
        elif isinstance(node, list):
            for idx, v in enumerate(node):
                walk(v, chain + [f"[{idx}]"])

    walk(doc, [])
    return out

def dump_yaml(path: Path, doc: Dict[str, Any]) -> None:
    path.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")


# ---------- scraping helpers ----------
def parse_portal_date(s: str):
    """
    Accepts strings like 'Posted on Sep 11, 2025' and returns (raw, datetime or None).
    """
    s = (s or "").strip()
    # Try extracting the 'Mon DD, YYYY' first
    m = re.search(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},\s+\d{4}", s)
    if m:
        try:
            return s, datetime.strptime(m.group(0), "%b %d, %Y")
        except Exception:
            pass
    # Fallbacks
    if s.lower().startswith("posted on "):
        try:
            return s, datetime.strptime(s[10:].strip(), "%b %d, %Y")
        except Exception:
            return s, None
    return s, None

def safe_text(driver, xp: str) -> str:
    els = driver.find_elements(By.XPATH, xp)
    return els[0].text.strip() if els else ""

def new_driver():
    opts = Options()
    opts.headless = False
    opts.add_argument("--start-maximized")
    opts.add_experimental_option("detach", True)
    opts.set_capability("pageLoadStrategy", "eager")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)


def process_one_user(label: str, node: Dict[str, Any]) -> Dict[str, Any]:
    """
    Logs in with this user's creds, scrapes announcements, returns a snapshot dict:
      {
        last_run_iso, total_cards, latest_date, latest_count, latest_items: [{title,date,body}]
      }
    """
    email_val = node["email"]
    pass_val  = node["password"]

    driver = new_driver()
    try:
        # Visit + document ready
        driver.get(PORTAL_URL)
        WebDriverWait(driver, FAST_WAIT).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete")
        )

        # Optional pre-login close
        try:
            WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, PRE_CLOSE_BTN_XPATH))
            ).click()
            print(f"[{label}] Pre-login banner closed ✅")
        except Exception:
            pass

        # Login
        email_el = WebDriverWait(driver, FAST_WAIT).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='email'], #Email, input[name='Email']"))
        )
        pass_el = WebDriverWait(driver, FAST_WAIT).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='password'], #Password, input[name='Password']"))
        )
        email_el.clear(); email_el.send_keys(email_val)
        pass_el.clear();  pass_el.send_keys(pass_val)
        WebDriverWait(driver, FAST_WAIT).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit'], input[type='submit']"))
        ).click()
        WebDriverWait(driver, FAST_WAIT).until(lambda d: d.current_url != PORTAL_URL)
        print(f"[{label}] Logged in ✅")

         # click close button
        close_btn = WebDriverWait(driver, FAST_WAIT).until(
        EC.element_to_be_clickable((By.XPATH, "//*[@id='close-button']/div/span"))
        )
        close_btn.click()
        print("Clicked close button ✅")

        # Open Notices/News
        WebDriverWait(driver, FAST_WAIT).until(
            EC.element_to_be_clickable((By.XPATH, NOTICES_TILE_XPATH))
        ).click()
        print(f"[{label}] Opened Notices ✅")

        # Iterate cards using your absolute pattern .../div[i]
        items = []
        i = 1
        while True:
            base = f"{CARD_BASE}[{i}]"
            if not driver.find_elements(By.XPATH, base):
                break
            title = safe_text(driver, title_xpath(i))
            date_text = safe_text(driver, date_xpath(i))
            body = safe_text(driver, body_xpath(i))
            _, dt = parse_portal_date(date_text)
            items.append({"idx": i, "title": title, "date": date_text, "dt": dt, "body": body})
            i += 1

        total_cards = len(items)
        print(f"[{label}] Found {total_cards} card(s).")

        # Selection: if many share latest date -> take all; else just the most recent
        latest_item = sorted(items, key=lambda x: (x["dt"] is not None, x["dt"]), reverse=True)[0] if items else None
        latest_date_display = latest_item["date"] if latest_item else ""
        selected = []
        if latest_item:
            same_date = [x for x in items if x["date"] == latest_item["date"]]
            selected = same_date if len(same_date) > 1 else [latest_item]

        snapshot = {
            "last_run_iso": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "total_cards": total_cards,
            "latest_date": latest_date_display,
            "latest_count": len(selected),
            "latest_items": [{"title": x["title"], "date": x["date"], "body": x["body"]} for x in selected],
        }

        # Post actions you asked for (best effort)
        for xp, label_step in [
            (POST_CLOSE_MODAL,  "Close modal"),
            (HEADER_MENU_BTN,   "Open header menu"),
            (HEADER_MENU_ITEM6, "Click menu item 6"),
        ]:
            try:
                WebDriverWait(driver, FAST_WAIT).until(
                    EC.element_to_be_clickable((By.XPATH, xp))
                ).click()
                print(f"[{label}] {label_step} ✅")
            except Exception as e:
                print(f"[{label}] {label_step} skipped: {e}")

        return snapshot

    finally:
        try:
            driver.quit()
        except Exception:
            pass


def main():
    # 1) Read YAML (.yaml)
    full_yaml = load_yaml(YAML_IN)
    users = list_user_nodes(full_yaml)
    if not users:
        print("No users found in credentials.yaml")
        return

    print(f"Discovered {len(users)} user(s).")

    # 2) Process each user and attach snapshot INSIDE the user node
    for label, node in users:
        print(f"\n--- Processing {label} ---")
        try:
            snapshot = process_one_user(label, node)
            node["news_snapshot"] = snapshot
            # Console summary
            print(f"[{label}] last_run_iso : {snapshot['last_run_iso']}")
            print(f"[{label}] total_cards  : {snapshot['total_cards']}")
            print(f"[{label}] latest_date  : {snapshot['latest_date']}")
            print(f"[{label}] latest_count : {snapshot['latest_count']}")
            for j, it in enumerate(snapshot["latest_items"], 1):
                print(f"[{label}] [{j}] {it['title']} | {it['date']}")
        except Exception as e:
            print(f"[{label}] ERROR: {e}")
            node["news_snapshot"] = {
                "last_run_iso": datetime.utcnow().isoformat(timespec="seconds") + "Z",
                "error": str(e),
            }

    # 3) Write the UPDATED YAML to .bak (not overwriting .yaml)
    dump_yaml(YAML_OUT, full_yaml)
    print(f"\nAll done. Updated snapshots written to: {YAML_OUT}")


if __name__ == "__main__":
    main()
