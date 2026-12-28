#!/usr/bin/env python3
"""Check a Breeding Scheme and draw its overview.

Usage: python3 draw_overview.py scheme.json overview.html
The input format is described in references/modules.md. Standard library only.
"""
import html
import json
import re
import sys
from datetime import date

KINDS = {
    "crossing": "Crossing Nursery",
    "advancement": "Population Advancement",
    "trial": "Evaluation Trial",
    "genotyping": "Genotyping Project",
    "selection": "Selection Event",
}
LINK_KINDS = ("seed", "data", "selected")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
# Usual field season in days: ask if shorter than, ask if longer than, usual range.
SEASONS = {
    "spring oat": (80, 150, "97 to 125"),
    "winter oat": (160, 350, "215 to 290"),
    "spring wheat": (85, 160, "106 to 109"),
    "winter wheat": (215, 365, "256 to 321"),
}
# Shortest believable greenhouse generation in days (speed breeding).
FASTEST = {"oat": 65, "wheat": 55}


class SchemeError(Exception):
    pass


def esc(x):
    return html.escape(str(x), quote=True)


def num(x):
    return f"{x:,.0f}" if float(x).is_integer() else f"{x:,}"


def count(n, one, many=None):
    return f"{num(n)} {one if n == 1 else (many or one + 's')}"


class When:
    """A date with month or day precision, from '2027-10[-15]' or 'Y1-10[-15]'."""

    def __init__(self, text, year_start):
        m = re.fullmatch(r"(Y?)(\d+)-(\d{1,2})(?:-(\d{1,2}))?", str(text).strip())
        if not m:
            raise SchemeError(f"Cannot read the date {text!r}. Use 2027-10 or Y1-10.")
        self.relative = bool(m[1])
        year, month = int(m[2]), int(m[3])
        if self.relative:
            # A scheme year runs from year_start, so earlier months fall in the next calendar year.
            self.label = f"{MONTHS[(month - 1) % 12]} Y{year}"
            year = 2001 + year + (1 if month < year_start else 0)
        else:
            self.label = f"{MONTHS[(month - 1) % 12]} {year}"
        self.has_day = m[4] is not None
        try:
            self.date = date(year, month, int(m[4] or 15))
        except ValueError:
            raise SchemeError(f"{text!r} is not a real date.") from None
        if self.has_day:
            self.label = f"{int(m[4])} {self.label}"

    def before(self, other):
        """Strictly earlier; the same month counts as 'not before' unless both have days."""
        if self.has_day and other.has_day:
            return self.date < other.date
        return (self.date.year, self.date.month) < (other.date.year, other.date.month)


def load(path):
    with open(path, encoding="utf-8") as f:
        s = json.load(f)
    ys = s.get("year_start_month", 1)
    if not s.get("modules"):
        raise SchemeError("The scheme has no modules.")
    mods, styles = {}, set()
    for m in s["modules"]:
        for key in ("id", "type", "name", "start"):
            if key not in m:
                raise SchemeError(f"Module {m.get('id', m)} has no '{key}'.")
        if m["type"] not in KINDS:
            raise SchemeError(f"Module {m['id']} has unknown type {m['type']!r}.")
        if m["id"] in mods:
            raise SchemeError(f"Two modules are called {m['id']}.")
        if m["type"] != "selection" and "end" not in m:
            raise SchemeError(f"Module {m['id']} has no 'end'.")
        m["_start"] = When(m["start"], ys)
        m["_end"] = When(m.get("end", m["start"]), ys)
        m["_data"] = When(m["data_date"], ys) if m.get("data_date") else m["_end"]
        styles |= {m["_start"].relative, m["_end"].relative, m["_data"].relative}
        if m["type"] == "crossing" and m.get("crosses") and m.get("cross_yield"):
            m.setdefault("n_out", m["crosses"] * m["cross_yield"])
        if m["type"] == "trial":
            m.setdefault("n_out", m.get("n_in"))
        if m["type"] == "genotyping":
            m.setdefault("n_out", m.get("n_in"))
        mods[m["id"]] = m
    for l in s.setdefault("links", []):
        if l.get("kind") not in LINK_KINDS:
            raise SchemeError(f"Link {l} needs a kind: seed, data or selected.")
        for end in ("from", "to"):
            if l.get(end) not in mods:
                raise SchemeError(f"Link {l} points to a module that does not exist.")
    nc = s.get("next_cycle")
    if nc:
        for end in ("from", "to"):
            if nc.get(end) not in mods:
                raise SchemeError(f"next_cycle '{end}' points to a module that does not exist.")
        nc["_start"] = When(nc["start"], ys)
        styles.add(nc["_start"].relative)
    if len(styles) > 1:
        raise SchemeError("Use either calendar dates or scheme years, not both.")
    s["_mods"], s["_relative"], s["_ys"] = mods, styles.pop(), ys
    return s


