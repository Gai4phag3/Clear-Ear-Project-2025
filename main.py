import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import re
import winsound
from audio import *

# GUI Setup
root = tk.Tk()
root.title("Clear-Ear: Deaf Travel Assistant")
root.geometry("520x800")
root.configure(bg="#f0f0f0")

# ---- Update Info Function ----
def update_info(event):
    widget = event.widget
    if widget == flight_entry and flight_entry.get().strip():
        flight_info_label.config(text="Gate: C3\nBoarding Time: 1:30 PM\nStatus: On Time")
    elif widget == flight_entry:
        flight_info_label.config(text="")

    if widget == bus_route_entry and bus_route_entry.get().strip():
        bus_info_label.config(text="Stop: Main & 5th\nETA: 4 mins\nWeather: Clear")
    elif widget == bus_route_entry:
        bus_info_label.config(text="")

    if widget == subway_entry and subway_entry.get().strip():
        subway_info_label.config(text="Next train to Uptown in 3 mins\nDelay: Minor")
    elif widget == subway_entry:
        subway_info_label.config(text="")

    if widget == train_entry and train_entry.get().strip():
        train_info_label.config(text="Departure: 5:20 PM\nPlatform: 2\nTrack Change: Yes")
    elif widget == train_entry:
        train_info_label.config(text="")

# ---- Title ----
title = tk.Label(root, text="Clear-Ear", font=("Helvetica", 20, "bold"), bg="#f0f0f0")
title.pack(pady=10)

# ---- Flight Tracker ----
flight_frame = tk.LabelFrame(root, text="✈️ Flight Tracker", padx=10, pady=10, bg="#ffffff")
flight_frame.pack(fill="x", padx=20, pady=5)
tk.Label(flight_frame, text="Flight Number:", bg="#ffffff").pack(anchor="w")
flight_entry = tk.Entry(flight_frame, width=30)
flight_entry.pack(pady=5)
flight_info_label = tk.Label(flight_frame, text="", fg="blue", bg="#ffffff")
flight_info_label.pack()

# ---- Bus Tracker ----
bus_frame = tk.LabelFrame(root, text="🚌 Bus Stop Alert", padx=10, pady=10, bg="#ffffff")
bus_frame.pack(fill="x", padx=20, pady=5)
tk.Label(bus_frame, text="Bus Route:", bg="#ffffff").pack(anchor="w")
bus_route_entry = tk.Entry(bus_frame, width=30)
bus_route_entry.pack(pady=5)
bus_info_label = tk.Label(bus_frame, text="", fg="green", bg="#ffffff")
bus_info_label.pack()

# ---- Subway Tracker ----
subway_frame = tk.LabelFrame(root, text="🚇 Subway Tracker", padx=10, pady=10, bg="#ffffff")
subway_frame.pack(fill="x", padx=20, pady=5)
tk.Label(subway_frame, text="Subway Line:", bg="#ffffff").pack(anchor="w")
subway_entry = tk.Entry(subway_frame, width=30)
subway_entry.pack(pady=5)
subway_info_label = tk.Label(subway_frame, text="", fg="purple", bg="#ffffff")
subway_info_label.pack()

# ---- Train Tracker ----
train_frame = tk.LabelFrame(root, text="🚆 Train Tracker", padx=10, pady=10, bg="#ffffff")
train_frame.pack(fill="x", padx=20, pady=5)
tk.Label(train_frame, text="Train Number:", bg="#ffffff").pack(anchor="w")
train_entry = tk.Entry(train_frame, width=30)
train_entry.pack(pady=5)
train_info_label = tk.Label(train_frame, text="", fg="brown", bg="#ffffff")
train_info_label.pack()

# ---- Live Captions ----
announce_frame = tk.LabelFrame(root, text="🔊 Live Announcement Captions", padx=10, pady=10, bg="#ffffff")
announce_frame.pack(fill="both", expand=True, padx=20, pady=10)

announcement_box = tk.Text(announce_frame, height=10, wrap="word", font=("Courier", 12))
announcement_box.insert("1.0", "")
announcement_box.config(state="disabled")
announcement_box.pack(fill="both", expand=True)

# ---- Footer ----
footer = tk.Label(root, text="For Deaf & Hard-of-Hearing Travelers", font=("Helvetica", 10), bg="#f0f0f0", fg="gray")
footer.pack(pady=10)

# ---- Track triggered sentences ----
triggered_sentences = set()

# ---- Transcription Loop ----
def listen_and_transcribe():
    global paragraph
    try:
        with microphone as source:
            while True:
                try:
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    text = recognizer.recognize_google(audio)
                    paragraph = smart_append(paragraph, text)

                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(paragraph.strip())

                    new_chunks, temp_chunk = get_trigger_chunks(paragraph, trigger_words, saved_chunks)
                    with open(trigger_file_path, "w", encoding="utf-8") as f:
                        if temp_chunk:
                            f.write(temp_chunk.strip() + "\n")
                        else:
                            for chunk in saved_chunks:
                                f.write(chunk.strip() + "\n\n")

                    def update_gui():
                        announcement_box.config(state="normal")
                        announcement_box.delete("1.0", "end")
                        announcement_box.tag_delete("highlight")
                        announcement_box.tag_config("highlight", background="yellow", foreground="black")

                        # Split into complete sentences
                        sentences = re.split(r'(?<=[.?!])\s+', paragraph.strip())
                        
                        for sentence in sentences:
                            clean_sentence = sentence.strip()

                            if not clean_sentence:
                                continue

                            start_index = announcement_box.index("end-1c")
                            announcement_box.insert("end", clean_sentence + " ")
                            end_index = announcement_box.index("end-1c")

                            if any(word in clean_sentence.lower() for word in trigger_words):
                                announcement_box.tag_add("highlight", start_index, end_index)

                                if clean_sentence not in triggered_sentences:
                                    triggered_sentences.add(clean_sentence)
                                    winsound.Beep(1000, 500)

                        announcement_box.config(state="disabled")

                    root.after(0, update_gui)

                except sr.WaitTimeoutError:
                    continue
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as e:
                    print(f"\nCould not request results; {e}")
                    break
    except KeyboardInterrupt:
        print("\nStopped by user.")
        print(f"Paragraph saved to: {file_path}")
        print(f"Triggers saved to: {trigger_file_path}")

# ---- Bind Enter key to each entry ----
flight_entry.bind("<Return>", update_info)
bus_route_entry.bind("<Return>", update_info)
subway_entry.bind("<Return>", update_info)
train_entry.bind("<Return>", update_info)

# ---- Start Background Thread ----
threading.Thread(target=listen_and_transcribe, daemon=True).start()

# ---- Start GUI Loop ----
root.mainloop()
