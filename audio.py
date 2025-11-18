import speech_recognition as sr
import sys
import re

recognizer = sr.Recognizer()
microphone = sr.Microphone()

paragraph = ""
file_path = "transcription.txt"
trigger_file_path = "trigger_sentences.txt"

trigger_words = ["boarding", "departure", "arrival", "delay", "gate", "next stop", "final call", "attention", "safety", "doors closing", "platform change", "gate change", "track change", "transfer", "express", "local", "service disruption", "connection", "on time", "cancelled", "terminates here", "approaching", "last stop"]

saved_chunks = set()
in_progress_chunk = ""

# Clear files at start
with open("transcription.txt", "w", encoding="utf-8") as f:
    f.truncate(0)

with open("trigger_sentences.txt", "w", encoding="utf-8") as f:
    f.truncate(0)


print("Adjusting for ambient noise... Please wait.")
with microphone as source:
    recognizer.adjust_for_ambient_noise(source, duration=1)

print("Listening started. Speak clearly! (Press Ctrl+C to stop)\n")


def smart_append(paragraph, new_text):
    new_text = new_text.strip()
    if len(paragraph) == 0 or paragraph.endswith((".", "!", "?")):
        new_text = new_text[0].upper() + new_text[1:]

    last_chunk = paragraph.strip().split()[-3:] if paragraph else []
    last_few_words = " ".join(last_chunk).lower()

    if not paragraph.endswith((".", "!", "?")):
        if len(new_text.split()) > 4 and not last_few_words.startswith(("and", "but", "or", "so", "because", "then")):
            paragraph += "."
        else:
            paragraph += ","

    paragraph += " " + new_text
    return paragraph


def get_trigger_chunks(paragraph, trigger_words, saved_chunks):
    sentences = re.split(r'(?<=[.?!])\s+', paragraph.strip())
    new_chunks = []
    temp_chunk = ""

    for i, sentence in enumerate(sentences):
        lower_sentence = sentence.lower()
        if any(word in lower_sentence for word in trigger_words):
            chunk_sentences = sentences[i:i+3]
            chunk = " ".join(chunk_sentences).strip()
            chunk_key = " ".join(chunk.split()).lower()

            if len(chunk_sentences) < 3:
                return None, chunk  # Incomplete, return as temporary
            elif chunk_key not in saved_chunks:
                saved_chunks.add(chunk_key)
                new_chunks.append(chunk)

    return new_chunks, None