def samples(a, b):
    """True when b genotypes plants while they are still growing in a."""
    return b["type"] == "genotyping" and a["type"] in ("trial", "advancement", "crossing")


def check(s):
    """Return a list of (level, code, message); level is 'fix' or 'confirm'."""
    out, mods, crop = [], s["_mods"], s.get("crop", "").lower()

    def add(level, code, msg):
        out.append((level, code, msg))

    for m in mods.values():
        i, name = m["id"], m["name"]
        if m["_end"].before(m["_start"]):
            add("fix", f"order:{i}", f"“{name}” ends ({m['_end'].label}) before it starts ({m['_start'].label}).")
            continue
        if m["_data"].before(m["_start"]):
            add("fix", f"data:{i}", f"Data from “{name}” are ready ({m['_data'].label}) before it starts ({m['_start'].label}).")
        days = (m["_end"].date - m["_start"].date).days
        field = m.get("setting") == "field" or m.get("method") == "field"
        indoor = m.get("setting") == "greenhouse" or m.get("method") == "greenhouse"
        if field and m.get("harvested", True):
            for key, (lo, hi, usual) in SEASONS.items():
                if key == crop and not lo <= days <= hi:
                    add("confirm", f"season:{i}",
                        f"“{name}” runs from {m['_start'].label} to {m['_end'].label}, about {days} days. "
                        f"{key.capitalize()} usually needs {usual}. Is that right?")
        if indoor and m["type"] == "advancement":
            for key, lo in FASTEST.items():
                if key in crop.split() and days < lo:
                    add("confirm", f"season:{i}",
                        f"“{name}” allows about {days} days for a greenhouse generation, "
                        f"faster than speed breeding usually manages. Is that right?")
        if m["type"] == "selection" and m.get("n_in") and m.get("n_out") and m["n_out"] > m["n_in"]:
            add("fix", f"count:{i}", f"“{name}” selects {num(m['n_out'])} from only {num(m['n_in'])} Candidates.")

    for l in s["links"]:
        a, b = mods[l["from"]], mods[l["to"]]
        ready = a["_data"] if l["kind"] == "data" else a["_end"]
        if samples(a, b):
            ready = a["_start"]
        if b["_start"].before(ready):
            what = {"seed": "seed or plants", "data": "data", "selected": "the selected lines"}[l["kind"]]
            add("fix", f"timing:{a['id']}>{b['id']}",
                f"“{b['name']}” starts in {b['_start'].label}, but {what} from “{a['name']}” "
                f"will not be ready until {ready.label}.")

    for b in mods.values():
        inc = [l for l in s["links"] if l["to"] == b["id"]]
        kinds = ["data"] if b["type"] == "selection" else ["selected", "seed"]
        use = next((g for k in kinds if (g := [l for l in inc if l["kind"] == k])), [])
        if use and b.get("n_in") and all(mods[l["from"]].get("n_out") for l in use):
            supply = sum(mods[l["from"]]["n_in" if samples(mods[l["from"]], b) else "n_out"] * l.get("each", 1) for l in use)
            src = " and ".join(f"“{mods[l['from']]['name']}”" for l in use)
            if b["n_in"] > supply:
                add("fix", f"count:{b['id']}",
                    f"“{b['name']}” needs {num(b['n_in'])}, but {src} "
                    f"{'supplies' if len(use) == 1 else 'supply'} only {num(supply)}.")
            elif any("each" in l for l in use) and b["n_in"] != supply:
                add("confirm", f"count:{b['id']}",
                    f"“{b['name']}” uses {num(b['n_in'])}, but the numbers for {src} multiply out to {num(supply)}. Which is right?")
        if b["type"] == "selection" and b.get("info") == "Markers" and not any(
                mods[l["from"]]["type"] == "genotyping" for l in inc):
            add("fix", f"markers:{b['id']}", f"“{b['name']}” uses markers, but no Genotyping Project feeds it.")
        if b["type"] == "selection" and not inc:
            add("fix", f"nodata:{b['id']}", f"“{b['name']}” has no data to select on.")

    for a in mods.values():
        uses = [(mods[l["to"]], l.get("each", 1)) for l in s["links"] if l["from"] == a["id"] and l["kind"] == "seed"
                and mods[l["to"]]["type"] != "genotyping"]
        need = sum(b.get("seed_needed", 1) * each for b, each in uses)
        if a.get("seed_out") and need > a["seed_out"]:
            add("fix", f"seed:{a['id']}",
                f"Each line in “{a['name']}” gives about {num(a['seed_out'])} seeds, but the next steps "
                f"({', '.join(b['name'] for b, _ in uses)}) need {num(need)}.")

    nc = s.get("next_cycle")
    if nc:
        src = mods[nc["from"]]
        if nc["_start"].before(src["_end"]):
            add("fix", "timing:next", f"The next Crossing Nursery starts in {nc['_start'].label}, "
                f"before “{src['name']}” is done ({src['_end'].label}).")
    else:
        add("confirm", "next", "Where do the parents of the next cycle come from, and when are they crossed? "
            "Without this, the cycle time is unknown.")
    return out


