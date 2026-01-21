import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as tb
from ttkbootstrap.widgets.scrolled import ScrolledText
import threading
import os
import sys
import time

# =================== Utility Functions ===================
def resource_path(file_name):
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, file_name)

# ================= APP =================
app = tb.Window(
    title="TEXT2EMO – Text Emotion Detection",
    themename="superhero",
    size=(1100, 600)
)

app.grid_columnconfigure(0, weight=1)
app.grid_columnconfigure(1, weight=2)
app.grid_rowconfigure(0, weight=1)

# ================= THREAD CONTROL =================
stop_event = threading.Event()

# ================= HELPERS =================
def ui(func, *args, **kwargs):
    app.after(0, lambda: func(*args, **kwargs))

def show_error(title, msg):
    messagebox.showerror(title, msg)

def show_info(title, msg):
    messagebox.showinfo(title, msg)

def log_line(text):
    def _log():
        log.text.config(state="normal")
        log.text.insert("end", text + "\n")
        log.text.see("end")
        log.text.config(state="disabled")
    ui(_log)

# ================= MAIN PANELS =================
left_panel = tb.Frame(app)
left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
left_panel.grid_columnconfigure(0, weight=1)

right_panel = tb.Frame(app)
right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
right_panel.grid_rowconfigure(0, weight=1)
right_panel.grid_columnconfigure(0, weight=1)

# ================= TEXT INPUT =================
input_card = tb.Labelframe(left_panel, text="Text Input", padding=15)
input_card.grid(row=0, column=0, sticky="nsew", pady=5)
input_card.grid_columnconfigure(0, weight=1)

text_input = ScrolledText(input_card, height=10)
text_input.grid(row=0, column=0, sticky="nsew")

# ================= SETTINGS =================
settings_card = tb.Labelframe(left_panel, text="Detection Settings", padding=15)
settings_card.grid(row=1, column=0, sticky="ew", pady=5)

confidence_mode = tk.BooleanVar(value=True)

tb.Checkbutton(
    settings_card,
    text="Show Confidence Score",
    variable=confidence_mode,
    bootstyle="success"
).pack(anchor="w")

# ================= LIVE OUTPUT =================
log_card = tb.Labelframe(right_panel, text="Live Output", padding=15)
log_card.grid(row=0, column=0, sticky="nsew")
log_card.grid_rowconfigure(0, weight=1)
log_card.grid_columnconfigure(0, weight=1)

log = ScrolledText(log_card)
log.grid(row=0, column=0, sticky="nsew")
log.text.config(state="disabled")

# ================= BOTTOM BAR =================
bottom_bar = tb.Frame(app)
bottom_bar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
bottom_bar.grid_columnconfigure(0, weight=1)

progress = tb.Progressbar(bottom_bar)
progress.grid(row=0, column=0, columnspan=4, sticky="ew", pady=5)

# ================= EMOTION ENGINE =================
EMOTIONS = {
    "happy": ["happy", "great", "awesome", "love", "amazing", "good"],
    "sad": ["sad", "down", "depressed", "unhappy", "cry"],
    "angry": ["angry", "mad", "furious", "annoyed"],
    "fear": ["scared", "afraid", "fear", "terrified"],
    "surprise": ["surprised", "shocked", "wow"],
    "neutral": []
}

def detect_emotion(text):
    text = text.lower()
    scores = {}

    for emo, words in EMOTIONS.items():
        scores[emo] = sum(word in text for word in words)

    emotion = max(scores, key=scores.get)
    confidence = scores[emotion] / max(1, sum(scores.values()))

    return emotion.capitalize(), round(confidence * 100, 2)

# ================= PROCESSING =================
def analyze_text():
    content = text_input.text.get("1.0", "end").strip()

    if not content:
        ui(show_error, "Missing Input", "Please enter text to analyze.")
        return

    stop_event.clear()
    ui(progress.configure, value=0)

    def clear_log():
        log.text.config(state="normal")
        log.text.delete("1.0", "end")
        log.text.config(state="disabled")

    ui(clear_log)
    log_line("▶ Emotion analysis started...")

    time.sleep(0.3)
    ui(progress.configure, value=40)

    emotion, confidence = detect_emotion(content)

    time.sleep(0.3)
    ui(progress.configure, value=80)

    if confidence_mode.get():
        log_line(f"Detected Emotion: {emotion}")
        log_line(f"Confidence: {confidence}%")
    else:
        log_line(f"Detected Emotion: {emotion}")

    ui(progress.configure, value=100)
    ui(show_info, "Done", "Emotion analysis completed.")

# ================= HELP =================
def show_help():
    win = tb.Toplevel(app)
    win.title("📘 TEXT2EMO – Help")
    win.geometry("300x360")
    win.resizable(False, False)
    win.grab_set()

    # Remove minimize & maximize buttons (Windows style)
    win.attributes("-toolwindow", True)

    # ===== Center window relative to main app =====
    app.update_idletasks()
    root_x = app.winfo_x()
    root_y = app.winfo_y()
    root_w = app.winfo_width()
    root_h = app.winfo_height()

    win_w, win_h = 300, 360
    pos_x = root_x + (root_w // 2) - (win_w // 2)
    pos_y = root_y + (root_h // 2) - (win_h // 2)

    win.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")

    # ===== Content =====
    tb.Label(
        win,
        text=(
            "TEXT2EMO analyzes written text and detects\n"
            "the dominant emotional tone.\n\n"
            "• Offline & privacy-safe\n"
            "• Supports short or long text\n"
            "• Designed for sentiment screening\n\n"
            "Typical uses:\n"
            "• Chat moderation\n"
            "• Feedback analysis\n"
            "• Emotional tone checks\n\n"
            "Developer\n"
            "TEXT2EMO\n"
            "Developed by Mate Technologies\n\n"
            "https://matetools.gumroad.com"
        ),
        wraplength=440,
        justify="left"
    ).pack(padx=20, pady=20)

    tb.Button(
        win,
        text="Close",
        bootstyle="danger-outline",
        width=15,
        command=win.destroy
    ).pack(pady=10)

# ================= BUTTONS =================
tb.Button(
    bottom_bar,
    text="Analyze Text",
    bootstyle="success",
    width=20,
    command=lambda: threading.Thread(target=analyze_text, daemon=True).start()
).grid(row=1, column=0, padx=5, pady=5, sticky="w")

tb.Button(
    bottom_bar,
    text="Stop",
    bootstyle="danger",
    width=15,
    command=lambda: stop_event.set()
).grid(row=1, column=1, padx=5, pady=5, sticky="w")

tb.Button(
    bottom_bar,
    text="Help",
    bootstyle="info",
    width=15,
    command=show_help
).grid(row=1, column=3, padx=5, pady=5, sticky="e")

app.mainloop()
