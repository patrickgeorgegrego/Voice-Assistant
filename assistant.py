import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import sys
import random

# 2. Voice Initialization
try:
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)
except Exception as e:
    print(f"Warning: Text-to-speech engine initialization failed ({e}). Running in text-only mode.")
    engine = None

# 3. Speak Function
def speak(text):
    """Prints the text to the terminal and vocalizes it using the TTS engine."""
    print(f"Assistant: {text}")
    if engine:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"(TTS Error: {e})")

# 4. Listen Function
def listen_command():
    """Listens for a voice command or falls back to text input if unavailable/fails."""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            
        command = recognizer.recognize_google(audio)
        print(f"You said: {command}")
        return command
        
    except (sr.UnknownValueError, sr.RequestError, AttributeError, OSError, ImportError) as e:
        print(f"Warning: Microphone error or audio not recognized ({type(e).__name__}).")
        return input(" (Microphone unavailable) Type your command: ")
    except Exception as e:
        print(f"Warning: Unexpected error accessing microphone ({type(e).__name__}).")
        return input(" (Microphone unavailable) Type your command: ")

# 5. Command Processing Logic
def process_command(command):
    """Processes the provided command string and triggers actions."""
    if not command:
        return
        
    command = command.lower().strip()
    
    if "hello" in command or "hi" in command:
        greetings = [
            "Hello there! How can I help you today?",
            "Hi! I am ready for your commands.",
            "Greetings! What can I do for you?"
        ]
        speak(random.choice(greetings))
        
    elif "time" in command or "date" in command:
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        date_str = now.strftime("%B %d, %Y")
        
        if "time" in command and "date" in command:
            speak(f"The date is {date_str} and the time is {time_str}.")
        elif "time" in command:
            speak(f"The current time is {time_str}.")
        else:
            speak(f"Today's date is {date_str}.")
            
    elif "search" in command or "google" in command:
        # Extract the search query
        query = command.replace("search", "").replace("google", "").replace("for", "").strip()
        if query:
            speak(f"Searching Google for {query}...")
            webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("What would you like me to search for? Try saying 'search for Python'.")
            
    elif "exit" in command or "quit" in command:
        speak("Have a great day! Goodbye.")
        sys.exit()
        
    else:
        speak("I'm not sure how to help with that. Please try another command.")

# 6. Execution Entry
def main():
    speak("Voice Assistant initialized. Say 'hello' or 'quit' to exit.")
    
    while True:
        try:
            command = listen_command()
            process_command(command)
        except KeyboardInterrupt:
            print("\n")
            speak("Goodbye!")
            sys.exit()
        except SystemExit:
            raise
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
