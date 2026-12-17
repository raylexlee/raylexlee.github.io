import os
from pathlib import Path
import sys
import time
import json
import subprocess
import urllib.request
import threading
import websocket  # pip install websocket-client
import pyautogui
import keyboard   # pip install keyboard
import numpy as np
from PIL import Image
import pytesseract

# --- CONFIGURATION ---
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
EDGE_PROFILE_DIR = str(Path.home() / "edge-debug-profile")
EDGE_PORT = 9222
ZTTS_BASE_URL = "http://127.0.0.1:8257/utts.html"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

COLOR_MAP = {
    "r": ("red", (230, 40, 40)),
    "o": ("orange", (255, 140, 0)),
    "y": ("yellow", (250, 220, 40)),
    "g": ("green", (40, 200, 60)),
    "c": ("cyan", (0, 210, 230)),
    "b": ("blue", (40, 100, 240)),
    "p": ("purple", (170, 50, 220)),
    "w": ("white", (255, 255, 255)),
    "k": ("black", (15, 15, 15)),
}

ws_lock = threading.Lock()


def get_game_tag(exe_path):
    exe_name = os.path.splitext(os.path.basename(exe_path))[0]
    return exe_name.replace(" ", "")


def launch_debug_edge(game_tag):
    target_url = f"{ZTTS_BASE_URL}?game={game_tag}"
    cmd = [
        EDGE_PATH,
        f"--remote-debugging-port={EDGE_PORT}",
        f"--user-data-dir={EDGE_PROFILE_DIR}",
        "--autoplay-policy=no-user-gesture-required",
        target_url,
    ]
    print(f"Launching Edge -> {target_url}")
    return subprocess.Popen(cmd)


def connect_to_ztts_tab(timeout=15):
    debug_json_url = f"http://127.0.0.1:{EDGE_PORT}/json"
    deadline = time.time() + timeout

    while time.time() < deadline:
        try:
            with urllib.request.urlopen(debug_json_url) as res:
                tabs = json.loads(res.read().decode())
                for tab in tabs:
                    if tab.get("type") == "page" and "utts.html" in tab.get("url", ""):
                        return websocket.create_connection(tab["webSocketDebuggerUrl"])
        except Exception:
            pass
        time.sleep(0.5)

    raise RuntimeError("Timed out waiting for utts.html tab in remote-debug Edge.")


def eval_js(ws, expression, return_value=False):
    payload = {
        "id": 1,
        "method": "Runtime.evaluate",
        "params": {
            "expression": expression,
            "userGesture": True,
            "returnByValue": return_value,
        },
    }
    with ws_lock:
        ws.send(json.dumps(payload))
        response = json.loads(ws.recv())
    if return_value:
        return response.get("result", {}).get("result", {}).get("value")


def wait_for_game_config(ws, timeout=10):
    deadline = time.time() + timeout
    while time.time() < deadline:
        regions = eval_js(
            ws,
            "window.gameConfig && window.gameConfig.regions ? window.gameConfig.regions : null",
            return_value=True,
        )
        if regions:
            return regions
        time.sleep(0.3)
    raise RuntimeError("window.gameConfig.regions did not load in utts.html.")


def isolate_text_by_color(img, font_code, bg_code):
    font_rgb = COLOR_MAP.get(font_code, COLOR_MAP["w"])[1]
    bg_rgb = COLOR_MAP.get(bg_code, COLOR_MAP["k"])[1]

    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    font_vec = np.array(font_rgb, dtype=np.float32)
    bg_vec = np.array(bg_rgb, dtype=np.float32)

    dist_to_font = np.linalg.norm(arr - font_vec, axis=2)
    dist_to_bg = np.linalg.norm(arr - bg_vec, axis=2)

    mask = np.where(dist_to_font < dist_to_bg, 0, 255).astype(np.uint8)
    return Image.fromarray(mask, mode="L")


def scan_dialogue_box(ws, speaker_cfg, dialogue_cfg, state):
    # Use live color override if set; otherwise use each region's JSON default
    spk_font = state["override_font"] or speaker_cfg.get("fontColor", "w")
    spk_bg = state["override_bg"] or speaker_cfg.get("bgColor", "p")

    dlg_font = state["override_font"] or dialogue_cfg.get("fontColor", "w")
    dlg_bg = state["override_bg"] or dialogue_cfg.get("bgColor", "k")

    speaker_img = isolate_text_by_color(
        pyautogui.screenshot(region=tuple(speaker_cfg["box"])), spk_font, spk_bg
    )
    dialogue_img = isolate_text_by_color(
        pyautogui.screenshot(region=tuple(dialogue_cfg["box"])), dlg_font, dlg_bg
    )

    speaker = pytesseract.image_to_string(speaker_img, config="--psm 7").strip()
    dialogue = pytesseract.image_to_string(dialogue_img, config="--psm 6").strip()
    dialogue = " ".join(dialogue.split())

    if dialogue:
        print(f"[Hotkey A] [{speaker or 'Narrator'}] {dialogue}")
        eval_js(ws, f"prepare2speak({json.dumps(speaker)}, {json.dumps(dialogue)})")
    else:
        print("[Hotkey A] No dialogue text detected.")


