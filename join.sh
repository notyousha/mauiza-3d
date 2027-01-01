# bash join.sh : both halves and the sound into out/reel.mp4, without drawing anything again
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
"$FF" -v error -y -f concat -safe 0 -i out/list.txt -i out/mix.m4a -map 0:v -map 1:a -c copy -t 44 -movflags +faststart out/reel.new.mp4 && mv -f out/reel.new.mp4 out/reel.mp4 && echo JOINED