def summary(m):
    t, i, o = m["type"], m.get("n_in"), m.get("n_out")
    q = lambda x: "?" if x is None else num(x)
    if t == "crossing":
        seeds = f" → {num(o)} seeds" if o else ""
        return f"{q(i)} parents, {q(m.get('crosses'))} crosses{seeds}"
    if t == "advancement":
        what = "Doubled haploids" if m.get("method") == "dh" else ("Selfing" if m.get("selfed", True) else "Seed increase")
        return f"{what}: {q(i)} in, {q(o)} out"
    if t == "genotyping":
        mk = f", {num(m['markers'])} markers" if m.get("markers") else ""
        return f"{q(i)} samples{mk}"
    if t == "selection":
        return f"{q(o)} chosen from {q(i)}"
    unit, loc, rep = m.get("unit", "plot"), m.get("locations"), m.get("reps")
    if i and loc and rep:
        total = count(i * loc * rep, unit)
        if loc * rep == 1:
            head = total
        else:
            head = f"{num(i)} Entries, {total}"
    else:
        missing = [w for w, v in (("locations", loc), ("reps", rep)) if not v]
        head = f"{q(i)} Entries" + (f"; {' and '.join(missing)}?" if missing else "")
    return head + (f"; {num(o)} go on" if i and o and o != i else "")


