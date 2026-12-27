#!/usr/bin/env python3
"""Figures of the certified error function. Needs matplotlib.

  python3 figures/generate_figures.py

All values come from checks/claims.json and checks/claims_R17.json as exact Fractions and are
checked against the envelope of the five rows before plotting. Floats are used only for drawing.
"""
import json
from fractions import Fraction as F
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "erdos312"
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
CHK = HERE.parent / "checks"
SURF, INK, MUTED, GRID, BLUE = "#ffffff", "#191919", "#666666", "#e3e3e3", "#257de0"

c16 = json.loads((CHK / "claims.json").read_text())
c17 = json.loads((CHK / "claims_R17.json").read_text())
rows = [(F(p["gap"]), F(p["Sigma"]), p["B"]) for p in c16["frontier"]]


def env(K):
    return max(min(g, g + s - K) for g, s, _ in rows)


def piece_val(p, K):
    return F(p["c"]) - (K if p["kind"] == "line" else 0)


# Breakpoints, exact values, consistency checks.
breaks = [F(1)] + [F(p["hi"]) for p in c16["pieces"]]
for p in c16["pieces"]:
    for k in (F(p["lo"]), F(p["hi"]), (F(p["lo"]) + F(p["hi"])) / 2):
        assert piece_val(p, k) == env(k), (p, k)
K16, K17 = F(c16["Kmax"]), F(c17["Kmax"])
assert env(K16) == F(1, 17) and env(K17) == F(1, 18)
assert [F(p["hi"]) for p in c17["pieces"]][:-1] == breaks[1:-1]


def style(ax):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_error():
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    fig.patch.set_facecolor(SURF)
    style(ax)
    xs = [F(1) + (K17 - 1) * F(i, 2000) for i in range(2001)]
    # context: each row's contribution
    for g, s, B in rows:
        ax.plot([float(x) for x in xs], [float(min(g, g + s - x)) for x in xs],
                color="#c9c9c9", linewidth=1, zorder=1)
    # certified function (R=16) and extension (R=17)
    pts16 = [x for x in xs if x <= K16] + [K16]
    ax.plot([float(x) for x in pts16], [float(env(x)) for x in pts16], color=BLUE, linewidth=2.2,
            zorder=3, label="ε(K), certified with R = 16 (1 < K ≤ 1007/510)")
    pts17 = [K16] + [x for x in xs if x > K16]
    ax.plot([float(x) for x in pts17], [float(env(x)) for x in pts17], color=BLUE, linewidth=2.2,
            linestyle=(0, (3, 2)), zorder=3, label="extension, R = 17 (to 89/45)")
    for k in breaks[1:]:
        ax.plot(float(k), float(env(k)), "o", color=BLUE, markersize=4.5,
                markeredgecolor=SURF, markeredgewidth=1.2, zorder=4)
    for level, txt in ((F(1, 17), "1/17"), (F(1, 18), "1/18")):
        ax.axhline(float(level), color=MUTED, linewidth=0.8, linestyle=":", zorder=2)
        ax.text(1.003, float(level) + 0.0012, txt, color=MUTED, fontsize=8.5)
    # plateau labels
    for p in c16["pieces"]:
        if p["kind"] == "const":
            mid = (F(p["lo"]) + F(p["hi"])) / 2
            ax.text(float(mid), float(F(p["c"])) + 0.004, p["c"], color=INK, fontsize=10,
                    ha="center")
    for k in breaks[1:-1]:
        ax.annotate(str(k), (float(k), float(env(k))), xytext=(4, -13), textcoords="offset points",
                    color=MUTED, fontsize=7.5)
    # zoom on the last descending piece, 59/30 < K <= 89/45
    ins = ax.inset_axes([0.68, 0.35, 0.29, 0.33])
    style(ins)
    zx = [F(59, 30) - F(1, 200) + (K17 - F(59, 30) + F(1, 100)) * F(i, 400) for i in range(401)]
    z16 = [x for x in zx if x <= K16] + [K16]
    z17 = [K16] + [x for x in zx if K16 < x <= K17]
    ins.plot([float(x) for x in z16], [float(env(x)) for x in z16], color=BLUE, linewidth=2.2)
    ins.plot([float(x) for x in z17], [float(env(x)) for x in z17], color=BLUE, linewidth=2.2,
             linestyle=(0, (3, 2)))
    for k, txt, off in ((F(59, 30), "59/30, 1/15", (5, 3)), (K16, "1007/510, 1/17", (5, 3)),
                        (K17, "89/45, 1/18", (-4, -13))):
        ins.plot(float(k), float(env(k)), "o", color=BLUE, markersize=4.5, markeredgecolor=SURF,
                 markeredgewidth=1.2)
        ins.annotate(txt, (float(k), float(env(k))), xytext=off, textcoords="offset points",
                     fontsize=7.5, color=INK, ha="left" if off[0] > 0 else "right")
    for level in (F(1, 17), F(1, 18)):
        ins.axhline(float(level), color=MUTED, linewidth=0.8, linestyle=":")
    ins.set_xlim(float(F(59, 30)) - 0.005, float(K17) + 0.004)
    ins.set_ylim(0.053, 0.069)
    ins.tick_params(labelsize=7)
    ins.set_xticks([1.965, 1.970, 1.975])
    ins.set_yticks([0.055, 0.060, 0.065])
    ins.set_title("zoom: last piece 61/30 − K", fontsize=8, color=MUTED, loc="left")
    ax.set_xlim(1, float(K17) + 0.01)
    ax.set_ylim(0.04, 0.18)
    ax.set_xlabel("K  (total reciprocal sum exceeds K)", color=INK, fontsize=10)
    ax.set_ylabel("best possible error ε(K)", color=INK, fontsize=10)
    ax.set_title("Erdős #312: exact error ε(K) for 1 < K ≤ 1007/510 (grey: the five rows)",
                 color=INK, fontsize=11, loc="left")
    leg = ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    for t in leg.get_texts():
        t.set_color(INK)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(HERE / f"error_function.{ext}", facecolor=SURF, metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)


