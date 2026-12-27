"""Summarises where someone stayed in one year, so places can be named in config.json. Usage: survey.py Timeline.json 2026"""
import sys
from timeline import km, load, stays

if len(sys.argv) != 3:
    raise SystemExit('Usage: survey.py Timeline.json <year>')
visits, moves, points = load(sys.argv[1], sys.argv[2])
print(f'Data runs from {visits[0][0]:%Y-%m-%d} to {visits[-1][1]:%Y-%m-%d}')
S = stays(visits)
print(f'{len(visits)} visits, {len(moves)} moves, {len(points)} GPS points, {len(S)} stays')
groups = []
for s, e, p in S:
    h = (e - s).total_seconds() / 3600
    g = next((g for g in groups if km(g['p'], p) < 25), None)
    if g:
        g['h'] += h; g['n'] += 1
    else:
        groups.append({'p': p, 'h': h, 'n': 1, 'first': s})
print('\nCLUSTERS (location, total hours, visits, first seen)')
for g in sorted(groups, key=lambda g: -g['h']):
    print(f"{g['p'][0]:8.2f},{g['p'][1]:8.2f} {g['h']:8.1f}h {g['n']:4d}x  {g['first']:%Y-%m-%d}")
print('\nSTAYS')
for s, e, p in S:
    print(f'{s:%Y-%m-%d %H:%M} -> {e:%m-%d %H:%M} {(e - s).total_seconds() / 3600:7.1f}h  {p[0]:.2f},{p[1]:.2f}')
print('\nHOPS OVER 40 KM')
for s, e, m in moves:
    if m['km'] > 40:
        print(f"{s:%Y-%m-%d %H:%M} -> {e:%m-%d %H:%M} {m['type']:22} {m['km']:6.0f} km  {m['from'][0]:.2f},{m['from'][1]:.2f} -> {m['to'][0]:.2f},{m['to'][1]:.2f}")