def details(m):
    d = []
    t = m["type"]
    if t == "trial":
        if m.get("locations") and m.get("reps"):
            d.append(f"{count(m['locations'], 'location')}, {count(m['reps'], 'rep')}")
        if m.get("traits"):
            d.append("Measures " + ", ".join(m["traits"]))
        if m.get("data_date"):
            d.append(f"Data ready {m['_data'].label}")
    if t == "genotyping" and m.get("data_date"):
        d.append(f"Data ready {m['_data'].label}")
    if t == "crossing" and m.get("cross_yield"):
        d.append(f"Cross Yield {num(m['cross_yield'])}; parents mate at random")
    if t == "selection":
        if m.get("purpose"):
            d.append(f"For {m['purpose']}")
        if m.get("traits"):
            d.append("Selection Index: " + ", ".join(m["traits"]))
        d.append(f"Selects on {m.get('target', 'Breeding Value')}")
        d.append(f"Information Sharing: {m.get('info', 'None')}")
    if t == "advancement" and m.get("method"):
        d.append({"dh": "Doubled haploids", "greenhouse": "Greenhouse", "field": "Field"}.get(m["method"], m["method"]))
    if m.get("seed_needed"):
        d.append(f"Needs {num(m['seed_needed'])} seeds for each Entry")
    if m.get("seed_out"):
        d.append(f"Gives about {num(m['seed_out'])} seeds for each line")
    if m.get("informs_later"):
        d.append("Data also help later cycles")
    for k in ("cost_note", "note"):
        if m.get(k):
            d.append(m[k])
    return ". ".join(str(x).rstrip(".") for x in d) + ("." if d else "")


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def draw(s):
    mods = s["_mods"]
    order = list(KINDS)
    rows = sorted(mods.values(), key=lambda m: (m["_start"].date, m["_end"].date, order.index(m["type"])))
    nc = s.get("next_cycle")
    LEFT, ROW, TOP, RIGHT = 312, 50, 46, 30
    first = min(m["_start"].date for m in rows)
    last = max([max(m["_end"].date, m["_data"].date) for m in rows])
    if nc:
        first_x = mods[nc["to"]]
        span = first_x["_end"].date - first_x["_start"].date
        last = max(last, nc["_start"].date + span)
    # Axis: whole months, in years that begin in the scheme's first month.
    ys = s["_ys"] if s["_relative"] else 1
    m0 = first.year * 12 + first.month - 1
    m1 = last.year * 12 + last.month
    months = max(m1 - m0, 6)
    pm = max(11, min(34, (1140 - LEFT - RIGHT) / months))
    width = LEFT + months * pm + RIGHT
    height = TOP + ROW * (len(rows) + (1 if nc else 0)) + 10

    def x(d):
        return LEFT + (d.year * 12 + d.month - 1 - m0 + (d.day - 1) / 31) * pm

    g = []
    for k in range(months + 1):
        abs_m = m0 + k
        mon, xx = abs_m % 12 + 1, LEFT + k * pm
        if mon == ys or k == 0:
            if mon == ys:
                g.append(f'<line class="yr" x1="{xx:.1f}" y1="8" x2="{xx:.1f}" y2="{height}"/>')
            left_in_year = (ys - mon) % 12 or 12
            if min(left_in_year, months - k) * pm > 44:
                yr = abs_m // 12
                lab = f"Year {yr - 2001 - (1 if mon < ys else 0)}" if s["_relative"] else str(yr)
                g.append(f'<text class="ylab" x="{xx + 5:.1f}" y="19">{lab}</text>')
        if (mon - ys) % 3 == 0 and k < months:
            g.append(f'<text class="mlab" x="{xx + 5:.1f}" y="36">{MONTHS[mon - 1]}</text>')
            if mon != ys:
                g.append(f'<line class="qt" x1="{xx:.1f}" y1="42" x2="{xx:.1f}" y2="{height}"/>')

    pos, marks = {}, []
    for r, m in enumerate(rows):
        cy = TOP + ROW * r + ROW / 2
        a, b = x(m["_start"].date), x(m["_end"].date)
        if m["type"] == "selection":
            b = a
        else:
            b = max(b, a + 12)
        d = max(x(m["_data"].date), b) if m["type"] in ("trial", "genotyping") else b
        pos[m["id"]] = (a, b, d, cy)
        tip = f"{m['name']} ({KINDS[m['type']]}). {m['_start'].label}" + \
              (f" to {m['_end'].label}" if m["type"] != "selection" else "") + f". {summary(m)}. {details(m)}"
        if r:
            g.append(f'<line class="row" x1="0" y1="{cy - ROW / 2}" x2="{width:.0f}" y2="{cy - ROW / 2}"/>')
        parts = [f"<title>{esc(tip)}</title>",
                 f'<rect class="hit" x="0" y="{cy - ROW / 2}" width="{width:.0f}" height="{ROW}"/>']
        c = m["type"]
        if c == "selection":
            parts.append(f'<path class="k-{c}" d="M8 {cy} l7 -7 l7 7 l-7 7z"/>')
            parts.append(f'<path class="mark k-{c}" d="M{a:.1f} {cy - 10} l10 10 l-10 10 l-10 -10z"/>')
        else:
            parts.append(f'<rect class="k-{c}" x="9" y="{cy - 6}" width="12" height="12" rx="3"/>')
            parts.append(f'<rect class="mark k-{c}" x="{a:.1f}" y="{cy - 8}" width="{b - a:.1f}" height="16" rx="4"/>')
            if d > b + 6:
                parts.append(f'<line class="wait" x1="{b:.1f}" y1="{cy}" x2="{d:.1f}" y2="{cy}"/>'
                             f'<circle class="ready" cx="{d:.1f}" cy="{cy}" r="4"/>')
        lines = wrap(m["name"], 40)
        name = lines[0] + ("…" if len(lines) > 1 else "")
        parts.append(f'<text class="name" x="32" y="{cy - 3}">{esc(name)}{" ↻" if m.get("informs_later") else ""}</text>')
        parts.append(f'<text class="sub" x="32" y="{cy + 13}">{esc(summary(m))}</text>')
        marks.append(f'<g class="mod">{"".join(parts)}</g>')

    links = []

    def elbow(x0, y0, x1, y1, cls, half):
        down = 1 if y1 > y0 else -1
        return (f'<path class="{cls}" marker-end="url(#ar)" '
                f'd="M{x0:.1f} {y0:.1f} H{x1:.1f} V{y1 - down * (half + 4):.1f}"/>')

    choice = {(l["from"], l["to"]) for l in s["links"] if l["kind"] == "selected"}
    feeds = {(l["from"], l["to"]) for l in s["links"] if l["kind"] == "data"}
    for l in s["links"]:
        # A Selection Event between two Modules already shows the path the seed takes.
        if l["kind"] == "seed" and any((l["from"], c) in feeds and to == l["to"] for c, to in choice):
            continue
        a, b = pos[l["from"]], pos[l["to"]]
        sel_from = mods[l["from"]]["type"] == "selection"
        sel_to = mods[l["to"]]["type"] == "selection"
        dy = {"seed": -4, "data": 4 if not sel_from else 0, "selected": 0}[l["kind"]]
        x0 = a[2] if l["kind"] == "data" else a[1]
        if samples(mods[l["from"]], mods[l["to"]]):
            x0 = a[0] + 8
        x1 = b[0] if sel_to else b[0] + {"seed": 8, "selected": 3, "data": 5}[l["kind"]]
        links.append(elbow(x0, a[3] + dy, x1, b[3], l["kind"], 10 if sel_to else 8))
    if nc:
        cy = TOP + ROW * len(rows) + ROW / 2
        a = x(nc["_start"].date)
        b = x(nc["_start"].date + span)
        p = pos[nc["from"]]
        g.append(f'<line class="row" x1="0" y1="{cy - ROW / 2}" x2="{width:.0f}" y2="{cy - ROW / 2}"/>')
        links.append(elbow(p[1], p[3], a + 4, cy, "selected", 8))
        marks.append(f'<rect class="next" x="{a:.1f}" y="{cy - 8}" width="{max(b - a, 12):.1f}" height="16" rx="4"/>'
                     f'<rect class="next" x="9" y="{cy - 6}" width="12" height="12" rx="3"/>'
                     f'<text class="name" x="32" y="{cy - 3}">Next cycle: Crossing Nursery</text>'
                     f'<text class="sub" x="32" y="{cy + 13}">Starts {esc(nc["_start"].label)}</text>')
    return (f'<svg viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}" role="img" '
            f'aria-label="Calendar of the Breeding Scheme. The table below holds the same information.">'
            '<defs><marker id="ar" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="7" markerHeight="7" '
            'markerUnits="userSpaceOnUse" orient="auto"><path class="head" d="M0 0 L8 4 L0 8z"/></marker></defs>'
            + "".join(g) + "".join(marks) + "".join(links) + "</svg>")


