"""Draws assets/servo-{light,dark}.svg.

The motion is not hand-made: ivPID (https://github.com/ivmech/ivPID) runs a
position loop on a simulated servo, and every moving part is a keyframe of
that run. Put ivPID's PID.py next to this file (or on PYTHONPATH), then:

    python tools/make_banner.py
"""
from math import asin, cos, pi, radians, sin, sqrt
from pathlib import Path

from PID import PID

OUT = Path(__file__).resolve().parent.parent / "assets"

# --- simulation -----------------------------------------------------------
T = 16.0                 # loop length, s
DT = 0.002
FRAMES = 400
STEPS = [(0.0, 30), (0.8, 150), (4.8, 75), (8.5, -60), (12.5, 30)]  # s, deg
RATIO = 2                # belt reduction
POLE_PAIRS = 4           # 12 slots, 8 poles


def setpoint(t):
    return [a for s, a in STEPS if t >= s][-1]


def simulate():
    pid = PID(P=0.041, I=0.003, D=0.0096, current_time=0.0)
    pid.setOutputLimits(-1, 1)
    pid.setDerivativeOnMeasurement(True)
    n = round(T / DT)
    angle, speed, rows = 30.0, 0.0, []
    # The first laps only settle the loop, so the last one closes on itself.
    for k in range(4 * n + 1):
        t = k * DT
        pid.SetPoint = setpoint(t % T if k < 4 * n else 0.0)
        pid.update(angle, t)
        if k >= 3 * n and (k - 3 * n) % (n // FRAMES) == 0:
            rows.append((angle, pid.output))
        speed += (169 * pid.output - 1.125 * speed) * DT
        angle += speed * DT
    return rows


ROWS = simulate()
assert abs(ROWS[0][0] - ROWS[-1][0]) < 0.3, "loop does not close"


def currents(angle, u):
    e = radians(angle * RATIO * POLE_PAIRS)
    return [u * cos(e + pi / 2 - k * 2 * pi / 3) for k in range(3)]


# --- helpers --------------------------------------------------------------
def f(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def keyframes(name, prop, values):
    body = "".join(f"{f(100 * i / FRAMES)}%{{{prop}:{v}}}" for i, v in enumerate(values))
    return f"@keyframes {name}{{{body}}}.{name}{{animation:{name} {f(T)}s linear infinite}}"


def held(name, prop, spans, end):
    """Values that jump at each setpoint change."""
    out, last = [], None
    for (t, _), v in zip(STEPS, spans):
        p = 100 * t / T
        if last is not None:
            out.append(f"{p - 0.01:.3f}%{{{prop}:{last}}}")
        out.append(f"{p:.3f}%{{{prop}:{v}}}")
        last = v
    out.append(f"100%{{{prop}:{end}}}")
    return f"@keyframes {name}{{{''.join(out)}}}.{name}{{animation:{name} {f(T)}s linear infinite}}"


def polar(r, deg):
    a = radians(deg)
    return r * sin(a), -r * cos(a)


def sector(r0, r1, a0, a1):
    p = [polar(r1, a0), polar(r1, a1), polar(r0, a1), polar(r0, a0)]
    x = [f"{f(a)} {f(b)}" for a, b in p]
    return f"M{x[0]}A{r1} {r1} 0 0 1 {x[1]}L{x[2]}A{r0} {r0} 0 0 0 {x[3]}Z"


# --- layout ---------------------------------------------------------------
MX, CY = 132, 150
R1, R2 = 22, 22 * RATIO
PITCH = 2 * pi * R1 / 14


def belt_length(d):
    a = asin((R2 - R1) / d)
    return 2 * sqrt(d * d - (R2 - R1) ** 2) + R1 * (pi - 2 * a) + R2 * (pi + 2 * a)


# Centre distance that gives a whole number of belt teeth.
lo, hi = 255.0, 285.0
teeth = round(belt_length(268) / PITCH)
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if belt_length(mid) < teeth * PITCH else (lo, mid)
D = lo
OX = MX + D


def layout(narrow):
    """Plots beside the servo, or below it with larger text for phones."""
    global W, H, FS, BOX, SX0, SX1, A0, A1, C0, C1
    W, H, FS, BOX = (530, 790, 19, 138) if narrow else (840, 420, 13, 110)
    SX0, SX1 = (14, 516) if narrow else (582, 826)
    A0, A1 = (466, 620) if narrow else (44, 200)    # angle plot
    C0, C1 = (670, 760) if narrow else (246, 344)   # current plot


def ax(t):
    return SX0 + (SX1 - SX0) * t / T


def ay(a):
    return A1 - (a + 80) / 250 * (A1 - A0)


def cy(i):
    return (C0 + C1) / 2 - i * (C1 - C0) / 2


THEMES = {
    "light": dict(ink="#1f2328", mute="#59636e", line="#c3cbd4", metal="#e4e8ed", deep="#aab4bf",
                  paper="#ffffff", sp="#d1490c", ph=("#b98900", "#178a43", "#1f6fd6")),
    "dark": dict(ink="#e6edf3", mute="#9198a1", line="#3a424c", metal="#20262e", deep="#4a5460",
                 paper="#0d1117", sp="#ff8a4c", ph=("#f0c02e", "#3fc56b", "#58a6ff")),
}


def draw(c):
    o = []
    add = o.append
    css = [
        "text{font:%dpx ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;fill:%s}" % (FS, c["mute"]),
        ".t{fill:%s;font-weight:600}" % c["ink"],
        keyframes("out", "transform", [f"rotate({f(a)}deg)" for a, _ in ROWS]),
        keyframes("mot", "transform", [f"rotate({f(a * RATIO)}deg)" for a, _ in ROWS]),
        keyframes("blt", "stroke-dashoffset", [f(-radians(a) * R2) for a, _ in ROWS]),
        held("sp", "transform", [f"rotate({a}deg)" for _, a in STEPS], f"rotate({STEPS[0][1]}deg)"),
        f"@keyframes wipe{{0%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}.wipe{{animation:wipe {f(T)}s linear infinite}}",
        f"@keyframes head{{0%{{transform:translateX(0)}}100%{{transform:translateX({SX1 - SX0}px)}}}}.head{{animation:head {f(T)}s linear infinite}}",
        "@keyframes flow{to{stroke-dashoffset:-12}}.flow{animation:flow 1s linear infinite}",
    ]
    for k in range(3):
        css.append(keyframes("i" + "abc"[k], "opacity", [f(min(1, abs(currents(a, u)[k]) * 1.15)) for a, u in ROWS]))
    for j, (_, a) in enumerate(STEPS):
        css.append(held(f"v{j}", "opacity", [1 if i == j else 0 for i in range(len(STEPS))], 1 if j == len(STEPS) - 1 else 0))
    # Motion off: a still frame at the first setpoint with the full plots.
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="ti de">')
    add('<title id="ti">Closed-loop servo driven by ivPID</title>')
    add('<desc id="de">A brushless motor turns an arm through a timing belt. The arm follows a setpoint while plots show its angle and the three phase currents.</desc>')
    add(f"<style>{''.join(css)}</style>")

    # Signal chain
    by, bh = 332, 36
    def box(x, w, label):
        add(f'<rect x="{f(x - w / 2)}" y="{by}" width="{w}" height="{bh}" rx="4" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="1.5"/>')
        add(f'<text class="t" x="{f(x)}" y="{by + 23}" text-anchor="middle">{label}</text>')
    px = (MX + OX) / 2
    def arrow(x, y, d):
        pts = {"l": (8, -4.5, 8, 4.5), "u": (-4.5, 8, 4.5, 8)}[d]
        add(f'<path d="M{f(x)} {f(y)}l{pts[0]} {pts[1]}L{f(x + pts[2])} {f(y + pts[3])}Z" fill="{c["mute"]}"/>')
    def wire(d, col):
        add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.5" stroke-dasharray="7 5" class="flow"/>')
    wire(f"M{f(OX)} 262V{by}", c["mute"])
    wire(f"M{f(OX - 46)} {by + bh / 2}H{f(px + 44)}", c["mute"]); arrow(px + 37, by + bh / 2, "l")
    wire(f"M{f(px - 36)} {by + bh / 2}H{MX + BOX // 2 + 7}", c["mute"]); arrow(MX + BOX // 2, by + bh / 2, "l")
    wire(f"M{f(px)} 396V{by + bh + 8}", c["sp"])
    add(f'<path d="M{f(px)} {by + bh + 1}l-4.5 8h9Z" fill="{c["sp"]}"/>')
    for k, x in enumerate((MX - 22, MX, MX + 22)):
        add(f'<path d="M{x} {by}V262" stroke="{c["ph"][k]}" stroke-width="2.5" stroke-opacity=".3"/>')
        add(f'<path d="M{x} {by}V262" stroke="{c["ph"][k]}" stroke-width="3.5" class="i{"abc"[k]}" opacity="0"/>')
        add(f'<text x="{x + 5}" y="302" style="fill:{c["ph"][k]}">{"ABC"[k]}</text>')
    box(MX, BOX, "3-ph driver")
    box(px, 72, "ivPID")
    box(OX, 92, "encoder")
    for j, (_, a) in enumerate(STEPS):
        add(f'<text x="{f(px)}" y="413" text-anchor="middle" class="v{j}" opacity="{int(j == 0)}" style="fill:{c["sp"]}">setpoint {str(a).replace("-", "−")}°</text>')

    # Motor
    add(f'<g transform="translate({MX} {CY})">')
    add(f'<circle r="116" fill="{c["metal"]}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    add(f'<circle r="101" fill="{c["paper"]}" stroke="{c["deep"]}"/>')
    for s in range(12):
        k = s % 3
        add(f'<g transform="rotate({s * 30})">')
        add(f'<path d="M-6-102V-75L-13-69A70 70 0 0 1 13-69L6-75V-102Z" fill="{c["metal"]}" stroke="{c["deep"]}"/>')
        coil = "".join(f'<rect x="{x}" y="-97" width="8" height="20" rx="2.5"/>' for x in (-14.5, 6.5))
        add(f'<g fill="{c["ph"][k]}"><g opacity=".22">{coil}</g><g class="i{"abc"[k]}" opacity="0">{coil}</g></g></g>')
    add(f'<g class="mot" transform="rotate({ROWS[0][0] * RATIO:.1f})"><circle r="50" fill="{c["metal"]}" stroke="{c["deep"]}"/>')
    for p in range(8):
        add(f'<path d="{sector(50, 63, p * 45 - 20, p * 45 + 20)}" fill="{c["ink"] if p % 2 == 0 else c["paper"]}" stroke="{c["ink"]}" stroke-width="1.2"/>')
    for p in range(4):
        x, y = polar(37, p * 90 + 45)
        add(f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="{c["paper"]}" stroke="{c["deep"]}"/>')
    add("</g></g>")

    # Dial
    add(f'<g transform="translate({f(OX)} {CY})">')
    for a in range(-90, 181, 10):
        major = a % 30 == 0
        x0, y0 = polar(97 if major else 101, a); x1, y1 = polar(106, a)
        add(f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" stroke="{c["mute"] if major else c["line"]}" stroke-width="1.5"/>')
    add(f'<g class="sp" transform="rotate({STEPS[0][1]})"><path d="M0-107l-5-15h10Z" fill="{c["sp"]}"/><path d="M0-106V-48" stroke="{c["sp"]}" stroke-width="1.5" stroke-dasharray="4 4"/></g></g>')

    # Belt and pulleys
    al = asin((R2 - R1) / D)
    s_, c_ = sin(al), cos(al)
    path = (f"M{f(MX - R1 * s_)} {f(CY - R1 * c_)}L{f(OX - R2 * s_)} {f(CY - R2 * c_)}"
            f"A{R2} {R2} 0 1 1 {f(OX - R2 * s_)} {f(CY + R2 * c_)}L{f(MX - R1 * s_)} {f(CY + R1 * c_)}"
            f"A{R1} {R1} 0 0 1 {f(MX - R1 * s_)} {f(CY - R1 * c_)}Z")
    for cx, r, n, cls, a in ((MX, R1, 14, "mot", ROWS[0][0] * RATIO), (OX, R2, 28, "out", ROWS[0][0])):
        add(f'<g transform="translate({f(cx)} {CY})"><g class="{cls}" transform="rotate({a:.1f})">')
        add(f'<circle r="{r - 2}" fill="{c["metal"]}" stroke="{c["ink"]}" stroke-width="1.5"/>')
        if r == R1:
            add(f'<circle r="7" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="1.5"/><path d="M0-7V-17" stroke="{c["ink"]}" stroke-width="2.5"/>')
        else:
            for q in range(5):
                x, y = polar(28, q * 72 + 36)
                add(f'<circle cx="{f(x)}" cy="{f(y)}" r="7.5" fill="{c["paper"]}" stroke="{c["deep"]}"/>')
        add("</g></g>")
    add(f'<path d="{path}" fill="none" stroke="{c["ink"]}" stroke-width="6" stroke-linejoin="round"/>')
    add(f'<path d="{path}" fill="none" stroke="{c["paper"]}" stroke-width="2.4" pathLength="{f(teeth * PITCH)}" stroke-dasharray="{PITCH / 2:.4f} {PITCH / 2:.4f}" class="blt"/>')

    # Arm
    add(f'<g transform="translate({f(OX)} {CY})"><g class="out" transform="rotate({ROWS[0][0]:.1f})">')
    add(f'<path d="M-13 0L-8-82A8 8 0 0 1 8-82L13 0A13 13 0 0 1-13 0Z" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="2"/>')
    add(f'<path d="M-4-26L-3-64A3 3 0 0 1 3-64L4-26A4 4 0 0 1-4-26Z" fill="{c["metal"]}" stroke="{c["deep"]}"/>')
    add(f'<circle cy="-82" r="3.5" fill="{c["ink"]}"/><circle r="6" fill="{c["metal"]}" stroke="{c["ink"]}" stroke-width="2"/></g></g>')

    # Plots
    ang = "M" + "L".join(f"{f(ax(i * T / FRAMES))} {f(ay(a))}" for i, (a, _) in enumerate(ROWS))
    ref = f"M{SX0} {f(ay(STEPS[0][1]))}" + "".join(f"H{f(ax(t))}V{f(ay(a))}" for t, a in STEPS[1:]) + f"H{SX1}"
    cur = ["M" + "L".join(f"{f(ax(i * T / FRAMES))} {f(cy(currents(a, u)[k]))}" for i, (a, u) in enumerate(ROWS)) for k in range(3)]
    add(f'<clipPath id="w"><rect class="wipe" x="0" y="0" width="{SX1 - SX0}" height="{H}"/></clipPath>')
    for y0, y1, z in ((A0, A1, ay(0)), (C0, C1, cy(0))):
        add(f'<path d="M{SX0} {y0}V{y1}H{SX1}" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>')
        add(f'<path d="M{SX0} {f(z)}H{SX1}" stroke="{c["line"]}"/>')
    add(f'<text x="{SX0}" y="{A0 - 14}" class="t">arm angle</text><text x="{SX1}" y="{A0 - 14}" text-anchor="end" style="fill:{c["sp"]}">setpoint</text>')
    add(f'<text x="{SX0}" y="{C0 - 14}" class="t">phase currents</text>')
    add(f'<text x="{SX1}" y="{C1 + FS + 7}" text-anchor="end">{f(T)} s</text><text x="{SX0}" y="{C1 + FS + 7}">0</text>')
    def traces(extra):
        add(f'<path d="{ang}" fill="none" stroke="{c["ink"]}" stroke-width="2.2" {extra}/>')
        for k in range(3):
            add(f'<path d="{cur[k]}" fill="none" stroke="{c["ph"][k]}" stroke-width="1.7" {extra}/>')
    add(f'<path d="{ref}" fill="none" stroke="{c["sp"]}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    traces('stroke-opacity=".22"')
    # Clip in local coordinates so the wipe scales from the plot's left edge.
    add(f'<g transform="translate({SX0} 0)"><g clip-path="url(#w)"><g transform="translate({-SX0} 0)">')
    traces("")
    add("</g></g></g>")
    add(f'<g class="head"><path d="M{SX0} {A0}V{A1}M{SX0} {C0}V{C1}" stroke="{c["mute"]}" stroke-width="1"/></g>')
    add("</svg>")
    return "".join(o)


OUT.mkdir(exist_ok=True)
for narrow in (False, True):
    layout(narrow)
    for name, theme in THEMES.items():
        (OUT / f"servo-{'narrow-' * narrow}{name}.svg").write_text(draw(theme), encoding="utf-8")
