"""Builds the data charts for the report from the captured lab evidence.

Inputs : evidence/logs/task4_{A,B,C}_02_alert_summary.txt   (per-rule alert counts)
         evidence/logs/task3_08_event_sequences.txt         (per-event order of tuning trials)
Outputs: report/figures/chart_alerts_per_attack.pdf
         report/figures/chart_tuning.pdf
Run from the repository root:  python3 report/scripts/make_charts.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / "evidence" / "logs"
OUT = ROOT / "report" / "figures"

# Palette: identical hex values to the \definecolor block in main.tex
C_AGENT = "#4A7FA7"    # monitored hosts / atomic (single-event) alerts
C_MANAGER = "#1F3A5F"  # SIEM processing, thresholds
C_ATTACK = "#8C4A5A"   # attacker / malicious activity
C_ALERT = "#D9622B"    # the thing to notice: correlation alerts, key result
C_OK = "#4F8A6E"       # benign / fix / config change
C_NEUTRAL = "#5B6472"  # axes, labels

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": C_NEUTRAL,
    "axes.labelcolor": "#222222", "xtick.color": C_NEUTRAL, "ytick.color": C_NEUTRAL,
    "axes.spines.top": False, "axes.spines.right": False,
})

CORRELATION = {"5763", "40112", "31152", "31162", "100100", "100101"}  # rules with frequency/correlation


def read_summary(name):
    rows = []
    for line in (LOGS / name).read_text().splitlines()[1:]:
        m = re.match(r"\s*(\d+)\s+\S+\s+\S+\s+(\d+)\s+(\d+)\s+\S+\s+\S+\s+(.*)$", line)
        if m:
            rows.append((int(m.group(1)), m.group(2), int(m.group(3)), m.group(4).strip()))
    return rows


def short(desc, n=50):
    import textwrap
    desc = desc.replace(' (more than "frequency" events within "timeframe" seconds).', ".")
    return "\n".join(textwrap.wrap(desc, n))


def chart_alerts():
    panels = [("Attack A — SSH brute force (web-server)", "task4_A_02_alert_summary.txt"),
              ("Attack B — SQL injection (web-server)", "task4_B_02_alert_summary.txt"),
              ("Attack C — ransomware (client-workstation)", "task4_C_02_alert_summary.txt")]
    data = [(t, sorted(read_summary(f), key=lambda r: r[0])) for t, f in panels]
    heights = [sum(1 + short(r[3]).count("\n") * 0.6 for r in d) for _, d in data]
    fig, axes = plt.subplots(3, 1, figsize=(6.4, 8.4), gridspec_kw={"height_ratios": heights})
    for ax, (title, rows) in zip(axes, data):
        labels = [f"{r[1]} (lvl {r[2]})\n{short(r[3])}" for r in rows]
        counts = [r[0] for r in rows]
        corr = [r[1] in CORRELATION for r in rows]
        colors = [C_ALERT if c else C_AGENT for c in corr]
        hatches = ["//" if c else "" for c in corr]
        bars = ax.barh(range(len(rows)), counts, color=colors, edgecolor="white", height=0.7)
        for b, h in zip(bars, hatches):
            b.set_hatch(h)
        ax.set_yticks(range(len(rows)), labels, fontsize=8.2, linespacing=1.05)
        for i, v in enumerate(counts):
            ax.text(v + 0.3, i, str(v), va="center", fontsize=8.6, color="#222222")
        ax.set_title(title, loc="left", fontsize=10, color=C_MANAGER, fontweight="bold")
        ax.set_xlim(0, max(counts) * 1.12 + 1)
        ax.tick_params(axis="y", length=0)
        ax.xaxis.get_major_locator().set_params(integer=True)
    axes[-1].set_xlabel("Number of alerts raised (count)")
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(facecolor=C_AGENT, label="single-event rule"),
                        Patch(facecolor=C_ALERT, hatch="//", edgecolor="white",
                              label="correlation rule (many events → one alert)")],
               loc="lower center", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "chart_alerts_per_attack.pdf", dpi=200, bbox_inches="tight")
    plt.close(fig)


def chart_tuning():
    seqs = {}
    for block in (LOGS / "task3_08_event_sequences.txt").read_text().split("\n\n"):
        lines = block.strip().splitlines()
        if len(lines) == 2 and not lines[0].startswith("#"):
            seqs[lines[0].split(" |")[0]] = lines[1].split()

    def n_adds(seq):  # every 'file added' event, whether it ended as 554 or as a correlation alert
        return sum(tok.rstrip("L") in ("554", "100100", "100101") for tok in seq)

    benign = n_adds(seqs["T4 benign 12-file copy"])
    deton = n_adds(seqs["T6 detonation (Attack C final run)"])
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    ax.bar([0], [benign], width=0.5, color=C_OK, hatch="..", edgecolor="white")
    ax.bar([1], [deton], width=0.5, color=C_ATTACK, edgecolor="white")
    ax.text(0, benign - 1.6, f"{benign}", ha="center", fontsize=10, color="white", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.15", fc=C_OK, ec="none"))
    ax.text(1, deton - 1.6, f"{deton}", ha="center", fontsize=10, color="white", fontweight="bold")
    ax.set_xticks([0, 1], ["benign copy\n(12 files)", "ransomware\n(Attack C)"], fontsize=9)
    lines = [(10, C_NEUTRAL, (0, (2, 2)), "original 100100: frequency=10, timeframe=60 s  → benign copy fires it (false positive)"),
             (13, C_MANAGER, "-", "tuned 100100: frequency=13, timeframe=10 s"),
             (15, C_MANAGER, "-.", "tuned 100101: frequency=15, timeframe=10 s")]
    for y, c, ls, lab in lines:
        ax.axhline(y, color=c, lw=1.2, ls=ls, xmin=0.02, xmax=0.98)
        ax.text(1.45, y + (0.15 if y != 10 else -0.35), lab.replace("  → ", "\n→ "), va="bottom" if y != 10 else "top", fontsize=8.2, color=c)
    ax.annotate("both 100100 (lvl 12) and 100101 (lvl 14) fire", (1.27, deton), xytext=(1.45, deton + 1.6),
                fontsize=8.8, color=C_ALERT, fontweight="bold", arrowprops=dict(arrowstyle="->", color=C_ALERT))
    ax.set_xlim(-0.45, 3.9)
    ax.set_ylim(0, deton + 4)
    ax.set_ylabel("File-added events in\none burst (count)")
    ax.spines["bottom"].set_visible(True)
    fig.tight_layout()
    fig.savefig(OUT / "chart_tuning.pdf", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    chart_alerts()
    chart_tuning()
    print("charts written to", OUT)