CSS = """
:root{--bg:#fff;--ink:#191919;--mut:#666;--line:#e4e4e4;--yr:#bdbdbd;--soft:#f6f6f6;--arrow:#555;
--crossing:#257de0;--advancement:#f47230;--trial:#00b894;--genotyping:#f2a600;--selection:#ee7fac}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#191919;--ink:#efefef;--mut:#a3a3a3;--line:#303030;
--yr:#5a5a5a;--soft:#232323;--arrow:#b5b5b5;--crossing:#338ced;--advancement:#e76624;--trial:#00a888;--genotyping:#d28e05;--selection:#e24d8b}}
:root[data-theme=dark]{--bg:#191919;--ink:#efefef;--mut:#a3a3a3;--line:#303030;--yr:#5a5a5a;--soft:#232323;--arrow:#b5b5b5;
--crossing:#338ced;--advancement:#e76624;--trial:#00a888;--genotyping:#d28e05;--selection:#e24d8b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 20px 64px}h1{font-size:28px;line-height:1.2;margin:0 0 4px;text-wrap:balance}
h2{font-size:19px;margin:40px 0 10px}p{margin:0 0 10px;max-width:70ch}.mut{color:var(--mut)}
.facts{display:flex;flex-wrap:wrap;gap:12px 40px;margin:20px 0 24px}.facts b{display:block;font-size:22px;line-height:1.2}
.facts span{color:var(--mut);font-size:14px}.scroll{overflow-x:auto}svg{display:block;font-family:inherit}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;color:var(--mut);margin:0 0 12px}.key span{display:inline-flex;align-items:center;gap:6px}
.key svg{flex:none}li{margin:0 0 6px;max-width:75ch}ul{padding-left:20px;margin:0}
table{border-collapse:collapse;width:100%;font-size:14.5px}th,td{text-align:left;vertical-align:top;padding:8px 14px 8px 0;border-bottom:1px solid var(--line)}
th{color:var(--mut);font-weight:600}td:first-child{min-width:150px}.when{white-space:nowrap}
.yr{stroke:var(--yr)}.qt,.row{stroke:var(--line)}.ylab{font-size:13px;font-weight:600;fill:var(--ink)}.mlab{font-size:11.5px;fill:var(--mut)}
.name{font-size:13.5px;font-weight:600;fill:var(--ink)}.sub{font-size:12.5px;fill:var(--mut)}.hit{fill:transparent}.mod:hover .hit{fill:var(--soft)}
.k-crossing{fill:var(--crossing)}.k-advancement{fill:var(--advancement)}.k-trial{fill:var(--trial)}.k-genotyping{fill:var(--genotyping)}.k-selection{fill:var(--selection)}
.seed,.data,.selected{fill:none;stroke:var(--arrow);pointer-events:none}.seed{stroke-width:1.3}.data{stroke-width:1.3;stroke-dasharray:4 3}.selected{stroke-width:2.4}
.head{fill:var(--arrow)}.wait{stroke:var(--trial);stroke-width:2}.ready{fill:var(--bg);stroke:var(--trial);stroke-width:2}
.next{fill:none;stroke:var(--crossing);stroke-width:1.6;stroke-dasharray:4 3}
@media print{.scroll{overflow:visible}svg{max-width:100%;height:auto}}
"""


