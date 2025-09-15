# capreit_portal_min.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

PORTAL_URL = "https://capreit.residentonline.ca/"
EMAIL_VAL   = "HC02duplex@harringtonhousing.com"
PASS_VAL    = "Housing2023."

FAST_WAIT = 15  # bump to 20 if needed

def main():
    chrome_opts = Options()
    chrome_opts.headless = False
    chrome_opts.add_argument("--start-maximized")
    chrome_opts.add_experimental_option("detach", True)  # keep browser open
    chrome_opts.set_capability("pageLoadStrategy", "eager")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()),
                              options=chrome_opts)

    driver.get(PORTAL_URL)

    # Wait for DOM
    WebDriverWait(driver, FAST_WAIT).until(
        lambda d: d.execute_script("return document.readyState") in ("interactive", "complete")
    )

    # Login
    email = WebDriverWait(driver, FAST_WAIT).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='email'], #Email, input[name='Email']"))
    )
    password = WebDriverWait(driver, FAST_WAIT).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='password'], #Password, input[name='Password']"))
    )
    email.clear(); email.send_keys(EMAIL_VAL)
    password.clear(); password.send_keys(PASS_VAL)

    submit = WebDriverWait(driver, FAST_WAIT).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit'], input[type='submit']"))
    )
    submit.click()

    # Wait for post-login redirect
    WebDriverWait(driver, FAST_WAIT).until(lambda d: d.current_url != PORTAL_URL)
    print("Login submitted ✅")

    # --- Step 1: click close button ---
    close_btn = WebDriverWait(driver, FAST_WAIT).until(
        EC.element_to_be_clickable((By.XPATH, "//*[@id='close-button']/div/span"))
    )
    close_btn.click()
    print("Clicked close button ✅")

    # --- Step 2: click second button ---
    second_btn = WebDriverWait(driver, FAST_WAIT).until(
        EC.element_to_be_clickable((By.XPATH, "//*[@id='root']/div[2]/div[2]/div/div/div/div/div[1]/div[8]/div/div[2]/div[1]/div/div[2]/button/span[1]"))
    )
    second_btn.click()
    print("Clicked second button ✅")

    print("All actions done. Browser will stay open.")

if __name__ == "__main__":
    main()
