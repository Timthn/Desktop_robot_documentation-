# Audit wiring.svg: extract the netlist and flag drawing faults that make the
# render misleading. Run after editing wiring.svg by hand.
#
#   python 03-hardware/_check_wiring.py
#
# Connectivity follows the schematic convention used by the drawing: a wire is
# connected where it ENDS on another wire (junction dot) or on a pin. Wires that
# merely cross are not connected, so crossings are not reported as nets.
#
# Reported faults:
#   * pins wired to nothing
#   * a wire running through a module box
#   * two different nets drawn on top of each other or within 7 px for a long
#     run — the fault class that makes a GPIO look shorted to a rail
#   * two different nets crossing right next to a pin header, which reads as a
#     solder bridge across adjacent pins even though the crossing has no dot
from collections import defaultdict
from pathlib import Path
import re

SVG = Path(__file__).with_name("wiring.svg")
src = SVG.read_text(encoding="utf-8")
TOL = 3.0
MIN_SEP = 7.0
MIN_RUN = 20.0
NEAR_PIN = 40.0
STUB_LEN = 140.0

pins = [(float(m.group(1)), float(m.group(2)))
        for m in re.finditer(r'<circle cx="([-\d.]+)" cy="([-\d.]+)" r="4\.2"', src)]
texts = [(float(m.group(1)), float(m.group(2)), m.group(3).strip())
         for m in re.finditer(r'<text x="([-\d.]+)" y="([-\d.]+)"[^>]*>([^<]*)</text>', src)]
boxes = []
for m in re.finditer(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="([\d.]+)" height="([\d.]+)"', src):
    x, y, w, h = (float(g) for g in m.groups())
    if w > 40 and h > 40:
        boxes.append((x, y, w, h))


def label_for(px, py):
    best, bestd = "?", 1e9
    for tx, ty, t in texts:
        if not t or len(t) > 8:
            continue
        d = abs(ty - py - 4) * 3 + min(abs(tx - px), abs(tx - px - 12), abs(tx - px + 12))
        if d < bestd:
            best, bestd = t, d
    return best if bestd < 60 else "?"


def box_for(px, py):
    for i, (x, y, w, h) in enumerate(boxes):
        if x - 14 <= px <= x + w + 14 and y - 6 <= py <= y + h + 6:
            return i
    return None


names = {}
for p in pins:
    b = box_for(*p)
    names[p] = "%s.%s(%g,%g)" % ("box%s" % b if b is not None else "free",
                                 label_for(*p), p[0], p[1])


def vertices(d):
    m = re.match(r"M ?([-\d.]+),([-\d.]+)", d)
    x, y = float(m.group(1)), float(m.group(2))
    out = [(x, y)]
    for cmd, val in re.findall(r"([HV]) ?([-\d.]+)", d):
        if cmd == "H":
            x = float(val)
        else:
            y = float(val)
        out.append((x, y))
    return out


paths = []
for m in re.finditer(r'<path d="(M[^"]+)"', src):
    v = vertices(m.group(1))
    if len(v) > 1:
        paths.append(v)


def segs(v):
    return [(a, b) for a, b in zip(v, v[1:]) if a != b]


def length(v):
    return sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in segs(v))


def on_seg(p, a, b, tol=TOL):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    if abs(y1 - y2) <= 0.01:
        return abs(y - y1) <= tol and min(x1, x2) - tol <= x <= max(x1, x2) + tol
    if abs(x1 - x2) <= 0.01:
        return abs(x - x1) <= tol and min(y1, y2) - tol <= y <= max(y1, y2) + tol
    return False


parent = {}


def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb


for i, v in enumerate(paths):
    for end in (v[0], v[-1]):
        for j, w in enumerate(paths):
            if i != j and any(on_seg(end, a, b) for a, b in segs(w)):
                union(("p", i), ("p", j))

unwired = []
for p in pins:
    hit = False
    for i, v in enumerate(paths):
        if any(abs(p[0] - q[0]) + abs(p[1] - q[1]) <= 5 for q in v) or \
           any(on_seg(p, a, b, 2.0) for a, b in segs(v)):
            union(("pin", p), ("p", i))
            hit = True
    if not hit:
        unwired.append(p)

