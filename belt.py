# The words on the Kaaba's belt: Quran 2:125, from the app's own text, on one line. White on black = where the gold is. Drawn on a tall page, then scaled whole, so nothing is cut.
import base64, io, os, numpy as np; from PIL import Image; from playwright.sync_api import sync_playwright
T = 'وَإِذۡ جَعَلۡنَا ٱلۡبَيۡتَ مَثَابَةٗ لِّلنَّاسِ وَأَمۡنٗا وَٱتَّخِذُواْ مِن مَّقَامِ إِبۡرَٰهِـۧمَ مُصَلّٗى'
with sync_playwright() as p:
    g = p.chromium.launch(channel='chrome').new_page(viewport={'width': 3600, 'height': 600}); f = base64.b64encode(open('amiriq.ttf', 'rb').read()).decode()
    g.set_content(f'<style>@font-face{{font-family:Q;src:url(data:font/ttf;base64,{f})}}body{{margin:0;background:#000;text-align:center}}b{{font:400 120px/600px Q;color:#fff;direction:rtl;white-space:nowrap;-webkit-text-stroke:3px #fff}}</style><b>{T}</b>')
    g.evaluate('document.fonts.ready.then(()=>1)'); g.wait_for_timeout(300); a = Image.open(io.BytesIO(g.screenshot())).convert('L'); n = np.asarray(a) > 40; c = np.where(n.any(0))[0]; r = np.where(n.any(1))[0]
    assert c[0] > 20 and c[-1] < 3580 and r[0] > 20 and r[-1] < 580, 'the ayah is clipped'
    a = a.crop((c[0], r[0], c[-1] + 1, r[-1] + 1)); k = min(3040 / a.width, 216 / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); o = Image.new('L', (3200, 244)); o.paste(a, ((3200 - a.width) // 2, (244 - a.height) // 2)); o.save('belt.png'); print(a.size, flush=True); os._exit(0)
