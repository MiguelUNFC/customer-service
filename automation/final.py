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
SENDER_EMAIL = "nanookdemian@gmail.com"
SENDER_PASSWORD = "ijux sakx cmls jtrc"
RECIPIENT_EMAIL = "sacbe.ponce@gmail.com"

def send_email(subject, description, full_unit):
    """Send email notification for a filled maintenance request."""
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
    """Set value in a form field with retry logic."""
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
    """Fill the maintenance request form without submitting."""
    try:
        print("Attempting to click first checkbox...")
        checkbox1 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[2]/td/div/label[1]/input'))
        )
        checkbox1.click()
        print("First checkbox clicked successfully.")

        print("Attempting to click second checkbox...")
        checkbox2 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[3]/td/div/label[1]/input'))
        )
        checkbox2.click()
        print("Second checkbox clicked successfully.")

        print("Attempting to select subject from dropdown...")
        subject_dropdown = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//select'))
        )
        select = Select(subject_dropdown)
        select.select_by_visible_text(subject)
        print(f"Subject '{subject}' selected successfully.")

        print("Attempting to fill description textarea...")
        description_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[5]/td/div/textarea'))
        )
        description_field.send_keys(description)
        print("Description filled successfully.")

        print("Attempting to fill stage textarea...")
        stage_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[6]/td/div/textarea'))
        )
        stage_field.send_keys(stage)
        print("Stage filled successfully.")

        print("Attempting to click third checkbox...")
        checkbox3 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody/tr[8]/td/div/label[1]/input'))
        )
        checkbox3.click()
        print("Third checkbox clicked successfully.")

        print(f"Successfully filled form for {subject} at {full_unit} (not submitted)")
        return True
    except Exception as e:
        print(f"Failed to fill form for {subject} at {full_unit}: {e}")
        return False

def select_user(driver, user_index):
    """Select a user from the dropdown by index."""
    try:
        driver.find_element(By.XPATH, '//*[@id="navbar-collapse-1"]/li[2]/a').click()
        user_xpath = f'//*[@id="navbar-collapse-1"]/li[2]/ul/li[{user_index}]/a'
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, user_xpath))
        ).click()
        print(f"Selected user at XPath li[{user_index}]")
        time.sleep(3)  # Allow page to stabilize after user switch
        return True
    except Exception as e:
        print(f"Failed to select user at index {user_index}: {e}")
        return False

def get_user_index(unit, units_df):
    """Get the row index of a unit in available_units.csv (1-based for XPath)."""
    try:
        # Find the row index where the unit matches
        index = units_df[units_df['Unit'] == unit].index
        if not index.empty:
            return index[0] + 1  # Convert to 1-based index for XPath
        else:
            print(f"Unit {unit} not found in available_units.csv")
            return None
    except Exception as e:
        print(f"Error finding index for {unit}: {e}")
        return None

def scrape_google_sheet():
    """Scrape Google Sheet and generate cleaned.csv."""
    # Authenticate
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("robust-caldron-463517-v1-dcc2f83fd236.json", scope)
    client = gspread.authorize(creds)

    # Open Google Sheet and worksheet
    sheet = client.open_by_url("https://docs.google.com/spreadsheets/d/1qjYij1lCZZ05HyucLHuMx7Sl1Zp1jO1hBAscDRUpMk4/edit")
    worksheet = sheet.worksheet("Medallion")
    data = worksheet.get_all_records()
    df = pd.DataFrame(data)
    df.columns = [col.strip() for col in df.columns]

    # Clean and rename columns
    df = df.rename(columns={
        "Location": "Location",
        "Unit number": "Unit",
        "Subject": "Subject",
        "Details": "Description",
        "Stage": "Stage"
    })[["Location", "Unit", "Subject", "Description", "Stage"]]

    # Filter for "Pending" initially
    df_cleaned = df[df["Stage"].fillna("").str.strip().str.lower() == "pending"].copy()

    # Convert units to string to allow padding
    df_cleaned["Unit"] = df_cleaned["Unit"].astype(str).str.strip()

    # Format units
    def format_unit(row):
        location = row["Location"].strip()
        unit_str = row["Unit"].strip()

        # Rule 1: TOWNHOMES → no leading zeros, add BLEEC
        if "TOWNHOMES" in location.upper():
            return f"{location} unit {unit_str.lstrip('0')}BLEEC"

        # Rule 2: Sherbourne or Lisgar → always 5 digits
        elif any(street in location for street in ["Sherbourne", "Lisgar"]):
            return f"{location} unit {unit_str.zfill(5)}"

        # Rule 3: Vena Way, Zappacosta Drive, or others
        else:
            # If 3 digits, pad to 4 digits with one leading zero
            if len(unit_str) == 3:
                return f"{location} unit 0{unit_str}"
            # If 4 digits, use as is
            else:
                return f"{location} unit {unit_str}"

    df_cleaned["Full Unit"] = df_cleaned.apply(format_unit, axis=1)

    # Load available dropdown units
    available_units = pd.read_csv("available_units.csv")
    available_units["Unit"] = available_units["Unit"].str.strip()
    available_units_set = set(available_units["Unit"])

    # Validate against dropdown
    df_cleaned["Valid"] = df_cleaned["Full Unit"].isin(available_units_set)
    df_cleaned["Validation Note"] = df_cleaned["Valid"].apply(lambda x: "[Yes]" if x else "[No]")

    # Filter for "Validation Note" as "[Yes]" and "Stage" as "pending"
    df_cleaned = df_cleaned[(df_cleaned["Validation Note"] == "[Yes]") & (df_cleaned["Stage"].fillna("").str.strip().str.lower() == "pending")]

    # Drop redundant Location and Unit columns
    df_cleaned = df_cleaned.drop(columns=["Location", "Unit"])

    # Save cleaned DataFrame to CSV
    df_cleaned.to_csv("cleaned.csv", index=False)
    print("Cleaned data saved to 'cleaned.csv'")
    return df_cleaned

