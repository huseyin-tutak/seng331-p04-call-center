"""Live 2D animation of SENG 331 project P04 (call center with callback option).

The script runs the real SimPy model of the notebook and draws its state while the simulation advances
(`env.step()`), in a Tk window. Usage:

    python tools/live_animation.py [--agents 5] [--threshold 3] [--seed 0] [--speed 15]

Keys: space = pause / resume, + / - = faster / slower, R = restart, Esc = quit.
"""
import argparse
import heapq
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import simpy

NAME = "P04_Call_Center_Callback.ipynb"
BLUE, PURPLE, GREY, BG = "#3B73B9", "#8E5BA8", "#D5DBE3", "#FFFFFF"


def find_notebook():
    """The notebook is normally in ../notebooks; it may also lie next to the script or in the current folder."""
    here = Path(__file__).resolve().parent
    for folder in (here.parent / "notebooks", here.parent, here, Path.cwd(), Path.cwd() / "notebooks"):
        if (folder / NAME).exists():
            return folder / NAME
    raise SystemExit(f"{NAME} not found; start the script with --notebook PATH")


def load_model(notebook=None):
    """Return the names defined by the notebook's model cells (BASE, make_streams, SystemState, CallCenter, ...)."""
    notebook = Path(notebook) if notebook else find_notebook()
    starts = (r"^BASE = dict\(", r"^def make_streams", r"^class SystemState", r"^class CallCenter")
    ns = {"np": np, "pd": pd, "simpy": simpy, "heapq": heapq}
    for cell in json.loads(notebook.read_text(encoding="utf-8"))["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "code" and not src.startswith("%%") and any(re.search(p, src, re.M) for p in starts):
            exec(compile(src, "notebook", "exec"), ns)
    return ns


class LiveAnimation:
    W, H = 1120, 720

    def __init__(self, tk, root, model, agents, threshold, seed, speed):
        self.tk, self.root, self.model = tk, root, model
        self.agents, self.threshold, self.seed, self.speed = agents, threshold, seed, speed
        self.paused, self.frames = False, 0
        self.canvas = tk.Canvas(root, width=self.W, height=self.H, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        root.title("P04 Call Center with Callback Option - live SimPy animation")
        root.bind("<space>", lambda e: setattr(self, "paused", not self.paused))
        root.bind("<plus>", lambda e: self.change_speed(1.5))
        root.bind("<KP_Add>", lambda e: self.change_speed(1.5))
        root.bind("<minus>", lambda e: self.change_speed(1 / 1.5))
        root.bind("<KP_Subtract>", lambda e: self.change_speed(1 / 1.5))
        root.bind("<r>", lambda e: self.restart())
        root.bind("<R>", lambda e: self.restart())
        root.bind("<Escape>", lambda e: root.destroy())
        self.restart()

    # ------------------------------------------------------------ simulation
    def restart(self):
        """Create a fresh simulation (Run event) and reset the clock."""
        cfg = {**self.model["BASE"], "n_agents": self.agents, "cb_threshold": self.threshold}
        self.sim = self.model["CallCenter"](cfg, rep=self.seed, keep_log=True)
        self.clock, self.finished = 0.0, False

    def change_speed(self, factor):
        self.speed = float(np.clip(self.speed * factor, 1, 600))

    def advance(self, minutes):
        """Let the SimPy environment process every event up to the new clock time."""
        env = self.sim.env
        target = self.clock + minutes
        while env.peek() <= target:
            env.step()                                 # one SimPy event = the next event of the model
        self.clock = min(target, env.now if env.peek() == float("inf") else target)
        self.finished = env.peek() == float("inf")

    # ------------------------------------------------------------ drawing
    def text(self, x, y, s, size=11, color="#1B2A41", weight="normal", anchor="w"):
        self.canvas.create_text(x, y, text=s, font=("Segoe UI", size, weight), fill=color, anchor=anchor)

    def draw(self):
        c, st, t = self.canvas, self.sim.state, self.clock
        c.delete("all")
        hh, mm = divmod(int(round(8 * 60 + t)), 60)
        status = "doors open" if t <= self.sim.cfg["T"] else "doors closed, serving remaining calls"
        if self.finished:
            status = "finished: all calls served"
        self.text(24, 24, f"t = {t:6.1f} min   ({hh:02d}:{mm:02d}, {status})", 15, weight="bold")
        self.text(self.W - 24, 24, f"speed {self.speed:.0f} min/s   [space] pause  [+/-] speed  [R] restart  [Esc] quit", 9,
                  "#6C7A89", anchor="e")

        # agents: one box per agent
        calls = self.sim.calls
        serving = {r["agent"]: r for r in calls if "start" in r and "end" not in r}
        n = self.agents
        w = min(150, (self.W - 60) / n - 10)
        for a in range(n):
            x = 24 + a * (w + 10)
            rec = serving.get(a)
            c.create_rectangle(x, 55, x + w, 125, fill=BLUE if rec else GREY, outline="#1F3864", width=2)
            if rec:
                left = rec["start"] + rec["service_time"] - t
                label = f"Agent {a + 1}\ncall #{rec['call_id']}\n{max(left, 0):.1f} min left"
            else:
                label = f"Agent {a + 1}\nidle"
            c.create_text(x + w / 2, 90, text=label, fill="white" if rec else "#1B2A41", font=("Segoe UI", 10, "bold"))

        # hold queue: first come, first served
        waiting = sorted((r for r in calls if "join" in r and "start" not in r), key=lambda r: r["join"])
        self.text(24, 165, f"Hold queue (FCFS)   Q = {len(waiting)}", 12, weight="bold")
        for i, r in enumerate(waiting[:180]):
            row, col = divmod(i, 30)
            x, y = 34 + col * 22, 190 + row * 24
            c.create_oval(x - 8, y - 8, x + 8, y + 8, fill=PURPLE if r["type"] == "callback" else BLUE, outline="")
        if len(waiting) > 180:
            self.text(24, 190 + 6 * 24 + 6, f"+ {len(waiting) - 180} more", 11, "#B03030")
        self.text(24, 352, "blue = direct caller    purple = called back, waiting again", 9, "#6C7A89")

        # callback list: callers waiting for the center to call back
        pending = sorted((r for r in calls if r["type"] == "callback" and "join" not in r), key=lambda r: r["cb_request"])
        self.text(760, 165, f"Callback list   P = {len(pending)}", 12, weight="bold")
        for i, r in enumerate(pending[:9]):
            left = max(r["cb_request"] + self.sim.cfg["cb_delay"] - t, 0)
            y = 192 + i * 22
            c.create_oval(768, y - 7, 782, y + 7, fill=PURPLE, outline="")
            self.text(792, y, f"call #{r['call_id']}: callback in {left:4.1f} min", 10)

        # state curves up to now
        self.draw_curves(24, 380, 700, 270, t, st)

        # running statistics
        done = [r for r in calls if "end" in r]
        started = [r for r in calls if "start" in r]
        delays = [r["start"] - r["arrival"] for r in started]
        rows = [("calls arrived", len(calls)), ("calls completed", len(done)),
                ("callbacks chosen", sum(r["type"] == "callback" for r in calls)),
                ("average delay so far", f"{np.mean(delays) if delays else 0:.1f} min"),
                ("served within 5 min", f"{100 * np.mean([d <= 5 for d in delays]) if delays else 0:.1f} %"),
                ("busy agents B", f"{st.B} of {n}")]
        for i, (name, value) in enumerate(rows):
            self.text(760, 395 + i * 24, name, 11, "#6C7A89")
            self.text(self.W - 40, 395 + i * 24, str(value), 12, weight="bold", anchor="e")

        # latest events of the event log
        self.text(760, 560, "latest events", 11, "#6C7A89")
        for i, (tt, event, call, Q, B, P) in enumerate(list(st.log)[-5:]):
            self.text(760, 584 + i * 20, f"{tt:7.2f}  {event}" + (f" (call #{call})" if call is not None else ""), 10)

    def draw_curves(self, x0, y0, w, h, t, st):
        c = self.canvas
        c.create_rectangle(x0, y0, x0 + w, y0 + h, outline="#9AA5B1")
        t_end = max(self.sim.cfg["T"] + 180, t)
        qmax = max(20, max(st.Q_hist[-1], max(st.Q_hist)))
        sx, sy = w / t_end, (h - 20) / (qmax * 1.1)
        # several events can happen at one instant: keep only the last state of each time (no zero-length spikes)
        keep = [i for i in range(len(st.t_hist)) if i + 1 == len(st.t_hist) or st.t_hist[i + 1] > st.t_hist[i]]
        for hist, color, name in ((st.Q_hist, "#E8933A", "Q(t)"), (st.P_hist, PURPLE, "P(t)"), (st.B_hist, BLUE, "B(t)")):
            step = max(1, len(keep) // 600)                          # thin the trace so drawing stays fast
            xs, ys = [], []
            for i in keep[::step]:
                xs.append(x0 + st.t_hist[i] * sx)
                ys.append(y0 + h - hist[i] * sy)
            xs.append(x0 + t * sx)
            ys.append(ys[-1] if ys else y0 + h)
            pts = []
            for i in range(len(xs) - 1):                             # step function: horizontal, then vertical
                pts += [xs[i], ys[i], xs[i + 1], ys[i]]
            if len(pts) >= 4:
                c.create_line(*pts, fill=color, width=2)
        c.create_line(x0 + self.sim.cfg["T"] * sx, y0, x0 + self.sim.cfg["T"] * sx, y0 + h, fill="#9AA5B1", dash=(4, 3))
        self.text(x0 + 8, y0 + 14, "Q(t) hold queue", 9, "#E8933A")
        self.text(x0 + 118, y0 + 14, "P(t) callback list", 9, PURPLE)
        self.text(x0 + 240, y0 + 14, "B(t) busy agents", 9, BLUE)
        self.text(x0 + w - 4, y0 + h + 12, f"{t_end:.0f} min", 9, "#6C7A89", anchor="e")

    # ------------------------------------------------------------ main loop
    def tick(self):
        if not self.paused and not self.finished:
            self.advance(self.speed * 0.05)
        self.draw()
        self.frames += 1
        self.root.after(50, self.tick)


def main():
    ap = argparse.ArgumentParser(description="Live 2D animation of the P04 call-center model")
    ap.add_argument("--agents", type=int, default=5)
    ap.add_argument("--threshold", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0, help="replication number (random streams)")
    ap.add_argument("--speed", type=float, default=15, help="simulated minutes per second")
    ap.add_argument("--notebook", default=None, help="path of the notebook that contains the model")
    ap.add_argument("--autotest", type=int, default=0, help="draw N frames without waiting, print a summary and quit")
    args = ap.parse_args()
    import tkinter as tk
    root = tk.Tk()
    anim = LiveAnimation(tk, root, load_model(args.notebook), args.agents, args.threshold, args.seed, args.speed)
    if args.autotest:
        root.withdraw()
        for _ in range(args.autotest):
            anim.advance(args.speed * 0.05)
            anim.draw()
            root.update_idletasks()
        st = anim.sim.state
        print(f"autotest: {args.autotest} frames, clock {anim.clock:.1f} min, calls {len(anim.sim.calls)}, "
              f"Q = {st.Q}, B = {st.B}, P = {st.P}, finished = {anim.finished}, canvas items = {len(anim.canvas.find_all())}")
        return
    anim.tick()
    root.mainloop()


if __name__ == "__main__":
    main()
