import sys
import datetime
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import pyttsx3

# ─────────────────────────────────────────────
#  Audio recording settings
# ─────────────────────────────────────────────
SAMPLE_RATE = 16000          # Hz  (Google STT works best at 16 kHz)
CHUNK_DURATION = 0.4         # seconds per analysis chunk
SILENCE_THRESHOLD = 400      # RMS energy below this = silence
MAX_SILENCE_CHUNKS = 4       # consecutive silent chunks before stopping (~1.6 s)
MAX_RECORD_CHUNKS = 35       # hard cap on recording length (~14 s)
MIN_SPEECH_CHUNKS = 1        # don't submit if only noise

# ─────────────────────────────────────────────
#  Initialize TTS engine
# ─────────────────────────────────────────────
engine = pyttsx3.init()
engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)

voices = engine.getProperty("voices")
if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)   # female voice on most Windows installs


def speak(text: str) -> None:
    """Speak text aloud and print it."""
    print(f"\n[Assistant]: {text}")
    engine.say(text)
    engine.runAndWait()


def record_until_silence() -> np.ndarray | None:
    """
    Open microphone, wait for speech to start, then record until silence.
    Returns a 1-D int16 numpy array, or None if nothing was captured.
    """
    chunks_recorded: list[np.ndarray] = []
    silence_run = 0
    speech_started = False

    print("[Listening] Speak now...")

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16") as stream:
        while True:
            raw, _ = stream.read(int(SAMPLE_RATE * CHUNK_DURATION))
            chunk = raw[:, 0]                           # mono
            rms = float(np.sqrt(np.mean(chunk.astype(np.float64) ** 2)))

            if rms > SILENCE_THRESHOLD:
                speech_started = True
                silence_run = 0
                chunks_recorded.append(chunk)
            elif speech_started:
                chunks_recorded.append(chunk)           # keep trailing silence
                silence_run += 1
                if silence_run >= MAX_SILENCE_CHUNKS:
                    break
            # else: waiting for speech to begin; keep polling

            if len(chunks_recorded) >= MAX_RECORD_CHUNKS:
                break

    if len(chunks_recorded) < MIN_SPEECH_CHUNKS:
        return None

    return np.concatenate(chunks_recorded, axis=0)


def listen() -> str | None:
    """Record voice, send to Google STT, return recognised text or None."""
    audio_np = record_until_silence()
    if audio_np is None:
        print("(No speech detected)")
        return None

    audio_bytes = audio_np.tobytes()
    audio_data = sr.AudioData(audio_bytes, SAMPLE_RATE, 2)  # 2 bytes = int16

    recognizer = sr.Recognizer()
    try:
        text = recognizer.recognize_google(audio_data)
        print(f"[You]: {text}")
        return text.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that — could you say it again?")
        return None
    except sr.RequestError as exc:
        speak("I can't reach the speech service. Check your internet connection.")
        print(f"[RequestError] {exc}")
        return None


# ─────────────────────────────────────────────
#  Command handler — add new elif blocks here
# ─────────────────────────────────────────────
def handle_command(command: str) -> bool:
    """
    Process a recognised command.
    Returns False when the assistant should shut down.
    """
    # ── Exit ──────────────────────────────────────────────────────────────────
    if any(w in command for w in ("exit", "quit", "bye", "goodbye", "stop")):
        speak("Goodbye! Have a great day.")
        return False

    # ── Time ──────────────────────────────────────────────────────────────────
    elif "time" in command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {now}.")

    # ── Date ──────────────────────────────────────────────────────────────────
    elif "date" in command:
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {today}.")

    # ── Greeting ──────────────────────────────────────────────────────────────
    elif any(w in command for w in ("hello", "hi", "hey")):
        speak("Hello! How can I help you?")

    # ── Name / identity ───────────────────────────────────────────────────────
    elif "your name" in command or "who are you" in command:
        speak("I'm your personal voice assistant, built with Python.")

    # ── Help ──────────────────────────────────────────────────────────────────
    elif "help" in command or "what can you do" in command:
        speak(
            "I can tell you the current time or date, greet you, "
            "and answer basic questions. Say 'exit' to quit."
        )

    # ── Catch-all ─────────────────────────────────────────────────────────────
    else:
        speak(f"You said: '{command}'. I don't know how to handle that yet!")

    return True


# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────
def main() -> None:
    speak("Voice assistant ready. Say 'help' to see what I can do, or 'exit' to quit.")
    running = True
    while running:
        command = listen()
        if command:
            running = handle_command(command)


if __name__ == "__main__":
    main()
