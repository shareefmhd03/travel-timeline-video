"""Shared helpers for reading Google Maps Timeline exports (Android and iOS)."""
import json, math, re
from datetime import datetime


def km(a, b):
    r = math.pi / 180
    h = (math.sin((b[0] - a[0]) * r / 2) ** 2
         + math.cos(a[0] * r) * math.cos(b[0] * r) * math.sin((b[1] - a[1]) * r / 2) ** 2)
    return 12742 * math.asin(math.sqrt(h))


def latlng(v):
    """Accepts '12.3°, 45.6°', 'geo:12.3,45.6' or {'latLng': ...}."""
    if isinstance(v, dict):
        v = v.get('latLng')
    n = re.findall(r'-?\d+(?:\.\d+)?', v or '')
    return (float(n[0]), float(n[1])) if len(n) >= 2 else None


def when(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))


def load(path, year):
    """Returns visits [(start, end, point)], moves [(start, end, dict)] and GPS points [(time, point)]."""
    data = json.load(open(path, encoding='utf-8'))
    segs = data.get('semanticSegments') if isinstance(data, dict) else data
    if not segs or 'startTime' not in segs[0]:
        raise SystemExit('Not a recognised Timeline export (expected semanticSegments, or a list of segments).')
    years = sorted({s['startTime'][:4] for s in segs})
    if str(year) not in years:
        raise SystemExit(f'No data for {year}. This export covers: {", ".join(years)}')
    visits, moves, points = [], [], []
    for s in segs:
        if s['startTime'][:4] != str(year):
            continue
        a, b = when(s['startTime']), when(s['endTime'])
        if 'visit' in s:
            p = latlng(s['visit'].get('topCandidate', {}).get('placeLocation'))
            if p and int(s['visit'].get('hierarchyLevel', 0)) == 0:
                visits.append((a, b, p))
        elif 'activity' in s:
            x = s['activity']
            p, q = latlng(x.get('start')), latlng(x.get('end'))
            if p and q:
                kind = x.get('topCandidate', {}).get('type', 'unknown').upper().replace(' ', '_')
                moves.append((a, b, {'from': p, 'to': q, 'km': float(x.get('distanceMeters', 0)) / 1000, 'type': kind}))
        for t in s.get('timelinePath', []):
            p = latlng(t.get('point'))
            if not p:
                continue
            if 'time' in t:
                points.append((when(t['time']), p))
            elif 'durationMinutesOffsetFromStartTime' in t:
                points.append((datetime.fromtimestamp(a.timestamp() + 60 * float(t['durationMinutesOffsetFromStartTime']), a.tzinfo), p))
    if not visits:
        raise SystemExit(f'No visits found in {year}.')
    return (sorted(visits, key=lambda v: v[0]), sorted(moves, key=lambda v: v[0]), sorted(points, key=lambda v: v[0]))


def stays(visits, radius=25):
    """Joins consecutive visits that stay within `radius` km of the first one."""
    out = []
    for a, b, p in visits:
        if out and km(out[-1][2], p) < radius:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b, p])
    return out
