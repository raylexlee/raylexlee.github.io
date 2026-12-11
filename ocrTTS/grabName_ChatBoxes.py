import pyautogui
import time

print("Move mouse to Top-Left, then Bottom-Right of the regions. Press Ctrl+C to stop.")
while True:
    x, y = pyautogui.position()
    print(f"X: {x:<4} Y: {y:<4}", end="\r")
    time.sleep(0.1)

