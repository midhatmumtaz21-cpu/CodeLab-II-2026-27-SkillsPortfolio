import random
import tkinter as tk
from tkinter import ttk, messagebox

# Dark theme palette for the quiz UI
BG = "#0F1115"
CARD = "#1B1F27"
TEXT = "#EDEDED"
MUTED = "#8B93A1"
ENTRY_BG = "#262B35"
GREEN = "#2E9E6B"
AMBER = "#D99A1E"
RED = "#D2483F"
BLUE = "#3B82F6"
GREY = "#4A4F5A"

HEAD = "Trebuchet MS"
BODY = "Tahoma"

# Track quiz progress and active timers
level = 1
questionNum = 0
score = 0
tries = 1
correctAnswer = 0
answerBox = None
bestScore = 0
animJobs = []

window = tk.Tk()
window.title("Maths Quiz")
window.geometry("560x640")
window.resizable(False, False)
window.configure(bg=BG)

# Draw a circular amber badge with a dark plus sign for the app icon
icon = tk.PhotoImage(width=32, height=32)
for x in range(32):
    for y in range(32):
        if (x - 15.5) ** 2 + (y - 15.5) ** 2 <= 15 ** 2:
            icon.put(AMBER, to=(x, y))
icon.put("#1A1A1A", to=(14, 5, 18, 14))
icon.put("#1A1A1A", to=(10, 8, 22, 11))
icon.put("#1A1A1A", to=(10, 21, 22, 24))
window.iconphoto(True, icon)


def blend(c1, c2, t):
    # Interpolate RGB channels between two hex colors
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return "#%02x%02x%02x" % (r, g, b)


def later(ms, func, *args):
    # Schedule a callback and save its ID for cleanup
    animJobs.append(window.after(ms, func, *args))


def stopAnimations():
    # Cancel pending callbacks so screen transitions don't crash
    for job in animJobs:
        window.after_cancel(job)
    animJobs.clear()


def fadeIn(label, colour, step=0):
    # Step label text color from background to target color
    label.config(fg=blend(BG, colour, step / 12))
    if step < 12:
        later(35, fadeIn, label, colour, step + 1)


BTN = GREEN
BTN_HOVER = "#37B97E"
DARK = TEXT

# Use clam theme so custom button colors apply reliably
style = ttk.Style()
style.theme_use("clam")
style.configure("Sage.TButton", background=BTN, foreground="white",
                font=("Arial", 13, "bold"), padding=8, borderwidth=0,
                focuscolor=BTN)
style.map("Sage.TButton", background=[("active", BTN_HOVER)])


def clearScreen():
    # Stop timers and remove all current widgets
    stopAnimations()
    for widget in window.winfo_children():
        widget.destroy()