nets = defaultdict(list)
for p in pins:
    nets[find(("pin", p))].append(names[p])

print("=== nets ===")
for v in sorted(nets.values(), key=lambda x: -len(x)):
    if len(v) >= 2:
        print("%2d  %s" % (len(v), "  |  ".join(sorted(v))))

print("\n=== pins with no wire (%d) — every one must be an intentionally unused pin ===" % len(unwired))
for p in unwired:
    print("   ", names[p])

faults = 0
print("\n=== wire through a module box ===")
for v in paths:
    for a, b in segs(v):
        for bx, by, bw, bh in boxes:
            x0, y0, x1, y1 = bx + 5, by + 5, bx + bw - 5, by + bh - 5
            if abs(a[1] - b[1]) <= 0.01:
                inside = y0 <= a[1] <= y1
                run = min(max(a[0], b[0]), x1) - max(min(a[0], b[0]), x0)
            else:
                inside = x0 <= a[0] <= x1
                run = min(max(a[1], b[1]), y1) - max(min(a[1], b[1]), y0)
            if inside and run > 6:
                print("  %s-%s crosses box (%g,%g,%g,%g) for %.0f px" % (a, b, bx, by, bw, bh, run))
                faults += 1

print("\n=== different nets crossing within %g px of a pin ===" % NEAR_PIN)
allsegs = [(i, a, b) for i, v in enumerate(paths) for a, b in segs(v)]
for k, s1 in enumerate(allsegs):
    for s2 in allsegs[k + 1:]:
        h1 = abs(s1[1][1] - s1[2][1]) <= 0.01
        if s1[0] == s2[0] or h1 == (abs(s2[1][1] - s2[2][1]) <= 0.01):
            continue
        hor, ver = (s1, s2) if h1 else (s2, s1)
        x, y = ver[1][0], hor[1][1]
        if not (min(hor[1][0], hor[2][0]) < x < max(hor[1][0], hor[2][0])
                and min(ver[1][1], ver[2][1]) < y < max(ver[1][1], ver[2][1])):
            continue
        if find(("p", s1[0])) == find(("p", s2[0])):
            continue
        d = min(abs(px - x) + abs(py - y) for px, py in pins)
        # A rail sweeping across a fan of signal wires is readable. What is not
        # readable is a SHORT pin-to-pin jumper crossing something next to the
        # header, because the eye merges it with the adjacent pins.
        stub = min(length(paths[s1[0]]), length(paths[s2[0]]))
        if d < NEAR_PIN and stub < STUB_LEN:
            print("  cross at (%g,%g), %.0f px from a pin, jumper is only %.0f px long"
                  % (x, y, d, stub))
            faults += 1

print("\n=== different nets drawn closer than %g px ===" % MIN_SEP)
seen = set()
for k, s1 in enumerate(allsegs):
    for s2 in allsegs[k + 1:]:
        h1 = abs(s1[1][1] - s1[2][1]) <= 0.01
        if s1[0] == s2[0] or h1 != (abs(s2[1][1] - s2[2][1]) <= 0.01):
            continue
        if h1:
            sep = abs(s1[1][1] - s2[1][1])
            a1, b1 = sorted((s1[1][0], s1[2][0]))
            a2, b2 = sorted((s2[1][0], s2[2][0]))
        else:
            sep = abs(s1[1][0] - s2[1][0])
            a1, b1 = sorted((s1[1][1], s1[2][1]))
            a2, b2 = sorted((s2[1][1], s2[2][1]))
        run = min(b1, b2) - max(a1, a2)
        if sep < MIN_SEP and run > MIN_RUN and find(("p", s1[0])) != find(("p", s2[0])):
            key = (s1[0], s2[0])
            if key not in seen:
                seen.add(key)
                print("  sep=%.1f run=%.0f  %s  <->  %s" % (sep, run, s1[1:], s2[1:]))
                faults += 1

print("\nfaults: %d" % faults)
raise SystemExit(1 if faults else 0)
