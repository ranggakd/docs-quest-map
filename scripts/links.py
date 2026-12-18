import re, json, sys, os, html
from collections import Counter
D = sys.argv[1]
rows = json.load(open(os.path.join(D, 'tree_rows.json')))
REMAP = {'https://docs.n8n.io/contribute/contribute-to-n8n':'https://docs.n8n.io/contribute',
 'https://docs.n8n.io/privacy-and-security/privacy':'https://docs.n8n.io/privacy-and-security',
 'https://docs.n8n.io/n8n-community-license/community-license':'https://docs.n8n.io/n8n-community-license'}
rows = [[r[0], r[1], REMAP.get(r[2], r[2]), r[3], r[4], r[5]] for r in rows]
idx = {r[2]: i for i, r in enumerate(rows)}
parts = [open(os.path.join(D,'raw','llms-full.txt')).read()] + [open(os.path.join(D,'raw',f)).read() for f in sorted((f for f in os.listdir(os.path.join(D,'raw')) if re.match(r'full_\d+\.txt$',f)),key=lambda f:int(f[5:-4]))]
lines = []
for p in parts:
    ls = p.splitlines()
    while ls and (ls[0].startswith('>') or not ls[0].strip()): ls.pop(0)
    lines += ls
norm = lambda s: re.sub(r'[^a-z0-9]', '', html.unescape(s).lower())
bodies = [[] for _ in rows]; k = -1; incode = False
for ln in lines:
    if ln.startswith('```'): incode = not incode
    if not incode and ln.startswith('# '):
        t = norm(ln[2:])
        for j in (k+1, k+2, k+3):
            if j < len(rows) and norm(rows[j][1]) == t:
                k = j; break
        else:
            if k >= 0: bodies[k].append(ln)
            continue
        continue
    if k >= 0: bodies[k].append(ln)
filled = sum(1 for b in bodies if b)
print('aligned pages with body', filled, 'of', len(rows), 'last k', k)
L = re.compile(r'(?:https://docs\.n8n\.io)(/[^\s)"\'<>#?]*)?|\]\((/[^\s)#?]*)')
def nurl(path):
    path = (path or '').rstrip('/')
    if path.endswith('.md'): path = path[:-3]
    if path.endswith('/readme'): path = path[:-7]
    u = 'https://docs.n8n.io' + path
    return REMAP.get(u, u)
edges = set(); words = []; unknown = Counter()
for i, b in enumerate(bodies):
    text = '\n'.join(b)
    words.append(len(re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', text))))
    for m in L.finditer(text):
        u = nurl(m.group(1) or m.group(2))
        j = idx.get(u)
        if j is None:
            if u != 'https://docs.n8n.io' and '/~gitbook' not in u and 'files.gitbook' not in u: unknown[u] += 1
            continue
        if j != i: edges.add((i, j))
print('edges', len(edges), 'unknown targets', len(unknown), unknown.most_common(8))
indeg = Counter(j for i, j in edges)
for j, c in indeg.most_common(15): print(c, rows[j][1], rows[j][2])
json.dump({'rows': rows, 'edges': sorted(edges), 'words': words}, open(os.path.join(D, 'graph.json'), 'w'))
