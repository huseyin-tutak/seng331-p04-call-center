"""Draw one process flowchart per event of the P04 event graph (course slides, Week 3-4, p. 20).

A flowchart shows, for one event: the order of the processing steps, which variables are updated, which new
events are scheduled and which statistics are collected. Ellipses = start / Return, boxes = steps,
diamonds = decisions. Writes figures/event_flowcharts.png (+ .svg).
Usage (from the repository root):  python tools/draw_flowcharts.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)

# event title -> list of steps; a tuple ("?", question, yes_text, no_text) is a decision diamond
EVENTS = [
    ("Run", ["N ← 0,  Q ← 0,  S ← c,  P ← 0",
             "Schedule first Arrival at t_A",
             "Schedule Close Doors at T = 480"]),
    ("Arrival", ["N ← N + 1; record arrival time\ndraw service time t_S and choice D",
                 "Schedule next Arrival at now + t_A\n(not after T: Close Doors cancels it)",
                 ("?", "Q > K and D = 1 ?", "Schedule Callback Request now", "Schedule Join Queue now")]),
    ("Callback Request", ["P ← P + 1; record request time",
                          "Schedule Callback Return at now + t_CB"]),
    ("Callback Return", ["P ← P − 1; record return time\n(callback-list delay = t_CB)",
                         "Schedule Join Queue now"]),
    ("Join Queue", ["Q ← Q + 1; record queue-entry time",
                    ("?", "S > 0 ? (agent free)", "Schedule Start Service now", "wait in the FCFS queue")]),
    ("Start Service", ["Take the first waiting caller (FCFS)\nQ ← Q − 1,  S ← S − 1",
                       "Record queue delay and\ndelay before service",
                       "Schedule End Service at now + t_S"]),
    ("End Service", ["S ← S + 1; record departure time\nand time in system",
                     ("?", "Q > 0 ?", "Schedule Start Service now", "agent becomes idle")]),
    ("Close Doors", ["Cancel the pending Arrival\n(no new calls after T)",
                     "Calls in the system are still served"]),
]

BLUE, EDGE = "#4472C4", "#1F3864"


def ellipse(ax, x, y, w, h, text):
    ax.add_patch(Ellipse((x, y), w, h, fc=BLUE, ec=EDGE, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=10.5, color="white", weight="bold")


def box(ax, x, y, w, h, text, fc="white"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="square,pad=0.02", fc=fc, ec=EDGE, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=8.6)


def arrow(ax, x, y0, y1):
    ax.annotate("", xy=(x, y1), xytext=(x, y0), arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.3))


def draw_event(ax, title, steps):
    ax.set_xlim(0, 10)
    ax.axis("off")
    heights = []
    for s in steps:
        heights.append(2.4 if isinstance(s, tuple) else (1.15 if "\n" in s else 0.85))
    y, gap = 10.0, 0.45
    ellipse(ax, 5, y, 4.4, 0.9, title)
    prev = y - 0.45
    for s, h in zip(steps, heights):
        top = prev - gap
        if isinstance(s, tuple):
            _, q, yes, no = s
            cy = top - 1.0
            arrow(ax, 5, prev, cy + 0.55)
            ax.add_patch(Polygon([(5, cy + 0.62), (8.0, cy), (5, cy - 0.62), (2.0, cy)], closed=True, fc="#EAF1FB", ec=EDGE, lw=1.2))
            ax.text(5, cy, q, ha="center", va="center", fontsize=8.8)
            yy = cy - 1.45
            box(ax, 2.55, yy, 4.5, 0.75, yes)
            box(ax, 7.45, yy, 4.5, 0.75, no)
            for x_box, x_edge, word, color in ((2.55, 3.5, "yes", "#2A7F3F"), (7.45, 6.5, "no", "#B03030")):
                ax.annotate("", xy=(x_box, yy + 0.38), xytext=(x_edge, cy - 0.31),
                            arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1))
                ax.text(x_edge + (-1.0 if word == "yes" else 1.0), cy - 0.62, word, fontsize=9.5, color=color, ha="center", weight="bold")
            prev = yy - 0.38
            bottom = prev
        else:
            cy = top - h / 2
            arrow(ax, 5, prev, cy + h / 2)
            box(ax, 5, cy, 8.6, h, s)
            prev = cy - h / 2
    # final ellipse
    end = prev - 0.8
    if isinstance(steps[-1], tuple):
        for x0 in (2.55, 7.45):
            ax.plot([x0, 5], [prev, end + 0.45], color="#333333", lw=1.1)
    else:
        arrow(ax, 5, prev, end + 0.4)
    ellipse(ax, 5, end, 2.6, 0.75, "Return")
    ax.set_ylim(1.5, 10.7)


def main():
    fig, axes = plt.subplots(2, 4, figsize=(18.5, 11.2))
    for ax, (title, steps) in zip(axes.ravel(), EVENTS):
        draw_event(ax, title, steps)
    fig.suptitle("Process flowcharts of the events — P04 Call Center with Callback Option", fontsize=16, weight="bold", y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "event_flowcharts.png", dpi=110, facecolor="white")
    fig.savefig(OUT / "event_flowcharts.svg", facecolor="white")
    plt.close(fig)
    print("written: event_flowcharts.png, event_flowcharts.svg")


if __name__ == "__main__":
    main()
