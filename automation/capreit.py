# capreit.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time

BASE_URL = "https://www.capreit.ca/"
LOGIN_LINK_XPATH = "/html/body/header/div[1]/div/div/a"

CAPREIT_EMAIL = "HC02duplex@harringtonhousing.com"
CAPREIT_PASSWORD = "Housing2023."

def main():
    options = Options()
    options.headless = False
    options.add_argument("--start-maximized")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    driver.get(BASE_URL)

    # Click login link
    login_link = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.XPATH, LOGIN_LINK_XPATH))
    )
    login_link.click()
    print("Clicked login link.")
    time.sleep(3)

    # Fill email
    email_input = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.XPATH, "//*[@id='username']"))
    )
    email_input.clear()
    email_input.send_keys(CAPREIT_EMAIL)

    # Fill password
    password_input = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.XPATH, "//*[@id='password']"))
    )
    password_input.clear()
    password_input.send_keys(CAPREIT_PASSWORD)

    # Click login button
    login_btn = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, "//*[@id='root']/div[2]/div/div/div/div[2]/div/div/div[1]/form/div/div[4]/div/button[2]"))
    )
    login_btn.click()
    print("Login submitted.")

    # Let you see the result
    time.sleep(10)

if __name__ == "__main__":
    main()
