import ctypes
from ctypes import wintypes
import time
import keyboard
import pyautogui

# 1. Enable Windows DPI awareness so coordinates match exact screen pixels
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# 2. Properly configure 64-bit Windows API types for clipboard operations
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL

kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = wintypes.LPVOID

kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL

user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL

user32.EmptyClipboard.argtypes = []
user32.EmptyClipboard.restype = wintypes.BOOL

user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE

user32.CloseClipboard.argtypes = []
user32.CloseClipboard.restype = wintypes.BOOL


def copy_to_clipboard(text):
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002

    # Retry briefly in case another app has the clipboard locked
    for _ in range(5):
        if user32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        print("  [!] Warning: Could not open clipboard.")
        return

    try:
        user32.EmptyClipboard()
        data = text.encode("utf-16-le") + b"\x00\x00"
        h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        if not h_mem:
            return

        p_mem = kernel32.GlobalLock(h_mem)
        if not p_mem:
            return

        try:
            ctypes.memmove(p_mem, data, len(data))
        finally:
            kernel32.GlobalUnlock(h_mem)

        user32.SetClipboardData(CF_UNICODETEXT, h_mem)
    finally:
        user32.CloseClipboard()


print("--- Screen Region Grabber ---")
print("Controls: [S] = Top-Left | [D] = Bottom-Right | [Q] = Quit\n")

# 3. Continuous loop to grab multiple regions
while True:
    print("Hover TOP-LEFT and press 'S' (or 'Q' to quit)...")
    while True:
        if keyboard.is_pressed("q"):
            print("Exiting...")
            exit()
        if keyboard.is_pressed("s"):
            x1, y1 = pyautogui.position()
            print(f"  -> Top-left recorded: ({x1}, {y1})")
            time.sleep(0.3)
            break
        time.sleep(0.02)

    print("Hover BOTTOM-RIGHT and press 'D' (or 'Q' to quit)...")
    while True:
        if keyboard.is_pressed("q"):
            print("Exiting...")
            exit()
        if keyboard.is_pressed("d"):
            x2, y2 = pyautogui.position()
            print(f"  -> Bottom-right recorded: ({x2}, {y2})")
            time.sleep(0.3)
            break
        time.sleep(0.02)

    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)

    region = [left, top, width, height]
    region_str = str(region)

    copy_to_clipboard(region_str)
    print(f"Result: {region_str}  <-- Copied to clipboard!\n")

