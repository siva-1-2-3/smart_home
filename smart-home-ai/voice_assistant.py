# voice_assistant.py
# Optional: desktop voice input & TTS
import threading
try:
    import speech_recognition as sr
    import pyttsx3
    engine = pyttsx3.init()
except Exception:
    sr = None
    engine = None

def speak(text):
    if engine:
        engine.say(text)
        engine.runAndWait()

def speak_async(text):
    if engine:
        threading.Thread(target=speak, args=(text,), daemon=True).start()

def listen_once(timeout=5, phrase_time_limit=5):
    if not sr:
        return ""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    try:
        return r.recognize_google(audio)
    except Exception:
        return ""
