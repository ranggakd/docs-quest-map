"""Download the n8n docs indexes into raw/: every sitemap URL, plus the full docs corpus (llms-full.txt, all parts).
tree.py fetches the nested llms.txt indexes itself (and caches them in raw/)."""
import os, re, sys, urllib.request
RAW = sys.argv[1] if len(sys.argv) > 1 else 'raw'
os.makedirs(RAW, exist_ok=True)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'docs-quest-map'}), timeout=120).read().decode()
maps = re.findall(r'<loc>(.*?)</loc>', get('https://docs.n8n.io/sitemap.xml'))
urls = sorted({u for m in maps for u in re.findall(r'<loc>(.*?)</loc>', get(m))})
open(os.path.join(RAW, 'sitemap_urls.txt'), 'w').write('\n'.join(urls))
print(len(urls), 'sitemap URLs')
first = get('https://docs.n8n.io/llms-full.txt'); open(os.path.join(RAW, 'llms-full.txt'), 'w').write(first)
parts = int(re.search(r'part 1 of (\d+)', first).group(1))
for i in range(1, parts):
    open(os.path.join(RAW, f'full_{i}.txt'), 'w').write(get(f'https://docs.n8n.io/llms-full.txt/{i}'))
print(parts, 'corpus parts')
