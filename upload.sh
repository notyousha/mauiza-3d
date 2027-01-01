# bash upload.sh : a copy inside Instagram's limits, then an unpublished draft (the upload fails at random, so up to 4 tries)
W=C:/Users/yoush/mauiza-witr/out; FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
[ -f $W/reel-ig.mp4 ] || { "$FF" -v error -y -i $W/reel.mp4 -c:v libx264 -preset superfast -threads 3 -crf 18 -maxrate 14M -bufsize 20M -g 60 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart $W/ig.tmp.mp4 && mv $W/ig.tmp.mp4 $W/reel-ig.mp4; }
ls -la $W/reel-ig.mp4; echo ENCODED
for n in 1 2 3 4; do echo "try $n"; python -I C:/Users/yoush/mauiza-ig/khutbah/post.py make $W/reel-ig.mp4 $W/caption.txt "$(cat $W/cover.url)" > $W/try.log 2>&1; cut -c1-300 $W/try.log; grep -q FINISHED $W/try.log && { echo READY; exit 0; }; sleep 4; done; echo GAVEUP; exit 1
