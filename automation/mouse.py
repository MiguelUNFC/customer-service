import pyautogui
import time

print("Move your mouse to the exact point (e.g. text box), then wait 5 seconds...")
time.sleep(5)
x, y = pyautogui.position()
print(f"Mouse is at x={x}, y={y}")
