from vosk import Model, KaldiRecognizer
import pyaudio
import json
import re

trigger_words = ["boarding", "departure", "arrival", "delay", "gate", "next stop", "final call", "attention", "safety", "doors closing", "platform change", "gate change", "track change", "transfer", "express", "local", "service disruption", "connection", "on time", "cancelled", "terminates here", "approaching", "last stop"]

model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, 16000)
mic = pyaudio.PyAudio()

stream = mic.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
stream.start_stream()

paragraph = ""
saved_chunks = set()

print("Listening... (Ctrl+C to stop)\n")

try:
    while True:
        data = stream.read(4000, exception_on_overflow=False)
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "").strip()
            if text:
                print(f"You said: {text}")
                paragraph += " " + text

                # Trigger detection
                for word in trigger_words:
                    if re.search(rf'\b{re.escape(word)}\b', text.lower()):
                        if text.lower() not in saved_chunks:
                            saved_chunks.add(text.lower())
                            with open("trigger_sentences.txt", "a", encoding="utf-8") as f:
                                f.write(text + "\n")
except KeyboardInterrupt:
    print("\nStopped by user.")

stream.stop_stream()
stream.close()
mic.terminate()
