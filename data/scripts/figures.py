"""Draw the figures whose content comes from the archived data.

    Figure 2                radar comparison of backbones and configurations
    Figure 3                reactants shared across the twenty targets
    Extended Data Fig. 3    the same Figure 2 values as grouped bars
    Extended Data Fig. 4    expert and AI judge scores per target
    Extended Data Figs. 6-7 the twenty GPT-6 target profiles

Values come from the other scripts in this directory, so a figure can only be
drawn from numbers that have been checked against the manuscript. Figures 1, 4
and 5 are drawn by hand and are not reproduced here.

The manuscript used Helvetica. Where it is unavailable the figures fall back to
Arial and then DejaVu Sans, which shifts the typography slightly.

    python data/scripts/figures.py [--figure {all,2,3,ed3,ed4,ed6}] [--output-dir DIR]
"""
from __future__ import annotations

import argparse
import os
import re
import xml.etree.ElementTree as ET

os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.sep, "tmp", "urey_mpl"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MplPath
from matplotlib.transforms import Affine2D

import common as c
import expert_comparison
import figure2_metrics
import shared_reactants
import target_profiles

WIDTH = c.FIGURE_WIDTH
MODEL_DATES = {"GPT-4.1": "April 2025", "GPT-5.4": "March 2026", "GPT-6": "Sep 2026"}
CENTERS = [.17, .5, .83]
NETWORKS_PER_TARGET = shared_reactants.NETWORKS_PER_TARGET
SOURCE_COUNT = shared_reactants.SOURCE_COUNT
TARGET_COLORS = ["#f2f4f5", "#365473"]
POOLED_COLORS = ["#fbf1e7", "#a64b16"]
REPORT_STYLE = [("deep_research_claudeopus5.5", "Claude.ai report", "#d65c5c", "-"),
                ("deep_research_gpt6", "ChatGPT report", "#4aa564", "--")]
AI_COLOR, HUMAN_COLOR = "#4c78a8", "#d99848"
RADAR_PAGE = (WIDTH, 640)


# --------------------------------------------------------------- Figure 2

def progression_axis(fig, height, titles):
    """The arrow and brain beneath the three radars."""
    transform = Affine2D().scale(1 / WIDTH, 1 / height) + fig.transFigure
    y, start, end = 38, .11 * WIDTH, .89 * WIDTH
    low, high = np.array(to_rgb("#78889f")), np.array(to_rgb("#4b858b"))
    stops = np.linspace(0, 1, 100)
    xs = start + stops * (end - start - 4.5)
    fig.add_artist(LineCollection([[(a, y), (b, y)] for a, b in zip(xs[:-1], xs[1:])],
                                  colors=[(1 - t) * low + t * high for t in stops[:-1]],
                                  linewidths=1.65, transform=transform, capstyle="butt"))
    fig.add_artist(Polygon([(end, y), (end - 6, y + 3.2), (end - 6, y - 3.2)], closed=True,
                           facecolor=high, edgecolor="none", transform=transform))
    for x, title in zip(CENTERS, titles):
        t = (x * WIDTH - start) / (end - start)
        fig.add_artist(Circle((x * WIDTH, y), 2.5, facecolor="white",
                              edgecolor=(1 - t) * low + t * high, linewidth=1.1,
                              zorder=3, transform=transform))
        fig.text(x, (y - 6) / height, MODEL_DATES[title], ha="center", va="top",
                 fontsize=7.3, color="#435268")
    label_y = 11
    label = fig.text(.5, label_y / height, "Increasing model intelligence", fontsize=8,
                     ha="left", va="center", color="#435268")
    fig.canvas.draw()
    label_width = label.get_window_extent().width / fig.bbox.width * WIDTH
    icon, gap = 18, 5
    group_left = (WIDTH - label_width - icon - gap) / 2
    brain_x = group_left + icon / 2
    label.set_x((group_left + icon + gap) / WIDTH)
    fig.add_artist(Circle((brain_x, label_y), icon / 2, facecolor="#edf4f4",
                          edgecolor="none", transform=transform))
    brain = Affine2D().scale(.58).translate(brain_x, label_y) + transform

    def curve(vertices, codes):
        fig.add_artist(PathPatch(MplPath(vertices, codes), facecolor="none", edgecolor=high,
                                 linewidth=.85, capstyle="round", joinstyle="round",
                                 transform=brain))

    move, cubic, line = MplPath.MOVETO, MplPath.CURVE4, MplPath.LINETO
    left = [(0, -6), (0, -9), (-3.5, -10), (-5, -7.8), (-8, -9), (-11, -6), (-9, -3.5),
            (-12, -1), (-11, 3), (-8.8, 4.5), (-9, 7.8), (-6.4, 9.5), (-4.5, 8),
            (-2.5, 11), (0, 9), (0, 6), (0, -6)]
    outline = [move] + [cubic] * 15 + [line]
    curve(left, outline)
    curve([(-x, y) for x, y in left[:-1]], outline[:-1])  # the seam is drawn once
    for side in (-1, 1):
        for fold in [[(-8.8, 4.5), (-7, 3.8), (-5.5, 4.7), (-5.5, 6.3)],
                     [(-9, -3.5), (-6, -4), (-4.6, -2), (-5.1, -.3)],
                     [(-5, -7.8), (-3.2, -6.7), (-3, -4.7), (-3.4, -3.7)]]:
            curve([(side * x, y) for x, y in fold], [move, cubic, cubic, cubic])


