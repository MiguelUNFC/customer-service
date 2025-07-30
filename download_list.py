from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time

# --- Chrome options ---
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--window-size=1920,1080")

# --- Configuration ---
EMAIL = "info@harringtonhousing.com"
PASSWORD = "Housing2023!!"
CHROMEDRIVER_PATH = "chromedriver.exe"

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
            print(f"Attempt {attempt + 1} failed: {e}")
    raise Exception(f"Failed to fill {locator} after {max_attempts} attempts")

def main():
    service = Service(CHROMEDRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=options)
    unit_count = 0  # Initialize unit count

    try:
        # Step 1: Open the login page
        driver.get("https://medallion.payquad.com/#/n/login")

        # Step 2: Wait for spinner to disappear
        WebDriverWait(driver, 30).until(
            EC.invisibility_of_element_located((By.CLASS_NAME, "mat-spinner"))
        )

        # Step 3: Fill in credentials
        set_field_value(driver, By.ID, EMAIL, 'email-input')
        set_field_value(driver, By.NAME, PASSWORD, 'password')

        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//input[@type="submit" and @value="LOGIN"]'))
        ).click()
        print("Logged in successfully.")
        time.sleep(5)

        # Find the correct "Change user" dropdown by its visible text
        dropdown_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//a[contains(text(), "Change user")]'))
        )

        dropdown_button.click()
        print("User dropdown opened.")
        time.sleep(2)

        # Step 5: Wait for menu to render
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "ul.dropdown-menu"))
        )

        # Step 6: Take screenshot to verify visually
        driver.save_screenshot("dropdown_rendered.png")
        print("Screenshot saved as dropdown_rendered.png")

        # Step 7: Extract all anchor tags inside the dropdown
        links = driver.find_elements(By.CSS_SELECTOR, "ul.dropdown-menu a.ng-binding")
        unit_list = [link.text.strip() for link in links if link.text.strip()]
        unit_count = len(unit_list)  # Count units

        # Step 8: Save or warn
        if unit_list:
            df = pd.DataFrame(unit_list, columns=["Unit"])
            df.to_csv("available_units.csv", index=False)
            print(f"Found {unit_count} units. Saved to 'available_units.csv'")
            print(df)
        else:
            print("No units found in dropdown.")

    except Exception as e:
        print(f"Error: {e}")
        driver.save_screenshot("dropdown_error.png")
        print("Screenshot saved as dropdown_error.png")

    finally:
        driver.quit()

    return unit_count  # Return unit count

if __name__ == "__main__":
    count = main()
    print(f"Total units found: {count}")