def scan_custom_box(ws, pt1, pt2, dialogue_cfg, state):
    left = min(pt1[0], pt2[0])
    top = min(pt1[1], pt2[1])
    width = abs(pt2[0] - pt1[0])
    height = abs(pt2[1] - pt1[1])

    if width < 5 or height < 5:
        print("[Hotkey D] Selected box is too small.")
        return

    font_code = state["override_font"] or dialogue_cfg.get("fontColor", "w")
    bg_code = state["override_bg"] or dialogue_cfg.get("bgColor", "k")

    region = (left, top, width, height)
    img = isolate_text_by_color(pyautogui.screenshot(region=region), font_code, bg_code)
    text = pytesseract.image_to_string(img, config="--psm 6").strip()
    text = " ".join(text.split())

    if text:
        print(f"[Hotkey D] Region {region}: {text}")
        eval_js(ws, f"prepare2speak('', {json.dumps(text)})")
    else:
        print(f"[Hotkey D] No text detected in region {region}.")


def main():
    if len(sys.argv) < 2:
        print("Usage: python universal_ocr_tts.py <path_to_game.exe>")
        sys.exit(1)

    game_exe = os.path.abspath(sys.argv[1])
    if not os.path.isfile(game_exe):
        print(f"Error: Game executable not found at {game_exe}")
        sys.exit(1)

    game_dir = os.path.dirname(game_exe)
    game_tag = get_game_tag(game_exe)
    print(f"Game Tag: {game_tag}")

    edge_proc = launch_debug_edge(game_tag)
    ws = connect_to_ztts_tab()
    regions = wait_for_game_config(ws)

    speaker_cfg = regions["speaker"]
    dialogue_cfg = regions["dialogue"]

    print(f"Launching Game -> {game_exe}")
    game_proc = subprocess.Popen([game_exe], cwd=game_dir)

    state = {
        "paused": False,
        "pt1": None,
        "override_font": None,
        "override_bg": None,
    }

    def toggle_pause():
        state["paused"] = not state["paused"]
        status = "hotkeys paused" if state["paused"] else "hotkeys active"
        print(f"[F8] {status}")
        eval_js(ws, f"speak('', {json.dumps(status)})")

    def reset_colors():
        if state["paused"]:
            return
        state["override_font"] = None
        state["override_bg"] = None
        msg = "colors reset to game defaults"
        print(f"[F9] {msg}")
        eval_js(ws, f"speak('', {json.dumps(msg)})")

    def set_bg_color(code):
        if state["paused"]:
            return
        state["override_bg"] = code
        msg = f"background is now {COLOR_MAP[code][0]}"
        print(f"[Color] {msg}")
        eval_js(ws, f"speak('', {json.dumps(msg)})")

    def set_font_color(code):
        if state["paused"]:
            return
        state["override_font"] = code
        msg = f"the font color is now {COLOR_MAP[code][0]}"
        print(f"[Color] {msg}")
        eval_js(ws, f"speak('', {json.dumps(msg)})")

    def on_a():
        if not state["paused"]:
            scan_dialogue_box(ws, speaker_cfg, dialogue_cfg, state)

    def on_s():
        if not state["paused"]:
            state["pt1"] = pyautogui.position()
            print(f"[Hotkey S] Corner 1: {state['pt1']}")

    def on_d():
        if not state["paused"]:
            if state["pt1"] is None:
                print("[Hotkey D] Press 'S' first.")
            else:
                scan_custom_box(ws, state["pt1"], pyautogui.position(), dialogue_cfg, state)

    # Register control keys
    keyboard.add_hotkey("f8", toggle_pause)
    keyboard.add_hotkey("f9", reset_colors)

    # Register action & color hotkeys
    keyboard.add_hotkey("0", on_a)
    keyboard.add_hotkey("8", on_s)
    keyboard.add_hotkey("9", on_d)

    for code in COLOR_MAP:
        keyboard.add_hotkey(code, lambda c=code: set_bg_color(c))
        keyboard.add_hotkey(f"shift+{code}", lambda c=code: set_font_color(c))

    print("Ready | [F8] Pause/Resume Keys | [F9] Reset Colors | [A] Read | [S/D] Custom Box")

    try:
        while game_proc.poll() is None:
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        keyboard.unhook_all()
        ws.close()
        edge_proc.terminate()
        print("Game closed. Cleaned up processes.")


if __name__ == "__main__":
    main()

