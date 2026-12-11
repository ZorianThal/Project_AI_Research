import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon
from matplotlib.widgets import Slider, RadioButtons

BG, GOLD, ICE = "#0b1d3a", "#ffd166", "#bfe9ff"
MODES = ["Снежинка Коха", "Морозный кристалл"]
DEFAULTS = [dict(depth=3, ang=60, r=0.5), dict(depth=4, ang=35, r=0.5)]
st = {"mode": 0, "busy": False}

# математика
def koch(p, ang):
    # >>> ПИШЕМ ПРИ ЗРИТЕЛЯХ: каждый отрезок -> 4 отрезка с "зубцом"
    a, b = p[:-1], p[1:]
    d = (b - a) / 3
    p1 = a + d
    out = np.empty(len(a) * 4 + 1, complex)
    out[0:-1:4], out[1:-1:4] = a, p1
    out[2:-1:4], out[3:-1:4] = p1 + d * np.exp(1j * ang), a + 2 * d   # поворот = умножение на e^(i*угол)
    out[-1] = p[-1]
    return out

def koch_flake(n, ang, r):
    p = np.array([0, np.exp(1j * np.pi / 3), 1, 0], complex)          # треугольник по часовой
    for _ in range(n):
        p = koch(p, ang)
    return np.column_stack([p[:-1], p[1:]]), np.full(len(p) - 1, 1.4)

def crystal(n, ang, r):
    # >>> ПИШЕМ ПРИ ЗРИТЕЛЯХ: ветка рождает 4 меньшие ветки (2 из середины, 2 с конца)
    s, v = np.array([0j]), np.array([1 + 0j])                          # начало и вектор ветки
    S, V, W = [], [], []
    e1, e2 = np.exp(1j * ang), np.exp(-1j * ang)
    for k in range(n + 1):
        S.append(s); V.append(v); W.append(np.full(len(s), 3 - 0.45 * k))
        s, v = (np.concatenate([s + v / 2] * 2 + [s + v] * 2),
                np.concatenate([v * r * e1, v * r * e2] * 2))
    s, v, w = map(np.concatenate, (S, V, W))
    rot = np.exp(1j * np.pi / 3 * np.arange(6))[:, None]               # 6 лучей = поворот на 60 градусов
    return np.column_stack([(s * rot).ravel(), ((s + v) * rot).ravel()]), np.tile(w, 6)

# окно 
fig = plt.figure(figsize=(10, 6.5), facecolor=BG)
rng = np.random.default_rng(1)
snow = fig.add_axes([0, 0, 1, 1], zorder=-1); snow.set_axis_off()
snow.scatter(rng.random(100), rng.random(100), s=rng.uniform(2, 14, 100), c="white", alpha=0.7)

ax = fig.add_axes([0.28, 0.22, 0.68, 0.72], facecolor="none")
ax.set_axis_off(); ax.set_aspect("equal")
fill = ax.add_patch(Polygon([[0, 0]], fc=ICE, alpha=0.15, lw=0))
glow = ax.add_collection(LineCollection([], colors=ICE, alpha=0.18))
main = ax.add_collection(LineCollection([], colors=ICE))
title = fig.text(0.62, 0.95, "", color=GOLD, ha="center", fontsize=11)

radio = RadioButtons(fig.add_axes([0.03, 0.55, 0.21, 0.13], facecolor=BG), MODES)
for l in radio.labels: l.set_color(ICE)

def slider(y, name, lo, hi, v, step=None, fmt="%.2f"):
    s = Slider(fig.add_axes([0.34, y, 0.58, 0.025]), name, lo, hi, valinit=v, valstep=step, valfmt=fmt, color=GOLD)
    s.label.set_color(ICE); s.valtext.set_color(GOLD)
    s.on_changed(lambda _: draw())
    return s
sd = slider(0.14, "глубина", 0, 5, 3, 1, "%d")
sa = slider(0.09, "угол", 10, 90, 60, 1, "%d°")
sr = slider(0.04, "масштаб веток", 0.3, 0.75, 0.5)

# отрисовка 
def draw(_=None):
    if st["busy"]: return
    m = st["mode"]
    n, ang = int(sd.val), np.radians(sa.val)
    segs, lw = (koch_flake, crystal)[m](n, ang, sr.val)
    xy = np.stack([segs.real, segs.imag], -1)                          # (N, 2 точки, x/y)
    for c, k in ((main, 1), (glow, 4)):
        c.set_segments(xy); c.set_linewidth(lw * k)
    fill.set_visible(m == 0)
    if m == 0: fill.set_xy(xy[:, 0])
    pts = xy.reshape(-1, 2)
    c, h = (pts.min(0) + pts.max(0)) / 2, (pts.max(0) - pts.min(0)).max() / 2 * 1.08
    ax.set_xlim(c[0] - h, c[0] + h); ax.set_ylim(c[1] - h, c[1] + h)
    if m == 0:
        L = np.abs(segs[:, 1] - segs[:, 0]).sum()
        title.set_text(f"снежинка Коха: глубина {n}, сторон {len(segs)}, длина границы = {L:.2f}")
    else:
        title.set_text(f"морозный кристалл: глубина {n}, веточек {len(segs)}")
    fig.canvas.draw_idle()

def set_mode(label):
    m = MODES.index(label)
    st["busy"], st["mode"] = True, m
    d = DEFAULTS[m]
    sd.set_val(d["depth"]); sa.set_val(d["ang"]); sr.set_val(d["r"])
    sr.ax.set_visible(m == 1)
    st["busy"] = False
    draw()

radio.on_clicked(set_mode)
set_mode(MODES[0])

if __name__ == "__main__":
    plt.show()
