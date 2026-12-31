# Ali (ElevenLabs library, Islamic storytelling), livelier, three ways to write Aameen : python ali.py
import os,json,subprocess as P,urllib.request as u,concurrent.futures as c
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
K=open(os.path.expanduser('~/physics-art-film/voice/elevenlabs_key.txt'),encoding='utf-8-sig').read().strip()
T="[excited] You said... {0}! [curious] But do you know what you just asked اللّٰه for?! [whispers] Imagine! The twenty-seventh night of رَمَضان. [in awe] You're standing in front of the كَعْبة... and thousands of voices say... {0}! [excited] Now you can follow every word, in English, or اُردُو!"
A={'Ali A':'آمِين','Ali B':'آآآمِين','Ali C':'Aaameeen'}
def go(n):
    b=json.dumps(dict(text=T.format(A[n]),model_id='eleven_v3',voice_settings=dict(stability=.5))).encode()
    d=u.urlopen(u.Request('https://api.elevenlabs.io/v1/text-to-speech/jhjua7BeakSijhQFhAX5?output_format=mp3_44100_128',b,{'xi-api-key':K,'Content-Type':'application/json'}),timeout=60).read()
    r=f'out/{n}.raw.mp3'; open(r,'wb').write(d); P.run([FF,'-y','-v','error','-i',r,'-af','atempo=1.08,loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','160k',f'out/voices/{n}.mp3'],check=True); os.remove(r)
with c.ThreadPoolExecutor(3) as x: list(x.map(go,A))
from faster_whisper import WhisperModel
m=WhisperModel('base',compute_type='int8',cpu_threads=4)
for n in A:
    w=[x for s in m.transcribe(f'out/voices/{n}.mp3',language='en',beam_size=1,word_timestamps=True)[0] for x in s.words]; print(n,round(float(w[-1].end),1),'s',ascii(''.join(x.word for x in w)),'|',[(x.word,round(float(x.start),2),round(float(x.end),2)) for x in w[2:4]],flush=True)
