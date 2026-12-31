# The words on the Kaaba's belt: Quran 2:125, from the app's own text, typeset in one line. White on black = where the gold is.
import json,sys; from playwright.sync_api import sync_playwright
T='وَإِذۡ جَعَلۡنَا ٱلۡبَيۡتَ مَثَابَةٗ لِّلنَّاسِ وَأَمۡنٗا وَٱتَّخِذُواْ مِن مَّقَامِ إِبۡرَٰهِـۧمَ مُصَلّٗىۖ'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); g=b.new_page(viewport={'width':3200,'height':244}); import base64; f=base64.b64encode(open('amiriq.ttf','rb').read()).decode()
    g.set_content(f'<style>@font-face{{font-family:Q;src:url(data:font/ttf;base64,{f})}}body{{margin:0;background:#000;height:244px;display:flex;align-items:center;justify-content:center}}b{{font:400 120px/244px Q;color:#fff;direction:rtl;white-space:nowrap;-webkit-text-stroke:2px #fff}}</style><b>{T}</b>')
    g.evaluate("async()=>{await document.fonts.ready;const b=document.querySelector('b');let s=120;while(b.offsetWidth<2950&&s<175){s+=2;b.style.fontSize=s+'px'}}"); g.wait_for_timeout(300); g.screenshot(path='belt.png'); b.close()