def key(later):
    out = []
    for k, label in KINDS.items():
        shape = '<path class="k-selection" d="M7 0 l7 7 l-7 7 l-7 -7z"/>' if k == "selection" else \
            f'<rect class="k-{k}" x="1" y="1" width="12" height="12" rx="3"/>'
        out.append(f'<span><svg width="14" height="14">{shape}</svg>{label}</span>')
    for k, label in (("seed", "Seed or plants"), ("selected", "Selected lines"), ("data", "Data")):
        out.append(f'<span><svg width="26" height="8"><path class="{k}" d="M0 4 H26"/></svg>{label}</span>')
    if later:
        out.append("<span>↻ Data also help later cycles</span>")
    return f'<div class="key">{"".join(out)}</div>'


def table(head, rows):
    h = "".join(f"<th>{esc(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f'<td{" class=when" if head[i] == "When" else ""}>{esc(c)}</td>'
                                 for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def bullets(items):
    return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def years(months):
    if months < 12:
        return count(months, "month")
    y = months / 12
    return count(int(y), "year") if y.is_integer() else f"{y:.1f} years"


def page(s, issues):
    mods = list(s["_mods"].values())
    nc, facts = s.get("next_cycle"), []
    if nc:
        a, b = s["_mods"][nc["to"]]["_start"].date, nc["_start"].date
        facts.append((years((b.year - a.year) * 12 + b.month - a.month), "from one crossing to the next (cycle time)"))
    a, b = min(m["_start"].date for m in mods), max(m["_data"].date for m in mods)
    facts.append((years((b.year - a.year) * 12 + b.month - a.month), "from first crosses to last data"))
    if s.get("cohort_every_months"):
        facts.append((f"Every {years(s['cohort_every_months']).removeprefix('1 ')}", "a new cohort starts; one is drawn"))
    ok = set(s.get("confirmed", []))
    fix = [m for lv, c, m in issues if lv == "fix"]
    ask = [m for lv, c, m in issues if lv == "confirm" and c not in ok]
    conf = [m.replace(" Is that right?", "") for lv, c, m in issues if lv == "confirm" and c in ok]
    sub = " · ".join(esc(s[k]) for k in ("crop", "place") if s.get(k))
    h = [f"<h1>{esc(s.get('name', 'Breeding Scheme'))}</h1>", f'<p class="mut">{sub}</p>',
         '<div class="facts">' + "".join(f"<div><b>{esc(v)}</b><span>{esc(t)}</span></div>" for v, t in facts) + "</div>",
         key(any(m.get("informs_later") for m in mods)), f'<div class="scroll">{draw(s)}</div>']
    if fix:
        h += ["<h2>Must be fixed before this can work</h2>", bullets(fix)]
    todo = ask + s.get("questions", [])
    if todo:
        h += ["<h2>Still to settle</h2>", bullets(todo)]
    order = sorted(mods, key=lambda m: (m["_start"].date, m["_end"].date, list(KINDS).index(m["type"])))
    h += ["<h2>The Modules in detail</h2>", table(
        ["Module", "Kind", "When", "Numbers", "Details"],
        [(m["name"], KINDS[m["type"]],
          m["_start"].label + ("" if m["type"] == "selection" else f" to {m['_end'].label}"),
          summary(m), details(m)) for m in order])]
    if s.get("traits"):
        h += ["<h2>Traits</h2>", table(["Trait", "Goal", "Heritability", "Genetic correlations"],
              [(t["name"], t.get("goal", ""), t.get("heritability", "Not given"), t.get("correlations", "")) for t in s["traits"]])]
    if s.get("defaults"):
        h += ["<h2>Defaults used</h2>", "<p>You did not give these, so usual values were filled in. Replace any that do not fit your program.</p>",
              table(["Item", "Value used", "Why"], [(d["item"], d["value"], d.get("why", "")) for d in s["defaults"]])]
    if conf:
        h += ["<h2>Unusual, and confirmed by you</h2>", bullets(conf)]
    h += ["<h2>Not covered yet</h2>", "<p>This page does not estimate genetic gain or total cost.</p>"]
    title = esc(s.get("name", "Breeding Scheme"))
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{title}</title><meta name=\"claude:search\" content=\"Overview of a plant Breeding Scheme: its Modules on a calendar with arrows for seed, data and selected lines, then questions still to settle, a table of Modules, Traits and defaults.\"><style>{CSS}</style></head><body><main>{''.join(h)}</main></body></html>")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        s = load(sys.argv[1])
    except (SchemeError, json.JSONDecodeError) as e:
        sys.exit(f"Could not read the scheme: {e}")
    issues = check(s)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(page(s, issues))
    ok = set(s.get("confirmed", []))
    for level, title in (("fix", "Must fix"), ("confirm", "Please confirm")):
        found = [(c, m) for lv, c, m in issues if lv == level and not (level == "confirm" and c in ok)]
        print(f"{title}: {len(found) or 'none'}")
        for c, m in found:
            print(f"  [{c}] {m}")
    print(f"Wrote {sys.argv[2]}")


if __name__ == "__main__":
    main()