def figure2(averages, output):
    height, radius, center_y = 207, 44, 105
    angles = (np.pi / 2 - np.arange(6) * 2 * np.pi / 6) % (2 * np.pi)
    closed = np.r_[angles, angles[0]]
    index = {(a["model"], a["configuration"], a["axis_order"]): a["plotted_value"]
             for a in averages}
    with plt.rc_context(c.matplotlib_style()):
        fig = plt.figure(figsize=(WIDTH / 72, height / 72), facecolor="white")
        fig.legend(handles=[Line2D([], [], color=color, lw=1.5, label=label)
                            for _, label, color in c.CONTEXT_STYLE],
                   loc="center", bbox_to_anchor=(.5, 195 / height), ncol=3, frameon=False,
                   fontsize=8, handlelength=2, columnspacing=1.7)
        for x, model in zip(CENTERS, c.MODELS):
            ax = fig.add_axes([x - radius / WIDTH, (center_y - radius) / height,
                               2 * radius / WIDTH, 2 * radius / height], projection="polar")
            style_radar(ax, 6)
            for config, _, color in c.CONTEXT_STYLE:
                values = np.array([index[model, config, axis] for axis in range(1, 7)])
                ax.fill(closed, np.r_[values, values[0]], color=color, alpha=.06, lw=0)
                ax.plot(closed, np.r_[values, values[0]], color=color, lw=1)
            label_axes(ax, angles, c.RADAR_LABELS, size=6.8)
            fig.text(x, 177 / height, c.MODELS[model], fontsize=10, ha="center", va="center")
        progression_axis(fig, height, list(c.MODELS.values()))
        return c.save_figure(fig, "Figure2", output)


def style_radar(ax, axes, tick_size=6):
    angles = (np.pi / 2 - np.arange(axes) * 2 * np.pi / axes) % (2 * np.pi)
    ax.set_ylim(0, 5)
    ax.set_xticks(angles)
    ax.set_xticklabels([])
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(list("12345"), fontsize=tick_size, color="#494949")
    ax.set_rlabel_position(46)
    ax.tick_params(axis="y", pad=0)
    ax.grid(color="#c5c7c8", linewidth=.5)
    ax.spines["polar"].set_color("#b0b3b5")
    ax.spines["polar"].set_linewidth(.65)
    return angles


