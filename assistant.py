import vosk
import pyaudio
import json
import subprocess
import pyttsx3
import os
import threading
import time
import pyautogui
import shutil
from datetime import datetime, timedelta
import re

# ============================================
# INITIALIZATION
# ============================================

engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Speed of speech
engine.setProperty('volume', 0.9)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# Load Vosk
print("Loading assistant...")
model = vosk.Model("vosk-model-small-en-us-0.15")
print("Ready!")

# Setup microphone
mic = pyaudio.PyAudio()
stream = mic.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4000)
stream.start_stream()
recognizer = vosk.KaldiRecognizer(model, 16000)

# Timer system
timers = []

def check_timers():
    while True:
        time.sleep(1)
        for timer in timers[:]:
            if time.time() >= timer['time']:
                speak(f"Timer for {timer['name']} is done")
                timers.remove(timer)

timer_thread = threading.Thread(target=check_timers, daemon=True)
timer_thread.start()

# ============================================
# COMMAND EXECUTOR
# ============================================

def execute_command(text):
    text = text.lower()
    
    # ---------- LAUNCH APPLICATIONS ----------
    if any(word in text for word in ["open chrome", "start chrome", "launch chrome", "open google chrome"]):
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        ]
        for path in chrome_paths:
            if os.path.exists(path):
                subprocess.Popen(path)
                speak("Opening Chrome")
                return True
        speak("Chrome not found")
        return True
    
    elif any(word in text for word in ["open vs code", "start vs code", "visual studio code"]):
        vs_paths = [
            r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\Code.exe",
            r"C:\Program Files\Microsoft VS Code\Code.exe"
        ]
        for path in vs_paths:
            path = os.path.expandvars(path)
            if os.path.exists(path):
                subprocess.Popen(path)
                speak("Opening VS Code")
                return True
        speak("VS Code not found")
        return True
    
    elif any(word in text for word in ["open notepad", "notepad", "note pad", "not bad"]):
        subprocess.Popen("notepad.exe")
        speak("Opening Notepad")
        return True
    
    elif any(word in text for word in ["open calculator", "calculator", "calc"]):
        subprocess.Popen("calc.exe")
        speak("Opening Calculator")
        return True
    
    elif any(word in text for word in ["open paint", "paint"]):
        subprocess.Popen("mspaint.exe")
        speak("Opening Paint")
        return True
    
    # ---------- SYSTEM CONTROL ----------
    elif "volume up" in text or "increase volume" in text:
        pyautogui.press('volumeup', presses=5)
        speak("Volume up")
        return True
    
    elif "volume down" in text or "decrease volume" in text:
        pyautogui.press('volumedown', presses=5)
        speak("Volume down")
        return True
    
    elif "mute" in text:
        pyautogui.press('volumemute')
        speak("Muted")
        return True
    
    elif "lock computer" in text or "lock screen" in text:
        subprocess.Popen("rundll32.exe user32.dll,LockWorkStation")
        speak("Computer locked")
        return True
    
    elif "shutdown" in text:
        if "cancel" in text or "stop" in text:
            subprocess.Popen("shutdown /a")
            speak("Shutdown cancelled")
        else:
            speak("Shutting down in 60 seconds")
            subprocess.Popen("shutdown /s /t 60")
        return True
    
    elif "restart" in text or "reboot" in text:
        speak("Restarting in 60 seconds")
        subprocess.Popen("shutdown /r /t 60")
        return True
    
    elif "sleep" in text or "sleep mode" in text:
        speak("Going to sleep")
        subprocess.Popen("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return True
    
    # ---------- FILE OPERATIONS ----------
    elif "create folder" in text or "make folder" in text:
        match = re.search(r"(?:called|named) (\w+)", text)
        if match:
            folder_name = match.group(1)
            os.makedirs(f"C:\\{folder_name}", exist_ok=True)
            speak(f"Created folder {folder_name} on C drive")
        else:
            speak("What should I name the folder?")
        return True
    
    elif "delete file" in text or "remove file" in text:
        match = re.search(r"(\w+\.\w+)", text)
        if match:
            try:
                os.remove(match.group(1))
                speak(f"Deleted {match.group(1)}")
            except:
                speak("Could not delete file")
        return True
    
    # ---------- CLIPBOARD ----------
    elif "copy" in text:
        pyautogui.hotkey('ctrl', 'c')
        speak("Copied")
        return True
    
    elif "paste" in text:
        pyautogui.hotkey('ctrl', 'v')
        speak("Pasted")
        return True
    
    # ---------- MEDIA CONTROL ----------
    elif "play" in text or "pause" in text:
        pyautogui.press('playpause')
        speak("Play or pause")
        return True
    
    elif "next track" in text or "next song" in text:
        pyautogui.press('nexttrack')
        speak("Next track")
        return True
    
    elif "previous track" in text or "previous song" in text:
        pyautogui.press('prevtrack')
        speak("Previous track")
        return True
    
    # ---------- WINDOW MANAGEMENT ----------
    elif "minimize" in text or "minimise" in text:
        pyautogui.hotkey('win', 'down')
        speak("Minimized")
        return True
    
    elif "maximize" in text:
        pyautogui.hotkey('win', 'up')
        speak("Maximized")
        return True
    
    elif "close window" in text or "close this" in text:
        pyautogui.hotkey('alt', 'f4')
        speak("Closed window")
        return True
    
    elif "switch window" in text or "next window" in text:
        pyautogui.hotkey('alt', 'tab')
        return True
    
    # ---------- TYPING ----------
    elif "type" in text:
        to_type = re.sub(r"type ", "", text, flags=re.IGNORECASE)
        time.sleep(0.5)
        pyautogui.write(to_type)
        speak(f"Typed {to_type}")
        return True
    
    elif "press enter" in text or "hit enter" in text:
        pyautogui.press('enter')
        speak("Pressed enter")
        return True
    
    elif "press tab" in text:
        pyautogui.press('tab')
        speak("Pressed tab")
        return True
    
    # ---------- TIMERS ----------
    elif "timer" in text:
        match = re.search(r"(\d+) (seconds?|minutes?)", text)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)
            
            if "minute" in unit:
                seconds = amount * 60
                unit_text = f"{amount} minutes"
            else:
                seconds = amount
                unit_text = f"{amount} seconds"
            
            timers.append({
                'name': unit_text,
                'time': time.time() + seconds
            })
            speak(f"Timer set for {unit_text}")
        else:
            speak("Say like: timer 5 minutes or timer 30 seconds")
        return True
    
    # ---------- SEARCH FILES ----------
    elif "search file" in text or "find file" in text:
        match = re.search(r"(?:for )?(\w+)", text)
        if match:
            search_term = match.group(1)
            speak(f"Searching for {search_term}")
            subprocess.Popen(f'explorer.exe "search-ms:query={search_term}"')
        return True
    
    # ---------- HELP ----------
    elif "help" in text or "what can you do" in text:
        speak("I can open apps, control volume and power, manage files and clipboard, control media and windows, type, set timers, and search files")
        return True
    
    else:
        print(f"  (No match: {text})")
        return False

# ============================================
# MAIN LOOP
# ============================================

print("\n" + "="*50)
print("ASSISTANT READY")
print("="*50)
print("\nCOMMANDS YOU CAN SAY:")
print("  • open chrome / open notepad / open calculator")
print("  • volume up / volume down / mute / lock computer")
print("  • shutdown / restart / sleep")
print("  • create folder called [name] / delete file [name]")
print("  • copy / paste")
print("  • play / pause / next track / previous track")
print("  • minimize / maximize / close window / switch window")
print("  • type [something] / press enter / press tab")
print("  • timer 5 minutes / timer 30 seconds")
print("  • search file [name]")
print("\nListening... (Press Ctrl+C to stop)\n")

while True:
    try:
        data = stream.read(4000, exception_on_overflow=False)
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")
            if text:
                print(f"\n🔊 Heard: {text}")
                execute_command(text)
    
    except KeyboardInterrupt:
        print("\n\n👋 Assistant stopped. Goodbye!")
        break

# Cleanup
stream.stop_stream()
stream.close()
mic.terminate()