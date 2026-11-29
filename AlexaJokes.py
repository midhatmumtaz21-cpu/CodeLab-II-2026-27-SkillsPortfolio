import os
import glob
import math
import random
import tkinter as tk
from tkinter import ttk

BG = "#E3E2BE"
DARK = "#3D3D12"
BTN = "#6E7326"
BTN_HOVER = "#565A1B"
CARD = "#CFCE97"
PUNCH = "#7A3E10"

window = tk.Tk()
window.title("Alexa Joke Assistant")
window.geometry("560x520")
window.configure(bg=BG)

icon = tk.PhotoImage(width=32, height=32)  # draw a round olive icon pixel by pixel
for x in range(32):
    for y in range(32):
        d = math.hypot(x - 15.5, y - 15.5)
        if 8 <= d <= 11:
            icon.put(CARD, (x, y))
        elif d <= 15:
            icon.put(BTN, (x, y))
window.iconphoto(True, icon)
folder = os.path.dirname(os.path.abspath(__file__))
matches = glob.glob(os.path.join(folder, "**", "randomJokes.txt"), recursive=True)
jokesFile = matches[0]

jokes = []
with open(jokesFile, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if "?" in line:
            parts = line.split("?", 1)
            jokes.append([parts[0] + "?", parts[1]])

currentJoke = None
animJobs = []


def blend(c1, c2, t):  # linear rgb interpolation between two hex colors
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    mixed = [round(a[i] + (b[i] - a[i]) * t) for i in range(3)]
    return "#%02x%02x%02x" % tuple(mixed)


def later(ms, func, *args):  # schedule callback and track after() timer id
    animJobs.append(window.after(ms, func, *args))


def stopAnimations():  # cancel pending after() callbacks and clear queue
    for job in animJobs:
        window.after_cancel(job)
    animJobs.clear()
    stage.delete("all")   

def thinking(step=0):  # animate loading dots then start setup typewriter
    if step < 8:
        setupLabel.config(text="Alexa is thinking" + "." * (step % 4))
        later(220, thinking, step + 1)
    else:
        typewriter(currentJoke[0])


def typewriter(text, i=0):  # slice string prefix recursively on timer ticks
    setupLabel.config(text=text[:i])
    if i < len(text):
        later(35, typewriter, text, i + 1)


def fadeIn(step=0, steps=12):  # step punchline foreground color toward target hex
    punchlineLabel.config(fg=blend(CARD, PUNCH, step / steps))
    if step < steps:
        later(45, fadeIn, step + 1, steps)


def pulseTitle(step=0):  # drive continuous sine wave color oscillation
    t = (math.sin(step / 8) + 1) / 2
    titleLabel.config(fg=blend(DARK, BTN, t))
    window.after(60, pulseTitle, step + 1)
COLORS = [PUNCH, BTN, "#E8B923", "#D9534F", "#4F8FBF", "#F5F5DC"]


def ripple(step=0, total=40):  # sonar rings expanding while Alexa thinks
    stage.delete("all")
    if step >= total:
        return
    cx, cy = stage.winfo_width() / 2, 50
    for k in range(3):
        p = ((step + k * 13) % 40) / 40
        r = 8 + p * 34
        stage.create_oval(cx - r, cy - r, cx + r, cy + r,
                          outline=blend(BTN, BG, p), width=3)
    later(45, ripple, step + 1, total)


def confetti():  # launch pieces upward from bottom centre
    stage.delete("all")
    w = stage.winfo_width()
    pieces = []
    for _ in range(70):
        size = random.randint(5, 9)
        item = stage.create_rectangle(w / 2, 95, w / 2 + size, 95 + size,
                                      fill=random.choice(COLORS), outline="")
        pieces.append([item, random.uniform(-7, 7), random.uniform(-10, -4)])
    fall(pieces)


def fall(pieces, frame=0):  # apply gravity each tick then clear
    for p in pieces:
        p[2] += 0.6
        stage.move(p[0], p[1], p[2])
    if frame < 60:
        later(30, fall, pieces, frame + 1)
    else:
        stage.delete("all")

style = ttk.Style()
style.theme_use("clam")
style.configure("Olive.TButton", background=BTN, foreground="white",
                font=("Arial", 13, "bold"), padding=8, borderwidth=0,
                focuscolor=BTN)
style.map("Olive.TButton", background=[("active", BTN_HOVER)])

titleLabel = tk.Label(window, text="Alexa Joke Assistant",
                      font=("Arial", 22, "bold"), bg=BG, fg=DARK)
titleLabel.pack(pady=(20, 10))

jokeBox = tk.Frame(window, bg=CARD, padx=15, pady=15)
jokeBox.pack(padx=30, pady=10, fill="x")

setupLabel = tk.Label(jokeBox, text="", font=("Arial", 15), bg=CARD, fg=DARK,
                      wraplength=460, height=3)
setupLabel.pack()
punchlineLabel = tk.Label(jokeBox, text="", font=("Arial", 15, "bold"), bg=CARD,
                          fg=PUNCH, wraplength=460, height=3)
punchlineLabel.pack()
def tellJoke():  # pick non repeating joke and start setup animation
    global currentJoke
    stopAnimations()
    newJoke = random.choice(jokes)
    while newJoke == currentJoke:
        newJoke = random.choice(jokes)
    currentJoke = newJoke
    punchlineLabel.config(text="")
    thinking()
    ripple()      


def showPunchline():  # snap setup text and fade in punchline label
    if currentJoke is None:
        setupLabel.config(text="Ask Alexa for a joke first!")
        return
    stopAnimations()
    setupLabel.config(text=currentJoke[0])
    punchlineLabel.config(text=currentJoke[1], fg=CARD)
    fadeIn()
    confetti()   

buttonFrame = tk.Frame(window, bg=BG)
buttonFrame.pack(pady=10)

ttk.Button(buttonFrame, text="Alexa tell me a Joke", style="Olive.TButton",
           width=22, command=tellJoke).grid(row=0, column=0, padx=6, pady=6)
ttk.Button(buttonFrame, text="Show Punchline", style="Olive.TButton",
           width=22, command=showPunchline).grid(row=0, column=1, padx=6, pady=6)
ttk.Button(buttonFrame, text="Next Joke", style="Olive.TButton",
           width=22, command=tellJoke).grid(row=1, column=0, padx=6, pady=6)
ttk.Button(buttonFrame, text="Quit", style="Olive.TButton",
           width=22, command=window.destroy).grid(row=1, column=1, padx=6, pady=6)
stage = tk.Canvas(window, bg=BG, height=100, highlightthickness=0)
stage.pack(fill="x", side="bottom")
pulseTitle()
window.mainloop()