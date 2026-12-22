import csv
import difflib
import json
import os
import subprocess
import pyautogui
import pygame
import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

SetLogLevel(-1)

HOTKEYS = {
    "new tab": ("ctrl", "t"),
    "open tab": ("ctrl", "t"),
    "close tab": ("ctrl", "w"),
    "reopen tab": ("ctrl", "shift", "t"),
    "restore tab": ("ctrl", "shift", "t"),
    "next tab": ("ctrl", "tab"),
    "switch tab": ("ctrl", "tab"),
    "previous tab": ("ctrl", "shift", "tab"),
    "first tab": ("ctrl", "1"),
    "last tab": ("ctrl", "9"),
    "new window": ("ctrl", "n"),
    "close window": ("alt", "f4"),
    "switch window": ("alt", "tab"),
    "next window": ("alt", "tab"),
    "minimize window": ("win", "down"),
    "maximize window": ("win", "up"),
    "refresh": ("ctrl", "r"),
    "reload": ("ctrl", "r"),
    "go back": ("alt", "left"),
    "back": ("alt", "left"),
    "go forward": ("alt", "right"),
    "forward": ("alt", "right"),
}

NUM_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4",
    "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9"
}


def load_apps():
    out = subprocess.check_output(
        ["powershell", "-NoProfile", "-Command", "Get-StartApps | ConvertTo-Json"],
        text=True,
        stderr=subprocess.DEVNULL,
    )
    data = json.loads(out) if out.strip() else []
    if isinstance(data, dict):
        data = [data]
    return {item["Name"].lower(): item["AppID"] for item in data if item.get("Name") and item.get("AppID")}


def open_app(query, apps):
    match = apps.get(query)
    if not match:
        sub = min((k for k in apps if query in k), key=len, default=None)
        if not sub:
            close = difflib.get_close_matches(query, apps.keys(), n=1, cutoff=0.6)
            sub = close[0] if close else None
        match = apps.get(sub) if sub else None
    if match:
        subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{match}"])
        print(f"Opened: {query}")
    else:
        print(f"App not found: {query}")


def close_app(query):
    out = subprocess.check_output(["tasklist", "/V", "/FO", "CSV", "/NH"], text=True, errors="ignore")
    pids = []
    for row in csv.reader(out.splitlines()):
        if len(row) < 2:
            continue
        img = row[0].lower().removesuffix(".exe")
        title = row[-1].lower()
        if query == img or query in img or query in title:
            pids.append(row[1])
    for pid in pids:
        subprocess.run(["taskkill", "/PID", pid, "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Closed {len(pids)} process(es) for: {query}" if pids else f"No running app matched: {query}")


def execute_command(text, apps):
    cmd = text.strip().lower()
    if not cmd:
        return
    print(f"Heard: {cmd}")
    if cmd in HOTKEYS:
        pyautogui.hotkey(*HOTKEYS[cmd])
        return
    if cmd == "scroll down":
        pyautogui.scroll(-500)
        return
    if cmd == "scroll up":
        pyautogui.scroll(500)
        return
    if cmd.startswith("tab "):
        n = NUM_WORDS.get(cmd[4:].strip(), cmd[4:].strip())
        if n in [str(i) for i in range(1, 10)]:
            pyautogui.hotkey("ctrl", n)
            return
    if cmd.startswith("open "):
        open_app(cmd[5:].strip(), apps)
        return
    if cmd.startswith("close "):
        close_app(cmd[6:].strip())
        return
    print("Unknown command.")


def main():
    pygame.init()
    pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        print("No gamepad detected. Connect a controller and restart.")
        return
    pad = pygame.joystick.Joystick(0)
    pad.init()
    print(f"Connected: {pad.get_name()}")
    print("Press any gamepad button to set as Mic Toggle...")

    trigger_btn = None
    while trigger_btn is None:
        for event in pygame.event.get():
            if event.type == pygame.JOYBUTTONDOWN:
                trigger_btn = event.button
        pygame.time.wait(20)
    print(f"Mic Toggle bound to button {trigger_btn}. Loading apps & offline voice model...")

    apps = load_apps()
    model = Model("model") if os.path.exists("model") else Model(lang="en-us")
    rec = KaldiRecognizer(model, 16000)

    recording = False
    frames = []

    def audio_cb(indata, frame_count, time_info, status):
        if recording:
            frames.append(bytes(indata))

    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16", channels=1, callback=audio_cb):
        print(f"Ready. Press button {trigger_btn} to enable mic.")
        while True:
            for event in pygame.event.get():
                if event.type == pygame.JOYBUTTONDOWN and event.button == trigger_btn:
                    if not recording:
                        frames.clear()
                        recording = True
                        print("Mic ON - Speak command...")
                    else:
                        recording = False
                        print("Mic OFF - Processing...")
                        rec.AcceptWaveform(b"".join(frames))
                        text = json.loads(rec.FinalResult()).get("text", "")
                        execute_command(text, apps)
            pygame.time.wait(20)


if __name__ == "__main__":
    main()
