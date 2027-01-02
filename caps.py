# The film's words, drawn over the picture: python caps.py LANG FROM TO SCALE(1=1080) -> caps/LANG-0000.png ; needs Pillow with raqm
import sys,os,math
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
G,A,B,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);AR=G=='ar';W,H=int(1080*S),int(1920*S)
IV,GO,BU='#FFF8EE','#F0CF92','#4A0A1E'
fn=lambda f,s:ImageFont.truetype(f'a/{f}.ttf',int(s*S));HEAD='cairo-full600' if AR else 'fig600';BODY='cairo-full600' if AR else 'fig500'
def size(s,f,ar):
    kw=dict(direction='rtl',language='ar') if ar else {};b=f.getbbox(s,**kw);return b,kw
@lru_cache(None)
def line(s,f,px,c,ar,shade):
    ft=fn(f,px);b,kw=size(s,ft,ar);p=int(40*S);w,h=b[2]-b[0]+2*p,int(px*1.5*S)+2*p;k=Image.new('L',(w,h),0);ImageDraw.Draw(k).text((p-b[0],p),s,font=ft,fill=255,**kw);im=Image.new('RGBA',(w,h),c+'00');im.putalpha(k)
    if shade:
        sh=Image.new('RGBA',(w,h),'#00000000');sh.putalpha(k.filter(ImageFilter.GaussianBlur(14*S)).point(lambda v:min(255,int(v*shade))));im=Image.alpha_composite(sh,im)
    return im
ez=lambda x:1-(1-min(1,max(0,x)))**4
def place(cv,im,cx,y,a,dy=0,k=1):
    if a<=0:return
    if k!=1:im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    if a<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    cv.alpha_composite(im,(max(0,int(cx*S-im.width/2)),int((y+dy)*S-40*S*k)))
def plate(cv,cx,y,w,h,r,a,c,k,rim=False):
    if a<=0:return
    q=3;im=Image.new('RGBA',(int(w*S*q),int(h*S*q)),c+'00');m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);R=r*S*q;d.rounded_rectangle((0,0,im.width-1,im.height-1),R,fill=int(255*k*a))
    if rim:
        g=Image.new('L',im.size,0);ImageDraw.Draw(g).rounded_rectangle((2,2,im.width-3,im.height-3),R,outline=255,width=int(2.2*S*q));f=Image.linear_gradient('L').resize(im.size).point(lambda v:int((.28+.72*abs(v/127.5-1))*255*a));m=Image.composite(f,m,g)
    im.putalpha(m);im=im.resize((int(w*S),int(h*S)),Image.LANCZOS);cv.alpha_composite(im,(int((cx-w/2)*S),int(y*S)))
