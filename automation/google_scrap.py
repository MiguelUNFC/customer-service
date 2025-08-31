import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

def main():
    # Setup Chrome options
    options = Options()
    options.headless = False  # Set to True for headless mode
    options.add_argument("--start-fullscreen")
    options.add_experimental_option("detach", True)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    try:
        # Open Monday board
        driver.get("https://roses-region.monday.com/boards/9634207603")
        print("Navigated to the board URL.")

        # Wait for email input
        email_field = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Email']"))
        )
        email_field.send_keys("sacbe@harringtonhousing.com")
        print("Entered email.")

        # Wait for password input
        password_field = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Password']"))
        )
        password_field.send_keys("Mila20230602#")
        print("Entered password.")

        # Click login
        submit_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="login-monday-container"]/div/div[2]/div/div[1]/div/div[4]/div/button'))
        )
        submit_button.click()
        print("Clicked login button.")

        # Wait for the board to load
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".board-wrapper, .board-header, [data-board-id]"))
        )
        print("Board loaded.")

        # Click the "New item" button
        new_item_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="board-header-view-bar"]/div/div[2]/div/div[1]/button'))
        )
        new_item_button.click()
        print("Clicked 'New item'.")

        # Wait for the new editable name cell to appear
        editable_cell = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "div.ds-editable-component[contenteditable='true']"))
        )
        editable_cell.click()
        editable_cell.send_keys(Keys.CONTROL + "a", Keys.DELETE)
        editable_cell.send_keys("Hello", Keys.ENTER)
        print("Entered 'Hello' and confirmed.")

        # Keep browser open for inspection
        time.sleep(60)

    except Exception as e:
        print(f"Error: {e}")
        driver.save_screenshot("error.png")
        print("Saved screenshot as 'error.png'")
    finally:
        pass  # driver.quit() optional

if __name__ == "__main__":
    main()
