# bash finish.sh RUN : when the 3D frames are ready, draw the first half, join everything, out/reel.mp4
set -e; FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
bash wait.sh $1 7200; rm -rf dl; for i in 1 2 3; do gh run download $1 -D dl && break; rm -rf dl; sleep 20; done
rm -f out/j/*.jpg; python - <<'P'
from PIL import Image; import glob,os
for f in glob.glob('dl/*/*.png'): Image.open(f).convert('RGB').resize((1080,1920),Image.LANCZOS).save('out/j/'+os.path.basename(f)[:-4]+'.jpg',quality=95,subsampling=0)
for s,l in (('over',98),('dua',107),('fly',110),('eye',66),('top',131)): m=[n for n in range(l) if not os.path.exists(f'out/j/{s}-{n:04d}.jpg')]; print(s,l,'missing',m)
P
rm -rf dl; python film.py part 0 512; printf "file q00000.mp4\nfile q00512.mp4\n" > out/list.txt
"$FF" -v error -y -f concat -safe 0 -i out/list.txt -i out/mix.wav -map 0:v -map 1:a -af loudnorm=I=-14.5:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -preset medium -crf 16 -maxrate 20M -bufsize 30M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -t 34 -movflags +faststart out/reel.mp4; ls -la out/reel.mp4
