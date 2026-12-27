"""Draws assets/ivport-{light,dark}.svg: an IVPort routes itself, then switches four cameras.

The select levels are the ones in ivport.py (jumper A: pins 7, 11 and 12):
https://github.com/ivmech/ivport-v2/blob/master/ivport.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
T = 16.0                          # loop length, s
START, SLOT, SLOTS = 4.0, 0.7, 16  # the cameras take turns after the routing
END = START + SLOT * SLOTS
LEVELS = {7: (0, 1, 0, 1), 11: (0, 0, 1, 1), 12: (1, 1, 0, 0)}  # per camera

BX, BY, BW, BH = 130, 36, 230, 285   # IVPort board


def layout(narrow):
    """Everything beside the IVPort, or below it with larger text for phones."""
    global W, H, FS, SX, SY, PX, GX, GY, FX, CABLE
    W, H, FS = (434, 764, (16, 13)) if narrow else (840, 420, (13, 10))
    SX, SY = (8, 394) if narrow else (400, 308)     # Samur board
    PX = SX + 276                                   # Raspberry Pi on it
    GX, GY = (4, 516) if narrow else (400, 0)       # select lines
    FX = GX + 170                                   # frames
    CABLE = "" if narrow else "H380V272"


THEMES = {
    "light": dict(ink="#1f2328", mute="#59636e", line="#c3cbd4", metal="#e4e8ed", deep="#aab4bf",
                  paper="#ffffff", top="#cf3f36", bot="#2f6fce", on="#d1490c", led="#178a43"),
    "dark": dict(ink="#e6edf3", mute="#9198a1", line="#3a424c", metal="#20262e", deep="#4a5460",
                 paper="#0d1117", top="#f0665c", bot="#58a6ff", on="#ff8a4c", led="#3fc56b"),
}


def f(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def keys(name, prop, points):
    """Keyframes from (seconds, value) pairs."""
    body = "".join(f"{100 * t / T:.3f}%{{{prop}:{v}}}" for t, v in points)
    return f"@keyframes {name}{{{body}}}.{name}{{animation:{name} {f(T)}s linear infinite}}"


def gate(name, prop, levels, off, on):
    """Switches between two values at the slot borders; off outside the run."""
    pts, last = [(0, off)], off
    for i, lv in enumerate([*levels, 0]):
        v = on if lv else off
        if v != last:
            t = START + i * SLOT
            pts += [(t - 0.02, last), (t, v)]
            last = v
    return keys(name, prop, pts + [(T, off)])


def nets():
    """(layer, routed path, airwire, vias, camera or 'in' or 'sel') in board coordinates."""
    out = []
    for i in range(4):
        px = 142 - 8 * i
        y = 76 + 8 * i
        out.append(("top", f"M32 {y}H{px - 20}L{px} {y + 20}V143", (32, y, px, 143), [], 0))
        y = 254 - 8 * i
        out.append(("top", f"M32 {y}H{px - 20}L{px} {y - 20}V187", (32, y, px, 187), [], 2))
        for cam, y, yp in ((1, 126 + 6 * i, 147.5 + 5 * i), (3, 186 + 6 * i, 167.5 + 5 * i)):
            x = 98 - abs(yp - y)
            out.append(("bot", f"M72 {y}H{f(x)}L98 {yp}", (72, y, 108, yp), [(98, yp)], cam))
        yp = 148 + 7 * i
        out.append(("top", f"M152 {yp}H172L192 {yp - 20}H198", (152, yp, 198, yp - 20), [], "in"))
    for j, px in enumerate((73, 97, 103)):
        x, y = 164 + 6 * j, 175 + 5 * j
        out.append(("bot", f"M{px} 26V{48 - 5 * j}H{x}V{y}", (px, 26, 152, y), [(x, y)], "sel"))
    return out


NETS = nets()


def draw(c):
    o, css = [], []
    add = o.append
    css += [
        "text{font:%dpx ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;fill:%s}" % (FS[0], c["mute"]),
        ".t{fill:%s;font-weight:600}.s{font-size:%dpx}" % (c["ink"], FS[1]),
        "@keyframes flow{to{stroke-dashoffset:-12}}.flow{animation:flow .5s linear infinite}",
        keys("parts", "opacity", [(0, 0), (0.5, 1), (15.4, 1), (15.9, 0), (T, 0)]),
        keys("silk", "opacity", [(0, 0), (3.5, 0), (3.9, 1), (15.4, 1), (15.9, 0), (T, 0)]),
        keys("wipe", "transform", [(0, "scaleX(0)"), (START, "scaleX(0)"), (END, "scaleX(1)"), (15.4, "scaleX(1)"), (15.5, "scaleX(0)"), (T, "scaleX(0)")]),
        gate("run", "opacity", [1] * SLOTS, 0, 1),
    ]
    for k in range(4):
        turns = [i % 4 == k for i in range(SLOTS)]
        css.append(gate(f"c{k}", "opacity", turns, 0, 1))
        # A frame only moves while its camera is selected, then it freezes.
        pts, a = [(0, "rotate(0deg)")], 0
        for i in range(k, SLOTS, 4):
            t0, t1 = START + i * SLOT, START + (i + 1) * SLOT
            pts += [(t0 - 0.02, f"rotate({f(a)}deg)"), (t0, f"rotate({f(t0 * 90 - 360)}deg)"), (t1, f"rotate({f(t1 * 90 - 360)}deg)")]
            a = t1 * 90 - 360
        css.append(keys(f"a{k}", "transform", pts + [(T, f"rotate({f(a)}deg)")]))
        t0 = START + k * SLOT
        css.append(keys(f"f{k}", "opacity", [(0, 0), (t0 - 0.02, 0), (t0, 1), (15.4, 1), (15.6, 0), (T, 0)]))
    for p, lv in LEVELS.items():
        css.append(gate(f"p{p}", "opacity", [lv[i % 4] for i in range(SLOTS)], 0, 1))
    for r in range(12):
        lv = [(i - r) % 12 < 4 for i in range(SLOTS)]
        css.append(gate(f"r{r}", "opacity", lv, 0, 1))
        css.append(gate(f"l{r}", "transform", lv, "rotate(-24deg)", "rotate(0deg)"))
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    def rect(x, y, w, h, fill, stroke, extra=""):
        add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}" stroke="{stroke}" {extra}/>')

    def text(x, y, s, extra=""):
        add(f'<text x="{f(x)}" y="{f(y)}" {extra}>{s}</text>')

    def ribbon(d, w, cls):
        add(f'<path d="{d}" fill="none" stroke="{c["deep"]}" stroke-width="{w}" stroke-linejoin="round"/>')
        add(f'<path d="{d}" fill="none" stroke="{c["metal"]}" stroke-width="{w - 3}" stroke-linejoin="round"/>')
        add(f'<g class="{cls}" opacity="0"><path d="{d}" fill="none" stroke="{c["on"]}" stroke-width="3" stroke-dasharray="7 5" class="flow"/></g>')

    # Cameras. CAM2 and CAM4 plug into the back of the board.
    cams = [(82, 126), (160, 166), (246, 252), (324, 290)]
    def cable(k):
        y, e = cams[k]
        ribbon(f"M58 {y}C96 {y} 92 {e} 128 {e}H{BX + 14}", 20, f"c{k}")
    cable(1); cable(3)

    # IVPort
    text(BX, BY - 12, "IVPort", 'class="t"')
    add(f'<g transform="translate({BX} {BY})">')
    rect(0, 0, BW, BH, c["paper"], c["ink"], 'rx="4" stroke-width="1.5"')
    add('<g class="parts">')
    for x, y, side in ((12, 62, "top"), (12, 190, "top"), (52, 72, "bot"), (52, 180, "bot"), (198, 105, "top")):
        dash = 'stroke-dasharray="3 3"' if side == "bot" else ""
        rect(x, y, 18, 78, c["metal"] if side == "top" else "none", c[side], f'rx="2" stroke-width="1.3" {dash}')
    rect(108, 143, 44, 44, c["metal"], c["ink"], 'rx="2" stroke-width="1.5"')
    add(f'<circle cx="115" cy="150" r="2.2" fill="{c["ink"]}"/>')
    for col in range(13):
        for row in range(2):
            pin = 2 * col + 1 + row
            x, y = 37 + 12 * col, 24 - 11 * row
            add(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{c["metal"]}" stroke="{c["deep"]}" stroke-width="1.3"/>')
            if pin in LEVELS:
                add(f'<circle cx="{x}" cy="{y}" r="4" fill="{c["on"]}" class="p{pin}" opacity="0"/>')
    for i in range(6):
        add(f'<circle cx="{180 + 14 * (i % 3)}" cy="{236 + 14 * (i // 3)}" r="4" fill="none" stroke="{c["deep"]}" stroke-width="1.5"/>')
    rect(200, 88, 14, 8, c["on"], "none", 'rx="1"')
    for y in (206, 214, 222):
        rect(186, y, 10, 4, c["deep"], "none")
    add("</g>")
    for n, (side, d, air, vias, who) in enumerate(NETS):
        t = 0.9 + 0.11 * n
        css.append(keys(f"n{n}", "stroke-dashoffset", [(0, 1), (t, 1), (t + 0.25, 0), (15.9, 0), (15.95, 1), (T, 1)]))
        css.append(keys(f"w{n}", "opacity", [(0, 0), (0.5, 0), (0.8, 0.8), (t, 0.8), (t + 0.2, 0), (T, 0)]))
        add(f'<path d="M{air[0]} {air[1]}L{air[2]} {air[3]}" stroke="{c["mute"]}" stroke-width=".8" class="w{n}" opacity="0"/>')
        add(f'<g class="parts"><path d="{d}" fill="none" stroke="{c[side]}" stroke-width="2" pathLength="1" stroke-dasharray="1 1" class="n{n}"/></g>')
        for x, y in vias:
            add(f'<g class="silk"><path d="M{x} {y}H{108 if x < 108 else 152}" stroke="{c["top"]}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="2.6" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="1.2"/></g>')
        cls = {"in": "run", "sel": None}.get(who, f"c{who}")
        if cls:
            add(f'<g class="{cls}" opacity="0"><path d="{d}" fill="none" stroke="{c["on"]}" stroke-width="2.6" stroke-dasharray="7 5" class="flow"/></g>')
    add('<g class="silk">')
    text(16, 58, "CAM1", 'class="s"'); text(16, 280, "CAM3", 'class="s"')
    text(50, 68, "CAM2", 'class="s"'); text(50, 269, "CAM4", 'class="s"')
    text(188, 198, "INPUT", 'class="s"'); text(172, 273, "cluster", 'class="s"')
    add("</g></g>")
    cable(0); cable(2)
    for k, (y, _) in enumerate(cams):
        rect(8, y - 27, 54, 54, c["paper"], c["ink"], 'rx="4" stroke-width="1.5"')
        rect(20, y - 15, 30, 30, c["metal"], c["deep"], 'rx="3"')
        add(f'<circle cx="35" cy="{y}" r="10" fill="{c["ink"]}"/><circle cx="35" cy="{y}" r="4.5" fill="{c["metal"]}"/>')
        add(f'<circle cx="35" cy="{y}" r="12.5" fill="none" stroke="{c["on"]}" stroke-width="3" class="c{k}" opacity="0"/>')
        text(8, y + 41, f"CAM{k + 1}", 'class="s"')

    # Samur with a Raspberry Pi on it
    text(SX, SY - 12, "Samur", 'class="t"')
    rect(SX, SY, 416, 98, c["paper"], c["ink"], 'rx="4" stroke-width="1.5"')
    for r in range(12):
        x, y = (SX + 8 + 33 * r, SY + 8) if r < 4 else (SX + 8 + 33 * (r - 4), SY + 62)
        rect(x, y, 29, 28, c["metal"], c["deep"], 'rx="2"')
        add(f'<g transform="translate({x + 6} {y + 18})" stroke="{c["ink"]}" stroke-width="1.6"><path d="M-3 0H0M17 0H20"/><path d="M0 0H17" class="l{r}" transform="rotate(-24)"/></g>')
        add(f'<circle cx="{x + 23}" cy="{y + 6}" r="2.6" fill="{c["line"]}"/><circle cx="{x + 23}" cy="{y + 6}" r="2.6" fill="{c["led"]}" class="r{r}" opacity="0"/>')
    for i in range(12):
        rect(SX + 144 + 10 * i, SY + 6, 8, 12, c["metal"], c["deep"])
    for x in (150, 190, 230):
        rect(SX + x, SY + 32, 28, 14, c["ink"], "none", 'rx="1.5"')
    rect(PX, SY - 6, 140, 92, c["paper"], c["ink"], 'rx="7" stroke-width="1.5"')
    for x, y in ((8, 8), (8, 84), (108, 84)):
        add(f'<circle cx="{PX + x}" cy="{SY - 6 + y}" r="3" fill="none" stroke="{c["deep"]}" stroke-width="1.5"/>')
    rect(PX + 32, SY + 22, 28, 28, c["metal"], c["ink"], 'rx="2"')
    for y in (4, 32, 60):
        rect(PX + 118, SY - 6 + y, 28, 22, c["metal"], c["ink"], 'rx="2"')
    for i in range(20):
        for y in (76, 82):
            add(f'<circle cx="{f(PX + 17 + 4.4 * i)}" cy="{SY - 6 + y}" r="1.4" fill="{c["mute"]}"/>')
    text(PX + 96, SY - 12, "Raspberry Pi", 'class="t" text-anchor="end"')
    ribbon(f"M{BX + 214} 180{CABLE}H{PX + 106}V{SY + 12}", 14, "run")
    rect(PX + 95, SY + 8, 22, 8, c["metal"], c["ink"], 'rx="1"')

    # Select lines
    gx, gw = GX + 32, 108
    text(GX, GY + 24, "GPIO select", 'class="t"')
    add(f'<clipPath id="w"><rect class="wipe" width="{gw}" height="{H}"/></clipPath>')
    for n, (p, lv) in enumerate(LEVELS.items()):
        y = GY + 88 + 56 * n
        d, dx = f"M0 {y - 30 * lv[0]}", gw / SLOTS
        for i in range(SLOTS):
            d += f"V{y - 30 * lv[i % 4]}H{f((i + 1) * dx)}"
        text(GX, y - 9, f"{p}")
        add(f'<g transform="translate({gx} 0)"><path d="M0 {y + 6}H{gw}" stroke="{c["line"]}"/><path d="{d}" fill="none" stroke="{c["on"]}" stroke-width="1.8" stroke-opacity=".25"/><g clip-path="url(#w)"><path d="{d}" fill="none" stroke="{c["on"]}" stroke-width="2"/></g></g>')

    # Frames: every camera looks at its own turning part
    text(FX, GY + 24, "frames", 'class="t"')
    body = f'fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="2" stroke-linejoin="round"'
    hub = f'<circle r="4" fill="{c["ink"]}"/>'
    def ring(n, d, extra=body):
        return "".join(f'<path d="{d}" transform="rotate({360 * i // n})" {extra}/>' for i in range(n))
    parts = (
        f'<path d="M-8 0L-5-33A5 5 0 0 1 5-33L8 0A8 8 0 0 1-8 0Z" {body}/>' + hub,
        ring(12, "M-5-24L-3.5-34H3.5L5-24Z") + f'<circle r="26" {body}/>' + ring(3, "M0-9V-18", f'stroke="{c["ink"]}" stroke-width="7" stroke-linecap="round"') + hub,
        f'<circle r="33" {body}/>' + ring(4, "M-12.6-30.5A33 33 0 0 1 12.6-30.5L8-19.3A21 21 0 0 0-8-19.3Z", f'fill="{c["ink"]}"') + f'<circle r="21" {body}/>' + ring(1, "M0-6V-15") + hub,
        ring(3, "M-3-4C-15-14-12-32 1-34C9-28 8-14 3-4Z") + f'<circle r="7" {body}/>' + hub,
    )
    for k, part in enumerate(parts):
        x, y = FX + 132 * (k % 2), GY + 36 + 106 * (k // 2)
        rect(x, y, 124, 98, c["metal"], c["line"], 'rx="3"')
        add(f'<g class="f{k}"><g transform="translate({x + 62} {y + 50})">')
        add(f'<circle r="40" fill="{c["paper"]}" stroke="{c["deep"]}" stroke-width="1.5" stroke-dasharray="2 4"/>')
        add(f'<g class="a{k}">{part}</g></g></g>')
        text(x + 6, y + 13, f"CAM{k + 1}", 'class="s"')
        rect(x, y, 124, 98, "none", c["on"], f'rx="3" stroke-width="2" class="c{k}" opacity="0"')

    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="ti de">'
            '<title id="ti">IVPort camera multiplexer on a Raspberry Pi</title>'
            '<desc id="de">The traces of an IVPort board are routed one by one. Then the board switches four cameras onto one Raspberry Pi camera port while a Samur board clicks its relays.</desc>')
    return head + f"<style>{''.join(css)}</style>" + "".join(o) + "</svg>"


OUT.mkdir(exist_ok=True)
for narrow in (False, True):
    layout(narrow)
    for name, theme in THEMES.items():
        (OUT / f"ivport-{'narrow-' * narrow}{name}.svg").write_text(draw(theme), encoding="utf-8")
