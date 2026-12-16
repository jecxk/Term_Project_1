"""Decorative 'European network' background (dots joined by thin lines + a few gold stars), drawn from scratch."""
import math
import random
from pathlib import Path

random.seed(7)
W, H = 297, 60
pts = [(random.uniform(0, W), random.uniform(0, H)) for _ in range(70)]
lines = set()
for i, (x, y) in enumerate(pts):
    near = sorted(range(len(pts)), key=lambda j: (pts[j][0] - x) ** 2 + (pts[j][1] - y) ** 2)[1:3]
    for j in near:
        lines.add(tuple(sorted((i, j))))
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">']
for i, j in lines:
    (x1, y1), (x2, y2) = pts[i], pts[j]
    svg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#9FB6FF" stroke-width=".18" opacity=".55"/>')
for x, y in pts:
    r = random.choice([.35, .45, .6])
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#DCE6FF" opacity=".85"/>')
    if random.random() < .25:
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 3:.2f}" fill="#DCE6FF" opacity=".12"/>')


def star(cx, cy, R):
    p = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = R if k % 2 == 0 else R * .42
        p.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
    return f'<polygon points="{" ".join(p)}" fill="#FFCC00" opacity=".55"/>'


for x, y in random.sample(pts, 7):
    svg.append(star(x, y, 1.3))
svg.append("</svg>")
Path(__file__).with_name("assets").joinpath("network.svg").write_text("\n".join(svg))
print("assets/network.svg")