def label_axes(ax, angles, labels, size=7):
    for angle, label in zip(angles, labels):
        align = ("left" if np.cos(angle) > .4 else
                 "right" if np.cos(angle) < -.4 else "center")
        vertical = ("bottom" if np.sin(angle) > .8 else
                    "top" if np.sin(angle) < -.8 else "center")
        ax.text(angle, 5.32 if align == "center" else 5.62, label, ha=align, va=vertical,
                fontsize=size, color="#27292a", clip_on=False, linespacing=1.13)


# --------------------------------------------------------------- Figure 3

def contrast_color(color):
    """Black or white, whichever has the higher WCAG contrast with the cell."""
    channels = np.asarray(color[:3])
    linear = np.where(channels <= .04045, channels / 12.92,
                      ((channels + .055) / 1.055) ** 2.4)
    return "black" if linear @ [0.2126, 0.7152, 0.0722] > .179 else "white"


# The manuscript labels two rows with systematic names. The underlying
# structures, counts and row order are unchanged.
PLOT_LABELS = {"N#CCCC(N)C#N": "2-Aminopentanedinitrile",
               "N#CC=CC#N": "But-2-enedinitrile",
               "CC(=O)CCC(=O)O": "α-Ketoglutaric acid"}


def figure3(reactants, output):
    shown = [row for row in reactants if row["shown_in_figure3"]]
    counts = np.array([[row[f"{target}_count"] for target in c.TARGETS_20]
                       + [row["network_count"]] for row in shown], dtype=int)
    row_height, matrix_top = 12, 52
    height = matrix_top + len(shown) * row_height + 25
    label_left, matrix_left, matrix_right, gap = 3, 122, WIDTH - 4, 3.8
    matrix_width = matrix_right - matrix_left
    pitch = (matrix_width - gap) / counts.shape[1]
    x_centers = (np.arange(counts.shape[1]) + .5) * pitch
    x_centers[-1] += gap
    target_map = LinearSegmentedColormap.from_list("target", TARGET_COLORS)
    pooled_map = LinearSegmentedColormap.from_list("pooled", POOLED_COLORS)
    target_norm, pooled_norm = Normalize(0, NETWORKS_PER_TARGET), Normalize(0, SOURCE_COUNT)

    def text(x, y, value, **options):
        return fig.text(x / WIDTH, 1 - y / height, value, color="#20262b", va="center",
                        **options)

    with plt.rc_context(c.matplotlib_style()):
        fig = plt.figure(figsize=(WIDTH / 72, height / 72), facecolor="white")
        ax = fig.add_axes([matrix_left / WIDTH, 1 - (matrix_top + len(shown) * row_height)
                           / height, matrix_width / WIDTH, len(shown) * row_height / height])
        ax.set_xlim(0, matrix_width)
        ax.set_ylim(len(shown), 0)
        ax.set_axis_off()
        for row, record in enumerate(shown):
            text(label_left, matrix_top + (row + .5) * row_height,
                 PLOT_LABELS.get(record["canonical_smiles"], record["display_name"]),
                 fontsize=7.15)
            for column, center in enumerate(x_centers):
                pooled = column == len(c.TARGETS_20)
                color = (pooled_map(pooled_norm(counts[row, column])) if pooled
                         else target_map(target_norm(counts[row, column])))
                ax.add_patch(Rectangle((center - pitch / 2, row), pitch, 1, facecolor=color,
                                       edgecolor="white", linewidth=.42))
                ax.text(center, row + .5, str(counts[row, column]), ha="center",
                        va="center", fontsize=7.3, color=contrast_color(color))
        text(label_left, matrix_top - 6, "Reactant", fontsize=7.15)
        text(matrix_left + pitch * len(c.TARGETS_20) / 2, 5,
             f"Amino acid target ({NETWORKS_PER_TARGET} networks each)",
             fontsize=7.15, ha="center")
        for column, target in enumerate(c.TARGETS_20):
            text(matrix_left + x_centers[column] - 1.1, matrix_top - 3.1,
                 c.display_target(target), fontsize=7.1, rotation=55, ha="left",
                 rotation_mode="anchor")
        text(matrix_left + x_centers[-1], matrix_top - 6, f"All {SOURCE_COUNT}",
             fontsize=6.65, ha="center")
        bar_top = matrix_top + len(shown) * row_height + 10
        for left, label, cmap, norm, ticks in [
            (label_left, f"Occurrence across\n{NETWORKS_PER_TARGET} networks per target",
             target_map, target_norm, [0, 1, 2]),
            (WIDTH - 155, f"Occurrence across\nall {SOURCE_COUNT} networks",
             pooled_map, pooled_norm, [0, SOURCE_COUNT // 2, SOURCE_COUNT])]:
            text(left, bar_top + 1.8, label, fontsize=7)
            cax = fig.add_axes([(left + 72) / WIDTH, 1 - (bar_top + 3.6) / height,
                                61 / WIDTH, 3.6 / height])
            bar = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax,
                               orientation="horizontal", ticks=ticks)
            bar.ax.tick_params(labelsize=6.4, length=1.7, width=.45, pad=1.4)
            bar.outline.set_linewidth(.4)
            bar.solids.set_edgecolor("face")
        return c.save_figure(fig, "Figure3", output)


# ------------------------------------------------------ Extended Data Fig. 3

GROUPS = {"Novelty": ["novelty", "step_novelty"],
          "Validity": ["validity", "conditions", "recall", "atom_charge_balance"]}
BAR_LABELS = {"novelty": "ChemOrigins novelty (×5)", "step_novelty": "Reaction novelty",
              "validity": "Reaction validity",
              "conditions": "Early-Earth condition\nrealism",
              "recall": "ChemOrigins recall (×5)",
              "atom_charge_balance": "Atom and charge\nbalance (×5)"}


def extended_figure3(averages, output):
    index = {(a["model"], a["configuration"], a["metric_key"]): a["plotted_value"]
             for a in averages}
    style = {**c.matplotlib_style(), "font.size": 9, "axes.spines.left": False,
             "axes.spines.bottom": False}
    with plt.rc_context(style):
        fig, axes = plt.subplots(2, 3, figsize=(10.6, 6.8), sharex=True,
                                 gridspec_kw={"height_ratios": [2, 4]})
        fig.subplots_adjust(left=.235, right=.985, top=.80, bottom=.135, hspace=.45,
                            wspace=.16)
        fig.legend(handles=[Patch(color=color, label=label)
                            for _, label, color in c.CONTEXT_STYLE],
                   loc="upper center", bbox_to_anchor=(.58, .995), ncol=3, frameon=False,
                   fontsize=10, handlelength=1.5, columnspacing=2)
        for column, model in enumerate(c.MODELS):
            axes[0, column].set_title(c.MODELS[model], fontsize=13, pad=37)
            for row, (group, metrics) in enumerate(GROUPS.items()):
                ax = axes[row, column]
                y = np.arange(len(metrics))
                for position, (config, _, color) in enumerate(c.CONTEXT_STYLE):
                    values = [index[model, config, metric] for metric in metrics]
                    bars = ax.barh(y + (position - 1) * .23, values, height=.20,
                                   color=color, zorder=3)
                    ax.bar_label(bars, labels=[f"{value:.2f}" for value in values],
                                 padding=3, fontsize=7.5, color="#34383b")
                ax.set_yticks(y, [BAR_LABELS[m] for m in metrics] if column == 0 else [])
                ax.set_ylim(len(metrics) - .53, -.53)
                ax.set_xlim(0, 5.55)
                ax.set_xticks(range(6))
                ax.grid(axis="x", linewidth=.6, color="#e2e5e8", zorder=0)
                ax.tick_params(axis="y", length=0, pad=12, labelsize=9)
                ax.tick_params(axis="x", length=0, labelsize=8, colors="#555c62",
                               labelbottom=True)
                if row == 1:
                    ax.set_xlabel("Score (0–5)", labelpad=7)
        for row, group in enumerate(GROUPS):
            position = axes[row, 0].get_position()
            fig.text(.035, position.y1 + .02, f'{"ab"[row]}   {group}', fontsize=12,
                     fontweight="bold", va="bottom", color="#252b30")
        fig.text(.035, .045, "Means across eight amino acid targets; report sources "
                 "averaged within each target.", fontsize=8, color="#555c62")
        fig.text(.035, .021, "ChemOrigins scores and atom/charge balance are scaled ×5; "
                 "individual metrics are shown separately.", fontsize=8, color="#555c62")
        return c.save_figure(fig, "ExtendedDataFig3_grouped_scores", output)


# ------------------------------------------------- molecular structure icons

_SVG_TOKENS = re.compile(r"[MLQCZmlqcz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def svg_path(data):
    """Parse the absolute M/L/Q/C/Z subset RDKit's SVG drawer emits."""
    tokens = _SVG_TOKENS.findall(data)
    vertices, codes = [], []
    index, command, last, substart = 0, None, (0., 0.), (0., 0.)
    arity = {"M": 2, "L": 2, "Q": 4, "C": 6}
    while index < len(tokens):
        if tokens[index].isalpha():
            command = tokens[index]
            index += 1
            if command.upper() == "Z":
                vertices.append(substart)
                codes.append(MplPath.CLOSEPOLY)
                last = substart
                continue
        if command is None or command.upper() not in arity:
            raise ValueError(f"Unsupported RDKit SVG path: {data}")
        key, size = command.upper(), arity[command.upper()]
        values = list(map(float, tokens[index:index + size]))
        if len(values) != size:
            raise ValueError(f"Incomplete SVG path: {data}")
        index += size
        points = list(zip(values[::2], values[1::2]))
        if command.islower():
            points = [(x + last[0], y + last[1]) for x, y in points]
        vertices.extend(points)
        codes.extend([{"M": MplPath.MOVETO, "L": MplPath.LINETO, "Q": MplPath.CURVE3,
                       "C": MplPath.CURVE4}[key]] * len(points))
        last = points[-1]
        if key == "M":
            substart = last
            command = "l" if command.islower() else "L"
    return vertices, codes


def structures():
    import json

    return json.loads((c.ROOT / "data/scripts/target_structures.json").read_text())["targets"]


def molecule_icon(fig, record, bounds, page_height):
    """Draw one structure as vector bond and atom-label paths."""
    from rdkit import Chem
    from rdkit.Chem import rdMolDescriptors
    from rdkit.Chem.Draw import rdMolDraw2D

    molecule = Chem.MolFromSmiles(record["depicted_smiles"])
    if molecule is None or rdMolDescriptors.CalcMolFormula(molecule) != record["formula"]:
        raise ValueError("Target structure or molecular formula mismatch")
    Chem.RemoveStereochemistry(molecule)
    drawer = rdMolDraw2D.MolDraw2DSVG(280, 224)
    options = drawer.drawOptions()
    options.useBWAtomPalette()
    options.clearBackground = False
    options.bondLineWidth = 2.7
    options.fixedFontSize = 24
    options.padding = .04
    drawer.DrawMolecule(molecule)
    drawer.FinishDrawing()
    svg = ET.fromstring(drawer.GetDrawingText())
    paths = []
    for node in svg.iter("{http://www.w3.org/2000/svg}path"):
        vertices, codes = svg_path(node.attrib["d"])
        style = dict(item.split(":", 1) for item in node.get("style", "").split(";")
                     if ":" in item)
        paths.append((MplPath(vertices, codes), style, node.get("fill", "none")))
    extents = [path.get_extents() for path, _, _ in paths]
    xmin, xmax = min(b.x0 for b in extents) - 4, max(b.x1 for b in extents) + 4
    ymin, ymax = min(b.y0 for b in extents) - 4, max(b.y1 for b in extents) + 4
    x, y, width, height = bounds
    scale = min(width / (xmax - xmin), height / (ymax - ymin))
    ax = fig.add_axes([x / WIDTH, y / page_height, width / WIDTH, height / page_height])
    ax.set_aspect("equal")
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymax, ymin)
    ax.axis("off")
    for path, style, fill in paths:
        ax.add_patch(PathPatch(path, facecolor=style.get("fill", fill),
                               edgecolor=style.get("stroke", "none"),
                               linewidth=float(style.get("stroke-width", "0")
                                               .replace("px", "")) * scale,
                               capstyle="round", joinstyle="round"))
    return ax


# ------------------------------------------------------ Extended Data Fig. 4

def extended_figure4(profiles, output):
    height = RADAR_PAGE[1]
    icons = structures()
    index = {row["target"]: row for row in profiles}
    labels = ["Reaction\nvalidity", "Early-Earth\ncondition\nrealism", "Reaction\nnovelty"]
    angles = np.pi / 2 - np.arange(3) * 2 * np.pi / 3
    radius = 34
    with plt.rc_context(c.matplotlib_style()):
        fig = plt.figure(figsize=(WIDTH / 72, height / 72), facecolor="white")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set(xlim=(0, WIDTH), ylim=(0, height))
        ax.set_aspect("equal")
        ax.axis("off")
        fig.legend(handles=[Line2D([], [], color=AI_COLOR, lw=1.4, marker="o",
                                   markersize=3, label="AI judge"),
                            Line2D([], [], color=HUMAN_COLOR, lw=1.4, ls="--", marker="s",
                                   markersize=3, label="Human experts")],
                   loc="center", bbox_to_anchor=(.5, 607 / height), ncol=2, frameon=False,
                   fontsize=8, handlelength=2.8, columnspacing=2.5)
        for position, target in enumerate(expert_comparison.TARGETS):
            row, column = divmod(position, 2)
            left = WIDTH * .5 * column
            cx, cy = left + 164, 530 - 114 * row
            display = {"L_Alanine": "Alanine", "L_Proline": "L-proline"}.get(
                target, c.display_target(target))
            ax.text(left + 12, cy + 51, display, fontsize=9, ha="left", va="center",
                    color="#222222")
            molecule_icon(fig, icons[target], (left + 8, cy - 27, 70, 60), height)
            count = index[target]["n_reactions"]
            ax.text(left + 12, cy + 39,
                    f"n = {count} unique reaction{'s' if count != 1 else ''}",
                    fontsize=6.5, ha="left", va="center", color="#555555")
            for ring in range(1, 6):
                ax.add_patch(Circle((cx, cy), radius * ring / 5, fill=False,
                                    edgecolor="#d0d0d0",
                                    lw=.5 if ring < 5 else .7, zorder=1))
            for angle in angles:
                ax.plot([cx, cx + radius * np.cos(angle)],
                        [cy, cy + radius * np.sin(angle)], color="#c5c5c5", lw=.55, zorder=1)
            for rater, color, style, marker in [("ai", AI_COLOR, "-", "o"),
                                                ("human", HUMAN_COLOR, "--", "s")]:
                values = np.array([index[target][f"{rater}_{criterion}"]
                                   for criterion in expert_comparison.CRITERIA])
                rr = radius * values / 5
                points = np.column_stack([cx + rr * np.cos(angles), cy + rr * np.sin(angles)])
                ax.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor="none",
                                     alpha=.10, zorder=2))
                closed = np.vstack([points, points[0]])
                ax.plot(closed[:, 0], closed[:, 1], color=color, lw=1.2, ls=style,
                        marker=marker, markersize=2.7, markeredgewidth=.5, zorder=3)
            for angle, label in zip(angles, labels):
                distance = 47 if label == labels[0] else 52
                ax.text(cx + distance * np.cos(angle), cy + distance * np.sin(angle), label,
                        ha="center", va="center", fontsize=7, linespacing=1.2,
                        color="#555555")
            for ring in range(1, 6):
                angle = np.deg2rad(152)
                ax.text(cx + radius * ring / 5 * np.cos(angle),
                        cy + radius * ring / 5 * np.sin(angle), str(ring), fontsize=5.5,
                        ha="center", va="center", color="#666666", zorder=5,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": .12,
                              "alpha": .8})
        return c.save_figure(fig, "ExtendedDataFig4_expert_comparison", output)


