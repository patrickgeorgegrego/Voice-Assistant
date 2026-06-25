# Resilient Desktop Voice Assistant

This is a Python-based desktop voice assistant built as a graduation portfolio project. It demonstrates strong software engineering practices, robust error handling, and API integration.

## Features

- **Speech-to-Text**: Uses the `speech_recognition` library to capture voice commands and transcribe them via the Google Web Speech API.
- **Text-to-Speech**: Uses the `pyttsx3` library for vocalizing responses.
- **Robust Error Handling**: If the microphone hardware, drivers, or system audio libraries (like `PyAudio`) are missing or fail, the assistant gracefully falls back to a terminal text-input mode without crashing.
- **Dynamic Commands**:
  - `hello` / `hi`: Responds with a randomized warm greeting.
  - `time` / `date`: Checks the system clock and vocalizes the current time or date.
  - `search` / `google`: Extracts the query from your command and automatically opens a browser to perform a Google search.
  - `exit` / `quit`: Gracefully exits the application.

## Prerequisites

To run this project, you will need Python 3.x installed. The following libraries are also required:

```bash
pip install SpeechRecognition pyttsx3 pyaudio
```

*(Note: If `PyAudio` cannot be installed on your system, the program will still run securely using the text-fallback mechanism.)*

## Usage

Activate your virtual environment and run the script:

```bash
python assistant.py
```

The assistant will attempt to initialize text-to-speech and microphone inputs. Follow the audio prompts or text fallbacks to interact with it.