def main():
    # Scrape Google Sheet and generate cleaned.csv
    valid_df = scrape_google_sheet()

    # Setup Chrome options
    options = Options()
    options.headless = False
    options.add_argument("--start-fullscreen")
    options.add_experimental_option("detach", True)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    # Load available_units.csv
    units_df = pd.read_csv("available_units.csv")
    units_df["Unit"] = units_df["Unit"].str.strip()

    try:
        # Login to the website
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

        # Process each valid row based on Stage
        for i, row in valid_df.iterrows():
            subject = str(row['Subject']).strip().replace("–", "-").replace("—", "-")
            description = str(row['Description']).strip()
            stage = str(row['Stage']).strip()
            full_unit = str(row['Full Unit']).strip()

            print(f"\nProcessing row {i+1}: {subject} at {full_unit}, Stage: {stage}")

            # Get user index from available_units.csv
            user_index = get_user_index(full_unit, units_df)
            if user_index is None:
                print(f"Skipping row {i+1} due to unit not found in available_units.csv")
                continue

            # Select user based on row index from available_units.csv
            if not select_user(driver, user_index):
                print(f"Skipping row {i+1} due to user selection failure")
                continue

            # Navigate to Maintenance Requests
            maintenance_link = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, '//a[@href="#/maintenance-requests" and contains(@title, "Maintenance Requests")]'))
            )
            driver.execute_script("arguments[0].click();", maintenance_link)
            print("Navigated to Maintenance Requests.")
            time.sleep(3)

            # Navigate to create maintenance request
            driver.get("https://medallion.payquad.com/#/maintenance-requests/create")
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//*[@id="main-region"]/div[2]/div/table/tbody'))
            )
            time.sleep(2)

            if stage.lower() == "pending":
                print(f"Row {i+1} Stage is 'Pending' - filling maintenance request form")
                if fill_form(driver, subject, description, stage, full_unit):
                    # Write to sheet with "Pending" stage
                    sheet = gspread.authorize(ServiceAccountCredentials.from_json_keyfile_name(
                        "robust-caldron-463517-v1-dcc2f83fd236.json",
                        ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
                    )).open_by_url("https://docs.google.com/spreadsheets/d/1qjYij1lCZZ05HyucLHuMx7Sl1Zp1jO1hBAscDRUpMk4/edit")
                    worksheet = sheet.worksheet("Medallion")
                    worksheet.append_row([subject, description, full_unit, "Pending"])
                    print(f"Form filled and row {i+1} added to sheet with Pending status")
                    # Send email after filling the form
                    send_email(subject, description, full_unit)
            else:
                print(f"Row {i+1} Stage is '{stage}' - skipping as it’s not Pending")

        print("\nAll valid requests processed.")

    except Exception as e:
        print(f"Error: {e}")
        driver.save_screenshot("maintenance_request_error.png")
        print("Screenshot saved as 'maintenance_request_error.png'")
        print(f"Current URL: {driver.current_url}")
        print(driver.page_source[:1000])

if __name__ == "__main__":
    main()