def fig_rows():
    fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=150)
    fig.patch.set_facecolor(SURF)
    style(ax)
    for g, s, B in rows:
        ax.plot(float(s), float(g), "o", color=BLUE, markersize=8, markeredgecolor=SURF,
                markeredgewidth=2, zorder=3)
        label = "{" + ",".join(map(str, B)) + "}" + f"\nΣ = {s}, g = {g}"
        off = (8, 6) if B != [2, 3, 3, 4, 11, 11] else (8, -26)
        ax.annotate(label, (float(s), float(g)), xytext=off, textcoords="offset points",
                    fontsize=8, color=INK)
    # the line g + Sigma = 5/3 through rows three and four
    xs = [1.5, 1.66]
    ax.plot(xs, [5 / 3 - x for x in xs], color=MUTED, linewidth=0.9, linestyle=":")
    ax.text(1.505, 5 / 3 - 1.505 + 0.006, "g + Σ = 5/3", color=MUTED, fontsize=8)
    ax.set_xlim(1.1, 2.12)
    ax.set_ylim(0.05, 0.185)
    ax.set_xlabel("Σ(B)", color=INK, fontsize=10)
    ax.set_ylabel("gap g(B) = 1 − f(B)", color=INK, fontsize=10)
    ax.set_title("The five undominated multisets with Σ(B) > 1 (R = 16 and R = 17)", color=INK,
                 fontsize=11, loc="left")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(HERE / f"frontier.{ext}", facecolor=SURF, metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)


if __name__ == "__main__":
    fig_error()
    fig_rows()
    print("figures written: error_function.{png,svg}, frontier.{png,svg}; values checked against envelope")
