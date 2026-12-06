"""Draw the event graph of SENG 331 project P04 in the notation of the course slides (Week 3-4).

Course notation used here
  * circle = event, state changes in braces below it, e.g. {Q--, S--}
  * arrow = scheduling edge; the DELAY is written near the tail of the arrow (no label = 0)
  * a wavy line through the middle of an edge = conditional edge, with the CONDITION just above it
  * dashed arrow = cancelling edge
  * Q = callers in the queue, S = number of AVAILABLE (idle) agents, so B(t) = c - S(t) busy agents

Writes figures/event_graph.png, figures/event_graph.svg and figures/event_graph.drawio.
Usage (from the repository root):  python tools/draw_event_graph.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)
R = 0.85                                          # node radius (data units)

# name -> (x, y, label, state change below the node)
NODES = {
    "run":   (1.5, 4.0, "Run",               "{N = 0, Q = 0,\nS = c, P = 0}"),
    "close": (1.5, 0.7, "Close\nDoors",      ""),
    "arr":   (5.6, 4.0, "Arrival",           "{N++}"),
    "cbq":   (8.2, 7.6, "Callback\nRequest", "{P++}"),
    "cbr":   (12.4, 7.6, "Callback\nReturn", "{P--}"),
    "join":  (10.6, 4.0, "Join\nQueue",      "{Q++}"),
    "start": (14.7, 4.0, "Start\nService",   "{Q--, S--}"),
    "end":   (18.9, 4.0, "End\nService",     "{S++}"),
}

# from, to, delay label, condition, curvature, dashed, extra offsets
EDGES = [
    dict(a="run", b="arr", delay="$t_A$", delay_off=(0.1, 0.35)),
    dict(a="run", b="close", delay="T", delay_off=(-0.4, -0.25)),
    dict(a="close", b="arr", dashed=True, label="cancel", label_off=(0.95, -0.45)),
    dict(a="arr", b="cbq", cond="Q > K & D = 1", side=-1, pos_off=(1.75, -0.05)),
    dict(a="arr", b="join", cond="Q ≤ K or D = 0", side=1),
    dict(a="cbq", b="cbr", delay="$t_{CB}$", delay_off=(0.15, 0.35)),
    dict(a="cbr", b="join"),
    dict(a="join", b="start", cond="S > 0", side=1),
    dict(a="start", b="end", delay="$t_S$", rad=0.42, delay_off=(0.05, 0.28)),
    dict(a="end", b="start", cond="Q > 0", rad=0.42, side=1),
]


def bezier(p0, p1, rad, n=400):
    """Quadratic Bezier from p0 to p1 with a control point offset by rad * length (0 = straight)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    normal = np.array([-d[1], d[0]])
    ctrl = (p0 + p1) / 2 + rad * normal
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * ctrl + t ** 2 * p1


def visible(path, a, b):
    """Part of the path that lies outside both node circles."""
    da = np.hypot(*(path - np.array(NODES[a][:2])).T)
    db = np.hypot(*(path - np.array(NODES[b][:2])).T)
    keep = (da >= R) & (db >= R)
    return path[keep]


