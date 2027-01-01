# bash film.sh : three moving shots cut to Ali's chosen take, out/preview2.mp4
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
M="scale=720:1280:flags=lanczos,framerate=fps=30,tpad=stop_mode=clone:stop_duration=1"
"$FF" -v error -y -framerate 23.2 -i out/top-%04d.png -vf "$M" -t 3.9 -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p out/a.mp4 &
"$FF" -v error -y -framerate 30 -i out/eye-%04d.png -vf "scale=720:1280:flags=lanczos" -t 2 -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p out/b.mp4 &
"$FF" -v error -y -framerate 26 -i out/dua-%04d.png -vf "$M" -t 3.4 -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p out/c.mp4 &
wait
"$FF" -v error -y -i out/a.mp4 -i out/b.mp4 -i out/c.mp4 -ss 5.3 -t 9.3 -i vo/ali.mp3 -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1[v];[3:a]afade=t=in:d=0.05,afade=t=out:st=9.1:d=0.2[o]" -map "[v]" -map "[o]" -c:v libx264 -crf 17 -c:a aac -b:a 192k -movflags +faststart out/preview2.mp4
