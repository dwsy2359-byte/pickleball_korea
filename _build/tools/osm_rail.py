"""Make the subway and Han River map layers from OpenStreetMap data.

Data: (c) OpenStreetMap contributors, ODbL. The map page credits it.
Input: Overpass API JSON saved by hand (the build itself never goes online):
  rail.json  rel(id:...)->.r; .r out body; way(r.r); out geom; node(r.r); out;
             (route relations of the Seoul metro lines listed in LINES)
  han.json   natural=water / waterway=river ways and relations named 한강, out geom
Output: ../geo/subway.json and ../geo/han.json (small, rounded, simplified).
Usage: python3 osm_rail.py <folder with rail.json and han.json>
"""
import json, math, os, re, sys

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'geo')
BOX = (36.95, 126.35, 38.05, 127.75)   # lat/lng box kept (Seoul metro area)
TOL = 0.00025                          # simplify tolerance in degrees (about 25 m)

# line key -> (Korean label, English label). Key = OSM ref, or a name prefix for lines without a ref.
LINES = {
    '1': ('1호선', 'Line 1'), '2': ('2호선', 'Line 2'), '3': ('3호선', 'Line 3'), '4': ('4호선', 'Line 4'),
    '5': ('5호선', 'Line 5'), '6': ('6호선', 'Line 6'), '7': ('7호선', 'Line 7'), '8': ('8호선', 'Line 8'),
    '9': ('9호선', 'Line 9'), '신분당': ('신분당선', 'Shinbundang Line'), '수인\u00b7분당': ('수인분당선', 'Suin-Bundang Line'),
    '경의\u00b7중앙': ('경의중앙선', 'Gyeongui-Jungang Line'), '경춘': ('경춘선', 'Gyeongchun Line'),
    '공항철도': ('공항철도', 'AREX (Airport Railroad)'), '서해': ('서해선', 'Seohae Line'), 'GTX-A': ('GTX-A', 'GTX-A'),
    '경강': ('경강선', 'Gyeonggang Line'), '인천1': ('인천 1호선', 'Incheon Line 1'), 'I2': ('인천 2호선', 'Incheon Line 2'),
    'Silim': ('신림선', 'Sillim Line'), 'W': ('우이신설선', 'Ui-Sinseol Line'), '김포 골드라인': ('김포골드라인', 'Gimpo Goldline'),
    'U': ('의정부경전철', 'Uijeongbu LRT'), 'E': ('용인경전철', 'Yongin EverLine'),
}

def line_key(t):
    if t.get('name', '').startswith('의정부경전철'):
        return 'U'
    return t.get('ref', '')

def inbox(p):
    return BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]