def draw_edge(ax, e):
    path = visible(bezier(NODES[e["a"]][:2], NODES[e["b"]][:2], e.get("rad", 0.0)), e["a"], e["b"])
    style = dict(color="#222222", lw=1.8, zorder=2)
    ax.plot(path[:-4, 0], path[:-4, 1], ls=(0, (5, 4)) if e.get("dashed") else "-", **style)
    tip, back = path[-1], path[-12]                              # arrow head at the target node
    d = (tip - back) / np.hypot(*(tip - back))
    n = np.array([-d[1], d[0]])
    ax.add_patch(Polygon([tip, tip - 0.34 * d + 0.13 * n, tip - 0.34 * d - 0.13 * n], closed=True, color="#222222", zorder=3))
    if e.get("delay"):                                            # delay near the tail
        p = path[int(0.10 * len(path))] + np.array(e.get("delay_off", (0, 0.3)))
        ax.text(*p, e["delay"], fontsize=15, style="italic", ha="center", va="center", zorder=5)
    if e.get("cond"):                                             # wavy line in the middle, condition above it
        i = len(path) // 2
        mid = path[i]
        t = path[i + 5] - path[i - 5]
        t /= np.hypot(*t)
        nn = np.array([-t[1], t[0]])                              # left normal of the edge direction
        s = np.linspace(-0.36, 0.36, 60)
        wave = mid + np.outer(s, nn) + np.outer(0.13 * np.sin(2 * np.pi * s / 0.72), t)
        ax.plot(wave[:, 0], wave[:, 1], color="#222222", lw=2.0, zorder=4)
        side = e.get("side", 1)
        dist = 1.35 if abs(t[1]) > 0.35 else 0.72               # steep edges: text further away from the line
        pos = mid + nn * side * dist + np.array([0, e.get("cond_shift", 0)])
        if side == 1 and abs(t[1]) <= 0.35:                      # horizontal edges: condition above the wavy line
            pos = mid + np.array([0, 0.72])
        if e.get("pos_off"):                                    # explicit position of the condition text
            pos = mid + np.array(e["pos_off"])
        if e.get("rad") and side == 1:                          # curved End -> Start: below the arc
            pos = mid + np.array([0, -0.62])
        ax.text(*pos, e["cond"], fontsize=14, ha="center", va="center", zorder=5,
                bbox=dict(fc="white", ec="none", pad=1.2))
    if e.get("label"):
        p = path[len(path) // 2] + np.array(e.get("label_off", (0, 0.3)))
        ax.text(*p, e["label"], fontsize=13, style="italic", color="#444444", ha="center")


def draw_png_svg():
    fig, ax = plt.subplots(figsize=(20, 9.6))
    ax.set_xlim(-0.6, 20.6)
    ax.set_ylim(-4.5, 9.4)
    ax.set_aspect("equal")
    ax.axis("off")
    for e in EDGES:
        draw_edge(ax, e)
    # self-loop Arrival -> Arrival with delay t_A (as in the course slides)
    x, y = NODES["arr"][:2]
    a0, a1 = np.deg2rad(95), np.deg2rad(150)                     # start and end points of the loop on the circle
    c = np.array([x, y])
    P0, P3 = c + R * np.array([np.cos(a0), np.sin(a0)]), c + R * np.array([np.cos(a1), np.sin(a1)])
    P1, P2 = P0 + 2.6 * np.array([np.cos(a0), np.sin(a0)]) + np.array([-0.2, 0]), P3 + 2.6 * np.array([np.cos(a1), np.sin(a1)])
    u = np.linspace(0, 1, 200)[:, None]
    loop = (1 - u) ** 3 * P0 + 3 * (1 - u) ** 2 * u * P1 + 3 * (1 - u) * u ** 2 * P2 + u ** 3 * P3
    ax.plot(loop[:, 0], loop[:, 1], color="#222222", lw=1.8, zorder=1)
    d = loop[-1] - loop[-12]; d /= np.hypot(*d); nrm = np.array([-d[1], d[0]])
    tip = loop[-1]
    ax.add_patch(Polygon([tip, tip - 0.34 * d + 0.13 * nrm, tip - 0.34 * d - 0.13 * nrm], closed=True, color="#222222", zorder=3))
    ax.text(x - 1.75, y + R + 1.85, "$t_A$", fontsize=15, style="italic", ha="center")
    for key, (x, y, label, change) in NODES.items():
        ax.add_patch(Circle((x, y), R, fc="#4472C4", ec="#1F3864", lw=1.5, zorder=4))
        ax.text(x, y, label, ha="center", va="center", fontsize=13.5, color="white", zorder=5)
        if change and key == "run":                              # Run: state above the node (T arrow goes down)
            ax.text(x, y + R + 0.25, change, ha="center", va="bottom", fontsize=14, zorder=5)
        elif change:
            ax.text(x, y - R - 0.2, change, ha="center", va="top", fontsize=14.5, zorder=5)
    ax.text(-0.5, 8.9, "Event graph — P04 Call Center with Callback Option", fontsize=19, weight="bold")
    legend = (
        "Notation (course slides, Week 3–4):  circle = event   {…} = state change   delay near the tail of an edge (no label = 0)\n"
        "wavy line through an edge = conditional edge with its condition above it      dashed arrow = cancelling edge\n"
        "State:  N = calls arrived   Q = callers in the hold queue   S = available (idle) agents   P = pending callbacks   B(t) = c − S(t) = busy agents\n"
        "Parameters:  c = 5 agents   K = 3 (callback offered when queue > K)   D ~ Bernoulli(0.30) drawn at each Arrival   T = 480 min (shift length)\n"
        "Delays:  $t_A$ ~ Exponential(mean 1.2 min)   $t_S$ ~ Uniform(5, 10) min   $t_{CB}$ = 10 min\n"
        "The first Arrival occurs after an interarrival time $t_A$ (Run → Arrival), as in the course slides (Week 2).\n"
        "A callback caller does not enter the queue until called back, so Join Queue is a separate event.")
    ax.add_patch(FancyBboxPatch((-0.4, -4.3), 20.6, 3.75, boxstyle="round,pad=0.1", fc="#F7F9FC", ec="#9AA5B1", lw=1))
    ax.text(-0.15, -0.75, legend, va="top", fontsize=10.6, linespacing=1.5)
    fig.savefig(OUT / "event_graph.png", dpi=140, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT / "event_graph.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def write_drawio():
    """The same graph as an editable diagrams.net (draw.io) file."""
    s, oy = 62, 9.9                                # pixels per unit; y axis is flipped in draw.io
    ids, cells = {}, []
    for i, (key, (x, y, label, change)) in enumerate(NODES.items(), start=2):
        ids[key] = f"n{i}"
        body = "<font color='#ffffff'><b>" + label.replace("\n", "<br>") + "</b></font>"
        cells.append(f'<mxCell id="n{i}" value="{escape(body)}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#4472C4;'
                     f'strokeColor=#1F3864;" vertex="1" parent="1"><mxGeometry x="{(x - R) * s:.0f}" '
                     f'y="{(oy - y - R) * s:.0f}" width="{2 * R * s:.0f}" height="{2 * R * s:.0f}" as="geometry"/></mxCell>')
        if change:
            cells.append(f'<mxCell id="t{i}" value="{escape(change.replace(chr(10), " "))}" style="text;html=1;align=center;" vertex="1" '
                         f'parent="1"><mxGeometry x="{(x - 1.6) * s:.0f}" y="{(oy - y + R) * s + 6:.0f}" width="{3.2 * s:.0f}" height="30" as="geometry"/></mxCell>')
    all_edges = EDGES + [dict(a="arr", b="arr", delay="t_A")]
    for j, e in enumerate(all_edges, start=100):
        text = " ".join(t.replace("$", "") for t in (e.get("delay", ""), ("~ (" + e["cond"] + ")") if e.get("cond") else "", e.get("label", "")) if t)
        style = "endArrow=block;html=1;" + ("dashed=1;" if e.get("dashed") else "") + ("curved=1;" if e.get("rad") else "")
        cells.append(f'<mxCell id="e{j}" value="{escape(text)}" style="{style}" edge="1" parent="1" source="{ids[e["a"]]}" '
                     f'target="{ids[e["b"]]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    xml = ('<mxfile host="app.diagrams.net"><diagram name="P04 event graph"><mxGraphModel><root><mxCell id="0"/>'
           '<mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    (OUT / "event_graph.drawio").write_text(xml, encoding="utf-8")


if __name__ == "__main__":
    draw_png_svg()
    write_drawio()
    print("written:", *(p.name for p in sorted(OUT.glob("event_graph.*"))))