# ---------------------------------------------------- Extended Data Figs. 6-7

def extended_figures67(values, order, output):
    height = RADAR_PAGE[1]
    icons = structures()
    index = {(row["target"], row["config"], row["axis_order"]): row for row in values}
    written = []
    with plt.rc_context(c.matplotlib_style()):
        for page, start in enumerate([0, 10], 1):
            targets = order[start:start + 10]
            fig = plt.figure(figsize=(WIDTH / 72, height / 72), facecolor="white")
            fig.legend(handles=[Line2D([], [], color=color, lw=1.2, ls=style, label=label)
                                for _, label, color, style in REPORT_STYLE],
                       loc="center", bbox_to_anchor=(.5, 607 / height), ncol=2,
                       frameon=False, fontsize=8, handlelength=2.5, columnspacing=2.4)
            for position, target in enumerate(targets):
                row, column = divmod(position, 2)
                left = WIDTH * .5 * column
                cx, cy, radius = left + 164, 530 - 114 * row, 34
                ax = fig.add_axes([(cx - radius) / WIDTH, (cy - radius) / height,
                                   2 * radius / WIDTH, 2 * radius / height],
                                  projection="polar")
                angles = style_radar(ax, 6, tick_size=5.5)
                closed_angles = np.r_[angles, angles[0]]
                for config, _, color, style in REPORT_STYLE:
                    radii = np.array([index[target, config, axis]["plotted_value"]
                                      for axis in range(1, 7)])
                    ax.fill(closed_angles, np.r_[radii, radii[0]], color=color, alpha=.06,
                            lw=0)
                    ax.plot(closed_angles, np.r_[radii, radii[0]], color=color, lw=1,
                            ls=style, marker="o", markersize=1.8, markeredgewidth=0)
                label_axes(ax, angles, [label.replace("Reactions", "Reaction")
                                        .replace("Early-earth", "Early-Earth")
                                        for label in c.RADAR_LABELS])
                title = f"{start + position + 1}. " + target.replace("L_", "")
                if target not in c.BENCHMARK_TARGETS:
                    title += " *"
                fig.text((left + 12) / WIDTH, (cy + 51) / height, title, ha="left",
                         va="center", fontsize=9)
                molecule_icon(fig, icons[target], (left + 8, cy - 27, 70, 60), height)
            fig.text(.5, 7 / height,
                     "* No ChemOrigins reference: both reference axes shown as 0.",
                     ha="center", va="center", fontsize=6.7, color="#555555")
            written += c.save_figure(fig, f"ExtendedDataFig{5 + page}_target_profiles",
                                     output)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--figure", default="all",
                        choices=["all", "2", "3", "ed3", "ed4", "ed6"])
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir) / "figures"
    wanted = arguments.figure
    written = []
    if wanted in ("all", "2", "ed3"):
        _, averages = figure2_metrics.build()
        if wanted in ("all", "2"):
            written += figure2(averages, output)
        if wanted in ("all", "ed3"):
            written += extended_figure3(averages, output)
    if wanted in ("all", "3"):
        _, reactants, _, _, _ = shared_reactants.build()
        written += figure3(reactants, output)
    if wanted in ("all", "ed4"):
        *_, profiles, _ = expert_comparison.build()
        written += extended_figure4(profiles, output)
    if wanted in ("all", "ed6"):
        _, values, order, _ = target_profiles.build()
        written += extended_figures67(values, order, output)
    for path in written:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
