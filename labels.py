# Words that stand in the 3D scene, as pictures with clear ground: python labels.py
from PIL import Image,ImageDraw,ImageFont,features
import os
os.makedirs('a/l',exist_ok=True)
F=lambda f,s:ImageFont.truetype(f'a/{f}.ttf',s)
def mk(n,s,f,size,c,ar=0,pad=14):
    ft=F(f,size);kw=dict(direction='rtl',language='ar') if ar and (features.check('raqm') or os.name!='nt') else {}   # on GitHub a missing text engine must stop the render
    b=ft.getbbox(s,**kw);m=Image.new('RGBA',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad),c+'00');d=ImageDraw.Draw(m)
    k=Image.new('L',m.size,0);ImageDraw.Draw(k).text((pad-b[0],pad-b[1]),s,font=ft,fill=255,**kw);m.putalpha(k);m.save(f'a/l/{n}.png')
IV,GO,BU='#FFF8EE','#F0CF92','#500B20'
Q={'en':["When is it coming out?","Release date?","Is it on Android?","When can we download it?","Is it free?"],
'ar':["متى ينزل التطبيق؟","متى الإطلاق؟","هل هو على أندرويد؟","متى نقدر نحمّله؟","هل هو مجاني؟"]}
for l in Q:
    a=l=='ar';f='cairo-full600' if a else 'fig600'
    for i,s in enumerate(Q[l]):mk(f'{l}-q{i}',s,f,150,IV,a)
    for i,s in enumerate((["كلمة","٣ كلمات","أكمل الآية"] if a else ["1 word","3 words","Continue the ayah"])):mk(f'{l}-f{i}',s,f,150,IV,a)
    for y in(1414,1418,1422,1427,1433,1435,1441,1447):
        s=str(y);mk(f'{l}-y{y}',''.join(chr(0x660+int(c)) for c in s) if a else s,'cairo-full600' if a else 'DMSerif',260,GO)
    for n in range(3,8):mk(f'{l}-d{n}',('٠'+chr(0x660+n)) if a else f'0{n}','cairo-full600' if a else 'DMSerif',620,BU)
    mk(f'{l}-jan','يناير ٢٠٢٧' if a else 'JANUARY 2027',f,130,BU,a)
mk('mulk','الملك','cairo-full600',260,GO,1)
