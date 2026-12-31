# bash sheet.sh RUN OUT name name ... : fetch, then put frames side by side
R=$1; O=$2; shift 2; bash get.sh $R > /dev/null; python - $O "$@" <<'P'
import sys; from PIL import Image
n=sys.argv[2:]; o=Image.new('RGB',(648*len(n),1152)); [o.paste(Image.open(f'out/{t}.png').convert('RGB').resize((648,1152),Image.LANCZOS),(i*648,0)) for i,t in enumerate(n)]; o.save('out/'+sys.argv[1],quality=91)
P