# when, until, headline (lines), under it, small print
en=[(.35,2.0,["You asked us when."],None,None),(2.75,3.75,["We have an answer."],None,None),(5.0,7.35,["Decades of Ramadan."],"Makkah and Madinah, year by year",None),(7.9,9.95,["Every ayah blooms."],"One petal for every ayah",None),
(10.35,12.28,["One ayah."],"Makkah · Ramadan 1422",None),(12.34,14.75,["Up to 38 recordings."],"Makkah · Ramadan 1441",None),(15.0,16.5,["Recognize the voice."],"On-device recognition · Beta",None),(16.95,18.5,["It follows your recitation."],"Beta",None),
(18.8,20.95,["Stuck? Meet Fath."],"1 word, then 3, then more · Beta",None),(21.2,22.65,["Memorize with confidence."],None,None),(23.3,25.1,["Your Qur’an. Your way."],"Colours · Tajweed · Word meanings",None),(25.9,27.6,["Even offline."],None,"Needs setup, a 48 MB download\nand saved recitations."),
(28.1,31.3,["Follow the meaning."],"2,872 khutbahs · 266 du’as","Selected recordings. AI-generated translations,\nnot scholar-reviewed."),(32.3,33.55,["Completely free."],None,None)]
ar=[(.35,2.0,["سألتمونا: متى؟"],None,None),(2.75,3.75,["لدينا الجواب"],None,None),(5.0,7.35,["عقود من تلاوات رمضان"],"مكة والمدينة، سنةً بعد سنة",None),(7.9,9.95,["مع كل آية تتفتّح بتلة"],"لكل آية بتلة",None),
(10.35,12.28,["آية واحدة"],"مكة · رمضان ١٤٢٢",None),(12.34,14.75,["بما يصل إلى ٣٨ تسجيلًا"],"مكة · رمضان ١٤٤١",None),(15.0,16.5,["تعرّف على القارئ"],"على جهازك · تجريبي",None),(16.95,18.5,["يتابع تلاوتك"],"تجريبي",None),
(18.8,20.95,["توقفت؟ تعرّف على الفتح"],"كلمة، ثم ثلاث، ثم أكثر · تجريبي",None),(21.2,22.65,["احفظ بثقة"],None,None),(23.3,25.1,["قرآنك بطريقتك"],"الألوان · التجويد · معاني الكلمات",None),(25.9,27.6,["حتى دون إنترنت"],None,"يتطلب إعدادًا أوليًا وتنزيل ٤٨ م.ب وتلاوات محفوظة."),
(28.1,31.3,["تابع الخطبة كلمةً بكلمة"],"٢٬٨٧٢ خطبة · ٢٦٦ دعاءً","تتبع الكلمات متاح في تسجيلات مختارة."),(32.3,33.55,["مجاني بالكامل"],None,None)]
C=ar if AR else en
FIN=([(37.95,["٧ يناير ٢٠٢٧"],124,GO),(38.35,["الخميس · الساعة ١٢ ظهرًا"],56,IV),(38.6,["بتوقيت شرق أمريكا"],44,IV),(39.5,["الإطلاق على Google Play"],60,IV),(40.3,["وسيُعلن عن موعد إطلاق التطبيق على App Store قريبًا بإذن الله"],42,'#E2C9B0')] if AR else
[(37.95,["JANUARY 7, 2027"],118,GO),(38.35,["Thursday · 12:00 PM EST"],58,IV),(39.5,["Launching on Google Play"],60,IV),(40.3,["Apple App Store announcement coming soon"],44,'#E2C9B0')])
def frame(n):
    t=n/30;cv=Image.new('RGBA',(W,H),'#00000000')
    for a,b,h,sub,sm in C:
        if not a<=t<b+.2:continue
        out=1-min(1,max(0,(t-b)/.18));dark=23.0<=t<25.3;c=BU if dark else IV;sc=0 if dark else 1.0
        for i,s in enumerate(h):
            px=92
            while fn(HEAD,px).getlength(s,**(dict(direction='rtl',language='ar') if AR else {}))>930*S:px-=3
            e=ez((t-a)/.5);y=(262 if t<32 else 300) if t>2.1 else 250;y=1400 if 32.2<t<33.8 else y;place(cv,line(s,HEAD,px,c,AR,sc*1.1),540,y-(18 if AR else 0),min(1,(t-a)/.22)*out,(1-e)*46-(1-out)*20,.94+.06*e)
        if sub:e=ez((t-a-.14)/.5);place(cv,line(sub,BODY,42,(BU if dark else GO),AR,sc),540,384,min(1,max(0,(t-a-.14)/.25))*out,(1-e)*34)
        if sm:
            o=min(1,max(0,(t-a-.2)/.3))*out;L=sm.split('\n');plate(cv,540,1470-22,max(fn(BODY,36).getlength(x,**(dict(direction='rtl',language='ar') if AR else {}))/S for x in L)+76,50*len(L)+38,26,o,'#0B0607',.80)
        for i,x in enumerate(sm.split('\n') if sm else ()):place(cv,line(x,BODY,36,IV,AR,1.8),540,1470+i*50,min(1,max(0,(t-a-.2)/.3))*out*.95)
    if t>=37.9:
        y=858
        for a,s,px,c in FIN:
            s=s[0];big=px>100;e=ez((t-a)/.7)
            while fn('cairo-full600' if AR else ('DMSerif' if big else 'fig600'),px).getlength(s,**(dict(direction='rtl',language='ar') if AR else {}))>940*S:px-=2
            place(cv,line(s,'cairo-full600' if AR else ('DMSerif' if big else 'fig600'),px,c,AR,.9),540,y,min(1,max(0,(t-a)/.3)),(1-e)*40,.95+.05*e);y+=px*(1.42 if not AR else 1.5)+(16 if big else 6)
        a=40.75;e=ez((t-a)/.7);o=min(1,max(0,(t-a)/.3));d=(1-e)*26
        place(cv,line('Al Mau’iza','fig600',44,GO,False,.9),540-130,1520,o,d);place(cv,line('|','fig500',40,GO,False,.9),540+8,1522,o*.6,d);place(cv,line('الموعظة','cairo-full600',44,GO,True,.9),540+112,1506,o,d);plate(cv,540,1596+d,330,78,39,o,'#FFF8EE',.13,True);place(cv,line('almauiza.app','fig600',40,IV,False,.5),540,1610,o,d)
    return cv
if __name__=='__main__':
    os.makedirs('caps',exist_ok=True)
    for n in range(A,B):frame(n).save(f'caps/{G}-{n:04d}.png',compress_level=1)
