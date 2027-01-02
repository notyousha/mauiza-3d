# python see.py LANG W n n n ... : frames with their words on them -> s.jpg
import sys,glob
from PIL import Image
l,w,N=sys.argv[1],int(sys.argv[2]),[int(x) for x in sys.argv[3:]];h=w*16//9;c=min(len(N),1890//w);W=Image.new('RGB',(c*w,-(-len(N)//c)*h))
for i,n in enumerate(N):
    f=glob.glob(f'dl/{l}/**/{l}-{n:04d}.jpg',recursive=True)
    if not f:continue
    b=Image.open(f[0]).convert('RGBA').resize((w,h),1);b.alpha_composite(Image.open(f'dl/caps-{l}/{l}-{n:04d}.png').convert('RGBA').resize((w,h),1));W.paste(b.convert('RGB'),(i%c*w,i//c*h))
W.save('s.jpg',quality=90)
