import sys,glob
from PIL import Image,ImageDraw
d,o,w,c=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);fs=sorted(glob.glob(d+'/**/'+(sys.argv[5] if len(sys.argv)>5 else '*.jpg'),recursive=True));h=w*16//9
W=Image.new('RGB',(w*c,h*((len(fs)+c-1)//c)))
for i,f in enumerate(fs):m=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS);ImageDraw.Draw(m).text((3,3),f[-8:-4],fill='white',stroke_width=1,stroke_fill='black');W.paste(m,(i%c*w,i//c*h))
W.save(o,quality=90)
