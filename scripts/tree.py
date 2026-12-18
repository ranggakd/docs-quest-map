import re, json, sys, urllib.request, os
RAW = sys.argv[1]
def get(u):
    fn = os.path.join(RAW, re.sub(r'[^a-z0-9]+', '_', u.lower()) + '.txt')
    if os.path.exists(fn): return open(fn).read()
    t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}), timeout=30).read().decode()
    open(fn,'w').write(t); return t
LINK = re.compile(r'^(\s*)- \[(.+?)\]\((\S+?)\)(?::\s*(.*))?$')
def page_url(md):
    u = md[:-3] if md.endswith('.md') else md
    if u.endswith('/readme'): u = u[:-7]
    if u == 'https://docs.n8n.io/welcome': u = 'https://docs.n8n.io'
    return u
def parse(url, base_indent=0, section_mode=False):
    """returns list of (depth, title, page_url, md_url, desc, section)"""
    out = []; section = None
    for line in get(url).splitlines():
        if line.startswith('## ') and section_mode: section = line[3:].strip(); continue
        m = LINK.match(line)
        if not m: continue
        ind = len(m.group(1)) // 2 + base_indent
        title, href, desc = m.group(2), m.group(3), (m.group(4) or '').strip()
        if href.endswith('llms.txt'):
            sub = parse(href, ind if title.startswith('Pages under') else ind)
            # 'Pages under X' sits as child of X; its pages are children of X at this indent
            out += [(d, t, p, mu, de, section) for (d, t, p, mu, de, _) in sub]
            continue
        out.append((ind, title, page_url(href), href, desc, section))
    return out
rows = parse('https://docs.n8n.io/llms.txt', 0, True)
json.dump(rows, open(os.path.join(RAW, '..', 'tree_rows.json'), 'w'))
sm = set(open(os.path.join(RAW, 'sitemap_urls.txt')).read().split())
seen = [r[2] for r in rows]
print('rows', len(rows), 'unique', len(set(seen)))
print('in index not sitemap', len(set(seen) - sm), list(set(seen) - sm)[:10])
miss = sorted(sm - set(seen))
print('in sitemap not index', len(miss)); print('\n'.join(miss[:40]))
from collections import Counter
print(Counter(r[5] for r in rows))
