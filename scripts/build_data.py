import json, re, os, sys
D = sys.argv[1]
g = json.load(open(os.path.join(D, 'graph.json')))
rows, edges, words = g['rows'], g['edges'], g['words']
SEC = {'Get started':0,'Build':1,'Connect':2,'Deploy':6,'Administer':7,'Privacy and security':8,'Contribute':8,'Changelog':8,'n8n Community license':8}
# region ids: 0 village,1 build,2 connect,3 forge,4 spire,5 codex,6 bastion,7 citadel,8 tower
reg = []; par = []; stack = []
for i, r in enumerate(rows):
    d = r[0]
    while stack and stack[-1][0] >= d: stack.pop()
    parent = stack[-1][1] if stack else -1
    stack.append((d, i))
    if r[5] == 'Nodes':
        u = r[2]
        if '/builtin/cluster-nodes' in u: rg = 4
        elif re.search(r'/builtin/(app-nodes|trigger-nodes|credentials)(/|$)', u): rg = 5
        else: rg = 3
    else: rg = SEC[r[5]]
    if parent >= 0 and reg[parent] != rg: parent = -1
    reg.append(rg); par.append(parent)
def fnv(s):
    h = 0x811c9dc5
    for c in s.encode(): h = ((h ^ c) * 0x01000193) & 0xffffffff
    return h
def b36(n):
    a = '0123456789abcdefghijklmnopqrstuvwxyz'; s = ''
    while True:
        n, m = divmod(n, 36); s = a[m] + s
        if not n: return s
paths = [r[2].replace('https://docs.n8n.io', '') or '/' for r in rows]
keys = [b36(fnv(p)) for p in paths]
assert len(set(keys)) == len(keys), 'hash collision'
BOIL = re.compile(r'workflow automation platform|Follow technical documentation|Includes guidance on usage', re.I)
desc = []
for r in rows:
    t = r[4] or ''
    if BOIL.search(t): t = ''
    if len(t) > 170: t = t[:167].rsplit(' ', 1)[0] + '…'
    desc.append(t)
mins = [max(1, round(w / 200)) for w in words]
flat = [x for e in edges for x in e]
from collections import Counter
print(Counter(reg))
out = {'t': [r[1] for r in rows], 'u': paths, 'k': keys, 'p': par, 'r': reg, 'd': desc, 'm': mins, 'e': flat}
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
open(os.path.join(D, 'site', 'data.json'), 'w').write(s)
print('bytes', len(s.encode()))
