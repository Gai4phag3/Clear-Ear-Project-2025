import speech_recognition as sr
import sys

recognizer = sr.Recognizer()
microphone = sr.Microphone()

print("Adjusting for ambient noise... Please wait.")
with microphone as source:
    recognizer.adjust_for_ambient_noise(source, duration=1)

print("Listening started. Speak clearly! (Press Ctrl+C to stop)\n")

paragraph = ""

try:
    with microphone as source:
        while True:
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                text = recognizer.recognize_google(audio)
                paragraph += " " + text

                # Clear the previous line and reprint the updated paragraph
                sys.stdout.write("\r" + " " * 1000 + "\r")  # Clear line
                sys.stdout.write(paragraph)
                sys.stdout.flush()
            except sr.WaitTimeoutError:
                continue  # No speech, keep waiting
            except sr.UnknownValueError:
                continue  # Couldn’t understand speech
            except sr.RequestError as e:
                print(f"\nCould not request results; {e}")
                break
except KeyboardInterrupt:
    print("\n\nStopped by user.")
