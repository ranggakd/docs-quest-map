# Rebuild site/data.json from the live n8n docs, then serve the page locally.
data:
	python3 scripts/fetch_n8n.py raw
	python3 -I scripts/tree.py raw
	python3 -I scripts/links.py .
	python3 -I scripts/build_data.py .

# Re-embed assets/*.png and assets/sprites.json into site/index.html (run after `node scripts/make_sprites.mjs` or redrawing PNGs).
assets:
	python3 -I scripts/embed_assets.py

serve:
	cd site && python3 -m http.server 8765

test:
	node test/shot.js && node test/shot2.js
