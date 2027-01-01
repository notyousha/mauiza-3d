# The ending lines in Ali's voice, same settings as the chosen take (vo/ali.mp3) : python ali_end.py
import os,json,subprocess as P,urllib.request as u
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
K=open(os.path.expanduser('~/physics-art-film/voice/elevenlabs_key.txt'),encoding='utf-8-sig').read().strip()
T="[excited] Now you can follow every word! المَوْعِظَة! Completely free! [warmly] Coming soon, إن شاء الله!"
b=json.dumps(dict(text=T,model_id='eleven_v3',voice_settings=dict(stability=.5))).encode()
open('vo/end.raw.mp3','wb').write(u.urlopen(u.Request('https://api.elevenlabs.io/v1/text-to-speech/jhjua7BeakSijhQFhAX5?output_format=mp3_44100_128',b,{'xi-api-key':K,'Content-Type':'application/json'}),timeout=60).read())
P.run([FF,'-y','-v','error','-i','vo/end.raw.mp3','-af','atempo=1.08,loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','160k','vo/ali_end.mp3'],check=True)
