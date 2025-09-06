import os
from pathlib import Path
import gspread
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "sacbe.ponce@gmail.com"
SENDER_PASSWORD = "nwfb elmd fayo ixbq"
RECIPIENT_EMAIL = "sacbe.ponce@gmail.com"

def send_email(subject, description, full_unit):
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = f"Maintenance Request Filled: {subject}"

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    body = f"""
    A maintenance request has been filled on {current_time}.

    Details:
    Subject: {subject}
    Description: {description}
    Unit: {full_unit}
    Status: Filled (Not Submitted)

    Please review the filled request.
    """
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())
        server.quit()
        print(f"Email sent for request: {subject} at {full_unit} at {current_time}")
    except Exception as e:
        print(f"Failed to send email for {subject}: {e}")

def set_field_value(driver, by, value, locator, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            field = WebDriverWait(driver, 10).until(EC.presence_of_element_located((by, locator)))
            driver.execute_script(f"arguments[0].value = '{value}';", field)
            driver.execute_script("arguments[0].dispatchEvent(new Event('input'));", field)
            time.sleep(1)
            if field.get_attribute("value") == value:
                return
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for {locator}: {e}")
    raise Exception(f"Failed to fill {locator} after {max_attempts} attempts")

def fill_form(driver, subject, description, stage, full_unit):
    try:
        checkbox1 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[2]/td/div/label[1]/input'))
        )
        checkbox1.click()

        checkbox2 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[3]/td/div/label[1]/input'))
        )
        checkbox2.click()

        subject_dropdown = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//select'))
        )
        select = Select(subject_dropdown)
        select.select_by_visible_text(subject)

        description_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[5]/td/div/textarea'))
        )
        description_field.send_keys(description)

        stage_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[6]/td/div/textarea'))
        )
        stage_field.send_keys(stage)

        checkbox3 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[7]/td/div/label[2]/input'))
        )
        checkbox3.click()

        print(f"Successfully filled form for {subject} at {full_unit} (not submitted)")
        return True
    except Exception as e:
        print(f"Failed to fill form for {subject} at {full_unit}: {e}")
        return False

def select_user(driver, user_index):
    try:
        driver.find_element(By.XPATH, '//*[@id="navbar-collapse-1"]/li[2]/a').click()
        user_xpath = f'//*[@id="navbar-collapse-1"]/li[2]/ul/li[{user_index}]/a'
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, user_xpath))
        ).click()
        print(f"Selected user at XPath li[{user_index}]")
        time.sleep(3)
        return True
    except Exception as e:
        print(f"Failed to select user at index {user_index}: {e}")
        return False

def get_user_index(unit, units_df):
    try:
        index = units_df[units_df['Unit'] == unit].index
        if not index.empty:
            return index[0] + 1
        else:
            print(f"Unit {unit} not found in available_units.csv")
            return None
    except Exception as e:
        print(f"Error finding index for {unit}: {e}")
        return None

