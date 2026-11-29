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


class RoundButton(tk.Canvas):
    # Pill shaped canvas button with a smooth hover colour change

    def __init__(self, parent, text, colour, hover, command,
                 width=300, height=48, textColour="white"):
        super().__init__(parent, width=width, height=height, bg=BG,
                         highlightthickness=0, cursor="hand2")
        self.colour = colour
        self.hover = hover
        self.command = command
        self.shape = self.roundRect(2, 2, width - 2, height - 2, 24, colour)
        self.create_text(width / 2, height / 2, text=text, fill=textColour,
                         font=(BODY, 12, "bold"))
        self.bind("<Enter>", lambda event: self.glow(0))
        self.bind("<Leave>", lambda event: self.itemconfig(self.shape, fill=self.colour))
        self.bind("<ButtonRelease-1>", lambda event: self.command())

    def roundRect(self, x1, y1, x2, y2, r, colour):
        # Build a rounded rectangle polygon from the corner points
        points = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
                  x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
                  x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.create_polygon(points, smooth=True, fill=colour, outline="")

    def glow(self, step):
        # Fade the button colour toward the hover colour in 5 steps
        self.itemconfig(self.shape, fill=blend(self.colour, self.hover, step / 5))
        if step < 5:
            self.after(20, self.glow, step + 1)


def displayMenu():
    # Show the fading title, three difficulty buttons and the best score
    clearScreen()
    title = tk.Label(window, text="Maths Quiz", font=(HEAD, 34, "bold"),
                     bg=BG, fg=BG)
    title.pack(pady=(60, 8))
    fadeIn(title, TEXT)
    tk.Label(window, text="Choose your difficulty", font=(BODY, 12),
             bg=BG, fg=MUTED).pack(pady=(0, 45))

    RoundButton(window, "1. Easy (1 digit)", GREEN, "#4BD39A",
                lambda: startQuiz(1), width=320).pack(pady=12)
    RoundButton(window, "2. Moderate (2 digits)", AMBER, "#FFC247",
                lambda: startQuiz(2), width=320, textColour="#1A1A1A").pack(pady=12)
    RoundButton(window, "3. Advanced (4 digits)", RED, "#FF6B60",
                lambda: startQuiz(3), width=320).pack(pady=12)

    if bestScore > 0:
        tk.Label(window, text="Best score this session: " + str(bestScore),
                 font=(BODY, 11), bg=BG, fg=MUTED).pack(pady=(30, 0))


def randomInt(chosenLevel):
    # Return a random number with 1, 2 or 4 digits depending on the level
    if chosenLevel == 1:
        return random.randint(1, 9)
    elif chosenLevel == 2:
        return random.randint(10, 99)
    else:
        return random.randint(1000, 9999)


def decideOperation():
    # Randomly choose addition or subtraction
    if random.randint(1, 2) == 1:
        return "+"
    else:
        return "-"


def startQuiz(chosenLevel):
    # Reset the level, question counter and score then begin
    global level, questionNum, score
    level = chosenLevel
    questionNum = 0
    score = 0
    nextQuestion()


def nextQuestion():
    # Move to the next question or show the results after ten
    global questionNum, tries
    if questionNum == 10:
        displayResults()
    else:
        questionNum += 1
        tries = 1
        displayProblem()


def growBar(bar, target, current=0):
    # Animate the progress bar width up to its target
    bar.delete("fill")
    bar.create_rectangle(0, 0, current, 8, fill=GREEN, width=0, tags="fill")
    if current < target:
        later(15, growBar, bar, target, min(current + 8, target))


