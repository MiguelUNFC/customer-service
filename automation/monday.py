import time
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def main():
    # Set up Chrome browser
    options = Options()
    options.headless = False  # Required for GUI automation
    options.add_argument("--start-maximized")
    options.add_experimental_option("detach", True)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        driver.get("https://roses-region.monday.com/boards/9634207603")
        print("Opened board")

        # Login
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Email']"))
        ).send_keys("sacbe@harringtonhousing.com")

        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Password']"))
        ).send_keys("Mila20230602#")

        WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Log in')]"))
        ).click()
        print("Logged in")

        # Wait for the board to fully load
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".board-wrapper"))
        )
        print("Board loaded")

        # Click "New request"
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//button[contains(.,"New request")]'))
        ).click()
        print("Clicked 'New request'")

        # Let it fully render
        time.sleep(3)

        # Move to the editable cell and type
        x, y = 563, 490  # Your captured coordinates
        pyautogui.moveTo(x, y, duration=0.5)
        # pyautogui.click()
        time.sleep(0.3)
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
        pyautogui.typewrite("Hello")
        pyautogui.press("enter")
        print("✅ Typed 'Hello' using coordinates")

        time.sleep(5)

    except Exception as e:
        print(f"❌ Error: {e}")
        driver.save_screenshot("final_error.png")
        print("Screenshot saved: final_error.png")

    finally:
        pass  # Optional: driver.quit()

if __name__ == "__main__":
    main()
