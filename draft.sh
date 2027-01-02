# bash draft.sh LANG W : dl/LANG + dl/caps-LANG + sound -> ../out/LANG-draft.mp4
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
"$FF" -v error -y -framerate 30 -i dl/$1/$1-%04d.jpg -framerate 30 -i dl/caps-$1/$1-%04d.png -i ../out/$1.wav -filter_complex "[0]scale=$2:-2[a];[1]scale=$2:-2[b];[a][b]overlay=shortest=1,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -shortest -movflags +faststart ../out/$1-draft.mp4; ls -la ../out/$1-draft.mp4