def displayProblem():
    # Build the question screen with a new random sum
    global correctAnswer, answerBox
    clearScreen()

    num1 = randomInt(level)
    num2 = randomInt(level)
    operation = decideOperation()

    if operation == "+":
        correctAnswer = num1 + num2
    else:
        correctAnswer = num1 - num2

    tk.Label(window, text="Question " + str(questionNum) + " of 10",
             font=(BODY, 12), bg=BG, fg=MUTED).pack(pady=(40, 6))

    bar = tk.Canvas(window, width=320, height=8, bg=ENTRY_BG, highlightthickness=0)
    bar.pack()
    growBar(bar, int(320 * questionNum / 10))

    tk.Label(window, text="Score: " + str(score),
             font=(BODY, 13, "bold"), bg=BG, fg=TEXT).pack(pady=(14, 25))

    card = tk.Frame(window, bg=CARD, padx=50, pady=30)
    card.pack(pady=15)
    question = tk.Label(card, text=str(num1) + " " + operation + " " + str(num2) + " =",
                        font=(HEAD, 40, "bold"), bg=CARD, fg=CARD)
    question.pack()
    fadeIn2(question)

    answerBox = tk.Entry(window, font=(BODY, 20), width=10, justify="center",
                         bg=ENTRY_BG, fg=TEXT, relief="flat",
                         insertbackground=TEXT)
    answerBox.pack(pady=25, ipady=8)
    answerBox.focus()
    answerBox.bind("<Return>", lambda event: checkAnswer())

    RoundButton(window, "Submit", BLUE, "#6AA8FF",
                checkAnswer, width=220).pack(pady=8)
    RoundButton(window, "Back to Menu", GREY, "#6F7787",
                displayMenu, width=220).pack(pady=8)


def fadeIn2(label, step=0):
    # Fade the question text from the card colour up to white
    label.config(fg=blend(CARD, TEXT, step / 8))
    if step < 8:
        later(30, fadeIn2, label, step + 1)


def isCorrect(userAnswer, correct, attempt):
    # Show feedback and report whether the answer was right
    if userAnswer == correct:
        messagebox.showinfo("Correct!", "Well done, that's right!")
        return True
    if attempt == 1:
        messagebox.showinfo("Not quite", "That's wrong, but you get one more try.")
    else:
        messagebox.showinfo("Wrong", "Sorry, the right answer was " + str(correct) + ".")
    return False


def checkAnswer():
    # Validate the input, update the score and decide what happens next
    global score, tries

    try:
        userAnswer = int(answerBox.get())
    except ValueError:
        messagebox.showwarning("Hold on", "Please type a whole number.")
        return

    if isCorrect(userAnswer, correctAnswer, tries):
        if tries == 1:
            score += 10
        else:
            score += 5
        nextQuestion()
    elif tries == 1:
        tries = 2
        answerBox.delete(0, tk.END)
    else:
        nextQuestion()


def countUp(label, target, current=0):
    # Animate the score counting up to the final value
    label.config(text="Your score: " + str(current) + " out of 100")
    if current < target:
        later(40, countUp, label, target, min(current + 5, target))


def displayResults():
    # Show the final score, grade and play again options
    global bestScore
    clearScreen()

    if score > bestScore:
        bestScore = score

    if score > 90:
        grade = "A+"
    elif score >= 80:
        grade = "A"
    elif score >= 70:
        grade = "B"
    elif score >= 60:
        grade = "C"
    elif score >= 50:
        grade = "D"
    else:
        grade = "F"

    if score >= 70:
        gradeColour = GREEN
    elif score >= 50:
        gradeColour = AMBER
    else:
        gradeColour = RED

    tk.Label(window, text="Quiz finished!", font=(HEAD, 30, "bold"),
             bg=BG, fg=TEXT).pack(pady=(60, 25))
    scoreLabel = tk.Label(window, text="Your score: 0 out of 100",
                          font=(BODY, 16), bg=BG, fg=TEXT)
    scoreLabel.pack(pady=8)
    countUp(scoreLabel, score)
    gradeLabel = tk.Label(window, text="Your grade: " + grade,
                          font=(HEAD, 26, "bold"), bg=BG, fg=BG)
    gradeLabel.pack(pady=12)
    fadeIn(gradeLabel, gradeColour)
    tk.Label(window, text="Do you want to play again?",
             font=(BODY, 12), bg=BG, fg=MUTED).pack(pady=(35, 15))

    RoundButton(window, "Play Again", GREEN, "#4BD39A",
                displayMenu, width=240).pack(pady=8)
    RoundButton(window, "Quit", RED, "#FF6B60",
                window.destroy, width=240).pack(pady=8)


displayMenu()
window.mainloop()