def simplify(pts, tol):
    # Douglas-Peucker on lat/lng (fine at this scale)
    if len(pts) < 3:
        return pts
    if pts[0] == pts[-1]:  # closed ring: simplify the two halves
        mid = len(pts) // 2
        return simplify(pts[:mid + 1], tol) + simplify(pts[mid:], tol)[1:]
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (y1, x1), (y2, x2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1e-12
        best, bi = -1, -1
        for i in range(a + 1, b):
            y, x = pts[i]
            d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / L
            if d > best:
                best, bi = d, i
        if best > tol:
            keep[bi] = True; stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

def join(paths):
    # join paths that share end points into longer ones
    paths = [list(p) for p in paths if len(p) > 1]
    changed = True
    while changed:
        changed = False
        ends = {}
        for i, p in enumerate(paths):
            ends.setdefault(p[0], []).append(i); ends.setdefault(p[-1], []).append(i)
        used = set(); out = []
        for i, p in enumerate(paths):
            if i in used:
                continue
            used.add(i)
            grew = True
            while grew:
                grew = False
                for end in (p[-1], p[0]):
                    for j in ends.get(end, []):
                        if j in used:
                            continue
                        q = paths[j]
                        if end == p[-1]:
                            p = p + (q[1:] if q[0] == end else q[::-1][1:])
                        else:
                            p = (q[:-1] if q[-1] == end else q[::-1][:-1]) + p
                        used.add(j); grew = changed = True
                        break
                    if grew:
                        break
            out.append(p)
        paths = out
    return paths

def rnd(p):
    return [round(p[0], 4), round(p[1], 4)]

def clean_en(v):
    # 'Jongno 3(sam)-ga' -> 'Jongno 3-ga': drop every bracketed part in English names
    v = re.sub(r'\s+', ' ', re.sub(r'\s*\([^)]*\)', '', v or '')).strip().replace('\u00b7', '/')
    return re.sub(r' Station$', '', v) if ' ' in v[:-8] else v   # keep 'Seoul Station'

# ---------- rail ----------
rail = json.load(open(os.path.join(SRC, 'rail.json')))['elements']
ways = {e['id']: e for e in rail if e['type'] == 'way'}
nodes = {e['id']: e for e in rail if e['type'] == 'node'}
lines = {}
for r in (e for e in rail if e['type'] == 'relation'):
    k = line_key(r['tags'])
    if k not in LINES:
        continue
    ln = lines.setdefault(k, {'c': r['tags'].get('colour', '#888888').upper(), 'w': set(), 'n': set()})
    for m in r['members']:
        if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward') and 'railway' in ways.get(m['ref'], {}).get('tags', {}):
            ln['w'].add(m['ref'])
        elif m['type'] == 'node' and m['role'].startswith('stop'):
            ln['n'].add(m['ref'])

out_lines, stations = [], {}
for k, ln in lines.items():
    segs = []
    for wid in ln['w']:
        g = [(p['lat'], p['lon']) for p in ways[wid].get('geometry', [])]
        if any(inbox(p) for p in g):
            segs.append(g)
    segs = [simplify(s, TOL) for s in join(segs)]
    segs = [[rnd(p) for p in s] for s in segs if len(s) > 1]
    if not segs:
        continue
    ko, en = LINES[k]
    out_lines.append({'ko': ko, 'en': en, 'c': ln['c'], 'g': segs})
    for nid in ln['n']:
        n = nodes.get(nid)
        if not n or not inbox((n['lat'], n['lon'])):
            continue
        t = n.get('tags', {})
        name = re.sub(r'\s*\(.*?\)\s*$', '', t.get('name', '')).strip().replace('\u00b7', '/')
        if not name:
            continue
        en_name = clean_en(t.get('name:en', ''))
        s = stations.setdefault(name, {'en': en_name, 'pts': [], 'lines': set()})
        if en_name and not s['en']:
            s['en'] = en_name
        s['pts'].append((n['lat'], n['lon'])); s['lines'].add(ln['c'])

# English names: stop positions often lack name:en, station nodes usually have it (stations.json, optional)
clean = lambda v: re.sub(r'\s*\(.*?\)\s*$', '', v or '').strip().replace('\u00b7', '/')

EN_BY_NAME = {}
if os.path.exists(os.path.join(SRC, 'stations.json')):
    for n in json.load(open(os.path.join(SRC, 'stations.json')))['elements']:
        t = n.get('tags', {})
        if t.get('name') and t.get('name:en'):
            EN_BY_NAME.setdefault(clean(t['name']), []).append((n['lat'], n['lon'], clean_en(t['name:en'])))

def en_for(name, lat, lng, have):
    if have:
        return have
    near = [c for c in EN_BY_NAME.get(name, []) if abs(c[0] - lat) < 0.014 and abs(c[1] - lng) < 0.017]
    return near[0][2] if near else name   # no English name in OSM: keep the Korean one

# a name can stand for far-apart stations (rare): cluster within about 1.5 km
st_out = []
for name, s in sorted(stations.items()):
    groups = []
    for p in s['pts']:
        for g in groups:
            if abs(g[0][0] - p[0]) < 0.014 and abs(g[0][1] - p[1]) < 0.017:
                g.append(p); break
        else:
            groups.append([p])
    for g in groups:
        lat = sum(p[0] for p in g) / len(g); lng = sum(p[1] for p in g) / len(g)
        st_out.append([round(lat, 4), round(lng, 4), name, en_for(name, lat, lng, s['en'])])

out_lines.sort(key=lambda l: list(LINES).index(next(k for k, v in LINES.items() if v[0] == l['ko'])))
json.dump({'lines': out_lines, 'st': st_out}, open(os.path.join(OUT, 'subway.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

# ---------- Han River ----------
han = json.load(open(os.path.join(SRC, 'han.json')))['elements']
feats, center = [], 0
def ring_out(r):
    r = simplify(r, TOL / 2)
    return [[round(p[1], 4), round(p[0], 4)] for p in r]
for e in han:
    t = e.get('tags', {})
    if e['type'] == 'relation':
        part = lambda role: [r for r in join([[(p['lat'], p['lon']) for p in m['geometry']] for m in e['members']
                             if m['type'] == 'way' and m.get('role') == role and m.get('geometry')]) if len(r) > 3 and r[0] == r[-1]]
        outs, ins = part('outer'), part('inner')
        for i, r in enumerate(outs):
            if any(inbox(p) for p in r):
                holes = [ring_out(h) for h in ins] if len(outs) == 1 else []   # islands, only when the owner is clear
                feats.append({'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Polygon', 'coordinates': [ring_out(r)] + holes}})
    elif e['type'] == 'way' and t.get('natural') == 'water':
        r = [(p['lat'], p['lon']) for p in e['geometry']]
        if r[0] == r[-1] and any(inbox(p) for p in r):
            feats.append({'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Polygon', 'coordinates': [ring_out(r)]}})
    elif e['type'] == 'way' and t.get('waterway') == 'river':
        center += 1
json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(OUT, 'han.json'), 'w'),
          ensure_ascii=False, separators=(',', ':'))
print('lines', len(out_lines), 'stations', len(st_out), 'missing en', sum(1 for x in st_out if x[2] == x[3]),
      'han polygons', len(feats), 'holes', sum(len(f['geometry']['coordinates']) - 1 for f in feats), 'centerline ways (unused)', center)
