# The cover: the praying man, the question. python cover.py -> out/cover.jpg (1080x1920; the grid shows the middle 1080x1440)
import base64; from playwright.sync_api import sync_playwright
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
H=f'''<style>@font-face{{font-family:D;src:url(data:font/ttf;base64,{b('web/DMSerif.ttf')})}}*{{margin:0}}body{{width:1080px;height:1920px;background:url(data:image/jpeg;base64,{b('out/j/dua-0060.jpg')}) 0 0/100% 100%;position:relative}}
.s{{position:absolute;inset:0;background:linear-gradient(#06030ae6,#06030acc 40%,#0000 56%)}}p{{position:absolute;left:60px;width:960px;top:300px;text-align:center;font:400 118px/1.04 D;color:#fbf3e6;text-shadow:0 6px 40px #000}}i{{font-style:normal;color:#f2cf86;font-size:168px;display:block}}</style><div class=s></div><p>What are<br>you saying<i>Aameen</i>to?</p>'''
with sync_playwright() as w:
    c=w.chromium.launch(channel='chrome'); p=c.new_page(viewport={'width':1080,'height':1920}); p.set_content(H); p.evaluate('document.fonts.ready'); p.wait_for_timeout(400); p.screenshot(path='out/cover.jpg',type='jpeg',quality=93); c.close()
