#!/usr/bin/env python3
"""Copy the version from package.json (the single source of truth) into site/index.html.

    npm version minor          # bumps package.json, runs this script, commits and tags vX.Y.Z
    python3 -I scripts/set_version.py   # or just re-sync by hand
"""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
ver = json.loads((root / "package.json").read_text(encoding="utf-8"))["version"]
if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?", ver):
    sys.exit(f"package.json version {ver!r} is not SemVer (MAJOR.MINOR.PATCH)")

page = root / "site" / "index.html"
html = page.read_text(encoding="utf-8")
html, n1 = re.subn(r"/\*VERSION:begin\*/.*?/\*VERSION:end\*/", lambda m: f"/*VERSION:begin*/const VERSION='{ver}';/*VERSION:end*/", html, flags=re.S)
html, n2 = re.subn(r'(<span id="tver">)[^<]*(</span>)', lambda m: f"{m.group(1)}v{ver}{m.group(2)}", html)
html, n3 = re.subn(r'(<title>Docs Quest Map )v[^\s—<]+', lambda m: f"{m.group(1)}v{ver}", html)
if n1 != 1 or n2 != 1 or n3 != 1:
    sys.exit("version markers not found in site/index.html")
page.write_text(html, encoding="utf-8")
print("site/index.html is now v" + ver)