def scrape_google_sheet():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("robust-caldron-463517-v1-dcc2f83fd236.json", scope)
    client = gspread.authorize(creds)

    sheet = client.open_by_url("https://docs.google.com/spreadsheets/d/1qjYij1lCZZ05HyucLHuMx7Sl1Zp1jO1hBAscDRUpMk4/edit")
    worksheet = sheet.worksheet("Medallion")
    data = worksheet.get_all_records()
    df = pd.DataFrame(data)
    df.columns = [col.strip() for col in df.columns]

    df = df.rename(columns={
        "Location": "Location",
        "Unit number": "Unit",
        "Subject": "Subject",
        "Details": "Description",
        "Stage": "Stage"
    })[["Location", "Unit", "Subject", "Description", "Stage"]]

    df_cleaned = df[df["Stage"].fillna("").str.strip().str.lower() == "pending"].copy()
    df_cleaned["Unit"] = df_cleaned["Unit"].astype(str).str.strip()

    def format_unit(row):
        location = row["Location"].strip()
        unit_str = row["Unit"].strip()
        if "TOWNHOMES" in location.upper():
            return f"{location} unit {unit_str.lstrip('0')}BLEEC"
        elif any(street in location for street in ["Sherbourne", "Lisgar"]):
            return f"{location} unit {unit_str.zfill(5)}"
        else:
            return f"{location} unit {unit_str}" if len(unit_str) == 4 else f"{location} unit 0{unit_str}"

    df_cleaned["Full Unit"] = df_cleaned.apply(format_unit, axis=1)

    available_units = pd.read_csv("available_units.csv")
    available_units["Unit"] = available_units["Unit"].str.strip()
    available_units_set = set(available_units["Unit"])

    df_cleaned["Valid"] = df_cleaned["Full Unit"].isin(available_units_set)
    df_cleaned["Validation Note"] = df_cleaned["Valid"].apply(lambda x: "[Yes]" if x else "[No]")
    df_cleaned = df_cleaned[(df_cleaned["Validation Note"] == "[Yes]") & (df_cleaned["Stage"].fillna("").str.strip().str.lower() == "pending")]
    df_cleaned = df_cleaned.drop(columns=["Location", "Unit"])
    df_cleaned.to_csv("cleaned.csv", index=False)
    print("Cleaned data saved to 'cleaned.csv'")
    return df_cleaned

def main():
    valid_df = scrape_google_sheet()
    options = Options()
    options.headless = False
    options.add_argument("--start-fullscreen")
    options.add_experimental_option("detach", True)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    units_df = pd.read_csv("available_units.csv")
    units_df["Unit"] = units_df["Unit"].str.strip()

    try:
        driver.get("https://medallion.payquad.com/#/n/login")
        WebDriverWait(driver, 30).until(EC.invisibility_of_element_located((By.CLASS_NAME, "mat-spinner")))
        set_field_value(driver, By.ID, "info@harringtonhousing.com", 'email-input')
        set_field_value(driver, By.NAME, "Housing2023!!", 'password')
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//input[@type="submit" and @value="LOGIN"]'))
        ).click()
        print("Logged in successfully.")
        time.sleep(5)

        if valid_df.empty:
            print("No valid requests found in cleaned.csv.")
            return

        for i, row in valid_df.iterrows():
            subject = str(row['Subject']).strip().replace("–", "-").replace("—", "-")
            description = str(row['Description']).strip()
            stage = str(row['Stage']).strip()
            full_unit = str(row['Full Unit']).strip()

            print(f"\nProcessing row {i+1}: {subject} at {full_unit}, Stage: {stage}")

            user_index = get_user_index(full_unit, units_df)
            if user_index is None:
                continue
            if not select_user(driver, user_index):
                continue

            maintenance_link = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, '//a[@href="#/maintenance-requests" and contains(@title, "Maintenance Requests")]'))
            )
            driver.execute_script("arguments[0].click();", maintenance_link)
            print("Navigated to Maintenance Requests.")
            time.sleep(3)

            driver.get("https://medallion.payquad.com/#/maintenance-requests/create")
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody'))
            )
            time.sleep(2)

            if stage.lower() == "pending":
                if fill_form(driver, subject, description, stage, full_unit):
                    try:
                        label = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[7]/td/div/label[2]'))
                        )
                        label.click()
                        print("✅ Clicked checkbox row 7.")
                    except Exception as e:
                        print(f"⚠️ Failed to click checkbox row 7: {e}")
                    send_email(subject, description, full_unit)

        print("\nAll valid requests processed.")

    except Exception as e:
        print(f"Error: {e}")
        driver.save_screenshot("maintenance_request_error.png")
        print("Screenshot saved as 'maintenance_request_error.png'")
        print(f"Current URL: {driver.current_url}")
        print(driver.page_source[:1000])

if __name__ == "__main__":
    main()