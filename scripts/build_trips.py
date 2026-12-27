"""Builds trips.json from a Timeline export and config.json. Usage: build_trips.py Timeline.json config.json trips.json"""
import json, math, sys
from timeline import km, load, stays

if len(sys.argv) != 4:
    raise SystemExit('Usage: build_trips.py Timeline.json config.json trips.json')
src, cfg_path, out = sys.argv[1:4]
C = json.load(open(cfg_path, encoding='utf-8'))
visits, moves, points = load(src, C['year'])
PL = {p['name']: p for p in C['places']}
centre = lambda n: (PL[n]['lat'], PL[n]['lon'])
stops = [n for n, p in PL.items() if not p.get('via')]
skip = {(s['place'], s['date']) for s in C.get('skip', [])}


def place_at(p):
    near = [(km(centre(n), p), n) for n in stops]
    near = [x for x in near if x[0] < PL[x[1]].get('radius', 25)]
    return min(near)[1] if near else None


def simplify(q, eps):
    if len(q) < 3:
        return q
    a, b = q[0], q[-1]
    c = math.cos(math.radians(a[0]))
    dx, dy = (b[1] - a[1]) * c, b[0] - a[0]
    L = dx * dx + dy * dy

    def dist(p):
        x, y = (p[1] - a[1]) * c, p[0] - a[0]
        t = max(0, min(1, (x * dx + y * dy) / L)) if L else 0
        return math.hypot(x - t * dx, y - t * dy) * 111
    i = max(range(1, len(q) - 1), key=lambda i: dist(q[i]))
    return [a, b] if dist(q[i]) < eps else simplify(q[:i + 1], eps)[:-1] + simplify(q[i:], eps)


base = []
for a, b, p in stays(visits):
    hours, n = (b - a).total_seconds() / 3600, place_at(p)
    if n is None:
        if hours >= 4:
            print(f'unplaced stay {a:%Y-%m-%d %H:%M} {hours:.1f}h at {p[0]:.2f},{p[1]:.2f}')
        continue
    if hours < PL[n].get('min_hours', 4) or (n, f'{a:%Y-%m-%d}') in skip:
        continue
    if base and base[-1][0] == n:
        base[-1][2] = b
    else:
        base.append([n, a, b])

MODE = {'IN_TRAIN': 'Train', 'FLYING': 'Flight', 'IN_BUS': 'Bus', 'MOTORCYCLING': 'Bike', 'IN_FERRY': 'Ferry'}
trips = []
for (f, _, dep), (t, arr, _) in zip(base, base[1:]):
    A, B = centre(f), centre(t)
    direct = km(A, B)
    acts = [m for m in moves if m[1] > dep and m[0] < arr]
    fly = [m for m in acts if m[2]['type'] == 'FLYING']
    pts = [(w, p) for w, p in points if dep <= w <= arr]
    for a, b, m in acts:
        pts += [(a, m['from']), (b, m['to'])]
    # In-flight fixes are unreliable, so a flight is a line between its two airports.
    pts = [p for w, p in sorted(pts) if dep <= w <= arr and not any(a < w < b for a, b, _ in fly)]
    # Cutting both ends hides the exact home or hotel.
    cut = min(12, direct / 4)
    q = [A] + [p for p in pts if km(p, A) > cut and km(p, B) > cut] + [B]
    i = 1
    while i < len(q) - 1:  # drop GPS spikes: points that force a big detour between their neighbours
        if km(q[i - 1], q[i]) + km(q[i], q[i + 1]) > 1.8 * km(q[i - 1], q[i + 1]) + 12:
            q.pop(i); i = max(1, i - 1)
        else:
            i += 1
    q = simplify(q, max(2.5, min(15, direct / 100)))
    d = sum(km(a, b) for a, b in zip(q, q[1:]))
    main = max(acts, key=lambda m: m[2]['km'])[2]['type'] if acts else ''
    trips.append(dict(f=f, t=t, date=f"{dep.day} {dep:%b}", mode=MODE.get(main, 'Road'), km=round(d),
                      pts=[[round(c, 2) for c in p] for p in q[1:-1]]))
    print(f"{len(trips):3} {trips[-1]['date']:>6} {f} -> {t} [{trips[-1]['mode']}] {d:.0f} km (Google {sum(m[2]['km'] for m in acts):.0f}, direct {direct:.0f})")
if not trips:
    raise SystemExit('No trips found: check place radius, min_hours and dates.')
print(f"TOTAL {len(trips)} trips, {sum(t['km'] for t in trips):,} km")
keep = ('lat', 'lon', 'label', 'wide_label', 'minor')
json.dump(dict(title=C.get('title', f"My Travel Timeline {C['year']}"), period=str(C['year']), places={n: {k: p[k] for k in keep if k in p} for n, p in PL.items()}, trips=trips),
          open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
