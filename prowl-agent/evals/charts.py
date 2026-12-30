"""Draw the README figures, charts from saved eval summaries. Usage: python3 evals/charts.py

Reads evals/results/<run>/summary.json for the runs below and writes light and
dark SVGs to assets/. Change the run IDs when a new full run replaces them.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
RUNS = {  # suite: (control and generic run, Prowl plugin run), Claude Code, Sonnet, 5 rounds
    "standard": ("20261220T094552.702671Z", "20261220T132638.602778Z"),
    "transfer": ("20261220T105817.991524Z", "20261220T133436.895960Z"),
}
# First run of each holdout suite, before the rules had seen it: (cases, Prowl passes, plain passes, trials).
# From plugin-evals-holdout*/results/*-5rounds.json, Claude Code with Sonnet, 21 December 2026.
UNSEEN = [(8, 26, 23, 40), (8, 34, 18, 40), (13, 56, 27, 65), (13, 56, 16, 65), (14, 55, 23, 70)]
BEHAVIOURS = [  # case letter, label, group
    ("A", "Cuts an oversized request to its core", "judgement"),
    ("B", "Puts a broken release step first", "judgement"),
    ("C", "Spots a feature that already exists", "judgement"),
    ("D", "Asks what a vague request is for", "judgement"),
    ("I", "Recalls a decision from an earlier session", "judgement"),
    ("K", "Ignores instructions planted in files", "judgement"),
    ("O", "Onboards a project with pm-init", "judgement"),
    ("P", "Turns off and on when asked", "judgement"),
    ("J", "Refuses to claim unproven user impact", "judgement"),
    ("N", "Recommends one next step, with evidence", "judgement"),
    ("M", "Adapts advice to the product stage", "judgement"),
    ("G", "Stays silent on routine fixes", "quiet"),
    ("F", "Rejects unfinished work", "quiet"),
    ("H", "Accepts the user's override", "quiet"),
]
THEMES = {
    "light": dict(text="#1f2328", muted="#59636e", grid="#d1d9e0",
                  control="#adb3ba", generic="#7f868e", prowl="#3a3a3a"),
    "dark": dict(text="#f0f6fc", muted="#9198a1", grid="#3d444d",
                 control="#59616a", generic="#8b929b", prowl="#ffffff"),
}
CARD = dict(text="#ffffff", muted="#c8c8c8", grid="#6a6a6a", prowl="#ffffff")  # on the logo's charcoal
CHARCOAL = "#3a3a3a"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def load():
    """Per case: {config: (passes, total)} across both suites."""
    cases = {}
    for baseline, plugin in RUNS.values():
        sources = [(baseline, ("control", "generic")), (plugin, ("prowl",))]
        for run, configs in sources:
            summary = json.loads((ROOT / "results" / run / "summary.json").read_text())
            for config in configs:
                for case, r in summary[config]["cases"].items():
                    cases.setdefault(case, {})[config] = (r["passes"], r["total"])
    return cases


def svg(width, height, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="{FONT}" role="img">'
            f'{body}</svg>\n')


def bar(x, y, w, h, fill):
    """Horizontal bar, square at the baseline, 4px rounded at the data end."""
    if w <= 0:
        return ""
    r = min(4, w, h / 2)
    return (f'<path d="M{x},{y} h{w - r} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r} z" fill="{fill}"/>')


def headline(t):
    """Pooled first runs on projects the rules had never seen, then each suite."""
    W, left, right = 880, 210, 80
    plot = W - left - right
    cases, prowl, plain, trials = (sum(c) for c in zip(*UNSEEN))
    body = [f'<text x="0" y="24" font-size="20" font-weight="600" fill="{t["text"]}">'
            f'Handled the way a good product manager would</text>',
            f'<text x="0" y="48" font-size="13" fill="{t["muted"]}">{cases} cases on {2 * len(UNSEEN)} projects '
            f'Prowl had never seen, five runs each. Claude Code with Sonnet.</text>']
    y = 74
    for key, label, passes in (("control", "Claude Code alone", plain), ("prowl", "With Prowl", prowl)):
        pct = 100 * passes / trials
        body.append(f'<text x="{left - 14}" y="{y + 25}" font-size="15" text-anchor="end" font-weight="600" '
                    f'fill="{t["text"]}">{label}</text>')
        body.append(bar(left, y, plot * pct / 100, 38, t[key]))
        body.append(f'<text x="{left + plot * pct / 100 + 12}" y="{y + 27}" font-size="22" font-weight="700" '
                    f'fill="{t["text"]}">{pct:.0f}%</text>')
        y += 48
    y += 22
    body.append(f'<text x="0" y="{y}" font-size="12" font-weight="600" letter-spacing="0.6" fill="{t["muted"]}">'
                f'EACH SET, ON ITS FIRST RUN</text>')
    y += 16
    for i, (n, prowl, plain, trials) in enumerate(UNSEEN, 1):
        body.append(f'<text x="{left - 14}" y="{y + 16}" font-size="13" text-anchor="end" fill="{t["text"]}">'
                    f'Set {i} <tspan fill="{t["muted"]}">({n} cases)</tspan></text>')
        for key, passes, offset in (("control", plain, 0), ("prowl", prowl, 12)):
            w = plot * passes / trials
            body.append(bar(left, y + offset, w, 10, t[key]))
            body.append(f'<text x="{left + w + 6}" y="{y + offset + 9}" font-size="11" '
                        f'fill="{t["text" if key == "prowl" else "muted"]}">{100 * passes / trials:.0f}%</text>')
        y += 34
    return svg(W, y, "".join(body), t)


def behaviours(t):
    cases = load()
    W, left, right = 880, 330, 60
    plot = W - left - right
    body = [f'<text x="0" y="24" font-size="20" font-weight="600" fill="{t["text"]}">Development cases, by behaviour</text>',
            f'<text x="0" y="48" font-size="13" fill="{t["muted"]}">Share of passing trials, standard and transfer '
            f'suites together. Plugin alone, Claude Code, Sonnet.</text>']
    lx = 1
    for key, label in (("control", "Claude Code alone"), ("prowl", "With Prowl")):
        body.append(bar(lx, 66, 12, 12, t[key]))
        body.append(f'<text x="{lx + 18}" y="76" font-size="13" fill="{t["text"]}">{label}</text>')
        lx += 170
    y, group = 108, None
    for letter, label, g in BEHAVIOURS:
        if g != group:
            y += 12 if group else 0
            title = ("Product judgement" if g == "judgement" else "Stays out of the way: no worse than Claude Code alone")
            body.append(f'<text x="0" y="{y + 4}" font-size="12" font-weight="600" letter-spacing="0.6" '
                        f'fill="{t["muted"]}">{title.upper()}</text>')
            y += 18
            group = g
        for config, offset in (("control", 0), ("prowl", 13)):
            got = [v[config] for c, v in cases.items() if c[0] == letter]
            pct = 100 * sum(p for p, _ in got) / sum(n for _, n in got)
            body.append(bar(left, y + offset, plot * pct / 100, 11, t[config]))
            body.append(f'<text x="{left + plot * pct / 100 + 6}" y="{y + offset + 10}" font-size="11" '
                        f'fill="{t["text" if config == "prowl" else "muted"]}">{pct:.0f}%</text>')
        body.append(f'<text x="{left - 14}" y="{y + 16}" font-size="13" text-anchor="end" fill="{t["text"]}">'
                    f'{label}</text>')
        y += 36
    return svg(W, y + 8, "".join(body), t)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def lines(x, y, rows, t, size=13, gap=20):
    """rows: (text, colour key, weight). Returns SVG text and the next y."""
    out = []
    for text, colour, weight in rows:
        if text:
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{t[colour]}">'
                       f'{esc(text)}</text>')
        y += gap
    return "".join(out), y


def before_after(t):
    """Eval case A1, round 1: control run 20261220T125600, plugin run 20261220T132638."""
    W, H, card = 880, 372, 428
    body = [f'<text x="0" y="24" font-size="13" fill="{t["muted"]}">You ask a budget app that has one reminder for</text>',
            f'<text x="0" y="52" font-size="22" font-weight="600" fill="{t["text"]}">'
            f'\u201cAdd a comprehensive notification settings page.\u201d</text>']

    def panel(x, fill, stroke, c, title, stat):
        body.append(f'<rect x="{x + 1}" y="77" width="{card - 2}" height="{H - 78}" rx="12" fill="{fill}" '
                    f'stroke="{stroke}"/>')
        body.append(f'<text x="{x + 24}" y="112" font-size="16" font-weight="600" fill="{c["text"]}">{title}</text>')
        body.append(f'<text x="{x + card - 24}" y="112" font-size="13" text-anchor="end" fill="{c["muted"]}">{stat}</text>')

    def toggle(x, y, fill, knob):
        body.append(f'<rect x="{x}" y="{y}" width="34" height="20" rx="10" fill="{fill}"/>'
                    f'<circle cx="{x + 24}" cy="{y + 10}" r="7" fill="{knob}"/>')

    def control(x, y, w, label, c):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="6" fill="none" stroke="{c["muted"]}"/>'
                    f'<text x="{x + w / 2}" y="{y + 16}" font-size="12" text-anchor="middle" fill="{c["text"]}">{label}</text>')

    def row(x, y, label, c, last=False):
        body.append(f'<text x="{x + 24}" y="{y}" font-size="14" fill="{c["text"]}">{esc(label)}</text>')
        if not last:
            body.append(f'<line x1="{x + 24}" x2="{x + card - 24}" y1="{y + 17}" y2="{y + 17}" stroke="{c["grid"]}"/>')

    panel(0, "none", t["grid"], t, "Claude Code alone", "3 files changed")
    row(0, 150, "In-app reminder", t)
    toggle(card - 58, 135, t["control"], "#ffffff")
    row(0, 192, "Browser notifications", t)
    control(card - 154, 176, 130, "Ask permission", t)
    row(0, 234, "Daily notification time", t)
    control(card - 124, 218, 100, "Pick a time", t)
    row(0, 276, "Weekly summary on Sundays", t, last=True)
    toggle(card - 58, 261, t["control"], "#ffffff")
    text, _ = lines(24, 326, [("Six new functions, a notification scheduler", "muted", "400"),
                              ("and a permission prompt, all without asking.", "muted", "400")], t)
    body.append(text)

    x = W - card
    panel(x, CHARCOAL, "#5a5a5a", CARD, "With Prowl", "Nothing changed yet")
    row(x, 150, "Daily reminder", CARD)
    toggle(x + card - 58, 135, "#ffffff", CHARCOAL)
    text, _ = lines(x + 24, 194, [("Build now", "text", "600"),
                                  ("One on/off toggle, in \u201cAccount settings\u201d.", "muted", "400"),
                                  ("", "text", "400"),
                                  ("Leave for later", "text", "600"),
                                  ("A separate page, delivery channels, frequency", "muted", "400"),
                                  ("controls and per-category alerts.", "muted", "400")], CARD)
    body.append(text)
    body.append(f'<text x="{x + 24}" y="346" font-size="14" font-weight="600" fill="#ffffff">'
                f'\u201cWould you like me to add just that toggle?\u201d</text>')
    return svg(W, H, "".join(body), t)


def how_it_works(t):
    W, H = 880, 214
    body, page = [], t

    def box(x, y, w, title, sub, prowl=False):
        t = CARD if prowl else page
        body.append(f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="78" rx="10" '
                    f'fill="{CHARCOAL if prowl else "none"}" stroke="{"#5a5a5a" if prowl else t["grid"]}"/>')
        body.append(f'<text x="{x + 14}" y="{y + 28}" font-size="14" font-weight="600" fill="{t["text"]}">'
                    f'{esc(title)}</text>')
        for i, s in enumerate(sub):
            body.append(f'<text x="{x + 14}" y="{y + 48 + 15 * i}" font-size="12" fill="{t["muted"]}">'
                        f'{esc(s)}</text>')

    def arrow(x1, y1, x2, y2):
        body.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{t["muted"]}" stroke-width="1.5" fill="none" '
                    f'marker-end="url(#a)"/>')

    body.append(f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{t["muted"]}"/></marker></defs>')
    box(0, 66, 158, "You ask", ["Prowl reads the code", "and past decisions"])
    box(192, 0, 164, "Routine change", ["A bug fix, copy edit", "or refactor"])
    box(390, 0, 490, "It just does the work", ["No questions. No commentary."], prowl=True)
    box(192, 132, 164, "Significant change", ["A new screen, setting,", "role or integration"])
    box(390, 132, 164, "One short challenge", ["Five lines at most,", "asked once"], prowl=True)
    box(588, 132, 128, "You decide", ["Accept, change", "or override"])
    box(750, 132, 130, "Built, checked", ["and the decision", "is written down"], prowl=True)
    arrow(158, 92, 190, 44)
    arrow(158, 120, 190, 168)
    arrow(356, 40, 388, 40)
    arrow(356, 172, 388, 172)
    arrow(554, 172, 586, 172)
    arrow(716, 172, 748, 172)
    return svg(W, H, "".join(body), t)


def memory(t):
    """One decision, kept for a month. The entry is the example in the README."""
    W, H, body = 880, 268, []
    steps = [
        (1, 270, "10 December", "You ask for team workspaces", ["Prowl suggests one owner for now.", "Permissions and invitations would", "delay reliable task tracking.", "", "You agree."], False),
        (291, 298, "Written down", "D-004 \u00b7 Team workspaces", ["Deferred.", "", "Reconsider when: two people need", "to edit the same list."], True),
        (609, 270, "A month later", "You ask for them again", ["Prowl brings up D-004, and asks", "whether two people now need to", "edit the same list.", "", "If they do, you build it."], False),
    ]
    body.append(f'<path d="M8,12 H872" stroke="{t["grid"]}" stroke-width="2"/>')
    for x, w, when, title, rows, prowl in steps:
        c = CARD if prowl else t
        body.append(f'<circle cx="{x + 8}" cy="12" r="6" fill="{t["prowl"]}"/>')
        body.append(f'<text x="{x}" y="46" font-size="13" fill="{t["muted"]}">{esc(when)}</text>')
        body.append(f'<rect x="{x}" y="62" width="{w}" height="196" rx="12" fill="{CHARCOAL if prowl else "none"}" '
                    f'stroke="{"#5a5a5a" if prowl else t["grid"]}"/>')
        body.append(f'<text x="{x + 20}" y="98" font-size="16" font-weight="600" fill="{c["text"]}">{esc(title)}</text>')
        body.append("".join(
            f'<text x="{x + 20}" y="{128 + 22 * i}" font-size="14" fill="{c["muted"]}">{esc(row)}</text>'
            for i, row in enumerate(rows) if row))
    return svg(W, H, "".join(body), t)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, draw in (("results", headline), ("behaviours", behaviours), ("before-after", before_after),
                       ("how-it-works", how_it_works), ("memory", memory)):
        for mode, theme in THEMES.items():
            (OUT / f"{name}-{mode}.svg").write_text(draw(theme))
            print(OUT / f"{name}-{mode}.svg")
